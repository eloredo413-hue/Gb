// Stardrifter for Game Boy Advance: game logic, cameras and scenes.
// Map positions are 10.22 fixed-point texels that wrap by themselves; heights are 8.8 steps (18 steps per unit, 7 texels per unit).
#include <stdarg.h>
#include "engine.h"
#include "sdsave.h"
#include "soundbank.h"

const char SAVETYPE[] __attribute__((used, aligned(4))) = "SRAM_V113";
#define UNIT (7 << 22)
#define HU (18 << 8)
#define ABS(a) ((a) < 0 ? -(a) : (a))
#define SIN(a) (sintab[((a) & 0xffff) >> 5])
#define COS(a) (sintab[(((a) + 0x4000) & 0xffff) >> 5])
enum { P_START, P_TEMPLE, P_PYLON, P_MARK = 5 };
enum { UP_COLD, UP_HEAT, UP_JET, UP_BOOTS, UP_SCAN, UP_WARP, UP_COUNT };
enum { ST_TITLE, ST_INTRO, ST_SPACE, ST_FLY, ST_LAND, ST_TAKEOFF, ST_GROUND, ST_ENDING };

typedef struct { u16 day[256], dusk[256], night[256]; u8 lut[8][256]; u16 poi[6][2], crystal[20][2], spawn[21][2]; u16 nprops; s16 zero; Prop prop[]; } Planet;
static const Planet *const PL[6] = { (void *)planet0_bin, (void *)planet1_bin, (void *)planet2_bin, (void *)planet3_bin, (void *)planet4_bin, (void *)planet5_bin };
static const u16 *const MAPS[6] = { (void *)map0_bin, (void *)map1_bin, (void *)map2_bin, (void *)map3_bin, (void *)map4_bin, (void *)map5_bin };
static const char *const NAME[7] = { "VERDARA", "DUNETH", "GLACIUS", "MYCELIA", "PYROS", "AQUARIS", "STAR GATE" };
static const char *const TAG[6] = { "The Garden World", "Sea of Sand", "The Frozen Crown", "The Glowing Mire", "Heart of Fire", "A Thousand Isles" };
static const s16 SPOS[7][3] = { { 520, 0, 260 }, { -330, 40, 640 }, { -900, -50, -420 }, { 240, 60, -900 }, { -420, -20, -240 }, { 980, 30, -260 }, { 0, 420, 0 } };
static const u8 SRAD[7] = { 44, 48, 42, 40, 44, 48, 17 };
static const u8 PMUS[6] = { MUS_LUSH, MUS_DRY, MUS_COLD, MUS_ODD, MUS_FIRE, MUS_TIDE };
static const u16 MODS[] = { MUS_LIST }, SFXS[] = { SFX_LIST };
#include "text.h"

// the real sprintf needs six kilobytes of internal RAM; here only %d and %s are used
static void fmt(char *o, const char *f, ...) {
    va_list v;
    va_start(v, f);
    for (; *f; f++) {
        if (*f != '%') { *o++ = *f; continue; }
        if (*++f == 's') { for (const char *s = va_arg(v, const char *); *s; ) *o++ = *s++; continue; }
        int d = va_arg(v, int), n = 0;
        char t[12];
        if (d < 0) *o++ = '-', d = -d;
        do t[n++] = '0' + d % 10; while (d /= 10);
        while (n) *o++ = t[--n];
    }
    *o = 0;
    va_end(v);
}

typedef struct { u32 magic, crystals[6]; u8 log[6], pylons[6], shards, upgrades, visited, ended; s32 lumens, where; u32 sum; } Save;
static Save sv;
static struct { u32 x, y; s32 z; int yaw, hor; } cam;                   // terrain camera
#include "tables.h"
static EW u8 screenbuf[240 * 160] __attribute__((aligned(4)));
static u8 ybmem[128] __attribute__((aligned(128)));
#define yb (ybmem + 8)
#define NSNAP 24
static EW u8 snap[NSNAP][120] __attribute__((aligned(4)));
static u8 lut[8][256] __attribute__((aligned(4)));
static u8 full[120];
#define LODS 5
static int lod;                                                         // level of detail of the terrain, 0 is the finest
static u32 skytab[160];
static int state, st, pl, frame;                                        // st counts ticks in this state
static u32 keys, down;

// ------------------------------------------------------------------ display
static volatile int vbl, ready;
#define TICKS() (*(vu16 *)0x04000108)                                     // timer 2: 1024 cycles each, 274 per screen refresh
#define REFRESH 274
static volatile u16 shownat;                                                // when the last picture appeared
static u16 *back = (u16 *)0x0600a000;
static EW OBJATTR oam[128];
static int noam;
static EW u16 pal[256] __attribute__((aligned(4)));
static bool paldirty;
static int herof = -1, herowant = -1;
static int fadelvl, fadewhite;                                  // screen fade 0..16
static void vblank(void) {
    vbl++;
    if (ready) {
        shownat = TICKS();
        CpuFastSet(oam, OAM, 256);                                      // not DMA: this interrupts the main loop's transfers
        if (paldirty) { CpuFastSet(pal, BG_PALETTE, 128); paldirty = false; }
        if (herowant != herof) { CpuFastSet(hero_bin + herowant * 4096, (void *)0x06014000, 1024); herof = herowant; }
        REG_DISPCNT = MODE_4 | BG2_ON | OBJ_ON | OBJ_1D_MAP | (back == (u16 *)0x0600a000 ? BACKBUFFER : 0);
        REG_BLDCNT = fadelvl ? (fadewhite ? 0xbf : 0xff) : 0x0440;      // fade everything, or blend the see-through sprites
        REG_BLDALPHA = 8 | 9 << 8;
        REG_BLDY = fadelvl;
        ready = 0;
    }
    REG_IME = 1;
    mmFrame();
}
static int sdtime;                                                       // time the SD card took of this picture
static int pace = 2, lastflip, workt, terrt, calm, late, hold, wait_ = 120;
// Every picture stays up for the same number of refreshes. When the work gets close to that time the terrain is drawn
// with fewer steps; only if that is not enough does the pace go down from 30 to 20 pictures a second, and it stays there for a while.
static void govern(void) {
    static const u8 SAVED[LODS] = { 0, 15, 28, 38, 47 };                // percent of the terrain time that each level saves
    int room = pace * REFRESH - 34, full_ = terrt * 100 / (100 - SAVED[lod]);
#define AT(l) (workt + (full_ * (SAVED[lod] - SAVED[l])) / 100)
    if (hold > 0) hold--;
    workt -= sdtime;
    if (workt > room) {
        calm = 0;
        if (lod < LODS - 1) lod++;
        else if (pace == 2 && workt > 2 * REFRESH && ++late > 12) { pace = 3; late = 0; hold = wait_; if (wait_ < 1920) wait_ *= 2; while (lod && AT(lod - 1) < 3 * REFRESH - 40) lod--; }
        return;
    }
    if (++calm < 50) return;
    calm = 0; late = 0;
    if (pace == 3 && !hold && AT(LODS - 1) < 2 * REFRESH - 30) pace = 2, lod = LODS - 1;
    else if (lod && AT(lod - 1) < room - 24) lod--;
}
static void flip(void) {
    for (int i = noam; i < 128; i++) oam[i].attr0 = ATTR0_DISABLED;
    noam = 0;
    while (vbl - lastflip < pace - 1) VBlankIntrWait();
    ready = 1;
    while (ready) VBlankIntrWait();
    lastflip = vbl;
    back = back == (u16 *)0x0600a000 ? (u16 *)0x06000000 : (u16 *)0x0600a000;
}
// shape/size codes: size is width | height << 8
static void obj(int x, int y, int tile, int bank, int shape, int size, int flags) {
    if (noam >= 128 || x <= -64 || x >= 240 || y <= -64 || y >= 160) return;
    OBJATTR *o = &oam[noam++];
    o->attr0 = (y & 255) | shape << 14 | (bank < 0 ? 1 << 13 : 0) | (flags & 2 ? 1 << 10 : 0);
    o->attr1 = (x & 511) | size << 14 | (flags & 1 ? 1 << 12 : 0);
    o->attr2 = tile | (bank < 0 ? 0 : bank << 12);
}
enum { T_HERO = 512, T_HEART = 640, T_EMPTY = 644, T_CRYS = 648, T_PYLON = 652, T_TEMPLE = 656, T_SHIP = 660, T_SHARD = 664, T_SHADOW = 668, T_STAR = 676, T_GLOW = 680, T_FLAME = 684, T_PUFF = 688, T_RING = 692, T_DOT = 696, T_CAN = 704 };
#define FXBANK 9
#define TXBANK 10
static void icon(int x, int y, int t) { obj(x, y, t, t < T_PYLON ? 7 : t < T_SHADOW ? 8 : FXBANK, 0, 1, 0); }

