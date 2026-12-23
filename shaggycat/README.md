# Shaggy Cat

A side-scrolling platform game for the original Game Boy (1989), in the style of the console's early games. It also runs on Game Boy Pocket, Color and Advance.

The Rat King has stolen all the fish. Run, jump and swipe through the house, the garden, the rooftops and the cellar (two stages each), then face the king.

**Download:** [shaggycat.gb](shaggycat.gb)

| Button | |
| --- | --- |
| Left, right | walk |
| B | hold to run, press to swipe a paw |
| A | jump (hold to go higher) |
| START | pause |
| SELECT | sound test, on the title screen |

- Jump on enemies or swipe them. The robot vacuum can only be swiped, and dogs take two hits.
- Hit paw boxes from below, or swipe them: fish, milk (a heart) or an extra life.
- 50 fish give an extra life. The bell halfway is where you come back.

## Build

    python3 tools/build.py                    # pictures, stages and music into gen/ (needs numpy and Pillow)
    make GBDK_HOME=/path/to/gbdk              # GBDK-2020

64 KB cartridge (MBC1), no save memory. Tested in an emulator only, in Game Boy and Game Boy Color mode.
