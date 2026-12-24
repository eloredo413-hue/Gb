"""The rendered pictures in art/ -> what New Shaggy Cat for DS holds: tile layers with a day and a night palette, sprites, ground."""
import os,sys,heapq
import numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
from lib2d import c15
H=os.path.dirname(os.path.abspath(__file__)); ART=H+'/../art/'
def pic(n): return np.asarray(Image.open(ART+n+'.png').convert('RGBA'),float)/255
def palette(X,n,seed=3):
    """n colours for points of any number of dimensions (day and night of the same dot belong together)"""
    X=np.asarray(X,np.float32); u=np.unique(np.round(X*31)/31,axis=0)
    if len(u)<=n: return u
    r=np.random.default_rng(seed); Y=X if len(X)<24000 else X[r.choice(len(X),24000,False)]; Y=np.concatenate([Y,u[r.choice(len(u),min(len(u),6000),False)]]) if len(X)>=6000 else Y      # rare colours count too
    return kmeans2(Y,n,30,minit='++',seed=seed,missing='raise' if 0 else 'warn')[0]
def near_(P,X): return cKDTree(P).query(X)[1]
FL=[lambda t:t,lambda t:t[...,:,::-1,:],lambda t:t[...,::-1,:,:],lambda t:t[...,::-1,::-1,:]]
def fewer(T,n):
    """tiles (m,8,8,c), c-1 colours and how solid -> the n to keep, and for every tile which one stands for it, and how it is turned"""
    m=len(T); A=T.copy(); A[...,:-1]*=A[...,-1:]; A[...,-1]*=3; f=lambda Q:np.concatenate([Q.reshape(m,-1),Q.mean((1,2))*8*1.6],1).astype(np.float32)      # a wrong tone all over shows more than a wrong dot
    a=f(A); D=None
    for k,g in enumerate(FL):
        b=f(g(A)); d=(a*a).sum(1)[:,None]+(b*b).sum(1)[None]-2*a@b.T
        if D is None: D,F=d,np.zeros((m,m),np.uint8)
        else: z=d<D-1e-4; D=np.where(z,d,D); F[z]=k
    D=np.maximum(D,0); np.fill_diagonal(D,0); on=np.ones(m,bool); rep=np.arange(m); mem=[[i] for i in range(m)]; Q=D.copy(); np.fill_diagonal(Q,np.inf)
    def cost(r): return Q[mem[r]].min(1).sum()-D[mem[r],r].sum()
    h=[(cost(r),r) for r in range(m)]; heapq.heapify(h); left=m; tot=0
    while left>n:
        c,r=heapq.heappop(h)
        if not on[r]: continue
        q=cost(r)
        if h and q>h[0][0]+1e-6: heapq.heappush(h,(q,r)); continue
        on[r]=False; Q[:,r]=np.inf; left-=1; tot+=q
        for i in mem[r]: j=int(Q[i].argmin()) if True else 0; rep[i]=j; mem[j].append(i)
        mem[r]=[]
    keep=np.flatnonzero(on); at=np.zeros(m,int); at[keep]=np.arange(len(keep)); return keep,at[rep],F[np.arange(m),rep],tot