// ------------------------------------------------------------------ text
static int glyph(int f, int c, const u8 **src) {
    c -= 32;
    if (f) { if (c >= 60) c -= 32; *src = font_bin + (60 + c / 15 * 17) * 256 + c % 15 * 17; }
    else *src = font_bin + c / 21 * 12 * 256 + c % 21 * 12;
    return FONT_ADV[f][c];
}
static int textw(int f, const char *s) { int w = 0; const u8 *g; while (*s) w += glyph(f, *s++, &g); return w; }
// text on hardware sprites: canvases of 64x32 or 32x16 pieces
static const struct { u16 tile, w, h, ow, oh; } CAN[4] = { { T_CAN, 192, 32, 64, 32 }, { 840, 192, 32, 64, 32 }, { 800, 128, 16, 32, 16 }, { 832, 32, 16, 32, 16 } };
static EW u32 canbuf[192 * 32 / 8];
static EW char canstr[4][80];
static HOT void can_text(int k, int f, int x, int y, const char *s, int col) {   // col: 3 white, 6 gold, 9 cyan
    int hh = f ? 17 : 12, sh = CAN[k].ow == 64 ? 6 : 5, om = CAN[k].ow - 1, tn = CAN[k].ow * CAN[k].oh >> 6, w = CAN[k].w, h = CAN[k].h;
#define PX4(X, Y, C) do { int X_ = X, Y_ = Y; if ((u32)X_ < (u32)w && (u32)Y_ < (u32)h) { u32 *p_ = &canbuf[((X_ >> sh) * tn + (Y_ >> 3) * ((om + 1) >> 3) + ((X_ & om) >> 3)) * 8 + (Y_ & 7)]; int s_ = (X_ & 7) * 4; *p_ = (*p_ & ~(15u << s_)) | (u32)(C) << s_; } } while (0)
    for (; *s; s++) {
        int c = *s - 32;
        const u8 *g;
        int gi = c;
        if (f) { if (gi >= 60) gi -= 32; int q = gi * 137 >> 11; g = font_bin + (60 + q * 17) * 256 + (gi - q * 15) * 17; }
        else { int q = gi * 98 >> 11; g = font_bin + q * 12 * 256 + (gi - q * 21) * 12; }
        if (c) {
            for (int j = 0; j < hh; j++) for (int i = 0; i < hh; i++) if (g[j * 256 + i] > 1) { PX4(x + i, y + j + 1, 1); PX4(x + i + 1, y + j + 1, 1); }
            for (int j = 0; j < hh; j++) for (int i = 0; i < hh; i++) { int v = g[j * 256 + i]; if (v) PX4(x + i, y + j, v > 2 ? col : v == 2 ? col - 1 : 1); }
        }
        x += FONT_ADV[f][gi];
    }
}
static struct { int k, x, xb, col, colb, f; const char *p; char a[48], b[64]; } job = { .k = -1 };     // one canvas at a time is drawn, a few letters per picture
static bool canok[4];
static bool can_new(int k, const char *key) {
    if (!strcmp(canstr[k], key)) return false;
    strcpy(canstr[k], key);
    memset(canbuf, 0, sizeof canbuf);
    return true;
}
static void can_box(int k, int bw) {
    int sh = CAN[k].ow == 64 ? 6 : 5, om = CAN[k].ow - 1, tn = CAN[k].ow * CAN[k].oh >> 6, w = CAN[k].w, h = CAN[k].h, x0 = (w - bw) >> 1, x1 = x0 + bw;
    for (int x = x0 & ~7; x < x1; x += 8) {                             // eight pixels at a time
        u32 m = ~0u;
        if (x < x0) m &= ~0u << (x0 - x) * 4;
        if (x1 - x < 8) m &= ~0u >> (8 - (x1 - x)) * 4;
        u32 *p = &canbuf[((x >> sh) * tn + ((x & om) >> 3)) * 8];
        for (int y = 0; y < h; y++) p[(y >> 3) * ((om + 1) >> 3) * 8 + (y & 7)] = (y == 0 || y == h - 1 ? 0xbbbbbbbb : 0xaaaaaaaa) & m;
    }
    for (int y = 2; y < h - 2; y++) { PX4(x0, y, 11); PX4(x1 - 1, y, 11); }
    for (int i = 0; i < 4; i++) { int y = i & 1 ? h - 1 - (i >> 1) : i >> 1; PX4(x0, y, 0); PX4(x0 + 1, y, 0); PX4(x1 - 1, y, 0); PX4(x1 - 2, y, 0); }
}
static void can_send(int k) { CpuFastSet(canbuf, (void *)(0x06010000 + CAN[k].tile * 32), CAN[k].w * CAN[k].h / 8); }
static void can_show(int k, int x, int y) {
    if (!canok[k]) return;
    int n = CAN[k].w / CAN[k].ow, t = CAN[k].ow * CAN[k].oh / 64;
    for (int i = 0; i < n; i++) obj(x + i * CAN[k].ow, y, CAN[k].tile + i * t, TXBANK, 1, CAN[k].ow == 64 ? 3 : 2, 0);
}
static void can_lines(int k, int f, const char *a, const char *b, int ca, int cb, bool box) {
    char key[80];
    int l = 0;
    key[l++] = '0' + box;
    for (const char *s = a; *s && l < 39; ) key[l++] = *s++;
    key[l++] = '|';
    for (const char *s = b; *s && l < 79; ) key[l++] = *s++;
    key[l] = 0;
    if (strcmp(canstr[k], key)) {
        if (job.k >= 0 && job.k != k) { canok[k] = false; return; }     // another one is being drawn
        can_new(k, key);
        canok[k] = false;
        strncpy(job.a, a, 47); strncpy(job.b, b, 63);
        int wa = textw(f, a), wb = textw(0, b), w = CAN[k].w;
        if (box) can_box(k, (wa > wb ? wa : wb) + 14 > w ? w : (wa > wb ? wa : wb) + 14);
        job.k = k; job.f = f; job.col = ca; job.colb = cb; job.p = job.a;
        job.x = (w - wa) / 2; job.xb = (w - wb) / 2;
        return;
    }
    if (job.k != k) return;
    char part[8];
    int n = 0, two = job.b[0], h = CAN[k].h;
    bool second = job.p >= job.b && job.p < job.b + sizeof job.b;
    while (n < 6 && *job.p) part[n++] = *job.p++;
    part[n] = 0;
    if (second) can_text(k, 0, job.xb, 17, part, job.colb), job.xb += textw(0, part);
    else can_text(k, job.f, job.x, two ? (job.f ? 1 : 4) : (h - 12) / 2, part, job.col), job.x += textw(job.f, part);
    if (*job.p) return;
    if (!second && two) { job.p = job.b; return; }
    can_send(k);
    job.k = -1; canok[k] = true;
}

// ------------------------------------------------------------------ helpers
static u32 rng = 0x1234567;
static u32 rnd(void) { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }
static int rr(int a, int b) { return a + (int)(rnd() >> 8) % (b - a + 1); }
static int bits(u32 v) { int n = 0; for (; v; v &= v - 1) n++; return n; }
static int clamp(int v, int a, int b) { return v < a ? a : v > b ? b : v; }
static HOT int isq(u32 v) { u32 r = 0, b = 1u << 30; while (b > v) b >>= 2; while (b) { if (v >= r + b) v -= r + b, r = (r >> 1) + b; else r >>= 1; b >>= 2; } return r; }
static int angdiff(int a, int b) { return (s16)(a - b); }
static HOT int atan2i(int y, int x) {                                       // 0..65535, 0 along +x
    int ax = ABS(x), ay = ABS(y);
    if (!ax && !ay) return 0;
    while (ax > 32000 || ay > 32000) ax >>= 1, ay >>= 1;
    int r = ax > ay ? (ay << 15) / ax : (ax << 15) / ay;
    int a = (r * 10430 >> 15) - ((r * (32768 - r) >> 15) * -2980 >> 15);     // good to half a degree
    if (ax <= ay) a = 16384 - a;
    a = a < 0 ? 0 : a;
    if (ax > ay) a = a * 8192 / 10430; else a = 16384 - (16384 - a) * 8192 / 10430;
    if (x < 0) a = 32768 - a;
    return (y < 0 ? -a : a) & 0xffff;
}
static int heading(int dx, int dy) { return atan2i(dx, -dy); }          // 0 = up the map, clockwise
static void sfx(int i) { mmEffect(SFXS[i]); }
static int curmus = -1;
static void music(int m) { if (m != curmus) { curmus = m; mmStart(MODS[m], MM_PLAY_LOOP); mmSetModuleVolume(700); } }
static bool has(int u) { return sv.upgrades >> u & 1; }
static u32 checksum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
// The save lives in the cartridge's battery memory and, on a SuperCard, also in two blocks of the game's file on the SD card
// (sdsave.c). Each copy carries a number; the highest valid one is the latest.
typedef struct { char mark[16]; Save s; u32 seq, nseq; u8 rest[512 - 16 - sizeof(Save) - 8]; } Block;
#define MARK "STARDRIFTER SAVE"
static const Block saverom[SD_SLOTS] __attribute__((used, aligned(512))) = { { .mark = MARK }, { .mark = MARK } };
static EW Block blk __attribute__((aligned(4)));
static u32 seq;
static bool sdon, dirty, unproven;
static int sdwait, sdfail;
#define CARTRAM ((vu8 *)0x0e000000)
static void save(void) {
    sv.sum = checksum();
    seq++;
    u32 t[2] = { seq, ~seq };
    for (unsigned i = 0; i < sizeof sv; i++) CARTRAM[i] = ((u8 *)&sv)[i];
    for (unsigned i = 0; i < 8; i++) CARTRAM[sizeof sv + i] = ((u8 *)t)[i];
    dirty = true;
}
static bool valid(void) { return sv.magic == 0x53444741 && sv.sum == checksum(); }
static bool load(bool skip) {
    u32 t[2];
    bool ok = false;
    memset(&blk, 0, sizeof blk);
    memcpy(blk.mark, MARK, 16);
    sdon = !skip && sd_find(((u32)saverom - 0x08000000) >> 9, (const u8 *)blk.mark);
    for (unsigned i = 0; i < sizeof sv; i++) ((u8 *)&sv)[i] = CARTRAM[i];
    for (unsigned i = 0; i < 8; i++) ((u8 *)t)[i] = CARTRAM[sizeof sv + i];
    if (valid()) ok = true, seq = t[0] == ~t[1] ? t[0] : 0;
    static EW Save best;
    best = sv;
    for (int k = 0; k < SD_SLOTS && sdon; k++) {
        const Block *q = (const Block *)sd_read(k);
        if (!q) { sdon = false; break; }
        sv = q->s;
        if (valid() && q->seq == ~q->nseq && (!ok || q->seq > seq)) ok = true, seq = q->seq, best = sv;
    }
    sv = best;
    if (!ok) memset(&sv, 0, sizeof sv);
    return ok;
}
static int sd_state(void) { return !sdon ? 0 : dirty || unproven ? 1 : 2; }
// Called right after a new picture appeared, so that the two or three thousandths of a second without interrupts disturb nothing.
static void sd_run(void) {
    sdtime = 0;
    if (!sdon || sdwait-- > 0) return;
    u16 t = TICKS();
    if (unproven) {                                                     // half a second after a save: is it really there?
        const Block *q = (const Block *)sd_read(blk.seq & 1);
        unproven = false;
        if (!q || q->seq != blk.seq || q->s.sum != blk.s.sum) { dirty = true; if (++sdfail > 3) sdon = false; } else sdfail = 0;
        sdwait = 20;
    } else if (dirty) {
        sv.sum = checksum(); blk.s = sv; blk.seq = seq; blk.nseq = ~seq;
        int k = sd_write(seq & 1, (const u32 *)&blk);
        if (k > 0) { dirty = false; unproven = true; sdwait = 15; }
        else if (k < 0 || ++sdfail > 3) sdon = false; else sdwait = 30;
    }
    sdtime = (u16)(TICKS() - t);
}
static char toasta[48], toastb[64];
static int toastt;
static char hint[32];
static void toast(const char *a, const char *b) { strcpy(toasta, a); strcpy(toastb, b); toastt = 210; }
static void go(int s) { state = s; st = 0; }

static void load_planet(int i) {
    pl = i;
    memcpy(lut, PL[i]->lut, sizeof lut);
}
static int texel(u32 x, u32 y) { return MAPS[pl][(y >> 22) << 10 | x >> 22]; }
static HOT int ground(u32 x, u32 y) {                                       // smooth height, 8.8 steps
    x -= 1 << 21; y -= 1 << 21;
    int i = x >> 22, j = y >> 22, fx = (x >> 14) & 255, fy = (y >> 14) & 255, i1 = (i + 1) & 1023, j1 = (j + 1) & 1023;
    const u16 *m = MAPS[pl];
    int a = m[j << 10 | i] >> 8, b = m[j << 10 | i1] >> 8, c = m[j1 << 10 | i] >> 8, d = m[j1 << 10 | i1] >> 8;
    a = (a << 8) + (b - a) * fx; c = (c << 8) + (d - c) * fx;
    return a + ((c - a) >> 4) * fy / 16;
}
static int water(u32 x, u32 y) { int c = texel(x, y) & 255; return pl == 2 || c < 28 || c >= 44 ? 0 : c >= 36 ? 2 : 1; }   // 1 shallow, 2 deep
static HOT int dist(u32 x, u32 y, u32 a, u32 b) { int dx = (s32)(x - a) >> 14, dy = (s32)(y - b) >> 14; dx >>= 2; dy >>= 2; return isq(dx * dx + dy * dy); }   // 448 per unit
#define DU 448

