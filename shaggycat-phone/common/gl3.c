// The modern half of the engine: the same list of things as eng.c, drawn with OpenGL ES 3. Light adds up as it does in nature (no ceiling at white), falls through a large soft shadow picture, and meets materials: fur of real hairs, wood, stone, metal, cloth, leaves. At the end what is brighter than white spills over, and the picture is exposed like film.
#include <GLES3/gl3.h>
#include "modern_glsl.h"
#define SHN SHDOTS
int e_chipgone;      // the graphics chip was reset and has forgotten everything (GL_CONTEXT_LOST): the platform makes a new start
#ifndef DELUXE
#define G_air ""
#endif
static void corners(int k, GLuint b); static const float QU[4][3] = { { -1, -1, 0 }, { 1, -1, 0 }, { -1, 1, 0 }, { 1, 1, 0 } };
#ifdef DELUXE
static void deluxe_(void);
#endif
enum { V_MODEL = 1, V_TEX = 2, V_ALPHA = 4, V_CUT = 8, V_LIGHT = 16, V_SHADOW = 32, V_FOG = 64, V_THROW = 128, V_NRM = 256, V_WAVE = 512, V_FUR = 1024, V_TWO = 2048, V_FLAT = 4096, V_WATER = 8192, V_GLOW = 16384, V_SWAY = 32768, V_PRE = 65536, V_MIRROR = 131072 };
typedef struct { GLuint p; int key; GLint P, S, B, T, U, O, C, A, X, Y, R, sun, sunc, fil, filc, sky, gnd, fog, fogc, gloss, dark, time, dusk, fur, mat_, lp, lc, nl, G, near, dof; } Prog; 
#ifdef DELUXE
#define NPROG 200
#else
#define NPROG 96
#endif
static Prog prog[NPROG]; static int nprog; static Prog down_, up_, film_, rays_, nook_, soft_, flat_[3];
#ifdef DELUXE
static struct { Prog *p; GLuint v, f; } begun[200]; static int nbegun, lazy, made_;      /* made_: how often everything was given to the graphics chip */
#endif
static GLuint piece(GLenum k, const char *d, const char *b) { const char *s[5] = { "#version 300 es\n", d, G_all, G_air, b };
#ifdef SHOWN      /* tests: every shader into a file, for the validator */
    if (getenv("SHDUMP")) { static int n; char f[300]; snprintf(f, sizeof f, "%s/s%03d.%s", getenv("SHDUMP"), n++, k == GL_VERTEX_SHADER ? "vert" : "frag"); FILE *o = fopen(f, "w"); if (o) { for (int i = 0; i < 5; i++) fputs(s[i], o); fclose(o); } }
#endif
#ifdef SHOWN      /* tests: another wording of a line, to try things without building: SHREP="old|new" */
    { const char *r = getenv("SHREP"), *c = r ? strchr(r, '|') : 0; if (c) { int n = c - r; char o[400]; memcpy(o, r, n); o[n] = 0; for (int i = 3; i < 5; i++) { const char *q = strstr(s[i], o); if (!q) continue; char *z = malloc(strlen(s[i]) + strlen(c) + 1); memcpy(z, s[i], q - s[i]); strcpy(z + (q - s[i]), c + 1); strcat(z, q + n); s[i] = z; } } }
#endif
    GLuint g = glCreateShader(k); glShaderSource(g, 5, s, 0); glCompileShader(g);
#ifdef DELUXE
    if (lazy) return g;
#endif
    GLint ok; glGetShaderiv(g, GL_COMPILE_STATUS, &ok); if (!ok) { char l[1500]; glGetShaderInfoLog(g, sizeof l, 0, l); SAY("shader: %s\n%s\n", l, d); } return g; }
