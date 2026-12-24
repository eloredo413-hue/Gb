"""The places of Shaggy Cat 3DS, larger and better furnished than those of the DS game they come from. x: right, y: up, z: towards the start. One block is about as tall as the cat; jumps reach 2, 3 and 5 blocks."""
import numpy as np
from world import *
sin,cos,pi=np.sin,np.cos,np.pi
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def house(w,x0,z0,x1,z1,h,rh,wall,win,roof,axis='x',door=None,y=0,plain=None):
    """walls of 4-block pieces, windows between"""
    for a,b in(((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))):
        L=np.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(round(L/4))); w.wall(a,b,y,y+h,wall,vis=False)
        for i in range(n):
            p=[a[k]+(b[k]-a[k])*i/n for k in(0,1)]; q=[a[k]+(b[k]-a[k])*(i+1)/n for k in(0,1)]; m=win if i%2==(n%2==0) or n==1 else wall
            if door is not None and a==(x0,z1) and i==door: m='door'
            yy=y
            while yy<y+h-.01: t=min(4,y+h-yy); w.wall(p,q,yy,yy+t-(.12 if yy+t>y+h-.01 else 0),m if yy==y or m!='door' else win,solid=False,uv=[(0,64),(64,64),(64,64-t*16),(0,64-t*16)],ks=(.86,1)); yy+=t
    w.gable(x0,z0,x1,z1,y+h,rh,roof,plain or wall,axis)
def hid(w,f,*a,**k):
    """a shape for the paws only: a model stands there and shows what it looks like"""
    n=len(w.R); getattr(w,f)(*a,**k); del w.R[n:]
def big(w,m,x,y,z,yaw=0,size=4.): w.props.append((m,x,y,z,yaw,size,0))
def clipped(P,A,O):
    """the part of a flat piece (rows: place, picture, light) inside a convex outline seen from above"""
    mx,mz=np.mean(O,0)
    for (x0,z0),(x1,z1) in zip(O,O[1:]+O[:1]):
        sg=-1 if (x1-x0)*(mz-z0)-(z1-z0)*(mx-x0)>0 else 1; q=[]; f=lambda p:sg*((x1-x0)*(p[2]-z0)-(z1-z0)*(p[0]-x0))
        for i,p in enumerate(P):
            r=P[(i+1)%len(P)]; a,b=f(p),f(r)
            if a<=0: q.append(p)
            if (a<0)!=(b<0) and a!=0 and b!=0: q.append(p+(r-p)*a/(a-b))
        P=q
        if len(P)<3: return []
    return P
def oval(cx,cz,rx,rz=None,e=2.,wob=.045,n=44,ph=0.):
    """a round outline, against the clock seen from above; e: 2 round, more: a long shape with round corners"""
    rz=rz or rx; o=[]
    for i in range(n): a=-2*pi*i/n; s=lambda t:np.sign(t)*abs(t)**(2/e); k=1+wob*(sin(2*a+ph)+.4*sin(3*a+ph*2)); o.append((cx+rx*k*s(cos(a)),cz-rz*k*s(sin(a))))
    return o
def patches(w,n0,L,width=1.15):
    """places of sand, path or ice in the grass: smooth round shapes, over whose rim the grass grows. L: (outline, ground, rim); n0: where the ground begins among the pieces"""
    G=[(P,U,c) for m,P,U,c in w.R[n0:]]; 
    def lay(O,mat,uvf,rim=1):
        ax,bx=min(p[0] for p in O),max(p[0] for p in O); az,bz=min(p[1] for p in O),max(p[1] for p in O)
        for P,U,c in G:
            X=[p[0] for p in P]; Z=[p[2] for p in P]
            if min(X)>bx or max(X)<ax or min(Z)>bz or max(Z)<az: continue
            up=np.array([0,.012 if rim else .02,0]); Q=clipped([np.r_[np.asarray(p,float),np.asarray(k,float)] for p,k in zip(P,c)],None,O)
            if len(Q)<3: continue
            nn=sum(np.cross(Q[i][:3]-Q[0][:3],Q[i+1][:3]-Q[0][:3]) for i in range(1,len(Q)-1))
            if np.linalg.norm(nn)<4e-3: continue
            for i in range(1,len(Q)-1,2):
                q=[Q[0],Q[i],Q[i+1]]+([Q[i+2]] if i+2<len(Q) else []); w.R.append((w.mat(mat),[a[:3]+up for a in q],[uvf(a) for a in q],[a[3:] for a in q]))
    for O,mat,rim in L:
        O=[np.array(p) for p in O]; k=len(O); c=np.mean(O,0); nn=[]
        for i in range(k): d=O[(i+1)%k]-O[i-1]; m=np.array([-d[1],d[0]]); m/=np.linalg.norm(m); nn.append(m if m@(O[i]-c)>0 else -m)
        out=[p+m*width*.62 for p,m in zip(O,nn)]; inn=[p-m*width*.38 for p,m in zip(O,nn)]; l=[np.linalg.norm(O[(i+1)%k]-O[i]) for i in range(k)]; T=sum(l)*16; sc=max(1,round(T/64))*64/T; s=0
        for i in range(k):
            j=(i+1)%k; a,b,p,q=out[i],out[j],inn[i],inn[j]; e=(b-a)/np.linalg.norm(b-a); t=np.array([-e[1],e[0]]); t=t if t@(p-a)>0 else -t; L0,h=np.linalg.norm(b-a),(p-a)@t; s0,s1=s,s+l[i]*16*sc; s=s1
            lay([tuple(v) for v in(a,p,q,b)],rim,lambda v,a=a,e=e,t=t,L0=L0,h=h,s0=s0,s1=s1:np.array([s0+(s1-s0)*np.clip(((v[[0,2]]-a)@e)/L0,0,1),np.clip(((v[[0,2]]-a)@t)/h,0,1)*15.6+.2]))
        w.__dict__.setdefault('fills',[]).append((inn,mat))
    for O,mat in w.fills: lay([tuple(p) for p in O],mat,lambda v:np.array([v[0]*16,v[2]*16]),0)
    w.fills=[]
def land(w,f,x0,z0,x1,z1,st,mat,round_,k=3):
    """a landscape whose squares are k times finer near the ponds. round_: (x, z, reach). where fine meets coarse the fine edge follows the coarse one, so there is no gap"""
    F=lambda i,j:any(abs(x0+(i+.5)*st-a)<c and abs(z0+(j+.5)*st-b)<c for a,b,c in round_); nx,nz=int(round((x1-x0)/st)),int(round((z1-z0)/st))
    H={}
    def h(x,z):                                                           # fine corners on a coarse edge lie on the straight line between its ends
        q=(round(x,4),round(z,4))
        if q in H: return H[q]
        a,b=(x-x0)/st,(z-z0)/st; ia,ib=round(a),round(b); ea,eb=abs(a-ia)<1e-6,abs(b-ib)<1e-6; y=f(x,z)
        if ea!=eb:
            if ea: j=int(np.floor(b)); edge=not(0<ia<nx and F(ia-1,j) and F(ia,j)); p,q0,t=(x,z0+j*st),(x,z0+j*st+st),b-j
            else: i=int(np.floor(a)); edge=not(0<ib<nz and F(i,ib-1) and F(i,ib)); p,q0,t=(x0+i*st,z),(x0+i*st+st,z),a-i
            if edge: y=f(*p)*(1-t)+f(*q0)*t
        H[q]=y; return y
    for j in range(nz):
        for i in range(nx): a,b=x0+i*st,z0+j*st; w.terrain(h if F(i,j) else f,a,b,a+st,b+st,st/k if F(i,j) else st,mat,steep=None)
    w.fh=f
def carpet(w,x0,z0,x1,z1,a,b,c,d,floor,rug,y=.05):
    """a floor with a hole in it, and the carpet lying in the hole: never two surfaces in the same place, so nothing flickers"""
    w.quad([(x0,0,z1),(x1,0,z1),(x1,0,z0),(x0,0,z0)],floor,vis=False)
    for p,q,r,s in((x0,z0,x1,b),(x0,d,x1,z1),(x0,b,a,d),(c,b,x1,d)): w.quad([(p,0,s),(r,0,s),(r,0,q),(p,0,q)],floor,cut=8.7,solid=False)
    w.quad([(a,y,d),(c,y,d),(c,y,b),(a,y,b)],rug,cut=8.7,uv=[(0,(d-b)*16),((c-a)*16,(d-b)*16),((c-a)*16,0),(0,0)])
    for p,q in(((a,d),(c,d)),((c,d),(c,b)),((c,b),(a,b)),((a,b),(a,d))): w.quad([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],y,q[1]),(p[0],y,p[1])],rug,solid=False,k=.8,uv=[(0,2),(16,2),(16,1),(0,1)])
def basket(w,x,z,y=0):
    """the shape of his basket for the paws: round, a rim to step over, a cushion inside"""
    p=lambda r,i,h:(x+sin(i*pi/5)*r,y+h,z+cos(i*pi/5)*r)
    for i in range(10): w.quad([p(1.44,i,-.1),p(1.44,i+1,-.1),p(1.44,i+1,.80),p(1.44,i,.80)],w.mats[0],vis=False); w.quad([p(1.16,i,.80),p(1.44,i,.80),p(1.44,i+1,.80),p(1.16,i+1,.80)],w.mats[0],vis=False); w.quad([(x,y+.42,z),p(1.2,i,.42),p(1.2,i+1,.42)],w.mats[0],vis=False)
    w.shade(x,z,y+.03,1.6)
def stairs(w,x,z,dx,dz,n,y,rise,wide,top,side,deep=1.2,base=None):
    for i in range(n): a=x+dx*i*deep; b=z+dz*i*deep; hx=wide/2 if dz else deep/2; hz=wide/2 if dx else deep/2; w.box(a-hx,(y-.4) if base is None else base,b-hz,a+hx,y+rise*(i+1),b+hz,top,side)
def fence(w,x0,z0,x1,z1,h,mat,t=1.5):
    """a hedge all round"""
    for a in((x0-t,z0-t,x1+t,z0),(x0-t,z1,x1+t,z1+t),(x0-t,z0,x0,z1),(x1,z0,x1+t,z1)): w.box(a[0],-1,a[1],a[2],h,a[3],mat,mat,fl=0,sfl=NOGRAB,skip='')
def doorleaf(w,x,y,z,d=1):
    """the frame of an open door, and the leaf with everything behind it: one solid wedge without a corner to get caught in. d: 1 looks to +z, -1 to -z"""
    for P in(((-1.32,0),(-1.32,.45),(-1.,.45),(-1.,0)),((1.,0),(1.,.55),(2.35,2.12),(2.62,1.95),(2.62,0))): w.prism([(x+a*d,z+b*d) for a,b in P],y,y+3.1)