// ------------------------------------------------------------------ terrain view
#ifdef DEBUG
static int tp[8];
#define TIME(i) tp[i] = TICKS()
#else
#define TIME(i)
#endif
static int palfor = -1;                                                 // whose colours are loaded
static int mode;                                                        // which step table
static void set_palette(void) {                                         // time of day depends on where you stand
    if (palfor == pl && frame & 3) return;
    palfor = pl;
    int s = COS((cam.x >> 16) - 32768), t;                        // -16384 midnight .. 16384 noon
    const u16 *p, *q;
    if (s > 4000) t = 0; else if (s > -2500) t = (4000 - s) * 32 / 6500; else if (s > -7500) t = 32 + (-2500 - s) * 32 / 5000; else t = 64;
    if (t < 32) p = PL[pl]->day, q = PL[pl]->dusk; else p = PL[pl]->dusk, q = PL[pl]->night, t -= 32;
    pal_mix(pal, p, q, t);
    if (pl != 2) {                                                      // running water
        u16 w[16];
        for (int i = 0; i < 16; i++) w[i] = pal[28 + (i & 8) + ((i - (frame >> 3)) & 7)];
        memcpy(pal + 28, w, 32);
    }
    paldirty = true;
}
static int nightness(void) { int s = COS((cam.x >> 16) - 32768); return s > -2500 ? 0 : s < -7500 ? 16 : (-2500 - s) * 16 / 5000; }
static HOT void terrain(int roll) {
    const Step *s = steps[mode][lod];
    int n = nsteps[mode][lod], fx = SIN(cam.yaw), fy = -COS(cam.yaw), rx = COS(cam.yaw), ry = SIN(cam.yaw);
    int l1 = 118 << 8, l2 = 235 << 8, fog0 = zend[mode] * 3 / 10, fogk = (7 << 16) / (zend[mode] - fog0);
    Row r;
    memset(yb, 160, 120);
    r.dst = (u8 *)back - 2 * ((u32)yb + 1); r.roll = roll;
    for (int i = 0; i < n; i++, s++) {
        if (i % 5 == 0) memcpy(snap[i / 5], yb, 120);
        r.du = s->dz * rx >> 4; r.dv = s->dz * ry >> 4;
        r.u = cam.x + s->z * fx - r.du * 60 + (r.du >> 2);
        r.v = cam.y + s->z * fy - r.dv * 60 + (r.dv >> 2);
        r.nscale = -s->scale;
        r.base = (cam.hor << 16) + ((cam.z >> 4) + s->drop) * (s->scale >> 4) - roll * 60;
        int f = s->z < fog0 ? 0 : (s->z - fog0) * fogk >> 16;
        r.lut = lut[f > 7 ? 7 : f];
        r.line = yb;
        if (s->z < l1) { r.map = MAPS[pl]; 
            if (s->z < 32 << 8 && !roll) { r.u += r.du >> 1; r.v += r.dv >> 1; r.du <<= 1; r.dv <<= 1; r.dst -= 2; roww(&r); r.dst += 2; }
            else (s->z < 46 << 8 ? rown : f == 0 ? rowm : row0)(&r);
        }
        else if (s->z < l2) { r.map = MAPS[pl] + 1024 * 1024; row1(&r); }
        else { r.map = MAPS[pl] + 1024 * 1024 + 512 * 512; row2(&r); }
    }
    TIME(1);
    // sky
    int lo = lowest(yb);
    sky_table(skytab, cam.hor);
    for (int y = 0; y < lo; y++) DMA3COPY(&skytab[y], back + y * 120, DMA_SRC_FIXED | DMA32 | DMA_IMMEDIATE | 60);
    sky_columns(yb, skytab, lo, back);
    int nt = nightness();
    if (nt) {
        u32 h = 12345;
        for (int i = 0; i < 90; i++) {
            h = h * 1664525 + 1013904223;
            int x = (s16)((h >> 16) - cam.yaw) * 150 / 10430 + 120, y = (int)(h >> 8 & 127) - 90 + cam.hor;
            if (x < 0 || x >= 240 || y < 0 || y >= yb[x >> 1] || (int)(i & 15) >= nt) continue;
            u16 *d = back + y * 120 + (x >> 1);
            int c = i % 5 == 0 ? 45 : i & 1 ? 44 : 27;
            *d = x & 1 ? (*d & 0xff) | c << 8 : (*d & 0xff00) | c;
        }
    }
}
// world point -> screen; returns depth in 1/256 texel (0 = behind)
static HOT int project(u32 x, u32 y, int z, int *sx, int *sy) {
    int dx = (s32)(x - cam.x) >> 14, dy = (s32)(y - cam.y) >> 14, fx = SIN(cam.yaw), fy = -COS(cam.yaw);
    int zz = (dx * fx + dy * fy) >> 14, xx = (dx * -fy + dy * fx) >> 14;
    if (zz < 8 << 8 || ABS(xx) > zz * 5 / 4 + 1500) return 0;
    int u = zz >> 4;                                                    // 112 per unit
    int drop = u * u / (mode ? 408 : 327);                               // matches the step tables: 8.8 steps
    *sx = 120 + xx * 150 / zz;
    *sy = cam.hor + ((cam.z + drop - z) >> 4) * 933 / zz;
    return zz;
}

// ------------------------------------------------------------------ sprites in the world
typedef struct { u32 x, y; int z, zz, sx, sy; const Frame *f; int ppu, scale, flip; } Spr;
static EW Spr spr[72];
static u8 order[72];
static int nspr;
static HOT void put(u32 x, u32 y, int z, int set, int fr, int scale, int flip) {
    if (nspr >= 72) return;
    Spr *s = &spr[nspr];
    s->zz = project(x, y, z, &s->sx, &s->sy);
    if (!s->zz || s->zz > zend[mode]) return;
    s->f = &FRAMES[SETS[set].first + fr]; s->ppu = SETS[set].ppu; s->scale = scale; s->flip = flip;
    int i = nspr++;
    while (i > 0 && spr[order[i - 1]].zz < s->zz) order[i] = order[i - 1], i--;
    order[i] = s - spr;
}
static void facing(int rel, int n, int *k, int *fl) {                   // n views from behind to front
    int full_ = (n - 1) * 2, r = ((rel & 0xffff) * full_ + 32768) >> 16;
    if (r >= full_) r = 0;
    if (r < n) *k = r, *fl = 1; else *k = full_ - r, *fl = 0;
}
static void put_facing(u32 x, u32 y, int z, int set, int base, int n, int dir, int scale) {
    int k, fl;
    facing(dir - cam.yaw, n, &k, &fl);
    put(x, y, z, set, base + k, scale, fl);
}
static HOT void draw_sprites(int hx, int hzz) {                             // hx, hzz: the astronaut, never covered by things in front
    const Step *s = steps[mode][lod];
    int n = nsteps[mode][lod], fog0 = zend[mode] * 3 / 10, fogk = (7 << 16) / (zend[mode] - fog0);
    int i = n - 1;
    for (int j = 0; j < nspr; j++) {
        Spr *p = &spr[order[j]];
        while (i > 0 && s[i].z > p->zz) i--;
        if (p->zz < hzz - 200 && (ABS(p->sx - hx) < 40 || p->zz < 22 << 8)) continue;
        u32 step = (u32)(p->ppu * p->zz / p->scale) * 999 >> 6;
        if (step < 6000) step = 6000;
        u32 inv = 0xffffffffu / step;
        int w = p->f->w, h = p->f->h, ax = p->f->ax;
        if (p->flip) ax = w * 2 - ax;
        int left = (p->sx << 15) - (int)(ax * (inv >> 1)), top = (p->sy << 16) - (int)(p->f->ay * inv);
        if ((left >> 16) >= 120 || top >= 160 << 16 || left + (int)(w * inv) <= 0 || top + (int)(h * inv) <= 0) continue;
        int f = p->zz < fog0 ? 0 : (p->zz - fog0) * fogk >> 16;
        blit((const u16 *)(sprites_bin + p->f->off), w, h, left, top, step, inv, p->flip | (step < (lod == LODS - 1 ? 0xb000u : 0x8000u)) << 1, snap[i / 5], f ? lut[f > 7 ? 7 : f] : 0, back);
    }
    nspr = 0;
}

// ------------------------------------------------------------------ particles (hardware sprites)
typedef struct { u32 x, y; int z, vx, vy, vz; s16 life, tile; } Part;
static EW Part part[28];
static int npart;
static void emit(u32 x, u32 y, int z, int vx, int vy, int vz, int life, int tile) { part[npart] = (Part){ x, y, z, vx, vy, vz, life, tile }; npart = (npart + 1) % 28; }
static void burst(u32 x, u32 y, int z, int n, int tile) { while (n--) emit(x, y, z, rr(-40, 40) << 14, rr(-40, 40) << 14, rr(0, 160), rr(24, 50), tile); }
static void parts_run(int n) {
    for (int i = 0; i < 28; i++) if (part[i].life > 0) {
        Part *p = &part[i];
        p->life -= n; p->x += p->vx * n; p->y += p->vy * n; p->z += p->vz * n;
        int sx, sy;
        if (p->life > 0 && project(p->x, p->y, p->z, &sx, &sy) && sy < yb[clamp(sx >> 1, 0, 119)] + 60) obj(sx - 8, sy - 8, p->tile, FXBANK, 0, 1, (p->tile != T_STAR && p->tile != T_DOT) * 2);
    }
}

// ------------------------------------------------------------------ on foot
static struct { u32 x, y; int z, vz, face, cyaw, spd, fuel, heat, hurt, hp, walk; bool gnd, swim, jet; } hero;
static struct { u32 x, y; int z, yaw, spd, roll, pitch; } ship;
typedef struct { u32 x, y; int z, yaw, vyaw, timer, phase, spd; u8 sp, st; } Mob;
enum { C_IDLE, C_WANDER, C_FLEE, C_CHASE, C_STUN };
static EW Mob mob[21];
static int scan, scanp, shardt, pulse, tempz;
static u32 scanx, scany; static int scanz;
static EW struct { u32 x, y; int z; u8 r, set; } nearp[40];
static int nnear;
#define PX(a) ((u32)(a) << 16)
#define POI(k) PX(PL[pl]->poi[k][0]), PX(PL[pl]->poi[k][1])

