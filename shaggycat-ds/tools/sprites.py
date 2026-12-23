"""The enemies of New Shaggy Cat as small pictures: detailed 3D models, posed, lit and drawn here at eight times the size, then reduced to sprites."""
import os,ctypes,subprocess,struct
from kit import *
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
import foes,lz,soft
HERE=os.path.dirname(os.path.abspath(__file__)); SO=HERE+'/../build/raster.so'; SS=8
def clib():
    if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(HERE+'/raster.c'): os.makedirs(os.path.dirname(SO),exist_ok=True); t=SO+str(os.getpid()); subprocess.check_call(['gcc','-O3','-ffast-math','-shared','-fPIC','-o',t,HERE+'/raster.c','-lm']); os.replace(t,SO)
    return ctypes.CDLL(SO)
class Big(Model):
    """the same model builder, but every surface is kept fine and round instead of as a few polygons"""
    def __init__(s,at,J=None): super().__init__(at,J); s.parts=[]; s.pics=[]
    def surf(s,f,nu,nv,paint,tex=(32,32),bones=None,sym=True,twin=False,rows=None,cols=None,hard=False,wrap=True,flip=False,lift=0,share=None,key=False):
        us=np.linspace(0,1,nu+1) if cols is None else np.array(cols,float); vs=np.linspace(0,1,nv+1) if rows is None else np.array(rows,float); nv=len(vs)-1
        if share is None:
            w,h=max(48,tex[0]*4),max(48,tex[1]*4); tu=np.linspace(0,1,w); tv=np.linspace(0,1,h); A,B=np.meshgrid(tu*.5 if sym else us[0]+(us[-1]-us[0])*tu,vs[0]+(vs[-1]-vs[0])*tv); Q=f(A,B); e=2e-3; va,vb=np.clip(B-e,0,1),np.clip(B+e,0,1); N=norm(np.cross(f(A+e,B)-f(A-e,B),f(A,vb)-f(A,va))); N=-N if flip else N
            c=np.asarray(paint(Q,N,A,B),float); c=np.broadcast_to(c,Q.shape[:2]+(c.shape[-1],)) if c.ndim<3 else c; c=np.concatenate([c,np.ones(c.shape[:2]+(1,))],-1) if c.shape[-1]==3 else c; c=c.copy(); c[...,:3]=soft.grade(c[...,:3]*255)/255; s.pics.append(c); share=len(s.pics)-1
        img=s.pics[share]; h,w=img.shape[:2]; fu,fv=(72,56) if not hard else (24,24); U=np.linspace(us[0],us[-1],fu+1); Vv=np.unique(np.concatenate([np.linspace(vs[0],vs[-1],fv+1),vs])); A,B=np.meshgrid(U,Vv); P=f(A,B); T=(A-us[0])/(us[-1]-us[0]); T=1-np.abs(1-2*T) if sym else T; Y=(B-vs[0])/(vs[-1]-vs[0])
        C=img[np.clip(np.rint(Y*(h-1)).astype(int),0,h-1),np.clip(np.rint(T*(w-1)).astype(int),0,w-1)]
        b=np.array([s.bi(q) for q in bones]) if isinstance(bones,(list,tuple)) else np.full(nv+1,s.bi(bones) if bones else 0)
        j=np.clip(np.searchsorted(vs,Vv,side='right')-1,0,nv-1); k=(Vv-vs[j])/(vs[j+1]-vs[j])
        for side in((1,-1) if twin else (1,)):
            bb=b if side==1 else np.array([s.bi(s.names[i][:-1]+'R' if s.names[i].endswith('L') else s.names[i]) for i in b]) if s.names else b; s.parts.append((P*np.array([side,1,1]),C,bb[j],bb[j+1],k,(side<0)^flip))
        return share
