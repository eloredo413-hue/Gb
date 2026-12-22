#!/usr/bin/env python3
"""Assets for the Game Boy Advance version.

The GBA has no 3D hardware, so the planets become wrapping height maps for a software voxel renderer
and every model is photographed from several angles into sprites."""
import os
import pickle
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import audio
import build as B
import models as M
import planets
import textures as T
from core import *

ROOT = B.ROOT
OUT = f'{ROOT}/gba/gen'
N, TPU, HPU = 1024, 7, 18            # map size, texels per unit, height steps per unit
W = N / TPU
# palette layout of a planet (must match main.c)
SKY, NSKY, SEA, FXC, COM, NCOM, LOC, NLOC, GND, NGND = 4, 24, 28, 44, 48, 48, 96, 64, 160, 96
INFO = [('3f8fe0', 'c4eaf2', 'ff9a60', '070b22'), ('d98a4a', 'ffe0a8', 'ff7038', '140b22'), ('5aa8e8', 'ecf8ff', 'ffb0b8', '081030'),
        ('6a3ab0', 'e09ae4', 'ff70a0', '150a2c'), ('5a2020', 'e0743a', 'ff4a18', '1c0812'), ('20a0d8', 'd4fff4', 'ffa070', '04122a')]


class TorusNoise:
    """2D gradient noise that repeats after one lap around the map"""
    def __init__(s, seed, k):
        r = np.random.RandomState(seed)
        s.p = np.tile(r.permutation(256), 3)
        a = r.uniform(0, 2 * np.pi, 256)
        s.g = np.stack([np.cos(a), np.sin(a)], -1)
        s.k = k

    def __call__(s, p, freq=1.0):
        per = max(1, int(round(freq * s.k)))
        q = p[..., :2] * per
        i = np.floor(q).astype(int)
        f = q - i
        w = f * f * f * (f * (f * 6 - 15) + 10)
        res = 0
        for dx in (0, 1):
            for dy in (0, 1):
                h = s.p[s.p[(i[..., 0] + dx) % per] + (i[..., 1] + dy) % per + 0]
                n = (s.g[h] * (f - [dx, dy])).sum(-1)
                res = res + n * (w[..., 0] if dx else 1 - w[..., 0]) * (w[..., 1] if dy else 1 - w[..., 1])
        return res * 1.45

    fbm = Noise.fbm
    ridge = Noise.ridge


def tdist(a, b):
    """distance on the wrapping map in world units"""
    d = np.abs(a - b)
    d = np.minimum(d, 1 - d)
    return np.hypot(d[..., 0], d[..., 1]) * W


