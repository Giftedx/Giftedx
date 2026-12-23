#!/usr/bin/env python3
"""Checks that README.md is whole and, with --live, that it still tells the truth.

    python tools/check-readme.py              what can be known from this repository
    python tools/check-readme.py --live       also asks every link, and the live site what is on it
    python tools/check-readme.py --selftest   checks the checks

Prints path:line: rule: what is wrong. Exits 0 if nothing is, 1 if something is, 2 if it could not look.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Collection
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

SITE = "https://ha.ggis.xyz/"
# What somebody downloads on their first look at the page, in either theme.
MOST_KB = 2048

Problem = tuple[int, str, str]
Fetch = Callable[[str], "tuple[int, bytes]"]


class Page(HTMLParser):
    """Everything on the page that points at something else, and the line it is on."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.links: list[tuple[int, str]] = []
        self.images: list[tuple[int, dict[str, str]]] = []
        self.sources: list[tuple[int, dict[str, str]]] = []
        self.headings: list[tuple[int, int]] = []
        # Code is shown, not followed. Blank it, but keep the lines so that the numbers stay right.
        text = re.sub(r"^ {0,3}(```+|~~~+).*?(?:^ {0,3}\1[`~]*\s*?$|\Z)|(`+)[^`\n]+?\2",
                      lambda m: "\n" * m[0].count("\n"), text, flags=re.M | re.S)
        self.text = text
        for number, line in enumerate(text.split("\n"), 1):
            if m := re.match(r" {0,3}(#{1,6})(?:\s|$)", line):
                self.headings.append((number, len(m[1])))
            for alt, src in re.findall(r"!\[([^\]]*)\]\(\s*<?([^\s)>]+)", line):
                self.images.append((number, {"alt": alt, "src": src}))
            # Without the pictures, so that a picture that is a link reads as a link.
            bare = re.sub(r"!\[[^\]]*\]\([^)]*\)", "picture", line)
            for url in re.findall(r"\[[^\]]+\]\(\s*<?([^\s)>]+)|<(https?://[^\s>]+)>", bare):
                self.links.append((number, url[0] or url[1]))
        self.feed(re.sub(r"<(https?://[^\s>]+)>", "", text))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line, values = self.getpos()[0], {name: value or "" for name, value in attrs}
        if tag == "a" and "href" in values:
            self.links.append((line, values["href"]))
        elif tag == "img":
            self.images.append((line, values))
        elif tag == "source":
            self.sources.append((line, values))


def check(text: str, sizes: dict[str, int]) -> list[Problem]:
    """`sizes` is every file that a picture could be, by its path from the README, in bytes."""
    page, problems = Page(text), []

    level = 0
    for line, now in page.headings:
        if now > level + 1:
            came = f"after an h{level}" if level else "first"
            problems.append((line, "heading", f"an h{now} comes {came}, so an h{level + 1} is missing"))
        level = now

    for line, image in page.images:
        if len(image.get("alt", "").split()) < 4:
            problems.append((line, "alt-text", f"say what is in {image.get('src')!r}, in four words or more"))

    used: set[str] = set()
    for line, url in [(n, i.get("src", "")) for n, i in page.images] + [
        (n, part.split()[0]) for n, s in page.sources for part in s.get("srcset", "").split(",") if part.strip()
    ]:
        name = url.removeprefix("./")
        if re.match(r"(https?:)?//", url):
            problems.append((line, "elsewhere", f"{url!r} is on somebody else's server. Keep a copy in assets/"))
        elif name in sizes:
            used.add(name)
        else:
            problems.append((line, "no-file", f"there is no {url!r} here"))
    for name in sorted(sizes.keys() - used):
        problems.append((1, "unused", f"nothing shows {name!r}"))

    for theme in ("light", "dark"):
        shown = sum(sizes.get(name.removeprefix("./"), 0) for name in seen(page, theme))
        if shown > MOST_KB * 1024:
            problems.append((1, "weight", f"{shown // 1024} KB of pictures on a {theme} page. The most is {MOST_KB} KB"))

    problems += room(page)
    return sorted(problems)


