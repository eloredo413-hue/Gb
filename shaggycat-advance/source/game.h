// Shaggy Cat Advance
#pragma once
#include "types.h"
#include "../gen/assets.h"
#include <string.h>
#include <stdlib.h>
#define SOLID 1
#define THIN 2
#define HURTS 4
#define FISHY 8
#define BREAKS 16
#define BOX 32
#define BELL 64
#define GOAL 128
#ifdef __arm__
#define EW __attribute__((section(".sbss")))
#define HOT __attribute__((section(".iwram"), long_call, target("arm")))
#else
#define EW
#define HOT
#endif
#define ROWS 11
#define BOSS (NSTAGE - 1)
enum { E_NONE, E_MOUSE, E_BIRD, E_ROBO, E_SPID, E_DOG, E_CRAB, E_PUFFER, E_FROG, E_BAT, E_CHEESE, E_MILK, E_LIFE, E_PUFF, E_POP, E_GONE };
enum { K_A = 1, K_B = 2, K_SEL = 4, K_START = 8, K_RIGHT = 16, K_LEFT = 32, K_UP = 64, K_DOWN = 128, K_R = 256, K_L = 512 };
typedef struct { s16 x, y; s16 vy; u8 t, was, st, hp; s8 d; u8 tm; } Ent;
typedef struct { s16 x, y; s8 d; u8 t, n; } Mover;                    // t: 20 across, 21 up and down
typedef struct { int x, y; s16 vx, vy; u8 t, life; } Bit;             // 1/16 dots: too many for 16 bits in a long stage
#define NE 14
#define NB 24
enum { P_DUST, P_STAR, P_SHARD, P_DROP, P_LEAF, P_ZED, P_NUM };
extern Ent ent[NE]; extern Mover mov[2]; extern Bit bit[NB];
extern u8 map[256 * ROWS];
extern int stage, theme, width, lives, hearts, fishes, inv, gold, shake, score, timer, tick, check;
extern int px, py, vx, vy, X, Y, face, ground, dead, won, swipe, pounce, still, anim, ride, cam, camy, skid;
extern int khp, kx, ky, kv, kd, kt, kinv, kmode, kmt;                   // the Rat King: hits left, place, speed, side, what he is doing and since when
enum { K_COME, K_ROAR, K_WALK, K_CROUCH, K_LEAP, K_LAND, K_WIND, K_THROW, K_OUCH, K_DIZZY, K_OFF };
extern int boing, spx, spy;
extern int tilt, squash;                                               // the boss's platform: 1/16 of 1/4096 turn; how flat the king has just been pressed
extern u32 keys, down;
extern int chx[8], chn;                                               // blocks that changed: the screen must follow
void load_stage(int n); void begin(void); void step(void); int kind(int x, int y);
int goldbit(int c); void spark(int t, int x, int y, int vx, int vy, int life); u32 rnd(void);
extern int dbg_on, dbg_fly, dbg_skip, dbg_new; void dbg_text(char *a, char *b); const char *dbg_hint(int n);      // debug mode, see debug.h
// sound
enum { M_TITLE, M_HOUSE, M_GARDEN, M_ROOF, M_HARBOR, M_CELLAR, M_SNOW, M_BOSS, M_CLEAR, M_OVER, M_END, M_MAP, M_NONE = 255 };
enum { S_JUMP, S_FISH, S_SWIPE, S_HIT, S_HURT, S_BUMP, S_POWER, S_LIFE, S_SPRING, S_BELL, S_CLANK, S_BOOM, S_GOLD, S_SPLASH, S_TYPE, S_POUNCE, S_ROAR, S_CRACK, S_COUNT, S_DIE };
void sfx(int n); void music(int n);
// save.c
typedef struct { u32 magic; u8 open, crown, gold[14]; u32 best, sum; } Save;
extern Save sv; void save_load(void); void save_store(void); void save_run(void); void save_fresh(void); int goldcount(void); int save_state(void);
// main.c
void frame(void); void wait(int n);
// ui.c
extern int mapat;                                                     // where the cat stands on the map
void title(void); int worldmap(void); void card(void); void ending(void); void gameover(void);
