"""Wren - original roving-ranger fighter, angular painted-facet style.

Run: python3 fighters/wren.py   -> fighters/out/wren.*
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

COL = dict(
    skin=(0.93, 0.74, 0.58), hair=(0.40, 0.20, 0.34), hair_hi=(0.52, 0.28, 0.44),
    shirt=(0.88, 0.70, 0.28), vest=(0.50, 0.31, 0.20), vest_dk=(0.40, 0.24, 0.16),
    scarf=(0.88, 0.34, 0.22), belt=(0.30, 0.19, 0.13), brass=(0.92, 0.76, 0.36),
    pants=(0.34, 0.39, 0.54), boot=(0.40, 0.25, 0.17), boot_cuff=(0.62, 0.44, 0.30),
    sole=(0.18, 0.14, 0.12), glove=(0.36, 0.22, 0.15), wood=(0.68, 0.48, 0.30),
    iron=(0.50, 0.52, 0.58), white=(1, 1, 1),
)
HY = 2.72  # head centre


def head_profile():
    # (dy, half-width, half-depth, forward shift)
    return [(-0.40, 0.07, 0.06, 0.07), (-0.33, 0.17, 0.15, 0.06), (-0.22, 0.27, 0.25, 0.04),
            (-0.08, 0.33, 0.30, 0.02), (0.05, 0.345, 0.32, 0.0), (0.17, 0.34, 0.32, -0.01),
            (0.29, 0.30, 0.29, -0.02), (0.39, 0.21, 0.21, -0.03), (0.45, 0.07, 0.07, -0.03)]


def head_radius(dy):
    p = head_profile(); ys = [q[0] for q in p]
    return (np.interp(dy, ys, [q[1] for q in p]), np.interp(dy, ys, [q[2] for q in p]),
            np.interp(dy, ys, [q[3] for q in p]))


def build():
    m = kit.Mesh(); C = COL
    # ---------------- boots
    for s in (-1, 1):
        x = 0.21 * s
        m.loft([((x, 0.10, -0.15), (1, 0, 0), (0, 1, 0), 0.125, 0.10),
                ((x, 0.11, 0.02), (1, 0, 0), (0, 1, 0), 0.135, 0.11),
                ((x, 0.09, 0.20), (1, 0, 0), (0, 1, 0), 0.12, 0.08),
                ((x, 0.06, 0.32), (1, 0, 0), (0, 1, 0), 0.08, 0.05)], C["boot"], segs=6, phase=math.pi / 6)
        m.box((x, 0.02, 0.06), (0.25, 0.05, 0.52), C["sole"], taper=0.98)
        m.vloft([(0.10, 0.12, 0.12, -0.02), (0.36, 0.125, 0.12, -0.01), (0.50, 0.13, 0.13, 0.0)],
                C["boot"], center=(x, 0, 0), segs=7, caps=(False, False))
        m.vloft([(0.47, 0.15, 0.15, 0.0), (0.56, 0.16, 0.16, 0.0), (0.60, 0.14, 0.14, 0.0)],
                C["boot_cuff"], center=(x, 0, 0), segs=7)
    # ---------------- legs (thigh, knee, shin) in trousers
    for s in (-1, 1):
        m.tube([(0.17 * s, 1.42, 0.0), (0.19 * s, 1.10, 0.02), (0.20 * s, 0.84, 0.04),
                (0.21 * s, 0.56, 0.0)], [0.16, 0.145, 0.12, 0.115], C["pants"], segs=7)
        m.wedge((0.20 * s, 0.86, 0.13), (0.06, 0, 0), (0, 0.06, 0), (0.20 * s, 0.86, 0.17), C["pants"])
    # ---------------- hips, belt, torso
    m.vloft([(1.22, 0.24, 0.18, 0.0), (1.35, 0.31, 0.21, 0.0), (1.50, 0.31, 0.21, 0.0)], C["pants"], segs=8)
    m.vloft([(1.46, 0.325, 0.225, 0.0), (1.57, 0.325, 0.225, 0.0)], C["belt"], segs=8)
    m.box((0.0, 1.515, 0.225), (0.13, 0.11, 0.04), C["brass"])
    m.box((0.22, 1.40, 0.15), (0.10, 0.13, 0.08), C["belt"], R=rot_y(0.5))      # pouch
    m.box((-0.25, 1.40, 0.10), (0.09, 0.12, 0.08), C["belt"], R=rot_y(-0.7))
    m.vloft([(1.55, 0.30, 0.20, 0.0), (1.78, 0.31, 0.21, 0.01), (2.00, 0.35, 0.23, 0.02),
             (2.16, 0.33, 0.21, 0.0), (2.28, 0.22, 0.16, -0.01)], C["vest"], segs=8, grad=(0.82, 1.0))
    # shirt panel showing in the open vest (V shape)
    m.loft([((0, 1.68, 0.205), (1, 0, 0), (0, 0, 1), 0.03, 0.02),
            ((0, 1.90, 0.225), (1, 0, 0), (0, 0, 1), 0.10, 0.025),
            ((0, 2.14, 0.215), (1, 0, 0), (0, 0, 1), 0.16, 0.025)], C["shirt"], segs=6)
    # vest lapels
    for s in (-1, 1):
        m.wedge((0.11 * s, 2.06, 0.225), (0.05, 0, 0), (0, 0.10, 0), (0.05 * s, 1.80, 0.235), C["vest_dk"])
    # ---------------- scarf + tails
    m.vloft([(2.20, 0.22, 0.18, 0.01), (2.30, 0.21, 0.18, 0.02), (2.38, 0.17, 0.15, 0.02)], C["scarf"], segs=8)
    m.wedge((-0.12, 2.24, -0.12), (0.06, 0, 0.02), (0, 0.03, 0), (-0.24, 1.78, -0.30), C["scarf"])
    m.wedge((-0.05, 2.24, -0.15), (0.05, 0, 0.02), (0, 0.03, 0), (-0.10, 1.84, -0.36), C["scarf"])
    # ---------------- arms (A-pose, slight bend), sleeves, bracers, gloves
    hands = {}
    for s in (-1, 1):
        sh = np.array([0.37 * s, 2.15, 0.0]); el = np.array([0.52 * s, 1.80, 0.03])
        wr = np.array([0.60 * s, 1.50, 0.08])
        m.vloft([(-0.10, 0.15, 0.14, 0), (0.02, 0.16, 0.15, 0), (0.10, 0.11, 0.10, 0)],
                C["vest"], center=sh, segs=7)                                             # shoulder
        m.tube([sh, (sh + el) / 2, el], [0.115, 0.11, 0.095], C["shirt"], segs=7)          # sleeve
        m.tube([el, (el + wr) / 2, wr], [0.095, 0.10, 0.09], C["glove"], segs=7)           # bracer
        d = (wr - el) / np.linalg.norm(wr - el)
        palm = wr + d * 0.12
        m.tube([wr, palm, wr + d * 0.22], [0.085, 0.095, 0.05], C["glove"], segs=6, squash=0.75)
        m.wedge(wr + d * 0.07 + np.array([0, 0, 0.06]), (0.03, 0, 0), (0, 0.03, 0),
                wr + d * 0.13 + np.array([-0.03 * s, 0, 0.14]), C["glove"])               # thumb
        hands[s] = (palm, d)
    # ---------------- buckler on left forearm (+x), facing outward
    bc = np.array([0.76, 1.66, 0.06])
    m.loft([(bc + (-0.02, 0, 0), (0, 1, 0), (0, 0, 1), 0.27, 0.27),
            (bc + (0.03, 0, 0), (0, 1, 0), (0, 0, 1), 0.27, 0.27)], C["iron"], segs=10, phase=math.pi / 10)
    m.loft([(bc + (0.03, 0, 0), (0, 1, 0), (0, 0, 1), 0.23, 0.23),
            (bc + (0.06, 0, 0), (0, 1, 0), (0, 0, 1), 0.22, 0.22)], C["white"], segs=10, phase=math.pi / 10,
           uvmode="emblem", caps=(False, True))
    m.wedge(bc + (0.06, 0, 0), (0, 0.05, 0), (0, 0, 0.05), bc + (0.12, 0, 0), C["brass"])
    # ---------------- hammer in right hand (-x)
    palm, d = hands[-1]
    h0 = palm + np.array([0.0, 0.12, 0.03]); h1 = palm + np.array([0.02, -0.40, 0.10])
    m.tube([h1, palm, h0], [0.03, 0.032, 0.03], C["wood"], segs=5)
    m.box(h1 + np.array([0, -0.06, 0.0]), (0.13, 0.12, 0.28), C["iron"], R=rot_y(0.2))
    # ---------------- neck + head (face is painted into the atlas)
    m.vloft([(2.28, 0.10, 0.09, 0.0), (2.42, 0.10, 0.09, 0.01)], C["skin"], segs=6, caps=(False, False))
    m.vloft([(dy, a, b, dz) for (dy, a, b, dz) in head_profile()], C["white"], center=(0, HY, 0),
            segs=10, uvmode="face", grad=(0.97, 1.0))
    for s in (-1, 1):  # small rounded ears
        m.tube([(0.31 * s, HY - 0.03, -0.03), (0.36 * s, HY - 0.02, -0.04), (0.385 * s, HY - 0.02, -0.045)],
               [0.075, 0.07, 0.035], C["skin"], segs=6, squash=0.55)
    m.wedge((0, HY - 0.06, 0.315), (0.05, 0, 0), (0, 0.06, 0), (0, HY - 0.09, 0.365), C["skin"])  # nose
    # ---------------- hair: cap + angled spikes
    build_hair(m)
    return m


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def build_hair(m):
    C = COL; segs = 12
    rings = []
    for k, sfrac in enumerate(np.linspace(0, 1, 6)):
        pts = []
        for j in range(segs):
            th = 2 * math.pi * j / segs
            front = math.sin(th)                           # +1 at the face
            y_low = -0.06 + 0.22 * max(front, -0.2) - 0.18 * max(-front, 0)
            dy = y_low * (1 - sfrac) + 0.47 * sfrac
            a, b, dz = head_radius(dy)
            grow = 0.045 * (1 - sfrac ** 3)
            pts.append(np.array([math.cos(th) * (a + grow), HY + dy, dz + math.sin(th) * (b + grow)]))
        rings.append(pts)
    P = [p for r in rings for p in r]; tris = []
    for i in range(len(rings) - 1):
        for j in range(segs):
            p0, p1 = i * segs + j, i * segs + (j + 1) % segs
            tris += [(p0, p1, p0 + segs), (p1, p1 + segs, p0 + segs)]
    m.add(P, tris, C["hair"], np.array([0, HY - 0.05, -0.02]), grad=(0.80, 1.0))
    # swept fringe: spikes from the hairline down across the forehead, leaning right
    for i, x in enumerate((-0.24, -0.13, -0.02, 0.09, 0.20)):
        a, b, dz = head_radius(0.20)
        z = dz + b * math.sqrt(max(0, 1 - (x / a) ** 2)) + 0.02
        base = (x, HY + 0.22, z)
        tip = (x - 0.09, HY + 0.02 + 0.03 * (i % 2), z + 0.06)
        m.wedge(base, (0.065, 0, 0), (0, 0.05, -0.04), tip, C["hair_hi"] if i % 2 else C["hair"])
    # side locks over the ears and a crown tuft
    for s in (-1, 1):
        m.wedge((0.32 * s, HY + 0.12, 0.05), (0, 0.06, 0.03), (0.02, 0, 0.06), (0.38 * s, HY - 0.16, 0.10), C["hair"])
        m.wedge((0.30 * s, HY + 0.14, -0.14), (0, 0.06, 0.04), (0.02, 0, 0.06), (0.36 * s, HY - 0.12, -0.20), C["hair"])
    m.wedge((0.05, HY + 0.42, -0.04), (0.05, 0, 0.04), (0, 0.03, 0), (0.12, HY + 0.58, -0.10), C["hair_hi"])
    # back spikes + short ponytail
    for i, x in enumerate((-0.18, 0.0, 0.18)):
        m.wedge((x, HY + 0.10, -0.30), (0.07, 0, 0), (0, 0.06, 0.03), (x * 1.2, HY - 0.20, -0.40), C["hair"])
    m.tube([(0, HY - 0.02, -0.32), (0.02, HY - 0.20, -0.44), (0.05, HY - 0.42, -0.46)],
           [0.07, 0.06, 0.015], C["hair"], segs=5)


# ------------------------------------------------------------------ textures
def face_proj(V):
    s = 0.5 + V[:, 0] / 0.80
    t = 0.5 - (V[:, 1] - HY) / 0.80
    s = np.where(V[:, 2] < 0.02, np.where(V[:, 0] >= 0, 0.97, 0.03), s)   # back of head: plain skin
    return np.clip(s, 0.01, 0.99), np.clip(t, 0.01, 0.99)


def emblem_proj(V):
    bc = np.array([0.76, 1.66, 0.06])
    return 0.5 + (V[:, 2] - bc[2]) / 0.48, 0.5 - (V[:, 1] - bc[1]) / 0.48


def paint(img):
    d = ImageDraw.Draw(img)
    x0, y0, w, h = kit.FACE
    skin = tuple(int(c * 255) for c in COL["skin"])
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=skin)
    # soft painted shading: darker toward jaw and sides
    a = np.asarray(img).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    shade = 1 - 0.10 * ((xx - w / 2) / (w / 2)) ** 2 - 0.08 * np.clip((yy - h * 0.70) / (h * 0.3), 0, 1)
    a[y0:y0 + h, x0:x0 + w, :3] *= shade[..., None]
    img.paste(Image.fromarray(a.astype(np.uint8)))
    d = ImageDraw.Draw(img)
    cx, cy = x0 + w // 2, y0 + h // 2
    blush = (232, 150, 130)
    for s in (-1, 1):
        ex = cx + s * 22
        d.ellipse([ex - 9 + s * 3, cy + 16, ex + 9 + s * 3, cy + 22], fill=blush)
        # eye: white, iris, pupil, highlight, upper lid
        d.ellipse([ex - 7, cy - 10, ex + 7, cy + 9], fill=(250, 248, 240))
        d.ellipse([ex - 5 - s, cy - 7, ex + 4 - s, cy + 8], fill=(70, 120, 90))
        d.ellipse([ex - 3 - s, cy - 3, ex + 2 - s, cy + 5], fill=(25, 35, 30))
        d.rectangle([ex - 2 - s, cy - 4, ex - s, cy - 2], fill=(255, 255, 255))
        d.line([ex - 8, cy - 10, ex + 8, cy - 11 + s * 0], fill=(60, 34, 40), width=3)
        # angled brow
        d.polygon([(ex - 10 * s, cy - 18), (ex + 9 * s, cy - 22), (ex + 9 * s, cy - 18), (ex - 10 * s, cy - 15)],
                  fill=(84, 40, 64))
    # mouth: small confident smirk
    d.line([cx - 9, cy + 34, cx + 2, cy + 36, cx + 10, cy + 33], fill=(140, 60, 55), width=2)
    # emblem: wooden planks + brass four-point star
    ex0, ey0, ew, eh = kit.EMBLEM
    wood = np.array(COL["wood"]) * 255
    for i in range(4):
        tone = tuple(int(c) for c in wood * (0.92 + 0.08 * (i % 2)))
        d.rectangle([ex0, ey0 + i * 16, ex0 + ew - 1, ey0 + i * 16 + 15], fill=tone)
        d.line([ex0, ey0 + i * 16, ex0 + ew, ey0 + i * 16], fill=tuple(int(c * 0.7) for c in wood), width=1)
    c2 = (ex0 + ew / 2, ey0 + eh / 2)
    star = []
    for k in range(8):
        r = 26 if k % 2 == 0 else 8
        ang = -math.pi / 2 + k * math.pi / 4
        star.append((c2[0] + r * math.cos(ang), c2[1] + r * math.sin(ang)))
    d.polygon(star, fill=tuple(int(c * 255) for c in COL["brass"]), outline=(120, 90, 40))
    return img


def main():
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    m = build()
    atlas = kit.finish_atlas(paint(kit.new_atlas()))
    ch = m.build("Wren", face_proj=face_proj, emblem_proj=emblem_proj)
    print("Wren:", len(ch["i"]), "triangles")
    import preview
    preview.export(ch, atlas, out, "wren")


if __name__ == "__main__":
    main()