class Flat:
    def __init__(s, p):
        s.p, s.idx, s.sea, s.k = p, p.idx, p.sea, p.k
        s.n = [TorusNoise(500 + p.idx * 40 + i, W / p.R) for i in range(6)]
        s.flats = []

    def raw(s, d):
        n, i = s.n, s.idx
        if i == 1:
            w = n[0].fbm(d, 2.2, 3)
            t = (d[..., 0] * 9 + d[..., 1] * 5) * np.pi + w * 5
            dune = (1 - np.abs(np.sin(t))) ** 1.4 * 1.7
            m = n[1].fbm(d, 2.3, 3)
            mesa = smooth(.16, .23, m) * 3.6 + smooth(.36, .42, m) * 3.4
            return dune * (1 - smooth(.1, .2, m)) + mesa + w * 1.6 + n[2](d, 7) * .3
        if i == 4:
            h = n[0].fbm(d, 2.0, 4) * 4 + np.maximum(n[1].ridge(d, 2.8), 0) ** 2 * 3.2 + .1
            r = np.random.RandomState(77)
            for _ in range(8):
                a = tdist(d, r.uniform(size=2)) / r.uniform(6, 11)
                h = h + np.where(a < 1.6, np.exp(-((a - 1) / .22) ** 2) * 2.6 - (a < 1) * (1 - a ** 2) * 2.2, 0)
            return h
        return planets.Planet.raw(s, d)

    def height(s, d):
        h = np.clip(s.raw(d), -4.5, 13)
        for c, r, t in s.flats:
            h = lerp(t, h, smooth(r, r * 2.1, tdist(d, c)))
        return h

    def slope(s, d, e=.6):
        h = lambda o: s.height((d + np.array(o) / W) % 1)
        gx, gy = (h((e, 0)) - h((-e, 0))) / (2 * e), (h((0, e)) - h((0, -e))) / (2 * e)
        return 1 - 1 / np.sqrt(1 + gx * gx + gy * gy)

    def place(s):
        r = np.random.RandomState(900 + s.idx)
        c = r.uniform(size=(5000, 2))
        h, sl = s.height(c), s.slope(c)
        sun = np.cos((c[:, 0] - .5) * 2 * np.pi)          # day in the middle of the map, night at its edges
        s.poi = []
        ok = (h > max(s.sea, -5) + .8) & (h < min(s.k.get('maxh', 6), 6))

        def pick(cond, score, gap=34):
            for lim in (1, .75, .5, .3):
                m = ok & cond
                for q in s.poi:
                    m &= tdist(c, q) > gap * lim
                if m.any():
                    j = np.flatnonzero(m)[np.argmin(score[m])]
                    s.poi.append(c[j])
                    s.flats.append((c[j], 3.6, max(h[j], s.sea + 1.0)))
                    return c[j]
            raise SystemExit('no spot')
        st = pick((sun > .45) & (sun < .9), sl)
        d = tdist(c, st)
        pick(d > 55, sl)
        pick((d > 18) & (d < 45), sl)
        pick(d > 32, sl)
        pick(sun < -.1, sl)
        pick(sun > -.2, sl)
        c = r.uniform(size=(9000, 2))
        h, sl = s.height(c), s.slope(c)
        clear = np.all([tdist(c, q) > 4.8 for q in s.poi], 0)
        s.crystals = []
        for i in np.flatnonzero(clear & (h > s.sea + .4) & (sl < .22)):
            if all(tdist(c[i], q) > 17 for q in s.crystals):
                s.crystals.append(c[i])
            if len(s.crystals) == 20:
                break
        m = np.flatnonzero(clear & (h > s.sea + .5) & (sl < .12))
        s.spawns = [c[j] for j in r.permutation(m)[:21]]
        s.props, taken = [], np.zeros((0, 2))
        for name, count, lo, hi, maxsl, space, solid, smin, smax, clump in s.p.props:
            c = r.uniform(size=(count * 40, 2))
            h, sl = s.height(c), s.slope(c)
            m = (h > lo) & (h < hi) & (sl < maxsl)
            if clump:
                m &= s.n[5](c, 3.1) * clump > r.uniform(-.5, .3, len(c))
            for q in s.poi:
                m &= tdist(c, q) > (4.6 if solid else 3.0)
            k = 0
            for i in np.flatnonzero(m):
                if len(taken) and tdist(taken, c[i]).min() < space:
                    continue
                taken = np.vstack([taken, c[i]])
                s.props.append((name, c[i], r.uniform(smin, smax), solid))
                k += 1
                if k >= count:
                    break

    def paint(s):
        g = (np.arange(N) + .5) / N
        d = np.stack(np.meshgrid(g, g), -1)
        h = s.height(d)
        gx, gy = [(np.roll(h, -1, a) - np.roll(h, 1, a)) * TPU / 2 for a in (1, 0)]
        nr = norm(np.stack([-gx, -gy, np.ones_like(h)], -1))
        n, k = s.n, s.k
        sl = 1 - nr[..., 2]
        v = n[4].fbm(d, 6, 3)[..., None]
        w = n[5](d, 2.6)[..., None]
        P = [rgb(c) for c in k['pal']]
        # material weights, each with its own painted texture
        tex = [T.shrink(np.clip(f(), 0, 1), 128) for f in T.GROUND[s.idx][:3]]
        tex = [np.tile(t / t.mean((0, 1)), (8, 8, 1)) for t in tex]
        c = lerp(P[0], P[1], smooth(-.35, .35, w + v * .6))
        hi = smooth(k['high'][0], k['high'][1], h + v[..., 0] * 2)[..., None]
        c = lerp(c, P[4], hi) * tex[0]
        shore = 1 - smooth(s.sea + .35, s.sea + .95, h + v[..., 0] * .5)
        if s.sea < -90:
            shore = smooth(.2, .5, n[5](d, 3.3)) * .7
        c = lerp(c, P[3] * tex[2], shore[..., None])
        cl = smooth(k['cliff'][0], k['cliff'][1], sl)[..., None]
        c = lerp(c, P[2] * (1 + v * .35) * tex[1], cl)
        glow = np.zeros_like(c)
        if s.idx == 1:
            band = .5 + .5 * np.sin(h * 5.5 + v[..., 0] * 3)
            c = lerp(c, lerp(rgb('8a3f2a'), rgb('d98a52'), band[..., None]), cl)
        if s.idx == 3:
            vein = smooth(.88, .99, 1 - np.abs(n[1](d, 5.5)) * 2) * (1 - cl[..., 0])
            glow = vein[..., None] * rgb('27e0c4') * .75
        if s.idx == 4:
            glow = smooth(s.sea + .7, s.sea - .1, h)[..., None] * rgb('ff4a10') * .8
        c = c * (1 + v * .28)
        for q in s.poi[:5]:                                # paved clearings around the ruins
            a = tdist(d, q) + v[..., 0]
            c = lerp(c, np.array([.56, .55, .6]) * tex[1], (smooth(2.9, 2.2, a) * .6)[..., None])
        # sunlight with cast shadows, sky light with occlusion
        L = norm(np.array([-.62, -.5, .72]))
        lam = np.clip((nr * L).sum(-1), 0, 1)
        hh = np.maximum(h, s.sea)
        sh = np.ones_like(h)
        st = L[:2] / np.abs(L[:2]).max()
        rise = L[2] / np.hypot(*L[:2]) * np.hypot(*st) / TPU
        for i in range(2, 60, 2):
            o = np.round(st * i).astype(int)
            sh = np.minimum(sh, 1 - np.clip((np.roll(hh, (-o[1], -o[0]), (0, 1)) - hh - rise * i) * 3, 0, 1))
        ao = 0
        for r in (5, 14):
            ao = ao + sum(np.roll(hh, o, a) for a in (0, 1) for o in (-r, r)) / 4 - hh
        ao = np.clip(1 - ao * .22, .5, 1.15)
        for name, q, sc, solid in s.props:                 # soft shadows under trees and rocks
            r = {'tree_round': 1.5, 'mush_big': 1.4, 'palm': 1.3, 'rock_arch': 1.6, 'tree_pine': 1.1, 'snow_pine': 1.1}.get(name, .3 if name.startswith('tuft') else .8) * sc
            m = int(r * TPU * 1.7) + 1
            x, y = [int(t * N) for t in q - L[:2] / W * r * .5]
            ii = np.arange(-m, m + 1)
            dd = np.hypot(*np.meshgrid(ii, ii)) / TPU / r
            ix = np.ix_((y + ii) % N, (x + ii) % N)
            sh[ix] *= 1 - smooth(1.35, .55, dd) * (.35 if name.startswith('tuft') else .8)
        amb = rgb(k['amb']) * 1.1
        lit = amb * ao[..., None] + np.array([1.08, 1.02, .92]) * (lam * sh * .82 + .06)[..., None]
        c = np.clip(c * lit + glow, 0, 1)
        return h, c, glow.max(-1)


def palettize(px, n):
    """n representative colours for a list of pixels"""
    if not len(px):
        return np.zeros((n, 3))
    px = px[np.random.RandomState(1).permutation(len(px))[:60000]]
    k = int(np.ceil(np.sqrt(len(px))))
    im = Image.fromarray(np.uint8(np.resize(px, (k, k, 3)) * 255))
    p = im.quantize(n, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE)
    a = np.array((p.getpalette() + [0] * 768)[:n * 3]).reshape(-1, 3) / 255
    return a


WGT = np.array([.9, 1.2, .7])


def nearest(pal, px):
    return cKDTree(pal * WGT).query(px * WGT, workers=1)[1]


# ------------------------------------------------------------------ sprites
_t = {}


