// Keeps the save inside the game's own file on the SD card of a SuperCard (SD, miniSD, microSD).
// The card's battery memory is only copied to SD by its menu, and lost with an empty battery; this needs neither.
//
// The ROM holds two marked, 512 byte aligned blocks. At the start we look for the file on the card that contains them and
// note where they lie. A save rewrites one of them, in turns, and only after reading back that the mark is there, so nothing
// else on the card can be touched: no file is made, moved or resized.
//
// This file runs from RAM with interrupts off, because the SD interface covers part of the cartridge while it is on.
// It must not call anything or use constants in the cartridge.
//
// Interface, as used by the open source DS drivers for this card (io_scsd by SaTa and Chishm):
// 09800000 command line (write: bit 7, read: bit 0), 09000000 data lines (write: bits 4-7, read: D0 at bit 8),
// 09100000 the same, four reads collect 16 bits. Every access of a halfword is one clock. 09FFFFFE switches it on.
#include <gba_types.h>
#include "sdsave.h"
#define CMD (*(vu16 *)0x09800000)
#define DAT (*(vu16 *)0x09000000)
#define DAT4 0x09100000
#define WAITCNT (*(vu16 *)0x04000204)
#define IME (*(vu16 *)0x04000208)
static u8 buf[512] __attribute__((aligned(4), section(".sbss")));
static u32 dirs[96] __attribute__((section(".sbss")));
static struct { u32 fat, data, root, lba[SD_SLOTS], fatsec; u32 bufsec; u16 rootn; u8 spc, f32, blk, ok; } d __attribute__((section(".sbss")));
static u16 oldwait, oldime;

static void mode(int m) { vu16 *r = (vu16 *)0x09fffffe; *r = 0xa55a; *r = 0xa55a; *r = m; *r = m; }
static void open_(void) { oldime = IME; IME = 0; oldwait = WAITCNT; WAITCNT = oldwait & ~0x401f; mode(3); }          // slowest timing for the interface
static void close_(void) { mode(1); WAITCNT = oldwait; IME = oldime; }                                               // the game's memory again, write protected
static void clocks(int n) { while (n--) (void)CMD; }

// send a command; resp: 0 none wanted, 1 short, 2 long. Gives the 32 bits of a short answer, or -1 in *err
static u32 command(int c, u32 arg, int resp, int *err) {
    u8 b[6] = { 0x40 | c, arg >> 24, arg >> 16, arg >> 8, arg, 0 };
    u32 crc = 0, v = 0;
    int e = 0;
    for (int i = 0; i < 5; i++) for (int k = 7; k >= 0; k--) { u32 t = (b[i] >> k ^ crc >> 6) & 1; crc = (crc << 1 & 127) ^ (t ? 9 : 0); }
    b[5] = crc << 1 | 1;
    clocks(8);
    for (int i = 0; i < 6; i++) for (int k = 7; k >= 0; k--) CMD = b[i] >> k & 1 ? 0xffff : 0;
    if (resp) {
        int n = 200;
        while (CMD & 1) if (!--n) { e = -1; goto out; }
        u32 h = 0;
        for (int i = 0; i < 7; i++) h = h << 1 | (CMD & 1);              // direction bit and command number
        if (resp == 2) clocks(128);
        else {
            for (int i = 0; i < 32; i++) v = v << 1 | (CMD & 1);
            clocks(8);
            if (c != 41 && h != (u32)c) e = -1;                          // that one answers without its number
        }
        clocks(8);
    }
out:
    if (err) *err = e;
    return v;
}
static bool idle(void) { int n = 60000; while (!(DAT & 0x100)) if (!--n) return false; return true; }

