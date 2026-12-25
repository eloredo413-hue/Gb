// The phone itself: a thread of its own for the game with its own EGL; Java (android/src/Game.java) hands over the surface, the fingers and the keys, and fetches the sound.
#include "plat.h"
#include <jni.h>
#include <pthread.h>
#include <EGL/egl.h>
#include <GLES2/gl2.h>
#include <android/asset_manager_jni.h>
#include <android/native_window_jni.h>
#include <android/log.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#ifndef GLV
#define GLV 2
#endif
#ifndef MAXLINES
#if GLV > 2
#define MAXLINES 1080
#else
#define MAXLINES 540      // one size for good: a picture that changes its size while one plays looks as if everything swelled
#endif
#endif
#define MIN(a, b) ((a) < (b) ? (a) : (b))
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define SAY(...) __android_log_print(ANDROID_LOG_INFO, "shaggy", __VA_ARGS__)
int game_main(void); int dbg_hook;
int p_need(void) { return 1; }
#if GLV > 2
 void *p_gl(const char *n) { return (void *)eglGetProcAddress(n); }
#endif
static JavaVM *vm; static jobject act; static jclass cls; static AAssetManager *am; static char dir[300] = "."; static pthread_t th; static int on_; static pthread_mutex_t lk = PTHREAD_MUTEX_INITIALIZER; static pthread_cond_t cv = PTHREAD_COND_INITIALIZER;
static ANativeWindow *win, *cur; static int gone, paused = 1, ww, hh; static float insl, insr, ax_[4]; static unsigned keys_, once_;
static struct { int id, on, seen, up; float x, y; } f_[8];
static EGLDisplay dp = EGL_NO_DISPLAY; static EGLContext cx = EGL_NO_CONTEXT; static EGLSurface sf = EGL_NO_SURFACE; static EGLConfig cf;
void *p_asset(const char *n, int *z) { AAsset *a = AAssetManager_open(am, n, AASSET_MODE_STREAMING); if (!a) return 0; int k = (int)AAsset_getLength(a), at = 0; char *b = malloc(k + 16); while (b && at < k) { int r = AAsset_read(a, b + at, k - at); if (r <= 0) break; at += r; } AAsset_close(a); if (!b || at < k) { free(b); return 0; } b[k] = 0; if (z) *z = k; return b; }
// ---- time: 60 a second, not counting the time in the background. As long as the screen keeps up, every picture is exactly one step
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static double t0_, off; static int v_;
static double at60(void) { return (now() - t0_) * 60 - off; }
int p_vbl(void) { double n = at60(); if (n - v_ > 1.75) v_ += (int)(n - v_ - .35); return v_; }
static void config(void) {
    static const int W[5][4] = { { 8, 24, 4, 1 }, { 8, 16, 4, 1 }, { 8, 24, 0, 0 }, { 8, 16, 0, 0 }, { 5, 16, 0, 0 } }; EGLint n = 0;
    for (int i = 0; i < 5; i++) { EGLint a[] = { EGL_SURFACE_TYPE, EGL_WINDOW_BIT, EGL_RENDERABLE_TYPE, GLV > 2 ? 0x40 : EGL_OPENGL_ES2_BIT, EGL_RED_SIZE, W[i][0], EGL_GREEN_SIZE, W[i][0], EGL_BLUE_SIZE, W[i][0], EGL_DEPTH_SIZE, W[i][1], EGL_SAMPLE_BUFFERS, W[i][3], EGL_SAMPLES, W[i][2], EGL_NONE }; if (eglChooseConfig(dp, a, &cf, 1, &n) && n > 0) { SAY("config %d", i); return; } }
}
static const unsigned char SIZES[4] = { 100, 84, 70, 58 }; static int size_; static void picsize(void); extern void (*e_busy)(void);
static void sizefile(int put) { char b[340]; snprintf(b, sizeof b, "%s/size", dir); FILE *f = fopen(b, put ? "wb" : "rb"); if (!f) return; if (put) fputc('0' + size_, f); else { int c = fgetc(f) - '0'; if (c >= 0 && c < 4) size_ = c; } fclose(f); }
static void unsurface(void) { if (sf != EGL_NO_SURFACE) { eglMakeCurrent(dp, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT); eglDestroySurface(dp, sf); sf = EGL_NO_SURFACE; } if (cur) ANativeWindow_release(cur), cur = 0; }
int p_ready(int *w, int *h) {
    int fresh = 0; pthread_mutex_lock(&lk);
    if (sf != EGL_NO_SURFACE && (gone || paused || win != cur)) { double t = now(); unsurface(); pthread_cond_broadcast(&cv); while (!win || paused) pthread_cond_wait(&cv, &lk); off += (now() - t) * 60; }
    while (!win || paused) pthread_cond_wait(&cv, &lk);
    while (sf == EGL_NO_SURFACE) {
        if (dp == EGL_NO_DISPLAY) { dp = eglGetDisplay(EGL_DEFAULT_DISPLAY); eglInitialize(dp, 0, 0); config(); }
        gone = 0; cur = win; ANativeWindow_acquire(cur); EGLint f = 0; eglGetConfigAttrib(dp, cf, EGL_NATIVE_VISUAL_ID, &f); 
        ANativeWindow_setBuffersGeometry(cur, 0, 0, f);
        if (cx == EGL_NO_CONTEXT) { EGLint v[] = { EGL_CONTEXT_CLIENT_VERSION, GLV, EGL_NONE }; cx = eglCreateContext(dp, cf, EGL_NO_CONTEXT, v); fresh = 1; }
        sf = eglCreateWindowSurface(dp, cf, cur, 0); if (sf == EGL_NO_SURFACE || !eglMakeCurrent(dp, sf, sf, cx)) { int e = eglGetError(); SAY("egl %x", e); if (sf != EGL_NO_SURFACE) eglDestroySurface(dp, sf); sf = EGL_NO_SURFACE; ANativeWindow_release(cur); cur = 0; if (e == EGL_CONTEXT_LOST || cx == EGL_NO_CONTEXT) { if (cx != EGL_NO_CONTEXT) eglDestroyContext(dp, cx); cx = EGL_NO_CONTEXT; } struct timespec z = { 0, 100000000 }; pthread_mutex_unlock(&lk); nanosleep(&z, 0); pthread_mutex_lock(&lk); while (!win || paused) pthread_cond_wait(&cv, &lk); continue; }
        eglSwapInterval(dp, 1); EGLint a = 0, b = 0; eglQuerySurface(dp, sf, EGL_WIDTH, &a); eglQuerySurface(dp, sf, EGL_HEIGHT, &b); ww = a; hh = b; if (fresh) SAY("%s, %s, %dx%d", glGetString(GL_RENDERER), glGetString(GL_VERSION), ww, hh);
    }
    pthread_mutex_unlock(&lk); *w = ww; *h = hh; return fresh;
}
#if GLV < 3
static int half_, fails;      // half_: every picture is shown twice as long. Thirty even ones look better than now sixty, now thirty
static void pacefile(int put) { char b[340]; snprintf(b, sizeof b, "%s/pace", dir); FILE *f = fopen(b, put ? "wb" : "rb"); if (!f) return; if (put) fputc('0' + fails, f); else { int c = fgetc(f) - '0'; if (c > 0 && c < 4) fails = c; } fclose(f); }
static void keepup(void) {
    static double last, slow, all; double t = now(), d = t - last; last = t; if (e_busy) { slow = all = 0; if (fails < 3) half_ = 0; return; } if (fails > 2) half_ = 1; if (d > .4 || half_) { slow = all = 0; return; }
    all += d; if (d > 1 / 45.) slow += d; if (all > 1.2) { if (slow > all * .25) { half_ = 1; fails++; pacefile(1); SAY("thirty a second"); } slow = all = 0; }
}
#else
static const int half_ = 0;
static void keepup(void) {
#ifdef FIXSIZE
    return;
#endif
         // two and a half seconds with clearly less than 60 pictures a second: a smaller picture from now on
    static double last, slow; static int n; double t = now(), d = t - last; last = t; if (e_busy || d > 1.5) { slow = n = 0; return; } if (d > 1 / 47.) slow += d, n++; else slow -= d * 2; if (slow < 0) slow = n = 0; if (slow > 2.5 && n > 25 && size_ < 3) { size_++; slow = -4; n = 0; sizefile(1); SAY("picture size %d", SIZES[size_]); picsize(); }
}
#endif
void p_swap(void) {
    if (sf == EGL_NO_SURFACE) return; if (!eglSwapBuffers(dp, sf)) { int e = eglGetError(); pthread_mutex_lock(&lk); gone = 1; if (e == EGL_CONTEXT_LOST) { unsurface(); eglDestroyContext(dp, cx); cx = EGL_NO_CONTEXT; } pthread_mutex_unlock(&lk); return; }
    keepup(); double n = at60(); v_ += half_ ? 2 : 1; if (v_ - n > .6) { struct timespec z = { 0, (long)fmin(30e6, (v_ - n - .45) / 60 * 1e9) }; nanosleep(&z, 0); if (v_ - at60() > 8) off -= v_ - at60(); }      // screens that show 90 or 120 pictures a second wait
}
int p_finger(int i, int *id, float *x, float *y) { int r = 0; pthread_mutex_lock(&lk); if (f_[i].on) { r = 1; *id = f_[i].id; *x = f_[i].x; *y = f_[i].y; f_[i].seen = 1; if (f_[i].up) f_[i].on = 0; } pthread_mutex_unlock(&lk); return r; }
unsigned p_keys(void) { pthread_mutex_lock(&lk); unsigned k = keys_ | once_; once_ = 0; pthread_mutex_unlock(&lk); return k; }
void p_axis(float *x, float *y, float *a, float *b) { *x = ax_[0]; *y = -ax_[1]; *a = ax_[2]; *b = -ax_[3]; }
const char *p_dir(void) { return dir; } void p_inset(float *l, float *r) { *l = insl; *r = insr; }
static JNIEnv *env_(void) { JNIEnv *e = 0; if ((*vm)->GetEnv(vm, (void **)&e, JNI_VERSION_1_6) != JNI_OK) (*vm)->AttachCurrentThread(vm, &e, 0); return e; }
static void call(const char *n, const char *sig, int v) { JNIEnv *e = env_(); jmethodID m = (*e)->GetMethodID(e, cls, n, sig); if (m) (*e)->CallVoidMethod(e, act, m, v); if ((*e)->ExceptionCheck(e)) (*e)->ExceptionClear(e); }
void p_buzz(int ms) { call("buzz", "(I)V", ms); } void p_leave(void) { call("leave", "(I)V", 0); }
static void picsize(void) { call("size", "(I)V", MAXLINES * 1000 + SIZES[size_]); }      // a picture of at most MAXLINES lines, and of fewer where the phone cannot keep up; the screen itself makes it larger, which costs nothing
static void *run(void *a) { (void)a; env_(); 
#if GLV < 3
    pacefile(0);
#else
    sizefile(0);
#endif
#ifdef FIXSIZE
    size_ = FIXSIZE;
#endif
    picsize(); t0_ = now(); game_main(); return 0; }
