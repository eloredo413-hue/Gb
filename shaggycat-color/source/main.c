#include "game.h"
u8 keys, down, tick;
// ------------------------------------------------------------------ the blank: scenery that scrolls slower than the ground
// The two bands of scenery are 96 tiles. Every frame they are copied again, moved a little, from one of eight copies in the cartridge.
static u8 plx, plxbank, nb, na, fb, fa; u8 scx, scy; static const u8 *nearp, *farp;
// The living room's near band is 64 tiles long and always new: each column of the map has four tiles of its own, and only furniture is copied, a list of runs made ready beforehand.
u8 wide, runs, sent, has[85], fhas[8]; const u8 *next_;        // a run: bank, from (high, low), to (high, low), blocks - 1
static void send(void) __naked {
__asm
    ld a, (_runs)
    or a
    ret z
    ld b, a
    ld hl, #_next_
    ld a, (hl+)
    ld h, (hl)
    ld l, a
1$: ld a, (hl+)
    ld (#0x2000), a
    ld a, (hl+)
    ldh (#0x51), a
    ld a, (hl+)
    ldh (#0x52), a
    ld a, (hl+)
    ldh (#0x53), a
    ld a, (hl+)
    ldh (#0x54), a
    ld a, (hl+)
    ldh (#0x55), a
    dec b
    jr nz, 1$
    ret
__endasm;
}
static void dma(const u8 *from, u16 to, u8 n) {                  // n blocks of 16 bytes
    if (!n) return;
    HDMA1_REG = (u16)from >> 8; HDMA2_REG = (u8)from; HDMA3_REG = to >> 8; HDMA4_REG = (u8)to; HDMA5_REG = n - 1;
}
static void vbl(void) {
    u8 b, v;
    SCX_REG = scx; SCY_REG = scy;
    if (plx) {
        b = CURRENT_BANK; v = VBK_REG; SWITCH_ROM(plxbank); VBK_REG = 1;
        if (wide) { send(); sent = 1; }
        else {
        dma(nearp + ((u16)nb << 10) + ((u16)na << 6), 0x9000, (16 - na) << 2); dma(nearp + ((u16)nb << 10), 0x9000 + ((u16)(16 - na) << 6), na << 2);
        dma(farp + ((u16)fb << 9) + ((u16)fa << 6), 0x9400, (8 - fa) << 2); dma(farp + ((u16)fb << 9), 0x9400 + ((u16)(8 - fa) << 6), fa << 2);
        }
        VBK_REG = v; SWITCH_ROM(b);
    }
    tick++;
    snd_tick();
}
void frame(void) { u8 k; vsync(); k = joypad(); down = k & ~keys; keys = k; }

// ------------------------------------------------------------------ colours
static u16 pal[64], sh[32];                                      // eight palettes for scenery, eight for sprites
static void bright(u8 lv) {                                      // 0 dark - 4 full
    u8 i, j; u16 c, h, q;
    for (j = 0; j < 64; j += 32) {
        for (i = 0; i < 32; i++) {
            c = pal[i + j]; h = (c >> 1) & 0x3def; q = (c >> 2) & 0x1ce7;
            sh[i] = lv == 4 ? c : lv == 3 ? h + q : lv == 2 ? h : lv == 1 ? q : 0;
        }
        if (j) set_sprite_palette(0, 8, sh); else set_bkg_palette(0, 8, sh);
    }
}
void wait(u8 n) { while (n--) frame(); }
void fade_out(void) { u8 i; for (i = 4; i; ) { bright(--i); wait(3); } }
void fade_in(void) { u8 i; for (i = 0; i < 4; ) { bright(++i); wait(3); } }
static void pcopy(u8 bank, u8 at, const u16 *from, u8 n) { u8 b = CURRENT_BANK; SWITCH_ROM(bank); memcpy(pal + at, from, (u16)n << 1); SWITCH_ROM(b); }

// ------------------------------------------------------------------ screens and text
u8 META[160], MATT[160], ROW[48]; static u8 KD[64]; u8 line[21];
void hide(u8 from) { u8 *p = (u8 *)shadow_OAM + (from << 2); for (; from < 40; from++, p += 4) *p = 0; }
u8 code(char c) { static const char F[] = FONTSTR; u8 i; if (c >= 'A' && c <= 'Z') return c - 'A' + 1; for (i = 26; F[i]; i++) if (F[i] == c) return i + 1; return 0; }
void cells(u8 x, u8 y, u8 n) {                                   // line[] onto the window (letters live in bank 1 from tile 128)
    u8 i; static u8 b[21];
    for (i = 0; i < n; i++) b[i] = line[i] + 128;
    set_win_tiles(x, y, n, 1, b);
}
void text(u8 x, u8 y, const char *s) { u8 n = 0; while (*s && n < 20) line[n++] = code(*s++); cells(x, y, n); }
void digits(u8 *o, u16 v, u8 n) { while (n--) { o[n] = 27 + v % 10; v /= 10; } }
void vcopy(u8 bank, u8 *to, const u8 *from, u16 n) { u8 b = CURRENT_BANK; SWITCH_ROM(bank); vmemcpy(to, from, n); SWITCH_ROM(b); }
// The scenery copy takes most of the blank, and display_off waits for one certain line of it: stop the copy first or it waits for ever.
static void off(void) { plx = 0; if (LCDC_REG & 0x80) { vsync(); display_off(); } scx = scy = 0; SCX_REG = SCY_REG = 0; hide(0); }
static void common(void) {                                       // letters, sprites and their colours; the window is all blank
    VBK_REG = 1; vcopy(FONTT_B, (u8 *)0x8800, FONTT, FONTT_N); vcopy(SPR1_B, (u8 *)0x8000, SPR1, SPR1_N); fill_win_rect(0, 0, 32, 32, 0x8f);
    VBK_REG = 0; vcopy(SPR0_B, (u8 *)0x8000, SPR0, SPR0_N); fill_win_rect(0, 0, 32, 32, 128);
    pcopy(HUDPAL_B, 28, HUDPAL, 4); pcopy(OBJPAL_B, 32, OBJPAL, 32);
    bright(0); WX_REG = 7;
    LCDC_REG = LCDCF_OFF | LCDCF_BG8800 | LCDCF_BG9800 | LCDCF_WIN9C00 | LCDCF_WINON | LCDCF_OBJ16 | LCDCF_OBJON | LCDCF_BGON;
}
void clean(void) {                                               // a framed page below a band of paw prints
    u8 x, y, r = 40 >> 3;
    off(); common(); WY_REG = 40;
    VBK_REG = 1; fill_bkg_rect(0, 0, 32, 32, 0); VBK_REG = 0;
    vcopy(PAWS_B, (u8 *)0x9000, PAWS, PAWS_N); pcopy(PAWPAL_B, 0, PAWPAL + (theme << 2), 4);
    for (y = 0; y < 32; y++) { for (x = 0; x < 20; x++) line[x] = ((y & 3) << 2) | (x & 3); set_bkg_tiles(0, y, 20, 1, line); set_bkg_tiles(20, y, 12, 1, line); }
    for (y = 0; y < 13; y++) { line[0] = y ? y == 12 ? C_FRAME + 5 : C_FRAME + 3 : C_FRAME; cells(0, y, 1); line[0] = y ? y == 12 ? C_FRAME + 7 : C_FRAME + 4 : C_FRAME + 2; cells(19, y, 1); }
    memset(line, C_FRAME + 1, 18); cells(1, 0, 18); memset(line, C_FRAME + 6, 18); cells(1, 12, 18);
}
void show(void) { LCDC_REG |= LCDCF_ON; fade_in(); }
void picture(u8 n) {                                             // 0 title, 1 ending, 2 map
    static const u8 *const P[] = { TITLE, ENDPIC, MAPPIC }, *const A[] = { TITLE_A, ENDPIC_A, MAPPIC_A }; static const u16 *const C[] = { TITLE_P, ENDPIC_P, MAPPIC_P };
    static const u8 B[] = { TITLE_B, ENDPIC_B, MAPPIC_B };
    u8 x, y, t = 0, b;
    off(); common(); WY_REG = n == 1 ? 144 : 128;
    vcopy(B[n], (u8 *)0x9000, P[n], 2048); vcopy(B[n], (u8 *)0x8800, P[n] + 2048, 2048);
    VBK_REG = 1; vcopy(B[n], (u8 *)0x9000, P[n] + 4096, 1664);
    b = CURRENT_BANK; SWITCH_ROM(B[n]); set_bkg_tiles(0, 0, 20, 18, A[n]); SWITCH_ROM(b); VBK_REG = 0;
    for (y = 0; y < 18; y++) { for (x = 0; x < 20; x++) line[x] = t++; set_bkg_tiles(0, y, 20, 1, line); }
    pcopy(B[n], 0, C[n], n == 1 ? 32 : 28);
    show();
}

// ------------------------------------------------------------------ the game's state
u8 map[2048];                                                    // columns of eight blocks
u8 stage, theme, width, lives, hearts, fishes, inv, gold, goldx[3], shake;
u16 score, timer;
u16 px; s16 py; s8 vx, vy;                                       // the cat, in 1/16 pixel
u8 ground, face, dead, won, ride, wasair;
u16 X; s16 Y;                                                    // the same in pixels
u8 anim, still, swipe, coyote, buffer, sprung, check, tsub, hudnew, dust, dusty; u16 dustx;
u16 cam, end;
static u16 coldrawn;
Ent ent[NE]; Mover mov[2];
u8 list[160]; const u8 *next;
static u8 crx[4], crt[4], cry[4];
u8 khp; u16 kx; s16 ky, kv; s8 kd; u8 kt, kinv, kjump;           // the Rat King
u8 on;

const u8 THEME[] = { 0, 1, 2, 3, 5, 4, 6 };
#define SEVEN(n) { n##0, n##1, n##2, n##3, n##4, n##5, n##6 }
static const u8 *const NEARS[] = SEVEN(NEAR), *const FARS[] = SEVEN(FAR), *const TIL[] = SEVEN(TILES), *const MET[] = SEVEN(META), *const MAT[] = SEVEN(MATT), *const ROWS[] = SEVEN(ROWS);
static const u16 *const PALS[] = SEVEN(PAL); static const u16 TILN[] = { TILES0_N, TILES1_N, TILES2_N, TILES3_N, TILES4_N, TILES5_N, TILES6_N };
static const u8 *const LEVEL[] = { LV0, LV1, LV2, LV3, LV4, LV5, LV6, LV7, LV8, LV9, LV10, LV11, LV12 };
static const u8 *const FOE[] = { EN0, EN1, EN2, EN3, EN4, EN5, EN6, EN7, EN8, EN9, EN10, EN11, EN12 };

// ------------------------------------------------------------------ map
static u8 *cellp(u16 x, u8 y) { return &map[((x >> 1) & 0xfff8) | (y >> 4)]; }
u8 kind(u16 x, s16 y) { if (y < 0 || y > 127) return 0; return KD[*cellp(x, (u8)y)]; }
static u8 cols, colx, colt[16], cola[16];                        // a column made ready, drawn in the next blank
static void column(u16 c) {                                      // one column of 8-pixel tiles
    u8 i, t, r, q, *m = &map[(c >> 1) << 3], s = ((u8)c & 1) << 1;
    colx = (u8)c & 31;
    for (i = 0, r = 0; i < 8; i++) {
        q = (u8)(*m++ << 2) | s;
        do {
            t = META[q];
            if (t == 255) { cola[r] = ROW[32 + r]; colt[r] = ROW[r] + (((u8)c & ROW[16 + r]) << 2); }
            else { cola[r] = MATT[q]; colt[r] = t; }
            r++; q++;
        } while (r & 1);
    }
    cols = 1;
}
static void drawcol(void) { if (!cols) return; cols = 0; VBK_REG = 1; set_bkg_tiles(colx, 0, 1, 16, cola); VBK_REG = 0; set_bkg_tiles(colx, 0, 1, 16, colt); }
// fish, bells, springs and baskets are sprites, so that the scenery shows behind them
static u16 obx[14]; static u8 oby[14], obt[14], obn, obc = 255;
static void objects(void) {
    u8 c = cam >> 4, i, r, *m; u16 n;
    if (c == obc) return;
    obc = c; obn = 0; m = &map[(u16)c << 3]; n = c;
    for (i = 0; i < 11; i++, n++) for (r = 0; r < 8; r++) {
        c = *m++;
        if (c >= B_FISH && c <= B_SPIKEAIR && c != B_SPIKES && c != B_CRUMB && c != B_BK2 && c != B_LIFE && c != B_SPIKEPIT && obn < 14 || c == B_SNOWMAN && obn < 14) { obx[obn] = n << 4; oby[obn] = r << 4; obt[obn++] = c; }
    }
}
void put(u8 c, u8 r, u8 v) {                              // change a block, on screen too
    drawcol();
    map[((u16)c << 3) | r] = v; obc = 255;
    column((u16)c << 1); drawcol(); column(((u16)c << 1) + 1); drawcol();
}
static u8 goldbit(u8 c) { return c == goldx[0] ? 1 : c == goldx[1] ? 2 : 4; }
Ent *spawn(u8 t, u16 x, u8 y) {
    u8 i; Ent *e = ent;
    for (i = 0; i < NE; i++, e++) if (!e->t) { e->t = t; e->x = x; e->y = y; e->d = -1; e->tm = e->st = 0; e->hp = t == E_DOG ? 2 : 1; return e; }
    return 0;
}
void puff(u16 x, u8 y) { spawn(E_PUFF, x, y); }
void earn(u8 n) { score += n; hudnew = 1; }
static void getfish(void) { fishes++; earn(1); sfx(S_FISH); if (fishes >= 50) { fishes -= 50; if (lives < 9) lives++; sfx(S_LIFE); } hudnew = 1; }
static u8 strike(u16 x, s16 y) {                                 // a paw or a head meets a block: was there one?
    u8 *p, b, c, r; Ent *e;
    if (y < 0 || y > 127 || x >> 4 >= width) return 0;             // a paw can reach past either end
    p = cellp(x, (u8)y); b = *p; c = x >> 4; r = (u8)y >> 4;
    if (KD[b] & BREAKS) { put(c, r, B_EMPTY); puff((u16)c << 4, r << 4); sfx(S_HIT); earn(1); return 1; }
    else if (KD[b] & BOX) {
        put(c, r, B_USED);
        if (b == B_BOX) { e = spawn(E_POP, (u16)c << 4, (r << 4) - 16); getfish(); }
        else { e = spawn(b == B_MILK ? E_MILK : E_LIFE, (u16)c << 4, r << 4); if (e) e->d = X < e->x ? -1 : 1; sfx(S_POWER); }
        return 1;
    }
    return 0;
}


// ------------------------------------------------------------------ status bar
static void hudtop(void) {
    u8 i;
    memset(line, 0, 20);
    for (i = 0; i < 3; i++) { line[1 + i] = i < hearts ? C_HEART : C_NOHEART; line[14 + i + 2] = gold & (1 << i) ? C_GOLD : C_NOGOLD; }
    line[7] = C_FACE; line[8] = code('X'); line[9] = 27 + lives;
    cells(0, 0, 20);
}
static void hudlow(void) {
    static u8 d[5]; static u16 was = 65535;
    memset(line, 0, 20);
    line[1] = C_GOLD; line[2] = 27 + fishes / 10; line[3] = 27 + fishes % 10;
    if (was != score) { was = score; digits(d, score, 5); }
    memcpy(line + 7, d, 5); line[12] = 27;
    line[15] = C_CLOCK; digits(line + 16, timer, 3);
    cells(0, 1, 20);
}
static void hud(void) { hudtop(); hudlow(); hudnew = 0; }

// ------------------------------------------------------------------ sprites
void spr1(s16 x, s16 y, u8 t, u8 prop) {                         // 8 x 16, on the screen
    OAM_item_t *o;
    if (x < -7 || x > 159 || y < -15 || y > 143 || on > 39) return;
    o = &shadow_OAM[on++]; o->y = (u8)y + 16; o->x = (u8)x + 8; o->tile = t; o->prop = prop;
}
void spr(u16 wx, s16 wy, u8 t, u8 prop) {                        // 16 x 16, in the world
    s16 x = wx - cam; OAM_item_t *o;
    if (x < -15 || x > 159 || wy < -15 || wy > 143 || on > 38) return;
    o = &shadow_OAM[on]; on += 2;
    o[0].y = o[1].y = (u8)wy + 16; o[0].prop = o[1].prop = prop;
    if (prop & S_FLIPX) { o[0].x = x + 16; o[1].x = x + 8; } else { o[0].x = x + 8; o[1].x = x + 16; }
    o[0].tile = t; o[1].tile = t + 2;
}

// ------------------------------------------------------------------ the cat
void hurt(void) {
    if (inv || dead) return;
    hearts--; hudnew = 1; sfx(S_HURT);
    if (!hearts) { dead = 1; return; }
    inv = 100; vy = -44; vx = face ? 18 : -18;
}
static u8 reached, boing, spx, spy;
static u8 sink(void) { return boing > 19 || boing == 15 ? 3 : boing > 15 ? 6 : 0; }      // how far a spring's pad is down, under the cat
static void cat(void) {
    u8 k, k2, e, lim; s16 oy; u16 nx; Mover *m;
    if (ride) { m = &mov[ride - 1]; py = ((s16)m->y - 16) << 4; if (m->t == 20 && m->n && m->n < 201) px += m->d << 4; }     // carried, but not while it rests
    if (down & J_A) buffer = 6; else if (buffer) buffer--;
    if (inv) inv--;
    if (boing) {                                                 // the pad gives way, then shoots the cat up, and trembles a little
        boing--;
        if (boing > 14) return;
        if (boing == 14) { vy = -88; sprung = 1; ground = coyote = 0; sfx(S_SPRING); }
    }
    // left and right: B runs, and swipes when it is pressed
    lim = keys & J_B ? 32 : 20;
    if (inv < 84) {
        if (keys & J_RIGHT) { face = 0; if (vx < (s8)lim) vx += 2; else if (vx > (s8)lim) vx -= 2; }
        else if (keys & J_LEFT) { face = 1; if (vx > -(s8)lim) vx -= 2; else if (vx < -(s8)lim) vx += 2; }
        else if (vx > 1) vx -= 2; else if (vx < -1) vx += 2; else vx = 0;
    }
    if ((down & J_B) && !swipe) { swipe = 16; sfx(S_SWIPE); }
    if (swipe) {
        swipe--;
        if (swipe == 14) reached = 0;
        if (!reached && swipe > 6 && !(swipe & 1)) {                 // the paw looks near and far, high and low, until it meets something
            nx = face ? X : X + 15;
            reached = strike(nx, Y + 5) || strike(nx, Y + 13) || strike(nx = face ? X - 7 : X + 22, Y + 5) || strike(nx, Y + 13);
        }
    }
    // across
    if (vx < 0 && px < (u16)(-vx) + 1) { px = 0; vx = 0; }
    else {
        nx = px + vx; X = nx >> 4; Y = py >> 4;
        if (vx > 0) {
            k = kind(X + 12, Y + 4) | kind(X + 12, Y + 15);
            if (k & SOLID) { nx = (((X + 12) & 0xfff0) - 13) << 4; vx = 0; }
        } else if (vx < 0) {
            k = kind(X + 3, Y + 4) | kind(X + 3, Y + 15);
            if (k & SOLID) { nx = (((X + 3) & 0xfff0) + 13) << 4; vx = 0; }
        }
        px = nx;
        if (px > end) { px = end; vx = 0; }
    }
    X = px >> 4;
    // up and down
    if (coyote) coyote--;
    if (buffer && coyote) { vy = -66; coyote = buffer = 0; ground = 0; sprung = 0; sfx(S_JUMP); }
    vy += vy < 0 && (sprung || (keys & J_A)) ? 3 : 6;
    if (vy > 60) vy = 60;
    oy = Y; py += vy; Y = py >> 4;
    if (vy >= 0) {
        ground = 0; ride = 0;
        k = kind(X + 4, Y + 16); k2 = kind(X + 11, Y + 16);
        if (((k | k2) & SOLID) || (((k | k2) & THIN) && ((oy + 15) >> 4) < ((Y + 16) >> 4))) {
            if (wasair) { dust = 8; dustx = X; dusty = (u8)(Y & 0xfff0); }
            Y &= 0xfff0; py = Y << 4; vy = 0; ground = 1; coyote = 5; sprung = 0;
            if (Y >= 0 && Y < 112) {
                e = *cellp(X + 7, (u8)Y + 16);
                if (e == B_SPRING) { spx = (X + 7) >> 4; spy = (u8)Y + 16; boing = 22; buffer = 0; }
                else if (e == B_CRUMB) {
                    nx = (X + 7) >> 4;
                    for (k = 0; k < 4; k++) if (crt[k] && crx[k] == (u8)nx) break;
                    if (k == 4) for (k = 0; k < 4; k++) if (!crt[k]) { crt[k] = 26; crx[k] = (u8)nx; cry[k] = ((u8)Y >> 4) + 1; break; }
                }
            }
        } else for (k = 0, m = mov; k < 2; k++, m++) if (m->t && X + 11 >= m->x && X + 4 < m->x + 32 && oy + 12 <= m->y && Y + 16 >= m->y) {
            Y = (s16)m->y - 16; py = Y << 4; vy = 0; ground = 1; coyote = 5; sprung = 0; ride = k + 1; break;
        }
    } else {
        ride = 0; e = 0;
        for (nx = X + 7, k = 0; k < 3; k++, nx = k == 1 ? X + 4 : X + 11) if (kind(nx, Y + 2) & SOLID) { e = 1; if (strike(nx, Y + 2)) break; }      // any part of the head will do
        if (e) { Y = ((Y + 2) & 0xfff0) + 14; py = Y << 4; vy = 0; sfx(S_BUMP); }
    }
    wasair = !ground;
    if (Y > 130) { dead = 2; if (theme == 3) sfx(S_SPLASH); return; }
    // what the cat is touching
    if (*cellp(X + 7, 80) == B_BELL) { put((X + 7) >> 4, 5, B_EMPTY); check = X >> 4; sfx(S_BELL); earn(5); }
    for (k = 4; k < 16; k += 9) {
        e = kind(X + 7, Y + k);
        if (!(e & (FISHY | GOAL | HURTS))) continue;
        if (e & HURTS) { if (k > 8 && (((u8)Y + 13) & 15) > 5) hurt(); }
        else if (e & GOAL) { if (ground) won = 1; }
        else {
            e = *cellp(X + 7, (u8)(Y + k)); put((X + 7) >> 4, (u8)(Y + k) >> 4, B_EMPTY);
            if (e == B_GOLD) { gold |= goldbit((X + 7) >> 4); earn(50); sfx(S_GOLD); } else getfish();
        }
    }
}
static u8 EYE[16];
static void body(u8 f, u8 flip) {                                // fur, with eyes and nose in their own colours
    u8 e = EYE[f]; s16 Y0 = Y; Y += sink();
    if (f != F_SLEEP) spr1((s16)(X - cam) + (flip ? 8 - e : e), Y, T_EYES + (f << 1), 1 | flip);
    if (crowned && f != F_SLEEP) spr(X + (flip ? 4 - e : e - 5), Y - 6, T_CROWN, V1 | 6 | flip);
    spr(X, Y, f << 2, flip); Y = Y0;
}
static void draw_cat(void) {
    u8 f; static const u8 WALK[] = { F_WALK1, F_WALK3, F_WALK2, F_STAND };
    if (dust) { dust--; spr1((s16)(dustx - cam) + dust - 6, dusty + 11 - (8 - dust), T_DROP, 0); spr1((s16)(dustx - cam) + 14 - dust, dusty + 11 - (8 - dust), T_DROP, 0); }
    if (swipe) still = 0;
    if (inv > 84 || (inv > 60 && !ground)) { body(F_HURT, face ? S_FLIPX : 0); return; }
    if (swipe > 5) f = F_SWIPE;
    else if (!ground) f = vy < -22 ? F_JUMP : vy < 22 ? F_TOP : F_FALL;
    else if (((keys & J_LEFT) && vx > 8) || ((keys & J_RIGHT) && vx < -8)) { f = F_SKID; if (!dust && (tick & 4)) { dust = 8; dustx = X; dusty = (u8)Y; } }
    else if (vx) { anim += vx > 20 || vx < -20 ? 3 : 2; f = WALK[(anim >> 4) & 3]; still = 0; }
    else {
        if (still < 250) still++;
        f = still > 240 ? F_SLEEP : still > 70 ? (tick & 32 ? F_SIT : F_SIT2) : F_STAND;
        if (f == F_SLEEP) { spr1((s16)(X - cam) + 10 + ((tick >> 5) & 3), Y - 4 - ((tick >> 3) & 7), T_Z, 0); }
    }
    if (vx || !ground || keys) still = still > 1 && !keys && ground ? still : 0;
    if (inv & 4) return;
    body(f, face ? S_FLIPX : 0);
}
static void draw_objects(void) {
    u8 i, t, b = (tick >> 4) & 1;
    for (i = 0; i < 2; i++) if (mov[i].t) { spr(mov[i].x, mov[i].y, T_MOVER, 5); spr(mov[i].x + 16, mov[i].y, T_MOVER + 4, 5); }
    for (i = 0; i < obn; i++) {
        t = obt[i];
        switch (t) {
            case B_FISH: spr(obx[i], oby[i], b ? T_FISH2 : T_FISH, 5); break;
            case B_GOLD: spr(obx[i], oby[i], b ? T_FISH2 : T_FISH, 6); if (tick & 8) spr1((s16)(obx[i] - cam) + ((tick >> 4) & 7), oby[i] + ((tick >> 2) & 8) , T_SPARK, 0); break;
            case B_SPIKEAIR: spr1((s16)(obx[i] - cam), oby[i], T_SPIKE, V1); spr1((s16)(obx[i] - cam) + 8, oby[i], T_SPIKE, V1); break;
            case B_SPRING:
                t = T_SPRING0;
                if (boing && spx == (u8)(obx[i] >> 4) && spy == oby[i]) t = boing > 19 || boing == 15 ? T_SPRING1 : boing > 15 ? T_SPRING2 : boing > 10 || boing < 7 ? T_SPRING0 : T_SPRING1;
                spr1((s16)(obx[i] - cam), oby[i], t, 4); spr1((s16)(obx[i] - cam) + 8, oby[i], t, 4 | S_FLIPX); break;
            case B_SNOWMAN: spr(obx[i], oby[i], T_SNOWMAN, V1 | 4); spr(obx[i], oby[i] + 16, T_SNOWMAN + 4, V1 | 4); break;
            case B_BELL: spr(obx[i], oby[i], T_BELL, 6 | (tick & 32 ? S_FLIPX : 0)); break;
            case B_BK1: spr(obx[i], oby[i], T_BASKET, 5); spr(obx[i] + 16, oby[i], T_BASKET + 4, 5); break;
        }
    }
}

// ------------------------------------------------------------------ playing a stage
static void load(void) {
    const u8 *p; u8 n, v, r, w, b = theme == 5 ? 12 : theme == 6 ? 16 : 4 + theme; u16 c, o;
    off(); common();
    if (stage == BOSS) { VBK_REG = 1; vcopy(2, (u8 *)0x8000 + ((u16)T_KING << 4), KINGT, KINGT_N); VBK_REG = 0; pcopy(KINGPAL_B, 40, KINGPAL, 4); }
    vcopy(b, (u8 *)0x9000, TIL[theme], TILN[theme] > 2048 ? 2048 : TILN[theme]);
    pcopy(b, 0, PALS[theme], 28);
    SWITCH_ROM(b); memcpy(META, MET[theme], 160); memcpy(MATT, MAT[theme], 160); memcpy(ROW, ROWS[theme], 48);
    plxbank = b; nearp = NEARS[theme]; farp = FARS[theme];
    SWITCH_ROM(2); wide = !stage;
    if (wide) { memcpy(has, LONGHAS, 85); memcpy(fhas, FARHAS, 8); room(); }        // the living room
    memset(KD, 0, sizeof KD); memcpy(KD, KINDS, KINDS_N);
    SWITCH_ROM(3);
    p = FOE[stage]; for (n = 0; ; ) { v = list[n] = p[n]; n++; if (v == 255) break; list[n] = p[n]; n++; list[n] = p[n]; n++; }
    memset(map, 0, sizeof map);
    p = LEVEL[stage]; w = width = *p++;
    for (r = 0; r < 8; r++) { o = r; c = w; while (c) { n = *p++; v = *p++; c -= n; while (n--) { map[o] = v; o += 8; } } }
    SWITCH_ROM(1);
    n = 0; goldx[0] = goldx[1] = goldx[2] = 0;
    for (c = 0; c < (u16)w << 3; c++) if (map[c] == B_GOLD && n < 3) { goldx[n] = c >> 3; if (gold & (1 << n)) map[c] = B_EMPTY; n++; }
}
static void parallax(void) {                                     // near scenery at half the speed, far scenery at a quarter
    u8 n = (u8)((cam >> 1) - cam), f = (u8)((cam >> 2) - cam);
    if (wide) furniture();
    CRITICAL { scx = (u8)cam; scy = shake ? (shake & 2 ? 2 : 0) : 0; nb = n & 7; na = (n >> 3) & 15; fb = f & 7; fa = (f >> 3) & 7; }
}
static void begin(void) {                                        // put the cat at the start or at the bell
    u8 i; u16 x = check ? check : 2;
    memset(ent, 0, sizeof ent); memset(mov, 0, sizeof mov); memset(crt, 0, 4);
    next = list; while (*next != 255 && *next < x) next += 3;
    if (check) map[((u16)check << 3) + 5] = map[((u16)check << 3) + 13] = B_EMPTY;
    x <<= 8; px = x; py = 80 << 4; vx = vy = 0; X = px >> 4; Y = 80;
    hearts = 3; inv = 0; face = boing = 0; swipe = still = anim = dead = won = sprung = buffer = ride = wasair = dust = shake = 0; ground = coyote = 1;
    timer = 300; tsub = 0;
    end = (((u16)width << 4) - 16) << 4;
    khp = stage == BOSS ? 8 : 0; kx = 116; ky = 64 << 4; kt = 90; kinv = kjump = 0; kd = -1;
    cam = X < 72 ? 0 : X - 72; if (cam > ((u16)width << 4) - 160) cam = ((u16)width << 4) - 160;
    coldrawn = cam >> 3; obc = 255; objects();
    for (i = 0; i < 22 && coldrawn + i < (u16)width << 1; i++) { column(coldrawn + i); drawcol(); }
    parallax(); plx = 1;
}
static void scroll(void) {
    u16 want = X < 72 ? 0 : X - 72, m = ((u16)width << 4) - 160; u16 c;
    if (want > m) want = m;
    if (want > cam + 3) cam += 3; else if (want + 3 < cam) cam -= 3; else cam = want;
    c = cam >> 3;
    if (c != coldrawn) {
        if (c > coldrawn) { coldrawn = c; if (c + 20 < (u16)width << 1) column(c + 20); }
        else { coldrawn = c; column(c); }
    }
}
static u8 play(void) {                                           // 1 won, 0 lost a life
    u8 i;
    load(); begin(); hud(); fly = skip = 0; WY_REG = 128;
    music(stage == BOSS ? M_BOSS : M_HOUSE + theme);
    on = 0; draw_cat(); draw_objects(); hide(on);
    show();
    while (1) {
        frame(); drawcol();
        if (fly) hudnew = 0;
        if (hudnew & 1) { hudtop(); hudnew = 2; } else if (hudnew) { hudlow(); hudnew = 0; }
        if (theme == 3 && !(tick & 7)) vcopy(WAVES_B, (u8 *)0x9000 + ((u16)WAVETILE << 4), WAVES + ((tick << 1) & 48), 16);
        if (down & J_START) {
            sfx(S_BELL); bright(2); text(7, 0, "PAUSED"); do frame(); while (!(down & J_START)); bright(4); hud();
        }
        movers();
        if (dbg) { debug(); if (skip) break; }
        if (!fly) cat();
        if (dead) break;
        for (i = 0; i < 4; i++) if (crt[i] && !--crt[i]) { put(crx[i], cry[i], B_EMPTY); puff((u16)crx[i] << 4, cry[i] << 4); }
        scroll(); objects(); if (shake) shake--;
        on = 0; draw_cat();
        if (stage == BOSS) king();
        entities(); draw_objects(); bits();
        hide(on); parallax();
        if (won) break;
        if (!fly && ++tsub == 50) { tsub = 0; if (timer) { timer--; hudnew |= 2; if (!timer) { dead = 1; break; } } }
    }
    shake = 0; parallax(); if (skip) return 0;
    if (dead) {
        music(M_NONE); hearts = 0; hud(); sfx(S_HURT); wait(20);
        if (dead == 1) { vy = -64; while (Y < 140) { frame(); if (vy < 60) vy += 4; py += vy; Y = py >> 4; on = 0; body(F_HURT, (face ? S_FLIPX : 0) | (vy > 0 ? S_FLIPY : 0)); draw_objects(); hide(on); } }
        wait(50); fade_out(); return 0;
    }
    music(M_CLEAR);
    if (stage != BOSS) { px = ((X + 8) >> 4) << 4; X = px; }
    for (i = 0; i < 100; i++) { frame(); drawcol(); if (stage != BOSS) { on = 0; body(tick & 16 ? F_SIT : F_SIT2, 0); draw_objects(); hide(on); } }
    while (timer) { frame(); if (timer > 5) { timer -= 5; score += 5; } else { score += timer; timer = 0; } hud(); if (!(tick & 3)) sfx(S_FISH); }
    wait(60); save_stage(); fade_out(); return 1;
}
void main(void) {
    static const char SORRY[] = "THIS GAME NEEDS     A GAME BOY COLOR.";
    u8 i;
    display_off(); SPRITES_8x16;
    if (_cpu != CGB_TYPE) {                                      // an older Game Boy only gets a message
        vcopy(FONTT_B, (u8 *)0x8800, FONTT, FONTT_N);
        fill_bkg_rect(0, 0, 32, 32, 128);
        for (i = 0; SORRY[i]; i++) set_bkg_tile_xy(1 + (i > 19 ? i - 20 : i), i > 19 ? 9 : 7, 128 + code(SORRY[i]));
        BGP_REG = 0x1b; LCDC_REG = LCDCF_ON | LCDCF_BG8800 | LCDCF_BGON;
        while (1) vsync();
    }
    cpu_fast(); snd_init(); { u8 b = CURRENT_BANK; SWITCH_ROM(EYEX_B); memcpy(EYE, EYEX, EYEX_N); SWITCH_ROM(b); }
    CRITICAL { add_VBL(vbl); }
    set_interrupts(VBL_IFLAG); enable_interrupts();
    save_load();
    while (1) {
        title(); lives = 5; score = 0; fishes = 0;
        while (1) {
            check = skip = 0; if (!worldmap()) break;
            theme = THEME[stage >> 1]; gold = 0;
            while (1) { if (!skip) card(); i = play(); if (skip) skipto(); else if (i || (!dbg && !--lives)) break; }
            if (!i) { gameover(); lives = 5; score = 0; fishes = 0; }
            else if (stage == BOSS) { ending(); break; }
        }
    }
}
