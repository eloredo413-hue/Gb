// Shaggy Cat 3DS on the 3DS: pictures and screens. The rules are the DS game's (g3.c there).
#include "ui.h"
#include "../../../shaggycat-ds/3d/source/g3.h"
#include "data.h"
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
void snd_init(void); void snd_volume(int v);
extern uint32_t KD_;
typedef struct { u32 magic; u8 bits[8], best[8], crown, seen, pad[2]; u32 sum; } Save; static Save sv;
#define THEME (W->theme)
enum { NMDL = sizeof MDL / sizeof *MDL };
static const Model *mdl[NMDL], *mcat; static int mtx[NMDL]; static u8 stay[NMDL];
static int tcat, tblue, tfx, tsky, tskyn, tlight[3], mat_[24], lit__[24], twater, twood, tpix, mark0, frameno, paused, inside_, shaft_, tod, tbody, dbg_cmd;
static Actor cat_, fish_, bell_, spr_, king_, foe_[NO]; static int squashy, blinkt, catyaw, catpitch, bcat = 256;
static const Prop *PR; static const Cyl *CYL;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int count_(void) { int n = 0; for (int i = 0; i < 8; i++) for (int k = 0; k < 8; k++) n += goldbits[i] >> k & 1; return n; }
static void picture(void) { e_end(); hud_end(); e_vsync(2); frameno += 2; }
static void fadeto(int a, int b) { for (int i = a; i != b; i += b > a ? 1 : -1) { fade(i); e_vsync(1); } fade(b); e_vsync(1); }
static int angdiff(int a, int b) { return (s16)((b - a) * 2) / 2; }
// ------------------------------------------------------------------ models by number
static void need_(int k) { if (mdl[k]) return; char b[32]; snprintf(b, sizeof b, "%s.mdl", MDL[k]); mdl[k] = e_file(b, 0, 1); snprintf(b, sizeof b, "%s.tx", MDL[k]); mtx[k] = e_tex(b, 0); }
static void drop(void) { for (int i = 0; i < NMDL; i++) if (mdl[i] && !stay[i]) linearFree((void *)mdl[i]), mdl[i] = 0, mtx[i] = -1; }
// ------------------------------------------------------------------ a place
typedef struct { int np, nl, ni, nv, pad[4]; Piece p[]; } Mesh; typedef struct { u16 mat, page; u32 at, n; } Lst;
static Mesh *gm, *wm_; static u8 *cdata; static struct { int x0, z0, nx, nz; s16 c[][3][2]; } *lm;
static const Lst *lists(const Mesh *m) { return (const Lst *)(m->p + m->np); } static const u16 *index_(const Mesh *m) { return (const u16 *)(lists(m) + m->nl); } static const Wv *corners(const Mesh *m) { return (const Wv *)(index_(m) + ((m->ni + 1) & ~1)); }
static const u32 FOG[6] = { 0xf0d8b0, 0xc4e4f4, 0xf0b4b4, 0xcceafa, 0x141028, 0xe4eefc }, FOGN[6] = { 0xf0d8b0, 0x2c4070, 0x3c2c5c, 0x24406c, 0x141028, 0x3c5080 };
// the time of day goes on wherever the cat is outside: 100 seconds of day, an evening, a minute of night, a morning
static u32 mix8(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) { int x = a >> s & 255, y = b >> s & 255; o |= (u32)(x + ((y - x) * k >> 5)) << s; } return o; }
static int nightk(void) { int t = tod % 5700; return inside_ ? 0 : t < 3000 ? 0 : t < 3480 ? (t - 3000) / 15 : t < 5220 ? 32 : (5700 - t) / 15; }
#define ELSEWHERE(z) (THEME == 5 && ((z) < -U(44)) != shaft_)      // the endless shaft with the slide is a place of its own: from the hill nothing of it can be seen, and nothing of the hill from inside it
//                          sunlight, what the sky gives from above, and from the ground: the same as in the baked light
static const u32 KEY_[6] = { 0xfff0d8, 0xfff4e0, 0xffdcb8, 0xfff8e8, 0xe0e4ff, 0xfff8f0 }, AMB[6] = { 0x707068, 0x6c7480, 0x74707c, 0x707884, 0x5c5c78, 0x788090 };
static int lit_ = -1; static const u8 TUNE[9] = { M_HUB, M_GARDEN, M_HOUSE, M_HARBOR, M_ROOF, M_SNOW, M_CELLAR, M_BOSS, M_HOUSE };
// While a place is loading: Shaggy runs after a mouse, over hills in the colours of the place, and its name hops along
static int ln_, lfull_, lat_, lon_; static u32 ltick; static void corner_f(float x, float y, float z, u32 c) { e_vtxf(x, y, z, 0, 0, 0xff000000 | (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16); }
static int lpic_ = -1; static int thalo, tlogo; static int halo_id(void) { return thalo; }
static void loading(void) {      // the place itself, painted, gliding by; Shaggy runs along below towards the golden fish. All moves by the clock, so a large file does not make it stumble
    static u32 last; u32 now = e_vbl(); if (!lon_ || now - last < 2) return; int step = MIN(now - last, 6); last = now; ltick += step; frameno += 2; int n = ln_, t = n == 7 ? 6 : n == 8 ? 0 : n ? COURSET[n] : 1;
    static const u32 C[7][2] = { { 0xb87840, 0xf8d8a0 }, { 0x3c98f4, 0xd8f4ff }, { 0x7850cc, 0xffb890 }, { 0x40a4f0, 0xe0f8ff }, { 0x100c18, 0x282030 }, { 0x4c84e0, 0xe4f0ff }, { 0x100818, 0x301828 } };
    cam.eye = v3(0, U(1.55), U(7)); cam.yaw = 0; cam.pitch = 0; cam.tanv = FX(.42f); cam.shiftx = cam.shifty = 0; cam.near = 700; cam.far = 90 * ONE; e_focus = U(7); hud_begin(); e_begin(); e_tint(0xffffff); lit_ = -1; Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_bind(-1); e_world(&m); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS;
    { float z = -31, w = 40; corner_f(-w, -3, z, C[t][1]); corner_f(w, -3, z, C[t][1]); corner_f(w, 19, z, C[t][0]); corner_f(-w, 19, z, C[t][0]); corner_f(-w, -20, z, C[t][1]); corner_f(w, -20, z, C[t][1]); corner_f(w, -3, z, C[t][1]); corner_f(-w, -3, z, C[t][1]); }
    if (lpic_ >= 0) { float x = t == 6 ? -6 : -fmodf(ltick * .022f, 66); e_bind(lpic_); for (int i = 0; i < (t == 6 ? 1 : 3); i++) { e_poly(31, 0, F_BACK); e_quad(v3(FX(x + 6 + i * 66), FX(2.2f), FX(-30)), FX(66), FX(33), 0, 0, 512, 256, 0, 0xffffff, 31, 0); } }
    { e_bind(-1); e_world(&m); e_poly(30, 0, F_FLAT | F_TWO); GFX_BEGIN = GL_QUADS; u32 d = 0xd8180c0c, e = 0x00180c0c, f = 0xff180c0c; e_vtxf(-34, -18, -29, 0, 0, f); e_vtxf(34, -18, -29, 0, 0, f); e_vtxf(34, -14, -29, 0, 0, d); e_vtxf(-34, -14, -29, 0, 0, d); e_vtxf(-34, -14, -29, 0, 0, d); e_vtxf(34, -14, -29, 0, 0, d); e_vtxf(34, -3.5f, -29, 0, 0, e); e_vtxf(-34, -3.5f, -29, 0, 0, e); }
    static float f; float want = lfull_ ? MIN(1.f, lat_ / (float)lfull_) : 0; if (lat_ < 2) f = 0; f += (want - f) * (1 - powf(.92f, step)); float cx = -3.7f + 6.6f * f, cy = -1.15f;
    e_light(0, -1720, -3277, -1761, 0xfff8f0); e_light(1, 1500, 2600, 1900, 0x303848); e_amb(0xa0a0a0, 0x787880); e_shine(1500, 4096); e_poly(31, 0, F_FLAT); static Actor c_; if (!c_.m) c_.m = mcat, c_.anim = 2; a_play(&c_, f > .985f ? 6 : 2, 3); a_tick(&c_, 150 * step); m_yaw(&m, v3(FX(cx), FX(cy), 0), 7400, 2700); e_actor(&c_, tcat, &m, 20, 31, 0); e_part(mcat, 1); e_part(mcat, 6);
    if (mdl[X_gold]) { V3 p = v3(FX(3.9f), FX(cy + .55f) + sinq(ltick * 230) / 12, 0); e_poly(31, 0, F_ADD | F_FLAT); e_bind(halo_id()); e_quad(v3(p.x, p.y, p.z - U(.5)), U(2.4), U(2.4), 0, 0, 32, 32, 0, 0xffd860, 18, 0); e_poly(31, 0, F_FLAT); m_yaw(&m, p, ltick * 210, 6600); static Actor gf; if (gf.m != mdl[X_gold]) gf.m = mdl[X_gold], gf.anim = gf.pos = gf.blend = 0; a_tick(&gf, 128 * step); e_actor(&gf, mtx[X_gold], &m, 0, 31, 0); }
    e_bind(tfx); for (int i = 0; i < 5; i++) { int a = (ltick + i * 9) % 45; e_quad(v3(FX(cx - .7f) - a * 120, FX(cy + .08f) + a * 14, FX(.1f)), 700 + a * 42, 700 + a * 42, 16, 0, 32, 16, a * 300, 0xffffff, MAX(0, 15 - a / 3), 43); }
    { const char *w = n && n != 8 ? COURSE[n].name : n ? "INSIDE THE HOUSE" : "THE YARD"; hud_word(128, 30, w, ui_width(w, 2) > 230 ? 26 : 34, 0xffd848, 200); } e_end(); hud_end(); e_vsync(1);
}
static const char *const TIPS[] = { "R AND B TOGETHER: A BACKFLIP, HIGHER THAN ANY JUMP.", "B, B, B WHILE YOU RUN: THE THIRD JUMP IS THE HIGHEST.", "JUMP AT A WALL AND PRESS B AGAIN: A WALL JUMP.", "R IN THE AIR LANDS WITH A BANG. THAT OPENS A LOT OF THINGS.", "CATS CLIMB! TRY IVY, TREES AND LADDERS.", "BLUE FISH BELONG TOGETHER. CATCH THEM ALL FOR A SURPRISE.", "RING A BELL AND THE CLOCK RUNS. BE QUICK!", "BIG ENEMIES DO NOT LIKE A BANG FROM ABOVE.", "SELECT TURNS THE PAGE DOWN HERE: MAP, LIST, MOVES.", "RUN, THEN A: A DIVE. AND B GETS YOU UP AGAIN.", "MILK CAN BE TIPPED OVER. SOMETHING MAY BE IN IT.", "A NAP IN YOUR BASKET HEALS ALL YOUR HEARTS." };
static void wrapped(int x, int y, int w, const char *s, u32 col);
static int cheat, g_n = -1; static void enter_(int n) {
    if (n == g_n && gm) { course(cdata, n); clear_(); memcpy(need, NEED, sizeof need); if (cheat) memset(need, 0, sizeof need); golds_ = count_(); shaft_ = 0; inside_ = THEME == 0 || THEME == 4; a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(foe_, NO); a_reset(&cat_, 1); cat_.m = mcat; catyaw = g.face; squashy = 0; bcat = 256; return; }      /* it is all still here: no waiting */
    char b[32]; g_n = n; hud_begin(); hud_end(); static unsigned tip; if (!tip) tip = 1 + svcGetSystemTick() % 5; ui_panel("title.tx"); ui_center(128, 40, "DID YOU KNOW?", 1, 0xffd848); wrapped(34, 74, 190, TIPS[tip++ % (sizeof TIPS / sizeof *TIPS)], 0x283880); fade(-16); e_vsync(1); e_begin(); e_texreset(mark0); drop(); linearFree(gm); linearFree(wm_); free(cdata); free(lm); wm_ = 0; fade(0); ln_ = n; lat_ = 0; lon_ = 1; lfull_ = 7 + COURSE[n].npage + COURSE[n].nmat + (COURSET[n] == 0 || COURSET[n] == 4 ? 0 : 3); u32 t0 = e_vbl(); lpic_ = -1; e_busy = loading; loading();
    #define NAME(...) (lat_++, snprintf(b, sizeof b, __VA_ARGS__), b)
    lpic_ = e_tex(NAME("bk%d.tx", n == 7 ? 6 : n == 8 ? 0 : n ? COURSET[n] : 1), 0); cdata = e_file(NAME("c%d.bin", n), 0, 0); gm = e_file(NAME("g%d.bin", n), 0, 1); wm_ = e_file(NAME("w%d.bin", n), 0, 1); lm = e_file(NAME("h%d.bin", n), 0, 0);
    course(cdata, n); clear_(); memcpy(need, NEED, sizeof need); if (cheat) memset(need, 0, sizeof need); golds_ = count_(); const u8 *q = (const u8 *)(W + 1); CYL = (void *)(q + W->off[6]); PR = (void *)(q + W->off[7]); shaft_ = 0; { u8 had[NMDL] = { 0 }; for (int i = 0; i < W->nprop; i++) if (PR[i].m < 100) { int k = SCN[THEME][PR[i].m]; if (!mdl[k] && !had[k]) had[k] = 1, lfull_++; } }
    for (int i = 0; i < 3; i++) tlight[i] = i < COURSE[n].npage ? e_tex(NAME("l%d_%d.tx", n, i), 0) : -1; for (int i = 0; i < COURSE[n].nmat; i++) lat_++, mat_[i] = e_tex(MATS[COURSE[n].mat[i]], COURSE[n].mat[i] == MIST ? 1 : 3), lit__[i] = strncmp(MATS[COURSE[n].mat[i]], "m_win", 5) || COURSET[n] == 0 ? 0 : e_tex(MATS[COURSE[n].mat[i] + 1], 3);      /* the same wall by night: its panes shine */ twater = wm_ ? e_tex(MATS[n == 7 ? GOO : WATER], 3) : -1; twood = e_tex(MATS[WOOD], 3);
    inside_ = THEME == 0 || THEME == 4; tsky = tskyn = tbody = -1; if (!inside_) tsky = e_tex(NAME("sky%d.tx", THEME), 1), tskyn = e_tex(NAME("sky%dn.tx", THEME), 1), tbody = e_tex(NAME(THEME == 2 ? "sunl.tx" : "sun.tx"), 0), e_tex("moon.tx", 0); if (THEME != 4) need_(X_tuft);
    for (int i = 0; i < W->nprop; i++) if (PR[i].m < 100) { int k = SCN[THEME][PR[i].m]; if (!mdl[k]) lat_++; need_(k); } for (int i = 0; i < nob; i++) { int t = ob[i].t, k = t == O_BIG ? 1 + ob[i].a : t >= O_MOUSE && t <= O_BAT ? t - O_MOUSE + 1 : 0; if (k) need_(X_mouse + k - 1); if (t == O_KING) need_(X_king); }
    a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(foe_, NO); a_reset(&cat_, 1); cat_.m = mcat; catyaw = g.face; squashy = 0; bcat = 256; lat_ = lfull_;
    while (n && e_vbl() - t0 < 50) { gspWaitForVBlank(); loading(); } e_busy = 0; for (int i = 0; i < 16; i += 2) { fade(-i); gspWaitForVBlank(); gspWaitForVBlank(); loading(); } lon_ = 0; fade(-16);
#ifdef HOOK
    { extern int e_watch; e_watch = 50; }
#endif
    if (!e_new) e_detail = MIN(e_detail, .62f);      // the first pictures are drawn a little simpler, and it gets finer when there is time to spare
}
// how bright it is here, Q8: 256 is full sun (or the usual light of a room)
static int bright(int x, int y, int z) {
    if (!lm) return 256; int fx = x - (lm->x0 << 12) - 2048, fz = z - (lm->z0 << 12) - 2048, X = fx >> 12, Z = fz >> 12, s = 0, w = 0; y = (y + 1600) >> 5;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { int a = X + i, c = Z + j; if (a < 0 || c < 0 || a >= lm->nx || c >= lm->nz) continue; s16 (*q)[2] = lm->c[c * lm->nx + a]; int v = 0; for (int k = 0; k < 3; k++) if (q[k][1] && (q[k][0] <= y || !v)) v = q[k][1]; if (!v) continue; int u = (i ? fx & 4095 : 4096 - (fx & 4095)) * (j ? fz & 4095 : 4096 - (fz & 4095)) >> 14; s += v * u; w += u; } return w ? s / w : 256;
}
// ------------------------------------------------------------------ drawing
static u32 dim(u32 c, int k) { return MIN(255, (int)(c >> 16) * k >> 8) << 16 | MIN(255, (int)(c >> 8 & 255) * k >> 8) << 8 | MIN(255, (int)(c & 255) * k >> 8); }
static int still_;      /* for all that stands about: no shine along its edges, for on flat sides that jumps from dark to bright as one walks by */
static void lights(int b) {      // b: Q8
    b = CLAMP(b, 120, 320) & ~7; if ((b | still_) == lit_) return; lit_ = b | still_; int t = THEME; e_light(0, -1720, -3277, -1761, dim(KEY_[t], b > 256 ? b : 256)); e_light(1, 1500, 2600, 1900, 0x303848); int sh = inside_ ? CLAMP(b * 14, 900, 4096) : CLAMP((b - 112) * 28, 260, 4096), am = b > 200 ? 256 : 150 + (b - 90) * 106 / 110; e_amb(0xa0a0a0, dim(AMB[t], am)); e_shine(still_ ? 0 : t == 4 ? 1500 : 1900 + (b > 200 ? 400 : 0), sh);
}
static void corner(int u, int v, int x, int y, int z) { GFX_TEX_COORD = TEXTURE_PACK(u << 4, v << 4); e_vtx(x, y, z); }
static u32 night_ = 0xffffff;      // what the night leaves of the colours
static void slab(int x, int y, int z, int w, int h, int d, int t, int yw, u32 col) {     // half width, height, half depth; standing on y
    Mtx m; m_yaw(&m, v3(x, y, z), yw, ONE); e_bind(t); e_world(&m); int U = w >> 7, V = h >> 8, D = d >> 7; u32 q = 0; for (int s = 0; s < 24; s += 8) q |= (col >> s & 255) * (night_ >> s & 255) / 255 << s; col = q; u32 c0 = COL5(col), c1 = (c0 >> 1 & 0x3def) + (c0 >> 2 & 0x1ce7); GFX_COLOR = c0; GFX_BEGIN = GL_QUADS;
    corner(0, D, -w, h, d); corner(U, D, w, h, d); corner(U, 0, w, h, -d); corner(0, 0, -w, h, -d);
    corner(0, V, -w, 0, d); corner(U, V, w, 0, d); corner(U, 0, w, h, d); corner(0, 0, -w, h, d); GFX_COLOR = c1; corner(0, V, w, 0, -d); corner(U, V, -w, 0, -d); corner(U, 0, -w, h, -d); corner(0, 0, w, h, -d);
    corner(0, V, w, 0, d); corner(D, V, w, 0, -d); corner(D, 0, w, h, -d); corner(0, 0, w, h, d); corner(0, V, -w, 0, -d); corner(D, V, -w, 0, d); corner(D, 0, -w, h, d); corner(0, 0, -w, h, -d); corner(0, 0, -w, 0, -d); corner(U, 0, w, 0, -d); corner(U, D, w, 0, d); corner(0, D, -w, 0, d); e_polys += 6;
}
static void sprite(int k, V3 p, int w, u32 col, int al, int id, int rot) { int z = e_seen(p, w); if (z < U(1.2)) return; e_bind(tfx); e_quad(p, w, w, k % 4 * 16, k / 4 * 16, k % 4 * 16 + 16, k / 4 * 16 + 16, rot, col, al, id); }
static void glow(int k, V3 p, int w, u32 col, int al, int rot) { if (k == 8) { if (e_seen(p, w) < U(.6)) return; e_poly(31, 0, F_ADD | F_FLAT); e_bind(thalo); e_quad(p, w * 5 / 4, w * 5 / 4, 0, 0, 32, 32, 0, col, al, 0); e_poly(31, 0, F_FLAT); return; }      /* soft, without a rim */ e_poly(31, 0, F_ADD | F_FLAT); sprite(k, p, w, col, al, 0, rot); e_poly(31, 0, F_FLAT); }      // light on top of light
// the soft shadow under whoever moves, draped over the ground
static int shr; static u32 shc; static void shpoly(int (*v)[3], int n) { GFX_BEGIN = GL_TRIANGLES; float k = .118f / shr, c = shr; (void)c; for (int i = 1; i + 1 < n; i++) { int *q[3] = { v[0], v[i], v[i + 1] }; for (int j = 0; j < 3; j++) e_vtxf(q[j][0] / 4096.f, q[j][1] / 4096.f + .012f, q[j][2] / 4096.f, .375f + q[j][0] * k, 1 - .375f + q[j][2] * k, shc); } }
static void shadow(int x, int y, int z, int w, int id) {
    (void)id; int f = floor_at(x, y + U(.5), z, 0); for (Bx *q = bx; q < bx + nbx; q++) if (x > q->x0 && x < q->x1 && z > q->z0 && z < q->z1 && q->y1 <= y + U(.5) && q->y1 > f) f = q->y1; if (f < -(1 << 25)) return; int d = (y - f) >> 5, a = 150 - CLAMP((y - f) >> 8, 0, 70); w -= CLAMP(d, 0, w / 2); a = a * CLAMP(bright(x, f, z) + 40, 110, 256) >> 8;
    e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, v3(x, f, z), 0, ONE); e_world(&m); shr = w * 5 / 4; shc = (u32)a << 24 | 0x281008; drape(x, f, z, shr, shpoly); e_poly(31, 0, F_FLAT);
}
static void dot(int x, int y, int z, int w) { int f = y; if (y < -(1 << 25)) return; e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, v3(x, f, z), 0, ONE); e_world(&m); shr = w * 5 / 4; shc = 110u << 24 | 0x281008; int q[4][3] = { { -shr, 60, shr }, { shr, 60, shr }, { shr, 60, -shr }, { -shr, 60, -shr } }; shpoly(q, 4); e_poly(31, 0, F_FLAT); }      // far off: a plain one
static int big_, blit = -1;
static void thing(int k, int x, int y, int z, int yw, int s, int id, int al, int fl) {
    const Model *m = mdl[k]; if (!m) return; Mtx w; m_yaw(&w, v3(x, y, z), yw, s); lights(blit >= 0 ? blit : bright(x, y, z)); static Actor a; if (m->nb > 1) { if (a.m != m) a.m = m, a.anim = a.pos = a.blend = 0; if (id < 10) a.pos = frameno * 64 % MAX(1, (((const u32 *)m)[8 + m->nlists * 8 + 1] & 0xffff) << 8); e_actor(&a, mtx[k], &w, id, al, fl | F_FOG); return; } e_model(m, mtx[k], &w, id, al, fl | F_FOG);
}
static int pose_ = -1, poseeye;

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
    if (pose_ >= 0) an = pose_, sp = 256, bl = 8;
    a_play(a, an, bl); if (run) a_tick(a, sp);
    if (g.act == A_BELLY && g.fl) { int nx = g.fl->n[0], nz = g.fl->n[2]; pt = mulq(nx, sinq(g.face)) + mulq(nz, cosq(g.face)); pt = pt * 5215 / 4096; } catpitch += (pt - catpitch) / 3;
    int d = angdiff(catyaw, g.face); catyaw += ABS(d) > 12000 ? d : d / 2;
    int sy = ONE, sx = ONE, want = g.act == A_POUND0 ? -420 : g.act == A_POUND ? 900 : g.act == A_AIR ? CLAMP(ABS(g.vy) / 4, 0, 420) : 0; static int wg; if (g.ground && !wg) squashy = g.act == A_POUNDL ? -1500 : -650; wg = g.ground; squashy += (want - squashy) / 3; sy += squashy; sx -= squashy / 2;
    if (g.mega) { int k = g.mega < 20 ? g.mega : MIN(20, 360 - g.mega); s += k * 160; if (g.mega < 60 && g.mega & 2) s = s * 7 / 8; }
    if (g.act == A_ENTER && g.hopy != -1 && g.tm > 9) { s = s * MAX(0, 17 - g.tm) / 8; if (s < 200) return; }
    if (g.act != A_ENTER && (g.act != A_SWIM || g.y < W->water - U(1.2)) && !(g.act >= A_POLE && g.act <= A_PULL)) { int b = g.act == A_WIN ? U(.27) : g.act == A_DEAD ? g.tm < 66 ? MIN(g.tm, 16) * U(.31) / 16 : U(.31) + MIN(g.tm - 66, 9) * U(.21) / 9 : 0; shadow(g.x - mulq(sinq(g.face), b), y, g.z - mulq(cosq(g.face), b), g.mega ? 5200 : 2300, 20); }      // upright, he stands on his hind paws
    if (g.act == A_POUND) for (int i = 0; i < 7; i++) { int h = U(1.1) + ((i * 7 + frameno / 2) % 5) * 600; e_bind(tfx); e_poly(31, 0, F_ADD | F_FLAT); e_quad(v3(g.x + sinq(i * 4681) / 2, y + U(1.1) + h / 2, g.z + cosq(i * 4681) / 2), 700, h, 0, 32, 16, 48, 0, 0xfff0c0, 16, 49); }
    if (g.inv && g.act != A_HURT && g.act != A_WIN && g.inv & 2) return;
    static int lean; lean += ((g.act == A_BELLY ? CLAMP(-g.lean * 5, -4200, 4200) : 0) - lean) / 5; int by = g.act == A_BELLY && g.spd > 500 ? sinq(g.tick * 2600) >> 6 : 0;
    // no paw and no ear under the ground: in a somersault, a cheer or a landing he is lifted by as much as he would sink in
    if (g.act != A_SWIM && !(g.act >= A_POLE && g.act <= A_PULL) && g.act != A_ENTER && a->anim < NLOW) {
        static int low; const s8 *L = LOW[a->anim]; int fr = a->pos >> 8, nf = L[0], t = -L[1 + MIN(fr * 16 / (nf * 4), 15)] * 32; low = t > low ? t : low + (t - low) / 3; int up = mq(low, mq(s, sy)), f = floor_at(g.x, y + U(.5), g.z, 0), h = f; for (int i = 0; i < 4; i++) { int q = floor_at(g.x + sinq(i * 8192 + 4096) / 4, y + U(.5), g.z + cosq(i * 8192 + 4096) / 4, 0); if (q > h && q < f + U(.4)) h = q; }
        for (Bx *q = bx; q < bx + nbx; q++) if (g.x > q->x0 && g.x < q->x1 && g.z > q->z0 && g.z < q->z1 && q->y1 <= y + U(.5) && q->y1 > f) f = h = q->y1; if (f > -(1 << 25)) y = MAX(y, f + (h - f) / 2 + up);
    }
    int bx_ = g.act >= A_WALL && g.act <= A_PULL ? 0 : U(.055), X = g.x - mulq(sinq(g.face), bx_), Z = g.z - mulq(cosq(g.face), bx_);      // his nose never goes into a wall he stands at
    Mtx m; if (catpitch > 100 || catpitch < -100 || lean > 100 || lean < -100) m_euler(&m, v3(X, y + by, Z), catpitch, catyaw, lean, s); else m_yaw(&m, v3(X, y, Z), catyaw, s); m_scale(&m, sx, sy, sx);
    bcat += (bright(g.x, g.y, g.z) - bcat) / 5; lights(bcat); e_actor(a, tcat, &m, 20, 31, F_FOG); if (run && ++blinkt > 95) blinkt = 0; int eye = an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 2 ? 2 : blinkt < 4 ? 3 : 1; int ko = an == 9 && pose_ < 0 ? a->pos >> 9 : 0;      // knocked out: eyes screwed up, then going round, half shut in the swoon, crossed out on the floor
    if (ko) eye = ko < 13 ? 5 : ko < 57 ? 7 + (ko / 3 & 1) : ko < 74 ? 2 : 9; e_part(a->m, pose_ >= 0 ? poseeye : eye); if (ko > 81) e_part(a->m, 10); if (e_seen(v3(g.x, g.y, g.z), U(3)) < U(g.mega ? 11 : 6)) e_part(a->m, 6);      // the whiskers
    if (ko > 12) {      // the stars he sees go round above his head, and on over the floor where he lies
        int fall = CLAMP(ko - 66, 0, 10), hy = U(1.42) * (10 - fall) / 10 + U(.62) * fall / 10, hb = U(.30) + U(.45) * fall / 10, hx = g.x - mulq(sinq(g.face), hb), hz = g.z - mulq(cosq(g.face), hb), in = MIN(ko - 12, 8);
        for (int i = 0; i < 4; i++) { int q = i * 8192 + frameno * 900; V3 p = v3(hx + sinq(q) * 6 * in / 64, y + hy + (sinq(q * 2) >> 5), hz + cosq(q) * 6 * in / 64); sprite(0, p, 260 + in * 60, i & 1 ? 0xffd030 : 0xfff090, 31, 44, frameno * 500); }
        static int had; if (run && ko != had) { if (ko == 17) spark(P_DUST, g.x, y + U(.1), g.z, 3, 0); if (ko == 76) spark(P_DUST, hx, y + U(.15), hz, 9, 0), spark(P_STAR, hx, y + U(.5), hz, 6, 0), sfx(S_BUMP), g.shake = 7; if (ko == 97 || ko == 103) spark(P_DUST, g.x, y + U(.1), g.z, 1, 0); had = ko; }
    }
   
}
// the path of the claws: a bright crescent, thick at its head and thin at its tail, that sweeps past in front of him
static void slash(void) {
    int t = 14 - g.swipe, whirl = g.swn == 2, d = g.swn == 1 ? -1 : 1; if (g.act != A_STAND || !g.swipe || t < 1 || t > (whirl ? 11 : 9)) return;
    enum { N = 16 }; int k = t - 1, len = whirl ? 21000 : 15000, head_ = whirl ? -4000 + k * 4600 : -3000 + MIN(k, 3) * 4400, tail = head_ - len + (k > 4 ? (k - 4) * (whirl ? 2800 : 3600) : 0); if (!whirl && tail < -10500) tail = k > 4 ? -10500 + (k - 4) * 4600 : -10500; if (tail >= head_) return;
    Mtx m; m_yaw(&m, v3(g.x, g.y + (whirl ? U(.75) : U(.72)), g.z), g.face, ONE); e_bind(-1);
    for (int pass = 0; pass < 2; pass++) { e_poly(pass ? 30 : 22, 50, F_FLAT | F_TWO | (pass ? 0 : F_ADD)); e_world(&m); GFX_COLOR = pass ? RGB15(31, 31, 31) : RGB15(31, 24, 8); GFX_BEGIN = GL_QUAD_STRIP;
        for (int i = 0; i <= N; i++) { int e = tail + (head_ - tail) * i / N, w = i == N ? 60 : i * U(.70) / (N - 1), r = U(1.55) - (pass ? w / 4 : 0), in = r - (pass ? w / 2 : w), y = whirl ? sinq(e) / 6 : -d * e * (d > 0 ? 1 : -1) / 5, x = d * sinq(e), z = cosq(e), up = pass ? 60 : 0; e_vtx(mulq(x, r), y + up, mulq(z, r)); e_vtx(mulq(x, in), y + up + 200, mulq(z, in)); } }
    e_polys += 4 * N;
}
static float mid_[16], half_[16]; static void body(int k) { const Model *m = mdl[X_mouse + k]; const u8 *v = (const u8 *)m + m->vofs; float a = 99, b = -99; for (int i = 0; i < m->nv; i++, v += 28) { float y = ((const float *)v)[1]; if (y < a) a = y; if (y > b) b = y; } mid_[k] = (a + b) / 2; half_[k] = (b - a) / 2; }
static int slope(int x, int y, int z, int a, int r) { int p = floor_at(x + mq(sinq(a), r), y + U(.6), z + mq(cosq(a), r), 0), q = floor_at(x - mq(sinq(a), r), y + U(.6), z - mq(cosq(a), r), 0); if (ABS(p - y) > U(.6) || ABS(q - y) > U(.6)) return 0; return at2(p - q, 2 * r); }
// hit from above: pressed flat, springs up again, sways. hit with the paw: over and over through the air, and on his back. Stars go round his head, and with a puff he is gone
static int ko_anim(const Model *m) { return m->nanim - 1; }
static void drawgone(int i) {
    Obj *o = ob + i; int t = o->was, k = t - O_MOUSE, T = o->tm, sx = ONE, sy = ONE, turn_ = 0; if (k < 0 || k > 8) return; static const short SC[9] = { 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; Actor *a = &foe_[i]; if (!mid_[k] && !half_[k]) body(k); if (a->m != mdl[X_mouse + k]) a->m = mdl[X_mouse + k], a->anim = a->pos = a->blend = 0; int s = SC[k];
    if (!o->st) { float q = T < 3 ? 1 - T * .28f : .36f + .16f * expf(-(T - 3) * .16f) * sinf((T - 3) * .85f) + MIN(T - 3, 10) * .012f; sy = q * 4096; sx = (1 + (1 - q) * .55f) * 4096; } else { turn_ = T < 15 ? T * 40960 / 15 : 8192 * 5 + sinq(MIN(T - 15, 8) * 4096) / MAX(6, T - 11); turn_ = T < 15 ? T * 49152 / 15 : 49152 + sinq(T * 4200) / 5; sy = ONE + sinq(MIN(T, 8) * 2048) / 7; sx = 2 * ONE - sy; }
    if (T > KO_END - 6) { int q = MAX(0, KO_END + 1 - T) * 4096 / 7; sx = mq(sx, q); sy = mq(sy, q); } if (sx < 60 || sy < 60) return;
    int mid = mid_[k] * s, half = half_[k] * s, yaw = o->st ? o->d + 16384 : o->yaw, c = o->st ? mq(half, sy) + mq(ABS(sinq(turn_)), half / 3) + 100 : mq(mid, sy), y = o->y + c; big_ = 1; shadow(o->x, o->y, o->z, mq(2000, MIN(sx, 5000)), 20); big_ = 0;
    Mtx w; m_euler(&w, v3(0, 0, 0), -turn_, yaw, 0, s); m_scale(&w, sx, sy, sx); V3 p; m_place(&w, v3(0, -(int)(mid_[k] * 4096), 0), &p); w.m[9] = o->x + p.x; w.m[10] = y + p.y; w.m[11] = o->z + p.z; lights(bright(o->x, o->y, o->z)); a->anim = ko_anim(a->m); a->blend = 0; a->pos = MIN(T, 47) << 8; e_actor(a, mtx[X_mouse + k], &w, 20, 31, F_FOG); e_part(a->m, 1);      // limbs flung out, flapping, twitching, limp; the eyes crossed out
    if (T > 5 && T < KO_END - 3) for (int j = 0; j < 3; j++) { int q = frameno * 520 + j * 10923; sprite(0, v3(o->x + sinq(q) * 2 / 5, y + c + U(.22) + sinq(q * 2) / 30, o->z + cosq(q) * 2 / 5), 1150, 0xffe858, 31, 44, frameno * 300); }
}
static void drawfoe(int i, int run, int far) {
    if (ob[i].t == O_USED + 100) { drawgone(i); return; }
    Obj *o = ob + i; int t = o->t, gone = t == O_USED + 100, big = 0; if (gone) t = o->was; if (t == O_BIG) big = 1, t = O_MOUSE + o->a; if (t < O_MOUSE || t > O_BAT) return; int k = t - O_MOUSE + 1, an = 0, sp = 256; Actor *a = &foe_[i];
    static const short SC[10] = { 0, 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; int s = SC[k] * (big ? 11 : 4) / 4;
    if (t == O_FROG) an = o->st ? 1 : 0; if (t == O_DOG) an = o->st ? 1 : 3; if (t == O_BAT) an = 0, sp = o->st ? 420 : 300; if (t == O_CROW) sp = 300; if (big) { an = t == O_FROG ? o->vy ? 1 : 2 : t == O_CROW ? 1 : t == O_CRAB ? 1 : t == O_SPIDER ? o->tm > 34 && o->st < 8 ? 2 : 1 : 0; sp = t == O_CROW && o->vy ? 420 : o->vy ? 300 : 220; if (mdl[X_mouse + k - 1] && an >= ko_anim(mdl[X_mouse + k - 1])) an = 0; } if (gone) sp = 0;
    if (a->m != mdl[X_mouse + k - 1]) { a->m = mdl[X_mouse + k - 1]; a->anim = an; a->pos = 0; a->blend = 0; } a_play(a, an, 4); if (run) a_tick(a, sp);
    int y = o->y; if (t == O_SPIDER && !big) { e_poly(31, 24, F_FLAT | F_TWO); e_bind(-1); Mtx q; m_yaw(&q, v3(o->x, y + U(.6), o->z), g.cy, ONE); e_world(&q); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int h = ceil_at(o->x, o->hy, o->z) - y - U(.6); h = CLAMP(h, U(.2), U(7.9)); e_vtx(-50, 0, 0); e_vtx(50, 0, 0); e_vtx(50, h, 0); e_vtx(-50, h, 0); }
    if (!gone && t != O_PUFFER) { big_ = 1; if (far > U(26)) dot(o->x, y, o->z, big ? 7000 : 2000); else shadow(o->x, y, o->z, big ? 7000 : 2000, 20); big_ = 0; }
    Mtx w; if (!big && (t == O_MOUSE || t == O_DOG || t == O_CRAB || t == O_ROBO || (t == O_FROG && !o->st))) { static s16 px[NO], pz[NO]; if (far < U(26)) { int A = slope(o->x, y, o->z, o->yaw, U(.42)), B = slope(o->x, y, o->z, o->yaw + 8192, U(.32)); px[i] += (A - px[i]) / 3; pz[i] += (B - pz[i]) / 3; } m_euler(&w, v3(o->x, y + (ABS(px[i]) + ABS(pz[i])) / 50, o->z), -px[i], o->yaw, pz[i], s); } else m_yaw(&w, v3(o->x, y, o->z), o->yaw, s); if (big && o->st < 8) { static int land, was; if (run) { if (o->vy < -300) was = 1; else if (!o->vy && was) was = 0, land = 14; if (land) land--; } int q = o->vy > 200 ? ONE + MIN(o->vy, 1500) / 4 : o->vy < -200 ? ONE + 160 : land ? ONE - (sinq(land * 2340) >> 2) * land / 14 : o->tm > HOP(o) - 9 && o->tm <= HOP(o) + 2 ? ONE - MIN(o->tm - HOP(o) + 9, 9) * 100 : ONE + (sinq(frameno * 260) >> 6), f = ONE + (ONE - q) / 2; m_scale(&w, f, q, f); }      /* crouches before a leap, stretches in it, gives way when he lands, breathes */ if (gone) m_scale(&w, ONE, o->st ? -ONE : 900, ONE); if (big && o->st == 8) { int j = o->tm & 2 ? 260 : -260, q = ONE + MAX(o->tm, 0) * 18; m_scale(&w, q + j, q - j, q + j); } if (big && o->st == 9) { int m = o->tm, h = m < 6 ? ONE - m * 480 : m < 26 ? 1216 + (sinq(m * 5200) >> 6) : m < 34 ? 1216 + (m - 26) * 520 : ONE + (sinq((m - 34) * 5461) * MAX(0, 46 - m) >> 6), f = ONE + (ONE - h) * 2 / 5; m_scale(&w, f, h, f); if (m > 26) sp = 500; }      // flat as a pancake; then he shakes himself up again, over his full height and back
    lights(bright(o->x, y, o->z)); e_actor(a, mtx[X_mouse + k - 1], &w, 20, 31, (gone && o->st ? F_MIRROR : 0) | F_FOG); if (big && (o->st == 8 || (o->st == 9 && o->tm < 26))) e_part(a->m, 1);
}
static V3 nearer(V3 p, int d) { float x = (cam.eye.x - p.x) / 4096.f, y = (cam.eye.y - p.y) / 4096.f, z = (cam.eye.z - p.z) / 4096.f, l = sqrtf(x * x + y * y + z * z); if (l < .1f) return p; l = MIN(d, l * 2048) / l; return v3(p.x + x * l, p.y + y * l, p.z + z * l); }      // light stands in front of the wall behind it, never half in it
// the door of the house: a frame in the wall, bright white light in it that nothing shades, and a glow round it and on the floor
static void sheet(int x0, int x1, int y0, int y1, int z0, int z1, u32 in, u32 out, int al) {      // brightest in the middle
    e_poly(al, 40, F_FLAT | F_TWO | (al < 31 ? F_ADD : 0)); GFX_BEGIN = GL_TRIANGLES; int X[5] = { x0, x1, x1, x0, x0 }, Y[5] = { y0, y0, y1, y1, y0 }, Z[5] = { z0, z0, z1, z1, z0 };
    for (int i = 0; i < 4; i++) { GFX_COLOR = COL5(in); e_vtx((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); GFX_COLOR = COL5(out); e_vtx(X[i], Y[i], Z[i]); e_vtx(X[i + 1], Y[i + 1], Z[i + 1]); } e_polys += 4;
}
// the fire in the hearth: two logs, and flames that lick up in front of each other
static void fire(V3 p, int side) {      /* side: a large one whose hearth opens to -x */
    e_poly(31, 5, F_FLAT); if (side) slab(p.x + U(.1), p.y, p.z, U(1.15), U(.30), U(.18), twood, 8192, 0xa06848), slab(p.x - U(.35), p.y, p.z, U(.9), U(.25), U(.15), twood, 8192, 0xc08058); else slab(p.x, p.y, p.z - U(.10), U(.80), U(.22), U(.13), twood, 0, 0xa06848), slab(p.x, p.y, p.z + U(.30), U(.62), U(.18), U(.11), twood, 0, 0xc08058);
    for (int i = 0; i < 7; i++) { static const s8 X[7] = { -9, 9, -4, 5, 0, -6, 6 }, H[7] = { 17, 18, 25, 27, 32, 15, 14 }; int t = frameno / 2 * 3 + i * 5, f = t / 8 + i, z = p.z - U(.06) + i * 90, h = H[i] * 180 + (sinq(t * 700) >> 3) + (sinq(t * 1130) >> 4); if (side) h = h * 7 / 5; int a = X[i] * (side ? 370 : 260) + (sinq(t * 500 + i * 6000) >> 5); V3 q = side ? v3(p.x - (z - p.z), p.y + U(.14) + h / 2, p.z + a) : v3(p.x + a, p.y + U(.12) + h / 2, z); if (e_seen(q, U(1)) < U(1)) continue;
        static const u32 K[7] = { 0xf05820, 0xf05820, 0xff8420, 0xff8420, 0xffb028, 0xffd850, 0xffd850 }; int c = 13 + f % 3; e_bind(tfx); e_quad(q, h * 3 / 4, h, c % 4 * 16, c / 4 * 16, c % 4 * 16 + 16, c / 4 * 16 + 16, 0, K[i], 31, 20); }
    V3 l = side ? v3(p.x - U(.6), p.y + U(1), p.z) : v3(p.x, p.y + U(.7), p.z + U(.5)); int k = side ? 6 : 4; glow(8, nearer(l, U(.8)), U(1.4) * k + (sinq(frameno * 900) >> 1) + (sinq(frameno * 1570) >> 2), 0xff7a20, 15, 0); glow(8, l, U(.6) * k + (sinq(frameno * 1200) >> 2), 0xffc050, 17, 0);
}
static void doorway(V3 p, int out) {
    int z = p.z + (out ? -U(.15) : U(.30)), front = (cam.eye.z - z) * (out ? 1 : -1); if (front < U(.1)) return;      // the lens is inside the wall
    int yw = out ? 0 : 16384, b = sinq(frameno * 180) >> 11; blit = MAX(200, bright(p.x + (out ? 0 : U(1.4)), p.y, p.z + (out ? U(1.4) : 0))); thing(out ? X_doorout : X_doorin, p.x, p.y, z, yw, ONE, 20, 31, 0); blit = -1;
    Mtx w; m_yaw(&w, v3(p.x, p.y, z), yw, ONE); e_bind(-1); e_world(&w); e_poly(31, 0, F_FLAT | F_TWO | F_BRIGHT); GFX_BEGIN = GL_QUADS;      // warm light in the opening: gold above, almost white where one walks in
    static const u32 K[4] = { 0xffffff, 0xfffbe4, 0xffeaa4, 0xffc860 }; static const float Y[4] = { .10f, 1.f, 2.2f, 3.02f }; for (int i = 0; i < 3; i++) corner_f(-1.02f, Y[i], .06f, K[i]), corner_f(1.02f, Y[i], .06f, K[i]), corner_f(1.02f, Y[i + 1], .06f, K[i + 1]), corner_f(-1.02f, Y[i + 1], .06f, K[i + 1]);
    { V3 c = v3(p.x, p.y + U(1.35), z + (out ? 1 : 0) * U(.25)), q = c; if (!out) q.x += U(.25), c.x += U(.25); glow(8, c, U(2.5) + b * 40, 0xfff4c0, 15, 0);      // it glows softly, and motes of light drift out
        for (int i = 0; i < 5; i++) { int t = (frameno / 2 + i * 26) % 130; V3 s = v3(q.x, p.y + U(.35) + i * 1500 % U(1) + t * 60, q.z); int k = sinq(i * 9000 + frameno * 160) >> 3, d = t * 34; if (out) s.x += (i - 2) * U(.38) + k, s.z += d; else s.z += (i - 2) * U(.38) + k, s.x += d; if (e_seen(s, 900) < 900) continue; glow(9, s, 700 + (sinq(t * 252) >> 3), 0xffe890, MIN(26, MIN(t, 130 - t)), frameno * 120); } }
    if (inside_ || nightk() > 8) { e_poly(31, 0, F_ADD | F_FLAT | F_TWO | F_DECAL); e_bind(tfx); e_world(&w); GFX_BEGIN = GL_QUADS; u32 c = (u32)(120 + b * 6) << 24 | 0x90d8ff; float r = 2.0f, z0 = -.3f, z1 = 3.3f; e_vtxf(-r, .02f, z1, .01f, .26f, c); e_vtxf(r, .02f, z1, .24f, .26f, c); e_vtxf(r, .02f, z0, .24f, .49f, c); e_vtxf(-r, .02f, z0, .01f, .49f, c); e_poly(31, 0, F_FLAT); }      // and lies on the floor in front of it
}
static void drawthings(int run) {
    int spin = frameno * 260; if (run) a_tick(&fish_, 128);
    for (int i = 0; i < nob; i++) {
        Obj *o = ob + i; int t = o->t; if (!t || ELSEWHERE(o->z)) continue; V3 p = v3(o->x, o->y, o->z); int far = e_seen(p, t == O_LIFT || t == O_BIG || t == O_KING || t == O_PORTAL || t == O_DOOR || t == O_GATE ? U(3.5) : U(1)); if (!far || far > U(90) || (far > U(60) && (t == O_FISH || t == O_BLUE))) continue; if (far < U(1.5) && far < g.dist - U(.6) && t != O_PORTAL && t != O_LIFT && t != O_CRUMB && t != O_DOOR && t != O_GATE) continue;
        Mtx w; const int id = 20;      // all that stands about has the cat's number: shadows keep off it
        switch (t) {
            case O_FISH: case O_POP: thing(X_fish, p.x, p.y + (sinq(frameno * 300 + i * 4000) >> 5), p.z, spin + i * 2000, 4700, id, 31, F_BRIGHT); break;
            case O_BLUE: m_yaw(&w, p, spin, 6800); fish_.m = mdl[X_fish]; lights(256); e_actor(&fish_, tblue, &w, id, 31, F_BRIGHT); if (run && !(rnd() & 15)) spark(P_STAR, p.x, p.y, p.z, 1, 1); break;
            case O_GOLD: if (!o->on) break; m_yaw(&w, v3(p.x, p.y + (sinq(frameno * 220) >> 4), p.z), spin, 9000); fish_.m = mdl[X_gold]; lights(256); e_actor(&fish_, mtx[X_gold], &w, 11, o->was ? 15 : 31, F_BRIGHT); if (run && !(rnd() & 7)) spark(P_STAR, p.x, p.y, p.z, 1, 0); if (!o->was) glow(8, p, 15000 + (sinq(frameno * 500) >> 1), 0xffd860, 15, 0), glow(9, v3(p.x, p.y + 300, p.z), 14000 + (sinq(frameno * 330) >> 1), 0xfff4c0, 17, frameno * 60); break;
            case O_BOX: thing(X_boxq, p.x, p.y, p.z, 0, 4500, id, 31, 0); break; case O_USED: { int u = o->tm ? sinq((8 - o->tm) * 2048) : 0; m_yaw(&w, v3(p.x, p.y + u / 2, p.z), 0, 4500 + u / 7); if (u) m_scale(&w, ONE - u / 12, ONE + u / 9, ONE - u / 12); lights(bright(p.x, p.y, p.z)); e_model(mdl[o->tm > 4 ? X_boxq : X_used], mtx[o->tm > 4 ? X_boxq : X_used], &w, id, 31, F_FOG); break; }
            case O_CRATE: thing(X_crate, p.x, p.y, p.z, 0, 4500, id, 31, 0); break;
            case O_SPRING: m_yaw(&w, p, 0, 5200); m_scale(&w, ONE, 7000, ONE); a_play(&spr_, o->tm > 0, 0); if (o->tm > 12) spr_.pos = 0; if (run) a_tick(&spr_, 200); lights(bright(p.x, p.y, p.z)); e_actor(&spr_, mtx[X_spring], &w, id, 31, 0); break;
            case O_LIFT: { e_poly(31, 5, F_FLAT | F_FOG); slab(p.x, p.y - U(.4), p.z, U(1.5), U(.4), U(1.5), twood, 0, 0xffffff); shadow(p.x, p.y - U(1), p.z, 5600, 20); break; }
            case O_CRUMB: { if (o->tm > 26 && o->y < o->hy - U(20)) break; int j = o->st ? (frameno & 2 ? 120 : -120) : 0; e_poly(31, 5, F_FLAT | F_FOG); slab(p.x + j, p.y - U(.4), p.z, U(1), U(.4), U(1), twood, 0, 0xf0a870); break; }
            case O_BELL: { int T = o->tm, j = T ? sinq(T * 5400) * T / 40 >> 5 : 0; m_euler(&w, v3(p.x + (T > 24 ? (T & 1 ? 90 : -90) : 0), p.y, p.z), 0, 0, j * 4, 6200); a_play(&bell_, 0, 0); if (T || (frameno & 63) < 2) { if (run) a_tick(&bell_, T ? 700 : 256); } if (T) for (int k = 0; k < 3; k++) { int q = (40 - T + k * 7) % 21; if (40 - T + k * 7 < 14 || T < 6) continue; glow(8, v3(p.x, p.y + U(1.05), p.z), U(1.1) + q * 620, 0xffe870, MAX(2, 26 - q * 5 / 4), 0); }      /* it swings hard, and its sound runs out in waves of light */ lights(bright(p.x, p.y, p.z)); e_actor(&bell_, mtx[X_bell], &w, id, 31, 0); break; }
            case O_SIGN: thing(X_sign3, p.x, p.y, p.z, 0, ONE, id, 31, 0); break;
            case O_PORTAL: { int ok = golds_ >= need[o->a]; thing(ok ? X_carton3 : X_cartonc, p.x, p.y, p.z, 0, 8192, 7, 31, 0); if (ok && run && !(rnd() & 3)) spark(P_STAR, p.x, p.y + U(1), p.z, 1, rnd() & 1); break; }
            case O_DOOR: doorway(p, o->a); break; case O_GATE: if (o->a) doorway(p, !o->yaw); else fire(p, 0); break;
            case O_BED: thing(X_basket, p.x, p.y, p.z, 0, 7800, id, 31, 0); break;
            case O_TROPHY: { int n = 0, all = COURSE[o->a].ngold; for (int j = 0; j < 8; j++) n += goldbits[o->a] >> j & 1; e_poly(31, 5, F_FLAT); slab(p.x, p.y, p.z, 900, 700, 900, twood, 0, 0xffffff); if (n) thing(X_gold, p.x, p.y + U(.62), p.z, spin + i * 2600, n == all ? 5200 : 3600, 11, 31, 0); break; }
            case O_MILK: { int hop_ = o->on == 2 ? ABS(sinq(o->tm * 1800)) >> 3 : o->on == 1 ? U(.42) * (ONE - cosq(o->tm * 1700)) / ONE / 2 : 0; int rx = o->on == 1 ? o->tm * 1700 : 0, rz = o->on == 2 ? sinq(o->tm * 1800) >> 1 : 0, hh = 1860, up = mq(hh, MAX(ABS(cosq(rx)), ABS(cosq(rz)) * (rz != 0))) + mq(1100, MAX(ABS(sinq(rx)), ABS(sinq(rz)))); if (!o->on) up = hh; m_euler(&w, v3(p.x, p.y + hop_ + up, p.z), rx, o->on ? o->yaw : spin / 2, rz, 6000); { V3 q; m_place(&w, v3(0, -hh * 4096 / 6000, 0), &q); w.m[9] = q.x; w.m[10] = q.y; w.m[11] = q.z; } lights(bright(p.x, p.y, p.z)); e_model(mdl[X_milk], mtx[X_milk], &w, id, 31, F_FOG); if (o->on) big_ = 1, shadow(p.x, p.y, p.z, 1700, id), big_ = 0; break; } case O_TUNA: thing(X_tuna, p.x, p.y, p.z, spin / 2, 7600, id, 31, 0); break;
            case O_SPIKES: thing(X_spikes, p.x, p.y, p.z, 0, 5600, id, 31, 0); break; case O_CHEESE: thing(X_cheese, p.x, p.y, p.z, spin * 3, 6000, id, 31, 0); break;
            case O_KING: { if (g.kst == 6 && g.ktm > 71) break; if (g.kst == 6) { if (run) spark(P_STAR, p.x, p.y + U(2), p.z, 1, 0); } static const s16 AN_[9] = { 8, 1, 12, 7, 6, 5, 9, 2, 3 }; int an = AN_[g.kst], sp = 256; if (g.kst == 1) an = g.inv > 40 ? 10 : 1, sp = 330; if (g.kst == 2) sp = 420; if (g.kst == 8) sp = 400; if (g.kst == 7) an = o->hp == 7 ? 2 : o->hp == 8 ? 4 : 12, sp = 330; if (g.kst == 4 && g.ktm < 12) an = 11; if (g.kst == 3) sp = 400; if (g.kst == 0) sp = 128; a_play(&king_, an, an == 11 ? 1 : 4); if (run) a_tick(&king_, sp); int lie = g.kst == 6 && g.ktm < 72 ? CLAMP((king_.pos >> 8) - 56, 0, 24) : 0; big_ = 1; shadow(p.x - mq(sinq(o->yaw), U(.05) * lie), p.y, p.z - mq(cosq(o->yaw), U(.05) * lie), 7800, 20); big_ = 0; p.y -= U(.2) * lie / 24;      /* on his back he lies on the floor, and his shadow is below him */ m_yaw(&w, p, o->yaw, 4200); if (g.kst == 6) { int j = g.ktm & 2 ? 260 : -260, q = ONE + g.ktm * 14; m_scale(&w, q + j, q - j, q + j); } if (g.kst == 5 && g.ktm < 12) { int q = (12 - g.ktm) * 150; m_scale(&w, ONE + q / 2, ONE - q, ONE + q / 2); } lights(bright(p.x, p.y, p.z)); e_light(0, -1720, -3277, -1761, 0xffc890); e_light(1, 1500, 2600, 1900, 0x483878); lit_ = -1; e_actor(&king_, mtx[X_king], &w, 20, 31, 0); if (g.kst == 4 || g.kst == 6) e_part(king_.m, g.kst == 6 ? 1 : 2 + (g.ktm / 3 & 1)); if (g.kst == 4) for (int k = 0; k < 3; k++) sprite(0, v3(p.x + sinq(frameno * 500 + k * 10923), p.y + U(4.2), p.z + cosq(frameno * 500 + k * 10923)), 2400, 0xffe858, 31, 44, 0); break; }
            default: drawfoe(i, run, far);
        }
    }
}
static int fly_; static float fc_[5];      // for tests: a free eye
static int look(int near_) { cam.yaw = g.cy; int dx = g.ex - g.tx, dz = g.ez - g.tz; cam.pitch = at2(g.ey - g.ty, hyp(dx, dz)); if (cam.pitch > 8192) cam.pitch -= 32768; cam.eye = v3(g.ex, g.ey, g.ez); if (fly_) { cam.eye = v3(fc_[0] * 4096, fc_[1] * 4096, fc_[2] * 4096); cam.yaw = fc_[3] * 32768 / 360; cam.pitch = fc_[4] * 32768 / 360; } if (g.shake) cam.eye.y += (g.tick & 1 ? g.shake : -g.shake) * 40; cam.tanv = FX(.5f); cam.shiftx = cam.shifty = 0; cam.near = near_; cam.far = 230 * ONE; e_focus = CLAMP(g.dist, U(3), U(9)); return cam.pitch; }
// one sun; it sinks in the evening, and the moon comes up on the other side, with stars that twinkle
static void heavens(int k) {
    int t = tod % 5700, sun = t < 3480 ? 3300 - t * 3 / 4 * (THEME == 2 ? 3 : 4) / 4 : t > 5220 ? (t - 5220) * 6 - 200 : -9999, moon = t > 3200 && t < 5500 ? MIN((t - 3200) * 5, (5500 - t) * 8) - 200 : -9999; if (sun > 3300) sun = 3300; if (moon > 3400) moon = 3400;
    if (k > 14) for (int j = 0; j < 70; j++) { int y = j * 7919 & 32767, e = 1500 + (j * 5077 & 6143), c = cosq(e); V3 p = v3(cam.eye.x + mulq(mulq(sinq(y), c), 90 * ONE), cam.eye.y + mulq(sinq(e), 90 * ONE), cam.eye.z + mulq(mulq(cosq(y), c), 90 * ONE)); if (!e_seen(p, ONE)) continue; e_poly(31, 0, F_ADD | F_BACK); int s = 2600 + (j % 4) * 1500 + (sinq(frameno * 200 + j * 3000) >> 2), q = j % 4 ? 8 : 9; e_bind(tfx); e_quad(p, s * (q == 9 ? 2 : 1), s * (q == 9 ? 2 : 1), q % 4 * 16, q / 4 * 16, q % 4 * 16 + 16, q / 4 * 16 + 16, 0, 0xf4f8ff, (k - 14) * 31 / 18, 61); }
    for (int j = 0; j < 2; j++) { int e = j ? moon : sun, y = j ? 26000 : 13500, w = j ? 13 * ONE : 24 * ONE; if (e < -900) continue; V3 p = v3(cam.eye.x + mulq(mulq(sinq(y), cosq(e)), 90 * ONE), cam.eye.y + mulq(sinq(e), 90 * ONE), cam.eye.z + mulq(mulq(cosq(y), cosq(e)), 90 * ONE)); if (!e_seen(p, w)) continue; e_poly(31, 0, F_BACK); e_bind(tbody + j); e_quad(p, w, w, 0, 0, 64, 64, 0, 0xffffff, 31, 60); }
    e_poly(31, 0, F_FLAT);
}
// the sky: a dome round the eye. its picture shows half a turn, the horizon is a little below its middle
static void sky(void) {
    enum { N = 24, R = 9 }; static Wv *v; static u16 *ix; static int n; if (!v) {
        static const float EL[R] = { -80, -28, -14, 0, 12, 26, 42, 62, 88 }; v = linearAlloc(R * 2 * (N + 1) * sizeof *v); ix = linearAlloc((R - 1) * N * 6 * 2); if (!v || !ix) return;
        for (int j = 0; j < R; j++) { float e = EL[j] * .0174533f, c = cosf(e) * 100, t = CLAMP(1 - (.703f - EL[j] / 90), .006f, .994f); for (int i = 0; i <= N; i++) { float a = i * 6.2831853f / N; v[j * (N + 1) + i] = (Wv){ sinf(a) * c, sinf(e) * 100, -cosf(a) * c, i * 2.f / N, t, 0, 0, ~0u }; } }
        for (int j = 0; j + 1 < R; j++) for (int i = 0; i < N; i++) { int a = j * (N + 1) + i, b = a + N + 1; u16 q[6] = { a, a + 1, b + 1, a, b + 1, b }; memcpy(ix + n, q, sizeof q); n += 6; } GSPGPU_FlushDataCache(v, R * 2 * (N + 1) * sizeof *v); GSPGPU_FlushDataCache(ix, (R - 1) * N * 12); }
    Mtx m; m_yaw(&m, cam.eye, 0, ONE); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); int k = nightk(); if (k < 32) e_ground(v, ix, n, tsky, -1, &m, F_BACK | F_FLAT | F_TWO); if (k > 0) e_poly(MIN(31, k), 0, F_BACK | F_FLAT | F_TWO), e_ground(v, ix, n, tskyn, -1, &m, F_BACK | F_FLAT | F_TWO); heavens(k);
}
// a torch: the stick in its ring of iron, a flame of four tongues with a white heart, a ball of warm light round it, and sparks that fly up
static void torch(const Prop *q, int i) {
    V3 p0 = v3(q->x, q->y + U(.40), q->z); int z = e_seen(p0, U(4)); if (!z) return; int sy = sinq(q->yaw), cy = cosq(q->yaw), al = z < U(3) ? MAX(0, (z - U(1)) >> 9) : 16, fl = (sinq(frameno * 900 + i * 7000) >> 4) + (sinq(frameno * 1570 + i * 3000) >> 5);
    if (z < U(46)) { blit = 330; thing(X_torch3, q->x - (sy * 27 >> 6), q->y - U(.80), q->z - (cy * 27 >> 6), q->yaw, ONE, 20, 31, 0); blit = -1; }
    if (z < U(70)) glow(8, nearer(p0, U(1.0)), U(6.2) + fl * 3, 0xff7a20, 13 * al >> 4, 0); glow(8, nearer(p0, U(.7)), U(2.9) + fl * 2, 0xffb040, 27 * al >> 4, 0);
    for (int j = 0; j < 4; j++) { static const u32 K[4] = { 0xff6a18, 0xffa01c, 0xffd840, 0xfffce0 }; static const s16 H[4] = { 5000, 4000, 2950, 1900 }; int h = H[j] + (sinq(frameno * 1100 + i * 6000 + j * 9000) >> 3) * (4 - j) / 4, c = 13 + (frameno / 3 + j + i) % 3; V3 p = nearer(v3(q->x + (sinq(frameno * 700 + j * 8000 + i * 3000) >> 6), q->y + h / 2 - U(.10), q->z), 60 + j * 90); if (z < U(.9)) return; e_bind(tfx); e_poly(31, 0, F_FLAT | F_BRIGHT); e_quad(p, h * 5 / 8, h, c % 4 * 16, c / 4 * 16, c % 4 * 16 + 16, c / 4 * 16 + 16, 0, K[j], 31, 20); }
    glow(8, nearer(v3(q->x, q->y + U(.32), q->z), U(.35)), U(1.25) + fl, 0xffe890, 25 * al >> 4, 0);
    if (z < U(24)) for (int j = 0; j < 4; j++) { int l = (frameno * 2 + j * 37 + i * 29) % 128; glow(8, v3(q->x + (sinq(l * 300 + j * 9000 + i * 5000) >> 4), q->y + U(.6) + l * 52, q->z + (cosq(l * 260 + j * 7000) >> 4)), 460 - l * 2, 0xffc850, MIN(30, 128 - l), 0); }
}
static void drawworld(int run) {
    if (THEME == 5) { shaft_ = g.z < -U(44); inside_ = shaft_; } int nk = nightk(); night_ = nk ? mix8(0xffffff, THEME == 2 ? 0x6860a8 : THEME == 5 ? 0x7484c4 : 0x5c70b0, nk) : 0xffffff; e_tint(night_); u32 fogc_ = shaft_ ? 0x3c78c8 : crs == 7 ? 0x2c1a30 : mix8(FOG[THEME], FOGN[THEME], nk);
    look(500); if (shaft_) cam.far = 240 * ONE; int wet = cam.eye.y < W->water - 200; e_begin(); lit_ = -1; if (wet) e_fog(crs == 7 ? 0x489010 : THEME == 4 ? 0x187050 : mix8(0x2070d0, 0x0c2050, nk), 1 * ONE, 30 * ONE, 104); else if (THEME == 0) e_fog(0, 0, 0, 0); else if (shaft_) e_fog(fogc_, 34 * ONE, 110 * ONE, 100); else e_fog(fogc_, (crs == 7 ? 34 : THEME == 4 ? 20 : 40) * ONE, (THEME == 4 ? 90 : 190) * ONE, THEME == 4 ? 104 : 74);
    if (!inside_ && !wet) sky(); Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); int mist = 0;
    for (int pass = 0; pass < 1 + mist; pass++) for (int i = 0; i < gm->np; i++) { const Piece *p = gm->p + i; if (ELSEWHERE(p->z) || !e_seen(v3(p->x, p->y, p->z), p->r)) continue; const Lst *l = lists(gm) + p->first; for (int j = 0; j < p->n; j++, l++) { int fog = COURSE[g_n].mat[l->mat] == MIST; if (fog != pass) { mist = 1; continue; } e_poly(fog ? 30 : 31, 1, F_FLAT); e_ground(corners(gm), index_(gm) + l->at, l->n, nk > 10 && lit__[l->mat] > 0 ? lit__[l->mat] : mat_[l->mat], l->page < 3 ? tlight[l->page] : -1, &m, F_FLAT | (fog ? 0 : F_FOG) | (nk > 10 && lit__[l->mat] ? F_BRIGHT : 0)); } }
    e_poly(31, 0, F_FLAT); drawcat(run); slash(); drawthings(run);
    if (g.act == A_WIN) { int t = MIN(g.tm, 12); V3 p = v3(g.x, g.y + U(1.02) + t * U(.085) + (sinq(frameno * 300) >> 5), g.z); Mtx w; m_yaw(&w, p, frameno * 330, 5200); fish_.m = mdl[X_gold]; lights(256); e_actor(&fish_, mtx[X_gold], &w, 11, 31, F_BRIGHT); glow(8, p, 9000 + (sinq(frameno * 500) >> 2), 0xffd860, 16, 0); glow(9, p, 9000, 0xfff4c0, 18, frameno * 60); }      // he holds it up over his head
    // scenery: everything that can be seen, always
    still_ = 1; int lampm = THEME == 5 ? 5 : THEME == 1 ? 4 : THEME == 3 ? 10 : -1;
    for (int i = 0; i < W->nprop; i++) {
        const Prop *q = PR + i; if (ELSEWHERE(q->z)) continue;
        if (q->m == 100) { int z = e_seen(v3(q->x, q->y + U(2), q->z), U(4)); if (z && z < U(70)) for (int j = 0; j < 5; j++) { int l = (frameno + j * 26 + i * 13) & 127; sprite(1, v3(q->x + (sinq(l * 160 + j * 5000) >> 4) + l * 14, q->y + l * 90, q->z), mulq(2600 + l * 40, q->s), nk > 16 ? 0x8890b8 : 0xf4eef8, MIN(16, (127 - l) / 5), 43 + (j & 1), l * 40); } continue; }      // smoke from a chimney
        if (q->m == 102) { if (e_seen(v3(q->x, q->y + U(1), q->z), U(3))) fire(v3(q->x, q->y, q->z), 1); continue; } if (q->m == 101) { torch(q, i); continue; }
        int k = SCN[THEME][q->m]; const Model *o = mdl[k]; if (!o) continue; int r = mq(o->radius, q->s), z = e_seen(v3(q->x, q->y + r / 3, q->z), r); if (!z) continue; if (r * 90 < z && z > U(40)) continue;
        int dx = q->x - cam.eye.x, dz = q->z - cam.eye.z; if (z < g.dist - U(.7) && hyp(dx, dz) < (q->big & 1 ? U(3.3) : U(1.5)) && q->y < cam.eye.y) continue;      // the lens stands in it
        Mtx w; m_yaw(&w, v3(q->x, q->y, q->z), q->yaw, q->s); lights(q->big >> 8); e_model(o, mtx[k], &w, 20, 31, F_FOG);
        if (q->m == lampm && nk > 4 && z < U(80)) { V3 l = v3(q->x, q->y + mulq(U(2.85), q->s), q->z), f = nearer(l, U(.6)); glow(8, f, mulq(U(5.2), q->s), 0xffb858, 15 * nk / 32, 0); glow(8, f, mulq(U(1.7), q->s), 0xffe0a0, 27 * nk / 32, 0);      // the lamp shines at night, and there is light on the ground below it
            if (z < U(40)) { e_poly(12 * nk / 32, 0, F_FLAT | F_TWO | F_DECAL | F_ADD); e_bind(thalo); Mtx m2; m_yaw(&m2, v3(q->x, q->y + U(.04), q->z), 0, ONE); e_world(&m2); GFX_BEGIN = GL_QUADS; float R = 3.1f; u32 c = 0xff58b0ff; e_vtxf(-R, 0, R, 0, 1, c); e_vtxf(R, 0, R, 1, 1, c); e_vtxf(R, 0, -R, 1, 0, c); e_vtxf(-R, 0, -R, 0, 0, c); e_poly(31, 0, F_FLAT); } }
    }
    still_ = 0;
    if (THEME == 2) { e_bind(-1); for (int i = 0; i < 5; i++) { m_yaw(&m, v3(cam.eye.x, -U(4.4) - i * U(1.9) + (sinq(frameno * 60 + i * 9000) >> 5), cam.eye.z), 0, 8 * ONE); if (cam.eye.y < m.m[10] + U(.5)) continue; e_poly(5 + i * 4, 34 + i, F_FLAT | F_TWO | F_NOZ); e_bind(-1); e_world(&m); GFX_COLOR = COL5(fogc_); GFX_BEGIN = GL_QUADS; int w = U(24); e_vtx(-w, 0, w); e_vtx(w, 0, w); e_vtx(w, 0, -w); e_vtx(-w, 0, -w); }      // a sea of fog lies between the houses, thicker the deeper one looks
        e_poly(31, 0, F_FLAT); for (int i = 0; i < 16; i++) { int a = i * 5077 & 32767, X = ((i * 9241 & 1023) - 512) * U(.11) + (sinq(frameno * 5 + a) * 5), Z = ((i * 6007 & 1023) - 512) * U(.11) + (cosq(frameno * 4 + a) * 5), y = -U(5.2) - (i % 4) * U(1.4); if (cam.eye.y > y + U(3)) sprite(1, v3(X, y, Z), U(13) + (i % 5) * U(2), mix8(0xffd8d0, 0x584878, nk), 7, 44, a); } e_poly(31, 0, F_FLAT); }      // and banks of it drift by
    // water: two pictures that slide over each other
    if (wm_) { float t = frameno * (crs == 7 ? .0004f : .0011f); e_scroll(t, t * .6f, -t * .7f, t * .45f); e_poly(30, 0, F_FLAT); m_yaw(&m, v3(0, W->water + (sinq(frameno * 90) >> 6), 0), 0, ONE); for (int i = 0; i < wm_->np; i++) { const Piece *p = wm_->p + i; if (!e_seen(v3(p->x, p->y, p->z), p->r)) continue; const Lst *l = lists(wm_) + p->first; if (crs == 7) e_poly(31, 0, F_FLAT); e_ground(corners(wm_), index_(wm_) + l->at, l->n, twater, crs == 7 ? -1 : twater, &m, F_FLAT | F_TWO | F_FOG | (crs == 7 ? F_BRIGHT : F_NOZ)); } e_scroll(0, 0, 0, 0); }
    if (crs == 7 && !wet) for (int i = 0; i < 18; i++) { int t = (frameno + i * 37) % 150, n = (frameno + i * 37) / 150 * 7 + i * 13, a = n * 5077 & 32767, r = U(15.6) + (n * 977 & 8191) * 3; V3 p = v3(mulq(sinq(a), r), W->water, i & 1 ? mulq(cosq(a), r) : U(12) + (n * 3331 & 32767) * 3); if (t > 104 || ABS(p.x) > U(23) || (ABS(p.x) < U(6) && p.z > U(12))) continue; int w = t < 90 ? 900 + t * 38 : 4300 + (t - 90) * 160; p.y += t < 90 ? w / 3 : U(.5); sprite(t < 90 ? 6 : 10, p, w, t < 90 ? 0xc8ff50 : 0xe8ffa0, t < 90 ? 31 : 28 - (t - 90) * 2, 44, 0); }      // bubbles swell in the goo, and burst
    // sparks
    e_poly(31, 0, F_FLAT);

    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) { int L = b->life, k = b->max, al = L < 4 ? L * 8 - 1 : 31; V3 p = v3(b->x, b->y, b->z);
        switch (b->t) { case P_DUST: sprite(1, p, 1200 + (k - L) * 260, 0xffffff, MIN(al, 20), 43, 0); break; case P_BLAST: { int q = k - L, id = 49 + (q & 3), r = (b - bit) * 5000; if (q > 8) { sprite(12, p, 3600 + q * 170, q > 11 ? 0x8c8494 : 0xb87860, MIN(28, L * 6), id, r); break; } V3 e = v3((cam.eye.x - p.x) >> 5, (cam.eye.y - p.y) >> 5, (cam.eye.z - p.z) >> 5), p1 = v3(p.x + e.x, p.y + e.y, p.z + e.z), p2 = v3(p1.x + e.x, p1.y + e.y, p1.z + e.z); int w = 2400 + q * 560;
            sprite(11, p, w, q < 6 ? 0xff7820 : 0xd84820, 31, id, r); sprite(11, p1, w * (12 - q) / 15, 0xffc830, 31, id, r + 1800); if (q < 6) sprite(11, p2, w * (8 - q) / 16, 0xffffe0, 31, id, r); break; } case P_STAR: sprite(0, p, 500 + MIN(L, k - L) * 190, b->col ? 0x70d0ff : 0xffe858, 31, 44, L * 1500); glow(8, p, 1200 + MIN(L, k - L) * 380, b->col ? 0x3080ff : 0xff9820, 12, 0); break; case P_SHARD: sprite(2, p, 2000, SH[THEME], 31, 45, L * 2700); break; case P_DROP: sprite(3, p, 1700, g_n == 7 ? 0x80f040 : 0xa0d8ff, 31, 46, 0); break; case P_BUB: sprite(6, p, 700 + (k - L) * 24, 0xe8f8ff, MIN(al, 24), 46, 0); break; case P_ZED: sprite(4, p, 1500 + (k - L) * 40, 0xffffff, al, 47, 0); break;
            case P_RING: { Mtx m; m_yaw(&m, v3(p.x, p.y + 100, p.z), 0, ONE); e_poly(L * 2 + 4, 48, F_FLAT | F_TWO); e_bind(tfx); e_world(&m); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int w = U(.6) + (k - L) * (b->col == 3 ? 800 : b->col ? 1500 : 700); corner(32, 48, -w, 0, w); corner(48, 48, w, 0, w); corner(48, 32, w, 0, -w); corner(32, 32, -w, 0, -w); } } }
}
// ------------------------------------------------------------------ counters above, map and words below
static int board, tab, wmsg; static int hold;
static void wrapped(int x, int y, int w, const char *s, u32 col) { char l[64], b[64]; int n = 0; l[0] = 0; for (;;) { int k = 0; while (*s && *s != ' ' && *s != '\n' && k < 40) b[k++] = *s++; b[k] = 0; char t[128]; sprintf(t, n ? "%s %s" : "%s%s", l, b); if (n && ui_width(t, 1) > w) { ui_ink(x, y, l, col); y += 13; strcpy(l, b); } else { strncpy(l, t, 63); l[63] = 0; } n = 1; if (*s == '\n' || !*s) { ui_ink(x, y, l, col); y += 17; n = 0; l[0] = 0; if (!*s) return; } s++; } }
static void head(const char *t) { ui_clear(0, 0, 256, 31); ui_center(128, 11, t, 1, 0); }
static void foot(const char *t) { ui_clear(0, 158, 256, 34); ui_center(128, 168, t, 1, 0); }
static void list(void) {
    ui_clear(14, 32, 228, 124); ui_rect(19, 36, 218, 117, 0xfff4d8); int n = COURSE[crs].ngold; if (!crs || crs == 8) { char b[40]; sprintf(b, "%d GOLDEN FISH FOUND", golds_); ui_ink(28, 46, b, 0xb85010); for (int i = 1; i < 8; i++) { int k = 0; for (int j = 0; j < 6; j++) k += goldbits[i] >> j & 1; if (golds_ >= need[i]) sprintf(b, "%s  %d/%d", COURSE[i].name, k, COURSE[i].ngold); else sprintf(b, "NEEDS %d GOLDEN FISH", need[i]); ui_ink(28, 60 + (i - 1) * 13, b, golds_ < need[i] ? 0x9890a0 : k == COURSE[i].ngold ? 0xc89000 : 0x283880); } return; }
    for (int i = 0; i < n; i++) { int got = goldbits[crs] >> i & 1; sub_icon(0, 0, 200); int st = n > 6 ? 15 : 18; ui_ink(25, 44 + i * st, got ? "+" : "-", got ? 0xe09000 : 0x9890a0); ui_ink(36, 44 + i * st, COURSE[crs].gold[i], got ? 0xc08000 : 0x283880); }
}
static void moves(void) {
    static const char *const T[8][2] = { { "B, B, B", "3 JUMPS, HIGHER EACH" }, { "R + B", "BACKFLIP" }, { "RUN, R + B", "LONG JUMP" }, { "TURN, B", "SIDE FLIP" }, { "RUN, A", "DIVE. THEN B: UP" }, { "AIR, R", "LAND WITH A BANG" }, { "WALL, B", "WALL JUMP" }, { "WATER", "A: DIVE   B: UP, OUT" } };
    ui_clear(14, 32, 228, 124); ui_rect(19, 36, 218, 117, 0xfff4d8); for (int i = 0; i < 8; i++) { ui_ink(26, 42 + i * 13, T[i][0], 0xb85010); ui_ink(98, 42 + i * 13, T[i][1], 0x283880); }
}
#define FOOT "SELECT: MAP, LIST, MOVES"
static void page(void) { if (tab == 2) moves(); else if (tab) list(); }
static void panel(void) { { char b[16]; snprintf(b, sizeof b, "s%d.tx", crs); ui_panel(b); } head(COURSE[crs].name); foot(FOOT); page(); wmsg = -1; }
static void counters(void) {
    if (dbg_on && !paused) { const char *h; for (int i = 0; i < 4; i++) if ((h = dbg_hint(i))) hud_text(4, 44 + i * 14, h, 0); if (dbg_fly) { char a[24], b[24]; dbg_text(a, b); hud_text(4, 26, a, 1); hud_text(150, 26, b, 0); } }
    char b[24]; hud_at(0); hud_icon(0, 4, 3); sprintf(b, "X%02d", g.fish); hud_text(22, 8, b, 0); hud_at(0); hud_icon(5, 56, 2); sprintf(b, "X%d", lives); hud_text(75, 8, b, 0); hud_at(1); for (int i = 0; i < 5; i++) hud_icon(i < g.hp ? 6 : 7, 76 + i * 21, 3); hud_at(2); hud_icon(1, 204, 3); sprintf(b, "X%02d", golds_); hud_text(223, 8, b, 1); hud_at(1);
    if (g.timer) { hud_icon(8, 106, 24); sprintf(b, "%02d", (g.timer + 29) / 30); hud_text(126, 29, b, g.timer < 300 ? 2 : 0); } if (g.nblue && g.blue && g.blue < g.nblue) { sprintf(b, "BLUE %d/%d", g.blue, g.nblue); hud_at(0); hud_text(4, 26, b, 0); hud_at(1); }
    if (crs == 7 && g.khp && g.kst) for (int i = 0; i < 5; i++) hud_icon(i < g.khp ? 6 : 7, 76 + i * 21, 172); if (g.act == A_WIN) { hud_text(86, 150, "GOLDEN FISH!", 1); int w = ui_width(COURSE[crs].gold[g.wong], 1); hud_text(128 - w / 2, 166, COURSE[crs].gold[g.wong], 0); }
    if (board != 2 && !tab && !paused) { const int k = COURSE[crs].k; int x = mq(g.x - COURSE[crs].ox, k) >> 12, y = mq(g.z - COURSE[crs].oz, k) >> 12; if (wmsg < 0) sub_icon(5, CLAMP(x, 16, 240) - 8, CLAMP(y, 40, 150) - 8); if (!crs && wmsg < 0) for (int i = 0; i < nob; i++) if (ob[i].t == O_PORTAL && (frameno & 32 || golds_ < need[ob[i].a])) sub_icon(golds_ >= need[ob[i].a] ? 1 : 9, (mq(ob[i].x - COURSE[0].ox, COURSE[0].k) >> 12) - 8, (mq(ob[i].z - COURSE[0].oz, COURSE[0].k) >> 12) - 8); else if (crs) { } }
    if (board == 1) { int m = g.msgt ? g.msg : -1; if (m > 0) hold = 20; else if (hold && wmsg >= 0) { hold--; m = wmsg; } if (m != wmsg) { ui_hold(30, 162); wmsg = m; if (m < 0) { ui_clear(14, 32, 228, 126); page(); foot(FOOT); } else { ui_clear(14, 32, 228, 126); ui_rect(19, 36, 218, 117, 0xfff4d8); if (m < 40) wrapped(28, 52, 200, SIGNS[m - 1], 0x283880); else if (m == 101) wrapped(28, 52, 200, "A: DIVE DOWN\nB: SWIM UP AND JUMP OUT\nR: SINK", 0x283880); else if (m == 102) wrapped(28, 64, 200, "HOME! WALK IN.", 0x283880); else if (m == 103) wrapped(28, 64, 200, "OUT INTO THE YARD.", 0x283880); else if (m == 104) wrapped(28, 60, 200, "YOUR BASKET. A LITTLE REST HEALS ALL YOUR HEARTS.", 0x283880); else if (m == 100) wrapped(28, 64, 200, "DING! THE CLOCK IS RUNNING. FIND THE GOLDEN FISH!", 0xc82030); else { int c = m % 10; char b[64]; if (m < 50) { wrapped(28, 52, 200, COURSE[c].name, 0xb85010); wrapped(28, 74, 200, "JUMP INTO THE BOX!", 0x283880); } else { sprintf(b, "THIS BOX OPENS WITH %d GOLDEN FISH.", need[c]); wrapped(28, 64, 200, b, 0xc82030); } } } ui_show(); } }
}
// ------------------------------------------------------------------ playing
static int pausemenu(void) {
    int k = 0, n = crs ? 3 : 2; paused = 1; sfx(S_COUNT); snd_volume(300); const char *O[3] = { "PLAY ON", crs ? "START AGAIN" : "SAVE AND STOP", "GO HOME" };
    for (int d = -1;;) { if (d != k) { d = k; ui_hold(30, 162); ui_clear(14, 32, 228, 124); ui_rect(19, 36, 218, 117, 0xfff4d8); for (int i = 0; i < n; i++) { int y = 48 + i * 34; ui_card(48, y, 160, 27, i == k ? 0xf09010 : 0x7088c0); ui_center(128, y + 9, O[i], 1, i == k ? 0xffffff : 0xc8d4f0); } foot("A: OK"); ui_show(); } hud_begin(); counters(); hud_text(108, 90, "PAUSE", 1); drawworld(0); picture(); e_input(); if (down & (KEY_DOWN | KEY_RIGHT)) k = (k + 1) % n, sfx(S_COUNT); if (down & (KEY_UP | KEY_LEFT)) k = (k + n - 1) % n, sfx(S_COUNT); if (tdown && ty > 46 && ty < 48 + n * 34 && tx > 44 && tx < 212) { k = (ty - 46) / 34; if (k >= n) k = n - 1; break; } if (down & KEY_START) { k = 0; break; } if (down & KEY_A) break; }
    paused = 0; snd_volume(1024); sfx(S_POWER); panel(); return k;
}
static int from_;
static void out_(int bx, int by, int bz, int r, int only) {      // he comes out of a box or a door on the side with the most room for the camera, and looks at whoever plays
    static const s8 D[4][2] = { { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 } }; int best = 0, k_ = -1; for (int m = 1; m < 7 && k_ < 0; m += 5) for (int n = 0; n < 5; n++) { int k = n < 4 ? n : k_; if (k < 0 || (n < 4 && only && n)) continue; int x = bx + D[k][0] * r, z = bz + D[k][1] * r, f = floor_at(x, by + U(1), z, 0); if (ABS(f - by) >= U(m)) continue; place(x, f, z, at2(-D[k][0] * 4096, -D[k][1] * 4096) & 32767); if (n < 4 && g.dist > best + U(.4)) best = g.dist, k_ = k; if (n == 4) g.face = (g.face + 16384) & 32767, g.inv = 0, catyaw = 0; }
}
static void back(void) { if (!from_) return; for (int i = 0; i < nob; i++) if (from_ == 8 ? ob[i].t == O_DOOR : ob[i].t == O_PORTAL && ob[i].a == from_) { out_(ob[i].x, ob[i].y, ob[i].z, from_ == 8 ? U(1.9) : U(2.6), from_ == 8); break; } from_ = 0; }
static void hook(void) { static int t; if (++t % 8) return; FILE *f = fopen("sdmc:/cmd.txt", "r"); if (!f) return; if (fscanf(f, "%d", &dbg_cmd) != 1) dbg_cmd = 0; if (dbg_cmd == 7) { fly_ = 1; fscanf(f, "%f %f %f %f %f", fc_, fc_ + 1, fc_ + 2, fc_ + 3, fc_ + 4); dbg_cmd = 0; } if (dbg_cmd == 6) fly_ = dbg_cmd = 0; fclose(f); remove("sdmc:/cmd.txt"); }      // for tests
static int play(int n) {                                                      // -> next course, -1: no lives left, -2: stop, -3: the king is beaten
    enter_(n); if (!n) back(); board = 1; tab = n && n != 8; hold = 0; panel(); music(TUNE[n]); int fd = -16, intro = n && n != 8 ? 60 : 0, base = g.cy, won = 0, dead = 0, res = -9, owed = 0;
    for (;;) {
        e_input(); keys = held; KD_ = down; dbg_keys(); if (dbg_skip && !dead) { res = (n + 9 + dbg_skip) % 9; dead = 1; fd = -16; } dbg_skip = 0; if (intro) { intro--; keys = 0; KD_ = 0; g.cy = base; if (down & (KEY_A | KEY_B) && intro < 45) intro = 0, g.cy = base; }
        if (down & KEY_START && !intro && g.act != A_DEAD && g.act != A_WIN && g.act != A_ENTER && !dead) { int k = pausemenu(); if (k == 1) res = n ? n : -2; if (k == 2) from_ = n, res = 0; if (k) dead = 1; continue; }
        if (down & KEY_SELECT && !dbg_fly) { tab = (tab + 1) % 3; wmsg = -1; ui_hold(30, 162); ui_clear(14, 32, 228, 126); page(); foot(FOOT); ui_show(); sfx(S_COUNT); }
#ifdef HOOK
        hook();
#endif
#ifdef HOOK
        if (dbg_cmd == 5) { extern int e_away; dbg_cmd = 0; e_away = 1; }      // as if back from the HOME Menu
        if (dbg_cmd) { int c = dbg_cmd; dbg_cmd = 0; if (c >= 10000) { int x = U(c / 100 % 100 - 50), z = U(c % 100 - 50), y = (c / 10000 - 1) * U(4); y = floor_at(x, y > 0 ? y : U(60), z, 0); if (y > -(1 << 25)) { place(x, y, z, 16384); g.inv = 200; g.hp = 5; } } else if (c > 999) { int i = c - 1000; if (i < 200 && i < nob) { place(ob[i].x, ob[i].y, ob[i].z + U(1.5), 16384); g.ground = 0; g.act = A_AIR; } } else if (c == 94) g.hp = 0, g.act = A_DEAD, g.tm = 0; else if (c == 93) lives = 0; else if (c == 95) g.khp = 0, g.kst = 6, g.ktm = 0; else if (c == 96) memset(goldbits, 63, 7), golds_ = count_(); else if (c == 91) { for (int i = 0; i < nob; i++) if (ob[i].t == O_KING) place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); g.khp = 0; g.kst = 6; g.ktm = 0; } else if (c == 92) { for (int i = 0; i < nob; i++) if (ob[i].t == O_BIG) { ob[i].hp = 0, ob[i].st = 8, ob[i].tm = -20; place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); } } else if (c == 97) g.mega = 360; else if (c == 66) tod = 3700; else if (c == 67) tod = 0; else if (c == 68) tod = 3240; else if (c == 69) place(-U(14.6), U(44.2), -U(104), 8192); else if (c == 78) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_GOLD && n++ == k) { ob[i].on = 1; place(ob[i].x, ob[i].y - U(.6), ob[i].z, 16384); k++; break; } } else if (c == 77) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_BOX && n++ == k) { int f = floor_at(ob[i].x, ob[i].y, ob[i].z + U(2), 0); place(ob[i].x, f, ob[i].z + U(2.2), 16384); ob[i].on = 2; k++; break; } } else if (c == 98 || c == 99) { extern float e_fake; e_fake = c == 98 ? 60 : 0; } else if (c == 76 || c == 75) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t >= O_MOUSE && ob[i].t <= O_BAT && !(k >> (ob[i].t - O_MOUSE) & 1)) { Obj *o = ob + i; k |= 1 << (o->t - O_MOUSE); place(o->x, o->y + U(1), o->z + U(6), 16384); extern void beat_(Obj *, int); beat_(o, c == 76); o->tm = 1; o->d = 0; o->yaw = c == 76 ? o->yaw : 0; fly_ = 1; fc_[0] = (o->x) / 4096.f + 1.1f; fc_[1] = o->y / 4096.f + 1.5f; fc_[2] = o->z / 4096.f + (c == 76 ? 4.f : 2.f); fc_[3] = 10; fc_[4] = 18; break; } } else if (c == 89 || c == 79) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_MOUSE && n++ == k) { place(ob[i].x, ob[i].y, ob[i].z + (c == 89 ? U(1.5) : 0), 16384); if (c == 79) g.y += U(2.5), g.ground = 0, g.act = A_AIR; k++; break; } } else if (c >= 80 && c < 89) { res = c - 80; dead = 1; } else if (c >= 100 && c < 200) g.cy = (c - 100) * 328, g.cman = 90; else if (c >= 60 && c < 68) { for (int i = 0; i < nob; i++) if (ob[i].t == O_GOLD && ob[i].a == c - 60) { ob[i].on = 1; place(ob[i].x, ob[i].y - U(1), ob[i].z + U(1.4), 16384); } } }
        extern void e_lap(int); e_lap(5);
