"""Console-era finish pass for an existing roster GLB.

Keeps every model's geometry, UVs and texture art exactly as provided and
changes only how they are shaded and presented:

  * smooth (gouraud) normals with a crease angle, so curved parts stop looking
    faceted while boxy parts keep hard edges
  * pre-lit vertex colours (warm key, cool fill, ambient, soft rim, a little
    contact darkening near the feet), multiplied with the texture
  * 15-bit (RGB555) colour, as on both handheld and console hardware of the era
  * an unlit material, so the baked lighting looks the same in any engine

Outputs (in the folder given by --out, default: this folder):
  Roster_retro.glb   - the finished roster, same node names and layout
  preview_ds.png     - dual-screen handheld mock-up (256x192 per screen, x3)
  preview_n64.png    - home-console mock-up (320x240, x3)
  model_sheet.png    - every model from three angles, handheld style
  before_after.png   - original vs. finished, side by side
  viewer.html        - WebGL viewer with handheld / console toggle

Usage: python3 roster/retro_pass.py path/to/Roster.glb [--out DIR]
"""
import argparse
import base64
import io
import json
import math
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from load_glb import load  # noqa: E402
from raster import grad_bg, nearest, render, rot  # noqa: E402

KEY = np.array([-0.45, 0.80, 0.55]); KEY /= np.linalg.norm(KEY)
FILL = np.array([0.70, 0.15, 0.45]); FILL /= np.linalg.norm(FILL)
RIM = np.array([0.0, 0.45, -1.0]); RIM /= np.linalg.norm(RIM)
OUTLINE = np.array([0.10, 0.09, 0.16])


# ------------------------------------------------------------------ mesh pass
def smooth_normals(v, n, crease_deg=55.0):
    """Average normals of coincident vertices whose faces bend less than crease."""
    cos_t = math.cos(math.radians(crease_deg))
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    keys = np.round(v / 1e-4).astype(np.int64)
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    out = n.copy()
    order = np.argsort(inv, kind="stable")
    bounds = np.flatnonzero(np.diff(inv[order])) + 1
    for grp in np.split(order, bounds):
        if len(grp) < 2:
            continue
        g = n[grp]
        w = (g @ g.T) > cos_t
        s = w.astype(float) @ g
        out[grp] = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
    return out


def light(n, v, height):
    """Pre-lit vertex colour, model space (character faces +Z)."""
    key = np.clip(n @ KEY, 0, 1)[:, None] * np.array([1.00, 0.96, 0.88])
    fill = np.clip(n @ FILL, 0, 1)[:, None] * np.array([0.42, 0.48, 0.62]) * 0.55
    rim = (np.clip(n @ RIM, 0, 1) ** 2)[:, None] * np.array([0.80, 0.85, 1.0]) * 0.30
    amb = np.array([0.50, 0.50, 0.56])
    sky = (0.5 + 0.5 * n[:, 1:2]) * 0.10
    ao = 0.80 + 0.20 * np.clip(v[:, 1:2] / (0.25 * height), 0, 1)  # contact shadow at feet
    c = (amb + sky + 0.62 * key + fill + rim) * ao
    return np.clip(c, 0, 1.25)


def rgb555(x):
    return np.round(np.clip(x, 0, 1) * 31) / 31


def finish(chars):
    for c in chars:
        h = c["v"][:, 1].max()
        c["sn"] = smooth_normals(c["v"], c["n"])
        c["col"] = light(c["sn"], c["v"], h)
    return chars


