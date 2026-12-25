#include "g3.h"
Game g; Obj ob[NO]; Bit bit[NB]; Bx bx[32]; int nob, nbx, lives = 5, need[8], golds_, crs; const Course *W; uint32_t keys, KD_; uint8_t goldbits[8];
static const int16_t *V; static const Poly *P; static const uint16_t *GI, *GL; static const Cyl *CY; static const Thing *TH;
#define G_ 123                                                           // gravity
#define RUN 985
#define R_ U(.42)                                                        // how wide the cat is
#define TALL U(1.05)
unsigned rnd(void) { return (g.seed = g.seed * 1103515245u + 12345u) >> 16; }
int isq(uint32_t v) { uint32_t r = 0, b = 1u << 30; while (b > v) b >>= 2; while (b) { if (v >= r + b) { v -= r + b; r = (r >> 1) + b; } else r >>= 1; b >>= 2; } return r; }
int hyp(int x, int z) { x = ABS_(x); z = ABS_(z); int s = 0; while (x > 32767 || z > 32767) x >>= 1, z >>= 1, s++; return isq((uint32_t)(x * x) + (uint32_t)(z * z)) << s; }
int at2(int x, int z) { int ax = ABS_(x), az = ABS_(z); if (!ax && !az) return 0; int mn = MIN_(ax, az), mx = MAX_(ax, az), t = (int)(((int64_t)mn << 12) / mx), a = (int)(((int64_t)t * (5344 - (int)(((int64_t)(t - 0) * 1248) >> 12))) >> 12); if (ax > az) a = 8192 - a; if (z < 0) a = 16384 - a; return x < 0 ? -a : a; }
static int wrap(int a) { return (int16_t)(a << 1) >> 1; }
static int turn(int a, int b, int s) { int d = wrap(b - a); return wrap(a + CL(d, -s, s)); }
void spark(int t, int x, int y, int z, int n, int col) {
    for (Bit *b = bit; b < bit + NB && n; b++) if (!b->life) { int a = rnd() & 32767, v = 100 + (rnd() & 255); if (t == P_RING || t == P_ZED) v = 0; if (t == P_BUB) v /= 6; if (t == P_BLAST) v /= 2; *b = (Bit){ x, y, z, mq(sn(a), v), t == P_DUST || t == P_BLAST ? 60 : t == P_ZED ? 90 : t == P_BUB ? 130 : 300 + (rnd() & 255), mq(cs(a), v), t, 0, 0, col }; b->life = b->max = t == P_BLAST ? 15 + (rnd() & 7) : t == P_DUST ? 12 : t == P_RING ? 12 + col * 8 : t == P_ZED || t == P_BUB ? 30 : 20; if (t == P_RING) b->vy = 0; n--; }
}
// a boss goes up in fire: small bursts all over it, and at last one great one
static void blast(int x, int y, int z, int r, int n) { while (n--) { int a = rnd() % (2 * r) - r, b = rnd() % (2 * r) - r, c = rnd() % (2 * r) - r; spark(P_BLAST, x + a, y + b, z + c, 1, 0); } }
static void kaboom(int x, int y, int z, int r) { memset(bit, 0, sizeof bit); blast(x, y, z, r, 20); for (int i = 0; i < 2; i++) spark(P_RING, x, y - r + i * r, z, 1, 1); spark(P_SHARD, x, y, z, 14, 0); spark(P_STAR, x, y, z, 14, 0); g.shake = 18; sfx(S_BOOM); sfx(S_CRACK); }
static void bits(void) { for (Bit *b = bit; b < bit + NB; b++) if (b->life) { b->life--; b->x += b->vx; b->y += b->vy; b->z += b->vz; if (b->t == P_SHARD || b->t == P_DROP || b->t == P_STAR) b->vy -= 40; } }
// ------------------------------------------------------------------ the ground
static int cell(int x, int z) { int i = (x - W->x0) >> 14, j = (z - W->z0) >> 14; return i < 0 || j < 0 || i >= W->gw || j >= W->gh ? -1 : j * W->gw + i; }
#ifdef ITCM_CODE
#define FAST ITCM_CODE
#else
#define FAST
#endif
FAST static int inside(const Poly *p, int u, int v, int iu, int iv) {          // orientation does not matter
    int pos = 0, neg = 0; const int16_t *a = V + p->v[p->nv - 1] * 3;
    for (int i = 0; i < p->nv; i++) { const int16_t *b = V + p->v[i] * 3; int c = (b[iu] - a[iu]) * (v - a[iv]) - (b[iv] - a[iv]) * (u - a[iu]); if (c > 512) pos = 1; if (c < -512) neg = 1; if (pos & neg) return 0; a = b; }
    return 1;
}
#define NOFLOOR (-(1 << 26))
FAST int floor_at(int x, int y, int z, const Poly **fp) {
    int c = cell(x, z), best = NOFLOOR; if (fp) *fp = 0; if (c < 0) return best;
    for (int i = GI[c]; i < GI[c + 1]; i++) { const Poly *p = P + GL[i]; if (p->kind) break; if ((p->y0 << 5) > y || (p->y1 << 5) < best) continue; int h = p->c + mq(p->a, x) + mq(p->b, z); if (h > y || h <= best || !inside(p, x >> 4, z >> 4, 0, 2)) continue; best = h; if (fp) *fp = p; }
    return best;
}
int ceil_at(int x, int y, int z) {
    int c = cell(x, z), best = 1 << 26; if (c < 0) return best;
    for (int i = GI[c + 1] - 1; i >= GI[c]; i--) { const Poly *p = P + GL[i]; if (p->kind != 2) break; if ((p->y1 << 5) < y) continue; int h = p->c + mq(p->a, x) + mq(p->b, z); if (h < y || h >= best || !inside(p, x >> 4, z >> 4, 0, 2)) continue; best = h; }
    for (Bx *b = bx; b < bx + nbx; b++) if (x > b->x0 && x < b->x1 && z > b->z0 && z < b->z1 && b->y0 >= y - U(.3) && b->y0 < best) best = b->y0;
    return best;
}
static int boxfloor(int x, int y, int z, int *o) { int best = NOFLOOR; for (Bx *b = bx; b < bx + nbx; b++) if (x > b->x0 - 500 && x < b->x1 + 500 && z > b->z0 - 500 && z < b->z1 + 500 && b->y1 <= y && b->y1 > best) best = b->y1, *o = b->o; return best; }
// the ground inside a square round a point, cut to its edges: shadows are laid on these pieces
static int cut(int (*a)[3], int n, int (*b)[3], int k, int sg, int r) {
    int m = 0; for (int i = 0; i < n; i++) { int *p = a[i], *q = a[(i + 1) % n], dp = r - sg * p[k], dq = r - sg * q[k]; if (dp >= 0) memcpy(b[m++], p, 12); if ((dp < 0) != (dq < 0)) { int t = (int)(((int64_t)dp << 12) / (dp - dq)); for (int j = 0; j < 3; j++) b[m][j] = p[j] + mq(q[j] - p[j], t); b[m++][k] = sg * r; } }
    return m;
}
static void square(int (*a)[3], int n, int r, int up, int dn, void (*f)(int (*)[3], int)) {
    int b[12][3]; if ((n = cut(a, n, b, 0, 1, r)) < 3 || (n = cut(b, n, a, 0, -1, r)) < 3 || (n = cut(a, n, b, 2, 1, r)) < 3 || (n = cut(b, n, a, 2, -1, r)) < 3) return;
    int lo = 1 << 30, hi = -lo; for (int i = 0; i < n; i++) lo = MIN_(lo, a[i][1]), hi = MAX_(hi, a[i][1]); if (hi >= -dn && lo <= up) f(a, n);
}
void drape(int x, int y, int z, int r, void (*f)(int (*)[3], int)) {
    int a[12][3], had[32], nh = 0;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) {
        int c = cell(i ? x + r : x - r, j ? z + r : z - r); if (c < 0 || (i && c == cell(x - r, j ? z + r : z - r)) || (j && c == cell(i ? x + r : x - r, z - r))) continue;
        for (int k = GI[c]; k < GI[c + 1]; k++) { const Poly *p = P + GL[k]; int q = 0; if (p->kind) break; if (p->n[1] < 1400 || (p->y0 << 5) > y + r + U(.3) || (p->y1 << 5) < y - r - U(.5)) continue; while (q < nh && had[q] != GL[k]) q++; if (q < nh) continue; if (nh < 32) had[nh++] = GL[k];
            for (int v = 0; v < p->nv; v++) { const int16_t *w = V + p->v[v] * 3; a[v][0] = w[0] * 16 - x; a[v][1] = w[1] * 16 - y; a[v][2] = w[2] * 16 - z; } square(a, p->nv, r, r + U(.3), r + U(.5), f); } }
    for (Bx *b = bx; b < bx + nbx; b++) if (b->o >= 0 && ABS_(b->y1 - y) < U(.6)) { int q[4][3] = { { b->x0 - x, b->y1 - y, b->z1 - z }, { b->x1 - x, b->y1 - y, b->z1 - z }, { b->x1 - x, b->y1 - y, b->z0 - z }, { b->x0 - x, b->y1 - y, b->z0 - z } }; memcpy(a, q, sizeof q); square(a, 4, r, r, r, f); }
}
static const Poly *hitw; static int hitn[3], hitpole;
FAST static int walls(int *x, int y, int *z, int r) {
    int c = cell(*x, *z), n = 0; if (c < 0) return 0;
    for (int i = GI[c]; i < GI[c + 1]; i++) {
        const Poly *p = P + GL[i]; if (!p->kind) continue; if (p->kind > 1) break; if (y < p->y0 << 5 || y > p->y1 << 5) continue;
        int d = mq(p->n[0], *x) + mq(p->n[1], y) + mq(p->n[2], *z) - p->c; if (d >= r || d < -U(.4)) continue;
        int k = ABS_(p->n[0]) > ABS_(p->n[2]) ? 2 : 0; if (!inside(p, (k ? *z : *x) >> 4, y >> 4, k, 1)) continue;
        *x += mq(p->n[0], r - d); *z += mq(p->n[2], r - d); hitw = p; hitn[0] = p->n[0]; hitn[1] = p->n[1]; hitn[2] = p->n[2]; n++;
    }
    return n;
}
static int posts(int *x, int y, int *z, int r) {                          // round trunks, and boxes that can move or break
    int n = 0; hitpole = -1;
    for (int i = 0; i < W->ncyl; i++) { const Cyl *c = CY + i; int dx = *x - c->x, dz = *z - c->z, q = c->r + r; if (ABS_(dx) >= q || ABS_(dz) >= q || y < c->y0 || y > c->y1) continue; int d = hyp(dx, dz); if (d >= q || !d) continue; dx = (int)((int64_t)dx * 4096 / d); dz = (int)((int64_t)dz * 4096 / d); *x = c->x + mq(dx, q); *z = c->z + mq(dz, q); hitn[0] = dx; hitn[1] = 0; hitn[2] = dz; hitw = 0; if (c->climb) hitpole = i; n++; }
    for (Bx *b = bx; b < bx + nbx; b++) { if (y <= b->y0 || y >= b->y1 || *x <= b->x0 - r || *x >= b->x1 + r || *z <= b->z0 - r || *z >= b->z1 + r) continue; int d[4] = { *x - b->x0 + r, b->x1 + r - *x, *z - b->z0 + r, b->z1 + r - *z }, k = 0; for (int i = 1; i < 4; i++) if (d[i] < d[k]) k = i; hitn[0] = hitn[1] = hitn[2] = 0; if (k < 2) *x += k ? d[1] : -d[0], hitn[0] = k ? 4096 : -4096; else *z += k == 3 ? d[3] : -d[2], hitn[2] = k == 3 ? 4096 : -4096; hitw = 0; n++; }
    return n;
}
static int through(int x0, int z0, int x1, int z1, int y) {                 // has this step gone through a wall
    for (int k = 0; k < 2; k++) { int c = k ? cell(x1, z1) : cell(x0, z0); if (c < 0 || (k && c == cell(x0, z0))) continue;
        for (int i = GI[c]; i < GI[c + 1]; i++) { const Poly *p = P + GL[i]; if (!p->kind) continue; if (p->kind > 1) break; if (y < p->y0 << 5 || y > p->y1 << 5) continue; int q = mq(p->n[1], y) - p->c, a = mq(p->n[0], x0) + mq(p->n[2], z0) + q, b = mq(p->n[0], x1) + mq(p->n[2], z1) + q; if (a < 0 || b >= 0) continue; int t = (int)(((int64_t)a << 12) / (a - b)), u = ABS_(p->n[0]) > ABS_(p->n[2]) ? 2 : 0; if (inside(p, (u ? z0 + mq(z1 - z0, t) : x0 + mq(x1 - x0, t)) >> 4, y >> 4, u, 1)) return 1; } }
    return 0;
}
static int allwalls1(int *x, int y, int *z, int r, int tall) { int n = 0; n += walls(x, y + U(.42), z, r); n += walls(x, y + tall * 7 / 8, z, r); n += posts(x, y + U(.42), z, r); if (n) n += walls(x, y + U(.42), z, r); return n; }
static int allwalls(int *x, int y, int *z, int r, int tall) {
    int n = allwalls1(x, y, z, r, tall); if ((n || g.act == A_SWIM) && through(g.x, g.z, *x, *z, y + U(.42))) *x = g.x, *z = g.z, n = MAX_(n, 1);
    if (*x < W->lim[0]) *x = W->lim[0]; if (*z < W->lim[1]) *z = W->lim[1]; if (*x > W->lim[2]) *x = W->lim[2]; if (*z > W->lim[3]) *z = W->lim[3]; return n;
}
// ------------------------------------------------------------------ the camera: on a leash behind the cat, never inside a wall
FAST static int blocked(int x, int y, int z, int X, int Y, int Z) {             // how much of the way from the cat to the lens is free, Q12
    int best = 4096;
    for (int s = 0; s <= 4; s++) {
        int c = cell(x + (X - x) * s / 4, z + (Z - z) * s / 4); if (c < 0) continue; if (s) { int c0 = cell(x + (X - x) * (s - 1) / 4, z + (Z - z) * (s - 1) / 4); if (c0 == c) continue; }
        for (int i = GI[c]; i < GI[c + 1]; i++) {
            const Poly *p = P + GL[i]; int d0, d1; if (p->fl & 32) continue;
            if (p->kind == 1) d0 = mq(p->n[0], x) + mq(p->n[1], y) + mq(p->n[2], z) - p->c, d1 = mq(p->n[0], X) + mq(p->n[1], Y) + mq(p->n[2], Z) - p->c;
            else { d0 = y - (p->c + mq(p->a, x) + mq(p->b, z)); d1 = Y - (p->c + mq(p->a, X) + mq(p->b, Z)); if (p->kind == 2) d0 = -d0, d1 = -d1; }
            if (d0 <= 0 || d1 > 600) continue; if (d0 - d1 <= 0) continue; int t = (int)(((int64_t)(d0 - MIN_(600, d0 / 2)) << 12) / (d0 - d1)); if (t >= best || t < 0) continue;
            int hx = x + mq(X - x, t), hy = y + mq(Y - y, t), hz = z + mq(Z - z, t), k = p->kind != 1 ? 3 : ABS_(p->n[0]) > ABS_(p->n[2]) ? 2 : 0; if (k == 3 ? inside(p, hx >> 4, hz >> 4, 0, 2) : inside(p, (k ? hz : hx) >> 4, hy >> 4, k, 1)) best = t;
        }
    }
    return best;
}
// the crown of a tree between the cat and the lens: the lens comes nearer until it is in front of the leaves, so nothing has to be made see-through
static int crowns(int want, int dx, int dy, int dz) {
    const Prop *q = (const Prop *)((const uint8_t *)(W + 1) + W->off[7]);
    for (int i = 0; i < W->nprop; i++, q++) {
        if (!q->big) continue; int x = q->x - g.tx, z = q->z - g.tz, r = mq(q->s, U(1.7)); if (ABS_(x) > want + r || ABS_(z) > want + r || hyp(x, z) < r + U(.3)) continue; int y = q->y + mq(q->s, U(2.5)) - g.ty, a = mq(x, dx) + mq(y, dy) + mq(z, dz); if (a < 0 || a > want + r) continue;
        int64_t p = ((int64_t)x * x + (int64_t)y * y + (int64_t)z * z - (int64_t)a * a) >> 12, h = ((int64_t)r * r >> 12) - p; if (h <= 0) continue; int e = a - isq((uint32_t)h << 12) - U(.3); if (e < want) want = MAX_(e, U(2.4));
    }
    return want;
}
// under the leaves of a huge tree the lens stays below them too: how high it may go
static int leaves(void) {
    const Prop *q = (const Prop *)((const uint8_t *)(W + 1) + W->off[7]); int lid = 1 << 28;
    for (int i = 0; i < W->nprop; i++, q++) { if (!q->big || q->s < U(3)) continue; int b = q->y + mq(q->s, U(2.2)) - U(.2); if (g.y < b && g.y > b - U(5) && hyp(q->x - g.x, q->z - g.z) < mq(q->s, U(2.1))) lid = MIN_(lid, b); }
    return lid;
}
void camera(int snap) {
    int fx = g.x, fy = g.y + U(1.1) + (g.mega ? U(1.2) : 0), fz = g.z;
    if (g.act == A_AIR && g.y - g.floory < U(4) && g.kind != J_SPRING && g.floory < g.y) fy = MAX_(g.floory, g.y - U(2.2)) + U(1.1);
    int ko = g.act == A_DEAD && g.tm > 5 ? g.tm : 0; if (ko > 68) fy = g.y + U(.55);      // knocked out: the lens comes round to his face, and looks down on him where he lies
    if (snap) { g.tx = fx; g.ty = fy; g.tz = fz; g.cy = wrap(g.face + 16384); g.dist = U(7); g.cp = 1500; } else { g.tx += (fx - g.tx) / 3; g.ty += (fy - g.ty) / 7; if (ABS_(fy - g.ty) > U(3)) g.ty = fy + (fy > g.ty ? -U(3) : U(3)); g.tz += (fz - g.tz) / 3; }
    int hang = g.act == A_POLE || g.act == A_CLIMB || g.act == A_HANG || g.act == A_PULL || g.act == A_WALL, back = wrap(g.face + 16384 - g.cy), cv = 0;
    if (keys & K_X && !(keys & K_R)) cv = 480, g.cman = 40, g.cbehind = 0; if (keys & K_Y && !(keys & K_R)) cv = -480, g.cman = 40, g.cbehind = 0;
#ifdef PAD
    if (camx) cv = camx * 620 / 4096, g.cman = 40, g.cbehind = 0;
#endif
    if (keys & K_L) g.cbehind = 30, g.cman = 0; if (g.cbehind) { g.cbehind--; cv = CL(back / 5, -1300, 1300); }
    if (snap) g.cv = 0; g.cv += CL(cv - g.cv, -130, 130) / (ABS_(cv) < ABS_(g.cv) ? 1 : 1); if (!cv && ABS_(g.cv) < 130) g.cv = 0; g.cy = wrap(g.cy + g.cv);      // gathers speed and slows down again
    if (g.cman) g.cman--; else if (g.cbehind) {}
    else if (hang) g.cy = wrap(g.cy + back / 9);
    else if (!snap && (g.spd > 300 || g.act == A_AIR || g.act == A_BELLY)) {                                     // swings round behind, faster when the cat runs across the view
        int v = hyp(g.vx, g.vz), h = v > 200 ? at2(g.vx, g.vz) : g.face, d = wrap(h + 16384 - g.cy), q = ABS_(d); if (q < 13000) g.cy = wrap(g.cy + d * MIN_(v, 1400) / 1000 / (g.act == A_BELLY ? 6 : 34));
    }
    int far_ = ko ? U(3.3) : hang ? U(3.3) : g.act == A_WIN ? U(4.2) : g.act == A_BELLY ? U(5.6) + MIN_(g.spd, 2750) : g.mega ? U(10) : W->low == U(-13) ? U(6) : U(7.2), pw = ko > 68 ? 3300 : ko ? 800 : hang ? 500 : g.act == A_BELLY ? 2300 : g.act == A_WIN ? 900 : g.act == A_SWIM ? (g.y < W->water - U(1.4) ? 700 : 1300) : 1500 + CL((g.y - g.floory) / 24, 0, 1500);
#ifdef PAD
    { static int tilt; tilt += (camy ? camy / 2 - tilt : -tilt) / (camy ? 8 : 20); pw = CL(pw + tilt, 100, 4600); }
#endif
    { int lid = leaves(); if (lid < 1 << 27) pw = CL(at2(lid - g.ty, MAX_(g.want, U(1))), 60, pw); }
    if (g.khp > 0 && !ko && ob[g.kobj].t == O_KING) {      // the Rat King stands between the lens and the cat: over his head
        Obj *o = ob + g.kobj; int ax = sn(g.cy), az = cs(g.cy), rx = o->x - g.tx, rz = o->z - g.tz, t = mq(rx, ax) + mq(rz, az), s = ABS_(mq(rx, az) - mq(rz, ax)); if (t > U(.8) && t < U(10) && s < U(3.6)) pw += (MAX_(pw, 5700) - pw) * (MIN_(U(3.6) - s, U(1.5)) >> 6) / (U(1.5) >> 6);
    }
    if (g.act == A_WIN) g.cy = wrap(g.cy + wrap(g.face - g.cy) / 8); if (ko) g.cy = wrap(g.cy + wrap(g.face + (ko > 68 ? 4600 : 1800) - g.cy) / (ko > 68 ? 12 : 7));
    if (snap) g.want = far_; g.want += (far_ - g.want) / 8; int want = g.want; g.cp += (pw - g.cp) / 10; int cp = cs(g.cp), X = g.tx + mq(mq(sn(g.cy), cp), want), Y = g.ty + mq(sn(g.cp), want), Z = g.tz + mq(mq(cs(g.cy), cp), want);
    int k = blocked(g.tx, g.ty, g.tz, X, Y, Z), d = crowns(MAX_(U(1.5), mq(want, k)), mq(sn(g.cy), cp), sn(g.cp), mq(cs(g.cy), cp)); if (d < g.dist || snap) g.dist = d; else g.dist += (d - g.dist) / 12 + 1;
    g.ex = g.tx + mq(mq(sn(g.cy), cp), g.dist); g.ey = g.ty + mq(sn(g.cp), g.dist); g.ez = g.tz + mq(mq(cs(g.cy), cp), g.dist);
    if (g.dist < U(4)) g.ey += (U(4) - g.dist) / 4;
#ifdef PAD
    { int f = floor_at(g.ex, g.ey + U(.9), g.ez, 0); if (f > -(1 << 25) && g.ey < f + U(.48)) g.ey = f + U(.48); }      // never so low that the lens looks under the floor
#endif
}
// ------------------------------------------------------------------ the cat
static void act(int a) { g.act = a; g.tm = 0; }
void place(int x, int y, int z, int face) { g.x = x; g.y = y; g.z = z; g.face = face; g.vx = g.vy = g.vz = g.spd = 0; act(A_STAND); g.ground = 1; g.floory = y; g.lastx = x; g.lasty = y; g.lastz = z; g.inv = 45; g.rideo = -1; camera(1); }
static int foe(int t) { return t >= O_MOUSE && t <= O_BAT; }
static int prey(int reach) {                                               // turns him to whatever is worth a swipe, if it is near and not behind him
    int best = reach, a = -1; for (Obj *o = ob; o < ob + nob; o++) { int big = o->t == O_BIG || o->t == O_KING; if (!foe(o->t) && !big && o->t != O_CRATE) continue; if (o->t == O_BIG && o->st > 7) continue; int dx = o->x - g.x, dz = o->z - g.z, dy = o->y - g.y; if (ABS_(dx) > U(8) || ABS_(dz) > U(8) || ABS_(dy) > U(2.4)) continue; int d = hyp(dx, dz) - (big ? U(1.6) : 0), h = at2(dx, dz); if (d < best && (d < U(1.2) || ABS_(wrap(h - g.face)) < 11500)) best = d, a = h & 32767; }
    if (a < 0) return 0; g.face = wrap(a); return 1;
}
static void hurt(int fx, int fz, int n) {
    if (dbg_fly || g.inv || g.mega || g.act == A_DEAD || g.act == A_WIN || g.act == A_ENTER) return;
    g.hp -= n; g.inv = 60; sfx(S_HURT); spark(P_STAR, g.x, g.y + U(.8), g.z, 5, 1); int a = at2(g.x - fx, g.z - fz); g.vx = mq(sn(a), 600); g.vz = mq(cs(a), 600); g.vy = 900; g.ground = 0; act(A_HURT); g.shake = 6; if (g.hp <= 0) { g.hp = 0; act(A_DEAD); music(M_NONE); sfx(S_MEOW); }
}
static void lost(void) {                                                   // fell out of the world: back to firm ground, a little sorer
    int i; if (g.act == A_DEAD) { i = g.tm; place(g.lastx, g.lasty, g.lastz, g.face); act(A_DEAD); g.tm = i; return; }      // hurt for the last time over an abyss: he lies where he last stood, once and for all
    g.hp -= 1; sfx(S_HURT); int h = g.hp; if (h <= 0) { i = g.face; place(g.lastx, g.lasty, g.lastz, i); g.hp = 0; act(A_DEAD); g.enter = -12; music(M_NONE); sfx(S_MEOW); return; } i = g.face; place(g.lastx, g.lasty + U(.1), g.lastz, i); g.hp = h; g.inv = 90; g.enter = -12;
}
// the green goo of the king's hall is no water: nobody swims in it. It stings, and he is back on firm ground
static void goo(void) { sfx(S_SPLASH); spark(P_DROP, g.x, W->water, g.z, 10, 0); if (g.lasty < W->water) g.lastx = W->sx, g.lasty = W->sy, g.lastz = W->sz; lost(); }
static int stickm = 4096; static int stick(int *h) {                       // where the pad points in the world
#ifdef PAD
    if (padx | pady) { *h = wrap(g.cy + 16384 - at2(padx, pady)); stickm = CL(hyp(padx, pady), 1100, 4096); return 1; }      // a stick: any direction, any speed
    stickm = 4096;
#endif
    int x = !!(keys & K_RIGHT) - !!(keys & K_LEFT), z = !!(keys & K_UP) - !!(keys & K_DOWN); if (!x && !z) return 0;
    *h = wrap(g.cy + 16384 - at2(x, z)); return 1;
}
static void jump(int k) {
    static const short VY[] = { 0, 1294, 1590, 2125, 1930, 960, 1930, 1880, 2600, 1420 }; int up = MIN_(ABS_(g.spd), RUN) / 4; g.vy = VY[k] + (k == J_1 || k == J_2 || k == J_3 ? up : 0); g.kind = k; g.jumpb = 0;
    if (k == J_LONG) g.spd = MIN_(1480, g.spd * 3 / 2); if (k == J_BACK) g.spd = -330; if (k == J_SIDE) g.spd = 300; g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd);
    if (g.rideo >= 0) for (Bx *b = bx; b < bx + nbx; b++) if (b->o == g.rideo) g.vx += b->dx, g.vz += b->dz, g.vy += MAX_(0, b->dy);
    g.ground = 0; g.rideo = -1; act(A_AIR); g.wallt = 0; g.crouch = 0; sfx(k == J_3 || k == J_BACK || k == J_SIDE || k == J_ROLL ? S_FLIP : k == J_KICK ? S_WALL : S_JUMP); static unsigned char mew; if (k == J_3 && !(mew++ & 3)) sfx(S_MEOW); spark(P_DUST, g.x, g.y + U(.1), g.z, 3, 0);
}
static void smash(int r);
static void land(void) {
    g.ground = 1; g.landt = 0; int h, s = stick(&h), was = g.act; g.spd = mq(g.vx, sn(g.face)) + mq(g.vz, cs(g.face)); g.vy = 0; g.combo = g.act == A_AIR ? g.kind : 0; act(A_STAND); (void)s; if (g.spd < 0) g.spd = 0; if (was == A_HURT) g.spd = 0; spark(P_DUST, g.x, g.y + U(.1), g.z, 2, 0);
    if (was == A_DIVE) act(A_BELLY); if (g.mega) smash(U(3)), g.shake = 6; else sfx(S_COUNT);
}
static int over(int x, int z, int y) { int o, f = floor_at(x, y, z, 0), b = boxfloor(x, y, z, &o); return MAX_(f, b); }
static int movesub(int dx, int dz) {                                       // one part of a step on the ground; 0: stopped
    int x = g.x + dx, z = g.z + dz, y = g.y; allwalls(&x, y, &z, R_, TALL);
    const Poly *p; int o = -1, f = floor_at(x, y + U(.45), z, &p), b = boxfloor(x, y + U(.45), z, &o); if (b > f) f = b, p = 0; else o = -1;
    if (f <= NOFLOOR) { if (W->low > U(-40)) { g.x = x; g.z = z; g.ground = 0; } return 0; }
    if (ceil_at(x, f + U(.5), z) < f + TALL) return 0;
    if (p && p->n[1] < 2500 && !(p->fl & SLIDE) && f > g.y + 60 && p != g.fl) return 0;
    g.x = x; g.z = z; if (f < y - U(.55)) { g.ground = 0; g.rideo = -1; return 1; }
    g.y = f; g.fl = p; g.rideo = o; g.floory = f; return 1;
}
static void onground(void) {
    int jb = KD_ & K_B || g.jumpb, h, s = stick(&h), max = mq(keys & K_R ? 225 : RUN + (g.mega ? 200 : 0), stickm); g.landt++; 
    if (g.rideo >= 0) for (Bx *b = bx; b < bx + nbx; b++) if (b->o == g.rideo) { g.x += b->dx; g.z += b->dz; g.y = b->y1; }
    g.crouch = !!(keys & K_R);
    if (g.fl && (g.fl->fl & SLIDE || g.fl->n[1] < 2500) && g.act != A_BELLY) { act(A_BELLY); g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd); }
    if (g.act == A_BELLY) {
        int nx = 0, nz = 0, sl = g.fl && (g.fl->fl & SLIDE || g.fl->n[1] < 2500); if (g.fl) nx = g.fl->n[0], nz = g.fl->n[2];
        if (sl) {      // the slope pulls; left and right bend the way he goes, up lies flat and fast, down digs the claws in
            int v = hyp(g.vx, g.vz), a = v > 60 ? at2(g.vx, g.vz) : g.face, d = s ? wrap(h - a) : 0, side = s ? mq(sn(d), 4096) : 0, fwd = s ? cs(d) : 0; if (nx || nz) { int dn = at2(nx, nz); if (v < 60) a = dn; a = turn(a, dn, 90); }
            a = wrap(a + side * 330 / 4096); v += (nx * sn(a) / 4096 + nz * cs(a) / 4096) * G_ / 4096; v = mq(v, 4058 + (fwd > 2000 ? 14 : fwd < -2000 ? -90 : 0)); v = CL(v, 0, 2750); g.vx = mq(sn(a), v); g.vz = mq(cs(a), v); g.lean += (side / 5 - g.lean) / 4;
            if (v > 700) { int q = g.tick & 1 ? 8192 : -8192; spark(P_DUST, g.x + sn(g.face + q) / 3 - sn(g.face) / 2, g.y + U(.05), g.z + cs(g.face + q) / 3 - cs(g.face) / 2, 1, 0); if (ABS_(side) > 1500 && g.tick & 1) spark(P_DROP, g.x - mq(cs(a), side) / 3, g.y + U(.1), g.z + mq(sn(a), side) / 3, 1, 0); } if (v > 1700 && !(g.tick % 5)) spark(P_STAR, g.x - sn(a) / 2, g.y + U(.2), g.z - cs(a) / 2, 1, 1); if (!(g.tick % 9) && v > 500) sfx(S_WALL);
        } else { if (s) g.vx += mq(sn(h), 12), g.vz += mq(cs(h), 12); g.vx = mq(g.vx, 3820); g.vz = mq(g.vz, 3820); g.lean = g.lean * 3 / 4; }
        int v = hyp(g.vx, g.vz); if (v > 120) g.face = turn(g.face, at2(g.vx, g.vz), 1500); g.spd = v; if (!sl && !(g.tick & 3) && v > 300) spark(P_DUST, g.x, g.y, g.z, 1, 0);
        if (!sl && (jb || KD_ & K_A)) { g.spd = CL(v, 300, RUN); if (s) g.face = h; jump(J_ROLL); return; }      // out of the dive, over the shoulder and up
        if (!sl && v < 140) { act(A_STAND); g.spd = 0; }
        else if (sl && jb) { g.spd = v; int a = g.vx, b = g.vz; jump(J_1); g.vx = a; g.vz = b; g.vy = 1100; return; }
    } else {
        if (g.act == A_POUNDL) { g.spd = 0; if (g.tm < 9 && jb) { jump(J_SIDE); g.spd = 0; g.vx = g.vz = 0; g.vy = 2150; g.kind = J_3; return; } if (g.tm > 9) act(A_STAND); }
        else {
            if (g.skid) { g.skid--; g.spd = MAX_(0, g.spd - 120); if (!g.spd) { g.skid = 0; g.face = wrap(g.face + 16384); } }
            else if (s) {
                int d = wrap(h - g.face); if (ABS_(d) > 12000 && g.spd > 650) { g.skid = 12; sfx(S_SWIPE); }
                else { g.face = turn(g.face, h, g.spd < 300 ? 6000 : 2900); int q = ABS_(d) > 9000 ? max / 3 : max; if (g.spd < q) g.spd += g.spd < 300 ? 90 : 48; else g.spd -= 60; if (g.spd > max && g.spd < max + 60) g.spd = max; }
            } else g.spd = MAX_(0, g.spd - 90);
            if (g.swipe) { g.swipe--; if (g.swipe > 7) g.spd = CL(g.spd, 420, 620); }
        }
        g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd); g.act = g.act == A_POUNDL ? A_POUNDL : g.crouch ? A_CROUCH : A_STAND;
        if (jb && g.act != A_POUNDL) {
            if (g.skid) { g.face = wrap(g.face + 16384); g.skid = 0; jump(J_SIDE); } else if (g.crouch) jump(g.spd > 450 ? J_LONG : J_BACK);
            else jump(g.landt < 10 && (g.combo == J_1 || g.combo == J_ROLL) ? J_2 : g.landt < 10 && g.combo == J_2 && g.spd > 250 ? J_3 : J_1);
            return;
        }
        if (KD_ & K_A && g.swipe < 5 && g.act != A_POUNDL) { if (prey(U(2.6))) g.spd = MAX_(g.spd, 520); else if (g.spd > 800 && !g.crouch) { g.vy = 700; g.spd = 1350; g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd); g.ground = 0; act(A_DIVE); sfx(S_POUNCE); return; } g.swn = g.tick - g.swt < 24 ? (g.swn + 1) % 3 : 0; g.swt = g.tick; g.swipe = 14; sfx(g.swn == 2 ? S_FLIP : S_SWIPE); }
    }
    for (int i = 0; i < 4 && g.ground; i++) movesub(g.vx / 4, g.vz / 4);
    if (g.ground && g.fl && g.fl->fl & HURT) { int a = g.face; hurt(g.x + sn(a), g.z + cs(a), 1); }
    if (!g.ground) { g.kind = J_FALL; if (g.act != A_HURT) act(A_AIR); g.vy = 0; g.combo = 0; }
    else if (g.act != A_BELLY || !g.fl || !(g.fl->fl & SLIDE)) if (g.fl && g.fl->n[1] > 3300 && !(g.fl->fl & HURT) && g.rideo < 0 && ++g.safet > 20) { g.safet = 0; g.lastx = g.x; g.lasty = g.y; g.lastz = g.z; }
    if (crs == 7 && g.y < W->water - U(.5)) { goo(); return; }
    if (g.y < W->water - U(.75)) { act(A_SWIM); g.under = 0; g.ground = 0; sfx(S_SPLASH); spark(P_DROP, g.x, W->water, g.z, 8, 0); }
}
static int canhang(int x, int z, int y, int nx, int nz) {                  // a ledge in front, hands' height
    int X = x - mq(nx, U(.75)), Z = z - mq(nz, U(.75)), f = over(X, Z, y + U(1.5)); if (f < y + U(.75) || f > y + U(1.5)) return NOFLOOR; if (ceil_at(X, f + U(.3), Z) < f + TALL) return NOFLOOR; return f;
}
// something to hold on to at this height, a little to one side (-1, 0, 1) of the cat: the wall itself, or another that lies nearly flush with it
static int grip(int x, int y, int z, int nx, int nz, int side) {
    x += mq(nz, side * U(.36)); z -= mq(nx, side * U(.36)); int c = cell(x, z); if (c < 0) return 0;
    for (int i = GI[c]; i < GI[c + 1]; i++) { const Poly *p = P + GL[i]; if (!p->kind) continue; if (p->kind > 1) break; if (!(p->fl & CLIMB) || y < p->y0 << 5 || y > p->y1 << 5 || mq(p->n[0], nx) + mq(p->n[2], nz) < 3600) continue;
        int d = mq(p->n[0], x) + mq(p->n[1], y) + mq(p->n[2], z) - p->c, k = ABS_(p->n[0]) > ABS_(p->n[2]) ? 2 : 0; if (d > -U(.4) && d < R_ + U(.4) && inside(p, (k ? z : x) >> 4, y >> 4, k, 1)) return 1; }
    return 0;
}
static int ledge(int x, int z, int side) { return canhang(x + mq(g.wn[2], side * U(.36)), z - mq(g.wn[0], side * U(.36)), g.y, g.wn[0], g.wn[2]) > NOFLOOR; }
static void centre(void) {                                                 // caught at the very edge: he shuffles in until both paws hold
    for (int i = 0; i < 5; i++) { int a = g.act == A_HANG ? ledge(g.x, g.z, -1) : grip(g.x, g.y + U(.42), g.z, g.wn[0], g.wn[2], -1), b = g.act == A_HANG ? ledge(g.x, g.z, 1) : grip(g.x, g.y + U(.42), g.z, g.wn[0], g.wn[2], 1), s = b - a; if (!s) return; g.x += mq(g.wn[2], s * U(.05)); g.z -= mq(g.wn[0], s * U(.05)); }
}
static void inair(void) {
    int h, s = stick(&h), a = g.act; if (KD_ & K_B) g.jumpb = 6;             // pressed a little too early still counts
    if (a == A_POUND0) { g.vx = g.vz = 0; g.vy = 60; if (++g.combo > 9) { act(A_POUND); g.vy = -1650; g.poundy = g.y; } }
    else if (a == A_POUND) g.vy = -1650;
    else {
        int gr = G_; if (a == A_AIR && g.kind == J_LONG) gr = 62; if (g.vy > 0 && !(keys & K_B) && a == A_AIR && (g.kind == J_1 || (g.kind == J_2 && g.tm > 5))) gr *= 3; if (g.vy > 400 && g.kind == J_FALL) gr = G_; g.vy = MAX_(-2300, g.vy - gr);
        if (s && a != A_HURT && a != A_DEAD) { int k = a == A_DIVE ? 14 : g.kind == J_LONG ? 24 : g.kind == J_KICK && g.tm < 8 ? 10 : 50; g.vx += mq(sn(h), k); g.vz += mq(cs(h), k); int v = hyp(g.vx, g.vz), m = a == A_DIVE || g.kind == J_LONG ? 1480 : RUN + 40; if (v > m) g.vx = g.vx * (m >> 2) / (v >> 2), g.vz = g.vz * (m >> 2) / (v >> 2); if (a == A_AIR && g.kind != J_BACK && g.kind != J_LONG && g.kind != J_KICK) g.face = turn(g.face, h, 900); }
        else if (a == A_AIR && !s) g.vx = mq(g.vx, 4030), g.vz = mq(g.vz, 4030);
        if (a == A_AIR || a == A_WALL) { if (KD_ & K_A && g.kind != J_LONG && a == A_AIR) { if (s) g.face = h; prey(U(4)); g.spd = 1300; g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd); g.vy = MAX_(g.vy, 620); act(A_DIVE); sfx(S_POUNCE); return; }
            if (KD_ & K_R && a == A_AIR && g.tm > 2) { act(A_POUND0); g.combo = 0; sfx(S_SWIPE); return; } }
        if (a == A_HURT && g.tm > 40) { act(A_AIR); g.kind = J_FALL; }
    }
    int hw = 0, wx = 0, wz = 0, nn = 0; const Poly *wp = 0; int wasy = g.y; g.wallt = MAX_(0, g.wallt - 1);
    for (int i = 0; i < 4; i++) {
        int x = g.x + g.vx / 4, z = g.z + g.vz / 4, y = g.y + g.vy / 4; hitpole = -1;
        if (allwalls(&x, y, &z, R_, TALL)) { hw++; wx = hitn[0]; wz = hitn[2]; wp = hitw; nn = ABS_(hitn[1]) < 1200; }
        int pole = hitpole;
        if (pole >= 0 && a == A_AIR && g.tm > 5 && s) { const Cyl *c = CY + pole; g.pole = pole; g.x = x; g.z = z; g.y = CL(y, c->y0, c->y1 - U(.5)); g.vx = g.vy = g.vz = 0; g.face = at2(c->x - x, c->z - z); act(A_POLE); sfx(S_WALL); return; }
        const Poly *p; int o = -1, f = floor_at(x, g.y + U(.3), z, &p), b = boxfloor(x, g.y + U(.3), z, &o); if (b > f) f = b, p = 0; else o = -1; g.floory = f;
        if (g.vy > 0) { int c = ceil_at(x, g.y + U(.6), z); if (y + TALL > c) { y = c - TALL; g.vy = -60; sfx(S_BUMP); for (Bx *q = bx; q < bx + nbx; q++) if (x > q->x0 && x < q->x1 && z > q->z0 && z < q->z1 && ABS_(q->y0 - c) < 200 && q->o >= 0) ob[q->o].on = 2; } }
        if (y <= f && g.vy <= 0) {
            g.x = x; g.z = z; g.y = f; g.fl = p; g.rideo = o; if (o >= 0 && g.act == A_POUND) ob[o].on = 3;
            if (g.act == A_POUND) { act(A_POUNDL); g.ground = 1; g.landt = 0; g.vx = g.vz = g.vy = g.spd = 0; g.shake = 8; sfx(S_BOOM); spark(P_RING, g.x, g.y + U(.1), g.z, 1, 0); spark(P_DUST, g.x, g.y + U(.1), g.z, 6, 0); smash(U(1.7)); return; }
            if (g.act == A_DEAD) { g.ground = 1; g.vx = g.vz = g.vy = g.spd = 0; return; } land(); return;
        }
        g.x = x; g.y = y; g.z = z;
    }
    if (g.act == A_POUND || g.act == A_POUND0 || g.act == A_DEAD) goto wet;
    if (hw) {
        int into = -(mq(g.vx, wx) + mq(g.vz, wz)); 
        if (wp && wp->fl & CLIMB && a != A_HURT && g.tm > 4 && grip(g.x, g.y + U(.42), g.z, wx, wz, 0)) { g.wn[0] = wx; g.wn[2] = wz; g.wp = wp; act(A_CLIMB); centre(); g.vx = g.vy = g.vz = 0; g.face = at2(-wx, -wz); sfx(S_WALL); return; }
        if (a == A_DIVE && into > 500) { g.vx = wx / 10; g.vz = wz / 10; g.vy = 300; act(A_HURT); sfx(S_BUMP); goto wet; }
        if (nn && a != A_HURT && g.vy < 500 && !(wp && wp->fl & NOGRAB)) { int f = canhang(g.x, g.z, g.y, wx, wz); if (f > NOFLOOR && s && ABS_(wrap(h - at2(-wx, -wz))) < 9000) { g.y = f - U(1.05); g.vx = g.vy = g.vz = 0; g.wn[0] = wx; g.wn[2] = wz; g.floory = f; g.face = at2(-wx, -wz); act(A_HANG); centre(); sfx(S_WALL); return; } }
        if (nn && (a == A_AIR || a == A_WALL)) { g.wallt = 6; g.wn[0] = wx; g.wn[2] = wz; if (a == A_AIR && g.vy < -100 && s && ABS_(wrap(h - at2(-wx, -wz))) < 6000 && !(wp && wp->fl & NOGRAB)) { act(A_WALL); g.face = at2(-wx, -wz); } }
        if (into > 0) { g.vx += mq(wx, into); g.vz += mq(wz, into); }
    } else if (a == A_WALL && g.tm > 3) { act(A_AIR); g.kind = J_FALL; }
    if (g.act == A_WALL) { if (g.vy < -330) g.vy = -330; g.vx -= g.wn[0] / 60; g.vz -= g.wn[2] / 60; if (!s) { act(A_AIR); g.kind = J_FALL; } if (!(g.tick & 3)) spark(P_DUST, g.x, g.y + U(.5), g.z, 1, 0); }
    if (g.wallt && KD_ & K_B && (g.act == A_AIR || g.act == A_WALL)) { g.face = at2(g.wn[0], g.wn[2]); g.spd = 760; jump(J_KICK); }
