"""Build "Bodge", an original low-poly late-90s-console-style character.

Outputs (next to this script):
  bodge.glb   - glTF binary, vertex colours, unlit material
  bodge.obj   - Wavefront OBJ with vertex colours (v x y z r g b)
  preview.png - software-rendered preview (gouraud, low-res, upscaled)
  viewer.html - self-contained WebGL viewer (drag to rotate)

Run: python3 model/build_bodge.py   (needs numpy, Pillow)
"""
import base64
import json
import math
import os
import struct

import numpy as np
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))

# Slightly washed-out, matte palette
C = {
    "skin": (0.98, 0.78, 0.62),
    "cheek": (0.96, 0.60, 0.52),
    "beanie": (0.36, 0.66, 0.38),
    "beanie_rib": (0.28, 0.54, 0.31),
    "pom": (0.98, 0.86, 0.36),
    "goggle_band": (0.42, 0.30, 0.22),
    "goggle_rim": (0.78, 0.66, 0.36),
    "goggle_lens": (0.55, 0.80, 0.88),
    "suit": (0.26, 0.62, 0.66),
    "suit_dark": (0.20, 0.50, 0.54),
    "belt": (0.92, 0.52, 0.22),
    "buckle": (0.85, 0.85, 0.80),
    "glove": (0.95, 0.66, 0.28),
    "boot": (0.55, 0.56, 0.60),
    "sole": (0.22, 0.22, 0.25),
    "pack": (0.70, 0.40, 0.30),
    "antenna": (0.40, 0.40, 0.44),
    "bulb": (0.98, 0.40, 0.36),
    "eye_white": (0.98, 0.98, 0.96),
    "eye": (0.18, 0.28, 0.20),
    "nose": (0.96, 0.66, 0.54),
    "mouth": (0.55, 0.25, 0.22),
    "hair": (0.80, 0.42, 0.20),
}

parts = []  # (verts Nx3, normals Nx3, colors Nx3, tris Mx3)


def rot(rx=0.0, ry=0.0, rz=0.0):
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def add(v, n, tris, color, pos=(0, 0, 0), R=None, shade=None):
    v = np.asarray(v, float)
    n = np.asarray(n, float)
    if R is not None:
        v = v @ R.T
        n = n @ R.T
    v = v + np.asarray(pos, float)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    col = np.tile(np.asarray(color, float), (len(v), 1))
    if shade is not None:
        col = shade(v, n, col)
    parts.append((v, n, col, np.asarray(tris, int)))


def ellipsoid(r, color, pos, segs=10, rings=7, R=None, shade=None):
    rx, ry, rz = r
    v, n, t = [], [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(segs):
            ph = 2 * math.pi * j / segs
            x, y, z = math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)
            v.append((x * rx, y * ry, z * rz))
            n.append((x / rx, y / ry, z / rz))
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            c, d = a + segs, b + segs
            if i != 0:
                t.append((a, b, c))
            if i != rings - 1:
                t.append((b, d, c))
    add(v, n, t, color, pos, R, shade)


def frustum(r0, r1, h, color, pos, segs=10, R=None, caps=True, sx=1.0, sz=1.0):
    """Tapered cylinder along +Y from y=0 (radius r0) to y=h (radius r1)."""
    v, n, t = [], [], []
    slope = (r0 - r1) / h
    for k, (y, r) in enumerate(((0, r0), (h, r1))):
        for j in range(segs):
            ph = 2 * math.pi * j / segs
            c, s = math.cos(ph), math.sin(ph)
            v.append((c * r * sx, y, s * r * sz))
            n.append((c / sx, slope, s / sz))
    for j in range(segs):
        a, b = j, (j + 1) % segs
        t.append((a, b, a + segs))
        t.append((b, b + segs, a + segs))
    if caps:
        for k, (y, r, ny) in enumerate(((0, r0, -1), (h, r1, 1))):
            base = len(v)
            v.append((0, y, 0))
            n.append((0, ny, 0))
            for j in range(segs):
                ph = 2 * math.pi * j / segs
                v.append((math.cos(ph) * r * sx, y, math.sin(ph) * r * sz))
                n.append((0, ny, 0))
            for j in range(segs):
                a, b = base + 1 + j, base + 1 + (j + 1) % segs
                t.append((base, b, a) if ny > 0 else (base, a, b))
    add(v, n, t, color, pos, R)


