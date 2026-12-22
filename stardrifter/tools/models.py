"""Procedural low-poly models. D=1 builds DS versions, D=2 builds rounder 3DS versions."""
import struct
import numpy as np
from core import rgb, norm, lerp
from textures import SWATCH

pi = np.pi


def C(c):
    return rgb(c) if isinstance(c, str) else np.asarray(c, float)


def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Y = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Z = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    return Y @ X @ Z


class Mesh:
    def __init__(s, D=1):
        s.D = D
        s.f = []            # (P[n,3], N[n,3], UV[n,2], Col[n,3], Glow[3], swatch)
        s.M, s.T = np.eye(3), np.zeros(3)

    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, sc=1.0):
        s.M = rot(rx, ry, rz) * sc
        s.T = np.array([x, y, z], float)
        return s

    def seg(s, n):
        if s.D == 1:                      # DS: 2048 polygons for the whole picture
            return 3 if n <= 4 else 4 if n <= 6 else 5 if n <= 8 else 6 if n <= 10 else 8
        return int(round(n * (1.3 if s.D == 2 else 2.1)))   # D=3 is the phone version

    def face(s, P, N, UV, col, sw, glow=0.0):
        P = np.asarray(P, float) @ s.M.T + s.T
        N = norm(np.asarray(N, float) @ s.M.T)
        col = np.asarray(col, float)
        if col.ndim == 1:
            col = np.tile(col, (len(P), 1))
        s.f.append((P, N, np.clip(np.asarray(UV, float), .01, .99), col, np.asarray(glow) * np.ones(3), SWATCH[sw]))

    def poly(s, P, col, sw='plain', UV=None, double=False, glow=0.0):
        P = np.asarray(P, float)
        n = norm(np.cross(P[1] - P[0], P[2] - P[0]))
        if UV is None:
            UV = [(0, 1), (1, 1), (1, 0), (0, 0)][:len(P)] if len(P) == 4 else [(0, 1), (1, 1), (.5, 0)]
        col = np.asarray(C(col) if isinstance(col, str) else [C(c) for c in col] if isinstance(col, (list, tuple)) and isinstance(col[0], str) else col, float)
        s.face(P, [n] * len(P), UV, col, sw, glow)
        if double:
            s.face(P[::-1], [-n] * len(P), np.asarray(UV)[::-1], col[::-1] if col.ndim == 2 else col, sw, glow)
        return s

    def lathe(s, prof, seg, col, sw='plain', glow=0.0, flat=False, sx=1, sz=1, arc=1.0, urep=1):
        """revolve [(r, y), ...] bottom to top. col may be one colour or one per ring."""
        n = max(3, s.seg(seg)) if not flat else seg
        prof = [np.array(p, float) for p in prof]
        cols = [C(c) for c in col] if isinstance(col, (list, tuple)) else [C(col)] * len(prof)
        cols += [cols[-1]] * (len(prof) - len(cols))
        if s.D > 1 and not flat and len(prof) > 2:          # smooth the profile on 3DS
            q, qc = [prof[0]], [cols[0]]
            for i in range(len(prof) - 1):
                p0, p1, p2, p3 = prof[max(i - 1, 0)], prof[i], prof[i + 1], prof[min(i + 2, len(prof) - 1)]
                mid = (-p0 + 9 * p1 + 9 * p2 - p3) / 16
                mid[0] = max(mid[0], 0)
                q += [mid, p2]
                qc += [(cols[i] + cols[i + 1]) / 2, cols[i + 1]]
            prof, cols = q, qc
        ys = np.array([p[1] for p in prof])
        ln = np.concatenate([[0], np.cumsum([np.hypot(*(prof[i + 1] - prof[i])) for i in range(len(prof) - 1)])])
        ln /= max(ln[-1], 1e-6)
        nr = []
        for i in range(len(prof)):
            a = prof[min(i + 1, len(prof) - 1)] - prof[max(i - 1, 0)]
            nr.append(norm(np.array([a[1], -a[0]])))
            if prof[i][0] < 1e-4:
                nr[-1] = np.array([0, 1.]) if i else np.array([0, -1.])
        A = np.linspace(0, 2 * pi * arc, n + 1)
        pt = lambda i, a: np.array([np.sin(a) * prof[i][0] * sx, prof[i][1], np.cos(a) * prof[i][0] * sz])
        nm = lambda i, a: norm(np.array([np.sin(a) * nr[i][0] / sx, nr[i][1], np.cos(a) * nr[i][0] / sz]))
        for i in range(len(prof) - 1):
            for k in range(n):
                a, b = A[k], A[k + 1]
                uu = lambda t: abs(((t * urep * 2) % 2) - 1)       # mirrored so there is no seam
                u0, u1 = uu(k / n), uu((k + 1) / n) if (k + 1) / n * urep % 1 else 1.0
                P = [pt(i, a), pt(i, b), pt(i + 1, b), pt(i + 1, a)]
                if flat:
                    fn = norm(np.cross(P[1] - P[0] + 1e-9, P[3] - P[0]) if prof[i][0] > 1e-4 else np.cross(P[2] - P[0], P[3] - P[0]))
                    N = [fn] * 4
                else:
                    N = [nm(i, a), nm(i, b), nm(i + 1, b), nm(i + 1, a)]
                UV = [(u0, 1 - ln[i]), (u1, 1 - ln[i]), (u1, 1 - ln[i + 1]), (u0, 1 - ln[i + 1])]
                cc = np.array([cols[i], cols[i], cols[i + 1], cols[i + 1]])
                idx = [0, 1, 2, 3]
                if prof[i][0] < 1e-4:
                    idx = [0, 2, 3]
                elif prof[i + 1][0] < 1e-4:
                    idx = [0, 1, 2]
                s.face([P[q] for q in idx], [N[q] for q in idx], [UV[q] for q in idx], cc[idx], sw, glow)
        return s

    def ball(s, r, seg, rings, col, sw='plain', glow=0.0, y=0.0, top=1.0, bot=-1.0):
        """ellipsoid; r = (rx, ry, rz)."""
        rx, ry, rz = (r, r, r) if np.isscalar(r) else r
        rings = max(2, rings - 1) if s.D == 1 and bot < -.5 else rings
        t = np.linspace(np.arcsin(bot), np.arcsin(top), rings + 1)
        prof = [(max(np.cos(a), 0) if abs(np.cos(a)) > 1e-6 else 0, np.sin(a) * ry + y) for a in t]
        if isinstance(col, (list, tuple)):
            cs = [C(c) for c in col]
            col = [lerp(cs[0], cs[1], i / rings) if len(cs) == 2 else cs[min(i * len(cs) // (rings + 1), len(cs) - 1)] for i in range(rings + 1)]
        return s.lathe(prof, seg, col, sw, glow, sx=rx, sz=rz)

    def tube(s, p0, p1, r0, r1, seg, col, sw='plain', glow=0.0, cap=True):
        p0, p1 = np.array(p0, float), np.array(p1, float)
        d = p1 - p0
        L = np.linalg.norm(d)
        y = d / L
        x = norm(np.cross(y, [0, 0, 1]) if abs(y[2]) < .9 else np.cross(y, [1, 0, 0]))
        z = np.cross(x, y)
        M0, T0 = s.M, s.T
        s.M, s.T = M0 @ np.stack([x, y, z], 1), M0 @ p0 + T0
        s.lathe([(r0, 0), (r1, L)] + ([(0, L + r1 * .35)] if cap and r1 > 0.001 else []), seg, col, sw, glow)
        s.M, s.T = M0, T0
        return s

    def box(s, c, sz, col, sw='plain', top=1.0, glow=0.0, topz=None, skip=''):
        x, y, z = np.array(sz) / 2
        cx, cy, cz = c
        tz = top if topz is None else topz
        v = lambda a, b, d: (cx + a * x * (top if b > 0 else 1), cy + b * y, cz + d * z * (tz if b > 0 else 1))
        F = dict(f=[(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], b=[(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)],
                 r=[(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)], l=[(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)],
                 t=[(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)], d=[(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)])
        for k, q in F.items():
            if k not in skip:
                s.poly([v(*a) for a in q], col, sw, glow=glow)
        return s

    def shard(s, x, z, r, h, col, lean=(0, 0), seg=5, sw='crystal', glow=0.0, y=0):
        """faceted crystal growing from the ground."""
        M0, T0 = s.M, s.T
        s.M = M0 @ rot(lean[0], 0, lean[1])
        s.T = M0 @ np.array([x, y, z]) + T0
        c = C(col)
        s.lathe([(r * .8, 0), (r, h * .68), (0, h)], seg, [c * .72, c, np.minimum(c * 1.25, 1)], sw, glow, flat=True)
        s.M, s.T = M0, T0
        return s

    def loft(s, rings, seg, col, sw='plain', belly=None, n=2.0, up=(0, 1, 0), caps=(.5, .5), glow=0.0, bump=0.0, vrep=1.0, seed=0, flip=False):
        """One continuous skin through elliptical rings (x, y, z, half width, half height[, colour]).
        n > 2 makes the section boxier, belly shades the underside, bump roughens the surface."""
        c0 = C(col)
        R = np.array([list(r[:5]) + list(C(r[5]) if len(r) > 5 else c0) for r in rings], float)
        if s.D > 1:
            out = [R[0]]
            for i in range(len(R) - 1):
                a, b, c, d = R[max(i - 1, 0)], R[i], R[i + 1], R[min(i + 2, len(R) - 1)]
                m = (-a + 9 * b + 9 * c - d) / 16
                m[3:5] = np.maximum(m[3:5], np.minimum(b[3:5], c[3:5]) * .8)
                m[5:] = (b[5:] + c[5:]) / 2
                out += [m, c]
            R = np.array(out)
        T = np.array([norm(R[min(i + 1, len(R) - 1), :3] - R[max(i - 1, 0), :3]) for i in range(len(R))])
        for e, k in ((0, caps[0]), (1, caps[1])):          # rounded ends
            if k is None:
                continue
            q, t = (R[0], -T[0]) if e == 0 else (R[-1], T[-1])
            r = min(q[3], q[4])
            add = []
            if s.D > 1 and k > .2:
                add.append(np.concatenate([q[:3] + t * r * k * .62, q[3:5] * .76, q[5:]]))
            add.append(np.concatenate([q[:3] + t * r * k, [0, 0], q[5:]]))
            if e == 0:
                R, T = np.vstack([add[::-1], R]), np.vstack([[T[0]] * len(add), T])
            else:
                R, T = np.vstack([R, add]), np.vstack([T, [T[-1]] * len(add)])
        k = s.seg(seg)
        A = np.arange(k) / k * 2 * pi + pi / 2
        up = np.array(up, float)
        side = np.array([norm(np.cross(up, t)) for t in T])
        upv = np.cross(T, side)
        ca, sa = np.cos(A), np.sin(A)
        sx, sy = np.sign(ca) * np.abs(ca) ** (2 / n), np.sign(sa) * np.abs(sa) ** (2 / n)
        P = R[:, None, :3] + side[:, None] * (R[:, 3:4] * sx)[..., None] + upv[:, None] * (R[:, 4:5] * sy)[..., None]
        if bump:
            r0 = np.random.RandomState(seed)
            ph = r0.uniform(0, 6.28, 6)
            w = 1 + bump * (np.sin(P[..., 0] * 5.1 + ph[0] + P[..., 1] * 3) * np.sin(P[..., 1] * 6.3 + ph[1]) + .7 * np.sin(P[..., 2] * 7 + ph[2] + P[..., 0] * 4))
            P = R[:, None, :3] + (P - R[:, None, :3]) * w[..., None]
        # smooth normals from the surface itself
        m = len(R)
        du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
        dv = P[np.minimum(np.arange(m) + 1, m - 1)] - P[np.maximum(np.arange(m) - 1, 0)]
        N = np.cross(du, dv)
        for i in range(m):
            if max(R[i, 3], R[i, 4]) < 1e-6:
                N[i] = -T[0] if i == 0 else T[-1]
        N = norm(N)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R[:, :3], axis=0), axis=1))])
        L = L / max(L[-1], 1e-6) * vrep
        tri = lambda t: abs(((t + 1) % 2) - 1)
        cols = np.repeat(R[:, None, 5:8], k, 1)
        if belly is not None:
            w = np.clip((-sa - .12) / .6, 0, 1)
            cols = cols + (C(belly) - cols) * (w * w * (3 - 2 * w))[None, :, None]
        for i in range(m - 1):
            for j in range(k):
                q = (j + 1) % k
                I = [(i, j), (i, q), (i + 1, q), (i + 1, j)]
                U = [(tri(j / k * 2), tri(L[i])), (tri((j + 1) / k * 2), tri(L[i])), (tri((j + 1) / k * 2), tri(L[i + 1])), (tri(j / k * 2), tri(L[i + 1]))]
                keep = [0, 1, 2, 3]
                if max(R[i, 3:5]) < 1e-6:
                    keep = [0, 2, 3]
                elif max(R[i + 1, 3:5]) < 1e-6:
                    keep = [0, 1, 2]
                if flip:
                    keep = keep[::-1]
                s.face([P[I[z]] for z in keep], [N[I[z]] * (-1 if flip else 1) for z in keep], [U[z] for z in keep], [cols[I[z]] for z in keep], sw, glow)
        return s

    def limb(s, pts, seg, col, sw='plain', **k):
        """loft with round sections: (x, y, z, r[, colour])"""
        return s.loft([(p[0], p[1], p[2], p[3], p[3]) + tuple(p[4:]) for p in pts], seg, col, sw, **k)

    def patch(s, r, a0, a1, b0, b1, na, nb, col, sw='plain', glow=0.0, lift=0.0, round_=2.6):
        """curved panel lying on an ellipsoid, facing +z, with rounded corners"""
        na, nb = na * s.D, nb * s.D
        r = np.array(r, float)

        def pt(u, v):                           # u, v in -1..1, squeezed into a superellipse
            m = max(abs(u), abs(v), 1e-6)
            k = m / max((abs(u) ** round_ + abs(v) ** round_) ** (1 / round_), 1e-6)
            u, v = u * k, v * k
            a = np.radians((a0 + a1) / 2 + u * (a1 - a0) / 2)
            b = np.radians((b0 + b1) / 2 + v * (b1 - b0) / 2)
            d = np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)])
            return d * r * (1 + lift * (1 - max(abs(u), abs(v)) ** 3)), norm(d / r)
        for i in range(na):
            for j in range(nb):
                c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                q = [pt(x / na * 2 - 1, y / nb * 2 - 1) for x, y in c]
                s.face([z[0] for z in q], [z[1] for z in q], [(x / na, 1 - y / nb) for x, y in c], C(col), sw, glow)
        return s

    def rim(s, r, a0, a1, b0, b1, w, k, col, round_=2.6, lift=.05):
        """raised frame around a patch"""
        k *= s.D
        r = np.array(r, float)

        def pt(t, e, h):
            c, z = np.cos(t), np.sin(t)
            u, v = np.sign(c) * abs(c) ** (2 / round_), np.sign(z) * abs(z) ** (2 / round_)
            a = np.radians((a0 + a1) / 2 + u * ((a1 - a0) / 2 + e))
            b = np.radians((b0 + b1) / 2 + v * ((b1 - b0) / 2 + e))
            return np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)]) * r * h
        for i in range(k):
            t0, t1 = i / k * 2 * pi, (i + 1) / k * 2 * pi
            for (e0, h0), (e1, h1) in (((-1.5, 1.0), (w * .4, 1 + lift)), ((w * .4, 1 + lift), (w, .99))):
                s.poly([pt(t0, e0, h0), pt(t0, e1, h1), pt(t1, e1, h1), pt(t1, e0, h0)], col)
        return s

    def card(s, c, right, up, cell, col, nrmc=None):
        """alpha-tested leaf card. shaded as if it were part of a round canopy centred on nrmc"""
        c, right, up = (np.array(v, float) for v in (c, right, up))
        P = np.array([c - right - up, c + right - up, c + right + up, c - right + up])
        N = np.tile(norm(np.cross(right, up)), (4, 1)) if nrmc is None else norm(P - np.array(nrmc, float))
        K = np.array([C(col) * .72, C(col) * .72, C(col), C(col)])
        s.f.append((P @ s.M.T + s.T, norm(N @ s.M.T), np.array([(0., 1), (1, 1), (1, 0), (0, 0)]), np.clip(K, 0, 1), np.zeros(3), 100 + cell))
        return s

    def hull(s, pts, col, sw='stone', top=None, smooth=False):
        """faceted boulder"""
        from scipy.spatial import ConvexHull
        pts = np.asarray(pts, float)
        h = ConvexHull(pts)
        lo, hi = pts.min(0), pts.max(0)
        vn = {}
        F = []
        for t, e in zip(h.simplices, h.equations):
            P, n = pts[t], e[:3]
            if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), n) < 0:
                P, t = P[::-1], t[::-1]
            F.append((P, t, n))
            for i in t:
                vn[i] = vn.get(i, 0) + n
        for P, t, n in F:
            ax = np.argsort(np.abs(n))[:2]
            U = np.clip((P[:, sorted(ax)] - lo[sorted(ax)]) / max(hi - lo), 0, 1)
            c = np.repeat((C(col) * (.92 + .16 * ((t.sum() * 7) % 5) / 4))[None], 3, 0)
            if top is not None:
                w = np.clip((n[1] - .55) / .25, 0, 1)
                c = c + (C(top) - c) * w
            s.face(P, [norm(n * 1.6 + norm(vn[i])) for i in t] if smooth else [n] * 3, U, np.clip(c, 0, 1), sw)
        return s

    def eye(s, x, y, z, r, lid='8a7a6a', out=35, white=False):
        """glossy eye with a brow, mirrored left and right"""
        for sg in (-1, 1):
            M0, T0 = s.M, s.T
            s.M = M0 @ rot(-6, sg * out)
            s.T = M0 @ np.array([x * sg, y, z]) + T0
            if s.D == 1:
                s.ball((r, r * 1.08, r * .6), 5, 2, '1c1420')
                k = r * .3
                s.poly([(-r * .28 - k, r * .3 - k, r * .62), (-r * .28 + k, r * .3 - k, r * .62), (-r * .28 + k, r * .3 + k, r * .56), (-r * .28 - k, r * .3 + k, r * .56)], 'ffffff', glow=.7)
                s.M, s.T = M0, T0
                continue
            s.ball((r, r * 1.08, r * .6), 7, 3, 'fff8ea' if white else '1c1420')
            T1 = s.T.copy()
            if white:
                s.T = s.M @ np.array([0, 0, r * .3]) + T1
                s.ball((r * .55, r * .7, r * .42), 5, 3, '1c1420')
            s.T = s.M @ np.array([-r * .28, r * .36, r * (.62 if white else .5)]) + T1
            s.ball(r * .24, 3, 2, 'ffffff', glow=.7)
            s.T = s.M @ np.array([0, r * .45, -r * .06]) + T1
            s.M = s.M @ rot(-18)
            s.ball((r * 1.22, r * .8, r * .72), 6 if s.D == 1 else 7, 2, lid, bot=0.0)
            s.M, s.T = M0, T0
        return s


