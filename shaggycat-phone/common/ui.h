// What lies over the picture: counters, words, cards, buttons one touches, the painted pad, fades; and the saves. Places are dots: the screen is 192 high and ui_w wide. All of it is said anew for every picture.
#pragma once
#include "eng.h"
void ui_init(void);
void hud_begin(void);
enum { LEFT, MID, RIGHT_ };
float hud_width(const char *s, float z);                              // z: height of the capitals in dots
float hud_text(float x, float y, const char *s, float z, u32 col, int at);      // at: what of the words x says. returns their end
void hud_ink(float x, float y, const char *s, float z, u32 col, int at);        // without a line round the letters, for pale cards
void hud_word(float x, float y, const char *s, float z, u32 col, int t);        // x: its middle; the letters hop one after the other (t: time)
void hud_icon(int n, float x, float y, float size, u32 col);          // x, y: its middle. col 0: as it is
void hud_card(float x, float y, float w, float h, u32 col); void hud_plate(float x, float y, float w, float h, float r, u32 rgb, int al);
void hud_pic(int tex, float x, float y, float w, float h, int al);
int hud_button(float x, float y, float w, float h, const char *s, float z, int on, u32 col);      // on: chosen with the pad. 1: touched
void hud_turned(int tex, float x, float y, float w, float h, float a, float s0, float t0, float s1, float t1, u32 rgba);      // x, y: its middle; a: turned, radians
extern int ui_ctrl;                                                   // which painted buttons there are: 0 none, 1 in a stage, 2 title and map, 3 in a course of the 3D game: a stick, jump, paw, bang; everywhere else a thumb turns the lens
extern int ui_run;                                                    // the thumb lies far out on the pad: he runs
extern float ui_l, ui_r;                                              // where nothing covers the screen: between them all that matters is placed
extern float ui_dx, ui_dy; extern int ui_tap;                         // how far the thumb pushed the lens since the last picture, in dots; a short tap there
void hud_sign(int k, float x, float y, float r, u32 col, int al);     // one of the signs on the buttons; x, y: its middle
void fade(int v);                                                     // -16 black .. 0 .. 16 white
void save_init(const char *file); int sv_load(void *p, int n); void sv_save(const void *p, int n);
