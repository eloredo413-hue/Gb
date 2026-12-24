// New Shaggy Cat: pictures and screens. The rules are in game.c.
#include "../../common/ui.h"
#include "../gen/data.h"
#include "game.h"
#include <stdio.h>
#include <stdlib.h>
void snd_init(void); void snd_volume(int v);
volatile int dbg[8] __attribute__((used)), dbg_state __attribute__((used)), dbg_cmd __attribute__((used));
typedef struct { u32 magic; u8 open, crown, gold[13], pad; u32 best, sum; } Save; static Save sv;
#define MODEL(m) ((const Model *)(m))
static int tcat, titem, tbox, tking, tscene, tfx, tfill, tlip, ttop, tends, tmore, twater, tbrick, tplank, mark0, mark1, frameno;
static Actor cat_, king_, bell_, post_, spr_, fish_; static int yaw, squashy, blinkt;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int golds(void) { int n = 0; for (int i = 0; i < BOSS; i++) for (int k = 0; k < 3; k++) n += sv.gold[i] >> k & 1; return n; }
static void picture(void) { e_end(); hud_end(); e_vsync(1); frameno++; }
static void fadeout(void) { for (int i = 0; i > -17; i -= 2) { fade(i); e_vsync(1); } }
// ------------------------------------------------------------------ the ground, flat tiles: one display list for every 8 columns
#define NCH 42
#define NL 6
static u32 *chl[NCH][NL]; static short chn_[NCH][NL]; static u32 buf[6000]; static int bn, bk; static u32 *bcmd;
static void cb(void) { bn = 0; bk = 4; }
static void c1(int c, u32 v) { if (bk == 4) { bcmd = &buf[bn++]; *bcmd = 0; bk = 0; } *bcmd |= c << 8 * bk++; buf[bn++] = v; }
#ifndef UO
#define UO 14                                                           // read well inside every dot of the picture: at its edge a tile would jump by one while the picture scrolls
#define VO 8
#endif
static void vx_(int x, int y, int z, int u, int v) { c1(0x22, (u16)((u << 4) + UO) | ((v << 4) + VO) << 16); if (bk == 4) { bcmd = &buf[bn++]; *bcmd = 0; bk = 0; } *bcmd |= 0x23 << 8 * bk++; buf[bn++] = (u16)x | y << 16; buf[bn++] = (u16)z; }
static int G_(int x, int y) { if (x < 0 || x >= width) return 1; if (y >= ROWS) return map[x * ROWS + ROWS - 1] == B_GROUND; return y >= 0 && map[x * ROWS + y] == B_GROUND; }
static int Q_(int x, int y) { if (x < 0 || x >= width || y < 0 || y >= ROWS) return 0; int b = map[x * ROWS + y]; return b == B_BRICK ? 1 : b == B_IRON ? 2 : 0; }
static int END(int x, int y) { return (!G_(x - 1, y) && !Q_(x - 1, y)) | (!G_(x + 1, y) && !Q_(x + 1, y)) << 1; }          // the top layer stops here: 1 at the left, 2 at the right
#define CX(x) (((x) - c0 - 4) << 12)
#define CY(y) MIN((8 - (y)) << 12, 32767)
static void front(int c0, int x0, int x1, int y0, int y1, int u, int v) { vx_(CX(x0), CY(y1), 0, u, v + (y1 - y0) * 16); vx_(CX(x1), CY(y1), 0, u + (x1 - x0) * 16, v + (y1 - y0) * 16); vx_(CX(x1), CY(y0), 0, u + (x1 - x0) * 16, v); vx_(CX(x0), CY(y0), 0, u, v); }
static void bit_(int X, int Y, int w, int h, int u, int v) { X <<= 8; Y <<= 8; w <<= 8; h <<= 8; vx_(X, MIN(Y - h, 32767), 0, u, v + (h >> 8)); vx_(X + w, MIN(Y - h, 32767), 0, u + (w >> 8), v + (h >> 8)); vx_(X + w, MIN(Y, 32767), 0, u + (w >> 8), v); vx_(X, MIN(Y, 32767), 0, u, v); }      // in dots
static void keep(int ch, int k) { while (bk < 4) bk++; free(chl[ch][k]); chl[ch][k] = 0; chn_[ch][k] = bn; if (bn > 2) { chl[ch][k] = malloc(bn * 4); memcpy(chl[ch][k], buf, bn * 4); DC_FlushRange(chl[ch][k], bn * 4); } else chn_[ch][k] = 0; }
static void chunk(int ch) {
    int c0 = ch * 8, c1_ = MIN(c0 + 8, width); static u8 done[8][ROWS + 1]; const u32 white = 0x7fff;
    // 0: earth, in pieces as large as possible
    cb(); c1(0x40, 1); c1(0x20, white); memset(done, 0, sizeof done);
    for (int y = 0; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (G_(x, y) && G_(x, y - 1) && !done[x - c0][y]) { int a = x, b = y; while (a < c1_ && G_(a, y) && G_(a, y - 1) && !done[a - c0][y]) a++; for (;;) { b++; if (b >= ROWS) break; int i; for (i = x; i < a; i++) if (!G_(i, b) || !G_(i, b - 1) || done[i - c0][b]) break; if (i < a) break; } for (int i = x; i < a; i++) for (int j = y; j < b; j++) done[i - c0][j] = 1; front(c0, x, a, y, b, (x & 3) * 16, (y & 3) * 16); } keep(ch, 0);
    // 1: what grows on top
    cb(); c1(0x40, 1); c1(0x20, white); for (int y = 0; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (G_(x, y) && !G_(x, y - 1) && !END(x, y)) { int a = x; while (a < c1_ && G_(a, y) && !G_(a, y - 1) && !END(a, y)) a++; front(c0, x, a, y, y + 1, (x & 3) * 16, 0); x = a - 1; } keep(ch, 1);
    // 5: its round ends
    cb(); c1(0x40, 1); c1(0x20, white); for (int y = 0; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (G_(x, y) && !G_(x, y - 1) && END(x, y)) bit_((x - c0 - 4) * 16, (8 - y) * 16, 16, 16, (x & 3) * 16, (END(x, y) - 1) * 16); keep(ch, 5);
    // 2: dark sides and undersides
    cb(); c1(0x40, 1); c1(0x20, white); for (int x = c0; x < c1_; x++) for (int y = 0; y < ROWS; y++) {
        int gr = G_(x, y), q = Q_(x, y), pl = map[x * ROWS + y] == B_PLANK, X = (x - c0 - 4) * 16, Y = (8 - y) * 16; if (!gr && !q && !pl) continue;
        #define SAME(i, j) (gr ? G_(i, j) : pl ? ((i) >= 0 && (i) < width && (j) >= 0 && map[(i) * ROWS + (j)] == B_PLANK) : Q_(i, j) == q)
        int L = !SAME(x - 1, y), R = !SAME(x + 1, y), h = pl ? 8 : 16, top = gr && !G_(x, y - 1);
        int e = top ? END(x, y) : 0;                                            // round ends have their shade painted on
        if (L && !(e & 1)) bit_(X, Y, 16, h, 0, 0); if (R && !(e & 2)) bit_(X, Y, 16, h, 16, 0); if (pl) continue;
        if (!SAME(x, y + 1) && y < ROWS - 1) bit_(X, Y, 16, 16, 32, 0); if (q && !Q_(x, y - 1) && !G_(x, y - 1)) bit_(X, Y, 16, 16, 48, 0);
    } keep(ch, 2);
    // 3: bricks, 4: planks
    cb(); c1(0x40, 1); for (int x = c0; x < c1_; x++) for (int y = 0; y < ROWS; y++) { int q = Q_(x, y); if (!q) continue; c1(0x20, q == 2 ? RGB15(19, 20, 26) : white); front(c0, x, x + 1, y, y + 1, 0, Q_(x, y - 1) == q ? 0 : 16); } keep(ch, 3);
    cb(); c1(0x40, 1); c1(0x20, white); for (int y = 0; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (map[x * ROWS + y] == B_PLANK) { int a = x; while (a < c1_ && map[a * ROWS + y] == B_PLANK) a++; bit_((x - c0 - 4) * 16, (8 - y) * 16, (a - x) * 16, 8, 0, 0); x = a; } keep(ch, 4);
}
// ------------------------------------------------------------------ scenery on free ground, behind the way
#define KINDS_ 9
static struct { short x, y, yaw, s; u8 m; } prop[80]; static int nprop;
static void scenery(void) {
    static const u8 wide[6][KINDS_] = { { 4, 3, 1, 4, 2, 3, 2, 2, 2 }, { 3, 2, 1, 2, 5, 1, 2, 1, 2 }, { 2, 3, 2, 2, 4, 2, 4, 2, 2 }, { 3, 4, 1, 5, 3, 1, 2, 2, 3 }, { 4, 2, 2, 3, 3, 1, 2, 2, 3 }, { 3, 2, 5, 4, 2, 1, 3, 2, 2 } }, high[6][KINDS_] = { { 3, 5, 4, 3, 3, 4, 4, 4, 3 }, { 5, 2, 3, 2, 5, 2, 2, 4, 2 }, { 3, 5, 3, 2, 8, 3, 3, 3, 2 }, { 7, 4, 2, 5, 3, 1, 3, 2, 5 }, { 3, 4, 4, 3, 2, 2, 2, 2, 3 }, { 4, 3, 5, 2, 2, 4, 2, 2, 3 } };
    u32 r = 991 + stage * 7717; u8 age[KINDS_]; memset(age, 9, sizeof age); nprop = 0; if (stage == BOSS) return;
    for (int x = 1; x < width - 2 && nprop < 80; x++) {
        int y; for (y = 5; y < 15; y++) if (G_(x, y)) break; if (y > 14) continue;
        int best = -1, bs = 0; r = r * 1103515245u + 12345u;                  // of all that fit here, one that has not been seen for long
        for (int k = 0; k < KINDS_; k++) {
            int w = wide[theme][k], h = high[theme][k], ok = age[k] > 3; for (int i = x - (w > 1); i <= x + w && ok; i++) { if (!G_(i, y) || G_(i, y - 1)) ok = 0; for (int j = y - h; j < y && ok; j++) if (j >= 0 && i >= 0 && i < width) { int b = map[i * ROWS + j]; if (b != B_EMPTY && b != B_FISH && b != B_GOLD) ok = 0; } }      // nothing may hang in front of it or go through it
            for (int i = x - 2; i <= x + w + 1 && ok; i++) if (i >= 0 && i < width) for (int j = 0; j < y; j++) { int b = map[i * ROWS + j]; if (b == B_POST || b == B_BELL || b == B_CIN) ok = 0; }
            if (!ok) continue; r = r * 1103515245u + 12345u; int s = age[k] * 40 + (r >> 16) % 170; if (s > bs) bs = s, best = k;
        }
        if (best < 0) continue; int w = wide[theme][best]; r = r * 1103515245u + 12345u; for (int k = 0; k < KINDS_; k++) if (age[k] < 9) age[k]++; age[best] = 0;
        prop[nprop].x = x * 16 + w * 8; prop[nprop].y = y * 16; prop[nprop].m = best; prop[nprop].yaw = (int)(r >> 16 & 4095) - 2048; prop[nprop++].s = 3500 + (r >> 12 & 511); x += w + (r >> 28) % 3;
    }
}
static void common(void) { e_texreset(mark0); titem = e_tex(T_items, 0); mark1 = e_texmark(); }
static void setpieces(int t) { e_texreset(mark1); tscene = e_tex(T_scene[t], 0); tmore = e_tex(T_more[t], 0); tbox = e_tex(T_tiles, 0); }
static void setground(int t) { tfill = e_tex(GT_fill[t], 3); tlip = e_tex(GT_lip[t], 1); ttop = e_tex(T_edge[t], 0); tends = e_tex(T_ends[t], 0); twater = T_water[t] ? e_tex(T_water[t], 1) : -1; tbrick = e_tex(GT_brick[t], 1); tplank = e_tex(GT_plank[t], 1); if (stage == BOSS) tking = e_tex(T_king, 0); }
static void setbg(int t) { bg_load(BG_far[t], BG_farm[t], BG_farp[t], BG_near[t], BG_nearm[t], 0, BG_sky[t]); }
// ------------------------------------------------------------------ one picture of the game
#define WX(x) ((int)(x) << 8)
#define WY(y) ((256 - (int)(y)) << 8)
static Mtx tiltm; static int tilted;
static void where(Mtx *m, int x, int y, int z, int yw, int s) { V3 p = v3(WX(x), WY(y), z); if (tilted) { V3 q = { p.x - 8 * ONE, p.y - ONE, p.z }, o; m_place(&tiltm, q, &o); Mtx a; m_euler(&a, v3(0, 0, 0), 0, yw, 0, s); for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m->m[i * 3 + j] = mulq(a.m[i * 3], tiltm.m[j]) + mulq(a.m[i * 3 + 1], tiltm.m[3 + j]) + mulq(a.m[i * 3 + 2], tiltm.m[6 + j]); m->m[9] = o.x; m->m[10] = o.y; m->m[11] = o.z; } else m_yaw(m, p, yw, s); }
static void sprite(int k, int x, int y, int z, int w, u32 col, int al, int id, int rot) { e_bind(tfx); e_quad(v3(WX(x), WY(y), z), w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, id); }
// flat things lie on sheets behind the cat: the world made larger about the eye by k / 4096, so that they look the same as at depth 0
enum { K_PROP = 4420, K_EARTH = 4240, K_EDGE = 4220, K_TILE = 4200, K_WATER = 4000 };
static V3 sheet_(V3 p, int k) { V3 e = cam.eye; return v3(e.x + mulq(p.x - e.x, k), e.y + mulq(p.y - e.y, k), e.z + mulq(p.z - e.z, k)); }
static void flat(int t, int u, int v, int w, int h, int X, int Y, int k, int sx, int sy, int id, int mir) {      // X: middle, Y: lower edge, in dots * 16
    int W = w * sx >> 4, H = h * sy >> 4; e_bind(t); e_half = 8; e_quad(sheet_(v3(X << 4, (256 << 8) - (Y << 4) + H / 2, 0), k), mulq(W, k), mulq(H, k), mir ? u + w : u, v, mir ? u : u + w, v + h, 0, 0xffffff, 31, id); e_half = 0;
}
static int foot(int y, int z) { return cam.eye.y + (int)((s64)(WY(y) - cam.eye.y) * (20 * ONE - z) / (20 * ONE)); }      // solid things in front of or behind the sheet still stand on its line
static const u16 DAY[32] = { [0 ... 10] = RGB15(17, 15, 23), [11 ... 18] = RGB15(24, 24, 29), [19 ... 31] = 0x7fff };
static void lights(void) { e_soft(0xffffff, 0x303848); }
static int sy_;
static int catyaw(void) { int want = g.face ? -6900 : 6900; if (g.won > 48 && stage != BOSS) want = 0; if (stage == BOSS && g.won > 1) want = 0; if (g.warpt) want = 0; yaw += (want - yaw) / 4; return yaw; }
static void drawcat(int t) {
    Actor *a = &cat_; int an = 0, bl = 5, sp = 128, y = g.Y + 16, s = 3300, sy = ONE, sx = ONE;
    if (g.dead) { an = 9; sp = 128; y += t < 10 ? 0 : (t - 10) * (t - 44) / 6; }
    else if (g.warpt) { an = 12; }
    else if (g.won && stage != BOSS) { if (g.won < 24) { an = 17; } else if (g.won < 48) an = 1, sp = 256; else an = 15; }
    else if (g.won) an = 15;
    else if (g.inv > 94) an = 8, bl = 2;
    else if (g.pounce) an = 20, bl = 3, sp = g.spin ? 140 : 400;
    else if (g.wall) an = 11;
    else if (g.swipe) an = 6, bl = 2, sp = 190;
    else if (!g.ground) an = g.flip ? 5 : g.vy < 8 ? 3 : 4, bl = g.flip ? 2 : 4, sp = g.flip ? 90 : 128;
    else if (g.crouch) an = 12;
    else if (g.skid) an = 10, bl = 2;
    else if (ABS(g.vx) > 23) an = 2, sp = 90 + ABS(g.vx) * 5;
    else if (g.vx) an = 1, sp = 40 + ABS(g.vx) * 13;
    else if (g.still > 420) an = 14, bl = 20; else if (g.still > 200) an = 13, bl = 14;
    a_play(a, an, bl); a_tick(a, sp);
    // squash and stretch
    int want = g.spin ? -420 : g.pounce ? 900 : !g.ground && !g.dead ? CLAMP(ABS(g.vy) * 6, 0, 420) : 0; static int wg; if (g.ground && !wg) squashy = an == 12 || sy_ ? -1500 : -700; sy_ = g.pounce; wg = g.ground; squashy += (want - squashy) / 4; sy += squashy; sx -= squashy / 2;
    if (g.mega) { int m = g.mega, k = m < 40 ? m * 26 : MIN(1040, (540 - m) * 26); s = 3300 + k * 6; if (m < 70 && (m & 4)) s = s * 7 / 8; }
    if (g.inv && g.inv < 94 && (g.inv & 3) < 1) return;
    Mtx m; where(&m, g.X + 8, y, 0, catyaw(), s);
    if (g.warpt) { int k = g.warpt < 34 ? g.warpt * 130 : 0; m.m[10] -= k > ONE + 1800 ? ONE + 1800 : k; if (g.warpt > 33) return; }
    if (g.won && stage != BOSS && g.won < 24) { Mtx r; m_euler(&r, v3(0, 0, 0), -8192, 0, 0, s); int c = 0; (void)c; m.m[9] += 0; }
    if (g.wall && an == 11) m.m[9] += g.wall * mulq(s, 2000);              // right up against the wall
    if (sy != ONE) m_scale(&m, sx, sy, sx);
    if (g.pounce && !g.spin) for (int i = 0; i < 4; i++) { static const s8 LX[4] = { -7, -2, 3, 8 }, LH[4] = { 20, 34, 28, 16 }; int h = LH[(i + frameno / 2) & 3]; e_bind(-1); e_quad(v3(WX(g.X + 8 + LX[i]), WY(g.Y - 6 - h / 2), -1200), 300, h << 8, 0, 0, 1, 1, 0, 0xffffff, 13, 49); }      // the wind of the drop
    if (g.power) e_soft(0xffd8ec, 0x604858);
    e_actor(a, tcat, &m, 20, 31, F_TOON); if (++blinkt > 190) blinkt = 0; int eye = an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 4 ? 2 : blinkt < 7 ? 3 : 1; e_part(a->m, eye); if (g.power) lights();
    if (g.power) { V3 o; a_bone(a, &m, 3, v3(0, 3400, 3480), &o); Mtx w; m_euler(&w, o, 2600, yaw, 1500, mulq(s, 3500)); e_model(MODEL(M_yarn), titem, &w, 21, 31, F_TOON); }
}
static void cheap(const u32 *m, int x, int y, int z, int yw, int s, int id) { Mtx w; where(&w, x, y, z, yw, s); e_model(MODEL(m), titem, &w, id, 31, F_TOON); }
typedef struct { short t, an, yaw; int pos; } Pose; static Pose pose_[NE]; static int tspr[10];
static void drawfoe(int i, int run) {                                       // pictures made beforehand from detailed models
    Ent *e = &g.ent[i]; int t = e->t, an = 0, sp = 128, yw = e->d > 0 ? 6900 : -6900, x = e->x + 8, y = e->y + 16;
    if (t >= E_MILK && t <= E_BALL) { static const u32 *const I[] = { M_milk, M_face, M_yarn, M_tuna, M_yarn }; if (t == E_MILK || t == E_TUNA) cheap(I[t - E_MILK], x, y, 0, frameno * 300, t == E_TUNA ? 6400 : 5600, 24 + i); else { Mtx w; where(&w, x, y - 7, 0, t == E_LIFE ? sinq(frameno * 400) / 2 : 0, t == E_BALL ? 4600 : 6000); if (t != E_LIFE) { Mtx q; m_euler(&q, v3(w.m[9], w.m[10], w.m[11]), 0, 0, -frameno * 900 * (e->d ? e->d : 1), t == E_BALL ? 4600 : 6000); w = q; } e_model(MODEL(I[t - E_MILK]), titem, &w, 24 + i, 31, F_TOON); } return; }
    if (t == E_POP) { cheap(M_fish, x, y - 8, 0, frameno * 900, 5000, 24 + i); return; }
    if (t == E_CHEESE) { cheap(M_cheese, x, y - 6, 1200, frameno * 700, 5600, 24 + i); return; }
    if (t == E_PUFF) { sprite(1, x, y - 8, 1000, 3000 + e->tm * 200, 0xffffff, 31 - e->tm, 24 + i, 0); return; }
    int gone = t == E_GONE; if (gone) t = e->was; if (t < 1 || t > 9) { if (gone && t == E_CHEESE) cheap(M_cheese, x, y - 6, 1200, frameno * 1500, 5600, 24 + i); return; }
    const Sheet *q = &SHEET[t]; Pose *p = &pose_[i]; if (tspr[t] < 0) return;
    switch (t) { case E_DOG: an = e->st ? 1 : 0; sp = e->st && e->tm < 18 ? 256 : 160; break; case E_FROG: an = e->st; break; case E_BAT: an = e->st ? 0 : 1; sp = 180; break; case E_CRAB: if (!(e->tm & 64)) sp = 0; break; case E_BIRD: sp = 150; break; }
    if (gone) an = t == E_DOG ? 2 : p->an;                              // beaten: he keeps looking where he looked, and turns over in the air
    if (e->age < 2 || p->t != t) p->t = t, p->an = an, p->pos = 0, p->yaw = yw; if (p->an != an) p->an = an, p->pos = 0; if (run && !gone) p->pos += sp; if (!gone) p->yaw += (yw - p->yaw) / 5;
    int len = q->a[an].len << 8; if (p->pos >= len) p->pos = t == E_FROG && an ? len - 1 : p->pos % len; int f = q->a[an].at + (p->pos * q->a[an].n) / len, left = p->yaw < 0;
    if (q->n && !gone && ABS(p->yaw) < 5200) f = q->n - (ABS(p->yaw) < 2400 ? 1 : 2);                   // turning round: from the side, half, from the front
    if (t == E_SPID && !gone) {      // his thread runs up to whatever is above him, or out of the picture
        int top = g.camy - 24; for (int r = (y - 24) >> 4; r >= 0; r--) if (KINDS[map[(x >> 4) * ROWS + r]] & HARD) { top = MAX(top, r * 16 + 15); break; }
        e_poly(31, 24 + i, F_FLAT | F_TWO); e_bind(-1); Mtx w; m_yaw(&w, v3(WX(x), WY(y - 12), 0), 0, ONE); m_scale(&w, ONE, 4 * ONE, ONE); e_world(&w); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int h = (MAX(y - 12 - top, 0) << 8) / 4; e_vtx(-70, 0, 0); e_vtx(70, 0, 0); e_vtx(70, h, 0); e_vtx(-70, h, 0); }
    int u = f % q->per * q->w, v = f / q->per * q->h, cy = y - q->foot + q->h / 2, rot = 0, sx = ONE, sy = ONE; e_bind(tspr[t]);
    if (gone) { int k = e->tm; rot = -e->d * (k < 4 ? 0 : k < 22 ? sinq((k - 4) * 8192 / 18) * 4 : 16384); if (k < 8) { int s = sinq(k * 2048) / 3; sx += s; sy -= s; cy += (q->h * (s / 2)) >> 12; } } e_quad(v3(WX(x), WY(cy), 0), mulq(q->w << 8, sx), mulq(q->h << 8, sy), left ? u + q->w : u, v, left ? u : u + q->w, v + q->h, rot, 0xffffff, 31, 24 + i);
}
static void drawworld(int run) {
    int cx = g.cam + 128, cy = g.camy + 96, sh = g.shake ? (g.tick & 1 ? g.shake : -g.shake) * 10 : 0; tilted = 0;
    cam.eye = v3(WX(cx) - 100, WY(cy) + 10240 + 100 + sh, 20 * ONE);      /* four tenths of a dot off: edges never lie between two dots, where they would jump */ cam.yaw = cam.pitch = 0; cam.tanv = FX(.3f); cam.shiftx = 0; cam.shifty = -divf32(10240, 6 * ONE); cam.near = ONE; cam.far = 60 * ONE;
    bg_move(g.cam / 4, 24 + g.camy / 4, g.cam / 2, 8 + g.camy / 2);
    e_begin(); lights();
    if (stage == BOSS) { tilted = 1; m_euler(&tiltm, v3(8 * ONE, ONE, 0), 0, 0, -(g.tilt / 2), ONE); }
    int c0 = MAX(0, g.cam / 16 - 1), c1 = MIN(width, g.cam / 16 + 19);
    // the ground
    const int tx_[NL] = { tfill, tlip, ttop, tbrick, tplank, tends }; static const short KS[NL] = { K_EARTH, K_EARTH - 6, K_EDGE, K_EARTH, K_EARTH, K_EARTH - 6 };
    for (int k = 0; k < NL; k++) { e_poly(31, k == 2 ? 6 : 1, F_FLAT); e_bind(tx_[k]); for (int ch = c0 / 8; ch <= (c1 - 1) / 8 && ch < NCH; ch++) if (chl[ch][k]) { if (tilted && ch > 1) continue; Mtx m; if (tilted) { V3 q = { (ch * 8 - 4) * ONE, 7 * ONE, 0 }, o; m_place(&tiltm, q, &o); m = tiltm; m.m[9] = o.x; m.m[10] = o.y; m.m[11] = o.z; } else m_yaw(&m, v3((ch * 8 + 4) * ONE, 8 * ONE, 0), 0, ONE); for (int i = 0; i < 9; i++) m.m[i] = mulq(m.m[i], KS[k] + 5);      /* a hair larger: no cracks where two lists meet */ V3 o = sheet_(v3(m.m[9], m.m[10], m.m[11]), KS[k]); m.m[9] = o.x; m.m[10] = o.y; m.m[11] = o.z; e_world(&m); e_list(chl[ch][k], chn_[ch][k]); e_polys += chn_[ch][k] / 14; } }
    lights();
    // blocks and things
    a_tick(&fish_, run ? 64 : 0); int fyaw = 5200 + sinq(frameno * 220) / 2;
    for (int x = c0; x < c1; x++) for (int y = MAX(0, g.camy / 16 - 1); y < ROWS; y++) {
        int b = map[x * ROWS + y], X = x * 16 + 8, Y = y * 16 + 16; if (b < B_BOX) continue;
        switch (b) {
            case B_BOX: case B_MILK: case B_LIFE: case B_YARN: case B_TUNA: { int f = frameno / 5 % 26; flat(tbox, f < 4 ? f * 16 : 0, 0, 16, 16, X * 16, Y * 16, K_TILE, ONE, ONE, 7, 0); break; }      // now and then a light runs over them
            case B_USED: { int k = 0; for (int j = 0; j < 4; j++) if (g.bump[j].t && g.bump[j].c == x && g.bump[j].r == y) k = g.bump[j].t; int u = k ? sinq((14 - k) * 1170) : 0; flat(tbox, 0, k > 7 ? 0 : 16, 16, 16, X * 16, Y * 16 - u / 26, k ? K_TILE - 60 : K_TILE, ONE + u / 8, ONE + u / 4, 7, 0); break; }
            case B_CRATE: flat(tbox, 16, 16, 16, 16, X * 16, Y * 16, K_TILE, ONE, ONE, 7, 0); break;
            case B_CRUMB: { int j = 0; for (int k = 0; k < 6; k++) if (g.cr[k].t && g.cr[k].c == x && g.cr[k].r == y) j = g.cr[k].t & 2 ? 1 : -1; flat(tbox, 0, 32, 16, 8, (X + j) * 16, (Y - 8) * 16, K_TILE, ONE, ONE, 7, 0); break; }
            case B_FISH: case B_GOLD: { Mtx w; m_yaw(&w, v3(WX(X), WY(Y - 8) + (sinq(frameno * 300 + x * 4000) >> 5), 0), b == B_GOLD ? frameno * 260 : fyaw, b == B_GOLD ? 8600 : 5600); fish_.m = MODEL(b == B_GOLD ? M_gold : M_fish); e_actor(&fish_, titem, &w, 10 + (x + y & 1), 31, F_TOON); if (b == B_GOLD && !(frameno & 15) && run) spark(P_STAR, X - 8 + (rnd() & 15), Y - 16 + (rnd() & 15), 0, 0, 16); break; }
            case B_SPRING: { int on = 0; for (Bit *q = bit; q < bit + NB; q++) if (q->life && q->t == P_RING && q->x >> 4 == x && q->y >> 4 == y) on = 25 - q->life; int u = on ? sinq(on * 2600) * (25 - on) / 25 : 0; flat(tbox, 48, 16, 16, 16, X * 16, Y * 16, K_TILE, ONE - u / 6, ONE + u / 2, 7, 0); break; }
            case B_BELL: { Mtx w; m_yaw(&w, v3(WX(X + 8), foot(Y, -1000), -1000), 0, 5000); e_actor(&bell_, titem, &w, 7, 31, F_TOON); break; }
            case B_POST: { Mtx w; m_yaw(&w, v3(WX(X), foot(Y, -2600), -2600), 0, 5000); m_scale(&w, ONE, ONE, 1500);      /* seen level, like the ground he stands on */ a_tick(&post_, 90); e_actor(&post_, titem, &w, 7, 31, F_TOON); break; }
            case B_SPIKES: flat(tbox, 32, 16, 16, 16, X * 16, Y * 16, K_TILE, ONE, ONE, 7, 0); break;
            case B_CIN: case B_COUT: case B_CEND: { Mtx w; m_yaw(&w, v3(WX(X), WY(Y), 0), 0, ONE); m_scale(&w, 3010, 4870, 3300); int k = g.warpt && ABS(g.X + 8 - X) < 14 ? sinq(g.warpt * 2200) / 6 : 0; if (k) m_scale(&w, ONE + k, ONE - k, ONE); e_model(MODEL(M_carton), titem, &w, 7, 31, F_TOON | F_TWO); break; }
        }
    }
    for (Mover *q = g.mov; q < g.mov + 2; q++) if (q->t) flat(tbox, 16, 32, 32, 8, (q->x + 16) * 16, (q->y + 8) * 16, K_TILE - 20, ONE, ONE, 5, 0);
    if (stage == BOSS && (g.khp || g.kt)) {
        Actor *a = &king_; int an = !g.khp ? 6 : g.kinv > 50 ? 5 : g.kthrow ? 3 : g.squash ? 4 : g.kjump || g.tick < 70 ? 2 : 0; a_play(a, an, 4); if (run) a_tick(a, 128); static int ky; ky += ((g.kd > 0 ? 6000 : -6000) - ky) / 6; if (!(g.kinv & 2) || g.kinv > 50) { Mtx w; where(&w, g.kx + 32, (g.ky >> 4) + 64, -900, g.khp ? ky : frameno * 200, 5000); if (!g.khp && g.kt < 60) m_scale(&w, g.kt * 68, g.kt * 68, g.kt * 68); e_actor(a, tking, &w, 22, 31, F_TOON); }
    }
    for (int i = 0; i < NE; i++) if (g.ent[i].t) drawfoe(i, run);
    static int dt; dt = g.dead ? dt + 1 : 0; drawcat(dt);
    // scenery, behind everything: models set back, but made larger so that they keep their place on the ground while the view moves
    for (int i = 0; i < nprop; i++) if (ABS(prop[i].x - cx) < 200) { enum { KP = 4440 }; int k = prop[i].m; const Model *m = MODEL(k < 6 ? PROPS[theme][k] : MORE[theme][k - 6]); Mtx w; m_yaw(&w, sheet_(v3(WX(prop[i].x), WY(prop[i].y), 0), KP), 0, mulq(prop[i].s, KP)); m_scale(&w, 4096, 4096, 1900); e_model(m, k < 6 ? tscene : tmore, &w, 8 + i % 4, 31, F_TOON); }
    // water: one sheet behind the cat and one before him, running against each other
    if (twater >= 0) {
        tilted = 0; int n = stage == BOSS ? 1 : 2;
        for (int l = 0; l < n; l++) for (int x = c0; x < c1; x++) if (!G_(x, ROWS - 1)) {
            int a = x; while (x < c1 && !G_(x, ROWS - 1)) x++; int back_ = l == 0, k = back_ ? 4330 : K_WATER, y = (back_ ? 217 : 220) * 16 + (sinq(frameno * (back_ ? 170 : 220) + l * 9000) >> 8), u = back_ ? 32 * 16 + frameno * 3 : -frameno * 5, W = (x - a) * 256; V3 p = sheet_(v3(WX(a * 16), (256 << 8) - (y << 4), 0), k);
            e_poly(31, back_ ? 41 : 42, F_FLAT | F_TWO); e_bind(twater); Mtx m; m_yaw(&m, p, 0, k); e_world(&m); GFX_COLOR = back_ ? RGB15(27, 28, 30) : 0x7fff; u = (u + (a & 3) * 256) & 1023;
            for (int q = 0; q < W; q += 1024) { int e = MIN(q + 1024, W); GFX_BEGIN = GL_QUADS; GFX_TEX_COORD = TEXTURE_PACK(u, 46 << 4); e_vtx(0 + (q << 4) % 32768, -46 * 256, 0); GFX_TEX_COORD = TEXTURE_PACK(u + e - q, 46 << 4); e_vtx((q << 4) % 32768 + ((e - q) << 4), -46 * 256, 0); GFX_TEX_COORD = TEXTURE_PACK(u + e - q, 0); e_vtx((q << 4) % 32768 + ((e - q) << 4), 0, 0); GFX_TEX_COORD = TEXTURE_PACK(u, 0); e_vtx((q << 4) % 32768, 0, 0); if (((q + 1024) << 4) + 16384 > 32767) { m.m[9] += mulq((q + 1024) << 4, k); e_world(&m); W -= q + 1024; q = -1024; } }
        }
        tilted = stage == BOSS;
    }
    // sparks
    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) {
        int x = (b->x >> 4) + 4, y = (b->y >> 4) + 4, L = b->life, k = b->max; int al = L < 8 ? L * 4 - 1 : 31;
        if (b->t == P_DUST) sprite(1, x, y, 1700, 1100 + (k - L) * 130, 0xffffff, MIN(al, 22), 43, 0); else if (b->t == P_STAR) sprite(0, x, y, 1900, 900 + MIN(L, k - L) * 220, 0xffe858, 31, 44, L * 900); else if (b->t == P_SHARD) sprite(2, x, y, 1900, 2000, SH[theme], 31, 45, L * 1700); else if (b->t == P_DROP) sprite(3, x, y, 1900, 1900, 0xa0d8ff, 31, 46, 0); else if (b->t == P_ZED) sprite(4, x, y, 1900, 1800 + (k - L) * 20, 0xffffff, al, 47, 0);
        else if (b->t == P_NUM) { char s[8]; sprintf(s, "%d", b->vx * 10); hud_text((b->x >> 4) - g.cam - 2, (b->y >> 4) - g.camy, s, b->vx >= 50); }
    }
}
// ------------------------------------------------------------------ counters above, panel below
static int shown[8]; static u16 *bigico;
static void panel0(void) { ui_panel(S_game[theme]); for (int i = 0; i < 8; i++) shown[i] = -1; static const char *const WN[6] = { "HOUSE", "GARDEN", "ROOFTOPS", "HARBOR", "CELLAR", "SNOWY HILL" }; char b[24]; if (stage == BOSS) strcpy(b, "THE RAT KING"); else sprintf(b, "%s %d", WN[theme], (stage & 1) + 1); ui_center(128, 16, b, 1, 0); ui_center(191, 166, "TOUCH TO DROP", 1, 0); ui_ink(18, 64, "GOLDEN FISH", 0xb85010); ui_ink(18, 136, "SCORE", 0xb85010); ui_ink(18, 162, "BEST", 0xb85010); if (!bigico) { bigico = malloc(40 * 240 * 2); unlz(BIGICO, bigico); } }
static void counters(void) {
    char b[16]; hud_icon(0, 4, 3); sprintf(b, "X%02d", fishes); hud_text(22, 8, b, 0); hud_icon(5, 56, 2); sprintf(b, "X%02d", lives); hud_text(75, 8, b, 0);
    if (stage == BOSS) for (int i = 0; i < 8; i++) hud_icon(i < g.khp ? 6 : 7, 100 + i * 11, 176); 
    for (int i = 0; i < 3; i++) hud_icon(i < g.hearts ? 6 : 7, 110 + i * 13, 3);
    hud_icon(8, 206, 2); sprintf(b, "%03d", g.timer); hud_text(223, 8, b, g.timer < 60 ? 2 : 0);
    int p = g.hidden ? 0 : g.X * 206 / (STAGES[stage].w * 16); sub_icon(5, 16 + p, 27);
    if (shown[0] != gold) { shown[0] = gold; ui_hold(76, 42); ui_clear(12, 76, 104, 40); for (int i = 0; i < 3; i++) { const u16 *q = bigico + 1600; int on = gold >> i & 1; for (int y = 7; y < 34; y++) for (int x = 0; x < 40; x++) { u16 v = q[y * 40 + x]; if (!(v & BIT(15))) continue; if (!on) v = RGB15(22, 20, 19) | BIT(15); int X = 10 + i * 34 + x * 34 / 40, Y = 78 + (y - 7); sub[Y * 256 + X] = v; } } ui_show(); }
    if (shown[1] != score) { shown[1] = score; ui_hold(134, 46); ui_clear(60, 134, 56, 20); ui_num(66, 134, score * 10, 6, 1, 0); if ((u32)score > sv.best) sv.best = score; ui_clear(60, 160, 56, 18); ui_num(66, 160, sv.best * 10, 6, 1, 0); ui_show(); }
    if (shown[2] != g.item) { shown[2] = g.item; ui_hold(72, 86); ui_clear(150, 72, 84, 84); if (g.item) { int k = g.item == E_MILK ? 2 : g.item == E_YARN ? 3 : 4; ui_pic(bigico + k * 1600, 40, 40, 172, 93); } ui_show(); }
}
static void blocks_changed(void) { u8 todo[NCH] = { 0 }; for (int i = 0; i < chn; i++) { int o = 0, x = chx[i]; (void)o; int b = map[x * ROWS + chy[i]]; if (b == B_EMPTY && !(KINDS[STAGES[stage].map[x * ROWS + chy[i]]] & HARD)) continue; for (int j = (MAX(x, 1) - 1) / 8; j <= (x + 1) / 8 && j < NCH; j++) if (j * 8 < width) todo[j] = 1; } for (int j = 0; j < NCH; j++) if (todo[j]) chunk(j); }
static void restart(void) { begin(); memset(pose_, 0, sizeof pose_); cat_.anim = 0; cat_.blend = 0; king_.anim = 0; king_.pos = 0; yaw = 6900; for (int i = 0; i * 8 < width; i++) chunk(i); }
static int pausemenu(void) {
    int k = 0; ui_clear(0, 0, 256, 192); sfx(S_COUNT); snd_volume(300);
    for (int d = -1;; ) { if (d != k) { d = k; ui_hold(56, 106); ui_card(44, 58, 168, 98, 0x3070d8); ui_center(128, 70, "PAUSE", 2, 0xffd848); ui_center(128, 100, k == 0 ? "> PLAY ON <" : "PLAY ON", 1, k == 0 ? 0xffffff : 0x98b8f0); ui_center(128, 118, k == 1 ? "> TRY AGAIN <" : "TRY AGAIN", 1, k == 1 ? 0xffffff : 0x98b8f0); ui_center(128, 136, k == 2 ? "> TO THE MAP <" : "TO THE MAP", 1, k == 2 ? 0xffffff : 0x98b8f0); ui_show(); }
        hud_begin(); counters(); drawworld(0); picture(); e_input(); if (down & KEY_DOWN && k < 2) k++, sfx(S_COUNT); if (down & KEY_UP && k) k--, sfx(S_COUNT); if (tdown && ty > 94 && ty < 152 && tx > 48 && tx < 208) { k = (ty - 94) / 19; if (k > 2) k = 2; break; } if (down & KEY_START) { k = 0; break; } if (down & KEY_A) break; }
    snd_volume(1024); sfx(S_POWER); panel0(); return k;
}
static void freechunks(void) { for (int i = 0; i < NCH; i++) for (int k = 0; k < NL; k++) { free(chl[i][k]); chl[i][k] = 0; chn_[i][k] = 0; } }
static void foes(int n) { for (int i = 0; i < 10; i++) tspr[i] = -1; for (const unsigned char *q = STAGES[n].foes; q[2] != 255; q += 4) if (q[2] < 10 && tspr[q[2]] < 0) tspr[q[2]] = e_tex(T_spr[q[2]], 0); }      // only those who live here
static int play(int n) {                                                   // 1 won, 0 back to the map, -1 no lives left
    gold = sv.gold[n]; g.check = 0; load_stage(n); setpieces(theme); setground(theme); setbg(theme); foes(n); scenery(); panel0(); restart(); music(n == BOSS ? M_BOSS : theme + 1); g.item = 0;
    int fd = -16, dt = 0, res = 9, late = 0; chn = 0;
    while (res == 9) {
        e_input(); keys = held; down &= 0xffff; if (tdown && tx > 136 && ty > 58) drop_item();
        if (down & KEY_START && !g.dead && !g.won && !g.warpt) { int k = pausemenu(); if (k == 2) { res = 0; break; } if (k == 1) { g.dead = 1; lives++; } down = 0; }
        if (!g.dead) { step(); if (chn) blocks_changed(); if (g.dead) { music(M_NONE); sfx(S_MEOW); sfx(S_HURT); dt = 0; } }
        else if (++dt > 80) { for (; fd > -16; fd -= 2) { fade(fd); e_vsync(1); } if (--lives < 0) { res = -1; break; } int it = g.item, ck = g.check; load_stage(n); g.item = it; g.check = ck; restart(); music(n == BOSS ? M_BOSS : theme + 1); }
        if (dbg_cmd) { int c = dbg_cmd; dbg_cmd = 0; if (c == 99) g.won = 1; else if (c == 98) g.power = 1; else if (c == 97) g.mega = 540; else if (c == 96) g.khp = 1; else if (c == 95) g.khp = 0, g.kt = 130; else if (c == 94) g.dead = 1; else if (c == 93) lives = 0; else if (c >= 1000) { g.X = (c - 1000) * 16; g.px = g.X << 4; g.py = 40 << 4; g.cam = -9999; g.next = 0; const unsigned char *q = STAGES[n].foes; while (q[g.next * 4 + 2] != 255 && (q[g.next * 4] | (q[g.next * 4 + 3] & 1) << 8) < c - 1000) g.next++; } }
        hud_begin(); counters(); drawworld(1); if (g.warpt) fd = g.warpt < 34 ? -MAX(0, g.warpt - 17) : -16; else if (g.won > (stage == BOSS ? 200 : 190)) fd -= 1; else if (fd < 0) fd += 1;
        fade(MAX(fd, -16)); if (fd < -16) res = 1;
        
#ifdef COUNT
        { extern int e_nv, e_np; if (e_nv > dbg[4]) dbg[4] = e_nv; if (e_np > dbg[3]) dbg[3] = e_np; e_nv = e_np = 0; }
#endif
        dbg[1] = REG_VCOUNT; dbg[5] = vbl; int v0 = vbl; e_end(); hud_end(); e_vsync(1); late += vbl - v0 > 1; dbg[6] = late; frameno++; dbg[7] = g.X; dbg[2] = g.Y; dbg[0] = g.dead | g.won << 8 | g.hidden << 16;
        if (g.dead == 1 && dt == 0) { }
    }
    freechunks(); sv.gold[n] = gold; fade(-16); e_vsync(1); g.item = 0; return res;
}
// ------------------------------------------------------------------ the map
static int node = 0, cheat;                                               // the secret code: every stage is open until the title comes back
#define OPEN (cheat ? BOSS : sv.open)
static V3 roadat(int i, int dy) { return v3(ROAD[i * 2] * 16, dy, ROAD[i * 2 + 1] * 16); }
static int worldmap(void) {
    e_texreset(mark0); int tm[8], ts[6] = { 0 }; for (int i = 0; i < 8; i++) tm[i] = e_tex(MP_[i], 0); int tsea = e_tex(T_sea, 3); ts[1] = e_tex(T_scene[1], 0); ts[3] = e_tex(T_scene[3], 0); ts[5] = e_tex(T_scene[5], 0); tking = e_tex(T_king, 0);
    bg_off(); static u16 s[192]; for (int i = 0; i < 192; i++) s[i] = RGB15(7 + (i >> 4), 17 + (i >> 4), 31); bg_sky(s); ui_panel(S_map); music(M_MAP);
    int at = NODEAT[node], go = node, fd = -16, sel = -1, ex = roadat(at, 0).x, ez = roadat(at, 0).z, res = -1; cat_.anim = 0; yaw = 0; static const char *const NM[13] = { "HOUSE 1", "HOUSE 2", "GARDEN 1", "GARDEN 2", "ROOFTOPS 1", "ROOFTOPS 2", "HARBOR 1", "HARBOR 2", "SNOWY HILL 1", "SNOWY HILL 2", "CELLAR 1", "CELLAR 2", "THE RAT KING" };
    u32 want_ = 0;
    for (int out = 0;;) {
        e_input(); int mv = at != NODEAT[go]; if (dbg_cmd == 77) { dbg_cmd = 0; sv.open = 12; } if (dbg_cmd > 0 && dbg_cmd < 14) { node = go = dbg_cmd - 1; at = NODEAT[go]; dbg_cmd = 0; }
        if (!out && down & KEY_B) { node = go; out = 34; res = -1; sfx(S_COUNT); }      // back to the main menu
        if (!mv && !out) {
            node = go; int f = 0; V3 a = roadat(at, 0), b = roadat(MIN(at + 14, NROAD - 1), 0), c = roadat(MAX(at - 14, 0), 0); static const int KX[4] = { 1, -1, 0, 0 }, KZ[4] = { 0, 0, -1, 1 }; static const u32 K[4] = { KEY_RIGHT, KEY_LEFT, KEY_UP, KEY_DOWN };
            u32 press = held | want_; want_ = 0;
            if (press & (KEY_R | KEY_RIGHT)) f = 1; else if (press & (KEY_L | KEY_LEFT)) f = -1;      // right is always the next stage and left the one before, whichever way the road bends; up and down follow the road
            else for (int i = 2; i < 4; i++) if (press & K[i]) { int p = (b.x - a.x) * KX[i] + (b.z - a.z) * KZ[i], q = (c.x - a.x) * KX[i] + (c.z - a.z) * KZ[i]; if (node < 12 && p > 0 && p >= q) f = 1; else if (node && q > 0) f = -1; else if (node < 12 && p > q) f = 1; }
            if (f > 0 && node < OPEN) go = node + 1, sfx(S_COUNT); else if (f < 0 && node) go = node - 1, sfx(S_COUNT); else if (f > 0 && !(frameno & 15)) sfx(S_BUMP);
            if (tdown && ty > 150) down |= KEY_A;
            if (down & (KEY_A | KEY_START) && f == 0) { out = 1; res = node; sfx(S_MEOW); }
        } else if (mv) {
            int s = go > node ? 1 : -1, dz = roadat(CLAMP(at + s * 6, 0, NROAD - 1), 0).z - roadat(at, 0).z;      // a key that points back turns the cat round; any other one is kept for the next stage
            int back = down & (s > 0 ? KEY_L | KEY_LEFT : KEY_R | KEY_RIGHT); if (ABS(dz) > 200) back |= down & (dz > 0 ? KEY_UP : KEY_DOWN);
            if (back) { int t = node; node = go; go = t; s = -s; want_ = 0; } else if (down & (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN | KEY_L | KEY_R)) want_ = down & (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN | KEY_L | KEY_R);
            at += s > 0 ? MIN(3, NODEAT[go] - at) : -MIN(3, at - NODEAT[go]);
        }
        if (sel != node) { sel = node; ui_hold(0, 192); ui_clear(0, 0, 256, 192); ui_center(128, 18, NM[node], 2, 0); char b[32]; if (node < 12) { ui_ink(24, 58, "GOLDEN FISH", 0xb85010); if (!bigico) { bigico = malloc(19200); unlz(BIGICO, bigico); } for (int i = 0; i < 3; i++) { static u16 q[1600]; for (int j = 0; j < 1600; j++) { q[j] = bigico[1600 + j]; if (q[j] & BIT(15) && !(sv.gold[node] >> i & 1)) q[j] = RGB15(22, 20, 19) | BIT(15); } ui_pic(q, 40, 40, 24 + i * 44, 66); } } else ui_ink(24, 76, "HE STOLE EVERY FISH!", 0xc82030); sprintf(b, "ALL TOGETHER %d/36", golds()); ui_ink(24, 112, b, 0x384880); sprintf(b, "LIVES %d   FISH %d", lives, fishes); ui_ink(24, 126, b, 0x384880); ui_center(128, 164, "A: PLAY    B: MAIN MENU", 1, 0); ui_show(); }
        V3 p = roadat(at, 0); ex += (p.x - ex) / 10; ez += (p.z - ez) / 10; hud_begin(); 
        cam.eye = v3(CLAMP(ex, 6 * ONE, 26 * ONE), 9 * ONE, ez + 9 * ONE); cam.yaw = 0; cam.pitch = 4000; cam.tanv = FX(.42f); cam.shiftx = cam.shifty = 0; cam.near = 800; cam.far = 60 * ONE; e_begin(); lights(); 
        { Mtx m; m_yaw(&m, v3(16 * ONE, -900, 8 * ONE), 0, ONE); e_world(&m); e_poly(31, 1, F_FLAT); e_bind(tsea); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int o = frameno / 3 & 63; for (int i = -5; i < 5; i++) for (int j = -4; j < 4; j++) { V3 cc = v3((16 + i * 6 + 3) * ONE, -900, (8 + j * 5 + 2) * ONE); if (!e_seen(cc, 5 * ONE)) continue; m_yaw(&m, cc, 0, ONE); e_world(&m); GFX_BEGIN = GL_QUADS; int a = -3 * ONE, b = 3 * ONE, c = -2 * ONE, d = 3 * ONE; int u = (i & 1) * 32 + o, v = (j * 16) & 63; GFX_TEX_COORD = TEXTURE_PACK(u << 4, (v + 80) << 4); e_vtx(a, 0, d); GFX_TEX_COORD = TEXTURE_PACK((u + 96) << 4, (v + 80) << 4); e_vtx(b, 0, d); GFX_TEX_COORD = TEXTURE_PACK((u + 96) << 4, v << 4); e_vtx(b, 0, c); GFX_TEX_COORD = TEXTURE_PACK(u << 4, v << 4); e_vtx(a, 0, c); }
          for (int k = 0; k < 8; k++) { V3 c = v3((k % 4 * 8 + 4) * ONE, 0, (k / 4 * 8 + 4) * ONE); if (!e_seen(c, 7 * ONE)) continue; m_yaw(&m, c, 0, ONE); e_world(&m); e_poly(31, 1, F_FLAT); e_bind(tm[k]); GFX_COLOR = 0x7fff;
            for (int q = 0; q < 16; q++) { int X0 = ((q & 3) * 2 - 4) * ONE, Z0 = ((q >> 2) * 2 - 4) * ONE, X1 = X0 + 2 * ONE, Z1 = Z0 + 2 * ONE, U = (q & 3) * 32, W = (q >> 2) * 32; GFX_BEGIN = GL_QUADS; GFX_TEX_COORD = TEXTURE_PACK(U << 4, (W + 32) << 4); e_vtx(X0, 0, Z1); GFX_TEX_COORD = TEXTURE_PACK((U + 32) << 4, (W + 32) << 4); e_vtx(X1, 0, Z1); GFX_TEX_COORD = TEXTURE_PACK((U + 32) << 4, W << 4); e_vtx(X1, 0, Z0); GFX_TEX_COORD = TEXTURE_PACK(U << 4, W << 4); e_vtx(X0, 0, Z0); } } }
        for (int i = 0; i < 13; i++) { V3 n = roadat(NODEAT[i], 300); if (!e_seen(n, ONE)) continue; u32 c = i > OPEN ? 0x8888a0 : i == OPEN ? 0xff4048 : sv.gold[i] == 7 ? 0xffd030 : 0x40a0ff; Mtx m; m_yaw(&m, n, 0, ONE); e_world(&m); e_poly(31, 2, F_FLAT); e_bind(tfx); GFX_COLOR = COL5(c); GFX_BEGIN = GL_QUADS; int w = 2300; GFX_TEX_COORD = TEXTURE_PACK(48 << 4, 32 << 4); e_vtx(-w, 0, w); GFX_TEX_COORD = TEXTURE_PACK(64 << 4, 32 << 4); e_vtx(w, 0, w); GFX_TEX_COORD = TEXTURE_PACK(64 << 4, 16 << 4); e_vtx(w, 0, -w); GFX_TEX_COORD = TEXTURE_PACK(48 << 4, 16 << 4); e_vtx(-w, 0, -w); }
        for (int i = 0; i < NMAPT; i++) { V3 q = v3(MAPT[i].x << 8, 0, MAPT[i].y << 8); if (!e_seen(q, 2 * ONE)) continue; Mtx m; m_yaw(&m, q, (i * 811 & 4095) - 2048, MAPT[i].z); const u32 *q_ = MAPT[i].s == 1 && MAPT[i].i == 0 ? M_treelow : MAPT[i].s == 1 && MAPT[i].i == 1 ? M_bushlow : PROPS[MAPT[i].s][MAPT[i].i]; e_model(MODEL(q_), ts[MAPT[i].s], &m, 8 + i % 24, 31, F_TOON); }
        { V3 k = roadat(NODEAT[12], 0); k.x += 5000; k.z -= 3000; if (e_seen(k, 3 * ONE) && !sv.crown) { Mtx m; m_yaw(&m, k, -3000, 2600); a_play(&king_, 0, 0); a_tick(&king_, 128); e_actor(&king_, tking, &m, 40, 31, F_TOON); } }
        { a_play(&cat_, out && res >= 0 ? 15 : mv ? 2 : 0, 5); a_tick(&cat_, 128); V3 q = roadat(CLAMP(at + (go > node ? 4 : -4), 0, NROAD - 1), 0); int want = mv ? -(int)angleToDegrees(0) : 0; if (mv) { int dx = q.x - p.x, dz = q.z - p.z; want = ABS(dx) > ABS(dz) * 2 ? (dx > 0 ? 8192 : -8192) : ABS(dz) > ABS(dx) * 2 ? (dz > 0 ? 0 : 16384) : dx > 0 ? (dz > 0 ? 4096 : 12288) : dz > 0 ? -4096 : -12288; } int d = (short)((want - yaw) * 2) / 2; yaw += d / 5; Mtx m; p.y = 300; m_yaw(&m, p, yaw, 3600); e_actor(&cat_, tcat, &m, 50, 31, F_TOON); e_part(cat_.m, out && res >= 0 ? 4 : (frameno % 190) < 6 ? 3 : 1); }
        if (out) { if (++out > 34) fd -= 1; } else if (fd < 0) fd++;
        fade(MAX(-16, fd)); if (fd < -17) break; dbg[3] = GFX_POLYGON_RAM_USAGE; dbg[4] = e_lim; picture();
    }
    music(M_NONE); return res;
}
// ------------------------------------------------------------------ title, cards, the end
static void title(void) {
    stage = 2; gold = 0; load_stage(2); setpieces(1); setground(1); setbg(1); scenery(); restart(); int tlogo = e_tex(T_logo, 0); ui_panel(S_title); music(M_TITLE); int fd = -16, x = 0, out = 0, sel = sv.open || golds(), dr = -1, wipe = 0; cheat = 0;
    for (;;) {
        e_input(); g.cam = x++ / 2 % (STAGES[2].w * 16 - 256); g.camy = 64; g.X = g.cam + 120; g.tick++; g.ground = 1; g.vx = 20; g.still = 0; g.hearts = 3; for (int i = 0; i < NE; i++) g.ent[i].t = 0;
        { static const u16 CODE[7] = { KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_A, KEY_B, KEY_SELECT }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && !out) code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A;      // up down left right A B select; the A of it does not start the game
          if (code == 7) { code = 0; cheat = sel = out = 1; wipe = 0; sfx(S_POWER); } }
        { int y = 13; while (y > 2 && kind(g.X + 8, y * 16 + 8) & (SOLID | THIN)) y--; static int cy = 208; int w = y * 16; g.Y = cy += (w - cy) / 4; } g.face = 0;
        if (dr != sel) { dr = sel; ui_hold(0, 192); ui_clear(0, 0, 256, 192); if (sv.open || golds()) { ui_center(128, 72, sel ? "> CONTINUE <" : "CONTINUE", 2, sel ? 0 : 0xa0a0c0); ui_center(128, 104, !sel ? "> NEW GAME <" : "NEW GAME", 2, !sel ? 0 : 0xa0a0c0); } else ui_center(128, 88, "TOUCH TO START", 2, 0); ui_center(128, 168, "NEW SHAGGY CAT", 1, 0xd0e8ff); ui_show(); }
        hud_begin(); drawworld(1); { e_bind(tlogo); int b = (sinq(frameno * 200) >> 5); V3 p = cam.eye; p.y += -10240 + 9000 + b; p.z -= 12 * ONE; e_quad(p, 34000, 17000, 0, 0, 256, 128, 0, 0xffffff, 31, 50); } if (out) fd--; else { if (fd < 0) fd++; if ((sv.open || golds()) && down & (KEY_UP | KEY_DOWN)) sel ^= 1, sfx(S_COUNT); if (tdown && (sv.open || golds())) { int s = ty < 98; if (s == sel) out = 1; else sel = s, sfx(S_COUNT); } else if (tdown) out = 1; if (down & (KEY_A | KEY_START)) out = 1; if (out) { if (!sel && (sv.open || golds()) && !wipe) { out = 0; wipe = 1; ui_clear(0, 0, 256, 192); ui_center(128, 72, "ERASE THE OLD GAME?", 1, 0xffd848); ui_center(128, 96, "NEW GAME AGAIN: YES", 1, 0); } else sfx(S_MEOW); } if (wipe && sel) wipe = 0; }
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    if (!sel) { memset(&sv, 0, sizeof sv); sv.magic = 0x5353434e; } freechunks(); node = sv.open;
}
static void words(const char *a, const char *b, int n, int snd) { hud_begin(); setbg(snd == M_OVER ? 2 : 1); bg_move(0, 30, 0, 12); music(snd); ui_panel(S_title); ui_center(128, 74, a, 2, 0xffd848); ui_center(128, 108, b, 1, 0); for (int i = 0; i < n; i++) { e_input(); cam.eye = v3(0, 7400, 7 * ONE); cam.yaw = cam.pitch = 0; cam.tanv = FX(.35f); cam.shiftx = cam.shifty = 0; cam.near = 400; cam.far = 30 * ONE; e_begin(); lights(); Mtx m; m_yaw(&m, v3(0, 0, 0), 1200, 6200); a_play(&cat_, snd == M_OVER ? 14 : 15, 6); a_tick(&cat_, 128); e_actor(&cat_, tcat, &m, 20, 31, F_TOON); e_part(cat_.m, snd == M_OVER ? 3 : 4); fade(MIN(0, MAX(i - 16, n - 17 - i < 0 ? -(i - n + 17) : -99) > 0 ? 0 : i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0)); hud_begin(); picture(); if (i > 60 && i < n - 17 && (tdown || down & (KEY_A | KEY_START))) i = n - 17; } }
static void ending(void) {
    sv.crown = 1; store(); int all = golds() == 36; words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 420, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 360, M_END);
    ui_photo(S_photo); ui_center(128, 172, "THE REAL SHAGGY", 1, 0); for (int i = 0; i < 1200; i++) { e_input(); cam.eye = v3(0, 7400, 7 * ONE); e_begin(); lights(); Mtx m; m_yaw(&m, v3(0, 0, 0), 1200, 6200); a_play(&cat_, 13, 10); a_tick(&cat_, 128); e_actor(&cat_, tcat, &m, 20, 31, F_TOON); e_part(cat_.m, 1); fade(i < 16 ? i - 16 : 0); hud_begin(); hud_text(76, 24, "THANKS FOR PLAYING", 1); picture(); if (i > 90 && (tdown || down & (KEY_A | KEY_START))) break; } fadeout();
}
int main(void) {
    e_init(); e_toon(DAY); static const u16 ed[8] = { RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2) }; e_edges(ed); ui_init(ICOP, ICOT, NICO, FONTSTR, FONTB); fade(-16);
    tcat = e_tex(T_cat, 0); tfx = e_tex(T_fx, 0); mark0 = e_texmark(); common();
    cat_.m = MODEL(M_cat); king_.m = MODEL(M_king); bell_.m = MODEL(M_bell); post_.m = MODEL(M_post); spr_.m = MODEL(M_spring); fish_.m = MODEL(M_fish);
    save_init("/newshaggy.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != 0x5353434e || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = 0x5353434e; } snd_init();
    for (int from = -1;; ) {
        dbg_state = 1; title(); if (from >= 0 && (sv.open || golds())) node = from; else lives = 5, fishes = score = 0;
        from = -1;
        for (;;) {
            dbg_state = 2; int n = worldmap(); common(); if (n < 0) { store(); from = node; break; } dbg_state = 3; int r = play(n);
            if (r > 0) { if (n == BOSS) { ending(); break; } if (n == sv.open) sv.open++; if (n + 1 <= sv.open) node = n; store(); } else { store(); if (r < 0) { words("GAME OVER", "SHAGGY NEEDS A NAP", 300, M_OVER); break; } }
        }
    }
}
