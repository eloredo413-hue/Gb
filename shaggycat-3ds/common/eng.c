#include <malloc.h>
#include <zlib.h>
#include "eng.h"
#include <citro3d.h>
#include <stdio.h>
#include <math.h>
#include "skin_shbin.h"
#include "flat_shbin.h"
u32 __stacksize__ = 0x30000;
u32 __ctru_heap_size = 10 << 20;      // little is needed here; all the rest of the memory is for pictures and models (left alone, the system would keep half of it back, and the last pictures of a big place would not fit)
#ifdef LOG
#define SAY(...) do { FILE *f_ = fopen("sdmc:/say.txt", "a"); fprintf(f_, __VA_ARGS__); fclose(f_); } while (0)
#else
#define SAY(...)
#endif
#ifdef HOOK      // for tests: where the time goes, once a second
float e_fake; static u64 t_[8]; static int tn_; static void lap(int k) { static u64 q; u64 n = svcGetSystemTick(); t_[k] += n - q; q = n; }
void e_lap(int k) { lap(k); }
#else
#define lap(k)
#endif
Cam cam; Mtx camrot; int e_missing, e_usep, e_usev, e_polys, e_lim = 60000, e_wide = FX(400 / 240.f), e_focus = 9 * ONE, e_texbytes, e_half, e_quit; u32 held, down; int tx, ty, tdown, theld, padx, pady, camx, camy;
int e_vbl(void) { return (int)C3D_FrameCounter(0); }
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
// a squeezed file (tools/pack3.py), read a piece at a time
void (*e_busy)(void); int e_new; static int inbusy; static void breathe(void) { if (e_busy && !inbusy) { inbusy = 1; e_busy(); inbusy = 0; } }
static int unsqueeze(FILE *f, u8 *to, int z) { static u8 in[0x8000]; z_stream s = { 0 }; if (inflateInit(&s) != Z_OK) return 0; s.next_out = to; s.avail_out = z; int r = Z_OK; while (r == Z_OK) { if (!s.avail_in) { s.avail_in = fread(in, 1, sizeof in, f); s.next_in = in; if (!s.avail_in) break; breathe(); } r = inflate(&s, Z_NO_FLUSH); } z = s.total_out; inflateEnd(&s); return z; }
void *e_file(const char *n, int *size, int lin) { char p[64]; snprintf(p, sizeof p, "romfs:/%s", n); FILE *f = fopen(p, "rb"); if (!f) return 0; fseek(f, 0, SEEK_END); int z = ftell(f), q = 0; fseek(f, 0, SEEK_SET); setvbuf(f, 0, _IONBF, 0); u32 hd[2] = { 0 }; if (fread(hd, 1, 8, f) == 8 && hd[0] == 0x31305153) q = z - 8, z = hd[1]; else fseek(f, 0, SEEK_SET); void *b = lin ? linearMemAlign(z + 16, 0x80) : malloc(z + 16); if (b) { if (q) z = unsqueeze(f, b, z); else { int k = 0, w; while (k < z && (w = fread((u8 *)b + k, 1, MIN(z - k, 0x20000), f)) > 0) k += w, breathe(); z = k; } if (lin) GSPGPU_FlushDataCache(b, z); if (size) *size = z; } fclose(f); return b; }
typedef struct { C3D_Tex t; float w, h; int alpha; } Tx; static Tx tex[256]; static void gpu_idle(void); static int ntex, bound = -1, marks[8], nmark;
// file: width and height in DS dots, real width and height, format, levels, sees through; 16 bytes
#ifdef HOOK
static char texn[256][16];
#endif
int e_tex(const char *n, int rep) {
#ifdef HOOK
    if (ntex < 256 && n) snprintf(texn[ntex], 16, "%s", n);
#endif
    if (ntex >= 256 || !n) return -1; int z; u8 *b = e_file(n, &z, 1); if (!b) { e_missing++; return -1; } u16 *h = (u16 *)b; Tx *t = tex + ntex; t->w = h[0]; t->h = h[1]; t->alpha = h[6]; int lv = h[5];
    C3D_TexInitParams q = { .width = h[2], .height = h[3], .maxLevel = lv, .format = h[4], .type = GPU_TEX_2D, .onVram = (rep & 4) && vramSpaceFree() > (u32)z + 65536 }; if (!C3D_TexInitWithParams(&t->t, NULL, q)) { q.onVram = false; if (!C3D_TexInitWithParams(&t->t, NULL, q)) { linearFree(b); e_missing++; return -1; } }
    u8 *s = b + 16; if (q.onVram) { GSPGPU_FlushDataCache(b, z); for (int l = 0; l <= lv; l++) { u32 k; void *d = C3D_Tex2DGetImagePtr(&t->t, l, &k); C3D_SyncTextureCopy((u32 *)s, 0, (u32 *)d, 0, k, 8); s += k; } } else { for (int l = 0; l <= lv; l++) { u32 k; void *d = C3D_Tex2DGetImagePtr(&t->t, l, &k); memcpy(d, s, k); s += k; } C3D_TexFlush(&t->t); } e_texbytes += z; linearFree(b);
    C3D_TexSetFilter(&t->t, GPU_LINEAR, GPU_LINEAR); if (lv) C3D_TexSetFilterMipmap(&t->t, GPU_LINEAR); C3D_TexSetWrap(&t->t, rep & 1 ? GPU_REPEAT : GPU_CLAMP_TO_EDGE, rep & 2 ? GPU_REPEAT : GPU_CLAMP_TO_EDGE); return ntex++;
}
void e_texload(int i, const char *n) { gpu_idle(); C3D_TexDelete(&tex[i].t); int k = ntex; ntex = i; int r = e_tex(n, 0); if (r < 0) C3D_TexInit(&tex[i].t, 8, 8, GPU_RGB565), tex[i].w = tex[i].h = 8; ntex = k; }      // another picture in the same place
int e_texnew(int w, int h) { if (ntex >= 256) return -1; Tx *t = tex + ntex; if (!C3D_TexInit(&t->t, w, h, GPU_RGB565)) return -1; memset(t->t.data, 0, w * h * 2); C3D_TexFlush(&t->t); t->w = w; t->h = h; t->alpha = 0; C3D_TexSetFilter(&t->t, GPU_LINEAR, GPU_LINEAR); return ntex++; }
void e_texput(int i, const u16 *px, int st, int x0, int y0, int w, int h) { C3D_Tex *t = &tex[i].t; u16 *d = t->data; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { int X = x0 + x, Y = t->height - 1 - (y0 + y), m = 0; for (int b = 0; b < 3; b++) m |= (X >> b & 1) << b * 2 | (Y >> b & 1) << (b * 2 + 1); d[((Y >> 3) * (t->width >> 3) + (X >> 3)) * 64 + m] = px[y * st + x]; } C3D_TexFlush(t); }
int e_texmark(void) { marks[nmark] = ntex; return nmark++; }
static int ncmd, bak, npol, nver; void e_texreset(int m) { gpu_idle(); ncmd = 0; while (ntex > marks[m]) C3D_TexDelete(&tex[--ntex].t); nmark = m + 1; bound = -1; }
void e_bind(int t) { bound = t >= ntex ? -1 : t; }
// ------------------------------------------------------------------ the picture as a list
#define NCMD 3000
#define NDV 24000
#define NBF (NBONE * 12 * 170)
typedef struct { C3D_FVec tint, sun, sunc, fil, filc, sky, gnd; } Lamp;
typedef struct { u8 type, pass, alpha, lamp, fog, nb; u16 fl; s16 tex, tex2; const void *v; const u16 *ix; int first, n; const C3D_FVec *b; float o[3], s[3], u[4]; } Cmd;      // type 0: flat shapes, 1: ground, 2: model
static Cmd cmd[NCMD]; static Wv *dv[2]; static int ndv; static C3D_FVec *bf; static int nbf; static Lamp lamps[200]; static int nlamp; static C3D_FogLut lut[8]; static u32 fogc[8]; static int nfog, fogon;
static float tint_[3] = { 1, 1, 1 }; void e_tint(u32 c) { for (int i = 0; i < 3; i++) tint_[i] = (c >> (16 - 8 * i) & 255) / 255.f; }
static struct { int al, fl; } pol; static V3 eye; static float tanx_, tany_, znear, zfar, camR[9], shx, shy; static u32 clearc = 0xff000000;
static struct { float d[2][3], c[2][3], dif[3], amb[3], rim, shade; } L_; static int lampnew = 1;
static C3D_FVec fv(float x, float y, float z, float w) { return FVec4_New(x, y, z, w); }
static float qf(int v) { return v * (1 / 4096.f); }
void e_light(int k, int x, int y, int z, u32 c) { if (k > 1) return; float l = sqrtf((float)x * x + (float)y * y + (float)z * z); if (l < 1) l = 1; L_.d[k][0] = -x / l; L_.d[k][1] = -y / l; L_.d[k][2] = -z / l; for (int i = 0; i < 3; i++) L_.c[k][i] = (c >> (16 - 8 * i) & 255) / 255.f; lampnew = 1; }
void e_amb(u32 d, u32 a) { for (int i = 0; i < 3; i++) L_.dif[i] = (d >> (16 - 8 * i) & 255) / 160.f, L_.amb[i] = (a >> (16 - 8 * i) & 255) / 112.f; lampnew = 1; }
void e_soft(u32 key, u32 fill) { e_light(0, 1700, -3000, -2300, key); e_light(1, -1500, 2600, -2000, fill); e_amb(0xa0a0a0, 0x707078); }
void e_shine(int rim, int shade) { L_.rim = qf(rim); L_.shade = qf(shade); lampnew = 1; }
static int lamp(void) {
    if (!lampnew && nlamp) return nlamp - 1; if (nlamp >= 200) return 199; lampnew = 0; Lamp *q = lamps + nlamp; float *k = L_.c[0], *f = L_.c[1], *d = L_.dif, *a = L_.amb, s = L_.shade; q->sun = fv(L_.d[0][0], L_.d[0][1], L_.d[0][2], 0); q->fil = fv(L_.d[1][0], L_.d[1][1], L_.d[1][2], 0); q->sunc = fv(k[0] * d[0] * .74f * s, k[1] * d[1] * .72f * s, k[2] * d[2] * .68f * s, 0); q->filc = fv(f[0] * .6f, f[1] * .6f, f[2] * .6f, 0);
    q->sky = fv(k[0] * a[0] * .52f, k[1] * a[1] * .55f, k[2] * a[2] * .62f, L_.rim); q->gnd = fv(k[0] * a[0] * .36f, k[1] * a[1] * .33f, k[2] * a[2] * .34f, 0); return nlamp++;
}
void e_fog(u32 rgb, int start, int end, int max) {
    fogon = end > 0; if (!fogon || nfog >= 8) { fogon = 0; return; } float dat[257], s = qf(start), e = qf(end), m = max / 127.f; float vals[129]; for (int i = 0; i <= 128; i++) { float z = zfar + (znear - zfar) * i / 128.f; float t = CLAMP((z - s) / (e - s), 0, 1); vals[i] = 1 - m * t; } for (int i = 0; i < 128; i++) dat[i] = vals[i], dat[i + 128] = vals[i + 1] - vals[i]; FogLut_FromArray(&lut[nfog], dat); fogc[nfog++] = rgb; clearc = rgb;
}
static float scroll_[4]; void e_begin(void) {
    int cy = cosq(cam.yaw), sy = sinq(cam.yaw), cp = cosq(cam.pitch), sp = sinq(cam.pitch), r[9] = { cy, -(sy * sp >> 12), sy * cp >> 12, 0, cp, sp, -sy, -(cy * sp >> 12), cy * cp >> 12 }; for (int i = 0; i < 9; i++) camrot.m[i] = r[i], camR[i] = qf(r[i]); camrot.m[9] = camrot.m[10] = camrot.m[11] = 0;
    eye = cam.eye; tany_ = qf(cam.tanv); tanx_ = tany_ * qf(e_wide); znear = qf(cam.near); zfar = qf(cam.far); shx = qf(cam.shiftx); shy = qf(cam.shifty); ncmd = ndv = nbf = nlamp = nfog = 0; lampnew = 1; fogon = 0; bound = -1; e_polys = npol = nver = 0; pol.al = 31; pol.fl = 0; L_.rim = .55f; L_.shade = 1; memset(scroll_, 0, sizeof scroll_);
}
static int bytex(const void *a, const void *b) { const Cmd *p = a, *q = b; return p->tex != q->tex ? p->tex - q->tex : p->tex2 - q->tex2; }
void e_end(void) { int i = 0; while (i < ncmd && !(cmd[i].type == 1 && cmd[i].pass == 1)) i++; int j = i; while (j < ncmd && cmd[j].type == 1 && cmd[j].pass == 1) j++; if (j - i > 1) qsort(cmd + i, j - i, sizeof *cmd, bytex);      // the ground: all of one picture together
    e_usep = npol; e_usev = nver; }
