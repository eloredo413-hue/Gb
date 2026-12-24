// What the engine needs from the machine it runs on: plat_android.c on phones, plat_pc.c for tests.
#pragma once
void *p_asset(const char *name, int *size);              // the whole file, or 0; the caller frees it
int p_ready(int *w, int *h);                             // waits until there is a surface to draw on (the game may lie in the background), and tells its size. 1: all that the graphics chip held is gone
void p_swap(void);                                       // shows the picture
int p_vbl(void);                                         // counts 60 a second
int p_finger(int i, int *id, float *x, float *y);        // the i-th finger on the glass, in parts of the screen (0..1). 0: there is none
unsigned p_keys(void);                                   // keys of a real pad or keyboard, as the DS numbers them
void p_axis(float *x, float *y, float *cx, float *cy);   // its sticks
const char *p_dir(void);                                 // where saves live
void p_buzz(int ms);                                     // a short shake
void p_inset(float *l, float *r);                        // what the camera hole or the round corners take away at the sides, in parts of the width
void snd_mix(short *out, int frames);                    // sound.c, called by the machine: stereo, 44100 a second
void p_leave(void);                                      // the player wants to leave: the game goes to the background
