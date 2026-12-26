// New Shaggy Cat on phones: pictures and screens. The rules are the DS game's (game.c there); everything one sees is made for a large, sharp screen: three rows of painted country behind the way, ground with a real top and real sides, models with shine and real shadows, water.
#include "ui.h"
#include "plat.h"
#include "../../../shaggycat-ds/new/source/game.h"
#include "data.h"
#ifdef MODERN
#include "modern.h"
#define LAY LAYM
#define SIDE(k) 256                                                      // here the sun itself lights the sides of the ground
#define UNDER(k) (150 + (k) / 3)
#define EDGE(k) (170 + (k) / 3)
#else
#define SIDE(k) (k)
#define UNDER(k) (k)
#define EDGE(k) (k)
#endif
#include <stdio.h>
#include <math.h>
void snd_init(void); void snd_volume(int v); extern int dbg_hook; int view_w = 341;      // view_w: how many dots of a stage one sees
typedef struct { u32 magic; u8 open, crown, gold[13], pad; u32 best, sum; } Save; static Save sv;
#define MAGIC 0x3370434e
#define HX (view_w / 2)
static const Model *mdl[NMDL], *mcat; static int mtx[NMDL]; static u8 stay[NMDL];
static int tcat, tfx, tface, tlay[3], tcloud, torb, thall, tgr[5], mark0, frameno, night, dead_, iris = 999, irx, iry, dbg_cmd, twater_;
static Actor cat_, king_, coil_, bell_, whale_, foe_[NE]; static int yaw, squashy, blinkt;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int golds(void) { int n = 0; for (int i = 0; i < BOSS; i++) for (int k = 0; k < 3; k++) n += sv.gold[i] >> k & 1; return n; }
// the game keeps its pace even if a picture takes longer than it should: then it takes two or three steps for one picture
static int was_; static void pace_(void) { int v = e_vbl(), d = v - was_; was_ = v; e_rate = CLAMP(d, 1, 3); }
static void picture(void) { e_end(); e_vsync(1); frameno += e_rate; view_w = CLAMP((int)ui_w, 256, 440); }
static void fadeout(void) { for (int i = 0; i > -17; i -= 2) { fade(i); e_vsync(1); } }
#define WX(x) ((int)(x) << 8)
#define WY(y) ((256 - (int)(y)) << 8)
#define F(v) ((int)((v) * 4096))
// ------------------------------------------------------------------ models by number
static void need_(int k) { if (mdl[k]) return; char b[32]; snprintf(b, sizeof b, "%s.mdl", MDL[k]); const Model *m = e_mdl(b); snprintf(b, sizeof b, "%s.tx", MDL[k]); mtx[k] = e_tex(b, 0); mdl[k] = m; }      /* the picture first: the show while loading takes whatever is there */
static void drop(void) { for (int i = 0; i < NMDL; i++) if (mdl[i] && !stay[i]) e_mdlfree(mdl[i]), mdl[i] = 0, mtx[i] = -1; }
// ------------------------------------------------------------------ light
static u32 dim(u32 c, int k) { return MIN(255, (int)(c >> 16) * k >> 8) << 16 | MIN(255, (int)(c >> 8 & 255) * k >> 8) << 8 | MIN(255, (int)(c & 255) * k >> 8); }
static u32 mix8(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) { int x = a >> s & 255, y = b >> s & 255; o |= (u32)(x + ((y - x) * k >> 5)) << s; } return o; }
static u32 rgba_(u32 c, int a) { return (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16 | (u32)a << 24; }
static u32 times(u32 a, u32 b) { u32 o = 0; for (int s = 0; s < 24; s += 8) o |= (u32)((a >> s & 255) * (b >> s & 255) / 255) << s; return o; }
#ifdef MODERN
static const u32 NIGHT[6] = { 0xa8949c, 0x8ca4d8, 0x9ca6cc, 0x90a4d8, 0x94a2d8, 0x98aad8 };
#else
static const u32 NIGHT[6] = { 0xa88c9c, 0x84a4e8, 0x949cf0, 0x8ca4e8, 0x8ca4ff, 0x8ca4f0 };
#endif
      // the colour of the night over the ground, and over all that stands on it
static const u32 KEY_[6] = { 0xfff4e4, 0xfffaf0, 0xffe8d0, 0xfffaf0, 0xf4ecff, 0xfffaf8 }, AMB[6] = { 0x747078, 0x6c7884, 0x7a7876, 0x70808c, 0x60587c, 0x788898 };
static void lights(int k) {      // 0: the usual light, 1: he glows (his power), 2: a flash, 3: red with anger
    int d = night || theme == 4; e_dusk = d || stage == BOSS; e_light(0, 1720, -3070, -2150, k == 2 ? 0xffffff : k == 3 ? 0xffa088 : d ? 0xf4f0ff : KEY_[theme]); e_light(1, -1500, 2600, -1500, k == 1 ? 0x906078 : k == 2 ? 0xffffff : k == 3 ? 0x702820 : d ? 0x4858a0 : 0x303848);
    e_amb(0xa0a0a0, k == 2 ? 0xffffff : k == 1 ? 0xa88898 : AMB[theme]); e_shine(d ? 2900 : 2100, 4096);
}
#ifdef MODERN
#ifdef DELUXE
#define SKYLESS_ 1
#else
#define SKYLESS_ 0
#endif
static void daylight(int t, int ni) { static const float DAY[7] = { 1.16f, 1.20f, 1.12f, 1.16f, 1.22f, 1.02f, 1.0f }; e_exp = ni ? (t == 4 || t == 6 ? 1 : 1.14f) : DAY[t]; e_sat = ni ? 1.04f : 1.12f; e_con = ni ? .16f : t == 4 || t == 6 ? .20f : .12f; e_dof[0] = 0; e_dof[1] = 34; e_dof[2] = SKYLESS_ ? .0024f : .0042f; e_dof[3] = 0; }      // how far the eye opens: a sunny day is bright
#else
#define daylight(t, n) (void)0
#endif
static void moonlit(int on) { e_gloss(on && (night || theme == 4) ? 2.34f : .34f); }      // in the dark an edge of moonlight keeps the black cat apart from what lies behind him
// ------------------------------------------------------------------ the ground: pieces of 8 columns, each made when it is first seen. x, y in blocks from the piece's corner; it reaches back three blocks
#define HN(a, b) (((((a) + 900) * 7919 ^ (b) * 104729 ^ ((a) + 900) * (b) * 31) & 255) / 255.f)
#define FR .5f
#define BK -3.0f
enum { L_FILL, L_TOP, L_BRICK, L_PLANK, L_LIP, NL };
typedef struct { int mesh, nv, n[NL]; Wv *src; u8 ok, has; } Chunk; static Chunk ch_[MAPW / 8 + 8]; static int lo_, hi_, base_;
static Wv tv_[6000]; static u16 ti_[NL][7000]; static int nv_, ni_[NL]; static u32 tone_ = 0xffffff;
static int C_(int x, int y) {                                            // what is at a place. outside, whatever is at the edge goes on
    if (stage == BOSS && (x < 0 || x >= 16)) return B_BRICK; x = CLAMP(x, lo_, hi_ - 1); int b = map[x * ROWS + CLAMP(y, 0, ROWS - 1)]; return y >= 0 && y < ROWS ? b : b == B_GROUND || b == B_BRICK || b == B_IRON ? b : B_EMPTY;
}
static int G_(int x, int y) { return C_(x, y) == B_GROUND; }
static int Q_(int x, int y) { int b = C_(x, y); return b == B_BRICK ? 1 : b == B_IRON ? 2 : 0; }
static int S_(int x, int y) { return G_(x, y) || Q_(x, y); }
static int V(float x, float y, float z, float s, float t, int k) {       // k: how light, 256 is all of it; the darker, the cooler
    if (nv_ >= 6000) return 0; float f = MIN(k, 256) / 256.f; int r = (tone_ >> 16) * f * (.84f + .16f * f), g_ = (tone_ >> 8 & 255) * f * (.89f + .11f * f), b = (tone_ & 255) * f; tv_[nv_] = (Wv){ x, y, z, s, t, 0, 0, (u32)r | g_ << 8 | b << 16 | 0xff000000 }; return nv_++;
}
static void Q4(int k, int a, int b, int c, int d) { if (ni_[k] > 6990) return; u16 *q = ti_[k] + ni_[k]; q[0] = a; q[1] = b; q[2] = c; q[3] = a; q[4] = c; q[5] = d; ni_[k] += 6; }
static int deep(int x, int y) { int n = 0; while (n < 8 && G_(x, y - 1 - n)) n++; return n; }
static int gshade(int x, int y, int own) { int a = own, b = own; if (G_(x - 1, y)) a = deep(x - 1, y); if (G_(x, y)) b = deep(x, y); return 256 - (a + b) * 8; }      // earth gets darker further down. x: the line between two columns
static int qshade(int x, int y) {                                        // thick masonry gets darker towards its middle
#ifdef MODERN
    static const short KM[7] = { 256, 176, 112, 66, 36, 20, 12 };
#define QN 7
#else
#define QN 4
#endif
    int d = 0; for (int k = 1; k < QN && d == k - 1; k++) { int in = 1; for (int i = -k; i < k && in; i++) in = Q_(x + i, y - k) && Q_(x + i, y + k - 1) && Q_(x - k, y + i) && Q_(x + k - 1, y + i); d += in; } 
#ifdef MODERN
    return KM[d];
#endif
    static const short K[4] = { 256, 190, 132, 104 }; return K[MIN(d, 3)];
}
static void build(int k) {
    int c0 = base_ + k * 8, top_ = stage == BOSS ? -4 : -1, low = stage == BOSS ? 21 : 18; nv_ = 0; memset(ni_, 0, sizeof ni_);
    for (int x = c0; x < c0 + 8; x++) {
        if (x < lo_ - 8 || x > hi_ + 8) continue; int X = x - c0; float s0 = (x & 3) / 4.f, s1 = s0 + .25f;
        for (int y = top_; y < low; y++) {
            int b = C_(x, y), gr = b == B_GROUND, q = b == B_BRICK ? 1 : b == B_IRON ? 2 : 0; float Y = -y, Yb = Y - 1;
            if (gr || q) {
                int up = !S_(x, y - 1), dn = !S_(x, y + 1) && y < ROWS - 1, L = !S_(x - 1, y), R = !S_(x + 1, y), li = L_FILL, own = gr ? deep(x, y) : 0; tone_ = q == 2 ? 0xa0b0e4 : 0xffffff; if (q) li = L_BRICK;
                if (gr) {
                    float YF = Y - (theme == 5 && !G_(x, y - 1) && !Q_(x, y - 1) ? .18f : 0);      /* snow has an edge of its own */
                    float t0 = 1 - (y & 3) / 4.f, t1 = t0 - .25f; int a = gshade(x, y, own), b_ = gshade(x + 1, y, own), c = gshade(x, y + 1, own + 1), d = gshade(x + 1, y + 1, own + 1);
                    if (up) { float m = t0 - .155f; int e = V(X, Yb, FR, s0, t1, c), f = V(X + 1, Yb, FR, s1, t1, d), g_ = V(X + 1, Y - .62f, FR, s1, m, EDGE(172)), h = V(X, Y - .62f, FR, s0, m, EDGE(172)), i = V(X + 1, YF, FR, s1, t0, EDGE(130)), j = V(X, YF, FR, s0, t0, EDGE(130)); Q4(li, e, f, g_, h); Q4(li, h, g_, i, j); }      // the edge above throws a shadow
                    else Q4(li, V(X, Yb, FR, s0, t1, c), V(X + 1, Yb, FR, s1, t1, d), V(X + 1, YF, FR, s1, t0, b_), V(X, YF, FR, s0, t0, a));
                    for (int e = 0; e < 2; e++) if (e ? R : L) { float xx = X + e, zf = FR, u0 = .125f, u1 = u0 + (FR - BK) / 4; int f = up ? EDGE(130) : 256 - own * 16, g_ = 256 - own * 16 - 16, kf = SIDE(e ? 150 : 205), kb = SIDE(e ? 104 : 142); int p = V(xx, Yb, zf, u1, t1, g_ * kf >> 8), q_ = V(xx, Yb, BK, u0, t1, g_ * kb >> 8), r = V(xx, YF, BK, u0, t0, f * kb >> 8), s = V(xx, YF, zf, u1, t0, f * kf >> 8); if (e) Q4(li, p, q_, r, s); else Q4(li, q_, p, s, r); }
                    if (dn) Q4(li, V(X, Yb, BK, s0, .1f, UNDER(70)), V(X + 1, Yb, BK, s1, .1f, UNDER(70)), V(X + 1, Yb, FR, s1, .97f, UNDER(112)), V(X, Yb, FR, s0, .97f, UNDER(112)));
                    if ((theme != 5 || Q_(x, y - 1)) && (up || (!G_(x, y - 1) && !Q_(x, y - 1)))) { int w0 = S_(x - 1, y - 1) ? 176 : 256, w1 = S_(x + 1, y - 1) ? 176 : 256; float z0 = FR / 4, z1 = BK / 4; Q4(L_TOP, V(X, Y, FR, s0, 1 - z0, w0), V(X + 1, Y, FR, s1, 1 - z0, w1), V(X + 1, Y, BK, s1, 1 - z1, w1 * 200 >> 8), V(X, Y, BK, s0, 1 - z1, w0 * 200 >> 8)); }
                } else {
                    float t0 = Q_(x, y - 1) == q ? .5f : 1, t1 = t0 - .5f; Q4(li, V(X, Yb, FR, 0, t1, qshade(x, y + 1)), V(X + 1, Yb, FR, 1, t1, qshade(x + 1, y + 1)), V(X + 1, Y, FR, 1, t0, qshade(x + 1, y)), V(X, Y, FR, 0, t0, qshade(x, y)));
                    for (int z = 0; z < 3; z++) { float za = FR - z * 1.1667f, zb = za - 1.1667f; int ka = 256 - z * 30, kb = ka - 30; for (int e = 0; e < 2; e++) if (e ? R : L) { float xx = X + e; int kf = SIDE(e ? 150 : 205), p = V(xx, Yb, za, e ? 0 : 1, t1, ka * kf >> 8), q_ = V(xx, Yb, zb, e ? 1 : 0, t1, kb * kf >> 8), r = V(xx, Y, zb, e ? 1 : 0, t0, kb * kf >> 8), s = V(xx, Y, za, e ? 0 : 1, t0, ka * kf >> 8); if (e) Q4(li, p, q_, r, s); else Q4(li, q_, p, s, r); }
                        if (dn) Q4(li, V(X, Yb, zb, 0, 0, kb * UNDER(80) >> 8), V(X + 1, Yb, zb, 1, 0, kb * UNDER(80) >> 8), V(X + 1, Yb, za, 1, .5f, ka * UNDER(100) >> 8), V(X, Yb, za, 0, .5f, ka * UNDER(100) >> 8));
                        if ((up || (!G_(x, y - 1) && !Q_(x, y - 1))) && y > top_) { int w0 = S_(x - 1, y - 1) ? 176 : 256, w1 = S_(x + 1, y - 1) ? 176 : 256; Q4(li, V(X, Y, za, 0, 0, w0 * ka >> 8), V(X + 1, Y, za, 1, 0, w1 * ka >> 8), V(X + 1, Y, zb, 1, .5f, w1 * kb >> 8), V(X, Y, zb, 0, .5f, w0 * kb >> 8)); } }
                }
                tone_ = 0xffffff;
                if (gr && !G_(x, y - 1) && !Q_(x, y - 1)) {              // what grows on top: it stands up half a block along the edge and hangs down, round the free sides as well
                    int thin = !G_(x, y + 1) && y < ROWS - 1; float hu = .5f, hd = thin ? 1.0f : 1.5f, t1 = 1 - (hu + hd) / 2, e = .05f, xa = X - (L ? e : 0), xb = X + 1 + (R ? e : 0), z = FR + e;
                    if (theme == 5) {      /* snow lies on it like a thick cushion: round along its edges and closed all over */
                        static const float I[4] = { 0, .016f, .062f, .16f }, D[4] = { -.15f, -.075f, -.02f, 0 }; float xl[4], xr[4]; for (int i = 0; i < 4; i++) xl[i] = xa + (L ? I[i] : 0), xr[i] = xb - (R ? I[i] : 0);
#define TT(d) (1 - (hu - (d)) / 2)
                        Q4(L_LIP, V(xa, Y - hd, z, s0, t1, 256), V(xb, Y - hd, z, s1, t1, 256), V(xb, Y + D[0], z, s1, TT(D[0]), 256), V(xa, Y + D[0], z, s0, TT(D[0]), 256));
                        for (int i = 0; i < 3; i++) Q4(L_LIP, V(xl[i], Y + D[i], z - I[i], s0, TT(D[i]), 256), V(xr[i], Y + D[i], z - I[i], s1, TT(D[i]), 256), V(xr[i + 1], Y + D[i + 1], z - I[i + 1], s1, TT(D[i + 1]), 256), V(xl[i + 1], Y + D[i + 1], z - I[i + 1], s0, TT(D[i + 1]), 256));
                        for (int k = 0; k < 2; k++) if (k ? R : L) { float *q = k ? xr : xl; int kf = SIDE(k ? 178 : 226), kb = SIDE(k ? 128 : 160); Q4(L_LIP, V(q[0], Y - hd, BK, .06f, t1, kb), V(q[0], Y - hd, z, .06f + (z - BK) / 4, t1, kf), V(q[0], Y + D[0], z, .06f + (z - BK) / 4, TT(D[0]), kf), V(q[0], Y + D[0], BK, .06f, TT(D[0]), kb));
                            for (int i = 0; i < 3; i++) { int a = kf + (256 - kf) * i / 3, b = kf + (256 - kf) * (i + 1) / 3; Q4(L_LIP, V(q[i], Y + D[i], BK, .06f, TT(D[i]), a), V(q[i], Y + D[i], z - I[i], .06f + (z - BK) / 4, TT(D[i]), a), V(q[i + 1], Y + D[i + 1], z - I[i + 1], .06f + (z - BK) / 4, TT(D[i + 1]), b), V(q[i + 1], Y + D[i + 1], BK, .06f, TT(D[i + 1]), b)); } }
                        float zf = z - I[3], z0 = zf / 4, z1 = BK / 4; int w0 = S_(x - 1, y - 1) ? 176 : 256, w1 = S_(x + 1, y - 1) ? 176 : 256; Q4(L_TOP, V(xl[3], Y, zf, s0 + (xl[3] - X) / 4, 1 - z0, w0), V(xr[3], Y, zf, s1 + (xr[3] - X - 1) / 4, 1 - z0, w1), V(xr[3], Y, BK, s1 + (xr[3] - X - 1) / 4, 1 - z1, w1 * 200 >> 8), V(xl[3], Y, BK, s0 + (xl[3] - X) / 4, 1 - z1, w0 * 200 >> 8));
                    } else {
                    Q4(L_LIP, V(xa, Y - hd, z, s0, t1, 256), V(xb, Y - hd, z, s1, t1, 256), V(xb, Y + hu, z, s1, 1, 256), V(xa, Y + hu, z, s0, 1, 256));
                    for (int i = 0; i < 2; i++) if (i ? R : L) { float xx = i ? xb : xa, hs = theme == 1 ? .02f : hu, ts = 1 - (hu - hs) / 2; int kf = SIDE(i ? 178 : 226), kb = SIDE(i ? 128 : 160); Q4(L_LIP, V(xx, Y - hd, BK, .06f, t1, kb), V(xx, Y - hd, z, .06f + (z - BK) / 4, t1, kf), V(xx, Y + hs, z, .06f + (z - BK) / 4, ts, kf), V(xx, Y + hs, BK, .06f, ts, kb)); } }
#ifdef DELUXE
                    if (theme == 1) {} else
#elif defined MODERN
                    if (theme == 1) { for (int i = 0; i < 12; i++) {          // a meadow: rows of blades that wind a little, none as high as the next
                        float zz = .36f - i * .285f, low = i > 0 && i < 4 ? .62f : 1, o = HN(i, 7) * 3, h0 = (.26f + .17f * HN(X, i)) * low, h1 = (.26f + .17f * HN(X + 1, i)) * low, d0 = (HN(X, i + 40) - .5f) * .34f, d1 = (HN(X + 1, i + 40) - .5f) * .34f, a0 = s0 + o, a1 = s1 + o; if (!i) d0 = d1 = 0;
                        Q4(L_LIP, V(X, Y - .03f, zz + d0, a0, .76f, 232), V(X + 1, Y - .03f, zz + d1, a1, .76f, 232), V(X + 1, Y + h1, zz + d1, a1, 1, 256), V(X, Y + h0, zz + d0, a0, 1, 256)); } } else
#endif
                    if (theme == 1) for (int i = 0; i < 9; i++) {      // blades all the way back, so that nowhere a flat picture of grass lies beside real grass
                        static const float O[8] = { .13f, .61f, .37f, .84f, .22f, .72f, .48f, .05f }; float zz = FR - .16f - i * .36f, h = i < 2 ? .055f : i < 3 ? .11f : i < 8 ? .20f + (i * 5 % 3) * .035f : .42f, a0 = s0 + O[i & 7], a1 = a0 + .25f; int k0 = 236 - i * 6, k1 = 256 - i * 5;
                        Q4(L_LIP, V(X, Y - .02f, zz, a0, .76f, k0), V(X + 1, Y - .02f, zz, a1, .76f, k0), V(X + 1, Y + h, zz, a1, .97f, k1), V(X, Y + h, zz, a0, .97f, k1)); }
                }
            } else if (b == B_PLANK && x >= lo_ && x < hi_) {            // boards, half a block thick
                float zf = .42f, zb = -1.38f, th = .5f; int L = C_(x - 1, y) != B_PLANK && !S_(x - 1, y), R = C_(x + 1, y) != B_PLANK && !S_(x + 1, y);
                Q4(L_PLANK, V(X, Y - th, zf, s0, 0, 236), V(X + 1, Y - th, zf, s1, 0, 236), V(X + 1, Y, zf, s1, 1, 256), V(X, Y, zf, s0, 1, 256)); Q4(L_PLANK, V(X, Y - th, zb, s0, 0, UNDER(84)), V(X + 1, Y - th, zb, s1, 0, UNDER(84)), V(X + 1, Y - th, zf, s1, .9f, UNDER(124)), V(X, Y - th, zf, s0, .9f, UNDER(124)));
                for (int i = 0; i < 3; i++) { float za = zf - i * .6f, z1 = za - .6f; int k1 = 256 - i * 22; Q4(L_PLANK, V(X, Y, za, s0, .16f, k1), V(X + 1, Y, za, s1, .16f, k1), V(X + 1, Y, z1, s1, .96f, k1), V(X, Y, z1, s0, .96f, k1)); }
                for (int i = 0; i < 2; i++) if (i ? R : L) { float xx = X + i; int kf = SIDE(i ? 150 : 205), p = V(xx, Y - th, zf, .20f, 0, kf), q_ = V(xx, Y - th, zb, .02f, 0, kf * 3 / 4), r = V(xx, Y, zb, .02f, 1, kf * 3 / 4), s = V(xx, Y, zf, .20f, 1, kf); if (i) Q4(L_PLANK, p, q_, r, s); else Q4(L_PLANK, q_, p, s, r); }
            }
        }
    }
    Chunk *c = ch_ + k; int ni = 0; for (int i = 0; i < NL; i++) ni += ni_[i]; if (c->has) e_meshfree(c->mesh); free(c->src); memset(c, 0, sizeof *c); c->ok = 1; c->nv = nv_; memcpy(c->n, ni_, sizeof ni_); if (!nv_) return;
    static u16 all[sizeof ti_ / sizeof **ti_ / 2]; u16 *o = all; for (int i = 0; i < NL; i++) memcpy(o, ti_[i], ni_[i] * 2), o += ni_[i]; c->mesh = e_mesh(tv_, nv_, all, ni); c->has = c->mesh >= 0; if (stage == BOSS) { c->src = malloc(nv_ * sizeof(Wv)); if (c->src) memcpy(c->src, tv_, nv_ * sizeof(Wv)); }
}
static void freeground(void) { for (unsigned i = 0; i < sizeof ch_ / sizeof *ch_; i++) { Chunk *c = ch_ + i; if (c->has) e_meshfree(c->mesh); free(c->src); memset(c, 0, sizeof *c); } }
#ifdef DELUXE
static void turf(void), meadow_(void);
#else
#define turf() (void)0
#endif
static void area(void) { freeground(); int w = STAGES[stage].w; lo_ = g.hidden ? w : 0; hi_ = g.hidden ? width : w; base_ = lo_ - 8; turf(); }      // the way itself, or the secret room behind it: only the one he is in is there
static Mtx tiltm; static int tilted;
#ifdef MODERN
#define GROUNDCAST if (i != L_LIP || theme != 1) fl |= F_CAST;
#else
#define GROUNDCAST
#endif
static void drawground(int c0, int c1) {
    for (int k = MAX(0, (c0 - base_) >> 3); k <= (c1 - base_) >> 3 && k < (int)(sizeof ch_ / sizeof *ch_); k++) {
        Chunk *c = ch_ + k; if (!c->ok) build(k); if (!c->has) continue; Mtx m; m_yaw(&m, v3((base_ + k * 8) * ONE, 16 * ONE, 0), 0, ONE);
        if (tilted && c->src) { static Wv o[6000]; float a = tiltm.m[0] / 4096.f, b = tiltm.m[1] / 4096.f, X = base_ + k * 8 - 8; for (int i = 0; i < c->nv; i++) { o[i] = c->src[i]; float x = o[i].x + X, y = o[i].y + 15; o[i].x = x * a - y * b; o[i].y = x * b + y * a; } e_meshnew(c->mesh, o, c->nv); m.m[9] = 8 * ONE; m.m[10] = ONE; }
        int at = 0; for (int i = 0; i < NL; i++) { if (c->n[i]) { int fl = F_FLAT | F_CATCH | (i == L_LIP ? F_TWO : 0); GROUNDCAST e_poly(31, 0, fl); e_ground(c->mesh, at, c->n[i], tgr[i], -1, &m, fl); } at += c->n[i]; }
    }
}
static void blocks_changed(void) { for (int i = 0; i < chn; i++) { int x = chx[i], b = map[x * ROWS + chy[i]]; if (b == B_EMPTY && !(KINDS[STAGES[stage].map[x * ROWS + chy[i]]] & HARD)) continue; for (int d = -4; d <= 4; d += 4) { int k = (x + d - base_) >> 3; if (k >= 0 && k < (int)(sizeof ch_ / sizeof *ch_)) ch_[k].ok = 0; } } }
// ------------------------------------------------------------------ scenery on free ground, behind the way
#define KINDS_ 9
static struct { short x, y; u8 m; } prop[200]; static int nprop;
static void scenery(void) {
    u8 wide[KINDS_], high[KINDS_]; for (int i = 0; i < KINDS_; i++) wide[i] = (PROPS[theme][i].w + 9) / 16, high[i] = (PROPS[theme][i].h + 13) / 16;
    u32 r = 991 + stage * 7717; u8 age[KINDS_]; memset(age, 9, sizeof age); nprop = 0; if (stage == BOSS) return;
    for (int x = 1; x < width - 2 && nprop < 200; x++) {
        if (x >= STAGES[stage].w - 1 && x < STAGES[stage].w + 1) continue; int y; for (y = 5; y < 15; y++) if (map[x * ROWS + y] == B_GROUND) break; if (y > 14) continue; int end = x < STAGES[stage].w ? STAGES[stage].w : width;
        int best = -1, bs = -40; r = r * 1103515245u + 12345u;                  // of all that fit here, one that has not been seen for long
        for (int k = 0; k < KINDS_; k++) {
            int w = wide[k], h = high[k], ok = age[k] > 3 && x + w < end; for (int i = x - (w > 1); i <= x + w && ok; i++) { if (map[i * ROWS + y] != B_GROUND || map[i * ROWS + y - 1] == B_GROUND) ok = 0; for (int j = y - h; j < y && ok; j++) if (j >= 0 && i >= 0 && i < width) { int b = map[i * ROWS + j]; if (b != B_EMPTY && b != B_FISH && b != B_GOLD) ok = 0; } }      // nothing may hang in front of it or go through it
            for (int i = x - 2; i <= x + w + 1 && ok; i++) if (i >= 0 && i < width) for (int j = 0; j < y; j++) { int b = map[i * ROWS + j]; if (b == B_POST || b == B_BELL || b == B_CIN) ok = 0; }
            if (!ok) continue; r = r * 1103515245u + 12345u; static const u16 SAME[6] = { 0x0a7, 0x013, 0x042, 0x01d, 0x0e9, 0x00e }; int s = age[k] * 40 + (r >> 16) % 170 - (SAME[theme] >> k & 1) * 110; if (s > bs) bs = s, best = k;
        }
        if (best < 0) continue; int w = wide[best]; r = r * 1103515245u + 12345u; for (int k = 0; k < KINDS_; k++) if (age[k] < 9) age[k]++; age[best] = 0;
        prop[nprop].x = x * 16 + w * 8; prop[nprop].y = y * 16; prop[nprop++].m = best; x += w + 1 + (r >> 28) % 4;
    }
}
// ------------------------------------------------------------------ one picture of the game
#define FAR_ 22                                                          // blocks from the eye to the way: there one dot of the rules is one dot of the picture
#define UPEYE (5 * ONE / 2)                                              // the eye is that much higher than the middle of the picture, so that the ground shows its top
static void where(Mtx *m, int x, int y, int z, int yw, int s) { V3 p = v3(WX(x), WY(y), z); if (tilted) { V3 q = { p.x - 8 * ONE, p.y - ONE, p.z }, o; m_place(&tiltm, q, &o); Mtx a; m_euler(&a, v3(0, 0, 0), 0, yw, 0, s); for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m->m[i * 3 + j] = mulq(a.m[i * 3], tiltm.m[j]) + mulq(a.m[i * 3 + 1], tiltm.m[3 + j]) + mulq(a.m[i * 3 + 2], tiltm.m[6 + j]); m->m[9] = o.x; m->m[10] = o.y; m->m[11] = o.z; } else m_yaw(m, p, yw, s); }
static void sprite(int k, V3 p, int w, u32 col, int al, int rot) { e_poly(31, 0, F_FLAT); e_bind(tfx); e_quad(p, w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, 0); }
static void dotsprite(int k, int x, int y, int z, int w, u32 col, int al, int rot) { sprite(k, v3(WX(x), WY(y), z), w, col, al, rot); }
static void glow(int k, V3 p, int w, u32 col, int al, int rot) { e_poly(31, 0, F_ADD | F_FLAT); e_bind(tfx); e_quad(p, w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, 0); e_poly(31, 0, F_FLAT); }      // light on top of light
static void model(Mtx *m, int x, int y, int z, int yw, int roll, int s, int lift) {      // turned to the side, then leaned over about a point lift dots above his feet
    Mtx a; m_yaw(&a, v3(0, 0, 0), yw, s); int c = cosq(roll), n = sinq(roll); for (int i = 0; i < 9; i += 3) { m->m[i] = mulq(a.m[i], c) - mulq(a.m[i + 1], n); m->m[i + 1] = mulq(a.m[i], n) + mulq(a.m[i + 1], c); m->m[i + 2] = a.m[i + 2]; }
    m->m[9] = WX(x) + mulq(lift << 8, n); m->m[10] = WY(y) + (lift << 8) - mulq(lift << 8, c); m->m[11] = z;
}
static void put_(int k, const Mtx *w, int fl) { const Model *m = mdl[k]; static Actor a; if (!m) return; fl |= F_CAST; if (m->nb < 2 || !m->nanim) { e_model(m, mtx[k], w, 0, 31, fl); return; } if (a.m != m) a.m = m, a.anim = 0, a.blend = 0; a.pos = frameno * 64 % MAX(1, (((const u32 *)m)[8 + m->nlists * 8 + 1] & 0xffff) << 8); e_actor(&a, mtx[k], w, 0, 31, fl); }      // fish wag their tails
static void thing(int k, int x, int y, int z, int yw, int s, int fl) { Mtx w; m_yaw(&w, v3(x, y, z), yw, s); put_(k, &w, fl); }
static void flatcam(int cx, int cy, int sh) { cam.eye = v3(WX(cx), WY(cy) + UPEYE + sh, FAR_ * ONE); cam.yaw = cam.pitch = 0; cam.tanv = divf32(6 * ONE, FAR_ * ONE); cam.shiftx = 0; cam.shifty = -divf32(UPEYE, 6 * ONE); cam.near = 6 * ONE; cam.far = 130 * ONE; }
static V3 screen_(float x, float y, float d) { float k = d / FAR_; return v3(cam.eye.x + F((x - HX) / 16 * k), cam.eye.y + F(((96 - y) / 16 - 2.5f) * k), cam.eye.z - F(d)); }      // a dot of the picture at some distance
#define SIZE(w, d) F((w) / 16.f * (d) / FAR_)
static void vq(float x, float y, float z, u32 c) { e_vtxf(x, y, z, 0, 0, c); }
// The world behind: a painted sky with sun or moon and clouds, and three rows of country that go by at their own speeds, because they stand in the world as far away as that
static void row_(int l, float x0, float y0, float z, float per) {
    float d = cam.eye.z / 4096.f + z, w = cam.tanv / 4096.f * e_wide / 4096 * d, half = w + .5f, ex = cam.eye.x / 4096.f + w * cam.shiftx / 4096.f;
    int a = LAY[l][theme][night][0]; float h = per / 2, y1 = y0 - h * a / 256.f, hh = h * (256 - a) / 256.f; e_bind(tlay[l]); for (int i = (int)floorf((ex - half - x0) / per); x0 + i * per < ex + half; i++) { e_poly(31, 0, F_BACK); e_quad(v3(F(x0 + (i + .5f) * per), F(y1 - hh / 2), -F(z)), F(per), F(hh), 0, a, 512, 256, 0, theme == 5 && !night && l < 2 ? l ? 0xd4e4fa : 0xb4cef2 : 0xffffff, 31, 0); }      /* snow before snow: the further, the bluer */
}
static void sky_(const Mtx *m) {      // from the top of the picture down
    const Band *b = SKY[theme][night]; e_bind(-1); e_world(m); GFX_BEGIN = GL_QUADS; float up = 3.5f * 100 / FAR_ + 1, dn = 12 * 100.f / FAR_; for (int i = 0; i < 4 && b[i].t < 1; i++) { float y0 = up - b[i].t * dn * .729f, y1 = up - b[i + 1].t * dn * .729f; u32 c = rgba_(b[i].c, 255), d = rgba_(b[i + 1].c, 255); vq(-80, y1, 0, d); vq(80, y1, 0, d); vq(80, y0, 0, c); vq(-80, y0, 0, c); if (b[i + 1].t >= 1) { vq(-80, up - dn - 6, 0, d); vq(80, up - dn - 6, 0, d); vq(80, y1, 0, d); vq(-80, y1, 0, d); } }
}
#ifdef MODERN
#ifdef DELUXE
#define SKYLESS 1      /* the sky is a real one */
#else
#define SKYLESS 0
#endif
static int tsky_; static void bglow(V3 p, int s, u32 c, int al) { e_poly(31, 0, F_ADD | F_BACK); e_bind(tfx); e_quad(p, s, s, 0, 32, 16, 48, 0, c, al, 0); }      // light behind the hills
static void bodies(void) {      // the sun is brighter than white: the picture blooms round it. stars and moon by night
    static const short OX[6] = { 0, 214, 150, 222, 0, 220 }, OY[6] = { 0, 26, 74, 22, 0, 26 }; V3 p = screen_((OX[theme] + 44) * view_w / 320, OY[theme], 98);
    if (night) { for (int j = 0; j < 90; j++) { int x = (j * 7919 & 1023) * (view_w + 20) / 1024 - 10, y = (j * 5077 & 1023) * 118 / 1024, s = SIZE(2.2f + j % 4 * .8f, 99) + (sinq(frameno * 160 + j * 3000) >> 2); bglow(screen_(x, y, 99), s, 0xf0f4ff, 12 + j % 14); } e_boost(1.5f); e_poly(31, 0, F_BACK); e_bind(torb + 2); int s = SIZE(56, 98); e_quad(p, s, s, 0, 0, 64, 64, 0, 0xffffff, 31, 0); e_boost(1); bglow(p, SIZE(230, 98), 0x90b0ff, 7); return; }
    static const u32 SC[6] = { 0, 0xfff0d0, 0xffa860, 0xfff4dc, 0, 0xfff4e8 }; for (int i = 0; i < 3; i++) { static const short W[3] = { 40, 130, 420 }; static const float B[3] = { 8, 2, 1 }; e_boost(B[i]); e_poly(31, 0, F_ADD | F_BACK); e_bind(tfx); int s = SIZE(W[i] * (theme == 2 ? 1.35f : 1), 98); e_quad(p, s, s, 0, 32, 16, 48, 0, SC[theme], i ? 14 - i * 5 + (theme == 2) * 3 : 31, 0); } e_boost(1); bglow(p, SIZE(330, 98), SC[theme], theme == 2 ? 4 : 3);
}
#else
#define tsky_ tcloud
#endif
#define WET (((theme & 1) || theme == 4) && stage != BOSS) /* water in the pits */
static const struct { u8 m, day; float x, y, w; u32 c; } LAMPS[] = { { X_lamp, 0, 0, 2.95f, 4.6f, 0xffb860 }, { X_tv, 0, 0, 1.75f, 3.2f, 0x60a0ff }, { X_aquarium, 0, 0, 1.6f, 3.0f, 0x40b0ff }, { X_cottage, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cottage, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cottage2, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cottage2, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_shack, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_shack, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cabin, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cabin, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_light, 0, 0, 6.0f, 5.2f, 0xffe080 }, { X_lamppost, 0, 0, 3.0f, 4.4f, 0xffc060 }, { X_skylight, 0, 0, .8f, 3.4f, 0xffc060 }, { X_shroom, 0, 0, .7f, 1.6f, 0xff80c0 } };
// The world behind has depth of its own: a floor or a sea that runs away from the way, houses, trees, islands and furniture standing on it one behind the other, and life in it: smoke, sails, wind, birds, a balloon, fire. Only what lies far beyond is painted
typedef struct { short m; float x, z, s, dy; } Far_;
#define PERIOD 64
static const Far_ FA0[] = { { X_shelf, 4, -15.6f, 1.35f, 0 }, { X_sofa, 11, -15, 1.35f, 0 }, { X_lamp, 16, -15.4f, 1.35f, 0 }, { X_clock, 21.5f, -15.8f, 1.35f, 0 }, { X_plant, 26, -14.6f, 1.6f, 0 }, { X_aquarium, 32, -15.4f, 1.45f, 0 }, { X_cattree, 39, -15, 1.3f, 0 }, { X_table, 45.5f, -14.4f, 1.35f, 0 }, { X_tv, 52, -15.4f, 1.45f, 0 }, { X_lamp, 57, -15.4f, 1.35f, 0 }, { X_plant, 61, -14, 1.5f, 0 } },
FA1[] = { { X_cottage, 7, -24, 1.9f, 0 }, { X_cottage, 41, -20, 1.75f, 0 }, { X_tree, 17, -14.5f, 1.6f, 0 }, { X_tree, 30, -27, 2.1f, 0 }, { X_tree, 51, -13, 1.45f, 0 }, { X_tree, 59, -28, 2.2f, 0 }, { X_bush, 1, -10, 1.2f, 0 }, { X_bush, 22, -11, 1.35f, 0 }, { X_bush, 46.5f, -15, 1.5f, 0 }, { X_bush, 34.5f, -21, 1.8f, 0 }, { X_fence, 13, -20, 1.7f, 0 }, { X_fence, 18.2f, -20, 1.7f, 0 }, { X_fence, 48.5f, -18, 1.6f, 0 }, { X_sunflower, 26, -9, 1.5f, 0 }, { X_sunflower, 27.8f, -10, 1.7f, 0 }, { X_tulips, 36.5f, -9.5f, 1.25f, 0 }, { X_tulips, 56, -9, 1.2f, 0 }, { X_shroom, 62.5f, -14, 1.9f, 0 } },
FA2[] = { { X_cottage2, 5, -10, 1.5f, -7.4f }, { X_tower, 15, -17, 1.25f, -9 }, { X_cottage2, 25, -15, 1.8f, -8.2f }, { X_cottage2, 38, -9, 1.45f, -7.8f }, { X_tower, 47, -22, 1.5f, -10 }, { X_cottage2, 55, -14, 1.75f, -7.6f } },
FA3[] = { { X_islet, 12, -21, 1.35f, .9f }, { X_light, 11, -21.4f, 1.05f, .85f }, { X_palm, 14.6f, -20.2f, 1.0f, .75f }, { X_islet, 43, -25, 1.8f, 1.2f }, { X_shack, 42, -25.4f, 1.35f, 1.15f }, { X_palm, 47, -24, 1.35f, 1.0f }, { X_umbrella, 38.6f, -23.6f, 1.3f, .85f }, { X_islet, 61, -14, .7f, .5f }, { X_palm, 61, -14, .85f, .45f } },
FA4[] = { { X_barrel, 4, -14.6f, 1.5f, 0 }, { X_barrel, 6.6f, -15, 1.5f, 0 }, { X_rack, 13, -15.4f, 1.4f, 0 }, { X_cheeses, 20.5f, -15.4f, 1.25f, 0 }, { X_jar, 27, -14.4f, 1.3f, 0 }, { X_chest, 33, -14.4f, 1.3f, 0 }, { X_bottles, 39.5f, -15, 1.6f, 0 }, { X_barrel, 45.5f, -14.6f, 1.5f, 0 }, { X_rack, 52, -15.4f, 1.4f, 0 }, { X_jar, 58.6f, -14.6f, 1.25f, 0 } },
FA5[] = { { X_cabin, 9, -22, 1.8f, 0 }, { X_cabin, 43, -26, 2.1f, 0 }, { X_pine, 2, -14, 1.6f, 0 }, { X_pine, 16.5f, -16, 1.75f, 0 }, { X_pine, 19.5f, -27, 2.2f, 0 }, { X_pine, 28, -12, 1.45f, 0 }, { X_pine, 34, -25, 2.1f, 0 }, { X_pine, 51.5f, -15, 1.7f, 0 }, { X_pine, 56.5f, -28, 2.3f, 0 }, { X_pine, 61, -20, 1.85f, 0 }, { X_snowman, 23.5f, -11, 1.25f, 0 }, { X_igloo, 34, -14, 1.5f, 0 }, { X_lamppost, 13, -13, 1.35f, 0 }, { X_lamppost, 47.5f, -18, 1.55f, 0 }, { X_rocks, 55.5f, -10, 1.6f, 0 } };
#define FAR_LIST(a) { a, sizeof a / sizeof *a }
static const struct { const Far_ *l; int n; } FARS[6] = { FAR_LIST(FA0), FAR_LIST(FA1), FAR_LIST(FA2), FAR_LIST(FA3), FAR_LIST(FA4), FAR_LIST(FA5) };
static float by_ = 1.15f, bk_ = .168f, bz_ = -2.9f, bgx_; static float bgy(float z) { return by_ + (z + 3) * bk_; }      // its floor sinks away from us, so that the way stays clear above it
static float half_(float z) { return (cam.eye.z / 4096.f - z) * cam.tanv / 4096.f * e_wide / 4096.f * 1.02f; }
static void puffs(float x, float y, float z, int i, u32 col) { for (int j = 0; j < 6; j++) { int l = (frameno + j * 40 + i * 23) % 240; sprite(1, v3(F(x + l * .006f + .10f * sinf(l * .05f + j)), F(y + l * .014f), F(z)), F(.45f + l * .007f), col, MIN(l / 3, MIN(17, (240 - l) / 9)), l * 90); } }
static void birds(float ex, float z, int n, u32 c, float y) {      // a flock that crosses the sky now and then
    e_bind(-1); for (int i = 0; i < n; i++) { float per = 150, x = fmodf(frameno * .035f + (i % 3) * 2.6f + i * 1.7f - ex * .8f + 6000, per) - 60, Y = y + (i % 3) * 1.1f + .5f * sinf(frameno * .03f + i), f = sinf(frameno * .20f + i * 1.7f) * .55f; Mtx m; m_yaw(&m, v3(F(ex + x), F(Y), F(z)), 0, ONE); e_world(&m); e_poly(31, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; u32 k = rgba_(c, 255); vq(0, -.12f, 0, k); vq(.62f, f * .6f, 0, k); vq(1.15f, f, 0, k); vq(.5f, f * .6f + .22f, 0, k); vq(0, -.12f, 0, k); vq(-.5f, f * .6f + .22f, 0, k); vq(-1.15f, f, 0, k); vq(-.62f, f * .6f, 0, k); }
}
static float wave_(float x, float z) { return .10f * sinf(x * .55f + frameno * .028f + z * .7f) + .07f * sinf(x * .23f - frameno * .021f + z * 1.3f); }
static const u32 SEAC[2][3] = { { 0x48b8f8, 0x2a8cec, 0x8cd8ff }, { 0x24489c, 0x1c3480, 0x5070c0 } };
static void seaout(float ex) {      // a sea of real waves: a grid that heaves, light that wanders over it twice, and glitter on its crests
    static const float Z[] = { -3, -5, -7.5f, -10.5f, -14, -18.5f, -24, -31, -39 }; Mtx m; float o = floorf(ex / 8) * 8; m_yaw(&m, v3(F(o), 0, 0), 0, ONE); e_world(&m); 
    for (int l = 0; l < 2; l++) { e_bind(twater_); e_poly(31, 0, l ? F_FLAT | F_TWO | F_ADD : F_FLAT | F_TWO | F_BRIGHT); GFX_BEGIN = GL_QUADS; for (int j = 0; j < 8; j++) { float z0 = Z[j], z1 = Z[j + 1], w = half_(z1) + 3, st = j < 4 ? 2.f : 4.f; u32 c0 = mix8(SEAC[night][0], SEAC[night][1], j * 4), c1 = mix8(SEAC[night][0], SEAC[night][1], j * 4 + 4); if (j > 4) c0 = mix8(c0, SEAC[night][2], (j - 4) * 5), c1 = mix8(c1, SEAC[night][2], (j - 3) * 5);
        u32 k0 = l ? rgba_(SEAC[night][2], 74 - j * 7) : rgba_(c0, 255), k1 = l ? rgba_(SEAC[night][2], 67 - j * 7) : rgba_(c1, 255); float u = frameno * (l ? -.0011f : .0008f), v = frameno * (l ? .0007f : .0005f), q = l ? .115f : .083f;
        for (float x = floorf((ex - w - o) / st) * st; x < ex + w - o; x += st) { float X = x + o, y0 = l ? .02f : 0; e_vtxf(x, bgy(z0) + wave_(X, z0) + y0, z0, x * q + u, -z0 * q * 1.4f + v, k0); e_vtxf(x + st, bgy(z0) + wave_(X + st, z0) + y0, z0, (x + st) * q + u, -z0 * q * 1.4f + v, k0); e_vtxf(x + st, bgy(z1) + wave_(X + st, z1) + y0, z1, (x + st) * q + u, -z1 * q * 1.4f + v, k1); e_vtxf(x, bgy(z1) + wave_(X, z1) + y0, z1, x * q + u, -z1 * q * 1.4f + v, k1); } } }
    for (int i = 0; i < 18; i++) { int l = (frameno + i * 31) % 90, c = (frameno + i * 31) / 90; float z = -5 - (float)((i * 7 + c * 5) % 24), x = ex + ((i * 37 + c * 53) % 100 - 50) * .01f * 2 * half_(z); int al = sinq(l * 182) * 26 >> 12; if (al > 1) glow(8, v3(F(x), F(bgy(z) + wave_(x, z) + .08f), F(z)), F(.8f), 0xffffff, al, 0); }
}
static void faritem(int M, float x, float y, float z, float s, int yw, int roll, int wind) { if (!mdl[M]) return; Mtx w; m_euler(&w, v3(F(x), F(y), F(z)), 0, yw, roll, F(s)); w.m[3] += mulq(F(s), wind); if (e_seen(v3(F(x), F(y + 2 * s), F(z)), F(4.5f * s))) { float ed = e_detail; e_detail *= .42f; e_model(mdl[M], mtx[M], &w, 0, 31, F_FOG); e_detail = ed; } }
#ifdef MODERN
// ---- the place behind the stage: a real one, with light that was worked out bounce by bounce (tools/far3.py). It is FPER blocks wide and joins on to itself
#include "far3.h"
#define FPER 96
typedef struct { int x, y, z, r; short first, n; int pad; } FPc; typedef struct { int np, nl, ni, nv, pad[4]; FPc p[]; } FMesh; typedef struct { u16 mat, page; u32 at, n; } FLst;
static int turf_;
static struct { FMesh *m; int mesh, wet, wn, kind, t, light[3], mat[32], lit[32]; float lv; } f3 = { .mesh = -1, .wet = -1, .t = -1 };
static int tx_(const char *n, int rep);
static void far_free(void) { e_meshfree(f3.mesh); e_meshfree(f3.wet); free(f3.m); f3.m = 0; f3.mesh = f3.wet = -1; f3.t = -1; }
static void far_load(int t) {
    char b[24]; int z = 0; snprintf(b, sizeof b, "b%d.bin", t); u8 *d = e_file(b, &z); if (!d) return; const int *h = (int *)d; f3.m = malloc(h[0]); memcpy(f3.m, d + 16, h[0]); const FMesh *m = f3.m; const FLst *l = (const FLst *)(m->p + m->np); const u16 *ix = (const u16 *)(l + m->nl); const Wv *v = (const Wv *)(ix + ((m->ni + 1) & ~1)); f3.mesh = e_mesh(v, m->nv, ix, m->ni);
    if (h[1]) { const int *w = (int *)(d + 16 + h[0]); f3.kind = w[2]; f3.lv = *(float *)(w + 4); f3.wn = w[1]; Wv *q = (Wv *)(w + 8); if (night) for (int i = 0; i < w[0]; i++) q[i].col = (q[i].col & 255) * 60 / 255 | (q[i].col >> 8 & 255) * 88 / 255 << 8 | (q[i].col >> 16 & 255) * 120 / 255 << 16 | (q[i].col & 0xff000000); f3.wet = e_mesh(q, w[0], (const u16 *)(q + w[0]), w[1]); }
    for (int i = 0; i < 3; i++) if (i < h[2]) { snprintf(b, sizeof b, "b%d_%d.tx", t, i); f3.light[i] = tx_(b, 0); } else f3.light[i] = -1; free(d);
    for (int i = 0; i < FAR3[t].nm; i++) { const char *n = FM[FAR3[t].m[i]]; f3.mat[i] = tx_(n, 3); f3.lit[i] = -1; if (night && t && t != 4 && !strncmp(n, "m_win", 5)) { snprintf(b, sizeof b, "%.*sn.tx", (int)strlen(n) - 3, n); f3.lit[i] = tx_(b, 3); } } f3.t = t;
#ifdef DELUXE
    { static int li[900][3]; int n = 0; turf_ = -1; const FLst *L = (const FLst *)(f3.m->p + f3.m->np); for (int i = 0; i < f3.m->nl && n < 900 && t < 6; i++) { const char *q = FM[FAR3[t].m[L[i].mat]]; if (!strcmp(q, "m_top1.tx") || (t == 1 && !strcmp(q, "m_moss.tx"))) li[n][0] = L[i].at, li[n][1] = L[i].n, li[n++][2] = L[i].page < 3 ? L[i].page : 3; if (!strcmp(q, "m_top1.tx")) turf_ = f3.mat[L[i].mat]; }
        if (t == 1) meadow_(); static const float BOX[4] = { -400, -64, 400, 3 }; const u16 *ix = (const u16 *)(L + f3.m->nl); e_sowmesh(1, (const Wv *)(ix + ((f3.m->ni + 1) & ~1)), ix, (const int (*)[3])li, n, 2.4f, BOX); }
#endif
}
#ifdef DELUXE
#include "air.h"
#endif
static const struct { u32 c; float a, b; int max; } AIR[8][2] = { { { 0xf0d0a0, 40, 120, 26 }, { 0x584468, 40, 110, 40 } }, { { 0x9cc4f0, 44, 170, 62 }, { 0x182860, 44, 170, 80 } }, { { 0xf0a070, 40, 160, 66 }, { 0x282460, 40, 160, 78 } }, { { 0x98ccf4, 50, 260, 60 }, { 0x142860, 50, 220, 80 } }, { { 0x1c3024, 26, 70, 70 }, { 0x182440, 26, 70, 76 } }, { { 0xa8c8f0, 44, 180, 58 }, { 0x203868, 44, 170, 76 } }, { { 0x402c54, 34, 80, 50 }, { 0x402c54, 34, 80, 50 } }, { { 0x9cc4f0, 200, 300, 0 }, { 0x9cc4f0, 200, 300, 0 } } };
static void flame3(float x, float y, float z, float s, int i) {      // a torch or a fire: tongues that rise, sway and die down, sparks, and its shine
    for (int j = 0; j < 9; j++) { float l = fmodf(frameno * .021f + j / 9.f + i * .37f, 1), w = s * (.62f - .46f * l) * MIN(1.f, l * 7 + .35f), X = x + s * (.16f * sinf(frameno * .09f + j * 2.4f + i) + .10f * sinf(l * 9 + j)) * l * 1.6f + s * .14f * (j % 3 - 1), Y = y + s * l * 1.55f; e_poly(31, 0, F_ADD | F_FLAT); glow(8, v3(F(X), F(Y), F(z + .02f * j)), F(w * 1.5f), l < .30f ? 0xffd070 : l < .62f ? 0xff8c28 : 0xd83c10, (int)((1 - l) * 25) + 3, 0); }
    for (int j = 0; j < 4; j++) { float l = fmodf(frameno * .011f + j * .27f + i * .61f, 1); glow(8, v3(F(x + s * .5f * sinf(l * 7 + j * 2 + i)), F(y + s * (1 + l * 3.4f)), F(z)), F(s * .13f), 0xffb050, (int)((1 - l) * 30), 0); }
    float f = .90f + .07f * sinf(frameno * .13f + i * 2.1f) + .05f * sinf(frameno * .31f + i * 5); glow(8, v3(F(x), F(y + s * .5f), F(z + .3f)), F(s * 7.5f * f), 0xff8c38, 7, 0); glow(8, v3(F(x), F(y + s * .4f), F(z + .3f)), F(s * 2.6f * f), 0xffc070, 13, 0);
}
static void vq(float x, float y, float z, u32 c);
static void far_draw(float ox, float oy, float oz) {      // all of it stands ox, oy, oz blocks from where it was built
    if (f3.t < 0) return; int t = f3.t, in = t == 0 || t == 4 || t == 6; float ex = cam.eye.x / 4096.f - ox, dz = cam.eye.z / 4096.f - oz; Mtx m; e_fog(AIR[t][night].c, F(AIR[t][night].a), F(AIR[t][night].b), AIR[t][night].max); lights(0);
    int k0 = (int)floorf((ex - (dz + 100) * cam.tanv / 4096.f * e_wide / 4096 * 1.02f) / FPER), k1 = (int)floorf((ex + (dz + 100) * cam.tanv / 4096.f * e_wide / 4096 * 1.02f) / FPER);
    if (t == 7) k0 = k1 = 0;
#ifdef DELUXE
    lawns(ox, oy, oz, k0, k1);
#endif
    const FMesh *g3 = f3.m; const FLst *L0 = (const FLst *)(g3->p + g3->np);
    for (int k = k0; k <= k1; k++) { float X = ox + k * FPER; m_yaw(&m, v3(F(X), F(oy), F(oz)), 0, ONE); for (int i = 0; i < g3->np; i++) { const FPc *p = g3->p + i; if (!e_seen(v3(p->x + m.m[9], p->y + m.m[10], p->z + m.m[11]), p->r)) continue; const FLst *l = L0 + p->first; for (int j = 0; j < p->n; j++, l++) { int li = f3.lit[l->mat], fl = F_FLAT | F_FOG | F_CATCH | (li >= 0 ? F_BRIGHT : 0); e_poly(31, 1, fl); e_ground(f3.mesh, l->at, l->n, li >= 0 ? li : f3.mat[l->mat], l->page < 3 ? f3.light[l->page] : -1, &m, fl); } } }
    for (int k = k0; k <= k1; k++) for (int i = 0; i < FAR3[t].ni; i++) { const Fit *q = FAR3[t].i + i; float x = q->x + k * FPER, w = (dz - q->z) * cam.tanv / 4096.f * e_wide / 4096 * 1.02f + 5 * q->s; if (x < ex - w || x > ex + w || !mdl[q->m]) continue; int M = q->m, soft = M == X_tree || M == X_treeg || M == X_treeo || M == X_treep || M == X_palm || M == X_bush || M == X_bushp || M == X_bushy || M == X_sunflower || M == X_tulips || M == X_pine, wd = soft ? (sinq(frameno * 120 + i * 5000) + sinq(frameno * 67 + i * 2900) / 2) / (M == X_pine ? 110 : 60) : 0;
        Mtx w_; m_yaw(&w_, v3(F(ox + x), F(oy + q->y), F(oz + q->z)), (int)(q->yaw / 360 * 32768), F(q->s)); w_.m[3] += mulq(F(q->s), wd); if (e_seen(v3(w_.m[9], w_.m[10] + F(1.6f * q->s), w_.m[11]), F(4.2f * q->s))) { float ed = e_detail; if (q->z < -30) e_detail *= .5f; e_model(mdl[M], mtx[M], &w_, 0, 31, F_FOG); e_detail = ed; }
        if (night || in) for (unsigned j = 0; j < sizeof LAMPS / sizeof *LAMPS; j++) if (LAMPS[j].m == M) { float a = q->yaw / 57.29578f; glow(8, v3(F(ox + x + LAMPS[j].x * cosf(a) * q->s), F(oy + q->y + LAMPS[j].y * q->s), F(oz + q->z + 1.1f)), F(LAMPS[j].w * q->s * (in ? 1.0f : 1.3f)), LAMPS[j].c, in ? 9 : 14, 0); } }
    for (int k = k0; k <= k1; k++) { float X = ox + k * FPER;
        for (int i = 0; i < FAR3[t].nf; i++) { const Fp *f = FAR3[t].f + i; if (fabsf(X + f->x - cam.eye.x / 4096.f) < (dz - f->z) * cam.tanv / 4096.f * e_wide / 4096 + 4) flame3(X + f->x, oy + f->y, oz + f->z, t == 6 ? 1.0f : .8f, i); }
        for (int i = 0; i < FAR3[t].ns; i++) { const Fp *f = FAR3[t].s + i; puffs(X + f->x, oy + f->y, oz + f->z, i, night ? 0x6070a0 : t == 2 ? 0xffe8dc : 0xffffff); }
        if (FAR3[t].clock.y > -90) {      // the clock on the tower goes
            const Fp *q = &FAR3[t].clock; m_yaw(&m, v3(F(X + q->x), F(oy + q->y), F(oz + q->z + .06f)), 0, ONE); e_world(&m); e_bind(-1); e_poly(31, 0, F_FLAT | F_TWO | (night ? F_BRIGHT : 0)); GFX_BEGIN = GL_QUADS; u32 ink = rgba_(night ? 0x30201c : 0x2c2028, 255); if (night) { u32 l = rgba_(0xffdc90, 255); vq(-2.2f, -2.2f, -.02f, l); vq(2.2f, -2.2f, -.02f, l); vq(2.2f, 2.2f, -.02f, l); vq(-2.2f, 2.2f, -.02f, l); }
            for (int i = 0; i < 14; i++) { float a = i < 12 ? i * .5235988f : i == 12 ? frameno * .00012f + 4.4f : frameno * .00144f + 1.9f, r0 = i < 12 ? i % 3 ? 1.75f : 1.55f : -.3f, r1 = i < 12 ? 2.02f : i == 12 ? 1.05f : 1.6f, w = i < 12 ? i % 3 ? .06f : .10f : i == 12 ? .11f : .075f, c = cosf(a), s = sinf(a), z = i * .002f; vq(s * r0 - c * w, c * r0 + s * w, z, ink); vq(s * r1 - c * w * .6f, c * r1 + s * w * .6f, z, ink); vq(s * r1 + c * w * .6f, c * r1 - s * w * .6f, z, ink); vq(s * r0 + c * w, c * r0 - s * w, z, ink); }
            if (night) glow(8, v3(m.m[9], m.m[10], m.m[11] + 900), F(9), 0xffc860, 9, 0); }
        if (t == 0) flame3(X + 30, oy - .55f, oz - 16.8f, 1.5f, 9); }
    if (f3.wet >= 0) for (int k = f3.kind ? k0 : k0 - 3; k <= (f3.kind ? k1 : k1 + 3); k++) { m_yaw(&m, v3(F(ox + k * FPER), F(oy + f3.lv) + (sinq(frameno * 90) >> 7), F(oz)), 0, ONE); if (f3.kind == 2) e_scroll(0, 0, 0, -100); e_poly(30, 0, F_FLAT); e_ground(f3.wet, 0, f3.wn, -1, -1, &m, F_FLAT | F_TWO | F_FOG | F_CATCH | F_WAVE | F_NOZ); e_scroll(0, 0, 0, 0); }
    if (t == 4) for (int i = 0; i < 26; i++) { float l = fmodf(frameno * .0035f + i * .137f, 1), x = floorf(ex / 40) * 40 + (i * 37 % 80) - 20; glow(8, v3(F(ox + x + .5f * sinf(l * 8 + i)), F(oy - .9f + l * 5.5f), F(oz - 8.6f - i % 3)), F(.22f + .2f * (i % 3)), 0x70ff40, (int)(sinf(l * 3.1416f) * 13), 0); }
    lights(0);
}
#endif
static void yonder(void) {
    float ex = cam.eye.x / 4096.f; int t = theme, in = t == 0 || t == 4; const Band *b = SKY[t][night]; int last = 0; while (!in && last < 4 && b[last].t < 1) last++; u32 air = in ? t == 0 ? night ? 0x40386c : 0xe0b080 : night ? 0x1c2048 : 0x3a3048 : b[last].c;
    e_fog(air, F(cam.eye.z / 4096.f + 4), F(cam.eye.z / 4096.f + 46), in ? 62 : night ? 74 : 60); lights(0); e_shine(700, 4096);
    if (t == 3) seaout(ex); else if (t != 2) {      // the floor
        static const float Z[] = { 0, -8, -15, -24, -36 }; float o = floorf(ex / 4) * 4; Mtx m; m_yaw(&m, v3(F(o), 0, 0), 0, ONE); e_world(&m); e_bind(tgr[L_TOP]); e_poly(31, 0, F_FLAT | F_TWO | F_FOG); GFX_BEGIN = GL_QUADS; u32 c = rgba_(in ? 0xd0d0d0 : night ? theme == 1 ? 0x889098 : 0xb0b0b8 : 0xf0f0f0, 255);
        for (int j = 0; j < (in ? 2 : 4); j++) { float z0 = j ? Z[j] : bz_, z1 = in && j ? -17.2f : Z[j + 1], w = half_(z1) + 4; for (float x = floorf((ex - w - o) / 8) * 8; x < ex + w - o; x += 8) { e_vtxf(x, bgy(z0), z0, x / 4, -z0 / 4, c); e_vtxf(x + 8, bgy(z0), z0, x / 4 + 2, -z0 / 4, c); e_vtxf(x + 8, bgy(z1), z1, x / 4 + 2, -z1 / 4, c); e_vtxf(x, bgy(z1), z1, x / 4, -z1 / 4, c); } }
    }
    for (int i = 0; i < FARS[t].n; i++) { const Far_ *q = FARS[t].l + i; float w = half_(q->z) + 4.2f * q->s; for (int k = (int)ceilf((ex - w - q->x + bgx_) / PERIOD); q->x - bgx_ + k * PERIOD < ex + w; k++) {
        float x = q->x - bgx_ + k * PERIOD, y = bgy(q->z) + q->dy; int M = q->m, wd = M == X_tree || M == X_sunflower || M == X_palm || M == X_pine || M == X_bush || M == X_tulips ? sinq(frameno * 120 + i * 5000 + k * 900) / (M == X_pine ? 80 : 44) : 0; faritem(M, x, y, q->z, q->s, 0, 0, wd);
        if (M == X_cottage || M == X_cabin || M == X_cottage2) puffs(x + .95f * q->s, y + 5.1f * q->s, q->z - .3f, i, night ? 0x7080b0 : 0xffffff);
        if ((night || theme == 4)) for (unsigned j = 0; j < sizeof LAMPS / sizeof *LAMPS; j++) if (LAMPS[j].m == M) glow(8, v3(F(x + LAMPS[j].x * q->s), F(y + LAMPS[j].y * q->s), F(q->z + 1.6f)), F(LAMPS[j].w * q->s * 1.3f), LAMPS[j].c, 14, 0); } }
    if (t == 3) {      // sails, and a whale that comes up now and then
        for (int i = 0; i < 3; i++) { static const float BZ[3] = { -11, -29, -17 }, BS[3] = { .85f, 1.5f, 1.0f }; float per = 90, x = fmodf(i * 34 + (i & 1 ? -1 : 1) * frameno * .009f - ex + 9000, per) - per / 2 + ex; faritem(X_boat, x, bgy(BZ[i]) + wave_(x, BZ[i]) - .25f, BZ[i], BS[i], i & 1 ? 16384 : 0, sinq(frameno * 190 + i * 9000) / 11, 0); }
        int q = frameno % 1100; if (q < 150 && mdl[X_whale]) { float f = q / 150.f, x = ex + 9 - ((frameno / 1100) % 3) * 8 - f * 5, z = -15; Mtx m; m_euler(&m, v3(F(x), F(bgy(z) - 2.3f + 3.4f * sinf(f * 3.1416f)), F(z)), (int)((f - .5f) * 9000), -5200, 0, F(1.5f)); a_tick(&whale_, 110); e_actor(&whale_, mtx[X_whale], &m, 0, 31, F_FOG); if (q > 14 && q < 40) for (int j = 0; j < 6; j++) sprite(3, v3(F(x + (j - 2.5f) * .5f), F(bgy(z) + (q - 14) * .07f - (q - 14) * (q - 14) * .0022f + (j & 1) * .3f), F(z + 1)), F(.5f), 0xd8f4ff, 28, 0); }
    }
    if (!night && !in) { if (t == 1 || t == 2) { float per = 140, x = fmodf(frameno * .012f + 30 - ex * .55f + 7000, per) - 60; faritem(X_balloon, ex + x, t == 2 ? 7.5f + .5f * sinf(frameno * .01f) : 6.5f + .5f * sinf(frameno * .01f), -33, 1.7f, frameno * 14, sinq(frameno * 60) / 60, 0); } birds(ex, -44, 6, t == 3 ? 0xffffff : t == 2 ? 0x5c3068 : 0x3c5080, 13); }
    if (t == 1 && !night) for (int i = 0; i < 9; i++) { int l = (frameno * 2 + i * 97) % 700; float z = -5 - i % 4 * 4, w = half_(z) * 2; sprite(2, v3(F(ex - w / 2 + fmodf(i * w * .37f + l * .012f, w)), F(bgy(z) + 9 - l * .014f + .4f * sinf(l * .03f + i)), F(z)), F(.32f), i & 1 ? 0xff9cc0 : 0x90e050, 26, l * 160 + i * 5000); }      // petals and leaves on the wind
    lights(0);
}static void behind(void) {
    int in = !(SKY[theme][night][0].c); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); Mtx m; m_yaw(&m, v3(cam.eye.x, cam.eye.y, cam.eye.z - 100 * ONE), 0, ONE);
#ifdef MODERN
    if (!SKYLESS && theme != 4 && stage != BOSS) {      // one great picture with true clouds, very far away; it drifts
        float d = 128, per = 150; V3 e = cam.eye; float ex = (e.x / 4096.f) * .95f + frameno * .0022f; e_poly(31, 0, F_BACK); e_bind(tsky_); static const float HZ[6] = { -4, -9, -12, -8, 0, -9 }; float y0 = e.y / 4096.f * .86f + HZ[theme]; for (int i = -1; i < 2; i++) { float x = e.x / 4096.f - fmodf(ex, per) + i * per; e_quad(v3(F(x), F(y0 + per / 4), e.z - F(d)), F(per), F(per / 2), 0, 0, 512, 256, 0, 0xffffff, 31, 0); }
        bodies(); }
    far_draw(stage == BOSS ? -40 : 0, 0, 0); if (stage == BOSS) return; float ex_ = cam.eye.x / 4096.f; e_fog(AIR[theme][night].c, F(AIR[theme][night].a), F(AIR[theme][night].b), AIR[theme][night].max);
    if (theme == 3) {      // sails, and a whale that comes up now and then
        for (int i = 0; i < 4; i++) { static const float BZ[4] = { -15, -44, -26, -62 }, BS[4] = { 1.1f, 2.1f, 1.5f, 2.6f }; float per = 130, x = fmodf(i * 37 + (i & 1 ? -1 : 1) * frameno * .009f - ex_ + 9000, per) - per / 2 + ex_; faritem(X_boat, x, f3.lv + .10f * sinf(frameno * .021f + i * 2) - .25f, BZ[i], BS[i], i & 1 ? 16384 : 0, sinq(frameno * 130 + i * 9000) / 13, 0); }
        int q = frameno % 1300; if (q < 170 && mdl[X_whale]) { float f = q / 170.f, x = ex_ + 11 - ((frameno / 1300) % 3) * 9 - f * 6, z = -19, y = f3.lv; Mtx m; m_euler(&m, v3(F(x), F(y - 2.6f + 4.2f * sinf(f * 3.1416f)), F(z)), (int)((f - .5f) * 9000), -5200, 0, F(1.8f)); a_tick(&whale_, 110); e_actor(&whale_, mtx[X_whale], &m, 0, 31, F_FOG); if (q > 14 && q < 44) for (int j = 0; j < 9; j++) sprite(3, v3(F(x + (j - 4) * .45f), F(y + (q - 14) * .08f - (q - 14) * (q - 14) * .0022f + (j & 1) * .3f), F(z + 1.5f)), F(.5f), 0xd8f4ff, 28, 0); }
    }
    if (!night && !in) { if (theme < 3) { float per = 170, x = fmodf(frameno * .012f + 30 - ex_ * .55f + 7000, per) - 70; faritem(X_balloon, ex_ + x, (theme == 2 ? 9 : 10) + .5f * sinf(frameno * .01f), -46, 2.2f, frameno * 14, sinq(frameno * 60) / 60, 0); } birds(ex_, -54, 7, theme == 3 ? 0xffffff : theme == 2 ? 0x5c3068 : 0x3c5080, 14); }
    if (theme == 1 && !night) for (int i = 0; i < 9; i++) { int l = (frameno * 2 + i * 97) % 700; float z = -5 - i % 4 * 4, w = half_(z) * 2; sprite(2, v3(F(ex_ - w / 2 + fmodf(i * w * .37f + l * .012f, w)), F(bgy(z) + 9 - l * .014f + .4f * sinf(l * .03f + i)), F(z)), F(.32f), i & 1 ? 0xff9cc0 : 0x90e050, 26, l * 160 + i * 5000); }
    if (theme == 1 && night) for (int i = 0; i < 16; i++) { float z = -4 - i % 6 * 3.5f, w = half_(z) * 2, x = fmodf(i * w * .283f + 1.6f * sinf(frameno * .008f + i * 2) - ex_ + 8000, w) - w / 2 + ex_, y = bgy(z) + 1.6f + .9f * sinf(frameno * .013f + i * 1.7f) + i % 3; int a = 15 + (sinq(frameno * 210 + i * 7000) >> 8); if (a > 1) glow(8, v3(F(x), F(y), F(z)), F(.42f), 0xd8ff70, MIN(a, 31), 0); }      // fireflies
    e_fog(0, 0, 0, 0); goto pits;
#endif
    if (stage == BOSS) { e_poly(31, 0, F_BACK); e_bind(thall); float d = 34; int s = SIZE(512, d); V3 p = screen_(HX, 128 - 44, d); e_quad(p, s, s / 2, 0, 0, 512, 256, 0, 0xffffff, 31, 0);
        static const short FL[8][3] = { { 180, 436, 210 }, { 487, 436, 210 }, { 1562, 436, 210 }, { 1868, 436, 210 }, { 608, 56, 330 }, { 1440, 56, 330 }, { 838, 606, 170 }, { 1210, 606, 170 } };      /* every flame in the picture flickers */
        for (int i = 0; i < 8; i++) { float k = s / 2048.f, f = .86f + .10f * sinf(frameno * .11f + i * 2.1f) + .07f * sinf(frameno * .19f + i); V3 q = v3(p.x + (int)((FL[i][0] - 1024) * k), p.y + (int)((512 - FL[i][1]) * k), p.z + 400); int w = FL[i][2] * k * f; e_poly(31, 0, F_ADD | F_BACK); glow(8, q, w, 0xff9c40, 14, 0); glow(8, q, w * 2 / 5, 0xffd890, 13, 0); e_poly(31, 0, F_BACK); }
        return; }
#ifdef MODERN
    if (!in) {      // one great picture with true clouds, very far away; it drifts
        float d = 104, per = 118; V3 e = cam.eye; float ex = (e.x / 4096.f) * .93f + frameno * .0022f; e_poly(31, 0, F_BACK); e_bind(tsky_); static const float HZ[6] = { 0, -8, -10, -6, 0, -8 }; float y0 = e.y / 4096.f * .80f + HZ[theme]; for (int i = -1; i < 2; i++) { float x = e.x / 4096.f - fmodf(ex, per) + i * per; e_quad(v3(F(x), F(y0 + per / 4), e.z - F(d)), F(per), F(per / 2), 0, 0, 512, 256, 0, 0xffffff, 31, 0); }
        bodies();
    }
#else
    if (!in) {
        sky_(&m);
        if (night) for (int j = 0; j < 60; j++) { int x = (j * 7919 & 1023) * (view_w + 20) / 1024 - 10, y = (j * 5077 & 1023) * 118 / 1024; V3 p = screen_(x, y, 99); e_poly(31, 0, F_ADD | F_BACK); int q = j % 5 ? 8 : 9, s = SIZE(3 + j % 4 + (q == 9 ? 7 : 0), 99) + (sinq(frameno * 160 + j * 3000) >> 1); e_bind(tfx); e_quad(p, s, s, q % 4 * 16, q / 4 * 16, q % 4 * 16 + 16, q / 4 * 16 + 16, 0, 0xf0f4ff, 20 + j % 10, 0); }
        static const short OX[6] = { 0, 214, 176, 222, 0, 220 }, OY[6] = { 0, 0, 34, 2, 0, 0 }; e_poly(31, 0, F_BACK); e_bind(torb + (night ? 2 : theme == 2 ? 1 : 0)); int s = SIZE(night ? 84 : theme == 2 ? 128 : 96, 98); e_quad(screen_((OX[theme] + 44) * view_w / 320, OY[theme] + 36, 98), s, s, 0, 0, 64, 64, 0, 0xffffff, 31, 0);
        e_bind(tcloud + (night ? 2 : theme == 2 ? 1 : 0)); int per = view_w + 190; for (int i = 0; i < 6; i++) { static const short CY[6] = { 40, 78, 20, 62, 50, 92 }, CW[6] = { 150, 92, 118, 132, 84, 72 }; int x = ((i * per / 6 * 5 % per + i * 17 + frameno / 14 - g.cam / 16) % per + per) % per - 90, k = i % 3; V3 p = screen_(x, CY[i] - g.camy / 16, 96); e_poly(31, 0, F_BACK); e_quad(p, SIZE(CW[i], 96), SIZE(CW[i] * .328f, 96), 0, k * 168, 512, k * 168 + 168, 0, 0xffffff, 31, 0); }
    }
#endif
    
#ifdef MODERN
    static const float LO[6][3] = { { 0, 0, 0 }, { 8.5f, 2.0f, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 } }; const float *o = LO[theme];
#else
    static const float o[3];
#endif
#ifdef MODERN
    if (night) e_lit(1.5f); row_(0, -30, 32.5f - o[0], 66, 128); row_(1, -22, 25.4f - o[1], 40, 90); row_(2, -10, 20.5f - o[2], 22, 64); e_lit(0);
    if (night && theme == 5) { float k = cam.eye.z / 4096.f + 22, w = cam.tanv / 4096.f * e_wide / 4096 * k + 8, X = cam.eye.x / 4096.f; for (int i = (int)floorf((X - w + 10) / 64) - 1; i * 64 - 10 < X + w; i++) { V3 p = v3(F(i * 64 - 10 + 64 * .4588f), F(20.5f - 32 * .503f), -F(22)); int f = sinq(frameno * 90 + i * 4000) >> 4; bglow(p, F(13) + f, 0xffa850, 9); bglow(p, F(5.4f) + f, 0xffc070, 17); bglow(p, F(2.2f), 0xfff0c8, 24); } }      // the street lamp there
#else
    if (in) { row_(0, -30 * .443f, 8.5f + (32.5f - 8.5f) * .443f + 2.4f, 17, 128 * .443f); }      // the wall of the room stands right behind the furniture
    else { row_(0, -30, 32.5f, 66, 128); if (theme != 3) row_(1, -22, 25.4f - (theme == 2 ? 2 : 0), 40, 90); }
    yonder();
#endif
pits:
    if (!WET) { static const u32 PIT[6] = { 0x1c120c, 0, 0x2c2420, 0, 0x100e10, 0 }; u32 k = night ? times(PIT[theme], 0x9098b0) : PIT[theme]; float x0 = cam.eye.x / 4096.f - 40, x1 = x0 + 80, z = BK - .4f; Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_world(&m); e_bind(-1); e_poly(30, 0, F_BACK | F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS;      // where there is no ground it gets darker and darker towards the bottom, all along, softly
        static const float H_[6] = { -4, .8f, 1.7f, 2.6f, 3.6f, 5.0f }; static const u8 A_[6] = { 250, 238, 196, 128, 52, 0 }; for (int i = 0; i < 5; i++) { u32 a = rgba_(k, A_[i]), b = rgba_(k, A_[i + 1]); vq(x0, H_[i], z, a); vq(x1, H_[i], z, a); vq(x1, H_[i + 1], z, b); vq(x0, H_[i + 1], z, b); } }
}
// the soft shadow under whoever moves, on the ground below him and no further than its edge
static void shadow(int X, int y, int w) {
    if (tilted) return; int c = X >> 4, r = (y + 8) >> 4; while (r < ROWS && !(KINDS[C_(c, r)] & (SOLID | THIN))) r++; if (r >= ROWS || r * 16 - y > 130) return; int d = r * 16 - y, a = 170 - CLAMP(d, 0, 90) * 3 / 2; float R = w / 16.f * (1 - CLAMP(d, 0, 90) / 200.f), x0 = X / 16.f - R, x1 = X / 16.f + R, q0 = 0, q1 = 1; if (a < 8) return;
    int cl = (int)floorf(x0), cr = (int)floorf(x1); while (cl < c && !((KINDS[C_(cl, r)] & (SOLID | THIN)) && !(KINDS[C_(cl, r - 1)] & SOLID))) cl++; while (cr > c && !((KINDS[C_(cr, r)] & (SOLID | THIN)) && !(KINDS[C_(cr, r - 1)] & SOLID))) cr--; if (x0 < cl) q0 = (cl - x0) / (2 * R), x0 = cl; if (x1 > cr + 1) q1 = 1 - (x1 - cr - 1) / (2 * R), x1 = cr + 1;
    e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, v3(c * ONE, WY(r * 16) + (theme == 1 && stage != BOSS && C_(c, r) == B_GROUND ? 260 : 60), 0), 0, ONE); e_world(&m); GFX_BEGIN = GL_QUADS; u32 k = (u32)a << 24 | 0x301008; float t0 = .74f, t1 = .51f, s0 = .26f + q0 * .23f, s1 = .26f + q1 * .23f, D = MIN(R * .62f, .46f); x0 -= c; x1 -= c; e_vtxf(x0, 0, D, s0, t1, k); e_vtxf(x1, 0, D, s1, t1, k); e_vtxf(x1, 0, -D, s1, t0, k); e_vtxf(x0, 0, -D, s0, t0, k);
}
static int catyaw(void) { int want = g.face ? -6900 : 6900; if (g.won > 48 && stage != BOSS) want = 0; if (stage == BOSS && g.won > 1) want = 0; if (g.warpt) want = 0; yaw += (want - yaw) / 4; return yaw; }
static void stars(int x, int y, int r, int n, int z, int sp) { for (int j = 0; j < n; j++) { int o = frameno * sp + j * 32768 / n; dotsprite(0, x + (cosq(o) * r >> 12), y + (sinq(o) * r >> 14), z + sinq(o) * r / 18, 1500, j & 1 ? 0xffd030 : 0xfff090, 31, frameno * 500 + j * 4000); } }
static int fall_, fallv, pit_;
// The knock-out: hit, he freezes with his fur on end. On the ground he then reels about with his eyes going round, topples over and lies there with his tongue out; over a hole he is flung up, turns over with his paws rowing, and drops out of the picture
#define KO_ (pit_ ? 118 : 196)
static void knocked(int t) {
    Actor *a = &cat_; int x = g.X + 8, y = g.Y + 16 + fall_, s = 3300; Mtx m; if (t < 2) fall_ = fallv = 0, pit_ = g.dead == 2;
    if (!pit_ && t > 9) { int c = x >> 4, r = (y + 2) >> 4; while (r < ROWS && !(KINDS[C_(c, r)] & (SOLID | THIN))) r++; int f = r * 16; if (r >= ROWS) { if (y > 262 && t < 90) pit_ = 1, dead_ = 20; } if (y < f) { fallv += 3; fall_ += MIN(fallv >> 3, 9); if (g.Y + 16 + fall_ >= f && r < ROWS) { fall_ = f - g.Y - 16; fallv = 0; spark(P_DUST, x - 10, f - 6, -8, -3, 18); spark(P_DUST, x + 4, f - 6, 8, -3, 18); } } }
    if (t < 14 || (pit_ && t < 24)) {
        a_play(a, 8, 2); a_tick(a, 60); yaw += (0 - yaw) / 3; int k = t < 8 ? t * 110 : 880, sx = ONE + k, sy = ONE + k * 3 / 4; if (t < 14) x += t & 2 ? 1 : -1; model(&m, x, y, F(.25f), yaw, 0, s, 12); m_scale(&m, sx, sy, sx); lights(t < 5 ? 2 : 0); moonlit(1); e_actor(a, tcat, &m, 20, 31, F_BRIGHT | F_CAST); moonlit(0); e_part(a->m, 5); e_part(a->m, 6); lights(0);
    } else if (pit_) {
        int q = t - 24; y = MIN(y, 262) + (q * q * 5 - q * 150) / 16; int roll = -(g.face ? -1 : 1) * q * 620; a_play(a, q % 30 < 15 ? 18 : 5, 5); a_tick(a, 230); model(&m, x, y, F(.6f) + MIN(q, 60) * 130, yaw += 160, roll, s + MIN(q, 50) * 14, 12); lights(0); moonlit(1); e_actor(a, tcat, &m, 20, 31, F_BRIGHT | F_CAST); moonlit(0); e_part(a->m, 7 + (t / 7 & 1)); e_part(a->m, 6); e_part(a->m, 10);
    } else {
        a_play(a, 9, 4); int ko = a->pos >> 9; a_tick(a, ko < 13 ? 150 : 176); ko = a->pos >> 9; yaw += ((g.face ? -5200 : 5200) - yaw) / 6; shadow(x, y, ko > 74 ? 15 : 10); model(&m, x, y, 0, yaw, 0, s, 0); lights(0); moonlit(1); e_actor(a, tcat, &m, 20, 31, F_BRIGHT | F_CAST); moonlit(0); int eye = ko < 13 ? 5 : ko < 57 ? 7 + (ko / 4 & 1) : ko < 74 ? 2 : 9; e_part(a->m, eye); e_part(a->m, 6); if (ko > 74) e_part(a->m, 10);
        if (ko > 12) { int fl = CLAMP(ko - 66, 0, 10); stars(x + (g.face ? 1 : -1) * fl, y - 31 + fl * 17 / 10, MIN(ko - 12, 8) * 12 / 8, 4, 0, 520); } static int had; if (ko != had) { if (had < 76 && ko >= 76 && ko < 90) { for (int i = 0; i < 6; i++) spark(P_DUST, x - 16 + i * 5, y - 6, (i - 3) * 5, -4, 22); sfx(S_BUMP); g.shake = 6; } had = ko; }
    }
    if (t < 22) for (int i = 0; i < 8; i++) { int q = i * 4096 + 2000, d = 14 + t * 5 / 4; dotsprite(0, x + (cosq(q) * d >> 12), y - 12 - (sinq(q) * d >> 12), F(.7f), 1100 + (22 - t) * 90, i & 1 ? 0xffe858 : 0xffffff, 31, t * 700); }
}
static int sy_;
static void drawcat(int t) {
    Actor *a = &cat_; int an = 0, bl = 5, sp = 128, y = g.Y + 16, x = g.X + 8, s = 3300, sy = ONE, sx = ONE, roll = 0, eyes = 0; if (g.dead) { knocked(t); return; }
    if (g.warpt) { an = 12; }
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
    int want = g.spin ? -420 : g.pounce ? 900 : !g.ground ? CLAMP(ABS(g.vy) * 6, 0, 420) : 0; static int wg; if (g.ground && !wg) squashy = an == 12 || sy_ ? -1500 : -700; sy_ = g.pounce; wg = g.ground; squashy += (want - squashy) / 4; sy += squashy; sx -= squashy / 2;
    if (g.mega) { int m = g.mega, k = m < 40 ? m * 26 : MIN(1040, (540 - m) * 26); s = 3300 + k * 6; if (m < 70 && (m & 4)) s = s * 7 / 8; }
    if (g.inv && g.inv < 92 && !g.won && (g.inv & 7) < 3) return;
    int Z_ = 0; if (g.won && stage != BOSS) {      /* down the post as far as its cushion, his paws round it, then off it: a hop round its front on to the ground beside it */
        if (g.won <= 24) y = MIN(y, 217), x -= 6, Z_ = -F(.45f); else if (g.won < 44) { int k = g.won - 24, h = sinq(k * 819); y -= 7 * (20 - k) / 20 + (h * 17 >> 12); x -= MAX(0, 6 - k); Z_ = h * 9 / 10 + (k < 5 ? -F(.45f) * (5 - k) / 5 : 0); } }
    if (g.boing > 14) { int k = g.boing; y += k > 18 ? (22 - k) * 2 : 8; sy -= 900; sx += 500; }      // down with the pad
    if (g.warpt && g.warpt < 34) { int k = g.warpt; y -= k < 18 ? sinq(k * 910) * 12 >> 12 : 0; if (k > 10) { int q = MIN(k - 10, 16); y += q / 4; s = s * (32 - q) / 32; } }
    if (g.warpt > 27) return; if (!g.warpt && !g.wall) shadow(x, y, g.mega ? 26 : 10);
    static float up_; { float q = (g.ground && !g.wall && !g.warpt) || g.won > 40 ? MAX(0, -a_low(a) - .03f) * s / ONE : 0; up_ += (q - up_) * .5f; }      /* no paw in the ground, in any pose */
    Mtx m; if (roll) model(&m, x, y, 0, catyaw(), roll, s, 11); else where(&m, x, y, Z_, catyaw(), s);
    if (!roll) m.m[10] += FX(up_);
    { static int wz; wz += ((g.wall ? F(.80f) : 0) - wz) / 3; if (ABS(wz) > 60) m.m[11] += wz; }      /* on a wall he hangs at its front edge, where one sees all of him */
    if (sy != ONE) m_scale(&m, sx, sy, sx);
    if (g.pounce && !g.spin) for (int i = 0; i < 6; i++) { int h = 14 + ((i * 7 + frameno / 2) % 5) * 7; e_bind(tfx); e_poly(31, 0, F_ADD | F_FLAT); e_quad(v3(WX(g.X + 8 - 11 + i * 9 / 2), WY(g.Y - 4 - h / 2), i & 1 ? 1500 : -1500), 800, h << 8, 0, 32, 16, 48, 0, 0xfff0c0, 18, 0); }      // the wind of the drop
    lights(g.stop > 3 ? 2 : g.power ? 1 : 0); moonlit(1); e_actor(a, tcat, &m, 20, 31, F_BRIGHT | F_CAST); moonlit(0); if ((blinkt += e_rate) > 190) blinkt = 0; int eye = eyes ? eyes : an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 4 ? 2 : blinkt < 7 ? 3 : 1; e_part(a->m, eye); e_part(a->m, 6);
    if (g.stop) { int k = 7 - g.stop; dotsprite(11, x + (g.face ? -8 : 8), y - 13, F(.8f), 2300 + k * 260, k < 3 ? 0xffffff : 0xffe050, 31 - k * 3, k * 900); }
    if (g.power) { V3 o; a_bone(a, &m, 3, v3(0, 3400, 3480), &o); Mtx w; m_euler(&w, o, 2600, yaw, 1500, mulq(s, 2100)); e_model(mdl[X_yarn], mtx[X_yarn], &w, 21, 31, F_BRIGHT | F_CAST); } lights(0);
}
static const short FSC[10] = { 0, 4200, 4000, 4700, 4300, 4300, 4300, 4600, 4900, 3700 }; static short fyaw[NE]; static u8 fan[NE];
static const Model *foem(int t) { return mdl[X_mouse + t - 1]; }
static void drawfoe(int i, int run) {
    Ent *e = &g.ent[i]; int t = e->t, an = 0, sp = 128, yw = e->d > 0 ? 6900 : -6900, x = e->x + 8, y = e->y + 16; Mtx w; if (t == E_NONE) return;
    if (t == E_LIFE) { int s = F(1.15f) + sinq(frameno * 500) / 14; e_poly(31, 0, F_FLAT); e_bind(tface); e_quad(v3(WX(x), WY(y - 8), 0), s, s, 0, 0, 64, 64, sinq(frameno * 260) / 8, 0xffffff, 31, 0); if (e->st) shadow(x, y, 8); return; }
    if (t == E_MILK || t == E_TUNA || t == E_YARN || t == E_BALL) { static const u8 K[] = { X_milk, 0, X_yarn, X_tuna, X_yarn }; int k = K[t - E_MILK], ro = t == E_YARN || t == E_BALL ? (x + y) * (e->d < 0 ? 260 : -260) : 0, s = t == E_MILK ? 6400 : t == E_TUNA ? 6000 : t == E_BALL ? 3000 : 3900; shadow(x, y, 8); model(&w, x, y, 0, t == E_MILK || t == E_TUNA ? frameno * 220 : 0, ro, s, t == E_BALL ? 5 : 7); e_model(mdl[k], mtx[k], &w, 0, 31, F_BRIGHT | F_CAST); return; }
    if (t == E_POP) { model(&w, x, y, 0, frameno * 1500, 0, 4700, 0); put_(X_fish, &w, F_BRIGHT | F_CAST); return; }
    if (t == E_CHEESE || (t == E_GONE && e->was == E_CHEESE)) { shadow(x, y, 9); model(&w, x, y + 1, 0, 2600, frameno * (e->d < 0 ? 900 : -900), 8800, 9); e_model(mdl[X_cheese], mtx[X_cheese], &w, 0, 31, F_BRIGHT | F_CAST); return; }
    if (t == E_PUFF) { for (int j = 0; j < 4; j++) { int q = j * 8192 + 3000, d = 3 + e->tm / 3; dotsprite(1, x + (cosq(q) * d >> 12), y - 8 + (sinq(q) * d >> 12), F(.5f), 2200 + e->tm * 130, 0xffffff, 31 - e->tm * 3 / 2, q); } return; }
    int gone = t == E_GONE; if (gone) t = e->was; if (t < 1 || t > 9 || !foem(t)) return; Actor *a = &foe_[i]; const Model *mo = foem(t); int s = FSC[t], tex = mtx[X_mouse + t - 1], KO = mo->nanim - 1;
    if (a->m != mo || (e->age < 2 && !gone)) a->m = mo, a->anim = a->blend = 0, a->pos = i * 1931 % 2560, fyaw[i] = yw;
    if (gone) {      // beaten: the blow flattens him and turns him towards us; then he sails off in one slow somersault with all paws out and his eyes crossed, stars behind him, and drops out of the picture
        int k = e->tm, sx = ONE, sy = ONE, z = F(.3f) + MAX(0, k - 6) * 120; if (k < 14) { int q = sinq(MIN(k, 14) * 1170) * (k < 7 ? 5 : 3) / 10; if (k < 7) sx += q, sy -= q; else sx -= q / 2, sy += q / 2; } fyaw[i] += (e->d * 1700 - fyaw[i]) / 5;
        a->anim = KO; a->blend = 0; a->pos = MIN(k * 3 / 4, 47) << 8; model(&w, x, y, z, fyaw[i], -e->d * (k < 8 ? 0 : (k - 8) * 520), s + MIN(k, 60) * 8, 9); m_scale(&w, sx, sy, sx); lights(k < 4 ? 2 : 0); e_actor(a, tex, &w, 20, 31, F_BRIGHT | F_CAST); e_part(mo, 1); lights(0);
        if (k < 18) for (int j = 0; j < 7; j++) { int q = j * 4681 + 1500, d = 5 + k * 5 / 4; dotsprite(j & 1 ? 0 : 1, x + (cosq(q) * d >> 12), y - 8 + (sinq(q) * d >> 12), z + F(.3f), 1500 + k * (j & 1 ? -30 : 70), j & 1 ? 0xffe050 : 0xffffff, 31 - k * 3 / 2, k * 700 + q); }
        for (int j = 0; j < 4; j++) { int q = k * 3 - j * 9 - 20; if (q < 0) continue; dotsprite(0, x - e->d * (5 + j * 5), y - 10 - j * 5 + (j & 1) * 9, 0, 1700 - j * 280, j & 1 ? 0xffd030 : 0xfff090, 31, frameno * 700 + j * 5000); } return; }
    switch (t) { case E_DOG: an = e->st == 4 ? KO : e->st == 2 ? 4 : e->st == 3 ? (e->tm > 12 ? 1 : 5) : e->st ? (e->tm > 18 ? 1 : 2) : 2; sp = e->st == 3 ? 330 : 160; break; case E_FROG: an = e->st; break; case E_BAT: an = e->st ? 0 : 1; sp = 180; break; case E_CRAB: if (!(e->tm & 64)) sp = 0; break; case E_BIRD: sp = 150; break; }
    a_play(a, an, 6); if (run) a_tick(a, sp); if (t == E_DOG && e->st == 2) a->pos = MIN(e->tm, 110) << 8, yw = yw * 3 / 5; if (t != E_BIRD || 1) fyaw[i] += (yw - fyaw[i]) / 5; int roll = 0, sx = ONE, sy = ONE, lk = 0;
    if (t == E_SPID) {      // his thread runs up to whatever is above him, or out of the picture
        int top = g.camy - 24; for (int r = (y - 24) >> 4; r >= 0; r--) if (KINDS[map[(x >> 4) * ROWS + r]] & HARD) { top = MAX(top, r * 16 + 15); break; }
        e_poly(31, 0, F_FLAT | F_TWO); e_bind(-1); m_yaw(&w, v3(WX(x), WY(y - 11), 0), 0, ONE); e_world(&w); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int h = MAX(y - 11 - top, 0) << 8; e_vtx(-60, 0, 0); e_vtx(60, 0, 0); e_vtx(60, h, 0); e_vtx(-60, h, 0); }
    if (t == E_DOG) {      // hit: he turns over in the air, lies on his back and kicks, then gets up red with anger
        if (e->st == 4) roll = e->d * MIN(32768, e->tm * 1500); else if (e->st == 2) { int k = e->tm; if (k < 8) sy -= sinq(k * 2048) / 3, sx += sinq(k * 2048) / 5; int up = CLAMP(k - 28, 0, 16); if (k > 4 && k < 100) stars(x + (yw > 0 ? 6 : -6), y - 13 - up * 13 / 16, 10, 4, F(.2f), 620); }
        else if (e->st == 3) { lk = frameno & 4 ? 3 : 0; if (e->tm < 12) sy += sinq(e->tm * 1365) / 5; for (int j = 0; j < 2; j++) { int k = (frameno + j * 12) % 24; dotsprite(1, x + (j ? 7 : -7) + (j ? k : -k) / 3, y - 26 - k / 2, 1400, 900 + k * 80, 0xffffff, 26 - k, 0); } }
    }
    if (t != E_PUFFER && t != E_SPID) shadow(x, y, t == E_CRAB ? 11 : t == E_BIRD || t == E_BAT ? 9 : 8);
    lights(lk); model(&w, x, y, 0, fyaw[i], roll, s, 9); if (sy != ONE || sx != ONE) m_scale(&w, sx, sy, sx); e_actor(a, tex, &w, 20, 31, F_BRIGHT | F_CAST); if (t == E_DOG && (e->st == 4 || e->st == 2)) e_part(mo, 1); lights(0);
}
// black, but for a round hole of R dots about a place of the stage
static void hole(int x, int y, int R) {
    if (R >= 420) return; e_poly(31, 0, F_FLAT | F_TWO | F_NOZ); e_bind(-1); int z = 3 * ONE, k = divf32(cam.eye.z - z, cam.eye.z); Mtx m; V3 e = cam.eye; m_yaw(&m, v3(e.x + mulq(WX(x) - e.x, k), e.y + mulq(WY(y) - e.y, k), z), 0, k); e_world(&m); GFX_COLOR = 0; GFX_BEGIN = GL_QUADS; int r = R * 256, o = 700 * 256;
    for (int i = 0; i < 40; i++) { int a = i * 32768 / 40, b = (i + 1) * 32768 / 40, ca = cosq(a), sa = sinq(a), cb_ = cosq(b), sb = sinq(b); e_vtx(mulq(ca, r), mulq(sa, r), 0); e_vtx(mulq(ca, o), mulq(sa, o), 0); e_vtx(mulq(cb_, o), mulq(sb, o), 0); e_vtx(mulq(cb_, r), mulq(sb, r), 0); }
}
// water: a surface that reaches back as far as the ground does, and a clear front with light playing in it. A pit without water just gets darker and darker
#ifdef MODERN
#define MODERN_ 1
#else
#define MODERN_ 0
#endif
static const u32 WAVE[6][4] = { { 0 }, { 0xd8f6ff, 0x68c8ff, 0x2088e8, 0x0c4498 }, { 0 }, { 0xd8f6ff, 0x58c0f8, 0x1880e0, 0x0a3c88 }, { 0xecffc8, 0x90dc70, 0x3c9850, 0x123c30 }, { 0xffffff, 0xa8e4ff, 0x58acec, 0x2058a0 } };
#define SURF (16 - 233 / 16.f)
static float swell(float x, float z) { return SURF + .055f * sinf(x * 1.5f + frameno * .045f + z) + .035f * sinf(x * 2.7f - frameno * .06f + z * 2); }
static void water(int c0, int c1) {
    u32 c[4]; for (int i = 0; i < 4; i++) c[i] = night ? times(times(WAVE[theme][i], NIGHT[theme]), MODERN_ ? 0xb4b0b0 : 0xffffff) : WAVE[theme][i];
    for (int x = c0; x < c1; x++) if (!S_(x, ROWS - 1)) {
        int a = x; while (x < c1 && !S_(x, ROWS - 1)) x++; int n = (x - a) * 2; Mtx m; m_yaw(&m, v3(a * ONE, 0, 0), 0, ONE); e_world(&m); float W = x - a;
        if (!WET) { static const u32 PIT[6] = { 0x1c120c, 0, 0x2c2420, 0, 0x100e10, 0 }; u32 k = night ? times(PIT[theme], 0x9098b0) : PIT[theme]; e_bind(-1); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; static const float H_[5] = { -3, .4f, 1.0f, 1.7f, 2.5f }; static const u8 A_[5] = { 250, 232, 150, 52, 0 }; for (int i = 0; i < 4; i++) { u32 a = rgba_(k, A_[i]), b = rgba_(k, A_[i + 1]); vq(0, H_[i], .47f, a); vq(W, H_[i], .47f, a); vq(W, H_[i + 1], .47f, b); vq(0, H_[i + 1], .47f, b); } continue; }
#ifdef MODERN
        if (theme == 4) {      // acid: it flows, bubbles and shines by itself; one block of it, drawn side by side
            static int gm_ = -1; if (gm_ < 0) { Wv v[8]; u16 ix[12] = { 0, 1, 3, 0, 3, 2, 4, 5, 7, 4, 7, 6 }; for (int i = 0; i < 8; i++) { int r = i & 1, h = i >> 1 & 1; v[i] = i < 4 ? (Wv){ r, 0, h ? BK : .47f, r / 4.f, h ? -BK / 4 : -.12f, 9, 1, 0xffffffff } : (Wv){ r, h ? 0 : -4, .47f, r / 4.f, h ? -.12f : -1.12f, 9, 1, 0xffffffff }; } gm_ = e_mesh(v, 8, ix, 12); }
            float y = swell(a, 0); e_poly(30, 0, F_FLAT); for (int i = a; i < x; i++) { m_yaw(&m, v3(i * ONE, F(y), 0), 0, ONE); e_scroll(i / 4.f, 0, 0, -100); e_ground(gm_, 0, 12, -1, -1, &m, F_FLAT | F_TWO | F_CATCH | F_WAVE | F_NOZ); } e_scroll(0, 0, 0, 0);
            for (int i = a; i < x; i += 2) { float f = 1 + .12f * sinf(frameno * .03f + i); glow(8, v3(F(i + 1), F(y + .7f), F(-1)), F(5.2f * f), 0x50ff30, 6, 0); } for (int i = 0; i < n * 2; i++) { float l = fmodf(frameno * .009f + i * .37f, 1), X = a + fmodf(i * .73f + .25f, W); glow(8, v3(F(X + .15f * sinf(l * 9 + i)), F(y + .1f + l * 1.9f), F(.3f - i % 3)), F(.16f + i % 3 * .05f), 0xa0ff50, (int)((1 - l) * 24), 0); }
            continue; }
#endif
        // behind and below: deep; then the surface, then the front
        e_bind(-1); e_poly(31, 0, F_FLAT | F_TWO | F_BRIGHT); GFX_BEGIN = GL_QUADS; vq(0, -3, BK, rgba_(c[3], 255)); vq(W, -3, BK, rgba_(c[3], 255)); vq(W, SURF - .12f, BK, rgba_(c[2], 255)); vq(0, SURF - .12f, BK, rgba_(c[2], 255));
        e_bind(twater_); GFX_BEGIN = GL_QUADS; float u = frameno * .0009f, v = frameno * .0006f; for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, A = a + p, B = a + q; u32 f = rgba_(mix8(c[1], 0xffffff, 8), 255), b = rgba_(c[2], 255); float zf = .47f; e_vtxf(p, swell(A, 0), zf, A / 5 + u, v, f); e_vtxf(q, swell(B, 0), zf, B / 5 + u, v, f); e_vtxf(q, swell(B, 1.6f), BK, B / 5 + u, v + .8f, b); e_vtxf(p, swell(A, 1.6f), BK, A / 5 + u, v + .8f, b); }
        e_bind(-1); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, y0 = swell(a + p, 0), y1 = swell(a + q, 0), z = .48f; vq(p, -3, z, rgba_(c[3], 240)); vq(q, -3, z, rgba_(c[3], 240)); vq(q, y1, z, rgba_(c[2], 150)); vq(p, y0, z, rgba_(c[2], 150)); }
        e_bind(twater_); e_poly(30, 0, F_ADD | F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, A = a + p, B = a + q, y0 = swell(A, 0), y1 = swell(B, 0), z = .49f; u32 f = rgba_(c[1], 105), b = rgba_(c[1], 0); e_vtxf(p, -1, z, A / 6 - u, .5f + v, b); e_vtxf(q, -1, z, B / 6 - u, .5f + v, b); e_vtxf(q, y1, z, B / 6 - u, v, f); e_vtxf(p, y0, z, A / 6 - u, v, f); }
        e_bind(-1); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, A = a + p, B = a + q, y0 = swell(A, 0), y1 = swell(B, 0), z = .5f, h0 = .10f + .04f * sinf(A * 3.1f + frameno * .05f), h1 = .10f + .04f * sinf(B * 3.1f + frameno * .05f); vq(p, y0 - h0, z, rgba_(c[0], 60)); vq(q, y1 - h1, z, rgba_(c[0], 60)); vq(q, y1, z, rgba_(c[0], 245)); vq(p, y0, z, rgba_(c[0], 245)); }
    }
    e_poly(31, 0, F_FLAT);
}
// lamps, windows, screens and torches: places on the models that shine. day: whether one sees it in daylight as well
static void torch(V3 p, int i, int s) {      // a flame of four tongues with a white heart, a ball of warm light round it, and sparks that fly up. s: Q12
    int fl = (sinq(frameno * 450 + i * 7000) >> 4) + (sinq(frameno * 785 + i * 3000) >> 5); glow(8, v3(p.x, p.y, p.z + 200), mulq(F(5.6f) + fl * 3, s), 0xff7a20, 14, 0); glow(8, v3(p.x, p.y, p.z + 300), mulq(F(2.7f) + fl * 2, s), 0xffb040, 26, 0);
    for (int j = 0; j < 4; j++) { static const u32 K[4] = { 0xff6a18, 0xffa01c, 0xffd840, 0xfffce0 }; static const s16 H[4] = { 5000, 4000, 2950, 1900 }; int h = mulq(H[j] + (sinq(frameno * 550 + i * 6000 + j * 9000) >> 3) * (4 - j) / 4, s), c = 13 + (frameno / 6 + j + i) % 3; V3 q = v3(p.x + (sinq(frameno * 350 + j * 8000 + i * 3000) >> 6), p.y - mulq(F(.42f), s) + h / 2, p.z + 60 + j * 60); e_bind(tfx); e_poly(31, 0, F_FLAT); e_quad(q, h * 5 / 8, h, c % 4 * 16, c / 4 * 16, c % 4 * 16 + 16, c / 4 * 16 + 16, 0, K[j], 31, 0); }
    glow(8, v3(p.x, p.y, p.z + 400), mulq(F(1.2f) + fl, s), 0xffe890, 22, 0);
    for (int j = 0; j < 4; j++) { int l = (frameno + j * 37 + i * 29) % 128; glow(8, v3(p.x + (sinq(l * 300 + j * 9000 + i * 5000) >> 4), p.y + F(.3f) + l * 52, p.z + 200), 520 - l * 2, 0xffc850, MIN(30, 128 - l), 0); }
}
static void drawprops(void) {
    int cx = g.cam + HX, dark = night || theme == 4; e_poly(31, 0, 0);
    for (int i = 0; i < nprop; i++) {
        const int k = prop[i].m, M = PROPS[theme][k].m, s = PROPS[theme][k].s; if (ABS(prop[i].x - cx) > HX + 16 + PROPS[theme][k].w / 2 || !mdl[M] || (prop[i].x >> 4 >= lo_) != 1 || prop[i].x >> 4 >= hi_) continue;
        V3 p = v3(WX(prop[i].x) + PROPS[theme][k].x, WY(prop[i].y), PROPS[theme][k].z); Mtx w; m_yaw(&w, p, 0, s); m_scale(&w, ONE, ONE, PROPS[theme][k].flat); int wind = M == X_tree || M == X_sunflower || M == X_palm || M == X_pine || M == X_bush || M == X_tulips ? sinq(frameno * 130 + i * 5000) / (M == X_pine ? 90 : 46) : 0; w.m[3] += mulq(s, wind);
        e_model(mdl[M], mtx[M], &w, 0, 31, F_CAST);
        if (M == X_torchpost) torch(v3(p.x, p.y + mulq(F(2.62f), s), p.z + F(.35f)), i, F(.62f)); else if (dark) for (unsigned j = 0; j < sizeof LAMPS / sizeof *LAMPS; j++) if (LAMPS[j].m == M) { V3 q = v3(p.x + mulq(F(LAMPS[j].x), s), p.y + mulq(F(LAMPS[j].y), s), p.z + F(.6f)); int v = mulq(F(LAMPS[j].w), s); glow(8, q, v + (sinq(frameno * 90 + i * 4000) >> 5), LAMPS[j].c, 17, 0); glow(8, q, v * 2 / 5, LAMPS[j].c, 20, 0); }
    }
}
static void bell3(int X, int Y, int t) {      /* it swings and trembles when it has been rung, less and less */
    Mtx m; where(&m, X, Y, -F(.35f), 0, F(.95f)); if (t && t < 110) { int k = 110 - t; m.m[9] += sinq(t * 6200) * k / 110 / 26; m.m[3] += sinq(t * 6200) * k / 110 / 40; bell_.anim = 1; bell_.blend = 0; bell_.pos = MIN(t * 128 / 2, (24 << 8) - 1); lights(t < 5 ? 2 : 0); } else bell_.anim = 0, bell_.pos = 0, bell_.blend = 0;
    e_actor(&bell_, mtx[X_bell], &m, 7, 31, F_BRIGHT | F_CAST); lights(0); if (t && t < 40) for (int i = 0; i < 2; i++) { int k = t - i * 9; if (k > 0 && k < 30) dotsprite(6, X, Y - 14, F(.5f), 1600 + k * 340, 0xfff0a0, 26 - k * 26 / 30, 0); }
}
static void drawthings(int c0, int c1, int run) {
    for (int x = MAX(c0, lo_); x < MIN(c1, hi_); x++) for (int y = 0; y < ROWS; y++) {
        int b = map[x * ROWS + y], X = x * 16 + 8, Y = y * 16 + 16; if (b < B_BOX || b == B_CEND + 1) continue; Mtx m;
        switch (b) {
            case B_BOX: case B_MILK: case B_LIFE: case B_YARN: case B_TUNA: { int f = (frameno + X) % 150, k = f < 12 ? sinq(f * 1365) / 16 : 0; model(&m, X, Y, 0, 0, 0, ONE + k, 8); e_model(mdl[X_boxq], mtx[X_boxq], &m, 7, 31, F_BRIGHT | F_CAST); break; }
            case B_USED: { int k = 0; for (int j = 0; j < 4; j++) if (g.bump[j].t && g.bump[j].c == x && g.bump[j].r == y) k = g.bump[j].t; int u = k ? sinq((14 - k) * 1170) : 0, q = k > 7 ? X_boxq : X_used; where(&m, X, Y, k ? 200 : 0, k ? sinq(k * 2340) / 3 : 0, ONE + u / 8); m.m[10] += u * 5 / 8; e_model(mdl[q], mtx[q], &m, 7, 31, F_BRIGHT | F_CAST); break; }
            case B_CRATE: where(&m, X, Y, 0, 0, ONE); e_model(mdl[X_crate], mtx[X_crate], &m, 7, 31, F_BRIGHT | F_CAST); break;
            case B_CRUMB: { int j = 0; for (int k = 0; k < 6; k++) if (g.cr[k].t && g.cr[k].c == x && g.cr[k].r == y) j = g.cr[k].t & 2 ? 1 : -1; where(&m, X + j, Y - 8, 0, 0, ONE); e_model(mdl[X_crumb3], mtx[X_crumb3], &m, 7, 31, F_BRIGHT | F_CAST); break; }
            case B_FISH: thing(X_fish, WX(X), WY(Y) + F(.52f) + (sinq(frameno * 300 + x * 4000) >> 6), F(.08f), frameno * 220 + x * 1400, 5200, F_BRIGHT); break;
            case B_GOLD: { int wide = !S_(x - 1, y) && !S_(x + 1, y) && !S_(x, y - 1) && !S_(x - 1, y - 1) && !S_(x + 1, y - 1); V3 p = v3(WX(X), WY(Y) + F(wide ? .84f : .56f) + (sinq(frameno * 220) >> (wide ? 4 : 6)), F(wide ? .3f : .1f)); thing(X_gold, p.x, p.y, p.z, frameno * 220, wide ? 8800 : 5600, F_BRIGHT | F_SHINE);      /* as large as the place allows, and always clear of the floor */ glow(8, p, 13000 + (sinq(frameno * 250) >> 1), 0xffd860, 14, 0); glow(9, v3(p.x, p.y + 300, p.z + 900), 12000 + (sinq(frameno * 165) >> 1), 0xfff4c0, 15, frameno * 30); if (!(frameno & 15) && run) spark(P_STAR, X - 10 + (rnd() & 15), Y - 20 + (rnd() & 15), 0, 0, 16); break; }
            case B_SPRING: { int k = g.boing && g.spx == x && g.spy == y ? g.boing : 0, on = k > 0; coil_.anim = on; coil_.blend = 0; coil_.pos = on ? MIN(22 - k, 21) << 8 : 0; where(&m, X, Y, 0, 0, ONE); e_actor(&coil_, mtx[X_coil], &m, 7, 31, F_BRIGHT | F_CAST); break; }
            case B_BELL: bell3(X, Y, 0); break;
            case B_POST: where(&m, X, Y, -F(.45f), 0, ONE); e_model(mdl[X_post], mtx[X_post], &m, 7, 31, F_BRIGHT | F_CAST); break;
            case B_SPIKES: where(&m, X, Y, 0, 0, ONE); e_model(mdl[X_spikes], mtx[X_spikes], &m, 7, 31, F_BRIGHT | F_CAST); break;
            case B_CIN: case B_COUT: case B_CEND: { int w = g.warpt && ABS(g.X + 8 - X) < 14, k = w && g.warpt > 14 ? sinq((g.warpt - 14) * 2600) / 7 : 0; where(&m, X, Y, 0, 0, F(1.12f)); m_scale(&m, ONE + k, ONE - k, ONE + k); e_model(mdl[X_carton3], mtx[X_carton3], &m, 7, 31, F_BRIGHT | F_CAST); break; }
        }
    }
    for (Mover *q = g.mov; q < g.mov + 2; q++) if (q->t) thing(X_lift3, WX(q->x + 16), WY(q->y), 0, 0, ONE, F_BRIGHT);
}
static void drawking(int run) {                                         // every mood of his has its own movement
    static const u8 AN[] = { 2, 8, 1, 12, 2, 4, 3, 3, 5, 6 }, SP[] = { 128, 160, 170, 160, 128, 140, 100, 100, 180, 128 }; Actor *a = &king_; int m = g.kmode, an = AN[m], sp = SP[m], s = 5000, roll = 0, sx = ONE, sy = ONE, out = m == K_DIZZY && !g.khp; if (m == K_WALK && g.inv > 60) an = 10; if (m == K_WALK && g.khp < 4) sp = 256; if (m == K_LEAP && g.kv > 0) an = 11, sp = 60; if (m == K_THROW && a->anim == 3 && a->pos > 14 << 8) sp = 0; if (out && g.kmt > 34) an = 9, sp = 150;
    a_play(a, an, m == K_LAND || m == K_OUCH ? 2 : 4); if (run) a_tick(a, sp); static int ky; int want = m == K_ROAR || m == K_COME || !g.khp ? 0 : g.kd > 0 ? 6000 : -6000; ky += (want - ky) / 5;
    if (g.squash) { int k = g.squash * 130; sy -= k; sx += k * 3 / 4; } if (m == K_LEAP && g.kv < -8) sy += 500, sx -= 260; if (m == K_CROUCH) sy -= MIN(g.kmt, 13) * 70, sx += MIN(g.kmt, 13) * 40; if (m == K_DIZZY && an != 9) roll = sinq(g.kmt * 700) / 3;
    if (!(g.kinv & 4) || g.kinv > 66 || !g.khp) {
        Mtx w; where(&w, g.kx + 32, (g.ky >> 4) + 64, -F(.45f), ky, s); if (roll) { Mtx o = w; int c = cosq(roll), n = sinq(roll); for (int i = 0; i < 9; i += 3) w.m[i] = mulq(o.m[i], c) - mulq(o.m[i + 1], n), w.m[i + 1] = mulq(o.m[i], n) + mulq(o.m[i + 1], c); } if (sy != ONE || sx != ONE) m_scale(&w, sx, sy, sx);
        lights(g.kinv > 74 ? 2 : g.khp && g.khp < 5 && frameno & 8 ? 3 : 0); e_actor(a, mtx[X_king], &w, 22, 31, F_BRIGHT | F_CAST); if (m == K_DIZZY || m == K_OUCH) e_part(a->m, m == K_OUCH ? 1 : an == 9 ? 1 : 2 + (frameno / 7 & 1)); lights(0);
    }
    if (m == K_OUCH || m == K_DIZZY) for (int j = 0; j < 5; j++) { int o = frameno * 520 + j * 6554, low = an == 9 ? MIN(g.kmt - 34, 30) : 0; dotsprite(0, g.kx + 32 + (cosq(o) * 27 >> 12), (g.ky >> 4) - 6 + low + (sinq(o) * 6 >> 12), sinq(o) * 5 / 2, 2300, j & 1 ? 0xffd030 : 0xfff090, 31, o); }
    if (m == K_ROAR && g.kmt > 6 && g.kmt < 40) { int k = (g.kmt - 6) % 17; dotsprite(6, g.kx + 32, (g.ky >> 4) + 20, 3500, 3000 + k * 1100, 0xffffff, 26 - k, 0); }
}
static void weather(void) {      // each place has something in its air: snow, petals, fireflies, sparks from the torches, spray, dust in the sun
    int W = view_w + 40;
    if (theme == 5) for (int i = 0; i < 60; i++) { int d = 14 + i % 4 * 4, y = ((frameno * (3 + i % 3) / 6 + i * 53) % 220) - 14, x = (((i * 97 - g.cam * FAR_ / d / 2 + (sinq(frameno * 90 + i * 2700) >> 8)) % W) + W) % W - 20; V3 p = screen_(x, y, d); sprite(8, p, SIZE(3 + i % 3, FAR_), 0xffffff, 26, 0); }
    if ((theme == 1 && night) || theme == 4) for (int i = 0; i < 16; i++) { int per = W + 100, X = i * 131 % per, x = ((X - g.cam * 9 / 10 + (sinq(frameno * 50 + i * 4000) >> 7)) % per + per) % per - 50, y = 30 + i * 37 % 130 + (sinq(frameno * 70 + i * 7000) >> 8); int al = 12 + (sinq(frameno * 260 + i * 5000) >> 8); if (al < 2) continue; glow(8, screen_(x, y, 23), theme == 4 ? 700 : 1500, theme == 4 ? 0xffc890 : 0xd8ff70, MIN(al, 28), 0); }
    if (theme == 1 && !night) for (int i = 0; i < 14; i++) { int d = 15 + i % 3 * 5, y = ((frameno * (2 + i % 2) / 7 + i * 71) % 220) - 14, x = (((i * 113 - frameno / 3 - g.cam * FAR_ / d / 2 + (sinq(frameno * 60 + i * 5200) >> 7)) % W) + W) % W - 20; static const u32 P[4] = { 0xffb0d0, 0xffffff, 0xffc8dc, 0xffe880 }; e_poly(31, 0, F_FLAT); e_bind(tfx); int s = SIZE(5, FAR_), q = 3; e_quad(screen_(x, y, d), s, s * (5 + (sinq(frameno * 300 + i * 4000) >> 10)) / 9, q % 4 * 16, q / 4 * 16, q % 4 * 16 + 16, q / 4 * 16 + 16, frameno * (90 + i * 11) + i * 3000, P[i % 4], 30, 0); }
    if (theme == 0 || (theme == 2 && !night)) for (int i = 0; i < 18; i++) { int x = (((i * 89 - g.cam * 4 / 5 + (sinq(frameno * 30 + i * 3500) >> 7)) % W) + W) % W - 20, y = (i * 47 + (sinq(frameno * 40 + i * 6100) >> 7)) % 170 + 8, al = 9 + (sinq(frameno * 120 + i * 5000) >> 9); if (al > 1) glow(8, screen_(x, y, 18), 420 + i % 3 * 160, 0xffe8b0, al, 0); }
}
// the picture goes closer to the cat while he sees stars, and while he dances
static float zoom_; static int zx_, zy_, intro_;
static void closer(void) {
    int on = g.dead ? dead_ > 6 && !pit_ : g.won > (stage == BOSS ? 10 : 50); if (intro_) zoom_ = .30f; else if (on) zoom_ += (1 - zoom_) * .045f * e_rate; else zoom_ = 0; if (zoom_ < .004f) return;
    float q = zoom_ * (g.dead ? 1.15f : .85f), Z = 1 + q, X = (WX(g.X + 8) - cam.eye.x) / (4096 * 6.f * e_wide / 4096), Y = (WY(g.Y + 2 + (g.dead ? fall_ : 0)) - cam.eye.y) / (4096 * 6.f) - cam.shifty / 4096.f; float k = zoom_; cam.shiftx = F(Z * X - X * (1 - k * .75f)); cam.shifty = F(Z * (Y + cam.shifty / 4096.f) - Y * (1 - k * .75f)); cam.tanv = F(6.f / FAR_ / Z); if (intro_) cam.shifty += F(.22f);
}
static void drawworld(int run) {
#ifdef BOXCHECK
    return;
#endif

    int cx = g.cam + HX, cy = g.camy + 96, sh = g.shake ? (g.tick & 1 ? g.shake : -g.shake) * 10 : 0; tilted = 0;
#ifdef MODERN
    e_lift = .30f;      /* the night falls on him and on all of them as well */
#endif
    flatcam(cx, cy, sh); closer(); e_begin(); e_tint(night ? NIGHT[theme] : 0xffffff); daylight(stage == BOSS ? 6 : theme, night); lights(0); e_gloss(.34f); { float s = zoom_ > .1f ? 9 : view_w / 32.f + 3; e_sun(.417f, -.745f, MODERN_ ? -.522f : .26f, v3(zoom_ > .1f ? WX(g.X + 8) : cam.eye.x, zoom_ > .1f ? WY(g.Y) : cam.eye.y - UPEYE, -ONE), s, night || theme == 4 ? .42f : .66f); }
#ifdef DELUXE
    skies(stage == BOSS ? 6 : theme, (g.X + 8) / 16.f, 15 - g.Y / 16.f); if (theme == 1 && stage != BOSS) e_lawn(0, NOLIGHT, tgr[L_TOP], 1, 1, 1, .9f, 0, 0, 0);
#endif
    behind(); e_poly(31, 0, F_FLAT);
    if (stage == BOSS) { tilted = 1; m_euler(&tiltm, v3(8 * ONE, ONE, 0), 0, 0, -(g.tilt / 2), ONE); }
    int c0 = (g.cam >> 4) - 2, c1 = (g.cam >> 4) + view_w / 16 + 3; if (stage == BOSS) c0 = -10, c1 = 27; drawground(c0, c1); if (stage != BOSS) drawprops(); drawthings(c0, c1, run); if (bellx) { if (stage != BOSS && bellx >= c0 && bellx < c1) bell3(bellx * 16 + 8, 224, MAX(1, bellt)); if (run && bellt < 999) bellt += e_rate; }
    if (stage == BOSS && g.kmode != K_OFF) drawking(run);
    for (int i = 0; i < NE; i++) if (g.ent[i].t) drawfoe(i, run);
    drawcat(dead_); if (stage != BOSS) water(c0, c1); weather();
    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) {
        int x = (b->x >> 4) + 4, y = (b->y >> 4) + 4, L = b->life, k = b->max, z = F(.55f); int al = L < 8 ? L * 4 - 1 : 31;
        if (b->t == P_DUST) dotsprite(1, x, y, z, 1100 + (k - L) * 130, 0xffffff, MIN(al, 22), (int)(b - bit) * 5000); else if (b->t == P_STAR) dotsprite(0, x, y, z, 900 + MIN(L, k - L) * 220, 0xffe858, 31, L * 900); else if (b->t == P_SHARD && (b->of == B_CRUMB || b->of == B_CRATE)) { int i = (int)(b - bit); Mtx m; model(&m, x, y + 6, F(.95f), L * (700 + i % 5 * 160) + i * 5000, L * (i & 1 ? 1500 : -1200) + i * 3000, 1250 + i % 3 * 260, 6); m_scale(&m, ONE, ONE + i % 2 * 2400, 2600 + i % 4 * 500); e_model(mdl[X_crumb3], mtx[X_crumb3], &m, 7, 31, F_BRIGHT | F_CAST); } else if (b->t == P_SHARD) dotsprite(2, x, y, F(.95f), 2000, SH[theme], 31, L * 1700); else if (b->t == P_DROP) dotsprite(3, x, y, z, 1900, 0xa0d8ff, 31, 0); else if (b->t == P_ZED) dotsprite(4, x, y, z, 1800 + (k - L) * 20, 0xffffff, al, 0);
        else if (b->t == P_NUM) { char s[8]; sprintf(s, "%d", b->vx * 10); hud_text((b->x >> 4) - g.cam - 2 + (ui_w - view_w) / 2, (b->y >> 4) - g.camy, s, 9, b->vx >= 50 ? 0xffd848 : 0xffffff, LEFT); }
    }
}
// ------------------------------------------------------------------ while something loads: Shaggy already runs through the place he goes to, after a golden fish, and hops over whatever comes his way; its name hops along
static int ln_, lfull_, lat_, lon_, lgo_, ltip; static const char *lname_; static u32 ltick;
extern const char *const NM[13];
static const char *const TIPS[] = { "SLIDE YOUR THUMB FAR OUT TO RUN. RUNNING JUMPS GO FURTHER.", "THREE JUMPS IN A ROW WHILE YOU RUN: THE THIRD IS THE HIGHEST.", "JUMP AT A WALL AND JUMP AGAIN: A WALL JUMP.", "DOWN IN THE AIR: A POUNCE. IT BREAKS CRATES.", "SOME CARTONS LEAD SOMEWHERE. STAND ON ONE AND PULL DOWN.", "THREE GOLDEN FISH ARE HIDDEN IN EVERY STAGE.", "HOLD THE JUMP ON A COIL TO FLY HIGHER.", "TOUCH THE BUBBLE: YOUR SPARE ITEM DROPS.", "WITH THE YARN YOU CAN THROW. THE PAW BUTTON DOES IT.", "A DOG THAT WAS HIT GETS UP AGAIN, AND HE IS ANGRY.", "50 FISH ARE ONE MORE LIFE." };
static int mown; static int LUP = -1000; static void closecam(void) {      // LUP: how far up all of it lies on the screen
    cam.eye = v3(0, F(1.55f), F(7)); cam.yaw = 0; cam.pitch = 0; cam.tanv = F(.42f); cam.shiftx = 0; cam.shifty = LUP; cam.near = 700; cam.far = 130 * ONE; e_begin(); e_tint(night ? NIGHT[theme] : 0xffffff); }
