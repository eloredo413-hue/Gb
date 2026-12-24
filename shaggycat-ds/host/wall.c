#include "../new/source/game.h"
#include <stdio.h>
void sfx(int n) {} void music(int n) {}
int main(void) { static const int T[2][2] = {
#if MAPW > 336
{ 0, 215 }, { 6, 199 }
#else
{ 0, 151 }, { 6, 151 }
#endif
};          // climb the shafts the way a player does: hold towards the wall, press A when he clings to it
    for (int q = 0; q < 2; q++) { load_stage(T[q][0]); g.check = 0; begin(); g.X = T[q][1] * 16; g.px = g.X << 4; g.Y = 208; g.cam = g.X - 100; g.next = 0; while (STAGES[stage].foes[g.next * 4 + 2] != 255) g.next++;
        unsigned prev = 0; int ok = 0, dir = K_RIGHT; for (int f = 0; f < 600 && !ok; f++) { unsigned k = 0; if (g.ground) { k = f > 8 ? K_A | dir : 0; } else { if (g.wall && !(prev & K_A)) { k = K_A | dir; dir = g.wall > 0 ? K_LEFT : K_RIGHT; } else if (g.wall) k = dir; else k = dir | (g.vy < 0 ? K_A : 0); } keys = k; down = k & ~prev; prev = k; step(); ok = gold != 0; if (g.dead) break; }
        printf("stage %d shaft: %s\n", stage, ok ? "gold reached" : "not reached"); gold = 0; } }
