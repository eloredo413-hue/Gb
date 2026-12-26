// Shaggy Cat 3D on phones: pictures and screens. The rules are the DS game's (g3.c there), 30 steps a second; what lies between two steps is drawn as well, so that everything moves 60 times a second.
#include "ui.h"
#include "plat.h"
#define PAD
#define FINE
#include "../../../shaggycat-ds/3d/source/g3.h"
#include "data.h"
#include <stdio.h>
#include <math.h>
void snd_init(void); void snd_volume(int v); extern int dbg_hook; int view_w = 341;
typedef struct { u32 magic; u8 bits[8], best[8], crown, seen, pad[2]; u32 sum; } Save; static Save sv;
#define MAGIC 0x33444353
static int theme_;
#define THEME theme_
enum { NMDL = sizeof MDL / sizeof *MDL };
static const Model *mdl[NMDL], *mcat; static int mtx[NMDL]; static u8 stay[NMDL];
static int tcat, tblue, tfx, tsky, tskyn, tlight[3], mat_[24], lit__[24], twater, twood, tmap, mark0, frameno, inside_, shaft_, tod, tbody;
static Actor cat_, fish_, bell_, spr_, king_, foe_[NO]; static int squashy, blinkt, catyaw, catpitch, bcat = 256; static float fpitch;
static const Prop *PR; static const Cyl *CYL;
static u32 sum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static void store(void) { sv.sum = sum(); sv_save(&sv, sizeof sv); }
static int count_(void) { int n = 0; for (int i = 0; i < 8; i++) for (int k = 0; k < 8; k++) n += goldbits[i] >> k & 1; return n; }
static void fadeout(void) { for (int i = 0; i > -17; i -= 2) { fade(i); e_vsync(1); } }
static int angdiff(int a, int b) { return (s16)((b - a) * 2) / 2; }
// ------------------------------------------------------------------ time: steps of the rules, and the pictures between them
static int was_, owed_, stepd; static float al_ = 1; static u32 kd_;      // al_: how far this picture is on the way from the last step but one to the last
static int beat_(void) { int v = e_vbl(), d = v - was_; was_ = v; if (d < 0 || d > 40) d = 1; e_rate = CLAMP(d, 1, 6); owed_ = MIN(owed_ + d, 8); int n = owed_ / 2; owed_ -= n * 2; al_ = (owed_ + 1) * .5f; stepd = n; return n; }
static void fresh_(void) { was_ = e_vbl(); owed_ = 0; kd_ = 0; }
static void picture(void) { e_end(); e_vsync(1); frameno += e_rate; }
#define TICK(a, sp) a_tick(a, (sp) / 2)
#define PLAY(a, an, bl) a_play(a, an, (bl) * 2)
static void ease(float *v, float want, int n, int run) { if (run) *v += (want - *v) * (1 - powf(1 - 1.f / n, e_rate * .5f)); }
static Game gp, gc; static Obj op[NO], oc[NO];
static void before_(void) { gp = g; memcpy(op, ob, sizeof ob); }
static int way(int a, int b) { return a + (int)((b - a) * al_); } static int turn_(int a, int b) { return a + (int)(angdiff(a, b) * al_); }
static void lens(void);
static void between(void) {
    gc = g; memcpy(oc, ob, sizeof ob); if (al_ > .99f) { lens(); return; }
    #define NEAR_(f, d) (ABS(gc.f - gp.f) < U(d))
    if (NEAR_(x, 3) && NEAR_(z, 3) && NEAR_(y, 4)) g.x = way(gp.x, gc.x), g.y = way(gp.y, gc.y), g.z = way(gp.z, gc.z), g.face = turn_(gp.face, gc.face);
    if (NEAR_(ex, 5) && NEAR_(ez, 5) && NEAR_(ey, 5)) g.ex = way(gp.ex, gc.ex), g.ey = way(gp.ey, gc.ey), g.ez = way(gp.ez, gc.ez), g.tx = way(gp.tx, gc.tx), g.ty = way(gp.ty, gc.ty), g.tz = way(gp.tz, gc.tz), g.cy = turn_(gp.cy, gc.cy) & 32767, g.dist = way(gp.dist, gc.dist);
    for (int i = 0; i < nob; i++) { Obj *o = ob + i, *a = op + i; if (!o->t || o->t != a->t || ABS(o->x - a->x) > U(2) || ABS(o->y - a->y) > U(2) || ABS(o->z - a->z) > U(2)) continue; o->x = way(a->x, o->x); o->y = way(a->y, o->y); o->z = way(a->z, o->z); o->yaw = turn_(a->yaw, o->yaw); }
    lens();
}
// ------------------------------------------------------------------ the lens. The rules move theirs 30 times a second in whole steps; the one that is looked through floats after it, a little further with every picture, and obeys a finger at once
int lens_room(int cy, int cp, int want), lens_lid(int cp, int d);
static struct { float x, y, z, yaw, yaw2, cp, cp2, d, d2, want, lift, lift2, tilt, px, py, vx, vy, wait; int on; } L_;
static void finger(int on) {      // turns with the finger, smoothly, and runs on a little when it lets go
#ifdef DELUXE
    { float dx, dy, dt = e_rate / 60.f, k = 1 - expf(-dt / .012f), ax, ay; p_look(&dx, &dy); if (!on) { L_.px = L_.py = 0; return; } L_.px += dx * 192; L_.py += dy * 192; ax = L_.px * k; ay = L_.py * k; L_.px -= ax; L_.py -= ay; if (fabsf(ax) + fabsf(ay) < .002f) return;      // the mouse: at once, and it stops where the hand stops
      static float rest; float t = -ax * 84 + rest; int n = (int)floorf(t); rest = t - n; g.cy = (g.cy + n) & 32767; gp.cy = (gp.cy + n) & 32767; L_.yaw += n; L_.yaw2 += n; g.cman = MAX(g.cman, 75); g.cbehind = 0; L_.tilt = CLAMP(L_.tilt + ay * 40, -2600, 3000); return; }
#endif
    float dt = e_rate / 60.f, k = 1 - expf(-dt / .030f), ax, ay; if (!on) { L_.px = L_.py = L_.vx = L_.vy = 0; return; }
    if (ui_dx || ui_dy) L_.wait = 0; else L_.wait += dt; L_.px += ui_dx; L_.py += ui_dy; int held_ = 0; for (int i = 0; i < 6; i++) held_ |= fin[i].on && fin[i].x0 > ui_w * .5f;
    ax = L_.px * k; ay = L_.py * k; L_.px -= ax; L_.py -= ay; if (held_) { float q = 1 - expf(-dt / .05f); L_.vx += (ax / dt - L_.vx) * q; L_.vy += (ay / dt - L_.vy) * q; } else { float q = expf(-dt / .16f); L_.vx *= q; L_.vy *= q; if (fabsf(L_.vx) < 3) L_.vx = 0; if (fabsf(L_.vy) < 3) L_.vy = 0; ax += L_.vx * dt; ay += L_.vy * dt; }
    if (!ax && !ay) return; static float rest; float t = -ax * 84 + rest; int n = (int)floorf(t); rest = t - n; g.cy = (g.cy + n) & 32767; gp.cy = (gp.cy + n) & 32767; L_.yaw += t - rest; L_.yaw2 += t - rest; if (fabsf(ax) > .02f || held_) g.cman = MAX(g.cman, 45), g.cbehind = 0; L_.tilt = CLAMP(L_.tilt + ay * 40, -2600, 3000);
}
static float round_(float a, float b) { float d = fmodf(b - a, 32768); if (d > 16384) d -= 32768; if (d < -16384) d += 32768; return d; }
static void lens(void) {
    float dt = e_rate / 60.f; int calm = g.act != A_DEAD && g.act != A_WIN; float want = way(gp.want, gc.want), cp = way(gp.cp, gc.cp), tx = g.tx, ty = g.ty, tz = g.tz;
    if (g.cman < 2 && fabsf((float)g.spd) > 200) L_.tilt *= expf(-dt / 1.6f); cp = CLAMP(cp + (calm ? L_.tilt : 0), 100, 4700);
    if (!L_.on || fabsf(tx - L_.x) > U(4) || fabsf(ty - L_.y) > U(5) || fabsf(tz - L_.z) > U(4)) { L_.on = 1; L_.x = tx; L_.y = ty; L_.z = tz; L_.yaw = L_.yaw2 = g.cy; L_.cp = L_.cp2 = cp; L_.want = want; L_.d = L_.d2 = g.dist; L_.lift = L_.lift2 = 0; }
    #define EASE_(v, t, tau) v += ((t) - (v)) * (1 - expf(-dt / (tau)))
    EASE_(L_.x, tx, .045f); EASE_(L_.z, tz, .045f); EASE_(L_.y, ty, .09f); EASE_(L_.want, want, .12f); EASE_(L_.cp2, cp, .07f); EASE_(L_.cp, L_.cp2, .07f);
    { float k = 1 - expf(-dt / .06f); L_.yaw2 += round_(L_.yaw2, g.cy) * k; L_.yaw += round_(L_.yaw, L_.yaw2) * k; L_.yaw = fmodf(L_.yaw + 65536, 32768); L_.yaw2 = fmodf(L_.yaw2 + 65536, 32768); }
    g.tx = L_.x; g.ty = L_.y; g.tz = L_.z; int cy = (int)L_.yaw & 32767, c = lens_lid(L_.cp, L_.d); float room = MIN(lens_room(cy, c, L_.want), L_.want);
    if (room < L_.d2) EASE_(L_.d2, room, .06f); else EASE_(L_.d2, room, .40f); EASE_(L_.d, L_.d2, .06f);      /* quickly out of the way of a wall, slowly back again */
    float yaw = L_.yaw * 6.2831853f / 32768, p = c * 6.2831853f / 32768, d = L_.d; g.cy = cy; g.cp = c; g.dist = d; g.ex = L_.x + sinf(yaw) * cosf(p) * d; g.ez = L_.z + cosf(yaw) * cosf(p) * d; float ey = L_.y + sinf(p) * d + (d < U(4) ? (U(4) - d) / 4 : 0);
    int f = floor_at(g.ex, ey + U(.9), g.ez, 0); float up = f > -(1 << 25) ? MAX(0, f + U(.48) - ey) : 0; EASE_(L_.lift2, up, .06f); EASE_(L_.lift, L_.lift2, .06f); if (L_.lift < up - U(.4)) L_.lift = up - U(.4); g.ey = ey + L_.lift;
}
static void real_(void) { unsigned s = g.seed; int sh = g.shake; int more = sh > gc.shake; g = gc; g.seed = s; if (more) g.shake = sh; memcpy(ob, oc, sizeof ob); }
// ------------------------------------------------------------------ models by number
#ifdef MODERN
static const Model *bigtree;      /* the tree with the house in it has a model of its own, with leaves of the right size */
#endif
static void need_(int k) { if (mdl[k]) return; char b[32]; snprintf(b, sizeof b, "%s.mdl", MDL[k]); const Model *m = e_mdl(b); snprintf(b, sizeof b, "%s.tx", MDL[k]); mtx[k] = e_tex(b, 0); mdl[k] = m; }      /* the picture first: the show while loading takes whatever is there */
static void drop(void) { for (int i = 0; i < NMDL; i++) if (mdl[i] && !stay[i]) e_mdlfree(mdl[i]), mdl[i] = 0, mtx[i] = -1; }
// ------------------------------------------------------------------ a place
typedef struct { int np, nl, ni, nv, pad[4]; Piece p[]; } Mesh; typedef struct { u16 mat, page; u32 at, n; } Lst;
static Mesh *gm, *wm_; static int gmesh = -1, wmesh = -1; static u8 *cdata; static struct { int x0, z0, nx, nz; s16 c[][3][2]; } *lm;
static const Lst *lists(const Mesh *m) { return (const Lst *)(m->p + m->np); } static const u16 *index_(const Mesh *m) { return (const u16 *)(lists(m) + m->nl); } static const Wv *corners(const Mesh *m) { return (const Wv *)(index_(m) + ((m->ni + 1) & ~1)); }

#ifdef MODERN
static void belt_free(void); static void belt_load(int c);
#endif

#ifdef MODERN
static const u32 FOG[6] = { 0xf0d8b0, 0x9ec1e6, 0xeea774, 0xa7cdeb, 0x141028, 0xbed3eb }, FOGN[6] = { 0xf0d8b0, 0x102b51, 0x102b51, 0x102b51, 0x141028, 0x102b51 };
#else
static const u32 FOG[6] = { 0xf0d8b0, 0xc4e4f4, 0xf0b4b4, 0xcceafa, 0x141028, 0xe4eefc }, FOGN[6] = { 0xf0d8b0, 0x2c4070, 0x3c2c5c, 0x24406c, 0x141028, 0x3c5080 };
#endif

// the time of day goes on wherever the cat is outside: 100 seconds of day, an evening, a minute of night, a morning
static u32 mix8(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) { int x = a >> s & 255, y = b >> s & 255; o |= (u32)(x + ((y - x) * k >> 5)) << s; } return o; }
static int nightk(void) { int t = tod % 5700; return inside_ ? 0 : t < 3000 ? 0 : t < 3480 ? (t - 3000) / 15 : t < 5220 ? 32 : (5700 - t) / 15; }
#define ELSEWHERE(z) (THEME == 5 && ((z) < -U(44)) != shaft_)      // the endless shaft with the slide is a place of its own: from the hill nothing of it can be seen, and nothing of the hill from inside it
//                          sunlight, what the sky gives from above, and from the ground: the same as in the baked light
static const u32 KEY_[6] = { 0xfff0d8, 0xfff4e0, 0xffdcb8, 0xfff8e8, 0xe0e4ff, 0xfff8f0 }, AMB[6] = { 0x707068, 0x6c7480, 0x74707c, 0x707884, 0x5c5c78, 0x788090 };
static int lit_ = -1; static const u8 TUNE[9] = { M_HUB, M_GARDEN, M_HOUSE, M_HARBOR, M_ROOF, M_SNOW, M_CELLAR, M_BOSS, M_HOUSE };
static void corner_f(float x, float y, float z, u32 c) { e_vtxf(x, y, z, 0, 0, 0xff000000 | (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16); }
static void wrapped(float x, float y, float w, const char *s, float z, u32 col, int ink) {      // x: the middle
    char l[60] = "", b[60]; for (;;) { int k = 0; while (*s && *s != ' ' && *s != '\n' && k < 38) b[k++] = *s++; b[k] = 0; char t[120]; snprintf(t, sizeof t, *l ? "%s %s" : "%s%s", l, b); if (*l && hud_width(t, z) > w) { if (ink) hud_ink(x, y, l, z, col, MID); else hud_text(x, y, l, z, col, MID); y += z * 1.62f; snprintf(l, sizeof l, "%s", b); } else snprintf(l, sizeof l, "%.58s", t); if (*s == '\n' || !*s) { if (ink) hud_ink(x, y, l, z, col, MID); else hud_text(x, y, l, z, col, MID); y += z * 1.9f; *l = 0; if (!*s) return; } s++; }
}
static int lines(float w, const char *s, float z) { char l[120] = "", b[60]; int n = 1; for (;;) { int k = 0; while (*s && *s != ' ' && *s != '\n' && k < 38) b[k++] = *s++; b[k] = 0; char t[200]; snprintf(t, sizeof t, *l ? "%s %s" : "%s%s", l, b); if (*l && hud_width(t, z) > w) n++, snprintf(l, sizeof l, "%s", b); else snprintf(l, sizeof l, "%.118s", t); if (!*s) return n; if (*s == '\n') n++, *l = 0; s++; } }
// While a place is loading: Shaggy runs after a mouse, under the sky and over the ground of the place, and past whatever has been loaded of it
static int ln_, lfull_, lat_, lon_, lgnd, lwall, lsky, lgo_, ltip, lmodels[40], lsize[40], nlm; static float ltick; static const char *const TIPS[] = { "HOLD THE BLUE BUTTON AND JUMP: A BACKFLIP, HIGHER THAN ANY JUMP.", "THREE JUMPS IN A ROW WHILE YOU RUN: THE THIRD IS THE HIGHEST.", "JUMP AT A WALL AND JUMP AGAIN: A WALL JUMP.", "THE BLUE BUTTON IN THE AIR: HE LANDS WITH A BANG. THAT OPENS A LOT OF THINGS.", "CATS CLIMB! TRY IVY, TREES AND LADDERS.", "BLUE FISH BELONG TOGETHER. CATCH THEM ALL FOR A SURPRISE.", "RING A BELL AND THE CLOCK RUNS. BE QUICK!", "BIG ENEMIES DO NOT LIKE A BANG FROM ABOVE.", "PUSH THE PICTURE WITH YOUR THUMB TO LOOK AROUND. A SHORT TAP: LOOK AHEAD.", "RUN AND USE THE PAW: A DIVE. A JUMP GETS YOU UP AGAIN.", "MILK CAN BE TIPPED OVER. SOMETHING MAY BE IN IT.", "A NAP IN YOUR BASKET HEALS ALL YOUR HEARTS.", "RUN, HOLD THE BLUE BUTTON AND JUMP: A LONG JUMP." };
#ifdef MODERN
// the lawns: every tuft is a leaf of picture that stands in the light of the ground below it
static Bed *beds; static int nbeds, bmesh[8], ttuft = -1; enum { PERM = 16000 };
static void sow(int n) {
    for (int i = 0; i < 8; i++) if (bmesh[i] > 0) e_meshfree(bmesh[i] - 1), bmesh[i] = 0; free(beds); beds = 0; nbeds = 0; int z = 0; char f[16]; snprintf(f, sizeof f, "t%d.bin", n); u8 *b = e_file(f, &z); if (!b || z < 8) { free(b); return; } nbeds = *(int *)b; int all = ((int *)b)[1]; beds = malloc(nbeds * sizeof(Bed) + 1); memcpy(beds, b + 8, nbeds * sizeof(Bed)); const Tuft *t = (const Tuft *)(b + 8 + nbeds * sizeof(Bed));
#ifdef DELUXE
    { u8 *pg = calloc(all + 1, 1); for (int i = 0; i < nbeds; i++) for (u32 j = beds[i].first; j < beds[i].first + beds[i].n && j < (u32)all; j++) pg[j] = beds[i].page; e_sow(0, t, pg, all); free(pg); free(b); return; }
#endif
    Wv *v = malloc(PERM * 4 * sizeof(Wv)); u16 *ix = malloc(PERM * 12);
    for (int k = 0; k < 8 && k * PERM < all; k++) { int m = MIN(PERM, all - k * PERM); for (int i = 0; i < m; i++, t++) { float a = t->yaw * (6.2831853f / 256), h = t->h / 255.f, w = .36f + h * .30f, dx = cosf(a) * w, dz = sinf(a) * w, u = t->kind / 8.f, lu = t->lu / 65535.f, lv = t->lv / 65535.f; u32 g = 214 + (t->tint & 31), r = MIN(g - 14 + (t->tint >> 5) * 5, 255), c = r | g << 8 | (g - 40) << 16; Wv *q = v + i * 4; for (int j = 0; j < 4; j++) q[j] = (Wv){ t->x + (j & 1 ? dx : -dx), t->y + (j > 1 ? h : -.02f), t->z + (j & 1 ? dz : -dz), u + (j & 1 ? .1245f : .0005f), j > 1 ? .995f : .005f, lu, lv, c | (u32)(j > 1 ? 255 - (int)(h * 250) : 255) << 24 }; u16 *x = ix + i * 6, o = i * 4; x[0] = o; x[1] = o + 1; x[2] = o + 3; x[3] = o; x[4] = o + 3; x[5] = o + 2; } bmesh[k] = e_mesh(v, m * 4, ix, m * 6) + 1; }
    free(v); free(ix); free(b);
}
#endif
static void lights(int b); static void lflat(float x0, float x1, float y0, float y1, float z0, float z1, float s, float k, u32 c) {      // a strip of ground or wall, four blocks to a picture
    int N = 8; for (int i = 0; i < N; i++) for (int j = 0; j < 4; j++) { float a = x0 + (x1 - x0) * i / N, b = x0 + (x1 - x0) * (i + 1) / N, u = j / 4.f, v = (j + 1) / 4.f, ya = y0 + (y1 - y0) * u, yb = y0 + (y1 - y0) * v, za = z0 + (z1 - z0) * u, zb = z0 + (z1 - z0) * v, ta = (y1 != y0 ? ya : -za) * k, tb = (y1 != y0 ? yb : -zb) * k; e_vtxf(a, ya, za, (a + s) * k, ta, c); e_vtxf(b, ya, za, (b + s) * k, ta, c); e_vtxf(b, yb, zb, (b + s) * k, tb, c); e_vtxf(a, yb, zb, (a + s) * k, tb, c); }
}
static void sky_(int t, const Mtx *m, float turned, int fl);
#ifdef DELUXE
static void rush(float s);
#endif
static void loading(void) {
    static int last; if (!lon_) return; int d = e_vbl() - last; if (d < 1) return; last = e_vbl(); e_rate = CLAMP(d, 1, 6); ltick += e_rate * .5f; frameno += e_rate; int t = COURSET[ln_], in = t == 0 || t == 4; float s = ltick * .165f;
    cam.eye = v3(0, U(1.75), U(7.2)); cam.yaw = 0; cam.pitch = 420; cam.tanv = FX(.42f); cam.shiftx = cam.shifty = 0; cam.near = 700; cam.far = 130 * ONE; hud_begin(); e_begin(); e_tint(0xffffff); lit_ = -1; e_gloss(.34f); Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); e_sun(-1720, -3277, -1761, v3(0, 0, 0), 8, .8f);
    if (!in && lsky >= 0) { Mtx q; m_yaw(&q, cam.eye, 0, ONE); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); sky_(lsky, &q, .1f + s * .0035f, F_BACK | F_FLAT | F_TWO); }
    e_world(&m); e_poly(31, 0, F_FLAT | F_TWO | F_CATCH); e_bind(lgnd); GFX_BEGIN = GL_QUADS; u32 lt = t == 4 ? 0xff9090a0 : 0xffffffff; lflat(-14, 14, 0, 0, 6, -4, s, .25f, lt); if (in) lflat(-16, 16, 0, 0, -4, -7, s, .25f, lt), e_bind(lwall), lflat(-16, 16, 0, 10, -7, -7, s, .25f, t == 4 ? 0xff8c8ca0 : 0xffe8e8f0); else lflat(-30, 30, 0, 0, -4, -14, s, .25f, lt), lflat(-80, 80, 0, 0, -14, -46, s, .25f, lt);
