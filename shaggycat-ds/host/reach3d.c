// Explores a course with the real rules and reports what can be reached. reach3d course.bin number seconds [timed]
#include "../3d/source/g3.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
void sfx(int n) { (void)n; } void music(int n) { (void)n; }
typedef struct { Game g; int nbx, n, vis; Bx bx[32]; int key, par; Obj ob[]; } St;
static St **pool; static int np, cap = 400000; static int *tab; static unsigned M = 1 << 20; static int seen[NO]; static unsigned r_ = 12345; static unsigned R(void) { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_; }
static int key(void) { int x = (g.x + (1 << 24)) >> 12, y = (g.y + (1 << 24)) >> 11, z = (g.z + (1 << 24)) >> 12; int k = g.act == A_POLE || g.act == A_CLIMB || g.act == A_HANG ? 1 : g.act == A_SWIM ? 2 : 0; return ((x & 1023) | (z & 1023) << 10 | (y & 511) << 20 | (k & 3) << 29) & 0x7fffffff; }
static void add(int par, int timed) { if (g.act == A_ENTER || g.act == A_WIN || g.act == A_DEAD || g.act == A_HURT || g.act == A_AIR || g.act == A_POUND || g.act == A_DIVE) return; int k = key(); unsigned h = (unsigned)k * 2654435761u >> 12; while (tab[h] && pool[tab[h] - 1]->key != k) h = (h + 1) & (M - 1);
    if (tab[h]) { St *s = pool[tab[h] - 1]; if (timed ? s->g.timer >= g.timer : 1) return; s->g = g; s->nbx = nbx; memcpy(s->bx, bx, sizeof bx); memcpy(s->ob, ob, s->n * sizeof(Obj)); s->par = par; s->vis = 0; return; }
    if (np >= cap) return; St *s = malloc(sizeof(St) + nob * sizeof(Obj)); s->g = g; s->nbx = nbx; s->n = nob; memcpy(s->bx, bx, sizeof bx); memcpy(s->ob, ob, nob * sizeof(Obj)); s->key = k; s->par = par; s->vis = 0; pool[np++] = s; tab[h] = np; }
