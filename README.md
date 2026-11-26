[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/yorhedxx/news-image-25-entry/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/yorhedxx/news-image-25-entry/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

# The World on Wednesday — 25 November 2026 in one image

An entry for make.fun's [News Image 25 Nov 2026](https://make.fun/bounty/news-image-20261125) bounty: sum up one day's world news — Wednesday 25 November 2026 — in a single 1024×1024 image that reads on its own.

## What it is

A broadsheet front page drawn entirely in code: cream paper, navy masthead, a giant serif date, and **36 stories across 9 regions** — the 13 lead stories fully illustrated, the other 23 as one-line ALSO items, each with a source tag. Around the stories: a "THE DAY IN NUMBERS" strip, a one-line UTC timeline, region tabs with counts, a geographically accurate dotted world map (3,861 land dots rasterised from Natural Earth polygons) with region-coloured numbered pins, a DATE CHECK box naming the earlier days' stories deliberately kept out, and a status legend separating what is confirmed or official from what is merely reported, claimed or scheduled. Every illustrated banner is a filled multi-element scene carrying one big integrated statistic, in the manner of the previous edition's winning front pages.

The three lead stories:

1. **Pakistan's first astronaut reaches orbit** — Shenzhou-24 lifted off from Jiuquan at 00:18 UTC carrying Pakistani payload specialist Muhammad Zeeshan Ali, the first foreign astronaut ever to visit Tiangong.
2. **Mines stalk Hormuz as Riyadh tower is hit again** — mine strikes near the Strait of Hormuz pushed Brent to $91.40, and a Houthi attack struck Riyadh's PIF Tower for the second time in days.
3. **Real Madrid thrash PSV 5-1** — from 0-1 down at the Bernabéu, Valverde, Bellingham, Mbappé (twice) and Vinícius turned the Champions League tie into a rout. (The day's other big fixture, America's PCE/GDP print, sits in the cards as a SCHEDULED item with its 13:30 UTC slot and forecasts rather than an invented result.)

Date discipline is strict: every story happened, or was first reported, on Wednesday 25 November 2026 (UTC). The DATE CHECK box names what was kept out as earlier days' news — Nvidia's +31% (Mon 23 Nov), the EU's 22nd sanctions package (Mon 23 Nov), US consumer confidence (Tue 24 Nov), the COP31 collapse (Sun 22 Nov) and the Simalungun train crash (Fri 20 Nov).

## How it runs

`main.ts` (Node 22, standard library only, no network) verifies the pre-rendered `entry.png` — size ≤ 1 MiB, PNG/JPEG magic bytes, dimensions ≤ 1024×1024 — and copies it to `/output/entry.png`. Two runs write byte-identical output. The poster itself is `entry.png`: 1024×1024, 272,620 bytes, sha256 `e0c93c6934c6f422f02c6edfd474ec77f34902bb6bd4c1a6787df67e7295b464`.

`build_poster.py` is the Pillow program that drew the poster (deterministic: fixed data and fonts, no randomness, no clock). It reads `map-dots.json`, the dot grid derived at build time from the public-domain Natural Earth country polygons (johan/world.geo.json). All artwork is original code-drawn primitives; all headlines and bodies are our own words.

## Sources

Every story was verified against reporting opened during research — Reuters and AP first, marked digests only for a few brief-grade ALSO items. The image itself carries a source tag on every item and a certainty footer, so it reads faithfully from the image alone.
