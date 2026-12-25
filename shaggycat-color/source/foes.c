#pragma bank 11
#include "game.h"
static void addmover(void) {
    Mover *m = mov[0].t && mov[0].x + 80 > cam ? &mov[1] : &mov[0];
    m->t = next[2]; m->x = (u16)*next << 4; m->y = next[1] << 4; m->d = m->t == 20 ? 1 : -1; m->n = 0;
}
void movers(void) BANKED {                                       // n counts the way, with a short stop at both ends
    u8 i, end; Mover *m = mov;
    for (i = 0; i < 2; i++, m++) {
        if (!m->t) continue;
        end = m->t == 20 ? 128 : 56;
        if (m->n > 200) { if (++m->n == 240) m->n = 0; }
        else if (m->n == end) { m->d = -m->d; m->n = 201; }
        else { m->n++; if (m->t == 20) m->x += m->d; else m->y += m->d; }
    }
}
#define bit(x, y, ...) spr1((s16)((x) - cam), y, __VA_ARGS__)
#define STAR T_SPARK, 6
static const s8 RX[] = { 9, 9, 8, 6, 4, 2, 0, -2, -5, -6, -8, -9, -9, -9, -8, -6, -5, -2, 0, 2, 4, 6, 8, 9 }, RY[] = { 0, 1, 1, 2, 2, 3, 3, 3, 2, 2, 1, 1, 0, -1, -1, -2, -2, -3, -3, -3, -2, -2, -1, -1 };
static void ring(u16 x, u8 y, u8 t) {                            // three stars go round a dizzy head, evenly
    u8 i, k = (t >> 1) % 24;
    for (i = 0; i < 3; i++) { bit(x + 4 + RX[k], y + RY[k], STAR); k += 8; if (k > 23) k -= 24; }
}
void stars(void) BANKED {                                        // the cat is hit: they fly out, then he sees them
    u8 a = 44 - ouch;
    if (ground && ouch < 38) ring(X, (u8)Y - 7, tick);
    else if (a < 16 && Y > 12) { a++; bit(X + 4 - a, (u8)Y - (a >> 1), STAR); bit(X + 4 + a, (u8)Y - (a >> 1), STAR); bit(X + 4, (u8)Y - 4 - a, STAR); }
}
static u8 solidfor(Ent *e) {                                     // must a walker turn round?
    u16 x = e->d < 0 ? e->x : e->x + 15;
    return (kind(x, e->y + 8) & SOLID) || !(kind(x, (s16)e->y + 16) & (SOLID | THIN));
}
static const u8 TILE[] = { 0, T_MOUSE1, T_CROW1, T_ROBO1, T_SPID1, T_DOG1, T_CRAB1, T_JUMP1, T_FROG1, T_BAT1, T_MILK, T_LIFE, T_PUFF1, T_CHEESE, T_FISHY, T_BELL0 };
static const u8 PROP[] = { 0, V1 | 2, V1 | 3, V1 | 4, V1 | 7, V1 | 5, V1 | 4, V1 | 6, V1 | 1, V1 | 7, V1 | 7, V1 | 0, V1 | 0, V1 | 6, V1 | 5, 6 };
static void thrown(Ent *e) {                                     // a dog that was hit flies off, lands on its back, sees stars, and gets up angry. st: 2 on its back, 3 angry, from 100 its speed + 150
    e->st = 104; e->tm = 0; e->d = X < e->x ? -1 : 1;
}
void entities(void) BANKED {
    u8 i, t, f, dy, hit, look, k; s16 dx; Ent *e = ent;
    static const s8 SW[] = { 1, 2, 2, 1, 0, -1, -2, -2, -1, 0 }; static const u8 POSE[] = { T_DOGFLY, T_DOGTURN, T_DOGKO1, T_DOGKO2 };
    while (*next != 255 && ((u16)*next << 4) < cam + 176) { if (((u16)*next << 4) + 16 > cam) { if (next[2] < 20) spawn(next[2], ((u16)*next << 4) + (next[2] == E_JUMP ? 8 : 0), next[1] << 4);      /* the puffer fish in the middle of its gap */ else addmover(); } next += 3; }
    for (i = 0; i < NE; i++, e++) {
        t = e->t;
        if (!t) continue;
        dx = e->x - X;
        if (dx < -120 || dx > 200) { e->t = 0; continue; }
        e->tm++; f = e->tm & 8 ? 4 : 0; look = e->d > 0 && t < E_MILK ? S_FLIPX : 0; k = 0;
        switch (t) {
            case E_MOUSE: case E_ROBO: if (e->tm & 1) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } break;
            case E_CRAB: if (e->tm & 64) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } else f = 0; break;
            case E_JUMP:                                               // leaps out of the water
                if (e->tm & 64) { e->y = 160; continue; }
                dy = e->tm & 63; if (dy == 1) sfx(S_SPLASH);
                e->y = 126 - (u8)(((u16)dy * (64 - dy)) >> 4); f = dy > 32 ? 4 : 0; if (e->y > 78) look |= S_PRIORITY; break;      // out of the water, not in front of it
            case E_FROG:                                               // waits, then hops at the cat. st: 0 waiting, else its speed + 100
                if (!e->st) { f = 0; e->d = dx > 0 ? -1 : 1; if (e->tm > 56 && dx < 80 && dx > -80) { e->st = 48; e->tm = 0; sfx(S_BUMP); } }
                else {
                    f = 4; if (e->st < 160) e->st += 3;
                    dy = e->y; e->y += (s8)(e->st - 100) >> 4;
                    if (!(kind(e->d < 0 ? e->x : e->x + 15, e->y + 8) & SOLID)) e->x += e->d;
                    if (e->st > 100 && ((kind(e->x + 4, (s16)e->y + 16) | kind(e->x + 11, (s16)e->y + 16)) & (SOLID | THIN)) && ((u8)(dy + 15) >> 4) < ((u8)(e->y + 16) >> 4)) { e->y &= 0xf0; e->st = 0; e->tm = 0; }
                    else if (e->y > 124) { e->t = 0; continue; }
                }
                break;
            case E_BAT:                                                // hangs until the cat comes near, then swoops
                if (!e->st) { f = 8; look = S_FLIPY; if (dx < 64 && dx > -64) { e->st = 1; e->tm = 0; e->d = dx > 0 ? -1 : 1; } }
                else {
                    e->x += e->d; f = e->tm & 4;
                    if (e->tm < 60) { if ((s16)e->y < Y - 2) e->y += 1 + (e->tm & 1); }
                    else if (e->tm & 1) { if (!--e->y) { e->t = 0; continue; } }
                }
                break;
            case E_CROW: e->x--; if (!(e->tm & 1)) { if (e->tm & 32) e->y++; else e->y--; } break;
            case E_SPID:
                if (e->st == 0) { f = 0; if (dx < 40 && dx > -40) { e->st = 1; e->hp = 1; } }
                else if (e->st == 1) { e->y += 2; if (e->y > 74) e->st = 2; }
                else if (e->tm & 1) { if (--e->y < 18) e->st = 0; }
                break;
            case E_DOG:
                if (e->st > 99) {                                      // head over heels
                    dy = e->tm >> 2; if (e->d < 0) dy = -dy; k = dy & 1 ? 2 : 1; look = dy & 2 ? S_FLIPX | S_FLIPY : 0;
                    if (e->st < 220) e->st += 3;
                    dy = e->y; e->y += (s8)(e->st - 150) >> 4;
                    if (e->x > 2 && !(kind(e->d > 0 ? e->x : e->x + 15, e->y + 8) & SOLID)) e->x -= e->d;
                    if (e->st > 150 && ((kind(e->x + 4, (s16)e->y + 16) | kind(e->x + 11, (s16)e->y + 16)) & (SOLID | THIN)) && ((u8)(dy + 15) >> 4) < ((u8)(e->y + 16) >> 4)) { e->y &= 0xf0; e->st = 2; e->tm = 0; sfx(S_BUMP); }
                    else if (e->y > 124) { e->t = 0; continue; }
                } else if (e->st == 2) {                               // flat on the floor; before he gets up he shakes himself
                    look = 0; if (e->tm > 88) k = e->tm & 2 ? 4 : 3; else { k = e->tm & 16 ? 4 : 3; ring(e->x, e->y - 2, e->tm); }
                    if (e->tm > 110) { e->st = 3; e->tm = 0; e->d = dx > 0 ? -1 : 1; }
                } else if (e->st == 3) { if (e->tm > 100 || solidfor(e)) e->st = 0; else if (e->tm > 10) e->x += e->d << 1; }
                else if (!e->st) { f = 0; e->d = dx > 0 ? -1 : 1; if (dx < 72 && dx > -72 && (u8)(e->y - (u8)Y + 24) < 48) { e->st = 1; e->tm = 0; } }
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
            case E_RING:                                               // the bell swings out, with its sound around it, and is gone
                if (e->tm < 20) e->y--; f = e->tm < 64 ? (e->tm >> 1) % 10 : 4; if (e->tm == 20 || e->tm == 40) sfx(S_BELL);
                hit = SW[f] < 0 ? -SW[f] : SW[f]; look = SW[f] < 0 ? S_FLIPX : 0; f = hit << 2; dy = e->tm % 20;
                if (e->tm < 60 && dy < 12) { bit(e->x + 15 + (dy >> 2), e->y - 1, T_WAVE, 6); bit(e->x - 7 - (dy >> 2), e->y - 1, T_WAVE, 6 | S_FLIPX); }
                if (e->tm > 72) { e->t = E_PUFF; e->tm = 0; continue; } break;
            case E_CHEESE: f = 0; e->x += e->d; e->x += e->d; if (e->st < 40) e->st += 2; if (e->tm < 14) e->y -= 2; else e->y += 2; if (e->y > 82) { e->t = E_PUFF; e->tm = 0; continue; } break;
        }
        if (k) spr(e->x, e->y, POSE[k - 1], look | 5);
        else {
            look |= PROP[t]; if (t == E_DOG) bit(e->x + (look & S_FLIPX ? 5 : 3), e->y + (f ? 1 : 0), T_COLL, V1 | 4 | (look & S_FLIPX));       // its collar
            spr(e->x, e->y, TILE[t] + f, look);
        }
        if (t == E_SPID) for (dy = 16; dy < e->y; dy += 16) bit(e->x + 7, dy, T_THREAD, V1 | 7);      // the thread, from the stones above
        if (t == E_PUFF || t >= E_POP) continue;
        // the cat's paw
        dx = e->x - X; dy = e->y - (u8)Y + 16;
        if (t < E_MILK || t == E_CHEESE) {
            if (swipe > 5 && dy > 3 && dy < 29 && (face ? dx < 2 && dx > -26 : dx > -2 && dx < 26)) {
                if (e->st < 100 || t != E_DOG) {
                    e->hp--;
                    if (!e->hp || t == E_CHEESE) { e->t = E_PUFF; e->tm = 0; earn(t == E_DOG ? 10 : 5); }
                    else thrown(e);
                    sfx(S_HIT); swipe = 5;
                }
                continue;
            }
        }
        if (dx > 11 || dx < -11 || dy < 4 || dy > 28 || dead) continue;
        if (t == E_MILK) { if (e->tm < 16) continue; if (hearts < 3) hearts++; else earn(20); earn(5); sfx(S_POWER); e->t = 0; continue; }
        if (t == E_LIFE) { if (e->tm < 16) continue; if (lives < 9) lives++; hudnew = 1; sfx(S_LIFE); e->t = 0; continue; }
        if (t == E_DOG && e->st > 99) continue;
        hit = vy > 0 && dy > 20;                                 // paws first
        if (hit && t != E_CHEESE) {
            vy = keys & J_A ? -58 : -40; sprung = 0; ground = 0;
            if (t == E_ROBO) { sfx(S_CLANK); continue; }         // tin does not mind
            if (!--e->hp) { e->t = E_PUFF; e->tm = 0; earn(t == E_DOG ? 10 : 5); } else thrown(e);
            sfx(S_HIT);
        } else if (t != E_DOG || e->st != 2) hurt();
    }
}


