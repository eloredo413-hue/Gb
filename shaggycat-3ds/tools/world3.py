"""The courses for the 3DS: the same solid shapes for the paws, and for the eye smooth ground with soft light and shade baked into a second picture. Import before `courses`."""
import hd,struct,ctypes,numpy as np,world
from world import nrm,SUN
from PIL import Image
CH=16.
#            sun, sky, light from the ground, how far corners darken, how much sun is left in the shade
SKY={0:('ffe8c8','fff0e0','e8c8a8',9,0),1:('fff2d4','b8d0f4','a8c890',10,.0),2:('ffd0a0','b8b0e8','c8a0b0',12,.0),3:('fff4d8','b8d8f8','d8c8a0',12,.0),4:('c8d8ff','8088b8','605868',7,0),5:('fff4e8','b8d0fc','d8e4fc',12,.0)}
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
def bent(v,p,q,f,W):
    """places on a piece that is not flat: on the very triangle that is drawn there. On a plane laid through its corners half of them would lie under the ground, and black"""
    if len(q)<4 or np.abs(np.c_[q,np.ones(len(q))]@W[:,:3]-f[:,:3]).max()<.004: return v
    best=np.full(len(p),-1e9)
    for t in tri(f):
        a,b,c=q[list(t)]; d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9: continue
        x,y=(p-a).T; u=(x*(c[1]-a[1])-y*(c[0]-a[0]))/d; w=(y*(b[0]-a[0])-x*(b[1]-a[1]))/d; B=np.stack([1-u-w,u,w],1); k=B.min(1); g=k>best; best[g]=k[g]; B=np.clip(B,0,1); B/=B.sum(1,keepdims=True); v[g,:3]=(B@f[list(t),:3])[g]
    return v
