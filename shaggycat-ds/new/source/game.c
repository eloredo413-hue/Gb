#include "game.h"
#ifndef JMP
#define JMP 74                                                            // a jump from standing: three and a half blocks
#endif
Game g; Bit bit[NB]; unsigned char map[MAPW * ROWS]; int stage, theme, width, lives, fishes, gold, score; uint32_t keys; int chx[64], chy[64], chn;
#ifndef __arm__
uint32_t down;
#endif
static int goldx[3];
const unsigned short KINDS[NKIND] = { 0, SOLID, SOLID | HARD, THIN, SOLID | BOX, SOLID | BOX, SOLID | BOX, SOLID | BOX, SOLID | BOX, SOLID, SOLID | BREAKS, THIN, FISHY, FISHY, SOLID, BELL, GOAL, HURTS, THIN | DOORS, 0, THIN | DOORS, SOLID | HARD };
unsigned rnd(void) { g.seed = g.seed * 1103515245u + 12345u; return g.seed >> 16; }
static unsigned char *cellp(int x, int y) { return &map[(x >> 4) * ROWS + (y >> 4)]; }
static int in(int x, int y) { return y >= 0 && y < ROWS * 16 && x >= 0 && x >> 4 < width; }
int kind(int x, int y) { return in(x, y) ? KINDS[*cellp(x, y)] : 0; }
static int stone(int d, int k) { int x = d > 0 ? g.X + 15 + k : g.X - k; return (kind(x, g.Y + 1) | kind(x, g.Y + 13)) & SOLID; }
/* his nose reaches further than his feet: how far he is drawn away from a wall in front of him (one behind him has a say too) */
int aside(void) { int d = g.face ? -1 : 1, k = 0, b = 0; if (g.wall || g.won || g.warpt || g.dead) return 0; while (k < 9 && !stone(d, k)) k++; while (b < 9 && !stone(-d, b)) b++; if (k == 9) return d * (b < 7 ? 7 - b : 0); return -d * (b < 9 ? (b > k ? (b - k) / 2 : 0) : 9 - k); }
int goldbit(int c) { return c == goldx[0] ? 1 : c == goldx[1] ? 2 : 4; }
static void put(int c, int r, int v) { map[c * ROWS + r] = v; if (chn < 64) chx[chn] = c, chy[chn++] = r; }
void spark(int t, int x, int y, int ax, int ay, int life) { for (int i = 0; i < NB; i++) if (!bit[i].life) { bit[i] = (Bit){ x << 4, y << 4, ax, ay, t, life, life }; return; } }
static void burst(int t, int x, int y, int of) { for (int i = 0; i < NB; i++) if (!bit[i].life) bit[i].of = 0; for (int i = 0; i < 6; i++) spark(t, x + (i & 1) * 6, y + (i & 2) * 3, (i & 1 ? 1 : -1) * (8 + (int)(rnd() & 15)), -20 - (int)(rnd() & 31), 34); if (of) for (int i = 0; i < NB; i++) if (bit[i].life == 34 && bit[i].t == t && !bit[i].of) bit[i].of = of; }
static void ring(int x, int y) { for (int i = 0; i < 6; i++) { static const signed char c[6][2] = { { 20, 0 }, { 10, 17 }, { -10, 17 }, { -20, 0 }, { -10, -17 }, { 10, -17 } }; spark(P_STAR, x, y, c[i][0], c[i][1], 18); } }
int tune(void) { return stage == BOSS ? M_BOSS : stage & 1 ? M_NHOUSE + theme : M_HOUSE + theme; }      // the nights have their own
int bellx, bellt;                                                      // the bell that has been rung, and since when
static Ent *spawn(int t, int x, int y) { for (Ent *e = g.ent; e < g.ent + NE; e++) if (!e->t) { memset(e, 0, sizeof *e); e->t = t; e->x = x; e->y = y; e->d = -1; e->hp = t == E_DOG ? 2 : 1; if (t == E_SPID) e->y = e->was = y > 176 ? 146 : y; return e; } return 0; }
static void earn(int n, int x, int y) { score += n; if (n >= 5) for (int i = 0; i < NB; i++) if (!bit[i].life) { bit[i] = (Bit){ x << 4, y << 4, n, -10, P_NUM, 44, 44 }; return; } }
static void oneup(void) { if (lives < 99) lives++; sfx(S_LIFE); }
static void getfish(void) { fishes++; score++; sfx(S_FISH); if (fishes >= 50) { fishes -= 50; oneup(); } }
static void grab(int c, int r) { int e = map[c * ROWS + r]; put(c, r, B_EMPTY); ring(c * 16 + 4, r * 16 + 4); if (e == B_GOLD) { gold |= goldbit(c); earn(50, c * 16, r * 16 - 8); sfx(S_GOLD); burst(P_STAR, c * 16 + 4, r * 16 + 4, 0); } else getfish(); }
static void beaten(Ent *e, int by);
static int strike(int x, int y, int giant) {                            // a paw, a head or a pounce meets a block
    if (!in(x, y)) return 0;
    int c = x >> 4, r = y >> 4, b = *cellp(x, y), k = KINDS[b]; Ent *e;
    if (k & BREAKS || (giant && k & HARD)) { put(c, r, B_EMPTY); burst(P_SHARD, c * 16 + 4, r * 16 + 4, b); spark(P_DUST, c * 16, r * 16 + 6, -8, -3, 20); spark(P_DUST, c * 16 + 8, r * 16 + 6, 8, -3, 20); sfx(S_CRACK); score++; return 1; }
    if (k & BOX) {
        put(c, r, B_USED); for (int i = 0; i < 4; i++) if (!g.bump[i].t || i == 3) { g.bump[i].t = 14; g.bump[i].c = c; g.bump[i].r = r; break; }
        for (int i = 0; i < 4; i++) spark(P_STAR, c * 16 + (i & 1 ? 15 : -7), r * 16 + (i & 2 ? 10 : -3), i & 1 ? 14 : -14, i & 2 ? 6 : -12, 16);
        for (Ent *q = g.ent; q < g.ent + NE; q++) if (q->t && q->t <= E_BAT && abs(q->x - c * 16) < 14 && abs(q->y + 16 - r * 16) < 4) beaten(q, 1);        // whoever stands on it
        if (b == B_BOX) { spawn(E_POP, c << 4, (r << 4) - 16); getfish(); }
        else { int t = b == B_MILK ? E_MILK : b == B_LIFE ? E_LIFE : b == B_YARN ? E_YARN : E_TUNA; if (giant) t = E_POP; e = spawn(t, c << 4, r << 4); if (e) e->d = g.X < e->x ? -1 : 1; sfx(S_ITEM); }
        return 2;
    }
    return 0;
}
static void hurt(void) {
    if (g.inv || g.dead || g.mega || g.won || g.warpt || dbg_fly) return;
    g.pounce = g.spin = g.flip = 0; if (g.power) { g.power = 0; sfx(S_DOWN); } else { g.hearts--; sfx(S_HURT); }
    if (g.hearts <= 0) { g.dead = 1; g.shake = 12; ring(g.X + 4, g.Y + 2); return; }
    g.inv = 120; g.stop = 7; g.vy = -46; g.vx = g.face ? 22 : -22; g.ground = g.coyote = g.ride = g.wall = g.boing = 0; g.shake = 9; burst(P_STAR, g.X + 4, g.Y, 0); ring(g.X + 4, g.Y + 2);
}
// ------------------------------------------------------------------ things from boxes. What is not needed goes to the pocket below
static void take(int t) {
    if (t == E_LIFE) { oneup(); burst(P_STAR, g.X, g.Y, 0); return; }
    if (t == E_MILK) { if (g.hearts < 3) g.hearts++, sfx(S_POWER); else if (!g.item) g.item = t, sfx(S_COUNT); else earn(20, g.X, g.Y - 16), sfx(S_FISH); }
    else if (t == E_YARN) { if (!g.power) g.power = 1, sfx(S_POWER); else g.item = t, sfx(S_COUNT); }
    else if (t == E_TUNA) { g.mega = 60 * 9; g.power = 0; sfx(S_GROW); music(M_MEGA); g.shake = 10; }
    burst(P_STAR, g.X, g.Y, 0);
}
void drop_item(void) { if (!g.item || g.dead || g.won || g.warpt) return; Ent *e = spawn(g.item, g.X, g.Y - 88); if (!e) return; e->st = 2; e->tm = 20; g.item = 0; sfx(S_ITEM); }
static void addmover(const unsigned char *n) { Mover *m = g.mov[0].t && g.mov[0].x + 160 > g.cam ? &g.mov[1] : &g.mov[0]; m->t = n[2]; m->x = n[0] << 4 | (n[3] & 1) << 12; m->y = n[1] << 4; m->d = m->t == 20 ? 1 : -1; m->n = 0; }
static void movers(void) {
    for (Mover *m = g.mov; m < g.mov + 2; m++) {
        if (!m->t) continue;
        int e = m->t == 20 ? 128 : 56;
        if (m->n > 200) { if (++m->n == 240) m->n = 0; } else if (m->n == e) { m->d = -m->d; m->n = 201; } else { m->n++; if (m->t == 20) m->x += m->d; else m->y += m->d; }
    }
}
// ------------------------------------------------------------------ the cat
static void leap(int v) { g.vy = v; g.coyote = g.buffer = 0; g.ground = g.ride = 0; g.sprung = 0; spark(P_DUST, g.X + 2, g.Y + 10, -8, -4, 16); spark(P_DUST, g.X + 8, g.Y + 10, 8, -4, 16); }
static void cat(void) {
    int k, k2, e, lim, oy, nx, slip = theme == 5 && g.ground;
    if (g.ride) { Mover *m = &g.mov[g.ride - 1]; g.py = (m->y - 16) << 4; if (m->t == 20 && m->n && m->n < 201) g.px += m->d << 4; }
    if (down & (K_A)) g.buffer = 7; else if (g.buffer) g.buffer--;
    if (g.inv) g.inv--;
    if (g.lock) g.lock--;
    if (g.flip) g.flip--;
    if (g.boing) {                                                       // the pad gives way, then shoots the cat up, and trembles a little
        g.boing--; if (g.boing > 14) { g.vx = g.vy = 0; if (keys & K_A) g.sprhigh = 1; return; }
        if (g.boing == 14) { g.vy = g.sprhigh || keys & K_A ? -98 : -88; g.sprung = 1; g.ground = g.coyote = 0; sfx(S_SPRING); spark(P_DUST, g.X - 2, g.Y + 11, -10, -3, 16); spark(P_DUST, g.X + 12, g.Y + 11, 10, -3, 16); }
    }
    int run = keys & (K_B | K_Y | K_X), act = down & (K_B | K_Y | K_X);
    lim = run ? 34 : 20; g.skid = 0; g.crouch = g.ground && (keys & K_DOWN) && !g.mega;
    if (g.inv < 90 && !g.lock && !g.spin) {
        int a = slip ? 1 : 2, L = keys & K_LEFT, R = keys & K_RIGHT; if (g.crouch) L = R = 0;
        if (slip && (R ? g.vx < 0 : L && g.vx > 0)) a = g.tick & 1; if (slip && run) lim += 5;      /* on ice he gets going almost as fast as ever, and faster still, but it takes him long to stop or to turn */
        if (R) { g.face = 0; if (g.vx < -8 && g.ground) g.skid = 1; if (g.vx < lim) g.vx += a; else if (g.vx > lim) g.vx -= a; }
        else if (L) { g.face = 1; if (g.vx > 8 && g.ground) g.skid = 1; if (g.vx > -lim) g.vx -= a; else if (g.vx < -lim) g.vx += a; }
        else { a = slip ? !(g.tick & 7) : g.crouch ? 1 : 2; if (g.vx >= a) g.vx -= a; else if (g.vx <= -a) g.vx += a; else g.vx = 0; }
    }
    if (act && !g.swipe && !g.pounce && !g.wall) {
        g.swipe = 16;
        if (g.power) { int n = 0; for (Ent *q = g.ent; q < g.ent + NE; q++) n += q->t == E_BALL; if (n < 2) { Ent *q = spawn(E_BALL, g.X + (g.face ? -8 : 8), g.Y - 2); if (q) q->d = g.face ? -1 : 1, q->vy = 10; sfx(S_THROW); } else sfx(S_SWIPE); } else sfx(S_SWIPE);
    }
    if (g.swipe) { g.swipe--; if (g.swipe == 12) { nx = g.face ? g.X - 5 : g.X + 20; strike(nx, g.Y + 5, 0); if (((g.Y + 5) >> 4) != ((g.Y + 13) >> 4)) strike(nx, g.Y + 13, 0); } }
    // a giant cat walks through everything but the ground
    if (g.mega) {
        if (!--g.mega) { g.inv = 70; sfx(S_DOWN); music(tune()); }
        for (int x = g.X - 14 + (g.vx >> 4); x <= g.X + 30 + (g.vx >> 4); x += 15) for (int y = g.Y - 36; y <= g.Y + 13; y += 12) strike(x, y, 1);
    }
    // across
    nx = g.px + g.vx; if (stage == BOSS && g.ground) nx += g.tilt / 128;
    if (nx < g.bounds0 << 4) { nx = g.bounds0 << 4; g.vx = 0; }
    int X = nx >> 4, Y = g.py >> 4, hit = 0;
    if (g.vx > 0) { k = kind(X + 12, Y - 4) | kind(X + 12, Y + 4) | kind(X + 12, Y + 15); if (k & SOLID) { nx = (((X + 12) & ~15) - 13) << 4; g.vx = 0; hit = 1; } }
    else if (g.vx < 0) { k = kind(X + 3, Y - 4) | kind(X + 3, Y + 4) | kind(X + 3, Y + 15); if (k & SOLID) { nx = (((X + 3) & ~15) + 13) << 4; g.vx = 0; hit = 1; } }
    if (!hit && g.vx > 0 && (kind(X + 16, Y + 15) & DOORS)) nx = (((X + 16) & ~15) - 17) << 4, g.vx = 0, hit = 1; else if (!hit && g.vx < 0 && (kind(X - 1, Y + 15) & DOORS)) nx = (((X - 1) & ~15) + 17) << 4, g.vx = 0, hit = 1;      // a cardboard box: his nose stops at it, not inside
    g.px = nx; if (g.px > g.bounds1 << 4) { g.px = g.bounds1 << 4; g.vx = 0; }
    X = g.X = g.px >> 4;
    // walls: slide down slowly, and jump off
    int side = keys & K_RIGHT ? 1 : keys & K_LEFT ? -1 : 0, was = g.wall; g.wall = 0; (void)hit;
    if (!g.ground && !g.pounce && !g.mega && g.inv < 90) {
        if (g.wallt && !--g.wallt) {}
        for (int d = -1; d < 2; d += 2) { int wx = d > 0 ? X + 14 : X + 1; if ((kind(wx, Y + 2) & SOLID) && (kind(wx, Y + 13) & SOLID)) { if (side == d && g.vy > 0) g.wall = d; if (g.wall == d || (side == d && g.vy > -20)) { g.wallt = 8 * d; } } }
        if (g.wall && !was) sfx(S_WALL);
        int d = g.wall ? g.wall : 0;
        if (d && g.buffer) { leap(-70); g.vx = -d * 32; g.face = d > 0; g.lock = 11; g.wall = 0; g.flip = 0; g.combo = 0; g.sprung = 0; sfx(S_JUMP); spark(P_STAR, X + (d > 0 ? 12 : 0), Y + 8, 0, 0, 12); }
        if (g.wall) { g.face = g.wall > 0 ? 0 : 1; if (!(g.tick & 7)) spark(P_DUST, X + (g.wall > 0 ? 12 : 0), Y + 2, 0, -4, 14); }
    }
    // up and down
    if (g.coyote) g.coyote--;
    if (g.combot) { if (!--g.combot) g.combo = 0; }
    if (g.buffer && g.coyote) {
        int fast = abs(g.vx) >= 26;
        if (g.combo == 2 && g.combot && fast) { leap(-JMP - 14); g.flip = 34; g.combo = 0; sfx(S_FLIP); static unsigned char mew; if (!(mew++ & 3)) sfx(S_MEOW); }
        else if (g.combo == 1 && g.combot && fast) { leap(-JMP - 6); g.combo = 2; sfx(S_JUMP); }
        else { leap(-JMP - (g.mega ? 6 : 0)); g.combo = 1; sfx(S_JUMP); }
        g.combot = 0;
    }
    if ((down & K_DOWN) && !g.ground && !g.pounce && !g.ride && !g.wall && g.inv < 90) { g.pounce = 1; g.spin = 14; g.swipe = g.flip = 0; g.vy = 0; g.vx = 0; sfx(S_POUNCE); }
    if (g.spin) { g.spin--; g.vy = -6; if (!g.spin) g.vy = 50; }
    else g.vy += g.pounce ? 9 : g.vy < 0 && (g.sprung || (keys & K_A)) ? 3 : 6;
    lim = g.pounce ? 88 : g.wall ? 18 : 62; if (g.vy > lim) g.vy = lim;
    oy = Y; g.py += g.vy; Y = g.py >> 4;
    if (g.vy >= 0) {
        g.ground = 0; g.ride = 0;
        k = kind(X + 4, Y + 16); k2 = kind(X + 11, Y + 16);
        if (g.pounce == 1 && g.vy > 40 && ((k | k2) & (BREAKS | BOX | (g.mega ? HARD : 0)))) { int a = strike(X + 4, Y + 16, g.mega), b = strike(X + 11, Y + 16, g.mega); g.shake = 8; if (a == 1 || b == 1) { g.vy = 20; Y = (Y & ~15); g.py = Y << 4; k = kind(X + 4, Y + 16); k2 = kind(X + 11, Y + 16); } }
        if (((k | k2) & SOLID) || (((k | k2) & THIN) && ((oy + 15) >> 4) < ((Y + 16) >> 4))) {
            Y &= ~15;
            if (g.wasair) { spark(P_DUST, X - 2, Y + 11, -10, -3, 16); spark(P_DUST, X + 12, Y + 11, 10, -3, 16); g.stomps = 0; if (g.combo) g.combot = 12; }
            if (g.pounce) { g.shake = 10; sfx(S_BOOM); g.pounce = 0; ring(X + 4, Y + 10); g.combo = 0; } else if (g.mega && g.wasair) { g.shake = 8; sfx(S_BOOM); }
            g.py = Y << 4; g.vy = 0; g.ground = 1; g.coyote = 5; g.sprung = 0; g.flip = 0;
            if (in(X + 7, Y + 16)) {
                e = *cellp(X + 7, Y + 16);
                if (e == B_SPRING) { g.spx = (X + 7) >> 4; g.spy = (Y + 16) >> 4; g.boing = 22; g.sprhigh = g.buffer = 0; }
                else if (e == B_CRUMB) { nx = (X + 7) >> 4; k2 = (Y >> 4) + 1; for (k = 0; k < 6; k++) if (g.cr[k].t && g.cr[k].c == nx && g.cr[k].r == k2) break; if (k == 6) for (k = 0; k < 6; k++) if (!g.cr[k].t) { g.cr[k].t = 26; g.cr[k].c = nx; g.cr[k].r = k2; break; } }
                else if ((e == B_CIN || e == B_CEND) && (down & K_DOWN) && !g.mega) { g.warp = e; g.warpt = 1; g.vx = 0; g.px = ((X + 7) & ~15) << 4; sfx(S_WARP); return; }
            }
        } else for (k = 0; k < 2; k++) { Mover *m = &g.mov[k]; if (m->t && X + 11 >= m->x && X + 4 < m->x + 32 && oy + 10 <= m->y && Y + 16 >= m->y) { Y = m->y - 16; g.py = Y << 4; g.vy = 0; g.ground = 1; g.coyote = 5; g.sprung = g.pounce = g.flip = 0; g.ride = k + 1; break; } }
    } else {
        g.ride = 0; e = 0;
        if (kind(X + 7, Y - 6) & SOLID) { strike(X + 7, Y - 6, g.mega); e = 1; }
        else if ((kind(X + 4, Y - 6) | kind(X + 11, Y - 6)) & SOLID) { e = 1; if (KINDS[*cellp(X + 4, Y - 6)] & BOX) strike(X + 4, Y - 6, 0); else if (KINDS[*cellp(X + 11, Y - 6)] & BOX) strike(X + 11, Y - 6, 0); }
        if (e) { Y = ((Y - 6) & ~15) + 22; g.py = Y << 4; g.vy = 0; g.flip = 0; sfx(S_BUMP); }
    }
    g.wasair = !g.ground; g.Y = Y;
    if (Y > ROWS * 16 + 2) { g.dead = 2; if (theme != 0 && theme != 2) { sfx(S_SPLASH); for (k = 0; k < 8; k++) spark(P_DROP, X + k * 2, DEEP + 2, k * 8 - 28, -50 - (int)(rnd() & 15), 40); } return; }
    // what the cat is touching. A giant reaches a lot further
    if (g.mega) for (int c = (X - 12) >> 4; c <= (X + 27) >> 4; c++) for (int r = MAX_((Y - 38) >> 4, 0); r <= (Y + 13) >> 4; r++) if (c >= 0 && c < width && r < ROWS && KINDS[map[c * ROWS + r]] & FISHY) grab(c, r);
    if (in(X + 7, 208) && *cellp(X + 7, 208) == B_BELL && Y > 120) { put((X + 7) >> 4, 13, B_EMPTY); g.check = X >> 4; bellx = (X + 7) >> 4; bellt = 0; sfx(S_BELL); earn(5, X, Y - 16); burst(P_STAR, X, Y, 0); }
    for (k = -3; k < 16; k += 8) {
        e = kind(X + 7, Y + k); if (!(e & (FISHY | HURTS))) continue;
        if (e & HURTS) { if (k > 8 && ((Y + 13) & 15) > 5) hurt(); }
        else grab((X + 7) >> 4, (Y + k) >> 4);
    }
    if (in(X + 7, 208) && *cellp(X + 7, 208) == B_POST && Y > 88) {        // the scratching post: the higher, the better
        g.won = 1; g.posth = CLAMP_((208 - Y) / 16, 0, 7); g.vx = g.vy = 0; g.mega = g.pounce = g.flip = g.wall = 0; g.px = (((X + 7) & ~15) - 6) << 4; g.X = g.px >> 4; g.face = 0;
        if (g.posth >= 6) oneup(); else sfx(S_GOLD);
        earn(g.posth >= 6 ? 100 : 10 + g.posth * 10, X, Y - 12);
    }
}
static void warp(void) {                                                 // into a box, and out of another
    g.warpt++;
    if (g.warpt == 34) {
        int c = -1; if (g.warp == B_CIN) { g.hidden = 1; for (int x = STAGES[stage].w; x < width; x++) if (!(kind(x * 16, 208) & SOLID)) { c = x + 1; break; } g.bounds0 = STAGES[stage].w * 16; g.bounds1 = width * 16 - 16; music(M_BONUS); }
        else { g.hidden = 0; for (int x = 0; x < STAGES[stage].w; x++) if (map[x * ROWS + 13] == B_COUT) c = x; g.bounds0 = 0; g.bounds1 = STAGES[stage].w * 16 - 16; music(tune()); }
        if (c < 0) c = 2;
        g.px = c << 8; g.py = (g.hidden ? 60 : 200) << 4; g.X = c * 16; g.Y = g.py >> 4; memset(g.ent, 0, sizeof g.ent); memset(g.mov, 0, sizeof g.mov); g.cam = -9999; sfx(S_WARP);
        if (!g.hidden) { const unsigned char *n = STAGES[stage].foes; g.next = 0; while (n[g.next * 4 + 2] != 255 && (n[g.next * 4] | (n[g.next * 4 + 3] & 1) << 8) < c + 5) g.next++; }
    }
    if (g.warpt == 40) { g.warpt = 0; g.wasair = 1; g.ground = 0; g.coyote = 0; g.vy = g.hidden ? 0 : -58; g.vx = g.hidden ? 0 : 10; g.sprung = 1; }
}
// ------------------------------------------------------------------ everybody else
static int solidfor(Ent *e) { int x = e->d < 0 ? e->x : e->x + 15; return x < 0 || x >> 4 >= width || (kind(x, e->y + 8) & SOLID) || !(kind(x, e->y + 16) & (SOLID | THIN)); }
static void walk(Ent *e) { if (solidfor(e)) { e->d = -e->d; if (solidfor(e)) { e->d = g.X < e->x ? -1 : 1; return; } } e->x += e->d; }      // no room either way: stands and looks
static void beaten(Ent *e, int by) {
    int n = e->t == E_DOG || e->t == E_ROBO ? 10 : 5; if (by == 0) { g.stomps++; n *= MIN_(g.stomps, 8); if (g.stomps == 6) oneup(); }
    earn(n, e->x, e->y - 12); e->was = e->t; e->t = E_GONE; e->tm = 0; e->vy = by ? -36 : -44; e->d = g.X < e->x ? 1 : -1; e->st = 0; ring(e->x + 4, e->y + 4); sfx(S_HIT);
}
static void thrown(Ent *e, int by) {                                  // a dog that was hit flies off, lands on his back, sees stars, and gets up angry. st: 4 in the air, 2 on his back, 3 angry
    e->st = 4; e->tm = 0; e->vy = by ? -44 : -30; e->d = g.X < e->x ? -1 : 1; sfx(S_HIT); spark(P_STAR, e->x + 4, e->y, 0, 0, 12);
}
static int lands(Ent *e, int oy) { return ((kind(e->x + 4, e->y + 16) | kind(e->x + 11, e->y + 16)) & (SOLID | THIN)) && ((oy + 15) >> 4) < ((e->y + 16) >> 4); }
static void kinghit(int b);
static void entities(void) {
    int t, dx, dy, near, X = g.X, Y = g.Y, c; Ent *e; const unsigned char *n;
    while (!g.hidden && (n = STAGES[stage].foes + g.next * 4)[2] != 255 && ((c = n[0] | (n[3] & 1) << 8) << 4) < g.cam + VIEW + 32) { if (n[2] < 20) { e = spawn(n[2], c << 4, n[1] << 4); if (e && n[2] == E_PUFFER) { int l = c, r = c; while (l > 0 && map[(l - 1) * ROWS + ROWS - 1] == B_EMPTY) l--; while (r < width - 1 && map[(r + 1) * ROWS + ROWS - 1] == B_EMPTY) r++; e->x = (l + r) * 8; } }      /* in the middle of his pool */ else { static unsigned char q[4]; memcpy(q, n, 4); addmover(q); } g.next++; }
    for (e = g.ent; e < g.ent + NE; e++) {
        t = e->t; if (!t) continue;
        dx = e->x - X; if (dx < -220 || dx > 310 || e->y > 300) { e->t = 0; continue; }
        e->tm++; e->age++; near = dx < 96 && dx > -96;
        switch (t) {
            case E_MOUSE: case E_ROBO: if (e->tm & 1) walk(e); break;
            case E_CRAB: if (e->tm & 64) walk(e); break;
            case E_PUFFER:
                if (e->tm & 64) { e->y = 290; e->st = 0; continue; }
                dy = e->tm & 63; if (dy == 1) { sfx(S_SPLASH); spark(P_DROP, e->x, DEEP, -16, -40, 30); spark(P_DROP, e->x + 10, DEEP, 16, -40, 30); }
                e->st = dy > 32; e->y = 256 - ((dy * (64 - dy)) >> 4); e->d = dx > 0 ? -1 : 1; break;
            case E_BIRD: e->x--; if (!(e->tm & 1)) e->y += e->tm & 32 ? 1 : -1; break;
            case E_BAT:
                if (!e->st) { if (near && Y > e->y) { e->st = 1; e->tm = 0; e->d = dx > 0 ? -1 : 1; } }
                else { e->x += e->d; if (e->st == 1) { if (e->tm < 60) { if (e->y < Y - 2) e->y += 1 + (e->tm & 1); } else e->st = 2; } else if (e->tm & 1) e->y--; if (e->y < -40) { e->t = 0; continue; } }
                break;
            case E_SPID: if (e->st == 0) { if (dx < 44 && dx > -44) e->st = 1; } else if (e->st == 1) { e->y += 2; if (e->y > 202) e->st = 2; } else if (e->tm & 1) { if (--e->y <= e->was) e->st = 0; } break;
            case E_DOG:
                if (e->st == 4) {
                    e->vy += 4; if (e->vy > 64) e->vy = 64; dy = e->y; e->y += e->vy >> 4; int x = e->d < 0 ? e->x + 15 : e->x; if (x > 2 && !(kind(x, e->y + 8) & SOLID)) e->x -= e->d * (1 + (e->tm & 1));
                    if (e->vy > 0 && lands(e, dy)) { e->y &= ~15; e->st = 2; e->tm = 0; sfx(S_BUMP); spark(P_DUST, e->x - 2, e->y + 11, -10, -3, 16); spark(P_DUST, e->x + 12, e->y + 11, 10, -3, 16); }
                } else if (e->st == 2) { if (e->tm > 110) { e->st = 3; e->tm = 0; e->d = dx > 0 ? -1 : 1; } }
                else if (e->st == 3) { if (e->tm > 110 || solidfor(e)) e->st = 0, e->tm = 0; else if (e->tm > 12) { e->x += e->d * 2; if (!(e->tm & 7)) spark(P_DUST, e->x + 8, e->y + 11, -e->d * 8, -4, 12); } }
                else if (!e->st) { e->d = dx > 0 ? -1 : 1; if (near && e->y - Y < 40 && Y - e->y < 24) { e->st = 1; e->tm = 0; } }
                else if (e->tm > 18) { if (e->tm < 94 && !solidfor(e)) { e->x += e->d; if (!(e->tm & 3)) e->x += e->d; if (!(e->tm & 7)) spark(P_DUST, e->x + 8, e->y + 11, -e->d * 8, -4, 12); } else e->st = 0; }
                break;
            case E_FROG:
                if (!e->st) { e->d = dx > 0 ? -1 : 1; if (e->tm > 56 && near) { e->st = 1; e->vy = -52; e->tm = 0; } }
                else { e->vy += 3; if (e->vy > 60) e->vy = 60; dy = e->y; e->y += e->vy >> 4; int x = e->d < 0 ? e->x : e->x + 15; if (!(kind(x, e->y + 8) & SOLID)) e->x += e->d; if (e->vy > 0 && lands(e, dy)) { e->y &= ~15; e->st = 0; e->tm = 0; } }
                break;
            case E_MILK: case E_LIFE: case E_YARN: case E_TUNA:
                if (e->tm > 250) e->tm = 20;
                if (e->st == 2) { e->vy = 26; dy = e->y; e->y += e->tm & 1 ? 2 : 1; if (dy > Y && lands(e, dy)) e->y &= ~15, e->st = 1; if (e->age > 900) e->t = 0; break; }
                if (e->tm <= 16 && e->age <= 16) { e->y--; break; }
                if ((e->y & 15) || !(kind(e->x + 7, e->y + 16) & (SOLID | THIN))) { e->y += 2; if (kind(e->x + 7, e->y + 16) & (SOLID | THIN) && (e->y & 15) < 2) e->y &= ~15; e->st = 1; if (e->x & 15) e->x += e->d; }
                else if (!e->st) { if (kind(e->d < 0 ? e->x : e->x + 15, e->y + 8) & SOLID) e->d = -e->d; e->x += e->d; }
                break;
            case E_BALL:                                                    // hops along the ground
                e->vy += 5; if (e->vy > 56) e->vy = 56; dy = e->y; e->y += e->vy >> 4; e->x += e->d * 3;
                if (e->vy > 0 && lands(e, dy)) { e->y &= ~15; e->vy = -34; }
                { int x = e->x + 8 + e->d * 5; if (e->age > 90 || (kind(x, e->y + 8) & SOLID)) { if (kind(x, e->y + 8) & BREAKS) strike(x, e->y + 8, 0); ring(e->x + 4, e->y + 4); e->t = 0; sfx(S_BUMP); continue; } }
                for (Ent *q = g.ent; q < g.ent + NE; q++) if (q->t && q->t <= E_CHEESE && abs(q->x - e->x) < 15 && abs(q->y - e->y) < 16) { if (q->t == E_DOG && q->st == 4) continue; if (!--q->hp) beaten(q, 1); else thrown(q, 1); ring(e->x + 4, e->y + 4); e->t = 0; break; }
                if (e->t && stage == BOSS && g.khp && !g.kinv && abs(e->x - 24 - g.kx) < 30 && e->y > (g.ky >> 4)) { e->t = 0; ring(e->x + 4, e->y + 4); kinghit(1); }
                continue;
            case E_PUFF: if (e->tm > 19) e->t = 0; continue;
            case E_POP: e->y--; if (e->tm > 16) e->t = 0; continue;
            case E_GONE: e->vy += 4; if (e->vy > 70) e->vy = 70; e->y += e->vy >> 4; e->x += e->d; continue;
            case E_CHEESE: e->x += e->d * 2; e->vy += 3; e->y += e->vy >> 4; if (e->y > 212 && e->x > 22 && e->x < 218) { e->t = E_PUFF; e->tm = 0; } if (e->t == E_PUFF) continue; break;
        }
        dx = e->x - X; dy = e->y - Y; if (g.dead || g.won) continue;
        if (t <= E_CHEESE && g.mega && dx < 30 && dx > -30 && dy < 18 && dy > -44) { beaten(e, 1); g.shake = 4; continue; }
        if (t <= E_CHEESE && g.swipe > 5 && dy > -16 && dy < 16 && (g.face ? dx < 3 && dx > -30 : dx > -3 && dx < 30)) { if (t == E_DOG && e->st == 4) continue; g.swipe = 5; if (t == E_CHEESE || !--e->hp) beaten(e, 1); else thrown(e, 1); continue; }
        int big = g.mega && t >= E_MILK && t <= E_TUNA && dx < 30 && dx > -30 && dy < 18 && dy > -48;
        if (!big && (dx > 13 || dx < -13 || dy < -13 || dy > 17)) continue;
        if (t >= E_MILK && t <= E_TUNA) { if (e->age < 16 && !e->st) continue; e->t = 0; take(t); continue; }
        if (t == E_DOG && e->st == 4) continue;                          // it is flying: harmless
        if (t != E_CHEESE && ((g.vy > 0 && dy > 4) || g.pounce)) {
            int hard = g.pounce; g.vy = keys & K_A ? -60 : -40; g.sprung = 0; g.ground = 0; g.pounce = g.spin = 0;
            if (t == E_ROBO && !hard) { sfx(S_CLANK); spark(P_STAR, e->x + 4, e->y - 4, 0, -8, 12); continue; }
            if (hard || !--e->hp) beaten(e, 0); else thrown(e, 0);
        } else if (t != E_DOG || e->st != 2) hurt();
    }
}
// ------------------------------------------------------------------ the Rat King: 64 dots tall, his feet at ky + 64
#define KFLOOR (160 << 4)
static void cheese(int x, int y, int d, int v) { Ent *e = spawn(E_CHEESE, x, y); if (e) { e->d = d; e->vy = v; } }
static void kset(int m) { g.kmode = m; g.kmt = 0; }
static void thud(void) {                                              // he lands: everything shakes
    g.ky = KFLOOR; g.kv = 0; g.squash = 10; g.tiltv += (g.kx - 96) / 2; g.shake = 16; sfx(S_BOOM);
    for (int i = 0; i < 6; i++) spark(P_DUST, g.kx + 2 + i * 11, 218, (i - 3) * 10 + 5, -6, 20);
}
static void kinghit(int b) {
        g.khp -= b; if (g.khp < 0) g.khp = 0; g.kinv = 80; earn(20, g.kx + 24, g.ky >> 4); sfx(S_HIT); burst(P_STAR, g.X, g.Y + 8, 0); g.shake = 8;
        if (g.khp <= 4 && g.khp + b > 4) { Ent *e = spawn(E_YARN, 120, 80); if (e) e->st = 1; }
        if (!g.khp) { music(M_NONE); sfx(S_ROAR); g.inv = 400; g.shake = 20; g.kv = 0; kset(K_OUCH); for (Ent *e = g.ent; e < g.ent + NE; e++) if (e->t == E_CHEESE) { e->t = E_PUFF; e->tm = 0; } }
        else if (g.kmode != K_LEAP) kset(K_OUCH);
}
static void king(void) {
    int dx = g.X + 8 - (g.kx + 32), t, b = 0; g.kmt++;
    if (g.squash) g.squash--;
    if (!g.khp) {                                                        // beaten: he sways, sees stars, and is gone in a cloud. The cat cannot slide off any more
        g.tilt -= g.tilt / 16; g.tiltv = 0; if (g.kinv) g.kinv--;
        if (g.px < 36 << 4) { g.px += 24; if (g.vx < 0) g.vx = 0; } if (g.px > 204 << 4) { g.px -= 24; if (g.vx > 0) g.vx = 0; }
        if (g.kmode == K_OUCH) { if (g.ky < KFLOOR) { g.kv += 3; g.ky += g.kv; if (g.ky >= KFLOOR) thud(); } else if (g.kmt > 40) kset(K_DIZZY); }
        else if (g.kmode == K_DIZZY) { if (g.kmt > 60 && !(g.kmt & 7)) { spawn(E_PUFF, g.kx + (rnd() & 47), (g.ky >> 4) + 8 + (rnd() & 47)); sfx(S_HIT); } if (g.kmt > 118) { for (t = 0; t < 5; t++) spawn(E_PUFF, g.kx + t * 29 % 45, (g.ky >> 4) + 8 + t * 9); g.shake = 12; sfx(S_BOOM); kset(K_OFF); } }
        else if (g.kmt > 44 && g.ground) g.won = 1;
        return;
    }
    {   // the platform tips under the king's weight, a little under the cat's; it swings before it settles
        int want = ((g.ky < KFLOOR ? 0 : (g.kx - 96) * 7 / 4) + (g.ground ? (g.X - 120) / 4 : 0)) * 16; if (g.kmode == K_COME) want = 0;
        g.tiltv += (want - g.tilt) / 48; g.tiltv -= g.tiltv / 14; g.tilt += g.tiltv; if (g.tilt > 1920) { g.tilt = 1920; g.tiltv = 0; } if (g.tilt < -1920) { g.tilt = -1920; g.tiltv = 0; }
    }
    if (g.kinv) g.kinv--;
    switch (g.kmode) {
        case K_COME: if (g.kmt > 24) { if (g.kv < 72) g.kv += 3; g.ky += g.kv; if (g.ky >= KFLOOR) { thud(); kset(K_LAND); g.kt = -1; } } break;      // he drops in from above
        case K_ROAR: if (g.kmt == 8) { sfx(S_ROAR); g.shake = 26; } if (g.kmt > 46) { kset(K_WALK); g.kt = 16; } break;
        case K_LAND: if (g.kmt > (g.khp < 4 ? 12 : 18)) { if (g.kt < 0) kset(K_ROAR); else { kset(K_WALK); g.kt = 14 + g.khp * 6; } } break;
        case K_WALK:
            if (!(g.kmt & 15) || g.kmt == 1) g.kd = dx > 0 ? 1 : -1;
            if ((g.kmt % 3 == 0 || (g.khp < 4 && g.kmt % 3 == 1)) && (dx > 16 || dx < -16) && g.kx + g.kd >= 28 && g.kx + g.kd <= 164) g.kx += g.kd;
            if (--g.kt <= 0) { g.kd = dx > 0 ? 1 : -1; kset(rnd() & 3 ? K_CROUCH : K_WIND); }
            break;
        case K_CROUCH: if (g.kmt > 13) { kset(K_LEAP); g.kv = -44 - (int)(rnd() & 15); if (g.khp < 4) sfx(S_ROAR); } break;
        case K_LEAP:
            g.ky += g.kv; g.kv += 3;
            if (g.kd > 0) { if (g.kx < 164) g.kx++; } else if (g.kx > 28) g.kx--;
            if (g.ky >= KFLOOR) { thud(); kset(K_LAND); g.kt = 0; if (g.khp < 4) { cheese(g.kx + 8, 202, -1, -30); cheese(g.kx + 40, 202, 1, -30); } }
            break;
        case K_WIND: if (g.kmt > 17) { cheese(g.kx + 24 + g.kd * 12, 176, g.kd, -26); sfx(S_THROW); kset(K_THROW); } break;
        case K_THROW: if (g.kmt == 10 && g.khp < 4) cheese(g.kx + 24 + g.kd * 12, 176, g.kd, -40); if (g.kmt > 20) { kset(K_WALK); g.kt = g.khp > 3 ? 20 : 8; } break;
        case K_OUCH: if (g.kmt > 26) { if (g.khp <= 4 && !g.rage) { g.rage = 1; kset(K_ROAR); } else kset(K_CROUCH); } break;
    }
    if ((g.kmode == K_COME && g.ky < 0) || g.dead) return;
    t = g.ky >> 4;                                                       // meeting the cat
    if (g.swipe > 5 && !g.kinv && g.Y + 14 > t + 8 && (g.face ? dx > 0 && dx < 54 : dx < 0 && dx > -54)) { b = 1; g.swipe = 5; }
    else if (dx > -28 && dx < 28 && g.Y + 15 > t + 10 && g.Y < t + 62) {
        if (g.vy > 0 && g.Y < t + 20) { b = 1 + (g.pounce != 0); g.vy = -60; g.ground = 0; g.sprung = 1; g.pounce = g.spin = 0; } else if (!g.kinv) hurt();
    }
    if (b && !g.kinv) kinghit(b);
}
// ------------------------------------------------------------------ a stage
void load_stage(int n) {
    bellx = bellt = 0;
    const Stage *s = &STAGES[n]; stage = n; theme = s->theme; width = s->all; memset(map, 0, sizeof map); memcpy(map, s->map, width * ROWS);
    int k = 0; goldx[0] = goldx[1] = goldx[2] = -1;
    for (int i = 0; i < width * ROWS; i++) if (map[i] == B_GOLD && k < 3) { goldx[k] = i / ROWS; if (gold & (1 << k)) map[i] = B_EMPTY; k++; }
}
static void camera(int now) {
    int m0 = g.bounds0, m1 = g.bounds1 + 16 - VIEW, want, wy;
    if (g.ground || g.ride) { if (g.vx > 10 && g.look < 34) g.look++; else if (g.vx < -10 && g.look > -34) g.look--; }
    want = CLAMP_(g.X - (VIEW / 2 - 8) + g.look, m0, m1); if (stage == BOSS) { g.cam = (256 - VIEW) / 2; g.camy = 56; return; }
    if (g.cam < -9000) now = 1;
    if (now) g.cam = want; else if (want > g.cam + 4) g.cam += 4; else if (want < g.cam - 4) g.cam -= 4; else g.cam = want;
    wy = CLAMP_(g.Y - 88, 0, 64); if (!g.won && !g.ground && !g.wall && g.Y > g.camy + 40 && g.Y < g.camy + 130) wy = g.camy;
    if (now) g.camy = wy; else { int d = wy - g.camy; g.camy += CLAMP_(d / 8 + (d > 0) - (d < 0), -5, 5); }
}
void begin(void) {
    int x = g.check ? g.check : 2, it = g.item, ck = g.check; unsigned sd = g.seed;
    memset(&g, 0, sizeof g); g.item = it; g.check = ck; g.seed = sd | 1; memset(bit, 0, sizeof bit); chn = 0;
    const unsigned char *n = STAGES[stage].foes; while (n[g.next * 4 + 2] != 255 && (n[g.next * 4] | (n[g.next * 4 + 3] & 1) << 8) < x) g.next++;
    if (ck) map[ck * ROWS + 13] = map[(ck + 1) * ROWS + 13] = B_EMPTY;
    g.px = x << 8; g.py = 208 << 4; g.X = x << 4; g.Y = 208; g.hearts = 3; g.ground = g.coyote = 1; g.timer = 400; g.bounds1 = STAGES[stage].w * 16 - 16;
    g.khp = stage == BOSS ? 8 : 0; g.kx = 152; g.ky = -80 << 4; g.kt = 100; g.kd = -1; kset(K_COME); camera(1); dbg_fly = 0; dbg_new = 240;
}
#define GS(x) g.x
#define LEFTMOST (g.bounds0 << 4)
#define RIGHTMOST (g.bounds1 << 4)
#define LOWEST (224 << 4)
#define BELLROW 13
#define FOEL 4
#define FOEE 2
#define FOEC(q) ((q)[0] | ((q)[3] & 1) << 8)
#define REWIND g.next = 0
#define NEXTFOE (STAGES[stage].foes + g.next * 4)
#define FOESTEP g.next++
#define FREE g.wall = g.flip = g.spin = g.crouch = g.combo = g.mega = 0
#define E_BALLS
#include "../../../shaggycat-advance/source/debug.h"
void step(void) {
    int i; g.tick++; chn = 0; if (dbg_on && !g.warpt && !g.won) { debug(); if (dbg_skip) return; }
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) { b->life--; if (b->t == P_RING) continue; if (b->t != P_NUM) b->x += b->vx; b->y += b->vy; if (b->t == P_SHARD || b->t == P_DROP) b->vy += 3; }
    if (g.shake) g.shake--;
    if (g.stop) { g.stop--; return; }                                     // for a moment everything stands still
    for (i = 0; i < 4; i++) if (g.bump[i].t) g.bump[i].t--;
    if (g.warpt) { warp(); if (g.warpt == 34) camera(1); return; }
    if (g.won) {                                                          // down the post, then he is proud of himself
        if (stage == BOSS) { if (!g.ground) cat(); g.won++; return; }
        if (g.won < 20) g.won++; else if (g.Y < 208) { g.Y += 3; if (g.Y > 208) g.Y = 208; g.py = g.Y << 4; if (!(g.tick & 3)) sfx(S_COUNT); if (!(g.tick & 3)) spark(P_DUST, g.X + 12, g.Y, 6, -8, 14); } else { g.won++; g.ground = 1; if (g.won == 24) music(M_CLEAR); if (g.won > 24 && g.won < 44) { g.X += 2 - (g.won & 1 ? 0 : g.won > 40); g.px = g.X << 4; } }
        camera(0); entities(); return;
    }
    if (g.vx || !g.ground || keys) g.still = 0; else g.still++;
    movers(); if (!dbg_fly) cat(); if (g.dead) return;
    for (i = 0; i < 6; i++) if (g.cr[i].t && !--g.cr[i].t) { put(g.cr[i].c, g.cr[i].r, B_EMPTY); burst(P_SHARD, g.cr[i].c * 16 + 4, g.cr[i].r * 16, B_CRUMB); sfx(S_CRACK); }
    if (g.skid && !(g.tick & 3)) spark(P_DUST, g.X + 4, g.Y + 11, 0, -4, 14);
    if (g.ground && abs(g.vx) > 28 && !(g.tick & 7)) spark(P_DUST, g.X + (g.face ? 10 : -2), g.Y + 11, 0, -3, 12);
    if (g.flip && !(g.tick & 3)) spark(P_STAR, g.X + 4, g.Y + 4, 0, 0, 14);
    if (g.still > 420 && !(g.tick & 63)) spark(P_ZED, g.X + 14, g.Y - 10, 3, -6, 60);
    camera(dbg_fly);
    if (stage == BOSS) king();
    entities();
    if (g.won || g.dead || dbg_fly) return;
    if (++g.tsub == 50) { g.tsub = 0; if (g.timer) { g.timer--; if (!g.timer) g.dead = 1; } }
}
