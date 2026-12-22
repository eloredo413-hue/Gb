// Exploring a world: walking, jumping, scanning, animals, pylons and the ruin.
#pragma bank 1
#include "game.h"

enum { V_HERO = 0, V_MOB = 8, V_FX = 80 };
enum { X_CRYS = V_FX, X_SHARD = V_FX + 6, X_SHADOW = V_FX + 14, X_FLAME = V_FX + 16, X_SPARK = V_FX + 20, X_CORNER = V_FX + 22, X_UP = V_FX + 24, X_RIGHT = V_FX + 26, X_DIAG = V_FX + 28, X_RING = V_FX + 32, X_RIPPLE = V_FX + 36 };
enum { P_SHIP, P_TEMPLE, P_PYLON, P_MARK = 5 };
#define HUDT 186
static const u8 PMUS[6] = { MUS_LUSH, MUS_DRY, MUS_COLD, MUS_ODD, MUS_FIRE, MUS_TIDE };
static const u8 NT[6] = W_NT;
static const u8 BARE[6][3] = W_BARE;

u16 px, py, hx, hy;
static u16 cx, cy;                 // position in 1/64 pixel, in pixels, and the camera
s16 z;
static s16 vz;                                  // height in 1/16 pixel
static u8 inv, lv, dir, moving, step, hframe, hloaded, swim, fuel, wasA;
u8 hp, act, near, loops;
static u16 cold;
static u8 actshown, msgt, neard, slotn, palk, light, hold, scanp, pulse, cheer, hudw, hudbar, quit;
static u16 pulx, puly;
static u8 tkind, tid; static u16 tx, ty;           // what can be scanned: 0 nothing, 1 animal, 2 thing
static u8 drawnx, drawny;                          // top left tile of the part of the map that is in video memory
static u8 bt[24], ba[24], on;
static u8 shipcells[9];
typedef struct { u8 on, sp, id, dir, stun, t, lv, hop; u16 x, y; s8 vx, vy; } Mob;
Mob mob[5];
static u8 cs[4], nextc, nextm;

// ------------------------------------------------------------------ the map on screen
static void strip(u8 x, u8 y, u8 n, u8 down_) {
    u8 i, q, c;
    const u8 *r = MAP + ((u16)(y & 126) << 5);
    for (i = 0; i < n; i++) {
        c = r[x >> 1];
        q = (y & 1) << 1 | (x & 1);
        bt[i] = (MT + ((u16)q << 8))[c];
        ba[i] = (MA + ((u16)q << 8))[c];
        if (down_) { y = (y + 1) & 127; if (!(y & 1)) r = MAP + ((u16)(y & 126) << 5); } else x = (x + 1) & 127;
    }
}
static void column(u8 x, u8 y) {
    strip(x, y, 19, 1);
    set_bkg_tiles(x & 31, y & 31, 1, 19, bt);
    if (cgb) { VBK_REG = 1; set_bkg_tiles(x & 31, y & 31, 1, 19, ba); VBK_REG = 0; }
}
static void row(u8 x, u8 y, u8 n) {
    strip(x, y, n, 0);
    set_bkg_tiles(x & 31, y & 31, n, 1, bt);
    if (cgb) { VBK_REG = 1; set_bkg_tiles(x & 31, y & 31, n, 1, ba); VBK_REG = 0; }
}
static void camera(void) {
    u8 x, y;
    hx = px >> 6; hy = py >> 6;
    cx = (hx - 80) & 1023; cy = (hy - 76) & 1023;
    x = cx >> 3; y = cy >> 3;
    if (x != drawnx) { if (((x - drawnx) & 127) < 64) { drawnx = (drawnx + 1) & 127; column((drawnx + 20) & 127, drawny); } else { drawnx = (drawnx - 1) & 127; column(drawnx, drawny); } }
    if (y != drawny) { if (((y - drawny) & 127) < 64) { drawny = (drawny + 1) & 127; row(drawnx, (drawny + 18) & 127, 21); } else { drawny = (drawny - 1) & 127; row(drawnx, drawny, 21); } }
}
static void poke_ship(u8 there) {                  // put the parked ship on the map, or bare ground
    u8 i, j, k = 0, x, y;
    for (j = 0; j < 3; j++) for (i = 0; i < 3; i++, k++) MAP[((u16)((PTS[1] + 1 + j) & 63) << 6) | ((PTS[0] + 1 + i) & 63)] = there ? shipcells[k] : BARE[world][0];
    x = ((PTS[0] + 1) & 63) << 1; y = ((PTS[1] + 1) & 63) << 1;
    for (j = 0; j < 6; j++) row(x, (y + j) & 127, 6);
}

