"""Recorded sound effects for the phone version. Downloads free recordings, mixes them into one bank of clips
(data/fx.mp3 with data/sounds.json) and seamless background loops, and writes the credits to phone/SOUNDS.md.
    python3 tools/sounds.py [folder for downloads]        needs ffmpeg, dpkg-deb and numpy"""
import glob, json, os, subprocess, sys, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, CACHE = HERE + '/../phone/site/data', os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else HERE + '/../build/sounds')
POOL = 'http://archive.ubuntu.com/ubuntu/pool/universe/'
SRC = {'blanket': POOL + 'b/blanket/blanket_0.7.0.orig.tar.gz', 'luanti': POOL + 'l/luanti-game-minetest/luanti-game-minetest_5.8.0.40.gc7be7c1-4_all.deb',
       'sfxkit': 'https://registry.npmjs.org/@fastmotion/sfx/-/sfx-0.7.0.tgz'}
SR = 44100
CREDIT = [('SFX Kit', 'Wyzowl', 'CC0', 'https://github.com/wyzowl/sfx-kit'), ('Birds', 'kvgarlic', 'CC0', 'https://freesound.org/people/kvgarlic/sounds/156826/'),
          ('Wind', 'felix.blume', 'CC0', 'https://freesound.org/people/felix.blume/sounds/217506/'), ('Waves', 'Luftrum', 'CC BY', 'https://freesound.org/people/Luftrum/sounds/48412/'),
          ('Crickets at night', 'Lisa Redfern', 'Public domain', 'https://soundbible.com/2083-Crickets-Chirping-At-Night.html'),
          ('Lava', 'Halion', 'CC0', 'https://freesound.org/people/Halion/sounds/17785/'), ('Large fire', 'Dynamicell', 'CC BY 3.0', 'https://freesound.org/people/Dynamicell/sounds/17548/'),
          ('Explosion', 'steveygos93, edited by TumeniNodes', 'CC0', 'https://freesound.org/s/80401/'), ('Snow footsteps', 'Ryding', 'CC0', 'https://freesound.org/people/Ryding/sounds/94337/'),
          ('Sand footsteps', 'worthahep88', 'CC0', 'https://freesound.org/people/worthahep88/sounds/319224/'), ('Rock footsteps', 'Erdie', 'CC BY 3.0', 'https://freesound.org/people/Erdie/sounds/41579/'),
          ('Water steps', 'AGFX', 'CC BY 3.0', 'https://freesound.org/people/AGFX/packs/1253/'), ('Grass and dirt footsteps', 'Mito551', 'CC BY-SA 3.0', 'https://github.com/luanti-org/minetest_game'),
          ('Player damage', 'sonictechtonic', 'CC BY 3.0', 'https://freesound.org/people/sonictechtonic/sounds/241872/')]


def fetch():
    for k, u in SRC.items():
        d = f'{CACHE}/{k}'
        if os.path.isdir(d):
            continue
        os.makedirs(d)
        f = f'{CACHE}/{os.path.basename(u)}'
        urllib.request.urlretrieve(u, f)
        subprocess.check_call(['dpkg-deb', '-x', f, d] if f.endswith('deb') else ['tar', 'xzf', f, '-C', d])


def load(name, ch=1):
    p = sorted(glob.glob(f'{CACHE}/*/**/{name}.*', recursive=True))
    p = [q for q in p if q.endswith(('.ogg', '.flac', '.wav'))]
    assert p, name
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p[0], '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).astype(float)
    return a.reshape(-1, 2) if ch == 2 else a


def trim(a, th=.012):
    i = np.flatnonzero(np.abs(a) > th * np.abs(a).max())
    return a[max(0, i[0] - 60):i[-1] + 400]


def pitch(a, k):
    return np.interp(np.arange(0, len(a) - 1, k), np.arange(len(a)), a)


def band(a, lo=0, hi=1e9, soft=.35):
    f = np.fft.rfft(a, axis=0)
    w = np.fft.rfftfreq(len(a), 1 / SR) + 1e-9
    g = 1 / (1 + (lo / w) ** 4) / (1 + (w / hi) ** 4)
    return np.fft.irfft(f * (g[:, None] if a.ndim > 1 else g), len(a), axis=0)


def norm(a, v=.9):
    return a / max(np.abs(a).max(), 1e-9) * v


def env(a, up=.004, down=.05):
    n = len(a)
    t = np.arange(n) / SR
    return a * np.clip(t / up, 0, 1) * np.clip((n / SR - t) / down, 0, 1)


