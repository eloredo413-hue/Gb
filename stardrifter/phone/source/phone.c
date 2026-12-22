// Stardrifter for phones: the shared game compiled to WebAssembly. site/render.js draws what it asks for, site/main.js feeds it input.
#define PHONE
#define DEBUG
#include <stdlib.h>
#include <stdio.h>
#include "../../common/sphere.c"
#include "../../common/game.c"
#undef PI
#include "../../common/ui.c"
#define JS(n) __attribute__((import_module("env"), import_name(#n)))
#define OUT(n) __attribute__((export_name(#n)))

int TOP_W = 320;
// ------------------------------------------------------------------ calls that JavaScript handles
JS(begin) void js_begin(const Camera *c, const Env *e);
JS(sky) void js_sky(uint32_t top, uint32_t haze);
JS(model) void js_model(int id, const Xf *m, float s, int flags, float alpha);
JS(globe) void js_globe(int i, float x, float y, float z, float r);
JS(terrain) void js_terrain(int i, float alt);
JS(fx) void js_fx(float x, float y, float z, float size, int fx, uint32_t rgb, float a);
JS(quad) void js_quad(float x, float y, float z, float ux, float uy, float uz, float size, int fx, uint32_t rgb, float a);
JS(streak) void js_streak(float ax, float ay, float az, float bx, float by, float bz, float w, uint32_t rgb, float a);
JS(planet) void js_planet(int i);
JS(ready) int js_ready(void);
JS(music) void js_music(int id);
JS(sfx) void js_sfx(int id);
JS(loop) void js_loop(int on);
JS(load) int js_load(void *p, int n);
JS(save) void js_save(const void *p, int n);

void r_begin(const Camera *c, const Env *e) { js_begin(c, e); }
void r_sky(uint32_t top, uint32_t haze, V3 up) { js_sky(top, haze); }
void r_model(int id, const Xf *m, float s, int flags, float alpha) { js_model(id, m, s, flags, alpha); }
void r_globe(int i, V3 p, float r) { js_globe(i, p.x, p.y, p.z, r); }
void r_terrain(const Planet *p, int i, V3 up, float alt, float t) { js_terrain(i, alt); }
void r_water(const Planet *p, V3 up, float alt, float t) {}
void r_fx(V3 p, float s, int fx, uint32_t c, float a) { js_fx(p.x, p.y, p.z, s, fx, c, a); }
void r_quad(V3 p, V3 u, float s, int fx, uint32_t c, float a) { js_quad(p.x, p.y, p.z, u.x, u.y, u.z, s, fx, c, a); }
void r_streak(V3 a, V3 b, float w, uint32_t c, float al) { js_streak(a.x, a.y, a.z, b.x, b.y, b.z, w, c, al); }
void pl_load_planet(int i) { js_planet(i); }
bool pl_planet_ready(void) { return js_ready(); }
void a_music(int id) { js_music(id); }
void a_sfx(int id) { js_sfx(id); }
void a_loop(int on) { js_loop(on); }
bool sv_load(void *p, int n) { return js_load(p, n); }
void sv_save(const void *p, int n) { js_save(p, n); }
void d_target(int b) {}                              // menus and the heads-up display are made of HTML here
void d_rect(int x, int y, int w, int h, uint32_t c, int a) {}
void d_grad(int x, int y, int w, int h, uint32_t a, uint32_t b) {}
void d_text(int f, int x, int y, const char *s, uint32_t c) {}
void d_fx(int fx, float x, float y, float w, float h, uint32_t c, int a, float r) {}
void d_icon(int i, int x, int y, int s, bool sh) {}
void d_logo(int x, int y) {}
void d_globe(int x, int y) {}
int text_w(int f, const char *s) { return 0; }

