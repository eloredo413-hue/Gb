"""The eight places of Shaggy Cat 3D. x: right, y: up, z: towards the start. One block is about as tall as the cat; jumps reach 2, 3 and 5 blocks."""
import numpy as np
from world import *
sin,cos,pi=np.sin,np.cos,np.pi
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def house(w,x0,z0,x1,z1,h,rh,wall,win,roof,axis='x',door=None,y=0,plain=None,side='f'):
    """walls of 4-block pieces, windows between"""
    for a,b in(((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))):
        L=np.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(round(L/4))); w.wall(a,b,y,y+h,wall,vis=False)
        for i in range(n):
            p=[a[k]+(b[k]-a[k])*i/n for k in(0,1)]; q=[a[k]+(b[k]-a[k])*(i+1)/n for k in(0,1)]; m=win if i%2==(n%2==0) or n==1 else wall
            if door is not None and i==door and (a,b)==dict(f=((x0,z1),(x1,z1)),r=((x1,z1),(x1,z0)),b=((x1,z0),(x0,z0)),l=((x0,z0),(x0,z1)))[side]: m='door'; c_=np.add(p,q)/2; e_=np.subtract(q,p)/np.hypot(*np.subtract(q,p)); n_=np.array([-e_[1],e_[0]]); s_=c_+n_*.45; hx,hz=np.abs(e_)*1.3+np.abs(n_)*.45; w.box(s_[0]-hx,y-.3,s_[1]-hz,s_[0]+hx,y+.22,s_[1]+hz,'stone','stone')      # a step before the door
            yy=y
            while yy<y+h-.01: t=min(4,y+h-yy); w.wall(p,q,yy,yy+t-(.12 if yy+t>y+h-.01 else 0),wall if t<3.9 else m if yy==y or m!='door' else win,solid=False,uv=[(0,64),(64,64),(64,64-t*16),(0,64-t*16)],ks=(.86,1)); yy+=t
    w.gable(x0,z0,x1,z1,y+h,rh,roof,plain or wall,axis,trim='wood',attic=win)
def hid(w,f,*a,**k):
    """a shape for the paws only: something else shows what stands there"""
    n=len(w.R); getattr(w,f)(*a,**k); del w.R[n:]
def toys(w,x0,y0,z0,x1,y1,z1):
    """toy blocks with a paw: whole blocks, one paw to a face, each of one colour, however large the pile is"""
    hid(w,'box',x0,y0,z0,x1,y1,z1,'toy','toy'); s=min(x1-x0,z1-z0); ny=max(1,round((y1-y0)/s)); nx=max(1,round((x1-x0)/s)); nz=max(1,round((z1-z0)/s)); k0=int(abs(x0*3+z0*5))
    X=lambda i:x0+(x1-x0)*i/nx; Y=lambda i:y0+(y1-y0)*i/ny; Z=lambda i:z0+(z1-z0)*i/nz; f=lambda P,c:w.quad(P,'toy',solid=False,uv=[(a+(c%4&1)*32,b+(c%4>>1)*32) for a,b in((.3,31.7),(31.7,31.7),(31.7,.3),(.3,.3))])
    for j in range(ny):
        for i in range(nx): c=k0+i+j*3; f([(X(i),Y(j),z1),(X(i+1),Y(j),z1),(X(i+1),Y(j+1),z1),(X(i),Y(j+1),z1)],c+(nz-1)*2); f([(X(i+1),Y(j),z0),(X(i),Y(j),z0),(X(i),Y(j+1),z0),(X(i+1),Y(j+1),z0)],c)
        for i in range(nz): c=k0+j*3+i*2; f([(x1,Y(j),Z(i+1)),(x1,Y(j),Z(i)),(x1,Y(j+1),Z(i)),(x1,Y(j+1),Z(i+1))],c+nx-1); f([(x0,Y(j),Z(i)),(x0,Y(j),Z(i+1)),(x0,Y(j+1),Z(i+1)),(x0,Y(j+1),Z(i))],c)
    for i in range(nx):
        for q in range(nz): f([(X(i),y1,Z(q+1)),(X(i+1),y1,Z(q+1)),(X(i+1),y1,Z(q)),(X(i),y1,Z(q))],k0+i+(ny-1)*3+q*2)
def stack(w,x,y0,z,r,h,smoke=1.,wall='bricks',rim='cobble',deep=1.1):
    """a chimney: walls, a wider crown, and on it a round clay pot with soot inside, from which smoke comes"""
    y1=y0+h; c=y1-.55; R_=r+.18; w.box(x-r,y0-.4,z-r,x+r,c,z+r,wall,wall,skip='t'); w.box(x-R_,c,z-R_,x+R_,y1,z+R_,rim,rim,bot=True); clay=np.array([.98,.62,.46]); dark=np.array([.17,.13,.13]); n=8; a_=r*.66; b_=r*.58; top=y1+.62; hid(w,'box',x-a_*.8,y1,z-a_*.8,x+a_*.8,top,z+a_*.8,rim,rim)
    p=lambda i,q,y:(x+sin((i+.5)*2*pi/n)*q,y,z+cos((i+.5)*2*pi/n)*q); Q=lambda P,k,m=wall,c0=clay:w.quad(P,m,solid=False,col=np.asarray(c0)*k,cut=9)
    for i in range(n):
        l=.62+.38*max(0,sin((i+1)*2*pi/n+.8)); j=i+1
        Q([p(i,a_,y1),p(j,a_,y1),p(j,b_,top-.2),p(i,b_,top-.2)],l); Q([p(i,b_*1.22,top-.2),p(j,b_*1.22,top-.2),p(j,b_*1.22,top),p(i,b_*1.22,top)],min(1,l*1.12)); Q([p(j,b_,top-.2),p(j,b_*1.22,top-.2),p(i,b_*1.22,top-.2),p(i,b_,top-.2)],l*.6)      # the lip, seen from below too
        Q([p(i,b_*1.22,top),p(j,b_*1.22,top),p(j,b_*.74,top),p(i,b_*.74,top)],1.); Q([p(j,b_*.74,top-.5),p(i,b_*.74,top-.5),p(i,b_*.74,top),p(j,b_*.74,top)],1.,c0=dark*1.7); w.quad([(x,top-.5,z),p(i,b_*.74,top-.5),p(j,b_*.74,top-.5)],wall,solid=False,col=dark*.7)
    if smoke: w.props.append((100,x,top-.1,z,0,smoke*.8,0))
def oval(cx,cz,rx,rz=None,e=2.,wob=.045,n=22,ph=0.):
    """a round outline; e: 2 round, more: a long shape with round corners"""
    rz=rz or rx; o=[]
    for i in range(n): a=-2*pi*(i+.5)/n; s=lambda t:np.sign(t)*abs(t)**(2/e); k=1+wob*(sin(2*a+ph)+.4*sin(3*a+ph*2)); o.append((cx+rx*k*s(cos(a)),cz-rz*k*s(sin(a))))
    return o
def patches(w,n0,L,width=1.15):
    """places of sand, path or ice in the grass, with round corners and grass that grows over the rim. They are cut out of the ground, never laid on top of it: nothing can flicker. L: (outline, ground, rim); n0: where the ground begins among the pieces"""
    import shapely as sh; from shapely.geometry import Polygon
    G=w.R[n0:]; del w.R[n0:]; Q=[]; fix=lambda p:p if p.is_valid else p.buffer(0)
    for O,mat,rim in L:
        O=np.array(O); k=len(O); c=O.mean(0); d=np.roll(O,-1,0)-np.roll(O,1,0); nn=np.stack([-d[:,1],d[:,0]],1); nn/=np.linalg.norm(nn,axis=1)[:,None]; nn*=np.where(((O-c)*nn).sum(1)>0,1,-1)[:,None]
        l=np.linalg.norm(np.roll(O,-1,0)-O,axis=1); T=l.sum()*16; Q.append((O+nn*width*.62,O-nn*width*.38,np.r_[0,np.cumsum(l)]*16*max(1,round(T/64))*64/T,mat,rim))
    outs=sh.union_all([fix(Polygon(q[0])) for q in Q]); inns=sh.union_all([fix(Polygon(q[1])) for q in Q])
    def ears(P):
        P=[p for i,p in enumerate(P) if np.linalg.norm(np.subtract(p,P[i-1]))>1e-5]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); s=1 if sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))>0 else -1; o=[]
        while len(P)>3:
            best=None
            for i in range(len(P)):
                a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; v=cr(a,b,c)*s
                if v<1e-7 or any(cr(a,b,q)*s>=-1e-9 and cr(b,c,q)*s>=-1e-9 and cr(c,a,q)*s>=-1e-9 for q in P if q not in(a,b,c)): continue
                r=v/max(np.hypot(a[0]-c[0],a[1]-c[1]),1e-9)
                if best is None or r>best[0]: best=(r,i)
            if best is None: break
            i=best[1]; o.append((P[i-1],P[i],P[(i+1)%len(P)])); P.pop(i)
        return o+([tuple(P)] if len(P)==3 else [])
    def lay(sh_,f,m,uvf,flip):
        for g in getattr(sh_,'geoms',[sh_]):
            if g.geom_type!='Polygon' or g.area<getattr(w,'crumb',2e-3): continue
            H=[tuple(p) for p in np.round(g.exterior.coords[:-1],6)]
            if len(H)==4 and g.convex_hull.area-g.area<1e-6: T=[tuple(H)]
            else: T=ears(H)
            for q in T:
                s=sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))); q=q if (s<0)==flip else q[::-1]; V=[f(p) for p in q]; w.R.append((m,[v[0] for v in V],[np.array(uvf(p,v[1]),float) for p,v in zip(q,V)],[v[2] for v in V]))
    G2=[]
    for m,P,U,c in G:                                                         # a piece that is not flat is two triangles: worked out on one plane its last corner would leave its neighbours
        q=np.array(P,float); n=np.cross(q[1]-q[0],q[-1]-q[0]); n/=np.linalg.norm(n)+1e-12
        if len(q)==4 and abs((q[2]-q[0])@n)>.003 and fix(Polygon(q[:,[0,2]])).intersects(outs): G2+=[(m,[P[a] for a in k],[U[a] for a in k],[c[a] for a in k]) for k in((0,1,2),(0,2,3))]
        else: G2.append((m,P,U,c))
    G=G2
    for m,P,U,c in G:
        P=np.array(P,float); xz=P[:,[0,2]]; pg=fix(Polygon(xz))
        if not pg.intersects(outs): w.R.append((m,list(P),U,c)); continue
        flip=sum(xz[i-1][0]*xz[i][1]-xz[i][0]*xz[i-1][1] for i in range(len(xz)))<0; A=np.c_[np.ones(3),xz[:3]]; inv=np.linalg.inv(A); Y=inv@P[:3,1]; U_=inv@np.array(U)[:3]; C_=inv@np.array(c)[:3]; f=lambda p,Y=Y,U_=U_,C_=C_:(lambda b:(np.array([p[0],b@Y,p[1]]),b@U_,np.clip(b@C_,0,1)))(np.array([1,p[0],p[1]])); w0=lambda p,u:u; world=lambda p,u:(p[0]*16,p[1]*16)
        lay(pg.difference(outs),f,m,w0,flip); used=None
        for o,i_,s,mat,rim in Q:
            k=len(o); inn=fix(Polygon(i_)); lay((inn if used is None else inn.difference(used)).intersection(pg),f,w.mat(mat),world,flip); used=inn if used is None else used.union(inn)
        used=inns
        for o,i_,s,mat,rim in Q:
            k=len(o)
            for a in range(k):
                b=(a+1)%k; st=Polygon([o[a],o[b],i_[b],i_[a]])
                if not st.is_valid or not st.intersects(pg): continue
                e=(o[b]-o[a]); L0=np.linalg.norm(e); e=e/L0; t=np.array([-e[1],e[0]]); t=t if t@(i_[a]-o[a])>0 else -t; h=(i_[a]-o[a])@t; lay(st.difference(used).intersection(pg),f,w.mat(rim),lambda p,u,a=a,e=e,t=t,L0=L0,h=h:(s[a]+(s[a+1]-s[a])*np.clip((np.subtract(p,o[a])@e)/L0,0,1),np.clip((np.subtract(p,o[a])@t)/h,0,1)*15.6+.2),flip); used=used.union(st)
