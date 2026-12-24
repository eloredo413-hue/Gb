"""The rendered pictures, packed small enough to keep: python3 tools/keep.py  (build/art/*.png -> art/*.webp, only what is newer)"""
import os,glob
from PIL import Image
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__))+'/../'
def one(p):
    o=H+'art/'+os.path.basename(p)[:-4]+'.webp'
    if os.path.exists(o) and os.path.getmtime(o)>=os.path.getmtime(p): return 0
    Image.open(p).save(o,quality=93,method=4,exact=False); return 1
if __name__=='__main__':
    with Pool(3) as p: print(sum(p.map(one,sorted(glob.glob(H+'build/art/*.png')),1)),'kept')