// ------------------------------------------------------------------ planets
#define N 288
#define ROW (N + 1)
OUT(alloc) void *alloc(int n) { return malloc(n); }
OUT(add_planet) void add_planet(int i, void *data) { // heights arrive as plane-predicted residuals, low bytes then high bytes
    static uint8_t dummy[8];
    planet_parse(&planets[i], data, true);
    Planet *p = &planets[i];
    const uint8_t *lo = (const uint8_t *)p->height, *hi = lo + 6 * ROW * ROW;
    uint16_t *h = malloc(6 * ROW * ROW * 2);
    for (int f = 0, k = 0; f < 6; f++) for (int j = 0; j <= N; j++) for (int x = 0; x <= N; x++, k++) {
        int z = lo[k] | hi[k] << 8, r = (z >> 1) ^ -(z & 1);
        h[k] = r + (x ? h[k - 1] : 0) + (j ? h[k - ROW] : 0) - (x && j ? h[k - ROW - 1] : 0);
    }
    p->height = h; p->map = NULL; p->color = p->mat = dummy;
}
typedef struct { V3 p; int8_t n[3]; uint8_t ao; uint16_t u, v; } TV;
static TV face_v[ROW * ROW];
static float gx[ROW];
static V3 gdir(int f, int i, int j) {
    float u = gx[i], v = gx[j];
    return nrm(v3(FACES[f][0][0] + FACES[f][1][0] * u + FACES[f][2][0] * v, FACES[f][0][1] + FACES[f][1][1] * u + FACES[f][2][1] * v, FACES[f][0][2] + FACES[f][1][2] * u + FACES[f][2][2] * v));
}
typedef struct { V3 c; float r, lo, hi; V3 d; float ang; } Chunk;
#define NC 12
#define CE (N / NC)
static Chunk chunk[6 * NC * NC];
OUT(chunks) Chunk *chunks(void) { return chunk; }
OUT(build_face) TV *build_face(int i, int f) {
    const Planet *p = &planets[i];
    const uint16_t *H = p->height + f * ROW * ROW;
    float R = p->h->R;
    #define HT(a, b) (H[(b) * ROW + (a)] * (1.f / 2048) - 8)
    for (int j = 0; j <= N; j++) for (int x = 0; x <= N; x++) face_v[j * ROW + x].p = mul(gdir(f, x, j), R + HT(x, j));
    for (int j = 0; j <= N; j++) for (int x = 0; x <= N; x++) {
        TV *t = &face_v[j * ROW + x];
        V3 n, d = gdir(f, x, j);
        if (x > 0 && x < N && j > 0 && j < N) n = cross(sub(t[1].p, t[-1].p), sub(t[ROW].p, t[-ROW].p));
        else {                                       // edges look across to the neighbouring face so no seam shows
            V3 a = any_tangent(d), b = cross(d, a); float e = 2.f / N;
            V3 q[4] = { nrm(mad(d, a, e)), nrm(mad(d, a, -e)), nrm(mad(d, b, e)), nrm(mad(d, b, -e)) };
            for (int k = 0; k < 4; k++) q[k] = mul(q[k], R + planet_height(p, q[k]));
            n = cross(sub(q[0], q[1]), sub(q[2], q[3]));
        }
        n = nrm(n);
        if (dot(n, d) < 0) n = mul(n, -1);
        float avg = 0, h = HT(x, j);
        #define CL(v) ((v) < 0 ? 0 : (v) > N ? N : (v))
        static const signed char D[8][2] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } };
        for (int k = 0; k < 8; k++) avg += fmaxf(0, HT(CL(x + D[k][0] * 4), CL(j + D[k][1] * 4)) - h) * .5f + fmaxf(0, HT(CL(x + D[k][0] * 10), CL(j + D[k][1] * 10)) - h) * .26f;
        t->ao = clampf(1.02f - avg / 8 * .75f, .3f, 1) * 255;
        t->n[0] = n.x * 127; t->n[1] = n.y * 127; t->n[2] = n.z * 127;
        t->u = (float)x / N * 65535; t->v = (float)j / N * 65535;
    }
    for (int q = 0; q < NC * NC; q++) {
        int x0 = q % NC * CE, y0 = q / NC * CE;
        float lo = 1e9f, hi = -1e9f, r = 0;
        for (int b = 0; b <= CE; b++) for (int a = 0; a <= CE; a++) { float v = HT(x0 + a, y0 + b); lo = fminf(lo, v); hi = fmaxf(hi, v); }
        Chunk *c = &chunk[f * NC * NC + q];
        c->d = gdir(f, x0 + CE / 2, y0 + CE / 2);
        c->c = mul(c->d, R + (lo + hi) / 2);
        for (int b = 0; b <= CE; b += CE / 2) for (int a = 0; a <= CE; a += CE / 2) r = fmaxf(r, len(sub(face_v[(y0 + b) * ROW + x0 + a].p, c->c)));
        c->r = r + .3f; c->lo = lo; c->hi = hi; c->ang = 0;
    }
    return face_v;
}
OUT(indices) uint32_t *indices(int step, int *count) { // triangles of all chunks, one after another
    int n = CE / step, k = 0;
    uint32_t *o = malloc(6 * NC * NC * n * n * 24);
    for (int f = 0; f < 6; f++) for (int q = 0; q < NC * NC; q++) {
        int base = f * ROW * ROW + q / NC * CE * ROW + q % NC * CE;
        for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) {
            int a = base + (j * ROW + i) * step, b = a + step, d = a + step * ROW, e = d + step;
            o[k++] = a; o[k++] = b; o[k++] = e; o[k++] = a; o[k++] = e; o[k++] = d;
        }
    }
    *count = k;
    return o;
}
OUT(release) void release(void *p) { free(p); }