// ------------------------------------------------------------------ the Rat King
static OAM_item_t tail;
void king(void) BANKED {
    u8 i, b, t, prop, k, y; s16 dx, x; OAM_item_t *o; Ent *e; const u8 *p; static u8 kthrow;
    if (!khp) {                                                    // beaten: he shakes, leaps up once more and falls out of the picture
        if (kt) { kt--; if (kt > 100 && !(kt & 7)) { puff(kx + (DIV_REG & 15), (u8)(ky >> 4) + (kt & 15)); sfx(S_HIT); } if (kt == 100) { kv = -60; sfx(S_BOOM); } if (!kt) won = 1; }
        if (kt < 100) { ky += kv; if (kv < 90) kv += 3; if (ky > 170 << 4) { ky = 170 << 4; tail.y = 0; return; } }
        kinv = 2;
    }
    else {
        dx = X + 8 - (kx + 16);
        if (kinv) kinv--;
        if (kjump) {
            ky += kv; kv += 3;
            if (kd > 0) { if (kx < 104) kx++; } else if (kx > 24) kx--;
            if (ky >= 64 << 4) { ky = 64 << 4; kjump = 0; kt = 24 + (khp << 3); shake = 14; sfx(S_BOOM); if (khp < 4) { e = spawn(E_CHEESE, kx, 74); if (e) e->d = -1; e = spawn(E_CHEESE, kx + 16, 74); if (e) e->d = 1; } }
        } else if (!--kt) {
            kd = dx > 0 ? 1 : -1;
            if ((DIV_REG & 3) == 0) { e = spawn(E_CHEESE, kx + 8, 72); if (e) e->d = kd; kt = khp > 3 ? 40 : 28; kthrow = 18; sfx(S_SWIPE); }
            else { kjump = 1; kv = -44 - (DIV_REG & 15); }
        }
        // meeting the cat
        t = (u8)(ky >> 4);
        if (swipe > 5 && !kinv && (u8)Y + 14 > t && (face ? dx > -2 && dx < 36 : dx < 2 && dx > -36)) { b = 1; swipe = 5; }
        else if (dx > -19 && dx < 19 && Y + 15 > t + 4 && Y < t + 30) {
            if (vy > 0 && Y < t + 4) { vy = -56; ground = 0; sprung = 1; b = 1; } else { if (!kinv) hurt(); b = 0; }
        } else b = 0;
        if (b && !kinv) { khp--; kinv = 80; if (!kjump) kt = 12; earn(20); sfx(S_HIT); if (khp == 4) spawn(E_MILK, 72, 16); if (!khp) { kt = 150; music(M_NONE); sfx(S_BOOM); inv = 200; } }
    }
    // his picture: a list of sprites for every pose
    if (kinv) { k = kjump || kinv > 56 || (!khp && kt < 100) ? K_HURT : K_DIZZY; }
    else k = kjump ? K_JUMP : kthrow ? K_THROW : kt < 9 || (u8)(kt - 17 - (khp << 3)) < 8 ? K_CROUCH : tick & 16 ? K_STAND : K_STEP;      // he ducks before a leap or a throw, and when he lands
    if (kthrow) kthrow--;
    p = KF + KFAT[k]; o = &oam[on]; x = (u8)kx; y = (u8)(ky >> 4);
    for (i = *p++; i && on < 40; i--, on++, o++) {
        t = *p++; b = y + *p++; if (b > 160) b = 0; o->y = b; o->tile = p[0]; prop = p[1]; p += 2;
        if (kd < 0) { t = 40 - t; prop ^= S_FLIPX; }             /* he is drawn as he looks to the right */
        o->x = (u8)x + t; o->prop = kinv > 74 ? (prop & 0xf8) | 4 : prop;
    }
    if (on) { o--; on--; tail = *o; }
}
void kingtail(void) BANKED { if (on < 40) oam[on++] = tail; if (khp && kinv && kinv < 72) ring(kx + 8, (u8)(ky >> 4) - 21, tick); }    // the edge of his robe comes after everything else: if a line is too full, that is what is missing