def box(size, color, pos, R=None):
    sx, sy, sz = (s / 2 for s in size)
    v, n, t = [], [], []
    faces = [
        ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
        ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
        ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
        ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
        ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
        ((0, 0, -1), (0, 1, 0), (1, 0, 0)),
    ]
    for nn, u, w in faces:
        nn, u, w = map(np.array, (nn, u, w))
        base = len(v)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = nn + a * u + b * w
            v.append((p[0] * sx, p[1] * sy, p[2] * sz))
            n.append(tuple(nn))
        t += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    add(v, n, t, color, pos, R)


def baked(v, n, col):
    """Painted-in shading: lighter on top, darker underneath."""
    k = 0.82 + 0.18 * n[:, 1:2]
    return np.clip(col * k, 0, 1)


# ---------------------------------------------------------------- body
HEAD_Y = 2.02
# Boots (big blocky) with darker soles
for side in (-1, 1):
    x = 0.26 * side
    box((0.36, 0.10, 0.56), C["sole"], (x, 0.05, 0.06))
    box((0.34, 0.22, 0.50), C["boot"], (x, 0.20, 0.05))
    ellipsoid((0.17, 0.12, 0.16), C["boot"], (x, 0.24, 0.22), segs=8, rings=5)
    # short legs
    frustum(0.15, 0.17, 0.42, C["suit"], (x, 0.30, 0), segs=8)

# Barrel torso (jumpsuit)
ellipsoid((0.50, 0.52, 0.44), C["suit"], (0, 1.08, 0), segs=12, rings=8, shade=baked)
# Collar
frustum(0.30, 0.22, 0.10, C["suit_dark"], (0, 1.52, 0), segs=10)
# Chest pocket + zip
box((0.18, 0.14, 0.04), C["suit_dark"], (0.18, 1.24, 0.40), R=rot(ry=-0.35))
box((0.03, 0.55, 0.03), C["buckle"], (0, 1.18, 0.445))
# Tool belt with buckle and pouches
frustum(0.51, 0.51, 0.14, C["belt"], (0, 0.82, 0), segs=12, sx=1.0, sz=0.88)
box((0.16, 0.14, 0.05), C["buckle"], (0, 0.89, 0.45))
for side in (-1, 1):
    box((0.16, 0.18, 0.12), C["belt"], (0.40 * side, 0.82, 0.22), R=rot(ry=0.6 * side))

# Arms (short, angled out) with big gloves
for side in (-1, 1):
    ang = -side * 2.70                      # arm hangs down and slightly outward
    R = rot(rz=ang)
    dx, dy = -math.sin(ang), math.cos(ang)  # arm direction
    sx0, sy0, L = 0.44 * side, 1.40, 0.44
    ellipsoid((0.17, 0.17, 0.17), C["suit"], (sx0, sy0, 0), segs=8, rings=6, shade=baked)  # shoulder
    frustum(0.14, 0.12, L, C["suit"], (sx0, sy0, 0), segs=8, R=R)
    hx, hy = sx0 + dx * L, sy0 + dy * L
    frustum(0.16, 0.17, 0.09, C["glove"], (hx, hy, 0), segs=8, R=R)  # rolled cuff
    gx, gy = hx + dx * 0.20, hy + dy * 0.20
    ellipsoid((0.16, 0.17, 0.15), C["glove"], (gx, gy, 0.02), segs=8, rings=6, shade=baked)  # mitt
    ellipsoid((0.07, 0.09, 0.07), C["glove"], (gx - 0.06 * side, gy + 0.03, 0.12), segs=6, rings=4)  # thumb

# Backpack with antenna
box((0.56, 0.52, 0.22), C["pack"], (0, 1.12, -0.48))
box((0.40, 0.16, 0.08), C["belt"], (0, 0.98, -0.62))
frustum(0.025, 0.02, 0.62, C["antenna"], (0.18, 1.34, -0.50), segs=5, caps=False)
ellipsoid((0.07, 0.07, 0.07), C["bulb"], (0.18, 2.00, -0.50), segs=6, rings=4)

