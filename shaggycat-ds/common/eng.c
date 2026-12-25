#include "eng.h"
#pragma GCC diagnostic ignored "-Wdeprecated-declarations"
Cam cam; Mtx camrot; int e_texused, e_palused, e_polys; volatile int vbl; u32 held, down; int tx, ty, tdown, theld;
static volatile u32 tapped;
int e_texlost; static struct { u32 fmt, pal; u8 su, sv; } tex[128]; static int texm; static int ntex, bound; static struct { int n, at, pat; } marks[8]; static int nmark;
static V3 eye; static int tanh_;
void gx_wait(void) { while (DMA_CR(0) & DMA_BUSY); }
#ifdef COUNT                                              // tests: how much of the picture memory one picture asks for
int e_nv, e_np; static struct { const u32 *p; u16 v, q; } seen_[512]; static const u8 AR[128] = { [0x10] = 1, [0x11] = 0, [0x12] = 1, [0x13] = 1, [0x14] = 1, [0x15] = 0, [0x16] = 16, [0x17] = 12, [0x18] = 16, [0x19] = 12, [0x1a] = 9, [0x1b] = 3, [0x1c] = 3, [0x20] = 1, [0x21] = 1, [0x22] = 1, [0x23] = 2, [0x24] = 1, [0x25] = 1, [0x26] = 1, [0x27] = 1, [0x28] = 1, [0x29] = 1, [0x2a] = 1, [0x2b] = 1, [0x30] = 1, [0x31] = 1, [0x32] = 1, [0x33] = 1, [0x40] = 1 };
// counts what the DS would really keep: faces turned to the lens and inside the picture
static void count(const u32 *p, int n, int again) {
    (void)again; (void)seen_; const u32 *e = p + n; int m[16], mode = 0, k = 0; s64 V[4][3]; u8 O[4]; int x = 0, y = 0, z = 0;
    while (GFX_STATUS & BIT(27)); for (int i = 0; i < 16; i++) m[i] = ((vint32 *)0x04000640)[i];
    while (p < e) { u32 c = *p++; for (int i = 0; i < 4; i++, c >>= 8) { int o = c & 127;
        if (o == 0x40) { mode = *p & 3; k = 0; } if (o == 0x14) { MATRIX_RESTORE = *p; while (GFX_STATUS & BIT(27)); for (int j = 0; j < 16; j++) m[j] = ((vint32 *)0x04000640)[j]; }
        if (o == 0x23) x = (s16)p[0], y = (s16)(p[0] >> 16), z = (s16)p[1]; if (o == 0x24) x = (s16)(p[0] << 6), y = (s16)(p[0] >> 10 << 6), z = (s16)(p[0] >> 20 << 6);
        if (o >= 0x23 && o <= 0x28) {
            int per = mode & 1 ? 4 : 3, q = mode < 2 ? k % per : k < per ? k : per - 1; if (mode > 1 && k >= per) { if (mode == 2) { int a = k & 1; memcpy(V[a ? 0 : 0], V[1], sizeof V[0]); O[0] = O[1]; memcpy(V[1], V[2], sizeof V[0]); O[1] = O[2]; } else if (!(k & 1)) { memcpy(V[0], V[2], sizeof V[0]); O[0] = O[2]; memcpy(V[1], V[3], sizeof V[0]); O[1] = O[3]; } if (mode == 3) q = 2 + (k & 1); }
            s64 X = ((s64)x * m[0] + (s64)y * m[4] + (s64)z * m[8] >> 12) + m[12], Y = ((s64)x * m[1] + (s64)y * m[5] + (s64)z * m[9] >> 12) + m[13], Z = ((s64)x * m[2] + (s64)y * m[6] + (s64)z * m[10] >> 12) + m[14], H = ((s64)x * m[3] + (s64)y * m[7] + (s64)z * m[11] >> 12) + m[15];
            V[q][0] = X >> 4; V[q][1] = Y >> 4; V[q][2] = H >> 4; O[q] = (X < -H) | (X > H) << 1 | (Y < -H) << 2 | (Y > H) << 3 | (Z < -H) << 4 | (Z > H) << 5; k++;
            int full = mode < 2 ? k % per == 0 : mode == 2 ? k > 2 : k > 3 && !(k & 1);
            if (full) { int out = O[0] & O[1] & O[2]; if (per == 4) out &= O[3]; s64 d = V[0][0] * (V[1][1] * V[2][2] - V[2][1] * V[1][2] >> 12) - V[1][0] * (V[0][1] * V[2][2] - V[2][1] * V[0][2] >> 12) + V[2][0] * (V[0][1] * V[1][2] - V[1][1] * V[0][2] >> 12); if (mode == 2 && !(k & 1)) d = -d; int f = GFX_STATUS >= 0 ? 1 : 1; (void)f; if (!out && d > 0) { e_np++; e_nv += mode < 2 ? per : per - 2; int cl = O[0] | O[1] | O[2] | (per == 4 ? O[3] : 0); e_nv += (cl != 0); } }
        }
        p += AR[o]; } }
}
#else
#define count(p, n, a)
#endif
ITCM_CODE void e_list(const u32 *p, int words) {
    count(p, words, 0);
    gx_wait(); if (!words) return;
    while (GFX_STATUS & BIT(27) && !(GFX_STATUS & BIT(25)));
    DMA_SRC(0) = (u32)p; DMA_DEST(0) = (u32)&GFX_FIFO; DMA_CR(0) = DMA_FIFO | words;
}
// ------------------------------------------------------------------ files packed as the BIOS likes them
int lzsize(const void *s) { return *(const u32 *)s >> 8; }
// deflate. Codes of up to 10 bits are looked up, longer ones are followed bit by bit
typedef struct { u16 fast[1024], cnt[16], sym[288]; } Huff;
static const u8 *zi; static u32 zb; static int zn;
static inline void need(int n) { while (zn < n) { zb |= (u32)*zi++ << zn; zn += 8; } }
static inline int bits(int n) { need(n); int v = zb & ((1u << n) - 1); zb >>= n; zn -= n; return v; }
static void huff(Huff *h, const u8 *len, int n) {
    u16 at[16], code = 0, first[16]; memset(h, 0, sizeof *h); for (int i = 0; i < n; i++) h->cnt[len[i]]++; h->cnt[0] = 0; at[0] = 0; first[0] = 0;
    for (int i = 1, k = 0; i < 16; i++) { code = (code + h->cnt[i - 1]) << 1; first[i] = code; at[i] = k; k += h->cnt[i]; }
    for (int i = 0; i < n; i++) if (len[i]) { int l = len[i], c = first[l]++, r = 0; h->sym[at[l]++] = i; if (l <= 10) { for (int b = 0; b < l; b++) r |= (c >> b & 1) << (l - 1 - b); for (; r < 1024; r += 1 << l) h->fast[r] = l << 12 | i; } }
}
static ITCM_CODE ARM_CODE int zsym(const Huff *h) {
    need(15); int f = h->fast[zb & 1023]; if (f) { int l = f >> 12; zb >>= l; zn -= l; return f & 511; }
    int code = 0, first = 0, at = 0; for (int l = 1; l < 16; l++) { code |= zb & 1; zb >>= 1; zn--; int c = h->cnt[l]; if (code - first < c) return h->sym[at + code - first]; at += c; first = (first + c) << 1; code <<= 1; } return 256;
}
static ITCM_CODE ARM_CODE u8 *zblock(u8 *d, const Huff *L, const Huff *D) {
    static const u16 LB[29] = { 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258 }, DB[30] = { 1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577 }; static const u8 LX[29] = { 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0 };
    for (;;) { int s = zsym(L); if (s < 256) { *d++ = s; continue; } if (s == 256) return d; s -= 257; int n = LB[s] + (LX[s] ? bits(LX[s]) : 0), q = zsym(D), x = q < 4 ? 0 : (q >> 1) - 1; const u8 *p = d - DB[q] - (x ? bits(x) : 0); while (n--) *d++ = *p++; }
}
static void unz(const u8 *s, u8 *d) {
    static Huff *hl, *hd; if (!hl) hl = malloc(sizeof *hl), hd = malloc(sizeof *hd); zi = s; zb = 0; zn = 0; u8 len[320];
    for (int last = 0; !last;) { last = bits(1); int t = bits(2);
        if (t == 0) { zb = 0; zi -= zn >> 3; zn = 0; int n = zi[0] | zi[1] << 8; zi += 4; memcpy(d, zi, n); d += n; zi += n; continue; }
        if (t == 1) { int i = 0; for (; i < 144; i++) len[i] = 8; for (; i < 256; i++) len[i] = 9; for (; i < 280; i++) len[i] = 7; for (; i < 288; i++) len[i] = 8; huff(hl, len, 288); for (i = 0; i < 30; i++) len[i] = 5; huff(hd, len, 30); }
        else { static const u8 O[19] = { 16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15 }; int a = bits(5) + 257, b = bits(5) + 1, c = bits(4) + 4; memset(len, 0, 19); for (int i = 0; i < c; i++) len[O[i]] = bits(3); huff(hl, len, 19); for (int i = 0; i < a + b;) { int q = zsym(hl); if (q < 16) { len[i++] = q; continue; } int v = q == 16 ? len[i - 1] : 0, n = q == 16 ? 3 + bits(2) : q == 17 ? 3 + bits(3) : 11 + bits(7); while (n--) len[i++] = v; } u8 dl[32]; memcpy(dl, len + a, b); huff(hl, len, a); huff(hd, dl, b); }
        d = zblock(d, hl, hd); }
}
void unlz(const void *s, void *d) { if (*(const u8 *)s == 0x5a) unz((const u8 *)s + 4, d); else decompress(s, d, LZ77); }
// ------------------------------------------------------------------ textures
#define LENGTH_(a) (int)(sizeof(a) / sizeof *(a))
static int l2(int n) { int k = 0; while ((8 << k) < n) k++; return k; }
int e_texmark(void) { marks[nmark].n = ntex; marks[nmark].at = e_texused; marks[nmark].pat = e_palused; return nmark++; }
void e_texreset(int m) { ntex = marks[m].n; e_texused = marks[m].at; e_palused = marks[m].pat; nmark = m + 1; bound = -2; e_texlost = 0; }
// the colours of all pictures, once as they were painted and once as they are shown: at night everything turns darker and bluer, and windows light up (colours marked with the highest bit)
static u16 pal0[6144], pal1[6144]; static int tint_, tintnew;
static void tinted(int a, int n) {
    int k = tint_, fr = 256 - k * 5, fg = 256 - k * 4, fb = 256 - k * 3 / 2; for (int i = a; i < a + n && i < 6144; i++) { int c = pal0[i], r = c & 31, g = c >> 5 & 31, b = c >> 10 & 31; if (c >> 15) { if (b >= r) r += (31 - r) * k >> 5, g += (25 - g) * k >> 5, b += (11 - b) * k >> 5; } else r = (r * fr + 128) >> 8, g = (g * fg + 128) >> 8, b = (b * fb + 128) >> 8; pal1[i] = r | g << 5 | b << 10; }
}
void e_tint(int k) { if (k == tint_) return; tint_ = k; tinted(0, e_palused / 2); DC_FlushRange(pal1, e_palused); tintnew = 1; }
static void tintshow(void) { if (!tintnew) return; tintnew = 0; vramSetBankE(VRAM_E_LCD); dmaCopyHalfWords(3, pal1, VRAM_E, MIN(e_palused, 12288)); vramSetBankE(VRAM_E_TEX_PALETTE); }
int e_tex(const void *lz, int rep) {
    static const u8 bpp[8] = { 0, 8, 2, 4, 8, 2, 8, 16 };
    int n = lzsize(lz); u8 *b = malloc(n + 4); if (!b) return -1; gx_wait();
    unlz(lz, b); DC_FlushRange(b, n);
    u16 *h = (u16 *)b; int w = h[0], hh = h[1], fmt = h[2] & 7, key = h[2] >> 3 & 1, nc = h[3], len = w * hh * bpp[fmt] / 8;
    if (e_texused + len > 262144 || ntex >= LENGTH_(tex)) { free(b); e_texlost += len; return -1; }
    u16 *pal = h + 6; u8 *px = (u8 *)pal + ((nc * 2 + 3) & ~3);
    vramSetBankA(VRAM_A_LCD); vramSetBankB(VRAM_B_LCD); vramSetBankE(VRAM_E_LCD);
    dmaCopyWords(3, px, (u8 *)VRAM_A + e_texused, len);
    { int at = e_palused / 2; if (at + nc <= 6144) { for (int i = 0; i < nc; i++) pal0[at + i] = pal[i]; if (rep & 16) memcpy(pal1 + at, pal0 + at, nc * 2); else { tinted(at, nc); for (int i = 0; i < nc; i++) pal[i] = pal1[at + i]; DC_FlushRange(pal, nc * 2); } } dmaCopyHalfWords(3, pal, (u8 *)VRAM_E + e_palused, nc * 2); }
    vramSetBankA(VRAM_A_TEXTURE_SLOT0); vramSetBankB(VRAM_B_TEXTURE_SLOT1); vramSetBankE(VRAM_E_TEX_PALETTE);
    tex[ntex].fmt = e_texused >> 3 | (rep & 3) << 16 | l2(w) << 20 | l2(hh) << 23 | fmt << 26 | key << 29; tex[ntex].pal = e_palused >> 4;
    e_texused = (e_texused + len + 7) & ~7; e_palused = (e_palused + nc * 2 + 15) & ~15; free(b); bound = -2;
    tex[ntex].su = tex[ntex].sv = 0; return ntex++;
}
int e_sheet(const void *lz, const u16 *pal, int n) {
    int z = lzsize(lz); u8 *b = malloc(z + 4); if (!b) return -1; gx_wait(); unlz(lz, b); DC_FlushRange(b, z); DC_FlushRange(pal, n * 64); int w = ((u16 *)b)[0], h = ((u16 *)b)[1], len = w * h; if (e_texused + len > 262144 || ntex + n > LENGTH_(tex)) { free(b); return -1; }
    vramSetBankA(VRAM_A_LCD); vramSetBankB(VRAM_B_LCD); vramSetBankE(VRAM_E_LCD); dmaCopyWords(3, b + 4, (u8 *)VRAM_A + e_texused, len); dmaCopyHalfWords(3, pal, (u8 *)VRAM_E + e_palused, n * 64); vramSetBankA(VRAM_A_TEXTURE_SLOT0); vramSetBankB(VRAM_B_TEXTURE_SLOT1); vramSetBankE(VRAM_E_TEX_PALETTE);
    for (int i = 0; i < n; i++) tex[ntex + i].fmt = e_texused >> 3 | l2(w) << 20 | l2(h) << 23 | 1 << 26, tex[ntex + i].pal = (e_palused + i * 64) >> 4, tex[ntex + i].su = tex[ntex + i].sv = 0;
    e_texused = (e_texused + len + 7) & ~7; e_palused += n * 64; free(b); bound = -2; ntex += n; return ntex - n;
}
int e_small(const void *lz, int su, int sv) { int t = e_tex(lz, 3); if (t >= 0) tex[t].su = su, tex[t].sv = sv, tex[t].fmt |= 1u << 30; return t; }      // a smaller version of a surface: the same numbers in the lists, halved su and sv times
void e_bind(int t) { if (t == bound) return; gx_wait(); GFX_TEX_FORMAT = t < 0 ? 0 : tex[t].fmt; if (t >= 0) GFX_PAL_FORMAT = tex[t].pal; bound = t;
    if (t >= 0 && tex[t].fmt >> 30 && texm != (tex[t].su | tex[t].sv << 4)) { texm = tex[t].su | tex[t].sv << 4; MATRIX_CONTROL = GL_TEXTURE; for (int i = 0; i < 16; i++) MATRIX_LOAD4x4 = i == 0 ? ONE >> tex[t].su : i == 5 ? ONE >> tex[t].sv : i == 10 || i == 15 ? ONE : 0; MATRIX_CONTROL = GL_MODELVIEW; }
}
// ------------------------------------------------------------------ matrices
void m_euler(Mtx *o, V3 p, int rx, int ry, int rz, int s) {  // z first, then x, then y
    int cx = cosq(rx), sx = sinq(rx), cy = cosq(ry), sy = sinq(ry), cz = cosq(rz), sz = sinq(rz); int *m = o->m;
    int sxsy = sx * sy >> 12, sxcy = sx * cy >> 12;
    m[0] = (cz * cy + sz * sxsy) >> 12; m[1] = sz * cx >> 12; m[2] = (-cz * sy + sz * sxcy) >> 12;
    m[3] = (-sz * cy + cz * sxsy) >> 12; m[4] = cz * cx >> 12; m[5] = (sz * sy + cz * sxcy) >> 12;
    m[6] = cx * sy >> 12; m[7] = -sx; m[8] = cx * cy >> 12;
    if (s != ONE) for (int i = 0; i < 9; i++) m[i] = m[i] * s >> 12;
    m[9] = p.x; m[10] = p.y; m[11] = p.z;
}
void m_yaw(Mtx *o, V3 p, int yaw, int s) { int c = cosq(yaw), n = sinq(yaw); if (s != ONE) { c = c * s >> 12; n = n * s >> 12; } *o = (Mtx){ { c, 0, -n, 0, s, 0, n, 0, c, p.x, p.y, p.z } }; }
void m_scale(Mtx *o, int sx, int sy, int sz) { for (int i = 0; i < 3; i++) { o->m[i] = mulq(o->m[i], sx); o->m[3 + i] = mulq(o->m[3 + i], sy); o->m[6 + i] = mulq(o->m[6 + i], sz); } }
void m_place(const Mtx *a, V3 v, V3 *o) { const int *m = a->m; o->x = m[9] + mulq(v.x, m[0]) + mulq(v.y, m[3]) + mulq(v.z, m[6]); o->y = m[10] + mulq(v.x, m[1]) + mulq(v.y, m[4]) + mulq(v.z, m[7]); o->z = m[11] + mulq(v.x, m[2]) + mulq(v.y, m[5]) + mulq(v.z, m[8]); }
// ------------------------------------------------------------------ the picture
static u32 nrm10(int x, int y, int z) { int l = sqrt32(x * x + y * y + z * z); if (l < 1) l = 1; return ((x * 511 / l) & 1023) | ((y * 511 / l) & 1023) << 10 | ((z * 511 / l) & 1023) << 20; }
// the DS turns a light by the matrix in force when it is set: back to the camera first, or it turns with whatever was drawn last
void e_light(int slot, int x, int y, int z, u32 rgb) { gx_wait(); MATRIX_RESTORE = 0; GFX_LIGHT_VECTOR = nrm10(x, y, z) | slot << 30; GFX_LIGHT_COLOR = COL5(rgb) | slot << 30; }
void e_amb(u32 d, u32 a) { gx_wait(); GFX_DIFFUSE_AMBIENT = COL5(d) | BIT(15) | COL5(a) << 16; GFX_SPECULAR_EMISSION = 0; }
void e_toon(const u16 *t) { for (int i = 0; i < 32; i++) GFX_TOON_TABLE[i] = t[i]; }
void e_edges(const u16 *c) { for (int i = 0; i < 8; i++) GFX_EDGE_TABLE[i] = c[i]; }
static int fogon;
void e_fog(u32 rgb, int start, int end, int max) {
    fogon = end > 0; if (!fogon) { glDisable(GL_FOG); return; }
    int span = (end - start) >> 9, sh = 10;               // the unit is 1/8
    while (sh > 1 && (0x400 >> sh) * 32 < span) sh--;
    glFogShift(sh); glFogOffset(start >> 9);
    for (int i = 0; i < 32; i++) GFX_FOG_TABLE[i] = MIN(max, i * (0x400 >> sh) * max / span);
    GFX_FOG_COLOR = COL5(rgb) | 31 << 16; glEnable(GL_FOG);
}
static void load43(const int *m) { for (int i = 0; i < 12; i++) MATRIX_LOAD4x3 = m[i]; }
void e_begin(void) {
    int cy = cosq(cam.yaw), sy = sinq(cam.yaw), cp = cosq(cam.pitch), sp = sinq(cam.pitch); int t = cam.tanv, a, b;
    // yaw 0 looks along -z; positive pitch looks down
    int r[9] = { cy, -(sy * sp >> 12), sy * cp >> 12, 0, cp, sp, -sy, -(cy * sp >> 12), cy * cp >> 12 };
    int n = cam.near, f = cam.far; eye = cam.eye; tanh_ = t * 4 / 3; bound = -2; e_polys = 0;
    for (int i = 0; i < 9; i++) camrot.m[i] = r[i];
    camrot.m[9] = camrot.m[10] = camrot.m[11] = 0;
    gx_wait(); GFX_VIEWPORT = 0 | 0 << 8 | 255 << 16 | 191 << 24;
    GFX_CONTROL = (GFX_CONTROL & ~0x3000);
    MATRIX_CONTROL = GL_PROJECTION;
    MATRIX_LOAD4x4 = divf32(ONE, tanh_); MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = 0;
    MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = divf32(ONE, t); MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = 0;
    a = -divf32(f + n, f - n); b = -(int)(((s64)2 * f * n) / (f - n));
    MATRIX_LOAD4x4 = cam.shiftx; MATRIX_LOAD4x4 = cam.shifty; MATRIX_LOAD4x4 = a; MATRIX_LOAD4x4 = -ONE;
    MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = b; MATRIX_LOAD4x4 = 0;
    MATRIX_CONTROL = GL_MODELVIEW; load43(camrot.m); MATRIX_STORE = 0;
}
int e_lim = 2000, e_usep, e_usev;                                         // how much may be asked for: follows what the DS could really keep (2048 faces, 6144 corners)
void e_end(void) { gx_wait(); while (GFX_STATUS & BIT(27)); int p = GFX_POLYGON_RAM_USAGE, v = GFX_VERTEX_RAM_USAGE; if (p > 1960 || v > 5850) e_lim = MAX(1000, MIN(e_lim, e_polys) * 13 / 16); else if (p > 1820 || v > 5400) e_lim = MAX(1200, MIN(e_lim, e_polys) * 15 / 16); else if (p < 1600 && v < 4700 && e_lim < e_polys + 300) e_lim += 8; e_usep = p; e_usev = v; GFX_FLUSH = GL_WBUFFERING | GL_TRANS_MANUALSORT; }
void e_poly(int alpha, int id, int fl) {
    gx_wait(); GFX_POLY_FORMAT = (fl & F_FLAT ? 0 : POLY_FORMAT_LIGHT0 | POLY_FORMAT_LIGHT1) | (fl & F_TWO ? POLY_CULL_NONE : fl & F_MIRROR ? POLY_CULL_FRONT : POLY_CULL_BACK) | (fl & F_FOG && fogon ? POLY_FOG : 0) | POLY_ALPHA(alpha) | POLY_ID(id) | (alpha < 31 ? 0 : 1 << 11);
}
static inline void mult43(const int *m) { for (int i = 0; i < 12; i++) MATRIX_MULT4x3 = m[i]; }
void e_world(const Mtx *w) {
    gx_wait(); MATRIX_RESTORE = 0; for (int i = 0; i < 9; i++) MATRIX_MULT4x3 = w->m[i];
    MATRIX_MULT4x3 = w->m[9] - eye.x; MATRIX_MULT4x3 = w->m[10] - eye.y; MATRIX_MULT4x3 = w->m[11] - eye.z;
}
static inline void scale3(int s) { if (s != ONE) { MATRIX_SCALE = s; MATRIX_SCALE = s; MATRIX_SCALE = s; } }
void e_part(const Model *m, int n) { e_list((const u32 *)m + m->tab[n * 2], m->tab[n * 2 + 1]); }
void e_model(const Model *m, int t, const Mtx *w, int id, int alpha, int fl) { e_poly(alpha, id, fl); e_bind(t); e_world(w); scale3(m->scale); e_part(m, 0); e_polys += m->polys; }
// ------------------------------------------------------------------ animation
static const u32 *animtab(const Model *m, int a) { return m->tab + m->nlists * 2 + a * 2; }
static DTCM_BSS s16 pose[NBONE][12];
// heads over: turns a whole pose about the middle of the body. Going from one pose to one that lies the other way round, the body turns; mixed number by number it would be pressed flat on the way
static int tilt(const s16 *m) { int y = -m[7], z = m[8], ay = ABS(y), az = ABS(z), a; if (!ay && !az) return 0; a = MIN(ay, az) * 4096 / MAX(ay, az); a = a * (5344 - (a * 1248 >> 12)) >> 12; if (ay > az) a = 8192 - a; if (z < 0) a = 16384 - a; return y < 0 ? -a : a; }
static void tip(s16 (*p)[12], int n, int a) { int c = cosq(a), s = sinq(a); for (; n--; p++) for (int k = 0; k < 4; k++) { s16 *v = *p + k * 3; int o = k == 3 ? 2600 : 0, y = v[1] - o, z = v[2]; v[1] = ((y * c - z * s) >> 12) + o; v[2] = (y * s + z * c) >> 12; } }
static ITCM_CODE ARM_CODE void getpose(const Actor *a, s16 *o) {
    const Model *m = a->m; const u32 *t = animtab(m, a->anim); int n = t[1] & 0xffff, loop = t[1] >> 16 & 1, f = a->pos >> 8, k = a->pos & 255, len = m->nb * 12; const s16 *F = (const s16 *)((const u32 *)m + t[0]);
    int g = f + 1; if (f >= n) f = loop ? f % n : n - 1; if (g >= n) g = loop ? 0 : n - 1;
    const s16 *p = F + f * len, *q = F + g * len;
    for (int i = 0; i < len; i++) o[i] = p[i] + ((q[i] - p[i]) * k >> 8);
    if (a->blend > 0 && a->from) { const s16 *z = a->from[0]; int w = a->blend * 256 / a->blen; static s16 zz[NBONE][12]; if (a->turn) { memcpy(zz, z, len * 2); tip(zz, m->nb, -a->turn); z = zz[0]; } for (int i = 0; i < len; i++) o[i] += (z[i] - o[i]) * w >> 8; if (a->turn) tip((s16 (*)[12])o, m->nb, a->turn * w >> 8); }
}
int a_grown;
void a_reset(Actor *a, int n) { for (; n--; a++) { s16 (*f)[12] = a->from; memset(a, 0, sizeof *a); a->from = f; } }
void a_play(Actor *a, int anim, int blend) {
    if (a->anim == anim) return;
    if (!a->from) a->from = calloc(NBONE, 24);            // room for any model: an actor may become somebody else
    if (a->bones != a->m->nb) { if (a->bones && a->bones < a->m->nb) a_grown++; if (a->bones) blend = 0; a->bones = a->m->nb; }
    if (blend && a->from) { getpose(a, pose[0]); memcpy(a->from, pose, a->m->nb * 24); }
    a->anim = anim; a->pos = 0; a->blend = 0; a->turn = 0;
    if (blend && a->from) { getpose(a, pose[0]); int t = tilt(a->from[0]) - tilt(pose[0]); t = (s16)(t * 2) >> 1; if (ABS(t) > 4700) a->turn = t; }
    a->blend = a->blen = blend;
}
int a_step(const Actor *a) { return a->pos >> (8 - (animtab(a->m, a->anim)[1] >> 20)); }      // how many steps of the game the move has run
void a_at(Actor *a, int anim, int step) { a->anim = anim < 0 ? a->m->nanim + anim : anim; a->blend = 0; a->pos = step << (8 - (animtab(a->m, a->anim)[1] >> 20)); }
void a_tick(Actor *a, int sp) { u32 t = animtab(a->m, a->anim)[1]; int n = (t & 0xffff) << 8; if (t >> 20) sp = sp + (sp > 0) >> 1; a->pos += sp; if (t >> 16 & 1) { while (a->pos >= n) a->pos -= n; while (a->pos < 0) a->pos += n; } else if (a->pos > n - 256) a->pos = n - 256; if (a->blend > 0) a->blend--; }
int a_done(const Actor *a) { u32 t = animtab(a->m, a->anim)[1]; return !(t >> 16 & 1) && a->pos >= ((int)(t & 0xffff) - 1) << 8; }
void a_bone(const Actor *a, const Mtx *w, int b, V3 at, V3 *o) {
    getpose(a, pose[0]); const s16 *m = pose[b]; V3 q = { m[9] + ((at.x * m[0] + at.y * m[3] + at.z * m[6]) >> 12), m[10] + ((at.x * m[1] + at.y * m[4] + at.z * m[7]) >> 12), m[11] + ((at.x * m[2] + at.y * m[5] + at.z * m[8]) >> 12) }; m_place(w, q, o);
}
ITCM_CODE void e_actor(Actor *a, int t, const Mtx *w, int id, int alpha, int fl) {
    const Model *m = a->m; getpose(a, pose[0]); e_poly(alpha, id, fl); e_bind(t); e_world(w); MATRIX_STORE = 1;
    for (int i = 0; i < m->nb; i++) { const s16 *p = pose[i]; MATRIX_RESTORE = 1; for (int k = 0; k < 12; k++) MATRIX_MULT4x3 = p[k]; scale3(m->scale); MATRIX_STORE = i + 2; }
    e_part(m, 0); e_polys += m->polys;
}
// soft light from the upper left, a cool fill from below
void e_soft(u32 key, u32 fill) { e_light(0, 1700, -3000, -2300, key); e_light(1, -1500, 2600, -2000, fill); e_amb(0xa0a0a0, 0x707078); }
// ------------------------------------------------------------------ sprites in the world
void e_vtx(int x, int y, int z) { GFX_VERTEX16 = (x & 0xffff) | y << 16; GFX_VERTEX16 = z & 0xffff; }
static void toview(V3 p, V3 *o) { const int *r = camrot.m; p.x -= eye.x; p.y -= eye.y; p.z -= eye.z; o->x = mulq(p.x, r[0]) + mulq(p.y, r[3]) + mulq(p.z, r[6]); o->y = mulq(p.x, r[1]) + mulq(p.y, r[4]) + mulq(p.z, r[7]); o->z = mulq(p.x, r[2]) + mulq(p.y, r[5]) + mulq(p.z, r[8]); }
int e_seen(V3 p, int r) {
    V3 q; toview(p, &q); int z = -q.z; if (z < -r || z > cam.far + r) return 0;
    int hx = mulq(z, tanh_) + r + (r >> 1), hy = mulq(z, cam.tanv) + r + (r >> 1); q.x -= mulq(z, mulq(cam.shiftx, tanh_)); q.y -= mulq(z, mulq(cam.shifty, cam.tanv));
    if (ABS(q.x) > hx || ABS(q.y) > hy) return 0;
    return MAX(z, 1);
}
int e_inset, e_half;                                                      // e_inset: how far a cell is read inside its rim, or lines of its neighbours show; pictures shown dot for dot are read in the middle of their dots, or a neighbour shows at the rim
void e_quad(V3 p, int w, int h, int u0, int v0, int u1, int v1, int rot, u32 col, int alpha, int id) {
    if (alpha < 1) return;
    V3 q; toview(p, &q); if (q.z > -cam.near) return;
    int c = cosq(rot), s = sinq(rot); e_poly(alpha, id, F_FLAT | F_TWO);
    int m[12] = { mulq(w, c), mulq(w, s), 0, -mulq(h, s), mulq(h, c), 0, 0, 0, ONE, q.x, q.y, q.z }; load43(m);
    GFX_COLOR = COL5(col); GFX_BEGIN = GL_QUADS;
    int ku = u1 > u0 ? e_half : -e_half, kv = v1 > v0 ? e_half : -e_half; u0 = (u0 << 4) + ku; u1 = (u1 << 4) + ku; v0 = (v0 << 4) + kv; v1 = (v1 << 4) + kv; if (e_inset) u0 += u1 > u0 ? e_inset : -e_inset, u1 -= u1 > u0 ? e_inset : -e_inset, v0 += e_inset, v1 -= e_inset;
    GFX_TEX_COORD = TEXTURE_PACK(u0, v1); e_vtx(-2048, -2048, 0); GFX_TEX_COORD = TEXTURE_PACK(u1, v1); e_vtx(2048, -2048, 0);
    GFX_TEX_COORD = TEXTURE_PACK(u1, v0); e_vtx(2048, 2048, 0); GFX_TEX_COORD = TEXTURE_PACK(u0, v0); e_vtx(-2048, 2048, 0);
}
// ------------------------------------------------------------------ the machine
void (*e_hook)(void);
static void on_vbl(void) { vbl++; tapped |= keysCurrent(); if (e_hook) e_hook(); }
void e_init(void) {
    powerOn(POWER_ALL); lcdMainOnTop(); irqSet(IRQ_VBLANK, on_vbl); irqEnable(IRQ_VBLANK);
    glInit(); glEnable(GL_TEXTURE_2D | GL_BLEND | GL_ANTIALIAS); glDisable(GL_OUTLINE); glSetOutlineColor(0, 0);
    vramSetBankA(VRAM_A_TEXTURE_SLOT0); vramSetBankB(VRAM_B_TEXTURE_SLOT1); vramSetBankE(VRAM_E_TEX_PALETTE);
    GFX_CLEAR_COLOR = 0 | 63 << 24; GFX_CLEAR_DEPTH = GL_MAX_DEPTH; GFX_ALPHA_TEST = 0; bound = -2;
}
void e_input(void) {
    scanKeys(); u32 h = (keysCurrent() | tapped) & ~KEY_LID, p = held; tapped = 0; held = h; down = h & ~p; int t = theld; theld = !!(keysCurrent() & KEY_TOUCH); tdown = theld && !t;
    if (theld) { touchPosition q; touchRead(&q); if (q.px || q.py) { tx = q.px; ty = q.py; } }
}
void e_vsync(int n) { static int last; do swiWaitForVBlank(); while (vbl - last < n); last = vbl; tintshow(); }
