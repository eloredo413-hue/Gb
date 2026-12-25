// Shaggy Cat 3D: the rules. No hardware in here: the same code runs in tests on a PC. Lengths Q12 (4096 = one block), 30 steps a second, a full turn is 32768.
// Heading 0 looks along +z, a quarter turn (8192) along +x.
#pragma once
#include <stdint.h>
#include <string.h>
#define U(v) ((int)((v) * 4096))
#define ABS_(a) ((a) < 0 ? -(a) : (a))
#define MIN_(a, b) ((a) < (b) ? (a) : (b))
#define MAX_(a, b) ((a) > (b) ? (a) : (b))
#define CL(v, a, b) ((v) < (a) ? (a) : (v) > (b) ? (b) : (v))
static inline int mq(int a, int b) { return (int)(((int64_t)a * b) >> 12); }
typedef struct { int a, b, c; int16_t n[3], y0, y1; uint16_t v[4]; uint8_t nv, fl, kind, mat; uint16_t pad; } Poly;      // floor: y = a x + b z + c; wall: n p = c
typedef struct { int x, y, z, r; uint16_t first, n; uint32_t pad; } Piece;                                              // 16 x 16 blocks of picture
typedef struct { uint16_t mat, n; uint32_t at, len; } List;
typedef struct { int x, z, r, y0, y1, climb; } Cyl;
typedef struct { int x, y, z; int16_t m, yaw; int s, big; } Prop;
typedef struct { int x, y, z; int16_t t, yaw, a, b, c, d; } Thing;
typedef struct { int x0, z0, water, low; uint16_t gw, gh, npiece, ncyl, nprop, nthing, theme, npoly; int sx, sy, sz, pad; uint32_t off[10]; int lim[4]; } Course;   // lim: x0 z0 x1 z1, nobody gets past
enum { SLIDE = 1, HURT = 2, CLIMB = 4, NOGRAB = 8 };
enum { O_NONE, O_FISH, O_BLUE, O_GOLD, O_BOX, O_CRATE, O_SPRING, O_LIFT, O_BELL, O_SIGN, O_PORTAL, O_MILK, O_TUNA, O_BIG, O_KING, O_CRUMB, O_SPIKES, O_USED, O_CHEESE, O_POP, O_DOOR, O_BED, O_TROPHY, O_GATE, O_MOUSE = 24, O_CROW, O_ROBO, O_SPIDER, O_DOG, O_CRAB, O_PUFFER, O_FROG, O_BAT };
enum { A_STAND, A_AIR, A_POUND0, A_POUND, A_POUNDL, A_CROUCH, A_DIVE, A_BELLY, A_WALL, A_POLE, A_CLIMB, A_HANG, A_PULL, A_SWIM, A_HURT, A_DEAD, A_WIN, A_ENTER, A_TALK };
enum { J_FALL, J_1, J_2, J_3, J_BACK, J_LONG, J_SIDE, J_KICK, J_SPRING, J_ROLL };
enum { K_A = 1, K_B = 2, K_SEL = 4, K_START = 8, K_RIGHT = 16, K_LEFT = 32, K_UP = 64, K_DOWN = 128, K_R = 256, K_L = 512, K_X = 1024, K_Y = 2048 };
#define KO_END 48      // so many ticks a beaten one lies there, until the puff
#define HOP(o) ((o)->a == 7 ? 26 + (o)->hp * 5 : (o)->a == 1 ? 40 + (o)->hp * 10 : 34 + (o)->hp * 12)      // so long a giant waits between two leaps
enum { P_DUST, P_STAR, P_SHARD, P_DROP, P_RING, P_ZED, P_BUB, P_BLAST };
typedef struct { int x, y, z, vy, st, tm, hx, hy, hz; int16_t yaw, a, b, c, d; uint8_t t, was, hp, on; } Obj;
typedef struct { int x, y, z, vx, vy, vz; uint8_t t, life, max, col; } Bit;
typedef struct { int x0, y0, z0, x1, y1, z1, dx, dy, dz, o; } Bx;
#define NO 200
#define NB 72
typedef struct {
    int x, y, z, vx, vy, vz, spd, face, act, kind, tm;                    // the cat. spd: along face, on the ground
    int combo, landt, skid, swipe, swn, swt, crouch, jumpb, inv, hp, mega, still, ground, floory, water, fast;
    const Poly *fl; int rideo, wn[3]; const Poly *wp; int pole, wallt, lastx, lasty, lastz, safet, poundy;
    int cy, cp, dist, ex, ey, ez, tx, ty, tz, cman, cbehind;              // camera: heading from the cat to the lens, tilt, distance
    int fish, blue, nblue, timer, timed, won, wong, msg, msgt, enter, shake, tick, shown, under;
    int cv, want, idle, hopx, hopy, hopz;                                  // speed of the turning camera, its leash; hanging about on a wall; the box he hops into
    int khp, kst, ktm, kobj, dizzy, kx, kz;                                       // the Rat King
    int lean; unsigned seed;
} Game;
extern Game g; extern Obj ob[NO]; extern Bit bit[NB]; extern Bx bx[32]; extern int nob, nbx; extern const Course *W; extern uint32_t keys, KD_; extern int lives, need[8], golds_, crs; extern uint8_t goldbits[8];
extern const int16_t SIN[1024];
#ifdef PAD
extern int padx, pady, camx, camy;                                       // -4096..4096: the circle pad and the C stick of a 3DS
#endif
#ifdef FINE      // on a large screen one would see the lens move in little jerks
static inline int sn(int a) { int i = a >> 5 & 1023; return SIN[i] + ((SIN[(i + 1) & 1023] - SIN[i]) * (a & 31) >> 5); }
static inline int cs(int a) { return sn(a + 8192); }
#else
static inline int sn(int a) { return SIN[(a >> 5) & 1023]; }
static inline int cs(int a) { return SIN[((a >> 5) + 256) & 1023]; }
#endif
int at2(int x, int z);                                                   // heading of a direction
int isq(uint32_t v); int hyp(int x, int z);
void course(const void *data, int n); void step(void); void clear_(void); void camera(int snap); void place(int x, int y, int z, int face);
int floor_at(int x, int y, int z, const Poly **p); int ceil_at(int x, int y, int z); void drape(int x, int y, int z, int r, void (*f)(int (*)[3], int));
void spark(int t, int x, int y, int z, int n, int col); unsigned rnd(void);
extern int dbg_on, dbg_fly, dbg_skip, dbg_new; void dbg_do(int k); void dbg_keys(void); void dbg_text(char *a, char *b); const char *dbg_hint(int n);      // debug mode, see debug3.h
enum { M_TITLE, M_HOUSE, M_GARDEN, M_ROOF, M_HARBOR, M_CELLAR, M_SNOW, M_BOSS, M_CLEAR, M_OVER, M_END, M_MAP, M_MEGA, M_SLIDE, M_HUB, M_NONE = 255 };
enum { S_JUMP, S_FISH, S_SWIPE, S_HIT, S_HURT, S_BUMP, S_POWER, S_LIFE, S_SPRING, S_BELL, S_CLANK, S_BOOM, S_GOLD, S_SPLASH, S_TYPE, S_POUNCE, S_ROAR, S_CRACK, S_COUNT, S_WALL, S_FLIP, S_THROW, S_WARP, S_ITEM, S_MEOW, S_GROW, S_DOWN };
void sfx(int n); void music(int n);
