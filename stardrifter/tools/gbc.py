#!/usr/bin/env python3
"""Assets for the Game Boy and Game Boy Color version.

Worlds are 64x64 cells of 16x16 pixels that wrap around. Creatures, plants and ruins are photographed from the
3D models and reduced to three colours each; the astronaut, the ground and the cliffs are drawn here.
Every picture exists for the Game Boy Color (4 colours per 8x8 tile) and, dithered, for the original Game Boy."""
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
import audio
import build as B
import gba as A
import models as M
import planets
from core import *

OUT = f'{B.ROOT}/gbc/gen'
N = 64                                      # cells per side
LUM = np.array([.3, .59, .11])
# ground, bright, shade, dark | beach, water, deep | rock light, mid, dark | light at dusk and at night
LOOK = [('90d458 d8f078 50a83c 286830', 'f8e4a0 3c90f0 2058c0', 'dcb484 a07048 583820', 'ff9870', '4860b8'),
        ('f0c868 ffe8a0 d89840 985c28', 'fff0b8 30b0c8 1878a0', 'f0a058 b85c30 602818', 'ff8860', '5058a8'),
        ('e8f4ff ffffff b0d0f0 7098c8', 'ffffff 78c4f4 3888d0', 'b8d8f8 6890c8 304878', 'ffb0b8', '4868c0'),
        ('9c64c4 e898f0 6c3ca4 402468', 'c8a8f0 38e0b0 10988c', 'c890b8 805080 381c48', 'ff80a0', '5040b0'),
        ('b87058 e8a070 884840 502430', '702830 ff8420 ffd848', 'a87078 604050 281828', 'ff7850', '7048a0'),
        ('98e088 e0ffa0 48b878 207860', 'fff0b0 34c4e4 1888c8', 'e8d0a8 a88c68 584838', 'ffa078', '4060c0')]
# where water, first and second plateau start, share of each prop per 100 free cells
SHAPE = [(-.16, .20, .42), (-.44, .10, .30), (-.22, .14, .34), (-.24, .16, .38), (-.20, .12, .32), (.06, .34, .60)]
F_WATER, F_SOLID, F_FACE = 4, 8, 16          # cell type: level 0-2, flags, and in the top bits what can be scanned here
T_TEMPLE, T_PYLON, T_SHIP = 5, 6, 7
SLOT = 150                                  # background tiles: world, then the nearest building, then status bar and text


def lum(c):
    return c @ LUM


def pop(im, k=1.25):
    g = lum(im)[..., None]
    return np.clip(g + (im - g) * k, 0, 1)


# ------------------------------------------------------------------ photographs of the 3D models
def shots():
    J, P, pl = {}, 42, planets.make()
    for i in range(6):
        for c in M.FAUNA[i]:
            for d, y in enumerate((0, 180, 90)):
                for k in (0, 1):
                    J['mob', i, c[0], d, k] = (('mob', c[0], k * np.pi + .9), y, P, (16, 16))
            J['big', i, c[0]] = (('mob', c[0], .9), 35, 14, (54, 54))
        for q in pl[i].props:
            n = q[0]
            tall = any(w in n for w in ('tree', 'palm', 'pine', 'mush_big', 'arch', 'spike', 'basalt', 'cactus', 'bones'))
            if not n.startswith('tuft'):
                J['prop', i, n] = ((n,), 30, P, (32, 46) if tall else (16, 16))
            if n in B.FLORA[i]:
                J['big', i, n] = ((n,), 30, 16, (54, 54))
        J['mark', i] = ((f'mark{i}',), 20, 34, (48, 48))
        J['big', i, 'mark'] = ((f'mark{i}',), 20, 16, (54, 54))
    J['temple',] = (('temple',), 0, 36, (48, 48))
    J['pylon', 0], J['pylon', 1] = [(('pylon', o), 0, 38, (16, 32)) for o in (0, 1)]
    J['ship', 'top'] = (('ship',), 0, 50, (48, 48))
    J['ship', 'big'] = (('ship',), 215, 24, (120, 90))
    J['gate',] = (('gate',), 0, 8, (88, 88))
    for k in range(3):
        J['ship', k] = (('fly', (k - 1) * -.5, 0), 180, 16, (40, 30))
    for k in range(4):
        J['crystal', k], J['shard', k] = ((('crystal',), k * 15, 20, (8, 15)), (('shard',), k * 22, 20, (15, 16)))
    return J


def snap(a):
    k, (key, yaw, pitch, fit) = a
    al = A.shoot((key, yaw, pitch, 20, None))[1]
    s = 20 * min((fit[0] - 2) / al.shape[1], (fit[1] - 2) / al.shape[0])
    im, al = A.shoot((key, yaw, pitch, s, None))[:2]
    return k, (np.pad(im / 255., ((1, 1), (1, 1), (0, 0))), np.pad(al, 1))


def outline(al):
    n = al.copy()
    n[1:] |= al[:-1]; n[:-1] |= al[1:]; n[:, 1:] |= al[:, :-1]; n[:, :-1] |= al[:, 1:]
    return n


def stretch(ims, sat=1.25):
    px = np.vstack([pop(i, sat)[a] for i, a in ims])
    lo, hi = np.percentile(lum(px), [3, 97])
    return lambda c: np.clip((pop(c, sat) - lo * .9) / (hi - lo * .9 + 1e-3) * .98, 0, 1)


def kmeans(px, k, seed=0, tries=5):
    r, best = np.random.RandomState(seed), None
    if len(px) > 4000:
        px = px[r.permutation(len(px))[:4000]]
    for _ in range(tries):
        c = px[r.choice(len(px), k, len(px) < k)]
        for _ in range(10):
            d = ((px[:, None] - c[None]) ** 2).sum(-1)
            a = d.argmin(1)
            c = np.array([px[a == i].mean(0) if (a == i).any() else px[r.randint(len(px))] for i in range(k)])
        e = d.min(1).sum()
        if best is None or e < best[0]:
            best = (e, c)
    return best[1]


def three(ims, pal=None):
    """light, mid and dark shared by some shots -> palette, index pictures with a dark outline"""
    if pal is None:
        f = stretch(ims)
        c = kmeans(np.vstack([f(i)[a] for i, a in ims]), 2)
        c = c[np.argsort(-lum(c))]
        pal = np.vstack([c, np.clip(c[1] * .28 + [.03, .03, .09], 0, 1)])
    else:
        f = lambda c: c
    out = []
    for im, al in ims:
        ix = ((f(im)[:, :, None] - pal) ** 2).sum(-1).argmin(-1) + 1
        out.append(np.where(al, ix, np.where(outline(al), 3, 0)))
    return pal, out


def suit(im):
    """white, orange or dark, for the ship"""
    im = pop(im, 1.3)
    s = im.max(-1) - im.min(-1)
    return np.where((s > .3) & (im[..., 0] > .45), 2, np.where(lum(im) < .36, 3, 1))