#endif
        // the game keeps its pace even if a picture takes longer than it should: then it takes two or three steps for one picture
        { static int was; int v = e_vbl(), d = v - was; was = v; owed = d > 12 ? 2 : MIN(owed + d, 7); e_rate = CLAMP(owed / 2, 1, 3); owed = MAX(0, owed - e_rate * 2); } for (int i = 0; i < e_rate; i++) { if (i) KD_ = 0, intro -= intro > 0; tod++; if (!intro) step(); else g.tick++, camera(0); }
#ifdef HOOK
        e_lap(4);
#endif
        if (g.shown < 0) { g.shown = 0; music(TUNE[n]); } if (n == 5 && g.timer && !g.timed) g.timed = 1, music(M_SLIDE); if (g.timed && !g.timer && g.act != A_WIN) g.timed = 0, music(TUNE[n]);
        if (g.act == A_WIN && !won) { won = 1; golds_ = count_(); memcpy(sv.bits, goldbits, 8); if (g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); store(); page(); if (n == 7) music(M_CLEAR); } else if (g.act != A_WIN && won) { won = 0; if (n == 7) dead = 1, res = -3; }
        if (g.act == A_DEAD && g.tm > 124 && !dead) { dead = 1; if (!dbg_on && --lives < 0) res = -1; else res = n; } if (g.act == A_ENTER && g.enter < 64 && g.tm > 18 && !dead) dead = 1, res = g.enter - 1; if (g.act == A_ENTER && g.enter >= 64) fd = -MIN(16, g.tm);
        if (dead) { if (--fd < -16) break; } else if (fd < 0) fd++; if (g.enter < 0 && !dead) fade(MAX(-16, g.enter - 2)); else fade(MAX(fd, -16));
        hud_begin(); counters(); if (intro && intro < 58) { int w = ui_width(COURSE[n].name, 1); hud_text(128 - w / 2, 92, COURSE[n].name, 1); } drawworld(1);
        e_end(); hud_end(); e_vsync(2); frameno += 2 * e_rate; e_rate = 1;
    }
    if (n && res == 0) from_ = n; if (n < 8 && g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); fade(-16); e_vsync(1); return res;
}
// ------------------------------------------------------------------ title and cards
//                                                        // the secret list of places was opened: every box in the yard is open as well
static void places(int k, int first) { if (first) ui_panel("plain.tx"); ui_hold(0, 192); ui_clear(0, 0, 256, 192); ui_center(128, 8, "PICK A PLACE", 1, 0xffd848); ui_card(32, 20, 192, 168, 0x3060b0); for (int i = 0; i < 9; i++) ui_center(128, 28 + i * 18, !i ? "THE YARD" : i == 8 ? "INSIDE THE HOUSE" : COURSE[i].name, 1, i == k ? 0xffd848 : 0xc8d8f8); ui_show(); }
static int title(void) {
    int list = -1; cheat = dbg_on = 0;
    enter_(0); place(-U(.7), 0, U(1.5), 3000); ui_panel("title.tx"); music(M_TITLE); int fd = -16, out = 0, any = count_() > 0 || sv.seen, sel = any, dr = -1, wipe = 0; board = 2;
    for (int a = 0;; a += 22) {      /* slowly round him, always the same way */
        e_input(); static const u16 CODE[7] = { KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_A, KEY_B, KEY_SELECT }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && list < 0) code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A;      // up down left right A B select; the A of it does not start the game
        if (list < 0 && !out && code == 7) { code = 0; list = 0; sel = any; dr = sel; wipe = 0; sfx(S_POWER); places(0, 1); down = 0; } if (dr != sel) { dr = sel; ui_hold(0, 192); ui_clear(0, 0, 256, 192); if (any) { ui_center(128, 72, "CONTINUE", 2, sel ? 0 : 0xa0a0c0); ui_center(128, 104, "NEW GAME", 2, !sel ? 0 : 0xa0a0c0); } else ui_center(128, 88, "TOUCH TO START", 2, 0); ui_center(128, 168, "SHAGGY CAT 3DS", 1, 0xd0e8ff); ui_show(); }
        g.tick++; int r = U(5.6); g.dist = r; g.tx = -U(.7); g.ty = U(1.95); g.tz = U(1.5); g.cy = a & 32767; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.3); g.act = A_STAND; g.spd = 0; g.still = 160; hud_begin(); drawworld(1);
        hud_at(1); hud_pic(tlogo, 0, 4 + (sinq(frameno * 200) >> 11), 256, 128);
        if (out) fd--; else if (list >= 0) { if (fd < 0) fd++; int k = list; if (down & KEY_DOWN) k = (k + 1) % 9; if (down & KEY_UP) k = (k + 8) % 9; if (tdown && ty >= 22 && ty < 184) { int t = (ty - 22) / 18; if (t == k) out = 1; k = t; } if (k != list) list = k, sfx(S_COUNT), places(k, 0); if (down & (KEY_A | KEY_START)) out = 1; if (out) sfx(S_MEOW), cheat = dbg_on = 1; else if (down & KEY_B) list = -1, dr = -1, ui_panel("title.tx"); } else { if (fd < 0) fd++; if (any && down & (KEY_UP | KEY_DOWN)) sel ^= 1, sfx(S_COUNT); if (tdown && any) { int s = ty < 98; if (s == sel) out = 1; else sel = s, sfx(S_COUNT); } else if (tdown) out = 1; if (down & (KEY_A | KEY_START)) out = 1; if (out) { if (!sel && any && !wipe) { out = 0; wipe = 1; ui_clear(0, 0, 256, 192); ui_center(128, 72, "ERASE THE OLD GAME?", 1, 0xffd848); ui_center(128, 96, "NEW GAME AGAIN: YES", 1, 0); } else sfx(S_MEOW); } if (wipe && sel) wipe = 0; }
        fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    if (!sel) { memset(&sv, 0, sizeof sv); sv.magic = 0x33444353; } memcpy(goldbits, sv.bits, 8); sv.seen = 1; store(); golds_ = count_(); from_ = 0; return list < 0 ? 0 : list;
}
// ------------------------------------------------------------------ cards, the end
static void scene_(int an, int eye, int i) { pose_ = an; poseeye = eye; g.tick++; int r = U(5.2); g.tx = g.x; g.ty = g.y + U(1.5); g.tz = g.z; g.cy = (sinq(i * 40) / 3 + 800) & 32767; g.dist = r; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.7); g.act = A_STAND; g.spd = 0; hud_begin(); drawworld(1); pose_ = -1; }
static void words(const char *a, const char *b, int n, int snd) { music(snd); ui_panel("title.tx"); ui_center(128, 74, a, 2, 0xffd848); ui_center(128, 108, b, 1, 0); for (int i = 0; i < n; i++) { e_input(); scene_(snd == M_OVER ? 14 : 15, snd == M_OVER ? 3 : 4, i); fade(i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0); picture(); if (i > 30 && i < n - 17 && (tdown || down & (KEY_A | KEY_START))) i = n - 17; } }
static void home_(void) { enter_(0); place(U(0), 0, U(9), 0); g.inv = 0; for (int i = 0; i < nob; i++) if (ob[i].t >= O_MOUSE) ob[i].t = 0; catyaw = 0; }
static void ending(void) {
    sv.crown = 1; store(); home_(); int all = 0, have = count_(); for (int i = 0; i < 8; i++) all += COURSE[i].ngold; all = have >= all; words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 210, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 180, M_END);
    ui_panel("photo.tx"); ui_center(128, 172, "THE REAL SHAGGY", 1, 0); for (int i = 0; i < 900; i++) { e_input(); scene_(13, 1, i); fade(i < 16 ? i - 16 : 0); hud_at(1); hud_text(76, 24, "THANKS FOR PLAYING", 1); picture(); if (i > 45 && (tdown || down & (KEY_A | KEY_START))) break; } fadeto(0, -16);
}
int main(void) {
    e_init(); ui_init(); fade(-16); mcat = e_file("cat.mdl", 0, 1); tcat = e_tex("cat.tx", 0); tfx = e_tex("fx.tx", 0); thalo = e_tex("halo.tx", 0); tlogo = e_tex("logo.tx", 0); tblue = e_tex("fishb.tx", 0); for (int i = 0; i <= X_mouse; i++) if (i != X_king) need_(i), stay[i] = 1; mark0 = e_texmark();
    cat_.m = mcat; bell_.m = mdl[X_bell]; fish_.m = mdl[X_fish]; spr_.m = mdl[X_spring];
    save_init("/shaggy3d.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != 0x33444353 || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = 0x33444353; } memcpy(goldbits, sv.bits, 8); snd_init();
    for (;;) { int n = title(); lives = 5; for (;;) { int r = play(n); if (r == -1) { home_(); words("GAME OVER", "SHAGGY NEEDS A NAP", 200, M_OVER); break; } if (r == -2) { store(); break; } if (r == -3) { ending(); break; } n = r; } }
}
