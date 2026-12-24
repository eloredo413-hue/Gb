import re
src=open('/home/user/Gb/shaggycat-3ds/3d/source/main.c').read().split('\n')
def find(s,k=0):
    r=[i for i,l in enumerate(src) if s in l]; assert r,s; return r[k]
def L(a,b): return '\n'.join(src[find(a):find(b)])          # from the line with a up to the one before b
def sub(t,a,b): assert a in t,a[:90]; return t.replace(a,b)
o=[]
o.append(open('/tmp/claude-0/s/341932493820/scratchpad/p3_a.c').read())
t=L('static const u32 FOG[6]','static int lit_ = -1;'); o.append(t)
o.append('static int lit_ = -1; static const u8 TUNE[9] = { M_HUB, M_GARDEN, M_HOUSE, M_HARBOR, M_ROOF, M_SNOW, M_CELLAR, M_BOSS, M_HOUSE };\nstatic void corner_f(float x, float y, float z, u32 c) { e_vtxf(x, y, z, 0, 0, 0xff000000 | (c >> 16 & 255) | (c & 0xff00) | (c & 255) << 16); }')
o.append(open('/tmp/claude-0/s/341932493820/scratchpad/p3_b.c').read())
t=L('// how bright it is here, Q8','// ------------------------------------------------------------------ drawing'); o.append(t)
t=L('// ------------------------------------------------------------------ drawing','static int pose_ = -1, poseeye;')
t=sub(t,'b = CLAMP(b, 120, 320) & ~7;','b = CLAMP(b, 120, 320) & ~3;')
t=sub(t,'e_quad(p, w, w, k % 4 * 16','e_quad(p, w, w, k % 4 * 16')
t=sub(t,'a = 150 - CLAMP((y - f) >> 8, 0, 70)','a = 132 - CLAMP((y - f) >> 8, 0, 52)')
t=sub(t,'e_actor(&a, mtx[k], &w, id, al, fl | F_FOG); return; }','e_actor(&a, mtx[k], &w, id, al, fl | F_FOG | cast_); return; }'); t=sub(t,'e_model(m, mtx[k], &w, id, al, fl | F_FOG);\n}','e_model(m, mtx[k], &w, id, al, fl | F_FOG | cast_);\n}')
t=sub(t,'static int big_, blit = -1;','static int big_, blit = -1, cast_ = F_CAST;')
o.append(t); o.append('static int pose_ = -1, poseeye;')
t=L('static void drawcat(int run) {','// the path of the claws')
t=sub(t,'catpitch += (pt - catpitch) / 3;','ease(&fpitch, pt, 3, run); catpitch = fpitch;')
t=sub(t,'int d = angdiff(catyaw, g.face); catyaw += ABS(d) > 12000 ? d : d / 2;','int d = angdiff(catyaw, g.face); { float q = 0; if (ABS(d) > 12000) q = d; else ease(&q, d, 2, run); catyaw += (int)q; }')
t=sub(t,'squashy += (want - squashy) / 3;','{ static float q; q = squashy; ease(&q, want, 3, run); squashy = q; }')
t=sub(t,'if (g.ground && !wg) squashy','if (run && g.ground && !wg) squashy'); t=sub(t,'wg = g.ground;','if (run) wg = g.ground;')
t=sub(t,'s = s * MAX(0, 17 - g.tm) / 8;','s = s * MAX(0.f, 18 - g.tm - al_) / 8;')
t=sub(t,'static int lean; lean += ((g.act == A_BELLY ? CLAMP(-g.lean * 5, -4200, 4200) : 0) - lean) / 5;','static float flean; ease(&flean, g.act == A_BELLY ? CLAMP(-g.lean * 5, -4200, 4200) : 0, 5, run); int lean = flean;')
t=sub(t,'static int low; const s8 *L = LOW[a->anim]; int fr','static float flow; const s8 *L = LOW[a->anim]; int fr'); t=sub(t,'low = t > low ? t : low + (t - low) / 3; int up','if (t > flow) flow = t; else ease(&flow, t, 3, run); int low = flow, up')
t=sub(t,'bcat += (bright(g.x, g.y, g.z) - bcat) / 5; lights(bcat);','{ static float q; q = bcat; ease(&q, bright(g.x, g.y, g.z), 5, run); bcat = q; } lights(bcat); e_gloss(nightk() > 16 || THEME == 4 ? 2.30f : .34f);')
t=sub(t,'e_actor(a, tcat, &m, 20, 31, F_FOG);','e_actor(a, tcat, &m, 20, 31, F_FOG | F_CAST | F_CATCH);')
t=sub(t,'if (run && ++blinkt > 95) blinkt = 0;','if (run) blinkt += e_rate; if (blinkt > 190) blinkt = 0;'); t=sub(t,'blinkt < 2 ? 2 : blinkt < 4 ? 3 : 1','blinkt < 3 ? 2 : blinkt < 7 ? 3 : 1')
t=sub(t,'if (e_seen(v3(g.x, g.y, g.z), U(3)) < U(g.mega ? 11 : 6)) e_part(a->m, 6);','if (e_seen(v3(g.x, g.y, g.z), U(3)) < U(g.mega ? 24 : 14)) e_part(a->m, 6); e_gloss(.34f);')
t=sub(t,'if (run && ko != had)','if (stepd && ko != had)'); t=sub(t,'a_play(a, an, bl); if (run) a_tick(a, sp);','PLAY(a, an, bl); if (run) TICK(a, sp);'); t=sub(t,'if (a->anim == an) a_play(a, 0, 0);','if (a->anim == an) a_play(a, 0, 0);')
t=sub(t,'if (g.inv && g.act != A_HURT && g.act != A_WIN && g.inv & 2) return;','if (g.inv && g.act != A_HURT && g.act != A_WIN && g.inv & 4) return;')
o.append(t)
t=L('// the path of the claws','static float mid_[16]')
t=sub(t,'int t = 14 - g.swipe, whirl','float t = 13 - g.swipe + al_; int whirl'); t=sub(t,'int k = t - 1, len = whirl ? 21000 : 15000, head_ = whirl ? -4000 + k * 4600 : -3000 + MIN(k, 3) * 4400, tail','float k = t - 1; int len = whirl ? 21000 : 15000, head_ = whirl ? -4000 + k * 4600 : -3000 + MIN(k, 3) * 4400, tail'); t=sub(t,'enum { N = 16 };','enum { N = 32 };')
o.append(t)
t=L('static float mid_[16]','static void drawfoe(int i')
t=sub(t,'Obj *o = ob + i; int t = o->was, k = t - O_MOUSE, T = o->tm, sx','Obj *o = ob + i; int t = o->was, k = t - O_MOUSE, sx'); t=sub(t,'if (k < 0 || k > 8) return;','if (k < 0 || k > 8) return; float T = MAX(0, o->tm - 1 + al_);')
t=sub(t,'a->pos = MIN(T, 47) << 8;','a->pos = MIN(T, 47) * 256;'); t=sub(t,'&w, 20, 31, F_FOG); e_part(a->m, 1);','&w, 20, 31, F_FOG | F_CAST); e_part(a->m, 1);')
o.append(t)
t=L('static void drawfoe(int i','// the door of the house')
t=sub(t,'a_play(a, an, 4); if (run) a_tick(a, sp);','PLAY(a, an, 4); if (run) TICK(a, sp);'); t=sub(t,'px[i] += (A - px[i]) / 3; pz[i] += (B - pz[i]) / 3;','ease(px + i, A, 3, run); ease(pz + i, B, 3, run);'); t=sub(t,'static s16 px[NO], pz[NO];','static float px[NO], pz[NO];'); t=sub(t,'(ABS(px[i]) + ABS(pz[i])) / 50','(int)(ABS(px[i]) + ABS(pz[i])) / 50')
t=sub(t,'(gone && o->st ? F_MIRROR : 0) | F_FOG)','(gone && o->st ? F_MIRROR : 0) | F_FOG | F_CAST)'); t=t.replace('U(26)','U(40)')
o.append(t)
t=L('// the door of the house','static int fly_;')
t=t.replace('if (run) a_tick(&','if (run) TICK(&'); t=t.replace('a_play(&king_, an, an == 11 ? 1 : 4)','PLAY(&king_, an, an == 11 ? 1 : 4)')
t=re.sub(r'if \((.*?)run && !\(rnd\(\)',lambda m:'if ('+m.group(1)+'stepd && !(rnd()',t); assert 'run && !(rnd' not in t
t=sub(t,'if (g.kst == 6) { if (run) spark','if (g.kst == 6) { if (stepd) spark')
t=sub(t,'int spin = frameno * 260;','int spin = frameno * 260; cast_ = F_CAST;')
t=sub(t,'if (!far || far > U(90) || (far > U(60) && (t == O_FISH || t == O_BLUE))) continue;','if (!far || far > U(130) || (far > U(100) && (t == O_FISH || t == O_BLUE))) continue;')
for a in ('e_actor(&fish_, tblue, &w, id, 31, F_BRIGHT)','e_actor(&bell_, mtx[X_bell], &w, id, 31, 0)','e_actor(&spr_, mtx[X_spring], &w, id, 31, 0)','e_actor(&king_, mtx[X_king], &w, 20, 31, 0)','e_model(mdl[X_milk], mtx[X_milk], &w, id, 31, F_FOG)','&w, id, 31, F_FOG); break; }'):
    assert a in t,a; q=a.rindex(')'); t=t.replace(a,re.sub(r', (F_BRIGHT|F_FOG|0)\)',lambda m:', '+('F_CAST' if m.group(1)=='0' else m.group(1)+' | F_CAST')+')',a))
