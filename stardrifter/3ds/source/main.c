// Stardrifter: Nintendo 3DS renderer and platform glue (citro3d).
#include <3ds.h>
#include <citro3d.h>
#include <tex3ds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../../common/game.h"
#include "lit_shbin.h"
#include "flat_shbin.h"
#include "water_shbin.h"

void snd_init(void);
void snd_exit(void);

int TOP_W = 320;
#define FARZ 420.0f

// ------------------------------------------------------------------ shaders and uniforms
typedef struct { DVLB_s *d; shaderProgram_s p; C3D_AttrInfo a; } Prog;
static Prog lit, flat, water;
static int uP, uM, uSun, uSunC, uSkyC, uUp, uCamR, uCamU, uMisc, uTint, uTc0, uTc1, uTc2;
static void prog_load(Prog *p, const u8 *bin, u32 size, bool model) {
    p->d = DVLB_ParseFile((u32 *)bin, size);
    shaderProgramInit(&p->p);
    shaderProgramSetVsh(&p->p, &p->d->DVLE[0]);
    AttrInfo_Init(&p->a);
    AttrInfo_AddLoader(&p->a, 0, GPU_FLOAT, 3);
    AttrInfo_AddLoader(&p->a, 1, GPU_FLOAT, 2);
    if (model) AttrInfo_AddLoader(&p->a, 2, GPU_BYTE, 4);
    AttrInfo_AddLoader(&p->a, model ? 3 : 2, GPU_UNSIGNED_BYTE, 4);
    if (model) AttrInfo_AddLoader(&p->a, 4, GPU_UNSIGNED_BYTE, 4);
}
#ifdef NANCHECK
static int nans;
static void nanck(const float *f, int n, int w) {
    for (int i = 0; i < n; i++) {
        u32 v; memcpy(&v, f + i, 4);
        if ((v & 0x7f800000) == 0x7f800000 && nans++ < 40) { FILE *o = fopen("sdmc:/nan.txt", "ab"); fprintf(o, "%d comp %d\n", w, i); fclose(o); }
    }
}
static void mtxck(int s, int u, const C3D_Mtx *m) { nanck((const float *)m, 16, u); C3D_FVUnifMtx4x4(s, u, m); }
#define C3D_FVUnifMtx4x4 mtxck
#else
#define nanck(...)
#endif
static inline void uni(int u, float x, float y, float z, float w) { nanck((float[]){ x, y, z, w }, 4, u); C3D_FVUnifSet(GPU_VERTEX_SHADER, u, x, y, z, w); }
static inline void univ(int u, V3 v, float w) { uni(u, v.x, v.y, v.z, w); }
static inline void unic(int u, u32 c, float k, float w) { uni(u, (c >> 16) * k / 255, (c >> 8 & 255) * k / 255, (c & 255) * k / 255, w); }
static inline u32 abgr(u32 c, int a) { return c >> 16 | (c & 0xff00) | (c & 255) << 16 | (u32)a << 24; }

// ------------------------------------------------------------------ render state cache
enum { MD_NONE, MD_MODEL, MD_LEAF, MD_TERRAIN, MD_WATER, MD_SPRITE, MD_TEX, MD_2D, MD_GLOBE };
static int mode;
static Prog *curprog;
static C3D_Tex *bound[3];
static void tbind(int u, C3D_Tex *t) { if (bound[u] != t) { C3D_TexBind(u, t); bound[u] = t; } }
static void use(Prog *p) { if (curprog != p) { C3D_BindProgram(&p->p); C3D_SetAttrInfo(&p->a); curprog = p; } }
static C3D_TexEnv *env(int i) { C3D_TexEnv *e = C3D_GetTexEnv(i); C3D_TexEnvInit(e); return e; }
static void blend_on(bool additive) { C3D_AlphaBlend(GPU_BLEND_ADD, GPU_BLEND_ADD, GPU_SRC_ALPHA, additive ? GPU_ONE : GPU_ONE_MINUS_SRC_ALPHA, GPU_ONE, GPU_ONE); }
static void envs_from(int i) { for (; i < 6; i++) env(i); }
static void set_buf(const void *p, int stride, int n) { C3D_BufInfo *b = C3D_GetBufInfo(); BufInfo_Init(b); BufInfo_Add(b, p, stride, n, n == 5 ? 0x43210 : 0x210); }
static void set_mode(int m) {
    if (m == mode) return;
    mode = m;
    C3D_TexEnv *e;
    bool d2 = m == MD_2D;
    C3D_DepthTest(!d2, d2 ? GPU_ALWAYS : GPU_GEQUAL, m == MD_SPRITE || m == MD_WATER || d2 ? GPU_WRITE_COLOR : GPU_WRITE_ALL);
    C3D_AlphaTest(m == MD_LEAF, GPU_GREATER, 110);
    C3D_CullFace(m == MD_MODEL || m == MD_TERRAIN || m == MD_WATER || m == MD_GLOBE ? GPU_CULL_BACK_CCW : GPU_CULL_NONE);
    switch (m) {
        case MD_MODEL: case MD_LEAF:
            use(&lit);
            e = env(0);                                        // texture x lighting, doubled
            C3D_TexEnvSrc(e, C3D_Both, GPU_TEXTURE0, GPU_PRIMARY_COLOR, 0);
            C3D_TexEnvFunc(e, C3D_Both, GPU_MODULATE);
            C3D_TexEnvScale(e, C3D_RGB, GPU_TEVSCALE_2);
            e = env(1);
            if (m == MD_MODEL) {                               // + gloss map x strength
                C3D_TexEnvSrc(e, C3D_RGB, GPU_TEXTURE1, GPU_CONSTANT, GPU_PREVIOUS);
                C3D_TexEnvFunc(e, C3D_RGB, GPU_MULTIPLY_ADD);
                C3D_TexEnvSrc(e, C3D_Alpha, GPU_PREVIOUS, 0, 0);
            }
            envs_from(2);
            blend_on(false);
            break;
        case MD_TERRAIN:
            use(&flat);                                        // vertex alpha picks shore (0), ground (.5) or cliff (1)
            e = env(0);
            C3D_TexEnvSrc(e, C3D_RGB, GPU_TEXTURE0, 0, 0);
            C3D_TexEnvSrc(e, C3D_Alpha, GPU_PRIMARY_COLOR, GPU_CONSTANT, 0);
            C3D_TexEnvFunc(e, C3D_Alpha, GPU_SUBTRACT);
            C3D_TexEnvScale(e, C3D_Alpha, GPU_TEVSCALE_2);
            C3D_TexEnvColor(e, 0x80ffffff);
            e = env(1);
            C3D_TexEnvSrc(e, C3D_RGB, GPU_TEXTURE1, GPU_PREVIOUS, GPU_PREVIOUS);
            C3D_TexEnvFunc(e, C3D_RGB, GPU_INTERPOLATE);
            C3D_TexEnvOpRgb(e, 0, 0, GPU_TEVOP_RGB_SRC_ALPHA);
            C3D_TexEnvSrc(e, C3D_Alpha, GPU_CONSTANT, GPU_PRIMARY_COLOR, 0);
            C3D_TexEnvFunc(e, C3D_Alpha, GPU_SUBTRACT);
            C3D_TexEnvScale(e, C3D_Alpha, GPU_TEVSCALE_2);
            C3D_TexEnvColor(e, 0x80ffffff);
            e = env(2);
            C3D_TexEnvSrc(e, C3D_RGB, GPU_TEXTURE2, GPU_PREVIOUS, GPU_PREVIOUS);
            C3D_TexEnvFunc(e, C3D_RGB, GPU_INTERPOLATE);
            C3D_TexEnvOpRgb(e, 0, 0, GPU_TEVOP_RGB_SRC_ALPHA);
            e = env(3);
            C3D_TexEnvSrc(e, C3D_RGB, GPU_PREVIOUS, GPU_PRIMARY_COLOR, 0);
            C3D_TexEnvFunc(e, C3D_RGB, GPU_MODULATE);
            C3D_TexEnvSrc(e, C3D_Alpha, GPU_CONSTANT, 0, 0);
            C3D_TexEnvColor(e, 0xffffffff);
            envs_from(4);
            blend_on(false);
            break;
        case MD_WATER:
            use(&water);
            e = env(0);                                        // two drifting layers averaged
            C3D_TexEnvSrc(e, C3D_RGB, GPU_TEXTURE0, GPU_TEXTURE1, GPU_CONSTANT);
            C3D_TexEnvFunc(e, C3D_RGB, GPU_INTERPOLATE);
            C3D_TexEnvSrc(e, C3D_Alpha, GPU_PRIMARY_COLOR, 0, 0);
            C3D_TexEnvColor(e, 0xff808080);
            e = env(1);
            C3D_TexEnvSrc(e, C3D_RGB, GPU_PREVIOUS, GPU_PRIMARY_COLOR, 0);
            C3D_TexEnvFunc(e, C3D_RGB, GPU_MODULATE);
            envs_from(2);
            blend_on(false);
            break;
        default:
            use(&flat);
            e = env(0);
            C3D_TexEnvSrc(e, C3D_Both, GPU_TEXTURE0, GPU_PRIMARY_COLOR, 0);
            C3D_TexEnvFunc(e, C3D_Both, GPU_MODULATE);
            envs_from(1);
            blend_on(false);
            uni(uTc0, 1, 1, 0, 0);
            unic(uTint, 0xffffff, 1, 1);
    }
}

