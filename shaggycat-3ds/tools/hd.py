"""The models of the DS games in high resolution, for the 3DS: import this before anything else. The same formulas, but finer meshes, pictures four times as large, round edges on boxes, skin that bends smoothly between two bones, and soft shade baked into every corner."""
import os,sys,struct,ctypes,subprocess
import numpy as np
H3=os.path.dirname(os.path.abspath(__file__)); DS=os.path.join(H3,'../../shaggycat-ds/tools'); sys.path[:0]=[H3,DS]
import kit
from kit import norm
TS=4; SUB=2                                                             # pictures so many times larger, faces so many times finer along each side
def clib():
    so=os.path.join(H3,'../build/trace.so'); c=os.path.join(H3,'trace.c'); os.makedirs(os.path.dirname(so),exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): t=so+str(os.getpid()); subprocess.check_call(['gcc','-O3','-ffast-math','-march=native','-shared','-fPIC',c,'-o',t,'-lm']); os.replace(t,so)
    L=ctypes.CDLL(so); L.tree.restype=ctypes.c_void_p; L.tree.argtypes=[ctypes.c_void_p,ctypes.c_int]; L.untree.argtypes=[ctypes.c_void_p]; L.open_.argtypes=[ctypes.c_void_p]+[ctypes.c_void_p]*2+[ctypes.c_int]*2+[ctypes.c_float]+[ctypes.c_void_p]+[ctypes.c_int]+[ctypes.c_float]*2+[ctypes.c_void_p]*2; return L
def light(T,P,N,rays=48,length=1.,sun=None,sr=0,soft=.05,bias=.004):
    """T: triangles n 3 3; how open each point is, and how much sun it gets"""
    L=clib(); T=np.ascontiguousarray(T,np.float32); P=np.ascontiguousarray(P,np.float32); N=np.ascontiguousarray(N,np.float32); o=np.zeros(len(P),np.float32); s=np.zeros(len(P),np.float32); u=np.array(sun if sun is not None else (0,1,0),np.float32); t=L.tree(T.ctypes.data,len(T))
    L.open_(t,P.ctypes.data,N.ctypes.data,len(P),rays,length,u.ctypes.data,sr,soft,bias,o.ctypes.data,s.ctypes.data); L.untree(t); return o,s
def fewer(V,f,part,err,out):
    """the same shape with fewer faces, for the distance (pip install meshoptimizer). V: place, picture, direction. The corners stay where they are, only some are left out"""
    import meshoptimizer as mo; from meshoptimizer._loader import lib; v,z=ctypes.c_void_p,ctypes.c_size_t; lib.meshopt_simplifyWithAttributes.argtypes=[v,v,z,v,z,z,v,z,v,z,v,z,ctypes.c_float,ctypes.c_uint,v]; lib.meshopt_simplifyWithAttributes.restype=z
    if len(f)<13: return f
    P=np.ascontiguousarray(V[:,:3],np.float32); A=np.ascontiguousarray(np.c_[V[:,5:8],V[:,3:5]],np.float32); ix=np.ascontiguousarray(f.ravel(),np.uint32); d=np.zeros(len(ix),np.uint32); n=mo.simplify_with_attributes(d,ix,P,A,np.float32([.25]*3+[.5]*2),target_index_count=max(12,int(len(f)*part))*3,target_error=err,options=mo.SIMPLIFY_PRUNE if out else 0); return d[:n].reshape(-1,3).astype(int)
def inorder(f,n):
    """faces in the order in which the chip can use the corners it has just worked out once more"""
    import meshoptimizer as mo
    if len(f)<3: return f
    ix=np.ascontiguousarray(f.ravel(),np.uint32); d=np.zeros(len(ix),np.uint32); mo.optimize_vertex_cache(d,ix,vertex_count=n); return d.reshape(-1,3).astype(int)
