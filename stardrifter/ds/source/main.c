// Stardrifter: Nintendo DS renderer, touch-screen rasteriser and platform glue.
#include <nds.h>
#include <fat.h>
#include <stdio.h>
#include <stdlib.h>
#include "../../common/game.h"

extern const u8 planet0_bin[], planet1_bin[], planet2_bin[], planet3_bin[], planet4_bin[], planet5_bin[], models_bin[], icons_bin[];
extern u8 textures_bin[], textures_end[];
void snd_init(void);
void snd_tick(void);

int TOP_W = 256;
#define FX(v) ((int)((v) * 4096.0f))
#define COL5(c) ((((c) >> 19) & 31) | (((c) >> 11) & 31) << 5 | (((c) >> 3) & 31) << 10)

// ------------------------------------------------------------------ geometry engine access: lists stream by DMA while the CPU works on
static inline void gx_wait(void) { while (DMA_CR(0) & DMA_BUSY); }
static void gx_list(const u32 *p, int words) {
    gx_wait();
    if (!words) return;
    while (GFX_STATUS & BIT(27) && !(GFX_STATUS & BIT(25)));
    DMA_SRC(0) = (u32)p;
    DMA_DEST(0) = (u32)&GFX_FIFO;
    DMA_CR(0) = DMA_FIFO | words;
}
static inline void polyfmt(int alpha, u32 flags) { gx_wait(); GFX_POLY_FORMAT = POLY_ALPHA(alpha) | flags; }

// ------------------------------------------------------------------ textures: one linear upload to banks A, B and D
enum { T_ATLAS = 24, T_FOL, T_FX, T_FONT, T_LOGO, T_GLOBE, T_COUNT = T_GLOBE + 6 };
typedef struct { u16 w, h, fmt, ncol; u32 len; } TexHdr;
static struct { u32 fmt, pal; } tex[T_COUNT + 5];
static u8 soft[2][64 * 64];                           // smooth glow and halo: one quarter each, mirrored by the hardware
static u8 fontpx[256 * 128], fxpx[128 * 128];
static int bound = -1;
static u16 *icon_vram[3];
static int toast_loaded = -1, toast_want = -1;

static inline int l2(int n) { int k = 0; while ((8 << k) < n) k++; return k; }
int tex_used;
static void bind(int t) {
    if (t == bound) return;
    gx_wait();
    GFX_TEX_FORMAT = t < 0 ? 0 : tex[t].fmt;
    if (t >= 0) GFX_PAL_FORMAT = tex[t].pal;
    bound = t;
}
static void copy16(u16 *d, const void *s, int bytes) { const u16 *q = s; for (int i = 0; i < bytes / 2; i++) d[i] = q[i]; }

static void icon_scale(int icon, int size, u16 *out, int stride);
static void load_textures(void) {
    vramSetBankA(VRAM_A_LCD); vramSetBankB(VRAM_B_LCD); vramSetBankD(VRAM_D_LCD); vramSetBankE(VRAM_E_LCD);
    const u32 *off = (const u32 *)textures_bin + 1;
    u32 at = 0, pat = 0;
    for (int i = 0; i < T_COUNT; i++) {
        const TexHdr *h = (const TexHdr *)(textures_bin + off[i]);
        if (!h->w) { tex[i] = tex[i - 20]; continue; }
        const u8 *pal = (const u8 *)(h + 1), *px = pal + ((h->ncol * 2 + 3) & ~3);
        for (u32 k = 0; k < h->len;) {                // A and B are contiguous, D follows
            u32 a = at + k, room = 0x20000 - (a & 0x1ffff), n = h->len - k < room ? h->len - k : room;
            u8 *d = (u8 *)(a < 0x20000 ? VRAM_A : a < 0x40000 ? VRAM_B : VRAM_D) + (a & 0x1ffff);
            copy16((u16 *)d, px + k, n);
            k += n;
        }
        copy16(VRAM_E + pat / 2, pal, h->ncol * 2);
        bool rep = i < 24 || i >= T_GLOBE;
        tex[i].fmt = at >> 3 | (rep ? BIT(16) | BIT(17) : 0) | l2(h->w) << 20 | l2(h->h) << 23 | h->fmt << 26 | (i == T_FOL || i == T_LOGO ? BIT(29) : 0) | 1 << 30;
        if (i % 4 != 3 || i >= 24) tex[i].fmt &= ~(3u << 30);   // only water scrolls through the texture matrix
        tex[i].pal = pat >> 4;
        if (i == T_FONT) memcpy(fontpx, px, sizeof fontpx);
        if (i == T_FX) memcpy(fxpx, px, sizeof fxpx);
        at = (at + h->len + 7) & ~7;
        pat = (pat + h->ncol * 2 + 15) & ~15;
    }
    extern int tex_used; tex_used = at;
    for (int k = 0; k < 2; k++) {
        static const u8 bay[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
        static u8 px[64 * 64];
        for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) {
            float r = sqrtf((x + .5f) * (x + .5f) + (y + .5f) * (y + .5f)) / 63, a = clampf(1 - r, 0, 1);
            a = k ? smoothf(1, .35f, r) : a * sqrtf(a) * (.8f + .2f * a);
            soft[k][y * 64 + x] = a * 255;
            int q = (int)(a * 31 * 16 + bay[y & 3][x & 3]) >> 4;
            px[y * 64 + x] = q << 3;
        }
        copy16(VRAM_D + (at & 0x1ffff) / 2, px, 4096);
        tex[T_COUNT + 3 + k].fmt = at >> 3 | 15 << 16 | l2(64) << 20 | l2(64) << 23 | 6u << 26;
        tex[T_COUNT + 3 + k].pal = tex[T_FX].pal;
        at += 4096;
    }
    at = 0x60000 - 0x2400;                           // the last 9 KB hold HUD icons
    for (int i = 0; i < 3; i++) {
        int n = i < 2 ? 16 : 64;
        icon_vram[i] = VRAM_D + (at & 0x1ffff) / 2;
        tex[T_COUNT + i].fmt = at >> 3 | l2(n) << 20 | l2(n) << 23 | 7u << 26;
        static u16 tmp[16 * 16];
        memset(tmp, 0, sizeof tmp);
        if (i < 2) { icon_scale(i ? ICON_CRYSTAL : ICON_HEART, 14, tmp, 16); copy16(icon_vram[i], tmp, 512); }
        at += n * n * 2;
    }
    vramSetBankA(VRAM_A_TEXTURE_SLOT0); vramSetBankB(VRAM_B_TEXTURE_SLOT1); vramSetBankD(VRAM_D_TEXTURE_SLOT2); vramSetBankE(VRAM_E_TEX_PALETTE);
}

// ------------------------------------------------------------------ frame setup
static Camera cam;
static int rotm[9];                                   // view rotation, Q12, column by column
static int eyeq[3];                                   // eye position, Q8
static float tanx;
static int polyid;
static u32 fogbit;
static void load43(int a, int b, int c, int d, int e, int f, int g, int h, int i, int x, int y, int z) {
    gx_wait();
    MATRIX_LOAD4x3 = a; MATRIX_LOAD4x3 = b; MATRIX_LOAD4x3 = c; MATRIX_LOAD4x3 = d; MATRIX_LOAD4x3 = e; MATRIX_LOAD4x3 = f;
    MATRIX_LOAD4x3 = g; MATRIX_LOAD4x3 = h; MATRIX_LOAD4x3 = i; MATRIX_LOAD4x3 = x; MATRIX_LOAD4x3 = y; MATRIX_LOAD4x3 = z;
}
static void load_rot(void) { load43(rotm[0], rotm[1], rotm[2], rotm[3], rotm[4], rotm[5], rotm[6], rotm[7], rotm[8], 0, 0, 0); }
static u32 nrm10(V3 v) { v = nrm(v); return ((int)(v.x * 511) & 1023) | ((int)(v.y * 511) & 1023) << 10 | ((int)(v.z * 511) & 1023) << 20; }
static u32 dimc(u32 c, int k) { return ((c >> 16 & 255) * k >> 8) << 16 | ((c >> 8 & 255) * k >> 8) << 8 | ((c & 255) * k >> 8); }