static void spawn_mobs(void) {
    for (int i = 0; i < 21; i++) {
        Mob *m = &mob[i];
        memset(m, 0, sizeof *m);
        m->x = PX(PL[pl]->spawn[i][0]); m->y = PX(PL[pl]->spawn[i][1]);
        m->sp = i / 7; m->yaw = rnd() & 0xffff; m->timer = rr(30, 200); m->phase = rnd() & 0xffff;
        m->z = ground(m->x, m->y) + (m->sp == 2 ? 3 * HU : 0);
    }
}
static void arrive(int i) { if (pl != i) { load_planet(i); spawn_mobs(); } }
static void snap_cam(void) { cam.x = hero.x - SIN(hero.cyaw) * (33 << 8); cam.y = hero.y + COS(hero.cyaw) * (33 << 8); cam.z = hero.z + 5 * HU / 2; cam.yaw = hero.cyaw; cam.hor = 42; }
static void step_out(void) {
    go(ST_GROUND);
    hero.x = ship.x + SIN(ship.yaw + 0x5600) * (21 << 8); hero.y = ship.y - COS(ship.yaw + 0x5600) * (21 << 8);
    hero.z = ground(hero.x, hero.y);
    hero.face = hero.cyaw = ship.yaw; hero.vz = 0; hero.spd = 0; hero.fuel = 256; hero.heat = 0; hero.hp = 5; hero.hurt = 0; hero.gnd = true; hero.swim = hero.jet = false;
    scan = -1; scanp = 0; shardt = 0;
    mode = 0;
    snap_cam();
    music(PMUS[pl]);
}
static void hurt(int fx, int fy) {
    if (hero.hurt > 0) return;
    hero.hp--; hero.hurt = 80; sfx(SND_HURT);
    hero.vz = 420; hero.gnd = false;
    hero.x -= fx * 300 * 4; hero.y -= fy * 300 * 4;
}
static void near_scan(void) {
    nnear = 0;
    const Planet *p = PL[pl];
    static EW u16 ids[40];
    int cnt = cull(p->prop, p->nprops, hero.x >> 16, hero.y >> 16, 0, 0, 17 * DU, ids, 40);
    for (int j = 0; j < cnt; j++) {
        const Prop *q = &p->prop[ids[j]];
        nearp[nnear].x = PX(q->x); nearp[nnear].y = PX(q->y); nearp[nnear].set = q->set;
        int big = q->set == S_ROCK || q->set == S_ROCK_RED || q->set == S_ICE_ROCK || q->set == S_ROCK_MOSS || q->set == S_ROCK_DARK || q->set == S_SHELL_ROCK || q->set == S_VENT || q->set == S_BASALT;
        nearp[nnear].z = big;
        nearp[nnear++].r = q->solid == 1 ? q->scale : 0;
    }
}
static void push_out(u32 x, u32 y, int r) {                             // r: 448 per unit
    int dx = (s32)(hero.x - x) >> 16, dy = (s32)(hero.y - y) >> 16;
    if (ABS(dx) >= r || ABS(dy) >= r) return;
    int l = isq(dx * dx + dy * dy);
    if (l >= r || !l) return;
    hero.x += (dx * (r - l) / l) << 16; hero.y += (dy * (r - l) / l) << 16;
}
static bool try_move(int dir, int s) {                                  // s in 1/256 texel
    int fx = SIN(dir), fy = -COS(dir);
    u32 nx = hero.x + fx * s, ny = hero.y + fy * s;
    if (ground(nx + fx * 700, ny + fy * 700) - hero.z > 13 << 8) return false;
    hero.x = nx; hero.y = ny;
    return true;
}
static void find_scan(void) {
    int range = (has(UP_SCAN) ? 17 : 10) * DU, best = 1 << 30, log = sv.log[pl];
    scan = -1;
    int fx = SIN(hero.cyaw), fy = -COS(hero.cyaw);
#define TRY(X, Y, Z, id, bias) { int d = dist(X, Y, hero.x, hero.y) + bias; int ah = (((s32)((X) - hero.x) >> 16) * fx + ((s32)((Y) - hero.y) >> 16) * fy) >> 14; \
        if (d < range && d < best && ah > -600) best = d, scan = id, scanx = X, scany = Y, scanz = Z; }
    for (int i = 0; i < 21; i++) if (!(log >> mob[i].sp & 1)) TRY(mob[i].x, mob[i].y, mob[i].z + HU / 2, mob[i].sp, 0);
    for (int i = 0; i < nnear; i++) for (int s = 0; s < 3; s++) if (FLORA[pl][s] == nearp[i].set && !(log >> (s + 3) & 1)) TRY(nearp[i].x, nearp[i].y, ground(nearp[i].x, nearp[i].y) + HU, s + 3, DU);
    if (!(log >> 6 & 1)) { u32 x = PX(PL[pl]->poi[P_MARK][0]), y = PX(PL[pl]->poi[P_MARK][1]); TRY(x, y, ground(x, y) + 2 * HU, 6, -2 * DU); }
}
static void discover(int id) {
    sv.log[pl] |= 1 << id;
    int r = id == 6 ? 10 : id < 3 ? 6 : 4;
    sv.lumens += r;
    char b[40];
    if (sv.log[pl] == 127) sv.lumens += 15, strcpy(b, "Planet log complete! +15 lumens");
    else fmt(b, "Added to your log. +%d lumens", r);
    toast(LOGTXT[pl][id][0], b);
    sfx(SND_FOUND);
    scan = -1; scanp = 0;
    save();
}
static void mobs_run(int n) {
    for (int i = 0; i < 21; i++) {
        Mob *m = &mob[i];
        const Species *s = &SPECIES[pl][m->sp];
        int d = dist(m->x, m->y, hero.x, hero.y);
        if (d > 34 * DU) continue;                                      // far away: asleep
        m->timer -= n;
        bool hound = pl == 4 && m->sp == 0;
        int away = heading((s32)(m->x - hero.x) >> 16, (s32)(m->y - hero.y) >> 16);
        if (m->st == C_STUN) { if (m->timer <= 0) m->st = C_IDLE, m->timer = 60; }
        else if (hound && d < 9 * DU && state == ST_GROUND) { if (m->st != C_CHASE) sfx(SND_GROWL); m->st = C_CHASE; }
        else if (s->kind == 1 && d < 9 * DU / 2 && m->st != C_FLEE) { m->st = C_FLEE; m->timer = rr(90, 180); sfx(SND_CHIRP); }
        else if (m->timer <= 0) { m->st = m->st == C_IDLE || s->kind == 2 ? C_WANDER : C_IDLE; m->timer = rr(90, 300); m->vyaw = rr(-9000, 9000); }
        if (m->st == C_CHASE && d > 10 * DU) m->st = C_IDLE;
        int v = s->speed * 7 / 60, want = m->yaw;                       // 1/256 texel per tick
        if (m->st == C_IDLE || m->st == C_STUN) v = 0;
        if (m->st == C_FLEE) v = v * 7 / 5, want = away;
        if (m->st == C_CHASE) { want = away + 32768; v = v * 5 / 4; if (d < DU && hero.z - m->z < HU) hurt(SIN(away), -COS(away)), v = 0; }
        if (m->st == C_WANDER) { int t = m->vyaw * n >> 6; m->yaw += t; m->vyaw -= t; want = m->yaw; }
        m->yaw += clamp(angdiff(want, m->yaw), -900 * n, 900 * n);
        m->spd += (v - m->spd) * n >> 3;
        if (v) {
            int fx = SIN(m->yaw), fy = -COS(m->yaw), q = m->spd * n;
            u32 nx = m->x + fx * q, ny = m->y + fy * q;
            int g = ground(nx + fx * 1400, ny + fy * 1400);
            if (s->kind != 2 && (water(nx + fx * 1400, ny + fy * 1400) || ABS(g - m->z) > 26 << 8)) m->yaw += (i & 1 ? 700 : -700) * n;
            else m->x = nx, m->y = ny;
        }
        m->phase += n * (s->kind == 2 ? 900 : 380 + m->spd * 14);
        int g = ground(m->x, m->y);
        if (s->kind == 2) m->z += ((g + 5 * HU / 2 + (SIN(frame * 160 + i * 9000) * HU >> 15)) - m->z) * n >> 5;
        else m->z = g + (s->kind == 1 && m->spd > 6 ? ABS(SIN(m->phase >> 1)) * 5 >> 5 : 0);
    }
}
static void take_off(void) { go(ST_TAKEOFF); ship.spd = 0; ship.roll = ship.pitch = 0; sv.where = pl; save(); sfx(SND_BOOST); hero.jet = false; hint[0] = 0; }

