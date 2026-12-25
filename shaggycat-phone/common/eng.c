#include "eng.h"
#include "plat.h"
#include <GLES2/gl2.h>
#include <GLES2/gl2ext.h>
#include <stdio.h>
#include <math.h>
#include <pthread.h>
#include <unistd.h>
#include <time.h>
#ifdef ANDROID
#include <android/log.h>
#define SAY(...) __android_log_print(4, "shaggy", __VA_ARGS__)
#else
#ifdef _WIN32
#define SAY(...) do { char say_[1800]; snprintf(say_, sizeof say_, __VA_ARGS__); p_say(say_); } while (0)
void p_say(const char *);
#else
#define SAY(...) fprintf(stderr, __VA_ARGS__)
#endif
#endif
#ifndef GL_ETC1_RGB8_OES
#define GL_ETC1_RGB8_OES 0x8D64
#endif
Cam cam; Mtx camrot; int e_missing, e_usep, e_polys, e_wide = FX(16 / 9.f), e_texbytes, e_half; u32 held, down; int padx, pady, camx, camy, tapped, pad_real; float tapx, tapy, ui_w = 341.33f; Finger fin[6];
static int scrw, scrh; int e_vbl(void) { return p_vbl(); }
// ------------------------------------------------------------------ numbers
int sqrt32(u32 v) { return (int)sqrtf((float)v); }
static s16 sintab[4097]; int sinq(int a) { a &= 32767; int i = a >> 3, f = a & 7; return sintab[i] + ((sintab[i + 1] - sintab[i]) * f >> 3); }
void m_euler(Mtx *o, V3 p, int rx, int ry, int rz, int s) {  // z first, then x, then y
    int cx = cosq(rx), sx = sinq(rx), cy = cosq(ry), sy = sinq(ry), cz = cosq(rz), sz = sinq(rz); int *m = o->m, sxsy = sx * sy >> 12, sxcy = sx * cy >> 12;
    m[0] = (cz * cy + sz * sxsy) >> 12; m[1] = sz * cx >> 12; m[2] = (-cz * sy + sz * sxcy) >> 12; m[3] = (-sz * cy + cz * sxsy) >> 12; m[4] = cz * cx >> 12; m[5] = (sz * sy + cz * sxcy) >> 12; m[6] = cx * sy >> 12; m[7] = -sx; m[8] = cx * cy >> 12;
    if (s != ONE) for (int i = 0; i < 9; i++) m[i] = mulq(m[i], s); m[9] = p.x; m[10] = p.y; m[11] = p.z;
}
void m_yaw(Mtx *o, V3 p, int yaw, int s) { int c = mulq(cosq(yaw), s), n = mulq(sinq(yaw), s); *o = (Mtx){ { c, 0, -n, 0, s, 0, n, 0, c, p.x, p.y, p.z } }; }
void m_scale(Mtx *o, int sx, int sy, int sz) { for (int i = 0; i < 3; i++) { o->m[i] = mulq(o->m[i], sx); o->m[3 + i] = mulq(o->m[3 + i], sy); o->m[6 + i] = mulq(o->m[6 + i], sz); } }
void m_place(const Mtx *a, V3 v, V3 *o) { const int *m = a->m; o->x = m[9] + mulq(v.x, m[0]) + mulq(v.y, m[3]) + mulq(v.z, m[6]); o->y = m[10] + mulq(v.x, m[1]) + mulq(v.y, m[4]) + mulq(v.z, m[7]); o->z = m[11] + mulq(v.x, m[2]) + mulq(v.y, m[5]) + mulq(v.z, m[8]); }
// ------------------------------------------------------------------ files and textures
void (*e_busy)(void); static int inbusy; static void breathe(void) { if (e_busy && !inbusy) {
#if defined DELUXE && (defined _WIN32 || defined __EMSCRIPTEN__)
    static double cost, end; struct timespec q; clock_gettime(CLOCK_MONOTONIC, &q); double t0 = q.tv_sec * 1e3 + q.tv_nsec * 1e-6; if (cost > 25 && t0 - end < cost * 1.5) return;      // on a slow computer the show takes less than half of the time, or loading would never end
#endif
    inbusy = 1;
#ifdef __EMSCRIPTEN__
    void busy_(void); busy_();      // by its name: the compiler has to see which functions may wait
#else
    e_busy();
#endif
    inbusy = 0;
#if defined DELUXE && (defined _WIN32 || defined __EMSCRIPTEN__)
    clock_gettime(CLOCK_MONOTONIC, &q); end = q.tv_sec * 1e3 + q.tv_nsec * 1e-6; cost = end - t0;
#endif
} }
#ifndef BESIDE
#ifdef ANDROID
#define BESIDE 1
#else
#define BESIDE 0
#endif
#endif
// slow work that needs no graphics chip (reading, unpacking) goes to a second thread; meanwhile the little show runs on without a jerk
typedef struct { void (*f)(void *); void *a; volatile int done; } Aside; static void *aside_(void *p) { Aside *q = p; q->f(q->a); __atomic_store_n(&q->done, 1, __ATOMIC_RELEASE); return 0; }
static void aside(void (*f)(void *), void *a) { Aside q = { f, a, 0 }; pthread_t t; if (BESIDE && e_busy && !inbusy && !pthread_create(&t, 0, aside_, &q)) { while (!__atomic_load_n(&q.done, __ATOMIC_ACQUIRE)) { breathe(); if (!__atomic_load_n(&q.done, __ATOMIC_ACQUIRE)) usleep(400); } pthread_join(t, 0); } else f(a); }
typedef struct { const char *n; int *z; void *b; } Rd; static void reads(void *a) { Rd *r = a; r->b = p_asset(r->n, r->z); }
static void *file_(const char *n, int *size) { Rd r = { n, size, 0 }; aside(reads, &r); return r.b; }
void *e_file(const char *n, int *size) { void *b = file_(n, size); if (!b) SAY("missing %s\n", n); breathe(); return b; }
// file: width and height in DS dots, real width and height, format, levels, sees through; 16 bytes. Rows from below. Formats: 0 RGBA, 1 RGB565, 2 ETC1, 3 ETC1 and the clearness as a second ETC1 picture, 4 RGBA4444, 5 brightness and clearness
typedef struct { GLuint t, a; float w, h; int alpha, rep; char name[24]; GLuint nrm; float rough, thru; } Tx; static Tx tex[256]; static int ntex, bound = -1, marks[8], nmark; static void flushed(void);
#ifdef MODERN
#include "tex3.c"
#endif
static int texin(Tx *t) {
    int z; u8 *b = e_file(t->name, &z); if (!b) { e_missing++; return 0; } u16 *h = (u16 *)b; t->w = h[0]; t->h = h[1]; t->alpha = h[6]; int f = h[4], lv = h[5], W = h[2], H = h[3]; u8 *s = b + 16;
#ifdef MODERN
    if (f > 5) { texnew(t, b, z); e_texbytes += z; free(b); return 1; }
#endif
    for (int k = 0; k < (f == 3 ? 2 : 1); k++) {
        GLuint g; glGenTextures(1, &g); if (k) t->a = g; else t->t = g; glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, g); glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
        for (int l = 0; l <= lv; l++) { int w = MAX(1, W >> l), h_ = MAX(1, H >> l), n;
            if (f == 2 || f == 3) { n = ((w + 3) / 4) * ((h_ + 3) / 4) * 8; glCompressedTexImage2D(GL_TEXTURE_2D, l, GL_ETC1_RGB8_OES, w, h_, 0, n, s); }
            else { static const GLenum F[6] = { GL_RGBA, GL_RGB, 0, 0, GL_RGBA, GL_LUMINANCE_ALPHA }, T[6] = { GL_UNSIGNED_BYTE, GL_UNSIGNED_SHORT_5_6_5, 0, 0, GL_UNSIGNED_SHORT_4_4_4_4, GL_UNSIGNED_BYTE }; n = w * h_ * (f == 0 ? 4 : 2); glTexImage2D(GL_TEXTURE_2D, l, F[f], w, h_, 0, F[f], T[f], s); }
            s += n; }
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, lv ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, t->rep & 1 ? GL_REPEAT : GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, t->rep & 2 ? GL_REPEAT : GL_CLAMP_TO_EDGE);
    }
#ifdef MODERN
    more_(t, h, b, z);
