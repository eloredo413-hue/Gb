// Looks for things that stand in a wall or under the floor. stuck3d course.bin number
#include "../3d/source/g3.c"
#include <stdio.h>
#include <stdlib.h>
void sfx(int n) { (void)n; } void music(int n) { (void)n; }
int main(int c, char **a) {
    FILE *f = fopen(a[1], "rb"); static char d[900000]; if (c < 3 || !fread(d, 1, sizeof d, f)) return 1; course(d, atoi(a[2])); int bad = 0, n = 0;
    for (int i = 0; i < nob; i++) { Obj *o = ob + i; int t = o->t; if (!t || t == O_PORTAL || t == O_BOX || t == O_CRATE || t == O_SIGN || t == O_LIFT) continue; n++;
        int r = t == O_FISH || t == O_BLUE || t == O_MILK || t == O_TUNA ? U(.42) : t == O_GOLD ? U(.7) : t == O_BIG || t == O_KING ? U(1.6) : U(.55), y = o->y + (t <= O_GOLD ? 0 : U(.4)), x = o->x, z = o->z; walls(&x, y, &z, r); int m = hyp(x - o->x, z - o->z);
        if (m > U(.03)) printf("  course %s thing %d kind %d at %.1f %.1f %.1f is %.2f in a wall\n", a[2], i, t, o->x / 4096., o->y / 4096., o->z / 4096., m / 4096.), bad++; }
    printf("course %s: %d things, %d in walls\n", a[2], n, bad); return bad > 0; }