static void hero_run(int n) {
    int ax = !!(keys & KEY_RIGHT) - !!(keys & KEY_LEFT), ay = !!(keys & KEY_UP) - !!(keys & KEY_DOWN);
    if (hero.hurt > 0) hero.hurt -= n;
    if (pulse > 0) pulse -= n;
    if (shardt > 0) {
        shardt -= n; hero.cyaw += 150 * n;
        if ((frame & 3) == 0) emit(hero.x + (rr(-30, 30) << 18), hero.y + (rr(-30, 30) << 18), hero.z + rr(1, 2) * HU, 0, 0, 90, 40, T_STAR);
        if (shardt <= 0) {
            int k = bits(sv.shards);
            char b[40];
            fmt(b, "%d of 6 found", k);
            if (k == 6) toast("THE STAR GATE AWAKENS", "Fly to it on the star map!"); else toast("STAR SHARD!", b);
        }
        return;
    }
    if (keys & KEY_L) hero.cyaw -= 400 * n;
    if (keys & KEY_R) hero.cyaw += 400 * n;
    bool mov = ax || ay;
    int want = mov ? (has(UP_BOOTS) ? 233 : 173) : 0;                   // 1/256 texel per tick
    if (hero.swim) want = want * 3 / 5;
    for (int t = 0; t < n; t++) hero.spd += (want - hero.spd) * 5 / 32 + (want > hero.spd ? 1 : want < hero.spd ? -1 : 0);
    if (mov) {
        int dir = hero.cyaw + atan2i(ax, ay);
        hero.face += clamp(angdiff(dir, hero.face), -2600 * n, 2600 * n);
        if (ax) hero.cyaw += (SIN(hero.face - hero.cyaw) * 190 >> 14) * n;
    }
    if (hero.spd > 4) {
        int s = hero.spd * n;
        if (!try_move(hero.face, s) && !try_move(hero.face + 9900, s / 2)) try_move(hero.face - 9900, s / 2);
        for (int i = 0; i < nnear; i++) if (nearp[i].r) push_out(nearp[i].x, nearp[i].y, (nearp[i].z ? 380 : 170) * nearp[i].r / 64 + 140);
        for (int k = 0; k < 3; k++) push_out(POI(P_PYLON + k), 600);
        push_out(POI(P_MARK), pl == 1 || pl == 4 ? 1100 : 720);
        push_out(POI(P_TEMPLE), sv.pylons[pl] == 7 ? 400 : 850);
        push_out(ship.x, ship.y, 850);
    }
    int g = ground(hero.x, hero.y), w = water(hero.x, hero.y);
    for (int t = 0; t < n; t++) {
        bool was = hero.gnd;
        if (t == 0 && (down & KEY_A) && hero.gnd) { hero.vz = 507; hero.gnd = false; was = false; sfx(SND_JUMP); emit(hero.x, hero.y, hero.z, 0, 0, 20, 20, T_PUFF); }
        else if (!hero.gnd && (keys & KEY_A) && hero.fuel > 0 && hero.vz < 260) {
            if (!hero.jet) sfx(SND_JET);
            hero.jet = true;
            hero.vz += 38; if (hero.vz > 322) hero.vz = 322;
            if (((frame + t) & (has(UP_JET) ? 7 : 3)) != 0) hero.fuel -= has(UP_JET) ? 2 : 5;
        } else hero.jet = false;
        hero.vz -= 19;
        hero.z += hero.vz;
        if (hero.z <= g || (was && hero.z - g < 6 << 8 && hero.vz <= 0)) {
            if (!was && hero.vz < -380) { sfx(w ? SND_SPLASH : SND_STEP); burst(hero.x, hero.y, g, 3, w ? T_RING : T_PUFF); }
            hero.z = g; hero.vz = 0; hero.gnd = true; hero.jet = false;
        } else hero.gnd = false;
        if (hero.gnd && hero.fuel < 256) hero.fuel += 5;
    }
    if (hero.jet && (frame & 1)) emit(hero.x - SIN(hero.face) * 900, hero.y + COS(hero.face) * 900, hero.z + HU / 2, 0, 0, -160, 16, T_FLAME);
    hero.swim = w == 2 && hero.gnd && pl != 4;
    if (w && pl == 4 && hero.gnd) hurt(SIN(hero.face), -COS(hero.face)), hero.vz = 640, hero.gnd = false;
    int ow = hero.walk;
    hero.walk += hero.spd * n * 11;
    if (hero.gnd && hero.spd > 60 && (ow >> 15) != (hero.walk >> 15)) { if (!w) sfx(SND_STEP); emit(hero.x, hero.y, hero.z, 0, 0, 14, w ? 26 : 16, w ? T_RING : T_PUFF); }

    int need = pl == 2 ? UP_COLD : pl == 4 ? UP_HEAT : -1;
    if (need >= 0 && !has(need)) {
        int o = hero.heat;
        hero.heat += n * 60;
        if (o < 1300 && hero.heat >= 1300) toast(pl == 2 ? "EXTREME COLD!" : "EXTREME HEAT!", pl == 2 ? "You need Thermal Lining to stay" : "You need a Heat Shield to stay");
        if (hero.heat > 65536) hero.heat = 54000, hurt(0, 0);
    }
    if (hero.hp <= 0) { fadelvl = 16; step_out(); toast("RESCUED!", "Your ship beamed you back"); sfx(SND_BACK); return; }
    const Planet *p = PL[pl];
    for (int k = 0; k < 20; k++) if (!(sv.crystals[pl] >> k & 1)) {
        u32 x = PX(p->crystal[k][0]), y = PX(p->crystal[k][1]);
        if (dist(x, y, hero.x, hero.y) < DU * 5 / 4 && ABS(hero.z - ground(x, y)) < 2 * HU) {
            sv.crystals[pl] |= 1 << k; sv.lumens += 2; sfx(SND_CRYSTAL);
            burst(x, y, hero.z + HU / 2, 7, T_STAR);
            if (bits(sv.crystals[pl]) == 20) toast("ALL CRYSTALS FOUND!", NAME[pl]);
            save();
        }
    }
    hint[0] = 0;
    bool b = down & KEY_B, used = false;
    if (dist(ship.x, ship.y, hero.x, hero.y) < DU * 7 / 2) {
        strcpy(hint, "B  Board ship"); used = true;
        hero.heat = 0;
        if (hero.hp < 5) hero.hp = 5, sfx(SND_HEAL);
        if (b) { take_off(); return; }
    }
    for (int k = 0; k < 3; k++) if (!(sv.pylons[pl] >> k & 1) && dist(POI(P_PYLON + k), hero.x, hero.y) < DU * 14 / 5) {
        strcpy(hint, "B  Awaken pylon"); used = true;
        if (b) {
            sv.pylons[pl] |= 1 << k; sv.lumens += 5; sfx(SND_PYLON);
            burst(POI(P_PYLON + k), ground(POI(P_PYLON + k)) + 3 * HU, 16, T_STAR);
            char t[40];
            fmt(t, "%d of 3 are glowing", bits(sv.pylons[pl]));
            if (sv.pylons[pl] == 7) toast("THE RUIN HAS OPENED", "Its seal is gone. Find the shard!"); else toast("PYLON AWAKENED", t);
            save();
        }
    }
    if (!(sv.shards >> pl & 1)) {
        int d = dist(POI(P_TEMPLE), hero.x, hero.y);
        if (sv.pylons[pl] == 7) {
            if (d < DU * 9 / 5) { sv.shards |= 1 << pl; sv.lumens += 20; shardt = 280; sfx(SND_SHARD); fadelvl = 12; fadewhite = 1; hint[0] = 0; save(); return; }
        } else if (d < 4 * DU && !hint[0]) strcpy(hint, "Awaken 3 pylons");
    }
    if (frame % 7 == 0 || scan < 0) find_scan();
    static int bheld;
    bheld = keys & KEY_B ? bheld + n : 0;
    if (!used && b && pulse <= 0) {                                     // tap for a pulse, hold to scan
        pulse = 36; sfx(SND_PULSE);
        for (int i = 0; i < 6; i++) emit(hero.x, hero.y, hero.z + HU / 2, SIN(i * 10923) * 9 << 6, COS(i * 10923) * 9 << 6, 0, 22, T_RING);
        for (int i = 0; i < 21; i++) if (dist(mob[i].x, mob[i].y, hero.x, hero.y) < DU * 11 / 2) { mob[i].st = C_STUN; mob[i].timer = pl == 4 && !mob[i].sp ? 360 : 150; burst(mob[i].x, mob[i].y, mob[i].z + HU, 3, T_STAR); }
    }
    if (!used && bheld > 14 && scan >= 0) {
        scanp += n;
        if (frame % 6 == 0) sfx(SND_SCAN);
        if (scanp > 57) discover(scan);
    } else scanp = 0;
    if (!hint[0] && scan >= 0 && !scanp) strcpy(hint, "Hold B to scan");
    if (frame % 3 == 0) {                                               // weather
        int a = hero.cyaw + rr(-7000, 7000), d = rr(20, 80) << 8;
        u32 x = cam.x + SIN(a) * d, y = cam.y - COS(a) * d;
        if (pl == 2) emit(x, y, hero.z + rr(2, 5) * HU, 0, 0, -120, 90, T_DOT);
        if (pl == 3) emit(x, y, hero.z + rr(0, 2) * HU, 0, 0, 22, 80, T_GLOW);
        if (pl == 4) emit(x, y, hero.z, 0, 0, 90, 70, T_FLAME);
    }
}
static void hero_cam(int n) {
    int back_ = shardt > 0 ? 27 << 8 : 33 << 8, yaw = hero.cyaw;
    cam.yaw += angdiff(yaw, cam.yaw) * clamp(n * 12, 0, 64) / 64;
    u32 x = hero.x - SIN(cam.yaw) * back_, y = hero.y + COS(cam.yaw) * back_;
    cam.x = x; cam.y = y;
    int z = hero.z + 5 * HU / 2;
    for (int s = 1; s <= 5; s++) {                                      // rise above hills that would hide the astronaut
        int d = back_ * s / 5, g = ground(hero.x - SIN(cam.yaw) * d, hero.y + COS(cam.yaw) * d) + HU / 2 + HU / 8 * s, h0 = hero.z + 5 * HU / 4;
        int nz = h0 + (g - h0) * 5 / s;
        if (nz > z) z = nz;
    }
    if (z > hero.z + 9 * HU) z = hero.z + 9 * HU;
    cam.z += (z - cam.z) * clamp(n * 9, 0, 64) / 64;
    int g = ground(cam.x, cam.y) + HU / 2;
    if (cam.z < g) cam.z = g;
    // tilt so that the astronaut stays in the lower middle
    int hor = 122 - ((cam.z - hero.z) >> 4) * 933 / back_;
    cam.hor += (clamp(hor, -60, 80) - cam.hor) * clamp(n * 9, 0, 64) / 64;
}

