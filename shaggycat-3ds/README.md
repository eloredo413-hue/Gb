# Shaggy Cat for Nintendo 3DS

`roms/shaggycat3ds.cia` is **Shaggy Cat 3DS**: a 3D platform game with eight places to explore, a yard between them and a rat king at the end. `roms/shaggy-viewer.cia` shows the characters close up. Install them with FBI or a similar program.

Sound needs the DSP firmware file (`sdmc:/3ds/dspfirm.cdc`), as with other homebrew; without it the games are silent.

## Controls
| Input | Action |
|---|---|
| Circle Pad, D-pad | Move |
| B | Jump; three in a row go higher each time |
| A | Paw; dive while running; pick up |
| R | Crouch; in the air: land with a bang |
| R + B | Backflip; long jump while running |
| L, C-stick | Camera |
| SELECT | Map, list of golden fish, moves |
| START | Pause |

## Building
Needs devkitPro (libctru, citro3d, tremor, zlib), makerom, Python 3 with numpy and Pillow, and gcc.

```sh
python3 tools/build_3d.py        # models, textures, courses, light, music
make -C 3d                       # shaggycat3ds.3dsx
make -C 3d shaggycat3ds.cia
```