wet:
    if (crs == 7 && g.y < W->water - U(.5) && g.act != A_DEAD) { goo(); return; }
    if (g.y < W->water - U(.6) && g.act != A_DEAD) { sfx(S_SPLASH); spark(P_DROP, g.x, W->water, g.z, 10, 0); g.under = g.act == A_DIVE || g.act == A_POUND ? 16 : g.vy < -1100 ? 6 : 0; int plunge = g.under > 8; act(A_SWIM); g.vy = plunge ? -560 : g.vy / 3; if (plunge) g.swipe = 14, g.spd = MIN_(hyp(g.vx, g.vz), 900); g.crouch = 0; }
    (void)wasy; if (g.y < W->low) lost();
}
static void holding(void) {
    int up = !!(keys & K_UP) - !!(keys & K_DOWN), rt = !!(keys & K_RIGHT) - !!(keys & K_LEFT), slip = 0; g.spd = 0;
    if (up || rt || g.tm < 2) g.idle = 0; else if (++g.idle > 70 && g.act != A_HANG && g.act != A_PULL) { slip = MIN_((g.idle - 70) * 6, 200); if (!(g.idle & 7)) spark(P_DUST, g.x, g.y + U(.9), g.z, 1, 0); if (g.idle % 24 == 0) sfx(S_WALL); }      // claws tire: he slides down
    if (g.act == A_POLE) {
        const Cyl *c = CY + g.pole; int a = at2(g.x - c->x, g.z - c->z); if (up > 0 && ceil_at(g.x, g.y + U(.4), g.z) < g.y + U(1.3)) up = 0; g.y += up * (up > 0 ? 300 : 460) - slip; a = wrap(a + rt * 420); g.x = c->x + mq(sn(a), c->r + R_); g.z = c->z + mq(cs(a), c->r + R_); g.face = wrap(a + 16384); g.vy = up * 300; g.vx = rt;
        int wx = g.x, wz = g.z, f; if (rt && walls(&wx, g.y + U(.42), &wz, R_ - U(.04)) && (ABS_(wx - g.x) > U(.03) || ABS_(wz - g.z) > U(.03))) { a = wrap(a - rt * 420); g.x = c->x + mq(sn(a), c->r + R_); g.z = c->z + mq(cs(a), c->r + R_); g.face = wrap(a + 16384); }      // something stands beside the trunk: not through it
        f = floor_at(g.x, g.y + U(.9), g.z, 0); if (f > g.y) { g.y = f; if (up < 0 || slip) { act(A_AIR); g.kind = J_FALL; g.vy = 0; return; } }      // the ground may lie higher than the foot of the trunk: his feet stay on top of it
        if (g.y < c->y0) { g.y = c->y0; g.x += sn(a) / 40; g.z += cs(a) / 40; act(A_AIR); g.kind = J_FALL; g.vy = 0; } if (g.y > c->y1 - U(.4)) { g.y = c->y1 - U(.4); g.vy = 0; }
        if (KD_ & K_B) { if (g.y >= c->y1 - U(.6)) { g.face = wrap(a); g.spd = 500; jump(J_BACK); g.vx = g.vz = 0; g.vy = 2100; } else { g.face = wrap(a); g.spd = 760; jump(J_KICK); } } else if (KD_ & K_R) { act(A_AIR); g.kind = J_FALL; g.vy = 0; g.vx = mq(sn(a), 300); g.vz = mq(cs(a), 300); }
    } else if (g.act == A_CLIMB) {
        if (rt && !grip(g.x + mq(g.wn[2], rt * 260), g.y + U(.42), g.z - mq(g.wn[0], rt * 260), g.wn[0], g.wn[2], rt)) rt = 0;                                      // never past the edge
        if (up > 0 && !grip(g.x, g.y + U(1.0), g.z, g.wn[0], g.wn[2], 0) && canhang(g.x, g.z, g.y - U(.4), g.wn[0], g.wn[2]) <= NOFLOOR && canhang(g.x, g.z, g.y, g.wn[0], g.wn[2]) <= NOFLOOR) up = 0;      // nor above the top, unless he can pull himself up there
        if ((up < 0 || slip) && !grip(g.x, g.y - U(.05), g.z, g.wn[0], g.wn[2], 0) && floor_at(g.x, g.y + U(.3), g.z, 0) < g.y - U(.7)) { act(A_AIR); g.kind = J_FALL; g.tm = -8; g.vx = g.wn[0] / 14; g.vz = g.wn[2] / 14; g.vy = 0; return; }      // nothing left below: he lets go
        int x = g.x + mq(g.wn[2], rt * 260), z = g.z - mq(g.wn[0], rt * 260), y = g.y + up * (up > 0 ? 300 : 460) - slip, n; g.vy = up * 300; g.vx = rt; hitw = 0; x -= g.wn[0] / 8; z -= g.wn[2] / 8;
        n = walls(&x, y + U(.42), &z, R_); if (n && hitw && hitw->fl & CLIMB) { g.wn[0] = hitn[0]; g.wn[2] = hitn[2]; int f = floor_at(x, y + U(.7), z, 0); if ((up < 0 || slip) && y <= f) { g.x = x; g.z = z; g.y = f; act(A_AIR); g.kind = J_FALL; return; } if (f > y) y = f; if (ceil_at(x, y + U(.5), z) > y + TALL) { g.x = x; g.y = y; g.z = z; } g.face = at2(-g.wn[0], -g.wn[2]); }
        else if (up > 0) { int f = canhang(g.x, g.z, g.y - U(.4), g.wn[0], g.wn[2]); if (f > NOFLOOR) { g.floory = f; act(A_PULL); return; } }
        if (KD_ & K_B) { g.face = at2(g.wn[0], g.wn[2]); g.spd = 760; jump(J_KICK); } else if (KD_ & K_R) { act(A_AIR); g.kind = J_FALL; g.vx = g.wn[0] / 12; g.vz = g.wn[2] / 12; g.vy = 0; }
    } else if (g.act == A_HANG) {
        int h, s = stick(&h), d = s ? wrap(h - g.face) : 0; g.vx = 0; if (g.tm > 4) { if (KD_ & K_B || (s && ABS_(d) < 5000 && g.tm > 8)) { act(A_PULL); return; } if ((s && ABS_(d) > 11000) || KD_ & K_R) { act(A_AIR); g.kind = J_FALL; g.vx = g.wn[0] / 14; g.vz = g.wn[2] / 14; g.vy = 0; g.tm = -6; }
            else if (s) { int k = d > 0 ? 200 : -200, x = g.x + mq(cs(g.face), k), z = g.z - mq(sn(g.face), k); if (canhang(x, z, g.y, g.wn[0], g.wn[2]) == g.floory && ledge(x, z, k > 0 ? -1 : 1) + 0 && ledge(x, z, k > 0 ? 1 : -1)) g.x = x, g.z = z, g.vx = k > 0 ? -1 : 1; } }
    } else {                                                               // pulling up
        int t = g.tm, X = -mq(g.wn[0], U(.95)), Z = -mq(g.wn[2], U(.95)); if (t < 7) g.y += (g.floory - g.y) / (7 - t); else if (t < 12) g.x += X / 5, g.z += Z / 5; else { g.y = g.floory; g.kind = J_FALL; act(A_AIR); g.vy = -100; }
    }
    if (g.act == A_AIR && g.ground) g.ground = 0;
}
static void talk(int n);
static void leap(int top) { g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd); act(A_AIR); g.vy = 1640; g.kind = J_SPRING; g.y = top + U(.2); g.under = 0; g.swipe = 0; sfx(S_SPLASH); spark(P_DROP, g.x, W->water, g.z, 10, 0); }
static void swim(void) {                                                   // A: dive, or a strong stroke; R: sink; B: up, and out with a leap
    int h, s = stick(&h), top = W->water - U(.72), deep = g.y < top - U(.5); g.ground = 0; if (g.under) g.under--; if (g.tm < 170) talk(101);
    if (s) { g.face = turn(g.face, h, 1500); g.spd = MIN_(g.spd + 24, 600 + (g.swipe ? 300 : 0)); } else g.spd = MAX_(0, g.spd - 14);
    if (g.swipe) g.swipe--; if (g.spd > 640) g.spd -= 16;
    if (KD_ & K_A && g.swipe < 6) { g.swipe = 16; g.spd = 900; if (!deep) { g.under = 16; g.vy = -600; sfx(S_SPLASH); spark(P_DROP, g.x, W->water, g.z, 8, 0); } else { if (!(keys & K_B)) g.vy -= 260; sfx(S_SWIPE); spark(P_BUB, g.x, g.y + U(.6), g.z, 3, 0); } }
    if (KD_ & K_B && !deep) { leap(top); return; }
    if (keys & K_R) g.vy -= 45, g.under = MAX_(g.under, 3); else if (keys & K_B) { if (KD_ & K_B) g.vy = MAX_(g.vy, 420), sfx(S_JUMP); g.vy += 70; g.under = 0; } else if (deep && !g.under) g.vy += 3;      // left alone he hangs in the water, and rises very slowly
    g.vy = CL(g.vy, -600, 800); if (!g.under || keys & K_R) g.vy = mq(g.vy, 3800); g.vx = mq(sn(g.face), g.spd); g.vz = mq(cs(g.face), g.spd);
    int x = g.x + g.vx, z = g.z + g.vz, y = g.y + g.vy; if (y > top && keys & K_B && g.vy > 330) { leap(top); return; }
    if (!deep && !g.under && g.vy < 200) y = g.y + (top + (sn(g.tick * 500) >> 5) - g.y) / 5, g.vy = 0; if (y > top && g.vy > 0) y = top, g.vy = 0;
    allwalls(&x, y, &z, R_, TALL); int o = -1, f = floor_at(x, g.y + U(.5), z, 0), b = boxfloor(x, g.y + U(.5), z, &o); f = MAX_(f, b); int c = ceil_at(x, g.y + U(.5), z); if (y + TALL > c) y = c - TALL, g.vy = 0;
    if (y < f) { y = f; g.vy = MAX_(0, g.vy); if (f > W->water - U(.62)) { g.x = x; g.z = z; g.y = y; act(A_STAND); g.ground = 1; g.under = 0; g.floory = f; return; } }
    g.x = x; g.y = y; g.z = z; g.floory = f; if (g.y < W->low) lost(); if (!(g.tick & 15) && g.spd > 200 && !deep) spark(P_DROP, g.x, W->water, g.z, 1, 0); if (deep && !(g.tick % 11)) spark(P_BUB, g.x, g.y + U(.9), g.z, 1, 0);
}
// ------------------------------------------------------------------ things
static Obj *newobj(int t, int x, int y, int z) { for (Obj *o = ob; o < ob + NO; o++) if (!o->t) { memset(o, 0, sizeof *o); o->t = t; o->x = o->hx = x; o->y = o->hy = y; o->z = o->hz = z; if (o - ob >= nob) nob = o - ob + 1; return o; } return 0; }
static void fishy(int n) { int was = g.fish; g.fish += n; if (was < 50 && g.fish >= 50) for (Obj *o = ob; o < ob + nob; o++) if (o->t == O_GOLD && o->b == 5 && !o->on) { o->on = 1; o->x = g.x + sn(g.face) * 3; o->z = g.z + cs(g.face) * 3; o->y = g.y + U(1.6);
        o->x = g.x; o->z = g.z; for (int i = 0; i < 8; i++) { int x = o->x + sn(g.face) * 3 / 8, z = o->z + cs(g.face) * 3 / 8; walls(&x, g.y + U(.7), &z, U(.6)); o->x = x; o->z = z; } o->y = MAX_(o->y, floor_at(o->x, g.y + U(2), o->z, 0) + U(1.1));      // never inside a wall
        sfx(S_POWER); spark(P_STAR, o->x, o->y, o->z, 8, 0); } }
