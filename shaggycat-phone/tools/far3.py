"""What lies behind the stages of New Shaggy Cat on the modern phones: real places, built like the courses of Shaggy Cat 3D, with light that bounces.
   Each place is PER blocks wide and joins on to itself. python3 far3.py [themes]   (6: the hall of the Rat King)
   writes modern/new/b{t}.bin (shape), b{t}_{k}.tx (light) and modern/gen_new/far3.h (what stands where)"""
import build_mod3 as Q,sys,os,pickle,struct,time,inspect,math,hashlib
import numpy as np
from math import sin,cos,pi
C,B,MO,phone,world3=Q.C,Q.B,Q.MO,Q.phone,Q.world3
World=world3.World; PER=96
import courses3 as K3, courses as KD
OUT=Q.H+'/../modern/new/'; GEN=Q.H+'/../modern/gen_new/'; TMP=Q.TMP
def floor_(z): return 1.15+(z+3)*.168                                              # sinks away from us, so that the way stays clear above it
class Far(World):
    def __init__(s,name,theme,mats,**k): super().__init__(name,theme,mats,**k); s.items=[]; s.glow=[]; s.veil=[]; s.wet=None
    def add(s,m,x,z,y=None,size=1.,yaw=0): s.items.append([m,x%PER,floor_(z) if y is None else y,z,yaw,size])
def noise(seed,n=5,base=2):
    r=np.random.RandomState(seed); L=[(r.randint(1,base+i*2+2),r.uniform(-.09,.09)*(1+i*.6),r.uniform(0,2*pi),1/(1+i*.75)) for i in range(n)]; t=sum(a for *_,a in L)
    return lambda x,z:sum(a*sin(2*pi*k*x/PER+q*z+p) for k,q,p,a in L)/t
def nrm3(f,x,z,e=.35): n=np.array([f(x-e,z)-f(x+e,z),2*e,f(x,z-e)-f(x,z+e)]); return n/np.linalg.norm(n)
def rows(a,b,s0,s1):
    """from a (near) to b (far), the steps grow"""
    L=[a]
    while L[-1]>b: L.append(L[-1]-(s0+(s1-s0)*(a-L[-1])/(a-b)))
    L=np.array(L); return a+(L-a)*(b-a)/(L[-1]-a)
def sheet(w,f,X,Z,mat):
    P=[[(x,f(x,z),z) for x in X] for z in Z]; N=[[nrm3(f,x,z) for x in X] for z in Z]
    for j in range(len(Z)-1):
        for i in range(len(X)-1):
            m=mat((X[i]+X[i+1])/2,(Z[j]+Z[j+1])/2)
            if m is None: continue
            V=[P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]]; M=[N[j][i],N[j][i+1],N[j+1][i+1],N[j+1][i]]
            for T in(((0,1,2),(0,2,3)) if (i+j)%2 else ((0,1,3),(1,2,3))): w.quad([V[k] for k in T],m,solid=False,uv=[((V[k][0]*16,V[k][2]*16) if m[:4]!='rock' else (V[k][0]*32/3,-V[k][1]*32/3-V[k][2]*4)) for k in T],ns=[M[k] for k in T],cut=99)
def ribbon(w,f,line,r,mat,up=.09,st=.8):
    """a way over the hills: line(t) -> x,z for t 0..1"""
    L=[np.array(line(t)) for t in np.linspace(0,1,400)]; o=[L[0]]
    for p in L[1:]:
        if np.linalg.norm(p-o[-1])>=st: o.append(p)
    o.append(L[-1]); S=[]; d=0
    for i,p in enumerate(o):
        t=o[min(i+1,len(o)-1)]-o[max(i-1,0)]; t=t/np.linalg.norm(t); n=np.array([-t[1],t[0]]); d+=np.linalg.norm(p-o[i-1]) if i else 0; k=r*(1+.10*sin(d*1.1)+.07*sin(d*2.7)); S.append([((p+n*q*k)[0],f(*(p+n*q*k))+up*(1 if q==0 else .35),(p+n*q*k)[1]) for q in(-1,0,1)]+[d*16])
    for a,b in zip(S,S[1:]):
        for i in(0,1):
            P=[a[i],a[i+1],b[i+1],b[i]]; uv=[(i*32,a[3]),(i*32+32,a[3]),(i*32+32,b[3]),(i*32,b[3])]
            if np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]))[1]<0: P=P[::-1]; uv=uv[::-1]
            w.quad(P,mat,solid=False,uv=uv,cut=99)
sm=lambda a,b,v:(lambda t:t*t*(3-2*t))(min(1,max(0,(v-a)/(b-a))))
def bump(x,z,cx,cz,r,h): dx=(x-cx+PER/2)%PER-PER/2; d=math.hypot(dx,z-cz)/r; return h*(1-sm(0,1,d)) if d<1 else 0
def house(w,x0,z0,nx,nz,h,rh,wall,win,roof,y,axis='x',door=None,chim=1,base=6,side='f'):
    KD.house(w,x0,z0,x0+nx*4,z0+nz*4,h,rh,wall,win,roof,axis,door,y=y,side=side); w.box(x0-.18,y-base,z0-.18,x0+nx*4+.18,y+.35,z0+nz*4+.18,'cobble','cobble')
    if chim: KD.stack(w,x0+nx*4*.72 if axis=='x' else x0+nx*2+1.1,y+h+rh*.25,z0+nz*2-1.0 if axis=='x' else z0+nz*2.6,.55,rh+1.1,smoke=1.)
# ------------------------------------------------------------------ the places
def room():
    w=Far('ROOM',0,['floor','paper'],inside=True); f=floor_; Z=-18.; H=17.; X=np.linspace(0,PER,25); w.sun=(-.50,.56,.66); y0=f(Z)
    sheet(w,lambda x,z:f(z),X,rows(3,Z,3,3),lambda x,z:'floor')
    def wall(a,b,lo,hi,m,z=Z,ks=(1,1)): w.wall((a,z),(b,z),lo,hi,m,solid=False,ks=ks)
    W=[8,40,72]; lo_,hi_=y0+3.2,14.6                                                    # tall windows, open to the garden, with a seat below each
    for i in range(24):
        a,b=i*4,i*4+4
        if any(p<=a<p+8 for p in W): wall(a,b,y0,lo_,'panel'); wall(a,b,hi_,H,'paper'); continue
        wall(a,b,y0,y0+4.2,'panel',ks=(.9,1)); wall(a,b,y0+4.2,H,'paper')
    zz=Z-1.3; w.wall((PER,zz-.5),(0,zz-.5),y0-4,H+2,'plaster',solid=False,ks=(.6,.6)) if 0 else None
    for lo in W:
        hi=lo+8
        w.quad([(lo,lo_,Z),(hi,lo_,Z),(hi,lo_,zz),(lo,lo_,zz)],'panel',solid=False); w.quad([(lo,hi_,zz),(hi,hi_,zz),(hi,hi_,Z),(lo,hi_,Z)],'plaster',solid=False)
        w.quad([(lo,lo_,Z),(lo,lo_,zz),(lo,hi_,zz),(lo,hi_,Z)],'plaster',solid=False); w.quad([(hi,lo_,zz),(hi,lo_,Z),(hi,hi_,Z),(hi,hi_,zz)],'plaster',solid=False)
        fr=lambda a,b,c,d,t=.0:w.box(a,b,zz-.05-t,c,d,zz+.22+t,'plaster','plaster',bot=True)
        for x,r in((lo+.16,.16),(lo+2.7,.09),(lo+5.3,.09),(hi-.16,.16),(lo+4,.2)): fr(x-r,lo_,x+r,hi_,.03 if r>.15 else 0)
        for y,r in((lo_+.18,.18),(hi_-.18,.18),(lo_+3.0,.09),(lo_+6.0,.16),(lo_+9.0,.09)): fr(lo,y-r,hi,y+r,.02 if r>.12 else 0)
        w.box(lo-.5,y0+2.9,Z-.1,hi+.5,y0+3.35,Z+.9,'wood','wood',bot=True)
        for p,q in((lo-1.1,1),(hi+1.1,-1)):                                            # curtains fall in folds, wide above and drawn in at the middle
            n=9; prof=lambda v:1.05+1.25*(abs(v-.36)/.64)**1.5 if v>.36 else 1.05+.5*((.36-v)/.36)**1.3; T=np.linspace(0,1,9); Y=lambda v:y0+.4+v*(15.1-y0-.4)
            P=[[(p+q*prof(v)*u,Y(v),Z+.55+.17*sin(u*n*pi)+.12*(v>.3)*(v<.42)) for u in np.linspace(0,1,2*n+1)] for v in T]
            for j in range(8):
                for i in range(2*n):
                    q4=[P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]]; uv=[(i*3.5,j*24),(i*3.5+3.5,j*24),(i*3.5+3.5,j*24+24),(i*3.5,j*24+24)]
                    if q<0: q4=q4[::-1]; uv=uv[::-1]
                    w.quad(q4,'curtain',solid=False,uv=uv,cut=99)
            w.box(p+min(0,q*1.15),Y(.345),Z+.3,p+max(0,q*1.15),Y(.375),Z+.85,'gold','gold',bot=True)
        w.box(lo-1.6,15.0,Z+.1,hi+1.6,15.45,Z+.95,'gold','gold',bot=True); w.box(lo-1.3,13.9,Z+.3,hi+1.3,15.0,Z+.85,'curtain','curtain',bot=True)
    # the garden outside
    hn=noise(13,5,2); hl=lambda x,z:y0+.2+(-z-19)*.05+sm(-26,-52,z)*(6.4+2.6*hn(x,z)); sheet(w,hl,np.linspace(0,PER,41),rows(Z-1.6,-66,3,6),lambda x,z:'top1' if z>-52 else 'moss')
    for x,z,m,s in((5,-30,'tree',2.),(14,-41,'treeg',2.6),(37,-34,'treep',2.1),(46,-44,'tree',2.6),(52,-31,'treeg',1.9),(70,-36,'tree',2.2),(78,-46,'treeo',2.8),(84,-32,'treeg',2.),(27,-46,'treeg',2.7),(93,-44,'tree',2.7),(11,-27,'bush',1.8),(43,-27,'bushp',1.8),(75,-27,'bushy',1.8),(60,-46,'treeg',2.8)): w.add(m,x,z,y0+.2+(-z-19)*.05,s,yaw=x*37%360)
    for x in(0,28,56,64,88): w.box(x-.7,y0,Z,x+.7,H,Z+.7,'wood','panel'); w.box(x-1.,y0,Z,x+1.,y0+1.1,Z+1.,'wood','wood'); w.box(x-1.,H-1.8,Z,x+1.,H-1.,Z+1.,'wood','wood',bot=True)
    w.box(0,y0,Z,PER,y0+.55,Z+.35,'wood','wood'); w.box(0,y0+4.0,Z,PER,y0+4.35,Z+.42,'wood','wood',bot=True); w.box(0,H-1.,Z,PER,H,Z+1.1,'plaster','plaster',bot=True)
    w.quad([(0,H,Z),(PER,H,Z),(PER,H,3),(0,H,3)],'plaster',cut=16,solid=False); [w.box(x-.55,H-.9,Z+1,x+.55,H,3,'wood','wood',skip='t',bot=True) for x in(8,24,40,56,72,88)]
    # the hearth
    c=30.; w.box(c-4.2,y0,Z,c-2.2,y0+4.6,Z+2.2,'stone','bricks'); w.box(c+2.2,y0,Z,c+4.2,y0+4.6,Z+2.2,'stone','bricks'); w.box(c-2.2,y0+3.7,Z,c+2.2,y0+4.6,Z+2.1,'bricks','bricks',bot=True); w.box(c-4.7,y0+4.6,Z,c+4.7,y0+5.15,Z+2.7,'wood','wood',bot=True); w.box(c-3.,y0+5.15,Z,c+3.,H,Z+1.5,'bricks','bricks'); w.box(c-3.4,y0,Z+2.2,c+3.4,y0+.32,Z+4.4,'stone','stone'); w.quad([(c-2.2,y0+.05,Z+.06),(c+2.2,y0+.05,Z+.06),(c+2.2,y0+3.7,Z+.06),(c-2.2,y0+3.7,Z+.06)],'bricks',solid=False,k=.5)
    for i,(x,s) in enumerate(((-.9,.16),(.0,.22),(.8,.17))): w.box(c+x-.75,y0+.35+(i==1)*.3,Z+.7+i*.2,c+x+.75,y0+.75+(i==1)*.3,Z+1.1+i*.2,'bark','bark',bot=True)
    # a door that stands open to a bright hall, and a stair
    w.box(57.5,y0,Z,58.2,y0+9.6,Z+.6,'wood','wood'); w.box(61.8,y0,Z,62.5,y0+9.6,Z+.6,'wood','wood'); w.box(57.5,y0+8.9,Z,62.5,y0+9.8,Z+.7,'wood','wood',bot=True); w.quad([(58.2,y0,Z+.08),(61.8,y0,Z+.08),(61.8,y0+8.9,Z+.08),(58.2,y0+8.9,Z+.08)],'door',solid=False,uv=[(6,64),(58,64),(58,0),(6,0)])
    # rugs
    for a,b in((20,40),(66,86)): w.quad([(a,f(-6)+.06,-6),(b,f(-6)+.06,-6),(b,f(-13)+.06,-13),(a,f(-13)+.06,-13)],'rug',solid=False,cut=8)
    # pictures in frames of gold
    for x,y,a,h,m in((20,11.4,1.2,1.4,'banner'),(59.9,12.4,1.6,1.1,'rug'),(86,11.4,1.5,1.7,'banner'),(67.6,10,1.2,1.3,'rug')): w.box(x-a,y-h,Z,x+a,y+h,Z+.25,'gold','gold',bot=True); w.quad([(x-a+.25,y-h+.25,Z+.27),(x+a-.25,y-h+.25,Z+.27),(x+a-.25,y+h-.25,Z+.27),(x-a+.25,y+h-.25,Z+.27)],m,solid=False,uv=[(0,64),(64,64),(64,0),(0,0)],cut=99)
    w.glow=[(c,y0+1.6,Z+2.6,13,(.95,.42,.12)),(17.5,y0+7.2,-14.5,14,(.62,.42,.20)),(51,y0+7.2,-14.5,14,(.62,.42,.20)),(83,y0+7.2,-14.5,14,(.62,.42,.20))]
    for m,x,z,s,r in(('shelf',21.5,-16.2,2.,0),('lamp',17.5,-15,1.75,0),('plant',3.4,-15,1.8,0),('sofa',12,-13.2,1.75,0),('table',44.5,-12.4,1.7,20),('tv',52.8,-15.6,1.7,0),('lamp',48.6,-15.2,1.7,0),('cattree',66.5,-14.6,1.75,0),('sofa',75.5,-13.0,1.75,0),('lamp',83,-15,1.75,0),('shelf',92,-16.2,2.,0),('aquarium',85.6,-15,1.5,0),('plant',56,-15.6,1.6,0),('plant',63.7,-15.4,1.5,40)): w.add(m,x,z,size=s,yaw=r)
    # the sun falls in through windows behind us: a wall nobody sees, with holes in it
    zf=6.; ho=[(x,x+5.4,y,y+6.4) for x in range(3,96,16) for y in(24,)]; ys=[-20,24,30.4,60]
    xs=sorted({0,PER,*[v for a,b,_,_ in ho for v in(a,b)]})
    for a,b in zip(xs,xs[1:]):
        for lo,hi in zip(ys,ys[1:]):
            if lo==24 and any(a>=p and b<=q for p,q,_,_ in ho): w.veil+=[[(a+2.55,lo,zf),(a+2.85,lo,zf),(a+2.85,hi,zf)],[(a+2.55,lo,zf),(a+2.85,hi,zf),(a+2.55,hi,zf)],[(a,27,zf),(b,27,zf),(b,27.3,zf)],[(a,27,zf),(b,27.3,zf),(a,27.3,zf)]]; continue
            w.veil+=[[(a,lo,zf),(b,lo,zf),(b,hi,zf)],[(a,lo,zf),(b,hi,zf),(a,hi,zf)]]
    w.open_ceiling=1; return w