static void strip_(int l, float x, float y0, float z, float per) { e_poly(31, 0, F_BACK); row_(l, x, y0, z, per); }
static void country(float s) {      // the place, seen from close by, s blocks further on
    closecam(); Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); lights(0); daylight(stage == BOSS ? 6 : theme, night); e_gloss(.34f); e_sun(.417f, -.745f, MODERN_ ? -.522f : .26f, v3(0, ONE, 0), 6, night || theme == 4 ? .42f : .66f);
#ifdef MODERN
    e_dof[1] = 0;
#ifdef DELUXE
    skies(stage == BOSS ? 6 : theme, 0, 0);
#endif
    if (f3.t >= 0) { if (!SKYLESS && stage != BOSS && SKY[theme][night][0].c) { e_poly(31, 0, F_BACK); e_bind(tsky_); float per = 150, ex = s * .05f + frameno * .002f; for (int i = -1; i < 2; i++) e_quad(v3(F(i * per - fmodf(ex, per)), F(per / 4 - 9), F(-120)), F(per), F(per / 2), 0, 0, 512, 256, 0, 0xffffff, 31, 0); }
        far_draw(-s - (stage == BOSS ? 48 : theme == 0 ? 30 : 0), -1.32f, -6.2f); e_fog(0, 0, 0, 0); m_yaw(&m, v3(0, 0, 0), 0, ONE); } else
