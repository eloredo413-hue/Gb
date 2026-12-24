// Can every stage be won, and is every fish, box and golden fish within reach? A search that plays the real rules with bold guesses.
#include "../new/source/game.h"
#include <stdio.h>
#include <time.h>
void sfx(int n) {} void music(int n) {}
typedef struct { Game g; unsigned char map[MAPW * ROWS]; } Snap;
static void take(Snap *s) { s->g = g; memcpy(s->map, map, sizeof map); }
static void give(const Snap *s) { g = s->g; memcpy(map, s->map, sizeof map); memset(bit, 0, sizeof bit); }
static unsigned rs = 1; static unsigned R(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
#define N (MAPW * ROWS * 3)
static Snap *cell[N]; static unsigned short *path[N]; static int plen[N], vis[N], list[N]; static unsigned short cur[90000]; static unsigned char got[MAPW * ROWS];
#include <stdlib.h>
int main(int argc, char **argv) { int easy = getenv("EASY") != 0;
    int n = atoi(argv[1]), secs = argc > 2 ? atoi(argv[2]) : 20; lives = 5; rs = 77 + n; load_stage(n); begin();
    static unsigned char orig[MAPW * ROWS]; memcpy(orig, map, sizeof map); Snap *s0 = malloc(sizeof *s0); take(s0); cell[0] = s0; int nl = 1, won = 0, far = 0, hid = 0; list[0] = 0; long total = 0; time_t t0 = time(0); unsigned prev;
    while (time(0) - t0 < secs) for (int it = 0; it < 100; it++) {
        int a = list[R() % nl], b = list[R() % nl]; if (vis[b] < vis[a]) a = b; if (R() % 3 == 0) a = list[nl - 1 - R() % (nl < 12 ? nl : 12)];
        vis[a]++; give(cell[a]); int n0 = plen[a]; prev = n0 ? path[a][n0 - 1] : 0; unsigned k = 0; int hold = 0, len = 40 + R() % 160;
        for (int f = 0; f < len; f++) {
            if (!hold--) { hold = 2 + R() % 30; unsigned r = R(); k = (r & 7) < 5 ? K_RIGHT : (r & 7) < 7 ? K_LEFT : 0; if (g.hidden && r & 4096) k = K_LEFT; if (r & 24) k |= K_B; if (r & 96) k |= K_A; if (!(r & 0xf00)) k |= K_DOWN; if (!easy && g.wall && r & 1 << 20) k = (g.wall > 0 ? K_RIGHT : K_LEFT) | K_A; }
            cur[f] = k; keys = k; down = k & ~prev; prev = k; if (easy) { g.combo = 0; if (g.wall || g.wallt) down &= ~K_A, g.buffer = 0; if (!g.ground) keys &= ~K_DOWN, down &= ~K_DOWN; } step(); total++; if (easy && g.inv) break;      // easy: only plain jumps, and nobody may touch him
           
            for (int i = 0; i < chn; i++) if (map[chx[i] * ROWS + chy[i]] != orig[chx[i] * ROWS + chy[i]]) got[chx[i] * ROWS + chy[i]] = 1;
            if (g.dead || (g.hearts < 2 && stage != BOSS)) break;
            if (g.won) { if (!won) { won = time(0) - t0 + 1; if (argc > 3) { FILE *o = fopen(argv[3], "wb"); fwrite(path[a], 2, n0, o); fwrite(cur, 2, f + 1, o); fclose(o); return 0; } } break; }
            if (g.hidden) hid = 1;
            if (g.ground && !g.inv && !g.warpt && g.Y >= 0 && g.Y < 256) {
                int q = (g.X + 7 >> 4) * ROWS + (g.Y >> 4) + (g.mega ? 1 : 0) * MAPW * ROWS; if (stage == BOSS) q = (8 - g.khp) * 32 + g.hearts * 8 + (g.X >> 5);
                if (!cell[q]) { g.timer = 400; cell[q] = malloc(sizeof(Snap)); take(cell[q]); path[q] = malloc((n0 + f + 1) * 2); memcpy(path[q], path[a], n0 * 2); memcpy(path[q] + n0, cur, (f + 1) * 2); plen[q] = n0 + f + 1; list[nl++] = q; if (!g.hidden && g.X > far) far = g.X; }
            }
        }
    }
    int miss = 0, all = 0; char buf[8000] = ""; for (int i = 0; i < width * ROWS; i++) if (KINDS[orig[i]] & (FISHY | BOX)) { all++; if (!got[i]) { miss++; if (miss < 40) sprintf(buf + strlen(buf), " (%d,%d%s)", i / ROWS, i % ROWS, orig[i] == B_GOLD ? " GOLD" : KINDS[orig[i]] & BOX ? " box" : ""); } }
    printf("stage %d: %s, reached %d of %d%s, %d things, %d not reached%s, %ldM steps\n", n, won ? "WON" : "not won", far / 16, STAGES[n].w, STAGES[n].all > STAGES[n].w ? hid ? ", hidden room found" : ", HIDDEN ROOM NOT FOUND" : "", all, miss, buf, total / 1000000); return 0;
}
