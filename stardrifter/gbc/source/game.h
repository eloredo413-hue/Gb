// Stardrifter for Game Boy and Game Boy Color
#pragma once
#include <gbdk/platform.h>
#include <string.h>
#include "../gen/assets.h"
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16;

// ---- save data (battery RAM bank 0)
typedef struct { u16 magic; u8 log[6], pylons[6], crystals[6][3], shards, upgrades, visited, where, ended; u16 lumens; u16 sum; } Save;
extern Save sv;
enum { UP_COLD, UP_HEAT, UP_JET, UP_BOOTS, UP_SCAN, UP_WARP, UP_COUNT };
extern const u8 BIT[8];
#define HAS(u) (sv.upgrades & BIT[u])
void save_game(void);
u8 load_game(void);

// ---- the world being explored (battery RAM bank 1)
#define MAP ((u8 *)0xA000)                 // 64x64 cells
#define MT ((u8 *)0xB000)                  // four tiles per kind of cell, one table per corner
#define MA ((u8 *)0xB400)                  // their attributes
#define TY ((u8 *)0xB800)                  // what the cell is
#define PTS ((u8 *)0xB900)                 // places, crystals, animals: x, y pairs
#define F_WATER 4
#define F_SOLID 8
#define F_FACE 16
#define CELL(px, py) MAP[((u16)((py) & 0x3f0) << 2) | (((px) & 0x3ff) >> 4)]
extern u8 world;

// ---- machine
extern u8 cgb, keys, down, tick;
extern u16 cpal[64];                       // colours before fading: 32 background, 32 sprites
void frame(void);                          // wait for the next frame, read the buttons
void copy(u8 bank, u16 from, void *to, u16 n);
void vload(u8 bank, u16 from, u16 to, u16 n);
void pal_load(u8 bank, u16 from, u8 first, u8 n);
void fade(u8 level);                       // 0 clear .. 4 dark, or 5 .. 8 towards white
void fade_out(u8 white);
void fade_in(u8 white);
void screen_off(void);
void clear_sprites(u8 from);
extern u8 fadelvl;
// ---- pictures
extern u8 picw, pich, picn;
void picture(u8 n, u8 x, u8 y, u8 tile0, u8 pals);  // picture n (colour or grey as fits) to the background map
// ---- text
#define TX0 200                            // letters are put into tiles 200-255 as they are needed
void text_reset(void);
void text(u8 win, u8 x, u8 y, const char *s);
void number(u8 win, u8 x, u8 y, u16 v);
u8 wrap(u8 win, u8 x, u8 y, u8 w, const char *s);   // word wrap, returns lines used
void blank(u8 win, u8 x, u8 y, u8 w, u8 h);
extern u8 textpal;
// ---- sound
enum { S_JUMP, S_BLIP, S_OK, S_BACK, S_CRYSTAL, S_SCAN, S_FOUND, S_PYLON, S_SHARD, S_HURT, S_BOOST, S_LAND, S_PULSE, S_DENY, S_JET, S_SPLASH, S_GROWL };
void music(u8 n);
void sfx(u8 n);
void snd_init(void);
// ---- randomness and maths
u8 rnd(void);
extern const s8 SINT[32];
#define SIN(a) SINT[(a) & 31]
#define COS(a) SINT[((a) + 8) & 31]
// ---- scenes
extern const char *const NAME[7];
extern const char *const TAG[7];
void title(void) BANKED;
void intro(void) BANKED;
u8 star_map(void) BANKED;                  // choose where to go: 0-5 a world, 6 the gate
void flight(u8 to) BANKED;
u8 arrival(u8 to) BANKED;                  // 1: land, 0: back to the map
void ending(void) BANKED;
void menu(u16 hx, u16 hy) BANKED;
u8 bitcount(u8 v);
void log_text(u8 w, u8 i) BANKED;               // into buf: name, 0, description
extern char buf[96];
void play(void) BANKED;                    // explore the current world until the ship leaves