def garden():
    w=Far('GARDEN',1,['top1','grass']); n1,n2,n3=noise(3),noise(8,4,1),noise(21,6,3); w.sun=(-.52,.64,.56); px,pz,pr=31,-17.5,8.5
    def g(x,z):
        d=-z; y=floor_(max(z,-34))+n1(x,z)*(.25+1.5*sm(5,26,d))+sm(30,58,d)*(6.5+4.5*n2(x,z))+sm(58,90,d)*(8+7*n3(x,z)); e=math.hypot(((x-px+48)%96-48)/1.55,z-pz)/pr; lv=floor_(pz)-.55; y+=max(0,lv+.45-y)*(1-sm(1.4,2.1,e)); k=1-sm(.72,1.25,e); return y*(1-k)+(lv-1.3*(1-sm(0,.9,e)))*k
    w.g=g; X=np.linspace(0,PER,65); Z=np.r_[rows(-2.4,-44,1.1,2.4),rows(-44,-92,2.6,6)[1:]]
    sheet(w,g,X,Z,lambda x,z:'sand' if g(x,z)<floor_(pz)-.42 and abs((x-px+48)%96-48)<15 and -28<z<-7 else 'rock' if nrm3(g,x,z)[1]<.66 else 'top1' if z>-66 else 'moss'); w.wet=(floor_(pz)-.50,(px-20,pz-12.5,px+20,pz+12.5),1); w.gw=lambda x,z:g(x,z) if math.hypot((x-px)/1.55,z-pz)/pr<1.42 else 9.
    ribbon(w,g,lambda t:(46+30*t+0*sin(t*9),-3.2-33*t+5*sin(t*6.3)),1.05,'path'); ribbon(w,g,lambda t:(76-22*t,-36.2-8*t),.95,'path')
    for x,z,nx,nz,h,ax,ro,wl,wi in((72,-41,3,2,5.6,'x','roofr','plaster','win'),(12,-40,2,2,4.4,'x','roofb','bricks','win'),(48,-52,2,2,6.4,'z','roofr','plaster','win'),(86,-30,2,2,4,'z','roofg','stripe','wins')): house(w,x,z-8,nx,nz,h,3.4,wl,wi,ro,min(g(x,z),g(x+nx*4,z),g(x+nx*2,z-4))+.5,ax,door=0)
    for i in range(12): x=60+i*2.9; z=-14-2.2*sin(i*.5); w.add('fence',x,z,g(x,z)-.05,1.15,yaw=0)
    r=np.random.RandomState(4)
    for m,x,z,s in(('tree',16,-14,1.7),('tree',56,-12.5,1.55),('treep',83,-19,1.6),('treeg',4,-24,1.9),('tree',42,-31,2.),('treeo',66,-27,1.8),('treeg',92,-38,2.),('tree',24,-33,1.9),('birdhouse3',62,-9.5,1.4),('log3',10,-8.5,1.5),('sunflower',69,-10.5,1.5),('sunflower',70.8,-11.2,1.7),('sunflower',72.4,-10.4,1.45),('bushp',48.5,-10,1.4),('bushy',78,-9,1.35),('shroom',19.4,-10,1.3),('shroom',20.6,-10.8,.9)): w.add(m,x,z,g(x,z)-.05,s,yaw=r.randint(0,360))
    for i in range(26):
        z=-r.uniform(36,80); x=r.uniform(0,96)
        if all(abs((x-a+48)%96-48)>9 or not(-54<z<-28) for a in(78,16,52,90)): w.add(('tree','treeg','treeg','treeo','treep')[i%5],x,z,g(x,z)-.2,r.uniform(1.9,2.7),yaw=r.randint(0,360))
    for i in range(22): z=-r.uniform(5,24); x=r.uniform(0,96); m=('bush','tulips','bush','bushy','tulips','bushp')[i%6]; (g(x,z)>floor_(pz)-.1) and w.add(m,x,z,g(x,z)-.06,r.uniform(.95,1.45),yaw=r.randint(0,360))
    return w
