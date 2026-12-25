// The phone versions on a PC without a screen, for tests: what to press is read from the command line, pictures are written as files. Every picture counts as a 60th of a second, however long it takes.
//   +right -right (hold, let go)  .a (press for a moment)  w60 (wait)  p:name (picture)  h99 (debug number)  t120,96 (touch, dots)  d:id,x,y u:id (finger down, up)
#include "plat.h"
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES2/gl2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static int W = 1280, H = 720, frame, ticks, argc_, at = 1, waits, tapt; static char **argv_; static unsigned keys_, once; static struct { int on, id; float x, y; } f_[6]; int dbg_hook;
int game_main(void);
void *p_asset(const char *n, int *z) { char p[300]; snprintf(p, sizeof p, "%s/%s", getenv("ASSETS") ? getenv("ASSETS") : "assets", n); FILE *f = fopen(p, "rb"); if (getenv("ASSETLOG")) { FILE *l = fopen(getenv("ASSETLOG"), "a"); if (l) fprintf(l, "%s%s\n", f ? "" : "? ", n), fclose(l); } if (!f) return 0; fseek(f, 0, SEEK_END); int k = ftell(f); rewind(f); char *b = malloc(k + 16); k = fread(b, 1, k, f); b[k] = 0; fclose(f); if (z) *z = k; ticks++; return b; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static double t0_;
int p_fell(void) { return getenv("FELL") != 0; } const char *p_chip(void) { return ""; }
int p_ready(int *w, int *h) {
    static int on; *w = W; *h = H; if (on) return 0; on = 1; if (getenv("SIZE")) sscanf(getenv("SIZE"), "%dx%d", &W, &H); *w = W; *h = H; PFNEGLGETPLATFORMDISPLAYEXTPROC gp = (void *)eglGetProcAddress("eglGetPlatformDisplayEXT"); EGLDisplay d = gp ? gp(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, 0) : eglGetDisplay(EGL_DEFAULT_DISPLAY); eglInitialize(d, 0, 0); eglBindAPI(EGL_OPENGL_ES_API);
    EGLint a[] = { EGL_SURFACE_TYPE, EGL_PBUFFER_BIT, EGL_RENDERABLE_TYPE, EGL_OPENGL_ES2_BIT, EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_DEPTH_SIZE, 24, EGL_SAMPLES, getenv("AA") ? 4 : 0, EGL_NONE }, n = 0; EGLConfig c; if (!eglChooseConfig(d, a, &c, 1, &n) || !n) { a[13] = 0; if (!eglChooseConfig(d, a, &c, 1, &n) || !n) { fprintf(stderr, "no picture\n"); exit(1); } }
    EGLint s[] = { EGL_WIDTH, W, EGL_HEIGHT, H, EGL_NONE }, v[] = { EGL_CONTEXT_CLIENT_VERSION, 
#ifdef MODERN
    3,
#else
    2,
#endif
    EGL_NONE }; EGLSurface q = eglCreatePbufferSurface(d, c, s); EGLContext x = eglCreateContext(d, c, 0, v); if (!eglMakeCurrent(d, q, q, x)) { fprintf(stderr, "egl %x\n", eglGetError()); exit(1); } t0_ = now(); return 1;
}
static void shot(const char *n) {
    unsigned char *b = malloc(W * H * 4); glPixelStorei(GL_PACK_ALIGNMENT, 1); GLint ms_ = 0; glGetIntegerv(GL_SAMPLES, &ms_); static GLuint fb, rb; if (ms_) {      // the smoothed picture has to be put together first
        void (*blit)(int, int, int, int, int, int, int, int, unsigned, unsigned) = (void *)eglGetProcAddress("glBlitFramebuffer"); if (!fb) { glGenFramebuffers(1, &fb); glGenRenderbuffers(1, &rb); glBindRenderbuffer(GL_RENDERBUFFER, rb); glRenderbufferStorage(GL_RENDERBUFFER, 0x8058, W, H); glBindFramebuffer(GL_FRAMEBUFFER, fb); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, rb); }
        glBindFramebuffer(0x8CA8, 0); glBindFramebuffer(0x8CA9, fb); blit(0, 0, W, H, 0, 0, W, H, GL_COLOR_BUFFER_BIT, GL_NEAREST); glBindFramebuffer(0x8CA8, fb); }
    glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, b); if (ms_) glBindFramebuffer(GL_FRAMEBUFFER, 0); char p[300]; snprintf(p, sizeof p, "%s/%s.ppm", getenv("OUT") ? getenv("OUT") : ".", n); FILE *f = fopen(p, "wb"); if (f) { fprintf(f, "P6 %d %d 255\n", W, H); for (int y = H - 1; y >= 0; y--) for (int x = 0; x < W; x++) fwrite(b + (y * W + x) * 4, 1, 3, f); fclose(f); } free(b); extern int e_polys, e_texbytes; if (getenv("SAY")) fprintf(stderr, "%s: %d triangles, %d KB of pictures\n", n, e_polys, e_texbytes >> 10); }
