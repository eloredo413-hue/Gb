// maxmod glue; kept apart because the sound bank header reuses the names of our enums.
#include <nds.h>
#include <maxmod9.h>
#include "soundbank.h"
#include "soundbank_bin.h"
#include "../../common/gen/order.h"

static const u16 sfx[] = { SFX_LIST }, mus[] = { MUS_LIST };
static int playing = -1, loop, tick;
void snd_init(void) {
    mmInitDefaultMem((mm_addr)soundbank_bin);
    for (unsigned i = 0; i < sizeof sfx / 2; i++) mmLoadEffect(sfx[i]);
}
void a_music(int id) {
    if (id == playing) return;
    if (playing >= 0) { mmStop(); mmUnload(mus[playing]); }
    playing = id;
    if (id < 0) return;
    mmLoad(mus[id]);
    mmStart(mus[id], MM_PLAY_LOOP);
    mmSetModuleVolume(960);
}
void a_sfx(int id) { mmEffect(sfx[id]); }
void a_loop(int on) { loop = on; tick = 0; }
void snd_tick(void) { if (loop && tick++ % 24 == 0) mmEffect(SFX_JET); }
