"""Modelling kit for the DS: smooth surfaces given by formulas, painted by functions of their 3D position, skinned to bones,
and written as display lists that the geometry engine reads by itself."""
import struct
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image
pi=np.pi
def V(*a): return np.array(a,float)
def norm(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rgb(h):
    if not isinstance(h,str): return np.asarray(h,float)
    return np.array([int(h[i:i+2],16) for i in(0,2,4)])/255
def mix(a,b,t): t=np.asarray(t,float); t=t[...,None] if t.ndim else t; return rgb(a)+(rgb(b)-rgb(a))*t
def rot(rx=0,ry=0,rz=0):
    """degrees; z first, then x, then y"""
    a,b,c=np.radians([rx,ry,rz]); X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Y@X@Z
def hash2(x,y,s=0):
    h=(np.asarray(x,np.int64)*374761393+np.asarray(y,np.int64)*668265263+s*982451653)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65535.
def noise(P,f=1.,s=0):
    """smooth 3D noise, 0..1"""
    q=np.asarray(P,float)*f+100; i=np.floor(q).astype(np.int64); t=q-i; t=t*t*(3-2*t); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+hash2(i[...,0]+a+(i[...,2]+c)*157,i[...,1]+b,s)*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return o
def smooth(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
# ------------------------------------------------------------------ surfaces: functions of u (round, 0 = front) and v (along), both 0..1
def limb(P,R,ref=(0,0,1),k=None,pw=2.):
    """a tube through points P with half sizes R (one number, or side and front); ref is the direction of u=0"""
    P=np.array(P,float); R=np.array([(r,r) if np.isscalar(r) else r for r in R],float); n=len(P); t=np.arange(n)/(n-1) if k is None else np.array(k,float)
    from scipy.interpolate import CubicSpline
    if n>2:                                                # a curve that swings back behind its own end would turn the skin there inside out: then a tamer one
        c_=CubicSpline(t,P); bad=lambda a,b,d:(np.diff(c_(np.linspace(a,b,9)),axis=0)@d).min()<-1e-6
        if bad(t[0],t[1],P[1]-P[0]) or bad(t[-2],t[-1],P[-1]-P[-2]): c_=PchipInterpolator(t,P); limb.tamed+=1
    C=c_ if n>2 else (lambda v:P[0]+(P[1]-P[0])*np.asarray(v)[...,None]); r=PchipInterpolator(t,R)
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); c=C(v); e=1e-3; T=norm(C(np.minimum(v+e,1))-C(np.maximum(v-e,0))); F=np.broadcast_to(np.array(ref,float),T.shape); F=norm(F-(F*T).sum(-1,keepdims=True)*T); S=np.cross(T,F); q=r(v); a=2*pi*u
        x,y=np.sin(a),np.cos(a)
        if pw!=2: m=(np.abs(x)**pw+np.abs(y)**pw)**(1/pw); x,y=x/m,y/m
        return c+S*(q[...,0]*x)[...,None]+F*(q[...,1]*y)[...,None]
    return f
limb.tamed=0
def ball(c,r,ref=(0,0,1),axis=(0,1,0)):
    """poles along the axis"""
    c=np.array(c,float); r=np.array((r,r,r) if np.isscalar(r) else r,float); A=norm(axis); F=np.array(ref,float); F=norm(F-(F@A)*A); S=np.cross(F,A)*-1
    def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; d=(np.cos(l)*np.cos(a))[...,None]*F+(np.cos(l)*np.sin(a))[...,None]*S+np.sin(l)[...,None]*A; return c+d*r
    return f
def lathe(prof,c=(0,0,0),sx=1,sz=1):
    """[(radius, height), ...] turned round the y axis; straight between the points"""
    p=np.array(prof,float); n=len(p); c=np.array(c,float)
    def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); t=v*(n-1); i=np.clip(t.astype(int),0,n-2); w=(t-i)[...,None]; q=p[i]*(1-w)+p[i+1]*w; a=2*pi*u; return c+np.stack([q[...,0]*np.sin(a)*sx,q[...,1],q[...,0]*np.cos(a)*sz],-1)
    return f
def moved(f,M=None,t=(0,0,0),s=1.):
    M=np.eye(3) if M is None else M; return lambda u,v:(f(u,v)*s)@M.T+np.array(t,float)
def soften(c,a):
    import soft; return soft.grade(soft.bilateral(c,a)*255)/255