static unsigned key(const char *s) { static const char *const N[] = { "a", "b", "select", "start", "right", "left", "up", "down", "r", "l", "x", "y", "back" }; for (int i = 0; i < 13; i++) if (!strcmp(s, N[i])) return 1u << i; fprintf(stderr, "what is %s?\n", s); return 0; }
#ifdef DELUXE
static int words_(const char *s);
#endif
static void script(void) {
#ifdef DELUXE
    words_(0);
#endif
    once = 0; if (tapt && !--tapt) f_[5].on = 0; if (waits) { waits--; return; }
    while (at < argc_) { char *s = argv_[at++];
#ifdef DELUXE
        if (words_(s)) { waits = 4; return; }
#endif
         if (*s == 'w') { waits = atoi(s + 1); return; } if (*s == '+') keys_ |= key(s + 1); else if (*s == '-') keys_ &= ~key(s + 1); else if (*s == '.') { once = key(s + 1); waits = 3; return; } else if (*s == 'p') { shot(s + 2); } else if (*s == 'h') { dbg_hook = atoi(s + 1); waits = 2; return; }
        else if (*s == 't') { f_[5].on = 1; f_[5].id = 90 + at; sscanf(s + 1, "%f,%f", &f_[5].x, &f_[5].y); tapt = 4; waits = 6; return; } else if (*s == 'd') { int i; float x, y; sscanf(s + 2, "%d,%f,%f", &i, &x, &y); f_[i].on = 1; f_[i].id = i; f_[i].x = x; f_[i].y = y; } else if (*s == 'u') f_[atoi(s + 2)].on = 0; else if (*s == 'T') { fprintf(stderr, "%d pictures, %.1f a second\n", frame, frame / (now() - t0_)); } }
    fprintf(stderr, "done: %d pictures in %.1f s\n", frame, now() - t0_); exit(0);
}
int p_need(void) { static int every = -1; if (every < 0) every = getenv("EVERY") ? atoi(getenv("EVERY")) : 0; if (every && frame % every == 0) return 1; return !waits && !tapt && at < argc_ && argv_[at][0] == 'p'; } void *p_gl(const char *n) { return (void *)eglGetProcAddress(n); }      // the modern engine draws only the pictures that are kept
void p_swap(void) { glFinish(); frame++; script(); }
int p_vbl(void) { return frame + ticks * 2; }
#ifdef DELUXE
static int p_finger_(int i, int *id, float *x, float *y); static unsigned p_keys_(void);
#define OLDKEYS p_keys_()
#define OLDFING p_finger_(i, id, x, y)
#include "desk.c"
const char *const desk_web = 0; void p_window(void) { fprintf(stderr, "full screen\n"); }
static int words_(const char *s) {      // k32 a key pressed for a moment, K87 held, L87 let go, m.5,.5 the mouse there, c its left button, g.1,0 pushed
    static int up, wait; if (!s) { if (wait && !--wait) { if (up > 0) desk_key(up, 0); else desk_button(-up, 0); } mocap = desk_holds(); return 0; }
    float x, y; if (*s == 'k') desk_key(up = atoi(s + 1), 1), wait = 3; else if (*s == 'K') desk_key(atoi(s + 1), 1); else if (*s == 'L') desk_key(atoi(s + 1), 0); else if (*s == 'm') sscanf(s + 1, "%f,%f", &x, &y), desk_move(x, y); else if (*s == 'g') sscanf(s + 1, "%f,%f", &x, &y), desk_push(x, y); else if (*s == 'c') desk_button(atoi(s + 1), 1), up = -atoi(s + 1), wait = 3; else return 0; return 1;
}
static int p_finger_(int i, int *id, float *x, float *y) { if (!f_[i].on) return 0; *id = f_[i].id; *x = f_[i].x * H / 192 / W; *y = f_[i].y / 192; return 1; }
static unsigned p_keys_(void) { return keys_ | once; }
#else
int p_finger(int i, int *id, float *x, float *y) { if (!f_[i].on) return 0; *id = f_[i].id; *x = f_[i].x * H / 192 / W; *y = f_[i].y / 192; return 1; }
unsigned p_keys(void) { return keys_ | once; } void p_axis(float *x, float *y, float *cx, float *cy) { *x = *y = *cx = *cy = 0; }
void p_inset(float *l, float *r) { *l = *r = getenv("INSET") ? atof(getenv("INSET")) : 0; }
#endif
const char *p_dir(void) { return getenv("OUT") ? getenv("OUT") : "."; } void p_buzz(int ms) { (void)ms; }
void p_leave(void) { fprintf(stderr, "leave\n"); }
int main(int c, char **v) { argc_ = c; argv_ = v; return game_main(); }
