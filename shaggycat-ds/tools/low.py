"""The finely shaped models of the 3DS games made light enough for the DS: the same shapes with few faces, small pictures, and soft shade already painted into every corner. Run by build_3d.py on its own, because it changes the kit: python3 tools/low.py OUT.pkl"""
import os,sys,pickle,struct
H=os.path.dirname(os.path.abspath(__file__)); H3=os.path.join(H,'../../shaggycat-3ds/tools'); sys.path[:0]=[H,H3]
import hd,kit,numpy as np
from kit import norm
K0=hd.K0; A0=kit.Atlas
class Sheet(A0):
    """remembers where every dot lies on the model, for the shade"""
    def __init__(s,*a): super().__init__(*a); s.dots=[]
class Low(K0):
    tiny=.46; thin=0; headw=1.; koeyes=0; shade=1.; hidden=(); rate={}; sub=None; ts=1.; claws=0
    def surf(s,f,nu,nv,paint,tex=(32,32),bones=None,sym=True,twin=False,rows=None,cols=None,hard=False,wrap=True,flip=False,lift=0,share=None,key=False,fine=None):
        us=np.linspace(0,1,nu+1) if cols is None else np.array(cols,float); vs=np.linspace(0,1,nv+1) if rows is None else np.array(rows,float); nu,nv=len(us)-1,len(vs)-1; U,W=np.meshgrid(us,vs); P=f(U,W); pq=getattr(paint,'__qualname__',''); decal=pq.startswith('eyepaint'); w,h=[max(4,int(round(q*s.ts*(1.30 if pq=='headpaint' else .80 if decal else 1.)/2))*2) for q in tex]
        def nrm(A,B): e=2e-3; va,vb=np.clip(B-e,0,1),np.clip(B+e,0,1); n=norm(np.cross(f(A+e,B)-f(A-e,B),f(A,vb)-f(A,va))); return -n if flip else n
        if share is None:
            x0,y0=s.at.place(w,h); share=(x0,y0,w,h)
            if not s.at.dry:
                SS=4; tu=np.clip(((np.arange(w*SS)+.5)/SS-.5)/max(w-1,1),0,1); tv=np.clip(((np.arange(h*SS)+.5)/SS-.5)/max(h-1,1),0,1); lo,hi=us[0],us[-1]; uu=(tu*.5 if sym else lo+(hi-lo)*tu); vv=vs[0]+(vs[-1]-vs[0])*(1-tv); A,B=np.meshgrid(uu,vv); Q=f(A,B); N=nrm(A,B)
                c=np.asarray(paint(Q,N,A,B),float); c=np.concatenate([c,(np.abs(c-cast3.headpaint(Q,N,A,B)).max(-1,keepdims=True)>.03)*1.],-1) if decal else c; c=np.broadcast_to(c,Q.shape[:2]+(c.shape[-1],)) if c.ndim<3 else c; c=np.concatenate([c,np.ones(c.shape[:2]+(1,))],-1) if c.shape[-1]==3 else c
                a=c[...,3:]; q=(c[...,:3]*a).reshape(h,SS,w,SS,3).mean((1,3)); a=a.reshape(h,SS,w,SS,1).mean((1,3)); s.at.img[y0:y0+h,x0:x0+w]=np.concatenate([q/np.maximum(a,1e-6),a>=.5],-1); g=(slice(SS//2,None,SS),slice(SS//2,None,SS)); s.at.dots.append((s,x0,y0,w,h,Q[g],N[g]))
        def crossed():                                                        # the same eye once more, crossed out, a little larger
            if not(s.koeyes and getattr(paint,'eye',0) and s.cur=='main'): return
            c=P[:,:-1].reshape(-1,3); c=(c.min(0)+c.max(0))/2; s.cur='ko'; s.surf(lambda u,v:c+(f(u,v)-c)*1.09,nu,nv,cast3.crossed,(20,20),bones=bones,twin=twin,sym=False); s.cur='main'
        if s.at.dry: crossed(); return share
        x0,y0,w,h=share; tcu=(1-np.abs(1-2*us) if sym else (us-us[0])/(us[-1]-us[0])); tcv=1-(vs-vs[0])/(vs[-1]-vs[0]); TX=x0+.5+tcu*(w-1); TY=y0+.5+tcv*(h-1)
        pick=lambda q:(q[0] if q[2]<.5 else q[1]) if isinstance(q,tuple) else q; b=np.array([s.bi(pick(q)) for q in bones]) if isinstance(bones,(list,tuple)) else np.full(nv+1,s.bi(bones) if bones else 0)
        N=nrm(U,W); bad=~np.isfinite(N).all(-1)|(np.linalg.norm(N,axis=-1)<.5)
        if not hard: # where a surface runs to a point its direction comes from the ring beside it
            for j,k in((0,1),(nv,nv-1)):
                if np.linalg.norm(P[j]-P[j].mean(0),axis=1).max()<1e-4 and nv>1: N[j]=norm(np.broadcast_to(np.nan_to_num(N[k]).mean(0)+1e-9,N[j].shape))
        N=np.nan_to_num(N); P=P+N*.013 if decal else P; T=[P]; cap=[]
        if getattr(f,'cap',0) and np.abs(P[:,0]-P[:,-1]).max()<1e-6 and not hard:
            for i,j in((0,1),(-1,-2)):
                g=P[i]; c=g[:-1].mean(0); r=np.linalg.norm(g-c,axis=1).max()
                if r>=.004 and (f.cap>=1 or r<f.cap): d=norm(c-P[j][:-1].mean(0)); cap.append((i,c+d*r*.40,d))
        for side in((1,-1) if twin else (1,)):
            m=np.array([side,1,1]); bb=b if side==1 or not s.names else np.array([s.bi(s.names[i][:-1]+'R' if s.names[i].endswith('L') else s.names[i]) for i in b])
            s.lists.setdefault(s.cur,[]).append(dict(wt=s.headw if bones=='head' else 1.,whole=fine==2,face='eye' in pq or getattr(paint,'eye',0) or pq=='crossed' or (bones=='head' and not twin and abs(P[...,0].mean())<.01 and np.ptp(P[...,0])<.3 and nu>5 and P[...,2].mean()>.5),P=P*m,N=N*m,TX=TX.copy(),TY=TY.copy(),b=bb,flip=(side<0)^flip,hard=hard,back=flip,sym=sym,cap=[(i,c*m,d*m) for i,c,d in cap],twin=twin,mate=len(s.lists.get(s.cur,[]))-1 if side<0 else None))
        crossed()
        return share
    def tris(s,only=None):
        T=[]
        for L in ([s.lists[only]] if only else s.lists.values()):
            for q in L: P=q['P']; a,b,c,d=P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1]; T+=[np.stack([a,b,c],2).reshape(-1,3,3),np.stack([a,c,d],2).reshape(-1,3,3)]
        T=np.vstack(T); return T[np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-9]
    def _normals(s,parts):
        for q in parts: P=q['P']; n=np.cross(P[1:,1:]-P[:-1,:-1],P[1:,:-1]-P[:-1,1:]); q['fn']=-n if q['flip'] else n
    def slim(s,most):
        """leaves out the rows and columns that matter least, until few enough faces are left"""
        T=s.tris(); still=not s.names; L=[q for l in s.lists.values() for q in l]
        for q in L:                                                       # closed ends, only where they can be seen
            for i,c,d in q['cap']:
                o,_=hd.light(T,(c+d*.01)[None],d[None],32,1.2)
                if o[0]>.10:
                    z=lambda a:np.vstack([a[:1],a] if i==0 else [a,a[-1:]]); q['P']=z(q['P']); q['P'][i]=c; q['N']=z(q['N']); q['N'][i]=d; q['TY']=np.r_[q['TY'][0],q['TY']] if i==0 else np.r_[q['TY'],q['TY'][-1]]; q['b']=np.r_[q['b'][0],q['b']] if i==0 else np.r_[q['b'],q['b'][-1]]
            q['R']=list(range(q['P'].shape[0])); q['C']=list(range(q['P'].shape[1]))
        def cost(q): return (len(q['R'])-1)*(len(q['C'])-1)
        def err(P,keep,j,ax,other):
            i=keep.index(j); a,b=keep[i-1],keep[i+1]; G=np.take(np.take(P,other,axis=1-ax),range(a,b+1),axis=ax); G=np.moveaxis(G,ax,0); A,B=G[0],G[-1]; D=B-A; l=(D*D).sum(-1)+1e-12; e=0
            for k in range(1,len(G)-1): t=np.clip(((G[k]-A)*D).sum(-1)/l,0,1)[...,None]; e=max(e,np.linalg.norm(G[k]-A-D*t,axis=-1).max())
            return e
        size=max(np.ptp(np.concatenate([q['P'].reshape(-1,3) for q in L]),axis=0))
        for q in L:                                                       # what is round stays round: so many sides at least, by its size
            P=q['P']; closed=np.abs(P[:,0]-P[:,-1]).max()<1e-6; w=max(np.linalg.norm(r-r.mean(0),axis=1).max() for r in P)*2/size; pole=lambda r:np.linalg.norm(r-r.mean(0),axis=1).max()<.03*size*max(w,.1)
            q['lim']=(closed,(1 if not closed else 8 if w>.45 else 7 if w>.28 else 6 if w>.14 else 5 if w>.05 else 4 if w>.02 else 3),(1 if not(closed and pole(P[0]) and pole(P[-1])) else 5 if w>.4 else 4 if w>.07 else 3 if w>.02 else 2) if P.shape[0]>5 else 1)
        def options(q):
            o=[]; nu=q['P'].shape[1]-1; C=q['C']; R=q['R']
            if q['whole'] or q['hard'] and cost(q)<2: return o
            for j in R[1:-1]:
                e=err(q['P'],R,j,0,C)*q['wt']; i=R.index(j); e+=.02*size*(q['b'][j]!=q['b'][R[i-1]])*(q['b'][j]!=q['b'][R[i+1]])      # a bone is not lost
                o.append((e/np.sqrt(len(C)-1),('R',(j,)),len(C)-1,e))
            closed,lc,lr=q['lim']
            if len(R)-1<=lr: o=[]
            for j in C[1:-1]:
                if q['sym'] and j*2==nu: continue
                J=(j,nu-j) if q['sym'] and j*2!=nu else (j,)
                if q['sym'] and j*2>nu or any(k not in C for k in J): continue
                if len(C)-1-len(J)<lc: continue
                e=max(err(q['P'],C,k,1,R) for k in J)*q['wt']; n=len(J)*(len(R)-1); o.append((e/np.sqrt(n),('C',J),n,e))
            return o
        main=[q for q in L if q['mate'] is None]; mult={id(q):1 for q in main}
        for l in s.lists.values():
            for i,q in enumerate(l):
                if q['mate'] is not None: q['of']=l[q['mate']]; mult[id(q['of'])]=2
        floor_=min(q['P'][...,1].min() for q in L)
        def whole(q):                                                     # a stud, a claw, a small tooth: rather none at all than a leg without a knee
            P=q['P'].reshape(-1,3); w=np.sort(np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov((P-P.mean(0)).T)),0)))[::-1]*3.46; e=.45*w[1]+.04*w[0]; n=cost(q); e*=3 if P[:,1].min()<floor_+.02*size else 1; return (e/np.sqrt(n),('X',()),n,e) if e<.05*size and n>1 and not q['face'] else None
        opt=options
        for q in main: q['wh']=whole(q)
        options=lambda q:[] if q.get('off') else opt(q)+([(q['wh'][3]/np.sqrt(cost(q)),*q['wh'][1:])] if q['wh'] else [])
        n=lambda:sum(cost(q)*mult[id(q)] for q in main if not q.get('off')); O={id(q):options(q) for q in main}; worst=0
        while n()>most or 1:
            best=min(((o,q) for q in main for o in O[id(q)]),key=lambda x:x[0][0],default=None)
            if best is None or n()<=most and best[0][3]>.0016*size: break
            (_,(k,J),_,e),q=best; worst=max(worst,e)
            if k=='X': q['off']=1
            [q[k].remove(j) for j in J]; O[id(q)]=options(q)
        for k in s.lists: s.lists[k]=[q for q in s.lists[k] if not q.get('of',q).get('off')]
        L=[q for l in s.lists.values() for q in l]
        for q in L:
            o=q.get('of',q); R,C=o['R'],o['C']; q['P']=q['P'][np.ix_(R,C)]; q['N']=q['N'][np.ix_(R,C)]; q['TX']=q['TX'][C]; q['TY']=q['TY'][R]; q['b']=q['b'][R]
        s.count=(n(),worst/size)
    def tidy(s):
        """moves in the steps of the DS (30 pictures a second); slow ones keep every second step and run on smoothly"""
        A=[]
        for n,F,loop in s.anims:
            r=s.rate.get(n,1); N=len(F); n0=N/r; half=n0>=(24 if loop else 40); M=max(2,int(round(n0/(2 if half else 1)))); t=np.arange(M)*N/M if loop else np.linspace(0,N-1,M); i=np.floor(t+1e-9).astype(int); k=(t-i)[:,None,None,None]; G=F[i%N]*(1-k)+F[(i+1)%N if loop else np.minimum(i+1,N-1)]*k; A.append((n,G,int(bool(loop))|int(half)<<4))
        s.anims=A
