// Everything that is not walking about: title, story, star map, flights, menu, ending.
#pragma bank 2
#include "game.h"
#include "../../gba/source/text.h"

#define LCD_PLAIN (LCDCF_OFF | LCDCF_WIN9C00 | LCDCF_WINOFF | LCDCF_BG8800 | LCDCF_BG9800 | LCDCF_OBJ16 | LCDCF_OBJON | LCDCF_BGON)
enum { V_FX = 80, X_CRYS = V_FX, X_SHARD = V_FX + 6, X_FLAME = V_FX + 16, X_SPARK = V_FX + 20, X_CORNER = V_FX + 22, X_UP = V_FX + 24, X_RIGHT = V_FX + 26, X_RING = V_FX + 32 };
static u8 on;

static void spr(u8 x, u8 y, u8 t, u8 a) { OAM_item_t *o; if (on >= 40) return; o = &shadow_OAM[on++]; o->x = x + 8; o->y = y + 16; o->tile = t; o->prop = a; }
static void begin(void) {                          // a clean, dark screen, still switched off
    screen_off();
    LCDC_REG = LCD_PLAIN;
    clear_sprites(0);
    memset(cpal, 0, sizeof cpal);
    cpal[28] = 0x2063; cpal[29] = 0x7f4a; cpal[30] = 0x213f; cpal[31] = 0x7fff;
    pal_load(3, A_OPAL, 8, 1); pal_load(3, A_OPAL + 8, 12, 4);
    SCX_REG = SCY_REG = 0; WY_REG = 144;
    text_reset(); textpal = 7;
    blank(0, 0, 0, 20, 18);
    vload(3, A_FX, 0x8000 + V_FX * 16, FXN * 16);
}
static void show(void) { fade(4); LCDC_REG |= LCDCF_ON; fade_in(0); }
static void wait_key(void) { do frame(); while (!(down & (J_A | J_B | J_START))); sfx(S_BLIP); }
void log_text(u8 w, u8 i) BANKED { strcpy(buf, LOGTXT[w][i][0]); strcpy(buf + strlen(buf) + 1, LOGTXT[w][i][1]); }

// ------------------------------------------------------------------ title
void title(void) BANKED {
    u8 has, sel, sure = 0;
    fade_out(0);
    begin();
    has = load_game(); sel = !has;
    picture(P_TITLE, 0, 0, 0, 0);
    text(0, 1, 15, has ? "  CONTINUE " : "           ");
    text(0, 1, 16, "  NEW GAME ");
    clear_sprites(0);
    music(MUS_TITLE);
    show();
    while (1) {
        frame();
        on = 0;
        spr(9 + ((tick >> 4) & 1), 120 + (sel << 3), X_RIGHT, 5);
        clear_sprites(on);
        if (has && (down & (J_UP | J_DOWN))) { sel ^= 1; sfx(S_BLIP); if (sure) { sure = 0; text(0, 1, 16, "  NEW GAME "); } }
        if (down & (J_A | J_START)) {
            if (has && sel && !sure) { sure = 1; text(0, 1, 16, "  ERASE IT?"); sfx(S_DENY); continue; }
            break;
        }
    }
    sfx(S_OK);
    if (sel) memset(&sv, 0, sizeof sv);
    fade_out(0);
}

// ------------------------------------------------------------------ the story so far
static void pages(const char *const *s, u8 n) {
    u8 i;
    while (n--) {
        blank(0, 0, 13, 20, 5);
        for (i = 0; i < 3; i++, s++) if (**s) text(0, 1, 14 + i, *s);
        wait_key();
    }
}
static const char *const STORY[] = { "The Star Gate has", "fallen silent. Its", "shards are lost.", "Six tiny worlds.", "Each hides a ruin", "sealed by pylons.", "You are a Drifter,", "scout and scholar,", "far from home.",
    "Scan life, wake the", "pylons, find six", "shards. Good luck!" };
