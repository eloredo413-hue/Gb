#pragma once
#include <gba.h>
#include "game.h"
#define HF 0x1000
#define VF 0x2000
#define BEHIND 2                                                      // behind the layer of things on the map
#define MIDDLE 4                                                      // in front of it, but under the plates
#define GLASS 1                                                       // seen through
extern int iris, irisx, irisy, on; extern u16 pal[512]; extern int obase;
void bright(int lv); void fade_in(void); void fade_out(void); void blank(void); void show(void);
void loadcat(int f); void loadbig(int f); int loadgroup(int g); void loadfont(void);
void spr(int g, int f, int x, int y, int fl, int prio); void catspr(int x, int y, int fl, int prio); void bigspr(int x, int y);
void otext(int x, int y, const char *s); void onum(int x, int y, int v, int n); int slen(const char *s); void mid(int y, const char *s); int code(char c);
void hide(void); void scenery(int th, int withground); void lines(int x, int y, int th);
void copy32(void *d, const void *s, int bytes); void pics(const u8 *p, const u16 *c); void play(void); int playstage(void);
extern vu32 vbl; extern const u16 *hline; extern u16 *hdest; extern u16 hbuf[2][162]; extern u16 skyt[176]; extern int skyon, skyv;
