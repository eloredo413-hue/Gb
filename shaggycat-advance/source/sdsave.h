#pragma once
#define SD_SLOTS 2
#define SD_MINFILE 0x40000                                               // smaller files on the card cannot be the game
#define SDCALL __attribute__((long_call))
bool sd_find(u32 firstsector, const u8 *mark) SDCALL;                     // mark: 16 bytes in RAM
const u32 *sd_read(int slot) SDCALL;
int sd_write(int slot, const u32 *block512) SDCALL;
