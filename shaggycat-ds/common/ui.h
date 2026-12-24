// The lower screen (one 16-bit picture), counters over the 3D picture, painted backgrounds, fades, saves. Used by both games.
#pragma once
#include "eng.h"
extern u16 *sub;                                                      // the lower screen, 256 x 192
void ui_init(const u16 *icop, const void *icot, int nico, const char *font, const u8 *bits);
void ui_panel(const void *lz);                                        // palette + dots; becomes the background that ui_clear brings back
void ui_hold(int y, int h); void ui_show(void);
void ui_photo(const void *lz);
void ui_clear(int x, int y, int w, int h);
int ui_text(int x, int y, const char *s, int size, u32 col);          // size 1 or 2; col 0: white. returns the end
void ui_ink(int x, int y, const char *s, u32 col);                       // small letters without a line, for pale cards
void ui_card(int x, int y, int w, int h, u32 col);                    // a rounded card with a white rim
int ui_width(const char *s, int size);
void ui_center(int x, int y, const char *s, int size, u32 col);
void ui_num(int x, int y, int n, int digits, int size, u32 col);
void ui_pic(const u16 *p, int w, int h, int x, int y);                // bit 15: solid
void ui_rect(int x, int y, int w, int h, u32 col);
// counters over the 3D picture: small letters and icons
void hud_begin(void); void hud_icon(int n, int x, int y); void hud_text(int x, int y, const char *s, int pal); void hud_end(void);
void sub_icon(int n, int x, int y);                                    // an icon over the lower screen; also between hud_begin and hud_end
// painted backgrounds
void bg_load(const void *ft, const void *fm, const u16 *fp, const void *nt, const void *nm, const u16 *np, const u16 *sky);
// large layers, 512 x 256, each with 255 colours of its own by day and by night; behind them the sky with clouds (16 colours, tiles from 384 on) and one sun or moon
typedef struct { const void *t, *m; const u16 *p; int wide; } Layer;
void bg_layers(const Layer *far, const Layer *near, int night); void bg_dusk(const Layer *l, int k); void bg_over(const void *t, const void *m, const u16 *p, const u16 *sky); void bg_pan(int fx, int fy, int nx, int ny, int sx, int sy);
void bg_orb(const void *t, const u16 *p, int x, int y);                // t 0: none
void bg_move(int fx, int fy, int nx, int ny); void bg_sky(const u16 *sky); void bg_off(void);
void fade(int v);                                                      // -16 black .. 0 .. 16 white, at the next picture
void save_init(const char *file); int sv_load(void *p, int n); void sv_save(const void *p, int n);
char *itoa_(int n, char *b);
