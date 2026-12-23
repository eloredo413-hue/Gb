#include "game.h"
u8 keys, down, tick;
static u8 split;                                                 // what the mid-screen interrupt does: 0 nothing, 1 picture, 2 game
static u8 scx;
static void lcd(void) {
    if (split == 1) LCDC_REG &= ~LCDCF_BG8000;                   // a picture's lower half has its own tiles
    else if (split == 2) LCDC_REG &= ~LCDCF_OBJON;               // no sprites over the status bar
}
static void vbl(void) {
    tick++;
    if (split == 1) LCDC_REG |= LCDCF_BG8000;
    else if (split == 2) { LCDC_REG |= LCDCF_OBJON; }
    SCX_REG = scx;
    snd_tick();
}
void frame(void) { u8 k; vsync(); k = joypad(); down = k & ~keys; keys = k; }

// ------------------------------------------------------------------ screens and text
static u8 META[160], KD[64], line[21];
static void bright(u8 lv) { static const u8 B[4] = { 0xe4, 0x90, 0x40, 0 }, O[4] = { 0xe0, 0x90, 0x40, 0 }; BGP_REG = B[lv]; OBP0_REG = O[lv] ; OBP1_REG = lv ? 0 : 0x2c; }
static void wait(u8 n) { while (n--) frame(); }
static void fade_out(void) { u8 i; for (i = 1; i < 4; i++) { bright(i); wait(4); } }
static void fade_in(void) { u8 i; for (i = 3; i; ) { bright(--i); wait(4); } }
static void hide(u8 from) { u8 *p = (u8 *)shadow_OAM + (from << 2); for (; from < 40; from++, p += 4) *p = 0; }
static u8 code(char c) { static const char F[] = FONTSTR; u8 i; if (c >= 'A' && c <= 'Z') return c - 'A' + 1; for (i = 26; F[i]; i++) if (F[i] == c) return i + 1; return 0; }
static void text(u8 x, u8 y, const char *s) { u8 n = 0; while (*s && n < 20) line[n++] = code(*s++); set_bkg_tiles(x, y, n, 1, line); }
static void digits(u8 *o, u16 v, u8 n) { while (n--) { o[n] = 27 + v % 10; v /= 10; } }
static void screen_off(void) { if (LCDC_REG & 0x80) { vsync(); display_off(); } }
static void vcopy(u8 bank, void *to, const u8 *from, u16 n) { u8 b = CURRENT_BANK; SWITCH_ROM(bank); vmemcpy(to, from, n); SWITCH_ROM(b); }
static void clean(void) {                                        // an empty screen with the letters loaded, still dark
    screen_off(); split = 0; scx = 0; SCY_REG = 0; bright(3); hide(0);
    vcopy(2, (void *)0x9000, FONTT, FONTT_N);
    fill_bkg_rect(0, 0, 32, 32, 0);
    LCDC_REG = LCDCF_OFF | LCDCF_BG8800 | LCDCF_BG9800 | LCDCF_WIN9C00 | LCDCF_OBJ16 | LCDCF_OBJON | LCDCF_BGON;
}
static void show(void) { LCDC_REG |= LCDCF_ON; fade_in(); }
static void picture(const u8 *p) {
    u8 x, y, n;
    screen_off(); split = 0; scx = 0; SCY_REG = 0; bright(3); hide(0);
    vcopy(1, (void *)0x8000, p, 2880); vcopy(1, (void *)0x9000, p + 2880, 2048); vcopy(1, (void *)0x8C00, p + 4928, 832);
    n = 0;
    for (y = 0; y < 18; y++) {
        if (y == 9) n = 0;
        for (x = 0; x < 20; x++, n++) line[x] = y > 8 && n > 127 ? n + 64 : n;
        set_bkg_tiles(0, y, 20, 1, line);
    }
    LYC_REG = 71; split = 1;
    LCDC_REG = LCDCF_OFF | LCDCF_BG8000 | LCDCF_BG9800 | LCDCF_BGON;
    show();
}

