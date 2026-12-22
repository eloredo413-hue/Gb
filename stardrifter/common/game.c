// Stardrifter gameplay: flying, landing, walking around tiny planets, scanning, and the 3D scene.
#include <stdio.h>
#include "game.h"

Game G;
Input in;
#define PI 3.14159265f
#define SAVE_MAGIC 0x53445246
#ifdef PHONE
#define VERDARA_TIP "Fly close, then tap Land"
#else
#define VERDARA_TIP "Fly close, then press X to land"
#endif
static const V3 GATE = { 0, 420, 0 };
#ifdef PHONE                                         // a wide screen, long view distances and a camera that also looks up and down
static float view_k = 1.3f, cam_pitch;
#define VIEWD(x) ((x) * 2.6f)
#else
#define view_k .95f
#define VIEWD(x) (x)
#endif

const PlanetInfo PINFO[NPLANETS] = {
    { "VERDARA", "The Garden World", 0x3f8fe0, 0xc4eaf2, 0xff9a60, 0x070b22, 0x7fd0ff, 0x3a9cd0, MUS_LUSH },
    { "DUNETH", "Sea of Sand", 0xd98a4a, 0xffe0a8, 0xff7038, 0x140b22, 0xffc080, 0xd9a45b, MUS_DRY },
    { "GLACIUS", "The Frozen Crown", 0x5aa8e8, 0xecf8ff, 0xffb0b8, 0x081030, 0xc0ecff, 0xb4e0f2, MUS_COLD },
    { "MYCELIA", "The Glowing Mire", 0x6a3ab0, 0xe09ae4, 0xff70a0, 0x150a2c, 0xd080ff, 0x6a48a8, MUS_ODD },
    { "PYROS", "Heart of Fire", 0x5a2020, 0xe0743a, 0xff4a18, 0x1c0812, 0xff8040, 0xffffff, MUS_FIRE },
    { "AQUARIS", "A Thousand Isles", 0x20a0d8, 0xd4fff4, 0xffa070, 0x04122a, 0x70ffe8, 0x28b4c4, MUS_TIDE },
};

// ------------------------------------------------------------------ helpers
static uint32_t rng = 0x1234567;
static uint32_t rnd(void) { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }
static float rf(float a, float b) { return a + (b - a) * (rnd() & 0xffff) * (1.0f / 65536); }
int count_bits(uint32_t v) { int n = 0; for (; v; v &= v - 1) n++; return n; }
static uint32_t mixc(uint32_t a, uint32_t b, float t) {
    int k = (int)(clampf(t, 0, 1) * 256);
    uint32_t rb = ((a & 0xff00ff) * (256 - k) + (b & 0xff00ff) * k) >> 8 & 0xff00ff;
    uint32_t g = ((a & 0xff00) * (256 - k) + (b & 0xff00) * k) >> 8 & 0xff00;
    return rb | g;
}
static V3 any_tangent(V3 up) { return tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up); }
static const Planet *cur(void) { return &planets[G.near]; }
static bool has(int up) { return G.sv.upgrades >> up & 1; }
bool planet_done(int i) { return G.sv.shards >> i & 1; }
static float ground_r(V3 dir) { return cur()->h->R + planet_height(cur(), dir); }
static V3 origin(void) { return G.near >= 0 ? cur()->h->pos : v3(0, 0, 0); }

static uint32_t checksum(const Save *s) {
    const uint8_t *p = (const uint8_t *)s;
    uint32_t h = 2166136261u;
    for (unsigned i = 0; i < sizeof(Save) - 4; i++) h = (h ^ p[i]) * 16777619u;
    return h;
}
static void save(void) { G.sv.sum = checksum(&G.sv); sv_save(&G.sv, sizeof(Save)); }

void toast(int icon, const char *a, const char *b) {
    snprintf(G.toast, sizeof G.toast, "%s", a);
    snprintf(G.toast2, sizeof G.toast2, "%s", b);
    G.toast_icon = icon;
    G.toast_t = 3.6f;
}

static void part(V3 pos, V3 vel, float life, float size, uint32_t rgb, int fx) {
    Particle *p = &G.part[G.npart];
    G.npart = (G.npart + 1) % MAXPART;
    p->pos = pos; p->vel = vel; p->life = p->max = life; p->size = size; p->rgb = rgb; p->fx = fx;
}
static V3 rv(float s) { return v3(rf(-s, s), rf(-s, s), rf(-s, s)); }
static void burst(V3 pos, V3 up, int n, uint32_t rgb, int fx, float sp, float size) {
    while (n--) part(pos, mad(rv(sp), up, sp * .7f), rf(.5f, 1.1f), size * rf(.6f, 1.2f), rgb, fx);
}

// ------------------------------------------------------------------ setup
static void near_props_reset(void);
static void load_near(int i) {
    if (G.near == i) return;
    G.near = i;
    G.scan = -1;
    near_props_reset();
    const Planet *p = cur();
    G.ncr = p->h->nspawns < 24 ? p->h->nspawns : 24;
    for (int k = 0; k < G.ncr; k++) {
        Creature *c = &G.cr[k];
        memset(c, 0, sizeof *c);
        c->dir = p->spawns[k].dir;
        c->species = p->spawns[k].kind;
        c->fwd = turn(any_tangent(c->dir), c->dir, rf(0, 6.28f));
        c->timer = rf(1, 4);
        c->phase = rf(0, 6);
    }
    pl_load_planet(i);
}

static void place_ship_on(int i, V3 dir) {
    load_near(i);
    G.su = dir;
    G.sf = any_tangent(dir);
    G.spos = mad(cur()->h->pos, dir, ground_r(dir));
}

static void step_out(void) {
    const PlanetHdr *h = cur()->h;
    G.state = ST_GROUND; G.st = 0;
    V3 sp = sub(G.spos, h->pos);
    G.up = nrm(add(sp, add(mul(cross(G.sf, G.su), 3.0f), mul(G.sf, 1.0f))));
    G.alt = ground_r(G.up);
    G.pos = mul(G.up, G.alt);
    G.face = tangent(G.sf, G.up);
    G.cam = G.face;
    G.vy = 0; G.fuel = 1; G.heat = 0; G.hp = 5; G.ground = true;
    G.eye = mad(mad(G.pos, G.up, 3), G.cam, -6);
    G.look = G.pos; G.cup = G.up;
    a_music(PINFO[G.near].music);
    ui_dirty = true;
}

void game_init(void) {
    memset(&G, 0, sizeof G);
    G.near = -1;
    G.scan = -1;
    G.target = -1;
    if (!sv_load(&G.sv, sizeof(Save)) || G.sv.magic != SAVE_MAGIC || G.sv.sum != checksum(&G.sv)) memset(&G.sv, 0, sizeof(Save));
    G.state = ST_TITLE;
    load_near(0);
    a_music(MUS_TITLE);
    ui_init();
}

void start_game(bool fresh) {
    if (fresh) { memset(&G.sv, 0, sizeof(Save)); G.sv.magic = SAVE_MAGIC; }
    G.fade = 1;
    place_ship_on(G.sv.where < NPLANETS ? G.sv.where : 0, planets[G.sv.where < NPLANETS ? G.sv.where : 0].h->poi[POI_START]);
    if (fresh) {
        G.state = ST_INTRO; G.st = 0;
        G.spos = mad(cur()->h->pos, nrm(v3(.2f, .5f, 1)), cur()->h->R * 3.2f);
        G.sf = nrm(sub(cur()->h->pos, G.spos)); G.su = v3(0, 1, 0);
        a_music(MUS_SPACE);
    } else step_out();
    ui_dirty = true;
}

// ------------------------------------------------------------------ props close to the player (refreshed a few times a second)
#ifdef PHONE
#define MAXNEAR 96
#else
#define MAXNEAR 40
#endif
static struct { V3 pos; float r; int prop; } nearp[MAXNEAR];
static int nnear, nscan;
static void near_props_reset(void) { nnear = nscan = 0; }

static float solid_radius(const Prop *p) {
    float s = p->scale * (1.0f / 64);
    switch (p->model) {
        case M_ROCK: case M_ROCK_RED: case M_ICE_ROCK: case M_ROCK_MOSS: case M_ROCK_DARK: case M_SHELL_ROCK: return .85f * s;
        case M_VENT: case M_BASALT: return .9f * s;
        default: return .38f * s;
    }
}

int log_model(int planet, int slot) {
    return slot < 3 ? SPECIES[planet][slot].body : slot < 6 ? FLORA[planet][slot - 3] : M_MARK0 + planet;
}

static void refresh_near(void) {
    static int at;
    const Planet *p = cur();
    int np = p->h->nprops, stepn = np / 6 + 1;
    float lim = cosf(13.0f / p->h->R);
    if (at >= np) { at = 0; }
    if (at == 0) nscan = 0;
    for (int k = 0; k < stepn && at < np; k++, at++) {
        const Prop *q = &p->props[at];
        if (q->model >= M_TUFT0 && q->model <= M_TUFT4) continue;
        if (dot(q->dir, G.up) < lim || nscan >= MAXNEAR) continue;
        nearp[nscan].pos = mul(q->dir, ground_r(q->dir));
        nearp[nscan].r = q->solid == 1 ? solid_radius(q) : 0;
        nearp[nscan++].prop = at;
    }
    if (nscan > nnear || at >= np) nnear = nscan;
}