def pose(parts):
    m = M.Mesh(2)
    for name, t, R, mir in parts:
        A = R @ np.diag([mir, 1, 1])
        for P, Nn, U, c, g, s in M.bake(name, 2).f:
            q = (P @ A.T + t, Nn @ A.T, U, c, g, s)
            if mir < 0:
                q = (q[0][::-1], q[1][::-1], U[::-1], c[::-1], g, s)
            m.f.append(q)
    return m


def rr(rx=0, rz=0, ry=0):
    return M.rot(np.degrees(rx), np.degrees(ry), np.degrees(rz))


def creature_pose(name, ph):
    for pl in M.FAUNA:
        for n, k, b, l, w, h, *_ in pl:
            if n != name:
                continue
            I = np.eye(3)
            sq = 1 + .1 * np.sin(ph) if k == M.HOP else 1
            parts = [(n, np.zeros(3), np.diag([1 / sq, sq, 1 / sq]), 1)]
            for a in (-1, 1):
                if k == M.QUAD:
                    parts += [(n + '_leg', np.array([h[0] * a, h[1], h[2] * c]), rr(np.sin(ph + (0 if a * c > 0 else np.pi)) * .5), 1) for c in (-1, 1)]
                if k == M.CRAB:
                    parts += [(n + '_leg', np.array([h[0] * a, h[1], h[2] * c]), rr(0, np.sin(ph + c * 2 + a) * .28), a) for c in (-1, 0, 1)]
                if k == M.FLY:
                    parts += [(n + '_wing', np.array([h[0] * a, h[1], h[2]]), rr(0, a * (.12 + .48 * np.sin(ph))), a)]
            return pose(parts)


def hero_pose(kind, k):
    I = np.eye(3)
    w, walk, swim, air, cheer, aim = 0, 0, 0, 0, 0, 0
    if kind == 'run':
        w, walk = 1, k / 8 * 2 * np.pi
    if kind == 'air':
        air = 1
    if kind == 'swim':
        swim, w, walk = 1, .5, k * np.pi
    if kind == 'cheer':
        cheer = 1
    if kind == 'scan':
        aim = 1
    s = np.sin(walk) * .85 * w
    la, lb, arm = (-.5, .35, 0) if air else (s, -s, s)
    bend = w * .5 + .5 * swim
    lean = rr(.14 * w + .1 * air)
    body = lean @ rr(0, np.sin(walk) * .05 * w)
    bob = np.array([0, abs(np.cos(walk)) * .06 * w + (.012 if kind == 'idle' and k else 0), 0])
    P = lambda *v: lean @ np.array(v) + bob
    parts = [('hero_body', P(0, .62, 0), body, 1), ('hero_head', P(0, 1.06, .01), body, 1)]
    for i in (0, 1):
        sd = -1 if i else 1
        hip = lb if i else la
        knee = .12 + ((1.0 if i else .5) if air else max(0, np.cos(walk) * sd) * 1.15 * w) + .3 * swim
        R = lean @ rr(-hip, .03 * sd)
        o = P(.092 * sd, .6, 0)
        parts += [('hero_leg', o, R, 1), ('hero_shin', o + R @ [0, -.25, 0], R @ rr(knee), 1)]
        sh, el, out = -(arm if i else -arm) * .9, -.25 - bend * 1.6, (.12 + .55 * air) * sd
        if cheer:
            sh, el = -2.9, -.3
        elif aim and i:
            sh, el, out = -1.35, -.15, 0
        R = lean @ rr(sh, out)
        o = P(.245 * sd, 1.0, 0)
        parts += [('hero_arm', o, R, 1), ('hero_fore', o + R @ [0, -.205, 0], R @ rr(el), 1)]
    return pose(parts)


def mesh_for(key):
    k = key[0]
    if k == 'hero':
        return hero_pose(*key[1:])
    if k == 'mob':
        return creature_pose(*key[1:])
    if k == 'fly':
        R = rr(-key[2] * .3, key[1])
        return pose([('ship', np.zeros(3), R, 1)])
    if k == 'pylon':
        return pose([('pylon', np.zeros(3), np.eye(3), 1), ('orb_on' if key[1] else 'orb_off', np.array([0, ORB, 0]), np.eye(3), 1)])
    return pose([(k, np.zeros(3), np.eye(3), 1)])


ORB = 3.1


def shoot(a):
    """photograph one pose -> RGB, mask, emission, anchor x, anchor y"""
    key, yaw, pitch, ppu, box = a
    if not _t:
        _t['a'], _t['f'] = T.atlas(512), T.foliage(128)
    m = mesh_for(key)
    V = M.rot(pitch) @ M.rot(0, yaw)
    p = np.vstack([f[0] for f in m.f]) @ V.T * ppu
    lo, hi = p.min(0), p.max(0)
    n = box or int(np.ceil(max(hi[:2] - lo[:2]))) + 4
    c = (lo + hi) / 2
    im = M.render(m, _t['a'], _t['f'], n, yaw, pitch, fit=n / 2 / ppu, ss=3)
    em = np.zeros((n, n))
    if any(np.max(f[4]) > .05 for f in m.f):
        d = M.Mesh(2)
        d.f = [(P, Nn, U, c * 0, g, s) for P, Nn, U, c, g, s in m.f]
        em = M.render(d, _t['a'], _t['f'], n, yaw, pitch, fit=n / 2 / ppu, ss=2)[..., :3].max(-1)
    ax, ay = n / 2 - c[0], n / 2 + c[1]
    if box:                                           # fixed frame: move the feet to a known place
        q = np.zeros_like(im)
        e2 = np.zeros_like(em)
        ox, oy = int(round(box / 2 - ax)), int(round(box * (.92 if key[0] == 'hero' else .5) - ay))
        ys, xs = np.mgrid[0:n, 0:n]
        sy, sx = ys - oy, xs - ox
        ok = (sy >= 0) & (sy < n) & (sx >= 0) & (sx < n)
        q[ok] = im[sy[ok], sx[ok]]
        e2[ok] = em[sy[ok], sx[ok]]
        im, em, ax, ay = q, e2, box / 2, box * .92
    rgb_, al = im[..., :3], im[..., 3] > .45
    rgb_ = np.clip(rgb_ * 1.06, 0, 1)
    if not box:
        ys, xs = np.nonzero(al)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min() & ~1, xs.max() + 1
        x1 += (x1 - x0) & 1
        x1 = min(x1, n) if (min(x1, n) - x0) % 2 == 0 else min(x1, n) - 1
        rgb_, al, em, ax, ay = rgb_[y0:y1, x0:x1], al[y0:y1, x0:x1], em[y0:y1, x0:x1], ax - x0, ay - y0
    return np.uint8(rgb_ * 255), al, em, ax, ay


