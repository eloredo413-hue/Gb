"""Packs a game's files so that the download stays small. pack3.py FROM TO: every file but music and effects is squeezed: 'SQ01', real size, zlib."""
import os,sys,zlib,struct
from multiprocessing import Pool
def one(a):
    s,d=a
    if os.path.exists(d) and os.path.getmtime(d)>=os.path.getmtime(s): return
    b=open(s,'rb').read(); b=b if s.endswith(('.ogg','.pcm')) else b'SQ01'+struct.pack('<I',len(b))+zlib.compress(b,9)
    open(d+'~','wb').write(b); os.replace(d+'~',d)
if __name__=='__main__':
    s,d=sys.argv[1:]; os.makedirs(d,exist_ok=True); L=sorted(os.listdir(s))
    for f in set(os.listdir(d))-set(L): os.remove(f'{d}/{f}')
    with Pool(4) as p: p.map(one,[(f'{s}/{f}',f'{d}/{f}') for f in L],4)
