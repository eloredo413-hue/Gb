#!/usr/bin/env python3
"""Generate every asset for one console:  build.py ds|3ds   (needs numpy, Pillow, ffmpeg for 3ds)"""
import os
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import audio
import models
import planets
import textures as T
from core import *

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FLORA = [('tree_round', 'tree_pine', 'bell_flower'), ('cactus', 'spine_bloom', 'bones'), ('ice_spike', 'snow_pine', 'frost_bloom'),
         ('mush_big', 'mush_cluster', 'glow_bulb'), ('vent', 'char_tree', 'ember_bloom'), ('palm', 'coral', 'tide_bloom')]


def quant(img, n, dither=True):
    """(H,W,3) float -> palette 555 (n,), indices"""
    im = Image.fromarray(np.uint8(np.clip(img, 0, 1) * 255))
    p = im.quantize(n, method=Image.Quantize.MEDIANCUT, kmeans=2, dither=Image.Dither.NONE)
    if dither:
        p = im.quantize(palette=p, dither=Image.Dither.FLOYDSTEINBERG)
    pal = np.array(p.getpalette()[:n * 3] + [0] * (n * 3 - len(p.getpalette()[:n * 3]))).reshape(-1, 3) / 255
    return to555(pal), np.asarray(p).astype(np.uint8)


def hud_icon(kind, n):
    """The two icons that must read at 14 pixels are drawn flat, with bold facets"""
    B = n * 4
    y, x = (np.mgrid[0:B, 0:B] + .5) / B * 2 - 1
    if kind == 'heart':
        X, Y = np.abs(x) * 1.18, -y * 1.12 + .02
        d = np.where(X + Y > .92 * 1, np.hypot(X - .5, Y - .42) - .55, np.maximum(X - Y * .92 - .9 + .0, np.where(Y > .42, np.hypot(X - .5, Y - .42) - .55, -1)))
        d = np.minimum(np.hypot(X - .5, Y - .38) - .5, np.maximum((X - Y) / 1.414 - .59, np.maximum(Y - .38, X - 1)))
        col = lerp(rgb('ff6a86'), rgb('c01c4c'), np.clip((y + .5) * .75, 0, 1)[..., None])
        hl = np.hypot(x + .42, y + .4) < .2
        col = np.where(hl[..., None], rgb('ffd8e0'), col)
    else:
        X, Y = np.abs(x) * 1.25, y * 1.02
        d = np.maximum(X * .82 + np.abs(Y) * .62 - .62 + .0, X - .78)
        shade = np.where(Y < -.25 + X * .3, .95, np.where(x < -.28, .72, np.where(x < .22, .55, .22)))
        shade = np.where((x < -.05) & (Y < -.25 + X * .3), 1.15, shade)
        col = lerp(rgb('0e6ab0'), rgb('8af4ff'), shade[..., None]).clip(0, 1)
    a = (d < 0).astype(float)
    col = np.where((d > -.12)[..., None], col * .45, col)
    im = np.concatenate([col * a[..., None], a[..., None]], -1).reshape(n, 4, n, 4, 4).mean((1, 3))
    im[..., :3] /= np.maximum(im[..., 3:], 1e-3)
    return im


def ds_tex(w, h, fmt, pal, px):
    """fmt is the hardware texture format number"""
    pal = np.asarray(pal, '<u2')
    px = np.asarray(px, np.uint8).tobytes()
    px += b'\0' * (-len(px) % 4)
    pb = pal.tobytes()
    pb += b'\0' * (-len(pb) % 4)
    return struct.pack('<HHHHI', w, h, fmt, len(pal), len(px)) + pb + px


def keyed(img, mask, n=256):
    """palette image where index 0 is transparent"""
    pal, idx = quant(np.where(mask[..., None] > .5, img, img[mask > .5].mean(0)), n - 1)
    return np.concatenate([[0x7c1f], pal]), np.where(mask > .5, idx.astype(int) + 1, 0)


