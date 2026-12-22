// Pause menu: map, field log, upgrades and guide, drawn once into a page of the bitmap. Included by main.c.
enum { C_WHITE, C_GOLD, C_CYAN, C_DIM, C_DARK };
static u8 *const M = screenbuf;
static void m_rect(int x, int y, int w, int h, int c) { for (int j = y; j < y + h; j++) if (j >= 0 && j < 160) memset(M + j * 240 + x, c, w); }
static void m_frame(int x, int y, int w, int h, int fill, int edge) { m_rect(x, y, w, h, edge); m_rect(x + 1, y + 1, w - 2, h - 2, fill); }
static void m_text(int f, int x, int y, const char *s, int col) {
    for (; *s; s++) {
        const u8 *g;
        int a = glyph(f, *s, &g), hh = f ? 17 : 12;
        for (int j = 0; j < hh; j++) for (int i = 0; i < hh; i++) { int v = g[j * 256 + i], q = x + i; if (v && q >= 0 && q < 240 && y + j >= 0 && y + j < 160) M[(y + j) * 240 + q] = 4 + col * 3 + v - 1; }
        x += a;
    }
}
static void m_img(const u8 *s, int w, int x, int y) { for (int j = 0; j < w; j++) for (int i = 0; i < w; i++) { int c = s[j * w + i]; if (c && x + i >= 0 && x + i < 240 && y + j >= 0 && y + j < 160) M[(y + j) * 240 + x + i] = c; } }
enum { I_SHARD = 6, I_SHIP, I_HERO, I_PYLON, I_TEMPLE, I_GATE, I_CRYSTAL, I_HEART };
static void m_icon(int i, int x, int y) { m_img(menuicons_bin + 192 + i * 576, 24, x, y); }
static void m_dot(int x, int y, int c) { m_rect(clamp(x - 2, 0, 235), y - 2, 5, 5, 19); m_rect(clamp(x - 1, 0, 237), y - 1, 3, 3, c); }
enum { PG_MAP, PG_LOG, PG_SHIP, PG_GUIDE };

static void menu_pal(void) {
    static const u16 base[5] = { RGB5(31, 31, 31), RGB5(31, 25, 10), RGB5(14, 28, 31), RGB5(18, 20, 27), RGB5(2, 3, 9) }, bg = RGB5(4, 5, 13);
    palfor = -1;
    memset(pal, 0, 512);
    for (int c = 0; c < 5; c++) for (int v = 1; v < 4; v++) {
        int r = 0;
        for (int k = 0; k < 15; k += 5) r |= (((base[c] >> k & 31) * v + (bg >> k & 31) * (3 - v)) / 3) << k;
        pal[4 + c * 3 + v - 1] = r;
    }
    pal[19] = RGB5(1, 1, 4); pal[20] = RGB5(3, 4, 11); pal[21] = bg; pal[22] = RGB5(5, 7, 17); pal[23] = RGB5(8, 12, 25); pal[24] = RGB5(12, 18, 31); pal[25] = RGB5(5, 20, 17); pal[26] = RGB5(31, 10, 12);
    memcpy(pal + 48, menuicons_bin, 192);
}
static const u8 *menu_portrait(int p, int slot) { return portraits_bin + (p * 7 + slot) * (256 + 5184); }

