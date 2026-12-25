# Shaggy Cat Advance

The Game Boy Advance version of Shaggy Cat, made in the style of the 16-bit console games. `shaggycat-advance.gba` is the finished game.

- 6 worlds (house, garden, rooftops, harbor, snowy hill, cellar), 12 stages and the Rat King; 36 golden fish to find
- scenery in three depths, see-through water and lamp light, weather, and a round curtain that closes on the cat
- the Rat King fights on a platform that tilts under his weight; he has his own throne hall and a picture for everything he does: walking, crouching, leaping, throwing, roaring, reeling
- new moves and foes: the pounce, slippery ice, frogs and bats
- a scrolling island map with a landmark for each world, on a moving sea
- 12 pieces of music for a sampled band and 18 sound effects (listen to them under OPTIONS)
- saves to battery memory and, on a SuperCard SD, also into the game's own file on the card

| Button | |
|---|---|
| Left, Right | walk |
| A | jump (hold it to go higher) |
| B | swipe; hold it to run |
| Down, in the air | pounce: breaks crates and beats robots |
| Start | pause (then Select leaves the stage) |

Hold Select while the game starts to keep it from touching the SD card.

If a cartridge's own menu leaves the sound hardware switched off, the game sets it up again by itself. OPTIONS shows the version, and next to SOUND how often that was needed.

## Building
Needs Python 3 with numpy, scipy and Pillow, and devkitARM with libgba and maxmod.

    python3 tools/build.py && python3 tools/audio.py && make

`tools/` draws every picture and writes every tune. `host/` has the tests: a solver that proves that each stage can be won and each
fish reached (`mk.sh`, `solve`), random play (`fuzz.c`), and programs that run the game in the mGBA core (`play.c`, `menu.c`, `music.c`).
Tested in emulation only, not yet on a real console.
