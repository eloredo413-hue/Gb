#include "../../common/eng.h"
#include "../gen/list.h"
volatile int v_model, v_anim, v_yaw = 4000, v_pitch = 1500, v_dist = 16000, v_eye, v_y = 3000, v_bg, v_run = 1;
volatile int st_poly, st_loop, st_at;
int main(void) {
    e_init(); if (v_bg) glEnable(GL_OUTLINE); glDisable(GL_ANTIALIAS); videoSetMode(MODE_0_3D); 
    static u16 toon[32]; for (int i = 0; i < 32; i++) toon[i] = i < 11 ? RGB15(16, 15, 23) : i < 19 ? RGB15(24, 24, 29) : 0x7fff; e_toon(toon);
    static const u16 ed[8] = { 0, 0, 0, 0, 0, 0, 0, 0 }; e_edges(ed);
    int t[NM]; for (int i = 0; i < NT; i++) t[i] = e_tex(TEXS[i], 0);
    static Actor a[NM]; for (int i = 0; i < NM; i++) a[i].m = MODELS[i];
    GFX_CLEAR_COLOR = RGB15(14, 22, 27) | 31 << 16 | 63 << 24;
    while (1) { st_loop++; st_at = 1;
        const Model *m = MODELS[v_model]; Actor *q = &a[v_model];
        cam.eye = v3(0, v_y + mulq(sinq(v_pitch), v_dist), mulq(cosq(v_pitch), v_dist)); cam.yaw = 0; cam.pitch = v_pitch; cam.tanv = FX(.3f); cam.near = 400; cam.far = 100 * ONE; cam.shiftx = cam.shifty = 0;
        st_at = 2; e_begin(); st_at = 3; e_soft(0xffffff, 0x303848);
        Mtx w; m_yaw(&w, v3(0, 0, 0), v_yaw, ONE);
        st_at = 4; if (m->nanim) { if (v_run) { a_play(q, v_anim, 8); a_tick(q, 128); } e_actor(q, t[MTEX[v_model]], &w, 9, 31, F_TOON); if (m->nlists > 1) e_part(m, 1 + v_eye); }
        else e_model(m, t[MTEX[v_model]], &w, 9, 31, F_TOON);
        st_at = 5; gx_wait(); st_at = 6; for (int i = 0; i < 20000 && (GFX_STATUS & BIT(27)); i++); st_poly = GFX_POLYGON_RAM_USAGE;
        st_at = 7; e_end(); st_at = 8; e_vsync(1);
    }
}