#endif
    if (stage == BOSS) { e_poly(31, 0, F_BACK); e_bind(thall); for (int i = -1; i < 2; i++) e_quad(v3(F(i * 29 - fmodf(s * .3f, 29)), F(4.9f), F(-9)), F(29), F(14.5f), 0, 0, 512, 256, 0, 0xffffff, 31, 0); }
    else {
#ifdef MODERN
        if (SKY[theme][night][0].c) { e_poly(31, 0, F_BACK); e_bind(tsky_); float per = 76, ex = s * .12f + frameno * .002f; for (int i = -1; i < 2; i++) e_quad(v3(F(i * per - fmodf(ex, per)), F(per / 4 - 5.5f), F(-62)), F(per), F(per / 2), 0, 0, 512, 256, 0, 0xffffff, 31, 0); }
#else
        if (SKY[theme][night][0].c) { Mtx k; m_yaw(&k, v3(0, F(1.55f), F(7) - 100 * ONE), 0, ONE); k.m[0] = 3 * ONE; k.m[4] = 8400; k.m[10] += 5 * ONE; e_poly(31, 0, F_BACK | F_FLAT | F_TWO); sky_(&k);
            e_poly(31, 0, F_BACK); e_bind(torb + (night ? 2 : theme == 2 ? 1 : 0)); e_quad(v3(F(22), F(19), F(-60)), F(15), F(15), 0, 0, 64, 64, 0, 0xffffff, 31, 0); e_bind(tcloud + (night ? 2 : theme == 2 ? 1 : 0)); for (int k_ = 0; k_ < 5; k_++) e_quad(v3(F(-55 + fmodf(k_ * 25.f + 1000 - s * .3f + frameno * .004f, 125)), F(21.f - k_ * 7 % 5 * 1.8f), F(-58.f)), F(21), F(6.9f), 0, k_ % 3 * 168, 512, k_ % 3 * 168 + 168, 0, 0xffffff, 31, 0); }
#endif
        strip_(0, -28 - s * .45f, 25.5f, 48, 74); strip_(1, -20 - s * .62f, 16.6f, 24, 46); strip_(2, -10 - s * .8f, 11.6f, 11, 30);
    }
    float a = fmodf(s, 4), W = 3 + 8 * e_wide / 4096.f; u32 c = 0xffffffff; e_world(&m); e_bind(tgr[L_TOP]); e_poly(31, 0, F_FLAT | F_TWO | F_CATCH); GFX_BEGIN = GL_QUADS; for (int x = (int)(-W / 4) - 1; x < W / 4 + 1; x++) for (int z = -3; z < 1; z++) { float X = x * 4 - a, Z = z * 4 + 1.5f; u32 q = z < -1 ? rgba_(0xc8c8d8, 255) : c; e_vtxf(X, 0, Z + 4, 0, 0, c); e_vtxf(X + 4, 0, Z + 4, 1, 0, c); e_vtxf(X + 4, 0, Z, 1, 1, q); e_vtxf(X, 0, Z, 0, 1, q); }
