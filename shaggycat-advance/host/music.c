// music rom out.raw row number seconds: plays a tune (row 0) or an effect (row 1) from the options page and records it (stereo, 16 bit, 32768 Hz)
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <mgba/core/blip_buf.h>
#include <stdio.h>
#include <stdlib.h>
static void nolog(struct mLogger *l, int c, enum mLogLevel v, const char *f, va_list a) {}
static struct mLogger L = { .log = nolog }; static color_t buf[240 * 160]; static struct mCore *c; static FILE *o; static int rec;
static void fr(int n, int k) { c->setKeys(c, k); while (n--) { c->runFrame(c); static short s[8192]; blip_t *l = c->getAudioChannel(c, 0), *r = c->getAudioChannel(c, 1); int a = blip_samples_avail(l); if (a > 4096) a = 4096; blip_read_samples(l, s, a, 1); blip_read_samples(r, s + 1, a, 1); if (rec) fwrite(s, 4, a, o); } }
int main(int n, char **v) {
    mLogSetDefaultLogger(&L); c = mCoreFind(v[1]); c->init(c); mCoreInitConfig(c, 0); c->setVideoBuffer(c, buf, 240); mCoreLoadFile(c, v[1]); c->setAudioBufferSize(c, 4096); c->reset(c); o = fopen(v[2], "wb");
    blip_set_rates(c->getAudioChannel(c, 0), c->frequency(c), 32768); blip_set_rates(c->getAudioChannel(c, 1), c->frequency(c), 32768);
    fr(200, 0); fr(4, 4); fr(90, 0); if (atoi(v[3])) { fr(4, 128); fr(6, 0); } for (int i = atoi(v[4]); i--;) { fr(4, 16); fr(4, 0); } rec = 1; fr(4, 1); fr(atoi(v[5]) * 60, 0); fclose(o); return 0;
}
