#!/usr/bin/env python3
"""The picture (256x128) and sound (under 3 seconds) of the 3DS HOME Menu banner, made from the game's own art and title song."""
import os, subprocess
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)) + '/../'
S = Image.open(H + 'phone/site/data/icons.webp').convert('RGBA')
pic = lambda i, n: S.crop((i % 10 * 192, i // 10 * 192, i % 10 * 192 + 192, i // 10 * 192 + 192)).resize((n, n), Image.LANCZOS)
K = 4; W, T = 256 * K, 128 * K
im = Image.new('RGBA', (W, T))
def lay(p, x, y, glow, r):                                        # everything gets a soft edge, so it reads on any menu background
    global im
    g = Image.new('RGBA', (W, T)); g.paste(glow, (x, y), p); im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(r)))
    q = Image.new('RGBA', (W, T)); q.alpha_composite(p, (x, y)); im = Image.alpha_composite(im, q)
lay(pic(42, 440), 292, 8, (90, 190, 255, 255), 14)
lay(pic(51, 300), 590, 0, (3, 6, 24, 220), 8)
logo = Image.open(H + 'phone/site/data/logo.webp').convert('RGBA'); logo = logo.crop(logo.getbbox()); w = 960; logo = logo.resize((w, logo.height * w // logo.width), Image.LANCZOS)
lay(logo, (W - w) // 2, T - logo.height - 24, (3, 6, 24, 255), 9)
im.resize((256, 128), Image.LANCZOS).save(H + '3ds/gen/banner.png')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', H + '3ds/gen/romfs/title.ogg', '-t', '2.9', '-af', 'afade=t=in:d=0.03,afade=t=out:st=1.9:d=1', '-ac', '2', '-ar', '32000', '-c:a', 'pcm_s16le', H + '3ds/gen/banner.wav'], check=True)
