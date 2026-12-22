"""The six worlds: terrain, baked sunlight, colours and object placement."""
import struct
import numpy as np
from core import *

NCH = 6                      # chunks per face edge
S = np.sin

# positions in the star system (the sun sits at the origin)
POS = [(520, 0, 260), (-330, 40, 640), (-900, -50, -420), (240, 60, -900), (-420, -20, -240), (980, 30, -260)]


class Planet:
    def __init__(s, idx, name, R, seed, sea, seacol, props, creatures, **k):
        s.idx, s.name, s.R, s.sea, s.seacol = idx, name, R, sea, rgb(seacol)
        s.n = [Noise(seed + i) for i in range(6)]
        s.props, s.creatures = props, creatures
        s.pos = np.array(POS[idx], float)
        s.sun = norm(-s.pos)
        s.flats = []
        s.k = k

    def raw(s, d):
        n = s.n
        i = s.idx
        if i == 0:      # Verdara: rolling meadows, lakes and one tall range
            h = n[0].fbm(d, 1.9, 4) * 6 + n[1].fbm(d, 5, 2) * 1.0 + .7
            m = smooth(.05, .5, n[2](d, 1.4))
            return h + m * (n[3].ridge(d, 2.6) * 7.0 - 1.5)
        if i == 1:      # Duneth: wind-blown dunes and terraced mesas
            w = n[0].fbm(d, 2.2, 3)
            t = d[..., 0] * 15 + d[..., 2] * 8 + d[..., 1] * 4 + w * 7
            dune = (1 - np.abs(S(t))) ** 1.4 * 1.7
            m = n[1].fbm(d, 2.3, 3)
            mesa = smooth(.16, .23, m) * 3.6 + smooth(.36, .42, m) * 3.4
            return dune * (1 - smooth(.1, .2, m)) + mesa + w * 1.6 + n[2](d, 7) * .3
        if i == 2:      # Glacius: frozen seas and knife-edge peaks
            h = n[0].fbm(d, 1.7, 4) * 5
            m = smooth(-.05, .5, n[1](d, 1.7))
            return h + m * (np.maximum(n[2].ridge(d, 2.4, 4), 0) ** 1.6 * 12) - 1.2
        if i == 3:      # Mycelia: swampy plateaus and sinkholes
            h = n[0].fbm(d, 2.6, 3)
            t = np.floor(h * 5) + smooth(.55, .95, (h * 5) % 1)
            pit = smooth(.35, .6, n[1](d, 3.2))
            return t * 1.5 + n[2](d, 8) * .35 - pit * 3.0 + 1.0
        if i == 4:      # Pyros: basalt ridges around lava seas and craters
            h = n[0].fbm(d, 2.0, 4) * 4 + np.maximum(n[1].ridge(d, 2.8), 0) ** 2 * 3.2 + .1
            r = np.random.RandomState(77)
            for _ in range(9):
                c = norm(r.normal(size=3))
                a = np.arccos(np.clip(d @ c, -1, 1)) / r.uniform(.14, .27)
                h = h + np.where(a < 1.6, np.exp(-((a - 1) / .22) ** 2) * 2.6 - (a < 1) * (1 - a ** 2) * 2.2, 0)
            return h
        h = n[0].fbm(d, 2.3, 4) * 7   # Aquaris: an ocean full of islands
        return np.where(h > 1.0, 1.0 + (h - 1.0) * 1.25, h) - 1.3 + n[2](d, 9) * .2

    def height(s, d):
        h = np.clip(s.raw(d), -4.5, 13)
        for c, r, target in s.flats:
            a = np.arccos(np.clip(d @ c, -1, 1)) * s.R
            h = lerp(target, h, smooth(r, r * 2.1, a))
        return h

    def normal(s, d, e=.012):
        t1 = norm(np.cross(d, np.where(np.abs(d[..., 1:2]) < .9, [0., 1, 0], [1., 0, 0])))
        t2 = np.cross(d, t1)
        P = lambda q: norm(q) * (s.R + s.height(norm(q)))[..., None]
        a = P(d + t1 * e) - P(d - t1 * e)
        b = P(d + t2 * e) - P(d - t2 * e)
        return -norm(np.cross(a, b)) * np.sign((-np.cross(a, b) * d).sum(-1, keepdims=True))

    def surface(s, d, h, nrm):
        """albedo (…,3), glow (…,3) and material 0 ground / 1 cliff / 2 shore."""
        n = s.n
        sl = 1 - (nrm * d).sum(-1)
        v = n[4].fbm(d, 6, 3)[..., None]
        w = n[5](d, 2.6)[..., None]
        glow = np.zeros(d.shape)
        P = [rgb(c) for c in s.k['pal']]     # ground a, ground b, cliff, shore, high
        g = lerp(P[0], P[1], smooth(-.35, .35, w + v * .6))
        hi = smooth(s.k['high'][0], s.k['high'][1], h + v[..., 0] * 2)[..., None]
        g = lerp(g, P[4], hi)
        shore = 1 - smooth(s.sea + .35, s.sea + .95, h + v[..., 0] * .5)
        if s.sea < -90:
            shore = smooth(.2, .5, n[5](d, 3.3)) * .7
        g = lerp(g, P[3], shore[..., None])
        cl = smooth(s.k['cliff'][0], s.k['cliff'][1], sl)
        g = lerp(g, P[2] * (1 + v * .35), cl[..., None])
        if s.idx == 1:   # sandstone strata
            band = .5 + .5 * S(h * 5.5 + v[..., 0] * 3)
            g = lerp(g, lerp(rgb('8a3f2a'), rgb('d98a52'), band[..., None]), cl[..., None])
        if s.idx == 3:   # glowing mycelium veins
            vein = smooth(.88, .99, 1 - np.abs(n[1](d, 5.5)) * 2) * (1 - cl)
            glow = vein[..., None] * rgb('27e0c4') * .75
        if s.idx == 4:   # heat glow near the lava
            glow = smooth(s.sea + .9, s.sea - .1, h)[..., None] * rgb('ff4a10') * .8
        g = g * (1 + v * .28)
        mat = np.where(cl > .5, 1, np.where(shore > .5, 2, 0))
        return np.clip(g, 0, 1), glow, mat

    def light(s, d, nrm, ao=1.0):
        up = (d * s.sun).sum(-1, keepdims=True)
        lam = np.clip((nrm * s.sun).sum(-1, keepdims=True), 0, 1)
        day = smooth(-.18, .3, up)
        dusk = np.exp(-((up - .05) / .2) ** 2)
        suncol = lerp(np.array([1.08, 1.02, .92]), np.array([1.25, .72, .42]), np.clip(dusk, 0, 1))
        amb = lerp(rgb(s.k['night']) * 2.0, rgb(s.k['amb']), day)
        wrap = np.clip(lam * .8 + .2 * day, 0, 1)
        return amb * np.asarray(ao)[..., None] + suncol * wrap * day * .85

    def shade(s, d):
        h = s.height(d)
        nr = s.normal(d)
        alb, glow, mat = s.surface(d, h, nr)
        # cheap ambient occlusion: how far below the neighbourhood average we are
        t1 = norm(np.cross(d, np.where(np.abs(d[..., 1:2]) < .9, [0., 1, 0], [1., 0, 0])))
        t2 = np.cross(d, t1)
        avg = sum(s.height(norm(d + t * .06)) for t in (t1, -t1, t2, -t2)) / 4
        ao = np.clip(1 - (avg - h) * .28, .55, 1.12)
        return h, np.clip(alb * s.light(d, nr, ao) + glow, 0, 1), mat, alb, glow

    def place(s):
        """Choose spots for the ruins, pylons, landmark, crystals, plants and animals."""
        r = np.random.RandomState(900 + s.idx)
        cand = norm(r.normal(size=(6000, 3)))
        h = s.height(cand)
        sl = 1 - (s.normal(cand, .03) * cand).sum(-1)
        sun = cand @ s.sun
        ang = lambda a, b: np.degrees(np.arccos(np.clip(a @ b, -1, 1)))
        ok = (h > s.sea + .8) & (h < s.k.get('maxh', 6))
        chosen = []

        def pick(cond, score):
            for lim in (1, .7, .45, .2):
                m = ok & cond
                for c in chosen:
                    m &= ang(cand, c) > s.k.get('gap', 42) * lim
                if m.any():
                    i = np.flatnonzero(m)
                    j = i[np.argmin(score[i])]
                    chosen.append(cand[j])
                    s.flats.append((cand[j], 3.4, max(h[j], s.sea + 1.0)))
                    return cand[j]
            raise SystemExit('no spot on ' + s.name)
        start = pick((sun > .45) & (sun < .85), sl)
        temple = pick(ang(cand, start) > 105, sl - h * .01)
        py = [pick(ang(cand, start) > 25, sl), pick(ang(cand, start) > 50, sl * .5 - h * .02), pick(sun < .1, sl)]
        mark = pick(sun > -.2, sl)
        s.poi = [start, temple, *py, mark]
        cand = norm(r.normal(size=(9000, 3)))
        h = s.height(cand)
        sl = 1 - (s.normal(cand, .03) * cand).sum(-1)
        clear = np.ones(len(cand), bool)
        for c in s.poi:
            clear &= ang(cand, c) * np.pi / 180 * s.R > 4.6
        s.crystals = []
        for i in np.flatnonzero(clear & (h > s.sea + .4) & (sl < .25)):
            if all(ang(cand[i], c) > 21 for c in s.crystals):
                s.crystals.append(cand[i])
            if len(s.crystals) == 20:
                break
        out = []
        taken = np.zeros((0, 3))
        dens = s.n[5]
        for model, count, lo, hi, maxsl, spacing, solid, smin, smax, clump in s.props:
            c = norm(r.normal(size=(count * 60, 3)))
            hh = s.height(c)
            ss = 1 - (s.normal(c, .03) * c).sum(-1)
            m = (hh > lo) & (hh < hi) & (ss < maxsl)
            if clump:
                m &= dens(c, 3.1) * clump > r.uniform(-.5, .3, len(c))
            for p in s.poi:
                m &= ang(c, p) * np.pi / 180 * s.R > 4.4
            k = 0
            for i in np.flatnonzero(m):
                if len(taken) and (taken @ c[i]).max() > np.cos(spacing / s.R):
                    continue
                taken = np.vstack([taken, c[i]])
                out.append((model, c[i], r.randint(256), int(r.uniform(smin, smax) * 64), solid))
                k += 1
                if k == count:
                    break
        s.placed = out
        s.spawns = []
        for sp in range(3):
            fly = sp == 2
            m = (h > s.sea + (.5 if not fly else -9)) & (sl < .12) & clear
            i = r.permutation(np.flatnonzero(m))[:s.k.get('herd', 7)]
            s.spawns += [(sp, cand[j]) for j in i]

    def pack(s, N, hi, names):
        d = grid_dirs(N)
        h, col, mat, alb, glow = s.shade(d)
        # material per quad from its centre
        dc = grid_dirs(N, True)
        qm = s.surface(dc, s.height(dc), s.normal(dc))[2].astype(np.uint8)
        md = grid_dirs(32, True)
        mh, _, _, malb, mglow = s.shade(md)
        mc = np.where((mh < s.sea)[..., None], s.seacol * np.clip(1 + (mh - s.sea) * .12, .5, 1)[..., None],
                      malb * np.clip(.8 + mh * .045, .6, 1.25)[..., None] + mglow * .7)
        v3 = lambda v: struct.pack('<3f', *v)
        b = struct.pack('<4sHHff', b'PLNT', N, NCH, s.R, s.sea)
        b += v3(s.pos) + v3(s.sun)
        b += struct.pack('<4H', len(s.placed), len(s.crystals), len(s.spawns), 0)
        for p in s.poi:
            b += v3(p)
        for p in s.crystals:
            b += v3(p)
        for sp, p in s.spawns:
            b += v3(p) + struct.pack('<I', sp)
        for m, p, yaw, sc, solid in s.placed:
            b += v3(p) + struct.pack('<BBBB', names.index(m), yaw, sc, solid)
        b += np.clip((h + 8) * 2048, 0, 65535).astype('<u2').tobytes()
        b += (to8888(col).tobytes() if hi else to555(col).astype('<u2').tobytes())
        b += qm.tobytes()
        b += to555(np.clip(mc * 1.15, 0, 1)).astype('<u2').tobytes()
        return b

    def globe(s, W):
        """Equirectangular portrait used when the planet is seen from space."""
        H = W // 2
        lon = (np.arange(W) + .5) / W * 2 * np.pi
        lat = np.pi / 2 - (np.arange(H) + .5) / H * np.pi
        lo, la = np.meshgrid(lon, lat)
        d = np.stack([np.cos(la) * np.cos(lo), np.sin(la), np.cos(la) * np.sin(lo)], -1)
        h, col, _, _, _ = s.shade(d)
        depth = np.clip(1 + (h - s.sea) * .14, .45, 1)[..., None]
        sea = s.seacol * depth * (s.light(d, d) if s.idx != 4 else .9 + .5 * s.n[4].fbm(d, 7)[..., None])
        return np.clip(np.where((h < s.sea)[..., None], sea, col), 0, 1)