# --------------------------------------------------------------------------- astronaut (jointed: pelvis is the origin of the body)
W, W2, O, DK, DK2 = 'f4f5f8', 'c9cfdc', 'f47a24', '39415a', '6d7690'


def hero_head(D):                                   # origin at the neck
    m = Mesh(D)
    m.at(0, .235, 0).ball((.235, .245, .25), 10, 6, [W2, W, W], bot=-.86)
    H = (.235, .245, .25)
    m.patch(H, -62, 62, -30, 34, 5, 3, 'ffffff', 'glass', glow=.05, lift=.055)
    m.rim(H, -62, 62, -30, 34, 9, 12, DK2, lift=.075)
    m.at(0, .0, 0).lathe([(.15, -.035), (.185, -.01), (.185, .025), (.15, .045)], 10, [DK, O, O, DK])
    for sg in (-1, 1):
        m.at(sg * .222, .235, -.02, rz=-90 * sg).lathe([(.085, -.02), (.085, .03), (.055, .045), (0, .045)], 8, [DK2, W2, O, O])
        m.at(sg * .15, .435, .085, rx=70).lathe([(.045, -.04), (.045, .035), (0, .04)], 6, [W2, DK, 'fff6c0'], glow=.12)
    m.at().limb([(.2, .3, -.07, .012), (.215, .46, -.1, .008), (.21, .56, -.12, .007)], 3, DK2).at(.21, .575, -.122).ball(.024, 5, 3, O, glow=.5)
    return m


def hero_body(D):
    m = Mesh(D)
    f = (0, 0, 1)
    m.at().loft([(0, -.075, 0, .115, .1, W2), (0, -.01, 0, .168, .135, W2), (0, .07, 0, .16, .128, W), (0, .15, .004, .163, .13, W), (0, .27, .012, .205, .15, W), (0, .36, 0, .205, .142, W), (0, .425, -.004, .13, .12, W2)], 10, W, 'suit', up=f, caps=(.2, None), n=2.3)
    m.loft([(0, .045, 0, .176, .143), (0, .1, 0, .172, .14)], 10, DK, up=f, caps=(None, None), n=2.3)           # belt
    m.at(0, .072, .148).box((0, 0, 0), (.075, .06, .025), O)
    for sg in (-1, 1):                              # harness and pouches
        m.at().poly([(sg * .135, .1, .118), (sg * .175, .1, .1), (sg * .165, .29, .122), (sg * .12, .29, .15)][::sg], O)
        m.poly([(sg * .12, .29, .15), (sg * .165, .29, .122), (sg * .15, .43, .05), (sg * .11, .43, .06)][::sg], O)
        m.at(sg * .172, .05, .03, ry=sg * 78).box((0, 0, 0), (.1, .095, .05), DK2, top=.9)
        m.at(sg * .2, .37, 0).ball((.085, .075, .098), 7, 3, [W, O], bot=-.2)      # shoulder cap
    m.at(0, .235, .158, rx=-6).box((0, 0, 0), (.16, .125, .05), W2, top=.92, topz=.8)
    m.box((-.025, .015, .028), (.075, .055, .012), '28304a').box((-.025, .015, .034), (.06, .04, .008), '4af0c0', glow=.35)
    m.box((.05, .03, .028), (.026, .026, .014), O, glow=.2).box((.05, -.012, .028), (.026, .026, .014), '58a8ff', glow=.2)
    # life-support pack
    m.at().loft([(0, .02, -.2, .15, .07, DK2), (0, .07, -.21, .175, .088, W2), (0, .3, -.215, .175, .09, W), (0, .4, -.2, .14, .066, W2)], 8, W, 'metal', up=f, n=4, caps=(.15, .3))
    for sg in (-1, 1):
        m.at(sg * .1, .05, -.315).lathe([(.03, -.02), (.058, .015), (.062, .25), (.04, .3), (0, .315)], 7, [DK2, O, O, W2, W2])
        m.at(sg * .1, .03, -.29).lathe([(.066, -.11), (.036, -.04), (.036, .0)], 7, [DK, DK2, DK2])
        m.at(sg * .1, -.075, -.29, rx=180).lathe([(.055, 0), (0, .005)], 7, 'ffb060', glow=.45)
        m.at().limb([(sg * .12, .36, -.2, .02), (sg * .2, .43, -.09, .02), (sg * .13, .43, .06, .017)], 4, DK, caps=(None, None))
    return m


def hero_arm(D):                                    # shoulder to elbow
    m = Mesh(D)
    m.limb([(0, .03, 0, .068), (.004, -.04, 0, .074), (.004, -.12, -.004, .064), (0, -.205, 0, .056)], 7, W, 'suit', up=(0, 0, 1), caps=(.6, .3))
    m.at(0, -.2, -.012).ball((.06, .05, .06), 6, 3, DK2)
    return m


def hero_fore(D):                                   # elbow to glove
    m = Mesh(D)
    f = (0, 0, 1)
    m.limb([(0, .01, 0, .055), (0, -.06, .004, .062), (0, -.14, .01, .054)], 7, W, up=f, caps=(.4, None))
    m.limb([(0, -.125, .01, .06, O), (0, -.165, .012, .064, O)], 7, O, up=f, caps=(None, None))
    m.loft([(0, -.16, .012, .05, .052), (0, -.21, .02, .036, .056), (0, -.265, .032, .032, .05), (0, -.295, .045, .022, .03)], 7, DK, up=f)
    m.limb([(0, -.19, .055, .022), (0, -.225, .088, .02), (0, -.255, .095, .014)], 5, DK, up=f)
    return m


def hero_leg(D):                                    # hip to knee
    m = Mesh(D)
    m.limb([(0, .05, 0, .078), (.006, -.05, .004, .096), (.004, -.15, .004, .08), (0, -.25, .0, .068)], 8, W, 'suit', up=(0, 0, 1), caps=(.5, .3))
    m.at(0, -.245, .035).ball((.056, .062, .05), 6, 3, [DK2, O])
    return m


def hero_shin(D):                                   # knee to boot
    m = Mesh(D)
    f = (0, 0, 1)
    m.limb([(0, .015, 0, .066), (0, -.07, -.01, .076), (0, -.15, -.006, .066)], 8, W, up=f, caps=(.4, None))
    m.limb([(0, -.14, -.006, .074, O), (0, -.175, -.005, .077, O), (0, -.25, 0, .064, DK2), (0, -.29, .004, .062, DK2)], 8, DK2, up=f, caps=(None, None))
    m.loft([(0, -.292, -.075, .055, .05), (0, -.285, -.03, .068, .062), (0, -.295, .06, .072, .052), (0, -.31, .13, .064, .036)], 8, DK2, n=2.8, caps=(.4, .6))
    m.loft([(0, -.338, -.09, .06, .02), (0, -.338, .0, .072, .022), (0, -.338, .1, .078, .022), (0, -.336, .16, .058, .02)], 8, '232a3e', n=3.5, caps=(.5, .6))
    return m


def ship(D):
    m = Mesh(D)
    B = '9aa4bc'
    m.at().loft([(0, .98, -2.05, .5, .42, DK2), (0, 1.0, -1.7, .66, .52, W), (0, 1.02, -.8, .72, .56, W), (0, 1.0, .2, .66, .5, W), (0, .94, 1.2, .5, .37, W), (0, .88, 2.0, .31, .23, W), (0, .84, 2.5, .15, .12, O)], 10, W, 'metal', belly=B, n=2.7, caps=(.1, .9), vrep=2)
    m.loft([(0, .9, 1.62, .405, .3, O), (0, .885, 1.82, .36, .265, O)], 10, O, belly='b8561a', n=2.7, caps=(None, None))
    # canopy sits in a dark sill
    m.loft([(0, 1.36, -.52, .3, .1), (0, 1.4, -.1, .41, .13), (0, 1.33, .7, .37, .13), (0, 1.2, 1.32, .2, .09)], 9, DK, n=2.4)
    m.loft([(0, 1.44, -.42, .2, .14), (0, 1.5, -.05, .33, .3), (0, 1.43, .55, .31, .27), (0, 1.27, 1.15, .16, .12)], 9, 'ffffff', 'glass', glow=.05, caps=(.5, .6))
    m.loft([(0, 1.5, .02, .345, .315), (0, 1.5, .09, .345, .315)], 9, DK2, caps=(None, None))
    # spine and dorsal intake
    m.loft([(0, 1.5, -1.85, .14, .1, DK2), (0, 1.56, -1.3, .2, .16, W), (0, 1.55, -.72, .22, .2, O), (0, 1.53, -.58, .19, .17, DK)], 8, W, 'metal', n=3, caps=(.2, .05))
    for z, r in ((-2.05, .4),):                      # main engine bell
        m.at(0, .98, z, rx=90).lathe([(r * .75, .05), (r * 1.05, -.18), (r * 1.12, -.36), (r * .92, -.34), (r * .5, -.1)], 10, [DK, DK2, B, DK, DK])
        m.at(0, .98, z - .13, rx=-90).lathe([(r * .72, 0), (0, .02)], 10, '9af0ff', glow=.85)
    for sg in (-1, 1):
        # wing with real thickness, swept back and slightly drooped
        m.at().loft([(sg * .45, .98, -.55, .98, .13, W), (sg * 1.05, .92, -.75, .78, .085, W), (sg * 1.5, .86, -.92, .64, .065, W), (sg * 1.62, .845, -.96, .61, .062, O), (sg * 2.3, .76, -1.2, .42, .045, O)], 8, W, 'metal', belly=B, caps=(None, .4), n=2.2)
        # nacelle
        m.loft([(sg * 2.35, .76, -2.0, .17, .17, DK2), (sg * 2.35, .76, -1.75, .235, .235, W), (sg * 2.35, .76, -1.05, .25, .25, W), (sg * 2.35, .76, -.45, .215, .215, W), (sg * 2.35, .76, -.36, .215, .215, O), (sg * 2.35, .76, -.05, .12, .12, O)], 9, W, 'metal', belly=B, caps=(.05, .8))
        m.at(sg * 2.35, .76, -2.0, rx=90).lathe([(.13, .02), (.185, -.1), (.2, -.2), (.15, -.18)], 8, [DK, DK2, B, DK])
        m.at(sg * 2.35, .76, -2.07, rx=-90).lathe([(.14, 0), (0, .01)], 8, '9af0ff', glow=.85)
        # tail fin, side intake, landing leg
        m.at().loft([(sg * .42, 1.32, -1.45, .52, .06, W), (sg * .6, 1.72, -1.7, .4, .045, W), (sg * .66, 1.86, -1.79, .36, .04, O), (sg * .85, 2.3, -2.05, .22, .028, O)], 7, W, 'metal', up=(1, 0, 0), caps=(None, .4))
        m.loft([(sg * .66, .92, -1.2, .14, .24, W), (sg * .74, .92, -.3, .17, .25, W), (sg * .74, .92, .28, .15, .22, O), (sg * .73, .92, .33, .12, .18, '20263a')], 8, W, 'metal', n=3.6, caps=(.3, .02))
        m.limb([(sg * .55, .62, -1.0, .075), (sg * .8, .32, -1.05, .05), (sg * .92, .1, -1.08, .05)], 5, DK2).at(sg * .93, .055, -1.06).loft([(0, 0, -.2, .11, .04), (0, 0, .18, .12, .04)], 6, DK, n=3)
    m.at().limb([(0, .6, 1.0, .07), (0, .3, 1.12, .05), (0, .1, 1.16, .05)], 5, DK2).at(0, .055, 1.18).loft([(0, 0, -.17, .1, .04), (0, 0, .17, .11, .04)], 6, DK, n=3)
    return m