def cabin(w,x0,z0,x1,z1,y,h=3.2,rh=2.7,door=0.,ch=(1,-1)):
    """the snowy log cabin: round logs crossing at the corners, lit windows with shutters, a thick white roof with icicles, a porch, a chimney that smokes. The door is in the +z wall, at x = door"""
    hid(w,'box',x0,y,z0,x1,y+h,z1,'floor','floor'); n=int(round(h/.8)); C_=((x0,z1),(x1,z1),(x1,z0),(x0,z0))
    for a,b in zip(C_,C_[1:]+C_[:1]):
        for i in range(n): u=y+h*i/n; v=y+h*(i+1)/n; m=(u+v)/2; d=(b[0]-a[0],b[1]-a[1]); L=np.hypot(*d); o=np.array([d[1],-d[0]])/L*-.12; w.quad([(a[0],u,a[1]),(b[0],u,b[1]),(b[0]+o[0]*-1,m,b[1]+o[1]*-1),(a[0]-o[0],m,a[1]-o[1])],'bark',solid=False,k=.72,uv=[(0,0),(0,L*16),(9,L*16),(9,0)]); w.quad([(a[0]-o[0],m,a[1]-o[1]),(b[0]-o[0],m,b[1]-o[1]),(b[0],v,b[1]),(a[0],v,a[1])],'bark',solid=False,k=1.12,uv=[(9,0),(9,L*16),(18,L*16),(18,0)])
    for x,z in C_: w.drum(x,z,.34,y-.1,y+h-.62*1.0-.34*rh/((z1-z0)/2),6,'wood','bark',cap=False)
    zm=(z0+z1)/2; W_=lambda P,uv=[(14,54),(50,54),(50,10),(14,10)]:w.quad(P,'wins',solid=False,uv=uv,col=np.ones(3))
    for x,d in((x1+.15,1),(x0-.15,-1)): W_([(x,y+.8,zm+d*1.),(x,y+.8,zm-d*1.),(x,y+2.6,zm-d*1.),(x,y+2.6,zm+d*1.)]); w.box(x-.12,y+.62,zm-1.15,x+.12,y+.8,zm+1.15,'snow','wood',bot=True)
    for x in((x0+door)/2-.5,(x1+door)/2+.5): W_([(x-.75,y+1.2,z1+.15),(x+.75,y+1.2,z1+.15),(x+.75,y+2.9,z1+.15),(x-.75,y+2.9,z1+.15)]); w.box(x-.9,y+1.04,z1,x+.9,y+1.2,z1+.3,'snow','wood',bot=True)
    n0=len(w.R); w.gable(x0,z0,x1,z1,y+h,rh,'top5','wood','x',.7); q=.7*rh/((z1-z0)/2)
    for z,s in((z1+.7,1),(z0-.7,-1)):                                                    # a thick edge of snow, with icicles
        P=[(x0-.72,y+h-q-.55,z+.02*s),(x1+.72,y+h-q-.55,z+.02*s),(x1+.72,y+h-q+.05,z+.02*s),(x0-.72,y+h-q+.05,z+.02*s)]; w.quad(P if s>0 else [P[1],P[0],P[3],P[2]],'top5',solid=False,uv=[(0,9),((x1-x0+1.4)*16,9),((x1-x0+1.4)*16,0),(0,0)],col=np.ones(3)*.93)
    stack(w,x1-1.3,y+h+.3,zm-1.1,.62,rh+1.3,1.,'stone','cobble')
# ------------------------------------------------------------------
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
def tree(w,x,z,s=1.3,m=0,y=None,top=1e9):
    """a tree. He climbs the trunk up to where the leaves begin; a fir has branches down to the ground, nothing to climb there"""
    fir=w.theme==5; w.prop(m,x,z,y,yaw=(x*37+z*11)%360,size=s,r=(.55 if fir else .38)*s/1.3,h=2.2*s if fir else 1.35*s+.35,climb=not fir,top=top,big=1)
def lamps(w): w.HARD={**w.HARD,1:{**w.HARD[1],4:.2}}      # a lamp post stands there, not a house
def gang(w,x0,z0,x1,z1,ya,yb):
    """a gangway of planks from roof to roof, with a rail on both sides: from ya at z0 down to yb at z1"""
    y=lambda z:ya+(yb-ya)*(z-z0)/(z1-z0); d=.3; L=np.hypot(z1-z0,ya-yb)*16; W=(x1-x0)*16
    w.quad([(x0,yb,z1),(x1,yb,z1),(x1,ya,z0),(x0,ya,z0)],'plank2',uv=[(0,L),(0,0),(W,0),(W,L)][::1],cut=20); w.quad([(x0,ya-d,z0),(x1,ya-d,z0),(x1,yb-d,z1),(x0,yb-d,z1)],'wood',k=.6,cut=20)
    for x,o in((x1,1),(x0,-1)): w.quad([(x,yb-d,z1),(x,ya-d,z0),(x,ya,z0),(x,yb,z1)][::o],'wood',cut=20)
    w.quad([(x0,yb-d,z1),(x1,yb-d,z1),(x1,yb,z1),(x0,yb,z1)],'wood')
    for x in(x0+.1,x1-.1):
        for t in(.12,.5,.88): z=z0+(z1-z0)*t; w.box(x-.08,y(z)-.1,z-.08,x+.08,y(z)+1.15,z+.08,'wood','wood')
        a,b=z0+(z1-z0)*.08,z0+(z1-z0)*.92
        for q,o in((.07,1),(-.07,-1)): w.quad([(x+q,y(b)+1.02,b),(x+q,y(a)+1.02,a),(x+q,y(a)+1.2,a),(x+q,y(b)+1.2,b)][::o],'wood',solid=False,cut=20)
        w.quad([(x-.07,y(b)+1.2,b),(x+.07,y(b)+1.2,b),(x+.07,y(a)+1.2,a),(x-.07,y(a)+1.2,a)],'wood',solid=False,cut=20); w.quad([(x-.07,y(a)+1.02,a),(x+.07,y(a)+1.02,a),(x+.07,y(b)+1.02,b),(x-.07,y(b)+1.02,b)],'wood',solid=False,k=.7,cut=20)
