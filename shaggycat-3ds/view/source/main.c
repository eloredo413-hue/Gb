// Shows every character as the games draw it. L, R: who; A, B: what he does; circle pad: turn; X, Y: nearer, further
#include "ui.h"
#include "view.h"
#include <stdio.h>
void snd_init(void); enum { N = sizeof LIST / sizeof *LIST };
static int near_; static void test(int *who, int *an) { static int t; if (++t % 20) return; FILE *f = fopen("sdmc:/cmd.txt", "r"); if (!f) return; int a, b, c = 0, d = 0; if (fscanf(f, "%d %d %d %d", &a, &b, &c, &d) >= 2) *who = a % N, *an = b, near_ = d; fclose(f); remove("sdmc:/cmd.txt"); extern int turn; turn = c; }
int turn = 3000;
int main(void) {
    e_init(); ui_init(); static Model *m[N]; static int t[N]; int mark = e_texmark(); (void)mark; static Actor a; int who = 0, an = 0, cur = -1, dist = FX(5), old = -1; float ms = 0;
    for (int f = 0;; f++) {
        e_input(); test(&who, &an); if (down & KEY_R) who = (who + 1) % N, an = 0; if (down & KEY_L) who = (who + N - 1) % N, an = 0; if (down & KEY_A) an++; if (down & KEY_B) an--; if (held & KEY_X) dist -= 80; if (held & KEY_Y) dist += 80; turn += padx / 8;
        if (cur != who) { cur = who; char b[40]; if (!m[who]) { snprintf(b, sizeof b, "%s.mdl", LIST[who].name); m[who] = e_file(b, 0, 1); snprintf(b, sizeof b, "%s.tx", LIST[who].name); t[who] = e_tex(b, 0); } a_reset(&a, 1); a.m = m[who]; old = -1; dist = MAX(FX(2.4f), m[who]->radius * 2); }
        int n = LIST[who].n; an = (an + n) % n; if (old != an) { old = an; a_play(&a, an, 6); ui_clear(0, 0, 256, 192); ui_card(28, 60, 200, 70, 0x3868d8); char b[24]; snprintf(b, sizeof b, "%s", LIST[who].name); for (char *q = b; *q; q++) *q -= *q > 96 ? 32 : 0; ui_center(128, 72, b, 2, 0xffd848); ui_center(128, 100, LIST[who].an[an], 1, 0); ui_center(128, 146, "L, R: WHO   A, B: WHAT HE DOES", 1, 0xd0e8ff); ui_center(128, 162, "X, Y: NEAR, FAR   CIRCLE PAD: TURN", 1, 0xd0e8ff); }
        if (near_) dist = near_; a_tick(&a, 128); if (a_done(&a)) { static int w; if (++w > 40) w = 0, a.pos = 0; }
        cam.eye = v3(0, m[who]->radius * 45 / 100 + dist / 8, dist); cam.yaw = 0; cam.pitch = 600; cam.tanv = FX(.42f); cam.near = 400; cam.far = 80 * ONE; e_focus = dist; e_begin(); e_soft(0xffffff, 0x303848);
        Mtx w; m_yaw(&w, v3(0, 0, 0), 0, ONE); e_world(&w); e_bind(-1); e_poly(31, 1, F_FLAT | F_TWO); GFX_COLOR = RGB15(13, 24, 12); GFX_BEGIN = GL_QUADS; int R = 30000; e_vtx(-R, 0, R); e_vtx(R, 0, R); GFX_COLOR = RGB15(18, 27, 20); e_vtx(R, 0, -R); e_vtx(-R, 0, -R);
        { Mtx b; m_yaw(&b, cam.eye, 0, 6 * ONE); e_world(&b); e_poly(31, 1, F_FLAT | F_TWO | F_BACK); GFX_COLOR = RGB15(27, 30, 31); GFX_BEGIN = GL_QUADS; int q = 8000; e_vtx(-q, -q, -q); e_vtx(q, -q, -q); GFX_COLOR = RGB15(11, 20, 31); e_vtx(q, q, -q); e_vtx(-q, q, -q); }
        m_yaw(&w, v3(0, 0, 0), turn, ONE); e_actor(&a, t[who], &w, 1, 31, F_TOON); if (m[who]->nlists > 1) e_part(a.m, 1); e_end();
        hud_begin(); hud_icon(0, 4, 3); hud_text(22, 6, "X00", 0); hud_at(2); char b[32]; snprintf(b, sizeof b, "%d", e_usep); hud_text(210, 6, b, 1); u64 q = svcGetSystemTick(); (void)q; (void)ms; for (int i = 0; i < 5; i++) hud_at(1), hud_icon(i < 3 ? 6 : 7, 74 + i * 23, 3); e_vsync(1);
    }
}