def shade(at):
    """how much of the sky each dot sees, painted into the picture"""
    for m in {id(d[0]):d[0] for d in at.dots}.values():
        D=[d for d in at.dots if d[0] is m]; T=m.tris('main' if m.shade==.40 else None); reach=min(.9,np.linalg.norm(T.reshape(-1,3),axis=1).max()*.45); P=np.concatenate([d[5].reshape(-1,3) for d in D]); N=np.nan_to_num(np.concatenate([d[6].reshape(-1,3) for d in D])); o,_=hd.light(T,P+N*.012,N,64,reach); k=np.clip((.42+.58*np.clip(o*1.12,0,1))*m.shade+(1-m.shade),0,1); i=0
        for _,x,y,w,h,_,_ in D: at.img[y:y+h,x:x+w,:3]*=k[i:i+w*h].reshape(h,w,1); i+=w*h
kit.Model=Low; kit.Atlas=A0; hd.Base=Low
import scene3,cast3,props,shaggy,foes,scenery3d as S3
for m_ in(scene3,cast3,props,shaggy,foes,S3): m_.Model=Low if hasattr(m_,'Model') else None      # hd has loaded some of them already
CAST='cat mouse crow robo spider dog crab puffer frog bat king'.split()
foes.BIG=1; LIKED='mouse robo puffer'.split()                                   # these stay as they always were on the DS, only with soft shade
def fn(n): return getattr(props,n) if n in 'lantern milk tuna basket crate boxq used spring bell cheese spikes gold'.split() and hasattr(props,n) else next(getattr(m,n) for m in((foes,) if n in LIKED else (cast3,) if n in CAST else (scene3,S3,props)) if hasattr(m,n))
def tagged(f,cap=0):
    def g(*a,**k):
        r=f(*a,**k)
        if cap: r.cap=cap                                                       # no tube with an open end
        else: r.eye=1 if f.__name__=='eyeball' else getattr(a[0],'eye',0)     # which paints are eyes: beaten, they are crossed out
        return r
    g.__name__=f.__name__; return g