# --------------------------------------------------------------------------- plants and rocks
def canopy(m, c, r, n, cell, dark, light, seed, size=.62):
    """dark leafy core wrapped in leaf cards"""
    c = np.array(c, float)
    r = np.array(r, float)
    rr = np.random.RandomState(seed)
    m.at(*c).ball(r * .8, 7, 4, [dark, C(dark) * .6 + C(light) * .4], 'leaf')
    n = n if m.D == 1 else int(n * (2.2 if m.D == 2 else 5))
    size *= 1 if m.D < 3 else .8
    for i in range(n):                               # evenly spread directions
        y = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + seed
        d = np.array([np.cos(a) * np.sqrt(1 - y * y), y * .95 + .05, np.sin(a) * np.sqrt(1 - y * y)])
        p = c + d * r * .8
        rt = norm(np.cross([0, 1, 0], d) + rr.uniform(-.25, .25, 3))
        u = norm(np.cross(d, rt) + d * .45)
        s = size * r.mean() * rr.uniform(.85, 1.2)
        m.at().card(p, rt * s, u * s, cell, lerp(C(dark), C(light), np.clip(.5 + d[1] * .55, 0, 1)), c - np.array([0, r[1] * .3, 0]))
    return m


def tree_round(D):
    m = Mesh(D)
    m.limb([(0, -.15, 0, .3, '5e4530'), (.02, .12, 0, .19, '7a5a3c'), (.06, .7, .02, .14, '8a6644'), (.0, 1.3, .03, .12, '8a6644'), (.02, 1.8, 0, .1, '8a6644')], 7, '8a6644', 'bark', up=(0, 0, 1), caps=(None, .3), bump=.06)
    m.limb([(.04, 1.05, .02, .075), (.38, 1.5, .12, .05), (.6, 1.8, .2, .04)], 5, '7a5a3c', 'bark', caps=(None, None)).limb([(.02, 1.2, 0, .065), (-.32, 1.6, -.1, .045), (-.5, 1.9, -.14, .04)], 5, '7a5a3c', 'bark', caps=(None, None))
    canopy(m, (.0, 2.45, 0), (1.05, .82, 1.05), 13, 5, '3a7a30', 'a2dc58', 3, .66)
    canopy(m, (.72, 1.98, .3), (.58, .44, .58), 5, 5, '34702c', '8ac84c', 7, .8)
    for x, y, z in ((.62, 2.1, .85), (-.78, 2.2, .6), (.1, 1.85, 1.0)):
        m.at(x, y, z).ball((.11, .12, .11), 5, 3, ['d83a4a', 'ff7a70'])
    return m


def pine(cols, trunk='6e4e36', snow=None):
    def f(D):
        m = Mesh(D)
        m.limb([(0, -.1, 0, .2), (0, .3, 0, .13), (0, 1.6, 0, .08), (0, 2.9, 0, .03)], 6, trunk, 'bark', up=(0, 0, 1), caps=(None, None))
        tiers = 4 if D == 1 else 6
        for i in range(tiers):
            t = i / (tiers - 1)
            y, r = lerp(.75, 2.75, t), lerp(1.05, .3, t)
            k = 5 if D == 1 else 7
            m.at(0, y, 0, ry=i * 33).lathe([(r * .82, -.22), (r * .3, .16), (0, .52)], 6, [C(cols[0]) * .62, C(cols[0]), C(snow or cols[1])], 'leaf')
            for j in range(k):
                a = j / k * 2 * pi + i * .9
                d = np.array([np.sin(a), 0, np.cos(a)])
                q = np.array([np.cos(a), 0, -np.sin(a)])
                o = np.array([0, y + .1, 0]) + d * r * .55
                # card points outward and droops; the tip of the needles is at the bottom of the texture
                m.at().card(o, q * r * .52, -(d * r * .52 - np.array([0, .24 * r + .08, 0])), 6, lerp(C(cols[0]), C(snow or cols[1]), .55 + .4 * t), (0, y - .7, 0))
        return m
    return f


def rock(col, sw='stone', seed=1, moss=None):
    def f(D):
        m = Mesh(D)
        r = np.random.RandomState(seed)

        def boulder(c, s, n):
            p = norm(r.normal(size=(n, 3))) * r.uniform(.86, 1.05, (n, 1))
            p *= np.array(s)
            p[:, 1] = np.maximum(p[:, 1], -s[1] * .4)
            return m.at(*c, ry=r.uniform(0, 90)).hull(p, col, sw, moss, smooth=D > 1)
        k = 18 if D == 1 else 46
        boulder((0, .22, 0), (1.0, .72, .84), k)
        boulder((.78, .1, .4), (.46, .38, .4), k // 2)
        boulder((-.62, .06, .58), (.34, .27, .32), k // 2 - 1)
        return m
    return f


def cross(cell, w=1.0, h=1.0):
    def f(D):
        m = Mesh(D)
        for a in ((20, 110) if D == 1 else (0, 60, 120)):
            q = rot(0, a) @ np.array([w / 2, 0, 0])
            m.at().card((0, h / 2, 0), q, (0, h / 2, 0), cell, 'ffffff')
        m.f = [(P, np.tile([0, 1., 0], (4, 1)), UV, np.ones((4, 3)), g, s) for P, N, UV, c, g, s in m.f]
        return m
    return f


def cactus(D):
    m = Mesh(D)
    g, gl = '4a8f48', '8ccc60'
    z = (0, 0, 1)
    m.limb([(0, -.1, 0, .24, '6a7a48'), (0, .2, 0, .3, g), (.02, .9, 0, .33, g), (.0, 1.6, 0, .3, gl), (0, 1.95, 0, .2, gl)], 9, g, 'cactus', up=z, caps=(None, .8), vrep=2)
    m.limb([(-.2, .85, 0, .13), (-.52, .84, .02, .15), (-.7, 1.02, .02, .17), (-.72, 1.4, .02, .16, gl), (-.71, 1.62, .02, .11, gl)], 7, g, 'cactus', up=z, caps=(None, .8))
    m.limb([(.2, 1.12, 0, .11), (.46, 1.12, -.03, .13), (.6, 1.28, -.04, .145), (.61, 1.66, -.04, .13, gl), (.6, 1.8, -.04, .09, gl)], 7, g, 'cactus', up=z, caps=(None, .8))
    for x, y, zz, s in ((0, 2.12, 0, 1), (-.71, 1.73, .02, .7), (.12, 2.04, .15, .6)):
        for i in range(5):
            a = i * 1.257
            m.at(x, y - .03, zz, ry=np.degrees(a), sc=s).poly([(-.05, 0, .02), (.05, 0, .02), (.075, .14, .1), (-.075, .14, .1)], ['c83a78', 'c83a78', 'ff9ac8', 'ff9ac8'], double=True)
    return m


def rock_arch(D):
    m = Mesh(D)
    pts = []
    for i, t in enumerate(np.linspace(-.12, pi + .1, 9)):
        r = .62 + .42 * abs(t / pi - .5) * 2 + .1 * np.sin(i * 2.4)
        pts.append((-np.cos(t) * 2.5 + .12 * np.sin(i * 3), np.sin(t) * 2.9 - .2, .15 * np.sin(i * 1.7), r * 1.05, r * .9, lerp(C('a8522e'), C('e89c60'), np.clip(np.sin(t), 0, 1) * .8 + .1 * (i % 2))))
    m.loft(pts, 8, 'c8744a', 'stone', up=(0, 0, 1), caps=(None, None), bump=.12, vrep=4, seed=2)
    return m


def bones(D):
    m = Mesh(D)
    b, b2 = 'efe4cc', 'b8a480'
    for i in range(7):
        z = -1.7 + i * .42
        m.at(0, .24 + .05 * np.sin(i), z).ball((.12, .13, .17), 5, 3, [b2, b])
    for i in range(5):
        z, h = -1.25 + i * .46, .62 + .12 * i
        for sg in (-1, 1):
            m.at().limb([(sg * .06, .28, z, .06), (sg * h * .62, h * .75, z + .04, .06), (sg * h * .72, h * 1.25, z + .12, .045), (sg * h * .42, h * 1.7, z + .2, .015)], 4, b, caps=(None, .5))
    m.at().loft([(0, .42, 1.1, .16, .15), (0, .52, 1.35, .31, .27), (0, .48, 1.7, .27, .22), (0, .36, 2.05, .19, .14), (0, .3, 2.3, .13, .1)], 8, b, belly=b2)
    m.loft([(0, .2, 1.5, .2, .06), (0, .13, 2.15, .12, .05)], 6, b2)
    m.at(0, .5, 1.72).eye(.215, 0, 0, .105, b2, 55)
    m.f = [q for q in m.f if q[4].max() < .5]        # empty sockets, no highlight
    for sg in (-1, 1):
        m.at().limb([(sg * .22, .7, 1.35, .09), (sg * .55, .92, 1.2, .07), (sg * .85, 1.3, 1.3, .015)], 5, b, caps=(None, .5))
    return m


def bloom(stem, petal, core, n=6, glow=0.0, h=.7, sw='plain', up=.25):
    def f(D):
        m = Mesh(D)
        z = (0, 0, 1)
        m.limb([(0, -.05, 0, .045), (.05, h * .5, .02, .032), (0, h, 0, .04)], 5, stem, up=z, caps=(None, None))
        c = C(petal)
        for layer in range(2):
            k = n if layer == 0 else max(n - 2, 4)
            for i in range(k):
                a = i / k * 2 * pi + layer * pi / k
                d, q = np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])
                R, U = (.48, up) if layer == 0 else (.3, up * 1.5)
                p0 = np.array([0, h, 0.]) + d * .04
                w = R * 3.0 / k
                p1 = p0 + d * R * .55 + np.array([0, U * .85, 0])
                p2 = p0 + d * R + np.array([0, U * (.75 if layer == 0 else 1.15), 0])
                ca, cb, cc = c * .55, c, np.clip(c * .75 + .25, 0, 1)
                m.at().poly([p0 - q * .03, p0 + q * .03, p1 + q * w, p1 - q * w], np.array([ca, ca, cb, cb]), sw, double=True, glow=c * glow)
                m.poly([p1 - q * w, p1 + q * w, p2], np.array([cb, cb, cc]), sw, double=True, glow=c * glow)
        m.at(0, h + .05).ball((.085, .1, .085), 6, 3, [C(core) * .7, core], glow=C(core) * max(glow, .2))
        for sg in (-1, 1):
            m.at().poly([(0, .06, .03), (0, .06, -.03), (sg * .22, .34, -.09), (sg * .2, .34, .09)], [stem] * 4, 'leaf', double=True).poly([(sg * .2, .34, .09), (sg * .22, .34, -.09), (sg * .44, .3, 0)], [stem] * 3, 'leaf', double=True)
        return m
    return f


def ice_spike(D):
    m = Mesh(D)
    for x, z, r, h, a, b in ((0, 0, .4, 2.7, 3, -4), (.48, .18, .26, 1.7, 9, -20), (-.42, .3, .25, 1.45, 14, 18), (.05, -.46, .23, 1.25, -20, 0), (-.5, -.3, .16, .8, -16, 28), (.35, .55, .15, .7, 30, -14)):
        m.at().shard(x, z, r, h, '9cd6fa', (a, b), 6, glow=C('2a5a80') * .35, y=-.08)
    return m


def shroom(m, x, z, h, r, cap, stem, glow=0.0, lean=0.0, seg=9):
    c = C(cap)
    y = (0, 0, 1)
    ox = lambda t: x + lean * t * t
    m.at().limb([(x, -.08, z, r * .34, C(stem) * .75), (ox(.3), h * .22, z, r * .2, stem), (ox(.7), h * .52, z, r * .17, stem), (ox(1), h * .78, z, r * .22, 'ffffff')], 7, stem, 'stripe', up=y, caps=(None, None))
    X = ox(1)
    m.at(X, h * .74, z, rz=-lean * 25).lathe([(r * .2, .015 * h), (r * .7, -.01 * h), (r * .97, -.05 * h)][::-1], seg, [c * .55, c * .35 + .3, c * .2 + .45], 'stripe', glow=c * glow * .7)
    n = m.seg(seg) * (2 if m.D == 1 else 4)
    m.f[-n:] = [(P[::-1], np.tile(norm(-m.M[:, 1]), (len(P), 1)), U[::-1], cc[::-1], g, s) for P, N, U, cc, g, s in m.f[-n:]]
    m.lathe([(r * .97, -.05 * h), (r * 1.03, .0), (r * .9, h * .12), (r * .55, h * .25), (0, h * .31)], seg, [c * .55, c * .8, c, np.clip(c * 1.1 + .04, 0, 1), np.clip(c * 1.1 + .1, 0, 1)], 'spots', glow=c * glow * .3)
    return m


def mushroom(cap, stem, h, r, glow=0.0, lean=.0):
    return lambda D: shroom(Mesh(D), 0, 0, h, r, cap, stem, glow, lean)


def mush_cluster(D):
    m = Mesh(D)
    for x, z, k, c, l in ((0, 0, 1.05, 'e8588a', .06), (.42, .22, .7, 'f59a52', .16), (-.36, .28, .6, '52cade', -.16), (.12, .5, .38, 'e8588a', .04)):
        shroom(m, x, z, k, .44 * k, c, 'eadcf0', .35, l, 7)
    return m