// ------------------------------------------------------------------ the game's state
u8 map[2048];                                                    // columns of eight blocks
u8 stage, theme, width, lives, hearts, fishes, inv;
u16 score, timer;
u16 px; s16 py; s8 vx, vy;                                       // the cat, in 1/16 pixel
u8 ground, face, dead, won;
static u16 X; static s16 Y;                                      // the same in pixels
u8 anim, still, swipe, coyote, buffer, sprung, check, tsub, hudnew;
u16 cam, end;
static u16 coldrawn;
typedef struct { u8 t; u16 x; u8 y; s8 d; u8 tm, st, hp; } Ent;
#define NE 7
Ent ent[NE];
enum { E_NONE, E_MOUSE, E_CROW, E_ROBO, E_SPID, E_DOG, E_MILK, E_LIFE, E_PUFF, E_CHEESE, E_POP };
static u8 list[128]; static const u8 *next;
static u8 crx[4], crt[4], cry[4];
// the Rat King
u8 khp; u16 kx; s16 ky, kv; s8 kd; u8 kt, kinv, kjump;
static u8 on;

static const u8 *const LEVEL[] = { LV0, LV1, LV2, LV3, LV4, LV5, LV6, LV7, LV8 };
static const u8 *const FOE[] = { EN0, EN1, EN2, EN3, EN4, EN5, EN6, EN7, EN8 };
static const u8 *const TIL[] = { TILES0, TILES1, TILES2, TILES3 };
static const u8 *const MET[] = { META0, META1, META2, META3 };
static const u16 TILN[] = { TILES0_N, TILES1_N, TILES2_N, TILES3_N };
static const u8 METN[] = { META0_N, META1_N, META2_N, META3_N };
enum { B_EMPTY, B_TOP, B_INNER, B_BLOCK, B_PLANK, B_CRATE, B_BOX, B_MILK, B_USED, B_FISH, B_SPIKES, B_SPRING, B_CRUMB, B_BELL, B_BK1, B_BK2, B_LIFE };
#define SOLID 1
#define THIN 2
#define HURTS 4
#define FISHY 8
#define BREAKS 16
#define BOX 32
#define BELL 64
#define GOAL 128

// ------------------------------------------------------------------ map
static u8 *cellp(u16 x, u8 y) { return &map[((x >> 1) & 0xfff8) | (y >> 4)]; }
static u8 kind(u16 x, s16 y) { if (y < 0 || y > 127) return 0; return KD[*cellp(x, (u8)y)]; }
static void column(u16 c) {                                       // one column of 8-pixel tiles
    static u8 buf[16]; u8 i, *m = &map[(c >> 1) << 3], *o = buf; const u8 *q; u8 s = ((u8)c & 1) << 1;
    for (i = 0; i < 8; i++) { q = &META[(u8)(*m++ << 2) | s]; *o++ = *q++; *o++ = *q; }
    set_bkg_tiles((u8)c & 31, 0, 1, 16, buf);
}
static void put(u8 c, u8 r, u8 v) {                              // change a block, on screen too
    u8 b[4]; const u8 *q = &META[(u8)(v << 2)];
    map[((u16)c << 3) | r] = v;
    b[0] = q[0]; b[1] = q[2]; b[2] = q[1]; b[3] = q[3];
    set_bkg_tiles((c << 1) & 31, r << 1, 2, 2, b);
}
static Ent *spawn(u8 t, u16 x, u8 y) {
    u8 i; Ent *e = ent;
    for (i = 0; i < NE; i++, e++) if (!e->t) { e->t = t; e->x = x; e->y = y; e->d = -1; e->tm = e->st = 0; e->hp = t == E_DOG ? 2 : 1; return e; }
    return 0;
}
static void puff(u16 x, u8 y) { spawn(E_PUFF, x, y); }
static void earn(u8 n) { score += n; hudnew = 1; }
static void getfish(void) { fishes++; earn(1); sfx(S_FISH); if (fishes >= 50) { fishes -= 50; if (lives < 9) lives++; sfx(S_LIFE); } hudnew = 1; }
static void strike(u16 x, s16 y) {                               // a paw or a head meets a block
    u8 *p, b, c, r; Ent *e;
    if (y < 0 || y > 127) return;
    p = cellp(x, (u8)y); b = *p; c = x >> 4; r = (u8)y >> 4;
    if (KD[b] & BREAKS) { put(c, r, B_EMPTY); puff((u16)c << 4, r << 4); sfx(S_HIT); earn(1); }
    else if (KD[b] & BOX) {
        put(c, r, B_USED);
        if (b == B_BOX) { e = spawn(E_POP, (u16)c << 4, (r << 4) - 16); getfish(); }
        else { e = spawn(b == B_MILK ? E_MILK : E_LIFE, (u16)c << 4, r << 4); if (e) e->d = X < e->x ? -1 : 1; sfx(S_POWER); }
    }
}

