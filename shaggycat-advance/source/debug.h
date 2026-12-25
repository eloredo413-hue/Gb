// Debug mode, for the Advance game and for New Shaggy Cat on the DS, the 3DS and the phones. The secret code on the title screen switches it on.
// UP + A: fly through everything, and stop flying. While flying: A takes the next thing, B puts it down.
// DOWN + B: the next stage, at once. UP + B: the one before.
// inv: nothing hurts him; with 7 left every version draws him (they leave him out now and then while it runs down).
// The rules that include this say what GS (the state), RIGHTMOST, LOWEST, BELLROW, FOEL (length of an enemy's entry) and FOEC (its column) are.
int dbg_on, dbg_fly, dbg_skip, dbg_new; static int thing, flown, camhi;
static const struct { unsigned char b, e; const char *n; } THING[] = { { B_FISH, 0, "FISH" }, { 0, E_MILK, "MILK" },
#ifdef E_BALLS
    { 0, E_YARN, "YARN" }, { 0, E_TUNA, "TUNA" },
#endif
    { 0, E_LIFE, "EXTRA LIFE" }, { B_BOX, 0, "FISH BOX" }, { B_MILK, 0, "MILK BOX" }, { B_LIFE, 0, "LIFE BOX" },
#ifdef E_BALLS
    { B_YARN, 0, "YARN BOX" }, { B_TUNA, 0, "TUNA BOX" }, { B_BRICK, 0, "BRICK" }, { B_PLANK, 0, "PLANK" }, { B_IRON, 0, "IRON" },
#else
    { B_USED, 0, "EMPTY BOX" },
#endif
    { B_CRATE, 0, "CRATE" }, { B_CRUMB, 0, "CRUMB BOARD" }, { B_SPRING, 0, "SPRING" }, { B_SPIKES, 0, "SPIKES" }, { B_BELL, 0, "BELL" }, { B_EMPTY, 0, "ERASER" },
    { 0, E_MOUSE, "MOUSE" }, { 0, E_ROBO, "TIN MOUSE" }, { 0, E_BIRD, "BIRD" }, { 0, E_SPID, "SPIDER" }, { 0, E_DOG, "DOG" }, { 0, E_CRAB, "CRAB" }, { 0, E_FROG, "FROG" }, { 0, E_BAT, "BAT" } };
#define NTHING ((int)(sizeof THING / sizeof *THING))
static int lives_here(int t) { if (!t || t >= E_MILK) return 1; for (const unsigned char *q = STAGES[stage].foes; q[FOEE] != 255; q += FOEL) if (q[2] == t) return 1; return 0; }      // only these have their pictures loaded
static void debug(void) {                                             // once a step, before the cat
    if (down & K_A && keys & K_UP) { dbg_fly ^= 1; dbg_new = 240; down &= ~(K_A | K_B); flown = 0; camhi = GS(cam); GS(buffer) = GS(coyote) = 0; if (!dbg_fly) GS(inv) = 60; sfx(S_POWER); }
    else if (down & K_B && keys & (K_UP | K_DOWN)) { dbg_skip = keys & K_DOWN ? 1 : -1; return; }
    if (dbg_new) dbg_new--;
    if (!dbg_fly) return;
    int s = flown < 14 ? 16 : flown < 60 ? 56 : 96, x = GS(px), y = GS(py);
    if (keys & (K_LEFT | K_RIGHT | K_UP | K_DOWN)) flown++; else flown = 0;
    if (keys & K_RIGHT) { GS(face) = 0; x += s; } else if (keys & K_LEFT) { GS(face) = 1; x -= s; }
    if (keys & K_DOWN) y += s; else if (keys & K_UP) y -= s;
    GS(px) = x = x < LEFTMOST ? LEFTMOST : x > RIGHTMOST ? RIGHTMOST : x; GS(py) = y = y < 0 ? 0 : y > LOWEST ? LOWEST : y; GS(X) = x >> 4; GS(Y) = y >> 4;
    GS(vx) = GS(vy) = GS(ground) = GS(ride) = GS(swipe) = GS(pounce) = GS(boing) = GS(still) = GS(wasair) = GS(skid) = GS(sprung) = 0; GS(inv) = 7; GS(hearts) = 3; GS(look) = 0; FREE;
    int c = (GS(X) + 8) >> 4, r = (GS(Y) + 8) >> 4;
    if (down & K_A) { do thing = (thing + 1) % NTHING; while (!lives_here(THING[thing].e)); sfx(S_COUNT); }
    else if (down & K_B) {
        if (!lives_here(THING[thing].e)) thing = 0;
        if (THING[thing].e) { Ent *e = spawn(THING[thing].e, GS(X) + (GS(face) ? -26 : 26), GS(Y)); if (e && THING[thing].e >= E_MILK) e->tm = 20; } else if (r < ROWS && c < width) put(c, THING[thing].b == B_BELL ? BELLROW : r, THING[thing].b);
        sfx(S_TYPE);
    }
    down = 0;
    if (GS(cam) > camhi) camhi = GS(cam); else if (GS(cam) < camhi - 96) {     // flying back: everybody who lives there comes out again
        camhi = GS(cam); memset(GS(ent), 0, sizeof GS(ent)); memset(GS(mov), 0, sizeof GS(mov)); REWIND; const unsigned char *q; while ((q = NEXTFOE)[FOEE] != 255 && FOEC(q) * 16 < GS(cam) - 16) FOESTEP;
    }
}
// what the screen has to say: what is held, and where he is
void dbg_text(char *a, char *b) {
    int c = (GS(X) + 8) >> 4, r = (GS(Y) + 8) >> 4; strcpy(a, THING[thing].n); char t[] = "1-1  X000 Y00"; t[0] += stage / 2; t[2] += stage & 1; if (stage == BOSS) t[2] = '!';
    t[6] += c / 100; t[7] += c / 10 % 10; t[8] += c % 10; t[11] += r / 10; t[12] += r % 10; strcpy(b, t);
}
const char *dbg_hint(int n) { static const char *const H[2][3] = { { "UP+A  FLY", "DOWN+B  NEXT STAGE", "UP+B  STAGE BEFORE" }, { "A  NEXT THING", "B  PUT IT DOWN", "UP+A  STOP FLYING" } }; return dbg_on && dbg_new ? H[dbg_fly][n] : 0; }      // for a few seconds, how it goes
