// a small software renderer for sprites.py: triangles with a colour and a normal at every corner, z-buffer
#include <math.h>
void tris(const float *v, const int *ix, int n, float *out, float *z, int w, int h) {          // v: x y z r g b a nx ny nz; out: r g b a nx ny nz
    for (int t = 0; t < n; t++) {
        const float *a = v + ix[t * 3] * 10, *b = v + ix[t * 3 + 1] * 10, *c = v + ix[t * 3 + 2] * 10; float d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (fabsf(d) < 1e-9f) continue;
        int x0 = fmaxf(0, ceilf(fminf(a[0], fminf(b[0], c[0])) - .5f)), x1 = fminf(w - 1, floorf(fmaxf(a[0], fmaxf(b[0], c[0])) - .5f)), y0 = fmaxf(0, ceilf(fminf(a[1], fminf(b[1], c[1])) - .5f)), y1 = fminf(h - 1, floorf(fmaxf(a[1], fmaxf(b[1], c[1])) - .5f));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float X = x + .5f, Y = y + .5f, q = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d, r = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d, p = 1 - q - r; if (p < -1e-4f || q < -1e-4f || r < -1e-4f) continue;
            float k = p * a[2] + q * b[2] + r * c[2]; if (k <= z[y * w + x]) continue; if (p * a[6] + q * b[6] + r * c[6] < .5f) continue; z[y * w + x] = k; for (int i = 0; i < 7; i++) out[(y * w + x) * 7 + i] = p * a[3 + i] + q * b[3 + i] + r * c[3 + i];
        }
    }
}