def mix(*parts):
    """(sound, gain, start in seconds) laid over each other"""
    n = max(len(a) + int(t * SR) for a, g, t in parts)
    o = np.zeros(n)
    for a, g, t in parts:
        o[int(t * SR):int(t * SR) + len(a)] += norm(a, 1) * g
    return o


def loop(a, sec, x=1.5):
    """sec seconds that repeat without a seam"""
    n, k = int(sec * SR), int(x * SR)
    a = a[:n + k].copy()
    f = np.linspace(0, 1, k)
    f = f[:, None] if a.ndim > 1 else f
    o = a[:n].copy()
    o[:k] = a[:k] * np.sqrt(f) + a[n:n + k] * np.sqrt(1 - f)
    return o


def level(a, rms):
    """a steady loudness, without clipping"""
    return np.tanh(a / np.sqrt((a ** 2).mean()) * rms)


def clips():
    L = lambda n: trim(load(n))
    fire, boom = load('fire_large'), L('tnt_explode')
    while len(fire) < 5 * SR:
        fire = np.concatenate([fire, fire])
    roar = band(fire[:5 * SR], 60, 2600)
    e = {}
    e['jump'] = [env(mix((L('foley-fabric-slide'), .5, 0), (L(f'default_dirt_footstep.{k}'), .8, 0), (L('swish-soft'), .35, .02))[:int(.42 * SR)]) for k in (1, 2)]
    jet = loop(mix((band(fire[:4 * SR], 250, 5000), .9, 0), (band(np.random.RandomState(1).normal(size=4 * SR), 500, 3800), .3, 0)), 2.2, .5)
    e['jet'] = [jet]
    e['crystal'] = [mix((L('foley-glass-touch'), .4, 0), (L(a), .6, .01), (L('shimmer-short-sparkle'), .45, .03)) for a in ('tone-ding-high', 'tone-step-5')]
    e['blip'] = [L('click-tap-soft'), L('click-tap-medium')]
    e['open'] = [mix((L('click-toggle-on-soft'), .8, 0), (L('swipe-fast-soft'), .4, 0))]
    e['back'] = [mix((L('click-toggle-off-soft'), .8, 0), (pitch(L('swipe-fast-soft'), .85), .4, 0))]
    e['scan'] = [env(L('digital-scan-subtle')[:int(.5 * SR)])]
    e['found'] = [mix((L('notification-success-flourish'), .8, 0), (L('shimmer-medium-soft'), .35, .1))]
    e['pylon'] = [mix((L('boom-hit-medium'), .9, 0), (L('appear-materialise'), .5, .05), (L('sting-bright-short'), .7, .25), (L('shimmer-long-bright'), .35, .3))]
    e['shard'] = [mix((L('riser-1s-soft'), .5, 0), (L('sting-airy-long'), .9, .8), (L('shimmer-long-sparkle'), .45, .9), (L('boom-hit-soft'), .7, .85))]
    e['hurt'] = [mix((L('player_damage'), .9, 0), (L(f'impact-medium-{k}'), .6, 0)) for k in ('soft', 'firm')]
    t = np.arange(4 * SR) / SR
    burn = roar[:4 * SR] * np.clip(t / .25, 0, 1) * np.exp(-np.clip(t - 1.4, 0, 9) * 1.1)
    e['boost'] = [env(mix((boom, .55, 0), (burn, .9, 0), (L('whoosh-slow-hard'), .4, .1), (band(boom, 20, 160), .7, .05)), .004, .8)]
    e['land'] = [env(mix((roar[:int(2.4 * SR)] * np.exp(-t[:int(2.4 * SR)] * 1.1), .8, 0), (L('impact-heavy-firm'), .8, .95), (L('mechanical-latch-heavy'), .4, 1.1), (L('default_gravel_dug.1'), .3, 1.0)), .1, .6)]
    e['pulse'] = [mix((L('zip-out-soft'), .5, 0), (pitch(L('boom-drop-soft')[:int(.8 * SR)], 1.5), .9, 0), (L('digital-blip-subtle'), .3, 0))]
    e['chirp'] = [env(L('pop-small-bubble')), env(pitch(L('pop-medium-bubble'), 1.25)), env(pitch(L('pop-small-in'), .9))]
    g = band(L('default_cool_lava.1')[:int(.9 * SR)], 40, 900)
    e['growl'] = [env(np.tanh(3 * norm(mix((pitch(g, k), .9, 0), (pitch(band(boom, 40, 500)[:int(.8 * SR)], k), .4, 0)))), .06, .3) for k in (.62, .75)]
    e['splash'] = [mix((L('props-splash'), .9, 0), (L(f'default_water_footstep.{k}'), .5, .02)) for k in (1, 2)]
    e['buy'] = [mix((L('mechanical-ratchet-light'), .5, 0), (L('digital-power-up'), .5, .1), (L('notification-success-clear'), .7, .35))]
    e['deny'] = [L('digital-denied')]
    e['heal'] = [L('notification-success-warm')]
    for n, f, k in (('grass', 'default_grass_footstep', 3), ('sand', 'default_sand_footstep', 3), ('snow', 'default_snow_footstep', 5), ('rock', 'default_hard_footstep', 3), ('dirt', 'default_dirt_footstep', 2), ('water', 'default_water_footstep', 3)):
        e['step_' + n] = [env(L(f'{f}.{i + 1}')[:int(.45 * SR)], .002, .06) for i in range(k)]
    e['thunder'] = [env(L(f'cinematic-thunder-{k}'), .01, .5) for k in ('big', 'massive')]
    return e


