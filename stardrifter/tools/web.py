"""Assets for the phone version: `python3 tools/web.py [part ...]` writes phone/site/data. Parts: planets models textures icons audio"""
import base64, gzip, os, struct, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
import audio, build, models, planets
import textures as T
from core import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/phone/site/data'
N, TX = 288, 512


def gz(name, b):
    with open(f'{OUT}/{name}.txt', 'wb') as f:      # as text, because page hosts are picky about binary files
        f.write(base64.b64encode(gzip.compress(b, 9, mtime=0)))


def u8(a):
    return np.uint8(np.clip(a, 0, 1) * 255 + .5)


# ------------------------------------------------------------------ planets
class Fine(planets.Planet):
    """the same worlds with small bumps the consoles have no polygons for"""
    def raw(s, d):
        if not hasattr(s, 'fine'):
            s.fine = Noise(700 + s.idx)
        return super().raw(d) + s.fine.fbm(d, 15, 3) * (.1 if s.idx == 1 else .2)


def get(i):
    p = planets.make()[i]
    p.__class__ = Fine
    p.props = [(m, int(c * (1.7 if solid else 1.4)), lo, hi, sl, sp * (.8 if solid else .7), solid, a, b, cl) for m, c, lo, hi, sl, sp, solid, a, b, cl in p.props]
    p.k['herd'] = 8
    p.place()
    return p


def slope_normal(p, d, h):
    P = d * (p.R + h)[..., None]
    n = norm(np.cross(np.gradient(P, axis=-2), np.gradient(P, axis=-3)))
    return n * np.sign((n * d).sum(-1, keepdims=True))


def surface(p, d, h, nr):
    alb, glow, _ = p.surface(d, h, nr)
    v = p.n[4].fbm(d, 6, 3)
    cl = smooth(*p.k['cliff'], 1 - (nr * d).sum(-1))
    sh = 1 - smooth(p.sea + .35, p.sea + .95, h + v * .5)
    if p.sea < -90:
        sh = smooth(.2, .5, p.n[5](d, 3.3)) * .7
    return alb, np.stack([cl, sh * (1 - cl), np.clip(glow.max(-1), 0, 1)], -1)


def planet_part(a):
    i, f = a
    p = get(i)
    d = grid_dirs(TX, True)[f]
    h = p.height(d)
    return surface(p, d, h, slope_normal(p, d, h))


def planet_head(i):
    p = get(i)
    h = np.array([p.height(q) for q in grid_dirs(N)])
    q = np.clip(np.round((h + 8) * 2048), 0, 65535).astype(np.int64)
    r = q.copy()                                             # residual of a plane predictor packs far better
    r[:, 1:, 1:] = q[:, 1:, 1:] - q[:, :-1, 1:] - q[:, 1:, :-1] + q[:, :-1, :-1]
    r[:, 0, 1:] = q[:, 0, 1:] - q[:, 0, :-1]
    r[:, 1:, 0] = q[:, 1:, 0] - q[:, :-1, 0]
    r = (r + 32768 & 65535) - 32768
    z = ((r << 1) ^ (r >> 63)).astype(np.uint32) & 0xffff
    v3 = lambda v: struct.pack('<3f', *v)
    b = struct.pack('<4sHHff', b'PLNT', N, 12, p.R, p.sea) + v3(p.pos) + v3(p.sun) + struct.pack('<4H', len(p.placed), len(p.crystals), len(p.spawns), 0)
    b += b''.join(v3(x) for x in p.poi) + b''.join(v3(x) for x in p.crystals)
    b += b''.join(v3(x) + struct.pack('<I', s) for s, x in p.spawns)
    b += b''.join(v3(x) + struct.pack('<BBBB', models.NAMES.index(m), yaw, sc, so) for m, x, yaw, sc, so in p.placed)
    gz(f'planet{i}', b + (z & 255).astype(np.uint8).tobytes() + (z >> 8).astype(np.uint8).tobytes())
    W, H = 1024, 512                                         # the view from far away: unlit colour above, sea / height / glow below
    lo, la = np.meshgrid((np.arange(W) + .5) / W * 2 * np.pi, np.pi / 2 - (np.arange(H) + .5) / H * np.pi)
    d = np.stack([np.cos(la) * np.cos(lo), np.sin(la), np.cos(la) * np.sin(lo)], -1)
    h = p.height(d)
    alb, m = surface(p, d, h, p.normal(d))
    sea = h < p.sea
    alb = np.where(sea[..., None], p.seacol * np.clip(1 + (h - p.sea) * .14, .45, 1)[..., None], alb)
    Image.fromarray(u8(np.vstack([alb, np.stack([sea, (h + 4.5) / 17.5, m[..., 2]], -1)]))).save(f'{OUT}/globe{i}.jpg', quality=90)


