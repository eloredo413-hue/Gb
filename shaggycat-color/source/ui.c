#pragma bank 1
#include "game.h"
// ------------------------------------------------------------------ the save: battery memory in the cartridge
typedef struct { u8 magic[4], open, gold[11]; u16 best; u8 sum; } Save;
static Save sv; u8 crowned; static u8 at;                        // open: the furthest stage; at: where the cat stands on the map
static u8 sum(void) { u8 i, s = 0x5a, *p = (u8 *)&sv; for (i = 0; i < sizeof(Save) - 1; i++) s = (s << 1 | s >> 7) ^ *p++; return s; }
static void store(void) { sv.sum = sum(); ENABLE_RAM; SWITCH_RAM(0); memcpy((u8 *)0xA000, &sv, sizeof sv); DISABLE_RAM; }
static void fresh(void) { memset(&sv, 0, sizeof sv); memcpy(sv.magic, "SHAG", 4); }
u8 goldcount(void) BANKED { u8 i, n = 0; for (i = 0; i < 11; i++) { if (sv.gold[i] & 1) n++; if (sv.gold[i] & 2) n++; if (sv.gold[i] & 4) n++; } return n; }
void save_load(void) BANKED {
    ENABLE_RAM; SWITCH_RAM(0); memcpy(&sv, (u8 *)0xA000, sizeof sv); DISABLE_RAM;
    if (memcmp(sv.magic, "SHAG", 4) || sv.sum != sum() || sv.open > 10) fresh();
    at = sv.open; crowned = goldcount() == 30;
}
void save_stage(void) BANKED {
    sv.gold[stage] |= gold; if (stage == sv.open && stage < 10) sv.open++;
    if (score > sv.best) sv.best = score;
    crowned = goldcount() == 30; store();
}
// ------------------------------------------------------------------ screens
static const char *const PLACE[] = { "THE HOUSE", "THE GARDEN", "THE ROOFTOPS", "THE HARBOR", "THE CELLAR", "THE RAT KING" };
static u8 len(const char *s) { u8 n = 0; while (*s++) n++; return n; }
static void mid(u8 y, const char *s) { text((20 - len(s)) >> 1, y, s); }
static void drift(void) { if (tick & 1) { scx++; scy--; } }          // the paw prints wander
static void pages(void) { frame(); drift(); }
static void hold(u8 n) { while (n--) { pages(); if (down & (J_START | J_A)) break; } }
static void walker(u8 x) {                                       // the cat strolls along the top of the frame
    u8 f = x & 128 ? (tick & 32 ? F_SIT : F_SIT2) : (tick & 8 ? F_WALK1 : F_WALK2); x &= 127;
    on = 0; cam = 0; spr1(x + (f == F_SIT || f == F_SIT2 ? 4 : 8), 26, T_EYES + (f << 1), 1); spr(x, 26, f << 2, 0); hide(on);
}
static void type(u8 y, const char *s) {                          // letter by letter, with a purr
    u8 x = 1;
    while (*s) { line[0] = code(*s++); if (line[0]) { cells(x, y, 1); if (x & 1) sfx(S_TYPE); } x++; pages(); if (!(keys & (J_A | J_B))) pages(); walker(x < 64 ? 72 | 128 : 0); if (down & J_START) return; }
}
static void options(void) {
    static const char *const T[] = { "MUSIC", "SOUND", "ERASE SAVE" };
    u8 row = 0, n[2] = { 0, 0 }, i, sure = 0;
    music(M_NONE); clean(); mid(2, "OPTIONS"); for (i = 0; i < 3; i++) text(5, 4 + i * 2, T[i]); mid(10, "A PLAY   B LEAVE"); show();
    while (1) {
        for (i = 0; i < 3; i++) { line[0] = i == row ? C_ARROW : 0; cells(3, 4 + i * 2, 1); if (i < 2) { digits(line, n[i] + 1, 2); cells(14, 4 + i * 2, 2); } }
        pages(); walker(72 | 128);
        if (down & J_DOWN) row = row == 2 ? 0 : row + 1;
        if (down & J_UP) row = row ? row - 1 : 2;
        if (row < 2) {
            i = row ? 13 : NSONG - 1;
            if (down & J_RIGHT) { if (n[row] == i) n[row] = 0; else n[row]++; }
            if (down & J_LEFT) { if (n[row]) n[row]--; else n[row] = i; }
            if (down & J_A) { if (row) sfx(n[1]); else { music(M_NONE); music(n[0]); } }
        } else if (down & J_A) {
            if (!sure) { sure = 1; text(5, 8, "ARE YOU SURE?"); } else { sure = 0; fresh(); store(); at = 0; crowned = 0; sfx(S_BOOM); text(5, 8, "ERASED       "); }
        }
        if (down & J_B) break;
    }
    fade_out(); music(M_NONE);
}
static void story(void) {
    static const char *const T[] = { "ONE SUNNY MORNING,", "SHAGGY WOKE UP TO", "AN EMPTY FISH BOWL", 0,
        "THE RAT KING HAD", "TAKEN EVERY FISH", "IN TOWN!", 0, "A  JUMP", "B  RUN AND SWIPE", "FIND 3 GOLDEN FISH", "IN EACH STAGE." };
    u8 p, i;
    theme = 0; clean(); show();
    for (p = 0; p < 12; p += 4) {
        for (i = 0; i < 4; i++) { memset(line, 0, 18); cells(1, 2 + (i << 1), 18); }
        for (i = 0; i < 4; i++) if (T[p + i]) { type(2 + (i << 1), T[p + i]); if (down & J_START) goto out; }
        do { pages(); walker(72 | 128); line[0] = tick & 16 ? C_ARROW : 0; cells(17, 10, 1); } while (!(down & (J_START | J_A)));
        if (down & J_START) break;
    }
out:
    fade_out();
}
void title(void) BANKED {
    while (1) {
        music(M_TITLE); picture(0);
        do {                                                     // the coloured letters ride a wave
            static const u8 L[] = { T_BIGC, T_BIGO, T_BIGL, T_BIGO, T_BIGR }, C[] = { 4, 6, 1, 3, 7 }, W[] = { 0, 1, 2, 3, 3, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0 };
            u8 i;
            frame(); text(5, 0, tick & 32 ? "           " : "PRESS START");
            on = 0; for (i = 0; i < 5; i++) spr1(104 + i * 9, 76 - W[((tick >> 2) - i * 2) & 15], L[i], C[i]);
            hide(on);
        } while (!(down & (J_START | J_SELECT)));
        if (down & J_SELECT) { fade_out(); options(); continue; }
        sfx(S_POWER); wait(40); fade_out(); music(M_NONE); break;
    }
    if (!sv.open) story();
    stage = 255;
}
static void label(void) {
    u8 i;
    memset(line, 0, 20); cells(0, 0, 20); cells(0, 1, 20);
    if (at == 10) line[1] = code('!'); else { line[1] = 28 + (at >> 1); line[2] = code('-'); line[3] = 28 + (at & 1); }
    cells(0, 0, 4); text(5, 0, PLACE[at == 10 ? 5 : at >> 1]);
    if (at < 10) { for (i = 0; i < 3; i++) line[i] = sv.gold[at] & (1 << i) ? C_GOLD : C_NOGOLD; cells(1, 1, 3); }
    line[0] = C_FACE; line[1] = code('X'); line[2] = 27 + lives; cells(8, 1, 3);
    line[0] = C_GOLD; digits(line + 1, goldcount(), 2); line[3] = 0; cells(15, 1, 3);
}
u8 worldmap(void) BANKED {                                       // walk to a stage; 0 goes back to the title
    s16 x, y, tx, ty; u8 mv = 0, f, flip = 0;
    if (stage != 255 && stage == at && at < sv.open) mv = 1;     // a new stage has opened: walk there
    x = NODE[at << 1]; y = NODE[(at << 1) + 1]; if (mv) at++;
    tx = NODE[at << 1]; ty = NODE[(at << 1) + 1]; if (!mv) { x = tx; y = ty; }
    x <<= 4; y <<= 4; tx <<= 4; ty <<= 4; cam = 0;
    music(M_MAP); picture(2); label();
    while (1) {
        frame();
        if (x != tx || y != ty) {
            for (f = 0; f < 14; f++) { if (x < tx) { x++; flip = 0; } else if (x > tx) { x--; flip = S_FLIPX; } if (y < ty) y++; else if (y > ty) y--; }
            f = tick & 8 ? F_WALK1 : F_WALK2;
        } else {
            f = tick & 32 ? F_SIT : F_SIT2;
            if ((down & (J_RIGHT | J_UP)) && at < sv.open) { at++; mv = 2; }
            else if ((down & (J_LEFT | J_DOWN)) && at) { at--; mv = 2; }
            if (mv == 2) { mv = 0; tx = (s16)NODE[at << 1] << 4; ty = (s16)NODE[(at << 1) + 1] << 4; sfx(S_BUMP); label(); }
            if (down & (J_A | J_START)) { sfx(S_POWER); stage = at; wait(30); fade_out(); return 1; }
            if (down & J_B) { fade_out(); return 0; }
        }
        on = 0;
        { u8 e = f == F_SIT || f == F_SIT2 ? 4 : 8; s16 sx = (x >> 4) - 8, sy = (y >> 4) - 14; if (f == F_WALK1) e = 8; spr1(sx + (flip ? 8 - e : e), sy, T_EYES + (f << 1), 1 | flip); if (sx < 0) sx = 0; spr(sx, sy, f << 2, flip); }
        hide(on);
    }
}
void card(void) BANKED {
    u8 i;
    clean();
    if (stage == 10) mid(3, "LAST STAGE"); else { text(5, 3, "STAGE"); line[0] = 28 + (stage >> 1); line[1] = code('-'); line[2] = 28 + (stage & 1); cells(11, 3, 3); }
    mid(5, PLACE[stage == 10 ? 5 : stage >> 1]); line[0] = C_FACE; line[1] = code('X'); line[2] = 27 + lives; cells(8, 9, 3);
    walker(0); show(); for (i = 0; i < 100; i++) { pages(); walker(i); } fade_out();
}
static void scores(const char *s) {
    theme = crowned ? 0 : 2; clean(); mid(2, s); text(2, 4, "SCORE"); digits(line, score, 5); line[5] = 27; cells(12, 4, 6);
    text(2, 6, "BEST"); digits(line, sv.best, 5); line[5] = 27; cells(12, 6, 6);
    text(2, 8, "GOLDEN FISH"); digits(line, goldcount(), 2); cells(16, 8, 2);
    if (crowned) mid(10, "SHAGGY IS KING!");
    show(); hold(60); do { pages(); walker(72 | 128); } while (!(down & (J_START | J_A))); fade_out();
}
void gameover(void) BANKED { if (score > sv.best) { sv.best = score; store(); } music(M_OVER); scores("GAME OVER"); }
void ending(void) BANKED { music(M_END); picture(1); wait(120); do frame(); while (!(down & (J_START | J_A))); fade_out(); scores("THANK YOU SHAGGY!"); }
