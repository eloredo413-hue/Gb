#pragma bank 1
#include "game.h"
// ------------------------------------------------------------------ the save: battery memory in the cartridge
typedef struct { u8 magic[4], open, gold[NSTAGE]; u16 best; u8 sum; } Save;
static Save sv; u8 crowned; static u8 at;                        // open: the furthest stage; at: where the cat stands on the map
static u8 sums(const u8 *p, u8 n) { u8 s = 0x5a; while (n--) s = (s << 1 | s >> 7) ^ *p++; return s; }
static u8 sum(void) { return sums((u8 *)&sv, sizeof(Save) - 1); }
static void store(void) { sv.sum = sum(); ENABLE_RAM; SWITCH_RAM(0); memcpy((u8 *)0xA000, &sv, sizeof sv); DISABLE_RAM; }
static void fresh(void) { memset(&sv, 0, sizeof sv); memcpy(sv.magic, "SHA2", 4); }
u8 goldcount(void) BANKED { u8 i, n = 0; for (i = 0; i < NSTAGE; i++) { if (sv.gold[i] & 1) n++; if (sv.gold[i] & 2) n++; if (sv.gold[i] & 4) n++; } return n; }
void save_load(void) BANKED {
    u8 old[19];
    ENABLE_RAM; SWITCH_RAM(0); memcpy(&sv, (u8 *)0xA000, sizeof sv); memcpy(old, (u8 *)0xA000, 19); DISABLE_RAM;
    if (!memcmp(old, "SHAG", 4) && old[18] == sums(old, 18) && old[4] < 11) {   // saved before there was snow: the cellar has moved up by two stages
        fresh(); sv.open = old[4] < 8 ? old[4] : old[4] + 2; memcpy(sv.gold, old + 5, 8); memcpy(sv.gold + 10, old + 13, 3); sv.best = old[16] | (u16)old[17] << 8; store();
    }
    if (memcmp(sv.magic, "SHA2", 4) || sv.sum != sum() || sv.open > BOSS) fresh();
    at = sv.open; crowned = goldcount() == 3 * BOSS;
}
void save_stage(void) BANKED {
    sv.gold[stage] |= gold; if (stage == sv.open && stage < BOSS) sv.open++;
    if (score > sv.best) sv.best = score;
    crowned = goldcount() == 3 * BOSS; store();
}
// ------------------------------------------------------------------ screens
static const char *const PLACE[] = { "THE HOUSE", "THE GARDEN", "THE ROOFTOPS", "THE HARBOR", "THE SNOWY HILL", "THE CELLAR", "THE RAT KING" };
static u8 len(const char *s) { u8 n = 0; while (*s++) n++; return n; }
static void mid(u8 y, const char *s) { text((20 - len(s)) >> 1, y, s); }
static void drift(void) { if (tick & 1) { scx++; scy--; } }          // the paw prints wander
static void pages(void) { frame(); drift(); }
static void walker(u8 x) {                                       // the cat strolls along the top of the frame
    u8 f = x & 128 ? (tick & 32 ? F_SIT : F_SIT2) : (tick & 8 ? F_WALK1 : F_WALK2); x &= 127;
    on = 0; cam = 0; spr1(x + (f == F_SIT || f == F_SIT2 ? 4 : 8), 25, T_EYES + (f << 1), 1); spr(x, 25, f << 2, 0); hide(on);
}
static void type(u8 y, const char *s) {                          // letter by letter, with a purr
    u8 x = 1;
    while (*s) { line[0] = code(*s++); if (line[0]) { cells(x, y, 1); if (x & 1) sfx(S_TYPE); } x++; pages(); if (!(keys & (J_A | J_B))) pages(); walker(x < 64 ? 72 | 128 : 0); if (down & J_START) return; }
}
static void options(void) {
    static const char *const T[] = { "MUSIC", "SOUND", "ERASE SAVE" };
    u8 row = 0, n[2] = { 0, 0 }, i, sure = 0;
    music(M_NONE); clean(); mid(2, "OPTIONS"); for (i = 0; i < 3; i++) text(5, 4 + i * 2, T[i]); mid(10, "A PLAY   B LEAVE"); walker(72 | 128); show();
    while (1) {
        for (i = 0; i < 3; i++) { line[0] = i == row ? C_ARROW : 0; cells(3, 4 + i * 2, 1); if (i < 2) { digits(line, n[i] + 1, 2); cells(14, 4 + i * 2, 2); } }
        pages(); walker(72 | 128);
        if (down & J_DOWN) row = row == 2 ? 0 : row + 1;
        if (down & J_UP) row = row ? row - 1 : 2;
        if (row < 2) {
            i = row ? 14 : NSONG - 1;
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
    theme = 0; clean(); walker(0); show();
    for (p = 0; p < 12; p += 4) {
        for (i = 0; i < 4; i++) { memset(line, 0, 18); cells(1, 2 + (i << 1), 18); }
        for (i = 0; i < 4; i++) if (T[p + i]) { type(2 + (i << 1), T[p + i]); if (down & J_START) goto out; }
        do { pages(); walker(72 | 128); line[0] = tick & 16 ? C_ARROW : 0; cells(17, 10, 1); } while (!(down & (J_START | J_A)));
        if (down & J_START) break;
    }
out:
    fade_out();
}
static u8 cheat;                                                  // the secret code: every stage is open until the title comes back
#define OPEN (cheat ? BOSS : sv.open)
void title(void) BANKED {
    static const u8 CODE[] = { J_UP, J_DOWN, J_LEFT, J_RIGHT, J_A, J_B, J_SELECT };
    u8 n = 0; cheat = dbg = 0;
    while (1) {
        music(M_TITLE); picture(0);
        do {                                                     // the coloured letters ride a wave
            static const u8 L[] = { T_BIGC, T_BIGO, T_BIGL, T_BIGO, T_BIGR }, C[] = { 4, 6, 1, 3, 7 }, W[] = { 0, 1, 2, 3, 3, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0 };
            u8 i;
            frame(); text(5, 0, tick & 32 ? "           " : "PRESS START");
            on = 0; for (i = 0; i < 5; i++) spr1(104 + i * 9, 76 - W[((tick >> 2) - i * 2) & 15], L[i], C[i]);
            hide(on); if (down) n = down == CODE[n] ? n + 1 : down == J_UP;
        } while (n < 7 && !(down & (J_START | J_SELECT)));
        if (n == 7) cheat = 1; else
        if (down & J_SELECT) { fade_out(); options(); continue; }
        sfx(S_POWER); wait(40); fade_out(); music(M_NONE); if (cheat) { dbg = 1; debughelp(); } break;
    }
    if (!sv.open && !cheat) story();
    stage = 255; if (at > OPEN) at = sv.open;
}
static void label(void) {
    u8 i;
    memset(line, 0, 20); cells(0, 0, 20); cells(0, 1, 20);
    if (at == BOSS) line[1] = code('!'); else { line[1] = 28 + (at >> 1); line[2] = code('-'); line[3] = 28 + (at & 1); }
    cells(0, 0, 4); text(5, 0, PLACE[at >> 1]);
    if (at < BOSS) { for (i = 0; i < 3; i++) line[i] = sv.gold[at] & (1 << i) ? C_GOLD : C_NOGOLD; cells(1, 1, 3); }
    line[0] = C_FACE; line[1] = code('X'); line[2] = 27 + lives; cells(8, 1, 3);
    line[0] = C_GOLD; digits(line + 1, goldcount(), 2); line[3] = 0; cells(15, 1, 3);
}
u8 worldmap(void) BANKED {                                       // walk to a stage; 0 goes back to the title
    u16 p, to, q; u8 f, e, flip = 0; s16 sx, sy;                 // p: where the cat is along the road
    if (dbg && stage != 255) at = stage;
    p = STOP[at];
    if (stage != 255 && stage == at && at < OPEN) at++;       // a new stage has opened: walk there
    to = STOP[at]; cam = 0;
    music(M_MAP); picture(2); label();
    while (1) {
        frame();
        if (p != to) {
            q = p; if (p < to) p++; else p--;
            if (ROAD[p << 1] > ROAD[q << 1]) flip = 0; else if (ROAD[p << 1] < ROAD[q << 1]) flip = S_FLIPX;
            f = tick & 8 ? F_WALK1 : F_WALK2;
        } else {
            f = tick & 32 ? F_SIT : F_SIT2; e = at;
            q = at << 2; q = WAYS[down & J_RIGHT ? q : down & J_LEFT ? q + 1 : down & J_UP ? q + 2 : q + 3];      // the way the road goes
            if (down & (J_RIGHT | J_LEFT | J_UP | J_DOWN)) { if (q == 1 && at < OPEN) at++; else if (q == 2) at--; }
            if (at != e) { to = STOP[at]; sfx(S_BUMP); label(); }
            else if (down & (J_A | J_START)) { sfx(S_POWER); stage = at; wait(30); fade_out(); return 1; }
            else if (down & J_B) { fade_out(); return 0; }
        }
        on = 0; e = f == F_SIT || f == F_SIT2 ? 4 : 8;
        sx = (s16)ROAD[p << 1] - 8; sy = (s16)ROAD[(p << 1) + 1] - 14;
        spr1(sx + (flip ? 8 - e : e), sy, T_EYES + (f << 1), 1 | flip);
        spr(sx, sy, f << 2, flip);
        hide(on);
    }
}
void card(void) BANKED {
    u8 i;
    clean();
    if (stage == BOSS) mid(3, "LAST STAGE"); else { text(5, 3, "STAGE"); line[0] = 28 + (stage >> 1); line[1] = code('-'); line[2] = 28 + (stage & 1); cells(11, 3, 3); }
    mid(5, PLACE[stage >> 1]); line[0] = C_FACE; line[1] = code('X'); line[2] = 27 + lives; cells(8, 9, 3);
    walker(0); show(); for (i = 0; i < 100; i++) { pages(); walker(i); } fade_out();
}
static void scores(const char *s) {
    theme = crowned ? 0 : 2; clean(); mid(2, s); text(2, 4, "SCORE"); digits(line, score, 5); line[5] = 27; cells(12, 4, 6);
    text(2, 6, "BEST"); digits(line, sv.best, 5); line[5] = 27; cells(12, 6, 6);
    text(2, 8, "GOLDEN FISH"); digits(line, goldcount(), 2); cells(16, 8, 2);
    if (crowned) mid(10, "SHAGGY IS KING!");
    walker(72 | 128); show(); do { pages(); walker(72 | 128); } while (!(down & (J_START | J_A))); fade_out();
}
void gameover(void) BANKED { if (score > sv.best) { sv.best = score; store(); } music(M_OVER); scores("GAME OVER"); }
void ending(void) BANKED { music(M_END); picture(1); wait(120); do frame(); while (!(down & (J_START | J_A))); fade_out(); scores("THANK YOU SHAGGY!"); }