def draw(m,anim,frame,yaw,scale,lib,box=(64,64),foot=8,shear=.125):
    """one pose, seen from the front with the camera a little above; scale: dots for one unit -> rgba 0..1"""
    w,h=box[0]*SS,box[1]*SS; F=m.anims[anim][1][frame] if m.anims else np.tile(np.eye(4,3),(max(1,len(m.names)),1,1)); out=np.zeros((h,w,7),np.float32); z=np.full((h,w),-1e9,np.float32); R=rot(0,yaw,0); q=scale*SS
    for P,C,b0,b1,k,fl in m.parts:
        X=[np.einsum('rci,rij->rcj',P,F[b][:,:3])+F[b][:,3][:,None] for b in(b0,b1)]; X=X[0]*(1-k[:,None,None])+X[1]*k[:,None,None]; X=X@R.T
        gu=np.gradient(X,axis=1); gv=np.gradient(X,axis=0); wr=np.allclose(X[:,0],X[:,-1],atol=1e-4)
        if wr: g=(X[:,1]-X[:,-2])/2; gu[:,0]=gu[:,-1]=g
        N=np.cross(gu,gv); N=N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); N=-N if fl else N
        V_=np.concatenate([(w/2+X[...,0:1]*q),(h-foot*SS-(X[...,1:2]-X[...,2:3]*shear)*q),X[...,2:3]*q,C,N],-1).astype(np.float32); r,c=X.shape[:2]; i=np.arange(r*c).reshape(r,c); a,b,d,e=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); I=np.concatenate([np.stack([a,b,d],1),np.stack([a,d,e],1)]).astype(np.int32)
        V_=np.ascontiguousarray(V_.reshape(-1,10)); lib.tris(V_.ctypes.data_as(ctypes.c_void_p),I.ctypes.data_as(ctypes.c_void_p),len(I),out.ctypes.data_as(ctypes.c_void_p),z.ctypes.data_as(ctypes.c_void_p),w,h)
    a=z>-1e8; N=out[...,4:7]; N=N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-6); N=np.where(N[...,2:]<0,-N,N) ; c=out[...,:3]*255
    L=np.array([-.45,.72,.53]); L=L/np.linalg.norm(L); d=np.clip((N@L+.25)/1.25,0,1); d=np.where(a,d,0)
    # shade where one part stands behind another
    zz=np.where(a,z,-1e3); near=gaussian_filter(np.where(a,z,0),SS*1.3)/np.maximum(gaussian_filter(a.astype(float),SS*1.3),1e-3); ao=np.clip((near-zz-SS*.8)/(SS*5),0,1)*a
    s=np.clip((d-.12)/.62,0,1); s=s*s*(3-2*s)*(1-.55*ao); s=s[...,None]; lit=c+(255-c)*.10+6; sh=soft.deep(c)*.55+c*.33; q_=sh+(lit-sh)*s; rim=np.clip((1-N[...,2])*1.6-.75,0,1)*np.clip(N[...,1]*1.4,0,1); q_=q_+(soft.lite(c)-q_)*(rim*.45)[...,None]
    # the outline: a dark run of the colour next to it, round the figure and between its parts
    dist,(iy,ix)=edt(~a,return_indices=True); line=(dist>0)&(dist<SS*.95); ink=soft.deep(c[iy,ix])*.42; q_=np.where(line[...,None],ink,q_)
    gap=(np.roll(z,SS//2,0)-z>SS*2.2)|(np.roll(z,-SS//2,0)-z>SS*2.2)|(np.roll(z,SS//2,1)-z>SS*2.2)|(np.roll(z,-SS//2,1)-z>SS*2.2); q_=np.where((gap&a)[...,None],soft.deep(c)*.6,q_); al=(a|line).astype(float)
    k=lambda v:v.reshape(box[1],SS,box[0],SS,-1).mean((1,3)); A=k(al[...,None]); return np.concatenate([np.clip(k(q_*al[...,None])/np.maximum(A,1e-3),0,255)/255,A],-1)
# who, size, which pictures: (action, how many) one after another; side: how far he is turned; the last two are for turning round
FOES=[('mouse',4200,[('walk',8)],1),('crow',4000,[('fly',8)],1),('robo',4700,[('roll',4)],1),('spider',4300,[('',8)],0),('dog',4300,[('',6),('',8)],1),('crab',4300,[('',8)],0),('puffer',4600,[('',6)],1),('frog',4900,[('',4),('',6)],1),('bat',3700,[('',4),('',8)],1)]
YAW=dict(mouse=58,bat=10,crow=62,robo=50)
def one(i):
    n,s,L,turn=FOES[i]; lib=clib(); keep=foes.Model; foes.Model=Big; m=getattr(foes,n)(Atlas(8,8)); foes.Model=keep; q=s/4096*16; P=[]; acts=[]
    for k,(_,c) in enumerate(L):
        a=k; F=len(m.anims[a][1]); loop=m.anims[a][2]; acts.append((len(P),c,F)); P+=[draw(m,a,int(round(j*F/c)) if loop else int(round(j*(F-1)/max(1,c-1))),YAW.get(n,64) if turn else 0,q,lib) for j in range(c)]
    if turn: P+=[draw(m,0,0,30,q,lib),draw(m,0,0,0,q,lib)]
    P=np.stack(P); al=P[...,3].max(0)>.08; ys,xs=np.where(al); half=int(max(32-xs.min(),xs.max()+1-32)); w=-(-half*2//8)*8; top=int(ys.min()); bot=int(ys.max())+1; h=-(-(bot-top)//8)*8; top=bot-h; P=P[:,top:bot,32-w//2:32+w//2]; return n,P,acts,56-top
def a3i5(S):
    """rgba 0..1 -> texture with 32 colours and 8 steps of see-through"""
    from PIL import Image
    H,W=S.shape[:2]
    a=S[...,3]; px=np.uint8(S[...,:3]*255+.5); im=Image.fromarray(px[a>.3][None]); pal=np.array(im.quantize(32,method=0,dither=0,kmeans=3).getpalette()[:96]).reshape(-1,3).astype(int); pal=np.vstack([pal,np.zeros((32-len(pal),3),int)]); I=((px[...,None,:].astype(int)-pal)**2*np.array([.9,1.2,.8])).sum(-1).argmin(-1); A=np.clip(np.rint(a*7),0,7).astype(int); A[a>.93]=7; I[A==0]=0
    d=(I|A<<5).astype(np.uint8).tobytes(); t=np.array([W,H,1,32,len(d)&65535,len(d)>>16],'<u2').tobytes()+c15(pal).astype('<u2').tobytes()+d; return lz.pack(t)
def sheet(r):
    """-> texture (32 colours, 8 steps of see-through) and what the game must know: cell, where the feet are, actions"""
    from PIL import Image
    n,P,acts,foot=r; N,h,w,_=P.shape; W=256 if N*w>128 or N*h*w>16384 else 128; per=W//w; H=8
    while H<-(-N//per)*h: H*=2
    S=np.zeros((H,W,4))
    for i in range(N): y,x=i//per*h,i%per*w; S[y:y+h,x:x+w]=P[i]
    return a3i5(S),(w,h,per,foot,acts,N),(S,W*H)
from lib2d import c15
def prop(a):
    """one piece of scenery; the point it stands on is kept"""
    import props
    n,i,k=a; keep=props.Model; props.Model=Big; m=getattr(props,n)(Atlas(8,8)); props.Model=keep; big=(i,k) in((1,4),(3,3),(5,2),(2,4)); I=draw(m,0,0,0,10.2 if big else 13.4,clib(),(160,224),64,.10); al=I[...,3]>.45; ys,xs=np.where(al); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; return I[y0:y1,x0:x1],80-x0,160-y0
def scene(i,L):
    """six pieces on one picture of 256 colours -> texture, rows (u, v, w, h, foot x, foot y)"""
    from PIL import Image; from lib2d import tex
    o=sorted(range(6),key=lambda k:-L[k][0].shape[0])
    for H in(64,128,256):
        S=np.zeros((H,256,4)); y=x=h=0; R=[None]*6; ok=True; free=[]
        for k in o:
            q,fx,fy=L[k]; qh,qw=q.shape[:2]; at=next((f for f in free if f[2]>=qw and f[3]>=qh),None)
            if at: free.remove(at); X,Y=at[:2]; free+=[(X+qw+1,Y,at[2]-qw-1,at[3]),(X,Y+qh+1,qw,at[3]-qh-1)]
            else:
                if x+qw>256: x=0; y+=h+1; h=0
                if h==0: h=qh
                if y+qh>H: ok=False; break
                X,Y=x,y; free.append((X,Y+qh+1,qw,h-qh-1)); x+=qw+1
            S[Y:Y+qh,X:X+qw]=q; R[k]=(X,Y,qw,qh,fx,fy)
        if ok: break
    assert ok,i; a=S[...,3]>.45; px=np.uint8(S[...,:3]*255+.5); p=np.array(Image.fromarray(px[a][None]).quantize(255,method=0,dither=0,kmeans=2).getpalette()); p=np.pad(p,(0,max(0,765-len(p))))[:765].reshape(-1,3).astype(int); I=np.stack([((q[:,None].astype(int)-p[None])**2).sum(-1).argmin(-1) for q in px.reshape(-1,256,3)])+1; I[~a]=0; return tex(I,np.vstack([[0,0,0],p])),R,S
def scenes():
    from multiprocessing import Pool; import props
    with Pool(4) as p: L=p.map(prop,[(n,i,k) for i,s in enumerate(props.SCENE) for k,n in enumerate(s)],1)
    return [scene(i,L[i*6:i*6+6]) for i in range(6)]
def allofthem():
    from multiprocessing import Pool
    with Pool(4) as p: return p.map(one,range(9),1)
if __name__=='__main__':
    import time; from PIL import Image
    t=time.time(); R=allofthem(); O=[sheet(r) for r in R]; print(round(time.time()-t,1),'s',[(r[0],o[1],o[2][1]) for r,o in zip(R,O)]); H=sum(o[2][0].shape[0] for o in O); M=Image.new('RGB',(256,H),(120,190,120)); y=0
    for o in O: s=Image.fromarray(np.uint8(o[2][0]*255)); M.paste(s,(0,y),s); y+=s.height
    M.resize((M.width*3,M.height*3),0).save('/tmp/claude-0/s/341932493820/scratchpad/x.png')