static void named(Prog *p);
static void link_(Prog *p, const char *d, const char *vs, const char *fs) {
    p->p = glCreateProgram();
#ifdef DELUXE
    if (lazy && nbegun < 200) { GLuint a = piece(GL_VERTEX_SHADER, d, vs), b = piece(GL_FRAGMENT_SHADER, d, fs); glAttachShader(p->p, a); glAttachShader(p->p, b); glLinkProgram(p->p); begun[nbegun].p = p; begun[nbegun].v = a; begun[nbegun++].f = b; return; }
#endif
    GLuint v = piece(GL_VERTEX_SHADER, d, vs), f = piece(GL_FRAGMENT_SHADER, d, fs); glAttachShader(p->p, v); glAttachShader(p->p, f); glLinkProgram(p->p); GLint ok; glGetProgramiv(p->p, GL_LINK_STATUS, &ok); if (!ok) { char l[800]; glGetProgramInfoLog(p->p, sizeof l, 0, l); SAY("link: %s\n%s\n", l, d); } glDeleteShader(v); glDeleteShader(f); named(p);
}
static void named(Prog *p) {
    #define L(n) p->n = glGetUniformLocation(p->p, #n)
    L(A); L(X); L(Y); L(R); L(P); L(S); L(B); L(T); L(U); L(O); L(C); L(sun); L(sunc); L(fil); L(filc); L(sky); L(gnd); L(fog); L(fogc); L(gloss); L(dark); L(time); L(dusk); L(fur); L(mat_); L(lp); L(lc); L(nl); L(G); L(near); L(dof); glUseProgram(p->p); static const char *const SN[] = { "s0", "s1", "s2", "sh", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11", "s12", "s13", "s14" }; for (int i = 0; i < 15; i++) { GLint l = glGetUniformLocation(p->p, SN[i]); if (l >= 0) glUniform1i(l, i); }
}
#ifdef DELUXE
// On a computer every shader is begun first and asked about later: the driver works on many at a time
static void ended_(int i) { Prog *p = begun[i].p; GLint ok; glGetProgramiv(p->p, GL_LINK_STATUS, &ok); if (!ok) { char l[1500]; GLuint g[2] = { begun[i].v, begun[i].f }; for (int j = 0; j < 2; j++) { glGetShaderiv(g[j], GL_COMPILE_STATUS, &ok); if (!ok) { glGetShaderInfoLog(g[j], sizeof l, 0, l); SAY("shader %x: %s\n", p->key, l); } } glGetProgramInfoLog(p->p, sizeof l, 0, l); SAY("link %x: %s\n", p->key, l); } glDeleteShader(begun[i].v); glDeleteShader(begun[i].f); named(p); }
static void linked(void) { for (int i = 0; i < nbegun; i++) ended_(i); nbegun = lazy = 0; }
#endif
static Prog *cur_; static Prog *use(int key) {
    if (key < 0) { cur_ = 0; return 0; } if (cur_ && cur_->key == key) return cur_; for (int i = 0; i < nprog; i++) if (prog[i].key == key) { cur_ = prog + i; glUseProgram(cur_->p); return cur_; }
    if (nprog >= NPROG) return prog; Prog *p = prog + nprog++; memset(p, 0, sizeof *p); p->key = key;
#ifdef SHOWN
    if (getenv("KEYLOG")) { FILE *l = fopen(getenv("KEYLOG"), "a"); if (l) fprintf(l, "%d\n", key), fclose(l); }
#endif
     static const char *const W[] = { "MODEL", "TEX", "ALPHA", "CUT", "LIGHT", "SHADOW", "FOG", "THROW", "NRM", "WAVE", "FUR", "TWO", "FLAT", "WATER", "GLOW", "SWAY", "PRE", "MIRROR" }; char d[480] = ""; for (int i = 0; i < 18; i++) if (key >> i & 1) strcat(d, "#define "), strcat(d, W[i]), strcat(d, "\n"); link_(p, d, G_vs, G_fs); return cur_ = p;
}
// ------------------------------------------------------------------ the pictures it is drawn on
#ifdef DELUXE
static int most_ = 4; static void ggiven(void);
#endif
static GLuint qbuf, sbuf, fbuf, shfb, shtx, detail, hairs, black; static struct { GLuint fb, tx, ms, msc, msd, dp; int w, h; } hd_; static struct { GLuint fb, tx; int w, h; } bl_[7], prv_, dep_, nk_[2]; static int seen_; int e_fx = 3; float e_dof[4], e_nook = 1.15f, e_nookr = .85f, znum_[2]; static int msaa = 4, half_, ext_; static float clock_, rs_ = 1; float e_sat = 1.04f, e_exp = 1.f, e_con = .10f, e_bloom = .055f, e_vig = .28f;
static void (*rtms)(GLenum, GLenum, GLenum, GLuint, GLint, GLsizei); static void (*rbms)(GLenum, GLsizei, GLenum, GLsizei, GLsizei); void *p_gl(const char *name);
static void tex_(int u, GLuint t) { static GLuint on[10]; if (u < 0) { memset(on, 255, sizeof on); return; } if (on[u] == t) return; on[u] = t; glActiveTexture(GL_TEXTURE0 + u); glBindTexture(u == 5 ? GL_TEXTURE_3D : u == 6 ? GL_TEXTURE_2D_ARRAY : GL_TEXTURE_2D, t); }
static GLuint plane(int w, int h, GLenum f, GLenum a, GLenum b) { GLuint t; glGenTextures(1, &t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, f, w, h, 0, a, b, 0); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); return t; }
static int whole(const char *n) { GLenum e = glCheckFramebufferStatus(GL_FRAMEBUFFER); if (e != GL_FRAMEBUFFER_COMPLETE) SAY("%s: %x\n", n, e); return e == GL_FRAMEBUFFER_COMPLETE; }
#ifdef DELUXE
static int tall_ = 1440;
#define TALL tall_
#define DEEP(x) (x)      /* what lies in the water is looked for in this picture: it has to be exact */
#else
#define TALL 1080
#define DEEP(x) MAX(2, (x) / 2)
#endif
#ifdef DELUXE
#define SOFTCUT 1
#else
#define SOFTCUT !k
#endif
static void canvases(void) {      // the picture with light beyond white, smoothed with four samples a dot, and smaller and smaller ones for the glow
    int h = MIN(scrh, TALL), w = (int)((s64)scrw * h / MAX(1, scrh)); w = MAX(64, (int)(w * rs_)) & ~1; h = MAX(64, (int)(h * rs_)) & ~1; if (hd_.w == w && hd_.h == h && hd_.fb) return; if (hd_.fb) { glDeleteFramebuffers(1, &hd_.fb); glDeleteTextures(1, &hd_.tx); if (hd_.ms) glDeleteFramebuffers(1, &hd_.ms); if (hd_.msc) glDeleteRenderbuffers(1, &hd_.msc); if (hd_.msd) glDeleteRenderbuffers(1, &hd_.msd); for (int i = 0; i < 7; i++) glDeleteFramebuffers(1, &bl_[i].fb), glDeleteTextures(1, &bl_[i].tx); } memset(&hd_, 0, sizeof hd_); hd_.w = w; hd_.h = h;
    GLenum F = half_ == 2 ? GL_R11F_G11F_B10F : half_ ? GL_RGBA16F : GL_RGB10_A2, A = half_ == 2 ? GL_RGB : GL_RGBA, B = half_ == 2 ? GL_HALF_FLOAT : half_ ? GL_HALF_FLOAT : GL_UNSIGNED_INT_2_10_10_10_REV; hd_.tx = plane(w, h, F, A, B); glGenFramebuffers(1, &hd_.fb); glBindFramebuffer(GL_FRAMEBUFFER, hd_.fb); glGenRenderbuffers(1, &hd_.msd); glBindRenderbuffer(GL_RENDERBUFFER, hd_.msd);
    if (msaa > 1 && rtms && rbms) { rbms(GL_RENDERBUFFER, msaa, GL_DEPTH_COMPONENT24, w, h); rtms(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, hd_.tx, 0, msaa); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, hd_.msd); if (!whole("smooth picture")) { rtms = 0; hd_.w = 0; canvases(); return; } }
    else { glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, hd_.tx, 0); if (msaa > 1) { glGenFramebuffers(1, &hd_.ms); glBindFramebuffer(GL_FRAMEBUFFER, hd_.ms); glRenderbufferStorageMultisample(GL_RENDERBUFFER, msaa, GL_DEPTH_COMPONENT24, w, h); glGenRenderbuffers(1, &hd_.msc); glBindRenderbuffer(GL_RENDERBUFFER, hd_.msc); glRenderbufferStorageMultisample(GL_RENDERBUFFER, msaa, F, w, h); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, hd_.msc); } else glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT24, w, h); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, hd_.msd); if (!whole("picture")) { if (msaa > 1) { msaa = 0; hd_.w = 0; canvases(); return; } if (half_) { half_ = half_ == 2 ? 1 : 0; hd_.w = 0; canvases(); return; } } }
    {      /* what the picture knows about itself, half as large: how far away everything is, how open every place, and the picture before */
        static struct { GLuint fb, tx; int w, h; } *H[4]; H[0] = (void *)&prv_; H[1] = (void *)&dep_; H[2] = (void *)nk_; H[3] = (void *)(nk_ + 1); seen_ = 0;
        for (int i = 0; i < 4; i++) { if (H[i]->fb) glDeleteFramebuffers(1, &H[i]->fb), glDeleteTextures(1, &H[i]->tx); int W = i == 1 ? DEEP(w) : MAX(2, w / 2), Q = i == 1 ? DEEP(h) : MAX(2, h / 2); H[i]->w = W; H[i]->h = Q; H[i]->tx = i == 1 ? plane(W, Q, GL_DEPTH_COMPONENT24, GL_DEPTH_COMPONENT, GL_UNSIGNED_INT) : i ? plane(W, Q, GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE) : plane(W, Q, F, A, B); if (i == 1) glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST), glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
            glGenFramebuffers(1, &H[i]->fb); glBindFramebuffer(GL_FRAMEBUFFER, H[i]->fb); glFramebufferTexture2D(GL_FRAMEBUFFER, i == 1 ? GL_DEPTH_ATTACHMENT : GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, H[i]->tx, 0); if (i == 1) { GLenum no = GL_NONE; glDrawBuffers(1, &no); glReadBuffer(GL_NONE); } if (!whole("depth")) e_fx = 0; } }
    for (int i = 0; i < 7; i++) { w = i == 6 ? hd_.w / 4 : MAX(2, w / 2); h = i == 6 ? hd_.h / 4 : MAX(2, h / 2); bl_[i].w = w; bl_[i].h = h; bl_[i].tx = plane(w, h, F, A, B); glGenFramebuffers(1, &bl_[i].fb); glBindFramebuffer(GL_FRAMEBUFFER, bl_[i].fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, bl_[i].tx, 0); } glBindFramebuffer(GL_FRAMEBUFFER, 0); if (glGetError()) SAY("canvas trouble\n");
}
static int has(const char *n) { GLint k = 0; glGetIntegerv(GL_NUM_EXTENSIONS, &k); for (int i = 0; i < k; i++) if (!strcmp((const char *)glGetStringi(GL_EXTENSIONS, i), n)) return 1; return 0; }
static void hairs_(void) {      // noise in space, smoothed a little, every shade equally frequent: where the hairs stand
    enum { N = 64 }; static float a[N * N * N]; u8 *o = malloc(N * N * N); u32 r = 7; for (int i = 0; i < N * N * N; i++) { r = r * 1664525u + 1013904223u; a[i] = (r >> 8) / 16777216.f; }
    static float b[N * N * N]; for (int k = 0; k < 3; k++) { int st = k == 0 ? 1 : k == 1 ? N : N * N; for (int i = 0; i < N * N * N; i++) { int c = i / st % N, u = i + ((c + 1) % N - c) * st, d = i + ((c + N - 1) % N - c) * st; b[i] = a[i] * .58f + (a[u] + a[d]) * .21f; } memcpy(a, b, sizeof a); }
    static u32 h[4097]; memset(h, 0, sizeof h); for (int i = 0; i < N * N * N; i++) h[(int)(a[i] * 4095.99f) + 1]++; for (int i = 1; i < 4097; i++) h[i] += h[i - 1]; for (int i = 0; i < N * N * N; i++) o[i] = (u8)((u64)h[(int)(a[i] * 4095.99f)] * 255 / (N * N * N)); glGenTextures(1, &hairs); glActiveTexture(GL_TEXTURE5); glBindTexture(GL_TEXTURE_3D, hairs); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage3D(GL_TEXTURE_3D, 0, GL_R8, N, N, N, 0, GL_RED, GL_UNSIGNED_BYTE, o); glGenerateMipmap(GL_TEXTURE_3D); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_NEAREST); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); free(o);
}
static void details_(void) {      // detail.bin: eight fine surfaces, 256 dots square: slope x, slope y, height, roughness
    int z; u8 *b = p_asset("detail.bin", &z), *o = b; static u8 flat[256 * 256 * 4 * 8]; if (!b || z < (int)sizeof flat) { memset(flat, 128, sizeof flat); o = flat; } glGenTextures(1, &detail); glActiveTexture(GL_TEXTURE6); glBindTexture(GL_TEXTURE_2D_ARRAY, detail); glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_RGBA8, 256, 256, 8, 0, GL_RGBA, GL_UNSIGNED_BYTE, o); glGenerateMipmap(GL_TEXTURE_2D_ARRAY); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); free(b);
}
static void gl_(void) {

#ifdef DELUXE
    lazy = 1; nbegun = 0;
#endif
    nprog = 0; use(-1); tex_(-1, 0); corners(-1, 0); memset(&hd_, 0, sizeof hd_); memset(&prv_, 0, sizeof prv_); memset(&dep_, 0, sizeof dep_); memset(nk_, 0, sizeof nk_); for (int i = 0; i < 4; i++) glEnableVertexAttribArray(i); glGenBuffers(1, &sbuf); glGenBuffers(1, &fbuf); link_(&down_, "", G_quad, G_down); link_(&up_, "", G_quad, G_up); link_(&film_, "", G_quad, G_film); link_(&rays_, "", G_quad, G_rays); link_(&nook_, "", G_quad, G_nook); link_(&soft_, "", G_quad, G_soft); link_(flat_, "", G_vs, G_flatfs); link_(flat_ + 1, "#define TEX\n", G_vs, G_flatfs); link_(flat_ + 2, "#define TEX\n#define ALPHA\n", G_vs, G_flatfs);
    int f32 = has("GL_EXT_color_buffer_float") || !strncmp((const char *)glGetString(GL_VERSION), "OpenGL ES 3.2", 13); half_ = f32 ? 2 : has("GL_EXT_color_buffer_half_float") ? 1 : 0; if (has("GL_EXT_multisampled_render_to_texture")) rtms = p_gl("glFramebufferTexture2DMultisampleEXT"), rbms = p_gl("glRenderbufferStorageMultisampleEXT"); GLint n = 0; glGetIntegerv(GL_MAX_SAMPLES, &n); msaa = MIN(4, n);
#ifdef DELUXE
    most_ = msaa; made_++; ggiven();
#endif
    glGenFramebuffers(1, &shfb); glGenTextures(1, &shtx); glActiveTexture(GL_TEXTURE3); glBindTexture(GL_TEXTURE_2D, shtx); glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT24, SHN, SHN, 0, GL_DEPTH_COMPONENT, GL_UNSIGNED_INT, 0); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glBindFramebuffer(GL_FRAMEBUFFER, shfb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, shtx, 0); GLenum no = GL_NONE; glDrawBuffers(1, &no); glReadBuffer(GL_NONE); whole("shadows"); glBindFramebuffer(GL_FRAMEBUFFER, 0); hairs_(); details_(); glGenBuffers(1, &qbuf); glBindBuffer(GL_ARRAY_BUFFER, qbuf); glBufferData(GL_ARRAY_BUFFER, sizeof QU, QU, GL_STATIC_DRAW); corners(-1, 0);
