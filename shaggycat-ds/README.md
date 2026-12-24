# Shaggy Cat for Nintendo DS

Two games with the same tuxedo cat, new pictures and new music. They keep the worlds of the Game Boy games and take the bright, rounded look of DS platform games. All characters, pictures and tunes are original.

## New Shaggy Cat (`new/newshaggycat.nds`): 2.5D
The cat and the Rat King are 3D models; the worlds, the ground, blocks, fish, scenery and the ground of the world map are pictures rendered beforehand from detailed scenes (`tools/art/`, made with Blender; the finished pictures lie in `art/`, so building needs no Blender), and enemies are sprites made from detailed 3D models (`tools/sprites.py`). The castle, houses, trees, mountains and boats on the world map are real 3D models that carry the light of those scenes in their pictures (`tools/art/mapbake.py`, `tools/mapmodels.py`; `tools/mapcheck.py` tests that nothing stands inside anything else). The second stage of every world is played at night. 6 worlds, 12 stages and the Rat King, 36 golden fish, an island map in 3D, and a spare item to drop from the lower screen.

| Button | |
|---|---|
| Left, Right | walk |
| A | jump, off walls too |
| B | swipe; hold it to run |
| Down | crouch; in the air: pounce |
| Start | pause |

## Shaggy Cat 3D (`3d/shaggycat3d.nds`): out of the box
The worlds again as open places. Cardboard boxes in the yard lead to a garden hill, a giant house, a harbor, the rooftops, a snowy hill, a cellar and the Rat King. 37 golden fish, 6 in each place and one for the crown.

| Button | |
|---|---|
| D-pad | run |
| B | jump; again right on landing: a higher one, and a somersault as the third |
| A | swipe, he turns to whatever is near; while running or in the air: dive |
| A, then B | up again out of a dive |
| R | crouch; in the air: land with a bang |
| R, then B | backflip; while running: long jump |
| B at a wall | wall jump |
| L | camera behind the cat |
| X, Y | turn the camera |
| Select | map, list of golden fish, list of moves |
| Start | pause |

Poles, tree trunks, ivy and curtains can be climbed, ledges can be held; whoever hangs about too long slides down. In water A dives, B swims up and leaps out. The front door of the house in the yard is open: inside are a basket that heals and a shelf for the golden fish.

For testing: on the title screen of Shaggy Cat 3D hold L and R and press Select. A list of all places opens (D-pad and A, or touch one twice), and every box in the yard is open too.

Both save by themselves: to a file on a flashcard with an SD card, otherwise to the cartridge's own memory.

## Building
Needs BlocksDS with maxmod, and Python 3 with numpy, scipy, shapely and Pillow, and gcc.

    python3 tools/build_new.py && python3 tools/audio.py && python3 tools/build_3d.py && make -C new && make -C 3d

`host/` has the tests, which play with the rules of the real games: `solve.c`, `wall.c` and `kingbot.c` (2.5D: every stage and the Rat King can be won), `reach3d.c` (3D: every fish can be reached), `stuck3d.c` (3D: nothing stands in a wall) and `boss3d.c` (3D: every boss can be beaten).
Tested in emulation only, not yet on a real console.

The program part of a ROM is loaded into memory in one piece, and loaders of flash cards stop at about 2.5 MB. Courses and the two biggest models of Shaggy Cat 3D are therefore packed and unpacked when needed, and `make` stops with an error above 2.3 MB. The host tests read the unpacked courses in `3d/gen/raw`.