void r_begin(const Camera *c, const Env *e) {
    cam = *c;
    V3 b = mul(c->f, -1);
    rotm[0] = FX(c->r.x); rotm[1] = FX(c->u.x); rotm[2] = FX(b.x);
    rotm[3] = FX(c->r.y); rotm[4] = FX(c->u.y); rotm[5] = FX(b.y);
    rotm[6] = FX(c->r.z); rotm[7] = FX(c->u.z); rotm[8] = FX(b.z);
    eyeq[0] = c->eye.x * 256; eyeq[1] = c->eye.y * 256; eyeq[2] = c->eye.z * 256;
    float t = tanf(c->fov * 3.14159265f / 360);
    tanx = t * 4 / 3;
    gx_wait();
    bound = -2;
    polyid = 1;
    glMatrixMode(GL_PROJECTION);
    {   // perspective with a W-buffer: w is the distance along the view axis
        float n = c->near, f = c->far;
        MATRIX_LOAD4x4 = FX(1 / tanx); for (int i = 0; i < 4; i++) MATRIX_LOAD4x4 = 0;
        MATRIX_LOAD4x4 = FX(1 / t); for (int i = 0; i < 4; i++) MATRIX_LOAD4x4 = 0;
        MATRIX_LOAD4x4 = FX(-(f + n) / (f - n)); MATRIX_LOAD4x4 = -4096; MATRIX_LOAD4x4 = 0; MATRIX_LOAD4x4 = 0;
        MATRIX_LOAD4x4 = FX(-2 * f * n / (f - n)); MATRIX_LOAD4x4 = 0;
    }
    glMatrixMode(GL_MODELVIEW);
    load_rot();
    MATRIX_STORE = 0;
    GFX_LIGHT_VECTOR = nrm10(mul(e->sun, -1)) | 0u << 30;
    GFX_LIGHT_COLOR = COL5(dimc(e->sunc, 176)) | 0u << 30;
    GFX_LIGHT_VECTOR = nrm10(mul(cam.eye.x == cam.eye.x ? G.cup : e->sun, -1)) | 1u << 30;
    GFX_LIGHT_COLOR = COL5(dimc(e->skyc, 168)) | 1u << 30;
    u32 cc = COL5(e->clear);
    GFX_CLEAR_COLOR = cc | 31 << 16 | 63 << 24;
    GFX_CLEAR_DEPTH = GL_MAX_DEPTH;
    fogbit = 0;
    if (e->fog1 > 0) {
        int span = e->fog1 - e->fog0, sh = 10;       // fog distance unit: 1/8 world unit
        while (sh > 1 && (0x400 >> sh) * 32 < span * 8) sh--;
        glFogShift(sh);
        glFogOffset(e->fog0 * 8);
        float per = (0x400 >> sh) / 8.0f;
        for (int i = 0; i < 32; i++) { float k = clampf(i * per / span, 0, 1); GFX_FOG_TABLE[i] = (int)(k * k * (3 - 2 * k) * 122); }
        GFX_FOG_COLOR = COL5(e->fog) | 31 << 16;
        glEnable(GL_FOG);
        fogbit = POLY_FOG;
    } else glDisable(GL_FOG);
}

static inline void vtx(int x, int y, int z) { GFX_VERTEX16 = (x & 0xffff) | y << 16; GFX_VERTEX16 = z & 0xffff; }

void r_sky(u32 top, u32 haze, V3 up) {
    static const s16 el[5] = { -36, -3, 14, 38, 90 }, mixk[5] = { 0, 0, 90, 190, 256 };
    V3 t = tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up), b = cross(up, t);
    bind(-1);
    polyfmt(31, POLY_CULL_NONE);
    load_rot();
    MATRIX_MULT4x3 = FX(b.x); MATRIX_MULT4x3 = FX(b.y); MATRIX_MULT4x3 = FX(b.z);
    MATRIX_MULT4x3 = FX(up.x); MATRIX_MULT4x3 = FX(up.y); MATRIX_MULT4x3 = FX(up.z);
    MATRIX_MULT4x3 = FX(t.x); MATRIX_MULT4x3 = FX(t.y); MATRIX_MULT4x3 = FX(t.z);
    MATRIX_MULT4x3 = 0; MATRIX_MULT4x3 = 0; MATRIX_MULT4x3 = 0;
    MATRIX_SCALE = 280 << 12; MATRIX_SCALE = 280 << 12; MATRIX_SCALE = 280 << 12;
    u32 col[5];
    for (int i = 0; i < 5; i++) {
        int k = mixk[i];
        col[i] = COL5((((haze & 0xff00ff) * (256 - k) + (top & 0xff00ff) * k) >> 8 & 0xff00ff) | (((haze & 0xff00) * (256 - k) + (top & 0xff00) * k) >> 8 & 0xff00));
    }
    for (int i = 0; i < 4; i++) {
        int c0 = cosLerp(el[i] * 32768 / 360), s0 = sinLerp(el[i] * 32768 / 360), c1 = cosLerp(el[i + 1] * 32768 / 360), s1 = sinLerp(el[i + 1] * 32768 / 360);
        GFX_BEGIN = GL_QUAD_STRIP;
        for (int a = 0; a <= 10; a++) {
            int x = sinLerp(a * 3277), z = cosLerp(a * 3277);
            GFX_COLOR = col[i + 1]; vtx(x * c1 >> 12, s1, z * c1 >> 12);
            GFX_COLOR = col[i]; vtx(x * c0 >> 12, s0, z * c0 >> 12);
        }
    }
}

// ------------------------------------------------------------------ models
typedef struct { float scale, radius; u32 polys, len1, len2, pad; } ModelHdr;
static inline const ModelHdr *model(int id) { return (const ModelHdr *)(models_bin + ((const u32 *)models_bin)[id + 1]); }
#define LIT (POLY_FORMAT_LIGHT0 | POLY_FORMAT_LIGHT1)
static void model_lists(const ModelHdr *h, int alpha, bool mirror) {
    const u32 *d = (const u32 *)(h + 1);
    if (h->len1) {
        polyfmt(alpha, LIT | (mirror ? POLY_CULL_FRONT : POLY_CULL_BACK) | fogbit | POLY_ID(alpha < 31 ? 50 : 0));
        bind(T_ATLAS);
        gx_list(d, h->len1);
    }
    if (h->len2) {
        polyfmt(alpha, LIT | POLY_CULL_NONE | fogbit);
        bind(T_FOL);
        gx_list(d + h->len1, h->len2);
    }
}
void r_model(int id, const Xf *m, float s, int flags, float alpha) {
    const ModelHdr *h = model(id);
    V3 p = sub(m->p, cam.eye);
    int k = FX(s * h->scale);
    gx_wait();
    MATRIX_RESTORE = 0;
    MATRIX_MULT4x3 = FX(m->r.x); MATRIX_MULT4x3 = FX(m->r.y); MATRIX_MULT4x3 = FX(m->r.z);
    MATRIX_MULT4x3 = FX(m->u.x); MATRIX_MULT4x3 = FX(m->u.y); MATRIX_MULT4x3 = FX(m->u.z);
    MATRIX_MULT4x3 = FX(m->f.x); MATRIX_MULT4x3 = FX(m->f.y); MATRIX_MULT4x3 = FX(m->f.z);
    MATRIX_MULT4x3 = FX(p.x); MATRIX_MULT4x3 = FX(p.y); MATRIX_MULT4x3 = FX(p.z);
    MATRIX_SCALE = flags & RF_MIRROR ? -k : k; MATRIX_SCALE = k; MATRIX_SCALE = k;
    model_lists(h, alpha >= 1 ? 31 : (int)(alpha * 30) + 1, flags & RF_MIRROR);
}

