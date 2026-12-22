"""Every texture in the game, painted procedurally at any resolution.

All functions take `n`, the output size in pixels; the look is the same at DS and
3DS resolution, the 3DS just gets more detail."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from core import rgb, smooth, lerp

SS = 512   # everything is drawn at this size, then reduced


def rs(seed):
    return np.random.RandomState(seed)


def tnoise(freq, seed, oct=4, n=SS):
    """Tileable value noise, roughly -1..1."""
    out, a, t = np.zeros((n, n)), 1, 0
    for k in range(oct):
        f = freq * 2 ** k
        g = rs(seed + k).uniform(-1, 1, (f, f))
        x = np.arange(n) / n * f
        i = x.astype(int)
        w = x - i
        w = w * w * (3 - 2 * w)
        j = (i + 1) % f
        r0 = g[:, i] * (1 - w) + g[:, j] * w
        out += a * (r0[i] * (1 - w[:, None]) + r0[j] * w[:, None])
        t += a
        a *= .55
    return out / t * 1.6


def voronoi(cells, seed, n=SS):
    """Tileable worley noise: (nearest, second nearest, cell id)."""
    r = rs(seed)
    p = r.uniform(size=(cells, 2)) * n
    y, x = np.mgrid[0:n, 0:n]
    d1 = np.full((n, n), 1e9)
    d2 = d1.copy()
    cid = np.zeros((n, n), int)
    for k, (px, py) in enumerate(p):
        dx = np.abs(x - px)
        dy = np.abs(y - py)
        d = np.hypot(np.minimum(dx, n - dx), np.minimum(dy, n - dy))
        c = d < d1
        d2 = np.where(c, d1, np.minimum(d2, d))
        cid = np.where(c, k, cid)
        d1 = np.where(c, d, d1)
    s = n / np.sqrt(cells)
    return d1 / s, d2 / s, cid


def emboss(h, k=1.0):
    return (np.roll(h, 1, 0) - np.roll(h, -1, 0) + np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k


def col(v, a, b):
    return lerp(rgb(a), rgb(b), np.clip(v, 0, 1)[..., None])


def strokes(seed, count, length, ang, spread, width, lo, hi, base):
    """Wrapped brush strokes, used for grass and fur."""
    r = rs(seed)
    im = Image.new('L', (SS * 3 // 1, SS * 3 // 1), 0)
    im = Image.fromarray(np.uint8(np.clip(np.tile(base, (3, 3)) * 255, 0, 255)))
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = r.uniform(0, SS, 2)
        a = np.radians(ang + r.normal() * spread)
        l = length * r.uniform(.6, 1.3)
        c = int(255 * r.uniform(lo, hi))
        for ox in (0, SS, 2 * SS):
            for oy in (0, SS, 2 * SS):
                d.line([(x + ox, y + oy), (x + ox + np.cos(a) * l, y + oy + np.sin(a) * l)], fill=c, width=width)
    return np.asarray(im)[SS:2 * SS, SS:2 * SS] / 255.


# ------------------------------------------------------------------ ground
def g_grass():
    b = strokes(1, 2600, 34, -90, 28, 5, .5, 1, np.full((SS, SS), .6))
    b = b * .8 + tnoise(4, 5) * .12 + .12
    c = col(b, '7f9a78', 'ffffff')
    r = rs(9)
    im = Image.fromarray(np.uint8(c.clip(0, 1) * 255))
    d = ImageDraw.Draw(im)
    for _ in range(16):
        x, y = r.uniform(12, SS - 12, 2)
        for k in range(5):
            a = k * 1.2566
            d.ellipse([x + 7 * np.cos(a) - 5, y + 7 * np.sin(a) - 5, x + 7 * np.cos(a) + 5, y + 7 * np.sin(a) + 5], fill=(255, 255, 235))
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 214, 110))
    return np.asarray(im) / 255.


def g_sand():
    y, x = np.mgrid[0:SS, 0:SS] / SS
    w = np.sin(2 * np.pi * (7 * y + x * 1 + tnoise(3, 11) * .35))
    g = rs(3).uniform(-1, 1, (SS // 4, SS // 4)).repeat(4, 0).repeat(4, 1)
    return col(.66 + .26 * w + g * .08 + tnoise(4, 12) * .08, 'c39a7a', 'ffffff')


def g_snow():
    v = .82 + tnoise(3, 21) * .16
    c = col(v + emboss(tnoise(5, 22), 5) * .3, 'a9c0e0', 'ffffff')
    g = rs(5).uniform(size=(SS // 8, SS // 8)).repeat(8, 0).repeat(8, 1)
    return np.where((g > .985)[..., None], 1.0, c * .97)


def g_moss():
    a, b, i = voronoi(70, 31)
    v = 1 - a * .75 + tnoise(8, 32) * .12
    c = col(v, '6c5a8a', 'ffffff')
    return c * (.8 + .2 * smooth(0, .12, b - a))[..., None]


def g_ash():
    v = .62 + tnoise(6, 41, 5) * .3
    a, b, i = voronoi(40, 42)
    crack = 1 - smooth(0, .07, b - a)
    c = col(v + emboss(tnoise(8, 43), 4) * .3, '7a6a6a', 'ffffff')
    return lerp(c * .95, rgb('6a2a18'), crack[..., None] * .8)


def g_rock(seed=51, tint='8a8078'):
    a, b, i = voronoi(26, seed)
    e = b - a + tnoise(8, seed + 1) * .12
    lv = rs(seed).uniform(.7, 1, 26)[i]
    v = lv * (.75 + .25 * smooth(0, .2, e)) + tnoise(10, seed + 2, 4) * .14 + emboss(smooth(0, .3, e), 2.2) * .35
    c = col(v, tint, 'ffffff')
    return c * (.55 + .45 * smooth(0, .09, e))[..., None]


def g_strata():
    y = np.mgrid[0:SS, 0:SS][0] / SS
    t = y + tnoise(3, 61) * .03
    v = .74 + .16 * np.sin(t * 2 * np.pi * 5) + .1 * np.sin(t * 2 * np.pi * 13 + 1) + tnoise(12, 62) * .1
    line = smooth(.9, 1, np.sin(t * 2 * np.pi * 8 + 2))
    return col(v - line * .3, '9a6a5a', 'ffffff')


def g_icecliff():
    a, b, i = voronoi(18, 71)
    lv = rs(7).uniform(.6, 1, 18)[i]
    y, x = np.mgrid[0:SS, 0:SS] / SS
    v = lv + .12 * np.sin(2 * np.pi * (x * 3 + y * 5) + lv * 20)
    return lerp(col(v, '7ea6d8', 'ffffff'), 1.0, (1 - smooth(0, .06, b - a))[..., None] * .85)


def g_basalt():
    a, b, i = voronoi(34, 81)
    lv = rs(8).uniform(.55, .95, 34)[i]
    return col(lv * smooth(-.02, .12, b - a) + tnoise(12, 82) * .1, '3a3038', 'ffffff')


def g_beach():
    v = .86 + tnoise(8, 91, 5) * .1
    c = col(v, 'd0b48a', 'ffffff')
    a, b, i = voronoi(60, 92)
    peb = (a < .16) & (i % 3 == 0)
    return np.where(peb[..., None], lerp(rgb('a89a90'), rgb('fff8ee'), rs(4).uniform(size=60)[i][..., None]), c)


def g_ice():
    a, b, i = voronoi(12, 101)
    a2, b2, _ = voronoi(40, 102)
    v = .8 + tnoise(3, 103) * .14
    ln = (1 - smooth(0, .035, b - a)) * .8 + (1 - smooth(0, .03, b2 - a2)) * .3
    return lerp(col(v, '9cc8e8', 'f4fcff'), 1., np.clip(ln, 0, 1)[..., None])


def g_goo():
    a, b, i = voronoi(30, 111)
    v = smooth(.9, .1, a)
    return lerp(col(v, '6a8a98', 'e8fff8'), 1, smooth(.12, .02, a)[..., None])


def w_water():
    a, b, _ = voronoi(22, 121)
    a2, b2, _ = voronoi(34, 122)
    c = np.clip(1 - (b - a) * 2.4, 0, 1) ** 3 + np.clip(1 - (b2 - a2) * 2.2, 0, 1) ** 3 * .5
    return col(.38 + c * .5 + tnoise(4, 123) * .1, '4f8fb0', 'ffffff')


def w_lava():
    a, b, i = voronoi(20, 131)
    e = b - a + tnoise(8, 132) * .12
    hot = 1 - smooth(0, .42, e)
    c = lerp(rgb('7a1608'), rgb('ff7a18'), smooth(0, .6, hot)[..., None])
    return lerp(c, rgb('fff2a0'), smooth(.6, 1, hot)[..., None])


GROUND = [(g_grass, g_rock, g_beach, w_water), (g_sand, g_strata, g_rock, w_water), (g_snow, g_icecliff, g_ice, g_ice),
          (g_moss, lambda: g_rock(56, '6a5a90'), g_goo, w_water), (g_ash, g_basalt, g_ash, w_lava),
          (g_grass, g_rock, g_beach, w_water)]


# ------------------------------------------------------------------ model atlas (4x4 swatches)
def s_plain():
    return col(.92 + tnoise(6, 201) * .07, 'c8c8c8', 'ffffff')


def s_metal():
    c = col(.86 + tnoise(4, 202) * .08, 'b0b4c0', 'ffffff')
    im = Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in [(0, 0, 300, 200), (300, 0, 512, 320), (0, 200, 180, 512), (180, 200, 300, 400), (300, 320, 512, 512), (180, 400, 300, 512)]:
        d.rectangle([x0, y0, x1, y1], outline=(98, 104, 122), width=9)
        d.line([(x0 + 9, y1 - 9), (x0 + 9, y0 + 9), (x1 - 9, y0 + 9)], fill=(255, 255, 255), width=5)
        for q in ((x0 + 26, y0 + 26), (x1 - 26, y0 + 26), (x0 + 26, y1 - 26), (x1 - 26, y1 - 26)):
            d.ellipse([q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7], fill=(130, 136, 152))
    d.rectangle([345, 60, 465, 90], fill=(90, 96, 112))
    d.rectangle([345, 110, 465, 140], fill=(90, 96, 112))
    return np.asarray(im) / 255.


def s_bark():
    y, x = np.mgrid[0:SS, 0:SS] / SS
    v = np.sin(2 * np.pi * (x * 8 + tnoise(4, 203) * .5 + .15 * np.sin(y * 12)))
    return col(.62 + v * .3 + tnoise(12, 204) * .12, '5a4a42', 'ffffff')


def s_leaf():
    c = np.zeros((SS, SS)) + .42
    im = Image.fromarray(np.uint8(np.tile(c, (3, 3)) * 255))
    d = ImageDraw.Draw(im)
    r = rs(205)
    for k in range(520):
        x, y = r.uniform(0, SS, 2)
        a = r.uniform(0, 6.28)
        l = r.uniform(26, 44)
        v = .5 + .5 * k / 520 + r.uniform(-.08, .08)
        p = [(np.cos(a) * l, np.sin(a) * l), (np.cos(a + 1.6) * l * .42, np.sin(a + 1.6) * l * .42),
             (-np.cos(a) * l, -np.sin(a) * l), (np.cos(a - 1.6) * l * .42, np.sin(a - 1.6) * l * .42)]
        for ox in (SS,):
            for oy in (SS,):
                for wx in (-SS, 0, SS):
                    for wy in (-SS, 0, SS):
                        d.polygon([(x + ox + wx + u, y + oy + wy + w) for u, w in p], fill=int(np.clip(v, 0, 1) * 255), outline=int(np.clip(v - .22, 0, 1) * 255))
    v = np.asarray(im)[SS:2 * SS, SS:2 * SS] / 255.
    return col(v, '586a50', 'ffffff')


def s_fur():
    return col(strokes(206, 3000, 30, 80, 22, 4, .6, 1, np.full((SS, SS), .72)), '8a7a70', 'ffffff')


def s_scale():
    y, x = np.mgrid[0:SS, 0:SS] / SS * 8
    row = np.floor(y * 1.0)
    best = np.zeros((SS, SS))
    for k in (0, 1):
        r = row - k
        fx = (x + (r % 2) * .5) % 1 - .5
        fy = y - r
        d = np.hypot(fx * 1.6, fy * .72 - .25)
        best = np.where((best == 0) & (d < .82) & (k == 0) | (best == 0) & (k == 1), 1.05 - d * .6, best)
    return col(best, '6a6a70', 'ffffff')


def s_stone():
    return g_rock(57, '8a8a92')


def s_glyph():
    c = np.repeat((.82 + tnoise(8, 208) * .12)[..., None], 3, -1) * rgb('e8e4f0')
    im = Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 503, 503], outline=(120, 116, 140), width=12)
    k = (96, 90, 122)
    d.ellipse([146, 146, 366, 366], outline=k, width=20)
    d.ellipse([222, 222, 290, 290], fill=k)
    for a in range(0, 360, 45):
        q = np.radians(a)
        d.line([(256 + np.cos(q) * 110, 256 + np.sin(q) * 110), (256 + np.cos(q) * 190, 256 + np.sin(q) * 190)], fill=k, width=16)
    for x, y in ((70, 70), (442, 70), (70, 442), (442, 442)):
        d.polygon([(x, y - 30), (x + 30, y), (x, y + 30), (x - 30, y)], outline=k, width=10)
    return np.asarray(im) / 255.


def s_crystal():
    a, b, i = voronoi(12, 209)
    lv = rs(12).uniform(.6, 1, 12)[i]
    y, x = np.mgrid[0:SS, 0:SS] / SS
    v = lv + .1 * np.sin((x + y) * 25)
    return lerp(col(v, '8a9ac0', 'ffffff'), 1, (1 - smooth(0, .07, b - a))[..., None])


def s_spots():
    a, b, i = voronoi(16, 210)
    c = col(.72 + tnoise(5, 211) * .1, 'a0a0a0', 'ffffff')
    c = lerp(c, .55, smooth(.36, .32, a)[..., None] * .5)
    return lerp(c, 1.0, smooth(.31, .27, a)[..., None])


def s_stripe():
    y, x = np.mgrid[0:SS, 0:SS] / SS
    v = np.sin(2 * np.pi * (x * 8)) * .5 + .5
    return col(.45 + v ** 2 * .55 + tnoise(6, 212) * .06, '807080', 'ffffff')


def s_cactus():
    y, x = np.mgrid[0:SS, 0:SS] / SS
    v = np.abs(np.sin(np.pi * x * 6))
    c = col(.4 + v * .55 + tnoise(6, 213) * .08, '5a7a60', 'ffffff')
    fx, fy = (x * 6 + .5) % 1 - .5, (y * 9 + np.floor(x * 6 + .5) * .5) % 1 - .5
    return lerp(c, rgb('fffbe0'), smooth(.17, .1, np.hypot(fx, fy * .7))[..., None])


def s_glass():
    y, x = np.mgrid[0:SS, 0:SS] / SS
    c = lerp(rgb('ffb840'), rgb('b04a30'), smooth(.15, .7, y)[..., None])
    c = lerp(c, rgb('3a2050'), smooth(.5, .9, y)[..., None] * .85)
    gl = smooth(.05, 0, np.abs(x * .8 + y * .5 - .42) - .05) + smooth(.02, 0, np.abs(x * .8 + y * .5 - .58) - .015)
    return lerp(c, 1.0, np.clip(gl, 0, 1)[..., None] * .85)


def s_suit():
    c = col(.9 + tnoise(6, 215) * .08, 'b8bcc8', 'ffffff')
    im = Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255))
    d = ImageDraw.Draw(im)
    for y in (90, 256, 420):
        d.line([(0, y), (512, y)], fill=(150, 156, 176), width=9)
        d.line([(0, y + 9), (512, y + 9)], fill=(255, 255, 255), width=6)
    d.rectangle([190, 130, 322, 216], fill=(86, 92, 112))
    d.rectangle([204, 146, 246, 200], fill=(90, 235, 200))
    d.rectangle([262, 146, 308, 168], fill=(255, 150, 60))
    return np.asarray(im) / 255.


def s_ice():
    return g_icecliff()


def s_lavacrack():
    a, b, i = voronoi(16, 217)
    e = b - a
    lv = rs(17).uniform(.4, .75, 16)[i]
    c = np.repeat(lv[..., None], 3, -1) * rgb('b0a0a8')
    h = 1 - smooth(.02, .16, e)
    return lerp(c, lerp(rgb('ff5a10'), rgb('ffe080'), smooth(.5, 1, h)[..., None]), smooth(0, .5, h)[..., None])


SWATCH = dict(plain=0, metal=1, bark=2, leaf=3, fur=4, scale=5, stone=6, glyph=7, crystal=8, spots=9, stripe=10,
              cactus=11, glass=12, suit=13, ice=14, lava=15)
_SW = [s_plain, s_metal, s_bark, s_leaf, s_fur, s_scale, s_stone, s_glyph, s_crystal, s_spots, s_stripe, s_cactus,
       s_glass, s_suit, s_ice, s_lavacrack]


def shrink(a, n):
    a = np.asarray(a)
    k = a.shape[0] // n
    return a.reshape(n, k, n, k, -1).mean((1, 3)).squeeze()


def atlas(n):
    c = n // 4
    out = np.zeros((n, n, 3))
    for i, f in enumerate(_SW):
        y, x = divmod(i, 4)
        out[y * c:y * c + c, x * c:x * c + c] = shrink(np.clip(f(), 0, 1), c)
    return out


# ------------------------------------------------------------------ foliage cards (4x2, colour key)
def foliage(cell):
    """returns rgb and mask for 8 cells: tufts for each world, then flowers."""
    B = 512
    out = Image.new('RGBA', (cell * 4, cell * 2))
    kinds = [('3f8a2c', 'b8ec68', 'blade'), ('a8763a', 'f6dc92', 'blade'), ('8fb4dc', 'ffffff', 'fern'), ('3a2a78', '62f0dc', 'curl'),
             ('3a9a5a', 'd8f48a', 'fern'), ('5a6e50', 'ffffff', 'bunch'), ('5a6e58', 'ffffff', 'needles'), ('6a8458', 'ffffff', 'frond')]
    for k, (a, b, t) in enumerate(kinds):
        im = Image.new('RGBA', (B, B), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        r = rs(300 + k)
        A, C = rgb(a), rgb(b)

        def leaf(x0, lean, h, w, curl=0):
            seg = 14
            px, py = x0, B
            for s in range(seg):
                t0 = (s + 1) / seg
                x = x0 + lean * t0 ** 1.8 + np.sin(t0 * 3.5) * curl
                y = B - h * (t0 - .22 * t0 ** 3 * (abs(lean) / 200))
                ww = max(3, w * (1 - t0 ** 1.6))
                c = tuple(int(v * 255) for v in lerp(A, C, t0 ** 1.2)) + (255,)
                d.line([(px, py), (x, y)], fill=c, width=int(ww))
                d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=c)
                px, py = x, y
            return px, py
        if t == 'blade':
            for _ in range(17):
                leaf(B / 2 + r.uniform(-130, 130), r.uniform(-130, 130), r.uniform(220, 460), 34)
        elif t == 'fern':
            for l in (-190, -110, -30, 50, 120, 190):
                x0 = B / 2 + l * .25
                leaf(x0, l, 420 - abs(l) * .8, 22)
                for q in np.linspace(.25, .95, 7):
                    x, y = x0 + l * q ** 1.8, B - (420 - abs(l) * .8) * q
                    for sgn in (-1, 1):
                        ln = 62 * (1.1 - q)
                        c = tuple(int(v * 255) for v in lerp(A, C, q)) + (255,)
                        d.line([(x, y), (x + sgn * ln, y - ln * .6)], fill=c, width=17)
        elif t == 'curl':
            for _ in range(8):
                x, y = leaf(B / 2 + r.uniform(-110, 110), r.uniform(-90, 90), r.uniform(230, 420), 24, r.uniform(-50, 50))
                c = tuple(int(v * 255) for v in C) + (255,)
                d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=c)
                d.ellipse([x - 13, y - 17, x + 7, y + 3], fill=(255, 255, 255, 255))
        elif t == 'bunch':
            for q in range(150):
                an, rr = r.uniform(0, 6.28), 205 * np.sqrt(r.uniform()) * (1 - .25 * q / 150)
                x, y = B / 2 + np.cos(an) * rr, B / 2 + np.sin(an) * rr
                da, l = an + r.uniform(-.7, .7), r.uniform(38, 58)
                v = np.clip(.25 + .75 * q / 150 - (y - B / 2) / 900 + r.uniform(-.1, .1), 0, 1)
                u, w = np.array([np.cos(da), np.sin(da)]) * l, np.array([-np.sin(da), np.cos(da)]) * l * .42
                p = np.array([x, y])
                c = tuple(int(z * 255) for z in lerp(A, C, v)) + (255,)
                dk = tuple(int(z * 200) for z in lerp(A, C, v)) + (255,)
                d.polygon([tuple(p - u), tuple(p - u * .2 + w), tuple(p + u), tuple(p - u * .2 - w)], fill=c)
                d.line([tuple(p - u), tuple(p + u * .7)], fill=dk, width=5)
        elif t == 'needles':
            for q in range(26):
                yy = 30 + q * 18
                hw = 235 * (yy / B) ** .8
                for sgn in (-1, 1):
                    c = tuple(int(z * 255) for z in lerp(A, C, np.clip(.35 + r.uniform(0, .6), 0, 1))) + (255,)
                    x1, y1 = B / 2 + sgn * hw * r.uniform(.75, 1), min(yy + hw * .42 + r.uniform(-10, 10), B - 4)
                    d.line([(B / 2, yy - 14), (x1, y1)], fill=c, width=22)
                    d.line([(B / 2 + sgn * hw * .45, yy + hw * .1), (B / 2 + sgn * hw * .5, yy + hw * .42)], fill=c, width=15)
        else:
            d.line([(B / 2, B), (B / 2, 14)], fill=tuple(int(z * 255) for z in A) + (255,), width=26)
            for q in range(30):
                yy = 40 + q * 15.5
                hw = 215 * np.sin(np.clip((yy + 30) / B, 0, 1) * 2.75) ** .7 + 14
                for sgn in (-1, 1):
                    c = tuple(int(z * 255) for z in lerp(A, C, np.clip(.4 + (q % 3) * .22 + r.uniform(-.06, .06), 0, 1))) + (255,)
                    d.polygon([(B / 2, yy + 12), (B / 2, yy - 6), (B / 2 + sgn * hw, yy - 52), (B / 2 + sgn * hw * .6, yy - 8)], fill=c)
        out.paste(im.resize((cell, cell), Image.LANCZOS), (k % 4 * cell, k // 4 * cell))
    a = np.asarray(out) / 255.
    return a[..., :3], a[..., 3]


# ------------------------------------------------------------------ soft effects (4x4 alpha masks)
FX = dict(glow=0, puff=1, ring=2, spark=3, star=4, shadow=5, flare=6, arrow=7, dot=8, streak=9, cloud=10, halo=11, white=12, target=13)


def fx(cell):
    B = 256
    y, x = (np.mgrid[0:B, 0:B] + .5) / B * 2 - 1
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    cl = np.clip
    n = tnoise(4, 401, 4, B)
    m = [
        cl(1 - r, 0, 1) ** 1.7,
        cl((1 - r) * 1.9 + n * .45 - .15, 0, 1) * cl((1 - r) * 5, 0, 1),
        cl(1 - np.abs(r - .8) / .14, 0, 1),
        cl(1 - (np.abs(x) ** .5 + np.abs(y) ** .5), 0, 1) ** .7 + cl(1 - r * 3, 0, 1) * .8,
        cl(1 - r * 1.6, 0, 1) ** 2 + cl(1 - np.abs(x) * 24, 0, 1) * cl(1 - np.abs(y), 0, 1) ** 2 + cl(1 - np.abs(y) * 24, 0, 1) * cl(1 - np.abs(x), 0, 1) ** 2,
        smooth(1, .35, r),
        cl(1 - r, 0, 1) ** 3 + (cl(np.cos(th * 6), 0, 1) ** 12) * cl(1 - r, 0, 1) ** 1.5 * .7,
        ((y > -.75) & (np.abs(x) < (y + .75) * .55) & (y < .7 - (1 - np.abs(x) / .8) * .35)).astype(float),
        smooth(.92, .8, r),
        cl(1 - np.abs(x) * 3, 0, 1) ** 2 * cl(1 - np.abs(y), 0, 1),
        cl(smooth(1, .2, np.hypot(x, y * 1.5)) + n * .5 - .25, 0, 1),
        cl(1 - np.abs(r - .72) / .28, 0, 1) ** 2,
        np.ones((B, B)),
        ((np.abs(r - .78) < .09) & (np.abs(np.sin(2 * th)) > .35)) * 1.0 + (r < .1),
    ]
    out = np.zeros((cell * 4, cell * 4))
    for i, a in enumerate(m):
        yy, xx = divmod(i, 4)
        out[yy * cell:(yy + 1) * cell, xx * cell:(xx + 1) * cell] = shrink(cl(a, 0, 1), cell)
    return out


# ------------------------------------------------------------------ fonts
FONTS = [('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 10, 13), ('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 16, 20)]


def font(which, scale):
    """Atlas 16x6 of ASCII 32..127. returns alpha image, cell size and advances (in DS pixels)."""
    path, px, line = FONTS[which]
    f1 = ImageFont.truetype(path, px)
    f = ImageFont.truetype(path, px * scale)
    cw, chh = (12, 13) if which == 0 else (20, 20)
    im = Image.new('L', (cw * 16 * scale, chh * 6 * scale))
    d = ImageDraw.Draw(im)
    adv = []
    for i in range(96):
        ch = chr(32 + i) if i < 95 else '\u2022'
        x, y = i % 16 * cw * scale, i // 16 * chh * scale
        d.text((x + scale, y + (px * 1.0) * scale), ch, font=f, fill=255, anchor='ls')
        adv.append(int(round(f1.getlength(ch) + .35)) + (ch == ' '))
    a = np.asarray(im) / 255.
    return a, cw, chh, adv


if __name__ == '__main__':
    import sys
    rows = []
    for t in GROUND:
        rows.append(np.hstack([shrink(np.clip(f(), 0, 1), 128) for f in t]))
    g = np.vstack(rows)
    a = atlas(512)
    c, m = foliage(128)
    c = c * m[..., None] + .3 * (1 - m[..., None])
    e = np.repeat(fx(64)[..., None], 3, -1)
    W = 512
    fo = font(0, 2)[0]
    fim = np.zeros((fo.shape[0], 512, 3))
    fim[:, :fo.shape[1]] = fo[..., None]
    left = np.vstack([g])
    right = np.vstack([a, c, np.hstack([e, e])])
    H = max(left.shape[0], right.shape[0])
    pad = lambda q: np.vstack([q, np.zeros((H - q.shape[0], W, 3))])
    Image.fromarray(np.uint8(np.clip(np.hstack([pad(left), pad(right)]), 0, 1) * 255)).save(sys.argv[1])