#ifdef DELUXE
    if (t == 1) rush(s);
#endif
    for (int i = 0; i < 9 && nlm; i++) { static int have[9]; static float was[9]; int deep = i % 3; float per = 34, x = fmodf(i * per / 9 + 400 * per - s, per) - per / 2, z = in ? -3.4f - deep * 1.1f : -3.2f - deep * 2.6f; if (x > was[i] + 9 || !ltick) have[i] = 1 + (int)(rnd() % nlm); was[i] = x; if (!have[i] || have[i] > nlm) continue; int k = lmodels[have[i] - 1], q = lsize[have[i] - 1]; if (!mdl[k]) continue; lights(256); Mtx w; m_yaw(&w, v3(FX(x), 0, FX(z)), i * 5077, q); e_model(mdl[k], mtx[k], &w, 0, 31, F_CAST); }
    lights(256); static Actor c_, m_; if (!c_.m) c_.m = mcat, c_.anim = 2; if (!m_.m) m_.m = mdl[X_mouse]; float j = fmodf(ltick, 74), up = j < 26 ? sinf(j * 3.14159f / 26) : 0; PLAY(&c_, up > 0 ? (j < 13 ? 3 : 4) : 2, 3); TICK(&c_, 330); TICK(&m_, 520); e_poly(31, 0, F_FLAT); m_yaw(&m, v3(-U(1.2) + sinq((int)(ltick * 220)) / 3, up * U(.62), 0), 8192, 3300); e_actor(&c_, tcat, &m, 20, 31, F_CAST); e_part(mcat, 1); e_part(mcat, 6);
    float k = fmodf(ltick + 40, 60); m_yaw(&m, v3(U(1.9) + sinq((int)(ltick * 170) + 6000) / 3, k < 14 ? sinf(k * 3.14159f / 14) * U(.25) : 0, 0), 8192, 4700); e_actor(&m_, mtx[X_mouse], &m, 20, 31, F_CAST); e_bind(tfx);
    e_poly(31, 0, F_FLAT); for (int i = 0; i < 9; i++) { float a = fmodf(ltick * 1.6f + i * 6, 54); if (up > 0 && a < 12) continue; int w = 1300 + a * 60; e_quad(v3(-U(1.9) - a * 330, 260 + a * 22, U(.2) + i % 3 * 300), w, w, 16, 0, 32, 16, a * 300 + i * 3000, 0xffffff, MAX(0, 17 - a / 3), 43); }
#ifdef BOXCHECK
    int ln_ = ++ltip % 9;
#endif
    const char *nm = ln_ ? ln_ == 8 ? "INSIDE THE HOUSE" : COURSE[ln_].name : "SHAGGY CAT 3D"; hud_word(ui_w / 2, 16, nm, 23, 0xffd848, (int)(ltick * 2)); { float w = MIN(ui_w - 60, 268); const char *tp = keyed(TIPS[ltip % (sizeof TIPS / sizeof *TIPS)]); int nl = lines(w, tp, 8.5f); hud_plate(ui_w / 2 - w / 2 - 8, 146, w + 16, 38, 9, 0x101838, 165); wrapped(ui_w / 2, nl > 2 ? 149.5f : nl > 1 ? 151.5f : 159, w, tp, nl > 2 ? 7 : 8.5f, 0xffffff, 0); }
    { static float z; float f = lfull_ ? MIN(1.f, lat_ / (float)lfull_) : 0; z = lat_ < 2 ? 0 : z + (f - z) * .2f; for (int i = 0; i < 10; i++) { int on = i < z * 10; hud_icon(on ? 1 : 10, ui_w / 2 - 67 + i * 15, 135 - (on && i + 1 >= z * 10 ? 3 : 0), 14, 0); } }
    e_end(); e_vsync(1);
}
static int g_n = -1; static struct { float x, z, r; int m, yaw, s; } fars[48]; static int nfar;
static void beyond_(void) {      // trees, bushes and a house or two outside, always in the same places
    nfar = 0; if (THEME != 1 && THEME != 5 && THEME != 2) return; int size[20] = { 0 }; for (int i = 0; i < W->nprop; i++) if (PR[i].m < 20) { int *q = size + PR[i].m; if (!*q || *q > PR[i].s) *q = PR[i].s; } float x0 = W->lim[0] / 4096.f, z0 = W->lim[1] / 4096.f, x1 = W->lim[2] / 4096.f, z1 = W->lim[3] / 4096.f; u32 r = 77 + g_n * 131; if (THEME == 5) z0 = MAX(z0, -40);
    #define RN (r = r * 1103515245u + 12345, (r >> 16 & 0x7fff) / 32768.f)
    if (THEME == 2) { x0 = z0 = 1e9f; x1 = z1 = -1e9f; for (int i = 0; i < gm->np; i++) { const Piece *p = gm->p + i; if (COURSE[g_n].mat[lists(gm)[p->first].mat] == MIST && p->n < 2) continue; x0 = MIN(x0, p->x / 4096.f); x1 = MAX(x1, p->x / 4096.f); z0 = MIN(z0, p->z / 4096.f); z1 = MAX(z1, p->z / 4096.f); }
        for (int j = 0; j < 2; j++) { float e = 26 + j * 19, a = x0 - e, b = z0 - e, c = x1 + e, d = z1 + e; int n = j ? 26 : 20; for (int i = 0; i < n && nfar < 46; i++) { float w = c - a, h = d - b, q = (i + .3f + RN * .4f) / n * (w + h) * 2, x, z; if (q < w) x = a + q, z = b; else if (q < w + h) x = c, z = b + q - w; else if (q < 2 * w + h) x = c - (q - w - h), z = d; else x = a, z = d - (q - 2 * w - h); fars[nfar].x = x + RN * 3; fars[nfar].z = z + RN * 3; fars[nfar].r = 4.5f + (int)(RN * 3) * 1.5f; fars[nfar].m = RN * 6; fars[nfar].yaw = (int)(RN * 2.99f) * 3 + j * 6 - 3; fars[nfar].s = i & 1; nfar++; } } return; }
    for (int i = 0; i < 48 && nfar < 48; i++) { float t = (i + RN * .7f) / 48, w = x1 - x0, h = z1 - z0, q = t * (w + h) * 2, d = 5 + RN * RN * 42, x, z; if (q < w) x = x0 + q, z = z0 - d; else if (q < w + h) x = x1 + d, z = z0 + q - w; else if (q < 2 * w + h) x = x1 - (q - w - h), z = z1 + d; else x = x0 - d, z = z1 - (q - 2 * w - h); float k = RN; int m = THEME == 5 ? 0 : k < .62f ? 0 : 1; if (!size[m] || !mdl[SCN[THEME][m]]) continue; float g_ = m == 4 ? 1 : .95f + RN * .55f; fars[nfar].x = x; fars[nfar].z = z; fars[nfar].m = m; fars[nfar].yaw = m == 4 ? 0 : RN * 32767; fars[nfar].s = size[m] * g_; fars[nfar].r = mdl[SCN[THEME][m]]->radius / 4096.f * fars[nfar].s / 4096.f * .55f; nfar++; }
}
static int roofy, cheat; static void enter_(int n) {
    char b[32]; g_n = n; W = 0; if (!ltip) ltip = 1 + (u32)e_vbl() % 7; ltip++; ui_ctrl = 0; hud_begin(); fade(-16); e_begin(); e_vsync(1); e_begin(); e_texreset(mark0); drop(); e_meshfree(gmesh); e_meshfree(wmesh); gmesh = wmesh = -1; free(gm); free(wm_); free(cdata); free(lm); gm = wm_ = 0; cdata = 0; lm = 0; nlm = 0;
    #define NAME(...) (lat_++, snprintf(b, sizeof b, __VA_ARGS__), b)
    static const char *const GND[9] = { "grass", "grass", "floor", "sand", "roofr", "snow", "stone", "castle", "floor" }; int t = theme_ = COURSET[n]; inside_ = t == 0 || t == 4; ln_ = n; lat_ = 0; lfull_ = 9 + COURSE[n].npage + COURSE[n].nmat; e_busy = 0; tsky = tskyn = tbody = lsky = lwall = -1; lgnd = e_tex(NAME("m_%s.tx", GND[n]), 3); if (inside_) lwall = e_tex(NAME("m_%s.tx", n == 7 ? "castle" : t ? "bricks" : "stripe"), 3); else lsky = tsky = e_tex(NAME("sky%d.tx", t), 1), tskyn = e_tex(NAME("sky%dn.tx", t), 1), tbody = e_tex(NAME(t == 2 ? "sunl.tx" : "sun.tx"), 0), e_tex("moon.tx", 0);
    fade(0); lon_ = 1; ltick = 0; lgo_ = e_vbl(); e_busy = loading; loading();
    cdata = e_file(NAME("c%d.bin", n), 0); gm = e_file(NAME("g%d.bin", n), 0); wm_ = COURSE[n].water ? e_file(NAME("w%d.bin", n), 0) : 0; lm = e_file(NAME("h%d.bin", n), 0); gmesh = e_mesh(corners(gm), gm->nv, index_(gm), gm->ni); if (wm_) wmesh = e_mesh(corners(wm_), wm_->nv, index_(wm_), wm_->ni);
    course(cdata, n); clear_(); memcpy(need, NEED, sizeof need); if (cheat) memset(need, 0, sizeof need); golds_ = count_(); const u8 *q = (const u8 *)(W + 1); CYL = (void *)(q + W->off[6]); PR = (void *)(q + W->off[7]); shaft_ = 0; { u8 had[NMDL] = { 0 }; for (int i = 0; i < W->nprop; i++) if (PR[i].m < 100) { int k = SCN[THEME][PR[i].m]; if (!had[k] && !stay[k]) had[k] = 1, lfull_++; } }
    for (int i = 0; i < W->nprop; i++) if (PR[i].m < 100) { int k = SCN[THEME][PR[i].m]; if (!mdl[k]) lat_++; need_(k); if (mdl[k] && nlm < 40 && mq(mdl[k]->radius, PR[i].s) < U(4)) { int had = 0; for (int j = 0; j < nlm; j++) had |= lmodels[j] == k; if (!had) lsize[nlm] = PR[i].s, lmodels[nlm++] = k; } }
#ifdef MODERN
    { int big = 0; for (int i = 0; i < W->nprop; i++) big |= PR[i].m < 100 && SCN[THEME][PR[i].m] == X_tree && PR[i].s > 4 * ONE; if (big && !bigtree) bigtree = e_mdl("bigtree.mdl"); else if (!big && bigtree) e_mdlfree(bigtree), bigtree = 0; }
#endif

    for (int i = 0; i < 3; i++) tlight[i] = i < COURSE[n].npage ? e_tex(NAME("l%d_%d.tx", n, i), 0) : -1; for (int i = 0; i < COURSE[n].nmat; i++) lat_++, mat_[i] = e_tex(MATS[COURSE[n].mat[i]], COURSE[n].mat[i] == MIST ? 1 : 3), lit__[i] = strncmp(MATS[COURSE[n].mat[i]], "m_win", 5) || t == 0 ? 0 : e_tex(MATS[COURSE[n].mat[i] + 1], 3);      /* the same wall by night: its panes shine */ twater = wm_ ? e_tex(MATS[n == 7 ? GOO : WATER], 3) : -1; twood = e_tex(MATS[WOOD], 3);
#ifdef MODERN
    sow(n); ttuft = nbeds ? e_tex("tufts.tx", 0) : -1;
#endif
#ifdef MODERN
    belt_free(); if (COURSET[n]) belt_load(n);
#endif
    tmap = e_tex(NAME("s%d.tx", n), 0);
    for (int i = 0; i < nob; i++) { int t = ob[i].t, k = t == O_BIG ? 1 + ob[i].a : t >= O_MOUSE && t <= O_BAT ? t - O_MOUSE + 1 : 0; if (k) need_(X_mouse + k - 1); if (t == O_KING) need_(X_king); }
    beyond_(); roofy = n == 2 || n > 6 ? ceil_at(g.x, g.y + U(2), g.z) : 1 << 26; a_reset(&king_, 1); king_.m = mdl[X_king]; a_reset(foe_, NO); a_reset(&cat_, 1); cat_.m = mcat; catyaw = g.face; squashy = 0; bcat = 256; fpitch = 0; lat_ = lfull_; gp = g; memcpy(op, ob, sizeof ob);
#ifndef SHOWN
#define SHOWN 110      // the little show takes at least that long
#endif
    while (e_vbl() - lgo_ < SHOWN) loading(); e_busy = 0; for (int i = 0; i < 17; i++) { fade(-i); loading(); } lon_ = 0; fade(-16); hud_begin(); e_begin(); fresh_();
}
// the sun's own shadows: of the cat and of all that moves. What stands still has left its shadow in the baked light
#ifdef DELUXE
#define WIDER 2
#else
#define WIDER 1
#endif
static void suns(int nk) { int t = THEME; float a = (g.act == A_WIN ? 5 : g.mega ? 15 : 11) * WIDER; V3 m = v3(g.x - mq(sn(g.cy), U(a * .35f)), g.y, g.z - mq(cs(g.cy), U(a * .35f))); if (t == 0 || t == 4) e_sun(-700, -4000, -900, m, a, t ? .60f : .50f); else e_sun(-1720, -3277, -1761, m, a, .92f - nk * .009f); }

