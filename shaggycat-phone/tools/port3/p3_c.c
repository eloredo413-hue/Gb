// ------------------------------------------------------------------ what lies over the picture
static float signy; static int signm = -1;
static void signcard(void) {      // what a sign, a box or a door says: a card that slides in from above
    int m = g.msgt && g.act != A_WIN && g.act != A_DEAD && g.act != A_ENTER ? g.msg : -1; if (m > 0) signm = m; float to = m > 0 ? 1 : 0; signy += (to - signy) * (1 - powf(.80f, e_rate)); if (signy < .02f || signm < 0) return; m = signm; char b[80], c[80] = ""; const char *s = b; u32 col = 0x283880; b[0] = 0;
    if (m < 40) s = SIGNS[m - 1]; else if (m == 101) s = "PAW: DIVE DOWN\nJUMP: UP AND OUT\nBLUE: SINK"; else if (m == 102) s = "HOME! WALK IN."; else if (m == 103) s = "OUT INTO THE YARD."; else if (m == 104) s = "YOUR BASKET. A LITTLE REST HEALS ALL YOUR HEARTS."; else if (m == 100) s = "DING! THE CLOCK IS RUNNING. FIND THE GOLDEN FISH!", col = 0xc82030;
    else { int k = m % 10, n = 0; if (m < 50) { for (int j = 0; j < 8; j++) n += goldbits[k] >> j & 1; snprintf(c, sizeof c, "%s", COURSE[k].name); snprintf(b, sizeof b, "GOLDEN FISH: %d OF %d. JUMP INTO THE BOX!", n, COURSE[k].ngold); } else snprintf(b, sizeof b, "THIS BOX OPENS WITH %d GOLDEN FISH. YOU HAVE %d.", need[k], golds_), col = 0xc82030; }
    float z = 9.5f, w = MIN(ui_w - 110, 216), h = lines(w, s, z) * z * 1.64f + 12 + (*c ? 17 : 0), x = ui_w / 2, y = 30 - (1 - signy) * (h + 40); hud_plate(x - w / 2 - 9, y + 2, w + 18, h, 9, 0x101838, 90); hud_plate(x - w / 2 - 9, y, w + 18, h, 9, 0xe08828, 255); hud_plate(x - w / 2 - 7, y + 2, w + 14, h - 4, 7.5f, 0xfff6dc, 255); if (*c) hud_ink(x, y + 7, c, 11.5f, 0xb85010, MID), y += 17; wrapped(x, y + 7.5f, w, s, z, col, 1);
}
static int counters(int pads) {      // 1: the pause button was touched, 2: the map
    char b[40]; float l = ui_l, r = ui_r, m = ui_w / 2, nar = ui_w < 300, z = nar ? 8 : 10; hud_icon(0, l + 10, 12, nar ? 16 : 19, 0); sprintf(b, "X%02d", g.fish); float x = hud_text(l + 20, 12 - z / 2, b, z, 0xffffff, LEFT) + (nar ? 9 : 13); hud_icon(5, x, 12, nar ? 15 : 18, 0); sprintf(b, "X%d", lives); hud_text(x + 10, 12 - z / 2, b, z, 0xffffff, LEFT);
    float hs = nar ? 11 : 16; for (int i = 0; i < 5; i++) hud_icon(i < g.hp ? 6 : 7, m + (i - 2) * hs, 12, (nar ? 11 : 15.5f) + (g.hp == 1 && !i ? sinq(frameno * 700) / 2048.f : 0), 0);
    sprintf(b, "X%02d", golds_); hud_text(r - (pads ? 50 : 3), 12 - z / 2, b, z, 0xffffff, RIGHT_); hud_icon(1, r - (pads ? 50 : 3) - hud_width(b, z) - 10, 12, nar ? 15 : 18, 0);
    if (g.timer) { int s = (g.timer + 29) / 30; sprintf(b, "%02d", s); u32 c = g.timer < 300 && frameno & 16 ? 0xff5050 : 0xffffff; hud_icon(8, m - 11, 31, 18, 0); hud_text(m + 1, 25, b, 12, c, LEFT); } if (g.nblue && g.blue && g.blue < g.nblue) { sprintf(b, "BLUE %d/%d", g.blue, g.nblue); hud_text(l + 2, 26, b, 9, 0x90d0ff, LEFT); }
    if (crs == 7 && g.khp && g.kst) for (int i = 0; i < 5; i++) hud_icon(i < g.khp ? 6 : 7, m + (i - 2) * 19, 180, 17, 0);
    if (!pads) return 0; int hot = 0; for (int i = 0; i < 2; i++) { float X = r - 11.5f - i * 24, y = 13; hud_plate(X - 10.5f, y - 10.5f, 21, 21, 10.5f, 0x203878, 150); hud_sign(i ? 9 : 4, X, y, 8, 0xffffff, 235); if (tapped && fabsf(tapx - X) < 12 && tapy < 27) hot = i + 1; } return hot;
}
// ------------------------------------------------------------------ pause: the map, what there is to find, what he can do
static int tab;
static void mapcard(float x, float y, float w) {
    float h = w / 2, q = w / 1024; hud_pic(tmap, x, y, w, h, 255);
    #define MX(p) (x + (mq((p) - COURSE[crs].ox, COURSE[crs].k) / 4096.f) * q)
    #define MY(p) (y + (mq((p) - COURSE[crs].oz, COURSE[crs].k) / 4096.f) * q)
    if (!crs) for (int i = 0; i < nob; i++) if (ob[i].t == O_PORTAL) { int ok = golds_ >= need[ob[i].a]; float X = MX(ob[i].x), Y = MY(ob[i].z); hud_icon(ok ? 1 : 9, X, Y, 13, 0); }
    float X = CLAMP(MX(g.x), x + 5, x + w - 5), Y = CLAMP(MY(g.z), y + 5, y + h - 5), a = -g.face * 6.2831853f / 32768 + 3.14159f, p = 1 + sinq(frameno * 400) / 40000.f; hud_icon(5, X, Y, 17 * p, 0); (void)a;
}
static void inkfit(float x, float y, const char *s, float z, float w, u32 c) { float k = hud_width(s, z); if (k > w) { float q = z * w / k; y += (z - q) / 2; z = q; } hud_ink(x, y, s, z, c, LEFT); }
static void page(float x, float y, float w, float h) {
    char b[60]; if (tab == 0) { float mw = MIN(w - 6, (h - 26) * 2); hud_ink(x + w / 2, y + 7, COURSE[crs].name, 11, 0xb85010, MID); mapcard(x + (w - mw) / 2, y + 21 + (h - 26 - mw / 2) / 2, mw); return; }
    if (tab == 2) { static const char *const T[9][2] = { { "RUN, JUMP 3 TIMES", "EACH ONE IS HIGHER" }, { "BLUE, THEN JUMP", "A HIGH BACKFLIP" }, { "RUN, BLUE + JUMP", "A LONG JUMP" }, { "TURN BACK, JUMP", "A SIDE FLIP" }, { "RUN, PAW", "A DIVE" }, { "IN THE AIR: BLUE", "LANDS WITH A BANG" }, { "AT A WALL: JUMP", "A WALL JUMP" }, { "IN WATER", "PAW: DIVE   JUMP: UP" }, { "ON ICE OR SLIDES", "STEER WITH THE STICK" } }; float z = 8, st = (h - 12) / 9; for (int i = 0; i < 9; i++) { float a = hud_width(T[i][0], z), b = hud_width(T[i][1], z); if (a > w * .43f - 8) z *= (w * .43f - 8) / a; b = hud_width(T[i][1], z); if (b > w * .57f - 14) z *= (w * .57f - 14) / b; } for (int i = 0; i < 9; i++) inkfit(x + 8, y + 8 + i * st, T[i][0], z, w * .43f - 8, 0xb85010), inkfit(x + 8 + w * .43f, y + 8 + i * st, T[i][1], z, w * .57f - 16, 0x283880); return; }
    if (!crs || crs == 8) { sprintf(b, "%d GOLDEN FISH FOUND", golds_); hud_ink(x + w / 2, y + 7, b, 10.5f, 0xb85010, MID); float st = (h - 26) / 7; for (int i = 1; i < 8; i++) { int k = 0, ok = golds_ >= need[i]; for (int j = 0; j < 8; j++) k += goldbits[i] >> j & 1; float Y = y + 24 + (i - 1) * st; hud_icon(!ok ? 9 : k ? 1 : 10, x + 14, Y + 4, 13, 0); if (ok) { hud_ink(x + 24, Y, COURSE[i].name, 8.5f, 0x283880, LEFT); sprintf(b, "%d/%d", k, COURSE[i].ngold); hud_ink(x + w - 9, Y, b, 8.5f, k == COURSE[i].ngold ? 0xc88000 : 0x283880, RIGHT_); } else { sprintf(b, "NEEDS %d GOLDEN FISH", need[i]); hud_ink(x + 24, Y, b, 8.5f, 0x9890a0, LEFT); } } return; }
    int n = COURSE[crs].ngold; hud_ink(x + w / 2, y + 7, COURSE[crs].name, 11, 0xb85010, MID); float st = MIN((h - 28) / n, 18), z = w < 190 ? 6.6f : 8.2f; for (int i = 0; i < n; i++) { int got = goldbits[crs] >> i & 1; hud_icon(got ? 1 : 10, x + 15, y + 31 + i * st, 14, 0); inkfit(x + 26, y + 31 - z / 2 + i * st, COURSE[crs].gold[i], z, w - 34, got ? 0xc07800 : 0x283880); }
}
static void drawworld(int run);
static int pausemenu(int first) {
    int k = 0, n = crs ? 3 : 2, in = 0, ctrl = ui_ctrl; sfx(S_COUNT); snd_volume(300); ui_ctrl = 0; tab = first; const char *O[3] = { "PLAY ON", crs ? "START AGAIN" : "SAVE AND STOP", crs == 8 ? "OUTSIDE" : "GO HOME" }; static const char *const TB[3] = { "MAP", "LIST", "MOVES" }; int al = al_ > 0; (void)al;
    for (int go = 0; !go;) {
        e_input(); beat_(); al_ = 1; stepd = 0; if (down & KEY_DOWN) k = (k + 1) % n, sfx(S_COUNT); if (down & KEY_UP) k = (k + n - 1) % n, sfx(S_COUNT); if (down & (KEY_RIGHT | KEY_SELECT)) tab = (tab + 1) % 3, sfx(S_COUNT); if (down & KEY_LEFT) tab = (tab + 2) % 3, sfx(S_COUNT); if (down & (KEY_START | KEY_B | DK_BACK)) k = 0, go = 1; if (down & KEY_A) go = 1; if (in < 8) in++;
        hud_begin(); drawworld(0); float dy = (8 - in) * (8 - in) * 1.2f, l = ui_l + 5, r = ui_r - 5, lw = CLAMP((r - l) * .33f, 78, 116), px = l + lw + 9, pw = r - px; hud_plate(0, 0, ui_w, 192, 1, 0x101838, 13 * in); hud_word(l + lw / 2, 20 - dy, "PAUSE", lw < 90 ? 17 : 23, 0xffd848, frameno);
        for (int i = 0; i < n; i++) if (hud_button(l, 56 + i * 36 + dy, lw, 29, O[i], lw < 100 ? 8.5f : 11, i == k, 0x3c68c8)) k = i, go = 1;
        float tw = (pw - 8) / 3; for (int i = 0; i < 3; i++) if (hud_button(px + i * (tw + 4), 7 - dy, tw, 21, TB[i], 10, i == tab, 0x586890)) tab = i, sfx(S_COUNT);
        hud_plate(px, 34 + dy, pw, 151, 9, 0xe08828, 255); hud_plate(px + 2, 36 + dy, pw - 4, 147, 7.5f, 0xfff6dc, 255); page(px + 2, 36 + dy, pw - 4, 147); picture();
    }
    ui_ctrl = ctrl; snd_volume(1024); sfx(S_POWER); fresh_(); return k;
}
// ------------------------------------------------------------------ playing
static int from_;
static void out_(int bx, int by, int bz, int r, int only) {      // he comes out of a box or a door on the side with the most room for the camera, and looks at whoever plays
    static const s8 D[4][2] = { { 0, 1 }, { 1, 0 }, { -1, 0 }, { 0, -1 } }; int best = 0, k_ = -1; for (int m = 1; m < 7 && k_ < 0; m += 5) for (int n = 0; n < 5; n++) { int k = n < 4 ? n : k_; if (k < 0 || (n < 4 && only && n)) continue; int x = bx + D[k][0] * r, z = bz + D[k][1] * r, f = floor_at(x, by + U(1), z, 0); if (ABS(f - by) >= U(m)) continue; place(x, f, z, at2(-D[k][0] * 4096, -D[k][1] * 4096) & 32767); if (n < 4 && g.dist > best + U(.4)) best = g.dist, k_ = k; if (n == 4) g.face = (g.face + 16384) & 32767, g.inv = 0, catyaw = 0; }
}
static void back(void) { if (!from_) return; for (int i = 0; i < nob; i++) if (from_ == 8 ? ob[i].t == O_DOOR : ob[i].t == O_PORTAL && ob[i].a == from_) { out_(ob[i].x, ob[i].y, ob[i].z, from_ == 8 ? U(1.9) : U(2.6), from_ == 8); break; } from_ = 0; }
static void hook(int c, int *res, int *dead) {      // for tests
    if (c == 7) { const char *e = getenv("EYE"); if (e) fly_ = 1, sscanf(e, "%f,%f,%f,%f,%f", fc_, fc_ + 1, fc_ + 2, fc_ + 3, fc_ + 4); return; } if (c == 6) { fly_ = 0; return; }
    if (c >= 10000) { int x = U(c / 100 % 100 - 50), z = U(c % 100 - 50), y = (c / 10000 - 1) * U(4); y = floor_at(x, y > 0 ? y : U(60), z, 0); if (y > -(1 << 25)) { place(x, y, z, 16384); g.inv = 200; g.hp = 5; } }
    else if (c > 999) { int i = c - 1000; if (i < 200 && i < nob) { place(ob[i].x, ob[i].y, ob[i].z + U(1.5), 16384); g.ground = 0; g.act = A_AIR; } } else if (c == 94) g.hp = 0, g.act = A_DEAD, g.tm = 0; else if (c == 93) lives = 0; else if (c == 95) g.khp = 0, g.kst = 6, g.ktm = 0; else if (c == 96) memset(goldbits, 63, 7), golds_ = count_();
    else if (c == 91) { for (int i = 0; i < nob; i++) if (ob[i].t == O_KING) place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); } else if (c == 92) { for (int i = 0; i < nob; i++) if (ob[i].t == O_BIG) { ob[i].hp = 0, ob[i].st = 8, ob[i].tm = -20; place(ob[i].x, ob[i].y, ob[i].z + U(5), 16384); } } else if (c == 97) g.mega = 360; else if (c == 66) tod = 3700; else if (c == 67) tod = 0; else if (c == 68) tod = 3240; else if (c == 69) place(-U(14.6), U(44.2), -U(104), 8192);
    else if (c == 78) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_GOLD && n++ == k) { ob[i].on = 1; place(ob[i].x, ob[i].y - U(.6), ob[i].z, 16384); k++; break; } } else if (c == 77) { static int k; for (int i = 0, n = 0; i < nob; i++) if (ob[i].t == O_BOX && n++ == k) { int f = floor_at(ob[i].x, ob[i].y, ob[i].z + U(2), 0); place(ob[i].x, f, ob[i].z + U(2.2), 16384); ob[i].on = 2; k++; break; } }
    else if (c >= 80 && c < 89) *res = c - 80, *dead = 1; else if (c >= 100 && c < 200) g.cy = (c - 100) * 328, g.cman = 90; else if (c >= 200 && c < 300) g.face = (c - 200) * 328, g.cy = ((g.face + 16384) & 32767); else if (c >= 300 && c < 330) { for (int i = 0; i < nob; i++) if (ob[i].t == c - 300) { place(ob[i].x, ob[i].y, ob[i].z + U(2.2), 16384); g.inv = 200; break; } }
}
static int play(int n) {                                                      // -> next course, -1: no lives left, -2: stop, -3: the king is beaten
    enter_(n); if (!n) back(); gp = g; memcpy(op, ob, sizeof ob); music(TUNE[n]); int fd = -16, intro = n && n != 8 ? 66 : 0, base = g.cy, won = 0, dead = 0, res = -9, stop = 0, over = 0, wt = 0; float tilt = 0; signy = 0; signm = -1; ui_ctrl = 3; fresh_();
    while (!over) {
        e_input(); kd_ |= down & 0xfff; if (ui_tap) kd_ |= DK_L; int calm = !intro && g.act != A_DEAD && g.act != A_WIN && g.act != A_ENTER && !dead; ui_ctrl = g.act == A_DEAD || g.act == A_WIN || g.act == A_ENTER || dead ? 0 : 3;
        if (calm && (down & (KEY_START | KEY_SELECT | DK_BACK) || stop)) { int k = pausemenu(stop == 2 || down & KEY_SELECT ? 0 : crs && crs != 8 ? 1 : 0); stop = 0; if (k == 1) res = n ? n : -2; if (k == 2) from_ = n, res = 0; if (k) dead = 1; continue; } stop = 0;
        if (dbg_hook) { int c = dbg_hook; dbg_hook = 0; hook(c, &res, &dead); gp = g; memcpy(op, ob, sizeof ob); }
        if (intro && down & (KEY_A | KEY_B | KEY_R) && intro < 50) intro = 0, g.cy = base; if (intro && tapped && intro < 50) intro = 0, g.cy = base;
        if (!intro && (ui_dx || ui_dy)) { g.cy = (g.cy - (int)(ui_dx * 92)) & 32767; g.cman = 45; g.cbehind = 0; tilt = CLAMP(tilt + ui_dy * 90, -5200, 6200); } else if (g.cman < 2) tilt *= powf(.97f, e_rate);
        int sx = camx, sy = camy; if (!pad_real) camy = (int)tilt; int st = beat_();
        for (int i = 0; i < st && !over; i++) {
            before_(); KD_ = i ? 0 : kd_; keys = held | KD_; if (!i) kd_ = 0; if (intro) { intro--; g.cy = base + intro * intro * 2600 / 4356; KD_ = keys = 0; } int hp = g.hp, act_ = g.act; tod++; if (!intro) step(); else g.tick++, camera(0); if (g.hp < hp) p_buzz(70); if (g.act == A_DEAD && act_ != A_DEAD) p_buzz(200); if (g.act == A_POUNDL && act_ != A_POUNDL) p_buzz(25);
            if (g.shown < 0) { g.shown = 0; music(TUNE[n]); } if (n == 5 && g.timer && !g.timed) g.timed = 1, music(M_SLIDE); if (g.timed && !g.timer && g.act != A_WIN) g.timed = 0, music(TUNE[n]);
            if (g.act == A_WIN && !won) { won = 1; wt = 0; golds_ = count_(); memcpy(sv.bits, goldbits, 8); if (g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); store(); if (n == 7) music(M_CLEAR); } else if (g.act != A_WIN && won) { won = 0; if (n == 7) dead = 1, res = -3; } if (won) wt++;
            if (g.act == A_DEAD && g.tm > 124 && !dead) { dead = 1; if (--lives < 0) res = -1; else res = n; } if (g.act == A_ENTER && g.enter < 64 && g.tm > 18 && !dead) dead = 1, res = g.enter - 1; if (g.act == A_ENTER && g.enter >= 64) fd = -MIN(16, g.tm);
            if (dead) { if (--fd < -16) over = 1; } else if (fd < 0) fd++;
        }
        camx = sx; camy = sy; if (over) break; if (g.enter < 0 && !dead) fade(MAX(-16, g.enter - 2)); else fade(MAX(fd, -16));
        hud_begin(); stop = counters(ui_ctrl == 3); signcard(); if (intro && intro < 64) { char b[40]; hud_word(ui_w / 2, 54, COURSE[n].name, 27, 0xffd848, (66 - intro) * 2); int k = 0; for (int i = 0; i < 8; i++) k += goldbits[n] >> i & 1; sprintf(b, "%d OF %d GOLDEN FISH", k, COURSE[n].ngold); hud_text(ui_w / 2, 90, b, 11, 0xffffff, MID); }
        if (g.act == A_WIN) { hud_word(ui_w / 2, 142, "GOLDEN FISH!", 25, 0xffd848, wt * 2); hud_text(ui_w / 2, 174, COURSE[crs].gold[g.wong], 11, 0xffffff, MID); }
        between(); drawworld(1); real_(); picture();
    }
    ui_ctrl = 0; if (n && res == 0) from_ = n; if (n < 8 && g.fish > sv.best[n]) sv.best[n] = MIN(g.fish, 255); fade(-16); hud_begin(); e_vsync(1); return res;
}
// ------------------------------------------------------------------ title and cards
static int title(void) {
    cheat = 0; enter_(0); place(-U(.7), 0, U(1.5), 3000); int tlogo = e_tex("logo.tx", 0), list = 0, fd = -16, x = 0, out = 0, has = count_() > 0 || sv.seen, sel = 0, wipe = 0, to = 0, k = 0; music(M_TITLE); ui_ctrl = 2; float a = 0; fresh_();
    for (;;) {
        e_input(); beat_(); al_ = 1; stepd = (frameno & 1) == 0; x += e_rate; a += 13 * e_rate; hud_begin(); float mx = ui_w / 2; if (!out && !list && hud_button(mx - 26, 175, 52, 14, "SELECT", 7, 0, 0x586890)) down |= KEY_SELECT;
        { static const u16 CODE[7] = { KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_A, KEY_B, KEY_SELECT }; static int code; int hit = down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT | KEY_A | KEY_B | KEY_SELECT | KEY_START | KEY_L | KEY_R | KEY_X | KEY_Y); if (hit && !out && !list) { code = hit == CODE[code] ? code + 1 : hit == KEY_UP; if (code > 4 && down & KEY_A) down &= ~KEY_A; }      // up down left right A B select; the A of it does not start the game
          if (code == 7) { code = 0; list = 1; k = 0; wipe = 0; sfx(S_POWER); down = 0; tapped = 0; ui_ctrl = 0; } }
        g.tick++; int r = U(5.6); g.dist = r; g.tx = -U(.5); g.ty = U(1.85); g.tz = U(0); g.cy = (sinq((int)a) / 2) & 32767; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.3); g.act = A_STAND; g.spd = 0; g.still = 160; drawworld(1);
        if (down & DK_BACK && !out) { if (list) list = 0, ui_ctrl = 2; else if (wipe) wipe = 0, sel = 0; else p_leave(); }
        if (list) {      // the secret list of places
            hud_plate(0, 0, ui_w, 192, 1, 0x101838, 120); hud_word(mx, 14, "PICK A PLACE", 20, 0xffd848, x); if (!out) { if (down & KEY_RIGHT) k = (k + 1) % 9, sfx(S_COUNT); if (down & KEY_LEFT) k = (k + 8) % 9, sfx(S_COUNT); if (down & KEY_DOWN) k = (k + 3) % 9, sfx(S_COUNT); if (down & KEY_UP) k = (k + 6) % 9, sfx(S_COUNT); if (down & KEY_B) list = 0, ui_ctrl = 2; }
            float w = MIN((ui_r - ui_l - 20) / 3, 116); int go = down & (KEY_A | KEY_START) && !out; for (int i = 0; i < 9; i++) if (hud_button(mx + (i % 3 - 1.5f) * (w + 4) + 2, 52 + i / 3 * 44, w, 36, !i ? "THE YARD" : i == 8 ? "THE HOUSE" : COURSE[i].name, w < 100 ? 7.5f : 9.5f, i == k, 0x3c68c8) && !out && x > 10) k = i, go = 1; if (go) out = 1, to = k, cheat = 1, sfx(S_MEOW);
        } else {
            float lw = MIN(ui_w * .62f, 212), pop = 1 + sinq(frameno * 200) / 220000.f; hud_pic(tlogo, mx - lw / 2 * pop, 1 + lw / 4 * (1 - pop), lw * pop, lw / 2 * pop, 255); int pick = 0;
            if (!out) { if (has) { if (down & (KEY_UP | KEY_DOWN | KEY_LEFT | KEY_RIGHT)) sel ^= 1, sfx(S_COUNT); const char *A[2] = { wipe ? "NO, GO BACK" : "CONTINUE", wipe ? "YES, ERASE IT" : "NEW GAME" }; if (wipe) hud_text(mx, 108, "ERASE THE OLD GAME?", 10, 0xffd848, MID); float bw = MIN(116, ui_w - 180), bx = ui_w < 300 ? mx - 6 : mx; for (int i = 0; i < 2; i++) if (hud_button(bx - bw / 2, 121 + i * 27, bw, 24, A[i], 11, sel == i, 0x3c68c8)) sel = i, pick = 1; } else if (hud_button(mx - 62, 138, 124, 31, "PLAY", 16, 1, 0x3c68c8)) pick = 1; if (down & (KEY_A | KEY_START)) pick = 1; }
            if (pick) { if (has && sel == 1 && !wipe) wipe = 1, sel = 0, sfx(S_COUNT); else if (wipe && sel == 0) wipe = 0, sfx(S_COUNT); else out = 1, sfx(S_MEOW); }
        }
        if (out) fd -= e_rate; else if (fd < 0) fd = MIN(0, fd + e_rate); fade(MAX(-16, fd)); if (fd < -17) break; picture();
    }
    ui_ctrl = 0; if (!list && (!has || wipe)) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } memcpy(goldbits, sv.bits, 8); sv.seen = 1; store(); golds_ = count_(); from_ = 0; return to;
}
#define OK_ (tapped || down & (KEY_A | KEY_START | DK_BACK))
static void scene_(int an, int eye, int i, float side) { beat_(); al_ = 1; stepd = (frameno & 1) == 0; pose_ = an; poseeye = eye; g.tick++; int r = U(5.2); g.tx = g.x; g.ty = g.y + U(1.5); g.tz = g.z; g.cy = (sinq(i * 20) / 3 + 800) & 32767; g.dist = r; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(.7); if (side) g.ex += (int)(mq(cs(g.cy), U(1)) * side), g.ez -= (int)(mq(sn(g.cy), U(1)) * side), g.tx += (int)(mq(cs(g.cy), U(1)) * side), g.tz -= (int)(mq(sn(g.cy), U(1)) * side); g.act = A_STAND; g.spd = 0; drawworld(1); pose_ = -1; }
static void words(const char *a, const char *b, int n, int snd) { music(snd); fresh_(); for (int i = 0; i < n; i += e_rate) { e_input(); hud_begin(); scene_(snd == M_OVER ? 14 : 15, snd == M_OVER ? 3 : 4, i, 0); hud_word(ui_w / 2, 18, a, 28, 0xffd848, i); hud_text(ui_w / 2, 168, b, 11, 0xffffff, MID); fade(i < 16 ? i - 16 : i > n - 17 ? n - 17 - i : 0); picture(); if (i > 60 && i < n - 17 && OK_) i = n - 17; } fade(-16); e_vsync(1); }
static void home_(void) { enter_(0); place(U(0), 0, U(9), 0); g.inv = 0; for (int i = 0; i < nob; i++) if (ob[i].t >= O_MOUSE) ob[i].t = 0; catyaw = 0; }
static void ending(void) {
    sv.crown = 1; store(); home_(); int all = 0, have = count_(); for (int i = 0; i < 8; i++) all += COURSE[i].ngold; all = have >= all; words("YOU DID IT!", "THE FISH ARE HOME AGAIN", 420, M_END); words(all ? "EVERY GOLDEN FISH!" : "GOLDEN FISH", all ? "NOTHING ESCAPES THIS CAT" : "ARE THERE MORE TO FIND?", 360, M_END);
    int t = e_tex("photo.tx", 0); fresh_(); for (int i = 0; i < 1800; i += e_rate) { e_input(); hud_begin(); scene_(13, 1, i, .8f); float w = 112, h = 84, x = ui_r - w - 14, y = 58; hud_plate(x - 5, y - 5, w + 10, h + 24, 3, 0xffffff, 255); hud_pic(t, x, y, w, h, 255); hud_ink(x + w / 2, y + h + 6, "THE REAL SHAGGY", 8, 0x384880, MID); hud_word(ui_w / 2, 16, "THANKS FOR PLAYING", 22, 0xffd848, i); fade(i < 16 ? i - 16 : 0); picture(); if (i > 90 && OK_) break; } fadeout();
}
#ifdef PINK      // for tests: every model from ten sides, backs in pink
static void pinks(void) {
    int from = atoi(getenv("FROM")); for (int k = from; k < NMDL; k++) { need_(k); const Model *o = mdl[k]; if (!o) continue; char b[80]; int an = o->nanim ? o->nanim : 1; Actor a = { 0 }; a.m = o; for (int f = 0; f < 2; f++) {
        e_input(); fade(0); hud_begin(); cam.eye = v3(0, 0, U(20)); cam.yaw = 0; cam.pitch = 0; cam.tanv = FX(.2f); cam.shiftx = cam.shifty = 0; cam.near = 500; cam.far = 60 * ONE; e_begin(); e_fog(0x5078a0, 900 * ONE, 1000 * ONE, 1); e_tint(0xffffff); e_gloss(0); lit_ = -1; e_poly(31, 0, F_FLAT); float r = o->radius / 4096.f, s = 1.75f / r;
        for (int i = 0; i < 10; i++) { lights(256); static const s16 V[10][2] = { { 0, 6 }, { 45, 6 }, { 90, 6 }, { 135, 6 }, { 180, 6 }, { 225, 6 }, { 270, 6 }, { 315, 6 }, { 30, 45 }, { 210, 45 } }; float ya = V[i][0] * .0174533f, p = V[i][1] * .0174533f, S = s; float R[3][3] = { { cosf(ya), sinf(ya) * sinf(p), sinf(ya) * cosf(p) * 1 }, { 0, cosf(p), -sinf(p) * -1 }, { -sinf(ya), cosf(ya) * sinf(p), cosf(ya) * cosf(p) } }; R[1][2] = sinf(p); R[0][1] = -sinf(ya) * -sinf(p); Mtx w; (void)R; m_yaw(&w, v3(0, 0, 0), 0, ONE);
            float cy = cosf(ya), sy = sinf(ya), cp = cosf(p), sp = sinf(p); float C[3][3] = { { cy, sy * sp, -sy * cp }, { 0, cp, sp }, { sy, -cy * sp, cy * cp } }; for (int c = 0; c < 3; c++) for (int d = 0; d < 3; d++) w.m[c * 3 + d] = C[c][d] * S * 4096; float X = (i % 5 - 2) * 2.85f, Y = i < 5 ? 1.95f : -1.95f; float h = r * .55f; w.m[9] = FX(X - C[1][0] * S * h); w.m[10] = FX(Y - C[1][1] * S * h); w.m[11] = FX(-C[1][2] * S * h);
            if (o->nanim) { a.anim = (i + f * 5) % an; a.pos = (i * 700 + f * 1300) % 2500; a.blend = 0; e_actor(&a, mtx[k], &w, 20, 31, F_TWO); e_actor(&a, mtx[k], &w, 20, 31, 0); } else e_model(o, mtx[k], &w, 0, 31, F_TWO), e_model(o, mtx[k], &w, 0, 31, 0); }
        snprintf(b, sizeof b, "%s", MDL[k]); hud_text(4, 4, b, 9, 0xffffff, LEFT); e_end(); e_vsync(1); if (!o->nanim) break; } if (!stay[k]) e_mdlfree(mdl[k]), mdl[k] = 0; }
    exit(0);
}
#endif
#ifdef ICON
static void icon(void) {      // the picture for the app, taken by tools/icon.py
    home_(); float D = getenv("ID") ? atof(getenv("ID")) : 2.6f, Y = getenv("IY") ? atof(getenv("IY")) : 1.5f, E = getenv("IE") ? atof(getenv("IE")) : -.5f; int W_ = getenv("IW") ? atoi(getenv("IW")) : 2600;
    for (int i = 0;; i++) { e_input(); hud_begin(); beat_(); al_ = 1; stepd = 1; pose_ = 13; poseeye = 1; g.tick++; int r = U(D); g.tx = g.x; g.ty = g.y + U(Y); g.tz = g.z; g.cy = W_ & 32767; g.dist = r; g.ex = g.tx + mq(sn(g.cy), r); g.ez = g.tz + mq(cs(g.cy), r); g.ey = g.ty + U(E); g.act = A_STAND; g.spd = 0; drawworld(1); pose_ = -1; fade(0); picture(); }
}
#endif
int game_main(void) {
    e_init(); view_w = CLAMP((int)ui_w, 256, 440); ui_init(); fade(-16); mcat = e_mdl("cat.mdl"); tcat = e_tex("cat.tx", 0); tfx = e_tex("fx.tx", 0); tblue = e_tex("fishb.tx", 0); for (int i = 0; i <= X_mouse; i++) if (i != X_king) need_(i), stay[i] = 1; mark0 = e_texmark();
    
#ifdef PINK
    lights(256); pinks();
#endif
    cat_.m = mcat; bell_.m = mdl[X_bell]; fish_.m = mdl[X_fish]; spr_.m = mdl[X_spring];
    save_init("shaggy3d.sav"); if (!sv_load(&sv, sizeof sv) || sv.magic != MAGIC || sv.sum != sum()) { memset(&sv, 0, sizeof sv); sv.magic = MAGIC; } memcpy(goldbits, sv.bits, 8); snd_init();
#ifdef ICON
    icon();
#endif
    for (;;) { int n = title(); lives = 5; for (;;) { int r = play(n); if (r == -1) { home_(); words("GAME OVER", "SHAGGY NEEDS A NAP", 340, M_OVER); break; } if (r == -2) { store(); break; } if (r == -3) { ending(); break; } n = r; } }
}