// ------------------------------------------------------------------ scanning
static void find_scan(void) {
    float range = has(UP_SCAN) ? 17 : 10, best = 1e9f;
    int id = -1, log = G.sv.log[G.near];
    V3 bp = G.pos;
    for (int k = 0; k < G.ncr; k++) {
        Creature *c = &G.cr[k];
        if (log >> c->species & 1) continue;
        V3 q = mul(c->dir, c->alt + .6f), d = sub(q, G.pos);
        float l = len(d);
        if (l < range && dot(d, G.cam) > -1.5f && l < best) { best = l; id = c->species; bp = q; }
    }
    for (int k = 0; k < nnear; k++) {
        int m = cur()->props[nearp[k].prop].model;
        for (int s = 0; s < 3; s++) if (FLORA[G.near][s] == m && !(log >> (s + 3) & 1)) {
            V3 q = mad(nearp[k].pos, G.up, .8f), d = sub(q, G.pos);
            float l = len(d) + 1;
            if (l < range && dot(d, G.cam) > -1.5f && l < best) { best = l; id = s + 3; bp = q; }
        }
    }
    if (!(log >> 6 & 1)) {
        V3 d = cur()->h->poi[POI_MARK], q = mul(d, ground_r(d) + 2.5f);
        float l = len(sub(q, G.pos));
        if (l < range + 5 && l < best + 5) { id = 6; bp = q; }
    }
    if (id != G.scan) G.scanp = 0;
    G.scan = id;
    G.scanpos = bp;
}

static void discover(int slot) {
    char b[48];
    G.sv.log[G.near] |= 1 << slot;
    G.sv.lumens += slot == 6 ? 10 : 4;
    snprintf(b, sizeof b, "%s  +%d lumens", slot < 3 ? "New creature!" : slot < 6 ? "New plant!" : "Landmark found!", slot == 6 ? 10 : 4);
    toast(G.near * 7 + slot, LOGTXT[G.near][slot][0], b);
    if (G.sv.log[G.near] == 127) { G.sv.lumens += 15; toast(ICON_PLANET + G.near, "SURVEY COMPLETE!", "All life logged  +15 lumens"); }
    a_sfx(SFX_FOUND);
    burst(G.scanpos, G.up, 10, 0x7affe0, FX_SPARK, 2.2f, .5f);
    G.scan = -1; G.scanp = 0;
    save();
    ui_dirty = true;
}

// ------------------------------------------------------------------ animals
static void hurt(int n, V3 from) {
    if (G.hurt > 0 || G.shardt > 0) return;
    G.hp -= n;
    G.hurt = 1.3f;
    G.flash = .5f; G.flashc = 0xff3020;
    a_sfx(SFX_HURT);
    G.vy = 5; G.ground = false;
    G.pos = mad(G.pos, tangent(sub(G.pos, from), G.up), .6f);
}

static void creatures_update(float dt) {
    const Planet *p = cur();
    float R = p->h->R, far = cosf(30.0f / R);
    bool lava = G.near == 4;
    for (int i = 0; i < G.ncr; i++) {
        Creature *c = &G.cr[i];
        if (dot(c->dir, G.up) < far) { if (c->alt == 0) c->alt = ground_r(c->dir); continue; }
        const Species *s = &SPECIES[G.near][c->species];
        V3 to = sub(G.pos, mul(c->dir, c->alt));
        float d = len(to);
        c->timer -= dt;
        bool hound = G.near == 4 && c->species == 0;
        if (c->state == C_STUN) { if (c->timer <= 0) c->state = C_IDLE, c->timer = 1; }
        else if (hound && d < 9 && d > .2f && G.state == ST_GROUND) { if (c->state != C_CHASE) a_sfx(SFX_GROWL); c->state = C_CHASE; }
        else if (s->kind == 1 && d < 4.5f && c->state != C_FLEE) { c->state = C_FLEE; c->timer = rf(1.5f, 3); a_sfx(SFX_CHIRP); }
        else if (c->timer <= 0) {
            c->state = c->state == C_IDLE || s->kind == 2 ? C_WANDER : C_IDLE;
            c->timer = rf(1.5f, 5);
            if (c->state == C_WANDER) c->fwd = turn(c->fwd, c->dir, rf(-1.2f, 1.2f));
        }
        float v = s->speed;
        if (c->state == C_IDLE || c->state == C_STUN) v = 0;
        if (c->state == C_FLEE) { v *= 1.4f; c->fwd = tangent(mix(c->fwd, mul(to, -1 / (d + .1f)), 6 * dt), c->dir); }
        if (c->state == C_CHASE) {
            c->fwd = tangent(mix(c->fwd, mul(to, 1 / (d + .1f)), 5 * dt), c->dir);
            v *= 1.45f;
            if (d > 11) c->state = C_IDLE;
            if (d < 1.2f) { hurt(1, mul(c->dir, c->alt)); c->state = C_IDLE; c->timer = 1.2f; }
        }
        c->spd += (v - c->spd) * clampf(6 * dt, 0, 1);
        if (s->kind == 2) {
            c->fwd = turn(c->fwd, c->dir, .35f * dt * (i & 1 ? 1 : -1));
            float g = fmaxf(ground_r(c->dir), R + p->h->sea) + 2.6f + .6f * sinf(G.t * .9f + i);
            c->alt = c->alt == 0 ? g : c->alt + (g - c->alt) * clampf(2 * dt, 0, 1);
        }
        if (c->spd > .02f) {
            V3 nd = nrm(mad(c->dir, c->fwd, c->spd * dt / R));
            if (s->kind != 2) {
                float g0 = ground_r(c->dir), g1 = ground_r(nrm(mad(c->dir, c->fwd, .8f / R)));
                if (g1 < R + p->h->sea + (lava ? .5f : .25f) || fabsf(g1 - g0) > .75f) {
                    c->fwd = turn(c->fwd, c->dir, 3.2f * dt * (i & 1 ? 1 : -1));
                    nd = c->dir;
                }
            }
            c->dir = nd;
            c->fwd = tangent(c->fwd, nd);
        }
        c->phase += dt * (s->kind == 2 ? 5 : 2.2f + c->spd * 3.2f);
        if (s->kind != 2) {
            float g = ground_r(c->dir);
            if (s->kind == 1 && c->spd > .3f) g += fabsf(sinf(c->phase)) * .55f;
            c->alt = g;
        }
    }
}

// ------------------------------------------------------------------ on foot
static float floor_r(V3 dir) {
    const PlanetHdr *h = cur()->h;
    float r = ground_r(dir), sea = h->R + h->sea;
    if (G.near == 2) r = fmaxf(r, sea);
    float c = dot(dir, h->poi[POI_TEMPLE]);
    if (c > .98f) {
        float d = acosf(clampf(c, -1, 1)) * h->R;
        if (d < 3.3f) r += .44f; else if (d < 3.9f) r += .22f;
    }
    return r;
}

static void push_out(V3 c, float r) {
    V3 d = sub(G.pos, c);
    d = mad(d, G.up, -dot(d, G.up));
    float l2 = dot(d, d);
    if (l2 < r * r && l2 > 1e-5f) { float l = sqrtf(l2); G.pos = mad(G.pos, d, (r - l) / l); }
}

static void die(void) {
    G.hp = 5; G.heat = 0; G.fade = 1;
    toast(ICON_HERO, "RESCUED!", "Your ship beamed you back");
    a_sfx(SFX_BACK);
    int m = G.near;
    step_out();
    G.near = m;
}

static void begin_takeoff(void) {
    G.state = ST_TAKEOFF; G.st = 0;
    G.speed = 0; G.autop = 0;
    a_loop(0);
    a_sfx(SFX_BOOST);
    G.sv.where = G.near;
    save();
    ui_dirty = true;
}