def glow_bulb(D):
    m = Mesh(D)
    for a, h, b in ((0, 1.6, .2), (2.1, 1.15, .16), (4.2, .8, .14)):
        d = np.array([np.sin(a), 0, np.cos(a)])
        q = [d * .08, d * .2 + [0, h * .5, 0], d * .42 + [0, h * .92, 0], d * .66 + [0, h, 0]]
        m.at().limb([tuple(q[0]) + (.06, '2f5a68'), tuple(q[1]) + (.045, '3a7a80'), tuple(q[2]) + (.035, '4a9aa0'), tuple(q[3]) + (.03, '4a9aa0')], 5, '3a7a80', caps=(None, None))
        p = q[3] - np.array([0, b * 1.15, 0])
        m.at(*p).ball((b, b * 1.35, b), 7, 5, ['d8fff4', '5af0d8'], glow=C('30c8b0') * .8)
        m.at(*(p + [0, b * .8, 0])).lathe([(b * .9, 0), (b * .5, b * .5), (0, b * .7)], 6, ['2f5a68', '3a7a80', '3a7a80'])
        for sg in (-1, 1):
            m.at(0, 0, 0, ry=np.degrees(a)).poly([(0, .02, .05), (sg * .1, .3, .2), (0, .42, .42)], '3a8a88', 'leaf', double=True)
    return m


def basalt(D):
    m = Mesh(D)
    r = np.random.RandomState(5)
    k = 0
    for i in range(-2, 3):
        for j in range(-2, 3):
            x, z = (i + (j % 2) * .5) * .56, j * .485
            q = np.hypot(x, z)
            if q > 1.15 or (D == 1 and q > .95):
                continue
            h = np.clip(2.6 - q * 1.5 + r.uniform(-.45, .35), .35, 3)
            c = C('6c6068') * r.uniform(.82, 1.2)
            m.at(x, -.1, z, ry=30, rz=r.uniform(-2, 2)).lathe([(.33, 0), (.325, h), (.27, h + .05), (0, h + .06)], 6, [c * .55, c, np.minimum(c * 1.35, 1), np.minimum(c * 1.25, 1)], 'stone', flat=True)
            k += 1
    return m


def vent(D):
    m = Mesh(D)
    m.at(0, -.1).loft([(0, 0, 0, 1.15, 1.05, '45363c'), (.03, .3, 0, .85, .8, '54424a'), (0, .7, .03, .55, .52, '6a4a48'), (0, 1.05, 0, .42, .4, 'a85a3a')], 9, '54424a', 'lava', up=(0, 0, 1), caps=(None, None), bump=.1, vrep=1)
    m.at(0, .95).lathe([(.42, 0), (.3, .02), (.24, -.16)], 9, ['a85a3a', 'ff9a48', 'ffd060'], 'plain', glow=.2)
    m.at(0, .8).lathe([(.27, 0), (0, .02)], 8, 'ffc050', glow=.85)
    boulders = ((.95, .5, .22), (-.8, .75, .18), (.3, -1.05, .2))
    for x, z, s in boulders:
        r = np.random.RandomState(int(s * 100))
        m.at(x, .02, z).hull(norm(r.normal(size=(9 * D, 3))) * s, '5a4850', 'lava')
    return m


def char_tree(D):
    m = Mesh(D)
    c, e = '4c3c3c', 'ff7a30'
    z = (0, 0, 1)
    m.limb([(0, -.1, 0, .3), (.05, .25, 0, .19), (-.05, .9, .03, .14), (.06, 1.5, 0, .11), (.0, 2.1, -.05, .07), (.12, 2.65, 0, .02)], 7, c, 'lava', up=z, caps=(None, .5), bump=.08)
    for pts in (((-.02, 1.0, 0, .09), (.4, 1.45, .12, .06), (.55, 1.95, .1, .045), (.85, 2.3, .22, .015)), ((.02, 1.3, 0, .08), (-.42, 1.6, -.1, .055), (-.62, 2.05, 0, .04), (-.9, 2.2, -.1, .012)),
                ((.02, 1.65, 0, .06), (.1, 1.95, -.38, .04), (.0, 2.3, -.6, .012)), ((.44, 1.55, .12, .04), (.8, 1.6, -.1, .03), (1.0, 1.8, -.2, .01)), ((-.05, .1, .1, .1), (-.35, -.02, .4, .06), (-.6, -.12, .5, .03)), ((.1, .1, 0, .1), (.45, -.02, .15, .06), (.7, -.12, .1, .03))):
        m.limb([p + (lerp(C(c), C('b85a34'), min(max(p[1] - 1.5, 0), 1) * .6),) for p in pts], 5, c, 'bark', caps=(None, .5))
    for x, y, zz in ((.86, 2.32, .22), (-.9, 2.22, -.1), (0, 2.32, -.6), (1.0, 1.82, -.2), (.12, 2.68, 0), (-.5, 1.85, -.05)):
        m.at(x, y, zz).shard(0, 0, .07, .24, e, (0, 0), 4, 'plain', glow=C(e) * .7, y=-.07)
    return m


def palm(D):
    m = Mesh(D)
    P = [(.62 * t ** 2 - .05, 2.8 * t - .1, .06 * np.sin(t * 5), .2 - .09 * t, .2 - .09 * t, lerp(C('7e6040'), C('c4a06c'), (i % 2) * .6 + .2 * t)) for i, t in enumerate(np.linspace(0, 1, 6))]
    m.loft(P, 7, 'a8865a', 'bark', up=(0, 0, 1), caps=(None, .4), vrep=2)
    top = np.array(P[-1][:3]) + [0, .05, 0]
    n = 8 if D == 1 else 12
    for i in range(n):
        a = i / n * 2 * pi + .2
        d, q = np.array([np.sin(a), 0, np.cos(a)]), np.array([np.cos(a), 0, -np.sin(a)])
        lift = .34 if i % 2 else .08
        K = 2 if D == 1 else 4
        pp = lambda t: top + d * 1.7 * t + np.array([0, lift * 2 * t + .25 * np.sin(t * 2.4) - (.95 + lift) * t * t, 0])
        for k in range(K):                           # a drooping frond made from strips of the frond card
            t0, t1 = k / K, (k + 1) / K
            a0, a1 = pp(t0), pp(t1)
            c0, c1 = lerp(C('4a8a3a'), C('b4e060'), t0), lerp(C('4a8a3a'), C('b4e060'), t1)
            w = .42
            nn = norm(np.cross(a1 - a0, q))
            nn = nn if nn[1] > 0 else -nn
            m.f.append((np.array([a0 - q * w, a0 + q * w, a1 + q * w, a1 - q * w]), np.tile(nn, (4, 1)), np.array([(0, 1 - t0), (1, 1 - t0), (1, 1 - t1), (0, 1 - t1)]), np.array([c0, c0, c1, c1]), np.zeros(3), 107))
    for a in (0.3, 2.3, 4.2):
        m.at(top[0] + .16 * np.sin(a), top[1] - .14, .16 * np.cos(a)).ball((.12, .13, .12), 6, 4, ['5e3a20', '8a5c34'])
    return m


def coral(D):
    m = Mesh(D)
    r = np.random.RandomState(4)

    def grow(p, d, rad, L, depth, c):
        q1 = p + d * L * .5 + r.uniform(-.05, .05, 3)
        q2 = p + d * L + np.array([0, .06, 0])
        tip = np.clip(C(c) * .6 + .4, 0, 1)
        m.at().limb([tuple(p) + (rad, C(c) * .8), tuple(q1) + (rad * .85, c), tuple(q2) + (rad * .72, tip if depth == 0 else c)], 5, c, 'spots', up=(.3, .2, 1), caps=(None, .8))
        if depth:
            for sg in (-1, 1):
                nd = norm(d + np.array([sg * r.uniform(.45, .8), .25, r.uniform(-.6, .6)]))
                grow(q2 - d * .04, nd, rad * .7, L * .72, depth - 1, c)
    for x, z, c, a in ((0, 0, 'f0647a', 0), (.4, .25, 'f59a58', .35), (-.35, .2, 'e878b4', -.4)):
        grow(np.array([x, -.12, z]), norm(np.array([a, 1, .1])), .13, .62, 2 if x == 0 else 1, c)
    return m


# --------------------------------------------------------------------------- animals: each body is a single skin along its spine
def beast(D, spine, body, belly, sw, eye, ears=None, extra=None, nose='2a2028', glow=0.0, seg=9, bump=0.0):
    """spine: (y, z, half width, half height[, colour]) from tail root to nose"""
    m = Mesh(D)
    m.loft([(0, p[0], p[1], p[2], p[3]) + tuple(p[4:]) for p in spine], seg, body, sw, belly=belly, caps=(.6, .7), glow=C(body) * glow, vrep=2, bump=bump)
    y, z, w, h = spine[-1][:4]
    if nose:
        m.at(0, y + h * .45, z + min(w, h) * .45).ball((w * .55, h * .4, w * .35), 6, 3, nose)
    ex, ey, ez, er = eye[:4]
    m.at().eye(ex, ey, ez, er, C(body) * .85, eye[4] if len(eye) > 4 else 50)
    if ears:
        x, y, z, L, W_, dx, dy, dz = ears
        d = norm([dx, dy, dz])
        for sg in (-1, 1):
            e = d * [sg, 1, 1]
            p = np.array([x * sg, y, z])
            m.at().loft([tuple(p) + (W_ * .5, .03), tuple(p + e * L * .45) + (W_, .035), tuple(p + e * L) + (W_ * .3, .015)], 6, body, up=(0, .2, -1), belly=lerp(C(belly), C('e89a9a'), .4), caps=(None, .6))
    if extra:
        extra(m)
    return m


def horns(m, pts, c0, c1, seg=6):
    for sg in (-1, 1):
        n = len(pts)
        m.at().limb([(sg * p[0], p[1], p[2], p[3], lerp(C(c0), C(c1), i / (n - 1))) for i, p in enumerate(pts)], seg, c0, 'stripe', caps=(None, .6))


def x_moss(m):
    horns(m, [(.16, 1.2, 1.0, .075), (.4, 1.24, 1.02, .065), (.56, 1.42, 1.1, .045), (.54, 1.64, 1.2, .012)], '8a7454', 'f6ead0')
    m.at().loft([(0, .78, 1.2, .1, .08), (0, .62, 1.18, .075, .06), (0, .48, 1.12, .02, .02)], 6, '4f7038', 'fur')   # beard
    canopy(m, (.05, 1.62, .22), (.4, .22, .42), 6, 5, '3f7a34', 'a8e060', 5, .9)
    canopy(m, (-.08, 1.55, -.4), (.34, .2, .34), 5, 5, '3f7a34', '98d458', 9, .95)
    for x, y, z in ((.28, 1.76, .3), (-.3, 1.68, -.3), (.1, 1.84, .0)):
        m.at(x, y, z).ball(.055, 5, 3, 'ffd8ec')
    m.at().limb([(0, 1.05, -.95, .05), (0, .85, -1.12, .035), (0, .6, -1.14, .03), (0, .48, -1.12, .07), (0, .36, -1.1, .02)], 5, '4f7038', 'fur')


def x_strider(m):
    for i in range(5):                               # feathered crest down the neck
        t = i / 4
        y, z = lerp(2.62, 1.86, t), lerp(.84, .42, t)
        m.at().poly([(0, y - .06, z + .1), (0, y - .1, z - .02), (0, y + .12 - t * .05, z - .26)], ['2f8a80', '2f8a80', '7af0dc'], double=True)
    m.limb([(0, 1.52, -.78, .05), (0, 1.62, -1.0, .035), (0, 1.5, -1.25, .03)], 5, 'c88a4c', 'scale', caps=(None, .4))
    for a in (-.3, 0, .3):
        m.poly([(-.03, 1.5, -1.2), (.03, 1.5, -1.2), (a, 1.28 + abs(a) * .3, -1.55)], ['2f8a80', '2f8a80', '7af0dc'], double=True)
    horns(m, [(.07, 2.6, .9, .03), (.12, 2.78, .84, .025), (.13, 2.95, .88, .008)], '6a4a34', 'c8a078', 4)


def x_wool(m):
    horns(m, [(.15, .8, 1.2, .06), (.25, .62, 1.4, .055), (.27, .56, 1.66, .045), (.2, .72, 1.88, .012)], 'e8dcc0', 'fffaf0')
    for sg in (-1, 1):                               # ragged skirt of wool
        k = 5 if m.D == 1 else 9
        for i in range(k):
            z = lerp(-.85, .7, i / (k - 1))
            w = .62 * np.sqrt(1 - (z / 1.25) ** 2)
            m.at().poly([(sg * w, .95, z - .2), (sg * w, .95, z + .2), (sg * w * .95, .42 + (i % 2) * .1, z)][::sg], ['d4deee', 'd4deee', '98a8c8'], 'fur', double=True)
    m.at(0, 1.62, .62).ball((.3, .2, .3), 7, 3, ['c4d0e6', 'f8fbff'], 'fur')
    m.at().limb([(0, 1.2, -1.15, .06), (0, .95, -1.3, .045), (0, .72, -1.28, .08), (0, .6, -1.26, .03)], 5, 'd0daea', 'fur')


def x_cap(m):
    q = shroom(Mesh(m.D), 0, 0, .95, .5, 'f0689c', 'f0e0f8', .35, .05, 8)
    m.f += [(P + np.array([0, .98, -.1]), N, U, c, g, s) for P, N, U, c, g, s in q.f]
    for x, z, k in ((.26, .2, .34), (-.24, -.42, .4), (.2, -.5, .28)):
        q = shroom(Mesh(m.D), 0, 0, k, k * .5, 'f59ac0', 'f0e0f8', .35, 0, 6)
        m.f += [(P + np.array([x, .97, z]), N, U, c, g, s) for P, N, U, c, g, s in q.f]
    m.at().limb([(0, .85, -.86, .05), (.04, 1.0, -1.02, .035), (0, 1.15, -1.0, .03), (-.03, 1.1, -.9, .015)], 5, '8a5ac0')


def x_hound(m):
    k = 6
    for i in range(k):                               # molten spines
        t = i / (k - 1)
        z = lerp(.5, -.78, t)
        y = 1.18 - .1 * abs(t - .3)
        h = .34 * (1 - .5 * t)
        m.at(0, y, z, rx=-28).shard(0, 0, .085, h, 'ff8a30', (0, 0), 4, 'plain', glow=C('ff6a18') * .6)
    m.at().limb([(0, 1.0, -.85, .075), (0, 1.02, -1.15, .055), (0, 1.2, -1.4, .04, 'a85030'), (0, 1.42, -1.5, .012, 'ffb050')], 6, '66484e', 'lava', caps=(None, .6))
    for sg in (-1, 1):
        m.at().limb([(sg * .055, .99, 1.18, .018), (sg * .06, .9, 1.2, .005)], 4, 'fff4dc', caps=(None, .5))


