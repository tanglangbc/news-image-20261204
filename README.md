# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/tanglangbc/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/tanglangbc/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper front page that sums up Friday 4 December 2026's world news in a single 1024x1024 image, drawn entirely in code.

Six stories, verified against reports published on 4 December 2026:

1. **India** — Parliament passes the women's reservation / delimitation bills.
2. **Europe** — The EU accuses Meta of failing to protect users from scam ads.
3. **Britain** — Schools and hospitals to be banned from paying ransomware demands.
4. **Vatican** — An internal panel says the Church "gaslit" abuse victims.
5. **Africa** — The UN seeks $2.8 billion to fight hunger in the Horn of Africa.
6. **America** — Trump speaks at the TSMC plant groundbreaking and the Reagan defense forum.

`main.py` is Python 3.13, standard library only. It renders the page with a hand-built 5x7 bitmap font and small geometric pictograms, encodes the PNG itself (zlib + struct), and writes `entry.png`. No network, no assets, no image file is read. Running it twice produces a byte-identical image.

## Run it

```sh
python3 main.py
```

Or, to write the image elsewhere:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=NVRADX&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