foes.eyeball,foes.when,foes.limb=tagged(foes.eyeball),tagged(foes.when),tagged(foes.limb,1)
for m_ in(props,S3):
    for n_ in('limb','lathe'):
        if hasattr(m_,n_) and not getattr(getattr(m_,n_),'capped',0): setattr(m_,n_,tagged(getattr(m_,n_),.055)); getattr(m_,n_).capped=1      # the point in the middle of a lid; wide openings stay open
_toes=cast3.toes
def toes(*a,**k): b=__import__('inspect').signature(_toes).bind(*a,**k); b.arguments['claw']=b.arguments.get('claw') if Low.claws else None; return _toes(*b.args,**b.kwargs)      # claws as fine as a dot would hang in front of the paws
cast3.toes=toes
def settled(m):
    """on his back or pressed flat: no limb reaches further out than the body does, or it would be in the ground"""
    if not m.anims or m.anims[-1][0]!='ko': return
    n,A,l=m.anims[-1]; A=np.array(A,float); Q=m.lists['main']; R=np.concatenate([q['P'][...,1].ravel() for q in Q]); lo,hi=min(0,R.min()),R.max()
    for k in range(len(A)): Y=np.concatenate([(np.einsum('rci,ri->rc',q['P'],A[k][q['b'],:3,1])+A[k][q['b'],3,1][:,None]).ravel() for q in Q]); A[k][:,3,1]+=max(0,lo-Y.min())-(max(0,Y.max()-hi) if k>12 else 0)
    m.anims[-1]=(n,A,l)