#endif
    if (glGetError()) SAY("texture %s: trouble\n", t->name); e_texbytes += z; free(b); return 1;
}
static void texout(Tx *t) { if (t->nrm) glDeleteTextures(1, &t->nrm); t->nrm = 0; if (t->t) glDeleteTextures(1, &t->t); if (t->a) glDeleteTextures(1, &t->a); t->t = t->a = 0; }
int e_tex(const char *n, int rep) { if (ntex >= 256 || !n) return -1; Tx *t = tex + ntex; memset(t, 0, sizeof *t); snprintf(t->name, sizeof t->name, "%s", n); t->rep = rep; if (!texin(t)) return -1; return ntex++; }
void e_texload(int i, const char *n) { if (!strcmp(tex[i].name, n)) return; flushed(); texout(tex + i); int rep = tex[i].rep; memset(tex + i, 0, sizeof *tex); tex[i].rep = rep; snprintf(tex[i].name, sizeof tex[i].name, "%s", n); texin(tex + i); }
int e_texmark(void) { marks[nmark] = ntex; return nmark++; }
void e_texreset(int m) { flushed(); while (ntex > marks[m]) texout(&tex[--ntex]); nmark = m + 1; bound = -1; }
void e_bind(int t) { bound = t >= ntex ? -1 : t; }
// ------------------------------------------------------------------ models and pieces of ground in the chip's memory
typedef struct { const Model *m; GLuint vb, ib, cb; int size, two; float fur, thick, mid[NBONE][3]; } Gm; static Gm gm[256];
static void upm(Gm *g) { const Model *m = g->m; int i0 = g->size; for (int i = 0; i < m->nlists * 4; i++) i0 = MIN(i0, (int)m->tab[i * 2]); glGenBuffers(1, &g->vb); glBindBuffer(GL_ARRAY_BUFFER, g->vb); glBufferData(GL_ARRAY_BUFFER, m->nv * 28, (const u8 *)m + m->vofs, GL_STATIC_DRAW); glGenBuffers(1, &g->ib); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, g->ib); glBufferData(GL_ELEMENT_ARRAY_BUFFER, m->vofs, m, GL_STATIC_DRAW); g->cb = 0; if (m->scale > 4096 && m->scale + m->nv * 4 <= g->size) { glGenBuffers(1, &g->cb); glBindBuffer(GL_ARRAY_BUFFER, g->cb); glBufferData(GL_ARRAY_BUFFER, m->nv * 4, (const u8 *)m + m->scale, GL_STATIC_DRAW); } }      // cb: which way the fur is combed. the lists lie before the corners: their places in the file are their places in the buffer
static Gm *find(const Model *m) { static int last; if (gm[last].m == m) return gm + last; for (int i = 0; i < 256; i++) if (gm[i].m == m) { last = i; return gm + i; } return 0; }
#ifdef MODERN
static void furry(Gm *g, const char *n) { static const struct { const char *n; float l, k; } FUR[] = { { "cat.", .125f, 5.4f }, { "king.", .080f, 4.6f }, { "mouse.", .070f, 5.0f }, { "rat.", .070f, 5.0f }, { "dog.", .075f, 5.0f }, { "bat.", .060f, 5.0f }, { "spider.", .045f, 6.f }, { "bird.", .045f, 5.0f } }; g->fur = 0; for (unsigned i = 0; i < sizeof FUR / sizeof *FUR; i++) if (!strncmp(n, FUR[i].n, strlen(FUR[i].n))) g->fur = FUR[i].l, g->thick = FUR[i].k; }
#else
static void furry(Gm *g, const char *n) { (void)g; (void)n; }
#endif
static void middles(Gm *g, const char *n) {      // how much every bone swings when the body moves: most of all the end of the tail (0) and what sits on the head (1). 2: how far behind the middle it lies
    const Model *m = g->m; float w[NBONE] = { 0 }, c[NBONE][3] = { { 0 } }, hi = .1f, lo = 9, back = .1f; const u8 *v = (const u8 *)m + m->vofs; memset(g->mid, 0, sizeof g->mid); if (m->nb < 3 || !strncmp(n, "king", 4)) return;
    for (int i = 0; i < m->nv; i++, v += 28) { const float *p = (const float *)v; const u8 *b = v + 24; hi = MAX(hi, p[1]); lo = MIN(lo, p[1]); back = MAX(back, -p[2]); for (int k = 0; k < 2; k++) { float q = k ? b[2] / 255.f : 1 - b[2] / 255.f; if (b[k] < NBONE) { w[b[k]] += q; for (int j = 0; j < 3; j++) c[b[k]][j] += p[j] * q; } } }
    for (int i = 0; i < m->nb && i < NBONE; i++) if (w[i] > 0) { float y = (c[i][1] / w[i] - lo) / (hi - lo), z = -c[i][2] / w[i], T = CLAMP((z / back - .34f) / .5f, 0, 1), H = CLAMP((y - .58f) / .36f, 0, 1); g->mid[i][0] = T * T * (y > .16f); g->mid[i][1] = H * H * .55f; g->mid[i][2] = z; }
}
const Model *e_mdl(const char *n) { int z; Model *m = e_file(n, &z); if (!m) { e_missing++; return 0; } for (int i = 0; i < 256; i++) if (!gm[i].m) { gm[i].m = m; gm[i].size = z; static const char *const TWO[] = { "frog.", "fish.", "gold.", "spring", "aquarium", "bigtable",
#ifdef MODERN
        "tree", "bush", "pine", "palm"
#endif
        }; gm[i].two = 0; for (int j = 0; j < (int)(sizeof TWO / sizeof *TWO); j++) if (!strncmp(n, TWO[j], strlen(TWO[j]))) gm[i].two = F_TWO;      /* thin or hollow: both sides are drawn */ furry(gm + i, n); upm(gm + i); middles(gm + i, n); return m; } free(m); return 0; }
