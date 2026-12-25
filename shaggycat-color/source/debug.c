#pragma bank 17
#include "game.h"
static void rowout(u8 y, u8 *b) { memcpy(line, b, 20); cells(0, y, 20); }
#define ROWOUT(y, b) rowout(y, b)
#define HERE(e) 1
#include "../../shaggycat/source/debug.h"
void debughelp(void) BANKED {
    theme = 0; clean(); text(4, 1, "DEBUG MODE ON"); text(1, 3, "UP AND A"); text(3, 4, "FLY, OR STOP"); text(1, 5, "WHILE FLYING"); text(3, 6, "A  NEXT THING"); text(3, 7, "B  PUT IT DOWN");
    text(1, 8, "DOWN AND B"); text(3, 9, "NEXT STAGE"); text(1, 10, "UP AND B"); text(3, 11, "STAGE BEFORE"); show(); do frame(); while (!(down & (J_START | J_A))); fade_out();
}
void skipto(void) BANKED { if (skip == 1) stage = stage == BOSS ? 0 : stage + 1; else stage = stage ? stage - 1 : BOSS; check = gold = 0; theme = THEME[stage >> 1]; }
