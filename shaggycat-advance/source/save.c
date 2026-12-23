// The save: battery memory in the cartridge and, on a SuperCard, also two blocks inside the game's own file on the SD card (sdsave.c).
// Each copy carries a number; the highest valid one is the latest.
#include "hw.h"
#include "sdsave.h"
const char SAVETYPE[] __attribute__((used, aligned(4))) = "SRAM_V113";
Save sv;
typedef struct { char mark[16]; Save s; u32 seq, nseq; u8 rest[512 - 16 - sizeof(Save) - 8]; } Block;
#define MARK "SHAGGY CAT SAVE!"
#define MAGIC 0x54434753
static const Block saverom[SD_SLOTS] __attribute__((used, aligned(512))) = { { .mark = MARK }, { .mark = MARK } };
static EW Block blk __attribute__((aligned(4)));
static u32 seq; static int sdon, dirty, unproven, sdwait, sdfail;
#define CARTRAM ((vu8 *)0x0e000000)
static u32 checksum(void) { const u8 *p = (u8 *)&sv; u32 h = 2166136261u; for (unsigned i = 0; i < sizeof sv - 4; i++) h = (h ^ p[i]) * 16777619u; return h; }
static int valid(void) { return sv.magic == MAGIC && sv.sum == checksum() && sv.open < NSTAGE; }
void save_fresh(void) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; }
int goldcount(void) { int n = 0; for (int i = 0; i < BOSS; i++) n += (sv.gold[i] & 1) + (sv.gold[i] >> 1 & 1) + (sv.gold[i] >> 2 & 1); return n; }
void save_store(void) {
    sv.sum = checksum(); seq++; u32 t[2] = { seq, ~seq };
    for (unsigned i = 0; i < sizeof sv; i++) CARTRAM[i] = ((u8 *)&sv)[i];
    for (unsigned i = 0; i < 8; i++) CARTRAM[sizeof sv + i] = ((u8 *)t)[i];
    dirty = 1;
}
void save_load(void) {
    u32 t[2]; int ok = 0; Save best;
    memset(&blk, 0, sizeof blk); memcpy(blk.mark, MARK, 16);
    sdon = !(~REG_KEYINPUT & K_SEL) && sd_find(((u32)saverom - 0x08000000) >> 9, (const u8 *)blk.mark);          // hold SELECT at the start to leave the SD card alone
    for (unsigned i = 0; i < sizeof sv; i++) ((u8 *)&sv)[i] = CARTRAM[i];
    for (unsigned i = 0; i < 8; i++) ((u8 *)t)[i] = CARTRAM[sizeof sv + i];
    if (valid()) ok = 1, seq = t[0] == ~t[1] ? t[0] : 0;
    best = sv;
    for (int k = 0; k < SD_SLOTS && sdon; k++) {
        const Block *q = (const Block *)sd_read(k);
        if (!q) { sdon = 0; break; }
        sv = q->s;
        if (valid() && q->seq == ~q->nseq && (!ok || q->seq > seq)) ok = 1, seq = q->seq, best = sv;
    }
    sv = best; if (!ok) save_fresh();
}
int save_state(void) { return !sdon ? 0 : dirty || unproven ? 1 : 2; }
void save_run(void) {                                                 // called from quiet screens, right after a new picture appeared
    if (!sdon || sdwait-- > 0) return;
    if (unproven) {                                                   // a moment after a save: is it really there?
        const Block *q = (const Block *)sd_read(blk.seq & 1); unproven = 0;
        if (!q || q->seq != blk.seq || q->s.sum != blk.s.sum) { dirty = 1; if (++sdfail > 3) sdon = 0; } else sdfail = 0;
        sdwait = 20;
    } else if (dirty) {
        sv.sum = checksum(); blk.s = sv; blk.seq = seq; blk.nseq = ~seq;
        int k = sd_write(seq & 1, (const u32 *)&blk);
        if (k > 0) { dirty = 0; unproven = 1; sdwait = 15; } else if (k < 0 || ++sdfail > 3) sdon = 0; else sdwait = 30;
    }
}