// ------------------------------------------------------------------ dynamic quads (sprites, sky, interface)
typedef struct { float x, y, z, u, v; u32 c; } QV;
#define MAXQ 24000
static QV *qbuf[2]; static int qn, qs, qf;
static C3D_Tex *qtex; static bool qadd;
static C3D_Mtx ident;
static void qflush(void) {
    if (qn > qs) {
        set_buf(qbuf[qf], sizeof(QV), 3);
        C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uM, &ident);
        tbind(0, qtex);
        C3D_DrawArrays(GPU_TRIANGLES, qs, qn - qs);
    }
    qs = qn;
}
static void qstate(int m, C3D_Tex *t, bool addb) {
    if (m != mode || t != qtex || addb != qadd) {
        if (mode == MD_SPRITE || mode == MD_2D) qflush();
        set_mode(m);
        blend_on(addb);
        qtex = t; qadd = addb;
    }
}
static void leave(void) { if (mode == MD_SPRITE || mode == MD_2D) qflush(); }
static inline void qv(float x, float y, float z, float u, float v, u32 c) { if (qn < MAXQ) { QV *q = &qbuf[qf][qn++]; q->x = x; q->y = y; q->z = z; q->u = u; q->v = v; q->c = c; } }
static void quad3(V3 a, V3 b, V3 c, V3 d, float u0, float v0, float u1, float v1, u32 col) {   // a bottom-left, counter-clockwise
    qv(a.x, a.y, a.z, u0, v1, col); qv(b.x, b.y, b.z, u1, v1, col); qv(c.x, c.y, c.z, u1, v0, col);
    qv(a.x, a.y, a.z, u0, v1, col); qv(c.x, c.y, c.z, u1, v0, col); qv(d.x, d.y, d.z, u0, v0, col);
}

// ------------------------------------------------------------------ files and textures
static void *load(const char *name, u32 *size, bool linear) {
    char p[48];
    snprintf(p, sizeof p, "romfs:/%s", name);
    FILE *f = fopen(p, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END); u32 n = ftell(f); fseek(f, 0, SEEK_SET);
    void *d = linear ? linearAlloc(n) : malloc(n);
    if (d) fread(d, 1, n, f);
    fclose(f);
    if (size) *size = n;
    if (d && linear) GSPGPU_FlushDataCache(d, n);
    return d;
}
static C3D_Tex t_atlas, t_fol, t_fx, t_font, t_logo, t_icons, t_globe[6], t_map[6], t_ground[6][4], t_gloss;
static void tex(C3D_Tex *t, const char *name, bool rep, bool mip) {
    u32 n;
    char b[24];
    snprintf(b, sizeof b, "%s.t3x", name);
    void *d = load(b, &n, false);
    if (!d) return;
    Tex3DS_Texture x = Tex3DS_TextureImport(d, n, t, NULL, false);
    if (x) Tex3DS_TextureFree(x);
    free(d);
    C3D_TexSetFilter(t, GPU_LINEAR, GPU_LINEAR);
    if (mip) C3D_TexSetFilterMipmap(t, GPU_LINEAR);
    C3D_TexSetWrap(t, rep ? GPU_REPEAT : GPU_CLAMP_TO_EDGE, rep ? GPU_REPEAT : GPU_CLAMP_TO_EDGE);
}
static void make_gloss(void) {                                   // highlight shapes as seen on a polished ball
    C3D_TexInit(&t_gloss, 64, 64, GPU_RGBA8);
    u32 *d = t_gloss.data;
    for (int y = 0; y < 64; y++) for (int x = 0; x < 64; x++) {
        float nx = (x - 31.5f) / 28.8f, ny = (y - 31.5f) / 28.8f, r2 = nx * nx + ny * ny, nz = r2 < 1 ? sqrtf(1 - r2) : 0;
        float h = nx * -.42f + ny * .62f + nz * .66f, s = powf(h > 0 ? h : 0, 42), soft = powf(h > 0 ? h : 0, 6) * .16f;
        float band = smoothf(.1f, .5f, ny) * smoothf(.86f, .55f, ny) * .28f * (r2 < 1), edge = r2 < 1 ? powf(1 - nz, 3) * .5f : .5f;
        int v = clampf(s + soft + band + edge, 0, 1) * 255, b = clampf(v * 1.08f + 4, 0, 255), g = v * .97f, m = 0;
        for (int i = 0; i < 3; i++) m |= (x >> i & 1) << (2 * i) | (y >> i & 1) << (2 * i + 1);
        d[(y >> 3) * 512 + (x >> 3) * 64 + m] = (u32)(v * .92f) << 24 | (u32)g << 16 | (u32)b << 8 | 255;
    }
    C3D_TexFlush(&t_gloss);
    C3D_TexSetFilter(&t_gloss, GPU_LINEAR, GPU_LINEAR);
}

