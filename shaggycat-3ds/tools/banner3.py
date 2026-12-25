"""What the HOME Menu shows when Shaggy Cat 3DS is picked: a little island with Shaggy, the mouse and the golden logo, solid from every side, and a short tune. banner3.py OUT.bnr [picture.png]"""
import sys,os,subprocess; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import hd,kit,cgfx,cast3,assets,panel3,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from panel3 import FT,G,smooth
from scipy.ndimage import distance_transform_edt as edt
NEW=os.environ.get('GAME')=='new'      # the banner of New Shaggy Cat 3DS: he and the Rat King, with the golden fish between them
C=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)])/255.
AW,AH=512,256                          # the one picture of the whole model
rng=np.random.default_rng(5)
def noise(x,y,s=0): return kit.hash2(np.floor(x),np.floor(y),s)
def soft(x,y,s=0): i,j=np.floor(x),np.floor(y); f,g=x-i,y-j; f,g=f*f*(3-2*f),g*g*(3-2*g); h=lambda a,b:kit.hash2(i+a,j+b,s); return (h(0,0)*(1-f)+h(1,0)*f)*(1-g)+(h(0,1)*(1-f)+h(1,1)*f)*g
# ---- pieces: a net of places with a colour for each point (a picture to read from, or a rule)
def grid(P,col,out=None,rate=1.,flip=False,lit=1.): 
    P=np.asarray(P,float); dv,du=np.gradient(P,axis=0),np.gradient(P,axis=1); n=np.cross(du,dv); n=-n if flip else n
    bad=np.linalg.norm(n,axis=-1)<1e-9; n=kit.norm(np.where(bad[...,None],1e-9,n)); 
    if out is not None: n=np.where((n*out).sum(-1,keepdims=True)<0,-n,n)
    return dict(P=P,N=n,col=col,rate=rate,flip=flip,lit=lit)
def body(fn,sz,anim,frame,size,yaw,pos,eye='open',rate=1.,keep=.34):
    m,pic=assets.one(fn,*sz); pic=np.asarray(pic,float)/255; A=[a for a in m.anims if a[0]==anim][0][1][frame]; R,T=A[:,:3],A[:,3]; o=[]
    TALL=[np.ptp(np.concatenate([q['P'].reshape(-1,3) for q in m.lists['main']])[:,1])]
    for nm,L in m.lists.items():
        if nm!='main' and nm!=eye: continue
        m._normals(L)
        for q in L:
            if keep==5:      # a large body of many pieces: every piece keeps about half of its rows and columns, and what is too small to be seen goes
                z=np.ptp(q['P'].reshape(-1,3),axis=0).max()/TALL[0]; r_,c_=q['P'].shape[:2]
                if z<.055: continue
                f=1 if z>.6 and r_==16 else .37 if r_>40 else .52 if z>.35 else .38 if z>.12 else .30; g=lambda n,lo:np.unique(np.round(np.linspace(0,n-1,max(min(n,lo),int(round(n*f))))).astype(int)); R_,C2=g(r_,2 if r_<4 else 3),g(c_,2 if c_<4 else 3 if c_<6 else 5)
                q={a:((b[R_][:,C2] if b.shape[:2]==(r_,c_) else b[R_] if b.shape[0]==r_ else b) if isinstance(b,np.ndarray) and a!='fn' else b) for a,b in q.items()}
                q['k']=1
            k=q['k'] if 'N0' not in q and np.ptp(q['P'].reshape(-1,3),axis=0).max()<keep else 1; r_,c_=q['P'].shape[:2]; k=2 if k==1 and keep>8 and 'N0' not in q and not q['hard'] and r_%2 and c_%2 and r_>4 and c_>8 else k; q={a:(b[::k,::k] if getattr(b,'ndim',0)>1 and a!='fn' else b[::k] if getattr(b,'ndim',0)==1 else b) for a,b in q.items()}
            p=q['P']; n=q.get('N0',q.get('N')); w=np.asarray(q['w'],float)[:,None,None]; f=lambda b,v,t:np.einsum('ric,rcd->rid',v,R[b])+(T[b][:,None] if t else 0); b0,b1=np.asarray(q['b0']),np.asarray(q['b1'])
            pp=f(b0,p,1)*(1-w)+f(b1,p,1)*w; nn=f(b0,n,0)*(1-w)+f(b1,n,0)*w if n is not None else grid(pp,None,flip=q['flip'])['N']; o.append(dict(P=pp,N=kit.norm(nn),col=(pic,q['TX'],q['TY']),rate=rate,flip=q['flip'],lit=1.))
    a=np.concatenate([q['P'].reshape(-1,3) for q in o]); k=size/(a[:,1].max()-a[:,1].min()); M=kit.rot(0,yaw,0); lo=a[:,1].min()
    for q in o: q['P']=((q['P']-[0,lo,0])*k)@M.T+pos; q['N']=q['N']@M.T
    return o