// ------------------------------------------------------------------ sprites
static void spr(u8 x, u8 y, u8 t, u8 a) {
    OAM_item_t *o;
    if (on >= 40) return;
    o = &shadow_OAM[on++];
    o->x = x; o->y = y; o->tile = t; o->prop = a;
}
// a 16 pixel wide picture whose centre is x, top is y on the screen
static void spr2(s16 x, s16 y, u8 t, u8 a) {
    if (x < -8 || x > 168 || y < -15 || y >= (s16)WY_REG) return;
    if (a & S_FLIPX) { spr((u8)x, (u8)y + 16, t + 2, a); spr((u8)x + 8, (u8)y + 16, t, a); }
    else { spr((u8)x, (u8)y + 16, t, a); spr((u8)x + 8, (u8)y + 16, t + 2, a); }
}
static s16 relx(u16 x) { x = (x - cx) & 1023; return x > 600 ? (s16)x - 1024 : (s16)x; }
static s16 rely(u16 y) { y = (y - cy) & 1023; return y > 600 ? (s16)y - 1024 : (s16)y; }
static u8 dist8(u16 a, u16 b) { a = (a - b) & 1023; if (a > 511) a = 1024 - a; return a > 255 ? 255 : (u8)a; }

// ------------------------------------------------------------------ colours: noon to midnight as you walk round the world
static void daylight(u8 force) {
    u8 t = (u8)(((u16)(64 + COS(px >> 11)) * 7) >> 7), k;
    u16 a;
    k = near == P_SHIP ? 0 : near == P_TEMPLE ? 1 : near == P_MARK ? 2 : (sv.pylons[world] & BIT[near - P_PYLON]) ? 4 : 3;
    if (!force && t == light && k == palk) return;
    if (t < 8) light = t;
    palk = k;
    a = W_LIGHT + (u16)light * 112;
    pal_load(4 + world, a, 0, 6);
    pal_load(4 + world, a + 48 + (k << 3), 6, 1);
    pal_load(4 + world, a + 88, 9, 3);
    if (cgb && !force) { set_bkg_palette(0, 7, cpal); set_sprite_palette(1, 3, cpal + 36); }
}
static void nearest(void) {
    u8 i, b = 255, d, e, k;
    for (i = 0; i < 6; i++) {
        d = dist8(hx, ((u16)PTS[i * 2] << 4) + ((u8)(i - 2) < 3 ? 24 : 40)); e = dist8(hy, ((u16)PTS[i * 2 + 1] << 4) + 40);
        if (e > d) d = e;
        if (d < b) { b = d; near = i; }
    }
    neard = b;
    k = near == P_SHIP ? 0 : near == P_TEMPLE ? 1 : near == P_MARK ? 2 : slotn;
    if (k != slotn) { slotn = k; vload(4 + world, W_SLOTS + (u16)k * 576, 0x8000 + SLOT * 16, 576); }
}

// ------------------------------------------------------------------ status bar and messages
static void hud(void) {
    u8 i, v, full;
    if (act) {
        if (act != actshown) { blank(1, 0, 0, 20, 1); text(1, 1, 0, act == 1 ? "B  Board the ship" : act == 2 ? "B  Awaken pylon" : (sv.pylons[world] == 7 ? "B  Enter the ruin" : "Sealed: 3 pylons")); actshown = act; }
        return;
    }
    v = cold ? 12 - (u8)(cold / 105) : fuel / (HAS(UP_JET) ? 15 : 8);
    if (v > 12) v = cold ? 0 : 12;
    if (!hudw && !actshown && v == hudbar) return;
    if (hudw || actshown) hudw = 1;
    actshown = 0; hudbar = v;
    for (i = 0; i < 20; i++) bt[i] = HUDT + 13;
    for (i = 0; i < 5; i++) bt[i] = HUDT + (i >= hp);
    if (cold) bt[5] = HUDT + 12;
    bt[6] = HUDT + 8; bt[10] = HUDT + 9;
    for (i = 0; i < 3; i++) { full = v > 4 ? 4 : v; v -= full; bt[7 + i] = HUDT + 3 + full; }
    for (i = 0; i < 3; i++) bt[12 + i] = HUDT + 10 + ((sv.pylons[world] >> i) & 1);
    bt[16] = HUDT + 2;
    set_win_tiles(0, 0, 17, 1, bt);
    if (hudw) {
        if (cgb) { for (i = 0; i < 17; i++) ba[i] = 7; VBK_REG = 1; set_win_tiles(0, 0, 17, 1, ba); VBK_REG = 0; }
        number(1, 17, 0, sv.lumens);
        hudw = 0;
    }
}
static void say(const char *a, const char *b) {
    blank(1, 0, 1, 20, 4);
    text(1, 1, 1, a);
    wrap(1, 1, 2, 18, b);
    WY_REG = 104;
    msgt = 250;
}
static void earn(u8 n) { sv.lumens += n; if (sv.lumens > 999) sv.lumens = 999; hudw = 1; }