// ------------------------------------------------------------------ frame setup
static Camera cam;
static Env envr;
static C3D_Mtx proj3d, proj2d[2];
static C3D_FogLut foglut; static float fogkey[2] = { -1, -1 };
static float tanx, eyeoff, day3d;
static void fog(bool on) {
    if (on && envr.fog1 > 0) { C3D_FogGasMode(GPU_FOG, GPU_PLAIN_DENSITY, false); C3D_FogColor(abgr(envr.fog, 255)); C3D_FogLutBind(&foglut); }
    else C3D_FogGasMode(GPU_NO_FOG, GPU_PLAIN_DENSITY, false);
}
void r_begin(const Camera *c, const Env *e) {
    leave();
    cam = *c; envr = *e;
    float fovy = c->fov * 3.14159265f / 180, near = c->near * .8f;
    tanx = tanf(fovy / 2) * 400 / 240;
    C3D_Mtx p, v;
    float focal = len(sub(G.eye, G.look)) * 1.15f;
    if (focal < 4) focal = 4;
    if (focal > 60) focal = 60;
    Mtx_PerspStereoTilt(&p, fovy, 400.0f / 240, near, FARZ, eyeoff * focal * .045f, focal, false);
    Mtx_Identity(&v);
    v.r[0].x = c->r.x; v.r[0].y = c->r.y; v.r[0].z = c->r.z;
    v.r[1].x = c->u.x; v.r[1].y = c->u.y; v.r[1].z = c->u.z;
    v.r[2].x = -c->f.x; v.r[2].y = -c->f.y; v.r[2].z = -c->f.z;
    Mtx_Multiply(&proj3d, &p, &v);
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uP, &proj3d);
    C3D_DepthMap(false, -1.0f / near, 0);                        // W-buffer: depth falls linearly from 1 at the eye to 0 at FARZ
    univ(uSun, e->sun, 0); unic(uSunC, e->sunc, .76f, 0); unic(uSkyC, e->skyc, 1.05f, 0); univ(uUp, G.cup, 0);
    univ(uCamR, c->r, 0); univ(uCamU, c->u, 0);
    day3d = ((e->sunc >> 16) + (e->sunc >> 8 & 255)) / 510.0f;
    if (e->fog1 > 0 && (fogkey[0] != e->fog0 || fogkey[1] != e->fog1)) {
        static float d[256];
        fogkey[0] = e->fog0; fogkey[1] = e->fog1;
        for (int i = 0; i <= 128; i++) {
            float z = FARZ * (1 - i / 128.0f), v = 1 - .96f * smoothf(e->fog0, e->fog1, z);
            if (i < 128) d[i] = v;
            if (i > 0) d[i + 127] = v - d[i - 1];
        }
        nanck(d, 256, 1000);
        FogLut_FromArray(&foglut, d);
    }
    fog(false);
    mode = MD_NONE;
}
static u32 mix8(u32 a, u32 b, float t) {
    int k = t * 256;
    return ((a & 0xff00ff) * (256 - k) + (b & 0xff00ff) * k) >> 8 & 0xff00ff | (((a & 0xff00) * (256 - k) + (b & 0xff00) * k) >> 8 & 0xff00);
}
void r_sky(u32 top, u32 haze, V3 up) {
    qstate(MD_SPRITE, &t_fx, false);
    V3 t = tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up), b = cross(up, t), ring[2][25];
    static const float el[10] = { -90, -45, -6, 2, 9, 17, 27, 40, 60, 90 }, mk[10] = { 0, 0, 0, .1f, .26f, .45f, .64f, .82f, .95f, 1 };
    float sunup = fmaxf(0, dot(envr.sun, up) + .25f);
    for (int j = 0; j < 10; j++) {
        float a = el[j] * .0174533f, y = sinf(a) * 300, r = cosf(a) * 300;
        for (int i = 0; i <= 24; i++) { float w = i * 6.2831853f / 24; ring[j & 1][i] = add(mul(up, y), add(mul(t, r * cosf(w)), mul(b, r * sinf(w)))); }
        if (j) for (int i = 0; i < 24; i++) {
            V3 p[4] = { ring[~j & 1][i], ring[~j & 1][i + 1], ring[j & 1][i + 1], ring[j & 1][i] };
            u32 c[4];
            for (int k = 0; k < 4; k++) {                        // brighter around the sun
                float g = powf(fmaxf(0, dot(p[k], envr.sun) / 300), 5) * .34f * fminf(1, sunup) * day3d * (envr.fog1 > 0);
                c[k] = abgr(mix8(mix8(haze, top, mk[k < 2 ? j - 1 : j]), 0xfff4d8, g), 255);
            }
            static const u8 o[6] = { 0, 1, 2, 0, 2, 3 };
            for (int k = 0; k < 6; k++) { V3 q = p[o[k]]; qv(q.x, q.y, q.z, .125f, .125f, c[o[k]]); }
        }
    }
}
static const float WU = (FX_WHITE % 4 + .5f) / 4, WV = 1 - (FX_WHITE / 4 + .5f) / 4;

