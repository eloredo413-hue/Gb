// Stardrifter for Game Boy Advance
#pragma once
#include <gba.h>
#include <maxmod.h>
#include <string.h>
#include "assets.h"
// the sound mixer interrupts us and uses the same DMA channel, so setting it up must not be interrupted
#undef DMA3COPY
#define DMA3COPY(s, d, c) do { REG_IME = 0; REG_DMA3SAD = (u32)(s); REG_DMA3DAD = (u32)(d); REG_DMA3CNT = DMA_ENABLE | (c); REG_IME = 1; } while (0)
#define EW __attribute__((section(".sbss")))
#define EWD __attribute__((section(".ewram")))
#define IW __attribute__((section(".bss")))
// the busiest code runs from internal RAM: cartridge memory is slow, on flashcards above all
#define HOT __attribute__((section(".iwram"), long_call, noinline, target("arm")))
typedef struct { u32 u, v; s32 du, dv, base, nscale; const u16 *map; u8 *line; s32 roll; const u8 *lut; u8 *dst; } Row;
void sky_table(u32 *tab, int hor) __attribute__((long_call));
int lowest(const u8 *yb) __attribute__((long_call));
void roww(Row *r) __attribute__((long_call));
void rown(Row *r) __attribute__((long_call));
void rowm(Row *r) __attribute__((long_call));
void row0(Row *r) __attribute__((long_call));
void row1(Row *r) __attribute__((long_call));
void row2(Row *r) __attribute__((long_call));
void blit(const u16 *px, int w, int h, int left, int top, u32 step, u32 inv, int flags, const u8 *clip, const u8 *lut, u16 *scr) __attribute__((long_call));
void sky_columns(const u8 *yb, const u32 *tab, int from, u16 *scr) __attribute__((long_call));
void globe(int cx, int cy, int r, int rot, const u8 *tex, const u8 *lut, const u8 *shade, const u16 *map, const u8 *half, int rim, u16 *scr) __attribute__((long_call));
typedef struct { u16 x, y; u8 set, scale, solid, pad; } Prop;
int cull(const Prop *p, int n, int cx, int cy, int fx, int fy, int range, u16 *out, int max) __attribute__((long_call));
void pal_mix(u16 *d, const u16 *p, const u16 *q, int t) __attribute__((long_call));
