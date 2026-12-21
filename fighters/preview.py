"""Export one fighter: GLB, turnaround sheet (console + DS looks), face close-up, viewer."""
import io
import json
import math
import os
import struct
import sys

import numpy as np
from PIL import Image

import kit
from kit import rp
from raster import grad_bg, nearest  # roster/raster.py via kit's sys.path


def export(ch, atlas, out, slug):
    tex = np.asarray(atlas, float) / 255
    buf = io.BytesIO(); atlas.save(buf, "PNG"); png = buf.getvalue()
    g = {"asset": {"generator": "fighters/kit.py"}}
    rp.write_glb(os.path.join(out, f"{slug}.glb"), g, png, [ch])
    atlas.resize((512, 512), Image.NEAREST).save(os.path.join(out, f"{slug}_atlas.png"))
    hgt = ch["v"][:, 1].max()

    # turnaround: console look (filtered, no outline) top row, DS look bottom row
    W, H = 150, 190
    yaws = (0.0, -0.6, -math.pi / 2, math.pi, 0.75)
    sheet = Image.new("RGB", (W * len(yaws), H * 2), (255, 255, 255))
    for row, (samp, edge, bgc) in enumerate(((rp.bilinear, False, ((1, 1, 1), (0.95, 0.95, 0.97))),
                                             (nearest, True,
                                              ((0.62, 0.76, 0.96), (0.86, 0.91, 0.99))))):
        for k, yaw in enumerate(yaws):
            bg = grad_bg(W, H, *bgc)
            im, _ = rp.draw([(ch, yaw, (0, 0, 0))], W, H, 170 / max(hgt, 3.0) * 0.95, (0.12, hgt / 2 + 0.02),
                            bg, samp, tex, edge=edge)
            sheet.paste(rp.to_img(im), (k * W, row * H))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.BILINEAR).save(os.path.join(out, f"{slug}_sheet.png"))

    # face close-up, console look
    W2 = H2 = 220
    im, _ = rp.draw([(ch, -0.35, (0, 0, 0))], W2, H2, 230, (0.03, hgt - 0.50),
                    grad_bg(W2, H2, (1, 1, 1), (0.94, 0.94, 0.97)), rp.bilinear, tex, edge=False)
    rp.to_img(im).resize((W2 * 2, H2 * 2), Image.BILINEAR).save(os.path.join(out, f"{slug}_face.png"))

    rp.write_viewer(os.path.join(out, f"{slug}_viewer.html"), [ch], png)
