"""Files for the 3DS: textures (packed by tex3ds), pictures of models for icons and for looking at them, letters."""
import os,struct,subprocess,tempfile,ctypes
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import hd,kit
T3=os.environ.get('DEVKITPRO','/opt/devkitpro')+'/tools/bin/tex3ds'; FMT=dict(rgba8=0,rgb8=1,rgba5551=2,rgb565=3,rgba4=4,la8=5,l8=7,a8=8,la4=9,etc1=12,etc1a4=13); BPP=dict(rgba8=32,rgb8=24,rgba5551=16,rgb565=16,rgba4=16,la8=16,l8=8,a8=8,la4=8,etc1=4,etc1a4=8)
CK=os.path.join(hd.H3,'../build/cache'); os.makedirs(CK,exist_ok=True)
def tex(path,c,w=None,h=None,fmt=None,mip=True,q='high',most=9):
    """c: height x width x 3 or 4, 0..255. w, h: its size in the dots the games count in"""
    c=np.uint8(np.clip(np.asarray(c,float),0,255)+.5) if c.dtype!=np.uint8 else c; H,W=c.shape[:2]; al=c.shape[2]==4 and (c[...,3]<255).any(); c=c if al else c[...,:3]; fmt=fmt or ('etc1a4' if al else 'etc1'); w,h=w or W//4,h or H//4; import hashlib; assert W&(W-1)==0 and H&(H-1)==0 and max(W,H)<=1024,(path,W,H)
    key=hashlib.sha1(c.tobytes()+repr((c.shape,fmt,mip,q)).encode()).hexdigest(); cp=f'{CK}/{key}.raw'
    if not os.path.exists(cp):
        with tempfile.TemporaryDirectory() as d: Image.fromarray(c).save(d+'/a.png'); subprocess.check_call([T3,'-r','-f',fmt,'-q',q,'-z','none',*(['-m','gaussian'] if mip else []),'-o',d+'/a.raw',d+'/a.png']); os.replace(d+'/a.raw',cp+str(os.getpid())) if os.stat(d).st_dev==os.stat(CK).st_dev else open(cp+str(os.getpid()),'wb').write(open(d+'/a.raw','rb').read()); os.replace(cp+str(os.getpid()),cp)
    r=open(cp,'rb').read(); r=r[4:] if len(r)&4 else r; n=0; lv=0; a,b=W,H
    while True:
        n+=a*b*BPP[fmt]//8
        if n>=len(r) or not mip: break
        a//=2; b//=2; lv+=1
    assert n==len(r),(path,n,len(r)); lv=min(lv,most); r=r[:sum((W>>i)*(H>>i)*BPP[fmt]//8 for i in range(lv+1))]; b=struct.pack('<8H',w,h,W,H,FMT[fmt],lv,int(al),0)+r
    if not os.path.exists(path) or open(path,'rb').read()!=b: open(path,'wb').write(b)
    return len(b)
def write(path,b):
    if not os.path.exists(path) or open(path,'rb').read()!=b: open(path,'wb').write(b)
    return len(b)
SKY,GND,SUN_=np.array([1.,1.,1.02]),np.array([.62,.58,.60]),np.array([.95,.90,.84])
def look(m,pic,w,h,yaw=25,pitch=10,eye='open',anim=None,frame=0,zoom=1.,at=None,SS=3,only=None,light=(-.45,.75,.65),fit=True):
    """a picture of a model as the 3DS lights it -> h w 4, 0..1"""
    P=[];U=[];N=[]
    for nm,L in m.lists.items():
        if nm!='main' and nm!=eye: continue
        m._normals(L)
        for q in L:
            p=q['P']; r,c=p.shape[:2]; n=q.get('N0',q.get('N')); n=np.zeros_like(p) if n is None else n
            if anim is not None:
                A=[a for a in m.anims if a[0]==anim][0][1][frame]; R=A[:,:3]; T=A[:,3]; w1=np.asarray(q['w'],float)[:,None,None]; f=lambda b,v,t:np.einsum('ric,rcd->rid',v,R[b])+(T[b][:,None] if t else 0); b0,b1=np.asarray(q['b0']),np.asarray(q['b1']); p,n=f(b0,p,1)*(1-w1)+f(b1,p,1)*w1,f(b0,n,0)*(1-w1)+f(b1,n,0)*w1
            u=np.stack([q['TX'],q['TY']],-1); ix=[(slice(None,-1),slice(None,-1)),(slice(None,-1),slice(1,None)),(slice(1,None),slice(1,None)),(slice(1,None),slice(None,-1))]; o=[(0,1,2),(0,2,3)]; o=[t[::-1] for t in o] if q['flip'] else o
            if q['hard'] and q.get('N0') is None: g=np.cross(p[ix[1]]-p[ix[0]],p[ix[3]]-p[ix[0]]); g=kit.norm(-g if q['flip'] else g)
            else: g=None
            for t in o: P.append(np.stack([p[ix[k]] for k in t],2).reshape(-1,3,3)); U.append(np.stack([u[ix[k]] for k in t],2).reshape(-1,3,2)); N.append((np.stack([g]*3,2) if g is not None else np.stack([n[ix[k]] for k in t],2)).reshape(-1,3,3))
    P,U,N=(np.concatenate(v) for v in(P,U,N)); M=kit.rot(pitch,0,0)@kit.rot(0,yaw,0); Q=P@M.T; NN=N@M.T; lo,hi=Q.reshape(-1,3).min(0),Q.reshape(-1,3).max(0); mid=(lo+hi)/2 if at is None else M@np.asarray(at,float); k=zoom*min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))*.94 if at is None else zoom
    x=(np.arange(w*SS)+.5)/SS-w/2; y=h/2-(np.arange(h*SS)+.5)/SS; X,Y=np.meshgrid(x/k+mid[0],y/k+mid[1]); O=np.stack([X,Y,np.full_like(X,hi[2]+5)],-1).reshape(-1,3).astype(np.float32); D=np.tile(np.float32([[1e-5,1e-5,-1]]),(len(O),1)); L=hd.clib(); L.cast.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int]+[ctypes.c_void_p]*2; T=np.ascontiguousarray(Q,np.float32); t=L.tree(T.ctypes.data,len(T)); I=np.zeros(len(O),np.int32); B=np.zeros((len(O),2),np.float32); L.cast(t,O.ctypes.data,D.ctypes.data,len(O),I.ctypes.data,B.ctypes.data)
    for _ in range(6 if pic.shape[2]>3 and (pic[...,3]<128).any() else 0):                      # clear parts let what is behind them show
        j=np.flatnonzero(I>=0); b_=B[j]; uv=(U[I[j]]*np.stack([1-b_.sum(1),b_[:,0],b_[:,1]],1)[...,None]).sum(1).astype(int); j=j[pic[np.clip(uv[:,1],0,pic.shape[0]-1),np.clip(uv[:,0],0,pic.shape[1]-1),3]<115]
        if not len(j): break
        b_=B[j]; z=(Q[I[j]]*np.stack([1-b_.sum(1),b_[:,0],b_[:,1]],1)[...,None]).sum(1)[:,2]; o=O[j].copy(); o[:,2]=z-.002; o=np.ascontiguousarray(o,np.float32); d=np.ascontiguousarray(D[j]); i_=np.zeros(len(j),np.int32); c_=np.zeros((len(j),2),np.float32); L.cast(t,o.ctypes.data,d.ctypes.data,len(j),i_.ctypes.data,c_.ctypes.data); I[j]=i_; B[j]=c_
    L.untree(t)
    s=I>=0; i=I[s]; b=B[s]; wv=np.stack([1-b.sum(1),b[:,0],b[:,1]],1)[...,None]; uv=(U[i]*wv).sum(1); n=kit.norm((NN[i]*wv).sum(1)); p=(Q[i]*wv).sum(1); uv=uv-.5; t0=np.floor(uv).astype(int); tf=uv-t0; g=lambda a,b:pic[np.clip(t0[:,1]+b,0,pic.shape[0]-1),np.clip(t0[:,0]+a,0,pic.shape[1]-1)].astype(float)/255; fx,fy=tf[:,:1],tf[:,1:]; c=(g(0,0)*(1-fx)+g(1,0)*fx)*(1-fy)+(g(0,1)*(1-fx)+g(1,1)*fx)*fy
    ao,_=hd.light(T,p+n*.01,n,32,.8); ao=.30+.70*np.clip(ao*1.12,0,1); l=kit.norm(light); up=M@np.array([0,1.,0]); sk=(.5+.5*n@up)[:,None]; di=np.clip((n@l)*.75+.25,0,1)[:,None]; rim=(1-np.clip(n[:,2],0,1))[:,None]**4*.5; e=((GND+(SKY-GND)*sk)*ao[:,None]*.62+SUN_*di*(.5+.5*ao[:,None])*.62+rim*ao[:,None]*.6)
    im=np.zeros((h*w*SS*SS,4)); al=np.ones(len(c)) if c.shape[1]<4 else c[:,3]>.45; im[s]=np.concatenate([np.clip(c[:,:3]*e,0,1),np.asarray(al,float)[:,None]],1); im=im.reshape(h,SS,w,SS,4); a=im[...,3].mean((1,3)); return np.concatenate([(im[...,:3]*im[...,3:]).sum((1,3))/np.maximum(im[...,3].sum((1,3)),1e-6)[...,None],a[...,None]],-1)
