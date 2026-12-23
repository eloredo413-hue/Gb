"""Does any part of a character go into another, in any frame of any move? python3 tools/clash.py [names]
Where parts grow out of each other while he stands (and just beside such a seam) they may of course touch. Everything else counts, by how deep it goes."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,ctypes,numpy as np,hd,cast3,kit
from scipy.spatial import cKDTree
SEAM=.065; FOLD=.12; TOL=.030                                                               # deeper than this shows
def parts(m):
    L=[q for q in m.lists['main']]; m._normals(L); G=[]
    # surfaces on the same bones that touch are one part: a paw and its claws, a head and its nose
    for q in L:
        b=set(np.asarray(q['b0'])[np.asarray(q['w'])<.99].tolist())|set(np.asarray(q['b1'])[np.asarray(q['w'])>.01].tolist()); G.append(dict(q=[q],b=b))
    U={}
    for g in G:
        k=tuple(sorted(g['b']))
        if len(k)==1 and k in U: U[k]['q']+=g['q']
        elif len(k)==1: U[k]=g
        else: U[(k,id(g))]=g
    return list(U.values())
def mesh(g,M):
    P=[];T=[];n=0; R=M[:,:3]; t=M[:,3]
    for q in g['q']:
        p=q['P']; r,c=p.shape[:2]
        if M is not None: w=np.asarray(q['w'],float)[:,None,None]; f=lambda b:np.einsum('ric,rcd->rid',p,R[b])+t[b][:,None]; p=f(np.asarray(q['b0']))*(1-w)+f(np.asarray(q['b1']))*w
        I=np.arange(r*c).reshape(r,c); a,b,d,e=I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]; x=np.concatenate([np.stack([a,b,d],-1).reshape(-1,3),np.stack([a,d,e],-1).reshape(-1,3)]); x=x[:,::-1] if q['flip'] else x; P.append(p.reshape(-1,3)); T.append(x+n); n+=r*c
    return np.concatenate(P),np.concatenate(T)
D3=[np.float32(d)/np.linalg.norm(d) for d in((.31,.85,.42),(-.62,.33,-.71),(.70,-.20,-.68))]
def inside(p,P,T):
    """which points are within a closed mesh: two of three rays first meet a wall from behind (a ray only sees faces that look at it, so every face is there twice, turned round)"""
    L=hd.clib(); L.cast.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int]+[ctypes.c_void_p]*2; X=np.ascontiguousarray(P[T],np.float32); a=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1); X=X[a>1e-9]; nf=len(X); X=np.ascontiguousarray(np.concatenate([X,X[:,::-1]])); t=L.tree(X.ctypes.data,len(X)); O=np.ascontiguousarray(p,np.float32); v=np.zeros(len(p),int)
    for d in D3:
        D=np.ascontiguousarray(np.tile(d,(len(O),1)),np.float32); I=np.zeros(len(O),np.int32); B=np.zeros((len(O),2),np.float32); L.cast(t,O.ctypes.data,D.ctypes.data,len(O),I.ctypes.data,B.ctypes.data); v+=I>=nf
    L.untree(t); return v>=2
AIR=dict(cat='jump fall flip pounce hurt wall win swim climb hang dive slam grip claw claw2 whirl'.split(),king=['jump'],crow=['fly'],spider=['hang'],puffer=['swim'],bat=['fly','hang'],frog=['leap'])
def check(name,anims=None,most=999,tol=TOL):
    f=getattr(cast3,name); a=kit.Atlas(8,8); a.dry=1; B=kit.Atlas(1024,1024)
    for s in((128,128),(128,256),(256,256)):
        try: at,ms=hd.build([lambda at:quick(f,at)],*s); break
        except ValueError: pass
    m=ms[0]; G=parts(m); nm=m.names; I0=np.stack([np.vstack([np.eye(3),np.zeros(3)])]*len(nm)); I0=np.stack([I0[i] for i in range(len(nm))])
    rest=[mesh(g,I0) for g in G]; size=[np.linalg.norm(np.ptp(r[0],axis=0)) for r in rest]; J=[(i,j) for i in range(len(G)) for j in range(len(G)) if i!=j and size[j]>.09 and closed(G[j])]; out=[]
    scale=max(1.,np.linalg.norm(np.ptp(np.concatenate([r[0] for r in rest]),axis=0))/1.9); R0={}
    for i,j in J:      # what is in there, or right beside it, while he stands: the seam of a joint, which may fold
        p=rest[i][0]; P,T=rest[j]; d=cKDTree(np.concatenate([P,P[T].mean(1)])).query(p,distance_upper_bound=.3*scale)[0]; x=inside(p,P,T)|(d<SEAM*scale)
        if x.any(): R0[i,j]=x
    for an,A,lp in m.anims:
        if anims and an not in anims: continue
        W={}
        for k in np.unique(np.linspace(0,len(A)-1,min(len(A),most)).astype(int)):
            M=[mesh(g,A[k]) for g in G]; tr=[None]*len(G)
            if an not in AIR.get(name,()):
                for i,q in enumerate(M):
                    d=-q[0][:,1].min()
                    if d>.045*scale and d>W.get((i,-1),(0,))[0]: W[i,-1]=(d,k)
            for i,j in J:
                if not box(M[i][0],M[j][0]): continue
                p=M[i][0]; lo,hi=M[j][0].min(0),M[j][0].max(0); s=((p>lo)&(p<hi)).all(1); r0=R0.get((i,j)); s=s if r0 is None else s&~r0
                if not s.any(): continue
                x=np.flatnonzero(s); x=x[inside(p[x],*M[j])]
                if len(x):
                    if tr[j] is None: P,T=M[j]; c=np.concatenate([P,P[T].mean(1)]); tr[j]=cKDTree(c)
                    d=tr[j].query(p[x])[0].max()
                    if d>(FOLD if r0 is not None and r0.mean()>.04 else tol)*scale and d>W.get((i,j),(0,))[0]: W[i,j]=(d,k)
        for (i,j),(d,k) in W.items(): out.append((round(float(d),3),an,int(k),'+'.join(nm[b] for b in sorted(G[i]['b'])),'into','+'.join(nm[b] for b in sorted(G[j]['b'])) if j>=0 else 'floor'))
    return name,sorted(out,reverse=True)
def closed(g):
    """a cloth has no inside"""
    return not any(abs(q['P'][:,0]-q['P'][:,-1]).max()>1e-4 for q in g['q'])
def box(a,b): return (a.min(0)<b.max(0)).all() and (b.min(0)<a.max(0)).all()
def quick(f,at): return f(at)
_paint=hd.Hd.surf
def plain(s,f,nu,nv,paint,tex=(32,32),**k): return _paint(s,f,nu,nv,(lambda P,N,A,B:np.broadcast_to(np.float32([.5,.5,.5]),P.shape)) if paint is not None else None,(4,4),**k)
if __name__=='__main__':
    from multiprocessing import Pool
    hd.Hd.surf=plain; N=[a for a in sys.argv[1:] if ':' not in a] or 'king cat mouse crow robo spider dog crab puffer frog bat'.split(); AN=[a[1:].split(',') for a in sys.argv[1:] if a[0]==':']; bad=0
    global job
    def job(a): return check(a[0],[a[1]])
    import moves
    cast3.catrig(); cast3.kingrig(); J=[(n,x) for n in N for x in ([q[0] for q in (cast3.catrig()[1] if n=='cat' else cast3.kingrig()[1])] if n in('cat','king') else [q for q in ANI(n)]) if not AN or x in AN[0]] if 0 else None
    def an(n):
        if n=='cat': return [q[0] for q in cast3.catrig()[1]]
        if n=='king': return [q[0] for q in cast3.kingrig()[1]]
        a=kit.Atlas(8,8); a.dry=1; return [q[0] for q in getattr(cast3,n)(a).anims]
    J=[(n,x) for n in N for x in an(n) if not AN or x in AN[0]]
    with Pool(4) as p: R=p.map(job,J,1)
    for (n,x),(_,o) in zip(J,R):
        for w in o[:6]: print(n,*w); bad+=1
    print(len(J),'moves of',len(N),'characters:',bad or 'no','clashes'); sys.exit(bad>0)
