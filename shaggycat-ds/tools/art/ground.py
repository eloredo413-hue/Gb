"""The ground of the map: python3 tools/art/ground.py map_dir. The models stand on their own shadows; where they stand it is never black"""
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
from reduce import OUT,half
d=sys.argv[1]; a,b=[np.asarray(Image.open(f'{d}/{n}.png').convert('RGBA'),float)/255 for n in('map','mapbare')]
r=np.clip((a[...,:3]+.02)/(b[...,:3]+.02),0,1.05); l=r.mean(-1); k=np.clip(l,.50,1.05); k=np.where(l<.50,gf(k,2.),k); t=np.array([.94,.97,1.06]); c=b[...,:3]*(k[...,None]**np.where(k[...,None]<1,1/t,1)); o=np.concatenate([np.clip(c,0,1),b[...,3:]],-1)
Image.fromarray(half(np.uint8(o*255+.5),a.shape[1]//512)).save(OUT+'/map.png',optimize=True)
import shutil; shutil.copy(d+'/map.json',OUT+'/map.json')
