# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/qq7605769-a11y/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/qq7605769-a11y/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-image summary of the world's news of Thursday 3 December 2026,
entered in make.fun's news-image-20261203 competition.

## The image

`entry.png` is a newspaper front page:

- **Russia strikes Kyiv, German embassy hit** (Europe · War)
- **Senate passes Epstein files bill unanimously** (America · Politics)
- **Kim wraps up first state visit to China** (Asia · Diplomacy)
- **Nvidia's Huang faces the Senate today** (Technology · Chips)

plus an "Also today" strip with the Pentagon's confirmation of China's
orbital kinetic space weapon test, California's record storm flooding,
the migrant boat capsized off Mauritania, and tributes continuing for
Warren Buffett. The date it sums up is in the masthead: Thursday,
3 December 2026.

## The program

`main.py` (Python 3.13, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (`/output` by default), byte for byte,
and verifies the copy. It needs no network and writes identical bytes
on every run.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