def town():
    w=Far('TOWN',2,['cobble','roofr']); w.sun=(-.62,.42,.62); n2,n3=noise(5,4,1),noise(17,6,3); r=np.random.RandomState(12); S=-14.
    def g(x,z): d=-z; return S+sm(52,92,d)*(17+8*n2(x,z)+4*n3(x,z))
    sheet(w,g,np.linspace(0,PER,33),np.r_[rows(-2.4,-50,4,5),rows(-50,-96,4,6)[1:]],lambda x,z:'cobble' if z>-54 else 'top1'); w.g=g
    WL=[('plaster','win'),('wallv','winv'),('bricks','win'),('stripe','wins')]; RO=['roofr','roofb','roofr','roofg','roofr']; k=0
    for z,lo,hi,wd in((-7,-6.5,-3.8,(2,3)),(-19,-6,-1.5,(2,3)),(-32,-5.5,1,(2,3,4)),(-46,-4,4,(2,3))):
        x=[0,2,1,0][k%4]; nz=2
        while x<PER-7:
            nx=int(r.choice(wd)); nx=min(nx,int((PER-1-x)//4)); y=round(r.uniform(lo,hi)*2)/2; wl=WL[r.randint(4)]; ax='z' if nx==2 and r.rand()<.55 else 'x'; rh=r.uniform(2.6,3.8); ro=RO[r.randint(5)]
            if nx<2: break
            if not(z==-32 and 40<x+nx*2<54): KD.house(w,x,z-nz*4,x+nx*4,z,y-S,rh,*wl,ro,ax,y=S); KD.stack(w,x+nx*4*.74 if ax=='x' else x+nx*2+1.3,y+rh*.2,z-nz*4+2.4,.6,rh+1.,smoke=1.)
            x+=nx*4+int(r.choice([1,1,2])); k+=1
        k+=1
    # the clock tower of the town, and a church
    cx,cz=47,-36; w.box(cx-3,S,cz-3,cx+3,11,cz+3,'stone','bricks'); w.box(cx-3.5,3.2,cz-3.5,cx+3.5,4.,cz+3.5,'stone','stone',bot=True); w.box(cx-3.5,10.6,cz-3.5,cx+3.5,11.5,cz+3.5,'stone','stone',bot=True); w.drum(cx,cz,4.6,11.5,18.5,4,'roofb','roofb',r1=.1,a0=pi/4); w.box(cx-2.6,4.6,cz+3,cx+2.6,9.8,cz+3.25,'gold','gold',bot=True); w.drum(cx,cz,.35,18.2,20.4,6,'gold','gold',r1=.05); w.clockface=(cx,7.2,cz+3.3)
    w.quad([(cx-2.3,4.9,cz+3.28),(cx+2.3,4.9,cz+3.28),(cx+2.3,9.5,cz+3.28),(cx-2.3,9.5,cz+3.28)],'plaster',solid=False)
    for m,x,z,y,s in(('tank',20.5,-24,1.4,1.3),('tower',72,-52,2.5,1.7),('tower',12,-50,3.,1.6)): pass
    for i in range(30): z=-r.uniform(60,90); x=r.uniform(0,96); w.add(('treeg','tree','treeo')[i%3],x,z,g(x,z)-.3,r.uniform(1.9,2.7),yaw=r.randint(0,360))
    for i in range(11): x=4+i*8.7; z=-16.2; w.add(('treeg','tree')[i%2],x,z,S,1.7+.3*(i%3),yaw=i*50)
    return w
def harbor():
    w=Far('HARBOR',3,['sand','cobble']); w.sun=(-.50,.66,.56); n1,n2,n3=noise(6),noise(9,4,1),noise(33,6,3); LV=-1.9
    ISL=[(14,-33,15,5.2),(66,-52,22,9.),(40,-80,30,16.),(92,-84,26,13.),(84,-17,7,1.5)]
    def g(x,z):
        y=-6.5+sum(bump(x,z,*i[:3],i[3]+7) for i in ISL); a=sum(bump(x,z,i[0],i[1],i[2]*.62,i[3]*.55) for i in ISL[1:4]); y+=a*(.8+.5*n3(x,z)); y+=n1(x,z)*.35; return max(y,-6.5)
    w.g=g; X=np.linspace(0,PER,65); Z=rows(-8,-104,1.5,3.6); top=lambda x,z:max(g(x+a,z+b) for a in(-1.6,1.6) for b in(-2,2))
    sheet(w,g,X,Z,lambda x,z:None if top(x,z)<-4.6 else 'sand' if g(x,z)<LV+1.15 else ('rock' if nrm3(g,x,z)[1]<.80 else 'top1')); w.wet=(LV,(0,-420,96,-2.2),0)
    # a stone pier with houses by the water, and the lighthouse on its island
    y=LV+2.; P0=(26,-41); w.box(24,-6,-46,58,y,-36,'cobble','stone'); [w.box(a-.35,-6,-35.9,a+.35,y+.5,-35.2,'wood','bark') for a in range(26,58,4)]
    for x,nx,h,wl,wi,ro,ax in((25,2,4.2,'stripe','wins','roofr','z'),(34,3,5,'plaster','win','roofb','x'),(47,2,6.2,'wallv','winv','roofr','z')): house(w,x,-45,nx,2,h,3.,wl,wi,ro,y,ax,door=0,base=1)
    lx,lz=13,-34; ly=g(lx,lz); w.drum(lx,lz,2.3,ly-1,ly+1,12,'stone','stone'); w.drum(lx,lz,1.75,ly+1,ly+9.5,16,'stone','plaster',r1=1.2); [w.drum(lx,lz,1.79-.55*k/8.5,ly+1+k,ly+2.6+k,16,'roofr','clothr',r1=1.79-.55*(k+1.6)/8.5,cap=False) for k in(1.6,4.8)]; w.drum(lx,lz,1.75,ly+9.5,ly+9.9,16,'stone','stone',bot=True); w.drum(lx,lz,.95,ly+9.9,ly+11.6,10,'gold','gold'); w.drum(lx,lz,1.45,ly+11.6,ly+13.2,12,'roofr','roofr',r1=.08,bot=True); w.beam=(lx,ly+10.8,lz)
    w.box(74.2,-6,-13,75.,LV+1.0,-12,'wood','bark'); 
    for a in range(76,92,3): w.box(a,-6,-12.9,a+.45,LV+1.7,-12.4,'wood','bark'); w.box(a,-6,-10.,a+.45,LV+1.7,-9.5,'wood','bark')
    w.box(74,LV+1.,-13.1,94,LV+1.35,-9.3,'plank3','wood',bot=True)
    for m,x,z,s,q in(('palm',84,-17,1.3,0),('palm',87,-18.5,1.6,90),('umbrella',81.6,-15.6,1.2,0),('barrel',90,-11.6,1.1,0),('crate',78,-11.,1.,20),('palm',19.5,-29,1.5,0),('palm',8,-30,1.7,140),('shack',20,-34,1.2,-20),('bollard',28,-36.8,1.4,0),('bollard',44,-36.8,1.4,0),('anchor',52,-36.8,1.6,0),('nets',38,-37,1.3,0),('barrel',56,-37,1.4,0)): w.add(m,x,z,max(g(x,z),LV+1.35 if 74<x<94 and -13.1<z<-9 else y if 24<x<58 and -46<z<-36 else -9),s,yaw=q)
    r=np.random.RandomState(3)
    for i in range(34):
        x,z=r.uniform(0,96),-r.uniform(40,96); h=g(x,z)
        if h>LV+2.2: w.add(('palm','tree','treeg')[i%3],x,z,h-.2,r.uniform(1.7,2.4),yaw=r.randint(0,360))
    return w
def cellar():
    w=Far('CELLAR',4,['cobble','blocks']); f=floor_; Z=-19.; H=21.; y0=f(Z); c0,c1=-8.,-12.2
    X=np.linspace(0,PER,25); sheet(w,lambda x,z:f(z),X,rows(3,c0,2.8,2.8),lambda x,z:'cobble'); sheet(w,lambda x,z:f(z),X,rows(c1,Z-5,2.6,2.6),lambda x,z:'cobble'); lv=f(c1)-.35; gy=lv-1.6
    w.quad([(0,gy,c0),(PER,gy,c0),(PER,gy,c1),(0,gy,c1)],'castle',solid=False,cut=8); w.wall((0,c1),(PER,c1),gy,f(c1),'castle',solid=False); w.wall((PER,c0),(0,c0),gy,f(c0),'castle',solid=False); w.box(0,f(c1)-.1,c1-.8,PER,f(c1)+.22,c1+.12,'stone','stone'); w.box(0,f(c0)-.3,c0-.12,PER,f(c0)+.12,c0+.7,'stone','stone'); w.wet=(lv,(0,c1,PER,c0),2)
    # arches between round pillars, a dark vault behind them
    n=6; P_=PER/n; R=6.; ya=y0+6.2
    for i in range(n):
        a=i*P_; m=a+P_/2; w.box(a-2,y0-.2,Z-1.6,a+2,y0+1.1,Z+1.6,'castle','castle') ; w.drum(a if i else 0.0001,Z,1.35,y0+1.1,ya,14,'castle','castle',cap=False) if i else None; 
        if i==0: w.box(-0.0,y0+1.1,Z-1.2,1.3,ya,Z+1.2,'castle','castle',skip='l'); w.box(PER-1.3,y0+1.1,Z-1.2,PER,ya,Z+1.2,'castle','castle',skip='r')
        [w.box(x0,ya-.6,Z-1.7,x1,ya,Z+1.7,'castle','castle',bot=True) for x0,x1 in(((a-1.9,a+1.9),) if i else ((0,1.9),(PER-1.9,PER)))]
        A=np.linspace(pi,0,17); q=lambda t,r:(m+cos(t)*r,ya+sin(t)*r)
        for s,t in zip(A,A[1:]):
            (x0,y_),(x1,y1)=q(s,R),q(t,R); w.quad([(x0,y_,Z-1.4),(x0,y_,Z+1.4),(x1,y1,Z+1.4),(x1,y1,Z-1.4)][::-1],'bricks',solid=False,uv=[(s*96,0),(s*96,45),(t*96,45),(t*96,0)][::-1])
            w.quad([(x0,y_,Z+1.4),(x1,y1,Z+1.4),(x1,H,Z+1.4),(x0,H,Z+1.4)],'blocks',solid=False)
            (o0,p0),(o1,p1)=q(s,R+.9),q(t,R+.9); w.quad([(x0,y_,Z+1.55),(x1,y1,Z+1.55),(o1,p1,Z+1.55),(o0,p0,Z+1.55)],'castle',solid=False); w.quad([(o0,p0,Z+1.55),(o1,p1,Z+1.55),(o1,p1,Z+1.4),(o0,p0,Z+1.4)],'castle',solid=False)
        for x0,x1 in((a,m-R),(m+R,a+P_)): w.quad([(x0,ya,Z+1.4),(x1,ya,Z+1.4),(x1,H,Z+1.4),(x0,H,Z+1.4)],'blocks',solid=False)
    w.wall((0,Z-5),(PER,Z-5),y0-1,H,'cave',solid=False); w.box(0,ya+R+1.7,Z+1.4,PER,ya+R+2.4,Z+2.,'castle','castle',bot=True); w.quad([(0,H,Z-5),(PER,H,Z-5),(PER,H,3),(0,H,3)],'blocks',cut=16,solid=False); [w.box(x-.7,H-1.1,Z+1.4,x+.7,H,3,'wood','wood',skip='t',bot=True) for x in np.arange(8,PER,16)]
    for x in(8,40,72): w.box(x-2.4,y0,Z-5,x+2.4,y0+7.4,Z-4.6,'stone','stone'); w.quad([(x-1.8,y0+.1,Z-4.55),(x+1.8,y0+.1,Z-4.55),(x+1.8,y0+6.8,Z-4.55),(x-1.8,y0+6.8,Z-4.55)],'wood')
    for x in(24,56,88):
        for i,(dx,y_) in enumerate(((-3.4,1.6),(0,1.6),(3.4,1.6),(-1.7,4.6),(1.7,4.6))):      # great casks in the vault, their ends to us
            cx,cy,cz=x+dx,y0+y_,Z-2.6; A=np.linspace(0,2*pi,17); p=lambda t,r,z:(cx+sin(t)*r,cy+cos(t)*r,z)
            for s,t in zip(A,A[1:]): w.quad([(cx,cy,cz+1.5),p(t,1.45,cz+1.5),p(s,1.45,cz+1.5)],'wood',solid=False,uv=[(32,32),(32+sin(t)*24,32-cos(t)*24),(32+sin(s)*24,32-cos(s)*24)]); w.quad([p(s,1.6,cz+1.8),p(t,1.6,cz+1.8),p(t,1.6,cz-1.6),p(s,1.6,cz-1.6)],'bark',solid=False); w.quad([p(s,1.6,cz+1.8),p(s,1.38,cz+1.8),p(t,1.38,cz+1.8),p(t,1.6,cz+1.8)],'metal',solid=False)
    w.glow=[(16.*i,ya+.6,Z+3.2,15,(1.6,.74,.24)) for i in range(1,6)]+[(.5,ya+.6,Z+3.2,15,(1.6,.74,.24))]+[(x,lv+1.,-10.,13,(.16,1.0,.18)) for x in np.arange(4,96,8)]
    w.fire=[(16.*i if i else .5,ya+.9,Z+2.3) for i in range(6)]
    for x,y,_ in w.fire: w.box(x-.12,y-1.9,Z+1.3,x+.12,y-.5,Z+2.4,'metal','metal',bot=True); w.drum(x,Z+2.3,.34,y-.75,y-.15,8,'bark','metal',r1=.5,bot=True)
    for m,x,z,s,r in(('barrel',4.5,-15,1.7,0),('barrel',6.6,-15.6,1.7,0),('rack',12.5,-15.8,1.5,0),('cheeses',28,-14.6,1.5,0),('jar',34.4,-14.6,1.5,0),('chest',44.6,-14.4,1.6,15),('bottles',50.6,-14.8,1.7,0),('barrel',61,-15.2,1.7,0),('crystals',67.4,-15,1.5,0),('rack',77.6,-15.8,1.5,0),('barrel',84,-14.8,1.5,0),('cheeses',92.5,-14.8,1.4,0),('crate',31,-5.6,1.2,20),('barrel',70,-5.4,1.2,0)): w.add(m,x,z,size=s,yaw=r)
    return w
def snow():
    w=Far('SNOW',5,['top5','ice']); n1,n2,n3=noise(13),noise(28,4,1),noise(41,7,3); w.sun=(-.60,.50,.62); px,pz,pr=66,-18,9.5
    PK=[(12,-84,30,27),(44,-92,34,33),(78,-82,28,24),(96,-96,26,30)]
    def g(x,z):
        d=-z; y=floor_(max(z,-34))+n1(x,z)*(.25+1.6*sm(5,26,d))+sm(34,60,d)*(4.5+3.5*n2(x,z)); k=sum(bump(x,z,a,b,c,1)**1.2*h for a,b,c,h in PK); y+=k*(.85+.30*n3(x,z)+.10*abs(sin(x*.9+z*.4))); e=math.hypot(((x-px+48)%96-48)/1.6,z-pz)/pr; q=1-sm(.80,1.2,e); return y*(1-q)+(floor_(pz)-.5)*q
    w.g=g; X=np.linspace(0,PER,65); Z=np.r_[rows(-2.4,-44,1.1,2.4),rows(-44,-104,2.4,3.6)[1:]]
    sheet(w,g,X,Z,lambda x,z:'rocksnow' if nrm3(g,x,z,5.)[1]<.70 else 'top5')
    c=[(px+cos(t*2*pi/56)*1.6*pr*(.79+.035*sin(t*2*pi/56*3+1)+.02*sin(t*2*pi/56*7)),pz-sin(t*2*pi/56)*pr*(.79+.035*sin(t*2*pi/56*3+1)+.02*sin(t*2*pi/56*7))) for t in range(57)]; y=floor_(pz)-.47      # the frozen pond, round
    for a,b in zip(c,c[1:]):
        for u,v in((0,.5),(.5,1.)): P_=[(px+(q[0]-px)*k,y,pz+(q[1]-pz)*k) for q,k in((a,v),(b,v),(b,u),(a,u))]; P_=P_ if u else P_[:3]; w.quad(P_,'ice',solid=False,uv=[(p[0]*16,p[2]*16) for p in P_],ns=[(0,1,0)]*len(P_),cut=99)
    for x,z,nx,nz,h,ax in((18,-34,3,2,4.6,'x'),(40,-46,2,2,4.6,'z'),(84,-40,2,2,4.4,'x')): house(w,x,z-8,nx,nz,h,3.6,'wood','wins','top5',min(g(x,z),g(x+nx*4,z),g(x+nx*2,z-4))+.4,ax,door=0)
    r=np.random.RandomState(7)
    for m,x,z,s in(('snowman',42.5,-9.5,1.5),('igloo',30,-15,1.7),('lamppost',48,-12,1.6),('lamppost',14,-25,1.7),('lamppost',36,-32,1.7),('sled',54,-9.5,1.4),('rocks',84,-10,1.7),('rocks',6,-13,1.4),('gifts',25,-10,1.3)): w.add(m,x,z,g(x,z)-.05,s,yaw=0 if m in('snowman','igloo') else r.randint(0,360))
    for i in range(64):
        z=-6-(i/64)**1.3*66; x=r.uniform(0,96); e=math.hypot(((x-px+48)%96-48)/1.6,z-pz)/pr
        if e>1.05 and all(abs((x-a+48)%96-48)>7 or not(b-9<z<b+9) for a,b in((24,-37),(44,-49),(88,-43))): w.add('pine',x,z,g(x,z)-.15,r.uniform(1.4,2.)*(1+.35*sm(20,60,-z)),yaw=r.randint(0,360))
    return w
def hall():
    """the Rat King's own hall. Its middle is x=48: the throne between two great windows"""
    w=Far('HALL',4,['check','castle']); f=lambda z:1.15+(z+3)*.10; Z=-26.; H=22.; y0=f(Z); X=np.linspace(0,PER,25); sheet(w,lambda x,z:f(z),X,rows(3,Z,3,3),lambda x,z:'check'); w.f=f
    w.quad([(44.6,f(3)+.05,3),(51.4,f(3)+.05,3),(51.4,f(-17)+.05,-17),(44.6,f(-17)+.05,-17)],'clothr',solid=False,cut=8)
    for i in range(24): a=i*4; w.wall((a,Z),(a+4,Z),y0,y0+5,'castle',solid=False,ks=(.8,1)); w.wall((a,Z),(a+4,Z),y0+5,H,'blocks',solid=False)
    w.box(0,y0,Z,PER,y0+1.,Z+.6,'castle','castle'); w.box(0,y0+5,Z,PER,y0+5.6,Z+.5,'gold','castle',bot=True); w.quad([(0,H,Z),(PER,H,Z),(PER,H,3),(0,H,3)],'wood',cut=16,solid=False); w.box(0,H-1.4,Z,PER,H,Z+1.2,'castle','castle',bot=True)
    w.fire=[]; 
    for x in(0.01,12,24,36,60,72,84):                                                        # pillars that stand free, with torches
        z=-19.; w.drum(x+(1.7 if x<1 else 0),z,1.9,f(z),f(z)+1.,8,'castle','castle'); xx=x+(1.7 if x<1 else 0); w.drum(xx,z,1.25,f(z)+1,H-3,14,'castle','castle',cap=False); w.drum(xx,z,1.25,H-3,H-1.4,14,'gold','gold',r1=2.,cap=False); w.box(xx-2.1,H-1.4,z-2.1,xx+2.1,H,z+2.1,'castle','castle',bot=True); w.box(xx-1.2,H-1.3,Z,xx+1.2,H,3,'castle','wood',skip='t',bot=True)
        w.drum(xx,z,1.4,f(z)+6,f(z)+6.5,14,'gold','gold',bot=True); w.fire.append((xx,f(z)+8.2,z+1.9)); w.drum(xx,z+1.9,.36,f(z)+6.6,f(z)+7.3,8,'bark','gold',r1=.55,bot=True); w.box(xx-.12,f(z)+6.4,z+1.1,xx+.12,f(z)+6.7,z+2.,'gold','gold',bot=True)
    for x in(6,18,30,42.,54.,66,78,90):                                                   # stained glass
        a=2.6 if x in(42.,54.) else 2.3; lo,hi=y0+7,H-3.2; w.box(x-a-.5,lo-.5,Z,x+a+.5,hi+.5,Z+.5,'castle','castle',bot=True); w.quad([(x-a,lo,Z+.53),(x+a,lo,Z+.53),(x+a,hi,Z+.53),(x-a,hi,Z+.53)],'stain',solid=False,uv=[(15.5,58.5),(46.5,58.5),(46.5,4.5),(15.5,4.5)],cut=99)
    for x in(12,24,36,60,72,84): w.quad([(x-1.7,y0+7.5,Z+.7),(x+1.7,y0+7.5,Z+.7),(x+1.7,H-2.6,Z+.7),(x-1.7,H-2.6,Z+.7)],'banner',solid=False,uv=[(1,64),(63,64),(63,0),(1,0)],cut=99); w.box(x-2.,H-2.7,Z+.4,x+2.,H-2.35,Z+.9,'gold','gold',bot=True)
    # steps, the throne of gold and red cloth, a canopy above it
    m=48.; y=f(-19)
    for i,(a,z) in enumerate(((9,-16.5),(7.6,-17.7),(6.2,-18.9))): w.box(m-a,f(-22)-1,Z+.6,m+a,y+.5+.55*i,z,'check','castle'); 
    y+=1.6; w.box(m-3.4,y,-25,m+3.4,y+.12,-19.1,'clothr','gold'); w.box(m-2.2,y+.1,-24,m+2.2,y+2.,-21,'clothr','gold'); w.box(m-2.2,y+2,-24.4,m+2.2,y+9.,-23.6,'clothr','clothr')
    for s in(-1,1): w.box(m+s*2.6-.42,y,-24.6,m+s*2.6+.42,y+9.8,-23.4,'gold','gold'); w.box(m+s*2.6-.42,y,-23.4,m+s*2.6+.42,y+3.6,-20.6,'gold','gold'); w.drum(m+s*2.6,-24,.62,y+9.8,y+11,8,'gold','gold',r1=.12)
    w.box(m-2.6,y+9,-24.6,m+2.6,y+9.8,-23.4,'gold','gold',bot=True); w.drum(m,-24,1.,y+9.8,y+11.8,6,'gold','gold',r1=.1)
    w.box(m-5.2,H-4.4,Z+.6,m+5.2,H-3.4,-20,'gold','clothr',bot=True); [w.box(m+s*4.8-.35,y0+5,Z+.6,m+s*4.8+.35,H-4,Z+1.4,'clothr','clothr') for s in(-1,1)]
    w.glow=[(x,yy+.3,z+1.2,17,(1.5,.70,.24)) for x,yy,z in w.fire]+[(m,y+8,-17.5,14,(.85,.58,.24))]+[(x,11.,Z+3.5,12,c) for x,c in((42.,(.35,.22,.55)),(54.,(.35,.22,.55)))]
    for q,x,z,s,r in(('chest',39.6,-17.5,1.8,20),('chest',56.6,-17.6,1.7,-20),('cheeses',34,-15,1.5,0),('cheeses',62,-15,1.5,0),('barrel',30,-14.6,1.5,0),('jar',66,-14.6,1.4,0),('crystals',21,-15,1.6,0),('crystals',75,-15,1.6,0)): w.add(q,x,z,f(z),s,yaw=r)
    return w
def shape_(m):
    r=C.shape({'shack':'cabin','cottage':'cabin','treeg':'tree','treeo':'tree','treep':'tree','bushp':'bush','bushy':'bush'}.get(m,m))
    if r[0] is not None: return r
    q=[(a*.45,b*.9,c*.45) for b in(0,1) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))]; f=[(0,1,2),(0,2,3),(4,5,6),(4,6,7)]+[t for i in range(4) for t in((i,(i+1)%4,(i+1)%4+4),(i,(i+1)%4+4,i+4))]; return np.array([[q[i] for i in t] for t in f]),np.full((len(f),3),.4)