// ------------------------------------------------------------------ world contents
static void put_world(int range) {                                      // range: 448 per unit
    const Planet *p = PL[pl];
    int cx = cam.x >> 16, cy = cam.y >> 16, fx = SIN(cam.yaw) >> 6, fy = -COS(cam.yaw) >> 6;
    static EW u16 ids[64];
    int cnt = cull(p->prop, p->nprops, cx, cy, fx, fy, range, ids, 64);
    for (int j = 0; j < cnt; j++) {
        int i = ids[j];
        const Prop *q = &p->prop[i];
        if (SETS[q->set].ppu == 26 && dist(PX(q->x), PX(q->y), cam.x, cam.y) > range / 2) continue;
        put(PX(q->x), PX(q->y), ground(PX(q->x), PX(q->y)) - 200, q->set, 0, q->scale, i & 1);
    }
    for (int k = 0; k < 3; k++) { u32 x = PX(p->poi[P_PYLON + k][0]), y = PX(p->poi[P_PYLON + k][1]); put(x, y, ground(x, y), S_PYLON, sv.pylons[pl] >> k & 1, 64, 0); }
    u32 x = PX(p->poi[P_TEMPLE][0]), y = PX(p->poi[P_TEMPLE][1]);
    tempz = ground(x, y);
    put_facing(x, y, tempz, S_TEMPLE, 0, 5, 0, 64);
    if (sv.pylons[pl] == 7 && !(sv.shards >> pl & 1)) put(x, y, tempz + HU + (SIN(frame * 900) >> 5), S_SHARD, frame / 6 & 3, 64, 0);
    x = PX(p->poi[P_MARK][0]); y = PX(p->poi[P_MARK][1]);
    put_facing(x, y, ground(x, y), S_MARK0 + 0 + (pl ? S_MARK1 - S_MARK0 : 0) * 0 + (int[]){ 0, S_MARK1 - S_MARK0, S_MARK2 - S_MARK0, S_MARK3 - S_MARK0, S_MARK4 - S_MARK0, S_MARK5 - S_MARK0 }[pl], 0, 5, 0, 80);
    for (int k = 0; k < 20; k++) if (!(sv.crystals[pl] >> k & 1)) { x = PX(p->crystal[k][0]); y = PX(p->crystal[k][1]); if (dist(x, y, cam.x, cam.y) < range) put(x, y, ground(x, y) + HU / 3 + (SIN(frame * 700 + k * 9000) >> 5), S_CRYSTAL, (frame / 5 + k) & 3, 64, 0); }
    for (int i = 0; i < 21; i++) {
        Mob *m = &mob[i];
        if (dist(m->x, m->y, cam.x, cam.y) > range) continue;
        int dir = m->yaw + (SPECIES[pl][m->sp].kind == 3 ? 16384 : 0) + (m->st == C_STUN ? SIN(frame * 6000) >> 3 : 0);
        put_facing(m->x, m->y, m->z, SPECIES[pl][m->sp].set, (m->phase >> 14 & 3) * 5, 5, dir, 64);
    }
}
static void hud(void) {
    if (state == ST_GROUND) {
        for (int i = 0; i < 5; i++) icon(3 + i * 13, 3, i < hero.hp ? T_HEART : T_EMPTY);
        if (hero.fuel < 250) for (int i = 0; i < 5; i++) if (hero.fuel > i * 51) icon(3 + i * 7, 18, T_FLAME);
        if (hero.heat > 1300 && (hero.heat < 40000 || frame & 8)) for (int i = 0; i < 6; i++) if (hero.heat > i * 11000) icon(3 + i * 7, 28, pl == 2 ? T_GLOW : T_FLAME);
    }
    if (state == ST_GROUND || state == ST_FLY || state == ST_SPACE) {
        static char b[12];
        static int shown = -1;
        if (shown != sv.lumens) fmt(b, "%d", (int)(shown = sv.lumens));
        if (job.k < 0 && can_new(3, b)) { canok[3] = true; can_text(3, 0, 30 - textw(0, b), 2, b, 3); can_send(3); }
        can_show(3, 206, 3);
        icon(206 + 14 - textw(0, b), 2, T_CRYS);
    }
    if (state == ST_GROUND || state == ST_FLY) {                        // compass: icons slide along the top
        u32 px = state == ST_GROUND ? hero.x : ship.x, py = state == ST_GROUND ? hero.y : ship.y;
        for (int k = 0; k < 5; k++) {
            u32 x, y;
            int t;
            if (k == 4) { if (state == ST_FLY) continue; x = ship.x; y = ship.y; t = T_SHIP; }
            else if (k == 0) { if (sv.shards >> pl & 1) continue; x = PX(PL[pl]->poi[P_TEMPLE][0]); y = PX(PL[pl]->poi[P_TEMPLE][1]); t = sv.pylons[pl] == 7 ? T_SHARD : T_TEMPLE; }
            else { if (sv.pylons[pl] >> (k - 1) & 1) continue; x = PX(PL[pl]->poi[1 + k][0]); y = PX(PL[pl]->poi[1 + k][1]); t = T_PYLON; }
            int a = angdiff(heading((s32)(x - px) >> 16, (s32)(y - py) >> 16), cam.yaw);
            icon(clamp(140 + a / 220, 90, 190) - 8, 2, t);
        }
    }
    if (toastt > 0) { can_lines(0, strlen(toasta) < 17, toasta, toastb, 6, 3, true); int y = toastt > 200 ? 20 - (toastt - 200) * 4 : toastt < 10 ? 20 - (10 - toastt) * 6 : 20; can_show(0, 24, y); }
    if (hint[0] && toastt < 200) { can_lines(2, 0, hint, "", 3, 3, true); can_show(2, 56, 141); }
}
static const u8 FLIPS[2] = { 0, 1 };
static void draw_ground(int n) {
    TIME(0);
    set_palette();
    TIME(5);
    u16 tt = TICKS();
    terrain(0);
    terrt = (u16)(TICKS() - tt) + 1;
    TIME(2);
    put_world(state == ST_GROUND ? 27 * DU : 36 * DU);
    TIME(3);
    int sx, sy, zz;
    if (state == ST_GROUND) {
        put_facing(ship.x, ship.y, ship.z, S_SHIP, 0, 9, ship.yaw, 64);
        zz = project(hero.x, hero.y, hero.z, &sx, &sy);
        draw_sprites(sx, zz);
        TIME(4);
        int g = ground(hero.x, hero.y), gx, gy, k, fl, pose = 0;
        facing(hero.face - cam.yaw, 9, &k, &fl);
        if (shardt > 0) pose = H_CHEER; else if (hero.swim) pose = H_SWIM + (hero.walk >> 15 & 1);
        else if (!hero.gnd) pose = H_AIR; else if (scanp) pose = H_SCAN;
        else if (hero.spd > 20) pose = H_RUN + (hero.walk >> 13 & 7); else pose = H_IDLE + (frame >> 4 & 1);
        herowant = pose * 9 + k;
        if (zz && !(hero.hurt > 0 && frame & 2)) obj(sx - 32, sy - 59 + (hero.swim ? 5 : 0), T_HERO, -1, 0, 3, FLIPS[fl]);
        if (shardt > 0) icon(sx - 8, sy - 66, T_SHARD);
        parts_run(n);
        if (scan >= 0 && scanp) {                                       // scanning frame closes in on the target
            int ax, ay, r = 24 - scanp / 4;
            if (project(scanx, scany, scanz, &ax, &ay)) for (int i = 0; i < 4; i++) icon(ax - 8 + (SIN(frame * 900 + i * 16384) * r >> 14), ay - 8 + (COS(frame * 900 + i * 16384) * r >> 14), T_GLOW);
        }
        if (project(hero.x, hero.y, g, &gx, &gy) && !hero.swim) obj(gx - 16, gy - 8, T_SHADOW, FXBANK, 1, 2, 2);
    } else {
        draw_sprites(0, 0);
        zz = project(ship.x, ship.y, ship.z, &sx, &sy);
        int r = clamp(ABS(ship.roll) * 3 / 256, 0, 3), pt = ship.pitch > 90 ? 2 : ship.pitch < -90 ? 0 : 1, gx, gy;
        herowant = H_SHIP + pt * 4 + r;
        if (zz) obj(sx - 32, sy - 40, T_HERO, -1, 0, 3, ship.roll < 0);
        if (zz && (frame & 1) && state != ST_LAND) icon(sx - 8, sy - 14, ship.spd > 400 ? T_FLAME : T_GLOW);
        parts_run(n);
        if (project(ship.x, ship.y, ground(ship.x, ship.y), &gx, &gy) && gy > sy) obj(gx - 16, gy - 8, T_SHADOW, FXBANK, 1, 2, 2);
    }
}

// ------------------------------------------------------------------ flying low over a planet
static void fly_cam(int n, int hz) {
    int b = 46 << 8;
    cam.yaw += angdiff(ship.yaw, cam.yaw) * clamp(n * 7, 0, 64) / 64;
    cam.x = ship.x - SIN(cam.yaw) * b; cam.y = ship.y + COS(cam.yaw) * b;
    int z = ship.z + 11 * HU / 5, g = ground(cam.x, cam.y) + HU;
    if (z < g) z = g;
    cam.z += (z - cam.z) * clamp(n * 10, 0, 64) / 64;
    if (cam.z < g) cam.z = g;
    int hor = clamp(100 - ((cam.z - ship.z) >> 4) * 933 / b, -30, 90) + hz - ((ship.z - g) >> 4) * 3 / 288;
    cam.hor += (hor - cam.hor) * clamp(n * 8, 0, 64) / 64;
}
static struct { s32 x, y, z; int yaw, pitch, spd, roll, target, autop; } sp;   // in space, units << 8
static void enter_planet(int i) {
    arrive(i);
    go(ST_FLY);
    int a = 0x5000;
    ship.x = PX(PL[i]->poi[P_START][0]) - SIN(a) * (190 << 8); ship.y = PX(PL[i]->poi[P_START][1]) + COS(a) * (190 << 8);
    ship.yaw = a; ship.z = 15 * HU; ship.spd = 500; ship.roll = 0; ship.pitch = 0;
    mode = 1; cam.yaw = a; cam.z = 18 * HU; cam.hor = 40;
    fadelvl = 16; fadewhite = 1;
    music(PMUS[i]);
    toast(NAME[i], TAG[i]);
    sfx(SND_BOOST);
}
static void fly_run(int n) {
    int ax = !!(keys & KEY_RIGHT) - !!(keys & KEY_LEFT), ay = !!(keys & KEY_UP) - !!(keys & KEY_DOWN);
    ship.roll += (ax * 256 - ship.roll) * n / 12;
    ship.pitch += (ay * 256 - ship.pitch) * n / 12;
    ship.yaw += ship.roll * n * 230 >> 8;
    int want = keys & KEY_A ? 900 : keys & KEY_L ? 130 : 390;
    if (down & KEY_A) sfx(SND_BOOST);
    ship.spd += (want - ship.spd) * n / 24;
    ship.x += SIN(ship.yaw) * (ship.spd * n >> 0); ship.y -= COS(ship.yaw) * (ship.spd * n >> 0);
    ship.z += ship.pitch * n * 5 / 4;
    int g = ground(ship.x, ship.y), g2 = ground(ship.x + SIN(ship.yaw) * (24 << 8), ship.y - COS(ship.yaw) * (24 << 8));
    int m = (g > g2 ? g : g2) + 5 * HU / 2;
    if (ship.z < m) ship.z += (m - ship.z) * n / 10 + 1;
    if (ship.z < g + HU) ship.z = g + HU;
    hint[0] = 0;
    if (ship.z > 25 * HU) {                                             // up and out
        go(ST_SPACE);
        int l = isq(SPOS[pl][0] * SPOS[pl][0] + SPOS[pl][2] * SPOS[pl][2]);
        sp.x = (SPOS[pl][0] - SPOS[pl][0] * 120 / l) << 8; sp.y = SPOS[pl][1] << 8; sp.z = (SPOS[pl][2] - SPOS[pl][2] * 120 / l) << 8;
        sp.yaw = heading(SPOS[pl][0], SPOS[pl][2]) + 0x6000; sp.pitch = 0; sp.spd = 200; sp.roll = 0; sp.autop = 0;
        fadelvl = 16; fadewhite = 1;
        music(MUS_SPACE);
        return;
    }
    if (ship.z - g < 11 * HU) {
        int e = 3 << 23, lo = g, hi = g;
        for (int k = 0; k < 4; k++) { int q = ground(ship.x + (k & 1 ? e : -e), ship.y + (k & 2 ? e : -e)); if (q < lo) lo = q; if (q > hi) hi = q; }
        bool wet = water(ship.x, ship.y), ok = !wet && hi - lo < 26 << 8;
        strcpy(hint, ok ? "B  Land" : wet ? "Find dry land" : "Too steep to land");
        if (ok && (down & KEY_B)) { go(ST_LAND); sfx(SND_LAND); hint[0] = 0; }
    } else if (ship.z > 17 * HU) strcpy(hint, "Climb to leave");
    fly_cam(n, ship.pitch / 14);
}
static void land_run(int n) {
    int g = ground(ship.x, ship.y);
    if (state == ST_LAND) {
        ship.spd -= ship.spd * n / 14; ship.roll -= ship.roll * n / 12; ship.pitch -= ship.pitch * n / 12;
        ship.z += (g - ship.z) * n / 26 - 30 * n;
        if (ship.z - g < 3 * HU && frame % 2 == 0) emit(ship.x, ship.y, g, rr(-60, 60) << 14, rr(-60, 60) << 14, 40, 30, T_PUFF);
        if (ship.z <= g + 200) {
            ship.z = g;
            if (st > 50) {
                bool first = !(sv.visited >> pl & 1);
                sv.visited |= 1 << pl; sv.where = pl;
                step_out();
                fadelvl = 8; fadewhite = 0;
                if (first) sv.lumens += 5, toast("PLANET DISCOVERED!", "+5 lumens"), sfx(SND_FOUND);
                save();
            }
        }
    } else {
        if (st < 4) mode = 1, cam.yaw = ship.yaw;
        int k = st * 12;
        ship.z += (k > 900 ? 900 : k) * n * 3 / 8; ship.spd = st * 6;
        if (st < 40 && frame % 2 == 0) emit(ship.x, ship.y, g, rr(-60, 60) << 14, rr(-60, 60) << 14, 40, 30, T_PUFF);
        if (st > 90) go(ST_FLY), ship.spd = 400;
    }
    ship.x += SIN(ship.yaw) * (ship.spd * n); ship.y -= COS(ship.yaw) * (ship.spd * n);
    fly_cam(n, 0);
}

