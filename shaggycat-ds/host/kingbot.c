// Plays the Rat King with a few simple rules and random reactions: how often does an ordinary player win, and how long does it take?
#include "../new/source/game.h"
#include <stdio.h>
#include <stdlib.h>
void sfx(int n) {} void music(int n) {}
int main(int c, char **v) {
    int runs = c > 1 ? atoi(v[1]) : 400, slow = c > 2 ? atoi(v[2]) : 12, won = 0, drown = 0, late = 0, time_ = 0, left[9] = { 0 }, lost = 0; srand(5);
    for (int r = 0; r < runs; r++) {
        lives = 5; gold = 0; load_stage(BOSS); begin(); g.seed = rand() | 1; unsigned k = 0, prev = 0; int hold = 0, f;
        for (f = 0; f < 60 * 180 && !g.won && !g.dead; f++) {
            if (!hold--) {                                                    // looks every now and then, not in every picture
                hold = 3 + rand() % slow; int dx = g.kx + 32 - g.X - 8, a = abs(dx), away = dx > 0 ? K_LEFT : K_RIGHT, to = dx > 0 ? K_RIGHT : K_LEFT, edge = g.X < 44 ? K_RIGHT : g.X > 196 ? K_LEFT : 0; k = 0;
                if (g.kinv > 20 || g.kmode == K_LEAP || g.kmode == K_ROAR || g.kmode == K_COME) { k = a < 84 ? away : 0; if (edge && a > 50) k = edge; else if (edge) k = to | K_A | K_B; }      // keep away, or over him when cornered
                else if (a < 74 && g.ground) k = to | K_A | K_B; else k = to | (a > 100 ? K_B : 0);
                if (!g.ground) { k = (a > 14 ? to : 0) | (prev & K_A); if (g.vy > 0) k &= ~K_A; }
            }
            keys = k; down = k & ~prev; prev = k; step();
        }
        if (g.won) { won++; time_ += f; } else if (g.dead) { if (g.hearts > 0) drown++; else lost++; left[g.khp]++; } else late++;
    }
    printf("%d fights: won %d (%d s each), hearts gone %d, slid off %d, too long %d; hearts the king had left:", runs, won, won ? time_ / won / 60 : 0, lost, drown, late); for (int i = 0; i < 9; i++) printf(" %d", left[i]); printf("\n");
}