// ------------------------------------------------------------------ getting around
static u8 type_at(u16 x, u16 y) { return TY[CELL(x, y)]; }
static u8 stops(u16 x, u16 y) {                    // would the ground here block the way?
    u8 t = type_at(x, y), l = t & 3, h = z >> 4;
    if (t & F_SOLID) return h < 14;
    if (t & F_WATER) return 0;
    if (t & F_FACE) return l >= lv && h < 10;
    return l > lv && h < (l - lv == 2 ? 20 : 10);
}
static void hurt(void) {
    if (inv) return;
    sfx(S_HURT);
    inv = 100; hudw = 1;
    if (hp) hp--;
}
static void respawn(void) {
    px = (((u16)PTS[0] << 4) + 40) << 6; py = (((u16)PTS[1] << 4) + 74) << 6;
    lv = 0; z = vz = 0; hp = 5; fuel = 100; cold = 0; dir = 0; inv = 0;
}
static void walk(void) {
    static const s8 DX[4] = { 0, 0, 1, -1 };
    u8 t, l, sp, d = 0, tank = HAS(UP_JET) ? 180 : 100;
    u16 n;
    moving = 0;
    t = type_at(hx, hy - 2);
    swim = (t & F_WATER) && z == 0 && world != 2;
    sp = swim ? 46 : HAS(UP_BOOTS) ? 116 : 84;
    if (cheer) { cheer--; keys = down = 0; }
    if (keys & J_LEFT) d |= 1;
    if (keys & J_RIGHT) d |= 2;
    if (keys & J_UP) d |= 4;
    if (keys & J_DOWN) d |= 8;
    if ((d & 3) && (d & 12)) sp = (sp >> 1) + (sp >> 2);
    if (scanp > 3) d = 0;
    if (d & 3) {
        n = d & 1 ? px - sp : px + sp;
        l = d & 1 ? 0 : 1;
        if (!stops((n >> 6) + (l ? 5 : -5), hy - 1) && !stops((n >> 6) + (l ? 5 : -5), hy - 5)) px = n;
        dir = l ? 2 : 3; moving = 1;
    }
    if (d & 12) {
        n = d & 4 ? py - sp : py + sp;
        l = d & 4 ? 6 : 0;
        if (!stops((px >> 6) - 4, (n >> 6) - l) && !stops((px >> 6) + 4, (n >> 6) - l)) py = n;
        if (!(d & 3)) dir = d & 4 ? 1 : 0;
        moving = 1;
    }
    hx = px >> 6; hy = py >> 6;
    // up and down
    if ((down & J_A) && z == 0 && !cheer) { vz = swim ? 30 : 38; z = 1; sfx(S_JUMP); wasA = 1; }
    if (!(keys & J_A)) wasA = 0;
    if (z || vz) {
        if ((keys & J_A) && fuel && vz < 6 && (!wasA || vz < 0)) {
            fuel--; vz += 4; if (vz > 14) vz = 14;
            if (z > 704) vz = 0;
            if (!(tick & 7)) sfx(S_JET);
        } else vz -= 2;
        if (vz < -46) vz = -46;
        z += vz;
    } else if (fuel < tank) { fuel += 2; if (fuel > tank) fuel = tank; }
    t = type_at(hx, hy - 2); l = t & 3;
    if (t & F_SOLID) { if (z < 224 && z > 60) { z = 224; vz = 0; } }
    else if (t & F_FACE) {
        if (z <= 0) { z = vz = 0; py += 128; if (tick & 1) moving = 1; }
    }
    if (!(t & (F_FACE | F_SOLID)) && l != lv) {
        if (l < lv) z += (lv - l) * 176;
        else { z -= (l - lv) * 160; if (z < 1) z = 1; }
        lv = l;
    }
    if (z <= 0 && !(t & F_SOLID)) {
        if (vz < -8 && (t & F_WATER) && world != 2) sfx(S_SPLASH);
        z = vz = 0;
        if ((t & F_WATER) && world == 4) { hurt(); vz = 50; z = 1; }
    }
    if (z < 0) z = 0;
    // the suit: only two worlds are deadly, and only without the right upgrade
    if ((world == 2 && !HAS(UP_COLD)) || (world == 4 && !HAS(UP_HEAT))) {
        if (near == P_SHIP && neard < 60) cold = cold > 12 ? cold - 12 : 0;
        else if (cold < 1260) cold++;
        else hurt();
    }
    if (inv) inv--;
}