// ------------------------------------------------------------------ space
static int vfx, vfy, vfz, vrx, vrz, vux, vuy, vuz;
static void space_axes(void) {
    int cy = COS(sp.yaw), sy = SIN(sp.yaw), cp = COS(sp.pitch), sn = SIN(sp.pitch);
    vfx = sy * cp >> 14; vfy = sn; vfz = -cy * cp >> 14;
    vrx = cy; vrz = sy;
    vux = -sy * sn >> 14; vuy = cp; vuz = cy * sn >> 14;
}
static void space_view(int b, int *x, int *y, int *z, int *d) {         // b 7 = sun; units << 4
    int rx = (b < 7 ? SPOS[b][0] << 4 : 0) - (sp.x >> 4), ry = (b < 7 ? SPOS[b][1] << 4 : 0) - (sp.y >> 4), rz = (b < 7 ? SPOS[b][2] << 4 : 0) - (sp.z >> 4);
    *x = (rx * vrx + rz * vrz) >> 14; *y = (rx * vux + ry * vuy + rz * vuz) >> 14; *z = (rx * vfx + ry * vfy + rz * vfz) >> 14;
    int a = rx >> 2, c = ry >> 2, e = rz >> 2;
    *d = isq(a * a + c * c + e * e) >> 2;                               // whole units
}
static void space_palette(void) { memcpy(pal, spacepal_bin, 512); palfor = -1; paldirty = true; }
static void draw_space(void) {
    space_axes();
    int px = (sp.yaw & 0xffff) >> 6, top = clamp(192 - 80 - ((s16)sp.pitch * 1024 >> 16), 0, 384 - 160);
    int hs = (px - 120) & 1022;
    for (int y = 0; y < 160; y++) {
        const u8 *s = nebula_bin + (top + y) * 1024;
        int a = 1024 - hs;
        u16 *d = back + y * 120;
        if (a >= 240) DMA3COPY(s + hs, d, DMA16 | DMA_IMMEDIATE | 120);
        else { DMA3COPY(s + hs, d, DMA16 | DMA_IMMEDIATE | (a / 2)); DMA3COPY(s, d + a / 2, DMA16 | DMA_IMMEDIATE | (120 - a / 2)); }
    }
    struct { int x, y, z, d, b; } v[8], t;
    int n = 0;
    for (int b = 0; b < 8; b++) {
        space_view(b, &t.x, &t.y, &t.z, &t.d);
        t.b = b;
        if (t.z < 60 || ABS(t.x) > t.z * 3 + 1600) continue;
        int i = n++;
        while (i > 0 && v[i - 1].d < t.d) v[i] = v[i - 1], i--;
        v[i] = t;
    }
    for (int i = 0; i < n; i++) {
        int b = v[i].b, cx = 120 + v[i].x * 150 / v[i].z, cy = 76 - v[i].y * 150 / v[i].z;
        if (b < 6) {
            int d2 = v[i].d * v[i].d - SRAD[b] * SRAD[b], r = d2 > 100 ? SRAD[b] * 150 / isq(d2) : 400;
            if (r < 2) r = 2;
            if (r > 230) r = 230;
            if (cx + r < 0 || cx - r > 240 || cy + r < 0 || cy - r > 160) continue;
            int lx = -SPOS[b][0], lz = -SPOS[b][2];                     // sunlight seen from here
            int az = atan2i((lx * vrx + lz * vrz) >> 14, -(lx * vfx + lz * vfz) >> 14);
            int rot = (heading(sp.x / 256 - SPOS[b][0], sp.z / 256 - SPOS[b][2]) >> 8) + (frame >> 4);
            globe(cx, cy, r, rot & 255, globes_bin + b * 65536, globelut_bin + b * 256, sphereshade_bin + ((az + 2048) >> 12 & 15) * 4096, (const u16 *)spheremap_bin, half, 202 + b, back);
        } else {
            int f = 5, fl = 0, size = 290;
            if (b == 6) {
                int a = ABS(angdiff(atan2i(sp.x, sp.z), 0));
                if (a > 16384) a = 32768 - a;
                f = clamp((a + 2048) >> 12, 0, 4); size = 36;
            }
            const Frame *q = &SPACEFR[f];
            u32 step = (u32)(v[i].z >> 4) * 96 * 512 / (150 * size) * 128;
            if (step < 5000) step = 5000;
            u32 inv = 0xffffffffu / step;
            int left = (cx << 15) - (int)(q->ax * (inv >> 1)), tp = (cy << 16) - (int)(q->ay * inv);
            if ((left >> 16) >= 120 || tp >= 160 << 16 || left + (int)(q->w * inv) <= 0 || tp + (int)(q->h * inv) <= 0) continue;
            blit((const u16 *)(spacespr_bin + q->off), q->w, q->h, left, tp, step, inv, fl, full, 0, back);
        }
    }
    if (state == ST_SPACE) {                                            // dust streaming past gives the sense of speed
        for (int i = 0; i < 26; i++) {
            u32 h = i * 2654435761u;
            int z = 255 - (((h >> 8) + (sp.x + sp.z + sp.y) / 64 + frame * (2 + sp.spd / 60)) & 255), x = (int)(h & 511) - 256, y = (int)(h >> 18 & 511) - 256;
            z += 12;
            int sx = 120 + x * 60 / z, sy = 76 + y * 60 / z;
            if (sx < 0 || sx > 239 || sy < 0 || sy > 159) continue;
            back[sy * 120 + (sx >> 1)] = z < 100 ? 0x0101 : 0x2020;
        }
    }
}
static void space_run(int n) {
    int ax = !!(keys & KEY_RIGHT) - !!(keys & KEY_LEFT), ay = !!(keys & KEY_UP) - !!(keys & KEY_DOWN);
    int x, y, z, d, close = 0, cd = 1 << 30;
    for (int b = 0; b < 6; b++) { space_view(b, &x, &y, &z, &d); if (d < cd) cd = d, close = b; }
    int v;
    if (sp.autop) {
        int t = sp.target, dx = SPOS[t][0] - sp.x / 256, dy = SPOS[t][1] - sp.y / 256, dz = SPOS[t][2] + (t == 6 ? 120 : 0) - sp.z / 256, fl = isq(dx * dx + dz * dz), dd = isq(dx * dx + dy * dy + dz * dz);
        int wy = heading(dx, dz), wp = (s16)atan2i(dy, fl), ds = isq((sp.x / 256) * (sp.x / 256) + (sp.z / 256) * (sp.z / 256));
        int sun = heading(-sp.x / 256, -sp.z / 256), off = angdiff(wy, sun);
        if (ds < dd && t < 6 && ds > 10) { int w = clamp(230 * 10430 / ds, 0, 15500); if (ABS(off) < w) wy = sun + (off < 0 ? -w : w); }   // go around the sun
        if (sp.autop == 2) wy = wp = 0;                                 // in front of the gate: turn to face it
        int e = angdiff(wy, sp.yaw);
        sp.yaw += clamp(e * n / 24, -420 * n, 420 * n);
        sp.pitch = (s16)sp.pitch + ((wp > 7000 ? 7000 : wp < -7000 ? -7000 : wp) - (s16)sp.pitch) * n / 24;
        sp.roll += (clamp(e / 8, -256, 256) - sp.roll) * n / 14;
        v = ABS(e) < 6000 ? clamp(dd - (t == 6 ? 0 : 90), 14, has(UP_WARP) ? 460 : 260) : 30;
        if (t == 6 && ABS(wp) > 7000) sp.y += (wp > 0 ? v : -v) * n * 3;
        if (sp.autop == 2) v = 0, sp.x -= sp.x * n / 24, sp.y += ((420 << 8) - sp.y) * n / 24;
        if (t == 6 && sp.autop == 1 && dd < 22) sp.autop = 2;
        else if (t == 6 ? sp.autop == 2 && ABS(e) < 500 && ABS((s16)sp.pitch) < 500 : dd < 100) { sp.autop = 0; toast(NAME[t], t == 6 ? "Fly through the ring" : "Arrived. You have control"); sfx(SND_OPEN); sp.spd = t == 6 ? 0 : 26; }
        else if (ax || ay || (down & (KEY_A | KEY_B))) sp.autop = 0;
    } else {
        sp.roll += (ax * 256 - sp.roll) * n / 12;
        sp.yaw += sp.roll * n * 215 >> 8;
        sp.pitch = clamp((s16)sp.pitch + ay * 190 * n, -6600, 6600);
        if (!ay && cd > 200) sp.pitch -= (s16)sp.pitch * n / 160;
        v = keys & KEY_A ? (has(UP_WARP) ? 230 : 140) : keys & KEY_B ? 4 : 30;
        if (down & KEY_A) sfx(SND_BOOST);
    }
    sp.spd += (v - sp.spd) * n / 26 + (v > sp.spd) - (v < sp.spd);
    space_axes();
    int s = sp.spd * n;                                                 // units << 8 per tick = spd * 256 / 60
    sp.x += (vfx * s >> 14) * 4 + (vfx * s >> 16); sp.y += (vfy * s >> 14) * 4; sp.z += (vfz * s >> 14) * 4 + (vfz * s >> 16);
    int l = isq((sp.x >> 8) * (sp.x >> 8) + (sp.y >> 8) * (sp.y >> 8) + (sp.z >> 8) * (sp.z >> 8));
    if (l < 170 && l > 0) sp.x = sp.x / l * 170, sp.y = sp.y / l * 170, sp.z = sp.z / l * 170;
    if (l > 1900) { sp.x = sp.x / l * 1899; sp.y = sp.y / l * 1899; sp.z = sp.z / l * 1899; if (!toastt) toast("EDGE OF THE SYSTEM", "Nothing but dark ahead"); }
    hint[0] = 0;
    if (cd < SRAD[close] * 17 / 10) { enter_planet(close); return; }
    if (cd < 260 && !sp.autop) fmt(hint, "%s", NAME[close]);
    if (sp.autop) strcpy(hint, "AUTOPILOT");
    else if (st > 60 && !hint[0]) strcpy(hint, "START: star map");
    if (sv.shards == 63) {
        int gx = sp.x >> 8, gy = (sp.y >> 8) - 420, gz = sp.z >> 8;
        if (gx * gx + gy * gy + gz * gz < 20 * 20) { go(ST_ENDING); sv.ended = 1; save(); fadelvl = 16; fadewhite = 1; sfx(SND_SHARD); music(MUS_TITLE); hint[0] = 0; }
    }
}
static void ship_sprite(void) {
    int r = clamp(ABS(sp.roll) * 3 / 256, 0, 3), ay = !!(keys & KEY_UP) - !!(keys & KEY_DOWN);
    herowant = H_SHIP + (ay > 0 ? 2 : ay < 0 ? 0 : 1) * 4 + r;
    obj(88 + sp.roll / 20, 74, T_HERO, -1, 0, 3, sp.roll < 0);
    if (frame & 1) icon(112 + sp.roll / 20, 100, sp.spd > 60 ? T_FLAME : T_GLOW);
}