void e_mdlfree(const Model *m) { Gm *g = m ? find(m) : 0; if (!g) return; flushed(); glDeleteBuffers(1, &g->vb); glDeleteBuffers(1, &g->ib); if (g->cb) glDeleteBuffers(1, &g->cb); g->cb = 0; g->m = 0; free((void *)m); }
typedef struct { GLuint vb, ib; Wv *v; u16 *ix; int nv, ni; } Mesh; static Mesh ms[128];
static void upg(Mesh *g) { glGenBuffers(1, &g->vb); glBindBuffer(GL_ARRAY_BUFFER, g->vb); glBufferData(GL_ARRAY_BUFFER, g->nv * sizeof(Wv), g->v, GL_STATIC_DRAW); glGenBuffers(1, &g->ib); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, g->ib); glBufferData(GL_ELEMENT_ARRAY_BUFFER, g->ni * 2, g->ix, GL_STATIC_DRAW); }
int e_mesh(const Wv *v, int nv, const u16 *ix, int ni) { for (int i = 0; i < 128; i++) if (!ms[i].v) { Mesh *g = ms + i; g->v = malloc(nv * sizeof(Wv)); g->ix = malloc(ni * 2); memcpy(g->v, v, nv * sizeof(Wv)); memcpy(g->ix, ix, ni * 2); g->nv = nv; g->ni = ni; upg(g); return i; } return -1; }
void e_meshnew(int i, const Wv *v, int nv) { if (i < 0) return; Mesh *g = ms + i; memcpy(g->v, v, MIN(nv, g->nv) * sizeof(Wv)); glBindBuffer(GL_ARRAY_BUFFER, g->vb); glBufferData(GL_ARRAY_BUFFER, g->nv * sizeof(Wv), g->v, GL_DYNAMIC_DRAW); }
void e_meshfree(int i) { if (i < 0 || !ms[i].v) return; Mesh *g = ms + i; glDeleteBuffers(1, &g->vb); glDeleteBuffers(1, &g->ib); free(g->v); free(g->ix); memset(g, 0, sizeof *g); }
// ------------------------------------------------------------------ the picture as a list
#define NCMD 4000
#define NDV 40000
#define NBF (NBONE * 3 * 120)
typedef struct { float x, y, z, w; } F4; typedef struct { F4 sun, sunc, fil, filc, sky, gnd; } Lamp;
typedef struct { u8 type, pass, alpha, lamp, fog, nb; u16 fl; s16 tex, tex2, h; int first, n; const F4 *b; float gloss, o[3], s[3], u[4], boost, lit; int hairs; } Cmd;      // type 0: flat shapes, 1: ground, 2: model. h: which mesh or model
static Cmd cmd[NCMD]; static int ncmd; static Wv dv[NDV]; static int ndv; static F4 bf[NBF]; static int nbf; static Lamp lamps[640]; static int nlamp; static struct { float r, g, b, a0, a1, m; } fogs[8]; static int nfog, fogon, npol;
float e_key = 1, e_fill = 1, e_hairs = 1; static float boost_ = 1; void e_boost(float f) { boost_ = f; } static float lit_; void e_lit(float f) { lit_ = f; } float e_lift = 1, e_dusk;      // e_key, e_fill: how strong the sun and the sky are in the modern version; e_boost: how much brighter than painted the flat shapes drawn next shine
static float tint_[3] = { 1, 1, 1 }; void e_tint(u32 c) { for (int i = 0; i < 3; i++) tint_[i] = (c >> (16 - 8 * i) & 255) / 255.f; }
static struct { int al, fl; } pol; static V3 eye; static float tanx_, tany_, znear, zfar, camR[9], shx, shy, gloss_; static u32 clearc;
static struct { float d[2][3], c[2][3], dif[3], amb[3], rim, shade; } L_; static int lampnew = 1;
static F4 fv(float x, float y, float z, float w) { return (F4){ x, y, z, w }; }
static float qf(int v) { return v * (1 / 4096.f); }
void e_light(int k, int x, int y, int z, u32 c) { if (k > 1) return; float l = sqrtf((float)x * x + (float)y * y + (float)z * z); if (l < 1) l = 1; L_.d[k][0] = -x / l; L_.d[k][1] = -y / l; L_.d[k][2] = -z / l; for (int i = 0; i < 3; i++) L_.c[k][i] = (c >> (16 - 8 * i) & 255) / 255.f; lampnew = 1; }
void e_amb(u32 d, u32 a) { for (int i = 0; i < 3; i++) L_.dif[i] = (d >> (16 - 8 * i) & 255) / 160.f, L_.amb[i] = (a >> (16 - 8 * i) & 255) / 112.f; lampnew = 1; }
void e_soft(u32 key, u32 fill) { e_light(0, 1700, -3000, -2300, key); e_light(1, -1500, 2600, -2000, fill); e_amb(0xa0a0a0, 0x707078); }
void e_shine(int rim, int shade) { L_.rim = qf(rim); L_.shade = qf(shade); lampnew = 1; }
void e_gloss(float g) { gloss_ = g; }      // whole numbers on top: an edge of light, so that a dark one stands out from a dark place
static int lamp(void) {
    if (!lampnew && nlamp) return nlamp - 1; if (nlamp >= 640) return 639; lampnew = 0; Lamp *q = lamps + nlamp; float *k = L_.c[0], *f = L_.c[1], *d = L_.dif, *a = L_.amb, s = L_.shade; q->sun = fv(L_.d[0][0], L_.d[0][1], L_.d[0][2], 0); q->fil = fv(L_.d[1][0], L_.d[1][1], L_.d[1][2], 0); q->sunc = fv(k[0] * d[0] * .74f * s, k[1] * d[1] * .72f * s, k[2] * d[2] * .68f * s, 0); q->filc = fv(f[0] * .6f, f[1] * .6f, f[2] * .6f, 0);
    q->sky = fv(k[0] * a[0] * .52f, k[1] * a[1] * .55f, k[2] * a[2] * .62f, L_.rim); q->gnd = fv(k[0] * a[0] * .36f, k[1] * a[1] * .33f, k[2] * a[2] * .34f, 0); return nlamp++;
}
void e_fog(u32 rgb, int start, int end, int max) { fogon = end > 0; if (!fogon || nfog >= 8) { fogon = 0; return; } fogs[nfog].r = (rgb >> 16 & 255) / 255.f; fogs[nfog].g = (rgb >> 8 & 255) / 255.f; fogs[nfog].b = (rgb & 255) / 255.f; fogs[nfog].a0 = qf(start); fogs[nfog].a1 = 1 / MAX(.01f, qf(end) - qf(start)); fogs[nfog++].m = max / 127.f; clearc = rgb; }
#ifdef DELUXE
#define SHDOTS 4096
static float shhalf = 11;
#elif defined(MODERN)
#define SHDOTS 2048
#else
#define SHDOTS 512
#endif
#ifdef MODERN
#define THROWS 1
#else
#define THROWS 0      // a phone of 2012 has better things to do: soft spots under whoever moves are enough
#endif
static struct { int on; float m[3][4], dark; } sh_;      // the shadows: from a place (seen from the eye) to the picture of what throws them
void e_sun(float x, float y, float z, V3 mid, float half, float dark) {
#ifdef DELUXE
    shhalf = half;
#endif
    sh_.on = THROWS && dark > 0; sh_.dark = dark; if (!sh_.on) return; float l = sqrtf(x * x + y * y + z * z), d[3] = { x / l, y / l, z / l }, u[3] = { 0, 1, 0 }; if (fabsf(d[1]) > .95f) u[1] = 0, u[2] = -1; float r[3] = { d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0] }; l = sqrtf(r[0] * r[0] + r[1] * r[1] + r[2] * r[2]); for (int i = 0; i < 3; i++) r[i] /= l; float v[3] = { r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0] };
    float px = 2 * half / SHDOTS, M[3] = { qf(mid.x), qf(mid.y), qf(mid.z) }, a = 0, b = 0, c = 0; for (int i = 0; i < 3; i++) a += M[i] * r[i], b += M[i] * v[i], c += M[i] * d[i]; a = floorf(a / px) * px; b = floorf(b / px) * px;      // in whole dots, so that the edges do not crawl while the picture moves
    float e[3] = { qf(eye.x), qf(eye.y), qf(eye.z) }, ea = 0, eb = 0, ec = 0; for (int i = 0; i < 3; i++) ea += e[i] * r[i], eb += e[i] * v[i], ec += e[i] * d[i]; for (int i = 0; i < 3; i++) sh_.m[0][i] = r[i] / half, sh_.m[1][i] = v[i] / half, sh_.m[2][i] = d[i] / (4 * half); sh_.m[0][3] = (ea - a) / half; sh_.m[1][3] = (eb - b) / half; sh_.m[2][3] = (ec - c) / (4 * half) + .5f;
}
#ifdef MODERN
static int npl; static void e_nopoint(void) { npl = 0; }
#else
static void e_nopoint(void) {}
#endif
static int pics; static float scroll_[4]; void e_begin(void) { pics++;
    int cy = cosq(cam.yaw), sy = sinq(cam.yaw), cp = cosq(cam.pitch), sp = sinq(cam.pitch), r[9] = { cy, -(sy * sp >> 12), sy * cp >> 12, 0, cp, sp, -sy, -(cy * sp >> 12), cy * cp >> 12 }; for (int i = 0; i < 9; i++) camrot.m[i] = r[i], camR[i] = qf(r[i]); camrot.m[9] = camrot.m[10] = camrot.m[11] = 0;
    eye = cam.eye; tany_ = qf(cam.tanv); tanx_ = tany_ * qf(e_wide); znear = qf(cam.near); zfar = qf(cam.far); shx = qf(cam.shiftx); shy = qf(cam.shifty); ncmd = ndv = nbf = nlamp = nfog = 0; lampnew = 1; fogon = 0; bound = -1; e_polys = npol = 0; pol.al = 31; pol.fl = 0; L_.rim = .55f; L_.shade = 1; gloss_ = 0; boost_ = 1; e_nopoint(); sh_.on = 0; clearc = 0; memset(scroll_, 0, sizeof scroll_);
}
static int bytex(const void *a, const void *b) { const Cmd *p = a, *q = b; return p->tex != q->tex ? p->tex - q->tex : p->tex2 != q->tex2 ? p->tex2 - q->tex2 : p < q ? -1 : 1; }
void e_end(void) { int i = 0; while (i < ncmd && !(cmd[i].type == 1 && cmd[i].pass == 1)) i++; int j = i; while (j < ncmd && cmd[j].type == 1 && cmd[j].pass == 1) j++; if (j - i > 1) qsort(cmd + i, j - i, sizeof *cmd, bytex); e_usep = npol; }      // the ground: all of one picture together
void e_poly(int al, int id, int fl) { (void)id; pol.al = CLAMP(al, 0, 31); pol.fl = fl; }
static Cmd *add(int type) { static Cmd none; if (ncmd >= NCMD) return &none; Cmd *c = cmd + ncmd++; c->type = type; c->fl = pol.fl; c->alpha = pol.al >= 31 ? 255 : pol.al * 8 + 4; c->pass = pol.fl & F_BACK ? 0 : pol.fl & F_DECAL ? 2 : pol.al < 31 || pol.fl & (F_ADD | F_NOZ) ? 3 : 1; c->tex = bound; c->tex2 = -1; c->fog = pol.fl & F_FOG && fogon ? nfog : 0; c->n = 0; c->gloss = gloss_; c->boost = boost_; c->lit = lit_; c->hairs = 0; return c; }
// ------------------------------------------------------------------ models
static void rows(F4 *o, const Mtx *w, const s16 *p) {      // the bone's move, then the thing's place, seen from the eye
    float W[9], T[3] = { qf(w->m[9] - eye.x), qf(w->m[10] - eye.y), qf(w->m[11] - eye.z) }; for (int i = 0; i < 9; i++) W[i] = qf(w->m[i]);
    if (!p) { for (int i = 0; i < 3; i++) o[i] = fv(W[i], W[3 + i], W[6 + i], T[i]); return; }
    float B[12]; for (int i = 0; i < 12; i++) B[i] = qf(p[i]); for (int i = 0; i < 3; i++) o[i] = fv(W[i] * B[0] + W[3 + i] * B[1] + W[6 + i] * B[2], W[i] * B[3] + W[3 + i] * B[4] + W[6 + i] * B[5], W[i] * B[6] + W[3 + i] * B[7] + W[6 + i] * B[8], W[i] * B[9] + W[3 + i] * B[10] + W[6 + i] * B[11] + T[i]);
}
static Cmd lastc; static int coarse, e_far_ = 13; 
#ifdef DELUXE
#define HAIRS 48
#else
#define HAIRS 32
#endif
#ifdef MODERN
#define FULL 1.f
#else
#define FULL .62f      /* the S3 shows 1280 x 720: finer corners than that cannot be seen */
#endif
float e_detail = FULL; void e_lod(int blocks) { e_far_ = blocks; }
static void part(const Model *m, int k) { Cmd *c = add(2); *c = lastc; k += coarse * m->nlists; c->first = m->tab[k * 2]; c->n = m->tab[k * 2 + 1]; if (k % m->nlists) c->fl &= ~F_CAST; npol += c->n / 3; e_polys = npol; }
static void model(const Model *m, int t, const s16 (*pose)[12], const Mtx *w, int al, int fl) {
    Gm *g = m ? find(m) : 0; int n = pose ? MIN(m->nb, NBONE) : 1; if (!g || nbf + n * 3 > NBF || ncmd >= NCMD - 4) { lastc.n = 0; lastc.type = 9; return; } F4 *b = bf + nbf; nbf += n * 3; for (int i = 0; i < n; i++) rows(b + i * 3, w, pose ? pose[i] : 0);
    { V3 p = { w->m[9] - eye.x, w->m[10] - eye.y, w->m[11] - eye.z }; float X = qf(p.x), Y = qf(p.y), Z = qf(p.z), s = MAX(ABS(qf(w->m[0])), ABS(qf(w->m[4]))), f = s * qf(m->radius) * e_detail * 2.4f / tany_ * .42f, d = X * X + Y * Y + Z * Z; f *= f; coarse = e_far_ > 90 ? 0 : d < f * 60 ? 0 : d < f * 500 ? 1 : d < f * 3000 ? 2 : 3;
#ifndef MODERN
        if (!coarse && !pose && m->nv > 3000) coarse = 1;      /* a whole tree of leaves is more than the S3 can take */
#endif
    }      // by its size on the screen
    pol.al = al; pol.fl = fl | g->two; bound = t; Cmd *c = add(2); c->h = g - gm; if (g->fur > 0) { float X = qf(w->m[9] - eye.x), Y = qf(w->m[10] - eye.y), Z = qf(w->m[11] - eye.z), S = sqrtf(qf(w->m[3]) * qf(w->m[3]) + qf(w->m[4]) * qf(w->m[4]) + qf(w->m[5]) * qf(w->m[5])), px = g->fur * S / (sqrtf(X * X + Y * Y + Z * Z) * tany_) * 540; c->hairs = CLAMP((int)(px * 1.9f * e_hairs), 4, HAIRS); } c->b = b; c->nb = n; c->lamp = lamp(); lastc = *c; ncmd--; part(m, 0);
}
void e_part(const Model *m, int n) { if (lastc.type == 2 && ncmd < NCMD - 1 && n < m->nlists) part(m, n); }
void e_model(const Model *m, int t, const Mtx *w, int id, int al, int fl) { (void)id; model(m, t, 0, w, al, fl); }
static const u32 *animtab(const Model *m, int a) { if ((unsigned)a >= (unsigned)m->nanim) { static int said; if (said++ < 9) SAY("move %d of %d (%d bones)\n", a, m->nanim, m->nb); a = m->nanim - 1; } return m->tab + m->nlists * 8 + a * 2; }      /* a move that is not there would be read from far outside: the last one instead */      // every list four times, from fine to coarse
static s16 pose[NBONE][12];
// a pose turned head over heels, about the middle of the body
static void tip(s16 (*p)[12], int n, float a) { float c = cosf(a), s = sinf(a); for (; n--; p++) for (int k = 0; k < 4; k++) { s16 *v = *p + k * 3; float o = k == 3 ? 2600 : 0, y = v[1] - o, z = v[2]; v[1] = (s16)(y * c - z * s + o); v[2] = (s16)(y * s + z * c); } }
static void getpose(const Actor *a, s16 *o) {
    const Model *m = a->m; const u32 *t = animtab(m, a->anim); int n = t[1] & 0xffff, loop = t[1] >> 16 & 1, f = a->pos >> 8, k = a->pos & 255, len = m->nb * 12; if (n < 1) n = 1; if (f < 0) f = k = 0; const s16 *F = (const s16 *)((const u32 *)m + t[0]); int g = f + 1; if (f >= n) f = loop ? f % n : n - 1; if (g >= n) g = loop ? 0 : n - 1;
    const s16 *p = F + f * len, *q = F + g * len; for (int i = 0; i < len; i++) o[i] = p[i] + ((q[i] - p[i]) * k >> 8);
    if (a->blend > 0 && a->from) { const s16 *z = a->from[0]; int w = a->blend * 256 / a->blen; static s16 zz[NBONE][12]; if (a->turn) { memcpy(zz, z, len * 2); tip(zz, m->nb, -a->turn); z = zz[0]; } for (int i = 0; i < len; i++) o[i] += (z[i] - o[i]) * w >> 8; if (a->turn) tip((s16 (*)[12])o, m->nb, a->turn * w / 256); }
}
static float pitch_(const s16 *m) { return atan2f(-m[7], m[8]); }
int a_grown; void a_reset(Actor *a, int n) { for (; n--; a++) { s16 (*f)[12] = a->from; memset(a, 0, sizeof *a); a->from = f; } }
void a_play(Actor *a, int anim, int blend) { if (a->anim == anim) return; if (!a->from) a->from = calloc(NBONE, 24); if (a->bones != a->m->nb) { if (a->bones) blend = 0; a->bones = a->m->nb; } if (blend && a->from) { getpose(a, pose[0]); memcpy(a->from, pose, a->m->nb * 24); } a->anim = anim; a->pos = 0; a->blend = 0; a->turn = 0;
    // from one way up to another: he turns round on the way, instead of being pressed flat
    if (blend && a->from) { getpose(a, pose[0]); float t = pitch_(a->from[0]) - pitch_(pose[0]); while (t > 3.1416f) t -= 6.2832f; while (t < -3.1416f) t += 6.2832f; if (fabsf(t) > .9f) a->turn = t; }
    a->blend = a->blen = blend; }