def layer(day,night,rows,n):
    """a picture (rows of 8 dots that can be seen: rows) -> tiles, map, palettes of 256, and how good it is"""
    h,w=day.shape[:2]; a=(day[...,3]>.5).astype(float); X=np.concatenate([day[...,:3],(day if night is None else night)[...,:3],a[...,None]],-1); X[a<.5]=0; X[:rows[0]*8]=0; X[rows[1]*8:]=0
    T=X.reshape(h//8,8,w//8,8,7).swapaxes(1,2).reshape(-1,8,8,7); full=T[...,6].any((1,2)); idx=np.flatnonzero(full); U,inv=np.unique(np.round(T[idx]*255).astype(np.uint8).reshape(len(idx),-1),axis=0,return_inverse=True); U=U.reshape(-1,8,8,7)/255.
    keep,at,fl,_=fewer(U,min(len(U),n-1)); K=U[keep]; wt=K[K[...,6]>.5][:,:6]; P=palette(wt,255); I=np.where(K[...,6]>.5,near_(P,K[...,:6].reshape(-1,6)).reshape(K.shape[:3])+1,0).astype(np.uint8)
    M=np.zeros(len(T),int); q=inv.reshape(-1); M[idx]=(at[q]+1)|(fl[q].astype(int)<<10); M=M.reshape(h//8,w//8); M=np.concatenate([M[:,x:x+32] for x in range(0,w//8,32)])
    P=np.vstack([np.zeros((1,6)),P,np.zeros((255-len(P),6))]); V=np.concatenate([np.zeros((1,8,8),np.uint8),I]); 
    e=0
    for i,g in enumerate(FL): z=fl==i; R=g(P[I[at[z]]]); e+=(((R-U[z][...,:6])[U[z][...,6]>.5])**2).sum()
    print(f'  {len(idx)} tiles, {len(U)} different, {len(keep)} kept, off by {255*(e/max(1,(U[...,6]>.5).sum()*6))**.5:.1f}'); return V.tobytes(),M.astype('<u2').tobytes(),P[:,:3]*255,P[:,3:]*255,(V,M,P)
def backgrounds(t):
    if t==6: f=layer(pic('far60'),None,(3,29),1024); return f,None
    F,N=[(pic(f'{k}{t}0'),pic(f'{k}{t}1')) for k in('far','near')]
    if t==4:
        for q in N: q[232:]=q[231]
    # a little air in front of the painted worlds, so that whatever the cat can touch stands out
    AIR=[(('fff0d8',.14),('4c4470',.18)),(('dcf4ff',.15),('2c4488',.22)),(('ffc8c0',.13),('303c98',.20)),(('e0f4ff',.15),('2c448c',.20)),(('7060c0',.12),('3848a0',.15)),(('e8f4ff',.14),('4058a8',.16))][t]
    for L,w in((F,.6),(N,1.)):
        for q,(c,a) in zip(L,AIR): q[...,:3]=q[...,:3]*(1-a*w)+np.array([int(c[i:i+2],16)/255 for i in(0,2,4)])*a*w
    u=[len(np.unique(np.round(q[0].reshape(32,8,64,8,4).swapaxes(1,2).reshape(-1,256)*20)[:],axis=0)) for q in(F,N)]; k=4 if u[0]>=u[1] else 3
    return layer(*F,(3,29) if t in(2,3) else (3,27),k*256),layer(*N,(1,29),(7-k)*256)
def show(b,night,fx,nx,sky=(.4,.7,1.)):
    """as the DS will show it, for looking at: far layer moved by fx, near by nx"""
    O=np.zeros((192,256,3))+np.array(sky)
    for l,(x,y) in zip(b,((fx,40),(nx,40))):
        if l is None: continue
        V,M,P=l[4]; w=M.shape[0]//32*256; M=np.concatenate([M[i*32:i*32+32] for i in range(w//256)],1); T=V[M&1023]; T=np.where((M>>10&1)[...,None,None]>0,T[...,::-1],T); T=np.where((M>>11&1)[...,None,None]>0,T[...,::-1,:],T); I=T.swapaxes(1,2).reshape(256,w); I=np.roll(I,(-y,-x),(0,1))[:192,:256]; C=P[:,3:] if night else P[:,:3]; O=np.where((I>0)[...,None],C[I],O)
    return O
# ------------------------------------------------------------------ sprites: 32 colours, 8 steps of see-through
class Sheet:
    """pictures in one sheet 256 wide; pictures of one group share their colours. Each knows where its anchor (middle, lower edge) is"""
    def __init__(s): s.L=[]
    def add(s,name,group,day,night=None,ax=None,ay=None):
        a=day[...,3]>.06; ys=np.flatnonzero(a.any(1)); xs=np.flatnonzero(a.any(0)); y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1; h,w=day.shape[:2]; ax=w/2 if ax is None else ax; ay=h if ay is None else ay
        s.L.append(dict(n=name,g=group,d=day[y0:y1,x0:x1],k=None if night is None else night[y0:y1,x0:x1],ox=int(round(x0-ax)),oy=int(round(y0-ay)),w=x1-x0,h=y1-y0))
    def pack(s,W=256):
        o=sorted(s.L,key=lambda q:(-q['h'],-q['w'])); sky=[(0,0,W)]                    # a skyline: list of (x, y, width)
        for q in o:
            w,h=q['w']+1,q['h']+1; best=None
            for i in range(len(sky)):
                x=sky[i][0]
                if x+w>W: break
                y=0; j=i; l=w
                while l>0: y=max(y,sky[j][1]); l-=sky[j][2]-(0 if j>i else 0); j+=1
                if best is None or (y+h,x)<best[:2]: best=(y+h,x,y)
            t,x,y=best; q['u'],q['v']=x,y; n=[]
            for a,b,c in sky:
                if a<x: n.append((a,b,min(c,x-a)))
                if a+c>x+w: n.append((max(a,x+w),b,a+c-max(a,x+w)))
            n.append((x,t,w)); n.sort(); sky=[]
            for a,b,c in n:
                if sky and sky[-1][1]==b: sky[-1]=(sky[-1][0],b,sky[-1][2]+c)
                else: sky.append((a,b,c))
        Hh=max(q['v']+q['h'] for q in s.L); I=np.zeros((Hh,W),np.uint8); G=[]; [G.append(q['g']) for q in s.L if q['g'] not in G]; day=[];night=[]
        for g in G:
            Q=[q for q in s.L if q['g']==g]; f=lambda q:np.concatenate([q['d'][...,:3],(q['d'] if q['k'] is None else q['k'])[...,:3]],-1); X=np.concatenate([f(q)[q['d'][...,3]>.3] for q in Q]); P=palette(X,32); P=np.vstack([P,np.zeros((32-len(P),6))]); day.append(P[:,:3]*255); night.append(P[:,3:]*255)
            for q in Q: a=q['d'][...,3]; A=np.clip(np.rint(a*7),0,7).astype(int); A[a>.93]=7; i=near_(P,f(q).reshape(-1,6)).reshape(a.shape); i[A==0]=0; I[q['v']:q['v']+q['h'],q['u']:q['u']+q['w']]=i|A<<5
        s.I,s.day,s.night,s.G=I,day,night,G; return I
    def out(s,O,name,night=False):
        """T_name: height, then the dots; C_name: colours, group after group; P_name: one row for every picture"""
        import lz,struct
        O.bin('T_'+name,lz.pack(struct.pack('<HH',256,s.I.shape[0])+s.I.tobytes())); O.bin('C_'+name,c15(np.concatenate(s.day+(s.night if night else []))).astype('<u2').tobytes(),'u16'); O.d_('NG_'+name,len(s.G))
        O.raw(f'static const Pic P_{name}[{len(s.L)}]={{'+','.join('{%d,%d,%d,%d,%d,%d,%d}'%(q['u'],q['v'],q['w'],q['h'],q['ox'],q['oy'],s.G.index(q['g'])) for q in s.L)+'};      // '+' '.join(f"{i}:{q['n']}" for i,q in enumerate(s.L)))
        print(name,s.I.shape,len(s.L),'pictures',len(s.G),'palettes')
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p: B=p.map(backgrounds,range(7),1)
    import pickle; pickle.dump(B,open(H+'/../build/bg_test.pkl','wb')); R=[]
    for t in range(7): R.append(np.concatenate([np.concatenate([show(B[t],n,x,x*2) for x in(30,200)],1) for n in(0,1)],1))
    Image.fromarray(np.uint8(np.clip(np.concatenate(R)*255,0,255))).save(sys.argv[1])
