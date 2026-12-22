#pragma once
#define SD_SLOTS 2
#define SD_MINFILE 0x1000000                                              // the game is bigger than this, most other files are not
#define SDCALL __attribute__((long_call))
bool sd_find(u32 firstsector, const u8 *mark) SDCALL;                     // mark: 16 bytes in RAM
const u32 *sd_read(int slot) SDCALL;
int sd_write(int slot, const u32 *block512) SDCALL;
