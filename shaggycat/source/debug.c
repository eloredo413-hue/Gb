#pragma bank 5
#include "game.h"
#define ROWOUT(y, b) set_win_tiles(0, y, 20, 1, b)
#define HERE(e) tile[e]                                          // only the animals of this stage have their pictures loaded
#include "debug.h"
void debughelp(void) BANKED {
text(4, 1, "DEBUG MODE ON"); text(1, 4, "UP AND A"); text(3, 5, "FLY, OR STOP"); text(1, 7, "WHILE FLYING"); text(3, 8, "A  NEXT THING"); text(3, 9, "B  PUT IT DOWN");
    text(1, 11, "DOWN AND B"); text(3, 12, "NEXT STAGE"); text(1, 14, "UP AND B"); text(3, 15, "STAGE BEFORE");
}