# ------------------------------------------------------------------ export
def write_glb(path, src_gltf, tex_png, chars):
    blob = bytearray()
    views, accs = [], []

    def push(arr, target=None, typ="VEC3", ctype=5126, minmax=False):
        arr = np.ascontiguousarray(arr)
        while len(blob) % 4:
            blob.append(0)
        bv = {"buffer": 0, "byteOffset": len(blob), "byteLength": arr.nbytes}
        if target:
            bv["target"] = target
        blob.extend(arr.tobytes())
        views.append(bv)
        a = {"bufferView": len(views) - 1, "componentType": ctype,
             "count": int(arr.shape[0]) if arr.ndim > 1 else int(arr.size), "type": typ}
        if minmax:
            a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1

    meshes, nodes = [], []
    for c in chars:
        col = np.clip(c["col"], 0, 1)  # glTF colours are 0..1; overbright is baked as 1
        attrs = {
            "POSITION": push(c["v"].astype(np.float32), 34962, minmax=True),
            "NORMAL": push(c["sn"].astype(np.float32), 34962),
            "TEXCOORD_0": push(c["uv"].astype(np.float32), 34962, "VEC2"),
            "COLOR_0": push(rgb555(col).astype(np.float32), 34962),
        }
        idx = push(c["i"].astype(np.uint32).ravel(), 34963, "SCALAR", 5125)
        meshes.append({"name": c["name"], "primitives": [{"attributes": attrs, "indices": idx, "material": 0}]})
        nodes.append({"name": c["name"], "mesh": len(meshes) - 1, "translation": c["t"].tolist()})
    while len(blob) % 4:
        blob.append(0)
    img_view = len(views)
    views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(tex_png)})
    blob.extend(tex_png)
    gltf = {
        "asset": {"version": "2.0", "generator": "retro_pass.py (from " + src_gltf["asset"].get("generator", "?") + ")"},
        "extensionsUsed": ["KHR_materials_unlit"],
        "scene": 0, "scenes": [{"name": "Scene", "nodes": list(range(len(nodes)))}],
        "nodes": nodes, "meshes": meshes,
        "materials": [{
            "name": "prelit_rgb555", "doubleSided": True,
            "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1},
            "extensions": {"KHR_materials_unlit": {}},
        }],
        "textures": [{"sampler": 0, "source": 0}],
        "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
        "images": [{"bufferView": img_view, "mimeType": "image/png", "name": "atlas"}],
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": views, "accessors": accs,
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))


