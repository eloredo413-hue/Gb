"""Original soundtrack and effects.

Songs are written once as chords + melodies. For the DS they become 8-channel XM modules
with tiny synthesised samples; for the 3DS the same score is rendered to stereo with
softer instruments, stereo delay and reverb."""
import os
import struct
import subprocess
import sys
import numpy as np

NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
NOTE.update({'Db': 1, 'Eb': 3, 'Gb': 6, 'Ab': 8, 'Bb': 10})


def midi(s):
    k = 2 if len(s) > 2 and s[1] in '#b' else 1
    return NOTE[s[:k]] + 12 * (int(s[k:]) + 1)


CH = {'': (0, 4, 7), 'm': (0, 3, 7), 'M7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '7': (0, 4, 7, 10), 's2': (0, 2, 7), 's4': (0, 5, 7), 'a9': (0, 4, 7, 14), 'm9': (0, 3, 7, 14), 'dim': (0, 3, 6)}


def chord(c):
    k = 2 if len(c) > 1 and c[1] in '#b' else 1
    return NOTE[c[:k]], CH[c[k:]]


# instruments: 0 pad, 1 pluck, 2 lead, 3 bass, 4 bell, 5 kick, 6 snare, 7 hat, 8 flute
PAD, PLK, LEAD, BASS, BELL, KICK, SNR, HAT, FLT = range(9)

# melody: one string per bar; tokens separated by spaces share the bar equally ('-' hold, '.' rest)
SONGS = {
    'title': dict(bpm=88, chords='FM7 G Em7 Am7 FM7 G Cs2 C FM7 G Em7 Am7 Dm7 G Cs4 C'.split(), lead=BELL, arp=PLK, drums=0, bass=1, mel=[
        'A4 - C5 E5 - - D5 C5', 'B4 - - D5 - - G5 -', 'E5 - - B4 D5 - B4 -', 'C5 - - - - - . .', 'A4 - C5 E5 - - G5 E5', 'D5 - - B4 - - D5 -', 'C5 - - - D5 - E5 -', 'G5 - - - - - . .',
        'A5 - G5 E5 - - C5 E5', 'G5 - - D5 - - B4 -', 'E5 - D5 B4 - - G4 B4', 'C5 - - - E5 - - -', 'F5 - E5 D5 - - A4 C5', 'D5 - - B4 - - G4 -', 'C5 - - - F5 - - -', 'E5 - - - - - . .']),
    'space': dict(bpm=104, chords='Am7 Am7 FM7 FM7 Cs2 C G G Dm7 Dm7 Am7 Am7 FM7 G Am7 G'.split(), lead=LEAD, arp=PLK, drums=1, bass=2, mel=[
        'A4 - - E5 - - D5 C5', 'E5 - - - - - . .', 'A4 - - C5 - - B4 A4', 'C5 - - - - - . .', 'G4 - - D5 - - C5 G4', 'E5 - - - D5 - C5 -', 'B4 - - - - - A4 B4', 'D5 - - - . . . .',
        'D5 - - F5 - - E5 D5', 'A5 - - - G5 - F5 -', 'E5 - - C5 - - A4 C5', 'E5 - - - - - . .', 'F5 - E5 - D5 - C5 -', 'B4 - C5 - D5 - G5 -', 'A5 - - - - - E5 -', 'D5 - - - B4 - - -']),
    'lush': dict(bpm=112, chords='G Em7 CM7 D G Em7 CM7 D Em7 Bm7 CM7 G Am7 D G G'.split(), lead=FLT, arp=PLK, drums=2, bass=2, mel=[
        'D5 - B4 - G4 - A4 B4', 'G5 - F#5 - E5 - - -', 'E5 - D5 - C5 - B4 C5', 'A4 - - - . . D4 -', 'D5 - B4 - G4 - A4 B4', 'B5 - A5 - G5 - - -', 'G5 - E5 - C5 - D5 E5', 'D5 - - - - - . .',
        'G5 - - F#5 E5 - B4 -', 'D5 - - - F#5 - - -', 'E5 - - D5 C5 - G4 -', 'B4 - - - D5 - - -', 'C5 - D5 - E5 - G5 -', 'F#5 - E5 - D5 - A4 -', 'G4 - - B4 D5 - G5 -', 'G5 - - - . . . .']),
    'dry': dict(bpm=96, chords='Dm Dm Eb Dm Gm Dm Eb7 Dm Dm Cm Bb Dm Gm Eb A7 Dm'.split(), lead=LEAD, arp=PLK, drums=3, bass=1, mel=[
        'D5 - Eb5 D5 - C5 D5 -', 'A4 - - - . . A4 C5', 'Bb4 - - G4 Bb4 - C5 Bb4', 'A4 - - - . . . .', 'D5 - - F5 - Eb5 D5 -', 'F5 - E5 F5 D5 - - -', 'Eb5 - D5 C#5 - Bb4 G4 -', 'A4 - - - - - . .',
        'A5 - G5 F5 - E5 F5 -', 'Eb5 - - - G5 - F5 Eb5', 'D5 - - F5 - - D5 C5', 'D5 - - - . . . .', 'Bb4 - D5 G5 - F5 D5 -', 'Eb5 - - - Bb4 - - -', 'C#5 - E5 G5 - E5 C#5 -', 'D5 - - - - - . .']),
    'cold': dict(bpm=76, chords='Em9 CM7 Am7 Bm7 Em9 CM7 Am9 B Em9 G D Am7 CM7 G Am7 Bs4'.split(), lead=BELL, arp=BELL, drums=0, bass=1, mel=[
        'B4 - - - G5 - F#5 -', 'E5 - - - - - B4 -', 'C5 - - - E5 - D5 -', 'B4 - - - - - . .', 'B4 - - - G5 - F#5 -', 'G5 - - - B5 - - -', 'A5 - - G5 E5 - C5 -', 'D#5 - - - - - . .',
        'E5 - F#5 - G5 - - -', 'D5 - - - B4 - - -', 'A4 - D5 - F#5 - - -', 'E5 - - - C5 - - -', 'G5 - F#5 - E5 - - -', 'D5 - - - G5 - - -', 'A5 - - - G5 - E5 -', 'F#5 - - - E5 - - -']),
    'odd': dict(bpm=92, chords='CM7 Abs2 Fm9 G CM7 Abs2 Bb G Ebs2 Bb Fm9 Cs2 Ab Bb C C'.split(), lead=FLT, arp=BELL, drums=2, bass=1, mel=[
        'E5 - G5 - B5 - G5 -', 'Bb5 - - Ab5 - - Eb5 -', 'G5 - F5 - Ab4 - C5 -', 'D5 - - - B4 - . .', 'E5 - G5 - C6 - B5 -', 'Bb5 - - Ab5 - - G5 Eb5', 'F5 - - D5 - - Bb4 -', 'B4 - - - D5 - G5 -',
        'G5 - - F5 - Eb5 F5 -', 'D5 - - - Bb4 - - -', 'C5 - Eb5 - G5 - Ab5 -', 'G5 - - - - - . .', 'C5 - - Eb5 - - Ab5 -', 'F5 - - D5 - - F5 -', 'E5 - - - G5 - - -', 'C6 - - - . . . .']),
    'fire': dict(bpm=126, chords='Cm Cm Ab Bb Cm Cm Fm G Cm Eb Bb Fm Ab Bb Cm G'.split(), lead=LEAD, arp=PLK, drums=4, bass=3, mel=[
        'C5 - - G4 C5 - D5 Eb5', 'D5 - C5 - G4 - - -', 'C5 - - Ab4 C5 - Eb5 F5', 'D5 - - - Bb4 - - -', 'G5 - - Eb5 G5 - F5 Eb5', 'D5 - Eb5 - C5 - - -', 'Ab5 - G5 - F5 - Eb5 F5', 'D5 - - - B4 - D5 -',
        'G5 - - - Eb5 - C5 -', 'G5 - - F5 Eb5 - Bb4 -', 'F5 - - - D5 - Bb4 -', 'Ab5 - - G5 F5 - C5 -', 'Eb5 - - C5 Eb5 - Ab5 -', 'F5 - - D5 F5 - Bb5 -', 'G5 - Eb5 - C5 - Eb5 -', 'D5 - - - G4 - - -']),
    'tide': dict(bpm=100, chords='DM7 GM7 DM7 A Bm7 GM7 Em7 A DM7 F#m7 GM7 D Em7 A D D'.split(), lead=BELL, arp=PLK, drums=2, bass=2, mel=[
        'F#5 - E5 D5 - - A4 -', 'B4 - D5 - F#5 - - -', 'A5 - F#5 E5 - - D5 -', 'E5 - - - . . A4 -', 'D5 - F#5 A5 - - F#5 -', 'G5 - F#5 - D5 - - -', 'E5 - G5 - B5 - A5 G5', 'A5 - - - - - . .',
        'A5 - - F#5 - - D5 -', 'C#5 - E5 - A5 - - -', 'B5 - - G5 - - D5 -', 'F#5 - - - D5 - - -', 'E5 - F#5 - G5 - B4 -', 'C#5 - E5 - A4 - C#5 -', 'D5 - - A4 F#5 - E5 -', 'D5 - - - . . . .']),
}
STEPS = 16      # sixteenths per bar


def score(sg):
    """-> list of (step, channel, instrument, midi, velocity 0..1, length)"""
    ev = []
    cc = sg['chords']
    for b, c in enumerate(cc):
        root, iv = chord(c)
        t0 = b * STEPS
        base = 48 + root if root < 8 else 36 + root
        v = [base + i for i in iv]
        for k, n in enumerate((v[0] + 12, v[1] + 12, v[2 if len(v) < 4 else 3] + (12 if len(v) < 4 or iv[3] < 12 else 0))):
            ev.append((t0, k, PAD, n, .34, STEPS))
        pat = {0: (0, 1, 2, 3, 2, 1), 1: (0, 2, 1, 2, 3, 2, 1, 2)}[1 if sg['bpm'] > 90 else 0]
        for s in range(0, STEPS, 2 if sg['bpm'] > 80 else 4):
            i = pat[(s // 2) % len(pat)]
            n = v[i % len(v)] + 24 + 12 * (i // len(v))
            ev.append((t0 + s, 3, sg['arp'], n, .30 if s % 8 else .4, 3))
        bn = 36 + root if root < 9 else 24 + root
        for s, o in {1: [(0, 0), (10, 0)], 2: [(0, 0), (6, 0), (8, 12), (12, 7)], 3: [(s, 12 * (s % 4 == 2)) for s in range(0, 16, 2)]}[sg['bass']]:
            ev.append((t0 + s, 4, BASS, bn + o, .62, 3))
        D = sg['drums']
        K = {0: '', 1: 'k.......k.k.....', 2: 'k.....k.k.......', 3: 'k..k..k.k..k....', 4: 'k...k...k...k.k.'}[D]
        SN = {0: '', 1: '....s.......s...', 2: '....s.......s...', 3: '....s..s....s.s.', 4: '....s.......s..s'}[D]
        H = {0: '', 1: 'h.h.h.h.h.h.h.hh', 2: '..h...h...h...h.', 3: 'h.hhh.h.h.hhh.h.', 4: 'hhhhhhhhhhhhhhhh'}[D]
        for s in range(STEPS):
            if K and K[s] == 'k':
                ev.append((t0 + s, 5, KICK, 60, .8, 2))
            elif SN and SN[s] == 's':
                ev.append((t0 + s, 5, SNR, 60, .45, 2))
            if H and H[s] == 'h':
                ev.append((t0 + s, 6, HAT, 60, .2 if s % 4 else .3, 1))
        if b < len(sg['mel']):
            tk = sg['mel'][b].split()
            st = STEPS // len(tk)
            for i, x in enumerate(tk):
                if x in '-.':
                    continue
                l = 1
                while i + l < len(tk) and tk[i + l] == '-':
                    l += 1
                ev.append((t0 + i * st, 7, sg['lead'], midi(x), .62, l * st))
    return ev, len(cc) * STEPS


# ------------------------------------------------------------------ XM (DS)
def samples():
    """name, 8-bit data, loop length (0 none), relative note so that C-4 plays at pitch"""
    out = []
    n = 64
    t = np.arange(n) / n * 2 * np.pi
    x = np.arange(n * 16) / n * 2 * np.pi
    det = sum(np.sin(x * (1 + d / 16) * k) / k ** 1.5 for d in (-1, 0, 1) for k in (1, 2, 3, 4)) / 4
    out.append((det, n * 16, 1))
    env = np.exp(-np.arange(n * 48) / (n * 13))
    x = np.arange(n * 48) / n * 2 * np.pi
    out.append((env * (np.sin(x) + .5 * np.sin(2 * x) * env + .3 * np.sin(3 * x) * env ** 2 + .15 * np.sin(5 * x) * env ** 3), 0, 1))
    out.append((np.sin(t) + .45 * np.sin(2 * t) + .3 * np.sin(3 * t) + .18 * np.sin(4 * t) + .1 * np.sin(5 * t), n, 1))
    out.append((np.sin(t) + .4 * np.sin(2 * t) + .2 * np.sin(3 * t), n, 1))
    env = np.exp(-np.arange(n * 64) / (n * 18))
    x = np.arange(n * 64) / n * 2 * np.pi
    out.append((env * (np.sin(x) + .55 * np.sin(4 * x) * env ** 2 + .25 * np.sin(9 * x) * env ** 5), 0, 1))
    r = np.random.RandomState(1)
    q = np.arange(2400)
    out.append((np.sin(2 * np.pi * np.cumsum(150 * np.exp(-q / 260) + 42) / 16000) * np.exp(-q / 800), 0, 0))
    out.append((r.uniform(-1, 1, 2200) * np.exp(-q[:2200] / 480) * .8 + np.sin(q[:2200] * .075) * np.exp(-q[:2200] / 300) * .5, 0, 0))
    h = np.diff(r.uniform(-1, 1, 701))
    out.append((h * np.exp(-np.arange(700) / 130) * .6, 0, 0))
    out.append((np.sin(t) + .16 * np.sin(2 * t) + .08 * np.sin(3 * t), n, 1))
    return [(np.clip(np.round(a / np.abs(a).max() * 120), -127, 127).astype(int), l, p) for a, l, p in out]


ENV = {PAD: [(0, 0), (14, 40), (60, 34), (90, 0)], LEAD: [(0, 0), (2, 60), (10, 44), (40, 38), (54, 0)], BASS: [(0, 64), (10, 46), (30, 30), (44, 0)], FLT: [(0, 0), (5, 58), (14, 48), (40, 42), (56, 0)]}


def write_xm(path, name, sg):
    ev, total = score(sg)
    nch, rows = 8, 64
    np_ = total // rows
    grid = {}
    for s, ch, ins, n, v, l in ev:
        grid[s, ch] = (ins, n, v)
        if ch == 7 and s + l < total:
            grid.setdefault((s + l, ch), None)
    # speed 3 at tempo bpm*... one row = sixteenth
    speed = 6
    tempo = int(round(sg['bpm'] * speed / 6))
    smp = samples()
    b = b'Extended Module: ' + name.encode().ljust(20) + b'\x1a' + b'stardrifter tools   ' + struct.pack('<H', 0x104)
    order = bytes(range(np_)).ljust(256, b'\0')
    b += struct.pack('<I8H', 276, np_, 0, nch, np_, len(smp), 1, speed, tempo) + order
    pan = (60, 128, 196, 90, 128, 128, 170, 138)
    for p in range(np_):
        d = b''
        for r in range(rows):
            for ch in range(nch):
                g = grid.get((p * rows + r, ch), 0)
                if g == 0:
                    d += b'\x80'
                elif g is None:
                    d += b'\x81' + bytes([97])
                else:
                    ins, n, v = g
                    # note, instrument, volume column, set panning
                    d += b'\x9f' + bytes([n - 12 + 1 if ins not in (KICK, SNR, HAT) else 49, ins + 1, 0x10 + int(v * 64), 8, pan[ch]])
        b += struct.pack('<IBHH', 9, 0, rows, len(d)) + d
    for i, (a, loop, pitched) in enumerate(smp):
        # C-4 (note 49) plays at 8363 Hz with relative note 0; pitched waves have 64 samples per cycle
        rel, fine = 0, 0
        if pitched:
            f = 261.6256 * 64
            st = 12 * np.log2(f / 8363)
            rel = int(np.floor(st + .5))
            fine = int(round((st - rel) * 128))
        else:
            rel = 11
        pts = ENV.get(i, [])
        env = b''.join(struct.pack('<HH', *q) for q in pts).ljust(48, b'\0')
        sus = {PAD: 2, LEAD: 3, BASS: 2, FLT: 3}.get(i, 0)
        b += struct.pack('<I', 263) + b'inst'.ljust(22, b'\0') + struct.pack('<BHI', 0, 1, 40) + bytes(96) + env + bytes(48)
        b += struct.pack('<14BHH', len(pts), 0, sus, 0, 0, 0, 0, 0, 3 if pts else 0, 0, 0, 0, 0, 0, 900 if i == PAD else 2200, 0) + bytes(20)
        d8 = np.diff(np.concatenate([[0], a])) & 255
        b += struct.pack('<IIIBbBBbB', len(a), 0, loop, 64, max(-128, min(127, fine)), 1 if loop else 0, 128, rel, 0) + b'smp'.ljust(22, b'\0')
        b += bytes(d8.astype(np.uint8))
    open(path, 'wb').write(b)


# ------------------------------------------------------------------ rendered mixes (3DS)
def render(sg, sr=32000):
    ev, total = score(sg)
    sp = 60 / sg['bpm'] / 4
    N = int(total * sp * sr)
    out = np.zeros((N + sr * 6, 2))
    send = np.zeros((N + sr * 6, 2))
    pan = (.3, .5, .72, .36, .5, .5, .64, .54)
    r = np.random.RandomState(3)
    cache = {}
    for s, ch, ins, n, v, l in ev:
        key = (ins, n, l)
        if key not in cache:
            f = 440 * 2 ** ((n - 69) / 12)
            d = l * sp
            q = lambda sec: np.arange(int(sec * sr)) / sr
            ph = lambda t, m=1: 2 * np.pi * f * m * t
            if ins == PAD:
                t = q(d + 1.1)
                w = sum(np.sin(ph(t, k * (1 + dt)) + k * dt * 900) / k ** 1.7 for k in range(1, 7) for dt in (-.0022, 0, .0027)) / 3
                a = w * np.minimum(t / .5, 1) * np.clip((d + 1.1 - t) / 1.1, 0, 1) * (.85 + .15 * np.sin(t * 2.1 + n))
            elif ins == PLK:
                t = q(1.1)
                a = sum(np.sin(ph(t, k)) / k ** 1.2 * np.exp(-t * (3.6 + k * 2.2)) for k in range(1, 8)) * np.minimum(t / .003, 1)
            elif ins == BELL:
                t = q(2.6)
                a = (np.sin(ph(t) + 1.6 * np.exp(-t * 5) * np.sin(ph(t, 3.5))) * np.exp(-t * 2.0) + .3 * np.sin(ph(t, 2.0)) * np.exp(-t * 3.2)) * np.minimum(t / .003, 1)
            elif ins in (LEAD, FLT):
                t = q(d + .2)
                vib = np.cumsum(1 + .0045 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .22) * 3, 0, 1)) / sr
                pw = 1.15 if ins == LEAD else 2.3
                w = sum(np.sin(2 * np.pi * f * k * vib) / k ** pw * np.exp(-k * f / 7000) for k in range(1, 12 if ins == LEAD else 6))
                if ins == FLT:
                    w = w + np.convolve(r.normal(size=len(t)), np.ones(6) / 6, 'same') * .07
                a = w * np.minimum(t / .035, 1) * np.clip((d + .2 - t) / .2, 0, 1) * (.75 + .25 * np.exp(-t * 4))
            elif ins == BASS:
                t = q(d + .25)
                a = np.tanh(1.5 * sum(np.sin(ph(t, k)) / k ** 1.5 for k in (1, 2, 3, 4))) * np.exp(-t * 2.2) * np.clip((d + .25 - t) / .1, 0, 1) * np.minimum(t / .005, 1)
            elif ins == KICK:
                t = q(.32)
                a = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 34) + 46) / sr) * np.exp(-t * 11)
            elif ins == SNR:
                t = q(.26)
                a = r.normal(size=len(t)) * np.exp(-t * 17) * .4 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .6
            else:
                t = q(.09)
                a = np.diff(r.normal(size=len(t) + 1)) * np.exp(-t * 52) * .4
            cache[key] = a
        a = cache[key] * v * {PAD: .3, PLK: .5, LEAD: .36, BASS: .55, BELL: .55, KICK: .85, SNR: .6, HAT: .5, FLT: .55}[ins]
        i = int(s * sp * sr)
        p = pan[ch] * np.pi / 2
        st = np.stack([a * np.cos(p), a * np.sin(p)], 1)
        out[i:i + len(a)] += st
        send[i:i + len(a)] += st * {PAD: .5, PLK: .45, LEAD: .4, BELL: .6, FLT: .5, SNR: .25}.get(ins, .04)
    d = int(sp * 3 * sr)                       # dotted-eighth ping-pong delay
    for k in range(1, 4):
        out[d * k:] += send[:-d * k, ::-1 if k % 2 else 1] * .33 ** k
    t = np.arange(int(2.2 * sr)) / sr          # noise-burst reverb
    n2 = 1 << int(np.ceil(np.log2(len(out) + len(t))))
    for c in (0, 1):
        ir = r.normal(size=len(t)) * np.exp(-t * 3.0)
        ir = np.convolve(ir, np.ones(5) / 5, 'same') / np.sqrt(len(t)) * 2.6
        out[:, c] += np.fft.irfft(np.fft.rfft(send[:, c], n2) * np.fft.rfft(ir, n2), n2)[:len(out)] * .5
    loop = out[:N].copy()
    loop[:len(out) - N] += out[N:]             # wrap tails so the track loops cleanly
    return np.tanh(loop / np.abs(loop).max() * 1.35) * .8, sr