static void ground_update(float dt) {
    const Planet *p = cur();
    const PlanetHdr *h = p->h;
    float R = h->R;
    if (G.hurt > 0) G.hurt -= dt;
    if (G.pulse > 0) G.pulse -= dt * 1.6f;
    refresh_near();
    creatures_update(dt);

    if (G.shardt > 0) {                              // shard fanfare
        G.shardt -= dt;
        G.cam = turn(G.cam, G.up, .9f * dt);
        if (rnd() % 3 == 0) part(mad(G.pos, G.up, 2.2f), add(rv(1.6f), G.up), .9f, .4f, 0xffe070, FX_SPARK);
        if (G.shardt <= 0) {
            int n = count_bits(G.sv.shards);
            if (n == 6) toast(ICON_GATE, "THE STAR GATE AWAKENS", "Fly to it on the star map!");
            else { char b[40]; snprintf(b, sizeof b, "%d of 6 found", n); toast(ICON_SHARD, "STAR SHARD!", b); }
            ui_dirty = true;
        }
        goto camera;
    }

    // --- movement
    if (in.held & K_L) G.cam = turn(G.cam, G.up, 2.3f * dt);
    if (in.held & K_R) G.cam = turn(G.cam, G.up, -2.3f * dt);
    if (in.cx != 0) G.cam = turn(G.cam, G.up, -in.cx * 2.6f * dt);
    float mag = clampf(sqrtf(in.ax * in.ax + in.ay * in.ay), 0, 1);
    float want = mag * (has(UP_BOOTS) ? 7.8f : 5.8f) * (G.swim ? .6f : 1);
    G.speedh += (want - G.speedh) * clampf(9 * dt, 0, 1);
    if (mag > .15f) {
        V3 right = cross(G.cam, G.up);
        V3 dir = nrm(add(mul(G.cam, in.ay), mul(right, in.ax)));
        G.face = tangent(mix(G.face, dir, clampf(11 * dt, 0, 1)), G.up);
        // let the camera drift in behind the player
        float side = dot(right, G.face) * in.ax * in.ax;
        G.cam = turn(G.cam, G.up, -side * 1.1f * dt);
    }
    if (G.speedh > .1f) {
        float stp = G.speedh * dt, here = G.alt;
        for (int k = 0; k < 3; k++) {                // try straight ahead, then slide along slopes
            V3 d = k == 0 ? G.face : turn(G.face, G.up, k == 1 ? .95f : -.95f);
            float s = k ? stp * .55f : stp;
            V3 np = mad(G.pos, d, s), look = nrm(mad(np, d, .35f));
            if (floor_r(look) - here > (s + .35f) * 1.25f + .28f) continue;
            G.pos = np;
            break;
        }
        for (int k = 0; k < nnear; k++) if (nearp[k].r > 0) {
            V3 d = sub(G.pos, nearp[k].pos);
            if (dot(d, d) < 6) push_out(nearp[k].pos, nearp[k].r + .32f);
        }
        for (int k = 0; k < 3; k++) push_out(mul(h->poi[POI_PYLON + k], G.alt), 1.35f);
        push_out(mul(h->poi[POI_MARK], G.alt), G.near == 1 || G.near == 4 ? 2.6f : 1.6f);
        push_out(mul(h->poi[POI_TEMPLE], G.alt), G.sv.pylons[G.near] == 7 ? 1.0f : 1.9f);
        push_out(sub(G.spos, h->pos), 1.9f);
    }
    V3 nu = nrm(G.pos);
    G.up = nu;
    G.face = tangent(G.face, nu);
    G.cam = tangent(G.cam, nu);

    float fl = floor_r(nu), sea = R + h->sea;
    bool wet = G.near != 2 && fl < sea - .45f;
    if (wet) fl = sea - (G.near == 4 ? .1f : .55f);
    bool was = G.ground;
    if ((in.down & K_A) && (G.ground || G.swim)) { G.vy = 6.6f; G.ground = false; a_sfx(SFX_JUMP); burst(G.pos, G.up, 4, 0xe8e0d0, FX_PUFF, .45f, .4f); }
    else if (!G.ground && (in.held & K_A) && G.fuel > 0 && G.vy < 3.4f) {
        if (!G.jetting) a_loop(1);
        G.jetting = true;
        G.vy += 30 * dt;
        if (G.vy > 4.2f) G.vy = 4.2f;
        G.fuel -= dt / (has(UP_JET) ? 2.6f : 1.1f);
        V3 back = mad(mad(G.pos, G.up, .45f), G.face, -.32f);
        part(mad(back, cross(G.up, G.face), rf(-.15f, .15f)), mad(rv(.3f), G.up, -3.2f), .35f, .38f, rnd() & 1 ? 0xffb050 : 0x7ae8ff, FX_GLOW);
    } else if (G.jetting) { G.jetting = false; a_loop(0); }
    G.vy -= 15 * dt;
    G.alt += G.vy * dt;
    if (G.alt <= fl || (was && G.alt - fl < .32f && G.vy <= 0)) {
        if (!was && G.vy < -5) { a_sfx(wet ? SFX_SPLASH : SFX_STEP); burst(mul(nu, fl), nu, 5, wet ? 0xd8f4ff : 0xe0d4c0, FX_PUFF, .55f, .5f); }
        G.alt = fl; G.vy = 0; G.ground = true;
        if (G.jetting) { G.jetting = false; a_loop(0); }
    } else G.ground = false;
    G.swim = wet && G.alt < sea + .2f;
    if (G.ground) G.fuel = clampf(G.fuel + dt * 1.2f, 0, 1);
    G.pos = mul(nu, G.alt);
    if (wet && G.near == 4 && G.ground) { hurt(1, mad(G.pos, G.face, 1)); G.vy = 8.5f; }
    float ow = G.walk;
    G.walk += G.speedh * dt * 1.75f;
    if (G.ground && !G.swim && G.speedh > 2 && (int)(ow / PI) != (int)(G.walk / PI)) {
        a_sfx(SFX_STEP);
        part(mad(G.pos, G.up, .1f), mad(mul(G.up, .5f), G.face, -.6f), .45f, .35f, mixc(PINFO[G.near].haze, 0xffffff, .3f), FX_PUFF);
    }
    if (G.swim && G.speedh > 1 && (rnd() & 7) == 0) part(mul(nu, sea + .05f), mul(G.up, .4f), .6f, .5f, 0xffffff, FX_RING);

    // --- climate
    int need = G.near == 2 ? UP_COLD : G.near == 4 ? UP_HEAT : -1;
    if (need >= 0 && !has(need)) {
        float o = G.heat;
        G.heat += dt * .055f;
        if (o < .02f && G.heat >= .02f) toast(ICON_HEART, G.near == 2 ? "EXTREME COLD!" : "EXTREME HEAT!", G.near == 2 ? "You need Thermal Lining to stay" : "You need a Heat Shield to stay");
        if (G.heat > 1) { G.heat = .82f; hurt(1, mad(G.pos, G.face, 1)); }
    }
    if (G.hp <= 0) { die(); return; }

    // --- pickups
    uint32_t got = G.sv.crystals[G.near];
    for (int k = 0; k < h->ncrystals; k++) if (!(got >> k & 1) && dot(p->crystals[k], nu) > .996f) {
        V3 q = mul(p->crystals[k], ground_r(p->crystals[k]) + .5f), d = sub(q, G.pos);
        if (dot(d, d) < 1.7f) {
            G.sv.crystals[G.near] |= 1u << k;
            G.sv.lumens += 2;
            a_sfx(SFX_CRYSTAL);
            burst(q, nu, 8, 0x7af0ff, FX_SPARK, 2, .4f);
            if (count_bits(G.sv.crystals[G.near]) == h->ncrystals) toast(ICON_CRYSTAL, "ALL CRYSTALS FOUND!", PINFO[G.near].name);
            save();
            ui_dirty = true;
        }
    }
    // --- things to use
    G.hint[0] = 0;
    V3 ship = sub(G.spos, h->pos);
    V3 d = sub(ship, G.pos);
    if (dot(d, d) < 12) {
        strcpy(G.hint, "\1 Board ship");
        G.heat = 0;
        if (G.hp < 5) { G.hp = 5; a_sfx(SFX_HEAL); ui_dirty = true; }
        if (in.down & K_X) { begin_takeoff(); return; }
    }
    for (int k = 0; k < 3; k++) if (!(G.sv.pylons[G.near] >> k & 1) && dot(h->poi[POI_PYLON + k], nu) > .99f) {
        d = sub(mul(h->poi[POI_PYLON + k], G.alt), G.pos);
        if (dot(d, d) < 8) {
            strcpy(G.hint, "\1 Awaken pylon");
            if (in.down & K_X) {
                G.sv.pylons[G.near] |= 1 << k;
                G.sv.lumens += 5;
                G.flash = .5f; G.flashc = 0x7affe0;
                a_sfx(SFX_PYLON);
                burst(mul(h->poi[POI_PYLON + k], G.alt + 2.6f), nu, 20, 0x7affe0, FX_SPARK, 4, .7f);
                int n = count_bits(G.sv.pylons[G.near]);
                char b[40];
                snprintf(b, sizeof b, "%d of 3 are glowing", n);
                if (n == 3) toast(ICON_TEMPLE, "THE RUIN HAS OPENED", "Its seal is gone. Find the shard!");
                else toast(ICON_PYLON, "PYLON AWAKENED", b);
                save();
                ui_dirty = true;
            }
        }
    }
    if (dot(h->poi[POI_TEMPLE], nu) > .99f && !planet_done(G.near)) {
        d = sub(mul(h->poi[POI_TEMPLE], G.alt), G.pos);
        float l = dot(d, d);
        if (G.sv.pylons[G.near] == 7) {
            if (l < 3.2f) {
                G.sv.shards |= 1 << G.near;
                G.sv.lumens += 20;
                G.shardt = 4.6f;
                G.flash = 1; G.flashc = 0xfff0c0;
                a_loop(0); a_sfx(SFX_SHARD);
                save();
                ui_dirty = true;
            }
        } else if (l < 16 && !G.hint[0]) strcpy(G.hint, "Sealed. Awaken 3 pylons");
    }
    // --- pulse and scanner
    if ((in.down & K_B) && G.pulse <= 0) {
        G.pulse = 1;
        a_sfx(SFX_PULSE);
        for (int k = 0; k < G.ncr; k++) {
            Creature *c = &G.cr[k];
            if (len(sub(mul(c->dir, c->alt), G.pos)) < 5.5f) { c->state = C_STUN; c->timer = G.near == 4 && c->species == 0 ? 6 : 2.5f; burst(mul(c->dir, c->alt + 1), nu, 5, 0xffe070, FX_STAR, 1.6f, .6f); }
        }
    }
    static int tick;
    if (++tick % 7 == 0) find_scan();
    bool hold = (in.held & K_Y) || G.scanhold;
    if (hold && G.scan >= 0) {
        G.scanp += dt / .95f;
        if ((tick & 15) == 0) a_sfx(SFX_SCAN);
        if (G.scanp >= 1) discover(G.scan);
    } else G.scanp = 0;
    if (!G.hint[0] && G.scan >= 0 && !hold) strcpy(G.hint, "Hold \2 to scan");

    // --- weather
    if ((tick & 3) == 0) {
        V3 q = mad(mad(G.pos, G.cam, rf(0, 11)), cross(G.up, G.cam), rf(-8, 8));
        if (G.near == 2) part(mad(q, G.up, rf(3, 7)), mad(rv(.5f), G.up, -1.7f), 2.6f, .16f, 0xffffff, FX_DOT);
        if (G.near == 3) part(mad(q, G.up, rf(0, 3)), mad(rv(.25f), G.up, .35f), 2.6f, .3f, rnd() & 1 ? 0x7affe0 : 0xff9ae0, FX_GLOW);
        if (G.near == 4) part(mad(q, G.up, rf(-1, 2)), mad(rv(.5f), G.up, 1.3f), 2.0f, .26f, 0xff8a30, FX_GLOW);
        if (G.near == 1 && (tick & 7) == 0) part(mad(q, G.up, rf(.2f, 1.5f)), mul(cross(G.up, G.cam), 5), 1.4f, 1.1f, 0xffe0b0, FX_CLOUD);
        if (G.near == 0 && (tick & 31) == 0) part(mad(q, G.up, rf(1, 3)), mad(rv(.5f), G.up, -.35f), 2.8f, .2f, 0xffd0e0, FX_DOT);
        if (G.near == 5 && (tick & 31) == 0) part(mad(q, G.up, rf(.3f, 2)), rv(.2f), 1.6f, .35f, 0xffffff, FX_SPARK);
    }
camera:;
    float back = G.shardt > 0 ? 4.2f : 5.4f;
#ifdef PHONE
    float cp = cosf(cam_pitch + .23f), sp = sinf(cam_pitch + .23f);
    V3 eye = mad(mad(G.pos, G.up, 1.25f + sp * back * 1.03f), G.cam, -back * cp * 1.03f);
#else
    V3 eye = mad(mad(G.pos, G.up, 2.5f), G.cam, -back);
#endif
    V3 ed = nrm(eye);
    float er = len(eye), eg = fmaxf(ground_r(ed), R + h->sea) + .7f;
    if (er < eg) eye = mul(ed, eg);
    float k = clampf(9 * dt, 0, 1);
    // raise the camera when a hill would come between it and the astronaut
    V3 head = mad(G.pos, G.up, 1.3f);
    float lift = 0;
    for (int s = 1; s <= 4; s++) {
        float q = s * .25f;
        V3 m = mix(head, eye, q);
        float l = len(m), need = ground_r(mul(m, 1 / l)) + .35f + .25f * q - l;
        if (need > 0 && need / q > lift) lift = need / q;
    }
    if (lift > 7) lift = 7;
    eye = mad(eye, G.up, lift);
    G.eye = mix(G.eye, eye, k);
    G.look = mix(G.look, mad(mad(G.pos, G.up, 1.25f), G.cam, 1.2f), clampf(14 * dt, 0, 1));
    G.cup = nrm(mix(G.cup, G.up, k));
}

