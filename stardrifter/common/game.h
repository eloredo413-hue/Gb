// Stardrifter: shared game logic and the interface each console implements.
#pragma once
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include "gen/assets.h"

typedef uint8_t u8_;
typedef struct { float x, y, z; } V3;
typedef struct { V3 r, u, f, p; } Xf;               // model axes (+x, +y, +z) and position

static inline V3 v3(float x, float y, float z) { V3 v = { x, y, z }; return v; }
static inline V3 add(V3 a, V3 b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V3 sub(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V3 mul(V3 a, float s) { return v3(a.x * s, a.y * s, a.z * s); }
static inline V3 mad(V3 a, V3 b, float s) { return v3(a.x + b.x * s, a.y + b.y * s, a.z + b.z * s); }
static inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V3 cross(V3 a, V3 b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float len(V3 a) { return sqrtf(dot(a, a)); }
static inline V3 nrm(V3 a) { float l = len(a); return l > 1e-6f ? mul(a, 1.0f / l) : v3(0, 1, 0); }
static inline V3 mix(V3 a, V3 b, float t) { return mad(a, sub(b, a), t); }
static inline float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
static inline float lerpf(float a, float b, float t) { return a + (b - a) * t; }
static inline float smoothf(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline V3 tangent(V3 v, V3 up) { return nrm(mad(v, up, -dot(v, up))); }
static inline V3 turn(V3 f, V3 up, float a) { return add(mul(f, cosf(a)), mul(cross(up, f), sinf(a))); }  // + is to the left
static inline V3 xf_pt(const Xf *m, float x, float y, float z) { return mad(mad(mad(m->p, m->r, x), m->u, y), m->f, z); }
Xf xf_make(V3 pos, V3 up, V3 fwd);
Xf xf_child(const Xf *m, float x, float y, float z, float rx, float rz);

// ------------------------------------------------------------------ planet data (layout written by tools/planets.py)
typedef struct { V3 dir; uint32_t kind; } Spawn;
typedef struct { V3 dir; uint8_t model, yaw, scale, solid; } Prop;
typedef struct {
    char magic[4];
    uint16_t n, nch;
    float R, sea;
    V3 pos, sun;
    uint16_t nprops, ncrystals, nspawns, pad;
    V3 poi[6];                                       // start, temple, 3 pylons, landmark
} PlanetHdr;
enum { POI_START, POI_TEMPLE, POI_PYLON, POI_MARK = 5 };
typedef struct {
    const PlanetHdr *h;
    const V3 *crystals;
    const Spawn *spawns;
    const Prop *props;
    const uint16_t *height;                          // [6][n+1][n+1], (units + 8) * 2048
    const void *color;                               // rgb555 on DS, rgba8 on 3DS
    const uint8_t *mat;                              // [6][n][n]
    const uint16_t *map;                             // [6][32][32] rgb555
} Planet;
#define NPLANETS 6
extern Planet planets[NPLANETS];
extern const float FACES[6][3][3];
void planet_parse(Planet *p, const void *data, bool rgba);
float planet_height(const Planet *p, V3 dir);        // terrain height above the base radius
float grid_unwarp(float a);
#define WARP(x) ((x) * (1.2732f - 0.2732f * (x) * (x)))
typedef struct { const char *name, *tag; uint32_t sky, haze, dusk, night, atmo, sea; int music; } PlanetInfo;
extern const PlanetInfo PINFO[NPLANETS];

// ------------------------------------------------------------------ platform: input, audio, saves
enum { K_A = 1, K_B = 2, K_X = 4, K_Y = 8, K_L = 16, K_R = 32, K_START = 64, K_SELECT = 128, K_UP = 256, K_DOWN = 512, K_LEFT = 1024, K_RIGHT = 2048 };
typedef struct { uint32_t held, down; float ax, ay, cx; bool touch, tdown; int tx, ty; } Input;
void a_music(int id);                                // -1 stops
void a_sfx(int id);
void a_loop(int on);                                 // jetpack hiss
bool sv_load(void *p, int n);
void sv_save(const void *p, int n);

// ------------------------------------------------------------------ platform: 3D scene
typedef struct { V3 eye, r, u, f; float fov, near, far; } Camera;
typedef struct {
    V3 sun;                                          // towards the sun
    uint32_t sunc, skyc, fog, clear;                 // light colours, fog colour, background
    float fog0, fog1;                                // 0,0 = no fog
} Env;
enum { RF_GLOW = 1, RF_ALPHA = 2, RF_MIRROR = 4 };
void r_begin(const Camera *c, const Env *e);
void r_sky(uint32_t top, uint32_t haze, V3 up);      // gradient dome
void r_model(int id, const Xf *m, float scale, int flags, float alpha);
void r_globe(int planet, V3 pos, float radius);
void r_terrain(const Planet *p, int index, V3 up, float alt, float t);   // ground, water and props of the loaded planet
void r_water(const Planet *p, V3 up, float alt, float t);
void r_fx(V3 pos, float size, int fx, uint32_t rgb, float alpha);        // camera-facing sprite
void r_quad(V3 pos, V3 up, float size, int fx, uint32_t rgb, float alpha); // flat on the ground
void r_streak(V3 a, V3 b, float w, uint32_t rgb, float alpha);
void pl_load_planet(int index);                      // start building terrain meshes
bool pl_planet_ready(void);

// ------------------------------------------------------------------ platform: 2D, in a 192-line virtual screen
extern int TOP_W;                                    // 256 on DS, 320 on 3DS; the touch screen is always 256
void d_target(int bottom);
void d_rect(int x, int y, int w, int h, uint32_t rgb, int a);
void d_grad(int x, int y, int w, int h, uint32_t top, uint32_t bot);
void d_text(int font, int x, int y, const char *s, uint32_t rgb);
void d_fx(int fx, float cx, float cy, float w, float h, uint32_t rgb, int a, float rot);
void d_icon(int icon, int x, int y, int size, bool shadow);
void d_logo(int x, int y);
void d_globe(int x, int y);                          // blit the radar globe
int text_w(int font, const char *s);
#define RGBC(r, g, b) ((uint32_t)(r) << 16 | (uint32_t)(g) << 8 | (b))

// ------------------------------------------------------------------ game state
typedef struct {
    uint32_t magic;
    uint32_t crystals[NPLANETS];
    uint8_t log[NPLANETS];                           // 7 bits each: 3 animals, 3 plants, landmark
    uint8_t pylons[NPLANETS];                        // 3 bits each
    uint8_t shards, upgrades, visited, ended;
    int32_t lumens;
    int32_t where;                                   // last planet
    uint32_t seconds;
    uint32_t sum;
} Save;
enum { UP_COLD, UP_HEAT, UP_JET, UP_BOOTS, UP_SCAN, UP_WARP, UP_COUNT };
enum { ST_TITLE, ST_INTRO, ST_SPACE, ST_LANDING, ST_GROUND, ST_TAKEOFF, ST_ENDING };
enum { C_WANDER, C_IDLE, C_FLEE, C_CHASE, C_STUN };
typedef struct { V3 dir, fwd; float alt, vy, phase, timer, spd; int species, state; } Creature;
typedef struct { V3 pos, vel; float life, max, size; uint32_t rgb; uint8_t fx; } Particle;
#ifdef PHONE
#define MAXPART 220
#else
#define MAXPART 64
#endif

typedef struct {
    int state;
    float t, st;                                     // total time, time in state
    Save sv;
    int near;                                        // planet whose terrain is loaded
    // ship
    V3 spos, sf, su;
    float speed, roll, boost;
    int target, autop;                               // map selection (6 = gate) and autopilot
    V3 l0, l1, lf0, lf1, lu0, lu1;                   // landing path
    // astronaut
    V3 pos, up, face, cam;                           // relative to the planet centre
    float alt, vy, fuel, walk, speedh, heat, hurt, lookup;
    int hp;
    bool ground, swim, jetting;
    // camera
    V3 eye, look, cup;
    // scanning
    int scan; float scanp; V3 scanpos; bool scanhold;
    // popups
    char toast[48], toast2[64]; float toast_t; int toast_icon;
    char hint[40];
    float flash; uint32_t flashc;
    float shardt; int pylont; float pulse;
    int ncr; Creature cr[24];
    Particle part[MAXPART]; int npart;
    int fade_to; float fade;
} Game;
extern Game G;
extern Input in;
void game_init(void);
void game_update(float dt);
void game_draw(void);                                // top screen: 3D and HUD
void toast(int icon, const char *a, const char *b);
bool planet_done(int i);
int count_bits(uint32_t v);
bool obj_scannable(int planet, int slot);
void start_game(bool fresh);

// touch screen
#define GLOBE 104
extern uint16_t globe_buf[GLOBE * GLOBE];
void globe_rows(int y0, int y1);                     // render part of the radar globe
void ui_init(void);
void ui_update(float dt);
void ui_draw(void);
extern bool ui_dirty;                                // whole screen needs a redraw
bool ui_live_rect(int step, int *x, int *y, int *w, int *h);   // small areas that change constantly
extern const char *const LOGTXT[NPLANETS][7][2];
extern const struct UpInfo { const char *name, *desc; int cost; } UPINFO[UP_COUNT];
int log_model(int planet, int slot);