def tree(w,x,z,s=1.3,m=0,y=None,top=1e9): w.prop(m,x,z,y,yaw=(x*37+z*11)%360,size=s,r=.38*s/1.3,h=2.9*s,climb=True,top=top,big=1)
# ------------------------------------------------------------------ the yard at home
def yard():
    w=World('HOME',1,['grass','path'],water=-.55); w.lim=(-27.5, -27.5, 27.5, 27.5); w.start=(0,0,17)
    def f(x,z): r=np.hypot(x-17,z-8); return .9*sm(20,27,max(abs(x),abs(z)))+(-2.6*(1-sm(3.4,7,r)))
    n0=len(w.R); land(w,f,-28,-28,28,28,4,'grass',[(17,8,9)]); patches(w,n0,[(oval(17,8,7.6,ph=1.),'sand','lip1s'),(oval(0,12,2.7,17.8,5,.0,56),'path','lip1p'),(oval(-9.4,2,10.6,2.7,5,.0,48),'path','lip1p')]); fence(w,-28,-28,28,28,4.2,'hedge')
    house(w,-10,-22,10,-9,8,5,'plaster','win','roofr',door=2); w.box(-5,0,-9,5,.6,-5.6,'floor','wood'); w.box(-5.3,4.2,-9,5.3,4.6,-5.2,'roofb','plaster',bot=True)
    for x in(-4.4,4.4): w.box(x-.34,.6,-6.74,x+.34,.8,-6.06,'plaster','plaster'); w.drum(x,-6.4,.25,.8,4.2,6,'plaster','plaster',cap=False); w.cyl.append((x,-6.4,.3,.6,4.2,1))      # well inside the deck and under the roof
    w.box(5.4,0,-9,8.4,2.2,-6.6,'wood','wood'); w.box(8.5,0,-9,10,3.6,-7,'toy','toy')
    w.box(-22,0,-24,-15,3,-17,'stone','stone'); w.box(-20.5,3,-22.5,-16.5,3.4,-18.5,'cobble','cobble')                                                # an old well house base
    w.ramp(-15,-22.5,-10.6,-18.5,3,0,'x','path','stone')
    w.box(19,0,-22,26,1.6,-15,'snow','ice',lip='lip5'); w.box(21,1.6,-22,26,3,-18,'snow','ice',lip='lip5')
    for x,z in((-20,12),(-12,19),(22,-6),(-23,-4),(9,20)): tree(w,x,z)
    for x,z in((-24,24),(24,24.5),(-8,24.5)): tree(w,x,z,1.15)
    for m,x,z,s,r in((1,-15,20,1.2,30),(2,-17,7.5,1.2,10),(2,-15,8.4,1.1,-15),(2,-19,6.8,1.3,20),(5,23.2,14.2,1.2,0),(5,-24,20,1.4,0),(1,12,-3.4,1.,80),(1,-6.6,-4,.9,0),(1,20.4,18.6,1.4,40),(1,-26,2,1.4,10),
        (6,-3.6,-3.6,1.2,0),(6,3.6,-3.6,1.2,0),(6,-6.4,-7.9,1.,0),(7,5.4,10,1.3,20),(7,-22,8,1.4,-30),(8,-9.6,12.6,1.4,25),(5,-8.2,14,1.1,0),(5,-10.8,13.8,.9,0)): w.prop(m,x,z,yaw=r,size=s)
    for x,z,r in((-3.4,18.2,90),(-3.4,15.4,90),(-3.4,12.6,90),(3.4,18.2,90),(3.4,15.6,90),(5.,8.4,0),(-5.4,5.2,0),(-8.2,5.2,0),(-11,5.2,0),(-5.4,-1.2,0),(-8.2,-1.2,0)): w.prop(3,x,z,yaw=r,size=1.3)
    # boxes of flowers under the windows, a chimney, a pergola over the way
    for x in(-8,8): w.box(x-1.5,4.5,-9,x+1.5,5.,-8.4,'ivy','wood',bot=True)
    w.box(5.6,8.4,-19.4,7.4,13.6,-17.6,'stone','bricks'); [w.box(x-.2,0,z-.2,x+.2,4.6,z+.2,'wood','wood',skip='tb') for x in(-2.7,2.7) for z in(8.4,10.6)]; [w.box(-3.4,4.6,z-.18,3.4,4.9,z+.18,'wood','wood',bot=True) for z in(8.4,10.6)]; [w.box(x-.16,4.9,7.8,x+.16,5.15,11.2,'ivy','ivy',bot=True) for x in(-2.4,-.8,.8,2.4)]
    w.box(-19,.0,.2,-15,.5,3.8,'plank1','fill1'); w.box(14.5,-3,1.4,19.5,.35,4,'floor','wood')
    P=w.put; P('portal',-17,2,a=1); P('portal',0,-7.2,a=2); P('portal',17,2.6,a=3); P('portal',0,-15.5,a=4,dy=0); P('portal',23.5,-20,a=5); P('portal',-18.5,-20.5,a=6); P('portal',-17.8,-12,a=7)
    w.box(-3,12.2,-17.2,3,13.1,-13.8,'floor','wood'); w.obj[-4]=('portal',0,13.1,-15.5,0,4,0,0,0)                                                    # on the ridge of the roof
    P('door',0,-8.85,y=.6,a=8); doorleaf(w,0,.6,-9); P('sign',4.8,12.4,a=0); P('sign',-13.5,4.6,a=1); P('sign',6.6,-3.6,a=2); P('sign',-8,-7,a=3); P('spring',8.8,-4.6,a=30); w.ring(0,9,2.4,6); w.fish((17,14),(13.2,4.6),(12.5,8),(-20,12))
    P('sign',12.6,14.6,a=11); [P('fish',17+sin(a)*2.2,8+cos(a)*2.2,y=-2.,dy=0) for a in(0,1.57,3.14,4.71)]; w.put('fish',0,-3,5.6); w.put('fish',2,-7,5.6); w.put('fish',-2,-7,5.6); return w