def tube(a,b,r0,r1,col,nu=14,nv=6,rate=1.,cap=True):
    a,b=np.array(a,float),np.array(b,float); d=kit.norm(b-a); e=kit.norm(np.cross(d,[0,0,1.]) if abs(d[2])<.9 else np.cross(d,[1.,0,0])); g=np.cross(d,e); t=np.linspace(0,2*np.pi,nu+1); v=np.linspace(0,1,nv+1); rr=r0+(r1-r0)*v; c=a+(b-a)*v[:,None]
    if cap: v=np.concatenate([[0,0],v,[1,1]]); rr=np.concatenate([[1e-4,r0*.86],rr,[r1*.86,1e-4]]); h=np.linalg.norm(b-a); c=np.concatenate([[a-d*r0*.16]*2,c,[b+d*r1*.16]*2])
    ring=e*np.cos(t)[:,None]+g*np.sin(t)[:,None]; P=c[:,None]+ring[None]*rr[:,None,None]; return grid(P,col,ring[None],rate)
def ball(c,r,col,nu=12,nv=8,rate=1.):
    r=np.broadcast_to(np.asarray(r,float),3); t=np.linspace(0,2*np.pi,nu+1); p=np.linspace(-np.pi/2,np.pi/2,nv+1); D=np.stack([np.cos(p)[:,None]*np.sin(t),np.repeat(np.sin(p)[:,None],nu+1,1),np.cos(p)[:,None]*np.cos(t)],-1); return grid(np.array(c,float)+D*r,col,D/r,rate)
wood=lambda X,N:(C('a8703a')+(C('6e4220')-C('a8703a'))*smooth(.35,.8,soft(X[...,0]*5+X[...,2]*5,X[...,1]*.7,3))[...,None])*(.86+.28*soft(X[...,0]*14+X[...,2]*9,X[...,1]*1.3,4))[...,None]
# ---- the island: grass above that hangs over earth
def ground(x,z): r=np.hypot(x/12.6,z/4.9); return -5.55-.45*r**3-.05*np.sin(x*.7+1)*np.cos(z*.9)
def island():
    t=np.linspace(0,2*np.pi,49); w=1+.035*np.sin(3*t+1)+.03*np.sin(5*t); rows=[]
    for r in np.linspace(.0,1,6): r=max(r,1e-3); x,z=12.3*r*w*np.sin(t),4.7*r*w*np.cos(t); rows.append(np.stack([x,ground(x,z),z],1))
    top=np.array(rows); edge=top[-1]; side=[edge]
    for k,(s,d) in enumerate(((1.012,.10),(1.012,.30),(.985,.55),(.93,.85),(.80,1.12),(.5,1.27),(.002,1.3))): q=edge*[s,1,s]; q[:,1]=edge[:,1]-d*(1+.12*np.sin(4*t+k)); side.append(q)
    side=np.array(side)
    def gr(X,N):
        a=soft(X[...,0]*1.1,X[...,2]*1.1,1); b=noise(X[...,0]*7,X[...,2]*4,2); c=C('58c438')+(C('86e04a')-C('58c438'))*a[...,None]; c=c*(.93+.14*b)[...,None]
        for x,z,h in FLOWERS: d=np.hypot(X[...,0]-x,X[...,2]-z); c=c*(1-.25*np.clip(1-d/.5,0,1))[...,None]
        return c
    def sd(X,N):
        an=np.arctan2(X[...,0]/12.3,X[...,2]/4.7); e=ground(X[...,0],X[...,2]); drop=-5.93-X[...,1]; hang=.24+.16*np.abs(np.sin(an*17))+.08*np.sin(an*7); g=smooth(.05,-.05,drop-hang)[...,None]; q=soft(an*16,X[...,1]*3,7); earth=C('b87840')*(1-.30*smooth(.45,.7,q))[...,None]*(.75+.25*np.clip((X[...,1]+7.4)/1.3,0,1))[...,None]; sh=smooth(.0,.25,drop-hang)[...,None]; earth=earth*(.62+.38*sh); return earth*(1-g)+C('54b834')*(1.0-.35*np.clip(drop/.6,0,1))[...,None]*g
    n=np.zeros_like(side); n[...,0],n[...,2]=side[...,0]/12,side[...,2]/4.7; n[...,1]=-.2; return [grid(top,gr,np.array([0,1.,0]),.62),grid(side,sd,n,.55)]
