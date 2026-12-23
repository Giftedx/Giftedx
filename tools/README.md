# Looking after the front page

[`README.md`](../README.md) is what people see at [github.com/Giftedx](https://github.com/Giftedx). It has one idea: **a game behind every door**. The picture at the top is the lobby of [ha.ggis.xyz](https://ha.ggis.xyz/), cut into pieces so that its doors are links. Anything that stands between a visitor and a door should go.

## When a game changes

1. Change the words. Everything claimed on the page should be true of what is live, not of what is planned.
2. Take the pictures again: `node tools/pictures.mjs`. It plays the live games and films them. What it needs is at the top of the file.
3. Check it: `python3 tools/check-readme.py --live`

A new door in the bothy needs a new cut in the picture. The widths are in `CUTS` in `pictures.mjs` and again in `README.md`, and they add up to 100.

## Easy to get wrong

- A space or a new line between two pieces of the room puts a gap in the wall. That is why the tags at the top break in the middle. The check catches it.
- GitHub takes out styles, scripts and most attributes. Look at the page on a branch before merging, in light and dark and on a phone.
- Every clip has a still beside it for people who have asked their computer for less motion.
- Pictures live in `assets/`, never on another server. One look at the page downloads 2 MB of them at most.
- Links go to things that a stranger can open. A private repository gives a 404, and `--live` says so.

## The check

GitHub Actions runs it on every change and every Monday morning, because the page can go out of date while nobody touches it. Each time, it compares the page with the list of games that the site keeps at [`/__version`](https://ha.ggis.xyz/__version). GitHub stops the Monday run if nothing in the repository changes for 60 days, and anyone who looks after the repository can switch the whole workflow off. If there are no runs, the Actions tab has a button to start it again.