t=sub(t,"o->was ? 15 : 31, F_BRIGHT)","o->was ? 15 : 31, F_BRIGHT | (o->was ? 0 : F_CAST))")
t=sub(t,'thing(out ? X_doorout : X_doorin, p.x, p.y, z, yw, ONE, 20, 31, 0); blit = -1;','cast_ = 0; thing(out ? X_doorout : X_doorin, p.x, p.y, z, yw, ONE, 20, 31, 0); cast_ = F_CAST; blit = -1;')
o.append(t)
o.append('static int fly_; static float fc_[5];      // for tests: a free eye')
t=L('static int look(int near_)','// one sun; it sinks'); t=sub(t,'int dx = g.ex - g.tx, dz = g.ez - g.tz; cam.pitch = at2(g.ey - g.ty, hyp(dx, dz)); if (cam.pitch > 8192) cam.pitch -= 32768;','float dx = g.ex - g.tx, dz = g.ez - g.tz; cam.pitch = (int)lrintf(atan2f(g.ey - g.ty, sqrtf(dx * dx + dz * dz)) * 5215.189f);')
t=sub(t,' e_focus = CLAMP(g.dist, U(3), U(9));',''); o.append(t)
t=L('// one sun; it sinks','// the sky: a dome'); o.append(t)
o.append('''// the sky: a dome round the eye. its picture shows half a turn, the horizon is a little below its middle
static void sky_(int t, const Mtx *m, float turn_, int fl) {
    enum { N = 36, R = 9 }; static int dome = -1; if (dome < 0) {
        static const float EL[R] = { -80, -28, -14, 0, 12, 26, 42, 62, 88 }; static Wv v[R * (N + 1)]; static u16 ix[(R - 1) * N * 6]; int n = 0;
        for (int j = 0; j < R; j++) { float e = EL[j] * .0174533f, c = cosf(e) * 100, t = CLAMP(1 - (.703f - EL[j] / 90), .006f, .994f); for (int i = 0; i <= N; i++) { float a = i * 6.2831853f / N; v[j * (N + 1) + i] = (Wv){ sinf(a) * c, sinf(e) * 100, -cosf(a) * c, i * 2.f / N, t, 0, 0, ~0u }; } }
        for (int j = 0; j + 1 < R; j++) for (int i = 0; i < N; i++) { int a = j * (N + 1) + i, b = a + N + 1; u16 q[6] = { a, a + 1, b + 1, a, b + 1, b }; memcpy(ix + n, q, sizeof q); n += 6; } dome = e_mesh(v, R * (N + 1), ix, n); }
    e_scroll(turn_, 0, 0, 0); e_ground(dome, 0, (9 - 1) * 36 * 6, t, -1, m, fl); e_scroll(0, 0, 0, 0);
}
// what lies beyond the hedges: meadows or snow that melt into the painted hills, with trees and houses standing about
static void land_(int nk) {
    if (THEME != 1 && THEME != 5) return; enum { N = 28, R = 6 }; static const float RD[R] = { 0, 45, 75, 105, 140, 190 }; static const u8 AL[R] = { 255, 255, 235, 150, 60, 0 }; Mtx m; float cx = (W->lim[0] + W->lim[2]) / 8192.f, cz = (W->lim[1] + W->lim[3]) / 8192.f, y = -.06f, sc = THEME == 5 ? .085f : .25f; m_yaw(&m, v3(0, 0, 0), 0, ONE); u32 c = night_ & 0xffffff; int gnd = -1; for (int i = 0; i < COURSE[g_n].nmat; i++) if (!strcmp(MATS[COURSE[g_n].mat[i]], THEME == 5 ? "m_snow.tx" : "m_grass.tx")) gnd = mat_[i]; if (gnd < 0 || cam.eye.y < 0) return;
    if (THEME == 5) { u32 q = 0; for (int i = 0; i < 24; i += 8) q |= ((c >> i & 255) * 238 >> 8) << i; c = q; }
    e_world(&m); e_poly(31, 0, F_BACK | F_FLAT | F_TWO); e_bind(gnd); GFX_BEGIN = GL_QUADS; for (int j = 0; j + 1 < R; j++) for (int i = 0; i < N; i++) { float a = i * 6.2831853f / N, b = (i + 1) * 6.2831853f / N, r = RD[j], s = RD[j + 1]; u32 p = (u32)AL[j] << 24 | c, q = (u32)AL[j + 1] << 24 | c; float P[4][2] = { { cx + sinf(a) * r, cz + cosf(a) * r }, { cx + sinf(b) * r, cz + cosf(b) * r }, { cx + sinf(b) * s, cz + cosf(b) * s }, { cx + sinf(a) * s, cz + cosf(a) * s } }; for (int k = 0; k < 4; k++) e_vtxf(P[k][0], y, P[k][1], P[k][0] * sc, P[k][1] * sc, k < 2 ? p : q); }
    e_bind(tfx); GFX_BEGIN = GL_QUADS; for (int i = 0; i < nfar; i++) { float w = fars[i].r * 1.5f, x = fars[i].x + fars[i].r * .55f, z = fars[i].z + fars[i].r * .75f, k = .118f; u32 q = (u32)(fars[i].m ? 90 : 120) - nk * 2; q = q << 24 | 0x281008; for (int j = 0; j < 4; j++) { float u = j == 1 || j == 2 ? 1 : -1, v = j > 1 ? 1 : -1; e_vtxf(x + u * w, y, z + v * w, .375f + u * k, .625f + v * k, q); } } e_poly(31, 0, F_FLAT);
}
static void townhouse(int i, int nk) {      // a house of the town around: four walls full of windows and a tiled roof
    static const u32 C[6] = { 0xffffff, 0xc8e8ff, 0xffe8d0, 0xd0d8ff, 0xd8ffe0, 0xe8d0ff }; float x = fars[i].x, z = fars[i].z, a = fars[i].r, b = 6, y1 = fars[i].yaw, y0 = y1 - 15; if (fars[i].s) { float t = a; a = b; b = t; } if (!e_seen(v3(FX(x), FX(y1 - 6), FX(z)), U(15))) return; int win = -1, tile = -1; for (int k = 0; k < COURSE[g_n].nmat; k++) { const char *s = MATS[COURSE[g_n].mat[k]]; if (!strcmp(s, "m_winv.tx")) win = k; if (!strcmp(s, "m_roofr.tx")) tile = mat_[k]; } if (win < 0) return;
    int bright = nk > 10 && lit__[win] > 0; float k = 1 / 3.f; e_poly(31, 0, F_FLAT | F_TWO | F_FOG | (bright ? F_BRIGHT : 0)); e_bind(bright ? lit__[win] : mat_[win]); GFX_BEGIN = GL_QUADS; const float P[5][2] = { { -a, b }, { a, b }, { a, -b }, { -a, -b }, { -a, b } }; for (int j = 0; j < 4; j++) { static const u8 S[4] = { 178, 200, 255, 255 }; u32 c = 0xff000000; for (int q = 0; q < 24; q += 8) c |= ((C[fars[i].m] >> q & 255) * S[j] >> 8) << q; float l = (j & 1 ? b : a) * 2; e_vtxf(x + P[j][0], y1, z + P[j][1], 0, 0, c); e_vtxf(x + P[j + 1][0], y1, z + P[j + 1][1], l * k, 0, c); e_vtxf(x + P[j + 1][0], y0, z + P[j + 1][1], l * k, 15 * k, c); e_vtxf(x + P[j][0], y0, z + P[j][1], 0, 15 * k, c); }
    e_poly(31, 0, F_FLAT | F_TWO | F_FOG); e_bind(tile); GFX_BEGIN = GL_QUADS; float e = .5f, h = MIN(a, b) * .62f, A = a + e, B = b + e, yy = y1 - .1f; int al = a > b; for (int j = 0; j < 2; j++) { float s = j ? 1 : -1, L = al ? A : B, W_ = al ? B : A; u32 c = j ? 0xffb8b0d0 : 0xffffffff; for (int q = 0; q < 4; q++) { float u = q == 1 || q == 2 ? L : -L, v = q > 1 ? W_ * s : 0, Y = q > 1 ? yy : yy + h; e_vtxf(x + (al ? u : v), Y, z + (al ? v : u), u * .25f, (q > 1 ? W_ * 1.2f : 0) * .25f, c); } }
    e_bind(mat_[win]); GFX_BEGIN = GL_TRIANGLES; for (int j = 0; j < 2; j++) { float s = j ? 1 : -1; u32 c = j ? 0xffc0b0d0 : 0xfff0f0f0; if (al) e_vtxf(x + a * s, y1, z - b, .02f, .97f, c), e_vtxf(x + a * s, y1, z + b, .06f, .97f, c), e_vtxf(x + a * s, y1 + h * .95f, z, .04f, .93f, c); else e_vtxf(x - a, y1, z + b * s, .02f, .97f, c), e_vtxf(x + a, y1, z + b * s, .06f, .97f, c), e_vtxf(x, y1 + h * .95f, z + b * s, .04f, .93f, c); }
}
static void farthings(void) { if (THEME == 2) { Mtx w; m_yaw(&w, v3(0, 0, 0), 0, ONE); e_world(&w); int nk = nightk(); for (int i = 0; i < nfar; i++) townhouse(i, nk); e_poly(31, 0, F_FLAT); return; } for (int i = 0; i < nfar; i++) { int k = SCN[THEME][fars[i].m]; const Model *o = mdl[k]; if (!o) continue; V3 p = v3(FX(fars[i].x), 0, FX(fars[i].z)); if (!e_seen(v3(p.x, p.y + mq(o->radius, fars[i].s) / 2, p.z), mq(o->radius, fars[i].s))) continue; lights(256); Mtx w; m_yaw(&w, p, fars[i].yaw, fars[i].s); e_model(o, mtx[k], &w, 20, 31, F_FOG); } }
static void sky(void) { Mtx m; m_yaw(&m, cam.eye, 0, ONE); int k = nightk(), fl = F_BACK | F_FLAT | F_TWO; e_poly(31, 0, fl); if (k < 32) sky_(tsky, &m, 0, fl); if (k > 0) e_poly(MIN(31, k), 0, fl), sky_(tskyn, &m, 0, fl); heavens(k); land_(k); }''')
t=L('// a torch: the stick','static void drawworld(int run)'); t=sub(t,'thing(X_torch3,','cast_ = 0; thing(X_torch3,'); t=sub(t,'q->yaw, ONE, 20, 31, 0); blit = -1; }','q->yaw, ONE, 20, 31, 0); cast_ = F_CAST; blit = -1; }'); t=t.replace('z < U(46)','z < U(80)').replace('z < U(24)','z < U(34)'); o.append(t)
t=L('static void drawworld(int run)','// ------------------------------------------------------------------ counters above')
t=sub(t,'look(500); if (shaft_)','look(500); if (!fly_ && cam.eye.y > roofy - U(.45)) cam.eye.y = roofy - U(.45); if (shaft_)'); t=sub(t,'    for (int i = 0; i < W->nprop; i++) {','    if (!inside_ && !wet) farthings();\n    for (int i = 0; i < W->nprop; i++) {')
t=sub(t,'e_begin(); lit_ = -1; if (wet)','e_begin(); lit_ = -1; e_gloss(.34f); suns(nk); if (wet)')
t=sub(t,'e_ground(corners(gm), index_(gm) + l->at, l->n,','e_ground(gmesh, l->at, l->n,'); t=sub(t,'F_FLAT | (fog ? 0 : F_FOG)','F_FLAT | (fog ? 0 : F_FOG | F_CATCH)')
t=sub(t,'e_ground(corners(wm_), index_(wm_) + l->at, l->n,','e_ground(wmesh, l->at, l->n,'); t=sub(t,'F_FLAT | F_TWO | F_FOG | (crs == 7 ? F_BRIGHT : F_NOZ)','F_FLAT | F_TWO | F_FOG | F_WAVE | (crs == 7 ? F_BRIGHT : F_NOZ)')
t=sub(t,'int t = MIN(g.tm, 12); V3 p','float t = MIN(g.tm - 1 + al_, 12); V3 p'); t=sub(t,'e_actor(&fish_, mtx[X_gold], &w, 11, 31, F_BRIGHT);','e_actor(&fish_, mtx[X_gold], &w, 11, 31, F_BRIGHT | F_CAST);')
t=sub(t,'if (r * 90 < z && z > U(40)) continue;','if (r * 200 < z && z > U(60)) continue;')
t=sub(t,'z < U(70)) for (int j = 0; j < 5; j++)','z < U(110)) for (int j = 0; j < 5; j++)'); t=sub(t,'z < U(80)) for','z < U(130)) for')
t=sub(t,'V3 p = v3(b->x, b->y, b->z);\n','V3 p = v3(b->x - b->vx * (1 - al_), b->y - b->vy * (1 - al_), b->z - b->vz * (1 - al_));\n')
o.append(t)
o.append(open('/tmp/claude-0/s/341932493820/scratchpad/p3_c.c').read())
open('/home/user/Gb/shaggycat-phone/3d/source/main.c','w').write('\n'.join(o)+'\n')
open('/home/user/Gb/shaggycat-phone/3d/source/rules.c','w').write('#include "../../../shaggycat-ds/3d/source/g3.c"\n')