// checksum of the four data lines at once: 64 bits, four for every power
static void crc16(const u8 *p, u32 *hi, u32 *lo) {
    u32 h = 0, l = 0;
    for (int i = 0; i < 512; i++) for (int k = 4; k >= 0; k -= 4) {
        u32 t = (p[i] >> k ^ h >> 28) & 15;
        h = h << 4 | l >> 28; l <<= 4;
        l ^= t | t << 20; h ^= t << 16;
    }
    *hi = h; *lo = l;
}
static u32 get16(void) {
    register u32 a asm("r4"), b asm("r5");
    asm volatile("ldmia %2, {r4, r5}" : "=r"(a), "=r"(b) : "r"(DAT4));
    (void)a;
    return b >> 16;
}
static bool read_(u32 s, bool check) {
    if (!idle()) return false;
    d.bufsec = -1;
    command(17, d.blk ? s : s << 9, 0, 0);                                // the data may start before the answer ends, so only the data is awaited
    int n = 60000;
    while (*(vu16 *)DAT4 & 0x100) if (!--n) return false;
    for (int i = 0; i < 256; i++) ((u16 *)buf)[i] = get16();
    u32 c[4], h, l;
    for (int i = 0; i < 4; i++) c[i] = get16();
    clocks(24);
    if (check) {
        crc16(buf, &h, &l);
        u32 a = c[0], b = c[1], e = c[2], f = c[3];
#define SW(x) (((x) & 255) << 8 | (x) >> 8)
        if (h != (SW(a) << 16 | SW(b)) || l != (SW(e) << 16 | SW(f))) return false;
    }
    d.bufsec = s;
    return true;
}
static bool load_(u32 s) { return d.bufsec == s || read_(s, true) || read_(s, true); }
static u32 r16(int o) { return buf[o] | buf[o + 1] << 8; }
static u32 r32(int o) { return r16(o) | r16(o + 2) << 16; }

static bool init_card(void) {
    int e;
    u32 v = 0, rca;
    clocks(200);
    command(0, 0, 0, 0); clocks(16);
    command(8, 0x1aa, 1, &e);
    u32 hcs = e ? 0 : 1u << 30;
    int n = 0;
    for (; n < 1500; n++) { command(55, 0, 1, &e); v = command(41, hcs | 0xfc0000, 1, &e); if (!e && v >> 31) break; clocks(200); }
    if (n == 1500) return false;
    command(2, 0, 2, &e); if (e) return false;
    rca = command(3, 0, 1, &e) & 0xffff0000; if (e) return false;
    command(7, rca, 1, &e); if (e) return false;
    if (!idle()) return false;
    command(55, rca, 1, &e); command(6, 2, 1, &e); if (e) return false;
    command(16, 512, 1, &e);
    return true;
}

