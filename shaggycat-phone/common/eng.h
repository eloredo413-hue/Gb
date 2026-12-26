// The engine of the phone versions. It understands what the engines of the DS and 3DS versions say, so all of them share their rules; what comes out is drawn with OpenGL ES 2 at the full size of the screen.
// Numbers are Q12 (4096 = 1) unless noted. A picture is written down as a list first and drawn at its end.
#pragma once
#ifdef DELUXE
#include "desk.h"
#define DESK_ 1
#else      // a phone
#define DESK_ 0
#define keyed(s) (s)
#define desk_menu(y, l) 0
#define shut_() 0
#define desk_pad 0
#endif
#ifndef DELUXE
#define hud_note(s) ((void)0)      // only a computer has the place for it
#endif
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64; typedef int8_t s8; typedef int16_t s16; typedef int32_t s32; typedef int64_t s64;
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
enum { DK_A = 1, DK_B = 2, DK_SEL = 4, DK_START = 8, DK_RIGHT = 16, DK_LEFT = 32, DK_UP = 64, DK_DOWN = 128, DK_R = 256, DK_L = 512, DK_X = 1024, DK_Y = 2048, DK_BACK = 4096 };      // DK_BACK: the back key of an Android phone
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
typedef struct { const Model *m; s16 (*from)[12]; int anim, pos, blend, blen, bones; float turn; int seen; float at[3], go[3], bend[3], bv[3], yaw, yv, tw, tv; } Actor;    // pos: Q8 frames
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
// ---- files, textures and models by name. sizes in the calls are the DS's own dots; the pictures have many times as many
void *e_file(const char *name, int *size);               // the caller frees it
extern void (*e_busy)(void);                             // called again and again while files are read
void e_init(void);
int e_tex(const char *name, int rep);                    // rep: 1 repeat s, 2 repeat t
void e_texload(int slot, const char *name); int e_texmark(void); void e_texreset(int mark);
void e_bind(int t);
const Model *e_mdl(const char *name); void e_mdlfree(const Model *m);
extern int e_missing, e_usep, e_polys, e_texbytes;
// ---- the picture
typedef struct { V3 eye; int yaw, pitch, tanv, shifty, shiftx, near, far; } Cam;
extern Cam cam; extern Mtx camrot; extern int e_wide;    // e_wide: Q12 width to height of the screen
void e_begin(void); void e_tint(u32 rgb);                // e_tint: the colour of the hour, over the ground and all models
void e_light(int slot, int x, int y, int z, u32 rgb); void e_amb(u32 dif, u32 amb); void e_soft(u32 key, u32 fill);
void e_shine(int rim, int shade);                        // Q12: light along the outline; how much of the sun arrives (4096: all)
void e_gloss(float g);                                   // how brightly the lamps mirror themselves in the models drawn next, 0..1
void e_fog(u32 rgb, int start, int end, int max);
enum { F_TOON = 1, F_TWO = 2, F_FOG = 4, F_MIRROR = 8, F_FLAT = 16, F_ADD = 32, F_NOZ = 64 /* over all the rest */, F_DECAL = 128, F_BACK = 256, F_BRIGHT = 512, F_CAST = 1024, F_CATCH = 2048, F_WAVE = 4096, F_SHINE = 8192 /* with F_BRIGHT: not even a little of the night */ };      // F_ADD: light on top of light; F_NOZ: leaves no depth; F_DECAL: a hair nearer than the ground it lies on; F_BACK: behind everything; F_BRIGHT: the night does not darken it; F_CAST, F_CATCH: throws a shadow, shows the shadows of others; F_WAVE: moves like water
void e_poly(int alpha, int id, int flags);
void e_model(const Model *m, int tex, const Mtx *w, int id, int alpha, int flags);
void e_part(const Model *m, int n);
void e_actor(Actor *a, int tex, const Mtx *w, int id, int alpha, int flags);
extern float a_loose;      // how loosely head, ears and tail follow the body
float a_low(const Actor *a);      // the lowest point of the pose he is in, in the model's own measure
void a_play(Actor *a, int anim, int blend); void a_tick(Actor *a, int speed); int a_done(const Actor *a); void a_reset(Actor *a, int n); extern int a_grown, e_rate; extern float e_detail;
void a_bone(const Actor *a, const Mtx *w, int b, V3 at, V3 *o);
void e_sun(float x, float y, float z, V3 mid, float half, float dark);      // shadows fall this way, round this place, so many blocks to each side; dark 0: none
typedef struct { float x, y, z, s, t, ls, lt; u32 col; } Wv;                                  // a corner of the ground: place in its piece, picture, baked light (second picture), colour
int e_mesh(const Wv *v, int nv, const u16 *ix, int ni); void e_meshfree(int mesh); void e_meshnew(int mesh, const Wv *v, int nv);      // a piece of ground that stays in the graphics chip's memory
extern int e_zcut; void e_ground(int mesh, int first, int n, int tex, int light, const Mtx *w, int flags);
void e_scroll(float s, float t, float ls, float lt);           // moves both pictures of the ground drawn next
void e_world(const Mtx *w);
extern int e_half; void e_quad(V3 p, int w, int h, int u0, int v0, int u1, int v1, int rot, u32 col, int alpha, int id);
int e_seen(V3 p, int r); void e_end(void);
// ---- flat shapes the DS way: colour, corner of the picture, place
extern u32 gx_col, gx_tc; u32 *gx_begin(void); void e_vtx(int x, int y, int z); void e_vtxf(float x, float y, float z, float s, float t, u32 rgba);
#ifndef GL_TRIANGLES
enum { GL_TRIANGLES = 4 };
#endif
enum { GL_QUADS = 100, GL_TRIANGLE_STRIP_ = 101, GL_QUAD_STRIP = 102 };
#define GFX_COLOR gx_col
#define GFX_TEX_COORD gx_tc
#define GFX_BEGIN (*gx_begin())
#define TEXTURE_PACK(u, v) (((u) & 0xffff) | (u32)(v) << 16)
static inline void gx_wait(void) {}
// ---- the machine
int e_vbl(void);
#define vbl e_vbl()
typedef struct { float x, y, x0, y0; int on, id, t; } Finger; extern Finger fin[6];      // in dots of the screen, 192 high; x0 y0: where it came down; t: for how many pictures
extern u32 held, down; extern int padx, pady, camx, camy, tapped; extern float tapx, tapy;      // pad: -4096..4096; tapped: a finger came down just now, there
extern int pad_real;                                     // a real pad or keyboard is in use: the painted buttons are not needed
void e_input(void); void e_vsync(int n);
void u_flush(void);                                      // ui.c: what lies over the picture
extern float ui_w;                                       // the screen's width in dots; it is 192 high
void e_2d(void);                                         // starts the flat list anew
void e_flat(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int tex, u32 rgba);
void e_flat2(float x, float y, float w, float h, float s0, float t0, float s1, float t1, int tex, u32 top, u32 bottom);
void e_flat4(const float *xy, float s0, float t0, float s1, float t1, int tex, u32 rgba);      // four free corners: left above, right above, right below, left below
void e_lod(int k);
// ---- the modern version only (elsewhere these say nothing)
extern float e_key, e_fill, e_hairs; void e_boost(float f);
#ifdef MODERN
void e_lit(float f); extern float e_lift, e_dusk;      // e_lit: lit windows in flat pictures shine by so much more; e_lift: how much of the night is taken off things marked F_BRIGHT; e_dusk: 1: lamps and windows are lit
typedef struct { int x, y, z, r; s16 page, a, b, c; u32 first, n; } Bed; typedef struct { float x, y, z; u16 lu, lv; u8 yaw, h, kind, tint; } Tuft;      // the lawns: beds of tufts
#ifdef DELUXE      /* the computer version: pc3.c */
typedef struct { float on, sun[3], night, top[3], low[3], haze, start, sunc[3], dark, cloud, wx, wz, aurora, disc, moon, moond[3], hero[3], push, motes, tall; int place; } Air; extern Air e_air; extern int e_quality;      // on: there is a sky; top, low: its colours; haze: how fast things get blue, from start on; dark: how dark the clouds' shadows are; wx wz: wind; tall: how much of the sky a narrow view shows; place: another number: another sky at once
void e_sow(int set, const Tuft *t, const u8 *page, int nt), e_sowmesh(int set, const Wv *v, const u16 *ix, const int (*list)[3], int nl, float per, const float *box), e_lawn(int set, const int *light, int ground, float r, float g, float b, float high, float x, float y, float z);      // page: which of the light pictures
#endif
extern float e_sat, e_exp, e_con, e_bloom, e_vig; extern float e_dof[4], e_nook, e_nookr; extern int e_fx;      /* e_dof: sharp from .. to (blocks from the eye), how fast it gets soft beyond and before */
 void e_rays(float x, float y, float power, u32 c, float need, float reach, float seed), e_sunrays(float x, float y, float z, float power, u32 c, float need, float reach, float seed); void e_point(V3 p, u32 rgb, float power, float reach);      // a lamp that lights whatever is near it
#else
extern float e_dusk;
static inline void e_point(V3 p, u32 c, float a, float r) { (void)p; (void)c; (void)a; (void)r; }
#endif
