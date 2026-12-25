// Debug mode of the 3D games, for looking at everything quickly: the secret code on the title switches it on.
// The cat flies through walls and nothing hurts him, things are put down where he is, and one gets to the next place at once. Without hardware, like the rules.
int dbg_on, dbg_fly, dbg_skip, dbg_new;
static const struct { uint8_t t, a, b; const char *n; } DT[] = {
    { O_FISH, 0, 0, "FISH" }, { O_BLUE, 0, 0, "BLUE FISH" }, { O_BOX, 1, 0, "BOX: FISH" }, { O_BOX, 1, 2, "BOX: MILK" }, { O_BOX, 1, 3, "BOX: TUNA" }, { O_MILK, 0, 0, "MILK" }, { O_TUNA, 0, 0, "TUNA: BIG CAT" }, { O_CRATE, 1, 0, "CRATE" }, { O_SPRING, 0, 0, "SPRING" }, { O_CRUMB, 0, 0, "CRUMBLING BOARD" },
    { O_MOUSE, 0, 0, "MOUSE" }, { O_CROW, 0, 0, "BIRD" }, { O_ROBO, 0, 0, "ROBOT" }, { O_SPIDER, 0, 0, "SPIDER" }, { O_DOG, 0, 0, "DOG" }, { O_CRAB, 0, 0, "CRAB" }, { O_PUFFER, 0, 0, "PUFFER FISH" }, { O_FROG, 0, 0, "FROG" }, { O_BAT, 0, 0, "BAT" }, { O_NONE, 0, 0, "ERASER" },
};
#define NDT ((int)(sizeof DT / sizeof *DT))
static int dthing, dspd;
static const Thing *like(int t) { for (int i = 0; i < W->nthing; i++) if (TH[i].t == t) return TH + i; return 0; }
static int offered(int i) { return DT[i].t < O_MOUSE || like(DT[i].t); }      // of the enemies only those who live in this place: the others are not in memory
void dbg_do(int k) {                                                       // 1 flying on or off, 2 the next thing, 3 put it down, 4 the next place, 5 the place before
    if (!dbg_on) return; if (k == 4 || k == 5) { dbg_skip = k == 4 ? 1 : -1; return; }
    if (g.act == A_DEAD || g.act == A_WIN || g.act == A_ENTER) return;
    if (k == 1) { dbg_fly = !dbg_fly; dbg_new = 240; g.vx = g.vy = g.vz = g.spd = dspd = 0; g.ground = 0; g.rideo = -1; g.swipe = g.crouch = 0; g.kind = J_FALL; act(A_AIR); sfx(dbg_fly ? S_POWER : S_DOWN); return; }
    if (!dbg_fly) return; if (k == 2) { do dthing = (dthing + 1) % NDT; while (!offered(dthing)); sfx(S_COUNT); return; }
    int t = DT[dthing].t, x = g.x + mq(sn(g.face), U(1.9)), z = g.z + mq(cs(g.face), U(1.9)), y = g.y;
    if (!t) { Obj *b = 0; int bd = U(3.5); for (Obj *o = ob; o < ob + nob; o++) if (o->t && (o->t <= O_BLUE || o->t == O_BOX || o->t == O_CRATE || o->t == O_SPRING || o->t == O_MILK || o->t == O_TUNA || o->t == O_CRUMB || o->t == O_USED || o->t >= O_MOUSE)) { int d = hyp(o->x - x, o->z - z) + ABS_(o->y - y); if (d < bd) bd = d, b = o; } if (b) spark(P_DUST, b->x, b->y + U(.4), b->z, 6, 0), b->t = O_NONE, sfx(S_BOOM); else sfx(S_BUMP); return; }
    int f = floor_at(x, y + U(1), z, 0); if (t == O_FISH) y += U(.5); else if (t == O_BLUE) y += U(.6), g.nblue++; else if (f > NOFLOOR && t != O_BOX && t != O_CRUMB && t != O_CROW && t != O_BAT && t != O_PUFFER) y = f;
    Obj *o = newobj(t, x, y, z); if (!o) { sfx(S_BUMP); return; } const Thing *l = like(t); if (l && t != O_BOX) o->a = l->a, o->b = l->b, o->c = l->c, o->d = l->d; if (t == O_BOX || t == O_CRATE) o->a = DT[dthing].a, o->b = DT[dthing].b; o->yaw = wrap(g.face + 16384); sfx(S_ITEM);
}
void dbg_keys(void) {                                                      // for games with buttons: L held with A, B or Y; and in the air A and SELECT
    if (!dbg_on) return; if (keys & K_L) { if (KD_ & K_A) dbg_do(1); else if (KD_ & K_B) dbg_do(4); else if (KD_ & K_Y) dbg_do(5); keys &= ~(K_A | K_B | K_Y); KD_ &= ~(K_A | K_B | K_Y); } else if (dbg_fly) { if (KD_ & K_A) dbg_do(2); else if (KD_ & K_SEL) dbg_do(3); }
}
static void flying(void) {
    int h, s = stick(&h), top = s ? mq(1500, stickm) : 0; g.tick++; g.tm = 3; g.hp = 5; g.inv = 0; if (g.shake) g.shake--; if (g.enter < 0) g.enter++; dspd += CL(top - dspd, -260, 45); if (dspd > 0 && top) dspd = MAX_(dspd, MIN_(top, 420));
    if (s) g.face = turn(g.face, h, 2600); g.vx = mq(sn(g.face), dspd); g.vz = mq(cs(g.face), dspd); g.spd = dspd; int up = keys & K_B ? 520 : keys & K_R ? -520 : 0; g.x += g.vx; g.z += g.vz; if (W->lim[2] > W->lim[0]) g.x = CL(g.x, W->lim[0], W->lim[2]), g.z = CL(g.z, W->lim[1], W->lim[3]); g.y = CL(g.y + up, W->low + U(1), U(90)); g.act = A_AIR; g.kind = J_FALL; g.vy = 0; g.floory = g.y;
    things(); g.act = A_AIR; bits(); keys &= ~K_R; camera(0);
}
void dbg_text(char *a, char *b) { int n = 0; for (const char *s = DT[dthing].n; *s; s++) a[n++] = *s; a[n] = 0; int v[3] = { g.x >> 12, g.y >> 12, g.z >> 12 }; n = 0; for (int i = 0; i < 3; i++) { if (i) b[n++] = ' '; b[n++] = 'X' + i; int q = v[i]; if (q < 0) b[n++] = '-', q = -q; if (q > 99) b[n++] = '0' + q / 100 % 10; if (q > 9) b[n++] = '0' + q / 10 % 10; b[n++] = '0' + q % 10; } b[n] = 0; }
const char *dbg_hint(int n) {                                              // what the buttons do, for a while
    static const char *const T[2][4] = { { "L+A: FLY", "L+B: NEXT PLACE", "L+Y: PLACE BEFORE", 0 }, { "B: UP   R: DOWN", "A: NEXT THING", "SELECT: PUT IT DOWN", "L+A: STOP FLYING" } }; if (!dbg_on || !dbg_new) return 0; if (!n) dbg_new--; return T[dbg_fly][n];
}
