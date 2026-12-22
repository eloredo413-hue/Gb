// Words shown in the game (same field log as the other versions)
#pragma once
static const char *const LOGTXT[6][7][2] = {
    { { "Mossback", "Slow and gentle. Whole gardens grow on its back." }, { "Pibbit", "Bounces off at the slightest sound. Very soft." }, { "Skyray", "Glides all day on warm air above the meadows." },
      { "Orbapple Tree", "Its fruit falls upward if picked too early." }, { "Spirepine", "Grows straight at the sun, which never moves." }, { "Bellbloom", "Chimes faintly when the wind blows." }, { "The Elder Tree", "Older than the Gate. Its lamps never go out." } },
    { { "Dunestrider", "Long legs keep its belly off the hot sand." }, { "Scuttler", "Walks sideways. Refuses to discuss it." }, { "Sandwing", "Sleeps under the dunes until the wind rises." },
      { "Barrel Saguaro", "Stores enough water to fill a small pond." }, { "Spinebloom", "Opens only in full daylight. Smells of toast." }, { "Old Bones", "Something enormous used to live here." }, { "The Horned Skull", "What could have hunted a beast this size?" } },
    { { "Woolback", "Its coat is warm enough to melt a doorway." }, { "Chillip", "Greets every visitor with a tiny salute." }, { "Frostray", "Leaves a trail of snow wherever it flies." },
      { "Ice Spire", "Hums at a pitch only Woolbacks can hear." }, { "Snowcap Pine", "The snow is part of the tree. Do not shake." }, { "Frostbloom", "Petals of living ice, colder than the air." }, { "Frozen Wreck", "A ship just like yours. Its log is blank." } },
    { { "Capback", "Carries its own umbrella. Rain is rare here." }, { "Sporeling", "Nobody is sure if it is a mushroom or a pet." }, { "Lantern Moth", "Its glow guides lost spores back home." },
      { "Titan Cap", "Grows a full meter every night." }, { "Pop Caps", "Three kinds that always grow together." }, { "Glowbulb", "Shines brighter the darker it gets." }, { "The Mother Cap", "Every mushroom on Mycelia began here." } },
    { { "Cinderhound", "Territorial! A pulse blast calms it down." }, { "Magmole", "Bathes in lava. Finds you rather chilly." }, { "Ashwing", "Rides the hot updrafts over the lava seas." },
      { "Ember Vent", "The planet breathing. Mind your eyebrows." }, { "Cinder Tree", "Burns forever and never seems to mind." }, { "Emberbloom", "The only flower that has to be put out." }, { "The Colossus", "It was carved to watch over the lava." } },
    { { "Shellback", "Has not hurried in four hundred years." }, { "Snapper", "Collects shiny things. Guard your crystals." }, { "Tidewing", "Follows the ships it likes. It likes yours." },
      { "Sway Palm", "Leans toward the nearest friendly face." }, { "Fire Coral", "Builds islands, one century at a time." }, { "Tidebloom", "Opens and closes with a tide of its own." }, { "The Great Shell", "Hold your ear to it and hear the stars." } },
};
static const struct { const char *name, *desc; int cost; } UPINFO[6] = {
    { "THERMAL LINING", "Stay warm on Glacius", 30 }, { "HEAT SHIELD", "Walk safely on Pyros", 45 }, { "JET BOOSTER", "Fly twice as long", 35 },
    { "TURBO BOOTS", "Run much faster", 25 }, { "DEEP SCANNER", "Scan from far away", 20 }, { "WARP COIL", "Much faster in space", 40 },
};
static const char *const INTRO[4][3] = {
    { "The Star Gate has fallen silent.", "Its six shards were flung across", "the Lumen system long ago." },
    { "Six tiny worlds. Six sealed ruins.", "Each ruin opens when its three", "pylons are awakened." },
    { "You are a Drifter: scout, scholar,", "and very far from home.", "" },
    { "Explore. Scan everything. Find the", "shards and light the Gate.", "Your journey starts at Verdara!" },
};
static const char *const CREDITS[4][2] = {
    { "The Gate is alight once more.", "Six worlds, one bridge of stars," }, { "And one very proud Drifter.", "" }, { "STARDRIFTER", "Thank you for playing!" }, { "Press START", "to return to the stars" },
};
static const char *const GUIDE[][2] = {
    { "ON FOOT", 0 }, { "A", "Jump. Hold in the air: jetpack" }, { "B", "Use, pulse blast. Hold to scan" }, { "L R", "Turn the camera" },
    { "FLYING", 0 }, { "A", "Boost" }, { "L", "Slow down near the ground" }, { "B", "Land, or brake in space" }, { "", "Climb high to leave a planet" },
};
