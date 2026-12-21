"""Upgrade pass: take the provided roster from its rough 64-bit-console build
to a cleaner handheld-era build, uniformly across every model.

Applied the same way to every mesh (no per-character sculpting):
  1. Curved subdivision (PN triangles, one level): each triangle splits in 4
     and new points follow the surface normals, so faceted parts round off.
     Hard edges (crease > 55 deg) stay straight and the mesh stays watertight.
  2. Texture upscale 128 -> 256 px: each colour swatch is repainted with a
     smooth version of its own gradient plus faint material grain. Emblem
     tiles keep their exact pixels (nearest-neighbour x2).
  3. Ambient occlusion baked per vertex from 24 directions.
  4. The handheld finish from retro_pass.py: pre-lit vertex colour, RGB555,
     edge outlines in previews.

Usage: python3 roster/ds_upgrade.py path/to/Roster.glb [--out DIR]
"""
import argparse
import io
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from load_glb import load  # noqa: E402
from raster import grad_bg, nearest, render, rot  # noqa: E402
import retro_pass as rp  # noqa: E402


# ------------------------------------------------------------------ subdivision
def pn_subdivide(v, n, uv, tris):
    """One level of PN-triangle subdivision on an unwelded triangle list."""
    P = v[tris]; N = n[tris]; UV = uv[tris]            # (F,3,3)
    key = lambda p: tuple(np.round(p / 1e-4).astype(np.int64))
    nkey = lambda q: tuple(np.round(q * 1e3).astype(np.int64))
    # an edge is "smooth" if every face using it agrees on both endpoint normals
    seen = {}
    for f in range(len(tris)):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            ka, kb = key(P[f, a]), key(P[f, b])
            if kb < ka:
                ka, kb, na, nb = kb, ka, N[f, b], N[f, a]
            else:
                na, nb = N[f, a], N[f, b]
            seen.setdefault((ka, kb), set()).add((nkey(na), nkey(nb)))
    crease = {e for e, s in seen.items() if len(s) > 1}

    def mid(f, a, b):
        p1, p2, n1, n2 = P[f, a], P[f, b], N[f, a], N[f, b]
        ka, kb = key(p1), key(p2)
        e = (ka, kb) if ka <= kb else (kb, ka)
        if e in crease:
            m = (p1 + p2) / 2
        else:
            b210 = (2 * p1 + p2 - np.dot(p2 - p1, n1) * n1) / 3
            b120 = (2 * p2 + p1 - np.dot(p1 - p2, n2) * n2) / 3
            m = (p1 + p2) / 8 + 3 * (b210 + b120) / 8
        nn = n1 + n2
        nn = nn / max(np.linalg.norm(nn), 1e-9)
        return m, nn, (UV[f, a] + UV[f, b]) / 2

    nv, nn_, nuv, nt = [], [], [], []
    for f in range(len(tris)):
        m01, m12, m20 = mid(f, 0, 1), mid(f, 1, 2), mid(f, 2, 0)
        pts = [(P[f, 0], N[f, 0], UV[f, 0]), (P[f, 1], N[f, 1], UV[f, 1]), (P[f, 2], N[f, 2], UV[f, 2]),
               m01, m12, m20]
        base = len(nv)
        for p, q, t in pts:
            nv.append(p); nn_.append(q); nuv.append(t)
        for a, b, c in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)):
            nt.append((base + a, base + b, base + c))
    return np.array(nv), np.array(nn_), np.array(nuv), np.array(nt)


# ------------------------------------------------------------------ AO
def fib_dirs(k):
    i = np.arange(k) + 0.5
    phi = np.arccos(1 - 2 * i / k); th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def bake_ao(v, n, tris, k=24, res=144):
    lo, hi = v.min(0), v.max(0); ctr = (lo + hi) / 2; rad = np.linalg.norm(hi - lo) / 2 * 1.05
    vis = np.zeros(len(v)); wsum = np.zeros(len(v))
    for d in fib_dirs(k):
        # camera looking along -d (from direction d towards the model)
        z = d / np.linalg.norm(d)
        up = np.array([0, 1, 0]) if abs(z[1]) < 0.95 else np.array([1, 0, 0])
        x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
        B = np.stack([x, y, z]); vc = (v - ctr) @ B.T
        scale = res / (2 * rad)
        _, zb, _ = render(vc, tris, np.zeros((len(v), 3)), res, res, scale, (0, 0), np.zeros((res, res, 3)))
        px = np.clip((res / 2 + vc[:, 0] * scale).astype(int), 0, res - 1)
        py = np.clip((res / 2 - vc[:, 1] * scale).astype(int), 0, res - 1)
        # sample a 3x3 neighbourhood minimum-depth test to soften aliasing
        best = np.full(len(v), -1e9)
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                best = np.maximum(best, np.minimum(zb[np.clip(py + oy, 0, res - 1), np.clip(px + ox, 0, res - 1)], 1e9))
        w = np.clip(n @ z, 0, 1)
        seen = (vc[:, 2] >= best - 0.04 * rad).astype(float)
        vis += w * seen; wsum += w
    ao = vis / np.maximum(wsum, 1e-6)
    return np.clip(0.62 + 0.38 * ao, 0, 1) ** 0.7  # soft: shade creases, keep colours bright