// ------------------------------------------------------------------ animals
static void animals(void) {
    u8 i, k, dx, dy, t; u16 x, y; Mob *m;
    // look at one possible animal and one crystal per frame
    k = nextm; if (++nextm == 21) nextm = 0;
    x = (u16)PTS[52 + k * 2] << 4; y = (u16)PTS[53 + k * 2] << 4;
    dx = dist8(x, hx); dy = dist8(y, hy);
    if (dx < 130 && dy < 120 && (dx > 88 || dy > 80 || inv == 255)) {
        for (i = 0; i < 5; i++) if (mob[i].on && mob[i].id == k) break;
        if (i == 5) for (i = 0; i < 5; i++) if (!mob[i].on) {
            m = &mob[i];
            m->on = 1; m->id = k; m->sp = k % 3; m->x = (x + 8) << 6; m->y = (y + 12) << 6; m->dir = 0; m->t = 0; m->stun = 0; m->vx = m->vy = 0; m->lv = type_at(x + 8, y + 8) & 3; m->hop = 0;
            break;
        }
    }
    for (i = 0; i < 5; i++) {
        m = &mob[i];
        if (!m->on) continue;
        x = m->x >> 6; y = m->y >> 6;
        dx = dist8(x, hx); dy = dist8(y, hy);
        if (dx > 144 || dy > 136) { m->on = 0; continue; }
        if (m->stun) { m->stun--; continue; }
        if (!m->t) {
            static const u8 SPD[3] = { 14, 24, 40 };
            k = rnd(); m->t = 30 + (rnd() & 63);
            t = SPD[m->sp];
            m->vx = m->vy = 0;
            if (world == 4 && !m->sp && dx < 72 && dy < 64) {      // cinderhounds hunt
                t = 58; m->t = 20;
                if (dx > dy) k = ((x - hx) & 1023) < 512 ? 3 : 2; else k = ((y - hy) & 1023) < 512 ? 1 : 0;
                if (rnd() < 30) sfx(S_GROWL);
            } else if (m->sp == 1 && dx < 40 && dy < 40) {         // small ones run away
                t = 44; m->t = 24;
                if (dx > dy) k = ((x - hx) & 1023) < 512 ? 2 : 3; else k = ((y - hy) & 1023) < 512 ? 0 : 1;
            } else if (k & 0x40 && m->sp != 2) { k &= 3; m->dir = k; goto still; }
            k &= 3; m->dir = k;
            if (k == 0) m->vy = t; else if (k == 1) m->vy = -t; else if (k == 2) m->vx = t; else m->vx = -t;
        still:;
        }
        m->t--;
        if (m->vx | m->vy) {
            x = m->x + m->vx; y = m->y + m->vy;
            if (m->sp == 2) { m->x = x; m->y = y; }
            else {
                t = type_at((x >> 6) + (m->vx > 0 ? 6 : m->vx ? -6 : 0), (y >> 6) + (m->vy > 0 ? 3 : m->vy ? -6 : -2));
                if ((t & (F_WATER | F_SOLID | F_FACE)) || (t & 3) != m->lv) { m->vx = m->vy = 0; if (m->t > 10) m->t = 10; }
                else { m->x = x; m->y = y; }
            }
            if (m->sp == 1 && world != 1 && world < 4) m->hop = (tick & 15) < 8 ? tick & 7 : 7 - (tick & 7); else m->hop = 0;
        }
        if (world == 4 && !m->sp && dx < 11 && dy < 9 && z < 160) hurt();
    }
}
static void draw_animals(void) {
    u8 i, a, t; Mob *m; s16 x, y;
    for (i = 0; i < 5; i++) {
        m = &mob[i];
        if (!m->on) continue;
        x = relx(m->x >> 6); y = rely(m->y >> 6);
        if (x < -16 || x > 176 || y < -8 || y > 160) continue;
        a = m->sp + 1;
        t = V_MOB + m->sp * 24 + (m->dir == 3 ? 16 : m->dir << 3);
        if (m->stun ? 0 : m->sp == 2 ? (tick >> 3) & 1 : (m->vx | m->vy) ? (tick >> 3) & 1 : 0) t += 4;
        if (m->dir == 3) a |= S_FLIPX;
        if (m->sp == 2) { if (tick & 1) spr2(x, y - 12, X_SHADOW, 0x07); spr2(x, y - 34 + ((tick >> 4) & 1), t, a); }
        else spr2(x, y - 14 - m->hop, t, a);
        if (m->stun) spr2(x, y - 26, X_SPARK - 0, 0x05);
    }
}