# ------------------------------------------------------------------ the yard at home
def yard():
    w=World('HOME',1,['grass','path'],water=-.55); w.lim=(-27.5, -27.5, 27.5, 27.5); w.start=(0,0,17); lamps(w)
    def f(x,z): r=np.hypot(x-17,z-8); return .9*sm(20,27,max(abs(x),abs(z)))+(-2.6*(1-sm(3.4,7,r)))
    n0=len(w.R); w.terrain(f,-28,-28,28,28,4,'grass',steep=None); patches(w,n0,[(oval(17,8,7.6,ph=1.),'sand','lip1s'),(oval(0,12,2.9,17.8,5,.0,28),'path','lip1p'),(oval(-9.4,2,10.6,2.7,5,.0,24),'path','lip1p')]); fence(w,-28,-28,28,28,4.2,'hedge')
    house(w,-10,-22,10,-9,8,5,'plaster','win','roofr',door=2); w.box(-5,0,-9,5,.6,-5.6,'floor','wood'); w.box(-5.3,4.2,-9,5.3,4.6,-5.2,'roofb','plaster',bot=True)
    for x in(-4.4,4.4): w.box(x-.34,.6,-6.74,x+.34,.8,-6.06,'plaster','plaster'); w.drum(x,-6.4,.25,.8,4.2,6,'plaster','plaster',cap=False); w.cyl.append((x,-6.4,.3,.6,4.2,1))      # well inside the deck and under the roof
    w.box(5.4,0,-9,8.4,2.2,-6.6,'wood','wood'); toys(w,8.45,0,-9,10.25,3.6,-7.2)
    w.box(-22,0,-24,-15,3,-17,'stone','stone'); w.box(-20.5,3,-22.5,-16.5,3.4,-18.5,'cobble','cobble')                                                # an old well house base
    w.ramp(-15,-22.5,-10.6,-18.5,3,0,'x','path','stone')
    w.box(19,0,-22,26,1.6,-15,'snow','fill5',lip='lip5'); w.box(21,1.6,-22,26,3,-18,'snow','fill5',lip='lip5')
    for x,z in((-20,12),(-12,19),(22,-6),(-23,-4),(9,20)): tree(w,x,z)
    for x,z in((-24,24),(24,24.5),(-8,24.5)): tree(w,x,z,1.15)
    for m,x,z,s,r in((1,-15,20,1.2,30),(2,-17,7.5,1.2,10),(2,-15,8.4,1.1,-15),(2,-19,6.8,1.3,20),(5,23.2,14.2,1.2,0),(5,-24,20,1.4,0),(1,12,-3.4,1.,80),(1,-6.6,-4,.9,0),(1,20.4,18.6,1.4,40),(1,-26,2,1.4,10),
        (6,-3.6,-3.6,1.2,0),(6,3.6,-3.6,1.2,0),(6,-6.4,-7.9,1.,0),(7,5.4,10,1.3,20),(7,-22,8,1.4,-30),(8,-9.6,12.6,1.4,25),(5,-6.4,16.2,1.1,0),(5,-13.6,10.2,.9,0),(4,-4.5,16.9,1.15,0),(4,4.4,11.2,1.15,0),(4,-4.6,4.,1.15,0),(4,4.6,4.4,1.15,0),(4,-12.6,-3.2,1.15,0),(4,-20.6,5.2,1.15,0),(4,12.2,-4.4,1.15,0)): w.prop(m,x,z,yaw=r,size=s)
    for x,z,r in((-3.4,18.2,90),(-3.4,15.4,90),(-3.4,12.6,90),(3.4,18.2,90),(3.4,15.6,90),(5.,8.4,0),(-5.4,5.2,0),(-8.2,5.2,0),(-11,5.2,0),(-5.4,-1.2,0),(-8.2,-1.2,0)): w.prop(3,x,z,yaw=r,size=1.3)
    # boxes of flowers under the windows, a chimney, a pergola over the way
    for x in(-8,8): w.box(x-1.5,4.5,-9,x+1.5,5.,-8.4,'ivy','wood',bot=True)
    stack(w,6.5,8.8,-18.5,.9,4.8); [w.box(x-.2,0,z-.2,x+.2,4.6,z+.2,'wood','wood',skip='tb') for x in(-2.7,2.7) for z in(8.4,10.6)]; [w.box(-3.4,4.6,z-.18,3.4,4.9,z+.18,'wood','wood',bot=True) for z in(8.4,10.6)]; [w.box(x-.16,4.9,7.8,x+.16,5.15,11.2,'ivy','ivy',bot=True) for x in(-2.4,-.8,.8,2.4)]
    w.box(-19,.0,.2,-15,.5,3.8,'plank1','fill1'); w.box(14.5,-3,1.4,19.5,.35,4,'floor','wood')
    P=w.put; P('portal',-17,2,a=1); P('portal',0,-7.2,a=2); P('portal',17,2.6,a=3); P('portal',0,-15.5,a=4,dy=0); P('portal',23.5,-20,a=5); P('portal',-18.5,-20.5,a=6); P('portal',-17.8,-12,a=7)
    w.box(-3,12.2,-17.2,3,13.1,-13.8,'floor','wood'); w.obj[-4]=('portal',0,13.1,-15.5,0,4,0,0,0)                                                    # on the ridge of the roof
    P('door',0,-8.85,y=.6,a=8); doorleaf(w,0,.6,-9); P('sign',4.8,12.4,a=0); P('sign',-13.5,4.6,a=1); P('sign',6.6,-3.6,a=2); P('sign',-8,-7,a=3); P('spring',8.8,-4.6,a=30); w.ring(0,9,2.4,6); w.fish((17,14),(13.2,4.6),(12.5,8),(-20,12))
    P('sign',12.6,14.6,a=11); [P('fish',17+sin(a)*2.2,8+cos(a)*2.2,y=-2.,dy=0) for a in(0,1.57,3.14,4.71)]; w.put('fish',0,-6.2,5.4); w.put('fish',2,-7,5.4); w.put('fish',-2,-7,5.4); return w
# ------------------------------------------------------------------ 1
def garden():
    w=World('GARDEN HILL',1,['grass','path'],water=-.7); w.lim=(-35.5, -35.5, 35.5, 35.5); w.start=(0,0,31); lamps(w)
    def f(x,z): return 1.6*sm(28,36,max(abs(x),abs(z)))+(-3.4*(1-sm(4,9,np.hypot(x-22,z-20))))+.5*sin(x*.21)*cos(z*.19)*sm(8,12,np.hypot(x-24,z+28))*sm(20,26,np.hypot(x,z+10))*(1-sm(28,30,max(abs(x),abs(z))))
    n0=len(w.R); w.terrain(f,-36,-36,36,36,4,'grass',steep=None); patches(w,n0,[(oval(22,20,8.7),'sand','lip1s'),(oval(0,25,2.9,11.6,5,0.,24),'path','lip1p')]); fence(w,-36,-36,36,36,5,'hedge')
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
    w.drum(22,20,2.6,-4,-.2,8,'grass','fill1'); w.put('crate',22,20,b=1); w.golden('THE CRATE ON THE ISLAND',22,20,kind='crate')
    for x,z in((-6,24),(8,26),(-28,8),(-22,-6),(30,4),(28,-12),(-32,28),(13,33),(-19,33)): tree(w,x,z)
    tree(w,-8,-27,1.2); tree(w,-13.2,-3.6,1.05,top=5); tree(w,-14.,-20.,1.1,top=5)
    for m,x,z,s in((1,5,20,1.2),(1,-5,19,1.1),(5,12,22,1.4),(5,-26,16,1.6),(5,-23,19,1.2),(2,16,-22.6,1.2),(2,29,-22.8,1.2),(2,-14,27.4,1.2),(1,27.2,-19,1.3),(2,14,12,1.2),(1,-27,-10,1.2),(5,27.6,29.4,1.2),(1,-27.4,1,1.3)): w.prop(m,x,z,yaw=x*41,size=s)
    w.prop(5,0,-22.5,size=1.6,top=10); w.prop(1,7.4,-4.4,size=.9,top=10); w.prop(7,-13.6,-6.4,size=1.1,top=5,yaw=70); w.prop(6,5.6,3.6,size=1.2,top=5,yaw=20); w.prop(6,-5.6,3.6,size=1.2,top=5,yaw=-20); w.prop(8,9.6,26,size=1.3,yaw=35); w.prop(3,20.2,-22.4,size=1.2,yaw=0); [w.prop(4,x,z,size=1.2) for x,z in((-4.2,27.5),(4.4,17.4),(25.6,-21.4),(-9,10.6))]; w.prop(7,-23.6,26.4,size=1.4)
    P=w.put; P("big",0,-10.5,a=0,d=4); w.golden('KING OF THE HILL',0,-10,kind='boss'); P('spring',-16,-24,a=44); w.golden('ABOVE THE IVY',-28,-28); P('lift',-19,-27,y=8.6,a=5,b=-2,c=2,d=4)
    P('bell',-14,22); w.obj[-1]=('bell',-14,w.floor(-14,22),22,0,32,0,0,0); w.golden('RING THE BELL, RUN TO THE ROOF',23,-28,kind='time',dy=1.); w.golden('EIGHT BLUE FISH',0,14,kind='blue',dy=2.6); w.golden('FIFTY FISH',0,20,kind='fifty')
    for x,z,d in((0,3,1),(15,-12,1),(-14.6,-12,1),(-13.8,25,1),(28,-28,1),(22,14.6,.6),(-28,8,6.4),(0,-17,1)): P('blue',x,z,dy=d)
    w.ring(0,24,3,8); w.ring(22,20,4.6,6,y=-.7,dy=.5); w.ring(22,20,4.2,5,y=-3.6,dy=.7); w.fish((0,15),(0,12),(0,9),(13.5,-6),(13.5,-9),(13.5,-15),(-8.8,-7),(-8.8,-11),(-8.8,-15)); w.ring(0,-12,15.2,14); w.fish((-12,22.4),(-16,25),(20,-28),(26,-28),(-20,14),(-24,10),(30,12),(-28,-22),(-24,-18),(8,-32),(0,-33),(-8,-32),(16,29),(30,-6)); w.ring(0,-12,5.4,5,y=14)
    for t,x,z in(('mouse',10,20),('mouse',-20,12),('frog',14,16),('frog',27,12),('crow',-20,-16),('dog',12,-28),('mouse',14.8,-14),('robo',0,-25.6),('crow',26,-4)): P(t,x,z,dy=3 if t=='crow' else 0)
    P('box',-3,28,dy=2.4,a=3); P('box',3,28,dy=2.4,b=2); P('box',14.8,-19.6,dy=2.4,a=5); P('tuna',-32,-20); P('sign',2.8,27,a=4); P('milk',0,-33,dy=0); return w