FLOWERS=((-11.2,1.2,'ffffff'),(10.6,1.7,'ff80b0'),(6.2,3.3,'ffe050'),(-1.0,3.6,'ff80b0'),(1.4,2.7,'ffffff'))
if NEW: FLOWERS=((-11.2,1.2,'ffffff'),(4.4,3.5,'ff80b0'))
def flower(x,z,h):
    y=ground(np.array(x),np.array(z)); c=np.array([x,y+.85,z]); o=[tube((x,y-.1,z),(x,y+.85,z),.06,.05,lambda X,N:np.broadcast_to(C('3c9a28'),X.shape),5,1,.5,False)]; b=C(h)
    for i in range(5): a=i*2*np.pi/5+.3; o.append(ball(c+[.24*np.cos(a),.24*np.sin(a),.02],(.21,.21,.10),lambda X,N:np.broadcast_to(b,X.shape),6,3,.5))
    o.append(ball(c+[0,0,.07],(.15,.15,.12),lambda X,N:np.broadcast_to(C('ffc020') if h!='ffe050' else C('f08020'),X.shape),6,3,.5)); return o
# ---- the logo: thick golden letters on a thick blue board, to be read from the front; its back is plain
LW,LH=1024,512; SX=(13.8 if NEW else 16.2)/LW                                      # the board is that wide
def letters():
    rows=('NEW SHAGGY','CAT 3DS') if NEW else ('SHAGGY','CAT 3DS'); f=lambda s:ImageFont.truetype(FT,s); M=np.zeros((LH,LW)); I=np.zeros((LH,LW)); pad=52; h=(LH-2*pad-22)/2; y=pad
    for t in rows:
        s=int(h*1.36); w=lambda s:sum(f(s).getlength(c) for c in t)+len(t)*s*.03
        while w(s)>LW-2*pad-36: s-=2
        x=(LW-w(s))/2; ft=f(s); b=ft.getbbox('H'); hh=b[3]-b[1]; yy=y+(h-hh)/2
        for i,c in enumerate(t): im=Image.new('L',(LW,LH),0); dy=5 if i%2 else -5; ImageDraw.Draw(im).text((x,yy-b[1]+dy),c,font=ft,fill=255); m=np.asarray(im,float)/255; M=np.maximum(M,m); v=(np.arange(LH)[:,None]-yy-dy)/hh; I=np.where(m>.02,v,I); x+=ft.getlength(c)+s*.03
        y+=h+22
    return M,I
