[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/huahhhas/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/huahhhas/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Picture — Friday 4 December 2026

One picture summing up the world news of Friday 4 December 2026, drawn by
`main.py` (Python 3, standard library only, no network access) as a
1024×1024 PNG. The program is deterministic: every run writes the same
bytes.

## Run it

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or any path you pass
```

## The six stories

The picture is a newspaper front page: a masthead naming the day, and six
story cards, each with a drawn pictogram, a short title and a caption.

1. **World passes 2°C** — November 2026 was the first month ever more
   than 2.05°C above pre-industrial levels, according to Copernicus data.
2. **Huang grilled in Senate** — Nvidia chief Jensen Huang faces US
   senators over AI chips said to have been smuggled into China.
3. **India passes women's seats law** — Parliament clears the women's
   reservation and delimitation bills.
4. **Quake shakes Turkey** — a magnitude 5.5 tremor strikes Corum
   province and is felt in Ankara.
5. **Carney drops 2030 target** — Canada abandons its 2030 climate
   target as the major projects bill advances.
6. **Nobel chief ousted** — Norway's ruling party ousts the Nobel Peace
   Prize committee chief.

Everything in the image is drawn by the program's own code: a small
raster canvas, a hand-made 5×7 bitmap font, and simple shapes. No
photographs, no borrowed images, nothing fetched at run time.

## Licence

MIT — see [LICENSE](LICENSE).