// ------------------------------------------------------------------ crystals
static void crystals(void) {
    u8 i, k, dx, dy; u16 x, y; s16 sx, sy;
    for (k = 0; k < 2; k++) {
        i = nextc; if (++nextc == 20) nextc = 0;
        if (sv.crystals[world][i >> 3] & BIT[i & 7]) continue;
        if (dist8(((u16)PTS[12 + i * 2] << 4) + 8, hx) > 96 || dist8(((u16)PTS[13 + i * 2] << 4) + 8, hy) > 92) continue;
        if (cs[0] == i || cs[1] == i || cs[2] == i || cs[3] == i) continue;
        for (dx = 0; dx < 4; dx++) if (cs[dx] == 255) { cs[dx] = i; break; }
    }
    for (k = 0; k < 4; k++) {
        i = cs[k];
        if (i == 255) continue;
        x = ((u16)PTS[12 + i * 2] << 4) + 8; y = ((u16)PTS[13 + i * 2] << 4) + 12;
        dx = dist8(x, hx); dy = dist8(y, hy);
        if (dx > 104 || dy > 100) { cs[k] = 255; continue; }
        if (dx < 11 && dy < 11 && z < 320) {
            sv.crystals[world][i >> 3] |= BIT[i & 7]; cs[k] = 255;
            earn(2); sfx(S_CRYSTAL);
            continue;
        }
        sx = relx(x); sy = rely(y) - 14 - ((tick >> 4) & 1);
        if (sx > -4 && sx < 164 && sy > -16 && sy < (s16)WY_REG) spr((u8)sx + 4, (u8)sy + 16, X_CRYS + (((tick >> 3) + i) & 3 ? (((tick >> 3) + i) & 3) - 1 << 1 : 0), 4);
    }
}

// ------------------------------------------------------------------ scanning
static void find_target(void) {
    static const s8 OX[12] = { 0, 20, 0, -20, 16, -16, 16, -16, 36, -36, 0, 0 }, OY[12] = { -24, -4, 16, -4, -20, -20, 14, 14, -4, -4, -40, 34 };
    u8 i, k, r = HAS(UP_SCAN) ? 72 : 40, t; u16 x, y;
    tkind = 0;
    for (i = 0; i < 5; i++) if (mob[i].on && !(sv.log[world] & BIT[mob[i].sp]) && dist8(mob[i].x >> 6, hx) < r && dist8(mob[i].y >> 6, hy) < r) { tkind = 1; tid = mob[i].sp; tx = mob[i].x >> 6; ty = (mob[i].y >> 6) - (mob[i].sp == 2 ? 26 : 7); return; }
    for (i = 0; i < 12; i++) {
        x = hx + OX[i]; y = hy + OY[i];
        if (HAS(UP_SCAN) && i > 7) { x += OX[i] >> 1; y += OY[i] >> 1; }
        t = type_at(x, y); k = t >> 5;
        if (k && k < 5 && !(t & F_WATER) && !(sv.log[world] & BIT[k + 2])) { tkind = 2; tid = k + 2; tx = (x & 0x3f0) + 8; ty = (y & 0x3f0) + 8; if (k == 4) { tx = ((u16)PTS[10] << 4) + 40; ty = ((u16)PTS[11] << 4) + 40; } return; }
    }
}
static void scanning(void) {
    u8 g; s16 x, y;
    if (!scanp && (tick & 7) == 3) find_target();
    if (tkind == 1) {                              // follow a moving animal
        for (g = 0; g < 5; g++) if (mob[g].on && mob[g].sp == tid && dist8(mob[g].x >> 6, tx) < 24) { tx = mob[g].x >> 6; ty = (mob[g].y >> 6) - (tid == 2 ? 26 : 7); break; }
    }
    if (!tkind) { scanp = 0; return; }
    x = relx(tx); y = rely(ty);
    if (x < 4 || x > 156 || y < 4 || y > 130) { tkind = 0; scanp = 0; return; }
    g = scanp ? 14 - (scanp >> 2) : 11 + ((tick >> 4) & 1);
    if (g < 4) g = 4;
    spr((u8)x - g + 8, (u8)y - g + 16, X_CORNER, 5); spr((u8)x + g, (u8)y - g + 16, X_CORNER, 5 | S_FLIPX);
    spr((u8)x - g + 8, (u8)y + g, X_CORNER, 5 | S_FLIPY); spr((u8)x + g, (u8)y + g, X_CORNER, 5 | S_FLIPX | S_FLIPY);
    if ((keys & J_B) && hold > 10) {
        if (!(scanp & 7)) sfx(S_SCAN);
        if (++scanp > 44) {
            sv.log[world] |= BIT[tid]; scanp = 0; tkind = 0; hold = 0;
            earn(tid == 6 ? 15 : 5);
            log_text(world, tid);
            say(buf, buf + strlen(buf) + 1);
            sfx(S_FOUND); save_game();
        }
    } else scanp = 0;
}

