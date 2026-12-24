// The engine both games share: textures, models with bones, camera, sprites. Numbers are Q12 (4096 = 1) unless noted; matrices hold rows, as the DS wants them.
#pragma once
#include <nds.h>
#include <string.h>
#define ONE 4096
#define FX(v) ((int)((v) * 4096.0f))
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define ABS(a) ((a) < 0 ? -(a) : (a))
#define CLAMP(v, a, b) ((v) < (a) ? (a) : (v) > (b) ? (b) : (v))
#define COL5(c) ((((c) >> 19) & 31) | (((c) >> 11) & 31) << 5 | (((c) >> 3) & 31) << 10)
typedef struct { int x, y, z; } V3;
typedef struct { int m[12]; } Mtx;                      // x axis, y axis, z axis, place
typedef struct { int nb, scale, nlists, radius, nanim, tex, polys, pad; u32 tab[]; } Model;
typedef struct { const Model *m; s16 (*from)[12]; int anim, pos, blend, blen, bones, turn; } Actor;      // pos: Q8 frames
#define NBONE 28
static inline int mulq(int a, int b) { return (int)(((s64)a * b) >> 12); }
static inline int sinq(int a) { return sinLerp(a); }     // a full turn is 32768
static inline int cosq(int a) { return cosLerp(a); }
static inline V3 v3(int x, int y, int z) { return (V3){ x, y, z }; }
void m_yaw(Mtx *o, V3 p, int yaw, int s);                // turned round y; s: size
void m_euler(Mtx *o, V3 p, int rx, int ry, int rz, int s);
void m_scale(Mtx *o, int sx, int sy, int sz);            // squash along the model's own axes
void m_place(const Mtx *a, V3 v, V3 *o);                 // a point of the model in the world
// ---- textures. ids are handed out in order; e_texreset(mark) forgets the later ones
void e_init(void);
int e_small(const void *lz, int su, int sv); int e_tex(const void *lz, int rep);                      // rep: 1 repeat s, 2 repeat t
int e_sheet(const void *lz, const u16 *pal, int n);                      // a sheet of pictures (width, height, then dots of 32 colours and 8 steps of see-through) with n sets of 32 colours: n textures in a row
int e_texmark(void); void e_texreset(int mark);
extern int e_lim, e_usep, e_usev, e_texused, e_palused, e_polys;               // e_polys: asked for since e_begin, back faces too; the DS keeps 2048 visible ones
void e_bind(int t);                                      // -1: none
// ---- the picture
typedef struct { V3 eye; int yaw, pitch, tanv, shifty, shiftx, near, far; } Cam;  // tanv: tangent of half the height; shifts move the picture on the lens (Q12 of half a screen)
extern Cam cam; extern Mtx camrot;
void e_begin(void);                                      // uses cam
void e_light(int slot, int x, int y, int z, u32 rgb);    // direction the light travels, in the world; after e_begin
void e_amb(u32 dif, u32 amb); void e_soft(u32 key, u32 fill);
void e_toon(const u16 *t32); void e_edges(const u16 *c8);
void e_fog(u32 rgb, int start, int end, int max);        // Q12 distances; end 0: none
enum { F_TOON = 1, F_TWO = 2, F_FOG = 4, F_MIRROR = 8, F_FLAT = 16 };        // F_TWO: seen from both sides
void e_poly(int alpha, int id, int flags);
void e_model(const Model *m, int tex, const Mtx *w, int id, int alpha, int flags);
void e_part(const Model *m, int n);                      // list n of the model just drawn
void e_actor(Actor *a, int tex, const Mtx *w, int id, int alpha, int flags);
int a_step(const Actor *a); void a_at(Actor *a, int anim, int step);      // steps of the game; a move below 0 counts from the end
void a_play(Actor *a, int anim, int blend);              // blend: frames the change takes
void a_tick(Actor *a, int speed);                        // Q8
int a_done(const Actor *a); void a_reset(Actor *a, int n); extern int a_grown;
void a_bone(const Actor *a, const Mtx *w, int b, V3 at, V3 *o);          // where a point of a bone is
void e_list(const u32 *p, int words);
void e_world(const Mtx *w);                              // set the matrix for lists of our own
void e_tint(int k);                                      // 0 day ... 32 night
extern int e_half, e_inset; void e_quad(V3 p, int w, int h, int u0, int v0, int u1, int v1, int rot, u32 col, int alpha, int id);       // facing the camera; dots of the bound texture
void e_vtx(int x, int y, int z);
int e_seen(V3 p, int r);                                 // sphere against the picture; returns depth or 0
void e_end(void);
void gx_wait(void);
// ---- files
void unlz(const void *src, void *dst); int lzsize(const void *src);
// ---- vblank, input
extern volatile int vbl; extern u32 held, down; extern int tx, ty, tdown, theld;
void e_input(void); void e_vsync(int n);