def board():
    M,I=letters(); d=edt(M>.5)-edt(M<=.5); both=np.pad(np.maximum(d,d[:,::-1])>-78,90); e=edt(both)[90:-90,90:-90]; both=G((e>48)*1.,9); m=both>.5; m[:3]=m[-3:]=0; m[:,:3]=m[:,-3:]=0; b=edt(m)-edt(~m); y,x=np.mgrid[0:LH,0:LW]; t=(y/LH)[...,None]
    c=C('a45cf4')*(1-t)+C('5a24b4')*t if NEW else C('4c86f0')*(1-t)+C('2050b8')*t; c=c*(1+.10*(soft(x/60.,y/60.,3)-.5))[...,None]; put=lambda c,a,k:c*(1-np.clip(a,0,1)[...,None])+k*np.clip(a,0,1)[...,None]
    c=put(c,(14-b)/1.5,C('ffd040')*(1.05-.35*t)); c=put(c,1.6-np.abs(b-14)/1.6,C('8a4a08')); sh=np.roll(np.roll(d,7,0),4,1); c=c*(1-.45*np.clip((sh+16)/14,0,1)*(d<0))[...,None]; c=put(c,d+8.5,C('ffffff')); c=put(c,d+2.0,C('8a4a08'))
    v=np.clip(I,0,1)[...,None]; top,mid,lo,bot=C('fff4a0'),C('ffc818'),C('e88c0c'),C('ffd850'); g=np.where(v<.52,top+(mid-top)*(v/.52)**.8,lo+(bot-lo)*((v-.52)/.48)); c=put(c,d-1,g)
    q=G(np.clip(d,0,16),2.2); gy,gx=np.gradient(q); l=np.clip(-(gx*.5+gy*.85),-1,1); k=(np.clip(d-1,0,1)*smooth(17,8,d))[...,None]; c=c+np.where(l[...,None]>0,1-c,c*-.55)*np.abs(l)[...,None]*k*.85; return np.clip(c,0,1),M>.5,m
def loops(m,eps):
    cs,h=cv2.findContours(np.uint8(m)*255,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); o=[]
    for i,c in enumerate(cs):
        if h[0][i][3]<0 and len(c)>20: k=h[0][i][2]; hs=[]; o.append((cv2.approxPolyDP(c,eps,True)[:,0].astype(float),hs))
        while h[0][i][3]<0 and len(c)>20 and k>=0: hs.append(cv2.approxPolyDP(cs[k],eps,True)[:,0].astype(float)) if len(cs[k])>16 else 0; k=h[0][k][0]
    return o
def area(p): x,y=p.T; return ((x*np.roll(y,-1)-np.roll(x,-1)*y).sum())/2
def ears(p,holes):
    """a flat shape with holes cut into faces"""
    p=p if area(p)>0 else p[::-1]; P=list(map(tuple,p))
    for h in sorted(holes,key=lambda h:-h[:,0].max()):
        h=h if area(h)<0 else h[::-1]; i=int(h[:,0].argmax()); h=list(map(tuple,np.roll(h,-i,0))); a=np.array(h[0]); best=None
        for j in np.argsort([np.hypot(*(np.array(q)-a)) for q in P]):      # the nearest corner that sees the hole
            q=np.array(P[j]); ok=1
            for R in [P]+[list(map(tuple,g)) for g in holes]:
                for u,v in zip(R,R[1:]+R[:1]):
                    u,v=np.array(u),np.array(v)
                    if min(np.abs(u-q).sum(),np.abs(v-q).sum(),np.abs(u-a).sum(),np.abs(v-a).sum())<1e-6: continue
                    s=lambda a,b,c:np.sign((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])); ok&=not (s(a,q,u)*s(a,q,v)<=0 and s(u,v,a)*s(u,v,q)<=0)
                    if not ok: break
                if not ok: break
            if ok: best=j; break
        P=P[:best+1]+h+[h[0]]+P[best:]
    V=np.array(P); ix=list(range(len(P))); T=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(ix)>3:
        n=len(ix); done=0; cand=[]
        for k in range(n):
            a,b,c=(V[ix[(k+e)%n]] for e in(-1,0,1)); A=cr(a,b,c)
            if A<=1e-9: 
                if abs(A)<=1e-9: cand.append((9,k,1))
                continue
            R=V[[i for i in ix if not any((V[i]==q).all() for q in(a,b,c))]]
            if len(R) and ((((b[0]-a[0])*(R[:,1]-a[1])-(b[1]-a[1])*(R[:,0]-a[0]))>=0)&(((c[0]-b[0])*(R[:,1]-b[1])-(c[1]-b[1])*(R[:,0]-b[0]))>=0)&(((a[0]-c[0])*(R[:,1]-c[1])-(a[1]-c[1])*(R[:,0]-c[0]))>=0)).any(): continue
            e=[np.hypot(*(a-b)),np.hypot(*(b-c)),np.hypot(*(c-a))]; cand.append((-A/max(e)**2,k,0))
        assert cand,'cannot cut'
        _,k,flat=min(cand); 
        if not flat: T.append([ix[(k-1)%n],ix[k],ix[(k+1)%n]])
        ix.pop(k)
    T.append(ix); return V,T