// ------------------------------------------------------------------ using things
static void use(void) {
    u8 k, o;
    if (act == 1) { quit = 1; return; }
    if (act == 2) {
        k = near - P_PYLON;
        sv.pylons[world] |= BIT[k];
        sfx(S_PYLON); earn(10);
        fade(5); frame(); frame(); daylight(1); fade(6); frame(); frame(); fade(5); frame(); fade(0);
        cheer = 70; dir = 0;
        o = 3 - bitcount(sv.pylons[world]);
        if (o) say("PYLON AWAKENED", o == 2 ? "Two more still sleep. Follow the arrow." : "One more still sleeps. Follow the arrow.");
        else say("THE RUIN IS OPEN", "All three pylons sing. A star shard waits inside.");
        act = 0; save_game();
        return;
    }
    if (sv.pylons[world] != 7) { sfx(S_DENY); say("SEALED RUIN", "It opens when the three pylons are awake."); return; }
    sv.shards |= BIT[world];
    sfx(S_SHARD); earn(25);
    cheer = 150; dir = 0;
    strcpy(buf, "1 of 6 found. Fly on to another world!"); buf[0] = '0' + bitcount(sv.shards);
    if (sv.shards == 63) strcpy(buf, "All six! Take them to the Star Gate.");
    say("STAR SHARD!", buf);
    act = 0; save_game();
}
static void button_b(void) {
    if (keys & J_B) { if (hold < 250) hold++; }
    else {
        if (hold && hold <= 10) {
            if (act) use();
            else if (!pulse && !cheer) { pulse = 1; pulx = hx; puly = hy - 8; sfx(S_PULSE); }
        }
        hold = 0;
    }
    if (pulse) {
        u8 i; s16 x, y;
        for (i = 0; i < 32; i += 4) {
            x = relx(pulx) + ((SIN(i + pulse) * (s16)pulse) >> 5); y = rely(puly) + ((COS(i + pulse) * (s16)pulse) >> 5);
            if (x > 0 && x < 160 && y > 0 && y < 130) spr((u8)x + 4, (u8)y + 12, X_RING, 4);
        }
        pulse += 2;
        if (pulse > 24) {
            pulse = 0;
            for (i = 0; i < 5; i++) if (mob[i].on && dist8(mob[i].x >> 6, pulx) < 52 && dist8(mob[i].y >> 6, puly) < 52) mob[i].stun = 220;
        }
    }
}
static void prompt(void) {
    u8 o = act;
    act = 0;
    if (cheer || z) return;
    if (near == P_SHIP) { if (neard < 40) act = 1; }
    else if (near == P_TEMPLE) { if (neard < 38 && !(sv.shards & BIT[world])) act = 3; }
    else if (near != P_MARK && neard < 27 && !(sv.pylons[world] & BIT[near - P_PYLON])) act = 2;
    if (o && !act) hudw = 1;
}
static void compass(void) {                        // an arrow at the edge of the screen shows the way
    u8 i, b = 255, d, e, t, a; s16 x, y; u16 dx, dy;
    static u8 goal;
    if ((tick & 31) == 9) {
        goal = P_SHIP;
        if (!(sv.shards & BIT[world])) {
            goal = P_TEMPLE;
            for (i = 0; i < 3; i++) if (!(sv.pylons[world] & BIT[i])) {
                d = dist8(((u16)PTS[4 + i * 2] << 4) + 24, hx) >> 1; e = dist8(((u16)PTS[5 + i * 2] << 4) + 40, hy) >> 1; d += e;
                if (d < b) { b = d; goal = P_PYLON + i; }
            }
        }
    }
    dx = (((u16)PTS[goal * 2] << 4) + (goal > 1 ? 24 : 40) - hx) & 1023; dy = (((u16)PTS[goal * 2 + 1] << 4) + 40 - hy) & 1023;
    x = dx > 511 ? (s16)dx - 1024 : (s16)dx; y = dy > 511 ? (s16)dy - 1024 : (s16)dy;
    if (x > -76 && x < 76 && y > -70 && y < 56) return;
    if ((tick & 31) < 6 || msgt) return;
    i = x < 0; e = y < 0;
    dx = i ? -x : x; dy = e ? -y : y;
    a = 5;
    if (dy > (dx << 1)) { t = X_UP; if (!e) a |= S_FLIPY; } else if (dx > (dy << 1)) { t = X_RIGHT; if (i) a |= S_FLIPX; } else { t = X_DIAG; if (i) a |= S_FLIPX; if (!e) a |= S_FLIPY; }
    while (dx > 68 || dy > 56) { dx = (dx >> 1) + (dx >> 2) + (dx >> 3); dy = (dy >> 1) + (dy >> 2) + (dy >> 3); }
    spr((u8)(i ? 80 - (u8)dx : 80 + (u8)dx) + 4, (u8)(e ? 72 - (u8)dy : 72 + (u8)dy) + (a & S_FLIPY ? 4 : 12), t, a);
}

