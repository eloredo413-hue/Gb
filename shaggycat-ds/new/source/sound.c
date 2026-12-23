// Sound: all tunes are one module, each with its own place to start.
#include <nds.h>
#include <maxmod9.h>
#include "soundbank.h"
#include "soundbank_bin.h"
#include "../gen/order.h"
static const u16 fx[] = { FX_LIST }; static const u8 at[] = { STARTS }; static int playing = 255;
void snd_init(void) { mmInitDefaultMem((mm_addr)soundbank_bin); for (unsigned i = 0; i < sizeof fx / 2; i++) mmLoadEffect(fx[i]); mmLoad(MOD_MUSIC); }
void music(int n) { if (n == playing) return; if (playing != 255) mmStop(); playing = n; if (n == 255) return; mmStart(MOD_MUSIC, MM_PLAY_LOOP); mmPosition(at[n]); mmSetModuleVolume(780); }
void sfx(int n) { mmEffect(fx[n]); }
void snd_volume(int v) { mmSetModuleVolume(v * 780 / 1024); }
