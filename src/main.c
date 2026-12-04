/*
 * SMASHERS - an original platform fighter for the Nintendo Game Boy.
 *
 * Rack up damage, then knock your rival off the stage. Last fighter with
 * stocks left wins.
 *
 * Controls
 *   D-pad        move / aim
 *   A            jump (double jump in the air; PIP gets two air jumps)
 *   B            jab           (in the air: aerial strike)
 *   Left/Right+B smash attack
 *   Up+B         up attack     (in the air: recovery leap)
 *   Down+B       projectile    (in the air: spike)
 *   Down         shield        (Down+A on a thin platform: drop through)
 *   Start        pause
 */
#include <gb/gb.h>
#include <gb/hardware.h>
#include <stdint.h>
#include <rand.h>
#include "assets.h"

/* Positions and velocities are fixed point with 4 fractional bits. */
#define SUB 4
#define TOPX(v) ((int16_t)((v) >> SUB))

#define SHIELD_MAX 120

/* OAM slots */
#define OAM_FIGHTER(i) ((i) * 2)
#define OAM_BUBBLE(i)  (4 + (i) * 2)
#define OAM_PROJ(i)    (8 + (i))
#define OAM_SPARK      10
#define OAM_ARROW(i)   (12 + (i))

enum { FR_IDLE, FR_WALK, FR_JUMP, FR_JAB, FR_SMASH, FR_UP, FR_SHIELD };
enum { ACT_NONE, ACT_ATTACK, ACT_STUN, ACT_SHIELD, ACT_DEAD };
enum { MV_JAB, MV_SMASH, MV_UP, MV_NAIR, MV_DAIR, MV_UPB, MV_PROJ };

/* ---------------------------------------------------------------- stage */
#define NUM_PLAT 4
const int16_t plat_l[NUM_PLAT] = {24, 32, 96, 64};
const int16_t plat_r[NUM_PLAT] = {136, 64, 128, 96};
const int16_t plat_y[NUM_PLAT] = {104, 72, 72, 40};
const uint8_t plat_soft[NUM_PLAT] = {0, 1, 1, 1};

/* ------------------------------------------------------------- fighters */
typedef struct {
    uint8_t walk, air, jump, grav, fall, weight, jumps, power, upb;
    uint8_t pspeed;
    int8_t pvy;
    uint8_t pgrav, plife;
} FDef;

#define NUM_FIGHTERS 3
const FDef fdefs[NUM_FIGHTERS] = {
    /* walk air jump grav fall wt  jmp pow upb  pspd pvy pgrv plife */
    {  24,  20,  62,  4,   56, 100, 1,  8,  76,  48,   0,  0,  50 }, /* VOLT */
    {  18,  15,  58,  4,   64, 125, 1, 10,  68,  24, -40,  3,  60 }, /* MOSS */
    {  30,  26,  56,  3,   48,  82, 2,  7,  72,  40,   0,  0,  32 }, /* PIP  */
};
const char * const fnames[NUM_FIGHTERS] = {"VOLT", "MOSS", "PIP "};
const char * const fdesc[NUM_FIGHTERS] = {"BALANCED", "HEAVY   ", "SPEEDY  "};

typedef struct {
    uint8_t startup, active, total;
    int8_t hx, hy;
    uint8_t hw, hh;
    uint8_t dmg, base, growth;
    int8_t ax, ay;
    uint8_t frame;
} Move;

/* Hitbox: hx is the offset of its near edge from the feet, in the facing
 * direction; hy is the offset of its top from the feet. ax/ay give the launch
 * direction (out of 16), ax positive = the way the attacker faces. */
const Move moves[] = {
    /*        st act tot  hx  hy  hw hh  dmg base grow  ax  ay  frame */
    /*JAB  */ { 3, 3, 14,   2,-13, 12, 8,   3, 20,  3,  12,-10, FR_JAB },
    /*SMASH*/ {10, 4, 34,   2,-13, 14,10,  12, 28, 14,  12,-11, FR_SMASH },
    /*UP   */ { 6, 5, 24,  -8,-26, 16,16,   8, 26, 14,   2,-16, FR_UP },
    /*NAIR */ { 4, 8, 22,  -4,-14, 16,12,   6, 22,  7,  12, -8, FR_SMASH },
    /*DAIR */ { 8, 5, 28,  -6, -6, 12,10,  10, 24, 10,   3, 15, FR_JUMP },
    /*UPB  */ { 2,10, 30,  -6,-22, 12,12,   5, 22,  6,   4,-15, FR_UP },
    /*PROJ */ { 6, 0, 24,   0,  0,  0, 0,   0,  0,  0,   0,  0, FR_JAB },
};
const Move proj_hit[NUM_FIGHTERS] = {
    {0,0,0, 0,0,0,0,  5, 18, 4,  14, -6, 0},
    {0,0,0, 0,0,0,0,  9, 26, 8,  12,-10, 0},
    {0,0,0, 0,0,0,0,  3, 14, 2,  14, -5, 0},
};

typedef struct {
    int16_t x, y, vx, vy;
    uint16_t damage;
    uint8_t def, facing, on_ground, plat, jumps, helpless;
    uint8_t action, move, timer, hit_done;
    uint8_t stocks, invuln, shield, drop, tumble;
    uint8_t in, prev;
} Fighter;