// ------------------------------------------------------------------ drawing the astronaut
static void draw_hero(void) {
    u8 a = 0, y = 76 - 31 + 16, h = z >> 4, f = dir == 3 ? 6 : dir * 3;
    if (cheer) f = 9;
    else if (h > 1) f += 1 + (dir > 1);
    else if (moving) { step++; if (dir < 2) f += (step & 8) ? ((step & 16) ? 2 : 1) : 0; else f += (step & 8) ? 1 + ((step >> 4) & 1) : 0; }
    hframe = f;
    if (dir == 3 && !cheer) a = S_FLIPX;
    if (cheer > 80 && act == 0) spr2(80, 76 - 50, X_SHARD + ((tick >> 2) & 4), 5);
    if (inv && (tick & 4)) return;
    y -= h;
    if (swim) y += 9;
    if (y < 200) {
        if (a) { spr(80, y, 2, a); spr(88, y, 0, a); if (!swim) { spr(80, y + 16, 6, a); spr(88, y + 16, 4, a); } }
        else { spr(80, y, 0, 0); spr(88, y, 2, 0); if (!swim) { spr(80, y + 16, 4, 0); spr(88, y + 16, 6, 0); } }
    }
    if (swim) { spr(80 - ((tick >> 4) & 1), 78, X_RIPPLE, 4); spr(88 + ((tick >> 4) & 1), 78, X_RIPPLE, 4); }
    if (h > 1) {
        if ((keys & J_A) && vz >= 0 && vz <= 14 && fuel) spr(84, y + 30, X_FLAME + ((tick >> 1) & 2), 5);
        spr(80, 80, X_SHADOW, 7); spr(88, 80, X_SHADOW, 7 | S_FLIPX);
    }
}

// ------------------------------------------------------------------ the ship arrives and leaves
static void draw_ship(u8 up, u8 burn) {
    u8 i, j, t = V_MOB; s16 x = relx(((u16)PTS[0] << 4) + 16), y = rely(((u16)PTS[1] << 4) + 16) - up;
    on = 0;
    for (j = 0; j < 3; j++) for (i = 0; i < 6; i++, t += 2) if (y + (j << 4) > -16 && y + (j << 4) < 144) spr((u8)(x + 8 + (i << 3)), (u8)(y + 16 + (j << 4)), t, 0);
    if (burn && (tick & 2)) for (i = 0; i < 2; i++) if (y > -16) { spr((u8)(x + 12 + i * 32), (u8)(y + 6), X_FLAME + (tick & 2), 5 | S_FLIPY); }
    if (up && (tick & 1)) for (i = 0; i < 4; i++) spr((u8)(x + 16 + (i << 3)), (u8)(rely(((u16)PTS[1] << 4) + 40) + 16), X_SHADOW + 0, i > 1 ? 7 | S_FLIPX : 7);
    clear_sprites(on);
}
static void load_mobs(void) { vload(4 + world, W_MOBS, 0x8000 + V_MOB * 16, 1152); }
static void ship_scene(u8 leaving) {
    u8 i; u16 h = leaving ? 0 : 30000, v = 0;
    vload(3, A_SHIPTOP, 0x8000 + V_MOB * 16, 576);
    WY_REG = 144;
    if (leaving) { draw_ship(0, 0); frame(); poke_ship(0); sfx(S_BOOST); }
    for (i = 0; i < 130; i++) {
        if (leaving) { if (i > 24) { v += 14; h += v; } if (i == 100) fade(6); if (i == 108) fade(7); if (i == 114) { fade(8); return; } }
        else { v = (h >> 6) + 20; if (h > v) h -= v; else break; }
        draw_ship(h >> 7 > 200 ? 200 : (u8)(h >> 7), 1);
        frame();
        if (i == 2 && !leaving) sfx(S_LAND);
    }
    if (!leaving) { draw_ship(0, 0); poke_ship(1); for (i = 0; i < 20; i++) frame(); clear_sprites(0); frame(); load_mobs(); }
}

