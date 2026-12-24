# Smashers

An original platform fighter for the Nintendo Game Boy (DMG). Build up your
rival's damage percentage, then launch them past the edge of the screen. Each
KO costs a stock, and the last fighter with stocks left wins.

## Features
- 1P vs CPU with 3 difficulty levels and 1-5 stocks
- 3 fighters with different speed, weight, jumps, power and projectile:
  - **VOLT**: balanced robot with a fast energy bolt
  - **MOSS**: heavy brute who lobs a rock in an arc
  - **PIP**: light, fast, and has a triple jump
- Damage-scaled knockback, hitstun, hit-stop, shields that can break,
  drop-through platforms, recovery moves, off-screen indicators and sound effects

## Controls
| Input | Action |
|---|---|
| D-pad | Move |
| A | Jump / double jump |
| B | Jab (in the air: aerial strike) |
| Left/Right + B | Smash attack |
| Up + B | Up attack (in the air: recovery leap) |
| Down + B | Projectile (in the air: spike) |
| Down | Shield (Down + A on a thin platform: drop through) |
| Start | Pause |

## Play in a browser
`web/index.html` is a browser version of the same game, with touch controls for phones. It uses the ROM's own art data and the same rules. Rebuild it with `python3 tools/build_web.py` after changing the art or `web/template.html`.

## Building
Requires [GBDK-2020](https://github.com/gbdk-2020/gbdk-2020) and Python 3.

```sh
make GBDK_HOME=/path/to/gbdk   # produces smashers.gb
```

All graphics are ASCII art in `tools/gen_assets.py`, which generates
`src/assets.c` / `src/assets.h`. To preview the art as PNGs:
`python3 tools/preview.py` (needs Pillow).

Play the ROM in any Game Boy emulator (SameBoy, BGB, mGBA, PyBoy) or on real
hardware with a flash cart.

## Also in this repository

[Stardrifter](stardrifter/), a 3D planet exploration game for Game Boy Color (in 2D), Game Boy Advance, Nintendo DS, Nintendo 3DS and phones.

[Shaggy Cat](shaggycat/), a side-scrolling platform game for the original Game Boy.

[Shaggy Cat Color](shaggycat-color/) for Game Boy Color, and [Shaggy Cat Advance](shaggycat-advance/) for Game Boy Advance.

[Shaggy Cat for Nintendo DS](shaggycat-ds/) (two games) and [Shaggy Cat 3DS](shaggycat-3ds/) for Nintendo 3DS.