typedef struct {
    int16_t x, y, vx, vy;
    uint8_t on, life;
} Proj;

Fighter fs[2];
Proj projs[2];

uint8_t frame_count;
uint8_t hitstop, shake, flash, spark_t, hud_dirty, shaker;
int16_t spark_x, spark_y;
uint8_t keys, prev_keys;

/* settings */
uint8_t sel_fighter[2] = {0, 1};
uint8_t cpu_level = 1;
uint8_t stock_setting = 3;

const char * const level_names[3] = {"EASY  ", "NORMAL", "HARD  "};

/* ---------------------------------------------------------------- sound */
static void sound_init(void) {
    NR52_REG = 0x80;
    NR50_REG = 0x77;
    NR51_REG = 0xFF;
}
static void sfx_jump(void) {
    NR10_REG = 0x15; NR11_REG = 0x80; NR12_REG = 0x52; NR13_REG = 0x00; NR14_REG = 0x86;
}
static void sfx_swing(void) {
    NR21_REG = 0x80; NR22_REG = 0x41; NR23_REG = 0x40; NR24_REG = 0x87;
}
static void sfx_hit(uint8_t strong) {
    NR41_REG = 0x00;
    NR42_REG = strong ? 0xF3 : 0xA2;
    NR43_REG = strong ? 0x61 : 0x41;
    NR44_REG = 0x80;
}
static void sfx_block(void) {
    NR10_REG = 0x00; NR11_REG = 0x40; NR12_REG = 0x82; NR13_REG = 0x90; NR14_REG = 0x87;
}
static void sfx_shoot(void) {
    NR10_REG = 0x2E; NR11_REG = 0x80; NR12_REG = 0x92; NR13_REG = 0x00; NR14_REG = 0x87;
}
static void sfx_ko(void) {
    NR41_REG = 0x00; NR42_REG = 0xF7; NR43_REG = 0x73; NR44_REG = 0x80;
}
static void sfx_blip(void) {
    NR21_REG = 0x80; NR22_REG = 0x61; NR23_REG = 0xD0; NR24_REG = 0x87;
}

/* ----------------------------------------------------------------- text */
static void text(uint8_t x, uint8_t y, const char *s) {
    while (*s) {
        uint8_t c = (uint8_t)*s++;
        if (c >= 'a' && c <= 'z') c -= 32;
        set_bkg_tile_xy(x++, y, (c >= 32 && c < 96) ? font_map[c - 32] : T_BLANK);
    }
}

static void number3(uint8_t x, uint8_t y, uint16_t n) {
    char buf[4];
    buf[0] = '0' + (uint8_t)(n / 100);
    buf[1] = '0' + (uint8_t)((n / 10) % 10);
    buf[2] = '0' + (uint8_t)(n % 10);
    buf[3] = 0;
    text(x, y, buf);
}

static void restore_row(uint8_t row) {
    set_bkg_tiles(0, row, 20, 1, stage_map + (uint16_t)row * 20);
}

static void hide_all_sprites(void) {
    uint8_t i;
    for (i = 0; i < 40; i++) move_sprite(i, 0, 0);
}

static void wait_frames(uint8_t n) {
    while (n--) wait_vbl_done();
}

static uint8_t read_pressed(void) {
    prev_keys = keys;
    keys = joypad();
    return keys & ~prev_keys;
}

/* Draw a 16x16 fighter pose at screen feet position (fx, fy). */
static void put_fighter_sprite(uint8_t oam, uint8_t def, uint8_t frame,
                               uint8_t facing, uint8_t prop, int16_t fx, int16_t fy) {
    uint8_t base = SPR_FIGHTER0 + def * SPR_FIGHTER_STRIDE + frame * 4;
    if (facing) prop |= S_FLIPX;
    set_sprite_tile(oam, facing ? base + 2 : base);
    set_sprite_tile(oam + 1, facing ? base : base + 2);
    set_sprite_prop(oam, prop);
    set_sprite_prop(oam + 1, prop);
    if (fx < 0 || fx > 167 || fy < 0 || fy > 175) {
        move_sprite(oam, 0, 0);
        move_sprite(oam + 1, 0, 0);
    } else {
        move_sprite(oam, (uint8_t)fx, (uint8_t)fy);
        move_sprite(oam + 1, (uint8_t)(fx + 8), (uint8_t)fy);
    }
}

/* ------------------------------------------------------------------ HUD */
static void draw_hud(void) {
    uint8_t i, k, col;
    for (i = 0; i < 2; i++) {
        Fighter *f = &fs[i];
        col = i * 10;
        text(col, 16, fnames[f->def]);
        text(col + 4, 16, " ");
        number3(col + 5, 16, f->damage);
        text(col + 8, 16, "%");
        text(col, 17, i ? "CP " : "1P ");
        for (k = 0; k < 5; k++)
            text(col + 3 + k, 17, k < f->stocks ? "*" : " ");
    }
    hud_dirty = 0;
}