// ------------------------------------------------------------------ status bar
static void hudtop(void) {
    static u8 b[20]; u8 i;
    for (i = 0; i < 3; i++) b[1 + i] = i < hearts ? C_HEART : C_NOHEART;
    b[7] = C_FISH; b[8] = 27 + fishes / 10; b[9] = 27 + fishes % 10;
    b[14] = C_FACE; b[15] = code('X'); b[16] = 27 + lives;
    set_win_tiles(0, 0, 20, 1, b);
}
static void hudlow(void) {
    static u8 b[20]; static u16 was = 65535;
    b[1] = 27 + (stage >> 1) + 1; b[2] = code('-'); b[3] = stage == 8 ? code('!') : 27 + (stage & 1) + 1;
    if (was != score) { was = score; digits(b + 6, score, 5); b[11] = 27; }
    b[14] = C_CLOCK; digits(b + 15, timer, 3);
    set_win_tiles(0, 1, 20, 1, b);
}
static void hud(void) { hudtop(); hudlow(); hudnew = 0; }

// ------------------------------------------------------------------ sprites
static void spr(u16 wx, s16 wy, u8 t, u8 flip) {                 // 16 x 16, world position
    s16 x = wx - cam; OAM_item_t *o;
    if (x < -15 || x > 159 || wy < -15 || wy > 143 || on > 38) return;
    o = &shadow_OAM[on]; on += 2;
    o[0].y = o[1].y = (u8)wy + 16; o[0].prop = o[1].prop = flip;
    if (flip & S_FLIPX) { o[0].x = x + 16; o[1].x = x + 8; } else { o[0].x = x + 8; o[1].x = x + 16; }
    o[0].tile = t; o[1].tile = t + 2;
}

// ------------------------------------------------------------------ the cat
static void hurt(void) {
    if (inv || dead) return;
    hearts--; hudnew = 1; sfx(S_HURT);
    if (!hearts) { dead = 1; return; }
    inv = 100; vy = -36; vx = face ? 18 : -18;
}
static void cat(void) {
    u8 k, k2, e, lim; s16 oy; u16 nx;
    if (down & J_A) buffer = 6; else if (buffer) buffer--;
    if (inv) inv--;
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
        if (swipe == 12) { nx = face ? X - 4 : X + 19; strike(nx, Y + 5); if ((((u8)Y + 5) & 0xf0) != (((u8)Y + 13) & 0xf0)) strike(nx, Y + 13); }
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
        ground = 0;
        k = kind(X + 4, Y + 16); k2 = kind(X + 11, Y + 16);
        if (((k | k2) & SOLID) || (((k | k2) & THIN) && ((oy + 15) >> 4) < ((Y + 16) >> 4))) {
            Y &= 0xfff0; py = Y << 4; vy = 0; ground = 1; coyote = 5; sprung = 0;
            if (Y >= 0 && Y < 112) {
                e = *cellp(X + 7, (u8)Y + 16);
                if (e == B_SPRING) { vy = -88; sprung = 1; ground = coyote = 0; sfx(S_SPRING); }
                else if (e == B_CRUMB) {
                    nx = (X + 7) >> 4;
                    for (k = 0; k < 4; k++) if (crt[k] && crx[k] == (u8)nx) break;
                    if (k == 4) for (k = 0; k < 4; k++) if (!crt[k]) { crt[k] = 26; crx[k] = (u8)nx; cry[k] = ((u8)Y >> 4) + 1; break; }
                }
            }
        }
    } else {
        e = 0;
        if (kind(X + 7, Y + 2) & SOLID) { strike(X + 7, Y + 2); e = 1; }
        else if ((kind(X + 4, Y + 2) | kind(X + 11, Y + 2)) & SOLID) e = 1;
        if (e) { Y = ((Y + 2) & 0xfff0) + 14; py = Y << 4; vy = 0; sfx(S_BUMP); }
    }
    if (Y > 130) { dead = 2; return; }
    // what the cat is touching
    if (*cellp(X + 7, 80) == B_BELL) { put((X + 7) >> 4, 5, B_EMPTY); check = X >> 4; sfx(S_BELL); earn(5); }
    for (k = 4; k < 16; k += 9) {
        e = kind(X + 7, Y + k);
        if (!(e & (FISHY | GOAL | HURTS))) continue;
        if (e & HURTS) { if (k > 8) hurt(); }
        else if (e & GOAL) { if (ground) won = 1; }
        else {
            put((X + 7) >> 4, (u8)(Y + k) >> 4, B_EMPTY);
            getfish();
        }
    }
}
static void draw_cat(void) {
    u8 f;
    if (inv & 4) return;
    if (inv > 84) f = F_HURT;
    else if (swipe > 5) f = F_SWIPE;
    else if (!ground) f = vy < -22 ? F_JUMP : vy < 22 ? F_TOP : F_FALL;
    else if (vx) { anim += vx > 20 || vx < -20 ? 3 : 2; f = anim & 16 ? (anim & 32 ? F_WALK2 : F_WALK1) : (anim & 32 ? F_WALK1 : F_STAND); still = 0; }
    else { if (still < 200) still++; f = still > 100 ? F_SIT : F_STAND; }
    spr(X, Y, f << 2, face ? S_FLIPX : 0);
}

