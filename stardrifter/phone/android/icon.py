"""The app icon, from the game's own rendered pictures."""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
S = Image.open(H + '/../site/data/icons.webp').convert('RGBA')
pic = lambda i, n: S.crop((i % 10 * 192, i // 10 * 192, i % 10 * 192 + 192, i // 10 * 192 + 192)).resize((n, n), Image.LANCZOS)
N = 432
y, x = np.mgrid[0:N, 0:N] / N
r = np.random.RandomState(5)
b = np.array([7, 10, 34.])[None, None] + np.exp(-((x - .85) ** 2 + (y - .15) ** 2) * 7)[..., None] * [120, 40, 110] + np.exp(-((x - .1) ** 2 + (y - .95) ** 2) * 6)[..., None] * [10, 70, 130]
back = Image.fromarray(np.uint8(b.clip(0, 255)))
d = ImageDraw.Draw(back)
for _ in range(70):
    a, c, k = *r.uniform(0, N, 2), r.uniform(.6, 2.2)
    d.ellipse((a - k, c - k, a + k, c + k), fill=(235, 240, 255))
front = Image.new('RGBA', (N, N))
planet = pic(42, 268)
glow = Image.new('RGBA', (N, N)); glow.paste((90, 190, 255, 255), (74, 96), planet); front = Image.alpha_composite(front, glow.filter(ImageFilter.GaussianBlur(13)))
front.alpha_composite(planet, (74, 96))
ship = pic(51, 186)
sh = Image.new('RGBA', (N, N)); sh.paste((3, 6, 24, 190), (166, 98), ship); front = Image.alpha_composite(front, sh.filter(ImageFilter.GaussianBlur(7)))
front.alpha_composite(ship, (170, 84))
o = H + '/res/mipmap-xxxhdpi/'
back.save(o + 'icon_back.png'); front.save(o + 'icon_front.png')
full = Image.alpha_composite(back.convert('RGBA'), front).crop((72, 72, 360, 360)).resize((192, 192), Image.LANCZOS)
m = Image.new('L', (768, 768)); ImageDraw.Draw(m).rounded_rectangle((8, 8, 760, 760), 170, fill=255)
full.putalpha(m.resize((192, 192), Image.LANCZOS)); full.save(o + 'icon.png')
