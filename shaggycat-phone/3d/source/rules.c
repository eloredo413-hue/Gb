#include "../../../shaggycat-ds/3d/source/g3.c"
// for the phone's own lens (main.c): how far it may be from g.tx, g.ty, g.tz in the direction of heading cy and tilt cp, and how high it may look down from under a huge tree
int lens_room(int cy, int cp, int want) { int c = cs(cp), dx = mq(sn(cy), c), dy = sn(cp), dz = mq(cs(cy), c), k = blocked(g.tx, g.ty, g.tz, g.tx + mq(dx, want), g.ty + mq(dy, want), g.tz + mq(dz, want)); return crowns(MAX_(U(1.5), mq(want, k)), dx, dy, dz); }
int lens_lid(int cp, int d) { int lid = leaves(); return lid < 1 << 27 ? CL(at2(lid - g.ty, MAX_(d, U(1))), 60, cp) : cp; }
