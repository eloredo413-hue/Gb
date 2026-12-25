"""The files of the computer version: the pictures that only phones can read (ETC) become photographs (JPEG), the brighter greens of fresh.py go in.
python3 tools/computer.py new|3d out [largest] [quality]      (needs texture2ddecoder; its place may be given in T2D)"""
import os,sys,struct,io,concurrent.futures as cf
if os.environ.get('T2D'): sys.path.insert(0,os.environ['T2D'])
import numpy as np, texture2ddecoder as T, fresh as FR
from PIL import Image,ImageFile
ImageFile.MAXBLOCK=1<<24
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/modern/'
STAGE=('lip1','fill1','fill3','fill4','top4')
def jpg(a,q,sub): f=io.BytesIO(); Image.fromarray(a).save(f,'JPEG',quality=q,subsampling=sub,optimize=True); return f.getvalue()
def fit(a,big):
    h,w=a.shape[:2]; k=max(1,-(-max(h,w)//big)) if big else 1
    while k&(k-1): k+=1
    return a if k==1 else np.uint8(a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k,-1).mean((1,3))+.5).squeeze()
def bgra(d,w,h): return np.frombuffer(d,np.uint8).reshape(h,w,4)[...,[2,1,0,3]]
def conv(p,big=0,q=90):
    b=open(p,'rb').read(); h=list(struct.unpack('<8H',b[:16])); w,k,f=h[2],h[3],h[4]; s=b[16:]; n=((w+3)//4)*((k+3)//4)*8; a=None; big_=big if not p.endswith(('font.tx','buttons.tx','logo.tx','logo3.tx','map.tx')) else 0
    if p.endswith('.nx'):
        if f!=7: return b if not big_ or max(w,k)<=big_ else shrink(b,h,big_,q)
        g=bgra(T.decode_eacrg(s[:2*n],w,k),w,k); c=np.dstack((g[...,0],g[...,1],np.full(g.shape[:2],128,np.uint8))); c=fit(c,big_); h[2],h[3]=c.shape[1],c.shape[0]; h[4],h[5]=8,1; j=jpg(c,q-1,0); return struct.pack('<8H',*h)+struct.pack('<I',len(j))+j
    if f in(2,3):
        c=bgra(T.decode_etc1(s[:n],w,k),w,k)[...,:3]
        if f==3:
            z=0
            for l in range(h[5]+1): z+=((max(1,w>>l)+3)//4)*((max(1,k>>l)+3)//4)*8
            a=bgra(T.decode_etc1(s[z:z+n],w,k),w,k)[...,1]
    elif f==6: c=bgra(T.decode_etc2a8(s[:2*n],w,k),w,k); a=c[...,3]; c=c[...,:3]
    elif f==0: c=np.frombuffer(s[:w*k*4],np.uint8).reshape(k,w,4); a=c[...,3]; c=c[...,:3]; q=94
    elif f==8: return b if not big_ or max(w,k)<=big_ else shrink(b,h,big_,q)
    else: return b
    if h[6] and a is None: a=np.full(c.shape[:2],255,np.uint8)
    c=np.ascontiguousarray(fit(c,big_)); h[2],h[3]=c.shape[1],c.shape[0]; h[4]=8; j=jpg(c,q,0 if q>91 else 2); return struct.pack('<8H',*h)+struct.pack('<I',len(j))+j+(jpg(np.ascontiguousarray(fit(a,big_)),q,0) if a is not None else b'')
def shrink(b,h,big,q):
    n=struct.unpack('<I',b[16:20])[0]; c=fit(np.asarray(Image.open(io.BytesIO(b[20:20+n])).convert('RGB')),big); a=fit(np.asarray(Image.open(io.BytesIO(b[20+n:])).convert('L')),big) if len(b)-20-n>8 else None; h=h[:]; h[2],h[3]=c.shape[1],c.shape[0]; j=jpg(np.ascontiguousarray(c),q,2 if h[6] or h[7] else 0); return struct.pack('<8H',*h)+struct.pack('<I',len(j))+j+(jpg(np.ascontiguousarray(a),q,0) if a is not None else b'')
def job(a):
    src,dst,big,q=a; b=conv(src,big,q) if src[-3:] in('.tx','.nx') else open(src,'rb').read(); open(dst,'wb').write(b); n=os.path.basename(dst)[:-3]
    if '/new/' in src and src.endswith('.tx') and n in STAGE:      # the ground of the stages of New Shaggy Cat: as fresh as the rest
        k='m_'+n; FR.stone(dst,dst,*FR.STONE[k]) if k in FR.STONE else FR.one(dst,dst,*FR.SET[k])
    return os.path.getsize(dst)
if __name__=='__main__':
    G,out=sys.argv[1:3]; big=int(sys.argv[3]) if len(sys.argv)>3 else 0; q=int(sys.argv[4]) if len(sys.argv)>4 else 90; os.makedirs(out,exist_ok=True); full=os.path.dirname(D[:-1])+'/build/apk-'+('new' if G=='new' else '3d')+'-m/assets/'; F={}
    for d in (full,D+G+'/',D+('pcn/' if G=='new' else 'pc/')):
        for n in sorted(os.listdir(d)):
            if d==full or n in F: F[n]=d+n
    if G=='new': F['top1.tx']=F['m_top1.tx']; F['top1.nx']=F['m_top1.nx']      # what he stands on is the lawn that goes on behind him
    for n in os.listdir(out):
        if n not in F: print('left over:',n)
    with cf.ProcessPoolExecutor(4) as e: z=list(e.map(job,[(F[n],out+'/'+n,big,q) for n in F],chunksize=8))
    print(G,len(F),'files',sum(z)>>20,'MB')
