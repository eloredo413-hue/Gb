// Machine layer: frames, banks, palettes, text, sound. Everything here lives in the fixed bank.
#define DEFINE_TABLES
#include "game.h"

Save sv;
u8 world, cgb, keys, down, tick, fadelvl;
u16 cpal[64];
char buf[96];
const u8 BIT[8] = { 1, 2, 4, 8, 16, 32, 64, 128 };
const s8 SINT[32] = { 0, 12, 24, 36, 45, 53, 59, 63, 64, 63, 59, 53, 45, 36, 24, 12, 0, -12, -24, -36, -45, -53, -59, -63, -64, -63, -59, -53, -45, -36, -24, -12 };
const char *const NAME[7] = { "VERDARA", "DUNETH", "GLACIUS", "MYCELIA", "PYROS", "AQUARIS", "STAR GATE" };
const char *const TAG[7] = { "The Garden World", "Sea of Sand", "The Frozen Crown", "The Glowing Mire", "Heart of Fire", "A Thousand Isles", "Waiting for shards" };

static u16 seed = 0x1234;
u8 rnd(void) { seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8; return (u8)seed; }
u8 bitcount(u8 v) { u8 n = 0; for (; v; v >>= 1) if (v & 1) n++; return n; }

// ------------------------------------------------------------------ frames and copying
void frame(void) {
    u8 k;
    vsync();
    tick++;
    k = joypad();
    down = k & ~keys;
    keys = k;
    seed += k;
}
void copy(u8 bank, u16 from, void *to, u16 n) { u8 b = CURRENT_BANK; SWITCH_ROM(bank); memcpy(to, (const void *)from, n); SWITCH_ROM(b); }
void vload(u8 bank, u16 from, u16 to, u16 n) { u8 b = CURRENT_BANK; SWITCH_ROM(bank); vmemcpy((void *)to, (const void *)from, n); SWITCH_ROM(b); }
void screen_off(void) { if (LCDC_REG & 0x80) { vsync(); display_off(); } }
void clear_sprites(u8 from) { u8 *p = (u8 *)shadow_OAM + (from << 2); for (; from < 40; from++, p += 4) *p = 0; }

// ------------------------------------------------------------------ palettes
static u16 fpal[64];
static const u8 DMGF[9] = { 0xe4, 0xf9, 0xfe, 0xff, 0xff, 0x90, 0x40, 0x00, 0x00 };
void fade(u8 lv) {
    fadelvl = lv;
    if (!cgb) { BGP_REG = OBP0_REG = OBP1_REG = DMGF[lv]; if (!lv) OBP0_REG = OBP1_REG = 0xe0; return; }
    if (!lv) memcpy(fpal, cpal, 128);
    else {
        u16 *a = cpal, *b = fpal; u8 n = 64, s = lv > 4 ? lv - 4 : lv;
        do {
            u16 c = *a++;
            if (lv > 4) c = ~c & 0x7fff;
            if (s == 1) c = (c >> 1 & 0x3def) + (c >> 2 & 0x1ce7); else if (s == 2) c = c >> 1 & 0x3def; else if (s == 3) c = c >> 2 & 0x1ce7; else c = 0;
            if (lv > 4) c = ~c & 0x7fff;
            *b++ = c;
        } while (--n);
    }
    vsync();
    set_bkg_palette(0, 8, fpal);
    set_sprite_palette(0, 8, fpal + 32);
}
void fade_out(u8 white) { u8 i; for (i = 1; i < 5; i++) { fade(white ? i + 4 : i); frame(); frame(); frame(); } }
void fade_in(u8 white) { u8 i; for (i = 4; i; i--) { fade(white ? i + 3 : i - 1 ? i - 1 : 0); frame(); frame(); frame(); } fade(0); }
void pal_load(u8 bank, u16 from, u8 first, u8 n) { copy(bank, from, cpal + (first << 2), n << 3); }