def ground_job(i):
    p = planets.make()[i]
    f = Flat(p)
    f.place()
    h, c, g = f.paint()
    return f, h.astype(np.float32), c.astype(np.float32), g.astype(np.float32)


def globe_job(i):
    p = planets.make()[i]
    p.place()
    e = B.flat_albedo(p)
    if i in (0, 5):                                   # clouds
        lo, la = np.meshgrid((np.arange(256) + .5) / 256 * 2 * np.pi, np.pi / 2 - (np.arange(128) + .5) / 128 * np.pi)
        d = np.stack([np.cos(la) * np.cos(lo), np.sin(la) * 1.8, np.cos(la) * np.sin(lo)], -1)
        cl = smooth(.12, .5, Noise(70 + i).fbm(d + .25 * Noise(3)(d, 2)[..., None], 2.2, 5))
        e = lerp(e, 1, cl[..., None] * .85)
    return e


def sprite_list():
    """name -> (palette group, pixels per unit, [(key, yaw)])"""
    S, HALF = {}, [180 + 45 * k for k in range(5)]
    F16 = [180 + 22.5 * k for k in range(9)]
    S['ship'] = (-1, 21, [(('ship',), y) for y in F16])
    S['temple'] = (-1, 17, [(('temple',), y) for y in HALF])
    S['pylon'] = (-1, 22, [(('pylon', o), 25) for o in (0, 1)])
    S['crystal'] = (-1, 30, [(('crystal',), y) for y in (0, 15, 30, 45)])
    S['shard'] = (-1, 30, [(('shard',), y) for y in (0, 23, 45, 68)])
    pl = planets.make()
    for i in range(6):
        for q in pl[i].props:
            S[q[0]] = (i, 26 if q[0].startswith('tuft') or 'bloom' in q[0] or 'flower' in q[0] else 20, [((q[0],), 30)])
        S[f'mark{i}'] = (i, 13, [((f'mark{i}',), y) for y in HALF])
        for c in M.FAUNA[i]:
            S[c[0]] = (i, 24, [(('mob', c[0], k * np.pi / 2), y) for k in range(4) for y in HALF])
    return S


def seqs(t, n):
    return t.reshape(-1)[:n]


def tiles8(ix):
    """8 bits per pixel image to GBA tile order"""
    h, w = ix.shape
    return ix.reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3).astype(np.uint8).tobytes()


def tiles4(ix):
    a = np.frombuffer(tiles8(ix), np.uint8)
    return (a[0::2] | a[1::2] << 4).tobytes()