class Atlas:
    """one picture that many surfaces are painted into"""
    def __init__(s,w,h,cols=256): s.w,s.h,s.cols=w,h,cols; s.img=np.zeros((h,w,4)); s.sh=[]; s.y=0; s.idx=None
    dry=0; plan=None; k=0
    def place(s,w,h):
        if s.dry: s.sh.append((h,w)); return 0,0
        if s.plan: s.k+=1; return s.plan[s.k-1]
        return s.fit(w,h)
    def fit(s,w,h):
        best=None
        for q in s.sh:                                     # shelves: (y, height, next x)
            if h<=q[1] and q[2]+w<=s.w and (best is None or q[1]<best[1]): best=q
        if best is None or (best[1]>h*1.5 and s.y+h<=s.h):
            if s.y+h>s.h:
                if best is None: raise ValueError(f'atlas full: {w}x{h}, at {s.y} of {s.h}')
            else: best=[s.y,h,0]; s.sh.append(best); s.y+=h
        x=best[2]; best[2]+=w; return x,best[0]
    def bake(s,keyed=False):
        """-> palette (n,3) 0..1 and index picture; a see-through picture keeps colour 0 for that"""
        a=s.img[...,3]>.5; k=keyed or not a.all(); n=s.cols-1 if k else s.cols; px=np.uint8(np.clip(s.img[...,:3]*255+.5,0,255)); m=a if a.any() else ~a
        if not hasattr(s,'pal'):
            im=Image.fromarray(px[m].reshape(1,-1,3)); s.pal=np.array(im.quantize(n,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).getpalette()[:n*3],float).reshape(-1,3)/255
            if len(s.pal)<n: s.pal=np.vstack([s.pal,np.zeros((n-len(s.pal),3))])
        d=((px.reshape(-1,1,3)/255.-s.pal[None])**2).sum(-1) if px.size<200000 else np.concatenate([((c.reshape(-1,1,3)/255.-s.pal[None])**2).sum(-1) for c in np.array_split(px.reshape(-1,3),16)]); i=d.argmin(-1).reshape(s.h,s.w)
        if k: i=np.where(a,i+1,0); return np.vstack([[1,0,1],s.pal]),i,True
        return s.pal,i,False