def seen(page: Page, theme: str) -> set[str]:
    """What a browser downloads. A picture for this theme takes the place of the image that follows it."""
    names, instead = set(), {n: s.get("srcset", "") for n, s in page.sources if f"scheme: {theme}" in s.get("media", "")}
    for line, image in page.images:
        names.add(instead.get(line, image.get("src", "")))
    return names


def room(page: Page) -> list[Problem]:
    """The picture at the top is cut into doors. They have to add up to a room, with no gaps."""
    pieces = [(n, i) for n, i in page.images if "/room-" in i.get("src", "")]
    if not pieces:
        return []
    line, widths = pieces[0][0], [i.get("width", "") for _, i in pieces]
    if not all(re.fullmatch(r"\d+%", w) for w in widths) or sum(int(w[:-1]) for w in widths) != 100:
        return [(line, "room", f"the doors are {' + '.join(widths)} wide. They have to add up to 100%")]
    if re.search(r">\s+<", page.text[page.text.index("/room-") : page.text.rindex("/room-")]):
        return [(line, "room", "a space between two tags puts a gap in the wall. Break lines inside a tag")]
    return []


def fetch(url: str) -> tuple[int, bytes]:
    """The answer a stranger gets: signed in as nobody, after redirects. 0 is no answer."""
    status = 0
    for wait in (0, 3, 10):
        time.sleep(wait)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (readme check)"})
            with urllib.request.urlopen(request, timeout=20) as answer:
                return answer.status, answer.read()
        except urllib.error.HTTPError as error:
            status = error.code
            if status < 500 and status != 429:
                break
        except (OSError, ValueError):
            status = 0
    return status, b""


def check_live(text: str, get: Fetch = fetch) -> list[Problem]:
    links: dict[str, int] = {}
    for line, url in Page(text).links:
        if url.startswith("http"):
            links.setdefault(url, line)

    problems: list[Problem] = []
    with ThreadPoolExecutor(8) as pool:
        for (url, line), (status, _) in zip(links.items(), pool.map(get, links)):
            if status in (401, 403, 429):
                print(f"note: {url} would not say ({status})", file=sys.stderr)
            elif not 200 <= status < 300:
                problems.append((line, "dead-link", f"{url} gives {status or 'no answer'}. If it is a repository, is it public?"))

    # The site keeps a list of the games that are on it. Each should be on this page too.
    status, body = get(urljoin(SITE, "__version"))
    try:
        parts = json.loads(body).values()
        routes = [p["route"] for p in parts if isinstance(p, dict) and p.get("build", {}).get("mounted")]
        if not routes:
            raise ValueError
    except (ValueError, AttributeError, KeyError):
        return sorted([*problems, (1, "live", f"{SITE}__version does not list the games ({status or 'no answer'})")])
    linked = {url.rstrip("/") for url in links}
    for route in routes:
        if urljoin(SITE, route).rstrip("/") not in linked:
            problems.append((1, "missing-game", f"{urljoin(SITE, route)} is live, and nothing here links to it"))
    return sorted(problems)


GOOD = "# A\n\n## B\n\n![Four words of picture](./assets/a.png) [text](https://ha.ggis.xyz/)\n"
ROOM = '<p><a href="#"\n  ><img width="{}" src="./assets/room-1.png" alt="a door in a wall"></a{}><a href="#"><picture><img width="60%" src="./assets/room-2.png" alt="a door in a wall"></picture></a></p>'
SITE_NOW = {
    "https://ha.ggis.xyz/": (200, b""),
    "https://ha.ggis.xyz/__version": (200, b'{"schema": 1, "hub": {"git": {}}, "a": {"route": "/a/", "build": {"mounted": true}}, "b": {"route": "/b/", "build": {"mounted": false}}}'),
    "https://ha.ggis.xyz/a": (200, b""),
    "https://github.com/x/private": (404, b""),
    "https://shy.example": (403, b""),
}