# ------------------------------------------------------------------ 2: a small cat in a big house
def bighouse():
    w=World('THE BIG HOUSE',0,['floor','rug'],inside=True); w.lim=(-25.5, -19.5, 25.5, 17.5); w.low=-13; w.start=(0,0,17); X,Z,H=26,20,18; w.glow=[(0,12,0,20,(.16,.12,.05)),(24,3,-2,11,(.40,.18,.05))]; w.maptop=17
    carpet(w,-X,-Z,X,Z,-9,-5,9,9,'floor','clothr'); w.quad([(-X,H,-Z),(X,H,-Z),(X,H,Z),(-X,H,Z)],'plaster',fl=32,cut=13)
    for a,b in(((X,-Z),(-X,-Z)),((-X,Z),(X,Z)),((X,Z),(X,-Z)),((-X,-Z),(-X,Z))):
        b,a=(a,b); w.wall(a,b,0,H,'paper',NOGRAB,vis=False); w.wall(a,b,0,4,'panel',solid=False,ks=(.8,1)); w.wall(a,b,4,H,'paper',solid=False)
    # windows and curtains on the far wall
    for cx in(-13,13):
        w.wall((cx-4,-Z+.1),(cx+4,-Z+.1),5,13,'win',solid=False,uv=[(0,64),(64,64),(64,0),(0,0)]); w.box(cx-7,13.6,-Z,cx+7,14.2,-Z+.76,'wood','wood',sfl=CLIMB,bot=True)      # the rail: claws hold in it, so he gets on top
        for s in(-1,1): w.box(cx+s*5.5-1.5,.4 if cx+s*5.5<-10 else 3.7,-Z,cx+s*5.5+1.5,13.6,-Z+.7,'curtain','curtain',sfl=CLIMB,skip='bt')
    # sofa
    w.box(-7,0,-18,7,3,-11.4,'clothb','clothb'); w.box(-7,3,-19.2,7,7.4,-16.6,'clothb','clothb'); [w.box(s*8.1-1.1,0,-19.2,s*8.1+1.1,4.8,-11,'clothb','clothb') for s in(-1,1)]; w.box(-5,3,-16.6,-1,4,-13,'clothr','clothr')
    # table and chairs
    w.box(-7.5,6.4,-2,7.5,7,7,'rug','wood',bot=True,under='wood'); [w.box(x-.5,0,z-.5,x+.5,6.4,z+.5,'wood','wood',skip='t') for x in(-6.4,6.4) for z in(-1,6)]
    for x,s in((-11,1),(11,-1)): w.box(x-1.7,2.8,.8,x+1.7,3.4,4.2,'clothr','wood',bot=True); w.box(x-s*1.7-.3,3.4,.8,x-s*1.7+.3,8,4.2,'wood','wood'); [w.box(x+i*1.3-.25,0,2.5+j*1.3-.25,x+i*1.3+.25,2.8,2.5+j*1.3+.25,'wood','wood',skip='t') for i in(-1,1) for j in(-1,1)]
    w.drum(2,2,1.6,7,7.5,10,'plaster','roofb'); w.drum(-1.9,3.5,.9,7,8.6,8,'clothg','clothg')
    # the bookshelf along the left wall, with steps of books
    w.wall((-23.4,14),(-23.4,-8),0,15,'books',CLIMB*0); w.S=w.S; [w.box(-23.6,y-.4,-8,-21.6,y,14,'wood','wood',bot=True) for y in(4,8,12)]; w.box(-26,15,-8.3,-21.6,15.6,14.3,'wood','wood',bot=True); [w.box(-26,0,z-.3,-21.4,15,z+.3,'wood','wood',skip='t') for z in(-8,3,14)]
    for y,z,h in((0,11,2),(0,8.8,1.2),(4,-4,2.2),(4,-1.6,1.3),(8,8,2),(8,10.4,1.2),(12,-3,1.6)): w.box(-23.4,y,z-1,-21.8,y+h,z+1,'clothg','clothr' if h>1.5 else 'clothb')
    # the hearth on the right: a tunnel into the chimney
    w.box(21,0,-9,26,7,-5,'stone','bricks'); w.box(21,0,1,26,7,5,'stone','bricks'); w.box(20.4,7,-9.6,26,7.8,5.6,'floor','wood',bot=True); w.box(24.6,0,-5,26,7,1,'bricks','bricks',sfl=CLIMB,skip='t'); w.box(21,7.8,-8,26,18,-5,'bricks','bricks',skip='t'); w.box(21,7.8,1,26,18,4,'bricks','bricks',skip='t'); w.box(21,10.6,-5,22,18,1,'bricks','bricks',skip='t',bot=True)
    # toys, cupboard with the television, lamp over the table
    w.box(10,0,-19.2,20,3.6,-14.6,'wood','cabinet'); w.box(11.8,3.6,-18.7,18.2,8.6,-15.6,'wood','wood'); w.box(12.6,3.9,-19.1,17.4,7.6,-18.7,'metal','metal',skip='f'); w.wall((11.8,-15.56),(18.2,-15.56),3.6,8.6,'tv',solid=False,uv=[(0,64),(64,64),(64,0),(0,0)]); [w.quad([(15+s*.1,8.6,-17.),(15+s*.3,8.6,-17.),(15+s*1.9,11.4,-17.),(15+s*1.8,11.4,-17.)][::s*o],'metal',solid=False) for s in(-1,1) for o in(-1,1)];      # his favourite programme
    toys(w,20.6,0,-19.4,22.8,2.2,-17.2)
    for x,z,y,s in((-17,16,0,2.2),(-19.4,16.4,0,4.2),(-14.6,17,0,2.),(13,14,0,2.1),(15.2,15.2,0,4.2),(17.4,13.8,0,2.1),(22,14,0,2.2)): toys(w,x-1.1,y,z-1.1,x+1.1,y+s,z+1.1)
    w.drum(0,2.5,4.4,12.4,13.2,10,'clothr','clothr',bot=True); w.drum(0,2.5,.14,13.2,18,5,'metal','metal',cap=False)
    w.box(22.2,0,-3.5,24.3,.25,-.5,'metal','metal'); w.props.append((102,23.2,.25,-2.,-90,1.3,0)); P=w.put; P('big',-16,-5,a=2,d=5); w.golden('THE MAD VACUUM CLEANER',-16,-5,kind='boss'); w.golden('ON TOP OF THE BOOKSHELF',-23,-6.6); w.golden('UP THE CHIMNEY',23.6,-2,y=7.8,dy=1.2); P('bell',5,-14.4,a=40); w.golden('RING THE BELL, UP TO THE LAMP',1.7,2.9,kind='time',dy=1.1); w.golden('EIGHT BLUE FISH',0,-9,kind='blue',dy=2); w.golden('FIFTY FISH',0,16,kind='fifty')
    P('lift',-15,2.5,y=15.4,a=9,b=-2,d=5); P('spring',18.6,8,a=44); P('spring',-6.4,6,y=7,a=36)
    for x,z,d,t in((-13,-19,1,15),(19,-4,1,9),(0,2.5,1.4,6),(0,-18,1,9),(-22.4,1,1,9),(15,-17,1,9),(15.2,15.2,1,9),(-19.4,16.4,1,9)): P('blue',x,z,dy=d,top=t)
    w.ring(0,2.5,3.2,8,y=0); w.ring(0,2.5,3.6,8,y=7); w.fish((-5,-14),(-2,-13),(2,-13),(-4,-18),(4,-18),(12,-12),(16,-12),(20,-12),(-16,-10),(-16,-6),(-16,-2),(20,10),(23,8),(10,16),(-10,16),(-24,10),(-24,6),(-24,2),(-24,-2),(19.4,-2),(18.6,3),(18.6,-7)); [P('fish',-22.6,z,y=4.8) for z in(6,9,12)]; [P('fish',-22.6,z,y=8.8) for z in(-6,-3,0)]; [P('fish',-22.6,z,y=12.8) for z in(5,8,11)]
    for t,x,z in(('mouse',-14,8),('mouse',14,6),('mouse',2,3),('spider',-13,10),('robo',14,-10),('dog',-18,-12),('bat',11.3,2)): P(t,x,z,y=9 if t=='spider' else 5 if t=='bat' else None,top=.5,c=4)
    P('box',-4,16.5,dy=2.4,a=3); P('box',4,16.5,dy=2.4,b=2); P('box',-24,10,dy=2.4,b=3); P('crate',22,-12,a=3); P('crate',23.4,-12,a=3); P('sign',3,13.6,a=5); return w
