// The title, the menus, the map and the pages between the stages.
#include "hw.h"
#include <maxmod.h>
static const char *const PLACE[] = { "THE HOUSE", "THE GARDEN", "THE ROOFTOPS", "THE HARBOR", "THE SNOWY HILL", "THE CELLAR", "THE RAT KING" };
static int pt;                                                        // which paper
static void tx(int x, int y, const char *s) { u16 *m = (u16 *)(0x06000000 + 25 * 2048) + y * 32 + x; while (*s) *m++ = code(*s++); }
static void txn(int x, int y, int v, int n) { char b[9]; b[n] = 0; while (n--) { b[n] = '0' + v % 10; v /= 10; } tx(x, y, b); }
static void txm(int y, const char *s) { tx((30 - strlen(s)) / 2, y, s); }
static void paper(int th) {                                           // a dark panel on paper with paw prints
    blank(); pt = th; copy32((void *)0x06000000, FONTT, FONTT_N * 32); memcpy(pal, FONTP, 32); copy32((void *)0x06008000, PAPER, 16 * 32); pal[17] = PAPERP[th * 2]; pal[18] = PAPERP[th * 2 + 1]; pal[0] = 0;
    u16 *m = (u16 *)(0x06000000 + 31 * 2048); for (int i = 0; i < 1024; i++) m[i] = ((i >> 5 & 3) << 2 | (i & 3)) | 1 << 12;
    REG_BG0CNT = 0 | 25 << 8; REG_BG3CNT = 3 | 2 << 2 | 31 << 8; loadfont(); loadgroup(GR_STUFF); loadgroup(GR_FISH);
    REG_WIN0H = 8 << 8 | 232; REG_WIN0V = 10 << 8 | 150; REG_WININ = 0x3f; REG_WINOUT = 0x1f; REG_BLDCNT = 0xc8; REG_BLDY = 11;
    REG_DISPCNT = MODE_0 | BG0_ON | BG3_ON | OBJ_ON | OBJ_1D_MAP | WIN0_ON;
}
static u16 scroll[161];
static void drift(void) { static u32 t; if (vbl & 1) t++; for (int i = 0; i < 161; i++) scroll[i] = t & 63; hline = scroll; hdest = (u16 *)&REG_BG3HOFS; }
static void pages(void) { hide(); drift(); frame(); save_run(); on = 0; }
static void catat_(int x, int y, int f, int fl) { static int l = -1; if (f != l || !(vbl & 15)) loadcat(l = f); catspr(x, y, fl, 0); }
static int sit(void) { int k = vbl >> 4 & 15; return k == 9 ? F_SIT + 3 : F_SIT + (int[]){ 0, 1, 2, 1 }[k & 3]; }
void title(void) {
    static int drop; 
    while (1) {
        blank(); scenery(1, 0); 
        copy32((void *)0x06008000, LOGOT, LOGOT_N * 32); REG_BG1CNT = 1 | 2 << 2 | 27 << 8 | 1 << 14; u16 *m = (u16 *)(0x06000000 + 27 * 2048); for (int y = 0; y < 20; y++) for (int x = 0; x < 30; x++) m[y * 32 + x] = LOGOM[y * 30 + x];
        memcpy(pal + 16, LOGOP, 32); loadfont(); memcpy(pal + 256 + 16, BIGP, 32); extern void bigload(void); bigload(); loadgroup(GR_FISH); loadgroup(GR_BITS);
        REG_DISPCNT = MODE_0 | BG1_ON | BG2_ON | BG3_ON | OBJ_ON | OBJ_1D_MAP; REG_BLDCNT = 0;
        music(M_TITLE); int t = 0, x = 0, big = -1; drop = -110 * 16; int v = 0, lit = 0;
        extern void logoat(int y);
        while (1) {
            t++; x += t & 1; if (lit < 16) bright(++lit);
            v += 9; drop += v; if (drop > 0) { drop = 0; v = v > 40 ? -v / 3 : 0; if (v) sfx(S_BUMP); }
            on = 0; if (t > 60 && !(t & 32)) mid(128, "PRESS START"); if (t > 60) mid(146, "SELECT FOR OPTIONS");
            for (int i = 0; i < 5; i++) { int fx = 250 - ((t + i * 56) % 280), k = SINT[(t * 2 + i * 60) & 255] >> 5; spr(GR_FISH, t >> 3 & 3, fx, 104 + k, HF, 2); }
            bigspr(8, 81); int b = t % 190 > 182 ? 3 : (int[]){ 0, 1, 2, 1 }[t >> 4 & 3]; if (b != big) loadbig(big = b);
            hide(); lines(x, 0, 1); logoat(-(drop >> 4)); frame(); save_run();
            if (t > 20 && (down & (K_START | K_A | K_SEL))) break;
        }
        if (down & K_SEL) {
            fade_out(); static const char *const T[] = { "MUSIC", "SOUND", "ERASE SAVE" }; int row = 0, n[2] = { 0, 0 }, sure = 0;
            music(M_NONE); paper(4); txm(3, "OPTIONS"); for (int i = 0; i < 3; i++) tx(8, 6 + i * 2, T[i]); txm(14, "A PLAY   B LEAVE"); tx(4, 16, save_state() ? "SAVING TO SD CARD" : ""); show();
            while (1) {
                for (int i = 0; i < 3; i++) { tx(6, 6 + i * 2, i == row ? "+" : " "); if (i < 2) txn(20, 6 + i * 2, n[i] + 1, 2); }
                on = 0; catat_(190, 82, sit(), HF); pages();
                if (down & K_DOWN) row = (row + 1) % 3; if (down & K_UP) row = (row + 2) % 3;
                if (row < 2) {
                    int k = row ? S_COUNT : 12; if (down & K_RIGHT) n[row] = (n[row] + 1) % k; if (down & K_LEFT) n[row] = (n[row] + k - 1) % k;
                    if (down & K_A) { if (row) sfx(n[1]); else { music(M_NONE); music(n[0]); } }
                } else if (down & K_A) { if (!sure) { sure = 1; tx(8, 10, "ARE YOU SURE?"); } else { sure = 0; save_fresh(); save_store(); sfx(S_BOOM); tx(8, 10, "ERASED       "); } }
                if (down & K_B) break;
            }
            fade_out(); music(M_NONE); continue;
        }
        sfx(S_POWER); wait(30); fade_out(); music(M_NONE); break;
    }
    stage = -1;
    if (sv.open) return;
    static const char *const S[] = { "ONE SUNNY MORNING,", "SHAGGY WOKE UP TO", "AN EMPTY FISH BOWL.", 0, "THE RAT KING HAD", "TAKEN EVERY FISH", "IN TOWN!", 0, "A      JUMP", "B      RUN AND SWIPE", "DOWN   POUNCE IN THE AIR", "FIND 3 GOLDEN FISH IN EACH" };
    paper(0); music(M_MAP); show();
    for (int p = 0; p < 12; p += 4) {
        for (int i = 0; i < 4; i++) tx(2, 4 + i * 2, "                          ");
        for (int i = 0; i < 4 && S[p + i]; i++) { char b[2] = { 0, 0 }; for (int k = 0; S[p + i][k]; k++) { b[0] = S[p + i][k]; tx(2 + k, 4 + i * 2, b); if (b[0] != ' ' && !(k & 1)) sfx(S_TYPE); for (int w = keys & K_A ? 1 : 3; w; w--) { on = 0; catat_(104, 108, p == 4 ? F_CROUCH : sit(), 0); pages(); if (down & K_START) goto out; } } }
        do { on = 0; catat_(104, 108, sit(), 0); if (vbl & 16) otext(204, 130, "+"); pages(); } while (!(down & (K_START | K_A)));
        if (down & K_START) break;
    }
out: fade_out();
}
int worldmap(void) {                                                  // walk to a stage; 0 goes back to the title
    static int at; if (stage < 0) at = sv.open; int p = STOP[at], to, flip = 0, t = 0;
    if (stage >= 0 && stage == at && at < sv.open) at++;              // a new stage has opened: walk there
    to = STOP[at]; music(M_MAP); pics(MAPPIC, MAPPAL); loadgroup(GR_FISH); loadgroup(GR_STUFF); int lit = 0;
    while (1) {
        int f; t++; if (lit < 16) bright(lit += 2);
        if (p != to) { int q = p; p += p < to ? 1 : -1; if ((t & 1) && p != to) p += p < to ? 1 : -1; if (ROAD[p * 2] > ROAD[q * 2]) flip = 0; else if (ROAD[p * 2] < ROAD[q * 2]) flip = HF; f = F_WALK + (t >> 2 & 7); }
        else {
            f = sit(); int e = at;
            if ((down & (K_RIGHT | K_UP)) && at < sv.open) at++; else if ((down & (K_LEFT | K_DOWN)) && at) at--;
            if (at != e) { to = STOP[at]; sfx(S_BUMP); }
            else if (down & (K_A | K_START)) { sfx(S_POWER); stage = at; wait(20); fade_out(); return 1; }
            else if (down & K_B) { fade_out(); return 0; }
        }
        on = 0; char b[4] = { '1' + at / 2, '-', '1' + (at & 1), 0 };
        otext(6, 150, at == BOSS ? "!!!" : b); otext(38, 150, PLACE[at == BOSS ? 6 : at / 2]);
        for (int i = 0; i < 3 && at < BOSS; i++) { int g = sv.gold[at] >> i & 1; spr(g ? GR_FISH : GR_STUFF, 4, 152 + i * 16, 143, 0, 0); }
        spr(GR_STUFF, 1, 202, 143, 0, 0); onum(219, 150, lives, 2);
        spr(GR_FISH, 4 + (t >> 3 & 3), 4, 2, 0, 0); onum(22, 7, goldcount(), 2); otext(38, 7, "/36");
        catat_(ROAD[p * 2] - 16, ROAD[p * 2 + 1] - 29, f, flip);
        if (at < sv.open && p == to && (t & 16)) otext(ROAD[STOP[at + 1] * 2] - 3, ROAD[STOP[at + 1] * 2 + 1] - 14, "+");
        for (int i = 0; i < sv.open && i <= BOSS; i++) if (i != at) spr(GR_FISH, 13, ROAD[STOP[i] * 2] - 8, ROAD[STOP[i] * 2 + 1] - 10, 0, 1);
        hide(); frame(); save_run();
    }
}
void card(void) {
    static const u8 PP[] = { 0, 1, 2, 3, 5, 4, 4 }; int w = stage == BOSS ? 6 : stage / 2; paper(PP[w]);
    if (stage == BOSS) txm(5, "LAST STAGE"); else { char b[10] = "STAGE 1-1"; b[6] = '1' + w; b[8] = '1' + (stage & 1); txm(5, b); } txm(8, PLACE[w]); show();
    for (int i = 0; i < 80; i++) { on = 0; spr(GR_STUFF, 1, 100, 116, 0, 0); onum(120, 121, lives, lives > 9 ? 2 : 1); catat_(20 + i * 2, 80, F_WALK + (i >> 2 & 7), 0); pages(); if (i > 12 && (down & (K_A | K_START))) break; }
    fade_out();
}
static void scores(const char *s, int all) {
    paper(all ? 0 : 2); txm(3, s); tx(4, 6, "SCORE"); txn(18, 6, score, 6); tx(4, 8, "BEST"); txn(18, 8, sv.best, 6); tx(4, 10, "GOLDEN FISH"); txn(18, 10, goldcount(), 2); tx(20, 10, "/36"); if (goldcount() == 36) txm(12, "EVERY FISH IS HOME. PURRFECT!"); show();
    int t = 0; do { t++; on = 0; catat_(104, 110, all ? F_WIN + (t >> 4 & 1) : F_SLEEP + (t >> 5 & 1), 0); pages(); } while (t < 40 || !(down & (K_START | K_A))); fade_out();
}
void gameover(void) { if (score > (int)sv.best) { sv.best = score; save_store(); } music(M_OVER); scores("GAME OVER", 0); }
void ending(void) {
    static const char *const E[] = { "THE RAT KING RAN AWAY,", "AND EVERY FISH CAME HOME.", "THAT NIGHT THE WHOLE TOWN", "HAD A PARTY FOR SHAGGY.", 0 };
    music(M_END); paper(0); show(); int t = 0;
    for (int i = 0; E[i]; i++) for (int k = 0; k <= (int)strlen(E[i]); k++) { char b[2] = { E[i][k], 0 }; if (b[0]) tx(2 + k, 4 + i * 2, b); for (int w = 0; w < 3; w++) { t++; on = 0; catat_(104, 108, F_WIN + (t >> 4 & 1), 0); pages(); } }
    for (int i = 0; i < 90; i++) { t++; on = 0; catat_(104, 108, F_WIN + (t >> 4 & 1), 0); pages(); } fade_out();
    pics(PHOTO, PHOTOP); on = 0; mid(144, "THANK YOU FOR PLAYING!"); hide(); show(); for (t = 0; t < 150 || !(down & (K_START | K_A)); t++) frame(); fade_out(); scores("GOOD KITTY!", 1);
}
