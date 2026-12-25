// Shaggy Cat 3D: pictures and screens. The rules are in g3.c.
#include "../../common/ui.h"
#include "g3.h"
#include "../gen/data.h"
#include <stdio.h>
#include <stdlib.h>
void snd_init(void); void snd_volume(int v);
extern uint32_t KD_;
volatile int dbg[8] __attribute__((used)), dbg_state __attribute__((used)), dbg_cmd __attribute__((used));
typedef struct { u32 magic; u8 bits[8], best[8], crown, seen, pad[2]; u32 sum; } Save; static Save sv;
#define MODEL(m) ((const Model *)(m))
#define THEME (W->theme)
static int tcat, tfoe[10], titem, tking, tscene, tfx, tsign, tdoor, tflat[FLATN], tfish[8], tbfish[8], tglow, tflame, tsun, water1, water2, mat_[24], mat1[24], mat2[24], mat3[24], paused, twater, twood, mark0, frameno;
static Actor cat_, bell_, spr_, king_, foe_[NO], gold_; static Actor *const goldp = &gold_; static int squashy, blinkt, catyaw, catpitch;
static const Piece *PC; static const List *LS; static const Prop *PR; static const u32 *DL; static const Cyl *CYL;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int count_(void) { int n = 0; for (int i = 0; i < 8; i++) for (int k = 0; k < 6; k++) n += goldbits[i] >> k & 1; return n; }
static void flat_(int f, int x, int y, int z, int s, int sx, int id, int al, int fl);
static void corner16(int u, int v, int x, int y, int z) { GFX_TEX_COORD = TEXTURE_PACK(u, v); e_vtx(x, y, z); }
static void flat_(int f, int x, int y, int z, int s, int sx, int id, int al, int fl) {
    const short *d = FLATS[f]; Mtx w; m_yaw(&w, v3(x, y, z), cam.yaw, s); if (sx != ONE) m_scale(&w, sx, ONE, ONE); e_poly(al, id, F_FLAT | F_TWO | fl); e_bind(tflat[f]); e_world(&w); GFX_COLOR = THEME == 4 ? RGB15(25, 25, 29) : 0x7fff; GFX_BEGIN = GL_QUADS;
    int U_ = FLATWH[f][0] * 16, V_ = FLATWH[f][1] * 16, hw = d[0] * 4, y0 = d[2] * 8, y1 = y0 + d[1] * 8; corner16(0, V_, -hw, y0, 0); corner16(U_, V_, hw, y0, 0); corner16(U_, 0, hw, y1, 0); corner16(0, 0, -hw, y1, 0); e_polys++;
}
static void picture(void) { e_end(); dbg[3] = MAX(dbg[3], e_usep); dbg[4] = MAX(dbg[4], e_usev); hud_end(); e_vsync(2); frameno += 2; }
static void fadeto(int a, int b) { for (int i = a; i != b; i += b > a ? 1 : -1) { fade(i); e_vsync(1); } fade(b); e_vsync(1); }
static int angdiff(int a, int b) { return (s16)((b - a) * 2) / 2; }
// ------------------------------------------------------------------ a place
static const u32 WCOL[6] = { 0xffffff, 0xffffff, 0xffffff, 0xffffff, 0x90e098, 0xffffff }, FOG[6] = { 0xf0d8b0, 0, 0, 0, 0x181030, 0 };
static const u8 TUNE[9] = { M_HUB, M_GARDEN, M_HOUSE, M_HARBOR, M_ROOF, M_SNOW, M_CELLAR, M_BOSS, M_HOUSE };
static int nameof(const char *a) { (void)a; return 0; }
static u32 *cdata, *catdata; static int chave = -1;
static u32 *unpacked(const void *lz, u32 *to) { int n = lzsize(lz); if (!to) to = malloc(n + 32); dbg[0] = (int)lz; dbg[1] = (int)to; dbg[2] = n; if (to) { unlz(lz, to); DC_FlushRange(to, n + 32); } return to; }      // courses and big models are kept packed, so that the program stays small enough for every flash card
#define ALWAYS(i) ((i) == I_cat || ((i) >= I_milk && (i) <= I_gold))
static void want(int i) { if (i >= 0 && !MD[i]) MD[i] = unpacked(MZ[i], 0); }
// the time of day goes on wherever the cat is outside: 100 seconds of day, an evening, a minute of night, a morning
static int shaft_, crs_, tod, duskk = -1, inside_; static u32 fogc_; static int mix5(u32 a, u32 b, int k) { int o = 0; for (int s = 0; s < 24; s += 8) { int x = a >> s & 255, y = b >> s & 255; o |= (x + ((y - x) * k >> 5)) << s; } return o; }
static int nightk(void) { int t = tod % 5700; return t < 3000 ? 0 : t < 3480 ? (t - 3000) / 15 : t < 5220 ? 32 : (5700 - t) / 15; }
static void dusk(void) {
    int k = inside_ ? 0 : nightk(), T = THEME; if (k == duskk) return; duskk = k; e_tint(k); if (inside_) { fogc_ = shaft_ ? 0x102250 : crs_ == 7 ? 0x2c1a30 : FOG[T]; return; } fogc_ = mix5(HAZE[0][T], HAZE[1][T], k); static u16 s[192];
    for (int i = 0; i < 192; i++) { int a = SKYS[T][0][i], b = SKYS[T][1][i], o = 0; for (int q = 0; q < 15; q += 5) { int x = a >> q & 31, y = b >> q & 31; o |= (x + ((y - x) * k >> 5)) << q; } s[i] = o; } bg_sky(s); bg_dusk(&LAND[T], k);
}
// what is behind everything: the painted land outdoors, one colour indoors. The endless shaft with the slide is a place of its own: from the hill nothing of it can be seen, and nothing of the hill from inside it
static void behind(void) {
    inside_ = THEME == 0 || THEME == 4 || shaft_; if (inside_) { bg_off(); static u16 s[192]; for (int i = 0; i < 192; i++) s[i] = COL5(shaft_ ? 0x102250 : crs_ == 7 ? 0x2c1a30 : FOG[THEME]); bg_sky(s); } else bg_layers(&LAND[THEME], 0, 0); duskk = -1; dusk();
}
#define ELSEWHERE(z) (THEME == 5 && ((z) < -U(44)) != shaft_)
static int cheat, g_n; static void enter_(int n) {
    g_n = crs_ = n; gx_wait(); for (unsigned i = 0; i < sizeof MD / sizeof *MD; i++) if (MD[i] && !ALWAYS(i)) free(MD[i]), MD[i] = 0; if (chave != n) unpacked(COURSE[n].d, cdata), chave = n;
    course(cdata, n); clear_(); memcpy(need, NEED, sizeof need); if (cheat) memset(need, 0, sizeof need); golds_ = count_(); const u8 *b = (const u8 *)(W + 1); PC = (void *)(b + W->off[4]); LS = (void *)(b + W->off[5]); CYL = (void *)(b + W->off[6]); PR = (void *)(b + W->off[7]); DL = (void *)(b + W->off[9]); (void)nameof;
    for (int i = 0; i < W->nprop; i++) if (PR[i].m < 100) want(SCN[THEME][PR[i].m]); for (int i = 0; i < nob; i++) { int t = ob[i].t, k = t == O_BIG ? 1 + ob[i].a : t >= O_MOUSE && t <= O_BAT ? t - O_MOUSE + 1 : 0; if (k) want(FOEI[k]); if (t == O_KING) want(I_king); if (t == O_SIGN) want(I_sign3); if (t == O_PORTAL) want(I_carton3), want(I_cartonc); if (t == O_DOOR || (t == O_GATE && ob[i].a)) want(I_doorout), want(I_doorin); } a_reset(&king_, 1); king_.m = MODEL(M_king);
    e_texreset(mark0); tscene = -1; for (int i = 0; i < W->nprop; i++) if (tscene < 0 && PR[i].m < 100 && SCF[THEME][PR[i].m] < 0) tscene = e_tex(T_scene[THEME], 0); for (int i = 0; i < COURSE[n].nmat; i++) { int m = COURSE[n].mat[i], w = MSIZE[m] & 255, h = MSIZE[m] >> 8; mat_[i] = e_tex(X_[m], 3); mat1[i] = e_small(Y_[m], w > 8, h > 8); mat2[i] = e_small(Z_[m], (w > 8) + (w > 16), (h > 8) + (h > 16)); if (mat1[i] < 0) mat1[i] = mat_[i]; if (mat2[i] < 0) mat2[i] = mat1[i]; mat3[i] = V_[m] ? e_small(V_[m], 3, 3) : -1; } twood = twater = -1; for (int i = 0; i < COURSE[n].nmat; i++) if (X_[COURSE[n].mat[i]] == X_wood) twood = mat_[i]; if (twood < 0) twood = e_tex(X_wood, 3); if (W->water > -400 * ONE) twater = e_tex(n == 7 ? X_goo : X_water, 3); tking = -1; if (W->water > -400 * ONE) water1 = e_small(n == 7 ? Y_goo : Y_water, 1, 1), water2 = e_small(n == 7 ? Z_goo : Z_water, 2, 2); tsign = e_tex(T_sign, 0); tdoor = !n || n == 8 || n == 5 ? e_tex(T_doors, 0) : -1;
    for (int k = 0; k < 10; k++) tfoe[k] = -1; for (int i = 0; i < nob; i++) { int k = ob[i].t == O_BIG ? 1 + ob[i].a : ob[i].t >= O_MOUSE && ob[i].t <= O_BAT ? ob[i].t - O_MOUSE + 1 : 0; if (k && tfoe[k] < 0) tfoe[k] = e_tex(T_foe[k], 0); }      // only what lives here
    for (int k = 0; k < FLATN; k++) tflat[k] = -1; for (int k = 1; k < 10; k++) if (tfoe[k] >= 0) tflat[FLATFOE + k] = e_tex(FLATT[FLATFOE + k], 0); for (int k = 0; k < 8; k++) tfish[k] = e_tex(T_fishs[k], 0), tbfish[k] = g.nblue ? e_tex(T_blues[k], 0) : -1; tglow = e_tex(T_glow, 0); tflame = THEME == 0 || THEME == 4 ? e_tex(T_flame, 0) : -1; if (THEME != 0 && THEME != 4) tsun = e_tex(THEME == 2 ? T_sunl : T_sun, 16), e_tex(T_starp, 16); for (int i = 0; i < W->nprop; i++) { int f = SCF[THEME][PR[i].m]; if (f >= 0 && tflat[f] < 0) tflat[f] = e_tex(FLATT[f], 0); }
    if (n == 7) tking = e_tex(T_king, 0);
    shaft_ = 0; behind();
    a_reset(foe_, NO); a_reset(&cat_, 1); cat_.m = MODEL(catdata); catyaw = g.face; squashy = 0;
}
// ------------------------------------------------------------------ drawing
static void lights(void) { if (THEME == 4) { e_light(0, 1700, -3000, -2300, 0xe8dcff); e_light(1, -1500, 2600, -2000, 0x504028); e_amb(0xa0a0a0, 0x505068); } else e_soft(0xffffff, 0x303848); }
static void corner(int u, int v, int x, int y, int z) { GFX_TEX_COORD = TEXTURE_PACK(u << 4, v << 4); e_vtx(x, y, z); }
static void slab(int x, int y, int z, int w, int h, int d, int t, int yw, u32 col) {     // half width, height, half depth; standing on y
    Mtx m; m_yaw(&m, v3(x, y, z), yw, ONE); e_bind(t); e_world(&m); int U = w >> 7, V = h >> 8, D = d >> 7; u32 c0 = COL5(col), c1 = (c0 >> 1 & 0x3def) + (c0 >> 2 & 0x1ce7); gx_wait(); GFX_COLOR = c0; GFX_BEGIN = GL_QUADS;
    corner(0, D, -w, h, d); corner(U, D, w, h, d); corner(U, 0, w, h, -d); corner(0, 0, -w, h, -d);
    corner(0, V, -w, 0, d); corner(U, V, w, 0, d); corner(U, 0, w, h, d); corner(0, 0, -w, h, d); GFX_COLOR = c1; corner(0, V, w, 0, -d); corner(U, V, -w, 0, -d); corner(U, 0, -w, h, -d); corner(0, 0, w, h, -d);
    corner(0, V, w, 0, d); corner(D, V, w, 0, -d); corner(D, 0, w, h, -d); corner(0, 0, w, h, d); corner(0, V, -w, 0, -d); corner(D, V, -w, 0, d); corner(D, 0, -w, h, d); corner(0, 0, -w, h, -d); corner(0, 0, -w, 0, -d); corner(U, 0, w, 0, -d); corner(U, D, w, 0, d); corner(0, D, -w, 0, d); e_polys += 6;
}
static void sprite(int k, V3 p, int w, u32 col, int al, int id, int rot) { int z = e_seen(p, w); if (z < U(1.6)) return; e_bind(tfx); e_inset = 8; e_quad(p, w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, id); e_inset = 0; }
static int shr, shn, shq, sht; static s16 shv[2][64][12];      // the pieces of one shadow: four-sided ones, three-sided ones
ITCM_CODE static void shpoly(int (*v)[3], int n) {      // what lies inside a circle of shn corners: this kind of shadow takes no picture, so the shape itself is round
    static int buf[2][28][3]; int (*a)[3] = buf[0], (*b)[3] = buf[1]; if (n > 8) n = 8; memcpy(a, v, n * sizeof *a); int r = mulq(shr, cosq(32768 / shn));
    for (int k = 0; k < shn; k++) {
        int nx = sinq((2 * k + 1) * 32768 / shn), nz = cosq((2 * k + 1) * 32768 / shn), m = 0, u[28], in = 0; for (int i = 0; i < n; i++) u[i] = r - ((a[i][0] * nx + a[i][2] * nz) >> 12), in += u[i] >= 0;
        if (in == n) continue; if (!in) return;
        for (int i = 0; i < n; i++) { int j = i + 1 < n ? i + 1 : 0, *p = a[i], *q = a[j], w = u[j]; if (u[i] >= 0) { b[m][0] = p[0]; b[m][1] = p[1]; b[m][2] = p[2]; m++; } if ((u[i] < 0) != (w < 0)) { int t = divf32(u[i], u[i] - w); for (int c = 0; c < 3; c++) b[m][c] = p[c] + mulq(q[c] - p[c], t); m++; } }
        int (*t)[3] = a; a = b; b = t; n = m; if (n < 3) return;
    }
    int i = 1; for (; i + 2 < n && shq < 64; i += 2) { s16 *o = shv[0][shq++]; int *q[4] = { a[0], a[i], a[i + 1], a[i + 2] }; for (int k = 0; k < 4; k++, o += 3) o[0] = q[k][0], o[1] = q[k][1], o[2] = q[k][2]; }
    if (i + 1 < n && sht < 64) { s16 *o = shv[1][sht++]; int *q[3] = { a[0], a[i], a[i + 1] }; for (int k = 0; k < 3; k++, o += 3) o[0] = q[k][0], o[1] = q[k][1], o[2] = q[k][2]; }
}
static void shdraw(void) {
    if (shq) { GFX_BEGIN = GL_QUADS; for (int i = 0; i < shq; i++) for (int k = 0; k < 12; k += 3) e_vtx(shv[0][i][k], shv[0][i][k + 1], shv[0][i][k + 2]); }
    if (sht) { GFX_BEGIN = GL_TRIANGLES; for (int i = 0; i < sht; i++) for (int k = 0; k < 9; k += 3) e_vtx(shv[1][i][k], shv[1][i][k + 1], shv[1][i][k + 2]); }
    e_polys += shq + sht;
}
// how much nearer to the eye a shadow must lie, so that it never fights with the ground: corners stand on whole dots, and one dot is a long way on ground seen from low down
static int lift(int x, int y, int z) { int d = hyp(hyp(x - cam.eye.x, z - cam.eye.z), cam.eye.y - y), h = MAX(cam.eye.y - y, U(1)); return ONE - CLAMP(60 + (int)((s64)d * 5 / (h >> 4)), 82, 520); }
// a round shadow, cut to the ground below so it follows every slope and edge; drawn twice the way the DS does shadows: once a shade behind the ground, which marks the dots, then a shade in front of it, on marked dots only and never on the one who throws it (id)
static int big_; static void shadow(int x, int y, int z, int w, int id) {
    int f = floor_at(x, y + U(.5), z, 0); for (Bx *q = bx; q < bx + nbx; q++) if (x > q->x0 && x < q->x1 && z > q->z0 && z < q->z1 && q->y1 <= y + U(.5) && q->y1 > f) f = q->y1; if (f < -(1 << 25)) return; int d = (y - f) >> 5; w -= CLAMP(d, 0, w / 2);
    int L = ONE - lift(x, f, z); V3 e = cam.eye; e_bind(-1); shr = w = w * 7 / 8; shn = big_ ? 10 : 12; shq = sht = 0; drape(x, f, z, w, shpoly); if (!(shq | sht)) return;
    for (int i = 0; i < 2; i++) { int K = i ? ONE - L : ONE + L; Mtx m; m_yaw(&m, v3(e.x + mulq(x - e.x, K), e.y + mulq(f - e.y, K), e.z + mulq(z - e.z, K)), 0, K); gx_wait(); GFX_POLY_FORMAT = POLY_SHADOW | POLY_CULL_NONE | (i && THEME ? POLY_FOG : 0) | POLY_ALPHA(14) | POLY_ID(i ? id : 0); e_world(&m); GFX_COLOR = 0; shdraw(); }
}
static void thing(const u32 *m, int t, int x, int y, int z, int yw, int s, int id, int al, int fl) { Mtx w; m_yaw(&w, v3(x, y, z), yw, s); static Actor a; if (MODEL(m)->nb > 1) { if (a.m != MODEL(m)) a.m = MODEL(m), a.anim = a.pos = a.blend = 0; if (id < 10) a.pos = frameno * 64 % MAX(1, (((const u32 *)m)[8 + MODEL(m)->nlists * 2 + 1] & 0xffff) << 8); e_actor(&a, t, &w, id, al, fl | F_FOG); return; } e_model(MODEL(m), t, &w, id, al, fl | F_FOG); }      // a model with joints brings its own: without them it would hang on the cat's
static void drawcat(int run) {
    static const s16 AN[19] = { 0, 3, 20, 20, 12, 12, 19, 19, 11, 21, 21, 18, 17, 16, 8, 9, 15, 5, 0 }; static int blow_;
    Actor *a = &cat_; int an = AN[g.act], bl = 4, sp = 256, s = 2700, y = g.y, v = ABS(g.spd), pt = 0;
    switch (g.act) {
        case A_STAND: if (g.swipe) { an = 22 + g.swn; bl = 2; sp = 256; if (blow_ != g.swt) { blow_ = g.swt; if (a->anim == an) a_play(a, 0, 0); } } else if (g.skid) an = 10, bl = 2; else if (v > 560) an = 2, sp = 120 + v / 4; else if (v > 40) an = 1, sp = 60 + v / 2; else if (g.still > 300) an = 14, bl = 16; else if (g.still > 130) an = 13, bl = 12; break;
        case A_AIR: if (g.kind == J_3 || g.kind == J_BACK || g.kind == J_SIDE || g.kind == J_ROLL) an = g.tm < (g.kind == J_ROLL ? 15 : 24) ? 5 : 4, bl = 4, sp = g.kind == J_BACK || g.kind == J_SIDE ? 150 : g.kind == J_ROLL ? -239 : -299;      /* whole turns: two in 24 steps, or one */
            else if (g.kind == J_LONG) an = 7; else an = g.vy > 0 ? 3 : 4; if (g.kind == J_SPRING && g.tm < 20) an = 5, sp = 179; break;
        case A_POUND0: bl = 3, sp = 210; break; case A_POUND: sp = 700; break;
        case A_CROUCH: if (v > 40 && v < 420) an = 25, sp = 130 + v, bl = 3; break;      // creeps along; faster than that it is still sliding
        case A_POLE: case A_CLIMB: if (g.vy) sp = g.vy > 0 ? 330 : -330; else if (g.vx) an = 26, sp = g.vx > 0 ? 300 : -300; else an = a->anim == 26 ? 26 : 21, sp = 0; bl = 3; break; case A_HANG: if (g.vx) an = 27, sp = g.vx > 0 ? 280 : -280; bl = 3; break; case A_PULL: bl = 1; break;
        case A_SWIM: sp = 100 + v / 3; if (g.swipe > 5) an = 19, bl = 3; pt = CLAMP(-g.vy * 9, -5000, 5600); break;
        case A_WIN: an = g.tm < 24 ? 5 : 15; sp = an == 5 ? 174 : 256; break; case A_ENTER: if (g.hopy == -1) an = 1, sp = 300; break;
        case A_DEAD: bl = 2; break;
    }
    a_play(a, an, bl); if (run) a_tick(a, sp);
    if (g.act == A_BELLY && g.fl) { int nx = g.fl->n[0], nz = g.fl->n[2]; pt = mulq(nx, sinq(g.face)) + mulq(nz, cosq(g.face)); pt = pt * 5215 / 4096; } catpitch += (pt - catpitch) / 3;
    int d = angdiff(catyaw, g.face); catyaw += ABS(d) > 12000 ? d : d / 2;
    int sy = ONE, sx = ONE, want = g.act == A_POUND0 ? -420 : g.act == A_POUND ? 900 : g.act == A_AIR ? CLAMP(ABS(g.vy) / 4, 0, 420) : 0; static int wg; if (g.ground && !wg) squashy = g.act == A_POUNDL ? -1500 : -650; wg = g.ground; squashy += (want - squashy) / 3; sy += squashy; sx -= squashy / 2;
    if (g.mega) { int k = g.mega < 20 ? g.mega : MIN(20, 360 - g.mega); s += k * 160; if (g.mega < 60 && g.mega & 2) s = s * 7 / 8; }
    if (g.act == A_ENTER && g.hopy != -1 && g.tm > 9) { s = s * MAX(0, 17 - g.tm) / 8; if (s < 200) return; }
    if (g.act != A_ENTER && (g.act != A_SWIM || g.y < W->water - U(1.2)) && !(g.act >= A_POLE && g.act <= A_PULL)) { int b = g.act == A_WIN ? U(.27) : g.act == A_DEAD ? g.tm < 66 ? MIN(g.tm, 16) * U(.31) / 16 : U(.31) + MIN(g.tm - 66, 9) * U(.21) / 9 : 0; shadow(g.x - mulq(sinq(g.face), b), y, g.z - mulq(cosq(g.face), b), g.mega ? 5200 : 2300, 20); }      // upright, he stands on his hind paws
    if (g.act == A_POUND) for (int i = 0; i < 5; i++) { int h = U(.9) + ((i * 7 + frameno / 2) % 5) * 500; e_bind(-1); e_quad(v3(g.x + sinq(i * 6553) / 3, y + U(1.1) + h / 2, g.z + cosq(i * 6553) / 3), 180, h, 0, 0, 1, 1, 0, 0xffffff, 13, 49); }
    if (g.inv && g.act != A_HURT && g.act != A_WIN && g.inv & 2) return;
    static int lean; lean += ((g.act == A_BELLY ? CLAMP(-g.lean * 5, -4200, 4200) : 0) - lean) / 5; int by = g.act == A_BELLY && g.spd > 500 ? sinq(g.tick * 2600) >> 6 : 0;
    // no paw and no ear under the ground: in a somersault, a cheer or a landing he is lifted by as much as he would sink in
    if (g.act != A_SWIM && !(g.act >= A_POLE && g.act <= A_PULL) && g.act != A_ENTER && a->anim < NLOW) {
        static int low; const s8 *L = (const s8 *)LOW[a->anim]; int t = -L[1 + MIN((a->pos >> 4) / MAX(1, L[0]), 15)] * 32; low = t > low ? t : low + (t - low) / 3; int up = mulq(low, mulq(s, sy)), f = floor_at(g.x, y + U(.5), g.z, 0), h = f; for (int i = 0; i < 4; i++) { int q = floor_at(g.x + sinq(i * 8192 + 4096) / 4, y + U(.5), g.z + cosq(i * 8192 + 4096) / 4, 0); if (q > h && q < f + U(.4)) h = q; }
        for (Bx *q = bx; q < bx + nbx; q++) if (g.x > q->x0 && g.x < q->x1 && g.z > q->z0 && g.z < q->z1 && q->y1 <= y + U(.5) && q->y1 > f) f = h = q->y1; if (f > -(1 << 25)) y = MAX(y, f + (h - f) / 2 + up);
    }
    int bx_ = g.act >= A_WALL && g.act <= A_PULL ? 0 : U(.055), X = g.x - mulq(sinq(g.face), bx_), Z = g.z - mulq(cosq(g.face), bx_);      // his nose never goes into a wall he stands at
    Mtx m; if (catpitch > 100 || catpitch < -100 || lean > 100 || lean < -100) m_euler(&m, v3(X, y + by, Z), catpitch, catyaw, lean, s); else m_yaw(&m, v3(X, y, Z), catyaw, s); m_scale(&m, sx, sy, sx);
    e_amb(0xc8c8c8, 0x707078); e_actor(a, tcat, &m, 20, 31, 0); if (run && ++blinkt > 95) blinkt = 0; int eye = an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 2 ? 2 : blinkt < 4 ? 3 : 1; int ko = an == 9 ? a_step(a) : 0;      // knocked out: eyes screwed up, then going round, half shut in the swoon, crossed out on the floor
    if (ko) eye = ko < 13 ? 5 : ko < 57 ? 7 + (ko / 3 & 1) : ko < 74 ? 2 : 9; e_part(a->m, eye); if (ko > 81) e_part(a->m, 10); lights();
    if (ko > 12) {      // the stars he sees go round above his head, and on over the floor where he lies
        int fall = CLAMP(ko - 66, 0, 10), hy = U(1.42) * (10 - fall) / 10 + U(.62) * fall / 10, hb = U(.30) + U(.45) * fall / 10, hx = g.x - mulq(sinq(g.face), hb), hz = g.z - mulq(cosq(g.face), hb), in = MIN(ko - 12, 8);
        for (int i = 0; i < 4; i++) { int q = i * 8192 + frameno * 900; sprite(0, v3(hx + sinq(q) * 6 * in / 64, y + hy + (sinq(q * 2) >> 5), hz + cosq(q) * 6 * in / 64), 360 + in * 90, i & 1 ? 0xffd030 : 0xfff090, 31, 44, frameno * 500); }
        static int had; if (run && ko != had) { if (ko == 17) spark(P_DUST, g.x, y + U(.1), g.z, 3, 0); if (ko == 76) spark(P_DUST, hx, y + U(.15), hz, 6, 0), spark(P_STAR, hx, y + U(.5), hz, 5, 0), sfx(S_BUMP), g.shake = 7; if (ko == 97 || ko == 103) spark(P_DUST, g.x, y + U(.1), g.z, 1, 0); had = ko; }
    }
}
// the path of the claws: a bright crescent, thick at its head and thin at its tail, that sweeps past in front of him
static void slash(void) {
    int t = 14 - g.swipe, whirl = g.swn == 2, d = g.swn == 1 ? -1 : 1; if (g.act != A_STAND || !g.swipe || t < 1 || t > (whirl ? 11 : 9)) return;
    enum { N = 8 }; int k = t - 1, len = whirl ? 21000 : 15000, head_ = whirl ? -4000 + k * 4600 : -3000 + MIN(k, 3) * 4400, tail = head_ - len + (k > 4 ? (k - 4) * (whirl ? 2800 : 3600) : 0); if (!whirl && tail < -10500) tail = k > 4 ? -10500 + (k - 4) * 4600 : -10500; if (tail >= head_) return;
    Mtx m; m_yaw(&m, v3(g.x, g.y + (whirl ? U(.75) : U(.72)), g.z), g.face, ONE); e_bind(-1);
    for (int pass = 0; pass < 2; pass++) { e_poly(31, 50, F_FLAT | F_TWO); e_world(&m); GFX_COLOR = pass ? RGB15(31, 31, 31) : RGB15(31, 27, 10); GFX_BEGIN = GL_QUAD_STRIP;
        for (int i = 0; i <= N; i++) { int e = tail + (head_ - tail) * i / N, w = i == N ? 60 : i * U(.70) / (N - 1), r = U(1.55) - (pass ? w / 4 : 0), in = r - (pass ? w / 2 : w), y = whirl ? sinq(e) / 6 : -d * e * (d > 0 ? 1 : -1) / 5, x = d * sinq(e), z = cosq(e), up = pass ? 60 : 0; e_vtx(mulq(x, r), y + up, mulq(z, r)); e_vtx(mulq(x, in), y + up + 200, mulq(z, in)); } }
    e_polys += 4 * N;
}
// hit from above: pressed flat, springs up again, sways. hit with the paw: over and over through the air, and on his back. Stars go round his head, and with a puff he is gone
static void drawgone(int i) {
    Obj *o = ob + i; int k = o->was - O_MOUSE + 1, T = o->tm, sx = ONE, sy = ONE, turn_ = 0; if (k < 1 || k > 9) return; static const short SC[10] = { 0, 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; Actor *a = &foe_[i]; if (a->m != MODEL(MD[FOEI[k]])) a->m = MODEL(MD[FOEI[k]]), a->anim = a->pos = a->blend = 0; int s = SC[k];
    if (!o->st) { sy = T < 3 ? ONE - T * 1147 : 1475 + (sinq((T - 3) * 4433) >> 2) * MAX(0, 20 - T) / 20 + MIN(T - 3, 10) * 49; sx = ONE + (ONE - sy) * 11 / 20; } else { turn_ = T < 15 ? T * 49152 / 15 : 49152 + sinq(T * 4200) / 5; sy = ONE + sinq(MIN(T, 8) * 2048) / 7; sx = 2 * ONE - sy; }
    if (T > KO_END - 6) { int q = MAX(0, KO_END + 1 - T) * 4096 / 7; sx = mulq(sx, q); sy = mulq(sy, q); } if (sx < 60 || sy < 60) return;
    int mid = mulq(BODY[k][0], s), half = mulq(BODY[k][1], s), yaw = o->st ? o->d + 16384 : o->yaw, c = o->st ? mulq(half, sy) + mulq(ABS(sinq(turn_)), half / 3) + 100 : mulq(mid, sy), y = o->y + c; big_ = 1; shadow(o->x, o->y, o->z, mulq(2000, MIN(sx, 5000)), 20); big_ = 0;
    Mtx w; m_euler(&w, v3(0, 0, 0), -turn_, yaw, 0, s); m_scale(&w, sx, sy, sx); V3 p; m_place(&w, v3(0, -BODY[k][0], 0), &p); w.m[9] = o->x + p.x; w.m[10] = y + p.y; w.m[11] = o->z + p.z; a_at(a, -1, MIN(T, 47)); e_actor(a, tfoe[k], &w, 20, 31, F_FOG); if (a->m->nlists > 1) e_part(a->m, 1);      // limbs flung out, flapping, twitching, limp; the eyes crossed out
    if (T > 5 && T < KO_END - 3) for (int j = 0; j < 3; j++) { int q = frameno * 520 + j * 10923; sprite(0, v3(o->x + sinq(q) * 2 / 5, y + c + U(.22) + sinq(q * 2) / 30, o->z + cosq(q) * 2 / 5), 1150, 0xffe858, 31, 44, frameno * 300); }
}
static void drawfoe(int i, int run, int far) {
    if (ob[i].t == O_USED + 100) { drawgone(i); return; }
    if (far > U(20) && ob[i].t >= O_MOUSE && ob[i].t <= O_BAT) { static const short SC[10] = { 0, 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; Obj *o = ob + i; int k = o->t - O_MOUSE + 1; flat_(FLATFOE + k, o->x, o->y, o->z, SC[k], angdiff(cam.yaw, o->yaw) < 0 ? -ONE : ONE, 20, 31, 0); return; }      // so small that a picture does
    Obj *o = ob + i; int t = o->t, gone = t == O_USED + 100, big = 0; if (gone) t = o->was; if (t == O_BIG) big = 1, t = O_MOUSE + o->a; if (t < O_MOUSE || t > O_BAT) return; int k = t - O_MOUSE + 1, an = 0, sp = 256; Actor *a = &foe_[i];
    static const short SC[10] = { 0, 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; int s = SC[k] * (big ? 11 : 4) / 4;
    if (t == O_FROG) an = o->st ? 1 : 0; if (t == O_DOG) an = o->st ? 1 : 3; if (t == O_BAT) an = 0, sp = o->st ? 420 : 300; if (t == O_CROW) sp = 300; if (big) { an = t == O_FROG ? o->vy ? 1 : 2 : t == O_CROW ? 1 : t == O_CRAB ? 1 : t == O_SPIDER ? o->tm > 34 && o->st < 8 ? 2 : 1 : 0; sp = t == O_CROW && o->vy ? 420 : o->vy ? 300 : 220; } if (gone) sp = 0;
    if (a->m != MODEL(MD[FOEI[k]])) { a->m = MODEL(MD[FOEI[k]]); a->anim = an; a->pos = 0; a->blend = 0; } a_play(a, an, 4); if (run) a_tick(a, sp);
    int y = o->y; if (t == O_SPIDER && !big) { e_poly(31, 24, F_FLAT | F_TWO); e_bind(-1); Mtx q; m_yaw(&q, v3(o->x, y + U(.55), o->z), g.cy, 4 * ONE); e_world(&q); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int h = (ceil_at(o->x, o->hy, o->z) - y - U(.55)) / 4; h = CLAMP(h, 100, U(7)); e_vtx(-14, 0, 0); e_vtx(14, 0, 0); e_vtx(14, h, 0); e_vtx(-14, h, 0); }      // the thread he hangs on goes up to the ceiling
    if (!gone && t != O_PUFFER) { big_ = 1; shadow(o->x, y, o->z, big ? 7000 : 2000, 20); big_ = 0; }
    Mtx w; m_yaw(&w, v3(o->x, y, o->z), o->yaw, s); if (big && o->st < 8) { static int land, was; if (run) { if (o->vy < -300) was = 1; else if (!o->vy && was) was = 0, land = 14; if (land) land--; } int q = o->vy > 200 ? ONE + MIN(o->vy, 1500) / 4 : o->vy < -200 ? ONE + 160 : land ? ONE - (sinq(land * 2340) >> 2) * land / 14 : o->tm > HOP(o) - 9 && o->tm <= HOP(o) + 2 ? ONE - MIN(o->tm - HOP(o) + 9, 9) * 100 : ONE + (sinq(frameno * 260) >> 6), f = ONE + (ONE - q) / 2; m_scale(&w, f, q, f); }      /* crouches before a leap, stretches in it, gives way when he lands, breathes */ if (gone) m_scale(&w, ONE, o->st ? -ONE : 900, ONE); if (big && o->st == 8) { int j = o->tm & 2 ? 260 : -260, q = ONE + MAX(o->tm, 0) * 18; m_scale(&w, q + j, q - j, q + j); } if (big && o->st == 9) { int m = o->tm, h = m < 6 ? ONE - m * 480 : m < 26 ? 1216 + (sinq(m * 5200) >> 6) : m < 34 ? 1216 + (m - 26) * 520 : ONE + (sinq((m - 34) * 5461) * MAX(0, 46 - m) >> 6), f = ONE + (ONE - h) * 2 / 5; m_scale(&w, f, h, f); if (m > 26) sp = 500; }      // flat as a pancake; then he shakes himself up again, over his full height and back
    e_actor(a, tfoe[k], &w, 20, 31, gone && o->st ? F_MIRROR : 0); if (big && a->m->nlists > 1 && (o->st == 8 || (o->st == 9 && o->tm < 26))) e_part(a->m, 1);
}
// the door of the house: a frame in the wall, bright white light in it that nothing shades, and a glow round it and on the floor
static void sheet(int x0, int x1, int y0, int y1, int z0, int z1, u32 in, u32 out, int al) {      // brightest in the middle
    e_poly(al, 40, F_FLAT | F_TWO); GFX_BEGIN = GL_TRIANGLES; int X[5] = { x0, x1, x1, x0, x0 }, Y[5] = { y0, y0, y1, y1, y0 }, Z[5] = { z0, z0, z1, z1, z0 };
    for (int i = 0; i < 4; i++) { GFX_COLOR = COL5(in); e_vtx((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); GFX_COLOR = COL5(out); e_vtx(X[i], Y[i], Z[i]); e_vtx(X[i + 1], Y[i + 1], Z[i + 1]); } e_polys += 4;
}
// one shine round a light: a soft picture without any rim. warm fires never burn quite evenly
static void shine(V3 p, int w, int al, u32 col, int id) { int f = sinq(frameno * 620 + p.x) / 70 + sinq(frameno * 1290 + p.z) / 120; w = mulq(w, ONE + f); if (!e_seen(p, w)) return; V3 e = v3((cam.eye.x - p.x) >> 6, (cam.eye.y - p.y) >> 6, (cam.eye.z - p.z) >> 6); e_bind(tglow); e_quad(v3(p.x + e.x, p.y + e.y, p.z + e.z), w, w, 0, 0, 32, 32, 0, col, al, id); }
static void flame(V3 p, int w, int h, int k, u32 col) { int i = (frameno / 3 + k) & 7; e_bind(tflame); e_quad(v3(p.x, p.y + h * 47 / 100, p.z), k & 8 ? -w : w, h, 0, i * 32, 32, i * 32 + 32, 0, col, 31, 46 + (k & 3)); }
// the fire in the hearth: two logs, and flames that lick up in front of each other. side: the hearth opens to -x
static void fire(V3 p, int side) {
    int s = side ? U(1.25) : ONE; e_poly(31, 5, F_FLAT); if (side) slab(p.x + U(.1), p.y, p.z, U(.95), U(.26), U(.16), twood, 16384 / 2, 0xa06848), slab(p.x - U(.35), p.y, p.z, U(.75), U(.22), U(.14), twood, 16384 / 2, 0xc08058); else slab(p.x, p.y, p.z - U(.10), U(.80), U(.22), U(.13), twood, 0, 0xa06848), slab(p.x, p.y, p.z + U(.30), U(.62), U(.18), U(.11), twood, 0, 0xc08058);
    for (int i = 0; i < 4; i++) { static const s8 X[4] = { -10, 10, 0, 3 }, H[4] = { 30, 28, 42, 24 }; int a = mulq(X[i] * 240, s), z = i * 220 - 300, h = mulq(H[i] * 190, s); V3 q = side ? v3(p.x - z, p.y + U(.10), p.z + a) : v3(p.x + a, p.y + U(.10), p.z + z); if (e_seen(q, U(1)) < U(1)) continue; flame(q, h * 3 / 4, h, i * 3 + (i & 1) * 8, i == 3 ? 0xffffff : 0xffe8d8); }
    shine(v3(p.x, p.y + mulq(U(.75), s), p.z), mulq(U(4.6), s), 26, 0xffffff, 45);
}
static void doorway(V3 p, int out) {
    int z = p.z + (out ? -U(.15) : U(.30)), front = (cam.eye.z - z) * (out ? 1 : -1); if (front < U(.1)) return;      // the lens is inside the wall
    int yw = out ? 0 : 16384, b = sinq(frameno * 180) >> 11; thing(out ? M_doorout : M_doorin, tdoor, p.x, p.y, z, yw, ONE, 20, 31, 0);
    Mtx w; m_yaw(&w, v3(p.x, p.y, z), yw, ONE); e_bind(-1); e_world(&w); sheet(-U(1.02), U(1.02), U(.04), U(3.02), U(.10), U(.10), 0xffffff, 0xfff8dc, 31);
    if (inside_ || nightk() > 8) for (int i = 0; i < 3; i++) sheet(-U(1) - i * U(.16), U(1) + i * U(.16), U(.07), U(.07), U(.46), U(1.3) + i * U(.45), 0xffffff, 0xfff4c8, 6 + b), front > U(2.6) ? sheet(-U(1.0) + i * U(.22), U(1.0) - i * U(.22), U(.10), U(3.0) - i * U(.4), U(.20) + i * U(.10), U(.20) + i * U(.10), 0xffffff, 0xffffff, 8 + b) : (void)0;
}
static void golden(V3 p, int yaw, int w, int al, u32 col) { (void)col; Mtx m; m_yaw(&m, v3(p.x, p.y - w * 2 / 10, p.z), yaw, w * 6 / 10); e_actor(goldp, titem, &m, 20, al, 0); }      // solid gold
static void drawthings(int run) {
    int spin = frameno * 260;
    for (int i = 0; i < nob; i++) {
        Obj *o = ob + i; int t = o->t; if (!t || ELSEWHERE(o->z)) continue; V3 p = v3(o->x, o->y, o->z); int far = e_seen(p, t == O_LIFT || t == O_BIG || t == O_KING || t == O_PORTAL || t == O_DOOR || t == O_GATE ? U(3.5) : U(1)); if (!far || far > U(46) || (far > U(34) && (t == O_FISH || t >= O_MOUSE))) continue; if (far < U(1.5) && far < g.dist - U(.6) && t != O_PORTAL && t != O_LIFT && t != O_CRUMB && t != O_DOOR && t != O_GATE) continue;
        Mtx w; const int id = 20;      // all that stands about has the cat's number: shadows keep off it
        switch (t) {
            case O_FISH: case O_POP: e_bind(tfish[(frameno / 5 + i) & 7]); e_quad(v3(p.x, p.y + (sinq(frameno * 300 + i * 4000) >> 5), p.z), U(1.36), U(.68), 0, 0, 32, 16, 0, 0xffffff, 31, id); break;
            case O_BLUE: e_bind(tbfish[frameno / 5 & 7]); e_quad(p, U(1.9), U(.95), 0, 0, 32, 16, 0, 0xffffff, 31, id); if (run && !(rnd() & 15)) spark(P_STAR, p.x, p.y, p.z, 1, 1); break;
            case O_GOLD: if (!o->on) break; golden(v3(p.x, p.y + (sinq(frameno * 220) >> 4), p.z), spin, U(2.2), o->was ? 17 : 31, o->was ? 0x90b8ff : 0xffffff); if (run && !(rnd() & 7)) spark(P_STAR, p.x, p.y, p.z, 1, 0); if (!o->was) shine(p, U(3.4), 22, 0xffffff, 44); break;
            case O_BOX: thing(M_boxq, titem, p.x, p.y, p.z, 0, 4500, id, 31, 0); break; case O_USED: { int u = o->tm ? sinq((8 - o->tm) * 2048) : 0; m_yaw(&w, v3(p.x, p.y + u / 2, p.z), 0, 4500 + u / 7); if (u) m_scale(&w, ONE - u / 12, ONE + u / 9, ONE - u / 12); e_model(MODEL(o->tm > 4 ? M_boxq : M_used), titem, &w, id, 31, F_FOG); break; }
            case O_CRATE: thing(M_crate, titem, p.x, p.y, p.z, 0, 4500, id, 31, 0); break;
            case O_SPRING: m_yaw(&w, p, 0, 5200); m_scale(&w, ONE, 7000, ONE); a_play(&spr_, o->tm > 0, 0); if (o->tm > 12) spr_.pos = 0; if (run) a_tick(&spr_, 200); e_actor(&spr_, titem, &w, id, 31, 0); break;
            case O_LIFT: { e_poly(31, 5, F_FLAT | F_FOG); slab(p.x, p.y - U(.4), p.z, U(1.5), U(.4), U(1.5), twood, 0, 0xffffff); shadow(p.x, p.y - U(1), p.z, 5600, 20); break; }
            case O_CRUMB: { if (o->tm > 26 && o->y < o->hy - U(20)) break; int j = o->st ? (frameno & 2 ? 120 : -120) : 0; e_poly(31, 5, F_FLAT | F_FOG); slab(p.x + j, p.y - U(.4), p.z, U(1), U(.4), U(1), twood, 0, 0xf0a870); break; }
            case O_BELL: { int T = o->tm, j = T ? sinq(T * 5400) * T / 40 >> 5 : 0; m_euler(&w, v3(p.x + (T > 24 ? (T & 1 ? 90 : -90) : 0), p.y, p.z), 0, 0, j * 4, 6200); a_play(&bell_, 0, 0); if (T || (frameno & 63) < 2) { if (run) a_tick(&bell_, T ? 700 : 256); } e_actor(&bell_, titem, &w, id, 31, 0); if (T) for (int k = 0; k < 3; k++) { int q = (40 - T + k * 7) % 21; if (40 - T + k * 7 < 14 || T < 6) continue; sprite(6, v3(p.x, p.y + U(1.05), p.z), U(1.1) + q * 620, 0xffe870, MAX(2, 30 - q * 3 / 2), 45 + k, 0); } break; }      // it swings hard, and its sound runs out in rings
            case O_SIGN: thing(M_sign3, tsign, p.x, p.y, p.z, 0, ONE, id, 31, 0); break;
            case O_PORTAL: { int ok = golds_ >= need[o->a]; thing(ok ? M_carton3 : M_cartonc, tdoor, p.x, p.y, p.z, 0, 8192, 7, 31, 0); if (ok && run && !(rnd() & 3)) spark(P_STAR, p.x, p.y + U(1), p.z, 1, rnd() & 1); break; }
            case O_DOOR: doorway(p, o->a); break; case O_GATE: if (o->a) doorway(p, !o->yaw); else fire(p, 0); break;
            case O_BED: thing(M_basket, titem, p.x, p.y, p.z, 0, 7800, id, 31, 0); break;
            case O_TROPHY: { int n = 0, all = COURSE[o->a].ngold; for (int j = 0; j < 6; j++) n += goldbits[o->a] >> j & 1; e_poly(31, 5, F_FLAT); slab(p.x, p.y, p.z, 900, 700, 900, twood, 0, 0xffffff); if (n) golden(v3(p.x, p.y + U(.62), p.z), spin + i * 2600, n == all ? U(1.3) : U(.95), 31, 0xffffff); break; }
            case O_MILK: { int hop_ = o->on == 2 ? ABS(sinq(o->tm * 1800)) >> 3 : 0; if (o->on == 1) hop_ = U(.42) * (ONE - cosq(o->tm * 1700)) / ONE / 2 + ABS(sinq(o->tm * 1700)) * 3 / 10; m_euler(&w, v3(p.x, p.y + hop_, p.z), o->on == 1 ? o->tm * 1700 : 0, o->on ? o->yaw : spin / 2, o->on == 2 ? sinq(o->tm * 1800) >> 1 : 0, 6000); e_model(MODEL(M_milk), titem, &w, id, 31, F_FOG); if (o->on) big_ = 1, shadow(p.x, p.y, p.z, 1700, id), big_ = 0; break; } case O_TUNA: thing(M_tuna, titem, p.x, p.y, p.z, spin / 2, 7600, id, 31, 0); break;
            case O_SPIKES: thing(M_spikes, titem, p.x, p.y, p.z, 0, 5600, id, 31, 0); break; case O_CHEESE: thing(M_cheese, titem, p.x, p.y, p.z, spin * 3, 6000, id, 31, 0); break;
            case O_KING: { if (g.kst == 6 && g.ktm > 71) break; if (g.kst == 6) { if (run) spark(P_STAR, p.x, p.y + U(2), p.z, 1, 0); } static const s16 AN_[9] = { 8, 1, 12, 7, 6, 5, 9, 2, 3 }; int an = AN_[g.kst], sp = 256; if (g.kst == 1) an = g.inv > 40 ? 10 : 1, sp = 330; if (g.kst == 2) sp = 420; if (g.kst == 8) sp = 400; if (g.kst == 7) an = o->hp == 7 ? 2 : o->hp == 8 ? 4 : 12, sp = 330; if (g.kst == 4 && g.ktm < 12) an = 11; if (g.kst == 3) sp = 400; if (g.kst == 0) sp = 128; a_play(&king_, an, an == 11 ? 1 : 4); if (run) a_tick(&king_, sp); big_ = 1; shadow(p.x, p.y, p.z, 7800, 20); big_ = 0; m_yaw(&w, p, o->yaw, 4200); if (g.kst == 6) { int j = g.ktm & 2 ? 260 : -260, q = ONE + g.ktm * 14; m_scale(&w, q + j, q - j, q + j); } if (g.kst == 5 && g.ktm < 12) { int q = (12 - g.ktm) * 150; m_scale(&w, ONE + q / 2, ONE - q, ONE + q / 2); } e_actor(&king_, tking, &w, 20, 31, 0); if (king_.m->nlists > 3 && (g.kst == 4 || g.kst == 6)) e_part(king_.m, g.kst == 6 ? 1 : 2 + (g.ktm / 3 & 1)); if (g.kst == 4) for (int k = 0; k < 3; k++) sprite(0, v3(p.x + sinq(frameno * 500 + k * 10923), p.y + U(4.2), p.z + cosq(frameno * 500 + k * 10923)), 2400, 0xffe858, 31, 44, 0); break; }
            default: drawfoe(i, run, far);
        }
    }
}
static int look(int near_) { cam.yaw = g.cy; int dx = g.ex - g.tx, dz = g.ez - g.tz; cam.pitch = at2(g.ey - g.ty, hyp(dx, dz)); if (cam.pitch > 8192) cam.pitch -= 32768; cam.eye = v3(g.ex, g.ey, g.ez); if (g.shake) cam.eye.y += (g.tick & 1 ? g.shake : -g.shake) * 40; cam.tanv = FX(.5f); cam.shiftx = cam.shifty = 0; cam.near = near_; cam.far = 72 * ONE; return cam.pitch; }
// one sun; it sinks in the evening, and the stars come out
static void heavens(void) {
    int t = tod % 5700, k = nightk(), sun = t < 3480 ? 3300 - t * 3 / 4 * (THEME == 2 ? 3 : 4) / 4 : t > 5220 ? (t - 5220) * 6 - 200 : -9999; if (sun > 3300) sun = 3300;
    for (int j = 0; j < 1; j++) { int e = sun, y = 13500; if (e < -400) continue; V3 p = v3(cam.eye.x + mulq(sinq(y), 56 * ONE), cam.eye.y + mulq(sinq(e), 56 * ONE), cam.eye.z + mulq(cosq(y), 56 * ONE)); if (!e_seen(p, 6 * ONE)) continue; e_bind(tsun + j); e_quad(p, 9 * ONE, 9 * ONE, 0, 0, 64, 64, 0, 0xffffff, 31, 60); }
    if (k > 14) for (int j = 0; j < 26; j++) { int y = j * 7919 & 32767, e = 1500 + (j * 5077 & 4095), c = cosq(e); V3 p = v3(cam.eye.x + mulq(mulq(sinq(y), c), 58 * ONE), cam.eye.y + mulq(sinq(e), 58 * ONE), cam.eye.z + mulq(mulq(cosq(y), c), 58 * ONE)); if (!e_seen(p, ONE)) continue; e_bind(tsun + 1); int s = 2600 + (j % 3) * 1100 + (sinq(frameno * 200 + j * 3000) >> 3); e_quad(p, s, s, 0, 0, 8, 8, 0, 0xffffff, 31, 61); }
}
#define SEAM (4 * ONE + 7)                                              // pieces overlap by a hair: rounding leaves cracks between them otherwise
static void drawworld(int run) {
    if (THEME == 5 && (g.z < -U(44)) != shaft_) shaft_ ^= 1, behind();
    int cp = look(700), hz = 96 - (int)((s64)96 * sinq(cp) / MAX(1, cosq(cp)) * ONE / cam.tanv), fy = CLAMP(104 - hz, 0, 64); bg_move(-((s16)(g.cy * 2) * 3 >> 7), fy, 0, 0); dusk();
    int wet = cam.eye.y < W->water - 200; e_begin(); cam.far = shaft_ ? 110 * ONE : inside_ ? 60 * ONE : 72 * ONE; if (wet) e_fog(crs_ == 7 ? 0x489010 : THEME == 4 ? 0x187050 : 0x2070d0, 1 * ONE, 26 * ONE, 100); else if (THEME == 0) e_fog(0, 0, 0, 0); else if (shaft_) e_fog(fogc_, 34 * ONE, 100 * ONE, 80); else e_fog(fogc_, (crs_ == 7 ? 30 : THEME == 4 ? 16 : 26) * ONE, 72 * ONE, THEME == 4 ? 104 : 96);
    // the ground: pieces that can be seen
    int np = W->npiece; static u8 vis[256]; int nv = 0; for (int i = 0; i < np && i < 256; i++) { const Piece *p = PC + i; if (!ELSEWHERE(p->z) && e_seen(v3(p->x, p->y, p->z), p->r)) vis[nv++] = i; }
    int nm = 0; for (int k = 0; k < nv; k++) { const Piece *p = PC + vis[k]; int ex = MAX(0, ABS(cam.eye.x - p->x) - U(8)), ez = MAX(0, ABS(cam.eye.z - p->z) - U(8)), near_ = MAX(ex, ez); Mtx m; m_yaw(&m, v3(p->x, p->y, p->z), 0, SEAM); for (int j = 0; j < p->n; j++) { const List *l = LS + p->first + j; if (l->mat == 255) continue; if (COURSE[g_n].mat[l->mat] == MISTMAT) { nm++; continue; } e_poly(31, 1, F_FLAT | F_FOG); int b3 = mat3[l->mat]; e_bind(b3 >= 0 ? near_ < U(2) ? mat_[l->mat] : near_ < U(6) ? mat1[l->mat] : near_ < U(12) ? mat2[l->mat] : b3 : near_ < U(7) ? mat_[l->mat] : near_ < U(20) ? mat1[l->mat] : mat2[l->mat]); e_world(&m); e_list(DL + l->at, l->len); e_polys += l->n; } }
    if (nm) for (int k = 0; k < nv; k++) { const Piece *p = PC + vis[k]; Mtx m; m_yaw(&m, v3(p->x, p->y, p->z), 0, SEAM); for (int j = 0; j < p->n; j++) { const List *l = LS + p->first + j; if (l->mat == 255 || COURSE[g_n].mat[l->mat] != MISTMAT) continue; e_poly(31, 33, F_FLAT); e_bind(mat_[l->mat]); e_world(&m); e_list(DL + l->at, l->len); e_polys += l->n; } }      // the feet of the buildings are lost in haze
    if (THEME == 2) for (int i = 0; i < 3; i++) { Mtx m; m_yaw(&m, v3(cam.eye.x, -U(4.2) - i * U(3.) + (sinq(frameno * 60 + i * 9000) >> 5), cam.eye.z), 0, 8 * ONE); if (cam.eye.y < m.m[10] + U(.5)) continue; e_poly(8 + i * 4, 34 + i, F_FLAT | F_TWO); e_bind(-1); e_world(&m); GFX_COLOR = COL5(fogc_); GFX_BEGIN = GL_QUADS; int w = U(7.6); e_vtx(-w, 0, w); e_vtx(w, 0, w); e_vtx(w, 0, -w); e_vtx(-w, 0, -w); e_polys++; }      // and a sea of fog lies between them, thicker the deeper one looks
    if (!inside_ && !wet) heavens(); lights(); drawcat(run); slash(); drawthings(run);
    if (g.act == A_WIN) { int t = MIN(g.tm, 12); golden(v3(g.x, g.y + U(1.0) + t * U(.085) + (sinq(frameno * 300) >> 5), g.z), frameno * 330, U(1.25), 31, 0xffffff); }      // he holds it up over his head
    // scenery: everything that can be seen, always. Plants are flat pictures that turn to the lens
    for (int i = 0; i < W->nprop; i++) {
        const Prop *q = PR + i; if (ELSEWHERE(q->z)) continue; int z = e_seen(v3(q->x, q->y + q->s, q->z), q->s * 2 + ONE); if (!z) continue;
        if (q->m == 100) { if (z < U(34)) for (int j = 0; j < 4; j++) { int l = (frameno + j * 32 + i * 13) & 127; sprite(1, v3(q->x + (sinq(l * 160 + j * 5000) >> 4) + l * 14, q->y + l * 90, q->z), mulq(2600 + l * 34, q->s), 0xf0e8f4, MIN(17, (127 - l) / 4), 43 + (j & 1), l * 40); } continue; }      // smoke from a chimney
        if (q->m == 102) { if (z < U(40)) fire(v3(q->x, q->y, q->z), 1); continue; }      // the hearth in the big house
        if (q->m == 101) { V3 p = v3(q->x, q->y - U(.10), q->z); int h = U(1.15) + (sinq(frameno * 800 + i * 6000) >> 5); flame(p, h * 3 / 4, h, i * 3, 0xffffff); if (z < U(16)) flame(v3(p.x + ((cam.eye.x - p.x) >> 6), p.y, p.z + ((cam.eye.z - p.z) >> 6)), h / 2, h * 6 / 10, i * 3 + 13, 0xffffff); shine(v3(q->x, q->y + U(.30), q->z), U(3.8), 27, 0xffffff, 45); continue; }      // the fire of a torch
        int f = SCF[THEME][q->m];
        if (z < g.dist - U(.7)) { int dx = q->x - cam.eye.x, dz = q->z - cam.eye.z; if (hyp(dx, dz) < (q->big ? U(3.3) : U(2.2)) && q->y < cam.eye.y) continue; }      // the lens stands in it
        if (f < 0) { Mtx w; m_yaw(&w, v3(q->x, q->y, q->z), q->yaw, q->s); e_model(MODEL(MD[SCN[THEME][q->m]]), tscene, &w, 20, 31, F_FOG); continue; }
        flat_(f, q->x, q->y, q->z, q->s, ONE, 20, 31, F_FOG);
        if ((f == FLATLAMP || f == FLATLAMP + 1) && nightk() > 4 && z < U(48)) { int k = nightk(); V3 l = v3(q->x, q->y + mulq(FLATS[f][1] * 8 * 41 / 50, q->s), q->z); shine(l, mulq(U(3.6), q->s), 24 * k / 32, 0xffffff, 45); shine(l, mulq(U(1.1), q->s), 30 * k / 32, 0xffffff, 46);
            if (z < U(26)) { Mtx m; int r = U(2.1); m_yaw(&m, v3(q->x, q->y + U(.05), q->z), 0, ONE); e_poly(17 * k / 32, 47, F_FLAT | F_FOG); e_bind(tglow); e_world(&m); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; corner(0, 32, -r, 0, r); corner(32, 32, r, 0, r); corner(32, 0, r, 0, -r); corner(0, 0, -r, 0, -r); e_polys++; } }      // the lamp shines at night, and there is light on the ground below it
    }
    for (int k = 0; k < nv; k++) { const Piece *p = PC + vis[k]; const List *l = LS + p->first + p->n - 1; if (l->mat != 255) continue; int z = e_seen(v3(p->x, p->y, p->z), p->r); if (z > U(30)) continue; Mtx m; V3 e = cam.eye; int L = ONE - lift(p->x, p->y, p->z); for (int i = 0; i < 2; i++) { int K = i ? ONE - L : ONE + L; m_yaw(&m, v3(e.x + mulq(p->x - e.x, K), e.y + mulq(p->y - e.y, K), e.z + mulq(p->z - e.z, K)), 0, 4 * K); gx_wait(); GFX_POLY_FORMAT = POLY_SHADOW | POLY_CULL_NONE | (i && THEME ? POLY_FOG : 0) | POLY_ALPHA(9) | POLY_ID(i ? 20 : 0); e_bind(-1); e_world(&m); e_list(DL + l->at, l->len); e_polys += l->n; } }
    // water, a sheet that goes with the cat
    if (W->water > -400 * ONE) { int bxx = (g.x >> 15) * 8 * ONE, bz = (g.z >> 15) * 8 * ONE, o = (crs_ == 7 ? frameno : frameno * 5) & 2047, R = THEME == 3 ? 5 : 4; e_poly(crs_ == 7 ? 28 : THEME == 4 ? 20 : 19, 42, F_FLAT | F_TWO | F_FOG); for (int i = -R; i < R; i++) for (int j = -R; j < R; j++) { V3 c = v3(bxx + (i * 8 + 4) * ONE, W->water, bz + (j * 8 + 4) * ONE); if (!e_seen(c, 6 * ONE)) continue; int far = MAX(ABS(cam.eye.x - c.x), ABS(cam.eye.z - c.z)); e_bind(far < U(6) ? twater : far < U(11) ? water1 : water2); Mtx m; m_yaw(&m, c, 0, ONE); e_world(&m); GFX_COLOR = COL5(crs_ == 7 ? 0xffffff : WCOL[THEME]); GFX_BEGIN = GL_QUADS; int a = -4 * ONE, b = 4 * ONE; corner16(o, o / 2 + 2048, a, 0, b); corner16(o + 2048, o / 2 + 2048, b, 0, b); corner16(o + 2048, o / 2, b, 0, a); corner16(o, o / 2, a, 0, a); e_polys++; } }
    if (crs_ == 7 && !wet) for (int i = 0; i < 14; i++) { int t = (frameno + i * 37) % 150, n = (frameno + i * 37) / 150 * 7 + i * 13, a = n * 5077 & 32767, r = U(15.6) + (n * 977 & 8191) * 3; V3 p = v3(mulq(sinq(a), r), W->water, i & 1 ? mulq(cosq(a), r) : U(12) + (n * 3331 & 32767) * 3); if (t > 104 || ABS(p.x) > U(23) || (ABS(p.x) < U(6) && p.z > U(12))) continue; int w = t < 90 ? 900 + t * 38 : 4300 + (t - 90) * 160; p.y += t < 90 ? w / 3 : U(.5); sprite(t < 90 ? 1 : 6, p, w, t < 90 ? 0xc8ff50 : 0xe8ffa0, t < 90 ? 31 : 28 - (t - 90) * 2, 44, 0); }      // bubbles swell in the goo, and burst
    if (wet && !inside_) { int s = sinq(cam.yaw), c = cosq(cam.yaw), cp_ = cosq(cam.pitch), D = 60 * ONE; e_bind(-1); e_quad(v3(cam.eye.x - mulq(mulq(s, cp_), D), cam.eye.y - mulq(sinq(cam.pitch), D), cam.eye.z - mulq(mulq(c, cp_), D)), 100 * ONE, 70 * ONE, 0, 0, 1, 1, 0, 0x2870c8, 31, 40); }      // below the surface no sky shows
    // sparks
    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) { int L = b->life, k = b->max, al = L < 4 ? L * 8 - 1 : 31; V3 p = v3(b->x, b->y, b->z);
        switch (b->t) { case P_DUST: sprite(1, p, 1200 + (k - L) * 260, 0xffffff, MIN(al, 20), 43, 0); break; case P_BLAST: { int q = k - L, id = 49 + (q & 3), r = (b - bit) * 5000; if (q > 8) { sprite(12, p, 3600 + q * 170, q > 11 ? 0x8c8494 : 0xb87860, MIN(28, L * 6), id, r); break; } V3 e = v3((cam.eye.x - p.x) >> 5, (cam.eye.y - p.y) >> 5, (cam.eye.z - p.z) >> 5), p1 = v3(p.x + e.x, p.y + e.y, p.z + e.z), p2 = v3(p1.x + e.x, p1.y + e.y, p1.z + e.z); int w = 2400 + q * 560;
            sprite(11, p, w, q < 6 ? 0xff7820 : 0xd84820, 31, id, r); sprite(11, p1, w * (12 - q) / 15, 0xffc830, 31, id, r + 1800); if (q < 6) sprite(11, p2, w * (8 - q) / 16, 0xffffe0, 31, id, r); break; } case P_STAR: sprite(0, p, 500 + MIN(L, k - L) * 170, b->col ? 0x70d0ff : 0xffe858, 31, 44, L * 1500); break; case P_SHARD: sprite(2, p, 2000, SH[THEME], 31, 45, L * 2700); break; case P_DROP: sprite(3, p, 1700, g_n == 7 ? 0x80f040 : 0xa0d8ff, 31, 46, 0); break; case P_BUB: sprite(6, p, 700 + (k - L) * 24, 0xe8f8ff, MIN(al, 24), 46, 0); break; case P_ZED: sprite(4, p, 1500 + (k - L) * 40, 0xffffff, al, 47, 0); break;
            case P_RING: { Mtx m; m_yaw(&m, v3(p.x, p.y + 100, p.z), 0, ONE); e_poly(MIN(31, L * 2 + 4), 48, F_FLAT); e_bind(tfx); e_world(&m); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int w = U(.6) + (k - L) * (b->col == 3 ? 800 : b->col ? 1500 : 700); corner(32, 32, -w, 0, w); corner(48, 32, w, 0, w); corner(48, 16, w, 0, -w); corner(32, 16, -w, 0, -w); } } }
}
// ------------------------------------------------------------------ counters above, map and words below
static int board, tab, wmsg; static int hold;
static void wrapped(int x, int y, int w, const char *s, u32 col) { char l[64], b[64]; int n = 0; l[0] = 0; for (;;) { int k = 0; while (*s && *s != ' ' && *s != '\n' && k < 40) b[k++] = *s++; b[k] = 0; char t[128]; sprintf(t, n ? "%s %s" : "%s%s", l, b); if (n && ui_width(t, 1) > w) { ui_ink(x, y, l, col); y += 13; strcpy(l, b); } else { strncpy(l, t, 63); l[63] = 0; } n = 1; if (*s == '\n' || !*s) { ui_ink(x, y, l, col); y += 17; n = 0; l[0] = 0; if (!*s) return; } s++; } }
static void head(const char *t) { ui_clear(0, 0, 256, 31); ui_center(128, 11, t, 1, 0); }
static void foot(const char *t) { ui_clear(0, 158, 256, 34); ui_center(128, 168, t, 1, 0); }
static void list(void) {
    ui_clear(14, 32, 228, 124); ui_rect(19, 37, 218, 114, 0xfff4d8); int n = COURSE[crs].ngold; if (!crs || crs == 8) { char b[40]; sprintf(b, "%d GOLDEN FISH FOUND", golds_); ui_ink(28, 46, b, 0xb85010); for (int i = 1; i < 8; i++) { int k = 0; for (int j = 0; j < 6; j++) k += goldbits[i] >> j & 1; if (golds_ >= need[i]) sprintf(b, "%s  %d/%d", COURSE[i].name, k, COURSE[i].ngold); else sprintf(b, "NEEDS %d GOLDEN FISH", need[i]); ui_ink(28, 60 + (i - 1) * 13, b, golds_ < need[i] ? 0x9890a0 : k == COURSE[i].ngold ? 0xc89000 : 0x283880); } return; }
    for (int i = 0; i < n; i++) { int got = goldbits[crs] >> i & 1; sub_icon(0, 0, 200); ui_ink(28, 44 + i * 18, got ? "+" : "-", got ? 0xe09000 : 0x9890a0); ui_ink(40, 44 + i * 18, COURSE[crs].gold[i], got ? 0xc08000 : 0x283880); }
}
static void moves(void) {
    static const char *const T[8][2] = { { "B, B, B", "3 JUMPS, HIGHER EACH" }, { "R + B", "BACKFLIP" }, { "RUN, R + B", "LONG JUMP" }, { "TURN, B", "SIDE FLIP" }, { "RUN, A", "DIVE. THEN B: UP" }, { "AIR, R", "LAND WITH A BANG" }, { "WALL, B", "WALL JUMP" }, { "WATER", "A: DIVE   B: UP, OUT" } };
    ui_clear(14, 32, 228, 124); ui_rect(19, 37, 218, 114, 0xfff4d8); for (int i = 0; i < 8; i++) { ui_ink(26, 42 + i * 13, T[i][0], 0xb85010); ui_ink(98, 42 + i * 13, T[i][1], 0x283880); }
}
#define FOOT "SELECT: MAP, LIST, MOVES"
static void page(void) { if (tab == 2) moves(); else if (tab) list(); }
static void panel(void) { ui_panel(COURSE[crs].map); head(COURSE[crs].name); foot(FOOT); page(); wmsg = -1; }
static void counters(void) {
    if (dbg_on && !paused) { const char *h; for (int i = 0; i < 4; i++) if ((h = dbg_hint(i))) hud_text(4, 44 + i * 14, h, 0); if (dbg_fly) { char a[24], b[24]; dbg_text(a, b); hud_text(4, 26, a, 1); hud_text(150, 26, b, 0); } }
    char b[24]; hud_icon(0, 4, 3); sprintf(b, "X%02d", g.fish); hud_text(22, 8, b, 0); hud_icon(5, 56, 2); sprintf(b, "X%d", lives); hud_text(75, 8, b, 0); for (int i = 0; i < 5; i++) hud_icon(i < g.hp ? 6 : 7, 100 + i * 12, 3); hud_icon(1, 204, 3); sprintf(b, "X%02d", golds_); hud_text(223, 8, b, 1);
    if (g.timer) { hud_icon(8, 106, 20); sprintf(b, "%02d", (g.timer + 29) / 30); hud_text(126, 26, b, g.timer < 300 ? 2 : 0); } if (g.nblue && g.blue && g.blue < g.nblue) { sprintf(b, "BLUE %d/%d", g.blue, g.nblue); hud_text(4, 26, b, 0); }
    if (crs == 7 && g.khp && g.kst) for (int i = 0; i < 5; i++) hud_icon(i < g.khp ? 6 : 7, 98 + i * 12, 174); if (g.act == A_WIN) { hud_text(86, 150, "GOLDEN FISH!", 1); int w = ui_width(COURSE[crs].gold[g.wong], 1); hud_text(128 - w / 2, 166, COURSE[crs].gold[g.wong], 0); }
    if (board != 2 && !tab && !paused) { const int k = COURSE[crs].k; int x = mq(g.x - COURSE[crs].ox, k) >> 12, y = mq(g.z - COURSE[crs].oz, k) >> 12; if (wmsg < 0) sub_icon(5, CLAMP(x, 16, 240) - 8, CLAMP(y, 40, 150) - 8); if (!crs && wmsg < 0) for (int i = 0; i < nob; i++) if (ob[i].t == O_PORTAL && (frameno & 32 || golds_ < need[ob[i].a])) sub_icon(golds_ >= need[ob[i].a] ? 1 : 7, (mq(ob[i].x - COURSE[0].ox, COURSE[0].k) >> 12) - 8, (mq(ob[i].z - COURSE[0].oz, COURSE[0].k) >> 12) - 8); else if (crs) { } }
    if (board == 1) { int m = g.msgt ? g.msg : -1; if (m > 0) hold = 20; else if (hold && wmsg >= 0) { hold--; m = wmsg; } if (m != wmsg) { ui_hold(30, 162); wmsg = m; if (m < 0) { ui_clear(14, 32, 228, 126); page(); foot(FOOT); } else { ui_clear(14, 32, 228, 126); ui_rect(20, 38, 216, 112, 0xfff4d8); if (m < 40) wrapped(28, 52, 200, SIGNS[m - 1], 0x283880); else if (m == 101) wrapped(28, 52, 200, "A: DIVE DOWN\nB: SWIM UP AND JUMP OUT\nR: SINK", 0x283880); else if (m == 102) wrapped(28, 64, 200, "HOME! WALK IN.", 0x283880); else if (m == 103) wrapped(28, 64, 200, "OUT INTO THE YARD.", 0x283880); else if (m == 104) wrapped(28, 60, 200, "YOUR BASKET. A LITTLE REST HEALS ALL YOUR HEARTS.", 0x283880); else if (m == 100) wrapped(28, 64, 200, "DING! THE CLOCK IS RUNNING. FIND THE GOLDEN FISH!", 0xc82030); else { int c = m % 10; char b[64]; if (m < 50) { wrapped(28, 52, 200, COURSE[c].name, 0xb85010); wrapped(28, 74, 200, "JUMP INTO THE BOX!", 0x283880); } else { sprintf(b, "THIS BOX OPENS WITH %d GOLDEN FISH.", need[c]); wrapped(28, 64, 200, b, 0xc82030); } } } ui_show(); } }
}
// ------------------------------------------------------------------ playing
static int pausemenu(void) {
    int k = 0, n = crs ? 3 : 2; paused = 1; sfx(S_COUNT); snd_volume(300); const char *O[3] = { "PLAY ON", crs ? "START AGAIN" : "SAVE AND STOP", "GO HOME" };
    for (int d = -1;;) { if (d != k) { d = k; ui_hold(30, 162); ui_clear(14, 32, 228, 124); ui_rect(19, 37, 218, 114, 0xfff4d8); for (int i = 0; i < n; i++) { int y = 48 + i * 34; ui_card(48, y, 160, 27, i == k ? 0xf09010 : 0x7088c0); ui_center(128, y + 9, O[i], 1, i == k ? 0xffffff : 0xc8d4f0); } foot("A: OK"); ui_show(); } hud_begin(); counters(); hud_text(108, 90, "PAUSE", 1); drawworld(0); picture(); e_input(); if (down & (KEY_DOWN | KEY_RIGHT)) k = (k + 1) % n, sfx(S_COUNT); if (down & (KEY_UP | KEY_LEFT)) k = (k + n - 1) % n, sfx(S_COUNT); if (tdown && ty > 46 && ty < 48 + n * 34 && tx > 44 && tx < 212) { k = (ty - 46) / 34; if (k >= n) k = n - 1; break; } if (down & KEY_START) { k = 0; break; } if (down & KEY_A) break; }
    paused = 0; snd_volume(1024); sfx(S_POWER); panel(); return k;
}
static int from_;
static void out_(int bx, int by, int bz, int r, int only) {      // he comes out of a box or a door on the side with the most room for the camera, and looks at whoever plays
    static const s8 D[4][2] = { { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 } }; int best = 0, k_ = -1; for (int m = 1; m < 7 && k_ < 0; m += 5) for (int n = 0; n < 5; n++) { int k = n < 4 ? n : k_; if (k < 0 || (n < 4 && only && n)) continue; int x = bx + D[k][0] * r, z = bz + D[k][1] * r, f = floor_at(x, by + U(1), z, 0); if (ABS(f - by) >= U(m)) continue; place(x, f, z, at2(-D[k][0] * 4096, -D[k][1] * 4096) & 32767); if (n < 4 && g.dist > best + U(.4)) best = g.dist, k_ = k; if (n == 4) g.face = (g.face + 16384) & 32767, g.inv = 0, catyaw = 0; }
}
static void back(void) { if (!from_) return; for (int i = 0; i < nob; i++) if (from_ == 8 ? ob[i].t == O_DOOR : ob[i].t == O_PORTAL && ob[i].a == from_) { out_(ob[i].x, ob[i].y, ob[i].z, from_ == 8 ? U(1.9) : U(2.6), from_ == 8); break; } from_ = 0; }
static int play(int n) {                                                      // -> next course, -1: no lives left, -2: stop, -3: the king is beaten
    enter_(n); if (!n) back(); board = 1; tab = n && n != 8; hold = 0; panel(); music(TUNE[n]); int fd = -16, late = 0, intro = n && n != 8 ? 60 : 0, base = g.cy, won = 0, dead = 0, res = -9;
    for (;;) {
        e_input(); keys = held; KD_ = down; dbg_keys(); if (dbg_skip && !dead) { res = (n + 9 + dbg_skip) % 9; dead = 1; fd = -16; } dbg_skip = 0; if (intro) { intro--; keys = 0; KD_ = 0; { int k = intro * intro * 2600 / 3600; g.cy = base + k; } if (down & (KEY_A | KEY_B) && intro < 45) intro = 0, g.cy = base; }
        if (down & KEY_START && !intro && g.act != A_DEAD && g.act != A_WIN && g.act != A_ENTER && !dead) { int k = pausemenu(); if (k == 1) res = n ? n : -2; if (k == 2) from_ = n, res = 0; if (k) dead = 1; continue; }
        if (down & KEY_SELECT && !dbg_fly) { tab = (tab + 1) % 3; wmsg = -1; ui_hold(30, 162); ui_clear(14, 32, 228, 126); page(); foot(FOOT); ui_show(); sfx(S_COUNT); }
        if (dbg_cmd) { int c = dbg_cmd; dbg_cmd = 0; if (c >= 10000) { int x = U(c / 100 % 100 - 50), z = U(c % 100 - 50), y = (c / 10000 - 1) * U(4); y = floor_at(x, y > 0 ? y : U(60), z, 0); place(x, y, z, 16384); g.inv = 0; } else if (c > 999) { int i = c - 1000; if (i < 200 && i < nob) { place(ob[i].x, ob[i].y, ob[i].z + U(1.5), 16384); g.ground = 0; g.act = A_AIR; } } else if (c == 94) g.hp = 0, g.act = A_DEAD, g.tm = 0; else if (c == 93) lives = 0; else if (c == 95) g.khp = 0, g.kst = 6, g.ktm = 0; else if (c == 96) memset(goldbits, 63, 7), golds_ = count_(); else if (c == 91) { for (int i = 0; i < nob; i++) if (ob[i].t == O_KING) place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); g.khp = 0; g.kst = 6; g.ktm = 0; } else if (c == 92) { for (int i = 0; i < nob; i++) if (ob[i].t == O_BIG) { ob[i].hp = 0, ob[i].st = 8, ob[i].tm = -20; place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); } } else if (c == 97) g.mega = 360; else if (c == 75 || c == 76) { static int k; for (int i = 0; i < nob; i++) if (ob[i].t >= O_MOUSE && ob[i].t <= O_BAT && !(k >> (ob[i].t - O_MOUSE) & 1)) { Obj *o = ob + i; k |= 1 << (o->t - O_MOUSE); place(o->x, o->y, o->z + U(1.6), 16384); g.inv = 200; extern void beat_(Obj *, int); beat_(o, c == 76); o->tm = 1; o->d = 0; break; } } else if (c == 99) place(-U(14.6), U(44.2), -U(104), 8192); else if (c == 69) dbg[3] = dbg[4] = 0; else if (c == 66) tod = 3700; else if (c == 67) tod = 0; else if (c == 68) tod = 3240; else if (c == 98) { place(-U(18), U(1.95), -U(16.58), 16384); g.ground = 0; g.act = A_HANG; g.tm = 0; g.floory = U(3); g.wn[0] = 0; g.wn[2] = 4096; g.vx = g.vy = g.vz = 0; } else if (c >= 80 && c < 89) { res = c - 80; dead = 1; } else if (c >= 100 && c < 200) g.cy = (c - 100) * 328, g.cman = 90; else if (c >= 60 && c < 68) { for (int i = 0; i < nob; i++) if (ob[i].t == O_GOLD && ob[i].a == c - 60) { ob[i].on = 1; place(ob[i].x, ob[i].y - U(1), ob[i].z + U(1.4), 16384); } } }
        int v0 = vbl; tod++; if (!intro) step(); else g.tick++, camera(0);
        if (g.shown < 0) { g.shown = 0; music(TUNE[n]); } if (n == 5 && g.timer && !g.timed) g.timed = 1, music(M_SLIDE); if (g.timed && !g.timer && g.act != A_WIN) g.timed = 0, music(TUNE[n]);
        if (g.act == A_WIN && !won) { won = 1; golds_ = count_(); memcpy(sv.bits, goldbits, 8); if (g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); store(); page(); if (n == 7) music(M_CLEAR); } else if (g.act != A_WIN && won) { won = 0; if (n == 7) dead = 1, res = -3; }
        if (g.act == A_DEAD && g.tm > 124 && !dead) { dead = 1; if (!dbg_on && --lives < 0) res = -1; else res = n; } if (g.act == A_ENTER && g.enter < 64 && g.tm > 18 && !dead) dead = 1, res = g.enter - 1; if (g.act == A_ENTER && g.enter >= 64) fd = -MIN(16, g.tm);
        if (dead) { if (--fd < -16) break; } else if (fd < 0) fd++; if (g.enter < 0 && !dead) fade(MAX(-16, g.enter - 2)); else fade(MAX(fd, -16));
        hud_begin(); counters(); if (intro && intro < 58) { int w = ui_width(COURSE[n].name, 1); hud_text(128 - w / 2, 92, COURSE[n].name, 1); } drawworld(1);
#ifdef COUNT
        { extern int e_nv, e_np; if (e_nv > dbg[4]) dbg[4] = e_nv; if (e_np > dbg[3]) dbg[3] = e_np; e_nv = e_np = 0; }
#endif
        dbg[1] = vbl - v0; e_end(); dbg[3] = MAX(dbg[3], e_usep); dbg[4] = MAX(dbg[4], e_usev); hud_end(); e_vsync(2); late += vbl - v0 > 2; dbg[6] = late; frameno += 2; dbg[7] = g.x; dbg[2] = g.y; dbg[5] = g.z; dbg[0] = g.act | g.hp << 8 | n << 16;
    }
    if (n && res == 0) from_ = n; if (n < 8 && g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); fade(-16); e_vsync(1); return res;
}
// ------------------------------------------------------------------ title and cards
static int cheat;                                                          // the secret list of places was opened: every box in the yard is open as well
static void places(int k) { ui_hold(0, 192); ui_clear(0, 0, 256, 192); ui_center(128, 8, "PICK A PLACE", 1, 0xffd848); ui_card(32, 20, 192, 168, 0x3060b0); for (int i = 0; i < 9; i++) ui_center(128, 28 + i * 18, !i ? "THE YARD" : i == 8 ? "INSIDE THE HOUSE" : COURSE[i].name, 1, i == k ? 0xffd848 : 0xc8d8f8); ui_show(); }
static int title(void) {
    int list = -1; cheat = dbg_on = 0;
    enter_(0); place(-U(.7), 0, U(1.5), 3000); int tlogo = e_tex(T_logo, 16); dbg[7] = tlogo; ui_panel(S_title); music(M_TITLE); int fd = -16, out = 0, any = count_() > 0 || sv.seen, sel = any, dr = -1, wipe = 0; board = 2;
    for (int a = 0;; a += 26) {
        e_input(); static const u16 CODE[7] = { KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_A, KEY_B, KEY_SELECT }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && list < 0) code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A;      // up down left right A B select; the A of it does not start the game
        if (list < 0 && !out && code == 7) { code = 0; list = 0; sel = any; dr = sel; wipe = 0; sfx(S_POWER); places(0); down = 0; } if (dr != sel) { dr = sel; ui_hold(0, 192); ui_clear(0, 0, 256, 192); if (any) { ui_center(128, 72, "CONTINUE", 2, sel ? 0 : 0xa0a0c0); ui_center(128, 104, "NEW GAME", 2, !sel ? 0 : 0xa0a0c0); } else ui_center(128, 88, "TOUCH TO START", 2, 0); ui_center(128, 168, "SHAGGY CAT 3D", 1, 0xd0e8ff); ui_show(); }
        g.tick++; int r = U(7.6); g.tx = U(0); g.ty = U(2.2); g.tz = U(0); g.cy = (sinq(a) / 2) & 32767; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.3); g.act = A_STAND; g.spd = 0; g.still = 160; hud_begin(); drawworld(1);
        { e_bind(tlogo); int cy = cosq(cam.yaw), sy = sinq(cam.yaw), cp = cosq(cam.pitch), sp = sinq(cam.pitch), D = ONE, uy = 760 + (sinq(frameno * 200) >> 8); V3 f = v3(-mulq(sy, cp), -sp, -mulq(cy, cp)), u = v3(-mulq(sy, sp), cp, -mulq(cy, sp)); V3 p = v3(cam.eye.x + mulq(f.x, D) + mulq(u.x, uy), cam.eye.y + mulq(f.y, D) + mulq(u.y, uy), cam.eye.z + mulq(f.z, D) + mulq(u.z, uy)); e_quad(p, 4267, 2133, 0, 0, 256, 128, 0, 0xffffff, 31, 50); }
        if (out) fd--; else if (list >= 0) { if (fd < 0) fd++; int k = list; if (down & KEY_DOWN) k = (k + 1) % 9; if (down & KEY_UP) k = (k + 8) % 9; if (tdown && ty >= 22 && ty < 184) { int t = (ty - 22) / 18; if (t == k) out = 1; k = t; } if (k != list) list = k, sfx(S_COUNT), places(k); if (down & (KEY_A | KEY_START)) out = 1; if (out) sfx(S_MEOW), cheat = dbg_on = 1; else if (down & KEY_B) list = -1, dr = -1; } else { if (fd < 0) fd++; if (any && down & (KEY_UP | KEY_DOWN)) sel ^= 1, sfx(S_COUNT); if (tdown && any) { int s = ty < 98; if (s == sel) out = 1; else sel = s, sfx(S_COUNT); } else if (tdown) out = 1; if (down & (KEY_A | KEY_START)) out = 1; if (out) { if (!sel && any && !wipe) { out = 0; wipe = 1; ui_clear(0, 0, 256, 192); ui_center(128, 72, "ERASE THE OLD GAME?", 1, 0xffd848); ui_center(128, 96, "NEW GAME AGAIN: YES", 1, 0); } else sfx(S_MEOW); } if (wipe && sel) wipe = 0; }
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    if (!sel) { memset(&sv, 0, sizeof sv); sv.magic = 0x33444353; } memcpy(goldbits, sv.bits, 8); sv.seen = 1; store(); golds_ = count_(); from_ = 0; return list < 0 ? 0 : list;
}
static void sit(int an, int eye) { cam.eye = v3(0, 6600, 7 * ONE); cam.yaw = cam.pitch = 0; cam.tanv = FX(.35f); cam.shiftx = cam.shifty = 0; cam.near = 400; cam.far = 30 * ONE; e_begin(); e_fog(0, 0, 0, 0); e_soft(0xffffff, 0x303848); Mtx m; m_yaw(&m, v3(0, 0, 0), 1200, 6200); a_play(&cat_, an, 8); a_tick(&cat_, 256); e_actor(&cat_, tcat, &m, 20, 31, 0); e_part(cat_.m, eye); hud_begin(); }
static void words(const char *a, const char *b, int n, int snd) { int t = snd == M_OVER ? 2 : 1; e_tint(0); bg_layers(&LAND[t], 0, 0); bg_sky(SKYS[t][0]); bg_dusk(&LAND[t], 0); bg_move(0, 20, 0, 0); duskk = -1; music(snd); ui_panel(S_title); ui_center(128, 74, a, 2, 0xffd848); ui_center(128, 108, b, 1, 0); for (int i = 0; i < n; i++) { e_input(); sit(snd == M_OVER ? 14 : 15, snd == M_OVER ? 3 : 4); fade(i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0); picture(); if (i > 30 && i < n - 17 && (tdown || down & (KEY_A | KEY_START))) i = n - 17; } }
static void ending(void) {
    sv.crown = 1; store(); int all = count_() >= 37; words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 210, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 180, M_END);
    ui_photo(S_photo); ui_center(128, 172, "THE REAL SHAGGY", 1, 0); for (int i = 0; i < 900; i++) { e_input(); sit(13, 1); fade(i < 16 ? i - 16 : 0); hud_text(76, 24, "THANKS FOR PLAYING", 1); picture(); if (i > 45 && (tdown || down & (KEY_A | KEY_START))) break; } fadeto(0, -16);
}
int main(void) {
    e_init(); cdata = malloc(BIGGEST + 32); for (unsigned i = 0; i < sizeof MD / sizeof *MD; i++) if (ALWAYS(i)) want(i); catdata = M_cat; ui_init(ICOP, ICOT, NICO, FONTSTR, FONTB); fade(-16); tcat = e_tex(T_cat, 0); tfx = e_tex(T_fx, 16); titem = e_tex(T_items, 0); mark0 = e_texmark();
    cat_.m = MODEL(catdata); bell_.m = MODEL(M_bell); gold_.m = MODEL(M_gold); spr_.m = MODEL(M_spring);
    save_init("/shaggy3d.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != 0x33444353 || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = 0x33444353; } memcpy(goldbits, sv.bits, 8); snd_init();
    for (;;) { dbg_state = 1; int n = title(); lives = 5; for (;;) { dbg_state = 2 + n; int r = play(n); if (r == -1) { words("GAME OVER", "SHAGGY NEEDS A NAP", 200, M_OVER); break; } if (r == -2) { store(); break; } if (r == -3) { ending(); break; } n = r; } }
}