def one(f,w=128,h=128): at,ms=hd.build([f],w,h); return ms[0],hd.picture(at)
def sheet(fs,path,sz=300,views=((25,8),),bg=(150,196,232),anim=None,frame=0):
    """what models look like, side by side"""
    from multiprocessing import Pool
    global _job
    def _job(a):
        f,(y,p)=a
        for s in((128,128),(128,256),(256,256)):
            try: m,pic=one(f,*s); break
            except ValueError: continue
        an=anim if any(q[0]==anim for q in m.anims) else (m.anims[0][0] if m.anims else None); return look(m,pic,sz,sz,y,p,anim=an,frame=frame)
    J=[(f,v) for f in fs for v in views]
    with Pool(4) as p: R=p.map(_job,J,1)
    c=max(len(views),min(6,len(J))) if len(views)==1 else len(views); r=-(-len(J)//c); W=np.ones((r*sz,c*sz,3))*np.array(bg)/255
    for i,q in enumerate(R): y,x=i//c*sz,i%c*sz; W[y:y+sz,x:x+sz]=W[y:y+sz,x:x+sz]*(1-q[...,3:])+q[...,:3]*q[...,3:]
    Image.fromarray(np.uint8(W*255)).save(path)
if __name__=='__main__':
    import sys,shaggy,foes,props; F={}; [F.update({k:v for k,v in vars(m).items() if callable(v)}) for m in(props,foes,shaggy)]; V=((25,8),(90,4),(180,8)) if '-3' in sys.argv else ((25,8),); an=[a[2:] for a in sys.argv if a.startswith('a=')]; sheet([F[n] for n in sys.argv[2:] if n in F],sys.argv[1],320,V,anim=an[0] if an else None)
