// What a computer has and a phone has not: a mouse, a keyboard, a graphics level that the player picks
#pragma once
int p_mouse(float *x, float *y);                 // where the arrow is, in parts of the picture. 0: it is not shown
void p_look(float *dx, float *dy);               // how far the mouse was pushed since the last time while the game has it, in parts of the height
int p_click(void);                               // the middle button was pressed
void p_window(void);                             // full screen or a window
extern int desk_pad, e_glevel;                   // desk_pad: a gamepad was used last. e_glevel: 0 fastest .. 3 most beautiful
void e_graphics(int level, int byhand);          // sets it; by hand: it stays like that
const char *e_gname(void);
void hud_note(const char *s);                    // a short word at the bottom of the picture
void hud_keys(float y);                          // which key does what
const char *keyed(const char *s);                // a hint that speaks of thumbs and painted buttons, in the words of a keyboard or a gamepad
int p_number(void);                              // debug mode: 1, 2 or 3 was pressed. On a gamepad: LB held with X, Y or B
int desk_menu(float y, int leave);               // the small buttons of the computer: keys, graphics, full screen, quit. 1: whatever was clicked was meant for them
extern int desk_card; int shut_(void);           // 1: the list of keys is open. shut_: closes it, 0 if it was not open
void e_warm(void);                               // gets every shader ready before the game begins
extern const char *const desk_web;               // not 0: it runs in a browser