// ------------------------------------------------------------------ models
typedef struct { float scale, radius; u32 polys, len1, len2, pad; } ModelHdr;
static u8 *models;
static inline const ModelHdr *model(int id, bool nearlod) { return (const ModelHdr *)(models + ((const u32 *)models)[id + 1 + (nearlod ? M_COUNT : 0)]); }
static int nverts, leafpass;                                              // 0 both lists, 1 solid only, 2 cards only
static void draw_model(int id, const C3D_Mtx *m, bool nearlod, bool mirror, float alpha, float gloss, float rim, u32 tint) {
    const ModelHdr *h = model(id, nearlod);
    bool any = false;
    for (int part = 0; part < 2; part++) {
        u32 n = part ? h->len2 : h->len1;
        if (!n || leafpass == 2 - part) continue;
        leave();
        set_mode(part ? MD_LEAF : MD_MODEL);
        tbind(0, part ? &t_fol : &t_atlas); tbind(1, &t_gloss);
        if (!part) {
            C3D_CullFace(mirror ? GPU_CULL_FRONT_CCW : GPU_CULL_BACK_CCW);
            int g = gloss * (.35f + .65f * day3d) * 255;
            C3D_TexEnvColor(C3D_GetTexEnv(1), 0xff000000 | g << 16 | g << 8 | g);
        }
        if (!any) { C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uM, m); unic(uTint, tint, 1, 1); set_buf(h + 1, 32, 5); any = true; }
        uni(uMisc, alpha, rim, part ? .8f : .06f, part ? .25f : .94f);
        nverts += n;
        C3D_DrawArrays(GPU_TRIANGLES, part ? h->len1 : 0, n);
    }
}
static void mtx(C3D_Mtx *o, V3 r, V3 u, V3 f, V3 p) {
    o->r[0].x = r.x; o->r[0].y = u.x; o->r[0].z = f.x; o->r[0].w = p.x;
    o->r[1].x = r.y; o->r[1].y = u.y; o->r[1].z = f.y; o->r[1].w = p.y;
    o->r[2].x = r.z; o->r[2].y = u.z; o->r[2].z = f.z; o->r[2].w = p.z;
    o->r[3].x = o->r[3].y = o->r[3].z = 0; o->r[3].w = 1;
}
void r_model(int id, const Xf *m, float s, int flags, float alpha) {
    C3D_Mtx t;
    V3 p = sub(m->p, cam.eye);
    mtx(&t, mul(m->r, flags & RF_MIRROR ? -s : s), mul(m->u, s), mul(m->f, s), p);
    float d = len(p), g = id <= M_HERO_SHIN ? .55f : id == M_SHIP || id == M_GATE ? .7f : id == M_CRYSTAL || id == M_SHARD ? 1 : .14f;
    fog(true);
    draw_model(id, &t, d < 26 + model(id, false)->radius * s * 3, flags & RF_MIRROR, alpha, g, .8f, 0xffffff);
    fog(false);
}

// ------------------------------------------------------------------ sprites
static void cell(int fx, float *u0, float *v0, float *u1, float *v1) {
    *u0 = (fx % 4 + .012f) / 4; *u1 = (fx % 4 + .988f) / 4; *v0 = 1 - (fx / 4 + .012f) / 4; *v1 = 1 - (fx / 4 + .988f) / 4;
}
static bool additive(int fx) { return fx == FX_GLOW || fx == FX_STAR || fx == FX_FLARE || fx == FX_SPARK || fx == FX_STREAK || fx == FX_HALO; }
static void sprite(V3 p, V3 x, V3 y, int fx, u32 rgb, float a) {
    float u0, v0, u1, v1;
    qstate(MD_SPRITE, &t_fx, additive(fx));
    cell(fx, &u0, &v0, &u1, &v1);
    quad3(sub(sub(p, x), y), sub(add(p, x), y), add(add(p, x), y), add(sub(p, x), y), u0, v0, u1, v1, abgr(rgb, clampf(a, 0, 1) * 255));
}
void r_fx(V3 pos, float size, int fx, u32 rgb, float alpha) {
    V3 d = sub(pos, cam.eye);
    float z = dot(d, cam.f);
    if (z < .3f || alpha < .01f || fabsf(dot(d, cam.r)) > z * tanx * 1.1f + size) return;
    sprite(d, mul(cam.r, size), mul(cam.u, size), fx, rgb, alpha);
}
void r_quad(V3 pos, V3 up, float size, int fx, u32 rgb, float alpha) {
    V3 t = tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up), b = cross(t, up);
    sprite(sub(pos, cam.eye), mul(b, size), mul(t, size), fx, rgb, alpha);
}
void r_streak(V3 a, V3 b, float w, u32 rgb, float alpha) {
    V3 m = sub(mul(add(a, b), .5f), cam.eye), h = mul(sub(b, a), .5f);
    sprite(m, mul(nrm(cross(h, m)), w), h, FX_STREAK, rgb, alpha);
}

// ------------------------------------------------------------------ globe
#define GS 40
#define GR 20
static QV *gverts;
static void build_globe(void) {
    QV *q = gverts = linearAlloc(GS * GR * 6 * sizeof(QV));
    for (int j = 0; j < GR; j++) for (int i = 0; i < GS; i++) for (int k = 0; k < 6; k++) {
        static const u8 X[6] = { 0, 1, 1, 0, 1, 0 }, Y[6] = { 1, 1, 0, 1, 0, 0 };
        float la = 1.5707963f - (j + Y[k]) * 3.14159265f / GR, lo = -(i + X[k]) * 6.2831853f / GS;
        *q++ = (QV){ cosf(la) * cosf(lo), sinf(la), cosf(la) * sinf(lo), 1 - (float)(i + X[k]) / GS, 1 - (float)(j + Y[k]) / GR, 0xffffffff };
    }
    GSPGPU_FlushDataCache(gverts, GS * GR * 6 * sizeof(QV));
}
void r_globe(int i, V3 pos, float R) {
    leave();
    set_mode(MD_GLOBE);
    C3D_Mtx m;
    mtx(&m, v3(R, 0, 0), v3(0, R, 0), v3(0, 0, R), sub(pos, cam.eye));
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uM, &m);
    tbind(0, &t_globe[i]);
    set_buf(gverts, sizeof(QV), 3);
    C3D_DrawArrays(GPU_TRIANGLES, 0, GS * GR * 6);
}

// ------------------------------------------------------------------ planet terrain
#define N 96
#define NCH 6
#define CE (N / NCH)
#define NCHUNK (6 * NCH * NCH)
#define NV (6 * (N + 1) * (N + 1))
static QV *tv, *wv;
static u16 *idx[3];
static struct { V3 dir, c; float ca, sa; bool wet; } chunk[NCHUNK];
static int building = 6, curp = -1;
static float gridx[N + 1];
static const Planet *bp;
typedef struct { C3D_Mtx m; V3 p, up; float r, sr; u16 model; bool tuft; } PropG;
static PropG *propg; static int npropg;

