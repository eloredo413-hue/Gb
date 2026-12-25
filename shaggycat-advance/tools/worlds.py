"""The six worlds. Each has a sky (colours from top to bottom), a far layer 256 dots wide and a near layer 512 wide, both joining up
with themselves. Lines are coloured, not black, and everything is mixed with the colour of the air so that it stays behind the game."""
import numpy as np, random
from clay import Clay,limit
SKY=[[(255,216,168),(255,192,176),(255,160,192)],[(24,128,255),(88,196,255),(176,236,255),(255,240,224),(255,204,232)],[(40,20,136),(144,36,184),(255,72,152),(255,152,80),(255,240,136)],
     [(16,104,248),(48,184,255),(144,240,248),(255,244,208)],[(24,8,80),(56,20,128),(112,44,160)],[(16,8,88),(56,32,168),(152,80,216),(255,160,216)]]
AIR=[(255,208,216),(176,224,255),(176,72,192),(184,236,255),(56,24,112),(96,88,216)]             # the air close by
FAR=[(255,208,208),(176,214,255),(144,48,184),(176,208,255),(44,16,104),(120,88,224)]             # and far away
def mix(c,a,t): return tuple(int(round(x+(y-x)*t)) for x,y in zip(c,a))
HAZE=[(.20,.08),(.24,.08),(.22,.10),(.26,.08),(.20,.10),(.50,.34)]                                 # how much of the air is in the far and the near colours: little by day, much at night
class L(Clay):
    """a layer of scenery: colours go through the air of the world. Lines are drawn as on the map: one dot wide, never two, where one part ends on top of another"""
    def __init__(s,w,h,th,far=0):
        s.air,s.t=(FAR if far else AIR)[th],HAZE[th][0 if far else 1]; Clay.__init__(s,w,h,(0,0,0),4,True); s.pal=[mix((56,40,112),s.air,.46) if th==5 else mix((44,24,72),s.air,.30 if far else .10)]; s.I=np.zeros_like(s.C); s.part=0; s.grp=0; s.bare=0; s.same=0
    def again(s,f,x0,x1):                                                                            # what comes in again on the other side is the same thing
        if not getattr(s,'_in',0) and (x0<0 or x1>s.w): s.part+=1; s.same=s.part
        Clay.again(s,f,x0,x1)
    def col(s,c): return Clay.col(s,mix(c,s.air,s.t))
    def one(s): s.part+=1; s.grp=s.part                                                              # from here to end(): all one thing, no lines inside
    def end(s): s.grp=0
    def mark(s,W,m,edge):
        I=s.I[W]
        if s.bare: I[m]=-1; return                                                               # no line of its own; what stands on it closes its line here
        if s.same: k=s.same; s.same=k if getattr(s,'_in',0) else 0
        else: s.part+=1; k=s.part
        if edge or s.grp: I[m]=s.grp or k
        else: I[m&(I==0)]=k
    def put(s,W,m,nx,ny,ramp,add=0.0,clip=None,edge=0,em=None,shine=1): s.mark(W,m if clip is None else m&clip[W],edge); Clay.put(s,W,m,nx,ny,ramp,add,clip,0,None,shine)
    def poly(s,P,ramp,edge=0,g=(0,0),lo=.3,hi=.9,clip=None):
        from PIL import Image,ImageDraw
        xs=[p[0] for p in P]; ys=[p[1] for p in P]; a,b=min(xs)-1,max(xs)+1; W=s.win(a,min(ys)-1,b,max(ys)+1)
        if W is not None and not(getattr(s,'_in',0)):
            s.part+=1; k=s.part
            for d in(0,) if a>=0 and b<=s.w else (-s.w,0,s.w):
                W=s.win(a+d,min(ys)-1,b+d,max(ys)+1)
                if W is None: continue
                W,x,y=W; im=Image.new('L',(x.shape[1],x.shape[0]),0); ImageDraw.Draw(im).polygon([((u+d)*s.S-W[1].start,v*s.S-W[0].start) for u,v in P],fill=255); m=np.asarray(im)>0; s.same=k; s.mark(W,m if clip is None else m&clip[W],edge)
        n=s.part; Clay.poly(s,P,ramp,0,g,lo,hi,clip); s.part=max(n,s.part); s.same=0
    def done(s,_=0):
        q=s.S; H,W=s.C.shape; h,w=H//q,W//q; s.I[s.C<0]=0; s.I[(s.C>=0)&(s.I==0)]=1; cut=lambda A:A.reshape(h,q,w,q).swapaxes(1,2).reshape(h,w,q*q); B=np.sort(cut(s.C),-1); J=np.sort(cut(s.I),-1)
        def most(A,skip):                          # the value that most of the 16 have
            best=np.zeros((h,w),int); val=np.full((h,w),skip)
            for i in range(q*q): c=((A==A[...,i:i+1])&(A!=skip)).sum(-1); u=c>best; best[u]=c[u]; val[u]=A[...,i][u]
            return val,(A!=skip).sum(-1)
        c,n=most(B,-1); o=c+1; o[n<q*q/2]=0; j,_=most(J,0); j[o==0]=0; j=np.maximum(j,0)                     # what is bare has no line of its own towards the open sky
        up=np.zeros_like(j); up[1:]=j[:-1]; dn=np.zeros_like(j); dn[:-1]=j[1:]; N4=np.stack([up,dn,np.roll(j,1,1),np.roll(j,-1,1)]); o[((o>0)&(N4>j).any(0))|((o==0)&(N4>0).any(0))]=1; return o,list(s.pal)
def r3(a,b,c): return [a,b,c]
OAK=[(120,56,40),(184,96,56),(232,144,80)]; RD=[(144,24,56),(216,56,72),(255,120,112)]; GR=[(16,104,72),(48,168,80),(136,224,96)]; BL=[(32,56,144),(64,112,224),(136,184,255)]; YL=[(200,120,24),(255,200,56),(255,240,152)]; CR=[(208,152,120),(255,224,176),(255,248,224)]; ST=[(88,96,136),(144,152,184),(200,208,232)]; WT=[(176,192,224),(255,255,255),(255,255,255)]; PU=[(80,40,128),(136,80,192),(192,144,240)]; BR=[(128,40,48),(192,80,64),(232,128,88)]
# ---------------------------------------------------------------- clean shapes: masks over the whole picture that join up left and right. Edges run straight
# or in even steps (1:1, 1:2, 1:4), so no outline wobbles
WALL=[(236,164,136),(255,206,164),(255,220,184)]
class Pen:
    def __init__(p,c): p.c=c; H,W=c.C.shape; p.X=((np.arange(W)+.5)/4)[None]; p.Y=((np.arange(H)+.5)/4)[:,None]
    def O(p,x,y,a,b=None): d=(p.X-x+p.c.w/2)%p.c.w-p.c.w/2; return (d/a)**2+((p.Y-y)/(b or a))**2<=1
    def R(p,x0,y0,x1,y1): return ((p.X-x0)%p.c.w<x1-x0)&(p.Y>=y0)&(p.Y<y1)
    def P(p,*Q):
        from PIL import Image,ImageDraw
        H,W=p.c.C.shape; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); a,b=min(q[0] for q in Q),max(q[0] for q in Q)
        for o in(-p.c.w,0,p.c.w):
            if a+o<p.c.w and b+o>0: d.polygon([((x+o)*4-.5,y*4-.5) for x,y in Q],fill=255)
        return np.asarray(im)>0
    def sh(p,m,dx,dy):
        m=np.roll(m,int(round(dx*4)),1); k=int(round(dy*4)); o=np.zeros_like(m)
        if k>0: o[k:]=m[:-k]
        elif k<0: o[:k]=m[-k:]
        else: o=m
        return o
    def F(p,m,col,line=0):
        """line: 1 a part with its own outline, 0 lies on what is there, -1 has no outline at all"""
        c=p.c; c.C[m]=c.col(col)
        if line>0: c.part+=1; c.I[m]=c.part
        elif line<0: c.I[m]=-1
        return m
    def S(p,m,r,lo=(2,0),hi=(0,1),line=1):
        """a part in three tones: a band of shadow on its right and lower side, a band of light on its left and upper side"""
        p.F(m,r[1],line)
        if hi: p.F(m&~p.sh(m,*hi),r[2])
        if lo: p.F(m&~p.sh(m,-lo[0],-lo[1]),r[0])
        return m
    def mass(p,B,r,k=1,line=1,light=1):
        """leaves or clouds: round lumps with one outline, a shadow under each lump and a bow of light on its shoulder"""
        D=[p.O(*q) for q in B]; m=np.logical_or.reduce(D); p.F(m,r[1],line)
        for q,d in zip(B,D):
            p.F(d&~p.O(q[0]-1.0*k,q[1]-2.0*k,q[2],q[3] if len(q)>3 else q[2]),r[0]); e=q[3] if len(q)>3 else q[2]
            p.F(p.O(q[0]-.6*k,q[1]-1.4*k,q[2]-.6*k,e-.9*k),r[1])
        if light:
            for q in B: e=q[3] if len(q)>3 else q[2]; p.F(p.O(q[0]-.5*k,q[1]-.7*k,q[2]*.74,e*.74)&~p.O(q[0]+1.0*k,q[1]+1.0*k,q[2]*.78,e*.78),r[2])
        p.F(m&~p.sh(m,-1.2*k,-2.6*k),r[0]); return m
