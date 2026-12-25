// Shaggy Cat Color, for the Game Boy Color only
#pragma once
#include <gbdk/platform.h>
#include <gb/cgb.h>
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
enum { B_EMPTY, B_TOP, B_INNER, B_BLOCK, B_PLANK, B_CRATE, B_BOX, B_MILK, B_USED, B_FISH, B_SPIKES, B_SPRING, B_CRUMB, B_BELL, B_BK1, B_BK2, B_LIFE, B_GOLD, B_SPIKEAIR, B_SPIKEPIT };
enum { E_NONE, E_MOUSE, E_CROW, E_ROBO, E_SPID, E_DOG, E_CRAB, E_JUMP, E_FROG, E_BAT, E_MILK, E_LIFE, E_PUFF, E_CHEESE, E_POP, E_RING };
#define BELLUP 3                                                 // a bell hangs a little above the ground
#define V1 8                                                     // sprite tiles in the second bank of video memory
typedef struct { u8 t; u16 x; u8 y; s8 d; u8 tm, st, hp; } Ent;
typedef struct { u8 t; u16 x; u8 y; s8 d; u8 n; } Mover;         // t: 20 across, 21 up and down
#define NE 8
#define BOSS (NSTAGE - 1)
extern const u8 THEME[];                                         // of every world
extern Ent ent[NE]; extern Mover mov[2];
extern u8 scx, scy, keys, down, tick, line[21];
extern u8 stage, theme, width, lives, hearts, fishes, inv, ouch, gold, hudnew;
extern u16 score, timer, px, cam, X; extern s16 py, Y; extern s8 vx, vy;
extern u8 ground, face, dead, won, swipe, sprung, on, shake;
extern u8 khp, kt, kinv, kjump; extern u16 kx; extern s16 ky, kv; extern s8 kd;
extern const u8 *next; extern u8 list[160];
extern u16 end; extern u8 ride, check, dbg, fly, skip;
// main.c
void frame(void); void wait(u8 n); void fade_out(void); void fade_in(void);
void spr(u16 wx, s16 wy, u8 t, u8 prop); void spr1(s16 x, s16 y, u8 t, u8 prop); void hide(u8 from);
u8 kind(u16 x, s16 y); Ent *spawn(u8 t, u16 x, u8 y); void puff(u16 x, u8 y); void earn(u8 n); void hurt(void);
void clean(void); void show(void); void picture(u8 n); void text(u8 x, u8 y, const char *s); void cells(u8 x, u8 y, u8 n); void digits(u8 *o, u16 v, u8 n); u8 code(char c);
void vcopy(u8 bank, u8 *to, const u8 *from, u16 n);
void put(u8 c, u8 r, u8 v); void debug(void) BANKED; void debughelp(void) BANKED; void skipto(void) BANKED;
// draw.c
void body(u8 f, u8 flip) BANKED; void whirl(u8 n) BANKED; void draw_cat(void) BANKED; void draw_objects(void) BANKED;
extern u8 EYE[16], boing, spx, spy, obt[14], oby[14], obn, anim, still, dust, dusty; extern u16 obx[14], dustx;
// foes.c
void entities(void) BANKED; void stars(void) BANKED; void king(void) BANKED; void kingtail(void) BANKED; void catdust(void) BANKED; void movers(void) BANKED; void room(void) BANKED; void furniture(void) BANKED; void bits(void) BANKED;
// ui.c
void title(void) BANKED; u8 worldmap(void) BANKED; void card(void) BANKED; void ending(void) BANKED; void gameover(void) BANKED;
void save_load(void) BANKED; void save_stage(void) BANKED; u8 goldcount(void) BANKED;
extern u8 crowned;
// sound
enum { M_TITLE, M_HOUSE, M_GARDEN, M_ROOF, M_HARBOR, M_CELLAR, M_SNOW, M_BOSS, M_CLEAR, M_OVER, M_END, M_MAP, M_NONE = 255 };
enum { S_JUMP, S_FISH, S_SWIPE, S_HIT, S_HURT, S_BUMP, S_POWER, S_LIFE, S_SPRING, S_BELL, S_CLANK, S_BOOM, S_GOLD, S_SPLASH, S_TYPE };
extern u8 mood;                                                   // 0 the cat rests, 1 walks, 2 runs or flies: the band plays along
void snd_init(void); void snd_tick(void); void music(u8 n); void sfx(u8 n);
extern u8 wide, runs, sent, has[85], fhas[8], ROW[48]; extern const u8 *next_, *nlist; extern u8 pend, nrun; extern OAM_item_t *oam;
