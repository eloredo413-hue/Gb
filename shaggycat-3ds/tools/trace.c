// Rays against triangles, for baked light: gcc -O3 -march=native -fopenmp-simd -shared -fPIC trace.c -o trace.so -lm
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float lo[3], hi[3]; int l, r, a, n; } Node;
typedef struct { const float *t; int *ix; Node *nd; int nn; float *ce; } Tree;
static __thread int ax; static __thread const float *CE;
static int cmp(const void *a, const void *b) { float x = CE[*(int *)a * 3 + ax], y = CE[*(int *)b * 3 + ax]; return x < y ? -1 : x > y; }
static int make(Tree *T, int a, int n) {
    int k = T->nn++; Node *q = T->nd + k; for (int i = 0; i < 3; i++) q->lo[i] = 1e9f, q->hi[i] = -1e9f; float cl[3] = { 1e9, 1e9, 1e9 }, ch[3] = { -1e9, -1e9, -1e9 };
    for (int i = a; i < a + n; i++) { const float *t = T->t + T->ix[i] * 9; for (int j = 0; j < 9; j++) { if (t[j] < q->lo[j % 3]) q->lo[j % 3] = t[j]; if (t[j] > q->hi[j % 3]) q->hi[j % 3] = t[j]; } for (int j = 0; j < 3; j++) { float c = T->ce[T->ix[i] * 3 + j]; if (c < cl[j]) cl[j] = c; if (c > ch[j]) ch[j] = c; } }
    q->a = a; q->n = n; if (n <= 4) return k; int x = 0; for (int j = 1; j < 3; j++) if (ch[j] - cl[j] > ch[x] - cl[x]) x = j; ax = x; CE = T->ce; qsort(T->ix + a, n, sizeof(int), cmp); int m = n / 2, l = make(T, a, m), r = make(T, a + m, n - m); q = T->nd + k; q->l = l; q->r = r; q->n = 0; return k;
}
void *tree(const float *t, int n) { Tree *T = calloc(1, sizeof *T); T->t = t; T->ix = malloc(n * 4 + 4); T->nd = malloc((2 * n + 2) * sizeof(Node)); T->ce = malloc(n * 12 + 4); for (int i = 0; i < n; i++) { T->ix[i] = i; for (int j = 0; j < 3; j++) T->ce[i * 3 + j] = (t[i * 9 + j] + t[i * 9 + 3 + j] + t[i * 9 + 6 + j]) / 3; } make(T, 0, n); return T; }
void untree(void *v) { Tree *T = v; free(T->ix); free(T->nd); free(T->ce); free(T); }
// distance to the nearest hit, or max
static float shoot(const Tree *T, const float *o, const float *d, float max, int any) {
    float iv[3]; for (int i = 0; i < 3; i++) iv[i] = 1.f / (fabsf(d[i]) < 1e-9f ? 1e-9f : d[i]); int st[64], n = 0; st[n++] = 0;
    while (n) { const Node *q = T->nd + st[--n]; float a = 0, b = max; for (int i = 0; i < 3; i++) { float x = (q->lo[i] - o[i]) * iv[i], y = (q->hi[i] - o[i]) * iv[i]; if (x > y) { float z = x; x = y; y = z; } if (x > a) a = x; if (y < b) b = y; } if (a > b) continue;
        if (!q->n) { st[n++] = q->l; st[n++] = q->r; continue; }
        for (int i = q->a; i < q->a + q->n; i++) { const float *t = T->t + T->ix[i] * 9; float e1[3], e2[3], p[3], s[3], c[3]; for (int j = 0; j < 3; j++) e1[j] = t[3 + j] - t[j], e2[j] = t[6 + j] - t[j], s[j] = o[j] - t[j];
            p[0] = d[1] * e2[2] - d[2] * e2[1]; p[1] = d[2] * e2[0] - d[0] * e2[2]; p[2] = d[0] * e2[1] - d[1] * e2[0]; float det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2]; if (fabsf(det) < 1e-12f) continue; float f = 1 / det, u = f * (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]); if (u < 0 || u > 1) continue;
            c[0] = s[1] * e1[2] - s[2] * e1[1]; c[1] = s[2] * e1[0] - s[0] * e1[2]; c[2] = s[0] * e1[1] - s[1] * e1[0]; float v = f * (d[0] * c[0] + d[1] * c[1] + d[2] * c[2]); if (v < 0 || u + v > 1) continue; float h = f * (e2[0] * c[0] + e2[1] * c[1] + e2[2] * c[2]); if (h > 1e-5f && h < max) { max = h; if (any) return h; } } }
    return max;
}
// o: how open the sky is above each point, 0..1 (cosine weighted, rays up to len); s: how much of the sun arrives (nr rays spread by soft)
void open_(void *T, const float *P, const float *N, int n, int rays, float len, const float *sun, int sr, float soft, float bias, float *o, float *s) {
    for (int i = 0; i < n; i++) {
        const float *p = P + i * 3, *m = N + i * 3; float t[3], b[3], q[3] = { p[0] + m[0] * bias, p[1] + m[1] * bias, p[2] + m[2] * bias }; if (fabsf(m[1]) < .9f) t[0] = m[2], t[1] = 0, t[2] = -m[0]; else t[0] = 0, t[1] = -m[2], t[2] = m[1];
        float l = sqrtf(t[0] * t[0] + t[1] * t[1] + t[2] * t[2]); for (int j = 0; j < 3; j++) t[j] /= l; b[0] = m[1] * t[2] - m[2] * t[1]; b[1] = m[2] * t[0] - m[0] * t[2]; b[2] = m[0] * t[1] - m[1] * t[0]; float sum = 0;
        for (int k = 0; k < rays; k++) { float r = sqrtf((k + .5f) / rays), a = k * 2.39996323f, x = r * cosf(a), y = r * sinf(a), z = sqrtf(1 - r * r); float d[3]; for (int j = 0; j < 3; j++) d[j] = t[j] * x + b[j] * y + m[j] * z; float h = shoot(T, q, d, len, 0); sum += h >= len ? 1 : (h / len) * (h / len) * .9f; }
        o[i] = rays ? sum / rays : 1; if (!s) continue; float c = 0; if (sun[0] * m[0] + sun[1] * m[1] + sun[2] * m[2] > 0) for (int k = 0; k < sr; k++) { float r = soft * sqrtf((k + .5f) / sr), a = k * 2.39996323f; float d[3] = { sun[0] + r * cosf(a), sun[1], sun[2] + r * sinf(a) }; c += shoot(T, q, d, 200, 1) >= 200; } s[i] = sr ? c / sr : 0;
    }
}
// rays from o along d (n of each): which triangle is hit first (-1: none), and where on it
void cast(void *v, const float *O, const float *D, int n, int *id, float *uv) {
    Tree *T = v; for (int i = 0; i < n; i++) { const float *o = O + i * 3, *d = D + i * 3; float max = 1e9f; int hit = -1; float hu = 0, hv = 0, iv[3]; for (int j = 0; j < 3; j++) iv[j] = 1.f / (fabsf(d[j]) < 1e-9f ? 1e-9f : d[j]); int st[64], m = 0; st[m++] = 0;
        while (m) { const Node *q = T->nd + st[--m]; float a = 0, b = max; for (int k = 0; k < 3; k++) { float x = (q->lo[k] - o[k]) * iv[k], y = (q->hi[k] - o[k]) * iv[k]; if (x > y) { float z = x; x = y; y = z; } if (x > a) a = x; if (y < b) b = y; } if (a > b) continue; if (!q->n) { st[m++] = q->l; st[m++] = q->r; continue; }
            for (int k = q->a; k < q->a + q->n; k++) { const float *t = T->t + T->ix[k] * 9; float e1[3], e2[3], p[3], s[3], c[3]; for (int j = 0; j < 3; j++) e1[j] = t[3 + j] - t[j], e2[j] = t[6 + j] - t[j], s[j] = o[j] - t[j]; p[0] = d[1] * e2[2] - d[2] * e2[1]; p[1] = d[2] * e2[0] - d[0] * e2[2]; p[2] = d[0] * e2[1] - d[1] * e2[0]; float det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2]; if (det < 1e-12f) continue; float f = 1 / det, u = f * (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]); if (u < 0 || u > 1) continue;
                c[0] = s[1] * e1[2] - s[2] * e1[1]; c[1] = s[2] * e1[0] - s[0] * e1[2]; c[2] = s[0] * e1[1] - s[1] * e1[0]; float w = f * (d[0] * c[0] + d[1] * c[1] + d[2] * c[2]); if (w < 0 || u + w > 1) continue; float h = f * (e2[0] * c[0] + e2[1] * c[1] + e2[2] * c[2]); if (h > 1e-5f && h < max) max = h, hit = T->ix[k], hu = u, hv = w; } }
        id[i] = hit; uv[i * 2] = hu; uv[i * 2 + 1] = hv; }
}