def use(M):
    kit.Model=M
    for m_ in(scene3,cast3,props,shaggy,foes,S3): m_.Model=M if hasattr(m_,'Model') else None
@__import__('functools').lru_cache(None)
def fine(n):
    """the fine model: triangles, their places in its picture, the picture with its shade"""
    use(hd.Hd); s=[256,256]
    try: at,ms=hd.build([fn(n)],*s)
    finally: use(Low)
    m=ms[0]; tx=hd.picture(at)[...,:3]/255; T=[];U=[]
    for l in m.lists.values():
        for q in l:
            g=lambda A:np.concatenate([np.stack([A[:-1,:-1],A[:-1,1:],A[1:,1:]],2).reshape(-1,3,A.shape[-1]),np.stack([A[:-1,:-1],A[1:,1:],A[1:,:-1]],2).reshape(-1,3,A.shape[-1])]); a,b=g(q['P']),g(np.stack([q['TX'],q['TY']],-1)); (a,b)=(a[:,::-1],b[:,::-1]) if q['flip'] else (a,b); T.append(a);U.append(b)
    T,U=np.concatenate(T),np.concatenate(U); n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); k=np.linalg.norm(n_,axis=1)>1e-9; T,U,n_=T[k],U[k],norm(n_[k]); w=2.2 if n in('cottage','cabin','shack','tower') else .9
    return np.ascontiguousarray(T,np.float32),U,n_,tx,m.shade,w
def seen(n,out=.35,deep=3.,miss=None):
    """a paint: what the fine model shows at this place when looked at straight on from outside"""
    def f(P,N,A,B):
        import ctypes; T,U,nn,tx,sh,reach=fine(n); L=hd.clib(); L.cast.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int]+[ctypes.c_void_p]*2; O=np.ascontiguousarray((P+N*out).reshape(-1,3),np.float32); D=np.ascontiguousarray(-N.reshape(-1,3),np.float32); k=len(O); ix=np.zeros(k,np.int32); uv=np.zeros((k,2),np.float32); t=L.tree(T.ctypes.data,len(T)); L.cast(t,O.ctypes.data,D.ctypes.data,k,ix.ctypes.data,uv.ctypes.data); L.untree(t)
        j=np.maximum(ix,0); w=np.c_[1-uv.sum(1),uv]; q=(U[j]*w[...,None]).sum(1); H=(T[j]*w[...,None]).sum(1); G=nn[j]; G=np.where((G*D).sum(1,keepdims=True)>0,-G,G); x=np.clip(q[:,0],0,tx.shape[1]-1).astype(int); y=np.clip(q[:,1],0,tx.shape[0]-1).astype(int); c=tx[y,x]; o,_=hd.light(T,H+G*.012,G,48,reach); far=np.linalg.norm(H-O,axis=1)>out+deep; bad=(ix<0)|far
        l=np.clip((.42+.58*np.clip(o*1.12,0,1)),0,1)*(1+.16*np.clip((G-N.reshape(-1,3))@np.array([-.45,.7,.55]),-1,1)); c=c*l[:,None]; c[bad]=rgb(miss) if miss else c[~bad].mean(0) if (~bad).any() else .5; return np.clip(c,0,1).reshape(P.shape)
    return f
from kit import rgb,V,rot
def boxed(m,n,c,sz,tex,skip='d',out=.3,share=None,**kw): return m.box(c,sz,seen(n,out,**kw),tex,skip=skip,paints={k:seen(n,out,**kw) for k in 'frblt'} if share is None else {},share=share)
def house(n,ax=2.,az=1.5,h=2.72,by=.0):
    """walls, a gable roof with thickness, a chimney, a little roof over the door; windows, tiles and beams come from the fine model"""
    def f(at):
        m=Low(at); s=seen(n,.33); e=.08; X,Z=ax+e,az+e; sn=n=='cabin'
        for k,(a,b,tx) in dict(f=((-X,Z),(X,Z),(72,50)),b=((X,-Z),(-X,-Z),(56,40))).items(): m.face([(a[0],0,a[1]),(b[0],0,b[1]),(b[0],h,b[1]),(a[0],h,a[1])],s,tx)
        sd=None; ga=None
        for q in(1,-1): sd=m.face([(q*X,0,q*Z),(q*X,0,-q*Z),(q*X,h,-q*Z),(q*X,h,q*Z)],s,(48,44),share=sd); ga=m.face([(q*X,h,q*Z),(q*X,h,-q*Z),(q*X,4.5,0),(q*X,4.5,0)],s,(48,28),share=ga)
        return roofed(m,n,sn)
    f.__name__=n; return f
