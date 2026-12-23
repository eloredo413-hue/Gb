// Shaggy Cat for the original Game Boy
#pragma once
#include <gbdk/platform.h>
#include <string.h>
#include "../gen/assets.h"
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16;
extern u8 keys, down, tick;
void frame(void);
// sound
enum { M_TITLE, M_HOUSE, M_GARDEN, M_ROOF, M_CELLAR, M_BOSS, M_CLEAR, M_OVER, M_END, M_NONE = 255 };
enum { S_JUMP, S_FISH, S_SWIPE, S_HIT, S_HURT, S_BUMP, S_POWER, S_LIFE, S_SPRING, S_BELL, S_CLANK, S_BOOM };
void snd_init(void); void snd_tick(void); void music(u8 n); void sfx(u8 n);
