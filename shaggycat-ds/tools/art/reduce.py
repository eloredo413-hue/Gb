"""The rendered pictures -> art/*.png at the size the DS shows them: python3 tools/art/reduce.py scenes_dir blocks_dir map_dir"""
import sys,os,glob,re,numpy as np
from PIL import Image
from multiprocessing import Pool
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../art')
def half(a,k):
    a=a.astype(np.float32)/255; a[...,:3]*=a[...,3:]; h,w=a.shape[0]//k,a.shape[1]//k; a=a[:h*k,:w*k].reshape(h,k,w,k,4).mean((1,3)); a[...,:3]/=np.maximum(a[...,3:],1e-4); return np.uint8(np.clip(a,0,1)*255+.5)
def one(j):
    p,k=j; a=np.asarray(Image.open(p).convert('RGBA')); n=os.path.basename(p)
    Image.fromarray(half(a,k)).save(f'{OUT}/{n}',optimize=True); return n
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); J=[]
    for p in sorted(glob.glob(sys.argv[1]+'/*.png')):
        w=Image.open(p).size[0]; n=os.path.basename(p); full=64 if n.startswith(('cloud','orb')) else 256 if n.startswith('far6') else 512; J.append((p,w//full))
    for p in sorted(glob.glob(sys.argv[2]+'/*.png')): n=os.path.basename(p); J.append((p,3 if n.startswith('prop') else 4))
    for p in sorted(glob.glob(sys.argv[3]+'/*.png')) if len(sys.argv)>3 else (): J.append((p,2))
    with Pool(4) as q: print(len(q.map(one,J)))
