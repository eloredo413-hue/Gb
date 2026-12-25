#include "ui.h"
#include "plat.h"
#include "ui_gen.h"      // GLY: where every letter is: x, y, w in dots of a 1024 x 1024 sheet; letters are LH high
#include <stdio.h>
#include <math.h>
typedef struct { float x, y, w, h, z; u32 col, c2; s16 tex; u8 kind, n; float r[4], a; char s[60]; } Op; enum { O_TEXT, O_INK, O_WORD, O_ICON, O_CARD, O_PLATE, O_PIC, O_SIGN_ };
static Op op[260]; static int nop, tfont, ticon, tbtn, fadev; static u8 gi[128]; int ui_ctrl, ui_run, ui_tap; float ui_l, ui_r, ui_dx, ui_dy;
void ui_init(void) { tfont = e_tex("font.tx", 0); ticon = e_tex("icons.tx", 0); tbtn = e_tex("buttons.tx", 0); for (int i = 0; FONTSTR[i]; i++) gi[(int)FONTSTR[i]] = i + 1; hud_begin(); }
static u32 rgba(u32 c, int a) { return (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16 | (u32)a << 24; }
static u32 mixc(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) o |= ((((a >> s & 255) * (16 - k) + (b >> s & 255) * k) >> 4) & 255) << s; return o; }
static Op *put(int k, float x, float y) { static Op none; Op *o = nop < 260 ? op + nop++ : &none; memset(o, 0, sizeof *o); o->kind = k; o->x = x; o->y = y; return o; }
#ifdef DELUXE
static void note_(void);
#endif
void hud_begin(void) { nop = 0; float l, r; p_inset(&l, &r); ui_l = MAX(l * ui_w, 3); ui_r = ui_w - MAX(r * ui_w, 3);
#ifdef DELUXE
    note_();
#endif
}
#ifdef MODERN
#define GAP .075f
#define SPC .34f
#else
#define GAP .10f
#define SPC .46f
#endif
float hud_width(const char *s, float z) { float w = 0; for (int c; (c = *s & 127); s++) w += (gi[c] ? (float)GLY[gi[c] - 1].w / LH + GAP : SPC) * z; return w; }
static float from(float x, const char *s, float z, int at) { return at == LEFT ? x : x - hud_width(s, z) * (at == MID ? .5f : 1); }
float hud_text(float x, float y, const char *s, float z, u32 c, int at) { x = from(x, s, z, at); Op *o = put(O_TEXT, x, y); o->z = z; o->col = c; snprintf(o->s, sizeof o->s, "%s", s); return x + hud_width(s, z); }
void hud_ink(float x, float y, const char *s, float z, u32 c, int at) { hud_text(x, y, s, z, c, at); if (nop) op[nop - 1].kind = O_INK; }
void hud_word(float x, float y, const char *s, float z, u32 c, int t) { float w = hud_width(s, z), z0 = z; if (w > ui_w - 24) z *= (ui_w - 24) / w, y += (z0 - z) * .5f; Op *o = put(O_WORD, x, y); o->z = z; o->col = c; o->a = t; snprintf(o->s, sizeof o->s, "%s", s); }
void hud_icon(int n, float x, float y, float z, u32 c) { Op *o = put(O_ICON, x, y); o->n = n; o->z = z; o->col = c; }
void hud_card(float x, float y, float w, float h, u32 c) { Op *o = put(O_CARD, x, y); o->w = w; o->h = h; o->col = c; }
void hud_sign(int k, float x, float y, float r, u32 c, int al) { Op *o = put(O_SIGN_, x, y); o->n = k; o->z = r; o->col = rgba(c, al); }
void hud_plate(float x, float y, float w, float h, float r, u32 c, int al) { Op *o = put(O_PLATE, x, y); o->w = w; o->h = h; o->z = r; o->col = rgba(c, al); }
void hud_turned(int t, float x, float y, float w, float h, float a, float s0, float t0, float s1, float t1, u32 c) { Op *o = put(O_PIC, x, y); o->tex = t; o->w = w; o->h = h; o->a = a; o->r[0] = s0; o->r[1] = t0; o->r[2] = s1; o->r[3] = t1; o->col = c; }
void hud_pic(int t, float x, float y, float w, float h, int al) { hud_turned(t, x + w / 2, y + h / 2, w, h, 0, 0, 1, 1, 0, rgba(0xffffff, al)); }
int hud_button(float x, float y, float w, float h, const char *s, float z, int on, u32 c) { int t = 0; float sw = hud_width(s, z); if (sw > w - 9) z *= (w - 9) / sw; for (int i = 0; i < 6; i++) if (fin[i].on && fin[i].x > x && fin[i].x < x + w && fin[i].y > y && fin[i].y < y + h) t = 1; 
#ifdef DELUXE
    { float X, Y; if (!on && !t && p_mouse(&X, &Y) && X * ui_w > x && X * ui_w < x + w && Y * 192 > y && Y * 192 < y + h) c = mixc(c, 0xffffff, 6); }      // the arrow is on it
#endif
    hud_card(x, y + (t ? 1.5f : 0), w, h, on || t ? 0xf89018 : c); hud_text(x + w / 2, y + (t ? 1.5f : 0) + (h - z) / 2 - .6f, s, z, 0xffffff, MID); return tapped && tapx > x - 2 && tapx < x + w + 2 && tapy > y - 2 && tapy < y + h + 2; }