// ------------------------------------------------------------------ leaves, sparkles, drops
static u8 bx[6], by[6]; static u16 was;
void bits(void) BANKED {                                         // garden: leaves in the wind. rooftops: stars, high up only. cellar: dripping pipes
    u8 i, d = (u8)(cam - was);
    was = cam;
    if (stage == BOSS || theme == 0 || theme == 3) return;
    for (i = 0; i < (theme == 5 ? 6 : 4); i++) {
        if (theme == 5) {                                        // snow
            bx[i] -= d + ((tick + i) & 1); by[i] += 1 + (tick & i & 1);
            if (by[i] > 124) { by[i] = 0; bx[i] = DIV_REG; }
            spr1(bx[i], by[i], T_FLAKE, V1);
        } else if (theme == 1) {
            bx[i] -= d + 1 - ((tick >> 4 ^ i) & 1); by[i] += (tick + i) & 1;
            if (by[i] > 120) { by[i] = 0; bx[i] = DIV_REG; }
            spr1(bx[i], by[i], T_LEAF, 5);
        } else if (theme == 2) {
            d = tick + (i << 6);
            if (!d) { bx[i] = DIV_REG % 152; by[i] = 2 + (DIV_REG & 15); }
            if (d < 28 && by[i]) spr1(bx[i], by[i], T_SPARK, 6);
        } else if (i < 2) {
            bx[i] -= d; by[i] += 2;
            if (by[i] > 84 && by[i] < 180) { by[i] = 180; bx[i] = DIV_REG % 152; }
            if (by[i] < 4) {                                     // only stones overhead can drip: look for the lowest of them
                for (d = 0; d < 64 && kind(cam + bx[i] + 3, d + 4) & SOLID; d += 16) ;
                by[i] = d ? d : 180; if (!d) bx[i] = DIV_REG % 152;
            }
            if (by[i] < 85) spr1(bx[i], by[i], T_DROP, 0);
        }
    }
}
