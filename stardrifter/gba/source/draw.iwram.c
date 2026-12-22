// Sprite scaling, sky and globes. Compiled as ARM code and placed in internal RAM.
#include "engine.h"

// column-major pairs of pixels, scaled, cut off below clip[column]
// the pixels are preceded by the first and last used line of every column
void blit(const u16 *px, int w, int h, int left, int top, u32 step, u32 inv, int flags, const u8 *clip, const u8 *lut, u16 *scr) {
    int c = (left + 0xffff) >> 16;
    int sx;
    if (c < 0) c = 0;
    sx = (long long)((c << 16) - left) * step >> 16;
    int y0 = (top + 0xffff) >> 16;
    if (y0 < 0) y0 = 0;
    if (y0 > 159) return;
    int sy0 = (long long)((y0 << 16) - top) * step >> 16;
    u16 *row = scr + y0 * 120;
    const u8 *span = (const u8 *)px;
    px += w;
    for (; c < 120 && (sx >> 16) < w; c++, sx += step) {
        int n = clip[c] - y0, sc = sx >> 16;
        if (n <= 0) continue;
        if (flags & 1) sc = w - 1 - sc;
        const u16 *s = px + sc * h;
        u16 *d = row + c;
        int sy = sy0, first = span[sc * 2] << 16, hh = span[sc * 2 + 1] << 16;
        if (sy < first) { u32 k = (unsigned long long)(u32)(first - sy) * inv >> 32; if (k >= (u32)n) continue; sy += k * step; d += k * 120; n -= k; }
        int one = 0;
        if (step < 0xb000) {                             // magnified: pick single pixels, not pairs, or edges get stripes
            int p0 = sx >> 15 & 1, p1 = (sx + (step >> 1)) >> 15;
            p1 = p1 > (sx >> 16) * 2 + 1 ? 1 : p1 & 1;
            if (p0 == p1) one = 1 + (p0 ^ (flags & 1));
        }
        if (flags & 2) {                                 // much magnified: two lines at a time
            const u32 st2 = step * 2;
            int sh = one == 2 ? 8 : 0;
            for (; n > 1 && sy < hh; n -= 2, sy += st2, d += 240) {
                u32 p = s[sy >> 16];
                if (!p) continue;
                u32 a = p & 0xff, b = p >> 8;
                if (one) a = b = p >> sh & 0xff;
                if (lut) a = a ? lut[a] : 0, b = b ? lut[b] : 0;
                if (flags & 1) { u32 t = a; a = b; b = t; }
                if (a && b) d[0] = d[120] = a | b << 8;
                else if (a) d[0] = (d[0] & 0xff00) | a, d[120] = (d[120] & 0xff00) | a;
                else if (b) d[0] = (d[0] & 0xff) | b << 8, d[120] = (d[120] & 0xff) | b << 8;
            }
            if (n > 1) continue;
        }
        if (one) {
            int sh = one == 2 ? 8 : 0;
            for (; n && sy < hh; n--, sy += step, d += 120) {
                u32 v = s[sy >> 16] >> sh & 0xff;
                if (v) { if (lut) v = lut[v]; *d = v | v << 8; }
            }
        } else if (!lut && !(flags & 1)) {
            for (; n && sy < hh; n--, sy += step, d += 120) {
                u32 p = s[sy >> 16];
                if (!p) continue;
                if (!(p & 0xff)) p |= *d & 0xff; else if (p < 256) p |= *d & 0xff00;
                *d = p;
            }
        } else {
            for (; n && sy < hh; n--, sy += step, d += 120) {
                u32 p = s[sy >> 16];
                if (!p) continue;
                u32 a = p & 0xff, b = p >> 8;
                if (lut) a = a ? lut[a] : 0, b = b ? lut[b] : 0;
                if (flags & 1) { u32 t = a; a = b; b = t; }
                if (!a) a = *d & 0xff;
                if (!b) b = *d >> 8;
                *d = a | b << 8;
            }
        }
    }
}

int lowest(const u8 *yb) { int lo = 160; for (int c = 0; c < 120; c++) if (yb[c] < lo) lo = yb[c]; return lo; }