def do_planets(ex):
    list(ex.map(planet_head, range(6)))
    r = list(ex.map(planet_part, [(i, f) for i in range(6) for f in range(6)]))
    for i in range(6):
        Image.fromarray(u8(np.vstack([q[0] for q in r[i * 6:i * 6 + 6]]))).save(f'{OUT}/land{i}.jpg', quality=90)
        Image.fromarray(u8(np.vstack([q[1] for q in r[i * 6:i * 6 + 6]]))).save(f'{OUT}/mask{i}.jpg', quality=88, subsampling=0)


# ------------------------------------------------------------------ models
def model_job(a):
    """indexed: i16 pos[3], u8 swatch, u8 0; u16 uv[2]; i8 normal[4]; u8 rgb, glow strength; u8 glow rgb, 0"""
    m = models.bake(*a)
    R = max(np.linalg.norm(P, axis=1).max() for P, *_ in m.f)
    seen, verts, idx = {}, [], [[], []]
    for P, NN, U, cc, g, s in m.f:
        ids = []
        gg = np.clip(np.asarray(g) * 255, 0, 255).astype(int)
        for k in range(len(P)):
            c = np.clip(cc[k] * 255, 0, 255).astype(int)
            n = np.clip(np.round(NN[k] * 127), -127, 127).astype(int)
            v = struct.pack('<3h2B2H4b4B4B', *np.clip(np.round(P[k] / R * 32767), -32767, 32767).astype(int), s % 100, s >= 100, *np.clip(U[k] * 65535, 0, 65535).astype(int), *n, 0, *c, 255, *gg, 0)
            if v not in seen:
                seen[v] = len(verts)
                verts.append(v)
            ids.append(seen[v])
        idx[s >= 100] += ids[:3] if len(ids) == 3 else [ids[i] for i in (0, 1, 2, 0, 2, 3)]
    assert len(verts) < 65536, a
    return R, len(verts), len(idx[0]), len(idx[1]), b''.join(verts), np.array(idx[0] + idx[1], '<u2').tobytes()


