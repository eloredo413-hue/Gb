// The lower screen, the counters over the picture, painted skies, fades, saves. Places are the DS's dots (256 x 192 below, 320 x 192 above, wider now); everything is drawn sharp at the size of the 3DS.
#pragma once
#include "eng.h"
void ui_init(void);
void ui_panel(const char *name);                                      // a painted panel; what ui_clear brings back
void ui_hold(int y, int h); void ui_show(void);
void ui_clear(int x, int y, int w, int h);
int ui_text(int x, int y, const char *s, int size, u32 col);          // size 1 or 2; col 0: white. returns the end
void ui_ink(int x, int y, const char *s, u32 col);                    // letters without a line, for pale cards
void ui_card(int x, int y, int w, int h, u32 col);
int ui_width(const char *s, int size);
void ui_center(int x, int y, const char *s, int size, u32 col);
void ui_num(int x, int y, int n, int digits, int size, u32 col);
void ui_rect(int x, int y, int w, int h, u32 col);
void ui_icon(int n, int x, int y, int size, u32 col);                 // col 0: as it is
void hud_begin(void); void hud_icon(int n, int x, int y); void hud_text(int x, int y, const char *s, int pal); void hud_end(void);
void hud_at(int k);                                                   // 0: the left edge, 1: the middle, 2: the right edge of the wide screen
void hud_word(int x, int y, const char *s, int size, u32 col, int t);      // x: its middle; size Q4; the letters hop one after the other (t: time, below 0: they stand still)
void hud_pic(int tex, int x, int y, int w, int h);
void sub_icon(int n, int x, int y);
extern int ui_wait;                                                   // 1: a fade leaves the lower screen alone, for words while something loads
void fade(int v);                                                     // -16 black .. 0 .. 16 white
void save_init(const char *file); int sv_load(void *p, int n); void sv_save(const void *p, int n);
