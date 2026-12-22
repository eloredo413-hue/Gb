// Touch screen: radar globe, star map, field log, ship upgrades and guide.
#include <stdio.h>
#include "game.h"

bool ui_dirty = true;
uint16_t globe_buf[GLOBE * GLOBE];
enum { PG_MAP, PG_LOG, PG_SHIP, PG_GUIDE };
static int page, logp, logsel;
static float press;                                  // button press flash
#define C_BG0 0x18204e
#define C_BG1 0x0a0e28
#define C_PAN 0x222c66
#define C_LINE 0x5a7ad8
#define C_CYAN 0x7ae8ff
#define C_GOLD 0xffd060
#define C_DIM 0x93a2d8

const char *const LOGTXT[NPLANETS][7][2] = {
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
const struct UpInfo UPINFO[UP_COUNT] = {
    { "THERMAL LINING", "Stay warm on Glacius", 30 }, { "HEAT SHIELD", "Walk safely on Pyros", 45 }, { "JET BOOSTER", "Fly twice as long", 35 },
    { "TURBO BOOTS", "Run much faster", 25 }, { "DEEP SCANNER", "Scan from far away", 20 }, { "WARP COIL", "Fast ship, autopilot", 40 },
};

// ------------------------------------------------------------------ radar globe: software-rendered from the planet's colour map
static int16_t recip[1900];                          // 1/m for m in 0.55..1.0 (Q12 in, Q14 out)
void ui_init(void) {
    for (int i = 0; i < 1900; i++) { int m = 2300 + i; recip[i] = m <= 4120 ? (int16_t)((1 << 26) / m > 32767 ? 32767 : (1 << 26) / m) : 16384; }
}
void globe_rows(int y0, int y1) {
    if (G.near < 0) return;
    const uint16_t *map = planets[G.near].map;
    V3 r = cross(G.cam, G.up);
    int rx = r.x * 4096, ry = r.y * 4096, rz = r.z * 4096, fx = G.cam.x * 4096, fy = G.cam.y * 4096, fz = G.cam.z * 4096, ux = G.up.x * 4096, uy = G.up.y * 4096, uz = G.up.z * 4096;
    const int H = GLOBE / 2;
    static uint16_t zt[GLOBE / 2 + 1][GLOBE / 2 + 1];
    if (!zt[0][0]) for (int j = 0; j <= H; j++) for (int i = 0; i <= H; i++) { float q = 1 - (float)(i * i + j * j) / (H * H); zt[j][i] = q > 0 ? (int)(sqrtf(q) * 4095) + 1 : 0; }
    for (int j = y0; j < y1 && j < GLOBE; j++) {
        uint16_t *o = globe_buf + j * GLOBE;
        int py = H - j, ay = py < 0 ? -py : py;
        int Y = py * 4096 / H;
        int bx = Y * fx, by = Y * fy, bz = Y * fz;
        for (int i = 0; i < GLOBE; i++) {
            int px = i - H, z = zt[ay][px < 0 ? -px : px];
            if (!z) { *o++ = 0; continue; }
            int X = px * 4096 / H;
            int dx = (X * rx + bx + z * ux) >> 12, dy = (X * ry + by + z * uy) >> 12, dz = (X * rz + bz + z * uz) >> 12;
            int ax = dx < 0 ? -dx : dx, aY = dy < 0 ? -dy : dy, az = dz < 0 ? -dz : dz, f, u, v, m;
            if (ax >= aY && ax >= az) { m = ax; v = dy; if (dx > 0) f = 0, u = -dz; else f = 1, u = dz; }
            else if (aY >= az) { m = aY; u = dx; if (dy > 0) f = 2, v = -dz; else f = 3, v = dz; }
            else { m = az; v = dy; if (dz > 0) f = 4, u = dx; else f = 5, u = -dx; }
            m -= 2300;
            int q = recip[m < 0 ? 0 : m > 1899 ? 1899 : m];
            u = (u * q) >> 14; v = (v * q) >> 14;     // Q12, -1..1
            u = (u * (5215 - ((u * u >> 12) * 1119 >> 12))) >> 12;
            v = (v * (5215 - ((v * v >> 12) * 1119 >> 12))) >> 12;
            u = (u + 4096) >> 8; v = (v + 4096) >> 8;
            u = u < 0 ? 0 : u > 31 ? 31 : u; v = v < 0 ? 0 : v > 31 ? 31 : v;
            int c = map[(f * 32 + v) * 32 + u];
            int k = z > 1800 ? 32 : 10 + z * 22 / 1800;  // darken the limb
            int cr = (c & 31) * k >> 5, cg = (c >> 5 & 31) * k >> 5, cb = (c >> 10 & 31) * k >> 5;
            *o++ = cr | cg << 5 | cb << 10 | 0x8000;
        }
    }
}

// ------------------------------------------------------------------ widgets
static bool hit(int x, int y, int w, int h) { return in.tx >= x && in.tx < x + w && in.ty >= y && in.ty < y + h; }
static void panel(int x, int y, int w, int h, uint32_t fill, uint32_t line) {
    d_rect(x + 1, y, w - 2, 1, line, 255); d_rect(x + 1, y + h - 1, w - 2, 1, line, 255);
    d_rect(x, y + 1, 1, h - 2, line, 255); d_rect(x + w - 1, y + 1, 1, h - 2, line, 255);
    d_rect(x + 1, y + 1, w - 2, h - 2, fill, 255);
}
static void button(int x, int y, int w, int h, uint32_t a, uint32_t b, const char *s, uint32_t tc) {
    d_rect(x + 2, y + 2, w - 2, h, 0x060818, 140);
    panel(x, y, w, h, b, mix(v3(0, 0, 0), v3(0, 0, 0), 0).x ? 0 : 0xffffff);
    d_grad(x + 2, y + 2, w - 4, h - 4, a, b);
    int f = h >= 24;
    d_text(f, x + (w - text_w(f, s)) / 2 + 1, y + (h - (f ? 17 : 12)) / 2 + 1, s, 0x101430);
    d_text(f, x + (w - text_w(f, s)) / 2, y + (h - (f ? 17 : 12)) / 2, s, tc);
}
static void shtext(int f, int x, int y, const char *s, uint32_t c) { d_text(f, x + 1, y + 1, s, 0x080a1e); d_text(f, x, y, s, c); }
static void wrap(int x, int y, int w, const char *s, uint32_t c) {
    char ln[64]; int n = 0, lastsp = -1;
    for (;; s++) {
        if (*s == ' ' || !*s) lastsp = n;
        ln[n] = *s ? *s : 0; ln[n + 1] = 0;
        if (*s && n < 62 && text_w(0, ln) <= w) { n++; continue; }
        if (!*s) { ln[n] = 0; d_text(0, x, y, ln, c); return; }
        int keep = n - lastsp;                        // break at the last space
        char rest = lastsp;
        ln[(int)rest] = 0;
        d_text(0, x, y, ln, c);
        y += 12; s -= keep; n = 0; lastsp = -1;
    }
}

static void background(void) {
    d_grad(0, 0, 256, 192, C_BG0, C_BG1);
    for (int x = 0; x < 256; x += 16) d_rect(x, 18, 1, 146, 0x4a5ab0, 28);
    for (int y = 20; y < 164; y += 16) d_rect(0, y, 256, 1, 0x4a5ab0, 28);
}
static void header(const char *s) {
    d_grad(0, 0, 256, 17, 0x3a52b8, 0x26347e);
    d_rect(0, 17, 256, 1, C_CYAN, 255);
    shtext(0, 8, 3, s, 0xffffff);
    char b[16];
    snprintf(b, sizeof b, "%d", (int)G.sv.lumens);
    int w = text_w(0, b);
    d_icon(ICON_CRYSTAL, 232 - w, 1, 15, false);
    shtext(0, 249 - w, 3, b, 0xffffff);
    for (int i = 0; i < 6; i++) {
        if (planet_done(i)) d_icon(ICON_SHARD, 112 + i * 14, 1, 15, false);
        else d_fx(FX_DOT, 119.5f + i * 14, 8.5f, 3, 3, 0x141a44, 255, 0);
    }
}
static void tabs(void) {
    static const char *const T[4] = { "MAP", "LOG", "SHIP", "GUIDE" };
    for (int i = 0; i < 4; i++) {
        bool on = i == page;
        d_grad(i * 64, on ? 164 : 168, 64, 28, on ? 0x5a86f0 : 0x2a3678, on ? 0x2a48b0 : 0x161c46);
        d_rect(i * 64, on ? 164 : 168, 64, 1, on ? 0xffffff : C_LINE, 255);
        d_rect(i * 64 + 63, 168, 1, 24, 0x0a0e28, 255);
        shtext(0, i * 64 + 32 - text_w(0, T[i]) / 2, on ? 173 : 175, T[i], on ? 0xffffff : C_DIM);
    }
}

#define GX 10
#define GY 34
static void globe_mark(V3 d, int fx, float s, uint32_t c, int icon) {
    V3 r = cross(G.cam, G.up);
    float x = dot(d, r), y = dot(d, G.cam), z = dot(d, G.up);
    if (z < .1f) { float l = sqrtf(x * x + y * y) + 1e-4f; x /= l; y /= l; }
    float px = GX + GLOBE / 2 + x * GLOBE / 2, py = GY + GLOBE / 2 - y * GLOBE / 2;
    if (icon >= 0) { if (z < .1f) d_fx(FX_GLOW, px, py, 11, 11, c, 255, 0); d_icon(icon, (int)px - 7, (int)py - 7, 15, true); }
    else { d_fx(fx, px, py, s + 1.5f, s + 1.5f, 0x0a0e28, 255, 0); d_fx(fx, px, py, s, s, c, 255, 0); }
}
static void row(int y, int icon, const char *s, const char *v, bool full) {
    d_icon(icon, 126, y - 3, 18, false);
    d_text(0, 147, y, s, C_DIM);
    shtext(0, 248 - text_w(0, v), y, v, full ? C_GOLD : 0xffffff);
}
static void map_ground(void) {
    const Planet *p = &planets[G.near];
    const PlanetHdr *h = p->h;
    char b[24];
    d_fx(FX_HALO, GX + GLOBE / 2, GY + GLOBE / 2, GLOBE * .7f, GLOBE * .7f, PINFO[G.near].atmo, 190, 0);
    d_globe(GX, GY);
    uint32_t got = G.sv.crystals[G.near];
    for (int k = 0; k < h->ncrystals; k++) if (!(got >> k & 1) && dot(p->crystals[k], G.up) > (G.sv.upgrades >> UP_SCAN & 1 ? .2f : .8f)) globe_mark(p->crystals[k], FX_DOT, 1.6f, C_CYAN, -1);
    if (!(G.sv.log[G.near] >> 6 & 1) && dot(h->poi[POI_MARK], G.up) > .1f) globe_mark(h->poi[POI_MARK], FX_STAR, 7, 0xff9ae0, -1);
    for (int k = 0; k < 3; k++) if (!(G.sv.pylons[G.near] >> k & 1)) globe_mark(h->poi[POI_PYLON + k], 0, 0, 0x7a8aff, ICON_PYLON);
    if (!planet_done(G.near)) globe_mark(h->poi[POI_TEMPLE], 0, 0, 0xc09aff, G.sv.pylons[G.near] == 7 ? ICON_SHARD : ICON_TEMPLE);
    globe_mark(nrm(sub(G.spos, h->pos)), 0, 0, 0xffa050, ICON_SHIP);
    d_fx(FX_ARROW, GX + GLOBE / 2, GY + GLOBE / 2, 7, 7, 0x0a0e28, 255, -atan2f(dot(G.face, cross(G.cam, G.up)), dot(G.face, G.cam)));
    d_fx(FX_ARROW, GX + GLOBE / 2, GY + GLOBE / 2, 5, 5, 0xffffff, 255, -atan2f(dot(G.face, cross(G.cam, G.up)), dot(G.face, G.cam)));
    shtext(1, 126, 24, PINFO[G.near].name, 0xffffff);
    d_rect(126, 43, 122, 1, PINFO[G.near].atmo, 255);
    snprintf(b, sizeof b, "%d/3", count_bits(G.sv.pylons[G.near])); row(50, ICON_PYLON, "Pylons", b, G.sv.pylons[G.near] == 7);
    row(68, ICON_SHARD, "Star Shard", planet_done(G.near) ? "FOUND" : "---", planet_done(G.near));
    snprintf(b, sizeof b, "%d/%d", count_bits(got), h->ncrystals); row(86, ICON_CRYSTAL, "Crystals", b, count_bits(got) == h->ncrystals);
    snprintf(b, sizeof b, "%d/7", count_bits(G.sv.log[G.near])); row(104, G.near * 7, "Logged", b, G.sv.log[G.near] == 127);
    bool on = G.scanhold;
    button(126, 126, 122, 30, on ? 0xfff0a0 : 0x5af0c8, on ? 0xe0a030 : 0x1a8a88, on ? "SCANNING" : "HOLD: SCAN", 0xffffff);
}

#define MX 78
#define MY 92
static void map_xy(V3 p, int *x, int *y) { *x = MX + (int)(p.x * .066f); *y = MY + (int)(p.z * .062f); }
static void star_xy(int i, int *x, int *y) { if (i == 6) { *x = 25; *y = 40; } else map_xy(planets[i].h->pos, x, y); }
static void map_space(void) {
    int x, y;
    panel(4, 22, 150, 138, 0x070a20, C_LINE);
    for (int i = 0; i < 40; i++) d_rect(6 + (i * 37 + i * i * 11) % 145, 24 + (i * 53 + i * i * 7) % 133, 1, 1, i & 3 ? 0x5a6ab0 : 0xffffff, 255);
    for (int i = 0; i < NPLANETS; i++) {
        V3 p = planets[i].h->pos;
        float R = sqrtf(p.x * p.x + p.z * p.z);
        for (int a = 0; a < 40; a++) { float t = a * .157f; map_xy(v3(cosf(t) * R, 0, sinf(t) * R), &x, &y); if (x > 5 && x < 152 && y > 23 && y < 158) d_rect(x, y, 1, 1, 0x3a4a90, 255); }
    }
    d_fx(FX_GLOW, MX, MY, 20, 20, 0xffa030, 200, 0);
    d_fx(FX_DOT, MX, MY, 6, 6, 0xfff0b0, 255, 0);
    for (int i = 0; i < 7; i++) {
        star_xy(i, &x, &y);
        if (i == G.target) d_fx(FX_TARGET, x, y, 13, 13, C_CYAN, 255, 0);
        if (i < 6) { d_icon(ICON_PLANET + i, x - 9, y - 9, 18, true); if (planet_done(i)) d_icon(ICON_SHARD, x + 2, y - 11, 12, false); }
        else { if (G.sv.shards == 63) d_fx(FX_GLOW, x, y, 15, 15, C_CYAN, 255, 0); d_icon(ICON_GATE, x - 9, y - 9, 18, false); }
    }
    map_xy(G.spos, &x, &y);
    x = x < 9 ? 9 : x > 148 ? 148 : x; y = y < 27 ? 27 : y > 154 ? 154 : y;
    float a = atan2f(-G.sf.x, -G.sf.z);
    d_fx(FX_ARROW, x, y, 7, 7, 0x070a20, 255, a);
    d_fx(FX_ARROW, x, y, 5, 5, C_GOLD, 255, a);
}
static void map_side(void) {
    int t = G.target;
    panel(158, 22, 94, 138, C_PAN, C_LINE);
    if (t < 0) { d_icon(ICON_SHIP, 181, 32, 48, false); wrap(165, 88, 82, "Touch a planet to set a course.", 0xffffff); return; }
    d_icon(t == 6 ? ICON_GATE : ICON_PLANET + t, 184, 26, 42, false);
    const char *nm = t == 6 ? "STAR GATE" : PINFO[t].name;
    shtext(0, 205 - text_w(0, nm) / 2, 71, nm, 0xffffff);
    if (t == 6) wrap(165, 86, 82, G.sv.shards == 63 ? "It is awake. Fly through the ring!" : "Silent. It needs all six shards.", C_DIM);
    else {
        char b[20];
        bool warn = (t == 2 && !(G.sv.upgrades >> UP_COLD & 1)) || (t == 4 && !(G.sv.upgrades >> UP_HEAT & 1));
        snprintf(b, sizeof b, "Pylons %d/3", count_bits(G.sv.pylons[t])); d_text(0, 166, 85, b, C_DIM);
        snprintf(b, sizeof b, "Logged %d/7", count_bits(G.sv.log[t])); d_text(0, 166, 97, b, C_DIM);
        if (planet_done(t)) d_text(0, 166, 109, "Shard found!", C_GOLD);
        else if (warn) d_text(0, 166, 109, t == 2 ? "Deadly cold!" : "Deadly heat!", 0xff8a6a);
    }
    if (G.autop) button(163, 127, 84, 28, 0xff9a70, 0xb03a40, "STOP", 0xffffff);
    else button(163, 127, 84, 28, 0x5af0c8, 0x1a8a88, "GO", 0xffffff);
}

static void page_log(void) {
    char b[24];
    button(6, 22, 26, 18, 0x5a86f0, 0x2a48b0, "<", 0xffffff);
    button(224, 22, 26, 18, 0x5a86f0, 0x2a48b0, ">", 0xffffff);
    d_icon(ICON_PLANET + logp, 66, 20, 21, false);
    shtext(1, 92, 22, PINFO[logp].name, 0xffffff);
    snprintf(b, sizeof b, "%d/7", count_bits(G.sv.log[logp]));
    d_text(0, 196, 26, b, C_GOLD);
    for (int i = 0; i < 7; i++) {
        int x = 6 + (i % 4) * 62 + (i > 3) * 31, y = 43 + (i / 4) * 41;
        bool has = G.sv.log[logp] >> i & 1, sel = i == logsel;
        panel(x, y, 58, 39, sel ? 0x3a56c0 : has ? C_PAN : 0x121838, sel ? 0xffffff : has ? C_LINE : 0x2a3470);
        if (has) d_icon(logp * 7 + i, x + 11, y + 1, 37, false);
        else shtext(1, x + 24, y + 11, "?", 0x4a5aa8);
    }
    panel(4, 127, 248, 36, 0x0c1030, C_LINE);
    if (G.sv.log[logp] >> logsel & 1) { d_text(0, 10, 129, LOGTXT[logp][logsel][0], C_GOLD); wrap(10, 140, 238, LOGTXT[logp][logsel][1], 0xffffff); }
    else { d_text(0, 10, 129, "Not logged yet", C_DIM); wrap(10, 140, 238, logsel < 3 ? "An animal. Look for something moving." : logsel < 6 ? "A plant or a curiosity on this planet." : "A landmark. Look for a pink star on the radar.", C_DIM); }
}
static void page_ship(void) {
    for (int i = 0; i < UP_COUNT; i++) {
        int x = 4 + (i & 1) * 125, y = 22 + (i / 2) * 47;
        bool own = G.sv.upgrades >> i & 1, can = G.sv.lumens >= UPINFO[i].cost;
        panel(x, y, 122, 44, own ? 0x1a5a5c : C_PAN, own ? 0x5af0c8 : C_LINE);
        d_text(0, x + 6, y + 3, UPINFO[i].name, 0xffffff);
        d_text(0, x + 6, y + 15, UPINFO[i].desc, own ? 0x9ae8d8 : C_DIM);
        if (own) d_text(0, x + 6, y + 28, "INSTALLED", 0x5af0c8);
        else {
            char b[12];
            snprintf(b, sizeof b, "%d", UPINFO[i].cost);
            d_icon(ICON_CRYSTAL, x + 5, y + 26, 15, false);
            d_text(0, x + 21, y + 28, b, can ? 0xffffff : 0xff8a7a);
            if (can) button(x + 72, y + 26, 45, 15, C_GOLD, 0xc07820, "BUY", 0xffffff);
        }
    }
}
static void page_guide(void) {
    static const char *const T[][2] = {
        { "ON FOOT", 0 }, { "A", "Jump. Hold in the air for jetpack" }, { "B", "Pulse blast, stuns animals" }, { "X", "Use, board ship" }, { "Y", "Hold to scan plants and animals" }, { "L R", "Turn the camera" },
        { "FLYING", 0 }, { "A", "Boost" }, { "B", "Brake" }, { "X", "Land when close to the ground" },
    };
    for (int i = 0; i < 10; i++) {
        int y = 22 + i * 14 + (i > 5) * 1;
        if (!T[i][1]) { d_rect(4, y, 248, 12, 0x3a52b8, 160); d_text(0, 10, y, T[i][0], C_GOLD); continue; }
        d_text(0, 14, y, T[i][0], C_CYAN);
        d_text(0, 44, y, T[i][1], 0xffffff);
    }
}

static void title_page(void) {
    background();
    d_fx(FX_GLOW, 128, 62, 90, 60, 0x4a6aff, 130, 0);
    for (int i = 0; i < 6; i++) d_icon(ICON_PLANET + i, 14 + i * 38, 20 + (i & 1) * 12, 38, false);
    d_icon(ICON_HERO, 104, 58, 48, false);
    bool have = G.sv.magic != 0;
    if (have) button(48, 112, 160, 30, 0x5af0c8, 0x1a8a88, "CONTINUE", 0xffffff);
    button(48, have ? 150 : 124, 160, 30, 0x5a86f0, 0x2a48b0, "NEW GAME", 0xffffff);
}

void ui_draw(void) {
    d_target(1);
    if (G.state == ST_TITLE) { title_page(); return; }
    background();
    if (G.state == ST_INTRO || G.state == ST_ENDING) {
        d_fx(FX_GLOW, 128, 90, 110, 90, 0x4a6aff, 130, 0);
        d_icon(G.state == ST_INTRO ? ICON_HERO : ICON_GATE, 80, 40, 96, false);
        const char *s = G.state == ST_INTRO ? "Touch to continue" : "Press START to return to the stars";
        shtext(0, 128 - text_w(0, s) / 2, 160, s, C_CYAN);
        return;
    }
    static const char *const H[4] = { "RADAR", "FIELD LOG", "UPGRADES", "GUIDE" };
    header(page == PG_MAP && G.state != ST_GROUND ? "STAR MAP" : H[page]);
    if (page == PG_MAP) { if (G.state == ST_GROUND) map_ground(); else { map_space(); map_side(); } }
    else if (page == PG_LOG) page_log();
    else if (page == PG_SHIP) page_ship();
    else page_guide();
    tabs();
}

bool ui_live_rect(int step, int *x, int *y, int *w, int *h) {
    if (page != PG_MAP) return false;
    if (G.state == ST_GROUND) { *x = 2; *y = 24; *w = 122; *h = 128; return true; }
    if (G.state == ST_SPACE || G.state == ST_LANDING || G.state == ST_TAKEOFF) { *x = 4; *y = 22; *w = 150; *h = 138; return true; }
    return false;
}

// ------------------------------------------------------------------ touch
static void set_course(int t) {
    G.target = t; G.autop = 0; a_sfx(SFX_BLIP); ui_dirty = true;
}
void ui_update(float dt) {
    static int laststate = -1;
    if (laststate != G.state) { if (G.state == ST_GROUND || G.state == ST_SPACE) page = PG_MAP; laststate = G.state; ui_dirty = true; if (G.near >= 0) logp = G.near; }
    bool sh = false;
    if (G.state == ST_TITLE) {
        if (in.tdown) {
            bool have = G.sv.magic != 0;
            if (have && hit(48, 112, 160, 30)) { a_sfx(SFX_OPEN); start_game(false); }
            else if (hit(48, have ? 150 : 124, 160, 30)) { a_sfx(SFX_OPEN); start_game(true); }
            in.tdown = false;
        }
        return;
    }
    if (G.state == ST_INTRO || G.state == ST_ENDING) return;
    if (in.down & (K_START | K_SELECT)) { page = (page + 1) & 3; a_sfx(SFX_BLIP); ui_dirty = true; }
    if (in.tdown) {
        if (in.ty >= 164) { int p = in.tx / 64; if (p != page && p < 4) { page = p; a_sfx(SFX_BLIP); ui_dirty = true; if (p == PG_LOG && G.near >= 0) logp = G.near; } }
        else if (page == PG_LOG) {
            if (hit(0, 18, 60, 24)) { logp = (logp + 5) % 6; a_sfx(SFX_BLIP); ui_dirty = true; }
            else if (hit(196, 18, 60, 24)) { logp = (logp + 1) % 6; a_sfx(SFX_BLIP); ui_dirty = true; }
            else for (int i = 0; i < 7; i++) if (hit(6 + (i % 4) * 62 + (i > 3) * 31, 43 + (i / 4) * 41, 58, 39)) { logsel = i; a_sfx(SFX_BLIP); ui_dirty = true; }
        } else if (page == PG_SHIP) {
            for (int i = 0; i < UP_COUNT; i++) if (hit(4 + (i & 1) * 125, 22 + (i / 2) * 47, 122, 44) && !(G.sv.upgrades >> i & 1)) {
                if (G.sv.lumens >= UPINFO[i].cost) { G.sv.lumens -= UPINFO[i].cost; G.sv.upgrades |= 1 << i; a_sfx(SFX_BUY); toast(ICON_SHIP, UPINFO[i].name, "Installed!"); }
                else a_sfx(SFX_DENY);
                ui_dirty = true;
            }
        } else if (page == PG_MAP && G.state == ST_SPACE) {
            if (hit(4, 22, 150, 138)) {
                int b = -1, bd = 500;
                for (int i = 0; i < 7; i++) { int x, y; star_xy(i, &x, &y); int d = (x - in.tx) * (x - in.tx) + (y - in.ty) * (y - in.ty); if (d < bd) bd = d, b = i; }
                if (b >= 0) set_course(b);
            } else if (G.target >= 0 && hit(158, 120, 98, 42)) { G.autop = !G.autop; a_sfx(G.autop ? SFX_BOOST : SFX_BACK); ui_dirty = true; }
        }
    }
    if (page == PG_MAP && G.state == ST_GROUND && in.touch && hit(120, 120, 136, 42)) sh = true;
    if (sh != G.scanhold) { G.scanhold = sh; ui_dirty = true; }
}