static const char *const FIN[] = { "The Gate is alight", "once more. Its road", "of stars is open.", "Six worlds sing", "together again, and", "all thanks to you.", "    STARDRIFTER", "", "Thanks for playing!" };
void intro(void) BANKED {
    begin();
    picture(P_ARRIVE + 8, 0, 0, 0, 0);
    music(MUS_SPACE);
    show();
    pages(STORY, 4);
    fade_out(1);
}
void ending(void) BANKED {
    begin();
    picture(P_ARRIVE + 7, 0, 0, 0, 0);
    music(MUS_TITLE);
    fade(8); LCDC_REG |= LCDCF_ON; sfx(S_SHARD);
    fade_in(1);
    pages(FIN, 3);
    sv.ended = 1; sv.where = 0; save_game();
    fade_out(1);
}

// ------------------------------------------------------------------ star map
static const u8 SX[7] = { 12, 3, 0, 8, 6, 16, 16 }, SY[7] = { 8, 9, 3, 0, 5, 5, 0 };
static void sky(u16 map, u8 base) {                // scattered stars; base is the first of four star tiles
    static u8 l[32]; u8 x, y, r;
    for (y = 0; y < 32; y++) {
        for (x = 0; x < 32; x++) { r = rnd(); l[x] = r < 26 ? base + 1 + r % 3 : base; }
        set_tiles(0, y, 32, 1, (u8 *)map, l);
    }
}
static void star_tiles(u16 to, u8 dark) {           // empty, bright star, two faint ones; dark is the colour of the sky, 0 or 3
    static const u8 AT[4] = { 0, 4, 9, 12 }, BITS[4] = { 0, 0x20, 0x04, 0x40 };
    static u8 t[16]; u8 i;
    for (i = 0; i < 4; i++) {
        memset(t, dark ? 0xff : 0, 16);
        t[AT[i]] ^= BITS[i];
        if (dark || i == 1) t[AT[i] ^ 1] ^= dark && i > 1 ? 0 : BITS[i];
        vmemcpy((void *)(to + i * 16), t, 16);
    }
}
static void map_info(u8 k) {
    blank(0, 0, 13, 20, 5);
    text(0, 1, 13, NAME[k]);
    if (k == 6) {
        wrap(0, 1, 14, 18, sv.shards == 63 ? "Six shards! Bring them home." : "It needs all six star shards.");
        text(0, 1, 16, "Shards"); buf[0] = '0' + bitcount(sv.shards); strcpy(buf + 1, "/6"); text(0, 8, 16, buf);
    } else {
        text(0, 1, 14, k == 2 && !HAS(UP_COLD) ? "Too cold for long" : k == 4 && !HAS(UP_HEAT) ? "Too hot for long" : TAG[k]);
        buf[1] = '/'; buf[3] = 0;
        text(0, 1, 15, "Pylons"); buf[0] = '0' + bitcount(sv.pylons[k]); buf[2] = '3'; text(0, 8, 15, buf);
        text(0, 12, 15, "Log"); buf[0] = '0' + bitcount(sv.log[k]); buf[2] = '7'; text(0, 16, 15, buf);
        text(0, 1, 16, sv.shards & BIT[k] ? "Star shard found!" : "Star shard missing");
    }
    text(0, 1, 17, "A  Fly there");
}
u8 star_map(void) BANKED {
    static u8 cur;
    u8 i, x, y, t = 0; u8 r[3];
    begin();
    cur = sv.where;
    vload(3, A_ICONS, 0x9000, 63 * 16);
    pal_load(3, A_IPAL, 0, 7);
    for (i = 0; i < 28; i += 4) cpal[i] = 0x2063;
    star_tiles(0x9000 + 64 * 16, 0);
    sky(0x9800, 64);
    for (i = 0; i < 7; i++) for (y = 0; y < 3; y++) {
        for (x = 0; x < 3; x++) r[x] = t++;
        set_bkg_tiles(SX[i], SY[i] + y, 3, 1, r);
        if (cgb) { r[0] = r[1] = r[2] = i; VBK_REG = 1; set_bkg_tiles(SX[i], SY[i] + y, 3, 1, r); VBK_REG = 0; }
    }
    if (cgb) { VBK_REG = 0; }
    map_info(cur);
    music(MUS_SPACE);
    show();
    while (1) {
        frame();
        on = 0;
        x = SX[cur] << 3; y = SY[cur] << 3; i = (tick >> 4) & 1;
        spr(x - 2 - i, y - 2 - i, X_CORNER, 5); spr(x + 18 + i, y - 2 - i, X_CORNER, 5 | S_FLIPX);
        spr(x - 2 - i, y + 10 + i, X_CORNER, 5 | S_FLIPY); spr(x + 18 + i, y + 10 + i, X_CORNER, 5 | S_FLIPX | S_FLIPY);
        for (i = 0; i < 6; i++) if (sv.shards & BIT[i]) spr((SX[i] << 3) + 18, (SY[i] << 3) - 2, X_SPARK, 5);
        spr(84, 58, X_SPARK, 5); spr(84, 58, X_RING, 5);
        clear_sprites(on);
        if (down & (J_LEFT | J_RIGHT | J_UP | J_DOWN)) {
            s8 dx, dy, a, b; u8 best = 255, d, to = cur;
            for (i = 0; i < 7; i++) {
                if (i == cur) continue;
                dx = SX[i] - SX[cur]; dy = SY[i] - SY[cur];
                if (down & J_LEFT) { a = -dx; b = dy; } else if (down & J_RIGHT) { a = dx; b = dy; } else if (down & J_UP) { a = -dy; b = dx; } else { a = dy; b = dx; }
                if (b < 0) b = -b;
                if (a <= 0) continue;
                d = a + (b << 1);
                if (d < best) { best = d; to = i; }
            }
            if (to != cur) { cur = to; map_info(cur); sfx(S_BLIP); }
        }
        if (down & J_A) break;
    }
    sfx(S_OK);
    fade_out(0);
    return cur;
}