// one pair of dithered pixels for every screen line, from the zenith colour (4) down to the haze (27)
void sky_table(u32 *tab, int hor) {
    for (int y = 0; y < 160; y++) {
        int t = (y - hor + 84) * 942 >> 10;
        t = t < 0 ? 0 : t > 92 ? 92 : t;
        int a = 4 + (t >> 2), b = a < 27 ? a + 1 : 27, q = t & 3;
        int e = (y & 1) ? (q >= 1 ? b : a) : (q >= 3 ? b : a), o = (y & 1) ? (q >= 3 ? b : a) : (q >= 2 ? b : a);
        tab[y] = (e | o << 8) * 0x10001u;
    }
}

// fill what the terrain left open
void sky_columns(const u8 *yb, const u32 *tab, int from, u16 *scr) {
    for (int c = 0; c < 120; c++) {
        u16 *d = scr + from * 120 + c;
        const u32 *t = tab + from;
        for (int n = yb[c] - from; n > 0; n--, d += 120) *d = *t++;
    }
}

// a lit, turning sphere: tables give latitude/longitude and brightness for each spot of the disc
void globe(int cx, int cy, int r, int rot, const u8 *tex, const u8 *lut, const u8 *shade, const u16 *map, const u8 *half, int rim, u16 *scr) {
    u32 step = (64 << 16) / r;                           // table lines per screen line
    int y0 = cy - r, y1 = cy + r;
    if (y0 < 0) y0 = 0;
    if (y1 > 160) y1 = 160;
    for (int y = y0; y < y1; y++) {
        int my = (((y - cy + r) << 1) + 1) * (int)step >> 17;
        if (my > 127) my = 127;
        int hw = half[my] * r >> 7;                      // half width in pairs of pixels
        int a = (cx >> 1) - hw, b = (cx >> 1) + hw;
        u16 *d = scr + y * 120;
        const u8 *edge = shade + (my >> 1) * 64;           // thin air glows on the lit side
        if (rim && r > 12 && hw) { int m = half[my] >> 1; if (a > 0 && a <= 120 && edge[33 - m > 31 ? 31 : 33 - m] > 2) d[a - 1] = rim; if (b >= 0 && b < 120 && edge[30 + m < 32 ? 32 : 30 + m] > 2) d[b] = rim; }
        int mx = (32 << 16) - hw * (int)step + (int)(step >> 1);
        if (a < 0) mx -= a * (int)step, a = 0;
        if (b > 120) b = 120;
        const u16 *mp = map + my * 64;
        const u8 *sh = shade + (my >> 1) * 64;
        for (; a < b; a++, mx += step) {
            u32 x = (u32)mx >> 16, e = mp[x & 63];
            const u8 *t = tex + ((e & 0xff00) | ((e + rot) & 0xff)) * 2;
            const u8 *l = lut + sh[x & 63] * 32;
            u32 p = *(const u16 *)t;
            d[a] = l[p & 0xff] | l[p >> 8] << 8;
        }
    }
}

// props within range (448 per unit) and in front of (fx, fy); fx = fy = 0 takes every direction
int cull(const Prop *p, int n, int cx, int cy, int fx, int fy, int range, u16 *out, int max) {
    int k = 0;
    for (int i = 0; i < n && k < max; i++, p++) {
        int dx = (s16)(p->x - cx), dy;
        if ((u32)(dx + range) > (u32)range * 2) continue;
        dy = (s16)(p->y - cy);
        if ((u32)(dy + range) > (u32)range * 2) continue;
        if (fx | fy) { int zz = (dx * fx + dy * fy) >> 8; if (zz < 600 || zz > range) continue; }
        out[k++] = i;
    }
    return k;
}

void pal_mix(u16 *d, const u16 *p, const u16 *q, int t) {               // t: 0..32
    for (int i = 0; i < 256; i++) {
        u32 a = p[i], b = q[i];
        if (a != b) a = (((a & 0x7c1f) * (32 - t) + (b & 0x7c1f) * t) >> 5 & 0x7c1f) | (((a & 0x3e0) * (32 - t) + (b & 0x3e0) * t) >> 5 & 0x3e0);
        *d++ = a;
    }
}
