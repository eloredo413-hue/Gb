// The browser: WebGL 2, the files in a few packs next to the page (web/index.html loads them and hands them over), sound in small pieces ahead of time. Built by tools/web.py
#include <emscripten.h>
#include <emscripten/html5.h>
#include <emscripten/html5_webgl.h>
#include <stdio.h>
#include <stdlib.h>
#include "desk.c"
int game_main(void); int dbg_hook; const char *const desk_web = "web"; static int leaving_, focus = 1; static double hidden_;
EM_JS(int, js_size, (const char *n), { const f = Module.files.get(UTF8ToString(n)); return f ? f.length : -1; });
EM_JS(void, js_copy, (const char *n, char *to), { HEAPU8.set(Module.files.get(UTF8ToString(n)), to); });
void *p_asset(const char *n, int *z) { int k = js_size(n); if (k < 0) return 0; char *b = malloc(k + 16); if (!b) return 0; js_copy(n, b); b[k] = 0; if (z) *z = k; return b; }
const char *p_dir(void) { return "/save"; }
static double t0_, off; static int v_; static double now(void) { return emscripten_get_now() * .001; }
static double at60(void) { return (now() - t0_) * 60 - off; }
int p_vbl(void) { double n = at60(); if (n - v_ > 1.75) v_ += (int)(n - v_ - .35); return v_; }
void *p_gl(const char *n) { (void)n; return 0; }
int p_need(void) { return 1; }
EM_JS(void, js_canvas, (int *w, int *h), { const c = Module.canvas, d = Math.min(window.devicePixelRatio || 1, 2), W = Math.max(320, Math.round(c.clientWidth * d)), H = Math.max(180, Math.round(c.clientHeight * d)); if (c.width != W || c.height != H) { c.width = W; c.height = H; } HEAP32[w >> 2] = W; HEAP32[h >> 2] = H; });
// the browser may take the graphics chip away at any time (too much memory, another program, the driver) and give it back a little later: then everything is loaded into it once more, and the game asks less of it
EM_JS(int, js_lost, (void), { return Module.lost | 0; });      // 1 it is gone, 2 it is back
EM_JS(void, js_back, (void), { Module.lost = 0; const g = GL.currentContext; if (g) { g.initExtensionsDone = false; GL.initExtensions(g); } });
EM_JS(void, js_gone, (void), { Module.stop("The graphics chip gave up. Load the page again: the game then starts with simpler graphics."); });
EM_JS(int, js_fell, (void), { return Module.fell | 0; });
EM_JS(int, js_chip, (char *b, int n), { let s = ""; try { const g = GL.currentContext.GLctx, x = g.getExtension("WEBGL_debug_renderer_info"); s = x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER); } catch (e) {} stringToUTF8(s || "", b, n); return 0; });
int p_fell(void) { return js_fell(); }
const char *p_chip(void) { static char b[300]; js_chip(b, sizeof b); return b; }
static int again_; void e_lesser(void);
int p_ready(int *w, int *h) {
    static int on; js_canvas(w, h); if (again_) { again_ = 0; return 1; } if (on) return 0; on = 1; EmscriptenWebGLContextAttributes a; emscripten_webgl_init_context_attributes(&a); a.majorVersion = 2; a.alpha = a.depth = a.stencil = a.antialias = 0; a.powerPreference = EM_WEBGL_POWER_PREFERENCE_HIGH_PERFORMANCE; a.enableExtensionsByDefault = 1; EMSCRIPTEN_WEBGL_CONTEXT_HANDLE c = emscripten_webgl_create_context("#game", &a);
    if (c <= 0) { EM_ASM({ Module.sorry("This browser cannot show 3D graphics (WebGL 2). Try a current version of Chrome, Edge, Firefox or Safari, and switch hardware acceleration on in its settings."); }); emscripten_exit_with_live_runtime(); } emscripten_webgl_make_context_current(c); return 1;
}
// ---- sound: pieces of a sixtieth of a second, always a little ahead; more of them while something loads
EM_JS(double, js_ahead, (void), { const a = Module.audio; return !a || a.state != "running" ? -1 : Math.max(0, Module.next - a.currentTime); });
EM_JS(void, js_sound, (const short *p, int n), { const a = Module.audio, b = a.createBuffer(2, n, 44100), l = b.getChannelData(0), r = b.getChannelData(1); for (let i = 0, q = p >> 1; i < n; i++) { l[i] = HEAP16[q++] / 32768; r[i] = HEAP16[q++] / 32768; } const s = a.createBufferSource(); s.buffer = b; s.connect(a.destination); const t = Math.max(Module.next, a.currentTime + .02); s.start(t); Module.next = t + n / 44100; });
extern void (*e_busy)(void);
static void sound(void) { static short b[735 * 2]; double a = js_ahead(); if (a < 0) return; double want = e_busy ? .30 : .075; for (int i = 0; i < 24 && a < want; i++) { snd_mix(b, 735); js_sound(b, 735); a += 1 / 60.; } }
// ---- the mouse belongs to the game while it is played, if the browser lets it go
EM_JS(int, js_hold, (int on), { Module.want = !!on; const c = Module.canvas; if (Module.nolock) return 1; if (on && document.pointerLockElement != c) { if (Module.click) Module.lock(); } else if (!on && document.pointerLockElement == c) { Module.let = 1; document.exitPointerLock(); } return 0; });
EM_JS(int, js_pad, (float *o), { if (Module.nopads) return -1; let g; try { g = navigator.getGamepads ? [...navigator.getGamepads()].find(p => p && p.connected && p.mapping == "standard") : 0; } catch (e) { Module.nopads = 1; return -1; } if (!g) return -1; let b = 0; for (let i = 0; i < 16; i++) if (g.buttons[i] && g.buttons[i].pressed) b |= 1 << i; for (let i = 0; i < 4; i++) HEAPF32[(o >> 2) + i] = g.axes[i] || 0; return b; });
static float dead(float v) { return v > -.18f && v < .18f ? 0 : v; }
static void pads(void) { float a[4]; int g = js_pad(a); if (g < 0) { if (desk_pad) desk_pads(0, 0, 0, 0, 0), desk_pad = 0; return; } static const unsigned M[16] = { VA, VB, VX, VY, VL, VR, 0, 0, VSEL, VSTART, 0, 0, VUP, VDOWN, VLEFT, VRIGHT }; unsigned b = 0; for (int i = 0; i < 16; i++) if (g >> i & 1) b |= i == 6 || i == 7 ? ui_ctrl == 1 ? VX : VR : M[i]; desk_pads(b, dead(a[0]), -dead(a[1]), dead(a[2]), -dead(a[3])); }
EM_JS(void, js_buzz, (int ms), { try { const g = [...navigator.getGamepads()].find(p => p && p.connected); g.vibrationActuator.playEffect("dual-rumble", { duration: ms + 30, strongMagnitude: ms > 100 ? .7 : .3, weakMagnitude: .35 }); } catch (e) {} });
void p_buzz(int ms) { if (desk_pad) js_buzz(ms); }
EM_JS(void, js_full, (void), { const d = document, r = d.documentElement; if (d.fullscreenElement) d.exitFullscreen(); else if (r.requestFullscreen) { try { const p = r.requestFullscreen({ navigationUI: "hide" }); if (p && p.catch) p.catch(() => {}); } catch (e) {} } });
void p_window(void) { js_full(); } void p_leave(void) { }
EM_JS(void, js_arrow, (int on), { Module.canvas.style.cursor = on ? "default" : "none"; });
EM_ASYNC_JS(void, js_frame, (void), { await new Promise(r => requestAnimationFrame(() => { if (!Module.stopped) r(); })); });
EM_JS(void, js_save, (void), {  try { for (const f of FS.readdir("/save")) { if (f[0] == ".") continue; const m = +FS.stat("/save/" + f).mtime; if (Module.saved[f] == m) continue; Module.saved[f] = m; localStorage.setItem(Module.key + f, btoa(String.fromCharCode(...FS.readFile("/save/" + f)))); } } catch (e) {} });
// what the page calls
EMSCRIPTEN_KEEPALIVE void w_key(int k, int dn) { desk_key(k, dn); }
EMSCRIPTEN_KEEPALIVE void w_button(int b, int dn) { desk_button(b, dn); }
EMSCRIPTEN_KEEPALIVE void w_move(float x, float y, float dx, float dy) { if (!mocap) desk_move(x, y); if (desk_holds()) desk_push(dx, dy); }
EMSCRIPTEN_KEEPALIVE void w_held(int on) { mocap = on; mrx = mry = 0; if (!on) mox = moy = .5f, moshown = 0; }
EMSCRIPTEN_KEEPALIVE void w_focus(int on) { focus = on; if (!on) desk_drop(); }
EMSCRIPTEN_KEEPALIVE int w_playing(void) { return desk_holds(); }
EMSCRIPTEN_KEEPALIVE void w_hook(int n) { dbg_hook = n; }
EMSCRIPTEN_KEEPALIVE int w_state(void) { return e_busy ? -1 : ui_ctrl; }
void p_swap(void) {
    static int n; sound(); if (++n % 30 == 0) js_save(); pads(); if (js_hold(desk_holds()) && mocap != desk_holds()) w_held(desk_holds());      // a browser that keeps the mouse: turn as far as the arrow goes
    if (wantwin) wantwin = 0, js_full(); static int shown = -1; if (moshown > 0) moshown--; int s = !mocap && moshown > 0; if (s != shown) js_arrow(shown = s);
    if (js_lost()) { double a = now(); while (js_lost() == 1) { if (now() - a > 12) { e_lesser(); js_save(); js_gone(); emscripten_exit_with_live_runtime(); } js_frame(); } js_back(); e_lesser(); again_ = 1; off += (now() - a) * 60; }
    double a = now(); v_++; do { js_frame(); } while (v_ - at60() > .6 && now() - a < .1); double d = now() - a; if (d > .4) off += (d - .016) * 60; if (v_ - at60() > 8) off -= v_ - at60();      // screens that show more than 60 pictures a second wait; a hidden page stands still
}
int main(void) { t0_ = now(); return game_main(); }