// ------------------------------------------------------------------ flying
static int nearest(V3 pos, float *dist) {
    int b = 0; float bd = 1e18f;
    for (int i = 0; i < NPLANETS; i++) { V3 d = sub(planets[i].h->pos, pos); float l = dot(d, d); if (l < bd) bd = l, b = i; }
    *dist = sqrtf(bd);
    return b;
}
static float ship_alt(void) { V3 q = sub(G.spos, cur()->h->pos); float l = len(q); return l - ground_r(mul(q, 1 / l)); }

static void ship_cam(float dt, float back, float upk, float stiff) {
    V3 rel = sub(G.spos, origin());
    V3 eye = mad(mad(rel, G.sf, -back), G.su, upk);
    if (G.near >= 0) {
        float er = len(eye);
        V3 ed = mul(eye, 1 / er);
        float g = ground_r(ed) + 1.2f;
        if (er < g) eye = mul(ed, g);
    }
    float k = clampf(stiff * dt, 0, 1);
    G.eye = mix(G.eye, eye, k);
    G.look = mix(G.look, mad(mad(rel, G.sf, 7), G.su, 1.2f), clampf(stiff * 1.6f * dt, 0, 1));
    G.cup = nrm(mix(G.cup, G.su, clampf(5 * dt, 0, 1)));
}

static void set_near(int i) {                        // keep the camera continuous when the origin moves
    V3 o = origin();
    load_near(i);
    V3 d = sub(o, origin());
    G.eye = add(G.eye, d); G.look = add(G.look, d);
    for (int k = 0; k < MAXPART; k++) G.part[k].pos = add(G.part[k].pos, d);
}

static void space_update(float dt) {
    float d;
    int n = nearest(G.spos, &d);
    if (n != G.near && d < planets[n].h->R * 7) { set_near(n); ui_dirty = true; }
    const PlanetHdr *h = planets[n].h;
    float R = h->R, prox = 1 - smoothf(R * .35f, R * 1.7f, d - R);
    V3 pn = nrm(sub(G.spos, h->pos));
    V3 tup = nrm(mix(v3(0, 1, 0), pn, prox));
    float ax = in.ax, ay = in.ay;
    if (G.shardt > 0) G.shardt = 0;

    if (G.autop) {
        V3 T = G.target == 6 ? GATE : planets[G.target].h->pos;
        V3 to = sub(T, G.spos);
        float l = len(to), stop = G.target == 6 ? 60 : planets[G.target].h->R * 2.5f;
        V3 want = mul(to, 1 / l);
        V3 sunv = mul(G.spos, -1);                   // curve around the sun
        float along = dot(sunv, want);
        if (along > 0 && along < l) {
            V3 off = mad(sunv, want, -along);
            float m = len(off);
            if (m < 230) want = nrm(mad(want, m > 1 ? mul(off, -1 / m) : v3(0, 1, 0), (230 - m) / 170));
        }
        if (prox > .3f && n != G.target && dot(want, pn) < .4f) want = nrm(mad(want, pn, 1.4f));   // climb away first
        G.sf = nrm(mix(G.sf, want, clampf(2.2f * dt, 0, 1)));
        float mx = has(UP_WARP) ? 460 : 260;
        float v = dot(G.sf, want) > .8f ? clampf((l - stop) * 1.1f + 14, 14, mx) : 24;
        if (prox > .2f && n != G.target) v = fminf(v, 60);
        G.speed += (v - G.speed) * clampf(2.4f * dt, 0, 1);
        G.roll += (0 - G.roll) * clampf(4 * dt, 0, 1);
        if (l < stop + 6 || fabsf(ax) + fabsf(ay) > .3f || (in.down & (K_A | K_B))) {
            if (l < stop + 6) { toast(G.target == 6 ? ICON_GATE : ICON_PLANET + G.target, G.target == 6 ? "STAR GATE" : PINFO[G.target].name, "Arrived. You have control"); a_sfx(SFX_OPEN); G.speed = 26; }
            G.autop = 0;
            ui_dirty = true;
        }
    } else {
        G.roll += (ax - G.roll) * clampf(5 * dt, 0, 1);
        G.sf = turn(G.sf, G.su, -G.roll * 1.35f * dt);
        V3 nf = nrm(mad(G.sf, G.su, ay * 1.15f * dt));
        float tilt = dot(nf, tup), lim = lerpf(.92f, .62f, prox);
        if (fabsf(tilt) < lim || fabsf(tilt) < fabsf(dot(G.sf, tup))) G.sf = nf;
        if (prox > .4f && fabsf(ay) < .1f) G.sf = nrm(mad(G.sf, tup, -dot(G.sf, tup) * clampf(1.6f * dt * prox, 0, 1)));
        float cruise = lerpf(30, 13, prox), fast = lerpf(has(UP_WARP) ? 230 : 140, 30, prox);
        float v = in.held & K_A ? fast : in.held & K_B ? 4 : cruise;
        if (in.down & K_A) a_sfx(SFX_BOOST);
        G.speed += (v - G.speed) * clampf(2.2f * dt, 0, 1);
    }
    G.boost += (((in.held & K_A) || (G.autop && G.speed > 60) ? 1.f : 0.f) - G.boost) * clampf(4 * dt, 0, 1);
    G.su = nrm(mix(G.su, tup, clampf(2.5f * dt, 0, 1)));
    G.su = nrm(mad(G.su, G.sf, -dot(G.su, G.sf)));
    G.spos = mad(G.spos, G.sf, G.speed * dt);

    // stay above ground, out of the sun and inside the system
    G.hint[0] = 0;
    V3 q = sub(G.spos, h->pos);
    float l = len(q);
    V3 qd = mul(q, 1 / l);
    if (n == G.near && l < R + 30) {
        float g = fmaxf(ground_r(qd), R + h->sea), a = l - g;
        if (a < 4) {
            G.spos = mad(G.spos, qd, clampf((4 - a) * 5 * dt, 0, 4 - a));
            float dn = dot(G.sf, qd);
            if (dn < .1f) G.sf = nrm(mad(G.sf, qd, (.1f - dn) * clampf(5 * dt, 0, 1)));
        }
        if (a < 2) G.spos = mad(h->pos, qd, g + 2);
        if (a < 24 && pl_planet_ready()) {
            float g0 = ground_r(qd);
            V3 t = any_tangent(qd), b = cross(qd, t);
            float e = 1.8f / R, slope = 0;
            slope = fmaxf(fabsf(ground_r(nrm(mad(qd, t, e))) - g0), fabsf(ground_r(nrm(mad(qd, b, e))) - g0));
            bool ok = (g0 > R + h->sea + .3f || n == 2) && slope < 1.3f;
            strcpy(G.hint, ok ? "\1 Land" : g0 <= R + h->sea + .3f ? "Find dry land" : "Too steep to land");
            if (ok && (in.down & K_X)) {
                G.state = ST_LANDING; G.st = 0;
                G.l0 = G.spos; G.l1 = mad(h->pos, qd, n == 2 ? fmaxf(g0, R + h->sea) : g0);
                G.lf0 = G.sf; G.lf1 = tangent(G.sf, qd); G.lu0 = G.su; G.lu1 = qd;
                G.autop = 0; G.hint[0] = 0;
                a_sfx(SFX_LAND);
                ui_dirty = true;
                return;
            }
        }
    }
    l = len(G.spos);
    if (l < 170) G.spos = mul(G.spos, 170 / l);
    if (l > 2100) { G.spos = mul(G.spos, 2100 / l); G.sf = nrm(mad(G.sf, G.spos, -.0004f * dt * 60 / 60)); if (!G.toast_t) toast(ICON_SHIP, "EDGE OF THE SYSTEM", "Nothing but dark ahead"); }
    if (G.sv.shards == 63) {
        V3 g = sub(G.spos, GATE);
        if (fabsf(g.z) < 5 && g.x * g.x + g.y * g.y < 230) { G.state = ST_ENDING; G.st = 0; G.flash = 1.5f; G.flashc = 0xffffff; G.sv.ended = 1; a_sfx(SFX_SHARD); a_music(MUS_TITLE); save(); ui_dirty = true; return; }
    }
    ship_cam(dt, 7.8f + G.boost * 2.6f, 2.3f, 7);
    for (int s = -1; s < 2; s++) if (rnd() & 1) {
        Xf m = xf_make(sub(G.spos, origin()), G.su, G.sf);
        part(xf_pt(&m, s * 1.6f, .64f, -1.6f), mul(G.sf, G.speed * .55f), .28f, .5f + G.boost * .4f, G.boost > .5f ? 0xffd080 : 0x7ae8ff, FX_GLOW);
    }
}