# ------------------------------------------------------------------ 1
def garden():
    w=World('GARDEN HILL',1,['grass','path'],water=-.7); w.lim=(-35.5, -79.5, 35.5, 35.5); w.start=(0,0,31)
    def f(x,z): m=max(abs(x),z,-z-44); return 1.6*sm(28,36,m)+(-3.4*(1-sm(4,9,np.hypot(x-22,z-20))))+(-3.2*(1-sm(5,9.5,np.hypot(x+21,z+60))))+.5*sin(x*.21)*cos(z*.19)*sm(20,26,np.hypot(x,z+10))*(1-sm(28,30,m))*sm(34,42,abs(z+38)+34)*sm(9.5,15,np.hypot(x+21,z+60))
    n0=len(w.R); land(w,f,-36,-80,36,36,4,'grass',[(22,20,10.5),(-21,-60,11)]); patches(w,n0,[(oval(22,20,8.7),'sand','lip1s'),(oval(-21,-60,9.3,8.7,ph=2.),'sand','lip1s'),(oval(0,24.4,2.8,12.6,5,0.,48),'path','lip1p'),(oval(0,-41.5,2.8,10.,5,0.,44),'path','lip1p')]); fence(w,-36,-80,36,36,5,'hedge')
    # a hedge with a way through it, and the orchard behind
    for x0,x1 in((-36,-4.2),(4.2,36)): w.box(x0,-1,-38.6,x1,3.4,-37,'hedge','hedge',sfl=NOGRAB)
    for x in(-3.8,3.8): w.box(x-.36,-.5,-38.2,x+.36,4.6,-37.4,'wood','wood')
    w.box(-4.8,4.6,-38.3,4.8,5.1,-37.3,'ivy','wood',bot=True)
    w.prop(0,0,-60,size=5.5,r=1.55,h=12); w.drum(0,-60,7,6.4,7,14,'floor','wood',lip='lip1' if 0 else None,bot=True)
    for a in(45,135,225,315): x,z=sin(np.radians(a))*5.6,-60+cos(np.radians(a))*5.6; w.box(x-.35,-.4,z-.35,x+.35,6.4,z+.35,'wood','wood',skip='t')
    w.steps(0,-60,6.95,9.8,-.1,.23,14,0,.5,.5,'plank1','wood',base=-.4)
    w.prop(4,0,-65.2,size=.85,top=8); w.box(-5.4,7,-60.4,-3.8,8.6,-58.8,'wood','wood'); w.drum(0,-60,3.3,10.2,10.7,10,'floor','wood',bot=True); w.golden('THE TREE HOUSE',0,-57.5,top=11.5)
    for i,(x,z) in enumerate(((-17.5,-57),(-22.4,-61.6),(-24.6,-56.4),(-17.8,-64))): w.drum(x,z,1.5,-.95,-.45,20,'top1','fill1',a0=i*.4)
    for z in(-50,-56,-62,-68): w.box(15,-.4,z-1.1,29,.7,z+1.1,'fill1','wood',ltop=.5); [w.prop((2,6,2,5)[int(-z-50)//6],x,z,yaw=x*7,size=(1.05,.95,1.1,1.)[int(-z-50)//6],top=2) for x in(17,20.4,23.8,27)]
    for x,z in((-31,-44),(30.6,-43),(-9.6,-75),(12,-75.4),(-31,-72),(31,-75)): tree(w,x,z)
    for m,x,z,s,a in((1,-8,-41,1.2,20),(1,10,-41,1.3,80),(8,-12.6,-46,1.4,20),(5,-27.6,-48.6,1.3,0),(7,11.4,-47,1.3,-25),(1,24,-76,1.3,10),(6,6.4,-50.6,1.1,0),(1,-20,-75,1.2,50)): w.prop(m,x,z,yaw=a,size=s)
    [w.put('fish',sin(a)*5,-60+cos(a)*5,y=7,dy=.8) for a in(-1.9,-1.3,-.6,0,.6,1.3,1.9)]; w.ring(-21,-60,4.4,6,y=-.5,dy=.7); w.fish((0,-35),(0,-41),(0,-45),(22,-53),(22,-59),(22,-65),(-28,-66),(30,-55)); [w.put('fish',sin(-.1+.23*(i+.5))*8.4,-60+cos(-.1+.23*(i+.5))*8.4,top=9) for i in(3,6,9,12)]
    for t,x,z in(('frog',-26,-52),('mouse',10,-54),('robo',22,-72.6),('crow',-12,-66),('dog',8,-72)): w.put(t,x,z,dy=3 if t=='crow' else 0)
    w.put('box',-10,-52,dy=2.4,b=2); w.put('milk',33,-59)
    # the hill: three terraces
    w.drum(0,-12,18,-.6,4,16,'grass','fill1','lip1'); w.drum(0,-12,12.4,4,9,14,'grass','fill1','lip1'); w.drum(0,-12,8.6,9,14,14,'top1','fill1','lip1')
    w.ramp(-2.6,5,2.6,18,4,-.05,'z','path','fill1',base=-.2,land=1.5); w.spiral(0,-12,12.1,16.2,50,122,4,9,'path','fill1',4); w.spiral(0,-12,8.3,11.9,-40,-122,9,14,'path','fill1',9)
    w.box(-3.4,14,-19,3.4,14.5,-15,'path','cobble')
    # the ivy tower and its bridge
    w.box(-31,-.5,-31,-25,12,-25,'grass','cobble','lip1',sfl=NOGRAB,skip='rf')                  # a stone tower; trellises on the two sides that face the garden, flush with the top, so that he climbs straight up over the edge
    for a,b in(((-25,-25),(-25,-31)),((-31,-25),(-25,-25))):
        p=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        for t0,t1,mt,fl_ in((0,1/6,'cobble',NOGRAB),(1/6,5/6,'trellis',CLIMB),(5/6,1,'cobble',NOGRAB)): L=6*16; w.wall(p(t0),p(t1),-.5,11 if mt=='cobble' else 12,mt,fl_,uv=[(t0*L,(11.5 if mt=='cobble' else 12.5)*16),(t1*L,(11.5 if mt=='cobble' else 12.5)*16),(t1*L,0),(t0*L,0)],ks=(.86,1))
        for t0,t1 in((0,1/6),(5/6,1)): w.wall(p(t0),p(t1),11,12,'lip1',CLIMB,uv=[(t0*96,16),(t1*96,16),(t1*96,0),(t0*96,0)])
    for q in((-25.0,-26.0),(-25.0,-30.0)): w.box(q[0],0,q[1]-.12,q[0]+.16,12.1,q[1]+.12,'wood','wood',sfl=CLIMB)
    for q in(-30.,-26.): w.box(q-.12,0,-25.,q+.12,12.1,-24.84,'wood','wood',sfl=CLIMB)
    w.box(-18,-.2,20,-10,3.6,26,'grass','fill1','lip1'); w.box(-16,3.6,20.6,-12,6.6,24,'grass','fill1','lip1')
    house(w,18,-32,28,-24,5,4,'plaster','win','roofb',door=1); w.box(28,-.2,-30,31,2.4,-26,'wood','wood'); w.box(14.6,-.2,-28,17.4,2.0,-25,'plank1','wood')
    w.drum(22,20,2.6,-4,-.2,24,'grass','fill1'); w.put('crate',22,20,b=1); w.golden('THE CRATE ON THE ISLAND',22,20,kind='crate')
    for x,z in((-6,24),(8,26),(-28,8),(-22,-6),(30,4),(28,-12),(-32,28),(13,33),(-19,33)): tree(w,x,z)
    tree(w,-8,-27,1.2); tree(w,-13.2,-3.6,1.05,top=5); tree(w,-14.,-20.,1.1,top=5)
    for m,x,z,s in((1,5,20,1.2),(1,-5,19,1.1),(5,12,22,1.4),(5,-26,16,1.6),(5,-23,19,1.2),(2,16,-22.6,1.2),(2,29,-22.8,1.2),(2,-14,27.4,1.2),(1,27.2,-19,1.3),(2,14,12,1.2),(1,-27,-10,1.2),(5,27.6,29.4,1.2),(1,-27.4,1,1.3)): w.prop(m,x,z,yaw=x*41,size=s)
    w.prop(5,0,-22.5,size=1.6,top=10); w.prop(1,7.4,-4.4,size=.9,top=10); w.prop(7,-13.6,-6.4,size=1.1,top=5,yaw=70); w.prop(6,5.6,3.6,size=1.2,top=5,yaw=20); w.prop(6,-5.6,3.6,size=1.2,top=5,yaw=-20); w.prop(8,9.6,26,size=1.3,yaw=35); w.prop(3,24,-22.6,size=1.2,yaw=0); w.prop(7,-23.6,26.4,size=1.4)
    P=w.put; P("big",0,-10.5,a=0,d=4); w.golden('KING OF THE HILL',0,-10,kind='boss'); P('spring',-16,-24,a=44); w.golden('ABOVE THE IVY',-28,-28); P('lift',-19,-27,y=8.6,a=5,b=-2,c=2,d=4)
    P('bell',-14,22); w.obj[-1]=('bell',-14,w.floor(-14,22),22,0,32,0,0,0); w.golden('RING THE BELL, RUN TO THE ROOF',23,-28,kind='time',dy=1.); w.golden('EIGHT BLUE FISH',0,14,kind='blue',dy=2.6); w.golden('FIFTY FISH',0,20,kind='fifty')
    for x,z,d in((0,3,1),(15,-12,1),(-14.6,-12,1),(-13.8,25,1),(28,-28,1),(22,14.6,.6),(-28,8,6.4),(0,-17,1)): P('blue',x,z,dy=d)
    w.ring(0,24,3,8); w.ring(22,20,4.6,6,y=-.7,dy=.5); w.ring(22,20,4.2,5,y=-3.6,dy=.7); w.fish((0,15),(0,12),(0,9),(13.5,-6),(13.5,-9),(13.5,-15),(-8.8,-7),(-8.8,-11),(-8.8,-15)); w.ring(0,-12,15.2,14); w.fish((-12,22.4),(-16,25),(20,-28),(26,-28),(-20,14),(-24,10),(30,12),(-28,-22),(-24,-18),(8,-32),(0,-33),(-8,-32),(16,29),(30,-6)); w.ring(0,-12,5.4,5,y=14)
    for t,x,z in(('mouse',10,20),('mouse',-20,12),('frog',14,16),('frog',27,12),('crow',-20,-16),('dog',12,-28),('mouse',14.8,-14),('robo',0,-25.6),('crow',26,-4)): P(t,x,z,dy=3 if t=='crow' else 0)
    P('box',-3,28,dy=2.4,a=3); P('box',3,28,dy=2.4,b=2); P('box',14.8,-19.6,dy=2.4,a=5); P('tuna',-32,-20); P('sign',2.8,27,a=4); P('milk',0,-33,dy=0); return w
def kitchen(w):
    K0,K1,Z,H=28,64,20,18; w.quad([(26,0,16),(28,0,16),(28,0,8),(26,0,8)],'floor'); w.quad([(K0,0,Z),(K1,0,Z),(K1,0,-Z),(K0,0,-Z)],'tile',cut=9); w.quad([(K0,H,-Z),(K1,H,-Z),(K1,H,Z),(K0,H,Z)],'plaster',fl=32,cut=13)
    for z0,z1 in((7,8),(16,17)): w.box(25.6,0,z0,28.4,10,z1,'wood','wood',skip='t')
    w.box(25.6,10,7,28.4,11,17,'wood','wood',bot=True)
    for a,b,y0 in(((K0,-Z),(K1,-Z),0),((K1,Z),(K0,Z),0),((K1,-Z),(K1,Z),0),((K0,Z),(K0,16),0),((K0,16),(K0,8),10),((K0,8),(K0,-Z),0)): 
        w.wall(a,b,y0,H,'plaster',NOGRAB,vis=False); w.wall(a,b,max(8,y0),H,'plaster',solid=False)
        if not y0: w.wall(a,b,0,8,'wtile',solid=False,ks=(.86,1))
    w.wall((37.4,-Z+.1),(44.6,-Z+.1),8.6,15.8,'win',solid=False,uv=[(0,64),(64,64),(64,0),(0,0)]); w.box(35.2,16,-Z,46.8,16.6,-Z+.76,'wood','wood',bot=True); [w.box(x-1.2,7,-Z,x+1.2,16,-Z+.6,'curtain','curtain',sfl=CLIMB,skip='bt') for x in(36.8,45.2)]
    big(w,15,33.5,0,-17); hid(w,'box',30,0,-20,37,6,-14,'metal','metal'); hid(w,'drum',34.94,-17,1.66,6,8.5,10,'metal','metal')
    big(w,14,47,0,-17); hid(w,'box',37,0,-20,57,6,-14,'metal','metal'); big(w,13,60.5,0,-17); hid(w,'box',57,0,-20,64,14.4,-13.9,'metal','metal',sfl=NOGRAB)
    w.box(48.4,10.6,-20,56,11.1,-17,'plank2','wood',bot=True); [w.box(x,9.6,-20,x+.4,10.6,-17.6,'wood','wood',skip='t') for x in(49.2,54.8)]; w.box(48.9,6.6,-17,51.1,11.02,-16.82,'clothr','clothr',sfl=CLIMB,bot=True)      # a cloth hangs from the shelf down to the worktop
    for x,h,a,b in((52.4,1.5,'clothb','roofb'),(54.7,2.3,'clothg','clothg')): w.drum(x,-18.5,.95,11.1,11.1+h*.8,12,'plank2',a); w.drum(x,-18.5,1.02,11.1+h*.8,11.1+h,12,'plank3',b,bot=True)
    for x,z,q in((52.4,-8.6,2.3),(56.6,-11.,4.3)): big(w,16,x,0,z,20,q); hid(w,'drum',x,z,.41*q,.84*q,q,10,'wood','wood',bot=True); hid(w,'drum',x,z,.30*q,0,.84*q,8,'wood','wood',cap=False,sfl=NOGRAB)
    big(w,17,60,0,15,-160,6.4); hid(w,'box',57.7,0,13.6,62.3,5.2,16.4,'toy','toy'); hid(w,'box',57.9,5.2,14.4,62.1,6.5,15.6,'toy','toy')
    w.quad([(39,.05,9),(53,.05,9),(53,.05,-3),(39,.05,-3)],'rug',cut=7.1,uv=[(0,192),(224,192),(224,0),(0,0)]); 
    for x,z,q in((42.6,3,3.6),(49.4,3,3.6)): big(w,18,x,.05,z,0,q); hid(w,'drum',x,z,.45*q,0,.30*q,12,'wood','wood')
    big(w,12,46,0,3); hid(w,'drum',46,3,4.4,12.4,13.2,10,'clothr','clothr',bot=True); w.golden('ON TOP OF THE FRIDGE',60.5,-17,top=15)
    P=w.put; w.ring(46,3,5,8,y=0); P('fish',27,12,y=0,dy=.8); w.fish((32,12),(36,14),(33,-10),(33,-17),(41,-16),(45,-16),(53,-18.4),(60,8),(61,2),(35,2)); w.ring(52.4,-8.6,.01,1,y=2.3); P('box',38,17,dy=2.4,a=3)
    for t,x,z in(('mouse',36,8),('mouse',56,4),('robo',46,-9),('spider',58,-4)): P(t,x,z,y=9 if t=='spider' else None,top=.5,c=4)
# ------------------------------------------------------------------ 2: a small cat in a big house
def bighouse():
    w=World('THE BIG HOUSE',0,['floor','rug'],inside=True); w.lim=(-25.5, -19.5, 63.5, 17.5); w.low=-13; w.start=(0,0,17); X,Z,H=26,20,18; w.glow=[(0,12,0,20,(.16,.12,.05)),(24,3,-2,11,(.40,.18,.05)),(46,12,1,20,(.18,.14,.07)),(33,3,-13,8,(.24,.10,.03))]; w.maptop=17
    carpet(w,-X,-Z,X,Z,-9,-5,9,9,'floor','clothr'); w.quad([(-X,H,-Z),(X,H,-Z),(X,H,Z),(-X,H,Z)],'plaster',fl=32,cut=13)
    for a,b in(((X,-Z),(-X,-Z)),((-X,Z),(X,Z)),((X,Z),(X,-Z)),((-X,-Z),(-X,Z))):
        b,a=(a,b)
        for a,b,y0 in([(a,b,0)] if not(a[0]==X and b[0]==X) else [(a,(X,8),0),((X,8),(X,16),10),((X,16),b,0)] if a[1]<b[1] else [(a,(X,16),0),((X,16),(X,8),10),((X,8),b,0)]): w.wall(a,b,y0,H,'paper',NOGRAB,vis=False); y0 or w.wall(a,b,0,4,'panel',solid=False,ks=(.8,1)); w.wall(a,b,max(4,y0),H,'paper',solid=False)
    kitchen(w)
    # windows and curtains on the far wall
    for cx in(-13,13):
        w.wall((cx-4,-Z+.1),(cx+4,-Z+.1),5,13,'win',solid=False,uv=[(0,64),(64,64),(64,0),(0,0)]); w.box(cx-7,13.6,-Z,cx+7,14.2,-Z+.76,'wood','wood',sfl=CLIMB,bot=True)      # the rail: claws hold in it, so he gets on top
        for s in(-1,1): w.box(cx+s*5.5-1.5,.4,-Z,cx+s*5.5+1.5,13.6,-Z+.7,'curtain','curtain',sfl=CLIMB,skip='bt')
    # sofa, table and chairs: round models, and simple solid shapes inside them
    big(w,9,0,0,-15.2); hid(w,'box',-7,0,-18,7,3,-11.4,'clothb','clothb'); hid(w,'box',-7,3,-19.4,7,7.4,-16.6,'clothb','clothb'); [hid(w,'box',s*8.1-1.1,0,-19.4,s*8.1+1.1,4.8,-11,'clothb','clothb') for s in(-1,1)]; hid(w,'box',-5,3,-16.6,-1,4,-13,'clothr','clothr')
    big(w,10,0,0,2.5); hid(w,'box',-7.5,6.4,-2,7.5,7,7,'rug','wood',bot=True); [hid(w,'box',x-.5,0,z-.5,x+.5,6.4,z+.5,'wood','wood',skip='t') for x in(-6.4,6.4) for z in(-1,6)]
    for x,s in((-11,1),(11,-1)): big(w,11,x,0,2.5,0 if s>0 else 180); hid(w,'box',x-1.7,2.8,.8,x+1.7,3.4,4.2,'clothr','wood',bot=True); hid(w,'box',x-s*1.86-.2,3.4,.8,x-s*1.86+.2,8,4.2,'wood','wood'); [hid(w,'box',x+i*1.36-.25,0,2.5+j*1.36-.25,x+i*1.36+.25,2.8,2.5+j*1.36+.25,'wood','wood',skip='t') for i in(-1,1) for j in(-1,1)]
    hid(w,'drum',2,2,1.6,7,7.5,10,'plaster','roofb'); hid(w,'drum',-3,3,.9,7,8.6,8,'clothg','clothg')
    # the bookshelf along the left wall, with steps of books
    w.wall((-23.4,14),(-23.4,-8),0,15,'books',CLIMB*0); w.S=w.S; [w.box(-23.6,y-.4,-8,-21.6,y,14,'wood','wood',bot=True) for y in(4,8,12)]; w.box(-26,15,-8.3,-21.6,15.6,14.3,'wood','wood',bot=True); [w.box(-26,0,z-.3,-21.4,15,z+.3,'wood','wood',skip='t') for z in(-8,3,14)]
    for y,z,h in((0,11,2),(0,8.8,1.2),(4,-4,2.2),(4,-1.6,1.3),(8,8,2),(8,10.4,1.2),(12,-3,1.6)): w.box(-23.4,y,z-1,-21.8,y+h,z+1,'clothg','clothr' if h>1.5 else 'clothb')
    # the hearth on the right: a tunnel into the chimney
    w.box(21,0,-9,26,7,-5,'stone','bricks'); w.box(21,0,1,26,7,5,'stone','bricks'); w.box(20.4,7,-9.6,26,7.8,5.6,'floor','wood',bot=True); w.box(24.6,0,-5,26,7,1,'bricks','bricks',sfl=CLIMB,skip='t'); w.box(21,7.8,-8,26,18,-5,'bricks','bricks',skip='t'); w.box(21,7.8,1,26,18,4,'bricks','bricks',skip='t'); w.box(21,10.6,-5,22,18,1,'bricks','bricks',skip='t',bot=True)
    # toys, cupboard with the television, lamp over the table
    big(w,5,15,0,-17.4,0,3.2); hid(w,'box',10.96,0,-19.16,19.04,3.07,-15.64,'wood','cabinet'); hid(w,'box',11.9,3.07,-18.9,18.1,8.,-16.05,'metal','metal'); w.box(20.6,0,-19.4,22.8,2,-17,'toy','toy')
    for x,z,y,s in((-17,16,0,2.2),(-19.4,16.4,0,3.6),(-14.6,17,0,1.3),(13,14,0,2),(15.2,15.2,0,3.8),(17.4,13.8,0,2),(23.6,18.4,0,2.6)): w.box(x-1.1,y,z-1.1,x+1.1,y+s,z+1.1,'toy','toy')
    big(w,12,0,0,2.5); hid(w,'drum',0,2.5,4.4,12.4,13.2,10,'clothr','clothr',bot=True); hid(w,'drum',0,2.5,.14,13.2,18,5,'metal','metal',cap=False)
    P=w.put; P('big',-16,-5,a=2,d=5); w.golden('THE MAD VACUUM CLEANER',-16,-5,kind='boss'); w.golden('ON TOP OF THE BOOKSHELF',-23,-6.6); w.golden('UP THE CHIMNEY',23.6,-2,y=7.8,dy=1.2); P('bell',5,-14.4,a=40); w.golden('RING THE BELL, UP TO THE LAMP',0,2.5,kind='time',dy=1.1); w.golden('EIGHT BLUE FISH',0,-9,kind='blue',dy=2); w.golden('FIFTY FISH',0,16,kind='fifty')
    P('lift',-15,2.5,y=15.4,a=9,b=-2,d=5); P('spring',18.6,8,a=44); P('spring',-6.4,6,y=7,a=36)
    for x,z,d,t in((-13,-19,1,15),(19,-4,1,9),(0,2.5,1.4,6),(0,-18,1,9),(-22.4,1,1,9),(15,-17,1,9),(15.2,15.2,1,9),(-19.4,16.4,1,9)): P('blue',x,z,dy=d,top=t)
    w.ring(0,2.5,3.2,8,y=0); w.ring(0,2.5,3.6,8,y=7); w.fish((-5,-14),(-2,-13),(2,-13),(-4,-18),(4,-18),(12,-12),(16,-12),(20,-12),(-16,-10),(-16,-6),(-16,-2),(20,10),(23,8),(10,16),(-10,16),(-24,10),(-24,6),(-24,2),(-24,-2),(22,-2),(18.6,3),(18.6,-7)); [P('fish',-22.6,z,y=4.8) for z in(6,9,12)]; [P('fish',-22.6,z,y=8.8) for z in(-6,-3,0)]; [P('fish',-22.6,z,y=12.8) for z in(5,8,11)]
    for t,x,z in(('mouse',-14,8),('mouse',14,6),('mouse',2,3),('spider',-13,10),('robo',14,-10),('dog',-18,-12),('bat',12,2)): P(t,x,z,y=9 if t=='spider' else 5 if t=='bat' else None,top=.5,c=4)
    P('box',-4,16.5,dy=2.4,a=3); P('box',4,16.5,dy=2.4,b=2); P('box',-24,10,dy=2.4,b=3); P('crate',22,-12,a=3); P('crate',23.4,-12,a=3); P('sign',3,13.6,a=5); return w
# ------------------------------------------------------------------ 3
def harbor():
    w=World('HARBOR',3,['sand','floor'],water=0.); w.lim=(-39.5, -43.5, 83.5, 37.5); w.start=(0,0,33); w.low=-30
    def f(x,z):
        y=-9+1.2*sin(x*.17)*cos(z*.2); y=max(y,-9+10.4*(1-sm(6,15,np.hypot(x-28,z-14)))); y=max(y,-9+9*(1-sm(3,14,np.hypot(x+24,z+22)))); y=max(y,-9+11.6*(1-sm(13,24,np.hypot(x-64,z+8)))); return y+7.*sm(34,42,max(-x,x-44,-z-2))
    w.terrain(f,-40,-44,84,24,4,'sand',steep=None); 
    for a in((-41.5,-46,-40,24),(84,-46,85.5,24),(-41.5,-46,85.5,-44),(42,24,85.5,25.5)): w.wall((a[0],a[3]),(a[2],a[3]),-10,20,'sand',NOGRAB,vis=False); w.wall((a[2],a[3]),(a[2],a[1]),-10,20,'sand',NOGRAB,vis=False); w.wall((a[2],a[1]),(a[0],a[1]),-10,20,'sand',NOGRAB,vis=False); w.wall((a[0],a[1]),(a[0],a[3]),-10,20,'sand',NOGRAB,vis=False)
    w.box(-40,-10,24,40,1.2,38,'cobble','fill3','lip3'); w.box(-42,1.2,38,42,6,40,'stone','stone',sfl=NOGRAB); w.box(-42,-10,24,-40,6,40,'stone','stone',sfl=NOGRAB); w.box(40,-10,24,42,6,40,'stone','stone',sfl=NOGRAB)
    house(w,-34,28,-24,36,5,4,'plaster','win','roofr',door=1,y=1.2); house(w,-19,29,-11,36,5,3.4,'wallv','winv','roofb',y=1.2); house(w,20,28,32,36,6,4,'plaster','win','roofg',door=1,y=1.2)
    for x,z0,z1 in((-14,4,24),(10,-2,24)): w.box(x-2,.6,z0,x+2,1.1,z1,'floor','wood',bot=True); [w.box(x+s*1.7-.3,-9,z,x+s*1.7+.3,.6,z+.6,'wood','wood',skip='t') for s in(-1,1) for z in np.arange(z0+1,z1-2,7)]
    w.box(10-2,.6,-6,24,1.1,-2,'floor','wood',bot=True); [w.box(x-.3,-9,z-.3,x+.3,.6,z+.3,'wood','wood',skip='t') for x in(16,22.6) for z in(-5.6,-2.4)]
    # the ship
    x=16; w.box(x-9,-2,-19,x+9,2.8,-11,'floor','stripe',lip='lip3',bot=True); w.quad([(x+9,2.8,-11),(x+14,3.6,-15),(x+9,2.8,-19)],'floor'); w.quad([(x+9,-2,-11),(x+14,3.6,-15),(x+9,2.8,-11)],'stripe'); w.quad([(x+9,-2,-19),(x+9,2.8,-19),(x+14,3.6,-15)],'stripe'); w.box(x-9,2.8,-19,x-4,6,-11,'floor','stripe'); w.drum(x+2,-15,.35,2.8,16,6,'wood','bark'); w.cyl.append((x+2,-15,.42,2.8,16,1)); w.drum(x+2,-15,1.9,11,11.7,8,'wood','wood',bot=True)
    for s in(1,): w.quad([(x+2.4,4.6,-15),(x+9,4.4,-15),(x+2.4,10.4,-15)],'clothr',solid=False); w.quad([(x+9,4.4,-15.02),(x+2.4,4.6,-15.02),(x+2.4,10.4,-15.02)],'clothr',solid=False)
    w.cyl.pop(); w.cyl.append((x+2,-15,.42,2.8,11,0)); w.box(x+1.4,2.8,-18.9,x+2.6,3.4,-17.6,'wood','wood'); w.box(x-.3,2.8,-16.4,x+.3,10.8,-15.6,'ivy','wood',sfl=CLIMB)
    # the lighthouse
    w.drum(-24,-22,8,-9,2.2,12,'cobble','fill3'); w.drum(-24,-22,3.6,2.2,16.3,12,'floor','stripe',r1=3,cap=False,uvw=512); w.drum(-24,-22,4.6,15.6,16.4,12,'floor','plank3',bot=True); w.drum(-24,-22,1.75,16.4,20,8,'roofr','winv',cap=False,uvw=512); w.drum(-24,-22,1.98,16.4,16.85,8,'cobble','plank3'); w.drum(-24,-22,2.0,19.5,20.0,8,'plank3','plank3',cap=False,bot=True); w.drum(-24,-22,2.45,19.95,22.3,8,'roofr','roofr',r1=.05,bot=True)
    for i in range(8): a=i*pi/4; x,z=-24+sin(a)*1.78,-22+cos(a)*1.78; w.box(x-.13,16.8,z-.13,x+.13,19.6,z+.13,'plank3','plank3',skip='t')      # corner posts carry the roof
    w.steps(-24,-22,3.1,6.5,.08,.45,18,1.96,.74,.5,'floor','wood')
    # below
    [w.box(x,-10,-34,x+1.6,-4,-26,'stone','fill3',skip='t') for x in(-7.6,2)]; w.box(-7.6,-4,-34,3.6,-2.8,-26,'cobble','fill3',bot=True)      # an arch of real stone: walls to be seen from both sides
    w.box(26,-9.6,-34,32,-6.6,-28,'floor','wood'); 
    P=w.put; P('big',28,14,a=5,d=4); w.golden('THE CRAB ON THE SANDBANK',28,14,kind='boss'); w.golden('THE LAMP OF THE LIGHTHOUSE',-24,-17.9,top=17,dy=1.1); w.golden('IN THE CROWS NEST',18,-13.6,top=12,dy=1.1); w.golden('THE ARCH BELOW THE WAVES',-2,-30,top=-5,dy=1.2); w.golden('EIGHT BLUE FISH',-14,6,kind='blue',dy=2); w.golden('FIFTY FISH',0,28,kind='fifty')
    for x,z,d,t in((-14,12,2.5,0),(10,0,2.5,0),(4,-14,1.5,-2),(-36,-34,1.5,9),(-24,-28.4,1,3),(29,-31,1,0),(-2,-30,1,0),(34,-10,1,9)): P('blue',x,z,dy=d,top=t)
    w.fish((-14,20),(-14,16),(-14,12),(-14,8),(10,20),(10,14),(10,8),(10,2),(14,-4),(18,-4),(22,-4),(9,-13),(9,-17),(20,-13),(23,-15),(-30,26),(-20,26),(20,26),(30,26),(-6,30),(6,30)); [P('fish',-24+sin(i*.45+.3)*5.2,-22+cos(i*.45+.3)*5.2,y=3.4+i*.74) for i in range(1,18,3)]; [P('fish',x,z,y=-3.4,dy=0) for x,z in((-2,14),(0,8),(2,2),(0,-4),(-4,-10),(-8,-16),(4,-22),(12,-26),(20,-28),(-2,-22))]; w.ring(28,14,3.4,6); w.ring(-24,-22,6.6,8,y=2.2)
    for x,z,s,m in((-37,30,1.2,5),(35,33,1.2,5),(-14.8,4.6,1,5),(8.8,-5.4,1,5),(-9,34,1.1,2),(-7.6,35,1,2),(14,35,1.1,2),(25.4,16.2,1.2,4),(30.6,9.4,1.2,4),(-29,-24.6,1.1,2)): w.prop(m,x,z,yaw=x*31,size=s)
    w.prop(1,-22,8,y=-.25,yaw=40,size=1.5); w.prop(1,38,6,y=-.25,yaw=200,size=1.5); island(w)
    for t,x,z in(('crab',-20,27),('crab',4,26),('puffer',0,2),('puffer',14,-22),('puffer',-14,-6),('crow',4,12),('mouse',34,30),('crab',-27,-15)): P(t,x,z,y=-3 if t=='puffer' else 4.5 if t=='crow' else None,a=4)
    P('lift',-6,-12,y=.5,a=-7,c=-4,d=5); P('box',0,28.6,dy=2.4,a=4); P('box',2.6,28.6,dy=2.4,b=2); P('sign',3.4,29.6,a=6); P('spring',12,-9,y=1.1,a=32) if 0 else None; P('milk',12,-15,top=9); return w
def island(w):
    w.box(24,.6,-5.4,51,1.1,-2.6,'floor','wood',bot=True); [w.box(x-.3,-9,z-.3,x+.3,.6,z+.3,'wood','wood',skip='t') for x in(30,37,44) for z in(-5.,-3.)]
    for x,z,s in((55,3.4,2.),(74.6,2,2.3),(76,-13,1.9),(53.6,-17,2.2),(66,-22,2.)): w.prop(9,x,z,yaw=x*50,size=s,r=.2*s,h=3.1*s,climb=True,big=1)
    w.box(58,1.4,-14,70,5.6,-2,'sand','sandb'); w.box(61.4,5.6,-11.4,66.6,9,-6,'sand','sandb')
    for x in(58,70):
        for z in(-14,-2): w.drum(x,z,1.9,1.2,7.6,12,'sand','sandb',r1=1.7); [w.box(x+i*1.05-.42,7.6,z+j*1.05-.42,x+i*1.05+.42,8.3,z+j*1.05+.42,'sand','sand') for i in(-1,1) for j in(-1,1)]
    for x in(60.6,62.6,65.4,67.4): w.box(x-.5,5.6,-2.7,x+.5,6.4,-2.02,'sand','sand')
    w.box(61.6,1.4,-2.3,62.3,5.0,-1.4,'sandb','sandb') if 0 else None
    w.ramp(62.4,-2,65.6,6.4,5.6,2.4,'z','sand','sandb',base=1.2); w.drum(60,-11,1.1,5.6,7.2,12,'roofr','roofr',r1=1.35); w.box(63.94,9,-10.6,64.06,13.4,-10.48,'wood','wood',sfl=NOGRAB); [w.quad(q,'clothr',solid=False) for q in([(64.06,12.,-10.54),(66.6,12.7,-10.54),(64.06,13.4,-10.54)],[(66.6,12.7,-10.56),(64.06,12.,-10.56),(64.06,13.4,-10.56)])]
    w.golden('THE SAND CASTLE',64,-8,top=9.5); w.ring(64,-8,4.6,8,y=5.6,dy=.7); w.fish((28,-4),(33,-4),(40,-4),(47,-4),(64,2),(64,4.4),(56,-9),(72.4,-8),(64,-18),(75,-4)); w.prop(2,71.6,4.6,yaw=10,size=1.2); w.prop(4,58.4,5.4,yaw=0,size=1.3); w.prop(4,76,-6,yaw=0,size=1.3)
    for t,x,z in(('crab',54,-8),('crab',73.4,-14),('crab',66,8),('puffer',42,-14),('crow',58,8)): w.put(t,x,z,y=-3 if t=='puffer' else 6 if t=='crow' else None,a=4)
    w.put('box',61,5.4,dy=2.4,a=3); w.put('milk',64,-19.6)
# ------------------------------------------------------------------ 4
def rooftops():
    w=World('ROOFTOPS',2,['top2','blocks']); w.low=-16; w.start=(0,0,27)
    def b(x0,z0,x1,z1,y,top='roofb',edge=True,lit='winv',wall='wallv'):
        w.box(x0,-26,z0,x1,y,z1,top,wall,vis_=False) if 0 else None
        w.quad([(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)],top)
        for a,c in(((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))):
            L=np.hypot(c[0]-a[0],c[1]-a[1]); n=max(1,int(round(L/4.6))); w.wall(a,c,-26,y,wall,vis=False); w.quad([(a[0],y-1,a[1]),(c[0],y-1,c[1]),(c[0],y,c[1]),(a[0],y,a[1])],'lip2',uv=[(0,16),(L*16,16),(L*16,0),(0,0)],solid=False)
            w.quad([(a[0],y-13,a[1]),(c[0],y-13,c[1]),(c[0],y-1,c[1]),(a[0],y-1,a[1])],lit,uv=[(0,192),(n*64,192),(n*64,0),(0,0)],solid=False,ks=[.86,.86,1,1],cut=12.5); o=np.sign(c[1]-a[1])*.12,-np.sign(c[0]-a[0])*.12; A_,B_=(a[0]+o[0],a[1]+o[1]),(c[0]+o[0],c[1]+o[1]); w.quad([(A_[0],y-13,A_[1]),(B_[0],y-13,B_[1]),(B_[0],y-3.4,B_[1]),(A_[0],y-3.4,A_[1])],'mist',uv=[(0,63),(8,63),(8,0),(0,0)],col=np.ones(3),solid=False,cut=99)      # far below everything is lost in bright haze
    b(-8,20,8,32,0,'roofr'); b(-22,12,-10,24,2,'stone'); b(-6,4,8,15,3.6,'top2'); b(12,10,24,26,1.2,'stone'); b(14,-8,26,5,6,'roofb'); b(-26,-10,-12,7,5.6,'stone'); b(-6,-16,8,-1,9,'stone'); b(14,-28,28,-13,11,'top2'); b(-28,-30,-13,-15,12.5,'stone'); b(-6,-32,2,-21,15.5,'roofr'); b(3.4,-32,9,-21,19,'roofb')
    b(34,8,50,26,3.4,'stone'); b(34,-10,46,2,7,'roofb'); b(34,-32,52,-14,10,'top2')
    w.box(23.9,1.2,16,34.1,1.7,17.6,'plank2','wood',bot=True); w.box(25.9,6,-4.8,34.1,6.5,-3.2,'plank2','wood',bot=True); w.box(27.9,10,-24.8,34.6,10.5,-23.2,'plank2','wood',bot=True); w.box(41,7,-14.3,42.8,7.5,-9.9,'plank2','wood',bot=True); w.box(38,3.4,1.98,39.8,7,2.2,'ivy','ivy',sfl=CLIMB,skip='t')
    w.box(39.5,10,-28.5,46.5,24,-21.5,'stone','bricks',lip='lip2')                                                                                   # the clock tower: ledges round its corners lead up to the bell loft
    for (x,z),y in zip(((39.5,-21.5),(46.5,-21.5),(46.5,-28.5),(39.5,-28.5),(39.5,-21.5)),(12.4,14.8,17.2,19.6,22.)): w.box(x-1.9,y-.5,z-1.9,x+1.9,y,z+1.9,'plank2','wood',bot=True); [w.box(x+i*1.1-.2,y-1.5,z+j*1.1-.2,x+i*1.1+.2,y-.5,z+j*1.1+.2,'wood','wood',skip='t') for i,j in((np.sign(x-43),-np.sign(z+25)*.4),(-np.sign(x-43)*.4,np.sign(z+25)))]
    for x in(40.4,45.6):
        for z in(-27.6,-22.4): w.box(x-.35,24,z-.35,x+.35,28,z+.35,'wood','wood',skip='t')
    w.drum(43,-25,5.6,28,28.6,4,'wood','wood',bot=True,a0=pi/4); w.drum(43,-25,6,28.6,33.4,4,'roofr','roofr',r1=.05,a0=pi/4,cap=False,bot=True); [big(w,6,x,18.6,z,a,1.55) for x,z,a in((43,-21.45,0),(46.55,-25,90),(39.45,-25,-90),(43,-28.55,180))]
    w.golden('THE CLOCK TOWER',43,-25,top=25) if 0 else None; w.box(44.6,3.4,20,46.4,6.6,21.8,'cobble','bricks'); w.box(36,10,-17,37.8,12.8,-15.2,'cobble','bricks')
    w.box(-25.5,5.6,-9.4,-19.6,6.5,6.4,'wallv','wallv',skip='t'); w.gable(-25.5,-9.4,-19.6,6.4,6.5,2.7,'roofr','wallv','z',.35)      # stands on low walls of its own, clear of the flat roof
    # chimneys, water tower
    for x,z,y0,h in((-5,29,0,3),(20,22,1.2,3.4),(5.6,6,3.6,3),(24,2,6,3),(-4,-3,9,2.6),(26,-26,11,4),(-26,-17,12.5,3)): w.box(x-.9,y0,z-.9,x+.9,y0+h,z+.9,'cobble','bricks')
    [w.drum(20+i*2.4,-20.5+j*2.4,.3,11,14.6,5,'wood','wood',cap=False) for i in(-1,1) for j in(-1,1)]; w.drum(20,-20.5,3.9,14.6,20,10,'wood','wood',lip='lip3',bot=True,a0=pi/10); w.drum(20,-20.5,4.2,20,22.6,10,'roofb','roofb',r1=.05,a0=pi/10); w.box(18.2,19.5,-16.85,21.8,19.95,-15.1,'plank2','wood',bot=True); [w.box(x-.12,18.0,-16.8,x+.12,19.5,-16.55,'wood','wood',skip='t') for x in(18.5,21.5)]; w.box(19,11,-15.1,21,19.9,-14.85,'ivy','ivy',sfl=CLIMB,bot=True)      # a balcony on the front of the tank; the ivy hangs from its edge, in front of all the wood
    # ways across
    w.box(-10.2,1.2,17,-7.8,1.6,20.6,'plank2','wood',bot=True); w.box(8,2.2,12,12,2.7,13.4,'plank2','wood',bot=True); w.box(-12.2,5.0,-6,-5.8,5.5,-4.8,'plank2','wood',bot=True); w.box(8,8.6,-6,14.2,9.1,-4.6,'plank2','wood',bot=True) ; w.box(-13.2,12.6,-25,-5.8,13.1,-24,'plank2','wood',bot=True)
    for a,b_ in((3,8),): pass
    P=w.put; P('crumb',10,8,y=4.6); P('crumb',12.6,5.6,y=5.4); P('lift',-9.6,-10,y=6.4,b=5,d=4); P('lift',10.6,-15,y=9.2,b=2,d=3); P('lift',-9.4,-19,y=12.6,b=1,c=-1,d=3); P('spring',17,-24,a=52); P('spring',-15,-13+.4,y=5.6,a=1) if 0 else None
    P('big',20,-1.6,a=1,d=5); w.golden('THE BIG CROW',20,-1.6,kind='boss'); w.golden('BETWEEN TWO WALLS',6,-27); w.golden('ON THE WATER TOWER',20,-17.2,top=20,dy=1.3) if 0 else w.golden('ON THE WATER TOWER',20,-16,top=21,dy=1.2); P('bell',-20.4,-22,a=26); w.golden('RING THE BELL, RUN BACK DOWN',0,26,kind='time'); w.golden('EIGHT BLUE FISH',1,-8,kind='blue',dy=2); w.golden('FIFTY FISH',0,23,kind='fifty')
    for x,z,d,t in((-5,29,1,9),(-22.4,-2,1.2,12),(24,2,1,12),(10,12.7,1,9),(-9,-5.4,1,9),(26,-26,1,20),(-2,-26,1,30),(-20,20,1,9)): P('blue',x,z,dy=d,top=t)
    w.ring(0,25,2.6,8); w.ring(18,18,3.6,8); w.ring(-16,18,3,8); w.ring(1,9,3.2,6); w.ring(-15.6,-2,2.4,6); w.ring(1,-8,3.6,8); w.ring(-20.4,-22,3.6,8); w.fish((10,-5.3),(12.4,-5.3),(-9,18.6),(-11,-24.5),(-8.4,-24.5),(16,-15),(24,-15),(17,3),(22,-6)); 
    for t,x,z in(('mouse',-16,16),('mouse',18,14),('crow',10,18),('bat',-9,2),('spider',4,-4),('robo',3,-12),('mouse',22,-24),('dog',-17,-27),('robo',20,24)): P(t,x,z,y=8 if t=='crow' else 8 if t=='bat' else None,top=13) if t!='spider' else None
    for m,x,z,s,r,h in((3,15,24,1.1,0,0),(3,-11.6,22.4,1.1,0,0),(5,6,30,1.1,0,0),(5,-7,12,1.,0,0),(2,-24,-28,1.2,0,0),(2,7,13.6,1.1,0,0)):
        if w.floor(x,z,30) is not None and w.floor(x,z,30)>-20: w.prop(m,x,z,yaw=x*20,size=s)
    P('box',3,24,dy=2.4,a=4); P('box',-3,24,dy=2.4,b=2); P('sign',4,28,a=7); P('milk',-18,-17,top=20); P('tuna',26,-15,top=14)
    w.golden('THE CLOCK TOWER',43,-25,top=25); w.ring(42,16,3.4,8); w.ring(40,-4,2.8,6); w.fish((27.6,16.8),(31,16.8),(28.6,-4),(31.6,-4),(30,-24),(32.6,-24),(41.9,-12),(49.6,-18),(49.6,-29),(37,-30)); [P('fish',x,z,y=y+.9) for x,z,y in((46.5,-20.6,14.8),(47.4,-28.5,17.2),(39.5,-29.4,19.6))]
    for t,x,z in(('mouse',38,22),('robo',46,12),('crow',47,18),('mouse',42.6,-7),('dog',49,-22),('bat',36,-26)): P(t,x,z,y=8 if t=='crow' else 14 if t=='bat' else None)
    w.prop(3,47.6,24,yaw=0,size=1.1); w.prop(5,36,10.4,size=1.1); w.prop(5,36,-8.4,size=1.); w.prop(3,49.8,-15.8,yaw=0,size=1.1); w.prop(5,44.4,.6,size=1.); P('box',42,21.6,dy=2.4,b=2); return w
# ------------------------------------------------------------------ 5
def track(w,C_,wide,mat,side,wallh=1.1,slide=True):
    """a chute along a line of points"""
    C_=[np.array(p,float) for p in C_]; L=[];R=[]
    for i,p in enumerate(C_): d=C_[min(i+1,len(C_)-1)]-C_[max(i-1,0)]; d[1]=0; d=nrm(d); s=np.array([-d[2],0,d[0]]); L.append(p-s*wide/2); R.append(p+s*wide/2)
    up=np.array([0,wallh,0]); v=0; 
    for i in range(len(C_)-1):
        l=np.linalg.norm(C_[i+1]-C_[i])*16; W_=wide*16; q=lambda a,b,c,d,m,fl,uv:w.quad([a,b,c,d],m,fl,uv=uv,cut=20); vv=v%64
        q(L[i],R[i],R[i+1],L[i+1],mat,SLIDE if slide else 0,[(0,vv),(W_,vv),(W_,vv+l),(0,vv+l)])
        for A,s in((L,1),(R,-1)):
            o=(A[i]-C_[i]); o=o/np.linalg.norm(o)*.7; o2=(A[i+1]-C_[i+1]); o2=o2/np.linalg.norm(o2)*.7; a,b=A[i],A[i+1]; dn=np.array([0,-1.6,0])
            f=(lambda *p:w.quad(list(p),side,NOGRAB,cut=20)) if s>0 else (lambda *p:w.quad(list(p)[::-1],side,NOGRAB,cut=20)); f(a,b,b+up,a+up); f(a+up,b+up,b+up+o2,a+up+o); f(a+up+o,b+up+o2,b+o2+dn,a+o+dn)
            b0,b1=C_[i]+o*(np.linalg.norm(A[i]-C_[i])/.7+1)+dn,C_[i+1]+o2*(np.linalg.norm(A[i+1]-C_[i+1])/.7+1)+dn; m0,m1=C_[i]+dn,C_[i+1]+dn
            (w.quad([m0,m1,b1,b0],side,32,k=.6,cut=20) if s>0 else w.quad([b0,b1,m1,m0],side,32,k=.6,cut=20))
        v+=l
    for i,e in((0,-1),(len(C_)-1,1)):                         # both ends are closed: the cut through floor and walls
        for A,s in((L,1),(R,-1)):
            c=C_[i]; a=A[i]; o=a-c; o=o/np.linalg.norm(o)*.7; dn=np.array([0,-1.6,0]); f=lambda *P:w.quad(list(P) if s*e>0 else list(P)[::-1],side,NOGRAB|32,solid=False)
            f(c,c+dn,a+o+dn,a+o); f(a,a+o,a+o+up,a+up)
def icecastle(w):
    IC=dict(ltop=1.); 
    for x0,z0,x1,z1 in((46,-20,70,-18.4),(46,-18.4,47.6,3),(68.4,-18.4,70,3),(46,3,55.4,4.6),(60.6,3,70,4.6)): w.box(x0,-.4,z0,x1,5,z1,'snow','ice',lip='lip5i')
    w.box(55.4,3.8,3,60.6,5,4.6,'snow','ice',lip='lip5i',bot=True)
    for x in(46.6,69.4):
        for z in(-19.4,4): w.drum(x,z,2.5,-.4,7.4,12,'snow','ice',lip='lip5i'); w.drum(x,z,2.0,7.4,11.6,12,'snow','roofb' if 0 else 'snow',r1=.05,cap=False)
    w.box(52,-.2,-16.6,64,6,-8.6,'snow','ice',lip='lip5i'); w.box(54.4,6,-16,61.6,10,-11.2,'snow','ice',lip='lip5i'); w.box(50.,-.2,-8.6,53.6,2,-5.6,'snow','ice'); w.box(53.6,-.2,-8.6,57.2,4,-5.6,'snow','ice',lip='lip5i'); w.box(62,6,-11.2,64,8,-8.6,'snow','ice')
    w.golden('THE ICE CASTLE',58,-13.6,top=11) if 0 else None
    for x,z,s,a in((52,20,1.5,200),(67,23,1.6,170),(72,11,1.4,-90)): w.prop(3,x,z,yaw=a,size=s)
    w.prop(1,60,16,size=1.5,yaw=20); w.prop(1,49.6,-1,size=1.1,yaw=60); w.prop(5,54,8.4,size=1.2); w.prop(5,62,8.4,size=1.2); w.prop(4,43,26,size=1.5); w.prop(4,75,-26,size=1.6)
    for x,z in((41,-28),(60,-28),(76.4,-12),(76.4,29),(44,31),(59,31)): tree(w,x,z,1.25,0)
    w.fish((44,8),(48,9),(58,10),(58,6),(58,1),(58,-3),(52,-2),(64,-2),(51.8,-7),(55.4,-7),(54,-9.6),(60,20),(72,18),(73,-6)); w.ring(58,-13.6,2.,5,y=10); w.put('milk',66,-14); w.put('box',64,18,dy=2.4,a=4)
    for t,x,z in(('mouse',52,-3),('robo',63.4,-5),('dog',48,14),('frog',66,12),('bat',58,-6),('mouse',73,2)): w.put(t,x,z,dy=3 if t=='bat' else 0)
def slidehall(w):
    """an ice hall behind the mountain, reached through the cabin: a platform high up, a long winding slide round the pillars, the way out at the bottom"""
    from scipy.interpolate import CubicSpline
    X0,X1,Z0,Z1,H=-30,30,-112,-52,50; w.lim=(-35.5,-111.5,35.5,35.5); w.view=(-36,-36,36,36); w.wall((-36,-36.3),(36,-36.3),0,60,'snow',NOGRAB|32,vis=False); w.wall((36,-37),(-36,-37),0,60,'snow',NOGRAB|32,vis=False)
    deep=lambda y:np.array([.42,.56,.86])*(1-min(1,y/H))+np.array([.86,.95,1.])*min(1,y/H)
    w.quad([(X0,0,Z1),(X1,0,Z1),(X1,0,Z0),(X0,0,Z0)],'snow',cut=15); w.quad([(X0,H,Z0),(X1,H,Z0),(X1,H,Z1),(X0,H,Z1)],'ice',32,uv=[(0,0),(480,0),(480,480),(0,480)],col=np.array([.55,.68,.95]),cut=20)
    for a,b in(((X0,Z0),(X1,Z0)),((X1,Z0),(X1,Z1)),((X1,Z1),(X0,Z1)),((X0,Z1),(X0,Z0))):
        w.wall(a,b,0,H,'ice',NOGRAB,vis=False)
        for j in range(4):
            for i in range(4):
                p=[a[k]+(b[k]-a[k])*i/4 for k in(0,1)]; q=[a[k]+(b[k]-a[k])*(i+1)/4 for k in(0,1)]; y0,y1=H*j/4,H*(j+1)/4; P=[(p[0],y0,p[1]),(q[0],y0,q[1]),(q[0],y1,q[1]),(p[0],y1,p[1])]
                n=nrm(np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]))); w.R.append((w.mat('ice'),[np.array(v,float) for v in P],[np.array(v,float) for v in((0,128),(128,128),(128,0),(0,0))],[deep(v[1])*(.92+.08*abs(n[2])) for v in P]))
    # the slide itself: corner points seen from above, a smooth line through them, falling evenly
    K=np.array([(-13.5,-104),(-6,-104),(6,-104.5),(17,-103),(23,-95),(19,-86),(8,-84),(-6,-88),(-18,-86),(-23,-77),(-16,-69),(-4,-71),(8,-74),(19,-71),(22,-62.5),(13,-57.5),(4,-58),(-3,-58)],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))]; cs=CubicSpline(d,K); n=46; t=np.linspace(0,d[-1],n+1); u=t/d[-1]; Y=2.2+41.8*(1-u)**1.0
    Y=np.interp(u,[0,.03,.30,.36,.62,.68,.95,1],[44,43.4,29.5,27.6,15.2,13.6,2.6,2.2]); C_=[(*cs(t[i])[:1],Y[i],cs(t[i])[1]) for i in range(n+1)]; C_=[tuple(map(float,p)) for p in C_]; track(w,C_,5.0,'ice','snow')
    w.box(-28,42,-112,-13.5,44,-99,'snow','fill5','lip5',bot=True); w.box(-28,0,-111,-22,42,-105,'fill5','fill5',skip='t') ; w.box(-15,0,-62.5,-2.9,2.2,-52,'snow','fill5','lip5')
    for i in(9,15,21,28,34): x,y,z=C_[i]; w.drum(x,z,1.0,0,y-1.5,6,'ice','ice',cap=False)
    for x,z,r,h in((0,-95,2.6,34),(-6,-79.5,2.2,26),(9,-65.5,2.0,22),(-25,-60,2.4,17)): w.drum(x,z,r,0,h,7,'snow','ice','lip5',r1=r*.55)
    P=w.put; P('gate',-23,-111.85,y=44,a=2,b=1,c=60); P('gate',-9,-52.3,y=2.2,a=3,b=1,yaw=180); P('gate',14,-111.85,y=0,a=4,b=2); doorleaf(w,-23,44,-112); doorleaf(w,-9,2.2,-52,-1); doorleaf(w,14,0,-112); P('bell',-18.5,-107,y=44,a=30); P('sign',-17.6,-101,y=44,a=8); [P('fish',C_[i][0],C_[i][2],y=C_[i][1]+.8) for i in range(4,46,3)]; w.slideend=(-7.6,2.2,-58)
