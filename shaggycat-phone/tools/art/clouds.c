// Skies with true clouds: light is followed through heaps of vapour. gcc -O3 -ffast-math -march=native -fopenmp clouds.c -o clouds -lm; clouds out.ppm width height kind seed     kind: 0 noon 1 evening 2 night 3 winter 4 sea. Goes on at both sides. The horizon lies at the lower edge.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
typedef struct { float x, y, z; } V; static V v(float x, float y, float z) { return (V){ x, y, z }; } static V add(V a, V b, float k) { return v(a.x + b.x * k, a.y + b.y * k, a.z + b.z * k); } static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static V norm(V a) { float l = 1 / sqrtf(dot(a, a)); return v(a.x * l, a.y * l, a.z * l); }
static float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; } static float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); } static float mx(float a, float b, float t) { return a + (b - a) * t; }
#define PER 64      /* the noise repeats after so many cells in x */
static uint32_t seed; static float h3(int x, int y, int z, int per) { x = ((x % per) + per) % per; uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + seed * 982451653u; h = (h ^ h >> 13) * 1274126177u; h ^= h >> 16; return (h & 0xffff) / 65535.f; }
static float vn(float x, float y, float z, int per) { int i = floorf(x), j = floorf(y), k = floorf(z); float a = x - i, b = y - j, c = z - k; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); float r = 0; for (int q = 0; q < 8; q++) r += h3(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2), per) * (q & 1 ? a : 1 - a) * (q >> 1 & 1 ? b : 1 - b) * (q >> 2 ? c : 1 - c); return r; }
static float worley(float x, float y, float z, int per) { int i = floorf(x), j = floorf(y), k = floorf(z); float m = 9; for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) for (int c = -1; c < 2; c++) { float dx = i + a + h3(i + a, j + b, k + c, per) - x, dy = j + b + h3(i + a, j + b, k + c + 977, per) - y, dz = k + c + h3(i + a, j + b, k + c + 1999, per) - z, d = dx * dx + dy * dy + dz * dz; if (d < m) m = d; } return 1 - sqrtf(m < 1 ? m : 1); }
typedef struct { float x, y, w, far; int n, id; float s[40][4]; } Cloud; static Cloud Q[40]; static int nq, kind;      /* x, y: where its flat foot lies (the picture is 2 wide and 1 high); w: half its width; s: the balls it is heaped from, in units of w */
static float rnd(void) { static uint32_t r = 1; if (seed) { r = seed * 7919u + 1; seed = 0; } r = r * 1664525u + 1013904223u; return (r >> 8 & 0xffff) / 65535.f; }
static void heap(float x, float y, float w, float tall, float far, int id) { Cloud *c = Q + nq++; c->x = x; c->y = y; c->w = w; c->far = far; c->id = id; c->n = 0; int m = 26 + rnd() * 12; for (int i = 0; i < m; i++) { float u = (rnd() + rnd()) - 1, t = powf(rnd(), 1.4f), top = tall * (1 - u * u) * (.62f + .38f * sinf(u * 5 + id * 2.1f)); float r = mx(.30f, .15f, t) * (1 - .45f * fabsf(u)) * (.8f + .4f * rnd()); float *s = c->s[c->n++]; s[0] = u * (.88f - .30f * t); s[1] = r * .55f + t * top; s[2] = (rnd() - .5f) * .55f * (1 - .5f * t); s[3] = r; } }
static float cloud(const Cloud *c, V p) {
    if (p.y < -.05f) return 0; float m = -9; for (int i = 0; i < c->n; i++) { const float *s = c->s[i]; float dx = p.x - s[0], dy = p.y - s[1], dz = p.z - s[2], r2 = dx * dx + dy * dy + dz * dz, R = s[3] * 1.35f; if (r2 < R * R) { float d = s[3] - sqrtf(r2); m = m > d ? m + .0f : d; } } if (m < -.10f) return 0;
    float o = c->id * 13.7f; V q = v(p.x * 5.2f + o, p.y * 5.2f, p.z * 5.2f); int P = 1 << 20; float w = worley(q.x, q.y, q.z, P) * .60f + worley(q.x * 2.3f, q.y * 2.3f, q.z * 2.3f, P) * .27f + worley(q.x * 5.1f, q.y * 5.1f, q.z * 5.1f, P) * .13f; float d = m + (w - .52f) * .24f; if (d < -.03f) return 0;
    float e = worley(q.x * 11, q.y * 11, q.z * 11, P) * .5f + vn(q.x * 19, q.y * 19, q.z * 19, P) * .5f; d += (e - .55f) * .055f; float foot = ss(-.05f, .07f, p.y + (w - .5f) * .10f); return cl(d * 16, 0, 1) * foot;
}
int main(int n, char **a) {
    int W = atoi(a[2]), H = atoi(a[3]); kind = atoi(a[4]); seed = atoi(a[5]); float *o = malloc(W * H * 12);
    static const struct { V sun, sunc, zen, hor, amb, low; int big, small; float thin; } K[5] = {
        { { .55f, .62f, .46f }, { 3.3f, 3.1f, 2.75f }, { .055f, .165f, .470f }, { .40f, .60f, .86f }, { .46f, .58f, .80f }, { .36f, .43f, .54f }, 5, 9, .30f },
        { { -.86f, .16f, .30f }, { 3.6f, 1.70f, .70f }, { .100f, .100f, .300f }, { 1.00f, .47f, .22f }, { .36f, .25f, .42f }, { .40f, .17f, .20f }, 5, 9, .55f },
        { { -.45f, .62f, .46f }, { .20f, .26f, .40f }, { .004f, .008f, .026f }, { .030f, .050f, .110f }, { .022f, .033f, .070f }, { .012f, .018f, .040f }, 4, 6, .10f },
        { { .55f, .45f, .55f }, { 2.9f, 2.8f, 2.6f }, { .110f, .230f, .520f }, { .60f, .74f, .92f }, { .56f, .67f, .86f }, { .46f, .53f, .64f }, 4, 10, .60f },
        { { .55f, .62f, .46f }, { 3.4f, 3.2f, 2.85f }, { .040f, .175f, .510f }, { .46f, .70f, .92f }, { .46f, .60f, .82f }, { .36f, .46f, .56f }, 4, 9, .35f } };
    V S = norm(K[kind].sun), A = K[kind].amb, C = K[kind].sunc, L = K[kind].low; int big = K[kind].big, small = K[kind].small; uint32_t sd = seed;
    for (int i = 0; i < small; i++) { float t = (i + .5f) / small, y = .04f + .16f * rnd(); heap(fmodf(t * 2 + (rnd() - .5f) * .12f + 2, 2), y, .07f + .13f * rnd() + y * .25f, .45f + .3f * rnd(), 1 - y * 1.5f, i + sd * 3); }
    for (int i = 0; i < big; i++) { float t = (i + .5f) / big, y = i & 1 ? .50f + .20f * rnd() : .28f + .12f * rnd(); heap(fmodf(t * 2 + (rnd() - .5f) * .16f + 2, 2), y, .20f + .12f * rnd(), .55f + .40f * rnd(), .25f, 50 + i + sd * 3); }
    for (int i = 0; i < nq; i++) for (int j = i + 1; j < nq; j++) if (Q[j].far > Q[i].far) { Cloud t = Q[i]; Q[i] = Q[j]; Q[j] = t; }
    seed = sd; 
    #pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        float e = (H - .5f - y) / H, X = (x + .5f) / W * 2; float t = powf(1 - e, 3.f); V c = v(mx(K[kind].zen.x, K[kind].hor.x, t), mx(K[kind].zen.y, K[kind].hor.y, t), mx(K[kind].zen.z, K[kind].hor.z, t));
        if (kind == 2) { uint32_t s = seed; for (int g = 0; g < 2; g++) { int G = g ? 5 : 11, i = x * 2048 / W / G, j = y * 2048 / W / G; seed = 77 + g; float r = h3(i, j, 1, 1 << 20); if (r > (g ? .985f : .95f)) { float cx = (i + .2f + .6f * h3(i, j, 2, 1 << 20)) * G * W / 2048, cy = (j + .2f + .6f * h3(i, j, 3, 1 << 20)) * G * W / 2048, q = ((x + .5f - cx) * (x + .5f - cx) + (y + .5f - cy) * (y + .5f - cy)) * 4 / ((float)W / 1024 * W / 1024), b = powf(h3(i, j, 4, 1 << 20), 3) * 1.6f + .10f; b *= expf(-q * .9f) * ss(0, .35f, e); c = add(c, v(.9f, .95f, 1.1f), b); } } seed = s; }
        float th = vn(X * 8, e * 26 + vn(X * 16, e * 14, 5, 32) * 1.5f, 9, 16) * .5f + vn(X * 32, e * 60, 13, 64) * .3f + vn(X * 64, e * 150, 21, 128) * .2f; th = ss(.48f, .85f, th) * ss(.30f, .75f, e) * K[kind].thin; V hi = v(A.x * .7f + C.x * .16f, A.y * .7f + C.y * .16f, A.z * .7f + C.z * .16f); c = v(mx(c.x, hi.x, th), mx(c.y, hi.y, th), mx(c.z, hi.z, th));
        float jit = fmodf(52.9829189f * fmodf(.06711056f * x + .00583715f * y, 1.f), 1.f);
        for (int i = 0; i < nq; i++) { const Cloud *k = Q + i; float dx = X - k->x; if (dx > 1) dx -= 2; if (dx < -1) dx += 2; dx /= k->w; float dy = (e - k->y) / k->w; if (fabsf(dx) > 1.35f || dy < -.1f || dy > 1.5f) continue;
            float T = 1; V s = v(0, 0, 0); const float dt = .022f; for (float z = .75f - jit * dt; z > -.75f && T > .01f; z -= dt) { V p = v(dx, dy, z); float D = cloud(k, p); if (D <= 0) { z -= dt * .8f; continue; }
                float tau = 0, l = .025f; for (int j = 0; j < 6; j++) { tau += cloud(k, add(p, S, l * 1.6f)) * l * 1.6f; l *= 1.62f; } float hh = cl(p.y * 1.5f, 0, 1), be = expf(-tau * 16) + .30f * expf(-tau * 4.2f) + .13f * expf(-tau * 1.2f), sil = 1 + .5f * (S.z < .4f ? 1 - D : 0);
                float ax = mx(L.x, A.x, hh), ay = mx(L.y, A.y, hh), az = mx(L.z, A.z, hh); V u = v(C.x * be * .22f * sil + ax * .62f, C.y * be * .22f * sil + ay * .62f, C.z * be * .22f * sil + az * .62f); float ab = 1 - expf(-D * dt * 26); s = add(s, u, ab * T); T *= 1 - ab; }
            float f = k->far * .55f; float a_ = 1 - T; s = v(mx(s.x, c.x * a_, f), mx(s.y, c.y * a_, f), mx(s.z, c.z * a_, f)); c = v(c.x * T + s.x, c.y * T + s.y, c.z * T + s.z); }
        float *q = o + (y * W + x) * 3; q[0] = c.x; q[1] = c.y; q[2] = c.z;
    }
    FILE *f = fopen(a[1], "wb"); fprintf(f, "PF\n%d %d\n-1.0\n", W, H); for (int y = H - 1; y >= 0; y--) fwrite(o + y * W * 3, 12, W, f); fclose(f); return 0;      // light itself, as numbers with a point
}