// ------------------------------------------------------------------ everybody else
static u8 solidfor(Ent *e) {                                     // must a walker turn round?
    u16 x = e->d < 0 ? e->x : e->x + 15;
    return (kind(x, e->y + 8) & SOLID) || !(kind(x, (s16)e->y + 16) & (SOLID | THIN));
}
static const u8 TILE[] = { 0, T_MOUSE1, T_CROW1, T_ROBO1, T_SPID1, T_DOG1, T_MILK, T_LIFE, T_PUFF1, T_CHEESE, T_FISHY };
static void entities(void) {
    u8 i, t, f, dy, hit; s16 dx; Ent *e = ent;
    while (*next != 255 && ((u16)*next << 4) < cam + 176) { if (((u16)*next << 4) + 16 > cam) spawn(next[2], (u16)*next << 4, next[1] << 4); next += 3; }
    for (i = 0; i < NE; i++, e++) {
        t = e->t;
        if (!t) continue;
        dx = e->x - X;
        if (dx < -120 || dx > 200) { e->t = 0; continue; }
        e->tm++; f = e->tm & 8 ? 4 : 0;
        switch (t) {
            case E_MOUSE: case E_ROBO: if (e->tm & 1) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } break;
            case E_CROW: e->x--; if (!(e->tm & 1)) { if (e->tm & 32) e->y++; else e->y--; } break;
            case E_SPID:
                if (e->st == 0) { f = 0; if (dx < 40 && dx > -40) { e->st = 1; e->hp = 1; } }
                else if (e->st == 1) { e->y += 2; if (e->y > 74) e->st = 2; }
                else if (e->tm & 1) { if (--e->y < 18) e->st = 0; }
                break;
            case E_DOG:
                if (!e->st) { f = 0; e->d = dx > 0 ? -1 : 1; if (dx < 72 && dx > -72 && (u8)(e->y - (u8)Y + 24) < 48) { e->st = 1; e->tm = 0; } }
                else if (e->tm > 14) { if (e->tm < 90) { if (solidfor(e)) { e->st = 0; } else { e->x += e->d; if (!(e->tm & 3)) e->x += e->d; } } else e->st = 0; }
                break;
            case E_MILK: case E_LIFE:                                  // up out of the box, over its edge, down to the cat
                f = 0;
                if (e->tm > 250) e->tm = 20;
                if (e->tm <= 16) { if (e->y) e->y--; break; }
                if ((e->y & 15) || !(kind(e->x + 7, (s16)e->y + 16) & (SOLID | THIN))) { e->y += 2; e->st = 1; if (e->x & 15) e->x += e->d; if (e->y > 120) { e->t = 0; continue; } }
                else if (!e->st) { if (kind(e->d < 0 ? e->x : e->x + 15, e->y + 8) & SOLID) e->d = -e->d; e->x += e->d; }
                break;
            case E_PUFF: if (e->tm > 14) { e->t = 0; continue; } break;
            case E_POP: f = 0; e->y--; if (e->tm > 16) { e->t = 0; continue; } break;
            case E_CHEESE: f = 0; e->x += e->d; e->x += e->d; if (e->st < 40) e->st += 2; if (e->tm < 14) e->y -= 2; else e->y += 2; if (e->y > 82) { e->t = E_PUFF; e->tm = 0; continue; } break;
        }
        spr(e->x, e->y, TILE[t] + f, e->d > 0 && t < E_MILK ? S_FLIPX : 0);
        if (t == E_PUFF || t == E_POP) continue;
        // the cat's paw
        dx = e->x - X; dy = e->y - (u8)Y + 16;
        if (t < E_MILK || t == E_CHEESE) {
            if (swipe > 5 && dy > 3 && dy < 29 && (face ? dx < 2 && dx > -26 : dx > -2 && dx < 26)) {
                if (!e->st || t != E_DOG || !(e->hp & 128)) {
                    e->hp--;
                    if (!e->hp || t == E_CHEESE) { e->t = E_PUFF; e->tm = 0; earn(t == E_DOG ? 10 : 5); }
                    else { e->x += face ? -12 : 12; e->st = 0; }
                    sfx(S_HIT); swipe = 5;
                }
                continue;
            }
        }
        if (dx > 11 || dx < -11 || dy < 4 || dy > 28 || dead) continue;
        if (t == E_MILK) { if (e->tm < 16) continue; if (hearts < 3) hearts++; else earn(20); earn(5); sfx(S_POWER); e->t = 0; continue; }
        if (t == E_LIFE) { if (e->tm < 16) continue; if (lives < 9) lives++; hudnew = 1; sfx(S_LIFE); e->t = 0; continue; }
        hit = vy > 0 && dy > 20;                                 // paws first
        if (hit && t != E_CHEESE) {
            vy = keys & J_A ? -58 : -40; sprung = 0; ground = 0;
            if (t == E_ROBO) { sfx(S_CLANK); continue; }         // tin does not mind
            if (!--e->hp) { e->t = E_PUFF; e->tm = 0; earn(t == E_DOG ? 10 : 5); } else e->st = 0;
            sfx(S_HIT);
        } else hurt();
    }
}