// ------------------------------------------------------------------ pictures
u8 picw, pich, picn;
void picture(u8 n, u8 x, u8 y, u8 tile0, u8 palf) {
    static u8 row[20];
    const Pic *p = &PICS[(u16)n * 2 + (cgb ? 0 : 1)];
    u8 b = CURRENT_BANK, bk = p->bank, i, j, np;
    const u8 *s = (const u8 *)p->addr;
    SWITCH_ROM(bk);
    picn = s[0]; picw = s[1]; pich = s[2]; np = s[3]; s += 4;
    memcpy(cpal + (palf << 2), s, np << 3); s += np << 3;
    for (j = 0; j < pich; j++, s += picw) { for (i = 0; i < picw; i++) row[i] = s[i] + tile0; set_bkg_tiles(x, y + j, picw, 1, row); }
    if (cgb) { VBK_REG = 1; for (j = 0; j < pich; j++, s += picw) { for (i = 0; i < picw; i++) row[i] = s[i] + palf; set_bkg_tiles(x, y + j, picw, 1, row); } VBK_REG = 0; } else s += (u16)picw * pich;
    if (tile0 < 128 && (u16)tile0 + picn > 128) { i = 128 - tile0; vmemcpy((void *)(0x9000 + ((u16)tile0 << 4)), s, (u16)i << 4); vmemcpy((void *)0x8800, s + ((u16)i << 4), (u16)(picn - i) << 4); }
    else vmemcpy((void *)(tile0 < 128 ? 0x9000 + ((u16)tile0 << 4) : 0x8000 + ((u16)tile0 << 4)), s, (u16)picn << 4);
    SWITCH_ROM(b);
}

// ------------------------------------------------------------------ text: letters get a tile when first used
static u8 glyph[56], ngl;
u8 textpal = 7;
void text_reset(void) { ngl = 0; }
static u8 letter(u8 c) {
    u8 i;
    for (i = 0; i < ngl; i++) if (glyph[i] == c) return TX0 + i;
    if (ngl == 56) ngl = 20;                                    // wrap round, keeping the oldest letters
    glyph[ngl] = c;
    vload(3, A_FONT + ((u16)(c - 32) << 4), 0x8000 + ((u16)(TX0 + ngl) << 4), 16);
    return TX0 + ngl++;
}
static u8 line[20];
static void put(u8 win, u8 x, u8 y, u8 n) {
    if (win) set_win_tiles(x, y, n, 1, line); else set_bkg_tiles(x, y, n, 1, line);
    if (cgb) {
        u8 i;
        for (i = 0; i < n; i++) line[i] = textpal;
        VBK_REG = 1;
        if (win) set_win_tiles(x, y, n, 1, line); else set_bkg_tiles(x, y, n, 1, line);
        VBK_REG = 0;
    }
}
void text(u8 win, u8 x, u8 y, const char *s) { u8 n = 0; while (*s && n < 20) line[n++] = letter(*s++); if (n) put(win, x, y, n); }
void number(u8 win, u8 x, u8 y, u16 v) {
    char d[4]; if (v > 999) v = 999;
    d[0] = '0' + v / 100; v %= 100; d[1] = '0' + (u8)v / 10; d[2] = '0' + (u8)v % 10; d[3] = 0;
    text(win, x, y, d);
}
void blank(u8 win, u8 x, u8 y, u8 w, u8 h) { u8 i, c = letter(' '); for (; h; h--, y++) { for (i = 0; i < w; i++) line[i] = c; put(win, x, y, w); } }
u8 wrap(u8 win, u8 x, u8 y, u8 w, const char *s) {
    char l[21]; u8 n, c, lines = 0;
    while (*s) {
        n = 0; c = 0;
        while (s[n] && n < w) { if (s[n] == ' ') c = n; n++; }
        if (!s[n] || s[n] == ' ') c = n;
        if (!c) c = n;
        for (n = 0; n < w; n++) l[n] = n < c ? s[n] : ' ';
        l[w] = 0;
        text(win, x, y + lines, l);
        s += c; if (*s == ' ') s++;
        lines++;
    }
    return lines;
}

// ------------------------------------------------------------------ saving
static u16 checksum(void) { u16 s = 0x5a5a; u8 *p = (u8 *)&sv, i; for (i = 0; i < sizeof sv - 2; i++) s = (s << 1 | s >> 15) ^ *p++; return s; }
void save_game(void) { sv.magic = 0x5d1f; sv.sum = checksum(); SWITCH_RAM(0); memcpy((void *)0xA000, &sv, sizeof sv); SWITCH_RAM(1); }
u8 load_game(void) { SWITCH_RAM(0); memcpy(&sv, (void *)0xA000, sizeof sv); SWITCH_RAM(1); return sv.magic == 0x5d1f && sv.sum == checksum(); }