#ifdef DELUXE
    rtms = 0; deluxe_();
#endif
    u32 k = 0; glGenTextures(1, &black); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, black); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, &k); SAY("%s, %s, %dx%d, %d samples, light %d%s\n", (const char *)glGetString(GL_RENDERER), (const char *)glGetString(GL_VERSION), scrw, scrh, msaa, half_, rtms ? ", in place" : "");
}
// ------------------------------------------------------------------ lamps that light what is near them
static struct { float x, y, z, r, g, b, k; } pl_[8]; void e_point(V3 p, u32 c, float power, float reach) { float q[3] = { qf(p.x - eye.x), qf(p.y - eye.y), qf(p.z - eye.z) }; int i = npl; if (i >= 8) { float w = -1; for (int j = 0; j < 8; j++) { float d = pl_[j].x * pl_[j].x + pl_[j].y * pl_[j].y; if (d > w) w = d, i = j; } if (q[0] * q[0] + q[1] * q[1] > w) return; } else npl++; pl_[i].x = q[0]; pl_[i].y = q[1]; pl_[i].z = q[2]; float *o = &pl_[i].r; for (int j = 0; j < 3; j++) { float v = (c >> (16 - 8 * j) & 255) / 255.f; o[j] = v * v * power; } pl_[i].k = 1 / (reach * reach); }
static float ln(float v) { return v <= 0 ? 0 : powf(v, 2.2f); }
static void lamp3(Prog *p, const Lamp *l) {      // the old lamps were made for sums of painted colours; here they become light
    float nt[3]; for (int i = 0; i < 3; i++) nt[i] = ln(tint_[i]);      // the night takes from the light, not from the colours of things
    glUniform3fv(p->sun, 1, &l->sun.x); glUniform3f(p->sunc, ln(l->sunc.x * 1.36f) * 1.62f * e_key * nt[0], ln(l->sunc.y * 1.36f) * 1.55f * e_key * nt[1], ln(l->sunc.z * 1.36f) * 1.45f * e_key * nt[2]); glUniform3fv(p->fil, 1, &l->fil.x); glUniform3f(p->filc, ln(l->filc.x) * .8f * nt[0], ln(l->filc.y) * .8f * nt[1], ln(l->filc.z) * .8f * nt[2]); glUniform4f(p->sky, ln(l->sky.x) * 1.30f * e_fill * nt[0], ln(l->sky.y) * 1.36f * e_fill * nt[1], ln(l->sky.z) * 1.46f * e_fill * nt[2], l->sky.w * .55f); glUniform3f(p->gnd, ln(l->gnd.x) * 1.15f * e_fill * nt[0], ln(l->gnd.y) * 1.12f * e_fill * nt[1], ln(l->gnd.z) * 1.12f * e_fill * nt[2]);
}
static void proj_(float *m) { float n = znear, f = zfar, a = -(f + n) / (f - n), b = -2 * f * n / (f - n), *r = camR; float V[3][4] = { { r[0], r[3], r[6], 0 }, { r[1], r[4], r[7], 0 }, { r[2], r[5], r[8], 0 } }; for (int i = 0; i < 4; i++) { float X = V[0][i], Y = V[1][i], Z = V[2][i]; m[i * 4] = X / tanx_ + shx * Z; m[i * 4 + 1] = Y / tany_ + shy * Z; m[i * 4 + 2] = a * Z + (i == 3 ? b : 0); m[i * 4 + 3] = -Z; } }
static void corners(int k, GLuint b) {
    static GLuint ob; static int ok; if (k < 0) { ob = ok = -1; return; } if (ob == b && ok == k) return; ob = b; ok = k; glBindBuffer(GL_ARRAY_BUFFER, b);
    #define AT(i, n, t, z, st, o) glVertexAttribPointer(i, n, t, z, st, (void *)(size_t)(o))
    if (k) { AT(0, 3, GL_FLOAT, 0, 28, 0); AT(1, 2, GL_FLOAT, 0, 28, 12); AT(2, 4, GL_BYTE, 1, 28, 20); AT(3, 4, GL_UNSIGNED_BYTE, 0, 28, 24); } else { AT(0, 3, GL_FLOAT, 0, 32, 0); AT(1, 2, GL_FLOAT, 0, 32, 12); AT(2, 2, GL_FLOAT, 0, 32, 20); AT(3, 4, GL_UNSIGNED_BYTE, 1, 32, 28); }
}
static GLuint combed_; static void combed(GLuint b) { if (b == combed_) return; combed_ = b; if (b) { glBindBuffer(GL_ARRAY_BUFFER, b); glVertexAttribPointer(4, 4, GL_BYTE, 1, 4, 0); glEnableVertexAttribArray(4); corners(-1, 0); } else { glDisableVertexAttribArray(4); glVertexAttrib4f(4, 0, -.42f, -.62f, .85f); } }      // which way the hairs lie at each corner
static void before(void);
static void quads(int on) { if (on) { glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND); glBindBuffer(GL_ARRAY_BUFFER, qbuf); corners(-1, 0); for (int i = 1; i < 4; i++) glDisableVertexAttribArray(i); glVertexAttribPointer(0, 3, GL_FLOAT, 0, 12, 0); use(-1); tex_(-1, 0); } else { for (int i = 1; i < 4; i++) glEnableVertexAttribArray(i); corners(-1, 0); } }
static int sea_;      // the clear water of the computer version has to know how deep it is, on every graphics level
static void before(void) {      // the depth of the picture before it is painted, and from it how much light every corner gets
    float PM[16]; proj_(PM); float n = znear, f = zfar; znum_[0] = f * n / (f - n); znum_[1] = f / (f - n);
    glBindFramebuffer(GL_FRAMEBUFFER, dep_.fb); glViewport(0, 0, dep_.w, dep_.h); glDepthMask(1); glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glClear(GL_DEPTH_BUFFER_BIT); glDisable(GL_BLEND); glDisable(GL_CULL_FACE); const F4 *bon = 0; GLuint ib = -1; Prog *op = 0; use(-1); tex_(-1, 0);
    for (int i = 0; i < ncmd; i++) { Cmd *c = cmd + i; if (c->n < 3 || c->pass != 1 || c->type == 9 || !(c->type == 1 || c->type == 2) || (c->fl & (F_NOZ | F_ADD) || (c->fl & (F_FLAT | F_CATCH)) == F_FLAT) && c->type != 2) continue; const Tx *t = c->tex >= 0 ? tex + c->tex : 0; int k = c->type == 2, cut = t && t->alpha && t->rep != 3; Prog *p = use(V_THROW | V_PRE | (k ? V_MODEL : 0) | (cut ? V_CUT | V_TEX | (t->a ? V_ALPHA : 0) : 0) | (cut && !k && t->thru > .42f ? V_SWAY : 0)); if (p != op) op = p, bon = 0, glUniformMatrix4fv(p->P, 1, 0, PM), glUniform1f(p->time, clock_); if (cut) { tex_(0, t->t); if (t->a) tex_(1, t->a); }
        if (k) { Gm *g = gm + c->h; corners(1, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); if (bon != c->b) glUniform4fv(p->B, c->nb * 3, &(bon = c->b)->x); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); }
        else { glUniform3fv(p->O, 1, c->o); glUniform3fv(p->C, 1, c->s); glUniform4fv(p->U, 1, c->u); Mesh *g = ms + c->h; if (!g->v) continue; corners(0, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); } }
    if (!(e_fx & 1)) return; quads(1); glViewport(0, 0, nk_[0].w, nk_[0].h); glBindFramebuffer(GL_FRAMEBUFFER, nk_[0].fb); glUseProgram(nook_.p); tex_(0, dep_.tx); glUniform4f(nook_.T, 1.f / dep_.w, 1.f / dep_.h, tanx_, tany_); glUniform4f(nook_.G, znum_[0], znum_[1], e_nookr, e_nook); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
    glBindFramebuffer(GL_FRAMEBUFFER, nk_[1].fb); glUseProgram(soft_.p); tex_(0, nk_[0].tx); tex_(1, dep_.tx); glUniform4f(soft_.T, 1.f / nk_[0].w, 1.f / nk_[0].h, 0, 0); glUniform4f(soft_.G, znum_[0], znum_[1], 0, 0); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); quads(0);
}
static void shadows(void) {
    glBindFramebuffer(GL_FRAMEBUFFER, shfb); glViewport(0, 0, SHN, SHN); glDepthMask(1); glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glClear(GL_DEPTH_BUFFER_BIT); glDisable(GL_BLEND); glDisable(GL_CULL_FACE); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.6f, 2.f); const F4 *bon = 0; GLuint ib = -1; Prog *op = 0; use(-1); tex_(-1, 0);
    for (int i = 0; i < ncmd; i++) { Cmd *c = cmd + i; if (c->n < 3 || (c->type != 2 && !(c->fl & F_CAST)) || c->type == 9 || !(c->fl & F_CAST)) continue; const Tx *t = c->tex >= 0 ? tex + c->tex : 0; int k = c->type == 2, cut = t && t->alpha; Prog *p = use(V_THROW | (k ? V_MODEL : 0) | (cut ? V_CUT | V_TEX | (t->a ? V_ALPHA : 0) : 0)); if (p != op) op = p, bon = 0, glUniform4fv(p->S, 3, sh_.m[0]); if (cut) { tex_(0, t->t); if (t->a) tex_(1, t->a); }
        if (k) { Gm *g = gm + c->h; corners(1, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); if (bon != c->b) glUniform4fv(p->B, c->nb * 3, &(bon = c->b)->x); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); }
        else if (c->type == 1) { glUniform3fv(p->O, 1, c->o); glUniform3fv(p->C, 1, c->s); glUniform4fv(p->U, 1, c->u); Mesh *g = ms + c->h; if (!g->v) continue; corners(0, g->vb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); }
        else { glUniform3f(p->O, 0, 0, 0); glUniform3f(p->C, 1, 1, 1); glUniform4f(p->U, 0, 0, 0, 0); corners(0, sbuf); glDrawArrays(GL_TRIANGLES, c->first, c->n); } }
    glDisable(GL_POLYGON_OFFSET_FILL); corners(-1, 0);
}
#ifdef DELUXE
#include "pc3.c"
#endif
static void scene(void) {
    float P[16], D[16]; proj_(P); memcpy(D, P, sizeof D); for (int i = 0; i < 4; i++) D[i * 4 + 2] -= P[i * 4 + 3] * .0005f; int cull = -1, blend = -1, depth = -1; GLuint ib = -1; const F4 *bon = 0; Prog *op = 0; int lam = -1; const Cmd *last = 0; int opass = -1; corners(-1, 0); combed_ = -1; combed(0); tex_(-1, 0); use(-1); tex_(3, shtx); tex_(5, hairs); tex_(6, detail); if (e_fx || sea_) { tex_(7, nk_[1].tx); tex_(8, dep_.tx); tex_(9, prv_.tx); }
#ifdef DELUXE
    vault(P); int saw = 0;
#define AGAIN (op = 0, opass = cull = blend = depth = lam = -1, ib = -1, bon = 0, last = 0)
#endif
    for (int pass = 0; pass < 4; pass++) {
#ifdef DELUXE
    if (pass == 2) { meadow(P); AGAIN; tex_(3, shtx); }
    if (pass == 3) { motes(P); AGAIN; }
#endif
    for (int i = 0; i < ncmd; i++) {
        Cmd *c = cmd + i; if (c->pass != pass || c->n < 3 || c->type > 2) continue; int k = c->type == 2; const Tx *t = c->tex >= 0 ? tex + c->tex : 0; Gm *g = k ? gm + c->h : 0; int water = !k && c->fl & F_WAVE && c->fl & F_CATCH;
#ifdef DELUXE
        if (water && !saw) { saw = 1; copied(); AGAIN; }
#endif
        int glow = !k && c->fl & F_BRIGHT && t && t->alpha && t->rep == 3, cut = pass == 1 && t && t->alpha && !glow, flat = !k && !water && (c->type == 0 || !(c->fl & F_CATCH)), key = (k ? V_MODEL : 0) | (t ? V_TEX : 0) | (t && t->a ? V_ALPHA : 0) | (cut ? V_CUT : 0) | (glow ? V_GLOW : 0) | (cut && c->type == 1 && t->thru > .42f ? V_SWAY : 0) | (c->tex2 >= 0 ? V_LIGHT : 0) | (!flat && sh_.on && (c->fl & F_CATCH || k) ? V_SHADOW : 0) | (c->fog ? V_FOG : 0) | (c->fl & F_WAVE && !water ? V_WAVE : 0) | (water ? V_WATER : flat ? V_FLAT : 0) | (!flat && !water && t && t->nrm ? V_NRM : 0) | (k && c->fl & F_TWO ? V_TWO : 0) | (e_fx & 2 && seen_ && !k && !flat && !water && !cut && c->type == 1 && t && t->rough < .5f ? V_MIRROR : 0)
#ifdef DELUXE
            | (water && e_fx ? V_MIRROR : 0)
#endif
            ;
        for (int lay = 0; lay < (k && g->fur > 0 && c->alpha == 255 ? 2 : 1); lay++) {      // the skin first, then the hairs on it
            Prog *p = use(key | (lay ? V_FUR : 0)); int all = p != op || pass != opass; if (all) { op = p; opass = pass; bon = 0; lam = -1; last = 0; glUniformMatrix4fv(p->P, 1, 0, pass == 2 ? D : P); if (key & V_SHADOW) glUniform4fv(p->S, 3, sh_.m[0]), glUniform1f(p->dark, sh_.dark); glUniform1f(p->time, clock_); glUniform1f(p->dusk, e_dusk);
#ifdef DELUXE
                glUniform4fv(p->A, 9, A_[0]);
#endif
                glUniform4f(p->near, e_fx & 1 || (sea_ && water) ? 1.f / hd_.w : 0, 1.f / hd_.h, znum_[0], znum_[1]); if (!flat) { glUniform1i(p->nl, npl); if (npl) { float a[8][4], b[8][3]; for (int j = 0; j < npl; j++) a[j][0] = pl_[j].x, a[j][1] = pl_[j].y, a[j][2] = pl_[j].z, a[j][3] = pl_[j].k, b[j][0] = pl_[j].r, b[j][1] = pl_[j].g, b[j][2] = pl_[j].b; glUniform4fv(p->lp, npl, a[0]); glUniform3fv(p->lc, npl, b[0]); } } }
            if (t) tex_(0, t->t); if (t && t->a) tex_(1, t->a); if (c->tex2 >= 0) tex_(2, tex[c->tex2].t); if (key & V_NRM) tex_(4, t->nrm);
            int cu = c->fl & F_TWO ? 0 : c->fl & F_MIRROR ? 2 : 1; if (cu != cull) { cull = cu; if (cu) glEnable(GL_CULL_FACE), glCullFace(cu == 1 ? GL_BACK : GL_FRONT); else glDisable(GL_CULL_FACE); }
            int bl = lay || (cut && SOFTCUT) ? 3 : pass == 1 ? 0 : c->fl & F_ADD ? 2 : 1; if (bl != blend) { blend = bl; if (bl == 3 && msaa > 1) glEnable(GL_SAMPLE_ALPHA_TO_COVERAGE); else glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE); if (bl == 1 || bl == 2) glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, bl == 2 ? GL_ONE : GL_ONE_MINUS_SRC_ALPHA); else glDisable(GL_BLEND); }
            int de = pass == 0 ? 0 : pass > 1 || c->fl & F_NOZ ? 1 : 2; if (de != depth) { depth = de; if (de) glEnable(GL_DEPTH_TEST); else glDisable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glDepthMask(de == 2); }
            int tn = glow || (!(c->fl & F_BRIGHT) && (k || (c->type == 1 && pass))); if (!last || last->tex != c->tex || last->alpha != c->alpha || last->type != c->type || (last->fl ^ c->fl) & F_BRIGHT) { float w[3] = { 1, 1, 1 }; if (flat) { if (tn) memcpy(w, tint_, sizeof w); } else if (c->fl & F_BRIGHT && !glow) for (int q = 0; q < 3; q++) w[q] = powf(MAX(tint_[q], .2f), -e_lift); glUniform4f(p->T, w[0], w[1], w[2], c->alpha / 255.f); }
            if (c->fog && (!last || last->fog != c->fog)) { typeof(fogs[0]) *f = fogs + c->fog - 1; glUniform4f(p->fog, f->a0, f->a1, f->m, 0); glUniform3f(p->fogc, ln(f->r), ln(f->g), ln(f->b)); }
            if (!flat && c->lamp != lam) lamp3(p, lamps + (lam = c->lamp)); if (k && (!last || last->gloss != c->gloss)) glUniform1f(p->gloss, c->gloss);
            if (lay) glUniform4f(p->fur, g->fur, (float)c->hairs, g->thick, 0);
            if (k) { corners(1, g->vb); combed(g->cb); if (ib != g->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = g->ib); if (bon != c->b) glUniform4fv(p->B, c->nb * 3, &(bon = c->b)->x); if (lay) glDrawElementsInstanced(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first, c->hairs); else glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); }
            else {
                float o[3] = { 0 }, s[3] = { 1, 1, 1 }, u[4] = { 0 }; if (c->type) memcpy(o, c->o, 12), memcpy(s, c->s, 12), memcpy(u, c->u, 16); if (!last || c->type || last->type) glUniform3fv(p->O, 1, o), glUniform3fv(p->C, 1, s), glUniform4fv(p->U, 1, u); glUniform4f(p->mat_, c->fl & F_ADD ? c->boost * 1.35f : c->boost, t ? t->rough : .8f, t ? t->thru : 0, c->lit);
                if (c->type) { Mesh *q = ms + c->h; if (!q->v) { last = c; continue; } corners(0, q->vb); if (ib != q->ib) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ib = q->ib); glDrawElements(GL_TRIANGLES, c->n, GL_UNSIGNED_SHORT, (void *)(size_t)c->first); } else { corners(0, sbuf); glDrawArrays(GL_TRIANGLES, c->first, c->n); }
            }
            last = c;
        }
    } }
    combed(0); glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE); glDepthMask(1); (void)opass;
}
static struct { float x, y, power, need, reach, seed; u32 c; } ry_;
// rays of light that can be seen in the air: x, y: where the light is on the screen (0 1: the upper left corner; it may lie outside), need 1: only where the way to it is bright, seed: which gaps the light falls through
void e_rays(float x, float y, float power, u32 c, float need, float reach, float seed) { ry_.x = x; ry_.y = y; ry_.power = power; ry_.c = c; ry_.need = need; ry_.reach = reach; ry_.seed = seed; }
void e_sunrays(float x, float y, float z, float power, u32 c, float need, float reach, float seed) {      // the same, from a sun far away in the direction x, y, z: strongest when one looks towards it
    float l = 1 / sqrtf(x * x + y * y + z * z), *r = camR; x *= l; y *= l; z *= l; float X = x * r[0] + y * r[3] + z * r[6], Y = x * r[1] + y * r[4] + z * r[7], D = -(x * r[2] + y * r[5] + z * r[8]), k = CLAMP((D + .7f) / .95f, 0, 1); k = k * k * (3 - 2 * k); D = MAX(D, .25f);
    e_rays(.5f + .5f * CLAMP(X / (D * tanx_), -1.9f, 1.9f), .5f + .5f * CLAMP(Y / (D * tany_), -2.f, 1.7f), power * (.42f + .58f * k), c, need, reach, seed); }
