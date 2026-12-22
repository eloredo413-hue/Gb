// Streaming Ogg Vorbis music and PCM effects through the DSP.
#include <3ds.h>
#include <tremor/ivorbisfile.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *const SONG[] = { "title", "space", "lush", "dry", "cold", "odd", "fire", "tide" };
static const char *const FXN[] = { "jump", "step", "jet", "crystal", "blip", "open", "back", "scan", "found", "pylon", "shard", "hurt", "boost", "land", "pulse", "chirp", "growl", "splash", "buy", "deny", "heal" };
#define NFX (sizeof FXN / sizeof *FXN)
#define BUFS 4
#define BUFLEN 8192                                               // stereo frames
static bool ok;
static struct { s16 *d; u32 n; } fx[NFX];
static ndspWaveBuf wb[BUFS], fw[24];
static s16 *stream;
static volatile int want = -1, quit;
static Thread th;

static void fill(OggVorbis_File *vf, ndspWaveBuf *b) {
    char *p = (char *)b->data_pcm16;
    int left = BUFLEN * 4, sec, loops = 0;
    while (left > 0) {
        long r = ov_read(vf, p, left, &sec);
        if (r == 0) { if (loops++ || ov_pcm_seek(vf, 0)) break; continue; }
        if (r < 0) continue;
        p += r; left -= r;
    }
    memset(p, 0, left);
    b->nsamples = BUFLEN;
    DSP_FlushDataCache(b->data_pcm16, BUFLEN * 4);
    ndspChnWaveBufAdd(0, b);
}
static void music(void *arg) {
    OggVorbis_File vf;
    int cur = -1;
    bool open = false;
    while (!quit) {
        if (want != cur) {
            ndspChnWaveBufClear(0);
            if (open) { ov_clear(&vf); open = false; }
            cur = want;
            if (cur >= 0) {
                char p[40];
                snprintf(p, sizeof p, "romfs:/%s.ogg", SONG[cur]);
                FILE *f = fopen(p, "rb");
                if (f && ov_open(f, &vf, NULL, 0) == 0) { open = true; ndspChnSetRate(0, ov_info(&vf, -1)->rate); for (int i = 0; i < BUFS; i++) fill(&vf, &wb[i]); }
                else if (f) fclose(f);
            }
        }
        if (open) for (int i = 0; i < BUFS; i++) if (wb[i].status == NDSP_WBUF_DONE) fill(&vf, &wb[i]);
        svcSleepThread(20000000LL);
    }
    if (open) ov_clear(&vf);
}
void snd_init(void) {
    if (R_FAILED(ndspInit())) {                                   // no DSP firmware dump on the SD card
        static u8 blank[0x400] __attribute__((aligned(4)));       // emulators accept a stand-in; a console refuses it and stays silent
        memcpy(blank + 0x100, "DSP1", 4);
        *(u32 *)(blank + 0x104) = sizeof blank;
        ndspUseComponent(blank, sizeof blank, 0xff, 0xff);
        if (R_FAILED(ndspInit())) return;
    }
    ok = true;
    ndspSetOutputMode(NDSP_OUTPUT_STEREO);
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
    ndspChnSetInterp(0, NDSP_INTERP_POLYPHASE);
    ndspChnSetFormat(0, NDSP_FORMAT_STEREO_PCM16);
    float mix[12] = { .75f, .75f };
    ndspChnSetMix(0, mix);
    for (int c = 1; c < 24; c++) { ndspChnSetInterp(c, NDSP_INTERP_LINEAR); ndspChnSetRate(c, 22050); ndspChnSetFormat(c, NDSP_FORMAT_MONO_PCM16); float m[12] = { .8f, .8f }; ndspChnSetMix(c, m); }
    s32 pr = 0x30;
    svcGetThreadPriority(&pr, CUR_THREAD_HANDLE);
    th = threadCreate(music, NULL, 32 * 1024, pr - 1, -2, false);
}
void snd_exit(void) {
    if (!ok) return;
    quit = 1;
    if (th) { threadJoin(th, 1000000000ULL); threadFree(th); }
    ndspExit();
}
void a_music(int id) { want = id; }
static void play(int c, int id, bool loop) {
    if (!ok || !fx[id].d) return;
    ndspChnWaveBufClear(c);
    memset(&fw[c], 0, sizeof fw[c]);
    fw[c].data_pcm16 = fx[id].d; fw[c].nsamples = fx[id].n / 2; fw[c].looping = loop;
    ndspChnWaveBufAdd(c, &fw[c]);
}
void a_sfx(int id) { static int c; play(2 + (c = (c + 1) % 14), id, false); }
void a_loop(int on) { if (on) play(1, 2, true); else if (ok) ndspChnWaveBufClear(1); }