# ------------------------------------------------------------------ the world map: an island one can touch. A picture of its ground (only what it is made of: no light in it), real slopes, cliffs and beaches
LG=1.49448; MX0,MX1,MZ0,MZ1=-2.,34.,-2.,26.; MSEA=-.92
def island_():
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc,distance_transform_edt as edt
    import json
    sys.path.insert(0,Q.H+'/../../shaggycat-advance/tools'); import island as IL
    _,T,L,d,rd,at,Zn=IL.land(); w=Far('MAP',7,['mapg','rock']); w.sun=(-.42,.74,.52); H_,W_=L.shape; n1,n2=noise(5,6,9),noise(8,8,14)
    st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); sd=gf(edt(L)-edt(~L),1.6); zo=[gf((Zn==k).astype(float),7) for k in range(5)]
    r=np.random.RandomState(6); N=lambda s:(lambda a:a/a.std())(gf(r.normal(size=(H_,W_)),s,mode='wrap')); a1,a2=N(9),N(3.5)
    land=.10+.42*zo[1]+.30*zo[2]-.10*zo[3]+.34*zo[4]+.10*a1*(zo[0]+zo[1]*.8+zo[4]*.8); bx,by=np.meshgrid(np.arange(W_),np.arange(H_)); far_=[(300,58,60,.5),(60,60,46,.35),(150,120,40,.28),(456,60,60,.35)]
    for x,y,q,h in far_: land+=h*np.exp(-(((bx-x)/q)**2+((by-y)*1.2/q)**2))
    for i in at: x,y=rd[i]; q=np.exp(-np.clip(np.hypot(bx-x,(by-y)*LG)/13,0,9)**4); land=land*(1-q)+mc(gf(land,4),[[y],[x]],order=1,mode='nearest')[0]*q
    sa=np.clip(st(gf((Zn==3).astype(float),9),.25,.6)+st(gf(((bx<60)&(by>150)|(bx>330)&(by<60)).astype(float),12),.3,.8)*.8,0,1); land-=.035*st(d,6.5,4.)
    e0=st(sd+a2*1.1,-5,4.5); e1=st(sd+a2*.8,-20,24); e=e0*(1-sa)+e1*sa; deep=MSEA-.22-1.5*st(-sd,0,26); Hf=deep+(land-deep)*e
    def g(x,z):
        i,j=z/LG*16,x*16
        if i<-1 or j<-1 or i>H_ or j>W_: return -2.6
        return float(mc(Hf,[[i],[j]],order=1,mode='nearest')[0])
    w.g=g; X=np.linspace(MX0,MX1,122); Z=np.linspace(MZ1,MZ0,96); gy=np.array([[g(x,z) for x in X] for z in Z]); k4=0
    P=lambda i,j:(X[i],gy[j,i],Z[j]); nm=[[nrm3(g,x,z,.16) for x in X] for z in Z]; wo=np.random.RandomState(2)
    for j in range(95):
        for i in range(121):
            V=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            for t in(((0,1,2),(0,2,3)) if (i+j)%2 else ((0,1,3),(1,2,3))):
                q=[P(*V[k]) for k in t]; ns=[nm[V[k][1]][V[k][0]] for k in t]; steep=np.mean([n[1] for n in ns])<.60; w.quad(q,'rock' if steep else 'mapg',solid=False,ns=ns,cut=9999,uv=[((p[0]-p[2]*.45)*22,-p[1]*24-p[2]*5) if steep else ((p[0]-MX0)/(MX1-MX0)*64,(p[2]-MZ0)/(MZ1-MZ0)*64) for p in q]); k4+=steep
    # the bridge: boards one by one, on posts, with a rope on either side
    rh=[g(x/16,y/16*LG) for x,y in rd]; on=[i for i,(x,y) in enumerate(rd) if 345<x<388 and y<110]; a,b=on[0],on[-1]
    while rh[a]>MSEA+.5 and rh[a]>rh[on[0]]-.12: a+=1
    while rh[b]>MSEA+.5 and rh[b]>rh[on[-1]]-.12: b-=1
    a-=5; b+=5; ya,yb=rh[a],rh[b]
    for i in range(a,b+1): t=(i-a)/(b-a); rh[i]=max(rh[i],ya+(yb-ya)*t+.16*sin(t*pi))+.05
    n=(b-a)//2+1; PT=[]
    for k in range(n):
        i=min(a+2*k,b); x,y=rd[i]; x/=16; z=y/16*LG; w.box(x-.055,rh[i]-.07,z-.62,x+.055,rh[i],z+.62,'wood','wood',bot=True)
        if k%4==0 or k==n-1: PT.append((x,rh[i],z)); [w.box(x-.05,MSEA-1,z+q-.05,x+.05,rh[i]+.42,z+q+.05,'bark','bark') for q in(-.62,.62)]
    for (x0,y0,z0),(x1,y1,z1) in zip(PT,PT[1:]):
        for q in(-.62,.62):
            for s in range(5): u,v=s/5,(s+1)/5; h=lambda t:y0+(y1-y0)*t+.38-.10*sin(t*pi); xa,xb=x0+(x1-x0)*u,x0+(x1-x0)*v; za,zb=z0+(z1-z0)*u+q,z0+(z1-z0)*v+q; w.quad([(xa,h(u)-.025,za+.02),(xb,h(v)-.025,zb+.02),(xb,h(v)+.025,zb),(xa,h(u)+.025,za)],'sandb',solid=False); w.quad([(xa,h(u)+.025,za+.0),(xb,h(v)+.025,zb),(xb,h(v)-.025,zb-.02),(xa,h(u)-.025,za-.02)],'sandb',solid=False)
    PL_=sorted([q for q in json.load(open(Q.H+'/../../shaggycat-ds/art/map.json')) if q[0].rstrip('+') not in('rail','rails')],key=lambda q:-q[2]); w.ph=[]; BIG={'house0':(.80,3.2),'house1':(.80,3.2),'house2':(.80,3.2),'house3':(.80,3.2),'house4':(.85,2.8),'peak0':(1.5,3.),'peak1':(1.1,2.6),'peak2':(1.1,2.6),'castle':(2.0,5.),'cottage':(1.5,3.4)}; w.occ_=[]
    for m,x,y,s,q in PL_:
        x/=16; z=y/16*LG; h=min(g(x+u,z+v) for u in(-.12,0,.12) for v in(-.1,0,.1)); w.ph.append(h+(.72 if m[-1]=='+' else 0)-.02); k=m.rstrip('+')
        if k in BIG: R,T_=BIG[k]; w.occ_.append((k,x,w.ph[-1],z,q,s,R,T_))
        else: w.occ_.append((k,x,w.ph[-1],z,q,s*(.75 if k in('cottage','shack') else 1),*((.16,1.6) if k=='dead' else (.45,1.2) if k[:5]=='shard' else (.42,.85) if k=='crate' else (0,0))))
    # small stones along the shore and by the way
    r=np.random.RandomState(9); c=0
    while c<150:
        x,z=r.uniform(.4,31.6),r.uniform(1.5,23); h=g(x,z); i,j=int(z/LG*16),int(x*16); q=sd[min(i,255),min(j,511)]
        if not(-9<q<3) or h<MSEA-.3 or h>MSEA+.7: continue
        c+=1; R=r.uniform(.07,.30)*(1 if c%5 else 1.5); A=[r.uniform(.75,1.2) for _ in range(9)]; S=[]
        for u in(0,.55,1.): S.append([(x+cos(t*2*pi/7)*R*A[t%7]*(1,.86,.32)[int(u*2)],h-.06+R*.95*u*A[7],z+sin(t*2*pi/7)*R*A[(t+3)%7]*(1,.86,.32)[int(u*2)]) for t in range(8)])
        for s0,s1 in zip(S,S[1:]):
            for t in range(7): q4=[s0[t+1],s0[t],s1[t],s1[t+1]]; w.quad(q4,'rock',solid=False,uv=[(p[0]*20+p[2]*9,-p[1]*24) for p in q4],cut=9999)
        w.quad([S[2][t] for t in(6,4,2,0)],'rock',solid=False,uv=[(p[0]*20,p[2]*20) for p in[S[2][t] for t in(6,4,2,0)]],cut=9999)
    w.wet=(MSEA,(-30,-24,62,46),3); w.rh=rh; w.kolf=lambda x,z:[(.10,.17,.03),(.75,.80,.88),(.36,.27,.17),(.62,.46,.24),(.12,.11,.13)][Zn[min(255,max(0,int(z/LG*16))),min(511,max(0,int(x*16)))]] if g(x,z)>MSEA else (.3,.25,.15); w.F_=dict(sd=sd,d=d,zo=zo,sa=sa,Hf=Hf); return w