def finer(a,k): a=np.asarray(a,float); return np.concatenate([np.linspace(p,q,k,endpoint=False) for p,q in zip(a[:-1],a[1:])]+[a[-1:]])
K0=kit.Model
REAL=None                                                                 # the modern version: REAL(model, part, bone, mean colour, places) says what a surface is made of and how long its hairs are; and every picture gets a second one with the slopes of its surface
NAME=''
EDGE=0                                                                    # phones: up to so many dots of margin, their large pictures shrink a lot
def edge(q): return max(4 if q>=48 else 2 if q>=24 else 1,min(EDGE,int(q*.03)))
def real_(s,k):
    """the slopes of a painted surface: what is painted darker lies deeper; and its mean colour"""
    from scipy.ndimage import gaussian_filter as gf
    x,y,w,h=k; at=s.at; at.__dict__.setdefault('kinds',{})
    if not hasattr(at,'slope'): at.slope=np.zeros(at.img.shape[:2]+(2,))
    c=at.img[y:y+h,x:x+w]; a=c[...,3]>.5; m=c[a][:,:3].mean(0) if a.any() else np.zeros(3); at.kinds[k]=tuple(m)
    if min(w,h)<4: return
    l=np.clip(c[...,:3]@np.array([.35,.5,.15]),0,1.2)**.7; l=np.where(a,l,l[a].mean() if a.any() else 0); g=gf(l,.8,mode='nearest'); g=g-gf(l,max(6,min(w,h)/10),mode='nearest')*.8; g=np.clip(g,-.14,.14); dy,dx=np.gradient(g); at.slope[y:y+h,x:x+w]=np.stack([-dx,dy],-1)*TS*.62
def kind_(s,part,q,P):
    k,f=REAL(NAME,part,q.get('bone','None'),np.array(q.get('m') or (.5,.5,.5)),P); n=P.reshape(-1,3).shape[0]; return [np.full((n,1),float(k)),np.broadcast_to(np.asarray(f,float).reshape(-1,1),(n,1))]