def x_shell(m):
    dome = [(1.02, -.06, '9a7048'), (1.05, .04, 'c89a60'), (.93, .2, '2f7a6c'), (.66, .42, '3fa088'), (.32, .55, '6acaa4'), (0, .58, '8ae0b8')]
    m.at(0, .52, -.08).lathe([d[:2] for d in dome], 10, [d[2] for d in dome], 'scale', sx=.74, sz=.92)
    for i, (z, h) in enumerate(((.42, .42), (.1, .55), (-.24, .54), (-.56, .38))):
        m.at(0, .5 + h * .98, z - .08, rx=-(z) * 40).lathe([(.13, -.03), (.05, .07), (0, .09)], 6, ['3fa088', 'b8f0c8', 'e8ffe0'], sx=.7)
    m.at().limb([(0, .4, -.92, .07), (0, .34, -1.12, .02)], 5, '6ab89a', 'scale', caps=(None, .5))


def leg(col, foot, pts, sw='fur', paw=(.1, .07, .15), toes=True):
    """pts: (y, z, r) from hip to ankle, bending like a real leg"""
    def f(D):
        m = Mesh(D)
        n = len(pts)
        m.limb([(0, p[0], p[1], p[2], lerp(C(col), C(col) * .8, i / n)) for i, p in enumerate(pts)], 7, col, sw, up=(0, 0, 1), caps=(.5, .2))
        y, z, r = pts[-1]
        m.loft([(0, y - .01, z - paw[2] * .5, paw[0] * .8, paw[1] * .8), (0, y - .015, z + paw[2] * .3, paw[0], paw[1]), (0, y - .035, z + paw[2], paw[0] * .8, paw[1] * .55)], 7, foot, n=2.6, caps=(.4, .5))
        if toes and D > 1:
            for sg in (-1, 0, 1):
                m.at(sg * paw[0] * .55, y - paw[1] * .55, z + paw[2] * 1.12).ball((paw[0] * .28, paw[1] * .36, paw[0] * .3), 4, 2, C(foot) * .6)
        return m
    return f


def pibbit(D):
    m = Mesh(D)
    p, w = 'f2a0b8', 'fff2f4'
    m.loft([(0, .3, -.4, .1, .1), (0, .34, -.28, .28, .27), (0, .38, -.02, .3, .31), (0, .52, .2, .22, .24), (0, .72, .3, .2, .19), (0, .72, .47, .15, .135), (0, .67, .59, .075, .065)], 9, p, 'fur', belly=w, caps=(.7, .7))
    m.at(0, .69, .635).ball((.03, .022, .02), 5, 2, 'd8506a')
    m.at().eye(.135, .75, .46, .052, C(p) * .85, 58)
    for sg in (-1, 1):
        m.at().loft([(sg * .07, .86, .28, .04, .025), (sg * .12, 1.06, .2, .068, .03), (sg * .17, 1.28, .08, .06, .026), (sg * .2, 1.42, -.04, .02, .012)], 7, p, up=(0, .2, -1), belly='ffd0dc', caps=(None, .6))
        m.loft([(sg * .24, .26, -.22, .1, .17), (sg * .25, .24, -.05, .11, .18), (sg * .24, .16, .1, .08, .1)], 7, p, 'fur')          # haunch
        m.loft([(sg * .22, .05, -.14, .05, .04), (sg * .22, .05, .1, .06, .045), (sg * .22, .045, .24, .045, .035)], 6, w)
        m.limb([(sg * .13, .36, .22, .07), (sg * .13, .2, .3, .05), (sg * .13, .08, .34, .045)], 6, p, 'fur', caps=(None, .5))
    m.at(0, .4, -.46).ball((.11, .1, .1), 7, 4, ['f0d8e0', 'ffffff'], 'fur')
    return m


def chillip(D):
    m = Mesh(D)
    b, w = '33508e', 'f8fbff'
    z = (0, 0, 1)
    m.loft([(0, .08, -.02, .2, .19), (0, .22, 0, .3, .29), (0, .45, 0, .32, .3), (0, .66, .0, .25, .23), (0, .82, .02, .2, .19), (0, .98, .03, .2, .2), (0, 1.1, .02, .13, .13)], 10, b, up=z, caps=(.4, .8))
    m.at(0, .42, .055).patch((.31, .43, .28), -58, 58, -62, 68, 4, 5, w, lift=.05, round_=2.1)
    m.at(0, .97, .05).patch((.2, .17, .19), -56, 56, -34, 34, 3, 2, w, lift=.05, round_=2.0)
    m.at(0, .97, .03).eye(.095, .025, .165, .038, C(b) * .9, 26)
    m.at().loft([(0, .93, .2, .06, .045), (0, .915, .29, .045, .03), (0, .895, .36, .015, .012)], 6, 'ffb03a', belly='e07a28')
    m.loft([(0, 1.12, .02, .03, .03), (0, 1.24, -.05, .035, .02), (0, 1.27, -.14, .01, .01)], 5, 'ffc04a')
    for sg in (-1, 1):
        m.loft([(sg * .24, .68, 0, .05, .08), (sg * .36, .5, 0, .035, .1), (sg * .41, .3, .02, .02, .07), (sg * .4, .18, .03, .01, .03)], 7, b, up=z, caps=(.4, .5))
        m.loft([(sg * .12, .035, -.02, .07, .035), (sg * .13, .035, .16, .095, .03), (sg * .13, .025, .26, .07, .018)], 6, 'ffa83a', n=2.6)
    m.poly([(-.1, .16, -.18), (.1, .16, -.18), (0, .04, -.38)], b, double=True)
    return m


def sporeling(D):
    m = Mesh(D)
    s = 'f2e2cc'
    z = (0, 0, 1)
    m.loft([(0, .12, 0, .22, .21), (0, .3, .01, .31, .29), (0, .52, .01, .3, .28), (0, .74, 0, .22, .21)], 10, s, up=z, caps=(.5, None))
    c = C('ea5080')
    m.at(0, .72, -.03, rx=-7).lathe([(.56, -.04), (.2, .06)], 9, [c * .5, 'e0c0c0'], 'stripe')
    n = m.seg(9)
    m.f[-n:] = [(P[::-1], np.tile([0, -1., 0], (len(P), 1)), U[::-1], cc[::-1], g, q) for P, N, U, cc, g, q in m.f[-n:]]
    m.lathe([(.56, -.04), (.59, .03), (.5, .2), (.28, .35), (0, .4)], 9, [c * .6, c * .85, c, np.clip(c * 1.08, 0, 1), np.clip(c * 1.1 + .05, 0, 1)], 'spots')
    m.at(0, .52, .02).eye(.12, 0, .255, .05, C(s) * .85, 22)
    m.at(0, .435, .3).ball((.035, .02, .015), 5, 2, 'a05a5a')
    for sg in (-1, 1):
        m.at(sg * .185, .44, .235).ball((.04, .025, .02), 5, 2, 'f8a098')
        m.at().limb([(sg * .27, .44, .04, .06), (sg * .4, .34, .12, .055), (sg * .45, .29, .2, .04)], 6, s, caps=(None, .8))
        m.loft([(sg * .13, .07, -.06, .08, .06), (sg * .14, .07, .14, .095, .06)], 6, C(s) * .8)
    return m


def crab(D, body, belly, sw, acc, glow=0.0, spikes=False):
    m = Mesh(D)
    c = C(body)
    m.loft([(0, .4, -.36, .28, .1, c * .8), (0, .47, -.22, .52, .19, body), (0, .5, .02, .62, .235, body), (0, .47, .24, .54, .185, body), (0, .42, .37, .34, .1, c * .85)], 10, body, sw, belly=belly, n=2.3, caps=(.3, .3), glow=C(acc) * glow, vrep=2)
    for i, (x, z, h) in enumerate(((0, -.12, .16), (.28, .0, .12), (-.28, .0, .12), (.16, -.24, .1), (-.16, -.24, .1), (.44, .14, .09), (-.44, .14, .09))):
        m.at(x, .69 - x * x * .5 - z * z * .4, z, rz=-x * 50).shard(0, 0, .055 if not spikes else .075, h * (1.8 if spikes else .8), acc, (0, 0), 4, 'plain', glow=C(acc) * glow * 3, y=-.03)
    for sg in (-1, 1):
        m.at().limb([(sg * .15, .52, .33, .035), (sg * .17, .72, .38, .028), (sg * .18, .8, .4, .03)], 5, body, caps=(None, None))
        m.at(sg * .18, .84, .41).ball(.066, 7, 4, 'fff6ea').at(sg * .185, .845, .452).ball((.036, .044, .03), 6, 3, '181018').at(sg * .175, .866, .478).ball(.012, 3, 2, 'ffffff', glow=.7)
        m.at(sg * .18, .87, .4, rx=-12).ball((.076, .05, .07), 6, 2, c * .8, bot=0.0)
        # jointed claw arm with two real pincers
        m.at().limb([(sg * .42, .42, .26, .085), (sg * .72, .4, .36, .075), (sg * .84, .46, .55, .08)], 6, body, sw, caps=(None, .4))
        m.loft([(sg * .84, .48, .56, .085, .1, body), (sg * .8, .52, .72, .13, .19, acc), (sg * .74, .55, .9, .105, .15, acc)], 8, body, sw, caps=(.5, .3))
        m.loft([(sg * .75, .64, .9, .06, .07, acc), (sg * .68, .7, 1.08, .045, .05, 'fff0dc'), (sg * .6, .66, 1.24, .012, .015, 'fffaf0')], 6, acc, caps=(None, .5))
        m.loft([(sg * .73, .46, .9, .055, .055, acc), (sg * .66, .45, 1.06, .035, .035, 'fff0dc'), (sg * .6, .53, 1.2, .01, .012, 'fffaf0')], 6, acc, caps=(None, .5))
    for x in (-.07, .07):
        m.at().limb([(x, .36, .4, .03), (x * .7, .3, .46, .015)], 4, belly)
    return m


def crableg(col):
    def f(D):
        m = Mesh(D)
        c = C(col)
        m.limb([(-.05, 0, 0, .06), (.16, .13, 0, .055), (.32, .12, 0, .045)], 5, col, caps=(None, .3)).limb([(.32, .12, 0, .045), (.44, -.12, 0, .038), (.5, -.42, 0, .01, c * .5)], 5, col, caps=(.4, .5))
        return m
    return f


def flyer(D, body, belly, sw, acc, w=.3, h=.17, L=.75, glow=0.0, head=None, tail=.8, extra=None):
    """flattened body that flows into the wing roots"""
    m = Mesh(D)
    m.loft([(0, .02, -L - .12, .05, .04), (0, .03, -L * .62, w * .55, h * .7), (0, .03, -.1, w * .95, h), (0, .03, L * .3, w, h), (0, .02, L * .66, w * .74, h * .82), (0, -.01, L * .92, w * .42, h * .5)], 9, body, sw, belly=belly, glow=C(body) * glow, caps=(None, .7), vrep=2)
    m.at().eye(w * .66, .06, L * .64, .045, C(body) * .85, 62)
    if tail:
        m.at().limb([(0, .02, -L - .05, .05), (0, .05, -L - tail * .5, .028), (0, .0, -L - tail, .012)], 5, body, caps=(None, .5))
        for sg in (-1, 1):
            z = -L - tail
            m.at().poly([(0, 0, z + .25), (sg * .24, .05, z - .1), (0, 0, z - .02)][::sg], [body, acc, acc], double=True, glow=C(acc) * glow)
    if head == 'fins':
        for sg in (-1, 1):
            m.at().loft([(sg * w * .4, -.02, L * .85, .05, .03), (sg * w * .52, -.05, L * 1.12, .045, .02), (sg * w * .36, -.04, L * 1.3, .015, .01)], 5, acc, up=(1, 0, 0), caps=(None, .5))
    if head == 'beak':
        m.at().loft([(0, .0, L * .9, .075, .06), (0, -.02, L * 1.2, .045, .035), (0, -.06, L * 1.45, .012, .01)], 6, acc, caps=(None, .5))
    if extra:
        extra(m)
    return m


def x_feelers(c, glow=.7):
    def f(m):
        for sg in (-1, 1):
            m.at().limb([(sg * .07, .1, .5, .018), (sg * .2, .32, .66, .013), (sg * .34, .42, .86, .012)], 4, C(c) * .7, caps=(None, None)).at(sg * .345, .425, .87).ball(.045, 5, 3, c, glow=C(c) * glow)
        m.at(0, .06, .32).ball((.2, .16, .2), 7, 3, ['e8d8f8', 'ffffff'], 'fur')
    return f


def x_lamp(m):
    x_feelers('9affd8')(m)
    m.at(0, -.03, -.5).ball((.19, .18, .3), 8, 5, ['d8fff0', '6af0c0'], 'stripe', glow=C('40d8a8') * .8)


def wing(c0, c1, sw='plain', span=1.4, root=(.5, -.55), shape=(), glow=0.0, thick=.05, vein=None):
    """shape: outline (t along the span, leading z, trailing z, height); a real closed surface with an edge colour"""
    def f(D):
        m = Mesh(D)
        Q = [(0, root[0], root[1], 0)] + list(shape)
        if D > 1:
            q = [Q[0]]
            for i in range(len(Q) - 1):
                a, b, c, d = (np.array(Q[max(0, min(len(Q) - 1, k))], float) for k in (i - 1, i, i + 1, i + 2))
                q += [tuple((-a + 9 * b + 9 * c - d) / 16), Q[i + 1]]
            Q = q
        n = 3 if D == 1 else 5
        G = []
        for t, zl, zt, y in Q:
            row = []
            for j in range(n):
                u = j / (n - 1)
                row.append((np.array([t * span, y + thick * np.sin(u * pi * .9 + .15) * (1 - t * .8) * 2, lerp(zl, zt, u)]), t, u))
            G.append(row)
        ca, cb = C(c0), C(c1)
        cc = lambda t, u: lerp(ca, cb, np.clip(t * .75 + (abs(u - .35) ** 1.5) * .7, 0, 1))
        for i in range(len(G) - 1):
            for j in range(n - 1):
                q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
                P = [z[0] for z in q]
                k = np.array([cc(z[1], z[2]) for z in q])
                nn = norm(np.cross(P[2] - P[0], P[3] - P[1]))
                nn = nn if nn[1] > 0 else -nn
                U = [(z[1], z[2]) for z in q]
                if np.linalg.norm(P[1] - P[2]) < .02:
                    P, k, U = [P[0], P[1], P[3]], k[[0, 1, 3]], [U[0], U[1], U[3]]
                m.face(P, [nn] * len(P), U, k, sw, C(c1) * glow)
                m.face(P[::-1], [-nn] * len(P), U[::-1], np.clip(k[::-1] * .75 + .15, 0, 1), sw, C(c1) * glow)
        # leading-edge arm
        m.limb([(z[0] * span, z[3] + thick * .3, z[1], .045 * (1 - z[0] * .75)) for z in Q], 5, ca * .85, caps=(None, .5), up=(0, 1, .01))
        return m
    return f