static void appear(int kind, int x, int y, int z) { for (Obj *o = ob; o < ob + nob; o++) if (o->t == O_GOLD && o->b == kind && !o->on) { o->on = 1; if (x != NOFLOOR) o->x = x, o->y = y, o->z = z; o->tm = 0; sfx(S_POWER); spark(P_STAR, o->x, o->y, o->z, 10, 0); return; } }
static void pop(Obj *o) {      // out of a box towards the cat; from a beaten one to the side, or to the cat, never into the one who lies there
    int n = MAX_(1, o->a), in = o->t == O_USED, ko = o->t == O_USED + 100; for (int i = 0; i < n; i++) { Obj *f = newobj(O_POP, o->x, o->y + (in ? U(1.35) : U(.6)), o->z); if (f) { int a = n > 1 ? i * 32768 / n : in ? at2(g.x - o->x, g.z - o->z) + (rnd() & 4095) - 2048 : ko ? o->st ? at2(g.x - o->x, g.z - o->z) : wrap(o->yaw + 8192) : 0, v = n > 1 || in ? 280 : ko ? 230 : 0; f->vy = 1100; f->a = mq(sn(a), v); f->b = mq(cs(a), v); } } }
// a body that was hit: flies off, but not into walls, and lies on the ground
static void fallen(Obj *o) {
    if (o->tm++ == 0) o->d = at2(o->x - g.x, o->z - g.z); int x = o->x, z = o->z; if (o->st && o->tm < 17) x += mq(sn(o->d), 330 - o->tm * 10), z += mq(cs(o->d), 330 - o->tm * 10); walls(&x, o->y + U(.4), &z, U(.45)); int f = floor_at(x, o->y + U(.6), z, 0); if (f > NOFLOOR) o->x = x, o->z = z; else f = floor_at(o->x, o->y + U(.6), o->z, 0);
    o->vy -= G_; o->y += o->vy; if (f > NOFLOOR && o->y <= f) { o->y = f; if (o->vy < -600) spark(P_DUST, o->x, f + U(.1), o->z, 3, 0); o->vy = o->vy < -600 ? -o->vy / 3 : 0; } if (o->tm > KO_END) { spark(P_DUST, o->x, o->y + U(.25), o->z, 5, 0); spark(P_STAR, o->x, o->y + U(.4), o->z, 6, 0); o->t = O_NONE; }
}
static void bounce(Obj *o) {
    o->tm++; o->vy -= G_; int x = o->x + o->a, z = o->z + o->b, X = x, Z = z; walls(&x, o->y, &z, U(.5)); if (x != X || z != Z) o->a = -o->a / 2, o->b = -o->b / 2; int f = floor_at(x, o->y + U(.6), z, 0), q, b = boxfloor(x, o->y + U(.6), z, &q); f = MAX_(f, b); for (int i = 0; i < 4; i++) { int h = floor_at(x + sn(i * 8192) / 2, o->y + U(.6), z + cs(i * 8192) / 2, 0) - U(.25); f = MAX_(f, h); }
    o->x = x; o->z = z; o->y += o->vy; if (o->y < f + U(.42) && o->vy < 0) o->y = f + U(.42), o->vy = -o->vy / 2, o->a /= 2, o->b /= 2;
}
static void treat(int t, int x, int y, int z) { Obj *o = newobj(t, x, y, z); if (!o) return; o->on = 1; o->vy = 1150; o->yaw = at2(g.x - x, g.z - z) + 6000; o->a = 0; }
static void roll(Obj *o) {
    o->tm++; int v = o->on == 1 ? (o->tm > 5 ? 330 : 0) : 270, x = o->x + mq(sn(o->yaw), v), z = o->z + mq(cs(o->yaw), v), f;
    if (o->on == 2) o->yaw = wrap(o->yaw + 420); int X = x, Z = z; walls(&x, o->y + U(.4), &z, U(.35)); if (x != X || z != Z) o->yaw = wrap(o->yaw + 5000);
    f = floor_at(x, o->y + U(.5), z, 0); int b, q = boxfloor(x, o->y + U(.5), z, &b); f = MAX_(f, q); if (o->on == 2 && f < o->y - U(.6)) { o->yaw = wrap(o->yaw + 9000); return; }      // turns round at an edge
    o->x = x; o->z = z; if (o->on == 1) { o->vy -= G_; o->y += o->vy; if (o->vy < 0 && o->y <= f) { o->y = f; if (o->vy < -700) o->vy = -o->vy / 3; else o->vy = 0, o->on = 2; } if (o->y < W->low) o->t = O_NONE; } else o->y = f;
    if (o->on == 2 && !(o->tm % 12)) spark(P_STAR, o->x, o->y + U(.5), o->z, 1, 0);
}
static void breakit(Obj *o) { sfx(S_CRACK); spark(P_SHARD, o->x, o->y + U(.5), o->z, 8, 0); g.shake = 4; if (o->b == 1) appear(1, o->x, o->y + U(1.2), o->z); else if (o->b == 2) treat(O_MILK, o->x, o->y, o->z); else if (o->b == 3) treat(O_TUNA, o->x, o->y, o->z); else pop(o); o->t = O_NONE; }
static void beat(Obj *o, int how) {
    if (o->t == O_BIG) { if (o->st > 7) return; o->hp--; o->st = 9; o->tm = 0; sfx(S_ROAR); g.shake = 8; spark(P_STAR, o->x, o->y + U(2), o->z, 8, 0); if (!o->hp) { o->st = 8; music(M_NONE); } return; }
    o->was = o->t; o->t = O_USED + 100; o->tm = 0; o->vy = how ? 1300 : 300; o->st = how; sfx(S_HIT); spark(P_STAR, o->x, o->y + U(.6), o->z, 4, 0); o->a = 1; pop(o);
}
void beat_(Obj *o, int how) { beat(o, how); }
static void smash(int r) { for (Obj *o = ob; o < ob + nob; o++) { if (ABS_(o->x - g.x) > r + U(2) || ABS_(o->z - g.z) > r + U(2) || ABS_(o->y - g.y) > U(2)) continue; int d = hyp(o->x - g.x, o->z - g.z); if (foe(o->t) && d < r) beat(o, 1); else if (o->t == O_CRATE && d < r) breakit(o); } }
static void addbx(int x, int y, int z, int w, int h, int d, int o) { if (nbx < 32) bx[nbx++] = (Bx){ x - w, y, z - d, x + w, y + h, z + d, 0, 0, 0, o }; }
static void king(Obj *o); static void cheese(Obj *o, int d, int dy);
static void foes(Obj *o, int d2) {
    static const short SP[] = { 170, 300, 150, 0, 190, 140, 120, 0, 200 }; int k = o->t - O_MOUSE, sp = SP[k], dx = g.x - o->x, dz = g.z - o->z, near = d2 < U(7) && ABS_(g.y - o->y) < U(3), a = o->yaw, vx = 0, vz = 0; o->tm++;
    if (o->t == O_CROW || o->t == O_BAT) {                                  // circles, then swoops
        if (!o->st) { int q = o->tm * 220; vx = o->hx + sn(q) * 3 - o->x; vz = o->hz + cs(q) * 3 - o->z; vx = CL(vx, -330, 330); vz = CL(vz, -330, 330); o->yaw = turn(o->yaw, at2(vx, vz), 1200); o->x += vx; o->z += vz; o->y += (o->hy + sn(o->tm * 500) / 3 - o->y) / 8; if (near && o->tm > 90) o->st = 1, o->tm = 0, sfx(S_THROW); }
        else { a = at2(dx, dz); if (o->tm < 40) { o->yaw = turn(o->yaw, a, 900); o->y += (g.y + U(.7) - o->y) / 12; } else o->y += 120; o->x += mq(sn(o->yaw), sp + 140); o->z += mq(cs(o->yaw), sp + 140); if (o->tm > 75) o->st = 0, o->tm = 0; }
        return;
    }
    if (o->t == O_SPIDER) { int f = floor_at(o->hx, o->hy, o->hz, 0), len = f > NOFLOOR ? MAX_(U(1), o->hy - f - U(.55)) : U(3), y; near = d2 < U(7) && g.y < o->hy + U(1) && g.y > o->hy - len - U(2); y = o->hy - MIN_(o->st * 260, len); o->st = near ? MIN_(o->st + 1, 90) : MAX_(0, MIN_(o->st, len / 260) - 1); o->y += (y - o->y) / 6; return; }
    if (o->t == O_PUFFER) { int q = o->tm * 120; o->x = o->hx + sn(q) * MAX_(2, o->a); o->z = o->hz + cs(q) * MAX_(2, o->a); o->yaw = wrap(q + 8192); o->y = o->hy + (sn(o->tm * 300) >> 3); return; }
    if (o->t == O_FROG) { if (!o->st) { o->yaw = turn(o->yaw, near ? at2(dx, dz) : at2(o->hx - o->x, o->hz - o->z), 700); if (o->tm > 45) o->st = 1, o->tm = 0, o->vy = 1250; } else { o->vy -= G_; vx = mq(sn(o->yaw), 260); vz = mq(cs(o->yaw), 260); } }
    else if (o->t == O_ROBO) { if (o->tm > 110) o->tm = 0, o->yaw = wrap(o->yaw + 16384); vx = mq(sn(o->yaw), sp); vz = mq(cs(o->yaw), sp); }
    else if (o->t == O_CRAB) { int q = o->tm % 120 < 60 ? 1 : -1; vx = mq(cs(o->yaw), sp * q); vz = -mq(sn(o->yaw), sp * q); }
    else if (near) { if (!o->st) { o->st = 1; o->vy = 600; sfx(o->t == O_DOG ? S_ROAR : S_COUNT); } o->yaw = turn(o->yaw, at2(dx, dz), 700); sp = sp * 8 / 4; vx = mq(sn(o->yaw), sp); vz = mq(cs(o->yaw), sp); }
    else { o->st = 0; if (hyp(o->x - o->hx, o->z - o->hz) > U(3.5)) o->yaw = turn(o->yaw, at2(o->hx - o->x, o->hz - o->z), 600); else if (!(o->tm % 50)) o->d = rnd() & 32767; else o->yaw = turn(o->yaw, o->d, 300); vx = mq(sn(o->yaw), sp); vz = mq(cs(o->yaw), sp); }
    int x = o->x + vx, z = o->z + vz; hitw = 0; int w = walls(&x, o->y + U(.4), &z, U(.4)); int f = floor_at(x, o->y + U(.6), z, 0), f0 = floor_at(o->x, o->y + U(.6), o->z, 0);
    if (f > NOFLOOR && f > f0 - U(.8) && (f > W->water - U(.4) || o->t == O_FROG)) o->x = x, o->z = z; else f = f0, w = 1; if (w && o->t == O_ROBO && o->tm > 8) o->tm = 200;
    if (o->t != O_FROG) o->vy -= G_; o->y += o->vy; if (o->y <= f) { o->y = f; o->vy = 0; if (o->t == O_FROG && o->st) o->st = 0, o->tm = 0; }
}
static void talk(int n) { g.msg = n; g.msgt = 2; }
static void hop(int x, int y, int z, int to) { g.hopx = x; g.hopy = y; g.hopz = z; g.spd = g.vx = g.vz = 0; g.ground = 0; act(A_ENTER); g.vy = MAX_(700, (y + U(2.1) - g.y) / 6); g.enter = to + 1; sfx(S_WARP); }
static void win(Obj *o) { goldbits[crs] |= 1 << o->a; g.wong = o->a; g.won = 1; o->t = O_NONE; g.inv = 90; g.vx = g.vz = g.vy = g.spd = 0; g.timer = 0; act(A_WIN);
    g.face = wrap(g.cy);      // he cheers towards the lens, which sees him already: no turning into a tree or a wall
    music(M_CLEAR); sfx(S_GOLD); spark(P_STAR, g.x, g.y + U(1), g.z, 12, 0); }