// ------------------------------------------------------------------ grass: blades scattered over one patch of G_CELL x G_CELL terrain squares
#define G_CELL 8
typedef struct { V3 p; uint16_t u, v; uint8_t yaw, size, rnd, face; } Blade;
static Blade blades[4096];
OUT(blade_buf) Blade *blade_buf(void) { return blades; }
OUT(grass) int grass(int i, int f, int cx, int cy, int want) {
    const Planet *p = &planets[i];
    const uint16_t *H = p->height + f * ROW * ROW;
    float R = p->h->R, sea = p->h->sea;
    int n = 0;
    uint32_t s = (f * 73856093u) ^ (cx * 19349663u) ^ (cy * 83492791u) ^ 0x9e3779b9u;
    #define RN (s ^= s << 13, s ^= s >> 17, s ^= s << 5, (s >> 8) * (1.f / 16777216))
    for (int k = 0; k < 8; k++) RN;
    V3 mid = gdir(f, cx * G_CELL + G_CELL / 2, cy * G_CELL + G_CELL / 2);
    float keep[6]; int nk = 0; V3 kd[6];
    static const float RAD[6] = { 0, 4.1f, .95f, .95f, .95f, 2.4f };
    for (int k = 1; k < 6; k++) if (dot(mid, p->h->poi[k]) > cosf(8 / R)) { kd[nk] = p->h->poi[k]; keep[nk++] = cosf(RAD[k] / R); }
    for (int k = 0; k < want && k < 4096; k++) {
        float a = RN * G_CELL, b = RN * G_CELL, q = RN, w = RN, z = RN;
        int x = a, y = b;
        float fx = a - x, fy = b - y;
        x += cx * G_CELL; y += cy * G_CELL;
        const uint16_t *h = H + y * ROW + x;
        float h00 = h[0], h10 = h[1], h01 = h[ROW], h11 = h[ROW + 1];
        float ht = (fx > fy ? h00 + (h10 - h00) * fx + (h11 - h10) * fy : h00 + (h01 - h00) * fy + (h11 - h01) * fx) / 2048 - 8;
        if (ht < sea + .4f || fabsf(h11 - h00) + fabsf(h10 - h01) > 2048 * .62f) continue;
        V3 d0 = gdir(f, x, y), d1 = gdir(f, x + 1, y), d2 = gdir(f, x, y + 1), d3 = gdir(f, x + 1, y + 1);
        V3 d = nrm(mix(mix(d0, d1, fx), mix(d2, d3, fx), fy));
        bool bad = false;
        for (int j = 0; j < nk; j++) bad |= dot(d, kd[j]) > keep[j];
        if (bad) continue;
        Blade *o = &blades[n++];
        o->p = mul(d, R + ht); o->u = (x + fx) / N * 65535; o->v = (y + fy) / N * 65535;
        o->yaw = q * 255; o->size = w * 255; o->rnd = z * 255; o->face = f;
    }
    return n;
}
OUT(cell_of) int cell_of(float x, float y, float z) { // terrain square under a direction, packed face:row:column
    float u, v;
    int f = face_of(v3(x, y, z), &u, &v), i = (WARP(u) + 1) * .5f * N, j = (WARP(v) + 1) * .5f * N;
    return f << 20 | CL(j) << 10 | CL(i);
}

