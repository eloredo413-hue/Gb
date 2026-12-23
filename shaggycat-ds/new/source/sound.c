#include <nds.h>
#include <maxmod9.h>
#include "soundbank.h"
#include "soundbank_bin.h"
#include "../gen/order.h"
static const u16 fx[] = { FX_LIST }, mus[] = { MUS_LIST }; static int playing = 255; 
void snd_init(void) { mmInitDefaultMem((mm_addr)soundbank_bin); for (unsigned i = 0; i < sizeof fx / 2; i++) mmLoadEffect(fx[i]); }
void music(int n) { if (n == playing) return; if (playing != 255) { mmStop(); mmUnload(mus[playing]); } playing = n; if (n == 255) return; mmLoad(mus[n]); mmStart(mus[n], n == ONCE ? MM_PLAY_ONCE : MM_PLAY_LOOP); mmSetModuleVolume(880); }
void sfx(int n) { mmEffect(fx[n]); }
void snd_volume(int v) { mmSetModuleVolume(v * 880 / 1024); }
