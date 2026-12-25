#include "ui.h"
#include <stdio.h>
#include <stdlib.h>
#include <fat.h>
#pragma GCC diagnostic ignored "-Wdeprecated-declarations"
u16 *sub; static u16 *base; static const char *fstr; static const u8 *fbits; static u8 fidx[128], fw[128], fl[128];
static int nobj, nsub, fadev, hudf; static u16 skyc[193];
// ------------------------------------------------------------------ setting up
static void glyphs(void) {
    memset(fidx, 0, 128); for (int i = 0; fstr[i]; i++) fidx[(int)fstr[i]] = i + 1;
    for (int c = 0; c < 128; c++) { fw[c] = 5; fl[c] = 0; if (!fidx[c]) continue; int a = 8, b = 0; const u8 *g = fbits + fidx[c] * 64; for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) if (g[y * 8 + x] > 1) { if (x < a) a = x; if (x > b) b = x; } if (a < 8) fl[c] = a, fw[c] = b - a + 2; }
}
// no DMA in interrupts: the main program may be in the middle of setting one up
ITCM_CODE static void objects(const u32 *s, vu32 *d) { for (int i = 0; i < 256; i += 4) { d[i] = s[i]; d[i + 1] = s[i + 1]; d[i + 2] = s[i + 2]; d[i + 3] = s[i + 3]; } }
static u16 duskp[256]; static volatile int duskn;      // colours of the land: they change while nothing is drawn. While that memory is open to the program, the picture has none, and lines turn black
static void vb(void) { REG_MASTER_BRIGHT = REG_MASTER_BRIGHT_SUB = fadev ? (fadev > 0 ? 1 << 14 | fadev : 2 << 14 | -fadev) : 0; if (hudf) { objects((const u32 *)oamMain.oamMemory, (vu32 *)OAM); objects((const u32 *)oamSub.oamMemory, (vu32 *)OAM_SUB); hudf = 0; } BG_PALETTE[0] = skyc[0]; if (duskn) { duskn = 0; vramSetBankF(VRAM_F_LCD); for (int i = 0; i < 256; i++) ((vu16 *)VRAM_F)[4096 + i] = duskp[i]; vramSetBankF(VRAM_F_BG_EXT_PALETTE_SLOT23); } }
// the sky changes its colour line by line. By interrupt: a second DMA next to the one that feeds the 3D chip can hang a real DS
ITCM_CODE static void hb(void) { int l = REG_VCOUNT; if (l < 191) *(vu16 *)BG_PALETTE = skyc[l + 1]; }
extern void (*e_hook)(void);
void ui_init(const u16 *icop, const void *icot, int nico, const char *font, const u8 *bits) {
    videoSetMode(MODE_0_3D | DISPLAY_SPR_ACTIVE | DISPLAY_SPR_1D | DISPLAY_SPR_1D_SIZE_32); videoSetModeSub(MODE_5_2D | DISPLAY_BG3_ACTIVE | DISPLAY_SPR_ACTIVE | DISPLAY_SPR_1D | DISPLAY_SPR_1D_SIZE_32);
    vramSetBankC(VRAM_C_SUB_BG_0x06200000); vramSetBankD(VRAM_D_MAIN_BG_0x06000000); vramSetBankG(VRAM_G_MAIN_SPRITE_0x06400000); vramSetBankI(VRAM_I_SUB_SPRITE);
    int b = bgInitSub(3, BgType_Bmp16, BgSize_B16_256x256, 0, 0); sub = bgGetGfxPtr(b); bgUpdate(); base = malloc(256 * 192 * 2);
    REG_BG0CNT = BG_PRIORITY(1); fstr = font; fbits = bits; glyphs();
    for (int k = 0; k < 2; k++) {                                       // letters: tiles 256.., icons: 0..
        u16 *v = k ? SPRITE_GFX_SUB : SPRITE_GFX, *p = k ? SPRITE_PALETTE_SUB : SPRITE_PALETTE; dmaCopyWords(3, icot, v, nico * 128); dmaCopyHalfWords(3, icop, p, nico * 32);
        for (int g = 0; font[g] || !g; g++) for (int y = 0; y < 8; y++) { const u8 *s = bits + (g + 1) * 64 + y * 8; v[(256 + g) * 16 + y * 2] = s[0] | s[1] << 4 | s[2] << 8 | s[3] << 12; v[(256 + g) * 16 + y * 2 + 1] = s[4] | s[5] << 4 | s[6] << 8 | s[7] << 12; }
        static const u16 fp[4][3] = { { RGB15(3, 3, 9), 0x7fff, RGB15(24, 27, 31) }, { RGB15(3, 3, 9), RGB15(31, 27, 8), RGB15(31, 19, 4) }, { RGB15(3, 3, 9), RGB15(31, 14, 14), RGB15(26, 6, 9) }, { RGB15(3, 3, 9), RGB15(18, 31, 14), RGB15(9, 24, 9) } };
        for (int i = 0; i < 4; i++) for (int j = 0; j < 3; j++) ((vu16 *)p)[(12 + i) * 16 + 1 + j] = fp[i][j];
    }
    oamInit(&oamMain, SpriteMapping_1D_32, false); oamInit(&oamSub, SpriteMapping_1D_32, false); hud_begin(); hud_end(); e_hook = vb;
}
// ------------------------------------------------------------------ the lower screen
static u16 *front, *back; static int hy, hh_;
static void show(int x, int y, int w, int h) { if (sub == back) { for (int i = y; i < y + h; i++) memcpy(sub + i * 256 + x, base + i * 256 + x, w * 2); return; } gx_wait(); DC_FlushRange(base, 256 * 384); for (int i = y; i < y + h; i++) dmaCopyHalfWords(3, base + i * 256 + x, sub + i * 256 + x, w * 2); }
void ui_panel(const void *lz) { u8 *b = malloc(lzsize(lz) + 4); unlz(lz, b); u16 *p = (u16 *)b; for (int i = 0; i < 256 * 192; i++) base[i] = p[b[512 + i]] | BIT(15); free(b); show(0, 0, 256, 192); }
// between these two, rows y .. y + h are drawn out of sight and then shown at once: no flicker
void ui_hold(int y, int h) { if (!back) back = malloc(256 * 192 * 2); if (!back || sub == back) return; front = sub; hy = y; hh_ = h; memcpy(back + y * 256, front + y * 256, h * 512); sub = back; }
void ui_show(void) { if (!back || sub != back) return; sub = front; gx_wait(); DC_FlushRange(back + hy * 256, hh_ * 512); dmaCopyWords(3, back + hy * 256, sub + hy * 256, hh_ * 512); }
void ui_photo(const void *lz) { unlz(lz, base); show(0, 0, 256, 192); }
void ui_clear(int x, int y, int w, int h) { show(x, y, w, h); }
void ui_rect(int x, int y, int w, int h, u32 c) { u16 v = COL5(c) | BIT(15); for (int j = y; j < y + h; j++) for (int i = x; i < x + w; i++) sub[j * 256 + i] = v; }
void ui_pic(const u16 *p, int w, int h, int x, int y) { for (int j = 0; j < h; j++) for (int i = 0; i < w; i++, p++) if (*p & BIT(15) && x + i >= 0 && x + i < 256 && y + j >= 0 && y + j < 192) sub[(y + j) * 256 + x + i] = *p; }
int ui_width(const char *s, int z) { int w = 0; while (*s) w += fw[*s++ & 127] * z; return w; }
int ui_text(int x, int y, const char *s, int z, u32 col) {              // letters with a dark line round them
    u16 A = (col ? COL5(col) : 0x7fff) | BIT(15), L = RGB15(4, 4, 11) | BIT(15);
    for (int pass = 0; pass < 2; pass++) for (int c, q = x, i = 0; (c = s[i] & 127); i++) {
        if (fidx[c]) { const u8 *g = fbits + fidx[c] * 64; for (int v = 0; v < 8; v++) for (int u = 0; u < 8; u++) if (g[v * 8 + u] > 1) { int X = q + (u - fl[c]) * z, Y = y + v * z; if (X < 2 || X > 252 || Y < 2 || Y > 188) continue; if (!pass) { for (int j = -1; j <= z; j++) for (int k = -1; k <= z; k++) sub[(Y + j) * 256 + X + k] = L; for (int k = -1; k <= z; k++) sub[(Y + z + 1) * 256 + X + k] = L; } else for (int j = 0; j < z; j++) for (int k = 0; k < z; k++) sub[(Y + j) * 256 + X + k] = A; } }
        q += fw[c] * z; if (pass && !s[i + 1]) x = q;
    }
    return x;
}
void ui_ink(int x, int y, const char *s, u32 col) { u16 A = COL5(col) | BIT(15); for (int c; (c = *s & 127); s++) { if (fidx[c]) { const u8 *g = fbits + fidx[c] * 64; for (int v = 0; v < 8; v++) for (int u = 0; u < 8; u++) if (g[v * 8 + u] > 1) sub[(y + v) * 256 + x + u - fl[c]] = A; } x += fw[c]; } }
static int inround(int x, int y, int w, int h, int r) { int a = x < r ? r - x : x >= w - r ? x - (w - r - 1) : 0, b = y < r ? r - y : y >= h - r ? y - (h - r - 1) : 0; return x >= 0 && y >= 0 && x < w && y < h && a * a + b * b <= r * r; }
static u32 mixc(u32 a, u32 b, int k) { u32 o = 0; for (int s = 0; s < 24; s += 8) o |= ((((a >> s & 255) * (16 - k) + (b >> s & 255) * k) >> 4) & 255) << s; return o; }
void ui_card(int x, int y, int w, int h, u32 c) { for (int j = 0; j < h + 3; j++) for (int i = 0; i < w; i++) { u32 p; if (inround(i, j, w, h, 12)) p = inround(i - 3, j - 3, w - 6, h - 6, 9) ? mixc(mixc(c, 0xffffff, 6), c, MIN(16, j * 20 / h)) : 0xffffff; else if (inround(i, j - 3, w, h, 12)) p = mixc(c, 0x203060, 9); else continue; sub[(y + j) * 256 + x + i] = COL5(p) | BIT(15); } }
void ui_center(int x, int y, const char *s, int z, u32 col) { ui_text(x - ui_width(s, z) / 2, y, s, z, col); }
char *itoa_(int n, char *b) { sprintf(b, "%d", n); return b; }
void ui_num(int x, int y, int n, int d, int z, u32 col) { char b[16]; sprintf(b, "%0*d", d, n); ui_text(x, y, b, z, col); }
// ------------------------------------------------------------------ counters
void hud_begin(void) { nobj = nsub = 0; oamClear(&oamMain, 0, 0); oamClear(&oamSub, 0, 0); }
static void obj(OamState *o, int *n, int x, int y, int big, int tile, int pal) { if (*n > 127 || x < -16 || x > 255 || y < -16 || y > 191) return; SpriteEntry *e = &o->oamMemory[(*n)++]; e->attribute[0] = (y & 255) | ATTR0_COLOR_16 | ATTR0_SQUARE; e->attribute[1] = (x & 511) | (big ? ATTR1_SIZE_16 : ATTR1_SIZE_8); e->attribute[2] = tile | pal << 12 | ATTR2_PRIORITY(0); }
void hud_icon(int i, int x, int y) { obj(&oamMain, &nobj, x, y, 1, i * 4, i); }
void sub_icon(int i, int x, int y) { obj(&oamSub, &nsub, x, y, 1, i * 4, i); }
void hud_text(int x, int y, const char *s, int pal) { for (int c; (c = *s & 127); s++) { if (fidx[c]) obj(&oamMain, &nobj, x - fl[c], y, 0, 255 + fidx[c], 12 + pal); x += fw[c]; } }
static void orbdraw(void); void hud_end(void) { orbdraw(); hudf = 1; }
// ------------------------------------------------------------------ painted backgrounds: maps in the first 16 KB, then the tiles
static int lzv(const void *s, u16 *d) { int n = lzsize(s); u16 *b = malloc(n + 4); unlz(s, b); DC_FlushRange(b, n); gx_wait(); dmaCopyHalfWords(3, b, d, n); free(b); return n; }
void bg_load(const void *ft, const void *fm, const u16 *pal, const void *nt, const void *nm, const u16 *unused, const u16 *sky) {
    int nb = 1 + (lzv(ft, BG_TILE_RAM(1)) + 16383) / 16384; (void)unused; lzv(fm, BG_MAP_RAM(0)); lzv(nt, BG_TILE_RAM(nb)); lzv(nm, BG_MAP_RAM(1)); dmaCopyHalfWords(3, pal + 1, BG_PALETTE + 1, 510); bg_sky(sky);
    REG_BG3CNT = BG_TILE_BASE(1) | BG_MAP_BASE(0) | BG_COLOR_256 | BG_32x32 | BG_PRIORITY(3); REG_BG2CNT = BG_TILE_BASE(nb) | BG_MAP_BASE(1) | BG_COLOR_256 | BG_32x32 | BG_PRIORITY(2); videoBgEnable(2); videoBgEnable(3);
}
void bg_layers(const Layer *f, const Layer *n, int night) {
    int nb = 1; duskn = 0; REG_DISPCNT |= DISPLAY_BG_EXT_PALETTE; REG_BLDCNT = BLEND_ALPHA | BLEND_SRC_BG0 | BLEND_DST_BG1 | BLEND_DST_BG2 | BLEND_DST_BG3 | BLEND_DST_SPRITE | BLEND_DST_BACKDROP;      // soft edges melt into the painted layers
    for (int k = 0; k < 2; k++) {
        const Layer *l = k ? n : f; int b = k ? 2 : 3; if (!l || !l->t) { videoBgDisable(b); continue; }
        int len = lzv(l->t, BG_TILE_RAM(nb)); lzv(l->m, BG_MAP_RAM(k * 2)); DC_FlushRange(l->p, 1024); vramSetBankF(VRAM_F_LCD); dmaCopyHalfWords(3, l->p + (night ? 256 : 0), (u16 *)VRAM_F + (b - 2) * 4096, 512); vramSetBankF(VRAM_F_BG_EXT_PALETTE_SLOT23);
        *(k ? &REG_BG2CNT : &REG_BG3CNT) = BG_TILE_BASE(nb) | BG_MAP_BASE(k * 2) | BG_COLOR_256 | (l->wide ? BG_64x32 : BG_32x32) | BG_PRIORITY(k ? 0 : 1); videoBgEnable(b); nb += (len + 16383) / 16384;
    }
    REG_BG0CNT = BG_PRIORITY(0);
}
// the painted land between day (0) and night (32)
void bg_dusk(const Layer *l, int k) { u16 *p = duskp; duskn = 0; for (int i = 0; i < 256; i++) { int a = l->p[i], b = l->p[256 + i], o = 0; for (int s = 0; s < 15; s += 5) { int x = a >> s & 31, y = b >> s & 31; o |= (x + ((y - x) * k >> 5)) << s; } p[i] = o; } duskn = 1; }
void bg_over(const void *t, const void *m, const u16 *p, const u16 *sky) { if (!t) { videoBgDisable(1); bg_sky(sky); return; } lzv(t, BG_TILE_RAM(0) + 6144); lzv(m, BG_MAP_RAM(4)); for (int i = 1; i < 16; i++) BG_PALETTE[i] = p[i]; bg_sky(sky); REG_BG1CNT = BG_TILE_BASE(0) | BG_MAP_BASE(4) | BG_COLOR_16 | BG_64x32 | BG_PRIORITY(2); videoBgEnable(1); }
void bg_pan(int fx, int fy, int nx, int ny, int sx, int sy) { REG_BG3HOFS = fx & 511; REG_BG3VOFS = fy; REG_BG2HOFS = nx & 511; REG_BG2VOFS = ny; REG_BG1HOFS = sx & 511; REG_BG1VOFS = sy; }
static int orbx, orby, orbon;
void bg_orb(const void *t, const u16 *p, int x, int y) { orbon = !!t; if (!t) return; orbx = x; orby = y; lzv(t, SPRITE_GFX + 6144); for (int i = 1; i < 16; i++) SPRITE_PALETTE[11 * 16 + i] = p[i]; }
void bg_move(int fx, int fy, int nx, int ny) { REG_BG3HOFS = fx & 511; REG_BG3VOFS = fy; REG_BG2HOFS = nx & 511; REG_BG2VOFS = ny; }
void bg_sky(const u16 *s) { for (int i = 0; i < 192; i++) skyc[i] = s ? s[i] : 0; skyc[192] = skyc[0]; int same = 1; for (int i = 1; i < 192; i++) same &= skyc[i] == skyc[0]; irqSet(IRQ_HBLANK, hb); if (same) irqDisable(IRQ_HBLANK); else irqEnable(IRQ_HBLANK); }
void bg_off(void) { videoBgDisable(1); videoBgDisable(2); videoBgDisable(3); orbon = 0; }
static void orbdraw(void) { if (!orbon || nobj > 127) return; SpriteEntry *e = &oamMain.oamMemory[nobj++]; e->attribute[0] = (orby & 255) | ATTR0_COLOR_16 | ATTR0_SQUARE; e->attribute[1] = (orbx & 511) | ATTR1_SIZE_64; e->attribute[2] = 384 | 11 << 12 | ATTR2_PRIORITY(3); }
void fade(int v) { fadev = v; }
// ------------------------------------------------------------------ saves: a file on flashcards with an SD card, otherwise the cartridge's own memory
static int sd; static const char *fname;
static u8 spi(u8 v) { REG_AUXSPIDATA = v; while (REG_AUXSPICNT & CARD_SPI_BUSY); return REG_AUXSPIDATA; }
static void sel(void) { REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE | CARD_SPI_HOLD; }
static void ee_read(int at, u8 *d, int n) { sel(); spi(3); spi(at >> 8); spi(at); while (n--) { if (!n) REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; *d++ = spi(0); } REG_AUXSPICNT = 0; }
static void ee_cmd(u8 c) { REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; spi(c); REG_AUXSPICNT = 0; }
static void ee_write(int at, const u8 *d, int n) {
    while (n > 0) {
        int k = n < 32 ? n : 32; ee_cmd(6); sel(); spi(2); spi(at >> 8); spi(at); for (int i = 0; i < k; i++) { if (i == k - 1) REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; spi(d[i]); } REG_AUXSPICNT = 0;
        for (int t = 0; t < 2000; t++) { sel(); spi(5); REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; int s = spi(0); REG_AUXSPICNT = 0; if (!(s & 1)) break; }
        at += k; d += k; n -= k;
    }
}
void save_init(const char *f) { fname = f; sd = fatInitDefault(); if (!sd) { u8 t; sysSetCardOwner(BUS_OWNER_ARM9); ee_read(0, &t, 1); } }
int sv_load(void *p, int n) { if (sd) { FILE *f = fopen(fname, "rb"); if (!f) return 0; int ok = fread(p, 1, n, f) == (size_t)n; fclose(f); return ok; } ee_read(0, p, n); return 1; }
void sv_save(const void *p, int n) { if (sd) { FILE *f = fopen(fname, "wb"); if (f) { fwrite(p, 1, n, f); fclose(f); } return; } ee_write(0, p, n); }