// ------------------------------------------------------------------ the Rat King
static void king(void) {
    u8 i, b, t, prop; s16 dx, x; OAM_item_t *o; Ent *e;
    if (!khp) { if (kt) { kt--; if (!(kt & 7)) { puff(kx + (DIV_REG & 15), (u8)(ky >> 4) + (kt & 15)); sfx(S_HIT); } if (!kt) won = 1; } if (kt & 2) return; }
    else {
        dx = X + 8 - (kx + 16);
        if (kinv) kinv--;
        if (kjump) {
            ky += kv; kv += 3;
            if (kd > 0) { if (kx < 126) kx++; } else if (kx > 2) kx--;
            if (ky >= 64 << 4) { ky = 64 << 4; kjump = 0; kt = 24 + (khp << 3); sfx(S_BOOM); }
        } else if (!--kt) {
            kd = dx > 0 ? 1 : -1;
            if ((DIV_REG & 3) == 0) { e = spawn(E_CHEESE, kx + 8, 72); if (e) e->d = kd; kt = 40; sfx(S_SWIPE); }
            else { kjump = 1; kv = -44 - (DIV_REG & 15); }
        }
        // meeting the cat
        t = (u8)(ky >> 4);
        if (swipe > 5 && !kinv && (u8)Y + 14 > t && (face ? dx > -2 && dx < 36 : dx < 2 && dx > -36)) { b = 1; swipe = 5; }
        else if (dx > -19 && dx < 19 && Y + 15 > t + 4 && Y < t + 30) {
            if (vy > 0 && Y < t + 4) { vy = -56; ground = 0; sprung = 1; b = 1; } else { if (!kinv) hurt(); b = 0; }
        } else b = 0;
        if (b && !kinv) { khp--; kinv = 80; if (!kjump) kt = 12; earn(20); sfx(S_HIT); if (!khp) { kt = 120; music(M_NONE); sfx(S_BOOM); inv = 200; } }
    }
    prop = (kd > 0 ? S_FLIPX : 0) | (kinv & 4 ? S_PALETTE : 0);
    t = FOE0 + (FOES_N >> 4) + ((kjump || (tick & 16)) && khp ? 16 : 0);
    b = (u8)(ky >> 4) + 16; x = kx + 8;
    o = &shadow_OAM[on];
    for (i = 0; i < 8; i++, o++, t += 2) { o->y = i > 3 ? b + 16 : b; o->x = (u8)x + (prop & S_FLIPX ? 24 - ((i & 3) << 3) : (i & 3) << 3); o->tile = t; o->prop = prop; }
    on += 8;
}