def do_models(ex):
    r = list(ex.map(model_job, [(n, d) for d in (3, 2, 1) for n in models.NAMES], chunksize=3))
    head, vb, ib, v0, i0 = b'', b'', b'', 0, 0
    for R, nv, a, b, v, i in r:
        head += struct.pack('<f5I', R, v0, nv, i0, a, b)
        v0 += nv
        i0 += a + b
        vb += v
        ib += i
    gz('models', struct.pack('<4I', len(models.NAMES), 3, v0, i0) + head + vb + ib)
    for d in range(3):
        q = r[d * len(models.NAMES):][:len(models.NAMES)]
        print('lod', d, 'triangles', sum(x[2] + x[3] for x in q) // 3, 'largest', max((x[2] + x[3]) // 3 for x in q))


# ------------------------------------------------------------------ textures
GROUND = ['g_grass', 'g_rock', 'g_beach', 'w_water', 'g_sand', 'g_strata', 'g_snow', 'g_icecliff', 'g_ice', 'g_moss', 'rock2', 'g_goo', 'g_ash', 'g_basalt', 'w_lava']


def tex_job(n):
    return u8(T.g_rock(56, '6a5a90') if n == 'rock2' else getattr(T, n)())


def swatch_job(i):
    return u8(T._SW[i]())


def do_textures(ex):
    Image.fromarray(np.vstack(list(ex.map(tex_job, GROUND)))).save(f'{OUT}/ground.jpg', quality=86)
    Image.fromarray(np.vstack(list(ex.map(swatch_job, range(16))))).save(f'{OUT}/swatch.jpg', quality=88)
    c, a = T.foliage(512)
    c, a = (np.vstack([q[y * 512:y * 512 + 512, x * 512:x * 512 + 512] for y in range(2) for x in range(4)]) for q in (c, a))
    avg = np.vstack([np.broadcast_to((c[k:k + 512] * a[k:k + 512, :, None]).sum((0, 1)) / a[k:k + 512].sum(), (512, 512, 3)) for k in range(0, 4096, 512)])
    Image.fromarray(np.dstack([u8(np.where(a[..., None] > .05, c, avg)), u8(a)])).save(f'{OUT}/leaves.webp', quality=88, exact=True)
    Image.fromarray(u8(T.fx(256))).save(f'{OUT}/fx.png', optimize=True)
    lg, la = build.logo(4)
    Image.fromarray(np.dstack([u8(lg), u8(la)])).save(f'{OUT}/logo.webp', quality=92)


def icon_job(a):
    n, size = a
    if n in ('_crystal', '_heart'):
        return build.hud_icon(n[1:], size)
    if n[0] == '@':
        p = planets.make()[int(n[1])]
        p.place()
        return build.globe_icon(build.flat_albedo(p), size)
    if not build._c:
        build._c['a'], build._c['f'] = T.atlas(1024), T.foliage(256)
    return models.render(models.assembled(n, 2), build._c['a'], build._c['f'], size, yaw=32, pitch=16, ss=2)


def do_icons(ex):
    names = [x for pl, fl, i in zip(models.FAUNA, build.FLORA, range(6)) for x in [q[0] for q in pl] + list(fl) + [f'mark{i}']]
    names += [f'@{i}' for i in range(6)] + ['shard', '_crystal', '_heart', 'ship', 'hero', 'pylon', 'temple', 'gate']
    S = 192
    im = np.zeros((6 * S, 10 * S, 4))
    for i, a in enumerate(ex.map(icon_job, [(n, S) for n in names])):
        im[i // 10 * S:i // 10 * S + S, i % 10 * S:i % 10 * S + S] = a
    Image.fromarray(u8(im)).save(f'{OUT}/icons.webp', quality=88)


# ------------------------------------------------------------------ sound
def song_job(k):
    a, sr = audio.render(audio.SONGS[k], 44100)
    w = f'{OUT}/{k}.wav'
    audio.wav(w, np.vstack([a, a[:sr]]), sr)                 # an extra second lets the player loop from .5 s to .5 s + length
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', w, '-c:a', 'libmp3lame', '-b:a', '112k', '-map_metadata', '-1', f'{OUT}/{k}.mp3'])
    os.remove(w)
    return len(a) / sr


def do_audio(ex):
    ln = list(ex.map(song_job, audio.SONGS))
    fx = audio.sfx(32000)
    b = b''.join((v * 32000).astype('<i2').tobytes() for v in fx.values())
    gz('sfx', struct.pack('<2I', len(fx), 32000) + b''.join(struct.pack('<I', len(v)) for v in fx.values()) + b)
    open(f'{OUT}/songs.json', 'w').write('[' + ', '.join(f'["{k}", {l:.6f}]' for k, l in zip(audio.SONGS, ln)) + ']\n')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor() as ex:
        for part in sys.argv[1:] or ['planets', 'models', 'textures', 'icons', 'audio']:
            globals()['do_' + part](ex)