// ------------------------------------------------------------------ game
OUT(init) void init(void) { for (int i = 0; i <= N; i++) gx[i] = grid_unwarp(i * 2.f / N - 1); game_init(); }
OUT(step) void step(float dt, int held, float ax, float ay, float yaw, float pitch, int scan) {
    in.down = held & ~in.held; in.held = held;
    in.ax = ax; in.ay = ay; in.cx = 0;
    G.scanhold = scan;
    if (G.state == ST_GROUND && G.shardt <= 0) { G.cam = turn(G.cam, G.up, -yaw); cam_pitch = clampf(cam_pitch + pitch, -.75f, .85f); }
    if (G.state != ST_GROUND) cam_pitch = 0;
    debug_step();
    // slow phones: several even steps of about 1/60 s, so speed and camera do not depend on how long the last frame took
    int n = (int)(dt * 60 + .5f); if (n < 1) n = 1; if (n > 8) n = 8;
    for (int i = 0; i < n; i++) { game_update(dt / n); in.down = 0; }
}
OUT(draw) void draw(float k) { view_k = k; game_draw(); }
OUT(start) void start(int fresh) { G.pylont = 0; start_game(fresh); }
OUT(course) void course(int t) { set_course(t); }
OUT(autopilot) void autopilot(int on) { if (G.target >= 0) { G.autop = on; a_sfx(on ? SFX_BOOST : SFX_BACK); } }
OUT(buy) int buy(int i) {
    if (G.sv.upgrades >> i & 1) return 0;
    if (G.sv.lumens < UPINFO[i].cost) { a_sfx(SFX_DENY); return 0; }
    G.sv.lumens -= UPINFO[i].cost; G.sv.upgrades |= 1 << i;
    a_sfx(SFX_BUY); toast(ICON_SHIP, UPINFO[i].name, "Installed!"); save();
    return 1;
}
OUT(blip) void blip(int id) { a_sfx(id); }
OUT(to_title) void to_title(void) { save(); a_loop(0); G.state = ST_TITLE; G.st = 0; G.fade = 1; load_near(0); a_music(MUS_TITLE); }
OUT(debug) void debug(int c, float yaw) { dbg_yaw = yaw; dbg_cmd = c; }
OUT(text) const char *text(int kind, int a, int b, int c) {
    switch (kind) {
        case 0: return PINFO[a].name;
        case 1: return PINFO[a].tag;
        case 2: return LOGTXT[a][b][c];
        case 3: return b ? UPINFO[a].desc : UPINFO[a].name;
        case 4: return INTRO[a][b];
        case 5: return G.toast;
        case 6: return G.toast2;
        case 7: return G.hint;
        default: return CREDITS[a];
    }
}
static float st[256];
static void put3(int i, V3 v) { st[i] = v.x; st[i + 1] = v.y; st[i + 2] = v.z; }
OUT(state) float *state(void) {
    const Save *s = &G.sv;
    float v[] = { G.state, G.near, G.hp, G.fuel, G.heat, s->lumens, G.speed, G.scan, G.scanp, G.target, G.autop, G.toast_t, G.toast_icon, G.flash, G.flashc, G.fade,
        s->shards, s->upgrades, s->visited, s->magic != 0, G.pylont, G.st, G.t, G.boost, G.pulse, G.shardt, G.hurt, G.swim, G.jetting, has(UP_SCAN) };
    memcpy(st, v, sizeof v);
    for (int i = 0; i < 6; i++) { st[32 + i] = s->pylons[i]; st[38 + i] = s->log[i]; st[44 + i] = s->crystals[i]; st[50 + i] = planets[i].h->ncrystals; put3(130 + i * 3, planets[i].h->pos); }
    for (int i = 0; i < 6; i++) st[56 + i] = i < UP_COUNT ? UPINFO[i].cost : 0;
    put3(62, G.pos); put3(65, G.up); put3(68, G.cam); put3(71, G.face); put3(74, sub(G.spos, origin())); put3(77, G.scanpos); put3(80, G.sf); put3(83, G.spos); put3(86, GATE); put3(89, G.look);
    if (G.near >= 0) {
        const PlanetHdr *h = cur()->h;
        st[92] = h->R; st[93] = h->sea; put3(94, h->sun);
        for (int i = 0; i < 6; i++) put3(100 + i * 3, mul(h->poi[i], ground_r(h->poi[i])));
        for (int k = 0; k < h->ncrystals && k < 24; k++) put3(150 + k * 3, cur()->crystals[k]);
    }
    return st;
}
OUT(planet_data) const void *planet_data(int i, int what) { return what ? (const void *)planets[i].props : planets[i].h; }
OUT(info) uint32_t info(int i, int k) { const uint32_t v[] = { PINFO[i].sky, PINFO[i].haze, PINFO[i].dusk, PINFO[i].night, PINFO[i].atmo, PINFO[i].sea }; return v[k]; }
OUT(ground_at) float ground_at(int i, float x, float y, float z) { return planets[i].h->R + planet_height(&planets[i], nrm(v3(x, y, z))); }