/* ------------------------------------------------------------- fighters */
static void respawn(uint8_t i) {
    Fighter *f = &fs[i];
    f->x = (int16_t)80 << SUB;
    f->y = (int16_t)16 << SUB;
    f->vx = 0;
    f->vy = 0;
    f->damage = 0;
    f->on_ground = 0;
    f->jumps = fdefs[f->def].jumps;
    f->helpless = 0;
    f->action = ACT_NONE;
    f->invuln = 120;
    f->shield = SHIELD_MAX;
    f->tumble = 0;
    hud_dirty = 1;
}

static void init_fighter(uint8_t i, uint8_t def) {
    Fighter *f = &fs[i];
    f->def = def;
    f->x = (int16_t)(i ? 112 : 48) << SUB;
    f->y = (int16_t)104 << SUB;
    f->vx = f->vy = 0;
    f->damage = 0;
    f->facing = i;
    f->on_ground = 1;
    f->plat = 0;
    f->jumps = fdefs[def].jumps;
    f->helpless = 0;
    f->action = ACT_NONE;
    f->move = 0;
    f->timer = 0;
    f->stocks = stock_setting;
    f->invuln = 0;
    f->shield = SHIELD_MAX;
    f->drop = 0;
    f->tumble = 0;
    f->in = f->prev = 0;
    projs[i].on = 0;
}

static void ko(uint8_t i) {
    Fighter *f = &fs[i];
    if (f->stocks) f->stocks--;
    f->action = ACT_DEAD;
    f->timer = 90;
    f->damage = 0;
    flash = 8;
    shake = 12;
    hud_dirty = 1;
    sfx_ko();
}

static void friction(Fighter *f, uint8_t amt) {
    if (f->vx > (int16_t)amt) f->vx -= amt;
    else if (f->vx < -(int16_t)amt) f->vx += amt;
    else f->vx = 0;
}

static void approach(Fighter *f, int16_t target, uint8_t step) {
    if (f->vx < target) {
        f->vx += step;
        if (f->vx > target) f->vx = target;
    } else if (f->vx > target) {
        f->vx -= step;
        if (f->vx < target) f->vx = target;
    }
}

static void air_drift(Fighter *f, uint8_t in, const FDef *d) {
    if (in & J_LEFT) approach(f, -(int16_t)d->air, 2);
    else if (in & J_RIGHT) approach(f, d->air, 2);
}

static void spawn_proj(uint8_t i) {
    Fighter *f = &fs[i];
    Proj *p = &projs[i];
    const FDef *d = &fdefs[f->def];
    if (p->on) return;
    p->on = 1;
    p->x = f->x + (f->facing ? -(10 << SUB) : (10 << SUB));
    p->y = f->y - (9 << SUB);
    p->vx = f->facing ? -(int16_t)d->pspeed : d->pspeed;
    p->vy = d->pvy;
    p->life = d->plife;
    sfx_shoot();
}

static void start_attack(Fighter *f, uint8_t in) {
    uint8_t mv;
    if (in & J_LEFT) f->facing = 1;
    else if (in & J_RIGHT) f->facing = 0;
    if (in & J_UP) mv = f->on_ground ? MV_UP : MV_UPB;
    else if (in & J_DOWN) mv = f->on_ground ? MV_PROJ : MV_DAIR;
    else if (f->on_ground) mv = (in & (J_LEFT | J_RIGHT)) ? MV_SMASH : MV_JAB;
    else mv = MV_NAIR;
    if (mv == MV_PROJ && projs[f == &fs[1]].on) mv = MV_JAB;
    f->action = ACT_ATTACK;
    f->move = mv;
    f->timer = 0;
    f->hit_done = 0;
    if (mv != MV_PROJ) sfx_swing();
}

static void land(Fighter *f, uint8_t p) {
    f->y = plat_y[p] << SUB;
    f->vy = 0;
    f->on_ground = 1;
    f->plat = p;
    f->jumps = fdefs[f->def].jumps;
    f->helpless = 0;
    f->tumble = 0;
    if (f->action == ACT_ATTACK &&
        (f->move == MV_NAIR || f->move == MV_DAIR || f->move == MV_UPB))
        f->action = ACT_NONE;
    if (f->action == ACT_STUN && f->timer > 12) f->timer = 12;
}