int e_rate = 1;      // how many steps of the game this picture stands for
void a_tick(Actor *a, int sp) { sp *= e_rate; u32 t = animtab(a->m, a->anim)[1]; int n = (t & 0xffff) << 8; a->pos += sp * ((int)(t >> 20) + 1); if (t >> 16 & 1) { while (a->pos >= n) a->pos -= n; while (a->pos < 0) a->pos += n; } else if (a->pos > n - 256) a->pos = n - 256; if (a->blend > 0) a->blend = MAX(0, a->blend - e_rate); }
int a_done(const Actor *a) { u32 t = animtab(a->m, a->anim)[1]; return !(t >> 16 & 1) && a->pos >= ((int)(t & 0xffff) - 1) << 8; }
float a_loose = 1; static int pics;
static void swing(Actor *a, const Mtx *w) {      // once a picture: springs pulled by the way he moves and turns
    float P[3] = { qf(w->m[9]), qf(w->m[10]), qf(w->m[11]) }, Y = atan2f(w->m[6], w->m[8]), d = 0; int n = pics - a->seen; if (!n) return; a->seen = pics; for (int i = 0; i < 3; i++) d = MAX(d, fabsf(P[i] - a->at[i]));
    if (n > 3 || d > .9f * e_rate) { memcpy(a->at, P, sizeof P); memset(a->go, 0, sizeof a->go); memset(a->bend, 0, sizeof a->bend); memset(a->bv, 0, sizeof a->bv); a->yaw = Y; a->yv = a->tw = a->tv = 0; return; }
    float dt = e_rate / 60.f, h = dt / 2; for (int i = 0; i < 3; i++) { float v = a->go[i] + ((P[i] - a->at[i]) / dt - a->go[i]) * .4f; a->bv[i] -= (v - a->go[i]) * (i == 1 ? .55f : .9f); a->go[i] = v; a->at[i] = P[i]; }
    float t = Y - a->yaw; while (t > 3.1416f) t -= 6.2832f; while (t < -3.1416f) t += 6.2832f; t = CLAMP(t / dt, -14, 14); t = a->yv + (t - a->yv) * .4f; a->tv -= (t - a->yv) * .9f; a->yv = t; a->yaw = Y;
    for (int k = 0; k < 2; k++) { for (int i = 0; i < 3; i++) { a->bv[i] += (-230 * a->bend[i] - 9.5f * a->bv[i]) * h; a->bend[i] = CLAMP(a->bend[i] + a->bv[i] * h, -.24f, .24f); } a->tv += (-190 * a->tw - 9 * a->tv) * h; a->tw = CLAMP(a->tw + a->tv * h, -.6f, .6f); }
}
static void swung(const Actor *a, const Mtx *w, s16 (*p)[12]) {
    Gm *g = find(a->m); if (!g || a_loose <= 0 || a->seen != pics) return; float S = 0, b[3]; for (int i = 0; i < 3; i++) S += qf(w->m[i]) * qf(w->m[i]); if (S < 1e-4f) return;
    for (int i = 0; i < 3; i++) b[i] = (a->bend[0] * qf(w->m[i * 3]) + a->bend[1] * qf(w->m[i * 3 + 1]) + a->bend[2] * qf(w->m[i * 3 + 2])) / S * a_loose * 4096;
    for (int i = 0; i < a->m->nb && i < NBONE; i++) { float q = g->mid[i][0] + g->mid[i][1]; if (q <= 0) continue; for (int j = 0; j < 3; j++) p[i][9 + j] = (s16)CLAMP(p[i][9 + j] + b[j] * q, -32000, 32000); p[i][9] = (s16)CLAMP(p[i][9] - a->tw * g->mid[i][2] * g->mid[i][0] * a_loose * 4096, -32000, 32000); }
}
void a_bone(const Actor *a, const Mtx *w, int b, V3 at, V3 *o) { getpose(a, pose[0]); swung(a, w, pose); const s16 *m = pose[b]; V3 q = { m[9] + ((at.x * m[0] + at.y * m[3] + at.z * m[6]) >> 12), m[10] + ((at.x * m[1] + at.y * m[4] + at.z * m[7]) >> 12), m[11] + ((at.x * m[2] + at.y * m[5] + at.z * m[8]) >> 12) }; m_place(w, q, o); }
float a_low(const Actor *a) {      // worked out once for every move, at sixteen places of it
    enum { NA = 32, NS = 16 }; static const Model *of; static float low[NA][NS + 1]; static u8 have[NA]; const Model *m = a->m; if (!m || a->anim >= NA) return 0; if (of != m) of = m, memset(have, 0, sizeof have);
    const u32 *t = animtab(m, a->anim); int n = t[1] & 0xffff, k = a->anim; if (!have[k]) { have[k] = 1; const s16 *F = (const s16 *)((const u32 *)m + t[0]); int len = m->nb * 12, st = MAX(1, m->nv / 5000);
        for (int i = 0; i <= NS; i++) { const s16 *p = F + MIN(i * n / NS, n - 1) * len; const u8 *v = (const u8 *)m + m->vofs; float y = 9; for (int j = 0; j < m->nv; j += st, v += 28 * st) { const float *q = (const float *)v; const u8 *b = v + 24; float w = b[2] / 255.f, h = 0; for (int c = 0; c < 2; c++) { float e = c ? w : 1 - w; if (e > .01f) { const s16 *z = p + b[c] * 4; h += e * (q[0] * z[1] + q[1] * z[4] + q[2] * z[7] + z[10]) / 4096.f; } } y = MIN(y, h); } low[k][i] = y; } }
    float f = (float)(a->pos >> 8) * NS / MAX(1, n); int i = CLAMP((int)f, 0, NS - 1); f = CLAMP(f - i, 0, 1); return low[k][i] + (low[k][i + 1] - low[k][i]) * f;
}
void e_actor(Actor *a, int t, const Mtx *w, int id, int al, int fl) { (void)id; if (!a->m) return; getpose(a, pose[0]); swing(a, w); swung(a, w, pose); model(a->m, t, (const s16 (*)[12])pose, w, al, fl); }
// ------------------------------------------------------------------ the ground
void e_scroll(float s, float t, float l, float m) { scroll_[0] = s; scroll_[1] = t; scroll_[2] = l; scroll_[3] = m; }
void e_ground(int h, int first, int n, int t, int light, const Mtx *w, int fl) { if (h < 0 || n < 3) return; pol.fl = fl; bound = t; Cmd *c = add(1); c->lamp = lamp(); c->tex2 = light; c->h = h; c->first = first * 2; c->n = n; for (int i = 0; i < 3; i++) c->o[i] = qf(w->m[9 + i] - (i == 0 ? eye.x : i == 1 ? eye.y : eye.z)), c->s[i] = qf(w->m[i * 4]); memcpy(c->u, scroll_, sizeof c->u); npol += n / 3; }
// ------------------------------------------------------------------ flat shapes
u32 gx_col, gx_tc; static u32 prim; static int pk; static Wv pv[4]; static Mtx wm; static int fresh; static float wq[12];
void e_world(const Mtx *w) { wm = *w; for (int i = 0; i < 9; i++) wq[i] = qf(w->m[i]); wq[9] = qf(w->m[9] - eye.x); wq[10] = qf(w->m[10] - eye.y); wq[11] = qf(w->m[11] - eye.z); }
u32 *gx_begin(void) { pk = 0; return &prim; }static Wv *room(int n) { Cmd *c = ncmd ? cmd + ncmd - 1 : 0; int al = pol.al >= 31 ? 255 : pol.al * 8 + 4; if (ndv + n > NDV) return 0; if (!c || c->type || c->tex != bound || c->fl != pol.fl || c->alpha != al || c->first + c->n != ndv) { c = add(0); if (c->type || ncmd >= NCMD) return 0; c->first = ndv; } c->n += n; Wv *v = dv + ndv; ndv += n; npol += n / 3; return v; }
static u32 rgba5(u32 c) { u32 r = c & 31, g = c >> 5 & 31, b = c >> 10 & 31; return (r << 3 | r >> 2) | (g << 3 | g >> 2) << 8 | (b << 3 | b >> 2) << 16 | 0xff000000; }
static void corner_(Wv q) { pv[pk < 4 ? pk : 3] = q; pk++; int m = prim; Wv *o;
    if (m == GL_TRIANGLES && pk == 3) { if ((o = room(3))) memcpy(o, pv, 3 * sizeof *o); pk = 0; }
    else if (m == GL_QUADS && pk == 4) { if ((o = room(6))) o[0] = pv[0], o[1] = pv[1], o[2] = pv[2], o[3] = pv[0], o[4] = pv[2], o[5] = pv[3]; pk = 0; }
    else if (m == GL_TRIANGLE_STRIP_ && pk == 3) { static int odd; if (fresh) odd = 0; if ((o = room(3))) o[0] = pv[odd & 1], o[1] = pv[!(odd & 1)], o[2] = pv[2]; pv[0] = pv[1]; pv[1] = pv[2]; pk = 2; odd++; }
    else if (m == GL_QUAD_STRIP && pk == 4) { if ((o = room(6))) o[0] = pv[0], o[1] = pv[1], o[2] = pv[3], o[3] = pv[0], o[4] = pv[3], o[5] = pv[2]; pv[0] = pv[2]; pv[1] = pv[3]; pk = 2; } }