// ------------------------------------------------------------------ flying into the screen
static void body(const Pic *p, u8 idx, u8 flip, u8 *mid) {     // put the planet at one of its sizes into the hidden map
    u8 b[2], k, i, j, r[11], t = flip ? 128 : 0; u16 a, map = flip ? 0x9C00 : 0x9800;
    copy(p->bank, p->addr + 68 + idx * 2, b, 2);
    a = p->addr + (b[0] | (u16)b[1] << 8);
    copy(p->bank, a++, &k, 1);
    vload(p->bank, a + (u16)k * k, flip ? 0x8800 : 0x9000, (u16)(k * k) << 4);
    for (j = 0; j < k; j++) {
        for (i = 0; i < k; i++) r[i] = t++;
        set_tiles(16 - (k >> 1), 16 - (k >> 1) + j, k, 1, (u8 *)map, r);
        if (cgb) { copy(p->bank, a, r, k); VBK_REG = 1; set_tiles(16 - (k >> 1), 16 - (k >> 1) + j, k, 1, (u8 *)map, r); VBK_REG = 0; }
        a += k;
    }
    *mid = ((16 - (k >> 1)) << 3) + (k << 2);
}
typedef struct { u8 d, kind; s8 x, y; } Thing;
void flight(u8 to) BANKED {
    static Thing th[4]; static u8 sd[9], sa[9];
    const Pic *p = &PICS[(P_FLY + (u16)to) * 2 + (cgb ? 0 : 1)];
    u8 i, idx = 0, next, flip = 0, mid, sx = 80, sy = 92, vx, vy, tilt, hit = 0, f, a; u16 t = 0, len = HAS(UP_WARP) ? 720 : 1200; s16 x, y; Thing *o;
    begin();
    pal_load(p->bank, p->addr + 4, 0, 6);
    for (i = 24; i < 28; i++) cpal[i] = i == 27 ? 0 : i == 24 ? 0x7fff : 0x4e52;
    star_tiles(0x9000 + 122 * 16, 3); star_tiles(0x8800 + 122 * 16, 3);
    sky(0x9800, 122); sky(0x9C00, 250);
    if (cgb) { static u8 z[32]; memset(z, 6, 32); VBK_REG = 1; for (i = 0; i < 32; i++) { set_tiles(0, i, 32, 1, (u8 *)0x9800, z); set_tiles(0, i, 32, 1, (u8 *)0x9C00, z); } VBK_REG = 0; }
    vload(3, A_SHIP0, 0x8000, 60 * 16);
    vload(3, A_ROCK, 0x8000 + 60 * 16, 20 * 16);
    body(p, 0, 0, &mid);
    for (i = 0; i < 9; i++) { sd[i] = rnd() & 63; sa[i] = rnd(); }
    for (i = 0; i < 4; i++) th[i].d = 200 + i * 14;
    music(MUS_SPACE);
    sfx(S_BOOST);
    show();
    while (t < len) {
        frame();
        t++; if (keys & J_A) t++;
        // steer
        tilt = 1;
        if ((keys & J_LEFT) && sx > 26) { sx -= 2; tilt = 0; }
        if ((keys & J_RIGHT) && sx < 134) { sx += 2; tilt = 2; }
        if ((keys & J_UP) && sy > 40) sy--;
        if ((keys & J_DOWN) && sy < 122) sy++;
        vx = 80 - ((s8)(sx - 80) >> 2); vy = 62 - ((s8)(sy - 90) >> 2);      // where everything comes from
        SCX_REG = mid - vx; SCY_REG = mid - vy;
        // the planet grows
        next = (u8)(t / (len / 13)); if (next > 12) next = 12;
        if (next != idx) { idx = next; flip ^= 1; body(p, idx, flip, &mid); vsync(); LCDC_REG ^= LCDCF_BG9C00; SCX_REG = mid - vx; SCY_REG = mid - vy; }
        on = 0;
        // ship
        if (!(hit & 4)) {
            u8 c, r2, b = (tilt * 20);
            for (r2 = 0; r2 < 2; r2++) for (c = 0; c < 5; c++, b += 2) spr(sx - 20 + (c << 3), sy - 16 + (r2 << 4), b, 0);
            if (tick & 2) spr(sx - 4, sy + 2, X_FLAME + ((keys & J_A) ? 0 : 2), 5);
        }
        if (hit) hit--;
        // rocks and crystals
        for (i = 0; i < 4; i++) {
            o = &th[i];
            if (o->d > 150) { if (++o->d > 250 && t + 160 < len) { o->d = 0; o->kind = rnd() < 110; o->x = (s8)(rnd() & 127) - 64; o->y = (s8)(rnd() & 63) - 22; if (!(rnd() & 3)) { o->x = (s8)(sx - 80); o->y = (s8)(sy - 62); } } continue; }
            o->d += (keys & J_A) || (tick & 1) ? 1 : 0; if (tick & 1 && (keys & J_A)) o->d++;
            f = o->d < 40 ? 6 + (o->d >> 2) : 16 + ((o->d - 40) << 1);        // perspective, 64 is at the ship
            if (f > 92) { o->d = 180 + (rnd() & 31); continue; }
            x = vx + ((o->x * (s16)f) >> 6); y = vy + ((o->y * (s16)f) >> 6);
            if (x < 12 || x > 148 || y < 14 || y > 136) continue;
            if (f > 58 && f < 74 && !hit) {
                s16 ex = x - sx, ey = y - sy; if (ex < 0) ex = -ex; if (ey < 0) ey = -ey;
                if (ex < 20 && ey < 16) {
                    if (o->kind) { sv.lumens++; sfx(S_CRYSTAL); } else { hit = 60; sfx(S_HURT); sv.lumens = sv.lumens > 3 ? sv.lumens - 3 : 0; }
                    o->d = 180; continue;
                }
            }
            if (o->kind) spr((u8)x - 4, (u8)y - 8, f < 24 ? 60 : X_CRYS + ((tick >> 2) & 3 ? (((tick >> 2) & 3) - 1) << 1 : 0), 4);
            else if (f < 14) spr((u8)x - 4, (u8)y - 8, 60, 7);
            else if (f < 26) spr((u8)x - 4, (u8)y - 8, 62, 7);
            else if (f < 48) { a = 64; spr((u8)x - 8, (u8)y - 8, a, 7); spr((u8)x, (u8)y - 8, a + 2, 7); }
            else { a = 68; spr((u8)x - 12, (u8)y - 16, a, 7); spr((u8)x - 4, (u8)y - 16, a + 2, 7); spr((u8)x + 4, (u8)y - 16, a + 4, 7); spr((u8)x - 12, (u8)y, a + 6, 7); spr((u8)x - 4, (u8)y, a + 8, 7); spr((u8)x + 4, (u8)y, a + 10, 7); }
        }
        // dust rushing past
        for (i = 0; i < 9; i++) {
            sd[i] += 1 + (sd[i] >> 4) + ((keys & J_A) ? 2 : 0);
            if (sd[i] > 110) { sd[i] = 8 + (rnd() & 15); sa[i] = rnd(); }
            x = vx + ((SIN(sa[i]) * (s16)sd[i]) >> 6); y = vy + ((COS(sa[i]) * (s16)sd[i]) >> 6);
            if (x > 0 && x < 156 && y > 0 && y < 140) spr((u8)x - 4, (u8)y - 8, 60, i & 1 ? 0 : 4);
        }
        clear_sprites(on);
    }
    fade_out(1);
}
u8 arrival(u8 to) BANKED {
    begin();
    picture(P_ARRIVE + (to == 6 && sv.shards == 63 ? 7 : to), 0, 0, 0, 0);
    text(0, 1, 14, NAME[to]);
    if (to < 6) { text(0, 1, 15, TAG[to]); text(0, 1, 17, "A Land   B Leave"); }
    else if (sv.shards != 63) wrap(0, 1, 15, 18, "It is silent. Bring all six star shards.");
    else { text(0, 1, 15, "The shards glow..."); }
    fade(8); LCDC_REG |= LCDCF_ON; fade_in(1);
    while (1) {
        frame();
        if (to == 6 && down) { sfx(S_BLIP); fade_out(sv.shards == 63); return sv.shards == 63; }
        if (down & (J_A | J_START)) { sfx(S_LAND); fade_out(1); return 1; }
        if (down & J_B) { sfx(S_BACK); fade_out(0); return 0; }
    }
}

