// Takes every picture in ../assets again, from the live site. Run it when a game changes its looks.
//
//   npm install --no-save playwright && npx playwright install chromium
//   node tools/pictures.mjs                 all of them: about two minutes, no graphics card needed
//   node tools/pictures.mjs room wild       some of them: room, roll, wild, five
//   SITE=http://localhost:4173 node tools/pictures.mjs      from a local `pnpm build:all` of ha-ggis-hub
//
// Needs ffmpeg with libwebp. Nothing is drawn or touched up here. These are the games, played by the
// stand-in players that they ship for their own tests, with the clock stopped between frames.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const SITE = process.env.SITE ?? 'https://ha.ggis.xyz';
const ASSETS = fileURLToPath(new URL('../assets/', import.meta.url));
/** How big the clips are, and how long each picture in them is up unless something says otherwise. */
const CLIP = [640, 360], BEAT = 83;

/** The room is cut where the doors are, in hundredths of its width. README.md gives the same numbers. */
const CUTS = [['roll', 18], ['wild', 15], ['hub', 38], ['five', 29]];
/** The part of a 1920 by 1200 view that has all the doors in it. */
const ROOM = { w: 1800, h: 840, x: 40, y: 160 };

const tmp = mkdtempSync(join(tmpdir(), 'pictures-'));
const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});

/**
 * Runs in the page before the game does. It is always the same day, so that Roll 'n' Haggis has the same
 * mountain. After `hold`, time only passes when `step` is called, and luck always falls the same way.
 */
function stopwatch() {
  let now = 0, id = 0, held = false, luck = 1;
  const due = new Map(), Real = Date, day = Real.UTC(2026, 11, 23, 12);
  const real = requestAnimationFrame.bind(window);
  performance.now = () => now;
  window.Date = class extends Real {
    constructor(...when) { super(...(when.length ? when : [Date.now()])); }
    static now() { return day + (held ? 0 : now); }
  };
  window.requestAnimationFrame = (f) => (due.set(++id, f), id);
  window.cancelAnimationFrame = (n) => due.delete(n);
  window.step = (ms) => {
    now += ms;
    const fs = [...due.values()];
    due.clear();
    for (const f of fs) f(now);
  };
  window.hold = () => {
    held = true;
    Math.random = () => (luck = (luck * 48271) % 2147483647) / 2147483647;
  };
  const pump = () => { if (!held) window.step(16); real(pump); };
  real(pump);
}

async function open(path, { size = [1280, 720], ready, css, saved = {}, stopped = true }) {
  // The site's own rules do not allow Playwright's questions, so they are off in here.
  const page = await browser.newPage({ viewport: { width: size[0], height: size[1] }, bypassCSP: true });
  page.on('pageerror', (e) => { throw new Error(`${path}: ${e.message}`); });
  if (stopped) await page.addInitScript(stopwatch);
  await page.addInitScript((s) => { for (const [k, v] of Object.entries(s)) localStorage.setItem(k, JSON.stringify(v)); }, saved);
  await page.goto(SITE + path);
  await page.waitForFunction((name) => window[name], ready, { timeout: 60000 });
  if (stopped) await page.evaluate(() => hold());
  if (css) await page.addStyleTag({ content: css });
  return page;
}

const ffmpeg = (...args) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args]);
function save(name, bytes) {
  if (bytes.length < 8000) throw new Error(`${name} came out blank, so the old one stays`);
  writeFileSync(join(ASSETS, name), bytes);
  console.log(name, Math.round(bytes.length / 1024), 'KB');
}

const three = (n) => [n & 255, (n >> 8) & 255, n >> 16];
function chunk(name, ...parts) {
  const body = Buffer.concat(parts), head = Buffer.alloc(8);
  head.write(name);
  head.writeUInt32LE(body.length, 4);
  return Buffer.concat([head, body, Buffer.alloc(body.length % 2)]);
}
/** Joins WebP stills into one that moves. ffmpeg can do it too, but leaves blocks of old sky behind. */
function animate(stills, times, [w, h]) {
  const size = [...three(w - 1), ...three(h - 1)];
  return chunk('RIFF', Buffer.from('WEBP'),
    chunk('VP8X', Buffer.from([2, 0, 0, 0, ...size])),
    chunk('ANIM', Buffer.alloc(6)), // On no background, for ever.
    ...stills.map((s, i) => chunk('ANMF', Buffer.from([0, 0, 0, 0, 0, 0, ...size, ...three(times[i]), 2]), readFileSync(s).subarray(12))));
}

/**
 * Films a clip, and one still for anyone who asked for less motion. `times` is how long each picture is
 * up, in milliseconds. A picture that hardly changes can be up for longer, which saves a lot of bytes.
 */