void e_poly(int al, int id, int fl) { (void)id; pol.al = CLAMP(al, 0, 31); pol.fl = fl; }
static Cmd *add(int type) { static Cmd none; if (ncmd >= NCMD) return &none; Cmd *c = cmd + ncmd++; c->type = type; c->fl = pol.fl; c->alpha = pol.al >= 31 ? 255 : pol.al * 8 + 4; c->pass = pol.fl & F_BACK ? 0 : pol.fl & F_DECAL ? 2 : pol.al < 31 || pol.fl & F_ADD ? 3 : 1; c->tex = bound; c->tex2 = -1; c->fog = pol.fl & F_FOG && fogon ? nfog : 0; c->n = 0; return c; }
// ------------------------------------------------------------------ models
static void rows(C3D_FVec *o, const Mtx *w, const s16 *p) {      // the bone's move, then the thing's place, seen from the eye
    float W[9], T[3] = { qf(w->m[9] - eye.x), qf(w->m[10] - eye.y), qf(w->m[11] - eye.z) }; for (int i = 0; i < 9; i++) W[i] = qf(w->m[i]);
    if (!p) { for (int i = 0; i < 3; i++) o[i] = fv(W[i], W[3 + i], W[6 + i], T[i]); return; }
    float B[12]; for (int i = 0; i < 12; i++) B[i] = qf(p[i]); for (int i = 0; i < 3; i++) o[i] = fv(W[i] * B[0] + W[3 + i] * B[1] + W[6 + i] * B[2], W[i] * B[3] + W[3 + i] * B[4] + W[6 + i] * B[5], W[i] * B[6] + W[3 + i] * B[7] + W[6 + i] * B[8], W[i] * B[9] + W[3 + i] * B[10] + W[6 + i] * B[11] + T[i]);
}
static const C3D_FVec *lastb; static int lastn, lastt; static Cmd lastc;
static int coarse, e_far_ = 13; float e_detail = 1; void e_lod(int blocks) { e_far_ = blocks; }
static void part(const Model *m, int k) { Cmd *c = add(2); *c = lastc; k += coarse * m->nlists; c->ix = (const u16 *)((const u8 *)m + m->tab[k * 2]); c->n = m->tab[k * 2 + 1]; npol += c->n / 3; e_polys = npol; }
#define W0(w, i) (qf(w->m[i]) * 1.f)
static void model(const Model *m, int t, const s16 (*pose)[12], const Mtx *w, int al, int fl) {
    int n = pose ? MIN(m->nb, NBONE) : 1; if (nbf + n * 3 > NBF / 4 || ncmd >= NCMD - 4) { lastc.n = 0; return; } C3D_FVec *b = bf + bak * (NBF / 4) + nbf; nbf += n * 3; for (int i = 0; i < n; i++) rows(b + i * 3, w, pose ? pose[i] : 0);
    { V3 p = { w->m[9] - eye.x, w->m[10] - eye.y, w->m[11] - eye.z }; float X = qf(p.x), Y = qf(p.y), Z = qf(p.z), s = MAX(ABS(W0(w, 0)), ABS(W0(w, 4))), f = s * qf(m->radius) * e_detail, d = X * X + Y * Y + Z * Z; f *= f; coarse = e_far_ > 90 ? 0 : d < f * 16 ? 0 : d < f * 90 ? 1 : d < f * 640 ? 2 : 3; }      // by its size on the screen
    pol.al = al; pol.fl = fl; bound = t; Cmd *c = add(2); c->v = (const u8 *)m + m->vofs; c->b = b; c->nb = n; c->lamp = lamp(); lastc = *c; ncmd--; lastb = b; lastn = n; lastt = t; nver += m->nv; part(m, 0);
}
void e_part(const Model *m, int n) { if (ncmd < NCMD - 1 && n < m->nlists) part(m, n); }
void e_model(const Model *m, int t, const Mtx *w, int id, int al, int fl) { (void)id; model(m, t, 0, w, al, fl); }
static const u32 *animtab(const Model *m, int a) { return m->tab + m->nlists * 8 + a * 2; }      // every list four times, from fine to coarse
static s16 pose[NBONE][12];
// a pose turned head over heels, about the middle of the body
static void tip(s16 (*p)[12], int n, float a) { float c = cosf(a), s = sinf(a); for (; n--; p++) for (int k = 0; k < 4; k++) { s16 *v = *p + k * 3; float o = k == 3 ? 2600 : 0, y = v[1] - o, z = v[2]; v[1] = (s16)(y * c - z * s + o); v[2] = (s16)(y * s + z * c); } }
static void getpose(const Actor *a, s16 *o) {
    const Model *m = a->m; const u32 *t = animtab(m, a->anim); int n = t[1] & 0xffff, loop = t[1] >> 16 & 1, f = a->pos >> 8, k = a->pos & 255, len = m->nb * 12; const s16 *F = (const s16 *)((const u32 *)m + t[0]); int g = f + 1; if (f >= n) f = loop ? f % n : n - 1; if (g >= n) g = loop ? 0 : n - 1;
    const s16 *p = F + f * len, *q = F + g * len; for (int i = 0; i < len; i++) o[i] = p[i] + ((q[i] - p[i]) * k >> 8);
    if (a->blend > 0 && a->from) { const s16 *z = a->from[0]; int w = a->blend * 256 / a->blen; static s16 zz[NBONE][12]; if (a->turn) { memcpy(zz, z, len * 2); tip(zz, m->nb, -a->turn); z = zz[0]; } for (int i = 0; i < len; i++) o[i] += (z[i] - o[i]) * w >> 8; if (a->turn) tip((s16 (*)[12])o, m->nb, a->turn * w / 256); }
}
static float pitch_(const s16 *m) { return atan2f(-m[7], m[8]); }
int a_grown; void a_reset(Actor *a, int n) { for (; n--; a++) { s16 (*f)[12] = a->from; memset(a, 0, sizeof *a); a->from = f; } }
void a_play(Actor *a, int anim, int blend) { if (a->anim == anim) return; if (!a->from) a->from = calloc(NBONE, 24); if (a->bones != a->m->nb) { if (a->bones) blend = 0; a->bones = a->m->nb; } if (blend && a->from) { getpose(a, pose[0]); memcpy(a->from, pose, a->m->nb * 24); } a->anim = anim; a->pos = 0; a->blend = 0; a->turn = 0;
    // from one way up to another: he turns round on the way, instead of being pressed flat
    if (blend && a->from) { getpose(a, pose[0]); float t = pitch_(a->from[0]) - pitch_(pose[0]); while (t > 3.1416f) t -= 6.2832f; while (t < -3.1416f) t += 6.2832f; if (fabsf(t) > .9f) a->turn = t; }
    a->blend = a->blen = blend; }
