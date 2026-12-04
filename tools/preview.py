#!/usr/bin/env python3
"""Render the generated maps and sprites to PNGs (preview/) for a quick visual check."""
import os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHADES = [(224, 248, 208), (136, 192, 112), (52, 104, 86), (8, 24, 32)]

src = open(os.path.join(ROOT, 'src', 'assets.c')).read()
def arr(name):
    body = re.search(r'%s\[\d+\] = \{(.*?)\};' % name, src, re.S).group(1)
    return [int(x, 16) for x in re.findall(r'0x[0-9A-F]+', body)]

def decode(data):
    tiles = []
    for t in range(len(data) // 16):
        px = []
        for r in range(8):
            lo, hi = data[t*16 + r*2], data[t*16 + r*2 + 1]
            px.append([((lo >> (7-i)) & 1) | (((hi >> (7-i)) & 1) << 1) for i in range(8)])
        tiles.append(px)
    return tiles

bg = decode(arr('bg_tile_data'))
spr = decode(arr('spr_tile_data'))
os.makedirs(os.path.join(ROOT, 'preview'), exist_ok=True)

def draw_tile(img, tile, x0, y0, transparent=False):
    for y in range(8):
        for x in range(8):
            c = tile[y][x]
            if transparent and c == 0:
                continue
            img.putpixel((x0+x, y0+y), SHADES[c])

for name in ['stage_map', 'title_map']:
    m = arr(name)
    img = Image.new('RGB', (160, 144))
    for i, t in enumerate(m):
        draw_tile(img, bg[t], (i % 20) * 8, (i // 20) * 8)
    if name == 'stage_map':
        # two fighters standing on the stage
        for (fx, base) in [(48, 0), (112, 28)]:
            for k, (dx, dy) in enumerate([(0, 0), (0, 8), (8, 0), (8, 8)]):
                draw_tile(img, spr[base + k], fx - 8 + dx, 104 - 16 + dy, True)
    img.resize((480, 432), Image.NEAREST).save(os.path.join(ROOT, 'preview', name + '.png'))

# sprite sheet: 16x16 frames (groups of 4 tiles) in rows of 7
n = len(spr) // 4
img = Image.new('RGB', (7 * 18, ((n + 6) // 7) * 18), (255, 255, 255))
for f in range(n):
    x0, y0 = (f % 7) * 18 + 1, (f // 7) * 18 + 1
    for k, (dx, dy) in enumerate([(0, 0), (0, 8), (8, 0), (8, 8)]):
        draw_tile(img, spr[f*4 + k], x0 + dx, y0 + dy)
img.resize((img.width * 4, img.height * 4), Image.NEAREST).save(os.path.join(ROOT, 'preview', 'sprites.png'))
print('wrote preview/')