static void touch(int timed) { for (int i = 0; i < nob; i++) if (!seen[i]) { Obj *o = ob + i; int t = o->t; if (!t) continue; if (t == O_PORTAL) { if (g.act == A_ENTER && g.enter == o->a + 1 && hyp(o->x - g.x, o->z - g.z) < U(3)) seen[i] = 1; continue; } int d = hyp(o->x - g.x, o->z - g.z), dy = o->y - g.y; int lim = t == O_PORTAL ? U(.75) : t == O_BIG ? U(3) : t == O_BOX || t == O_CRATE ? U(1.7) : U(.95); if (d < lim && dy < (t == O_BOX ? U(2.8) : U(1.5)) && dy > -U(.9)) { if (timed && !g.timer) continue; if (timed && (t != O_GOLD || o->b != 4)) continue; seen[i] = timed ? g.timer : 1; } } }
int main(int c, char **a) {
    FILE *f = fopen(a[1], "rb"); static char d[900000]; if (!fread(d, 1, sizeof d, f)) return 1; int n = atoi(a[2]), timed = c > 4; double T = atof(a[3]); golds_ = 99; course(d, n); pool = malloc(cap * sizeof *pool); tab = calloc(M, 4); int n0 = nob, bell = -1; for (int i = 0; i < nob; i++) if (ob[i].t == O_BELL) bell = i;
    if (getenv("AT")) { double X, Y, Z; sscanf(getenv("AT"), "%lf,%lf,%lf", &X, &Y, &Z); place(X * 4096, Y * 4096, Z * 4096, 0); }
    if (timed) { if (bell < 0) return 0; int by = floor_at(ob[bell].x, ob[bell].y + U(.5), ob[bell].z + U(1.2), 0); place(ob[bell].x, by, ob[bell].z + U(1.2), 0); g.timer = ob[bell].a * 30; }
    int hi = getenv("HI") != 0; static char alive[NO]; for (int i = 0; i < nob; i++) alive[i] = ob[i].t; static Obj init[NO]; memcpy(init, ob, sizeof ob);
    step(); g.act = A_STAND; add(-1, timed); clock_t t0 = clock(); long steps = 0;
    while (clock() - t0 < T * CLOCKS_PER_SEC && np) {
        int b = R() % np; for (int k = 0; k < 6; k++) { int q = k < 3 && np > 400 ? np - 1 - R() % 400 : R() % np; if (pool[q]->vis < pool[b]->vis) b = q; } St *s = pool[b]; s->vis++;
        g = s->g; nbx = s->nbx; memcpy(bx, s->bx, sizeof bx); memset(ob, 0, sizeof ob); nob = s->n; memcpy(ob, s->ob, nob * sizeof(Obj)); memset(bit, 0, sizeof bit); crs = n;
        if (hi && R() % 2) { int B = b; for (int k = 0; k < 60; k++) { int q = R() % np; if (pool[q]->g.y - pool[q]->vis * 400 > pool[B]->g.y - pool[B]->vis * 400) B = q; } pool[b]->vis--; b = B; s = pool[b]; s->vis++; g = s->g; nbx = s->nbx; memcpy(bx, s->bx, sizeof bx); memset(ob, 0, sizeof ob); nob = s->n; memcpy(ob, s->ob, nob * sizeof(Obj)); }
        int h = R() & 32767, kind = R() % 9, len = 10 + R() % 40; if (g.act == A_CLIMB || g.act == A_POLE || g.act == A_HANG) kind = R() % 3 ? 9 : 10; else if (g.act == A_SWIM) kind = 11 + R() % 3; else if (R() % 5 == 0) { int i = R() % n0; h = at2(init[i].x - g.x, init[i].z - g.z); }
        static const uint32_t D[4] = { K_UP, K_UP, K_LEFT, K_RIGHT }; int dir = R() % 4; int kick = R() % 3; g.cy = (h + 16384) & 32767;
        for (int i = 0; i < len + 60; i++) {
            uint32_t was = keys, k = 0; int air = !g.ground && g.act != A_SWIM && !(g.act >= A_POLE && g.act <= A_PULL); if (i >= len && !air) break; k = K_UP;
            switch (kind) { case 0: break; case 1: case 2: if (i >= len / 2 && i < len / 2 + 14) k |= K_B; break; case 3: case 4: if (g.ground ? !(was & K_B) && i > 8 : g.vy > 0) k |= K_B; break; case 5: k = i < 3 ? K_R : i < 24 ? K_R | K_B : R() % 2 ? K_UP : K_UP; break; case 6: if (i > 14) k |= K_R; if (i > 15) k |= K_B; break; case 7: if (i > 12 && i < 20) k |= K_B; if (i > 28) k |= K_A; break; case 8: k = i < len / 2 ? K_UP : 0; if (i == len / 2) k = K_A; break;
                case 9: k = D[dir]; break; case 10: k = i == 0 ? 0 : i < 14 ? K_B | (dir > 1 ? 0 : K_UP) : K_UP; break; case 11: break; case 12: k |= K_R; break; case 13: if (i & 2) k |= K_B; break; }
            if (kick && air && g.wallt && !(was & K_B) && g.tm > 2) k |= K_B;
            keys = k; KD_ = k & ~was; if (!(g.act >= A_POLE && g.act <= A_PULL) || kind != 9) g.cy = (h + 16384) & 32767; g.inv = 5; g.hp = 5; int ly = g.act; (void)ly; Obj *q = ob; (void)q; step(); steps++; if (g.hp < 5) break; if (g.act == A_WIN || g.act == A_ENTER) { touch(timed); break; } touch(timed); if (kick && air && g.wallt && g.act == A_AIR && g.kind == J_KICK && g.tm == 1) h = (h + 16384) & 32767;
            if (!(i & 7)) add(b, timed);
        }
        add(b, timed);
    }
    // report
    if (getenv("ESC")) { double L = atof(getenv("ESC")); int m = 0; for (int i = 0; i < np && m < 6; i++) if (abs(pool[i]->g.x) > L * 4096 || abs(pool[i]->g.z) > L * 4096 || pool[i]->g.y < -10 * 4096) { m++; for (int q = i, k = 0; q >= 0 && k < 7; q = pool[q]->par, k++) printf("%s%.1f %.1f %.1f act%d kind%d", k ? " <- " : "ESC ", pool[q]->g.x / 4096., pool[q]->g.y / 4096., pool[q]->g.z / 4096., pool[q]->g.act, pool[q]->g.kind); puts(""); } }
    static const char *N[] = { "", "fish", "blue", "GOLD", "box", "crate", "", "", "bell", "sign", "PORTAL", "milk", "tuna", "BIG" }; int fish = 0, nf = 0; printf("course %d%s: %d places, %ld steps\n", n, timed ? " timed" : "", np, steps);
    for (int i = 0; i < n0; i++) { int t = init[i].t; if (timed) { if (t == O_GOLD && init[i].b == 4) printf("  bell run: %s, %d of %d seconds left\n", seen[i] ? "yes" : "NO", seen[i] / 30, init[bell].a); continue; } if (t > 13 || t == O_SPRING || t == O_LIFT) continue; int v = t == O_FISH ? 1 : t == O_BLUE ? 2 : (t == O_BOX || t == O_CRATE) && !init[i].b ? (init[i].a > 1 ? init[i].a : 1) : 0; nf += v; if (seen[i]) fish += v; if (!seen[i]) printf("  not reached: %s a%d b%d at %.1f %.1f %.1f\n", N[t], init[i].a, init[i].b, init[i].x / 4096., init[i].y / 4096., init[i].z / 4096.); }
    if (!timed) printf("  fish reached %d of %d\n", fish, nf);
}
