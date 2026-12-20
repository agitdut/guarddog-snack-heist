# Guard Dog Snack Heist

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB.svg)
[![make.fun](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/agitdut/guarddog-snack-heist/rank.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/agitdut/guarddog-snack-heist/reward.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)

One wordless picture: the world's worst guard dog — cap, collar and
gold star all present and correct — proudly boosting a tiny raccoon
up to the kitchen counter so it can raid the cookie jar, tongue out,
tail wagging, absolutely certain this is what guarding means. The
raccoon, cheeks already stuffed, reaches for more.

## Run

```sh
python3 main.py
# writes /output/entry.png (1024x1024)
```

The program is standard-library only and fully deterministic: every
run writes a byte-identical PNG. The scene is drawn procedurally —
flat cartoon shapes rasterised by a small scanline renderer at twice
the final size, then box-downscaled for smooth edges — so there are
no image assets, no fonts and no lettering of any kind in the frame.

## How the gag is staged

The joke has to read at a glance, so the composition is one clear
triangle: the beaming dog on the left, its paw held flat as a
platform, and the raccoon standing on that paw mid-reach into the
open cookie jar. Everything else is kept quiet — a night window, a
tile backsplash, plain cabinets — while the details sell the story:
the guard cap and star say what the dog is supposed to be doing, the
hearts and wagging tail say how it feels about the opposite, and the
bulging cheeks, spilled cookies and one cookie tumbling off the
counter say how the heist is going.

## License

MIT — see [LICENSE](LICENSE).
