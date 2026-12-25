// New Shaggy Cat: the rules. No hardware in here, so that the same code also runs in tests on a PC. Units: dots, 16 to a block; speeds in 1/16 dot a frame.
#pragma once
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define MIN_(a, b) ((a) < (b) ? (a) : (b))
#define MAX_(a, b) ((a) > (b) ? (a) : (b))
#define CLAMP_(v, a, b) ((v) < (a) ? (a) : (v) > (b) ? (b) : (v))
#ifndef VIEW                                                          // how much of a stage the screen shows, in dots, and how many columns a stage may have
#define VIEW 256
#endif
#ifndef MAPW
#define MAPW 336
#endif
enum { SOLID = 1, THIN = 2, HURTS = 4, FISHY = 8, BREAKS = 16, BOX = 32, BELL = 64, GOAL = 128, DOORS = 256, HARD = 512 };
#define ROWS 16
#define NSTAGE 13
#define BOSS 12
#define DEEP 240                                                       // where the water is
enum { B_EMPTY, B_GROUND, B_BRICK, B_PLANK, B_BOX, B_MILK, B_LIFE, B_YARN, B_TUNA, B_USED, B_CRATE, B_CRUMB, B_FISH, B_GOLD, B_SPRING, B_BELL, B_POST, B_SPIKES, B_CIN, B_COUT, B_CEND, B_IRON, NKIND };
enum { E_NONE, E_MOUSE, E_BIRD, E_ROBO, E_SPID, E_DOG, E_CRAB, E_PUFFER, E_FROG, E_BAT, E_CHEESE, E_MILK, E_LIFE, E_YARN, E_TUNA, E_BALL, E_PUFF, E_POP, E_GONE };
enum { K_A = 1, K_B = 2, K_SEL = 4, K_START = 8, K_RIGHT = 16, K_LEFT = 32, K_UP = 64, K_DOWN = 128, K_R = 256, K_L = 512, K_X = 1024, K_Y = 2048 };      // as the DS has them
enum { P_DUST, P_STAR, P_SHARD, P_DROP, P_LEAF, P_ZED, P_NUM, P_RING };
enum { K_COME, K_ROAR, K_WALK, K_CROUCH, K_LEAP, K_LAND, K_WIND, K_THROW, K_OUCH, K_DIZZY, K_OFF };      // the king
typedef struct { short x, y, vy; unsigned char t, was, st, hp; signed char d; unsigned char tm; int age; } Ent;
typedef struct { short x, y; signed char d; unsigned char t, n; } Mover;       // t: 20 across, 21 up and down
typedef struct { int x, y; short vx, vy; unsigned char t, life, max, of; } Bit;      // of: what it broke off from
typedef struct { const unsigned char *map, *foes; unsigned short w, all; unsigned char theme; } Stage;      // w: without the hidden room
#define NE 16
#define NB 40
typedef struct {
    int px, py, vx, vy, X, Y, face, ground, dead, won, swipe, pounce, still, ride, skid, inv, hearts, coyote, buffer, sprung, wasair, crouch;
    int combo, combot, flip, wall, wallt, lock, hover, spin;             // triple jump, turning in the air, on a wall
    int power, mega, item, warp, warpt, drop, posth, end, bounds0, bounds1, hidden, stomps;
    int cam, camy, look, timer, tick, tsub, check, shake;
    int khp, kx, ky, kv, kd, kt, kinv, kjump, kthrow, tilt, tiltv, squash, kdizzy;
    int next; unsigned seed; struct { short c, r; unsigned char t; } cr[6], bump[4];      // planks that fall, boxes that were hit
    Ent ent[NE]; Mover mov[2];
    int stop, boing, sprhigh, spx, spy, kmode, kmt, rage;                // a short stop after a hit; the spring that was stepped on; what the king is about
} Game;
extern Game g; extern Bit bit[NB]; extern unsigned char map[MAPW * ROWS]; extern const Stage STAGES[NSTAGE]; extern const unsigned short KINDS[NKIND];
int tune(void); extern int bellx, bellt; extern int stage, theme, width, lives, fishes, gold, score; extern uint32_t keys, down;
extern int chx[64], chy[64], chn;                                        // blocks that changed: the pictures must follow
void load_stage(int n); void begin(void); void step(void); int kind(int x, int y); int aside(void); int goldbit(int c); unsigned rnd(void); void drop_item(void);
void spark(int t, int x, int y, int vx, int vy, int life);
extern int dbg_on, dbg_fly, dbg_skip, dbg_new; void dbg_text(char *a, char *b); const char *dbg_hint(int n);      // debug mode, see shaggycat-advance/source/debug.h
enum { M_TITLE, M_HOUSE, M_GARDEN, M_ROOF, M_HARBOR, M_CELLAR, M_SNOW, M_BOSS, M_CLEAR, M_OVER, M_END, M_MAP, M_MEGA, M_BONUS, M_NHOUSE, M_NGARDEN, M_NROOF, M_NHARBOR, M_NCELLAR, M_NSNOW, M_NONE = 255 };
enum { S_JUMP, S_FISH, S_SWIPE, S_HIT, S_HURT, S_BUMP, S_POWER, S_LIFE, S_SPRING, S_BELL, S_CLANK, S_BOOM, S_GOLD, S_SPLASH, S_TYPE, S_POUNCE, S_ROAR, S_CRACK, S_COUNT, S_WALL, S_FLIP, S_THROW, S_WARP, S_ITEM, S_MEOW, S_GROW, S_DOWN };
void sfx(int n); void music(int n);
