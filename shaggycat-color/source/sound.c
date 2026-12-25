#include "game.h"
typedef struct { const u8 *p, *start; u8 left; } Ch;
static Ch ch[4]; static u8 playing = 255, tempo, cnt, once;
static const u8 *const SONG[NSONG][4] = {
#define X(n) { SONG##n##_0, SONG##n##_1, SONG##n##_2, SONG##n##_3 }
    X(0), X(1), X(2), X(3), X(4), X(5), X(6), X(7), X(8), X(9), X(10), X(11) };
static const u8 WAVE[16] = { 0x01, 0x35, 0x79, 0xbd, 0xef, 0xfe, 0xdb, 0x97, 0x53, 0x10, 0x01, 0x23, 0x45, 0x43, 0x21, 0x00 };
// effects: tones slide, noises just ring
typedef struct { u8 len, duty, env; u16 f; s8 slide; u8 nenv, npoly; } Fx;
static const Fx FX[] = {
    { 13, 0x80, 0xa2, 1500, 0, 0, 0 },        // jump: three notes of the chord that is being played
    { 10, 0x80, 0xc2, 1923, 0, 0, 0 },        // fish
    { 0, 0, 0, 0, 0, 0x91, 0x32 },            // swipe
    { 10, 0x40, 0xc2, 1400, -40, 0xa1, 0x43 },// hit
    { 24, 0x40, 0xd3, 1700, -36, 0xb2, 0x55 },// hurt
    { 6, 0x80, 0xa1, 900, 30, 0, 0 },         // bump
    { 26, 0x80, 0xc4, 1400, 24, 0, 0 },       // power up
    { 40, 0x80, 0xd7, 1600, 11, 0, 0 },       // extra life
    { 18, 0x40, 0xc3, 1000, 50, 0, 0 },       // spring
    { 30, 0x80, 0xd5, 1881, 0, 0, 0 },        // bell
    { 6, 0x00, 0xc1, 1950, 0, 0x81, 0x21 },   // clank
    { 40, 0x40, 0xe5, 700, -9, 0xf6, 0x66 },   // boom
    { 30, 0x80, 0xd5, 1797, 0, 0, 0 },        // golden fish
    { 0, 0, 0, 0, 0, 0xc4, 0x54 },            // splash
    { 2, 0x80, 0x71, 1700, 0, 0, 0 } };        // a letter
u8 mood; static u8 root, jn;                                       // root: the note the bass plays now
static u8 age, pan; static u16 mel;
static const Fx *fx; static u8 ft, nt; static u16 ff;
void snd_init(void) {
    u8 i;
    NR52_REG = 0x80; NR50_REG = 0x77; NR51_REG = 0xff;  NR30_REG = 0; NR10_REG = 0;
    for (i = 0; i < 16; i++) ((volatile u8 *)0xFF30)[i] = WAVE[i];
}
void music(u8 n) {
    u8 i, b;
    if (n == playing && n != 255 && !once) return;
    CRITICAL {
        playing = 255; mood = 1; root = 0; NR12_REG = 0; NR22_REG = 0; NR30_REG = 0; NR42_REG = 0;
        if (n != 255) {
            b = CURRENT_BANK; SWITCH_ROM(3);
            for (i = 0; i < 4; i++) { ch[i].start = SONG[n][i]; if (!i) { tempo = ch[0].start[0]; once = ch[0].start[1]; ch[0].start += 2; } ch[i].p = ch[i].start; ch[i].left = 1; }
            SWITCH_ROM(b);
            cnt = 1; playing = n;
        }
    }
}
void sfx(u8 n) {
    CRITICAL {
        const Fx *f = &FX[n];
        jn = root ? root : 1; while (jn < 28) jn += 12;            // jumps and fish sing in the chord of the moment
        if (f->len) { fx = f; ft = f->len; ff = f->f; NR11_REG = f->duty; NR12_REG = f->env; NR13_REG = (u8)ff; NR14_REG = 0x80 | (ff >> 8); }
        if (f->nenv) { nt = 14; NR42_REG = f->nenv; NR43_REG = f->npoly; NR44_REG = 0x80; }
    }
}
static u16 tone(u8 n) { u16 f; u8 b = CURRENT_BANK; SWITCH_ROM(3); while (n > 60) n -= 12; f = NOTE[n]; SWITCH_ROM(b); return f; }
void snd_tick(void) {
    u8 i, n, b; u16 f;
    if (nt) nt--;
    if (ft) {
        if (!--ft) NR12_REG = 0;
        else {
            ff += fx->slide;
            if (fx == &FX[S_JUMP] && !(ft & 3)) { ff = tone(ft == 12 ? jn : ft == 8 ? jn + 7 : jn + 12); NR14_REG = 0x80 | (ff >> 8); }
            if (fx == &FX[S_FISH] && (ft == 9 || ft == 5)) { ff = tone(ft == 9 ? jn + 19 : jn + 24); NR14_REG = 0x80 | (ff >> 8); }
            if (fx == &FX[S_GOLD] && !(ft & 3) && ft > 12) { ff += (2048 - ff) >> 2; NR14_REG = 0x80 | (ff >> 8); }
            NR13_REG = (u8)ff; NR14_REG = (ff >> 8) & 7;
        }
    }
    if (playing != 255 && !ft && mel) {                          // long notes sing
        if (age < 255) age++;
        if (age > 14) { f = mel + ((age & 8) ? 1 : 0) + ((age & 4) ? 1 : 0) - 1; NR13_REG = (u8)f; NR14_REG = (f >> 8) & 7; }
    }
    if (playing == 255 || --cnt) return;
    cnt = tempo;
    b = CURRENT_BANK; SWITCH_ROM(3);
    for (i = 0; i < 4; i++) {
        Ch *c = &ch[i];
        if (--c->left) { if (i == 3 && mood == 2 && c->left == 1 && !nt && playing != M_CLEAR) { NR42_REG = 0x31; NR43_REG = 0x10; NR44_REG = 0x80; } continue; }      // running: the hats go twice as fast
        n = *c->p;
        if (n == 255) {
            if (once) { playing = 255; NR30_REG = 0; NR22_REG = 0; break; }
            c->p = c->start; n = *c->p;
        }
        c->left = c->p[1]; c->p += 2;
        if (i == 3) {
            if (n && !nt && (mood || n == 1)) { NR42_REG = n == 1 ? 0xa1 : n == 2 ? 0x82 : 0x41; NR43_REG = n == 1 ? 0x64 : n == 2 ? 0x41 : 0x10; NR44_REG = 0x80; }
            continue;
        }
        f = NOTE[n];
        if (i == 0) { mel = f; age = 0; if (!ft) { if (n) { NR11_REG = 0x80; NR12_REG = 0xa4; NR13_REG = (u8)f; NR14_REG = 0x80 | (f >> 8); } else NR12_REG = 0; } }
        else if (i == 1) { if (n) { pan ^= 1; NR51_REG = pan ? 0xfd : 0xdf; NR21_REG = 0x40; NR22_REG = mood == 2 ? 0x83 : mood ? 0x63 : 0x43; NR23_REG = (u8)f; NR24_REG = 0x80 | (f >> 8); } else NR22_REG = 0; }
        else if (n) { root = n; NR30_REG = 0x80; NR32_REG = 0x20; NR33_REG = (u8)f; NR34_REG = 0x80 | (f >> 8); }
        else NR32_REG = 0;
    }
    SWITCH_ROM(b);
}