#ifdef HOOK
int e_watch;      // so many frames are timed after a place has loaded
#endif
int e_rate = 1;      // how many steps of the game this picture stands for
void a_tick(Actor *a, int sp) { sp *= e_rate; u32 t = animtab(a->m, a->anim)[1]; int n = (t & 0xffff) << 8; a->pos += sp * ((int)(t >> 20) + 1); if (t >> 16 & 1) { while (a->pos >= n) a->pos -= n; while (a->pos < 0) a->pos += n; } else if (a->pos > n - 256) a->pos = n - 256; if (a->blend > 0) a->blend = MAX(0, a->blend - e_rate); }
int a_done(const Actor *a) { u32 t = animtab(a->m, a->anim)[1]; return !(t >> 16 & 1) && a->pos >= ((int)(t & 0xffff) - 1) << 8; }
void a_bone(const Actor *a, const Mtx *w, int b, V3 at, V3 *o) { getpose(a, pose[0]); const s16 *m = pose[b]; V3 q = { m[9] + ((at.x * m[0] + at.y * m[3] + at.z * m[6]) >> 12), m[10] + ((at.x * m[1] + at.y * m[4] + at.z * m[7]) >> 12), m[11] + ((at.x * m[2] + at.y * m[5] + at.z * m[8]) >> 12) }; m_place(w, q, o); }
void e_actor(Actor *a, int t, const Mtx *w, int id, int al, int fl) { (void)id; getpose(a, pose[0]); model(a->m, t, (const s16 (*)[12])pose, w, al, fl); }
// ------------------------------------------------------------------ the ground
void e_scroll(float s, float t, float l, float m) { scroll_[0] = s; scroll_[1] = t; scroll_[2] = l; scroll_[3] = m; }
void e_ground(const Wv *v, const u16 *ix, int n, int t, int light, const Mtx *w, int fl) { int al = pol.al; pol.fl = fl; bound = t; Cmd *c = add(1); (void)al; c->tex2 = light; c->v = v; c->ix = ix; c->n = n; for (int i = 0; i < 3; i++) c->o[i] = qf(w->m[9 + i] - (i == 0 ? eye.x : i == 1 ? eye.y : eye.z)), c->s[i] = qf(w->m[i * 4]); memcpy(c->u, scroll_, sizeof c->u); npol += n / 3; }
// ------------------------------------------------------------------ flat shapes
u32 gx_col, gx_tc; static u32 prim; static int pk; static Wv pv[4]; static Mtx wm; static int fresh; static float wq[12];
void e_world(const Mtx *w) { wm = *w; for (int i = 0; i < 9; i++) wq[i] = qf(w->m[i]); wq[9] = qf(w->m[9] - eye.x); wq[10] = qf(w->m[10] - eye.y); wq[11] = qf(w->m[11] - eye.z); }
u32 *gx_begin(void) { pk = 0; return &prim; }
static Wv *room(int n) { Cmd *c = ncmd ? cmd + ncmd - 1 : 0; int al = pol.al >= 31 ? 255 : pol.al * 8 + 4; if (ndv + n > NDV) return 0; if (!c || c->type || c->tex != bound || c->fl != pol.fl || c->alpha != al || c->first + c->n != ndv) { c = add(0); if (c->type || ncmd >= NCMD) return 0; c->first = ndv; } c->n += n; Wv *v = dv[bak] + ndv; ndv += n; npol += n / 3; return v; }
static u32 rgba5(u32 c) { u32 r = c & 31, g = c >> 5 & 31, b = c >> 10 & 31; return (r << 3 | r >> 2) | (g << 3 | g >> 2) << 8 | (b << 3 | b >> 2) << 16 | 0xff000000; }
static void corner_(Wv q) { pv[pk < 4 ? pk : 3] = q; pk++; int m = prim; Wv *o;
    if (m == GL_TRIANGLES && pk == 3) { if ((o = room(3))) memcpy(o, pv, 3 * sizeof *o); pk = 0; }
    else if (m == GL_QUADS && pk == 4) { if ((o = room(6))) o[0] = pv[0], o[1] = pv[1], o[2] = pv[2], o[3] = pv[0], o[4] = pv[2], o[5] = pv[3]; pk = 0; }
    else if (m == GL_TRIANGLE_STRIP && pk == 3) { static int odd; if (fresh) odd = 0; if ((o = room(3))) o[0] = pv[odd & 1], o[1] = pv[!(odd & 1)], o[2] = pv[2]; pv[0] = pv[1]; pv[1] = pv[2]; pk = 2; odd++; }
    else if (m == GL_QUAD_STRIP && pk == 4) { if ((o = room(6))) o[0] = pv[0], o[1] = pv[1], o[2] = pv[3], o[3] = pv[0], o[4] = pv[3], o[5] = pv[2]; pv[0] = pv[2]; pv[1] = pv[3]; pk = 2; } }