class World(world.World):
    real=1                                                                        # every window gets the light of its wall
    crumb=2e-5
    def light(s,p,n,k=1.): return np.r_[np.asarray(n,float),float(k)]                # not a colour yet: which way the surface looks, and how bright it was meant to be
    def prop(s,m,*a,**k): super().prop(m,*a,**k)
    def shade(s,*a): pass                                                             # shadows come from the light itself
    def clean(s):
        """no two surfaces in the same place"""
        L=[]
        for m,P,U,c in s.R:
            P=np.array(P,float); n=sum(np.cross(P[k]-P[0],P[k+1]-P[0]) for k in range(1,len(P)-1)); l=np.linalg.norm(n)
            if l>1e-7: c=np.array(c,float); c=np.hstack([c,np.full((len(c),1),-9.)]) if c.shape[1]==3 else c; L.append([m,np.hstack([P,np.array(U,float),c]),n/l])
        N=np.array([a[2] for a in L]); lo=np.array([a[1][:,:3].min(0) for a in L]); hi=np.array([a[1][:,:3].max(0) for a in L]); mid=(lo+hi)/2; out=[]
        def cut(R,nn,c):
            a,b=[],[]
            for i,p in enumerate(R):
                q=R[(i+1)%len(R)]; u=p[:3]@nn-c; v=q[:3]@nn-c
                (a if u>=0 else b).append(p)
                if (u<0)!=(v<0): x=p+(q-p)*u/(u-v); a.append(x); b.append(x)
            return a,b
        area=lambda R:0 if len(R)<3 else np.linalg.norm(sum(np.cross(R[k][:3]-R[0][:3],R[k+1][:3]-R[0][:3]) for k in range(1,len(R)-1)))/2
        mist=[i for i,m in enumerate(s.mats) if m=='mist']
        for i,(m,Q,n) in enumerate(L):
            parts=[[q for q in Q]]
            if m not in mist:
                o=Q[:,:3].mean(0)@n; near=np.where((N@n>.9985)&(lo<hi[i]+.1).all(1)&(hi>lo[i]-.1).all(1))[0]
                for j in near:
                    if j==i or L[j][0] in mist or m==L[j][0] and np.allclose(mid[i],mid[j]) and j<i: continue
                    T=L[j][1][:,:3]; gap=T.mean(0)@n-o
                    if not(-.004<gap<.012) or (abs(gap)<=.004 and j<i): continue      # the other one lies on this one. What lies higher hides nothing: from the side one would look through under it
                    new=[]
                    for R in parts:
                        keep=[]; rest=R
                        for k in range(len(T)):
                            e=T[(k+1)%len(T)]-T[k]; nn=np.cross(n,e); l=np.linalg.norm(nn)
                            if l<1e-6: continue
                            nn/=l; rest,b=cut(rest,nn,T[k]@nn+(0 if abs(gap)<=.004 else .06))      # in the same plane: edge to edge
                            if area(b)>1e-5: keep.append(b)
                            if len(rest)<3: break
                        new+=keep if len(rest)>=3 and area(rest)>.02 else [R]
                    parts=new
            for R in parts:
                if len(R)>=3: out.append((m,np.array(R),n))
        s.F=out
    # ---- where each surface lies in the picture of light
    def charts(s):
        F=s.F; n=len(F); par=list(range(n))
        def find(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        flat=np.array([abs(f[2][1])>.5 for f in F]); up=np.array([f[2][1]>0 for f in F]); lo=np.array([f[1][:,:3].min(0) for f in F])-.02; hi=np.array([f[1][:,:3].max(0) for f in F])+.02; N=np.array([f[2] for f in F]); uv=[None]*n; col=np.array([f[1][0,-1]<-8 for f in F])
        def touch(A,B):                                                               # does a corner of one lie on an edge of the other
            for P,Q in((A,B),(B,A)):
                a=Q; b=np.roll(Q,-1,0); d=b-a; l=(d*d).sum(1)+1e-12; t=np.clip(((P[:,None]-a)*d).sum(-1)/l,0,1); e=np.linalg.norm(P[:,None]-(a+t[...,None]*d),axis=-1).min(1)
                if (e<.02).sum()>=2: return 1
            return 0
        # floors: seen from above. walls: unrolled round the vertical
        for i in range(n):
            if col[i]: continue
            c=np.where((lo<hi[i]).all(1)&(hi>lo[i]).all(1)&(flat==flat[i])&(up==up[i])&~col&(N@N[i]>(.55 if flat[i] else .62)))[0]
            for j in c:
                if j<=i or find(i)==find(j) and flat[i]: continue
                if touch(F[i][1][:,:3],F[j][1][:,:3]):
                    if flat[i]: par[find(i)]=find(j)
                    else: s.adj.setdefault(i,[]).append(j); s.adj.setdefault(j,[]).append(i)
        G={}
        for i in range(n):
            if col[i]: continue
            if flat[i]: G.setdefault(find(i),[]).append(i); P=F[i][1]; uv[i]=np.stack([P[:,0],P[:,2]*(1 if up[i] else -1)],1)
        O=[(k,v) for k,v in G.items()]; seen=set()
        def tangent(q): t=np.array([q[2],0,-q[0]]); return t/np.linalg.norm(t)
        for i in range(n):
            if flat[i] or col[i] or i in seen: continue
            seen.add(i); Q=[i]; P=F[i][1][:,:3]; uv[i]=np.stack([P@tangent(N[i]),-P[:,1]],1); g=[]; a,b=uv[i][:,0].min(),uv[i][:,0].max(); span={i:(a,b)}
            while Q:
                k=Q.pop(0); g.append(k)
                for j in s.adj.get(k,()):
                    if j in seen: continue
                    A=F[k][1][:,:3]; B=F[j][1][:,:3]; t=tangent(N[j]); u=B@t; tk=tangent(N[k]); uk=uv[k][:,0]
                    d=np.abs(A[:,None]-B[None]).sum(-1); x,y=np.unravel_index(d.argmin(),d.shape)      # they meet here
                    if d[x,y]>.05:
                        if N[j]@N[k]<.9995: continue
                        off=(A[0]-B[0])@tk; v=u-u[0]+uk[0]-off
                    else: v=u-u[y]+uk[x]
                    if v.min()<a-60 or v.max()>b+60: continue
                    seen.add(j); uv[j]=np.stack([v,-B[:,1]],1); Q.append(j)
            O.append((i,g))
        s.uv_=uv; return [g for _,g in O]
    def bake(s,occ,want=7.,pages=2,rays=40,S=1024,lamps=()):
        """-> pictures of light; every surface gets its place in them"""
        s.adj={}; G=s.charts(); uv=s.uv_; M=2
        # a chart that would lie on itself is taken apart
        O=[]
        for g in G:
            if len(g)==1: O.append(g); continue
            lo=np.min([uv[i].min(0) for i in g],0); hi=np.max([uv[i].max(0) for i in g],0); w=np.ceil((hi-lo)*2).astype(int)+2; C=np.zeros((w[1],w[0]),int); bad=[]; ok=[]
            for i in sorted(g,key=lambda i:-np.ptp(uv[i],axis=0).prod()):
                m,(x,y)=cover(uv[i]-lo,2.,-.35); c=C[y:y+m.shape[0],x:x+m.shape[1]]
                if (c[m]>0).sum()>max(1,.12*m.sum()): bad.append(i); continue
                c[m]=1; ok.append(i)
            O.append(ok); O+=[[i] for i in bad]
        G=O; box=[(np.min([uv[i].min(0) for i in g],0),np.max([uv[i].max(0) for i in g],0)) for g in G]
        def fit(D):
            Z=[(np.ceil((h-l)*D).astype(int)+1+2*M) for l,h in box]; o=sorted(range(len(G)),key=lambda i:(-min(Z[i]),-max(Z[i]))); pg=[Sky(S) for _ in range(pages)]; pos=[None]*len(G)
            for i in o:
                w,h=Z[i]; r=h>w; a,b=(h,w) if r else (w,h)
                for k,p in enumerate(pg):
                    q=p.put(a,b)
                    if q: pos[i]=(k,*q,r); break
                else: return None
            return pos
        a,b=.8,want; best=fit(b)
        if best: D=b
        else:
            for _ in range(9):
                c=(a+b)/2; q=fit(c)
                if q: a=c; best=q
                else: b=c
            D=a
        assert best,s.name; used=max(p[0] for p in best)+1; own=np.full((used,S,S),-1); dist=np.full((used,S,S),1e9); P=np.zeros((used,S,S,3),np.float32); N=P.copy(); K=np.zeros((used,S,S),np.float32); s.luv=[None]*len(s.F); s.page=[0]*len(s.F)
        for g,(l,_),(k,x0,y0,r) in zip(G,box,best):
            for i in g:
                q=(uv[i]-l)*D+M+.5; q=q[:,::-1] if r else q; q=q+[x0,y0]; s.luv[i]=np.stack([q[:,0]/S,1-q[:,1]/S],1); s.page[i]=k; f=s.F[i][1]
                x,y=np.floor(q.min(0)-1.6).astype(int),np.floor(q.min(0)-1.6).astype(int); x,y=x[0],y[1]; X,Y=np.ceil(q.max(0)+1.6).astype(int); x,y=max(x,0),max(y,0); X,Y=min(X,S-1),min(Y,S-1); gx,gy=np.meshgrid(np.arange(x,X+1)+.5,np.arange(y,Y+1)+.5); pt=np.stack([gx,gy],-1).reshape(-1,2); near,d=clamp(pt,q)
                m=(d<1.7)&(d<dist[k][y:Y+1,x:X+1].ravel()-1e-6)
                if not m.any(): continue
                c=np.c_[q,np.ones(len(q))]; W=np.linalg.lstsq(c,f[:,[0,1,2,5,6,7,8]],rcond=None)[0]; v=np.c_[near[m],np.ones(m.sum())]@W; v=bent(v,near[m],q,f,W); yy,xx=np.unravel_index(np.flatnonzero(m),gx.shape); yy=yy+y; xx=xx+x; own[k,yy,xx]=i; dist[k,yy,xx]=d[m]; P[k,yy,xx]=v[:,:3]; n_=v[:,3:6]; N[k,yy,xx]=n_/np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-6); K[k,yy,xx]=v[:,6]
        w=own>=0; pp,nn=P[w],N[w]; s.density=D; s.fill_=w.mean(); L=s.shine(pp,nn,K[w],occ,rays,lamps)
        if getattr(s,'sink',None):                                                    # an endless shaft: further down everything goes over into one dark colour
            f_,dark,M_=s.sink; mt=np.array([np.array(dark)/np.array(M_.get(s.mats[f[0]],(.8,.8,.8))) for f in s.F]); q=pp[:,2]<-44; k_=f_(pp[q][:,1])[:,None]; L[q]=np.maximum(L[q],.55)*k_+np.minimum(1,mt[own[w][q]])*(1-k_)
        I=np.zeros((used,S,S,3),np.float32); I[w]=L
        for k in range(used):                                                         # what lies between runs on from the nearest
            from scipy.ndimage import distance_transform_edt as edt
            if not w[k].all(): j=edt(~w[k],return_distances=False,return_indices=True); I[k]=I[k][j[0],j[1]]
        s.lm=I; return I
    def shine(s,p,n,k,occ,rays,lamps):
        sun,sky,gnd,far,_=SKY[s.theme]; sun,sky,gnd=map(rgb,(sun,sky,gnd)); cp=np.ascontiguousarray; T=cp(occ,np.float32); from concurrent.futures import ThreadPoolExecutor as TP; L=hd.clib(); L.tree.restype=ctypes.c_void_p; t=L.tree(T.ctypes.data,len(T)); m=len(p); o=np.zeros(m,np.float32); v=np.zeros(m,np.float32); lc=np.zeros((m,3),np.float32); u=np.array(SUN,np.float32); ins=s.inside or s.theme==4; J=np.array(lamps,np.float32).reshape(-1,8); p,n=cp(p,np.float32),cp(n,np.float32); k_=16384
        L.lamps.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_float,ctypes.c_void_p]; ad=lambda a,i:a.ctypes.data+i*a.strides[0]
        def job(i):
            c=min(k_,m-i); L.open_(t,ad(p,i),ad(n,i),c,rays,float(far),u.ctypes.data,0 if ins else 20,.035,.03,ad(o,i),ad(v,i))
            if len(J): L.lamps(t,ad(p,i),ad(n,i),c,J.ctypes.data,len(J),12,.03,ad(lc,i))
        with TP(4) as q: list(q.map(job,range(0,m,k_)))
        L.untree(t); ao=np.clip(o*1.06,0,1)[:,None]; up=(.5+.5*n[:,1])[:,None]; d=np.clip(n@u,0,1)[:,None]*v[:,None]; a=(gnd*(1-up)+sky*up)*(.44+.56*ao)
        if s.theme==4: c=a*1.05+lc
        elif s.inside: c=a*.80+lc
        else: c=a*.88+sun*d*.78
        kk=np.clip(k,.55,1.2)[:,None]; return c*(.55+.45*kk)
    def look(s): return s.lm