def place(ix, w, h, bottom=True):
    """centre a picture on a w x h canvas, standing on its lower edge"""
    ix = ix[:h, :w] if ix.shape[0] > h or ix.shape[1] > w else ix
    o = np.zeros((h, w), int)
    y, x = (h - ix.shape[0] if bottom else (h - ix.shape[0]) // 2), (w - ix.shape[1]) // 2
    o[y:y + ix.shape[0], x:x + ix.shape[1]] = ix
    return o


HERO = {}
_top_d = """
.....######.....
...##WWWWWW##...
..#WWWWWWWWWW#..
.#WWWWWWWWWWWW#.
.#WW########WW#.
.#W#oWWoooooo#W.
.#W#oWoooooooo#.
.#W#ooooooooo#W.
.#WW########WW#.
..#WWWWWWWWWW#..
"""
_top_u = """
.....######.....
...##WWWWWW##...
..#WWWWWWWWWW#..
.#WWWWWWWWWWWW#.
.#WWWWWWWWWWWW#.
.#WWWWWWWWWWWW#.
.#WWWWWWWWWWWW#.
.#W#WWWWWWWW#W#.
.#WW########WW#.
..#WWWWWWWWWW#..
"""
_top_r = """
.....######.....
...##WWWWWW##...
..#WWWWWWWWWW#..
.#WWWWWW######..
.#WWWWW#oWWoo#..
.#WWWWW#oWoooo#.
.#WWWWW#oooooo#.
.#WWWWW#ooooo#..
.#WWWWWW#####...
..#WWWWWWWWW#...
"""
_low = {
    'd0': """
..##oooooooo##..
.#WW#WWWWWW#WW#.
.#WW#WooooW#WW#.
.#WW#WWWWWW#WW#.
.#oo#WWWWWW#oo#.
..##.#WWWW#.##..
.....#WWWW#.....
....#WW##WW#....
....#oo##oo#....
....########....
""", 'd1': """
..##oooooooo##..
.#WW#WWWWWW#WW#.
#WW##WooooW#WW#.
#oo##WWWWWW#oo#.
.##.#WWWWWW###..
....#WWWWWW#....
....#WWW#WW#....
....#oo##oo#....
....####.##.....
................
""", 'u0': """
..##WooooooW##..
.#WW#oooooo#WW#.
.#WW#o#oo#o#WW#.
.#WW#oooooo#WW#.
.#oo#oooooo#oo#.
..##.######.##..
.....#WWWW#.....
....#WW##WW#....
....#oo##oo#....
....########....
""", 'u1': """
..##WooooooW##..
.#WW#oooooo#WW#.
#WW##o#oo#o#WW#.
#oo##oooooo#oo#.
.##.#oooooo###..
....########....
....#WWW#WW#....
....#oo##oo#....
....####.##.....
................
""", 'r0': """
..###oooooo#....
.#oo#WWWWWW#....
.#oo#WW#WWW#....
.#oo#WW#WWW#....
.#oo#WW#ooW#....
..###WW##o##....
....#WWWWW#.....
....#WWWWW#.....
....#ooooo##....
....########....
""", 'r1': """
..###oooooo#....
.#oo#WWWWWW##...
.#oo#WWW##WWo#..
.#oo#WWWWW#oo#..
.#oo#WWWWWW##...
..##WWWWWWWW#...
..#WWW###WWW##..
..#ooo#.#Wooo#..
..####...#####..
................
""", 'r2': """
..###oooooo#....
.#oo#WWWWWW#....
.#oo###WWWW#....
.#oo#oo#WWW#....
.#oo####WWW#....
..###WWWWW#.....
....#WWWWW#.....
...#oo#WWW#.....
....###ooo##....
......######....
"""}
_cheer = """
#oo#.######.#oo#
#WW##WWWWWW##WW#
#WWWWWWWWWWWWWW#
.#WWWWWWWWWWWW#.
.#WW########WW#.
.#W#oWWoooooo#W.
.#W#oWoooooooo#.
.#W#ooooooooo#W.
.#WW########WW#.
..#WWWWWWWWWW#..
...#oooooooo#...
....#WWWWWW#....
....#WooooW#....
....#WWWWWW#....
....#WWWWWW#....
....#WWWWWW#....
.....#WWWW#.....
....#WW##WW#....
....#oo##oo#....
....########....
"""


def art(s):
    g = np.array([['.Wo#'.index(c) for c in l] for l in s.strip().split('\n')])
    return place(g, 16, 32)


def hero_frames():
    """facing down, up, right: standing, two steps, in the air; then cheering"""
    o = []
    for t, d in ((_top_d, 'd'), (_top_u, 'u'), (_top_r, 'r')):
        f0, f1 = art(t + _low[d + '0'].strip()), art(t + _low[d + '1'].strip())
        f2 = art(t + _low['r2'].strip()) if d == 'r' else f1[:, ::-1]
        if d == 'd':                              # keep the glint on the same side of the visor
            f2 = f2.copy(); f2[:22] = f1[:22]
        o += [f0, f1, f2]
    return o + [art(_cheer)]


# ------------------------------------------------------------------ tiles
def bits(t):
    """8x8 pixels of 0-3 -> 16 bytes"""
    t = np.asarray(t).reshape(-1, 8, 8).astype(np.uint8)
    return np.stack([np.packbits(t & 1, -1)[..., 0], np.packbits(t >> 1, -1)[..., 0]], -1).tobytes()


def cut(ix):
    h, w = ix.shape
    return ix.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8)


def objs(ix):
    """8x16 sprite order: column by column inside each 16 pixel row"""
    h, w = ix.shape
    return bits(np.vstack([cut(ix[y:y + 16, x:x + 8]) for y in range(0, h, 16) for x in range(0, w, 8)]))


def pal15(p):
    q = np.clip(np.round(np.asarray(p) * 31), 0, 31).astype(int)
    return (q[..., 0] | q[..., 1] << 5 | q[..., 2] << 10).astype('<u2').tobytes()


BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


