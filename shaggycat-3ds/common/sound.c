// Music streamed from Ogg files and sound effects, through the sound chip. SONGS and EFFECTS: names, in the order of the numbers in the rules.
#include <3ds.h>
#include <tremor/ivorbisfile.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sounds.h"
static const char *const SONG[] = { SONGS }, *const FXN[] = { EFFECTS };
static const unsigned char ONCE[] = { ONCES };                    // these end in silence
#define NFX (sizeof FXN / sizeof *FXN)
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define BUFS 4
#define BUFLEN 8192
static bool ok;
static struct { s16 *d; u32 n; } fx[NFX];
static ndspWaveBuf wb[BUFS], fw[24];
static s16 *stream;
static volatile int want = -1, quit, back = -1; static volatile float vol = 1;
static Thread th;

static int now = -1;
static void fill(OggVorbis_File *vf, ndspWaveBuf *b) {
    char *p = (char *)b->data_pcm16;
    int left = BUFLEN * 4, sec, loops = 0;
    while (left > 0) {
        long r = ov_read(vf, p, left, &sec);
        if (r == 0) { if (now >= 0 && ONCE[now]) break; if (loops++ || ov_pcm_seek(vf, 0)) break; continue; }
        if (r < 0) continue;
        p += r; left -= r;
    }
    memset(p, 0, left);
    b->nsamples = BUFLEN;
    DSP_FlushDataCache(b->data_pcm16, BUFLEN * 4);
    ndspChnWaveBufAdd(0, b);
}
static void player(void *arg) {
    OggVorbis_File vf;
    int cur = -1;
    bool open = false;
    while (!quit) {
        if (want != cur) {
            ndspChnWaveBufClear(0);
            if (open) { ov_clear(&vf); open = false; }
            cur = now = want; int at = back; back = -1;
            if (cur >= 0) {
                char p[40];
                snprintf(p, sizeof p, "romfs:/%s.ogg", SONG[cur]);
                FILE *f = fopen(p, "rb");
                if (f && ov_open(f, &vf, NULL, 0) == 0) { open = true; ndspChnSetRate(0, ov_info(&vf, -1)->rate); if (at > 0) ov_pcm_seek(&vf, at); for (int i = 0; i < BUFS; i++) fill(&vf, &wb[i]); }
                else if (f) fclose(f);
            }
        }
        if (open) for (int i = 0; i < BUFS; i++) if (wb[i].status == NDSP_WBUF_DONE) fill(&vf, &wb[i]);
        svcSleepThread(20000000LL);
    }
    if (open) { back = (int)ov_pcm_tell(&vf); ov_clear(&vf); }
}
static void setvol(void) { float m[12] = { .8f * vol, .8f * vol }; ndspChnSetMix(0, m); }
static bool chip(void) {
    if (R_FAILED(ndspInit())) {                                   // no DSP firmware dump on the SD card
        static u8 blank[0x400] __attribute__((aligned(4)));       // emulators accept a stand-in; a console refuses it and stays silent
        memcpy(blank + 0x100, "DSP1", 4);
        *(u32 *)(blank + 0x104) = sizeof blank;
        ndspUseComponent(blank, sizeof blank, 0xff, 0xff);
        if (R_FAILED(ndspInit())) return false;
    }
    ndspSetOutputMode(NDSP_OUTPUT_STEREO); return true;
}
static void go(void);
void snd_init(void) {
    ok = chip(); if (!ok) return;
    for (unsigned i = 0; i < NFX; i++) {
        char p[40];
        snprintf(p, sizeof p, "romfs:/%s.pcm", FXN[i]);
        FILE *f = fopen(p, "rb");
        if (!f) continue;
        fseek(f, 0, SEEK_END); fx[i].n = ftell(f); fseek(f, 0, SEEK_SET);
        fx[i].d = linearAlloc(fx[i].n);
        fread(fx[i].d, 1, fx[i].n, f);
        fclose(f);
        DSP_FlushDataCache(fx[i].d, fx[i].n);
    }
    stream = linearAlloc(BUFS * BUFLEN * 4);
    for (int i = 0; i < BUFS; i++) wb[i].data_pcm16 = stream + i * BUFLEN * 2;
    go();
}
static void go(void) {
    ndspChnSetInterp(0, NDSP_INTERP_POLYPHASE);
    ndspChnSetFormat(0, NDSP_FORMAT_STEREO_PCM16);
    setvol();
    for (int c = 1; c < 24; c++) { ndspChnSetInterp(c, NDSP_INTERP_POLYPHASE); ndspChnSetRate(c, 32000); ndspChnSetFormat(c, NDSP_FORMAT_MONO_PCM16); float m[12] = { .8f, .8f }; ndspChnSetMix(c, m); }
    s32 pr = 0x30;
    svcGetThreadPriority(&pr, CUR_THREAD_HANDLE);
    // Taking music apart is hard work for this machine. It must not hold up the pictures, so it is done by a processor of its own: the third one of a New 3DS, or the part of the second one that games may have. If neither can be had, it is done in the time the game leaves over
    extern int e_new; th = NULL; if (e_new) th = threadCreate(player, NULL, 32 * 1024, 0x18, 2, false);
    if (!th && R_SUCCEEDED(APT_SetAppCpuTimeLimit(30))) th = threadCreate(player, NULL, 32 * 1024, 0x18, 1, false);
    if (!th) th = threadCreate(player, NULL, 32 * 1024, MIN(pr + 1, 0x3f), -2, false);
}
static void halt(void) { quit = 1; if (th) { threadJoin(th, U64_MAX); threadFree(th); th = NULL; } for (int c = 0; c < 24; c++) ndspChnWaveBufClear(c); ndspExit(); }
void snd_exit(void) { if (ok) halt(); ok = false; }
// around a visit to the HOME Menu: no thread and no sound chip are held while the game is away; the tune goes on where it was
static bool resting;
void snd_rest(void) { if (!ok) return; back = -1; halt(); ok = false; resting = true; }
void snd_wake(void) { if (!resting) return; resting = false; ok = chip(); if (!ok) return; quit = 0; memset(fw, 0, sizeof fw); for (int i = 0; i < BUFS; i++) { s16 *d = wb[i].data_pcm16; memset(&wb[i], 0, sizeof wb[i]); wb[i].data_pcm16 = d; } go(); }
void music(int n) { want = n == 255 ? -1 : n; }
void snd_volume(int v) { vol = v / 1024.f; if (ok) setvol(); }
void sfx(int n) {
    static int c; if (!ok || (unsigned)n >= NFX || !fx[n].d) return; int k = 1 + (c = (c + 1) % 16); ndspChnWaveBufClear(k); memset(&fw[k], 0, sizeof fw[k]); fw[k].data_pcm16 = fx[n].d; fw[k].nsamples = fx[n].n / 2; ndspChnWaveBufAdd(k, &fw[k]);
}
