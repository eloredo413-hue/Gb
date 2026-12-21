"""Cleanup pass on the provided roster, applied identically to every model.

Pipeline: crease-aware normals -> curved subdivision (ds_upgrade) ->
Taubin smoothing on the welded surface (relaxes spikes, pinches and slivers
without shrinking) -> recomputed normals -> baked AO -> handheld finish.

Hard edges (crease > 55 deg) are smoothed only along their own edge line, so
rims, blades and shield edges stay crisp. Nothing is sculpted per character.

Usage: python3 roster/cleanup.py path/to/Roster.glb [--out DIR]
"""
import argparse
import io
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from load_glb import load  # noqa: E402
from raster import grad_bg, render, rot  # noqa: E402
import retro_pass as rp  # noqa: E402
import ds_upgrade as du  # noqa: E402


def weld(v):
    keys = np.round(v / 1e-4).astype(np.int64)
    _, first, inv = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    return inv.ravel(), v[first]


def face_normals(P, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    return fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)


def taubin(v, n, tris, iters=8, lam=0.5, mu=-0.53, crease_deg=55.0):
    inv, P = weld(v)
    T = inv[tris]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    # edges and crease detection from the dihedral angle between adjacent faces
    fn = face_normals(P, T)
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    F = np.tile(np.arange(len(T)), 3)
    Es = np.sort(E, 1)
    order = np.lexsort((Es[:, 1], Es[:, 0]))
    Es, F = Es[order], F[order]
    same = np.all(Es[1:] == Es[:-1], 1)
    cos_t = np.cos(np.radians(crease_deg))
    crease_e = set()
    for k in np.flatnonzero(same):
        if fn[F[k]] @ fn[F[k + 1]] < cos_t:
            crease_e.add((Es[k, 0], Es[k, 1]))
    uniq = np.unique(Es, axis=0)
    nv = len(P)
    is_crease_v = np.zeros(nv, bool)
    for a, b in crease_e:
        is_crease_v[a] = is_crease_v[b] = True
    # neighbour lists: smooth vertices use all neighbours; crease vertices only crease neighbours
    keep = []
    for a, b in uniq:
        ce = (a, b) in crease_e
        keep.append((a, b, ce))
    src, dst = [], []
    for a, b, ce in keep:
        if not is_crease_v[a] or ce:
            src.append(a); dst.append(b)
        if not is_crease_v[b] or ce:
            src.append(b); dst.append(a)
    src, dst = np.array(src), np.array(dst)
    deg = np.bincount(src, minlength=nv).astype(float)
    # crease corners (3+ crease edges) and isolated points stay fixed
    ccount = np.bincount(np.array([x for e in crease_e for x in e] or [0], int), minlength=nv)
    fixed = (deg == 0) | (ccount > 2)
    # leave small separate pieces (emblems, buttons, eyes, decals) exactly as authored
    parent = np.arange(nv)

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for a, b in uniq:
        ra, rb = root(a), root(b)
        if ra != rb:
            parent[ra] = rb
    comp = np.array([root(x) for x in range(nv)])
    height = np.ptp(P[:, 1])
    for cid in np.unique(comp):
        m = comp == cid
        if np.linalg.norm(np.ptp(P[m], 0)) < 0.18 * height:
            fixed |= m
    for _ in range(iters):
        for f in (lam, mu):
            acc = np.zeros_like(P)
            np.add.at(acc, src, P[dst])
            avg = acc / np.maximum(deg, 1)[:, None]
            step = (avg - P) * f
            step[fixed] = 0
            P = P + step
    newv = P[inv]
    # recompute per-corner normals from the smoothed faces, oriented like the input
    fn2 = face_normals(newv, tris)
    flip = np.sum(fn2 * n[tris].mean(1), 1) < 0
    fn2[flip] *= -1
    corner_n = np.repeat(fn2, 3, 0).reshape(-1, 3, 3)
    flat = np.zeros_like(newv)
    flat[tris.ravel()] = corner_n.reshape(-1, 3)
    return newv, rp.smooth_normals(newv, flat)


def compare(a_chars, b_chars, tex, path, picks=(0, 3, 7, 11)):
    W, H = 150, 176
    out = Image.new("RGB", (W * 2 * len(picks), H + 16), (36, 38, 50))
    for j, i in enumerate(picks):
        for k, c in enumerate((a_chars[i], b_chars[i])):
            hgt = c["v"][:, 1].max()
            bg = grad_bg(W, H, (0.98, 0.98, 0.98), (0.88, 0.89, 0.92))
            im, _ = rp.draw([(c, -0.55, (0, 0, 0))], W, H, 150 / 3.7, (0.1, hgt / 2), bg, rp.bilinear, tex)
            out.paste(rp.to_img(im), (j * 2 * W + k * W, 16))
        rp.pixel_text(out, (j * 2 * W + 4, 3), "last pass", (210, 210, 220), shadow=None)
        rp.pixel_text(out, (j * 2 * W + W + 4, 3), "cleaned", (255, 225, 110), shadow=None)
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(path)


def build(c, smooth):
    sn = rp.smooth_normals(c["v"], c["n"])
    v, n, uv, t = du.pn_subdivide(c["v"], sn, c["uv"], c["i"])
    n = rp.smooth_normals(v, n)
    if smooth:
        v, n = taubin(v, n, t)
    c = dict(c, v=v, uv=uv, i=t, sn=n)
    c["ao"] = du.bake_ao(v, n, t)
    c["col"] = rp.light(n, v, v[:, 1].max()) * c["ao"][:, None]
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb"); ap.add_argument("--out", default=os.path.join(HERE, "out_clean"))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    g, img, src = load(a.glb)
    atlas = du.upgrade_atlas(img); tex = np.asarray(atlas, float) / 255
    buf = io.BytesIO(); atlas.save(buf, "PNG"); tex_png = buf.getvalue()
    prev, clean = [], []
    for c in src:
        prev.append(build(c, False)); clean.append(build(c, True))
        print(f"{c['name']:<16} {len(clean[-1]['i'])} tris", flush=True)
    rp.write_glb(os.path.join(a.out, "Roster_clean.glb"), g, tex_png, clean)
    compare(prev, clean, tex, os.path.join(a.out, "before_after.png"))
    rp.preview_ds(clean, tex, os.path.join(a.out, "preview_ds.png"))
    rp.model_sheet(clean, tex, os.path.join(a.out, "model_sheet.png"))
    rp.write_viewer(os.path.join(a.out, "viewer.html"), clean, tex_png)
    print("done:", ", ".join(sorted(os.listdir(a.out))))


if __name__ == "__main__":
    main()