async function film(page, name, { times, still, crop, quality, each }) {
  const shot = (i) => join(tmp, `${name}${String(i).padStart(3, '0')}`);
  for (const [i, ms] of times.entries()) {
    await each(i, ms);
    await page.screenshot({ path: `${shot(i)}.png`, timeout: 60000 });
  }
  const webp = (q) => ['-vf', `crop=${crop},scale=${CLIP.join(':')}:flags=area`, '-pix_fmt', 'yuv420p', '-c:v', 'libwebp', '-compression_level', '6', '-quality', String(q)];
  ffmpeg('-i', join(tmp, `${name}%03d.png`), ...webp(quality), '-start_number', '0', join(tmp, `${name}%03d.webp`));
  ffmpeg('-i', `${shot(still)}.png`, ...webp(80), join(tmp, `${name}-still.webp`));
  save(`${name}-still.webp`, readFileSync(join(tmp, `${name}-still.webp`)));
  save(`${name}.webp`, animate(times.map((_, i) => `${shot(i)}.webp`), times, CLIP));
}

const PICTURES = {
  /** The bothy at dawn for a light page, and on the night of the northern lights for a dark one. */
  async room() {
    for (const [when, more] of [['day', ''], ['night', '&on=hogmanay&season=winter']]) {
      const page = await open(`/?still&q=2${more}`, {
        size: [1920, 1200], ready: 'bothy', stopped: false, css: '#stage > :not(canvas) { display: none }',
      });
      await page.evaluate(() => {
        bothy.dog.hear(bothy.dog.x, bothy.dog.z, 1); // So that she sits up beside him.
        for (let i = 0; i < 50; i++) bothy.tick(0.05, false);
        bothy.tick(0.016);
        document.getElementById('view').getContext('webgl2').finish();
      });
      const whole = join(tmp, `${when}.png`);
      await page.screenshot({ path: whole, timeout: 90000 });
      let x = ROOM.x;
      for (const [door, wide] of CUTS) {
        const w = (ROOM.w * wide) / 100;
        const piece = `room-${when}-${door}.webp`;
        ffmpeg('-i', whole, '-vf', `crop=${w}:${ROOM.h}:${x}:${ROOM.y}`, '-c:v', 'libwebp', '-quality', '86', join(tmp, piece));
        save(piece, readFileSync(join(tmp, piece)));
        x += w;
      }
      await page.close();
    }
  },

  /** Down the glen, past the sign that says there is no monster, and over her. */
  async roll() {
    const page = await open('/roll/?debug', {
      ready: '__haggis', css: '#ui { display: none }',
      saved: { 'roll-n-haggis.v2': { settings: { look: 'high', music: false, sound: false } } },
    });
    await page.evaluate(() => __haggis.run(2390));
    await film(page, 'roll', {
      times: Array(42).fill(BEAT), still: 40, crop: '1280:720', quality: 46,
      each: (_, ms) => page.evaluate((s) => __haggis.wait(s, __haggis.app.game.botSteer()), ms / 1000),
    });
  },

  /** The lap that closes the circle, two minutes and twenty seconds in. */
  async wild() {
    const page = await open('/wild/#test', {
      // The moor fades in once the game is under way, which is after the clock is stopped.
      ready: 'brae', css: '#ui { display: none } #moor { opacity: 1 !important; transition: none !important }',
      saved: { 'brae.settings': { detail: '2', sound: 0, music: 0, shake: false } },
    });
    await page.evaluate(() => {
      brae.run();
      brae.skip(136.4, 'sunwise');
      window.go = () => {
        const { sim, view } = brae, seen = [];
        brae.steps(5, 'sunwise', seen); // The game takes sixty of these a second.
        for (const e of seen) view.onEvent(e, sim);
        view.draw(sim, 1, 5 / 60, 'play');
      };
      for (let i = 0; i < 22; i++) go();
    });
    await film(page, 'wild', {
      times: Array(42).fill(BEAT), still: 32, crop: '1024:576', quality: 28, each: () => page.evaluate(() => go()),
    });
  },

  /** He is busy. Then he looks round. */
  async five() {
    const page = await open('/just-five-more-minutes/?skipTitle=1&night=0&seed=7', { size: [960, 540], ready: '__game' });
    await page.evaluate(() => { for (let i = 0; i < 50; i++) step(100); });
    // Playing, looking round, Mum, looking back.
    const parts = [[8, BEAT], [15, BEAT], [22, 160], [13, BEAT], [8, 160]];
    await film(page, 'five', {
      times: parts.flatMap(([n, ms]) => Array(n).fill(ms)), still: 42, crop: '960:540', quality: 40,
      each: async (i, ms) => {
        if (i === 8) await page.keyboard.down('Space');
        if (i === 45) await page.keyboard.up('Space');
        await page.evaluate((t) => step(t), ms);
      },
    });
  },
};

const wanted = process.argv.slice(2);
const unknown = wanted.filter((name) => !(name in PICTURES));
try {
  if (unknown.length) throw new Error(`No picture called ${unknown.join(', ')}. There are: ${Object.keys(PICTURES).join(', ')}`);
  await Promise.all((wanted.length ? wanted : Object.keys(PICTURES)).map((name) => PICTURES[name]()));
} finally {
  await browser.close();
  if (process.env.KEEP) console.log(tmp); // To look through the frames, and choose a better one.
  else rmSync(tmp, { recursive: true, force: true });
}
