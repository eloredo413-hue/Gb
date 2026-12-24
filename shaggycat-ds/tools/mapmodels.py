"""The models on the world map. python3 tools/mapmodels.py baked.pkl... keeps what Blender made in art/mapmodels.npz; build_new.py packs them for the DS: their light is in their pictures."""
import sys,os,struct,json,pickle,glob
import numpy as np
from artpack import palette,near_,ART
SHEETS=[('castle flag dead shardp shardt shardv whale rail boat0 boat1 crate fence'.split(),256,256),('house0 house1 house2 house3 house4 clock cottage shack light umbrella'.split(),256,256),('treeg treeo treep bushp bushy pine peak0 peak1 peak2 igloo snowman sunflower shroom tulips'.split(),256,128)]
# leaves come out of the baking dark and speckled (every leaf shades the next): softer, and as bright as on the pre-rendered map. name: (shade, middle, light, how much of the speckle stays)
SOFT=dict(treep=('d8609a','f88cbc','ffc4dc',.30),treeo=('c86420','f09038','ffc470',.30),treeg=('2c8434','4cb43c','94e058',.30),bushp=('2c8c34','50bc3c','90e058',.34),bushy=('2c8c34','50bc3c','90e058',.34),pine=('1c6c50','34906c','ffffff',.55))
def soft(n,q,i=0):
    a=q['img']/255.
    if n in('castle','clock','cottage','shack') or n[:5]=='house':      # black slivers where the baking looked out from inside a wall (only the castle's front, picture 0, has a black mouth)
        L=a@[.3,.59,.11]; b=L<(np.median(L)*.42 if n=='castle' else .085)
        if (n!='castle' or i) and b.any() and b.mean()<.5 and n not in('cottage','shack','clock'): a=np.where(b[...,None],np.median(a[~b],0)*.8,a)
        if n=='castle' and np.ptp(q['P'].reshape(-1,3),0).max()<.5: r=a[...,0]>a[...,2]*1.12; a=np.where(r[...,None],np.median(a[~r],0) if (~r).any() else np.array([.42,.39,.56]),a)      # battlements serve both kinds of towers: no red from one roof
        return a
    if n not in SOFT: return a
    if n!='pine' and n[:4]=='tree' and q['P'][...,1].min()<.5: return np.clip(a*1.25+.03,0,1)      # the trunk
    from scipy.ndimage import gaussian_filter
    hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])/255.; A,B,C=map(hx,SOFT[n][:3]); k=SOFT[n][3]; L=a@[.3,.59,.11]
    if n=='pine': w=np.clip((a.min(-1)-.45)/.25,0,1)[...,None]; g=np.clip(.35+(L-np.median(L))*2.2,0,1)[...,None]; return (A*(1-g)+B*g)*(1-w)+np.maximum(a,.86)*w
    hue=a.max(-1)-a.min(-1); m=np.median(a.reshape(-1,3),0); far=np.abs(a/np.maximum(a.sum(-1,keepdims=True),.05)-m/max(m.sum(),.05)).sum(-1)      # flowers keep their own colour
    r=np.argsort(np.argsort(gaussian_filter(L,(1.1,1.1),mode=('nearest','wrap')).ravel())).reshape(L.shape)/L.size; g=np.clip(r*(1-k)+k*(.5+(L-L.mean())/max(L.std(),.02)*.35),0,1); y=np.linspace(1,0,a.shape[0])[:,None]; g=np.clip(g*.72+y*.34,0,1)[...,None]
    o=np.where(g<.5,A+(B-A)*g*2,B+(C-B)*(g*2-1)); f=((far>.38)&(L>np.median(L)*1.05)&(n[:4]=='bush'))[...,None]; return np.where(f,np.clip(a*1.15+.08,0,1),o)