static V3 dirof(int f, int i, int j) {
    float u = gridx[i], v = gridx[j];
    return nrm(v3(FACES[f][0][0] + FACES[f][1][0] * u + FACES[f][2][0] * v, FACES[f][0][1] + FACES[f][1][1] * u + FACES[f][2][1] * v, FACES[f][0][2] + FACES[f][1][2] * u + FACES[f][2][2] * v));
}
static void build_index(void) {
    for (int l = 0; l < 3; l++) {
        int s = 1 << l, c = CE / s;
        u16 *q = idx[l] = linearAlloc(NCHUNK * c * c * 6 * 2);
        for (int k = 0; k < NCHUNK; k++) {
            int f = k / 36, base = f * (N + 1) * (N + 1) + (k / 6 % 6) * CE * (N + 1) + (k % 6) * CE;
            for (int j = 0; j < c; j++) for (int i = 0; i < c; i++) {
                int a = base + j * s * (N + 1) + i * s, b = a + s, d = a + s * (N + 1), e = d + s;
                *q++ = a; *q++ = b; *q++ = e; *q++ = a; *q++ = e; *q++ = d;
            }
        }
        GSPGPU_FlushDataCache(idx[l], NCHUNK * c * c * 12);
    }
}
static void build_face(int f) {
    const PlanetHdr *h = bp->h;
    int fb = f * (N + 1) * (N + 1);
    u32 sc = PINFO[curp].sea;
    for (int j = 0; j <= N; j++) for (int i = 0; i <= N; i++) {
        int k = fb + j * (N + 1) + i;
        V3 d = dirof(f, i, j);
        float ht = bp->height[k] * (1.0f / 2048) - 8;
        int cl = 0, sh = 0, n = 0;
        for (int b = j - 1; b <= j; b++) for (int a = i - 1; a <= i; a++) if (a >= 0 && b >= 0 && a < N && b < N) { int m = bp->mat[(f * N + b) * N + a]; cl += m == 1; sh += m == 2; n++; }
        int w = 128 + (127 * cl - 128 * sh) / n;
        V3 p = mul(d, h->R + ht);
        tv[k] = (QV){ p.x, p.y, p.z, i * .125f, j * .125f, (((const u32 *)bp->color)[k] & 0xffffff) | (u32)w << 24 };
        p = mul(d, h->R + h->sea);
        float dep = h->sea - ht, day = curp == 4 ? 1 : .2f + .8f * smoothf(-.18f, .35f, dot(d, h->sun)), dk = clampf(1.12f - dep * .14f, .6f, 1.1f) * day;
        float foam = curp == 4 || curp == 2 ? 0 : clampf(1 - fabsf(dep - .1f) * 3.2f, 0, 1) * .6f * day;
        int r = clampf((sc >> 16) * dk + 235 * foam, 0, 255), g = clampf((sc >> 8 & 255) * dk + 245 * foam, 0, 255), b = clampf((sc & 255) * dk + 250 * foam, 0, 255);
        int al = curp == 4 || curp == 2 ? 255 : clampf(.52f + dep * .22f, .5f, .93f) * 255;
        wv[k] = (QV){ p.x, p.y, p.z, i * .125f, j * .125f, r | g << 8 | b << 16 | (u32)al << 24 };
    }
    for (int q = f * 36; q < f * 36 + 36; q++) {
        int x0 = q % 6 * CE, y0 = q / 6 % 6 * CE, mn = 65535, mx = 0;
        for (int j = 0; j <= CE; j++) for (int i = 0; i <= CE; i++) { int v = bp->height[fb + (y0 + j) * (N + 1) + x0 + i]; if (v < mn) mn = v; if (v > mx) mx = v; }
        V3 d = dirof(f, x0 + CE / 2, y0 + CE / 2);
        float top = h->R + mx / 2048.0f - 8, a = acosf(clampf(h->R * .97f / top, -1, 1)) + .19f;
        chunk[q].dir = d; chunk[q].c = mul(d, h->R + (mn + mx) / 4096.0f - 8); chunk[q].ca = cosf(a); chunk[q].sa = sinf(a);
        chunk[q].wet = h->sea > -50 && mn < (h->sea + 8) * 2048;
    }
}
void pl_load_planet(int i) { curp = i; bp = &planets[i]; building = 0; npropg = bp->h->nprops; }
bool pl_planet_ready(void) { return building >= 7; }
static void build_step(void) {
    if (building >= 7) return;
    if (building < 6) { build_face(building++); return; }
    GSPGPU_FlushDataCache(tv, NV * sizeof(QV));
    GSPGPU_FlushDataCache(wv, NV * sizeof(QV));
    for (int k = 0; k < npropg; k++) {
        const Prop *p = &bp->props[k];
        const ModelHdr *h = model(p->model, false);
        V3 up = p->dir, t = turn(tangent(fabsf(up.y) < .9f ? v3(0, 1, 0) : v3(1, 0, 0), up), up, p->yaw * .0245f);
        float s = p->scale * (1.0f / 64);
        V3 pos = mul(up, bp->h->R + planet_height(bp, up) - .04f);
        Xf m = xf_make(pos, up, t);
        propg[k] = (PropG){ .p = pos, .up = up, .r = h->radius * s, .sr = p->solid ? fminf(h->radius * s * .5f, 1.9f) : h->radius * s * .35f, .model = p->model, .tuft = h->len1 == 0 };
        mtx(&propg[k].m, mul(m.r, s), mul(m.u, s), mul(m.f, s), pos);
    }
    building++;
}
static bool seen(V3 d, float r, float zmax, float *z) {
    *z = dot(d, cam.f);
    float k = tanx * 1.06f + fabsf(eyeoff) * .1f;
    return *z > -r && *z < zmax + r && fabsf(dot(d, cam.r)) < *z * k + r * 1.6f && fabsf(dot(d, cam.u)) < *z * tanx * .62f + r * 1.35f;
}
static int vis[NCHUNK], nvis, vlod;
void r_terrain(const Planet *p, int index, V3 up, float alt, float t) {
    leave();
    float R = p->h->R, A = acosf(clampf(R * .97f / (R + fmaxf(alt, .5f)), -1, 1)), ca = cosf(A), sa = sinf(A), z;
    vlod = alt < 45 ? 0 : alt < 130 ? 1 : 2;
    nvis = 0;
    for (int i = 0; i < NCHUNK; i++) if (dot(chunk[i].dir, up) > ca * chunk[i].ca - sa * chunk[i].sa && seen(sub(chunk[i].c, cam.eye), 9.5f, alt < 13 ? 60 : 400, &z)) vis[nvis++] = i;
    set_mode(MD_TERRAIN);
    fog(true);
    C3D_Mtx m;
    mtx(&m, v3(1, 0, 0), v3(0, 1, 0), v3(0, 0, 1), mul(cam.eye, -1));
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uM, &m);
    unic(uTint, 0xffffff, 1, 1);
    uni(uTc0, 1.5f, 1.5f, 0, 0); uni(uTc1, 1, 1, .3f, .1f); uni(uTc2, 1.5f, 1.5f, 0, 0);
    for (int i = 0; i < 3; i++) tbind(i, &t_ground[index][i]);
    set_buf(tv, sizeof(QV), 3);
    int n = CE >> vlod; n = n * n * 6;
    for (int i = 0; i < nvis; i++) C3D_DrawElements(GPU_TRIANGLES, n, C3D_UNSIGNED_SHORT, idx[vlod] + vis[i] * n);
    if (alt > 40) { fog(false); return; }
    static u16 pv[2048]; static float pz[2048]; int np = 0;
    for (int i = 0; i < npropg && np < 2048; i++) {
        V3 d = sub(propg[i].p, cam.eye);
        if (seen(d, propg[i].r, propg[i].tuft ? 30 : 58, &z)) { pv[np] = i; pz[np++] = z; }
    }
    // soft contact shadows first, then everything solid, then leaves and grass
    if (alt < 13) for (int i = 0; i < np; i++) if (!propg[pv[i]].tuft && pz[i] < 34) r_quad(mad(propg[pv[i]].p, propg[pv[i]].up, .1f), propg[pv[i]].up, propg[pv[i]].sr, FX_SHADOW, 0x080c20, .42f * smoothf(34, 24, pz[i]));
    leave();
    fog(true);
    for (leafpass = 1; leafpass < 3; leafpass++) for (int i = 0; i < np; i++) {
        const PropG *g = &propg[pv[i]];
        C3D_Mtx q = g->m;
        q.r[0].w -= cam.eye.x; q.r[1].w -= cam.eye.y; q.r[2].w -= cam.eye.z;
        draw_model(g->model, &q, pz[i] < 24, false, 1, .1f, leafpass == 2 ? .2f : .6f, 0xffffff);
    }
    leafpass = 0;
    fog(false);
}
void r_water(const Planet *p, V3 up, float alt, float t) {
    if (p->h->sea < -50) return;
    leave();
    set_mode(MD_WATER);
    fog(curp != 4 || alt > 50);
    C3D_Mtx m;
    mtx(&m, v3(1, 0, 0), v3(0, 1, 0), v3(0, 0, 1), mul(cam.eye, -1));
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uM, &m);
    float s = curp == 2 ? 0 : curp == 4 ? .012f : .02f;
    unic(uTint, mix8(envr.fog, 0xffffff, .15f), 1, 1);
    uni(uMisc, 1, curp == 4 ? 0 : .75f, curp == 4 ? 0 : 1.1f * day3d, 0);
    float a = t * s, b = t * s * .7f;
    uni(uTc0, 2, 2, a - floorf(a), sinf(t * .4f) * .04f); uni(uTc1, curp == 2 ? 2 : 1.4f, curp == 2 ? 2 : 1.4f, -(b - floorf(b)), b * .8f - floorf(b * .8f));
    tbind(0, &t_ground[curp][3]); tbind(1, &t_ground[curp][3]);
    set_buf(wv, sizeof(QV), 3);
    int n = CE >> vlod; n = n * n * 6;
    for (int i = 0; i < nvis; i++) if (chunk[vis[i]].wet) C3D_DrawElements(GPU_TRIANGLES, n, C3D_UNSIGNED_SHORT, idx[vlod] + vis[i] * n);
    fog(false);
}