def selftest() -> int:
    a, both = {"assets/a.png": 1}, {"assets/room-1.png": 1, "assets/room-2.png": 1}
    link = "[game](https://ha.ggis.xyz/a) "

    def live(text: str) -> list[Problem]:
        return check_live(text, lambda url: SITE_NOW.get(url, (0, b"")))

    cases: list[tuple[str, list[Problem], Collection[tuple[int, str]]]] = [
        ("a good page", check(GOOD, a), []),
        ("code is not a page", check(GOOD + "\n```sh\n#### x\n<img src='no.png'>\n```\n`![](no.png)`\n", a), []),
        ("code that never ends", check(GOOD + "\n~~~\n#### x\n", a), []),
        ("starts at h2", check("## A\n", {}), [(1, "heading")]),
        ("h1 to h3", check("# A\n### B\n# C\n## D\n", {}), [(2, "heading")]),
        ("no alt", check('# A\n\n<img\n  src="assets/a.png">\n', a), [(3, "alt-text")]),
        ("short alt", check("![a picture](assets/a.png)", a), [(1, "alt-text")]),
        ("missing file", check(GOOD.replace("a.png", "A.png"), a), [(1, "unused"), (5, "no-file")]),
        ("missing file in srcset", check(GOOD + '<source srcset="./b.png 2x, assets/a.png">', a), [(6, "no-file")]),
        ("somebody else's picture", check(GOOD + "![one two three four](https://img.shields.io/x)", a), [(6, "elsewhere")]),
        ("too heavy", check(GOOD, {"assets/a.png": MOST_KB * 1024 + 1}), [(1, "weight"), (1, "weight")]),
        ("a whole room", check(ROOM.format("40%", ""), both), []),
        ("a room that is too wide", check(ROOM.format("41%", ""), both), [(2, "room")]),
        ("a room in pixels", check(ROOM.format("40", ""), both), [(2, "room")]),
        ("a gap in the wall", check(ROOM.format("40%", "> <i></i"), both), [(2, "room")]),
        ("a room with no doors", check('<img width="100%" src="assets/room-1.png" alt="a door in a wall">', {"assets/room-1.png": 1}), []),
        ("all live", live(link + "<a href='https://shy.example'>x</a>"), []),
        ("a private repository", live(link + "\n[![pic](a.png)](https://github.com/x/private)"), [(2, "dead-link")]),
        ("a link in angle brackets", live(link + "<https://nowhere.example>"), [(1, "dead-link")]),
        ("a new game", live("[site](https://ha.ggis.xyz/)"), [(1, "missing-game")]),
        ("the site is down", check_live("", lambda _: (0, b"")), [(1, "live")]),
    ]
    failed = 0
    for name, got, want in cases:
        if [(line, rule) for line, rule, _ in got] != list(want):
            failed += 1
            print(f"selftest: {name}: wanted {want}, got {got}", file=sys.stderr)
    print(f"selftest: {len(cases) - failed} of {len(cases)} right")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", nargs="?", type=Path, default=Path("README.md"))
    parser.add_argument("--live", action="store_true", help="ask the links and the live site too")
    parser.add_argument("--selftest", action="store_true", help="check the checks, and nothing else")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    try:
        text = args.path.read_text(encoding="utf-8")
        assets = args.path.parent / "assets"
        sizes = {f"assets/{f.relative_to(assets).as_posix()}": f.stat().st_size for f in assets.rglob("*") if f.is_file()}
    except (OSError, UnicodeDecodeError) as error:
        print(f"error: cannot read {args.path}: {error}", file=sys.stderr)
        return 2
    problems = check(text, sizes) + (check_live(text) if args.live else [])
    for line, rule, message in problems:
        print(f"{args.path}:{line}: {rule}: {message}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
