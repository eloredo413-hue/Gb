#pragma bank 11
#include "game.h"
// The living room, the first stage: a strip of furniture 64 tiles long goes by at half the speed. Each column of the map has four tiles of its own; every frame a list
// is made of the columns that show furniture now, or did a frame ago, and the blank copies those. Bare wall costs nothing.
static u8 page, todo[2][16 * 6], wasm[64], *was, fwas, *sw, sbit, sold, rn, rr[24]; static const u8 *sh_;
void room(void) BANKED {
    u8 n;
    was = (u8 *)(((u16)wasm + 31) & 0xffe0); memset(was, 0, 32); fwas = 255; sent = 1; runs = 0;
    for (n = 2; n < 6; n++) ROW[n] += 224 - 64;
    for (n = 7; n < 11; n++) ROW[16 + n] = 31;
    VBK_REG = 1; vmemset((u8 *)0x9000, 0, 2048); VBK_REG = 0;
}
static void scan(void) __naked {                                 // 21 columns: which show furniture now, or did -> rr: where runs start and stop, counted down from 21
__asm
    ld hl, #_sh_
    ld a, (hl+)
    ld d, (hl)
    ld e, a
    ld a, (_sbit)
    ld c, a
    ld hl, #_sw
    ld a, (hl+)
    ld h, (hl)
    ld l, a
    ld b, #21
    ; bare wall
1$: ld a, (de)
    inc de
    and a, c
    jr nz, 3$
    or a, (hl)
    jr nz, 4$
    inc l
    ld a, l
    and a, #31
    jr z, 6$
2$: dec b
    jr nz, 1$
    ret
6$: ld a, l
    sub a, #32
    ld l, a
    jr 2$
3$: call 20$
    jr 13$
4$: call 20$
    jr 14$
    ; furniture
11$: ld a, (de)
    inc de
    and a, c
    jr nz, 13$
    or a, (hl)
    jr nz, 14$
    call 20$
    inc l
    ld a, l
    and a, #31
    jr nz, 2$
    jr 6$
13$: ld (hl), #1
    jr 15$
14$: ld a, (_sold)
    ld (hl), a
15$: inc l
    ld a, l
    and a, #31
    jr z, 17$
16$: dec b
    jr nz, 11$
    jr 20$
17$: ld a, l
    sub a, #32
    ld l, a
    dec b
    jr z, 20$
    call 20$
    jr 1$
    ; note b
20$: push hl
    ld hl, #_rn
    ld a, (hl)
    inc (hl)
    add a, #<_rr
    ld l, a
    ld a, #>_rr
    adc a, #0
    ld h, a
    ld (hl), b
    pop hl
    ret
__endasm;
}
void furniture(void) BANKED {
    u16 n = (cam >> 1) - cam, f = (cam >> 2) - cam; u8 s = (u8)n & 7, i, j, k, c, a, z, m, p = page ^ 1, r = 0, *o = todo[p];
    k = (u8)(cam >> 3); c = (k + (u8)(n >> 3)) & 63; k &= 31;
    sbit = 1 << s; sold = !sent; sh_ = has + c; sw = was + k; rn = 0; scan(); s = 0x40 + (s << 3);
    // windows: eight columns that go round
    a = (u8)f & 7; j = (u8)(f >> 3) & 7; m = fhas[a]; for (i = j; i; i--) m = (m >> 1) | (m << 7);
    z = m; m |= fwas; fwas = sold ? m : z; a = 0x40 + (a << 1);
    for (i = 0; i < 8; ) {
        if (!(m & 1)) { m >>= 1; i++; continue; }
        z = i; do { m >>= 1; i++; } while ((m & 1) && ((i + j) & 7));
        n = (z + j) & 7; *o++ = FARL_B; *o++ = a + ((u8)n >> 2); *o++ = (u8)n << 6; *o++ = 0x8E + (z >> 2); *o++ = z << 6; *o++ = ((i - z) << 2) - 1; r++;
    }
    for (i = 0; i < rn; i += 2) {
        a = 21 - rr[i]; z = rr[i] - rr[i + 1]; j = (c + a) & 63; a = (k + a) & 31;
        while (z) {
            m = 32 - (j & 31); if (m > z) m = z;
            *o++ = j & 32 ? LONG1_B : LONG0_B; *o++ = s + ((j >> 2) & 7); *o++ = j << 6; *o++ = 0x90 + (a >> 2); *o++ = a << 6; *o++ = (m << 2) - 1; r++;
            z -= m; a += m; j = (j + m) & 63;
        }
    }
    CRITICAL { page = p; next_ = todo[p]; runs = r; sent = 0; }
}