// ------------------------------------------------------------------ interface, in 192-line virtual pixels
static int target_;
void d_target(int b) {
    leave();
    target_ = b;
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uP, &proj2d[b]);
    fog(false);
    mode = MD_NONE;
}
static void rect2(float x, float y, float w, float h, float u0, float v0, float u1, float v1, u32 c0, u32 c1) {
    qv(x, y, 0, u0, v0, c0); qv(x, y + h, 0, u0, v1, c1); qv(x + w, y + h, 0, u1, v1, c1);
    qv(x, y, 0, u0, v0, c0); qv(x + w, y + h, 0, u1, v1, c1); qv(x + w, y, 0, u1, v0, c0);
}
void d_rect(int x, int y, int w, int h, u32 rgb, int a) { qstate(MD_2D, &t_fx, false); u32 c = abgr(rgb, a > 255 ? 255 : a < 0 ? 0 : a); rect2(x, y, w, h, WU, WV, WU, WV, c, c); }
void d_grad(int x, int y, int w, int h, u32 a, u32 b) { qstate(MD_2D, &t_fx, false); rect2(x, y, w, h, WU, WV, WU, WV, abgr(a, 255), abgr(b, 255)); }
static int glyph(int font, char ch, int *u, int *v, int *s) {
    int c = (u8)ch;
    if (font && c >= 'a' && c <= 'z') c -= 32;
    c -= 32;
    if (c < 0 || c >= (font ? 60 : 95)) c = 0;
    if (font) { *u = c % 15 * 17; *v = 60 + c / 15 * 17; *s = 17; } else { *u = c % 21 * 12; *v = c / 21 * 12; *s = 12; }
    return FONT_ADV[font][c];
}
int text_w(int font, const char *s) { int w = 0, a, b, c; for (; *s; s++) w += glyph(font, *s, &a, &b, &c); return w; }
void d_text(int font, int x, int y, const char *s, u32 rgb) {
    qstate(MD_2D, &t_font, false);
    u32 col = abgr(rgb, 255);
    for (; *s; s++) {
        int u, v, n, a = glyph(font, *s, &u, &v, &n);
        float w = a + 2 < n ? a + 2 : n;
        if (*s != ' ') rect2(x - 1, y + .5f, w, n - 1, u / 256.f, 1 - (v + .5f) / 128.f, (u + w) / 256.f, 1 - (v + n - .5f) / 128.f, col, col);
        x += a;
    }
}
void d_fx(int fx, float cx, float cy, float w, float h, u32 rgb, int a, float rot) {
    float u0, v0, u1, v1, c = cosf(rot), s = sinf(rot);
    qstate(MD_2D, &t_fx, false);
    cell(fx, &u0, &v0, &u1, &v1);
    u32 col = abgr(rgb, a);
    static const signed char X[6] = { -1, -1, 1, -1, 1, 1 }, Y[6] = { -1, 1, 1, -1, 1, -1 };
    for (int i = 0; i < 6; i++) { float x = X[i] * w, y = Y[i] * h; qv(cx + x * c - y * s, cy + x * s + y * c, 0, X[i] < 0 ? u0 : u1, Y[i] < 0 ? v0 : v1, col); }
}
void d_icon(int icon, int x, int y, int size, bool shadow) {
    qstate(MD_2D, &t_icons, false);
    float u = (icon % 10 * 100 + 2) / 1024.f, v = 1 - (icon / 10 * 100 + 2) / 1024.f, e = 96 / 1024.f;
    if (shadow) rect2(x + 1, y + 1, size, size, u, v, u + e, v - e, 0xa0000000, 0xa0000000);
    rect2(x, y, size, size, u, v, u + e, v - e, 0xffffffff, 0xffffffff);
}
void d_logo(int x, int y) { qstate(MD_2D, &t_logo, false); rect2(x, y, 256, 64, 0, 1, 1, 0, 0xffffffff, 0xffffffff); }
void d_globe(int x, int y) {                                      // the radar is a real sphere here
    leave();
    mode = MD_NONE;
    set_mode(MD_GLOBE);
    C3D_DepthTest(false, GPU_ALWAYS, GPU_WRITE_COLOR);
    float H = GLOBE / 2, cx = x + H, cy = y + H;
    V3 r = cross(G.cam, G.up), f = G.cam, u = G.up;
    C3D_Mtx m;
    mtx(&m, v3(r.x * H, -f.x * H, u.x * .4f), v3(r.y * H, -f.y * H, u.y * .4f), v3(r.z * H, -f.z * H, u.z * .4f), v3(cx, cy, 0));
    C3D_FVUnifMtx4x4(GPU_VERTEX_SHADER, uM, &m);
    tbind(0, &t_map[G.near]);
    set_buf(gverts, sizeof(QV), 3);
    C3D_DrawArrays(GPU_TRIANGLES, 0, GS * GR * 6);
    mode = MD_NONE;
}