#ifdef DELUXE
    if (theme == 1 && stage != BOSS) for (int k = (int)floorf((s - W - 2) / 64); k * 64 < s + W + 2; k++) e_lawn(2, NOLIGHT, tgr[L_TOP], 1, 1, 1, .8f, k * 64 - s, 0, 0);
#elif defined MODERN
    if (theme == 1 && stage != BOSS) { e_bind(tgr[L_LIP]); e_poly(31, 0, F_FLAT | F_TWO | F_CATCH); GFX_BEGIN = GL_QUADS; int b0 = (int)floorf(s) - (int)W - 2, n = 2 * (int)W + 5; for (int i = 38; i >= 0; i--) for (int x = 0; x < n; x++) {      // the meadow of the stages
        int q = (b0 + x) & 63, q1 = (q + 1) & 63; float X = b0 + x - s, zz = 5.0f - i * .34f - (i > 20 ? (i - 20) * .16f : 0), o = HN(i, 7) * 3, h0 = .26f + .17f * HN(q, i), h1 = .26f + .17f * HN(q1, i), d0 = i ? (HN(q, i + 40) - .5f) * .34f : 0, d1 = i ? (HN(q1, i + 40) - .5f) * .34f : 0, a0 = q / 4.f + o, a1 = a0 + .25f; if (i > 9 && i < 13) h0 *= .7f, h1 *= .7f; if (mown && zz > .9f) { float e = fabsf(X + .5f) + (HN(q, i + 90) - .5f) * .8f, k = e < 1.2f ? .62f : e < 2.6f ? .62f + (e - 1.2f) * .27f : 1; h0 *= k, h1 *= k; }      /* where he dances the grass is a little shorter */
        e_vtxf(X, -.03f, zz + d0, a0, .76f, c); e_vtxf(X + 1, -.03f, zz + d1, a1, .76f, c); e_vtxf(X + 1, h1, zz + d1, a1, 1, c); e_vtxf(X, h0, zz + d0, a0, 1, c); } }
