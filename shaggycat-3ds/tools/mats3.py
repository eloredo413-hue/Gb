"""Surfaces for the 3DS: 256 x 256 dots for 4 x 4 blocks, painted at twice that. Shapes first (a height for every dot), then colour, then light from the upper left on the shapes: soft and full of small things, never harsh. All of them repeat."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt
import os,sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../shaggycat-ds/tools"))
import soft
N=512; Q=N//64                                                          # Q: dots of the painting to a dot of the DS
def C(h,k=.55): T=soft.TONE; soft.TONE=k; r=soft.C(h); soft.TONE=T; return r
def grid(w=N,h=N): return np.meshgrid(np.arange(w)+.5,np.arange(h)+.5)
def blur(a,s,mode='wrap'): return gaussian_filter(a,(s,s)+(0,)*(a.ndim-2),mode=mode)
def smooth(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(seed,per,w=N,h=N,oct=1,gain=.5):
    """soft clouds that repeat, -1..1; per: how many lumps across 512 dots"""
    o=np.zeros((h,w)); amp=1.; tot=0; X,Y=grid(w,h)
    for k in range(oct):
        px,py=max(1,int(round(per*w/N))),max(1,int(round(per*h/N))); G=np.random.RandomState(seed*31+k).rand(py,px)*2-1; x,y=X/w*px,Y/h*py; i,j=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-i,y-j; u,v=u*u*(3-2*u),v*v*(3-2*v); g=lambda a,b:G[b%py,a%px]
        o+=amp*((g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v); tot+=amp; amp*=gain; per*=2
    return o/tot
def rnd(seed,*k):
    """a number 0..1 for every cell"""
    s=np.asarray(seed,float)*12.9898
    for i,a in enumerate(k): s=s+np.asarray(a,float)*(78.233+37.719*i)
    v=np.sin(s)*43758.5453; return v-np.floor(v)
def cells(seed,n,w=N,h=N,jit=.8,sx=1.,sy=1.):
    """stones in no order: nearest and second nearest middle, and which one; n across"""
    X,Y=grid(w,h); nx,ny=n if isinstance(n,tuple) else (n,int(round(n*h/w))); r=np.random.RandomState(seed); jx,jy=(r.rand(ny,nx)-.5)*jit,(r.rand(ny,nx)-.5)*jit; cx,cy=X/w*nx,Y/h*ny; i,j=np.floor(cx).astype(int),np.floor(cy).astype(int); d1=np.full(X.shape,1e9); d2=d1.copy(); I=np.zeros(X.shape,int)
    for a in range(-2,3):
        for b in range(-2,3):
            p,q=(i+a)%nx,(j+b)%ny; d=np.hypot((i+a+.5+jx[q,p]-cx)*sx,(j+b+.5+jy[q,p]-cy)*sy); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); I=np.where(m,q*nx+p,I); d1=np.where(m,d,d1)
    return d1,d2,I
def bricks(bw,bh,off,seed=0,r=6,gap=3,w=N,h=N,wob=1.2,cut=0):
    """rows of blocks with round corners -> how far inside (dots), which one, place within it 0..1. cut: some blocks are two"""
    X,Y=grid(w,h); X=X+noise(seed+5,16,w,h)*wob; Y=Y+noise(seed+6,16,w,h)*wob; j=np.floor(Y/bh); o=(j%2)*off; i=np.floor((X-o)/bw); u,v=(X-o)-i*bw,Y-j*bh; bwid=np.full(X.shape,float(bw)); I=(i%(w//bw))+(j%(h//bh))*64
    if cut: c=rnd(seed+3,I)<cut; k=np.where(rnd(seed+4,I)<.5,.42,.58)*bw; a=c&(u<k); b=c&~a; bwid=np.where(a,k,np.where(b,bw-k,bwid)); u=np.where(b,u-k,u); I=I+np.where(b,7000,0)
    x,y=np.abs(u-bwid/2)-(bwid/2-gap/2-r),np.abs(v-bh/2)-(bh/2-gap/2-r); d=r-np.hypot(np.maximum(x,0),np.maximum(y,0))-np.minimum(np.maximum(x,y),0); return d,I,u/bwid,v/bh
def lit(col,H,k=1.,ao=6,aok=.55,spec=0,warm=(1.03,1.0,.95),cool=(.86,.88,1.04),mode='wrap',lim=.42):
    """light on a height field: H in dots. darker and cooler where it lies deep or looks away, lighter and warmer on edges that look up"""
    gy,gx=np.gradient(H); gy[0]=gy[1] if mode!='wrap' else (H[1]-H[-1])/2; gy[-1]=gy[-2] if mode!='wrap' else (H[0]-H[-2])/2; gx[:,0]=(H[:,1]-H[:,-1])/2; gx[:,-1]=(H[:,0]-H[:,-2])/2
    s=-(-gx*.55-gy*.84); s=np.tanh((gx*.50+gy*.80)*k*1.3)*lim; oc=np.clip((blur(H,ao,mode if mode!='wrap' else 'wrap')-H)/ao,0,1.2)*aok; s=s[...,None]; c=np.asarray(col,float); up=np.clip(s,0,1); dn=np.clip(-s,0,1); c=c+(255-c)*up*np.asarray(warm)*.62; c=c*(1-dn*.85*(2-np.asarray(cool))); c=c*(1-oc[...,None]*(1.75-np.asarray(cool)*.75))
    if spec: c=c+255*spec*np.clip(np.tanh((gx*.5+gy*.8)*k*1.3)-.72,0,1)[...,None]*2.2
    return np.clip(c,0,255)
def mix(a,b,t): t=np.asarray(t,float); t=t[...,None] if t.ndim==2 else t; return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def tone(c,t):
    """a little darker (t<0) or lighter"""
    t=np.asarray(t,float); t=t[...,None] if t.ndim==2 else t; c=np.asarray(c,float); return np.clip(np.where(t<0,c*(1+t),c+(255-c)*t),0,255)
def full(c,w=N,h=N): return np.broadcast_to(np.asarray(c,float),(h,w,3)).copy()
def half(c): h,w=c.shape[:2]; return np.clip(c,0,255).reshape(h//2,2,w//2,2,3).mean((1,3))
class Draw:
    """drawing with places that wrap round"""
    def __init__(s,c,wrapy=True): s.im=Image.fromarray(np.uint8(np.clip(c,0,255))); s.d=ImageDraw.Draw(s.im); s.w,s.h=s.im.size; s.wy=wrapy
    def poly(s,P,col):
        P=np.asarray(P,float); col=tuple(int(max(0,min(255,v))) for v in col); lo,hi=P.min(0),P.max(0)
        for a in(-s.w,0,s.w):
            if hi[0]+a<0 or lo[0]+a>s.w: continue
            for b in((-s.h,0,s.h) if s.wy else (0,)):
                if hi[1]+b<0 or lo[1]+b>s.h: continue
                s.d.polygon([(x+a,y+b) for x,y in P],col)
    def oval(s,x,y,a,b,col,rot=0,n=18): t=np.linspace(0,2*np.pi,n,endpoint=False); u,v=np.cos(t)*a,np.sin(t)*b; c,q=np.cos(rot),np.sin(rot); s.poly(np.stack([x+u*c-v*q,y+u*q+v*c],1),col)
    def blade(s,x,y,l,w,rot,bend,col,tip=None):
        t=np.linspace(0,1,6); a=rot+bend*t; px=x+np.cumsum(np.r_[0,np.sin(a[1:])*l/5]); py=y-np.cumsum(np.r_[0,np.cos(a[1:])*l/5]); wd=w*(1-t)**.7*np.where(t<.1,.8,1); L=np.stack([px-wd*np.cos(a),py-wd*np.sin(a)],1); R=np.stack([px+wd*np.cos(a),py+wd*np.sin(a)],1)[::-1]; s.poly(np.r_[L,R],col)
        if tip is not None: s.poly(np.r_[L[2:],np.stack([px,py],1)[::-1][:4]],tip)
    def out(s): return np.asarray(s.im,float)
def strokes(D,r,n,col,l,w,spread=.5,vary=.12,flow=0.,top=None,deep=None):
    """many blades, far ones dark, near ones light"""
    col=np.asarray(col,float)
    for i in range(n): t=i/n; c=tone(col,(-.34*(1-t)+.16*t)+(r.rand()-.5)*vary*2); c=c*(1-.0)+np.array([14,6,-10])*(r.rand()-.4); D.blade(r.rand()*D.w,r.rand()*D.h,l*(.6+.7*r.rand()),w*(.7+.6*r.rand()),flow+r.randn()*spread,r.randn()*.7,c,tone(c,.16) if t>.45 else None)
# ------------------------------------------------------------------ each surface
def grass(c='58c23c',seed=1,n=5200,l=30): r=np.random.RandomState(seed); D=Draw(full(tone(C(c),-.36))); strokes(D,r,n,C(c),l,3.1,.75,.09); o=D.out(); return tone(o,noise(seed,3,oct=2)*.07)
def lawn(seed=6):
    """grass as seen from above: soft patches, tufts, a few tiny flowers"""
    r=np.random.RandomState(seed); o=grass('5cc440',seed,6800,24); o=mix(o,blur(o,2.2),.35); D=Draw(o)
    for i in range(16):
        x,y=r.rand(2)*N; k=5+r.rand()*2.5; c=C(['ffffff','fff4a0','ffd0e4'][i%3],.2)
        for j in range(5): a=j*1.257+i; D.oval(x+np.sin(a)*k,y+np.cos(a)*k,k*.74,k*.62,tone(c,-.12)); D.oval(x+np.sin(a)*k-1,y+np.cos(a)*k-1.2,k*.62,k*.5,c)
        D.oval(x,y,k*.55,k*.55,(240,176,40)); D.oval(x-.6,y-.8,k*.34,k*.34,(255,220,96))
    return D.out()
def sprinkle(seed,n,a,b,col,H=None,flat=.7,var=.1):
    """little stones: heights and colours"""
    r=np.random.RandomState(seed); X,Y=grid(); h=np.zeros((N,N)); c=np.zeros((N,N,3)); m=np.zeros((N,N))
    for i in range(n):
        x,y=r.rand(2)*N; q=a+(b-a)*r.rand()**2; dx,dy=(X-x+N/2)%N-N/2,(Y-y+N/2)%N-N/2; t=r.rand()*3.1; u,v=dx*np.cos(t)+dy*np.sin(t),(-dx*np.sin(t)+dy*np.cos(t))/flat; d=1-np.hypot(u,v)/q; k=d>0; h[k]=np.maximum(h[k],np.sqrt(np.clip(d[k]*(2-d[k]),0,1))*q*.55); c[k]=tone(col[r.randint(len(col))],(r.rand()-.5)*var*2); m[k]=1
    return h,c,blur(m,.8)
def path():
    b=C('e8c484',.4); f=noise(3,24,oct=4); H=f*3.2+noise(9,5,oct=2)*5; c=tone(full(b),noise(4,6,oct=3)*.16); h,q,m=sprinkle(5,120,4,13,[C('d8b88c',.3),C('c8a888',.3),C('e8d4b0',.3),C('b89c84',.3)]); return lit(mix(c,q,m),H+h,.55,5,.5)
def sand():
    X,Y=grid(); w=np.sin((Y+noise(7,4,oct=2)*46+np.sin(X/N*2*np.pi*2)*10)/N*2*np.pi*13); H=w*2.4+noise(2,60,oct=2)*1.6; c=tone(full(C('f4d898',.4)),noise(4,5,oct=2)*.10+rnd(1,X//2,Y//2)*.05-.02); h,q,m=sprinkle(8,16,4,9,[C('fff4e0',.2),C('f0c8b0',.3),C('d8c0a8',.3)]); return lit(mix(c,q,m),H+h,.45,5,.35)
def snow():
    """drifts with ripples from the wind, blue in the hollows; not quite white, so that the sun has room to light it up"""
    X,Y=grid(); q=noise(3,4,oct=3); w=np.sin((Y+noise(7,3,oct=2)*60+np.sin(X/N*2*np.pi)*18)/N*2*np.pi*9); H=q*22+w*1.5*smooth(-.35,.45,noise(12,3,oct=2))+noise(8,30,oct=2)*1.6; c=mix(full((158,174,206)),full((208,210,214)),smooth(-.55,.45,q+.10*w)); o=lit(c,H,.62,12,.34,cool=(.80,.90,1.10)); s=rnd(4,X//3,Y//3)>.9970; return np.clip(o+blur(s.astype(float),1.)[...,None]*190,0,255)
def ice():
    d1,d2,I=cells(4,4,jit=1.0); e=(d2-d1)*N/8; cr=smooth(2.6,.6,e); X,Y=grid(); s=np.sin((X*1.0+Y*.62+noise(3,4,oct=2)*40)/N*2*np.pi*3); c=mix(C('58a4dc',.3),C('98d0ee',.2),smooth(-.8,.9,noise(6,4,oct=3)+.3*s)); c=tone(c,(rnd(2,I)-.5)*.18); c=mix(c,(214,230,240),cr*.75); c=mix(c,(226,240,248),smooth(.80,.97,s)*.38); return lit(c,-cr*3+noise(5,6)*4,.5,5,.25,spec=.08,cool=(.78,.9,1.1))
def stones(seed,bw,bh,off,c,gap,r=7,H0=9,var=.10,cut=0,mort=None,rough=1.,round_=14,hue=8):
    d,I,u,v=bricks(bw,bh,off,seed,r,4,cut=cut); c=np.asarray(c,float); H=H0*smooth(0,round_,d)+rough*(noise(seed+1,20,oct=4)*3.2)*smooth(2,9,d)+(rnd(seed,I)-.5)*3; k=rnd(seed+2,I); col=tone(full(c),(k-.5)*2*var+noise(seed+3,14,oct=3)*.10); col=col+(rnd(seed+7,I)-.5)[...,None]*np.array([hue,0,-hue])*1.6; m=smooth(.6,-1.2,d); col=mix(col,full(gap)*(1+.18*noise(seed+8,60,oct=2))[...,None],m); return lit(col,H,.62,6,.5)
def cobble(seed=5,c='dcc4a4',gap='8c7864',n=7,rough=1.):
    d1,d2,I=cells(seed,n,jit=.62); e=(d2-d1)*N/n*.5; H=13*smooth(0,15,e-2)+noise(seed+1,22,oct=4)*3*rough*smooth(3,10,e); col=tone(full(C(c,.35)),(rnd(seed,I)-.5)*.26+noise(seed+3,12,oct=3)*.10); col=col+(rnd(seed+7,I)-.5)[...,None]*np.array([22,4,-20]); return lit(mix(col,full(C(gap,.3)),smooth(3.2,1.2,e)),H,.55,7,.55)
def moss(o,seed,amt,c='6cb84c',top=None):
    r=np.random.RandomState(seed); m=smooth(.18,.45,noise(seed,5,oct=4,gain=.6)+amt); g=grass(c,seed+2,3400,17); return mix(o,g,m)
def planks(seed,nb,c,axis=0,gap='6c4428',var=.12,ends=True,k=.35,knots=5,w=N,h=N):
    """boards with grain and knots; axis 0: they lie along x"""
    X,Y=grid(w,h); X,Y=(X,Y) if axis==0 else (Y,X); L,B=(w,h) if axis==0 else (h,w); bh=B/nb; j=np.floor(Y/bh); v=Y-j*bh; r=np.random.RandomState(seed); cut=np.array([r.rand() for _ in range(nb)])*L; q=(X-cut[j.astype(int)%nb])%L; half_=np.array([.35+.3*r.rand() for _ in range(nb)])[j.astype(int)%nb]*L; part=q<half_; u=np.minimum(np.where(part,q,q-half_),np.where(part,half_-q,L-q)) if ends else np.full(X.shape,99.)
    d=np.minimum(np.minimum(v,bh-v),u); I=j%nb*2+(part if ends else 0); wv=np.zeros(X.shape); per=lambda f:np.sin(X/L*2*np.pi*f+I*2.3)
    wv=per(1)*3+per(2)*1.6+per(3)*.9; kn=np.zeros(X.shape); kd=np.zeros(X.shape)
    for i in range(knots): kx,kj=r.rand()*L,r.randint(nb); ky=(kj+.3+.4*r.rand())*bh; dx=((X-kx+L/2)%L-L/2)/2.4; dy=Y-ky; z=np.hypot(dx,dy); s=z<bh; z=np.where((j==kj),z,1e3); wv+=np.sign(dy)*9*np.exp(-(z/9)**2); kn=np.maximum(kn,smooth(6.5,4.5,z)); kd=np.maximum(kd,smooth(9,6,z))
    g=v+wv; gr=.5*np.sin(g*.82+rnd(seed,I)*9)+.3*np.sin(g*1.9+rnd(seed+1,I)*9)+.4*(noise(seed+4,10,w,h,3) if axis==0 else noise(seed+4,10,h,w,3).T if 0 else noise(seed+4,10,w,h,3)); fine=rnd(seed+2,np.floor(g*1.4),np.floor((X+rnd(seed+5,np.floor(g*1.4))*90)/38))-.5
    c=np.asarray(c,float); col=tone(full(c,w,h),(rnd(seed+3,I)-.5)*2*var+gr*.09+fine*.10); col=mix(col,c*.55,kd*.35); col=mix(col,c*.42,kn*.8); H=6*smooth(0,6,d)+gr*.7+fine*.5-kn*2; col=mix(col,full(C(gap,.3),w,h),smooth(2.0,.6,d))
    if ends: n=smooth(3.4,2.2,np.hypot(u-11,np.minimum(np.abs(v-bh*.24),np.abs(v-bh*.76)))); col=mix(col,(120,112,124),n*.9); H=H+n*2.2
    return lit(col,H,.62,5,.42)
def plaster(c='f8ecd8',seed=11): H=noise(seed,8,oct=5,gain=.62)*7; return lit(tone(full(C(c,.3)),noise(seed+1,4,oct=3)*.05),H,.30,7,.18)
def roof(c,seed,bw=64,bh=64):
    """round tiles that lie over each other"""
    X,Y=grid(); D=np.zeros((N,N)); H=np.full((N,N),-99.); I=np.zeros((N,N))
    for row in range(-1,N//bh+2):
        off=(row%2)*bw/2; x=(X-off)%bw-bw/2; i=np.floor((X-off)/bw)%(N//bw); y=Y-row*bh; e=bh*1.12-(np.abs(x)/(bw/2))**2.6*bh*.30; ins=(y<e)&(y>-bh*.2); t=np.clip(y/(bh*1.12),0,1); z=5+9*t+7*np.sqrt(np.clip(1-(x/(bw/2))**2,0,1)); z=z-8*smooth(5,0,e-y)-3*smooth(3,0,bw/2-np.abs(x)); H=np.where(ins,z-0*row,H); I=np.where(ins,i+(row%(N//bh))*31,I)
    c=C(c,.45); col=tone(full(c),(rnd(seed,I)-.5)*.24+noise(seed,16,oct=4)*.10); col=col+(rnd(seed+4,I)-.5)[...,None]*np.array([26,6,-14]); return lit(col,H+noise(seed+2,30,oct=3)*1.6,.38,8,.62)
def cloth(c,seed=0,quilt=1):
    """thick upholstery with seams and a weave"""
    X,Y=grid(); p=128; a,b=((X+Y)%p-p/2),((X-Y)%p-p/2); d=np.minimum(p/2-np.abs(a),p/2-np.abs(b)); H=20*smooth(0,46,d)*quilt; wv=(np.sin(X*np.pi/2)*np.sin(Y*np.pi/2)); i,j=np.floor((X+Y)/p),np.floor((X-Y)/p); bt=np.minimum(np.hypot(np.minimum((X+Y)%p,p-(X+Y)%p),np.minimum((X-Y)%p,p-(X-Y)%p)),99); H=H-0*bt; c=C(c,.5); col=tone(full(c),noise(seed,20,oct=3)*.05+wv*.05); n=smooth(11,8,bt); H=H+n*9*np.sqrt(np.clip(1-(bt/11)**2,0,1)); col=mix(col,tone(c,-.16),n*.8); return lit(col,H,.42,9,.40)
def curtain(): X,Y=grid(); w=np.sin(X/N*2*np.pi*4)+.35*np.sin(X/N*2*np.pi*9+1.3); H=w*13; c=tone(full(C('f07870',.5)),w*.09); b=np.sin(X*np.pi/3)*np.sin(Y*np.pi/3)*.03; dots=smooth(9,7,np.hypot((X%64)-32,((Y+(X//64%2)*32)%64)-32)); c=mix(tone(c,b),(255,226,170),dots*.55); return lit(c,H,.40,12,.35)
def paper():
    X,Y=grid(); c=mix(full(C('fff0d4',.3)),full(C('fbdcb8',.35)),smooth(-.05,.05,np.sin(X/N*2*np.pi*4))); D=Draw(tone(c,noise(3,30,oct=3)*.02))
    for x,y in((64,64),(192,192),(320,64),(448,192),(64,320),(192,448),(320,320),(448,448)):
        L=C('8cc890',.4); D.blade(x,y+44,40,3,0,.25,tone(L,-.1)); D.oval(x-15,y+26,13,6.5,L,.6); D.oval(x+15,y+20,13,6.5,tone(L,.12),-.6)
        for j in range(5): a=j*1.2566; D.oval(x+np.sin(a)*13,y-np.cos(a)*13,10.5,9.5,C('f09c90',.45)); 
        for j in range(5): a=j*1.2566; D.oval(x+np.sin(a)*13-1.5,y-np.cos(a)*13-2,8,7,C('ffb8a8',.4))
        D.oval(x,y,7,7,C('fcd070',.5)); D.oval(x-1.5,y-2,4,4,C('fff0b0',.4))
    return D.out()
def rects(R,w=N,h=N,r=8):
    """inside distances of round rectangles, in DS dots"""
    X,Y=grid(w,h); o=[]
    for a,b,c,d in R: a,b,c,d=a*Q,b*Q,c*Q,d*Q; x,y=np.abs(X-(a+c)/2)-((c-a)/2-r),np.abs(Y-(b+d)/2)-((d-b)/2-r); o.append(r-np.hypot(np.maximum(x,0),np.maximum(y,0))-np.minimum(np.maximum(x,y),0))
    return o
def panel():
    c=C('f4d8b4',.35); base=planks(21,1,c,1,ends=False,knots=0,var=.02); X,Y=grid(); H=np.zeros((N,N)); col=full(c)
    for d in rects([(3,9,29,56),(35,9,61,56)]): H+=-7*smooth(0,7,d)+9*smooth(16,30,d); col=mix(col,C('fae4c8',.3),smooth(16,30,d))
    t=smooth(4*Q+4,4*Q,Y); H+=10*t+6*smooth(1.2*Q,.6*Q,Y); b=smooth(58.5*Q,59*Q,Y); H+=8*b; col=mix(col,C('fff4e4',.2),t); col=mix(col,C('e0b080',.4),b); g=(base.mean(-1,keepdims=True)-base.mean())*.55; return lit(col+g,H,.42,8,.45,mode='nearest')
def window(wallc,sky,glow=False,wood='ffffff',night=None):
    """a window in a wall: a frame that stands out, glass with clouds or lamplight behind curtains, a sill with its shadow"""
    base=plaster(wallc,13) if isinstance(wallc,str) else wallc; X,Y=grid(); o,i,s=rects([(14,9,50,55),(18.2,13.2,45.8,51),(10.5,53,53.5,58.4)],r=14); d=np.maximum(np.hypot(0,0),0); sh=rects([(13,11,54,63)],r=20)[0]; base=base*(1-.30*smooth(-10,16,sh))[...,None]
    y=(Y/Q-13)/38; g=mix(C(sky[0],.4),C(sky[1],.3),np.clip(y,0,1))
    if not glow: cl=noise(17,5,oct=3)-.9*np.abs(y-.62)*2; g=mix(g,(255,255,255),smooth(-.35,.1,cl)*.8)
    else: g=mix(g,(255,250,214),np.exp(-(((X/Q-32)/13)**2+((Y/Q-36)/13)**2))*.75)
    for a,b in((18,25),(46,39)):                                         # curtains behind the glass
        e=np.abs(X/Q-a); m=smooth(7.5*(1-.45*smooth(18,40,Y/Q)*0+0)-2.2*np.sin(np.clip((Y/Q-13)/38,0,1)*3.1),0,e-1)*(e<9); f=np.sin(X/Q*2.4); g=mix(g,tone(C('ffd8d0' if not glow else 'f8a860',.35),f*.09-.04),(e<7.4-3.*np.sin(np.clip((Y/Q-13)/38,0,1)*np.pi))*.92)
    st=(X/Q+Y/Q)%64; g=mix(g,(255,255,255),((st>20)&(st<27)|(st>30)&(st<32.5))*.22); g=g*(1-.34*smooth(9,0,i))[...,None]
    bars=np.maximum(smooth(1.55*Q,1.2*Q,np.abs(X-32*Q)),smooth(1.5*Q,1.15*Q,np.abs(Y-31*Q)))*(i>0); fr=(smooth(-.8,.8,o)*(1-smooth(-.8,.8,i))); fr=np.maximum(fr,bars); H=np.where(i>0,-6.,0)+fr*13*smooth(-1,6,np.maximum(np.minimum(o,-i),bars*7)); c=mix(base,g,smooth(-.8,.8,i)); wd=C(wood,.2); c=mix(c,wd,fr); ss=smooth(-.8,.8,s); c=mix(c,wd,ss); H=H*(1-ss)+ss*(11+4*smooth(0,6,s)); H=H+noise(13,8,oct=5,gain=.62)*0; c=lit(c,H,.40,7,.36,mode='nearest')
    if night is None: return c
    p=(smooth(-.8,.8,i)*(1-fr)); f=np.array([int(night[k:k+2],16) for k in(0,2,4)])/255.; warm=np.exp(-np.maximum(0,-i)/26.)*(1-p); return c*mix(full((255,)*3)*0+f,full((255,)*3)/255.,p)+np.asarray(c)*warm[...,None]*np.array([.42,.27,.10])*.6      # by night: the wall as dark as everything, the panes bright, and a little of their light on the frame and round it
def door():
    base=plaster('f8ecd8',13); X,Y=grid(); o,i=rects([(12,5,52,80),(16,9,48,80)],r=30); sh=rects([(11,7,56,84)],r=34)[0]; base=base*(1-.28*smooth(-10,16,sh))[...,None]; w=planks(31,6,C('5c98dc',.55),1,'28487c',.06,False,knots=0); fr=smooth(-.8,.8,o)*(1-smooth(-.8,.8,i)); c=mix(base,w,smooth(-.8,.8,i)); c=mix(c,(252,248,242),fr); H=fr*12*smooth(-1,7,np.minimum(o,-i))
    g,p=rects([(21,16,43,34),(24,44,40,60)],r=22); gm=smooth(-.8,.8,g); gc=mix(C('a8e0ff',.3),(255,255,255),np.clip((Y/Q-16)/22,0,1)*.7); gc=mix(gc,(255,255,255),(((X+Y)/Q%64)<7)*.4); c=mix(c,gc,gm); rim=smooth(-10,-8,g)*(1-gm); c=mix(c,(252,248,242),rim); H=H+rim*8; bars=np.maximum(np.abs(X-32*Q)<5,np.abs(Y-25*Q)<5)*gm; c=mix(c,(252,248,242),bars); H=H+bars*6; pm=smooth(-.8,.8,p); H=H-6*smooth(-2,3,p)+9*smooth(10,22,p); k=np.hypot(X-44.5*Q,Y-41*Q); c=mix(c,(248,196,72),smooth(15,13.5,k)); H=np.where(k<15,H+10*np.sqrt(np.clip(1-(k/15)**2,0,1)),H); return lit(c,H,.42,7,.36,mode='nearest')
def tiles():
    """a kitchen floor: cream and soft blue"""
    X,Y=grid(); k=((X//128+Y//128)%2)[...,None]; a,b,I=cells(3,3); c=mix(full(C('fff2dc',.25)),full(C('8cc4e0',.3)),k); c=tone(c,noise(5,9,oct=4)*.05); d=np.minimum(np.minimum(X%128,128-X%128),np.minimum(Y%128,128-Y%128)); c=mix(c,C('c8b8a0',.2),smooth(4.5,2.5,d)); return lit(c,7*smooth(2,9,d),.45,6,.3,spec=.12)
def walltiles():
    X,Y=grid(); c=full(C('f4fbff',.15)); c=tone(c,(rnd(4,(X//64).astype(int)+16*(Y//64).astype(int))-.5)*.05); m=(Y>=192)&(Y<256); c=mix(c,C('7cc4e4',.3),m*1.); d=np.minimum(np.minimum(X%64,64-X%64),np.minimum(Y%64,64-Y%64)); c=mix(c,C('c4ccd4',.1),smooth(3,1.6,d)); return lit(c,6*smooth(1,8,d),.45,5,.3,spec=.15)
def books(seed=3):
    r=np.random.RandomState(seed); w=planks(5,4,C('b07848',.4),0,ends=False,knots=1); c=w*.42; X,Y=grid(); H=np.full((N,N),-10.)
    for sh in(0,1):
        yb=(sh*32+29.6)*Q; x=1.2*Q; k=0
        while x<62.4*Q:
            bw=min((2.6+r.rand()*3.2)*Q,62.8*Q-x); h=(19+r.rand()*7.6)*Q; tl=0; col=C(['d84c48','3c78c8','3c9c5c','e8b440','8c58b4','e07c3c','2ca0a0','c03c6c','f0e4cc'][r.randint(9)],.35); m=(X>=x)&(X<x+bw-1.5)&(Y>yb-h)&(Y<yb); t=np.clip((X-x)/bw,0,1); z=9*np.sqrt(np.clip(1-(2*t-1)**2,0,1)); q=(yb-Y)/h; cc=tone(full(col),noise(7,40,oct=3)*.05); gold=tone(C('f8d878',.4),0); band=((np.abs(q-.86)<.018)|(np.abs(q-.80)<.010)|(np.abs(q-.14)<.02)); cc=mix(cc,gold,band*.85)
            if k%3: lab=(q>.44)&(q<.68)&(np.abs(t-.5)<.30); cc=mix(cc,mix(gold,(255,250,232),.7),lab*.9); cc=mix(cc,col*.5,(lab&(np.abs(q-.60)<.012)&(np.abs(t-.5)<.2))|(lab&(np.abs(q-.53)<.012)&(np.abs(t-.5)<.15)))
            c[m]=cc[m]; H[m]=z[m]+2; x+=bw; k+=1
        s=(Y>yb)&(Y<yb+3.4*Q); c[s]=tone(w,.06)[s]; H[s]=10
    s=Y<1*Q; c[s]=tone(w,.06)[s]; H[s]=10; return lit(c,H,.40,10,.62)
def leaves(seed,c,n=900,s=15,flowers=0,fc=('ffb8d8',),base=None):
    """a wall of leaves, each with a rib"""
    r=np.random.RandomState(seed); c=C(c,.5); D=Draw(full(tone(c,-.42)) if base is None else base)
    for i in range(n):
        t=i/n; q=tone(c,-.34*(1-t)**1.3+.16*t+(r.rand()-.5)*.12); q=q+np.array([16,8,-8])*(r.rand()-.45); x,y=r.rand(2)*N; a=r.randn()*.8+1.57; l=s*(.8+.5*r.rand()); ca,sa=np.cos(a),np.sin(a); T=np.linspace(0,1,9); wd=np.sin(T*np.pi)**.8*l*.42*(1.15-.4*T); X=(T-.35)*l*1.5; up=np.stack([x+X*ca-wd*sa,y+X*sa+wd*ca],1); dn=np.stack([x+X*ca+wd*sa,y+X*sa-wd*ca],1); md=np.stack([x+X*ca,y+X*sa],1); D.poly(np.r_[up,dn[::-1]],tone(q,-.08)); D.poly(np.r_[md,(up if sa*0+ca*0+ (sa>0) else dn)[::-1]],tone(q,.12)); D.poly(np.r_[md,md[::-1]+[.9,.9]],tone(q,-.22))
    for i in range(flowers):
        x,y=r.rand(2)*N; k=8+r.rand()*4; f=C(fc[i%len(fc)],.35)
        for j in range(5): a=j*1.257+i; D.oval(x+np.sin(a)*k,y+np.cos(a)*k,k*.78,k*.66,tone(f,-.16))
        for j in range(5): a=j*1.257+i; D.oval(x+np.sin(a)*k-1,y+np.cos(a)*k-1.6,k*.62,k*.5,f)
        D.oval(x,y,k*.5,k*.5,(250,208,80))
    return D.out()
def trellis():
    X,Y=grid(); c=full(C('6c4c34',.3)); b=leaves(8,'3c8c44',500,15); c=mix(c*.5,b*.55,.75); H=np.zeros((N,N))-8
    for ax in(0,1):
        U,V=(X,Y) if ax==0 else (Y,X); d=6.2*Q/2-np.abs((U%128)-64); w=planks(41+ax,8,C('e0aC70',.4),1-ax,ends=False,knots=3); m=smooth(-.8,.8,d); c=mix(c,w,m); H=np.where(d>0,(3 if ax else 0)+9*smooth(0,7,d),H)
    n=(np.hypot(X%128-64,Y%128-64)<6); c=mix(c,(96,88,100),n*1.); o=lit(c,H,.5,8,.6); r=np.random.RandomState(4); D=Draw(o); g=C('54b048',.5)
    for i in range(230):
        k=i%2; y=r.rand()*N; x=(64,320)[k]+np.sin(y/N*2*np.pi*2+k)*26+r.randn()*30; q=tone(g,(i/230-.6)*.5+(r.rand()-.5)*.14); a=r.rand()*6.3; l=12+r.rand()*8; D.oval(x+2,y+3,l*.9,l*.6,tone(g,-.6),a); D.oval(x,y,l*.9,l*.58,q,a); D.oval(x-1.5,y-2,l*.6,l*.3,tone(q,.16),a)
    for i in range(9): x,y=(64,320)[i%2]+r.randn()*30,r.rand()*N; [D.oval(x+np.sin(j*1.257)*8,y+np.cos(j*1.257)*8,6.6,5.6,C('ffb0d0',.4)) for j in range(5)]; D.oval(x,y,4.6,4.6,(250,208,80))
    return D.out()
def bark():
    X,Y=grid(); g=X+noise(4,6,oct=3)*26+np.sin(Y/N*2*np.pi)*6; f=np.sin(g/N*2*np.pi*13)*.6+np.sin(g/N*2*np.pi*29+noise(5,8,oct=2)*3)*.4+noise(6,20,oct=3)*.7; H=f*7; c=tone(full(C('a86c44',.4)),f*.16); return lit(c,H,.45,6,.55)
def toy():
    X,Y=grid(); c=full(C('f4b098',.35)); H=np.zeros((N,N)); K=['ec6058','4c9ce8','f4c040','5cc070']
    for i,d in enumerate(rects([(1,1,31,31),(33,1,63,31),(1,33,31,63),(33,33,63,63)],r=36)):
        a,b=(i%2)*256+128,(i//2)*256+128; p=C(K[i],.35); m=smooth(-.8,.8,d); c=mix(c,tone(full(p),noise(9,30,oct=3)*.03),m); H+=10*smooth(0,20,d); s=np.zeros((N,N)); S=lambda x,y,u,v:np.hypot((X-a-x)/u,(Y-b-y)/v)
        z=np.min([S(0,18,44,38),S(-58,-22,17,24),S(-22,-48,18,25),S(22,-48,18,25),S(58,-22,17,24)],0); m=smooth(1.03,.97,z); c=mix(c,(255,250,240),m); H=H-3*smooth(1.1,.95,z)
    return lit(c,H,.45,9,.42,spec=.1)
def rug():
    X,Y=grid(); c=full(C('fff0d0',.3)); y=Y/Q
    for a,b,k in((6,16,'d8504c'),(48,58,'d8504c'),(18,20,'3c78c0'),(44,46,'3c78c0'),(2,3.6,'e8b040'),(60.4,62,'e8b040')): c=mix(c,C(k,.4),smooth(a-.2,a+.2,y)*smooth(b+.2,b-.2,y))
    for x in range(0,65,16):
        d=np.abs(X/Q-x)/8+np.abs(y-32)/11
        for r_,k in((1,'3c78c0'),(.74,'fff0d0'),(.52,'d8504c'),(.26,'e8b040')): c=mix(c,C(k,.4),smooth(r_+.02,r_-.02,d))
    for x in range(8,65,16): d=np.hypot(X/Q-x,np.minimum(np.abs(y-11),np.abs(y-53))); c=mix(c,C('ffd870',.4),smooth(3,2.7,d)); c=mix(c,C('d8504c',.4),smooth(1.6,1.3,d))
    w=np.abs(np.sin(X*np.pi/6))*np.abs(np.sin(Y*np.pi/4+(X//6%2)*1.57)); return lit(tone(c,noise(3,30,oct=3)*.05),w*3.4,.45,4,.4)
def metal(): o=stones(2,256,256,0,C('a8b4cc',.3),C('5c6480',.3),r=20,H0=8,var=.04,rough=.2,round_=12); X,Y=grid(); d=np.minimum.reduce([np.hypot(X%256-a,Y%256-b) for a in(26,230) for b in(26,230)]); c=tone(o,(rnd(1,Y//2)-.5)*.05); n=smooth(11,9.5,d); return lit(mix(c,(208,216,232),n),np.where(d<11,9*np.sqrt(np.clip(1-(d/11)**2,0,1)),0),.45,6,.4)
def water():
    """light caught by small waves, drawn over the water twice in different directions"""
    d1,d2,I=cells(12,6,jit=.95); X,Y=grid(); e=(d2-d1); e=blur(e,5); l=np.exp(-(e/.10)**2)*(.55+.45*noise(3,5,oct=2)); d1,d2,I=cells(14,9,jit=.95); e=blur(d2-d1,4); l+=.45*np.exp(-(e/.10)**2); c=mix(C('2c8cdc',.4),C('78ccf8',.3),smooth(-.9,.9,noise(7,4,oct=3))); return np.clip(mix(c,(232,250,255),np.clip(l,0,1)*.72),0,255)
def stripe(): X,Y=grid(); c=mix(full((250,248,246)),full(C('e4504c',.4)),(Y>=256)*1.); d=np.minimum(Y%256,256-Y%256); b=planks(51,8,(200,200,200),0,ends=False,knots=0,var=.04); return lit(np.clip(c*(b/200),0,255),5*smooth(0,6,d),.4,6,.3)
def cabinet():
    w=planks(61,2,C('e0a070',.4),1,ends=False,knots=2); X,Y=grid(); H=np.zeros((N,N)); c=w
    for d in rects([(2,7,30,57),(34,7,62,57)],r=14): H+=5*smooth(0,5,d)-0; 
    for d in rects([(6,12,26,52),(38,12,58,52)],r=22): H+=-6*smooth(0,6,d)+8*smooth(12,24,d)
    t=(Y<4*Q)|(Y>60*Q); c=mix(c,tone(w,-.18),t*1.); k=np.minimum(np.hypot(X-27.6*Q,Y-32*Q),np.hypot(X-36.4*Q,Y-32*Q)); c=mix(c,(248,204,96),smooth(11,9.5,k)); H=np.where(k<11,H+9*np.sqrt(np.clip(1-(k/11)**2,0,1)),H); return lit(c,H,.45,8,.42,mode='nearest')
# ------------------------------------------------------------------ ground of the six worlds
def fill(t):
    X,Y=grid()
    if t in(1,5):                                                       # earth in layers, with stones and roots
        a,b=[C(q,.12) for q in (('f0b45c','cc8038') if t==1 else ('c88060','98543c'))]; y=Y+noise(5,3,oct=3)*30; s=np.sin(y/N*2*np.pi*5)+.35*np.sin(y/N*2*np.pi*11+noise(9,6)*2); c=mix(full(b),full(a),smooth(-.7,.6,s)); H=s*3.0+noise(8,24,oct=4)*3.4; c=tone(c,noise(6,12,oct=4)*.12); h,q,m=sprinkle(12,38,9,24,[tone(a,.28),tone(a,.12),tone(b,.18),C('e8d0b0',.2)],flat=.72); return lit(mix(c,q,m),H+h*1.15,.50,8,.55)
    if t==3: o=cobble(9,'98c4c8','4c7480',5); return moss(o,6,-.30,'5ca878')
    if t==0: return stones(3,256,128,128,C('cc8450',.2),C('884c2c',.2),r=10,H0=10)
    if t==2: return stones(5,256,128,128,C('b484c8',.2),C('70488c',.2),r=12,H0=11)
    return moss(stones(7,256,256,128,C('7c84c4',.2),C('404078',.2),r=16,H0=13,cut=.45),9,-.34,'5c9c78')
def lip(t,f):
    """the band along an upper edge, 512 x 128: on top of the wall below it"""
    w,h=N,128; X,Y=grid(w,h); b=f[-h:].copy(); r=np.random.RandomState(20+t)      # the last rows of the wall, so that it runs on below without a jump
    if t in(1,4,5):
        if t==5: base=[C('d4d8de',0),C('90aad6',0)]
        else: base=[C(('58d028','','','5cb860')[t-1],.1),C(('1c8c24','','','206c4c')[t-1],.1)]
        T=[(q*N/7+r.randn()*8,62+r.rand()*34,44+r.rand()*10) for q in range(7)]
        ed=np.max([dd*(1-np.clip(np.abs((X-x+w/2)%w-w/2)/s,0,1)**2.2)**.5 for x,dd,s in T],0); ed=np.maximum(ed,34)
        if t==5: d=ed-Y; m=smooth(-.8,.8,d); sh=smooth(14,-2,-d+0)*(1-m); b=b*(1-.42*np.exp(-np.clip(-d,0,99)/9)*(1-m))[...,None]; H=20*np.sqrt(np.clip(d/26,0,1)); c=mix(base[0],base[1],smooth(30,2,d)*.8); return lit(mix(b,c,m),H*m+noise(3,12,w,h,2)*2*m,.34,9,.30,cool=(.80,.90,1.10),mode='nearest')
        D=Draw(b*(1-.45*np.exp(-np.clip(Y-ed,0,99)/10)*(Y>ed-4))[...,None],False); m=ed-Y>7; q=D.out(); q[m]=tone(base[1],-.1); D=Draw(q,False)
        for i in range(1500): z=i/1500; x=r.rand()*w; e=ed[min(h-1,40),int(x)%w]; y=(e-6)*(1-z)-z*4+r.randn()*4; c=mix(base[1],base[0],np.clip(1.15*z+.05,0,1)); c=tone(c,(r.rand()-.5)*.16+.06*z); D.blade(x,min(y,e-8),-(16+r.rand()*13),3.7,r.randn()*.30,r.randn()*.5,c,tone(c,.14))
        return D.out()
    if t==0:                                                            # a carpet edge with fringes
        c=full(C('d84044',.2),w,h); c=mix(c,C('f4c040',.2),(Y>40)&(Y<66)); wv=np.sin(X*np.pi/6)*.04; d=90-Y; fr=(Y>=88); th=np.abs(np.sin(X/w*np.pi*48)); c=mix(tone(c,wv),tone(C('f4c868',.2),th*.2-.12),fr); m=(Y<88)|((Y<112+8*rnd(3,X//11))&(th>.28)); b=b*(1-.4*np.exp(-np.clip(Y-104,0,99)/8))[...,None]; return lit(mix(b,c,m*1.),np.where(m,9*smooth(0,9,d)+3+th*3*fr,0),.4,6,.3,mode='nearest')
    if t==2:                                                            # round roof tiles seen from the front
        bw=128; x=X%bw-bw/2; e=98-(np.abs(x)/(bw/2))**2.4*26; d=np.minimum(e-Y,(bw/2-np.abs(x))*1.4); m=smooth(-.8,.8,d); I=np.floor(X/bw); c=tone(full(C('ec6c44',.2),w,h),(rnd(3,I)-.5)*.16+noise(4,20,w,h,3)*.08); b=b*(1-.5*np.exp(-np.clip(Y-e,0,99)/10)*(1-m))[...,None]; return lit(mix(b,c,m),m*(16*np.sqrt(np.clip(d/30,0,1))),.42,8,.42,mode='nearest')
    g=planks(71,1,C('e0a858',.2),0,ends=False,knots=2,w=w,h=128); d,I,u,v=bricks(128,96,0,4,8,3,w,192); d,I,u=d[:h],I[:h],u[:h]; m=smooth(-.8,.8,np.minimum(d,90-Y)); c=tone(g,(rnd(6,I)-.5)*.14); n=np.minimum(np.hypot(X%128-22,Y-42),np.hypot(X%128-106,Y-42)); c=mix(c,(92,84,96),smooth(7,5.6,n)); b=b*(1-.5*np.exp(-np.clip(Y-90,0,99)/9)*(1-m))[...,None]; return lit(mix(b,c,m),m*(9*smooth(0,8,np.minimum(d,90-Y))+np.where(n<7,3,0)),.45,7,.4,mode='nearest')
def top(t):
    w,h=N,256
    if t in(1,4): r=np.random.RandomState(8+t); c=C('5cc83c' if t==1 else '58b070',.3); D=Draw(full(tone(c,-.36),w,h)); strokes(D,r,2900,c,26,3.1,.75,.09); return D.out()
    if t==5: return snow()[:h]*.5+snow()[h:]*.5 if 0 else blend(snow())
    if t==0: return blend(rug())
    if t==2:                                                            # flat roof: warm slabs
        d,I,u,v=bricks(128,128,64,8,8,4,w,h); c=tone(full(C('e08058',.25),w,h),(rnd(3,I)-.5)*.20+noise(4,16,w,h,4)*.12); return lit(mix(c,C('8c4838',.2),smooth(.8,-1.,d)),7*smooth(0,8,d)+noise(5,26,w,h,3)*2.4,.5,6,.5)
    return planks(81,4,C('dCa45c',.3),1,w=w,h=h,ends=False,knots=4)
def blend(c):
    """makes 512 x 256 out of 512 x 512 so that it still repeats"""
    a,b=c[:256].copy(),c[256:]; t=smooth(0,64,np.arange(256))[:,None,None]; a=a*t+np.roll(c,-256,0)[:256]*(1-t)*1.; k=smooth(0,64,np.arange(256))[:,None,None]; x=c[:256].copy(); x[-64:]=x[-64:]*(1-smooth(0,1,np.linspace(0,1,64))[:,None,None])+c[-64:]*smooth(0,1,np.linspace(0,1,64))[:,None,None]; return x
def brick(t):
    c=[('3c90e8','2060b8'),('e89438','b05c1c'),('e85838','a82c24'),('38b0a8','1c787c'),('8c80a8','5c5080'),('90e0fc','48a8e8')][t]; d,I,u,v=bricks(64,64,32,t,5,3,128,256); o=tone(full(C(c[0],.15),128,256),(rnd(t+1,I)-.5)*.14+noise(t,40,128,256,3)*.08); return lit(mix(o,C(c[1],.1)*.6,smooth(.8,-1,d)),8*smooth(0,9,d),.5,5,.45)
def plank(t):
    c=[('e84848','a82838'),('e0a04c','a86428'),('e0a04c','a86428'),('e8b058','b07434'),('8c88b8','5c5888'),('90e0fc','50a8e8')][t]; return planks(91+t,1,C(c[0],.2),0,ends=True,knots=0,w=128,h=64)
def goo():
    """the green goo in the moat of the castle: thick folds, and bubbles that swell in it"""
    X,Y=grid(); a=noise(51,3,oct=2); b=noise(52,4,oct=2); s=np.sin((X/N*2+a*.55)*2*np.pi)*.5+np.sin((Y/N*3+b*.5)*2*np.pi)*.5; c=mix(full(C('58c81c',.35)),full(C('c4f43c',.3)),smooth(-.7,.8,s)); c=mix(c,C('2c8c1c',.3),smooth(.10,.02,np.abs(s+.25))*.75); H=s*9; r=np.random.RandomState(5)
    for i in range(15):
        x,y=r.rand(2)*N; k=9+r.rand()**2*30; d=np.hypot((X-x+N/2)%N-N/2,(Y-y+N/2)%N-N/2); m=smooth(k,k-1.5,d); c=mix(c,C('348c18',.25),smooth(k+6,k,d)*.55); c=mix(c,mix(full(C('90e030',.3)),full(C('e4ff80',.25)),smooth(k,0,d)[...]),m); hx=np.hypot((X-x+k*.36+N/2)%N-N/2,(Y-y+k*.38+N/2)%N-N/2); c=mix(c,(255,255,240),smooth(k*.24,k*.16,hx)); H=H+m*np.sqrt(np.clip(k*k-d*d,0,None))*.5
    return lit(c,H,.35,6,.3)
def castle(): return stones(23,128,64,64,C('d8c0b4',.25),C('8c7078',.25),r=8,H0=8,cut=.25,var=.10)
def check():
    """the floor of the hall: polished tiles, cream and deep red-violet, with a small gold one where four corners meet"""
    X,Y=grid(); X=(X+64)%N; Y=(Y+64)%N; k=((X//128+Y//128)%2)[...,None]; c=mix(full(C('fcecd4',.2)),full(C('94507c',.35)),k); v=noise(41,5,oct=5); c=tone(c,v*.07); c=mix(c,(255,255,255),smooth(.05,.0,np.abs(noise(42,4,oct=4)))*.16); ex,ey=np.minimum(X%128,128-X%128),np.minimum(Y%128,128-Y%128); d=np.minimum(ex,ey); c=mix(c,C('745060',.2),smooth(4.,2.4,d)); q=ex+ey; g=smooth(23,21,q); c=mix(c,C('f4c050',.3),g); c=mix(c,C('745060',.2),smooth(3.2,1.8,np.abs(q-23))); return lit(c,np.where(q<22,9*smooth(22,12,q),7*smooth(2,9,d)),.45,6,.3,spec=.14)
def gold():
    X,Y=grid(); c=mix(full(C('ffd868',.25)),full(C('e89c34',.3)),(.5+.5*np.cos(Y/N*4*np.pi))**2*.5); d=np.minimum(np.minimum(X%128,128-X%128),np.minimum(Y%128,128-Y%128)); H=8*smooth(2,18,d)+7*smooth(26,14,np.hypot(X%128-64,Y%128-64)); return lit(c,H,.6,7,.4,spec=.35)
def crown_(x,y):
    """a crown with three points, 0..1 across -> inside"""
    b=np.minimum(np.minimum(x-.12,.88-x),np.minimum(y-.62,.86-y)); z=.62-.42*np.maximum(np.maximum(1-np.abs(x-.5)/.19,1-np.abs(x-.14)/.16),1-np.abs(x-.86)/.16); m=np.minimum(np.minimum(y-z,.64-y),np.minimum(x-.06,.94-x)); o=np.maximum(b,m)
    for a,c in((.5,.17),(.13,.17),(.87,.17)): o=np.maximum(o,.062-np.hypot(x-a,y-c))
    return o
def banner():
    """a hanging of red cloth: gold edges, a gold crown over a wedge of cheese, a fringe below"""
    X,Y=grid(); x,y=X/N,Y/N; f=np.sin(x*2*np.pi*4); c=tone(full(C('d84450',.35)),f*.07+noise(44,30,oct=3)*.05); e=np.minimum(x,1-x); g=np.maximum(smooth(.115,.105,e)*smooth(.045,.055,e),smooth(.012,.008,np.abs(y-.86))); k=crown_((x-.27)/.46,(y-.10)/.36); g=np.maximum(g,smooth(-.004,.012,k)); w=np.minimum(np.minimum((y-.52)-.0,.78-y),np.minimum((x-.26)*.9,(y-.50)-(.74-x)*.42+.0)); w=np.minimum(w,.74-x); cm=smooth(-.002,.006,w)
    for a,b,r in((.62,.70,.040),(.45,.725,.028),(.66,.61,.022)): cm=cm*smooth(r-.004,r+.004,np.hypot(x-a,y-b))
    au=tone(C('f8c850',.3),0); c=mix(c,au,np.maximum(g,cm)); fr=smooth(.88,.885,y); st=np.abs(((x*32)%1)-.5)*2; c=mix(c,tone(full(C('f0b840',.3)),st*.3-.2),fr*smooth(1.0,.98,y+(1-st)*.0)); H=f*3+np.maximum(g,cm)*7+fr*(1-st)*6; return lit(c,H,.5,6,.35)
def stain():
    """a tall window of coloured glass in the castle's wall: a round arch, a crown in the sun, light behind it"""
    X,Y=grid(); base=castle(); x,y=X/Q-32,Y/Q; a=np.where(y<26,17-np.hypot(x,y-26),17-np.abs(x)); a=np.minimum(a,60-y); s=smooth(0,.35,a); fr=s*smooth(3.4,3.0,a); g=smooth(3.0,3.4,a); d1,d2,I=cells(45,9,jit=.7); K=np.array([C(h,.2) for h in('ffcc54','ff9c48','f8647c','8c7cf0','54b8f0','68d08c')]); an=np.arctan2(x,26-y); r=np.hypot(x,y-26); ring=np.floor(r/4.6).astype(int); seg=np.floor((an/np.pi*6+ring*.5)).astype(int); q=np.where(y<43,(ring*2+seg*(1+ring%2))%6,(np.floor((x+20)/6.8).astype(int)*2+np.floor(y/6).astype(int))%6); c=K[q%6]; c=np.where((r<8)[...,None],C('ffe88c',.1),c); cr=crown_((x+7.5)/15,(y-19)/14); c=mix(c,C('e8902c',.25),smooth(-.01,.03,cr))
    ld=np.where(y<43,np.minimum(np.abs(r-np.round(r/4.6)*4.6),np.abs(((an/np.pi*6+ring*.5)%1)-.0)*r*.5),np.minimum(np.abs((x+20)-np.round((x+20)/6.8)*6.8),np.abs(y-np.round(y/6)*6))); ld=np.where(r<8,np.abs(r-8),ld); c=mix(c,C('4c3850',.2),smooth(.75,.45,ld)); c=tone(c,.16*np.exp(-((x/11)**2+((y-28)/16)**2))+noise(46,40,oct=2)*.05); c=mix(base*(1-.30*smooth(-3.4,.6,a))[...,None],c,g); c=mix(c,C('e8d4b8',.2),fr); return lit(c,fr*12-g*5,.42,6,.35,mode='nearest')