static void film(void) {      // the glow of all that is brighter than white, then the exposure
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND); glBindBuffer(GL_ARRAY_BUFFER, qbuf); corners(-1, 0); for (int i = 1; i < 4; i++) glDisableVertexAttribArray(i); glVertexAttribPointer(0, 3, GL_FLOAT, 0, 12, 0); use(-1); tex_(-1, 0);
    if (e_fx) { glUseProgram(down_.p); glBindFramebuffer(GL_FRAMEBUFFER, prv_.fb); glViewport(0, 0, prv_.w, prv_.h); tex_(0, hd_.tx); glUniform4f(down_.T, .75f / hd_.w, .75f / hd_.h, 0, 0); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); seen_ = 1; }
    glUseProgram(down_.p); GLuint src = hd_.tx; int w = hd_.w, h = hd_.h; for (int i = 0; i < 6; i++) { glBindFramebuffer(GL_FRAMEBUFFER, bl_[i].fb); glViewport(0, 0, bl_[i].w, bl_[i].h); tex_(0, src); glUniform4f(down_.T, .75f / w, .75f / h, i ? 0 : .92f, 0); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); src = bl_[i].tx; w = bl_[i].w; h = bl_[i].h; }
    glUseProgram(up_.p); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); for (int i = 5; i > 0; i--) { glBindFramebuffer(GL_FRAMEBUFFER, bl_[i - 1].fb); glViewport(0, 0, bl_[i - 1].w, bl_[i - 1].h); tex_(0, bl_[i].tx); glUniform4f(up_.T, .5f / bl_[i].w, .5f / bl_[i].h, .85f, 0); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); } glDisable(GL_BLEND);
    int ry = ry_.power > .004f; if (ry) { glBindFramebuffer(GL_FRAMEBUFFER, bl_[6].fb); glViewport(0, 0, bl_[6].w, bl_[6].h); glUseProgram(rays_.p); tex_(0, hd_.tx); glUniform4f(rays_.T, ry_.x, ry_.y, (float)scrw / MAX(1, scrh), ry_.seed); glUniform4f(rays_.G, ry_.power, ry_.need, ry_.reach, clock_); glUniform3f(rays_.C, ln((ry_.c >> 16 & 255) / 255.f), ln((ry_.c >> 8 & 255) / 255.f), ln((ry_.c & 255) / 255.f)); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); ry_.power = 0; }
    glBindFramebuffer(GL_FRAMEBUFFER, 0); glViewport(0, 0, scrw, scrh); glUseProgram(film_.p); tex_(0, hd_.tx); tex_(1, bl_[0].tx); tex_(2, ry ? bl_[6].tx : black); glUniform4f(film_.T, 1.f / hd_.w, 1.f / hd_.h, e_bloom, e_vig); glUniform4f(film_.G, e_sat, e_exp, e_con, 0); glUniform4f(film_.near, 0, 0, znum_[0], znum_[1]); glUniform4f(film_.dof, e_dof[0], e_fx & 1 ? e_dof[1] : 0, e_dof[2], e_dof[3]); if (e_fx) tex_(8, dep_.tx), tex_(9, prv_.tx); glDrawArrays(GL_TRIANGLE_STRIP, 0, 4); for (int i = 1; i < 4; i++) glEnableVertexAttribArray(i); corners(-1, 0);
}
static void over(void) {
    glDisable(GL_CULL_FACE); glDisable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); float P[16] = { 2 / ui_w, 0, 0, 0, 0, -2 / 192.f, 0, 0, 0, 0, 0, 0, -1, 1, 0, 1 }; Prog *op = 0; corners(-1, 0); tex_(-1, 0); use(-1);
    for (int i = 0; i < nfc; i++) { const Tx *t = fc[i].tex >= 0 ? tex + fc[i].tex : 0; Prog *p = flat_ + (t ? t->a ? 2 : 1 : 0); if (p != op) { op = p; glUseProgram(p->p); glUniformMatrix4fv(p->P, 1, 0, P); glUniform3f(p->O, 0, 0, 0); glUniform3f(p->C, 1, 1, 1); glUniform4f(p->U, 0, 0, 0, 0); } corners(0, fbuf); if (t) tex_(0, t->t); if (t && t->a) tex_(1, t->a); glDrawArrays(GL_TRIANGLES, fc[i].first, fc[i].n); }
}
int p_need(void);      // plat: whether anybody will look at this picture (tests skip the others)
static void submit(void) {
    e_2d(); u_flush(); if (!p_need()) return; clock_ = p_vbl() % 100000 * .03f; canvases(); glBindBuffer(GL_ARRAY_BUFFER, sbuf); glBufferData(GL_ARRAY_BUFFER, MAX(ndv, 1) * sizeof(Wv), dv, GL_STREAM_DRAW); glBindBuffer(GL_ARRAY_BUFFER, fbuf); glBufferData(GL_ARRAY_BUFFER, MAX(nfv, 1) * sizeof(Wv), fvb, GL_STREAM_DRAW); corners(-1, 0);
#ifdef DELUXE
    heavens3();
#endif
    sea_ = 0;
#ifdef DELUXE
    for (int i = 0; i < ncmd && !sea_; i++) sea_ = cmd[i].type != 2 && cmd[i].fl & F_WAVE && cmd[i].fl & F_CATCH;
#endif
    if (sh_.on) shadows(); if (e_fx || sea_) before(); glBindFramebuffer(GL_FRAMEBUFFER, hd_.ms ? hd_.ms : hd_.fb); glViewport(0, 0, hd_.w, hd_.h); glDepthMask(1); u32 q = clearc;
#ifdef HOLES
    q = 0xff00ff;
#endif
    glClearColor(ln((q >> 16 & 255) / 255.f), ln((q >> 8 & 255) / 255.f), ln((q & 255) / 255.f), 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); scene(); static const GLenum DC[2] = { GL_DEPTH_ATTACHMENT, GL_COLOR_ATTACHMENT0 };
    if (hd_.ms) { glBindFramebuffer(GL_READ_FRAMEBUFFER, hd_.ms); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, hd_.fb); glBlitFramebuffer(0, 0, hd_.w, hd_.h, 0, 0, hd_.w, hd_.h, GL_COLOR_BUFFER_BIT, GL_NEAREST); glInvalidateFramebuffer(GL_READ_FRAMEBUFFER, 2, DC); } else glInvalidateFramebuffer(GL_FRAMEBUFFER, 1, DC);
    film(); over(); GLenum e = glGetError(); if (e == 0x507) e_chipgone = 1; static int said; if (e && said++ < 5) SAY("gl: %x\n", e);
}
#ifdef DELUXE
#include "ui.h"
// How beautiful: 0 for the smallest computers .. 3. It steps down by itself while the computer cannot keep up, unless the player has chosen
int e_glevel = 3; static int byhand_, given, warming;
int p_fell(void); const char *p_chip(void);      // the platform: whether the game broke off the last time; what the graphics chip is called
const char *e_gname(void) { static const char *const N[] = { "FAST", "MEDIUM", "HIGH", "BEST" }; return N[e_glevel]; }
static void glevel(int l) { static const short T[4] = { 600, 900, 1080, 1440 }; e_glevel = l = CLAMP(l, 0, 3); tall_ = T[l]; e_quality = l ? l > 2 ? 2 : 1 : 0; e_hairs = l > 1 ? 1 : l ? .75f : .5f; e_fx = l > 1 ? 3 : l; msaa = MIN(l ? 4 : 2, most_); rs_ = 1; hd_.w = 0; }
int e_anew;      // the player chose another level: a moment after the last press all pictures are loaded in the size that belongs to it
void e_graphics(int l, int hand) { if (hand) e_anew = 70; glevel(l); byhand_ = hand; char p[400]; snprintf(p, sizeof p, "%s/graphics", p_dir()); FILE *f = fopen(p, "wb"); if (f) fputc('0' + e_glevel, f), fputc(hand ? 'h' : 'a', f), fclose(f); SAY("graphics: %s\n", e_gname()); }
static void ggiven(void) { if (given) { glevel(e_glevel); return; } given = 1; int l = 3; char p[400]; snprintf(p, sizeof p, "%s/graphics", p_dir()); FILE *f = fopen(p, "rb"); if (f) { int c = fgetc(f) - '0', h = fgetc(f); if (c >= 0 && c < 4) l = c; byhand_ = h == 'h'; fclose(f); }
    else { const char *c = p_chip(); if (c && (strstr(c, "SwiftShader") || strstr(c, "llvmpipe") || strstr(c, "Basic Render") || strstr(c, "oftware"))) l = 0; else if (c && strstr(c, "Intel") && !strstr(c, "Arc")) l = 2; else if (c && (strstr(c, "Radeon(TM) Graphics") || strstr(c, "Vega") || strstr(c, "Radeon(TM) R") || strstr(c, "Adreno") || strstr(c, "Mali"))) l = 2; }      // chips without a memory of their own begin one step lower
    int fell = p_fell() && l > 0; if (fell) { l--; SAY("the game broke off the last time: careful start\n"); }
#ifdef SHOWN
    if (getenv("GLEVEL")) l = atoi(getenv("GLEVEL")), byhand_ = 1;
#endif
    if (fell) e_graphics(l, 0); else glevel(l); }
