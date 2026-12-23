// random play with deaths and bells, built with the address and undefined-behaviour checkers
#define TABLES
#include "../source/game.c"
#include <stdio.h>
Save sv; void sfx(int n) {} void music(int n) {}
static u32 rs; static u32 R(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
int main(int c, char **v) {
    rs = atoi(v[1]) * 7919 + 1; long n = 0, deaths = 0, wins = 0, bells = 0, high = 0, stuck = 0; extern long time(long *); long t0 = time(0);
    while (time(0) - t0 < atoi(v[2])) {
        stage = R() % NSTAGE; gold = 0; check = 0; lives = 5; tick = 0;
        for (int l = 0; l < 5; l++) {
            load_stage(stage); begin(); u32 k = 0, prev = 0; int hold = 0, up = 0, bk = check;
            for (int f = 0; f < 6000; f++) {
                if (!hold--) { hold = R() % 40; k = R() & 0xf3; if ((k & 48) == 48 || R() % 3) k = (k & ~48) | 16; }
                keys = k; down = k & ~prev; prev = k; step(); n++;
                if (Y < -120) high++; if (!ground && !ride) up++; else up = 0; if (up > 400 && !dead) { stuck++; up = 0; printf("no ground for long: stage %d x %d y %d vy %d\n", stage, X, Y, vy); }
                if (X < 0 || X > width * 16 || camy < 0 || camy > 16 || cam < 0) { printf("out: %d %d cam %d %d\n", X, Y, cam, camy); return 1; }
                if (dead || won) break;
            }
            if (check != bk) bells++; if (won) { wins++; break; } deaths++;
        }
    }
    printf("seed %s: %ldM steps, %ld deaths, %ld bells, %ld wins, very high %ld, stuck %ld\n", v[1], n / 1000000, deaths, bells, wins, high, stuck); return 0;
}