// ------------------------------------------------------------------ sound: melody, arpeggio, bass and drums, with effects on top
static const u16 SONG[] = A_SONGS;
static u16 sptr, sbase; static u16 sleft, slen, swait, stempo; static u8 slead, splay = 255;
static u8 vib, vnote, duck1, duck4;                            // effects borrow channels 1 and 4
static const u8 WAVE[16] = { 0x02, 0x46, 0x8a, 0xce, 0xff, 0xff, 0xfe, 0xdc, 0xba, 0x98, 0x76, 0x54, 0x33, 0x22, 0x11, 0x00 };
// effects: steps of channel (1 or 4), length in frames, then NRx1..NRx4 or sweep
typedef struct { u8 len, sweep, duty, env; u16 f; } Beep;       // len|128: noise, f is the polynomial register; len 0 ends
static const Beep E_JUMP[] = { { 10, 0x25, 0x80, 0x82, 1300 }, { 0 } }, E_BLIP[] = { { 4, 0, 0x80, 0x61, 1900 }, { 0 } }, E_OK[] = { { 4, 0, 0x80, 0x81, 1849 }, { 8, 0, 0x80, 0x82, 1915 }, { 0 } },
    E_BACK[] = { { 4, 0, 0x80, 0x81, 1880 }, { 8, 0, 0x80, 0x82, 1798 }, { 0 } }, E_CRYS[] = { { 3, 0, 0x80, 0x81, 1923 }, { 3, 0, 0x80, 0x81, 1960 }, { 14, 0, 0x80, 0x82, 1982 }, { 0 } },
    E_SCAN[] = { { 3, 0, 0x40, 0x51, 1950 }, { 3, 0, 0x40, 0x51, 1960 }, { 0 } }, E_FOUND[] = { { 5, 0, 0x80, 0xa2, 1849 }, { 5, 0, 0x80, 0xa2, 1881 }, { 5, 0, 0x80, 0xa2, 1915 }, { 24, 0, 0x80, 0xa3, 1949 }, { 0 } },
    E_PYLON[] = { { 8, 0, 0x80, 0xa3, 1253 }, { 8, 0, 0x80, 0xa3, 1517 }, { 8, 0, 0x80, 0xa3, 1650 }, { 8, 0, 0x80, 0xa3, 1783 }, { 8, 0, 0x80, 0xb3, 1849 }, { 40, 0, 0x80, 0xc5, 1915 }, { 0 } },
    E_SHARD[] = { { 7, 0, 0x80, 0xb3, 1797 }, { 7, 0, 0x80, 0xb3, 1849 }, { 7, 0, 0x80, 0xb3, 1881 }, { 12, 0, 0x80, 0xc3, 1923 }, { 7, 0, 0x80, 0xb3, 1881 }, { 7, 0, 0x80, 0xb3, 1923 }, { 60, 0, 0x80, 0xd7, 1949 }, { 0 } },
    E_HURT[] = { { 128 + 4, 0, 0, 0xd1, 0x55 }, { 14, 0x3c, 0x40, 0xc2, 1300 }, { 0 } }, E_BOOST[] = { { 128 + 60, 0, 0, 0x2c, 0x44 }, { 128 + 50, 0, 0, 0xd5, 0x54 }, { 0 } }, E_LAND[] = { { 128 + 60, 0, 0, 0xc5, 0x64 }, { 0 } },
    E_PULSE[] = { { 16, 0x2b, 0x80, 0xd2, 1980 }, { 0 } }, E_DENY[] = { { 6, 0, 0x40, 0x91, 1379 }, { 12, 0, 0x40, 0x92, 1205 }, { 0 } }, E_JET[] = { { 128 + 6, 0, 0, 0x51, 0x43 }, { 0 } }, E_SPL[] = { { 128 + 22, 0, 0, 0x92, 0x33 }, { 0 } },
    E_GROWL[] = { { 5, 0x15, 0x40, 0xa1, 500 }, { 14, 0x1d, 0x40, 0xa2, 700 }, { 0 } };