def mappic(M,w):
    """the ground of the map, seen from above: grass, snow, paving, sand and rock run into each other as they would, and a trodden way"""
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
    W,H=4096,3072; F=w.F_; x=(np.arange(W)+.5)/W*(MX1-MX0)+MX0; z=(np.arange(H)+.5)/H*(MZ1-MZ0)+MZ0; up=lambda a:mc(a,np.meshgrid(z/LG*16,x*16,indexing='ij'),order=1,mode='nearest').astype(np.float32); st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); r=np.random.RandomState(3)
    def fb(s):
        q=np.asarray(Q.Image.fromarray(np.float32(r.normal(size=(int(H/s)+3,int(W/s)+3)))).resize((W,H),Q.Image.BICUBIC)); return q/q.std()
    n0,n1,n2,n3=fb(420),fb(130),fb(44),fb(13); nn=n1*.5+n2*.38+n3*.25; c=np.zeros((H,W,3),np.float32); s=np.zeros((H,W,2),np.float32)
    def tex(m,rep=4.,gain=1.):
        a,b=M[m]; k=max(1,int(round(rep*W/(MX1-MX0)))); P=np.asarray(Q.Image.fromarray(np.uint8(np.clip(a[...,:3],0,255))).resize((k,k),Q.Image.LANCZOS),np.float32); S_=np.stack([np.asarray(Q.Image.fromarray(np.float32(b[...,i])).resize((k,k),Q.Image.BOX)) for i in(0,1)],-1); t=lambda q:np.tile(q,(H//k+2,W//k+2,1))
        A,B_=t(P),t(S_); m2=st(n0+.4*n1,-.25,.25)[...,None]; o=k*3//8; return A[:H,:W]*(1-m2)+A[o:o+H,o:o+W]*m2,(B_[:H,:W]*(1-m2)+B_[o:o+H,o:o+W]*m2)*gain
    def lay(m,col,sl):
        nonlocal c,s; m=m[...,None]; c=c*(1-m)+col*m; s=s*(1-m)+sl*m
    sd,d,sa=up(F['sd']),up(F['d']),up(F['sa']); zo=[up(a) for a in F['zo']]; hf=up(F['Hf'])
    a,b=tex('grass',3.,.9); a2,b2=tex('moss',3.); q=st(n1+.5*n2,.1,1.3)[...,None]*.6; a=a*(1-q)+a2*np.array([1.25,1.2,.9])*q; dry=st(n0-.6*n1,.5,1.6)[...,None]*.40; a=a*(1-dry)+a*np.array([1.7,1.18,.8])*dry; lay(np.ones((H,W)),a*np.array([1.02,1.16,.92]),b)
    a,b=tex('rock',3.); a=a*np.array([.60,.56,.66]); q=st(n1+.6*n2,.5,1.4)[...,None]*.7; a=a*(1-q)+a2*np.array([.8,.9,.8])*q; lay(st(zo[4]+nn*.10,.42,.58),a,b)
    a,b=tex('cobble',2.2,1.); lay(st(zo[2]+nn*.07,.46,.54),a*np.array([1.06,1.,.95])*(1+.05*n1[...,None]),b)
    a,b=tex('sand',2.6,1.3); a=a*(1+.05*n1[...,None]); SAND=(a,b); lay(st(np.maximum(zo[3],st(hf+nn*.05,MSEA+.62,MSEA+.42)*(sa>.12))+nn*.07,.44,.60),a,b)
    a,b=tex('snow',4.,1.3); lay(st(zo[1]+nn*.09,.42,.54)*st(hf+nn*.08,MSEA+.30,MSEA+.55),a*np.array([.97,.99,1.02]),b)
    a,b=tex('path',2.4,1.2); a=a*np.array([.86,.80,.74]); a=a*(1-zo[1][...,None]*.0)+np.array([20,24,34])*zo[1][...,None]; a=a*(1-zo[4][...,None]*.35); p=st(d+nn*1.25,6.2,4.6)*(1-st(zo[2],.35,.6)*.55); lay(p,a,b); rim=np.exp(-((d+nn*1.3-6.6)/1.2)**2)*(1-zo[2]); c*=1-.16*rim[...,None]
    gy_,gx_=np.gradient(gf(F['Hf'],1.2)); sl=np.hypot(gx_*16,gy_*16/LG); q=st(up(sl)+nn*.12,.55,1.0)*(sd>-14); a,b=tex('rock',3.); lay(q*st(hf,MSEA-.05,MSEA+.1),a*np.array([.93,.90,.88]),b)      # bare rock where it gets steep
    wet=st(hf+n2*.02,MSEA+.16,MSEA+.02)[...,None]; c=c*(1-.36*wet); u=st(hf,MSEA+.02,MSEA-.10); lay(u,SAND[0]*np.array([.60,.68,.62])*(1+.10*n2[...,None]),SAND[1])
    fl=(r.uniform(size=(H//22,W//22))<.055); Y,X_=np.nonzero(fl)      # little flowers in the grass
    for y,x_ in zip(Y,X_):
        cy,cx=int(y*22+r.uniform(5,17)),int(x_*22+r.uniform(5,17))
        if not(6<cy<H-6 and 6<cx<W-6) or max(zo[k][cy,cx] for k in(1,2,3,4))>.25 or d[cy,cx]<9 or sd[cy,cx]<7 or n0[cy,cx]+.5*n1[cy,cx]<0: continue
        k=((250,248,240),(255,214,70),(250,150,190),(180,150,250))[r.randint(4)]
        for t in range(5): yy,xx=np.ogrid[-3:4,-3:4]; oy,ox=int(round(3.6*sin(t*1.257))),int(round(3.6*cos(t*1.257))); q=(yy**2+xx**2<=6)[...,None]; sl=(slice(cy+oy-3,cy+oy+4),slice(cx+ox-3,cx+ox+4)); (c[sl].shape[:2]==(7,7)) and c.__setitem__(sl,np.where(q,np.array(k)*(1-.03*(yy**2+xx**2)[...,None]),c[sl]))
        c[cy-1:cy+2,cx-1:cx+2]=(240,180,40)
    return np.clip(c,0,255),s

# ------------------------------------------------------------------ what lies all round the courses of Shaggy Cat 3D: real hills, forests, villages, islands and mountains, from the edge of the course to the horizon
LIM={0:(-27.5,-27.5,27.5,27.5),1:(-35.5,-79.5,35.5,35.5),3:(-39.5,-43.5,83.5,37.5),4:(-29,-33,53,33),5:(-35.5,-40,35.5,35.5)}
def bx_(x0,y0,z0,x1,y1,z1):
    q=[(x,y,z) for y in(y0,y1) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))]; f=[(0,1,2),(0,2,3),(4,5,6),(4,6,7)]+[u for i in range(4) for u in((i,(i+1)%4,(i+1)%4+4),(i,(i+1)%4+4,i+4))]; return [[q[i] for i in u] for u in f]
def town_(w,r,cx,cz,hx,hz,g,out,put):
    """streets and blocks of tall houses round the rooftops, and the streets between them"""
    LPS=1.5; G=-17.5; w.veil=list(getattr(w,'veil',None) or [])
    for i in range(14):
        for j in range(11): a,b=-29+82*i/14,-29+82*(i+1)/14; c,d=-33+66*j/11,-33+66*(j+1)/11; w.quad([(a,G,d),(b,G,d),(b,G,c),(a,G,c)],'cobble',solid=False,uv=[(a*12,d*12),(b*12,d*12),(b*12,c*12),(a*12,c*12)],cut=999)
    for a,b,c,d,y in((-8,20,8,32,0),(-22,12,-10,24,2),(-6,4,8,15,3.6),(12,10,24,26,1.2),(14,-8,26,5,6),(-26,-10,-12,7,5.6),(-6,-16,8,-1,9),(14,-28,28,-13,11),(-28,-30,-13,-15,12.5),(-6,-32,9,-21,15.5),(34,8,50,26,3.4),(34,-10,46,2,7),(34,-32,52,-14,10)): w.veil+=bx_(a+.1,G-1,b+.1,c-.1,y-7.,d-.1)      # the course itself throws its shade on the streets
    P=16.5
    for i in range(-7,8):
        for j in range(-7,8):
            x=cx+i*P+r.uniform(-.7,.7); z=cz+j*P+r.uniform(-.7,.7); d=out(x,z)
            if d<9 or d>86: continue
            if r.rand()<.09: [put(('tree','treeg','treeo')[r.randint(3)],x+r.uniform(-4,4),z+r.uniform(-4,4),r.uniform(1.8,2.5)) for _ in range(3)]; continue      # a small square with trees
            nx,nz=r.choice([2,2,3]),r.choice([2,2,3]); X,Z=nx*2.1,nz*2.1; y=min(g(x+a,z+b) for a in(-X,X) for b in(-Z,Z)); fl=r.choice([1,1,2]) if d<40 else r.choice([1,2,2]); h=1.6+fl*(12 if fl==1 else 9.6)+r.uniform(-.5,1.2); wn=['winv','winv','win','wins'][r.randint(4)]; wl={'winv':'wallv','win':'plaster','wins':'stripe'}[wn]; top=y+h
            for a,b in(((x-X,z+Z),(x+X,z+Z)),((x+X,z+Z),(x+X,z-Z)),((x+X,z-Z),(x-X,z-Z)),((x-X,z-Z),(x-X,z+Z))):
                n=int(round(math.hypot(a[0]-b[0],a[1]-b[1])/4.2)); w.wall(a,b,y-3,y+1.6,'cobble',solid=False)
                for q in range(n):
                    A_,B_=[(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n) for t in(q,q+1)]; m=int(round((h-1.6)/4)); w.quad([(A_[0],y+1.6,A_[1]),(B_[0],y+1.6,B_[1]),(B_[0],top,B_[1]),(A_[0],top,A_[1])],wn,solid=False,uv=[(0,64*m),(64,64*m),(64,0),(0,0)],cut=99)
            ro=('roofr','roofr','roofb','roofg')[r.randint(4)]; ax='x' if nx>nz or (nx==nz and r.rand()<.5) else 'z'; w.gable(x-X,z-Z,x+X,z+Z,top,r.uniform(2.6,3.8),ro,wl,ax,.45,trim='floor',attic=None); KD.stack(w,x+X*.45,top+.6,z+Z*.4,.6,3.6,smoke=1. if r.rand()<.22 else 0)
    for i in range(-6,7):
        for j in range(-6,7):
            x,z=cx+(i+.5)*P,cz+(j+.5)*P
            if 2<out(x,z)<58: put('lamppost',x,z,LPS) if (i+j)%2 else (r.rand()<.5 and put(('tree','treeg','treeo')[r.randint(3)],x,z,r.uniform(1.3,1.8)))
    for x,z in((9.9,0),(-9,-13),(30,6),(30,-12),(30,28),(-9,10),(10,18),(11,-18)): put('lamppost',x,z,LPS)
def belt(c):
    x0,z0,x1,z1=LIM[c]; th={0:1,1:1,3:3,4:2,5:5}[c]; w=Far('BELT%d'%c,th,['top1','moss','rock']); w.per=0; cx,cz,hx,hz=(x0+x1)/2,(z0+z1)/2,(x1-x0)/2,(z1-z0)/2; r=np.random.RandomState(40+c); PH=[(r.uniform(-.045,.045)*(1+i*.8),r.uniform(-.045,.045)*(1+i*.8),r.uniform(0,6.3),1/(1+i*.7)) for i in range(7)]; T=sum(p[3] for p in PH)
    n1=lambda x,z:sum(a*sin(p*x+q*z+o) for p,q,o,a in PH)/T; n2=lambda x,z:n1(z*2.3+40,-x*2.3-17); n3=lambda x,z:n1(x*5.1-90,z*5.1+33)
    out=lambda x,z:math.hypot(max(abs(x-cx)-hx,0),max(abs(z-cz)-hz,0))
    if c in(0,1): g=lambda x,z:(lambda d:-.10+sm(4,34,d)*(3.2+4.2*n1(x,z)+1.2*n2(x,z))+sm(30,120,d)*(15+15*n1(x*.8,z*.8+30)+3.5*n2(x,z)))(out(x,z))
    elif c==5: g=lambda x,z:(lambda d:-.10+sm(5,30,d)*(3+3*n1(x,z))+sm(24,120,d)*(36+44*n1(x*.8,z*.8+30)+13*n2(x,z)+7*n3(x,z)))(out(x,z))
    elif c==4: g=lambda x,z:(lambda d:-17.5+sm(62,82,d)*(3+2*n1(x,z))+sm(74,140,d)*(24+16*n1(x*.8,z*.8+30)+4*n2(x,z)))(out(x,z))
    else:
        IS=[]; 
        for i in range(11):
            a=i*2*pi/11+r.uniform(-.15,.15); q=r.uniform(44,96); R=r.uniform(18,34)*(.7+q/160); IS.append((cx+sin(a)*(hx+q),cz+cos(a)*(hz+q),R,R*r.uniform(.42,.75)))
        def g(x,z):
            y=-6.
            for a,b,R,H in IS:
                d=math.hypot(x-a,z-b)/R
                if d<1: y+=(H+6)*(1-sm(0,1,d))
            return y+(n2(x,z)*2.2+n3(x,z)*1.4)*sm(-3,5,y)
    w.g=g; D=[-3. if c!=4 else 0.,2]
    while D[-1]<150: D.append(D[-1]+max(4.2,D[-1]*.10))
    D=np.array(D); NA=104; A=np.arange(NA+1)*2*pi/NA
    def pt(a,d):      # the rim of the course is a box with round corners, and gets rounder further out
        s_,c_=sin(a),cos(a); q=min((hx+1e-9)/max(abs(s_),1e-6),(hz+1e-9)/max(abs(c_),1e-6)); return cx+s_*q+s_*d*1.0,cz+c_*q+c_*d
    P=[[pt(a,d) for a in A] for d in D]; Y=np.array([[g(*p) for p in q] for q in P]); N=[[nrm3(g,*p,.8) for p in q] for q in P]
    for j in range(len(D)-1):
        for i in range(NA):
            K=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
            if c==3 and max(Y[k] for k in K)<-2.: continue
            for t in(((0,1,2),(0,2,3)) if (i+j)%2 else ((0,1,3),(1,2,3))):
                k3=[K[k] for k in t]; q=[(P[k[0]][k[1]][0],Y[k],P[k[0]][k[1]][1]) for k in k3]; ns=[N[k[0]][k[1]] for k in k3]; mx,mz=np.mean([p[0] for p in q]),np.mean([p[2] for p in q]); up=nrm3(g,mx,mz,3.)[1]; my=np.mean([p[1] for p in q])
                m=('rocksnow' if up<.80 else 'snow') if c==5 else 'sand' if c==3 and my<1.6 else 'cobble' if c==4 and D[j]<62 else 'rock' if up<(.74 if c==3 else .60) else 'moss' if D[j]>58 else 'top1'
                uv=[(p[0]*8+p[2]*5,-p[1]*8-p[2]*3) if m[:4]=='rock' else (p[0]*(16 if m!='moss' else 9),p[2]*(16 if m!='moss' else 9)) for p in q]
                if np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))[1]<0: q=q[::-1]; ns=ns[::-1]; uv=uv[::-1]
                w.quad(q,m,solid=False,uv=uv,ns=ns,cut=999)
    put=lambda m,x,z,s,q=None,dy=-.12:w.items.append([m,x,g(x,z)+dy,z,r.randint(0,360) if q is None else q,s]); used=[]; free=lambda x,z,q:all(math.hypot(x-a,z-b)>q+e for a,b,e in used)
    def spot(d0,d1):
        a=r.uniform(0,2*pi); return pt(a,r.uniform(d0,d1))
    WL=[('plaster','win'),('wallv','winv'),('stripe','wins'),('bricks','win')]; RO=['roofr','roofb','roofg','roofr'] if c!=5 else ['snow']*4
    n=0; go=0
    while n<{0:9,1:12,3:10,4:0,5:9}[c] and go<4000:      # houses
        go+=1; x,z=spot(15,78) if c!=4 else spot(17,96); nx,nz=((2,2),(3,2),(2,3))[r.randint(3)]; y=min(g(x+a,z+b) for a in(-nx*2,0,nx*2) for b in(-nz*2,0,nz*2)); hi=max(g(x+a,z+b) for a in(-nx*2,0,nx*2) for b in(-nz*2,0,nz*2))
        if hi-y>4.2 or (c==3 and y<1.) or not free(x,z,7. if c!=4 else 5.6): continue
        used.append((x,z,7. if c!=4 else 5.6)); n+=1; y=y+(hi-y)*.55; wl=WL[r.randint(4)]; h=r.choice([4.6,5.4,8.6]) if c!=4 else r.choice([8.6,10.,12.6]); ax='x' if nx>=nz else 'z'; KD.house(w,x-nx*2,z-nz*2,x+nx*2,z+nz*2,h,r.uniform(2.6,3.6),*wl,RO[r.randint(4)],ax,y=y); w.box(x-nx*2-.18,y-5.,z-nz*2-.18,x+nx*2+.18,y+.35,z+nz*2+.18,'cobble','cobble'); KD.stack(w,x+nx*2-1.2,y+h+.3,z-.9,.6,3.6,smoke=1. if n%2 else 0)
    TR={0:('tree','treeg','treeo','treep','tree','treeg'),1:('tree','treeg','treeg','treep','tree','treeo'),3:('palm','treeg','palm','tree'),4:('treeg','tree','treeo'),5:('pine',)}[c]; n=go=0
    while n<{0:120,1:135,3:60,4:70,5:125}[c] and go<9000:
        go+=1; x,z=spot(5,110) if r.rand()<.62 else spot(5,42)
        if c==4: x,z=spot(70,125)
        d=out(x,z); s_=r.uniform(1.5,2.5)*(1+d/150)
        if (c==3 and g(x,z)<1.4) or nrm3(g,x,z,1.5)[1]<.72 or not free(x,z,2.6): continue
        used.append((x,z,1.2+d*.016)); n+=1; put(TR[r.randint(len(TR))],x,z,s_)
    if c==4: town_(w,r,cx,cz,hx,hz,g,out,put)
    if c in(0,1):
        for i in range(46): x,z=spot(3,30); free(x,z,1.6) and put(('bush','bushp','bushy')[i%3],x,z,r.uniform(1.3,2.2))
    if c==3: a,b,R,H=max(IS,key=lambda q:-q[2]); w.lh=(a,b)
    return w
PL=[room,garden,town,harbor,cellar,snow,hall,island_]
# ------------------------------------------------------------------ light, and out with it
def water_(w,g):
    """the skin of the water: every corner knows how deep it is there and how far the shore is"""
    from scipy.ndimage import distance_transform_edt as edt
    lv,(x0,z0,x1,z1),kind=w.wet; global WST; WST=.5 if kind==3 else 1.; X=np.linspace(x0,x1,int((x1-x0)/(1. if kind<2 else 2 if kind==2 else .5))+1); Z=np.arange(z1,z0-.01,-WST) if z1-z0<60 or kind==3 else np.r_[np.arange(z1,-60,-1.),rows(-60,z0,2,60)]; V=[];ix=[]
    d=np.array([[lv-g(x,z) if g and z>-104 else 9. for x in X] for z in Z]) if kind!=2 else np.full((len(Z),len(X)),9.); D3=np.concatenate([d,d,d],1) if kind==0 else d; SH=np.minimum(edt(D3>.03),6.); SH=SH[:,len(X):2*len(X)] if kind==0 else SH
    if kind==3:
        from scipy.ndimage import gaussian_filter as gf; d=np.where(d>0,np.maximum(gf(d,1.),.02),d); SH=np.minimum(gf(edt(d>.03),1.3)*.8,6.)
    for j,z in enumerate(Z):
        for i,x in enumerate(X): k=min(1,max(0,d[j,i]/(3.2 if kind!=3 else 1.5))); c_=[int(a*(1-k)+b*k) for a,b in zip((84,206,222) if kind!=3 else (70,196,206),(24,112,196) if kind!=3 else (14,84,160))]; V.append((x,0.,z,x/4,-z/4,float(np.clip(d[j,i],-1,9)),1.+float(SH[j,i]),c_[0]|c_[1]<<8|c_[2]<<16|235<<24))
    n=len(X)
    for j in range(len(Z)-1):
        for i in range(n-1):
            if max(d[j,i],d[j,i+1],d[j+1,i],d[j+1,i+1])<=0: continue
            a=j*n+i; ix+=[a,a+1,a+n+1,a,a+n+1,a+n]
    v=np.zeros(len(V),[('p','<f4',7),('c','<u4')]); v['p']=[q[:7] for q in V]; v['c']=[q[7] for q in V]; assert len(V)<65536
    return struct.pack('<4i2f2i',len(V),len(ix),kind,0,lv,0.,0,0)+v.tobytes()+np.array(ix,'<u2').tobytes()+b'\0'*(len(ix)%2*2)
def make(t):
    t0=time.time(); w=PL[t]() if t<10 else belt(t-10); w.clean(); pre=f'{OUT}b{t}' if t<10 else f'{Q.R3}s{t-10}'; say=lambda *a:print(t,w.name,*a,round(time.time()-t0),'s',flush=True); size=lambda m:B.SIZE.get(m,(64,64)); mc={q:Q.lin(B.TINY.get(q,np.full((1,1,3),160.))/255).mean((0,1)) for q in w.mats}
    gt=[];kol=[]
    for m,P,n in w.F:
        for a,b,c in world3.tri(P): gt.append(P[[a,b,c],:3]); kol.append(mc[w.mats[m]])
    gt=np.array(gt); kol=np.array(kol)
    if t==7: q_=gt.mean(1); mp=np.array([w.mats[m]=='mapg' for m,P,n in w.F for _ in world3.tri(P)]); kol=np.array([w.kolf(p[0],p[2]) if f else k for p,k,f in zip(q_,kol,mp)]); Q.ENV[7]=((1,1,1),(1.15,1.12,1.05),(3.3,3.05,2.6),60,16,.045,.32,200)
    if getattr(w,'open_ceiling',0): k=~((gt[:,:,1]>16.05).all(1)|(gt[:,:,1].min(1)>16.)); gt,kol=gt[k],kol[k]
    occ=[gt]; OC=[kol]
    for m,x,y,z,yaw,s in w.items: P,c=shape_(m); occ.append(B.place(P,x,y,z,yaw,s)); OC.append(Q.lin(np.clip(np.asarray(c,float),0,1)))
    for m,x,y,z,yaw,s,R,T_ in getattr(w,'occ_',[]):
        if R: q=[(a*R,b*T_*(1 if e else .62),c*R*.8-(1.3 if m=='castle' else .25)) for e in(0,) for b in(0,1) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))]; f=[(0,1,2),(0,2,3),(4,5,6),(4,6,7)]+[u for i in range(4) for u in((i,(i+1)%4,(i+1)%4+4),(i,(i+1)%4+4,i+4))]; P=np.array([[q[i] for i in u] for u in f]); c=np.full((len(f),3),.6)
        else: P,c=shape_(m)
        occ.append(B.place(P,x,y,z,yaw,s)); OC.append(Q.lin(np.clip(np.asarray(c,float),0,1)))
    if w.veil: occ.append(np.array(w.veil,float)); OC.append(np.full((len(w.veil),3),.3))
    A=np.concatenate(occ); K=np.minimum(np.concatenate(OC),.75); A_=[A];K_=[K]
    for s in(-1,1) if t<10 else ():
        q=A+[s*PER,0,0]; k=(q[:,:,0].max(1)>-40)&(q[:,:,0].min(1)<PER+40); A_.append(q[k]); K_.append(K[k])
    A=np.concatenate(A_); K=np.concatenate(K_); say(len(w.F),'pieces',len(A),'shade')
    lamps=[(x+s,y,z,*(np.array(c)*2.6),r*1.5,.5) for x,y,z,r,c in w.glow for s in(-PER,0,PER) if -20<x+s<PER+20]; sun=world3.SUN; v=np.array(getattr(w,'sun',sun),float); world3.SUN=v/np.linalg.norm(v); e0=Q.ENV[w.theme]
    if t==0: Q.ENV[0]=(e0[0],e0[1],(4.6,3.6,2.5),9,24,.03,.62,70)
    if t==4: Q.ENV[4]=((.40,.42,.50),(.55,.52,.60),(0,0,0),6,20,.42,.36,6.)
    if t==6: Q.ENV[4]=(e0[0],e0[1],(0,0,0),9,24,.42,.60,6.)
    try: I=w.bake_m(A,want=18 if t<7 else 44 if t==7 else 5,pages=3,rays=int(os.environ.get('RAYS','40')),S=2048,lamps=lamps,kol=K)
    finally: world3.SUN=sun; Q.ENV[w.theme]=e0
    say(len(I),'pages',round(w.density,1)); gb=world3.ground(w,size)
    for k in range(len(I)): c=np.clip(Q.srgb(np.clip(I[k][...,:3]/4,0,1)),0,1)*255+(np.random.RandomState(k).rand(2048,2048,1)-.5); MO.jpeg(f'{pre}_{k}.tx',np.concatenate([c,I[k][...,3:]*255],-1),1024,1024,90,1,.8,0,88)
    wb=water_(w,getattr(w,'gw',None) or getattr(w,'g',None)) if w.wet else b''; phone.write(f'{pre}.bin',struct.pack('<4i',len(gb),len(wb),len(I),0)+gb+wb)
    # how bright it is round each thing
    it=[]
    if w.items:
        world3.SUN=v/np.linalg.norm(v); q=[]
        for m,x,y,z,yaw,s in w.items: P,_=shape_(m); r_=max(.6,np.abs(P[...,[0,2]]).max()*s)+.4; h=P[...,1].max()*s*.6; q+=[(x+sin(a)*r_,y+h,z+cos(a)*r_) for a in np.arange(8)*pi/4]
        b=w.shine(np.array(q),np.tile([[0,1.,0]],(len(q),1)),np.ones(len(q)),A,16,lamps).mean(1).reshape(-1,8); world3.SUN=sun; ref=.8 if t==0 else .6 if t in(4,6) else 1.45; it=[int(256*np.clip(np.sort(v_)[4:].mean()/ref,.5,1.2)) for v_ in b]
    if t==7:
        global MAPH; MAPH=(w.rh,w.ph); open(TMP+'maph','wb').write(pickle.dumps(MAPH)); c,s_=mappic(M_,w); Q.Image.fromarray(np.uint8(c)).save(TMP+'map.png'); l=np.sqrt(1+(s_**2).sum(-1,keepdims=True)); MO.jpeg(OUT+'mapg.tx',c,512,384,90,1,.92,.0,88); s_=s_[::2,::2]; l=l[::2,::2]; MO.jpeg(OUT+'mapg.nx',np.concatenate([s_/l*127.5+127.5,np.full(s_.shape[:2]+(1,),128.)],-1),512,384,86,1,.5,0)
    say('done',w.count); return t,w.mats,[(m,x,y,z,yaw,s,l) for (m,x,y,z,yaw,s),l in zip(w.items,it)],getattr(w,'fire',[]),[(q[1],q[2],q[3]) for q in w.props if q[0]>=100],getattr(w,'beam',None),getattr(w,'clockface',None)