# ------------------------------------------------------------------ 3
def harbor():
    w=World('HARBOR',3,['sand','floor'],water=0.); w.lim=(-39.5, -43.5, 39.5, 37.5); w.start=(0,0,33); w.low=-30; w.HARD={**w.HARD,3:{**w.HARD[3],7:.2}}
    def f(x,z):
        y=-9+1.2*sin(x*.17)*cos(z*.2); y=max(y,-9+10.4*(1-sm(6,15,np.hypot(x-28,z-14)))); y=max(y,-9+9*(1-sm(3,14,np.hypot(x+24,z+22)))); return y+7.*sm(34,42,max(abs(x),-z-2))
    w.terrain(f,-40,-44,40,24,4,'sand',steep=None); 
    for a in((-41.5,-46,-40,24),(40,-46,41.5,24),(-41.5,-46,41.5,-44)): w.wall((a[0],a[3]),(a[2],a[3]),-10,20,'sand',NOGRAB,vis=False); w.wall((a[2],a[3]),(a[2],a[1]),-10,20,'sand',NOGRAB,vis=False); w.wall((a[2],a[1]),(a[0],a[1]),-10,20,'sand',NOGRAB,vis=False); w.wall((a[0],a[1]),(a[0],a[3]),-10,20,'sand',NOGRAB,vis=False)
    w.box(-40,-10,24,40,1.2,38,'cobble','fill3','lip3'); w.box(-42,1.2,38,42,6,40,'stone','stone',sfl=NOGRAB); w.box(-42,-10,24,-40,6,40,'stone','stone',sfl=NOGRAB); w.box(40,-10,24,42,6,40,'stone','stone',sfl=NOGRAB)
    house(w,-34,28,-24,36,5,4,'plaster','win','roofr',door=1,y=1.2,side='r'); house(w,-19,29,-11,37,5,3.4,'plaster','win','roofb',door=0,y=1.2,side='r'); house(w,20,28,32,36,6,4,'plaster','win','roofg',door=0,y=1.2,side='l'); stack(w,-31,8.4,32,.7,3.2); stack(w,28.4,9.4,32,.7,3.4)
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
    P=w.put; P('big',28,14,a=5,d=3); w.golden('THE CRAB ON THE SANDBANK',28,14,kind='boss'); w.golden('THE LAMP OF THE LIGHTHOUSE',-24,-17.9,top=17,dy=1.1); w.golden('IN THE CROWS NEST',18,-13.6,top=12,dy=1.1); w.golden('THE ARCH BELOW THE WAVES',-2,-30,top=-5,dy=1.2); w.golden('EIGHT BLUE FISH',-14,6,kind='blue',dy=2); w.golden('FIFTY FISH',0,28,kind='fifty')
    for x,z,d,t in((-14,12,2.5,0),(10,0,2.5,0),(4,-14,1.5,-2),(-36,-34,1.5,9),(-24,-28.4,1,3),(29,-31,1,0),(-2,-30,1,0),(34,-10,1,9)): P('blue',x,z,dy=d,top=t)
    w.fish((-14,20),(-14,16),(-14,12),(-14,8),(10,20),(10,14),(10,8),(10,2),(14,-4),(18,-4),(22,-4),(9,-13),(9,-17),(20,-13),(23,-15),(-30,26),(-20,26),(20,26),(30,26),(-6,30),(6,30)); [P('fish',-24+sin(i*.45+.3)*5.2,-22+cos(i*.45+.3)*5.2,y=3.4+i*.74) for i in range(1,18,3)]; [P('fish',x,z,y=-3.4,dy=0) for x,z in((-2,14),(0,8),(2,2),(0,-4),(-4,-10),(-8,-16),(4,-22),(12,-26),(20,-28),(-2,-22))]; w.ring(28,14,3.4,6); w.ring(-24,-22,7.,8,y=2.2)
    for x,z,s,m in((-37,30,1.2,5),(35,33,1.2,5),(-14.8,4.6,1,5),(8.8,-5.4,1,5),(-9,34,1.1,2),(-7.6,35,1,2),(14,35,1.1,2),(22.6,18.6,1.2,4),(31.5,7.8,1.2,4),(-29,-24.6,1.1,2)): w.prop(m,x,z,yaw=x*31,size=s)
    w.prop(1,-22,8,y=-.25,yaw=40,size=1.5); w.prop(1,30,-6,y=-.25,yaw=200,size=1.5)
    for t,x,z in(('crab',-20,27),('crab',4,26),('puffer',0,2),('puffer',14,-22),('puffer',-14,-6),('crow',4,12),('mouse',34,30),('crab',-27,-15)): P(t,x,z,y=-3 if t=='puffer' else 4.5 if t=='crow' else None,a=4)
    P('lift',-6,-12,y=.5,a=-7,c=-4,d=5); P('box',0,28.6,dy=2.4,a=4); P('box',2.6,28.6,dy=2.4,b=2); P('sign',3.4,29.6,a=6); P('spring',12,-9,y=1.1,a=32) if 0 else None; P('milk',9.4,-15,top=9); [w.prop(7,x,z,size=1.2) for x,z in((-6,25.4),(6.2,25.4),(-20.6,25.6),(20.4,25.6),(37.2,25.6),(-15.4,14.),(-12.5,4.7),(11.4,12.),(8.7,-1.),(22.8,-2.8))]; return w
