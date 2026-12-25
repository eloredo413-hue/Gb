// Debug mode, for the Game Boy and the Game Boy Color. The secret code on the title screen switches it on.
// UP + A: fly through everything, and back again. While flying: A takes the next thing, B puts it down.
// DOWN + B: the next stage, at once. UP + B: the one before.
u8 dbg, fly, skip; static u8 thing, held, seen, col, row_; static u16 camhi;
typedef struct { u8 b, e; const char *n; } Thing;                // a block, or something alive
static const Thing THING[] = { { B_FISH, 0, "FISH" }, { 0, E_MILK, "MILK" }, { 0, E_LIFE, "EXTRA LIFE" }, { B_BOX, 0, "FISH BOX" }, { B_MILK, 0, "MILK BOX" }, { B_LIFE, 0, "LIFE BOX" }, { B_CRATE, 0, "CRATE" },
    { B_BLOCK, 0, "BLOCK" }, { B_PLANK, 0, "PLANK" }, { B_SPRING, 0, "SPRING" }, { B_CRUMB, 0, "CRUMB BOARD" }, { B_SPIKES, 0, "SPIKES" }, { B_BELL, 0, "BELL" }, { B_EMPTY, 0, "ERASER" },
    { 0, E_MOUSE, "MOUSE" }, { 0, E_ROBO, "TIN MOUSE" }, { 0, E_CROW, "CROW" }, { 0, E_SPID, "SPIDER" }, { 0, E_DOG, "DOG" }, { 0, E_CRAB, "CRAB" }, { 0, E_FROG, "FROG" }, { 0, E_BAT, "BAT" } };
#define NTHING (sizeof THING / sizeof *THING)
static void board(void) {                                        // what is held, and where the cat is
    static u8 b[20]; u8 n; const char *s = THING[thing].n;
    memset(b, 0, 20); for (n = 1; *s; ) b[n++] = code(*s++); b[16] = code('F'); b[17] = code('L'); b[18] = code('Y'); ROWOUT(0, b);
    memset(b, 0, 20); b[1] = 28 + (stage >> 1); b[2] = code('-'); b[3] = stage == BOSS ? code('!') : 28 + (stage & 1);
    b[7] = code('X'); digits(b + 9, col, 3); b[14] = code('Y'); digits(b + 16, row_, 2); ROWOUT(1, b);
}
void debug(void) BANKED {
    u8 s, c, r; const Thing *t;
    if (down & J_A && keys & J_UP) { fly ^= 1; down &= ~(J_A | J_B); vx = vy = 0; ride = ground = swipe = 0; held = 0; seen = 0; camhi = cam; sfx(S_POWER); if (!fly) hudnew = 3; }
    else if (down & J_B && keys & (J_UP | J_DOWN)) { skip = keys & J_DOWN ? 1 : 2; return; }
    if (!fly) return;
    if (keys & (J_LEFT | J_RIGHT | J_UP | J_DOWN)) { if (held < 12) held++; } else held = 0;
    s = held < 12 ? 16 : 48;
    if (keys & J_RIGHT) { face = 0; px += s; if (px > end) px = end; } else if (keys & J_LEFT) { face = 1; if (px < s) px = 0; else px -= s; }
    if (keys & J_DOWN) { py += s; if (py > 112 << 4) py = 112 << 4; } else if (keys & J_UP) { py -= s; if (py < 0) py = 0; }
    X = px >> 4; Y = py >> 4; vx = vy = 0; ouch = 0; inv = 1; hearts = 3; hudnew = 0;
    c = (X + 8) >> 4; r = ((u8)Y + 8) >> 4; t = &THING[thing];
    if (down & J_A) { do { if (++thing == NTHING) thing = 0; } while (THING[thing].e && !HERE(THING[thing].e)); seen = 0; sfx(S_BUMP); }
    else if (down & J_B) {
        if (t->e) { if (HERE(t->e)) spawn(t->e, X, (u8)Y); } else put(c, t->b == B_BELL ? 5 : r, t->b);
        sfx(S_FISH);
    }
    if (cam > camhi) camhi = cam; else if (cam + 96 < camhi) { camhi = cam; memset(ent, 0, sizeof ent); memset(mov, 0, sizeof mov); next = list; }      /* flying back: everybody who lives there comes out again */
    if (!seen || c != col || r != row_) { seen = 1; col = c; row_ = r; board(); }
}
