// The engine of the 3DS versions. It understands everything the DS versions of the games say (eng.h there), so both share their rules and most of their screens; what comes out is wide, sharp, smoothly lit and, with the slider up, really three-dimensional.
// Numbers are Q12 (4096 = 1) unless noted. A picture is written down as a list first and drawn at its end, once for each eye.
#pragma once
#include <3ds.h>
#include <string.h>
#include <stdlib.h>
#define ONE 4096
#define FX(v) ((int)((v) * 4096.0f))
#ifndef MIN
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#endif
#define ABS(a) ((a) < 0 ? -(a) : (a))
#define CLAMP(v, a, b) ((v) < (a) ? (a) : (v) > (b) ? (b) : (v))
#define COL5(c) ((((c) >> 19) & 31) | (((c) >> 11) & 31) << 5 | (((c) >> 3) & 31) << 10)
#define RGB15(r, g, b) ((r) | (g) << 5 | (b) << 10)
#define ITCM_CODE
#define DTCM_BSS
#define ARM_CODE
// the keys as the DS numbers them
enum { DK_A = 1, DK_B = 2, DK_SEL = 4, DK_START = 8, DK_RIGHT = 16, DK_LEFT = 32, DK_UP = 64, DK_DOWN = 128, DK_R = 256, DK_L = 512, DK_X = 1024, DK_Y = 2048 };
#define KEY_A DK_A
#define KEY_B DK_B
#define KEY_SELECT DK_SEL
#define KEY_START DK_START
#define KEY_RIGHT DK_RIGHT
#define KEY_LEFT DK_LEFT
#define KEY_UP DK_UP
#define KEY_DOWN DK_DOWN
#define KEY_R DK_R
#define KEY_L DK_L
#define KEY_X DK_X
#define KEY_Y DK_Y
typedef struct { int x, y, z; } V3;
typedef struct { int m[12]; } Mtx;                      // x axis, y axis, z axis, place
typedef struct { int nb, scale, nlists, radius, nanim, vofs, polys, nv; u32 tab[]; } Model;      // lists: place of the corners' numbers, how many
typedef struct { const Model *m; s16 (*from)[12]; int anim, pos, blend, blen, bones; float turn; } Actor;    // pos: Q8 frames
#define NBONE 27
static inline int mulq(int a, int b) { return (int)(((s64)a * b) >> 12); }
static inline int divf32(int a, int b) { return b ? (int)(((s64)a << 12) / b) : 0x7fffffff; }
int sqrt32(u32 v);
int sinq(int a);                                         // a full turn is 32768
static inline int cosq(int a) { return sinq(a + 8192); }
static inline V3 v3(int x, int y, int z) { return (V3){ x, y, z }; }
void m_yaw(Mtx *o, V3 p, int yaw, int s);
void m_euler(Mtx *o, V3 p, int rx, int ry, int rz, int s);
void m_scale(Mtx *o, int sx, int sy, int sz);
void m_place(const Mtx *a, V3 v, V3 *o);
// ---- files in romfs, textures by name. sizes in the calls are the DS's own dots; the pictures have four times as many
void *e_file(const char *name, int *size, int linear);   // the caller frees it (free, or linearFree)
extern void (*e_busy)(void); extern int e_new;           // called again and again while files are read; a New 3DS
void e_init(void);
int e_tex(const char *name, int rep); int e_texnew(int w, int h);      // rep: 1 repeat s, 2 repeat t
void e_texput(int t, const u16 *px, int stride, int x, int y, int w, int h);      // RGB565 with y down
void e_texload(int slot, const char *name); int e_texmark(void); void e_texreset(int mark);
void e_bind(int t);
extern int e_missing, e_usep, e_usev, e_polys, e_lim, e_texbytes;
// ---- the picture
typedef struct { V3 eye; int yaw, pitch, tanv, shifty, shiftx, near, far; } Cam;
extern Cam cam; extern Mtx camrot; extern int e_wide;    // e_wide: Q12 width to height of the upper screen
extern float e_deep; extern int e_focus;                                      // Q12 distance that lies in the plane of the screen
void e_begin(void); void e_tint(u32 rgb);              // e_tint: the colour of the hour, over the ground and all models
void e_light(int slot, int x, int y, int z, u32 rgb); void e_amb(u32 dif, u32 amb); void e_soft(u32 key, u32 fill);
void e_shine(int rim, int shade);                        // Q12: light along the outline; how much of the sun arrives (4096: all)
void e_fog(u32 rgb, int start, int end, int max);
enum { F_TOON = 1, F_TWO = 2, F_FOG = 4, F_MIRROR = 8, F_FLAT = 16, F_ADD = 32, F_NOZ = 64, F_DECAL = 128, F_BACK = 256, F_BRIGHT = 512 };      // F_ADD: light on top of light; F_NOZ: leaves no depth; F_DECAL: a hair nearer than the ground it lies on; F_BACK: behind everything; F_BRIGHT: the night does not darken it
void e_poly(int alpha, int id, int flags);
void e_model(const Model *m, int tex, const Mtx *w, int id, int alpha, int flags);
void e_part(const Model *m, int n);
void e_actor(Actor *a, int tex, const Mtx *w, int id, int alpha, int flags);
void a_play(Actor *a, int anim, int blend); void a_tick(Actor *a, int speed); int a_done(const Actor *a); void a_reset(Actor *a, int n); extern int a_grown, e_rate; extern float e_detail;
void a_bone(const Actor *a, const Mtx *w, int b, V3 at, V3 *o);
typedef struct { float x, y, z, s, t, ls, lt; u32 col; } Wv;                                  // a corner of the ground: place in its piece, picture, baked light (second picture), colour
extern int e_zcut; void e_ground(const Wv *v, const u16 *ix, int n, int tex, int light, const Mtx *w, int flags);      // both in linear memory
void e_scroll(float s, float t, float ls, float lt);           // moves both pictures of the ground drawn next
void e_world(const Mtx *w);
extern int e_half; void e_quad(V3 p, int w, int h, int u0, int v0, int u1, int v1, int rot, u32 col, int alpha, int id);
int e_seen(V3 p, int r); void e_end(void);
// ---- flat shapes the DS way: colour, corner of the picture, place
extern u32 gx_col, gx_tc; u32 *gx_begin(void); void e_vtx(int x, int y, int z); void e_vtxf(float x, float y, float z, float s, float t, u32 rgba);
enum { GL_TRIANGLES, GL_QUADS, GL_TRIANGLE_STRIP, GL_QUAD_STRIP };
#define GFX_COLOR gx_col
#define GFX_TEX_COORD gx_tc
#define GFX_BEGIN (*gx_begin())
#define TEXTURE_PACK(u, v) (((u) & 0xffff) | (u32)(v) << 16)
static inline void gx_wait(void) {}
// ---- the machine
int e_vbl(void);
#define vbl e_vbl()
extern u32 held, down; extern int tx, ty, tdown, theld, padx, pady, camx, camy;      // touch in 256 x 192; pad: -4096..4096
void e_input(void); void e_vsync(int n); extern int e_quit;
void u_flush(void);                                      // ui.c: what lies over the picture and the lower screen
void e_2d(int screen);                                   // from here on quads are flat: 0 the upper screen (320 x 192 in DS dots), 1 the lower (256 x 192)
void e_flat(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int tex, u32 rgba);
void e_flat2(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int tex, u32 top, u32 bottom);
void e_lod(int k);                                       // models further away than k times their size are drawn with fewer faces
