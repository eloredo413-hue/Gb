// Shaggy Cat Advance: the hardware. Four layers (liquid and light, ground, near scenery, far scenery) over a sky of 160 colours,
// everything in 16-colour palettes, music by maxmod.
#define TABLES
#include "hw.h"
#include <maxmod.h>
#include "../gen/soundbank.h"
extern const u8 soundbank_bin[];
int busy;                                                             // lines of work in this frame, of 228
vu32 vbl; int on, obase; u16 pal[512] EW; static u16 shp[512] EW; static vu8 paldirty, ready;
static OBJATTR oam[128]; int iris = -1, irisx, irisy;
u16 hbuf[2][162]; u16 skyt[176]; static u16 skys[176]; const u16 *hline; u16 *hdest; static const u16 *vhline; static u16 *vhdest; int skyon, skyv; static int vskyv, vskyon;
static s32 a_reg[6] = { 256, 0, 0, 256, 0, 0 }, v_reg[6] = { 256, 0, 0, 256, 0, 0 };                                         // the turning layer: matrix and start
int skyat;                                                            // the colour that the sky is written to, line by line
static const u16 *sline, *vsline;                                     // while the circle needs the line by line copying, an interrupt moves the far scenery instead
IWRAM_CODE static void hblank(void) { int l = REG_VCOUNT + 1; if (l < 161 && vsline) REG_BG3HOFS = vsline[l]; }
static struct { u16 dc, in, out, cnt, alpha, v; } screen; static vu8 newscreen;      // the layers, the window and the blending change together, in the blank
static int turning, cs, sn;                                           // the world is turned: cosine and sine, 1/4096
static u16 r_hofs[4], r_vofs[4], v_hofs[4], v_vofs[4];
static const u32 *catp, *bigp, *kingp, *wavep; static int catat, bigat, kingat, waveat;
// ------------------------------------------------------------------ the blank
static void vblank(void) {
    vbl++;
    REG_DMA0CNT = 0; REG_DMA3CNT = 0;
    if (ready) {
        ready = 0;
        DMA3COPY(oam, OAM, 256 | DMA32);
        if (paldirty) { paldirty = 0; DMA3COPY(shp, BG_COLORS, 256 | DMA32); }
        if (catp) { DMA3COPY(catp, 0x06010000 + catat * 32, 128 | DMA32); catp = 0; }
        if (bigp) { DMA3COPY(bigp, 0x06010000 + bigat * 32, 1024 | DMA32); bigp = 0; }
        if (kingp) { DMA3COPY(kingp, 0x06010000 + kingat * 32, 512 | DMA32); kingp = 0; }
        if (wavep) { DMA3COPY(wavep, 0x06000000 + waveat * 32, 16 | DMA32); wavep = 0; }
        if (newscreen) { newscreen = 0; REG_WIN0V = screen.v; REG_WININ = screen.in; REG_WINOUT = screen.out; REG_BLDCNT = screen.cnt; REG_BLDALPHA = screen.alpha; REG_DISPCNT = screen.dc; }
        memcpy(v_hofs, r_hofs, 8); memcpy(v_vofs, r_vofs, 8); memcpy(v_reg, a_reg, sizeof a_reg); vhline = hline; vhdest = hdest; vskyv = skyv; vskyon = skyon; vsline = sline;
        if (vsline) { REG_DISPSTAT |= LCDC_HBL; REG_IE |= IRQ_HBLANK; } else { REG_DISPSTAT &= ~LCDC_HBL; REG_IE &= ~IRQ_HBLANK; }
    }
    for (int i = 0; i < 4; i++) { ((vu16 *)0x04000010)[i * 2] = v_hofs[i]; ((vu16 *)0x04000012)[i * 2] = v_vofs[i]; }
    { REG_BG2PA = v_reg[0]; REG_BG2PB = v_reg[1]; REG_BG2PC = v_reg[2]; REG_BG2PD = v_reg[3]; REG_BG2X = v_reg[4]; REG_BG2Y = v_reg[5]; }
    if (vsline) REG_BG3HOFS = vsline[0];
    if (vskyon) { BG_COLORS[skyat] = skys[vskyv]; REG_DMA0SAD = (u32)(skys + vskyv + 1); REG_DMA0DAD = (u32)(BG_COLORS + skyat); REG_DMA0CNT = 1 | DMA_ENABLE | DMA_HBLANK | DMA_REPEAT | DMA16 | DMA_DST_FIXED; }
    if (vhline) { *vhdest = vhline[0]; REG_DMA3SAD = (u32)(vhline + 1); REG_DMA3DAD = (u32)vhdest; REG_DMA3CNT = 1 | DMA_ENABLE | DMA_HBLANK | DMA_REPEAT | DMA16 | DMA_DST_FIXED; }
}
void copy32(void *d, const void *s, int n) { CpuFastSet(s, d, (n + 31) / 32 * 8); }
void frame(void) {
    busy = (REG_VCOUNT + 68) % 228; ready = 1; VBlankIntrWait(); mmFrame();
    u32 k = ~REG_KEYINPUT & 0x3ff; if ((k & 0x30) == 0x30) k &= ~0x30; down = k & ~keys; keys = k;
}
void wait(int n) { while (n--) frame(); }
// ------------------------------------------------------------------ colours
void bright(int lv) {                                                 // 0 dark - 16 full
    for (int i = 0; i < 512; i++) { u32 c = pal[i]; shp[i] = lv > 15 ? c : ((c & 31) * lv >> 4) | (((c >> 5 & 31) * lv >> 4) << 5) | (((c >> 10 & 31) * lv >> 4) << 10); }
    for (int i = 0; i < 176; i++) { u32 c = skyt[i]; skys[i] = lv > 15 ? c : ((c & 31) * lv >> 4) | (((c >> 5 & 31) * lv >> 4) << 5) | (((c >> 10 & 31) * lv >> 4) << 10); }
    paldirty = 1;
}
void fade_in(void) { for (int i = 1; i <= 8; i++) { bright(i * 2); frame(); frame(); } }
void fade_out(void) { for (int i = 7; i >= 0; i--) { bright(i * 2); frame(); frame(); } }
void blank(void) {                                                    // everything off, to load something new
    hline = 0; skyon = 0; iris = -1; on = 0; turning = 0; a_reg[0] = a_reg[3] = 256; a_reg[1] = a_reg[2] = a_reg[4] = a_reg[5] = 0; hide(); memset(r_hofs, 0, 8); memset(r_vofs, 0, 8); bright(0); frame(); frame();
    REG_DISPCNT = 0; REG_BLDCNT = 0;                                   // no layers: the backdrop is black (a switched-off screen would be white)
    REG_MOSAIC = 0; obase = 0; catp = bigp = kingp = wavep = 0;
    memset(pal, 0, sizeof pal); u32 z = 0; CpuFastSet(&z, (void *)0x06000000, 0x6000 | FILL);
}
void show(void) { fade_in(); }
// ------------------------------------------------------------------ sprites
static int gt[NGROUP], gp[NGROUP], npal, fontat; static int aff = 4;
static int newpal(const u16 *p) { memcpy(pal + 256 + npal * 16, p, 32); return npal++; }
static void vload(int at, const u32 *s, int tiles) { copy32((void *)(0x06010000 + at * 32), s, tiles * 32); }
void loadcat(int f) { catp = CATT + f * 128; }
void loadbig(int f) { bigp = BIGT + f * 1024; }
void loadfont(void) { npal = 0; catat = obase; obase += 16; newpal(CATP); fontat = obase; obase += FONTT_N; vload(fontat, FONTT, FONTT_N); memcpy(pal + 256 + 15 * 16, FONTP, 32); for (int i = 0; i < NGROUP; i++) gt[i] = -1; }
int loadgroup(int g) {
    if (gt[g] >= 0) return 1;
    int n = g == GR_KING ? 1 : GROUPS[g].n; if (obase + n * GROUPS[g].size > 1024 || npal > 14) return 0;
    gt[g] = obase; obase += n * GROUPS[g].size; if (g == GR_KING) kingat = gt[g]; else vload(gt[g], GROUPS[g].t, n * GROUPS[g].size); gp[g] = newpal(GROUPS[g].p); return 1;
}
#define PX 120                                                        // the axle on the screen
#define PY 158
static void matrix(int n, int a, int b, int c, int d) { s16 *m = (s16 *)oam + n * 16; m[3] = a; m[7] = b; m[11] = c; m[15] = d; }
static void put(int x, int y, int tile, int shape, int size, int p, int fl, int prio) {
    if (on > 127) return;
    if (turning) {                                                    // the sprite goes round the axle and is turned itself (matrix 0; 1 mirrored, 2 upside down)
        int w = 8 << size, h = w; if (shape) { w = 32; h = 16; }
        int dx = x + w / 2 - PX, dy = y + h / 2 - PY; x = PX + ((dx * cs - dy * sn) >> 12) - w; y = PY + ((dx * sn + dy * cs) >> 12) - h;
        if (x <= -2 * w || x >= 240 || y <= -2 * h || y >= 160) return;
        OBJATTR *o = &oam[on++]; o->attr0 = (y & 255) | shape << 14 | 0x300 | (fl & GLASS ? 0x400 : 0); o->attr1 = (x & 511) | (fl & HF ? 1 : fl & VF ? 2 : 0) << 9 | size << 14; o->attr2 = tile | prio << 10 | p << 12; return;
    }
    OBJATTR *o = &oam[on++]; o->attr0 = (y & 255) | shape << 14 | (fl & GLASS ? 0x400 : 0); o->attr1 = (x & 511) | (fl & (HF | VF)) | size << 14; o->attr2 = tile | prio << 10 | p << 12;
}
void spr(int g, int f, int x, int y, int fl, int prio) {
    int n = GROUPS[g].size, w = n == 4 ? 16 : n == 64 ? 64 : 32;
    if (gt[g] < 0 || x <= -w || x >= 240 || y <= -w || y >= 160) return;
    put(x, y, gt[g] + (g == GR_KING ? 0 : f * n), n == 8, n == 4 ? 1 : n == 64 ? 3 : 2, gp[g], fl, prio);
}
void turned(int g, int f, int x, int y, int a) {               // a 32 x 32 sprite, turned
    if (aff > 15 || gt[g] < 0 || x <= -48 || x >= 272 || y <= -48 || y >= 176 || on > 127) { return; }
    // beaten foes spin towards the player: up to twice as large
    int k = a < 0 ? -a : a, z = 256 + k; if (z > 512) z = 512; int s = SINT[a & 255] * 256 / z, c = SINT[(a & 255) + 64] * 256 / z; OBJATTR *o = &oam[on++]; matrix(aff, c, s, -s, c);
    o->attr0 = ((y - 16) & 255) | 0x300; o->attr1 = ((x - 16) & 511) | aff << 9 | 2 << 14; o->attr2 = (gt[g] + f * 16) | 1 << 10 | gp[g] << 12; aff++;
}
void catspr(int x, int y, int fl, int prio) { put(x, y, catat, 0, 2, 0, fl, prio); }
void bigspr(int x, int y) { put(x, y, bigat, 0, 3, 1, 0, 1); put(x + 64, y, bigat + 64, 0, 3, 1, 0, 1); }      // two sprites side by side
void bigload(void) { bigat = obase; obase += 128; npal = 2; }
void logoat(int y) { r_vofs[1] = y & 511; r_hofs[1] = 0; }
void layer(int n, int x, int y) { r_hofs[n] = x; r_vofs[n] = y; }
void hide(void) { for (int i = on; i < 128; i++) oam[i].attr0 = 0x200; aff = 4; }
int code(char c) { static const char F[] = FONTSTR; for (int i = 0; F[i]; i++) if (F[i] == c) return i + 1; return 0; }
void otext(int x, int y, const char *s) { for (; *s; s++, x += 8) { int c = code(*s); if (c) put(x, y, fontat + c, 0, 0, 15, 0, 0); } }
int slen(const char *s) { return strlen(s) * 8; }
void mid(int y, const char *s) { otext((240 - slen(s)) / 2, y, s); }
void onum(int x, int y, int v, int n) { char b[9]; b[n] = 0; while (n--) { b[n] = '0' + v % 10; v /= 10; } otext(x, y, b); }
// ------------------------------------------------------------------ scenery
static u16 *cellat(int sb, int c, int r) { return (u16 *)(0x06000000 + sb * 2048) + (c & 31) + r * 32 + (c & 32 ? 1024 : 0); }
void scenery(int th, int withground) {
    const World *w = &WORLDS[th];
    if (withground) copy32((void *)0x06000000, w->tiles, w->nt * 32);
    copy32((void *)(0x06000000 + w->na * 32), w->neart, w->nn * 32); copy32((void *)(0x06000000 + w->fa * 32), w->fart, w->nf * 32);
    for (int r = 0; r < 21; r++) { for (int c = 0; c < 64; c++) *cellat(29, c, r) = w->nearm[r * 64 + c]; for (int c = 0; c < 32; c++) *cellat(31, c, r) = w->farm[r * 32 + c]; }
    memcpy(pal, w->pal, 512); memcpy(skyt, w->sky, 168 * 2); for (int i = 168; i < 176; i++) skyt[i] = skyt[167];
    REG_BG0CNT = 0 | 0 << 2 | 25 << 8 | 1 << 14; REG_BG1CNT = 1 | 0 << 2 | 27 << 8 | 1 << 14; REG_BG2CNT = 2 | w->nb << 2 | 29 << 8 | 1 << 14; REG_BG3CNT = 3 | w->fb << 2 | 31 << 8;
    waveat = w->wt; skyon = 1; skyat = 8 * 16 + 15; hdest = (u16 *)&REG_BG3HOFS;
}
void lines(int x, int y, int th) {                                    // far scenery line by line: clouds drift, water ripples
    static int b; b ^= 1; u16 *p = hbuf[b]; int base = x >> 2, v = y >> 2, split = th == 1 ? 64 : th == 5 ? 56 : 0, cl = (x >> 3) + (vbl >> 3);
    if (th == 5) cl = x >> 3;
    for (int i = 0; i < 161; i++) { int l = i + v; p[i] = l < split ? cl : base; }
    if (th == 3) for (int i = 106; i < 161; i++) p[i] = base + (SINT[((i + v) * 12 + vbl * 2) & 255] >> 7);
    hline = p; hdest = (u16 *)&REG_BG3HOFS; r_vofs[3] = v; r_hofs[3] = base; r_hofs[2] = x >> 1; r_vofs[2] = y >> 1; skyv = v; skyon = 1;
}
static int isq(int v) { int r = 0, b = 1 << 14; while (b > v) b >>= 2; while (b) { if (v >= r + b) v -= r + b, r = (r >> 1) + b; else r >>= 1; b >>= 2; } return r; }
static void circle(int r) {                                           // a round window closing in on the cat
    static u16 w[2][162]; static int b; b ^= 1; u16 *p = w[b];
    for (int i = 0; i < 161; i++) { int d = i - irisy; d = r * r - d * d; if (r <= 0 || d <= 0) { p[i] = 0; continue; } d = isq(d); int a = irisx - d, e = irisx + d; if (a < 0) a = 0; if (e > 240) e = 240; if (e < a) e = a; p[i] = a << 8 | e; }
    hline = p; hdest = (u16 *)&REG_WIN0H;
}
void pics(const u8 *p, const u16 *c) {                                // a picture of 240 x 160 in 255 colours
    blank(); copy32((void *)0x06000000, p, 38400); memcpy(pal, c, 512); obase = 512; loadfont(); REG_DISPCNT = 4 | BG2_ON | OBJ_ON | OBJ_1D_MAP;
}
// ------------------------------------------------------------------ playing
static int coll, colr; static const World *W;
static void column(int c) {
    if (c < 0 || c >= width) return;
    const u8 *m = map + c * ROWS, *f = STAGES[stage].front + c * ROWS; u16 *a = cellat(27, c * 2, 0), *b = cellat(25, c * 2, 0);
    for (int r = 0; r < ROWS; r++) {
        const u16 *t = W->blocks + m[r] * 4; a[0] = t[0]; a[1] = t[1]; a[32] = t[2]; a[33] = t[3]; a += 64;
        t = W->fblocks + f[r] * 4; b[0] = t[0]; b[1] = t[1]; b[32] = t[2]; b[33] = t[3]; b += 64;
    }
}
static void columns(void) {
    int l = (cam >> 4) - 1, r = l + 18;
    if (stage == BOSS) { if (l == coll) return; }
    if (l > colr || r < coll) { for (int c = l; c <= r; c++) column(c); coll = l; colr = r; }
    while (coll > l) column(--coll); while (colr < r) column(++colr);
    if (coll < l) coll = l; if (colr > r) colr = r;
    for (int i = 0; i < chn; i++) if (chx[i] >= coll && chx[i] <= colr) column(chx[i]);
}
static const u8 FOEG[] = { 0, GR_MOUSE, GR_CROW, GR_ROBO, GR_SPIDER, GR_DOG, GR_CRAB, GR_PUFFER, GR_FROG, GR_BAT };
static int foeg(int t) { return t == E_BIRD && theme == 3 ? GR_GULL : FOEG[t]; }
static const u8 MOVG[] = { GR_MOVER0, GR_MOVER1, GR_MOVER2, GR_MOVER3, GR_MOVER4, GR_MOVER1 };
static int lastcat, sx, sy;
static int catframe(void) {
    int v = abs(vx);
    if (won) return F_WIN + (tick >> 4 & 1);
    if (inv > 84) return F_HURT;
    if (pounce) return vy < 0 ? F_TOP : F_FALL;
    if (swipe > 2) return F_SWIPE + (15 - swipe) / 4;
    if (!ground) return vy < -22 ? F_JUMP : vy < 18 ? F_TOP : F_FALL;
    if (skid) return F_SKID;
    if (v) return v > 22 ? F_RUN + (anim >> 7) % N_RUN : F_WALK + (anim >> 6) % N_WALK;
    if (keys & K_DOWN) return F_CROUCH;
    if (still > 420) return F_SLEEP + (tick >> 5 & 1);
    if (still > 150) return F_SIT + (still % 200 > 190 ? 3 : (int[]){ 0, 1, 2, 1 }[still >> 4 & 3]);
    return F_STAND + (tick >> 4) % N_STAND;
}
static void draw_cat(int f, int fl) { if (f != lastcat) { loadcat(f); lastcat = f; } catspr(X - 8 - sx, Y - 15 - sy, fl | (face ? HF : 0), 1); }
static void hud(void) {
    for (int i = 0; i < 3; i++) spr(GR_STUFF, i < hearts ? 2 : 3, 4 + i * 15, 4, 0, 0);
    spr(GR_STUFF, 1, 56, 4, 0, 0); onum(74, 9, lives, lives > 9 ? 2 : 1);
    spr(GR_FISH, 0, 96, 4, 0, 0); onum(114, 9, fishes, 2);
    for (int i = 0; i < 3 && stage != BOSS; i++) if (gold & 1 << i) spr(GR_FISH, 4, 137 + i * 16, 4, 0, 0); else spr(GR_STUFF, 4, 137 + i * 16, 4, 0, 0);
    spr(GR_FISH, 12, 190, 4, 0, 0); onum(208, 9, timer, 3);
    if (stage == BOSS) for (int i = 0; i < khp; i++) spr(GR_STUFF, 2, 56 + i * 16, 21, 0, 0);
}
static void objects(void) {                                           // fish, bells, cushions and baskets are sprites
    int c = cam >> 4, a = tick >> 3; const u8 *m = map + c * ROWS;
    for (int e = c + 16; c < e && c < width; c++) for (int r = 0; r < ROWS; r++) {
        int b = *m++; if (!b || b > B_BASKET || b < B_FISH) continue;
        int x = (c << 4) - sx, y = (r << 4) - sy;
        if (b == B_FISH) spr(GR_FISH, (a + c) & 3, x, y + (SINT[(tick * 3 + c * 40) & 255] >> 7), 0, 1);
        else if (b == B_GOLD) spr(GR_FISH, 4 + ((a + c) & 3), x, y + (SINT[(tick * 3 + c * 40) & 255] >> 7), 0, 1);
        else if (b == B_BELL) spr(GR_FISH, 8 + (int[]){ 0, 1, 2, 1 }[a >> 1 & 3], x, y, 0, 1);
        else if (b == B_SPRING) spr(GR_SPRING, vy < -40 && abs(X - (c << 4)) < 24 && !ground ? 2 : 0, x - 8, y - 15, 0, 1);
        else if (b == B_BASKET) spr(GR_BASKET, 0, x, y - 15, 0, 1);
    }
}
static void draw_bits(void) {
    static const u8 A[4] = { 1, 2, 3, 1 };
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) {
        int x = (b->x >> 4) - sx, y = (b->y >> 4) - sy;
        if (b->t == P_NUM) { int q = turning; turning = 0; onum(x - (b->vx > 9 ? 0 : -4), y, b->vx, b->vx > 9 ? 2 : 1); turning = q; continue; }
        if (b->t == P_ZED) { spr(GR_BITS, 0, x + (SINT[b->life * 6 & 255] >> 6), y, 0, 1); continue; }
        spr(GR_BITS, b->t == P_DUST ? (b->life > 7 ? 7 : 8) : b->t == P_STAR ? A[b->life >> 2 & 3] : b->t == P_SHARD ? 9 : b->t == P_DROP ? 6 : 4 + (tick >> 3 & 1), x - 4, y - 4, b->t == P_DUST ? GLASS : 0, 1);
    }
}
static void weather(void) {
    static s16 fx[14], fy[14]; int n = theme == 5 ? 14 : theme == 1 ? 4 : theme == 4 ? 2 : 0; static int was; int d = cam - was; was = cam;
    if (stage == BOSS) return;
    for (int i = 0; i < n; i++) {
        if (theme == 5) { fx[i] -= d * 16 + 6 + i; fy[i] += 12 + i; if (fy[i] > 2600) fy[i] = -100; fx[i] = (fx[i] + 4096) % 3840; spr(GR_BITS, 1, fx[i] / 16, (fy[i] + i * 380) % 2700 / 16 - 6, 0, 1); }
        else if (theme == 1) { fx[i] -= d * 16 + 10 + i * 3; fy[i] += 7 + i * 2; if (fy[i] > 2700) { fy[i] = -200; } while (fx[i] < -200) fx[i] += 4080; if (fx[i] > 3900) fx[i] -= 4080; spr(GR_BITS, 4 + ((tick >> 4 ^ i) & 1), fx[i] / 16 + (SINT[(tick * 2 + i * 70) & 255] >> 5), fy[i] / 16, 0, 1); }
        else { fx[i] -= d * 16; fy[i] += 36; if (fy[i] > 2050 && fy[i] < 5000) { fy[i] = 5000; } if (fy[i] > 9000) { fy[i] = 0; fx[i] = rnd() % 3800; } if (fy[i] < 2050) spr(GR_BITS, 6, fx[i] / 16, fy[i] / 16, 0, 1); }
    }
}
static void smoke(void) {                                             // out of the chimneys: it stands with the near scenery, behind the ground
    if (stage == BOSS || theme > 5) return;
    int g = theme == 1 ? GR_SMOKE1 : theme == 2 ? GR_SMOKE2 : theme == 5 ? GR_SMOKE5 : -1; if (g < 0) return;
    for (int i = 0; CHIMNEYS[theme][i][1]; i++) {
        int x = ((CHIMNEYS[theme][i][0] - (sx >> 1) + 40) & 511) - 40, y = CHIMNEYS[theme][i][1] - (sy >> 1); if (x > 260) continue;
        for (int k = 0; k < 4; k++) { int a = (vbl / 2 + k * 32 + i * 19) & 127; spr(g, a * 6 >> 7, x - 8 + (a >> 3) + (SINT[(a * 3 + i * 50) & 255] * (a >> 2) >> 13), y - 11 - (a * 34 >> 7), GLASS, 2); }
    }
}
static void draw_foes(void) {
    static const s8 DY[] = { 0, -15, -8, -15, -10, -15, -15, -8, -15, -4 };
    for (Ent *e = ent; e < ent + NE; e++) {
        int t = e->t, x = e->x - sx, y = e->y - sy, f = e->tm >> 3 & 3, fl = e->d < 0 ? HF : 0;
        if (!t) continue;
        if (x < -40 || x > 260) continue;
        switch (t) {
            case E_MOUSE: case E_ROBO: case E_CRAB: if (t == E_CRAB && !(e->tm & 64)) f = 0; break;
            case E_BIRD: fl = HF; break;
            case E_BAT: if (!e->st) { f = 0; fl |= VF; } else f = e->tm >> 2 & 3; break;
            case E_SPID: { int n = 0; for (int i = e->y - 8; i > 40 && n < 12; i -= 8, n++) spr(GR_BITS, 1, x, i - sy - 4, 0, 2); if (!e->st) f = 0; break; }
            case E_DOG: f = e->st && e->tm > 18 ? 2 + (e->tm >> 2 & 3) : e->st ? 0 : tick >> 4 & 1; break;
            case E_PUFFER: f = (e->st ? 2 : 0) + (tick >> 3 & 1); break;
            case E_FROG: f = e->st ? 2 : tick >> 4 & 1; break;
            case E_CHEESE: spr(GR_FISH, 11, x, y, 0, 1); continue;
            case E_MILK: spr(GR_STUFF, 0, x, y, 0, e->tm < 17 && !e->st ? 2 : 1); continue;
            case E_LIFE: spr(GR_STUFF, 1, x, y, 0, e->tm < 17 && !e->st ? 2 : 1); continue;
            case E_POP: spr(GR_FISH, e->tm >> 1 & 3, x, y, 0, 1); continue;
            case E_PUFF: spr(GR_PUFF, e->tm >> 2, x - 8, y - 8, 0, 1); continue;
            case E_GONE: if (e->was == E_CHEESE) spr(GR_FISH, 11, x, y, VF, 1); else turned(foeg(e->was), 0, x - 8, y + DY[e->was], e->tm * (e->d > 0 ? 7 : -7)); continue;
        }
        spr(foeg(t), f, x - 8, y + DY[t] + (t == E_PUFFER ? 3 : 0) + (t == E_DOG && e->st && e->tm <= 18 ? -(e->tm & 2) : 0), fl, t == E_PUFFER ? 2 : 1);      // the puffer fish comes up behind the edge of the ground
    }
}
static int SINTF(int a) { a &= 1023; int i = a >> 2, f = a & 3; return (SINT[i] * (4 - f) + SINT[i + 1] * f) * 4; }     // sine of 1/1024 turns, 1/4096
static void draw_king(void) {
    static int last = -1; int f = tick >> 4 & 1;
    if (!khp || kinv > 56) f = 6; else if (kjump) f = 3; else if (kthrow > 12) f = 4; else if (kthrow) f = 5; else if (kt < 14) f = 2; else if (tick < 100 && tick > 30) f = 7;
    if (!kt && !khp) return;
    if ((kinv & 4) || (!khp && (kt & 2))) return;
    if (f != last || tick < 3) { kingp = G_KING + f * 512; last = f; }
    // he is stretched, squashed, leans into his leaps, grows with his rage, and arrives from far away
    int zx = 256 + (8 - khp) * 7, zy = zx, lean = 0, fx = kx + 32, fy = (ky >> 4) + 64;
    if (squash) { zx += squash * 7; zy -= squash * 7; } else if (kjump) { int v = abs(kv); zy += v; zx -= v / 2; lean = kd * (24 + kv / 2); } else if (kt < 14 && khp) { zy -= 34; zx += 26; } else zy += SINT[(tick * 5) & 255] >> 5;
    if (kinv > 40 && khp) lean += SINT[(kinv * 16) & 255] >> 3;
    if (tick < 70) { int q = tick < 56 ? tick : 56; zx = zy = 40 + q * 216 / 56; fy -= (56 - q) * 2 + (SINT[q * 128 / 56 & 255] >> 3); lean = (56 - q) * 8; }
    if (!khp) { int q = 130 - kt; zx = zy = 312 - q * 2; if (zx < 24) return; lean = q * q / 2; fy -= SINT[q & 127] / 3; }
    int s = SINTF(lean), c = SINTF(lean + 256), sg = kd < 0 ? -1 : 1, wx = fx + ((32 * zy >> 8) * s >> 12) - sx - PX, wy = fy - ((32 * zy >> 8) * c >> 12) - sy - PY;      // the middle of him
    int X0 = PX + ((wx * cs - wy * sn) >> 12), Y0 = PY + ((wx * sn + wy * cs) >> 12), S_ = (s * cs + c * sn) >> 12, C_ = (c * cs - s * sn) >> 12;
    if (on > 127 || X0 < -64 || X0 > 304 || Y0 < -90 || Y0 > 224) return;
    matrix(3, sg * C_ * 16 / zx, sg * S_ * 16 / zx, -S_ * 16 / zy, C_ * 16 / zy);
    OBJATTR *o = &oam[on++]; o->attr0 = ((Y0 - 64) & 255) | 0x300; o->attr1 = ((X0 - 64) & 511) | 3 << 9 | 3 << 14; o->attr2 = kingat | 1 << 10 | gp[GR_KING] << 12;
}
static void view(int catf, int fl) {                                  // everything on the screen for one frame
    sx = cam; sy = camy + (shake ? (shake & 2 ? 2 : -1) : 0); if (sy < 0) sy = 0; if (sy > 16) sy = 16;
    on = 0; hud();
    if (stage == BOSS) {                                              // the angle is small: two terms of the series are enough
        int r = tilt * 1647 >> 14; if (iris >= 0) r = 0; sn = r - r * (r * r >> 12) / 6 / 4096; cs = 4096 - (r * r >> 13); turning = 1;
        int c = cs >> 4, s = sn >> 4, px_ = PX + sx - 0, py_ = PY + sy; matrix(0, c, s, -s, c); matrix(1, -c, -s, -s, c); matrix(2, c, s, s, -c);
        a_reg[0] = c; a_reg[1] = s; a_reg[2] = -s; a_reg[3] = c; a_reg[4] = (px_ << 8) - PX * c - PY * s; a_reg[5] = (py_ << 8) + PX * s - PY * c;
    }
    if (catf >= 0) draw_cat(catf, fl); draw_bits(); if (stage == BOSS) draw_king(); draw_foes();
    for (int i = 0; i < 2; i++) if (mov[i].t) spr(MOVG[theme], 0, mov[i].x - sx, mov[i].y - sy - 1, 0, 1);
    objects(); turning = 0; weather(); smoke(); hide();
    if (iris >= 0) { irisx = X + 8 - sx; irisy = Y - sy; lines(sx, sy, theme); sline = hline; circle(iris); } else { lines(sx, sy, theme); sline = 0; }
    r_hofs[0] = r_hofs[1] = sx; r_vofs[0] = r_vofs[1] = sy;
    if (stage == BOSS) { if (iris < 0) hline = 0; r_hofs[1] = sx >> 1; r_vofs[1] = sy >> 1; }
    if (!(tick & 7)) wavep = WORLDS[theme].wave ? WORLDS[theme].wave + (tick >> 3 & 3) * 16 : 0;
    if (theme == 0 || theme == 2) wavep = 0;
}
static const u16 BLA[] = { 0x0010, 0x070b, 0x1010, 0x070a, 0x1010, 0x1010 };
#define LAYERS (stage == BOSS ? MODE_1 | BG0_ON | BG1_ON | BG2_ON | OBJ_ON | OBJ_1D_MAP : MODE_0 | BG0_ON | BG1_ON | BG2_ON | BG3_ON | OBJ_ON | OBJ_1D_MAP)
static void layers(int dc) { screen.dc = dc; screen.v = 160; screen.in = 0x3f; screen.out = 0; screen.cnt = 0x3e41; screen.alpha = BLA[theme]; newscreen = 1; }
// The circle opens or closes. Outside it no layer is shown, which leaves the black backdrop; inside it light and water stay see-through all the time.
static void doiris(int out) {
    skyon = 1;
    for (int i = 0; i <= 26; i++) { iris = (out ? 26 - i : i) * 10; if (dead) tick++; view(dead ? -1 : catframe(), 0); if (!i) layers(LAYERS | WIN0_ON); frame(); }      // a beaten cat has fallen away: only the circle closes
    iris = -1;
    if (out) { layers(0); frame(); bright(0); skyon = 0; hline = 0; sline = 0; frame(); } else { view(catframe(), 0); layers(LAYERS); frame(); }
}
static int hudon(void) { static const u8 G[] = { GR_FISH, GR_STUFF, GR_BITS, GR_PUFF }; int ok = 1; for (int i = 0; i < 4; i++) ok &= loadgroup(G[i]); return ok; }
static void fillsky(const World *w) {                                 // the boss: with one layer less, the near scenery carries the sky where it is empty
    vu32 *p = (vu32 *)(0x06000000 + w->na * 32); for (int i = 0; i < w->nn * 8; i++) { u32 a = p[i], m = a | a >> 1; m |= m >> 2; p[i] = a | (~m & 0x11111111) * 15; }
    skyat = 7 * 16 + 15;
}
static void load(void) {
    load_stage(stage); blank(); W = &WORLDS[theme]; scenery(theme, 1); loadfont(); hudon(); loadgroup(GR_SPRING); loadgroup(GR_BASKET); loadgroup(MOVG[theme]);
    if (stage == BOSS) {                                              // mode 1: the platform is the layer that can turn; the scenery moves to layer 1
        loadgroup(GR_KING); loadgroup(GR_PUFF); fillsky(W); copy32((void *)0x06008000, ARENAT, ARENAT_N * 64); copy32((void *)0x0600c000, ARENAM, 1024); memcpy(pal + 16, ARENAP, 192);
        REG_BG1CNT = 2 | W->nb << 2 | 29 << 8 | 1 << 14; REG_BG2CNT = 1 | 2 << 2 | 1 << 7 | 24 << 8 | 1 << 14; turning = 0;
    }
    for (const u8 *p = STAGES[stage].foes; *p != 255; p += 3) if (p[2] < 20) loadgroup(foeg(p[2]));
    if (stage != BOSS && (theme == 1 || theme == 2 || theme == 5)) loadgroup(theme == 1 ? GR_SMOKE1 : theme == 2 ? GR_SMOKE2 : GR_SMOKE5);
    lastcat = -1; coll = 1000; colr = -1000; tick = 0;
}
static void drift(void) { for (Bit *b = bit; b < bit + NB; b++) if (b->life) { b->life--; if (b->t != P_NUM) b->x += b->vx; b->y += b->vy; if (b->t == P_SHARD || b->t == P_DROP) b->vy += 3; } tilt -= tilt / 8; }     // what flies about goes on flying
int playstage(void) {                                                 // 1 won, 0 lost a life
    load(); begin(); bright(16); columns(); view(F_STAND, 0); frame();
    music(stage == BOSS ? M_BOSS : (u8[]){ M_HOUSE, M_GARDEN, M_ROOF, M_HARBOR, M_CELLAR, M_SNOW }[theme]);
    doiris(0);
    while (1) {
        if (down & K_START) {
            sfx(S_BELL); mmSetModuleVolume(300); REG_DISPCNT &= ~OBJ_ON; bright(6); frame(); REG_DISPCNT |= OBJ_ON; memcpy(shp + 256 + 240, FONTP, 32); paldirty = 1; on = 0; mid(66, "PAUSED"); mid(82, "SELECT  LEAVE THE STAGE"); hide(); 
            do { frame(); if ((down & K_SEL)) { mmSetModuleVolume(1024); return -1; } } while (!(down & K_START));
            mmSetModuleVolume(1024); bright(16); down = 0;
        }
        step(); columns(); view(inv & 4 && inv < 84 ? -1 : catframe(), 0); frame();
        if (dead || won) break;
    }
    shake = 0;
    if (dead) {
        music(M_NONE); hearts = 0; sfx(S_HURT); 
        if (dead == 1) {                                              // a short hop, then all the way down and out of the picture
            for (int i = 0; i < 8; i++) { view(F_HURT, 0); frame(); }
            vy = -56;
        }
        while (Y - camy < 180) { if (vy < 72) vy += 4; py += vy; Y = py >> 4; tick++; drift(); view(F_FLOP + (tick >> 3 & 1), 0); frame(); }
        for (int i = 0; i < 24; i++) { tick++; drift(); view(-1, 0); frame(); }
        Y = camy + 140; doiris(1); return 0;
    }
    music(M_CLEAR);
    for (int i = 0; i < 90; i++) { tick++; chn = 0; if (i % 14 == 0) spark(P_STAR, X - 10 + (rnd() & 31), Y - 20 + (rnd() & 31), 0, -4, 24); for (Bit *b = bit; b < bit + NB; b++) if (b->life) { b->life--; b->y += b->vy; } view(catframe(), 0); mid(56, "STAGE CLEAR!"); hide(); frame(); }
    while (timer) { int n = timer > 4 ? 4 : timer; timer -= n; score += n; tick++; if (!(tick & 3)) sfx(S_COUNT); view(catframe(), 0); mid(56, "STAGE CLEAR!"); hide(); frame(); }
    for (int i = 0; i < 50; i++) { tick++; view(catframe(), 0); mid(56, "STAGE CLEAR!"); hide(); frame(); }
    doiris(1); return 1;
}
// ------------------------------------------------------------------ sound
static const u16 SX[] = { SFX_JUMP, SFX_FISH, SFX_SWIPE, SFX_HIT, SFX_HURT, SFX_BUMP, SFX_POWER, SFX_LIFE, SFX_SPRING, SFX_BELL, SFX_CLANK, SFX_BOOM, SFX_GOLD, SFX_SPLASH, SFX_TYPE, SFX_POUNCE, SFX_ROAR, SFX_CRACK, SFX_TYPE };
static const u16 MX[] = { MOD_TITLE, MOD_HOUSE, MOD_GARDEN, MOD_ROOF, MOD_HARBOR, MOD_CELLAR, MOD_SNOW, MOD_BOSS, MOD_CLEAR, MOD_OVER, MOD_END, MOD_MAP };
void sfx(int n) { mmEffect(SX[n]); }
void music(int n) { static int cur = -1; if (n == M_NONE) { mmStop(); cur = -1; return; } if (n == cur && n != M_CLEAR) return; cur = n; mmStart(MX[n], n == M_CLEAR || n == M_OVER ? MM_PLAY_ONCE : MM_PLAY_LOOP); }
int main(void) {
    irqInit(); save_load();
    mmInitDefault((mm_addr)soundbank_bin, 14); mmSetVBlankHandler(vblank); irqSet(IRQ_HBLANK, hblank); irqSet(IRQ_VBLANK, mmVBlank); irqEnable(IRQ_VBLANK);
    mmSetEffectsVolume(900); stage = -1;
    while (1) {
        title(); lives = 5; score = 0; fishes = 0;
        while (1) {
            check = 0; if (!worldmap()) break;
            int i; gold = 0;
            while (1) { card(); i = playstage(); if (i || !--lives) break; }
            if (i < 0) { stage = NSTAGE; continue; }      // left from the pause page: the cat stays where it was on the map
            if (!i) { gameover(); lives = 5; score = 0; fishes = 0; continue; }
            sv.gold[stage] |= gold; if (stage == sv.open && stage < BOSS) sv.open++; if (score > (int)sv.best) sv.best = score; if (stage == BOSS) sv.crown = 1; save_store();
            if (stage == BOSS) { ending(); break; }
        }
    }
}