// ------------------------------------------------------------------ sprites and quads
static bool fxbegin(int fx, u32 rgb, float alpha) {
    int a = (int)(alpha * 31.5f);
    if (a < 1) return false;
    if (a > 31) a = 31;
    polyid = polyid >= 60 ? 1 : polyid + 1;
    bind(fx == FX_WHITE ? -1 : fx == FX_GLOW ? T_COUNT + 3 : fx == FX_HALO ? T_COUNT + 4 : T_FX);
    polyfmt(a == 31 ? 30 : a, POLY_CULL_NONE | POLY_ID(polyid));
    GFX_COLOR = COL5(rgb);
    return true;
}
static void quad_uv(int fx) {
    int u = (fx & 3) * 32 * 16 + 8, v = (fx >> 2) * 32 * 16 + 8, n = 31 * 16;
    if (fx == FX_GLOW || fx == FX_HALO) u = v = -1023, n = 2046;
    GFX_BEGIN = GL_QUADS;
    GFX_TEX_COORD = TEXTURE_PACK(u, v + n); vtx(-4096, -4096, 0);
    GFX_TEX_COORD = TEXTURE_PACK(u + n, v + n); vtx(4096, -4096, 0);
    GFX_TEX_COORD = TEXTURE_PACK(u + n, v); vtx(4096, 4096, 0);
    GFX_TEX_COORD = TEXTURE_PACK(u, v); vtx(-4096, 4096, 0);
}
void r_fx(V3 pos, float size, int fx, u32 rgb, float alpha) {
    V3 d = sub(pos, cam.eye);
    float z = dot(d, cam.f);
    if (z < .3f) return;
    float x = dot(d, cam.r), y = dot(d, cam.u);
    if (fabsf(x) > z * tanx + size || fabsf(y) > z * tanx * .76f + size) return;
    if (!fxbegin(fx, rgb, alpha)) return;
    int s = FX(size);
    load43(s, 0, 0, 0, s, 0, 0, 0, 4096, FX(x), FX(y), FX(-z));
    quad_uv(fx);
}
void r_quad(V3 pos, V3 up, float size, int fx, u32 rgb, float alpha) {
    if (!fxbegin(fx, rgb, alpha)) return;
    V3 t = tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up), b = cross(up, t), p = sub(pos, cam.eye);
    MATRIX_RESTORE = 0;
    MATRIX_MULT4x3 = FX(b.x * size); MATRIX_MULT4x3 = FX(b.y * size); MATRIX_MULT4x3 = FX(b.z * size);
    MATRIX_MULT4x3 = FX(t.x * size); MATRIX_MULT4x3 = FX(t.y * size); MATRIX_MULT4x3 = FX(t.z * size);
    MATRIX_MULT4x3 = FX(up.x); MATRIX_MULT4x3 = FX(up.y); MATRIX_MULT4x3 = FX(up.z);
    MATRIX_MULT4x3 = FX(p.x); MATRIX_MULT4x3 = FX(p.y); MATRIX_MULT4x3 = FX(p.z);
    quad_uv(fx);
}
void r_streak(V3 a, V3 b, float w, u32 rgb, float alpha) {
    V3 m = mul(add(a, b), .5f), h = mul(sub(b, a), .5f), v = sub(m, cam.eye);
    if (dot(sub(a, cam.eye), cam.f) < .5f || dot(sub(b, cam.eye), cam.f) < .5f) return;
    V3 s = mul(nrm(cross(h, v)), w);
    if (!fxbegin(FX_STREAK, rgb, alpha)) return;
    MATRIX_RESTORE = 0;
    MATRIX_MULT4x3 = FX(s.x); MATRIX_MULT4x3 = FX(s.y); MATRIX_MULT4x3 = FX(s.z);
    MATRIX_MULT4x3 = FX(h.x); MATRIX_MULT4x3 = FX(h.y); MATRIX_MULT4x3 = FX(h.z);
    MATRIX_MULT4x3 = 0; MATRIX_MULT4x3 = 0; MATRIX_MULT4x3 = 4096;
    MATRIX_MULT4x3 = FX(v.x); MATRIX_MULT4x3 = FX(v.y); MATRIX_MULT4x3 = FX(v.z);
    quad_uv(FX_STREAK);
}

// ------------------------------------------------------------------ list builder
static u32 lbuf[2600] ALIGN(32);
static int ln, lcmd, lslot;
static void lb_start(void) { ln = 0; lslot = 4; }
static void lb(int cmd, int n, u32 a, u32 b) {
    if (lslot == 4) { lcmd = ln++; lbuf[lcmd] = 0; lslot = 0; }
    lbuf[lcmd] |= cmd << (8 * lslot++);
    if (n > 0) lbuf[ln++] = a;
    if (n > 1) lbuf[ln++] = b;
}
// terrain lists live in the RAM the textures were loaded from, plus a heap block
static struct { u32 *p; int left; } arena[2];
static u32 *arena_put(int n) {
    for (int i = 0; i < 2; i++) if (arena[i].left >= n) {
        u32 *d = arena[i].p;
        memcpy(d, lbuf, n * 4);
        DC_FlushRange(d, n * 4);
        arena[i].p += n; arena[i].left -= n;
        return d;
    }
    return NULL;
}
static u32 *arena_base[2]; static int arena_size[2];

// ------------------------------------------------------------------ globe for distant planets
static u32 *globe_list; static int globe_len;
static void build_globe(void) {
    lb_start();
    int seg = 16, ring = 8;
    lb(FIFO_COLOR, 1, 0x7fff, 0);
    for (int j = 0; j < ring; j++) {
        lb(FIFO_BEGIN, 1, GL_QUAD_STRIP, 0);
        for (int i = 0; i <= seg; i++) for (int k = 0; k < 2; k++) {
            float la = 1.5707963f - (j + k) * 3.14159265f / ring, lo = -i * 6.2831853f / seg;
            int x = FX(cosf(la) * cosf(lo)), y = FX(sinf(la)), z = FX(cosf(la) * sinf(lo));
            lb(FIFO_TEX_COORD, 1, TEXTURE_PACK((seg - i) * 128 / seg * 16, (j + k) * 64 / ring * 16), 0);
            lb(FIFO_VERTEX16, 2, (x & 0xffff) | y << 16, z & 0xffff);
        }
    }
    globe_list = malloc(ln * 4);
    memcpy(globe_list, lbuf, ln * 4);
    DC_FlushRange(globe_list, ln * 4);
    globe_len = ln;
}
void r_globe(int i, V3 pos, float R) {
    V3 p = sub(pos, cam.eye);
    bind(T_GLOBE + i);
    polyfmt(31, POLY_CULL_BACK);
    MATRIX_RESTORE = 0;
    MATRIX_TRANSLATE = FX(p.x); MATRIX_TRANSLATE = FX(p.y); MATRIX_TRANSLATE = FX(p.z);
    MATRIX_SCALE = FX(R); MATRIX_SCALE = FX(R); MATRIX_SCALE = FX(R);
    gx_list(globe_list, globe_len);
}

