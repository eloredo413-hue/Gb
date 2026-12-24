#include "ui.h"
#include "ui_gen.h"      // GLY: where every letter is: x, y, w in dots of a 512 x 512 sheet; letters are 24 high in rows of 44
#include <stdio.h>
#include <math.h>
#include <sys/stat.h>
typedef struct { s16 x, y, w, h; u8 kind, size; u32 col; char s[60]; } Op; enum { O_PANEL, O_RECT, O_CARD, O_TEXT, O_INK, O_ICON };
static Op op[2][90]; static int nop[2], cur, tfont, ticon, tpanel, fadev, side; int ui_wait; typedef struct { s16 x, y, n; u8 lo, pal, kind, tex, side; s16 w, h; u32 col; char s[40]; } Hud; static Hud hud[90]; static int nhud;
static u8 gi[128];
void ui_init(void) { tfont = e_tex("font.tx", 0); ticon = e_tex("icons.tx", 0); tpanel = e_texnew(8, 8); for (int i = 0; FONTSTR[i]; i++) gi[(int)FONTSTR[i]] = i + 1; }
static u32 rgba(u32 c, int a) { return (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16 | (u32)a << 24; }
static u32 mixc(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) o |= ((((a >> s & 255) * (16 - k) + (b >> s & 255) * k) >> 4) & 255) << s; return o; }
// ------------------------------------------------------------------ what lies on the lower screen, kept as a list
static Op *put(int k, int x, int y, int w, int h) { if (nop[cur] >= 90) return 0; Op *o = &op[cur][nop[cur]++]; o->kind = k; o->x = x; o->y = y; o->w = w; o->h = h; return o; }
void ui_panel(const char *n) { e_texload(tpanel, n); nop[cur] = 0; put(O_PANEL, 0, 0, 256, 192); }
void ui_hold(int y, int h) { (void)y; (void)h; } void ui_show(void) {}      // a picture is always shown whole here
void ui_clear(int x, int y, int w, int h) { int n = 0; for (int i = 0; i < nop[cur]; i++) { Op *o = &op[cur][i]; int cx = o->x + o->w / 2, cy = o->y + o->h / 2; if (o->kind == O_PANEL ? o->x >= x && o->y >= y && o->x + o->w <= x + w && o->y + o->h <= y + h : cx >= x && cx < x + w && cy >= y && cy < y + h) continue; op[cur][n++] = *o; } nop[cur] = n; if (w >= 256 && h >= 192) put(O_PANEL, x, y, w, h); }
void ui_rect(int x, int y, int w, int h, u32 c) { Op *o = put(O_RECT, x, y, w, h); if (o) o->col = c; }
void ui_card(int x, int y, int w, int h, u32 c) { Op *o = put(O_CARD, x, y, w, h); if (o) o->col = c; }
void ui_icon(int n, int x, int y, int z, u32 c) { Op *o = put(O_ICON, x, y, z, z); if (o) o->size = n, o->col = c; }
#define ADV(c) (GLY[gi[c] - 1].w * 8.f / 24)
static float width(const char *s, float z) { float w = 0; for (int c; (c = *s & 127); s++) w += (gi[c] ? ADV(c) + .9f : 3.6f) * z; return w; }
int ui_width(const char *s, int z) { return (int)(width(s, z) + .5f); }
int ui_text(int x, int y, const char *s, int z, u32 c) { int w = ui_width(s, z); Op *o = put(O_TEXT, x, y, w, 8 * z); if (o) o->size = z, o->col = c ? c : 0xffffff, snprintf(o->s, sizeof o->s, "%s", s); return x + w; }
void ui_ink(int x, int y, const char *s, u32 c) { ui_text(x, y, s, 1, c ? c : 1); if (nop[cur]) op[cur][nop[cur] - 1].kind = O_INK; }
void ui_center(int x, int y, const char *s, int z, u32 c) { ui_text(x - ui_width(s, z) / 2, y, s, z, c); }
void ui_num(int x, int y, int n, int d, int z, u32 c) { char b[16]; snprintf(b, sizeof b, "%0*d", d, n); ui_text(x, y, b, z, c); }
static float letters(float x, float y, const char *s, float z, u32 c, int line) {      // line: with the dark line round them
    for (int k; (k = *s & 127); s++) { if (!gi[k]) { x += 3.6f * z; continue; } const typeof(GLY[0]) *g = GLY + gi[k] - 1; float q = 8.f / 24 * z, gx = g->x - 5, gy = g->y - 5 + (line ? 256 : 0), gw = g->w + 10, gh = 34; e_flat(x - 5 * q, y - 5 * q, gw * q, gh * q, gx / 512, 1 - gy / 512, (gx + gw) / 512, 1 - (gy + gh) / 512, tfont, c); x += (g->w * 8.f / 24 + .9f) * z; } return x;
}
static void round_(float x, float y, float w, float h, float r, u32 a, u32 b) {      // a rectangle with round corners, from colour a above to b below. the corners are a disc on the sheet of letters
    r = MIN(r, MIN(w, h) / 2); float u = DISC_X / 512.f, v = 1 - DISC_Y / 512.f, k = DISC_R / 512.f, l = DISC_R / 512.f; u32 m0 = a, m1 = b; e_flat(x, y, r, r, u - k, v + l, u, v, tfont, a); e_flat(x + w - r, y, r, r, u, v + l, u + k, v, tfont, a); e_flat(x, y + h - r, r, r, u - k, v, u, v - l, tfont, b); e_flat(x + w - r, y + h - r, r, r, u, v, u + k, v - l, tfont, b);
    e_flat(x + r, y, w - 2 * r, r, u, v, u, v, tfont, a); e_flat(x + r, y + h - r, w - 2 * r, r, u, v, u, v, tfont, b); e_flat2(x, y + r, w, h - 2 * r, u, v, u, v, tfont, m0, m1);
}
static void icon(int n, float x, float y, float z, u32 c) { float u = (n % 4) / 4.f, v = 1 - (n / 4) / 4.f; e_flat(x, y, z, z, u + .004f, v - .004f, u + .246f, v - .246f, ticon, c); }
static void drawop(const Op *o) {
    switch (o->kind) {
        case O_PANEL: { float s0 = o->x / 256.f * 320 / 512, s1 = (o->x + o->w) / 256.f * 320 / 512, t0 = 1 - o->y / 192.f * 240 / 256, t1 = 1 - (o->y + o->h) / 192.f * 240 / 256; e_flat(o->x, o->y, o->w, o->h, s0, t0, s1, t1, tpanel, 0xffffffff); break; }
        case O_RECT: round_(o->x, o->y, o->w, o->h, 3, rgba(o->col, 255), rgba(o->col, 255)); break;
        case O_CARD: { u32 c = o->col; round_(o->x, o->y + 3, o->w, o->h, 12, rgba(mixc(c, 0x101838, 9), 255), rgba(mixc(c, 0x101838, 9), 255)); round_(o->x, o->y, o->w, o->h, 12, 0xffffffff, 0xffffffff); round_(o->x + 2.4f, o->y + 2.4f, o->w - 4.8f, o->h - 4.8f, 9.6f, rgba(mixc(c, 0xffffff, 5), 255), rgba(c, 255)); round_(o->x + 5, o->y + 4, o->w - 10, o->h * .36f, 8, rgba(0xffffff, 60), rgba(0xffffff, 12)); break; }
        case O_TEXT: letters(o->x, o->y, o->s, o->size, rgba(o->col, 255), 1); break; case O_INK: letters(o->x, o->y, o->s, 1, rgba(o->col, 255), 0); break;
        case O_ICON: icon(o->size, o->x, o->y, o->w, o->col ? rgba(o->col, 255) : 0xffffffff); break;
    }
}
// ------------------------------------------------------------------ counters
void hud_begin(void) { nhud = 0; side = -1; } void hud_end(void) {} void hud_at(int k) { side = k; }
static Hud *hput(int x, int y) { if (nhud >= 90) return 0; Hud *h = hud + nhud++; h->x = x; h->y = y; h->lo = 0; h->side = side < 0 ? (x < 86 ? 0 : x < 172 ? 1 : 2) : side; return h; }
void hud_icon(int n, int x, int y) { Hud *h = hput(x, y); if (h) h->kind = 0, h->n = n; } void sub_icon(int n, int x, int y) { Hud *h = hput(x, y); if (h) h->kind = 0, h->n = n, h->lo = 1; }
void hud_text(int x, int y, const char *s, int p) { Hud *h = hput(x, y); if (h) h->kind = 1, h->pal = p, snprintf(h->s, sizeof h->s, "%s", s); }
void hud_pic(int t, int x, int y, int w, int h_) { Hud *h = hput(x, y); if (h) h->kind = 2, h->tex = t, h->w = w, h->h = h_; }
void hud_word(int x, int y, const char *s, int z, u32 c, int t) { Hud *h = hput(x, y); if (h) h->kind = 3, h->side = 1, h->w = z, h->h = t, h->col = c, snprintf(h->s, sizeof h->s, "%s", s); }
static void word_(const Hud *h) { float z = h->w / 16.f, x = h->x + 32 - width(h->s, z) / 2; char b[2] = { 0 }; int i = 0; for (const char *s = h->s; *s; s++, i++) { b[0] = *s & 127; float p = h->h < 0 ? 0 : sinf((h->h - i * 5) * .11f), y = h->y - (p > .3f ? (p - .3f) * 9 * z / 2 : 0); x = letters(x, y, b, z, rgba(h->col, 255), 1); } }
void fade(int v) { fadev = v; }
void u_flush(void) {
    static const u32 P[4] = { 0xffffff, 0xffd848, 0xff7070, 0x98f078 }; e_2d(1); for (int i = 0; i < nop[cur]; i++) drawop(&op[cur][i]); for (int i = 0; i < nhud; i++) if (hud[i].lo) icon(hud[i].n, hud[i].x - 1, hud[i].y - 1, 18, 0xffffffff);
    e_2d(0); for (int i = 0; i < nhud; i++) { Hud *h = hud + i; if (h->lo) continue; float x = h->x + h->side * 32; if (h->kind == 3) word_(h); else if (h->kind == 1) letters(x, h->y, h->s, 1, rgba(P[h->pal], 255), 1); else if (h->kind == 2) e_flat(x, h->y, h->w, h->h, 0, 1, 1, 0, h->tex, 0xffffffff); else icon(h->n, x - 1, h->y - 1, 18, 0xffffffff); }
    if (fadev) { u32 c = (fadev > 0 ? 0xffffff : 0) | (u32)MIN(255, ABS(fadev) * 16) << 24; for (int s = 0; s < 2 - ui_wait; s++) e_2d(s), e_flat(0, 0, 320, 192, 0, 0, 0, 0, -1, c); }
}
// ------------------------------------------------------------------ saves
static char fname[64]; void save_init(const char *f) { mkdir("sdmc:/3ds", 0777); snprintf(fname, sizeof fname, "sdmc:/3ds%s", f); }
int sv_load(void *p, int n) { FILE *f = fopen(fname, "rb"); if (!f) return 0; int ok = fread(p, 1, n, f) == (size_t)n; fclose(f); return ok; }
void sv_save(const void *p, int n) { FILE *f = fopen(fname, "wb"); if (f) { fwrite(p, 1, n, f); fclose(f); } }
