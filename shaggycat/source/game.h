// Shaggy Cat for the original Game Boy
#pragma once
#include <gbdk/platform.h>
#include <string.h>
#include "../gen/assets.h"
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16;
#define SOLID 1
#define THIN 2
#define HURTS 4
#define FISHY 8
#define BREAKS 16
#define BOX 32
#define BELL 64
#define GOAL 128
#define BOSS (NSTAGE - 1)
enum { B_EMPTY, B_TOP, B_INNER, B_BLOCK, B_PLANK, B_CRATE, B_BOX, B_MILK, B_USED, B_FISH, B_SPIKES, B_SPRING, B_CRUMB, B_BELL, B_BK1, B_BK2, B_LIFE, B_SPRING1, B_SPRING2 };     // see FUNC in tools/build.py
enum { E_NONE, E_MOUSE, E_CROW, E_ROBO, E_SPID, E_DOG, E_CRAB, E_JUMP, E_FROG, E_BAT, E_MILK, E_LIFE, E_PUFF, E_CHEESE, E_POP, E_RING };
#define FERRY 10                                                 // its place in ZOO and tile[]
typedef struct { u8 t; u16 x; u8 y; s8 d; u8 tm, st, hp; } Ent;
typedef struct { u8 t; u16 x; u8 y; s8 d; u8 n; } Mover;         // t: 20 across, 21 up and down
#define NE 7
extern Ent ent[NE]; extern Mover mov[2]; extern u8 tile[15], kingt;
extern u8 keys, down, tick;
extern u8 stage, theme, lives, hearts, inv, hudnew, ouch;
extern u16 cam, X; extern s16 py, Y; extern s8 vx, vy;
extern u8 ground, face, dead, won, swipe, sprung, on;
extern u8 khp, kt, kinv, kjump; extern u16 kx; extern s16 ky, kv; extern s8 kd;
extern const u8 *next; extern u8 list[160];
extern u16 px, end; extern u8 ride, dbg, fly, skip;
// main.c
void frame(void); void spr(u16 wx, s16 wy, u8 t, u8 flip);
u8 kind(u16 x, s16 y); Ent *spawn(u8 t, u16 x, u8 y); void puff(u16 x, u8 y); void earn(u8 n); void hurt(void);
void put(u8 c, u8 r, u8 v); u8 code(char c); void text(u8 x, u8 y, const char *s); void digits(u8 *o, u16 v, u8 n);
void debug(void) BANKED; void debughelp(void) BANKED;
// foes.c
void entities(void) BANKED; void stars(void) BANKED; void king(void) BANKED; void movers(void) BANKED;
// sound
enum { M_TITLE, M_HOUSE, M_GARDEN, M_ROOF, M_HARBOR, M_CELLAR, M_SNOW, M_BOSS, M_CLEAR, M_OVER, M_END, M_NONE = 255 };
enum { S_JUMP, S_FISH, S_SWIPE, S_HIT, S_HURT, S_BUMP, S_POWER, S_LIFE, S_SPRING, S_BELL, S_CLANK, S_BOOM, S_SPLASH };
void snd_init(void); void snd_tick(void); void music(u8 n); void sfx(u8 n);
