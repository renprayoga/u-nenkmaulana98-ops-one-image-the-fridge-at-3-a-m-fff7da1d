# The Fridge at 3 A.M. — Secret Night Gym

[![Bounty](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/renprayoga/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/renprayoga/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One image of a fridge's secret 3 a.m. night life: while the house
sleeps, the food hits the gym. A heroic egg in a red headband strains
under a huge barbell, sweat flying; the milk carton coaches with a
whistle, a towel, and a raised fist; the cheese wedge skips rope
beside them. The wall clock reads exactly 3:00, the fridge bulb glows
against the dark kitchen, and a crescent moon hangs outside.

## How it is made

`main.py` (Python standard library only) draws the whole scene with a
small scanline rasterizer — polygons, ellipses, thick lines and arcs —
on a 2x supersampled canvas, box-downsamples it for anti-aliasing, and
writes a 1024x1024 PNG to `/output/entry.png`. No image assets, no
network, no third-party packages.

## Run

```sh
python3 main.py
```
