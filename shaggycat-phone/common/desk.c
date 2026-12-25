// Keyboard, mouse and gamepad of a computer, for plat_win.c and plat_web.c. Keys have the numbers that Windows gives them; browsers use the same
#include "plat.h"
#include "desk.h"
#include <string.h>
#include <math.h>
#include <stdio.h>
extern int ui_ctrl;      // 0 a menu or a scene, 1 New Shaggy Cat is played, 2 title or map, 3 Shaggy Cat 3D is played
int desk_pad; static unsigned char kd[256], ko[256]; static float mox, moy, mrx, mry, pax[4]; static int mob, moo, moid = 500, moshown, mocap, wantwin; static unsigned padb, pado; static int numb; extern int dbg_on;
enum { VA = 1, VB = 2, VSEL = 4, VSTART = 8, VRIGHT = 16, VLEFT = 32, VUP = 64, VDOWN = 128, VR = 256, VL = 512, VX = 1024, VY = 2048, VBACK = 4096 };
static void desk_key(int k, int dn) {
    if (k < 1 || k > 255) return; if (dn && !kd[k]) { ko[k] = 1; desk_pad = 0; if (k == 122) wantwin = 1; if (k == 113) { e_graphics((e_glevel + 3) % 4, 1); char b[40]; snprintf(b, sizeof b, "GRAPHICS: %s", e_gname()); hud_note(b); } if (k == 112 && ui_ctrl != 1 && ui_ctrl != 3) desk_card ^= 1; } kd[k] = dn;
}
static void desk_drop(void) { memset(kd, 0, sizeof kd); memset(ko, 0, sizeof ko); mob = moo = 0; padb = pado = 0; mrx = mry = 0; memset(pax, 0, sizeof pax); }      // the window lost the keyboard
static void desk_button(int b, int dn) { if (dn) mob |= 1 << b, moo |= 1 << b, moid += !b, desk_pad = 0; else mob &= ~(1 << b); }      // 0 left, 1 right, 2 middle
static void desk_move(float x, float y) { if (fabsf(x - mox) + fabsf(y - moy) > .002f) moshown = 180; mox = x; moy = y; }
static void desk_push(float dx, float dy) { mrx += dx; mry += dy; if (fabsf(dx) + fabsf(dy) > .001f) desk_pad = 0; }
static void desk_pads(unsigned b, float x, float y, float cx, float cy) { pado |= b & ~padb; padb = b; if (b || fabsf(x) + fabsf(y) + fabsf(cx) + fabsf(cy) > .5f) desk_pad = 1; pax[0] = x; pax[1] = y; pax[2] = cx; pax[3] = cy; }
static int desk_holds(void) { return ui_ctrl == 3; }      // the game turns its lens with the mouse now: no arrow
static int K_(int k) { return kd[k] | ko[k]; }
int p_number(void) { int n = numb; numb = 0; return n; }
unsigned p_keys(void) {
    unsigned k = 0; numb = 0; if (dbg_on) { for (int i = 0; i < 3; i++) if (ko['1' + i] || ko[97 + i]) numb = i + 1; if (padb & VL) { if (pado & VX) numb = 1; if (pado & VY) numb = 2; if (pado & VB) numb = 3; padb &= ~(VX | VY | VB); pado &= ~(VX | VY | VB); } } int play = ui_ctrl == 1 || ui_ctrl == 3, m = play ? mob | moo : 0;
    if (K_(38) || K_('W')) k |= VUP; if (K_(40) || K_('S')) k |= VDOWN; if (K_(37) || K_('A')) k |= VLEFT; if (K_(39) || K_('D')) k |= VRIGHT; if (K_(27)) k |= VBACK;
    int jump = K_(32) || K_('Z'), paw = K_('X') || K_('J') || K_('F'), low = K_(16) || K_('K') || K_('C');
#ifndef __EMSCRIPTEN__
    low |= K_(17);      // in a browser Ctrl and W together close the page
#endif
    if (ui_ctrl == 3) { if (jump) k |= VB; if (paw || m & 1) k |= VA; if (low || m & 2) k |= VR; if (K_(9) || K_('M')) k |= VSEL; if (K_(13) || K_('P')) k |= VSTART; if (m & 4 || K_('R')) k |= VL; }
    else if (ui_ctrl == 1) { if (jump) k |= VA; if (paw) k |= VB; if (K_(16) || K_('K') || K_('C')) k |= VY; if (K_(9)) k |= VSEL; if (K_(13) || K_('P')) k |= VSTART; }
    else { if (jump || K_(13)) k |= VA; if (K_('X') || K_(8)) k |= VB; if (K_(9)) k |= VSEL; }
    unsigned p = padb | pado; if (!play && p & VSTART) p = (p & ~VSTART) | VA; k |= p; if (ui_ctrl == 3) { unsigned a = p & (VA | VB | VX | VY); k &= ~a | (jump ? VB : 0) | (paw || m & 1 ? VA : 0); if (a & VA) k |= VB; if (a & (VX | VY)) k |= VA; if (a & VB) k |= VR; }      // on the pad the lowest button jumps in every game
    memset(ko, 0, sizeof ko); pado = 0; moo &= 1; if (play) moo = 0;
#ifdef OLDKEYS      /* tests */
    k |= OLDKEYS;
#endif
    return k;
}
void p_axis(float *x, float *y, float *a, float *b) { *x = pax[0]; *y = pax[1]; *a = pax[2]; *b = pax[3]; if (ui_ctrl == 3) *a += !!K_('E') - !!K_('Q'); }
int p_mouse(float *x, float *y) { if (mocap) return 0; *x = mox; *y = moy; return 1; }
void p_look(float *dx, float *dy) { *dx = mocap ? mrx : 0; *dy = mocap ? mry : 0; mrx = mry = 0; }
int p_finger(int i, int *id, float *x, float *y) {
#ifdef OLDFING      /* tests */
    if (OLDFING) return 1;
#endif
    if (i || mocap || !((mob | moo) & 1)) return 0; moo &= ~1; *id = moid; *x = mox; *y = moy; return 1; }