static void landing_update(float dt) {
    bool up = G.state == ST_TAKEOFF;
    float T = up ? 1.9f : 2.4f, k = clampf(G.st / T, 0, 1), e = up ? k * k : 1 - (1 - k) * (1 - k);
    const PlanetHdr *h = cur()->h;
    if (up) {
        V3 u = nrm(sub(G.spos, h->pos));
        if (G.st <= dt * 1.5f) { G.l0 = G.spos; G.lu0 = u; G.lf0 = G.sf; G.eye = mad(mad(sub(G.spos, h->pos), G.sf, -9), u, 4); G.look = sub(G.spos, h->pos); G.cup = u; }
        G.spos = mad(mad(G.l0, G.lu0, e * 13), G.lf0, e * e * 8);
        G.su = G.lu0;
        G.sf = nrm(mad(G.lf0, G.lu0, e * .35f));
        G.speed = e * 13;
    } else {
        G.spos = mix(G.l0, G.l1, smoothf(0, 1, k));
        G.sf = nrm(mix(G.lf0, G.lf1, e));
        G.su = nrm(mix(G.lu0, G.lu1, e));
        G.roll *= 1 - clampf(4 * dt, 0, 1);
    }
    V3 rel = sub(G.spos, h->pos);
    float a = ship_alt();
    if (a < 5 && (rnd() & 1)) {
        V3 u = nrm(rel), t = turn(any_tangent(u), u, rf(0, 6.28f));
        part(mad(mul(u, ground_r(u) + .3f), t, rf(.5f, 1.5f)), mad(mul(t, rf(2, 5)), u, .6f), .8f, 1.3f, mixc(PINFO[G.near].haze, 0xffffff, .4f), FX_PUFF);
    }
    ship_cam(dt, 8.5f, 3.2f, 4);
    if (k >= 1) {
        if (up) { G.state = ST_SPACE; G.st = 0; a_music(MUS_SPACE); }
        else {
            bool first = !(G.sv.visited >> G.near & 1);
            G.sv.visited |= 1 << G.near; G.sv.where = G.near;
            V3 e0 = G.eye, l0 = G.look;
            step_out();
            G.eye = e0; G.look = l0;
            if (first) { G.sv.lumens += 5; toast(ICON_PLANET + G.near, "PLANET DISCOVERED!", "+5 lumens"); a_sfx(SFX_FOUND); }
            save();
        }
        ui_dirty = true;
    }
}

// ------------------------------------------------------------------ frame update
void game_update(float dt) {
    G.t += dt; G.st += dt;
    G.sv.seconds = G.sv.seconds + ((int)G.t != (int)(G.t - dt));
    if (G.toast_t > 0) { G.toast_t -= dt; if (G.toast_t < 0) G.toast_t = 0; }
    if (G.flash > 0) G.flash -= dt * 1.4f;
    if (G.fade > 0) G.fade -= dt * 1.6f;
#ifndef PHONE
    ui_update(dt);
#endif
    switch (G.state) {
        case ST_TITLE: {
            const PlanetHdr *h = cur()->h;
            float a = G.t * .1f + 1.1f;
            V3 u = nrm(v3(sinf(a), .35f, cosf(a)));
            u = nrm(add(u, mul(h->sun, .9f)));
            G.eye = mul(u, h->R * 2.75f);
            G.look = mul(cross(v3(0, 1, 0), u), 14);
            G.cup = v3(0, 1, 0);
            if (in.down & (K_START | K_A)) { a_sfx(SFX_OPEN); start_game(G.sv.magic != SAVE_MAGIC); }
            break;
        }
        case ST_INTRO: {
            V3 rel = sub(G.spos, cur()->h->pos);
            G.spos = mad(G.spos, G.sf, 3.2f * dt);
            float a = G.st * .22f;
            G.eye = add(rel, v3(sinf(a) * 7, 2.2f, cosf(a) * 7));
            G.look = add(rel, v3(0, .8f, 0)); G.cup = v3(0, 1, 0);
            if ((in.down & (K_A | K_START)) || in.tdown) {
                if (G.st < 100) { a_sfx(SFX_BLIP); G.pylont++; }
                if (G.pylont > 3) {
                    G.pylont = 0; G.state = ST_SPACE; G.st = 0; G.speed = 20;
                    toast(ICON_PLANET, "VERDARA AHEAD", VERDARA_TIP);
                    ui_dirty = true;
                }
            }
            break;
        }
        case ST_SPACE: space_update(dt); break;
        case ST_LANDING: case ST_TAKEOFF: landing_update(dt); break;
        case ST_GROUND: ground_update(dt); break;
        case ST_ENDING: {
            float a = G.st * .07f;
            G.eye = sub(v3(sinf(a) * 1500, 420, cosf(a) * 1500), origin());
            G.look = sub(v3(0, 0, 0), origin()); G.cup = v3(0, 1, 0);
            if (G.st > 34 || (G.st > 6 && (in.down & (K_A | K_START)))) {
                G.state = ST_SPACE; G.st = 0; G.fade = 1; G.spos = add(GATE, v3(0, 10, 60)); G.sf = v3(0, 0, 1); G.su = v3(0, 1, 0);
                G.eye = sub(G.spos, origin()); a_music(MUS_SPACE);
                toast(ICON_HERO, "KEEP EXPLORING", "There is always more to log");
                ui_dirty = true;
            }
            break;
        }
    }
    for (int i = 0; i < MAXPART; i++) if (G.part[i].life > 0) { G.part[i].life -= dt; G.part[i].pos = mad(G.part[i].pos, G.part[i].vel, dt); }
}

// ------------------------------------------------------------------ 3D scene
static void draw_creature(const Creature *c) {
    const Species *s = &SPECIES[G.near][c->species];
    V3 up = c->dir, f = c->fwd;
    float bob = 0, sw = c->spd > .15f ? .55f : 0, ph = c->phase;
    if (c->state == C_STUN) f = turn(f, up, sinf(G.t * 22) * .12f);
    if (s->kind == 0) bob = fabsf(sinf(ph)) * .05f * (sw > 0) + sinf(G.t * 2 + c->phase) * .012f;
    if (s->kind == 3) f = cross(up, f);
    Xf m = xf_make(mul(up, c->alt + bob), up, f);
    if (s->kind == 1) {
        float q = c->spd > .3f ? 1 : 1 + .035f * sinf(G.t * 5 + ph);
        m.u = mul(m.u, q);
    }
    r_model(s->body, &m, 1, 0, 1);
    for (int a = -1; a <= 1; a += 2) {
        if (s->kind == 0) for (int b = -1; b <= 1; b += 2) {
            Xf l = xf_child(&m, s->hx * a, s->hy, s->hz * b, sinf(ph + (a * b > 0 ? 0 : PI)) * sw, 0);
            r_model(s->limb, &l, 1, 0, 1);
        }
        if (s->kind == 3) for (int b = -1; b <= 1; b++) {
            Xf l = xf_child(&m, s->hx * a, s->hy, s->hz * b, 0, sinf(ph * 2 + b * 2 + a) * (sw > 0 ? .3f : .03f));
            r_model(s->limb, &l, 1, a < 0 ? RF_MIRROR : 0, 1);
        }
        if (s->kind == 2) {
            Xf l = xf_child(&m, s->hx * a, s->hy, s->hz, 0, a * (.12f + .48f * sinf(ph)));
            r_model(s->wing, &l, 1, a < 0 ? RF_MIRROR : 0, 1);
        }
    }
    float g = s->kind >= 2 ? fmaxf(ground_r(c->dir), cur()->h->R + cur()->h->sea) : ground_r(c->dir);
    r_quad(mul(up, g + .06f), up, s->radius * 1.15f, FX_SHADOW, 0, .45f);
}