static void update_fighter(uint8_t i) {
    Fighter *f = &fs[i];
    const FDef *d = &fdefs[f->def];
    uint8_t in = f->in;
    uint8_t pr = in & ~f->prev;
    int16_t oldy, px, py, maxf;
    uint8_t p;

    f->prev = in;

    if (f->action == ACT_DEAD) {
        if (f->timer) {
            f->timer--;
            return;
        }
        if (f->stocks) respawn(i);
        return;
    }
    if (f->invuln) f->invuln--;
    if (f->drop) f->drop--;

    switch (f->action) {
    case ACT_STUN:
        if (--f->timer == 0) f->action = ACT_NONE;
        friction(f, f->on_ground ? 3 : 2);
        break;

    case ACT_SHIELD:
        if (!(in & J_DOWN) || !f->on_ground) {
            f->action = ACT_NONE;
            break;
        }
        if (f->shield) f->shield--;
        if (f->shield == 0) {
            /* shield break: dizzy */
            f->action = ACT_STUN;
            f->timer = 100;
            f->vy = -40;
            f->on_ground = 0;
            f->shield = 40;
            sfx_ko();
            break;
        }
        friction(f, 4);
        if (pr & J_A) { /* jump out of shield */
            f->action = ACT_NONE;
            f->vy = -(int16_t)d->jump;
            f->on_ground = 0;
            sfx_jump();
        }
        break;

    case ACT_ATTACK: {
        const Move *m = &moves[f->move];
        f->timer++;
        if (f->timer == m->startup) {
            if (f->move == MV_UPB) {
                f->vy = -(int16_t)d->upb;
                f->on_ground = 0;
                f->vx = (in & J_LEFT) ? -16 : (in & J_RIGHT) ? 16 : 0;
                sfx_jump();
            } else if (f->move == MV_PROJ) {
                spawn_proj(i);
            } else if (f->move == MV_SMASH) {
                f->vx = f->facing ? -28 : 28;
            }
        }
        if (f->on_ground) friction(f, 2);
        else air_drift(f, in, d);
        if (f->timer >= m->total) {
            f->action = ACT_NONE;
            if (f->move == MV_UPB && !f->on_ground) f->helpless = 1;
        }
        break;
    }

    default: /* ACT_NONE */
        if ((pr & J_B) && !f->helpless) {
            start_attack(f, in);
        } else if (f->on_ground) {
            if (in & J_DOWN) {
                if ((pr & J_A) && plat_soft[f->plat]) {
                    f->on_ground = 0;
                    f->drop = 12;
                    f->y += 1 << SUB;
                } else if (f->shield > 10) {
                    f->action = ACT_SHIELD;
                }
                friction(f, 4);
            } else {
                if (in & J_LEFT) {
                    f->facing = 1;
                    approach(f, -(int16_t)d->walk, 4);
                } else if (in & J_RIGHT) {
                    f->facing = 0;
                    approach(f, d->walk, 4);
                } else {
                    friction(f, 3);
                }
                if (pr & J_A) {
                    f->vy = -(int16_t)d->jump;
                    f->on_ground = 0;
                    sfx_jump();
                }
            }
        } else {
            if (in & J_LEFT) f->facing = 1;
            else if (in & J_RIGHT) f->facing = 0;
            air_drift(f, in, d);
            if ((pr & J_A) && f->jumps && !f->helpless) {
                f->vy = -(int16_t)(d->jump - 6);
                f->jumps--;
                sfx_jump();
            }
        }
        break;
    }

    if (f->action != ACT_SHIELD && f->shield < SHIELD_MAX && (frame_count & 1))
        f->shield++;

    /* gravity */
    if (!f->on_ground) {
        f->vy += d->grav;
        if (f->action == ACT_STUN) {
            if (f->vy > 96) f->vy = 96;
        } else {
            maxf = d->fall;
            if (f->action == ACT_NONE && (in & J_DOWN) && f->vy > 0) maxf += 24;
            if (f->vy > maxf) f->vy = maxf;
        }
    }

    oldy = f->y;
    f->x += f->vx;
    f->y += f->vy;
    px = TOPX(f->x);

    if (f->on_ground) {
        if (px < plat_l[f->plat] - 2 || px >= plat_r[f->plat] + 2)
            f->on_ground = 0; /* walked off */
    } else if (f->vy >= 0) {
        for (p = 0; p < NUM_PLAT; p++) {
            int16_t top = plat_y[p] << SUB;
            if (plat_soft[p] && f->drop) continue;
            if (oldy <= top && f->y >= top &&
                px >= plat_l[p] - 2 && px < plat_r[p] + 2) {
                land(f, p);
                break;
            }
        }
    }

    /* blast zones */
    py = TOPX(f->y);
    if (px < -40 || px > 200 || py > 184 || py < -48) ko(i);
}

static void apply_hit(uint8_t ti, const Move *m, int8_t dir, uint8_t power,
                      int16_t sx, int16_t sy) {
    Fighter *t = &fs[ti];
    uint8_t dmg;
    uint16_t kb;

    spark_x = sx;
    spark_y = sy;
    spark_t = 10;

    if (t->action == ACT_SHIELD) {
        dmg = m->dmg * 2;
        if (t->shield > dmg) t->shield -= dmg;
        else t->shield = 1;
        t->vx = dir * 20;
        hitstop = 4;
        shaker = ti;
        sfx_block();
        return;
    }

    dmg = (uint8_t)((m->dmg * power) >> 3);
    t->damage += dmg;
    if (t->damage > 999) t->damage = 999;

    kb = m->base + ((t->damage * m->growth) >> 4);
    if (kb > 220) kb = 220;
    kb = (kb * 100) / fdefs[t->def].weight;

    t->vx = (int16_t)(((int16_t)kb * m->ax) / 16) * dir;
    t->vy = ((int16_t)kb * m->ay) / 16;
    if (t->on_ground && t->vy > 0) t->vy = -(t->vy >> 1); /* spiked on the ground: bounce */
    t->on_ground = 0;
    t->action = ACT_STUN;
    t->timer = (uint8_t)(kb / 3);
    if (t->timer < 8) t->timer = 8;
    if (t->timer > 80) t->timer = 80;
    t->tumble = kb > 60;
    t->helpless = 0;
    t->jumps = fdefs[t->def].jumps;

    hitstop = 3 + (dmg >> 1);
    shaker = ti;
    if (kb > 90) shake = 8;
    hud_dirty = 1;
    sfx_hit(kb > 70);
}

