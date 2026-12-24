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
static u8 solidfor(Ent *e) {                                     // must a walker turn round?
    u16 x = e->d < 0 ? e->x : e->x + 15;
    return (kind(x, e->y + 8) & SOLID) || !(kind(x, (s16)e->y + 16) & (SOLID | THIN));
}
static const u8 TILE[] = { 0, T_MOUSE1, T_CROW1, T_ROBO1, T_SPID1, T_DOG1, T_CRAB1, T_JUMP1, T_FROG1, T_BAT1, T_MILK, T_LIFE, T_PUFF1, T_CHEESE, T_FISHY };
static const u8 PROP[] = { 0, V1 | 2, V1 | 3, V1 | 4, V1 | 7, V1 | 5, V1 | 4, V1 | 6, V1 | 1, V1 | 7, V1 | 7, V1 | 0, V1 | 0, V1 | 6, V1 | 5 };
static void thrown(Ent *e) {                                     // a dog that was hit flies off, lands on its back, sees stars, and gets up angry. st: 2 on its back, 3 angry, from 100 its speed + 150
    e->st = 104; e->tm = 0; e->d = X < e->x ? -1 : 1;
}
void entities(void) BANKED {
    u8 i, t, f, dy, hit; s16 dx; Ent *e = ent;
    while (*next != 255 && ((u16)*next << 4) < cam + 176) { if (((u16)*next << 4) + 16 > cam) { if (next[2] < 20) spawn(next[2], (u16)*next << 4, next[1] << 4); else addmover(); } next += 3; }
    for (i = 0; i < NE; i++, e++) {
        t = e->t;
        if (!t) continue;
        dx = e->x - X;
        if (dx < -120 || dx > 200) { e->t = 0; continue; }
        e->tm++; f = e->tm & 8 ? 4 : 0;
        switch (t) {
            case E_MOUSE: case E_ROBO: if (e->tm & 1) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } break;
            case E_CRAB: if (e->tm & 64) { if (solidfor(e)) e->d = -e->d; e->x += e->d; } else f = 0; break;
            case E_JUMP:                                               // leaps out of the water
                if (e->tm & 64) { e->y = 160; continue; }
                dy = e->tm & 63; if (dy == 1) sfx(S_SPLASH);
                e->y = 126 - (u8)(((u16)dy * (64 - dy)) >> 4); f = dy > 32 ? 4 : 0; break;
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
                if (!e->st) { f = 8; if (dx < 64 && dx > -64) { e->st = 1; e->tm = 0; e->d = dx > 0 ? -1 : 1; } }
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
                if (e->st > 99) {
                    if (e->st < 220) e->st += 3;
                    dy = e->y; e->y += (s8)(e->st - 150) >> 4;
                    if (e->x > 2 && !(kind(e->d > 0 ? e->x : e->x + 15, e->y + 8) & SOLID)) e->x -= e->d;
                    if (e->st > 150 && ((kind(e->x + 4, (s16)e->y + 16) | kind(e->x + 11, (s16)e->y + 16)) & (SOLID | THIN)) && ((u8)(dy + 15) >> 4) < ((u8)(e->y + 16) >> 4)) { e->y &= 0xf0; e->st = 2; e->tm = 0; sfx(S_BUMP); }
                    else if (e->y > 124) { e->t = 0; continue; }
                } else if (e->st == 2) {                               // two stars go round
                    dy = (e->tm >> 1) & 15; bit(e->x + dy - 3, e->y - 9, STAR); bit(e->x + 13 - dy, e->y - 7, STAR);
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
            case E_CHEESE: f = 0; e->x += e->d; e->x += e->d; if (e->st < 40) e->st += 2; if (e->tm < 14) e->y -= 2; else e->y += 2; if (e->y > 82) { e->t = E_PUFF; e->tm = 0; continue; } break;
        }
        dy = PROP[t]; if (e->d > 0 && t < E_MILK && f != 8) dy |= S_FLIPX;
        if (f == 8 || (t == E_DOG && (e->st == 2 || e->st > 99))) dy |= S_FLIPY;
        if (t == E_DOG) bit(e->x + (dy & S_FLIPX ? 5 : 3), dy & S_FLIPY ? e->y - (f ? 1 : 0) : e->y + (f ? 1 : 0), T_COLL, V1 | 4 | (dy & (S_FLIPX | S_FLIPY)));       // its collar
        spr(e->x, e->y, TILE[t] + f, dy);
        if (t == E_SPID) for (dy = 16; dy < e->y; dy += 16) bit(e->x + 7, dy, T_THREAD, V1 | 7);      // the thread, from the stones above
        if (t == E_PUFF || t == E_POP) continue;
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
void king(void) BANKED {
    u8 i, b, t, prop; s16 dx, x; OAM_item_t *o; Ent *e;
    if (!khp) { if (kt) { kt--; if (kt > 44 && !(kt & 7)) { puff(kx + (DIV_REG & 15), (u8)(ky >> 4) + (kt & 15)); sfx(S_HIT); } if (!kt) won = 1; } if (kt < 45 || kt & 2) return; }
    else {
        dx = X + 8 - (kx + 16);
        if (kinv) kinv--;
        if (kjump) {
            ky += kv; kv += 3;
            if (kd > 0) { if (kx < 126) kx++; } else if (kx > 2) kx--;
            if (ky >= 64 << 4) { ky = 64 << 4; kjump = 0; kt = 24 + (khp << 3); shake = 14; sfx(S_BOOM); if (khp < 4) { e = spawn(E_CHEESE, kx, 74); if (e) e->d = -1; e = spawn(E_CHEESE, kx + 16, 74); if (e) e->d = 1; } }
        } else if (!--kt) {
            kd = dx > 0 ? 1 : -1;
            if ((DIV_REG & 3) == 0) { e = spawn(E_CHEESE, kx + 8, 72); if (e) e->d = kd; kt = khp > 3 ? 40 : 28; sfx(S_SWIPE); }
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
    prop = (kd > 0 ? S_FLIPX : 0) | V1 | (kinv & 4 ? 4 : 2);
    i = (kjump || (tick & 16)) && khp; t = T_KING + (i ? 16 : 0);
    spr(kd > 0 ? kx + 12 : kx + 4, (ky >> 4) + (i ? 2 : 0), T_CROWN, V1 | 6 | (prop & S_FLIPX));
    x = kx + (kd > 0 ? 21 : 11) - cam; b = (u8)(ky >> 4) + (i ? 2 : 0);      // a red cape with white fur at the neck
    spr1(x - 8, b + 14, T_KING + 36, V1 | 4); spr1(x, b + 14, T_KING + 36, V1 | 4 | S_FLIPX);
    b = (u8)(ky >> 4) + 16; x = kx + 8;
    o = &shadow_OAM[on];
    for (i = 0; i < 8; i++, o++, t += 2) { o->y = i > 3 ? b + 16 : b; o->x = (u8)x + (prop & S_FLIPX ? 24 - ((i & 3) << 3) : (i & 3) << 3); o->tile = t; o->prop = prop; }
    on += 8; b = (u8)(ky >> 4) + 15; x = kx + (kd > 0 ? 21 : 11) - cam;
    spr1(x - 16, b, T_KING + 32, V1 | 4); spr1(x + 8, b, T_KING + 32, V1 | 4 | S_FLIPX);
}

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
