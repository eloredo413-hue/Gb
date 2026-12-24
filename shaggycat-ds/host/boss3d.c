// A simple player against the bosses, with the real rules. boss3d course.bin number
#include "../3d/source/g3.h"
#include <stdio.h>
#include <stdlib.h>
static int snd[99]; void sfx(int n) { snd[n]++; } void music(int n) { (void)n; }
static uint32_t was; static void press(uint32_t k, int h) { g.cy = (h + 16384) & 32767; keys = k; KD_ = k & ~was; was = k; step(); }
int main(int c, char **a) {
    static char d[900000]; FILE *f = fopen(a[1], "rb"); if (!fread(d, 1, sizeof d, f)) return 1; int n = atoi(a[2]), wins = 0, hits = 0, tt = 0, falls = 0;
    for (int run = 0; run < 20; run++) {
        course(d, n); g.seed = run * 7919 + 1; golds_ = 99; int b = -1; for (int i = 0; i < nob; i++) if (ob[i].t == O_BIG || ob[i].t == O_KING) b = i; if (b < 0) return 0; Obj *o = ob + b; int king = o->t == O_KING, x = o->x, z = o->z + (king ? U(8) : 4096 * o->d * 3 / 4); place(x, floor_at(x, o->y + U(1.5), z, 0), z, 16384); was = 0; const Cyl *C = (const void *)((const char *)(W + 1) + W->off[6]); int t, hp = 5;
        for (t = 0; t < 30 * 150 && o->t != O_NONE; t++) { int dx = o->x - g.x, dz = o->z - g.z, D = hyp(dx, dz), h = at2(dx, dz); uint32_t k = 0; if (g.hp < hp) hits++; hp = g.hp; if (!g.hp) break; if (!king && g.ground && g.y < o->hy - U(2)) { int q = g.hp, v = g.nblue; (void)v; place(x, o->hy, z, 16384); g.hp = q; falls++; }
            if (!king) { if (o->st == 9) { int X = 2 * o->hx - o->x - g.x, Z = 2 * o->hz - o->z - g.z; if (hyp(o->x - o->hx, o->z - o->hz) < U(.8)) h += 16384, k = D < U(3) ? K_UP : 0; else h = at2(X, Z), k = hyp(X, Z) > U(.6) ? K_UP : 0; } else if (!g.ground) { k = D > U(.4) ? K_UP : 0; if (g.vy > 0) k |= K_B; } else if (D > U(4.2)) k = K_UP; else if (D > U(2.6)) k = (was & K_B) ? K_UP : K_UP | K_B; else h += 16384, k = K_UP; }
            else if (g.kst == 4) { k = !g.ground ? (D > U(.3) ? K_UP : 0) | (g.vy > 0 ? K_B : 0) : D < U(3.6) ? (was & K_B ? K_UP : K_UP | K_B) : K_UP; }
            else if (g.dizzy && g.ground && ABS_(U(.6) + (g.dizzy + 4) * 700 - hyp(g.x - g.hopx, g.z - g.hopz)) < U(1.6)) k = K_B | (was & K_UP);
            else if (g.dizzy && !g.ground && g.vy > 0) k = K_B;
            else if (g.kst == 7 && o->hp != 8 && D < U(6)) { int X = g.x - o->hx, Z = g.z - o->hz; h = hyp(X, Z) > U(10) ? at2(X, Z) + 10000 : h + 16384; k = K_UP; }
            else if (g.kst == 8 || (g.kst == 1 && D < U(4))) { int X = g.x - o->hx, Z = g.z - o->hz; h = hyp(X, Z) > U(10) ? at2(X, Z) + 10000 : at2(X, Z) + 7000; k = K_UP; }
            else { const Cyl *p = 0; int best = 1 << 30; for (int i = 0; i < W->ncyl; i++) { int q = hyp(C[i].x - g.x, C[i].z - g.z) + (hyp(C[i].x - o->x, C[i].z - o->z) < U(4) ? U(20) : 0); if (q < best) best = q, p = C + i; } int e = at2(p->x - o->x, p->z - o->z), X = p->x + sn(e) * 5 / 2, Z = p->z + cs(e) * 5 / 2; int q = hyp(X - g.x, Z - g.z); h = at2(X - g.x, Z - g.z); k = q > U(.5) ? K_UP : 0; }
            press(k, h); }
        if (o->t == O_NONE) wins++, tt += t / 30; }
    printf("course %d: won %d of 20, %d hits taken in all, %d falls, %d s on average\n", n, wins, hits, falls, wins ? tt / wins : 0);
}