static void check_attack(uint8_t i) {
    Fighter *f = &fs[i];
    Fighter *t = &fs[i ^ 1];
    const Move *m;
    int16_t fx, fy, x0, y0, tx, ty;

    if (f->action != ACT_ATTACK || f->hit_done) return;
    if (t->action == ACT_DEAD || t->invuln) return;
    m = &moves[f->move];
    if (!m->hw) return;
    if (f->timer < m->startup || f->timer >= m->startup + m->active) return;

    fx = TOPX(f->x);
    fy = TOPX(f->y);
    x0 = f->facing ? fx - m->hx - m->hw : fx + m->hx;
    y0 = fy + m->hy;
    tx = TOPX(t->x);
    ty = TOPX(t->y);
    if (x0 < tx + 6 && x0 + m->hw > tx - 6 && y0 < ty && y0 + m->hh > ty - 15) {
        f->hit_done = 1;
        apply_hit(i ^ 1, m, f->facing ? -1 : 1, fdefs[f->def].power,
                  x0 + (m->hw >> 1), y0 + (m->hh >> 1));
    }
}

static void update_projs(void) {
    uint8_t i;
    for (i = 0; i < 2; i++) {
        Proj *p = &projs[i];
        Fighter *t = &fs[i ^ 1];
        int16_t px, py, tx, ty;
        if (!p->on) continue;
        p->x += p->vx;
        p->vy += fdefs[fs[i].def].pgrav;
        p->y += p->vy;
        px = TOPX(p->x);
        py = TOPX(p->y);
        if (--p->life == 0 || px < -8 || px > 168 || py > 150) {
            p->on = 0;
            continue;
        }
        /* rocks shatter on the main stage */
        if (py >= 100 && py < 112 && px >= 24 && px < 136) {
            p->on = 0;
            continue;
        }
        /* projectiles cancel each other out */
        if (projs[i ^ 1].on) {
            int16_t ox = TOPX(projs[i ^ 1].x), oy = TOPX(projs[i ^ 1].y);
            if (ox - px < 8 && px - ox < 8 && oy - py < 8 && py - oy < 8) {
                p->on = 0;
                projs[i ^ 1].on = 0;
                spark_x = px; spark_y = py; spark_t = 6;
                sfx_block();
                continue;
            }
        }
        if (t->action == ACT_DEAD || t->invuln) continue;
        tx = TOPX(t->x);
        ty = TOPX(t->y);
        if (px - 4 < tx + 6 && px + 4 > tx - 6 && py - 4 < ty && py + 4 > ty - 15) {
            p->on = 0;
            apply_hit(i ^ 1, &proj_hit[fs[i].def], p->vx < 0 ? -1 : 1, 8, px, py);
        }
    }
}

/* Keep grounded fighters from standing inside each other. */
static void push_apart(void) {
    int16_t dx, dy;
    if (fs[0].action == ACT_DEAD || fs[1].action == ACT_DEAD) return;
    if (!fs[0].on_ground || !fs[1].on_ground) return;
    dx = TOPX(fs[1].x) - TOPX(fs[0].x);
    dy = TOPX(fs[1].y) - TOPX(fs[0].y);
    if (dy != 0 || dx > 9 || dx < -9) return;
    if (dx >= 0) {
        fs[0].x -= 8;
        fs[1].x += 8;
    } else {
        fs[0].x += 8;
        fs[1].x -= 8;
    }
}

/* ------------------------------------------------------------------- CPU */
uint8_t cpu_timer, cpu_hold;
const uint8_t cpu_delay[3] = {22, 11, 4};
const uint8_t cpu_shield[3] = {20, 70, 150};

