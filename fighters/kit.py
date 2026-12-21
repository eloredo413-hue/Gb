"""Tiny low-poly modelling kit: lofts, wedges, boxes, painted atlas, export.

Every part carries a material colour (vertex colour) and UVs into a 256 px
atlas: a painted grain region for most parts, a painted face region for heads
and an emblem region for decals. Shading is faceted (crease 30 deg) with baked
AO and a per-face tone jitter, so planes read like hand-painted facets.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROSTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "roster")
sys.path.insert(0, os.path.abspath(ROSTER))
import retro_pass as rp  # noqa: E402
import ds_upgrade as du  # noqa: E402

ATLAS = 256
FACE = (0, 0, 128, 128)        # x0, y0, w, h in atlas pixels
GRAIN = (128, 0, 128, 128)
EMBLEM = (0, 128, 64, 64)


def region_uv(reg, s, t):
    x0, y0, w, h = reg
    return np.stack([(x0 + 2 + s * (w - 4)) / ATLAS, (y0 + 2 + t * (h - 4)) / ATLAS], -1)


def norm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


class Mesh:
    def __init__(self):
        self.v, self.c, self.uv, self.t, self.uvmode = [], [], [], [], []

    # -- core: add triangles (vertex positions per triangle corner), oriented outward from ref
    def add(self, P, tris, color, ref, uvmode="grain", grad=(0.86, 1.0), uv=None):
        P = np.asarray(P, float); tris = np.asarray(tris, int)
        ref = np.asarray(ref, float)
        refs = np.broadcast_to(ref, (len(tris), 3)) if ref.ndim == 1 else ref
        a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
        n = np.cross(b - a, c - a)
        cen = (a + b + c) / 3
        flip = np.sum(n * (cen - refs), 1) < 0
        tris = tris.copy(); tris[flip] = tris[flip][:, [0, 2, 1]]
        base = len(self.v)
        ys = P[:, 1]; lo, hi = ys.min(), ys.max()
        k = (ys - lo) / max(hi - lo, 1e-6)
        shade = grad[0] + (grad[1] - grad[0]) * k
        for i, p in enumerate(P):
            self.v.append(p); self.c.append(np.asarray(color) * shade[i])
            self.uvmode.append(uvmode)
            self.uv.append(None if uv is None else uv[i])
        for tri in tris:
            self.t.append(tri + base)

    # -- loft through rings: list of (center, right, fwd, a, b), seg points per ring
    def loft(self, rings, color, segs=8, caps=(True, True), phase=0.0, **kw):
        P, tris, refs = [], [], []
        for (c, r, f, a, b) in rings:
            c, r, f = map(lambda x: np.asarray(x, float), (c, r, f))
            for j in range(segs):
                th = phase + 2 * math.pi * j / segs
                P.append(c + r * math.cos(th) * a + f * math.sin(th) * b)
        centers = [np.asarray(rg[0], float) for rg in rings]
        for i in range(len(rings) - 1):
            for j in range(segs):
                p0, p1 = i * segs + j, i * segs + (j + 1) % segs
                q0, q1 = p0 + segs, p1 + segs
                m = (centers[i] + centers[i + 1]) / 2
                tris += [(p0, p1, q0), (p1, q1, q0)]; refs += [m, m]
        mid = np.mean(centers, 0)
        for end, on in zip((0, len(rings) - 1), caps):
            if not on:
                continue
            cidx = len(P); P.append(centers[end])
            nb = centers[1] if end == 0 else centers[-2]
            for j in range(segs):
                tris.append((cidx, end * segs + j, end * segs + (j + 1) % segs))
                refs.append(2 * centers[end] - nb if np.linalg.norm(centers[end] - nb) > 1e-6 else mid)
        self.add(P, tris, color, np.array(refs), **kw)

    def vloft(self, profile, color, center=(0, 0, 0), segs=8, **kw):
        """profile: list of (y, a, b, dz) rings stacked vertically."""
        cx, cy, cz = center
        rings = [((cx, cy + y, cz + dz), (1, 0, 0), (0, 0, 1), a, b) for (y, a, b, dz) in profile]
        self.loft(rings, color, segs, **kw)

    def tube(self, path, radii, color, segs=7, squash=1.0, **kw):
        """Loft along a polyline; radii per point; squash scales the 'fwd' radius."""
        path = np.asarray(path, float); rings = []
        for i, p in enumerate(path):
            d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
            d = d / np.linalg.norm(d)
            hint = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
            r = norm(np.cross(d, hint)); f = np.cross(r, d)
            rings.append((p, r, f, radii[i], radii[i] * squash))
        self.loft(rings, color, segs, **kw)

    def wedge(self, base_center, base_u, base_v, tip, color, **kw):
        """Four-sided spike: rectangular base (±u, ±v) to a tip point. Hair, ears, noses."""
        c = np.asarray(base_center, float); u = np.asarray(base_u, float); v = np.asarray(base_v, float)
        P = [c + u + v, c - u + v, c - u - v, c + u - v, np.asarray(tip, float)]
        tris = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)]
        ref = (c * 2 + np.asarray(tip)) / 3
        self.add(P, tris, color, ref, **kw)

    def box(self, center, size, color, R=np.eye(3), taper=1.0, **kw):
        c = np.asarray(center, float); sx, sy, sz = (s / 2 for s in size)
        P = []
        for y in (-sy, sy):
            k = 1.0 if y < 0 else taper
            for x, z in ((-sx, -sz), (sx, -sz), (sx, sz), (-sx, sz)):
                P.append(c + R @ np.array([x * k, y, z * k]))
        tris = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1),
                (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)]
        self.add(P, tris, color, c, **kw)

    # -- finalize: unweld per face, UVs, normals, AO, lighting
    def build(self, name, face_proj=None, emblem_proj=None, seed=1):
        V = np.array(self.v); C = np.array(self.c); T = np.array(self.t)
        lo, hi = V.min(0), V.max(0)
        UV = np.zeros((len(V), 2))
        modes = np.array(self.uvmode)
        g = modes == "grain"
        UV[g] = region_uv(GRAIN, (V[g, 0] - lo[0]) / (hi[0] - lo[0]),
                          1 - (V[g, 1] - lo[1]) / (hi[1] - lo[1]))
        if face_proj is not None:
            f = modes == "face"
            UV[f] = region_uv(FACE, *face_proj(V[f]))
        if emblem_proj is not None:
            e = modes == "emblem"
            UV[e] = region_uv(EMBLEM, *emblem_proj(V[e]))
        # unweld so every face owns its corners (facets + per-face tone)
        Vf = V[T].reshape(-1, 3); Cf = C[T].reshape(-1, 3); UVf = UV[T].reshape(-1, 2)
        Tf = np.arange(len(Vf)).reshape(-1, 3)
        fn = norm(np.cross(Vf[Tf[:, 1]] - Vf[Tf[:, 0]], Vf[Tf[:, 2]] - Vf[Tf[:, 0]]))
        Nf = np.repeat(fn, 3, 0)
        N = rp.smooth_normals(Vf, Nf, crease_deg=30.0)
        ao = du.bake_ao(Vf, N, Tf, k=32, res=176)
        rng = np.random.default_rng(seed)
        tone = np.repeat(rng.uniform(0.95, 1.05, len(Tf)), 3)
        col = rp.light(N, Vf, Vf[:, 1].max()) * (ao * tone)[:, None] * Cf
        return dict(name=name, v=Vf, n=Nf, sn=N, uv=UVf, i=Tf, ao=ao * tone, col=col,
                    t=np.zeros(3))


# ------------------------------------------------------------------ atlas painting
def paint_grain(img):
    """Light painted grain for vertex-coloured parts (multiplies to ~0.93-1.0)."""
    rng = np.random.default_rng(5)
    x0, y0, w, h = GRAIN
    lf = rng.normal(0, 1, (8, 8))
    lf = np.asarray(Image.fromarray(((lf - lf.min()) / np.ptp(lf) * 255).astype(np.uint8))
                    .resize((w, h), Image.BICUBIC), float) / 255
    hf = rng.normal(0, 1, (h, w))
    v = np.clip(0.955 + 0.045 * (lf - 0.5) * 2 + 0.012 * hf, 0.88, 1.0)
    a = np.asarray(img).copy()
    a[y0:y0 + h, x0:x0 + w, :3] = (np.stack([v] * 3, -1) * 255).astype(np.uint8)
    return Image.fromarray(a)


def new_atlas():
    img = Image.new("RGBA", (ATLAS, ATLAS), (255, 255, 255, 255))
    return paint_grain(img)


def finish_atlas(img):
    a = np.asarray(img.convert("RGB"), float) / 255
    a = np.round(a * 31) / 31
    return Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