#ifdef DELUXE
// ------------------------------------------------------------------ what only a computer shows
static char note[60]; static int notet; int desk_card;
void hud_note(const char *s) { snprintf(note, sizeof note, "%s", s); notet = p_vbl() + 110; }
static void note_(void) { int k = notet - p_vbl(); if (!*note || k < 0 || k > 200) { *note = 0; return; } float w = hud_width(note, 9) + 24; hud_plate(ui_w / 2 - w / 2, 150, w, 18, 9, 0x101838, MIN(k * 12, 190)); if (k > 12) hud_text(ui_w / 2, 154.2f, note, 9, 0xffffff, MID); }
extern const char *const DESK[][3]; extern const int NDESK;
static void desk_help(void) {      // two columns: what he does, and the key for it
    float a = MIN(1.f, (ui_w - 10) / 268), w = 268 * a, x = ui_w / 2 - w / 2, st = 13.2f, h = NDESK * st + 34, y = 96 - h / 2; hud_plate(0, 0, ui_w, 192, 1, 0x101838, 120); hud_plate(x - 2, y - 2, w + 4, h + 4, 10, 0xe08828, 255); hud_plate(x, y, w, h, 8.5f, 0xfff6dc, 255); hud_ink(ui_w / 2, y + 8, desk_pad ? "GAMEPAD" : "KEYS AND MOUSE", 12, 0xb85010, MID);
    for (int i = 0; i < NDESK; i++) { float Y = y + 27 + i * st, z = 8 * a, z2 = z, q = hud_width(DESK[i][1 + desk_pad], z); if (q > w - 134 * a) z2 *= (w - 134 * a) / q; hud_ink(x + 12 * a, Y, DESK[i][0], z, 0xb85010, LEFT); hud_ink(x + 124 * a, Y + (z - z2) / 2, DESK[i][1 + desk_pad], z2, 0x283880, LEFT); }
}
int shut_(void) { int c = desk_card; desk_card = 0; return c; }
int desk_menu(float y, int leave) {
    int c = desk_card;
    char b[40]; snprintf(b, sizeof b, "GRAPHICS: %s", e_gname()); float k = leave ? MIN(1.f, (ui_w - 68) / 226) : 1, x = ui_l + 2, z = 6.4f * k; int r = 0; if (hud_button(x, y, 34 * k, 14, "KEYS", z, desk_card, 0x586890)) desk_card ^= 1, r = 1; x += 37 * k; if (hud_button(x, y, 86 * k, 14, b, z, 0, 0x586890)) e_graphics((e_glevel + 3) % 4, 1), r = 1; x += 89 * k; if (hud_button(x, y, 60 * k, 14, "FULL SCREEN", z, 0, 0x586890)) p_window(), r = 1; x += 63 * k; if (leave && !desk_web && hud_button(x, y, 34 * k, 14, "QUIT", z, 0, 0x586890)) p_leave(), r = 1; if (c && tapped) desk_card = 0; if (desk_card) desk_help(); return r || c;
}
#endif
// ------------------------------------------------------------------ drawing
static float letters(float x, float y, const char *s, float z, u32 c, int line) {      // line: with the dark line round them
    for (int k; (k = *s & 127); s++) { if (!gi[k]) { x += SPC * z; continue; } const typeof(GLY[0]) *g = GLY + gi[k] - 1; float q = z / LH, gx = g->x - 13, gy = g->y - 13 + (line ? 512 : 0), gw = g->w + 26, gh = LH + 26; e_flat(x - 13 * q, y - 13 * q, gw * q, gh * q, gx / 1024, 1 - gy / 1024, (gx + gw) / 1024, 1 - (gy + gh) / 1024, tfont, c); x += (g->w / (float)LH + GAP) * z; } return x;
}
static void round_(float x, float y, float w, float h, float r, u32 a, u32 b) {      // a rectangle with round corners, from colour a above to b below. the corners are a disc on the sheet of letters
    r = MIN(r, MIN(w, h) / 2); float u = DISC_X / 1024.f, v = 1 - DISC_Y / 1024.f, k = DISC_R / 1024.f; e_flat(x, y, r, r, u - k, v + k, u, v, tfont, a); e_flat(x + w - r, y, r, r, u, v + k, u + k, v, tfont, a); e_flat(x, y + h - r, r, r, u - k, v, u, v - k, tfont, b); e_flat(x + w - r, y + h - r, r, r, u, v, u + k, v - k, tfont, b);
    e_flat(x + r, y, w - 2 * r, r, u, v, u, v, tfont, a); e_flat(x + r, y + h - r, w - 2 * r, r, u, v, u, v, tfont, b); e_flat2(x, y + r, w, h - 2 * r, u, v, u, v, tfont, a, b);
}
static void turned(const Op *o) { float c = cosf(o->a), s = sinf(o->a), w = o->w / 2, h = o->h / 2, p[8]; static const signed char Q[4][2] = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } }; for (int i = 0; i < 4; i++) { float X = Q[i][0] * w, Y = Q[i][1] * h; p[i * 2] = o->x + X * c - Y * s; p[i * 2 + 1] = o->y + X * s + Y * c; } e_flat4(p, o->r[0], o->r[1], o->r[2], o->r[3], o->tex, o->col); }
static void btn_(int k, float x, float y, float r, u32 c) { float u = (k % 4) / 4.f, v = 1 - (k / 4) / 4.f; e_flat(x - r, y - r, 2 * r, 2 * r, u + .002f, v - .002f, u + .248f, v - .248f, tbtn, c); }
static void drawop(const Op *o) {
#ifdef SHOWN      /* for the picture on the page of the browser version: the logo, no buttons */
    if (getenv("ONLYPIC") && o->kind != O_PIC) return;
#endif
    switch (o->kind) {
        case O_TEXT: letters(o->x, o->y, o->s, o->z, rgba(o->col, 255), 1); break; case O_INK: letters(o->x, o->y, o->s, o->z, rgba(o->col, 255), 0); break;
        case O_WORD: { float x = from(o->x, o->s, o->z, MID); char b[2] = { 0 }; int i = 0; for (const char *s = o->s; *s; s++, i++) { b[0] = *s & 127; float p = o->a < 0 ? 0 : sinf((o->a - i * 5) * .11f), y = o->y - (p > .3f ? (p - .3f) * .56f * o->z : 0); x = letters(x, y, b, o->z, rgba(o->col, 255), 1); } break; }
        case O_ICON: { float u = (o->n % 4) / 4.f, v = 1 - (o->n / 4) / 4.f, z = o->z; e_flat(o->x - z / 2, o->y - z / 2, z, z, u + .002f, v - .002f, u + .248f, v - .248f, ticon, o->col ? rgba(o->col, 255) : ~0u); break; }
#ifdef MODERN
        case O_CARD: { u32 c = o->col; float x = o->x, y = o->y, w = o->w, h = o->h, r = MIN(h * .5f, 9); int hot = c == 0xf89018; round_(x - 1, y - .2f, w + 2, h + 2.4f, r + 1, rgba(0x000000, 34), rgba(0x000000, 60)); round_(x, y, w, h, r, rgba(0xffffff, hot ? 235 : 120), rgba(0xffffff, hot ? 150 : 46));      // dark glass with a bright rim; what is chosen glows
            if (hot) round_(x + .6f, y + .6f, w - 1.2f, h - 1.2f, r - .6f, rgba(0xffb640, 255), rgba(0xe87410, 255)); else round_(x + .6f, y + .6f, w - 1.2f, h - 1.2f, r - .6f, rgba(mixc(c, 0x141c2c, 9), 214), rgba(mixc(c, 0x0a0f1a, 13), 226)); break; }
#else
        case O_CARD: { u32 c = o->col; float x = o->x, y = o->y, w = o->w, h = o->h, r = MIN(h * .36f, 11); round_(x, y + 2.2f, w, h, r, rgba(0x101030, 90), rgba(0x101030, 90)); round_(x, y, w, h, r, ~0u, rgba(0xdce6ff, 255)); round_(x + 1.4f, y + 1.4f, w - 2.8f, h - 2.8f, r - 1.4f, rgba(mixc(c, 0, 5), 255), rgba(mixc(c, 0, 6), 255)); round_(x + 1.9f, y + 1.9f, w - 3.8f, h - 4.4f, r - 1.9f, rgba(mixc(c, 0xffffff, 6), 255), rgba(c, 255)); round_(x + 3.4f, y + 2.8f, w - 6.8f, MIN(h * .38f, 12), r - 3, rgba(0xffffff, 96), rgba(0xffffff, 14)); break; }
#endif
        case O_PLATE: round_(o->x, o->y, o->w, o->h, o->z, o->col, o->col); break; case O_PIC: turned(o); break; case O_SIGN_: btn_(o->n, o->x, o->y, o->z, o->col); break;
    }
}
// ------------------------------------------------------------------ the painted pad. a thumb slides over it; far out he runs. the buttons on the right take whatever comes down near them
static float pcx, pcy, acx, acy, bcx, bcy; static u32 lit; static float dirx, diry;
static void places(void) { float l, r; p_inset(&l, &r); l *= ui_w; r *= ui_w; pcx = l + 47; pcy = 144; acx = ui_w - r - 32; acy = 138; bcx = acx - 46; bcy = 160; }
#define PAD_R 34
#define A_R 23
#define B_R 20
static void btn(int k, float x, float y, float r, u32 c, int al) { btn_(k, x, y, r, rgba(c, al)); }
// the 3D game: a stick on the left that starts wherever the thumb comes down, three buttons on the right; between and above them a thumb turns the lens
typedef struct { float x, y, r; u32 key, col; int sign; } B3; static B3 b3[3]; static float sx0, sy0; static int stick_;
static void places3(void) { places(); float R = acx + 32; b3[0] = (B3){ R - 31, 148, 25, DK_B, 0xf04848, 2 }; b3[1] = (B3){ R - 80, 161, 19, DK_A, 0x30c850, 3 }; b3[2] = (B3){ R - 66, 119, 16.5f, DK_R, 0x3c78f0, 8 }; }
static void pad3(void) {
#ifdef MODERN
#define TINT(c) mixc(c, 0xffffff, 9)
#define PADC 0xf0f6ff
#define PADA(a) ((a) * 3 / 2)
#else
#define TINT(c) (c)
#define PADC 0x203060
#define PADA(a) (a)
#endif
    places3(); float x = stick_ ? sx0 : pcx, y = stick_ ? sy0 : pcy; btn(0, x, y, PAD_R, PADC, PADA(stick_ ? 120 : 85)); btn(5, x + dirx * 26, y - diry * 26, 16, stick_ ? 0xffe8b0 : 0xffffff, stick_ ? 215 : 130);
    for (int i = 0; i < 3; i++) { B3 *b = b3 + i; int on = !!(lit & b->key); btn(0, b->x, b->y, b->r + on, on ? b->col : TINT(b->col), on ? 235 : PADA(160)); btn(b->sign, b->x, b->y, b->r * .66f, 0xffffff, on ? 255 : 215); }
}
static void touch3(float *px, float *py) {
    places3(); stick_ = 0; static struct { int id, what; float x, y, far; int t; } h[6]; ui_dx = ui_dy = 0; ui_tap = 0;      // what: 1 the stick, 2 a button, 3 the lens
    for (int k = 0; k < 6; k++) if (h[k].what) { int on = 0; for (int i = 0; i < 6; i++) if (fin[i].on && fin[i].id == h[k].id) on = 1; if (!on) { if (h[k].what == 3 && h[k].t < 14 && h[k].far < 5) ui_tap = 1; h[k].what = 0; } }
    for (int i = 0; i < 6; i++) { Finger *f = fin + i; if (!f->on) continue; int k = -1; for (int j = 0; j < 6; j++) if (h[j].what && h[j].id == f->id) k = j;
        if (k < 0) { if (f->t || f->y0 < 26) continue; for (int j = 0; j < 6; j++) if (!h[j].what) k = j; if (k < 0) continue; h[k].id = f->id; h[k].x = f->x; h[k].y = f->y; h[k].far = 0; h[k].t = 0; int w = 3, taken = 0; for (int j = 0; j < 6; j++) taken |= h[j].what == 1; for (int j = 0; j < 3; j++) if (hypotf(f->x - b3[j].x, f->y - b3[j].y) < b3[j].r + 8) w = 2; if (w == 3 && !taken && f->x < ui_w * .42f && f->y > 72) w = 1, sx0 = f->x, sy0 = f->y; h[k].what = w; if (w == 2) p_buzz(8); }
        h[k].t++;
        if (h[k].what == 1) { float x = f->x - sx0, y = f->y - sy0, d = hypotf(x, y), m = 26; if (d > m + 12) sx0 += x / d * (d - m - 12), sy0 += y / d * (d - m - 12), x = f->x - sx0, y = f->y - sy0, d = m + 12; stick_ = 1; if (d < 3) continue; float q = MIN(1, (d - 2) / (m - 4)); dirx = x / d * q; diry = -y / d * q; }
        else if (h[k].what == 2) { int best = -1; float bd = 99; for (int j = 0; j < 3; j++) { float d = hypotf(f->x - b3[j].x, f->y - b3[j].y) - b3[j].r; if (d < 14 && d < bd) bd = d, best = j; } for (int j = 0; j < 3; j++) if (j == best || (hypotf(f->x - b3[j].x, f->y - b3[j].y) < b3[j].r + 3) || (b3[j].key == DK_R && hypotf(f->x0 - b3[2].x, f->y0 - b3[2].y) < b3[2].r + 6)) lit |= b3[j].key; }      // who starts on the bang and slides on to the jump holds both: the high backflip, the long jump
        else { float dx = f->x - h[k].x, dy = f->y - h[k].y; h[k].x = f->x; h[k].y = f->y; h[k].far += fabsf(dx) + fabsf(dy); ui_dx += dx; ui_dy += dy; }
    }
    if (dirx || diry) *px = dirx, *py = diry;
}
static void pad(void) {
    if (!ui_ctrl || pad_real) return; if (ui_ctrl == 3) { pad3(); return; } places(); int al = 150; btn(0, pcx, pcy, PAD_R + 6, PADC, PADA(105)); static const u32 K[4] = { DK_UP, DK_RIGHT, DK_DOWN, DK_LEFT };
    for (int i = 0; i < 4; i++) { float a = i * 1.5708f, x = pcx + sinf(a) * 22, y = pcy - cosf(a) * 22, p[8], s = 13; static const signed char Q[4][2] = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } }; int on = !!(lit & K[i]); for (int j = 0; j < 4; j++) { float X = Q[j][0] * s, Y = Q[j][1] * s; p[j * 2] = x + X * cosf(a) - Y * sinf(a); p[j * 2 + 1] = y + X * sinf(a) + Y * cosf(a); } e_flat4(p, .252f, .998f, .498f, .752f, tbtn, rgba(on ? 0xffe070 : 0xffffff, on ? 240 : al)); }
    if (dirx || diry) btn(1 + 4, pcx + dirx * 21, pcy - diry * 21, 13, ui_run && ui_ctrl == 1 ? 0xffb030 : 0xffffff, 120);
    int a = !!(lit & DK_A), b = !!(lit & (DK_B | DK_Y)); btn(0, acx, acy, A_R + (a ? 1 : 0), a ? 0x30c850 : TINT(0x30c850), a ? 235 : PADA(150)); btn(ui_ctrl == 1 ? 2 : 6, acx, acy, 15, 0xffffff, a ? 255 : 215); btn(0, bcx, bcy, B_R + (b ? 1 : 0), b ? 0xf04848 : TINT(0xf04848), b ? 235 : PADA(150)); btn(ui_ctrl == 1 ? 3 : 7, bcx, bcy, 13, 0xffffff, b ? 255 : 215);
}
void u_touch(u32 *keys, float *px, float *py) {
    lit = 0; dirx = diry = 0; ui_run = 0; ui_dx = ui_dy = 0; ui_tap = 0; if (!ui_ctrl) { return; } if (ui_ctrl == 3) { if (!pad_real) touch3(px, py), *keys |= lit; return; } places(); static int own[2] = { -1, -1 }; for (int k = 0; k < 2; k++) { int on = 0; for (int i = 0; i < 6; i++) if (fin[i].on && fin[i].id == own[k]) on = 1; if (!on) own[k] = -1; }
    if (pad_real) return;
    for (int i = 0; i < 6; i++) { Finger *f = fin + i; if (!f->on) continue; float x = f->x - pcx, y = f->y - pcy;
        if (own[0] < 0 && !f->t && x < 56 && y > -56) own[0] = f->id;      // whatever finger came down on the left keeps the pad, wherever it slides
        if (f->id == own[0]) { float d = sqrtf(x * x + y * y), m = PAD_R; if (d < 6) continue; dirx = x / MAX(d, m) * MIN(1, d / 12); diry = -y / MAX(d, m) * MIN(1, d / 12); if (d < 12) continue; float ax = fabsf(x), ay = fabsf(y); u32 k = 0; if (ax > ay * .55f) k |= x > 0 ? DK_RIGHT : DK_LEFT; if (ay > ax * (ui_ctrl == 1 ? 1.1f : 1)) k |= y > 0 ? DK_DOWN : DK_UP; if (ui_ctrl != 1 && ax > ay) k &= ~(DK_UP | DK_DOWN); else if (ui_ctrl != 1) k &= ~(DK_LEFT | DK_RIGHT); if (ui_ctrl == 1 && ax > 25) ui_run = 1; lit |= k; continue; }
        if (f->x0 < ui_w * .5f || f->y0 < 84) continue; float a = hypotf(f->x - acx, f->y - acy), b = hypotf(f->x - bcx, f->y - bcy); int nb = 0; if (a < 44 && a - A_R <= b - B_R) nb = DK_A; else if (b < 40) nb = DK_B; if (a < A_R + 9 && b < B_R + 9) nb = DK_A | DK_B; lit |= nb; if (!f->t && nb) p_buzz(8); }
    *keys |= lit; (void)px; (void)py;
}
void fade(int v) { fadev = v; }
#ifdef BOXCHECK      // for tests: says which text leaves its box or the screen, is cut off, or lies on another one
static void says(const char *k, const Op *o, float x0, float x1, float y0, float y1, const Op *b) { static char seen[900][80]; static int n; char t[80]; snprintf(t, sizeof t, "%s %d %s", k, (int)ui_w, o->s); for (int i = 0; i < n; i++) if (!strcmp(seen[i], t)) return; if (n < 900) strcpy(seen[n++], t); fprintf(stderr, "BOX %-6s w%3d %5.1f..%5.1f %5.1f..%5.1f z%4.1f \"%s\"", k, (int)ui_w, x0, x1, y0, y1, o->z, o->s); if (b) fprintf(stderr, "  in %5.1f..%5.1f %5.1f..%5.1f %s", b->x, b->x + b->w, b->y, b->y + b->h, b->s); fprintf(stderr, "\n"); }
static int span(const Op *o, float *q) { if (o->kind > O_WORD) return 0; q[1] = hud_width(o->s, o->z) - GAP * o->z; q[0] = o->kind == O_WORD ? from(o->x, o->s, o->z, MID) : o->x; q[1] += q[0]; q[2] = o->y - (o->kind == O_WORD ? .392f * o->z : 0); q[3] = o->y + o->z; return o->s[0] != 0; }
static void boxcheck(void) { float a[4], b[4]; static int cnt; if (!(cnt++ % 5000)) fprintf(stderr, "BOXCHECK on, picture %d\n", cnt);
    for (int i = 0; i < nop; i++) { const Op *o = op + i, *in = 0; if (!span(o, a)) continue; { static char all[900][60]; static int n; int k = 0; while (k < n && strcmp(all[k], o->s)) k++; if (k == n && n < 900) strcpy(all[n++], o->s), fprintf(stderr, "TEXT %s\n", o->s); }
        if (a[0] < 2 || a[1] > ui_w - 2 || a[2] < -1 || a[3] > 191) says("SCREEN", o, a[0], a[1], a[2], a[3], 0); if (strlen(o->s) > 58) says("CUT", o, a[0], a[1], a[2], a[3], 0);
        float mx = (a[0] + a[1]) / 2, my = o->y + o->z / 2; for (int j = 0; j < i; j++) { const Op *p = op + j; if ((p->kind == O_PLATE || p->kind == O_CARD) && p->w * p->h < ui_w * 150 && mx > p->x && mx < p->x + p->w && my > p->y && my < p->y + p->h && (!in || p->w * p->h < in->w * in->h)) in = p; }
        if (in && (a[0] < in->x + 3 || a[1] > in->x + in->w - 3 || o->y < in->y + 1.5f || a[3] > in->y + in->h - 1.5f)) says("LEAVES", o, a[0], a[1], a[2], a[3], in);
        for (int j = 0; j < i; j++) if (span(op + j, b)) { float w = MIN(a[1], b[1]) - MAX(a[0], b[0]), h = MIN(a[3], op[j].y + op[j].z) - MAX(o->y, op[j].y); if (w > 1 && h > 1.2f) says("OVER", o, a[0], a[1], a[2], a[3], op + j); } else if (op[j].kind == O_ICON) { float z = op[j].z * .40f, w = MIN(a[1], op[j].x + z) - MAX(a[0], op[j].x - z), h = MIN(a[3], op[j].y + z) - MAX(o->y, op[j].y - z); if (w > 1 && h > 1.5f) { Op q = op[j]; snprintf(q.s, sizeof q.s, "icon %d", q.n); says("ICON", o, a[0], a[1], a[2], a[3], &q); } } } }
#else
#define boxcheck() (void)0
#endif
void u_flush(void) { boxcheck(); for (int i = 0; i < nop; i++) drawop(op + i); pad(); if (fadev) { u32 c = (fadev > 0 ? 0xffffff : 0) | (u32)MIN(255, ABS(fadev) * 16) << 24; e_flat(0, 0, ui_w, 192, 0, 0, 0, 0, -1, c); } }
// ------------------------------------------------------------------ saves: first beside the old one, then in its place, so that a dead battery never costs more than the last stage
static char fname[300]; void save_init(const char *f) { snprintf(fname, sizeof fname, "%s/%s", p_dir(), f); }
int sv_load(void *p, int n) { FILE *f = fopen(fname, "rb"); if (!f) return 0; int ok = fread(p, 1, n, f) == (size_t)n; fclose(f); return ok; }
void sv_save(const void *p, int n) { char t[310]; snprintf(t, sizeof t, "%s.new", fname); FILE *f = fopen(t, "wb"); if (!f) return; int ok = fwrite(p, 1, n, f) == (size_t)n; ok &= !fclose(f); if (ok) rename(t, fname); }