# ---------------------------------------------------------------- head
ellipsoid((0.56, 0.52, 0.52), C["skin"], (0, HEAD_Y, 0), segs=14, rings=10, shade=baked)
for side in (-1, 1):
    ellipsoid((0.10, 0.14, 0.08), C["skin"], (0.54 * side, HEAD_Y - 0.02, 0), segs=6, rings=4)  # ears
    ellipsoid((0.10, 0.06, 0.03), C["cheek"], (0.30 * side, HEAD_Y - 0.14, 0.44), segs=8, rings=4)
    # painted eyes: white oval + dark pupil
    ellipsoid((0.085, 0.12, 0.03), C["eye_white"], (0.17 * side, HEAD_Y + 0.04, 0.49),
              segs=8, rings=5, R=rot(ry=0.32 * side))
    ellipsoid((0.05, 0.08, 0.03), C["eye"], (0.17 * side, HEAD_Y + 0.02, 0.515),
              segs=8, rings=5, R=rot(ry=0.32 * side))
    # scruffy side hair tufts poking out of beanie
    ellipsoid((0.10, 0.12, 0.10), C["hair"], (0.46 * side, HEAD_Y + 0.12, 0.10), segs=6, rings=4)
# small button nose and grin
ellipsoid((0.07, 0.06, 0.06), C["nose"], (0, HEAD_Y - 0.06, 0.53), segs=8, rings=5)
box((0.18, 0.03, 0.03), C["mouth"], (0, HEAD_Y - 0.22, 0.475), R=rot(rx=-0.35))

# Knit beanie: brim ring + slouchy dome + pom-pom
frustum(0.585, 0.575, 0.16, C["beanie_rib"], (0, HEAD_Y + 0.16, 0), segs=14)
ellipsoid((0.56, 0.50, 0.54), C["beanie"], (0, HEAD_Y + 0.30, -0.02), segs=14, rings=8, shade=baked)
ellipsoid((0.16, 0.15, 0.16), C["pom"], (0.04, HEAD_Y + 0.84, -0.06), segs=8, rings=6)

# Goggles pushed up on the beanie
frustum(0.60, 0.59, 0.07, C["goggle_band"], (0, HEAD_Y + 0.36, -0.01), segs=14, caps=False)
for side in (-1, 1):
    Rg = rot(rx=math.pi / 2 - 0.15, rz=0, ry=0.30 * side)
    frustum(0.14, 0.13, 0.08, C["goggle_rim"], (0.20 * side, HEAD_Y + 0.40, 0.50), segs=10, R=Rg)
    ellipsoid((0.11, 0.02, 0.11), C["goggle_lens"], (0.20 * side + 0.02 * side, HEAD_Y + 0.41, 0.585),
              segs=10, rings=3, R=Rg)

# ---------------------------------------------------------------- merge
V, N, COL, T = [], [], [], []
off = 0
for v, n, c, t in parts:
    V.append(v); N.append(n); COL.append(c); T.append(t + off)
    off += len(v)
V = np.concatenate(V).astype(np.float32)
N = np.concatenate(N).astype(np.float32)
COL = np.concatenate(COL).astype(np.float32)
T = np.concatenate(T).astype(np.uint32)

# slight wash-out, like a late-90s console's output
COL = np.clip(COL * 0.92 + 0.06, 0, 1).astype(np.float32)
print(f"vertices: {len(V)}  triangles: {len(T)}")


# ---------------------------------------------------------------- GLB
def write_glb(path):
    blobs = [V.tobytes(), N.tobytes(), COL.tobytes(), T.tobytes()]
    offsets, buf = [], b""
    for b in blobs:
        offsets.append(len(buf))
        buf += b + b"\0" * ((4 - len(b) % 4) % 4)
    gltf = {
        "asset": {"version": "2.0", "generator": "build_bodge.py"},
        "extensionsUsed": ["KHR_materials_unlit"],
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "Bodge"}],
        "materials": [{
            "name": "matte",
            "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1},
            "extensions": {"KHR_materials_unlit": {}},
        }],
        "meshes": [{"name": "Bodge", "primitives": [{
            "attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
            "indices": 3, "material": 0}]}],
        "buffers": [{"byteLength": len(buf)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": offsets[0], "byteLength": len(blobs[0]), "target": 34962},
            {"buffer": 0, "byteOffset": offsets[1], "byteLength": len(blobs[1]), "target": 34962},
            {"buffer": 0, "byteOffset": offsets[2], "byteLength": len(blobs[2]), "target": 34962},
            {"buffer": 0, "byteOffset": offsets[3], "byteLength": len(blobs[3]), "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(V), "type": "VEC3",
             "min": V.min(0).tolist(), "max": V.max(0).tolist()},
            {"bufferView": 1, "componentType": 5126, "count": len(N), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": len(COL), "type": "VEC3"},
            {"bufferView": 3, "componentType": 5125, "count": T.size, "type": "SCALAR"},
        ],
    }
    js = json.dumps(gltf).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(buf), 0x004E4942) + buf)