// ------------------------------------------------------------------ menu
static u8 page, logw, logi, upsel;
static void head(const char *s) { text(0, 1, 0, "<"); text(0, 7, 0, s); text(0, 18, 0, ">"); }
static void menu_page(u16 hx, u16 hy) {
    u8 i; const u8 *q;
    begin();
    on = 0;
    if (page == 0) {
        head("MAP");
        picture(P_MINI + world, 4, 2, 0, 0);
        text(0, 1, 15, NAME[world]);
        text(0, 1, 16, "Pylons"); buf[1] = '/'; buf[2] = '3'; buf[3] = 0; buf[0] = '0' + bitcount(sv.pylons[world]); text(0, 8, 16, buf);
        text(0, 1, 17, "Crystals"); number(0, 10, 17, bitcount(sv.crystals[world][0]) + bitcount(sv.crystals[world][1]) + bitcount(sv.crystals[world][2])); text(0, 13, 17, "/20");
        spr(28 + (u8)((hx * 3) >> 5), 8 + (u8)((hy * 3) >> 5), X_UP, 0);
        for (i = 0; i < 5; i++) {
            q = PTS + i * 2;
            if (i > 1 && (sv.pylons[world] & BIT[i - 2])) continue;
            if (i == 1 && (sv.shards & BIT[world])) continue;
            spr(28 + (((u16)(q[0] + 2) & 63) * 3 >> 1), 12 + (((u16)(q[1] + 2) & 63) * 3 >> 1), i ? i == 1 ? X_SHARD + 0 : X_RING : X_SPARK, i > 1 ? 4 : i ? 5 : 6);
        }
    } else if (page == 1) {
        head("LOG");
        text(0, 1, 1, NAME[logw]); buf[0] = '0' + bitcount(sv.log[logw]); buf[1] = '/'; buf[2] = '7'; buf[3] = 0; text(0, 15, 1, buf);
        if (sv.log[logw] & BIT[logi]) {
            picture(P_BIG + logw * 7 + logi, 6, 3, 0, 0);
            log_text(logw, logi);
            text(0, 1, 11, buf);
            wrap(0, 1, 13, 18, buf + strlen(buf) + 1);
        } else {
            text(0, 9, 6, "?");
            text(0, 1, 11, "Not logged yet");
            wrap(0, 1, 13, 18, logi < 3 ? "An animal of this world." : logi < 6 ? "Something that grows here." : "A great landmark.");
        }
        text(0, 1, 17, "Up/Down  A: World");
    } else {
        head("SHIP");
        text(0, 1, 2, "Lumens"); number(0, 8, 2, sv.lumens);
        for (i = 0; i < 6; i++) {
            text(0, 2, 4 + i, UPINFO[i].name);
            if (HAS(i)) text(0, 17, 4 + i, "OK"); else { buf[0] = '0' + UPINFO[i].cost / 10; buf[1] = '0' + UPINFO[i].cost % 10; buf[2] = 0; text(0, 17, 4 + i, buf); }
        }
        text(0, 2, 11, "SAVE AND QUIT");
        if (upsel < 6) wrap(0, 1, 13, 18, UPINFO[upsel].desc); else wrap(0, 1, 13, 18, "Back to the title.");
        text(0, 1, 17, upsel < 6 ? "A  Buy" : "A  Quit");
    }
    clear_sprites(on);
}
void menu(u16 hx, u16 hy) BANKED {
    u8 redraw = 0;
    logw = world;
    menu_page(hx, hy);
    show();
    while (1) {
        frame();
        if (page == 0) shadow_OAM[0].prop = (tick & 16) ? 0 : 5;
        if (page == 2) { on = 0; spr(4 + ((tick >> 4) & 1), 28 + ((upsel < 6 ? upsel : 7) << 3), X_RIGHT, 5); clear_sprites(on); }
        if (down & (J_START | J_B)) { sfx(S_BACK); break; }
        if (down & J_RIGHT) { page = page == 2 ? 0 : page + 1; redraw = 1; }
        if (down & J_LEFT) { page = page ? page - 1 : 2; redraw = 1; }
        if (page == 1) {
            if (down & J_DOWN) { logi = logi == 6 ? 0 : logi + 1; redraw = 1; }
            if (down & J_UP) { logi = logi ? logi - 1 : 6; redraw = 1; }
            if (down & J_A) { logw = logw == 5 ? 0 : logw + 1; redraw = 1; }
        }
        if (page == 2) {
            if (down & J_DOWN) { upsel = upsel == 6 ? 0 : upsel + 1; redraw = 1; }
            if (down & J_UP) { upsel = upsel ? upsel - 1 : 6; redraw = 1; }
            if (down & J_A) {
                if (upsel == 6) { save_game(); sfx(S_OK); fade_out(0); keys = 255; return; }
                if (HAS(upsel) || sv.lumens < UPINFO[upsel].cost) sfx(S_DENY);
                else { sv.lumens -= UPINFO[upsel].cost; sv.upgrades |= BIT[upsel]; sfx(S_FOUND); save_game(); redraw = 2; }
            }
        }
        if (redraw) { if (redraw == 1) sfx(S_BLIP); menu_page(hx, hy); fade(0); LCDC_REG |= LCDCF_ON; redraw = 0; }
    }
    fade_out(0);
}
