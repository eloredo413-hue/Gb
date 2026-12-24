// ETC1 pictures for the graphics chip of older phones. Every block of 4 x 4 dots is tried cut both ways, with base colours round the mean of each half and all eight tables. in: RGB rows, out: 8 bytes a block
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
static const int T[8][4] = { { 2, 8, -2, -8 }, { 5, 17, -5, -17 }, { 9, 29, -9, -29 }, { 13, 42, -13, -42 }, { 18, 60, -18, -60 }, { 24, 80, -24, -80 }, { 33, 106, -33, -106 }, { 47, 183, -47, -183 } };
static inline int cl(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }
typedef struct { int c[3], t, sel[8]; int e; } Half;
static const int WT[3] = { 3, 6, 1 };
static void tryc(const uint8_t (*p)[3], const int *q, int bits, Half *best) {      // q: the base in 5 or 4 bits
    int b[3]; for (int i = 0; i < 3; i++) b[i] = bits == 5 ? q[i] << 3 | q[i] >> 2 : q[i] << 4 | q[i];
    for (int t = 0; t < 8; t++) { int e = 0, s[8]; for (int k = 0; k < 8 && e < best->e; k++) { int be = 1 << 30, bi = 0; for (int m = 0; m < 4; m++) { int d = 0; for (int i = 0; i < 3; i++) { int v = cl(b[i] + T[t][m]) - p[k][i]; d += v * v * WT[i]; } if (d < be) be = d, bi = m; } e += be; s[k] = bi; } if (e < best->e) { best->e = e; best->t = t; memcpy(best->c, q, 12); memcpy(best->sel, s, sizeof s); } }
}
static void half(const uint8_t (*p)[3], int bits, Half *best, const int *near_) {      // near_: the other half's base; this one must lie within -4..3 of it
    float a[3] = { 0 }; for (int k = 0; k < 8; k++) for (int i = 0; i < 3; i++) a[i] += p[k][i] / 8.f; int mx = bits == 5 ? 31 : 15; int q0[3]; for (int i = 0; i < 3; i++) q0[i] = (int)(a[i] * mx / 255 + .5f); best->e = 1 << 30;
    for (int r = -1; r < 2; r++) for (int g = -1; g < 2; g++) for (int b = -1; b < 2; b++) { int q[3] = { q0[0] + r, q0[1] + g, q0[2] + b }, ok = 1; for (int i = 0; i < 3; i++) { if (near_) { if (q[i] < near_[i] - 4) q[i] = near_[i] - 4; if (q[i] > near_[i] + 3) q[i] = near_[i] + 3; } if (q[i] < 0 || q[i] > mx) ok = 0; } if (ok) tryc(p, q, bits, best); }
}
static void block(const uint8_t *px, int st, uint8_t *o) {
    int be = 1 << 30; uint8_t bo[8] = { 0 };
    for (int flip = 0; flip < 2; flip++) {
        uint8_t h[2][8][3]; int at[2][8]; int n[2] = { 0 }; for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) { int k = flip ? y > 1 : x > 1; memcpy(h[k][n[k]], px + y * st + x * 3, 3); at[k][n[k]++] = x * 4 + y; }
        for (int mode = 0; mode < 2; mode++) { Half A, B; if (mode) { half((const uint8_t (*)[3])h[0], 5, &A, 0); half((const uint8_t (*)[3])h[1], 5, &B, A.c); } else half((const uint8_t (*)[3])h[0], 4, &A, 0), half((const uint8_t (*)[3])h[1], 4, &B, 0); if (A.e >= 1 << 30 || B.e >= 1 << 30 || A.e + B.e >= be) continue; be = A.e + B.e;
            uint32_t hi = 0, lo = 0; if (mode) for (int i = 0; i < 3; i++) hi |= (uint32_t)(A.c[i] << 3 | ((B.c[i] - A.c[i]) & 7)) << (24 - 8 * i); else for (int i = 0; i < 3; i++) hi |= (uint32_t)(A.c[i] << 4 | B.c[i]) << (24 - 8 * i); hi |= A.t << 5 | B.t << 2 | mode << 1 | flip;
            for (int k = 0; k < 8; k++) { int a = A.sel[k], b = B.sel[k]; lo |= (uint32_t)(a & 1) << at[0][k] | (uint32_t)(a >> 1) << (at[0][k] + 16) | (uint32_t)(b & 1) << at[1][k] | (uint32_t)(b >> 1) << (at[1][k] + 16); }
            for (int i = 0; i < 4; i++) bo[i] = hi >> (24 - 8 * i), bo[4 + i] = lo >> (24 - 8 * i); }
    }
    memcpy(o, bo, 8);
}
typedef struct { const uint8_t *in; uint8_t *out; int w, h, k, n; } Job;
static void *run(void *v) { Job *j = v; for (int y = j->k; y * 4 < j->h; y += j->n) for (int x = 0; x * 4 < j->w; x++) block(j->in + y * 4 * j->w * 3 + x * 12, j->w * 3, j->out + (y * (j->w / 4) + x) * 8); return 0; }
void etc1(const uint8_t *in, int w, int h, uint8_t *out, int threads) { pthread_t t[16]; Job j[16]; for (int k = 0; k < threads; k++) { j[k] = (Job){ in, out, w, h, k, threads }; pthread_create(t + k, 0, run, j + k); } for (int k = 0; k < threads; k++) pthread_join(t[k], 0); }
