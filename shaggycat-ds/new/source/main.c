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
static int tcat, titem, tth, tpr, tking, tdeco, tglow, tfx, tfill, tlip, ttop, tends, twater, tbrick, tplank, mark0, mark1, frameno, night, tint = 0x7fff, dead_, iris = 999, irx, iry;
static Actor cat_, king_; static int yaw, squashy, blinkt;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int golds(void) { int n = 0; for (int i = 0; i < BOSS; i++) for (int k = 0; k < 3; k++) n += sv.gold[i] >> k & 1; return n; }
static void picture(void) { e_end(); hud_end(); e_vsync(1); frameno++; }
static void fadeout(void) { for (int i = 0; i > -17; i -= 2) { fade(i); e_vsync(1); } }
// ------------------------------------------------------------------ the ground, flat tiles: one display list for every 8 columns
#define NCH 42
#define NL 6
static u32 *chl[NCH][NL]; static short chn_[NCH][NL]; static u32 buf[7000]; static int bn, bk; static u32 *bcmd;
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
static int D_(int x, int y) { if (y < 0) y = 0; return x < 0 || x >= width || Q_(x, y); }
static u32 dim(u32 c, int x, int y) {                                    // thick masonry gets darker towards its middle; x, y: a corner between four blocks
    int d = 0; for (int k = 1; k < 4 && d == k - 1; k++) { int in = 1; for (int i = -k; i < k && in; i++) in = D_(x + i, y - k) && D_(x + i, y + k - 1) && D_(x - k, y + i) && D_(x + k - 1, y + i); d += in; }
    static const u8 F[4] = { 32, 30, 28, 27 }; return (c & 31) * F[d] >> 5 | (c >> 5 & 31) * F[d] >> 5 << 5 | (c >> 10 & 31) * F[d] >> 5 << 10;
}
#define CX(x) (((x) - c0 - 4) << 12)
#define CY(y) MIN((8 - (y)) << 12, 32767)
static void front(int c0, int x0, int x1, int y0, int y1, int u, int v) { vx_(CX(x0), CY(y1), 0, u, v + (y1 - y0) * 16); vx_(CX(x1), CY(y1), 0, u + (x1 - x0) * 16, v + (y1 - y0) * 16); vx_(CX(x1), CY(y0), 0, u + (x1 - x0) * 16, v); vx_(CX(x0), CY(y0), 0, u, v); }
static void bit_(int X, int Y, int w, int h, int u, int v) { X <<= 8; Y <<= 8; w <<= 8; h <<= 8; vx_(X, MIN(Y - h, 32767), 0, u, v + (h >> 8)); vx_(X + w, MIN(Y - h, 32767), 0, u + (w >> 8), v + (h >> 8)); vx_(X + w, MIN(Y, 32767), 0, u + (w >> 8), v); vx_(X, MIN(Y, 32767), 0, u, v); }      // in dots
static void keep(int ch, int k) { while (bk < 4) bk++; free(chl[ch][k]); chl[ch][k] = 0; chn_[ch][k] = bn; if (bn > 2) { chl[ch][k] = malloc(bn * 4); memcpy(chl[ch][k], buf, bn * 4); DC_FlushRange(chl[ch][k], bn * 4); } else chn_[ch][k] = 0; }
static void chunk(int ch) {
    int c0 = ch * 8, c1_ = MIN(c0 + 8, width); static u8 done[8][ROWS + 1]; const u32 white = tint; const int metal = (tint & 31) * 19 / 31 | (tint >> 5 & 31) * 21 / 31 << 5 | (tint >> 10 & 31) * 27 / 31 << 10;
    // 0: earth, in pieces as large as possible; at the round ends of the top it begins lower down
    #define TOP(i, j) (G_(i, j) && !G_(i, (j) - 1))
    #define FULL(i, j) (G_(i, j) && !(TOP(i, j) && END(i, j)))
    cb(); c1(0x40, 1); c1(0x20, white); memset(done, 0, sizeof done);
    for (int y = 0; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (FULL(x, y) && !done[x - c0][y]) { int a = x, b = y; while (a < c1_ && FULL(a, y) && !done[a - c0][y]) a++; for (;;) { b++; if (b >= ROWS) break; int i; for (i = x; i < a; i++) if (!FULL(i, b) || done[i - c0][b]) break; if (i < a) break; } for (int i = x; i < a; i++) for (int j = y; j < b; j++) done[i - c0][j] = 1; front(c0, x, a, y, b, (x & 3) * 16, (y & 3) * 16); }
        else if (TOP(x, y) && END(x, y)) bit_((x - c0 - 4) * 16, (8 - y) * 16 - 5, 16, 11, (x & 3) * 16, (y & 3) * 16 + 5); keep(ch, 0);
    // 1: what grows on top: it stands up 8 dots and hangs down. 5: its round ends
    #define THIN_(i, j) ((j) < ROWS - 1 && !G_(i, (j) + 1))
    cb(); c1(0x40, 1); c1(0x20, white); for (int y = 1; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (TOP(x, y) && !END(x, y)) { int a = x, t = THIN_(x, y); while (a < c1_ && TOP(a, y) && !END(a, y) && THIN_(a, y) == t) a++; bit_((x - c0 - 4) * 16, (8 - y) * 16 + 8, (a - x) * 16, t ? 24 : 32, (x & 3) * 16, 0); x = a - 1; } keep(ch, 1);
    cb(); c1(0x40, 1); c1(0x20, white); for (int y = 1; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (TOP(x, y) && END(x, y)) bit_((x - c0 - 4) * 16, (8 - y) * 16 + 8, 16, THIN_(x, y) ? 24 : 32, (x & 3) * 16, (END(x, y) - 1) * 32); keep(ch, 5);
    // 2: light on the left sides, shade on the right ones and below
    cb(); c1(0x40, 1); c1(0x20, white); for (int x = c0; x < c1_; x++) for (int y = 0; y < ROWS; y++) {
        int gr = G_(x, y), q = Q_(x, y), pl = map[x * ROWS + y] == B_PLANK, X = (x - c0 - 4) * 16, Y = (8 - y) * 16; if (!gr && !q && !pl) continue;
        #define SAME(i, j) (gr ? G_(i, j) : pl ? ((i) >= 0 && (i) < width && (j) >= 0 && map[(i) * ROWS + (j)] == B_PLANK) : Q_(i, j) == q)
        int L = !SAME(x - 1, y), R = !SAME(x + 1, y), h = pl ? 8 : 16, top = gr && !G_(x, y - 1);
        if (pl) continue; int cut = top ? 5 : 0; if (L) bit_(X, Y - cut, 16, h - cut, 0, cut); if (R) bit_(X, Y - cut, 16, h - cut, 16, cut);
        if (!SAME(x, y + 1) && y < ROWS - 1) bit_(X, Y, 16, 16, 32, 0); if (q && !Q_(x, y - 1) && !G_(x, y - 1)) bit_(X, Y, 16, 16, 48, 0);
    } keep(ch, 2);
    // 3: bricks, 4: planks
    cb(); c1(0x40, 1); for (int x = c0; x < c1_; x++) for (int y = 0; y < ROWS; y++) { int q = Q_(x, y); if (!q) continue; u32 t = q == 2 ? metal : white; int v = Q_(x, y - 1) == q ? 0 : 16;
        c1(0x20, dim(t, x, y + 1)); vx_(CX(x), CY(y + 1), 0, 0, v + 16); c1(0x20, dim(t, x + 1, y + 1)); vx_(CX(x + 1), CY(y + 1), 0, 16, v + 16); c1(0x20, dim(t, x + 1, y)); vx_(CX(x + 1), CY(y), 0, 16, v); c1(0x20, dim(t, x, y)); vx_(CX(x), CY(y), 0, 0, v); } keep(ch, 3);
    cb(); c1(0x40, 1); c1(0x20, white); for (int y = 0; y < ROWS; y++) for (int x = c0; x < c1_; x++) if (map[x * ROWS + y] == B_PLANK) { int a = x; while (a < c1_ && map[a * ROWS + y] == B_PLANK) a++; int n = a - x; if (n > 1) bit_((x - c0 - 4) * 16, (8 - y) * 16, (n & ~1) * 16, 8, 0, 0); if (n & 1) bit_((a - 1 - c0 - 4) * 16, (8 - y) * 16, 16, 8, n > 1 ? 16 : 0, 0); x = a; } keep(ch, 4);
}
// ------------------------------------------------------------------ scenery on free ground, behind the way
#define KINDS_ 9
static struct { short x, y; u8 m; } prop[80]; static int nprop;
static void scenery(void) {
    u8 wide[KINDS_], high[KINDS_]; for (int i = 0; i < KINDS_; i++) wide[i] = (PROPS[theme][i].w + 9) / 16, high[i] = (PROPS[theme][i].h + 13) / 16;
    u32 r = 991 + stage * 7717; u8 age[KINDS_]; memset(age, 9, sizeof age); nprop = 0; if (stage == BOSS) return;
    for (int x = 1; x < width - 2 && nprop < 80; x++) {
        int y; for (y = 5; y < 15; y++) if (G_(x, y)) break; if (y > 14) continue;
        int best = -1, bs = -40; r = r * 1103515245u + 12345u;                  // of all that fit here, one that has not been seen for long
        for (int k = 0; k < KINDS_; k++) {
            int w = wide[k], h = high[k], ok = age[k] > 3; for (int i = x - (w > 1); i <= x + w && ok; i++) { if (!G_(i, y) || G_(i, y - 1)) ok = 0; for (int j = y - h; j < y && ok; j++) if (j >= 0 && i >= 0 && i < width) { int b = map[i * ROWS + j]; if (b != B_EMPTY && b != B_FISH && b != B_GOLD) ok = 0; } }      // nothing may hang in front of it or go through it
            for (int i = x - 2; i <= x + w + 1 && ok; i++) if (i >= 0 && i < width) for (int j = 0; j < y; j++) { int b = map[i * ROWS + j]; if (b == B_POST || b == B_BELL || b == B_CIN) ok = 0; }
            if (!ok) continue; r = r * 1103515245u + 12345u; static const u16 SAME[6] = { 0x0a7, 0x013, 0x002, 0x01d, 0x1c9, 0x00e }; int s = age[k] * 40 + (r >> 16) % 170 - (SAME[theme] >> k & 1) * 150; if (s > bs) bs = s, best = k;
        }
        if (best < 0) continue; int w = wide[best]; r = r * 1103515245u + 12345u; for (int k = 0; k < KINDS_; k++) if (age[k] < 9) age[k]++; age[best] = 0;
        prop[nprop].x = x * 16 + w * 8; prop[nprop].y = y * 16; prop[nprop++].m = best; x += w + 1 + (r >> 28) % 5;
    }
}
static void common(void) { e_texreset(mark0); titem = e_tex(T_items, 0); tglow = e_tex(T_glow, 0); tth = e_sheet(T_things, C_things, NG_things); mark1 = e_texmark(); }
static void setpieces(int t) { e_texreset(mark1); tpr = e_sheet(T_props[t], C_props[t], 18) + (night ? 9 : 0); tdeco = e_tex(T_deco[t], 0); }
static void setground(int t) { int q = stage == BOSS ? 6 : t; tfill = e_tex(GT_fill[q], 3); tlip = e_tex(GT_lip[q], 1); ttop = e_tex(T_edge, 0); tends = e_tex(GT_ends[q], 0); twater = T_water[t] ? e_tex(T_water[t], 1) : -1; tbrick = e_tex(GT_brick[q], 1); tplank = e_tex(GT_plank[q], 1); if (stage == BOSS) tking = e_tex(T_king, 0); }
// every second stage of a world is played at night; the first one on the roofs at sunset
static void setbg(int t, int n) { bg_layers(&FAR[t], &NEAR[t], n); if (SKY[t][n]) { bg_over(B_sky, n ? M_sky1 : M_sky0, P_sky + (n ? 32 : t == 2 ? 16 : 0), SKY[t][n]); int k = n ? 2 : t == 2; static const u8 OX[6] = { 0, 178, 150, 184, 0, 176 }, OY[6] = { 0, 6, 26, 4, 0, 2 }; bg_orb(t ? ORB[k] : 0, ORBP[k], OX[t], OY[t]); } else { bg_over(0, 0, 0, 0); bg_orb(0, 0, 0, 0); } }
// ------------------------------------------------------------------ one picture of the game
#define WX(x) ((int)(x) << 8)
#define WY(y) ((256 - (int)(y)) << 8)
static Mtx tiltm; static int tilted;
static void where(Mtx *m, int x, int y, int z, int yw, int s) { V3 p = v3(WX(x), WY(y), z); if (tilted) { V3 q = { p.x - 8 * ONE, p.y - ONE, p.z }, o; m_place(&tiltm, q, &o); Mtx a; m_euler(&a, v3(0, 0, 0), 0, yw, 0, s); for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m->m[i * 3 + j] = mulq(a.m[i * 3], tiltm.m[j]) + mulq(a.m[i * 3 + 1], tiltm.m[3 + j]) + mulq(a.m[i * 3 + 2], tiltm.m[6 + j]); m->m[9] = o.x; m->m[10] = o.y; m->m[11] = o.z; } else m_yaw(m, p, yw, s); }
static void sprite(int k, int x, int y, int z, int w, u32 col, int al, int id, int rot) { e_bind(tfx); e_quad(v3(WX(x), WY(y), z), w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, id); }
// flat things lie on sheets behind the cat: the world made larger about the eye by k / 4096, so that they look the same as at depth 0
enum { K_DECO = 4720, K_PROP = 4420, K_EARTH = 4240, K_EDGE = 4220, K_TILE = 4200, K_ITEM = 4170, K_FRONT = 3960, K_WATER = 4000 };
static V3 sheet_(V3 p, int k) { V3 e = cam.eye; return v3(e.x + mulq(p.x - e.x, k), e.y + mulq(p.y - e.y, k), e.z + mulq(p.z - e.z, k)); }
static u32 tone(void) { static const u32 T[6] = { 0xf0dcd0, 0xc8d4ff, 0xc8c8ff, 0xc8d4ff, 0xccc8ff, 0xc8dcff }; return night ? T[theme] : 0xffffff; }           // things to pick up stay bright at night
static void flat(int t, int u, int v, int w, int h, int X, int Y, int k, int sx, int sy, int id, int mir) {      // X: middle, Y: lower edge, in dots * 16
    int W = w * sx >> 4, H = h * sy >> 4; e_bind(t); e_half = 8; e_quad(sheet_(v3(X << 4, (256 << 8) - (Y << 4) + H / 2, 0), k), mulq(W, k), mulq(H, k), mir ? u + w : u, v, mir ? u : u + w, v + h, 0, tone(), 31, id); e_half = 0;
}
// a picture of a thing by its anchor, the middle of its foot; x, y in dots * 16
static void pic(int base, const Pic *p, int x, int y, int k, int sx, int sy, int id, int mir, int rot, u32 col, int al) {
    int w = p->w, h = p->h, ox = mir ? -(p->ox + w) : p->ox, u = p->u, v = p->v; e_bind(base + p->g); e_half = 8;
    e_quad(sheet_(v3((x << 4) + mulq(ox * 256 + w * 128, sx), (256 << 8) - (y << 4) - mulq(p->oy * 256 + h * 128, sy), 0), k), mulq(mulq(w << 8, sx), k), mulq(mulq(h << 8, sy), k), mir ? u + w : u, v, mir ? u : u + w, v + h, rot, col, al, id); e_half = 0;
}
#define THING(i) (&P_things[i])
static const u16 MOON[32] = { [0 ... 10] = RGB15(2, 3, 8), [11 ... 20] = RGB15(4, 6, 12), [21 ... 31] = RGB15(8, 11, 18) }, WARM[32] = { [0 ... 10] = RGB15(3, 2, 4), [11 ... 20] = RGB15(6, 4, 5), [21 ... 31] = RGB15(12, 8, 6) }, TORCH[32] = { [0 ... 10] = RGB15(5, 5, 9), [11 ... 20] = RGB15(10, 9, 14), [21 ... 31] = RGB15(17, 14, 16) };      // by night this light is added to his black fur
static const u16 DAY[32] = { [0 ... 10] = RGB15(17, 15, 23), [11 ... 18] = RGB15(24, 24, 29), [19 ... 31] = 0x7fff };
static void lights(void) {                                              // the light of the place falls on him too: lamps and the fire in the house, the moon outside, torches in the cellar
    static int now = -1; int m = theme == 4 ? 3 : night ? theme == 0 ? 2 : 1 : 0; if (now != m) { now = m; GFX_CONTROL = (GFX_CONTROL & ~0x3002) | (m ? 2 : 0); e_toon(m == 3 ? TORCH : m == 2 ? WARM : m ? MOON : DAY); }
    static const u32 K[6][2] = { { 0xffdcb0, 0x604470 }, { 0xb8ccff, 0x384890 }, { 0xd0d4ff, 0x5858c0 }, { 0xb8ccff, 0x3858a0 }, { 0xffd0a0, 0x584498 }, { 0xc0dcff, 0x4068a8 } };
    if (night) e_soft(K[theme][0], K[theme][1]); else if (stage == BOSS) e_soft(0xfff0d8, 0x8860c8); else if (theme == 4) e_soft(0xffe8d0, 0x7070c0); else if (theme == 2) e_soft(0xfff0dc, 0x684870); else e_soft(0xffffff, 0x384058);
}
static void decolight(void) { static const u32 K[6][2] = { { 0xb89088, 0x483048 }, { 0x7888c8, 0x283060 }, { 0x7878c0, 0x2c2c68 }, { 0x7888c8, 0x283868 }, { 0x9888b8, 0x403068 }, { 0x88a0d0, 0x304878 } }; if (night) e_soft(K[theme][0], K[theme][1]); else if (theme == 2) e_soft(0xfff0dc, 0x684870); else if (theme == 4) e_soft(0xe0d8ff, 0x605898); else e_soft(0xffffff, 0x606880); }
static void glow(int x, int y, int k, int w, int id) { int f = sinq(frameno * 700 + x * 900) / 60 + sinq(frameno * 1330 + x * 70) / 110; e_bind(tglow); e_quad(sheet_(v3(x << 4, (256 << 8) - (y << 4), 0), k), mulq(w << 8, ONE + f), mulq(w << 8, ONE + f), 0, 0, 32, 32, 0, 0xffffff, night ? 31 : 15, id); }      // the shine round a flame or a lamp, never quite still; x, y in dots * 16
#define POSTZ -700
static int sy_;
static int catyaw(void) { int want = g.face ? -6900 : 6900; if (g.won > 48 && stage != BOSS) want = 0; if (stage == BOSS && g.won > 1) want = 0; if (g.warpt) want = 0; if (g.won && g.won <= 24 && stage != BOSS) return yaw = 8192; yaw += (want - yaw) / 4; return yaw; }
static void model(Mtx *m, int x, int y, int z, int yw, int roll, int s, int lift) {      // turned to the side, then leaned over about a point lift dots above his feet
    Mtx a; m_yaw(&a, v3(0, 0, 0), yw, s); int c = cosq(roll), n = sinq(roll); for (int i = 0; i < 9; i += 3) { m->m[i] = mulq(a.m[i], c) - mulq(a.m[i + 1], n); m->m[i + 1] = mulq(a.m[i], n) + mulq(a.m[i + 1], c); m->m[i + 2] = a.m[i + 2]; }
    m->m[9] = WX(x) + mulq(lift << 8, n); m->m[10] = WY(y) + (lift << 8) - mulq(lift << 8, c); m->m[11] = z;
}
static void drawcat(int t) {
    Actor *a = &cat_; int an = 0, bl = 5, sp = 128, y = g.Y + 16, x = g.X + 8, s = 3300, sy = ONE, sx = ONE, roll = 0, z = 0, eyes = 0;
    if (g.dead) {                                                        // he freezes with his fur on end, then flies up, turns over and falls out of the picture
        an = 8; bl = 2; sp = 60; eyes = 5; a_play(a, an, bl); a_tick(a, sp); yaw += (0 - yaw) / 3; if (t < 24) { x += t < 14 ? (t & 2 ? 1 : -1) : 0; int k = t < 8 ? t * 110 : 880; sx += k; sy += k * 3 / 4; z = 1200; }
        else { int q = t - 24; y += (q * q * 5 - q * 116) / 16; sx += 880; sy += 700; z = 2500 + MIN(q, 60) * 100; roll = -(g.face ? -1 : 1) * q * q * 9; if (roll > 16384 || roll < -16384) roll = roll > 0 ? 16384 : -16384; roll += sinq(q * 900) / 3; }
        Mtx m; model(&m, x, y, z, yaw, roll, s, 12); m_scale(&m, sx, sy, sx); if (t < 5) e_soft(0xffffff, 0xffffff); e_actor(a, tcat, &m, 20, 31, F_TOON); e_part(a->m, eyes); lights();
        if (t < 20) for (int i = 0; i < 6; i++) { int q = i * 5461 + 2000, d = 15 + t; sprite(0, x + (cosq(q) * d >> 12), y - 12 - (sinq(q) * d >> 12), 2600, 1100 + (20 - t) * 90, i & 1 ? 0xffe858 : 0xffffff, 31, 51, t * 700); }
        return;
    }
    else if (g.warpt) { an = 12; }
    else if (g.won && stage != BOSS) { if (g.won <= 24) an = 21, sp = 24, bl = 3; else if (g.won < 44) an = g.won < 35 ? 3 : 4, bl = 3; else if (g.won < 49) an = 12, bl = 2; else an = 15, bl = 6; }
    else if (g.won) an = 15;
    else if (g.stop || g.inv > 92) { an = 8; bl = 2; int k = g.stop ? 7 - g.stop : 7 + (120 - g.inv); roll = (g.face ? -1 : 1) * (k < 7 ? k * 420 : MAX(0, 2940 - (k - 7) * 100)); eyes = 5; if (g.stop) sx = ONE + 500, sy = ONE - 420; }      // thrown back, bent over backwards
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
    static int by; by += (aside() * 256 - by) / 4; x += (by + (by < 0 ? -128 : 128)) / 256;
    // squash and stretch
    int want = g.spin ? -420 : g.pounce ? 900 : !g.ground && !g.dead ? CLAMP(ABS(g.vy) * 6, 0, 420) : 0; static int wg; if (g.ground && !wg) squashy = an == 12 || sy_ ? -1500 : -700; sy_ = g.pounce; wg = g.ground; squashy += (want - squashy) / 4; sy += squashy; sx -= squashy / 2;
    if (g.mega) { int m = g.mega, k = m < 40 ? m * 26 : MIN(1040, (540 - m) * 26); s = 3300 + k * 6; if (m < 70 && (m & 4)) s = s * 7 / 8; }
    if (g.inv && g.inv < 92 && (g.inv & 3) < 1) return;
    int Z_ = 0; if (g.won && stage != BOSS) {      /* down the post as far as its cushion, his paws round it, then off it: a hop round its front on to the ground beside it */
        if (g.won <= 24) y = MIN(y, 217), x += 6, Z_ = POSTZ; /* right up against the pole */ else if (g.won < 44) { int k = g.won - 24, h = sinq(k * 819); y -= 7 * (20 - k) / 20 + (h * 17 >> 12); x += MAX(0, 6 - k); Z_ = h * 9 / 10 + (k < 8 ? 0 * (8 - k) / 8 : 0); } }
    if (g.boing > 14) { int k = g.boing; y += k > 18 ? (22 - k) * 2 : 8; sy -= 900; sx += 500; }      // down with the pad
    if (g.warpt && g.warpt < 34) { int k = g.warpt; y -= k < 18 ? sinq(k * 910) * 12 >> 12 : 0; if (k > 10) { int q = MIN(k - 10, 16); y += q / 4; s = s * (32 - q) / 32; } }
    Mtx m; if (roll) model(&m, x, y, 0, catyaw(), roll, s, 11); else where(&m, x, y, Z_, catyaw(), s);
    if (g.warpt > 27) return;
    if (g.wall && an == 11) m.m[9] += g.wall * mulq(s, 2000);              // right up against the wall
    if (sy != ONE) m_scale(&m, sx, sy, sx);
    if (g.pounce && !g.spin) for (int i = 0; i < 4; i++) { static const s8 LX[4] = { -7, -2, 3, 8 }, LH[4] = { 20, 34, 28, 16 }; int h = LH[(i + frameno / 2) & 3]; e_bind(-1); e_quad(v3(WX(g.X + 8 + LX[i]), WY(g.Y - 6 - h / 2), -1200), 300, h << 8, 0, 0, 1, 1, 0, 0xffffff, 13, 49); }      // the wind of the drop
    if (g.power) e_soft(0xffd8ec, 0x604858); if (g.stop > 3) e_soft(0xffffff, 0xffffff);
    e_actor(a, tcat, &m, 20, 31, F_TOON); if (++blinkt > 190) blinkt = 0; int eye = eyes ? eyes : an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 4 ? 2 : blinkt < 7 ? 3 : 1; e_part(a->m, eye); if (g.power || g.stop) lights();
    if (g.stop) { int k = 7 - g.stop; sprite(11, x + (g.face ? -8 : 8), y - 13, 2600, 2300 + k * 260, k < 3 ? 0xffffff : 0xffe050, 31 - k * 3, 52, k * 900); }
    if (g.power) { V3 o; a_bone(a, &m, 3, v3(0, 3400, 3480), &o); Mtx w; m_euler(&w, o, 2600, yaw, 1500, mulq(s, 3500)); e_model(MODEL(M_yarn), titem, &w, 21, 31, F_TOON); }
}
typedef struct { short t, an, yaw; int pos; } Pose; static Pose pose_[NE]; static int tspr[10];
static void drawfoe(int i, int run) {                                       // pictures made beforehand from detailed models
    Ent *e = &g.ent[i]; int t = e->t, an = 0, sp = 128, yw = e->d > 0 ? 6900 : -6900, x = e->x + 8, y = e->y + 16;
    if (t >= E_MILK && t <= E_BALL) {
        static const u8 I[] = { I_MILK, I_FACE, I_YARN, I_TUNA, I_YARN }; int k = I[t - E_MILK], ro = t == E_YARN || t == E_BALL ? (x + y) * (e->d < 0 ? 260 : -260) : 0, sw = t == E_LIFE || t == E_MILK ? sinq(frameno * 500) / 14 : 0, z = t == E_BALL ? 3300 : ONE + 200;
        pic(tth, THING(k), x * 16, (t == E_LIFE ? y - 8 : t == E_BALL ? y - 1 : y) * 16, ONE - 30, z + sw, z - sw, 24 + i, 0, ro, 0xffffff, 31); return;
    }
    if (t == E_POP) { pic(tth, THING(I_FISH0), x * 16, y * 16, ONE - 30, ONE, ONE, 24 + i, e->d < 0, frameno * 1500, 0xffffff, 31); return; }
    if (t == E_CHEESE) { pic(tth, THING(I_CHEESE), x * 16, (y + 2) * 16, ONE - 60, ONE + 700, ONE + 700, 24 + i, 0, frameno * (e->d < 0 ? 900 : -900), 0xffffff, 31); return; }
    if (t == E_PUFF) { sprite(1, x, y - 8, 1000, 3000 + e->tm * 200, 0xffffff, 31 - e->tm, 24 + i, 0); return; }
    int gone = t == E_GONE; if (gone) t = e->was; if (t < 1 || t > 9) { if (gone && t == E_CHEESE) pic(tth, THING(I_CHEESE), x * 16, y * 16, ONE - 60, ONE + 700, ONE + 700, 24 + i, 0, frameno * 1900, 0xffffff, 31); return; }
    const Sheet *q = &SHEET[t]; Pose *p = &pose_[i]; if (tspr[t] < 0) return;
    switch (t) { case E_DOG: an = e->st == 4 || e->st == 2 ? 2 : e->st ? 1 : 0; sp = e->st == 3 ? 330 : e->st && e->tm < 18 ? 256 : 160; break; case E_FROG: an = e->st; break; case E_BAT: an = e->st ? 0 : 1; sp = 180; break; case E_CRAB: if (!(e->tm & 64)) sp = 0; break; case E_BIRD: sp = 150; break; }
    if (gone) an = t == E_DOG ? 2 : p->an;                              // beaten: he keeps looking where he looked, and turns over in the air
    if (e->age < 2 || p->t != t) p->t = t, p->an = an, p->pos = 0, p->yaw = yw; if (p->an != an) p->an = an, p->pos = 0; if (run && !gone) p->pos += sp; if (!gone) p->yaw += (yw - p->yaw) / 5;
    int len = q->a[an].len << 8; if (p->pos >= len) p->pos = t == E_FROG && an ? len - 1 : p->pos % len; int f = q->a[an].at + (p->pos * q->a[an].n) / len, left = p->yaw < 0;
    if (q->n && !gone && !(t == E_DOG && an == 2) && ABS(p->yaw) < 5200) f = q->n - (ABS(p->yaw) < 2400 ? 1 : 2);                   // turning round: from the side, half, from the front
    if (t == E_SPID && !gone) {      // his thread runs up to whatever is above him, or out of the picture
        int top = g.camy - 24; for (int r = (y - 24) >> 4; r >= 0; r--) if (KINDS[map[(x >> 4) * ROWS + r]] & HARD) { top = MAX(top, r * 16 + 15); break; }
        e_poly(31, 24 + i, F_FLAT | F_TWO); e_bind(-1); Mtx w; m_yaw(&w, v3(WX(x), WY(y - 12), 0), 0, ONE); m_scale(&w, ONE, 4 * ONE, ONE); e_world(&w); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int h = (MAX(y - 12 - top, 0) << 8) / 4; e_vtx(-70, 0, 0); e_vtx(70, 0, 0); e_vtx(70, h, 0); e_vtx(-70, h, 0); }
    int u = f % q->per * q->w, v = f / q->per * q->h, cy = y - q->foot + q->h / 2, rot = 0, sx = ONE, sy = ONE; u32 col = tone();
    if (t == E_DOG && !gone) {                                            // hit: he turns over in the air, lies on his back and kicks, then gets up red with anger
        if (e->st == 4) rot = e->d * e->tm * 1500; else if (e->st == 2) { int k = e->tm; rot = 16384 + (k > 84 ? sinq(k * 5200) / 3 : sinq(k * 1100) / 5); cy += 5; if (k < 6) sy -= (6 - k) * 160, sx += (6 - k) * 120; for (int j = 0; j < 3; j++) { int o = frameno * 700 + j * 10923; sprite(0, x - e->d * 5 + (cosq(o) * 11 >> 12), y - 25 + (sinq(o) * 3 >> 12), sinq(o) > 0 ? 1500 : -1500, 1500, 0xffe858, 31, 53 + j, o); } }
        else if (e->st == 3) { col = frameno & 4 ? 0xff9080 : 0xffb0a0; if (e->tm < 12) sy += sinq(e->tm * 1365) / 5; for (int j = 0; j < 2; j++) { int k = (frameno + j * 12) % 24; sprite(1, x + (j ? 7 : -7) + (j ? k : -k) / 3, y - 26 - k / 2, 1400, 900 + k * 80, 0xffffff, 26 - k, 53 + j, 0); } }
    }
    e_bind(tspr[t]);
    if (gone) { int k = e->tm; rot = -e->d * (k < 4 ? 0 : k < 22 ? sinq((k - 4) * 8192 / 18) * 4 : 16384); if (k < 8) { int s = sinq(k * 2048) / 3; sx += s; sy -= s; cy += (q->h * (s / 2)) >> 12; } } e_quad(v3(WX(x), WY(cy), 0), mulq(q->w << 8, sx), mulq(q->h << 8, sy), left ? u + q->w : u, v, left ? u : u + q->w, v + q->h, rot, col, 31, 24 + i);
}
static void flatcam(int cx, int cy, int sh) { cam.eye = v3(WX(cx) - 100, WY(cy) + 10240 + 100 + sh, 20 * ONE);      /* four tenths of a dot off: edges never lie between two dots, where they would jump */ cam.yaw = cam.pitch = 0; cam.tanv = FX(.3f); cam.shiftx = 0; cam.shifty = -divf32(10240, 6 * ONE); cam.near = ONE; cam.far = 60 * ONE; }
// black, but for a round hole of R dots about a place on the screen
static void hole(int x, int y, int R) {
    if (R >= 300) return; e_poly(31, 60, F_FLAT | F_TWO); e_bind(-1); Mtx m; V3 e = cam.eye; m_yaw(&m, v3(e.x + mulq(WX(x) - e.x, 1400), e.y + mulq(WY(y) - e.y, 1400), e.z + mulq(-e.z, 1400)), 0, 1400 * 6); e_world(&m); GFX_COLOR = 0; GFX_BEGIN = GL_QUADS; int r = R * 256 / 6, o = 480 * 256 / 6;
    for (int i = 0; i < 24; i++) { int a = i * 32768 / 24, b = (i + 1) * 32768 / 24, ca = cosq(a), sa = sinq(a), cb_ = cosq(b), sb = sinq(b); e_vtx(mulq(ca, r), mulq(sa, r), 0); e_vtx(mulq(ca, o), mulq(sa, o), 0); e_vtx(mulq(cb_, o), mulq(sb, o), 0); e_vtx(mulq(cb_, r), mulq(sb, r), 0); }
}
// water: one sheet behind the cat and one before him, running against each other
static void water(int l, int c0, int c1) {
    if (twater < 0 || (l && stage == BOSS)) return; int was = tilted; tilted = 0; u32 dim = night ? RGB15(18, 21, 28) : 0x7fff, dim2 = night ? RGB15(14, 17, 24) : RGB15(27, 28, 30);
    for (int x = c0; x < c1; x++) if (!G_(x, ROWS - 1)) {
            int a = x; while (x < c1 && !G_(x, ROWS - 1)) x++; int back_ = l == 0, k = back_ ? 4330 : K_WATER, y = (back_ ? 217 : 220) * 16 + (sinq(frameno * (back_ ? 170 : 220) + l * 9000) >> 8), u = back_ ? 32 * 16 + frameno * 3 : -frameno * 5, W = (x - a) * 256; V3 p = sheet_(v3(WX(a * 16), (256 << 8) - (y << 4), 0), k);
            e_poly(31, back_ ? 41 : 42, F_FLAT | F_TWO); e_bind(twater); Mtx m; m_yaw(&m, p, 0, k); e_world(&m); GFX_COLOR = back_ ? dim2 : dim; u = (u + (a & 3) * 256) & 1023;
            for (int q = 0; q < W; q += 1024) { int e = MIN(q + 1024, W); GFX_BEGIN = GL_QUADS; GFX_TEX_COORD = TEXTURE_PACK(u, 46 << 4); e_vtx(0 + (q << 4) % 32768, -46 * 256, 0); GFX_TEX_COORD = TEXTURE_PACK(u + e - q, 46 << 4); e_vtx((q << 4) % 32768 + ((e - q) << 4), -46 * 256, 0); GFX_TEX_COORD = TEXTURE_PACK(u + e - q, 0); e_vtx((q << 4) % 32768 + ((e - q) << 4), 0, 0); GFX_TEX_COORD = TEXTURE_PACK(u, 0); e_vtx((q << 4) % 32768, 0, 0); if (((q + 1024) << 4) + 16384 > 32767) { m.m[9] += mulq((q + 1024) << 4, k); e_world(&m); W -= q + 1024; q = -1024; } }
        }
    tilted = was;
}
// the bell is a model: it hangs still, and swings when he has rung it
static void bell3(int X, int Y, int t) { static Actor a = { .m = MODEL(M_bell) }; if (t < 48) { a_at(&a, 1, t / 2); } else a_at(&a, 0, 0); Mtx m; m_yaw(&m, sheet_(v3(WX(X), WY(Y - 1), 0), K_TILE + 40), 2600, ONE * 5 / 4); e_actor(&a, titem, &m, 7, 31, 0); }
static void drawworld(int run) {
    int cx = g.cam + 128, cy = g.camy + 96, sh = g.shake ? (g.tick & 1 ? g.shake : -g.shake) * 10 : 0; tilted = 0;
    flatcam(cx, cy, sh);
    bg_pan(FAR[stage == BOSS ? 6 : theme].wide ? g.cam / 4 : -sinq(frameno * 40) / 2000, 24 + g.camy / 4, g.cam / 2, 8 + g.camy / 2, g.cam / 16 + frameno / 14, g.camy / 16);
    e_begin(); lights();
    if (stage == BOSS) { tilted = 1; m_euler(&tiltm, v3(8 * ONE, ONE, 0), 0, 0, -(g.tilt / 2), ONE); }
    int c0 = MAX(0, g.cam / 16 - 1), c1 = MIN(width, g.cam / 16 + 19);
    // scenery, behind everything
    for (int i = 0; i < nprop; i++) if (ABS(prop[i].x - cx) < 200) {
        int k = DECOK[theme][prop[i].m]; if (k < 0) { pic(tpr, &PROPS[theme][prop[i].m], prop[i].x * 16, prop[i].y * 16, K_PROP, ONE, ONE, 8 + i % 4, 0, 0, 0xffffff, 31); }
        else { Mtx m; m_yaw(&m, sheet_(v3(WX(prop[i].x), WY(prop[i].y), 0), K_DECO), DECO[theme][k].yaw, mulq(DECO[theme][k].s, K_DECO)); decolight(); e_model(MODEL(DECO[theme][k].m), tdeco, &m, 3, 31, 0); }
        for (unsigned j = 0; j < sizeof LAMP / sizeof *LAMP; j++) if (LAMP[j].t == theme && LAMP[j].k == prop[i].m) glow((prop[i].x + LAMP[j].x) * 16, (prop[i].y + LAMP[j].y) * 16, K_PROP - 60, night ? 52 : 34, 34 + i % 4);
    }
    if (stage == BOSS) for (int j = 0; j < 6; j++) { static const u8 CX_[6] = { 67, 79, 86, 167, 176, 188 }; glow((g.cam + CX_[j]) * 16 + sinq(frameno * 40) / 125, (g.camy + (j % 3 == 1 ? 143 : 149) - 24 - g.camy / 4) * 16, K_PROP + 400, 26, 34 + j); }      /* the candles by the throne */
    else for (unsigned j = 0; j < sizeof NLAMP / sizeof *NLAMP; j++) if (NLAMP[j].t == theme) { int x = ((NLAMP[j].x - g.cam / 2 + 128) & 511) - 128; if (x > -40 && x < 296) glow((g.cam + x) * 16, (g.camy + NLAMP[j].y - 8 - g.camy / 2) * 16, K_PROP + 400, night ? 64 : 40, 38 + j % 2); }
    lights();
    water(0, c0, c1);
    if (twater < 0 && stage != BOSS) for (int x = c0; x < c1; x++) if (!G_(x, ROWS - 1)) {      // a pit without water
        int a = x; while (x < c1 && !G_(x, ROWS - 1)) x++; Mtx m; V3 p = sheet_(v3(WX(a * 16), WY(196), 0), 4330); m_yaw(&m, p, 0, 4330); e_world(&m); e_bind(-1); int W = (x - a) * 16 * 32, h = 4 * 32; m_scale(&m, 8 * ONE, 8 * ONE, ONE); e_world(&m); for (int i = 0; i < 14; i++) { e_poly(2 + i, 44 + (i & 1), F_FLAT | F_TWO);      /* only a breath of shade, the room behind stays to be seen */ GFX_COLOR = theme == 2 ? night ? RGB15(3, 3, 11) : RGB15(9, 4, 13) : night ? RGB15(1, 1, 3) : RGB15(5, 2, 2); GFX_BEGIN = GL_QUADS; int y = -i * h; e_vtx(0, y - h, 0); e_vtx(W, y - h, 0); e_vtx(W, y, 0); e_vtx(0, y, 0); }
    }
    // the ground
    const int tx_[NL] = { tfill, tlip, ttop, tbrick, tplank, tends }; static const short KS[NL] = { K_EARTH, K_EARTH - 6, K_EDGE, K_EARTH, K_EARTH, K_EARTH - 6 };
    for (int k = 0; k < NL; k++) { e_poly(31, k == 2 ? 6 : 1, F_FLAT); e_bind(tx_[k]); for (int ch = c0 / 8; ch <= (c1 - 1) / 8 && ch < NCH; ch++) if (chl[ch][k]) { if (tilted && ch > 1) continue; Mtx m; if (tilted) { V3 q = { (ch * 8 - 4) * ONE, 7 * ONE, 0 }, o; m_place(&tiltm, q, &o); m = tiltm; m.m[9] = o.x; m.m[10] = o.y; m.m[11] = o.z; } else m_yaw(&m, v3((ch * 8 + 4) * ONE, 8 * ONE, 0), 0, ONE); for (int i = 0; i < 9; i++) m.m[i] = mulq(m.m[i], KS[k] + 5);      /* a hair larger: no cracks where two lists meet */ V3 o = sheet_(v3(m.m[9], m.m[10], m.m[11]), KS[k]); m.m[9] = o.x; m.m[10] = o.y; m.m[11] = o.z; e_world(&m); e_list(chl[ch][k], chn_[ch][k]); e_polys += chn_[ch][k] / 14; } }
    lights();
    // blocks and things
    for (int x = c0; x < c1; x++) for (int y = MAX(0, g.camy / 16 - 1); y < ROWS; y++) {
        int b = map[x * ROWS + y], X = x * 16 + 8, Y = y * 16 + 16; if (b < B_BOX) continue;
        int X_ = X * 16, Y_ = Y * 16;
        switch (b) {
            case B_BOX: case B_MILK: case B_LIFE: case B_YARN: case B_TUNA: { int f = (frameno + X) % 150, k = f < 12 ? sinq(f * 1365) / 16 : 0; pic(tth, THING(I_PRIZE), X_, Y_, K_TILE, ONE + k, ONE + k, 7, 0, 0, f < 12 ? 0xffffff : tone(), 31); break; }
            case B_USED: { int k = 0; for (int j = 0; j < 4; j++) if (g.bump[j].t && g.bump[j].c == x && g.bump[j].r == y) k = g.bump[j].t; int u = k ? sinq((14 - k) * 1170) : 0; pic(tth, THING(k > 7 ? I_PRIZE : I_PRIZE1), X_, Y_ - u / 26, k ? K_TILE - 60 : K_TILE, ONE + u / 8, ONE + u / 4, 7, 0, 0, tone(), 31); break; }
            case B_CRATE: pic(tth, THING(I_CRATE), X_, Y_, K_TILE, ONE, ONE, 7, 0, 0, tone(), 31); break;
            case B_CRUMB: { int j = 0; for (int k = 0; k < 6; k++) if (g.cr[k].t && g.cr[k].c == x && g.cr[k].r == y) j = g.cr[k].t & 2 ? 1 : -1; pic(tth, THING(I_CRUMB), X_ + j * 16, Y_ - 128, K_TILE, ONE, ONE, 7, 0, 0, 0xffffff, 31); break; }
            case B_FISH: pic(tth, THING(I_FISH0 + (((frameno >> 3) + x) & 7)), X_, Y_ - 40 + (sinq(frameno * 300 + x * 4000) >> 7), K_ITEM, ONE, ONE, 10 + ((x + y) & 1), 0, 0, 0xffffff, 31); break;
            case B_GOLD: pic(tth, THING(I_GOLD0 + (frameno / 7) % 12), X_, Y_ - 84 + (sinq(frameno * 300) >> 6), K_ITEM, ONE, ONE, 12, 0, 0, 0xffffff, 31); if (!(frameno & 15) && run) spark(P_STAR, X - 10 + (rnd() & 15), Y - 20 + (rnd() & 15), 0, 0, 16); break;
            case B_SPRING: { int k = g.boing && g.spx == x && g.spy == y ? g.boing : 0; pic(tth, THING(I_SPRING0 + (k > 19 ? 1 : k > 14 ? 2 : k > 9 ? 3 : k > 6 ? 1 : k > 3 ? 3 : 0)), X_, Y_, K_TILE, ONE, k > 3 && k < 7 ? ONE - 500 : ONE, 7, 0, 0, tone(), 31); break; }
            case B_BELL: bell3(X, Y, 999); break;
            case B_POST: { static Actor a = { .m = MODEL(M_post) }; Mtx m; a_play(&a, 0, 0); if (run) a_tick(&a, 60); m_yaw(&m, v3(WX(X), WY(Y - 1), POSTZ), 1500, ONE); e_actor(&a, titem, &m, 7, 31, 0); break; }
            case B_SPIKES: pic(tth, THING(I_SPIKES), X_, Y_, K_TILE, ONE, ONE, 7, 0, 0, tone(), 31); break;
            case B_CIN: case B_COUT: case B_CEND: { int w = g.warpt && ABS(g.X + 8 - X) < 14, k = w && g.warpt > 14 ? sinq((g.warpt - 14) * 2600) / 7 : 0; pic(tth, THING(I_CARTON), X_, Y_ + 16, w ? K_FRONT : K_TILE, ONE + 700 + k, ONE + 700 - k, 7, 0, 0, tone(), 31); break; }
        }
    }
    if (bellx) { bell3(bellx * 16 + 8, 224, bellt); if (run && bellt < 999) bellt++; }
    for (Mover *q = g.mov; q < g.mov + 2; q++) if (q->t) flat(tplank, 0, 0, 32, 8, (q->x + 16) * 16, (q->y + 8) * 16, K_TILE - 20, ONE, ONE, 5, 0);
    if (stage == BOSS && g.kmode != K_OFF) {                              // the king: every mood has its own movement
        static const u8 AN[] = { 2, 8, 1, 12, 2, 4, 3, 3, 5, 6 }, SP[] = { 128, 160, 170, 160, 128, 140, 100, 100, 180, 128 }; Actor *a = &king_; int m = g.kmode, an = AN[m], sp = SP[m], s = 5000, roll = 0, sx = ONE, sy = ONE; if (m == K_WALK && g.inv > 60) an = 10; if (m == K_WALK && g.khp < 4) sp = 256; if (m == K_LEAP && g.kv > 0) an = 11, sp = 60; if (m == K_THROW && a->anim == 3 && a->pos > 14 << 8) sp = 0;
        a_play(a, an, m == K_LAND || m == K_OUCH ? 2 : 4); if (run) a_tick(a, sp); static int ky; int want = m == K_ROAR || m == K_COME || !g.khp ? 0 : g.kd > 0 ? 6000 : -6000; ky += (want - ky) / 5;
        if (g.squash) { int k = g.squash * 130; sy -= k; sx += k * 3 / 4; } if (m == K_LEAP && g.kv < -8) sy += 500, sx -= 260; if (m == K_CROUCH) sy -= MIN(g.kmt, 13) * 70, sx += MIN(g.kmt, 13) * 40; if (m == K_DIZZY) roll = sinq(g.kmt * 700) / 3;
        if (!(g.kinv & 2) || g.kinv > 66 || !g.khp) {
            Mtx w; where(&w, g.kx + 32, (g.ky >> 4) + 64, -900, ky, s); if (roll) { Mtx o = w; int c = cosq(roll), n = sinq(roll); for (int i = 0; i < 9; i += 3) w.m[i] = mulq(o.m[i], c) - mulq(o.m[i + 1], n), w.m[i + 1] = mulq(o.m[i], n) + mulq(o.m[i + 1], c); } if (sy != ONE) m_scale(&w, sx, sy, sx);
            if (g.kinv > 74) e_soft(0xffffff, 0xffffff); else if (g.khp && g.khp < 5) e_soft(frameno & 8 ? 0xffb8a8 : 0xffa090, 0x582838); e_actor(a, tking, &w, 22, 31, F_TOON | F_TWO); lights();
        }
        if (m == K_OUCH || m == K_DIZZY) for (int j = 0; j < 4; j++) { int o = frameno * 520 + j * 8192; sprite(0, g.kx + 32 + (cosq(o) * 26 >> 12), (g.ky >> 4) - 4 + (sinq(o) * 6 >> 12), sinq(o) > 0 ? 3000 : -4000, 2300, 0xffe858, 31, 56 + j, o); }
        if (m == K_ROAR && g.kmt > 6 && g.kmt < 40) { int k = (g.kmt - 6) % 17; sprite(6, g.kx + 32, (g.ky >> 4) + 20, 2500, 3000 + k * 1100, 0xffffff, 26 - k, 55, 0); }
    }
    for (int i = 0; i < NE; i++) if (g.ent[i].t) drawfoe(i, run);
    drawcat(dead_);
    water(1, c0, c1);
    // sparks
    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) {
        int x = (b->x >> 4) + 4, y = (b->y >> 4) + 4, L = b->life, k = b->max; int al = L < 8 ? L * 4 - 1 : 31;
        if (b->t == P_DUST) sprite(1, x, y, 1700, 1100 + (k - L) * 130, 0xffffff, MIN(al, 22), 43, 0); else if (b->t == P_STAR) sprite(0, x, y, 1900, 900 + MIN(L, k - L) * 220, 0xffe858, 31, 44, L * 900); else if (b->t == P_SHARD) sprite(2, x, y, 1900, 2000, b->of == B_CRUMB || b->of == B_CRATE ? 0xb8743c : SH[theme], 31, 45, L * 1700); else if (b->t == P_DROP) sprite(3, x, y, 1900, 1900, 0xa0d8ff, 31, 46, 0); else if (b->t == P_ZED) sprite(4, x, y, 1900, 1800 + (k - L) * 20, 0xffffff, al, 47, 0);
        else if (b->t == P_NUM) { char s[8]; sprintf(s, "%d", b->vx * 10); hud_text((b->x >> 4) - g.cam - 2, (b->y >> 4) - g.camy, s, b->vx >= 50); }
    }
}
// ------------------------------------------------------------------ counters above, panel below
static int shown[8]; static u16 *bigico;
static void panel0(void) { ui_panel(S_game[theme]); for (int i = 0; i < 8; i++) shown[i] = -1; static const char *const WN[6] = { "HOUSE", "GARDEN", "ROOFTOPS", "HARBOR", "CELLAR", "SNOWY HILL" }; char b[24]; if (stage == BOSS) strcpy(b, "THE RAT KING"); else sprintf(b, "%s %d", WN[theme], (stage & 1) + 1); ui_center(128, 16, b, 1, 0); ui_center(191, 166, "TOUCH TO DROP", 1, 0); ui_ink(18, 64, "GOLDEN FISH", 0xb85010); ui_ink(18, 136, "SCORE", 0xb85010); ui_ink(18, 162, "BEST", 0xb85010); if (!bigico) { bigico = malloc(40 * 240 * 2); unlz(BIGICO, bigico); } }
static void counters(void) {
    if (dbg_on) { const char *h; for (int i = 0; i < 3; i++) if ((h = dbg_hint(i))) hud_text(6, 26 + i * 14, h, 0); }
    if (dbg_fly) { char a[24], b[24]; dbg_text(a, b); hud_text(6, 6, a, 1); hud_text(150, 6, b, 0); return; }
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
    gold = sv.gold[n]; g.check = 0; load_stage(n); night = n < BOSS && n & 1; { static const u16 T[6] = { RGB15(20, 17, 19), RGB15(16, 20, 28), RGB15(18, 19, 29), RGB15(17, 20, 28), RGB15(17, 20, 31), RGB15(17, 20, 29) }; tint = night ? T[theme] : 0x7fff; } setpieces(theme); setground(theme); setbg(stage == BOSS ? 6 : theme, night); foes(n); scenery(); panel0(); restart(); music(tune()); g.item = 0;
    int fd = 0, dt = 0, res = 9, late = 0, open = 1; chn = 0; dead_ = 0;
    while (res == 9) {
        e_input(); keys = held; down &= 0xffff; if (tdown && tx > 136 && ty > 58) drop_item();
        if (down & KEY_START && !g.dead && !g.won && !g.warpt) { int k = pausemenu(); if (k == 2) { res = 0; break; } if (k == 1) { g.dead = 1; lives++; } down = 0; }
        if (!g.dead) { step(); if (dbg_skip) break; if (chn) blocks_changed(); if (g.dead) { music(M_NONE); sfx(S_HURT); dt = 0; } }
        else if (++dt > 104) { if (!dbg_on && --lives < 0) { res = -1; break; } int it = g.item, ck = g.check; load_stage(n); g.item = it; g.check = ck; dt = 0; open = 1; restart(); music(tune()); }
        if (dbg_cmd) { int c = dbg_cmd; dbg_cmd = 0; if (c == 99) g.won = 1; else if (c == 98) g.power = 1; else if (c == 97) g.mega = 540; else if (c == 96) g.khp = 1; else if (c == 95) g.khp = 0, g.kmode = K_DIZZY, g.kmt = 0; else if (c == 94) g.dead = 1; else if (c == 93) lives = 0; else if (c >= 1000) { g.X = (c - 1000) * 16; g.px = g.X << 4; g.py = 40 << 4; g.cam = -9999; g.next = 0; const unsigned char *q = STAGES[n].foes; while (q[g.next * 4 + 2] != 255 && (q[g.next * 4] | (q[g.next * 4 + 3] & 1) << 8) < c - 1000) g.next++; } }
        if (!g.dead) dead_ = dt = 0; else dead_ = dt; if (g.dead && dt == 24) sfx(S_MEOW);
        if (open < 40) open++;                                            // a round hole opens round the cat, and closes over him when he has lost a life
        irx = CLAMP(g.X + 8, g.cam + 20, g.cam + 236); iry = CLAMP(g.Y + 4, g.camy + 24, g.camy + 168); iris = g.dead ? MAX(0, 300 - MAX(0, dt - 52) * 7) : open < 40 ? open * open / 5 : 999;
        hud_begin(); counters(); drawworld(1); hole(irx, iry, iris); if (g.warpt) fd = g.warpt < 34 ? -MAX(0, g.warpt - 17) : -16; else if (g.won > (stage == BOSS ? 200 : 190)) fd -= 1; else if (fd < 0) fd += 1;
        fade(MAX(fd, -16)); if (fd < -16 && !g.warpt) res = 1;
        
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
static void lean(Mtx *m, int a) { int c = cosq(a), n = sinq(a); for (int i = 0; i < 9; i += 3) { int y = m->m[i + 1], z = m->m[i + 2]; m->m[i + 1] = mulq(y, c) - mulq(z, n); m->m[i + 2] = mulq(y, n) + mulq(z, c); } }      // seen from above
// The ground of the map is a painted picture seen from 42 degrees above. What stands on it are models at their true depth: the nearer the edge of the screen, the more one sees of their sides.
#define TILT 3823
static V3 ground(int x, int y, int *k) { V3 e = cam.eye; int yy = (256 << 8) - (y << 4), t = mulq(e.y - 10240 - yy, 4549); *k = divf32(e.z - t, e.z); return v3(e.x + mulq((x << 4) - e.x, *k), e.y + mulq(yy - e.y, *k), t); }      // x, y in dots * 16 -> where that is, and how much larger a thing has to be there to look its own size
static const Model *mm[NMM];
static void stands(int tm, int kind, V3 p, int k, int yw, int s, int roll, int sway, int id) {
    const Model *m = mm[kind]; s = mulq(s, k); if (!m || !e_seen(p, mulq(m->radius, s))) return;
    Mtx w; m_euler(&w, p, 0, yw, roll, s); lean(&w, TILT); w.m[3] += mulq(s, sway); gx_wait(); GFX_COLOR = 0x7fff; e_model(m, tm + MMODEL[kind].t, &w, id, 31, F_FLAT);
    if (kind == MM_CASTLE) { static const short F[4][3] = { { -2700, 5750, 100 }, { 2700, 5750, 100 }, { -1050, 8550, -1900 }, { 1050, 8550, -1900 } }; for (int i = 0; i < 4; i++) { V3 o; m_place(&w, v3(F[i][0] * 4096 / 1000 + 130, F[i][1] * 4096 / 1000, F[i][2] * 4096 / 1000), &o); Mtx f; int a = frameno * 700 + i * 7000; m_euler(&f, o, 0, 1500 + sinq(a) / 2, sinq(a + 5000) / 9, s); lean(&f, TILT); gx_wait(); GFX_COLOR = 0x7fff; e_model(mm[MM_FLAG], tm, &f, id + 1, 31, F_FLAT); } }
}
static const Model *lightly(const u32 *q, int len, const u32 *full) {      // a copy with fewer faces, and the movements of the full one
    u32 *m = malloc(len); if (!m) return (const Model *)full; memcpy(m, q, len); DC_FlushRange(m, len); const Model *f = MODEL(full); Model *k = (Model *)m; for (int i = 0; i < k->nanim; i++) k->tab[k->nlists * 2 + i * 2] = f->tab[f->nlists * 2 + i * 2] + (u32)(full - m); return k;
}
static int worldmap_(void);
static int worldmap(void) {
    static const Model *c, *k; if (!c) c = lightly(L_cat, LEN_cat, M_cat), k = lightly(L_king, LEN_king, M_king);
    cat_.m = c; king_.m = k; int r = worldmap_(); cat_.m = MODEL(M_cat); king_.m = MODEL(M_king); cat_.blend = king_.blend = 0; return r;
}
static int worldmap_(void) {
    night = 0; e_texreset(mark0); int tm = e_sheet(T_map, C_map, NG_map); tking = e_tex(T_king, 0); int t3 = e_tex(T_mm[0], 0); e_tex(T_mm[1], 0); e_tex(T_mm[2], 0); for (int i = 0; i < NMM; i++) if (!mm[i]) { u32 *q = malloc(MMODEL[i].len + 4); if (q) { unlz(MMODEL[i].m, q); DC_FlushRange(q, MMODEL[i].len); mm[i] = (const Model *)q; } }
    bg_layers(&MAPL, &MAPR, 0); bg_over(B_sea, M_sea, P_sea, 0); bg_orb(0, 0, 0, 0); ui_panel(S_map); music(M_MAP);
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
        int cx = CLAMP(ex >> 8, 128, 384), cy = CLAMP((ez >> 8) - 6, 96, 160); flatcam(cx, cy, 0); cam.eye.z = 66 * ONE; cam.tanv = divf32(6 * ONE, 66 * ONE); cam.far = 112 * ONE; bg_pan(cx - 128, cy - 96, cx - 128, cy - 96, cx - 128 + frameno / 6, cy - 96 + (sinq(frameno * 120) >> 10)); e_begin(); lights();
        int K;      // the two of them first: whatever may not fit any more, they are there
        if (!sv.crown) { Mtx m; int kx = (roadat(NODEAT[12], 0).x >> 4) + 27 * 16, ky = (roadat(NODEAT[12], 0).z >> 4) + 3 * 16; V3 o = ground(kx, ky, &K); if (e_seen(o, 2 * ONE)) { e_bind(tfx); e_quad(v3(o.x, o.y + 200, o.z - 700), mulq(34 << 8, K), mulq(13 << 8, K), 16, 16, 32, 32, 0, 0, 14, 28); m_yaw(&m, v3(0, 0, 0), -2600, mulq(2900, K)); lean(&m, 2500); m.m[9] = o.x; m.m[10] = o.y; m.m[11] = o.z; a_play(&king_, frameno % 400 < 90 ? 10 : 0, 6); a_tick(&king_, 128); e_actor(&king_, tking, &m, 40, 31, F_TOON); } }
        V3 at_ = ground(p.x >> 4, p.z >> 4, &K); e_bind(tfx); e_quad(v3(at_.x, at_.y + 200, at_.z - 500), mulq(20 << 8, K), mulq(9 << 8, K), 16, 16, 32, 32, 0, 0, 12, 27);
        { a_play(&cat_, out && res >= 0 ? 15 : mv ? 2 : 0, 5); a_tick(&cat_, 128); V3 q = roadat(CLAMP(at + (go > node ? 4 : -4), 0, NROAD - 1), 0); int want = 0; if (mv) { int dx = q.x - p.x, dz = q.z - p.z; want = ABS(dx) > ABS(dz) * 2 ? (dx > 0 ? 8192 : -8192) : ABS(dz) > ABS(dx) * 2 ? (dz > 0 ? 0 : 16384) : dx > 0 ? (dz > 0 ? 4096 : 12288) : dz > 0 ? -4096 : -12288; } int d = (short)((want - yaw) * 2) / 2; yaw += d / 5; Mtx m; m_yaw(&m, v3(0, 0, 0), yaw, mulq(2900, K)); lean(&m, 2500); m.m[9] = at_.x; m.m[10] = at_.y; m.m[11] = at_.z; e_actor(&cat_, tcat, &m, 50, 31, F_TOON); e_part(cat_.m, out && res >= 0 ? 4 : (frameno % 190) < 6 ? 3 : 1); }
        for (int i = 0; i < 3; i++) { static const short B[3][2] = { { 196, 245 }, { 440, 243 }, { 88, 21 } }; int t = frameno * 180 + i * 9000, bx = B[i][0] * 16 + (i == 2 ? sinq(t / 3) * 160 >> 12 : 0), by = B[i][1] * 16; V3 p = ground(bx, by, &K); e_bind(tfx); e_quad(v3(p.x, p.y, p.z - 2600), mulq(46 << 8, K), mulq(i == 2 ? 15 << 8 : 11 << 8, K), 16, 0, 32, 16, 0, 0xd8f4ff, 14, 20 + i); stands(t3, i == 2 ? MM_WHALE : MM_BOAT0 + i, ground(bx, by + (sinq(t) * 14 >> 12), &K), K, i == 1 ? 2400 : -2000, i == 2 ? 2260 : 2540, sinq(t + 3000) / 14, 0, 23 + i); }      // boats and a whale rock on the waves
        for (int i = 0; i < 13; i++) { V3 n = roadat(NODEAT[i], 0); int k = i > OPEN ? 0 : i == OPEN ? 1 : sv.gold[i] == 7 || (i == BOSS && sv.crown) ? 3 : 2, q = k == 1 ? sinq(frameno * 500) / 12 : 0; ground(n.x >> 4, n.z >> 4, &K); pic(tm, &P_map[k], n.x >> 4, n.z >> 4, K + 110, ONE + q, ONE + q, 26, 0, 0, 0xffffff, 31); }
        for (int i = 0; i < NMAPT; i++) { V3 p = ground(MAPT[i].x, MAPT[i].y, &K); int k = MAPT[i].k, wind = k >= MM_TREEG && k <= MM_PINE ? sinq(frameno * 170 + i * 5000) / 34 : 0; if (MAPT[i].up) { p.y += mulq(mulq(2949, 3044), K); p.z += mulq(mulq(2949, 2741), K); } stands(t3, k, p, K, MAPT[i].yaw, MAPT[i].s, 0, wind, 8 + i % 11); }
        if (out) { if (++out > 34) fd -= 1; } else if (fd < 0) fd++;
        fade(MAX(-16, fd)); if (fd < -17) break; dbg[3] = GFX_POLYGON_RAM_USAGE; dbg[4] = e_lim; picture();
    }
    music(M_NONE); return res;
}
// ------------------------------------------------------------------ title, cards, the end
static void title(void) {
    stage = 2; gold = 0; night = 0; tint = 0x7fff; load_stage(2); setpieces(1); setground(1); setbg(1, 0); g.kmode = K_OFF; dead_ = 0; scenery(); restart(); int tlogo = e_tex(T_logo, 0); ui_panel(S_title); music(M_TITLE); int fd = -16, x = 0, out = 0, sel = sv.open || golds(), dr = -1, wipe = 0; cheat = dbg_on = dbg_fly = dbg_skip = 0;
    for (;;) {
        e_input(); g.cam = x++ / 2 % (STAGES[2].w * 16 - 256); g.camy = 64; g.X = g.cam + 120; g.tick++; g.ground = 1; g.vx = 20; g.still = 0; g.hearts = 3; for (int i = 0; i < NE; i++) g.ent[i].t = 0;
        { static const u16 CODE[7] = { KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_A, KEY_B, KEY_SELECT }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && !out) code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A;      // up down left right A B select; the A of it does not start the game
          if (code == 7) { code = 0; cheat = dbg_on = sel = out = 1; wipe = 0; sfx(S_POWER); } }
        { int y = 13; while (y > 2 && kind(g.X + 8, y * 16 + 8) & (SOLID | THIN)) y--; static int cy = 208; int w = y * 16; g.Y = cy += (w - cy) / 4; } g.face = 0;
        if (dr != sel) { dr = sel; ui_hold(0, 192); ui_clear(0, 0, 256, 192); if (sv.open || golds()) { ui_center(128, 72, sel ? "> CONTINUE <" : "CONTINUE", 2, sel ? 0 : 0xa0a0c0); ui_center(128, 104, !sel ? "> NEW GAME <" : "NEW GAME", 2, !sel ? 0 : 0xa0a0c0); } else ui_center(128, 88, "TOUCH TO START", 2, 0); ui_center(128, 168, "NEW SHAGGY CAT", 1, 0xd0e8ff); ui_show(); }
        hud_begin(); drawworld(1); { e_bind(tlogo); int b = (sinq(frameno * 200) >> 5); V3 p = cam.eye; p.y += -10240 + 9000 + b; p.z -= 12 * ONE; e_quad(p, 34000, 17000, 0, 0, 256, 128, 0, 0xffffff, 31, 50); } if (out) fd--; else { if (fd < 0) fd++; if ((sv.open || golds()) && down & (KEY_UP | KEY_DOWN)) sel ^= 1, sfx(S_COUNT); if (tdown && (sv.open || golds())) { int s = ty < 98; if (s == sel) out = 1; else sel = s, sfx(S_COUNT); } else if (tdown) out = 1; if (down & (KEY_A | KEY_START)) out = 1; if (out) { if (!sel && (sv.open || golds()) && !wipe) { out = 0; wipe = 1; ui_clear(0, 0, 256, 192); ui_center(128, 72, "ERASE THE OLD GAME?", 1, 0xffd848); ui_center(128, 96, "NEW GAME AGAIN: YES", 1, 0); } else sfx(S_MEOW); } if (wipe && sel) wipe = 0; }
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    if (!sel) { memset(&sv, 0, sizeof sv); sv.magic = 0x5353434e; } freechunks(); node = sv.open;
}
static void words(const char *a, const char *b, int n, int snd) { hud_begin(); night = 0; setbg(1, snd == M_OVER); bg_pan(0, 40, 0, 40, 0, 0); music(snd); ui_panel(S_title); ui_center(128, 74, a, 2, 0xffd848); ui_center(128, 108, b, 1, 0); for (int i = 0; i < n; i++) { e_input(); cam.eye = v3(0, 7400, 7 * ONE); cam.yaw = cam.pitch = 0; cam.tanv = FX(.35f); cam.shiftx = cam.shifty = 0; cam.near = 400; cam.far = 30 * ONE; e_begin(); lights(); Mtx m; m_yaw(&m, v3(0, 0, 0), 1200, 6200); a_play(&cat_, snd == M_OVER ? 14 : 15, 6); a_tick(&cat_, 128); e_actor(&cat_, tcat, &m, 20, 31, F_TOON); e_part(cat_.m, snd == M_OVER ? 3 : 4); fade(MIN(0, MAX(i - 16, n - 17 - i < 0 ? -(i - n + 17) : -99) > 0 ? 0 : i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0)); hud_begin(); picture(); if (i > 60 && i < n - 17 && (tdown || down & (KEY_A | KEY_START))) i = n - 17; } }
static void ending(void) {
    sv.crown = 1; store(); int all = golds() == 36; words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 420, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 360, M_END);
    ui_photo(S_photo); ui_center(128, 172, "THE REAL SHAGGY", 1, 0); for (int i = 0; i < 1200; i++) { e_input(); cam.eye = v3(0, 7400, 7 * ONE); e_begin(); lights(); Mtx m; m_yaw(&m, v3(0, 0, 0), 1200, 6200); a_play(&cat_, 13, 10); a_tick(&cat_, 128); e_actor(&cat_, tcat, &m, 20, 31, F_TOON); e_part(cat_.m, 1); fade(i < 16 ? i - 16 : 0); hud_begin(); hud_text(76, 24, "THANKS FOR PLAYING", 1); picture(); if (i > 90 && (tdown || down & (KEY_A | KEY_START))) break; } fadeout();
}
int main(void) {
    e_init(); e_toon(DAY); static const u16 ed[8] = { RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2), RGB15(1, 0, 2) }; e_edges(ed); ui_init(ICOP, ICOT, NICO, FONTSTR, FONTB); fade(-16);
    tcat = e_tex(T_cat, 0); tfx = e_tex(T_fx, 0); mark0 = e_texmark(); common();
    cat_.m = MODEL(M_cat); king_.m = MODEL(M_king);
    save_init("/newshaggy.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != 0x5353434e || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = 0x5353434e; } snd_init();
    for (int from = -1;; ) {
        dbg_state = 1; title(); if (from >= 0 && (sv.open || golds())) node = from; else lives = 5, fishes = score = 0;
        from = -1;
        for (;;) {
            dbg_state = 2; int n = worldmap(); common(); if (n < 0) { store(); from = node; break; } dbg_state = 3; int r = play(n); while (dbg_skip) { n = (n + NSTAGE + dbg_skip) % NSTAGE; dbg_skip = 0; node = n; r = play(n); }      /* debug mode: straight to another stage */
            if (r > 0) { if (n == BOSS) { ending(); break; } if (n == sv.open) sv.open++; if (n + 1 <= sv.open) node = n; store(); } else { store(); if (r < 0) { words("GAME OVER", "SHAGGY NEEDS A NAP", 300, M_OVER); break; } }
        }
    }
}
