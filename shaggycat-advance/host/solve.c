// Can every stage be won, and is every fish, box and golden fish within reach? A search that plays the real rules with bold guesses.
#define TABLES
#include "../source/game.c"
Save sv; void sfx(int n) {} void music(int n) {}
typedef struct { Ent e[NE]; Mover m[2]; u8 map[256*ROWS]; int v[64]; const u8 *nx; u32 seed; char crb[sizeof cr]; } Snap;
#define VARS X_(px)X_(py)X_(vx)X_(vy)X_(X)X_(Y)X_(face)X_(ground)X_(dead)X_(won)X_(swipe)X_(pounce)X_(still)X_(anim)X_(ride)X_(cam)X_(camy)X_(inv)X_(hearts)X_(coyote)X_(buffer)X_(sprung)X_(tsub)X_(wasair)X_(look)X_(timer)X_(tick)X_(check)X_(gold)X_(fishes)X_(khp)X_(kx)X_(ky)X_(kv)X_(kd)X_(kt)X_(kinv)X_(kmode)X_(kmt)X_(rage)X_(boing)X_(spx)X_(spy)X_(shake)X_(score)X_(lives)X_(tilt)X_(squash)X_(tiltv)
static void take(Snap *s) { int i = 0; memcpy(s->e, ent, sizeof ent); memcpy(s->m, mov, sizeof mov); memcpy(s->map, map, sizeof map); memcpy(s->crb, cr, sizeof cr); s->nx = next; s->seed = seed;
#define X_(q) s->v[i++] = q;
VARS }
#undef X_
static void give(const Snap *s) { int i = 0; memcpy(ent, s->e, sizeof ent); memcpy(mov, s->m, sizeof mov); memcpy(map, s->map, sizeof map); memcpy(cr, s->crb, sizeof cr); next = s->nx; seed = s->seed;
#define X_(q) q = s->v[i++];
VARS }
#undef X_
#include <stdio.h>
static u32 rs = 1; static u32 R(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
#define CELLW 256
static Snap *cell[CELLW * ROWS]; static u16 *path[CELLW * ROWS]; static int plen[CELLW * ROWS]; static u16 cur[60000]; static int vis[CELLW * ROWS]; static u8 got[256 * ROWS + ROWS];
int main(int argc, char **argv) {
    int n = atoi(argv[1]), secs = argc > 2 ? atoi(argv[2]) : 20; gold = 0; lives = 5; load_stage(n); check = 0; begin();
    static u8 orig[256 * ROWS]; memcpy(orig, map, sizeof map);
    Snap *s0 = malloc(sizeof *s0); take(s0); int c0 = (X + 7 >> 4) * ROWS + (Y >> 4); cell[c0] = s0; int list[CELLW * ROWS], nl = 1; list[0] = c0; int wonat = 0, far = 0; long total = 0; time_t_: ;
    extern long time(long *); long t0 = time(0); static u32 prev; prev = 0;
    while (time(0) - t0 < secs) for (int it = 0; it < 300; it++) {
        int a = list[R() % nl], b = list[R() % nl]; if (vis[b] < vis[a]) a = b; if (R() % 3 == 0) { int q = list[nl - 1 - R() % (nl < 12 ? nl : 12)]; a = q; }
        vis[a]++; give(cell[a]); int n0 = plen[a]; prev = keys = n0 ? path[a][n0 - 1] : 0; u32 k = 0; int hold = 0, len = 40 + R() % 160;
        for (int f = 0; f < len; f++) {
            if (!hold--) { hold = 2 + R() % 34; u32 r = R(); k = (r & 7) < 5 ? K_RIGHT : (r & 7) < 7 ? K_LEFT : 0; if (r & 8 || r & 16) k |= K_B; if (r & 96) k |= K_A; if (!(r & 0xf00)) k |= K_DOWN; }
            cur[f] = k; keys = k; down = k & ~prev; prev = k; step(); total++;
            for (int i = 0; i < chn; i++) for (int j = 0; j < ROWS; j++) if (map[chx[i] * ROWS + j] != orig[chx[i] * ROWS + j]) got[chx[i] * ROWS + j] = 1;
            if (dead || (hearts < 2 && stage != BOSS)) break; if (won) { if (!wonat) { wonat = time(0) - t0 + 1; if (argc > 3) { FILE *o = fopen(argv[3], "wb"); fwrite(path[a], 2, n0, o); fwrite(cur, 2, f + 1, o); fclose(o); return 0; } } break; }
            if (ground && (!inv || (stage == BOSS && !khp)) && Y >= 0 && Y < 176) { int q = (X + 7 >> 4) * ROWS + (Y >> 4); if (stage == BOSS) q = (8 - khp) * 24 + hearts * 8 + (X >> 5); if (!cell[q]) { cell[q] = malloc(sizeof(Snap)); take(cell[q]); if (argc < 4) cell[q]->v[25] = 300; path[q] = malloc((n0 + f + 1) * 2); memcpy(path[q], path[a], n0 * 2); memcpy(path[q] + n0, cur, (f + 1) * 2); plen[q] = n0 + f + 1; list[nl++] = q; if (X > far) far = X; } }
        }
    }
    int miss = 0, all = 0; char buf[4000] = ""; for (int i = 0; i < width * ROWS; i++) { int k = KINDS[orig[i]]; if (k & (FISHY | BOX)) { all++; if (!got[i]) { miss++; if (miss < 30) sprintf(buf + strlen(buf), " (%d,%d%s)", i / ROWS, i % ROWS, orig[i] == B_GOLD ? " GOLD" : k & BOX ? " box" : ""); } } }
    printf("stage %d: %s, reached %d of %d, %d things, %d not reached%s, %ldM steps\n", n, wonat ? "WON" : "not won", far / 16, width, all, miss, buf, total / 1000000); return 0;
}