def start():
    global M_
    M0=pickle.load(open(TMP+'mats_cat','rb')); M0['rock']=M0['rocksnow']=np.zeros((512,512,3)); M0['mapg']=np.full((512,512,3),120.); M=Q.surfaces(M0); Q.SRC=[None]; MT={m:(np.asarray(Q.Image.fromarray(np.uint8(np.clip(M[m][0][...,:3],0,255))).resize((v.shape[1],v.shape[0]),Q.Image.LANCZOS),float) if m in M else v) for m,v in M0.items()}
    ps=inspect.getsource(C.prepare).replace('exec(s,B.__dict__)','SRC_[0]=s; exec(s,B.__dict__)'); C.SRC_=Q.SRC; exec(ps,C.__dict__); Q.prep(MT); M_=M; return M
def belts():
    D={k-10:v for k,v in pickle.load(open(TMP+'far3','rb')).items() if k>=10}; used=sorted({m for a in D.values() for m in a[1]}); mo=sorted({q[0] for a in D.values() for q in a[2]}); F=lambda v:f'{v:.3f}f'
    o=['// made by tools/far3.py: what lies round the courses','static const char *const SM[]={'+','.join(f'"m_{m}.tx"' for m in used)+'};','static const char *const SO[]={'+','.join(f'"{m}"' for m in mo)+'};',f'enum {{ NSO={len(mo)} }};','typedef struct { u8 m; float x, y, z, yaw, s; } Sit; typedef struct { float x, y, z; } Sp;']
    for c,a in D.items(): o+=[f'static const u8 SM{c}[]={{'+','.join(str(used.index(m)) for m in a[1])+'};',f'static const Sit SI{c}[]={{'+','.join(f'{{{mo.index(m)},{F(x)},{F(y)},{F(z)},{F(yaw)},{F(s)}}}' for m,x,y,z,yaw,s,l in a[2])+'};',f'static const Sp SS{c}[]={{'+','.join('{'+','.join(F(v) for v in p)+'}' for p in a[4] or [(0,-99,0)])+'};']
    o.append('static const struct { const u8 *m; int nm; const Sit *i; int ni; const Sp *s; int ns; } BELT[9]={'+','.join(f'{{SM{c},{len(D[c][1])},SI{c},{len(D[c][2])},SS{c},{len(D[c][4])}}}' if c in D else '{0}' for c in range(9))+'};'); g=Q.H+'/../modern/gen_3d/'; os.makedirs(g,exist_ok=True); open(g+'belt.h','w').write('\n'.join(o)+'\n')
