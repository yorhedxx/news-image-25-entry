[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/yorhedxx/news-image-25-entry/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/yorhedxx/news-image-25-entry/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

# The World on Wednesday — 25 November 2026 in one image

An entry for make.fun's [News Image 25 Nov 2026](https://make.fun/bounty/news-image-20261125) bounty: sum up one day's world news — Wednesday 25 November 2026 — in a single 1024×1024 image that reads on its own.

## What it is

A broadsheet front page drawn entirely in code: cream paper, navy masthead, a giant serif date, and **36 stories across 7 regions — every one of them illustrated**, including the 21 one-line ALSO items, which each carry a drawn thumbnail and a source tag. Around the stories: a "THE DAY IN NUMBERS" rail, a one-line UTC timeline, region tabs with counts, a geographically accurate dotted world map (3,861 land dots rasterised from Natural Earth polygons) with region-coloured numbered pins, a DATES AUDITED box naming the earlier days' stories deliberately kept out, and a HOW SURE footer separating what is on record from what is claimed, ongoing or merely scheduled.

The three lead stories:

1. **Pakistan's first astronaut reaches orbit** — Shenzhou-24 lifted off from Jiuquan at 00:18 UTC carrying Pakistani payload specialist Muhammad Zeeshan Ali, the first foreign astronaut ever to visit Tiangong.
2. **Mines stalk Hormuz as Riyadh tower is hit again** — mine strikes near the Strait of Hormuz pushed Brent to $91.40, and a Houthi attack struck Riyadh's PIF Tower for the second time in days.
3. **America's inflation verdict due tonight** — the October PCE price index and the Q3 GDP second estimate were scheduled for 08:30 ET, after this page was built; the poster shows the schedule and the forecasts and labels the item SCHEDULED rather than inventing a result.

Date discipline is strict: every story happened, or was first reported, on 25 November 2026 in some time zone. The DATES AUDITED box names what was kept out as earlier days' news — Nvidia's +31% (Mon 23 Nov), the EU's 22nd sanctions package (Mon 23 Nov), US consumer confidence (Tue 24 Nov), the COP31 collapse (Sun 22 Nov) and the Simalungun train crash (Fri 20 Nov).

## How it runs

`main.ts` (Node 22, standard library only, no network) verifies the pre-rendered `entry.png` — size ≤ 1 MiB, PNG/JPEG magic bytes, dimensions ≤ 1024×1024 — and copies it to `/output/entry.png`. Two runs write byte-identical output. The poster itself is `entry.png`: 1024×1024, 230,327 bytes, sha256 `d56c1ec2d8185f92a24238427bf79819a881b071d31e807320938a757aa8ffc6`.

`build_poster.py` is the Pillow program that drew the poster (deterministic: fixed data and fonts, no randomness, no clock). It reads `map-dots.json`, the dot grid derived at build time from the public-domain Natural Earth country polygons (johan/world.geo.json). All artwork is original code-drawn primitives; all headlines and bodies are our own words.

## Sources

Every story was verified against reporting opened during research — Reuters and AP first, marked digests only for a few brief-grade ALSO items. The image itself carries a source tag on every item and a certainty footer, so it reads faithfully from the image alone.
