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
static void between(void) {
    gc = g; memcpy(oc, ob, sizeof ob); if (al_ > .99f) return;
    #define NEAR_(f, d) (ABS(gc.f - gp.f) < U(d))
    if (NEAR_(x, 3) && NEAR_(z, 3) && NEAR_(y, 4)) g.x = way(gp.x, gc.x), g.y = way(gp.y, gc.y), g.z = way(gp.z, gc.z), g.face = turn_(gp.face, gc.face);
    if (NEAR_(ex, 5) && NEAR_(ez, 5) && NEAR_(ey, 5)) g.ex = way(gp.ex, gc.ex), g.ey = way(gp.ey, gc.ey), g.ez = way(gp.ez, gc.ez), g.tx = way(gp.tx, gc.tx), g.ty = way(gp.ty, gc.ty), g.tz = way(gp.tz, gc.tz), g.cy = turn_(gp.cy, gc.cy) & 32767, g.dist = way(gp.dist, gc.dist);
    for (int i = 0; i < nob; i++) { Obj *o = ob + i, *a = op + i; if (!o->t || o->t != a->t || ABS(o->x - a->x) > U(2) || ABS(o->y - a->y) > U(2) || ABS(o->z - a->z) > U(2)) continue; o->x = way(a->x, o->x); o->y = way(a->y, o->y); o->z = way(a->z, o->z); o->yaw = turn_(a->yaw, o->yaw); }
}
static void real_(void) { unsigned s = g.seed; int sh = g.shake; int more = sh > gc.shake; g = gc; g.seed = s; if (more) g.shake = sh; memcpy(ob, oc, sizeof ob); }
// ------------------------------------------------------------------ models by number
static void need_(int k) { if (mdl[k]) return; char b[32]; snprintf(b, sizeof b, "%s.mdl", MDL[k]); mdl[k] = e_mdl(b); snprintf(b, sizeof b, "%s.tx", MDL[k]); mtx[k] = e_tex(b, 0); }
static void drop(void) { for (int i = 0; i < NMDL; i++) if (mdl[i] && !stay[i]) e_mdlfree(mdl[i]), mdl[i] = 0, mtx[i] = -1; }
// ------------------------------------------------------------------ a place
typedef struct { int np, nl, ni, nv, pad[4]; Piece p[]; } Mesh; typedef struct { u16 mat, page; u32 at, n; } Lst;
static Mesh *gm, *wm_; static int gmesh = -1, wmesh = -1; static u8 *cdata; static struct { int x0, z0, nx, nz; s16 c[][3][2]; } *lm;
static const Lst *lists(const Mesh *m) { return (const Lst *)(m->p + m->np); } static const u16 *index_(const Mesh *m) { return (const u16 *)(lists(m) + m->nl); } static const Wv *corners(const Mesh *m) { return (const Wv *)(index_(m) + ((m->ni + 1) & ~1)); }