// light of lamps: L: place, colour, reach, how wide (8 numbers each); o: colour that arrives at each point (3 numbers), softened by several rays to a ball of that width
void lamps(void *T, const float *P, const float *N, int n, const float *L, int m, int rays, float bias, float *o) {
    for (int i = 0; i < n; i++) { const float *p = P + i * 3, *u = N + i * 3; float q[3]; for (int j = 0; j < 3; j++) q[j] = p[j] + u[j] * bias, o[i * 3 + j] = 0;
        for (int k = 0; k < m; k++) { const float *l = L + k * 8; float d[3] = { l[0] - q[0], l[1] - q[1], l[2] - q[2] }, r = sqrtf(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); if (r > l[6]) continue; float c = (d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / (r + 1e-6f); c = c * .7f + .3f; if (c <= 0) continue; float f = 1 - r / l[6]; f = f * f * c; float v = 0;
            for (int s = 0; s < rays; s++) { float z = 1 - 2 * (s + .5f) / rays, w = sqrtf(1 - z * z), t = s * 2.39996323f; float e[3] = { d[0] + w * cosf(t) * l[7], d[1] + z * l[7], d[2] + w * sinf(t) * l[7] }, h = sqrtf(e[0] * e[0] + e[1] * e[1] + e[2] * e[2]); for (int j = 0; j < 3; j++) e[j] /= h; if (e[0] * u[0] + e[1] * u[1] + e[2] * u[2] < 0) { v += .3f; continue; } v += shoot(T, q, e, h, 1) >= h - .02f; }
            for (int j = 0; j < 3; j++) o[i * 3 + j] += l[3 + j] * f * v / rays; } }
}