def cloud(p,x,y,k,r=WT):
    B=[(-20,4,6),(-10,-1.6,9),(4,-4,11),(17,1,8.4),(25,5,4.6)]; f=round(y+9*k); D=[(x+a*k,y+b*k,q*k) for a,b,q in B]; m=np.logical_or.reduce([p.O(*q) for q in D])|p.R(round(x-20*k),f-round(6*k),round(x+25*k),f)|p.O(x+2*k,y+3*k,16*k,8*k); m&=p.Y<f
    p.F(m,r[1],1); p.F(m&~p.sh(m,0,-3.0*k),r[0])
    for a,b,q in D[1:4]: p.F(p.O(a,b,q*.76)&~p.O(a+1.4,b+1.6,q*.78)&m,r[2])
def hill(p,x,y,w,h,r,tufts=1):
    m=(p.O(x,y,w,h)&(p.Y<y))|p.R(x-w,y,x+w,168); p.F(m,r[1],1); p.F(m&~p.sh(m,-5,-1),r[0]); p.F(p.O(x-1,y+1,w-5,h-5)&~p.O(x+3,y+4,w-4,h-4)&(p.Y<y-h*.25),r[2])
    if tufts:
        e=p.O(x,y,w-9,h-8)
        for j,b in enumerate(range(int(y-h)+12,int(y),11)):
            for i in range(-4,5): a=x+i*18+(j&1)*9; p.F((p.R(a-3,b,a-2,b+3)|p.R(a,b-1,a+1,b+3)|p.R(a+3,b,a+4,b+3))&e&p.R(x-w+12,0,x+w-12,168),r[0])
def tree(p,x,y,k,r=GR,trunk=OAK):
    n=round(3*k); p.S(p.R(x-n,y-26*k,x+n,y)|p.P((x-n-3,y),(x-n,y-5),(x+n,y-5),(x+n+3,y)),trunk,lo=(n*.8,0),hi=(1,0))
    p.mass([(x-13*k,y-24*k,8*k),(x+13*k,y-24*k,8*k),(x-7*k,y-36*k,8.6*k),(x+8*k,y-35*k,8.4*k),(x,y-44*k,8*k),(x-4*k,y-22*k,8*k),(x+5*k,y-22*k,8*k),(x,y-31*k,9*k)],r,k)
def bush(p,x,y,k,berries=1):
    B=[(x-15*k,y-6*k,8.6*k),(x+15*k,y-6*k,8.6*k),(x-6*k,y-12*k,9*k),(x+7*k,y-12*k,9*k),(x,y-6*k,10*k)]; m=p.mass(B,GR,k); p.F(p.R(x-40*k,y,x+40*k,y+20*k)&m,GR[0])
    if berries:
        for a,b in((-16,-7),(-8,-14),(0,-8),(8,-14),(16,-7)): q=p.O(round(x+a*k),round(y+b*k),2); p.S(q,RD,lo=(1,1),hi=None)
def pine(p,x,y,k,snow=1,G=[(16,64,88),(32,104,112),(72,152,144)]):
    """tiers with straight sides of one step each"""
    x=round(x); y=round(y); h=round(13*k); n=max(2,round(2*k)); p.S(p.R(x-n,y-8,x+n,y+6),OAK,lo=(1,0),hi=None)
    for i in range(3):
        b=y-3-round(i*9*k); w=round((13-i*2.6)*k); t=b-w-round(2*k); m=p.P((x,t),(x+w,t+w),(x+w,b),(x-w,b),(x-w,t+w))
        for q in range(-w,w,6): m&=~p.P((q+x,b+.01),(q+x+3,b-3),(q+x+6,b+.01))              # an even row of points below
        p.F(m,G[1],1); p.F(m&p.R(x+round(w*.35),t,x+w+1,b),G[0])
        if snow:
            s=round(w*.62); c=p.P((x,t),(x+s,t+s),(x-s,t+s)); e=t+s
            for q in range(-s,s,4): c|=p.O(x+q+2,e,2.2,2.6)&p.P((x,t),(x+w,t+w),(x+w,b),(x-w,b),(x-w,t+w))
            p.F(c&m,WT[1]); p.F(c&m&p.R(x+round(s*.35),t,x+w,b),WT[0])
def lamp(p,x,y,h,glow=YL):
    p.S(p.R(x-1,y-h,x+1,y),ST,lo=(1,0),hi=None); p.S(p.R(x-4,y-3,x+4,y),ST,lo=(2,0)); p.S(p.P((x-5,y-h-10),(x+5,y-h-10),(x+3,y-h),(x-3,y-h)),[glow[1],glow[2],glow[2]],lo=(2,0),hi=None); p.S(p.P((x-6,y-h-10),(x,y-h-16),(x+6,y-h-10)),ST,lo=(3,0),hi=None); p.S(p.R(x-4,y-h,x+4,y-h+2),ST,lo=(2,0),hi=None)
def tiles(p,m,x0,x1,y0,y1,c,step=6):
    """rows of round roof tiles, all alike"""
    for j,y in enumerate(range(int(y0)+step,int(y1)+1,step)):
        for x in range(int(x0)-8+(j&1)*4,int(x1)+8,8): p.F(m&((p.R(x,y-1,x+8,y)&~p.R(x+2,y-1,x+6,y))|p.R(x+2,y,x+6,y+1)|p.R(x,y-3,x+1,y-1)),c)