// how bright it is here, Q8: 256 is full sun (or the usual light of a room)
static int bright(int x, int y, int z) {
    if (!lm) return 256; int fx = x - (lm->x0 << 12) - 2048, fz = z - (lm->z0 << 12) - 2048, X = fx >> 12, Z = fz >> 12, s = 0, w = 0; y = (y + 1600) >> 5;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { int a = X + i, c = Z + j; if (a < 0 || c < 0 || a >= lm->nx || c >= lm->nz) continue; s16 (*q)[2] = lm->c[c * lm->nx + a]; int v = 0; for (int k = 0; k < 3; k++) if (q[k][1] && (q[k][0] <= y || !v)) v = q[k][1]; if (!v) continue; int u = (i ? fx & 4095 : 4096 - (fx & 4095)) * (j ? fz & 4095 : 4096 - (fz & 4095)) >> 14; s += v * u; w += u; } return w ? s / w : 256;
}
// ------------------------------------------------------------------ drawing
static u32 dim(u32 c, int k) { return MIN(255, (int)(c >> 16) * k >> 8) << 16 | MIN(255, (int)(c >> 8 & 255) * k >> 8) << 8 | MIN(255, (int)(c & 255) * k >> 8); }
#ifdef MODERN
static int catk = 256;      // how much of the key light falls on his black coat
#else
#define catk 256
#endif
static int still_;      /* for all that stands about: no shine along its edges, for on flat sides that jumps from dark to bright as one walks by */
static void lights(int b) {      // b: Q8
    b = CLAMP(b, 120, 320) & ~3; if ((b | still_) == lit_) return; lit_ = b | still_; int t = THEME; e_light(0, -1720, -3277, -1761, dim(KEY_[t], (b > 256 ? b : 256) * catk >> 8)); e_light(1, 1500, 2600, 1900, 0x303848); int sh = inside_ ? CLAMP(b * 14, 900, 4096) : CLAMP((b - 112) * 28, 260, 4096), am = b > 200 ? 256 : 150 + (b - 90) * 106 / 110; e_amb(0xa0a0a0, dim(AMB[t], am)); e_shine(still_ ? 0 : t == 4 ? 1500 : 1900 + (b > 200 ? 400 : 0), sh);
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
static void glow(int k, V3 p, int w, u32 col, int al, int rot) { e_poly(31, 0, F_ADD | F_FLAT); sprite(k, p, w, col, al, 0, rot); e_poly(31, 0, F_FLAT); }      // light on top of light
// the soft shadow under whoever moves, draped over the ground
static int shr; static u32 shc; static void shpoly(int (*v)[3], int n) { GFX_BEGIN = GL_TRIANGLES; float k = .118f / shr, c = shr; (void)c; for (int i = 1; i + 1 < n; i++) { int *q[3] = { v[0], v[i], v[i + 1] }; for (int j = 0; j < 3; j++) e_vtxf(q[j][0] / 4096.f, q[j][1] / 4096.f + .012f, q[j][2] / 4096.f, .375f + q[j][0] * k, 1 - .375f + q[j][2] * k, shc); } }
static void poolpoly(int (*v)[3], int n) { GFX_BEGIN = GL_TRIANGLES; float k = .118f / shr; for (int i = 1; i + 1 < n; i++) { int *q[3] = { v[0], v[i], v[i + 1] }; for (int j = 0; j < 3; j++) e_vtxf(q[j][0] / 4096.f, q[j][1] / 4096.f + .012f, q[j][2] / 4096.f, .125f + q[j][0] * k, .375f + q[j][2] * k, shc); } }      /* light on the ground below a lamp */
static void shadow(int x, int y, int z, int w, int id) {
    (void)id; int f = floor_at(x, y + U(.5), z, 0); for (Bx *q = bx; q < bx + nbx; q++) if (x > q->x0 && x < q->x1 && z > q->z0 && z < q->z1 && q->y1 <= y + U(.5) && q->y1 > f) f = q->y1; if (f < -(1 << 25)) return; int d = (y - f) >> 5, a = 132 - CLAMP((y - f) >> 8, 0, 52); w -= CLAMP(d, 0, w / 2); a = a * CLAMP(bright(x, f, z) + 40, 110, 256) >> 8;
    e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, v3(x, f, z), 0, ONE); e_world(&m); shr = w * 5 / 4; shc = (u32)a << 24 | 0x281008; drape(x, f, z, shr, shpoly); e_poly(31, 0, F_FLAT);
}
static void dot(int x, int y, int z, int w) { int f = y; if (y < -(1 << 25)) return; e_poly(31, 0, F_FLAT | F_TWO | F_DECAL); e_bind(tfx); Mtx m; m_yaw(&m, v3(x, f, z), 0, ONE); e_world(&m); shr = w * 5 / 4; shc = 110u << 24 | 0x281008; int q[4][3] = { { -shr, 60, shr }, { shr, 60, shr }, { shr, 60, -shr }, { -shr, 60, -shr } }; shpoly(q, 4); e_poly(31, 0, F_FLAT); }      // far off: a plain one
static int big_, blit = -1, cast_ = F_CAST;
static void thing(int k, int x, int y, int z, int yw, int s, int id, int al, int fl) {
    const Model *m = mdl[k]; if (!m) return; Mtx w; m_yaw(&w, v3(x, y, z), yw, s); { int b = blit >= 0 ? blit : bright(x, y, z); if (k == X_fish) b = MAX(b, 236); lights(b); }      /* a fish is always worth seeing */
    static Actor a; if (m->nb > 1) { if (a.m != m) a.m = m, a.anim = a.pos = a.blend = 0; if (id < 10) a.pos = frameno * 64 % MAX(1, (((const u32 *)m)[8 + m->nlists * 8 + 1] & 0xffff) << 8); e_actor(&a, mtx[k], &w, id, al, fl | F_FOG | cast_); return; } e_model(m, mtx[k], &w, id, al, fl | F_FOG | cast_);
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
    PLAY(a, an, bl); if (run) TICK(a, sp);
    if (g.act == A_BELLY && g.fl) { int nx = g.fl->n[0], nz = g.fl->n[2]; pt = mulq(nx, sinq(g.face)) + mulq(nz, cosq(g.face)); pt = pt * 5215 / 4096; } ease(&fpitch, pt, 3, run); catpitch = fpitch;
    int d = angdiff(catyaw, g.face); { float q = 0; if (ABS(d) > 12000) q = d; else ease(&q, d, 2, run); catyaw += (int)q; }
    int sy = ONE, sx = ONE, want = g.act == A_POUND0 ? -420 : g.act == A_POUND ? 900 : g.act == A_AIR ? CLAMP(ABS(g.vy) / 4, 0, 420) : 0; static int wg; if (run && g.ground && !wg) squashy = g.act == A_POUNDL ? -1500 : -650; if (run) wg = g.ground; { static float q; q = squashy; ease(&q, want, 3, run); squashy = q; } sy += squashy; sx -= squashy / 2;
    if (g.mega) { int k = g.mega < 20 ? g.mega : MIN(20, 360 - g.mega); s += k * 160; if (g.mega < 60 && g.mega & 2) s = s * 7 / 8; }
    if (g.act == A_ENTER && g.hopy != -1 && g.tm > 9) { s = s * MAX(0.f, 18 - g.tm - al_) / 8; if (s < 200) return; }
    if (g.act != A_ENTER && (g.act != A_SWIM || g.y < W->water - U(1.2)) && !(g.act >= A_POLE && g.act <= A_PULL)) { int b = g.act == A_WIN ? U(.27) : g.act == A_DEAD ? g.tm < 66 ? MIN(g.tm, 16) * U(.31) / 16 : U(.31) + MIN(g.tm - 66, 9) * U(.21) / 9 : 0; shadow(g.x - mulq(sinq(g.face), b), y, g.z - mulq(cosq(g.face), b), g.mega ? 5200 : 2300, 20); }      // upright, he stands on his hind paws
    if (g.act == A_POUND) for (int i = 0; i < 7; i++) { int h = U(1.1) + ((i * 7 + frameno / 2) % 5) * 600; e_bind(tfx); e_poly(31, 0, F_ADD | F_FLAT); e_quad(v3(g.x + sinq(i * 4681) / 2, y + U(1.1) + h / 2, g.z + cosq(i * 4681) / 2), 700, h, 0, 32, 16, 48, 0, 0xfff0c0, 16, 49); }
    if (g.inv && g.act != A_HURT && g.act != A_WIN && g.inv & 4) return;
    static float flean; ease(&flean, g.act == A_BELLY ? CLAMP(-g.lean * 5, -4200, 4200) : 0, 5, run); int lean = flean; int by = g.act == A_BELLY && g.spd > 500 ? sinq(g.tick * 2600) >> 6 : 0;
    // no paw and no ear under the ground: in a somersault, a cheer or a landing he is lifted by as much as he would sink in
    if (g.act != A_SWIM && !(g.act >= A_POLE && g.act <= A_PULL) && g.act != A_ENTER && a->anim < NLOW) {
        static float flow; const s8 *L = LOW[a->anim]; int fr = a->pos >> 8, nf = L[0], t = -L[1 + MIN(fr * 16 / (nf * 4), 15)] * 32; if (t > flow) flow = t; else ease(&flow, t, 3, run); int low = flow, up = mq(low, mq(s, sy)), f = floor_at(g.x, y + U(.5), g.z, 0), h = f; for (int i = 0; i < 4; i++) { int q = floor_at(g.x + sinq(i * 8192 + 4096) / 4, y + U(.5), g.z + cosq(i * 8192 + 4096) / 4, 0); if (q > h && q < f + U(.4)) h = q; }
        for (Bx *q = bx; q < bx + nbx; q++) if (g.x > q->x0 && g.x < q->x1 && g.z > q->z0 && g.z < q->z1 && q->y1 <= y + U(.5) && q->y1 > f) f = h = q->y1; if (f > -(1 << 25)) y = MAX(y, f + (h - f) / 2 + up);
    }
    int bx_ = g.act >= A_WALL && g.act <= A_PULL ? 0 : U(.13), X = g.x - mulq(sinq(g.face), bx_), Z = g.z - mulq(cosq(g.face), bx_);      // his nose never goes into a wall he stands at
    Mtx m; if (catpitch > 100 || catpitch < -100 || lean > 100 || lean < -100) m_euler(&m, v3(X, y + by, Z), catpitch, catyaw, lean, s); else m_yaw(&m, v3(X, y, Z), catyaw, s); m_scale(&m, sx, sy, sx);
    { static float q; q = bcat; ease(&q, bright(g.x, g.y, g.z), 5, run); bcat = q; } lights(g_n == 7 ? MIN(bcat * 5 / 4 + 40, 340) : bcat); e_gloss(nightk() > 16 || THEME == 4 ? 2.30f : .34f); e_actor(a, tcat, &m, 20, 31, F_FOG | F_CAST | F_CATCH); if (run) blinkt += e_rate; if (blinkt > 190) blinkt = 0; int eye = an == 9 || an == 8 ? 5 : an == 14 ? 3 : an == 15 ? 4 : blinkt < 3 ? 2 : blinkt < 7 ? 3 : 1; int ko = an == 9 && pose_ < 0 ? a->pos >> 9 : 0;      // knocked out: eyes screwed up, then going round, half shut in the swoon, crossed out on the floor
    if (ko) eye = ko < 13 ? 5 : ko < 57 ? 7 + (ko / 3 & 1) : ko < 74 ? 2 : 9; e_part(a->m, pose_ >= 0 ? poseeye : eye); if (ko > 81) e_part(a->m, 10); if (e_seen(v3(g.x, g.y, g.z), U(3)) < U(g.mega ? 24 : 14)) e_part(a->m, 6); e_gloss(.34f);      // the whiskers
    if (ko > 12) {      // the stars he sees go round above his head, and on over the floor where he lies
        int fall = CLAMP(ko - 66, 0, 10), hy = U(1.42) * (10 - fall) / 10 + U(.62) * fall / 10, hb = U(.30) + U(.45) * fall / 10, hx = g.x - mulq(sinq(g.face), hb), hz = g.z - mulq(cosq(g.face), hb), in = MIN(ko - 12, 8);
        for (int i = 0; i < 4; i++) { int q = i * 8192 + frameno * 900; V3 p = v3(hx + sinq(q) * 6 * in / 64, y + hy + (sinq(q * 2) >> 5), hz + cosq(q) * 6 * in / 64); sprite(0, p, 260 + in * 60, i & 1 ? 0xffd030 : 0xfff090, 31, 44, frameno * 500); }
        static int had; if (stepd && ko != had) { if (ko == 17) spark(P_DUST, g.x, y + U(.1), g.z, 3, 0); if (ko == 76) spark(P_DUST, hx, y + U(.15), hz, 9, 0), spark(P_STAR, hx, y + U(.5), hz, 6, 0), sfx(S_BUMP), g.shake = 7; if (ko == 97 || ko == 103) spark(P_DUST, g.x, y + U(.1), g.z, 1, 0); had = ko; }
    }
   
}
// the path of the claws: a bright crescent, thick at its head and thin at its tail, that sweeps past in front of him
static void slash(void) {
    float t = 13 - g.swipe + al_; int whirl = g.swn == 2, d = g.swn == 1 ? -1 : 1; if (g.act != A_STAND || !g.swipe || t < 1 || t > (whirl ? 11 : 9)) return;
    enum { N = 32 }; float k = t - 1; int len = whirl ? 21000 : 15000, head_ = whirl ? -4000 + k * 4600 : -3000 + MIN(k, 3) * 4400, tail = head_ - len + (k > 4 ? (k - 4) * (whirl ? 2800 : 3600) : 0); if (!whirl && tail < -10500) tail = k > 4 ? -10500 + (k - 4) * 4600 : -10500; if (tail >= head_) return;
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
    Obj *o = ob + i; int t = o->was, k = t - O_MOUSE, sx = ONE, sy = ONE, turn_ = 0; if (k < 0 || k > 8) return; float T = MAX(0, o->tm - 1 + al_); static const short SC[9] = { 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; Actor *a = &foe_[i]; if (!mid_[k] && !half_[k]) body(k); if (a->m != mdl[X_mouse + k]) a->m = mdl[X_mouse + k], a->anim = a->pos = a->blend = 0; int s = SC[k];
    if (!o->st) { float q = T < 3 ? 1 - T * .28f : .36f + .16f * expf(-(T - 3) * .16f) * sinf((T - 3) * .85f) + MIN(T - 3, 10) * .012f; sy = q * 4096; sx = (1 + (1 - q) * .55f) * 4096; } else { turn_ = T < 15 ? T * 40960 / 15 : 8192 * 5 + sinq(MIN(T - 15, 8) * 4096) / MAX(6, T - 11); turn_ = T < 15 ? T * 49152 / 15 : 49152 + sinq(T * 4200) / 5; sy = ONE + sinq(MIN(T, 8) * 2048) / 7; sx = 2 * ONE - sy; }
    if (T > KO_END - 6) { int q = MAX(0, KO_END + 1 - T) * 4096 / 7; sx = mq(sx, q); sy = mq(sy, q); } if (sx < 60 || sy < 60) return;
    int mid = mid_[k] * s, half = half_[k] * s, yaw = o->st ? o->d + 16384 : o->yaw, c = o->st ? mq(half, sy) + mq(ABS(sinq(turn_)), half / 3) + 100 : mq(mid, sy), y = o->y + c; big_ = 1; shadow(o->x, o->y, o->z, mq(2000, MIN(sx, 5000)), 20); big_ = 0;
    Mtx w; m_euler(&w, v3(0, 0, 0), -turn_, yaw, 0, s); m_scale(&w, sx, sy, sx); V3 p; m_place(&w, v3(0, -(int)(mid_[k] * 4096), 0), &p); w.m[9] = o->x + p.x; w.m[10] = y + p.y; w.m[11] = o->z + p.z; lights(bright(o->x, o->y, o->z)); a->anim = ko_anim(a->m); a->blend = 0; a->pos = MIN(T, 47) * 256; e_actor(a, mtx[X_mouse + k], &w, 20, 31, F_FOG | F_CAST); e_part(a->m, 1);      // limbs flung out, flapping, twitching, limp; the eyes crossed out
    if (T > 5 && T < KO_END - 3) for (int j = 0; j < 3; j++) { int q = frameno * 520 + j * 10923; sprite(0, v3(o->x + sinq(q) * 2 / 5, y + c + U(.22) + sinq(q * 2) / 30, o->z + cosq(q) * 2 / 5), 1150, 0xffe858, 31, 44, frameno * 300); }
}
static void drawfoe(int i, int run, int far) {
    if (ob[i].t == O_USED + 100) { drawgone(i); return; }
    Obj *o = ob + i; int t = o->t, gone = t == O_USED + 100, big = 0; if (gone) t = o->was; if (t == O_BIG) big = 1, t = O_MOUSE + o->a; if (t < O_MOUSE || t > O_BAT) return; int k = t - O_MOUSE + 1, an = 0, sp = 256; Actor *a = &foe_[i];
    static const short SC[10] = { 0, 3700, 3500, 4100, 3800, 4200, 3800, 4000, 4300, 3300 }; int s = SC[k] * (big ? 11 : 4) / 4;
    if (t == O_FROG) an = o->st ? 1 : 0, sp = an ? 310 : 256; if (t == O_DOG) an = o->st ? 1 : 3; if (t == O_BAT) an = 0, sp = o->st ? 420 : 300; if (t == O_CROW) sp = 300; if (big) { an = t == O_FROG ? o->vy ? 1 : 2 : t == O_CROW ? 1 : t == O_CRAB ? 1 : t == O_SPIDER ? o->tm > 34 && o->st < 8 ? 2 : 1 : 0; sp = t == O_CROW && o->vy ? 420 : o->vy ? 300 : 220; if (mdl[X_mouse + k - 1] && an >= ko_anim(mdl[X_mouse + k - 1])) an = 0; } if (gone) sp = 0;
    if (a->m != mdl[X_mouse + k - 1]) { a->m = mdl[X_mouse + k - 1]; a->anim = an; a->pos = i * 1931 % 2560; a->blend = 0; } PLAY(a, an, 4); if (run) TICK(a, sp);
    int y = o->y; if (t == O_SPIDER && !big) { e_poly(31, 24, F_FLAT | F_TWO); e_bind(-1); Mtx q; m_yaw(&q, v3(o->x, y + U(.6), o->z), g.cy, ONE); e_world(&q); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int h = ceil_at(o->x, o->hy, o->z) - y - U(.6); h = CLAMP(h, U(.2), U(12)); e_vtx(-50, 0, 0); e_vtx(50, 0, 0); e_vtx(50, h, 0); e_vtx(-50, h, 0); }
    if (!gone && t != O_PUFFER) { big_ = 1; if (far > U(40)) dot(o->x, y, o->z, big ? 7000 : 2000); else shadow(o->x, y, o->z, big ? 7000 : 2000, 20); big_ = 0; }
    Mtx w; if (!big && (t == O_MOUSE || t == O_DOG || t == O_CRAB || t == O_ROBO || (t == O_FROG && !o->st))) { static float px[NO], pz[NO]; if (far < U(40)) { int A = slope(o->x, y, o->z, o->yaw, U(.42)), B = slope(o->x, y, o->z, o->yaw + 8192, U(.32)); ease(px + i, A, 3, run); ease(pz + i, B, 3, run); } m_euler(&w, v3(o->x, y + (int)(ABS(px[i]) + ABS(pz[i])) / 50, o->z), -px[i], o->yaw, pz[i], s); } else m_yaw(&w, v3(o->x, y, o->z), o->yaw, s); if (big && o->st < 8) { static int land, was; if (stepd) { if (o->vy < -300) was = 1; else if (!o->vy && was) was = 0, land = 14; if (land) land--; } int q = o->vy > 200 ? ONE + MIN(o->vy, 1500) / 4 : o->vy < -200 ? ONE + 160 : land ? ONE - (sinq(land * 2340) >> 2) * land / 14 : o->tm > HOP(o) - 9 && o->tm <= HOP(o) + 2 ? ONE - MIN(o->tm - HOP(o) + 9, 9) * 100 : ONE + (sinq(frameno * 260) >> 6), f = ONE + (ONE - q) / 2; m_scale(&w, f, q, f); }      /* crouches before a leap, stretches in it, gives way when he lands, breathes */ if (gone) m_scale(&w, ONE, o->st ? -ONE : 900, ONE); if (big && o->st == 8) { int j = o->tm & 2 ? 260 : -260, q = ONE + MAX(o->tm, 0) * 18; m_scale(&w, q + j, q - j, q + j); } if (big && o->st == 9) { int m = o->tm, h = m < 6 ? ONE - m * 480 : m < 26 ? 1216 + (sinq(m * 5200) >> 6) : m < 34 ? 1216 + (m - 26) * 520 : ONE + (sinq((m - 34) * 5461) * MAX(0, 46 - m) >> 6), f = ONE + (ONE - h) * 2 / 5; m_scale(&w, f, h, f); if (m > 26) sp = 500; }
    if (t == O_FROG && !gone && !big) { static u8 leapt[NO]; float T = o->tm + al_, q = 0; if (o->st) leapt[i] = 1, q = CLAMP(ABS(o->vy) / 2, 0, 640); else if (T < 11 && leapt[i]) q = -1500 * expf(-T * .32f) * cosf(T * 1.1f); if (!o->st && T > 38) q -= MIN(T - 38, 7) * 140; m_scale(&w, ONE - (int)q / 2, ONE + (int)q, ONE - (int)q / 2); }      // flat as a pancake; then he shakes himself up again, over his full height and back
    lights(bright(o->x, y, o->z)); e_actor(a, mtx[X_mouse + k - 1], &w, 20, 31, (gone && o->st ? F_MIRROR : 0) | F_FOG | F_CAST); if (big && (o->st == 8 || (o->st == 9 && o->tm < 26))) e_part(a->m, 1);
}
// the door of the house: a frame in the wall, bright white light in it that nothing shades, and a glow round it and on the floor
static void sheet(int x0, int x1, int y0, int y1, int z0, int z1, u32 in, u32 out, int al) {      // brightest in the middle
    e_poly(al, 40, F_FLAT | F_TWO | (al < 31 ? F_ADD : 0)); GFX_BEGIN = GL_TRIANGLES; int X[5] = { x0, x1, x1, x0, x0 }, Y[5] = { y0, y0, y1, y1, y0 }, Z[5] = { z0, z0, z1, z1, z0 };
    for (int i = 0; i < 4; i++) { GFX_COLOR = COL5(in); e_vtx((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); GFX_COLOR = COL5(out); e_vtx(X[i], Y[i], Z[i]); e_vtx(X[i + 1], Y[i + 1], Z[i + 1]); } e_polys += 4;
}
static V3 nearer(V3 p, int d) { float x = (cam.eye.x - p.x) / 4096.f, y = (cam.eye.y - p.y) / 4096.f, z = (cam.eye.z - p.z) / 4096.f, l = sqrtf(x * x + y * y + z * z); if (l < .1f) return p; l = MIN(d, l * 2048) / l; return v3(p.x + x * l, p.y + y * l, p.z + z * l); }      // light stands in front of the wall behind it, never half in it
// the fire in the hearth: two logs, and flames that lick up in front of each other
static void fire(V3 p, int side) {      /* side: a large one whose hearth opens to -x */
    e_poly(31, 5, F_FLAT); if (side) slab(p.x + U(.1), p.y, p.z, U(1.15), U(.30), U(.18), twood, 8192, 0xa06848), slab(p.x - U(.35), p.y, p.z, U(.9), U(.25), U(.15), twood, 8192, 0xc08058); else slab(p.x, p.y, p.z - U(.10), U(.80), U(.22), U(.13), twood, 0, 0xa06848), slab(p.x, p.y, p.z + U(.30), U(.62), U(.18), U(.11), twood, 0, 0xc08058);
    for (int i = 0; i < 7; i++) { static const s8 X[7] = { -9, 9, -4, 5, 0, -6, 6 }, H[7] = { 17, 18, 25, 27, 32, 15, 14 }; int t = frameno / 2 * 3 + i * 5, f = t / 8 + i, z = p.z - U(.06) + i * 90, h = H[i] * 180 + (sinq(t * 700) >> 3) + (sinq(t * 1130) >> 4); if (side) h = h * 7 / 5; int a = X[i] * (side ? 370 : 260) + (sinq(t * 500 + i * 6000) >> 5); V3 q = side ? v3(p.x - (z - p.z), p.y + U(.14) + h / 2, p.z + a) : v3(p.x + a, p.y + U(.12) + h / 2, z); if (e_seen(q, U(1)) < U(1)) continue;
        static const u32 K[7] = { 0xf05820, 0xf05820, 0xff8420, 0xff8420, 0xffb028, 0xffd850, 0xffd850 }; int c = 13 + f % 3; e_bind(tfx); e_quad(q, h * 3 / 4, h, c % 4 * 16, c / 4 * 16, c % 4 * 16 + 16, c / 4 * 16 + 16, 0, K[i], 31, 20); }
    V3 l = side ? v3(p.x - U(.6), p.y + U(1), p.z) : v3(p.x, p.y + U(.7), p.z + U(.5)); int k = side ? 6 : 4; glow(8, nearer(l, U(.8)), U(1.4) * k + (sinq(frameno * 900) >> 1) + (sinq(frameno * 1570) >> 2), 0xff7a20, 15, 0); glow(8, l, U(.6) * k + (sinq(frameno * 1200) >> 2), 0xffc050, 17, 0);
}
static void doorway(V3 p, int out) {
    int z = p.z + (out ? -U(.15) : U(.30)), front = (cam.eye.z - z) * (out ? 1 : -1); if (front < U(.1)) return;      // the lens is inside the wall
    int yw = out ? 0 : 16384, b = sinq(frameno * 180) >> 11; blit = MAX(200, bright(p.x + (out ? 0 : U(1.4)), p.y, p.z + (out ? U(1.4) : 0))); cast_ = 0; thing(out ? X_doorout : X_doorin, p.x, p.y, z, yw, ONE, 20, 31, 0); cast_ = F_CAST; blit = -1;
    Mtx w; m_yaw(&w, v3(p.x, p.y, z), yw, ONE); e_bind(-1); e_world(&w); e_poly(31, 0, F_FLAT | F_TWO | F_BRIGHT); GFX_BEGIN = GL_QUADS;      // warm light in the opening: gold above, almost white where one walks in
    static const u32 K[4] = { 0xffffff, 0xfffbe4, 0xffeaa4, 0xffc860 }; static const float Y[4] = { .10f, 1.f, 2.2f, 3.02f }; for (int i = 0; i < 3; i++) corner_f(-1.02f, Y[i], .06f, K[i]), corner_f(1.02f, Y[i], .06f, K[i]), corner_f(1.02f, Y[i + 1], .06f, K[i + 1]), corner_f(-1.02f, Y[i + 1], .06f, K[i + 1]);
    { V3 c = v3(p.x, p.y + U(1.35), z + (out ? 1 : 0) * U(.25)), q = c; if (!out) q.x += U(.25), c.x += U(.25); glow(8, c, U(2.5) + b * 40, 0xfff4c0, 15, 0);      // it glows softly, and motes of light drift out
        for (int i = 0; i < 5; i++) { int t = (frameno / 2 + i * 26) % 130; V3 s = v3(q.x, p.y + U(.35) + i * 1500 % U(1) + t * 60, q.z); int k = sinq(i * 9000 + frameno * 160) >> 3, d = t * 34; if (out) s.x += (i - 2) * U(.38) + k, s.z += d; else s.z += (i - 2) * U(.38) + k, s.x += d; if (e_seen(s, 900) < 900) continue; glow(9, s, 700 + (sinq(t * 252) >> 3), 0xffe890, MIN(26, MIN(t, 130 - t)), frameno * 120); } }
    if (inside_ || nightk() > 8) { e_poly(31, 0, F_ADD | F_FLAT | F_TWO | F_DECAL); e_bind(tfx); e_world(&w); GFX_BEGIN = GL_QUADS; u32 c = (u32)(120 + b * 6) << 24 | 0x90d8ff; float r = 2.0f, z0 = -.3f, z1 = 3.3f; e_vtxf(-r, .02f, z1, .01f, .26f, c); e_vtxf(r, .02f, z1, .24f, .26f, c); e_vtxf(r, .02f, z0, .24f, .49f, c); e_vtxf(-r, .02f, z0, .01f, .49f, c); e_poly(31, 0, F_FLAT); }      // and lies on the floor in front of it
    
}
static void drawthings(int run) {
    int spin = frameno * 260; cast_ = F_CAST; if (run) TICK(&fish_, 128);
    for (int i = 0; i < nob; i++) {
        Obj *o = ob + i; int t = o->t; if (!t || ELSEWHERE(o->z)) continue; V3 p = v3(o->x, o->y, o->z); int far = e_seen(p, t == O_LIFT || t == O_BIG || t == O_KING || t == O_PORTAL || t == O_DOOR || t == O_GATE ? U(3.5) : U(1)); if (!far || far > U(130) || (far > U(100) && (t == O_FISH || t == O_BLUE))) continue; if (far < U(1.5) && far < g.dist - U(.6) && t != O_PORTAL && t != O_LIFT && t != O_CRUMB && t != O_DOOR && t != O_GATE) continue;
        Mtx w; const int id = 20;      // all that stands about has the cat's number: shadows keep off it
        switch (t) {
            case O_FISH: case O_POP: thing(X_fish, p.x, p.y + (sinq(frameno * 300 + i * 4000) >> 5), p.z, spin + i * 2000, 4700, id, 31, F_BRIGHT); break;
            case O_BLUE: m_yaw(&w, p, spin, 6800); fish_.m = mdl[X_fish]; lights(256); e_actor(&fish_, tblue, &w, id, 31, F_BRIGHT | F_CAST); if (stepd && !(rnd() & 15)) spark(P_STAR, p.x, p.y, p.z, 1, 1); break;
            case O_GOLD: if (!o->on) break; m_yaw(&w, v3(p.x, p.y + (sinq(frameno * 220) >> 4), p.z), spin, 9000); fish_.m = mdl[X_gold]; lights(256); e_actor(&fish_, mtx[X_gold], &w, 11, o->was ? 15 : 31, F_BRIGHT | F_SHINE | (o->was ? 0 : F_CAST)); if (stepd && !(rnd() & 7)) spark(P_STAR, p.x, p.y, p.z, 1, 0); if (!o->was) glow(8, p, 15000 + (sinq(frameno * 500) >> 1), 0xffd860, 15, 0), glow(9, v3(p.x, p.y + 300, p.z), 14000 + (sinq(frameno * 330) >> 1), 0xfff4c0, 17, frameno * 60); break;
            case O_BOX: thing(X_boxq, p.x, p.y, p.z, 0, 4500, id, 31, 0); break; case O_USED: { int u = o->tm ? sinq((8 - o->tm) * 2048) : 0; m_yaw(&w, v3(p.x, p.y + u / 2, p.z), 0, 4500 + u / 7); if (u) m_scale(&w, ONE - u / 12, ONE + u / 9, ONE - u / 12); lights(bright(p.x, p.y, p.z)); e_model(mdl[o->tm > 4 ? X_boxq : X_used], mtx[o->tm > 4 ? X_boxq : X_used], &w, id, 31, F_FOG | F_CAST); break; }
            case O_CRATE: thing(X_crate, p.x, p.y, p.z, 0, 4500, id, 31, 0); break;
            case O_SPRING: m_yaw(&w, p, 0, 5200); m_scale(&w, ONE, 7000, ONE); a_play(&spr_, o->tm > 0, 0); if (o->tm > 12) spr_.pos = 0; if (run) TICK(&spr_, 200); lights(bright(p.x, p.y, p.z)); e_actor(&spr_, mtx[X_spring], &w, id, 31, F_CAST); break;
            case O_LIFT: { e_poly(31, 5, F_FLAT | F_FOG); slab(p.x, p.y - U(.4), p.z, U(1.5), U(.4), U(1.5), twood, 0, 0xffffff); shadow(p.x, p.y - U(1), p.z, 5600, 20); break; }
            case O_CRUMB: { if (o->tm > 26 && o->y < o->hy - U(20)) break; int j = o->st ? (frameno & 2 ? 120 : -120) : 0; e_poly(31, 5, F_FLAT | F_FOG); slab(p.x + j, p.y - U(.4), p.z, U(1), U(.4), U(1), twood, 0, 0xf0a870); break; }
            case O_BELL: { int T = o->tm, j = T ? sinq(T * 5400) * T / 40 >> 5 : 0; m_euler(&w, v3(p.x + (T > 24 ? (T & 1 ? 90 : -90) : 0), p.y, p.z), 0, 0, j * 4, 6200); PLAY(&bell_, 0, 0); if (T || (frameno & 63) < 2) { if (run) TICK(&bell_, T ? 700 : 256); } if (T) for (int k = 0; k < 3; k++) { int q = (40 - T + k * 7) % 21; if (40 - T + k * 7 < 14 || T < 6) continue; glow(8, v3(p.x, p.y + U(1.05), p.z), U(1.1) + q * 620, 0xffe870, MAX(2, 26 - q * 5 / 4), 0); }      /* it swings hard, and its sound runs out in waves of light */ lights(bright(p.x, p.y, p.z)); e_actor(&bell_, mtx[X_bell], &w, id, 31, F_CAST); break; }
            case O_SIGN: thing(X_sign3, p.x, p.y, p.z, 0, ONE, id, 31, 0); break;
            case O_PORTAL: { int ok = golds_ >= need[o->a]; thing(ok ? X_carton3 : X_cartonc, p.x, p.y, p.z, 0, 8192, 7, 31, 0); if (ok && stepd && !(rnd() & 3)) spark(P_STAR, p.x, p.y + U(1), p.z, 1, rnd() & 1); break; }
            case O_DOOR: doorway(p, o->a); break; case O_GATE: if (o->a) doorway(p, !o->yaw); else fire(p, 0); break;
            case O_BED: thing(X_basket, p.x, p.y, p.z, 0, 7800, id, 31, 0); break;
            case O_TROPHY: { int n = 0, all = COURSE[o->a].ngold; for (int j = 0; j < 8; j++) n += goldbits[o->a] >> j & 1; e_poly(31, 5, F_FLAT); slab(p.x, p.y, p.z, 900, 700, 900, twood, 0, 0xffffff); if (n) thing(X_gold, p.x, p.y + U(.62), p.z, spin + i * 2600, n == all ? 5200 : 3600, 11, 31, 0); break; }
            case O_MILK: { int hop_ = o->on == 2 ? ABS(sinq(o->tm * 1800)) >> 3 : o->on == 1 ? U(.42) * (ONE - cosq(o->tm * 1700)) / ONE / 2 : 0; int rx = o->on == 1 ? o->tm * 1700 : 0, rz = o->on == 2 ? sinq(o->tm * 1800) >> 1 : 0, hh = 1860, up = mq(hh, MAX(ABS(cosq(rx)), ABS(cosq(rz)) * (rz != 0))) + mq(1100, MAX(ABS(sinq(rx)), ABS(sinq(rz)))); if (!o->on) up = hh; m_euler(&w, v3(p.x, p.y + hop_ + up, p.z), rx, o->on ? o->yaw : spin / 2, rz, 6000); { V3 q; m_place(&w, v3(0, -hh * 4096 / 6000, 0), &q); w.m[9] = q.x; w.m[10] = q.y; w.m[11] = q.z; } lights(bright(p.x, p.y, p.z)); e_model(mdl[X_milk], mtx[X_milk], &w, id, 31, F_FOG | F_CAST); if (o->on) big_ = 1, shadow(p.x, p.y, p.z, 1700, id), big_ = 0; break; } case O_TUNA: thing(X_tuna, p.x, p.y, p.z, spin / 2, 7600, id, 31, 0); break;
            case O_SPIKES: thing(X_spikes, p.x, p.y, p.z, 0, 5600, id, 31, 0); break; case O_CHEESE: thing(X_cheese, p.x, p.y, p.z, spin * 3, 6000, id, 31, 0); break;
            case O_KING: { if (g.kst == 6 && g.ktm > 71) break; if (g.kst == 6) { if (stepd) spark(P_STAR, p.x, p.y + U(2), p.z, 1, 0); } static const s16 AN_[9] = { 8, 1, 12, 7, 6, 5, 9, 2, 3 }; int an = AN_[g.kst], sp = 256; if (g.kst == 1) an = g.inv > 40 ? 10 : 1, sp = 330; if (g.kst == 2) sp = 420; if (g.kst == 8) sp = 400; if (g.kst == 7) an = o->hp == 7 ? 2 : o->hp == 8 ? 4 : 12, sp = 330; if (g.kst == 4 && g.ktm < 12) an = 11; if (g.kst == 3) sp = 400; if (g.kst == 0) sp = 128; PLAY(&king_, an, an == 11 ? 1 : 4); if (run) TICK(&king_, sp); int lie = g.kst == 6 && g.ktm < 72 ? CLAMP((king_.pos >> 8) - 56, 0, 24) : 0; big_ = 1; shadow(p.x - mq(sinq(o->yaw), U(.05) * lie), p.y, p.z - mq(cosq(o->yaw), U(.05) * lie), 7800, 20); big_ = 0; p.y -= U(.2) * lie / 24;      /* on his back he lies on the floor, and his shadow is below him */ m_yaw(&w, p, o->yaw, 4200);  if (g.kst == 6) { int j = g.ktm & 2 ? 260 : -260, q = ONE + g.ktm * 14; m_scale(&w, q + j, q - j, q + j); } if (g.kst == 5 && g.ktm < 12) { int q = (12 - g.ktm) * 150; m_scale(&w, ONE + q / 2, ONE - q, ONE + q / 2); } lights(bright(p.x, p.y, p.z)); e_light(0, -1720, -3277, -1761, 0xffc890); e_light(1, 1500, 2600, 1900, 0x483878); lit_ = -1; e_actor(&king_, mtx[X_king], &w, 20, 31, F_CAST); if (g.kst == 4 || g.kst == 6) e_part(king_.m, g.kst == 6 ? 1 : 2 + (g.ktm / 3 & 1)); if (g.kst == 4) for (int k = 0; k < 3; k++) sprite(0, v3(p.x + sinq(frameno * 500 + k * 10923), p.y + U(4.2), p.z + cosq(frameno * 500 + k * 10923)), 2400, 0xffe858, 31, 44, 0); break; }
            default: drawfoe(i, run, far);
        }
    }
}
static int fly_; static float fc_[5];      // for tests: a free eye
static int look(int near_) {
#ifdef LENSLOG
    printf("LENS %d %d %d %d %d %d\n", g.ex, g.ey, g.ez, g.cy, g.x, g.z);
#endif
    cam.yaw = g.cy; float dx = g.ex - g.tx, dz = g.ez - g.tz; cam.pitch = (int)lrintf(atan2f(g.ey - g.ty, sqrtf(dx * dx + dz * dz)) * 5215.189f); cam.eye = v3(g.ex, g.ey, g.ez); if (fly_) { cam.eye = v3(fc_[0] * 4096, fc_[1] * 4096, fc_[2] * 4096); cam.yaw = fc_[3] * 32768 / 360; cam.pitch = fc_[4] * 32768 / 360; } if (g.shake) cam.eye.y += (g.tick & 1 ? g.shake : -g.shake) * 40; cam.tanv = FX(.5f); cam.shiftx = cam.shifty = 0; cam.near = near_; cam.far = 260 * ONE; return cam.pitch; }
// one sun; it sinks in the evening, and the moon comes up on the other side, with stars that twinkle
static void heavens(int k) {
    int t = tod % 5700, sun = t < 3480 ? 3300 - t * 3 / 4 * (THEME == 2 ? 3 : 4) / 4 : t > 5220 ? (t - 5220) * 6 - 200 : -9999, moon = t > 3200 && t < 5500 ? MIN((t - 3200) * 5, (5500 - t) * 8) - 200 : -9999; if (sun > 3300) sun = 3300; if (moon > 3400) moon = 3400;
    if (k > 14) for (int j = 0; j < 70; j++) { int y = j * 7919 & 32767, e = 1500 + (j * 5077 & 6143), c = cosq(e); V3 p = v3(cam.eye.x + mulq(mulq(sinq(y), c), 90 * ONE), cam.eye.y + mulq(sinq(e), 90 * ONE), cam.eye.z + mulq(mulq(cosq(y), c), 90 * ONE)); if (!e_seen(p, ONE)) continue; e_poly(31, 0, F_ADD | F_BACK); int s = 2600 + (j % 4) * 1500 + (sinq(frameno * 200 + j * 3000) >> 2), q = j % 4 ? 8 : 9; e_bind(tfx); e_quad(p, s * (q == 9 ? 2 : 1), s * (q == 9 ? 2 : 1), q % 4 * 16, q / 4 * 16, q % 4 * 16 + 16, q / 4 * 16 + 16, 0, 0xf4f8ff, (k - 14) * 31 / 18, 61); }
    for (int j = 0; j < 2; j++) { int e = j ? moon : sun, y = j ? 26000 : 13500, w = j ? 13 * ONE : 24 * ONE; if (e < -900) continue; V3 p = v3(cam.eye.x + mulq(mulq(sinq(y), cosq(e)), 90 * ONE), cam.eye.y + mulq(sinq(e), 90 * ONE), cam.eye.z + mulq(mulq(cosq(y), cosq(e)), 90 * ONE)); if (!e_seen(p, w)) continue; e_poly(31, 0, F_BACK); e_bind(tbody + j); e_quad(p, w, w, 0, 0, 64, 64, 0, 0xffffff, 31, 60); }
    e_poly(31, 0, F_FLAT);
}
// the sky: a dome round the eye. its picture shows half a turn, the horizon is a little below its middle
static void sky_(int t, const Mtx *m, float turn_, int fl) {
    enum { N = 36, R = 9 }; static int dome = -1; if (dome < 0) {
        static const float EL[R] = { -80, -28, -14, 0, 12, 26, 42, 62, 88 }; static Wv v[R * (N + 1)]; static u16 ix[(R - 1) * N * 6]; int n = 0;
        for (int j = 0; j < R; j++) { float e = EL[j] * .0174533f, c = cosf(e) * 100, t = CLAMP(1 - (.703f - EL[j] / 90), .006f, .994f); for (int i = 0; i <= N; i++) { float a = i * 6.2831853f / N; v[j * (N + 1) + i] = (Wv){ sinf(a) * c, sinf(e) * 100, -cosf(a) * c, i * 2.f / N, t, 0, 0, ~0u }; } }
        for (int j = 0; j + 1 < R; j++) for (int i = 0; i < N; i++) { int a = j * (N + 1) + i, b = a + N + 1; u16 q[6] = { a, a + 1, b + 1, a, b + 1, b }; memcpy(ix + n, q, sizeof q); n += 6; } dome = e_mesh(v, R * (N + 1), ix, n); }
    e_scroll(turn_, 0, 0, 0); e_ground(dome, 0, (9 - 1) * 36 * 6, t, -1, m, fl); e_scroll(0, 0, 0, 0);
}
// what lies beyond the hedges: meadows or snow that melt into the painted hills, with trees and houses standing about
static void land_(int nk) {
    if (THEME != 1 && THEME != 5) return; enum { N = 28, R = 6 }; static const float RD[R] = { 0, 45, 75, 105, 140, 190 }; static const u8 AL[R] = { 255, 255, 235, 150, 60, 0 }; Mtx m; float cx = (W->lim[0] + W->lim[2]) / 8192.f, cz = (W->lim[1] + W->lim[3]) / 8192.f, y = -.06f, sc = THEME == 5 ? .085f : .25f; m_yaw(&m, v3(0, 0, 0), 0, ONE); u32 c = (night_ & 0xff00) | (night_ & 255) << 16 | (night_ >> 16 & 255); int gnd = -1; for (int i = 0; i < COURSE[g_n].nmat; i++) if (!strcmp(MATS[COURSE[g_n].mat[i]], THEME == 5 ? "m_snow.tx" : "m_grass.tx")) gnd = mat_[i]; if (gnd < 0 || cam.eye.y < 0) return;
    if (THEME == 5) { u32 q = 0; for (int i = 0; i < 24; i += 8) q |= ((c >> i & 255) * 238 >> 8) << i; c = q; }
    e_world(&m); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); e_bind(gnd); GFX_BEGIN = GL_QUADS; for (int j = 0; j + 1 < R; j++) for (int i = 0; i < N; i++) { float a = i * 6.2831853f / N, b = (i + 1) * 6.2831853f / N, r = RD[j], s = RD[j + 1]; u32 p = (u32)AL[j] << 24 | c, q = (u32)AL[j + 1] << 24 | c; float P[4][2] = { { cx + sinf(a) * r, cz + cosf(a) * r }, { cx + sinf(b) * r, cz + cosf(b) * r }, { cx + sinf(b) * s, cz + cosf(b) * s }, { cx + sinf(a) * s, cz + cosf(a) * s } }; for (int k = 0; k < 4; k++) e_vtxf(P[k][0], y, P[k][1], P[k][0] * sc, P[k][1] * sc, k < 2 ? p : q); }
    e_bind(tfx); GFX_BEGIN = GL_QUADS; for (int i = 0; i < nfar; i++) { float w = fars[i].r * 1.5f, x = fars[i].x + fars[i].r * .55f, z = fars[i].z + fars[i].r * .75f, k = .118f; u32 q = (u32)(fars[i].m ? 90 : 120) - nk * 2; q = q << 24 | 0x281008; for (int j = 0; j < 4; j++) { float u = j == 1 || j == 2 ? 1 : -1, v = j > 1 ? 1 : -1; e_vtxf(x + u * w, y, z + v * w, .375f + u * k, .625f + v * k, q); } } e_poly(31, 0, F_FLAT);
}
static void townhouse(int i, int nk) {      // a house of the town around: four walls full of windows and a tiled roof
    static const u32 C[6] = { 0xffffff, 0xc8e8ff, 0xffe8d0, 0xd0d8ff, 0xd8ffe0, 0xe8d0ff }; float x = fars[i].x, z = fars[i].z, a = fars[i].r, b = 6, y1 = fars[i].yaw, y0 = y1 - 15; if (fars[i].s) { float t = a; a = b; b = t; } if (!e_seen(v3(FX(x), FX(y1 - 6), FX(z)), U(15))) return; int win = -1, tile = -1; for (int k = 0; k < COURSE[g_n].nmat; k++) { const char *s = MATS[COURSE[g_n].mat[k]]; if (!strcmp(s, "m_winv.tx")) win = k; if (!strcmp(s, "m_roofr.tx")) tile = mat_[k]; } if (win < 0) return;
    int bright = nk > 10 && lit__[win] > 0; float k = 1 / 3.f; e_poly(31, 0, F_FLAT | F_TWO | F_FOG | (bright ? F_BRIGHT : 0)); e_bind(bright ? lit__[win] : mat_[win]); GFX_BEGIN = GL_QUADS; const float P[5][2] = { { -a, b }, { a, b }, { a, -b }, { -a, -b }, { -a, b } }; for (int j = 0; j < 4; j++) { static const u8 S[4] = { 178, 200, 255, 255 }; u32 c = 0xff000000; for (int q = 0; q < 24; q += 8) c |= ((C[fars[i].m] >> q & 255) * S[j] >> 8) << q; float l = (j & 1 ? b : a) * 2; e_vtxf(x + P[j][0], y1, z + P[j][1], 0, 0, c); e_vtxf(x + P[j + 1][0], y1, z + P[j + 1][1], l * k, 0, c); e_vtxf(x + P[j + 1][0], y0, z + P[j + 1][1], l * k, 15 * k, c); e_vtxf(x + P[j][0], y0, z + P[j][1], 0, 15 * k, c); }
    e_poly(31, 0, F_FLAT | F_TWO | F_FOG); e_bind(tile); GFX_BEGIN = GL_QUADS; float e = .5f, h = MIN(a, b) * .62f, A = a + e, B = b + e, yy = y1 - .1f; int al = a > b; for (int j = 0; j < 2; j++) { float s = j ? 1 : -1, L = al ? A : B, W_ = al ? B : A; u32 c = j ? 0xffb8b0d0 : 0xffffffff; for (int q = 0; q < 4; q++) { float u = q == 1 || q == 2 ? L : -L, v = q > 1 ? W_ * s : 0, Y = q > 1 ? yy : yy + h; e_vtxf(x + (al ? u : v), Y, z + (al ? v : u), u * .25f, (q > 1 ? W_ * 1.2f : 0) * .25f, c); } }
    e_bind(mat_[win]); GFX_BEGIN = GL_TRIANGLES; for (int j = 0; j < 2; j++) { float s = j ? 1 : -1; u32 c = j ? 0xffc0b0d0 : 0xfff0f0f0; if (al) e_vtxf(x + a * s, y1, z - b, .02f, .97f, c), e_vtxf(x + a * s, y1, z + b, .06f, .97f, c), e_vtxf(x + a * s, y1 + h * .95f, z, .04f, .93f, c); else e_vtxf(x - a, y1, z + b * s, .02f, .97f, c), e_vtxf(x + a, y1, z + b * s, .06f, .97f, c), e_vtxf(x, y1 + h * .95f, z + b * s, .04f, .93f, c); }
}
static void farthings(void) { if (THEME == 2) { Mtx w; m_yaw(&w, v3(0, 0, 0), 0, ONE); e_world(&w); int nk = nightk(); for (int i = 0; i < nfar; i++) townhouse(i, nk); e_poly(31, 0, F_FLAT); return; } for (int i = 0; i < nfar; i++) { int k = SCN[THEME][fars[i].m]; const Model *o = mdl[k]; if (!o) continue; V3 p = v3(FX(fars[i].x), 0, FX(fars[i].z)); if (!e_seen(v3(p.x, p.y + mq(o->radius, fars[i].s) / 2, p.z), mq(o->radius, fars[i].s))) continue; lights(256); Mtx w; m_yaw(&w, p, fars[i].yaw, fars[i].s); e_model(o, mtx[k], &w, 20, 31, F_FOG); } }
#ifdef MODERN
// ---- what lies round the course, as far as the eye reaches: real hills, woods, villages and islands (tools/far3.py)
#include "belt.h"
static struct { Mesh *m; int gnd, mesh, c, light, mat[16], lit[16]; const Model *o[NSO]; int tx[NSO]; } belt = { .mesh = -1, .c = -1 };
static void belt_free(void) { e_meshfree(belt.mesh); free(belt.m); belt.m = 0; belt.mesh = belt.c = -1; for (int i = 0; i < NSO; i++) if (belt.o[i]) e_mdlfree(belt.o[i]), belt.o[i] = 0; }
static void belt_load(int c) {
    char b[32]; if (!BELT[c].nm) return; int z = 0; snprintf(b, sizeof b, "s%d.bin", c); u8 *d = e_file(b, &z); if (!d) return; const int *h = (int *)d; belt.m = malloc(h[0]); memcpy(belt.m, d + 16, h[0]); free(d); const Mesh *m = belt.m; belt.mesh = e_mesh(corners(m), m->nv, index_(m), m->ni); snprintf(b, sizeof b, "s%d_0.tx", c); belt.light = e_tex(b, 0);
    for (int i = 0; i < BELT[c].nm; i++) { const char *n = SM[BELT[c].m[i]]; belt.mat[i] = e_tex(n, 3); belt.lit[i] = -1; if (!strncmp(n, "m_win", 5)) { snprintf(b, sizeof b, "%.*sn.tx", (int)strlen(n) - 3, n); belt.lit[i] = e_tex(b, 3); } }
    for (int i = 0; i < BELT[c].ni; i++) { int k = BELT[c].i[i].m; if (belt.o[k]) continue; snprintf(b, sizeof b, "%s.mdl", SO[k]); belt.o[k] = e_mdl(b); snprintf(b, sizeof b, "%s.tx", SO[k]); belt.tx[k] = e_tex(b, 0); } belt.c = c;
#ifdef DELUXE
    { static int li[400][3]; int n = 0; const Lst *l = lists(belt.m); for (int i = 0; i < m->nl && n < 400; i++) { const char *s = SM[BELT[c].m[l[i].mat]]; if (!strcmp(s, "m_grass.tx") || !strcmp(s, "m_top1.tx")) li[n][0] = l[i].at, li[n][1] = l[i].n, li[n++][2] = 0, belt.gnd = belt.mat[l[i].mat]; } float o = 34, x[4] = { W->lim[0] / 4096.f - o, W->lim[1] / 4096.f - o, W->lim[2] / 4096.f + o, W->lim[3] / 4096.f + o }; e_sowmesh(1, corners(m), index_(m), (const int (*)[3])li, n, 1.6f, x); if (!n) belt.gnd = -1; }
#endif
   
}
static void belt_draw(void) {
    if (belt.c < 0 || belt.c != g_n || shaft_) return; int c = belt.c, nk = nightk(); Mtx m; m_yaw(&m, v3(0, 0, 0), 0, ONE); static const u32 AIR[6][2] = { { 0 }, { 0xa4ccf4, 0x1a2c60 }, { 0xf0b894, 0x282658 }, { 0xa4d4f6, 0x16305e }, { 0 }, { 0xb4d0f4, 0x22386c } }; e_fog(mix8(AIR[THEME][0], AIR[THEME][1], nk), (THEME == 2 ? 46 : 34) * ONE, (THEME == 2 ? 240 : 210) * ONE, THEME == 2 ? 54 : 66); lights(256);
    for (int i = 0; i < belt.m->np; i++) { const Piece *p = belt.m->p + i; if (!e_seen(v3(p->x, p->y, p->z), p->r)) continue; const Lst *l = lists(belt.m) + p->first; for (int j = 0; j < p->n; j++, l++) { int li = nk > 10 ? belt.lit[l->mat] : -1, fl = F_FLAT | F_FOG | F_CATCH | (li >= 0 ? F_BRIGHT : 0); e_poly(31, 1, fl); e_ground(belt.mesh, l->at, l->n, li >= 0 ? li : belt.mat[l->mat], l->page < 3 ? belt.light : -1, &m, fl); } }
    float ed = e_detail; for (int i = 0; i < BELT[c].ni; i++) { const Sit *q = BELT[c].i + i; const Model *o = belt.o[q->m]; if (!o) continue; V3 p = v3(FX(q->x), FX(q->y), FX(q->z)); int r = mq(o->radius, FX(q->s)), z = e_seen(v3(p.x, p.y + r / 3, p.z), r); if (!z) continue; Mtx w; m_yaw(&w, p, (int)(q->yaw * 91.02f), FX(q->s)); w.m[3] += mulq(FX(q->s), (sinq(frameno * 120 + i * 5000) + sinq(frameno * 67 + i * 2900) / 2) / 60); e_detail = ed * (z > U(60) ? .2f : z > U(34) ? .36f : .6f); e_model(o, belt.tx[q->m], &w, 20, 31, F_FOG); } e_detail = ed;
    for (int i = 0; i < BELT[c].ns; i++) { const Sp *q = BELT[c].s + i; V3 p = v3(FX(q->x), FX(q->y), FX(q->z)); if (e_seen(v3(p.x, p.y + U(2), p.z), U(4))) for (int j = 0; j < 6; j++) { float l = fmodf(frameno * .0045f + j / 6.f + i * .37f, 1); sprite(1, v3(p.x + FX(l * l * 2.6f + .25f * sinf(l * 9 + j)), p.y + FX(l * 4.5f), p.z), FX(.7f + l * 1.9f), nk > 16 ? 0x7880a8 : 0xf4f0f8, (int)(MIN(1.f, l * 6) * (1 - l) * 13), 43 + (j & 1), l * 40); } }
}
#endif
#ifdef DELUXE
#include "air.h"
#endif
static void sky(void) {
#ifdef DELUXE
    return;
#endif
    Mtx m; m_yaw(&m, cam.eye, 0, ONE); int k = nightk(), fl = F_BACK | F_FLAT | F_TWO; e_poly(31, 0, fl); if (k < 32) sky_(tsky, &m, 0, fl); if (k > 0) e_poly(MIN(31, k), 0, fl), sky_(tskyn, &m, 0, fl); heavens(k);
#ifdef MODERN
    if (belt.c == g_n) return;
#endif
    land_(k); }
// a torch: the stick in its ring of iron, a flame of four tongues with a white heart, a ball of warm light round it, and sparks that fly up
static void torch(const Prop *q, int i) {
    V3 p0 = v3(q->x, q->y + U(.40), q->z); int z = e_seen(p0, U(4)); if (!z) return; int sy = sinq(q->yaw), cy = cosq(q->yaw), al = z < U(3) ? MAX(0, (z - U(1)) >> 9) : 16, fl = (sinq(frameno * 900 + i * 7000) >> 4) + (sinq(frameno * 1570 + i * 3000) >> 5);
    if (z < U(80)) { blit = 330; cast_ = 0; thing(X_torch3, q->x - (sy * 27 >> 6), q->y - U(.80), q->z - (cy * 27 >> 6), q->yaw, ONE, 20, 31, 0); cast_ = F_CAST; blit = -1; }
    if (z < U(70)) glow(8, nearer(p0, U(1.0)), U(6.2) + fl * 3, 0xff7a20, 13 * al >> 4, 0); glow(8, nearer(p0, U(.7)), U(2.9) + fl * 2, 0xffb040, 27 * al >> 4, 0);
    for (int j = 0; j < 4; j++) { static const u32 K[4] = { 0xff6a18, 0xffa01c, 0xffd840, 0xfffce0 }; static const s16 H[4] = { 5000, 4000, 2950, 1900 }; int h = H[j] + (sinq(frameno * 1100 + i * 6000 + j * 9000) >> 3) * (4 - j) / 4, c = 13 + (frameno / 3 + j + i) % 3; V3 p = nearer(v3(q->x + (sinq(frameno * 700 + j * 8000 + i * 3000) >> 6), q->y + h / 2 - U(.10), q->z), 60 + j * 90); if (z < U(.9)) return; e_bind(tfx); e_poly(31, 0, F_FLAT | F_BRIGHT); e_quad(p, h * 5 / 8, h, c % 4 * 16, c / 4 * 16, c % 4 * 16 + 16, c / 4 * 16 + 16, 0, K[j], 31, 20); }
    glow(8, nearer(v3(q->x, q->y + U(.32), q->z), U(.35)), U(1.25) + fl, 0xffe890, 25 * al >> 4, 0);
    if (z < U(34)) for (int j = 0; j < 4; j++) { int l = (frameno * 2 + j * 37 + i * 29) % 128; glow(8, v3(q->x + (sinq(l * 300 + j * 9000 + i * 5000) >> 4), q->y + U(.6) + l * 52, q->z + (cosq(l * 260 + j * 7000) >> 4)), 460 - l * 2, 0xffc850, MIN(30, 128 - l), 0); }
}
static void drawworld(int run) {
#ifdef BOXCHECK
    return;
#endif
    if (THEME == 5) { shaft_ = g.z < -U(44); inside_ = shaft_; } int nk = nightk(); night_ = nk ? mix8(0xffffff, THEME == 2 ? 0x6860a8 : THEME == 5 ? 0x7484c4 : 0x5c70b0, nk) : 0xffffff;
#ifdef MODERN
    e_lift = .45f;      /* the night falls on the fish as well */
#endif
    e_tint(night_); u32 fogc_ = shaft_ ? 0x1c4c9c : crs == 7 ? 0x2c1a30 : mix8(FOG[THEME], FOGN[THEME], nk);
    look(500); if (!fly_ && cam.eye.y > roofy - U(.45)) cam.eye.y = roofy - U(.45); if (shaft_) cam.far = 240 * ONE; int wet = cam.eye.y < W->water - 200; e_begin(); lit_ = -1; e_gloss(.34f); suns(nk); if (wet) e_fog(crs == 7 ? 0x489010 : THEME == 4 ? 0x187050 : mix8(0x2070d0, 0x0c2050, nk), 1 * ONE, 30 * ONE, 104); else if (THEME == 0) e_fog(0, 0, 0, 0); else if (shaft_) e_fog(fogc_, 12 * ONE, 74 * ONE, 92);      /* the slide shines, and the walls sink into deep blue */ else e_fog(fogc_, (crs == 7 ? 34 : THEME == 4 ? 20 : 40) * ONE, (THEME == 4 ? 90 : 190) * ONE, THEME == 4 ? 104 : 74);
#ifdef MODERN
    { static const float DAY[6] = { 1.22f, 1.38f, 1.12f, 1.36f, 1.12f, 1.14f }; float n = nk / 32.f, d = shaft_ ? 1.08f : crs == 7 ? 1.12f : THEME == 4 ? .96f : inside_ ? 1.22f : DAY[THEME]; e_exp = d + (1 - d) * n; e_sat = (THEME == 2 || (inside_ && THEME == 0) ? .96f : 1.10f) - .04f * n; e_con = THEME == 4 ? .22f : crs == 7 ? .20f : inside_ ? .12f : .10f * n;      // by day the eye sees a bright, sunny place
      float along = ((cam.eye.x >> 4) * -1761.f + (cam.eye.z >> 4) * 1720.f) / (256.f * 2462) * .05f; static const u32 SUN[6] = { 0, 0xfff0c0, 0xffc484, 0xfff2d0, 0, 0xfff6e4 }; static const u32 RAY[6] = { 0, 0xffdc88, 0xffb060, 0xffe0a0, 0, 0xffe8c0 }; (void)SUN; (void)RAY;
      if (wet && crs != 7) e_rays(.5f + sinq(-cam.yaw) / 9000.f, 1.35f, .30f - .18f * n, mix8(0xb0f4ff, 0x6090e0, nk), 0, 2.f, along * 3); }
#endif
#ifdef DELUXE
    weather(nk, wet, run);
#endif
    if (!inside_ && !wet) sky(); Mtx m; u32 fk_ = fogc_; (void)fk_;
#ifdef MODERN
    if (!inside_ && !wet && belt.c == g_n) { belt_draw(); e_fog(fogc_, 40 * ONE, 190 * ONE, 60); e_poly(31, 0, F_FLAT); }
#endif
 m_yaw(&m, v3(0, 0, 0), 0, ONE); int mist = 0;
#ifdef MODERN
    lights(256);
#define MISTY (belt.c != g_n)      /* there are real streets down there */
#else
#define MISTY 1
#endif
    for (int pass = 0; pass < 1 + mist; pass++) for (int i = 0; i < gm->np; i++) { const Piece *p = gm->p + i; if (ELSEWHERE(p->z) || !e_seen(v3(p->x, p->y, p->z), p->r)) continue; const Lst *l = lists(gm) + p->first; for (int j = 0; j < p->n; j++, l++) { int fog = COURSE[g_n].mat[l->mat] == MIST; if (fog != pass) { mist = MISTY; continue; } e_poly(fog ? 30 : 31, 1, F_FLAT); e_ground(gmesh, l->at, l->n, nk > 10 && lit__[l->mat] > 0 ? lit__[l->mat] : mat_[l->mat], l->page < 3 ? tlight[l->page] : -1, &m, F_FLAT | (fog ? 0 : F_FOG | F_CATCH) | (nk > 10 && lit__[l->mat] ? F_BRIGHT : 0)); } }
#ifdef DELUXE
    lawns();
#elif defined(MODERN)
    if (ttuft >= 0) for (int i = 0; i < nbeds; i++) { const Bed *b = beds + i; float X = (b->x - cam.eye.x) / 4096.f, Y = (b->y - cam.eye.y) / 4096.f, Z = (b->z - cam.eye.z) / 4096.f, R = 30 + b->r / 4096.f; if (X * X + Y * Y + Z * Z > R * R || !e_seen(v3(b->x, b->y, b->z), b->r)) continue; for (u32 a = b->first, e = a + b->n; a < e; ) { u32 k = a / PERM, q = MIN(e, (k + 1) * PERM) - a; e_poly(31, 1, F_FLAT); if (bmesh[k]) e_ground(bmesh[k] - 1, (a - k * PERM) * 6, q * 6, ttuft, tlight[b->page], &m, F_FLAT | F_FOG | F_CATCH | F_TWO); a += q; } }
#endif
    e_poly(31, 0, F_FLAT); 
#ifdef MODERN
    if (THEME == 4) catk = 130, lit_ = -1; drawcat(run); catk = 256; lit_ = -1; slash();
#else
    drawcat(run); slash();
#endif
    drawthings(run);
    if (g.act == A_WIN) { float t = MIN(g.tm - 1 + al_, 12); V3 p = v3(g.x, g.y + U(1.02) + t * U(.085) + (sinq(frameno * 300) >> 5), g.z); Mtx w; m_yaw(&w, p, frameno * 330, 5200); fish_.m = mdl[X_gold]; lights(256); e_actor(&fish_, mtx[X_gold], &w, 11, 31, F_BRIGHT | F_SHINE | F_CAST); glow(8, p, 9000 + (sinq(frameno * 500) >> 2), 0xffd860, 16, 0); glow(9, p, 9000, 0xfff4c0, 18, frameno * 60); }      // he holds it up over his head
    // scenery: everything that can be seen, always
    still_ = 1; if (!inside_ && !wet
#ifdef MODERN
        && belt.c != g_n
#endif
        ) farthings(); still_ = 0;
    float ed_ = e_detail;
#ifndef MODERN
    e_detail *= .62f;
#endif
    still_ = 1; int lampm = THEME == 5 ? 5 : THEME == 1 ? 4 : THEME == 3 ? 10 : -1;
    for (int i = 0; i < W->nprop; i++) {
        const Prop *q = PR + i; if (ELSEWHERE(q->z)) continue;
        if (q->m == 100) { int z = e_seen(v3(q->x, q->y + U(2), q->z), U(4)); if (z && z < U(110)) for (int j = 0; j < 5; j++) { int l = (frameno + j * 26 + i * 13) & 127; sprite(1, v3(q->x + (sinq(l * 160 + j * 5000) >> 4) + l * 14, q->y + l * 90, q->z), mulq(2600 + l * 40, q->s), nk > 16 ? 0x8890b8 : 0xf4eef8, MIN(16, (127 - l) / 5), 43 + (j & 1), l * 40); } continue; }      // smoke from a chimney
        if (q->m == 102) { if (e_seen(v3(q->x, q->y + U(1), q->z), U(3))) fire(v3(q->x, q->y, q->z), 1); continue; } if (q->m == 101) { torch(q, i); continue; }
        int k = SCN[THEME][q->m]; const Model *o = mdl[k]; if (!o) continue;
#ifdef MODERN
        if (k == X_tree && q->s > 4 * ONE && bigtree) o = bigtree;
#endif
        int r = mq(o->radius, q->s), z = e_seen(v3(q->x, q->y + r / 3, q->z), r); if (!z) continue; if (r * 200 < z && z > U(60)) continue;
        int dx = q->x - cam.eye.x, dz = q->z - cam.eye.z; if (z < g.dist - U(.7) && hyp(dx, dz) < (q->big & 1 ? U(3.3) : U(1.5)) && q->y < cam.eye.y) continue;      // the lens stands in it
        Mtx w; m_yaw(&w, v3(q->x, q->y, q->z), q->yaw, q->s); lights(q->big >> 8); e_model(o, mtx[k], &w, 20, 31, F_FOG);
        if (q->m == lampm && nk > 4 && z < U(80)) { V3 l = v3(q->x, q->y + mulq(U(2.85), q->s), q->z), f = nearer(l, U(.6)); glow(8, f, mulq(U(5.2), q->s), 0xffb858, 15 * nk / 32, 0); glow(8, f, mulq(U(1.7), q->s), 0xffe0a0, 27 * nk / 32, 0);      // the lamp shines at night, and there is light on the ground below it
            if (z < U(40)) { e_poly(31, 0, F_FLAT | F_TWO | F_DECAL | F_ADD); e_bind(tfx); Mtx m2; m_yaw(&m2, v3(q->x, q->y, q->z), 0, ONE); e_world(&m2); shr = U(3.2); shc = (u32)(100 * nk / 32) << 24 | 0x58b0ff; drape(q->x, q->y, q->z, shr, poolpoly); e_poly(31, 0, F_FLAT); } }
    }
    still_ = 0; e_detail = ed_;
    if (THEME == 2 && MISTY) { e_bind(-1); for (int i = 0; i < 5; i++) { m_yaw(&m, v3(cam.eye.x, -U(4.4) - i * U(1.9) + (sinq(frameno * 60 + i * 9000) >> 5), cam.eye.z), 0, 8 * ONE); if (cam.eye.y < m.m[10] + U(.5)) continue; e_poly(5 + i * 4, 34 + i, F_FLAT | F_TWO | F_NOZ); e_bind(-1); e_world(&m); GFX_COLOR = COL5(fogc_); GFX_BEGIN = GL_QUADS; int w = U(24); e_vtx(-w, 0, w); e_vtx(w, 0, w); e_vtx(w, 0, -w); e_vtx(-w, 0, -w); }      // a sea of fog lies between the houses, thicker the deeper one looks
        e_poly(31, 0, F_FLAT); for (int i = 0; i < 16; i++) { int a = i * 5077 & 32767, X = ((i * 9241 & 1023) - 512) * U(.11) + (sinq(frameno * 5 + a) * 5), Z = ((i * 6007 & 1023) - 512) * U(.11) + (cosq(frameno * 4 + a) * 5), y = -U(5.2) - (i % 4) * U(1.4); if (cam.eye.y > y + U(3)) sprite(1, v3(X, y, Z), U(13) + (i % 5) * U(2), mix8(0xffd8d0, 0x584878, nk), 7, 44, a); } e_poly(31, 0, F_FLAT); }      // and banks of it drift by
    // water: two pictures that slide over each other
#ifdef MODERN
    if (wm_) { int goo = crs == 7; if (goo) e_scroll(0, 0, 0, -200); else lights(256); m_yaw(&m, v3(0, W->water + (sinq(frameno * 90) >> 7), 0), 0, ONE); for (int i = 0; i < wm_->np; i++) { const Piece *p = wm_->p + i; if (!e_seen(v3(p->x, p->y, p->z), p->r)) continue; const Lst *l = lists(wm_) + p->first; e_poly(30, 0, F_FLAT); e_ground(wmesh, l->at, l->n, -1, -1, &m, F_FLAT | F_TWO | F_FOG | F_CATCH | F_WAVE | F_NOZ); } e_scroll(0, 0, 0, 0); }
#else
    if (wm_) { float t = frameno * (crs == 7 ? .0004f : .0011f); e_scroll(t, t * .6f, -t * .7f, t * .45f); e_poly(30, 0, F_FLAT); m_yaw(&m, v3(0, W->water + (sinq(frameno * 90) >> 6), 0), 0, ONE); for (int i = 0; i < wm_->np; i++) { const Piece *p = wm_->p + i; if (!e_seen(v3(p->x, p->y, p->z), p->r)) continue; const Lst *l = lists(wm_) + p->first; if (crs == 7) e_poly(31, 0, F_FLAT); e_ground(wmesh, l->at, l->n, twater, crs == 7 ? -1 : twater, &m, F_FLAT | F_TWO | F_FOG | F_WAVE | (crs == 7 ? F_BRIGHT : F_NOZ)); } e_scroll(0, 0, 0, 0); }
#endif
    if (crs == 7 && !wet) for (int i = 0; i < 18; i++) { int t = (frameno + i * 37) % 150, n = (frameno + i * 37) / 150 * 7 + i * 13, a = n * 5077 & 32767, r = U(15.6) + (n * 977 & 8191) * 3; V3 p = v3(mulq(sinq(a), r), W->water, i & 1 ? mulq(cosq(a), r) : U(12) + (n * 3331 & 32767) * 3); if (t > 104 || ABS(p.x) > U(23) || (ABS(p.x) < U(6) && p.z > U(12))) continue; int w = t < 90 ? 900 + t * 38 : 4300 + (t - 90) * 160; p.y += t < 90 ? w / 3 : U(.5); sprite(t < 90 ? 6 : 10, p, w, t < 90 ? 0xc8ff50 : 0xe8ffa0, t < 90 ? 31 : 28 - (t - 90) * 2, 44, 0); }      // bubbles swell in the goo, and burst
    // sparks
    e_poly(31, 0, F_FLAT);

    static const u32 SH[6] = { 0xd88840, 0xd88840, 0xe06848, 0xd88840, 0x9088c0, 0xa0e0ff };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) { int L = b->life, k = b->max, al = L < 4 ? L * 8 - 1 : 31; V3 p = v3(b->x - b->vx * (1 - al_), b->y - b->vy * (1 - al_), b->z - b->vz * (1 - al_));
        switch (b->t) { case P_DUST: sprite(1, p, 1200 + (k - L) * 260, 0xffffff, MIN(al, 20), 43, 0); break; case P_BLAST: { int q = k - L, id = 49 + (q & 3), r = (b - bit) * 5000; if (q > 8) { sprite(12, p, 3600 + q * 170, q > 11 ? 0x8c8494 : 0xb87860, MIN(28, L * 6), id, r); break; } V3 e = v3((cam.eye.x - p.x) >> 5, (cam.eye.y - p.y) >> 5, (cam.eye.z - p.z) >> 5), p1 = v3(p.x + e.x, p.y + e.y, p.z + e.z), p2 = v3(p1.x + e.x, p1.y + e.y, p1.z + e.z); int w = 2400 + q * 560;
            sprite(11, p, w, q < 6 ? 0xff7820 : 0xd84820, 31, id, r); sprite(11, p1, w * (12 - q) / 15, 0xffc830, 31, id, r + 1800); if (q < 6) sprite(11, p2, w * (8 - q) / 16, 0xffffe0, 31, id, r); break; } case P_STAR: sprite(0, p, 500 + MIN(L, k - L) * 190, b->col ? 0x70d0ff : 0xffe858, 31, 44, L * 1500); glow(8, p, 1200 + MIN(L, k - L) * 380, b->col ? 0x3080ff : 0xff9820, 12, 0); break; case P_SHARD: sprite(2, p, 2000, SH[THEME], 31, 45, L * 2700); break; case P_DROP: sprite(3, p, 1700, g_n == 7 ? 0x80f040 : 0xa0d8ff, 31, 46, 0); break; case P_BUB: sprite(6, p, 700 + (k - L) * 24, 0xe8f8ff, MIN(al, 24), 46, 0); break; case P_ZED: sprite(4, p, 1500 + (k - L) * 40, 0xffffff, al, 47, 0); break;
            case P_RING: { Mtx m; m_yaw(&m, v3(p.x, p.y + 100, p.z), 0, ONE); e_poly(L * 2 + 4, 48, F_FLAT | F_TWO); e_bind(tfx); e_world(&m); GFX_COLOR = 0x7fff; GFX_BEGIN = GL_QUADS; int w = U(.6) + (k - L) * (b->col == 3 ? 800 : b->col ? 1500 : 700); corner(32, 48, -w, 0, w); corner(48, 48, w, 0, w); corner(48, 32, w, 0, -w); corner(32, 32, -w, 0, -w); } } }
}
// ------------------------------------------------------------------ what lies over the picture
static float signy; static int signm = -1;
static void signcard(void) {      // what a sign, a box or a door says: a card that slides in from above
    int m = g.msgt && g.act != A_WIN && g.act != A_DEAD && g.act != A_ENTER ? g.msg : -1; if (m > 0) signm = m; 
#ifdef BOXCHECK
    { static int q; do q = (q + 1) % 105; while (!(q > 0 && q <= (int)(sizeof SIGNS / sizeof *SIGNS)) && !(q > 40 && q < 49) && !(q > 50 && q < 58) && q < 100); if (g.act != A_WIN) m = signm = q, signy = 1; }
#endif
    float to = m > 0 ? 1 : 0; signy += (to - signy) * (1 - powf(.80f, e_rate)); if (signy < .02f || signm < 0) return; m = signm; char b[80], c[80] = ""; const char *s = b; u32 col = 0x283880; b[0] = 0;
    if (m < 40) s = SIGNS[m - 1]; else if (m == 101) s = "PAW: DIVE DOWN\nJUMP: UP AND OUT\nBLUE: SINK"; else if (m == 102) s = "HOME! WALK IN."; else if (m == 103) s = "OUT INTO THE YARD."; else if (m == 104) s = "YOUR BASKET. A LITTLE REST HEALS ALL YOUR HEARTS."; else if (m == 100) s = "DING! THE CLOCK IS RUNNING. FIND THE GOLDEN FISH!", col = 0xc82030;
    else { int k = m % 10, n = 0; if (m < 50) { for (int j = 0; j < 8; j++) n += goldbits[k] >> j & 1; snprintf(c, sizeof c, "%s", COURSE[k].name); snprintf(b, sizeof b, "GOLDEN FISH: %d OF %d. JUMP INTO THE BOX!", n, COURSE[k].ngold); } else snprintf(b, sizeof b, "THIS BOX OPENS WITH %d GOLDEN FISH. YOU HAVE %d.", need[k], golds_), col = 0xc82030; }
#ifdef BOXCHECK
    m = 0;
#endif
    s = keyed(s);
    float z = 9.5f, w = MIN(ui_w - 110, 216), h = lines(w, s, z) * z * 1.64f + 12 + (*c ? 17 : 0), x = ui_w / 2, y = 30 - (1 - signy) * (h + 40); hud_plate(x - w / 2 - 9, y + 2, w + 18, h, 9, 0x101838, 90); hud_plate(x - w / 2 - 9, y, w + 18, h, 9, 0xe08828, 255); hud_plate(x - w / 2 - 7, y + 2, w + 14, h - 4, 7.5f, 0xfff6dc, 255); if (*c) hud_ink(x, y + 7, c, 11.5f, 0xb85010, MID), y += 17; wrapped(x, y + 7.5f, w, s, z, col, 1);
}
static void dbgpad(void) {                                                 // debug mode: buttons for the thumb, and where he is
    if (!dbg_on) return; float x = ui_l + 3, w = ui_w < 300 ? 66 : 82, z = ui_w < 300 ? 5.6f : 6.6f; static const char *const T[2][3] = { { "FLY", "NEXT PLACE", "PLACE BEFORE" }, { "STOP FLYING", "NEXT THING", "PUT IT DOWN" } };
    for (int i = 0; i < 3; i++) if (hud_button(x, 38 + i * 18, w, 15, T[dbg_fly][i], z, 0, dbg_fly && !i ? 0xc86030 : 0x3c68c8)) dbg_do(!i ? 1 : dbg_fly ? i + 1 : i + 3);
#ifdef DELUXE
    for (int i = 0; i < 3; i++) { char q[2] = { '1' + i, 0 }; hud_plate(x + w + 2, 39.5f + i * 18, 12, 12, 6, 0x101838, 170); hud_text(x + w + 8, 42.5f + i * 18, q, 6.5f, 0xffd848, MID); }
#endif
    if (dbg_fly) { char a[24], b[24]; dbg_text(a, b); hud_text(ui_w / 2, 40, a, 11, 0xffd848, MID); hud_text(ui_w / 2, 55, b, 9, 0xffffff, MID); if (dbg_new) { dbg_new--; hud_text(ui_w / 2, 72, DESK_ ? desk_pad ? "A: UP   B: DOWN" : "SPACE: UP   SHIFT: DOWN" : "JUMP: UP   BLUE: DOWN", ui_w < 300 ? 6 : 8, 0xffffff, MID); if (!DESK_) hud_text(ui_w / 2, 84, "PAW: NEXT THING", ui_w < 300 ? 6 : 8, 0xffffff, MID); } }
}
static int counters(int pads) {      // 1: the pause button was touched, 2: the map
    char b[40]; float l = ui_l, r = ui_r, m = ui_w / 2, nar = ui_w < 300, z = nar ? 8 : 10; hud_icon(0, l + 10, 12, nar ? 16 : 19, 0); sprintf(b, "X%02d", g.fish); float x = hud_text(l + 20, 12 - z / 2, b, z, 0xffffff, LEFT) + (nar ? 9 : 13); hud_icon(5, x, 12, nar ? 15 : 18, 0); sprintf(b, "X%d", lives); hud_text(x + 10, 12 - z / 2, b, z, 0xffffff, LEFT);
    float hs = nar ? 11 : 16; for (int i = 0; i < 5; i++) hud_icon(i < g.hp ? 6 : 7, m + (i - 2) * hs, 12, (nar ? 11 : 15.5f) + (g.hp == 1 && !i ? sinq(frameno * 700) / 2048.f : 0), 0);
    sprintf(b, "X%02d", golds_); hud_text(r - (pads ? 50 : 3), 12 - z / 2, b, z, 0xffffff, RIGHT_); hud_icon(1, r - (pads ? 50 : 3) - hud_width(b, z) - 10, 12, nar ? 15 : 18, 0);
    if (g.timer) { int s = (g.timer + 29) / 30; sprintf(b, "%02d", s); u32 c = g.timer < 300 && frameno & 16 ? 0xff5050 : 0xffffff; hud_icon(8, m - 11, 31, 18, 0); hud_text(m + 1, 25, b, 12, c, LEFT); } if (g.nblue && g.blue && g.blue < g.nblue) { sprintf(b, "BLUE %d/%d", g.blue, g.nblue); hud_text(l + 2, 26, b, 9, 0x90d0ff, LEFT); }
    if (crs == 7 && g.khp && g.kst) for (int i = 0; i < 5; i++) hud_icon(i < g.khp ? 6 : 7, m + (i - 2) * 19, 180, 17, 0);
    if (!pads) return 0; dbgpad(); int hot = 0; for (int i = 0; i < 2; i++) { float X = r - 11.5f - i * 24, y = 13; hud_plate(X - 10.5f, y - 10.5f, 21, 21, 10.5f, 0x203878, 150); hud_sign(i ? 9 : 4, X, y, 8, 0xffffff, 235); if (tapped && fabsf(tapx - X) < 12 && tapy < 27) hot = i + 1; } return hot;
}
// ------------------------------------------------------------------ pause: the map, what there is to find, what he can do
static int tab;
static void mapcard(float x, float y, float w) {
    float h = w / 2, q = w / 1024; hud_pic(tmap, x, y, w, h, 255);
    #define MX(p) (x + (mq((p) - COURSE[crs].ox, COURSE[crs].k) / 4096.f) * q)
    #define MY(p) (y + (mq((p) - COURSE[crs].oz, COURSE[crs].k) / 4096.f) * q)
    if (!crs) for (int i = 0; i < nob; i++) if (ob[i].t == O_PORTAL) { int ok = golds_ >= need[ob[i].a]; float X = MX(ob[i].x), Y = MY(ob[i].z); hud_icon(ok ? 1 : 9, X, Y, 13, 0); }
    float X = CLAMP(MX(g.x), x + 5, x + w - 5), Y = CLAMP(MY(g.z), y + 5, y + h - 5), a = -g.face * 6.2831853f / 32768 + 3.14159f, p = 1 + sinq(frameno * 400) / 40000.f; hud_icon(5, X, Y, 17 * p, 0); (void)a;
}
static void inkfit(float x, float y, const char *s, float z, float w, u32 c) { s = keyed(s); float k = hud_width(s, z); if (k > w) { float q = z * w / k; y += (z - q) / 2; z = q; } hud_ink(x, y, s, z, c, LEFT); }
static void page(float x, float y, float w, float h) {
    char b[60]; if (tab == 0) { float mw = MIN(w - 6, (h - 26) * 2); hud_ink(x + w / 2, y + 7, COURSE[crs].name, 11, 0xb85010, MID); mapcard(x + (w - mw) / 2, y + 21 + (h - 26 - mw / 2) / 2, mw); return; }
    if (tab == 2) { static const char *const T[9][2] = { { "RUN, JUMP 3 TIMES", "EACH ONE IS HIGHER" }, { "BLUE, THEN JUMP", "A HIGH BACKFLIP" }, { "RUN, BLUE + JUMP", "A LONG JUMP" }, { "TURN BACK, JUMP", "A SIDE FLIP" }, { "RUN, PAW", "A DIVE" }, { "IN THE AIR: BLUE", "LANDS WITH A BANG" }, { "AT A WALL: JUMP", "A WALL JUMP" }, { "IN WATER", "PAW: DIVE   JUMP: UP" }, { "ON ICE OR SLIDES", "STEER WITH THE STICK" } }; float z = 8, st = (h - 12) / 9; if (w < 190) { for (int i = 0; i < 9; i++) inkfit(x + 7, y + 6 + i * st, T[i][0], 6.6f, w - 14, 0xb85010), inkfit(x + 12, y + 13.2f + i * st, T[i][1], 6.6f, w - 19, 0x283880); return; }
        for (int i = 0; i < 9; i++) { float a = hud_width(T[i][0], z), b = hud_width(T[i][1], z); if (a > w * .43f - 8) z *= (w * .43f - 8) / a; b = hud_width(T[i][1], z); if (b > w * .57f - 14) z *= (w * .57f - 14) / b; } for (int i = 0; i < 9; i++) inkfit(x + 8, y + 8 + i * st, T[i][0], z, w * .43f - 8, 0xb85010), inkfit(x + 8 + w * .43f, y + 8 + i * st, T[i][1], z, w * .57f - 16, 0x283880); return; }
    if (!crs || crs == 8) { sprintf(b, "%d GOLDEN FISH FOUND", golds_); { float k = MIN(10.5f, 10.5f * (w - 14) / hud_width(b, 10.5f)); hud_ink(x + w / 2, y + 7 + (10.5f - k) / 2, b, k, 0xb85010, MID); } float st = (h - 26) / 7; for (int i = 1; i < 8; i++) { int k = 0, ok = golds_ >= need[i]; for (int j = 0; j < 8; j++) k += goldbits[i] >> j & 1; float Y = y + 24 + (i - 1) * st; hud_icon(!ok ? 9 : k ? 1 : 10, x + 14, Y + 4, 13, 0); if (ok) { sprintf(b, "%d/%d", k, COURSE[i].ngold); inkfit(x + 24, Y, COURSE[i].name, 8.5f, w - 24 - 14 - hud_width(b, 8.5f), 0x283880); hud_ink(x + w - 9, Y, b, 8.5f, k == COURSE[i].ngold ? 0xc88000 : 0x283880, RIGHT_); } else { sprintf(b, "NEEDS %d GOLDEN FISH", need[i]); inkfit(x + 24, Y, b, 8.5f, w - 32, 0x9890a0); } } return; }
    int n = COURSE[crs].ngold; hud_ink(x + w / 2, y + 7, COURSE[crs].name, 11, 0xb85010, MID); float st = MIN((h - 28) / n, 18), z = w < 190 ? 6.6f : 8.2f; for (int i = 0; i < n; i++) { int got = goldbits[crs] >> i & 1; hud_icon(got ? 1 : 10, x + 15, y + 31 + i * st, 14, 0); inkfit(x + 26, y + 31 - z / 2 + i * st, COURSE[crs].gold[i], z, w - 34, got ? 0xc07800 : 0x283880); }
}
static void drawworld(int run);
static int pausemenu(int first) {
    int k = 0, n = crs ? 3 : 2, in = 0, ctrl = ui_ctrl; sfx(S_COUNT); snd_volume(300); ui_ctrl = 0; tab = first; const char *O[3] = { "PLAY ON", crs ? "START AGAIN" : "SAVE AND STOP", crs == 8 ? "OUTSIDE" : "GO HOME" }; static const char *const TB[3] = { "MAP", "LIST", "MOVES" }; int al = al_ > 0; (void)al;
#ifdef BOXCHECK
    in = 8;
#endif
    for (int go = 0; !go;) {
        e_input(); beat_(); al_ = 1; stepd = 0; if (down & KEY_DOWN) k = (k + 1) % n, sfx(S_COUNT); if (down & KEY_UP) k = (k + n - 1) % n, sfx(S_COUNT); if (down & (KEY_RIGHT | KEY_SELECT)) tab = (tab + 1) % 3, sfx(S_COUNT); if (down & KEY_LEFT) tab = (tab + 2) % 3, sfx(S_COUNT); if (down & (KEY_START | KEY_B | DK_BACK)) k = 0, go = !shut_(); if (down & KEY_A) go = !shut_(); if (in < 8) in++;
        hud_begin(); drawworld(0); float dy = (8 - in) * (8 - in) * 1.2f, l = ui_l + 5, r = ui_r - 5, lw = CLAMP((r - l) * .33f, 78, 116), px = l + lw + 9, pw = r - px; hud_plate(0, 0, ui_w, 192, 1, 0x101838, 13 * in); hud_word(l + lw / 2, 20 - dy, "PAUSE", MIN(23.f, lw * .2f), 0xffd848, frameno);
        for (int i = 0; i < n; i++) if (hud_button(l, 56 + i * 36 + dy, lw, 29, O[i], lw < 100 ? 8.5f : 11, i == k, 0x3c68c8)) k = i, go = 1;
        float tw = (pw - 8) / 3; for (int i = 0; i < 3; i++) if (hud_button(px + i * (tw + 4), 7 - dy, tw, 21, TB[i], 10, i == tab, 0x586890)) tab = i, sfx(S_COUNT);
        hud_plate(px, 34 + dy, pw, DESK_ ? 135 : 151, 9, 0xe08828, 255); hud_plate(px + 2, 36 + dy, pw - 4, DESK_ ? 131 : 147, 7.5f, 0xfff6dc, 255);
#ifdef BOXCHECK
        { int c0 = crs, t0 = tab, g0 = golds_; static int q; q++; crs = q % 9; tab = q / 9 % 3; golds_ = q / 27 % 2 * 99; page(px + 2, 36 + dy, pw - 4, 147); crs = c0; tab = t0; golds_ = g0; }
#else
        page(px + 2, 36 + dy, pw - 4, DESK_ ? 131 : 147);
#endif
        if (desk_menu(175 + dy, 0) && tapped) go = 0; picture();
    }
    ui_ctrl = ctrl; snd_volume(1024); sfx(S_POWER); fresh_(); return k;
}
// ------------------------------------------------------------------ playing
static int from_;
static void out_(int bx, int by, int bz, int r, int only) {      // he comes out of a box or a door on the side with the most room for the camera, and looks at whoever plays
    static const s8 D[4][2] = { { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 } }; int best = 0, k_ = -1; for (int m = 1; m < 7 && k_ < 0; m += 5) for (int n = 0; n < 5; n++) { int k = n < 4 ? n : k_; if (k < 0 || (n < 4 && only && n)) continue; int x = bx + D[k][0] * r, z = bz + D[k][1] * r, f = floor_at(x, by + U(1), z, 0); if (ABS(f - by) >= U(m)) continue; place(x, f, z, at2(-D[k][0] * 4096, -D[k][1] * 4096) & 32767); if (n < 4 && g.dist > best + U(.4)) best = g.dist, k_ = k; if (n == 4) g.face = (g.face + 16384) & 32767, g.inv = 0, catyaw = 0; }
}
static void back(void) { if (!from_) return; for (int i = 0; i < nob; i++) if (from_ == 8 ? ob[i].t == O_DOOR : ob[i].t == O_PORTAL && ob[i].a == from_) { out_(ob[i].x, ob[i].y, ob[i].z, from_ == 8 ? U(1.9) : U(2.6), from_ == 8); break; } from_ = 0; }
static void hook(int c, int *res, int *dead) {      // for tests
    if (c == 7) { const char *e = getenv("EYE"); if (e) fly_ = 1, sscanf(e + (*e == '@'), "%f,%f,%f,%f,%f", fc_, fc_ + 1, fc_ + 2, fc_ + 3, fc_ + 4); if (e && *e == '@') { float a = g.face * (6.2831853f / 32768), d = fc_[2]; fc_[3] = a * 57.29578f + fc_[0]; a += fc_[0] / 57.29578f; printf("cat %.2f %.2f %.2f face %.1f\n", g.x / 4096.f, g.y / 4096.f, g.z / 4096.f, g.face / 91.02f); fc_[0] = g.x / 4096.f + sinf(a) * d; fc_[2] = g.z / 4096.f + cosf(a) * d; fc_[1] += g.y / 4096.f; } return; } if (c == 6) { fly_ = 0; return; }
    if (c >= 10000) { int x = U(c / 100 % 100 - 50), z = U(c % 100 - 50), y = (c / 10000 - 1) * U(4); y = floor_at(x, y > 0 ? y : U(60), z, 0); if (y > -(1 << 25)) { place(x, y, z, 16384); g.inv = 200; g.hp = 5; } }
    else if (c > 999) { int i = c - 1000; if (i < 200 && i < nob) { place(ob[i].x, ob[i].y, ob[i].z + U(1.5), 16384); g.ground = 0; g.act = A_AIR; } } else if (c == 94) g.hp = 0, g.act = A_DEAD, g.tm = 0; else if (c == 93) lives = 0; else if (c == 95) g.khp = 0, g.kst = 6, g.ktm = 0; else if (c == 96) memset(goldbits, 63, 7), golds_ = count_();
    else if (c == 91) { for (int i = 0; i < nob; i++) if (ob[i].t == O_KING) place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); } else if (c == 92) { for (int i = 0; i < nob; i++) if (ob[i].t == O_BIG) { ob[i].hp = 0, ob[i].st = 8, ob[i].tm = -20; place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); } } else if (c == 97) g.mega = 360; else if (c == 66) tod = 3700; else if (c == 67) tod = 0; else if (c == 68) tod = 3240; else if (c == 69) place(-U(14.6), U(44.2), -U(104), 8192);
    else if (c == 78) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_GOLD && n++ == k) { ob[i].on = 1; place(ob[i].x, ob[i].y - U(.6), ob[i].z, 16384); k++; break; } } else if (c == 77) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_BOX && n++ == k) { int f = floor_at(ob[i].x, ob[i].y, ob[i].z + U(2), 0); place(ob[i].x, f, ob[i].z + U(2.2), 16384); ob[i].on = 2; k++; break; } }
    else if (c >= 80 && c < 89) *res = c - 80, *dead = 1; else if (c >= 100 && c < 200) g.cy = (c - 100) * 328, g.cman = 90; else if (c >= 200 && c < 300) g.face = (c - 200) * 328, g.cy = ((g.face + 16384) & 32767); else if (c >= 300 && c < 330) { for (int i = 0; i < nob; i++) if (ob[i].t == c - 300) { place(ob[i].x, ob[i].y, ob[i].z + U(2.2), 16384); g.inv = 200; break; } }
}
static int play(int n) {                                                      // -> next course, -1: no lives left, -2: stop, -3: the king is beaten
    enter_(n); if (!n) back(); gp = g; memcpy(op, ob, sizeof ob); music(TUNE[n]); int fd = -16, intro = n && n != 8 ? 66 : 0, base = g.cy, won = 0, dead = 0, res = -9, stop = 0, over = 0, wt = 0; L_.on = 0; L_.tilt = 0; finger(0); signy = 0; signm = -1; ui_ctrl = 3; fresh_();
    while (!over) {
        e_input(); if (dbg_on) { keys = held; KD_ = down & 0xfff;
#ifdef DELUXE
            { int q = p_number(); if (q) dbg_do(q == 1 ? 1 : dbg_fly ? q : q + 2); }
#else
            dbg_keys(); down = (down & ~0xfffu) | KD_; if (dbg_fly) down &= ~KEY_SELECT;
#endif
             if (dbg_skip && !dead) res = (n + 9 + dbg_skip) % 9, dead = 1, fd = -16; dbg_skip = 0; } kd_ |= down & 0xfff; if (ui_tap) kd_ |= DK_L; int calm = !intro && g.act != A_DEAD && g.act != A_WIN && g.act != A_ENTER && !dead; ui_ctrl = g.act == A_DEAD || g.act == A_WIN || g.act == A_ENTER || dead ? 0 : 3;
        if (calm && (down & (KEY_START | KEY_SELECT | DK_BACK) || stop)) { int k = pausemenu(stop == 2 || down & KEY_SELECT ? 0 : crs && crs != 8 ? 1 : 0); stop = 0; if (k == 1) res = n ? n : -2; if (k == 2) from_ = n, res = 0; if (k) dead = 1; continue; } stop = 0;
        if (dbg_hook) { int c = dbg_hook; dbg_hook = 0; hook(c, &res, &dead); gp = g; memcpy(op, ob, sizeof ob); }
        if (intro && down & (KEY_A | KEY_B | KEY_R) && intro < 50) intro = 0, g.cy = base; if (intro && tapped && intro < 50) intro = 0, g.cy = base;
        finger(!intro && (DESK_ || !pad_real) && ui_ctrl == 3);
        int sx = camx, sy = camy; int st = beat_();
        for (int i = 0; i < st && !over; i++) {
            before_(); KD_ = i ? 0 : kd_; keys = (dbg_on && held & DK_L ? held & ~(DK_A | DK_B | DK_Y) : held) | KD_; if (!i) kd_ = 0; if (intro) { intro--; g.cy = base; KD_ = keys = 0; } int hp = g.hp, act_ = g.act; tod++; if (!intro) step(); else g.tick++, camera(0); if (g.hp < hp) p_buzz(70); if (g.act == A_DEAD && act_ != A_DEAD) p_buzz(200); if (g.act == A_POUNDL && act_ != A_POUNDL) p_buzz(25);
            if (g.shown < 0) { g.shown = 0; music(TUNE[n]); } if (n == 5 && g.timer && !g.timed) g.timed = 1, music(M_SLIDE); if (g.timed && !g.timer && g.act != A_WIN) g.timed = 0, music(TUNE[n]);
            if (g.act == A_WIN && !won) { won = 1; wt = 0; golds_ = count_(); memcpy(sv.bits, goldbits, 8); if (g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); store(); if (n == 7) music(M_CLEAR); } else if (g.act != A_WIN && won) { won = 0; if (n == 7) dead = 1, res = -3; } if (won) wt++;
            if (g.act == A_DEAD && g.tm > 124 && !dead) { dead = 1; if (!dbg_on && --lives < 0) res = -1; else res = n; } if (g.act == A_ENTER && g.enter < 64 && g.tm > 18 && !dead) dead = 1, res = g.enter - 1; if (g.act == A_ENTER && g.enter >= 64) fd = -MIN(16, g.tm);
            if (dead) { if (--fd < -16) over = 1; } else if (fd < 0) fd++;
        }
        camx = sx; camy = sy; if (over) break; if (g.enter < 0 && !dead) fade(MAX(-16, g.enter - 2)); else fade(MAX(fd, -16));
        hud_begin(); stop = counters(ui_ctrl == 3); if (!intro) signcard(); if (intro && intro < 64) { char b[40]; hud_word(ui_w / 2, 54, COURSE[n].name, 27, 0xffd848, (66 - intro) * 2); int k = 0; for (int i = 0; i < 8; i++) k += goldbits[n] >> i & 1; sprintf(b, "%d OF %d GOLDEN FISH", k, COURSE[n].ngold); hud_text(ui_w / 2, 90, b, 11, 0xffffff, MID); }
        if (g.act == A_WIN) { hud_word(ui_w / 2, 142, "GOLDEN FISH!", 25, 0xffd848, wt * 2); hud_text(ui_w / 2, 174, COURSE[crs].gold[g.wong], 11, 0xffffff, MID); }
        between(); drawworld(1); real_(); picture();
    }
    ui_ctrl = 0; if (n && res == 0) from_ = n; if (n < 8 && g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); fade(-16); hud_begin(); e_vsync(1); return res;
}
// ------------------------------------------------------------------ title and cards
static int title(void) {
    cheat = dbg_on = 0; enter_(0); place(-U(.7), 0, U(1.5), 3000); g.inv = 0; int tlogo = e_tex("logo.tx", 0), list = 0, fd = -16, x = 0, out = 0, has = count_() > 0 || sv.seen, sel = 0, wipe = 0, to = 0, k = 0; music(M_TITLE); ui_ctrl = 2; float a = 0; L_.on = 0; fresh_();
    for (;;) {
        e_input(); beat_(); al_ = 1; stepd = (frameno & 1) == 0; x += e_rate; a += 11 * e_rate; hud_begin(); float mx = ui_w / 2; if (!out && !list && hud_button(DESK_ ? ui_r - 58 : mx - 26, 175, 52, 14, "SELECT", 7, 0, 0x586890)) down |= KEY_SELECT;
        { static const u16 CODE[5] = { KEY_UP, KEY_DOWN, KEY_UP, KEY_DOWN, KEY_A }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && !out && !list) { code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A; }      // up down up down A: the A of it does not start the game
          if (code == 5 || (down & KEY_SELECT && !out && !list)) { code = 0; hud_note("DEBUG MODE"); list = 1; k = 0; wipe = 0; sfx(S_POWER); down = 0; tapped = 0; ui_ctrl = 0; } }
        g.tick++; int r = U(5.6); g.dist = r; g.tx = -U(.7); g.ty = U(1.22); g.tz = U(1.5); g.cy = (int)a & 32767; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.7); g.act = A_STAND; g.spd = 0; g.still = 160; drawworld(1);
        if (down & DK_BACK && !out && !shut_()) { if (list) list = 0, ui_ctrl = 2; else if (wipe) wipe = 0, sel = 0; else if (!DESK_) p_leave(); }
        if (list) {      // the secret list of places
            hud_plate(0, 0, ui_w, 192, 1, 0x101838, 120); hud_word(mx, 14, "PICK A PLACE", 20, 0xffd848, x); if (!out) { if (down & KEY_RIGHT) k = (k + 1) % 9, sfx(S_COUNT); if (down & KEY_LEFT) k = (k + 8) % 9, sfx(S_COUNT); if (down & KEY_DOWN) k = (k + 3) % 9, sfx(S_COUNT); if (down & KEY_UP) k = (k + 6) % 9, sfx(S_COUNT); if (down & KEY_B) list = 0, ui_ctrl = 2; }
            float w = MIN((ui_r - ui_l - 20) / 3, 116); int go = down & (KEY_A | KEY_START) && !out; for (int i = 0; i < 9; i++) if (hud_button(mx + (i % 3 - 1.5f) * (w + 4) + 2, 52 + i / 3 * 44, w, 36, !i ? "THE YARD" : i == 8 ? "THE HOUSE" : COURSE[i].name, w < 100 ? 7.5f : 9.5f, i == k, 0x3c68c8) && !out && x > 10) k = i, go = 1; if (go) out = 1, to = k, cheat = dbg_on = 1, sfx(S_MEOW);
        } else {
            float lw = MIN(ui_w * .50f, 164), pop = 1 + sinq(frameno * 200) / 220000.f; hud_pic(tlogo, mx - lw / 2 * pop, 1 + lw / 4 * (1 - pop), lw * pop, lw / 2 * pop, 255); int pick = 0;
            if (!out) { if (has) { if (down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT)) sel ^= 1, sfx(S_COUNT); const char *A[2] = { wipe ? "NO, GO BACK" : "CONTINUE", wipe ? "YES, ERASE IT" : "NEW GAME" }; if (wipe) hud_text(mx, DESK_ ? 86 : 108, "ERASE THE OLD GAME?", 10, 0xffd848, MID); float bw = DESK_ ? MIN(116, (ui_r - ui_l) / 2 - 8) : MIN(116, ui_w - 180), bx = ui_w < 300 ? mx - 6 : mx; for (int i = 0; i < 2; i++) if (DESK_ ? hud_button(mx + (i ? 3 : -3 - bw), 143, bw, 25, A[i], 11, sel == i, 0x3c68c8) : hud_button(bx - bw / 2, 121 + i * 27, bw, 24, A[i], 11, sel == i, 0x3c68c8)) sel = i, pick = 1; } else if (hud_button(mx - 62, 138, 124, 31, "PLAY", 16, 1, 0x3c68c8)) pick = 1; if (down & (KEY_A | KEY_START)) pick = !shut_(); if (desk_menu(175, 1) && tapped) pick = 0; }
            if (pick) { if (has && sel == 1 && !wipe) wipe = 1, sel = 0, sfx(S_COUNT); else if (wipe && sel == 0) wipe = 0, sfx(S_COUNT); else out = 1, sfx(S_MEOW); }
        }
        if (out) fd -= e_rate; else if (fd < 0) fd = MIN(0, fd + e_rate); fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    ui_ctrl = 0; if (!list && (!has || wipe)) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } memcpy(goldbits, sv.bits, 8); sv.seen = 1; store(); golds_ = count_(); from_ = 0; return to;
}
#define OK_ (tapped || down & (KEY_A | KEY_START | DK_BACK))
static void scene_(int an, int eye, int i, float side) { beat_(); al_ = 1; stepd = (frameno & 1) == 0; pose_ = an; poseeye = eye; g.tick++; int r = U(5.2); g.tx = g.x; g.ty = g.y + U(1.5); g.tz = g.z; g.cy = (sinq(i * 20) / 3 + 800) & 32767; g.dist = r; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.7); if (side) g.ex += (int)(mq(cs(g.cy), U(1)) * side), g.ez -= (int)(mq(sn(g.cy), U(1)) * side), g.tx += (int)(mq(cs(g.cy), U(1)) * side), g.tz -= (int)(mq(sn(g.cy), U(1)) * side); g.act = A_STAND; g.spd = 0; drawworld(1); pose_ = -1; }
static void words(const char *a, const char *b, int n, int snd) { music(snd); fresh_(); for (int i = 0; i < n; i += e_rate) { e_input(); hud_begin(); scene_(snd == M_OVER ? 14 : 15, snd == M_OVER ? 3 : 4, i, 0); hud_word(ui_w / 2, 18, a, 28, 0xffd848, i); hud_text(ui_w / 2, 168, b, 11, 0xffffff, MID); fade(i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0); picture(); if (i > 60 && i < n - 17 && OK_) i = n - 17; } fade(-16); e_vsync(1); }
static void home_(void) { enter_(0); place(U(0), 0, U(9), 0); g.inv = 0; for (int i = 0; i < nob; i++) if (ob[i].t >= O_MOUSE) ob[i].t = 0; catyaw = 0; }
static void ending(void) {
    sv.crown = 1; store(); home_(); int all = 0, have = count_(); for (int i = 0; i < 8; i++) all += COURSE[i].ngold; all = have >= all; words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 420, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 360, M_END);
    int t = e_tex("photo.tx", 0); fresh_(); for (int i = 0; i < 1800; i += e_rate) { e_input(); hud_begin(); scene_(13, 1, i, .8f); float w = 112, h = 84, x = ui_r - w - 14, y = 58; hud_plate(x - 5, y - 5, w + 10, h + 24, 3, 0xffffff, 255); hud_pic(t, x, y, w, h, 255); hud_ink(x + w / 2, y + h + 6, "THE REAL SHAGGY", 8, 0x384880, MID); hud_word(ui_w / 2, 16, "THANKS FOR PLAYING", 22, 0xffd848, i); fade(i < 16 ? i - 16 : 0); picture(); if (i > 90 && OK_) break; } fadeout();
}
#ifdef PINK      // for tests: every model from ten sides, backs in pink
static void pinks(void) {
    int from = atoi(getenv("FROM")); for (int k = from; k < NMDL; k++) { need_(k); const Model *o = mdl[k]; if (!o) continue; char b[80]; int an = o->nanim ? o->nanim : 1; Actor a = { 0 }; a.m = o; for (int f = 0; f < 2; f++) {
        e_input(); fade(0); hud_begin(); cam.eye = v3(0, 0, U(20)); cam.yaw = 0; cam.pitch = 0; cam.tanv = FX(.2f); cam.shiftx = cam.shifty = 0; cam.near = 500; cam.far = 60 * ONE; e_begin(); e_fog(0x5078a0, 900 * ONE, 1000 * ONE, 1); e_tint(0xffffff); e_gloss(0); lit_ = -1; e_poly(31, 0, F_FLAT); float r = o->radius / 4096.f, s = 1.75f / r;
        for (int i = 0; i < 10; i++) { lights(256); static const s16 V[10][2] = { { 0, 6 }, { 45, 6 }, { 90, 6 }, { 135, 6 }, { 180, 6 }, { 225, 6 }, { 270, 6 }, { 315, 6 }, { 30, 45 }, { 210, 45 } }; float ya = V[i][0] * .0174533f, p = V[i][1] * .0174533f, S = s; float R[3][3] = { { cosf(ya), sinf(ya) * sinf(p), sinf(ya) * cosf(p) * 1 }, { 0, cosf(p), -sinf(p) * -1 }, { -sinf(ya), cosf(ya) * sinf(p), cosf(ya) * cosf(p) } }; R[1][2] = sinf(p); R[0][1] = -sinf(ya) * -sinf(p); Mtx w; (void)R; m_yaw(&w, v3(0, 0, 0), 0, ONE);
            float cy = cosf(ya), sy = sinf(ya), cp = cosf(p), sp = sinf(p); float C[3][3] = { { cy, sy * sp, -sy * cp }, { 0, cp, sp }, { sy, -cy * sp, cy * cp } }; for (int c = 0; c < 3; c++) for (int d = 0; d < 3; d++) w.m[c * 3 + d] = C[c][d] * S * 4096; float X = (i % 5 - 2) * 2.85f, Y = i < 5 ? 1.95f : -1.95f; float h = r * .55f; w.m[9] = FX(X - C[1][0] * S * h); w.m[10] = FX(Y - C[1][1] * S * h); w.m[11] = FX(-C[1][2] * S * h);
            if (o->nanim) { a.anim = (i + f * 5) % an; a.pos = (i * 700 + f * 1300) % 2500; a.blend = 0; e_actor(&a, mtx[k], &w, 20, 31, F_TWO); e_actor(&a, mtx[k], &w, 20, 31, 0); } else e_model(o, mtx[k], &w, 0, 31, F_TWO), e_model(o, mtx[k], &w, 0, 31, 0); }
        snprintf(b, sizeof b, "%s", MDL[k]); hud_text(4, 4, b, 9, 0xffffff, LEFT); e_end(); e_vsync(1); if (!o->nanim) break; } if (!stay[k]) e_mdlfree(mdl[k]), mdl[k] = 0; }
    exit(0);
}
#endif
#ifdef ICON
static void icon(void) {      // the picture for the app, taken by tools/icon.py
    home_(); float D = getenv("ID") ? atof(getenv("ID")) : 2.6f, Y = getenv("IY") ? atof(getenv("IY")) : 1.5f, E = getenv("IE") ? atof(getenv("IE")) : -.5f; int W_ = getenv("IW") ? atoi(getenv("IW")) : 2600;
    for (int i = 0;; i++) { e_input(); hud_begin(); beat_(); al_ = 1; stepd = 1; pose_ = 13; poseeye = 1; g.tick++; int r = U(D); g.tx = g.x; g.ty = g.y + U(Y); g.tz = g.z; g.cy = W_ & 32767; g.dist = r; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(E); g.act = A_STAND; g.spd = 0; drawworld(1); pose_ = -1; fade(0); picture(); }
}
#endif
#ifdef __EMSCRIPTEN__
void busy_(void) { loading(); }
#endif
#ifdef DELUXE
const char *const DESK[][3] = { { "RUN", "W A S D, OR ARROWS", "LEFT STICK" }, { "LOOK AROUND", "MOUSE, OR Q E", "RIGHT STICK" }, { "JUMP", "SPACE", "A" }, { "PAW", "LEFT CLICK, OR X", "X" }, { "CROUCH, BANG", "SHIFT, RIGHT CLICK", "B" }, { "LOOK AHEAD", "R, MIDDLE CLICK", "LB" }, { "MAP", "TAB", "BACK" }, { "PAUSE", "ESC", "START" }, { "FULL SCREEN", "F11", "F11" }, { "GRAPHICS", "F2", "F2" } }; const int NDESK = sizeof DESK / sizeof *DESK;
#endif
int game_main(void) {
    e_init(); view_w = CLAMP((int)ui_w, 256, 440); ui_init();
#ifdef DELUXE
    e_warm();
#endif
    fade(-16); mcat = e_mdl("cat.mdl"); tcat = e_tex("cat.tx", 0); tfx = e_tex("fx.tx", 0); tblue = e_tex("fishb.tx", 0); for (int i = 0; i <= X_mouse; i++) if (i != X_king) need_(i), stay[i] = 1; mark0 = e_texmark();
    
#ifdef PINK
    lights(256); pinks();
#endif
    cat_.m = mcat; bell_.m = mdl[X_bell]; fish_.m = mdl[X_fish]; spr_.m = mdl[X_spring];
    save_init("shaggy3d.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != MAGIC || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } memcpy(goldbits, sv.bits, 8); snd_init();
#ifdef ICON
    icon();
#endif
    for (;;) { int n = title(); lives = 5; for (;;) { int r = play(n); if (r == -1) { home_(); words("GAME OVER", "SHAGGY NEEDS A NAP", 340, M_OVER); break; } if (r == -2) { store(); break; } if (r == -3) { ending(); break; } n = r; } }
}

