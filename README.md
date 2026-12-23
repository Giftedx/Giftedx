<p><a href="https://ha.ggis.xyz/roll/" title="Play Roll 'n' Haggis"
  ><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/room-night-roll.webp"><img src="./assets/room-day-roll.webp" width="18%" alt="Play Roll 'n' Haggis. An open door in a stone bothy, with a kilted Chef out in the snow behind it."></picture></a
><a href="https://ha.ggis.xyz/wild/" title="Play Wild Haggis"
  ><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/room-night-wild.webp"><img src="./assets/room-day-wild.webp" width="15%" alt="Play Wild Haggis. The next door along opens on a moor at dusk, with a cairn burning."></picture></a
><a href="https://ha.ggis.xyz/" title="Go in and see the bothy"
  ><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/room-night-hub.webp"><img src="./assets/room-day-hub.webp" width="38%" alt="Go into the bothy. A round brown haggis in a blue paper crown sits by the fire with a wee white dog. A Highland coo looks in at the window."></picture></a
><a href="https://ha.ggis.xyz/just-five-more-minutes/" title="Play Just Five More Minutes"
  ><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/room-night-five.webp"><img src="./assets/room-day-five.webp" width="29%" alt="Play Just Five More Minutes. The last door opens on a bedroom in 2004, with a game running on the computer."></picture></a></p>

# Michael

**Systems, games, and a wee bit of Scotland.**

The doors in that picture work. Chap one and you're in a game, with nothing to install and nothing to sign up for.

I make playable things, and the engines underneath them, mostly in Rust and TypeScript. I keep a soft spot for the parts other folk skip: the deterministic core, the hand-written hash, the haggis made in code instead of downloaded.

## Behind the doors

### Roll 'n' Haggis

<a href="https://ha.ggis.xyz/roll/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="./assets/roll-still.webp"><img align="left" width="360" src="./assets/roll.webp" alt="A round orange haggis and two shaggy ones roll down a snowy glen, on to Loch Ness, and bounce off a green hump that is not a monster."></picture></a>

They say it's the last wild haggis. It rolls for its life down an endless mountain with a Chef right behind it. You steer left and right, and that's all the controls there are. Everybody gets the same mountain each day.

<sub>Rust physics in WebAssembly · three.js</sub>

**[▶ Play Roll 'n' Haggis](https://ha.ggis.xyz/roll/)**<br clear="all">

### Wild Haggis

<a href="https://ha.ggis.xyz/wild/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="./assets/wild-still.webp"><img align="left" width="360" src="./assets/wild.webp" alt="Seen from above, a haggis in a blue bunnet runs round a hill with a crowd after him, leaving a trail of light. When the circle closes there's a burst of sparks, and the crowd goes flying."></picture></a>

His legs are shorter on one side, so he's only quick with a hill on his right. Go once round and the cairn lights. Keep it up and folk start bouncing off you. The tour bus comes at four minutes.

<sub>TypeScript · three.js · every model made in code · in English and Scots</sub>

**[▶ Play Wild Haggis](https://ha.ggis.xyz/wild/)** · [Source](https://github.com/Giftedx/wild-haggis-survivors/tree/main/brae)

<sub>The older [Wild Haggis Survivors](https://ha.ggis.xyz/wild-survivors/) is still open, with your saves. Phaser 4 · [Source](https://github.com/Giftedx/wild-haggis-survivors)</sub><br clear="all">

### Just Five More Minutes

<a href="https://ha.ggis.xyz/just-five-more-minutes/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="./assets/five-still.webp"><img align="left" width="360" src="./assets/five.webp" alt="A cheerful online game fills an old monitor. The view swings round to the bedroom door, where Mum says dinner's in five minutes and asks for a quick tidy. One of the replies is: I'm in combat!"></picture></a>

October 2004. You're thirteen, dinner's in five minutes, and the goblins of Mudwick Online won't grind themselves. Mum wants the room tidied. You tell her you're in combat. She looks at the screen. You're picking flowers.

<sub>TypeScript · three.js · a whole 2D MMO on a 3D monitor</sub>

**[▶ Play Just Five More Minutes](https://ha.ggis.xyz/just-five-more-minutes/)** · [Source](https://github.com/Giftedx/just-five-more-minutes)<br clear="all">

### And the room itself

The bothy is **ha·ggis Hub**: _ha + ggis = haggis_. You roll a haggis about it, bump the neeps, and go through a door when you're ready. What you see through each one is a real place, not a picture of it. **[▶ Go in](https://ha.ggis.xyz/)** · [Source](https://github.com/Giftedx/ha-ggis-hub)

## In the workshop

Private while they grow, so no links. Nothing here should 404 on you.

| Project | What it is |
| --- | --- |
| **The robot** | It scouts my repos for red CI and rough edges, writes a fix, verifies it, and ships it. A second model reviews anything that smells off. |
| **AccentGuessr** | _GeoGuessr for voices._ Hear a stranger speak, race to pin the accent on the map. Rust→WASM client, a hand-rolled WebGPU globe, zero npm packages. |
| **IdleScape** | Old School RuneScape, but idle, and in an actual 3D world instead of a spreadsheet. Go tick engine, React + WebGL client. |
| **plex-for-discord** | Watch Plex together inside Discord, properly in sync. A four-crate Rust workspace with its own Discord Gateway client. |
| **Kittiwake** | A small, honest site for the family's off-grid hut on the Isle of Mull. Astro + Tailwind, and nothing it doesn't need. |

And one that's finished: **[Project-Euler-Clanker](https://github.com/Giftedx/Project-Euler-Clanker)**, 138 maths problems in C#, wearing far too much architecture after an AI got hold of them.

<sub>**Toolbelt:** Rust, Go, TypeScript, Python, WebAssembly, three.js, Phaser 4, Astro.<br>Everything playable lives at [ha.ggis.xyz](https://ha.ggis.xyz/). Mon then.</sub>