def snowhill():
    w=World('SNOWY HILL',5,['snow','ice'],water=None); w.lim=(-35.5, -35.5, 35.5, 35.5); w.start=(0,0,31); w.low=-14
    def f(x,z): m=max(-x,x-44,abs(z)); return 2.*sm(26,36,m)+.35*sin(x*.3)*cos(z*.27)*(1-sm(24,28,m))*sm(11,19,max(abs(x-58),abs(z+8)*1.15))
    lake=lambda x,z:np.hypot(x-20,z-18)<10.6
    n0=len(w.R); w.terrain(lambda x,z:f(x,z) if not lake(x,z) else f(x,z)*0,-36,-36,80,36,4,'snow',steep=None); patches(w,n0,[(oval(20,18,8.8,ph=.7),'ice','lip5i'),(oval(0,26,2.8,10.4,5,0.,44),'path','lip5p')]); fence(w,-36,-36,80,36,6,'top5')
    # the mountain
    w.drum(-4,-12,19,-.6,6,14,'snow','fill5','lip5'); w.drum(-6,-14,13,6,14,12,'snow','fill5','lip5'); w.drum(-6,-16,7.6,14,24,10,'snow','fill5','lip5')
    w.ramp(-7,6,-1,21.5,6,0,'z','path','fill5',base=-.4,land=1.6); w.spiral(-6,-14,12.6,16.7,-34,-116,6,14,'path','fill5',6,n=11)
    w.steps(-6,-16,7.2,10.4,2.2+.21,-.42,6,13.95,1.65,1,'snow','ice',base=14)
    house(w,-9.6,-21.6,-3,-16.6,3.5,2.6,'wood','wood','top5',y=24); [w.quad([(x,25,-19.1+d*1.1),(x,25,-19.1-d*1.1),(x,27.2,-19.1-d*1.1),(x,27.2,-19.1+d*1.1)],'wins',solid=False,uv=[(14,54),(50,54),(50,10),(14,10)]) for x,d in((-2.94,1),(-9.66,-1))]
    slidehall(w); w.lim=(-35.5,-111.5,79.5,35.5); w.view=(-36,-36,80,36); w.wall((36,-36.3),(80,-36.3),0,60,'snow',NOGRAB|32,vis=False); icecastle(w); e=w.slideend
    for x,z in((-26,26),(26,26),(-28,14),(29.4,2),(12,27.6),(-14,27),(28.6,-14)): tree(w,x,z,1.25,0)
    w.prop(1,-22,22,size=1.9,yaw=30,r=1.5,h=4.4); w.prop(3,20,8.8,yaw=20,size=1.5); w.prop(5,3.4,19,size=1.2); w.prop(5,-3.4,24,size=1.2); w.prop(4,26,10,size=1.6); w.prop(4,-26,8,size=1.3); w.prop(4,4,-4,size=1.2,top=7)
    w.box(-33,0,-32,-26,3,-26,'snow','fill5','lip5'); w.box(-33,3,-32,-29,8.4,-28,'snow','fill5','lip5'); w.box(-29,3,-31.4,-28.8,8.2,-28.6,'ivy','ivy',sfl=CLIMB,skip='t')
    P=w.put; P('gate',-6.3,-16.45,y=24,a=1,b=2,c=-60); doorleaf(w,-6.3,24,-16.6); w.golden('RING THE BELL AND SLIDE',e[0],e[2],y=e[1]+1.2,kind='time'); w.golden('THE CABIN AT THE TOP',-10.6,-12.6,top=25) ; P('big',20,18,a=7,d=5); w.golden('THE FROZEN FROG',20,14,kind='boss'); w.golden('BEHIND THE ICE CLIFF',-31,-30); w.golden('EIGHT BLUE FISH',-4,15,kind='blue',dy=3); w.golden('FIFTY FISH',0,24,kind='fifty')
    for x,z,d,t in((-4,12,1,9),(-18.4,-8,1,15),(-15,-19,1,15),(13,-12,1,7),(-22,27,1,9),(-28,-28.4,1,4),(30,-30,1,9),(3,-22,1,7)): P('blue',x,z,dy=d,top=t)
    w.ring(20,18,6,8,y=0); w.ring(0,26,2.6,6); w.fish((-4,18),(-4,15),(-4,9),(-18.5,-5),(-18.5,-10),(-18.5,-15)); w.ring(-4,-12,15.6,12,y=6.3); w.fish((-20,16),(-26,20),(-30,20),(10,24),(32,20),(33,-6),(30,-24),(20,-32),(6,-33),(-10,-33)); w.ring(-6,-14,10.6,8,y=14)
    for t,x,z in(('mouse',10,18),('mouse',-14,20),('dog',-24,-20),('crow',28,-20),('robo',10,-10),('mouse',-13,-20),('frog',-30,2),('bat',-4,8)): P(t,x,z,dy=3 if t in('crow','bat') else 0)
    P('box',-3,28,dy=2.4,a=4); P('box',3,28,dy=2.4,b=2); P('spring',12,-26,a=44); P('milk',-14.5,-21,top=15); w.golden('THE ICE CASTLE',58,-13.6,top=11); return w