static void draw_hero(void) {
    if (G.hurt > 0 && (int)(G.hurt * 14) & 1) return;
    float w = clampf(G.speedh / 5, 0, 1), s = sinf(G.walk * 1.0f) * .85f * w;
    float bob = fabsf(cosf(G.walk)) * .06f * w + sinf(G.t * 2.2f) * .012f;
    V3 up = G.up;
    if (!G.ground) up = nrm(mad(up, G.face, .18f * w));
    else if (w > .1f) up = nrm(mad(up, G.face, .09f * w));
    if (G.swim) bob = sinf(G.t * 3) * .06f - .1f;
    Xf m = xf_make(mad(G.pos, G.up, bob), up, G.face);
    float arm = s, la = s, lb = -s;
    if (!G.ground && !G.swim) { la = -.5f; lb = .35f; arm = 0; }
    float cheer = G.shardt > 0 ? 2.8f : 0, aim = (G.scanp > 0) ? -1.4f : 0;
    float bend = w * .5f + (G.swim ? .5f : 0);
    Xf x = xf_child(&m, 0, .62f, 0, 0, sinf(G.walk) * .05f * w);
    r_model(M_HERO_BODY, &x, 1, 0, 1);
    x = xf_child(&x, 0, .44f, .01f, sinf(G.t * 1.3f) * .04f - .06f * w, 0);
    r_model(M_HERO_HEAD, &x, 1, 0, 1);
    for (int i = 0; i < 2; i++) {
        float sd = i ? -1 : 1, hip = i ? lb : la;
        // the knee folds while the leg swings forward, the elbow stays bent while running
        float knee = .12f + (G.ground ? fmaxf(0, cosf(G.walk) * sd) * 1.15f * w : i ? 1.0f : .5f) + (G.swim ? .3f : 0);
        x = xf_child(&m, .092f * sd, .6f, 0, -hip, .03f * sd);
        r_model(M_HERO_LEG, &x, 1, 0, 1);
        x = xf_child(&x, 0, -.25f, 0, knee, 0);
        r_model(M_HERO_SHIN, &x, 1, 0, 1);
        float sh = i ? arm : -arm, el = -.25f - bend * 1.6f, out = (.12f + (G.ground ? 0 : .55f)) * sd;
        sh = -sh * .9f;
        if (cheer > 0) { sh = -2.9f; el = -.3f; }
        else if (aim != 0 && i) { sh = -1.35f; el = -.15f; out = 0; }
        x = xf_child(&m, .245f * sd, 1.0f, 0, sh, out);
        r_model(M_HERO_ARM, &x, 1, 0, 1);
        x = xf_child(&x, 0, -.205f, 0, el, 0);
        r_model(M_HERO_FORE, &x, 1, 0, 1);
    }
    r_quad(mul(G.up, fmaxf(floor_r(G.up), G.near == 2 ? 0 : cur()->h->R + cur()->h->sea) + .05f), G.up, .55f, FX_SHADOW, 0, .55f);
}

static void draw_ship(void) {
    V3 u = G.su;
    if (G.state == ST_SPACE) u = nrm(mad(u, cross(G.sf, G.su), G.roll * .75f));
    Xf m = xf_make(sub(G.spos, origin()), u, G.sf);
    if (G.state == ST_SPACE || G.state == ST_INTRO) m.p = mad(m.p, m.u, sinf(G.t * 1.7f) * .08f - .9f);
    r_model(M_SHIP, &m, 1, 0, 1);
    if (G.near >= 0) {
        float a = ship_alt();
        if (a < 14) { V3 q = nrm(m.p); r_quad(mul(q, ground_r(q) + .08f), q, 2.6f + a * .06f, FX_SHADOW, 0, .5f * (1 - a / 14)); }
    }
}

static bool ahead(const Camera *c, V3 p, float r, float maxd) {
    V3 d = sub(p, c->eye);
    float z = dot(d, c->f);
    if (z < -r || z > maxd) return false;
    return fabsf(dot(d, c->r)) < z * view_k + r * 1.6f;
}

static void draw_planet_things(const Camera *c, float maxd) {
    const Planet *p = cur();
    const PlanetHdr *h = p->h;
    float R = h->R;
    V3 q = mul(h->poi[POI_TEMPLE], ground_r(h->poi[POI_TEMPLE]));
    if (ahead(c, q, 5, maxd + 12)) {
        Xf m = xf_make(q, h->poi[POI_TEMPLE], any_tangent(h->poi[POI_TEMPLE]));
        r_model(M_TEMPLE, &m, 1, 0, 1);
        if (!planet_done(G.near)) {
            Xf s = m;
            s.p = mad(q, m.u, 1.5f + .12f * sinf(G.t * 2));
            s.f = turn(m.f, m.u, G.t * 1.2f); s.r = cross(s.u, s.f);
            r_model(M_SHARD, &s, .8f, 0, 1);
            r_fx(mad(s.p, m.u, .7f), 2.4f + .25f * sinf(G.t * 3), FX_FLARE, 0xffd060, .7f);
        }
    }
    for (int k = 0; k < 3; k++) {
        V3 d = h->poi[POI_PYLON + k];
        q = mul(d, ground_r(d));
        if (!ahead(c, q, 3, maxd + 12)) continue;
        bool on = G.sv.pylons[G.near] >> k & 1;
        Xf m = xf_make(q, d, any_tangent(d));
        r_model(M_PYLON, &m, 1, 0, 1);
        m.p = mad(q, d, 3.1f + .1f * sinf(G.t * 2 + k));
        r_model(on ? M_ORB_ON : M_ORB_OFF, &m, on ? 1.3f : 1, 0, 1);
        if (on) { r_fx(m.p, 2.0f, FX_GLOW, 0x5affd0, .8f); r_streak(m.p, mad(m.p, d, 26), .5f, 0x5affd0, .35f); }
        else r_streak(m.p, mad(m.p, d, 14), .22f, 0x9aa0ff, .16f + .1f * sinf(G.t * 3));
    }
    q = mul(h->poi[POI_MARK], ground_r(h->poi[POI_MARK]));
    if (ahead(c, q, 7, maxd + 14)) { Xf m = xf_make(q, h->poi[POI_MARK], any_tangent(h->poi[POI_MARK])); r_model(M_MARK0 + G.near, &m, 1.25f, 0, 1); }
    uint32_t got = G.sv.crystals[G.near];
    for (int k = 0; k < h->ncrystals; k++) if (!(got >> k & 1)) {
        V3 d = p->crystals[k];
        q = mul(d, R + 2);
        if (!ahead(c, q, 4, maxd)) continue;
        q = mul(d, ground_r(d) + .3f + .08f * sinf(G.t * 2.4f + k));
        Xf m = xf_make(q, d, turn(any_tangent(d), d, G.t * 1.6f + k));
        r_model(M_CRYSTAL, &m, 1, 0, 1);
        r_fx(mad(q, d, .3f), .9f, FX_GLOW, 0x5ae0ff, .5f);
    }
    for (int k = 0; k < G.ncr; k++) if (G.cr[k].alt > 0 && ahead(c, mul(G.cr[k].dir, G.cr[k].alt), 1.5f, maxd)) draw_creature(&G.cr[k]);
}

static void draw_far_bodies(const Camera *c, float sky) {
    V3 o = origin();
    V3 s = sub(v3(0, 0, 0), add(o, c->eye));
    float ds = len(s);
    s = mad(c->eye, s, 235 / ds);
    float ss = 235 / ds * 95;
#ifndef PHONE
    r_fx(s, ss * 3.4f, FX_GLOW, 0xff9030, .6f * sky);
    r_fx(s, ss * 1.8f, FX_FLARE, 0xffd070, .9f * sky);
    r_fx(s, ss, FX_DOT, 0xfff4c0, sky);
#endif
    for (int i = 0; i < NPLANETS; i++) {
        if (i == G.near && pl_planet_ready() && G.state != ST_ENDING) continue;
        V3 d = sub(planets[i].h->pos, add(o, c->eye));
        float l = len(d), k = 1, R = planets[i].h->R;
        if (dot(d, c->f) < -R) continue;
        if (l > 150) k = (150 + l * .03f) / l;
        V3 q = mad(c->eye, d, k);
        if (sky < .99f && i == G.near) continue;
        if (R / l > .012f) {
#ifndef PHONE
            r_fx(mad(q, c->f, 2 * k), R * k * 1.42f, FX_HALO, PINFO[i].atmo, .55f * sky);
#endif
            r_globe(i, q, R * k);
        } else { r_fx(q, 1.6f, FX_STAR, PINFO[i].atmo, sky); }
    }
    V3 d = sub(GATE, add(o, c->eye));
    float l = len(d), k = l > 180 ? (180 + l * .01f) / l : 1;
    if (dot(d, c->f) > 0 && sky > .5f) {
        Xf m = xf_make(mad(c->eye, d, k), v3(0, 1, 0), v3(0, 0, 1));
        r_model(M_GATE, &m, 3 * k, 0, 1);
        if (G.sv.shards == 63) { r_fx(m.p, 16 * k, FX_GLOW, 0x7ae8ff, .8f); r_fx(m.p, 11 * k * (1 + .1f * sinf(G.t * 4)), FX_RING, 0xffffff, .7f); }
    }
}