def roofed(m,n,sn):
    T,*_=fine(n); P=T.reshape(-1,3); hx=np.abs(P[(P[:,1]>3.5)&(np.abs(P[:,2])<1.)][:,0]).max(); zz=P[P[:,1]>2.3]; z1=np.abs(zz[:,2]).max() if 0 else 1.95; y0,y1=2.52,4.62; th=.20; top=None; un=None; ev=None; gb=None; hx=min(hx,2.62)
    # the slope as the fine model has it: highest points along the middle of the roof
    for q in(1,-1):
        A=[(-q*hx,y0+.12,q*z1),(q*hx,y0+.12,q*z1),(q*hx,y1+.06,0),(-q*hx,y1+.06,0)]; top=m.face(A,seen(n,.45),(96,48),share=top); D=V(0,-th,0); B=[V(*p)+D for p in A]
        un=m.face([B[1],B[0],B[3],B[2]],lambda P_,N,A,B:np.broadcast_to(rgb('4c3226'),P_.shape)*(.8+.3*B)[...,None],(8,8),share=un); ev=m.face([B[0],B[1],A[1],A[0]],lambda P_,N,A,B:np.broadcast_to(rgb('dcebff' if sn else 'fff0dc'),P_.shape)*(.62+.38*B)[...,None],(8,4),share=ev)
        for s in(1,-1): i,j=(1,2) if s*q>0 else (0,3); F=[B[i],B[j],A[j],A[i]]; gb=m.face(F if s*q>0 else F[::-1],lambda P_,N,A,B:np.broadcast_to(rgb('e4f0ff' if sn else 'fff4e4'),P_.shape)*.94,(8,4),share=gb if s*q>0 else None) if 0 else m.face(F if s*q>0 else F[::-1],lambda P_,N,A,B:np.broadcast_to(rgb('e4f0ff' if sn else 'fff4e4'),P_.shape)*.94,(4,4))
    return m
def tower(at):
    m=Low(at); s=None
    boxed(m,'tower',(0,3.98,0),(3.72,7.96,3.12),(60,120),skip='tdb',out=.24); m.face([(1.86,0,-1.56),(-1.86,0,-1.56),(-1.86,7.96,-1.56),(1.86,7.96,-1.56)],seen('tower',.24),(48,96)); boxed(m,'tower',(0,8.06,0),(4.0,.26,3.4),(56,8),skip='d',out=.1); return m
def shelf(at):
    m=Low(at); T,*_=fine('shelf'); P=T.reshape(-1,3); a,b=P.min(0),P.max(0); boxed(m,'shelf',((a+b)/2),(b-a)-.02,(56,72),skip='d',out=.1); return m
from kit import lathe,moved,limb,mix,hash2,smooth
def staves(n,a='b87440',b='e0a058',hoops=(),lo=0):
    """planks side by side, with iron hoops painted round them"""
    def f(P,N,A,B):
        k,q=np.floor(A*n).astype(int),(A*n)%1; c=np.clip(mix(a,b,hash2(k,k*0,5))*(1-.42*(np.abs(q-.5)>.42))[...,None]*(.93+.07*np.sin(B*7+k*2.3))[...,None],0,1)
        for h in hoops: d=B-h; c=np.where((np.abs(d)<.045)[...,None],mix('555c80','a4acc8',smooth(-.045,.02,d)*smooth(.045,.01,d)),c); c=np.where((np.abs(d+.055)<.012)[...,None],c*.62,c)
        return c
    return f
def lid(c,r,M=None,sides=8,dish=.0,up=1,n=5,a='c08048',b='e4a860'):
    """a round flat face; up: which way it looks"""
    M=np.eye(3) if M is None else M; f=lambda u,v:np.stack(np.broadcast_arrays(np.sin(2*np.pi*np.asarray(u,float))*r*(1-np.asarray(v,float)),-dish*up*np.minimum(1,np.asarray(v,float)*1.),np.cos(2*np.pi*np.asarray(u,float))*r*(1-np.asarray(v,float))),-1)@M.T+np.array(c,float); f.cap=0; return f
def boards(a,b,w,ax=0,o=None):
    o=np.zeros(3) if o is None else np.array(o,float); return lambda P,N,A,B:np.clip(mix(a,b,hash2(np.floor((P-o)[...,ax]*w+50),0*P[...,0].astype(int),3))*(1-.40*((((P-o)[...,ax]*w)%1)<.11))[...,None],0,1)
def barrel(at):
    m=Low(at); f=lathe([(.39,0),(.485,.35),(.485,.70),(.39,1.05)]); m.surf(f,9,3,staves(12,hoops=(.13,.36,.66,.89)),(56,36),sym=False); m.surf(lid((0,1.05,0),.39,dish=.03),9,1,boards('c08048','e4a860',9),(28,10),sym=False); m.shade=.9; m.tag='own'; return m
def rack(at):
    m=Low(at); g=lambda ax:scene3.grain('94603c','5c341c',ax=ax); p=q=b=e=None
    for x in(-1.45,0,1.45): p=m.box((x,1.23,0),(.18,2.46,1.0),g(1),(20,48),skip='d',share=p)
    for y in(.07,1.23,2.39):
        for x in(-.725,.725): q=m.box((x,y,0),(1.27,.12,.94),g(0),(28,8),skip='rl',share=q)
    for x in(-.725,.725):
        for y in(.62,1.78):
            c=(x,y,0); M=rot(90); b=m.surf(moved(lathe([(.41,-.48),(.49,-.16),(.49,.16),(.41,.48)]),M,c),8,3,staves(10,hoops=(.12,.36,.64,.88)),(40,24),sym=False,share=b)
            for s in(1,-1): e=m.surf(lid((x,y,.48*s),.41,rot(90 if s>0 else -90),dish=0),8,1,lambda P,N,A,B:np.where(((np.abs(P[...,0]-x)<.055)&(np.abs(P[...,1]-y+.20)<.055))[...,None],rgb('4c2c1c'),boards('c08048','e4a860',7,0)(P,N,A,B)*(1-.30*(B<.12))[...,None]),(28,12),sym=False,share=e)
    m.shade=.9; return m