void e_vtxf(float x, float y, float z, float s, float t, u32 c) { corner_((Wv){ x * wq[0] + y * wq[3] + z * wq[6] + wq[9], x * wq[1] + y * wq[4] + z * wq[7] + wq[10], x * wq[2] + y * wq[5] + z * wq[8] + wq[11], s, t, 0, 0, c }); }
void e_vtx(int x, int y, int z) { float s = 0, t = 0; if (bound >= 0) s = (s16)gx_tc / (16 * tex[bound].w), t = 1 - (s16)(gx_tc >> 16) / (16 * tex[bound].h); e_vtxf(qf(x), qf(y), qf(z), s, t, rgba5(gx_col)); }
static void toview(V3 p, V3 *o) { const int *r = camrot.m; p.x -= eye.x; p.y -= eye.y; p.z -= eye.z; o->x = mulq(p.x, r[0]) + mulq(p.y, r[3]) + mulq(p.z, r[6]); o->y = mulq(p.x, r[1]) + mulq(p.y, r[4]) + mulq(p.z, r[7]); o->z = mulq(p.x, r[2]) + mulq(p.y, r[5]) + mulq(p.z, r[8]); }
int e_zcut = -0x40000000;      // nothing beyond this line is drawn: a hall that lies behind a hill
int e_seen(V3 p, int r) { if (p.z < e_zcut) return 0; V3 q; toview(p, &q); int z = -q.z; if (z < -r || z > cam.far + r) return 0; int tw = mulq(cam.tanv, e_wide), hx = mulq(z, tw) + r + (r >> 1), hy = mulq(z, cam.tanv) + r + (r >> 1); q.x -= mulq(z, mulq(cam.shiftx, tw)); q.y -= mulq(z, mulq(cam.shifty, cam.tanv)); if (ABS(q.x) > hx || ABS(q.y) > hy) return 0; return MAX(z, 1); }
void e_quad(V3 p, int w, int h, int u0, int v0, int u1, int v1, int rot, u32 col, int al, int id) {
    (void)id; if (al < 1) return; pol.al = MIN(al, 31); pol.fl = (pol.fl & (F_ADD | F_NOZ | F_BACK)) | F_FLAT | F_TWO; float c = qf(cosq(rot)), s = qf(sinq(rot)), W = qf(w) / 2, H = qf(h) / 2, *r = camR; float X[3] = { qf(p.x - eye.x), qf(p.y - eye.y), qf(p.z - eye.z) }, a[3], b[3]; if (-(X[0] * r[2] + X[1] * r[5] + X[2] * r[8]) < znear) return;
    for (int i = 0; i < 3; i++) { float R = r[i * 3], U = r[i * 3 + 1]; a[i] = (R * c + U * s) * W; b[i] = (U * c - R * s) * H; } u32 k = (col >> 16 & 255) | (col & 0xff00) | (col & 255) << 16 | 0xff000000; float S = bound >= 0 ? tex[bound].w : 1, T = bound >= 0 ? tex[bound].h : 1, s0 = u0 / S, s1 = u1 / S, t0 = 1 - v0 / T, t1 = 1 - v1 / T; Wv *o = room(6); if (!o) return;
    #define Q(sx, sy, S_, T_) (Wv){ X[0] + sx a[0] + sy b[0], X[1] + sx a[1] + sy b[1], X[2] + sx a[2] + sy b[2], S_, T_, 0, 0, k }
    Wv q[4] = { Q(-, -, s0, t1), Q(+, -, s1, t1), Q(+, +, s1, t0), Q(-, +, s0, t0) }; o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[0]; o[4] = q[2]; o[5] = q[3];
}
// ------------------------------------------------------------------ over the picture, and the lower screen
#define NFV 9000
typedef struct { s16 tex; u8 scr; int first, n; } Fc; static Fc fc[1200]; static int nfc, nfv, scr2; static Wv *fvb[2];
void e_2d(int s) { if (s < 0) { nfc = nfv = 0; return; } scr2 = s; }
void e_flat(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int t, u32 c) { e_flat2(x, y, w, h, s0, t0, s1, t1, t, c, c); }
void e_flat2(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int t, u32 c, u32 b) {
    if (nfv + 6 > NFV) return; Fc *f = nfc ? fc + nfc - 1 : 0; if (!f || f->tex != t || f->scr != scr2) { if (nfc >= 1200) return; f = fc + nfc++; f->tex = t; f->scr = scr2; f->first = nfv; f->n = 0; } Wv *o = fvb[bak] + nfv; nfv += 6; f->n += 6;
    Wv q[4] = { { x, y + h, -.5f, s0, t1, 0, 0, b }, { x + w, y + h, -.5f, s1, t1, 0, 0, b }, { x + w, y, -.5f, s1, t0, 0, 0, c }, { x, y, -.5f, s0, t0, 0, 0, c } }; o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[0]; o[4] = q[2]; o[5] = q[3];
}
// ------------------------------------------------------------------ drawing it all
typedef struct { DVLB_s *d; shaderProgram_s p; C3D_AttrInfo a; } Prog; static Prog skin, flat; static int uP, uT, uS, uSc, uF, uFc, uSk, uG, uB, fP, fT, fO, fS, fU; static C3D_RenderTarget *mono, *eyes[2], *bot; static int curp;
static void load_(Prog *p, const u8 *b, u32 n, int k) { p->d = DVLB_ParseFile((u32 *)b, n); shaderProgramInit(&p->p); shaderProgramSetVsh(&p->p, &p->d->DVLE[0]); AttrInfo_Init(&p->a); AttrInfo_AddLoader(&p->a, 0, GPU_FLOAT, 3); AttrInfo_AddLoader(&p->a, 1, GPU_FLOAT, 2); if (k) AttrInfo_AddLoader(&p->a, 2, GPU_BYTE, 4), AttrInfo_AddLoader(&p->a, 3, GPU_UNSIGNED_BYTE, 4); else AttrInfo_AddLoader(&p->a, 2, GPU_FLOAT, 2), AttrInfo_AddLoader(&p->a, 3, GPU_UNSIGNED_BYTE, 4); }
static void buf(const void *p, int st) { C3D_BufInfo *b = C3D_GetBufInfo(); BufInfo_Init(b); BufInfo_Add(b, p, st, 4, 0x3210); }
static void use(int k) { if (curp == k) return; curp = k; Prog *p = k ? &skin : &flat; C3D_BindProgram(&p->p); C3D_SetAttrInfo(&p->a); }
static void env_(int mode) {      // 0: colour, 1: picture x colour, 2: picture x light x 2, 3: ground: picture x baked light x 2 x colour
    static int cur = -1; if (mode < 0) { cur = -1; return; } if (mode == cur) return; cur = mode; C3D_TexEnv *e = C3D_GetTexEnv(0); C3D_TexEnvInit(e);
    if (mode == 0) C3D_TexEnvSrc(e, C3D_Both, GPU_PRIMARY_COLOR, 0, 0); else { C3D_TexEnvSrc(e, C3D_Both, GPU_TEXTURE0, mode == 3 ? GPU_TEXTURE1 : GPU_PRIMARY_COLOR, 0); C3D_TexEnvFunc(e, C3D_Both, GPU_MODULATE); if (mode > 1) C3D_TexEnvScale(e, C3D_RGB, GPU_TEVSCALE_2); }
    e = C3D_GetTexEnv(1); C3D_TexEnvInit(e); if (mode == 3) { C3D_TexEnvSrc(e, C3D_Both, GPU_PREVIOUS, GPU_PRIMARY_COLOR, 0); C3D_TexEnvFunc(e, C3D_Both, GPU_MODULATE); }
}
static C3D_Mtx proj_(float iod) {      // the screens lie on their side. the picture may be shifted on the lens; iod: how far this eye is from the middle
    C3D_Mtx m; Mtx_Zeros(&m); float n = znear, f = zfar, a = n / (n - f), b = f * n / (n - f), *r = camR, foc = qf(e_focus); float V[3][4] = { { r[0], r[3], r[6], -iod }, { r[1], r[4], r[7], 0 }, { r[2], r[5], r[8], 0 } }; float R[4][4];
    for (int i = 0; i < 4; i++) { float X = V[0][i], Y = V[1][i], Z = V[2][i]; R[0][i] = Y / tany_ + shy * Z; R[1][i] = -(X / tanx_ + shx * Z + (iod / (tanx_ * foc)) * -Z); R[2][i] = a * Z + (i == 3 ? b : 0); R[3][i] = -Z; }
    for (int i = 0; i < 4; i++) m.r[i] = fv(R[i][0], R[i][1], R[i][2], R[i][3]); return m;
}
static void putbones(int u, const C3D_FVec *v, int n) { memcpy(&C3D_FVUnif[GPU_VERTEX_SHADER][u], v, n * 16); for (int i = 0; i < n; i += 48) { int k = MIN(48, n - i); GPUCMD_AddWrite(GPUREG_VSH_FLOATUNIFORM_CONFIG, 0x80000000 | (u + i)); GPUCMD_AddWrites(GPUREG_VSH_FLOATUNIFORM_DATA, (const u32 *)(v + i), k * 4); } }      // one command carries 64 numbers of four at most
static void put4(int u, const C3D_FVec *v, int n) { memcpy(C3D_FVUnifWritePtr(GPU_VERTEX_SHADER, u, n), v, n * 16); }
// One picture of the ground is drawn in a hundred pieces that differ in nothing but where their corners' numbers lie. The words the library writes for such a piece are kept, and only two of them changed: a tenth of the work.
static int same(const Cmd *a, const Cmd *b) { return b->type == a->type && b->pass == a->pass && b->fl == a->fl && b->alpha == a->alpha && b->fog == a->fog && b->tex == a->tex && b->tex2 == a->tex2 && b->v == a->v && !memcmp(a->o, b->o, 40); }
static u32 same_[64]; static int nsame, at_ix, at_n; static void again(const u16 *ix, int n) {
    if (!nsame || gpuCmdBufOffset + nsame + 64 > gpuCmdBufSize) { u32 o = gpuCmdBufOffset; C3D_DrawElements(GPU_TRIANGLES, n, C3D_UNSIGNED_SHORT, ix); u32 k = gpuCmdBufOffset - o; if (nsame || k > 64) return; at_ix = at_n = -1; for (u32 i = 0; i < k; i += 2) { u32 r = gpuCmdBuf[o + i + 1] & 0xffff; if (r == GPUREG_INDEXBUFFER_CONFIG) at_ix = i; if (r == GPUREG_NUMVERTICES) at_n = i; if (gpuCmdBuf[o + i + 1] >> 20 & 0xff) return; } if (at_ix < 0 || at_n < 0) return; memcpy(same_, gpuCmdBuf + o, k * 4); same_[at_ix] -= osConvertVirtToPhys(ix); nsame = k; return; }
    u32 *d = gpuCmdBuf + gpuCmdBufOffset; memcpy(d, same_, nsame * 4); d[at_ix] += osConvertVirtToPhys(ix); d[at_n] = n; gpuCmdBufOffset += nsame;
}
static void scene(float iod) {
    C3D_Mtx P = proj_(iod), D = P; for (int i = 0; i < 4; i++) D.r[2].c[i] -= P.r[3].c[i] * .004f * znear / zfar; D.r[2].w -= .012f * znear / zfar; C3D_DepthMap(false, -1 / znear, 0);      /* depth grows evenly with the distance: with the usual way the chip's short numbers blur layers of paint into each other a few steps away */ curp = -1; env_(-1); int fog = -1, lam = -1, pas = -1, cull = -1, blend = -1, depth = -1, decal = -1; const C3D_FVec *bon = 0; int run_ = 0; int t0 = -2, t1 = -2; const void *vb = 0; float al = -1, last[14]; int have = 0, albr = -1;
    for (int pass = 0; pass < 4; pass++) for (int i = 0; i < ncmd; i++) {
        Cmd *c = cmd + i; if (c->pass != pass || c->n < 3) continue; int k = c->type == 2; if (curp != k) { use(k); decal = -1; lam = -1; bon = 0; vb = 0; al = -1; have = 0; }
        int dc = pass == 2; if (dc != decal) { decal = dc; C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, k ? uP : fP, dc ? &D : &P); }
        if (c->fog != fog) { fog = c->fog; if (fog) { C3D_FogGasMode(GPU_FOG, GPU_PLAIN_DENSITY, false); u32 q = fogc[fog - 1]; C3D_FogColor((q >> 16 & 255) | (q & 0xff00) | (q & 255) << 16); C3D_FogLutBind(&lut[fog - 1]); } else C3D_FogGasMode(GPU_NO_FOG, GPU_PLAIN_DENSITY, false); }
        int cu = c->fl & F_TWO ? 0 : c->fl & F_MIRROR ? 2 : 1; if (cu != cull) { cull = cu; C3D_CullFace(cu == 0 ? GPU_CULL_NONE : cu == 1 ? GPU_CULL_BACK_CCW : GPU_CULL_FRONT_CCW); }
        int bl = c->fl & F_ADD ? 1 : 0; if (bl != blend) { blend = bl; C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, bl ? GPU_ONE : GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE); }
        int de = pass == 0 ? 0 : pass > 1 || c->fl & F_NOZ ? 1 : 2; if (de != depth) { depth = de; C3D_DepthTest(de > 0, GPU_GEQUAL, de == 2 ? GPU_WRITE_ALL : GPU_WRITE_COLOR); }
        if (pass != pas) { pas = pass; C3D_AlphaTest(pass > 0, GPU_GREATER, pass == 1 ? 110 : 3); }
        if (c->tex >= 0 && c->tex != t0) t0 = c->tex, C3D_TexBind(0, &tex[t0].t); if (c->tex2 >= 0 && c->tex2 != t1) t1 = c->tex2, C3D_TexBind(1, &tex[t1].t); env_(k ? 2 : c->tex < 0 ? 0 : c->tex2 >= 0 ? 3 : 1);
        float a = c->alpha / 255.f;
        if (k) { if (c->lamp != lam) { lam = c->lamp; Lamp *l = lamps + lam; put4(uS, &l->sun, 1); put4(uSc, &l->sunc, 1); put4(uF, &l->fil, 1); put4(uFc, &l->filc, 1); put4(uSk, &l->sky, 1); put4(uG, &l->gnd, 1); } int br = c->fl & F_BRIGHT ? 1 : 0; if (a != al || br != albr) al = a, albr = br, C3D_FVUnifSet(GPU_VERTEX_SHADER, uT, br ? 1 : tint_[0], br ? 1 : tint_[1], br ? 1 : tint_[2], a); if (c->b != bon) { bon = c->b; putbones(uB, bon, c->nb * 3); } if (c->v != vb) buf(vb = c->v, 28); C3D_DrawElements(GPU_TRIANGLES, c->n, C3D_UNSIGNED_SHORT, c->ix); continue; }
        int tn = c->type == 1 && pass && !(c->fl & F_BRIGHT); float now[14] = { a, c->u[0], c->u[1], c->u[2], c->u[3], c->o[0], c->o[1], c->o[2], c->s[0], c->s[1], c->s[2], tn }; if (!c->type) { memset(now + 1, 0, 28); now[8] = now[9] = now[10] = 1; }
        if (!have || memcmp(now, last, sizeof now)) { have = 1; memcpy(last, now, sizeof now); C3D_FVUnifSet(GPU_VERTEX_SHADER, fT, tn ? tint_[0] : 1, tn ? tint_[1] : 1, tn ? tint_[2] : 1, a); C3D_FVUnifSet(GPU_VERTEX_SHADER, fU, now[1], now[2], now[3], now[4]); C3D_FVUnifSet(GPU_VERTEX_SHADER, fO, now[5], now[6], now[7], 0); C3D_FVUnifSet(GPU_VERTEX_SHADER, fS, now[8], now[9], now[10], 1); }
        const void *want = c->type ? c->v : dv[bak]; if (want != vb) buf(vb = want, sizeof(Wv)); if (c->type) { if (i && run_ == i && c->type == 1 && same(c, c - 1)) again(c->ix, c->n); else C3D_DrawElements(GPU_TRIANGLES, c->n, C3D_UNSIGNED_SHORT, c->ix); run_ = i + 1; } else C3D_DrawArrays(GPU_TRIANGLES, c->first, c->n);
    }
}
static void over(int s, float iod) {
    (void)iod; curp = -1; env_(-1); use(0); C3D_DepthMap(true, -1, 0); C3D_Mtx P; Mtx_OrthoTilt(&P, 0, s ? 256 : 320, 192, 0, 0, 1, false); C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, fP, &P); C3D_FVUnifSet(GPU_VERTEX_SHADER, fT, 1, 1, 1, 1); C3D_FVUnifSet(GPU_VERTEX_SHADER, fU, 0, 0, 0, 0); C3D_FVUnifSet(GPU_VERTEX_SHADER, fO, 0, 0, 0, 0); C3D_FVUnifSet(GPU_VERTEX_SHADER, fS, 1, 1, 1, 1);
    C3D_FogGasMode(GPU_NO_FOG, GPU_PLAIN_DENSITY, false); C3D_CullFace(GPU_CULL_NONE); C3D_DepthTest(false, GPU_ALWAYS, GPU_WRITE_COLOR); C3D_AlphaTest(false, GPU_GREATER, 0); C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE); buf(fvb[bak], sizeof(Wv));
    for (int i = 0; i < nfc; i++) if (fc[i].scr == s) { if (fc[i].tex >= 0) C3D_TexBind(0, &tex[fc[i].tex].t); env_(fc[i].tex >= 0); C3D_DrawArrays(GPU_TRIANGLES, fc[i].first, fc[i].n); }
}
static void gpu_idle(void); static int was3d, coarse_; float e_deep = 1; static u32 out1, out2;
// If the console cannot keep up, things further off get simpler, and then the picture is drawn with fewer dots; when there is time to spare they come back
static void pace(void) {
    float t = C3D_GetDrawingTime(), c = C3D_GetProcessingTime(); static float mean; static int slow; mean += (MAX(t, c * .9f) - mean) * .2f;
#ifdef HOOK
    extern float e_fake; if (e_fake) mean = e_fake * (e_detail * e_detail * .6f + .4f);
#endif
    if (mean > 29) e_detail = MAX(.30f, e_detail * .96f); else if (mean < 22) e_detail = MIN(1.f, e_detail * 1.01f); slow = mean > 29 && e_detail < .6f ? slow + 1 : 0;
    if (slow > 20 && coarse_ < 2 && !was3d) { slow = 0; e_detail = .8f; coarse_++; int w = coarse_ == 2 ? 240 : 480, h = 400, sc = coarse_ == 2 ? GX_TRANSFER_SCALE_NO : GX_TRANSFER_SCALE_X; gpu_idle(); C3D_RenderTargetDelete(mono); mono = C3D_RenderTargetCreate(w, h, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8); out2 = (out2 & ~GX_TRANSFER_SCALING(3)) | GX_TRANSFER_SCALING(sc); C3D_RenderTargetSetOutput(mono, GFX_TOP, GFX_LEFT, out2); }
} static void gpu_idle(void) { C3D_FrameSync(); if (C3D_FrameBegin(0)) C3D_FrameEnd(0); C3D_FrameSync(); }
static void submit(void) {
    e_2d(-1); u_flush(); GSPGPU_FlushDataCache(dv[bak], ndv * sizeof(Wv)); GSPGPU_FlushDataCache(fvb[bak], nfv * sizeof(Wv)); float sl = osGet3DSliderState(); int st = sl > .02f;
#ifdef HOLES
    clearc = 0xff00ff;      // for tests: whatever nothing was drawn on
#endif
    if (st != was3d) { gfxSet3D(st); was3d = st; if (st) { C3D_RenderTargetDetachOutput(mono); C3D_RenderTargetSetOutput(eyes[0], GFX_TOP, GFX_LEFT, out1); C3D_RenderTargetSetOutput(eyes[1], GFX_TOP, GFX_RIGHT, out1); } else { C3D_RenderTargetDetachOutput(eyes[0]); C3D_RenderTargetDetachOutput(eyes[1]); C3D_RenderTargetSetOutput(mono, GFX_TOP, GFX_LEFT, out2); } }
    SAY("begin\n"); if (!C3D_FrameBegin(C3D_FRAME_SYNCDRAW)) return; u32 cc = clearc << 8 | 255;
    if (st) { float io = qf(e_focus) * .028f * e_deep * sl; for (int e = 0; e < 2; e++) { C3D_RenderTargetClear(eyes[e], C3D_CLEAR_ALL, cc, 0); C3D_FrameDrawOn(eyes[e]); scene(e ? io : -io); over(0, 0); } }
    else { C3D_RenderTargetClear(mono, C3D_CLEAR_ALL, cc, 0); C3D_FrameDrawOn(mono); scene(0); over(0, 0); }
    C3D_RenderTargetClear(bot, C3D_CLEAR_COLOR, 0x000000ff, 0); C3D_FrameDrawOn(bot); over(1, 0); C3D_FrameEnd(0); SAY("end\n");
}
void snd_exit(void); void snd_rest(void); void snd_wake(void); static void bye(void) { snd_exit(); C3D_Fini(); romfsExit(); gfxExit(); }
// Going to the HOME Menu: everything the game holds is put down first and taken up again afterwards. What still ran while the menu was open could crash the console on the way back.
int e_away; static void rest(void) { gpu_idle(); C3D_FrameSync(); if (was3d) { gfxSet3D(false); C3D_RenderTargetDetachOutput(eyes[0]); C3D_RenderTargetDetachOutput(eyes[1]); C3D_RenderTargetSetOutput(mono, GFX_TOP, GFX_LEFT, out2); was3d = 0; } snd_rest(); irrstExit(); osSetSpeedupEnable(false); gspWaitForVBlank(); }
static void wake(void) { osSetSpeedupEnable(true); irrstInit(); snd_wake(); for (int i = 0; i < 2; i++) gspWaitForVBlank(); held = down = 0; theld = tdown = 0; }
static bool alive(void) { bool away = aptShouldJumpToHome() || aptShouldClose() || e_away; if (!away) return aptMainLoop(); e_away = 0; rest(); bool on = aptMainLoop(); if (on) wake(); return on; }
void e_vsync(int n) {      // shows what was drawn and starts a clean sheet: what is drawn next must not change what the chip still reads
    lap(0);
    SAY("vsync %d cmd %d dv %d fl %d\n", e_vbl(), ncmd, ndv, nfv); static int last; if (!alive()) { e_quit = 1; bye(); exit(0); } while (e_vbl() - last < n) gspWaitForVBlank(); last = e_vbl(); lap(1); submit(); pace(); lap(2); int o = bak; bak ^= 1; memcpy(dv[bak], dv[o], ndv * sizeof(Wv)); memcpy(bf + bak * (NBF / 4), bf + o * (NBF / 4), nbf * 16); for (int i = 0; i < ncmd; i++) if (cmd[i].type == 2) cmd[i].b += (bak - o) * (NBF / 4);
#ifdef HOOK
    { extern int e_watch; static int v0, gap[60], ng; int v = e_vbl(); if (e_watch) { gap[ng++] = v - v0; if (!--e_watch) { FILE *f = fopen("sdmc:/stat.txt", "a"); if (f) { fprintf(f, "first frames:"); for (int i = 0; i < ng; i++) fprintf(f, " %d", gap[i]); fprintf(f, "\n"); fclose(f); } ng = 0; } } v0 = v; }
    lap(3); if (++tn_ >= 30) { int tr[3] = { 0 }, nc[3] = { 0 }; for (int i = 0; i < ncmd; i++) tr[cmd[i].type] += cmd[i].n / 3, nc[cmd[i].type]++; FILE *f = fopen("sdmc:/stat.txt", "a"); if (f) { static int l0; int l1 = e_vbl(); struct mallinfo mi = mallinfo(); fprintf(f, "linear used %d K free %d K, vram free %d K, heap used %d K of %d K, app %d K; missing %d\n", (int)(envGetLinearHeapSize() - linearSpaceFree()) >> 10, (int)linearSpaceFree() >> 10, (int)vramSpaceFree() >> 10, (int)mi.uordblks >> 10, (int)envGetHeapSize() >> 10, (int)osGetMemRegionSize(MEMREGION_APPLICATION) >> 10, e_missing); fprintf(f, "detail %.2f vbl/frame %.2f  rules %.2f picture %.2f wait %.2f submit %.2f copy %.2f ms | cpu %.1f gpu %.1f | flat %d/%d ground %d/%d models %d/%d bones %d\n", e_detail, (l1 - l0) / 30.f, t_[4] / 268111.856f / 30, t_[0] / 268111.856f / 30, t_[1] / 268111.856f / 30, t_[2] / 268111.856f / 30, t_[3] / 268111.856f / 30, C3D_GetProcessingTime(), C3D_GetDrawingTime(), nc[0], tr[0], nc[1], tr[1], nc[2], tr[2], nbf); l0 = l1; if (tn_ == 30) { typedef struct { int t, n, k; } R; static R q[256]; memset(q, 0, sizeof q); for (int i = 0; i < ncmd; i++) if (cmd[i].type == 2 && cmd[i].tex >= 0) q[cmd[i].tex].n += cmd[i].n / 3, q[cmd[i].tex].k++; for (int j = 0; j < 9; j++) { int b = 0; for (int i = 0; i < 256; i++) if (q[i].n > q[b].n) b = i; if (!q[b].n) break; fprintf(f, " %s:%d/%d", texn[b], q[b].k, q[b].n); q[b].n = 0; } fprintf(f, "\n"); } fclose(f); } memset(t_, 0, sizeof t_); tn_ = 0; lap(5); }
#endif
}
void e_init(void) {
    osSetSpeedupEnable(true); gfxInitDefault(); romfsInit(); bool nw = false; APT_CheckNew3DS(&nw); C3D_Init(0x100000); for (int i = 0; i <= 4096; i++) sintab[i] = (s16)lrintf(4096 * sinf(i * 6.28318530718f / 4096)); irrstInit();
    load_(&skin, skin_shbin, skin_shbin_size, 1); load_(&flat, flat_shbin, flat_shbin_size, 0);
    #define UL(v, q_, n) v = shaderInstanceGetUniformLocation(q_.p.vertexShader, n)
    UL(uP, skin, "projection"); UL(uT, skin, "tint"); UL(uS, skin, "sun"); UL(uSc, skin, "sunc"); UL(uF, skin, "fil"); UL(uFc, skin, "filc"); UL(uSk, skin, "sky"); UL(uG, skin, "gnd"); UL(uB, skin, "bones"); UL(fP, flat, "projection"); UL(fT, flat, "tint"); UL(fO, flat, "ofs"); UL(fS, flat, "scl"); UL(fU, flat, "uvo");
    u32 f = GX_TRANSFER_FLIP_VERT(0) | GX_TRANSFER_OUT_TILED(0) | GX_TRANSFER_RAW_COPY(0) | GX_TRANSFER_IN_FORMAT(GX_TRANSFER_FMT_RGBA8) | GX_TRANSFER_OUT_FORMAT(GX_TRANSFER_FMT_RGB8);
    e_new = nw; coarse_ = !nw; mono = C3D_RenderTargetCreate(480, nw ? 800 : 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8); for (int i = 0; i < 2; i++) eyes[i] = C3D_RenderTargetCreate(240, 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8); bot = C3D_RenderTargetCreate(240, 320, GPU_RB_RGBA8, -1);
    out1 = f; out2 = f | GX_TRANSFER_SCALING(nw ? GX_TRANSFER_SCALE_XY : GX_TRANSFER_SCALE_X); C3D_RenderTargetSetOutput(mono, GFX_TOP, GFX_LEFT, out2); C3D_RenderTargetSetOutput(bot, GFX_BOTTOM, GFX_LEFT, f);
    for (int i = 0; i < 2; i++) dv[i] = linearAlloc(NDV * sizeof(Wv)), fvb[i] = linearAlloc(NFV * sizeof(Wv)); bf = malloc(NBF / 4 * 2 * 16); e_light(0, 1700, -3000, -2300, 0xffffff); e_soft(0xffffff, 0x303848); SAY("init\n");
}
void e_input(void) {
    hidScanInput(); u32 k = hidKeysHeld(), h = 0; static const u32 K[][2] = { { BIT(0), DK_A }, { BIT(1), DK_B }, { BIT(2), DK_SEL }, { BIT(3), DK_START }, { BIT(4) | BIT(28), DK_RIGHT }, { BIT(5) | BIT(29), DK_LEFT }, { BIT(6) | BIT(30), DK_UP }, { BIT(7) | BIT(31), DK_DOWN }, { BIT(8) | BIT(15), DK_R }, { BIT(9) | BIT(14), DK_L }, { BIT(10), DK_X }, { BIT(11), DK_Y } };
    for (unsigned i = 0; i < sizeof K / sizeof *K; i++) if (k & K[i][0]) h |= K[i][1]; u32 p = held; held = h; down = h & ~p; int t = theld; theld = !!(k & BIT(20)); tdown = theld && !t; if (theld) { touchPosition q; hidTouchRead(&q); tx = q.px * 4 / 5; ty = q.py * 4 / 5; }
    circlePosition c; hidCircleRead(&c); float x = c.dx / 150.f, y = c.dy / 150.f, l = sqrtf(x * x + y * y); if (l < .18f) x = y = 0; else { float q = MIN(1, (l - .18f) / .72f) / l; x *= q; y *= q; } padx = FX(x); pady = FX(y); irrstScanInput(); irrstCstickRead(&c); camx = ABS(c.dx) > 24 ? CLAMP(c.dx * 28, -4096, 4096) : 0; camy = ABS(c.dy) > 24 ? CLAMP(c.dy * 28, -4096, 4096) : 0;
}
