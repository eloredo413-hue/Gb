// New Shaggy Cat on the 3DS: pictures and screens. The rules are the DS game's (game.c there); everything one sees has depth: ground with a real top and real sides, models, water, and a world behind it.
#include "ui.h"
#include "../../../shaggycat-ds/new/source/game.h"
#include "data.h"
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
void snd_init(void); void snd_volume(int v);
typedef struct { u32 magic; u8 open, crown, gold[13], pad; u32 best, sum; } Save; static Save sv;
#define MAGIC 0x334e4353
static const Model *mdl[NMDL], *mcat; static int mtx[NMDL]; static u8 stay[NMDL];
static int tcat, tfx, tface, tfar, tnear, tcloud, torb, thall, twave, tgr[5], mark0, frameno, night, dead_, iris = 999, irx, iry, dbg_cmd, twater_;
static Actor cat_, king_, coil_, bell_, whale_, foe_[NE]; static int yaw, squashy, blinkt;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int golds(void) { int n = 0; for (int i = 0; i < BOSS; i++) for (int k = 0; k < 3; k++) n += sv.gold[i] >> k & 1; return n; }
// the game keeps its pace even if a picture takes longer than it should: then it takes two or three steps for one picture
static int was_, pics_; static void sweep(void); static void pace_(void) { int v = e_vbl(), d = v - was_; was_ = v; e_rate = CLAMP(d, 1, 3); }
static void picture(void) { e_end(); hud_end(); e_vsync(1); frameno += e_rate; pics_++; sweep(); }
static void fadeout(void) { for (int i = 0; i > -17; i -= 2) { fade(i); e_vsync(1); } }
#define WX(x) ((int)(x) << 8)
#define WY(y) ((256 - (int)(y)) << 8)
#define F(v) ((int)((v) * 4096))
// ------------------------------------------------------------------ models by number
static void need_(int k) { if (mdl[k]) return; char b[32]; snprintf(b, sizeof b, "%s.mdl", MDL[k]); mdl[k] = e_file(b, 0, 1); snprintf(b, sizeof b, "%s.tx", MDL[k]); mtx[k] = e_tex(b, 0); }
static void drop(void) { for (int i = 0; i < NMDL; i++) if (mdl[i] && !stay[i]) linearFree((void *)mdl[i]), mdl[i] = 0, mtx[i] = -1; }
// ------------------------------------------------------------------ light
static u32 dim(u32 c, int k) { return MIN(255, (int)(c >> 16) * k >> 8) << 16 | MIN(255, (int)(c >> 8 & 255) * k >> 8) << 8 | MIN(255, (int)(c & 255) * k >> 8); }
static u32 mix8(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) { int x = a >> s & 255, y = b >> s & 255; o |= (u32)(x + ((y - x) * k >> 5)) << s; } return o; }
static u32 rgba_(u32 c, int a) { return (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16 | (u32)a << 24; }
static u32 times(u32 a, u32 b) { u32 o = 0; for (int s = 0; s < 24; s += 8) o |= (u32)((a >> s & 255) * (b >> s & 255) / 255) << s; return o; }
static const u32 NIGHT[6] = { 0xa88c9c, 0x84a4e8, 0x949cf0, 0x8ca4e8, 0x8ca4ff, 0x8ca4f0 };      // the colour of the night over the ground, and over all that stands on it
static const u32 KEY_[6] = { 0xfff4e4, 0xfffaf0, 0xffe8d0, 0xfffaf0, 0xf4ecff, 0xfffaf8 }, AMB[6] = { 0x747078, 0x6c7884, 0x787480, 0x70808c, 0x60587c, 0x788898 };
/* what shines in this stage: lamps, windows, torches. in blocks */
static struct { float x, y, r; u32 c; } lampp[96]; static int nlampp; static int murky(void) { return stage != BOSS && (night || theme == 4); }
static float warm(float x, float y, float *o) { float all = 0; for (int i = 0; i < nlampp; i++) { float dx = x - lampp[i].x, dy = y - lampp[i].y, r = lampp[i].r, d = (dx * dx + dy * dy) / (r * r); if (d >= 1) continue; d = 1 - d; d *= d; all += d; for (int k = 0; k < 3; k++) o[k] += d * (lampp[i].c >> (16 - 8 * k) & 255) / 255.f; } return all; }
static void lights(int k) {      // 0: the usual light, 1: he glows (his power), 2: a flash, 3: red with anger
    int d = night || theme == 4; e_light(0, 1720, -3070, -2150, k == 2 ? 0xffffff : k == 3 ? 0xffa088 : stage == BOSS ? 0xf0e4ff : night ? 0xaeb0c4 : d ? 0xdcd0ec : KEY_[theme]); e_light(1, -1500, 2600, -1500, k == 1 ? 0x906078 : k == 2 ? 0xffffff : k == 3 ? 0x702820 : d ? 0x4a5078 : 0x303848);
    e_amb(0xa0a0a0, k == 2 ? 0xffffff : k == 1 ? 0xa88898 : night ? 0x747584 : AMB[theme]); e_shine(d ? 2300 : 1900, 4096);
}
/* the same for somebody at x, y (dots): the nearest lamp shines on him from where it stands */
static void lit(int k, int x, int y) {
    lights(k); if (k || !murky()) return; float X = x / 16.f, Y = 16 - y / 16.f, o[3] = { 0, 0, 0 }, a = warm(X, Y + .8f, o); if (a < .03f) return; int b = -1; float bd = 1e9f; for (int i = 0; i < nlampp; i++) { float dx = X - lampp[i].x, dy = Y - lampp[i].y, d = (dx * dx + dy * dy) / (lampp[i].r * lampp[i].r); if (d < bd) bd = d, b = i; }
    u32 c = 0; for (int i = 0; i < 3; i++) c = c << 8 | (u32)MIN(255, (int)(o[i] * 330)); e_light(1, (X - lampp[b].x) * 1000, (Y + .8f - lampp[b].y) * 1000, -1500, c);
}
// ------------------------------------------------------------------ the ground: pieces of 8 columns, each made when it is first seen. x, y in blocks from the piece's corner; it reaches back three blocks
#define FR .5f
#define BK -3.0f
enum { L_FILL, L_TOP, L_BRICK, L_PLANK, L_LIP, NL };
typedef struct { Wv *v, *src, *turned[3]; u16 *ix; int nv, n[NL]; u8 ok, spin; } Chunk; static Chunk ch_[MAPW / 8 + 8]; static int lo_, hi_, base_;
static Wv tv_[6000]; static u16 ti_[NL][7000]; static int nv_, ni_[NL]; static u32 tone_ = 0xffffff; static int gdark, gx0;
static struct { void *p; int at; } bin_[128]; static int nbin; static void later(void *p) { if (!p) return; if (nbin < 128) bin_[nbin].p = p, bin_[nbin++].at = pics_; }      // the chip may still be reading it
static void sweep(void) { int n = 0; for (int i = 0; i < nbin; i++) if (pics_ - bin_[i].at > 3) linearFree(bin_[i].p); else bin_[n++] = bin_[i]; nbin = n; }
static int C_(int x, int y) {                                            // what is at a place. outside, whatever is at the edge goes on
    if (stage == BOSS && (x < 0 || x >= 16)) return B_BRICK; x = CLAMP(x, lo_, hi_ - 1); int b = map[x * ROWS + CLAMP(y, 0, ROWS - 1)]; return y >= 0 && y < ROWS ? b : b == B_GROUND || b == B_BRICK || b == B_IRON ? b : B_EMPTY;
}
static int G_(int x, int y) { return C_(x, y) == B_GROUND; }
static int Q_(int x, int y) { int b = C_(x, y); return b == B_BRICK ? 1 : b == B_IRON ? 2 : 0; }
static int S_(int x, int y) { return G_(x, y) || Q_(x, y); }
static int V(float x, float y, float z, float s, float t, int k) {       // k: how light, 256 is all of it; the darker, the cooler
    if (nv_ >= 6000) return 0; float f = MIN(k, 256) / 256.f, L[3] = { 0, 0, 0 }; if (gdark) { warm(x + gx0, 16 + y, L); u32 n = night ? NIGHT[theme] : 0xd8ccf0; for (int i = 0; i < 3; i++) L[i] = MIN(1.f, (n >> (16 - 8 * i) & 255) / 255.f * .86f + L[i] * .62f); } else L[0] = L[1] = L[2] = 1; int r = (tone_ >> 16) * f * (.84f + .16f * f) * L[0], g_ = (tone_ >> 8 & 255) * f * (.89f + .11f * f) * L[1], b = (tone_ & 255) * f * L[2]; tv_[nv_] = (Wv){ x, y, z, s, t, 0, 0, (u32)r | g_ << 8 | b << 16 | 0xff000000 }; return nv_++;
}
static void Q4(int k, int a, int b, int c, int d) { if (ni_[k] > 6990) return; u16 *q = ti_[k] + ni_[k]; q[0] = a; q[1] = b; q[2] = c; q[3] = a; q[4] = c; q[5] = d; ni_[k] += 6; }
static int deep(int x, int y) { int n = 0; while (n < 8 && G_(x, y - 1 - n)) n++; return n; }
static int gshade(int x, int y, int own) { (void)x; (void)y; (void)own; return 256; }      /* every face has one even tone: the front all of it, the sides and the underside less */
static int qshade(int x, int y) { (void)x; (void)y; return 256; }
static void build(int k) {
    int c0 = base_ + k * 8, top_ = stage == BOSS ? -4 : -1, low = stage == BOSS ? 21 : 18; nv_ = 0; memset(ni_, 0, sizeof ni_); gdark = murky(); gx0 = c0;
    for (int x = c0; x < c0 + 8; x++) {
        if (x < lo_ - 8 || x > hi_ + 8) continue; int X = x - c0; float s0 = (x & 3) / 4.f, s1 = s0 + .25f;
        for (int y = top_; y < low; y++) {
            int b = C_(x, y), gr = b == B_GROUND, q = b == B_BRICK ? 1 : b == B_IRON ? 2 : 0; float Y = -y, Yb = Y - 1;
            if (gr || q) {
                int up = !S_(x, y - 1), dn = !S_(x, y + 1) && y < ROWS - 1, L = !S_(x - 1, y), R = !S_(x + 1, y), li = L_FILL, own = gr ? deep(x, y) : 0; tone_ = q == 2 ? 0xa0b0e4 : 0xffffff; if (q) li = L_BRICK;
                if (gr) {
                    float t0 = 1 - (y & 3) / 4.f, t1 = t0 - .25f; int a = gshade(x, y, own), b_ = gshade(x + 1, y, own), c = gshade(x, y + 1, own + 1), d = gshade(x + 1, y + 1, own + 1);
                    if (up) { float m = t0 - .155f; int e = V(X, Yb, FR, s0, t1, c), f = V(X + 1, Yb, FR, s1, t1, d), g_ = V(X + 1, Y - .62f, FR, s1, m, 256), h = V(X, Y - .62f, FR, s0, m, 256), i = V(X + 1, Y, FR, s1, t0, 256), j = V(X, Y, FR, s0, t0, 256); Q4(li, e, f, g_, h); Q4(li, h, g_, i, j); }      // the edge above throws a shadow
                    else Q4(li, V(X, Yb, FR, s0, t1, c), V(X + 1, Yb, FR, s1, t1, d), V(X + 1, Y, FR, s1, t0, b_), V(X, Y, FR, s0, t0, a));
                    for (int e = 0; e < 2; e++) if (e ? R : L) { float xx = X + e, zf = FR, u0 = .125f, u1 = u0 + (FR - BK) / 4; int f = 256, g_ = 256, kf = e ? 172 : 212, kb = kf; int p = V(xx, Yb, zf, u1, t1, g_ * kf >> 8), q_ = V(xx, Yb, BK, u0, t1, g_ * kb >> 8), r = V(xx, Y, BK, u0, t0, f * kb >> 8), s = V(xx, Y, zf, u1, t0, f * kf >> 8); if (e) Q4(li, p, q_, r, s); else Q4(li, q_, p, s, r); }
                    if (dn) Q4(li, V(X, Yb, BK, s0, .1f, 118), V(X + 1, Yb, BK, s1, .1f, 118), V(X + 1, Yb, FR, s1, .97f, 118), V(X, Yb, FR, s0, .97f, 118));
                    if (up) { int w0 = 256, w1 = 256; float z0 = FR / 4, z1 = BK / 4; Q4(L_TOP, V(X, Y, FR, s0, 1 - z0, w0), V(X + 1, Y, FR, s1, 1 - z0, w1), V(X + 1, Y, BK, s1, 1 - z1, w1), V(X, Y, BK, s0, 1 - z1, w0)); }
                } else {
                    float t0 = Q_(x, y - 1) == q ? .5f : 1, t1 = t0 - .5f; Q4(li, V(X, Yb, FR, 0, t1, qshade(x, y + 1)), V(X + 1, Yb, FR, 1, t1, qshade(x + 1, y + 1)), V(X + 1, Y, FR, 1, t0, qshade(x + 1, y)), V(X, Y, FR, 0, t0, qshade(x, y)));
                    for (int z = 0; z < 3; z++) { float za = FR - z * 1.1667f, zb = za - 1.1667f; int ka = 256, kb = 256; for (int e = 0; e < 2; e++) if (e ? R : L) { float xx = X + e; int kf = e ? 172 : 212, p = V(xx, Yb, za, e ? 0 : 1, t1, ka * kf >> 8), q_ = V(xx, Yb, zb, e ? 1 : 0, t1, kb * kf >> 8), r = V(xx, Y, zb, e ? 1 : 0, t0, kb * kf >> 8), s = V(xx, Y, za, e ? 0 : 1, t0, ka * kf >> 8); if (e) Q4(li, p, q_, r, s); else Q4(li, q_, p, s, r); }
                        if (dn) Q4(li, V(X, Yb, zb, 0, 0, 118), V(X + 1, Yb, zb, 1, 0, 118), V(X + 1, Yb, za, 1, .5f, 118), V(X, Yb, za, 0, .5f, 118));
                        if (up && y > top_) { int w0 = 256, w1 = 256; Q4(li, V(X, Y, za, 0, 0, w0 * ka >> 8), V(X + 1, Y, za, 1, 0, w1 * ka >> 8), V(X + 1, Y, zb, 1, .5f, w1 * kb >> 8), V(X, Y, zb, 0, .5f, w0 * kb >> 8)); } }
                }
                tone_ = 0xffffff;
                if (gr && !G_(x, y - 1) && !Q_(x, y - 1)) {              // what grows on top: it stands up half a block along the edge and hangs down, round the free sides as well
                    int thin = !G_(x, y + 1) && y < ROWS - 1; float hu = .5f, hd = thin ? 1.0f : 1.5f, t1 = 1 - (hu + hd) / 2, e = .05f, xa = X - (L ? e : 0), xb = X + 1 + (R ? e : 0), z = FR + e; Q4(L_LIP, V(xa, Y - hd, z, s0, t1, 256), V(xb, Y - hd, z, s1, t1, 256), V(xb, Y + hu, z, s1, 1, 256), V(xa, Y + hu, z, s0, 1, 256));
                    for (int i = 0; i < 2; i++) if (i ? R : L) { float xx = i ? xb : xa; int kf = i ? 190 : 230, kb = kf; Q4(L_LIP, V(xx, Y - hd, BK, .06f, t1, kb), V(xx, Y - hd, z, .06f + (z - BK) / 4, t1, kf), V(xx, Y + hu, z, .06f + (z - BK) / 4, 1, kf), V(xx, Y + hu, BK, .06f, 1, kb)); }
                    if (theme == 1 || theme == 5) Q4(L_LIP, V(X, Y - .06f, BK, s0, .72f, 236), V(X + 1, Y - .06f, BK, s1, .72f, 236), V(X + 1, Y + hu, BK, s1, 1, 236), V(X, Y + hu, BK, s0, 1, 236));
                }
            } else if (b == B_PLANK && x >= lo_ && x < hi_) {            // boards, half a block thick
                float zf = .42f, zb = -1.38f, th = .5f; int L = C_(x - 1, y) != B_PLANK && !S_(x - 1, y), R = C_(x + 1, y) != B_PLANK && !S_(x + 1, y);
                Q4(L_PLANK, V(X, Y - th, zf, s0, 0, 256), V(X + 1, Y - th, zf, s1, 0, 256), V(X + 1, Y, zf, s1, 1, 256), V(X, Y, zf, s0, 1, 256)); Q4(L_PLANK, V(X, Y - th, zb, s0, 0, 118), V(X + 1, Y - th, zb, s1, 0, 118), V(X + 1, Y - th, zf, s1, .9f, 118), V(X, Y - th, zf, s0, .9f, 118));
                for (int i = 0; i < 3; i++) { float za = zf - i * .6f, z1 = za - .6f; int k1 = 256; Q4(L_PLANK, V(X, Y, za, s0, .16f, k1), V(X + 1, Y, za, s1, .16f, k1), V(X + 1, Y, z1, s1, .96f, k1), V(X, Y, z1, s0, .96f, k1)); }
                for (int i = 0; i < 2; i++) if (i ? R : L) { float xx = X + i; int kf = i ? 172 : 212, p = V(xx, Y - th, zf, .20f, 0, kf), q_ = V(xx, Y - th, zb, .02f, 0, kf), r = V(xx, Y, zb, .02f, 1, kf), s = V(xx, Y, zf, .20f, 1, kf); if (i) Q4(L_PLANK, p, q_, r, s); else Q4(L_PLANK, q_, p, s, r); }
            }
        }
    }
    Chunk *c = ch_ + k; int ni = 0; for (int i = 0; i < NL; i++) ni += ni_[i]; later(c->v); c->v = 0; if (c->src) free(c->src), c->src = 0; for (int i = 0; i < 3; i++) later(c->turned[i]), c->turned[i] = 0;
    c->ok = 1; c->nv = nv_; memcpy(c->n, ni_, sizeof ni_); if (!nv_) return; int vs = nv_ * sizeof(Wv); c->v = linearAlloc(vs + ni * 2); if (!c->v) { c->ok = 0; memset(c->n, 0, sizeof c->n); return; } memcpy(c->v, tv_, vs); c->ix = (u16 *)((u8 *)c->v + vs); u16 *o = c->ix; for (int i = 0; i < NL; i++) memcpy(o, ti_[i], ni_[i] * 2), o += ni_[i]; GSPGPU_FlushDataCache(c->v, vs + ni * 2);
    if (stage == BOSS) { c->src = malloc(vs); if (c->src) memcpy(c->src, tv_, vs); for (int i = 0; i < 3; i++) c->turned[i] = linearAlloc(vs); }
}
static void freeground(void) { for (unsigned i = 0; i < sizeof ch_ / sizeof *ch_; i++) { Chunk *c = ch_ + i; later(c->v); free(c->src); for (int j = 0; j < 3; j++) later(c->turned[j]); memset(c, 0, sizeof *c); } }
static void area(void) { freeground(); int w = STAGES[stage].w; lo_ = g.hidden ? w : 0; hi_ = g.hidden ? width : w; base_ = lo_ - 8; }      // the way itself, or the secret room behind it: only the one he is in is there
static Mtx tiltm; static int tilted;
static void drawground(int c0, int c1) {
    for (int k = MAX(0, (c0 - base_) >> 3); k <= (c1 - base_) >> 3 && k < (int)(sizeof ch_ / sizeof *ch_); k++) {
        Chunk *c = ch_ + k; if (!c->ok) build(k); if (!c->v) continue; Mtx m; const Wv *v = c->v; m_yaw(&m, v3((base_ + k * 8) * ONE, 16 * ONE, 0), 0, ONE);
        if (tilted && c->src && c->turned[0] && c->turned[1] && c->turned[2]) { Wv *o = c->turned[c->spin = (c->spin + 1) % 3]; float a = tiltm.m[0] / 4096.f, b = tiltm.m[1] / 4096.f, X = base_ + k * 8 - 8; for (int i = 0; i < c->nv; i++) { o[i] = c->src[i]; float x = o[i].x + X, y = o[i].y + 15; o[i].x = x * a - y * b; o[i].y = x * b + y * a; } GSPGPU_FlushDataCache(o, c->nv * sizeof *o); v = o; m.m[9] = 8 * ONE; m.m[10] = ONE; }
        const u16 *ix = c->ix; for (int i = 0; i < NL; i++) { if (c->n[i]) { int fl = F_FLAT | (murky() ? F_BRIGHT : 0) | (i == L_LIP ? F_TWO : 0); e_poly(31, 0, fl); e_ground(v, ix, c->n[i], tgr[i], -1, &m, fl); } ix += c->n[i]; }
    }
}
static void blocks_changed(void) { for (int i = 0; i < chn; i++) { int x = chx[i], b = map[x * ROWS + chy[i]]; if (b == B_EMPTY && !(KINDS[STAGES[stage].map[x * ROWS + chy[i]]] & HARD)) continue; for (int d = -4; d <= 4; d += 4) { int k = (x + d - base_) >> 3; if (k >= 0 && k < (int)(sizeof ch_ / sizeof *ch_)) ch_[k].ok = 0; } } }
// ------------------------------------------------------------------ scenery on free ground, behind the way
#define KINDS_ 9
static struct { short x, y; u8 m; } prop[200]; static int nprop;
// lamps, windows, screens and torches: places on the models that shine. day: whether one sees it in daylight as well
static const struct { u8 m, day; float x, y, w; u32 c; } LAMPS[] = { { X_lamp, 0, 0, 2.95f, 4.6f, 0xffb860 }, { X_tv, 0, 0, 1.75f, 3.2f, 0x60a0ff }, { X_aquarium, 0, 0, 1.6f, 3.0f, 0x40b0ff }, { X_cottage, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cottage, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cottage2, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cottage2, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_shack, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_shack, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cabin, 0, -1.35f, 1.45f, 2.2f, 0xffb040 }, { X_cabin, 0, 1.35f, 1.45f, 2.2f, 0xffb040 }, { X_light, 0, 0, 6.0f, 5.2f, 0xffe080 }, { X_lamppost, 0, 0, 3.0f, 4.4f, 0xffc060 }, { X_skylight, 0, 0, .8f, 3.4f, 0xffc060 }, { X_shroom, 0, 0, .7f, 1.6f, 0xff80c0 } };
static void findlamps(void) {
    nlampp = 0; if (!murky()) return; for (int i = 0; i < nprop; i++) { const int k = prop[i].m, M = PROPS[theme][k].m; float s = PROPS[theme][k].s / 4096.f, x = prop[i].x / 16.f + PROPS[theme][k].x / 4096.f, y = 16 - prop[i].y / 16.f;
        if (M == X_torchpost && nlampp < 96) lampp[nlampp].x = x, lampp[nlampp].y = y + 2.8f * s, lampp[nlampp].r = night ? 7.5f : 6.5f, lampp[nlampp++].c = 0xffb060; else for (unsigned j = 0; j < sizeof LAMPS / sizeof *LAMPS; j++) if (LAMPS[j].m == M && nlampp < 96) lampp[nlampp].x = x + LAMPS[j].x * s, lampp[nlampp].y = y + LAMPS[j].y * s, lampp[nlampp].r = 2.2f + LAMPS[j].w * s * .95f, lampp[nlampp++].c = LAMPS[j].c; }
}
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
    findlamps();
}
// ------------------------------------------------------------------ one picture of the game
#define FAR_ 22                                                          // blocks from the eye to the way: there one dot of the rules is one dot of the picture
#define UPEYE (5 * ONE / 2)                                              // the eye is that much higher than the middle of the picture, so that the ground shows its top
static void where(Mtx *m, int x, int y, int z, int yw, int s) { V3 p = v3(WX(x), WY(y), z); if (tilted) { V3 q = { p.x - 8 * ONE, p.y - ONE, p.z }, o; m_place(&tiltm, q, &o); Mtx a; m_euler(&a, v3(0, 0, 0), 0, yw, 0, s); for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m->m[i * 3 + j] = mulq(a.m[i * 3], tiltm.m[j]) + mulq(a.m[i * 3 + 1], tiltm.m[3 + j]) + mulq(a.m[i * 3 + 2], tiltm.m[6 + j]); m->m[9] = o.x; m->m[10] = o.y; m->m[11] = o.z; } else m_yaw(m, p, yw, s); }
static void sprite(int k, V3 p, int w, u32 col, int al, int rot) { e_poly(31, 0, F_FLAT); e_bind(tfx); e_quad(p, w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, 0); }
static void dotsprite(int k, int x, int y, int z, int w, u32 col, int al, int rot) { sprite(k, v3(WX(x), WY(y), z), w, col, al, rot); }
static void glow(int k, V3 p, int w, u32 col, int al, int rot) { e_poly(31, 0, F_ADD | F_FLAT); e_bind(tfx); e_quad(p, w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, 0); e_poly(31, 0, F_FLAT); }      // light on top of light
static int thalo; static void halo(V3 p, int w, u32 col, int al, int nearer) { int k = divf32(nearer, MAX(ONE, cam.eye.z - p.z)); p = v3(p.x + mulq(cam.eye.x - p.x, k), p.y + mulq(cam.eye.y - p.y, k), p.z + nearer); w = mulq(w, ONE - k); e_poly(31, 0, F_ADD | F_FLAT); e_bind(thalo); e_quad(p, w, w, 0, 0, 32, 32, 0, col, al, 0); e_poly(31, 0, F_FLAT); }
static void model(Mtx *m, int x, int y, int z, int yw, int roll, int s, int lift) {      // turned to the side, then leaned over about a point lift dots above his feet
    Mtx a; m_yaw(&a, v3(0, 0, 0), yw, s); int c = cosq(roll), n = sinq(roll); for (int i = 0; i < 9; i += 3) { m->m[i] = mulq(a.m[i], c) - mulq(a.m[i + 1], n); m->m[i + 1] = mulq(a.m[i], n) + mulq(a.m[i + 1], c); m->m[i + 2] = a.m[i + 2]; }
    m->m[9] = WX(x) + mulq(lift << 8, n); m->m[10] = WY(y) + (lift << 8) - mulq(lift << 8, c); m->m[11] = z;
}
static void put_(int k, const Mtx *w, int fl) { const Model *m = mdl[k]; static Actor a; if (!m) return; if (m->nb < 2 || !m->nanim) { e_model(m, mtx[k], w, 0, 31, fl); return; } if (a.m != m) a.m = m, a.anim = 0, a.blend = 0; a.pos = frameno * 64 % MAX(1, (((const u32 *)m)[8 + m->nlists * 8 + 1] & 0xffff) << 8); e_actor(&a, mtx[k], w, 0, 31, fl); }      // fish wag their tails
static void thing(int k, int x, int y, int z, int yw, int s, int fl) { Mtx w; m_yaw(&w, v3(x, y, z), yw, s); put_(k, &w, fl); }
static void flatcam(int cx, int cy, int sh) { cam.eye = v3(WX(cx), WY(cy) + UPEYE + sh, FAR_ * ONE); cam.yaw = cam.pitch = 0; cam.tanv = divf32(6 * ONE, FAR_ * ONE); cam.shiftx = 0; cam.shifty = -divf32(UPEYE, 6 * ONE); cam.near = 6 * ONE; cam.far = 130 * ONE; e_focus = FAR_ * ONE; e_deep = .55f; }
static V3 screen_(float x, float y, float d) { float k = d / FAR_; return v3(cam.eye.x + F((x - 160) / 16 * k), cam.eye.y + F(((96 - y) / 16 - 2.5f) * k), cam.eye.z - F(d)); }      // a dot of the picture (320 x 192) at some distance
#define SIZE(w, d) F((w) / 16.f * (d) / FAR_)
static void vq(float x, float y, float z, u32 c) { e_vtxf(x, y, z, 0, 0, c); }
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
static void bgpic(int t, float z, float Z0, float x0, float y0, float lift, V3 *at) {      // a painted sheet made for Z0 blocks away, put up z away so that it looks as large as it did
    float k = (FAR_ + z) / (FAR_ + Z0), per = (Z0 + FAR_) * 128 / 88 * k, h = per / 2, top = 8.5f + (y0 - 8.5f) * k + lift, half = half_(-z) + 1, ex = cam.eye.x / 4096.f, X0 = x0 * k; e_bind(t); int n = 0;
    for (int i = (int)floorf((ex - half - X0) / per); X0 + i * per < ex + half; i++) { V3 p = v3(F(X0 + (i + .5f) * per), F(top - h / 2), F(-z)); e_poly(31, 0, F_BACK); e_quad(p, F(per), F(h), 0, 0, 512, 256, 0, 0xffffff, 31, 0); if (at && n < 3) at[n++] = p; } if (at && n < 3) at[n].z = 1;
}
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
    for (int i = 0; i < 18; i++) { int l = (frameno + i * 31) % 90, c = (frameno + i * 31) / 90; float z = -5 - (float)((i * 7 + c * 5) % 24), x = ex + ((i * 37 + c * 53) % 100 - 50) * .01f * 2 * half_(z); int al = sinq(l * 182) * 26 >> 12; if (al > 1) halo(v3(F(x), F(bgy(z) + wave_(x, z) + .08f), F(z)), F(.55f), 0xffffff, al, 0); }
}
static void faritem(int M, float x, float y, float z, float s, int yw, int roll, int wind) { if (!mdl[M]) return; Mtx w; m_euler(&w, v3(F(x), F(y), F(z)), 0, yw, roll, F(s)); w.m[3] += mulq(F(s), wind); if (e_seen(v3(F(x), F(y + 2 * s), F(z)), F(4.5f * s))) { float ed = e_detail; e_detail *= .42f; e_model(mdl[M], mtx[M], &w, 0, 31, F_FOG); e_detail = ed; } }
static void yonder(void) {
    float ex = cam.eye.x / 4096.f; int t = theme, in = t == 0 || t == 4; const Band *b = SKY[t][night]; int last = 0; while (!in && last < 4 && b[last].t < 1) last++; u32 air = in ? t == 0 ? night ? 0x40386c : 0xe0b080 : night ? 0x1c2048 : 0x3a3048 : b[last].c;
    e_fog(air, F(cam.eye.z / 4096.f + 4), F(cam.eye.z / 4096.f + 46), in ? 62 : night ? 74 : 60); lights(0); e_shine(0, 4096);
    if (t == 3) seaout(ex); else if (t != 2) {      // the floor
        static const float Z[] = { 0, -8, -15, -24, -36 }; float o = floorf(ex / 4) * 4; Mtx m; m_yaw(&m, v3(F(o), 0, 0), 0, ONE); e_world(&m); e_bind(tgr[L_TOP]); e_poly(31, 0, F_FLAT | F_TWO | F_FOG); GFX_BEGIN = GL_QUADS; u32 c = rgba_(in ? 0xd0d0d0 : night ? theme == 1 ? 0x889098 : 0xb0b0b8 : 0xf0f0f0, 255);
        for (int j = 0; j < (in ? 2 : 4); j++) { float z0 = j ? Z[j] : bz_, z1 = in && j ? -17.2f : Z[j + 1], w = half_(z1) + 4; for (float x = floorf((ex - w - o) / 8) * 8; x < ex + w - o; x += 8) { e_vtxf(x, bgy(z0), z0, x / 4, -z0 / 4, c); e_vtxf(x + 8, bgy(z0), z0, x / 4 + 2, -z0 / 4, c); e_vtxf(x + 8, bgy(z1), z1, x / 4 + 2, -z1 / 4, c); e_vtxf(x, bgy(z1), z1, x / 4, -z1 / 4, c); } }
    }
    for (int i = 0; i < FARS[t].n; i++) { const Far_ *q = FARS[t].l + i; float w = half_(q->z) + 4.2f * q->s; for (int k = (int)ceilf((ex - w - q->x + bgx_) / PERIOD); q->x - bgx_ + k * PERIOD < ex + w; k++) {
        float x = q->x - bgx_ + k * PERIOD, y = bgy(q->z) + q->dy; int M = q->m, wd = M == X_tree || M == X_sunflower || M == X_palm || M == X_pine || M == X_bush || M == X_tulips ? sinq(frameno * 120 + i * 5000 + k * 900) / (M == X_pine ? 80 : 44) : 0; faritem(M, x, y, q->z, q->s, 0, 0, wd);
        if (M == X_cottage || M == X_cabin || M == X_cottage2) puffs(x + .95f * q->s, y + 5.1f * q->s, q->z - .3f, i, night ? 0x7080b0 : 0xffffff);
        if (murky()) for (unsigned j = 0; j < sizeof LAMPS / sizeof *LAMPS; j++) if (LAMPS[j].m == M) halo(v3(F(x + LAMPS[j].x * q->s), F(y + LAMPS[j].y * q->s), F(q->z + 1.f)), F(LAMPS[j].w * q->s * 1.3f), LAMPS[j].c, 14, F(.6f)); } }
    if (t == 3) {      // sails, and a whale that comes up now and then
        for (int i = 0; i < 3; i++) { static const float BZ[3] = { -11, -29, -17 }, BS[3] = { .85f, 1.5f, 1.0f }; float per = 90, x = fmodf(i * 34 + (i & 1 ? -1 : 1) * frameno * .009f - ex + 9000, per) - per / 2 + ex; faritem(X_boat, x, bgy(BZ[i]) + wave_(x, BZ[i]) - .25f, BZ[i], BS[i], i & 1 ? 16384 : 0, sinq(frameno * 190 + i * 9000) / 11, 0); }
        int q = frameno % 1100; if (q < 150 && mdl[X_whale]) { float f = q / 150.f, x = ex + 9 - ((frameno / 1100) % 3) * 8 - f * 5, z = -15; Mtx m; m_euler(&m, v3(F(x), F(bgy(z) - 2.3f + 3.4f * sinf(f * 3.1416f)), F(z)), (int)((f - .5f) * 9000), -5200, 0, F(1.5f)); a_tick(&whale_, 110); e_actor(&whale_, mtx[X_whale], &m, 0, 31, F_FOG); if (q > 14 && q < 40) for (int j = 0; j < 6; j++) sprite(3, v3(F(x + (j - 2.5f) * .5f), F(bgy(z) + (q - 14) * .07f - (q - 14) * (q - 14) * .0022f + (j & 1) * .3f), F(z + 1)), F(.5f), 0xd8f4ff, 28, 0); }
    }
    if (!night && !in) { if (t == 1 || t == 2) { float per = 140, x = fmodf(frameno * .012f + 30 - ex * .55f + 7000, per) - 60; faritem(X_balloon, ex + x, t == 2 ? 7.5f + .5f * sinf(frameno * .01f) : 6.5f + .5f * sinf(frameno * .01f), -33, 1.7f, frameno * 14, sinq(frameno * 60) / 60, 0); } birds(ex, -44, 6, t == 3 ? 0xffffff : t == 2 ? 0x5c3068 : 0x3c5080, 13); }
    if (t == 1 && !night) for (int i = 0; i < 9; i++) { int l = (frameno * 2 + i * 97) % 700; float z = -5 - i % 4 * 4, w = half_(z) * 2; sprite(2, v3(F(ex - w / 2 + fmodf(i * w * .37f + l * .012f, w)), F(bgy(z) + 9 - l * .014f + .4f * sinf(l * .03f + i)), F(z)), F(.32f), i & 1 ? 0xff9cc0 : 0x90e050, 26, l * 160 + i * 5000); }      // petals and leaves on the wind
    lights(0);
}
static void behind(void) {
    int in = theme == 0 || theme == 4; e_poly(31, 0, F_BACK | F_FLAT | F_TWO); Mtx m; m_yaw(&m, v3(cam.eye.x, cam.eye.y, cam.eye.z - 100 * ONE), 0, ONE);
    if (stage == BOSS) { e_poly(31, 0, F_BACK); e_bind(thall); float d = 34; int s = SIZE(512, d); V3 p = screen_(160, 128 - 38, d); e_quad(p, s, s / 2, 0, 0, 512, 256, 0, 0xffffff, 31, 0);
        static const float FL[][3] = { { -13.2f, 5.9f, 3.4f }, { -8.4f, 5.9f, 3.4f }, { 8.4f, 5.9f, 3.4f }, { 13.2f, 5.9f, 3.4f }, { -6.5f, 11.8f, 5 }, { 6.5f, 11.8f, 5 }, { -2.9f, 3.5f, 2.6f }, { 2.9f, 3.5f, 2.6f } };      /* every flame in the picture flickers */
        for (int i = 0; i < 8; i++) { float k = s / 4096.f / 32, f = .86f + .10f * sinf(frameno * .21f + i * 2.1f) + .07f * sinf(frameno * .37f + i); V3 q = v3(p.x + F(FL[i][0] * k), p.y + F((128 - 200) / 16.f * k + FL[i][1] * k), p.z + 400); halo(q, F(FL[i][2] * k * f), 0xff9c40, 13, 0); halo(q, F(FL[i][2] * k * f * .4f), 0xffd890, 12, 0); }
        return; }
    if (!in) {
        const Band *b = SKY[theme][night]; e_bind(-1); e_world(&m); GFX_BEGIN = GL_QUADS; float up = 3.5f * 100 / FAR_ + 1, dn = 12 * 100.f / FAR_; for (int i = 0; i < 4 && b[i].t < 1; i++) { float y0 = up - b[i].t * dn * .729f, y1 = up - b[i + 1].t * dn * .729f; u32 c = rgba_(b[i].c, 255), d = rgba_(b[i + 1].c, 255); vq(-70, y1, 0, d); vq(70, y1, 0, d); vq(70, y0, 0, c); vq(-70, y0, 0, c); if (b[i + 1].t >= 1) { vq(-70, up - dn - 6, 0, d); vq(70, up - dn - 6, 0, d); vq(70, y1, 0, d); vq(-70, y1, 0, d); } }
        if (night) for (int j = 0; j < 46; j++) { int x = (j * 7919 & 1023) * 340 / 1024 - 10, y = (j * 5077 & 1023) * 118 / 1024; V3 p = screen_(x, y, 99); e_poly(31, 0, F_ADD | F_BACK); int q = j % 5 ? 8 : 9, s = SIZE(3 + j % 4 + (q == 9 ? 7 : 0), 99) + (sinq(frameno * 160 + j * 3000) >> 1); e_bind(tfx); e_quad(p, s, s, q % 4 * 16, q / 4 * 16, q % 4 * 16 + 16, q / 4 * 16 + 16, 0, 0xf0f4ff, 20 + j % 10, 0); }
        static const short OX[6] = { 0, 214, 176, 222, 0, 220 }, OY[6] = { 0, 0, 22, 2, 0, 0 }; e_poly(31, 0, F_BACK); e_bind(torb + (night ? 2 : theme == 2 ? 1 : 0)); int s = SIZE(night ? 84 : 96, 98); e_quad(screen_(OX[theme] + 44, OY[theme] + 36, 98), s, s, 0, 0, 64, 64, 0, 0xffffff, 31, 0);
        e_bind(tcloud + night); for (int i = 0; i < 6; i++) { static const short CY[6] = { 34, 70, 18, 58, 44, 84 }, CW[6] = { 96, 60, 74, 88, 54, 46 }; int per = 470, x = ((i * 83 + frameno / 9 - g.cam / 16) % per + per) % per - 70, k = i % 3, u = !night && theme == 2 ? 32 : 0; V3 p = screen_(x, CY[i] - g.camy / 16, 96); e_poly(31, 0, F_BACK); e_quad(p, SIZE(CW[i], 96), SIZE(CW[i] / 2, 96), u, k * 16, u + 32, k * 16 + 16, 0, 0xffffff, 31, 0); }
        bgpic(tfar, 66, 66, -30, 32.5f, 0, 0); if (theme == 2) bgpic(tnear, 40, 22, -10, 20.5f, 0, 0);
    } else { V3 at[3] = { { 0 } }; bgpic(tfar, 17, 66, -30, 32.5f, 2.4f, at); if (theme == 4) for (int i = 0; i < 3 && at[i].z < 0; i++) for (int j = 0; j < 3; j++) { float per = 128 * 39 / 88.f, f = .85f + .12f * sinf(frameno * .23f + i * 2 + j * 4) + .08f * sinf(frameno * .39f + j); V3 q = v3(at[i].x + F((j / 3.f - .5f) * per), at[i].y + F((128 - 108) / 256.f * per / 2), at[i].z + 800); halo(q, F(9 * f), 0xff9038, 12, F(1)); halo(q, F(3.2f * f), 0xffc878, 13, F(1.1f)); } }
    yonder();
}
// the soft shadow under whoever moves, on the ground below him and no further than its edge
static void shadow(int X, int y, int w) {
    if (tilted) return; int c = X >> 4, r = (y + 8) >> 4; while (r < ROWS && !(KINDS[C_(c, r)] & (SOLID | THIN))) r++; if (r >= ROWS || r * 16 - y > 130) return; int d = r * 16 - y, a = 120 - CLAMP(d, 0, 90); float R = w / 16.f * (1 - CLAMP(d, 0, 90) / 200.f), x0 = X / 16.f - R, x1 = X / 16.f + R, q0 = 0, q1 = 1; if (a < 8) return;
    int cl = (int)floorf(x0), cr = (int)floorf(x1); while (cl < c && !((KINDS[C_(cl, r)] & (SOLID | THIN)) && !(KINDS[C_(cl, r - 1)] & SOLID))) cl++; while (cr > c && !((KINDS[C_(cr, r)] & (SOLID | THIN)) && !(KINDS[C_(cr, r - 1)] & SOLID))) cr--; if (x0 < cl) q0 = (cl - x0) / (2 * R), x0 = cl; if (x1 > cr + 1) q1 = 1 - (x1 - cr - 1) / (2 * R), x1 = cr + 1;
    e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, v3(c * ONE, WY(r * 16) + 60, 0), 0, ONE); e_world(&m); GFX_BEGIN = GL_QUADS; u32 k = (u32)a << 24 | 0x301008; float t0 = .74f, t1 = .51f, s0 = .26f + q0 * .23f, s1 = .26f + q1 * .23f, D = MIN(R * .62f, .46f); x0 -= c; x1 -= c; e_vtxf(x0, 0, D, s0, t1, k); e_vtxf(x1, 0, D, s1, t1, k); e_vtxf(x1, 0, -D, s1, t0, k); e_vtxf(x0, 0, -D, s0, t0, k);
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
        a_play(a, 8, 2); a_tick(a, 60); yaw += (0 - yaw) / 3; int k = t < 8 ? t * 110 : 880, sx = ONE + k, sy = ONE + k * 3 / 4; if (t < 14) x += t & 2 ? 1 : -1; model(&m, x, y, F(.25f), yaw, 0, s, 12); m_scale(&m, sx, sy, sx); lights(t < 5 ? 2 : 0); e_actor(a, tcat, &m, 20, 31, F_BRIGHT); e_part(a->m, 5); e_part(a->m, 6); lights(0);
    } else if (pit_) {
        int q = t - 24; y = MIN(y, 262) + (q * q * 5 - q * 150) / 16; int roll = -(g.face ? -1 : 1) * q * 620; a_play(a, q % 30 < 15 ? 18 : 5, 5); a_tick(a, 230); model(&m, x, y, F(.6f) + MIN(q, 60) * 130, yaw += 160, roll, s + MIN(q, 50) * 14, 12); lights(0); e_actor(a, tcat, &m, 20, 31, F_BRIGHT); e_part(a->m, 7 + (t / 7 & 1)); e_part(a->m, 6); e_part(a->m, 10);
    } else {
        a_play(a, 9, 4); int ko = a->pos >> 9; a_tick(a, ko < 13 ? 150 : 176); ko = a->pos >> 9; yaw += ((g.face ? -5200 : 5200) - yaw) / 6; shadow(x, y, ko > 74 ? 15 : 10); model(&m, x, y, 0, yaw, 0, s, 0); lit(0, x, y); e_actor(a, tcat, &m, 20, 31, F_BRIGHT); int eye = ko < 13 ? 5 : ko < 57 ? 7 + (ko / 4 & 1) : ko < 74 ? 2 : 9; e_part(a->m, eye); e_part(a->m, 6); if (ko > 74) e_part(a->m, 10);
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
    Mtx m; if (roll) model(&m, x, y, 0, catyaw(), roll, s, 11); else where(&m, x, y, Z_, catyaw(), s);
    { static int wz; wz += ((g.wall ? F(.80f) : 0) - wz) / 3; if (ABS(wz) > 60) m.m[11] += wz; }      /* on a wall he hangs at its front edge, where one sees all of him */
    if (sy != ONE) m_scale(&m, sx, sy, sx);
    if (g.pounce && !g.spin) for (int i = 0; i < 6; i++) { int h = 14 + ((i * 7 + frameno / 2) % 5) * 7; e_bind(tfx); e_poly(31, 0, F_ADD | F_FLAT); e_quad(v3(WX(g.X + 8 - 11 + i * 9 / 2), WY(g.Y - 4 - h / 2), i & 1 ? 1500 : -1500), 800, h << 8, 0, 32, 16, 48, 0, 0xfff0c0, 18, 0); }      // the wind of the drop
    lit(g.stop > 3 ? 2 : g.power ? 1 : 0, x, y); e_actor(a, tcat, &m, 20, 31, F_BRIGHT); if ((blinkt += e_rate) > 190) blinkt = 0; int eye = eyes ? eyes : an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 4 ? 2 : blinkt < 7 ? 3 : 1; e_part(a->m, eye); e_part(a->m, 6);
    if (g.stop) { int k = 7 - g.stop; dotsprite(11, x + (g.face ? -8 : 8), y - 13, F(.8f), 2300 + k * 260, k < 3 ? 0xffffff : 0xffe050, 31 - k * 3, k * 900); }
    if (g.power) { V3 o; a_bone(a, &m, 3, v3(0, 3400, 3480), &o); Mtx w; m_euler(&w, o, 2600, yaw, 1500, mulq(s, 2100)); e_model(mdl[X_yarn], mtx[X_yarn], &w, 21, 31, F_BRIGHT); } lights(0);
}
static const short FSC[10] = { 0, 4200, 4000, 4700, 4300, 4300, 4300, 4600, 4900, 3700 }; static short fyaw[NE]; static u8 fan[NE];
static const Model *foem(int t) { return mdl[X_mouse + t - 1]; }
static void drawfoe(int i, int run) {
    Ent *e = &g.ent[i]; int t = e->t, an = 0, sp = 128, yw = e->d > 0 ? 6900 : -6900, x = e->x + 8, y = e->y + 16; Mtx w; if (t == E_NONE) return;
    if (t == E_LIFE) { int s = F(1.15f) + sinq(frameno * 500) / 14; e_poly(31, 0, F_FLAT); e_bind(tface); e_quad(v3(WX(x), WY(y - 8), 0), s, s, 0, 0, 64, 64, sinq(frameno * 260) / 8, 0xffffff, 31, 0); if (e->st) shadow(x, y, 8); return; }
    if (t == E_MILK || t == E_TUNA || t == E_YARN || t == E_BALL) { static const u8 K[] = { X_milk, 0, X_yarn, X_tuna, X_yarn }; int k = K[t - E_MILK], ro = t == E_YARN || t == E_BALL ? (x + y) * (e->d < 0 ? 260 : -260) : 0, s = t == E_MILK ? 6400 : t == E_TUNA ? 6000 : t == E_BALL ? 3000 : 3900; shadow(x, y, 8); model(&w, x, y, 0, t == E_MILK || t == E_TUNA ? frameno * 220 : 0, ro, s, t == E_BALL ? 5 : 7); e_model(mdl[k], mtx[k], &w, 0, 31, F_BRIGHT); return; }
    if (t == E_POP) { model(&w, x, y, 0, frameno * 1500, 0, 4700, 0); put_(X_fish, &w, F_BRIGHT); return; }
    if (t == E_CHEESE || (t == E_GONE && e->was == E_CHEESE)) { shadow(x, y, 9); model(&w, x, y + 1, 0, 2600, frameno * (e->d < 0 ? 900 : -900), 8800, 9); e_model(mdl[X_cheese], mtx[X_cheese], &w, 0, 31, F_BRIGHT); return; }
    if (t == E_PUFF) { for (int j = 0; j < 4; j++) { int q = j * 8192 + 3000, d = 3 + e->tm / 3; dotsprite(1, x + (cosq(q) * d >> 12), y - 8 + (sinq(q) * d >> 12), F(.5f), 2200 + e->tm * 130, 0xffffff, 31 - e->tm * 3 / 2, q); } return; }
    int gone = t == E_GONE; if (gone) t = e->was; if (t < 1 || t > 9 || !foem(t)) return; Actor *a = &foe_[i]; const Model *mo = foem(t); int s = FSC[t], tex = mtx[X_mouse + t - 1], KO = mo->nanim - 1;
    if (a->m != mo || (e->age < 2 && !gone)) a->m = mo, a->anim = a->pos = a->blend = 0, fyaw[i] = yw;
    if (gone) {      // beaten: the blow flattens him and turns him towards us; then he sails off in one slow somersault with all paws out and his eyes crossed, stars behind him, and drops out of the picture
        int k = e->tm, sx = ONE, sy = ONE, z = F(.3f) + MAX(0, k - 6) * 120; if (k < 14) { int q = sinq(MIN(k, 14) * 1170) * (k < 7 ? 5 : 3) / 10; if (k < 7) sx += q, sy -= q; else sx -= q / 2, sy += q / 2; } fyaw[i] += (e->d * 1700 - fyaw[i]) / 5;
        a->anim = KO; a->blend = 0; a->pos = MIN(k * 3 / 4, 47) << 8; model(&w, x, y, z, fyaw[i], -e->d * (k < 8 ? 0 : (k - 8) * 520), s + MIN(k, 60) * 8, 9); m_scale(&w, sx, sy, sx); lit(k < 4 ? 2 : 0, x, y); e_actor(a, tex, &w, 20, 31, F_BRIGHT); e_part(mo, 1); lights(0);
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
    lit(lk, x, y); model(&w, x, y, 0, fyaw[i], roll, s, 9); if (sy != ONE || sx != ONE) m_scale(&w, sx, sy, sx); e_actor(a, tex, &w, 20, 31, F_BRIGHT); if (t == E_DOG && (e->st == 4 || e->st == 2)) e_part(mo, 1); lights(0);
}
// black, but for a round hole of R dots about a place of the stage
static void hole(int x, int y, int R) {
    if (R >= 330) return; e_poly(31, 0, F_FLAT | F_TWO); e_bind(-1); int z = 10 * ONE, k = divf32(cam.eye.z - z, cam.eye.z);      /* nearer than every flake of snow */ Mtx m; V3 e = cam.eye; m_yaw(&m, v3(e.x + mulq(WX(x) - e.x, k), e.y + mulq(WY(y) - e.y, k), z), 0, k); e_world(&m); GFX_COLOR = 0; GFX_BEGIN = GL_QUADS; int r = R * 256, o = 520 * 256;
    for (int i = 0; i < 40; i++) { int a = i * 32768 / 40, b = (i + 1) * 32768 / 40, ca = cosq(a), sa = sinq(a), cb_ = cosq(b), sb = sinq(b); e_vtx(mulq(ca, r), mulq(sa, r), 0); e_vtx(mulq(ca, o), mulq(sa, o), 0); e_vtx(mulq(cb_, o), mulq(sb, o), 0); e_vtx(mulq(cb_, r), mulq(sb, r), 0); }
}
// water: a surface that reaches back as far as the ground does, and a clear front with light playing in it. A pit without water just gets darker and darker
static const u32 WAVE[6][4] = { { 0 }, { 0xd8f6ff, 0x68c8ff, 0x2088e8, 0x0c4498 }, { 0 }, { 0xd8f6ff, 0x58c0f8, 0x1880e0, 0x0a3c88 }, { 0xecffc8, 0x90dc70, 0x3c9850, 0x123c30 }, { 0xffffff, 0xa8e4ff, 0x58acec, 0x2058a0 } };
#define WET (WAVE[theme][0] && stage != BOSS)
#define SURF (16 - 233 / 16.f)
static float swell(float x, float z) { return SURF + .060f * sinf(x * 1.5f + frameno * .045f + z) + .040f * sinf(x * 2.7f - frameno * .06f + z * 2) + .025f * sinf(x * .6f + z * 3.1f + frameno * .035f); }
static void water(int c0, int c1) {
    u32 c[4]; for (int i = 0; i < 4; i++) c[i] = night ? times(WAVE[theme][i], NIGHT[theme]) : WAVE[theme][i];
    for (int x = c0; x < c1; x++) if (!S_(x, ROWS - 1)) {
        int a = x; while (x < c1 && !S_(x, ROWS - 1)) x++; int n = (x - a) * 2; Mtx m; m_yaw(&m, v3(a * ONE, 0, 0), 0, ONE); e_world(&m); float W = x - a;
        if (!WET) { u32 k = theme == 2 ? night ? 0x100c30 : 0x3c1848 : night ? 0x080410 : 0x200a08; e_bind(-1); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; vq(0, .8f, BK + .02f, rgba_(k, 255)); vq(W, .8f, BK + .02f, rgba_(k, 255)); vq(W, 4.2f, BK + .02f, rgba_(k, 0)); vq(0, 4.2f, BK + .02f, rgba_(k, 0)); vq(0, -3, BK + .02f, rgba_(k, 255)); vq(W, -3, BK + .02f, rgba_(k, 255)); vq(W, .8f, BK + .02f, rgba_(k, 255)); vq(0, .8f, BK + .02f, rgba_(k, 255));
            vq(0, 0, .48f, rgba_(k, 235)); vq(W, 0, .48f, rgba_(k, 235)); vq(W, 2.6f, .48f, rgba_(k, 0)); vq(0, 2.6f, .48f, rgba_(k, 0)); continue; }
        /* behind and below it is deep; the surface is a grid that heaves, darker towards the back, with two sheets of light that wander against each other; then the clear front, rays of light in it, and the bright edge where the surface meets it */
        static const float Z[5] = { .47f, -.25f, -1.05f, -1.95f, BK }; e_bind(-1); e_poly(31, 0, F_FLAT | F_TWO | F_BRIGHT); GFX_BEGIN = GL_QUADS; vq(0, -3, BK, rgba_(c[3], 255)); vq(W, -3, BK, rgba_(c[3], 255)); vq(W, SURF - .12f, BK, rgba_(c[2], 255)); vq(0, SURF - .12f, BK, rgba_(c[2], 255));
        for (int l = 0; l < 2; l++) { e_bind(twater_); e_poly(31, 0, l ? F_FLAT | F_TWO | F_ADD : F_FLAT | F_TWO | F_BRIGHT); GFX_BEGIN = GL_QUADS; float u = frameno * (l ? -.0013f : .0009f), v = frameno * (l ? -.0004f : .0007f), k = l ? .27f : .19f;
            for (int r = 0; r < 4; r++) { float z0 = Z[r], z1 = Z[r + 1]; u32 f = l ? rgba_(c[0], 80 - r * 12) : rgba_(mix8(mix8(c[1], 0xffffff, 6), c[2], r * 7), 255), b = l ? rgba_(c[0], 68 - r * 12) : rgba_(mix8(mix8(c[1], 0xffffff, 6), c[2], r * 7 + 7), 255); for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, A = a + p, B = a + q, h = l ? .01f : 0; e_vtxf(p, swell(A, -z0) + h, z0, A * k + u, -z0 * k + v, f); e_vtxf(q, swell(B, -z0) + h, z0, B * k + u, -z0 * k + v, f); e_vtxf(q, swell(B, -z1) + h, z1, B * k + u, -z1 * k + v, b); e_vtxf(p, swell(A, -z1) + h, z1, A * k + u, -z1 * k + v, b); } } }
        e_bind(-1); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, y0 = swell(a + p, -.47f), y1 = swell(a + q, -.47f), z = .48f; vq(p, -3, z, rgba_(c[3], 235)); vq(q, -3, z, rgba_(c[3], 235)); vq(q, y1, z, rgba_(c[1], 120)); vq(p, y0, z, rgba_(c[1], 120)); }
        e_poly(30, 0, F_ADD | F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int i = 0; i < W * .9f; i++) { float p = .5f + fmodf(i * 1.17f + .25f * sinf(frameno * .008f + i * 2) + 100, W - 1), wd = .20f + .10f * sinf(i * 2.3f + frameno * .017f), y = SURF - .08f, z = .485f; int al = 24 + 18 * sinf(i * 1.7f + frameno * .031f); u32 h = rgba_(c[0], al), e = rgba_(c[0], 0); for (int q = -1; q < 2; q += 2) { vq(p - .4f, -1.3f, z, e); vq(p - .4f + q * wd * 1.5f, -1.3f, z, e); vq(p + q * wd, y, z, e); vq(p, y, z, h); } }      /* rays that fade away to both sides */
        e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int i = 0; i < n; i++) { float p = i / 2.f, q = p + .5f, A = a + p, B = a + q, y0 = swell(A, -.47f), y1 = swell(B, -.47f), z = .49f, h0 = .07f + .025f * sinf(A * 3.1f + frameno * .05f), h1 = .07f + .025f * sinf(B * 3.1f + frameno * .05f); vq(p, y0 - h0, z, rgba_(c[0], 0)); vq(q, y1 - h1, z, rgba_(c[0], 0)); vq(q, y1 + .012f, z, rgba_(c[0], 215)); vq(p, y0 + .012f, z, rgba_(c[0], 215)); }
        for (int i = 0; i < W * .6f + 1; i++) { int l = (frameno + i * 37) % 80, r = (frameno + i * 37) / 80 + a; float x = fmodf(i * 1.7f + r * .77f, W), z = .2f - (float)((i * 5 + r * 3) % 28) * .1f; int al = sinq(l * 204) * 24 >> 12; if (al > 1) halo(v3(F(a + x), F(swell(a + x, -z) + .03f), F(z)), F(.34f), 0xffffff, al, 0); }
    }
    e_poly(31, 0, F_FLAT);
}
static void torch(V3 p, int i, int s) {      // a flame of four tongues with a white heart, a ball of warm light round it, and sparks that fly up. s: Q12
    int fl = (sinq(frameno * 450 + i * 7000) >> 4) + (sinq(frameno * 785 + i * 3000) >> 5); halo(p, mulq(F(9.f) + fl * 3, s), 0xff8030, 10, F(.2f)); halo(p, mulq(F(4.2f) + fl * 2, s), 0xffa848, 17, F(.3f));
    for (int j = 0; j < 4; j++) { static const u32 K[4] = { 0xff6a18, 0xffa01c, 0xffd840, 0xfffce0 }; static const s16 H[4] = { 5000, 4000, 2950, 1900 }; int h = mulq(H[j] + (sinq(frameno * 550 + i * 6000 + j * 9000) >> 3) * (4 - j) / 4, s), c = 13 + (frameno / 6 + j + i) % 3; V3 q = v3(p.x + (sinq(frameno * 350 + j * 8000 + i * 3000) >> 6), p.y - mulq(F(.42f), s) + h / 2, p.z + 60 + j * 60); e_bind(tfx); e_poly(31, 0, F_FLAT); e_quad(q, h * 5 / 8, h, c % 4 * 16, c / 4 * 16, c % 4 * 16 + 16, c / 4 * 16 + 16, 0, K[j], 31, 0); }
    halo(p, mulq(F(1.7f) + fl, s), 0xffe890, 16, F(.4f));
    for (int j = 0; j < 4; j++) { int l = (frameno + j * 37 + i * 29) % 128; glow(8, v3(p.x + (sinq(l * 300 + j * 9000 + i * 5000) >> 4), p.y + F(.3f) + l * 52, p.z + 200), 520 - l * 2, 0xffc850, MIN(30, 128 - l), 0); }
}
static void drawprops(void) {
    int cx = g.cam + 160, dark = night || theme == 4; e_poly(31, 0, 0); lights(0); e_shine(0, 4096);
    for (int i = 0; i < nprop; i++) {
        const int k = prop[i].m, M = PROPS[theme][k].m, s = PROPS[theme][k].s; if (ABS(prop[i].x - cx) > 176 + PROPS[theme][k].w / 2 || !mdl[M] || (prop[i].x >> 4 >= lo_) != 1 || prop[i].x >> 4 >= hi_) continue;
        V3 p = v3(WX(prop[i].x) + PROPS[theme][k].x, WY(prop[i].y), PROPS[theme][k].z); Mtx w; m_yaw(&w, p, 0, s); m_scale(&w, ONE, ONE, PROPS[theme][k].flat); int wind = M == X_tree || M == X_sunflower || M == X_palm || M == X_pine || M == X_bush || M == X_tulips ? sinq(frameno * 130 + i * 5000) / (M == X_pine ? 90 : 46) : 0; w.m[3] += mulq(s, wind);
        e_model(mdl[M], mtx[M], &w, 0, 31, theme == 4 && !night ? 0 : 0);
        if (M == X_torchpost) torch(v3(p.x, p.y + mulq(F(2.62f), s), p.z + F(.35f)), i, F(.62f)); else if (dark) for (unsigned j = 0; j < sizeof LAMPS / sizeof *LAMPS; j++) if (LAMPS[j].m == M) { V3 q = v3(p.x + mulq(F(LAMPS[j].x), s), p.y + mulq(F(LAMPS[j].y), s), p.z); int v = mulq(F(LAMPS[j].w), s) * 5 / 4; halo(q, v * 2 + (sinq(frameno * 90 + i * 4000) >> 4), LAMPS[j].c, 11, F(1.2f)); halo(q, v, LAMPS[j].c, 15, F(1.25f)); }
    }
    lights(0);
}
static void bell3(int X, int Y, int t) {      /* it swings and trembles when it has been rung, less and less */
    Mtx m; where(&m, X, Y, -F(.35f), 0, F(.95f)); if (t && t < 110) { int k = 110 - t; m.m[9] += sinq(t * 6200) * k / 110 / 26; m.m[3] += sinq(t * 6200) * k / 110 / 40; bell_.anim = 1; bell_.blend = 0; bell_.pos = MIN(t * 128 / 2, (24 << 8) - 1); lit(t < 5 ? 2 : 0, X, Y); } else bell_.anim = 0, bell_.pos = 0, bell_.blend = 0, lit(0, X, Y);
    e_actor(&bell_, mtx[X_bell], &m, 7, 31, F_BRIGHT); lights(0); if (t && t < 40) for (int i = 0; i < 2; i++) { int k = t - i * 9; if (k > 0 && k < 30) dotsprite(6, X, Y - 14, F(.5f), 1600 + k * 340, 0xfff0a0, 26 - k * 26 / 30, 0); }
}
static void drawthings(int c0, int c1, int run) {
    for (int x = MAX(c0, lo_); x < MIN(c1, hi_); x++) for (int y = 0; y < ROWS; y++) {
        int b = map[x * ROWS + y], X = x * 16 + 8, Y = y * 16 + 16; if (b < B_BOX || b == B_CEND + 1) continue; Mtx m;
        switch (b) {
            case B_BOX: case B_MILK: case B_LIFE: case B_YARN: case B_TUNA: { int f = (frameno + X) % 150, k = f < 12 ? sinq(f * 1365) / 16 : 0; model(&m, X, Y, 0, 0, 0, ONE + k, 8); e_model(mdl[X_boxq], mtx[X_boxq], &m, 7, 31, F_BRIGHT); break; }
            case B_USED: { int k = 0; for (int j = 0; j < 4; j++) if (g.bump[j].t && g.bump[j].c == x && g.bump[j].r == y) k = g.bump[j].t; int u = k ? sinq((14 - k) * 1170) : 0, q = k > 7 ? X_boxq : X_used; where(&m, X, Y, k ? 200 : 0, k ? sinq(k * 2340) / 3 : 0, ONE + u / 8); m.m[10] += u * 5 / 8; e_model(mdl[q], mtx[q], &m, 7, 31, F_BRIGHT); break; }
            case B_CRATE: where(&m, X, Y, 0, 0, ONE); e_model(mdl[X_crate], mtx[X_crate], &m, 7, 31, F_BRIGHT); break;
            case B_CRUMB: { int j = 0; for (int k = 0; k < 6; k++) if (g.cr[k].t && g.cr[k].c == x && g.cr[k].r == y) j = g.cr[k].t & 2 ? 1 : -1; where(&m, X + j, Y - 8, 0, 0, ONE); e_model(mdl[X_crumb3], mtx[X_crumb3], &m, 7, 31, F_BRIGHT); break; }
            case B_FISH: thing(X_fish, WX(X), WY(Y - 9) + (sinq(frameno * 300 + x * 4000) >> 5), 0, frameno * 220 + x * 1400, 6000, F_BRIGHT); break;
            case B_GOLD: { V3 p = v3(WX(X), WY(Y - 14) + (sinq(frameno * 220) >> 4), 0); thing(X_gold, p.x, p.y, p.z, frameno * 220, 8800, F_BRIGHT); halo(p, 15000 + (sinq(frameno * 250) >> 1), 0xffd860, 15, -F(.6f)); if (!(frameno & 15) && run) spark(P_STAR, X - 10 + (rnd() & 15), Y - 20 + (rnd() & 15), 0, 0, 16); break; }
            case B_SPRING: { int k = g.boing && g.spx == x && g.spy == y ? g.boing : 0, on = k > 0; coil_.anim = on; coil_.blend = 0; coil_.pos = on ? MIN(22 - k, 21) << 8 : 0; where(&m, X, Y, 0, 0, ONE); e_actor(&coil_, mtx[X_coil], &m, 7, 31, F_BRIGHT); break; }
            case B_BELL: bell3(X, Y, 0); break;
            case B_POST: where(&m, X, Y, -F(.45f), 0, ONE); e_model(mdl[X_post], mtx[X_post], &m, 7, 31, F_BRIGHT); { V3 p = v3(WX(X), WY(Y) + F(7.7f), 0); glow(9, v3(p.x, p.y, p.z + 3000), 9000 + (sinq(frameno * 200) >> 1), 0xfff4c0, 14, frameno * 40); } break;
            case B_SPIKES: where(&m, X, Y, 0, 0, ONE); e_model(mdl[X_spikes], mtx[X_spikes], &m, 7, 31, F_BRIGHT); break;
            case B_CIN: case B_COUT: case B_CEND: { int w = g.warpt && ABS(g.X + 8 - X) < 14, k = w && g.warpt > 14 ? sinq((g.warpt - 14) * 2600) / 7 : 0; where(&m, X, Y, 0, 0, F(1.12f)); m_scale(&m, ONE + k, ONE - k, ONE + k); e_model(mdl[X_carton3], mtx[X_carton3], &m, 7, 31, F_BRIGHT); break; }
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
        lights(g.kinv > 74 ? 2 : g.khp && g.khp < 5 && frameno & 8 ? 3 : 0); e_actor(a, mtx[X_king], &w, 22, 31, F_BRIGHT); if (m == K_DIZZY || m == K_OUCH) e_part(a->m, m == K_OUCH ? 1 : an == 9 ? 1 : 2 + (frameno / 7 & 1)); lights(0);
    }
    if (m == K_OUCH || m == K_DIZZY) for (int j = 0; j < 5; j++) { int o = frameno * 520 + j * 6554, low = an == 9 ? MIN(g.kmt - 34, 30) : 0; dotsprite(0, g.kx + 32 + (cosq(o) * 27 >> 12), (g.ky >> 4) - 6 + low + (sinq(o) * 6 >> 12), sinq(o) * 5 / 2, 2300, j & 1 ? 0xffd030 : 0xfff090, 31, o); }
    if (m == K_ROAR && g.kmt > 6 && g.kmt < 40) { int k = (g.kmt - 6) % 17; dotsprite(6, g.kx + 32, (g.ky >> 4) + 20, 3500, 3000 + k * 1100, 0xffffff, 26 - k, 0); }
}
static void weather(void) {                                             // snow on the hill, fireflies in the garden at night, dust in the light of the cellar
    if (theme == 5) for (int i = 0; i < 46; i++) { int d = 14 + i % 4 * 4, y = ((frameno * (3 + i % 3) / 6 + i * 53) % 220) - 14, x = (((i * 97 - g.cam * FAR_ / d / 2 + (sinq(frameno * 90 + i * 2700) >> 8)) % 360) + 360) % 360 - 20; V3 p = screen_(x, y, d); sprite(8, p, SIZE(3 + i % 3, FAR_), 0xffffff, 24, 0); }
    if ((theme == 1 && night) || theme == 4) for (int i = 0; i < 14; i++) { int per = 420, X = i * 131 % per, x = ((X - g.cam * 9 / 10 + (sinq(frameno * 50 + i * 4000) >> 7)) % per + per) % per - 50, y = 30 + i * 37 % 130 + (sinq(frameno * 70 + i * 7000) >> 8); int al = 12 + (sinq(frameno * 260 + i * 5000) >> 8); if (al < 2) continue; glow(8, screen_(x, y, 23), theme == 4 ? 700 : 1500, theme == 4 ? 0xffc890 : 0xd8ff70, MIN(al, 28), 0); }
}
// the picture goes closer to the cat while he sees stars, and while he dances
static float zoom_; static int zx_, zy_;
static void closer(void) {
    int on = g.dead ? dead_ > 6 && !pit_ : g.won > (stage == BOSS ? 10 : 50); if (on) zoom_ += (1 - zoom_) * .045f * e_rate; else zoom_ = 0; if (zoom_ < .004f) return;
    float q = zoom_ * (g.dead ? 1.15f : .85f), Z = 1 + q, X = (WX(g.X + 8) - cam.eye.x) / (4096 * 10.f), Y = (WY(g.Y + 2 + (g.dead ? fall_ : 0)) - cam.eye.y) / (4096 * 6.f) - cam.shifty / 4096.f; float k = zoom_; cam.shiftx = F(Z * X - X * (1 - k * .75f)); cam.shifty = F(Z * (Y + cam.shifty / 4096.f) - Y * (1 - k * .75f)); cam.tanv = F(6.f / FAR_ / Z);
}
static void drawworld(int run) {
    int cx = g.cam + 160, cy = g.camy + 96, sh = g.shake ? (g.tick & 1 ? g.shake : -g.shake) * 10 : 0; tilted = 0; flatcam(cx, cy, sh); closer(); e_begin(); e_tint(night ? NIGHT[theme] : 0xffffff); lights(0); behind(); e_poly(31, 0, F_FLAT);
    if (stage == BOSS) { tilted = 1; m_euler(&tiltm, v3(8 * ONE, ONE, 0), 0, 0, -(g.tilt / 2), ONE); }
    int c0 = (g.cam >> 4) - 2, c1 = (g.cam >> 4) + 23; if (stage == BOSS) c0 = -8, c1 = 24; drawground(c0, c1); if (stage != BOSS) drawprops(); drawthings(c0, c1, run); if (bellx) { if (stage != BOSS && bellx >= c0 && bellx < c1) bell3(bellx * 16 + 8, 224, MAX(1, bellt)); if (run && bellt < 999) bellt += e_rate; }
    if (stage == BOSS && g.kmode != K_OFF) drawking(run);
    for (int i = 0; i < NE; i++) if (g.ent[i].t) drawfoe(i, run);
    drawcat(dead_); if (stage != BOSS) water(c0, c1); weather();
    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) {
        int x = (b->x >> 4) + 4, y = (b->y >> 4) + 4, L = b->life, k = b->max, z = F(.55f); int al = L < 8 ? L * 4 - 1 : 31;
        if (b->t == P_DUST) dotsprite(1, x, y, z, 1100 + (k - L) * 130, 0xffffff, MIN(al, 22), (int)(b - bit) * 5000); else if (b->t == P_STAR) dotsprite(0, x, y, z, 900 + MIN(L, k - L) * 220, 0xffe858, 31, L * 900); else if (b->t == P_SHARD) dotsprite(2, x, y, z, 2000, b->of == B_CRUMB || b->of == B_CRATE ? 0xb8743c : SH[theme], 31, L * 1700); else if (b->t == P_DROP) dotsprite(3, x, y, z, 1900, 0xa0d8ff, 31, 0); else if (b->t == P_ZED) dotsprite(4, x, y, z, 1800 + (k - L) * 20, 0xffffff, al, 0);
        else if (b->t == P_NUM) { char s[8]; sprintf(s, "%d", b->vx * 10); hud_at(0); hud_text((b->x >> 4) - g.cam - 2, (b->y >> 4) - g.camy, s, b->vx >= 50); }
    }
}
// ------------------------------------------------------------------ while something loads: the place itself, painted, gliding by, its name over it, and Shaggy who runs along below towards the golden fish; when he has it, it begins
static int ln_, lfull_, lat_, lon_, lgo_, lpic_ = -1; static const char *lname_; static u32 ltick;
static void hillcam(void) { cam.eye = v3(0, F(1.55f), F(7)); cam.yaw = 0; cam.pitch = 0; cam.tanv = F(.42f); cam.shiftx = cam.shifty = 0; cam.near = 700; cam.far = 90 * ONE; e_focus = F(7); e_deep = 1; e_begin(); e_tint(0xffffff); }
static Actor lc_; static void loading(void) {
    static u32 last; u32 now_ = e_vbl(); if (!lon_ || now_ - last < 2) return; int step_ = MIN(now_ - last, 6); last = now_; ltick += step_; frameno += 2; int t = ln_ == BOSS ? 4 : ln_ < 0 ? 1 : STAGES[ln_].theme, n = ln_ >= 0 && ln_ < BOSS && ln_ & 1; hud_begin(); hillcam(); Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); if (!lc_.m) lc_.m = mcat, lc_.anim = 2;
    const Band *b = SKY[t][n]; e_bind(-1); e_world(&m); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; if (ln_ != BOSS && b[0].c) for (int k = 0; k < 4 && b[k].t < 1; k++) { float y0 = 18 - b[k].t * 22, y1 = 18 - b[k + 1].t * 22; u32 c = rgba_(b[k].c, 255), d = rgba_(b[k + 1].c, 255); vq(-34, y1, -31, d); vq(34, y1, -31, d); vq(34, y0, -31, c); vq(-34, y0, -31, c); if (b[k + 1].t >= 1) { vq(-34, -20, -31, d); vq(34, -20, -31, d); vq(34, y1, -31, d); vq(-34, y1, -31, d); } } else { vq(-34, -18, -31, 0xff301820); vq(34, -18, -31, 0xff301820); vq(34, 20, -31, 0xff100808); vq(-34, 20, -31, 0xff100808); }
    if (lpic_ >= 0) { float x = -fmodf(ltick * .022f, 66); if (ln_ == BOSS) x = -6; e_bind(lpic_); for (int i = 0; i < 3; i++) { e_poly(31, 0, F_BACK); e_quad(v3(F(x + 6 + i * 66), F(2.2f), F(-30)), F(66), F(33), 0, 0, 512, 256, 0, 0xffffff, 31, 0); if (ln_ == BOSS) break; } }
    { e_bind(-1); e_world(&m); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; vq(-34, -18, -29, 0xff180c0c); vq(34, -18, -29, 0xff180c0c); vq(34, -14, -29, 0xd8180c0c); vq(-34, -14, -29, 0xd8180c0c); vq(-34, -14, -29, 0xd8180c0c); vq(34, -14, -29, 0xd8180c0c); vq(34, -3.5f, -29, 0x00180c0c); vq(-34, -3.5f, -29, 0x00180c0c); }      /* darker below, where he runs */
    static float f; float want = lfull_ ? MIN(1.f, lat_ / (float)lfull_) : 0; if (lat_ < 2) f = 0; f += (want - f) * (1 - powf(.92f, step_)); float cx = -3.7f + 6.6f * f, cy = -1.15f; e_light(0, 1720, -3070, -2150, 0xfff8f0); e_light(1, -1500, 2600, -1500, 0x383848); e_amb(0xa0a0a0, 0x787880); e_shine(1500, 4096); e_poly(31, 0, F_FLAT);
    a_play(&lc_, f > .985f ? 6 : 2, 3); e_rate = 1; a_tick(&lc_, 150 * step_); m_yaw(&m, v3(F(cx), F(cy), 0), 7400, 2700); e_actor(&lc_, tcat, &m, 20, 31, 0); e_part(mcat, 1); e_part(mcat, 6);
    if (mdl[X_gold]) { V3 p = v3(F(3.9f), F(cy + .55f) + sinq(ltick * 230) / 12, 0); halo(p, F(2.4f), 0xffd860, 18, -F(.5f)); m_yaw(&m, p, ltick * 210, 6600); put_(X_gold, &m, 0); }
    for (int i = 0; i < 5; i++) { int a = (ltick + i * 9) % 45; sprite(1, v3(F(cx - .7f) - a * 120, F(cy + .08f) + a * 14, F(.1f)), 700 + a * 42, 0xffffff, MAX(0, 15 - a / 3), a * 300); }
    hud_word(128, 30, lname_, ui_width(lname_, 2) > 230 ? 26 : 34, 0xffd848, 200); e_end(); hud_end(); e_vsync(1); pics_++;
}
static void wrapped(int x, int y, int w, const char *s, u32 col) { char l[64], b[64]; int n = 0; l[0] = 0; for (;;) { int k = 0; while (s[k] && s[k] != ' ') k++; snprintf(b, sizeof b, "%s%s%.*s", l, l[0] ? " " : "", k, s); if (ui_width(b, 1) > w) { ui_ink(x, y + n++ * 16, l, col); snprintf(l, sizeof l, "%.*s", k, s); } else strcpy(l, b); if (!s[k]) break; s += k + 1; } ui_ink(x, y + n * 16, l, col); }
static const char *const TIPS[] = { "HOLD B OR Y TO RUN. RUNNING JUMPS GO FURTHER.", "THREE JUMPS IN A ROW WHILE YOU RUN: THE THIRD IS THE HIGHEST.", "JUMP AT A WALL AND PRESS A AGAIN: A WALL JUMP.", "DOWN IN THE AIR: A POUNCE. IT BREAKS CRATES.", "SOME CARTONS LEAD SOMEWHERE. STAND ON ONE AND PRESS DOWN.", "THREE GOLDEN FISH ARE HIDDEN IN EVERY STAGE.", "HOLD A ON A COIL TO FLY HIGHER.", "TOUCH THE CIRCLE DOWN HERE: YOUR SPARE ITEM DROPS.", "WITH THE YARN YOU CAN THROW. B OR Y DOES IT.", "A DOG THAT WAS HIT GETS UP AGAIN, AND HE IS ANGRY.", "50 FISH ARE ONE MORE LIFE." };
static int ready_ = -1, mapstay;      /* the stage whose pictures and models are still here; the map's are always */
static void load0(int n, const char *name, int files) {      // everything of the last place goes, and the little show begins
    static unsigned tip; if (!tip) tip = 1 + svcGetSystemTick() % 7; ui_panel("title.tx"); ui_center(128, 38, "DID YOU KNOW?", 1, 0xffd848); wrapped(34, 74, 190, TIPS[tip++ % (sizeof TIPS / sizeof *TIPS)], 0x283880); fade(-16); e_vsync(1); e_begin(); e_texreset(mark0); freeground(); pics_ += 8; sweep(); drop(); fade(0); ln_ = n; lname_ = name; lat_ = 0; lfull_ = files; lon_ = 1; lgo_ = e_vbl(); lpic_ = -1; ready_ = -1; e_busy = loading; loading();
}
static void load1(void) { lat_ = lfull_; int k = 0; while (e_vbl() - lgo_ < 50 || k++ < 4) { gspWaitForVBlank(); loading(); } e_busy = 0; for (int i = 0; i < 16; i += 2) { fade(-i); gspWaitForVBlank(); gspWaitForVBlank(); loading(); } lon_ = 0; fade(-16); e_begin(); if (!e_new) e_detail = MIN(e_detail, .62f); }
static int tx_(const char *n, int rep) { lat_++; return e_tex(n, rep); }
static const char *const NM[13] = { "HOUSE 1", "HOUSE 2", "GARDEN 1", "GARDEN 2", "ROOFTOPS 1", "ROOFTOPS 2", "HARBOR 1", "HARBOR 2", "SNOWY HILL 1", "SNOWY HILL 2", "CELLAR 1", "CELLAR 2", "THE RAT KING" };
static void stuff(int n, const char *name) {      // everything a stage shows
    load_stage(n); night = n < BOSS && n & 1; scenery(); if (ready_ == n) { king_.m = mdl[X_king]; return; } u8 want[NMDL] = { 0 }; int c = 0; for (int i = 0; i < nprop; i++) want[PROPS[theme][prop[i].m].m] = 1; for (const unsigned char *q = STAGES[n].foes; q[2] != 255; q += 4) if (q[2] && q[2] < 10) want[X_mouse + q[2] - 1] = 1; if (n == BOSS) want[X_king] = 1; else { for (int i = 0; i < FARS[theme].n; i++) want[FARS[theme].l[i].m] = 1; if (theme == 3) want[X_boat] = want[X_whale] = 1; if (!night && (theme == 1 || theme == 2)) want[X_balloon] = 1; } for (int i = 0; i < NMDL; i++) c += want[i] && !mdl[i];
    load0(n, name, c + 12); char b[24];
    #define NAME(...) (snprintf(b, sizeof b, __VA_ARGS__), b)
    int q = n == BOSS ? 6 : theme; if (n == BOSS) lpic_ = thall = tx_("hall.tx", 4); else { lpic_ = tfar = tx_(NAME("far%d%d.tx", theme, night), 5); if (theme == 2) tnear = tx_(NAME("near%d%d.tx", theme, night), 5); }
    tgr[L_FILL] = tx_(NAME("fill%d.tx", q), 3); tgr[L_TOP] = tx_(NAME("top%d.tx", q), 3); tgr[L_BRICK] = tx_(NAME("brick%d.tx", q), 3); tgr[L_PLANK] = tx_(NAME("plank%d.tx", q), 1); tgr[L_LIP] = tx_(NAME("lip%d.tx", q), 1); twater_ = tx_("wave.tx", 3);
    torb = tx_("sun.tx", 0); tx_("sunl.tx", 0); tx_("moon.tx", 0); tcloud = tx_("clouds.tx", 0); tx_("cloudn.tx", 0); for (int i = 0; i < NMDL; i++) if (want[i] && !mdl[i]) lat_++, need_(i); king_.m = mdl[X_king]; if (mdl[X_whale]) whale_.m = mdl[X_whale]; load1(); ready_ = n;
}
// ------------------------------------------------------------------ counters above, panel below
static int shown[8];
static void goldrow(int bits, int x, int y, int z, int step_) { for (int i = 0; i < 3; i++) ui_icon(bits >> i & 1 ? 1 : 10, x + i * step_, y, z, 0); }
static void panel0(void) { char b[24]; snprintf(b, sizeof b, "game%d.tx", theme); ui_panel(b); for (int i = 0; i < 8; i++) shown[i] = -1; static const char *const WN[6] = { "HOUSE", "GARDEN", "ROOFTOPS", "HARBOR", "CELLAR", "SNOWY HILL" }; if (stage == BOSS) strcpy(b, "THE RAT KING"); else sprintf(b, "%s %d", WN[theme], (stage & 1) + 1); ui_center(128, 14, b, 1, 0); ui_center(191, 166, "TOUCH TO DROP", 1, 0); ui_ink(18, 64, "GOLDEN FISH", 0xb85010); ui_ink(18, 136, "SCORE", 0xb85010); ui_ink(18, 162, "BEST", 0xb85010); }
static void counters(void) {
    if (dbg_on) { const char *h; for (int i = 0; i < 3; i++) if ((h = dbg_hint(i))) hud_at(0), hud_text(6, 26 + i * 15, h, 0), hud_at(1); }
    if (dbg_fly) { char a[24], b[24]; dbg_text(a, b); hud_at(0); hud_text(6, 6, a, 1); hud_at(2); hud_text(150, 6, b, 0); hud_at(1); return; }
    char b[16]; hud_at(0); hud_icon(0, 4, 3); sprintf(b, "X%02d", fishes); hud_text(22, 8, b, 0); hud_icon(5, 56, 2); sprintf(b, "X%02d", lives); hud_text(75, 8, b, 0); hud_at(1);
    if (stage == BOSS) for (int i = 0; i < 8; i++) hud_icon(i < g.khp ? 6 : 7, 60 + i * 17, 174); 
    for (int i = 0; i < 3; i++) hud_icon(i < g.hearts ? 6 : 7, 98 + i * 21, 3);
    hud_at(2); hud_icon(8, 204, 2); sprintf(b, "%03d", g.timer); hud_text(223, 8, b, g.timer < 60 ? 2 : 0); hud_at(1);
    int p = g.hidden ? 0 : CLAMP(g.X, 0, STAGES[stage].w * 16) * 206 / (STAGES[stage].w * 16); sub_icon(5, 16 + p, 27);
    if (shown[0] != gold) { shown[0] = gold; ui_hold(76, 42); ui_clear(12, 76, 104, 40); goldrow(gold, 16, 78, 32, 33); ui_show(); }
    if (shown[1] != score) { shown[1] = score; ui_hold(134, 46); ui_clear(60, 134, 56, 20); ui_num(64, 134, score * 10, 6, 1, 0); if ((u32)score > sv.best) sv.best = score; ui_clear(60, 160, 56, 18); ui_num(64, 160, sv.best * 10, 6, 1, 0); ui_show(); }
    if (shown[2] != g.item) { shown[2] = g.item; ui_hold(72, 86); ui_clear(150, 72, 84, 84); if (g.item) ui_icon(g.item == E_MILK ? 2 : g.item == E_YARN ? 3 : 4, 170, 91, 44, 0); ui_show(); }
}
static void restart(void) { begin(); memset(fyaw, 0, sizeof fyaw); a_reset(&cat_, 1); cat_.m = mcat; a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(foe_, NE); yaw = 6900; fall_ = pit_ = 0; area(); was_ = e_vbl(); }
static int pausemenu(void) {
    int k = 0; ui_clear(0, 0, 256, 192); sfx(S_COUNT); snd_volume(300); static const char *const O[3] = { "PLAY ON", "TRY AGAIN", "TO THE MAP" };
    for (int d = -1;; ) { if (d != k) { d = k; ui_hold(44, 140); ui_card(44, 52, 168, 126, 0x3070d8); ui_center(128, 60, "PAUSE", 2, 0xffd848); for (int i = 0; i < 3; i++) { int y = 86 + i * 29; ui_card(56, y, 144, 24, i == k ? 0xf09010 : 0x7088c0); ui_center(128, y + 8, O[i], 1, i == k ? 0xffffff : 0xc8d4f0); } ui_show(); }
        hud_begin(); counters(); hud_at(1); hud_text(106, 90, "PAUSE", 1); drawworld(0); picture(); e_input(); if (down & KEY_DOWN && k < 2) k++, sfx(S_COUNT); if (down & KEY_UP && k) k--, sfx(S_COUNT); if (tdown && ty > 84 && ty < 173 && tx > 52 && tx < 204) { k = MIN(2, (ty - 84) / 29); break; } if (down & KEY_START) { k = 0; break; } if (down & KEY_A) break; }
    snd_volume(1024); sfx(S_POWER); panel0(); was_ = e_vbl(); return k;
}
#ifdef HOOK
static void hook(void) { static int t; if (++t % 8) return; FILE *f = fopen("sdmc:/cmd.txt", "r"); if (!f) return; if (fscanf(f, "%d", &dbg_cmd) != 1) dbg_cmd = 0; fclose(f); remove("sdmc:/cmd.txt"); }
#endif
static int play(int n) {                                                   // 1 won, 0 back to the map, -1 no lives left
    gold = sv.gold[n]; g.check = 0; stuff(n, NM[n]); panel0(); restart(); music(n == BOSS ? M_BOSS : theme + 1); g.item = 0; int fd = 0, dt = 0, res = 9, open = 1; chn = 0; dead_ = 0;
    while (res == 9) {
        e_input(); keys = held; down &= 0xffff; if (tdown && tx > 136 && ty > 58) drop_item();
        if (down & KEY_START && !g.dead && !g.won && !g.warpt) { int k = pausemenu(); if (k == 2) { res = 0; break; } if (k == 1) { g.dead = 1; lives++; } down = 0; }
#ifdef HOOK
        hook(); if (dbg_cmd) { int c = dbg_cmd; dbg_cmd = 0; if (c == 99) g.won = 1; else if (c == 98) g.power = 1; else if (c == 97) g.mega = 540; else if (c == 96) g.khp = 1; else if (c == 95) g.khp = 0, g.kmode = K_DIZZY, g.kmt = 0; else if (c == 94) g.dead = 1; else if (c == 92) g.dead = 2; else if (c == 93) lives = 0; else if (c == 91) g.item = E_YARN; else if (c >= 1000) { g.X = (c - 1000) * 16; g.px = g.X << 4; g.py = 40 << 4; g.cam = -9999; g.next = 0; g.inv = 90; const unsigned char *q = STAGES[n].foes; while (q[g.next * 4 + 2] != 255 && (q[g.next * 4] | (q[g.next * 4 + 3] & 1) << 8) < c - 1000) g.next++; } }
#endif
        pace_(); int steps = e_rate; for (int i = 0; i < steps && res == 9; i++) {
            if (i) down = 0; int hid = g.hidden;
            if (!g.dead) { step(); if (dbg_skip) { res = 0; break; } if (chn) blocks_changed(); if (g.hidden != hid) area(); if (g.dead) { music(M_NONE); sfx(S_HURT); dt = 0; } }
            else if (++dt > KO_ + 2) { if (!dbg_on && --lives < 0) { res = -1; break; } int it = g.item, ck = g.check; load_stage(n); g.item = it; g.check = ck; dt = 0; open = 1; restart(); music(n == BOSS ? M_BOSS : theme + 1); }
            else { for (Bit *b = bit; b < bit + NB; b++) if (b->life) b->life--, b->x += b->t == P_NUM || b->t == P_RING ? 0 : b->vx, b->y += b->vy; if (g.shake) g.shake--; if (dead_ && dt < dead_ - 4 && pit_) dt = dead_; }
            if (open < 44) open++; if (g.dead && dt == 24) sfx(S_MEOW); if (g.warpt) fd = g.warpt < 34 ? -MAX(0, g.warpt - 17) : -16; else if (g.won > (stage == BOSS ? 200 : 190)) fd -= 1; else if (fd < 0) fd += 1; if (fd < -16 && !g.warpt) res = 1;
        }
        dead_ = g.dead ? MAX(dt, 1) : 0; irx = CLAMP(g.X + 8, g.cam + 20, g.cam + 300); iry = CLAMP(g.Y + 4 + (g.dead ? fall_ : 0), g.camy + 24, g.camy + 168); iris = g.dead ? MAX(0, 330 - MAX(0, dt - (KO_ - 50)) * 8) : open < 44 ? open * open / 5 : 999;      // a round hole opens round the cat, and closes over him when he has lost a life
        hud_begin(); counters(); drawworld(1); hole(irx, iry, iris); fade(MAX(fd, -16)); picture();
    }
    sv.gold[n] = gold; fade(-16); e_vsync(1); g.item = 0; return res;
}
// ------------------------------------------------------------------ the map: a painted island that lies in the sea, seen from 42 degrees above, and everything on it is a model that stands upright
static int node = 0, cheat;                                               // the secret code: every stage is open until the title comes back
#define OPEN (cheat ? BOSS : sv.open)
#define TILT 3823
#define LONG 1.49448f                                                    // a dot up the picture is that much further on the ground
static V3 onmap(float x, float y, float h) { return v3(F(x / 16), F(h), F(y / 16 * LONG)); }      // x, y: dots of the picture
static V3 roadat(int i) { return v3(ROAD[i * 2], 0, ROAD[i * 2 + 1]); }      // dots * 16
static void stands(int k, V3 p, int yw, int s, int roll, int sway) {
    if (!mdl[k] || !e_seen(p, mulq(mdl[k]->radius, s))) return; Mtx w; m_euler(&w, p, 0, yw, roll, s); w.m[3] += mulq(s, sway); e_model(mdl[k], mtx[k], &w, 0, 31, 0);
    if (k == X_castle) { static const short P[4][3] = { { -2700, 6250, 100 }, { 2700, 6250, 100 }, { -1050, 9050, -1900 }, { 1050, 9050, -1900 } }; for (int i = 0; i < 4; i++) { V3 o; m_place(&w, v3(P[i][0] * 4096 / 1000, P[i][1] * 4096 / 1000 - 1100, P[i][2] * 4096 / 1000), &o); Mtx f; int a = frameno * 700 + i * 7000; m_euler(&f, o, 0, 1500 + sinq(a) / 2, sinq(a + 5000) / 9, s); e_model(mdl[X_flag], mtx[X_flag], &f, 0, 31, F_TWO); } }
}
static void blob(V3 p, float w, float d, int al) { e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, p, 0, ONE); e_world(&m); GFX_BEGIN = GL_QUADS; u32 c = (u32)al << 24 | 0x301008; e_vtxf(-w, .02f, d, .26f, .51f, c); e_vtxf(w, .02f, d, .49f, .51f, c); e_vtxf(w, .02f, -d, .49f, .74f, c); e_vtxf(-w, .02f, -d, .26f, .74f, c); e_poly(31, 0, F_FLAT); }
static void sheet(float x0, float z0, float x1, float z1, float y, int t, float k, float u, float v, u32 c, int fl) { Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_world(&m); e_bind(t); e_poly(31, 0, F_FLAT | F_TWO | fl); GFX_BEGIN = GL_QUADS; float N = 4; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { float a = x0 + (x1 - x0) * i / N, b = x0 + (x1 - x0) * (i + 1) / N, p = z0 + (z1 - z0) * j / N, q = z0 + (z1 - z0) * (j + 1) / N; e_vtxf(a, y, q, a * k + u, -q * k + v, c); e_vtxf(b, y, q, b * k + u, -q * k + v, c); e_vtxf(b, y, p, b * k + u, -p * k + v, c); e_vtxf(a, y, p, a * k + u, -p * k + v, c); } }
static int tmap_, tsea_, twv_; static void mapthings(void) { lpic_ = tmap_ = tx_("map.tx", 4); tsea_ = tx_("sea.tx", 3); twv_ = tx_("wave.tx", 3); for (unsigned i = 0; i < sizeof ONMAP; i++) lat_++, need_(ONMAP[i]); need_(X_king); lat_++; }
static int worldmap(void) {
    night = 0; if (!mapstay) { load0(node, "THE MAP", (int)sizeof ONMAP + 6); mapthings(); load1(); } int tmap = tmap_, tsea = tsea_, twv = twv_; king_.m = mdl[X_king]; a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(&cat_, 1); cat_.m = mcat; a_reset(&whale_, 1); whale_.m = mdl[X_whale]; ui_panel("mapp.tx"); music(M_MAP);
    int at = NODEAT[node], go = node, fd = -16, sel = -1, res = -1; float ex = roadat(at).x / 16.f, ez = roadat(at).z / 16.f; yaw = 0; u32 want_ = 0; was_ = e_vbl();
    for (int out = 0;;) {
        e_input(); pace_(); int mv = at != NODEAT[go];
#ifdef HOOK
        hook(); if (dbg_cmd == 77) { dbg_cmd = 0; sv.open = 12; } if (dbg_cmd > 0 && dbg_cmd < 14) { node = go = dbg_cmd - 1; at = NODEAT[go]; dbg_cmd = 0; mv = 0; }
#endif
        if (!out && down & KEY_B) { node = go; out = 34; res = -1; sfx(S_COUNT); }      // back to the main menu
        if (!mv && !out) {
            node = go; int f = 0; V3 a = roadat(at), b = roadat(MIN(at + 14, NROAD - 1)), c = roadat(MAX(at - 14, 0)); static const int KX[4] = { 1, -1, 0, 0 }, KZ[4] = { 0, 0, -1, 1 }; static const u32 K[4] = { KEY_RIGHT, KEY_LEFT, KEY_UP, KEY_DOWN };
            u32 press = held | want_; want_ = 0;
            if (press & (KEY_R | KEY_RIGHT)) f = 1; else if (press & (KEY_L | KEY_LEFT)) f = -1;      // right is always the next stage and left the one before, whichever way the road bends; up and down follow the road
            else for (int i = 2; i < 4; i++) if (press & K[i]) { int p = (b.x - a.x) * KX[i] + (b.z - a.z) * KZ[i], q = (c.x - a.x) * KX[i] + (c.z - a.z) * KZ[i]; if (node < 12 && p > 0 && p >= q) f = 1; else if (node && q > 0) f = -1; else if (node < 12 && p > q) f = 1; }
            if (f > 0 && node < OPEN) go = node + 1, sfx(S_COUNT); else if (f < 0 && node) go = node - 1, sfx(S_COUNT); else if (f > 0 && !(frameno & 15)) sfx(S_BUMP);
            if (tdown && ty > 150) down |= KEY_A;
            if (down & (KEY_A | KEY_START) && f == 0) { out = 1; res = node; sfx(S_MEOW); }
        } else if (mv) {
            int s = go > node ? 1 : -1, dz = roadat(CLAMP(at + s * 6, 0, NROAD - 1)).z - roadat(at).z;      // a key that points back turns the cat round; any other one is kept for the next stage
            int back = down & (s > 0 ? KEY_L | KEY_LEFT : KEY_R | KEY_RIGHT); if (ABS(dz) > 12) back |= down & (dz > 0 ? KEY_UP : KEY_DOWN);
            if (back) { int t = node; node = go; go = t; s = -s; want_ = 0; } else if (down & (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN | KEY_L | KEY_R)) want_ = down & (KEY_RIGHT | KEY_LEFT | KEY_UP | KEY_DOWN | KEY_L | KEY_R);
            int st = 3 * e_rate; at += s > 0 ? MIN(st, NODEAT[go] - at) : -MIN(st, at - NODEAT[go]);
        }
        if (sel != node) { sel = node; ui_hold(0, 192); ui_clear(0, 0, 256, 192); ui_center(128, 15, NM[node], 2, 0); char b[32]; if (node < 12) { ui_ink(24, 58, "GOLDEN FISH", 0xb85010); goldrow(sv.gold[node], 26, 70, 36, 44); } else ui_ink(24, 76, "HE STOLE EVERY FISH!", 0xc82030); sprintf(b, "ALL TOGETHER %d/36", golds()); ui_ink(24, 112, b, 0x384880); sprintf(b, "LIVES %d   FISH %d", lives, fishes); ui_ink(24, 126, b, 0x384880); ui_center(128, 164, "A: PLAY    B: MAIN MENU", 1, 0); ui_show(); }
        V3 p = roadat(at); for (int i = 0; i < e_rate; i++) ex += (p.x / 16.f - ex) / 10, ez += (p.z / 16.f - ez) / 10; hud_begin();
        float cx = CLAMP(ex, 158.f, 354.f), cy = CLAMP(ez - 6, 92.f, 166.f); enum { D = 46 }; cam.yaw = 0; cam.pitch = TILT; cam.shiftx = cam.shifty = 0; cam.eye = v3(F(cx / 16), sinq(TILT) * D, F(cy / 16 * LONG) + cosq(TILT) * D); cam.tanv = divf32(6 * ONE, D * ONE); cam.near = 14 * ONE; cam.far = 90 * ONE; e_focus = D * ONE; e_deep = .9f;
        e_begin(); e_tint(0xffffff); theme = 1; stage = 0; lights(0); e_shine(700, 4096); float t = frameno * .0011f;
        sheet(-34, -34, 66, 50, -.22f, tsea, .125f, t, t * .6f, 0xffffffff, 0); sheet(-34, -34, 66, 50, -.20f, twv, .083f, -t * .8f, t * .5f, 0x50ffffff, F_DECAL);
        { Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_world(&m); e_bind(tmap); e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); GFX_BEGIN = GL_QUADS; float W = 32, H = 16 * LONG; e_vtxf(0, 0, H, 0, 0, ~0u); e_vtxf(W, 0, H, 1, 0, ~0u); e_vtxf(W, 0, 0, 1, 1, ~0u); e_vtxf(0, 0, 0, 0, 1, ~0u); }
        for (int i = 0; i < 13; i++) { V3 n = roadat(NODEAT[i]); int k = i > OPEN ? 0 : i == OPEN ? 1 : sv.gold[i] == 7 || (i == BOSS && sv.crown) ? 3 : 2, q = k == 1 ? sinq(frameno * 500) / 12 : 0; V3 o = onmap(n.x / 16.f, n.z / 16.f, .02f); blob(o, .72f, .72f, 90); thing(X_node0 + k, o.x, o.y, o.z, 0, 3500 + q, 0); }
        V3 o = onmap(p.x / 16.f, p.z / 16.f, .16f); int hop = mv ? 0 : 0; blob(v3(o.x, o.y, o.z), .62f, .5f, 120);
        { a_play(&cat_, out && res >= 0 ? 15 : mv ? 2 : 0, 5); a_tick(&cat_, 128); V3 q = roadat(CLAMP(at + (go > node ? 4 : -4), 0, NROAD - 1)); int want = 0; if (mv) { int dx = q.x - p.x, dz = q.z - p.z; want = ABS(dx) > ABS(dz) * 2 ? (dx > 0 ? 8192 : -8192) : ABS(dz) > ABS(dx) * 2 ? (dz > 0 ? 0 : 16384) : dx > 0 ? (dz > 0 ? 4096 : 12288) : dz > 0 ? -4096 : -12288; } int d = (short)((want - yaw) * 2) / 2; yaw += d / 5; Mtx m; m_yaw(&m, v3(o.x, o.y + hop, o.z), yaw, 3300); e_actor(&cat_, tcat, &m, 50, 31, 0); e_part(cat_.m, out && res >= 0 ? 4 : (frameno % 190) < 6 ? 3 : 1); e_part(cat_.m, 6); }
        if (!sv.crown && mdl[X_king]) { V3 k = roadat(NODEAT[12]), q = onmap(k.x / 16.f + 27, k.z / 16.f + 3, .02f); blob(q, 1.2f, .9f, 120); Mtx m; m_yaw(&m, q, -2600, 2900); a_play(&king_, frameno % 400 < 90 ? 10 : 0, 6); a_tick(&king_, 128); e_actor(&king_, mtx[X_king], &m, 40, 31, 0); }
        for (int i = 0; i < 3; i++) { static const short B[3][2] = { { 196, 245 }, { 440, 243 }, { 88, 21 } }; int tt = frameno * 180 + i * 9000; V3 q = onmap(B[i][0] + (i == 2 ? sinq(tt / 3) / 409.f : 0), B[i][1], -.42f + sinq(tt) / 4096.f * .05f); if (i < 2) stands(i ? X_boatb : X_boatr, q, i ? 2400 : -2000, 2900, sinq(tt + 3000) / 14, 0); else if (mdl[X_whale]) { Mtx m; q.y += F(.06f); m_euler(&m, q, sinq(tt + 3000) / 20, -2000, 0, 2700); a_tick(&whale_, 110); e_actor(&whale_, mtx[X_whale], &m, 0, 31, 0); } }      // boats and a whale rock on the waves
        for (int i = 0; i < NMAPT; i++) { int k = MAPT[i].k, wind = k == X_treeg || k == X_treeo || k == X_treep || k == X_pine ? sinq(frameno * 170 + i * 5000) / 34 : 0; stands(k, onmap(MAPT[i].x / 16.f, MAPT[i].y / 16.f, MAPT[i].up ? .72f : 0), MAPT[i].yaw, MAPT[i].s, 0, wind); }
        for (int i = 0; i < 7; i++) { int a = (frameno * 2 + i * 137) % 960; V3 q = v3(F(26 + (i * 5 % 6) + a / 400.f), F(7 + i % 3), F(2 + i * 3 % 19)); (void)q; }
        if (out) { out += e_rate; if (out > 34) fd -= e_rate; } else if (fd < 0) fd = MIN(0, fd + e_rate);
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    music(M_NONE); return res;
}
// ------------------------------------------------------------------ title, cards, the end
static void title(void) {
    gold = 0; lname_ = "NEW SHAGGY CAT"; stuff(2, "NEW SHAGGY CAT"); g.check = 0; restart(); g.kmode = K_OFF; dead_ = 0; int tlogo = e_tex("logo.tx", 0); ui_panel("title.tx"); music(M_TITLE); int fd = -16, x = 0, out = 0, sel = sv.open || golds(), dr = -1, wipe = 0; cheat = dbg_on = dbg_fly = dbg_skip = 0;
    for (;;) {
        e_input(); pace_(); x += e_rate; g.cam = x / 2 % (STAGES[2].w * 16 - 320); g.camy = 64; g.X = g.cam + 152; g.tick++; g.ground = 1; g.vx = 20; g.still = 0; g.hearts = 3; for (int i = 0; i < NE; i++) g.ent[i].t = 0;
        { static const u16 CODE[7] = { KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_A, KEY_B, KEY_SELECT }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && !out) code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A;      // up down left right A B select; the A of it does not start the game
          if (code == 7) { code = 0; cheat = dbg_on = sel = out = 1; wipe = 0; sfx(S_POWER); } }
        { int y = 13; while (y > 2 && kind(g.X + 8, y * 16 + 8) & (SOLID | THIN)) y--; static int cy = 208; int w = y * 16; g.Y = cy += (w - cy) / 4; } g.face = 0;
        if (dr != sel) { dr = sel; ui_hold(0, 192); ui_clear(0, 0, 256, 192); if (sv.open || golds()) { ui_center(128, 72, "CONTINUE", 2, sel ? 0 : 0xa0a0c0); ui_center(128, 104, "NEW GAME", 2, !sel ? 0 : 0xa0a0c0); } else ui_center(128, 88, "TOUCH TO START", 2, 0); ui_center(128, 168, "NEW SHAGGY CAT 3DS", 1, 0xd0e8ff); ui_show(); }
        hud_begin(); drawworld(1); hud_at(1); hud_pic(tlogo, 0, 4 + (sinq(frameno * 200) >> 11), 256, 128); if (out) fd -= e_rate; else { if (fd < 0) fd = MIN(0, fd + e_rate); if ((sv.open || golds()) && down & (KEY_UP | KEY_DOWN)) sel ^= 1, sfx(S_COUNT); if (tdown && (sv.open || golds())) { int s = ty < 98; if (s == sel) out = 1; else sel = s, sfx(S_COUNT); } else if (tdown) out = 1; if (down & (KEY_A | KEY_START)) out = 1; if (out) { if (!sel && (sv.open || golds()) && !wipe) { out = 0; wipe = 1; ui_clear(0, 0, 256, 192); ui_center(128, 72, "ERASE THE OLD GAME?", 1, 0xffd848); ui_center(128, 96, "NEW GAME AGAIN: YES", 1, 0); } else sfx(S_MEOW); } if (wipe && sel) wipe = 0; }
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    if (!sel) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } node = sv.open;
}
static void place_(int i) {      // the world that is loaded as a stage for him alone, seen from close by
    hillcam(); Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_bind(-1); e_world(&m); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; lights(0); e_tint(0xffffff); u32 f = night ? NIGHT[theme] : 0xffffff;
    if (stage == BOSS) { e_poly(31, 0, F_BACK); e_bind(thall); e_quad(v3(0, F(4.6f), F(-9)), F(29), F(14.5f), 0, 0, 512, 256, 0, 0xffffff, 31, 0); e_bind(tgr[L_TOP]); e_poly(31, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; for (int x = -4; x < 4; x++) for (int z = -3; z < 2; z++) { float X = x * 4, Z = z * 4; u32 c = rgba_(f, 255); e_vtxf(X, 0, Z + 4, 0, 0, c); e_vtxf(X + 4, 0, Z + 4, 1, 0, c); e_vtxf(X + 4, 0, Z, 1, 1, c); e_vtxf(X, 0, Z, 0, 1, c); } }
    else {
        const Band *b = SKY[theme][night]; if (b[0].c) for (int k = 0; k < 4 && b[k].t < 1; k++) { float y0 = 19 - b[k].t * 19, y1 = 19 - b[k + 1].t * 19; u32 c = rgba_(b[k].c, 255), d = rgba_(b[k + 1].c, 255); vq(-30, y1, -32, d); vq(30, y1, -32, d); vq(30, y0, -32, c); vq(-30, y0, -32, c); }
        if (b[0].c) { e_poly(31, 0, F_BACK); e_bind(torb + (night ? 2 : theme == 2 ? 1 : 0)); e_quad(v3(F(12), F(11), F(-31)), F(8), F(8), 0, 0, 64, 64, 0, 0xffffff, 31, 0); e_bind(tcloud + night); int u = !night && theme == 2 ? 32 : 0; for (int k = 0; k < 4; k++) { e_poly(31, 0, F_BACK); e_quad(v3(F(-24 + (k * 14.f + i * .006f) - 56 * floorf((k * 14.f + i * .006f) / 56)), F(12.8f - k % 2 * 2.8f), F(-30.5f)), F(9), F(4.5f), u, k % 3 * 16, u + 32, k % 3 * 16 + 16, 0, 0xffffff, 31, 0); } }
        e_poly(31, 0, F_BACK); e_bind(tfar); if (b[0].c) e_quad(v3(F(3), F(5.4f), F(-30)), F(58), F(29), 0, 0, 512, 256, 0, 0xffffff, 31, 0); else e_quad(v3(F(3), F(5.0f), F(-16)), F(40), F(20), 0, 0, 512, 256, 0, 0xffffff, 31, 0);
        by_ = bk_ = 0; bz_ = 6; bgx_ = 28; Mtx o; m_yaw(&o, v3(0, 0, 0), 0, ONE); yonder(); bgx_ = 0; by_ = 1.15f; bk_ = .168f; bz_ = -2.9f; if (theme == 2 || theme == 3) { e_bind(tgr[L_TOP]); e_poly(31, 0, F_FLAT | F_TWO); e_world(&o); GFX_BEGIN = GL_QUADS; for (int x = -4; x < 4; x++) for (int z = -1; z < 2; z++) { float X = x * 4, Z = z * 4; u32 c = rgba_(f, 255); e_vtxf(X, .05f, Z + 4, 0, 0, c); e_vtxf(X + 4, .05f, Z + 4, 1, 0, c); e_vtxf(X + 4, .05f, Z, 1, 1, c); e_vtxf(X, .05f, Z, 0, 1, c); } }
    }
    e_poly(31, 0, F_FLAT);
}
static void show(int an, int eye, int i, int t) {      // he alone, in the middle of it: dancing, asleep, or sitting there
    place_(i); Mtx m; blob(v3(0, 60, 0), .75f, .5f, 120); e_poly(31, 0, F_FLAT); m_yaw(&m, v3(0, 0, 0), an == 14 ? 3400 : 1200 + sinq(i * 60) / 5, 6200); a_play(&cat_, an, 8); a_tick(&cat_, 128); e_actor(&cat_, tcat, &m, 20, 31, 0); e_part(cat_.m, eye); e_part(cat_.m, 6);
    if (an == 15) { for (int j = 0; j < 7; j++) { int q = i * 110 + j * 4681; V3 p = v3(cosq(q) * 21 / 10, F(1.2f) + sinq(i * 300 + j * 6000) / 4, sinq(q) * 3 / 2 - F(.3f)); Mtx w; m_yaw(&w, p, 32768 - q + 16384, 7200); put_(X_gold, &w, 0); } for (int j = 0; j < 26; j++) { static const u32 C[5] = { 0xff5868, 0xffd040, 0x58c8ff, 0x70e070, 0xe080ff }; int y = (i * 2 + j * 37) % 150; sprite(2, v3(F(-4) + (j * 5077 & 32767) + (sinq(i * 200 + j * 3000) >> 3), F(4.6f) - y * 130, F(-1)), 700, C[j % 5], 31, i * 500 + j * 4000); } }
    if (an == 14) for (int j = 0; j < 3; j++) { int l = (i + j * 40) % 120; sprite(4, v3(F(.9f) + l * 26, F(1.2f) + l * 60, F(.4f)), 900 + l * 16, 0xffffff, MIN(31, (120 - l) / 2), 0); }
}
static void words(const char *a, const char *b, int n, int snd) { music(snd); ui_panel("title.tx"); ui_center(128, 74, a, 2, 0xffd848); ui_center(128, 108, b, 1, 0); was_ = e_vbl(); for (int i = 0; i < n; i += e_rate) { e_input(); pace_(); hud_begin(); show(snd == M_OVER ? 14 : 15, snd == M_OVER ? 3 : 4, i, snd == M_OVER ? 4 : 1); hud_word(128, 22, a, 30, 0xffd848, i); fade(i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0); picture(); if (i > 60 && i < n - 17 && (tdown || down & (KEY_A | KEY_START))) i = n - 17; } fade(-16); e_vsync(1); }
static void ending(void) {
    sv.crown = 1; store(); int all = golds() == 36; stuff(2, "HOME AGAIN"); words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 420, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 360, M_END);
    ui_panel("photo.tx"); ui_center(128, 172, "THE REAL SHAGGY", 1, 0); for (int i = 0; i < 1200; i += e_rate) { e_input(); pace_(); hud_begin(); show(13, 1, i, 1); hud_word(128, 22, "THANKS FOR PLAYING", 26, 0xffd848, i); fade(i < 16 ? i - 16 : 0); picture(); if (i > 90 && (tdown || down & (KEY_A | KEY_START))) break; } fadeout();
}
int main(void) {
    e_init(); ui_init(); fade(-16); mcat = e_file("cat.mdl", 0, 1); tcat = e_tex("cat.tx", 0); tfx = e_tex("fx.tx", 0); tface = e_tex("face.tx", 0); thalo = e_tex("halo.tx", 0); static const u8 THINGS[] = { X_fish, X_gold, X_milk, X_tuna, X_yarn, X_crate, X_boxq, X_used, X_cheese, X_spikes, X_bell, X_coil, X_post, X_crumb3, X_lift3, X_carton3 }; for (unsigned i = 0; i < sizeof THINGS; i++) need_(THINGS[i]), stay[THINGS[i]] = 1; if (linearSpaceFree() > 21 << 20) { mapstay = 1; mapthings(); for (int i = 0; i < NMDL; i++) if (mdl[i]) stay[i] = 1; lpic_ = -1; } mark0 = e_texmark();      /* with enough room the map is loaded once and for all */
    cat_.m = mcat; bell_.m = mdl[X_bell]; coil_.m = mdl[X_coil]; save_init("/newshaggy3ds.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != MAGIC || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } snd_init();
    for (int from = -1;; ) {
        title(); if (from >= 0 && (sv.open || golds())) node = from; else lives = 5, fishes = score = 0; from = -1;
        for (;;) {
            int n = worldmap(); if (n < 0) { store(); from = node; break; } int r = play(n); while (dbg_skip) { n = (n + NSTAGE + dbg_skip) % NSTAGE; dbg_skip = 0; node = n; r = play(n); }      /* debug mode: straight to another stage */
            if (r > 0) { if (n == BOSS) { ending(); break; } if (n == sv.open) sv.open++; if (n + 1 <= sv.open) node = n; store(); } else { store(); if (r < 0) { words("GAME OVER", "SHAGGY NEEDS A NAP", 300, M_OVER); break; } }
        }
    }
}