static uint8_t cpu_input(void) {
    Fighter *c = &fs[1];
    Fighter *p = &fs[0];
    int16_t cx, cy, px, py, dx, dy, adx;
    uint8_t in = 0, toward, r;

    if (c->action == ACT_DEAD) return 0;
    cx = TOPX(c->x);
    cy = TOPX(c->y);
    px = TOPX(p->x);
    py = TOPX(p->y);

    /* recovery: get back to the stage */
    if (!c->on_ground && (cx < 26 || cx > 134 || cy > 104)) {
        in = cx < 80 ? J_RIGHT : J_LEFT;
        if (c->action == ACT_NONE && c->vy > 0 && cy > 70) {
            if (c->jumps) {
                if (!(c->prev & J_A)) in |= J_A;
            } else if (!c->helpless && cy > 92) {
                if (!(c->prev & J_B)) in |= J_UP | J_B;
            }
        }
        cpu_timer = 2;
        cpu_hold = in & ~(J_A | J_B | J_UP);
        return in;
    }

    if (cpu_timer) {
        cpu_timer--;
        return cpu_hold;
    }
    cpu_timer = cpu_delay[cpu_level] + (rand() & 7);

    dx = px - cx;
    dy = py - cy;
    adx = dx < 0 ? -dx : dx;
    toward = dx < 0 ? J_LEFT : J_RIGHT;
    r = rand();

    if (p->action == ACT_DEAD) {
        if (cx < 70) in = J_RIGHT;
        else if (cx > 90) in = J_LEFT;
    } else if (c->on_ground && (p->action == ACT_ATTACK || projs[0].on) && adx < 36 &&
               dy > -24 && dy < 24 && r < cpu_shield[cpu_level]) {
        in = J_DOWN;
        cpu_timer = 12;
    } else if (adx < 20 && dy > -18 && dy < 10) {
        uint8_t facing_ok = (dx < 0) == (c->facing != 0);
        if (c->on_ground) {
            if (!facing_ok || (p->damage > 80 && (r & 3) == 0) || (r & 7) == 0)
                in = toward | J_B; /* smash */
            else
                in = J_B;          /* jab */
        } else {
            in = toward | J_B;     /* aerial */
        }
    } else if (adx < 18 && dy <= -18 && dy > -30) {
        in = c->on_ground ? (J_UP | J_B) : J_B;
    } else if (c->on_ground && adx < 40 && dy <= -30) {
        in = toward | J_A; /* target is on a platform above: jump up */
    } else if (!c->on_ground && adx < 14 && dy > 10) {
        in = J_DOWN | J_B;
    } else if (c->on_ground && adx > 44 && dy > -12 && dy < 12 && (r & 3) == 0 && !projs[1].on) {
        in = J_DOWN | J_B | toward;
    } else {
        in = toward;
        if (c->on_ground) {
            if (dy < -20 && (r & 1)) in |= J_A;
            else if (dy > 20 && plat_soft[c->plat] && adx < 40) in = J_DOWN | J_A;
            /* don't follow the player off the edge */
            if (c->plat == 0 && ((cx < 32 && toward == J_LEFT) || (cx > 128 && toward == J_RIGHT)))
                in &= ~toward;
        } else if (dy < -10 && c->vy > 0 && c->jumps && (r & 1)) {
            in |= J_A;
        }
        cpu_timer = 3;
    }

    if ((in & J_B) && !(in & J_DOWN)) c->prev &= ~J_B;
    cpu_hold = in & ~(J_A | J_B | J_UP);
    if (in & (J_B | J_A)) cpu_hold &= ~J_DOWN; /* only hold down for shielding */
    return in;
}

/* ------------------------------------------------------------ rendering */
static void draw_fighter(uint8_t i) {
    Fighter *f = &fs[i];
    uint8_t fr = FR_IDLE, prop, base, flipy = 0;
    int16_t sx, sy;

    if (f->action == ACT_DEAD || (f->invuln && (frame_count & 4))) {
        move_sprite(OAM_FIGHTER(i), 0, 0);
        move_sprite(OAM_FIGHTER(i) + 1, 0, 0);
        move_sprite(OAM_BUBBLE(i), 0, 0);
        move_sprite(OAM_BUBBLE(i) + 1, 0, 0);
        move_sprite(OAM_ARROW(i), 0, 0);
        return;
    }

    switch (f->action) {
    case ACT_STUN:
        if (f->tumble) { fr = FR_IDLE; flipy = 1; }
        else fr = FR_JUMP;
        break;
    case ACT_ATTACK:
        fr = moves[f->move].frame;
        break;
    case ACT_SHIELD:
        fr = FR_SHIELD;
        break;
    default:
        if (!f->on_ground) fr = FR_JUMP;
        else if (f->vx > 6 || f->vx < -6) fr = (frame_count & 8) ? FR_WALK : FR_IDLE;
        else fr = FR_IDLE;
    }

    sx = TOPX(f->x);
    sy = TOPX(f->y);
    if (hitstop && shaker == i) sx += (frame_count & 1) ? 1 : -1;

    prop = (i ? S_PALETTE : 0) | (flipy ? S_FLIPY : 0);
    put_fighter_sprite(OAM_FIGHTER(i), f->def, fr, f->facing, prop, sx, sy);

    /* shield bubble */
    if (f->action == ACT_SHIELD && sx >= 0 && sx < 168) {
        base = SPR_BUBBLE;
        set_sprite_tile(OAM_BUBBLE(i), base);
        set_sprite_tile(OAM_BUBBLE(i) + 1, base + 2);
        set_sprite_prop(OAM_BUBBLE(i), 0);
        set_sprite_prop(OAM_BUBBLE(i) + 1, 0);
        /* bubble shrinks visually by blinking when weak */
        if (f->shield < 40 && (frame_count & 2)) {
            move_sprite(OAM_BUBBLE(i), 0, 0);
            move_sprite(OAM_BUBBLE(i) + 1, 0, 0);
        } else {
            move_sprite(OAM_BUBBLE(i), (uint8_t)sx, (uint8_t)sy);
            move_sprite(OAM_BUBBLE(i) + 1, (uint8_t)(sx + 8), (uint8_t)sy);
        }
    } else {
        move_sprite(OAM_BUBBLE(i), 0, 0);
        move_sprite(OAM_BUBBLE(i) + 1, 0, 0);
    }

    /* off-screen (above) indicator */
    if (sy < 4 && sx >= 4 && sx < 164) {
        set_sprite_tile(OAM_ARROW(i), SPR_ARROW);
        set_sprite_prop(OAM_ARROW(i), i ? S_PALETTE : 0);
        move_sprite(OAM_ARROW(i), (uint8_t)(sx + 4), 16);
    } else {
        move_sprite(OAM_ARROW(i), 0, 0);
    }
}