static void draw_stars(const Camera *c, float alpha) {
    static V3 star[70]; static uint8_t sz[70];
    if (star[0].x == 0) { uint32_t keep = rng; rng = 77; for (int i = 0; i < 70; i++) star[i] = nrm(rv(1)), sz[i] = rnd() % 100; rng = keep; }
    for (int i = 0; i < 70; i++) {
        if (dot(star[i], c->f) < .5f) continue;
        if (i < 6) { r_fx(mad(c->eye, star[i], 240), 150, FX_GLOW, i & 1 ? 0x5a3ab0 : i & 2 ? 0x2a6ab0 : 0xa03a80, .34f * alpha); continue; }
        float tw = .75f + .25f * sinf(G.t * 2.5f + i * 2.1f);
        r_fx(mad(c->eye, star[i], 238), sz[i] > 88 ? 6.5f : 1.6f + sz[i] * .018f, sz[i] > 88 ? FX_STAR : FX_GLOW, i % 5 == 0 ? 0xffd8a0 : i % 7 == 0 ? 0xa0d0ff : 0xffffff, alpha * tw);
    }
}

static void hud(const Camera *c);
void game_draw(void) {
    Camera c;
    c.eye = G.eye;
    c.f = nrm(sub(G.look, G.eye));
    c.r = nrm(cross(c.f, G.cup));
    c.u = cross(c.r, c.f);
    c.fov = 58 + G.boost * 14 * (G.state == ST_SPACE);
    c.near = .3f; c.far = 300;
    // --- atmosphere for where we are
    Env e;
    float space = 1, alt = 1e9f;
    V3 up = v3(0, 1, 0);
    uint32_t top = 0x03040e, haze = 0x080a20;
    e.sun = nrm(mul(add(G.eye, origin()), -1));
    e.sunc = 0xfff4e0; e.skyc = 0x4a5478; e.fog0 = e.fog1 = 0; e.fog = 0;
    if (G.near >= 0 && G.state != ST_ENDING) {
        const PlanetHdr *h = cur()->h;
        const PlanetInfo *pi = &PINFO[G.near];
        float l = len(G.eye);
        up = mul(G.eye, 1 / l);
        alt = l - h->R;
        space = smoothf(h->R * .28f, h->R * 1.1f, alt);
        float s = dot(up, h->sun), day = smoothf(-.18f, .3f, s), dusk = clampf(1 - fabsf(s - .04f) * 3.6f, 0, 1);
        uint32_t t2 = mixc(pi->night, pi->sky, day), h2 = mixc(mixc(pi->night, pi->haze, .16f), pi->haze, day);
        h2 = mixc(h2, pi->dusk, dusk * .75f);
        t2 = mixc(t2, pi->dusk, dusk * .18f);
        top = mixc(t2, top, space); haze = mixc(h2, haze, space);
        e.sun = h->sun;
        if (space < 1) {
            e.sunc = mixc(mixc(0x000000, mixc(0xfff6e8, 0xffa060, dusk), day), e.sunc, space);
            e.skyc = mixc(mixc(mixc(pi->night, 0xa0b0f0, .62f), mixc(pi->haze, 0x707888, .5f), day), e.skyc, space);
        }
        e.fog = haze;
        if (space < .8f) { e.fog0 = 13 + alt * 1.6f; e.fog1 = 52 + alt * 3.2f; }
        if (G.state == ST_GROUND) { e.fog0 = 13; e.fog1 = G.near == 2 ? 40 : 50; }
        space = fmaxf(space, (1 - day) * .85f);
    }
    e.clear = haze;
    r_begin(&c, &e);
    if (space < 1 || G.near < 0 || 1) r_sky(top, haze, up);
#ifndef PHONE                                        // phones paint stars, sun and halos in the sky shader
    if (space > .05f) draw_stars(&c, space);
#endif
    draw_far_bodies(&c, G.state == ST_GROUND ? .95f : 1);
    if (G.near >= 0 && G.state != ST_ENDING) {
        const PlanetHdr *h = cur()->h;
#ifndef PHONE
        if (alt > h->R * .5f) r_fx(v3(0, 0, 0), h->R * 1.36f * sqrtf(1 + .12f * h->R / alt), FX_HALO, PINFO[G.near].atmo, .5f * smoothf(h->R * .5f, h->R * 1.4f, alt));
#endif
        if (pl_planet_ready()) {
            r_terrain(cur(), G.near, up, alt, G.t);
            if (alt < 40) draw_planet_things(&c, VIEWD(G.state == ST_GROUND ? 30 : 44));
            r_water(cur(), up, alt, G.t);
        }
    }
    if (G.state != ST_TITLE && G.state != ST_ENDING && !(G.state == ST_GROUND && !ahead(&c, sub(G.spos, origin()), 4, 60))) draw_ship();
    if (G.state == ST_GROUND) {
        draw_hero();
        if (G.sv.pylons[G.near] != 7) {
            V3 d = cur()->h->poi[POI_TEMPLE], q = mul(d, ground_r(d) + 1.7f);
            if (ahead(&c, q, 3, 44)) { r_fx(q, 2.7f + .08f * sinf(G.t * 2), FX_HALO, 0x9a7aff, .85f); r_fx(q, 2.5f, FX_GLOW, 0x7a5aff, .7f); }
        }
        if (G.shardt > 0) {
            Xf m = xf_make(mad(G.pos, G.up, 1.9f + .15f * sinf(G.t * 3)), G.up, turn(G.face, G.up, G.t * 3));
            r_model(M_SHARD, &m, .7f, 0, 1);
            r_fx(mad(m.p, G.up, .6f), 3.2f, FX_FLARE, 0xffe080, .9f);
        }
        if (G.pulse > 0) { float k = 1 - G.pulse; r_quad(mad(G.pos, G.up, .4f), G.up, 1 + k * 5, FX_RING, 0x7ae8ff, G.pulse); r_quad(mad(G.pos, G.up, .7f), G.up, .6f + k * 3.6f, FX_RING, 0xffffff, G.pulse * .7f); }
    }
    if (G.state == ST_SPACE && G.boost > .1f) {
        V3 rel = sub(G.spos, origin());
        for (int i = 0; i < 12; i++) {
            float a = i * 2.4f, z = fmodf(i * 7.3f - G.t * (40 + G.speed * .25f) + 4000, 40) - 6;
            V3 q = mad(add(rel, add(mul(c.r, cosf(a) * (5 + i % 4 * 2)), mul(c.u, sinf(a) * (4 + i % 3 * 2)))), G.sf, z);
            r_streak(q, mad(q, G.sf, 5 + G.speed * .03f), .07f, 0xcfe8ff, .5f * G.boost);
        }
    }
    for (int i = 0; i < MAXPART; i++) {
        const Particle *p = &G.part[i];
        if (p->life <= 0) continue;
        float k = p->life / p->max;
        bool grow = p->fx == FX_PUFF || p->fx == FX_RING || p->fx == FX_CLOUD;
        r_fx(p->pos, p->size * (grow ? 1.5f - k * .7f : .4f + .6f * k), p->fx, p->rgb, (k < .5f ? k * 2 : 1) * (p->fx == FX_CLOUD ? .35f : p->fx == FX_PUFF ? .5f : .85f));
    }
#ifndef PHONE
    hud(&c);
#endif
}

// ------------------------------------------------------------------ heads-up display
static bool project(const Camera *c, V3 p, float *x, float *y) {
    V3 d = sub(p, c->eye);
    float z = dot(d, c->f);
    if (z < .5f) return false;
    float k = 96 / (tanf(c->fov * PI / 360) * z);
    *x = TOP_W / 2 + dot(d, c->r) * k;
    *y = 96 - dot(d, c->u) * k;
    return true;
}
static void ctext(int font, int y, const char *s, uint32_t rgb) {
    int x = (TOP_W - text_w(font, s)) / 2;
    d_text(font, x + 1, y + 1, s, 0x10102a);
    d_text(font, x, y, s, rgb);
}
static const char *const INTRO[4][3] = {
    { "The Star Gate has fallen silent.", "Its six shards were flung across", "the Lumen system long ago." },
    { "Six tiny worlds. Six sealed ruins.", "Each ruin opens when its three", "pylons are awakened." },
    { "You are a Drifter: scout, scholar,", "and very far from home.", "" },
    { "Explore. Scan everything. Find the", "shards and light the Gate.", "Your journey starts at Verdara!" },
};
static const char *const CREDITS[] = {
    "The Gate is alight once more.", "Six worlds, one bridge of stars,", "and one very proud Drifter.", "", "STARDRIFTER", "", "Thank you for playing!", "",
};