static const Beep *const EFX[] = { E_JUMP, E_BLIP, E_OK, E_BACK, E_CRYS, E_SCAN, E_FOUND, E_PYLON, E_SHARD, E_HURT, E_BOOST, E_LAND, E_PULSE, E_DENY, E_JET, E_SPL, E_GROWL };
static const Beep *volatile ep; static u8 ewait;
static void bar(void) { LCDC_REG &= ~LCDCF_OBJON; }         // no sprites over the status bar
static void sound(void) {
    u8 b;
    LCDC_REG |= LCDCF_OBJON; LYC_REG = WY_REG - 1;
    if (duck1) duck1--;
    if (duck4) duck4--;
    if (ep) {
        if (ewait) ewait--;
        if (!ewait) {
            const Beep *e = ep;
            if (!e->len) ep = 0;
            else {
                ewait = e->len & 127;
                if (e->len & 128) { duck4 = ewait + 1; NR41_REG = 0; NR42_REG = e->env; NR43_REG = (u8)e->f; NR44_REG = 0x80; }
                else { duck1 = ewait + 1; NR10_REG = e->sweep; NR11_REG = e->duty; NR12_REG = e->env; NR13_REG = (u8)e->f; NR14_REG = 0x80 | (u8)(e->f >> 8); }
                ep = e + 1;
            }
        }
    }
    if (splay == 255) return;
    if (vnote && !duck1) {                                      // a little vibrato on long notes
        vib++;
        if (vib > 14) { u16 f = FREQ[vnote - 2] + ((vib & 4) ? 2 : 0); NR13_REG = (u8)f; NR14_REG = (u8)(f >> 8); }
    }
    if (swait > 256) { swait -= 256; return; }
    swait += stempo - 256;
    b = CURRENT_BANK;
    SWITCH_ROM(3);
    {
        const u8 *p = (const u8 *)sptr; u16 f;
        if (p[0] == 1) { vnote = 0; if (!duck1) { NR12_REG = 0; NR14_REG = 0x80; } }
        else if (p[0]) { vnote = p[0]; vib = 0; if (!duck1) { f = FREQ[vnote - 2]; NR10_REG = 0; NR11_REG = slead ? 0xc0 : 0x80; NR12_REG = slead == 1 ? 0x93 : slead ? 0x86 : 0x87; NR13_REG = (u8)f; NR14_REG = 0x80 | (u8)(f >> 8); } }
        if (p[1] > 1) { f = FREQ[p[1] - 2]; NR21_REG = 0x40; NR22_REG = 0x52; NR23_REG = (u8)f; NR24_REG = 0x80 | (u8)(f >> 8); }
        if (p[2] == 1) NR32_REG = 0;
        else if (p[2]) { f = FREQ[p[2] - 2]; NR30_REG = 0x80; NR32_REG = 0x20; NR33_REG = (u8)f; NR34_REG = 0x80 | (u8)(f >> 8); }
        if (p[3] && !duck4) { NR41_REG = 0; NR42_REG = p[3] == 1 ? 0x91 : p[3] == 2 ? 0x71 : 0x31; NR43_REG = p[3] == 1 ? 0x65 : p[3] == 2 ? 0x42 : 0x11; NR44_REG = 0x80; }
        sptr += 4;
        if (!--sleft) { sptr = sbase; sleft = slen; }
    }
    SWITCH_ROM(b);
}
void music(u8 n) {
    u8 h[6];
    if (n == splay) return;
    splay = 255;
    NR12_REG = NR22_REG = 0; NR14_REG = NR24_REG = 0x80; NR32_REG = 0; vnote = 0;
    if (n == 255) return;
    copy(3, SONG[n], h, 6);
    CRITICAL { stempo = h[0] | (u16)h[1] << 8; slen = sleft = h[2] | (u16)h[3] << 8; slead = h[4]; sptr = sbase = SONG[n] + 8; swait = 256; splay = n; }
}
void sfx(u8 n) { CRITICAL { ep = EFX[n]; ewait = 0; } }
void snd_init(void) {
    u8 i;
    NR52_REG = 0x80; NR50_REG = 0x77; NR51_REG = 0xde;          // arpeggio to the left, melody in the middle and right
    NR30_REG = 0;
    for (i = 0; i < 16; i++) ((volatile u8 *)0xFF30)[i] = WAVE[i];
    NR30_REG = 0x80; NR31_REG = 0;
    CRITICAL { add_VBL(sound); add_LCD(bar); STAT_REG = 0x40; }
    set_interrupts(VBL_IFLAG | LCD_IFLAG);
}

// ------------------------------------------------------------------ the journey
void main(void) {
    u8 to;
    cgb = _cpu == CGB_TYPE;
    if (cgb) cpu_fast();
    ENABLE_RAM;
    SWITCH_RAM(1);
    display_off();
    SPRITES_8x16;
    snd_init();
    memset(cpal, 0, sizeof cpal);
    enable_interrupts();
    while (1) {
        title();
        if (!sv.visited) { intro(); world = 0; sv.visited = 1; }
        else world = sv.where;
        while (1) {
            play();
            if (keys == 255) break;                             // left through the menu
            while (1) {
                to = star_map();
                flight(to);
                if (arrival(to)) break;
            }
            if (to == 6) { ending(); break; }
            world = to; sv.where = to; sv.visited |= BIT[to];
            save_game();
        }
    }
}