// ------------------------------------------------------------------ tileable 64^3 noise for clouds, nebulae and water: billowy, cellular, smooth
static float hash3(int x, int y, int z, int s) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + s * 1274126177u; h = (h ^ h >> 13) * 1274126177u; return ((h ^ h >> 16) & 0xffffff) * (1.f / 16777216); }
static float cell(float x, float y, float z, int f) {
    x *= f; y *= f; z *= f;
    int i = x, j = y, k = z; float best = 9;
    for (int c = -1; c < 2; c++) for (int b = -1; b < 2; b++) for (int a = -1; a < 2; a++) {
        int p = (i + a + f) % f, q = (j + b + f) % f, r = (k + c + f) % f;
        float dx = i + a + hash3(p, q, r, 1) - x, dy = j + b + hash3(p, q, r, 2) - y, dz = k + c + hash3(p, q, r, 3) - z;
        best = fminf(best, dx * dx + dy * dy + dz * dz);
    }
    return 1 - clampf(sqrtf(best), 0, 1);
}
static float vnoise(float x, float y, float z, int f, int s) {
    x *= f; y *= f; z *= f;
    int i = x, j = y, k = z; float u = x - i, v = y - j, w = z - k, o = 0;
    u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w);
    for (int c = 0; c < 8; c++) o += hash3((i + (c & 1)) % f, (j + (c >> 1 & 1)) % f, (k + (c >> 2)) % f, s) * (c & 1 ? u : 1 - u) * (c & 2 ? v : 1 - v) * (c & 4 ? w : 1 - w);
    return o;
}
OUT(noise) uint8_t *noise(void) {
    static uint8_t o[64 * 64 * 64 * 4];
    uint8_t *q = o;
    for (int k = 0; k < 64; k++) for (int j = 0; j < 64; j++) for (int i = 0; i < 64; i++, q += 4) {
        float x = i / 64.f, y = j / 64.f, z = k / 64.f;
        float s = vnoise(x, y, z, 4, 11) * .55f + vnoise(x, y, z, 8, 12) * .28f + vnoise(x, y, z, 16, 13) * .17f;
        float c = cell(x, y, z, 5) * .62f + cell(x, y, z, 11) * .38f;
        q[0] = clampf(s * .62f + c * .55f - .1f, 0, 1) * 255;
        q[1] = c * 255; q[2] = s * 255; q[3] = vnoise(x, y, z, 32, 14) * 255;
    }
    return o;
}
OUT(land_heights) void land_heights(int i, uint8_t *rgba, int n) { // heights go into the alpha channel of the six 512x512 colour maps
    const uint16_t *H = planets[i].height;
    for (int f = 0; f < 6; f++) for (int y = 0; y < n; y++) for (int x = 0; x < n; x++, rgba += 4)
        rgba[3] = clampf((H[(f * ROW + (int)((y + .5f) / n * ROW)) * ROW + (int)((x + .5f) / n * ROW)] * (1.f / 2048) - 8 + 4.5f) / 17.5f, 0, 1) * 255;
}