def make():
    G = 'grass'
    #            model        n   lo  hi  slope space solid scale   clump
    return [
        Planet(0, 'VERDARA', 44, 11, -.2, '2f8fc4', [
            ('tree_round', 70, .7, 6, .12, 2.2, 1, .85, 1.35, 1), ('tree_pine', 60, 2.0, 9, .2, 2.0, 1, .8, 1.4, -1),
            ('rock', 26, .2, 11, .4, 1.6, 1, .5, 1.3, 0), ('bell_flower', 60, .4, 5, .15, 1.0, 0, .8, 1.3, 1),
            ('tuft0', 200, .5, 6, .15, .9, 0, .8, 1.4, 0)], None,
            pal=['5fae3a', '8cc24a', '7d7466', 'dcc98a', 'c9d8c0'], high=(7.5, 10), cliff=(.12, .2),
            amb='5a6c80', night='1d2648'),
        Planet(1, 'DUNETH', 48, 22, -99, 'd9a45b', [
            ('cactus', 60, -3, 9, .1, 2.0, 1, .8, 1.5, 0), ('rock_arch', 14, -3, 5, .08, 5, 2, .9, 1.5, 0),
            ('bones', 16, -3, 5, .1, 3, 0, .8, 1.3, 0), ('spine_bloom', 50, -3, 9, .15, 1.4, 0, .8, 1.3, 1),
            ('rock_red', 34, -3, 9, .4, 1.6, 1, .5, 1.4, 0), ('tuft1', 150, -3, 9, .15, 1, 0, .8, 1.3, 1)], None,
            pal=['e2ab5e', 'efc67c', 'a9583a', 'cf8a4a', 'dc9a62'], high=(6, 9), cliff=(.13, .24),
            amb='7a6462', night='2a2348', maxh=7),
        Planet(2, 'GLACIUS', 42, 33, -.6, '9fd8ee', [
            ('ice_spike', 60, -.2, 9, .2, 2, 1, .7, 1.6, 0), ('snow_pine', 80, .2, 6, .16, 2, 1, .8, 1.4, 1),
            ('frost_bloom', 50, 0, 6, .2, 1.4, 0, .8, 1.3, 0), ('ice_rock', 30, 0, 10, .4, 1.6, 1, .6, 1.4, 0),
            ('tuft2', 120, 0, 6, .15, 1, 0, .8, 1.3, 1)], None,
            pal=['dfeaf6', 'f6fbff', '7f93b0', 'b9d9ea', 'ffffff'], high=(5, 8), cliff=(.16, .28),
            amb='6d82a8', night='1c2c5a'),
        Planet(3, 'MYCELIA', 40, 44, -.4, '4b2f7e', [
            ('mush_big', 60, .2, 9, .12, 2.8, 1, .8, 1.7, 1), ('mush_cluster', 60, .1, 9, .2, 1.6, 0, .8, 1.4, 0),
            ('glow_bulb', 60, .0, 9, .2, 1.8, 0, .8, 1.4, -1), ('rock_moss', 24, .1, 9, .4, 1.8, 1, .6, 1.3, 0),
            ('tuft3', 150, 0, 9, .15, 1, 0, .8, 1.3, 0)], None,
            pal=['5b3c8c', '7d4a9e', '4a3a66', '3f6d78', 'a05fb0'], high=(3.5, 6), cliff=(.1, .2),
            amb='6a5a8e', night='2c1f5c'),
        Planet(4, 'PYROS', 44, 55, -.7, 'ff6a1a', [
            ('basalt', 60, .3, 9, .2, 2.4, 1, .8, 1.6, 1), ('vent', 24, .3, 6, .1, 3, 1, .8, 1.3, 0),
            ('char_tree', 50, .4, 8, .14, 2.2, 1, .8, 1.4, -1), ('ember_bloom', 50, .2, 9, .2, 1.4, 0, .8, 1.3, 0),
            ('rock_dark', 36, 0, 9, .4, 1.6, 1, .5, 1.4, 0)], None,
            pal=['5c4a4a', '6e5450', '463c44', '7a3a28', '8f7c78'], high=(5, 8), cliff=(.12, .22),
            amb='7a5650', night='3a1c30'),
        Planet(5, 'AQUARIS', 48, 66, 0.0, '1fa7b8', [
            ('palm', 80, .6, 6, .16, 2, 1, .8, 1.3, 0), ('coral', 60, -1.0, .8, .3, 2, 0, .8, 1.6, 0),
            ('shell_rock', 30, .1, 9, .4, 1.8, 1, .6, 1.4, 0), ('tide_bloom', 50, .5, 9, .2, 1.3, 0, .8, 1.3, 0),
            ('tuft4', 150, .6, 9, .2, 1, 0, .8, 1.3, 0)], None,
            pal=['58b06a', '86c96a', '8c8a80', 'f2e0ae', '9fd08a'], high=(5, 9), cliff=(.14, .24),
            amb='5e8090', night='14305a', gap=36),
    ]


if __name__ == '__main__':
    import sys
    from PIL import Image
    ims = []
    for p in make():
        p.place()
        print(p.name, len(p.placed), len(p.crystals), len(p.spawns))
        ims.append((p.globe(384) * 255).astype(np.uint8))
    Image.fromarray(np.vstack([np.hstack(ims[:3]), np.hstack(ims[3:])])).save(sys.argv[1])
