"""Shared maths for the asset pipeline: noise and the cube-sphere grid."""
import numpy as np

# cube faces as (normal, u axis, v axis); must match common/sphere.c
FACES = np.array([
    [[1, 0, 0], [0, 0, -1], [0, 1, 0]],
    [[-1, 0, 0], [0, 0, 1], [0, 1, 0]],
    [[0, 1, 0], [1, 0, 0], [0, 0, -1]],
    [[0, -1, 0], [1, 0, 0], [0, 0, 1]],
    [[0, 0, 1], [1, 0, 0], [0, 1, 0]],
    [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]], float)
WA, WB = 1.2732, 0.2732      # grid warp a = x*(WA - WB*x^2): evens out cell sizes


def unwarp(a):
    x = np.array(a, float)
    for _ in range(12):
        x -= (x * (WA - WB * x * x) - a) / (WA - 3 * WB * x * x)
    return x


def norm(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def grid_dirs(n, centers=False):
    """(6, n+1, n+1, 3) directions indexed [face][j (v)][i (u)]."""
    a = (np.arange(n) + .5) / n * 2 - 1 if centers else np.linspace(-1, 1, n + 1)
    x = unwarp(a)
    gx, gy = np.meshgrid(x, x)
    out = [f[0] + gx[..., None] * f[1] + gy[..., None] * f[2] for f in FACES]
    return norm(np.array(out))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


class Noise:
    def __init__(self, seed):
        r = np.random.RandomState(seed)
        self.p = np.tile(r.permutation(256), 3)
        self.g = norm(r.normal(size=(256, 3)))
        self.off = r.uniform(0, 100, 3)

    def __call__(self, pos, freq=1.0):
        q = np.asarray(pos) * freq + self.off
        i = np.floor(q).astype(int)
        f = q - i
        i &= 255
        w = f * f * f * (f * (f * 6 - 15) + 10)
        res = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    h = self.p[self.p[self.p[i[..., 0] + dx] + i[..., 1] + dy] + i[..., 2] + dz]
                    d = f - np.array([dx, dy, dz])
                    n = (self.g[h] * d).sum(-1)
                    res = res + n * (w[..., 0] if dx else 1 - w[..., 0]) \
                        * (w[..., 1] if dy else 1 - w[..., 1]) * (w[..., 2] if dz else 1 - w[..., 2])
        return res * 1.6

    def fbm(self, p, freq, oct=4, gain=.5):
        s, a, t = 0, 1, 0
        for k in range(oct):
            s = s + a * self(p, freq * 2 ** k)
            t += a
            a *= gain
        return s / t * 1.4

    def ridge(self, p, freq, oct=3):
        s, a, t = 0, 1, 0
        for k in range(oct):
            s = s + a * (1 - np.abs(self(p, freq * 2 ** k)) * 2)
            t += a
            a *= .5
        return s / t


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def to555(c):
    c = np.clip(np.asarray(c) * 31 + .5, 0, 31).astype(np.uint16)
    return c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10


def to8888(c, a=None):
    c = np.clip(np.asarray(c) * 255 + .5, 0, 255).astype(np.uint8)
    if a is None:
        a = np.full(c.shape[:-1] + (1,), 255, np.uint8)
    return np.concatenate([c, a], -1)
