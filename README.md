# news-image-20261128 — The World in One Day: Saturday 28 November 2026

[![Rank](https://make.fun/badge/news-image-20261128/Dimah28/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/Dimah28/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)
[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)

Entry for the [make.fun bounty "Sum up 28 November's world news in one image"](https://make.fun/bounty/news-image-20261128) ($100, closes 30 November 2026).

## What it is

`main.py` (Python 3, stdlib only, deterministic — two runs write byte-identical
output) draws a 1024×1024 newspaper front page, "THE WORLD IN ONE DAY —
SATURDAY 28 NOVEMBER 2026", to `/output/entry.png`:

- **13 featured stories, each with its own drawn scene**, a REPORTED / CLAIM /
  ONGOING badge and a source: Kunar school blast kills 7; Russia claims 1,246
  drones downed; Saudi downs a Houthi missile over Riyadh; Israeli strike
  kills 2 MSF staff in Gaza; Liberals win Victoria in a landslide; Taiwan
  votes as China sends 33 warplanes; Germany passes a record €556bn budget;
  Mackenzie guilty over 123 cult deaths; Myanmar school airstrike kills 30+;
  Peru helicopter crash kills 8; Netanyahu offers a unity deal to Eisenkot;
  Spain votes Sunday; US disables a ship breaching the Iran blockade.
- **25 more stories** in the ALSO list — 38 dated stories in total.
- **8 region pills with counts** (Europe 10, N America 8, Asia 5, M East 6,
  Africa 3, S America 3, Oceania 2, Global 1), a **numbers band**
  (1,246 / 7 / 123 / 556BN / 33 / 14), a **day-in-order strip**, and a **world
  map with 13 numbered pins** (leader lines where pins cluster).
- **DATE CHECK strip** for stories that are NOT from 28 November: Kuwait
  strike 27 Nov, EU summit 27 Nov, Thanksgiving storms 27 Nov, Argentina
  vote 26 Nov, Jazan 26 Nov, Cairo tanker fire 26 Nov, Hasina return
  announced 24 Nov.
- All text is drawn with a **single-stroke vector font of my own design**
  (line segments only — no bitmap font, no system fonts).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # -> out/entry.png
```

Facts were checked against the day's wires (Reuters / AP / AFP / BBC) as
carried on 29 November 2026. The 1,246-drone figure is Russia's claim and is
labelled CLAIM, not fact. Scenes are drawn illustrations, not photographs.

## License

MIT — see [LICENSE](LICENSE).