def columns(ix):
    """sprite as columns of pixel pairs, after the first and last used line of each column"""
    h, w = ix.shape
    c = ix.reshape(h, w // 2, 2).transpose(1, 0, 2).astype(np.uint8)
    u = c.any(-1)
    sp = np.stack([np.where(u.any(1), u.argmax(1), 0), np.where(u.any(1), h - u[:, ::-1].argmax(1), 0)], -1)
    return sp.astype(np.uint8).tobytes() + c.tobytes()


def nebula():
    WW, HH = 1024, 384
    lo, la = np.meshgrid(np.arange(WW) / WW * 2 * np.pi, (HH / 2 - np.arange(HH)) / WW * 2 * np.pi)
    d = np.stack([np.cos(la) * np.cos(lo), np.sin(la), np.cos(la) * np.sin(lo)], -1)
    a, b, c = Noise(5), Noise(6), Noise(7)
    wv = np.stack([a(d, 2), b(d, 2), c(d, 2)], -1) * .5
    band = np.exp(-((d @ norm([.25, 1, .3])) / .38) ** 2)
    n1 = np.clip(a.fbm(d + wv, 2.2, 6, .58) * .9 + .42, 0, 1) * band
    n2 = np.clip(b.fbm(d + wv, 2.8, 6, .6) + .2, 0, 1) * band
    dust = smooth(.05, .45, c.fbm(d + wv, 4, 6, .6)) * band
    im = rgb('05071a') + n1[..., None] ** 1.6 * rgb('5a2c9a') * 1.05 + n2[..., None] ** 2 * rgb('1f86b8') * .9 + (n1 * n2)[..., None] ** 2 * rgb('ff8ab0') * 1.6
    im = im * (1 - dust * .6)[..., None]
    r = np.random.RandomState(4)
    for _ in range(1500):
        x, y = r.randint(WW), r.randint(HH)
        im[y, x] = np.maximum(im[y, x], lerp(rgb('9ab8ff'), rgb('ffe8c8'), r.uniform()) * r.uniform(.25, 1) ** 1.5)
    for _ in range(46):
        x, y, s = r.randint(WW), r.randint(2, HH - 2), r.uniform(.6, 1)
        for dx, dy, v in ((0, 0, 1), (1, 0, .5), (-1, 0, .5), (0, 1, .5), (0, -1, .5)):
            im[y + dy, (x + dx) % WW] = np.maximum(im[y + dy, (x + dx) % WW], np.array([.9, .95, 1]) * v * s)
    return np.clip(im, 0, 1)


def dith(im, pal, amt=.02):
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
    h, w = im.shape[:2]
    return nearest(pal, np.clip(im + np.tile(b, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * amt * 2, 0, 1).reshape(-1, 3)).reshape(h, w)


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]                               # optional list of parts to rebuild
    parts, cons = {}, []
    S = sprite_list()
    names = list(S)
    jobs = [(k, y, 12, S[n][1], 0) for n in names for k, y in S[n][2]]
    H16 = [180 + 22.5 * k for k in range(9)]
    poses = [('idle', 0), ('idle', 1)] + [('run', k) for k in range(8)] + [('air', 0), ('scan', 0), ('cheer', 0), ('swim', 0), ('swim', 1)]
    hj = [(('hero',) + p, y, 14, 33, 64) for p in poses for y in H16]
    fj = [(('fly', r, p), 180, 16, 13.4, 64) for p in (-1, 0, 1) for r in (0, .3, .6, .9)]
    por = [x for pl, fl, i in zip(M.FAUNA, B.FLORA, range(6)) for x in [q[0] for q in pl] + list(fl) + [f'mark{i}']]
    ic = ['shard', 'ship', 'hero', 'pylon', 'temple', 'gate']
    # set GBA_CACHE to a folder to keep the slow renders between runs; delete a file there to redo that part
    cache = os.environ.get('GBA_CACHE')

    def stage(name, f):
        fn = f'{cache}/{name}.pkl'
        if cache and os.path.exists(fn):
            return pickle.load(open(fn, 'rb'))
        r = f()
        if cache:
            pickle.dump(r, open(fn, 'wb'))
        return r
    with ProcessPoolExecutor(4) as ex:
        gr = stage('ground', lambda: list(ex.map(ground_job, range(6))))
        sp = stage('sprites', lambda: list(ex.map(shoot, jobs, chunksize=6)))
        he = stage('hero', lambda: list(ex.map(shoot, hj + fj, chunksize=6)))
        gate = stage('gate', lambda: list(ex.map(shoot, [(('gate',), y, 4, 96 / 34, 0) for y in (0, 22.5, 45, 67.5, 85)])))
        gl, nb = stage('space', lambda: (list(ex.map(globe_job, range(6))), nebula()))
        pi, ii, ti = stage('icons', lambda: (list(ex.map(B.icon_job, [(n, 72, 2) for n in por], chunksize=3)), list(ex.map(B.icon_job, [(n, 24, 2) for n in ic])),
                                             list(ex.map(B.icon_job, [('hero', 88, 2), ('ship', 120, 2)]))))
    P5 = lambda pal: to555(pal).astype('<u2').tobytes()

    # ---- sprite palettes: one shared block, one block per planet; the last few colours of each glow at night
    group = [S[n][0] for n in names for _ in S[n][2]]

    def pal_for(g, n, ng):
        px = np.concatenate([a[al & (em <= .3)] for (a, al, em, _, _), q in zip(sp, group) if q == g]) / 255
        gx = [a[al & (em > .3)] for (a, al, em, _, _), q in zip(sp, group) if q == g]
        gx = np.concatenate(gx) / 255
        return np.concatenate([palettize(px, n - ng), palettize(gx, ng)])
    pcom = pal_for(-1, NCOM, 10)
    ploc = [pal_for(i, NLOC, 14) for i in range(6)]
    sb, frames, sets = b'', [], []
    for n in names:
        sets.append((len(frames), len(S[n][2]), S[n][1]))
        frames += [None] * len(S[n][2])
    for j, ((a, al, em, ax, ay), g) in enumerate(zip(sp, group)):
        pal, base, ng = (pcom, COM, 10) if g < 0 else (ploc[g], LOC, 14)
        k = len(pal) - ng
        f = a.reshape(-1, 3) / 255
        ix = np.where(em.reshape(-1) > .3, k + nearest(pal[k:], f), nearest(pal[:k], f)).reshape(al.shape) + base
        ix = np.where(al, ix, 0).astype(np.uint8)
        h, w = ix.shape
        d = columns(ix)
        frames[j] = (len(sb), w // 2, h, int(round(ax)), int(round(ay)))
        sb += d
    parts['sprites'] = sb
    cons += ['typedef struct { unsigned int off; unsigned char w, h; short ax, ay; unsigned short pad; } Frame;',
             'static const Frame FRAMES[] = { ' + ', '.join('{%d,%d,%d,%d,%d,0}' % f for f in frames) + ' };',
             'typedef struct { unsigned short first, n; unsigned short ppu; } SpriteSet;',
             'enum { ' + ', '.join('S_' + n.upper() for n in names) + ', S_COUNT };',
             'static const SpriteSet SETS[] = { ' + ', '.join('{%d,%d,%d}' % s for s in sets) + ' };']

    # ---- planets
    for i, (f, h, c, glow) in enumerate(gr):
        sea = h < f.sea
        depth = f.sea - h
        lowest = f.sea if f.sea > -90 else -3.5
        hq = np.clip((np.maximum(h, lowest) - lowest) * HPU, 0, 255)
        land = ~sea
        gm = glow > .22
        k = NGND - 10
        gp = np.concatenate([palettize(c[land & ~gm], k), palettize(c[land & gm], 10)])
        # sea colours: two rows of eight that the game cycles through
        sc = rgb({4: 'ff5a14'}.get(i, INFO[i][0])) if i == 4 else f.p.seacol
        t = np.arange(8) / 8 * 2 * np.pi
        if i == 4:
            seap = np.concatenate([lerp(rgb('d83008'), rgb('ffb030'), (.5 + .5 * np.sin(t))[:, None] ** 1.5), lerp(rgb('a81c06'), rgb('ff8a1c'), (.5 + .5 * np.sin(t))[:, None] ** 2)])
        elif i == 2:
            seap = np.repeat(np.array([rgb('b4dcf0'), rgb('8fc4e4')]), 8, 0) * (1 + .1 * np.tile(np.linspace(-1, 1, 8), 2)[:, None])
        else:
            hl = np.maximum(np.sin(t), 0)[:, None] ** 3
            seap = np.concatenate([lerp(sc * 1.12 + .06, np.ones(3), hl * .38), lerp(sc * .74, sc * 1.3 + .1, hl * .5)])
        wob = f.n[3].fbm(np.stack(np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N), -1), 11, 3)
        if i == 2:
            tx = np.tile(T.shrink(np.clip(T.g_ice(), 0, 1), 128).mean(-1), (8, 8))
            ph = np.clip((tx - tx.min()) / np.ptp(tx) * 8, 0, 7.9).astype(int)
        else:
            rip = np.mgrid[0:N, 0:N]
            ph = ((wob * 14 + depth * 4 + rip[0] / N * 64) % 8).astype(int)
        wix = SEA + np.where(depth > .75, 8, 0) + ph
        foam = sea & (depth < .16) & (i not in (2, 3, 4))
        day = [rgb(x) for x in INFO[i]]
        y = np.linspace(0, 1, NSKY)[:, None]
        skies = [lerp(day[0] * .8, day[1], y ** 1.1), lerp(lerp(day[0] * .45, rgb('5a3a7a'), .4), day[2], y ** 1.4), lerp(day[3] * 1.3 + .015, lerp(day[3], day[0], .4), y ** 2)]
        pal = np.zeros((256, 3))
        pal[1], pal[2], pal[3] = rgb('101228'), 1, rgb('ffe8a0')
        pal[SKY:SKY + NSKY], pal[SEA:SEA + 16] = skies[0], np.clip(seap, 0, 1)
        pal[FXC:FXC + 4] = [rgb('ffffff'), rgb('7ae8ff'), rgb('ffd060'), rgb('ff8a30')]
        pal[COM:COM + NCOM], pal[LOC:LOC + NLOC], pal[GND:] = pcom, ploc[i], gp

        def index(cc, gg):
            fl, g2 = cc.reshape(-1, 3), gg.reshape(-1) > .22
            r = nearest(gp[:k], fl)
            if g2.any():
                r[g2] = k + nearest(gp[k:], fl[g2])
            return (r + GND).reshape(gg.shape)
        cix = index(c, np.where(land, glow, 0))
        cix = np.where(sea, np.where(foam, FXC, wix), cix)
        blobs = [(hq.astype(np.uint16) << 8 | cix.astype(np.uint16)).astype('<u2').tobytes()]
        full = np.where(sea[..., None], np.where(foam[..., None], 1, pal[np.clip(wix, 0, 255)]), c)
        for lv in (2, 4):
            n = N // lv
            red = lambda a: a.reshape(n, lv, n, lv, -1).mean((1, 3)).squeeze()
            q = index(red(full), red(np.where(land, glow, 0)[..., None]))
            q = np.where(red(sea[..., None].astype(float)) > .5, wix[::lv, ::lv], q)
            blobs.append((red(hq[..., None]).astype(np.uint16) << 8 | q.astype(np.uint16)).astype('<u2').tobytes())
        parts[f'map{i}'] = blobs[0] + blobs[1] + blobs[2]
        # fog: 8 levels of blending towards the haze
        cand = np.r_[SKY + 8:SKY + NSKY, SEA:SEA + 16, COM:256]
        lut = []
        for l in range(8):
            q = lerp(pal, skies[0][-1], (l / 7) ** 1.2 * .9)
            r = cand[nearest(pal[cand], q)]
            lut.append(np.arange(256) if l == 0 else np.where(np.arange(256) < SEA, np.arange(256), r))
        # dusk and night versions of the palette; glowing colours stay lit
        lit = np.ones(256, bool)
        lit[:4] = lit[FXC:FXC + 4] = False
        lit[COM + NCOM - 10:COM + NCOM] = lit[LOC + NLOC - 14:LOC + NLOC] = lit[246:] = False
        if i == 4:
            lit[SEA:SEA + 16] = False
        nt = rgb(f.k['night'])
        night = pal * (lerp(nt, nt.mean(), .3) * 2.2 + .06)
        dusk = pal * np.array([1.0, .76, .66])
        pn, pd = np.where(lit[:, None], night, pal), np.where(lit[:, None], dusk, pal)
        pd[SKY:SKY + NSKY], pn[SKY:SKY + NSKY] = skies[1], skies[2]
        b = P5(np.clip(pal, 0, 1)) + P5(np.clip(pd, 0, 1)) + P5(np.clip(pn, 0, 1)) + np.array(lut, np.uint8).tobytes()
        u16 = lambda q: np.uint16(np.asarray(q) % 1 * 65536).astype('<u2').tobytes()
        assert len(f.crystals) == 20 and len(f.spawns) == 21, (len(f.crystals), len(f.spawns))
        b += b''.join(map(u16, f.poi)) + b''.join(map(u16, f.crystals)) + b''.join(map(u16, f.spawns))
        b += struct.pack('<HH', len(f.props), int(round((0 - lowest) * HPU)) & 0xffff)
        for n, q, sc_, solid in f.props:
            b += u16(q) + struct.pack('<BBBB', names.index(n), int(min(sc_ * 64, 255)), solid, 0)
        parts[f'planet{i}'] = b
        print(f.p.name, 'props', len(f.props), 'land %.2f' % land.mean())
        if os.environ.get('PREVIEW'):
            Image.fromarray(np.uint8(pal[cix] * 255)).save(f'{os.environ["PREVIEW"]}/map{i}.png')

    # ---- hero and flying ship: 64x64 hardware sprites with one palette of 111 colours
    px = np.concatenate([a[al] for a, al, *_ in he]) / 255
    hp = np.concatenate([np.zeros((1, 3)), palettize(px, 111)])
    hb = b''
    for a, al, *_ in he:
        ix = np.where(al, nearest(hp[1:], a.reshape(-1, 3) / 255).reshape(64, 64) + 1, 0)
        hb += tiles8(ix)
    parts['hero'] = hb
    cons.append(f'enum {{ H_IDLE = 0, H_RUN = 2, H_AIR = 10, H_SCAN, H_CHEER, H_SWIM, H_SHIP = {len(hj)} }};')
    # HUD icons, 16 colours per bank
    def bank(ims):
        px = np.concatenate([q[..., :3][q[..., 3] > .5] for q in ims])
        p = np.concatenate([np.zeros((1, 3)), palettize(px, 15)])
        return p, b''.join(tiles4(np.where(q[..., 3] > .5, nearest(p[1:], q[..., :3].reshape(-1, 3)).reshape(q.shape[:2]) + 1, 0)) for q in ims)
    small = lambda q, n=16: np.dstack([T.shrink(np.where(q[..., 3:] > .4, q[..., :3], 0), n), T.shrink(np.repeat(q[..., 3:], 3, -1), n)[..., 0]])
    heart = B.hud_icon('heart', 16)
    empty = heart.copy()
    empty[..., :3] = heart[..., :3].mean(-1, keepdims=True) * .35
    ico48 = [B.icon_job((n, 48, 2)) for n in ('pylon', 'temple', 'ship', 'shard')]

    def sm(q):
        a = q[..., 3:]
        r, m = T.shrink(q[..., :3] * a, 16), T.shrink(np.repeat(a, 3, -1), 16)
        return np.dstack([np.clip(r / np.maximum(m, .01) * 1.15, 0, 1), m[..., :1] * 1.4])
    p0, b0 = bank([heart, empty, B.hud_icon('crystal', 16)])
    p1, b1 = bank([sm(q) for q in ico48])
    # effects: soft shadow, sparkle, puff, flame, ring drawn in one shared bank
    y, x = (np.mgrid[0:16, 0:16] + .5) / 8 - 1
    r = np.hypot(x, y)
    y2, x2 = np.mgrid[0:16, 0:32]
    sh = np.where(np.hypot((x2 - 15.5) / 15, (y2 - 7.5) / 7) < 1, 1, 0)
    star = np.where(np.abs(x) * np.abs(y) * 9 + r * .55 < .32, 2, np.where(np.abs(x) * np.abs(y) * 9 + r * .5 < .5, 3, 0))
    glow_ = np.where(r < .24, 2, np.where(r < .42, 3, np.where(r < .62, 4, 0)))
    flame = np.where(r < .24, 2, np.where(r < .42, 5, np.where(r < .62, 6, 0)))
    puff = np.where(np.hypot(x + .25, y - .1) < .55, 7, np.where(np.hypot(x - .3, y + .1) < .55, 8, 0))
    ring = np.where(np.abs(r - .8) < .14, 3, 0)
    dot = np.where(r < .3, 2, 0)
    fxp = np.array([rgb(q) for q in ('000000', '000000', 'ffffff', '8af4ff', '2a8ac8', 'ffd060', 'ff6a20', 'f4ead8', 'cfc4b4', 'ffd060', 'ff5a7a', '7affa0', '1a2048', '0c1030', '5a7ad8', 'ffffff')])
    fxb = tiles4(sh) + b''.join(tiles4(q) for q in (star, glow_, flame, puff, ring, dot))
    txp = np.array([rgb(q) for q in ('000000', '0c1030', '8a90b8', 'ffffff', '4a5488', '6a5020', 'ffd060', '1c2450', '104058', '7ae8ff', '1a2860', '3c5cc0', '9ab8ff', '30c0a0', 'c0fff0', 'ff5a7a')])
    parts['icons'] = b0 + b1 + fxb
    parts['objpal'] = P5(np.concatenate([hp, p0, p1, fxp, txp]))

    # ---- space: nebula panorama, globes, gate, sun
    NBC = 44
    np_ = palettize(nb.reshape(-1, 3), NBC)
    alb = [palettize(g.reshape(-1, 3), 32) for g in gl]
    lv = np.array([.05, .13, .26, .42, .6, .78, .95, 1.1])
    atm = ['7fd0ff', 'ffc080', 'c0ecff', 'd080ff', 'ff8040', '70ffe8']
    glowp = palettize(gl[4].reshape(-1, 3), 32)
    lits = []
    for i in range(6):
        for l in lv:
            q = np.clip(alb[i] * l + rgb(atm[i]) * .03, 0, 1)
            if i == 4:
                em = np.clip((alb[i][:, :1] - alb[i][:, 2:] - .45) * 3, 0, 1)
                q = np.maximum(q, alb[i] * em)
            lits.append(q)
    lits = np.array(lits).reshape(6, 8, 32, 3)
    pp = palettize(np.concatenate([lits.reshape(-1, 3)]), 154)
    pp = np.concatenate([pp, [rgb(a) for a in atm]])
    y, x = (np.mgrid[0:96, 0:96] + .5) / 48 - 1
    r = np.hypot(x, y)
    b4 = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16, (24, 24))
    an = np.arctan2(y, x)
    halo = np.clip(1.25 - r * 1.25 + .1 * np.sin(an * 9) * r, 0, 1) ** 1.6
    sunc = np.where((r < .4)[..., None], lerp(rgb('ffffff'), rgb('ffe070'), smooth(.15, .4, r)[..., None]), lerp(rgb('c03a10'), rgb('ffc040'), halo[..., None] * 1.3))
    suna = (r < .4) | (halo * 1.35 > b4 + .04)
    sup = palettize(sunc[suna], 16)
    gpx = np.concatenate([a[al] for a, al, *_ in gate]) / 255
    gap = palettize(gpx, 30)
    spal = np.concatenate([[[0, 0, 0], [1, 1, 1], rgb('7ae8ff'), rgb('ffd060')], np_, pp, sup, gap, [rgb('ff8a30'), rgb('2a3a7a')]])
    assert len(spal) == 256
    parts['spacepal'] = P5(np.clip(spal, 0, 1))
    parts['nebula'] = (dith(nb, np_, .018) + 4).astype(np.uint8).tobytes()
    gt, ll = b'', []
    for i, g in enumerate(gl):
        ix = nearest(alb[i], g.reshape(-1, 3)).reshape(128, 256)
        gt += np.stack([ix, np.roll(ix, -1, 1)], -1).astype(np.uint8).tobytes()
        ll.append(nearest(pp[:154], lits[i].reshape(-1, 3)).reshape(8, 32) + 48)
    parts['globes'] = gt
    parts['globelut'] = np.array(ll, np.uint8).tobytes()
    y, x = np.meshgrid((np.arange(128) + .5) / 64 - 1, (np.arange(64) * 2 + 1.) / 64 - 1, indexing='ij')
    z = np.sqrt(np.maximum(1 - x * x - y * y, 0))
    lat = np.clip(np.arccos(np.clip(-y, -1, 1)) / np.pi * 128, 0, 127).astype(int)
    lon = (np.arctan2(x, np.maximum(z, 1e-4)) / (2 * np.pi) * 256).astype(int) & 255
    parts['spheremap'] = (lat << 8 | lon).astype('<u2').tobytes()
    st = b''
    y, x = np.meshgrid((np.arange(64) + .5) / 32 - 1, (np.arange(64) + .5) / 32 - 1, indexing='ij')
    z = np.sqrt(np.maximum(1 - x * x - y * y, 0))
    for a in range(16):
        t = a / 16 * 2 * np.pi
        L = norm(np.array([np.sin(t), -.18, np.cos(t)]))
        d = x * L[0] + y * L[1] + z * L[2]
        rim = np.clip(1 - z, 0, 1) ** 3
        v = np.clip(d * 1.15 + .12, 0, 1) * 7 + rim * np.clip(d + .5, 0, 1) * 2
        dn = np.tile(b4[:4, :4], (16, 16)) - .5
        st += np.clip(np.round(v + dn * .7), 0, 7).astype(np.uint8).tobytes()
    parts['sphereshade'] = st
    gb, gf = b'', []
    for a, al, em, ax, ay in gate:
        ix = np.where(al, nearest(gap, a.reshape(-1, 3) / 255).reshape(al.shape) + 224, 0)
        gf.append((len(gb), ix.shape[1] // 2, ix.shape[0], ix.shape[1] // 2, ix.shape[0] // 2))
        gb += columns(ix)
    sx = np.where(suna, nearest(sup, sunc.reshape(-1, 3)).reshape(96, 96) + 208, 0)
    gf.append((len(gb), 48, 96, 48, 48))
    parts['spacespr'] = gb + columns(sx)
    cons.append('static const Frame SPACEFR[] = { ' + ', '.join('{%d,%d,%d,%d,%d,0}' % f for f in gf) + ' };')

    # ---- title picture
    t = nb[120:280, 300:540].copy()
    gi = B.globe_icon(gl[0], 190, (-.6, .55, .55))
    halo = np.hypot(*np.meshgrid((np.arange(240) - 150) / 87, (np.arange(160) - 150) / 87))
    t = t + np.clip(1.16 - halo, 0, .16)[..., None] / .16 * rgb('4aa8ff') * .6 * (halo > .97)[..., None]

    def paste(im, x, y):
        h, w = im.shape[:2]
        y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y + h, 160), min(x + w, 240)
        q = im[y0 - y:y1 - y, x0 - x:x1 - x]
        t[y0:y1, x0:x1] = lerp(t[y0:y1, x0:x1], q[..., :3], q[..., 3:])
    paste(gi, 55, 55)
    paste(ti[1], 118, 46)
    paste(ti[0], -2, 68)
    lg, la = B.logo(1)
    paste(np.dstack([lg, la])[:, 8:248], 0, 2)
    tp = np.concatenate([np.zeros((1, 3)), palettize(np.clip(t, 0, 1).reshape(-1, 3), 247)])
    parts['title'] = P5(tp) + bytes(16) + (dith(np.clip(t, 0, 1), tp[1:], .012) + 1).astype(np.uint8).tobytes()

    # ---- menus: 24x24 icons and big portraits
    icons = [B.globe_icon(g, 24) for g in gl] + ii + [np.pad(B.hud_icon('crystal', 16), ((4, 4), (4, 4), (0, 0))), np.pad(heart, ((4, 4), (4, 4), (0, 0)))]
    ip = palettize(np.concatenate([q[..., :3][q[..., 3] > .5] for q in icons]), 96)
    parts['menuicons'] = P5(ip) + b''.join(np.where(q[..., 3] > .5, nearest(ip, np.clip(q[..., :3], 0, 1).reshape(-1, 3)).reshape(24, 24) + 48, 0).astype(np.uint8).tobytes() for q in icons)
    pb = b''
    for q in pi:
        a = q[..., 3] > .45
        p = palettize(q[..., :3][a], 128)
        pb += P5(p) + np.where(a, nearest(p, q[..., :3].reshape(-1, 3)).reshape(72, 72) + 128, 0).astype(np.uint8).tobytes()
    parts['portraits'] = pb
    fa, adv = B.font_atlas(1)
    parts['font'] = np.clip(np.round(fa * 3), 0, 3).astype(np.uint8).tobytes()
    cons.append('static const unsigned char FONT_ADV[2][95] = { { ' + ','.join(map(str, adv[0])) + ' }, { ' + ','.join(map(str, list(adv[1]) + [0] * (95 - len(adv[1])))) + ' } };')

    # ---- species and names
    kind = lambda c: '{ S_%s, %d, %d, %d }' % (c[0].upper(), c[1], int(c[6] * 256), int(c[7] * 256))
    cons.append('typedef struct { unsigned char set, kind; short radius, speed; } Species;')
    cons.append('static const Species SPECIES[6][3] = { ' + ', '.join('{ ' + ', '.join(kind(c) for c in pl) + ' }' for pl in M.FAUNA) + ' };')
    cons.append('static const unsigned char FLORA[6][3] = { ' + ', '.join('{ ' + ', '.join('S_' + n.upper() for n in f) + ' }' for f in B.FLORA) + ' };')
    order = ['#define MUS_LIST ' + ', '.join('MOD_' + k.upper() for k in audio.SONGS), '#define SFX_LIST ' + ', '.join('SFX_' + k.upper() for k in audio.sfx(8000)),
             'enum { ' + ', '.join('MUS_' + k.upper() for k in audio.SONGS) + ' };', 'enum { ' + ', '.join('SND_' + k.upper() for k in audio.sfx(8000)) + ', SND_COUNT };']
    audio.build_ds(f'{OUT}/audio')
    fl = sorted(os.path.join(f'{OUT}/audio', f) for f in os.listdir(f'{OUT}/audio') if f.endswith(('.xm', '.wav')))
    subprocess.check_call([os.environ.get('DEVKITPRO', '/opt/devkitpro') + '/tools/bin/mmutil', f'-o{OUT}/soundbank.bin', f'-h{OUT}/soundbank.h'] + fl, stdout=subprocess.DEVNULL)
    parts['soundbank'] = open(f'{OUT}/soundbank.bin', 'rb').read()
    asm = ['    .section .rodata', '    .balign 4']
    hd = ['// generated by tools/gba.py', '#pragma once'] + order
    for k, v in parts.items():
        open(f'{OUT}/{k}.bin', 'wb').write(v)
        asm += ['    .balign 4', f'    .global {k}_bin', f'{k}_bin:', f'    .incbin "gen/{k}.bin"']
        hd.append(f'extern const unsigned char {k}_bin[];')
    open(f'{OUT}/assets.s', 'w').write('\n'.join(asm) + '\n    .balign 4\n')
    open(f'{OUT}/assets.h', 'w').write('\n'.join(hd + cons) + '\n')
    print({k: len(v) for k, v in parts.items() if len(v) > 60000}, sum(map(len, parts.values())) / 1e6, 'MB')


if __name__ == '__main__':
    main()
