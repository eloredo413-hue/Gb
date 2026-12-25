// Windows: a window, or the whole screen; keyboard, mouse, gamepads, sound. The picture is drawn through ANGLE (av_libglesv2.dll next to the program), which speaks Direct3D 11.
// GAMENAME: the title of the window, and the folder for saves and settings under %APPDATA%
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define WIN32_LEAN_AND_MEAN
#undef _WIN32_WINNT
#define _WIN32_WINNT 0x0A00
#undef UNICODE
#define UNICODE
#include <windows.h>
#include <windowsx.h>
#include <mmsystem.h>
#include <shellapi.h>
#include <shlobj.h>
#include <process.h>
#include <stdio.h>
#include <stdlib.h>
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include "desk.c"
int game_main(void); int dbg_hook; const char *const desk_web = 0;
static HWND win; static HDC hdc_; static HMODULE gles; static wchar_t dir_[600], here[600]; static char dir8[1200]; static int focus = 1, full = 1, W_ = 1280, H_ = 720, sizing, leaving, minimized; static WINDOWPLACEMENT place_ = { sizeof place_ }; static CRITICAL_SECTION io;
static void say(const char *f, ...) { static FILE *l; if (!l) { wchar_t p[700]; swprintf(p, 700, L"%ls\\log.txt", dir_); l = _wfopen(p, L"w"); if (!l) return; } va_list a; va_start(a, f); vfprintf(l, f, a); va_end(a); fflush(l); }
void p_say(const char *s) { say("%s", s); }
// everything is on the disk by now. ExitProcess would stop the sound in the middle of whatever it does, and can then wait for it for ever
// The file "running" is there while the game runs. If it is still there at the next start, the game broke off: then it starts with simpler graphics
static int fell_; int p_fell(void) { return fell_; }
static void mark(int on) { wchar_t p[700]; swprintf(p, 700, L"%ls\\running", dir_); if (on) { FILE *f = _wfopen(p, L"rb"); if (f) fell_ = 1, fclose(f); f = _wfopen(p, L"wb"); if (f) fputc('1', f), fclose(f); } else DeleteFileW(p); }
static void gone(int k) { if (win) ShowWindow(win, SW_HIDE); mark(0); fflush(0); TerminateProcess(GetCurrentProcess(), k); }
static void sorry(const wchar_t *s) { ShowCursor(1); ClipCursor(0); MessageBoxW(win, s, TEXT(GAMENAME), MB_ICONWARNING); gone(1); }
// A fault in the program: where it was goes to log.txt, and the player is told instead of the window just vanishing
static LONG WINAPI fault(EXCEPTION_POINTERS *x) {
    static volatile LONG in; if (InterlockedExchange(&in, 1)) { Sleep(20000); return EXCEPTION_EXECUTE_HANDLER; } const EXCEPTION_RECORD *r = x->ExceptionRecord; char *me = (char *)GetModuleHandleW(0); say("FAULT %08x at %p, program at %p (+%llx), graphics %s\n", (unsigned)r->ExceptionCode, r->ExceptionAddress, me, (long long)((char *)r->ExceptionAddress - me), e_gname()); if (r->NumberParameters > 1) say("  %s %p\n", r->ExceptionInformation[0] ? "writing" : "reading", (void *)r->ExceptionInformation[1]);
    #ifdef __x86_64__
    CONTEXT c = *x->ContextRecord; for (int i = 0; i < 24 && c.Rip; i++) { HMODULE m = 0; wchar_t n[600] = L"?"; GetModuleHandleExW(6, (LPCWSTR)c.Rip, &m); if (m) GetModuleFileNameW(m, n, 600); wchar_t *b = wcsrchr(n, '\\'); say("  %ls +%llx\n", b ? b + 1 : n, (long long)(c.Rip - (DWORD64)m)); DWORD64 base; PRUNTIME_FUNCTION f = RtlLookupFunctionEntry(c.Rip, &base, 0); if (!f) { if (IsBadReadPtr((void *)c.Rsp, 8)) break; c.Rip = *(DWORD64 *)c.Rsp; c.Rsp += 8; continue; } void *h; DWORD64 e; RtlVirtualUnwind(0, base, c.Rip, f, &c, &h, &e, 0); }
    #endif
    static wchar_t t[1500]; swprintf(t, 1500, L"The game stopped because of a fault. Your progress is saved.\n\nThe next start uses simpler graphics (F2 changes them).\nWhat happened is written in:\n%ls\\log.txt", dir_); ClipCursor(0); if (win) ShowWindow(win, SW_HIDE); if (!getenv("SHAGGY_KEYS")) MessageBoxW(0, t, TEXT(GAMENAME), MB_ICONWARNING | MB_SETFOREGROUND | MB_TOPMOST); TerminateProcess(GetCurrentProcess(), 3); return EXCEPTION_EXECUTE_HANDLER;
}
// ---------------------------------------------------------------- everything the game shows and plays lies in one file, game.pak: "SHAGPAK1", how many, then name (48), where, how long
typedef struct { char n[48]; unsigned at, z; } Ent; static HANDLE pak = INVALID_HANDLE_VALUE; static Ent *ent; static int nent;
static int byname(const void *a, const void *b) { return strcmp(((const Ent *)a)->n, ((const Ent *)b)->n); }
static int readat(unsigned at, void *b, unsigned z) { DWORD r = 0; EnterCriticalSection(&io); SetFilePointer(pak, at, 0, FILE_BEGIN); int ok = ReadFile(pak, b, z, &r, 0) && r == z; LeaveCriticalSection(&io); return ok; }
static void openpak(void) {
    wchar_t p[700]; swprintf(p, 700, L"%ls\\game.pak", here); pak = CreateFileW(p, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, 0, 0); struct { char m[8]; int n; } h; if (pak == INVALID_HANDLE_VALUE || !readat(0, &h, 12) || memcmp(h.m, "SHAGPAK1", 8)) sorry(L"game.pak is missing.\n\nPlease unpack the whole ZIP file first (right click on it, Extract All) and start the game from the new folder.");
    nent = h.n; ent = malloc(nent * sizeof *ent); if (!readat(12, ent, nent * sizeof *ent)) sorry(L"game.pak is damaged. Please unpack the ZIP file again."); qsort(ent, nent, sizeof *ent, byname);
}
void *p_asset(const char *n, int *z) { Ent k; snprintf(k.n, sizeof k.n, "%s", n); Ent *e = bsearch(&k, ent, nent, sizeof *ent, byname); if (!e) return 0; char *b = malloc(e->z + 16); if (!b) return 0; if (!readat(e->at, b, e->z)) { free(b); return 0; } b[e->z] = 0; if (z) *z = e->z; return b; }
const char *p_dir(void) { return dir8; }
// ---------------------------------------------------------------- the clock: 60 a second, not counting what a sleeping window misses
static double now(void) { static double f; LARGE_INTEGER c; if (!f) { QueryPerformanceFrequency(&c); f = 1. / c.QuadPart; } QueryPerformanceCounter(&c); return c.QuadPart * f; }
static double t0_, off; static int v_;
static double at60(void) { return (now() - t0_) * 60 - off; }
int p_vbl(void) { double n = at60(); if (n - v_ > 1.75) v_ += (int)(n - v_ - .35); return v_; }
// ---------------------------------------------------------------- the graphics chip. ANGLE calls its EGL functions EGL_...
#define FN(r, n, a) static r (EGLAPIENTRY *n##_) a
FN(EGLDisplay, GetPlatformDisplayEXT, (EGLenum, void *, const EGLint *)); FN(EGLBoolean, Initialize, (EGLDisplay, EGLint *, EGLint *)); FN(EGLBoolean, ChooseConfig, (EGLDisplay, const EGLint *, EGLConfig *, EGLint, EGLint *)); FN(EGLContext, CreateContext, (EGLDisplay, EGLConfig, EGLContext, const EGLint *)); FN(EGLSurface, CreateWindowSurface, (EGLDisplay, EGLConfig, EGLNativeWindowType, const EGLint *)); FN(EGLBoolean, MakeCurrent, (EGLDisplay, EGLSurface, EGLSurface, EGLContext)); FN(EGLBoolean, SwapBuffers, (EGLDisplay, EGLSurface)); FN(EGLBoolean, SwapInterval, (EGLDisplay, EGLint)); FN(EGLBoolean, DestroySurface, (EGLDisplay, EGLSurface)); FN(EGLBoolean, DestroyContext, (EGLDisplay, EGLContext)); FN(EGLBoolean, Terminate, (EGLDisplay)); FN(EGLint, GetError, (void)); FN(EGLBoolean, BindAPI, (EGLenum)); FN(void *, GetProcAddress, (const char *)); FN(const char *, QueryString, (EGLDisplay, EGLint));
static EGLDisplay dp; static EGLContext cx; static EGLSurface sf; static EGLConfig cf; static void *(__stdcall *getstr)(unsigned);
static void *glfn(const char *n) { void *p = (void *)GetProcAddress(gles, n); return p ? p : GetProcAddress_ ? GetProcAddress_(n) : 0; }
void *p_gl(const char *n) { return glfn(n); }
const char *p_chip(void) { const char *(__stdcall *f)(unsigned) = glfn("glGetString"); const char *s = f ? f(0x1F01) : 0; return s ? s : ""; }
static void loadgl(void) {
    wchar_t p[700]; swprintf(p, 700, L"%ls\\av_libglesv2.dll", here); gles = LoadLibraryW(p); if (!gles) sorry(L"av_libglesv2.dll could not be loaded.\n\nPlease unpack the whole ZIP file first (right click on it, Extract All) and start the game from the new folder.\nThe game needs 64-bit Windows 10 or 11.");
    #define G(n) n##_ = (void *)GetProcAddress(gles, "EGL_" #n); if (!n##_) sorry(L"av_libglesv2.dll does not fit to the game. Please unpack the ZIP file again.");
    G(GetProcAddress) G(GetPlatformDisplayEXT) G(Initialize) G(ChooseConfig) G(CreateContext) G(CreateWindowSurface) G(MakeCurrent) G(SwapBuffers) G(SwapInterval) G(DestroySurface) G(DestroyContext) G(Terminate) G(GetError) G(BindAPI) G(QueryString)
    void gl_load(void *(*)(const char *)); gl_load(glfn);
}
// what the driver made of the shaders is kept: the next start is quick
static void blobname(const void *k, long long n, wchar_t *p) { unsigned long long h = 14695981039346656037ull, g = 7; for (long long i = 0; i < n; i++) h = (h ^ ((const unsigned char *)k)[i]) * 1099511628211ull, g = g * 31 + ((const unsigned char *)k)[i]; swprintf(p, 700, L"%ls\\shaders\\%08x%08x%08x", dir_, (unsigned)(h >> 32), (unsigned)h, (unsigned)g); }
static void __stdcall blobset(const void *k, long long n, const void *v, long long z) { wchar_t p[700], q[720]; blobname(k, n, p); swprintf(q, 720, L"%ls.%u", p, (unsigned)GetCurrentThreadId()); FILE *f = _wfopen(q, L"wb"); if (!f) return; int ok = fwrite(v, 1, z, f) == (size_t)z; ok &= !fclose(f); if (!ok || !MoveFileExW(q, p, MOVEFILE_REPLACE_EXISTING)) DeleteFileW(q); }
static long long __stdcall blobget(const void *k, long long n, void *v, long long z) { wchar_t p[700]; blobname(k, n, p); FILE *f = _wfopen(p, L"rb"); if (!f) return 0; fseek(f, 0, SEEK_END); long long s = ftell(f); rewind(f); if (v && z >= s) s = fread(v, 1, s, f); fclose(f); return s; }
static int context(int again) {      // again: the chip was reset. Its driver needs a moment, and a second try must not end at the slow drawing without a chip
    static const struct { EGLint type, dev; const char *n; } T[] = { { 0x3208, 0x345E - 0x345E, "Direct3D 11" }, { 0x3208, 0x320B, "Direct3D 11 in software" }, { 0x320D, 0, "OpenGL" } };      // EGL_PLATFORM_ANGLE_TYPE_D3D11_ANGLE, .._DEVICE_TYPE_D3D_WARP_ANGLE, .._TYPE_OPENGL_ANGLE
    static int first; const char *want = getenv("SHAGGY_GL"); if (want) first = atoi(want);
    for (int i = first; i < (again ? first + 1 : 3); i++) {
        EGLint a[] = { 0x3203, T[i].type, T[i].dev ? 0x3209 : EGL_NONE, T[i].dev, EGL_NONE }; dp = GetPlatformDisplayEXT_(0x3202, hdc_, a); if (!dp || !Initialize_(dp, 0, 0)) { say("%s: no display, %x\n", T[i].n, GetError_()); continue; } BindAPI_(EGL_OPENGL_ES_API);
        EGLint c[] = { EGL_SURFACE_TYPE, EGL_WINDOW_BIT, EGL_RENDERABLE_TYPE, 0x40, EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 0, EGL_DEPTH_SIZE, 0, EGL_NONE }, n = 0; if (!ChooseConfig_(dp, c, &cf, 1, &n) || !n) { say("%s: no picture\n", T[i].n); Terminate_(dp); continue; }
        const char *x = QueryString_(dp, EGL_EXTENSIONS); if (x && strstr(x, "EGL_ANDROID_blob_cache")) { void (__stdcall *b)(EGLDisplay, void *, void *) = GetProcAddress_("eglSetBlobCacheFuncsANDROID"); if (b) b(dp, blobset, blobget); else say("no store for shaders\n"); }
        EGLint v[] = { EGL_CONTEXT_CLIENT_VERSION, 3, x && strstr(x, "EGL_EXT_create_context_robustness") ? 0x3138 : EGL_NONE, 0x31BF, EGL_NONE };      /* tell me when the chip is reset */ cx = CreateContext_(dp, cf, 0, v); if (!cx) { say("%s: no OpenGL ES 3, %x\n", T[i].n, GetError_()); Terminate_(dp); continue; }
        sf = CreateWindowSurface_(dp, cf, win, 0); if (!sf || !MakeCurrent_(dp, sf, sf, cx)) { say("%s: no window, %x\n", T[i].n, GetError_()); DestroyContext_(dp, cx); Terminate_(dp); sf = cx = 0; continue; }
        SwapInterval_(dp, 1); first = i; say("%s\n", T[i].n); return 1;
    } return 0;
}
// ---------------------------------------------------------------- gamepads: those that behave like one for an Xbox, and everything else that Windows knows as a joystick, as a PlayStation has its buttons
typedef struct { DWORD n; struct { WORD b; BYTE lt, rt; SHORT lx, ly, rx, ry; } g; } XState; static DWORD (WINAPI *xget)(DWORD, XState *); static DWORD (WINAPI *xset)(DWORD, WORD *); static int xpad = -1; static double buzzend;
static float stick(int v, int dead) { float f = v / 32767.f; return fabsf(f) < dead / 32767.f ? 0 : f; }
static void pads(void) {
    static int wait; XState s; unsigned b = 0; float x = 0, y = 0, a = 0, c = 0; int got = 0; if (!xget) { static const wchar_t *const L[] = { L"xinput1_4.dll", L"xinput1_3.dll", L"xinput9_1_0.dll" }; static int tried; if (!tried) for (int i = 0; i < 3 && !xget; i++) { HMODULE m = LoadLibraryW(L[i]); if (m) xget = (void *)GetProcAddress(m, "XInputGetState"), xset = (void *)GetProcAddress(m, "XInputSetState"); } tried = 1; }
    if (xget && xpad < 0 && !(wait % 90)) for (int i = 0; i < 4 && xpad < 0; i++) if (!xget(i, &s)) xpad = i;
    if (xpad >= 0) { if (xget(xpad, &s)) xpad = -1; else { got = 1; WORD q = s.g.b; static const struct { WORD x; unsigned v; } M[] = { { 0x1000, VA }, { 0x2000, VB }, { 0x4000, VX }, { 0x8000, VY }, { 0x100, VL }, { 0x200, VR }, { 0x10, VSTART }, { 0x20, VSEL }, { 1, VUP }, { 2, VDOWN }, { 4, VLEFT }, { 8, VRIGHT } }; for (int i = 0; i < 12; i++) if (q & M[i].x) b |= M[i].v; if (s.g.rt > 90 || s.g.lt > 90) b |= ui_ctrl == 1 ? VX : VR; x = stick(s.g.lx, 6000); y = stick(s.g.ly, 6000); a = stick(s.g.rx, 8000); c = stick(s.g.ry, 8000); } }
    static int joy = -1; if (!got && joy < 0 && wait % 180 == 45) { JOYINFOEX j = { sizeof j, JOY_RETURNALL }; for (int i = 0; i < 4 && joy < 0; i++) if (!joyGetPosEx(i, &j)) joy = i; }
    if (!got && joy >= 0) { JOYINFOEX j = { sizeof j, JOY_RETURNALL }; static JOYCAPSW k; static int asked = -1; if (asked != joy) joyGetDevCapsW(joy, &k, sizeof k), asked = joy; if (joyGetPosEx(joy, &j)) joy = -1; else { static const unsigned M[] = { VX, VA, VB, VY, VL, VR, 0, 0, VSEL, VSTART }; for (int i = 0; i < 10; i++) if (j.dwButtons >> i & 1) b |= M[i] ? M[i] : ui_ctrl == 1 ? VX : VR;
        #define AX(p, lo, hi) stick(k.hi > k.lo ? (int)(((double)j.p - k.lo) / (k.hi - k.lo) * 65534 - 32767) : 0, 6500)
        x = AX(dwXpos, wXmin, wXmax); y = -AX(dwYpos, wYmin, wYmax); if (k.wCaps & JOYCAPS_HASZ && k.wCaps & JOYCAPS_HASR) a = AX(dwZpos, wZmin, wZmax), c = -AX(dwRpos, wRmin, wRmax); if (k.wCaps & JOYCAPS_HASPOV && j.dwPOV < 36000) { int q = j.dwPOV / 100; if (q > 290 || q < 70) b |= VUP; if (q > 20 && q < 160) b |= VRIGHT; if (q > 110 && q < 250) b |= VDOWN; if (q > 200 && q < 340) b |= VLEFT; } got = 1; } }
    wait++; if (got) desk_pads(b, x, y, a, c); else if (desk_pad) desk_pads(0, 0, 0, 0, 0), desk_pad = 0; if (buzzend && now() > buzzend) { buzzend = 0; WORD z[2] = { 0, 0 }; if (xset && xpad >= 0) xset(xpad, z); }
}
void p_buzz(int ms) { if (xset && xpad >= 0 && desk_pad) { WORD z[2] = { ms > 100 ? 40000 : 22000, 22000 }; xset(xpad, z); buzzend = now() + ms * .001 + .04; } }
// ---------------------------------------------------------------- the window
static void capture(int on) {      // the mouse belongs to the game: no arrow, it cannot leave
    if (on == mocap) { if (on) { RECT r; GetClientRect(win, &r); MapWindowPoints(win, 0, (POINT *)&r, 2); ClipCursor(&r); } return; } mocap = on; mrx = mry = 0;
    if (on) { RECT r; GetClientRect(win, &r); MapWindowPoints(win, 0, (POINT *)&r, 2); SetCursorPos((r.left + r.right) / 2, (r.top + r.bottom) / 2); ClipCursor(&r); SetCursor(0); } else { ClipCursor(0); mox = moy = .5f; moshown = 0; SetCursor(LoadCursor(0, IDC_ARROW)); }
}
static void remember(void) { wchar_t p[700]; swprintf(p, 700, L"%ls\\window", dir_); FILE *f = _wfopen(p, L"wb"); if (f) fputc(full ? 'f' : 'w', f), fclose(f); }
static void whole_(int on) {      // the whole screen: a window without a frame as large as the screen
    full = on; DWORD st = GetWindowLongW(win, GWL_STYLE); if (on) { MONITORINFO m = { sizeof m }; GetWindowPlacement(win, &place_); GetMonitorInfoW(MonitorFromWindow(win, MONITOR_DEFAULTTOPRIMARY), &m); SetWindowLongW(win, GWL_STYLE, (st & ~WS_OVERLAPPEDWINDOW) | WS_POPUP); SetWindowPos(win, HWND_TOP, m.rcMonitor.left, m.rcMonitor.top, m.rcMonitor.right - m.rcMonitor.left, m.rcMonitor.bottom - m.rcMonitor.top, SWP_NOOWNERZORDER | SWP_FRAMECHANGED); }
    else { SetWindowLongW(win, GWL_STYLE, (st & ~WS_POPUP) | WS_OVERLAPPEDWINDOW); SetWindowPlacement(win, &place_); SetWindowPos(win, 0, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOOWNERZORDER | SWP_FRAMECHANGED); }
}
void p_window(void) { wantwin = 1; }
void p_leave(void) { leaving = 1; }
static LRESULT CALLBACK proc(HWND w, UINT m, WPARAM a, LPARAM l) {
    switch (m) {
        case WM_KEYDOWN: case WM_SYSKEYDOWN: { int k = (int)a; if (k == VK_RETURN && l >> 29 & 1) { if (!(l >> 30 & 1)) wantwin = 1; return 0; } if (k == VK_F4 && l >> 29 & 1) break; if (!(l >> 30 & 1)) desk_key(k, 1); return 0; }
        case WM_KEYUP: case WM_SYSKEYUP: desk_key((int)a, 0); return 0;
        case WM_CHAR: case WM_SYSCHAR: return 0;
        case WM_LBUTTONDOWN: case WM_RBUTTONDOWN: case WM_MBUTTONDOWN: if (!mocap) desk_move(GET_X_LPARAM(l) / (float)W_, GET_Y_LPARAM(l) / (float)H_); SetCapture(w); desk_button(m == WM_LBUTTONDOWN ? 0 : m == WM_RBUTTONDOWN ? 1 : 2, 1); return 0;
        case WM_LBUTTONUP: case WM_RBUTTONUP: case WM_MBUTTONUP: ReleaseCapture(); desk_button(m == WM_LBUTTONUP ? 0 : m == WM_RBUTTONUP ? 1 : 2, 0); return 0;
        case WM_MOUSEMOVE: if (!mocap) desk_move(GET_X_LPARAM(l) / (float)W_, GET_Y_LPARAM(l) / (float)H_); return 0;
        case WM_INPUT: { RAWINPUT r; UINT z = sizeof r; if (mocap && GetRawInputData((HRAWINPUT)l, RID_INPUT, &r, &z, sizeof(RAWINPUTHEADER)) != (UINT)-1 && r.header.dwType == RIM_TYPEMOUSE && !(r.data.mouse.usFlags & MOUSE_MOVE_ABSOLUTE)) desk_push(r.data.mouse.lLastX * .0004f, r.data.mouse.lLastY * .0004f); break; }
        case WM_SETCURSOR: if (LOWORD(l) == HTCLIENT) { SetCursor(mocap || moshown <= 0 ? 0 : LoadCursor(0, IDC_ARROW)); return 1; } break;
        case WM_SIZE: minimized = a == SIZE_MINIMIZED; if (LOWORD(l) && HIWORD(l)) W_ = LOWORD(l), H_ = HIWORD(l); return 0;
        case WM_GETMINMAXINFO: ((MINMAXINFO *)l)->ptMinTrackSize.x = 660; ((MINMAXINFO *)l)->ptMinTrackSize.y = 420; return 0;
        case WM_ACTIVATE: focus = LOWORD(a) != WA_INACTIVE; if (!focus) desk_drop(), capture(0); return 0;
        case WM_CLOSE: leaving = 1; return 0; case WM_ENDSESSION: if (a) mark(0); return 0; case WM_ERASEBKGND: return 1; case WM_SYSCOMMAND: if ((a & 0xfff0) == SC_KEYMENU || (a & 0xfff0) == SC_SCREENSAVE || (a & 0xfff0) == SC_MONITORPOWER) return 0; break;
        case WM_PAINT: ValidateRect(w, 0); return 0;
    } return DefWindowProcW(w, m, a, l);
}
static void pump(void) {
    MSG m; double t = now(); int lost = 0; for (;;) { while (PeekMessageW(&m, 0, 0, 0, PM_REMOVE)) { if (m.message == WM_QUIT) leaving = 1; TranslateMessage(&m); DispatchMessageW(&m); } if (leaving) break; if (!minimized && focus) break; lost = 1; if (!minimized && !focus) { MsgWaitForMultipleObjects(0, 0, 0, 100, QS_ALLINPUT); if (getenv("SHAGGY_AWAKE")) break; continue; } WaitMessage(); }      // while something else is in front the game waits
    if (lost || now() - t > .25) off += (now() - t) * 60; if (leaving) { capture(0); say("the end\n"); extern void snd_volume(int); if (xset && xpad >= 0) { WORD z[2] = { 0, 0 }; xset(xpad, z); } gone(0); }
    if (wantwin) { wantwin = 0; whole_(!full); remember(); } pads(); capture(focus && desk_holds()); if (moshown > 0 && !--moshown && !mocap) SetCursor(0);
}
int p_need(void) { return 1; }
static int lost_;
int p_ready(int *w, int *h) { int fresh = 0; if (!cx) { int ok = 0; for (int i = 0; lost_ && i < 16 && !ok; i++) { MSG m; while (PeekMessageW(&m, 0, 0, 0, PM_REMOVE)) TranslateMessage(&m), DispatchMessageW(&m); Sleep(250); ok = context(1); } if (!ok && !context(0)) sorry(L"The graphics chip of this computer could not be used.\n\nPlease install the newest graphics driver. The game needs DirectX 11 (Windows 10 or 11)."); fresh = 1; } *w = W_; *h = H_; return fresh; }
static void shot(void);
void p_swap(void) {
    static unsigned (__stdcall *reset)(void); static int asked, bad; if (!asked) asked = 1, reset = glfn("glGetGraphicsResetStatusEXT"); extern void e_lesser(void); extern int e_chipgone;
    shot(); int gone_ = 0; if (!SwapBuffers_(dp, sf)) { int e = GetError_(); if (bad < 5) say("swap: %x\n", e); gone_ = e == 0x300E || ++bad > 20; } else bad = 0; if (!gone_ && reset) { unsigned r = reset(); if (r) say("reset: %x\n", r), gone_ = 1; }
    if (e_chipgone) e_chipgone = 0, gone_ = 1;
    if (gone_) { say("the graphics chip was reset (%d)\n", ++lost_); if (lost_ > 6) sorry(L"The graphics chip of this computer keeps giving up.\n\nPlease install the newest graphics driver, and close other programs that use much graphics."); double t = now(); MakeCurrent_(dp, 0, 0, 0); DestroySurface_(dp, sf); DestroyContext_(dp, cx); Terminate_(dp); cx = 0; sf = 0; bad = 0; asked = 0; e_lesser(); off += (now() - t) * 60; }      // the driver was started anew: everything is loaded once more, and there is less to do for it from now on
    pump(); double n = at60(); v_++; if (v_ - n > .6) { double t = (v_ - n - .45) / 60; if (t > .03) t = .03; double e = now() + t; if (t > .002) Sleep((DWORD)((t - .001) * 1000)); while (now() < e) YieldProcessor(); if (v_ - at60() > 8) off -= v_ - at60(); }      // screens that show 120 or 144 pictures a second wait
}
// ---------------------------------------------------------------- sound: four small pieces that take turns
static unsigned __stdcall music_(void *a) {
    (void)a; enum { N = 640, K = 4 }; static short b[K][N * 2]; static WAVEHDR h[K]; HANDLE e = CreateEventW(0, 0, 0, 0); HWAVEOUT o; WAVEFORMATEX f = { WAVE_FORMAT_PCM, 2, 44100, 44100 * 4, 4, 16, 0 }; SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_TIME_CRITICAL);
    for (;;) { if (waveOutOpen(&o, WAVE_MAPPER, &f, (DWORD_PTR)e, 0, CALLBACK_EVENT)) { Sleep(3000); continue; } for (int i = 0; i < K; i++) { memset(h + i, 0, sizeof *h); h[i].lpData = (char *)b[i]; h[i].dwBufferLength = N * 4; waveOutPrepareHeader(o, h + i, sizeof *h); h[i].dwFlags |= WHDR_DONE; }
        for (int bad = 0; !bad;) { int any = 0; for (int i = 0; i < K; i++) if (h[i].dwFlags & WHDR_DONE) { if (focus && !minimized) snd_mix(b[i], N); else memset(b[i], 0, sizeof b[i]); h[i].dwFlags &= ~WHDR_DONE; if (waveOutWrite(o, h + i, sizeof *h)) bad = 1; any = 1; } if (!any && WaitForSingleObject(e, 1500) == WAIT_TIMEOUT) bad = 1; }      // headphones pulled out: begin again with whatever there is
        waveOutReset(o); for (int i = 0; i < K; i++) waveOutUnprepareHeader(o, h + i, sizeof *h); waveOutClose(o); Sleep(500); }
    return 0;
}
// ---------------------------------------------------------------- for tests: SHAGGY_KEYS holds words: wN waits, kN presses a key, KN holds it, LN lets go, gX,Y pushes the mouse, mX,Y puts it there, cN clicks, pNAME takes a picture, q the end
static void shot(void) {
    static char *s; static int on, wait, up, upt; if (!on) { on = 1; s = getenv("SHAGGY_KEYS"); if (s) s = strdup(s); } if (!s) return; if (upt && !--upt) { if (up > 0) desk_key(up, 0); else desk_button(-up, 0); } if (wait) { wait--; return; }
    char *w = strtok(on == 1 ? s : 0, " "); on = 2; if (!w) return; float x = 0, y = 0; wait = 4; if (*w == 'w') wait = atoi(w + 1); else if (*w == 'k') desk_key(up = atoi(w + 1), 1), upt = 3; else if (*w == 'K') desk_key(atoi(w + 1), 1); else if (*w == 'L') desk_key(atoi(w + 1), 0); else if (*w == 'g') sscanf(w + 1, "%f,%f", &x, &y), desk_push(x, y); else if (*w == 'm') sscanf(w + 1, "%f,%f", &x, &y), desk_move(x, y); else if (*w == 'c') desk_button(atoi(w + 1), 1), up = -atoi(w + 1), upt = 3; else if (*w == 'q') leaving = 1; else if (*w == 'F') *(volatile int *)8 = 1;
#ifdef HOOKS      /* only in a test program: jumps to a stage or a place */
    else if (*w == 'h') { dbg_hook = atoi(w + 1); }
#endif
     else if (*w == 'X') { void (__stdcall *f)(unsigned, unsigned) = glfn("glLoseContextCHROMIUM"); say("test: the chip is taken away%s\n", f ? "" : " (cannot)"); if (f) f(0x8253, 0x8253); } else if (*w == 'T') say("%d steps in %.1f s\n", v_, now() - t0_);
    else if (*w == 'p') { unsigned char *b = malloc(W_ * H_ * 4); ((void (__stdcall *)(int, int, int, int, unsigned, unsigned, void *))glfn("glReadPixels"))(0, 0, W_, H_, 0x1908, 0x1401, b); char n[1300]; snprintf(n, sizeof n, "%s.ppm", w + 1); FILE *f = fopen(n, "wb"); if (f) { fprintf(f, "P6 %d %d 255\n", W_, H_); for (int j = H_ - 1; j >= 0; j--) for (int i = 0; i < W_; i++) fwrite(b + (j * W_ + i) * 4, 1, 3, f); fclose(f); } free(b); }
}
int WINAPI wWinMain(HINSTANCE in, HINSTANCE q, LPWSTR cmd, int show) {
    (void)q; (void)show; InitializeCriticalSection(&io); GetModuleFileNameW(0, here, 600); wchar_t *b = wcsrchr(here, '\\'); if (b) *b = 0; wchar_t ap[MAX_PATH] = L"."; SHGetFolderPathW(0, CSIDL_APPDATA, 0, 0, ap); swprintf(dir_, 600, L"%ls\\%ls", ap, TEXT(GAMENAME)); CreateDirectoryW(dir_, 0); wchar_t p[700]; swprintf(p, 700, L"%ls\\shaders", dir_); CreateDirectoryW(p, 0); SetUnhandledExceptionFilter(fault); mark(1); if (!GetShortPathNameW(dir_, p, 600)) wcscpy(p, dir_); WideCharToMultiByte(CP_ACP, 0, p, -1, dir8, sizeof dir8, 0, 0);
    BOOL (WINAPI *aware)(HANDLE) = (void *)GetProcAddress(GetModuleHandleW(L"user32.dll"), "SetProcessDpiAwarenessContext"); if (!aware || !aware((HANDLE)-4)) SetProcessDPIAware(); timeBeginPeriod(1); { wchar_t w[700]; swprintf(w, 700, L"%ls\\window", dir_); FILE *f = _wfopen(w, L"rb"); if (f) full = fgetc(f) != 'w', fclose(f); } if (wcsstr(cmd, L"-window")) full = 0;
    openpak(); loadgl(); WNDCLASSW c = { CS_OWNDC | CS_HREDRAW | CS_VREDRAW, proc, 0, 0, in, LoadIconW(in, MAKEINTRESOURCEW(1)), LoadCursor(0, IDC_ARROW), (HBRUSH)GetStockObject(BLACK_BRUSH), 0, L"ShaggyCat" }; RegisterClassW(&c); int sw = GetSystemMetrics(SM_CXSCREEN), sh = GetSystemMetrics(SM_CYSCREEN), h = sh * 3 / 4, w = h * 16 / 9; if (w > sw * 9 / 10) w = sw * 9 / 10, h = w * 9 / 16; const char *ws = getenv("SHAGGY_SIZE"); if (ws) sscanf(ws, "%dx%d", &w, &h);
    RECT r = { 0, 0, w, h }; AdjustWindowRect(&r, WS_OVERLAPPEDWINDOW, 0); w = r.right - r.left; h = r.bottom - r.top; win = CreateWindowExW(0, L"ShaggyCat", TEXT(GAMENAME), WS_OVERLAPPEDWINDOW, MAX(0, (sw - w) / 2), MAX(0, (sh - h) / 2), w, h, 0, 0, in, 0); if (!win) sorry(L"No window could be opened."); if (full) whole_(1); ShowWindow(win, SW_SHOW); SetForegroundWindow(win); SetFocus(win); hdc_ = GetDC(win); RECT k; GetClientRect(win, &k); W_ = k.right; H_ = k.bottom;
    RAWINPUTDEVICE d = { 1, 2, 0, win }; RegisterRawInputDevices(&d, 1, sizeof d); _beginthreadex(0, 0, music_, 0, 0, 0); t0_ = now(); return game_main();
}