// ------------------------------------------------------------------ planet terrain
#define NCH 6
#define NCHUNK (6 * NCH * NCH)
typedef struct { u32 *lod[3], *wat[2]; u16 len[3], wlen[2]; s16 dx, dy, dz; s16 cx, cy, cz; s16 ca, sa; } Chunk;   // direction Q12, centre Q8, horizon angle Q12
static Chunk chunk[NCHUNK];
static int building = NCHUNK, curp = -1;
static int gridx[97];                                 // unwarped grid coordinate, Q14
typedef struct { int m[12]; int q[3]; u16 r8, model; u8 tuft; } PropG;
static PropG *propg; static int npropg;

static void dirq(int f, int i, int j, int n, int r12, int out[3]) {   // out = direction * r, Q12
    int u = gridx[i * 48 / n], v = gridx[j * 48 / n];
    int c[3];
    for (int k = 0; k < 3; k++) c[k] = ((int)FACES[f][0][k] << 14) + (int)FACES[f][1][k] * u + (int)FACES[f][2][k] * v;
    u32 l2q = ((1 << 28) + u * u + v * v) >> 2;
    int l = sqrt32(l2q) << 1;                         // Q14 length
    int inv = div32(1 << 28, l);
    for (int k = 0; k < 3; k++) out[k] = ((c[k] * (inv >> 1)) >> 13) * r12 >> 14;
}
static const Planet *bp;
static int texk;                                       // texels per grid step x16; far detail levels stretch the texture so it does not shimmer
static void tvert(int f, int i, int j) {
    int n = 48, idx = (f * (n + 1) + j) * (n + 1) + i, o[3];
    int h = bp->height[idx];                          // (units + 8) * 2048
    int r12 = (int)(bp->h->R * 512) + ((h - 16384) >> 2);   // radius / 8 in Q12
    dirq(f, i, j, n, r12, o);
    lb(FIFO_COLOR, 1, ((const u16 *)bp->color)[idx], 0);
    lb(FIFO_TEX_COORD, 1, TEXTURE_PACK(i * texk, -j * texk), 0);
    lb(FIFO_VERTEX16, 2, (o[0] & 0xffff) | o[1] << 16, o[2] & 0xffff);
}
static void wvert(int f, int i, int j, int r12) {
    int o[3];
    dirq(f, i, j, 48, r12, o);
    float d = (o[0] * bp->h->sun.x + o[1] * bp->h->sun.y + o[2] * bp->h->sun.z) / r12;
    float k = curp == 4 ? 1 : .2f + .8f * smoothf(-.18f, .35f, d);
    u32 c = PINFO[curp].sea;
    int R = (c >> 16) * k, Gc = (c >> 8 & 255) * k, B = (c & 255) * fminf(1, k * 1.15f + .04f);
    lb(FIFO_COLOR, 1, RGB15(R >> 3, Gc >> 3, B >> 3), 0);
    lb(FIFO_TEX_COORD, 1, TEXTURE_PACK(i * 16 * 16, j * 16 * 16), 0);
    lb(FIFO_VERTEX16, 2, (o[0] & 0xffff) | o[1] << 16, o[2] & 0xffff);
}
static void build_chunk(int id) {
    int f = id / (NCH * NCH), cy = id / NCH % NCH, cx = id % NCH, n = 48, e = n / NCH, x0 = cx * e, y0 = cy * e;
    Chunk *c = &chunk[id];
    int hmax = 0, hmin = 65535;
    const u16 *H = bp->height + f * (n + 1) * (n + 1);
    for (int j = 0; j <= e; j++) for (int i = 0; i <= e; i++) { int h = H[(y0 + j) * (n + 1) + x0 + i]; if (h > hmax) hmax = h; if (h < hmin) hmin = h; }
    for (int l = 0; l < 3; l++) {
        int s = 1 << l;
        texk = l == 0 ? 512 : l == 1 ? 256 : 64;
        lb_start();
        for (int m = 0; m < 3; m++) {
            bool any = false;
            for (int j = 0; j < e; j += s) for (int i = 0; i < e;) {
                const u8 *mt = bp->mat + (f * n + y0 + j) * n + x0;
                if (mt[i] != m) { i += s; continue; }
                if (!any) { any = true; lb(FIFO_TEX_FORMAT, 1, tex[curp * 4 + m].fmt, 0); lb(FIFO_PAL_FORMAT, 1, tex[curp * 4 + m].pal, 0); }
                // strongly bent quads go out as two triangles, or the hardware would cull or distort them whole
                #define BENT(a) (abs(H[(y0 + j) * (n + 1) + x0 + (a)] + H[(y0 + j + s) * (n + 1) + x0 + (a) + s] - H[(y0 + j) * (n + 1) + x0 + (a) + s] - H[(y0 + j + s) * (n + 1) + x0 + (a)]) > 900)
                bool bent = BENT(i);
                lb(FIFO_BEGIN, 1, bent ? GL_TRIANGLE_STRIP : GL_QUAD_STRIP, 0);
                tvert(f, x0 + i, y0 + j + s); tvert(f, x0 + i, y0 + j);
                while (i < e && mt[i] == m && BENT(i) == bent) { i += s; tvert(f, x0 + i, y0 + j + s); tvert(f, x0 + i, y0 + j); }
            }
        }
        c->lod[l] = arena_put(ln);
        c->len[l] = c->lod[l] ? ln : 0;
    }
    int sea = (int)((bp->h->sea + 8) * 2048), r12 = (int)((bp->h->R + bp->h->sea) * 512);
    c->wlen[0] = c->wlen[1] = 0;
    if (bp->h->sea > -50 && hmin < sea) for (int l = 0; l < 2; l++) {
        int s = 2 << l;
        lb_start();
        for (int j = 0; j < e; j += s) for (int i = 0; i < e; i += s) {
            bool wet = false;
            for (int b = 0; b <= s && !wet; b++) for (int a = 0; a <= s; a++) if (H[(y0 + j + b) * (n + 1) + x0 + i + a] < sea) { wet = true; break; }
            if (!wet) continue;
            lb(FIFO_BEGIN, 1, GL_QUADS, 0);
            wvert(f, x0 + i, y0 + j, r12); wvert(f, x0 + i + s, y0 + j, r12); wvert(f, x0 + i + s, y0 + j + s, r12); wvert(f, x0 + i, y0 + j + s, r12);
        }
        c->wat[l] = arena_put(ln);
        c->wlen[l] = c->wat[l] ? ln : 0;
    }
    int o[3];
    dirq(f, x0 + e / 2, y0 + e / 2, n, 4096, o);
    c->dx = o[0]; c->dy = o[1]; c->dz = o[2];
    float top = bp->h->R + (hmax * (1.0f / 2048) - 8), mid = bp->h->R + ((hmax + hmin) * (.5f / 2048) - 8);
    c->cx = o[0] * mid / 16; c->cy = o[1] * mid / 16; c->cz = o[2] * mid / 16;
    float a = acosf(clampf(bp->h->R * .97f / top, -1, 1)) + .19f;
    c->ca = FX(cosf(a)); c->sa = FX(sinf(a));
}
void pl_load_planet(int i) {
    gx_wait();
    curp = i;
    bp = &planets[i];
    building = 0;
    for (int k = 0; k < 2; k++) { arena[k].p = arena_base[k]; arena[k].left = arena_size[k]; }
    npropg = bp->h->nprops;
}
bool pl_planet_ready(void) { return building >= NCHUNK + 1; }
static void build_step(void) {
    if (building > NCHUNK) return;
    if (building == NCHUNK) {
        for (int k = 0; k < npropg; k++) {
            const Prop *p = &bp->props[k];
            PropG *g = &propg[k];
            const ModelHdr *h = model(p->model);
            V3 up = p->dir, t = turn(tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up), up, p->yaw * .0245f);
            float s = p->scale * (1.0f / 64);
            Xf m = xf_make(mul(up, bp->h->R + planet_height(bp, up) - .04f), up, t);
            const float v[12] = { m.r.x, m.r.y, m.r.z, m.u.x, m.u.y, m.u.z, m.f.x, m.f.y, m.f.z, m.p.x, m.p.y, m.p.z };
            for (int q = 0; q < 12; q++) g->m[q] = FX(v[q]);
            for (int q = 0; q < 3; q++) g->q[q] = v[9 + q] * 256;
            g->r8 = h->radius * s * 256;
            g->model = p->model;
            g->tuft = h->len1 == 0;
        }
        building++;
        return;
    }
    for (int k = 0; k < 9 && building < NCHUNK; k++) build_chunk(building++);
}

