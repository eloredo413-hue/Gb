"""Faceted, painted finish for the provided roster (same steps for every model).

Keeps the original low-poly geometry (no subdivision) so silhouettes stay
angular, then:
  1. light Taubin relax (3 rounds) to blunt needle tips and slivers
  2. low crease angle (28 deg) so planes read as facets, like cut gems
  3. baked AO + per-face tone variation, as if each facet were hand-painted
  4. the 256 px painted atlas from ds_upgrade, filtered sampling

Usage: python3 roster/faceted.py path/to/Roster.glb [--out DIR]
"""
import argparse
import io
import math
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
import cleanup as cl  # noqa: E402


def facet(c, rng):
    v, t = c["v"], c["i"]
    n0 = rp.smooth_normals(v, c["n"])
    v, _ = cl.taubin(v, n0, t, iters=3)
    fn = cl.face_normals(v, t)
    flip = np.sum(fn * c["n"][t].mean(1), 1) < 0
    fn[flip] *= -1
    flat = np.zeros_like(v)
    flat[t.ravel()] = np.repeat(fn, 3, 0)
    n = rp.smooth_normals(v, flat, crease_deg=28.0)
    ao = du.bake_ao(v, n, t, k=32, res=160)
    tone = np.ones(len(v))
    tone[t.ravel()] = np.repeat(rng.uniform(0.94, 1.05, len(t)), 3)
    col = rp.light(n, v, v[:, 1].max()) * (ao * tone)[:, None]
    return dict(c, v=v, sn=n, ao=ao * tone, col=col)


def sheet(chars, tex, path, angles=(0.0, -0.7, math.pi)):
    W, H, cols = 110, 136, 6
    out = Image.new("RGB", (W * cols, H * ((len(chars) * len(angles) + cols - 1) // cols)), (255, 255, 255))
    k = 0
    for c in chars:
        hgt = c["v"][:, 1].max()
        for yaw in angles:
            bg = grad_bg(W, H, (1, 1, 1), (0.95, 0.95, 0.97))
            im, _ = rp.draw([(c, yaw, (0, 0, 0))], W, H, 112 / max(hgt, 3.0) * 0.9, (0.1, hgt / 2),
                            bg, rp.bilinear, tex, edge=False)
            out.paste(rp.to_img(im), ((k % cols) * W, (k // cols) * H)); k += 1
    out.resize((out.width * 2, out.height * 2), Image.BILINEAR).save(path)


def compare(orig, new, tex_o, tex, path, picks=(0, 3, 4, 7)):
    W, H = 150, 176
    out = Image.new("RGB", (W * 2 * len(picks), H + 16), (36, 38, 50))
    for j, i in enumerate(picks):
        a, b = orig[i], new[i]; hgt = a["v"][:, 1].max(); sc = 150 / 3.7
        bg = grad_bg(W, H, (1, 1, 1), (0.95, 0.95, 0.97))
        v = a["v"] @ rot(0.10, -0.55).T
        im, _, _ = render(v, a["i"], np.ones((len(v), 3)), W, H, sc, (0.1, hgt / 2), bg, rp.bilinear, a["uv"], tex_o)
        im2, _ = rp.draw([(b, -0.55, (0, 0, 0))], W, H, sc, (0.1, hgt / 2), bg, rp.bilinear, tex, edge=False)
        out.paste(rp.to_img(im), (j * 2 * W, 16)); out.paste(rp.to_img(im2), (j * 2 * W + W, 16))
        rp.pixel_text(out, (j * 2 * W + 4, 3), "your original", (210, 210, 220), shadow=None)
        rp.pixel_text(out, (j * 2 * W + W + 4, 3), "faceted + painted", (255, 225, 110), shadow=None)
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb"); ap.add_argument("--out", default=os.path.join(HERE, "out_faceted"))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    g, img, orig = load(a.glb)
    _, _, src = load(a.glb)
    tex_o = np.asarray(img, float) / 255
    atlas = du.upgrade_atlas(img); tex = np.asarray(atlas, float) / 255
    buf = io.BytesIO(); atlas.save(buf, "PNG"); tex_png = buf.getvalue()
    rng = np.random.default_rng(64)
    chars = []
    for c in src:
        chars.append(facet(c, rng))
        print(f"{c['name']:<16} {len(c['i'])} tris", flush=True)
    rp.write_glb(os.path.join(a.out, "Roster_faceted.glb"), g, tex_png, chars)
    compare(orig, chars, tex_o, tex, os.path.join(a.out, "before_after.png"))
    sheet(chars, tex, os.path.join(a.out, "model_sheet.png"))
    rp.preview_n64(chars, tex, os.path.join(a.out, "preview_console.png"))
    rp.preview_ds(chars, tex, os.path.join(a.out, "preview_ds.png"))
    rp.write_viewer(os.path.join(a.out, "viewer.html"), chars, tex_png)
    print("done:", ", ".join(sorted(os.listdir(a.out))))


if __name__ == "__main__":
    main()