# ------------------------------------------------------------------ 6
def cellar():
    w=World('CELLAR',4,['cave','stone'],water=-1.2,inside=True); w.low=-13; w.start=(0,0,32); w.maptop=9; w.glow=[(x,4,z,9,(.55,.34,.10)) for x,z in((-6,28),(6,28),(-14,6),(14,6),(0,-26),(-26,-14),(26,-14),(-26,20),(26,20),(46,-8),(46,18),(56,5))]
    def hall(x0,z0,x1,z1,h,gaps=(),y=0,m='cave',floor='stone',lid=True,holes=()):
        """gaps: (side, from, to, height)"""
        for s,(a,b) in dict(f=((x1,z1),(x0,z1)),b=((x0,z0),(x1,z0)),l=((x0,z1),(x0,z0)),r=((x1,z0),(x1,z1))).items():
            ax=0 if s in 'fb' else 1; lo,hi=sorted((a[ax],b[ax])); G=sorted((g[1],g[2],g[3]) for g in gaps if g[0]==s); cur=lo; seg=[]
            for g0,g1,gh in G: seg.append((cur,g0,0)); seg.append((g0,g1,gh)); cur=g1
            seg.append((cur,hi,0)); rev=a[ax]>b[ax]
            for p,q,b0 in seg:
                if q-p<.01 or b0>=h: continue
                A=(p,a[1]) if ax==0 else (a[0],p); B=(q,a[1]) if ax==0 else (a[0],q); A,B=(B,A) if rev else (A,B); w.wall(A,B,y+b0,y+h,m,NOGRAB if b0==0 else NOGRAB,ks=(.8,.9))
        if lid: w.quad([(x0,y+h,z0),(x1,y+h,z0),(x1,y+h,z1),(x0,y+h,z1)],m,32,k=.6)
        if floor: w.quad([(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)],floor)
    hall(-8,22,8,35,8,[('b',-3,3,5)])
    w.quad([(-3,0,22),(3,0,22),(3,0,18),(-3,0,18)],'stone'); w.quad([(-3,5,18),(3,5,18),(3,5,22),(-3,5,22)],'cave',32,k=.6); w.wall((-3,22),(-3,18),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((3,18),(3,22),0,5,'cave',NOGRAB,ks=(.8,.9))      # every wall between two rooms is several blocks thick
    # the great hall with a canal through the middle
    hall(-20,-10,20,18,14,[('f',-3,3,5),('b',-3,3,5),('l',2,8,5),('r',2,8,5)],floor=None)
    for x0,z0,x1,z1 in((-20,6,20,18),(-20,-10,20,0)): w.quad([(x0,0,z1),(x1,0,z1),(x1,0,z0),(x0,0,z0)],'stone')
    w.quad([(-20,-5,6),(20,-5,6),(20,-5,0),(-20,-5,0)],'fill4'); w.wall((20,6),(-20,6),-5,0,'fill4'); w.wall((-20,0),(20,0),-5,0,'fill4'); w.wall((-20,6),(-20,0),-5,0,'fill4'); w.wall((20,0),(20,6),-5,0,'fill4')
    w.box(-2,-.5,0,2,0,6,'floor','wood',bot=True); w.quad([(-20,0,8),(-20,0,2),(-26,0,2),(-26,0,8)][::-1],'stone') if 0 else None
    for x,z in((-12,12),(12,12),(-12,-5),(12,-5)): w.drum(x,z,1.4,0,6.6 if z>0 else 9.6,8,'top4','cave','lip4')
    w.box(-20,5.4,8,-16,6.6,18,'top4','cave','lip4',ltop=.6,bot=True); w.box(16,8.4,-10,20,9.6,0,'top4','cave','lip4',ltop=.6,bot=True); w.box(-20,8.4,-10,-16,9.6,-2,'top4','cave','lip4',ltop=.6,bot=True); w.box(-20,0,15,-17,2.6,18,'wood','wood'); w.box(-17,0,16,-15.4,1.3,18,'wood','wood')
    # left: a shaft for wall jumps. right: spikes and barrels. back: the spider's den
    hall(-34,-4,-26,14,16,[('r',2,8,5)]); w.quad([(-26,0,8),(-20,0,8),(-20,0,2),(-26,0,2)],'stone'); w.quad([(-26,5,2),(-20,5,2),(-20,5,8),(-26,5,8)],'cave',32,k=.6); w.wall((-20,8),(-26,8),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((-26,2),(-20,2),0,5,'cave',NOGRAB,ks=(.8,.9))
    w.box(-34,0,-4,-31.6,10,3,'top4','cave','lip4'); w.box(-28.6,0,-4,-26,12.4,1.4,'top4','cave','lip4'); w.box(-31.6,0,-4,-28.6,7,-3.2,'cave','cave')
    hall(26,-8,36,18,9,[('l',2,8,5),('r',2,8,5)]); w.quad([(20,0,8),(26,0,8),(26,0,2),(20,0,2)],'stone'); w.quad([(20,5,2),(26,5,2),(26,5,8),(20,5,8)],'cave',32,k=.6); w.wall((26,8),(20,8),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((20,2),(26,2),0,5,'cave',NOGRAB,ks=(.8,.9))
    w.box(28,0,-8,36,2.4,-4,'stone','cave','lip4'); w.box(33,0,12,36,1.8,18,'wood','wood'); w.box(33.6,1.8,14,36,3.8,18,'wood','wood'); w.box(26,4.9,9,29,6,18,'top4','cave','lip4',ltop=.6,bot=True)
    w.quad([(-3,0,-10),(3,0,-10),(3,0,-16),(-3,0,-16)],'stone'); w.quad([(-3,5,-16),(3,5,-16),(3,5,-10),(-3,5,-10)],'cave',32,k=.6); w.wall((3,-10),(3,-16),0,5,'cave',NOGRAB,ks=(.8,.9)) if 0 else None; w.wall((-3,-10),(-3,-16),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((3,-16),(3,-10),0,5,'cave',NOGRAB,ks=(.8,.9)); hall(-13,-38,13,-16,11,[('f',-3,3,5)]); w.drum(-8,-22,1.3,0,3,8,'top4','cave','lip4'); w.drum(8,-22,1.3,0,3,8,'top4','cave','lip4')
    w.quad([(36,0,8),(42,0,8),(42,0,2),(36,0,2)],'stone'); w.quad([(36,5,2),(42,5,2),(42,5,8),(36,5,8)],'cave',32,k=.6); w.wall((42,8),(36,8),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((36,2),(42,2),0,5,'cave',NOGRAB,ks=(.8,.9)); hall(42,-12,70,22,13,[('l',2,8,5)])
    for z in(-3,4.4,11.8): big(w,6,65.6,0,z,-90,2.7); hid(w,'box',62.4,0,z-2.4,68.9,4.4,z+2.4,'wood','wood'); hid(w,'box',62.4,4.4,z-1.35,68.9,5.9,z+1.35,'wood','wood')
    w.box(42,6.4,-12,58,7,-7.4,'floor','wood',bot=True); [w.box(x-.3,0,-8.4,x+.3,6.4,-7.8,'wood','wood',skip='t') for x in(43,50,57)]; w.box(62,9,-12,70,9.6,-7.4,'floor','wood',bot=True); [w.box(x-.3,0,-8.4,x+.3,9,-7.8,'wood','wood',skip='t') for x in(62.6,69.4)]
    w.box(42,0,-6.2,45,2.2,-3.2,'wood','wood'); w.box(45,0,-6.2,48,4.4,-3.2,'wood','wood') ; w.box(55,7,-11.6,57,8.4,-9.6,'wood','wood'); [w.prop(0,x,20.6,yaw=180,size=1.15,top=1) for x in(47,52,57)]; w.prop(1,51,12,size=1.1,top=1) ; w.prop(1,56,-2,size=1.1,top=1); w.prop(5,44,20,size=1.3,top=1); w.prop(5,44,16.6,size=1.1,top=1)
    P=w.put; P('big',0,-28,a=3,d=9); w.golden('THE SPIDER IN THE DARK',0,-28,kind='boss'); w.golden('UP THE SHAFT',-27.4,-1.8,top=14); w.golden('THE LEDGE OVER THE CANAL',18,-6,top=11); P('bell',0,12.4,a=34); w.golden('THE BELL AND THE BALCONY',-18,-7,kind='time',top=11); w.golden('EIGHT BLUE FISH',0,-6,kind='blue',dy=2); w.golden('FIFTY FISH',0,25,kind='fifty')
    P('lift',-8,10,y=6.6,a=3,b=0,d=3) if 0 else None; P('lift',-7,-5,y=9.6,a=5,d=4); P('lift',5,-5,y=9.6,a=3,d=3); P('lift',-15,3,y=6.2,b=3,d=4); P('spring',-10,15.6,a=40); P('spring',14.6,-8.4,a=34) if 0 else None; P('lift',12,3,y=.2,b=9,d=5)
    for x,z,d,t in((-18,16.5,1,9),(-12,12,1,9),(12,12,1,9),(-18,3,1,-2),(18,3,1,-2),(-32.8,0,1,12),(35,16,1,9),(27.4,16,1,9)): P('blue',x,z,dy=d,top=t)
    w.ring(0,27,3,8); w.ring(0,-28,6,10); w.fish((-10,8.6),(-6,8.6),(6,8.6),(10,8.6),(-16,-3),(-8,-8),(8,-8),(16,-3),(-23,5),(-30,10),(-30.4,14),(-28,12),(23,5),(29,2),(32,2),(35,2),(30,-6),(34,-6),(30,8),(0,-13),(0,3)); w.ring(12,12,.01,1,y=6.6); [P('fish',x,3,y=-3.6,dy=0) for x in(-14,-10,-6,6,10,14)]; [P('fish',-18,z,y=7.1) for z in(10,12.5,15)]; [P('fish',-18,z,y=10.1) for z in(-4,-6)]
    for x,z in((29,10),(31,10),(33,10),(30,-2),(32,-2),(34,-2)): P('spikes',x,z)
    for t,x,z,c in(('spider',0,16,4),('bat',-10,2,0),('bat',10,-2,0),('robo',10,-7,0),('mouse',-15,10,0),('mouse',14,15,0),('spider',-30,8,4),('mouse',31,5.4,0),('robo',-6,14,0)): P(t,x,z,y=8 if t=='spider' and z>10 else 9 if t=='spider' else 4 if t=='bat' else None,c=c)
    for m,x,z,s,r,h in((0,-7.4,30,1.1,90,0),(5,6.6,30.4,1.2,0,0),(5,6.8,28.6,1.,0,0),(4,18.6,16,1.2,0,0),(5,-11,-36,1.2,0,0),(5,11,-36,1.2,0,0),(0,28,-7.2,1.,0,0)): w.prop(m,x,z,yaw=r,size=s,top=3)
    P('box',-4.4,24.4,dy=2.4,a=4); P('box',4.4,24.4,dy=2.4,b=2); P('sign',4,32,a=9); P('milk',35,-6.4,top=4); P('crate',-32.6,12.6,b=3); w.golden('IN THE WINE CELLAR',66,-9.6,top=10)
    w.fish((38,5),(41,5),(46,5),(50,5),(43.6,-4.6),(46.6,-4.6),(45,-10),(49,-10),(53,-10),(59.6,-9.6),(59,14),(62,17)); [P('fish',65.6,z,top=7) for z in(-3,4.4,11.8)]; P('crate',68,19.6,a=4); P('box',54,6,dy=2.4,b=2)
    for t,x,z in(('spider',52,16),('mouse',58,8),('bat',50,0),('mouse',47,10),('robo',58,-3)): P(t,x,z,y=9 if t=='spider' else 4 if t=='bat' else None,c=4 if t=='spider' else 0)
    return w
# ------------------------------------------------------------------ 8: inside the house
def home():
    w=World('AT HOME',0,['floor','rug'],inside=True); w.lim=(-11.5,-7.5,11.5,12.5); w.low=-13; w.start=(0,0,5.6); X,Z,H=12,8,8.6; w.glow=[(8.4,3,-6.2,8,(.34,.20,.08)),(-6.5,4,-5.5,7,(.22,.16,.06))]; w.maptop=7
    F=13; carpet(w,-X,-Z,X,F,-4,-3.4,4,3,'floor','rug'); w.quad([(-X,H,-Z),(X,H,-Z),(X,H,F),(-X,H,F)],'plaster',fl=32,cut=13)
    for a,b in(((-X,-Z),(X,-Z)),((X,F),(-X,F)),((X,-Z),(X,F)),((-X,F),(-X,-Z))): w.wall(a,b,0,H,'paper',NOGRAB,vis=False); w.wall(a,b,0,3,'panel',solid=False,ks=(.8,1),uv=None); w.wall(a,b,3,H,'paper',solid=False)
    for cx in(-7,0):                                                         # windows on the far wall, a sill below each
        w.wall((cx-1.7,-Z+.05),(cx+1.7,-Z+.05),3.4,6.8,'win',solid=False,uv=[(14,54),(50,54),(50,10),(14,10)]); w.box(cx-2,3.,-Z,cx+2,3.3,-Z+.8,'wood','wood',bot=True); [w.box(cx+q*2.1-.45,3.1,-Z,cx+q*2.1+.45,7.2,-Z+.3,'curtain','curtain',sfl=CLIMB,skip='b') for q in(-1,1)]; w.box(cx-2.8,7.2,-Z,cx+2.8,7.5,-Z+.5,'wood','wood',bot=True)
    # the hearth in the corner on the right
    w.box(6.6,0,-8,7.7,3,-6,'stone','bricks',skip='t'); w.box(10.3,0,-8,11.4,3,-6,'stone','bricks',skip='t'); w.box(7.7,2.3,-8,10.3,3,-6.1,'bricks','bricks',skip='tlr',bot=True); w.box(6.2,3,-8,11.8,3.4,-5.7,'wood','wood',bot=True); w.box(7.2,3.4,-8,10.8,H,-6.8,'bricks','bricks',skip='t'); w.box(7.7,0,-8,10.3,.2,-5.6,'stone','stone')
    w.wall((7.7,-7.9),(10.3,-7.9),.2,2.3,'bricks',solid=False,ks=(1.15,.45)); P=w.put; P('gate',9,-7.1,y=.2,a=0); w.block(7.7,0,-8,10.3,2.3,-6.5)
    # a loft on the left, with stairs
    w.box(-12,4,-8,-7.6,4.4,2,'floor','wood',bot=True); [w.box(-7.95,0,z-.18,-7.6,4,z+.18,'wood','wood',skip='tb') for z in(-3,1.8)]; stairs(w,-10.4,7.2,0,-1,6,0,.72,2.6,'floor','wood',deep=.95,base=0)
    # the shelf of golden fish along the right wall
    w.box(11,1.1,-4.6,12,1.35,5.4,'wood','wood',bot=True); w.box(11,2.9,-4.6,12,3.15,5.4,'wood','wood',bot=True)
    for m,x,z,s,r in((0,3.5,-5.3,1.15,0),(1,-3.6,-7.2,1.05,0),(8,-9.6,-6.4,1.1,20),(6,-5.2,8.6,1.1,150),(7,3.5,-7.55,1.05,0),(4,10.6,11.6,1.2,0),(4,-10.9,.9,1.1,0),(2,.3,-6.8,1.1,0),(5,-9.8,-1.4,1.0,90)): w.prop(m,x,z,yaw=r,size=s,top=3 if z<-5 else 9)
    P=w.put; P('door',0,12.7,a=0,yaw=180); doorleaf(w,0,0,13,-1); P('bed',4.6,8.4,y=0); basket(w,4.6,8.4); P('milk',7.2,8.4); [P('trophy',11.4,-4+i*1.42,y=1.35 if i%2 else 3.15,a=i+1) for i in range(7)]; w.ring(0,0,2.,6); w.fish((-9.6,-4),(-8.6,1),(9,-4.4),(-3.6,-7.2),(3.2,-4.2)); return w
# ------------------------------------------------------------------ 7
def disc(w,x,z,r,q,n):
    """a round floor with a round middle of another stone, level; the paws feel a few broad strips, not a fan"""
    p=lambda i,k:(x+sin(i*2*pi/n)*k,0,z+cos(i*2*pi/n)*k)
    for i in range(n): w.quad([p(i,q),p(i,r),p(i+1,r),p(i+1,q)],'top4',solid=False)
    for i in range(0,n//2-1): j=n-1-i; w.quad([p(j+1,q),p(i,q),p(i+1,q),p(j,q)] if i else [p(0,q),p(1,q),p(n-1,q)],'cobble',solid=False); w.quad([p(j+1,r),p(i,r),p(i+1,r),p(j,r)] if i else [p(0,r),p(1,r),p(n-1,r)],'top4',vis=False)
    w.quad([p(n//2+1,q),p(n//2-1,q),p(n//2,q)],'cobble',solid=False); w.quad([p(n//2+1,r),p(n//2-1,r),p(n//2,r)],'top4',vis=False)
def throne():
    w=World('THE RAT KING',4,['cave','stone'],water=-3.2); w.lim=(-33.5, -25.5, 33.5, 37.5); w.start=(0,0,31); w.low=-13; w.glow=[(sin(a)*9,3,cos(a)*9,9,(.5,.3,.1)) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)]
    w.quad([(-34,-6,38),(34,-6,38),(34,-6,-26),(-34,-6,-26)],'fill4',cut=17); w.drum(0,0,14,-6,0,16,'top4','cave','lip4',uvw=1408,cap=False); disc(w,0,0,14,5,16)
    for a in(pi/4,3*pi/4,5*pi/4,7*pi/4): x,z=sin(a)*10,cos(a)*10; w.drum(x,z,1.1,0,6,8,'stone','blocks'); w.drum(x,z,1.5,6,6.7,8,'stone','blocks',bot=True); w.cyl.append((x,z,1.15,0,6,0))
    w.box(-5,-6,24,5,0,38,'stone','cave','lip4',skip='b'); w.box(-2,-.6,13.4,2,0,24,'floor','wood',bot=True)
    for a,b in(((34,-26),(-34,-26)),((-34,-26),(-34,38)),((-34,38),(34,38)),((34,38),(34,-26))): b,a=a,b; w.wall(a,b,-6,13,'blocks',NOGRAB,ks=(.6,.9))
    P=w.put; P('king',0,-3); w.golden('THE CROWN OF THE HOUSE',0,0,kind='boss'); P('box',-2,30,dy=2.4,b=2); P('sign',2.2,29,a=10); w.ring(0,28,1.8,5); [P('milk',x,z) for x,z in((-12,0),(12,0))]; w.gold[0]=w.gold[0]; return w
ALL=[yard,garden,bighouse,harbor,rooftops,snowhill,cellar,throne,home]
NEED=[0,0,1,3,6,10,14,22]
SIGNS=["B JUMPS. THREE JUMPS WHILE RUNNING: HIGHER AND HIGHER!|JUMP INTO A CARDBOARD BOX TO GO ON A TRIP. THE DOOR OF THE HOUSE IS OPEN.","THIS BOX SMELLS OF GRASS.|A SWIPES. RUN AND PRESS A: DIVE! THEN B: BACK UP!","THE HOUSE LOOKS HUGE FROM IN THERE.|R IN THE AIR: LAND WITH A BANG!","HOLD R AND PRESS B: BACKFLIP.|RUN, THEN R AND B: LONG JUMP!","THE FAT MOUSE SITS ON TOP OF THE HILL.|SWIPE HIM (A) OR JUMP ON HIS HEAD: THREE TIMES!","CATS CAN CLIMB CURTAINS.|NOBODY IS LOOKING.","IN WATER: A DIVES, B SWIMS UP AND JUMPS OUT.|THE CRAB WAITS ON THE SANDBANK.","JUMP AT A WALL AND PRESS B: WALL JUMP!|DO NOT LOOK DOWN.","THE BELL ON TOP STARTS THE CLOCK.|THEN DOWN THE SLIDE!","DARK, DAMP, FULL OF SPIDERS.|LOVELY.","HE RUNS LIKE A BULL. LET HIM HIT A PILLAR,|THEN JUMP ON HIS HEAD!","SOMETHING SHINES DOWN THERE.|A DIVES, B SWIMS UP AND JUMPS OUT."]
if __name__=='__main__':
    for f in ALL: w=f(); b=w.pack({k:1 for k in set(o[0] for o in w.obj)}); print(w.name,len(b)//1024,'KB pieces/solids',w.count,'things',len(w.obj),'fish',sum(o[0]=='fish' for o in w.obj)+2*sum(o[0]=='blue' for o in w.obj)+sum(o[5] for o in w.obj if o[0]in('box','crate') and not o[6]),'gold',len(w.gold),'mats',len(w.mats))
