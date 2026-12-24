// Holds on to every trunk and every wall with claw marks, climbs and slides about at random, and reports where he sinks into the ground, goes through a wall or stops being held by anything. climb3d course.bin number
#include "../3d/source/g3.c"
#include <stdio.h>
#include <stdlib.h>
#ifdef PAD
int padx, pady, camx, camy;
#endif
void sfx(int n) { (void)n; } void music(int n) { (void)n; }
static unsigned r_ = 77; static unsigned R(void) { r_ ^= r_ << 13; r_ ^= r_ >> 17; r_ ^= r_ << 5; return r_; }
int main(int c, char **a) {
    FILE *f = fopen(a[1], "rb"); static char d[2000000]; if (c < 3 || !fread(d, 1, sizeof d, f)) return 1; int n = atoi(a[2]); golds_ = 99; course(d, n); int bad = 0, np = 0, nw = 0; static const int K[] = { K_DOWN, K_DOWN, K_UP, K_LEFT, K_RIGHT, K_DOWN | K_LEFT, K_DOWN | K_RIGHT, K_UP | K_LEFT, K_UP | K_RIGHT, 0 };
    int N = W->ncyl + W->npoly; for (int i = 0; i < N; i++) {
        int pole = i < W->ncyl, bx_ = 0, by_ = 0, bz_ = 0, worst = 0, why = 0; const Cyl *q = CY + i; const Poly *p = P + i - W->ncyl; if (pole ? !q->climb : !p->kind || p->kind > 1 || !(p->fl & CLIMB)) continue; if (pole) np++; else nw++;
        for (int s = 0; s < (pole ? 24 : 8); s++) {
            course(d, n); g.hp = 5; int an = s * 32768 / 24;
            if (pole) { place(q->x + mq(sn(an), q->r + R_), q->y0 + (q->y1 - q->y0) * (1 + s % 3) / 4, q->z + mq(cs(an), q->r + R_), 0); g.act = A_POLE; g.pole = i; }
            else { int x = 0, y = 0, z = 0; for (int v = 0; v < p->nv; v++) { const int16_t *w = V + p->v[v] * 3; x += w[0] * 16; y += w[1] * 16; z += w[2] * 16; } x /= p->nv; y /= p->nv; z /= p->nv; int l = hyp(p->n[0], p->n[2]); if (!l) continue; int nx = p->n[0] * 4096 / l, nz = p->n[2] * 4096 / l; place(x + mq(nx, U(.42)), y - U(.42), z + mq(nz, U(.42)), 0); g.wn[0] = nx; g.wn[1] = 0; g.wn[2] = nz; g.wp = p; g.act = A_CLIMB; }
            { int x = g.x, z = g.z; walls(&x, g.y + U(.42), &z, R_ - U(.05)); posts(&x, g.y + U(.42), &z, R_ - U(.05)); if (hyp(x - g.x, z - g.z) > U(.12) && !pole) continue; if (floor_at(g.x, g.y + U(.9), g.z, 0) > g.y + U(.1)) continue; }
            if (!pole) { int in = 0; for (int j = 0; j < W->npoly; j++) { const Poly *w = P + j; if (w->kind != 1 || g.y + U(.42) < w->y0 << 5 || g.y + U(.42) > w->y1 << 5) continue; int e = mq(w->n[0], g.x) + mq(w->n[1], g.y + U(.42)) + mq(w->n[2], g.z) - w->c, k = ABS_(w->n[0]) > ABS_(w->n[2]) ? 2 : 0; if (e < 0 && e > -U(.9) && inside(w, (k ? g.z : g.x) >> 4, (g.y + U(.42)) >> 4, k, 1)) in = 1; } if (in) continue; }      // nobody gets there: the back of a board that lies on a wall
            int k = 0, was = g.act; for (int t = 0; t < 400; t++) { if (t % (8 + R() % 20) == 0) k = K[R() % 10]; keys = k; KD_ = 0; g.hp = 5; int ox = g.x, oz = g.z, oy = g.y; step(); int h = g.act == A_POLE || g.act == A_CLIMB || g.act == A_HANG; if (!h) break;
                int fl = floor_at(g.x, g.y + U(.7), g.z, 0) - g.y, x = g.x, z = g.z; if (fl > worst && fl < U(.7)) worst = fl, why = 1, bx_ = g.x, by_ = g.y, bz_ = g.z;
                if (through(ox, oz, g.x, g.z, g.y + U(.42)) && worst < U(2)) worst = U(2), why = 2, bx_ = g.x, by_ = g.y, bz_ = g.z; (void)was; (void)x; (void)z; (void)oy;
                if (g.act == A_CLIMB && !grip(g.x, g.y + U(.42), g.z, g.wn[0], g.wn[2], 0) && worst < U(1)) worst = U(1), why = 3, bx_ = g.x, by_ = g.y, bz_ = g.z; }
        }
        if (worst > U(.08)) bad++, printf("  course %s %s %d: %s %.2f at %.1f %.1f %.1f\n", a[2], pole ? "trunk" : "wall", pole ? i : i - W->ncyl, why == 1 ? "in the ground" : why == 2 ? "through a wall" : "holds on to nothing", worst / 4096., bx_ / 4096., by_ / 4096., bz_ / 4096.);
    }
    printf("course %s: %d trunks, %d walls, %d bad\n", a[2], np, nw, bad); return bad > 0; }
