// Cube-sphere lookups shared by gameplay and both renderers.
#include "game.h"

const float FACES[6][3][3] = {
    { { 1, 0, 0 }, { 0, 0, -1 }, { 0, 1, 0 } }, { { -1, 0, 0 }, { 0, 0, 1 }, { 0, 1, 0 } },
    { { 0, 1, 0 }, { 1, 0, 0 }, { 0, 0, -1 } }, { { 0, -1, 0 }, { 1, 0, 0 }, { 0, 0, 1 } },
    { { 0, 0, 1 }, { 1, 0, 0 }, { 0, 1, 0 } },  { { 0, 0, -1 }, { -1, 0, 0 }, { 0, 1, 0 } },
};
Planet planets[NPLANETS];

void planet_parse(Planet *p, const void *data, bool rgba) {
    const PlanetHdr *h = p->h = data;
    const uint8_t *q = (const uint8_t *)(h + 1);
    int n = h->n, v = 6 * (n + 1) * (n + 1);
    p->crystals = (const V3 *)q;  q += h->ncrystals * sizeof(V3);
    p->spawns = (const Spawn *)q; q += h->nspawns * sizeof(Spawn);
    p->props = (const Prop *)q;   q += h->nprops * sizeof(Prop);
    p->height = (const uint16_t *)q; q += v * 2;
    p->color = q; q += v * (rgba ? 4 : 2);
    p->mat = q; q += 6 * n * n;
    p->map = (const uint16_t *)q;
}

float grid_unwarp(float a) {
    float x = a;
    for (int i = 0; i < 6; i++) x -= (WARP(x) - a) / (1.2732f - 0.8196f * x * x);
    return x;
}

static int face_of(V3 d, float *u, float *v) {
    float ax = fabsf(d.x), ay = fabsf(d.y), az = fabsf(d.z);
    int f = ax >= ay && ax >= az ? (d.x > 0 ? 0 : 1) : ay >= az ? (d.y > 0 ? 2 : 3) : (d.z > 0 ? 4 : 5);
    float m = 1.0f / (f < 2 ? ax : f < 4 ? ay : az);
    switch (f) {
        case 0: *u = -d.z * m; *v = d.y * m; break;
        case 1: *u = d.z * m;  *v = d.y * m; break;
        case 2: *u = d.x * m;  *v = -d.z * m; break;
        case 3: *u = d.x * m;  *v = d.z * m; break;
        case 4: *u = d.x * m;  *v = d.y * m; break;
        default: *u = -d.x * m; *v = d.y * m; break;
    }
    return f;
}

float planet_height(const Planet *p, V3 d) {
    float u, v;
    int f = face_of(d, &u, &v), n = p->h->n;
    u = (WARP(u) + 1) * .5f * n;
    v = (WARP(v) + 1) * .5f * n;
    int i = (int)u, j = (int)v;
    if (i < 0) i = 0; else if (i >= n) i = n - 1;
    if (j < 0) j = 0; else if (j >= n) j = n - 1;
    u -= i; v -= j;
    const uint16_t *h = p->height + (f * (n + 1) + j) * (n + 1) + i;
    float a = h[0] + (h[1] - h[0]) * u, b = h[n + 1] + (h[n + 2] - h[n + 1]) * u;
    return (a + (b - a) * v) * (1.0f / 2048) - 8.0f;
}

Xf xf_make(V3 pos, V3 up, V3 fwd) {
    Xf m;
    m.u = up;
    m.f = tangent(fwd, up);
    m.r = cross(up, m.f);
    m.p = pos;
    return m;
}

Xf xf_child(const Xf *m, float x, float y, float z, float rx, float rz) {
    Xf c;
    c.p = xf_pt(m, x, y, z);
    c.r = m->r; c.u = m->u; c.f = m->f;
    if (rx != 0) {
        float s = sinf(rx), k = cosf(rx);
        c.u = add(mul(m->u, k), mul(m->f, s));
        c.f = sub(mul(m->f, k), mul(m->u, s));
    }
    if (rz != 0) {
        float s = sinf(rz), k = cosf(rz);
        V3 r = c.r, u = c.u;
        c.r = add(mul(r, k), mul(u, s));
        c.u = sub(mul(u, k), mul(r, s));
    }
    return c;
}
