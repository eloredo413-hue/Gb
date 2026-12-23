// play rom.gba stage keys.bin prefix sv swamp...: starts a stage in the emulator core and plays recorded keys through it
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <stdio.h>
#include <stdlib.h>
static void nolog(struct mLogger *l, int c, enum mLogLevel v, const char *f, va_list a) {}
static struct mLogger L = { .log = nolog }; static color_t buf[240 * 160]; static struct mCore *c; static const char *pre; static int shot;
static void fr(int n, int k) { c->setKeys(c, k); while (n--) c->runFrame(c); }
static int W(int a) { return (int)c->busRead32(c, a); }
static void snap(void) { char f[300]; sprintf(f, "%s%02d.ppm", pre, shot++); FILE *o = fopen(f, "wb"); fprintf(o, "P6 240 160 255\n"); for (int i = 0; i < 240 * 160; i++) { color_t p = buf[i]; fputc(p & 255, o); fputc(p >> 8 & 255, o); fputc(p >> 16 & 255, o); } fclose(o); }
int main(int n, char **v) {
    int A[16]; for (int i = 5; i < n; i++) A[i - 5] = strtol(v[i], 0, 16); enum { SV, TICK, WON, DEAD, XX, STAGE, KHP, LIVES, BUSY }; int st = atoi(v[2]); pre = v[4];
    mLogSetDefaultLogger(&L); c = mCoreFind(v[1]); c->init(c); mCoreInitConfig(c, 0); c->setVideoBuffer(c, buf, 240); mCoreLoadFile(c, v[1]); c->reset(c);
    static u_int16_t k[90000]; FILE *f = fopen(v[3], "rb"); int nk = f ? fread(k, 2, 90000, f) : 0;
    fr(110, 0); snap(); fr(30, 0); c->busWrite8(c, A[SV] + 4, st); fr(4, 8); fr(110, 0);
    if (!st) { fr(40, 0); snap(); fr(4, 8); fr(60, 0); }
    snap(); fr(4, 1); fr(70, 0); snap(); c->busWrite32(c, A[TICK], 77);
    int w = 0; while (W(A[TICK]) != 0 && w++ < 400) fr(1, 0);
    int st_ = getenv("STEP") ? atoi(getenv("STEP")) : 220; int last = -1, t = 0, mx = 0, slow = 0, same = 0; w = 0;
    while (w++ < 60000) { int q = W(A[TICK]); if (q == last) { if (q) slow++; if (++same > 200) break; } else same = 0; last = q; if (q > 3 && W(A[BUSY]) > mx) mx = W(A[BUSY]); if (W(A[WON]) || W(A[DEAD])) break; if (q % st_ == st_ * 5 / 11 && !same) snap(); fr(1, q < nk ? k[q] : 0); }
    printf("stage %d: won %d dead %d at %d (keys %d) x %d khp %d, %d late frames, busiest %d of 228 lines\n", W(A[STAGE]), W(A[WON]), W(A[DEAD]), W(A[TICK]), nk, W(A[XX]) / 16, W(A[KHP]), slow, mx);
    fr(60, 0); snap(); for (int i = 0; i < 6; i++) { fr(st == 12 ? 500 : 90, 0); snap(); } printf("then stage %d, open %d, lives %d\n", W(A[STAGE]), c->busRead8(c, A[SV] + 4), W(A[LIVES])); return 0;
}