# ------------------------------------------------------------------ effects
def sfx(sr):
    r = np.random.RandomState(9)
    q = lambda s: np.arange(int(s * sr)) / sr
    sw = lambda t, f: np.sin(2 * np.pi * np.cumsum(f) / sr)
    lp = lambda a, k: np.convolve(a, np.ones(k) / k, 'same')
    e = {}
    fade = lambda t: np.clip((t[-1] - t) / .03, 0, 1) * np.minimum(t / .002, 1)

    def tones(ns, step, ln, dec=7, h=.35):
        t = q(step * (len(ns) - 1) + ln)
        a = np.zeros(len(t))
        for i, n in enumerate(ns):
            i0 = int(i * step * sr)
            u = t[:len(t) - i0]
            f = 440 * 2 ** ((n - 69) / 12)
            a[i0:] += (np.sin(2 * np.pi * f * u) + h * np.sin(4 * np.pi * f * u) + h * .5 * np.sin(6 * np.pi * f * u)) * np.exp(-u * dec) * np.minimum(u / .003, 1)
        return a * fade(t)
    t = q(.22); e['jump'] = sw(t, 260 + 900 * t / .22) * np.exp(-t * 9) * fade(t)
    t = q(.09); e['step'] = lp(r.normal(size=len(t)), max(2, sr // 4000)) * np.exp(-t * 55)
    t = q(.5); w = lp(r.normal(size=len(t)), max(2, sr // 3000)); e['jet'] = w * .8
    e['crystal'] = tones([88, 95, 100], .055, .4, 9)
    e['blip'] = tones([84], .1, .07, 30)
    e['open'] = tones([76, 83], .05, .12, 20)
    e['back'] = tones([79, 72], .05, .12, 20)
    t = q(.25); e['scan'] = (sw(t, 900 + 300 * np.sin(2 * np.pi * 12 * t)) * .5) * fade(t)
    e['found'] = tones([76, 79, 83, 88, 91], .085, .8, 5)
    e['pylon'] = tones([52, 59, 64, 71, 76, 83], .1, 1.0, 3.5, .6)
    e['shard'] = tones([72, 76, 79, 84, 79, 84, 88, 91, 96], .11, 1.4, 3, .5)
    t = q(.35); e['hurt'] = np.sign(sw(t, 420 * np.exp(-t * 5) + 60)) * .6 * np.exp(-t * 8) + r.normal(size=len(t)) * .2 * np.exp(-t * 14)
    t = q(1.3); e['boost'] = lp(r.normal(size=len(t)), max(2, sr // 2400)) * np.minimum(t / .15, 1) * np.exp(-t * 2.4) * 1.4 + sw(t, 90 + 260 * t) * .3 * np.exp(-t * 2)
    t = q(1.1); e['land'] = lp(r.normal(size=len(t)), max(2, sr // 1500)) * np.exp(-t * 3.2) * 1.3 + sw(t, 240 * np.exp(-t * 2) + 40) * .4 * np.exp(-t * 3)
    t = q(.4); e['pulse'] = sw(t, 1500 * np.exp(-t * 9) + 140) * np.exp(-t * 6)
    t = q(.3); e['chirp'] = sw(t, 1300 + 500 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t / .3) ** 2 * .7
    t = q(.45); e['growl'] = np.tanh(3 * sw(t, 95 + 35 * np.sin(2 * np.pi * 3 * t) + 12 * np.sin(2 * np.pi * 31 * t))) * np.sin(np.pi * t / .45) * .6
    t = q(.5); e['splash'] = r.normal(size=len(t)) * np.exp(-t * 8) * np.minimum(t / .02, 1) * .6
    e['buy'] = tones([79, 84, 88, 91], .06, .5, 8)
    e['deny'] = tones([55, 51], .1, .2, 10, .8)
    e['heal'] = tones([72, 79, 84], .07, .5, 7)
    return {k: np.clip(v / max(np.abs(v).max(), 1e-6) * .85, -1, 1) for k, v in e.items()}


def wav(path, a, sr):
    import wave
    a = np.asarray(a)
    w = wave.open(path, 'wb')
    w.setnchannels(1 if a.ndim == 1 else 2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32700).astype('<i2').tobytes())
    w.close()


def build_ds(out):
    os.makedirs(out, exist_ok=True)
    for k, s in SONGS.items():
        write_xm(f'{out}/{k}.xm', k, s)
    for k, a in sfx(11025).items():
        wav(f'{out}/{k}.wav', a, 11025)


def build_3ds(out, songs=None):
    os.makedirs(out, exist_ok=True)
    for k in songs or SONGS:
        a, sr = render(SONGS[k])
        wav(f'{out}/{k}.wav', a, sr)
        subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{out}/{k}.wav', '-c:a', 'libvorbis', '-q:a', '3', '-map_metadata', '-1', f'{out}/{k}.ogg'])
        os.remove(f'{out}/{k}.wav')
    for k, a in sfx(22050).items():
        open(f'{out}/{k}.pcm', 'wb').write((a * 32000).astype('<i2').tobytes())


if __name__ == '__main__':
    build_ds(sys.argv[1] + '/ds')
    build_3ds(sys.argv[1] + '/3ds')