static bool volume(u32 p) {                                                // is there a FAT16 or FAT32 volume at this sector?
    if (!load_(p) || r16(510) != 0xaa55 || r16(11) != 512 || (buf[0] != 0xeb && buf[0] != 0xe9)) return false;
    u32 spf = r16(22), nfat = buf[16], res = r16(14), tot = r16(19), cl;
    d.spc = buf[13]; d.rootn = (r16(17) + 15) >> 4;
    if (!spf) spf = r32(36);
    if (!tot) tot = r32(32);
    if (!d.spc || !nfat || nfat > 2 || !res || !spf) return false;
    d.fat = p + res; d.root = d.fat + spf * nfat; d.data = d.root + d.rootn;
    cl = tot - (d.data - p);
    for (int s = d.spc; s > 1; s >>= 1) cl >>= 1;
    if (cl < 4085) return false;                                          // FAT12: far too small for this game
    d.f32 = cl >= 65525;
    if (d.f32) d.root = r32(44);
    return load_(d.fat) && buf[0] >= 0xf0 && buf[1] == 0xff;               // also tells whether the card counts in bytes or sectors
}
static bool mount(void) {
    if (!load_(0) || r16(510) != 0xaa55) return false;
    u32 p = r32(454);
    int t = buf[450];
    if ((t == 4 || t == 6 || t == 14 || t == 11 || t == 12) && p && volume(p)) return true;
    return volume(0);
}
static u32 next(u32 c) {
    if (!load_(d.fat + (d.f32 ? c >> 7 : c >> 8))) return 0;
    c = d.f32 ? r32((c & 127) * 4) & 0x0fffffff : r16((c & 255) * 2);
    return c < 2 || c >= (d.f32 ? 0x0ffffff7u : 0xfff7u) ? 0 : c;
}
static u32 sector(u32 c) { u32 n = c - 2, r = 0; for (int m = d.spc; m; m >>= 1, n <<= 1) if (m & 1) r += n; return d.data + r; }
static bool marked(const u8 *mark) { for (int i = 0; i < 16; i++) if (buf[i] != mark[i]) return false; return true; }
static bool check_file(u32 c, u32 first, const u8 *mark) {                // the blocks are at a known place in the file
    u32 s = first;
    for (int k = 0; k < SD_SLOTS; k++) {
        while (s >= d.spc) { c = next(c); if (!c) return false; s -= d.spc; }
        d.lba[k] = sector(c) + s;
        if (!load_(d.lba[k]) || !marked(mark)) return false;
        s++;
    }
    return true;
}
static bool search(u32 first, const u8 *mark) {
    int n = 1, budget = 2500;
    dirs[0] = d.f32 ? d.root : 0;
    for (int i = 0; i < n; i++) {
        u32 c = dirs[i], k = 0, s = c ? sector(c) : d.root;
        for (;;) {
            if (!budget--) return false;
            for (int o = 0; o < 512; o += 32) {
                if (!load_(s)) return false;
                if (!buf[o]) goto done;
                int at = buf[o + 11];
                if (buf[o] == 0xe5 || buf[o] == '.' || at & 8) continue;
                u32 cl = r16(o + 26) | (d.f32 ? r16(o + 20) << 16 : 0), size = r32(o + 28);
                if (cl < 2) continue;
                if (at & 16) { if (n < 96) dirs[n++] = cl; }
                else if (size >= SD_MINFILE && size <= 0x2000000 && check_file(cl, first, mark)) return true;
            }
            k++;
            if (c) { if (k < d.spc) s++; else { c = next(c); if (!c) break; k = 0; s = sector(c); } }
            else if (k < d.rootn) s++;
            else break;
        }
done:;
    }
    return false;
}
#define OUT(v) (DAT = (v) * 0x1111)
static bool write_(u32 s, const u32 *src) {
    int e, n;
    u32 h, l;
    crc16((const u8 *)src, &h, &l);
    command(24, d.blk ? s : s << 9, 1, &e);
    if (e) return false;
    clocks(8);
    if (!idle()) return false;
    DAT = 0;                                                              // start
    for (int i = 0; i < 128; i++) { u32 w = src[i]; OUT(w >> 4 & 15); OUT(w & 15); OUT(w >> 12 & 15); OUT(w >> 8 & 15); OUT(w >> 20 & 15); OUT(w >> 16 & 15); OUT(w >> 28); OUT(w >> 24 & 15); }
    for (int k = 28; k >= 0; k -= 4) OUT(h >> k & 15);
    for (int k = 28; k >= 0; k -= 4) OUT(l >> k & 15);
    DAT = 0xffff;                                                         // end
    for (n = 64; DAT & 0x100; ) if (!--n) return false;
    int st = 0;
    for (int i = 0; i < 3; i++) st = st << 1 | (DAT >> 8 & 1);
    clocks(16);
    return st == 2;                                                       // taken; the card finishes writing by itself
}

// ------------------------------------------------------------------ called by the game
bool sd_find(u32 first, const u8 *mark) {
    d.ok = 0; d.bufsec = -1;
    open_();
    int high = 0;
    for (int i = 0; i < 64; i++) { u16 v = CMD; high += (v & 1) && !(v & 0x300); }
    if (high >= 60) for (int t = 0; t < 4 && !d.ok; t++) {               // as the menu left the card, then after a fresh start; counting in bytes or sectors
        if (t == 2 && !init_card()) break;
        d.blk = t & 1; d.bufsec = -1;
        if (mount()) { d.ok = search(first, mark); break; }
    }
    close_();
    return d.ok;
}
const u32 *sd_read(int slot) {
    if (!d.ok) return 0;
    open_();
    bool r = read_(d.lba[slot], true) || read_(d.lba[slot], true);
    close_();
    return r ? (const u32 *)buf : 0;
}
// 1 done, 0 failed, -1 the mark is gone: another card, leave it alone
int sd_write(int slot, const u32 *block) {
    if (!d.ok) return 0;
    int r = 0;
    open_();
    if (read_(d.lba[slot], false)) {
        if (!marked((const u8 *)block)) r = -1;
        else r = idle() && write_(d.lba[slot], block);
    }
    close_();
    return r;
}
