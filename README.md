[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/huahhhas/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/huahhhas/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Picture — Friday 4 December 2026

A small Python program (standard library only, no network access at run
time, deterministic output) that draws one 1024×1024 picture summarising
the world news of Friday 4 December 2026.

## The six stories

1. **Kim heads home** — North Korea's leader ends his first state visit
   to China in 44 years.
2. **India's women bill** — Parliament passes women's reservation and
   delimitation bills.
3. **Huang grilled** — Nvidia chief Jensen Huang faces the US Senate over
   China chip ties.
4. **Record El Niño** — the strongest ever recorded, set to peak this
   winter, the UN says.
5. **Ukraine hit again** — Russia strikes Ukraine for a third straight day.
6. **Hunger appeal** — the UN seeks $2.8bn to fight famine in the Horn of
   Africa.

## Run it

```sh
python3 main.py
```

This writes `/output/entry.png` (or `./entry.png` when `/output` does not
exist). Running it twice produces a byte-identical PNG.

## How it works

`main.py` draws everything itself: a built-in 5×7 bitmap font for all text,
simple shapes (rectangles, circles, lines, triangles) for the six
pictograms — an armoured train, a parliament building, a computer chip,
a sun over waves, a shield, and a bowl of food with wheat — and a
hand-rolled PNG encoder built on `zlib`. No images are copied or fetched.

## Licence

MIT — see [LICENSE](LICENSE).