def font_atlas(s):
    """both fonts in one 256x128 sheet (times s). small: 21 columns of 12x12, big: 15 columns of 17x17 from y=60"""
    im = Image.new('L', (256 * s, 128 * s))
    d = ImageDraw.Draw(im)
    adv = [[], []]
    p0, p1 = T.FONTS[0][0], T.FONTS[1][0]
    f = [ImageFont.truetype(p0, 10 * s), ImageFont.truetype(p1, 15 * s)]
    g = [ImageFont.truetype(p0, 10 * 8), ImageFont.truetype(p1, 15 * 8)]
    if s == 1:
        d.fontmode = 'L'
    for i in range(95):
        c = chr(32 + i)
        d.text(((i % 21 * 12 + 1) * s, (i // 21 * 12 + 9) * s), c, font=f[0], fill=255, anchor='ls')
        adv[0].append(int(round(g[0].getlength(c) / 8 + .3)))
    for i in range(60):
        c = chr(32 + i)
        d.text(((i % 15 * 17 + 1) * s, (60 + i // 15 * 17 + 14) * s), c, font=f[1], fill=255, anchor='ls')
        adv[1].append(int(round(g[1].getlength(c) / 8 + .4)))
    a = np.asarray(im) / 255.
    if s == 1:
        a = np.clip(a * 1.35, 0, 1) ** .8
    return a, adv


def logo(s):
    """256x64 title art"""
    k = 4
    W, H = 256 * k, 64 * k
    f = ImageFont.truetype(T.FONTS[1][0], 35 * k)
    msk = Image.new('L', (W, H))
    d = ImageDraw.Draw(msk)
    txt = 'STARDRIFTER'
    x = 128 * k - sum(d.textlength(c, font=f) - 1.2 * k for c in txt) / 2
    for i, c in enumerate(txt):
        d.text((x, 45 * k - 5 * k * np.sin(i / 10 * np.pi)), c, font=f, fill=255, anchor='ls')
        x += d.textlength(c, font=f) - 1.2 * k
    m = np.asarray(msk) / 255.
    grow = lambda r: np.asarray(msk.filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(k * .3))) / 255.
    y = np.mgrid[0:H, 0:W][0] / H
    top = lerp(rgb('fff6c8'), rgb('ffb030'), smooth(.2, .48, y)[..., None])
    bot = lerp(rgb('ff6a3a'), rgb('d0307a'), smooth(.45, .75, y)[..., None])
    face = np.where((y < .47)[..., None], top, bot)
    o1, o2 = grow(5), grow(11)
    img = lerp(np.zeros((H, W, 3)) + rgb('2b1a66'), rgb('ffffff'), (np.roll(o1, 0))[..., None])
    img = lerp(img, face, m[..., None])
    a = o2
    sw = Image.new('RGBA', (W, H))             # orbit swoosh with a little planet
    d = ImageDraw.Draw(sw)
    d.arc([10 * k, 30 * k, 246 * k, 62 * k], 8, 172, fill=(110, 230, 255, 255), width=3 * k)
    d.ellipse([204 * k, 47 * k, 219 * k, 62 * k], fill=(43, 26, 102, 255))
    d.ellipse([206 * k, 49 * k, 217 * k, 60 * k], fill=(120, 220, 110, 255))
    d.ellipse([208 * k, 50 * k, 213 * k, 54 * k], fill=(220, 255, 200, 255))
    q = np.asarray(sw) / 255.
    under = q[..., 3] * (1 - a)
    img = lerp(img, q[..., :3], under[..., None])
    a = np.clip(a + under, 0, 1)
    n = k // s
    red = lambda z: z.reshape(H // n, n, W // n, n, -1).mean((1, 3)).squeeze()
    pa = red(a)
    return np.clip(red(img * a[..., None]) / np.maximum(pa, 1e-4)[..., None], 0, 1), pa


def globe_icon(eq, size, sun=(-.5, .6, .62)):
    n = size * 3
    y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2.2 - 1.1
    r = np.hypot(x, y)
    z = np.sqrt(np.maximum(1 - r * r, 0))
    d = np.stack([x, -y, z], -1) @ rot_y(2.2)
    u = (np.arctan2(d[..., 2], d[..., 0]) / (2 * np.pi)) % 1
    v = np.arccos(np.clip(d[..., 1], -1, 1)) / np.pi
    H, W = eq.shape[:2]
    c = eq[(v * (H - 1)).astype(int), (u * (W - 1)).astype(int)]
    l = np.clip(np.stack([x, -y, z], -1) @ norm(sun), 0, 1)[..., None]
    c = np.clip(c * (.3 + .85 * l) + (1 - z)[..., None] ** 2 * .35, 0, 1)
    a = (r < 1).astype(float)
    im = np.dstack([c * a[..., None], a]).reshape(size, 3, size, 3, 4).mean((1, 3))
    im[..., :3] /= np.maximum(im[..., 3:], 1e-4)
    return im


def rot_y(a):
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


def flat_albedo(p):
    """unlit equirectangular colours, for the map icons"""
    W, H = 256, 128
    lo, la = np.meshgrid((np.arange(W) + .5) / W * 2 * np.pi, np.pi / 2 - (np.arange(H) + .5) / H * np.pi)
    d = np.stack([np.cos(la) * np.cos(lo), np.sin(la), np.cos(la) * np.sin(lo)], -1)
    h, _, _, alb, glow = p.shade(d)
    return np.clip(np.where((h < p.sea)[..., None], p.seacol, alb * np.clip(.85 + h * .04, .6, 1.2)[..., None] + glow), 0, 1)


_c = {}


def icon_job(a):
    name, size, D = a
    if not _c:
        _c['a'], _c['f'] = T.atlas(256), T.foliage(64)
    m = models.assembled(name, D)
    return models.render(m, _c['a'], _c['f'], size, yaw=32, pitch=16, ss=3)


def planet_job(a):
    i, hi, want = a
    p = planets.make()[i]
    p.place()
    return p.pack(96 if hi else 48, hi, models.NAMES), p.globe(512 if hi else 128), flat_albedo(p)


def model_job(a):
    n, D, hi = a
    m = models.bake(n, D)
    return models.pack_3ds(m) if hi else models.pack_ds(m)


def blob(parts):
    off, o = [], 4 + 4 * len(parts)
    body = b''
    for p in parts:
        p += b'\0' * (-len(p) % 4)
        off.append(o + len(body))
        body += p
    return struct.pack('<I', len(parts)) + struct.pack(f'<{len(parts)}I', *off) + body


def header(adv):
    h = ['// generated by tools/build.py', '#pragma once', 'enum {']
    h += [f'  M_{n.upper()},' for n in models.NAMES] + ['  M_COUNT', '};']
    h += ['enum { ' + ', '.join(f'MUS_{k.upper()}' for k in audio.SONGS) + ', MUS_COUNT };']
    names = list(audio.sfx(8000))
    h += ['enum { ' + ', '.join(f'SFX_{k.upper()}' for k in names) + ', SFX_COUNT };']
    h += ['#define SFX_NAMES ' + ', '.join(f'"{k}"' for k in names), '#define MUS_NAMES ' + ', '.join(f'"{k}"' for k in audio.SONGS)]
    h += ['enum { ' + ', '.join(f'FX_{k.upper()} = {v}' for k, v in T.FX.items()) + ' };']
    h += ['enum { ICON_PLANET = 42, ICON_SHARD = 48, ICON_CRYSTAL, ICON_HEART, ICON_SHIP, ICON_HERO, ICON_PYLON, ICON_TEMPLE, ICON_GATE, ICON_COUNT };']
    h += ['typedef struct { short body, limb, wing, kind; float hx, hy, hz, radius, speed; } Species;', 'static const Species SPECIES[6][3] = {']
    for pl in models.FAUNA:
        h.append('  {')
        for n, k, b, l, w, hp, r, s in pl:
            h.append(f'    {{ M_{n.upper()}, {"M_" + n.upper() + "_LEG" if l else -1}, {"M_" + n.upper() + "_WING" if w else -1}, {k}, {float(hp[0])}f, {float(hp[1])}f, {float(hp[2])}f, {float(r)}f, {float(s)}f }},')
        h.append('  },')
    h += ['};', 'static const short FLORA[6][3] = { ' + ', '.join('{ ' + ', '.join('M_' + x.upper() for x in f) + ' }' for f in FLORA) + ' };']
    h += ['static const unsigned char FONT_ADV[2][95] = { { ' + ','.join(map(str, adv[0])) + ' }, { ' + ','.join(map(str, adv[1])) + ' } };', '']
    return '\n'.join(h)


def main(which):
    hi = which == '3ds'
    out = f'{ROOT}/{which}/gen'
    os.makedirs(out, exist_ok=True)
    os.makedirs(f'{ROOT}/common/gen', exist_ok=True)
    s = 2 if hi else 1
    fa, adv = font_atlas(s)
    open(f'{ROOT}/common/gen/assets.h', 'w').write(header(adv))
    names = [x for pl, fl, i in zip(models.FAUNA, FLORA, range(6)) for x in [q[0] for q in pl] + list(fl) + [f'mark{i}']]
    names2 = ['shard', 'crystal', 'heart', 'ship', 'hero', 'pylon', 'temple', 'gate']
    isz = 48 * s
    with ProcessPoolExecutor() as ex:
        pl = list(ex.map(planet_job, [(i, hi, 0) for i in range(6)]))
        ics = list(ex.map(icon_job, [(n, isz, 2) for n in names + names2]))
        lo = list(ex.map(model_job, [(n, 1, hi) for n in models.NAMES], chunksize=8))
        md = list(ex.map(model_job, [(n, 2, hi) for n in models.NAMES], chunksize=8)) if hi else []
    ics = ics[:42] + [globe_icon(p[2], isz) for p in pl] + ics[42:]
    ics[49], ics[50] = hud_icon('crystal', isz), hud_icon('heart', isz)
    open(f'{ROOT}/common/gen/order.h', 'w').write('#define SFX_LIST ' + ', '.join('SFX_' + k.upper() for k in audio.sfx(8000)) + '\n#define MUS_LIST ' + ', '.join('MOD_' + k.upper() for k in audio.SONGS) + '\n')
    files = {f'planet{i}': p[0] for i, p in enumerate(pl)}
    files['models'] = blob(lo + md)
    at, (fc, fm), fx, (lg, la) = T.atlas(512 if hi else 256), T.foliage(128 if hi else 64), T.fx(64 if hi else 32), logo(s)
    if not hi:
        tex = []
        for i, g in enumerate(T.GROUND):
            for k, f in enumerate(g):
                if i == 5:                           # Aquaris shares Verdara's ground; the loader aliases it
                    tex.append(ds_tex(0, 0, 0, [], []))
                    continue
                n = 128 if k < 3 else 64
                pal, ix = quant(T.shrink(np.clip(f(), 0, 1), n), 16)
                tex.append(ds_tex(n, n, 3, pal, ix[:, 0::2] | ix[:, 1::2] << 4))
        tex.append(ds_tex(256, 256, 4, *quant(at, 256)))
        p, ix = keyed(fc, fm)
        tex.append(ds_tex(256, 128, 4, p, ix))
        a5 = np.clip(np.round(fx * 31), 0, 31).astype(int) << 3
        tex.append(ds_tex(128, 128, 6, [0x7fff] * 8, a5))
        tex.append(ds_tex(256, 128, 1, [0x7fff] * 32, np.clip(np.round(fa * 7), 0, 7).astype(int) << 5))
        p, ix = keyed(lg, la)
        tex.append(ds_tex(256, 64, 4, p, ix))
        for q in pl:
            tex.append(ds_tex(128, 64, 4, *quant(q[1], 256)))
        files['textures'] = blob(tex)
        ic = b''
        for a in ics:
            ic += (to555(a[..., :3]) | (a[..., 3] > .5).astype(np.uint16) << 15).astype('<u2').tobytes()
        files['icons'] = ic
        audio.build_ds(f'{out}/audio')
        ic0 = models.render(models.assembled('ship', 2), T.atlas(256), None, 32, yaw=38, pitch=26)
        bg = np.zeros((32, 32, 3)) + rgb('1a1a4a')
        im = lerp(bg, ic0[..., :3], (ic0[..., 3:] > .4))
        pal, ix = quant(im, 15)                      # entry 0 is reserved for transparency
        g = Image.fromarray(np.uint8(ix) + 1, 'P')
        g.putpalette([255, 0, 255] + [(int(c) >> k & 31) * 255 // 31 for c in pal[:15] for k in (0, 5, 10)])
        g.save(f'{out}/icon.gif', transparency=0)
    else:
        rf = f'{out}/romfs'
        tmp = f'{out}/png'
        os.makedirs(rf, exist_ok=True)
        os.makedirs(tmp, exist_ok=True)
        jobs = []

        def emit(name, img, alpha=None, fmt='etc1', mip=True):
            im = np.clip(img, 0, 1)
            if alpha is not None:
                im = np.dstack([im, np.clip(alpha, 0, 1)])
            Image.fromarray(np.uint8(im * 255 + .5)).save(f'{tmp}/{name}.png')
            jobs.append([os.environ.get('DEVKITPRO', '/opt/devkitpro') + '/tools/bin/tex3ds', '-f', fmt, '-q', 'medium', '-z', 'auto'] + (['-m', 'triangle'] if mip else []) + ['-o', f'{rf}/{name}.t3x', f'{tmp}/{name}.png'])
        for i, g in enumerate(T.GROUND):
            for k, f in enumerate(g):
                emit(f'g{i}{k}', T.shrink(np.clip(f(), 0, 1), 256))
        emit('atlas', at)
        blur = np.asarray(Image.fromarray(np.uint8(np.dstack([fc * fm[..., None], fm]) * 255)).filter(ImageFilter.GaussianBlur(6))) / 255.
        emit('foliage', np.where(fm[..., None] > .1, fc, blur[..., :3] / np.maximum(blur[..., 3:], .02)), fm, 'rgba8')
        W1 = np.ones(fx.shape + (3,))
        emit('fx', W1, fx, 'la4')
        emit('font', np.ones(fa.shape + (3,)), fa, 'la4', False)
        full = np.zeros((128, 512, 4))
        full[..., :3], full[..., 3] = lg, la
        emit('logo', full[..., :3], full[..., 3], 'rgba8', False)
        for i, q in enumerate(pl):
            emit(f'globe{i}', q[1])
            emit(f'map{i}', q[2])
        sheet = np.zeros((1024, 1024, 4))
        for i, a in enumerate(ics):
            y, x = i // 10 * 100 + 2, i % 10 * 100 + 2
            sheet[y:y + 96, x:x + 96] = a
        emit('icons', sheet[..., :3], sheet[..., 3], 'rgba8', False)
        with ProcessPoolExecutor() as ex:
            list(ex.map(subprocess.check_call, jobs))
            list(ex.map(audio.build_3ds, [rf] * len(audio.SONGS), [[k] for k in audio.SONGS]))
        for k, v in files.items():
            open(f'{rf}/{k}.bin', 'wb').write(v)
        ic0 = models.render(models.assembled('ship', 2), T.atlas(256), None, 48, yaw=38, pitch=26)
        y = np.mgrid[0:48, 0:48][0] / 47
        bg = lerp(rgb('1a1a4a'), rgb('6a3a9a'), y[..., None])
        Image.fromarray(np.uint8(lerp(bg, ic0[..., :3], ic0[..., 3:]) * 255)).save(f'{out}/icon.png')
        return
    asm = ['    .section .data', '    .balign 4']
    for k, v in files.items():
        open(f'{out}/{k}.bin', 'wb').write(v)
        asm += [f'    .global {k}_bin', f'    .global {k}_end', '    .balign 32', f'{k}_bin:', f'    .incbin "gen/{k}.bin"', f'{k}_end:']
    open(f'{ROOT}/ds/source/assets.s', 'w').write('\n'.join(asm) + '\n    .balign 4\n')


if __name__ == '__main__':
    main(sys.argv[1])
