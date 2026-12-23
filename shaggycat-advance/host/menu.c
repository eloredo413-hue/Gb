// menus, death, pause and the save: menu rom prefix sv dead hearts lives stage sw
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
static void nolog(struct mLogger *l, int c, enum mLogLevel v, const char *f, va_list a) {}
static struct mLogger L = { .log = nolog }; static color_t buf[240 * 160]; static struct mCore *c; static const char *pre; static int shot;
static void fr(int n, int k) { c->setKeys(c, k); while (n--) c->runFrame(c); }
static int W(int a) { return (int)c->busRead32(c, a); }
static void snap(void) { char f[300]; sprintf(f, "%s%02d.ppm", pre, shot++); FILE *o = fopen(f, "wb"); fprintf(o, "P6 240 160 255\n"); for (int i = 0; i < 240 * 160; i++) { color_t p = buf[i]; fputc(p & 255, o); fputc(p >> 8 & 255, o); fputc(p >> 16 & 255, o); } fclose(o); }
static void tap(int k, int w) { fr(4, k); fr(w, 0); }
int main(int n, char **v) {
    int A[8]; for (int i = 3; i < n; i++) A[i - 3] = strtol(v[i], 0, 16); enum { SV, DEAD, HEARTS, LIVES, STAGE }; pre = v[2]; char sf[300]; sprintf(sf, "%s.sav", pre); remove(sf);
    mLogSetDefaultLogger(&L);
    for (int run = 0; run < 2; run++) {
        c = mCoreFind(v[1]); c->init(c); mCoreInitConfig(c, 0); c->setVideoBuffer(c, buf, 240); mCoreLoadFile(c, v[1]); c->loadSave(c, VFileOpen(sf, O_RDWR | O_CREAT)); c->reset(c);
        fr(200, 0); if (run) { printf("after restart: open %d gold %d\n", c->busRead8(c, A[SV] + 4), c->busRead8(c, A[SV] + 6)); break; }
        snap(); tap(4, 60); snap(); tap(1, 60); tap(128, 10); tap(16, 10); tap(1, 40); tap(128, 10); snap(); tap(2, 220);
        tap(8, 150); tap(8, 100); snap(); tap(1, 260); snap();                                         // the first stage
        tap(8, 30); snap(); tap(8, 30); fr(20, 16); snap();
        for (int life = 0; life < 5; life++) { c->busWrite32(c, A[HEARTS], 1); c->busWrite32(c, A[DEAD], life & 1 ? 2 : 1); fr(24, 0); if (!life) snap(); fr(56, 0); if (!life) snap(); fr(36, 0); if (!life) snap(); fr(300, 0); printf("lives %d stage %d\n", W(A[LIVES]), W(A[STAGE])); }
        snap(); tap(1, 200); snap();
        c->busWrite8(c, A[SV] + 4, 3); c->busWrite8(c, A[SV] + 6, 5); tap(16, 60); tap(1, 260); c->busWrite32(c, A[DEAD] + 0, 0); snap();
        int won = strtol(v[8], 0, 16); c->busWrite32(c, won, 1); fr(500, 0); snap(); printf("before: open %d\n", c->busRead8(c, A[SV] + 4)); c->unloadROM(c);
    }
    return 0;
}