static void render(void) {
    uint8_t i;
    draw_fighter(0);
    draw_fighter(1);
    for (i = 0; i < 2; i++) {
        Proj *p = &projs[i];
        if (p->on) {
            int16_t px = TOPX(p->x), py = TOPX(p->y);
            set_sprite_tile(OAM_PROJ(i), SPR_PROJ + fs[i].def * 2);
            set_sprite_prop(OAM_PROJ(i), (i ? S_PALETTE : 0) | (p->vx < 0 ? S_FLIPX : 0));
            if (px > -4 && px < 164 && py > -4 && py < 156)
                move_sprite(OAM_PROJ(i), (uint8_t)(px + 4), (uint8_t)(py + 12));
            else
                move_sprite(OAM_PROJ(i), 0, 0);
        } else {
            move_sprite(OAM_PROJ(i), 0, 0);
        }
    }
    if (spark_t && spark_x > 0 && spark_x < 168 && spark_y > -8 && spark_y < 150) {
        spark_t--;
        set_sprite_tile(OAM_SPARK, SPR_SPARK);
        set_sprite_tile(OAM_SPARK + 1, SPR_SPARK + 2);
        set_sprite_prop(OAM_SPARK, 0);
        set_sprite_prop(OAM_SPARK + 1, 0);
        move_sprite(OAM_SPARK, (uint8_t)spark_x, (uint8_t)(spark_y + 8));
        move_sprite(OAM_SPARK + 1, (uint8_t)(spark_x + 8), (uint8_t)(spark_y + 8));
    } else {
        spark_t = 0;
        move_sprite(OAM_SPARK, 0, 0);
        move_sprite(OAM_SPARK + 1, 0, 0);
    }
}

static void screen_effects(void) {
    if (flash) {
        flash--;
        BGP_REG = (flash & 2) ? 0x1B : 0xE4;
    } else {
        BGP_REG = 0xE4;
    }
    if (shake) {
        shake--;
        move_bkg(0, (shake & 2) ? 2 : (uint8_t)-2);
        if (!shake) move_bkg(0, 0);
    }
}

/* --------------------------------------------------------------- screens */
static void title_screen(void) {
    uint8_t t = 0, seed = 0;
    DISPLAY_OFF;
    hide_all_sprites();
    move_bkg(0, 0);
    set_bkg_tiles(0, 0, 20, 18, title_map);
    DISPLAY_ON;
    put_fighter_sprite(0, 0, FR_IDLE, 0, 0, 52, 104);
    put_fighter_sprite(2, 1, FR_IDLE, 0, 0, 80, 104);
    put_fighter_sprite(4, 2, FR_IDLE, 1, 0, 108, 104);
    keys = joypad();
    while (1) {
        wait_vbl_done();
        t++;
        seed += 7;
        /* little idle animation: fighters hop in turn */
        put_fighter_sprite(0, 0, (t & 64) ? FR_JAB : FR_IDLE, 0, 0, 52, 104);
        put_fighter_sprite(4, 2, ((t + 32) & 64) ? FR_JUMP : FR_IDLE, 1, 0, 108,
                           ((t + 32) & 64) ? 96 : 104);
        put_fighter_sprite(2, 1, ((t + 16) & 64) ? FR_UP : FR_IDLE, 0, 0, 80, 104);
        if ((t & 31) == 0) text(4, 16, (t & 32) ? "           " : "PRESS START");
        if (read_pressed() & (J_START | J_A)) {
            initrand(((uint16_t)DIV_REG << 8) | (uint8_t)(seed ^ t));
            sfx_blip();
            return;
        }
    }
}

static void setup_draw(uint8_t cursor) {
    uint8_t i;
    for (i = 0; i < 4; i++) text(1, 4 + i * 3, cursor == i ? ">" : " ");
    text(3, 4, "1P");
    text(7, 4, "<");
    text(8, 4, fnames[sel_fighter[0]]);
    text(12, 4, ">");
    text(8, 5, fdesc[sel_fighter[0]]);
    text(3, 7, "CPU");
    text(7, 7, "<");
    text(8, 7, fnames[sel_fighter[1]]);
    text(12, 7, ">");
    text(8, 8, fdesc[sel_fighter[1]]);
    text(3, 10, "LEVEL <");
    text(11, 10, level_names[cpu_level]);
    text(17, 10, ">");
    text(3, 13, "STOCK <");
    number3(10, 13, stock_setting);
    text(10, 13, "  ");
    text(13, 13, ">");
    put_fighter_sprite(0, sel_fighter[0], FR_IDLE, 1, 0, 140, 48);
    put_fighter_sprite(2, sel_fighter[1], FR_IDLE, 1, S_PALETTE, 140, 72);
}