#else
    e_bind(tgr[L_FILL]); e_poly(31, 0, F_FLAT | F_CATCH); GFX_BEGIN = GL_QUADS; for (int x = (int)(-W / 4) - 1; x < W / 4 + 1; x++) { float X = x * 4 - a, z = 1.5f; e_vtxf(X, -4, z, 0, 0, c); e_vtxf(X + 4, -4, z, 1, 0, c); e_vtxf(X + 4, 0, z, 1, 1, c); e_vtxf(X, 0, z, 0, 1, c); }
    e_bind(tgr[L_LIP]); e_poly(31, 0, F_FLAT | F_TWO | F_CATCH); GFX_BEGIN = GL_QUADS; for (int x = (int)(-W / 4) - 1; x < W / 4 + 1; x++) { float X = x * 4 - a, z = 1.54f; e_vtxf(X, -1.5f, z, 0, 0, c); e_vtxf(X + 4, -1.5f, z, 1, 0, c); e_vtxf(X + 4, .5f, z, 1, 1, c); e_vtxf(X, .5f, z, 0, 1, c); }
#endif
    e_poly(31, 0, F_FLAT);
}
static void blob(V3 p, float w, float d, int al) { al = MIN(255, al * 8 / 5); w *= 1.15f; d *= 1.15f; e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, p, 0, ONE); e_world(&m); GFX_BEGIN = GL_QUADS; u32 c = (u32)al << 24 | 0x301008; e_vtxf(-w, .02f, d, .26f, .51f, c); e_vtxf(w, .02f, d, .49f, .51f, c); e_vtxf(w, .02f, -d, .49f, .74f, c); e_vtxf(-w, .02f, -d, .26f, .74f, c); e_poly(31, 0, F_FLAT); }
static int lines(float w, const char *s, float z) { char l[80] = "", b[80]; int n = 1; for (;;) { int k = 0; while (s[k] && s[k] != ' ') k++; snprintf(b, sizeof b, "%s%s%.*s", l, l[0] ? " " : "", k, s); if (hud_width(b, z) > w) n++, snprintf(l, sizeof l, "%.*s", k, s); else snprintf(l, sizeof l, "%s", b); if (!s[k]) return n; s += k + 1; } }
static void wrapped(float x, float y, float w, const char *s, float z, u32 col) { char l[80], b[80]; int n = 0; l[0] = 0; for (;;) { int k = 0; while (s[k] && s[k] != ' ') k++; snprintf(b, sizeof b, "%s%s%.*s", l, l[0] ? " " : "", k, s); if (hud_width(b, z) > w) { hud_text(x, y + n++ * z * 1.55f, l, z, col, MID); snprintf(l, sizeof l, "%.*s", k, s); } else snprintf(l, sizeof l, "%s", b); if (!s[k]) break; s += k + 1; } hud_text(x, y + n * z * 1.55f, l, z, col, MID); }
static Actor lc_; static void loading(void) {
    static int last; if (!lon_ || (int)(e_vbl() - last) < 1) return; int dv = CLAMP(e_vbl() - last, 1, 3); last = e_vbl(); int r = e_rate; ltick += dv; frameno += dv; float s = ltick * .115f; hud_begin(); country(s); Mtx m; if (!lc_.m) lc_.m = mcat, lc_.anim = 2;
    // a crate, a coil and a ball of yarn take turns; they stand on the road
    static const u8 K[3] = { X_crate, X_coil, X_yarn }; int j = ltick % 88, n = ltick / 88, up = j > 18 && j < 70 ? sinq((j - 18) * 16384 / 52) : 0; for (int i = -2; i < 3; i++) { float x = -1.0f + (44 - j + i * 88) * .115f; if (x < -12 || x > 12) continue; int k = K[(n + i + 3) % 3]; if (!mdl[k]) continue; blob(v3(F(x), 0, 0), .7f, .45f, 80); if (k == X_coil) { static Actor q; q.m = mdl[k]; m_yaw(&m, v3(F(x), 0, 0), 0, 3000); e_actor(&q, mtx[k], &m, 0, 31, F_CAST); } else { m_euler(&m, v3(F(x), k == X_yarn ? 1500 : 0, 0), 0, k == X_yarn ? 0 : 2000, 0, k == X_yarn ? 3400 : 3000); e_model(mdl[k], mtx[k], &m, 0, 31, F_CAST); } }
    int flip = up && n % 3 == 1; e_rate = dv; a_play(&lc_, up ? flip ? 5 : j < 44 ? 3 : 4 : 2, 4); a_tick(&lc_, 190); m_yaw(&m, v3(-F(1.0f), up * 9 / 10, 0), 8192, 3300); blob(v3(-F(1), 0, 0), .55f, .36f, 110 - up / 60); e_actor(&lc_, tcat, &m, 20, 31, F_CAST); e_part(mcat, up ? 4 : 1); e_part(mcat, 6); e_rate = r;
    m_euler(&m, v3(F(1.9f) + sinq(ltick * 85 + 6000) / 3, F(.95f) + sinq(ltick * 230) / 5, 0), sinq(ltick * 230 + 8000) / 6, 8192 + sinq(ltick * 1100) / 9, 0, 9000); if (mdl[X_gold]) { put_(X_gold, &m, 0); glow(8, v3(m.m[9], m.m[10] + 600, m.m[11]), 9000, 0xffd860, 14, 0); }
    if (!up) for (int i = 0; i < 7; i++) { int a = (ltick + i * 6) % 42; V3 p = v3(-F(1.6f) - a * 230, 300 + a * 26, F(.2f)); sprite(1, p, 1400 + a * 70, 0xffffff, MAX(0, 20 - a / 2), a * 300); }
    for (int i = 0; i < 4; i++) { int a = (ltick + i * 9) % 36; sprite(0, v3(m.m[9] - 1200 - a * 200, m.m[10] + 500 + (sinq(i * 9000 + a * 500) >> 3), 0), 1100 - a * 26, 0xffe868, 31, a * 900); }
#ifdef BOXCHECK
    ltip++; lname_ = NM[ltip % 13];
#endif
    hud_word(ui_w / 2, 18, lname_, 20, 0xffd848, ltick); { float w = MIN(ui_w - 60, 260); hud_plate(ui_w / 2 - w / 2 - 8, 148, w + 16, 38, 9, 0x101838, 160); const char *tp = keyed(TIPS[ltip % (sizeof TIPS / sizeof *TIPS)]); int nl = lines(w, tp, 8.5f); wrapped(ui_w / 2, nl > 2 ? 151 : nl > 1 ? 154 : 162, w, tp, nl > 2 ? 7 : 8.5f, 0xffffff); static float z; float f = lfull_ ? MIN(1.f, lat_ / (float)lfull_) : 0; z = lat_ < 2 ? 0 : z + (f - z) * .2f; for (int i = 0; i < 10; i++) { int on = i < z * 10; hud_icon(on ? 1 : 10, ui_w / 2 - 67 + i * 15, 137 - (on && i + 1 >= z * 10 ? 3 : 0), 14, 0); } }
    e_end(); e_vsync(1);
}
static int tx_(const char *n, int rep) { lat_++; return e_tex(n, rep); }
#define NAME(...) (snprintf(b, sizeof b, __VA_ARGS__), b)
static void load0(int n, const char *name, int files) {      // everything of the last place goes; what the little show needs comes first, then it begins
    char b[24]; e_begin(); hud_begin(); ui_ctrl = 0; fade(-16); e_vsync(1); e_begin(); e_texreset(mark0); freeground(); drop(); ln_ = n; lname_ = name; lat_ = 0; lfull_ = files; if (!ltip) ltip = 1 + e_vbl() % 7; ltip++;
    int q = n == BOSS ? 6 : theme; stage = n == BOSS ? BOSS : MAX(0, n); 
#ifdef MODERN
    far_free(); tcloud = -1; far_load(n < 0 ? 1 : q);
#else
    if (n == BOSS) thall = tx_("hall.tx", 0); else { static const char *const LN[3] = { "far", "mid", "near" }; for (int i = 0; i < 3; i++) tlay[i] = tx_(NAME("%s%d%d.tx", LN[i], theme, night), 1); }
#endif
    tgr[L_FILL] = tx_(NAME("fill%d.tx", q), 3); tgr[L_TOP] = tx_(NAME("top%d.tx", q), 3); tgr[L_LIP] = tx_(NAME("lip%d.tx", q), 1); torb = tx_("sun.tx", 0); tx_("sunl.tx", 0); tx_("moon.tx", 0); 
#ifdef MODERN
    if (n != BOSS && theme != 4) tsky_ = tx_(night ? "sky1.tx" : NAME("sky%d0.tx", theme ? theme : 1), 1);
#else
    tcloud = tx_("clouds.tx", 0); tx_("cloudl.tx", 0); tx_("cloudn.tx", 0);
#endif
    fade(0); lon_ = 1; lgo_ = e_vbl(); e_busy = loading; loading();
}
#ifndef SHOWN
#define SHOWN 100      // the little show takes at least that long
#endif
static void load1(void) { lat_ = lfull_; while (e_vbl() - lgo_ < SHOWN) { loading(); } e_busy = 0; for (int i = 0; i < 17; i++) { fade(-i); loading(); } lon_ = 0; fade(-16); hud_begin(); e_begin(); }
const char *const NM[13] = { "HOUSE 1", "HOUSE 2", "GARDEN 1", "GARDEN 2", "ROOFTOPS 1", "ROOFTOPS 2", "HARBOR 1", "HARBOR 2", "SNOWY HILL 1", "SNOWY HILL 2", "CELLAR 1", "CELLAR 2", "THE RAT KING" };
static void stuff(int n, const char *name) {      // everything a stage shows
    load_stage(n); night = n < BOSS && n & 1; scenery(); u8 want[NMDL] = { 0 }; int c = 0;
#ifdef MODERN
    { int q = n == BOSS ? 6 : theme; for (int i = 0; i < FAR3[q].ni; i++) want[FAR3[q].i[i].m] = 1; }
#endif
    for (int i = 0; i < nprop; i++) want[PROPS[theme][prop[i].m].m] = 1; for (const unsigned char *q = STAGES[n].foes; q[2] != 255; q += 4) if (q[2] && q[2] < 10) want[X_mouse + q[2] - 1] = 1; if (n == BOSS) want[X_king] = 1; else { for (int i = 0; i < FARS[theme].n; i++) want[FARS[theme].l[i].m] = 1; if (theme == 3) want[X_boat] = want[X_whale] = 1; if ((theme == 1 || theme == 2) && !night) want[X_balloon] = 1; } for (int i = 0; i < NMDL; i++) c += want[i] && !mdl[i];
    load0(n, name, c + 15); char b[24]; int q = n == BOSS ? 6 : theme; tgr[L_BRICK] = tx_(NAME("brick%d.tx", q), 3); tgr[L_PLANK] = tx_(NAME("plank%d.tx", q), 1); twater_ = tx_("wave.tx", 3); for (int i = 0; i < NMDL; i++) if (want[i] && !mdl[i]) lat_++, need_(i); king_.m = mdl[X_king]; if (mdl[X_whale]) whale_.m = mdl[X_whale]; load1();
}
// ------------------------------------------------------------------ counters
static void goldrow(int bits, float x, float y, float z, float step_) { for (int i = 0; i < 3; i++) hud_icon(bits >> i & 1 ? 1 : 10, x + i * step_, y, z, 0); }
static u32 dbgk; static int counters(void) {      // 1: the pause button was touched
    if (dbg_on) { static const char *const T[2][3] = { { "FLY", "NEXT STAGE", "STAGE BEFORE" }, { "STOP FLYING", "NEXT THING", "PUT IT DOWN" } }; static const u32 K[2][3] = { { DK_UP | DK_A, DK_DOWN | DK_B, DK_UP | DK_B }, { DK_UP | DK_A, DK_A, DK_B } };      // debug mode: buttons for the thumb, they stand for two keys at once
        const char *h; for (int i = 0; i < 3; i++) if ((h = dbg_hint(i)) && pad_real && !DESK_) hud_text(ui_w / 2, 76 + i * 13, h, 9, 0xffffff, MID); for (int i = 0; i < 3; i++) if (hud_button(ui_l + 3, 55 + i * 17, ui_w < 300 ? 66 : 82, 15, T[dbg_fly][i], ui_w < 300 ? 5.6f : 6.6f, 0, dbg_fly && !i ? 0xc86030 : 0x3c68c8)) dbgk = K[dbg_fly][i];
#ifdef DELUXE
        for (int i = 0; i < 3; i++) { char q[2] = { '1' + i, 0 }; hud_plate(ui_l + 87, 56.5f + i * 17, 12, 12, 6, 0x101838, 170); hud_text(ui_l + 93, 59.5f + i * 17, q, 6.5f, 0xffd848, MID); } int q = p_number(); if (q) dbgk = K[dbg_fly][q - 1];
#endif
    }
    if (dbg_fly) { char a[24], b[24]; dbg_text(a, b); hud_text(ui_w / 2, 42, a, 11, 0xffd848, MID); hud_text(ui_w / 2, 57, b, 9, 0xffffff, MID); }
    char b[24]; float l = ui_l, r = ui_r, m = ui_w / 2; hud_icon(5, l + 10, 12, 19, 0); sprintf(b, "X%02d", lives); float x = hud_text(l + 20, 7, b, 10, 0xffffff, LEFT) + 13; hud_icon(0, x, 12, 18, 0); sprintf(b, "X%02d", fishes); hud_text(x + 9, 7, b, 10, 0xffffff, LEFT);
    int nar = ui_w < 300; float hs = nar ? 13 : 21; if (nar) m = (x + 9 + hud_width("X000", 10) + r - 28 - hud_width("000", 10) - 18) / 2;
    for (int i = 0; i < 3; i++) hud_icon(i < g.hearts ? 6 : 7, m - hs + i * hs, 12, (nar ? 13 : 19) + (g.hearts == 1 && !i ? sinq(frameno * 700) / 2048.f : 0), 0); if (stage != BOSS) goldrow(gold, m - 17, 29, 14, 17);
    if (stage == BOSS && g.khp > 0) for (int i = 0; i < 8; i++) hud_icon(i < g.khp ? 6 : 7, m - 52.5f + i * 15, 181, 14, 0);
    static int shown; shown += (score * 10 - shown + 7 * (score * 10 > shown)) / 8; if (shown > score * 10 || score == 0) shown = score * 10; if ((u32)score > sv.best) sv.best = score; int hot = tapped && tapx > r - 27 && tapy < 27; hud_plate(r - 22, 2, 21, 21, 10.5f, 0x203878, 150); hud_plate(r - 15, 7.5f, 3, 10, 1.2f, 0xffffff, 235); hud_plate(r - 10, 7.5f, 3, 10, 1.2f, 0xffffff, 235);
    sprintf(b, "%03d", g.timer); u32 tc = g.timer < 60 ? frameno & 16 ? 0xff5050 : 0xffffff : 0xffffff; float w = hud_width(b, 10); hud_text(r - 28, 7, b, 10, tc, RIGHT_); hud_icon(8, r - 28 - w - 9, 12, 16, 0); sprintf(b, "%06d", shown); hud_text(r - 2, 27, b, 8, 0xffe890, RIGHT_);
    if (g.item) { float bx = l + 17, by = 40, z = 1 + sinq(frameno * 260) / 90000.f; hud_plate(bx - 14 * z, by - 14 * z, 28 * z, 28 * z, 14, 0xffffff, 90); hud_plate(bx - 12.6f * z, by - 12.6f * z, 25.2f * z, 25.2f * z, 13, 0x60b0ff, 110); hud_icon(g.item == E_MILK ? 2 : g.item == E_YARN ? 3 : 4, bx, by, 19 * z, 0); hud_plate(bx - 7, by - 10, 6, 3.4f, 1.7f, 0xffffff, 170); }
    return hot;
}
static void restart(void) { begin(); memset(fyaw, 0, sizeof fyaw); a_reset(&cat_, 1); cat_.m = mcat; a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(foe_, NE); yaw = 6900; fall_ = pit_ = 0; area(); was_ = e_vbl(); }
static int pausemenu(void) {
    int k = 0, in = 0, ctrl = ui_ctrl; sfx(S_COUNT); snd_volume(300); static const char *const O[3] = { "PLAY ON", "TRY AGAIN", "TO THE MAP" }; ui_ctrl = 0;
    for (int go = 0; !go;) {
        e_input(); pace_(); if (down & KEY_DOWN && k < 2) k++, sfx(S_COUNT); if (down & KEY_UP && k) k--, sfx(S_COUNT); if (down & (KEY_START | KEY_B | DK_BACK)) k = 0, go = !shut_(); if (down & KEY_A) go = !shut_(); if (in < 8) in++;
        hud_begin(); drawworld(0); float x = ui_w / 2, w = 150, dy = (8 - in) * (8 - in) * 1.2f; hud_plate(0, 0, ui_w, 192, 1, 0x101838, 12 * in); hud_word(x, 26 - dy, "PAUSE", 24, 0xffd848, frameno); for (int i = 0; i < 3; i++) if (hud_button(x - w / 2, 66 + i * 34 + dy, w, 28, O[i], 12, i == k, 0x3c68c8)) k = i, go = 1; goldrow(gold, DESK_ ? ui_r - 62 : x - 24, (DESK_ ? 181 : 176) + dy, 20, 24); if (desk_menu(174 + dy, 0) && tapped) go = 0; picture();
    }
    ui_ctrl = ctrl; snd_volume(1024); sfx(S_POWER); was_ = e_vbl(); return k;
}
static int play(int n) {                                                   // 1 won, 0 back to the map, -1 no lives left
    gold = sv.gold[n]; g.check = 0; stuff(n, NM[n]); restart(); music(n == BOSS ? M_BOSS : theme + 1); g.item = 0; int fd = 0, dt = 0, res = 9, open = 1, stop = 0; chn = 0; dead_ = 0; ui_ctrl = 1;
    while (res == 9) {
        e_input(); keys = held | (ui_run ? KEY_Y : 0); if (dbgk) keys = dbgk, down |= dbgk & (DK_A | DK_B), dbgk = 0; int tapbub = tapped && g.item && tapx < ui_l + 36 && tapy > 24 && tapy < 58; if (tapbub || (down & (KEY_L | KEY_R | KEY_SELECT) && pad_real)) drop_item();
        if ((down & (KEY_START | DK_BACK) || stop) && !g.dead && !g.won && !g.warpt) { int k = pausemenu(); if (k == 2) { res = 0; break; } if (k == 1) { g.dead = 1; lives++; } down = 0; } stop = 0; down &= 0xfff;
        if (dbg_hook) { int c = dbg_hook; dbg_hook = 0; if (c == 99) g.won = 1; else if (c == 98) g.power = 1; else if (c == 97) g.mega = 540; else if (c == 96) g.khp = 1; else if (c == 95) g.khp = 0, g.kmode = K_DIZZY, g.kmt = 0; else if (c == 94) g.dead = 1; else if (c == 92) g.dead = 2; else if (c == 93) lives = 0; else if (c == 91) g.item = E_YARN; else if (c >= 1000) { g.X = (c - 1000) * 16; g.px = g.X << 4; g.py = 40 << 4; g.cam = -9999; g.next = 0; g.inv = 90; const unsigned char *q = STAGES[n].foes; while (q[g.next * 4 + 2] != 255 && (q[g.next * 4] | (q[g.next * 4 + 3] & 1) << 8) < c - 1000) g.next++; } }
        pace_(); int steps = e_rate; for (int i = 0; i < steps && res == 9; i++) {
            if (i) down = 0; int hid = g.hidden;
            if (!g.dead) { int hp = g.hearts; step(); if (dbg_skip) { res = 0; break; } if (g.hearts < hp) p_buzz(60); if (chn) blocks_changed(); if (g.hidden != hid) area(); if (g.dead) { music(M_NONE); sfx(S_HURT); p_buzz(180); dt = 0; } }
            else if (++dt > KO_ + 2) { if (!dbg_on && --lives < 0) { res = -1; break; } int it = g.item, ck = g.check; load_stage(n); g.item = it; g.check = ck; dt = 0; open = 1; restart(); music(n == BOSS ? M_BOSS : theme + 1); }
            else { for (Bit *b = bit; b < bit + NB; b++) if (b->life) b->life--, b->x += b->t == P_NUM || b->t == P_RING ? 0 : b->vx, b->y += b->vy; if (g.shake) g.shake--; if (dead_ && dt < dead_ - 4 && pit_) dt = dead_; }
            if (open < 48) open++; if (g.dead && dt == 24) sfx(S_MEOW); if (g.warpt) fd = g.warpt < 34 ? -MAX(0, g.warpt - 17) : -16; else if (g.won > (stage == BOSS ? 200 : 190)) fd -= 1; else if (fd < 0) fd += 1; if (fd < -16 && !g.warpt) res = 1;
        }
        dead_ = g.dead ? MAX(dt, 1) : 0; irx = CLAMP(g.X + 8, g.cam + 20, g.cam + view_w - 20); iry = CLAMP(g.Y + 4 + (g.dead ? fall_ : 0), g.camy + 24, g.camy + 168); iris = g.dead ? MAX(0, 400 - MAX(0, dt - (KO_ - 58)) * 8) : open < 48 ? open * open / 5 : 999;      // a round hole opens round the cat, and closes over him when he has lost a life
        hud_begin(); stop = counters(); drawworld(1); hole(irx, iry, iris); if (g.won > 50 && stage != BOSS) hud_word(ui_w / 2, 44, "PURRFECT!", 26, 0xffd848, g.won - 50); fade(MAX(fd, -16)); picture();
    }
    ui_ctrl = 0; sv.gold[n] = gold; fade(-16); e_vsync(1); g.item = 0; return res;
}
// ------------------------------------------------------------------ the map: a painted island that lies in the sea, seen from 42 degrees above, and everything on it is a model that stands upright
static int node = 0, cheat;                                               // the secret code: every stage is open until the title comes back
#define OPEN (cheat ? BOSS : sv.open)
#define TILT 3823
#define LONG 1.49448f                                                    // a dot up the picture is that much further on the ground
static V3 onmap(float x, float y, float h) { return v3(F(x / 16), F(h), F(y / 16 * LONG)); }      // x, y: dots of the picture
static V3 roadat(int i) { return v3(ROAD[i * 2], 0, ROAD[i * 2 + 1]); }      // dots * 16
#ifdef MODERN
#define ROH(i) (ROADH[i] / 4096.f)
#define MTH(i) (MAPTH[i] / 4096.f)
#define SEAH MAPSEA
#else
#define ROH(i) 0
#define MTH(i) (MAPT[i].up ? .72f : 0)
#define SEAH (-.36f)
#endif
static void stands(int k, V3 p, int yw, int s, int roll, int sway) {
    if (!mdl[k] || !e_seen(p, mulq(mdl[k]->radius, s))) return; Mtx w; m_euler(&w, p, 0, yw, roll, s); w.m[3] += mulq(s, sway); float ed = e_detail;
#ifndef MODERN
    e_detail *= .5f;
#endif
    e_model(mdl[k], mtx[k], &w, 0, 31, F_CAST); e_detail = ed;
    if (k == X_castle) { static const short P[4][3] = { { -2700, 6250, 100 }, { 2700, 6250, 100 }, { -1050, 9050, -1900 }, { 1050, 9050, -1900 } }; for (int i = 0; i < 4; i++) { V3 o; m_place(&w, v3(P[i][0] * 4096 / 1000, P[i][1] * 4096 / 1000 - 1100, P[i][2] * 4096 / 1000), &o); Mtx f; int a = frameno * 700 + i * 7000; m_euler(&f, o, 0, 1500 + sinq(a) / 2, sinq(a + 5000) / 9, s); e_model(mdl[X_flag], mtx[X_flag], &f, 0, 31, F_TWO); } }
}
static void sheet(float x0, float z0, float x1, float z1, float y, int t, float k, float u, float v, u32 c, int fl) { Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_world(&m); e_bind(t); e_poly(31, 0, F_FLAT | F_TWO | fl); GFX_BEGIN = GL_QUADS; float N = 4; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { float a = x0 + (x1 - x0) * i / N, b = x0 + (x1 - x0) * (i + 1) / N, p = z0 + (z1 - z0) * j / N, q = z0 + (z1 - z0) * (j + 1) / N; e_vtxf(a, y, q, a * k + u, -q * k + v, c); e_vtxf(b, y, q, b * k + u, -q * k + v, c); e_vtxf(b, y, p, b * k + u, -p * k + v, c); e_vtxf(a, y, p, a * k + u, -p * k + v, c); } }
static int mapmesh = -1, tmap, tsea, twv, clx, cly;
static void mapscene(float ex, float ez) {      // the sea and the island; ex, ez: the dot in the middle, as far as the edges allow
    float cx = CLAMP(ex, view_w / 2.f - 2, 514 - view_w / 2.f), cy = CLAMP(ez - 6, 92.f, 166.f); enum { D = 46 }; clx = cx, cly = cy; cam.yaw = 0; cam.pitch = TILT; cam.shiftx = cam.shifty = 0; cam.eye = v3(F(cx / 16), sinq(TILT) * D, F(cy / 16 * LONG) + cosq(TILT) * D); cam.tanv = divf32(6 * ONE, D * ONE); cam.near = 14 * ONE; cam.far = 90 * ONE;
    e_begin(); e_tint(0xffffff); theme = 1; stage = 0; lights(0); daylight(5, 0); e_gloss(.30f); e_sun(.52f, -.80f, -.34f, v3(F(cx / 16), 0, F(cy / 16 * LONG)), view_w / 32.f + 2.5f, .42f);
    float t = frameno * .0011f;
#ifdef MODERN
    e_sun(.42f, -.74f, -.52f, v3(F(cx / 16), 0, F(cy / 16 * LONG)), view_w / 32.f + 3.f, .66f);
#ifdef DELUXE
    overhead(cx / 16, cy / 16 * LONG);
#endif
    far_draw(0, 0, 0); e_fog(0, 0, 0, 0);
#else
    sheet(-34, -34, 66, 50, -.22f, tsea, .125f, t, t * .6f, 0xffffffff, F_BACK); sheet(-34, -34, 66, 50, -.20f, twv, .083f, -t * .8f, t * .5f, 0x50ffffff, F_DECAL | F_BACK);
    { Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_poly(31, 0, F_FLAT | F_TWO | F_CATCH); e_ground(mapmesh, 0, 6, tmap, -1, &m, F_FLAT | F_TWO | F_CATCH); }
#endif
}
static int worldmap(void) {
    night = 0; theme = 1; load0(node ? node : -1, "THE MAP", (int)sizeof ONMAP + 16); stage = 0; if (!MODERN_) tmap = tx_("map.tx", 0);     if (!MODERN_) tsea = tx_("sea.tx", 3), twv = tx_("wave.tx", 3); for (unsigned i = 0; i < sizeof ONMAP; i++) lat_++, need_(ONMAP[i]); if (!sv.crown) need_(X_king); lat_++; king_.m = mdl[X_king]; a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(&cat_, 1); cat_.m = mcat; whale_.m = mdl[X_whale]; a_reset(&whale_, 1); whale_.m = mdl[X_whale]; load1(); music(M_MAP);
#ifdef MODERN
    far_free(); far_load(7);      /* only now: while it loads one sees the garden */
#endif

    if (mapmesh < 0) { float W = 32, H = 16 * LONG; Wv v[4] = { { 0, 0, H, 0, 0, 0, 0, ~0u }, { W, 0, H, 1, 0, 0, 0, ~0u }, { W, 0, 0, 1, 1, 0, 0, ~0u }, { 0, 0, 0, 0, 1, 0, 0, ~0u } }; static const u16 ix[6] = { 0, 1, 2, 0, 2, 3 }; mapmesh = e_mesh(v, 4, ix, 6); }
    int at = NODEAT[node], go = node, fd = -16, res = -1, aim = -1; float ex = roadat(at).x / 16.f, ez = roadat(at).z / 16.f; yaw = 0; u32 want_ = 0; was_ = e_vbl(); ui_ctrl = 2;
    for (int out = 0;;) {
        e_input(); pace_(); int mv = at != NODEAT[go]; if (dbg_hook == 77) { dbg_hook = 0; sv.open = 12; } if (dbg_hook > 0 && dbg_hook < 14) { node = go = dbg_hook - 1; at = NODEAT[go]; dbg_hook = 0; mv = 0; }
        if (!out && down & (KEY_B | DK_BACK)) { node = go; out = 34; res = -1; sfx(S_COUNT); }      // back to the main menu
        int hitn = -1; if (tapped && !out && tapx > 92 && tapx < ui_w - 88) { float best = 22; for (int i = 0; i < 13; i++) { V3 n = roadat(NODEAT[i]); float d = hypotf(n.x / 16.f - clx + ui_w / 2 - tapx, n.z / 16.f - ROH(NODEAT[i]) * 11.9f - cly + 96 - tapy); if (d < best) best = d, hitn = i; } if (hitn >= 0 && hitn <= OPEN) aim = hitn; else if (hitn >= 0) sfx(S_BUMP); }      // a touched place: he goes there by himself
        if (!mv && !out) {
            node = go; int f = 0; V3 a = roadat(at), b = roadat(MIN(at + 14, NROAD - 1)), c = roadat(MAX(at - 14, 0)); static const int KX[4] = { 1, -1, 0, 0 }, KZ[4] = { 0, 0, -1, 1 }; static const u32 K[4] = { KEY_RIGHT, KEY_LEFT, KEY_UP, KEY_DOWN };
            u32 press = held | want_; want_ = 0; if (press & (KEY_R | KEY_L | KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN)) aim = -1;
            if (hitn == node) down |= KEY_A, aim = -1; else if (aim >= 0) { if (aim == node) aim = -1; else f = aim > node ? 1 : -1; }
            if (f) ; else if (press & (KEY_R | KEY_RIGHT)) f = 1; else if (press & (KEY_L | KEY_LEFT)) f = -1;      // right is always the next stage and left the one before, whichever way the road bends; up and down follow the road
            else for (int i = 2; i < 4; i++) if (press & K[i]) { int p = (b.x - a.x) * KX[i] + (b.z - a.z) * KZ[i], q = (c.x - a.x) * KX[i] + (c.z - a.z) * KZ[i]; if (node < 12 && p > 0 && p >= q) f = 1; else if (node && q > 0) f = -1; else if (node < 12 && p > q) f = 1; }
            if (f > 0 && node < OPEN) go = node + 1, sfx(S_COUNT); else if (f < 0 && node) go = node - 1, sfx(S_COUNT); else if (f > 0 && !(frameno & 15)) sfx(S_BUMP);
            if (down & (KEY_A | KEY_START) && f == 0) { out = 1; res = node; sfx(S_MEOW); }
        } else if (mv) {
            int s = go > node ? 1 : -1, dz = roadat(CLAMP(at + s * 6, 0, NROAD - 1)).z - roadat(at).z;      // a key that points back turns the cat round; any other one is kept for the next stage
            int back = down & (s > 0 ? KEY_L | KEY_LEFT : KEY_R | KEY_RIGHT); if (ABS(dz) > 12) back |= down & (dz > 0 ? KEY_UP : KEY_DOWN); if (back) aim = -1;
            if (back) { int t = node; node = go; go = t; s = -s; want_ = 0; } else if (down & (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN | KEY_L | KEY_R)) want_ = down & (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN | KEY_L | KEY_R);
            int st = 3 * e_rate; at += s > 0 ? MIN(st, NODEAT[go] - at) : -MIN(st, at - NODEAT[go]);
        }
        V3 p = roadat(at); for (int i = 0; i < e_rate; i++) ex += (p.x / 16.f - ex) / 10, ez += (p.z / 16.f - ez) / 10; hud_begin();
#ifdef BOXCHECK
        int node = frameno % 13; int lives = frameno % 100;
#endif
        { char b[40]; float tz = ui_w < 300 ? 10 : 15, w = MAX(MAX(hud_width(NM[node], tz) + 28, tz * 10), node < 12 ? 0 : hud_width("HE STOLE EVERY FISH!", 8) + 22), x = ui_w / 2; hud_card(x - w / 2, 5, w, node < 12 ? 44 : 38, 0x3478d8); hud_text(x, 11 + (15 - tz) / 2, NM[node], tz, 0xffffff, MID); if (node < 12) goldrow(sv.gold[node], x - 24, 38, 18, 24); else hud_text(x, 30, "HE STOLE EVERY FISH!", 8, 0xffd848, MID); hud_icon(5, ui_l + 10, 12, 19, 0); sprintf(b, "X%02d", lives); hud_text(ui_l + 20, 7, b, 10, 0xffffff, LEFT); sprintf(b, "%d/36", golds()); hud_text(ui_r - 3, 7, b, 10, 0xffffff, RIGHT_); hud_icon(1, ui_r - 14 - hud_width(b, 10), 12, 18, 0); const char *hint = DESK_ ? desk_pad ? "A  PLAY    B  MAIN MENU" : "SPACE  PLAY    ESC  MAIN MENU" : pad_real ? "A  PLAY   B  MAIN MENU" : "TOUCH A PLACE, OR: A  PLAY   B  MAIN MENU"; float hz = 8, hw = hud_width(hint, hz); if (hw > ui_w - 36) hz *= (ui_w - 36) / hw, hw = ui_w - 36; hud_plate(ui_w / 2 - hw / 2 - 11, 174, hw + 22, 15, 7.5f, 0x101838, 130); hud_text(ui_w / 2, 181.6f - hz / 2, hint, hz, 0xffffff, MID); }
        mapscene(ex, ez);
        for (int i = 0; i < 13; i++) { V3 n = roadat(NODEAT[i]); int k = i > OPEN ? 0 : i == OPEN ? 1 : sv.gold[i] == 7 || (i == BOSS && sv.crown) ? 3 : 2, q = k == 1 ? sinq(frameno * 500) / 12 : 0; V3 o = onmap(n.x / 16.f, n.z / 16.f, ROH(NODEAT[i]) + (MODERN_ ? .0f : .02f)); if (!MODERN_) blob(o, .72f, .72f, 90); thing(X_node0 + k, o.x, o.y, o.z, 0, 3500 + q, 0); }
        float nd = 99; for (int i = 0; i < 13; i++) { V3 n = roadat(NODEAT[i]); nd = MIN(nd, hypotf((n.x - p.x) / 256.f, (n.z - p.z) / 256.f * LONG)); } V3 o = onmap(p.x / 16.f, p.z / 16.f, ROH(at) + (MODERN_ ? .16f * CLAMP((.80f - nd) * 4, .1f, 1.f) : .16f)); blob(v3(o.x, o.y, o.z), .62f, .5f, 100);
        { a_play(&cat_, out && res >= 0 ? 15 : mv ? 2 : 0, 5); a_tick(&cat_, 128); V3 q = roadat(CLAMP(at + (go > node ? 4 : -4), 0, NROAD - 1)); int want = 0; if (mv) { int dx = q.x - p.x, dz = q.z - p.z; want = ABS(dx) > ABS(dz) * 2 ? (dx > 0 ? 8192 : -8192) : ABS(dz) > ABS(dx) * 2 ? (dz > 0 ? 0 : 16384) : dx > 0 ? (dz > 0 ? 4096 : 12288) : dz > 0 ? -4096 : -12288; } int d = (short)((want - yaw) * 2) / 2; yaw += d / 5; Mtx m; m_yaw(&m, o, yaw, 3300); e_actor(&cat_, tcat, &m, 50, 31, F_CAST); e_part(cat_.m, out && res >= 0 ? 4 : (frameno % 190) < 6 ? 3 : 1); e_part(cat_.m, 6); }
        if (!sv.crown && mdl[X_king]) { V3 k = roadat(NODEAT[12]), q = onmap(k.x / 16.f + 27, k.z / 16.f + 3, ROH(NROAD - 1) + .02f); blob(q, 1.2f, .9f, 110); Mtx m; m_yaw(&m, q, -2600, 2900); a_play(&king_, frameno % 400 < 90 ? 10 : 0, 6); a_tick(&king_, 128); e_actor(&king_, mtx[X_king], &m, 40, 31, F_CAST); }
        for (int i = 0; i < 3; i++) { static const short B[3][2] = { { 196, 245 }, { 440, 243 }, { 88, 21 } }; int tt = frameno * 180 + i * 9000; V3 q = onmap(B[i][0] + (i == 2 ? sinq(tt / 3) / 409.f : 0), B[i][1], SEAH - .06f + sinq(tt) / 4096.f * .05f); if (i < 2) stands(i ? X_boatb : X_boatr, q, i ? 2400 : -2000, 2900, sinq(tt + 3000) / 14, 0); else if (mdl[X_whale]) { Mtx m; q.y += F(.06f); m_euler(&m, q, sinq(tt + 3000) / 20, -2000, 0, 2700); a_tick(&whale_, 110); e_actor(&whale_, mtx[X_whale], &m, 0, 31, F_CAST); } }      // boats and a whale rock on the waves
        if (MODERN_) e_detail *= .55f;
        for (int i = 0; i < NMAPT; i++) { int k = MAPT[i].k, wind = k == X_treeg || k == X_treeo || k == X_treep || k == X_pine ? sinq(frameno * 170 + i * 5000) / 34 : 0; stands(k, onmap(MAPT[i].x / 16.f, MAPT[i].y / 16.f, MTH(i)), MAPT[i].yaw, MAPT[i].s, 0, wind); }
        if (MODERN_) e_detail /= .55f;
        for (int i = 0; i < 4; i++) { int per = 760, x = ((i * 190 + frameno / 6) % per) - 120, y = 30 + i * 67 % 200; static Mtx m; m_yaw(&m, onmap(x, y, MODERN_ ? .9f : 0), 0, ONE); e_poly(8, 0, F_FLAT | F_TWO); e_bind(tcloud); e_world(&m); GFX_BEGIN = GL_QUADS; float w = 6.5f, h = 3.2f, t0 = 1 - (i % 3 * 168 + 6) / 512.f, t1 = t0 - 150 / 512.f; u32 c = 0x30281008; e_vtxf(-w, 1.7f, h, 0, t1, c); e_vtxf(w, 1.7f, h, 1, t1, c); e_vtxf(w, 1.7f, -h, 1, t0, c); e_vtxf(-w, 1.7f, -h, 0, t0, c); }      // shadows of clouds wander over the country
        if (out) { out += e_rate; if (out > 34) fd -= e_rate; } else if (fd < 0) fd = MIN(0, fd + e_rate);
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    ui_ctrl = 0; music(M_NONE); return res;
}
// ------------------------------------------------------------------ title, the end
static void title(void) {
    gold = 0; stuff(2, "NEW SHAGGY CAT"); g.check = 0; restart(); g.kmode = K_OFF; dead_ = 0; int tlogo = e_tex("logo.tx", 0); music(M_TITLE); int fd = -16, x = 0, out = 0, has = sv.open || golds(), sel = 0, wipe = 0; cheat = dbg_on = dbg_fly = dbg_skip = 0; ui_ctrl = 2;
    for (;;) {
        e_input(); pace_(); x += e_rate; g.cam = x / 2 % (STAGES[2].w * 16 - view_w); g.camy = 64; g.X = g.cam + view_w / 2 - 8; g.tick++; g.ground = 1; g.vx = 20; g.still = 0; g.hearts = 3; for (int i = 0; i < NE; i++) g.ent[i].t = 0;
        hud_begin(); float mx = ui_w / 2; if (!out && hud_button(MODERN_ ? ui_r - 58 : mx - 26, 175, 52, 14, "SELECT", 7, 0, 0x586890)) down |= KEY_SELECT;
        { static const u16 CODE[5] = { KEY_UP, KEY_DOWN, KEY_UP, KEY_DOWN, KEY_A }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && !out) code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A;      // up down up down A: the A of it does not start the game
          if (code == 5 || (down & KEY_SELECT && !out)) { code = 0; down = tapped = 0; hud_note("DEBUG MODE: EVERY LEVEL IS OPEN"); cheat = dbg_on = out = 1; sel = 0; wipe = 0; sfx(S_POWER); } }
        { int y = 13; while (y > 2 && kind(g.X + 8, y * 16 + 8) & (SOLID | THIN)) y--; static int cy = 208; int w = y * 16; g.Y = cy += (w - cy) / 4; } g.face = 0; if (down & DK_BACK && !out && !shut_()) { if (wipe) wipe = 0, sel = 0; else if (!DESK_) p_leave(); }
        intro_ = MODERN_; drawworld(1); intro_ = 0; float lw = MIN(ui_w * .50f, 172), pop = 1 + sinq(frameno * 200) / 220000.f; hud_pic(tlogo, mx - lw / 2 * pop, 2 + lw / 4 * (1 - pop), lw * pop, lw / 2 * pop, 255);
        int pick = 0; if (!out) { if (has) { if (down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT)) sel ^= 1, sfx(S_COUNT); const char *A[2] = { wipe ? "NO, GO BACK" : "CONTINUE", wipe ? "YES, ERASE IT" : "NEW GAME" }; if (wipe) hud_text(mx, 100, "ERASE THE OLD GAME?", 10, 0xffd848, MID); for (int i = 0; i < 2; i++) if (hud_button(mx - 94 + i * 97, 112, 91, 24, A[i], 10, sel == i, 0x3c68c8)) sel = i, pick = 1; } else { if (hud_button(mx - 52, 101, 104, 25, "PLAY", 14, 1, 0x3c68c8)) pick = 1; } if (down & (KEY_A | KEY_START)) pick = !shut_(); if (desk_menu(175, 1) && tapped) pick = 0; }
        if (pick) { if (has && sel == 1 && !wipe) wipe = 1, sel = 0, sfx(S_COUNT); else if (wipe && sel == 0) wipe = 0, sfx(S_COUNT); else out = 1, sfx(S_MEOW); }
        if (out) fd -= e_rate; else if (fd < 0) fd = MIN(0, fd + e_rate); fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    ui_ctrl = 0; if (!has || wipe) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } node = sv.open;
}
static void show(int an, int eye, int i) {      // he alone, in the middle of it: dancing, asleep, or sitting there
    mown = 1; country(0); mown = 0; Mtx m; int Z = F(1.7f), Y = MODERN_ ? F(.20f) : 0; if (stage == BOSS) Z = F(1), Y = 0; blob(v3(0, 60 + Y, Z), .75f, .5f, 100); m_yaw(&m, v3(0, Y, Z), an == 14 ? 3400 : 1200 + sinq(i * 60) / 5, 5000); a_play(&cat_, an, 8); a_tick(&cat_, 128); e_actor(&cat_, tcat, &m, 20, 31, F_CAST); e_part(cat_.m, eye); e_part(cat_.m, 6);
    if (an == 15) { for (int j = 0; j < 7; j++) { int q = i * 110 + j * 4681; V3 p = v3(cosq(q) * 24 / 10, F(1.35f) + sinq(i * 300 + j * 6000) / 4, Z - F(1.9f) + sinq(q) * 8 / 10); Mtx w; m_yaw(&w, p, 32768 - q + 16384, 7200); put_(X_gold, &w, 0); } for (int j = 0; j < 40; j++) { static const u32 C[5] = { 0xff5868, 0xffd040, 0x58c8ff, 0x70e070, 0xe080ff }; int y = (i * 2 + j * 37) % 150; sprite(2, v3(F(-6) + (j * 5077 % 49152) + (sinq(i * 200 + j * 3000) >> 3), F(4.6f) - y * 130, Z - F(1)), 700, C[j % 5], 31, i * 500 + j * 4000); } }
    if (an == 14) for (int j = 0; j < 3; j++) { int l = (i + j * 40) % 120; sprite(4, v3(F(.9f) + l * 26, F(1.2f) + l * 60, Z + F(.4f)), 900 + l * 16, 0xffffff, MIN(31, (120 - l) / 2), 0); }
}
#define OK_ (tapped || down & (KEY_A | KEY_START | DK_BACK))
static void words(const char *a, const char *b, int n, int snd) { music(snd); was_ = e_vbl(); for (int i = 0; i < n; i += e_rate) { e_input(); pace_(); hud_begin(); show(snd == M_OVER ? 14 : 15, snd == M_OVER ? 3 : 4, i); hud_word(ui_w / 2, 12, a, 27, 0xffd848, i); hud_text(ui_w / 2, 168, b, 11, 0xffffff, MID); fade(i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0); picture(); if (i > 60 && i < n - 17 && OK_) i = n - 17; } fade(-16); e_vsync(1); }
static void ending(void) {
    sv.crown = 1; store(); int all = golds() == 36; stuff(2, "HOME AGAIN"); words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 420, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 360, M_END);
    int t = e_tex("photo.tx", 0); for (int i = 0; i < 1500; i += e_rate) { e_input(); pace_(); hud_begin(); show(13, 1, i); float w = 112, h = 84, x = ui_r - w - 14, y = 58; hud_plate(x - 5, y - 5, w + 10, h + 24, 3, 0xffffff, 255); hud_pic(t, x, y, w, h, 255); hud_ink(x + w / 2, y + h + 6, "THE REAL SHAGGY", 8, 0x384880, MID); hud_word(ui_w / 2, 12, "THANKS FOR PLAYING", 22, 0xffd848, i); fade(i < 16 ? i - 16 : 0); picture(); if (i > 90 && OK_) break; } fadeout();
}
#ifdef ICON
static void icon(void) {      // the picture for the app, taken by tools/icon.py
    stuff(2, "ICON"); for (int i = 0;; i++) { e_input(); hud_begin(); LUP = -500; country(3); Mtx m; m_yaw(&m, v3(-1000, -5700, F(2)), 1500, 10700); a_play(&cat_, 0, 1); e_actor(&cat_, tcat, &m, 20, 31, F_CAST); e_part(cat_.m, 1); e_part(cat_.m, 6); m_euler(&m, v3(F(.72f), F(.62f), F(4.1f)), 1500, -6500, 1800, 5200); put_(X_gold, &m, 0); fade(0); picture(); }
}
#endif
#ifdef __EMSCRIPTEN__
void busy_(void) { loading(); }
#endif
#ifdef DELUXE
const char *const DESK[][3] = { { "WALK", "ARROWS, OR A D", "LEFT STICK" }, { "RUN", "HOLD SHIFT", "HOLD X" }, { "JUMP", "SPACE", "A" }, { "THROW YARN", "SHIFT, OR X", "X" }, { "POUNCE, ENTER", "DOWN, OR S", "DOWN" }, { "SPARE ITEM", "TAB", "LB" }, { "PAUSE", "ESC", "START" }, { "FULL SCREEN", "F11", "F11" }, { "GRAPHICS", "F2", "F2" } }; const int NDESK = sizeof DESK / sizeof *DESK;
#endif
int game_main(void) {
    e_init(); view_w = CLAMP((int)ui_w, 256, 440); ui_init();
#ifdef DELUXE
    e_warm();
#endif
    fade(-16); mcat = e_mdl("cat.mdl"); tcat = e_tex("cat.tx", 0); tfx = e_tex("fx.tx", 0); tface = e_tex("face.tx", 0); static const u8 THINGS[] = { X_fish, X_gold, X_milk, X_tuna, X_yarn, X_crate, X_boxq, X_used, X_cheese, X_spikes, X_bell, X_coil, X_post, X_crumb3, X_lift3, X_carton3 }; for (unsigned i = 0; i < sizeof THINGS; i++) need_(THINGS[i]), stay[THINGS[i]] = 1; mark0 = e_texmark();
    cat_.m = mcat; bell_.m = mdl[X_bell]; coil_.m = mdl[X_coil]; save_init("newshaggy.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != MAGIC || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } snd_init();
#ifdef ICON
    icon();
#endif
    for (int from = -1;; ) {
        title(); if (from >= 0 && (sv.open || golds())) node = from; else lives = 5, fishes = score = 0; from = -1;
        for (;;) {
            int n = worldmap(); if (n < 0) { store(); from = node; break; } int r = play(n); while (dbg_skip) { n = (n + NSTAGE + dbg_skip) % NSTAGE; dbg_skip = 0; node = n; r = play(n); }      /* debug mode: straight to another stage */
            if (r > 0) { if (n == BOSS) { ending(); break; } if (n == sv.open) sv.open++; if (n + 1 <= sv.open) node = n; store(); } else { store(); if (r < 0) { words("GAME OVER", "SHAGGY NEEDS A NAP", 300, M_OVER); break; } }
        }
    }
}

