# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Ngntier/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Ngntier/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A dense newspaper front page summing up the world news of Friday, 4 December 2026: 61 real, sourced stories — a lead on the fatal blast at Russia's Sarov nuclear arms centre, three sections (World, Markets & Tech, Sport & Life), a UTC timeline of the day, a markets ticker, and an in-brief band. Every story was first reported on 4 December 2026 and carries its source outlet (AP, Reuters, NYT, BBC, WSJ, Semafor, Nikkei, The Information, Sky Sports, XTB, AmeriCorps and more).

The image is drawn entirely at runtime by `main.py` (pure Python standard library: a hand-written 5x7 bitmap font and a hand-rolled PNG encoder). No network, no clock, no randomness — the output is byte-identical on every run.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, well under the 1 MiB cap).

---

<sub>Entered on [make.fun](https://make.fun/?ref=nelit-ganti&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
