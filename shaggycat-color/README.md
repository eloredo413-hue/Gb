# Shaggy Cat Color

A platform game for the **Game Boy Color only** (an older Game Boy shows a message). The bigger, brighter follow-up to `../shaggycat`.

![Screens](shots/screens.png)

- `shaggycat-color.gbc`: the game, 256 KB, MBC5 with battery memory. It keeps the furthest stage, golden fish and best score.
- Five worlds of two stages (house, garden, rooftops, harbor, cellar), then the Rat King. Three golden fish hide in every regular stage.
- Two layers of scenery scroll behind the action; ferries and lifts; crabs and puffer fish; a world map; 11 tunes.

**Controls:** left and right walk, A jumps, B runs and swipes, Start pauses. On the map: pad moves, A enters, B goes back. Select on the title opens music, sounds and erase save.

## Building

Needs GBDK-2020, and Python with numpy and Pillow:

    python3 tools/build.py
    make GBDK_HOME=/path/to/gbdk

`tools/` draws the art and lays out the stages into `gen/`; `source/` is the game: `main.c` (engine), `foes.c` (animals, ferries, the king), `ui.c` (title, map, saving), `sound.c`.

Tested in two emulators (PyBoy and mGBA), not on real hardware.