class Sky:
    """rectangles packed under a skyline"""
    def __init__(s,S): s.S=S; s.h=np.zeros(S,int)
    def put(s,w,h):
        if w>s.S: return None
        H=s.h; c=np.lib.stride_tricks.sliding_window_view(H,w).max(1) if w>1 else H; x=int(c.argmin()); y=int(c[x])
        if y+h>s.S: return None
        s.h[x:x+w]=y+h; return x,y
def cover(P,k,r):
    """which squares (k to a block) a many-sided shape covers, shrunk by r"""
    P=P*k; lo=np.floor(P.min(0)).astype(int); hi=np.ceil(P.max(0)).astype(int); lo=np.maximum(lo,0); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); _,d=clamp(np.stack([X,Y],-1).reshape(-1,2),P,1); return (d<r).reshape(X.shape),(lo[0],lo[1])
def clamp(p,P,signed=0):
    """the nearest point inside a convex shape, and how far away it is"""
    a=P; b=np.roll(P,-1,0); d=b-a; l=(d*d).sum(1); k=l>1e-10; a,d,l=a[k],d[k],l[k]; r=p[:,None]-a; t=np.clip((r*d).sum(-1)/l,0,1); q=a+t[...,None]*d; e=np.linalg.norm(p[:,None]-q,axis=-1); j=e.argmin(1); i=np.arange(len(p)); z=d[:,0]*r[...,1]-d[:,1]*r[...,0]; ins=(z>=-1e-9).all(1)|(z<=1e-9).all(1); return np.where(ins[:,None],p,q[i,j]),np.where(ins,-e[i,j] if signed else 0,e[i,j])
