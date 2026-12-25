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
static void catat_(int x, int y, int f, int fl) { static int l = -1; if (f != l || !(vbl & 15)) loadcat(l = f); catspr(x, y, fl, fl & BEHIND ? 2 : fl & MIDDLE ? 1 : 0); }
static int sit(void) { int k = vbl >> 4 & 15; return k == 9 ? F_SIT + 3 : F_SIT + (int[]){ 0, 1, 2, 1 }[k & 3]; }
int cheat;                                                            // the secret code: every stage is open until the title comes back
#define OPEN (cheat ? BOSS : sv.open)
void title(void) {
    static const u16 CODE[] = { K_UP, K_DOWN, K_LEFT, K_RIGHT, K_A, K_B, K_SEL }; static int drop; int n = 0, code = 0; cheat = dbg_on = dbg_fly = dbg_skip = 0;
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
            for (int i = 0; i < 5; i++) { int a = (t / 2 + i * 51) & 255; spr(GR_FISH, t >> 3 & 3, 160 + (SINT[(a + 64) & 255] * 56 >> 8), 110 - (SINT[a] * 9 >> 8), a < 128 ? HF : 0, 2); }
            bigspr(-13, 81); int b = t % 190 > 182 ? 3 : (int[]){ 0, 1, 2, 1 }[t >> 4 & 3]; if (b != big) loadbig(big = b);
            hide(); lines(x, 0, 1); logoat(-(drop >> 4)); frame(); save_run();
            int was = n; for (int i = 0; i < 10 && n < 7; i++) if (down & 1 << i) { if (1 << i == CODE[n]) n++; else if (!n || 1 << i != CODE[n - 1]) n = 1 << i == K_UP; }      // the same key twice in a row does no harm
            if (n == 7 || (down & K_START && keys & (K_L | K_R))) { code = 1; break; }
            if (down & K_A && (n == 5 || was == 5)) continue;
            if (t > 20 && (down & (K_START | K_A | K_SEL))) break;
        }
        if (code) cheat = dbg_on = 1; else if (down & K_SEL) {
            fade_out(); static const char *const T[] = { "MUSIC", "SOUND", "ERASE SAVE" }; int row = 0, n[2] = { 0, 0 }, sure = 0;
            music(M_NONE); paper(4); txm(3, "OPTIONS"); for (int i = 0; i < 3; i++) tx(8, 6 + i * 2, T[i]); txm(13, "A PLAY   B LEAVE"); { extern int sndfix; char v[] = "VERSION 3   SOUND 0"; v[18] += sndfix; txm(17, v); } tx(4, 16, save_state() ? "SAVING TO SD CARD" : ""); show();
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
    if (sv.open || cheat) return;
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
// the map: an island of 512 x 256 dots in two layers on a moving sea; the cat walks along the road and the picture follows
void layer(int n, int x, int y);
static u16 wave[2][162];
static int heading(int from, int step) {                              // which way does the road leave this stage? -> the key for it
    int n = STOP[BOSS], a = STOP[from], b = a + step * 12; if (b < 0 || b > n) return 0;
    int x = ROAD[b * 2] - ROAD[a * 2], y = ROAD[b * 2 + 1] - ROAD[a * 2 + 1]; return abs(x) > abs(y) ? x > 0 ? K_RIGHT : K_LEFT : y > 0 ? K_DOWN : K_UP;
}
int mapat;
#define at mapat
int worldmap(void) {                                                  // walk to a stage; 0 goes back to the title
    int hid = 0; if (stage < 0) at = sv.open; int p = STOP[at], to, flip = 0, t = 0, lit = 0;
    if (stage >= 0 && stage == at && at < OPEN) at++;              // a new stage has opened: walk there
    to = STOP[at]; music(M_MAP); blank();
    copy32((void *)0x06000000, LANDT, LANDT_N * 32); copy32((void *)0x06008000, THINGT, THINGT_N * 32); memcpy(pal, ISLEP, 512);
    u16 *a = (u16 *)(0x06000000 + 26 * 2048), *b = a + 2048, *f = b + 2048, *q = f + 1024;         // land, things, plates, sea
    for (int y = 0; y < 32; y++) for (int x = 0; x < 64; x++) { int i = (x & 31) + y * 32 + (x & 32 ? 1024 : 0); a[i] = LANDM[y * 64 + x]; b[i] = THINGM[y * 64 + x]; if (x < 32) q[i] = SEAM[(y & 3) * 4 + (x & 3)]; if (x < 30 && y < 20) f[i] = FRAMEM[y * 30 + x]; }
    REG_BG0CNT = 0 | 30 << 8; REG_BG1CNT = 1 | 2 << 2 | 28 << 8 | 1 << 14; REG_BG2CNT = 2 | 26 << 8 | 1 << 14; REG_BG3CNT = 3 | 31 << 8;
    loadfont(); loadgroup(GR_FISH); loadgroup(GR_STUFF); loadgroup(GR_NODE); loadgroup(GR_CLOUD); loadgroup(GR_GULL); loadgroup(GR_BITS);
    int cx = ROAD[p * 2] - 120, cy = ROAD[p * 2 + 1] - 76; cx = cx < 0 ? 0 : cx > 272 ? 272 : cx; cy = cy < 0 ? 0 : cy > 96 ? 96 : cy; cx <<= 4; cy <<= 4;
    REG_BLDCNT = 0x3f00; REG_BLDALPHA = 0x060b;                       // clouds are seen through
    REG_DISPCNT = MODE_0 | BG0_ON | BG1_ON | BG2_ON | BG3_ON | OBJ_ON | OBJ_1D_MAP;
    while (1) {
        int fr, go = 0; t++; if (lit < 16) bright(lit += 2);
        if (p != to) { int o = p; for (int i = 0; i < 2 && p != to; i++) p += p < to ? 1 : -1; if (ROAD[p * 2] > ROAD[o * 2]) flip = 0; else if (ROAD[p * 2] < ROAD[o * 2]) flip = HF; fr = F_WALK + (t >> 2 & 7); }
        else {
            fr = sit(); int e = at;
            if (down & 0xf0) {                                        // the key that points along the road; otherwise right and up go on, left and down go back
                int n = heading(at, 1), l = heading(at, -1);
                if (down & n) go = 1; else if (down & l) go = -1; else go = down & (K_RIGHT | K_UP) ? 1 : -1;
                at += go; if (at < 0 || at > OPEN || at > BOSS) at = e;
            }
            if (at != e) { to = STOP[at]; sfx(S_BUMP); }
            else if (down & (K_A | K_START)) { sfx(S_POWER); stage = at; for (int i = 0; i < 24; i++) { on = 0; catat_(ROAD[p * 2] - 16 - (cx >> 4), ROAD[p * 2 + 1] - 28 - (cy >> 4) - (SINT[i * 5] >> 5), F_WIN, 0); hide(); frame(); } fade_out(); REG_BLDCNT = 0; return 1; }
            else if (down & K_B) { fade_out(); REG_BLDCNT = 0; return 0; }
        }
        int x = ROAD[p * 2], y = ROAD[p * 2 + 1], wx = x - 120, wy = y - 76; wx = wx < 0 ? 0 : wx > 272 ? 272 : wx; wy = wy < 0 ? 0 : wy > 96 ? 96 : wy;
        cx += ((wx << 4) - cx) / 10; cy += ((wy << 4) - cy) / 10; int sx = cx >> 4, sy = cy >> 4;
        on = 0; char s[4] = { '1' + at / 2, '-', '1' + (at & 1), 0 };
        // the plates
        otext(14, 141, at == BOSS ? "!!!" : s); otext(44, 141, PLACE[at == BOSS ? 6 : at / 2]);
        for (int i = 0; i < 3 && at < BOSS; i++) { int g = sv.gold[at] >> i & 1; spr(g ? GR_FISH : GR_STUFF, 4, 178 + i * 17, 136, 0, 0); }
        spr(GR_STUFF, 1, 192, 5, 0, 0); onum(212, 10, lives, 2); spr(GR_FISH, 4 + (t >> 3 & 3), 8, 5, 0, 0); onum(28, 10, goldcount(), 2); otext(44, 10, "/36");
        // the birds come first, so they fly in front of the cat; the plates (priority 0) lie over both. Behind a house the cat is behind the layer of things
        for (int i = 0; i < 3; i++) { int gx = ((t * (2 + i) >> 1) + i * 230) % 640 - 40 - sx; spr(GR_GULL, t >> 3 & 3, gx, 40 + i * 74 - sy + (SINT[(t + i * 90) & 255] >> 5), 0, 1); }
        hid = HIDE[p]; if (hid) catat_(x - 16 - sx, y - 28 - sy, fr, flip | BEHIND); else catat_(x - 16 - sx, y - 28 - sy, fr, flip | MIDDLE);
        for (int i = 0; i <= BOSS; i++) {                             // closed, open, won
            int nx = ROAD[STOP[i] * 2] - 8 - sx, ny = ROAD[STOP[i] * 2 + 1] - 9 - sy; if (i == OPEN && i > at && p == to) otext(nx + 4, ny - 9 + (t >> 4 & 1), "+");
            spr(GR_NODE, i > OPEN ? 0 : i < sv.open || (i == BOSS && sv.crown) ? 3 : t & 16 ? 2 : 1, nx, ny, 0, 1);
        }
        for (int i = 0; i < 6; i++) { int bx = ((t >> 2) + i * 107) % 600 - 40 - sx, by = 10 + i * 83 % 210 - sy; spr(GR_CLOUD, 0, bx, by, GLASS, 1); }
        for (int i = 0; i < 6; i++) if ((t + i * 20) % 90 < 24) spr(GR_BITS, 1 + ((t + i * 20) % 90 >> 3), (i * 151 + 30) % 500 - sx, (i * 97 + 225) % 250 - sy, 0, 2);
        hide(); layer(1, sx, sy); layer(2, sx, sy); layer(0, 0, 0);
        u16 *w = wave[t & 1]; for (int i = 0; i < 161; i++) w[i] = sx + (t >> 3) + (SINT[((i + sy) * 6 + t * 2) & 255] >> 7); layer(3, w[0], sy + (t >> 4)); hline = w; hdest = (u16 *)&REG_BG3HOFS;
        frame(); save_run();
    }
}
#undef at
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
    pics(PHOTO, PHOTOP); on = 0; mid(150, "THANK YOU FOR PLAYING!"); hide(); show(); for (t = 0; t < 150 || !(down & (K_START | K_A)); t++) frame(); fade_out(); scores("GOOD KITTY!", 1);
}