FN=dict(goo=goo,castle=castle,check=check,gold=gold,banner=banner,stain=stain,tile=tiles,wtile=walltiles,lip5i=lambda:lip(5,ice()),lip5p=lambda:lip(5,path()),lip1s=lambda:lip(1,sand()),lip1p=lambda:lip(1,path()),sandb=lambda:stones(14,128,64,64,C('f8dc98',.3),C('c89850',.25),r=16,H0=8,rough=1.4),grass=lawn,path=path,sand=sand,snow=snow,ice=ice,stone=lambda:stones(4,128,128,64,C('c4c4d4',.2),C('80809c',.2),r=12,H0=9),cobble=cobble,blocks=lambda:stones(6,256,128,128,C('a898c8',.25),C('64587c',.25),r=10,H0=10,cut=.3),cave=lambda:moss(stones(8,256,128,128,C('8c8cbc',.25),C('4c4c74',.25),r=16,H0=13,cut=.35,rough=1.4),3,-.46,'5c9484'),
    kitchen=lambda:stones(9,256,256,0,C('fff4e4',.2),C('ccb8a4',.2),r=10,H0=6,rough=.2,var=.03,hue=3),bricks=lambda:stones(10,128,64,64,C('e08870',.35),C('d8c0b0',.2),r=7,H0=7,var=.12),roofr=lambda:roof('ec6454',1),roofb=lambda:roof('5c90dc',2),roofg=lambda:roof('60b888',3),metal=metal,floor=lambda:planks(1,4,C('dca468',.35),0),wood=lambda:planks(2,4,C('c08850',.4),1,ends=False),
    plaster=plaster,plasterv=lambda:plaster('e4e0ee',12),paper=paper,panel=panel,win=lambda:window('f8ecd8',('58b4f0','c4ecff')),winv=lambda:window('dcb4c8',('ffb848','ffe49c'),True),wins=lambda:window(planks(3,8,C('c89464',.4),0),('ffc860','ffeCa8'),True),winn=lambda:window('f8ecd8',('ffb848','ffe49c'),True,night='5c70b0'),winvn=lambda:window('dcb4c8',('ffb848','ffe49c'),True,night='6860a8'),winsn=lambda:window(planks(3,8,C('c89464',.4),0),('ffc860','ffeCa8'),True,night='7484c4'),wallv=lambda:plaster('dcb4c8',14),door=door,books=books,clothb=lambda:cloth('6c98e8',1),clothr=lambda:cloth('e87470',2),clothg=lambda:cloth('78c488',3),curtain=curtain,
    hedge=lambda:leaves(8,'50b04c',1500,15),ivy=lambda:leaves(9,'54b850',1300,15,12,('ffb8d8','ffffff')),trellis=trellis,bark=bark,toy=toy,water=water,rug=rug,stripe=stripe,cabinet=cabinet)