static void page_map(int sel, int cy) {
    char b[48];
    if (state == ST_SPACE) {
        for (int i = 0; i < 7; i++) {
            int y = 24 + i * 17;
            if (i == sel) m_frame(4, y, 128, 17, 23, 24);
            m_icon(i < 6 ? i : I_GATE, 6, y - 3);
            m_text(0, 34, y + 3, NAME[i], i == sel ? C_WHITE : C_DIM);
            if (i < 6 && sv.shards >> i & 1) m_text(0, 104, y + 3, "DONE", C_GOLD);
        }
        m_frame(138, 24, 98, 118, 20, 23);
        m_text(0, 144, 28, NAME[sel], C_GOLD);
        if (sel < 6) {
            const char *const L[4] = { "Pylons", "Crystals", "Logged", "Shard" };
            for (int i = 0; i < 4; i++) {
                if (i == 0) fmt(b, "%d/3", bits(sv.pylons[sel])); else if (i == 1) fmt(b, "%d/20", bits(sv.crystals[sel])); else if (i == 2) fmt(b, "%d/7", bits(sv.log[sel])); else strcpy(b, sv.shards >> sel & 1 ? "Found" : "---");
                m_text(0, 144, 46 + i * 14, L[i], C_DIM); m_text(0, 230 - textw(0, b), 46 + i * 14, b, C_WHITE);
            }
            if ((sel == 2 && !has(UP_COLD)) || (sel == 4 && !has(UP_HEAT))) m_text(0, 144, 104, sel == 2 ? "Very cold!" : "Very hot!", C_GOLD);
        } else { fmt(b, "%d of 6 shards", bits(sv.shards)); m_text(0, 144, 46, b, C_WHITE); m_text(0, 144, 60, sv.shards == 63 ? "It is awake!" : "Asleep", C_DIM); }
        m_text(0, 144, 126, "A  Fly there", C_CYAN);
        return;
    }
    // the whole planet, unrolled
    const u16 *m = MAPS[pl] + 1024 * 1024 + 512 * 512;
    memcpy(pal + 28, PL[pl]->day + 28, 32); memcpy(pal + 160, PL[pl]->day + 160, 192);
    m_frame(3, 21, 122, 122, 0, 24);
    for (int y = 0; y < 120; y++) for (int x = 0; x < 120; x++) { int c = m[(y * 32 / 15) << 8 | x * 32 / 15] & 255; M[(y + 22) * 240 + 4 + x] = c >= 160 || (c >= 28 && c < 44) ? c : 4 + 2; }
#define MX(a) (4 + (int)((a) * 120 >> 16))
#define MY(a) (22 + (int)((a) * 120 >> 16))
    const Planet *p = PL[pl];
    for (int k = 0; k < 20; k++) if (!(sv.crystals[pl] >> k & 1) && has(UP_SCAN)) m_dot(MX(p->crystal[k][0]), MY(p->crystal[k][1]), 12);
    for (int k = 0; k < 3; k++) { if (sv.pylons[pl] >> k & 1) m_dot(MX(p->poi[2 + k][0]), MY(p->poi[2 + k][1]), 25); else m_icon(I_PYLON, MX(p->poi[2 + k][0]) - 12, MY(p->poi[2 + k][1]) - 12); }
    m_icon(I_TEMPLE, MX(p->poi[1][0]) - 12, MY(p->poi[1][1]) - 12);
    if (state == ST_GROUND) m_icon(I_SHIP, MX(ship.x >> 16) - 12, MY(ship.y >> 16) - 12);
    u32 hx = state == ST_GROUND ? hero.x : ship.x, hy = state == ST_GROUND ? hero.y : ship.y;
    int dir = state == ST_GROUND ? hero.cyaw : ship.yaw, ax = MX(hx >> 16), ay = MY(hy >> 16);
    for (int i = 9; i > 0; i--) m_dot(ax + (SIN(dir) * i >> 14), ay - (COS(dir) * i >> 14), 9);
    m_dot(ax, ay, 26);
    m_text(1, 132, 22, NAME[pl], C_WHITE);
    m_text(0, 132, 40, TAG[pl], C_CYAN);
    static const u8 IC[4] = { I_PYLON, I_SHARD, I_CRYSTAL, I_HERO };
    const char *const L[4] = { "Pylons", "Shard", "Crystals", "Logged" };
    for (int i = 0; i < 4; i++) {
        int y = 56 + i * 21;
        if (i == 0) fmt(b, "%d/3", bits(sv.pylons[pl])); else if (i == 1) strcpy(b, sv.shards >> pl & 1 ? "Found" : "---"); else if (i == 2) fmt(b, "%d/20", bits(sv.crystals[pl])); else fmt(b, "%d/7", bits(sv.log[pl]));
        m_icon(IC[i], 130, y - 5); m_text(0, 158, y + 2, L[i], C_DIM); m_text(0, 232 - textw(0, b), y + 2, b, C_WHITE);
    }
    (void)cy;
}
static void page_log(int p, int sel) {
    char b[32];
    fmt(b, "< %s >", NAME[p]);
    m_text(0, 6, 23, b, C_GOLD);
    fmt(b, "%d/7", bits(sv.log[p]));
    m_text(0, 118 - textw(0, b), 23, b, C_DIM);
    for (int i = 0; i < 7; i++) {
        bool k = sv.log[p] >> i & 1;
        if (i == sel) m_frame(4, 37 + i * 15, 118, 15, 23, 24);
        m_text(0, 9, 39 + i * 15, k ? LOGTXT[p][i][0] : "? ? ?", k ? C_WHITE : C_DIM);
    }
    bool k = sv.log[p] >> sel & 1;
    m_frame(128, 23, 108, 78, 20, 24);
    const u8 *q = menu_portrait(p, sel);
    memcpy(pal + 128, q, 256);
    if (!k) for (int i = 128; i < 256; i++) pal[i] = RGB5(1, 1, 5);
    m_img(q + 256, 72, 146, 26);
    // the note, wrapped to the panel
    const char *s = k ? LOGTXT[p][sel][1] : "Not found yet. Hold B near it to scan.";
    int y = 104;
    while (*s) {
        char ln[40];
        int n = 0, cut = 0;
        while (s[n] && n < 39) { ln[n] = s[n]; ln[n + 1] = 0; if (textw(0, ln) > 108) break; n++; if (!s[n] || s[n] == ' ') cut = n; }
        if (!cut) cut = n;
        memcpy(ln, s, cut); ln[cut] = 0;
        m_text(0, 128, y, ln, C_WHITE);
        s += cut; while (*s == ' ') s++;
        y += 12;
    }
}
static void page_ship(int sel) {
    char b[24];
    for (int i = 0; i < 6; i++) {
        int y = 22 + i * 17;
        bool own = has(i);
        m_frame(4, y, 232, 16, i == sel ? 23 : 20, i == sel ? 24 : 22);
        m_text(0, 10, y + 2, UPINFO[i].name, own ? C_CYAN : C_WHITE);
        if (own) strcpy(b, "INSTALLED"); else fmt(b, "%d", UPINFO[i].cost);
        m_text(0, (own ? 230 : 214) - textw(0, b), y + 2, b, own ? C_CYAN : sv.lumens >= UPINFO[i].cost ? C_GOLD : C_DIM);
        if (!own) m_icon(I_CRYSTAL, 210, y - 5);
    }
    m_text(0, 10, 128, UPINFO[sel].desc, C_DIM);
    fmt(b, "%d lumens", (int)sv.lumens);
    m_text(0, 230 - textw(0, b), 128, b, C_GOLD);
}
static void page_guide(void) {
    int y = 23;
    for (unsigned i = 0; i < sizeof GUIDE / sizeof *GUIDE; i++, y += 13) {
        if (!GUIDE[i][1]) { m_rect(4, y, 232, 12, 23); m_text(0, 9, y, GUIDE[i][0], C_GOLD); continue; }
        m_text(0, 12, y, GUIDE[i][0], C_CYAN); m_text(0, 42, y, GUIDE[i][1], C_WHITE);
    }
}
static void menu(void) {
    static int page, up, lsel;
    int tsel = sp.target, lp = pl < 0 || state == ST_SPACE ? 0 : pl;
    bool redraw = true;
    int shown = 0;
    page = PG_MAP;
    sfx(SND_OPEN);
    save();
    fadelvl = 0;
    for (;;) {
        if (redraw) {
            redraw = false;
            menu_pal();
            for (int y = 0; y < 160; y++) memset(M + y * 240, y % 12 == 0 ? 22 : y & 1 ? 21 : 20, 240);
            m_rect(0, 0, 240, 18, 19);
            static const char *const T[4] = { "MAP", "LOG", "SHIP", "GUIDE" };
            m_text(0, 5, 3, "L", C_CYAN); m_text(0, 229, 3, "R", C_CYAN);
            for (int i = 0; i < 4; i++) { if (i == page) m_frame(17 + i * 52, 1, 50, 16, 23, 24); m_text(0, 17 + i * 52 + (50 - textw(0, T[i])) / 2, 3, T[i], i == page ? C_WHITE : C_DIM); }
            if (page == PG_MAP) page_map(tsel, 0); else if (page == PG_LOG) page_log(lp, lsel); else if (page == PG_SHIP) page_ship(up); else page_guide();
            m_text(0, 6, 146, "START  Back to the game", C_DIM);
            static const char *const SV[3] = { "Saved", "Saving...", "Saved to SD" };
            shown = sd_state();
            m_text(0, 234 - textw(0, SV[shown]), 146, SV[shown], shown == 2 ? C_GOLD : C_DIM);
            DMA3COPY(M, back, DMA32 | DMA_IMMEDIATE | 9600);
            paldirty = true;
            flip();
        } else VBlankIntrWait();
        sd_run();
        if (sd_state() != shown) redraw = true;
        scanKeys();
        u32 d = keysDown();
        int dy = !!(d & KEY_DOWN) - !!(d & KEY_UP), dx = !!(d & KEY_RIGHT) - !!(d & KEY_LEFT);
        if (d & (KEY_START | KEY_SELECT | KEY_B)) { sfx(SND_BACK); return; }
        if (d & (KEY_L | KEY_R)) { page = (page + (d & KEY_R ? 1 : 3)) & 3; sfx(SND_BLIP); redraw = true; }
        if (dy || dx) {
            if (page == PG_MAP && state == ST_SPACE && dy) tsel = (tsel + dy + 7) % 7, redraw = true;
            if (page == PG_LOG) { lsel = (lsel + dy + 7) % 7; lp = (lp + dx + 6) % 6; redraw = true; }
            if (page == PG_SHIP && dy) up = (up + dy + 6) % 6, redraw = true;
            if (redraw) sfx(SND_BLIP);
        }
        if (d & KEY_A) {
            if (page == PG_MAP && state == ST_SPACE) { sp.target = tsel; sp.autop = 1; sfx(SND_OPEN); return; }
            if (page == PG_SHIP && !has(up)) {
                if (sv.lumens >= UPINFO[up].cost) { sv.lumens -= UPINFO[up].cost; sv.upgrades |= 1 << up; sfx(SND_BUY); save(); redraw = true; }
                else sfx(SND_DENY);
            }
        }
    }
}