void e_vtxf(float x, float y, float z, float s, float t, u32 c) { corner_((Wv){ x * wq[0] + y * wq[3] + z * wq[6] + wq[9], x * wq[1] + y * wq[4] + z * wq[7] + wq[10], x * wq[2] + y * wq[5] + z * wq[8] + wq[11], s, t, 0, 0, c }); }
void e_vtx(int x, int y, int z) { float s = 0, t = 0; if (bound >= 0) s = (s16)gx_tc / (16 * tex[bound].w), t = 1 - (s16)(gx_tc >> 16) / (16 * tex[bound].h); e_vtxf(qf(x), qf(y), qf(z), s, t, rgba5(gx_col)); }
static void toview(V3 p, V3 *o) { const int *r = camrot.m; p.x -= eye.x; p.y -= eye.y; p.z -= eye.z; o->x = mulq(p.x, r[0]) + mulq(p.y, r[3]) + mulq(p.z, r[6]); o->y = mulq(p.x, r[1]) + mulq(p.y, r[4]) + mulq(p.z, r[7]); o->z = mulq(p.x, r[2]) + mulq(p.y, r[5]) + mulq(p.z, r[8]); }
int e_zcut = -0x40000000;      // nothing beyond this line is drawn: a hall that lies behind a hill
int e_seen(V3 p, int r) { if (p.z < e_zcut) return 0; V3 q; toview(p, &q); int z = -q.z; if (z < -r || z > cam.far + r) return 0; int tw = mulq(cam.tanv, e_wide), hx = mulq(z, tw) + r + (r >> 1), hy = mulq(z, cam.tanv) + r + (r >> 1); q.x -= mulq(z, mulq(cam.shiftx, tw)); q.y -= mulq(z, mulq(cam.shifty, cam.tanv)); if (ABS(q.x) > hx || ABS(q.y) > hy) return 0; return MAX(z, 1); }
void e_quad(V3 p, int w, int h, int u0, int v0, int u1, int v1, int rot, u32 col, int al, int id) {
    (void)id; if (al < 1) return; pol.al = MIN(al, 31); pol.fl = (pol.fl & (F_ADD | F_BACK)) | F_NOZ | F_FLAT | F_TWO; float c = qf(cosq(rot)), s = qf(sinq(rot)), W = qf(w) / 2, H = qf(h) / 2, *r = camR; float X[3] = { qf(p.x - eye.x), qf(p.y - eye.y), qf(p.z - eye.z) }, a[3], b[3]; if (-(X[0] * r[2] + X[1] * r[5] + X[2] * r[8]) < znear) return;
    for (int i = 0; i < 3; i++) { float R = r[i * 3], U = r[i * 3 + 1]; a[i] = (R * c + U * s) * W; b[i] = (U * c - R * s) * H; } u32 k = (col >> 16 & 255) | (col & 0xff00) | (col & 255) << 16 | 0xff000000; float S = bound >= 0 ? tex[bound].w : 1, T = bound >= 0 ? tex[bound].h : 1, s0 = u0 / S, s1 = u1 / S, t0 = 1 - v0 / T, t1 = 1 - v1 / T; Wv *o = room(6); if (!o) return;
    #define Q(sx, sy, S_, T_) (Wv){ X[0] + sx a[0] + sy b[0], X[1] + sx a[1] + sy b[1], X[2] + sx a[2] + sy b[2], S_, T_, 0, 0, k }
    Wv q[4] = { Q(-, -, s0, t1), Q(+, -, s1, t1), Q(+, +, s1, t0), Q(-, +, s0, t0) }; o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[0]; o[4] = q[2]; o[5] = q[3];
}
// ------------------------------------------------------------------ over the picture
#define NFV 14000
typedef struct { s16 tex; int first, n; } Fc; static Fc fc[1600]; static int nfc, nfv; static Wv fvb[NFV];
void e_2d(void) { nfc = nfv = 0; }
static Wv *froom(int t) { if (nfv + 6 > NFV) return 0; Fc *f = nfc ? fc + nfc - 1 : 0; if (!f || f->tex != t) { if (nfc >= 1600) return 0; f = fc + nfc++; f->tex = t; f->first = nfv; f->n = 0; } Wv *o = fvb + nfv; nfv += 6; f->n += 6; return o; }
void e_flat(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int t, u32 c) { e_flat2(x, y, w, h, s0, t0, s1, t1, t, c, c); }
void e_flat2(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int t, u32 c, u32 b) { Wv *o = froom(t); if (!o) return; Wv q[4] = { { x, y + h, 0, s0, t1, 0, 0, b }, { x + w, y + h, 0, s1, t1, 0, 0, b }, { x + w, y, 0, s1, t0, 0, 0, c }, { x, y, 0, s0, t0, 0, 0, c } }; o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[0]; o[4] = q[2]; o[5] = q[3]; }
void e_flat4(const float *p, float s0, float t0, float s1, float t1, int t, u32 c) { Wv *o = froom(t); if (!o) return; Wv q[4] = { { p[6], p[7], 0, s0, t1, 0, 0, c }, { p[4], p[5], 0, s1, t1, 0, 0, c }, { p[2], p[3], 0, s1, t0, 0, 0, c }, { p[0], p[1], 0, s0, t0, 0, 0, c } }; o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[0]; o[4] = q[2]; o[5] = q[3]; }
#ifdef MODERN
#include "gl3.c"
#else
// ------------------------------------------------------------------ the small programs that run on the graphics chip. One text for each kind; what is switched on makes the variants
enum { V_MODEL = 1, V_TEX = 2, V_ALPHA = 4, V_CUT = 8, V_LIGHT = 16, V_SHADOW = 32, V_FOG = 64, V_THROW = 128, V_BLUR = 256, V_WAVE = 512 };
typedef struct { GLuint p; int key; GLint P, S, B, T, U, O, C, s0, s1, s2, sh, sun, sunc, fil, filc, sky, gnd, fog, fogc, gloss, dark, time; } Prog; static Prog prog[48]; static int nprog;
static const char VS[] =
"#ifdef MODEL\nattribute vec3 p; attribute vec2 t; attribute vec4 n, b; uniform vec4 B[81];\n#else\nattribute vec3 p; attribute vec2 t, l; attribute vec4 c; uniform vec3 O, C; uniform vec4 U;\n#endif\n"
"uniform mat4 P; uniform vec4 S[3]; varying vec2 vt, vl; varying vec4 vc; varying vec3 vn, ve; varying vec4 vs; varying float vf;\n"
"#ifdef MODEL\nuniform mediump vec3 sun, sunc, fil, filc, gnd; uniform mediump vec4 sky, T; uniform mediump float gloss;\n#endif\n"
"void main() {\n#ifdef BLUR\n vt = p.xy * .5 + .5; gl_Position = vec4(p.xy, 0., 1.);\n#else\n"
"#ifdef MODEL\n int i = int(b.x + .5), j = int(b.y + .5); vec2 w = b.zw / 255.; vec4 q = vec4(p, 1.); vec3 a = vec3(dot(B[i], q), dot(B[i + 1], q), dot(B[i + 2], q)) * w.x + vec3(dot(B[j], q), dot(B[j + 1], q), dot(B[j + 2], q)) * w.y;\n"
" vn = normalize(vec3(dot(B[i].xyz, n.xyz), dot(B[i + 1].xyz, n.xyz), dot(B[i + 2].xyz, n.xyz)) * w.x + vec3(dot(B[j].xyz, n.xyz), dot(B[j + 1].xyz, n.xyz), dot(B[j + 2].xyz, n.xyz)) * w.y); vt = t;\n"
" vec3 N = vn, e = -normalize(a); float ao = max(n.w, 0.); vec3 k = mix(gnd, sky.rgb, N.y * .5 + .5) * ao; k += max(0., dot(sun, N) * .75 + .25) * (.5 + .5 * ao) * sunc + max(0., dot(fil, N)) * filc; float r = 1. - max(0., dot(e, N)); r *= r; float r2 = r; r *= r; k += r * sky.w * ao * sky.rgb; float f = fract(gloss); vc = vec4(k * T.rgb, gloss > 0. ? f * r * .35 + r2 * (gloss - f) * .1 * (N.y * .4 + .6) : 0.); ve = normalize(sun + e);\n"
"#else\n vec3 a = p * C + O; vt = t + U.xy; vl = l + U.zw; vc = c;\n#endif\n"
" vec4 h = vec4(a, 1.); gl_Position = P * h; vf = length(a);\n vs = vec4(dot(S[0], h), dot(S[1], h), dot(S[2], h), 0.);\n#ifdef THROW\n gl_Position = vec4(vs.xy, vs.z * 2. - 1., 1.);\n#else\n vs.xy = vs.xy * .5 + .5;\n#endif\n#endif\n}\n";
static const char FS[] =
"precision mediump float; varying vec2 vt, vl; varying vec4 vc; varying vec3 vn, ve; varying vec4 vs; varying float vf;\n"
"uniform sampler2D s0, s1, s2, sh; uniform vec4 T; uniform vec3 sun, sunc, fil, filc, gnd, fogc; uniform vec4 sky; uniform vec3 fog; uniform float gloss, dark; uniform vec2 time;\n"
"float shade() {\n#ifdef SHADOW\n vec4 q = texture2D(sh, vs.xy); float d = vs.z * q.r - q.g + .008; \n#ifdef MODEL\n d -= .014 * q.r + .004;\n#endif\n vec2 k = abs(vs.xy - .5); return 1. - q.r * clamp(d * 128., 0., 1.) * dark * clamp((.5 - max(k.x, k.y)) * 16., 0., 1.);\n#else\n return 1.;\n#endif\n}\n"
"void main() {\n#ifdef THROW\n gl_FragColor = vec4(1., vs.z, 0., 1.);\n#elif defined(BLUR)\n gl_FragColor = texture2D(s0, vt) * .28 + (texture2D(s0, vt + time) + texture2D(s0, vt - time)) * .22 + (texture2D(s0, vt + time * 2.1) + texture2D(s0, vt - time * 2.1)) * .14;\n#else\n"
"#ifdef WAVE\n vec2 u = vt + vec2(sin(vt.y * 9. + time.x), cos(vt.x * 7. + time.x * 1.3)) * .012;\n#else\n vec2 u = vt;\n#endif\n"
"#ifdef TEX\n vec4 c = texture2D(s0, u);\n#ifdef ALPHA\n c.a = texture2D(s1, u).g;\n#endif\n#else\n vec4 c = vec4(1.);\n#endif\n"
"#ifdef CUT\n if (c.a < .42) discard;\n#endif\n"
"#ifdef MODEL\n float g = max(0., dot(ve, normalize(vn))); g *= g; g *= g; g *= g; g *= g; g *= g; vec4 o4 = vec4(c.rgb * vc.rgb + (g * .9 * fract(gloss) + vc.a) * sunc, c.a * T.a);\n"
"#else\n vec4 o4 = c * vc * T;\n#ifdef LIGHT\n vec3 k = texture2D(s2, vl).rgb * 2.; o4.rgb *= k; vec3 h = max(o4.rgb - .68, 0.); o4.rgb = min(o4.rgb, .68) + h / (1. + h * 2.1);\n#endif\n#ifdef SHADOW\n float q = shade();\n#ifdef LIGHT\n q = mix(1., q, clamp((k.g - .50) * 2.4, 0., 1.));\n#endif\n o4.rgb *= mix(vec3(.42, .40, .62), vec3(1.), q);\n#endif\n#endif\n"
"#ifdef FOG\n o4.rgb = mix(o4.rgb, fogc, clamp((vf - fog.x) * fog.y, 0., 1.) * fog.z);\n#endif\n "
#ifdef PINK      // for tests: whatever shows its back
"#if defined(MODEL)\n if (gl_FrontFacing == false) o4 = vec4(1., 0., 1., 1.);\n#endif\n"
#endif
" gl_FragColor = o4;\n#endif\n}\n";
static GLuint piece(GLenum k, const char *a, const char *b) { const char *s[2] = { a, b }; GLuint g = glCreateShader(k); glShaderSource(g, 2, s, 0); glCompileShader(g); GLint ok; glGetShaderiv(g, GL_COMPILE_STATUS, &ok); if (!ok) { char l[1500]; glGetShaderInfoLog(g, sizeof l, 0, l); SAY("shader: %s\n%s\n", l, a); } return g; }
static Prog *use(int key) {
    static Prog *cur; if (key < 0) { cur = 0; return 0; } if (cur && cur->key == key) return cur; for (int i = 0; i < nprog; i++) if (prog[i].key == key) { cur = prog + i; glUseProgram(cur->p); return cur; }
    if (nprog >= 48) return prog; Prog *p = prog + nprog++; memset(p, 0, sizeof *p); p->key = key; static const char *const W[] = { "MODEL", "TEX", "ALPHA", "CUT", "LIGHT", "SHADOW", "FOG", "THROW", "BLUR", "WAVE" }; char d[300] = ""; for (int i = 0; i < 10; i++) if (key >> i & 1) strcat(d, "#define "), strcat(d, W[i]), strcat(d, "\n");
    p->p = glCreateProgram(); GLuint v = piece(GL_VERTEX_SHADER, d, VS), f = piece(GL_FRAGMENT_SHADER, d, FS); glAttachShader(p->p, v); glAttachShader(p->p, f); glBindAttribLocation(p->p, 0, "p"); glBindAttribLocation(p->p, 1, "t"); glBindAttribLocation(p->p, 2, key & V_MODEL ? "n" : "l"); glBindAttribLocation(p->p, 3, key & V_MODEL ? "b" : "c"); glLinkProgram(p->p); GLint ok; glGetProgramiv(p->p, GL_LINK_STATUS, &ok); if (!ok) { char l[800]; glGetProgramInfoLog(p->p, sizeof l, 0, l); SAY("link: %s\n%s\n", l, d); } glDeleteShader(v); glDeleteShader(f);
    #define L(n) p->n = glGetUniformLocation(p->p, #n)
    L(P); L(S); L(B); L(T); L(U); L(O); L(C); L(s0); L(s1); L(s2); L(sh); L(sun); L(sunc); L(fil); L(filc); L(sky); L(gnd); L(fog); L(fogc); L(gloss); L(dark); L(time); glUseProgram(p->p); glUniform1i(p->s0, 0); glUniform1i(p->s1, 1); glUniform1i(p->s2, 2); glUniform1i(p->sh, 3); return cur = p;
}
// ------------------------------------------------------------------ drawing it all
static GLuint sbuf, fbuf, shfb[3], shtx[3], shdp; static int msaa; static float clock_;
static void tex_(int u, GLuint t) { static GLuint on[4]; if (u < 0) { memset(on, 255, sizeof on); return; } if (on[u] == t) return; on[u] = t; glActiveTexture(GL_TEXTURE0 + u); glBindTexture(GL_TEXTURE_2D, t); }
static void proj_(float *m) { float n = znear, f = zfar, a = -(f + n) / (f - n), b = -2 * f * n / (f - n), *r = camR; float V[3][4] = { { r[0], r[3], r[6], 0 }, { r[1], r[4], r[7], 0 }, { r[2], r[5], r[8], 0 } }; for (int i = 0; i < 4; i++) { float X = V[0][i], Y = V[1][i], Z = V[2][i]; m[i * 4] = X / tanx_ + shx * Z; m[i * 4 + 1] = Y / tany_ + shy * Z; m[i * 4 + 2] = a * Z + (i == 3 ? b : 0); m[i * 4 + 3] = -Z; } }
static void corners(int k, GLuint b) {      // where the numbers of a corner lie. k: a model or a piece of ground
    static GLuint ob; static int ok; if (k < 0) { ob = ok = -1; return; } if (ob == b && ok == k) return; ob = b; ok = k; glBindBuffer(GL_ARRAY_BUFFER, b);
    #define AT(i, n, t, z, st, o) glVertexAttribPointer(i, n, t, z, st, (void *)(size_t)(o))
    if (k) { AT(0, 3, GL_FLOAT, 0, 28, 0); AT(1, 2, GL_FLOAT, 0, 28, 12); AT(2, 4, GL_BYTE, 1, 28, 20); AT(3, 4, GL_UNSIGNED_BYTE, 0, 28, 24); } else { AT(0, 3, GL_FLOAT, 0, 32, 0); AT(1, 2, GL_FLOAT, 0, 32, 12); AT(2, 2, GL_FLOAT, 0, 32, 20); AT(3, 4, GL_UNSIGNED_BYTE, 1, 32, 28); }
}
static void shadows(void) {      // what throws shadows, seen by the sun: how much there is, and times that how far away; then made soft
    glBindFramebuffer(GL_FRAMEBUFFER, shfb[0]); glViewport(0, 0, 512, 512); glClearColor(0, 0, 0, 0); glDepthMask(1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glDisable(GL_BLEND); glDisable(GL_CULL_FACE); glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); Prog *p = use(V_MODEL | V_THROW); glUniform4fv(p->S, 3, sh_.m[0]); const F4 *bon = 0; GLuint ib = -1;
    for (int i = 0; i < ncmd; i++) { Cmd *c = cmd + i; if (c->type != 2 || !(c->fl & F_CAST) || c->n < 3) continue; Gm *g = gm + c->h; corners(1, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); if (bon != c->b) glUniform4fv(p->B, c->nb * 3, &(bon = c->b)->x); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); }
    glDisable(GL_DEPTH_TEST); p = use(V_BLUR); static const float Q[4][2] = { { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } }; glBindBuffer(GL_ARRAY_BUFFER, 0); corners(-1, 0); glDisableVertexAttribArray(1); glDisableVertexAttribArray(2); glDisableVertexAttribArray(3); glVertexAttribPointer(0, 2, GL_FLOAT, 0, 8, Q);
    for (int k = 0; k < 2; k++) { glBindFramebuffer(GL_FRAMEBUFFER, shfb[k + 1]); glViewport(0, 0, 256, 256); tex_(0, shtx[k]); glUniform2f(p->time, k ? 0 : 1.2f / 256, k ? 1.2f / 256 : 0); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); }
    for (int i = 1; i < 4; i++) glEnableVertexAttribArray(i); glBindFramebuffer(GL_FRAMEBUFFER, 0); corners(-1, 0);
}
static void scene(void) {
    float P[16], D[16]; proj_(P); memcpy(D, P, sizeof D); for (int i = 0; i < 4; i++) D[i * 4 + 2] -= P[i * 4 + 3] * .0005f; int cull = -1, blend = -1, depth = -1; GLuint ib = -1; const F4 *bon = 0; Prog *op = 0; int lam = -1; const Cmd *last = 0; int opass = -1; corners(-1, 0); tex_(-1, 0); use(-1); if (sh_.on) tex_(3, shtx[2]);
    static const u8 TURN[4] = { 1, 0, 2, 3 };      // the country behind comes after what stands in front of it: nothing is painted twice
    for (int w = 0; w < 4; w++) { const int pass = TURN[w]; glDepthRangef(pass ? 0 : 1, 1); for (int i = 0; i < ncmd; i++) {
        Cmd *c = cmd + i; if (c->pass != pass || c->n < 3 || c->type > 2) continue; int k = c->type == 2; const Tx *t = c->tex >= 0 ? tex + c->tex : 0;
        int cut = pass == 1 && t && t->alpha, key = (k ? V_MODEL : 0) | (t ? V_TEX : 0) | (t && t->a ? V_ALPHA : 0) | (cut ? V_CUT : 0) | (c->tex2 >= 0 ? V_LIGHT : 0) | (c->fl & F_CATCH && sh_.on ? V_SHADOW : 0) | (c->fog ? V_FOG : 0) | (c->fl & F_WAVE ? V_WAVE : 0);
        Prog *p = use(key); int all = p != op || pass != opass; if (all) { op = p; opass = pass; bon = 0; lam = -1; last = 0; glUniformMatrix4fv(p->P, 1, 0, pass == 2 ? D : P); if (key & V_SHADOW) glUniform4fv(p->S, 3, sh_.m[0]), glUniform1f(p->dark, sh_.dark); if (key & V_WAVE) glUniform2f(p->time, clock_, 0); }
        if (t) tex_(0, t->t); if (t && t->a) tex_(1, t->a); if (c->tex2 >= 0) tex_(2, tex[c->tex2].t);
        int cu = c->fl & F_TWO ? 0 : c->fl & F_MIRROR ? 2 : 1; if (cu != cull) { cull = cu; if (cu) glEnable(GL_CULL_FACE), glCullFace(cu == 1 ? GL_BACK : GL_FRONT); else glDisable(GL_CULL_FACE); }
        int bl = pass == 1 ? 0 : c->fl & F_ADD ? 2 : 1; if (bl != blend) { blend = bl; if (bl) glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, bl == 2 ? GL_ONE : GL_ONE_MINUS_SRC_ALPHA); else glDisable(GL_BLEND); }
        int de = pass != 1 || c->fl & F_NOZ ? 1 : 2; if (de != depth) { depth = de; if (de) glEnable(GL_DEPTH_TEST); else glDisable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glDepthMask(de == 2); }
        int tn = !(c->fl & F_BRIGHT) && (k || (c->type == 1 && pass)); if (!last || last->alpha != c->alpha || last->type != c->type || (last->fl ^ c->fl) & (F_BRIGHT | F_ADD | F_SHINE)) { float dk = tn ? 1 : k && c->fl & F_BRIGHT && !(c->fl & (F_ADD | F_SHINE)) ? .55f : 0; glUniform4f(p->T, 1 - dk + dk * tint_[0], 1 - dk + dk * tint_[1], 1 - dk + dk * tint_[2], c->alpha / 255.f); }      /* what is marked bright takes on half of the night */
        if (c->fog && (!last || last->fog != c->fog)) { typeof(fogs[0]) *f = fogs + c->fog - 1; glUniform3f(p->fog, f->a0, f->a1, f->m); glUniform3f(p->fogc, f->r, f->g, f->b); }
        if (k) {
            if (c->lamp != lam) { Lamp *l = lamps + (lam = c->lamp); glUniform3fv(p->sun, 1, &l->sun.x); glUniform3fv(p->sunc, 1, &l->sunc.x); glUniform3fv(p->fil, 1, &l->fil.x); glUniform3fv(p->filc, 1, &l->filc.x); glUniform4fv(p->sky, 1, &l->sky.x); glUniform3fv(p->gnd, 1, &l->gnd.x); } if (!last || last->gloss != c->gloss) glUniform1f(p->gloss, c->gloss);
            Gm *g = gm + c->h; corners(1, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); if (bon != c->b) glUniform4fv(p->B, c->nb * 3, &(bon = c->b)->x); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first);
        } else {
            float o[3] = { 0 }, s[3] = { 1, 1, 1 }, u[4] = { 0 }; if (c->type) memcpy(o, c->o, 12), memcpy(s, c->s, 12), memcpy(u, c->u, 16); if (!last || c->type || last->type) glUniform3fv(p->O, 1, o), glUniform3fv(p->C, 1, s), glUniform4fv(p->U, 1, u);
            if (c->type) { Mesh *g = ms + c->h; if (!g->v) { last = c; continue; } corners(0, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); } else { corners(0, sbuf); glDrawArrays(GL_TRIANGLES, c->first, c->n); }
        }
        last = c;
    } }
}
static void over(void) {
    glDisable(GL_CULL_FACE); glDisable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); float P[16] = { 2 / ui_w, 0, 0, 0, 0, -2 / 192.f, 0, 0, 0, 0, 0, 0, -1, 1, 0, 1 }; Prog *op = 0; corners(-1, 0); tex_(-1, 0); use(-1);
    for (int i = 0; i < nfc; i++) { const Tx *t = fc[i].tex >= 0 ? tex + fc[i].tex : 0; Prog *p = use((t ? V_TEX : 0) | (t && t->a ? V_ALPHA : 0)); if (p != op) { op = p; glUniformMatrix4fv(p->P, 1, 0, P); glUniform4f(p->T, 1, 1, 1, 1); glUniform3f(p->O, 0, 0, 0); glUniform3f(p->C, 1, 1, 1); glUniform4f(p->U, 0, 0, 0, 0); } corners(0, fbuf); if (t) tex_(0, t->t); if (t && t->a) tex_(1, t->a); glDrawArrays(GL_TRIANGLES, fc[i].first, fc[i].n); }
}
static void gl_(void) {      // everything the graphics chip holds, made anew: at the start, and when the phone has taken it away
    nprog = 0; use(-1); tex_(-1, 0); corners(-1, 0); for (int i = 0; i < 4; i++) glEnableVertexAttribArray(i); glGenBuffers(1, &sbuf); glGenBuffers(1, &fbuf); GLint s = 0; glGetIntegerv(GL_SAMPLES, &s); msaa = s; glGenFramebuffers(3, shfb); glGenTextures(3, shtx); glGenRenderbuffers(1, &shdp);
    for (int k = 0; k < 3; k++) { int n = k ? 256 : 512; glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, shtx[k]); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, n, n, 0, GL_RGBA, GL_UNSIGNED_BYTE, 0); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); glBindFramebuffer(GL_FRAMEBUFFER, shfb[k]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, shtx[k], 0); }
    glBindRenderbuffer(GL_RENDERBUFFER, shdp); glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT16, 512, 512); glBindFramebuffer(GL_FRAMEBUFFER, shfb[0]); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, shdp); if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) SAY("no shadows\n"); glBindFramebuffer(GL_FRAMEBUFFER, 0); SAY("%s, %s, %dx%d, %d samples\n", (const char *)glGetString(GL_RENDERER), (const char *)glGetString(GL_VERSION), scrw, scrh, msaa);
}
#endif
static void surface(void) {
    int w, h, k = p_ready(&w, &h); scrw = w; scrh = h; e_wide = (int)((s64)w * 4096 / MAX(1, h)); ui_w = 192.f * w / MAX(1, h);
#if defined MODERN && defined DELUXE
    extern int e_anew; if (!k && e_anew > 0 && !e_busy && !--e_anew) { flushed(); for (int i = 0; i < ntex; i++) texout(tex + i), texin(tex + i); tex_(-1, 0); bound = -1; }
#endif
    if (!k) return;
    gl_(); void (*b)(void) = e_busy; e_busy = 0; for (int i = 0; i < ntex; i++) tex[i].t = tex[i].a = tex[i].nrm = 0, texin(tex + i); for (int i = 0; i < 256; i++) if (gm[i].m) upm(gm + i); for (int i = 0; i < 128; i++) if (ms[i].v) upg(ms + i); e_busy = b;
}
static void flushed(void) { ncmd = 0; }
#ifndef MODERN
int p_need(void);      // whether anybody will look at this picture (tests skip the others)
static void submit(void) {
    if (!p_need()) { e_2d(); u_flush(); return; } e_2d(); u_flush(); clock_ = p_vbl() % 100000 * .03f; glBindBuffer(GL_ARRAY_BUFFER, sbuf); glBufferData(GL_ARRAY_BUFFER, MAX(ndv, 1) * sizeof(Wv), dv, GL_STREAM_DRAW); glBindBuffer(GL_ARRAY_BUFFER, fbuf); glBufferData(GL_ARRAY_BUFFER, MAX(nfv, 1) * sizeof(Wv), fvb, GL_STREAM_DRAW); corners(-1, 0); if (sh_.on) shadows();
    glViewport(0, 0, scrw, scrh); glDepthMask(1); u32 q = clearc;
#ifdef HOLES
    q = 0xff00ff;      // for tests: whatever nothing was drawn on
#endif
    glClearColor((q >> 16 & 255) / 255.f, (q >> 8 & 255) / 255.f, (q & 255) / 255.f, 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); scene(); over(); GLenum e = glGetError(); static int said; if (e && said++ < 5) SAY("gl: %x\n", e);
}
#endif
void e_vsync(int n) { submit(); static int last; p_swap(); (void)n; int v = p_vbl(); if (v - last > 2 && v - last < 9) e_detail = MAX(.22f, e_detail * .985f); else if (v - last < 2) e_detail = MIN(FULL, e_detail * 1.001f);
#ifdef MODERN
    if (v - last < 9) pace3(v - last > 1);
#ifdef DELUXE
    crawl3();
#endif
#endif
    last = v; surface(); }      // the last picture stays in the list: it can be shown again, darker