def pane(p,x,y,w,h,lit,frame):
    p.F(p.R(x-2,y-2,x+w+2,y+h+2),frame[2],1); g=p.F(p.R(x,y,x+w,y+h),YL[1] if lit else BL[2],1)
    if lit: p.F(p.R(x,y+h-3,x+w,y+h),YL[0])
    else: p.F(p.R(x+1,y+1,x+3,y+2)|p.R(x+1,y+1,x+2,y+3)|p.R(x+w-3,y+h-2,x+w-1,y+h-1),WT[1])
    p.F(p.R(x+w//2-.5,y,x+w//2+.5,y+h),frame[0]); p.F(p.R(x,y+h//2,x+w,y+h//2+1),frame[0]); p.S(p.R(x-3,y+h+2,x+w+3,y+h+4),frame,lo=(0,1),hi=None)
def house(p,x,y,w,h,wall,roof,snow=0,lit=1,door=OAK,logs=0,rh=18,chim=None):
    if chim is not None: p.S(p.R(chim,y-h-rh-14,chim+10,y-h-2),OAK,lo=(3,0),hi=(1,0)); p.S(p.R(chim-2,y-h-rh-17,chim+12,y-h-rh-13),[WT[0],WT[1],WT[1]] if snow else CR,lo=(0,1),hi=None)
    m=p.S(p.R(x,y-h,x+w,y),wall,lo=(5,0),hi=(2,0)); p.F(p.R(x,y-h,x+w,y-h+4),wall[0])
    if logs: [p.F(p.R(x,v,x+w,v+1),wall[0]) for v in range(y-h+9,y,6)]
    l,r_,b=x-6,x+w+6,y-h+1; t=b-rh; m=p.S(p.P((l,b),(l+rh,t),(r_-rh,t),(r_,b)),roof,lo=(0,2),hi=(0,2)); 
    if snow:
        c=p.P((l,b),(l+rh,t),(r_-rh,t),(r_,b))&(p.Y<b-7)
        for q in range(l,r_,8): c|=p.O(q+4,b-7,4.2,4)&m
        c=(c|p.R(l+rh-1,t-2,r_-rh+1,t+1)); p.F(c,WT[1],1); p.F(c&~p.sh(c,0,-2),WT[0])
    else: tiles(p,m,l,r_,t,b-2,roof[0])
    d=x+w//2-5; p.S(p.R(d-2,y-19,d+12,y),CR if not snow else OAK,lo=(1,0),hi=None); p.S(p.R(d,y-17,d+10,y),door,lo=(2,0),hi=(1,0)); p.F(p.R(d+7,y-9,d+8,y-7),YL[2])
    for a in(x+round(w*.17)-3,x+w-round(w*.17)-5): pane(p,a,y-h+9,8,9,lit,CR if not snow else OAK)
def crate(p,x,y,W):
    p.S(p.R(x,y-18,x+18,y),W,lo=(1,1),hi=(1,1)); p.F(p.R(x+3,y-15,x+15,y-3),W[0],1); g=p.R(x+4,y-14,x+14,y-4); p.F(p.R(x+3,y-15,x+15,y-3),W[0]); u=(p.X-x)%p.c.w+(p.Y-(y-18)); p.F(p.R(x+3,y-15,x+15,y-3)&(abs(u-18)<2.4),W[2])
    [p.F(p.R(x+a,y-18+b,x+a+1,y-17+b),W[0]) for a in(1,16) for b in(1,16)]
def cask(p,x,y,W,S,r=13):
    """a barrel lying down, seen from its end"""
    p.S(p.O(x,y-r,r),W,lo=(2,2),hi=(1,1)); p.F(p.O(x,y-r,r-2.6),S[1],1); m=p.F(p.O(x,y-r,r-4),W[1],1); [p.F(m&p.R(x+a,y-2*r,x+a+1,y),W[0]) for a in(-6,-2,2,6)]; p.F(m&p.R(x-r,y-2*r,x+r,y-r*1.45),W[2]); p.S(p.O(x,y-r+4,2),YL,lo=(1,1),hi=None)
def barrel(p,x,y,W,S):
    """a barrel standing up"""
    m=p.P((x-9,y),(x-11,y-8),(x-11,y-20),(x-9,y-28),(x+9,y-28),(x+11,y-20),(x+11,y-8),(x+9,y)); p.S(m,W,lo=(5,0),hi=(3,0)); [p.F(m&p.R(x+a,y-28,x+a+1,y),W[0]) for a in(-5,0,5)]; [p.S(m&p.R(x-12,y-v,x+12,y-v+3),S,lo=(5,0),hi=(3,0)) for v in(24,8)]
# ---------------------------------------------------------------- far layers
def far(th):
    c=L(256,168,th,1); R=random.Random(th+5); p=Pen(c)
    if th==0:
        p.F(p.R(0,0,256,168),WALL[1],-1)
        for x in range(0,256,32): p.F(p.R(x,0,x+16,168),WALL[2],-1); p.F(p.R(x+15,0,x+16,168)|p.R(x+31,0,x+32,168),(255,240,216),-1)
        for i,x in enumerate(range(8,256,16)):                             # paw prints in even rows
            for y in range(12+(i&1)*12,112,24): p.F(p.R(x-2,y,x+2,y+3)|p.R(x-1,y+3,x+1,y+4)|p.R(x-3,y-2,x-2,y)|p.R(x-1,y-3,x+1,y-1)|p.R(x+2,y-2,x+3,y),WALL[0],-1)
        def window(x,y,w,h):
            p.S(p.R(x-4,y-4,x+w+4,y+h+4),OAK,lo=(2,0),hi=(1,0)); g=p.F(p.R(x,y,x+w,y+h),(120,200,255),1); p.F(g&p.R(x,y,x+w,y+14),(88,176,248))
            for a,b,q in((15,14,5),(22,12,6),(29,15,4.6)): p.F(p.O(x+a,y+b,q)&g&(p.Y<y+17),WT[1])
            p.F(p.O(x+10,y+h+8,26,22)&g,GR[1]); p.F(p.O(x+44,y+h+12,24,22)&g,GR[2]); p.F(p.O(x+44,y+h+16,24,22)&g,GR[1])
            p.F(p.R(x+w/2-1,y,x+w/2+1,y+h)|p.R(x,y+h/2-1,x+w,y+h/2+1),OAK[2]); p.F(p.R(x+w/2,y,x+w/2+1,y+h)|p.R(x,y+h/2,x+w,y+h/2+1),OAK[1]); p.S(p.R(x-8,y+h+4,x+w+8,y+h+8),OAK,lo=(0,1))
            for a in(x-10,x+w-6):                                          # curtains: straight folds, all alike
                m=p.F(p.R(a,y-2,a+16,y+h+12),RD[1],1)
                for q in(0,5,10): p.F(m&p.R(a+q+4,0,a+q+6,168),RD[0]); p.F(m&p.R(a+q+1,0,a+q+2,168),RD[2])
                p.S(p.R(a,y+h-14,a+16,y+h-10),YL,lo=(0,1),hi=None)
            m=p.R(x-12,y-8,x+w+12,y); 
            for q in range(x-12,x+w+12,8): m|=p.O(q+4,y,4,5)
            p.F(m,RD[1],1); p.F(m&~p.sh(m,0,-2),YL[1]); p.F(p.R(x-12,y-8,x+w+12,y-6),RD[2]); p.S(p.R(x-14,y-11,x+w+14,y-8),OAK,lo=(0,1),hi=None)
        window(28,27,48,46); window(156,27,48,46)
        def frame(x,y,w,h): p.S(p.R(x-3,y-3,x+w+3,y+h+3),YL,lo=(1,1),hi=(1,1)); return p.F(p.R(x,y,x+w,y+h),(152,216,248),1)
        g=frame(101,34,30,20); p.F(p.O(117,44,8,5)|p.P((111,44),(105,38),(105,50)),RD[1]); p.F(p.O(117,42,6,2.4),RD[2]); p.F(p.R(121,42,123,44),(64,24,72)); p.F(g&p.R(101,51,131,54),BL[1])
        x=236; p.S(p.O(x,44,13),OAK,lo=(2,2),hi=(1,1)); p.F(p.O(x,44,9.6),WT[1],1); [p.F(p.R(x+a-1,44+b-1,x+a+1,44+b+1),OAK[0]) for a,b in((0,-7),(7,0),(0,7),(-7,0))]; p.F(p.R(x-.5,38,x+.5,45)|p.R(x,44,x+5,45),(64,24,72))
        p.F(p.R(0,110,256,168),OAK[1],1); p.S(p.R(0,108,256,113),[OAK[1],OAK[2],(255,192,136)],lo=(0,2))
        for x in range(0,256,32): p.S(p.R(x+4,118,x+28,168),[OAK[0],(208,120,72),OAK[2]],lo=(1,0),hi=(1,1))
    if th==1:
        p.F(p.O(204,30,17),(255,248,176),-1); p.F(p.O(204,30,13),YL[1],-1); p.F(p.O(202,28,10),(255,224,96),-1); p.F(p.O(200,26,5),YL[2],-1)
        [cloud(p,x,y,k) for x,y,k in((36,55,.8),(100,54,.65),(164,55,.8),(30,9,.6),(120,9,.5))]                           # the rows with the sun hold nothing else: they stand still
        H1=[(64,152,168),(96,192,184),(152,232,208)]; H2=[(48,160,96),(96,208,104),(168,240,128)]
        for x,y,w,h in((20,120,46,44),(110,124,60,58),(196,120,40,36),(250,122,40,50)): hill(p,x,y,w,h,H1)
        for x,y,w,h in((66,142,44,34),(158,146,56,44),(232,142,36,26),(2,146,40,26)): hill(p,x,y,w,h,H2)
        p.F(p.R(0,146,256,168),H2[1])
        for x in(30,96,190,214): tree(p,x,151,.5)
    if th==2:
        S=(255,232,160); p.F(p.O(220,96,40),(255,176,120),-1); p.F(p.O(220,96,35),S,-1)
        for y,h in((92,2),(100,3),(108,4),(117,5)): p.F(p.O(220,96,35)&p.R(180,y,260,y+h),(255,176,120),-1)
        for x,y,k in((150,34,.9),(30,22,.7),(90,54,.6),(236,30,.7)): cloud(p,x,y,k,[(200,72,136),(248,136,144),(255,184,144)])
        A=[(88,40,120),(120,56,144)]
        def row(ws,lo,hi):                       # buildings side by side, exactly once around
            o=[]; x=0
            while x<256: w=R.choice(ws); w=256-x if 256-x-w<min(ws) else w; o.append((x,w,R.randrange(lo,hi))); x+=w
            return o
        def panes(x,w,h,sx,sy,ww,wh,rgb,q,hid=()):   # windows in even rows, all of each on its own wall; none that a building in front cuts off
            k=max(1,int((w-6+sx-ww)//sx)); a0=x+(w-(k-1)*sx-ww)//2
            for i in range(k):
                for b in range(6,int(h-wh-2),sy):
                    a=a0+i*sx; y=150-h+b
                    if R.random()<q and not any(a+ww>X-1.5 and a<X+W+1.5 and y+wh>150-H-1.5 for X,W,H in hid): p.F(p.R(a,y,a+ww,y+wh),rgb)
        back=row((16,20,24,28),32,72); front=row((22,28,34),14,38)
        for x,w,h in back:
            p.S(p.R(x,150-h,x+w,168),[A[0],A[1],(152,80,168)],lo=(3,0),hi=(0,1))
            if R.random()<.4: p.F(p.R(x+w//2,142-h,x+w//2+1,150-h),A[1],1)
            panes(x,w,h,5,8,2,3,YL[1],.5,front)
        for x,w,h in front: p.S(p.R(x,150-h,x+w,168),[(56,24,88),(72,32,104),(104,48,136)],lo=(3,0),hi=(0,1)); panes(x,w,h,6,8,2,3,(255,176,72),.55)
    if th==3:
        p.F(p.O(226,30,16),(255,248,184),-1); p.F(p.O(226,30,12),YL[1],-1); p.F(p.O(224,28,9),(255,224,96),-1); p.F(p.O(222,26,4.6),YL[2],-1)
        [cloud(p,x,y,k) for x,y,k in((108,30,1),(186,50,.7),(20,60,.6),(56,22,.7))]
        SE=(64,144,224); I=[(56,152,128),(96,192,128),(168,232,144)]
        for x,w,h in((150,46,20),(196,30,14)): m=p.O(x,101,w,h)&(p.Y<101); p.F(m,I[1],1); p.F(m&~p.sh(m,-4,-2),I[0]); p.F(p.O(x,102,w-6,h-4)&~p.O(x+4,105,w-4,h-3)&(p.Y<94),I[2])
        x=168; p.S(p.R(x-6,53,x+6,90),[(176,192,224),WT[1],WT[1]],lo=(3,0),hi=None); [p.F(p.R(x-6,y,x+6,y+8),RD[1]) for y in(61,77)]; [p.F(p.R(x+3,y,x+6,y+8),RD[0]) for y in(61,77)]; p.S(p.R(x-8,51,x+8,54),ST,lo=(0,1),hi=None); p.S(p.R(x-5,43,x+5,51),[YL[1],YL[2],YL[2]],lo=(3,0),hi=None); p.S(p.P((x-7,43),(x,36),(x+7,43)),RD,lo=(3,0),hi=None)
        p.F(p.R(0,101,256,168),SE,1); p.F(p.R(0,101,256,103),(176,232,255))
        for i,y in enumerate(range(108,168,8)):                            # little waves in even rows
            for x in range((i&1)*16,256,32): p.F(p.R(x,y,x+3,y+1)|p.R(x+3,y-1,x+7,y)|p.R(x+7,y,x+10,y+1),(152,216,255))
        for x,y in((40,113),(224,121)):
            p.S(p.P((x-14,y),(x+16,y),(x+10,y+6),(x-8,y+6)),RD,lo=(0,2),hi=(0,1)); p.F(p.R(x,y-26,x+1,y),OAK[0],1); p.S(p.P((x+2,y-24),(x+13,y-2),(x+2,y-2)),WT,lo=(2,0),hi=None); p.S(p.P((x-1,y-20),(x-10,y-2),(x-1,y-2)),YL,lo=(2,0),hi=None)
    if th==4:
        A=[(56,48,104),(80,72,144),(112,104,184)]; W=[(32,24,72),(44,36,88),(60,50,110),(76,64,132)]
        p.F(p.R(0,0,256,168),W[1],-1)
        for j,y in enumerate(range(0,168,12)):                             # a whole wall of stones; some catch the light
            for x in range(0,256,32):
                a=x+(j&1)*16; m=p.R(a+1,y+1,a+32,y+12); t=(a*5+j*7)%11
                if t<4: p.F(m,W[2],-1); p.F(p.R(a+1,y+1,a+32,y+2),W[3],-1)
                p.F(p.R(a,y,a+32,y+1)|p.R(a,y,a+1,y+12),W[0],-1)
        for x in(64,192):
            m=p.O(x,76,34,36)&(p.Y<76)|p.R(x-34,76,x+34,168); q=p.O(x,76,26,28)&(p.Y<76)|p.R(x-26,76,x+26,168); p.S(m,A,lo=(3,0),hi=(2,2)); p.F(q,(16,12,40),1)
            for k in range(1,9):                                           # the stones of the arch
                a=np.pi*k/9; c.tube([(x-27*np.cos(a),76-29*np.sin(a)),(x-33*np.cos(a),76-35*np.sin(a))],.5,[(36,28,80)])
            for y in range(88,150,12): p.F((p.R(x-34,y,x-26,y+1)|p.R(x+26,y,x+34,y+1)),(36,28,80))
            for dx,dy in((-9,20),(8,34)): [p.F(p.R(x+dx+e-1,76+dy-2,x+dx+e+1,76+dy+2),YL[1]) for e in(-3,3)]
        for x in(0,128): p.S(p.R(x-9,0,x+9,168),A,lo=(5,0),hi=(3,0)); [p.F(p.R(x-9,y,x+9,y+1),A[0]) for y in range(28,146,24)]; p.S(p.R(x-13,8,x+13,16),A,lo=(0,2),hi=(0,2)); p.S(p.R(x-11,16,x+11,19),A,lo=(0,1),hi=None); p.S(p.R(x-13,146,x+13,156),A,lo=(0,2),hi=(0,2))
    if th==5:
        for x,y in [(R.randrange(256),R.randrange(90)) for _ in range(46)]: p.F(p.R(x,y,x+1,y+1),(255,255,255),-1)
        def veil(a,b,f,ph,q,h):                  # northern lights: a hem of light with rays that thin out upwards
            y0=a+b*np.sin(p.X/256*2*np.pi*f+ph)+2*np.sin(p.X/256*2*np.pi*5+ph); d=y0-p.Y; r=6+3*np.sin(np.floor(p.X/4)*2.4)+2*np.sin(np.floor(p.X/4)*1.1)
            X_,Y_=np.floor(p.X).astype(int),np.floor(p.Y).astype(int); d=y0[:,(np.arange(p.X.shape[1])//4)*4]-np.floor(p.Y)
            p.F((d>=0)&(d<h*.4+r*.4),q[1],-1); p.F((d>=h*.4+r*.4)&(d<h+r)&((X_+Y_)%2==0),q[0],-1); p.F((d>=0)&(d<2),q[2],-1)
        veil(36,7,1,0,[(48,104,168),(72,160,184),(136,240,200)],12); veil(58,5,2,1.4,[(80,72,184),(104,112,216),(152,184,255)],8)
        p.F(p.O(206,36,18),(216,208,240),-1); p.F(p.O(206,36,15),(255,248,216),-1); [p.F(p.O(206+a,36+b,q),(232,220,192),-1) for a,b,q in((-5,-4,3),(5,3,4),(-3,7,2))]
        M=[(48,64,144),(88,112,192),(144,168,232)]
        for x,h in((30,72),(214,64),(120,90)):  # peaks with sides of one even step
            m=p.P((x-h,150),(x,150-h),(x+h,150)); p.F(m,M[1],1); p.F(m&p.P((x,150-h),(x+h,150),(x+h*.25,150),(x+h*.08,150-h*.4)),M[0]); q=round(h*.36); s=p.P((x,150-h),(x+q,150-h+q),(x-q,150-h+q)); y=150-h+q
            for k in range(-q,q,8): s&=~p.P((x+k,y+.1),(x+k+4,y-4),(x+k+8,y+.1))
            p.F(s,WT[1]); p.F(s&p.P((x,150-h),(x+h,150),(x+h*.25,150),(x+h*.08,150-h*.4)),WT[0])
        for i,x in enumerate(range(8,256,21)): pine(p,x,153,(.6,.8,.7,.95)[i%4],0,[(32,56,128),(48,88,152),(48,88,152)])
        p.F(p.R(0,152,256,168),(200,216,248),1)
    return c.done(False)
# ---------------------------------------------------------------- near layers: things stand at y = 134
ROOFS=[(6,78,18,1),(136,60,34,0),(204,92,10,1),(306,42,12,0),(352,64,30,1),(456,50,14,1)]
RH=lambda w:min(26,int(w*.3)//2*2)
CHIMNEYS={2:[(int(x+w*.68+5),134-h-RH(w)-17) for x,w,h,ch in ROOFS if ch],1:[(289,66)],5:[(136,66),(424,66)]}      # where smoke comes out
FLAME=0
def near(th,flame=0):
    global FLAME; FLAME=flame
    c=L(512,168,th); B=134; p=Pen(c)
    if th==0:
        W=[(136,64,48),(192,104,64),(232,152,96)]; DK=(80,32,48)
        p.F(p.R(0,B,512,168),W[0],1); p.S(p.R(0,B-1,512,B+3),W,lo=(0,1),hi=(0,1)); [p.F(p.R(x,B+4,x+1,168),(104,40,40)) for x in range(0,512,24)]
        def sofa(x):
            [p.S(p.R(x+a,B-4,x+a+5,B),OAK,lo=(1,0),hi=None) for a in(6,73)]; p.S(p.R(x+6,B-36,x+78,B-4),RD,lo=(0,2),hi=(0,2))
            for a in(10,32,54): p.S(p.R(x+a,B-32,x+a+20,B-15),[RD[1],(240,88,96),RD[2]],lo=(2,2),hi=(1,1)); p.F(p.R(x+a+9,B-25,x+a+11,B-23),RD[0])
            p.S(p.R(x+8,B-17,x+42,B-9),RD,lo=(0,2),hi=(0,2)); p.S(p.R(x+42,B-17,x+76,B-9),RD,lo=(0,2),hi=(0,2))
            for a in(5,79): p.S(p.O(x+a,B-20,7)|p.R(x+a-7,B-20,x+a+7,B-3),RD,lo=(3,0),hi=(2,2)); p.F(p.O(x+a,B-20,2),RD[0])
            p.S(p.R(x+18,B-29,x+31,B-17),YL,lo=(2,2),hi=(1,1)); p.F(p.R(x+22,B-25,x+27,B-24)|p.R(x+24,B-27,x+25,B-22),YL[0])
        def shelf(x):
            p.S(p.R(x,B-76,x+44,B),OAK,lo=(2,0),hi=(1,0)); p.S(p.R(x-2,B-79,x+46,B-75),OAK,lo=(0,1),hi=(0,1)); r=random.Random(x)
            for j,y in enumerate((B-72,B-49,B-26)):
                p.F(p.R(x+4,y,x+40,y+20),DK,1); q=x+5; n=0
                while q<=x+34:
                    w=r.choice((4,5)); h=r.choice((13,15,17)); k=r.choice((RD,GR,BL,YL))
                    if n==4+j%2: p.S(p.O(q+4,y+16,4)&(p.Y<y+20),[BL[0],BL[2],WT[1]],lo=(2,0)) if j%2 else p.S(p.R(q,y+11,q+7,y+20),YL,lo=(2,0)); q+=9; n+=1; continue       # a vase or a box between the books
                    p.S(p.R(q,y+20-h,q+w,y+20),k,lo=(1,0),hi=None); p.F(p.R(q,y+20-h+3,q+w-1,y+20-h+4),k[2]); q+=w+1; n+=1
        def flamp(x): p.S(p.R(x-1,B-52,x+1,B-2),YL,lo=(1,0),hi=None); p.S(p.O(x,B,8,4)&(p.Y<B),YL,lo=(3,0)); p.S(p.P((x-6,B-72),(x+6,B-72),(x+11,B-52),(x-11,B-52)),YL,lo=(5,0),hi=(3,0)); p.S(p.R(x-12,B-54,x+12,B-51),YL,lo=(5,0),hi=None)
        def plant(x):
            for a in(-60,-32,-8,20,48,70): c.tube([(x,B-14),(x+np.sin(np.radians(a))*13,B-32),(x+np.sin(np.radians(a))*24,B-28-np.cos(np.radians(a))*14)],[1.6,3.4,.6],GR,edge=.7)
            p.S(p.P((x-9,B-16),(x+9,B-16),(x+6,B),(x-6,B)),BR,lo=(4,0),hi=(2,0)); p.S(p.R(x-11,B-20,x+11,B-15),BR,lo=(0,2),hi=(0,1))
        def bowl(x):
            [p.S(p.R(x+a,B-20,x+a+4,B),OAK,lo=(1,0),hi=None) for a in(-20,16)]; p.S(p.R(x-23,B-24,x+23,B-19),OAK,lo=(0,2),hi=(0,1)); g=p.F((p.O(x,B-35,13,11)&(p.Y<B-24))|p.R(x-8,B-47,x+8,B-40),(208,240,255),1); w=p.O(x,B-35,12,10)&(p.Y<B-24)&(p.Y>B-39); p.F(w,(112,200,248)); p.F(p.R(x-9,B-39,x+9,B-38),WT[1]); p.F(w&p.R(x-13,B-28,x+13,B-24),YL[1])
            p.S(p.R(x-9,B-49,x+9,B-46),[(160,216,240),(232,248,255),WT[1]],lo=(0,1),hi=None); p.F(p.O(x+1,B-33,4,2.6)|p.P((x-2,B-33),(x-6,B-36),(x-6,B-30)),(255,136,48)); p.F(p.R(x+2,B-34,x+3,B-33),DK); p.F(p.R(x+6,B-29,x+7,B-25)|p.R(x+8,B-32,x+9,B-25),GR[1]); p.F(p.R(x-9,B-44,x-8,B-36),WT[1])
        def cattree(x):
            p.S(p.R(x-4,B-58,x+4,B),CR,lo=(3,0),hi=(1,0)); [p.F(p.R(x-4,y,x+4,y+1),CR[0]) for y in range(B-55,B,4)]; [p.S(p.R(a,y,b,y+5),BL,lo=(0,2),hi=(0,1)) for a,b,y in((x-20,x+20,B-5),(x-16,x+16,B-63),(x-22,x+4,B-34))]; p.F(p.R(x+11,B-58,x+12,B-46),WT[0],1); p.S(p.O(x+11.5,B-43,3.6),RD,lo=(1,1),hi=(1,1))
        def fire(x):
            p.S(p.R(x,B-54,x+64,B),BR,lo=(3,0),hi=(1,0))
            for j,y in enumerate(range(B-54,B,6)): p.F(p.R(x,y+5,x+64,y+6),BR[0]); [p.F(p.R(a,y,a+1,y+6),BR[0]) for a in range(x+6+(j&1)*6,x+64,12)]
            m=p.O(x+32,B-24,20,16)&(p.Y<B-24)|p.R(x+12,B-24,x+52,B); p.F(m|p.sh(m,-3,0)|p.sh(m,3,0)|p.sh(m,0,-3),ST[1],1); p.F(m,(56,24,48),1)
            for u,(a,h,w) in enumerate(((21,15,6),(43,15,6),(32,23,8))):                # three tongues of fire that sway and leap, one picture after the other
                t=(FLAME/4+u*.31)*2*np.pi; d=2.6*np.sin(t); e=3*np.cos(t)
                for q,z,col in((1,1,(255,120,32)),(.56,.55,YL[1])): W_,H_=w*z,(h+e)*q; p.F(p.P((x+a+d*q,B-4-H_),(x+a+W_*.55+d*q*.5,B-4-H_*.62),(x+a+W_,B-4-H_*.3),(x+a+W_-2,B-3),(x+a-W_+2,B-3),(x+a-W_,B-4-H_*.3),(x+a-W_*.55+d*q*.5,B-4-H_*.62)),col,1 if q==1 else 0)
            p.S(p.R(x+16,B-5,x+48,B),OAK,lo=(0,2),hi=(0,1)); p.S(p.R(x-5,B-61,x+69,B-54),OAK,lo=(0,2),hi=(0,2))
            p.S(p.O(x+32,B-68,8)&(p.Y<B-61),OAK,lo=(2,0),hi=(1,1)); p.F(p.O(x+32,B-68,5),WT[1],1); p.F(p.R(x+32,B-72,x+33,B-67)|p.R(x+32,B-68,x+35,B-67),DK)
            for a in(8,55): p.S(p.R(x+a,B-71,x+a+3,B-61),CR,lo=(1,0),hi=None); p.F(p.P((x+a+1.5,B-78),(x+a+3.5,B-74),(x+a+1.5,B-72),(x+a-.5,B-74)),YL[1],1)
        def tv(x):
            p.S(p.R(x,B-16,x+56,B),OAK,lo=(2,0),hi=(0,1)); [p.S(p.R(x+a,B-12,x+a+24,B-3),[OAK[0],OAK[2],(255,192,136)],lo=(1,1),hi=None) for a in(3,29)]; [p.F(p.R(x+a,B-9,x+a+4,B-7),OAK[0]) for a in(13,39)]
            for u in(-1,1): p.F(p.P((x+28+u*2,B-52),(x+28+u*14,B-64),(x+28+u*16,B-64),(x+28+u*4,B-52)),ST[1],1)
            p.S(p.R(x+4,B-52,x+52,B-17),[(88,40,72),(136,64,96),(184,104,128)],lo=(2,2),hi=(1,1)); g=p.F(p.R(x+8,B-48,x+40,B-21),BL[1],1); p.F(p.R(x+8,B-28,x+40,B-21),BL[0]); p.F(p.O(x+25,B-36,7,4.6)|p.P((x+20,B-36),(x+14,B-41),(x+14,B-31)),(255,136,48)); p.F(p.R(x+28,B-38,x+30,B-36),DK); p.F(p.R(x+10,B-46,x+16,B-45)|p.R(x+10,B-46,x+11,B-40),WT[1])
            [p.S(p.O(x+46,B-44+k*8,2.4),YL,lo=(1,1),hi=None) for k in(0,1)]; [p.F(p.R(x+43,B-29+k*3,x+49,B-28+k*3),(88,40,72)) for k in(0,1,2)]
        sofa(14); flamp(114); shelf(134); plant(206); bowl(256); cattree(312); fire(342); tv(424); plant(498)
    if th==1:
        def fence(x0,x1):
            for y in(B-21,B-9): p.S(p.R(x0,y,x1,y+4),WT,lo=(0,2),hi=None)
            for x in range(x0+2,x1-6,12): p.S(p.P((x,B+2),(x,B-26),(x+4,B-30),(x+8,B-26),(x+8,B+2)),WT,lo=(3,0),hi=None)
        def sunflower(x,h):
            p.S(p.R(x-1,B-h,x+1,B),GR,lo=(1,0),hi=None); [p.S(p.P((x+s,B-h//3),(x+s*5,B-h//3-4),(x+s*10,B-h//3-4),(x+s*5,B-h//3+1)),GR,lo=(0,1),hi=None) for s in(-1,1)]
            m=np.logical_or.reduce([p.O(x+np.cos(a)*7,B-h+np.sin(a)*7,3.5) for a in np.arange(8)*np.pi/4]); p.S(m,YL,lo=(1,1),hi=(1,1)); [p.F(p.O(x+np.cos(a)*7.4,B-h+np.sin(a)*7.4,1.2),YL[2]) for a in np.arange(8)*np.pi/4]; m=p.S(p.O(x,B-h,5.6),OAK,lo=(1,1),hi=None); p.F(m&((np.floor(p.X)+np.floor(p.Y))%3==0),OAK[0])
        fence(0,132); bush(p,24,B+1,1.0); sunflower(60,42); sunflower(76,32); sunflower(92,47); tree(p,164,B+1,1.4); bush(p,204,B+1,1.0); fence(228,344); house(p,244,B+1,64,32,CR,RD,0,0,BL,chim=284); sunflower(326,40); bush(p,358,B+1,.8); tree(p,398,B+1,1.1); tree(p,436,B+1,1.5); bush(p,476,B+1,1.1); fence(500,516)
        m=p.R(0,B+1,512,168)
        for x in range(0,512,16): m|=p.O(x+8,B+1,8.4,5)
        p.F(m,(56,168,72),1); p.F(m&(p.Y<B+3),(104,208,88)); [p.F(p.O(x+7,B+1,5,3)&(p.Y<B+1),GR[2]) for x in range(0,512,16)]
        for j,y in enumerate((B+9,B+17,B+25)): [p.F(p.R(x,y,x+1,y+3)|p.R(x+2,y-1,x+3,y+3)|p.R(x+4,y,x+5,y+3),(40,136,64)) for x in range(6+(j&1)*16,512,32)]
    if th==2:
        P=[(56,24,96),(88,40,120),(128,64,152)]; T=[(88,24,80),(136,40,96),(184,72,112)]
        def rf(x,w,h,ch=1):
            r=RH(w)
            if ch: a=int(x+w*.68); p.S(p.R(a,B-h-r-14,a+10,B-h-4),T,lo=(3,0),hi=(1,0)); [p.F(p.R(a,y,a+10,y+1),T[0]) for y in range(B-h-r-9,B-h-6,5)]; p.S(p.R(a-2,B-h-r-17,a+12,B-h-r-13),P,lo=(0,1),hi=(0,1))
            p.S(p.R(x,B-h,x+w,168),P,lo=(6,0),hi=(2,0)); p.F(p.R(x,B-h,x+w,B-h+4),P[0]); l,q=x-6,x+w+6; b=B-h+1; m=p.S(p.P((l,b),(l+r,b-r),(q-r,b-r),(q,b)),T,lo=(0,2),hi=(0,2)); tiles(p,m,l,q,b-r,b-2,T[0])
            n=int((w-10)//18); a0=x+(w-(n*18-8))//2
            for j in range(n): a=a0+j*18; p.F(p.R(a-1,B-h+9,a+11,B-h+24),P[0],1); g=p.F(p.R(a,B-h+10,a+10,B-h+23),YL[1]); p.F(g&p.R(a,B-h+19,a+10,B-h+23),(248,152,40)); p.F(p.R(a+4,B-h+10,a+6,B-h+23)|p.R(a,B-h+16,a+10,B-h+17),P[0]); p.S(p.R(a-2,B-h+24,a+12,B-h+26),P,lo=(0,1),hi=(0,1))
        def tank(x):
            for a in(-12,10): p.S(p.R(x+a,B-34,x+a+2,B+20),P,lo=(1,0),hi=None)
            for s in(-1,1): p.F(p.P((x-s*11,B-10),(x+s*11,B-32),(x+s*11,B-30),(x-s*11,B-8)),P[1],1)
            p.S(p.R(x-13,B-12,x+13,B-9),P,lo=(0,1),hi=None); p.S(p.R(x-15,B-62,x+15,B-34),OAK,lo=(8,0),hi=(4,0)); [p.F(p.R(x+a,B-62,x+a+1,B-34),OAK[0]) for a in(-9,-3,3,9)]; [p.S(p.R(x-15,B-y,x+15,B-y+2),P,lo=(8,0),hi=None) for y in(57,41)]; p.S(p.P((x-18,B-62),(x,B-80),(x+18,B-62)),T,lo=(8,0),hi=(1,1)); p.S(p.R(x-17,B-36,x+17,B-33),P,lo=(0,1),hi=None)
        for q in ROOFS[:3]: rf(*q)
        tank(111); p.S(p.R(319,B-54,321,B),P,lo=(1,0),hi=None); [p.S(p.R(320-w,B-y,320+w,B-y+2),P,lo=(0,1),hi=None) for w,y in((12,52),(9,45),(12,38))]; rf(*ROOFS[3]); rf(*ROOFS[4]); tank(438); rf(*ROOFS[5])
        p.F(p.R(0,B+18,512,168),P[0],1)
    if th==3:
        W=[(136,80,64),(192,128,88),(232,176,120)]
        def boat(x,r):
            p.S(p.R(x-1,B-88,x+2,B-18),OAK,lo=(1,0),hi=None); m=p.S(p.P((x+4,B-82),(x+32,B-26),(x+4,B-26)),WT,lo=(3,0),hi=None); [p.F(m&p.R(x,y,x+40,y+1),WT[0]) for y in(B-62,B-44)]; m=p.S(p.P((x-3,B-68),(x-24,B-26),(x-3,B-26)),r,lo=(3,0),hi=(1,1)); p.F(m&p.R(x-30,B-44,x,B-38),r[2])
            p.S(p.P((x-3,B-88),(x-15,B-84),(x-3,B-80)),RD,lo=(0,2),hi=None); h=p.S(p.P((x-34,B-18),(x+38,B-18),(x+28,B+2),(x-24,B+2)),r,lo=(0,5),hi=None); p.S(p.R(x-37,B-22,x+41,B-17),WT,lo=(0,2),hi=None); [(p.F(p.O(x+a,B-9,3.4),WT[0],1),p.F(p.O(x+a,B-9,2.4),YL[1],1)) for a in(-14,2,18)]
        def stack(x): [crate(p,x+a,B-b,W) for a,b in((0,0),(19,0),(10,19))]
        def drum(x,r): p.S(p.R(x,B-24,x+17,B),r,lo=(6,0),hi=(3,0)); [p.S(p.R(x-1,B-y,x+18,B-y+3),r,lo=(6,0),hi=(3,0)) for y in(25,14,3)]
        def crane(x):
            p.F(p.R(x-28,B-92,x-27,B-60),ST[0],1); p.F((p.O(x-27.5,B-55,5)&~p.O(x-27.5,B-55,2.6)&~p.R(x-34,B-56,x-28,B-50))|p.R(x-29,B-62,x-26,B-58),ST[1],1)
            p.S(p.R(x,B-92,x+16,B),YL,lo=(3,0),hi=(1,0)); g=p.R(x+3,B-88,x+13,B-4); u=p.X-x; [p.F(p.R(x+2,y,x+14,y+14),OAK[0],1) for y in range(B-88,B-10,17)]
            for y in range(B-88,B-10,17): q=p.R(x+2,y,x+14,y+14); d=(p.X-x-2)*14/12; p.F(q&((abs(d-(p.Y-y))<1.5)|(abs(14-d-(p.Y-y))<1.5)),YL[1])
            p.S(p.R(x-34,B-100,x+32,B-92),YL,lo=(0,3),hi=(0,2)); [p.F(p.R(a,B-99,a+4,B-93),OAK[0]) for a in range(x-30,x+30,8)]; p.S(p.R(x+18,B-92,x+32,B-80),ST,lo=(5,0),hi=(2,0)); p.S(p.R(x-3,B-106,x+19,B-90),[BL[0],BL[1],BL[2]],lo=(4,0),hi=(2,1)); p.F(p.R(x+1,B-103,x+10,B-96),(200,240,255),1)
        boat(52,BL); stack(100); house(p,152,B+1,60,32,[(40,112,152),(80,168,208),(136,208,232)],RD,0,0,OAK); drum(222,BL); drum(242,RD); crane(298); stack(330); boat(420,GR); drum(472,YL); stack(490)
        x=182; p.S(p.R(x-8,B-46,x+8,B-36),WT,lo=(0,1),hi=None); p.F(p.O(x+1,B-41,4,2.4)|p.P((x-2,B-41),(x-6,B-44),(x-6,B-38)),RD[1])
        p.F(p.R(0,B,512,B+8),W[1],1); p.F(p.R(0,B,512,B+2),W[2]); p.F(p.R(0,B+6,512,B+8),W[0]); [p.F(p.R(x,B,x+1,B+8),W[0]) for x in range(0,512,16)]; [p.S(p.R(x,B+9,x+8,168),W,lo=(3,0),hi=(2,0)) for x in range(4,512,32)]
    if th==4:
        W=[(96,48,72),(144,80,80),(192,120,96)]; S=[(64,56,112),(96,88,152),(144,136,200)]; M=[(48,104,112),(80,152,144),(144,208,184)]
        def vp(x,y0,y1): p.S(p.R(x-4,y0,x+4,y1),M,lo=(3,0),hi=(2,0)); [p.S(p.R(x-6,y,x+6,y+5),M,lo=(4,0),hi=(2,0)) for y in(y0,y1-5) if 0<y<B]
        def hp(x0,x1,y): p.S(p.R(x0,y-4,x1,y+4),M,lo=(0,3),hi=(0,2)); [p.S(p.R(x,y-6,x+5,y+6),M,lo=(0,4),hi=(0,2)) for x in(x0,x1-5)]
        def knee(x,y): p.S(p.O(x,y,7),M,lo=(2,2),hi=(2,2))
        def rack(x):                               # shelves with bottles and jars that stand up
            p.S(p.R(x,B-58,x+58,B),W,lo=(2,0),hi=(1,1)); r=random.Random(x)
            for j,y in enumerate((B-54,B-36,B-18)):
                p.F(p.R(x+4,y,x+54,y+15),(40,24,56),1); p.F(p.R(x+2,y+15,x+56,y+16),W[2])
                for i in range(5):
                    a=x+6+i*10; k=(GR,RD,BL)[(i*2+j)%3]
                    if (i+j)%3: p.S(p.R(a+1,y+6,a+7,y+15),k,lo=(2,0),hi=(1,0)); p.F(p.R(a+3,y+2,a+5,y+6),k[1]); p.F(p.R(a+3,y+1,a+5,y+2),YL[1]); p.F(p.R(a+2,y+9,a+6,y+12),CR[1])
                    else: p.S(p.R(a,y+7,a+8,y+15),CR,lo=(2,0),hi=(1,0)); p.F(p.R(a+1,y+5,a+7,y+7),W[2]); p.F(p.R(a+2,y+10,a+6,y+12),k[1])
        def lant(x): p.F(p.R(x,0,x+1,36),S[1],1); p.S(p.R(x-5,42,x+6,54),[YL[1],YL[2],YL[2]],lo=(3,0),hi=None); p.S(p.P((x-8,42),(x-1,35),(x+2,35),(x+9,42)),S,lo=(4,0),hi=(1,1)); p.S(p.R(x-7,54,x+8,57),S,lo=(0,1),hi=None)
        def web(x,s): [c.tube([(x,0),(x+s*30*np.cos(a),30*np.sin(a))],.35,[S[2]]) for a in(.1,.5,.9,1.3)]; [c.tube([(x+s*q*np.cos(a),q*np.sin(a)) for a in(.1,.5,.9,1.3)],.35,[S[2]]) for q in(9,18,26)]
        vp(74,-2,84); vp(118,84,B); hp(80,112,84); knee(74,84); knee(118,84); cask(p,18,B,W,S); cask(p,46,B,W,S); cask(p,32,B-23,W,S); lant(150); rack(168); web(256,1); barrel(p,254,B,W,S)
        x=282; vp(306,-2,B-40); p.S(p.R(x,B-38,x+48,B),S,lo=(4,0),hi=(2,2)); p.S(p.R(x-3,B-42,x+51,B-37),S,lo=(0,2),hi=(0,1)); p.F(p.O(306,B-18,12),S[0],1); p.F(p.O(306,B-18,10),(136,32,40),1); m=p.O(306,B-18,10); [(p.F(m&p.P((306+a_+2*np.sin((FLAME/4+i_*.3)*6.283),B-24-h_-3*np.cos((FLAME/4+i_*.3)*6.283)),(306+a_+w_,B-13),(306+a_+w_,B-7),(306+a_-w_,B-7),(306+a_-w_,B-13)),(255,104,40)),p.F(m&p.P((306+a_+np.sin((FLAME/4+i_*.3)*6.283),B-17-h_/2),(306+a_+w_*.6,B-11),(306+a_+w_*.6,B-7),(306+a_-w_*.6,B-7),(306+a_-w_*.6,B-11)),YL[1])) for i_,(a_,h_,w_) in enumerate(((-5,0,4),(5,0,4),(0,2,5)))]; [p.F(p.R(a,B-29,a+2,B-7),S[0]) for a in(299,305,311)]; [p.F(p.R(a,b,a+2,b+2),S[2]) for a in(285,325) for b in(B-34,B-5)]
        lant(356); rack(376); web(512,-1); vp(440,-2,46); hp(446,508,46); knee(440,46); vp(514,46,B); knee(514,46); cask(p,454,B,W,S); cask(p,482,B,W,S); cask(p,468,B-23,W,S)
        p.F(p.R(0,B,512,168),(40,32,80),1); p.S(p.R(0,B-1,512,B+5),S,lo=(0,2),hi=(0,1)); [p.F(p.R(x,B,x+1,B+5),S[0]) for x in range(0,512,20)]
    if th==5:
        for x,k in((20,1.9),(60,1.4),(182,1.4),(294,2.0),(334,1.3),(458,1.7),(494,1.4)): pine(p,x,B+3,k)
        house(p,88,B+2,62,30,OAK,RD,1,1,BR,1,chim=131); house(p,206,B+2,54,26,[(120,64,104),(168,96,136),(208,144,176)],BL,1,1,OAK,1); house(p,378,B+2,62,30,OAK,GR,1,1,BR,1,chim=419)
        lamp(p,166,B+1,42); lamp(p,364,B+1,42); lamp(p,274,B+1,42)
        x=350; p.S(p.O(x,B-7,10,9),WT,lo=(2,2),hi=None); p.S(p.O(x,B-21,7.6,7),WT,lo=(2,2),hi=None); p.S(p.R(x-4,B-37,x+4,B-28),PU,lo=(2,0),hi=(1,0)); p.S(p.R(x-7,B-29,x+7,B-26),PU,lo=(0,1),hi=None); [p.F(p.R(x+a,B-23,x+a+1,B-21),(40,24,64)) for a in(-3,2)]; p.S(p.P((x,B-21),(x+7,B-19),(x,B-17)),[(208,88,24),(255,136,48),(255,136,48)],lo=(0,1),hi=None); p.S(p.R(x-7,B-15,x+7,B-12)|p.R(x+2,B-13,x+6,B-6),RD,lo=(2,0),hi=None); [p.F(p.R(x-1,B-8+k*4,x+1,B-6+k*4),(40,24,64)) for k in(0,1)]
        m=p.R(0,B+2,512,168)
        for x in range(0,512,32): m|=p.O(x+16,B+3,16.4,5)
        p.F(m,(208,228,255),1); p.F(m&(p.Y<B+4),WT[1])
        for j,y in enumerate((B+12,B+20)): [p.F(p.R(x,y,x+7,y+1)|p.R(x+2,y+1,x+5,y+2),(168,196,240)) for x in range(8+(j&1)*16,512,32)]
    return c.done(False)
def hall():
    """the Rat King's throne hall, 256 x 168 in full colour: stained glass, his throne on its steps, pillars, banners, candles, and the green goo below"""
    from clay import Toon,turn
    c=Toon(256,168,(20,14,44)); X=124; NV=[(24,32,72),(34,46,98),(46,62,124),(64,84,156)]; GO=[(136,68,16),(208,128,24),(252,192,48),(255,240,144)]; RB=[(96,12,44),(152,24,56),(216,48,64),(255,112,96)]; MB=[(96,88,144),(152,144,200),(208,204,240),(248,248,255)]; q4=lambda r:[r[0],r[1],r[2],r[2],r[3]]
    box=lambda x0,y0,x1,y1,r,**k:c.draw([(x0,y0,1),(x1,y0,1),(x1,y1,1),(x0,y1,1)],r if len(r)==5 else [r[0]]*5,**{**dict(k=1,edge=1),**k}); fl=dict(edge=0,light=0)
    box(-6,-6,262,174,[NV[1]],**fl)
    for y in range(-4,150,14):                                                          # big stones
        for x in range(-28,262,28):
            u=x+(y//14%2)*14; t=(u*7+y*3)%5; box(u+1,y+1,u+27,y+13,[NV[2] if t<2 else NV[1]],**fl); box(u+1,y+1,u+27,y+2,[NV[3] if t<2 else NV[2]],**fl); box(u,y,u+28,y+1,[NV[0]],**fl); box(u,y,u+1,y+14,[NV[0]],**fl)
    def arch(x,y0,y1,w): return [(x-w,y1,1),(x-w,y0+w,1)]+[(x-w*np.cos(a),y0+w-w*1.1*np.sin(a),1) for a in np.linspace(.15,np.pi-.15,17)]+[(x+w,y0+w,1),(x+w,y1,1)]
    # the great window
    c.draw(arch(X,10,92,37),q4(MB),k=1.6,edge=1); m=c.draw(arch(X,15,88,31.5),[(24,40,112)]*5,edge=1,light=0); GL=[(40,88,200),(64,152,232),(144,56,184),(216,64,112),(32,152,144),(88,208,152)]
    for k in range(12):                                                                 # rays of coloured glass from the middle
        a0,a1=[2*np.pi*(k+u)/12-.26 for u in(0,1)]; c.draw([(X,50,1),(X+70*np.cos(a0),50+70*np.sin(a0),1),(X+70*np.cos(a1),50+70*np.sin(a1),1)],[GL[k%6]]*5,clip=m,edge=1,light=0)
    c.oval(X,50,19,19,q4(GO),k=1.4,edge=1); c.oval(X,50,16,16,[(72,20,96)]*5,edge=1,light=0)
    G2=[GO[1],GO[1],GO[2],GO[3],GO[3]]                                                 # his own face in the middle, with its crown
    for u in(-1,1): c.oval(X+u*8.4,45.4,4.6,4.8,G2,edge=1); c.oval(X+u*8.4,45.8,2.4,2.6,[RB[2]]*5,light=0)
    c.draw([(X-8,48),(X,42.6),(X+8,48),(X+5,56),(X,61.4),(X-5,56)],G2,k=1,edge=1); [c.oval(X+u*3.4,51,1.3,1.6,[(20,14,44)]*5,light=0) for u in(-1,1)]; c.oval(X,59.6,1.7,1.4,[RB[2]]*5,edge=1,light=0); c.draw([(X-7,45,1),(X-8.6,36.6,1),(X-3.6,40.4,1),(X,34.6,1),(X+3.6,40.4,1),(X+8.6,36.6,1),(X+7,45,1)],q4(RB),k=.8,edge=1)
    # banners with a piece of cheese
    for x in(27,221):
        box(x-17,24,x+17,28,q4(GO)); [c.oval(x+u*18,26,2.6,2.6,q4(GO),edge=1) for u in(-1,1)]
        c.draw([(x-14,28,1),(x+14,28,1),(x+14,84,1),(x+7,78,1),(x,90,1),(x-7,78,1),(x-14,84,1)],q4(RB),k=1.6,edge=1); c.draw([(x-11,29,1),(x-9.4,29,1),(x-9.4,76,1),(x-11,77.6,1)],[GO[1]]*5,light=0); c.draw([(x+9.4,29,1),(x+11,29,1),(x+11,77.6,1),(x+9.4,76,1)],[GO[1]]*5,light=0)
        c.draw([(x-8,56,1),(x+5,45,1),(x+8,55,1)],[GO[3]]*5,edge=1,light=0); c.draw([(x-8,56,1),(x+8,55,1),(x+8,64,1),(x-8,65,1)],[GO[1],GO[1],GO[2],GO[2],GO[2]],k=1,edge=1,light=0); [c.oval(x+u,v,r,r,[GO[0]]*5,light=0) for u,v,r in((-3.6,60.4,1.7),(3.4,58.8,1.3),(1,62.6,1))]
    # the floor: a balcony of marble with checks that run to the middle
    box(-6,122,262,142,[(56,36,96)],k=0,light=0); Y=[122,126,131,137,142]
    for j in range(4):
        for i in range(-14,14):
            if (i+j)%2: a=lambda v,y:X+v*(12+(y-122)*.42); y0,y1=Y[j],Y[j+1]; c.draw([(a(i,y0),y0,1),(a(i+1,y0),y0,1),(a(i+1,y1),y1,1),(a(i,y1),y1,1)],[(104,72,152)]*5,**fl)
    # pillars, with a garland of red cloth between them
    for s_ in(-1,1):
        x0=X+s_*62; x1=X+s_*140; c.draw([(x0,12),((x0+x1)/2,34),(x1,12),(x1,20),((x0+x1)/2,46),(x0,20)],q4(RB),k=1.8,edge=1)
        c.draw([(X+s_*62,10),(X+s_*50,24),(X+s_*40,10),(X+s_*40,16),(X+s_*50,34),(X+s_*62,20)],q4(RB),k=1.4,edge=1)
    for x in(62,186):
        box(x-9,14,x+9,120,q4(MB),k=2.4); [c.ink([(x+u,20),(x+u,112)],MB[0],.45) for u in(-3.6,1.6)]
        box(x-13,8,x+13,14,q4(GO)); c.draw([(x-11,14,1),(x+11,14,1),(x+9,21,1),(x-9,21,1)],q4(GO),k=1,edge=1); box(x-15,-6,x+15,8,q4(MB),k=1.6)
        box(x-11,110,x+11,117,q4(GO)); box(x-14,117,x+14,125,q4(MB),k=1.4); [c.oval(x+u,17.4,1.4,1.4,[RB[2]]*5,light=0) for u in(-5,0,5)]
    # the throne on its three steps, a carpet down the middle
    for k in range(3): box(X-26-k*8,112+k*5,X+26+k*8,118+k*5,q4(MB),k=1.2)
    c.draw([(X-11,112,1),(X+11,112,1),(X+20,142,1),(X-20,142,1)],[RB[1],RB[1],RB[2],RB[2],RB[2]],k=1.4,edge=1,light=0); [c.ink([(X+u*9,112),(X+u*17.2,142)],GO[2],.6) for u in(-1,1)]; [c.ink([(X-11.4-k*3,117+k*5),(X+11.4+k*3,117+k*5)],RB[0],.5) for k in(0,1,2)]
    c.draw([(X-15,112,1),(X-15,76,1),(X-12,67),(X,62),(X+12,67),(X+15,76,1),(X+15,112,1)],q4(GO),k=1.6,edge=1); mm=c.draw([(X-10.6,104,1),(X-10.6,78,1),(X-8,72),(X,68.6),(X+8,72),(X+10.6,78,1),(X+10.6,104,1)],q4(RB),k=1.6,edge=1)
    [c.oval(X+u,v,1.1,1.1,[GO[2]]*5,light=0) for u,v in((0,76),(-5,82),(5,82),(0,88),(-5,94),(5,94))]
    for u in(-1,1): c.oval(X+u*15,68,3,3,q4(GO),edge=1); box(X+u*17-3.4,92,X+u*17+3.4,112,q4(GO)); c.oval(X+u*17,91,4.6,3.6,q4(GO),k=1,edge=1)
    c.draw([(X-12,99,1),(X+12,99,1),(X+13,106,1),(X-13,106,1)],q4(RB),k=1.2,edge=1); box(X-13.4,106,X+13.4,112,q4(GO)); c.draw([(X-7,64,1),(X-9,54,1),(X-3.4,58.6,1),(X,51.6,1),(X+3.4,58.6,1),(X+9,54,1),(X+7,64,1)],q4(GO),k=1.2,edge=1); c.oval(X,60.8,1.8,1.7,q4(RB),edge=1)
    # candles on tall golden stands
    for x in(88,160,34,214):
        b=126; c.draw([(x-7,b,1),(x-1,b-5,1),(x+1,b-5,1),(x+7,b,1)],q4(GO),edge=1); box(x-1,92,x+1,b-4,[GO[2]]); c.ink([(x-9,90),(x-7,96),(x,97),(x+7,96),(x+9,90)],GO[2],1.1); c.ink([(x-9,90.6),(x-6.4,97),(x,98.2),(x+6.4,97),(x+9,90.6)],GO[0],.4)
        for u,v in((-9,90),(0,88),(9,90)): box(x+u-1.6,v-8,x+u+1.6,v,[MB[3]]); c.draw([(x+u,v-16),(x+u+2.4,v-10.6),(x+u,v-8),(x+u-2.4,v-10.6)],[(255,120,32),(255,120,32),(255,216,64),(255,216,64),(255,216,64)],k=.8,edge=1,light=0); c.oval(x+u,v-10.4,1,1.5,[(255,252,216)]*5,light=0)
    # the front of the balcony, and the goo that runs down it
    box(-6,142,262,148,q4(GO),k=1.4); [c.oval(x,145,1.5,1.5,q4(RB),edge=1) for x in range(4,256,24)]; box(-6,148,262,176,[(30,24,64)],light=0)
    for x in range(-12,262,24): box(x,149,x+22,157,[(48,40,96)],k=1,light=0); box(x+12,159,x+34,170,[(48,40,96)],k=1,light=0)
    SL=[(16,96,56),(40,160,56),(112,224,72),(208,255,136)]
    for x,l,w in((18,11,5),(52,16,6),(84,8,4.4),(108,15,5.4),(142,10,5),(170,17,6),(204,9,4.6),(232,14,5.6)): c.draw([(x-w*1.7,147.6),(x+w*1.7,147.6),(x+w*.7,151),(x+w*.62,148+l),(x,151+l),(x-w*.62,148+l),(x-w*.7,151)],q4(SL),k=1,edge=1)
    o=c.low()[6:174,6:262]; return np.array([(20,14,44)]+list(c.pal)[0:])[o] if 0 else np.array([(0,0,0)]+list(c.pal))[o]
def job(a): return far(a[1]) if a[0] else near(*a[1:])
LIT=(0,4)                                      # the rooms where a fire burns in the near layer: four pictures of it
def layers():
    from multiprocessing import Pool
    J=[(1,t) for t in range(6)]+[(0,t) for t in range(6)]+[(0,t,f) for t in LIT for f in(1,2,3)]
    with Pool(4) as p: R=p.map(job,J,1)
    from clay import merge
    N=[limit(*merge([R[k] for k,j in enumerate(J) if j[0]==0 and j[1]==t])) for t in range(6)]
    return [(limit([R[t][0]],R[t][1]),N[t]) for t in range(6)]
def sky(th):
    S=np.array(SKY[th],float); t=np.linspace(0,len(S)-1,168); i=np.minimum(t.astype(int),len(S)-2); return S[i]+(S[i+1]-S[i])*(t-i)[:,None]
if __name__=='__main__':
    import sys
    if sys.argv[1]=='hall':
        from PIL import Image
        Image.fromarray(hall().astype(np.uint8)).resize((1024,672),0).save(sys.argv[2]); sys.exit()
    from PIL import Image
    W=np.zeros((168*6,512,3),np.uint8)
    for t,((A,p),(B,q)) in enumerate(layers()):
        v=np.repeat(sky(t)[:,None],512,1); a=np.tile(A[0],(1,2)); v=np.where(a[...,None]>0,np.array([(0,0,0)]+p)[a],v); b=B[0]; v=np.where(b[...,None]>0,np.array([(0,0,0)]+q)[b],v); W[t*168:t*168+168]=v; print(t,len(p),len(q))
    Image.fromarray(W).resize((1024,2016),0).save(sys.argv[1])
