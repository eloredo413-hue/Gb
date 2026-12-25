"""Models for the phones, from the same formulas as on the 3DS, but finer, with pictures twice as large: python3 models.py new|3d out_dir [names]"""
import phone,os,sys,time,pickle,struct,json
os.environ.setdefault('CATSS','2')
import hd; hd.TS=8; hd.SUB=3; hd.EDGE=12
import numpy as np
from multiprocessing import Pool
import assets; assets.CK=phone.CKP
import build_3d as B, build_new3 as N; B.CK=N.CK=phone.CKP
def model_(n):
    f=B.fn(n)
    for s in([(256,256)] if n in('cat','king') else [(64,64),(128,64),(128,128),(128,256),(256,256)]):
        try: at,ms=hd.build([f],*s); break
        except ValueError: continue
    m=ms[0]; b=m.pack(); return b,np.uint8(np.clip(hd.picture(at),0,255)),s,m.levels
def specks(p):
    """single dark dots in the middle of a light area are leftovers"""
    from scipy.ndimage import median_filter as mf
    l=p[...,:3].mean(-1); m=np.stack([mf(p[...,k],5) for k in range(3)],-1); q=m.mean(-1); s=(l<.62*q)&(q>120)&(np.stack([np.roll(l,(a,b),(0,1))<.75*q for a,b in((0,2),(0,-2),(2,0),(-2,0),(2,2),(2,-2),(-2,2),(-2,-2))]).sum(0)==0); p=p.copy(); p[s,:3]=m[s]; return p
SMALL=0; FULL={'cat','king'}                                                # SMALL: all but the two heroes take pictures half as large (for screens of 720 lines)
def model(a):
    n,R=a; key=(N.key(n) if N.own(n) else B.key3(n) if n in B.parts()[0] else B.stamp(*[q for q in B.TOOLS if not q.endswith('scene3.py')]))+f'{hd.TS}{hd.SUB}'
    b,p,s,levels=B.cached('p_'+n,key,model_,n); q=struct.unpack('<8I',b[:32]); P=np.frombuffer(b,np.dtype([('p','<f4',3),('r','V16')]),q[7],q[5])['p']; a=(p[...,3]<250).any(); z=specks(p.astype(float))
    if SMALL and n not in FULL and min(p.shape[:2])>=512: w_=phone.half(z[...,3:]+.01); z=np.concatenate([phone.half(z[...,:3]*(z[...,3:]+.01))/w_,w_],-1)
    phone.write(f'{R}/{n}.mdl',b); phone.tex(f'{R}/{n}.tx',z if a else z[...,:3],*s); return n,levels,len(b),[float(x) for x in(*P.min(0),*P.max(0))],p.shape[:2]
def names():
    ML=[]
    for n in N.THINGS+N.NCAST+['islet','balloon','cottage2','tower']+[n for w in N.WORLDS for n in w]+[N.named(n) for n in N.MAPS]: n not in ML and ML.append(n)
    return ML
def make(ML,R,procs=4,small=0):
    global SMALL; SMALL=small
    with Pool(procs) as p: return p.map(model,[(n,R) for n in sorted(ML,key=lambda n:n not in('cat','king','cottage','castle'))],1)
if __name__=='__main__':
    t=time.time(); R=sys.argv[2]; os.makedirs(R,exist_ok=True); ML=sys.argv[3:] or names(); M=make(ML,R); pickle.dump(M,open(phone.CKP+'/models_'+sys.argv[1],'wb')) if not sys.argv[3:] else 0
    print(round(time.time()-t),'s',' '.join(f'{m[0]}:{m[1][0]}/{m[4][1]}x{m[4][0]}' for m in M))