GAIN = {'blip': .5, 'open': .6, 'back': .6, 'scan': .35, 'jet': .7, 'chirp': .5, 'heal': .6, 'found': .8, 'crystal': .75, 'jump': .6}
AMB = {'birds': ('birds', 20, .11), 'wind': ('wind', 20, .13), 'night': ('summer-night', 16, .10), 'waves': ('waves', 20, .13), 'lava': ('lava', 8, .12), 'engine': ('engine', 6, .16)}


def mp3(path, a, rate):
    ch = 1 if a.ndim == 1 else 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame', '-b:a', rate, '-map_metadata', '-1', path], input=a.astype(np.float32).tobytes(), check=True)


def main():
    fetch()
    e, bank, at, pos = clips(), {}, [np.zeros(SR // 4)], SR // 4
    for k, l in e.items():
        bank[k] = []
        for a in l:
            a = norm(a, .9 * (GAIN.get(k, .85) if not k.startswith('step') else .6))
            if k == 'jet':                         # loops need sound on both sides of the seam
                a = np.concatenate([a[-SR // 10:], a, a[:SR // 10]])
            bank[k].append([round((pos + (SR // 10 if k == 'jet' else 0)) / SR, 4), round((len(a) - (SR // 5 if k == 'jet' else 0)) / SR, 4)])
            gap = np.zeros(SR // 12)
            at += [a, gap]
            pos += len(a) + len(gap)
    mp3(f'{OUT}/fx.mp3', np.concatenate(at), '112k')
    amb = {}
    for k, (f, sec, r) in AMB.items():
        if k == 'lava':
            a = np.concatenate([load(f'env_sounds_lava.{i}') for i in (1, 2)] * 6)
            a = np.stack([a, np.roll(a, SR * 2)], 1)
        elif k == 'engine':
            a = np.concatenate([load('fire_large')] * 9)
            n = np.random.RandomState(4).normal(size=len(a))
            a = norm(band(a, 40, 500)) + norm(band(n, 50, 260)) * .8
            a = np.stack([a, np.roll(a, 9000)], 1)
        else:
            a = load(f, 2)
        a = a[SR:] if len(a) > (sec + 4) * SR else a
        sec = min(sec, len(a) / SR - 2)
        a = level(loop(a, sec), r)
        k2 = SR // 2
        mp3(f'{OUT}/amb_{k}.mp3', np.concatenate([a[-k2:], a, a[:k2]]), '80k')
        amb[k] = round(sec, 4)
        print(k, sec)
    json.dump({'fx': bank, 'amb': amb, 'credits': [c[:3] for c in CREDIT]}, open(f'{OUT}/sounds.json', 'w'), separators=(',', ':'))
    open(HERE + '/../phone/SOUNDS.md', 'w').write('# Sound credits\n\nThe music was made for this game. The effects and backgrounds were cut and mixed by `tools/sounds.py` from these recordings:\n\n| Recording | Author | Licence |\n| --- | --- | --- |\n' +
        ''.join(f'| [{a}]({u}) | {b} | {c} |\n' for a, b, c, u in CREDIT) + '\nClips made with the grass and dirt footsteps are shared under CC BY-SA 3.0 like the originals.\n')
    print(pos / SR, 's;', sum(map(len, bank.values())), 'clips')


if __name__ == '__main__':
    main()