# ------------------------------------------------------------------ 4
def rooftops():
    w=World('ROOFTOPS',2,['top2','blocks']); w.low=-16; w.start=(0,0,27)
    def b(x0,z0,x1,z1,y,top='roofb',edge=True,lit='winv',wall='wallv'):
        w.box(x0,-26,z0,x1,y,z1,top,wall,vis_=False) if 0 else None
        w.quad([(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)],top)
        for a,c in(((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))):
            L=np.hypot(c[0]-a[0],c[1]-a[1]); n=max(1,int(round(L/4.6))); w.wall(a,c,-26,y,wall,vis=False); w.quad([(a[0],y-1,a[1]),(c[0],y-1,c[1]),(c[0],y,c[1]),(a[0],y,a[1])],'lip2',uv=[(0,16),(L*16,16),(L*16,0),(0,0)],solid=False)
            w.quad([(a[0],y-13,a[1]),(c[0],y-13,c[1]),(c[0],y-1,c[1]),(a[0],y-1,a[1])],lit,uv=[(0,192),(n*64,192),(n*64,0),(0,0)],solid=False,ks=[.86,.86,1,1],cut=12.5); o=np.sign(c[1]-a[1])*.12,-np.sign(c[0]-a[0])*.12; A_,B_=(a[0]+o[0],a[1]+o[1]),(c[0]+o[0],c[1]+o[1]); w.quad([(A_[0],y-13,A_[1]),(B_[0],y-13,B_[1]),(B_[0],y-3.4,B_[1]),(A_[0],y-3.4,A_[1])],'mist',uv=[(0,62),(8,62),(8,1.4),(0,1.4)],col=np.ones(3),solid=False,cut=99)      # far below everything is lost in bright haze
    [b(*q,'roofr') for q in((-8,20,8,32,0),(-22,12,-10,24,2),(-6,4,8,15,3.6),(12,10,24,26,1.2),(14,-8,26,5,6),(-26,-10,-12,7,5.6),(-6,-16,8,-1,9),(14,-28,28,-13,11),(-28,-30,-13,-15,12.5),(-6,-32,2,-21,15.5),(3.4,-32,9,-21,19))]      # one town, one kind of roof: red tiles everywhere
    w.gable(-25.4,-9.4,-19.7,6.4,5.6+.35*2.7/2.85,2.7,'roofr','wallv','z',.35,trim='floor',attic='winv')      # grows out of the roof: its eaves lie on the tiles
    # chimneys, water tower
    for x,z,y0,h in((-5,29,0,3),(20,22,1.2,3.4),(5.6,6,3.6,3),(24,2,6,3),(-4,-3,9,2.6),(26,-26,11,4),(-26,-17,12.5,3)): stack(w,x,y0,z,.8,h)
    [w.drum(20+i*2.4,-20.5+j*2.4,.3,11,14.6,5,'wood','wood',cap=False) for i in(-1,1) for j in(-1,1)]; w.drum(20,-20.5,3.9,14.6,20,10,'wood','wood',lip='lip3',bot=True,a0=pi/10); w.drum(20,-20.5,4.2,20,22.6,10,'roofr','roofr',r1=.05,a0=pi/10,bot=True); w.box(18.2,19.5,-16.85,21.8,19.95,-15.1,'plank2','wood',bot=True); [w.box(x-.12,18.0,-16.8,x+.12,19.5,-16.55,'wood','wood',skip='t') for x in(18.5,21.5)]; w.box(19,11,-15.1,21,19.9,-14.85,'ivy','ivy',sfl=CLIMB,bot=True)      # a balcony on the front of the tank; the ivy hangs from its edge, in front of all the wood
    # ways across
    w.box(-10.2,1.2,17,-7.8,1.6,20.6,'plank2','wood',bot=True); w.box(8,2.2,12,12,2.7,13.4,'plank2','wood',bot=True); w.box(-12.2,5.0,-6,-5.8,5.5,-4.8,'plank2','wood',bot=True); w.box(8,8.6,-6,14.2,9.1,-4.6,'plank2','wood',bot=True) ; w.box(-13.2,12.6,-25,-5.8,13.1,-24,'plank2','wood',bot=True)
    # balconies, each held by the wall behind it: from roof to roof one simple jump is enough
    def balcony(x0,z0,x1,z1,y,n):
        w.box(x0,y-.4,z0,x1,y,z1,'floor','wood',bot=True); nx,nz=n; mx,mz=(x0+x1)/2,(z0+z1)/2; hx,hz=(x1-x0)/2,(z1-z0)/2
        for s in(-.7,.7): x,z=(mx+s*hx,mz) if nz else (mx,mz+s*hz); a=(x-nx*hx,z-nz*hz); q=(a[0]+nx*(hx*1.4),a[1]+nz*(hz*1.4)); o=(.12*abs(nz),.12*abs(nx)); w.quad([(a[0]-o[0],y-1.7,a[1]-o[1]),(a[0]+o[0],y-1.7,a[1]+o[1]),(q[0]+o[0],y-.4,q[1]+o[1]),(q[0]-o[0],y-.4,q[1]-o[1])],'wood',solid=False,k=.8); w.quad([(q[0]-o[0],y-.4,q[1]-o[1]),(q[0]+o[0],y-.4,q[1]+o[1]),(a[0]+o[0],y-1.7,a[1]+o[1]),(a[0]-o[0],y-1.7,a[1]-o[1])],'wood',solid=False,k=.7)
    balcony(-1.6,15,3.6,17.4,1.9,(0,1)); balcony(-20,7,-15.4,9.4,3.7,(0,1)); balcony(-12,1.4,-9.4,5.2,4.7,(1,0)); gang(w,16,4.6,18.8,12.2,6.02,1.22)
    w.box(-6.16,5.0,-6.5,-6,9,-4.3,'ivy','ivy',sfl=CLIMB,skip='t',bot=True); w.box(8,2.7,12.1,8.0,3.6,13.3,'ivy','ivy') if 0 else None      # and ivy up the wall behind the plank
    P=w.put; P('crumb',9.8,8.6,y=4.4); P('crumb',12.2,6.2,y=5.2); P('lift',-9.6,-10,y=6.4,b=5,d=4); P('lift',10.6,-15,y=9.2,b=2,d=3); P('lift',-9.4,-19,y=12.6,b=1,c=-1,d=3); P('spring',17,-24,a=52); P('spring',-15,-13+.4,y=5.6,a=1) if 0 else None
    P('big',20,-1.6,a=1,d=5); w.golden('THE BIG CROW',20,-1.6,kind='boss'); w.golden('BETWEEN TWO WALLS',6,-27); w.golden('ON THE WATER TOWER',20,-17.2,top=20,dy=1.3) if 0 else w.golden('ON THE WATER TOWER',20,-16,top=21,dy=1.2); P('bell',-20.4,-22,a=26); w.golden('RING THE BELL, RUN BACK DOWN',0,26,kind='time'); w.golden('EIGHT BLUE FISH',1,-8,kind='blue',dy=2); w.golden('FIFTY FISH',0,23,kind='fifty')
    for x,z,d,t in((-5,29,1,9),(-22.4,-2,1.2,12),(24,2,1,12),(10,12.7,1,9),(-9,-5.4,1,9),(26,-26,1,20),(-2,-26,1,30),(-20,20,1,9)): P('blue',x,z,dy=d,top=t)
    w.ring(0,25,2.6,8); w.ring(18,18,3.6,8); w.ring(-16,18,3,8); w.ring(1,9,3.2,6); w.ring(-15.6,-2,2.4,6); w.ring(1,-8,3.6,8); w.ring(-20.4,-22,3.6,8); w.fish((10,-5.3),(12.4,-5.3),(-9,18.6),(-11,-24.5),(-8.4,-24.5),(16,-15),(24,-15),(17,3),(22,-6)); 
    for t,x,z in(('mouse',-16,16),('mouse',18,14),('crow',10,18),('bat',-9,2),('spider',4,-4),('robo',3,-12),('mouse',22,-24),('dog',-17,-27),('robo',20,24)): P(t,x,z,y=8 if t=='crow' else 8 if t=='bat' else None,top=13) if t!='spider' else None
    for m,x,z,s,r,h in((3,15,24,1.1,0,0),(3,-11.6,22.4,1.1,0,0),(5,6,30,1.1,0,0),(5,-7,12,1.,0,0),(2,-24,-28,1.2,0,0),(2,7,13.6,1.1,0,0)):
        if w.floor(x,z,30) is not None and w.floor(x,z,30)>-20: w.prop(m,x,z,yaw=x*20,size=s)
    P('box',3,24,dy=2.4,a=4); P('box',-3,24,dy=2.4,b=2); P('sign',4,28,a=7); P('milk',-18,-17,top=20); P('tuna',26,-15,top=14); return w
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
DARK=(0x10/255,0x22/255,0x50/255)                                          # the colour in which the shaft is lost, below and far off; the game fills the picture with it
def slidehall(w):
    """an endless shaft of ice, a place of its own behind the cabin's door: a ledge high up, a long winding slide, and below nothing at all, until the ice floe at the end of it, on which the pillars stand"""
    from scipy.interpolate import CubicSpline
    X0,X1,Z0,Z1,H,D=-30,30,-112,-52,50,-52; w.lim=(-35.5,-111.5,35.5,35.5); w.view=(-36,-36,36,36); w.tall=40; w.wall((-36,-36.3),(36,-36.3),0,60,'snow',NOGRAB|32,vis=False); w.wall((36,-37),(-36,-37),0,60,'snow',NOGRAB|32,vis=False); n0=len(w.R)
    w.quad([(X0,H,Z0),(X1,H,Z0),(X1,H,Z1),(X0,H,Z1)],'ice',32,uv=[(0,0),(480,0),(480,480),(0,480)],cut=20,k=.8)
    for a,b in(((X0,Z0),(X1,Z0)),((X1,Z0),(X1,Z1)),((X1,Z1),(X0,Z1)),((X0,Z1),(X0,Z0))): w.wall(a,b,-30,H,'ice',NOGRAB,vis=False); w.quad([(a[0],D,a[1]),(b[0],D,b[1]),(b[0],H,b[1]),(a[0],H,a[1])],'ice',solid=False,uv=[(0,832),(512,832),(512,0),(0,0)],cut=15.1,k=1.05)
    # the slide itself: corner points seen from above, a smooth line through them, falling evenly
    K=np.array([(-13.5,-104),(-6,-104),(6,-104.5),(17,-103),(23,-95),(19,-86),(8,-84),(-6,-88),(-18,-86),(-23,-77),(-16,-69),(-4,-71),(8,-74),(19,-71),(22,-62.5),(13,-57.5),(4,-58),(-3,-58)],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))]; cs=CubicSpline(d,K); n=46; t=np.linspace(0,d[-1],n+1); u=t/d[-1]
    Y=np.interp(u,[0,.03,.30,.36,.62,.68,.95,1],[44,43.4,29.5,27.6,15.2,13.6,2.6,2.2]); C_=[(*cs(t[i])[:1],Y[i],cs(t[i])[1]) for i in range(n+1)]; C_=[tuple(map(float,p)) for p in C_]; track(w,C_,5.0,'ice','snow')
    w.box(-28,42,-112,-13.5,44,-99,'snow','fill5','lip5',bot=True); w.drum(-24.5,-106.5,3.2,D,42,8,'fill5','fill5',cap=False)
    w.drum(-12.5,-60.2,9.7,D,2.2,14,'snow','fill5','lip5')                          # the floe: the only ground there is
    for x,z,r,h in((-19.4,-63.6,.9,17),(-20.2,-57.4,.7,11),(-8.0,-66.3,.8,13.5),(-15.4,-53.4,.75,14)): w.drum(x,z,r*1.45,2.2,2.7,7,'snow','ice',cap=True); w.drum(x,z,r,2.7,2.2+h,7,'snow','ice',r1=r*.5)
    for i in(9,15,21,33): x,y,z=C_[i]; w.drum(x,z,1.0,D,y-1.5,6,'ice','ice',cap=False)
    for x,z,r,h in((0,-95,2.6,36),(9,-65.8,2.0,24)): w.drum(x,z,r,D,h,7,'snow','fill5','lip5',r1=r*.55)
    M_=dict(ice=(.62,.86,.98),snow=(.95,.97,1.),fill5=(.66,.38,.28),lip5=(.85,.84,.86)); k=lambda y:float(sm(-40,16,y)); g=lambda m,p,c:np.asarray(c,float)*k(p[1])+np.minimum(1,np.array(DARK)/np.array(M_.get(w.mats[m],(.8,.8,.8))))*(1-k(p[1]))
    if len(w.light(np.zeros(3),np.array([0,1.,0])))==3: w.R[n0:]=[(m,P,U,[g(m,p,c) for p,c in zip(P,c_)]) for m,P,U,c_ in w.R[n0:]]
    else: w.sink=lambda y:sm(-40,16,y),DARK,M_                                 # on the 3DS the light is baked into a picture later, and sinks into the dark there
    P=w.put; P('gate',-23,-111.85,y=44,a=2,b=1,c=60); P('gate',-9,-52.3,y=2.2,a=3,b=1,yaw=180); doorleaf(w,-23,44,-112); doorleaf(w,-9,2.2,-52,-1); P('bell',-18.5,-107,y=44,a=30); P('sign',-17.6,-101,y=44,a=8); [P('fish',C_[i][0],C_[i][2],y=C_[i][1]+.8) for i in range(4,46,3)]; w.slideend=(-7.6,2.2,-58)
def snowhill():
    w=World('SNOWY HILL',5,['snow','ice'],water=None); w.lim=(-35.5, -35.5, 35.5, 35.5); w.start=(-4,0,31); w.low=-14
    def f(x,z): return 2.*sm(26,36,max(abs(x),abs(z)))+.35*sin(x*.3)*cos(z*.27)*(1-sm(24,28,max(abs(x),abs(z))))
    lake=lambda x,z:np.hypot(x-20,z-18)<10.4
    n0=len(w.R); w.terrain(lambda x,z:f(x,z) if not lake(x,z) else f(x,z)*0,-36,-36,36,36,4,'snow',steep=None); patches(w,n0,[(oval(20,18,8.6,ph=.7),'ice','lip5i'),(oval(-4,27,2.9,9.8,5,0.,22),'path','lip5p')]); fence(w,-36,-36,36,36,6,'top5')
    # the mountain
    w.drum(-4,-12,19,-.6,6,14,'snow','fill5','lip5'); w.drum(-6,-14,13,6,14,12,'snow','fill5','lip5'); w.drum(-6,-16,7.6,14,24,10,'snow','fill5','lip5')
    w.ramp(-7,6,-1,21.5,6,0,'z','path','fill5',base=-.4,land=1.6); w.spiral(-6,-14,12.6,16.7,-34,-116,6,14,'path','fill5',6,n=11)
    w.steps(-6,-16,7.2,10.4,2.2+.21,-.42,6,13.95,1.65,1,'snow','ice',base=14)
    cabin(w,-10.4,-21.8,-2.2,-16.6,24,h=4.8,rh=2.9,door=-6.3)
    slidehall(w); e=w.slideend
    for x,z in((-26,26),(26,26),(-28,14),(29.4,2),(12,27.6),(-14,27),(28.6,-14),(-20,30),(31.6,30),(-32,3),(31,14),(21,-28),(-24,-10),(-10,31.4)): tree(w,x,z,1.25+.2*sin(x*3+z),0)
    w.prop(1,-22,22,size=1.9,yaw=30,r=1.5,h=4.4); w.prop(3,20,8.8,yaw=20,size=1.5); w.prop(5,.2,19.4,size=1.2); w.prop(5,-8.2,24,size=1.2); w.prop(5,.2,29,size=1.2); w.prop(4,26,10,size=1.6); w.prop(4,-26,8,size=1.3); w.prop(4,4,-4,size=1.2,top=7)
    w.box(-33,0,-32,-26,3,-26,'snow','fill5','lip5'); w.box(-33,3,-32,-29,8.4,-28,'snow','fill5','lip5'); w.box(-29,3,-31.4,-28.8,8.2,-28.6,'ivy','ivy',sfl=CLIMB,skip='t')
    P=w.put; P('gate',-6.3,-16.45,y=24,a=1,b=2,c=-60); doorleaf(w,-6.3,24,-16.6); w.golden('RING THE BELL AND SLIDE',e[0],e[2],y=e[1]+1.2,kind='time'); w.golden('THE CABIN AT THE TOP',-10.6,-12.6,top=25) ; P('big',20,18,a=7,d=5); w.golden('THE FROZEN FROG',20,14,kind='boss'); w.golden('BEHIND THE ICE CLIFF',-31,-30); w.golden('EIGHT BLUE FISH',-4,15,kind='blue',dy=3); w.golden('FIFTY FISH',-4,24,kind='fifty')
    for x,z,d,t in((-4,12,1,9),(-18.4,-8,1,15),(-15,-19,1,15),(13,-12,1,7),(-22,27,1,9),(-28,-28.4,1,4),(30,-30,1,9),(3,-22,1,7)): P('blue',x,z,dy=d,top=t)
    w.ring(20,18,6,8,y=0); w.ring(-4,26,2.6,6); w.fish((-4,18),(-4,15),(-4,9),(-18.5,-5),(-18.5,-10),(-18.5,-15)); [P('fish',-4+sin(i*pi/6+.12)*16.2,-12+cos(i*pi/6+.12)*16.2,y=7.1) for i in range(12)]; w.fish((-20,16),(-26,20),(-30,20),(10,24),(32,20),(33,-6),(30,-24),(20,-32),(6,-33),(-10,-33)); w.ring(-6,-14,10.6,8,y=14)
    for t,x,z in(('mouse',10,18),('mouse',-14,20),('dog',-24,-20),('crow',28,-20),('mouse',17,-10),('mouse',-13,-20),('frog',-30,2),('crow',-10,10)): P(t,x,z,dy=3 if t=='crow' else 0)
    P('box',-7,28,dy=2.4,a=4); P('box',-1,28,dy=2.4,b=2); P('spring',12,-26,a=44); P('milk',-14.5,-21,top=15); return w