def igloo(at):
    m=Low(at)
    def dome(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*np.pi*u; b=v*np.pi/2; return np.stack([1.5*np.cos(b)**.92*np.sin(a),1.52*np.sin(b),1.5*np.cos(b)**.92*np.cos(a)],-1)
    def ice(nx,rows,add=0):
        def f(P,N,A,B): r=np.floor(B*rows); x=A*nx+.5*(r%2); e=np.minimum(np.minimum((B*rows)%1,1-(B*rows)%1),np.minimum(x%1,1-x%1)*1.5); c=mix('c4dcfa','ffffff',hash2(np.floor(x),r,4)*.45+.45*((B*rows)%1)); c=np.clip(mix('6c9cdc',c,smooth(.02,.13,e)),0,1); return np.where((B>.86)[...,None],rgb('fbfdff'),c) if add else c
        return f
    m.surf(dome,12,5,ice(12,6,1),(96,48),sym=False)
    A_=lambda s,z0,z1:(lambda u,v:(lambda a,t:np.stack([np.sin(a)*.66*s,np.cos(a)*.90*s,z0+(z1-z0)*t],-1))(*np.broadcast_arrays((np.asarray(u,float)-.5)*np.pi,np.asarray(v,float))))
    m.surf(A_(1,1.0,2.05),8,1,ice(7,2),(48,16),sym=False,flip=True,fine=2); m.surf(A_(.72,1.0,2.05),8,1,lambda P,N,A,B:mix('1c3058','6c98d8',B),(12,12),sym=False,fine=2)
    ring=lambda k0,k1,z:(lambda u,v:(lambda a,t:np.stack([np.sin(a)*.66*(k0+(k1-k0)*t),np.cos(a)*.90*(k0+(k1-k0)*t),z+0*t],-1))(*np.broadcast_arrays((np.asarray(u,float)-.5)*np.pi,np.asarray(v,float))))
    m.surf(ring(1,.72,2.05),8,1,lambda P,N,A,B:mix('b8d4f8','ffffff',B),(16,6),sym=False,flip=True,fine=2); m.surf(ring(.74,0,1.56),8,1,lambda P,N,A,B:mix('142444','f0a040',.7*smooth(.75,.0,P[...,1])),(16,10),sym=False,flip=True,fine=2)
    m.shade=.92; return m
def chimney(at):
    """a brick stack with a wider brick crown and a deep black hole in it"""
    m=Low(at); W=scene3.world; br=W('bricks',.42,ao=lambda P:.76+.26*smooth(.1,.9,P[...,1])); st=W('stone',.5); m.box((0,.10,0),(1.14,.20,1.04),st,(24,6),skip='d'); m.box((0,1.06,0),(.98,1.72,.88),br,(40,60),skip='td')
    X,Z,x,z=.62,.57,.36,.31; y0,y1=1.92,2.36; s=None; r=None; h=None; dark=lambda P,N,A,B:mix('0c080c','7c4838',smooth(1.70,2.34,P[...,1])); m.box((0,(y0+y1)/2,0),(X*2,y1-y0,Z*2),W('bricks',.42),(40,14),skip='td'); m.face([(-X,y0,-Z),(X,y0,-Z),(X,y0,Z),(-X,y0,Z)],lambda P,N,A,B:np.broadcast_to(rgb('4c2820'),P.shape),(4,4))
    for k in range(4):
        a,b=[((-X,Z),(X,Z)),((X,Z),(X,-Z)),((X,-Z),(-X,-Z)),((-X,-Z),(-X,Z))][k]; c=lambda p:(np.sign(p[0])*x,np.sign(p[1])*z); (ax_,az),(bx,bz)=a,b; (cx,cz),(dx,dz)=c(b),c(a)
        r=m.face([(ax_,y1,az),(bx,y1,bz),(cx,y1,cz),(dx,y1,dz)],W('stone',.4),(24,6),share=r); h=m.face([(cx,1.60,cz),(dx,1.60,dz),(dx,y1,dz),(cx,y1,cz)],dark,(8,10),share=h)
    m.face([(-x,1.6,z),(x,1.6,z),(x,1.6,-z),(-x,1.6,-z)],lambda P,N,A,B:np.broadcast_to(rgb('0c080c'),P.shape),(4,4)); m.shade=.9; return m
def tank(at):
    """a water tank on four legs, hoops painted on, a tin roof"""
    m=Low(at); ir=scene3.plain('7880a8','40466c') if hasattr(scene3,'plain') else S3.plain('7880a8','40466c'); l=None
    for x in(-.84,.84):
        for z in(-.84,.84): l=m.surf(limb([(x*1.08,0,z*1.08),(x*.94,1.56,z*.94)],[(.085,.085)]*2),4,1,ir,(8,24),share=l,fine=2)
    for k in range(4): R=rot(0,90*k); [m.surf(limb([R@V(-.88*s,.25,.88),R@V(.80*s,1.40,.80)],[(.035,.035)]*2),3,1,ir,(4,16),fine=2) for s in((1,) if k%2 else (-1,))]
    m.surf(lathe([(1.18,1.52),(1.24,2.4),(1.18,3.30)]),12,2,staves(22,'c48448','e4ac68',(.14,.5,.86)),(112,48),sym=False,fine=2); m.surf(lid((0,1.52,0),1.18,rot(180)),12,1,boards('6c4424','8c5c34',4),(16,6),sym=False,fine=2)
    m.surf(lathe([(1.40,3.22),(.70,3.74),(.001,4.14)]),12,2,lambda P,N,A,B:mix('4c68a8','a0c0f0',smooth(-.1,1.,N[...,1]))*(1-.18*(np.abs(((A*12)%1)-.5)>.45))[...,None],(64,24),sym=False,fine=2); m.surf(lathe([(1.40,3.22),(1.10,3.24)]),12,1,lambda P,N,A,B:np.broadcast_to(rgb('34406c'),P.shape),(8,4),sym=False,flip=True,fine=2); m.shade=.9; return m
OWN=dict(tank=tank,barrel=barrel,rack=rack,igloo=igloo,chimney=chimney)
PROXY=dict(**OWN,cottage=house('cottage'),shack=house('shack'),cabin=house('cabin',2.13,1.63),tower=tower,shelf=shelf)
#        sheet, (model, most faces) ..., size of the picture
SHEETS=[('cat',[('cat',int(os.environ.get('CATN',820)))],256,256),('king',[('king',1000)],256,256),('items',[(n,m) for n,m in dict(milk=60,tuna=64,basket=84,crate=6,boxq=26,used=26,spring=110,bell=90,cheese=5,spikes=24,gold=100).items()],128,128),
  ('s0',[('sofa',150),('shelf',90),('table',70),('tv',150),('cattree',100),('clock',80),('aquarium',90)],256,256),('s1',[('fence',40),('log3',40)],128,128),('s2',[('acunit',40)],64,64),('s3',[('boat',160),('barrel',80)],256,128),('s4',[('rack',280),('barrel',70)],256,128),('s5',[('igloo',150)],128,128),
  ('sign',[('sign3',14)],64,64),('doors',[('doorout',26),('doorin',26),('carton3',22),('cartonc',12)],256,128)]+[('f_'+n,[(n,m)],0,0) for n,m in dict(mouse=400,crow=400,robo=400,spider=430,dog=580,crab=400,puffer=400,frog=540,bat=350).items()]
def few(a,n=(6,3,3,3)):
    """sixteen colours for a cat: so many for his dark fur, the white, what is pink and what is green"""
    from scipy.cluster.vq import kmeans2
    on=a.img[...,3]>.5; px=a.img[on][:,:3]; r,g,b=px.T; mx,mn=px.max(1),px.min(1); gr=(g>b*1.25)&(g>r*1.02)&(mx>.25); pk=~gr&(r>b*1.12)&(r>g*1.22)&(mx>.3); li=~gr&~pk&(mn>.42); L=[~gr&~pk&~li,li,pk,gr]
    a.pal=np.clip(np.concatenate([kmeans2(px[m],k,40,minit='++',seed=5)[0] for m,k in zip(L,n)]),0,1)
def sheet(g):
    k,L,w,h=g; F=[PROXY.get(n) or fn(n) for n,_ in L]; out=None; Low.ts=1.; cols=256
    if k=='cat': Low.ts=1.9; cols=int(os.environ.get('CATC',16))      # few colours, but fine dots: just as many bytes as 128 x 256 in 256 colours
    Low.headw=2.2 if k=='cat' else 1.7 if k=='f_dog' else 1.; Low.claws=k=='king'; Low.koeyes=k[2:] in LIKED
    if not w: w=h=128
    while 1:
        try:
            p=Sheet(w,h,cols); p.dry=1; [f(p) for f in F]; a=Sheet(w,h,cols); o=sorted(range(len(p.sh)),key=lambda i:p.sh[i],reverse=True); pl=[None]*len(o)
            for i in o: pl[i]=a.fit(p.sh[i][1],p.sh[i][0])
            break
        except ValueError as e:
            if 'atlas full' not in str(e): raise
            Low.ts*=.94
    a.plan=pl; M=[f(a) for f in F]
    if k=='cat': M[0].shade=.40                                        # only a breath of shade: fur is dark enough
    for (n,_),m in zip(L,M):
        if k[:2]=='f_': m.shade=.62
        if n in LIKED: K=foes.knock(n); m.anim('ko',foes.KON,K if n!='mouse' else lambda t:{b:(v[0]*.8,v[1],v[2]*.42) if b[0] in 'fh' and len(b)==2 else v for b,v in K(t).items()},False)      # the mouse has feet but no legs: flung out far they would come off
        settled(m)
    shade(a); out=[]
    if cols==16: few(a)
    for (n,most),m in zip(L,M):
        if m.names: m.tidy()
        m.slim(most); out.append((n,m.pack(),m.count))
    return k,out,kit.texture(a),a.img,round(Low.ts,2),a.y
FLATS=[('tree',128,128),('bush',64,32),('sunflower',32,64),('shroom',64,64),('tulips',64,64),('plant',64,64),('lamp',64,128),('antenna',64,64),('umbrella',64,64),('bollard',32,32),('lantern',32,64),('bottles',64,64),('pine',64,128),('snowman',64,64),('lamppost',32,128),('lantern3',32,128),('birdhouse3',64,128),('rock',64,32),('palm',128,128)]
WIDE=dict(tree=4.7,bush=2.9,pine=2.6,rock=3.0,palm=4.4,tulips=2.0,sunflower=1.5,shroom=1.7)      # drawn in Blender by art/flats.py: how many blocks wide the picture is
FAR=[(n,32,32) for n in 'mouse crow robo spider dog crab puffer frog bat'.split()]
def flat(g):
    """a fine model seen from the front and a little from above, every dot from sixteen rays, 15 colours and a clear one -> name, texture, (half width, height, foot) in blocks, picture"""
    import ctypes; pass
    n,w,h=g; S=5
    if n in WIDE:
        from PIL import Image
        im=np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/flat_'+n+'.png')).convert('RGBA'),float)/255; q=im.shape[0]//h; k=im.reshape(h,q,w,q,4); a_=k[...,3:].mean((1,3)); rgb_=(k[...,:3]*k[...,3:]).sum((1,3))/np.maximum(k[...,3:].sum((1,3)),1e-6); on=a_[...,0]>(.30 if n=='sunflower' else .42); W=WIDE[n]
        return coloured(n,w,h,rgb_,on,(W,W*h/w,-.06))
    T,U,nn,tx,sh,reach=fine(n); a=np.radians(-9 if n!='lantern' else 0); Rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); yw=np.radians(35 if n in CAST else 25 if n=='birdhouse3' else 0); Ry=np.array([[np.cos(yw),0,np.sin(yw)],[0,1,0],[-np.sin(yw),0,np.cos(yw)]]); M=(Rx.T@Ry).astype(float); T=np.ascontiguousarray(T.astype(float)@M.T,np.float32); nn=nn@M.T
    P=T.reshape(-1,3); x0,x1,y0,y1=P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(); hw=max(-x0,x1)*(1+1.6/w); hh=(y1-y0)*(1+1.2/h); foot=y0; X=(np.arange(w*S)+.5)/(w*S)*2*hw-hw; Y=foot+hh*(1-(np.arange(h*S)+.5)/(h*S)); X,Y=np.meshgrid(X,Y); z=P[:,2].max()+.3
    L=hd.clib(); L.cast.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int]+[ctypes.c_void_p]*2; O=np.ascontiguousarray(np.stack([X,Y,0*X+z],-1).reshape(-1,3),np.float32); D=np.ascontiguousarray(np.broadcast_to(np.array([0,0,-1.]),O.shape),np.float32); k=len(O); ix=np.zeros(k,np.int32); uv=np.zeros((k,2),np.float32); tr=L.tree(T.ctypes.data,len(T)); L.cast(tr,O.ctypes.data,D.ctypes.data,k,ix.ctypes.data,uv.ctypes.data)
    hit=ix>=0; j=ix[hit]; q=uv[hit]; b=np.c_[1-q.sum(1),q]; c2=(U[j]*b[...,None]).sum(1); H=(T[j]*b[...,None]).sum(1); G=nn[j]; G=np.where(G[:,2:]<0,-G,G); c=tx[np.clip(c2[:,1],0,tx.shape[0]-1).astype(int),np.clip(c2[:,0],0,tx.shape[1]-1).astype(int)]; o,_=hd.light(T,(H+G*.012).astype(np.float32),G.astype(np.float32),24,min(reach,.8)); lit=.52+.60*np.clip(G@norm(np.array([-.45,.70,.55])),0,1); c=np.clip(c*(lit*(.50+.55*np.clip(o*1.1,0,1)))[:,None],0,1)
    im=np.zeros((k,4)); im[hit,:3]=c; im[hit,3]=1; im=im.reshape(h,S,w,S,4); a_=im[...,3:].mean((1,3)); rgb_=(im[...,:3]).sum((1,3))/np.maximum(im[...,3:].sum((1,3)),1e-6); on=a_[...,0]>(.42 if n not in('antenna','sunflower') else .28)
    return coloured(n,w,h,rgb_,on,(2*hw,hh,foot))
