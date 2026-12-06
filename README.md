[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/aurorabelle788/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1-v2/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/aurorabelle788/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1-v2/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# THE SUNDAY GLOBE — Today's News in One Image

A program that draws a single newspaper front page summing up the world news of Sunday 6 December 2026: one lead story plus three smaller stories, each sourced and dated, with a UTC timeline strip and a DATE CHECK box.

## Run

```sh
python3 main.py   # writes /output/entry.png (1024x1024, deterministic)
```

Stdlib only. No network, no randomness, no clock.

## The page

- **LEAD — Ukraine hits missile-fuel plant** (The Kyiv Independent, 6 Dec 2026): strike on the sanctioned Redkino plant, Tver Oblast, overnight 6 Dec; makes cruise-missile fuel.
- **Gaza braces for another storm** (TRT World, 6 Dec 2026): new storm coming; earlier storms affected 220,000 people and damaged 103,000 tents.
- **Shark attack: remains found** (NSW Police / DW, 6 Dec 2026): human remains and part of a surfboard off Handkerchief Beach, Narooma; surfer in his 20s.
- **US shares go 23-hour tonight** (Nasdaq, 6 Dec 2026): 23-hour trading from 9pm ET tonight; Nasdaq and NYSE Arca lead.

Every story is drawn procedurally (own PNG encoder, small built-in 5x7 bitmap font, four hand-drawn scene illustrations). The DATE CHECK box names earlier-day stories deliberately left out.

## Bounty

https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1