# ------------------------------------------------------------------ 6
def torch(w,x,y,z,nx,nz):
    """a torch on a wall that looks along (nx,nz): an iron ring, a stick that leans out, and on it the fire the game paints"""
    a=np.array([x,y-.35,z],float); b=np.array([x+nx*.42,y+.45,z+nz*.42]); s=np.array([nz,0,-nx])*.085; u=np.array([nx*.07,-.06,nz*.07]); f=lambda *P:w.quad(list(P),'wood',solid=False,k=1.1,uv=[(0,0),(3,0),(3,14),(0,14)]); f(a-s+u,a+s+u,b+s*1.5+u*1.5,b-s*1.5+u*1.5); f(a+s+u,a+s-u,b+s*1.5-u*1.5,b+s*1.5+u*1.5); f(a-s-u,a-s+u,b-s*1.5+u*1.5,b-s*1.5-u*1.5); f(b-s*1.5+u*1.5,b+s*1.5+u*1.5,b+s*1.5-u*1.5,b-s*1.5-u*1.5)
    w.box(x-.2 if nz else min(x,x+nx*.12),y-.55,z-.2 if nx else min(z,z+nz*.12),x+.2 if nz else max(x,x+nx*.12),y-.15,z+.2 if nx else max(z,z+nz*.12),'metal','metal',bot=True); w.props.append((101,float(b[0]),float(b[1]),float(b[2]),0,1.,0))