def coloured(n,w,h,rgb_,on,size):
    from scipy.cluster.vq import kmeans2
    m=rgb_.mean(-1,keepdims=True); rgb_=np.clip(m+(rgb_-m)*1.12,0,1); px=rgb_[on]; K,l=kmeans2(px,15,30,minit='++',seed=3); K=np.round(np.clip(K,0,1)*31).astype(int); d=((rgb_[...,None,:]-K/31)**2).sum(-1); I=np.where(on,d.argmin(-1)+1,0).astype(np.uint8); d4=I.reshape(-1); d4=(d4[::2]|d4[1::2]<<4).astype(np.uint8).tobytes(); pal=[0]+[int(p[0]|p[1]<<5|p[2]<<10)|(0x8000 if n in('lamppost','lantern3') and p[0]>21 and p[1]>14 and p[0]>p[2]+3 else 0) for p in K]      # the glass of a lamp stays bright at night
    import struct as st_; t=st_.pack('<HHHHI',w,h,3|8,16,len(d4))+st_.pack('<16H',*pal)+d4; out=np.zeros((h,w,4)); out[on]=np.c_[K[I[on]-1]/31,np.ones(on.sum())]; return n,t,size,out
if __name__=='__main__':
    from multiprocessing import Pool
    only=sys.argv[2:]; S=[g for g in SHEETS if not only or g[0] in only]
    with Pool(4) as p: R=p.map(sheet,sorted(S,key=lambda g:g[0] not in('king','cat','s0')),1); F=[] if only else p.map(flat,FLATS+FAR,1)
    pickle.dump(R if only else (R,F),open(sys.argv[1],'wb'))
    for k,ms,t,_,ts,y in R: print(k,'x%.2f'%ts,len(t),y,[(n,c[0],'%.3f'%c[1],len(b)) for n,b,c in ms])