// ------------------------------------------------------------------ playing a stage
static void load(void) {
    const u8 *p; u8 n, v, r, w; u16 c, o;
    theme = stage >> 1; if (theme > 3) theme = 3;
    clean();
    o = (128 - NFONT) * 16; c = TILN[theme]; if (c < o) o = c;     // background tiles 0-127 live at 9000, the rest at 8800
    vcopy(2, (void *)(0x9000 + (u16)NFONT * 16), TIL[theme], o);
    if (c > o) vcopy(2, (void *)0x8800, TIL[theme] + o, c - o);
    vcopy(2, (void *)0x8000, CATS, CATS_N); vcopy(2, (void *)(0x8000 + CATS_N), FOES, FOES_N);
    if (stage == 8) vcopy(2, (void *)(0x8000 + CATS_N + FOES_N), KING, KING_N);
    SWITCH_ROM(2); memcpy(META, MET[theme], METN[theme]); memset(KD, 0, sizeof KD); memcpy(KD, KINDS, KINDS_N);
    SWITCH_ROM(3);
    p = FOE[stage]; for (n = 0; ; n++) { list[n] = p[n]; if (p[n] == 255) break; }
    p = LEVEL[stage]; w = width = *p++;
    for (r = 0; r < 8; r++) { o = r; c = w; while (c) { n = *p++; v = *p++; c -= n; while (n--) { map[o] = v; o += 8; } } }
    SWITCH_ROM(1);
}
static void begin(void) {                                        // put the cat at the start or at the bell
    u8 i; u16 x = check ? check : 2;
    memset(ent, 0, sizeof ent); memset(crt, 0, 4);
    next = list; while (*next != 255 && *next < x) next += 3;
    if (check) for (i = 0; i < 8; i++) if (map[((u16)check << 3) + i] == B_BELL) map[((u16)check << 3) + i] = B_EMPTY;
    x <<= 8; px = x; py = 80 << 4; vx = vy = 0; X = px >> 4; Y = 80;
    hearts = 3; inv = 0; face = 0; swipe = still = anim = dead = won = sprung = buffer = 0; ground = coyote = 1;
    timer = 300; tsub = 0;
    end = (((u16)width << 4) - 16) << 4;
    khp = stage == 8 ? 8 : 0; kx = 116; ky = 64 << 4; kt = 90; kinv = kjump = 0; kd = -1;
    cam = X < 72 ? 0 : X - 72; if (cam > ((u16)width << 4) - 160) cam = ((u16)width << 4) - 160;
    coldrawn = cam >> 3;
    for (i = 0; i < 22 && coldrawn + i < (u16)width << 1; i++) column(coldrawn + i);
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
    load(); begin();
    fill_win_rect(0, 0, 20, 2, 0); hud();
    WX_REG = 7; WY_REG = 128; LYC_REG = 127; scx = (u8)cam; SCX_REG = scx; split = 2;
    LCDC_REG |= LCDCF_WINON;
    music(stage == 8 ? M_BOSS : M_HOUSE + theme);
    on = 0; draw_cat(); hide(on);
    show();
    while (1) {
        frame(); scx = (u8)cam;
        if (hudnew & 1) { hudtop(); hudnew = 2; } else if (hudnew) { hudlow(); hudnew = 0; }
        if (down & J_START) {
            sfx(S_BELL); BGP_REG = 0xf9;
            do frame(); while (!(down & J_START));
            BGP_REG = 0xe4;
        }
        cat();
        if (dead) break;
        for (i = 0; i < 4; i++) if (crt[i] && !--crt[i]) { put(crx[i], cry[i], B_EMPTY); puff((u16)crx[i] << 4, cry[i] << 4); }
        scroll();
        on = 0; draw_cat();
        if (stage == 8) king();
        entities();
        hide(on);
        if (won) break;
        if (++tsub == 50) { tsub = 0; if (timer) { timer--; hudnew |= 2; if (!timer) { dead = 1; break; } } }
    }
    if (dead) {
        music(M_NONE); hearts = 0; hud(); sfx(S_HURT); wait(20);
        if (dead == 1) { vy = -64; while (Y < 140) { frame(); vy += 4; py += vy; Y = py >> 4; on = 0; spr(X, Y, F_HURT << 2, tick & 8 ? S_FLIPX : 0); hide(on); } }
        wait(50); fade_out(); return 0;
    }
    music(M_CLEAR);
    if (stage != 8) { px = ((X + 8) >> 4) << 4; on = 0; spr(X, Y, F_SIT << 2, 0); hide(on); }
    wait(100);
    while (timer) { frame(); if (timer > 5) { timer -= 5; score += 5; } else { score += timer; timer = 0; } hud(); if (!(tick & 3)) sfx(S_FISH); }
    wait(60); fade_out(); return 1;
}
static const char *const PLACE[] = { "THE HOUSE", "THE GARDEN", "THE ROOFTOPS", "THE CELLAR" };
static void soundtest(void) {                                    // SELECT on the title screen
    u8 row = 0, n[2] = { 0, 0 }, i;
    music(M_NONE); clean();
    text(5, 2, "SOUND TEST"); text(5, 6, "MUSIC"); text(5, 9, "SOUND"); text(2, 13, "A PLAY   B LEAVE");
    show();
    while (1) {
        for (i = 0; i < 2; i++) { line[0] = i == row ? C_FACE : 0; set_bkg_tiles(3, 6 + i * 3, 1, 1, line); digits(line, n[i] + 1, 2); set_bkg_tiles(13, 6 + i * 3, 2, 1, line); }
        frame();
        if (down & (J_UP | J_DOWN)) row ^= 1;
        i = row ? 11 : 8;
        if (down & J_RIGHT) { if (n[row] == i) n[row] = 0; else n[row]++; }
        if (down & J_LEFT) { if (n[row]) n[row]--; else n[row] = i; }
        if (down & J_A) { if (row) sfx(n[1]); else { music(M_NONE); music(n[0]); } }
        if (down & J_B) break;
    }
    fade_out(); music(M_NONE);
}
void main(void) {
    u8 *b; u16 best = 0;
    display_off(); SPRITES_8x16;
    snd_init();
    CRITICAL { STAT_REG = STATF_LYC; LYC_REG = 0; add_LCD(lcd); add_VBL(vbl); }
    set_interrupts(LCD_IFLAG | VBL_IFLAG); enable_interrupts();
    while (1) {
        music(M_TITLE); picture(TITLE);
        do frame(); while (!(down & (J_START | J_SELECT)));
        if (down & J_SELECT) { fade_out(); soundtest(); continue; }
        sfx(S_POWER); wait(40); fade_out(); music(M_NONE);
        clean();
        text(1, 3, "WHILE SHAGGY SLEPT,"); text(1, 5, "THE RAT KING STOLE"); text(1, 7, "ALL THE FISH!"); text(1, 10, "A  JUMP"); text(1, 12, "B  RUN AND SWIPE");
        text(1, 15, "GO GET THEM SHAGGY!");
        show(); do frame(); while (!(down & (J_START | J_A))); fade_out();
        stage = 0; lives = 3; score = 0; fishes = 0; check = 0;
        while (1) {
            clean(); theme = stage >> 1;
            text(5, 6, "STAGE"); b = line; b[0] = 27 + (stage >> 1) + 1; b[1] = code('-'); b[2] = 27 + (stage & 1) + 1; set_bkg_tiles(11, 6, 3, 1, b);
            if (stage == 8) text(5, 6, "LAST STAGE");
            text(stage > 7 || theme == 2 ? 4 : 5, 8, stage == 8 ? "THE RAT KING" : PLACE[stage >> 1]);
            b[0] = C_FACE; b[1] = code('X'); b[2] = 27 + lives; set_bkg_tiles(8, 11, 3, 1, b);
            show(); wait(110); fade_out();
            if (play()) { check = 0; if (++stage == NSTAGE) break; }
            else if (!--lives) break;
        }
        if (score > best) best = score;
        if (lives) { music(M_END); picture(ENDPIC); wait(120); do frame(); while (!(down & (J_START | J_A))); fade_out(); }
        else music(M_OVER);
        clean(); text(lives ? 1 : 5, 5, lives ? "THANK YOU SHAGGY!" : "GAME OVER");
        text(3, 9, "SCORE"); digits(line, score, 5); line[5] = 27; set_bkg_tiles(11, 9, 6, 1, line);
        text(3, 11, "BEST"); digits(line, best, 5); line[5] = 27; set_bkg_tiles(11, 11, 6, 1, line);
        show(); wait(60); do frame(); while (!(down & (J_START | J_A))); fade_out();
    }
}
