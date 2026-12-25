// The rules: no hardware in here, so that the same code also runs in the tests on a PC.
#include "game.h"
extern int dbg_fly, dbg_new;
Ent ent[NE]; Mover mov[2]; Bit bit[NB]; EW u8 map[256 * ROWS];
int stage, theme, width, lives, hearts, fishes, inv, gold, shake, score, timer, tick, check;
int px, py, vx, vy, X, Y, face, ground, dead, won, swipe, pounce, still, anim, ride, cam, camy, skid;
int tilt, squash; static int tiltv;
int khp, kx, ky, kv, kd, kt, kinv, kmode, kmt; u32 keys, down;
int boing, spx, spy;                                                  // a spring that was stepped on: how long still, and where it stands
int chx[8], chn;
static int rage, coyote, buffer, sprung, tsub, goldx[3], wasair, look, end; static u32 seed = 7;
static struct { s16 c, r; u8 t; } cr[6];                              // crumbling boards
static const u8 *next;
u32 rnd(void) { seed = seed * 1103515245u + 12345u; return seed >> 16; }
static u8 *cellp(int x, int y) { return &map[(x >> 4) * ROWS + (y >> 4)]; }
int kind(int x, int y) { if (y < 0 || y > 175 || x < 0 || x >> 4 >= width) return 0; return KINDS[*cellp(x, y)]; }
int goldbit(int c) { return c == goldx[0] ? 1 : c == goldx[1] ? 2 : 4; }
static void put(int c, int r, int v) { map[c * ROWS + r] = v; if (chn < 8) chx[chn++] = c; }
void spark(int t, int x, int y, int ax, int ay, int life) { for (int i = 0; i < NB; i++) if (!bit[i].life) { bit[i] = (Bit){ x << 4, y << 4, ax, ay, t, life }; return; } }
static void burst(int t, int x, int y) { for (int i = 0; i < 4; i++) spark(t, x + (i & 1) * 6, y + (i & 2) * 3, (i & 1 ? 20 : -20) + (int)(rnd() & 7), i & 2 ? -28 : -44, 34); }
static Ent *spawn(int t, int x, int y) {
    for (Ent *e = ent; e < ent + NE; e++) if (!e->t) { memset(e, 0, sizeof *e); e->t = t; e->x = x + (t == E_PUFFER ? 8 : 0); e->y = y; e->d = -1; e->hp = t == E_DOG ? 2 : 1; if (t == E_SPID) e->y = e->was = y > 96 ? 66 : y; return e; } // a puffer fish jumps in the middle of its gap, two blocks wide
    return 0;
}
static void earn(int n, int x, int y) { score += n; if (n >= 5) { for (int i = 0; i < NB; i++) if (!bit[i].life) { bit[i] = (Bit){ x << 4, y << 4, n, -10, P_NUM, 40 }; return; } } }
static void getfish(void) { fishes++; score++; sfx(S_FISH); if (fishes >= 50) { fishes -= 50; if (lives < 99) lives++; sfx(S_LIFE); } }
static int strike(int x, int y) {                                     // a paw, a head or a pounce meets a block
    if (y < 0 || y > 175 || x < 0 || x >> 4 >= width) return 0;       // a paw can reach past either end
    int c = x >> 4, r = y >> 4, b = *cellp(x, y), k = KINDS[b]; Ent *e;
    if (k & BREAKS) { put(c, r, B_EMPTY); burst(P_SHARD, c * 16 + 4, r * 16 + 4); sfx(S_CRACK); score++; return 1; }
    if (k & BOX) {
        put(c, r, B_USED);
        if (b == B_BOX) { spawn(E_POP, c << 4, (r << 4) - 16); getfish(); }
        else { e = spawn(b == B_MILK ? E_MILK : E_LIFE, c << 4, r << 4); if (e) e->d = X < e->x ? -1 : 1; sfx(S_POWER); }
        return 2;
    }
    return 0;
}
static void hurt(void) {
    if (inv || dead || dbg_fly) return;
    hearts--; pounce = boing = 0;
    if (hearts <= 0) { dead = 1; return; }
    sfx(S_HURT);
    inv = 100; vy = -36; vx = face ? 18 : -18;
}
// ------------------------------------------------------------------ moving platforms: n counts the way, with a short stop at both ends
static void addmover(void) {
    Mover *m = mov[0].t && mov[0].x + 160 > cam ? &mov[1] : &mov[0];
    m->t = next[2]; m->x = next[0] << 4; m->y = next[1] << 4; m->d = m->t == 20 ? 1 : -1; m->n = 0;
}
static void movers(void) {
    for (Mover *m = mov; m < mov + 2; m++) {
        if (!m->t) continue;
        int e = m->t == 20 ? 128 : 56;
        if (m->n > 200) { if (++m->n == 240) m->n = 0; }
        else if (m->n == e) { m->d = -m->d; m->n = 201; }
        else { m->n++; if (m->t == 20) m->x += m->d; else m->y += m->d; }
    }
}
// ------------------------------------------------------------------ the cat
static void cat(void) {
    int k, k2, e, lim, oy, nx, slip = theme == 5 && ground;
    if (ride) { Mover *m = &mov[ride - 1]; py = (m->y - 16) << 4; if (m->t == 20 && m->n && m->n < 201) px += m->d << 4; }     // carried, but not while it rests
    if (down & K_A) buffer = 6; else if (buffer) buffer--;
    if (inv) inv--;
    if (boing) {                                                       // the pad gives way, then shoots the cat up, and trembles a little
        boing--;
        if (boing > 14) { vx = vy = 0; return; }
        if (boing == 14) { vy = -88; sprung = 1; ground = coyote = 0; sfx(S_SPRING); spark(P_DUST, X - 2, Y + 11, -10, -3, 16); spark(P_DUST, X + 12, Y + 11, 10, -3, 16); }
    }
    // left and right: B runs, and swipes when it is pressed
    lim = keys & K_B ? 32 : 20; skid = 0;
    if (inv < 84) {
        int a = slip ? tick & 1 : 2;
        if (keys & K_RIGHT) { face = 0; if (vx < -8 && ground) skid = 1; if (vx < lim) vx += a; else if (vx > lim) vx -= a; }
        else if (keys & K_LEFT) { face = 1; if (vx > 8 && ground) skid = 1; if (vx > -lim) vx -= a; else if (vx < -lim) vx += a; }
        else { a = slip ? !(tick & 3) : 2; if (vx >= a) vx -= a; else if (vx <= -a) vx += a; else vx = 0; }
    }
    if ((down & K_B) && !swipe && !pounce) { swipe = 16; sfx(S_SWIPE); }
    if (swipe) {
        swipe--;
        if (swipe == 12) { nx = face ? X - 5 : X + 20; strike(nx, Y + 5); if (((Y + 5) >> 4) != ((Y + 13) >> 4)) strike(nx, Y + 13); }
    }
    // across
    nx = px + vx; if (stage == BOSS && ground) nx += tilt / 128;         // the platform slopes: everybody slides down
    if (nx < 0) { nx = 0; vx = 0; }
    X = nx >> 4; Y = py >> 4;
    if (vx > 0) { k = kind(X + 12, Y - 4) | kind(X + 12, Y + 4) | kind(X + 12, Y + 15); if (k & SOLID) { nx = (((X + 12) & ~15) - 13) << 4; vx = 0; } }
    else if (vx < 0) { k = kind(X + 3, Y - 4) | kind(X + 3, Y + 4) | kind(X + 3, Y + 15); if (k & SOLID) { nx = (((X + 3) & ~15) + 13) << 4; vx = 0; } }
    px = nx;
    if (px > end) { px = end; vx = 0; }
    X = px >> 4;
    // up and down
    if (coyote) coyote--;
    if (buffer && coyote) { vy = -66; coyote = buffer = 0; ground = 0; sprung = 0; sfx(S_JUMP); spark(P_DUST, X + 2, Y + 10, -6, -4, 14); spark(P_DUST, X + 8, Y + 10, 6, -4, 14); }
    if ((down & K_DOWN) && !ground && !pounce && !ride && inv < 84) { pounce = 1; swipe = 0; vy = -24; sfx(S_POUNCE); }        // the pounce: straight down, through crates
    vy += pounce ? 9 : vy < 0 && (sprung || (keys & K_A)) ? 3 : 6;
    lim = pounce ? 88 : 60; if (vy > lim) vy = lim;
    oy = Y; py += vy; Y = py >> 4;
    if (vy >= 0) {
        ground = 0; ride = 0;
        k = kind(X + 4, Y + 16); k2 = kind(X + 11, Y + 16);
        if (pounce == 1 && vy > 40 && ((k | k2) & (BREAKS | BOX))) {
            int a = strike(X + 4, Y + 16), b = strike(X + 11, Y + 16);
            shake = 8;
            if (a == 1 || b == 1) { vy = 20; Y = (Y & ~15); py = Y << 4; k = kind(X + 4, Y + 16); k2 = kind(X + 11, Y + 16); }
        }
        if (((k | k2) & SOLID) || (((k | k2) & THIN) && ((oy + 15) >> 4) < ((Y + 16) >> 4))) {
            Y &= ~15; 
            if (wasair) { spark(P_DUST, X - 2, Y + 11, -10, -3, 16); spark(P_DUST, X + 12, Y + 11, 10, -3, 16); }
            if (pounce) { shake = 10; sfx(S_BOOM); pounce = 0; spark(P_STAR, X, Y + 8, -18, -20, 18); spark(P_STAR, X + 8, Y + 8, 18, -20, 18); }
            py = Y << 4; vy = 0; ground = 1; coyote = 5; sprung = 0;
            if (Y >= 0 && Y < 160) {
                e = *cellp(X + 7, Y + 16);
                if (e == B_SPRING) { spx = (X + 7) >> 4; spy = (Y + 16) >> 4; boing = 22; buffer = 0; }
                else if (e == B_CRUMB) {
                    nx = (X + 7) >> 4; k2 = (Y >> 4) + 1;
                    for (k = 0; k < 6; k++) if (cr[k].t && cr[k].c == nx && cr[k].r == k2) break;
                    if (k == 6) for (k = 0; k < 6; k++) if (!cr[k].t) { cr[k].t = 26; cr[k].c = nx; cr[k].r = k2; break; }
                }
            }
        } else for (k = 0; k < 2; k++) {
            Mover *m = &mov[k];
            if (m->t && X + 11 >= m->x && X + 4 < m->x + 32 && oy + 10 <= m->y && Y + 16 >= m->y) { Y = m->y - 16; py = Y << 4; vy = 0; ground = 1; coyote = 5; sprung = pounce = 0; ride = k + 1; break; }
        }
    } else {
        ride = 0; e = 0;
        if (kind(X + 7, Y - 6) & SOLID) { strike(X + 7, Y - 6); e = 1; }
        else if ((kind(X + 4, Y - 6) | kind(X + 11, Y - 6)) & SOLID) { e = 1; if (KINDS[*cellp(X + 4, Y - 6)] & BOX) strike(X + 4, Y - 6); else if (KINDS[*cellp(X + 11, Y - 6)] & BOX) strike(X + 11, Y - 6); }
        if (e) { Y = ((Y - 6) & ~15) + 22; py = Y << 4; vy = 0; sfx(S_BUMP); }
    }
    wasair = !ground;
    if (Y > 178) { dead = 2; if (theme != 0 && theme != 2) { sfx(S_SPLASH); for (k = 0; k < 6; k++) spark(P_DROP, X + k * 2, 162, k * 8 - 20, -50 - (int)(rnd() & 15), 40); } return; }
    // what the cat is touching
    if (*cellp(X + 7, 128) == B_BELL) { put((X + 7) >> 4, 8, B_EMPTY); check = X >> 4; sfx(S_BELL); earn(5, X, Y - 16); burst(P_STAR, X, Y); }
    for (k = -3; k < 16; k += 8) {
        e = kind(X + 7, Y + k);
        if (!(e & (FISHY | GOAL | HURTS))) continue;
        if (e & HURTS) { if (k > 8 && ((Y + 13) & 15) > 5) hurt(); }
        else if (e & GOAL) { if (ground) won = 1; }
        else {
            int c = (X + 7) >> 4, r = (Y + k) >> 4; e = map[c * ROWS + r]; put(c, r, B_EMPTY); spark(P_STAR, c * 16 + 4, r * 16 + 4, 0, -4, 16);
            if (e == B_GOLD) { gold |= goldbit(c); earn(50, c * 16, r * 16 - 8); sfx(S_GOLD); burst(P_STAR, c * 16 + 4, r * 16 + 4); } else getfish();
        }
    }
}
// ------------------------------------------------------------------ everybody else
static int solidfor(Ent *e) {                                         // must a walker turn round?
    int x = e->d < 0 ? e->x : e->x + 15;
    return x < 0 || x >> 4 >= width || (kind(x, e->y + 8) & SOLID) || !(kind(x, e->y + 16) & (SOLID | THIN));
}
static void beaten(Ent *e, int by) {
    int n = e->t == E_DOG || e->t == E_ROBO ? 10 : 5;
    earn(n, e->x, e->y - 12); e->was = e->t; e->t = E_GONE; e->tm = 0; e->vy = by ? -20 : -44; e->d = X < e->x ? 1 : -1; e->st = 0; spark(P_STAR, e->x + 4, e->y, 0, 0, 14); sfx(S_HIT);
}
static void thrown(Ent *e, int by) {                                 // a dog that was hit flies off, lands on its back, sees stars, and gets up angry. st: 4 in the air, 2 on its back, 3 angry
    e->st = 4; e->tm = 0; e->vy = by ? -44 : -30; e->d = X < e->x ? -1 : 1; sfx(S_HIT); spark(P_STAR, e->x + 4, e->y, 0, 0, 12);
}
static void entities(void) {
    int t, dx, dy, near; Ent *e;
    while (next[0] != 255 && (next[0] << 4) < cam + 256) { if (next[2] < 20) { if ((e = spawn(next[2], next[0] << 4, next[1] << 4)) && next[2] == E_BAT) e->hp = 1; } else addmover(); next += 3; }
    for (e = ent; e < ent + NE; e++) {
        t = e->t;
        if (!t) continue;
        dx = e->x - X;
        if (dx < -200 || dx > 280 || e->y > 230) { e->t = 0; continue; }
        e->tm++; near = dx < 88 && dx > -88;
        switch (t) {
            case E_MOUSE: case E_ROBO: if (e->tm & 1) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } break;
            case E_CRAB: if (e->tm & 64) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } break;
            case E_PUFFER:                                             // leaps out of the water
                if (e->tm & 64) { e->y = 200; e->st = 0; continue; }
                dy = e->tm & 63; if (dy == 1) { sfx(S_SPLASH); spark(P_DROP, e->x, 160, -16, -40, 30); spark(P_DROP, e->x + 10, 160, 16, -40, 30); }
                e->st = dy > 32; e->y = 176 - ((dy * (64 - dy)) >> 4); e->d = dx > 0 ? -1 : 1; break;
            case E_BIRD: e->x--; if (!(e->tm & 1)) e->y += e->tm & 32 ? 1 : -1; break;
            case E_BAT:                                                // hangs until the cat comes near, then swoops
                if (!e->st) { if (near && Y > e->y) { e->st = 1; e->tm = 0; e->d = dx > 0 ? -1 : 1; } }
                else { e->x += e->d; if (e->tm < 60) { if (e->y < Y - 2) e->y += 1 + (e->tm & 1); } else if (e->tm & 1) e->y--; if (e->y < -40) { e->t = 0; continue; } }
                break;
            case E_SPID:
                if (e->st == 0) { if (dx < 44 && dx > -44) e->st = 1; }
                else if (e->st == 1) { e->y += 2; if (e->y > 122) e->st = 2; }
                else if (e->tm & 1) { if (--e->y <= e->was) e->st = 0; }
                break;
            case E_DOG:
                if (e->st == 4) {
                    e->vy += 4; if (e->vy > 64) e->vy = 64; dy = e->y; e->y += e->vy >> 4; int x = e->d < 0 ? e->x + 15 : e->x;
                    if (x > 2 && !(kind(x, e->y + 8) & SOLID)) e->x -= e->d * (1 + (e->tm & 1));
                    if (e->vy > 0 && ((kind(e->x + 4, e->y + 16) | kind(e->x + 11, e->y + 16)) & (SOLID | THIN)) && ((dy + 15) >> 4) < ((e->y + 16) >> 4)) { e->y &= ~15; e->st = 2; e->tm = 0; sfx(S_BUMP); spark(P_DUST, e->x - 2, e->y + 11, -10, -3, 16); spark(P_DUST, e->x + 12, e->y + 11, 10, -3, 16); }
                } else if (e->st == 2) { if (e->tm > 110) { e->st = 3; e->tm = 0; e->d = dx > 0 ? -1 : 1; } }
                else if (e->st == 3) { if (e->tm > 110 || solidfor(e)) { e->st = 0; e->tm = 0; } else if (e->tm > 12) { e->x += e->d * 2; if (!(e->tm & 7)) spark(P_DUST, e->x + 8, e->y + 11, -e->d * 8, -4, 12); } }
                else if (!e->st) { e->d = dx > 0 ? -1 : 1; if (dx < 92 && dx > -92 && e->y - Y < 40 && Y - e->y < 24) { e->st = 1; e->tm = 0; } }
                else if (e->tm > 18) { if (e->tm < 94 && !solidfor(e)) { e->x += e->d; if (!(e->tm & 3)) e->x += e->d; if (!(e->tm & 7)) spark(P_DUST, e->x + 8, e->y + 11, -e->d * 8, -4, 12); } else e->st = 0; }
                break;
            case E_FROG:                                               // st 0 waiting, 1 in the air
                if (!e->st) { e->d = dx > 0 ? -1 : 1; if (e->tm > 56 && near) { e->st = 1; e->vy = -52; e->tm = 0; } }
                else {
                    e->vy += 3; if (e->vy > 60) e->vy = 60; dy = e->y; e->y += e->vy >> 4;
                    int x = e->d < 0 ? e->x : e->x + 15;
                    if (!(kind(x, e->y + 8) & SOLID)) e->x += e->d; 
                    if (e->vy > 0 && ((kind(e->x + 4, e->y + 16) | kind(e->x + 11, e->y + 16)) & (SOLID | THIN)) && ((dy + 15) >> 4) < ((e->y + 16) >> 4)) { e->y &= ~15; e->st = 0; e->tm = 0; }
                }
                break;
            case E_MILK: case E_LIFE:                                  // up out of the box, over its edge, down to the cat
                if (e->tm > 250) e->tm = 20;
                if (e->tm <= 16) { e->y--; break; }
                if ((e->y & 15) || !(kind(e->x + 7, e->y + 16) & (SOLID | THIN))) { e->y += 2; e->st = 1; if (e->x & 15) e->x += e->d; }
                else if (!e->st) { if (kind(e->d < 0 ? e->x : e->x + 15, e->y + 8) & SOLID) e->d = -e->d; e->x += e->d; }
                break;
            case E_PUFF: if (e->tm > 19) e->t = 0; continue;
            case E_POP: e->y--; if (e->tm > 16) e->t = 0; continue;
            case E_GONE: e->vy += 4; if (e->vy > 70) e->vy = 70; e->y += e->vy >> 4; e->x += e->d; continue;
            case E_CHEESE: e->x += e->d * 2; e->vy += 3; e->y += e->vy >> 4; if (e->y > 132 && e->x > 22 && e->x < 218) { e->t = E_PUFF; e->tm = 0; } if (!e->t) continue; break;
        }
        // the cat's paw
        dx = e->x - X; dy = e->y - Y;
        if (dead || e->t == E_PUFF) continue;
        if (t <= E_CHEESE && swipe > 5 && dy > -16 && dy < 16 && (face ? dx < 3 && dx > -30 : dx > -3 && dx < 30)) {
            if (t == E_DOG && e->st == 4) continue;
            swipe = 5;
            if (t == E_CHEESE || !--e->hp) beaten(e, 1); else thrown(e, 1);
            continue;
        }
        if (dx > 13 || dx < -13 || dy < -13 || dy > 17) continue;
        if (t == E_MILK) { if (e->tm < 16 && !e->st) continue; if (hearts < 3) hearts++; else earn(20, X, Y - 16); sfx(S_POWER); burst(P_STAR, X, Y); e->t = 0; continue; }
        if (t == E_LIFE) { if (e->tm < 16 && !e->st) continue; if (lives < 99) lives++; sfx(S_LIFE); burst(P_STAR, X, Y); e->t = 0; continue; }
        if (t == E_DOG && e->st == 4) continue;                      // it is flying, or lies there and sees stars: harmless
        if (t != E_CHEESE && ((vy > 0 && dy > 4) || pounce)) {        // paws first
            int hard = pounce; vy = keys & K_A ? -58 : -40; sprung = 0; ground = 0; pounce = 0;
            if (t == E_ROBO && !hard) { sfx(S_CLANK); spark(P_STAR, e->x + 4, e->y - 4, 0, -8, 12); continue; }    // tin only minds a pounce
            if (hard || !--e->hp) beaten(e, 0); else thrown(e, 0);
        } else if (t != E_DOG || e->st != 2) hurt();
    }
}
// ------------------------------------------------------------------ the Rat King: 64 dots tall, his feet at ky + 64
#define KFLOOR (80 << 4)
static void cheese(int x, int y, int d, int v) { Ent *e = spawn(E_CHEESE, x, y); if (e) { e->d = d; e->vy = v; } }
static void kset(int m) { kmode = m; kmt = 0; }
static void thud(void) {                                              // he lands: everything shakes
    ky = KFLOOR; kv = 0; squash = 10; tiltv += (kx - 96) / 2; shake = 16; sfx(S_BOOM);
    for (int i = 0; i < 6; i++) spark(P_DUST, kx + 2 + i * 11, 138, (i - 3) * 10 + 5, -6, 20);
}
static void king(void) {
    int dx = X + 8 - (kx + 32), t, b = 0; kmt++;
    if (squash) squash--;
    if (!khp) {                                                        // beaten: he sways, sees stars, and is gone in a cloud. The cat cannot slide off any more
        tilt -= tilt / 16; tiltv = 0;
        if (px < 36 << 4) { px += 24; if (vx < 0) vx = 0; } if (px > 204 << 4) { px -= 24; if (vx > 0) vx = 0; }
        if (kmode == K_OUCH) { if (ky < KFLOOR) { kv += 3; ky += kv; if (ky >= KFLOOR) thud(); } else if (kmt > 40) kset(K_DIZZY); }
        else if (kmode == K_DIZZY) { if (kmt > 60 && !(kmt & 7)) { spawn(E_PUFF, kx + (rnd() & 47), (ky >> 4) + 8 + (rnd() & 47)); sfx(S_HIT); } if (kmt > 118) { for (t = 0; t < 5; t++) spawn(E_PUFF, kx + t * 29 % 45, (ky >> 4) + 8 + t * 9); shake = 12; sfx(S_BOOM); kset(K_OFF); } }
        else if (kmt > 44 && ground) won = 1;
        return;
    }
    {   // the platform tips under the king's weight, a little under the cat's; it swings before it settles
        int want = ((ky < KFLOOR ? 0 : (kx - 96) * 7 / 4) + (ground ? (X - 120) / 4 : 0)) * 16; if (kmode == K_COME) want = 0;
        tiltv += (want - tilt) / 48; tiltv -= tiltv / 14; tilt += tiltv; if (tilt > 1920) { tilt = 1920; tiltv = 0; } if (tilt < -1920) { tilt = -1920; tiltv = 0; }
    }
    if (kinv) kinv--;
    switch (kmode) {
        case K_COME: if (kmt > 24) { if (kv < 72) kv += 3; ky += kv; if (ky >= KFLOOR) { thud(); kset(K_LAND); kt = -1; } } break;      // he drops in from above
        case K_ROAR: if (kmt == 8) { sfx(S_ROAR); shake = 26; } if (kmt > 46) { kset(K_WALK); kt = 16; } break;
        case K_LAND: if (kmt > (khp < 4 ? 12 : 18)) { if (kt < 0) kset(K_ROAR); else { kset(K_WALK); kt = 14 + khp * 6; } } break;
        case K_WALK:
            if (!(kmt & 15) || kmt == 1) kd = dx > 0 ? 1 : -1;
            if ((kmt % 3 == 0 || (khp < 4 && kmt % 3 == 1)) && (dx > 16 || dx < -16) && kx + kd >= 28 && kx + kd <= 164) kx += kd;
            if (--kt <= 0) { kd = dx > 0 ? 1 : -1; kset(rnd() & 3 ? K_CROUCH : K_WIND); }
            break;
        case K_CROUCH: if (kmt > 13) { kset(K_LEAP); kv = -44 - (int)(rnd() & 15); if (khp < 4) sfx(S_ROAR); } break;
        case K_LEAP:
            ky += kv; kv += 3;
            if (kd > 0) { if (kx < 164) kx++; } else if (kx > 28) kx--;
            if (ky >= KFLOOR) { thud(); kset(K_LAND); kt = 0; if (khp < 4) { cheese(kx + 8, 122, -1, -30); cheese(kx + 40, 122, 1, -30); } }
            break;
        case K_WIND: if (kmt > 17) { cheese(kx + 24 + kd * 12, 96, kd, -26); sfx(S_SWIPE); kset(K_THROW); } break;
        case K_THROW: if (kmt == 10 && khp < 4) cheese(kx + 24 + kd * 12, 96, kd, -40); if (kmt > 20) { kset(K_WALK); kt = khp > 3 ? 20 : 8; } break;
        case K_OUCH: if (kmt > 26) { if (khp <= 4 && !rage) { rage = 1; kset(K_ROAR); } else kset(K_CROUCH); } break;
    }
    if (kmode == K_COME && ky < 0) return;
    t = ky >> 4;                                                       // meeting the cat
    if (swipe > 5 && !kinv && Y + 14 > t + 8 && (face ? dx > 0 && dx < 54 : dx < 0 && dx > -54)) { b = 1; swipe = 5; }
    else if (dx > -28 && dx < 28 && Y + 15 > t + 10 && Y < t + 62) {
        if (vy > 0 && Y < t + 20) { b = 1 + (pounce != 0); vy = -60; ground = 0; sprung = 1; pounce = 0; } else if (!kinv) hurt();
    }
    if (b && !kinv) {
        khp -= b; if (khp < 0) khp = 0; kinv = 80; earn(20, kx + 24, t); sfx(S_HIT); burst(P_STAR, X, Y + 8);
        if (khp <= 4 && khp + b > 4) spawn(E_MILK, 120, 16)->st = 1;
        if (!khp) { music(M_NONE); sfx(S_ROAR); inv = 400; shake = 20; kv = 0; kset(K_OUCH); for (Ent *e = ent; e < ent + NE; e++) if (e->t == E_CHEESE) { e->t = E_PUFF; e->tm = 0; } }
        else if (kmode != K_LEAP) kset(K_OUCH);
    }
}
// ------------------------------------------------------------------ a stage
void load_stage(int n) {
    const Stage *s = &STAGES[n]; stage = n; theme = s->theme; width = s->w; memset(map, 0, sizeof map); memcpy(map, s->map, width * ROWS);
    int k = 0; goldx[0] = goldx[1] = goldx[2] = -1;
    for (int i = 0; i < width * ROWS; i++) if (map[i] == B_GOLD && k < 3) { goldx[k] = i / ROWS; if (gold & (1 << k)) map[i] = B_EMPTY; k++; }
}
static void camera(int now) {
    int m = (width << 4) - 240, want, wy;
    if (ground || ride) { if (vx > 10 && look < 28) look++; else if (vx < -10 && look > -28) look--; }
    want = X - 104 + look; if (want < 0) want = 0; if (want > m) want = m;
    if (stage == BOSS) { cam = 8; camy = 16; return; }
    if (now) cam = want; else if (want > cam + 4) cam += 4; else if (want < cam - 4) cam -= 4; else cam = want;
    wy = Y - 64; if (wy < 0) wy = 0; if (wy > 16) wy = 16;
    if (now) camy = wy; else if (wy > camy) camy++; else if (wy < camy) camy--;
}
void begin(void) {                                                    // put the cat at the start or at the bell
    int x = check ? check : 2;
    memset(ent, 0, sizeof ent); memset(mov, 0, sizeof mov); memset(cr, 0, sizeof cr); memset(bit, 0, sizeof bit); chn = 0;
    next = STAGES[stage].foes; while (next[0] != 255 && next[0] < x) next += 3;
    if (check) map[check * ROWS + 8] = map[(check + 1) * ROWS + 8] = B_EMPTY;
    px = x << 8; py = 128 << 4; vx = vy = 0; X = px >> 4; Y = 128; hearts = 3; look = 0;
    inv = face = swipe = still = anim = dead = won = sprung = buffer = ride = wasair = shake = pounce = skid = tsub = 0; ground = coyote = 1;
    timer = 300; end = ((width << 4) - 16) << 4;
    khp = stage == BOSS ? 8 : 0; tilt = tiltv = squash = 0; kx = 152; ky = -80 << 4; kt = 100; kinv = kv = rage = boing = 0; kset(K_COME); kd = -1;
    camera(1); dbg_fly = 0; dbg_new = 240;
}
#define GS(x) x
#define LEFTMOST 0
#define RIGHTMOST end
#define LOWEST (160 << 4)
#define BELLROW 8
#define FOEL 3
#define FOEE 0
#define FOEC(q) (q)[0]
#define REWIND next = STAGES[stage].foes
#define NEXTFOE next
#define FOESTEP next += 3
#define FREE anim = 0
#include "debug.h"
void step(void) {
    int i; tick++; chn = 0; if (dbg_on) { debug(); if (dbg_skip) return; }
    if (vx || !ground || keys) still = 0; else still++;
    if (vx) anim += abs(vx);
    movers(); if (!dbg_fly) cat();
    if (dead) return;
    for (i = 0; i < 6; i++) if (cr[i].t && !--cr[i].t) { put(cr[i].c, cr[i].r, B_EMPTY); burst(P_SHARD, cr[i].c * 16 + 4, cr[i].r * 16); sfx(S_CRACK); }
    if (skid && !(tick & 3)) spark(P_DUST, X + 4, Y + 11, 0, -4, 14);
    if (ground && abs(vx) > 28 && !(tick & 7)) spark(P_DUST, X + (face ? 10 : -2), Y + 11, 0, -3, 12);
    if (still > 420 && !(tick & 63)) spark(P_ZED, X + 14, Y - 10, 3, -6, 60);
    camera(dbg_fly); if (shake) shake--;
    for (Bit *b = bit; b < bit + NB; b++) if (b->life) { b->life--; if (b->t != P_NUM) b->x += b->vx; b->y += b->vy; if (b->t == P_SHARD || b->t == P_DROP) b->vy += 3; }
    if (stage == BOSS) king();
    entities();
    if (won || dbg_fly) return;
    if (++tsub == 50) { tsub = 0; if (timer) { timer--; if (!timer) dead = 1; } }
}
