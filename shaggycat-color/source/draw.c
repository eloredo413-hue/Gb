#pragma bank 17
#include "game.h"
// ------------------------------------------------------------------ the pictures of the cat and of the things around it
static u8 sink(void) { return boing > 19 || boing == 15 ? 3 : boing > 15 ? 6 : 0; }      // how far a spring's pad is down, under the cat
void body(u8 f, u8 flip) BANKED {                                // fur, with eyes and nose in their own colours
    u8 e = EYE[f]; s16 Y0 = Y; Y += sink();
    if (f != F_SLEEP) spr1((s16)(X - cam) + (flip ? 8 - e : e), Y, T_EYES + (f << 1), 1 | flip);
    if (crowned && f != F_SLEEP) spr(X + (flip ? 4 - e : e - 5), Y - 6, T_CROWN, V1 | 6 | flip);
    spr(X, Y, f << 2, flip); Y = Y0;
}
void whirl(u8 n) BANKED {                                         // head over heels: quarter turns, away from what hit him
    if (face) n = -n;
    spr(X, Y, n & 1 ? T_SPIN : T_HURT, n & 2 ? S_FLIPX | S_FLIPY : 0);
}
void catdust(void) BANKED {
    if (dust) { dust--; spr1((s16)(dustx - cam) + dust - 6, dusty + 11 - (8 - dust), T_DROP, 0); spr1((s16)(dustx - cam) + 14 - dust, dusty + 11 - (8 - dust), T_DROP, 0); }
}
void draw_cat(void) BANKED {
    u8 f; static const u8 WALK[] = { F_WALK1, F_WALK3, F_WALK2, F_STAND };
    if (stage != BOSS) catdust();                                // before the king they come last: a full line must not cost him an arm
    if (swipe) still = 0;
    if (ouch) { still = 0; if (ground && ouch < 38) spr(X, Y, T_DAZE, ouch & 4 ? S_FLIPX : 0); else whirl(ouch > 38 ? 0 : (38 - ouch) >> 2); if (stage != BOSS) stars(); return; }
    if (swipe > 5) f = F_SWIPE;
    else if (!ground) f = vy < -22 ? F_JUMP : vy < 22 ? F_TOP : F_FALL;
    else if (((keys & J_LEFT) && vx > 8) || ((keys & J_RIGHT) && vx < -8)) { f = F_SKID; if (!dust && (tick & 4)) { dust = 8; dustx = X; dusty = (u8)Y; } }
    else if (vx) { anim += vx > 20 || vx < -20 ? 3 : 2; f = WALK[(anim >> 4) & 3]; still = 0; }
    else {
        if (still < 250) still++;
        f = still > 240 ? F_SLEEP : still > 70 ? (tick & 32 ? F_SIT : F_SIT2) : F_STAND;
        if (f == F_SLEEP) { spr1((s16)(X - cam) + 10 + ((tick >> 5) & 3), Y - 4 - ((tick >> 3) & 7), T_Z, 0); }
    }
    if (vx || !ground || keys) still = still > 1 && !keys && ground ? still : 0;
    if (inv & 4 && (stage != BOSS || khp)) return;
    body(f, face ? S_FLIPX : 0);
}
void draw_objects(void) BANKED {
    u8 i, t, b = (tick >> 4) & 1;
    for (i = 0; i < 2; i++) if (mov[i].t) { spr(mov[i].x, mov[i].y, T_MOVER, 5); spr(mov[i].x + 16, mov[i].y, T_MOVER + 4, 5); }
    for (i = 0; i < obn; i++) {
        t = obt[i];
        switch (t) {
            case B_FISH: spr(obx[i], oby[i], b ? T_FISH2 : T_FISH, 5); break;
            case B_GOLD: spr(obx[i], oby[i], b ? T_FISH2 : T_FISH, 6); if (tick & 8) spr1((s16)(obx[i] - cam) + ((tick >> 4) & 7), oby[i] + ((tick >> 2) & 8) , T_SPARK, 0); break;
            case B_SPIKEAIR: spr1((s16)(obx[i] - cam), oby[i], T_SPIKE, V1); spr1((s16)(obx[i] - cam) + 8, oby[i], T_SPIKE, V1); break;
            case B_SPRING:
                t = T_SPRING0;
                if (boing && spx == (u8)(obx[i] >> 4) && spy == oby[i]) t = boing > 19 || boing == 15 ? T_SPRING1 : boing > 15 ? T_SPRING2 : boing > 10 || boing < 7 ? T_SPRING0 : T_SPRING1;
                spr1((s16)(obx[i] - cam), oby[i], t, 4); spr1((s16)(obx[i] - cam) + 8, oby[i], t, 4 | S_FLIPX); break;
            case B_SNOWMAN: spr(obx[i], oby[i], T_SNOWMAN, V1 | 4); spr(obx[i], oby[i] + 16, T_SNOWMAN + 4, V1 | 4); break;
            case B_BELL: spr(obx[i], oby[i] - BELLUP, T_BELL0, 6); break;
            case B_BK1: spr(obx[i], oby[i], T_BASKET, 5); spr(obx[i] + 16, oby[i], T_BASKET + 4, 5); break;
        }
    }
}