def one(k):
    if k in FN: return {k:half(FN[k]())}
    t=int(k); f=fill(t); return {f'fill{t}':half(f),f'lip{t}':half(lip(t,f)),f'top{t}':half(top(t)),f'brick{t}':half(brick(t)),f'plank{t}':half(plank(t))}
def make():
    from multiprocessing import Pool
    with Pool(4) as p: R=p.map(one,list(FN)+[str(t) for t in range(6)],1)
    return {k:v for r in R for k,v in r.items()}
if __name__=='__main__':
    import sys; from multiprocessing import Pool; J=sys.argv[2:] or list(FN)+[str(t) for t in range(6)]
    with Pool(4) as p: R=p.map(one,J,1)
    L=[(k,v) for r in R for k,v in r.items()]; c=8; z=200; W=Image.new('RGB',(c*(z+4),-(-len(L)//c)*(z+18)),(40,40,48)); d=ImageDraw.Draw(W)
    for i,(k,v) in enumerate(L): x,y=i%c*(z+4),i//c*(z+18); im=Image.fromarray(np.uint8(np.clip(v,0,255))); im=im.crop((0,0,min(z,im.width),min(z,im.height))) if len(sys.argv)>2 and 0 else im.resize((z*im.width//256,z*im.height//256),1); W.paste(im,(x,y+14)); d.text((x+2,y+1),k,(255,255,255))
    W.save(sys.argv[1])