def cellar():
    w=World('CELLAR',4,['cave','stone'],water=-1.2,inside=True); w.low=-13; w.start=(0,0,32); w.maptop=9; w.glow=[(x,3.8,z,9,(.60,.38,.12)) for x,z in((-6.6,26),(6.6,26),(-18.4,12.4),(18.4,12.4),(-4.6,-8.4),(4.6,-8.4),(-11.4,-26),(11.4,-26),(-32.4,9),(34.4,5))]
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
    hall(26,-8,36,18,9,[('l',2,8,5)]); w.quad([(20,0,8),(26,0,8),(26,0,2),(20,0,2)],'stone'); w.quad([(20,5,2),(26,5,2),(26,5,8),(20,5,8)],'cave',32,k=.6); w.wall((26,8),(20,8),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((20,2),(26,2),0,5,'cave',NOGRAB,ks=(.8,.9))
    w.box(28,0,-8,36,2.4,-4,'stone','cave','lip4'); w.box(33,0,12,36,1.8,18,'wood','wood'); w.box(33.6,1.8,14,36,3.8,18,'wood','wood'); w.box(26,4.9,9,29,6,18,'top4','cave','lip4',ltop=.6,bot=True)
    w.quad([(-3,0,-10),(3,0,-10),(3,0,-16),(-3,0,-16)],'stone'); w.quad([(-3,5,-16),(3,5,-16),(3,5,-10),(-3,5,-10)],'cave',32,k=.6); w.wall((3,-10),(3,-16),0,5,'cave',NOGRAB,ks=(.8,.9)) if 0 else None; w.wall((-3,-10),(-3,-16),0,5,'cave',NOGRAB,ks=(.8,.9)); w.wall((3,-16),(3,-10),0,5,'cave',NOGRAB,ks=(.8,.9)); hall(-13,-38,13,-16,11,[('f',-3,3,5)]); w.drum(-8,-22,1.3,0,3,8,'top4','cave','lip4'); w.drum(8,-22,1.3,0,3,8,'top4','cave','lip4')
    [torch(w,*q) for q in((-7.9,3.,26,1,0),(7.9,3.,26,-1,0),(-19.9,3.2,12.4,1,0),(19.9,3.2,12.4,-1,0),(-4.6,3.2,-9.9,0,1),(4.6,3.2,-9.9,0,1),(-12.9,3.4,-26,1,0),(12.9,3.4,-26,-1,0),(-33.9,3.,9,1,0),(35.9,3.4,5,-1,0))]
    P=w.put; P('big',0,-28,a=3,d=9); w.golden('THE SPIDER IN THE DARK',0,-28,kind='boss'); w.golden('UP THE SHAFT',-27.4,-1.8,top=14); w.golden('THE LEDGE OVER THE CANAL',18,-6,top=11); P('bell',0,12.4,a=34); w.golden('THE BELL AND THE BALCONY',-18,-7,kind='time',top=11); w.golden('EIGHT BLUE FISH',0,-6,kind='blue',dy=2); w.golden('FIFTY FISH',0,25,kind='fifty')
    P('lift',-8,10,y=6.6,a=3,b=0,d=3) if 0 else None; P('lift',-7,-5,y=9.6,a=5,d=4); P('lift',5,-5,y=9.6,a=3,d=3); P('lift',-15,3,y=6.2,b=3,d=4); P('spring',-10,15.6,a=40); P('spring',14.6,-8.4,a=34) if 0 else None; P('lift',12,3,y=.2,b=9,d=5)
    for x,z,d,t in((-18,16.5,1,9),(-12,12,1,9),(12,12,1,9),(-18,3,1,-2),(18,3,1,-2),(-32.8,0,1,12),(35,16,1,9),(27.4,16,1,9)): P('blue',x,z,dy=d,top=t)
    w.ring(0,27,3,8); w.ring(0,-28,6,10); w.fish((-10,8.6),(-6,8.6),(6,8.6),(10,8.6),(-16,-3),(-8,-8),(8,-8),(16,-3),(-23,5),(-30,10),(-30.4,12),(-28,9),(23,5),(29,2),(32,2),(35,2),(33,-5.4),(35,-5.),(30,8),(0,-13),(0,3)); [P('fish',x,3,y=-3.6,dy=0) for x in(-14,-10,-6,6,10,14)]; [P('fish',-18,z,y=7.1) for z in(10,12.5,15)]; [P('fish',-18,z,y=10.1) for z in(-4,-6)]
    for x,z in((30.4,10),(32.1,10),(33.8,10),(30,-2),(32,-2),(34,-2)): P('spikes',x,z,top=3)
    for t,x,z,c in(('spider',0,16,4),('bat',-10,2,0),('bat',10,-2,0),('robo',10,-7,0),('mouse',-15,10,0),('mouse',14,15,0),('spider',-30,8,4),('mouse',31,5.4,0),('robo',-6,14,0)): P(t,x,z,y=8 if t=='spider' and z>10 else 9 if t=='spider' else 4 if t=='bat' else None,c=c)
    for m,x,z,s,r,h in((0,-7.4,30,1.1,90,0),(5,6.6,30.4,1.2,0,0),(5,6.8,28.6,1.,0,0),(4,18.6,16,1.2,0,0),(5,-11,-36,1.2,0,0),(5,11,-36,1.2,0,0),(0,30.2,-7.3,1.,0,0)): w.prop(m,x,z,yaw=r,size=s,top=3)
    P('box',-4.4,24.4,dy=2.4,a=4); P('box',4.4,24.4,dy=2.4,b=2); P('sign',4,32,a=9); P('milk',35,-6.4,top=4); P('crate',-32.6,12.6,b=3) ; return w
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
    P=w.put; P('door',0,12.7,a=0,yaw=180); doorleaf(w,0,0,13,-1); P('bed',4.6,8.4,y=0); basket(w,4.6,8.4); P('milk',7.2,8.4); [P('trophy',11.4,-4+i*1.42,y=1.35 if i%2 else 3.15,a=i+1) for i in range(7)]; w.ring(0,0,2.,6); w.fish((-9.6,-4),(-8.6,1),(9,-4.4),(-3.6,-7.2),(3.2,-3.6)); return w
# ------------------------------------------------------------------ 7
def disc(w,x,z,r,q,n,out='top4',mid='cobble'):
    """a round floor with a round middle of another stone, level; the paws feel a few broad strips, not a fan"""
    p=lambda i,k:(x+sin(i*2*pi/n)*k,0,z+cos(i*2*pi/n)*k)
    for i in range(n): w.quad([p(i,q),p(i,r),p(i+1,r),p(i+1,q)],out,solid=False)
    for i in range(0,n//2-1): j=n-1-i; w.quad([p(j+1,q),p(i,q),p(i+1,q),p(j,q)] if i else [p(0,q),p(1,q),p(n-1,q)],mid,solid=False); w.quad([p(j+1,r),p(i,r),p(i+1,r),p(j,r)] if i else [p(0,r),p(1,r),p(n-1,r)],out,vis=False)
    w.quad([p(n//2+1,q),p(n//2-1,q),p(n//2,q)],mid,solid=False); w.quad([p(n//2+1,r),p(n//2-1,r),p(n//2,r)],out,vis=False)
def throne():
    """the hall of the Rat King's castle: a polished floor in a moat of green goo, stained glass, banners, torches, and his throne of gold"""
    w=World('THE RAT KING',4,['cave','stone'],water=-3.2,amb=('b8a8c8','ffe8cc')); X,Z0,Z1,H=24,-24,38,15; w.lim=(-23.5,-23.5,23.5,37.5); w.start=(0,0,31); w.low=-13; w.glow=[(sin(a)*8.6,3.4,cos(a)*8.6,9,(.60,.34,.10)) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)]+[(x,4.5,z,10,(.55,.32,.10)) for x in(-21.6,21.6) for z in(-16.25,-.75,14.75,30.25)]
    w.quad([(-X,-6,Z1),(X,-6,Z1),(X,-6,Z0),(-X,-6,Z0)],'castle',cut=17); w.drum(0,0,14,-6,0,16,'check','castle','lip0',uvw=1408,cap=False); disc(w,0,0,14,5,16,'check','gold')
    for a in(pi/4,3*pi/4,5*pi/4,7*pi/4):
        x,z=sin(a)*10,cos(a)*10; w.drum(x,z,1.45,0,.7,8,'castle','castle'); w.drum(x,z,1.1,.7,6,8,'castle','castle',cap=False); w.drum(x,z,1.35,5.4,6,8,'gold','gold',bot=True); w.drum(x,z,1.7,6,6.9,8,'castle','castle',bot=True); w.cyl.append((x,z,1.15,0,6,0))
    # the way in: a pier with a carpet, and a bridge
    w.box(-5,-6,24,5,0,Z1,'check','castle','lip0',skip='ft'); [w.quad([(a,0,Z1),(b,0,Z1),(b,0,24),(a,0,24)],m) for a,b,m in((-5,-2,'check'),(-2,2,'clothr'),(2,5,'check'))]; w.box(-2.2,-.5,13.1,2.2,.07,24.5,'floor','wood',bot=True); [w.box(x-.3,-.6,z-.3,x+.3,1.5,z+.3,'gold','castle') for x in(-4.4,4.4) for z in(24.6,30,35.4)]
    # the dais with the throne, against the far wall
    w.box(-7,-6,-24,7,.5,-15.4,'check','castle','lip0'); w.box(-4.5,.5,-24,4.5,1.1,-17,'clothr','gold'); w.box(-1.9,1.1,-22.6,1.9,2.4,-19.6,'clothr','gold'); w.box(-1.9,2.4,-22.8,1.9,7.4,-22.,'clothr','clothr'); [w.box(s*2.2-.35,1.1,-22.9,s*2.2+.35,8.,-21.9,'gold','gold') for s in(-1,1)]; [w.box(s*2.2-.35,1.1,-21.9,s*2.2+.35,3.6,-19.5,'gold','gold') for s in(-1,1)]; w.box(-1.85,7.4,-22.85,1.85,8.,-21.95,'gold','gold',bot=True); w.drum(0,-22.4,.7,8.,9.2,6,'gold','gold',r1=.1); w.box(-14,-.6,-19,-7,.0,-16.4,'floor','wood',bot=True) if 0 else None
    w.block(-7,.45,-24,7,14.9,-15.75); ROPE=np.array([.92,.16,.20])                      # nobody but the king goes up there: a rope between posts of gold
    for x in(-6.6,-2.6,2.6,6.6): w.drum(x,-15.85,.24,.5,.66,6,'gold','gold'); w.drum(x,-15.85,.10,.66,1.75,6,'gold','gold',cap=False); w.drum(x,-15.85,.20,1.75,2.05,6,'gold','gold',r1=.05,bot=True)
    for a,b in((-6.6,-2.6),(-2.6,2.6),(2.6,6.6)):
        for i in range(6): u,v=i/6,(i+1)/6; Y=lambda t:1.62-1.9*t*(1-t); [w.quad([(a+(b-a)*u,Y(u)-.1,-15.85),(a+(b-a)*v,Y(v)-.1,-15.85),(a+(b-a)*v,Y(v)+.1,-15.85),(a+(b-a)*u,Y(u)+.1,-15.85)][::o],'clothr',solid=False,col=ROPE*(.9 if o>0 else .7)+.2) for o in(1,-1)]
    # walls: glass, banners and torches by turns, half pillars between, a row of teeth above
    w.quad([(-X,H,Z0),(X,H,Z0),(X,H,Z1),(-X,H,Z1)],'wood',32,cut=16,k=.42)
    for a,b in(((-X,Z0),(X,Z0)),((X,Z0),(X,Z1)),((X,Z1),(-X,Z1)),((-X,Z1),(-X,Z0))):
        a=np.array(a,float); b=np.array(b,float); L=np.hypot(*(b-a)); e=(b-a)/L; n=np.array([-e[1],e[0]]); w.wall(a,b,-6,H,'castle',NOGRAB,vis=False); m=6 if L<50 else 8; p=lambda s:tuple(a+e*s); W_=L/m
        w.wall(a,b,-6,2.4,'castle',solid=False,ks=(.5,.95)); w.wall(a,b,10.8,H,'castle',solid=False,ks=(.95,.62))
        for i in range(m):
            s=W_*i; g=(i%2==0) if m==8 else (i%2==0 if i<3 else i%2==1)
            if g: k=(W_-6.4)/2; w.wall(p(s),p(s+k),2.4,10.8,'castle',solid=False); w.wall(p(s+W_-k),p(s+W_),2.4,10.8,'castle',solid=False); w.quad([(*p(s+k),)[:1]+(2.4,)+p(s+k)[1:],(p(s+W_-k)[0],2.4,p(s+W_-k)[1]),(p(s+W_-k)[0],10.8,p(s+W_-k)[1]),(p(s+k)[0],10.8,p(s+k)[1])],'stain',solid=False,uv=[(0,64),(64,64),(64,0),(0,0)],cut=99,col=None if getattr(w,'real',0) else np.array([1.,.97,.95]))
            else:
                w.wall(p(s),p(s+W_),2.4,10.8,'castle',solid=False); c=a+e*(s+W_/2)+n*.12; q=lambda d:tuple(c+e*d)
                w.quad([(q(-1.7)[0],4.6,q(-1.7)[1]),(q(1.7)[0],4.6,q(1.7)[1]),(q(1.7)[0],10.6,q(1.7)[1]),(q(-1.7)[0],10.6,q(-1.7)[1])],'banner',solid=False,uv=[(0,64),(64,64),(64,0),(0,0)],cut=99,col=np.array([1.,.96,.96]))
            if i: c=a+e*s; h=np.abs(e)*.6+np.abs(n)*.5; c=c+n*.4; w.box(c[0]-h[0],-6,c[1]-h[1],c[0]+h[0],H-1,c[1]+h[1],'castle','castle',sfl=NOGRAB); 
    for z_ in(-16.25,-.75,14.75,30.25): torch(w,X-.92,4.2,z_,-1,0); torch(w,-X+.92,4.2,z_,1,0)                   # on the half pillars between the windows
    P=w.put; P('king',0,-3); w.golden('THE CROWN OF THE HOUSE',0,0,kind='boss'); P('box',-3.2,33,dy=2.4,b=2); P('sign',3.4,29,a=10); w.ring(0,28,1.8,5); [P('milk',x,z) for x,z in((-12,0),(12,0))]; return w
ALL=[yard,garden,bighouse,harbor,rooftops,snowhill,cellar,throne,home]
NEED=[0,0,1,3,6,10,14,22]
SIGNS=["B JUMPS. THREE JUMPS WHILE RUNNING: HIGHER AND HIGHER!|JUMP INTO A CARDBOARD BOX TO GO ON A TRIP. THE DOOR OF THE HOUSE IS OPEN.","THIS BOX SMELLS OF GRASS.|A SWIPES. RUN AND PRESS A: DIVE! THEN B: BACK UP!","THE HOUSE LOOKS HUGE FROM IN THERE.|R IN THE AIR: LAND WITH A BANG!","HOLD R AND PRESS B: BACKFLIP.|RUN, THEN R AND B: LONG JUMP!","THE FAT MOUSE SITS ON TOP OF THE HILL.|SWIPE HIM (A) OR JUMP ON HIS HEAD: THREE TIMES!","CATS CAN CLIMB CURTAINS.|NOBODY IS LOOKING.","IN WATER: A DIVES, B SWIMS UP AND JUMPS OUT.|THE CRAB WAITS ON THE SANDBANK.","JUMP AT A WALL AND PRESS B: WALL JUMP!|DO NOT LOOK DOWN.","THE BELL ON TOP STARTS THE CLOCK.|THEN DOWN THE SLIDE!","DARK, DAMP, FULL OF SPIDERS.|LOVELY.","HE RUNS LIKE A BULL. LET HIM HIT A PILLAR,|THEN JUMP ON HIS HEAD!","SOMETHING SHINES DOWN THERE.|A DIVES, B SWIMS UP AND JUMPS OUT."]
if __name__=='__main__':
    for f in ALL: w=f(); b=w.pack({k:1 for k in set(o[0] for o in w.obj)}); print(w.name,len(b)//1024,'KB pieces/solids',w.count,'things',len(w.obj),'fish',sum(o[0]=='fish' for o in w.obj)+2*sum(o[0]=='blue' for o in w.obj)+sum(o[5] for o in w.obj if o[0]in('box','crate') and not o[6]),'gold',len(w.gold),'mats',len(w.mats))