// ------------------------------------------------------------------ saves
bool sv_load(void *p, int n) { FILE *f = fopen("sdmc:/3ds/stardrifter.sav", "rb"); if (!f) return false; bool ok = fread(p, 1, n, f) == (size_t)n; fclose(f); return ok; }
#include <sys/stat.h>
void sv_save(const void *p, int n) { mkdir("sdmc:/3ds", 0777); FILE *f = fopen("sdmc:/3ds/stardrifter.sav", "wb"); if (f) { fwrite(p, 1, n, f); fclose(f); } }

#ifdef DEBUG
static void debug_script(void) {                                  // sdmc:/cmd.txt holds one command for the common test hook
    extern volatile int dbg_cmd; extern volatile float dbg_yaw;
    static int n;
    if (n++ % 15) return;
    FILE *f = fopen("sdmc:/cmd.txt", "rb");
    if (!f) return;
    int c = 0; float y = 0;
    fscanf(f, "%d %f", &c, &y);
    fclose(f);
    remove("sdmc:/cmd.txt");
    if (c == 100) start_game(true);
    else if (c == 99) in.down |= (int)y;
    else { dbg_yaw = y; dbg_cmd = c; }
}
#endif

// ------------------------------------------------------------------ startup monitor
// If the first frames never finish, say where it stopped: on the bottom screen and in sdmc:/3ds/stardrifter-log.txt
static volatile int stage, frames;
static bool isnew3;
static void monitor(void *arg) {
    int s = -1, f = -1, still = 0;
    while (frames < 120 && still < 75) {
        svcSleepThread(200000000LL);
        if (s == stage && f == frames) still++; else still = 0;
        s = stage; f = frames;
    }
    if (frames >= 120) return;
    char t[200];
    snprintf(t, sizeof t, "Stardrifter stopped while starting\nstage %d frame %d new %d\nlinear free %lu vram free %lu\n", s, f, isnew3, (unsigned long)linearSpaceFree(), (unsigned long)vramSpaceFree());
    mkdir("sdmc:/3ds", 0777);
    FILE *o = fopen("sdmc:/3ds/stardrifter-log.txt", "wb");
    if (o) { fputs(t, o); fclose(o); }
    consoleInit(GFX_BOTTOM, NULL);
    printf("%s\nPlease send a photo of this screen.\nHold POWER to turn off.\n", t);
}