void e_warm(void) {      // every shader of the game (assets/warm.txt was written down while all of it was played through) is made now and not when it is first looked at
    int z, was = made_; char *b = p_asset("warm.txt", &z); if (!b) return; warming = 1; lazy = 1; nbegun = 0; for (char *s = b, *e; ; s = e) { int k = (int)strtol(s, &e, 10); if (e == s) break; int f = 0; for (int i = 0; i < nprog; i++) f |= prog[i].key == k; if (!f) use(k); } lazy = 0; use(-1); free(b); int par = has("GL_KHR_parallel_shader_compile"), n = nbegun, at = 0; static u8 ok[200]; memset(ok, 0, sizeof ok);
    while (at < n && was == made_) { int did = 0; for (int i = 0; i < n; i++) if (!ok[i]) { GLint r = 1; if (par) glGetProgramiv(begun[i].p->p, 0x91B1, &r); if (!r) continue; ended_(i); ok[i] = 1; at++; if (!par && ++did > 1) break; }
        use(-1); e_begin(); hud_begin(); hud_text(ui_w / 2, 84, "GETTING EVERYTHING READY", 11, 0xffffff, MID); hud_text(ui_w / 2, 122, "THIS TAKES LONGER ONLY THE FIRST TIME", 7, 0x90a8d8, MID); float w = 180, x = ui_w / 2 - w / 2; hud_plate(x, 104, w, 8, 4, 0x283860, 255); hud_plate(x, 104, MAX(8, w * at / n), 8, 4, 0xffb030, 255); e_vsync(1); }
    if (was != made_) { e_warm(); return; }      // the chip was started anew in the middle of it
    nbegun = 0; use(-1); warming = 0;
}
// Pictures that take longer than an eighth of a second, one after the other: far too beautiful for this computer. Two steps down at once
static void crawl3(void) {
    extern void (*e_busy)(void); static double last; static int n; struct timespec q; clock_gettime(CLOCK_MONOTONIC, &q); double t = q.tv_sec + q.tv_nsec * 1e-9, d = t - last; last = t;
#ifdef SHOWN
    if (getenv("NOPACE")) return;
#endif
    if (e_busy || warming || d < .125 || d > 4) { n = 0; return; } if (++n < 5 || (byhand_ && d < .3)) return; n = 0;
    if (e_glevel) e_graphics(MAX(0, e_glevel - 2), 0); else if (rs_ > .56f) { rs_ = MAX(.55f, rs_ * .75f); hd_.w = 0; SAY("picture %d%%\n", (int)(rs_ * 100)); }
}
// After the chip gave up: less to do for it from now on, whoever chose the level
void e_lesser(void) { if (e_glevel) e_graphics(e_glevel - 1, 0); else rs_ = MAX(.55f, rs_ * .75f); }
static void pace3(int late) {      // a second and a half with too few pictures: one step down
    extern void (*e_busy)(void); static int slow, n, hold, span; static int lastv; int v = p_vbl(), took = CLAMP(v - lastv, 1, 9); lastv = v;
#ifdef SHOWN
    if (getenv("NOPACE")) return;
#endif
    if (byhand_ || e_busy || warming) { slow = n = span = 0; hold = 60; return; } if (hold) { hold -= MIN(hold, took); return; } n++; slow += late; span += took; if (span < 80 || n < 10) return; int bad = slow > n / 3, worst = slow > n * 9 / 10 && span > n * 5 / 2; n = slow = span = 0; static int again; again = bad ? again + 1 : 0; if (again < 2) return; again = 0; hold = 90;
    if (e_glevel) e_graphics(MAX(0, e_glevel - (worst && e_glevel > 2 ? 2 : 1)), 0); else if (rs_ > .56f) { rs_ *= .85f; hd_.w = 0; SAY("picture %d%%\n", (int)(rs_ * 100)); }
}
#else
static void pace3(int late) {      // cannot keep up: first fewer hairs, then a slightly smaller picture. It never grows back by itself: better even than sharp
    static int bad, n;
#ifdef SHOWN
    if (getenv("NOPACE")) return;
#endif
    bad += late ? 3 : bad > 0 ? -1 : 0; if (++n < 120) { bad = 0; return; } if (bad > 110) { bad = 0; n = 0; if (e_fx & 2) e_fx = 1; else if (e_hairs > .6f) e_hairs *= .7f; else if (e_fx) e_fx = 0; else if (rs_ > .56f) rs_ *= .85f; SAY("picture %d%%, hairs %d%%\n", (int)(rs_ * 100), (int)(e_hairs * 100)); }
}
#endif