class Hd(K0):
    sub=None; tiny=.46; thin=0; ss=2
    def surf(s,f,nu,nv,paint,tex=(32,32),bones=None,sym=True,twin=False,rows=None,cols=None,hard=False,wrap=True,flip=False,lift=0,share=None,key=False,fine=None):
        k=1 if hard else fine or s.sub or SUB; us=np.linspace(0,1,nu+1) if cols is None else np.array(cols,float); vs=np.linspace(0,1,nv+1) if rows is None else np.array(rows,float); nv=len(vs)-1; U,W=np.meshgrid(finer(us,k),finer(vs,k)); P=f(U,W); small=0 if hard or fine or k<2 else np.ptp(P.reshape(-1,3),axis=0).max()
        if small and (small<s.tiny or s.thin and nu>=14) and nu>=6: k=1; U,W=np.meshgrid(us,vs); P=f(U,W)      # fingers, teeth and studs are fine enough as they are
        w,h=[max(8,q*TS) for q in tex]; gx,gy=[edge(q) for q in (w,h)]      # a margin round every picture: neighbours never bleed into it when it shrinks
        if share is None:
            x0,y0=s.at.place(w,h)
            if not s.at.dry:
                SS=s.ss; tu=np.clip(((np.arange(w*SS)+.5)/SS-gx)/(w-2*gx),0,1); tv=np.clip(((np.arange(h*SS)+.5)/SS-gy)/(h-2*gy),0,1); lo,hi=us[0],us[-1]; uu=(tu*.5 if sym else lo+(hi-lo)*tu); vv=vs[0]+(vs[-1]-vs[0])*(1-tv); A,B=np.meshgrid(uu,vv); Q=f(A,B); e=2e-3
                va,vb=np.clip(B-e,0,1),np.clip(B+e,0,1); N=norm(np.cross(f(A+e,B)-f(A-e,B),f(A,vb)-f(A,va))); N=-N if flip else N
                c=np.asarray(paint(Q,N,A,B),float); c=np.broadcast_to(c,Q.shape[:2]+(c.shape[-1],)) if c.ndim<3 else c; c=np.concatenate([c,np.ones(c.shape[:2]+(1,))],-1) if c.shape[-1]==3 else c
                a=c[...,3:]; q=(c[...,:3]*a).reshape(h,SS,w,SS,3).mean((1,3)); a=a.reshape(h,SS,w,SS,1).mean((1,3)); q=kit.soften(q/np.maximum(a,1e-6),a[...,0]>=.5)*a; s.at.img[y0:y0+h,x0:x0+w]=np.concatenate([q/np.maximum(a,1e-6),a>=.5],-1)
                if REAL: real_(s,(x0,y0,w,h))
                if REAL and getattr(paint,'relief',None):      # a surface that says itself how high it is, in dots
                    z=np.asarray(paint.relief(Q,N,A,B),float).reshape(h,SS,w,SS).mean((1,3)); dy,dx=np.gradient(z); s.at.slope[y0:y0+h,x0:x0+w]=np.clip(np.stack([-dx,dy],-1),-1,1)
            share=(x0,y0,w,h)
        if s.at.dry: return share
        x0,y0,w,h=share; gx,gy=[edge(q) for q in (w,h)]; fu,fv=finer(us,k),finer(vs,k); tcu=(1-np.abs(1-2*fu) if sym else (fu-us[0])/(us[-1]-us[0])); tcv=1-(fv-vs[0])/(vs[-1]-vs[0]); TX,TY=np.meshgrid(x0+gx+tcu*(w-2*gx),y0+gy+tcv*(h-2*gy))
        b=np.array([s.bi(q[0] if isinstance(q,tuple) else q) for q in bones]) if isinstance(bones,(list,tuple)) else np.full(nv+1,s.bi(bones) if bones else 0); i=np.arange(nv*k+1); b0=b[np.minimum(i//k,nv)]; b1=b[np.minimum(i//k+1,nv)]; t=(i%k)/k; t=t*t*(3-2*t)
        if isinstance(bones,(list,tuple)) and any(isinstance(q,tuple) for q in bones):      # (bone, bone, share of the second): wide soft bends
            D=[{q[0]:1-q[2],q[1]:q[2]} if isinstance(q,tuple) else {q:1.} for q in bones]; b0,b1,t=np.zeros(nv*k+1,int),np.zeros(nv*k+1,int),np.zeros(nv*k+1)
            for j in i:
                r=min(j//k,nv-1); e=j/k-r; W={}
                for d,c in((D[r],1-e),(D[r+1],e)):
                    for n,x in d.items(): W[n]=W.get(n,0)+x*c
                z=sorted(W.items(),key=lambda x:-x[1])[:2]; z=z+z[:1] if len(z)<2 else z; b0[j],b1[j]=s.bi(z[0][0]),s.bi(z[1][0]); t[j]=0 if z[0][0]==z[1][0] else z[1][1]/(z[0][1]+z[1][1])
        for side in((1,-1) if twin else (1,)):
            p=P*np.array([side,1,1]); o=lambda q:q if side==1 or not s.names else np.array([s.bi(s.names[j][:-1]+'R' if s.names[j].endswith('L') else s.names[j]) for j in q]); s.lists.setdefault(s.cur,[]).append(dict(P=p,TX=TX,TY=TY,b0=o(b0),b1=o(b1),w=t,flip=(side<0)^flip,hard=hard,back=flip,k=k,m=getattr(s.at,'kinds',{}).get(share),bone=str(bones[0] if isinstance(bones,(list,tuple)) else bones)))
            if getattr(f,'cap',0) and np.abs(p[:,0]-p[:,-1]).max()<1e-6:      # tubes get round ends
                for i,j in((0,1),(-1,-2)):
                    g=p[i]; c=g[:-1].mean(0); r=np.linalg.norm(g-c,axis=1).max()
                    if r<.004: continue
                    d=norm(c-p[j][:-1].mean(0)); a=np.linspace(0,np.pi/2,k+1)[:,None,None]; q=c+(g-c)*np.cos(a)+d*r*.40*np.sin(a); tx,ty=np.repeat(TX[i:][:1],k+1,0),np.repeat(TY[i:][:1],k+1,0); m=lambda v:np.full(k+1,v[i]); z=slice(None,None,-1) if i==0 else slice(None); s.lists[s.cur].append(dict(P=q[z],TX=tx,TY=ty,b0=m(o(b0)),b1=m(o(b1)),w=np.full(k+1,t[i]),flip=(side<0)^flip,hard=hard,back=flip,k=k,m=getattr(s.at,'kinds',{}).get(share),bone=str(bones[0] if isinstance(bones,(list,tuple)) else bones)))
        return share
    def box(s,c,sz,paint,tex=(16,16),bone=None,skip='',M=None,top=1.,share=None,paints={}):
        """the same box, with round edges"""
        if s.at.dry: return K0.box(s,c,sz,paint,tex,bone,skip,M,top,share,paints)
        L=s.lists.setdefault(s.cur,[]); n0=len(L); sh=K0.box(s,c,sz,paint,tex,bone,skip,M,top,share,paints); new=L[n0:]; r=min(.055,min(abs(v) for v in sz)*.24); M=np.eye(3) if M is None else M; c=np.array(c,float); hs=np.array(sz,float)/2
        if r<.004: return sh
        for q in new:
            P=q['P']; back=lambda p:(p-c)@M; C=np.array([back(P[0,0]),back(P[0,1]),back(P[1,1]),back(P[1,0])]); n=norm(np.cross(C[1]-C[0],C[3]-C[0])); a=np.linalg.norm(C[1]-C[0]); b=np.linalg.norm(C[3]-C[0]); ru,rv=min(.45,r/max(a,1e-6)),min(.45,r/max(b,1e-6)); us=np.array([0,ru,1-ru,1]); vs=np.array([0,rv,1-rv,1])
            U,V=np.meshgrid(us,vs); U,V=U[...,None],V[...,None]; G=(C[0]*(1-U)+C[1]*U)*(1-V)+(C[3]*(1-U)+C[2]*U)*V; eu,ev=norm(C[1]-C[0]),norm(C[3]-C[0]); N=np.broadcast_to(n,G.shape).copy()
            for j in range(4):
                for i in range(4):
                    d=[n]+([eu*(-1 if i==0 else 1)] if i in(0,3) else [])+([ev*(-1 if j==0 else 1)] if j in(0,3) else [])
                    if len(d)>1: G[j,i]-=sum(d)*r*(1-1/np.sqrt(len(d))); N[j,i]=norm(sum(d))
            tx=lambda T,w_:T[0,0]+(T[0,1]-T[0,0])*us if w_ else T[0,0]+(T[1,0]-T[0,0])*vs
            q['P']=G@M.T+c; q['N0']=N@M.T; q['TX'],q['TY']=np.meshgrid(tx(q['TX'],1),tx(q['TY'],0)); q['b0']=q['b1']=np.full(4,q['b0'][0]); q['w']=np.zeros(4); q['k']=3
        return sh
    def _normals(s,parts):
        """smooth where pieces meet in the same place"""
        S=[q for q in parts if not q['hard']]; F=[]
        for q in parts:
            P=q['P']; n=np.cross(P[1:,1:]-P[:-1,:-1],P[1:,:-1]-P[:-1,1:]); q['fn']=-n if q['flip'] else n
        if not S: return
        K=np.vstack([np.concatenate([np.round(q['P'].reshape(-1,3),4)+0.,np.full((q['P'].shape[0]*q['P'].shape[1],1),float(q['back']))],1) for q in S]); _,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.ravel(); A=np.zeros((inv.max()+1,3)); i=0
        for q in S:
            r,c=q['P'].shape[:2]; I=inv[i:i+r*c].reshape(r,c); i+=r*c; q['I']=I; fn=q['fn'].reshape(-1,3)
            for J in(I[:-1,:-1],I[:-1,1:],I[1:,:-1],I[1:,1:]): np.add.at(A,J.ravel(),fn)
        A=norm(A)
        for q in S: q['N']=A[q['I']]
    def tris(s,main=None):
        T=[]
        for nm,L in s.lists.items():
            if main and nm!='main': continue
            for q in L: P=q['P']; a,b,c,d=P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1]; T+=[np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)]
        T=np.vstack(T); return T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-9]
    shade=1.; hidden=(); rate={}
    def pack(s,tex=0):
        """head as on the DS (bones, scale, lists, reach, moves, place of the corners, faces, number of corners), table, faces, corners (place, picture, normal and openness, two bones and weights), moves"""
        W,Hh=s.at.w,s.at.h; V=[]; Lo=[]; F=[]; nv=0; allT=s.tris(1)
        for nm,parts in s.lists.items():
            s._normals(parts); idx=[]; low=[]
            for q in parts:
                P=q['P']; r,c=P.shape[:2]; N=q.get('N0',q.get('N')); b0=np.repeat(np.asarray(q['b0'])[:,None],c,1); b1=np.repeat(np.asarray(q['b1'])[:,None],c,1); w=np.repeat(np.asarray(q['w'],float)[:,None],c,1)
                def add(P,N,TX,TY,b0,b1,w): nonlocal nv; V.append(np.concatenate([P.reshape(-1,3),TX.reshape(-1,1)/W,1-TY.reshape(-1,1)/Hh,N.reshape(-1,3),b0.reshape(-1,1),b1.reshape(-1,1),w.reshape(-1,1)]+(kind_(s,nm,q,P) if REAL else []),1)); nv+=len(V[-1]); return nv-len(V[-1])
                if q['hard'] and N is None:
                    for j in range(r-1):
                        for i in range(c-1): g=(slice(j,j+2),slice(i,i+2)); n=norm(q['fn'][j,i]); o=add(P[g],np.broadcast_to(n,(2,2,3)),q['TX'][g],q['TY'][g],b0[g],b1[g],w[g]); idx+=[[o,o+1,o+3],[o,o+3,o+2]] if not q['flip'] else [[o,o+3,o+1],[o,o+2,o+3]]; low+=idx[-2:]
                else:
                    o=add(P,N,q['TX'],q['TY'],b0,b1,w); I=o+np.arange(r*c).reshape(r,c)
                    for I_,to in((I,idx),(I[::q['k'],::q['k']],low)): a,b,d,e=I_[:-1,:-1],I_[:-1,1:],I_[1:,1:],I_[1:,:-1]; t=np.stack([np.stack([a,b,d],-1),np.stack([a,d,e],-1)],2).reshape(-1,3); to+=(t if not q['flip'] else t[:,::-1]).tolist()
            F.append(np.array(idx,int).reshape(-1,3)); Lo.append(np.array(low,int).reshape(-1,3))
        nl=len(F); F+=Lo
        V=np.vstack(V); K=np.round(V*np.array([4096]*3+[4096]*2+[127]*3+[1,1,255]+[1,15]*bool(REAL))).astype(np.int64); _,fi,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); V=V[fi]; assert len(V)<65536,len(V)
        F=[inv[f] for f in F]; F=[f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])] for f in F]; F=[f[np.linalg.norm(np.cross(V[f[:,1],:3]-V[f[:,0],:3],V[f[:,2],:3]-V[f[:,0],:3]),axis=1)>1e-9] if len(f) else f for f in F]
        low=[fewer(V,f,.5,.006,0) for f in F[:nl]]; low=[a if len(a)<len(b) else b for a,b in zip(low,F[nl:])]; less=lambda a,b:[p if len(p)<len(q) else q for p,q in zip(a,b)]; far=less([fewer(V,f,.16,.022,1) for f in F[:nl]],low); F=F[:nl]+low+far+less([fewer(V,f,.05,.07,1) for f in F[:nl]],far); s.levels=[sum(map(len,F[k*nl:k*nl+nl])) for k in range(4)]; F=[inorder(f,len(V)) for f in F]
        reach=float(np.linalg.norm(V[:,:3],axis=1).max()); o,_=light(allT,V[:,:3]+V[:,5:8]*.012,V[:,5:8],64,min(.9,reach*.45)); ao=np.clip((.30+.70*np.clip(o*1.12,0,1))*s.shade+(1-s.shade),0,1)
        nb=len(s.names); head=[nb,4096,nl,int(reach*4096),len(s.anims),0,sum(map(len,F[:nl])),len(V)]; at=8+2*len(F)+2*len(s.anims); t=[]; body=b''
        for f in F: t+=[at*4+len(body),f.size]; body+=f.astype('<u2').tobytes(); body+=b'\0'*(-len(body)%4)
        head[5]=at*4+len(body); r=np.zeros(len(V),[('p','<f4',3),('t','<f4',2),('n','i1',4),('b','u1',4)]); r['p']=V[:,:3]; r['t']=V[:,3:5]; r['n'][:,:3]=np.round(V[:,5:8]*127); r['n'][:,3]=np.round(ao*127); w=np.round(V[:,10]*255); r['b'][:,0]=V[:,8]*3; r['b'][:,1]=V[:,9]*3; r['b'][:,2]=255-w; r['b'][:,3]=w if not REAL else np.round(V[:,11])*16+np.round(np.clip(V[:,12],0,1)*15); body+=r.tobytes()
        for n,A,loop in s.anims: t+=[at+len(body)//4,len(A)|int(bool(loop))<<16|(s.rate.get(n,1)-1)<<20]; body+=np.clip(np.round(A*4096),-32767,32767).astype('<i2').tobytes(); body+=b'\0'*(-len(body)%4)
        s.polys=head[6]; return np.array(head+t,'<u4').tobytes()+body
def build(fns,w,h,cols=256,ts=None):
    p=kit.Atlas(w*TS,h*TS,cols); p.dry=1
    for f in fns: f(p)
    a=kit.Atlas(w*TS,h*TS,cols); o=sorted(range(len(p.sh)),key=lambda i:p.sh[i],reverse=True); pl=[None]*len(o)
    for i in o: pl[i]=a.fit(p.sh[i][1],p.sh[i][0])
    a.plan=pl; return a,[f(a) for f in fns]
def picture(at):
    """the painted atlas, 0..255 with alpha; colours run on under the see-through dots"""
    from scipy.ndimage import distance_transform_edt as edt
    c,a=at.img[...,:3],at.img[...,3]>.5; i=edt(~a,return_distances=False,return_indices=True) if a.any() and not a.all() else None; c=c[i[0],i[1]] if i is not None else c; return np.concatenate([np.clip(c*255,0,255),a[...,None]*255.],-1)
kit.Model=Hd; kit.build=build; Base=kit.Model
# ------------------------------------------------------------------ strands of fur and grain of wood: thin, tapered, a little crooked
import shaggy
def strokes(A,B,nu,nv,th=.7,s=0,ln=.75):
    A,B=np.broadcast_arrays(np.asarray(A,float),np.asarray(B,float)); o=np.zeros(A.shape,bool); th=1-(1-th)*1.25
    for k in range(2):
        a=A*nu*1.7+k*.5; cu=np.floor(a); x=(a-cu)*2-1; h=kit.hash2(cu,0*cu,s+7+k*31); cv=B*nv*.9+h*9; row=np.floor(cv); t=(cv-row)/max(ln,.2); q=kit.hash2(cu,row,s+k*31); x=x-.45*np.sin(t*2.6+q*6.3)*t; o|=(q>th)&(t<1)&(np.abs(x)<.62*np.clip(np.sin(np.pi*np.clip(t,0,1)**.7),0,1)**.8)
    return o
shaggy.strokes=strokes
def soft(A,B,nu,nv,th=.7,s=0,ln=.75):
    """the same strands with soft edges, 0..1: no steps to be seen from near by"""
    A,B=np.broadcast_arrays(np.asarray(A,float),np.asarray(B,float)); o=np.zeros(A.shape); th=1-(1-th)*1.25
    for k in range(2):
        a=A*nu*1.7+k*.5; cu=np.floor(a); x=(a-cu)*2-1; h=kit.hash2(cu,0*cu,s+7+k*31); cv=B*nv*.9+h*9; row=np.floor(cv); t=(cv-row)/max(ln,.2); q=kit.hash2(cu,row,s+k*31); x=x-.45*np.sin(t*2.6+q*6.3)*t; w=.80*np.clip(np.sin(np.pi*np.clip(t,0,1)**.7),0,1)**.8; o=np.maximum(o,(q>th)*(t<1)*np.clip((w-np.abs(x))/.55,0,1))
    return o
def hair(A,B,nu,nv,s=0):
    """a coat of single hairs that lie over one another, each a little lighter or darker than its neighbours: -1..1. They point to where B grows"""
    A,B=np.broadcast_arrays(np.asarray(A,float),np.asarray(B,float)); o=np.zeros(A.shape); nu=int(nu)
    for k in range(3):
        a=A*nu+k/3; cu=np.floor(a); x=(a-cu)*2-1; i=cu%nu; h=kit.hash2(i,0*i,s+7+k*31); b=B*nv*(.75+.5*h)+h*9; row=np.floor(b); t=b-row; q=kit.hash2(i,row,s+k*31); r=kit.hash2(i,row,s+99+k*31); x=x-.50*(np.sin(t*2.4+q*6.3)-np.sin(q*6.3)); w=.95*np.clip(np.sin(np.pi*t**.6),0,1)**.7; c=np.clip((w-np.abs(x))/.6,0,1); o=o*(1-c)+(r*2-1)*c
    return o