# ------------------------------------------------------------------ texture
def upgrade_atlas(img, cell=16, emblem_rows=(3,)):
    src = np.asarray(img.convert("RGB"), float) / 255
    H, W = src.shape[:2]
    out = np.zeros((H * 2, W * 2, 3))
    rng = np.random.default_rng(7)
    for cy in range(H // cell):
        for cx in range(W // cell):
            tile = src[cy * cell:(cy + 1) * cell, cx * cell:(cx + 1) * cell]
            if cy in emblem_rows or tile.std(axis=(0, 1)).max() > 0.08 and tile.max() - tile.min() > 0.5:
                big = np.repeat(np.repeat(tile, 2, 0), 2, 1)        # keep pixel art exact
            else:
                # smooth version of the swatch's own vertical gradient
                rows = tile.mean(1)                                   # (cell,3)
                t = (np.arange(cell * 2) + 0.5) / 2 - 0.5
                r = np.stack([np.interp(t, np.arange(cell), rows[:, c]) for c in range(3)], 1)
                big = np.repeat(r[:, None, :], cell * 2, 1)
                # faint material grain: low-frequency blotches + fine noise
                lf = rng.normal(0, 1, (5, 5))
                lf = np.asarray(Image.fromarray(((lf - lf.min()) / (np.ptp(lf) + 1e-9) * 255).astype(np.uint8))
                                .resize((cell * 2, cell * 2), Image.BICUBIC), float) / 255 - 0.5
                hf = rng.normal(0, 1, (cell * 2, cell * 2))
                big = big * (1 + 0.05 * lf[..., None] + 0.015 * hf[..., None])
            out[cy * cell * 2:(cy + 1) * cell * 2, cx * cell * 2:(cx + 1) * cell * 2] = big
    out = np.round(np.clip(out, 0, 1) * 31) / 31
    return Image.fromarray((out * 255).astype(np.uint8)).convert("RGBA")


# ------------------------------------------------------------------ previews
def before_after(orig, up, tex_o, tex_u, path, picks=(0, 3, 4, 9)):
    W, H = 150, 176
    out = Image.new("RGB", (W * 2 * len(picks), H + 16), (36, 38, 50))
    for j, i in enumerate(picks):
        a, b = orig[i], up[i]; hgt = a["v"][:, 1].max(); sc = 150 / 3.7
        bg = grad_bg(W, H, (0.98, 0.98, 0.98), (0.88, 0.89, 0.92))
        R = rot(0.10, -0.55); v = a["v"] @ R.T
        im, _, _ = render(v, a["i"], np.ones((len(v), 3)), W, H, sc, (0.1, hgt / 2), bg, rp.bilinear, a["uv"], tex_o)
        im2, _ = rp.draw([(b, -0.55, (0, 0, 0))], W, H, sc, (0.1, hgt / 2), bg, rp.bilinear, tex_u)
        out.paste(rp.to_img(im), (j * 2 * W, 16)); out.paste(rp.to_img(im2), (j * 2 * W + W, 16))
        rp.pixel_text(out, (j * 2 * W + 4, 3), f"before  {len(a['i'])} tris", (210, 210, 220), shadow=None)
        rp.pixel_text(out, (j * 2 * W + W + 4, 3), f"after  {len(b['i'])} tris", (255, 225, 110), shadow=None)
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb"); ap.add_argument("--out", default=os.path.join(HERE, "out_ds"))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    g, img, orig = load(a.glb)
    _, _, chars = load(a.glb)
    tex_o = np.asarray(img, float) / 255
    atlas = upgrade_atlas(img)
    tex_u = np.asarray(atlas, float) / 255
    buf = io.BytesIO(); atlas.save(buf, "PNG"); tex_png = buf.getvalue()
    for c in chars:
        sn = rp.smooth_normals(c["v"], c["n"])
        v, n, uv, t = pn_subdivide(c["v"], sn, c["uv"], c["i"])
        c["v"], c["uv"], c["i"] = v, uv, t
        c["sn"] = rp.smooth_normals(v, n)
        c["ao"] = bake_ao(v, c["sn"], t)
        c["col"] = rp.light(c["sn"], v, v[:, 1].max()) * c["ao"][:, None]
        print(f"{c['name']:<16} {len(orig[chars.index(c)]['i']):>5} -> {len(t):>5} tris", flush=True)
    rp.write_glb(os.path.join(a.out, "Roster_ds.glb"), g, tex_png, chars)
    atlas.resize((512, 512), Image.NEAREST).save(os.path.join(a.out, "atlas_256.png"))
    before_after(orig, chars, tex_o, tex_u, os.path.join(a.out, "before_after.png"))
    rp.preview_ds(chars, tex_u, os.path.join(a.out, "preview_ds.png"))
    rp.model_sheet(chars, tex_u, os.path.join(a.out, "model_sheet.png"))
    rp.write_viewer(os.path.join(a.out, "viewer.html"), chars, tex_png)
    print("done:", ", ".join(sorted(os.listdir(a.out))))


if __name__ == "__main__":
    main()
