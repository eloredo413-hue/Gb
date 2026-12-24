// Music from Ogg files and sound effects, mixed here; the machine calls snd_mix whenever it needs more. SONGS and EFFECTS: names, in the order of the numbers in the rules.
#include "eng.h"
#include "plat.h"
#include "sounds.h"
#include <pthread.h>
#include <stdio.h>
#define STB_VORBIS_NO_PUSHDATA_API
#define STB_VORBIS_NO_STDIO
#define STB_VORBIS_NO_INTEGER_CONVERSION
#include "stb_vorbis.h"
static const char *const SONG[] = { SONGS }, *const FXN[] = { EFFECTS }; static const unsigned char ONCE[] = { ONCES };      // these end in silence
static const int AGAIN[] = { AGAINS };      // where a song goes on when it has come to its end: behind its opening
#define NFX (sizeof FXN / sizeof *FXN)
#define VOICES 12
static struct { s16 *d; int n; } fx[NFX]; static struct { const s16 *d; int n; float at, step, l, r; } vo[VOICES];
static struct { u8 *file; stb_vorbis *v; int song, once; float vol, *buf[2]; int have, at; float hold[2][4096]; } tr[2];      // two at a time: the old one fades out under the new one
static pthread_mutex_t lk = PTHREAD_MUTEX_INITIALIZER; static int cur, want = -1, ready; static volatile float vol = 1, vnow = 1;
static void fxload(void) {      // ADPCM would be smaller, but the package is packed anyway
    for (unsigned i = 0; i < NFX; i++) { char p[40]; int z = 0; snprintf(p, sizeof p, "%s.pcm", FXN[i]); fx[i].d = p_asset(p, &z); fx[i].n = z / 2; }
}
void snd_init(void) { fxload(); ready = 1; }
static void closed(int k) { if (tr[k].v) stb_vorbis_close(tr[k].v); free(tr[k].file); tr[k].v = 0; tr[k].file = 0; tr[k].have = tr[k].at = 0; }
static void opened(int k, int n) {
    closed(k); tr[k].song = n; if (n < 0) return; char p[40]; int z = 0, e = 0; snprintf(p, sizeof p, "%s.ogg", SONG[n]); tr[k].file = p_asset(p, &z); if (!tr[k].file) return; tr[k].v = stb_vorbis_open_memory(tr[k].file, z, &e, 0); tr[k].once = ONCE[n]; tr[k].vol = 1;
}
static int more(int k) {      // the next piece of a song
    if (!tr[k].v) return 0; float *o[2] = { tr[k].hold[0], tr[k].hold[1] }; int n = stb_vorbis_get_samples_float(tr[k].v, 2, o, 4096); if (!n && !tr[k].once) { stb_vorbis_seek(tr[k].v, AGAIN[tr[k].song]); n = stb_vorbis_get_samples_float(tr[k].v, 2, o, 4096); } if (!n) { closed(k); return 0; } tr[k].have = n; tr[k].at = 0; return n;
}
static float soft(float x) { x = x < -1.5f ? -1.5f : x > 1.5f ? 1.5f : x; return x - x * x * x * (4 / 27.f); }      // loud places are rounded, not cut
void snd_mix(short *out, int n) {
    int w = want; if (w != tr[cur].song) { cur ^= 1; opened(cur, w); }
    pthread_mutex_lock(&lk);
    for (int i = 0; i < n; i++) {
        float l = 0, r = 0; vnow += (vol - vnow) * .0004f;
        for (int k = 0; k < 2; k++) { if (!tr[k].v) continue; if (k != cur) { tr[k].vol -= 1 / 14000.f; if (tr[k].vol <= 0) { closed(k); tr[k].song = -1; continue; } } if (tr[k].at >= tr[k].have && !more(k)) continue; float v = tr[k].vol * vnow * .80f; l += tr[k].hold[0][tr[k].at] * v; r += tr[k].hold[1][tr[k].at++] * v; }
        for (int k = 0; k < VOICES; k++) if (vo[k].d) { int a = (int)vo[k].at; if (a + 1 >= vo[k].n) { vo[k].d = 0; continue; } float f = vo[k].at - a, s = vo[k].d[a] * (1 - f) + vo[k].d[a + 1] * f; l += s * vo[k].l; r += s * vo[k].r; vo[k].at += vo[k].step; }
        out[i * 2] = (short)(soft(l) * 32000); out[i * 2 + 1] = (short)(soft(r) * 32000);
    }
    pthread_mutex_unlock(&lk);
}
void music(int n) { want = n == 255 ? -1 : n; }
void snd_volume(int v) { vol = v / 1024.f; }
void sfx(int n) { static int c; if (!ready || (unsigned)n >= NFX || !fx[n].d) return; pthread_mutex_lock(&lk); int k = c = (c + 1) % VOICES; vo[k].d = fx[n].d; vo[k].n = fx[n].n; vo[k].at = 0; vo[k].step = 1; vo[k].l = vo[k].r = .74f / 32768; pthread_mutex_unlock(&lk); }