static void setup_screen(void) {
    uint8_t cursor = 0, pr;
    DISPLAY_OFF;
    hide_all_sprites();
    move_bkg(0, 0);
    fill_bkg_rect(0, 0, 20, 18, T_BLANK);
    text(4, 1, "MATCH  SETUP");
    fill_bkg_rect(0, 2, 20, 1, T_BAR);
    text(0, 15, "A:JUMP  B:ATTACK");
    text(0, 16, "DOWN:SHIELD +B:SHOT");
    text(0, 17, "START: FIGHT!");
    setup_draw(cursor);
    DISPLAY_ON;
    keys = joypad();
    while (1) {
        wait_vbl_done();
        pr = read_pressed();
        if (pr & J_START) {
            sfx_blip();
            return;
        }
        if (pr & J_UP) cursor = (cursor + 3) & 3;
        if (pr & J_DOWN) cursor = (cursor + 1) & 3;
        if (pr & (J_LEFT | J_RIGHT | J_A)) {
            uint8_t back = (pr & J_LEFT) != 0;
            switch (cursor) {
            case 0:
            case 1:
                sel_fighter[cursor] = back ? (sel_fighter[cursor] + NUM_FIGHTERS - 1) % NUM_FIGHTERS
                                           : (sel_fighter[cursor] + 1) % NUM_FIGHTERS;
                break;
            case 2:
                cpu_level = back ? (cpu_level + 2) % 3 : (cpu_level + 1) % 3;
                break;
            case 3:
                stock_setting = back ? (stock_setting == 1 ? 5 : stock_setting - 1)
                                     : (stock_setting == 5 ? 1 : stock_setting + 1);
                break;
            }
        }
        if (pr & (J_UP | J_DOWN | J_LEFT | J_RIGHT | J_A)) {
            sfx_blip();
            setup_draw(cursor);
        }
    }
}

static void pause_game(void) {
    text(7, 3, "PAUSED");
    while (1) {
        wait_vbl_done();
        if (read_pressed() & J_START) break;
    }
    restore_row(3);
}

/* Returns the winner: 0 = player, 1 = CPU. */
static uint8_t play_match(void) {
    uint8_t i, end_timer = 0, winner = 0, pr;

    DISPLAY_OFF;
    hide_all_sprites();
    move_bkg(0, 0);
    set_bkg_tiles(0, 0, 20, 18, stage_map);
    init_fighter(0, sel_fighter[0]);
    init_fighter(1, sel_fighter[1]);
    hitstop = shake = flash = spark_t = 0;
    cpu_timer = 30;
    cpu_hold = 0;
    draw_hud();
    render();
    DISPLAY_ON;

    /* countdown */
    text(7, 3, "READY?");
    for (i = 0; i < 70; i++) {
        wait_vbl_done();
        frame_count++;
        render();
    }
    restore_row(3);
    text(8, 3, "GO!");
    sfx_blip();
    keys = joypad();

    i = 40; /* frames until "GO!" disappears */
    while (1) {
        wait_vbl_done();
        frame_count++;
        if (i && --i == 0) restore_row(3);

        pr = read_pressed();
        if ((pr & J_START) && !end_timer) {
            pause_game();
            keys = joypad();
        }

        screen_effects();

        if (hitstop) {
            hitstop--;
            render();
            continue;
        }

        fs[0].in = end_timer ? 0 : (keys & (J_LEFT | J_RIGHT | J_UP | J_DOWN | J_A | J_B));
        fs[1].in = end_timer ? 0 : cpu_input();
        update_fighter(0);
        update_fighter(1);
        push_apart();
        check_attack(0);
        check_attack(1);
        update_projs();
        if (hud_dirty) draw_hud();
        render();

        if (end_timer) {
            if (--end_timer == 0) {
                move_bkg(0, 0);
                BGP_REG = 0xE4;
                return winner;
            }
        } else if ((fs[0].stocks == 0 && fs[0].action == ACT_DEAD) ||
                   (fs[1].stocks == 0 && fs[1].action == ACT_DEAD)) {
            winner = fs[0].stocks ? 0 : 1;
            end_timer = 150;
            text(7, 3, "GAME!");
        }
    }
}

static void results_screen(uint8_t winner) {
    uint8_t t = 0;
    DISPLAY_OFF;
    hide_all_sprites();
    fill_bkg_rect(0, 0, 20, 18, T_BLANK);
    fill_bkg_rect(0, 2, 20, 1, T_BAR);
    fill_bkg_rect(0, 12, 20, 1, T_BAR);
    text(winner ? 5 : 6, 4, winner ? "CPU WINS!" : "1P WINS!");
    text(7, 6, fnames[fs[winner].def]);
    text(3, 14, "PRESS START");
    DISPLAY_ON;
    keys = joypad();
    while (1) {
        wait_vbl_done();
        t++;
        put_fighter_sprite(0, fs[winner].def, (t & 32) ? FR_UP : FR_IDLE, 0,
                           winner ? S_PALETTE : 0, 84, 96);
        put_fighter_sprite(2, fs[winner ^ 1].def, FR_SHIELD, 1,
                           winner ? 0 : S_PALETTE, 120, 96);
        if (read_pressed() & J_START) {
            sfx_blip();
            return;
        }
    }
}

void main(void) {
    DISPLAY_OFF;
    SPRITES_8x16;
    set_bkg_data(0, BG_TILE_COUNT, bg_tile_data);
    set_sprite_data(SPR_TILE_BASE, SPR_TILE_COUNT, spr_tile_data);
    BGP_REG = 0xE4;
    OBP0_REG = 0xE4;
    OBP1_REG = 0xD8; /* CPU palette: light and dark swapped */
    sound_init();
    SHOW_BKG;
    SHOW_SPRITES;
    DISPLAY_ON;

    title_screen();
    while (1) {
        setup_screen();
        results_screen(play_match());
    }
}