def tri(P): return [(0,i,i+1) for i in range(1,len(P)-1)]
def rules(s,types,CELL=4.):
    """what the paws feel: as on the DS"""
    V={};vl=[]
    def vi(p):
        q=tuple(int(round(c*256)) for c in p)
        if q not in V: V[q]=len(vl); vl.append(q)
        return V[q]
    A=np.array([p for T,*_ in s.S for p in T]); x0,z0=np.floor(A[:,0].min()/CELL)*CELL-CELL,np.floor(A[:,2].min()/CELL)*CELL-CELL; gw,gh=int(np.ceil((A[:,0].max()-x0)/CELL))+1,int(np.ceil((A[:,2].max()-z0)/CELL))+1; grid=[[] for _ in range(gw*gh)]; polys=[]; F=4096
    for i,(T,n,fl,m) in enumerate(s.S):
        idx=[vi(p) for p in T]; kind=0 if n[1]>.05 else 2 if n[1]<-.05 else 1; T=[np.array(vl[j])/256. for j in idx]; p=T[0]
        if kind!=1: a,b,c=-n[0]/n[1],-n[2]/n[1],p[1]+(n[0]*p[0]+n[2]*p[2])/n[1]
        else: a=b=0; c=float(np.dot(n,p))
        ys=[q[1] for q in T]; xs=[q[0] for q in T]; zs=[q[2] for q in T]; clip=lambda v:max(-2**31,min(2**31-1,int(round(v*F))))
        polys.append(struct.pack('<3i3h2h4H4B2x',clip(a),clip(b),clip(c),*[int(round(v*F)) for v in n],int(np.floor(min(ys)*128)),int(np.ceil(max(ys)*128)),*(idx+[0])[:4],len(T),fl,kind,s.mats.index(m) if m in s.mats else 0)); pad=.75 if kind==1 else .02
        for gz in range(int((min(zs)-pad-z0)//CELL),int((max(zs)+pad-z0)//CELL)+1):
            for gx in range(int((min(xs)-pad-x0)//CELL),int((max(xs)+pad-x0)//CELL)+1):
                if 0<=gx<gw and 0<=gz<gh and s.touch(T,n,kind,x0+gx*CELL-pad,z0+gz*CELL-pad,CELL+2*pad): grid[gz*gw+gx].append(i)
    gi=[0];gl=[]
    for g in grid: g.sort(key=lambda i:(0 if s.S[i][1][1]>.05 else 2 if s.S[i][1][1]<-.05 else 1)); gl+=g; gi.append(len(gl))
    assert len(gl)<65536 and len(vl)<65536 and np.abs(vl).max()<32768,(s.name,len(gl),len(vl)); o=[]; blob=b''
    def add(b): nonlocal blob; o.append(len(blob)); blob+=b+b'\0'*(-len(b)%4)
    add(np.array(vl,'<i2').tobytes()); add(b''.join(polys)); add(np.array(gi,'<u2').tobytes()); add(np.array(gl,'<u2').tobytes()); add(b''); add(b''); add(b''.join(struct.pack('<6i',*[int(v*F) for v in q[:5]],q[5]) for q in s.cyl)); add(b''.join(struct.pack('<3i2hii',int(x*F),int(y*F),int(z*F),m,int(yaw/360*32768)&32767,int(sz*F),big) for m,x,y,z,yaw,sz,big in s.props)); add(b''.join(struct.pack('<3i2h4h',int(x*F),int(y*F),int(z*F),types[t],int(yaw/360*32768)&32767,*[int(v) for v in q]) for t,x,y,z,yaw,*q in s.obj)); add(b'')
    s.bounds=(A.min(0),A.max(0)); hd_=struct.pack('<4i4H',int(x0*F),int(z0*F),int((s.water if s.water is not None else -500)*F),int(s.low*F),gw,gh,0,len(s.cyl))+struct.pack('<4H',len(s.props),len(s.obj),s.theme,len(s.S))+struct.pack('<4i',*[int(v*F) for v in s.start[:3]],s.start[3] if len(s.start)>3 else 16384); return hd_+np.array(o,'<u4').tobytes()+struct.pack('<4i',*[int(v*F) for v in getattr(s,'lim',(-200,-200,200,200))])+blob
def ears(P):
    """a convex piece with extra corners along its edges, cut into triangles; none of them flat"""
    ar=lambda a,b,c:np.linalg.norm(np.cross(P[b]-P[a],P[c]-P[a])); I=list(range(len(P))); o=[]
    while len(I)>3:
        best=None; n=len(I)
        for i in range(n):
            a,b,c=I[i-1],I[i],I[(i+1)%n]; q=ar(a,b,c); r=I[:i]+I[i+1:]
            if q<1e-6 or max(ar(r[0],r[k],r[k+1]) for k in range(1,len(r)-1))<1e-6: continue
            l=max(np.linalg.norm(P[a]-P[b]),np.linalg.norm(P[b]-P[c]),np.linalg.norm(P[c]-P[a])); k=q/l/l
            if len(r)==3 and ar(*r)<1e-6: continue
            if best is None or k>best[0]: best=(k,i,(a,b,c))
        if best is None: break
        o.append(best[2]); I.pop(best[1])
    if len(I)==3 and ar(*I)>1e-7: o.append(tuple(I))
    return o
def knit(s):
    """neighbours share every corner, also where the long edge of one runs past the short edges of others: then there is no gap to see light through, and nothing has to overlap"""
    from scipy.spatial import cKDTree
    A=np.concatenate([Q[:,:3] for _,Q,_ in s.F]); T=cKDTree(A); rep=np.arange(len(A))
    for a,b in sorted(T.query_pairs(.006)): rep[b]=min(rep[b],rep[a])
    for i in range(len(A)):
        while rep[rep[i]]!=rep[i]: rep[i]=rep[rep[i]]
    A=np.round(A[rep]*2048)/2048; W=np.unique(A,axis=0); T=cKDTree(W); k=0; out=[]
    for i,(m,Q,n) in enumerate(s.F):
        Q=Q.copy(); Q[:,:3]=A[k:k+len(Q)]; k+=len(Q); lu=s.luv[i] if s.luv[i] is not None else np.zeros((len(Q),2)); R=np.hstack([Q,lu]); o=[]
        for j in range(len(R)):
            a,b=R[j],R[(j+1)%len(R)]; o.append(a); d=b[:3]-a[:3]; l=np.linalg.norm(d)
            if l<.02: continue
            c=W[T.query_ball_point((a[:3]+b[:3])/2,l/2+.01)]; u=(c-a[:3])@d/l/l; e=np.linalg.norm(c-a[:3]-u[:,None]*d,axis=1); g=(e<.006)&(u*l>.01)&((1-u)*l>.01)
            for q in np.argsort(u):
                if g[q]: v=a+(b-a)*u[q]; v[:3]=c[q]; o.append(v)
        o=np.array(o); out.append((o[:,:-2],o[:,-2:],len(o)>len(R)))
    return out
def ground(s,size):
    """what the eye sees: pieces of 16 x 16 blocks, a list for every surface in them. size: of each picture in DS dots"""
    ch={}
    for i,(m,Q,n) in enumerate(s.F): c=Q[:,:3].mean(0); ch.setdefault((int(c[0]//CH),int(c[2]//CH),int(c[1]//24)),{}).setdefault((m,s.page[i] if s.luv[i] is not None else 9),[]).append(i)
    V={}; vl=[]; ix=[]; pc=[]; ls=[]; K=knit(s)
    def at(p,u,l,c):
        k=(*np.round(p*2048).astype(int),*np.round(u*4096).astype(int),*np.round(l*8192).astype(int),c)
        if k not in V: V[k]=len(vl); vl.append((*p,*u,*l,c))
        return V[k]
    for key,ms in sorted(ch.items()):
        P=np.concatenate([s.F[i][1][:,:3] for L in ms.values() for i in L]); lo,hi=P.min(0),P.max(0); ce=(lo+hi)/2; r=np.linalg.norm(P-ce,axis=1).max(); n0=len(ls)
        for (m,pg),L in sorted(ms.items()):
            a=len(ix); w,h=size(s.mats[m])
            for i in L:
                Q,lu,more=K[i]; U=Q[:,3:5]; o=np.floor(U.min(0)/[w,h])*[w,h]
                if s.luv[i] is None: cs=[(int(np.clip(q[5],0,1)*255)|int(np.clip(q[6],0,1)*255)<<8|int(np.clip(q[7],0,1)*255)<<16|255<<24) for q in Q]
                else: cs=[0xffffffff]*len(Q)
                PP=Q[:,:3]; UU=U-o; UU[:,1]=np.where(UU[:,1].round(2).max()<=h+.2,np.clip(UU[:,1],.6,h-.6),UU[:,1]) if np.ptp(U[:,1])>.8*h or s.mats[m][:3] in('lip','top','pla') else UU[:,1]; id_=[at(PP[k],np.array([UU[k,0]/w,1-UU[k,1]/h]),lu[k],cs[k]) for k in range(len(Q))]; ix+=[id_[k] for t in(ears(PP) if more else tri(Q)) for k in t]
            ls.append((m,pg,a,len(ix)-a))
        pc.append((*ce,r,n0,len(ls)-n0))
    assert len(vl)<65536,(s.name,len(vl)); v=np.zeros(len(vl),[('p','<f4',7),('c','<u4')]); v['p']=[q[:7] for q in vl]; v['c']=[q[7] for q in vl]; s.count=(len(ix)//3,len(vl),len(s.S))
    return struct.pack('<8i',len(pc),len(ls),len(ix),len(vl),0,0,0,0)+b''.join(struct.pack('<4i2hI',*[int(round(q*4096)) for q in p[:4]],p[4],p[5],0) for p in pc)+b''.join(struct.pack('<2H2I',*l) for l in ls)+np.array(ix,'<u2').tobytes()+b'\0'*(len(ix)%2*2)+v.tobytes()
world.World=World