void p_inset(float *l, float *r) { *l = *r = 0; }
// ---- hints. What was written for a phone is said in the words of a keyboard and a mouse, or of a gamepad
const char *keyed(const char *s) {
    static const char *const T[][3] = {
        { "SLIDE YOUR THUMB FAR OUT TO RUN.", "HOLD SHIFT TO RUN.", "HOLD X TO RUN." }, { "TOUCH THE BUBBLE: YOUR SPARE ITEM DROPS.", "PRESS TAB: YOUR SPARE ITEM DROPS.", "PRESS LB: YOUR SPARE ITEM DROPS." }, { "THE PAW BUTTON DOES IT.", "SHIFT DOES IT.", "X DOES IT." }, { "STAND ON ONE AND PULL DOWN.", "STAND ON ONE AND PRESS DOWN.", 0 },
        { "PUSH THE PICTURE WITH YOUR THUMB TO LOOK AROUND. A SHORT TAP: LOOK AHEAD.", "MOVE THE MOUSE TO LOOK AROUND. ITS MIDDLE BUTTON: LOOK AHEAD.", "THE RIGHT STICK LOOKS AROUND. LB: LOOK AHEAD." },
        { "TAP THE BIG RED BUTTON TO JUMP.", "PRESS SPACE TO JUMP.", "PRESS A TO JUMP." }, { "THE PAW SWIPES. RUN AND USE IT: A DIVE!", "CLICK TO SWIPE. RUN AND CLICK: A DIVE!", "X SWIPES. RUN AND USE IT: A DIVE!" }, { "RUN AND USE THE PAW: A DIVE.", "RUN AND CLICK: A DIVE.", "RUN AND PRESS X: A DIVE." },
        { "THE PAW DIVES, A JUMP BRINGS", "A CLICK DIVES, SPACE BRINGS", "X DIVES, A BRINGS" }, { "PAW: DIVE DOWN", "CLICK: DIVE DOWN", "X: DIVE DOWN" }, { "JUMP: UP AND OUT", "SPACE: UP AND OUT", "A: UP AND OUT" }, { "BLUE: SINK", "SHIFT: SINK", "B: SINK" },
        { "HOLD THE BLUE BUTTON", "HOLD SHIFT", "HOLD B" }, { "THE BLUE BUTTON IN THE AIR", "SHIFT IN THE AIR", "B IN THE AIR" }, { "BLUE BUTTON IN THE AIR", "SHIFT IN THE AIR", "B IN THE AIR" }, { "HOLD BLUE", "HOLD SHIFT", "HOLD B" },
        { "BLUE, THEN JUMP", "SHIFT, THEN JUMP", "B, THEN JUMP" }, { "RUN, BLUE + JUMP", "RUN, SHIFT + JUMP", "RUN, B + JUMP" }, { "RUN, PAW", "RUN, CLICK", "RUN, X" }, { "IN THE AIR: BLUE", "IN THE AIR: SHIFT", "IN THE AIR: B" }, { "PAW: DIVE   JUMP: UP", "CLICK: DIVE   SPACE: UP", "X: DIVE   A: UP" }, { "STEER WITH THE STICK", "STEER WITH THE KEYS", 0 } };
    static char out[8][240]; static int at; if (!strpbrk(s, "BPTS")) return s; char *o = out[at = (at + 1) & 7]; int n = 0; while (*s && n < 200) { int hit = 0; for (unsigned i = 0; i < sizeof T / sizeof *T; i++) { size_t l = strlen(T[i][0]); if (strncmp(s, T[i][0], l)) continue; const char *w = T[i][1 + !!desk_pad]; if (w) { n += snprintf(o + n, 240 - n, "%s", w); s += l; hit = 1; } break; } if (!hit) o[n++] = *s++; } o[n] = 0; return o;
}