// ------------------------------------------------------------------ entering the screen
static void show_world(u8 white) {
    u8 i;
    screen_off();
    LCDC_REG = LCDCF_OFF | LCDCF_WIN9C00 | LCDCF_WINON | LCDCF_BG8800 | LCDCF_BG9800 | LCDCF_OBJ16 | LCDCF_OBJON | LCDCF_BGON;
    VBK_REG = 0;
    i = NT[world];
    vload(4 + world, W_TILES, 0x9000, (u16)(i > 128 ? 128 : i) << 4);
    if (i > 128) vload(4 + world, W_TILES + 2048, 0x8800, (u16)(i - 128) << 4);
    vload(3, A_HUD, 0x8000 + HUDT * 16, 14 * 16);
    vload(3, A_FX, 0x8000 + V_FX * 16, FXN * 16);
    load_mobs();
    pal_load(3, A_OPAL, 8, 1); pal_load(3, A_OPAL + 8, 12, 4);
    cpal[28] = 0x2063; cpal[29] = 0x7f4a; cpal[30] = 0x213f; cpal[31] = 0x7fff;   // status bar: navy, cyan, red, white
    hx = px >> 6; hy = py >> 6;
    slotn = 255; nearest(); if (slotn == 255) { slotn = 0; vload(4 + world, W_SLOTS, 0x8000 + SLOT * 16, 576); }
    text_reset(); textpal = 7;
    text(1, 0, 1, "0123456789 ");
    blank(1, 0, 0, 20, 6);
    hx = px >> 6; hy = py >> 6;
    drawnx = ((hx - 80) & 1023) >> 3; drawny = ((hy - 76) & 1023) >> 3;
    for (i = 0; i < 19; i++) row(drawnx, (drawny + i) & 127, 21);
    camera();
    SCX_REG = (u8)cx; SCY_REG = (u8)cy; WX_REG = 7; WY_REG = 144;
    hloaded = 255; hudw = 1; hudbar = 255; actshown = 0; act = 0;
    light = palk = 255; daylight(1);
    clear_sprites(0);
    fade(white ? 8 : 4);
    LCDC_REG |= LCDCF_ON;
}
void play(void) BANKED {
    u8 i, k = 0;
    fadelvl = 4;
    copy(4 + world, W_MAP, MAP, 6494);
    for (i = 0; i < 9; i++) shipcells[i] = MAP[((u16)((PTS[1] + 1 + i / 3) & 63) << 6) | ((PTS[0] + 1 + i % 3) & 63)];
    memset(mob, 0, sizeof mob); memset(cs, 255, 4);
    respawn(); near = P_SHIP;
    for (i = 0; i < 9; i++) MAP[((u16)((PTS[1] + 1 + i / 3) & 63) << 6) | ((PTS[0] + 1 + i % 3) & 63)] = BARE[world][0];
    show_world(1);
    music(PMUS[world]);
    clear_sprites(0);
    fade_in(1);
    ship_scene(0);
    WY_REG = 136;
    msgt = 0; quit = 0; hold = scanp = pulse = cheer = tkind = 0;
    say(NAME[world], world == 2 && !HAS(UP_COLD) ? "Deadly cold! Return to the ship to warm up." : world == 4 && !HAS(UP_HEAT) ? "Deadly heat! Return to the ship to cool down." : TAG[world]);
    while (!quit) {
        frame(); loops++;
        SCX_REG = (u8)cx; SCY_REG = (u8)cy;
        if (hframe != hloaded) { vload(3, A_HERO + ((u16)hframe << 7), 0x8000, 128); hloaded = hframe; }
        if (!(tick & 15)) { k = (k + 1) & 3; vload(4 + world, W_WAT + ((u16)k << 6), 0x9000 + T_WAT * 16, 64); }
        if (msgt) { if (msgt < 200 && (down & (J_A | J_B))) msgt = 1; if (!--msgt) WY_REG = 136; }
        if (down & J_START) {
            WY_REG = 144;
            fade_out(0);
            menu(hx, hy);
            if (keys == 255) return;
            show_world(0); WY_REG = 136; msgt = 0; hud();
            fade_in(0);
        }
        on = 0;
        walk();
        camera();
        animals();
        draw_hero();
        scanning();
        button_b();
        crystals();
        compass();
        draw_animals();
        clear_sprites(on);
        if ((tick & 7) == 1) { nearest(); prompt(); }
        if ((tick & 31) == 5) daylight(0);
        if ((tick & 3) == 2) hud();
        if (!hp) {
            fade_out(0);
            respawn(); sv.lumens = sv.lumens > 10 ? sv.lumens - 10 : 0;
            memset(mob, 0, sizeof mob); near = P_SHIP;
            show_world(0); WY_REG = 136; hud();
            fade_in(0);
            say("THAT WAS CLOSE", "The ship's drone carried you home.");
        }
    }
    save_game();
    if (msgt) WY_REG = 136;
    ship_scene(1);
}
