"""contact sheet of every model:  preview.py out.png [detail] [names...]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
import models, textures
from core import *
S = 200
def job(a):
    n, D = a
    m = models.assembled(n, D)
    return models.render(m, textures.atlas(256), textures.foliage(64), S, ss=2), len(m.f)
if __name__ == '__main__':
    D = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    t = sys.argv[3:] or ['hero'] + [n for n in models.NAMES if not n.endswith(('_leg', '_wing')) and not n.startswith(('hero', 'orb', 'ring'))]
    k = min(9, len(t))
    out = np.zeros((-(-len(t) // k) * S, k * S, 3)) + rgb('4a5a78')
    with ProcessPoolExecutor() as ex:
        for i, (im, n) in enumerate(ex.map(job, [(x, D) for x in t])):
            y, x = i // k * S, i % k * S
            out[y:y + S, x:x + S] = lerp(out[y:y + S, x:x + S], im[..., :3], im[..., 3:])
            print(t[i], n, end='  ')
    Image.fromarray(np.uint8(out * 255)).save(sys.argv[1])