static void hud(const Camera *c) {
    d_target(0);
    int W = TOP_W;
    char b[40];
    if (G.state == ST_TITLE) {
        d_logo(W / 2 - 128, 22 + (int)(sinf(G.t * 1.4f) * 3));
        if ((int)(G.t * 1.6f) & 1 || G.t < 1) ctext(0, 166, "Press START or touch the screen", 0xffffff);
    } else if (G.state == ST_INTRO) {
        int k = G.pylont < 4 ? G.pylont : 3;
        d_rect(W / 2 - 118, 134, 236, 52, 0x0c1030, 200);
        d_rect(W / 2 - 118, 134, 236, 1, 0x7ae8ff, 255);
        for (int i = 0; i < 3; i++) ctext(0, 141 + i * 13, INTRO[k][i], 0xffffff);
    } else if (G.state == ST_ENDING) {
        for (int i = 0; i < 7; i++) {
            float y = 200 + i * 20 - G.st * 14;
            if (y < 70) y = 70 + (y - 70) * .0f + i * 0;
            float yy = 200 + i * 18 - G.st * 13;
            float stop = 30 + i * 18;
            if (yy < stop) yy = stop;
            if (yy < 180) ctext(i == 4, (int)yy, CREDITS[i], i == 4 ? 0xffe070 : 0xffffff);
        }
    } else {
        if (G.state == ST_GROUND) {
            for (int i = 0; i < 5; i++) { if (i < G.hp) d_icon(ICON_HEART, 4 + i * 13, 4, 14, false); else d_fx(FX_DOT, 11 + i * 13, 11, 5, 5, 0x20203a, 150, 0); }
            if (G.fuel < .99f) {
                float x, y;
                if (project(c, mad(G.pos, G.up, 1.0f), &x, &y)) {
                    d_rect((int)x + 24, (int)y - 14, 5, 30, 0x10102a, 170);
                    int n = (int)(28 * clampf(G.fuel, 0, 1));
                    d_rect((int)x + 25, (int)y + 15 - n, 3, n, G.fuel > .3f ? 0x7ae8ff : 0xff6a4a, 255);
                }
            }
            if (G.heat > .02f) {
                bool cold = G.near == 2;
                d_rect(4, 22, 64, 7, 0x10102a, 170);
                d_rect(5, 23, (int)(62 * clampf(G.heat, 0, 1)), 5, cold ? 0x9ae0ff : 0xff7a30, 255);
                d_text(0, 72, 19, cold ? "COLD" : "HEAT", cold ? 0xc0f0ff : 0xffa060);
            }
            if (G.scan >= 0) {
                float x, y;
                if (project(c, G.scanpos, &x, &y) && x > 8 && x < W - 8 && y > 8 && y < 180) {
                    float s = 13 + 3 * sinf(G.t * 5) - G.scanp * 3;
                    d_fx(FX_TARGET, x, y, s, s, G.scanp > 0 ? 0xffe070 : 0x7affe0, 230, G.t * 1.5f);
                    if (G.scanp > 0) { d_rect((int)x - 16, (int)y + 17, 32, 5, 0x10102a, 200); d_rect((int)x - 15, (int)y + 18, (int)(30 * G.scanp), 3, 0xffe070, 255); }
                }
            }
            if (G.st < 3.4f) {
                float k = clampf(fminf(G.st * 2, (3.4f - G.st) * 2), 0, 1);
                if (k > .15f && G.toast_t <= 0) { int a = (int)(150 * k);
                    d_rect(0, 30, W, 40, 0x0c1030, a); d_rect(0, 30, W, 1, PINFO[G.near].atmo, 255); d_rect(0, 69, W, 1, PINFO[G.near].atmo, 255);
                    ctext(1, 34, PINFO[G.near].name, 0xffffff); ctext(0, 53, PINFO[G.near].tag, mixc(PINFO[G.near].atmo, 0xffffff, .4f)); }
            }
        } else if (G.state == ST_SPACE) {
            snprintf(b, sizeof b, "%d", (int)(G.speed * 10));
            d_rect(0, 171, 22 + text_w(1, b) + text_w(0, "km/s"), 21, 0x0c1030, 130);
            d_text(1, 8, 170, b, 0xffffff);
            d_text(0, 10 + text_w(1, b), 175, "km/s", 0x9ab0e0);
            int t = G.target;
            if (t >= 0) {
                V3 T = sub(t == 6 ? GATE : planets[t].h->pos, origin());
                float x, y;
                if (project(c, T, &x, &y) && x > 10 && x < W - 10 && y > 10 && y < 170) {
                    d_fx(FX_TARGET, x, y, 11, 11, 0x7affe0, 200, G.t);
                    const char *nm = t == 6 ? "STAR GATE" : PINFO[t].name;
                    d_text(0, (int)x - text_w(0, nm) / 2, (int)y + 13, nm, 0x9affe8);
                }
            }
            if (G.autop) ctext(0, 172, "AUTOPILOT", (int)(G.t * 3) & 1 ? 0x7affe0 : 0x4a9a90);
        }
        snprintf(b, sizeof b, "%d", (int)G.sv.lumens);
        int w = text_w(0, b);
        d_icon(ICON_CRYSTAL, W - w - 22, 3, 14, false);
        d_text(0, W - w - 5, 6, b, 0x10102a);
        d_text(0, W - w - 6, 5, b, 0xffffff);
        if (G.hint[0] && G.toast_t < 3.2f) {
            const char *h = G.hint;
            int hw = 0;
            char key = 0;
            const char *pre = "", *rest = h;
            if (h[0] == 1) { key = 'X'; rest = h + 1; }
            else if (!strncmp(h, "Hold \2", 6)) { pre = "Hold "; key = 'Y'; rest = h + 6; }
            hw = text_w(0, pre) + text_w(0, rest) + (key ? 15 : 0);
            int x = (W - hw) / 2, y = 168;
            if (!(G.state == ST_SPACE && G.autop)) {
                d_rect(x - 8, y - 4, hw + 16, 18, 0x0c1030, 170);
                d_text(0, x, y, pre, 0xffffff);
                x += text_w(0, pre);
                if (key) { char k[2] = { key, 0 }; d_fx(FX_DOT, x + 6.5f, y + 5.5f, 8, 8, key == 'X' ? 0x4a8aff : 0x40c060, 255, 0); d_text(0, x + 7 - text_w(0, k) / 2, y, k, 0xffffff); x += 15; }
                d_text(0, x, y, rest, 0xffffff);
            }
        }
    }
    if (G.toast_t > 0) {
        float k = clampf(fminf((3.6f - G.toast_t) * 5, G.toast_t * 4), 0, 1);
        int h = 42, y = (int)(-h + (h + 22) * k), w = 54 + (int)fmaxf(text_w(0, G.toast), text_w(0, G.toast2));
        if (w < 200) w = 200;
        int x = (W - w) / 2;
        d_rect(x, y, w, h, 0x141a44, 225);
        d_rect(x, y, w, 2, 0xffd060, 255);
        d_rect(x, y + h - 1, w, 1, 0x7ae8ff, 255);
        d_icon(G.toast_icon, x + 3, y + 3, 36, false);
        d_text(0, x + 45, y + 9, G.toast, 0xffe070);
        d_text(0, x + 45, y + 23, G.toast2, 0xffffff);
    }
    if (G.flash > 0) d_rect(0, 0, W, 192, G.flashc, (int)(clampf(G.flash, 0, 1) * 200));
    if (G.fade > 0) d_rect(0, 0, W, 192, 0, (int)(clampf(G.fade, 0, 1) * 255));
}

#ifdef DEBUG
// Test hook: an emulator script writes a command here. 1-6 stand on a planet, 11-16 hover above it, 21 ending, 22 unlock everything, 31-39 stand at a point of interest.
volatile int dbg_cmd __attribute__((used)), dbg_state __attribute__((used)); volatile float dbg_yaw __attribute__((used));
void debug_step(void) {
    int c = dbg_cmd;
    dbg_state = G.state | G.near << 4 | pl_planet_ready() << 8 | G.hp << 12;
#ifdef AUTOTEST
    static int n; n++;
    if (n == 60) { start_game(true); G.state = ST_SPACE; }
    if (n == 80) c = AUTOTEST % 10;
    if (n == 260 && AUTOTEST > 10) c = AUTOTEST / 10;
    if (n > 300 && n % 90 == 0) { dbg_yaw = .8f; c = 40; }
#endif
    if (!c) return;
    dbg_cmd = 0;
    if (c <= 6 || (c > 10 && c <= 16)) {
        int i = (c - 1) % 10;
        load_near(i);
        V3 d = nrm(add(planets[i].h->sun, v3(.35f, .5f, .2f)));
        if (c <= 6) { G.state = ST_GROUND; place_ship_on(i, planets[i].h->poi[0]); step_out(); }
        else { G.state = ST_SPACE; G.spos = mad(planets[i].h->pos, d, planets[i].h->R + 45); G.sf = any_tangent(d); G.su = d; G.speed = 5; a_music(MUS_SPACE); }
    } else if (c == 21) { G.sv.shards = 63; G.state = ST_ENDING; G.st = 0; a_music(MUS_TITLE); }
    else if (c == 22) { G.sv.shards = 31; G.sv.upgrades = 63; G.sv.lumens = 500; for (int i = 0; i < 6; i++) { G.sv.log[i] = 0x5f; G.sv.pylons[i] = 7; G.sv.crystals[i] = 0x3ff; } G.sv.visited = 63; }
    else if (c > 30 && c < 40) { V3 d = planets[G.near].h->poi[c - 31]; V3 t = any_tangent(d); G.up = nrm(mad(d, t, -7.f / planets[G.near].h->R)); G.pos = mul(G.up, ground_r(G.up)); G.cam = G.face = tangent(t, G.up); }
    else if (c == 40) { G.cam = G.face = turn(G.cam, G.up, dbg_yaw); }
    G.st = 0; ui_dirty = true;
}
#endif