def write_obj(path):
    with open(path, "w") as f:
        f.write("# Bodge - original low-poly character (vertex colours)\no Bodge\n")
        for p, c in zip(V, COL):
            f.write(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f} {c[0]:.3f} {c[1]:.3f} {c[2]:.3f}\n")
        for n in N:
            f.write(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
        f.write("s 1\n")
        for a, b, c in T + 1:
            f.write(f"f {a}//{a} {b}//{b} {c}//{c}\n")


# ---------------------------------------------------------------- preview
def shade_vertices(yaw):
    R = rot(ry=yaw, rx=0.12)
    v = V @ R.T
    n = N @ R.T
    light = np.array([-0.45, 0.75, 0.6]); light /= np.linalg.norm(light)
    lam = np.clip(n @ light, 0, 1)[:, None]
    return v, np.clip(COL * (0.62 + 0.45 * lam), 0, 1)


def render(yaw, W=200, H=240):
    v, col = shade_vertices(yaw)
    cy = 1.45
    scale = H / 3.5
    sx = W / 2 + v[:, 0] * scale
    sy = H / 2 - (v[:, 1] - cy) * scale
    z = v[:, 2]
    img = np.zeros((H, W, 3), float)
    yy = np.linspace(0, 1, H)[:, None, None]
    img[:] = np.array([0.80, 0.86, 0.92]) * (1 - yy) + np.array([0.62, 0.70, 0.80]) * yy
    zb = np.full((H, W), -1e9)
    for a, b, c in T:
        x0, x1, x2 = sx[a], sx[b], sx[c]
        y0, y1, y2 = sy[a], sy[b], sy[c]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        minx, maxx = int(max(0, math.floor(min(x0, x1, x2)))), int(min(W - 1, math.ceil(max(x0, x1, x2))))
        miny, maxy = int(max(0, math.floor(min(y0, y1, y2)))), int(min(H - 1, math.ceil(max(y0, y1, y2))))
        if minx > maxx or miny > maxy:
            continue
        px, py = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
        w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area
        w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area
        w2 = 1 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any():
            continue
        zz = w0 * z[a] + w1 * z[b] + w2 * z[c]
        sub = zb[miny:maxy + 1, minx:maxx + 1]
        m &= zz > sub
        sub[m] = zz[m]
        cc = w0[..., None] * col[a] + w1[..., None] * col[b] + w2[..., None] * col[c]
        img[miny:maxy + 1, minx:maxx + 1][m] = cc[m]
    # 15-bit colour quantisation for the retro look
    img = np.round(img * 31) / 31
    return Image.fromarray((img * 255).astype(np.uint8))


def write_viewer(path):
    data = {
        "v": base64.b64encode(V.tobytes()).decode(),
        "n": base64.b64encode(N.tobytes()).decode(),
        "c": base64.b64encode(COL.tobytes()).decode(),
        "t": base64.b64encode(T.astype(np.uint16).tobytes()).decode(),
        "count": int(T.size),
    }
    tpl = open(os.path.join(OUT, "viewer_template.html")).read()
    open(path, "w").write(tpl.replace("/*MESH*/null", json.dumps(data)))


if __name__ == "__main__":
    assert len(V) < 65536
    write_glb(os.path.join(OUT, "bodge.glb"))
    write_obj(os.path.join(OUT, "bodge.obj"))
    views = [render(y) for y in (0.35, 0.0, -1.2, math.pi)]
    sheet = Image.new("RGB", (200 * 4, 240))
    for i, im in enumerate(views):
        sheet.paste(im, (200 * i, 0))
    sheet.resize((200 * 4 * 2, 240 * 2), Image.NEAREST).save(os.path.join(OUT, "preview.png"))
    write_viewer(os.path.join(OUT, "viewer.html"))
    print("wrote bodge.glb, bodge.obj, preview.png, viewer.html")