static float propk = 1;
static int submitted;
static int vis[NCHUNK], nvis;
void r_terrain(const Planet *p, int index, V3 up, float alt, float t) {
    float R = p->h->R;
    int lod = alt < 13 ? 0 : alt < 50 ? 1 : 2;
    float A = acosf(clampf(R * .97f / (R + fmaxf(alt, .5f)), -1, 1));
    int cA = FX(cosf(A)), sA = FX(sinf(A));
    int ux = FX(up.x), uy = FX(up.y), uz = FX(up.z);
    int kx = FX(tanx), kr = FX(sqrtf(1 + tanx * tanx)), rad = 9 * 256;
    int maxz = (alt < 13 ? 54 : 400) * 256;
    load43(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    {
        V3 e = cam.eye;
        load43(FX(cam.r.x * 8), FX(cam.u.x * 8), FX(-cam.f.x * 8), FX(cam.r.y * 8), FX(cam.u.y * 8), FX(-cam.f.y * 8), FX(cam.r.z * 8), FX(cam.u.z * 8), FX(-cam.f.z * 8),
               FX(-dot(e, cam.r)), FX(-dot(e, cam.u)), FX(dot(e, cam.f)));
        MATRIX_STORE = 1;
    }
    nvis = 0;
    for (int i = 0; i < NCHUNK; i++) {
        Chunk *c = &chunk[i];
        int d = (c->dx * ux + c->dy * uy + c->dz * uz) >> 12;
        if (d < (cA * c->ca - sA * c->sa) >> 12) continue;
        int x = c->cx - eyeq[0], y = c->cy - eyeq[1], z = c->cz - eyeq[2];
        int vz = -((x * rotm[2] + y * rotm[5] + z * rotm[8]) >> 12);
        if (vz < -rad || vz > maxz) continue;
        int vx = (x * rotm[0] + y * rotm[3] + z * rotm[6]) >> 12;
        if (vx < 0) vx = -vx;
        if (vx > ((vz * kx + rad * kr) >> 12)) continue;
        int vy = (x * rotm[1] + y * rotm[4] + z * rotm[7]) >> 12;
        if (vy < 0) vy = -vy;
        if (vy > ((vz * (kx * 3 / 4) + rad * 5200) >> 12)) continue;
        vis[nvis++] = i;
    }
    polyfmt(31, POLY_CULL_BACK | fogbit);
    for (int i = 0; i < nvis; i++) { gx_list(chunk[vis[i]].lod[lod], chunk[vis[i]].len[lod]); submitted += 64 >> lod * 2; }
    bound = -2;
    if (alt > 26) return;
    // props: matrices are already in fixed point, the geometry engine does the rest
    load_rot();
    MATRIX_TRANSLATE = FX(-cam.eye.x); MATRIX_TRANSLATE = FX(-cam.eye.y); MATRIX_TRANSLATE = FX(-cam.eye.z);
    MATRIX_STORE = 2;
    int zm = (int)((alt < 13 ? 33 : 40) * propk * 256), zt = (int)(17 * propk * 256);
    for (int pass = 0; pass < 2; pass++) for (int i = 0; i < npropg; i++) {
        const PropG *g = &propg[i];
        if (g->tuft != pass) continue;
        int x = g->q[0] - eyeq[0], y = g->q[1] - eyeq[1], z = g->q[2] - eyeq[2];
        int vz = -((x * rotm[2] + y * rotm[5] + z * rotm[8]) >> 12);
        if (vz < -(int)g->r8 || vz > (pass ? zt : zm)) continue;
        int vx = (x * rotm[0] + y * rotm[3] + z * rotm[6]) >> 12;
        if (vx < 0) vx = -vx;
        if (vx > ((vz * kx + g->r8 * kr) >> 12)) continue;
        const ModelHdr *h = model(g->model);
        gx_wait();
        MATRIX_RESTORE = 2;
        for (int k = 0; k < 12; k++) MATRIX_MULT4x3 = g->m[k];
        int s = p->props[i].scale << 6;
        if (h->scale != 1) s = s * h->scale;
        MATRIX_SCALE = s; MATRIX_SCALE = s; MATRIX_SCALE = s;
        submitted += h->polys;
        model_lists(h, 31, false);
    }
}
void r_water(const Planet *p, V3 up, float alt, float t) {
    if (p->h->sea < -50) return;
    bool solid = curp == 2 || curp == 4;
    int l = alt < 50 ? 0 : 1;
    bind(curp * 4 + 3);
    glMatrixMode(GL_TEXTURE);
    MATRIX_IDENTITY = 0;
    if (curp != 2) { MATRIX_TRANSLATE = FX(t * (curp == 4 ? 2.2f : 3.5f)) & 0x3ffff; MATRIX_TRANSLATE = FX(sinf(t * .5f) * 5 + 8); MATRIX_TRANSLATE = 0; }
    glMatrixMode(GL_MODELVIEW);
    MATRIX_RESTORE = 1;
    polyfmt(solid ? 31 : 20, (curp == 4 && alt < 50 ? 0 : fogbit) | POLY_CULL_BACK | POLY_ID(62));
    for (int i = 0; i < nvis; i++) gx_list(chunk[vis[i]].wat[l], chunk[vis[i]].wlen[l]);
}

// ------------------------------------------------------------------ touch screen: 16-bit software canvas
static u16 canvas[256 * 192] ALIGN(32);
static int target_, cx0, cy0, cx1 = 256, cy1 = 192;
static u16 *subfb;
static int hudw;
void d_target(int b) {
    target_ = b;
    if (b) return;
    gx_wait();
    glMatrixMode(GL_PROJECTION);                      // HUD: screen position times w, so each layer can sit closer than the last
    static const s32 P[16] = { 4096, 0, 0, 0, 0, 4096, 0, 0, 0, 0, 0, -4096, 0, 0, 0, 0 };
    for (int i = 0; i < 16; i++) MATRIX_LOAD4x4 = P[i];
    glMatrixMode(GL_MODELVIEW);
    MATRIX_IDENTITY = 0;
    hudw = 1180;                                      // starts at w = 0.29, in front of the near plane
}
static inline u16 blend(u16 d, u32 s, int a) {        // a 0..32, packed 555 lerp
    u32 D = (d | d << 16) & 0x03e07c1f, S = (s | s << 16) & 0x03e07c1f;
    D = (D * 32 + (S - D) * a) >> 5 & 0x03e07c1f;
    return D | D >> 16 | 0x8000;
}
static int hud_layer(int alpha, u32 rgb) { hudw -= 5; polyid = polyid >= 60 ? 1 : polyid + 1; polyfmt(alpha, POLY_CULL_NONE | POLY_ID(polyid)); GFX_COLOR = COL5(rgb); return hudw; }
static inline void hv(int w, float x, float y) { vtx((int)((x - 128) * w * (1 / 128.f)), (int)((96 - y) * w * (1 / 96.f)), -w); }

void d_rect(int x, int y, int w, int h, u32 rgb, int a) {
    if (!target_) {
        a = a >> 3;
        if (a < 1 || w <= 0 || h <= 0) return;
        bind(-1);
        int k = hud_layer(a, rgb);
        GFX_BEGIN = GL_QUADS; hv(k, x, y); hv(k, x, y + h); hv(k, x + w, y + h); hv(k, x + w, y);
        return;
    }
    int x1 = x + w, y1 = y + h;
    if (x < cx0) x = cx0;
    if (y < cy0) y = cy0;
    if (x1 > cx1) x1 = cx1;
    if (y1 > cy1) y1 = cy1;
    u16 c = COL5(rgb) | 0x8000;
    a = (a + 4) >> 3;
    for (; y < y1; y++) { u16 *p = canvas + y * 256; if (a >= 31) for (int i = x; i < x1; i++) p[i] = c; else for (int i = x; i < x1; i++) p[i] = blend(p[i], c, a); }
}
void d_grad(int x, int y, int w, int h, u32 a, u32 b) {   // ordered dither hides the 15-bit steps
    static const u8 bay[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
    for (int j = 0; j < h; j++) {
        int Y = y + j;
        if (Y < cy0 || Y >= cy1) continue;
        int k = j * 256 / (h > 1 ? h - 1 : 1), r = ((a >> 16 & 255) * (256 - k) + (b >> 16 & 255) * k) >> 7, g = ((a >> 8 & 255) * (256 - k) + (b >> 8 & 255) * k) >> 7, l = ((a & 255) * (256 - k) + (b & 255) * k) >> 7;
        u16 pat[4];
        for (int i = 0; i < 4; i++) { int d = bay[Y & 3][i]; int R = (r + d) >> 4, g5 = (g + d) >> 4, B = (l + d) >> 4; pat[i] = RGB15(R > 31 ? 31 : R, g5 > 31 ? 31 : g5, B > 31 ? 31 : B) | 0x8000; }
        for (int i = x < cx0 ? cx0 : x; i < x + w && i < cx1; i++) canvas[Y * 256 + i] = pat[i & 3];
    }
}
static inline int glyph(int font, char ch, int *u, int *v, int *w, int *h) {
    int c = (u8)ch;
    if (font && c >= 'a' && c <= 'z') c -= 32;
    c -= 32;
    if (c < 0 || c >= (font ? 60 : 95)) c = 0;
    if (font) { *u = c % 15 * 17; *v = 60 + c / 15 * 17; *w = 17; *h = 17; } else { *u = c % 21 * 12; *v = c / 21 * 12; *w = 12; *h = 12; }
    return FONT_ADV[font][c];
}
int text_w(int font, const char *s) { int w = 0, a, b, c, d; for (; *s; s++) w += glyph(font, *s, &a, &b, &c, &d); return w; }
void d_text(int font, int x, int y, const char *s, u32 rgb) {
    int u, v, w, h;
    if (!target_) {
        bind(T_FONT);
        int k = hud_layer(30, rgb);
        GFX_BEGIN = GL_QUADS;
        for (; *s; s++) {
            int a = glyph(font, *s, &u, &v, &w, &h);
            if (a + 2 < w) w = a + 2;
            if (*s != ' ') {
                GFX_TEX_COORD = TEXTURE_PACK((u << 4) + 5, (v << 4) + 5); hv(k, x - 1, y);
                GFX_TEX_COORD = TEXTURE_PACK((u << 4) + 5, ((v + h) << 4) + 5); hv(k, x - 1, y + h);
                GFX_TEX_COORD = TEXTURE_PACK(((u + w) << 4) + 5, ((v + h) << 4) + 5); hv(k, x - 1 + w, y + h);
                GFX_TEX_COORD = TEXTURE_PACK(((u + w) << 4) + 5, (v << 4) + 5); hv(k, x - 1 + w, y);
            }
            x += a;
        }
        return;
    }
    static const u8 A[8] = { 0, 5, 9, 14, 18, 23, 28, 32 };
    u16 c = COL5(rgb) | 0x8000;
    for (; *s; s++) {
        int a = glyph(font, *s, &u, &v, &w, &h);
        if (x + w > cx0 && x - 1 < cx1) for (int j = 0; j < h; j++) {
            int Y = y + j;
            if (Y < cy0 || Y >= cy1) continue;
            const u8 *g = fontpx + (v + j) * 256 + u;
            u16 *p = canvas + Y * 256 + x - 1;
            for (int i = 0; i < w; i++) { int X = x - 1 + i, q = g[i] >> 5; if (q && X >= cx0 && X < cx1) p[i] = blend(p[i], c, A[q]); }
        }
        x += a;
    }
}
void d_fx(int fx, float cx, float cy, float w, float h, u32 rgb, int alpha, float rot) {
    float cs = rot ? cosf(rot) : 1, sn = rot ? sinf(rot) : 0;
    if (!target_) {
        alpha >>= 3;
        if (alpha < 1) return;
        bind(T_FX);
        int k = hud_layer(alpha > 30 ? 30 : alpha, rgb), u = (fx & 3) * 512 + 8, v = (fx >> 2) * 512 + 8, n = 496;
        static const s8 q[4][2] = { { -1, -1 }, { -1, 1 }, { 1, 1 }, { 1, -1 } };
        GFX_BEGIN = GL_QUADS;
        for (int i = 0; i < 4; i++) {
            float x = q[i][0] * w, y = q[i][1] * h;
            GFX_TEX_COORD = TEXTURE_PACK(q[i][0] > 0 ? u + n : u, q[i][1] > 0 ? v + n : v);
            hv(k, cx + x * cs - y * sn, cy + x * sn + y * cs);
        }
        return;
    }
    float ex = fabsf(w * cs) + fabsf(h * sn), ey = fabsf(w * sn) + fabsf(h * cs);
    int x0 = cx - ex, x1 = cx + ex + 1, y0 = cy - ey, y1 = cy + ey + 1;
    if (x0 < cx0) x0 = cx0;
    if (y0 < cy0) y0 = cy0;
    if (x1 > cx1) x1 = cx1;
    if (y1 > cy1) y1 = cy1;
    if (x0 >= x1 || y0 >= y1) return;
    int dux = cs * 16 / w * 65536, duy = sn * 16 / h * -65536, dvx = sn * 16 / w * 65536, dvy = cs * 16 / h * 65536;
    const u8 *src = fxpx + (fx >> 2) * 32 * 128 + (fx & 3) * 32;
    u16 c = COL5(rgb) | 0x8000;
    if (fx == FX_GLOW || fx == FX_HALO) {
        const u8 *q = soft[fx == FX_HALO];
        int kx = 64 * 65536 / w, ky = 64 * 65536 / h;
        static const u8 bay[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
        for (int y = y0; y < y1; y++) {
            int V = (int)(fabsf(y + .5f - cy) * ky) >> 16;
            if (V > 63) continue;
            u16 *p = canvas + y * 256;
            for (int x = x0; x < x1; x++) {
                int d = (x * 2 + 1 - (int)(cx * 2)), U = ((d < 0 ? -d : d) * (kx >> 1)) >> 16;
                if (U > 63) continue;
                int a = (((q[V * 64 + U] * alpha) >> 7) + bay[y & 3][x & 3]) >> 4;
                if (a) p[x] = blend(p[x], c, a > 32 ? 32 : a);
            }
        }
        return;
    }
    int u0 = (x0 + .5f - cx) * dux + (y0 + .5f - cy) * dvx + (16 << 16), v0 = (x0 + .5f - cx) * duy + (y0 + .5f - cy) * dvy + (16 << 16);
    for (int y = y0; y < y1; y++, u0 += dvx, v0 += dvy) {
        int u = u0, v = v0;
        u16 *p = canvas + y * 256 + x0;
        for (int x = x0; x < x1; x++, p++, u += dux, v += duy) {
            u32 U = u >> 16,V = v >> 16;
            if (U > 31 || V > 31) continue;
            int a = (src[V * 128 + U] >> 3) * alpha >> 8;
            if (a) *p = blend(*p, c, a + 1);
        }
    }
}
static void icon_scale(int icon, int size, u16 *out, int stride) {   // box filter from the 48x48 original
    const u16 *s = (const u16 *)icons_bin + icon * 48 * 48;
    int st = 48 * 256 / size, taps = size < 20 ? 4 : size < 36 ? 3 : 2;
    for (int y = 0; y < size; y++) for (int x = 0; x < size; x++) {
        int r = 0, g = 0, b = 0, n = 0;
        for (int j = 0; j < taps; j++) for (int i = 0; i < taps; i++) {
            int c = s[((y * st + (j * 2 + 1) * st / (taps * 2)) >> 8) * 48 + ((x * st + (i * 2 + 1) * st / (taps * 2)) >> 8)];
            if (c & 0x8000) r += c & 31, g += c >> 5 & 31, b += c >> 10 & 31, n++;
        }
        out[y * stride + x] = n * 2 >= taps * taps ? RGB15(r / n, g / n, b / n) | 0x8000 : 0;
    }
}
void d_icon(int icon, int x, int y, int size, bool shadow) {
    if (!target_) {
        int slot = icon == ICON_HEART && size < 20 ? 0 : icon == ICON_CRYSTAL && size < 20 ? 1 : 2;
        if (slot == 2 && toast_loaded != icon) { toast_want = icon; return; }
        int n = slot < 2 ? 14 : 36;
        bind(T_COUNT + slot);
        int k = hud_layer(31, 0xffffff);
        GFX_BEGIN = GL_QUADS;
        GFX_TEX_COORD = TEXTURE_PACK(5, 5); hv(k, x, y);
        GFX_TEX_COORD = TEXTURE_PACK(5, (n << 4) + 5); hv(k, x, y + size);
        GFX_TEX_COORD = TEXTURE_PACK((n << 4) + 5, (n << 4) + 5); hv(k, x + size, y + size);
        GFX_TEX_COORD = TEXTURE_PACK((n << 4) + 5, 5); hv(k, x + size, y);
        return;
    }
    if (x >= cx1 || y >= cy1 || x + size <= cx0 || y + size <= cy0) return;
    static u16 tmp[96 * 96];
    static int ci = -1, cs;
    if (ci != icon || cs != size) { icon_scale(icon, size, tmp, size); ci = icon; cs = size; }
    if (shadow) for (int j = 0; j < size; j++) for (int i = 0; i < size; i++) {
        int X = x + i + 1, Y = y + j + 1;
        if (tmp[j * size + i] && X >= cx0 && X < cx1 && Y >= cy0 && Y < cy1) canvas[Y * 256 + X] = blend(canvas[Y * 256 + X], 0x8400, 22);
    }
    for (int j = 0; j < size; j++) for (int i = 0; i < size; i++) {
        int X = x + i, Y = y + j;
        if (tmp[j * size + i] && X >= cx0 && X < cx1 && Y >= cy0 && Y < cy1) canvas[Y * 256 + X] = tmp[j * size + i];
    }
}
void d_logo(int x, int y) {
    bind(T_LOGO);
    int k = hud_layer(31, 0xffffff);
    GFX_BEGIN = GL_QUADS;
    GFX_TEX_COORD = TEXTURE_PACK(5, 5); hv(k, x, y);
    GFX_TEX_COORD = TEXTURE_PACK(5, (64 << 4) + 5); hv(k, x, y + 64);
    GFX_TEX_COORD = TEXTURE_PACK((256 << 4) + 5, (64 << 4) + 5); hv(k, x + 256, y + 64);
    GFX_TEX_COORD = TEXTURE_PACK((256 << 4) + 5, 5); hv(k, x + 256, y);
}
void d_globe(int x, int y) {
    for (int j = 0; j < GLOBE; j++) for (int i = 0; i < GLOBE; i++) {
        u16 c = globe_buf[j * GLOBE + i];
        int X = x + i, Y = y + j;
        if (c && X >= cx0 && X < cx1 && Y >= cy0 && Y < cy1) canvas[Y * 256 + X] = c;
    }
}
static void present(int y0, int y1) {
    DC_FlushRange(canvas + y0 * 256, (y1 - y0) * 512);
    dmaCopyWords(3, canvas + y0 * 256, subfb + y0 * 256, (y1 - y0) * 512);
}
static void ui_frame(void) {
    static int f, wait;
    int x, y, w, h;
    f = (f + 1) % 12;
    if (wait) wait--;
    if (ui_dirty && !wait) {
        ui_dirty = false;
        wait = 3;
        if (G.state == ST_GROUND) globe_rows(0, GLOBE);
        cx0 = cy0 = 0; cx1 = 256; cy1 = 192;
        ui_draw();
        present(0, 192);
        return;
    }
    if (!ui_live_rect(0, &x, &y, &w, &h)) return;
    if (G.state == ST_GROUND && f < 10) { globe_rows(f * 11, f * 11 + 11); return; }
    if (f != 11) return;
    cx0 = x; cy0 = y; cx1 = x + w; cy1 = y + h;
    ui_draw();
    present(cy0, cy1);
    cx0 = cy0 = 0; cx1 = 256; cy1 = 192;
}

// ------------------------------------------------------------------ saves: a file on flashcards with an SD card, otherwise the cartridge EEPROM/flash
static bool sd;
#ifdef DEBUG
int svq;
#endif
static u8 spi(u8 v) { REG_AUXSPIDATA = v; while (REG_AUXSPICNT & CARD_SPI_BUSY); return REG_AUXSPIDATA; }
static void sel(void) { REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE | CARD_SPI_HOLD; }
static void ee_read(int at, u8 *d, int n) {
    sel(); spi(3); spi(at >> 8); spi(at);
    while (n--) { if (!n) REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; *d++ = spi(0); }   // the last byte releases the chip
    REG_AUXSPICNT = 0;
}
static void ee_cmd(u8 c) { REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; spi(c); REG_AUXSPICNT = 0; }
static void ee_write(int at, const u8 *d, int n) {      // 32-byte pages
    while (n > 0) {
        int k = n < 32 ? n : 32;
        ee_cmd(6);
        sel(); spi(2); spi(at >> 8); spi(at);
        for (int i = 0; i < k; i++) { if (i == k - 1) REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; spi(d[i]); }
        REG_AUXSPICNT = 0;
        for (int t = 0; t < 2000; t++) { sel(); spi(5); REG_AUXSPICNT = CARD_ENABLE | CARD_SPI_ENABLE; int s = spi(0); REG_AUXSPICNT = 0; if (!(s & 1)) break; }
        at += k; d += k; n -= k;
    }
}
static void save_init(void) {
    sd = fatInitDefault();
    if (!sd) { u8 t; sysSetCardOwner(BUS_OWNER_ARM9); ee_read(0, &t, 1); }      // a one-byte read lets emulators recognise a 64 kbit chip
}
bool sv_load(void *p, int n) {
    if (sd) { FILE *f = fopen("/stardrifter.sav", "rb"); if (!f) return false; bool ok = fread(p, 1, n, f) == (size_t)n; fclose(f); return ok; }
    ee_read(0, p, n);
    return true;
}
void sv_save(const void *p, int n) {
    if (sd) { FILE *f = fopen("/stardrifter.sav", "wb"); if (f) { fwrite(p, 1, n, f); fclose(f); } return; }
    ee_write(0, p, n);
#ifdef DEBUG
    static u8 t[128]; ee_read(0, t, n); svq = memcmp(t, p, n) ? t[0] * 1000 + ((u8 *)p)[0] : 7777;
#endif
}

// ------------------------------------------------------------------ main loop
static volatile int vbl;
static volatile u32 tapped;                           // short taps between game frames still count
static void on_vblank(void) { vbl++; tapped |= keysCurrent(); }
#ifdef DEBUG
volatile u32 dbg[8] __attribute__((used));
#endif

int main(void) {
    powerOn(POWER_ALL);
    lcdMainOnTop();
    videoSetMode(MODE_0_3D);
    videoSetModeSub(MODE_5_2D);
    vramSetBankC(VRAM_C_SUB_BG);
    int bg = bgInitSub(3, BgType_Bmp16, BgSize_B16_256x256, 0, 0);
    subfb = bgGetGfxPtr(bg);
    irqSet(IRQ_VBLANK, on_vblank);
    glInit();
    load_textures();
    glEnable(GL_TEXTURE_2D | GL_ANTIALIAS | GL_BLEND);
    glViewport(0, 0, 255, 191);
    snd_init();
    save_init();
    const u8 *pd[6] = { planet0_bin, planet1_bin, planet2_bin, planet3_bin, planet4_bin, planet5_bin };
    int mp = 0;
    for (int i = 0; i < 6; i++) { planet_parse(&planets[i], pd[i], false); if (planets[i].h->nprops > mp) mp = planets[i].h->nprops; }
    propg = malloc(mp * sizeof(PropG));
    for (int i = 0; i <= 48; i++) gridx[i] = (int)(grid_unwarp(i / 24.0f - 1) * 16384 + (i > 24 ? .5f : -.5f));
    build_globe();
    arena_base[0] = (u32 *)(((u32)textures_bin + 31) & ~31); arena_size[0] = (textures_end - textures_bin) / 4 - 16;
    int sz = 1400 * 1024;                              // as much heap as is left, keeping a little spare
    void *hp;
    while (!(hp = malloc(sz + 24 * 1024)) && sz > 65536) sz -= 16 * 1024;
    arena_base[1] = hp; arena_size[1] = sz / 4;
    game_init();
    int last = vbl;
    while (1) {
        scanKeys();
        u32 h = keysHeld() | tapped, d = keysDown(), ph = in.held;
        tapped = 0;
        static const u16 K[12][2] = { { KEY_A, K_A }, { KEY_B, K_B }, { KEY_X, K_X }, { KEY_Y, K_Y }, { KEY_L, K_L }, { KEY_R, K_R }, { KEY_START, K_START }, { KEY_SELECT, K_SELECT }, { KEY_UP, K_UP }, { KEY_DOWN, K_DOWN }, { KEY_LEFT, K_LEFT }, { KEY_RIGHT, K_RIGHT } };
        in.held = 0;
        for (int i = 0; i < 12; i++) if (h & K[i][0]) in.held |= K[i][1];
        in.down = in.held & ~ph;
        in.ax = !!(h & KEY_RIGHT) - !!(h & KEY_LEFT);
        in.ay = !!(h & KEY_UP) - !!(h & KEY_DOWN);
        in.touch = keysHeld() & KEY_TOUCH; in.tdown = d & KEY_TOUCH;
        if (in.touch) { touchPosition t; touchRead(&t); in.tx = t.px; in.ty = t.py; }
        int now = vbl, n = now - last;
        last = now;
        n = n < 1 ? 1 : n > 4 ? 4 : n;
#ifdef DEBUG
        cpuStartTiming(0);
#endif
#ifdef DEBUG
        extern void debug_step(void); debug_step();
#endif
        game_update(n / 60.0f);
        build_step();
#ifdef DEBUG
        dbg[0] = cpuGetTiming();
#endif
        game_draw();
        gx_wait();
        while (GFX_STATUS & BIT(27));
        int polys = GFX_POLYGON_RAM_USAGE;
#ifdef DEBUG
        dbg[1] = cpuGetTiming();
#endif
#ifdef AUTOTEST
        { static int s2, pk; char q[40]; if (polys > pk) pk = polys; d_target(0); snprintf(q, sizeof q, "%d %d s%d n%d %d", polys, pk, s2, n, (int)(cpuGetTiming() / 33514)); s2 = submitted; d_rect(60, 80, 130, 16, 0, 255); d_text(0, 64, 82, q, 0xffffff); d_target(1); gx_wait(); }
#endif
        glFlush(GL_TRANS_MANUALSORT | GL_WBUFFERING);
        ui_frame();
        snd_tick();
#ifdef DEBUG
        dbg[2] = cpuEndTiming(); dbg[3] = polys; dbg[4] = svq; dbg[5] = n; dbg[6] = arena[0].left + arena[1].left; dbg[7] = arena_size[1];
#endif
        swiWaitForVBlank();
        // keep scenery within the 2048-polygon budget by easing the draw distance
        propk = clampf(propk + (polys > 1900 ? -.06f : polys < 1700 ? .012f : 0), .45f, 1);
        if (toast_want >= 0 && toast_want != toast_loaded) {
            static u16 tmp[64 * 64];
            icon_scale(toast_want, 36, tmp, 64);
            swiWaitForVBlank();
            vramSetBankD(VRAM_D_LCD);
            copy16(icon_vram[2], tmp, 64 * 37 * 2);
            vramSetBankD(VRAM_D_TEXTURE_SLOT2);
            toast_loaded = toast_want;
        }
        toast_want = -1;
    }
}