RAY = [(.3, .5, -.45, .03), (.65, .12, -.38, .02), (1.0, -.42, -.46, -.06)]
BIRD = [(.25, .34, -.24, .06), (.55, .3, -.3, .06), (.8, .04, -.42, .0), (1.0, -.3, -.56, -.06)]
MOTH = [(.3, .55, -.5, .03), (.7, .62, -.62, .02), (.95, .4, -.42, .0), (1.0, .12, -.1, .0)]
BAT = [(.35, .5, -.34, .05), (.68, .34, -.52, .03), (.85, .1, -.3, .0), (1.0, -.22, -.52, -.05)]


# --------------------------------------------------------------------------- ruins, pickups, landmarks
def temple(D):
    m = Mesh(D)
    s1, s2, s3 = 'b4adc2', '867f9c', 'd6d0e4'
    for r, y0, y1 in ((3.9, -1.2, .22), (3.3, .22, .44)):
        m.at(0, 0, 0, ry=15).lathe([(r, y0), (r, y1 - .07), (r - .07, y1)], 12, [s2, s1, s3], 'stone', flat=True, urep=3)
        m.at(0, y1, 0, ry=15).lathe([(r - .07, 0), (r * .45, 0), (0, .001)], 12, [s1, s1, s2], 'stone', flat=True, urep=2)
    for i in range(6):
        a = i / 6 * 2 * pi + pi / 6
        x, z = np.sin(a) * 2.7, np.cos(a) * 2.7
        h = (2.9, 2.9, 1.35, 2.9, 2.9, 2.05)[i]
        m.at(x, .44, z, ry=np.degrees(a)).box((0, .1, 0), (.86, .2, .86), s2, 'stone', skip='d').box((0, .26, 0), (.72, .14, .72), s1, 'stone', skip='d')
        broken = h < 2.5
        m.lathe([(.31, .33), (.27, .5), (.25, h * .6), (.235, h - (.12 if broken else 0))] + ([(0, h + .1)] if broken else []), 9, [s1, s3, s3, s1, s2], 'stripe')
        if not broken:
            m.lathe([(.24, h - .08), (.36, h + .06), (.36, h + .1)], 9, [s1, s3, s3]).box((0, h + .19, 0), (.8, .2, .8), s1, 'glyph')
    for a in (pi / 3, 4 * pi / 3):                    # lintels
        p = np.array([np.sin(a), 0, np.cos(a)]) * 2.34
        m.at(p[0], 3.92, p[2], ry=np.degrees(a)).box((0, 0, 0), (3.5, .42, .72), s3, 'glyph').box((0, .28, 0), (3.7, .14, .9), s1, 'stone')
    r = np.random.RandomState(2)
    for x, z, s in ((1.6, 1.9, .3), (-.6, -2.4, .36), (-2.5, .4, .24)):    # fallen blocks
        m.at(x, .5, z, ry=x * 50, rx=9).hull(np.sign(q := r.uniform(-1, 1, (12, 3))) * np.abs(q) ** .3 * s * [1.3, .8, 1], s1, 'stone')
    m.at(0, .44).lathe([(.82, 0), (.8, .1), (.55, .2), (.5, .46), (.66, .56), (.66, .64)], 10, [s2, s1, s3, s1, s3, s3], 'stone').at(0, 1.08).lathe([(.66, 0), (.5, 0), (0, .01)], 10, ['d6d0e4', '7ae8ff', 'c8f8ff'], glow=C('3aa8d8') * .7)
    return m


def pylon(D):
    m = Mesh(D)
    s1, s2, s3 = 'a8a0be', '6a6484', 'd6d0e6'
    m.at(0, -.4).lathe([(1.35, 0), (1.25, .5), (1.18, .56)], 6, [s2, s1, s3], 'stone', flat=True).at(0, .16).lathe([(1.18, 0), (0, .001)], 6, s1, 'stone', flat=True)
    m.at(0, .16).lathe([(.8, 0), (.76, .16), (.7, .2)], 6, [s2, s1, s3], 'stone', flat=True).lathe([(.7, .2), (0, .201)], 6, s1, flat=True)
    m.at(0, .3).box((0, 1.05, 0), (.8, 2.1, .8), 'dcd4f0', 'glyph', top=.62, skip='d').box((0, 2.14, 0), (.62, .12, .62), s3)
    for i in range(4):                               # claws that cradle the orb
        a = i / 4 * 2 * pi + pi / 4
        d = np.array([np.sin(a), 0, np.cos(a)])
        m.at().limb([tuple(d * .26 + [0, 2.45, 0]) + (.09, s2), tuple(d * .5 + [0, 2.75, 0]) + (.075, s1), tuple(d * .54 + [0, 3.1, 0]) + (.055, s1), tuple(d * .4 + [0, 3.42, 0]) + (.015, s3)], 5, s1, caps=(None, .5))
    return m


def orb(c, g):
    def f(D):
        m = Mesh(D)
        c0 = C(c)
        m.ball(.26, 9, 6, [c0 * .8, np.clip(c0 * 1.1 + .1, 0, 1)], glow=c0 * g)
        return m
    return f


def ring(D):
    m = Mesh(D)
    n = m.seg(12)
    for i in range(n):
        a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi
        q = lambda t, r, y: (np.sin(t) * r, y, np.cos(t) * r)
        m.poly([q(a, .5, .05), q(b, .5, .05), q(b, .62, 0), q(a, .62, 0)][::-1], 'ffe28a', double=True, glow=.35)
    return m


def gem(c, r=.24, h=.44, glow=.35, seg=6):
    def f(D):
        m = Mesh(D)
        c0 = C(c)
        hi = np.minimum(c0 * .6 + .45, 1)
        m.at(0, .02).lathe([(0, 0), (r, h * .5), (r * .82, h * .82), (0, h * 1.35)], seg, [c0 * .55, c0 * .9, c0, hi], 'crystal', flat=True, glow=c0 * glow * .8)
        if D > 1:
            for i in range(3):
                a = i * 2.1
                m.at(np.sin(a) * r * .95, h * .16, np.cos(a) * r * .95, rx=np.cos(a) * 24, rz=-np.sin(a) * 24).lathe([(0, 0), (r * .3, h * .22), (0, h * .55)], 5, [c0 * .6, c0, hi], 'crystal', flat=True, glow=c0 * glow * .8)
        return m
    return f


def big_shard(D):
    m = Mesh(D)
    g = C('ffb840') * .5
    m.at(0, .1).lathe([(0, 0), (.3, .42), (.34, .78), (.2, 1.3), (0, 1.75)], 6, ['e08a20', 'ffc048', 'ffe070', 'fff0a0', 'ffffff'], 'crystal', flat=True, glow=g)
    for i in range(4):
        a = i * 1.571
        m.at(np.sin(a) * .5, .42 + (i % 2) * .34, np.cos(a) * .5, rz=-np.sin(a) * 18, rx=np.cos(a) * 18).lathe([(0, 0), (.09, .16), (0, .44)], 4, ['ffb040', 'ffe070', 'ffffff'], 'crystal', flat=True, glow=g)
    return m


def gate(D):
    m = Mesh(D)
    n = 18 if D == 1 else 36
    q = lambda t, r, z: np.array([np.sin(t) * r, np.cos(t) * r, z])
    for i in range(n):
        a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi
        e = i % 3 == 0 if D == 1 else i % 6 < 2
        for r0, r1, z0, z1, c, sw in ((5.35, 6.2, .62, .62, 'eee8fc', 'glyph'), (6.2, 6.45, .62, .4, 'e0daf0', 'stone'), (6.45, 6.45, .4, -.4, '8a84a8', 'stone'), (6.45, 6.2, -.4, -.62, 'e0daf0', 'stone'),
                                      (6.2, 5.35, -.62, -.62, 'eee8fc', 'glyph'), (5.35, 5.1, -.62, -.3, '8a84a8', 'stone'), (5.1, 5.1, -.3, .3, '7ae8ff', 'plain'), (5.1, 5.35, .3, .62, '8a84a8', 'stone')):
            m.poly([q(a, r0, z0), q(b, r0, z0), q(b, r1, z1), q(a, r1, z1)][::-1], C(c) * (1 if not e or sw == 'plain' else .8), sw, glow=C('3aa8d8') * .8 if sw == 'plain' else 0)
    for i in range(6):                               # six sockets, one per shard
        a = i / 6 * 2 * pi
        m.at(np.sin(a) * 6.6, np.cos(a) * 6.6, 0, rz=-np.degrees(a)).loft([(0, -.62, 0, .75, .95, '8a84a8'), (0, .1, 0, .7, .85, 'c4bcd8'), (0, .55, 0, .42, .5, 'e0daf0')], 8, 'c4bcd8', 'stone', n=4, up=(0, 0, 1), caps=(None, .2))
        for sg in (-1, 1):
            m.at(np.sin(a) * 6.55, np.cos(a) * 6.55, sg * .88, rz=-np.degrees(a)).ball((.3, .42, .16), 6, 4, 'ffe070', 'crystal', glow=C('ffb840') * .5)
    return m


def big_tree(D):
    m = Mesh(D)
    z = (0, 0, 1)
    b = '80603f'
    m.limb([(0, -.5, 0, 1.35, '54402c'), (.05, .3, 0, .85, '6a4e36'), (.16, 1.4, .05, .6, b), (-.05, 2.6, .08, .52, b), (.0, 3.6, 0, .56, b), (0, 4.4, 0, .4, b)], 10, b, 'bark', up=z, caps=(None, .3), bump=.07, vrep=3)
    for i in range(6):                               # buttress roots
        a = i * 1.047 + .3
        d = np.array([np.sin(a), 0, np.cos(a)])
        m.at().limb([tuple(d * .4 + [0, .95, 0]) + (.3,), tuple(d * 1.0 + [0, .3, 0]) + (.26,), tuple(d * 1.75 + [.1, .0, 0]) + (.17,), tuple(d * 2.5 + [.1, -.3, .1]) + (.08,)], 6, '62482f', 'bark', caps=(None, .4))
    B = [((1.9, 4.6, .6), 1.15), ((-1.7, 4.7, .9), 1.2), ((.3, 4.5, -1.9), 1.15), ((-.9, 4.3, -1.3), .9), ((.9, 4.2, 1.7), .95)]
    for (x, y, zz), r in B:
        m.at().limb([(x * .1, 2.9, zz * .1, .26), (x * .5, 3.5, zz * .5, .18), (x * .85, 4.1, zz * .85, .11)], 6, b, 'bark', caps=(None, None))
        canopy(m, (x, y, zz), (r, r * .7, r), 9, 5, '386e34', '94cc54', int(abs(x) * 10), .62)
    canopy(m, (0, 5.7, 0), (1.9, 1.25, 1.9), 18, 5, '3c7638', 'b0e464', 2, .5)
    for i in range(7):                               # hanging lamps
        a = i * .9
        x, zz, y = np.sin(a) * 1.9, np.cos(a) * 1.9, 3.35 + (i % 3) * .22
        m.at().limb([(x, y + .75, zz, .014), (x, y + .12, zz, .014)], 3, '4a6a34', caps=(None, None)).at(x, y, zz).ball((.13, .17, .13), 7, 4, ['ffe890', 'ffb84a'], glow=C('ffc850') * .7)
    return m


def big_skull(D):
    m = Mesh(D)
    b, b2, dk = 'efe4cc', 'b09a74', '241a1e'
    m.loft([(0, 1.5, -2.0, .75, .7), (0, 1.75, -1.4, 1.35, 1.2), (0, 1.9, -.4, 1.6, 1.4), (0, 1.8, .7, 1.45, 1.2), (0, 1.45, 1.6, 1.0, .85), (0, 1.15, 2.6, .8, .62), (0, .95, 3.4, .6, .42)], 11, b, 'stone', belly=b2, n=2.3, caps=(.4, .4), bump=.03, vrep=2)
    m.loft([(0, .35, -.6, 1.05, .22), (0, .12, .8, .95, .25), (0, .05, 2.2, .7, .22), (0, .12, 3.2, .42, .16)], 9, b2, 'stone', n=2.6)          # jaw
    for sg in (-1, 1):
        m.at(sg * 1.02, 2.0, 1.02, ry=sg * 42, rx=-8).ball((.46, .5, .3), 9, 5, dk)
        m.at(sg * 1.0, 2.46, 1.05, ry=sg * 42, rx=18).ball((.66, .22, .4), 8, 3, b, 'stone')                                                   # brow
        m.at(sg * .24, 1.38, 3.35, ry=sg * 20, rx=-30).ball((.13, .22, .14), 7, 4, dk)
        m.at().limb([(sg * 1.2, 2.5, -.5, .5, b2), (sg * 2.3, 2.9, -.9, .42, b), (sg * 3.2, 3.6, -.6, .3, b), (sg * 3.45, 4.6, .1, .18, b), (sg * 3.1, 5.4, .7, .03, 'fff8e8')], 8, b, 'stripe', caps=(None, .6), vrep=4)
        for i in range(6):
            t = i / 5
            m.at().limb([(sg * lerp(.86, .44, t), .78, lerp(1.7, 3.4, t), .12), (sg * lerp(.88, .44, t), .34 - (i == 4) * .25, lerp(1.72, 3.5, t), .03)], 5, 'fff4e0', caps=(None, .6))
    return m


def ice_wreck(D):
    m = Mesh(D)
    q = ship(D)
    R = rot(-32, 30, 18) * 1.5
    m.f += [(P @ R.T + np.array([0, .6, 0]), norm(N @ R.T), U, lerp(c, C('8ab8d8'), .4), g * 0, s) for P, N, U, c, g, s in q.f]
    for x, z, r, h, a, b in ((-1.6, .8, .62, 3.6, 8, 14), (1.7, .3, .52, 3.0, 5, -18), (.4, -2.0, .7, 4.2, -12, 0), (-.8, 2.2, .42, 2.0, 20, 6), (1.6, 2.1, .4, 1.8, 16, -14), (-2.3, -.6, .35, 1.7, -6, 26), (2.5, -.9, .32, 1.5, -10, -24)):
        m.at().shard(x, z, r, h, 'a4dafa', (a, b), 6, glow=C('2a5a80') * .35, y=-.3)
    m.at(0, -.35, 0).lathe([(3.4, 0), (2.7, .42), (1.4, .75), (0, .85)], 10, ['c4dcf0', 'e8f4ff', 'ffffff', 'ffffff'])
    return m