// ---- what Java says
#define J(n) JNIEXPORT void JNICALL Java_shaggy_cat_Game_##n
J(create)(JNIEnv *e, jobject t, jobject a, jstring d) {
    (*e)->GetJavaVM(e, &vm); pthread_mutex_lock(&lk); if (act) (*e)->DeleteGlobalRef(e, act); act = (*e)->NewGlobalRef(e, t); if (!cls) cls = (*e)->NewGlobalRef(e, (*e)->GetObjectClass(e, t)); static jobject keep; if (!keep) keep = (*e)->NewGlobalRef(e, a), am = AAssetManager_fromJava(e, keep);
    const char *s = (*e)->GetStringUTFChars(e, d, 0); snprintf(dir, sizeof dir, "%s", s); (*e)->ReleaseStringUTFChars(e, d, s); int first = !on_; on_ = 1; pthread_mutex_unlock(&lk);
    if (first) { pthread_attr_t q; pthread_attr_init(&q); pthread_attr_setstacksize(&q, 2 << 20); pthread_create(&th, &q, run, 0); }
}
J(surface)(JNIEnv *e, jobject t, jobject s, jint w, jint h) {      // null: it goes; the game must have let go of it before this returns
    (void)t; pthread_mutex_lock(&lk); if (win) ANativeWindow_release(win), win = 0; if (s) win = ANativeWindow_fromSurface(e, s), gone = 1; pthread_cond_broadcast(&cv); if (!s) { struct timespec z; clock_gettime(CLOCK_REALTIME, &z); z.tv_sec += 2; while (cur && pthread_cond_timedwait(&cv, &lk, &z) == 0) ; } pthread_mutex_unlock(&lk);
}
J(state)(JNIEnv *e, jobject t, jint run_) { (void)e; (void)t; pthread_mutex_lock(&lk); paused = !run_; if (paused) { keys_ = once_ = 0; memset(f_, 0, sizeof f_); memset(ax_, 0, sizeof ax_); } pthread_cond_broadcast(&cv); pthread_mutex_unlock(&lk); }
J(touch)(JNIEnv *e, jobject t, jint kind, jint id, jfloat x, jfloat y) {      // 1 down, 2 moved, 0 up, -1 all gone
    (void)e; (void)t; pthread_mutex_lock(&lk); if (kind < 0) for (int i = 0; i < 8; i++) f_[i].up = 1; else { int i, fr = -1; for (i = 0; i < 6; i++) { if (f_[i].on && !f_[i].up && f_[i].id == id) break; if (!f_[i].on && fr < 0) fr = i; } if (i == 6) i = kind == 1 ? fr : -1; static int uid = 100; if (i >= 0) { if (kind == 1) f_[i].on = 1, f_[i].up = f_[i].seen = 0, f_[i].id = id; f_[i].x = x; f_[i].y = y; if (kind == 0) { if (f_[i].seen) f_[i].on = 0; else f_[i].up = 1, f_[i].id = ++uid; } } } pthread_mutex_unlock(&lk);
}
J(key)(JNIEnv *e, jobject t, jint bits, jint dn) { (void)e; (void)t; pthread_mutex_lock(&lk); if (dn) keys_ |= bits, once_ |= bits; else keys_ &= ~bits; pthread_mutex_unlock(&lk); }
J(axis)(JNIEnv *e, jobject t, jfloat a, jfloat b, jfloat c, jfloat d) { (void)e; (void)t; ax_[0] = a; ax_[1] = b; ax_[2] = c; ax_[3] = d; }
J(inset)(JNIEnv *e, jobject t, jfloat l, jfloat r) { (void)e; (void)t; insl = l; insr = r; }
J(mix)(JNIEnv *e, jobject t, jshortArray a) { (void)t; int n = (*e)->GetArrayLength(e, a); static short b[8192]; if (n > 8192) n = 8192; snd_mix(b, n / 2); (*e)->SetShortArrayRegion(e, a, 0, n, b); }
J(debug)(JNIEnv *e, jobject t, jint n) { (void)e; (void)t; dbg_hook = n; }