def sign(pos,yaw):
    """-> flat faces with the logo's picture, and the walls round them"""
    pic,M,B=board(); R=kit.rot(0,yaw,0); q=lambda p,z:np.stack([(p[:,0]+.5-LW/2)*SX,(LH/2-p[:,1]-.5)*SX,np.full(len(p),z)],1); flats=[]; walls=[]; gold=lambda X,N:C('e8940c')*(.80+.25*np.clip(N[...,1:2]+.3,0,1)); rim=lambda X,N:C('f0b428')*(.85+.2*np.clip(N[...,1:2],-1,1))
    far=edt(B)*(edt(~M)>34)*(edt(B)>30); k=int(np.argmin(np.where(far>0,np.abs(np.mgrid[0:LH,0:LW][0]-LH/2),1e9))); plain_=np.array([[(k%LW+.5)/LW,(k//LW+.5)/LH]])      # one spot of bare board: the colour of its back
    for mask,eps,z0,z1,col in((B,4. if NEW else 2.2,0,.42,rim),(M,2.6 if NEW else 1.6,.42,.86,gold)):
        for p,hs in loops(mask,eps):
            V,T=ears(p,hs)
            for s in((1,-1) if mask is B else(1,)): W=q(V,z1); W=W*[s,1,s]; flats.append((W@R.T+pos,np.stack([(V[:,0]+.5)/LW,(V[:,1]+.5)/LH],1) if s>0 else np.tile(plain_,(len(V),1)),np.array(T)[:,::-1],np.array([0,0,s])@R.T))
            for k,l in enumerate([p]+hs):
                l=l if area(l)>0 else l[::-1]; l=l[::-1] if k else l; l=np.concatenate([l,l[:1]]); s=np.linalg.norm(np.diff(l,axis=0),axis=1); e=np.diff(l,axis=0)/s[:,None]; n2=np.stack([e[:,1],e[:,0]],1); n=n2+np.roll(n2,1,0); n=np.concatenate([n,n[:1]]); n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),.3)
                for side in(1,-1):
                    if side<0: continue
                    zs=(z1,-z1) if mask is B else (z1,z0); P=np.array([q(l,z) for z in zs])*[side,1,side]; nn=np.stack([n[:,0]*side,n[:,1],0*n[:,0]],1); walls.append(grid(P@R.T+pos,col,(nn@R.T)[None],.7)); walls[-1]['N']=np.broadcast_to(kit.norm(nn@R.T),P.shape)
    return pic,flats,walls
def scene():
    parts=island(); [parts.extend(flower(*f)) for f in FLOWERS]
    if NEW:
        at=lambda x,z,up=0:np.array([x,ground(np.array(x),np.array(z))-.05+up,z])
        parts+=body(cast3.cat,(256,256),'run',6,7.9,34,at(-8.7,2.1,.35),rate=1.4,keep=2.)
        parts+=body(cast3.king,(256,256),'walk',8,10.2,-30,at(8.4,.9),rate=1.25,keep=5)
        import scene3; parts+=body(scene3.gold,(256,256),GOLDA,0,2.9,62,at(.2,3.2,1.2),rate=1.2,keep=9)
        CNT.append(('all bodies',parts)); S=np.array([-.5,3.75,-1.7]); yaw=-2; pic,flats,walls=sign(S,yaw); R=kit.rot(0,yaw,0)
        for x in(-4.3,4.3): a=S+R@np.array([x,-1.0,-.0]); b=np.array([a[0],ground(a[0],a[2])-.25,a[2]]); parts.append(tube(b,a.copy(),.33,.30,wood,14,8,.8))
        CNT.append(('walls',walls)); return parts,pic,flats,walls
    parts+=body(cast3.cat,(256,256),'win',20,11.6,20,np.array([-7.6,ground(np.array(-7.6),np.array(1.4))-.05,1.4]),rate=1.5,keep=2.)
    parts+=body(cast3.mouse,(128,128),None or MOUSE,0,3.3,-24,np.array([8.4,ground(np.array(8.4),np.array(2.6))-.03,2.6]),rate=1.4,keep=9)
    CNT.append(('all bodies',parts)); S=np.array([3.9,1.35,-.9]); yaw=-7; pic,flats,walls=sign(S,yaw); R=kit.rot(0,yaw,0)
    for x in(-5.2,5.2):
        a=S+R@np.array([x,-1.0,-.0]); b=np.array([a[0],ground(a[0],a[2])-.25,a[2]]); top=a.copy(); parts.append(tube(b,top,.33,.30,wood,14,8,.8))
    CNT.append(('walls',walls)); return parts,pic,flats,walls
MOUSE='idle'; GOLDA='swim'; CNT=[]
# ---- one picture for everything, with the light painted in
SUN=kit.norm(np.array([-.42,.78,.62]))
def shade(T,P,N,lit=1.):
    n=kit.norm(N); o,s=hd.light(T,P+n*.03,n,64,4.,SUN,12,.06,.03); ao=.34+.66*np.clip(o*1.15,0,1); d=np.clip(n@SUN,0,1)*s; sky=.5+.5*n[:,1]; e=(np.array([.62,.60,.62])+(np.array([.30,.33,.38]))*sky[:,None])*ao[:,None]*.80+np.array([1.,.95,.86])*(d*.56)[:,None]; rim=(1-np.clip(n[:,2],0,1))[:,None]**4*.10*ao[:,None]; return e+rim
def tri(P,flip): a,b,c,d=P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1]; o=((a,b,c),(a,c,d)); return np.concatenate([np.stack(t[::-1] if flip else t,2).reshape(-1,3,3) for t in o])
def lerp(A,r,c):
    i=np.minimum(np.floor(r).astype(int),A.shape[0]-2); j=np.minimum(np.floor(c).astype(int),A.shape[1]-2); f,g=(r-i)[...,None],(c-j)[...,None]; A=A if A.ndim>2 else A[...,None]; return (A[i,j]*(1-g)+A[i,j+1]*g)*(1-f)+(A[i+1,j]*(1-g)+A[i+1,j+1]*g)*f
def read(pic,x,y): x,y=x-.5,y-.5; i,j=np.floor(y).astype(int),np.floor(x).astype(int); f,g=(y-i)[...,None],(x-j)[...,None]; q=lambda a,b:pic[np.clip(i+a,0,pic.shape[0]-1),np.clip(j+b,0,pic.shape[1]-1),:3]; return (q(0,0)*(1-g)+q(0,1)*g)*(1-f)+(q(1,0)*(1-g)+q(1,1)*g)*f
def bake(parts,pic,flats,walls):
    parts=parts+walls
    for q in parts: q['P']=q['P']*.95+[0,.25,0]
    flats=[(W*.95+[0,.25,0],a,b,c) for W,a,b,c in flats]
    for q in parts:      # which way round the faces are
        t=tri(q['P'],0); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); N=q['N']; m=np.concatenate([(N[:-1,:-1]+N[1:,1:]).reshape(-1,3)]*2); q['flip']=(n*m).sum()<0
    allT=np.concatenate([tri(q['P'],q['flip']) for q in parts]+[W[T] for W,_,T,_ in flats]); LWp,LHp=292,146
    def fit(k):
        S=[]
        for i,q in enumerate(parts): P=q['P']; lu=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1).max(); lv=np.linalg.norm(np.diff(P,axis=0),axis=2).sum(0).max(); S.append((max(3,int(round(lv*k*q['rate'])+2)) if P.shape[0]>2 else 3,min(AW,max(4,int(round(lu*k*q['rate'])+2))),i))
        free=[(LWp,0,AW-LWp,LHp),(0,LHp,AW,AH-LHp)]; at={}
        for h,w,i in sorted(S,key=lambda s:(-max(s[0],s[1]),-s[0]*s[1])):      # the fullest hole that takes it
            b=None
            for f in free:
                for a,(ww,hh) in enumerate(((w,h),(h,w))):
                    if ww<=f[2] and hh<=f[3]: sc=min(f[2]-ww,f[3]-hh); b=(sc,f,a,ww,hh) if b is None or sc<b[0] else b
            if b is None: return None
            _,f,a,ww,hh=b; free.remove(f); x,y,W,H_=f; at[i]=(x,y,ww,hh,a); free+=[(x+ww,y,W-ww,hh),(x,y+hh,W,H_-hh)] if W-ww<H_-hh else [(x+ww,y,W-ww,H_),(x,y+hh,ww,H_-hh)]
        return at
    lo,hi=1.,60.
    for _ in range(16): k=(lo+hi)/2; lo,hi=(k,hi) if fit(k) else (lo,k)
    at=fit(lo); print('%.1f dots for one step of length'%lo); im=np.zeros((AH,AW,3)); SS=2; V=[]; F=[]; nv=0
    qpts=[]; todo=[]
    for i,q in enumerate(parts):
        x,y,w,h,a=at[i]; P=q['P']; R,C_=P.shape[:2]; cum=lambda d:np.concatenate([[0],np.cumsum(np.maximum(d,1e-6))]); su=cum(np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0)); sv=cum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1)); su/=su[-1]; sv/=sv[-1]; W_,H_=(h,w) if a else (w,h)
        tu=np.clip(((np.arange(W_*SS)+.5)/SS-1)/(W_-2),0,1); tv=np.clip(((np.arange(H_*SS)+.5)/SS-1)/(H_-2),0,1); cc=np.interp(tu,su,np.arange(C_)); rr=np.interp(tv,sv,np.arange(R)); rr,cc=np.meshgrid(rr,cc,indexing='ij'); X=lerp(P,rr,cc); N=kit.norm(lerp(np.asarray(q['N'],float),rr,cc)+1e-9)
        c=read(q['col'][0],lerp(q['col'][1],rr,cc)[...,0],lerp(q['col'][2],rr,cc)[...,0]) if isinstance(q['col'],tuple) else np.asarray(q['col'](X,N),float); todo.append((c,X,N,x,y,w,h,a,H_,W_))
        uu,vv=np.meshgrid(1+su*(W_-2),1+sv*(H_-2)); uu,vv=(vv,uu) if a else (uu,vv); I=nv+np.arange(R*C_).reshape(R,C_); V.append(np.concatenate([P.reshape(-1,3),((x+uu)/AW).reshape(-1,1),(1-(y+vv)/AH).reshape(-1,1)],1)); nv+=R*C_; F.append(tri(np.repeat(I[...,None],3,2),q['flip'])[:,:,0].astype(int))
    X=np.concatenate([t[1].reshape(-1,3) for t in todo]); N=np.concatenate([t[2].reshape(-1,3) for t in todo]); E=shade(allT,X,N); n=0
    for c,x_,_,x,y,w,h,a,H_,W_ in todo: e=E[n:n+x_.size//3].reshape(x_.shape); n+=x_.size//3; c=np.clip(c*e,0,1).reshape(H_,SS,W_,SS,3).mean((1,3)); im[y:y+h,x:x+w]=c.transpose(1,0,2) if a else c
    l=cv2.resize(pic,(LWp-4,LHp-4),interpolation=cv2.INTER_AREA); im[:LHp,:LWp]=np.pad(l,((2,2),(2,2),(0,0)),mode='edge')*1.0
    for W,uv,T,n_ in flats: V.append(np.concatenate([W,((2+uv[:,:1]*(LWp-4))/AW),1-(2+uv[:,1:]*(LHp-4))/AH],1)); t=T; g=np.cross(W[t[:,1]]-W[t[:,0]],W[t[:,2]]-W[t[:,0]])@n_; t=np.where(g[:,None]<0,t[:,::-1],t); F.append(nv+t); nv+=len(W)
    V=np.concatenate(V); F=np.concatenate(F); g=np.linalg.norm(np.cross(V[F[:,1],:3]-V[F[:,0],:3],V[F[:,2],:3]-V[F[:,0],:3]),axis=1); F=F[g>1e-7]; K=np.round(V*4096).astype(int); _,a,b=np.unique(K,axis=0,return_index=True,return_inverse=True); return V[a],b.ravel()[F],im
def tiles565(im):
    h,w=im.shape[:2]; y,x=np.mgrid[0:h,0:w]; d=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])[y%4,x%4]/16+.03; q=lambda c,n:np.clip(np.floor(c*n+d),0,n).astype(int); v=q(im[...,0],31)<<11|q(im[...,1],63)<<5|q(im[...,2],31)
    i=((y>>3)*(w>>3)+(x>>3)<<6)+((x&1)|(y&1)<<1|(x&2)<<1|(y&2)<<2|(x&4)<<2|(y&4)<<3); o=np.zeros(h*w,'<u2'); o[i.ravel()]=v.ravel(); return o.tobytes()