def big_mush(D):
    m = Mesh(D)
    st = 'e6d6f2'
    shroom(m, 0, 0, 6.4, 3.0, '34c8c4', st, .45, .25, 12)
    m.at(.12, 2.5, 0).lathe([(1.25, -.32), (.95, -.02), (.5, .14)], 12, ['b088cc', 'e8d0f8', 'e8d0f8'], 'stripe').lathe([(.5, -.1), (1.25, -.32)], 12, 'a888c4', 'stripe')
    for i in range(9):
        a = i * .698
        x, z, y = np.sin(a) * 2.35 + .25, np.cos(a) * 2.35, 3.2 - (i % 3) * .4
        m.at().limb([(x, 4.55, z, .02), (x * 1.02, y + .1, z * 1.02, .016)], 3, '8adcd0', caps=(None, None)).at(x * 1.02, y, z * 1.02).ball((.11, .16, .11), 6, 4, ['e0fff8', '6af0dc'], glow=C('50e8d0') * .7)
    for x, z, h, r, c in ((1.5, 1.0, 1.7, .8, 'e060a0'), (-1.5, .6, 1.2, .6, '9a6ae0'), (-.3, 1.8, .8, .42, 'e060a0'), (.9, -1.5, 1.3, .62, '34c8c4')):
        shroom(m, x, z, h, r, c, st, .4, .1, 8)
    return m


def colossus(D):
    m = Mesh(D)
    s1, s2, s3 = '857680', '55474f', 'a89aa2'
    z = (0, 0, 1)
    m.at(0, 0, 0, rx=-5).loft([(0, -.6, -.2, 2.2, 1.55, s2), (0, .3, -.15, 2.05, 1.5, s1), (0, 1.2, -.1, 1.95, 1.45, s1), (0, 2.3, -.1, 1.85, 1.4, s1), (0, 3.2, -.15, 1.65, 1.28, s1), (0, 3.9, -.2, 1.25, 1.0, s3)], 10, s1, 'stone', up=z, n=3.4, caps=(None, .15), vrep=3)
    m.loft([(-1.6, 2.72, 1.05, .32, .26), (0, 2.6, 1.38, .36, .3), (1.6, 2.72, 1.05, .32, .26)], 7, s1, 'stone', n=3)                              # heavy brow
    m.loft([(0, 2.55, 1.35, .26, .2), (0, 2.0, 1.55, .3, .28), (0, 1.55, 1.6, .42, .3)], 7, s3, 'stone', n=3, up=z, caps=(None, .3))                 # nose
    m.loft([(-.85, .98, 1.32, .2, .13), (0, .92, 1.5, .24, .15), (.85, .98, 1.32, .2, .13)], 7, s2, 'stone', n=3)
    m.box((0, 1.1, 1.36), (1.3, .1, .3), 'ff8a30', glow=C('ff6010') * .8)
    for sg in (-1, 1):
        m.at(sg * .82, 2.2, 1.22, rx=-5).ball((.42, .24, .16), 8, 4, 'ffb648', glow=C('ff8020') * .85)
        m.at(0, 0, 0, rx=-5).loft([(sg * 1.95, .9, -.2, .32, .5), (sg * 2.05, 1.9, -.2, .36, .62), (sg * 1.95, 2.9, -.2, .28, .45)], 8, s2, 'glyph', n=3.6, up=z)
        m.at().loft([(sg * 2.7, .1, .2, .62, .55), (sg * 2.8, .45, 1.2, .66, .62), (sg * 2.7, .3, 2.3, .6, .5)], 8, s1, 'stone', n=3.4)                 # hands on the ground
        for i in range(4):
            x = sg * 2.7 + (i - 1.5) * .3
            m.limb([(x, .35, 2.3, .16), (x, .28, 2.75, .15), (x, .02, 3.0, .12)], 6, s3, 'stone')
    m.at(0, 3.75, -.55, rx=-5).lathe([(1.15, 0), (.95, .3), (.72, .32), (.6, .14)], 9, [s2, s1, 'ff9a40', 'ffd060'], 'lava').at(0, 3.9, -.55).lathe([(.62, 0), (0, .02)], 8, 'ffc050', glow=.8)
    return m


def big_shell(D):
    """logarithmic spiral: every whorl rests on the last"""
    m = Mesh(D)
    n, st = (23, .62) if D == 1 else (29, .5)
    pts = []
    for i in range(n):
        a = i * st
        k = np.exp(-a * .148)
        c = C('fbdcc4') if i % 2 else C('e8788e')
        pts.append((2.1 * k * np.cos(a - .5) - .3, 2.75 + 2.1 * k * np.sin(a - .5), .35 * (1 - k), .93 * k, 1.0 * k, c))
    pts = pts[::-1]
    p, d = np.array(pts[-1][:3]), norm(np.array(pts[-1][:3]) - np.array(pts[-2][:3]))
    pts += [tuple(p + d * .5) + (1.08, 1.16, 'fff0e4'), tuple(p + d * .85) + (1.42, 1.5, 'fffaf4')]
    m.loft(pts, 10, 'fbdcc4', 'stripe', up=(0, 0, 1), caps=(.5, None), vrep=4)
    e = p + d * .85
    m.loft([tuple(e) + (1.42, 1.5, 'ffd0d4'), tuple(e - d * .5) + (.95, 1.02, 'e0688c'), tuple(e - d * 1.1) + (.7, .75, '5a2348')], 10, 'e0688c', up=(0, 0, -1), caps=(None, .1), flip=True)
    m.at(0, -.35).lathe([(3.0, 0), (2.4, .45), (1.3, .75), (0, .85)], 10, ['e8d4a0', 'f4e4b8', 'f8ecc8', 'f8ecc8'])
    for x, z, s in ((2.2, 1.2, .3), (-1.9, 1.5, .36), (-1.2, -1.9, .3)):
        m.at(x, .12, z, ry=x * 60, rx=-30).lathe([(s, 0), (s * .8, s * .3), (0, s * .5)], 8, ['ff9aa8', 'ffd8c8', 'ffffff'], 'stripe')
    return m


# kind, body, limb, wing, (hip x, hip y, hip z), radius, speed
QUAD, HOP, FLY, CRAB = range(4)


def P(fn, *a, **k):
    return lambda D: fn(D, *a, **k)


FAUNA = [
    [('mossback', QUAD, P(beast, [(.98, -.98, .14, .15), (1.0, -.72, .4, .38), (.98, -.25, .5, .46), (1.08, .22, .53, .54), (1.1, .56, .42, .47), (1.0, .84, .28, .33), (.95, 1.06, .235, .26), (.84, 1.3, .17, .17), (.79, 1.43, .13, .125)], '5f8a44', 'c4b88a', 'fur', (.175, 1.03, 1.16, .05), (.2, 1.1, .96, .2, .07, 1, -.1, -.2), x_moss),
      leg('587f40', '40382c', [(.1, 0, .17), (-.12, .03, .19), (-.36, -.03, .115), (-.56, .02, .1), (-.7, 0, .1)], 'fur', (.12, .08, .13), False), None, (.27, .78, .5), .95, 1.1),
     ('pibbit', HOP, pibbit, None, None, (0, 0, 0), .5, 3.0),
     ('skyray', FLY, P(flyer, '3f78cc', 'e8f2ff', 'spots', '8ac8ff', .36, .16, .85, head='fins', tail=.95), None, wing('3f78cc', '9adcff', span=1.55, root=(.62, -.66), shape=RAY), (.2, .03, 0), .95, 3.4)],
    [('dunestrider', QUAD, P(beast, [(1.5, -.78, .08, .08), (1.5, -.6, .2, .22), (1.46, -.2, .26, .29), (1.52, .18, .27, .33), (1.66, .44, .19, .25), (1.98, .62, .115, .145), (2.28, .76, .105, .125), (2.48, .88, .135, .145), (2.45, 1.08, .1, .1), (2.4, 1.24, .065, .062)], 'cf9358', 'f2dab0', 'scale', (.108, 2.52, .96, .042, 60), (.1, 2.58, .84, .2, .05, .8, .5, -.4), x_strider),
      leg('c28a52', '5e4430', [(.12, 0, .13), (-.15, .06, .14), (-.5, -.05, .07), (-.62, -.06, .06), (-1.0, .03, .045), (-1.27, .02, .05)], 'scale', (.075, .06, .11), False), None, (.15, 1.36, .4), .8, 2.0),
     ('scuttler', CRAB, P(crab, 'c05838', 'f0b888', 'scale', 'f4b860'), crableg('a84c2e'), None, (.44, .42, .22), .75, 2.4),
     ('sandwing', FLY, P(flyer, 'b8703a', 'ffe0a8', 'stripe', 'ffb84a', .2, .16, .62, tail=0, extra=x_feelers('ffb84a', .3)), None, wing('d08a48', 'ffe8b0', 'stripe', 1.3, (.38, -.4), MOTH), (.13, .05, .05), .85, 3.0)],
    [('woolback', QUAD, P(beast, [(1.12, -1.18, .2, .22), (1.12, -.9, .52, .5), (1.12, -.35, .66, .6), (1.22, .2, .64, .64), (1.3, .58, .46, .54), (1.22, .9, .35, .42), (1.05, 1.14, .24, .28), (.78, 1.34, .14, .14), (.46, 1.44, .1, .1), (.24, 1.46, .085, .08)], 'dfe6f2', 'a4b2d0', 'fur', (.28, 1.3, 1.08, .05, 62), (.36, 1.34, .84, .3, .15, 1, .0, -.3), x_wool, None, bump=.05),
      leg('c4d0e4', '6a7694', [(.1, 0, .22), (-.15, .02, .23), (-.45, 0, .17), (-.72, 0, .17)], 'fur', (.17, .1, .12)), None, (.36, .82, .62), 1.15, .9),
     ('chillip', HOP, chillip, None, None, (0, 0, 0), .5, 2.2),
     ('frostray', FLY, P(flyer, '94ccee', 'ffffff', 'ice', 'd8f4ff', .32, .15, .9, .12, 'fins', 1.0), None, wing('94ccee', 'ffffff', 'ice', 1.6, (.62, -.62), BAT, .1), (.18, .03, 0), .95, 3.2)],
    [('capback', QUAD, P(beast, [(.72, -.8, .12, .12), (.74, -.6, .34, .32), (.72, -.2, .42, .38), (.74, .2, .4, .39), (.76, .5, .31, .33), (.74, .74, .24, .25), (.66, .95, .16, .16), (.58, 1.12, .1, .09), (.52, 1.22, .08, .07)], '8458b4', 'e0ccf0', 'spots', (.19, .84, .8, .048, 55), (.17, .96, .62, .2, .08, .7, .8, -.2), x_cap, 'f0a0c8'),
      leg('7448a4', 'd8c0f0', [(.08, 0, .15), (-.12, .03, .15), (-.32, -.02, .09), (-.46, 0, .085)], 'plain', (.1, .065, .11)), None, (.24, .53, .4), .8, 1.2),
     ('sporeling', HOP, sporeling, None, None, (0, 0, 0), .5, 2.6),
     ('lanternmoth', FLY, P(flyer, '6248a0', 'c8b4ec', 'fur', '9affd8', .2, .17, .55, tail=0, extra=x_lamp), None, wing('6e48b0', '78ffd8', 'spots', 1.25, (.42, -.45), MOTH, .22), (.12, .05, .05), .85, 2.2)],
    [('cinderhound', QUAD, P(beast, [(1.0, -.86, .1, .1), (1.0, -.68, .23, .25), (.96, -.3, .24, .25), (.98, .1, .3, .35), (1.04, .42, .27, .33), (1.18, .64, .2, .23), (1.24, .82, .19, .19), (1.16, .98, .14, .13), (1.09, 1.16, .095, .09), (1.05, 1.28, .07, .062)], '66484e', '3c2c34', 'lava', (.135, 1.24, .93, .04, 48), (.13, 1.36, .74, .26, .075, .35, 1, -.35), x_hound),
      leg('58424a', 'c85a28', [(.1, 0, .13), (-.14, .07, .13), (-.38, -.06, .075), (-.5, -.07, .06), (-.76, .02, .055), (-.86, .02, .06)], 'lava', (.085, .06, .12)), None, (.2, .92, .5), .85, 3.2),
     ('magmole', CRAB, P(crab, '7a5e66', '4a383e', 'lava', 'ff9a40', .12, True), crableg('5a464c'), None, (.44, .42, .22), .75, 1.8),
     ('ashwing', FLY, P(flyer, '5a4650', 'e08a50', 'scale', 'ff7a30', .24, .19, .72, .06, 'beak', .7), None, wing('644650', 'ff7a30', 'stripe', 1.55, (.46, -.5), BAT, .12), (.16, .05, .05), .95, 3.8)],
    [('shellback', QUAD, P(beast, [(.42, -.9, .12, .1), (.42, -.6, .5, .18), (.42, .0, .62, .2), (.44, .5, .44, .18), (.5, .8, .15, .14), (.58, 1.0, .15, .15), (.6, 1.18, .165, .155), (.55, 1.36, .12, .105), (.51, 1.45, .08, .07)], '68b498', 'ece6b0', 'scale', (.125, .66, 1.24, .042, 52), None, x_shell, None),
      leg('5cab8c', '3a7a68', [(.06, 0, .15), (-.1, .06, .14), (-.24, .08, .11), (-.32, .08, .11)], 'scale', (.13, .05, .13)), None, (.52, .38, .48), .95, .8),
     ('snapper', CRAB, P(crab, '3a80c8', 'dcecfa', 'spots', 'f07a68'), crableg('2f6cac'), None, (.44, .42, .22), .75, 2.6),
     ('tidewing', FLY, P(flyer, 'eef4fb', 'c4d8ec', 'plain', 'f5a040', .19, .17, .62, 0, 'beak', .35), None, wing('eef4fb', '2f9cb8', span=1.6, root=(.3, -.32), shape=BIRD), (.13, .05, .08), .85, 3.6)],
]