class Model:
    def __init__(s,atlas,joints=None):
        """joints: name -> (parent, position); no joints: one rigid thing"""
        s.at=atlas; s.J=joints or {}; s.names=list(s.J); s.lists={}; s.anims=[]; s.cur='main'; s.nid=[]
    def bi(s,b): return s.names.index(b) if s.names else 0
    def surf(s,f,nu,nv,paint,tex=(32,32),bones=None,sym=True,twin=False,rows=None,cols=None,hard=False,wrap=True,flip=False,lift=0,share=None,key=False):
        """sym: the picture is half as wide and mirrored. twin: the same thing again on the other side (x -> -x). bones: one name, or one for each row
        share: reuse a picture that is already in the atlas (what an earlier surf returned)"""
        us=np.linspace(0,1,nu+1) if cols is None else np.array(cols,float); vs=np.linspace(0,1,nv+1) if rows is None else np.array(rows,float); nu,nv=len(us)-1,len(vs)-1; U,W=np.meshgrid(us,vs); P=f(U,W); w,h=tex
        if share is None:
            x0,y0=s.at.place(w,h); SS=1 if s.at.dry else 3; tu=(np.arange(w*SS)+.5)/(w*SS); tv=(np.arange(h*SS)+.5)/(h*SS); lo,hi=us[0],us[-1]
            uu=(tu*.5 if sym else lo+(hi-lo)*tu); vv=vs[0]+(vs[-1]-vs[0])*(1-tv); A,B=np.meshgrid(uu,vv); Q=f(A,B); e=2e-3
            va,vb=np.clip(B-e,0,1),np.clip(B+e,0,1); N=norm(np.cross(f(A+e,B)-f(A-e,B),f(A,vb)-f(A,va))); 
            if flip: N=-N
            c=paint(Q,N,A,B); c=np.asarray(c,float); c=np.broadcast_to(c,Q.shape[:2]+(c.shape[-1],)) if c.ndim<3 else c
            if c.shape[-1]==3: c=np.concatenate([c,np.ones(c.shape[:2]+(1,))],-1)
            a=c[...,3:]; q=(c[...,:3]*a).reshape(h,SS,w,SS,3).mean((1,3)); a=a.reshape(h,SS,w,SS,1).mean((1,3)); q=q if s.at.dry else soften(q/np.maximum(a,1e-6),a[...,0]>=.5)*a; s.at.dry or s.at.img.__setitem__((slice(y0,y0+h),slice(x0,x0+w)),np.concatenate([q/np.maximum(a,1e-6),a>=.5],-1)); share=(x0,y0,w,h)
        x0,y0,w,h=share
        tcu=(1-np.abs(1-2*us) if sym else (us-us[0])/(us[-1]-us[0])); tcv=1-(vs-vs[0])/(vs[-1]-vs[0]); TX=x0+.5+tcu*(w-1); TY=y0+.5+tcv*(h-1)
        if isinstance(bones,(list,tuple)): b=np.array([s.bi(q) for q in bones]); assert len(b)==nv+1,(len(b),nv+1)
        else: b=np.full(nv+1,s.bi(bones) if bones else 0)
        for side in((1,-1) if twin else (1,)):
            p=P*np.array([side,1,1]); bb=b if side==1 else np.array([s.bi(s.names[i][:-1]+'R' if s.names[i].endswith('L') else s.names[i]) for i in b]) if s.names else b
            s.lists.setdefault(s.cur,[]).append(dict(P=p,TX=TX,TY=TY,b=bb,flip=(side<0)^flip,hard=hard,back=flip))
        return share
    def face(s,P,paint,tex=(16,16),bone=None,uv=None,share=None,double=False):
        """one flat four-sided face, counterclockwise from its lower left corner"""
        P=[np.array(p,float) for p in P]
        f=lambda u,v:(P[0]+(P[1]-P[0])*np.asarray(u,float)[...,None])*(1-np.asarray(v,float))[...,None]+(P[3]+(P[2]-P[3])*np.asarray(u,float)[...,None])*np.asarray(v,float)[...,None]
        if share is None: share=s.surf(f,1,1,paint,tex,bone,sym=False,hard=True)
        else: s.surf(f,1,1,None,tex,bone,sym=False,hard=True,share=share)
        if double: s.surf(f,1,1,None,tex,bone,sym=False,hard=True,share=share,flip=True)
        return share
    def box(s,c,sz,paint,tex=(16,16),bone=None,skip='',M=None,top=1.,share=None,paints={}):
        """paint(P,N,u,v) for all sides, or another one for a side in paints; top: how wide the upper end is"""
        c=np.array(c,float); x,y,z=np.array(sz,float)/2; M=np.eye(3) if M is None else M; q=lambda a,b,d:M@np.array([a*x*(top if b>0 else 1),b*y,d*z*(top if b>0 else 1)])+c
        F=dict(f=((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),r=((1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)),b=((1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)),l=((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),t=((-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)),d=((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1))); sh=dict(share or {})
        for k,v in F.items():
            if k in skip: continue
            g=k if k in paints else ('s' if k in 'frbl' else k); sh[g]=s.face([q(*a) for a in v],paints.get(k,paint),tex,bone,share=sh.get(g))
        return sh
    def anim(s,name,n,fn,loop=True):
        """fn(t) -> {joint: (rx,ry,rz) or ((rx,ry,rz),(move)) or (...,(...),scale)}; '' moves everything"""
        F=[]
        for i in range(n):
            d=fn(i/n if loop else i/max(1,n-1)); W={}; out=[]; g=d.get('',((0,0,0),(0,0,0))); g=(g,(0,0,0)) if np.isscalar(g[0]) else g; G=rot(*g[0])
            for j,(par,pos) in s.J.items():
                e=d.get(j,(0,0,0)); e=(e,(0,0,0)) if np.isscalar(e[0]) else e; R=rot(*e[0])
                if len(e)>2: R=R*np.array(e[2],float)
                pos=np.array(pos,float)
                if par: Rp,Tp=W[par]; pp=np.array(s.J[par][1],float); W[j]=(Rp@R,Tp+Rp@(pos-pp+np.array(e[1],float)))
                else: W[j]=(G@R,G@(pos+np.array(e[1],float))+np.array(g[1],float))
                Rm,Tm=W[j]; out.append(np.vstack([Rm.T,(Tm-Rm@pos)[None]]))                      # rows as the DS wants them
            F.append(out)
        s.anims.append((name,np.array(F),loop))
    # ---------------------------------------------------------------- display lists
    def _normals(s,parts):
        acc={}; key=lambda p:tuple(np.round(p,4))
        for q in parts:
            P=q['P']; a=P[1:,1:]-P[:-1,:-1]; b=P[1:,:-1]-P[:-1,1:]; n=np.cross(a,b); n=-n if q['flip'] else n; q['fn']=n
            if q['hard']: continue
            for j in range(P.shape[0]-1):
                for i in range(P.shape[1]-1):
                    for c in((j,i),(j,i+1),(j+1,i),(j+1,i+1)): k=(key(P[c]),q['back']); acc[k]=acc.get(k,0)+n[j,i]
        for q in parts:
            P=q['P']
            if not q['hard']: q['N']=np.array([[norm(acc[key(P[j,i]),q['back']]) for i in range(P.shape[1])] for j in range(P.shape[0])])
    def pack(s,tex=0):
        allp=np.vstack([q['P'].reshape(-1,3) for L in s.lists.values() for q in L]); sc=max(1.,np.abs(allp).max()/7.9); polys=0; blobs=[]
        for nm,parts in s.lists.items():
            s._normals(parts); C=[]; st=dict(b=None,n=None)
            def vert(q,j,i,n):
                if s.names and q['b'][j]!=st['b']: C.append((0x14,[int(q['b'][j])+2])); st['b']=q['b'][j]; st['n']=None
                C.append((0x22,[(int(round(q['TX'][i]*16))&0xffff)|(int(round(q['TY'][j]*16))&0xffff)<<16])); k=np.clip(np.round(n*511),-511,511).astype(int)&1023; k=int(k[0])|int(k[1])<<10|int(k[2])<<20
                if k!=st['n']: C.append((0x21,[k])); st['n']=k
                p=np.clip(np.round(q['P'][j,i]/sc*4096),-32767,32767).astype(int)&0xffff; C.append((0x23,[int(p[0])|int(p[1])<<16,int(p[2])]))
            for q in parts:
                P=q['P']; r,c=P.shape[:2]
                for j in range(r-1):
                    if q['hard']:
                        for i in range(c-1):
                            C.append((0x40,[1])); n=norm(q['fn'][j,i]); o=((j,i),(j,i+1),(j+1,i+1),(j+1,i)); o=o[::-1] if q['flip'] else o; polys+=1
                            for a,b in o: vert(q,a,b,n)
                    else:
                        C.append((0x40,[3])); polys+=c-1
                        for i in range(c):
                            for a in((j+1,j) if not q['flip'] else (j,j+1)): vert(q,a,i,q['N'][a,i])
            while len(C)%4: C.append((0,[]))
            w=[]
            for i in range(0,len(C),4):
                g=C[i:i+4]; w.append(sum(a<<8*k for k,(a,_) in enumerate(g)))
                for _,a in g: w+=a
            blobs.append(w)
        nb=len(s.names); head=[nb,int(round(sc*4096)),len(blobs),int(np.linalg.norm(allp,axis=1).max()*4096),len(s.anims),tex,polys,0]; at=len(head)+2*len(blobs)+2*len(s.anims); t=[]; body=b''
        for w in blobs: t+=[at+len(body)//4,len(w)]; body+=np.array(w,'<u4').tobytes()
        for n,F,loop in s.anims:
            t+=[at+len(body)//4,len(F)|loop<<16]; body+=np.clip(np.round(F*4096),-32767,32767).astype('<i2').tobytes(); body+=b'\0'*(-len(body)%4)
        s.polys=polys; return np.array(head+t,'<u4').tobytes()+body
def build(fns,w,h,cols=256):
    """several models that share one picture; the pieces are laid out from tall to low, so that they fit"""
    p=Atlas(w,h,cols); p.dry=1
    for f in fns: f(p)
    a=Atlas(w,h,cols); o=sorted(range(len(p.sh)),key=lambda i:p.sh[i],reverse=True); pl=[None]*len(o)
    for i in o: pl[i]=a.fit(p.sh[i][1],p.sh[i][0])
    a.plan=pl; return a,[f(a) for f in fns]
def texture(atlas,keyed=False,fmt=None,clampflags=0):
    """header: w h format colours, length; then palette and dots"""
    pal,ix,k=atlas.bake(keyed); n=len(pal); fmt=fmt or (4 if n>16 else 3); c=np.clip(np.round(pal*31),0,31).astype(int); p=(c[:,0]|c[:,1]<<5|c[:,2]<<10).astype('<u2').tobytes(); p+=b'\0'*(-len(p)%4); ix=ix.astype(np.uint8)
    d=ix.tobytes() if fmt==4 else (ix[:,0::2]|ix[:,1::2]<<4).tobytes(); return struct.pack('<HHHHI',atlas.w,atlas.h,fmt|(8 if k else 0)|clampflags,n,len(d))+p+d
