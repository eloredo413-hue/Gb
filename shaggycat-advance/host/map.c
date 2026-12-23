// map rom prefix sv busy: walks over the whole map
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <stdio.h>
#include <stdlib.h>
static void nolog(struct mLogger *l, int c, enum mLogLevel v, const char *f, va_list a) {}
static struct mLogger L = { .log = nolog }; static color_t buf[240 * 160]; static struct mCore *c; static int shot, mx, B;
static void fr(int n, int k) { c->setKeys(c, k); while (n--) { c->runFrame(c); int b = c->busRead32(c, B); if (b > mx) mx = b; } }
static void snap(const char *p) { char f[300]; sprintf(f, "%s%02d.ppm", p, shot++); FILE *o = fopen(f, "wb"); fprintf(o, "P6 240 160 255\n"); for (int i = 0; i < 240 * 160; i++) { color_t q = buf[i]; fputc(q & 255, o); fputc(q >> 8 & 255, o); fputc(q >> 16 & 255, o); } fclose(o); }
int main(int n, char **v) {
    int sv = strtol(v[3], 0, 16), open = atoi(v[5]); B = strtol(v[4], 0, 16); mLogSetDefaultLogger(&L); c = mCoreFind(v[1]); c->init(c); mCoreInitConfig(c, 0); c->setVideoBuffer(c, buf, 240); mCoreLoadFile(c, v[1]); c->reset(c);
    fr(140, 0); c->busWrite8(c, sv + 4, open); fr(4, 8); fr(140, 0); mx = 0; snap(v[2]);
    for (int i = 0; i < 12; i++) { fr(4, 32); fr(76, 0); if (i & 1 || i == 0) snap(v[2]); } printf("busiest %d of 228\n", mx); return 0;
}