void e_init(void) { for (int i = 0; i <= 4096; i++) sintab[i] = (s16)lrintf(4096 * sinf(i * 6.28318530718f / 4096)); e_soft(0xffffff, 0x303848); surface(); }
void u_touch(u32 *keys, float *px, float *py);      // ui.c: what the painted buttons say
void e_input(void) {
    tapped = 0; Finger old[6]; memcpy(old, fin, sizeof old); memset(fin, 0, sizeof fin); for (int i = 0; i < 6; i++) { int id; float x, y; if (!p_finger(i, &id, &x, &y)) continue; Finger *f = fin + i; f->on = 1; f->id = id; f->x = x * ui_w; f->y = y * 192; f->x0 = f->x; f->y0 = f->y; for (int j = 0; j < 6; j++) if (old[j].on && old[j].id == id) f->x0 = old[j].x0, f->y0 = old[j].y0, f->t = old[j].t + 1; if (!f->t) tapped = 1, tapx = f->x, tapy = f->y; }
    u32 h = p_keys(); float x, y, cx, cy; p_axis(&x, &y, &cx, &cy); 
#ifdef DELUXE
    pad_real = 600;      // no painted buttons on a computer
#else
    if (h || fabsf(x) > .3f || fabsf(y) > .3f) pad_real = 600; else if (tapped) pad_real = 0; else if (pad_real) pad_real--;
#endif
     float l = sqrtf(x * x + y * y); if (l < .18f) x = y = 0; else { float q = MIN(1, (l - .18f) / .72f) / l; x *= q; y *= q; } u_touch(&h, &x, &y); if (x > .5f) h |= DK_RIGHT; if (x < -.5f) h |= DK_LEFT; if (y > .6f) h |= DK_UP; if (y < -.6f) h |= DK_DOWN; padx = FX(x); pady = FX(y); camx = FX(cx); camy = FX(cy); u32 p = held; held = h; down = h & ~p;
}