# ------------------------------------------------------------------ rendering
def bilinear(tex, u, v):
    """Smooth texture filtering, like the home console's filtered look."""
    h, w = tex.shape[:2]
    x = np.clip(u * w - 0.5, 0, w - 1.001); y = np.clip(v * h - 0.5, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    t = tex[..., :3]
    return (t[y0, x0] * (1 - fx) * (1 - fy) + t[y0, x0 + 1] * fx * (1 - fy)
            + t[y0 + 1, x0] * (1 - fx) * fy + t[y0 + 1, x0 + 1] * fx * fy)


def draw(scene, W, H, scale, center, bg, sampler, tex, edge=True):
    """scene: list of (char, yaw, offset). Edge marking outlines each model."""
    vs, cols, uvs, tris, owner = [], [], [], [], []
    base = 0
    for k, (c, yaw, off) in enumerate(scene):
        R = rot(0.10, yaw)
        vs.append(c["v"] @ R.T + np.asarray(off)); cols.append(c["col"]); uvs.append(c["uv"])
        tris.append(c["i"] + base); owner.append(np.full(len(c["i"]), k)); base += len(c["v"])
    v = np.concatenate(vs); col = np.concatenate(cols); uv = np.concatenate(uvs)
    t = np.concatenate(tris); own = np.concatenate(owner)
    img, zb, idb = render(v, t, col, W, H, scale, center, bg, sampler, uv, tex)
    if edge:
        mid = np.where(idb >= 0, own[np.maximum(idb, 0)], -1)
        e = np.zeros_like(mid, bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nb = np.roll(np.roll(mid, dy, 0), dx, 1)
            nz = np.roll(np.roll(zb, dy, 0), dx, 1)
            e |= (mid >= 0) & ((nb != mid) & (zb >= nz))
        img[e] = OUTLINE
    return rgb555(img), mid if edge else None


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def pixel_text(img, xy, text, fill, shadow=(16, 16, 32), size=8):
    """Crisp 1-bit text for low-res screens."""
    font = ImageFont.load_default(size=size)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text(xy, text, fill=255, font=font)
    m = mask.point(lambda p: 255 if p > 110 else 0)
    if shadow:
        img.paste(shadow, (1, 1), m)
    img.paste(fill, (0, 0), m)


def stage_bg(W, H, top, bot, seed=3):
    bg = grad_bg(W, H, top, bot)
    rng = np.random.default_rng(seed)
    for _ in range(5):  # chunky pixel clouds
        cx, cy, r = rng.integers(0, W), rng.integers(8, H // 2), rng.integers(8, 16)
        yy, xx = np.mgrid[0:H, 0:W]
        for ox in (-r, 0, r):
            m = ((xx - cx - ox) ** 2 / 1.0 + (yy - cy) ** 2 * 3.0) < r * r
            bg[m] = bg[m] * 0.35 + np.array([0.97, 0.97, 1.0]) * 0.65
    return bg


def draw_platform(img, x0, x1, y, depth=14):
    """Simple floating stage, drawn in screen space beneath the fighters."""
    H, W = img.shape[:2]
    img[y:y + 4, x0:x1] = [0.45, 0.78, 0.40]
    img[y + 4:y + 5, x0:x1] = [0.30, 0.58, 0.30]
    for i in range(depth):
        a, b = x0 + i, x1 - i
        if a >= b:
            break
        shade = 0.62 - 0.02 * i
        img[y + 5 + i, a:b] = np.array([0.66, 0.52, 0.40]) * shade / 0.62
    for k in range(x0 + 6, x1 - 6, 12):
        img[y + 7:y + 9, k:k + 3] = [0.50, 0.38, 0.30]


def hud(im, players, y):
    W = im.size[0]
    d = ImageDraw.Draw(im)
    slot = W // len(players)
    for i, (tag, pct, color) in enumerate(players):
        x = i * slot + 8
        d.rectangle([x, y, x + slot - 16, y + 24], fill=(20, 22, 40), outline=color)
        pixel_text(im, (x + 4, y + 3), tag, color)
        pixel_text(im, (x + 28, y + 6), f"{pct}%", (250, 250, 250), size=14)


def preview_ds(chars, tex, path):
    W, H = 256, 192
    p1, p2 = chars[3], chars[7]
    top = stage_bg(W, H, (0.55, 0.72, 0.95), (0.86, 0.90, 0.98))
    draw_platform(top, 28, 228, 140)
    scene = [(p1, 0.85, (-1.7, 0, 0)), (p2, -0.85, (1.7, 0, 0))]
    # feet (y=0) land on the platform line: H/2 - (0 - cy) * scale = 140
    img, _ = draw(scene, W, H, 26, (0, (140 - H / 2) / 26), top, nearest, tex)
    t = to_img(img)
    hud(t, [("P1", 42, (240, 90, 80)), ("P2", 117, (90, 150, 250))], 160)
    # bottom screen: roster grid
    b = grad_bg(W, H, (0.16, 0.18, 0.34), (0.08, 0.09, 0.18))
    bot = to_img(b)
    cw, chh = 60, 60
    for i, c in enumerate(chars):
        gx, gy = 8 + (i % 4) * 61, 6 + (i // 4) * 62
        hgt = c["v"][:, 1].max()
        panel = grad_bg(cw, chh, (0.36, 0.42, 0.70), (0.22, 0.26, 0.50))
        sc = 46 / max(hgt, 2.2)
        im, _ = draw([(c, -0.35, (0, 0, 0))], cw, chh, sc, (0, hgt / 2), panel, nearest, tex)
        pi = to_img(im)
        bot.paste(pi, (gx, gy))
        sel = (240, 90, 80) if c is p1 else (90, 150, 250) if c is p2 else (12, 12, 24)
        ImageDraw.Draw(bot).rectangle([gx - 1, gy - 1, gx + cw, gy + chh], outline=sel, width=2 if sel != (12, 12, 24) else 1)
    S = 3
    gap = 18
    out = Image.new("RGB", (W * S + 40, H * S * 2 + gap + 40), (52, 54, 62))
    out.paste(t.resize((W * S, H * S), Image.NEAREST), (20, 20))
    out.paste(bot.resize((W * S, H * S), Image.NEAREST), (20, 20 + H * S + gap))
    out.save(path)


def preview_n64(chars, tex, path):
    W, H = 320, 240
    p1, p2 = chars[0], chars[2]
    bg = stage_bg(W, H, (0.98, 0.70, 0.45), (0.60, 0.50, 0.78), seed=8)
    draw_platform(bg, 30, 290, 168, depth=20)
    sc = 30
    cy = (168 - H / 2) / sc
    img, _ = draw([(p1, 0.9, (-2.2, 0, 0)), (p2, -0.9, (2.2, 0, 0))], W, H, sc, (0, cy), bg, bilinear, tex, edge=False)
    # soft video output: slight horizontal blur, like the console's anti-aliased output
    k = (np.roll(img, 1, 1) + 2 * img + np.roll(img, -1, 1)) / 4
    t = to_img(rgb555(k))
    hud(t, [("P1", 0, (240, 90, 80)), ("P2", 0, (90, 200, 120))], 204)
    t.resize((W * 3, H * 3), Image.NEAREST).save(path)


def model_sheet(chars, tex, path):
    W, H = 96, 120
    cols = 6
    sheet = Image.new("RGB", (W * cols, H * ((len(chars) * 3 + cols - 1) // cols)), (40, 42, 56))
    k = 0
    for c in chars:
        hgt = c["v"][:, 1].max()
        for yaw in (0.0, -0.7, math.pi):
            bg = grad_bg(W, H, (0.80, 0.85, 0.95), (0.58, 0.64, 0.80))
            im, _ = draw([(c, yaw, (0, 0, 0))], W, H, 100 / max(hgt, 3.0) * 0.9, (0.1, hgt / 2), bg, nearest, tex)
            sheet.paste(to_img(im), ((k % cols) * W, (k // cols) * H)); k += 1
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(path)


def before_after(chars, tex, path, picks=(0, 4, 8, 11)):
    W, H = 110, 130
    out = Image.new("RGB", (W * 2 * len(picks), H + 14), (40, 42, 56))
    for j, i in enumerate(picks):
        c = chars[i]; hgt = c["v"][:, 1].max()
        bg = grad_bg(W, H, (0.80, 0.85, 0.95), (0.58, 0.64, 0.80))
        R = rot(0.10, -0.6); v = c["v"] @ R.T
        a, _, _ = render(v, c["i"], np.ones((len(v), 3)), W, H, 110 / 3.6, (0.1, hgt / 2), bg, nearest, c["uv"], tex)
        b, _ = draw([(c, -0.6, (0, 0, 0))], W, H, 110 / 3.6, (0.1, hgt / 2), bg, nearest, tex)
        out.paste(to_img(a), (j * 2 * W, 14)); out.paste(to_img(b), (j * 2 * W + W, 14))
        pixel_text(out, (j * 2 * W + 4, 2), "before", (220, 220, 230), shadow=None)
        pixel_text(out, (j * 2 * W + W + 4, 2), "after", (255, 230, 120), shadow=None)
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(path)


def write_viewer(path, chars, tex_png):
    data = []
    for c in chars:
        data.append({
            "name": c["name"],
            "v": base64.b64encode(c["v"].astype(np.float32).tobytes()).decode(),
            "n": base64.b64encode(c["sn"].astype(np.float32).tobytes()).decode(),
            "uv": base64.b64encode(c["uv"].astype(np.float32).tobytes()).decode(),
            "i": base64.b64encode(c["i"].astype(np.uint16).tobytes()).decode(),
            "a": base64.b64encode(np.asarray(c.get("ao", np.ones(len(c["v"]))), np.float32).tobytes()).decode(),
            "count": int(c["i"].size), "h": float(c["v"][:, 1].max()),
        })
    tpl = open(os.path.join(HERE, "viewer_template.html")).read()
    html = tpl.replace("/*ROSTER*/null", json.dumps(data)).replace(
        "/*ATLAS*/''", json.dumps("data:image/png;base64," + base64.b64encode(tex_png).decode()))
    open(path, "w").write(html)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    g, img, chars = load(a.glb)
    tex = np.asarray(img, float) / 255
    buf = io.BytesIO(); img.save(buf, "PNG"); tex_png = buf.getvalue()
    finish(chars)
    for c in chars:
        assert len(c["v"]) < 65536
    write_glb(os.path.join(a.out, "Roster_retro.glb"), g, tex_png, chars)
    preview_ds(chars, tex, os.path.join(a.out, "preview_ds.png"))
    preview_n64(chars, tex, os.path.join(a.out, "preview_n64.png"))
    model_sheet(chars, tex, os.path.join(a.out, "model_sheet.png"))
    before_after(chars, tex, os.path.join(a.out, "before_after.png"))
    write_viewer(os.path.join(a.out, "viewer.html"), chars, tex_png)
    print("done:", ", ".join(sorted(os.listdir(a.out))))


if __name__ == "__main__":
    main()