int main(void) {
    osSetSpeedupEnable(true);
    gfxInitDefault();
    romfsInit();
    bool isnew = false;
    APT_CheckNew3DS(&isnew);
    isnew3 = isnew;
    s32 prio = 0x30;
    svcGetThreadPriority(&prio, CUR_THREAD_HANDLE);
    threadCreate(monitor, NULL, 16 * 1024, prio - 2, -2, true);
    stage = 1;
    C3D_Init(0x180000);
    prog_load(&lit, lit_shbin, lit_shbin_size, true);
    prog_load(&flat, flat_shbin, flat_shbin_size, false);
    prog_load(&water, water_shbin, water_shbin_size, false);
#define U(v, n) v = shaderInstanceGetUniformLocation(lit.p.vertexShader, n)
    U(uP, "projection"); U(uM, "model"); U(uSun, "sunDir"); U(uSunC, "sunCol"); U(uSkyC, "skyCol"); U(uUp, "upDir"); U(uCamR, "camR"); U(uCamU, "camU");
    U(uMisc, "misc"); U(uTint, "tint"); U(uTc0, "tc0"); U(uTc1, "tc1"); U(uTc2, "tc2");
    u32 fmt = GX_TRANSFER_FLIP_VERT(0) | GX_TRANSFER_OUT_TILED(0) | GX_TRANSFER_RAW_COPY(0) | GX_TRANSFER_IN_FORMAT(GX_TRANSFER_FMT_RGBA8) | GX_TRANSFER_OUT_FORMAT(GX_TRANSFER_FMT_RGB8);
    // one supersampled target for 2D viewing, two plain ones for stereoscopic 3D
    C3D_RenderTarget *mono = C3D_RenderTargetCreate(480, isnew ? 800 : 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8);
    C3D_RenderTarget *eye[2] = { C3D_RenderTargetCreate(240, 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8), C3D_RenderTargetCreate(240, 400, GPU_RB_RGBA8, GPU_RB_DEPTH24_STENCIL8) };
    C3D_RenderTarget *bot = C3D_RenderTargetCreate(240, 320, GPU_RB_RGBA8, -1);
    u32 aa = fmt | GX_TRANSFER_SCALING(isnew ? GX_TRANSFER_SCALE_XY : GX_TRANSFER_SCALE_X);
    C3D_RenderTargetSetOutput(mono, GFX_TOP, GFX_LEFT, aa);
    C3D_RenderTargetSetOutput(bot, GFX_BOTTOM, GFX_LEFT, fmt);

    stage = 2;
    char b[24];
    tex(&t_atlas, "atlas", false, true); tex(&t_fol, "foliage", false, true); tex(&t_fx, "fx", false, true); tex(&t_font, "font", false, false);
    tex(&t_logo, "logo", false, false); tex(&t_icons, "icons", false, false);
    for (int i = 0; i < 6; i++) {
        snprintf(b, sizeof b, "globe%d", i); tex(&t_globe[i], b, true, true);
        snprintf(b, sizeof b, "map%d", i); tex(&t_map[i], b, true, true);
        for (int k = 0; k < 4; k++) { snprintf(b, sizeof b, "g%d%d", i, k); tex(&t_ground[i][k], b, true, true); }
        snprintf(b, sizeof b, "planet%d.bin", i);
        planet_parse(&planets[i], load(b, NULL, false), true);
    }
    stage = 3;
    make_gloss();
    models = load("models.bin", NULL, true);
    for (int i = 0; i < 2; i++) qbuf[i] = linearAlloc(MAXQ * sizeof(QV));
    tv = linearAlloc(NV * sizeof(QV)); wv = linearAlloc(NV * sizeof(QV));
    propg = malloc(2048 * sizeof(PropG));
    for (int i = 0; i <= N; i++) gridx[i] = grid_unwarp(i * 2.0f / N - 1);
    build_index();
    build_globe();
    Mtx_Identity(&ident);
    Mtx_OrthoTilt(&proj2d[0], 0, 320, 192, 0, 1, -1, true);
    Mtx_OrthoTilt(&proj2d[1], 0, 256, 192, 0, 1, -1, true);
    stage = 4;
    snd_init();
    stage = 5;
    game_init();
    stage = 6;
    u64 last = svcGetSystemTick();
    bool was3d = false;
    while (aptMainLoop()) {
        hidScanInput();
        u32 h = hidKeysHeld(), ph = in.held;
        static const u32 K[12][2] = { { KEY_A, K_A }, { KEY_B, K_B }, { KEY_X, K_X }, { KEY_Y, K_Y }, { KEY_L, K_L }, { KEY_R, K_R }, { KEY_START, K_START }, { KEY_SELECT, K_SELECT }, { KEY_DUP, K_UP }, { KEY_DDOWN, K_DOWN }, { KEY_DLEFT, K_LEFT }, { KEY_DRIGHT, K_RIGHT } };
        in.held = 0;
        for (int i = 0; i < 12; i++) if (h & K[i][0]) in.held |= K[i][1];
        if (h & KEY_ZL) in.held |= K_L;
        if (h & KEY_ZR) in.held |= K_R;
        in.down = in.held & ~ph;
        circlePosition cp, cs = { 0, 0 };
        hidCircleRead(&cp);
        if (isnew) hidCstickRead(&cs);
        #define AX(v) (abs(v) < 22 ? 0 : clampf((v) / 148.0f, -1, 1))
        in.ax = clampf(AX(cp.dx) + !!(h & KEY_DRIGHT) - !!(h & KEY_DLEFT), -1, 1);
        in.ay = clampf(AX(cp.dy) + !!(h & KEY_DUP) - !!(h & KEY_DDOWN), -1, 1);
        in.cx = AX(cs.dx);
        in.touch = h & KEY_TOUCH; in.tdown = hidKeysDown() & KEY_TOUCH;
        if (in.touch) { touchPosition t; hidTouchRead(&t); in.tx = t.px * 4 / 5; in.ty = t.py * 4 / 5; }
        u64 now = svcGetSystemTick();
        float dt = (now - last) / (float)SYSCLOCK_ARM11;
        last = now;
        dt = clampf(dt, .001f, .066f);
#ifdef DEBUG
        extern void debug_step(void);
        debug_script(); debug_step();
#endif
#ifdef DEBUG
        { static int fc; static float ft; ft += dt; if (++fc == 60) { char q[80]; snprintf(q, sizeof q, "SD verts %d ms %.1f mus %d pos %lu 3d %.2f new %d mem %lu", nverts, ft * 1000 / 60, ndspChnIsPlaying(0), ndspChnGetSamplePos(0), osGet3DSliderState(), isnew, linearSpaceFree()); { FILE *f = fopen("sdmc:/stat.txt", "ab"); if (f) { fprintf(f, "%s\n", q); fclose(f); } } fc = 0; ft = 0; } nverts = 0; }
#endif
        game_update(dt);
        build_step();
        float sl = osGet3DSliderState();
        bool s3 = sl > .02f;
        if (s3 != was3d) {
            C3D_FrameSync();
            gfxSet3D(s3);
            if (s3) { C3D_RenderTargetDetachOutput(mono); C3D_RenderTargetSetOutput(eye[0], GFX_TOP, GFX_LEFT, fmt); C3D_RenderTargetSetOutput(eye[1], GFX_TOP, GFX_RIGHT, fmt); }
            else { C3D_RenderTargetDetachOutput(eye[0]); C3D_RenderTargetDetachOutput(eye[1]); C3D_RenderTargetSetOutput(mono, GFX_TOP, GFX_LEFT, aa); }
            was3d = s3;
        }
        C3D_FrameBegin(C3D_FRAME_SYNCDRAW);
        qf ^= 1; qn = qs = 0;
        for (int e = 0; e < (s3 ? 2 : 1); e++) {
            C3D_RenderTarget *t = s3 ? eye[e] : mono;
            C3D_RenderTargetClear(t, C3D_CLEAR_ALL, 0x000000ff, 0);
            C3D_FrameDrawOn(t);
            curprog = NULL; mode = MD_NONE; bound[0] = bound[1] = bound[2] = NULL;
            eyeoff = s3 ? (e ? sl : -sl) : 0;
            game_draw();
            leave();
        }
        C3D_RenderTargetClear(bot, C3D_CLEAR_COLOR, 0x000000ff, 0);
        C3D_FrameDrawOn(bot);
        curprog = NULL; mode = MD_NONE; bound[0] = bound[1] = bound[2] = NULL;
        d_target(1);
        ui_draw();
        leave();
        for (int i = 0; i < qn; i++) nanck(&qbuf[qf][i].x, 5, 2000);
        GSPGPU_FlushDataCache(qbuf[qf], qn * sizeof(QV));
        C3D_FrameEnd(0);
        frames++;
    }
    snd_exit();
    C3D_Fini();
    romfsExit();
    gfxExit();
    return 0;
}