NAMES=[n for L,_,_ in SHEETS for n in L]
def keep(files):
    D={}
    for f in files: D.update(pickle.load(open(f,'rb')))
    A={}
    for n,L in D.items():
        for i,q in enumerate(L):
            A[f'{n}/{i}/P']=np.float32(q['P']); A[f'{n}/{i}/v']=np.float32(q['v'])
            if q['img'] is None: A[f'{n}/{i}/share']=np.int32(q['share'])
            else: A[f'{n}/{i}/img']=np.uint8(q['img']*255+.5)
    np.savez_compressed(ART+'mapmodels.npz',**A); print(len(D),'models, missing:',[n for n in NAMES if n not in D])
def load():
    Z=np.load(ART+'mapmodels.npz'); D={}
    for k in Z.files: n,i,w=k.split('/'); D.setdefault(n,{}).setdefault(int(i),{})[w]=Z[k]
    return {n:[L[i] for i in sorted(L)] for n,L in D.items()}
def pack(L,AT):
    """one display list: strips across every row, no lights"""
    allp=np.vstack([q['P'].reshape(-1,3) for q in L]); sc=max(1.,np.abs(allp).max()/7.9); C=[]; polys=0
    for i,q in enumerate(L):
        P=np.clip(np.round(q['P']/sc*4096),-32767,32767).astype(int)&0xffff; r,c=P.shape[:2]; x,y,w,h=AT[int(q.get('share',i))]; g=lambda n:1. if n>5 else .75 if n>3 else .5; U=np.round((x+g(w)+np.linspace(0,1,c)*(w-2*g(w)))*16).astype(int); W=np.round((y+g(h)+(1-q['v'])*(h-2*g(h)))*16).astype(int)      # a little inside its picture: a face seen from the side never shows the one next to it
        for j in range(r-1):
            C.append((0x40,[3])); polys+=c-1
            for k in range(c):
                for a in(j+1,j): C.append((0x22,[int(U[k])|int(W[a])<<16])); p=P[a,k]; C.append((0x23,[int(p[0])|int(p[1])<<16,int(p[2])]))
    while len(C)%4: C.append((0,[]))
    w=[]
    for i in range(0,len(C),4): g=C[i:i+4]; w.append(sum(a<<8*k for k,(a,_) in enumerate(g))); [w.extend(a) for _,a in g]
    return np.array([0,int(round(sc*4096)),1,int(np.linalg.norm(allp,axis=1).max()*4096),0,0,polys,0,10,len(w)]+w,'<u4').tobytes(),polys
def build():
    """-> [(texture, [(name, model, faces)])]"""
    D=load(); R=[]
    for names,W,H in SHEETS:
        J=sorted([(-q['img'].shape[0],-q['img'].shape[1],n,i) for n in names for i,q in enumerate(D[n]) if 'img' in q]); AT={}; im=np.zeros((H,W,3)); on=np.zeros((H,W),bool); free=[]; y=0      # rows of falling height, every new one goes into the first gap that takes it
        for h,w,n,i in J:
            h,w=-h,-w; f=next((s for s in free if s[1]>=h and W-s[2]>=w),None)
            if f is None:
                f=[y,h,0]; free.append(f); y+=h
                if y>H: raise ValueError(f'sheet full: {names[0]} {y}')
            AT.setdefault(n,{})[i]=(f[2],f[0],w,h); a=soft(n,D[n][i],i); im[f[0]:f[0]+h,f[2]:f[2]+w]=a; on[f[0]:f[0]+h,f[2]:f[2]+w]=1; f[2]+=w
        X=np.clip((im-.5)*1.06+.515,0,1); P=palette(X[on],256); P=np.vstack([P,np.zeros((256-len(P),3))]); I=near_(P,X.reshape(-1,3)).reshape(H,W); I[~on]=0; c=np.clip(np.round(P*31),0,31).astype(int); p=(c[:,0]|c[:,1]<<5|c[:,2]<<10).astype('<u2').tobytes()
        R.append((struct.pack('<HHHHI',W,H,4,256,W*H)+p+I.astype(np.uint8).tobytes(),[(n,*pack(D[n],AT[n])) for n in names])); print('map sheet',names[0],y,'of',H,sum(q[2] for q in R[-1][1]),'faces')
    return R
def places(): return json.load(open(ART+'map.json'))
if __name__=='__main__': keep([f for a in sys.argv[1:] for f in sorted(glob.glob(a))])