def picture(im, npal, most, amt=.05, seed=0):
    """colour picture -> tiles, map, attributes, palettes; every tile picks one of npal palettes of four colours"""
    h, w = im.shape[:2]
    px = np.clip(im + np.tile(BAY, (h // 4, w // 4))[..., None] * amt, 0, 1).reshape(h // 8, 8, w // 8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 64, 3)
    src = im.reshape(h // 8, 8, w // 8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 64, 3)
    r = np.random.RandomState(seed)
    f = np.concatenate([px.mean(1) * 1.5, px.std(1)], 1)
    c = kmeans(f, npal, seed)
    a = ((f[:, None] - c) ** 2).sum(-1).argmin(1)
    pals = np.zeros((npal, 4, 3))
    for it in range(9):
        for k in range(npal):
            q = src[a == k].reshape(-1, 3)
            if len(q):
                pals[k] = kmeans(q, 4, it, 2)
        pals = np.round(pals * 31) / 31
        e = np.stack([((px[:, :, None] - p) ** 2).sum(-1).min(-1).sum(-1) for p in pals], 1)
        a = e.argmin(1)
        for k in range(npal):                     # an unused palette takes the worst tile
            if not (a == k).any():
                a[e.min(1).argmax()] = k
                e[e.min(1).argmax()] = 0
    pals = np.stack([p[np.argsort(-lum(p))] for p in pals])
    ix = ((px[:, :, None] - pals[a][:, None]) ** 2).sum(-1).argmin(-1)
    return merge(ix.reshape(-1, 8, 8), a, pals, most, w // 8)


def grey(im, most, gamma=1.0):
    """the same picture in four greys"""
    h, w = im.shape[:2]
    v = np.clip(lum(im), 0, 1) ** gamma * 3
    ix = 3 - np.clip(np.round(v + np.tile(BAY, (h // 4, w // 4)) * .8), 0, 3).astype(int)
    return merge(cut(ix), np.zeros(h * w // 64, int), np.array([[1, 1, 1], [.66] * 3, [.33] * 3, [0, 0, 0]])[None], most, w // 8)


def merge(t, a, pals, most, w):
    """share equal tiles, then the most similar ones until they fit"""
    u, inv = np.unique(t.reshape(-1, 64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    pa = np.zeros((len(u), 64, 3)); n = np.bincount(inv, minlength=len(u)).astype(float)
    for i, k in enumerate(inv):
        pa[k] = pals[a[i]][u[k]]
    alive = np.ones(len(u), bool)
    if len(u) > most:
        d = ((pa[:, None] - pa[None]) ** 2).sum((-1, -2)) * np.minimum(n[:, None], n[None])
        idx = np.abs(u[:, None].astype(int) - u[None]).sum(-1)
        d = d + idx * .02 * np.minimum(n[:, None], n[None])
        np.fill_diagonal(d, 1e9)
        while alive.sum() > most:
            i, j = np.unravel_index(d.argmin(), d.shape)
            if n[i] > n[j]:
                i, j = j, i
            inv[inv == i] = j; n[j] += n[i]; alive[i] = False
            d[i] = d[:, i] = 1e9
    new = np.cumsum(alive) - 1
    return bits(u[alive]), (new[inv].astype(np.uint8) if most < 256 else new[inv]), a.astype(np.uint8), pals, int(alive.sum()), w


# ------------------------------------------------------------------ worlds
class World:
    def __init__(s, i, R):
        s.i, s.R = i, R
        r = s.r = np.random.RandomState(300 + i)
        y, x = np.mgrid[0:N, 0:N]
        p = np.stack([x, y], -1) / N
        k = 5.5
        h = A.TorusNoise(40 + i * 7, k).fbm(p, 1, 3) + .25 * A.TorusNoise(41 + i * 7, k).fbm(p, 3, 2)
        w, l1, l2 = SHAPE[i]
        s.sun = np.cos((p[..., 0] - .5) * 2 * np.pi)
        W, L1, L2 = s.tidy(h < w), s.tidy(h > l1), s.tidy(h > l2)
        g = lambda m, n: any_near(m, n)
        L1 &= ~g(W, 2)
        L1 = s.tidy(L1)
        L2 &= ~g(~L1, 2)
        L2 = s.tidy(L2)
        s.lv = L1 * 1 + L2 * 1
        s.water = W
        s.spots()

    def tidy(s, m):
        """no feature thinner than two cells, no gap thinner than three"""
        for _ in range(6):
            a = m.copy()
            m = opened(m, 3)
            m = ~opened(~m, 3)
            if (a == m).all():
                break
        return m

    def spots(s):
        r = s.r
        flat = lambda x, y, w, h: all(not s.water[(y + j) % N, (x + i) % N] and s.lv[(y + j) % N, (x + i) % N] == s.lv[y % N, x % N] for j in range(h) for i in range(w))
        s.poi = []
        want = [(5, 5, lambda q, x, y: s.sun[y, x] > .5 and s.lv[y, x] == 0), (5, 5, lambda q, x, y: tor(q[0], (x, y)) > 24),
                (3, 4, lambda q, x, y: s.sun[y, x] > -.2 and tor(q[0], (x, y)) < 26), (3, 4, lambda q, x, y: s.lv[y, x] > 0), (3, 4, lambda q, x, y: s.sun[y, x] < -.3), (5, 5, lambda q, x, y: True)]
        for w, h, c in want:
            for t in range(60000):
                x, y = r.randint(N, size=2)
                if t < 30000 and not c(s.poi, x, y):
                    continue
                if flat(x, y, w, h) and all(tor(q, (x, y)) > (15 if t < 50000 else 11) for q in s.poi):
                    s.poi.append((x, y))
                    break
            else:
                raise SystemExit(f'world {s.i}: no spot')
        s.used = np.zeros((N, N), bool)
        for (x, y), (w, h, _) in zip(s.poi, want):
            for j in range(-1, h + 1):
                for i in range(-1, w + 1):
                    s.used[(y + j) % N, (x + i) % N] = True


def tor(a, b):
    d = [min(abs(p - q), N - abs(p - q)) for p, q in zip(a, b)]
    return np.hypot(*d)


def any_near(m, n):
    o = m.copy()
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            o |= np.roll(m, (j, i), (0, 1))
    return o


def opened(m, n):
    e = m.copy()
    for j in range(n):
        for i in range(n):
            e &= np.roll(m, (-j, -i), (0, 1))
    o = e.copy()
    for j in range(n):
        for i in range(n):
            o |= np.roll(e, (j, i), (0, 1))
    return o


def edge(m, x, y):
    """16x16 distances (pixels) from this cell's points to the nearest neighbour in m, with round corners"""
    q = lambda i, j: m[(y + j) % N, (x + i) % N]
    d = np.full((16, 16), 99.)
    for qy in (0, 1):
        for qx in (0, 1):
            sx, sy = 2 * qx - 1, 2 * qy - 1
            v = np.arange(8) + .5
            dx, dy = np.meshgrid(v if not qx else v[::-1] * 1, v if not qy else v[::-1] * 1)
            if qx:
                dx = 8 - np.arange(8)[None] - .5 + np.zeros((8, 1))
            if qy:
                dy = 8 - np.arange(8)[:, None] - .5 + np.zeros((1, 8))
            a, b, c = q(sx, 0), q(0, sy), q(sx, sy)
            if a and b:
                e = 10 - np.hypot(np.maximum(10 - dx, 0), np.maximum(10 - dy, 0))
            elif a:
                e = dx
            elif b:
                e = dy
            elif c:
                e = np.hypot(dx, dy)
            else:
                continue
            d[qy * 8:qy * 8 + 8, qx * 8:qx * 8 + 8] = e
    return d


def stamps(s):
    """little ground details, 8 variants of 16x16"""
    i, r = s.i, np.random.RandomState(60 + s.i)
    o = [np.zeros((16, 16), int) for _ in range(6)]

    def put(g, x, y, t):
        for j, l in enumerate(t):
            for k, c in enumerate(l):
                if c != '.':
                    g[y + j, x + k] = int(c)
    if i in (0, 5, 3):
        tuft, dot = ['2..2', '.22.'], ['.1.', '121', '.1.']
        for x, y in ((1, 2), (10, 5), (4, 11)): put(o[1], x, y, tuft)
        for x, y in ((3, 4), (11, 11)): put(o[2], x, y, tuft)
        for x, y in ((2, 2), (10, 9)): put(o[3], x, y, dot)
        put(o[3], 9, 2, tuft)
        for x, y in ((0, 1), (6, 0), (11, 2), (3, 6), (9, 7), (0, 11), (6, 12), (12, 12)): put(o[4], x, y, ['2..2', '3223'])
        put(o[5], 5, 6, ['.33.', '3113', '.33.'])
    elif i == 1:
        for y in (3, 9, 14): put(o[1], 1, y, ['..222222......', '22......222222'])
        put(o[2], 3, 5, ['.222222.', '2......2'])
        put(o[3], 4, 4, ['11.', '1..']); put(o[3], 11, 10, ['.2', '22'])
        for y in (1, 6, 11): put(o[4], 0, y, ['....22222.......', '1222.....2221111'])
        put(o[5], 6, 7, ['.22.', '2113', '.33.'])
    elif i == 2:
        put(o[1], 2, 3, ['.2222.', '2....2']); put(o[1], 9, 10, ['222.', '...2'])
        put(o[2], 4, 9, ['2', '.']); put(o[2], 11, 3, ['2'])
        put(o[3], 5, 5, ['..2..', '.222.', '..2..'])
        for x, y in ((1, 2), (9, 1), (4, 8), (11, 9)): put(o[4], x, y, ['.222', '2...'])
        put(o[5], 5, 6, ['.22.', '2112', '.33.'])
    else:
        put(o[1], 0, 4, ['2.........', '.22....22.', '...2222..2']); put(o[1], 8, 10, ['..22', '22..'])
        put(o[2], 9, 3, ['2.', '.2', '.2'])
        put(o[3], 3, 6, ['.22.', '2332', '.22.']); put(o[3], 11, 12, ['1'])
        put(o[4], 1, 1, ['22......222', '..22..22...', '....33.....', '...2..2....', '..2....22..', '22.......22'])
        put(o[5], 5, 6, ['.11.', '1223', '.33.'])
    return o


def water(s, f):
    """16x16 waves, frame f of 4"""
    g = np.full((16, 16), 2)
    if s.i == 2:                             # frozen: scratches instead of waves
        for k in range(5):
            g[4 + k, 9 - k] = 1
        for k in range(3):
            g[11 + k, 13 - k] = 1; g[13 - k, 3 + k] = 3
        return g
    for y, x, l in ((2, 1, 6), (7, 9, 6), (12, 3, 5)):
        for k in range(l):
            yy = y + (1 if k in (0, l - 1) else 0)
            g[yy, (x + k + f * 2) % 16] = 3
            if 0 < k < l - 2:
                g[yy + 1, (x + k + f * 2) % 16] = 1 if s.i != 4 else 3
    return g


def build_world(a):
    i, R = a
    s = World(i, R)
    r = s.r
    look = [np.array([rgb(c) for c in l.split()]) for l in LOOK[i][:3]]
    base = look[0][0]
    G, WT, RK = look[0], np.vstack([base, look[1]]), np.vstack([base, look[2]])
    # --- cells: index picture, palette per tile, type
    tiles, cells, order = {}, {}, []

    def tile(t):
        k = t.astype(np.uint8).tobytes()
        if k not in tiles:
            tiles[k] = len(order)
            order.append(t)
        return tiles[k]
    tile(np.zeros((8, 8), int))
    wt = [cut(water(s, f)) for f in range(4)]
    WAT = len(order)
    for t in wt[0]:
        order.append(t)                      # animated: never shared with anything else
    meta = []

    def cell(ix, pal, typ, pri=0, raw=None):
        """raw: tile numbers given directly"""
        pal = [pal] * 4 if np.isscalar(pal) else pal
        t = raw if raw is not None else [tile(q) for q in cut(ix)]
        k = (*t, *[p | (pri << 7) for p in pal], typ)
        if k not in cells:
            cells[k] = len(meta)
            meta.append(k)
        return cells[k]
    st = stamps(s)
    mp = np.zeros((N, N), int)
    fl = A.TorusNoise(900 + i, 6)
    yy, xx = np.mgrid[0:N, 0:N]
    lush = fl.fbm(np.stack([xx, yy], -1) / N, 2, 2)
    face = np.zeros((N, N), bool)
    for y in range(N):
        for x in range(N):
            up = s.lv[(y - 1) % N, x]
            face[y, x] = up > s.lv[y, x]
    s.face = face
    wob = np.array([0, .5, .9, .6, 0, -.4, -.6, -.3, .2, .7, .8, .3, -.2, -.5, -.4, -.1])
    for y in range(N):
        for x in range(N):
            lv = s.lv[y, x]
            if s.water[y, x]:
                mp[y, x] = cell(None, 1, F_WATER, raw=[WAT + k for k in range(4)])
                continue
            if face[y, x]:
                L, Rr = not face[y, (x - 1) % N] or s.lv[y, x - 1] != lv, not face[y, (x + 1) % N] or s.lv[y, (x + 1) % N] != lv
                g = np.full((16, 16), 2)
                g[0:2] = 1
                for cx, a0, b0 in ((2, 3, 13), (7, 2, 9), (7, 11, 14), (11, 4, 14), (15, 3, 8)):
                    g[a0:b0, cx] = 3
                for cx, a0, b0 in ((3, 3, 10), (8, 4, 9), (12, 5, 12), (0, 6, 11)):
                    g[a0:b0, cx] = 1
                g[13:15][(np.add.outer(np.arange(2), np.arange(16)) % 3) == 0] = 3
                g[15] = 3
                e = np.full(16, 99)
                if L:
                    g[:, 0] = 3; g[:14, 1] = 1; g[14:, 0] = 0
                if Rr:
                    g[:, 15] = 3; g[14:, 15] = 0
                mp[y, x] = cell(g, 2, F_FACE | lv)
                continue
            low = s.lv < lv
            if lv and low[(np.array([-1, -1, -1, 0, 0, 1, 1, 1]) + y) % N, (np.array([-1, 0, 1, -1, 1, -1, 0, 1]) + x) % N].any():
                d = edge(low, x, y)
                w2 = d + wob[None] * .5
                g = np.where(d < 1, 3, np.where(w2 < 3, 1, np.where(w2 < 4, 2, 0)))
                if low[(y - 1) % N, x]:            # the far edge needs less rock
                    g = np.where((np.arange(16)[:, None] < 8) & (d >= 2.4), 0, g)
                mp[y, x] = cell(g, 2, lv)
                continue
            if any_near8(s.water, x, y):
                d = edge(s.water, x, y)
                w2 = d + wob[None] * .7 + wob[:, None] * .7
                g = np.where(w2 < 1.6, 2, np.where(w2 < 2.4, 3, np.where(w2 < 6.6, 1, np.where((w2 < 7.6) & ((xx[:16, :16] + yy[:16, :16]) % 2 == 0), 1, 0))))
                mp[y, x] = cell(g, 1, lv)
                continue
            v = r.uniform()
            k = 0 if v < .5 else 1 if v < .68 else 2 if v < .86 else 3 if v < .94 else 5 if v < .96 else 0
            if lush[y, x] > .16 and v < .9:
                k = 4
            mp[y, x] = cell(st[k], 0, lv)
    s.ground = {lv: [cell(st[k], 0, lv) for k in (0, 1, 2)] for lv in range(3)}
    # --- things on the ground
    taken = s.used | s.water | face | np.roll(face, -1, 0)
    pr = [q for q in s.R if q[0] == 'prop' and q[1] == i]
    ims = {k[2]: s.R[k] for k in pr}
    f = {n: stretch([v]) for n, v in ims.items()}
    # every prop tile chooses one of three palettes that all contain the ground colour
    rows = []
    for n, (im, al) in ims.items():
        w, h = -(-im.shape[1] // 16) * 16, -(-im.shape[0] // 16) * 16
        c, m, ol = np.zeros((h, w, 3)), np.zeros((h, w), int), outline(al)
        y0, x0 = h - im.shape[0], (w - im.shape[1]) // 2
        c[y0:, x0:x0 + im.shape[1]] = f[n](im)
        m[y0:, x0:x0 + im.shape[1]] = np.where(al, 1, np.where(ol, 2, 0))
        rows.append((n, c, m))
    T, Tm = np.vstack([cut3(c) for _, c, _ in rows]), np.vstack([cut(m) for _, _, m in rows])
    own = np.concatenate([[k] * (m.size // 64) for k, (_, _, m) in enumerate(rows)])
    pals = prop_pals(T, Tm, own, base, i)
    P3, assign, ixs = pals
    k0, props = 0, {}
    for n, c, m in rows:
        h, w = m.shape
        cnt = h * w // 64
        q = ixs[k0:k0 + cnt].reshape(h // 8, w // 8, 8, 8).transpose(0, 2, 1, 3).reshape(h, w)
        props[n] = (q, assign[k0:k0 + cnt].reshape(h // 8, w // 8), m)
        k0 += cnt
    flora = B.FLORA[i]
    s.where = {}

    def put(n, x, y):
        """a prop whose lower left cell is x, y"""
        q, a, m = props[n]
        H, Wd = q.shape[0] // 16, q.shape[1] // 16
        lv = s.lv[y, x]
        for j in range(H):
            for k in range(Wd):
                yy_, xx_ = (y - H + 1 + j) % N, (x + k) % N
                if taken[yy_, xx_] or s.lv[yy_, xx_] != lv or any_near8(s.water, xx_, yy_) or edge_near(s.lv, xx_, yy_):
                    return False
        sid = flora.index(n) + 1 if n in flora else 0
        for j in range(H):
            for k in range(Wd):
                yy_, xx_ = (y - H + 1 + j) % N, (x + k) % N
                sub = q[j * 16:j * 16 + 16, k * 16:k * 16 + 16]
                if not sub.any():
                    continue
                foot = j == H - 1 and (Wd == 1 or sub[8:].any())
                small = H == 1
                solid = foot and not ('bloom' in n or 'flower' in n or 'bulb' in n)
                mp[yy_, xx_] = cell(sub, [2 + 1 + v for v in a[j * 2:j * 2 + 2, k * 2:k * 2 + 2].ravel()], lv | (F_SOLID if solid else 0) | (sid << 5), pri=0 if foot or small else 1)
                taken[yy_, xx_] = True
        s.where.setdefault(n, []).append((x, y))
        return True
    dens = {}
    for q in planets.make()[i].props:
        if q[0] in props:
            H, Wd = props[q[0]][0].shape
            dens[q[0]] = 95 if H > 24 else 75
    grove = {n: A.TorusNoise(hash_(n) % 997, 6) for n in props}
    for n, c in dens.items():
        done = 0
        for t in range(9000):
            x, y = r.randint(N, size=2)
            if t < 7000 and grove[n](np.array([x, y]) / N, 1.0) < .08:
                continue
            done += put(n, x, y)
            if done >= c:
                break
    # --- places: 36 tiles from SLOT on hold whichever big building is near
    slot = {}
    big = {'ship': s.R['ship', 'top'], 'temple': s.R['temple',], 'mark': s.R['mark', i]}
    pp = [None] * 4
    for k, (n, shot) in enumerate(big.items()):
        if n == 'ship':
            ix = np.where(shot[1], suit(shot[0]), np.where(outline(shot[1]), 3, 0))
            pal = np.array([rgb('f8f8ff'), rgb('f08828'), rgb('282848')])
        else:
            pal, (ix,) = three([shot])
        ix = place(ix, 48, 48)
        slot[n] = bits(cut(ix))
        pp[k] = np.vstack([base, pal])
        x, y = s.poi[(0, 1, 5)[k]]
        lv = s.lv[y, x]
        for j in range(3):
            for m in range(3):
                raw = [SLOT + (j * 2 + b) * 6 + m * 2 + c for b in (0, 1) for c in (0, 1)]
                typ = lv | (F_SOLID if (j > 0 or n != 'mark') and not (n == 'temple' and j == 2) else 0) | {'ship': T_SHIP, 'temple': T_TEMPLE, 'mark': 4}[n] << 5
                mp[y + 1 + j - (N if y + 1 + j >= N else 0), (x + 1 + m) % N] = cell(None, 6, typ, pri=1 if n == 'mark' and j == 0 else 0, raw=raw)
    pal, (p0, p1) = three([s.R['pylon', 0], s.R['pylon', 1]])
    pp[3] = np.vstack([base, pal])
    lit = np.vstack([base, rgb('f0fff8'), rgb('40e0b0'), pal[2]])
    p0 = place(p0, 16, 32)
    ids = {}
    for lv in range(3):
        for part, ix in ((0, p0[:16]), (1, p0[16:])):
            ids[lv, part] = cell(ix, 6, lv | T_PYLON << 5 | (F_SOLID if part else 0), pri=1 - part)
    for k in (2, 3, 4):
        x, y = s.poi[k]
        for part in (0, 1):
            mp[(y + 1 + part) % N, (x + 1) % N] = ids[s.lv[y, x], part]
    # --- crystals and animals
    free = [(x, y) for y in range(N) for x in range(N) if not taken[y, x] and not edge_near(s.lv, x, y) and not any_near8(s.water, x, y)]
    r.shuffle(free)
    s.gap = 7.5 if i != 5 else 4.5
    cr = []
    for q in free:
        if len(cr) < 20 and all(tor(q, c) > s.gap for c in cr):
            cr.append(q)
    sp = []
    for q in free[::-1]:
        if len(sp) < 21 and all(tor(q, c) > s.gap * .8 for c in sp):
            sp.append(q)
    mobs, mpal = b'', []
    for c in M.FAUNA[i]:
        p, ims_ = three([s.R['mob', i, c[0], d, k] for d in range(3) for k in range(2)])
        mpal.append(np.vstack([[0, 0, 0], p]))
        mobs += b''.join(objs(place(q, 16, 16, bottom=c[1] != M.FLY)) for q in ims_)
    assert len(meta) <= 256 and len(order) <= SLOT, (i, len(meta), len(order))
    assert len(cr) == 20 and len(sp) == 21, (i, len(cr), len(sp))
    # --- light: eight steps from noon to midnight
    bg = [G, WT, RK, *[np.vstack([base, p]) for p in P3]]
    dusk, night = rgb(LOOK[i][3]), rgb(LOOK[i][4])

    def light(p, t, glow=False):
        p = np.asarray(p)
        d = np.clip(1 - abs(t - 3.2) / 2.2, 0, 1)
        n = smooth(3, 7, t)
        q = lerp(p, p * (dusk * .75 + .35), d * .8)
        return np.clip(lerp(q, lum(p)[..., None] * night * .55 + p * night * .62, n), 0, 1)
    lights = b''
    for t in range(8):
        w_ = [light(p, t) for p in bg]
        if i in (3, 4):                        # goo and lava keep glowing
            w_[1] = np.vstack([w_[1][0], lerp(w_[1][1], WT[1], .5), WT[2], WT[3]])
        lights += pal15(np.concatenate(w_)) + b''.join(pal15(light(p, t)) for p in pp) + pal15(np.vstack([light(pp[3], t)[0], lit[1:]])) + b''.join(pal15(light(p, t * .75)) for p in mpal)
    # --- picture of the whole world, for the map, the globes and previews
    lut = [G, WT, RK, *[np.vstack([base, p]) for p in P3], pp[0], G]
    allt = np.zeros((256, 8, 8), int); allt[:len(order)] = np.stack(order)
    pic = np.zeros((N * 16, N * 16, 3))
    for y in range(N):
        for x in range(N):
            c = meta[mp[y, x]]
            for q in range(4):
                if c[q] >= SLOT:
                    n = {4: 'mark', 5: 'temple', 7: 'ship'}[c[8] >> 5]
                    b = np.frombuffer(slot[n], np.uint8).reshape(-1, 8, 2)[c[q] - SLOT]
                    t = np.unpackbits(b[:, 0:1], -1) + 2 * np.unpackbits(b[:, 1:], -1)
                    pl = pp[('ship', 'temple', 'mark').index(n)]
                else:
                    t = allt[c[q]]; pl = pp[3] if c[4 + q] & 7 == 6 else lut[c[4 + q] & 7]
                pic[y * 16 + q // 2 * 8:y * 16 + q // 2 * 8 + 8, x * 16 + q % 2 * 8:x * 16 + q % 2 * 8 + 8] = pl[t]
    m = np.array(meta + [(0,) * 9] * (256 - len(meta)), np.uint8)
    pts = bytes(v for q in s.poi + cr + sp for v in q)
    data = dict(map=mp.astype(np.uint8).tobytes(), mt=m[:, :4].T.tobytes(), ma=m[:, 4:8].T.tobytes(), ty=m[:, 8].tobytes(), pts=pts, light=lights,
                wat=b''.join(bits(t) for t in wt), slots=b''.join(slot[n] for n in ('ship', 'temple', 'mark')), mobs=mobs, tiles=bits(np.stack(order)))
    return data, pic, dict(nt=len(order), nm=len(meta), wat=WAT, ground=s.ground, poi=s.poi, lv=s.lv, water=s.water, mpal=mpal, base=base)


def hash_(n):
    return sum(ord(c) * 31 ** k for k, c in enumerate(n))


def any_near8(m, x, y):
    return any(m[(y + j) % N, (x + i) % N] for j in (-1, 0, 1) for i in (-1, 0, 1))


def edge_near(lv, x, y):
    return any(lv[(y + j) % N, (x + i) % N] != lv[y, x] for j in (-1, 0, 1) for i in (-1, 0, 1))


def cut3(c):
    h, w = c.shape[:2]
    return c.reshape(h // 8, 8, w // 8, 8, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 8, 8, 3)


def prop_pals(T, Tm, own, base, seed):
    """three palettes of light, mid, dark for all prop tiles -> palettes, palette per tile, indices"""
    use = [(Tm[k] == 1).sum() > 0 for k in range(len(T))]
    a = own % 3
    P = np.zeros((3, 3, 3))
    best = None
    for start in range(8):
        r = np.random.RandomState(seed * 10 + start)
        a = r.randint(3, size=own.max() + 1)[own]
        for it in range(8):
            for k in range(3):
                q = [T[j][Tm[j] == 1] for j in range(len(T)) if a[j] == k and use[j]]
                if q:
                    c = kmeans(np.vstack(q), 2, it, 2)
                    c = c[np.argsort(-lum(c))]
                    P[k] = np.vstack([c, np.clip(c[1] * .28 + [.03, .03, .09], 0, 1)])
            e = np.array([[((T[j][Tm[j] == 1][:, None] - P[k]) ** 2).sum(-1).min(-1).sum() if use[j] else 0 for k in range(3)] for j in range(len(T))])
            a = e.argmin(1)
        t = e.min(1).sum()
        if best is None or t < best[0]:
            best = (t, P.copy(), a.copy())
    _, P, a = best
    ix = np.zeros(Tm.shape, int)
    for j in range(len(T)):
        ix[j] = np.where(Tm[j] == 1, ((T[j][:, :, None] - P[a[j]]) ** 2).sum(-1).argmin(-1) + 1, np.where(Tm[j] == 2, 3, 0))
    return P, a, ix


def get_shots():
    c = os.environ.get('GBC_CACHE')
    if c and os.path.exists(c + '/shots.pkl'):
        return pickle.load(open(c + '/shots.pkl', 'rb'))
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        R = dict(ex.map(snap, shots().items(), chunksize=4))
    if c:
        os.makedirs(c, exist_ok=True)
        pickle.dump(R, open(c + '/shots.pkl', 'wb'))
    return R


# ------------------------------------------------------------------ pictures
def ball(tex, d, i, sun=(-.55, .55, .63), spin=.2, sm=4):
    """a lit planet d pixels across -> colour, coverage"""
    n = d * sm
    y, x = ((np.mgrid[0:n, 0:n] + .5) / n * 2 - 1) * 1.0
    r = np.hypot(x, y)
    z = np.sqrt(np.maximum(1 - r * r, 0))
    lon, lat = np.arctan2(x, z) + spin * 2 * np.pi, np.arcsin(np.clip(-y, -1, 1))
    H = tex.shape[0]
    c = tex[((.5 - lat / np.pi * .7) * H).astype(int) % H, (lon / np.pi * .5 * H).astype(int) % H]
    if i in (0, 5, 2):
        q = np.stack([x, y * 1.7, z], -1)
        cl = smooth(.05, .4, Noise(70 + i).fbm(q + .25, 2.4, 4))
        c = lerp(c, 1, cl[..., None] * .8)
    l = np.clip(np.stack([x, -y, z], -1) @ norm(sun), 0, 1)[..., None]
    at = rgb(('8ad0ff', 'ffc890', 'd0f0ff', 'e0a0ff', 'ff8050', '90ffe8')[i])
    c = np.clip(c * (.10 + 1.05 * l ** .8) + (1 - z)[..., None] ** 2.2 * at * (l * .9 + .1), 0, 1)
    a = (r < 1).astype(float)
    red = lambda v: v.reshape(d, sm, d, sm, -1).mean((1, 3))
    al = red(a)
    return red(c * a[..., None]) / np.maximum(al, 1e-3), al[..., 0]


def stars(h, w, n, seed):
    im, r = np.zeros((h, w, 3)), np.random.RandomState(seed)
    for _ in range(n):
        im[r.randint(h), r.randint(w)] = lerp(rgb('8090d8'), rgb('fff8e0'), r.uniform()) * r.uniform(.55, 1)
    return im


def over(im, c, a, x, y):
    h, w = a.shape
    y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y + h, im.shape[0]), min(x + w, im.shape[1])
    q, k = c[y0 - y:y1 - y, x0 - x:x1 - x], a[y0 - y:y1 - y, x0 - x:x1 - x, None]
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k) + q * k


def half(im, al, w):
    """shrink a picture with coverage to w pixels wide"""
    h = max(1, round(im.shape[0] * w / im.shape[1]))
    a = np.asarray(Image.fromarray(np.uint8(al * 255)).resize((w, h), Image.BOX)) / 255.
    c = np.asarray(Image.fromarray(np.uint8(np.clip(im * al[..., None], 0, 1) * 255)).resize((w, h), Image.BOX)) / 255.
    return np.clip(c / np.maximum(a, 1e-3)[..., None], 0, 1), a


SIZES = [8, 12, 16, 20, 24, 32, 40, 48, 56, 64, 72, 80, 88]


def pack(p):
    """tile count, width, height, palettes | palettes, map, attributes, tiles"""
    t, m, a, pals, n, w = p
    return bytes([n & 255, w, len(m) // w, len(pals)]) + pal15(pals) + m.tobytes() + a.tobytes() + t


def flight(tex, i, gate):
    """one body at every size, sharing palettes -> colour and grey blobs"""
    sheet = []
    for d in SIZES:
        n = -(-d // 8) * 8
        im = np.zeros((n, 88, 3))
        if gate is None:
            c, a = ball(tex, d, i)
        else:
            c, a = half(*gate, d)
        over(im, c, a, (n - d) // 2, (n - a.shape[0]) // 2)
        sheet.append(im)
    im = np.vstack(sheet)
    out = []
    for t, m, a, pals, n, w in (picture(im, 6, 9999, .04), grey(np.clip(im * 1.25, 0, 1), 9999)):
        pals = np.where(lum(pals)[..., None] < .07, 0, pals)
        t, b, y = np.frombuffer(t, np.uint8).reshape(-1, 16), b'', 0
        tab = b''
        for d in SIZES:
            k = -(-d // 8)
            g = np.concatenate([np.arange(k) + (y + j) * 11 for j in range(k)])
            tab += (4 + 64 + len(SIZES) * 2 + len(b)).to_bytes(2, 'little')
            b += bytes([k]) + a[g].astype(np.uint8).tobytes() + t[m[g]].tobytes()
            y += k
        out.append(bytes(4) + (pal15(pals) + bytes(64))[:64] + tab + b)
    return out


def portraits(a):
    i, k, im, al = a
    c = np.zeros((56, 56, 3)) + rgb('182048')
    yy, xx = np.mgrid[0:56, 0:56]
    c = lerp(c, rgb('5078c0'), np.clip(1 - np.hypot(xx - 28, yy - 30) / 34, 0, 1)[..., None])
    h, w = al.shape
    f = np.clip(pop(im, 1.15) * 1.12, 0, 1)
    ol = outline(al)
    x, y = (56 - w) // 2, (56 - h) // 2
    over(c, np.zeros((h, w, 3)) + rgb('101028'), ol.astype(float), x, y)
    over(c, f, al.astype(float), x, y)
    return pack(picture(c, 5, 49, .05)), pack(grey(c, 49))


def arrival(a):
    i, tex, gate, ship = a
    im = stars(104, 160, 55, 20 + i)
    if i < 6:
        c, al = ball(tex, 230, i, sun=(-.45, .75, .5), spin=.35, sm=2)
        at = rgb(('4aa8ff', 'ff9850', 'a0e0ff', 'c060ff', 'ff5020', '40e0d0')[i])
        yy, xx = np.mgrid[0:104, 0:160]
        d = np.hypot(xx - 84, yy - 149)
        im = im + (np.clip(1 - (d - 115) / 15, 0, 1) ** 2 * (d >= 114))[..., None] * at * .7
        over(im, c, al, 84 - 115, 149 - 115)
    else:
        yy, xx = np.mgrid[0:104, 0:160]
        d, an = np.hypot(xx - 80, yy - 52), np.arctan2(yy - 52, xx - 80)
        sw = np.clip(1 - d / 38, 0, 1) * (.65 + .35 * np.sin(an * 3 + d * .28))
        if i == 7:
            im = im * (d > 36)[..., None] + sw[..., None] * rgb('60e8ff') * 1.2 + (sw ** 3)[..., None] * rgb('ffffff')
        c, al = half(*gate, 96)
        over(im, c, al, 32, 52 - al.shape[0] // 2)
    if i == 8:
        im = stars(104, 160, 70, 77)
        c, al = ball(tex, 60, 0, spin=.6)
        over(im, c, al, 112, 58)
        over(im, pop(ship[0], 1.2), ship[1].astype(float), 18, 16)
    im = np.clip(im, 0, 1)
    return pack(picture(im, 7, 190, .05, i)), pack(grey(im * 1.15, 190))


def title(a):
    tex, ship = a
    im = stars(144, 160, 46, 5)
    c, al = ball(tex, 190, 0, sun=(-.5, .72, .5), spin=.3, sm=2)
    yy, xx = np.mgrid[0:144, 0:160]
    d = np.hypot(xx - 104, yy - 165)
    im = im + (np.clip(1 - (d - 95) / 13, 0, 1) ** 2 * (d >= 94))[..., None] * rgb('4aa8ff') * .8
    over(im, c, al, 104 - 95, 165 - 95)
    lg, la = B.logo(1)
    q = lambda v: np.asarray(Image.fromarray(np.uint8(np.clip(v, 0, 1) * 255)).resize((160, 40), Image.LANCZOS)) / 255.
    la2 = q(la)
    over(im, np.clip(q(lg * la[..., None]) / np.maximum(la2, .02)[..., None], 0, 1), la2, 0, 4)
    s = half(ship[0], ship[1].astype(float), 62)
    over(im, pop(s[0], 1.2), (s[1] > .45).astype(float), 14, 54)
    im = np.clip(im, 0, 1)
    im[118:, :] *= .999
    return pack(picture(im, 7, 200, .045, 3)), pack(grey(im * 1.1, 200))


# 5x7 letters as columns, space to tilde
FONT = """
0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402
3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000 0040340000 0008142241 1414141414 0041221408 0201590906
3E415D594E 7C1211127C 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E
7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43 007F414141 0204081020 004141417F 0402010204 4040404040
0003070800 2054547840 7F28444438 3844444428 384444287F 3854545418 00087E0902 18A4A49C78 7F08040478 00447D4000 2040403D00 7F10284400 00417F4000 7C04780478 7C08040478 3844444438
FC18242418 18242418FC 7C08040408 4854545424 04043F4424 3C4040207C 1C2040201C 3C4030403C 4428102844 4C9090907C 4464544C44 0008364100 0000770000 0041360800 0201020402
"""


def font():
    """5x7 letters, codes 32 to 126, drawn in colour 3"""
    h = bytes.fromhex(''.join(FONT.split()))
    o = []
    for k in range(95):
        g = np.zeros((8, 8), int)
        for x in range(5):
            for y in range(8):
                g[y, x + 1] = 3 * (h[k * 5 + x] >> y & 1)
        o.append(g)
    return np.stack(o)


# ------------------------------------------------------------------ small sprites and status bar, drawn by hand
def pix(s, w=8, h=16):
    g = np.array([['.123'.index(c) for c in l[:w].ljust(w, '.')] for l in s.split()])
    o = np.zeros((h, w), int)
    o[:g.shape[0], :g.shape[1]] = g
    return o


FX = [
    '........ ........ ........ ........ ........ ........ ........ ........ ........ ........ ..333333 33333333 33333333 ..333333',      # shadow, left half
    '..3333.. .321123. .321123. .321123. ..3113.. ..3223.. ...33... ...33...',                                                           # flame
    '..3223.. .321123. .321123. ..3113.. ..3113.. ...33...',
    '...33... ..3113.. .311113. 31111113 31111113 .311113. ..3113.. ...33...',                                                           # spark
    '3333.... 3111.... 313..... 31...... 3.......',                                                                                      # reticle corner
    '...33... ..3113.. .311113. 31111113 33311333 ..3113.. ..3113.. ..3333..',                                                           # arrow up
    '...33... ...313.. 3333113. 31111113 31111113 3333113. ...313.. ...33...',                                                          # arrow right
    '..333333 ..311113 ...31113 ..311113 .3111313 3111333. .313.... ..3.....',                                                           # arrow up right
    '.333333. 33122133 31333313 3133.313 33333133 ..331333 ..31333. ..3333.. ..3113.. ..3333..',                                         # question
    '...22... ..2..2.. .2....2. 2......2 2......2 .2....2. ..2..2.. ...22...',                                                           # ring piece
    '.33..33. 32133213 32211223 32222223 .322223. ..3223.. ...33...',                                                                    # heart
    '........ ........ ..3333.. .311113. 31133113 .33..33. ........ ........',                                                           # ripple
]
HUD = [
    '.33..33. 32233223 32222223 32222223 .322223. ..3223.. ...33... ........', '.11..11. 1..11..1 1......1 1......1 .1....1. ..1..1.. ...11... ........',
    '...33... ..3113.. .311113. 31131113 31131113 .311113. ..3113.. ...33...',
    '........ 33333333 ........ ........ ........ ........ 33333333 ........', '........ 33333333 11...... 11...... 11...... 11...... 33333333 ........',
    '........ 33333333 1111.... 1111.... 1111.... 1111.... 33333333 ........', '........ 33333333 111111.. 111111.. 111111.. 111111.. 33333333 ........',
    '........ 33333333 11111111 11111111 11111111 11111111 33333333 ........', '........ ......33 .....3.. .....3.. .....3.. .....3.. ......33 ........',
    '........ 33...... ..3..... ..3..... ..3..... ..3..... 33...... ........', '...11... ..1..1.. ...11... ...11... ...11... ..1111.. .111111. ........',
    '...33... ..3333.. ...33... ...33... ...33... ..3333.. .333333. ........', '...2.... ..22.... ..222.2. .222222. 22233222 22333322 .233332. ..2222..', '........ ' * 8,
]


def rock(n, seed=0):
    """a tumbling boulder n pixels wide, colours 1-3"""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1
    a, r, q = np.arctan2(y, x), np.hypot(x, y), np.random.RandomState(seed)
    ed = .86 + .1 * np.sin(a * 3 + 1 + seed) + .06 * np.sin(a * 5 + 2 * seed)
    l = -x * .6 - y * .8 + .25 * np.sin(x * 5 + seed) * np.sin(y * 6)
    g = np.where(l > .25, 1, np.where(l > -.45, 2, 3))
    for _ in range(3):
        cx, cy, cr = *q.uniform(-.45, .45, 2), q.uniform(.12, .26)
        if n > 10:
            d = np.hypot(x - cx, y - cy)
            g = np.where(d < cr, 3, np.where((d < cr * 1.5) & (y > cy) & (x > cx), 1, g))
    return np.where(r > ed, 0, np.where(r > ed - 2.2 / n, 3, g))


def tune(name, sg):
    """tempo, length, then four bytes per step: melody, arpeggio, bass (0 hold, 1 stop, else note), drum"""
    ev, n = audio.score(sg)
    g = np.zeros((n, 4), np.uint8)
    for t, ch, ins, note, vel, ln in sorted(ev, key=lambda e: e[0]):
        c = {7: 0, 3: 1, 4: 2}.get(ch)
        if c is not None:
            while note < 36: note += 12
            while note > 100: note -= 12
            g[t, c] = note - 34
            if c != 1 and t + ln < n and g[t + ln, c] == 0:
                g[t + ln, c] = 1
        elif ins == audio.KICK: g[t, 3] = 1
        elif ins == audio.SNR: g[t, 3] = 2
        elif ins == audio.HAT and not g[t, 3]: g[t, 3] = 3
    fr = int(round(59.73 * 15 / sg['bpm'] * 256))
    lead = {audio.LEAD: 0, audio.BELL: 1, audio.FLT: 2}.get(sg['lead'], 0)
    return bytes([fr & 255, fr >> 8, n & 255, n >> 8, lead, sg['drums'], 0, 0]) + g.tobytes()


def grab(im, al, w, h, pal=None):
    p, (ix,) = three([(im, al)], pal)
    return p, place(ix, w, h, bottom=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    R = get_shots()
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        W = list(ex.map(build_world, [(i, R) for i in range(6)]))
        tex = [np.asarray(Image.fromarray(np.uint8(w[1] * 255)).resize((256, 256), Image.BOX)) / 255. for w in W]
        gate = (np.clip(pop(R['gate',][0], 1.2) * 1.15, 0, 1), R['gate',][1].astype(float))
        fl = [ex.submit(flight, tex[min(i, 5)], i, gate if i == 6 else None) for i in range(7)]
        ar = [ex.submit(arrival, (i, tex[i if i < 6 else 0], gate, R['ship', 'big'])) for i in range(9)]
        ti = ex.submit(title, (tex[0], R['ship', 'big']))
        po = [ex.submit(portraits, (i, k, *R['big', i, n])) for i in range(6) for k, n in enumerate([c[0] for c in M.FAUNA[i]] + list(B.FLORA[i]) + ['mark'])]
        mm = []
        for w in W:                               # maps for the menu, 96 pixels square
            q = np.asarray(Image.fromarray(np.uint8(w[1] * 255)).resize((96, 96), Image.BOX)) / 255.
            mm.append((ex.submit(lambda_pic, q), pack(plan(w[0]))))
        fl, ar, ti, po, mm = [f.result() for f in fl], [f.result() for f in ar], ti.result(), [f.result() for f in po], [(a.result(), b) for a, b in mm]
    cons = ['// generated by tools/gbc.py', '#pragma once']
    d = lambda k, v: cons.append(f'#define {k} {v}')
    banks = {}
    # ---- bank 3: everything shared
    b = b''
    def add(k, v):
        nonlocal b
        d('A_' + k, f'0x{0x4000 + len(b):04x}')
        b += v
    add('FONT', bits(font()))
    add('HERO', b''.join(objs(f) for f in hero_frames()))
    fx = [objs(place(three([R['crystal', k]])[1][0], 8, 16)) for k in (0, 1, 2)] + [objs(place(three([R['shard', k]])[1][0], 16, 16)) for k in (0, 2)] + [objs(pix(s)) for s in FX]
    d('FXN', sum(map(len, fx)) // 16)
    add('FX', b''.join(fx))
    add('HUD', bits(np.stack([pix(s, 8, 8) for s in HUD])))
    sh = R['ship', 'top']
    add('SHIPTOP', objs(place(np.where(sh[1], suit(sh[0]), np.where(outline(sh[1]), 3, 0)), 48, 48)))
    for k in range(3):
        im, al = R['ship', k]
        add(f'SHIP{k}', objs(place(np.where(al, suit(im), np.where(outline(al), 3, 0)), 40, 32, bottom=False)))
    add('ROCK', b''.join(objs(place(rock(n), w, h, bottom=False)) for n, w, h in ((4, 8, 16), (7, 8, 16), (12, 16, 16), (22, 24, 32))))
    ic = b''
    ipal = []
    for i in range(6):
        c, a = ball(tex[i], 24, i)
        p, ix = grab(c, a > .5, 24, 24)
        ipal.append(np.vstack([rgb('080820'), p]))
        ic += bits(cut(ix))
    p, ix = grab(*(lambda q: (q[0], q[1] > .4))(half(*gate, 24)), 24, 24)
    ipal.append(np.vstack([rgb('080820'), p]))
    add('ICONS', ic + bits(cut(ix)))
    add('IPAL', b''.join(pal15(q) for q in ipal))
    obj = [np.vstack([[0, 0, 0], p]) for p in (np.array([rgb('ffffff'), rgb('f88c20'), rgb('202040')]), three([R['crystal', 0]])[0], np.array([rgb('fffad0'), rgb('ffb020'), rgb('90300c')]), np.array([rgb('ffb0b8'), rgb('f03850'), rgb('401028')]), np.array([rgb('c8b8a8'), rgb('887068'), rgb('382c38')]))]
    add('OPAL', b''.join(pal15(q) for q in obj))    # hero, crystal, gold, heart, rock
    songs = [tune(k, v) for k, v in audio.SONGS.items()]
    o = 0x4000 + len(b)
    d('A_SONGS', '{ ' + ', '.join(str(o + sum(map(len, songs[:k]))) for k in range(len(songs))) + ' }')
    b += b''.join(songs)
    banks[3] = b
    # ---- one bank per world, all laid out alike
    keys = ['map', 'mt', 'ma', 'ty', 'pts', 'light', 'wat', 'slots', 'mobs', 'tiles']
    o = 0x4000
    for k in keys:
        d('W_' + k.upper(), f'0x{o:04x}')
        o += len(W[0][0][k]) if k != 'tiles' else SLOT * 16
    assert o <= 0x8000, hex(o)
    for i, (dat, _, inf) in enumerate(W):
        banks[4 + i] = b''.join(dat[k] for k in keys)
    d('W_NT', '{ ' + ', '.join(str(w[2]['nt']) for w in W) + ' }')
    d('T_WAT', W[0][2]['wat'])
    d('SLOT', SLOT)
    cons.append('// cell for bare ground at each level, used when the ship leaves')
    d('W_BARE', '{ ' + ', '.join('{ ' + ', '.join(str(w[2]['ground'][l][0]) for l in range(3)) + ' }' for w in W) + ' }')
    # ---- pictures go wherever they fit; colour first, then grey
    n, tab = 10, []
    def store(pair):
        nonlocal n
        for v in pair:
            if len(banks.get(n, b'')) + len(v) > 0x4000:
                n += 1
            tab.append((n, 0x4000 + len(banks.get(n, b''))))
            banks[n] = banks.get(n, b'') + v
    order = [('TITLE', [ti]), ('ARRIVE', ar), ('MINI', mm), ('BIG', po), ('FLY', fl)]
    for k, l in order:
        d('P_' + k, len(tab) // 2)
        for q in l:
            store(q)
    cons.append('typedef struct { unsigned char bank; unsigned addr; } Pic;')
    cons.append('#ifdef DEFINE_TABLES\nconst Pic PICS[] = { ' + ', '.join(f'{{ {a}, 0x{c:04x} }}' for a, c in tab) + ' };')
    f = [int(round(2048 - 131072 / (440 * 2 ** ((m - 69) / 12)))) for m in range(36, 101)]
    cons.append('const unsigned FREQ[] = { ' + ', '.join(map(str, f)) + ' };\n#else\nextern const Pic PICS[];\nextern const unsigned FREQ[];\n#endif')
    d('NSIZE', len(SIZES))
    cons.append('enum { ' + ', '.join('MUS_' + k.upper() for k in audio.SONGS) + ' };')
    for f in os.listdir(OUT):
        if f.startswith('b') and f[1:3].isdigit():
            os.remove(f'{OUT}/{f}')
    for k, v in banks.items():
        assert len(v) <= 0x4000, (k, len(v))
        open(f'{OUT}/b{k:02d}.bin', 'wb').write(v)
        open(f'{OUT}/b{k:02d}.c', 'w').write(f'#pragma bank {k}\n#include <gbdk/platform.h>\n#include <gbdk/incbin.h>\nINCBIN(b{k:02d}, "gen/b{k:02d}.bin")\n')
    open(f'{OUT}/assets.h', 'w').write('\n'.join(cons) + '\n')
    print(len(banks), 'banks', sum(map(len, banks.values())), {k: w[2]['nt'] for k, w in enumerate(W)})
    if os.environ.get('GBC_CACHE'):
        for w, i in zip(W, range(6)):
            Image.fromarray(np.uint8(w[1] * 255)).save(os.environ['GBC_CACHE'] + f'/w{i}.png')


def plan(w):
    """the menu map for the grey Game Boy: flat shades for ground, plants, cliffs and water"""
    t = np.frombuffer(w['ty'], np.uint8)[np.frombuffer(w['map'], np.uint8)].reshape(64, 64)
    g = np.select([t & 4 > 0, t & 16 > 0, t & 8 > 0], [.33, 0., .66], 1.)
    g = g[np.arange(96) * 2 // 3][:, np.arange(96) * 2 // 3]
    return grey(np.repeat(g[..., None], 3, 2), 144)


def lambda_pic(q):
    return pack(picture(pop(q, 1.1), 6, 144, .03))


if __name__ == '__main__':
    main()