def tune():
    r=22050; out=subprocess.run(['ffmpeg','-loglevel','error','-i',os.path.join(H,'../new/romfs/title.ogg' if NEW else '../3d/romfs/title.ogg'),'-t','2.85','-af','afade=t=in:d=0.02,afade=t=out:st=2.0:d=0.85,volume=0.9','-ac','2','-ar',str(r),'-f','s16le','-'],stdout=subprocess.PIPE,check=True).stdout; return cgfx.cwav(np.frombuffer(out,'<i2').reshape(-1,2),r)
def look(V,F,im,yaw,w=800,h=480,pitch=0,wire=0):
    """how it should look: 26 wide, 15.6 high, drawn as the console does it (faces seen from behind are left out)"""
    M=kit.rot(pitch,0,0)@kit.rot(0,yaw,0); P=V[:,:3]@M.T; k=w/26.; X=np.stack([w/2+P[:,0]*k*60/(60-P[:,2]),h/2-(P[:,1]+.3)*k*60/(60-P[:,2])],1); o=np.ones((h,w,3))*np.array([.90,.93,.97]); Z=np.full((h,w),-1e9)
    for f in F:
        a,b,c=X[f]; A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if A>=0: continue
        x0,x1=max(0,int(min(a[0],b[0],c[0]))),min(w-1,int(max(a[0],b[0],c[0]))+1); y0,y1=max(0,int(min(a[1],b[1],c[1]))),min(h-1,int(max(a[1],b[1],c[1]))+1)
        if x1<x0 or y1<y0: continue
        y,x=np.mgrid[y0:y1+1,x0:x1+1]; x=x+.5; y=y+.5; u=((c[0]-b[0])*(y-b[1])-(c[1]-b[1])*(x-b[0]))/A; v=((a[0]-c[0])*(y-c[1])-(a[1]-c[1])*(x-c[0]))/A; t=1-u-v; s=(u>=-1e-9)&(v>=-1e-9)&(t>=-1e-9); z=P[f,2]@np.stack([u,v,t]).reshape(3,-1); z=z.reshape(u.shape); s&=z>Z[y0:y1+1,x0:x1+1]
        if not s.any(): continue
        uv=np.tensordot(np.stack([u,v,t],-1),V[f,3:],1)[s]; o[y0:y1+1,x0:x1+1][s]=read(im,uv[:,0]*AW,(1-uv[:,1])*AH); Z[y0:y1+1,x0:x1+1][s]=z[s]
    return o
def _look(a): return look(*a)
if __name__=='__main__':
    V,F,im=bake(*scene()); [print(n,sum(q['P'].shape[0]*q['P'].shape[1] for q in L)) for n,L in CNT]; print(len(V),'corners',len(F),'faces',V[:,:3].min(0),V[:,:3].max(0)); t=cgfx.scene('COMMON','COMMON1','mt_banner','banner',V[:,:3],V[:,3:],F,tiles565(im),AW,AH,3,(0x6754,0x8363)); f=cgfx.lay(t); bad=cgfx.check(f,t); assert not bad,bad[:5]; print(len(f),'of',0x80000,'bytes'); open(sys.argv[1],'wb').write(cgfx.parcel(f,tune())); print(os.path.getsize(sys.argv[1]),'packed')
    if len(sys.argv)>2:
        Image.fromarray(np.uint8(im*255)).save(sys.argv[2].replace('.png','_atlas.png')); import multiprocessing as mp; J=((0,),(35,),(-35,),(180,)); q=mp.get_context('fork').Pool(4,initializer=None); R=q.map(_look,[(V,F,im)+j for j in J]); Image.fromarray(np.uint8(np.clip(np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]),0,1)*255)).save(sys.argv[2])