MODELS = [
    ('hero_head', hero_head), ('hero_body', hero_body), ('hero_arm', hero_arm), ('hero_fore', hero_fore), ('hero_leg', hero_leg), ('hero_shin', hero_shin), ('ship', ship),
    ('temple', temple), ('pylon', pylon), ('orb_off', orb('6a7090', .1)), ('orb_on', orb('6affd0', .8)), ('ring', ring),
    ('crystal', gem('4ad4fa')), ('shard', big_shard), ('gate', gate), ('heart', gem('ff5a7a', .2, .36, .5)),
    ('tree_round', tree_round), ('tree_pine', pine(('3a7a44', '7ac05a'))), ('rock', rock('b0a898', moss='7fae58')), ('bell_flower', bloom('4a9a3c', 'f084b4', 'ffe070')),
    ('cactus', cactus), ('rock_arch', rock_arch), ('bones', bones), ('spine_bloom', bloom('6a8a4a', 'f0744a', 'ffe070', 8, .06, .45, 'stripe', .3)), ('rock_red', rock('c8744a', seed=3)),
    ('ice_spike', ice_spike), ('snow_pine', pine(('6a9aa8', 'e8f4ff'), '5a5060', 'ffffff')), ('frost_bloom', bloom('6a9ac8', 'b0e0fa', 'ffffff', 6, .22, .55, 'ice', .3)), ('ice_rock', rock('b0d6f0', 'ice', 4, 'ffffff')),
    ('mush_big', mushroom('d0468e', 'e0d0f0', 2.8, 1.2, .3, .18)), ('mush_cluster', mush_cluster), ('glow_bulb', glow_bulb), ('rock_moss', rock('7a68a0', seed=6, moss='4ab8a0')),
    ('basalt', basalt), ('vent', vent), ('char_tree', char_tree), ('ember_bloom', bloom('5a3a34', 'ff6a2a', 'ffe890', 7, .35, .5, 'plain', .4)), ('rock_dark', rock('6e5e64', 'lava', 8)),
    ('palm', palm), ('coral', coral), ('shell_rock', rock('c0b8a8', seed=9, moss='ecdcb8')), ('tide_bloom', bloom('3a9a7a', '8474f0', 'fff0a0', 6, .08, .5, up=.25)),
    ('tuft0', cross(0)), ('tuft1', cross(1)), ('tuft2', cross(2)), ('tuft3', cross(3)), ('tuft4', cross(4)),
    ('mark0', big_tree), ('mark1', big_skull), ('mark2', ice_wreck), ('mark3', big_mush), ('mark4', colossus), ('mark5', big_shell),
]
for _pl in FAUNA:
    for _n, _k, _b, _l, _w, *_r in _pl:
        MODELS.append((_n, _b))
        if _l:
            MODELS.append((_n + '_leg', _l))
        if _w:
            MODELS.append((_n + '_wing', _w))
NAMES = [m[0] for m in MODELS]
_AO = {}


def bake(name, D):
    """build a model and bake ambient occlusion into its vertex colours (24 rays per vertex)"""
    if (name, D) in _AO:
        return _AO[name, D]
    m = dict(MODELS)[name](D)
    occ = m if D == 1 else dict(MODELS)[name](1)
    tr = np.array([P[[0, k, k + 1]] for P, N, U, c, g, s in occ.f if s < 100 for k in range(1, len(P) - 1)]).reshape(-1, 3, 3)
    allp = np.vstack([f[0] for f in m.f])
    size = np.linalg.norm(allp.max(0) - allp.min(0))
    ground = not name.startswith(('hero', 'gate', 'orb', 'ring', 'crystal', 'shard', 'heart')) and not name.endswith(('_leg', '_wing'))
    if name.startswith('tuft') or not len(tr):
        _AO[name, D] = m
        return m
    reach = min(size * .3, 1.6)
    keys = {}
    for P, N, *_ in m.f:
        for p, n in zip(P, N):
            keys.setdefault((tuple(np.round(p, 3)), tuple(np.round(n, 1))), len(keys))
    Q = np.array([k[0] for k in keys])
    NN = norm(np.array([k[1] for k in keys]) + 1e-5)
    i = np.arange(24) + .5
    ph, z = i * 2.39996, np.sqrt(1 - i / 24)
    H = np.stack([np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z], -1)
    e1, e2, v0 = tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0], tr[:, 0]
    ao = np.zeros(len(Q))
    for a in range(0, len(Q), 48):
        q, n = Q[a:a + 48], NN[a:a + 48]
        t1 = norm(np.cross(n, np.where(np.abs(n[:, 1:2]) < .9, [0., 1, 0], [1., 0, 0])))
        t2 = np.cross(n, t1)
        d = H[None, :, 0:1] * t1[:, None] + H[None, :, 1:2] * t2[:, None] + H[None, :, 2:] * n[:, None]
        o = (q + n * size * .012)[:, None]
        pv = np.cross(d[:, :, None], e2[None, None])
        det = (pv * e1).sum(-1)
        inv = np.where(np.abs(det) > 1e-9, 1 / np.where(np.abs(det) > 1e-9, det, 1), 0)
        tv = o[:, :, None] - v0[None, None]
        u = (tv * pv).sum(-1) * inv
        qv = np.cross(tv, e1[None, None])
        v = (d[:, :, None] * qv).sum(-1) * inv
        t = (e2 * qv).sum(-1) * inv
        hit = (u > 0) & (v > 0) & (u + v < 1) & (t > 1e-4) & (t < reach)
        w = np.where(hit, 1 - t / reach * .6, 0).max(-1)
        if ground:
            tg = np.where(d[..., 1] < -.05, -o[..., 1] / np.minimum(d[..., 1], -.05), 1e9)
            w = np.maximum(w, np.where((tg > 0) & (tg < reach), .6 * (1 - tg / reach), 0))
        ao[a:a + 48] = w.mean(-1)
    out = []
    for P, N, U, c, g, s in m.f:
        k = np.array([ao[keys[tuple(np.round(p, 3)), tuple(np.round(n, 1))]] for p, n in zip(P, N)])
        f = np.clip(1.06 - k * (.95 if s < 100 else .5), .3, 1.06)[:, None]
        tint = np.array([1.0, .97, .94]) ** 0 * f ** np.array([1.05, 1.0, .88])      # shadows lean cool
        out.append((P, N, U, np.clip(c * tint, 0, 1), g, s))
    m.f = out
    _AO[name, D] = m
    return m


def assembled(name, D=1):
    """a creature or the hero with limbs attached, for portraits"""
    if name == 'hero':
        parts = [('hero_body', (0, .62, 0), 0, 1), ('hero_head', (0, 1.06, 0), 0, 1)]
        for sg, a, b, c, d in ((1, -18, 12, 14, -30), (-1, 14, 10, -16, -24)):
            parts += [('hero_leg', (sg * .092, .6, 0), a, 1), ('hero_shin', tuple(np.array([sg * .092, .6, 0]) + rot(a) @ [0, -.25, 0]), a + b, 1),
                      ('hero_arm', (sg * .245, .98, 0), c, 1), ('hero_fore', tuple(np.array([sg * .245, .98, 0]) + rot(c) @ [0, -.205, 0]), c + d, 1)]
    else:
        parts = [(name, (0, 0, 0), 0, 1)]
        for pl in FAUNA:
            for n, k, b, l, w, h, *_ in pl:
                if n == name and k == QUAD:
                    parts += [(n + '_leg', (h[0] * a, h[1], h[2] * c), 18 * a * c, 1) for a in (-1, 1) for c in (-1, 1)]
                if n == name and k == CRAB:
                    parts += [(n + '_leg', (h[0] * a, h[1], h[2] * c), 0, a) for a in (-1, 1) for c in (-1, 0, 1)]
                if n == name and k == FLY:
                    parts += [(n + '_wing', (h[0] * a, h[1], h[2]), 0, a) for a in (-1, 1)]
    m = Mesh(D)
    for fn, t, rx, mir in parts:
        R = rot(rx) @ np.diag([mir, 1, 1])
        for P_, N, U, c, g, s in bake(fn, D).f:
            q = (P_ @ R.T + np.array(t), N @ R.T, U, c, g, s)
            if mir < 0:
                q = (q[0][::-1], q[1][::-1], U[::-1], c[::-1], g, s)
            m.f.append(q)
    return m


# --------------------------------------------------------------------------- export
def pack_ds(m, atlas=256, fol=64):
    """native DS display lists; list 1 is the solid skin, list 2 the alpha-tested leaf cards"""
    mx = max(np.abs(P).max() for P, *_ in m.f)
    sc = max(1.0, mx / 7.9)
    cell = atlas // 4
    lists, n = [], 0
    for cards in (False, True):
        cmds = []
        for sides, prim in ((4, 1), (3, 0)):
            F = [f for f in m.f if len(f[0]) == sides and (f[5] >= 100) == cards]
            if not F:
                continue
            cmds.append((0x40, [prim]))
            F.sort(key=lambda f: tuple(np.round(f[4], 2)))
            last = lastc = lastn = None
            for P, N, U, cc, g, s in F:
                n += 1
                gi = np.clip(np.round(g * 31), 0, 31).astype(int)
                em = int(gi[0] | gi[1] << 5 | gi[2] << 10) << 16
                if em != last:
                    cmds.append((0x31, [em]))
                    last, lastn = em, None
                for k in range(sides):
                    ci = np.clip(np.round(cc[k] * 31), 0, 31).astype(int)
                    d = int(ci[0] | ci[1] << 5 | ci[2] << 10)
                    if d != lastc:
                        h = (d >> 1) & 0x3def                       # ambient is half the diffuse colour
                        cmds.append((0x30, [d | h << 16]))
                        lastc, lastn = d, None
                    ni = np.clip(np.round(N[k] * 511), -511, 511).astype(int) & 1023
                    nw = int(ni[0]) | int(ni[1]) << 10 | int(ni[2]) << 20
                    if s >= 100:
                        u = ((s - 100) % 4 + U[k][0]) * fol
                        v = ((s - 100) // 4 + U[k][1]) * fol
                    else:
                        u = (s % 4) * cell + .5 + U[k][0] * (cell - 1)
                        v = (s // 4) * cell + .5 + U[k][1] * (cell - 1)
                    cmds.append((0x22, [(int(u * 16) & 0xffff) | (int(v * 16) & 0xffff) << 16]))
                    if nw != lastn:                                 # the normal command lights the vertex
                        cmds.append((0x21, [nw]))
                        lastn = nw
                    q = np.clip(np.round(P[k] / sc * 4096), -32767, 32767).astype(int) & 0xffff
                    cmds.append((0x23, [int(q[0]) | int(q[1]) << 16, int(q[2])]))
        while len(cmds) % 4:
            cmds.append((0, []))
        w = []
        for i in range(0, len(cmds), 4):
            g = cmds[i:i + 4]
            w.append(sum(c << 8 * k for k, (c, _) in enumerate(g)))
            for _, a in g:
                w += a
        lists.append(w)
    R = max(np.linalg.norm(P, axis=1).max() for P, *_ in m.f)
    return struct.pack('<ffIIII', sc, R, n, len(lists[0]), len(lists[1]), 0) + np.array(lists[0] + lists[1], '<u4').tobytes()


def pack_3ds(m, *_):
    """triangles: float pos[3], float uv[2], s8 normal[3]+pad, u8 rgba, u8 glow rgba; solid skin first, then cards"""
    out = [[], []]
    R = max(np.linalg.norm(P, axis=1).max() for P, *_ in m.f)
    for P, N, U, cc, g, s in m.f:
        for k in ([0, 1, 2, 0, 2, 3] if len(P) == 4 else [0, 1, 2]):
            if s >= 100:
                u, v = ((s - 100) % 4 + .01 + U[k][0] * .98) / 4, ((s - 100) // 4 + .01 + U[k][1] * .98) / 2
            else:
                u, v = (s % 4 + .02 + U[k][0] * .96) / 4, (s // 4 + .02 + U[k][1] * .96) / 4
            c = np.clip(cc[k] * 255, 0, 255).astype(int)
            gg = np.clip(g * 255, 0, 255).astype(int)
            n = np.clip(np.round(N[k] * 127), -127, 127).astype(int)
            out[s >= 100].append(struct.pack('<5f4b4B4B', *P[k], u, 1 - v, *n, 0, *c, 255, *gg, 255))
    return struct.pack('<ffIIII', 1.0, R, 0, len(out[0]), len(out[1]), 0) + b''.join(out[0] + out[1])


# --------------------------------------------------------------------------- tiny software renderer
def render(m, atlas, fol, size, yaw=28, pitch=18, fit=None, ss=3):
    """returns RGBA float image"""
    n = size * ss
    V = rot(pitch) @ rot(0, yaw)
    allp = np.vstack([f[0] for f in m.f]) @ V.T
    lo, hi = allp.min(0), allp.max(0)
    c, r = (lo + hi) / 2, fit or max(hi[0] - lo[0], hi[1] - lo[1]) / 2 * 1.06
    img, zb = np.zeros((n, n, 4)), np.full((n, n), -1e9)
    L, L2 = norm([-.5, .7, .6]), norm([.7, .3, .4])
    A, cell = atlas, atlas.shape[0] // 4
    for P, N, U, cc, g, s in m.f:
        q = P @ V.T
        nn = N @ V.T
        lit = np.clip(nn @ L, 0, 1)[:, None] * .75 + np.clip(nn @ L2, 0, 1)[:, None] * .15 + .38
        if s >= 100:
            lit = np.ones_like(lit)
        sx, sy = (q[:, 0] - c[0]) / r * n / 2 + n / 2, n / 2 - (q[:, 1] - c[1]) / r * n / 2
        for t in ([0, 1, 2], [0, 2, 3])[:len(P) - 2]:
            x, y = sx[t], sy[t]
            ar = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if s >= 100 and ar > 0:
                t = t[::-1]
                x, y, ar = sx[t], sy[t], -ar
            if ar >= -1e-6:
                continue
            x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 2, n)
            y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 2, n)
            if x0 >= x1 or y0 >= y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            w1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / ar
            w2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / ar
            w0 = 1 - w1 - w2
            z = w0 * q[t[0], 2] + w1 * q[t[1], 2] + w2 * q[t[2], 2]
            ins = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4) & (z > zb[y0:y1, x0:x1])
            if not ins.any():
                continue
            W = np.stack([w0, w1, w2], -1)[ins]
            uv, co, li = W @ U[t], W @ cc[t], W @ lit[t]
            if s >= 100:
                fc, fm = fol
                k = fc.shape[0] // 2
                tx = np.clip((((s - 100) % 4 + uv[:, 0]) * k).astype(int), 0, fc.shape[1] - 1)
                ty = np.clip((((s - 100) // 4 + uv[:, 1]) * k).astype(int), 0, fc.shape[0] - 1)
                keep = fm[ty, tx] > .5
                tex = fc[ty, tx][keep]
                yy, xx = np.nonzero(ins)
                ins = np.zeros_like(ins)
                ins[yy[keep], xx[keep]] = True
                co, li = co[keep], li[keep]
            else:
                tex = A[((s // 4 + uv[:, 1] * .98) * cell).astype(int), ((s % 4 + uv[:, 0] * .98) * cell).astype(int)]
            out = np.clip(tex * np.clip(co * li + g, 0, 1), 0, 1)
            sub = img[y0:y1, x0:x1]
            sub[ins] = np.concatenate([out, np.ones((len(out), 1))], 1)
            zb[y0:y1, x0:x1][ins] = z[ins]
    a = img.reshape(size, ss, size, ss, 4).mean((1, 3))
    a[..., :3] = np.where(a[..., 3:] > 0, a[..., :3] / np.maximum(a[..., 3:], 1e-6), 0)
    return a