def table():
    belts() if max(pickle.load(open(TMP+'far3','rb')))>=10 else None
    D={k:v for k,v in pickle.load(open(TMP+'far3','rb')).items() if k<10}; used=sorted({m for a in D.values() for m in a[1]}); o=['// made by tools/far3.py','static const char *const FM[]={'+','.join(f'"m_{m}.tx"' if m!='mapg' else '"mapg.tx"' for m in used)+'};']; F=lambda v:f'{v:.3f}f'
    o.append('typedef struct { short m; float x, y, z, yaw, s; short l; } Fit; typedef struct { float x, y, z; } Fp;')
    for t,a in D.items():
        o.append(f'static const u8 FM{t}[]={{'+','.join(str(used.index(m)) for m in a[1])+'};'); o.append(f'static const Fit FI{t}[]={{'+','.join(f'{{X_{m},{F(x)},{F(y)},{F(z)},{F(yaw)},{F(s)},{l}}}' for m,x,y,z,yaw,s,l in a[2] or [('fish',0,-99,0,0,1,0)])+'};')
        for n,k in(('FF',3),('FS',4)): o.append(f'static const Fp {n}{t}[]={{'+','.join('{'+','.join(F(v) for v in p)+'}' for p in a[k] or [(0,-99,0)])+'};')
    o.append('static const struct { const u8 *m; int nm; const Fit *i; int ni; const Fp *f; int nf; const Fp *s; int ns; Fp beam, clock; } FAR3[8]={'+','.join(f'{{FM{t},{len(D[t][1])},FI{t},{len(D[t][2])},FF{t},{len(D[t][3])},FS{t},{len(D[t][4])},{{{",".join(F(v) for v in D[t][5] or (0,-99,0))}}},{{{",".join(F(v) for v in D[t][6] or (0,-99,0))}}}}}' if t in D else '{0}' for t in range(8))+'};'); 
    if os.path.exists(TMP+'maph'):
        a,b=pickle.loads(open(TMP+'maph','rb').read()); o.append('static const short ROADH[]={'+','.join(str(round(v*4096)) for v in a)+'},MAPTH[]={'+','.join(str(round(v*4096)) for v in b)+f'}}; /* how high the way and the things on the map lie */\n#define MAPSEA {MSEA}f')
    os.makedirs(GEN,exist_ok=True); open(GEN+'far3.h','w').write('\n'.join(o)+'\n')
    for m in used:
        if m=='mapg': continue
        for e in('tx','nx'):
            s=f'{Q.R3}m_{m}.{e}'; d=f'{OUT}m_{m}.{e}'
            if os.path.exists(s) and not os.path.exists(d): os.link(s,d)
            elif not os.path.exists(s): print('no',s)
        if m[:3]=='win':
            for e in('tx','nx'): s=f'{Q.R3}m_{m}n.{e}'; d=f'{OUT}m_{m}n.{e}'; os.path.exists(d) or os.link(s,d)
if __name__=='__main__':
    Q.THR=int(os.environ.get('THR','4')); start(); f=TMP+'far3'
    for t in [int(a) for a in sys.argv[1:]] or range(8): a=make(t); import fcntl; lk=open(f+'.lk','w'); fcntl.flock(lk,fcntl.LOCK_EX); D=pickle.load(open(f,'rb')) if os.path.exists(f) else {}; D[t]=a; o_=open(f,'wb'); pickle.dump(D,o_); o_.close(); lk.close()
    table()
