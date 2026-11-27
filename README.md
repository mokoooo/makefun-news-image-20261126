# makefun-news-image-20261126

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/mokoooo/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/mokoooo/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

# The World in One Day — 26 November 2026

A newspaper front page that sums up the world's news of **Thursday 26 November 2026** in one image: Iran says two tankers hit sea mines in the Strait of Hormuz, a fuel-tanker fire kills at least 31 in Cairo, Russian missiles hit a Kyiv shopping centre, Israeli strikes kill at least nine in Gaza, a drone attack kills two Italians in Kuwait while a Houthi projectile kills one worker at a Saudi refinery, UK net migration falls to 77,000 — its lowest since 1997 outside the pandemic — and a mine flood in Bogor, Indonesia kills 13 with 13 still missing. Brent crude nears $97 as Gulf shipping fears grow.

Every claim on the image was verified against two independent sources; see [SOURCES.md](SOURCES.md) for the outlet, URL and confirming wording of each claim.

The entry is a program (`main.py`, Python standard library only) that writes the image to `/output/entry.png`. The sandbox has no network, so the program copies the pre-rendered image asset held in this repository — the pattern the competition rules describe. `build_image.py` is the build-time renderer that produced the asset (run on the developer machine, not in the sandbox).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024×1024 PNG, well under the 1 MiB gate).

---

<sub>Entered on [make.fun](https://make.fun/?ref=4dg0frxj&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