#include "menu.c"

// ------------------------------------------------------------------ main
#ifdef DEBUG
volatile int dbg_cmd, dbg_info[10];
static void debug_run(void) {
    int c = dbg_cmd;
    if (!c) return;
    dbg_cmd = 0;
    sv.magic = 0x53444741;
    if (c >= 1 && c <= 6) { arrive(c - 1); ship.x = PX(PL[pl]->poi[0][0]); ship.y = PX(PL[pl]->poi[0][1]); ship.z = ground(ship.x, ship.y); ship.yaw = 0; step_out(); }
    if (c >= 11 && c <= 16) enter_planet(c - 11);
    if (c == 20) { sv.shards = 63; sp.target = 6; sp.autop = 1; }
    if (c == 21) go(ST_ENDING);
    if (c == 22) sv.upgrades = 63, sv.lumens = 200;
    if (c == 23) sv.pylons[pl] = 7;
    if (c == 24) go(ST_SPACE), sp.x = 520 << 8, sp.y = 0, sp.z = 470 << 8, sp.yaw = 0, music(MUS_SPACE);
    if (c >= 31 && c <= 36) { int k = c - 31; hero.x = PX(PL[pl]->poi[k][0]); hero.y = PX(PL[pl]->poi[k][1]) + 7 * (4 << 22); hero.z = ground(hero.x, hero.y); hero.face = hero.cyaw = 0; snap_cam(); }
    if (c >= 41 && c <= 43) { Mob *m = &mob[(c - 41) * 7]; hero.x = m->x; hero.y = m->y + 5 * UNIT; hero.z = ground(hero.x, hero.y); hero.face = hero.cyaw = 0; snap_cam(); }
    if (c >= 100) hero.face = hero.cyaw = (c - 100) << 8;
}
#endif
static void start(bool fresh) {
    if (fresh) { memset(&sv, 0, sizeof sv); sv.magic = 0x53444741; }
    ship.yaw = 0x2000;
    if (fresh) { go(ST_INTRO); sp.x = 370 << 8; sp.y = 15 << 8; sp.z = 330 << 8; sp.yaw = heading(150, -70); sp.pitch = -500; sp.spd = 30; music(MUS_SPACE); }
    else {
        arrive(clamp(sv.where, 0, 5));
        ship.x = PX(PL[pl]->poi[P_START][0]); ship.y = PX(PL[pl]->poi[P_START][1]); ship.z = ground(ship.x, ship.y);
        step_out();
    }
    fadelvl = 16; fadewhite = 0;
}
// The title picture with a line of text, straight to the screen: shown before the SD card, sound or interrupts are touched.
static void notice(const char *s) {
    memcpy(pal, title_bin, 512);
    int dark = 1, least = 99;
    for (int i = 1; i < 255; i++) { int v = (pal[i] & 31) + (pal[i] >> 5 & 31) + (pal[i] >> 10 & 31); if (v < least) least = v, dark = i; }
    pal[255] = 0x7fff;
    memcpy(screenbuf, title_bin + 512, 38400);
    int x = 120 - textw(0, s) / 2;
    for (int y = 138; y < 156; y++) memset(screenbuf + y * 240 + x - 8, dark, textw(0, s) + 16);
    for (; *s; s++) { const u8 *g; int a = glyph(0, *s, &g); for (int j = 0; j < 12; j++) for (int i = 0; i < 12; i++) if (g[j * 256 + i] > 1) screenbuf[(141 + j) * 240 + x + i] = 255; x += a; }
    CpuFastSet(screenbuf, (void *)0x06000000, 9600);
    CpuFastSet(pal, BG_PALETTE, 128);
    REG_DISPCNT = MODE_4 | BG2_ON;
}
int main(void) {
#ifdef WAITS
    *(vu16 *)0x04000204 = WAITS;                                          // only for speed tests. The real game leaves the timing as the flashcard set it: a wrong one is a white screen
#endif
    bool skip = !(REG_KEYINPUT & KEY_B);                                // hold B while starting: leave the SD card alone
    notice(skip ? "SD card skipped" : "Checking SD card...");
    memset(full, 160, sizeof full);
    *(vu16 *)0x0400010a = 0x83;                                                 // timer 2 measures our work
    irqInit();
    bool have = load(skip);                                                 // before the sound starts: looking through the SD card takes a moment
    mmInitDefault((mm_addr)soundbank_bin, 12);                          // all set up before the first interrupt may come
    mmSetVBlankHandler(vblank);
    irqSet(IRQ_VBLANK, mmVBlank);
    irqEnable(IRQ_VBLANK);
    memcpy(OBJ_COLORS, objpal_bin, 176 * 2);
    memcpy((void *)(0x06010000 + T_HEART * 32), icons_bin, (T_DOT + 4 - T_HEART) * 32);
    pl = -1;
    int jobf = 0;
    int last = vbl, tsel = have ? 0 : 1;
    go(ST_TITLE);
    music(MUS_TITLE);
    fadelvl = 16;
    for (;;) {
        int now = vbl, n = clamp(now - last, 1, 4);
        last = now;
        scanKeys();
        keys = keysHeld(); down = keysDown();
        frame++; st += n;
        if (job.k >= 0 && jobf++ > 24) canstr[job.k][0] = 0, job.k = -1;     // whoever wanted it has gone
        if (job.k < 0) jobf = 0;
        if (toastt > 0) toastt -= n;
        if (fadelvl > 0 && frame & 1) { fadelvl -= n > 1 ? 2 : 1; if (fadelvl <= 0) fadelvl = 0, fadewhite = 0; }
        terrt = 0;
#ifdef DEBUG
        debug_run();
        u16 t0 = shownat;
#endif
        if ((down & (KEY_START | KEY_SELECT)) && (state == ST_GROUND || state == ST_FLY || state == ST_SPACE) && !shardt) { menu(); last = vbl; continue; }
        switch (state) {
        case ST_TITLE:
            memcpy(pal, title_bin, 512); palfor = -1; pal[255] = 0x7fff; paldirty = true;
            DMA3COPY(title_bin + 512, back, DMA32 | DMA_IMMEDIATE | 9600);
            if (have && (down & (KEY_UP | KEY_DOWN))) tsel ^= 1, sfx(SND_BLIP);
            herowant = 0;
            if (have) { can_lines(2, 0, tsel ? "  NEW GAME" : "> CONTINUE", "", 3, 3, true); can_show(2, 56, 140); }
            else if (st >> 5 & 1) { can_lines(2, 0, "PRESS START", "", 3, 3, true); can_show(2, 56, 140); }
            if (down & (KEY_START | KEY_A)) { rng ^= st * 7919; sfx(SND_OPEN); start(!have || tsel); }
            break;
        case ST_INTRO: {
            static int page;
            space_palette();
            sp.yaw = heading(150, -70) + SIN(frame * 40) / 12;
            draw_space(); ship_sprite();
            can_lines(1, 0, INTRO[page][0], INTRO[page][1], 3, 3, true);
            can_show(1, 24, 8);
            can_lines(0, 0, INTRO[page][2], "", 9, 3, false);
            can_show(0, 24, 33);
            can_lines(2, 0, "A  Continue", "", 3, 3, true);
            can_show(2, 56, 141);
            if (down & (KEY_A | KEY_START)) { sfx(SND_BLIP); if (++page == 4) page = 0, go(ST_SPACE), toast("VERDARA AHEAD", "Fly down to it to land"); }
            break;
        }
        case ST_SPACE: space_run(n); if (state == ST_SPACE) { space_palette(); hud(); draw_space(); ship_sprite(); } break;
        case ST_FLY: fly_run(n); if (state == ST_FLY) { if (st < 60 || 1) mobs_run(n); hud(); draw_ground(n); } break;
        case ST_LAND: case ST_TAKEOFF: land_run(n); hud(); draw_ground(n); break;
        case ST_GROUND: if ((frame & 3) == 0 || st < 8) near_scan(); hero_run(n); mobs_run(n); if (state == ST_GROUND) hero_cam(n); hud(); draw_ground(n); break;
        case ST_ENDING: {
            space_palette();
            int a = st * 14;
            sp.x = SIN(a) * 1300 / 64; sp.z = -COS(a) * 1300 / 64; sp.y = 330 << 8; sp.yaw = a + 32768; sp.pitch = -1500; sp.roll = 0;
            draw_space();
            int k = clamp(st / 300, 0, 3);
            can_lines(1, k == 2, CREDITS[k][0], CREDITS[k][1], k == 2 ? 6 : 3, 3, true);
            can_show(1, 24, 112);
            if (st > 300 && (down & (KEY_A | KEY_START))) { go(ST_SPACE); sp.x = 0; sp.y = 430 << 8; sp.z = 90 << 8; sp.yaw = 32768; sp.pitch = 0; fadelvl = 16; music(MUS_SPACE); toast("KEEP EXPLORING", "There is always more to log"); }
            break;
        }
        }
#ifdef DEBUG
        dbg_info[0] = (u16)(TICKS() - t0); dbg_info[1] = state; dbg_info[2] = pl; dbg_info[3] = lod | pace << 4 | n << 8; dbg_info[4] = tp[5] - tp[0]; dbg_info[5] = tp[1] - tp[0]; dbg_info[6] = tp[2] - tp[1]; dbg_info[7] = tp[3] - tp[2]; dbg_info[8] = tp[4] - tp[3]; dbg_info[9]++;
#endif
        workt = (u16)(TICKS() - shownat);
        if (terrt) govern();
        flip();
        sd_run();
    }
}
