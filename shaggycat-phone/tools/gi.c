// Light that bounces, for the modern Cat 3D: gcc -O3 -ffast-math -march=native -shared -fPIC gi.c -o gi.so -lm
#include "../../shaggycat-3ds/tools/trace.c"
static int nearest(const Tree *T, const float *o, const float *d, float max, float *dist) {      // which triangle is hit first
    float iv[3]; for (int i = 0; i < 3; i++) iv[i] = 1.f / (fabsf(d[i]) < 1e-9f ? 1e-9f : d[i]); int st[64], n = 0, hit = -1; st[n++] = 0;
    while (n) { const Node *q = T->nd + st[--n]; float a = 0, b = max; for (int i = 0; i < 3; i++) { float x = (q->lo[i] - o[i]) * iv[i], y = (q->hi[i] - o[i]) * iv[i]; if (x > y) { float z = x; x = y; y = z; } if (x > a) a = x; if (y < b) b = y; } if (a > b) continue;
        if (!q->n) { st[n++] = q->l; st[n++] = q->r; continue; }
        for (int i = q->a; i < q->a + q->n; i++) { const float *t = T->t + T->ix[i] * 9; float e1[3], e2[3], p[3], s[3], c[3]; for (int j = 0; j < 3; j++) e1[j] = t[3 + j] - t[j], e2[j] = t[6 + j] - t[j], s[j] = o[j] - t[j];
            p[0] = d[1] * e2[2] - d[2] * e2[1]; p[1] = d[2] * e2[0] - d[0] * e2[2]; p[2] = d[0] * e2[1] - d[1] * e2[0]; float det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2]; if (fabsf(det) < 1e-12f) continue; float f = 1 / det, u = f * (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]); if (u < 0 || u > 1) continue;
            c[0] = s[1] * e1[2] - s[2] * e1[1]; c[1] = s[2] * e1[0] - s[0] * e1[2]; c[2] = s[0] * e1[1] - s[1] * e1[0]; float v = f * (d[0] * c[0] + d[1] * c[1] + d[2] * c[2]); if (v < 0 || u + v > 1) continue; float h = f * (e2[0] * c[0] + e2[1] * c[1] + e2[2] * c[2]); if (h > 1e-5f && h < max) max = h, hit = T->ix[i]; } }
    *dist = max; return hit;
}
static void axes(const float *m, float *t, float *b) { if (fabsf(m[1]) < .9f) t[0] = m[2], t[1] = 0, t[2] = -m[0]; else t[0] = 0, t[1] = -m[2], t[2] = m[1]; float l = sqrtf(t[0] * t[0] + t[1] * t[1] + t[2] * t[2]); for (int j = 0; j < 3; j++) t[j] /= l; b[0] = m[1] * t[2] - m[2] * t[1]; b[1] = m[2] * t[0] - m[0] * t[2]; b[2] = m[0] * t[1] - m[1] * t[0]; }
static float lamp_at(const Tree *T, const float *q, const float *u, const float *l, float *e) { float d[3] = { l[0] - q[0], l[1] - q[1], l[2] - q[2] }, r = sqrtf(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); if (r > l[6]) return 0; float c = (d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / (r + 1e-6f); if (c <= 0) return 0; float f = 1 - r / l[6]; for (int j = 0; j < 3; j++) e[j] = d[j] / r; return shoot(T, q, e, r, 1) >= r - .25f ? f * f * c : 0; }
// K: the colour of every triangle (light it gives back). env: sky above 3, sky at the edge 3, sun colour 3, far, sun rays, sun softness, the light that is left where no sky is reached.
// o: 3 numbers each, the light that comes from the sky and from all that is lit; s: how much of the sun arrives. turn_: 0..15, how the rays are turned
void gi(void *V, const float *K, const float *P, const float *N, int n, int rays, const float *env, const float *sun, float bias, const float *L, int m, float *o, float *s, const unsigned char *turn_) {
    const Tree *T = V; float far = env[9]; int sr = (int)env[10]; float soft = env[11], rest = env[12];
    for (int i = 0; i < n; i++) {
        const float *p = P + i * 3, *u = N + i * 3; float t[3], b[3], q[3], sum[3] = { 0 }; for (int j = 0; j < 3; j++) q[j] = p[j] + u[j] * bias; axes(u, t, b); float turn = turn_[i] * 6.2831853f / 16.f, jr = ((turn_[i] * 7 & 15) + .5f) / 16.f;
        for (int k = 0; k < rays; k++) {
            float r = sqrtf((k + jr) / rays), a = k * 2.39996323f + turn, x = r * cosf(a), y = r * sinf(a), z = sqrtf(fmaxf(0, 1 - r * r)), d[3], h; for (int j = 0; j < 3; j++) d[j] = t[j] * x + b[j] * y + u[j] * z; int id = nearest(T, q, d, far, &h);
            if (id < 0) { float w = d[1] < 0 ? 0 : d[1]; w = sqrtf(w); for (int j = 0; j < 3; j++) sum[j] += env[3 + j] * (1 - w) + env[j] * w; continue; }
            const float *v = T->t + id * 9; float e1[3], e2[3], g[3], hp[3], e[3]; for (int j = 0; j < 3; j++) e1[j] = v[3 + j] - v[j], e2[j] = v[6 + j] - v[j]; g[0] = e1[1] * e2[2] - e1[2] * e2[1]; g[1] = e1[2] * e2[0] - e1[0] * e2[2]; g[2] = e1[0] * e2[1] - e1[1] * e2[0]; float l = sqrtf(g[0] * g[0] + g[1] * g[1] + g[2] * g[2]) + 1e-12f; l = (g[0] * d[0] + g[1] * d[1] + g[2] * d[2] > 0 ? -1 : 1) / l; for (int j = 0; j < 3; j++) g[j] *= l, hp[j] = q[j] + d[j] * h + g[j] * .02f;
            float nl = g[0] * sun[0] + g[1] * sun[1] + g[2] * sun[2], lit = nl > 0 && sr > 0 && shoot(T, hp, sun, env[13], 1) >= env[13] ? nl : 0, near = h / far; near = near > 1 ? 1 : near; near = .35f + .65f * near;      // what is close to a corner is itself darker
            float in[3]; for (int j = 0; j < 3; j++) in[j] = lit * env[6 + j] + rest * near * (env[j] * (.5f + .5f * g[1]) + env[3 + j] * (.5f - .5f * g[1])); for (int c = 0; c < m; c++) { float f = lamp_at(T, hp, g, L + c * 8, e); if (f > 0) for (int j = 0; j < 3; j++) in[j] += f * L[c * 8 + 3 + j]; }
            for (int j = 0; j < 3; j++) sum[j] += in[j] * K[id * 3 + j];
        }
        for (int j = 0; j < 3; j++) o[i * 3 + j] = sum[j] / rays; float c = 0; if (sr && sun[0] * u[0] + sun[1] * u[1] + sun[2] * u[2] > -.05f) for (int k = 0; k < sr; k++) { float r = soft * sqrtf((k + .5f) / sr), a = k * 2.39996323f + turn, d[3] = { sun[0] + r * cosf(a), sun[1], sun[2] + r * sinf(a) }; c += shoot(T, q, d, env[13], 1) >= env[13]; } s[i] = sr ? c / sr : 0;
    }
}