static void things(void) {
    nbx = 0; int cx = g.x, cz = g.z, busy = dbg_fly || g.act == A_DEAD || g.act == A_WIN || g.act == A_ENTER;
    if (g.msgt) g.msgt--;
    for (int i = 0; i < nob; i++) {
        Obj *o = ob + i; int t = o->t; if (!t) continue; int dx = o->x - cx, dz = o->z - cz, dy = o->y - g.y;
        if (t == O_LIFT) {                                                 // moves for ever, the cat's boxes know how far
            o->tm++; int per = MAX_(2, o->d) * 30, q = o->tm % (per * 2), k = q < per ? q : per * 2 - q; k = (int)((int64_t)k * 4096 / per); k = mq(mq(k, k), 12288 - 2 * k); int x = o->hx + o->a * k, y = o->hy + o->b * k, z = o->hz + o->c * k; if (ABS_(dx) < U(8) && ABS_(dz) < U(8) && nbx < 32) { addbx(x, y - U(.4), z, U(1.5), U(.4), U(1.5), i); bx[nbx - 1].dx = x - o->x; bx[nbx - 1].dy = y - o->y; bx[nbx - 1].dz = z - o->z; } o->x = x; o->y = y; o->z = z; continue; }
        if (ABS_(dx) > U(26) || ABS_(dz) > U(26)) continue; int d = hyp(dx, dz);
        if (t == O_USED + 100) { fallen(o); continue; }
        if (t == O_POP) { bounce(o); if ((o->tm > 12 && d < U(1.3) && ABS_(dy) < U(1.7)) || o->tm > 240) { if (o->tm <= 240) { fishy(1); if (g.hp < 5 && !(g.fish % 5)) g.hp++; sfx(S_FISH); spark(P_STAR, o->x, o->y, o->z, 2, 0); } o->t = O_NONE; } continue; }
        if (t == O_CRATE || t == O_BOX || t == O_USED || t == O_CRUMB) {
            if (d > U(6)) { if (t == O_CRUMB) o->st = 0, o->y = o->hy, o->tm = 0; continue; }
            if (t == O_CRUMB) { if (g.rideo == i && !o->st) o->st = 1, sfx(S_CRACK); if (o->st) o->tm++; if (o->tm > 22) { o->vy -= G_; o->y += o->vy; if (o->tm > 100) o->st = o->tm = 0, o->vy = 0, o->y = o->hy; if (o->tm > 26) continue; } addbx(o->x, o->y - U(.4), o->z, U(1), U(.4), U(1), i); continue; }
            addbx(o->x, o->y, o->z, U(.55), U(1.1), U(.55), i);
            if (t == O_CRATE && ((g.swipe > 3 && d < U(2) && ABS_(dy) < U(1.4)) || o->on == 3 || o->on == 2 || (g.act == A_DIVE && d < U(1.3) && ABS_(dy) < U(1.1)) || (g.mega && d < U(2.4) && ABS_(dy) < U(2)))) breakit(o), nbx--;
            if (t == O_USED && o->tm) o->tm--;
            if (t == O_BOX && o->on >= 2) { o->t = O_USED; o->tm = 8; o->on = 0; spark(P_STAR, o->x, o->y + U(.6), o->z, 5, 0); sfx(S_ITEM); if (o->b == 2) treat(O_MILK, o->x, o->y + U(1.1), o->z); else if (o->b == 3) treat(O_TUNA, o->x, o->y + U(1.1), o->z); else if (o->b == 1) appear(1, o->x, o->y + U(2.3), o->z); else pop(o); } continue;
        }
        int touch = d < U(.95) + (g.mega ? U(.8) : 0) && dy < U(1.5) + (g.mega ? U(1.2) : 0) && dy > -U(.9);
        switch (t) {
            case O_FISH: if (touch && !busy) { o->t = O_NONE; fishy(1); if (g.hp < 5 && !(g.fish % 5)) g.hp++; sfx(S_FISH); spark(P_STAR, o->x, o->y, o->z, 2, 0); } continue;
            case O_BLUE: if (touch && !busy) { o->t = O_NONE; g.blue++; fishy(2); sfx(S_LIFE); spark(P_STAR, o->x, o->y, o->z, 5, 1); if (g.blue == g.nblue) appear(3, NOFLOOR, 0, 0); } continue;
            case O_GOLD: o->tm++; if (o->b == 4) o->on = g.timer > 0; if (!o->on && o->b) continue; if (touch && !busy && o->tm > 8 && g.act != A_POUND0) win(o); continue;
            case O_MILK: case O_TUNA: if (o->on) roll(o); if (touch && !busy && (!o->on || o->tm > 10)) { o->t = O_NONE; if (t == O_MILK) g.hp = 5, sfx(S_POWER); else g.mega = 30 * 12, sfx(S_GROW), music(M_MEGA); spark(P_STAR, o->x, o->y, o->z, 6, 0); } continue;
            case O_SPRING: if (o->tm) o->tm--; if (d < U(.95) && dy > -U(.9) && dy < U(.5) && g.vy <= 0 && !busy) { g.y = o->y + U(.7); g.spd = hyp(g.vx, g.vz) * (g.vx || g.vz ? 1 : 0); jump(J_SPRING); g.vy = o->a ? o->a * 100 : 2700; o->tm = 14; sfx(S_SPRING); } continue;
            case O_SPIKES: if (d < U(.8) && dy > -U(.5) && dy < U(.5)) hurt(o->x, o->z, 1); continue;
            case O_BELL: if (o->tm) o->tm--; if (d < U(1.6) && ABS_(dy) < U(1.6) && !o->tm && !dbg_fly && (g.swipe > 3 || g.act == A_DIVE || g.act == A_AIR || g.act == A_POUNDL)) { o->tm = 40; g.timer = o->a * 30; sfx(S_BELL); spark(P_STAR, o->x, o->y + U(1), o->z, 6, 0); talk(100); } continue;
            case O_SIGN: if (d < U(5)) addbx(o->x, o->y, o->z + 400, U(.75), U(1.45), U(.16), -1); if (d < U(2.2) && ABS_(dy) < U(1.5)) talk(1 + o->a); continue;
            case O_PORTAL: {                                                // a solid box; whoever gets above its rim hops in
                int open = golds_ >= need[o->a], ax = ABS_(dx), az = ABS_(dz); if (d < U(3.6) && ABS_(dy) < U(3)) talk(open ? 40 + o->a : 50 + o->a);
                if (!busy) addbx(o->x, o->y, o->z, U(1.36), U(1.62), U(1), i);
                if (!busy && ax < U(1.75) && az < U(1.4) && dy < -U(.75) && dy > -U(3) && g.vy < 500 && (open || g.rideo == i)) { if (open) hop(o->x, o->y, o->z, o->a); else { jump(J_SPRING); g.vy = 1500; sfx(S_BUMP); } } continue; }
            case O_DOOR: if (d < U(3) && ABS_(dy) < U(2)) talk(o->a ? 102 : 103); if (!busy && g.ground && ABS_(dx) < U(1) && ABS_(dz) < U(.95) && ABS_(dy) < U(1)) { g.hopy = -1; g.spd = g.vx = g.vz = g.vy = 0; act(A_ENTER); g.face = o->a ? 16384 : 0; g.enter = o->a + 1; sfx(S_WARP); } continue;
            case O_GATE: if (!o->a || busy || !g.ground || ABS_(dx) > U(1) || ABS_(dz) > U(.95) || ABS_(dy) > U(1)) continue; g.hopy = -1; g.spd = g.vx = g.vz = g.vy = 0; act(A_ENTER); g.face = o->yaw ? 0 : 16384; g.enter = 64 + o->b; sfx(S_WARP); continue;
            case O_BED: if (d < U(3)) { if (d < U(1.2) && g.ground) { if (g.hp < 5 && !(++o->tm % 20)) g.hp++, sfx(S_POWER), spark(P_STAR, g.x, g.y + U(.8), g.z, 3, 0); talk(104); } } continue;
            case O_TROPHY: continue;
            case O_CHEESE: cheese(o, d, dy); continue;
            case O_KING: king(o); continue;
        }
        int big = t == O_BIG, r = big ? U(2) : U(.95), hh = big ? U(2.4) : t == O_SPIDER || t == O_CROW || t == O_BAT ? U(.7) : U(.8);
        if (big) {                                                         // a big one: jump on its head three times
            o->tm++; int f = floor_at(o->x, o->y + U(1), o->z, 0);
            if (o->st == 8) { if (o->tm % 6 == 3) blast(o->x, o->y + U(1.4), o->z, U(1.2), 2), sfx(o->tm % 12 == 3 ? S_BOOM : S_HIT), g.shake = 4; if (o->tm > 48) { kaboom(o->x, o->y + U(1.5), o->z, U(1.4)); appear(2, o->x, o->y + U(1.6), o->z); o->t = O_NONE; if (g.act != A_DEAD) g.shown = -1; continue; } } else if (o->st == 9) { if (o->tm > 45) o->st = 0, o->tm = 0; } else { int near = d < U(13) && ABS_(dy) < U(2.6), hx = o->hx - o->x, hz = o->hz - o->z, home = !near && hyp(hx, hz) > U(.4); int sp = near ? 210 + (3 - o->hp) * 80 : home ? 200 : 0; if (near && !g.shown) g.shown = 1, music(M_BOSS), sfx(S_ROAR); if (g.shown == 1 && d > U(19)) g.shown = -1; o->yaw = turn(o->yaw, home ? at2(hx, hz) : at2(-dx, -dz), home ? 1500 : 260 + (3 - o->hp) * 60); int side = 0; if (o->a == 7) sp = o->vy || o->y > f + 60 ? sp * 5 / 2 : home ? sp : 0; else if (o->a == 1) sp = o->vy ? sp * 2 : sp * 2 / 3; else if (o->a == 5 && near) side = mq(sn(g.tick * 700), sp), sp = sp * 4 / 5;      /* the frog gets on in leaps, the crow glides at the cat, the crab goes sideways */ int x = o->x + mq(sn(o->yaw), sp) + mq(cs(o->yaw), side), z = o->z + mq(cs(o->yaw), sp) - mq(sn(o->yaw), side); int nf = floor_at(x, o->y + U(1), z, 0); if (hyp(x - o->hx, z - o->hz) < o->d * 4096 && nf > f - U(.6)) o->x = x, o->z = z; if (near && o->tm > HOP(o)) { o->tm = 0; o->vy = 1500; sfx(S_JUMP); } }
            o->vy -= o->a == 1 && o->st < 8 && o->vy < 300 ? G_ * 2 / 5 : G_; o->y += o->vy; if (o->y <= f) { if (o->vy < -600) { g.shake = 8; sfx(S_BOOM); spark(P_DUST, o->x, f, o->z, 5, 0); } o->y = f; o->vy = 0; }
        } else foes(o, d);
        if (big && o->st == 9 && o->tm < 14) { int a = at2(o->x - g.x, o->z - g.z), x = o->x + sn(a) / 16, z = o->z + cs(a) / 16; if (hyp(x - o->hx, z - o->hz) < o->d * 4096 && floor_at(x, o->y + U(1), z, 0) > o->y - U(.6)) o->x = x, o->z = z; }
        if (busy) continue; dx = o->x - g.x; dz = o->z - g.z; dy = o->y - g.y; d = hyp(dx, dz);
        if (g.swipe > 2 && g.swipe < 13 && g.act != A_SWIM && !(big && o->st > 7) && d < (big ? U(3.5) : U(2.4)) && dy < U(1.7) && dy > -hh - U(.4) && (d < U(1.1) || ABS_(wrap(at2(dx, dz) - g.face)) < 12000)) { beat(o, 1); if (big) g.inv = MAX_(g.inv, 30); continue; }
        if (d < r + (g.mega ? U(1) : 0) && dy < U(1.1) && dy > -hh - U(.35)) {
            if (o->st > 7 && big) continue;
            if (g.mega) { beat(o, 1); continue; }
            if (g.vy < 0 && !g.ground && dy < -hh / 2 && g.act != A_HURT) { beat(o, g.act == A_POUND); if (g.act != A_POUND) { g.vy = keys & K_B ? 1750 : 1150; g.kind = J_1; act(A_AIR); g.y = o->y + hh; } continue; }
            if (big && dy < -hh / 2) continue;
            if (g.act == A_DIVE || (g.act == A_BELLY && g.spd > 500)) { beat(o, 1); if (big) { g.vx = -g.vx / 3; g.vz = -g.vz / 3; g.vy = 900; g.inv = MAX_(g.inv, 30); g.kind = J_FALL; g.ground = 0; act(A_AIR); } continue; }
            hurt(o->x, o->z, 1);
        }
    }
}
// ------------------------------------------------------------------ the Rat King. He charges, leaps on the cat and throws his cheese, faster with every blow.
// Dizzy he gets from a pillar, or from a cheese that a paw sends back to him; then it is time to pound him
#define ROOM U(11.5)
static void roomy(Obj *o, int x, int z) {                                  // he keeps to his hall, and walks round the pillars
    for (int i = 0; i < W->ncyl; i++) { const Cyl *c = CY + i; int a = x - c->x, b = z - c->z, q = c->r + U(1.5), d = hyp(a, b); if (d < q) x = c->x + mq(sn(at2(a, b)), q), z = c->z + mq(cs(at2(a, b)), q); } if (hyp(x - o->hx, z - o->hz) < ROOM) o->x = x, o->z = z;
}
static void kingto(int s) { g.kst = s; g.ktm = 0; }
static int kinghit(int n) { g.khp = MAX_(0, g.khp - n); kingto(5); g.inv = MAX_(g.inv, 45); g.shake = 14; sfx(S_ROAR); sfx(S_BOOM); return 0; }
static void kinghurl(Obj *o, int side) {                                   // one piece of cheese, to where the cat stands or a little beside it
    Obj *c = newobj(O_CHEESE, o->x + sn(o->yaw) * 3 / 2, o->y + U(3), o->z + cs(o->yaw) * 3 / 2); if (!c) return; int n = 30, a = at2(g.x - c->x, g.z - c->z) + side * 1500, d = MIN_(hyp(g.x - c->x, g.z - c->z), U(16)) / n; c->a = mq(sn(a), d); c->b = mq(cs(a), d); c->vy = 70 * n / 2 - (c->y - g.y) / n; sfx(S_THROW);
}
static void king(Obj *o) {
    int dx = g.x - o->x, dz = g.z - o->z, d = hyp(dx, dz), dy = g.y - o->y, busy = dbg_fly || g.act == A_DEAD || g.act == A_WIN; g.kobj = o - ob; g.ktm++; if (!g.khp && !g.kst) g.khp = 5; int hard = 5 - g.khp, to = at2(dx, dz);
    if (g.dizzy) {                                                         // the wave that runs over the floor from where he landed: only a jump helps
        g.dizzy++; int r = U(.6) + g.dizzy * 700, q = hyp(g.x - g.hopx, g.z - g.hopz); if (!busy && g.dizzy > 4 && g.kst != 5 && g.kst != 6 && ABS_(q - r) < U(.55) && g.y < g.hopy + U(.5) && g.ground) hurt(g.hopx, g.hopz, 1); if (g.dizzy > 35) g.dizzy = 0;
    }
    switch (g.kst) {
        case 0: o->yaw = turn(o->yaw, to, 500); if (g.ktm == 1) music(M_BOSS), sfx(S_ROAR), o->c = o->d = 0; if (g.ktm > 50) kingto(1); break;
        case 1: o->yaw = turn(o->yaw, to, 640 + hard * 90); { int v = 290 + hard * 45, x = o->x + mq(sn(o->yaw), v), z = o->z + mq(cs(o->yaw), v); roomy(o, x, z); }
            if (g.ktm > 30 - hard * 4) { static const uint8_t PLAN[5][4] = { { 2, 2, 7, 2 }, { 2, 8, 2, 7 }, { 8, 2, 7, 2 }, { 2, 8, 2, 7 }, { 8, 2, 2, 7 } }; int k = PLAN[hard > 4 ? 4 : hard][o->c++ & 3]; o->d = k == 2 ? hard / 2 : k == 7 ? hard > 1 : 0; kingto(k); sfx(k == 7 ? S_COUNT : S_ROAR); } break;
        case 2: o->yaw = turn(o->yaw, to, 1100); if (!(g.ktm & 3)) spark(P_DUST, o->x - sn(o->yaw) / 2, o->y + U(.1), o->z - cs(o->yaw) / 2, 1, 0); if (g.ktm > 20 - hard * 2) kingto(3); break;                              // stamps, then runs
        case 3: { int v = 940 + hard * 75, x = o->x + mq(sn(o->yaw), v), z = o->z + mq(cs(o->yaw), v), hit = 0; if (g.ktm < 14) o->yaw = turn(o->yaw, to, 130 + hard * 20);
            for (int i = 0; i < W->ncyl; i++) { const Cyl *c = CY + i; if (hyp(x - c->x, z - c->z) < c->r + U(1.6)) { hit = 1; spark(P_SHARD, c->x, o->y + U(3), c->z, 10, 0); } } if (!(g.ktm & 1)) spark(P_DUST, o->x, o->y, o->z, 1, 0);
            if (hit) { kingto(4); g.shake = 14; sfx(S_BOOM); sfx(S_CLANK); spark(P_STAR, o->x, o->y + U(3), o->z, 8, 0); } else if (hyp(x - o->hx, z - o->hz) > ROOM || g.ktm > 60) { if (o->d > 0) o->d--, kingto(2), g.ktm = 6, sfx(S_ROAR); else kingto(1); } else o->x = x, o->z = z; break; }
        case 4: if (g.ktm > 105 - hard * 8) kingto(1); else if (!(g.ktm % 20)) spark(P_STAR, o->x, o->y + U(3.4), o->z, 2, 0);
            if (g.swipe > 2 && g.ground && d < U(3.4) && ABS_(wrap(at2(-dx, -dz) - g.face)) < 12000 && ABS_(dy) < U(1.5)) { kinghit(1); spark(P_STAR, o->x, o->y + U(2), o->z, 12, 0); break; }
            if (d < U(2.2) && dy > U(1) && g.vy < 0 && !g.ground) { kinghit(g.act == A_POUND ? 2 : 1); g.vy = 1900; g.kind = J_BACK; act(A_AIR); spark(P_STAR, o->x, o->y + U(3), o->z, 12, 0); } break;
        case 5: if (g.ktm < 12) { int v = 300 - g.ktm * 20, x = o->x - mq(sn(to), v), z = o->z - mq(cs(to), v); roomy(o, x, z); } if (g.ktm > 26) { if (g.khp) { kingto(7); o->d = 0; } else { kingto(6); music(M_NONE); } } break;      // a blow makes him furious: at once he leaps
        case 6: { int k = MIN_(g.ktm, 20), x = o->x - mq(sn(o->yaw), U(1.4)) * k / 20, z = o->z - mq(cs(o->yaw), U(1.4)) * k / 20, y = o->y + U(2) - U(1.2) * k / 20;      // he falls on his back: that is where it bursts
            if (g.ktm < 72 && g.ktm % 6 == 3) blast(x, y, z, U(1.2), 2), sfx(g.ktm % 12 == 3 ? S_BOOM : S_HIT), g.shake = 5; if (g.ktm == 72) kaboom(x, y + U(.4), z, U(1.5)); if (g.ktm > 100) { o->t = O_NONE; appear(2, o->hx, o->hy + U(1.4), o->hz); } break; }
        case 7: if (g.ktm < 12 - hard) { o->yaw = turn(o->yaw, to, 1500); break; }
            if (!o->hp) { o->hp = 7; o->vy = 2100; sfx(S_JUMP); }
            if (o->hp == 7) { int n = MAX_(3, (o->vy + 2100) / 190); if (o->vy > 700) g.kx = g.x, g.kz = g.z, o->yaw = turn(o->yaw, to, 900); roomy(o, o->x + CL((g.kx - o->x) / n, -1100, 1100), o->z + CL((g.kz - o->z) / n, -1100, 1100)); o->y += o->vy; o->vy -= 190;
                if (o->y <= o->hy) { o->y = o->hy; o->vy = 0; o->hp = 8; g.ktm = 60; g.shake = 14; sfx(S_BOOM); spark(P_RING, o->x, o->y + U(.1), o->z, 1, 3); spark(P_DUST, o->x, o->y, o->z, 8, 0); g.dizzy = 1; g.hopx = o->x; g.hopy = o->y; g.hopz = o->z; if (!busy && d < U(1.8) && dy < U(1.4)) hurt(o->x, o->z, 1); } }
            else if (g.ktm > 70) { o->hp = 0; if (o->d > 0) o->d--, kingto(7); else kingto(1); } break;
        case 8: o->yaw = turn(o->yaw, to, 1200); { int n = 2 + hard, k = g.ktm - 8; if (k >= 0 && k % 8 == 0 && k / 8 < n) kinghurl(o, k / 8 == 0 ? 0 : k / 8 & 1 ? 1 : -1); if (k > n * 8 + 3) kingto(1); } break;
    }
    if (!busy && (g.kst < 4 || g.kst == 8 || (g.kst == 7 && o->vy >= 0)) && d < U(1.9) && dy < U(2.8) && dy > -U(1)) hurt(o->x, o->z, 1);
    if (!busy && g.kst == 4 && d < U(1.7) && dy < U(1.2) && g.ground) { g.x += dx / 8; g.z += dz / 8; }
}
static void cheese(Obj *o, int d, int dy) {
    o->tm++; o->vy -= 70; o->x += o->a; o->z += o->b; o->y += o->vy; Obj *k = ob + g.kobj;
    if (!o->on && o->tm > 6 && (g.swipe > 3 || g.act == A_DIVE) && d < U(2.3) && ABS_(dy) < U(2) && k->t == O_KING) { int n = 14; o->on = 1; o->tm = 0; o->a = (k->x - o->x) / n; o->b = (k->z - o->z) / n; o->vy = 70 * n / 2 + (k->y + U(1.8) - o->y) / n; sfx(S_HIT); spark(P_STAR, o->x, o->y, o->z, 5, 0); g.swipe = MAX_(g.swipe, 4); return; }      // back to sender
    if (o->on) { if (k->t == O_KING && hyp(o->x - k->x, o->z - k->z) < U(1.9) && o->y < k->y + U(3.8)) { spark(P_SHARD, o->x, o->y, o->z, 8, 1); o->t = O_NONE; if ((g.kst < 4 && g.kst) || g.kst == 8) { g.kst = 4; g.ktm = 20; g.shake = 8; sfx(S_CLANK); spark(P_STAR, k->x, k->y + U(3), k->z, 8, 0); } return; } }
    else if (d < U(.9) && dy > -U(.6) && dy < U(1.2)) hurt(o->x, o->z, 1), o->tm = 99;
    if (o->tm > 90 || o->y < floor_at(o->x, o->y + U(1), o->z, 0)) { spark(P_SHARD, o->x, o->y, o->z, 3, 1); o->t = O_NONE; }
}
// ------------------------------------------------------------------ all together
void course(const void *data, int n) {
    W = data; const uint8_t *b = (const uint8_t *)(W + 1); V = (void *)(b + W->off[0]); P = (void *)(b + W->off[1]); GI = (void *)(b + W->off[2]); GL = (void *)(b + W->off[3]); CY = (void *)(b + W->off[6]); TH = (void *)(b + W->off[8]);
    memset(&g, 0, sizeof g); memset(ob, 0, sizeof ob); memset(bit, 0, sizeof bit); crs = n; dbg_fly = 0; dbg_new = 240; g.seed = 77; g.hp = 5; g.rideo = -1; nbx = 0; nob = 0; hitpole = -1;
    for (int i = 0; i < W->nthing; i++) { const Thing *t = TH + i; Obj *o = newobj(t->t, t->x, t->y, t->z); if (!o) break; o->yaw = t->yaw; o->a = t->a; o->b = t->b; o->c = t->c; o->d = t->d; if (t->t == O_GOLD) { o->on = !o->b; o->was = goldbits[n] >> o->a & 1; } if (t->t == O_BIG) o->hp = 3; if (t->t == O_BLUE) g.nblue++; o->tm = t->t >= O_MOUSE ? i * 13 % 60 : 0; if (t->t == O_LIFT) o->tm = o->yaw >> 4; }
    int f = floor_at(W->sx, W->sy + U(2), W->sz, 0); place(W->sx, f > NOFLOOR ? f : W->sy, W->sz, W->pad); g.inv = 0;
}
#include "debug3.h"
void step(void) {
    if (dbg_fly) { flying(); return; }
    g.tick++; g.tm++; if (g.jumpb) g.jumpb--; if (g.inv) g.inv--; if (g.shake) g.shake--; if (g.enter < 0) g.enter++; int px = g.x, pz = g.z; 
    if (g.mega && !--g.mega) { sfx(S_DOWN); g.inv = 40; music(M_NONE); g.shown = -1; }
    if (g.timer && g.act != A_WIN && !--g.timer) sfx(S_DOWN); if (g.timer && g.timer < 300 && !(g.timer % 30)) sfx(S_TYPE);
    things();
    switch (g.act) {
        case A_WIN: { const Poly *p; if (g.tm > 2) { int o, f = MAX_(floor_at(g.x, g.y + U(.7), g.z, &p), boxfloor(g.x, g.y + U(.7), g.z, &o)); if (g.tm == 3) for (int i = 0; i < 8; i++) { int x = g.x + mq(sn(i * 4096), U(.7)), z = g.z + mq(cs(i * 4096), U(.7)), q = floor_at(x, g.y + U(1.2), z, 0); if (q > f + U(.5) && q > g.y - U(1.2)) { g.x = x; g.z = z; g.y = MAX_(g.y, q); f = q; break; } }      // caught it over an edge: up onto it, not through it
            for (int i = 0; i < 8; i++) { int q = floor_at(g.x + sn(i * 4096) / 3, g.y + U(.7), g.z + cs(i * 4096) / 3, 0); if (q > f && q < f + U(.5)) f = q; } if (W->water > f + U(.6) && g.y > W->water - U(1)) f = W->water - U(.72); if (f > NOFLOOR) g.y = MAX_(f, g.y - 300); g.floory = f; } if (g.tm > 118) { g.won = 0; g.ground = 0; g.vy = 0; g.kind = J_FALL; act(A_AIR); g.shown = -1; } break; }
        case A_DEAD: if (!g.ground) inair(); break;
        case A_ENTER: if (g.enter >= 64 && g.tm > 17) { for (Obj *o = ob; o < ob + nob; o++) if (o->t == O_GATE && o->a == g.enter - 64) { int d = o->yaw ? -U(3.1) : U(3.1); g.enter = 0; place(o->x, o->y, o->z + d, wrap(o->c * 91)); g.want = g.dist = U(5); camera(0); break; } break; } if (g.hopy == -1) { g.z += g.face ? -120 : 120; break; } g.x += (g.hopx - g.x) / 3; g.z += (g.hopz - g.z) / 3; if (g.tm < 4) g.y = MAX_(g.y, g.hopy + U(1.7)); g.vy -= 170; g.y = MAX_(g.y + g.vy, g.hopy + U(.1)); break;      // up over the rim and in
        case A_SWIM: swim(); break;
        case A_POLE: case A_CLIMB: case A_HANG: case A_PULL: holding(); break;
        default: if (g.ground) onground(); else inair();
    }
    if (g.act == A_STAND && !g.spd && !g.swipe) g.still++; else g.still = 0; if (g.still > 300 && !(g.tick % 45)) spark(P_ZED, g.x, g.y + U(1), g.z, 1, 0);
    if (g.act != A_SWIM && g.act != A_AIR && ABS_(g.x - px) + ABS_(g.z - pz) == 0 && g.act == A_STAND) g.spd = MIN_(g.spd, 300);
    bits(); camera(0);
}
// everything that floats or lies about gets off the ground it touches: also where that is steep, and near walls
void clear_(void) {
    for (Obj *o = ob; o < ob + nob; o++) {
        int t = o->t, r = 0, low = 0, rim = 0; if (t == O_FISH) r = U(.5), low = U(.38), rim = U(.12); else if (t == O_BLUE) r = U(.7), low = U(.5), rim = U(.16); else if (t == O_GOLD) r = U(.95), low = U(.72), rim = U(.25); else if (t == O_MILK || t == O_TUNA) r = U(.45), low = 0, rim = 0; if (!r) continue;
        int x = o->x, z = o->z, y = o->y; walls(&x, y, &z, r); int f = floor_at(x, y + U(.4), z, 0); if (f > NOFLOOR && ABS_(x - o->x) < U(1) && ABS_(z - o->z) < U(1)) o->x = x, o->z = z; else f = floor_at(o->x, y + U(.4), o->z, 0); if (f > NOFLOOR && y < f + low) y = f + low;
        for (int i = 0; i < 8; i++) { int h = floor_at(o->x + mq(sn(i * 4096), r), y + U(.5), o->z + mq(cs(i * 4096), r), 0); if (h > NOFLOOR && y < h + rim) y = h + rim; } if (y > o->y) o->hy += y - o->y, o->y = y;
    }
}
