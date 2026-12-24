"""Builds the courses of Shaggy Cat 3D: solid shapes with soft baked light, what the paws feel, and the little map. Lengths in blocks."""
import numpy as np,struct
pi_=np.pi
from soft import C
SUN=np.array([.42,.80,.43]); SUN=SUN/np.linalg.norm(SUN)
SLIDE,HURT,CLIMB,NOGRAB,DEEP=1,2,4,8,16
def nrm(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
class World:
    crumb=1e-4                                                                 # pieces of ground smaller than this are left out; larger ones would show as pinholes
    def __init__(s,name,theme,mats,water=None,low=-12,amb=('ccc6cc','fff2d4'),inside=False):
        s.name,s.theme,s.mats,s.water,s.low,s.inside=name,theme,list(mats),water,low,inside; s.R=[]; s.S=[]; s.cyl=[]; s.props=[]; s.obj=[]; s.gold=[]; s.dark=[]; s.start=(0,0,0); s.amb=C(amb[0])/255; s.sun=C(amb[1])/255; s.glow=[]
    def mat(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    # ---- light
    def light(s,p,n,k=1.):
        d=max(0,float(np.dot(n,SUN))); sky=.5+.5*n[1]; c=(s.amb*(.62+.30*sky)+s.sun*d*.46)*k
        for x,y,z,r,q in s.glow: e=np.linalg.norm(np.array([x,y,z])-p); c=c+np.array(q)*max(0,1-e/r)**1.5
        return np.clip(c,0,1)
    # ---- a flat piece: points run against the clock, seen from outside
    def quad(s,P,mat,fl=0,uv=None,vis=True,solid=True,k=1.,ks=None,ns=None,cut=9.,col=None,off=(0,0)):
        P=[np.asarray(p,float) for p in P]; n=nrm(np.cross(P[1]-P[0],P[-1]-P[0])) if len(P)>2 else 0
        if np.linalg.norm(np.cross(P[1]-P[0],P[-1]-P[0]))<1e-9: n=nrm(np.cross(P[2]-P[1],P[0]-P[1]))
        if solid:
            flat=len(P)==3 or abs(np.dot(P[2]-P[0],n))<.004
            for T in ([P] if flat else [[P[0],P[1],P[2]],[P[0],P[2],P[3]]]):
                m=nrm(np.cross(T[1]-T[0],T[2]-T[0]))
                if np.linalg.norm(np.cross(T[1]-T[0],T[2]-T[0]))>1e-6: s.S.append((T,m,fl,mat))
        if not vis: return
        if uv is None: uv=[s.uv(p,n,off) for p in P]
        ks=ks or [k]*len(P); ns=ns or [n]*len(P); c=[col*0+np.clip(col,0,1) if col is not None else s.light(p,m,q) for p,m,q in zip(P,ns,ks)]
        if len(P)==4:                                           # large pieces in several parts
            a=max(np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[2]-P[3])); b=max(np.linalg.norm(P[3]-P[0]),np.linalg.norm(P[2]-P[1])); i_,j_=int(np.ceil(a/cut-1e-6)),int(np.ceil(b/cut-1e-6)); i_,j_=max(1,i_),max(1,j_)
            bl=lambda q,u,v:(q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v; U=[np.asarray(q,float) for q in uv]
            for i in range(i_):
                for j in range(j_):
                    w=[(i/i_,j/j_),((i+1)/i_,j/j_),((i+1)/i_,(j+1)/j_),(i/i_,(j+1)/j_)]; s.R.append((s.mat(mat),[bl(P,*q) for q in w],[bl(U,*q) for q in w],[bl(c,*q) for q in w] if (i_==1 and j_==1) or not s.glow or col is not None else [s.light(bl(P,*q),n,k) for q in w]))
        else: s.R.append((s.mat(mat),P,[np.asarray(q,float) for q in uv],c))
    def uv(s,p,n,off=(0,0)):
        a=np.abs(n)
        if a[1]>.55: return np.array([p[0]*16,p[2]*16])+off
        if a[0]>a[2]: return np.array([-np.sign(n[0])*p[2]*16,-p[1]*16])+off
        return np.array([np.sign(n[2])*p[0]*16,-p[1]*16])+off
    # ---- shapes
    def box(s,x0,y0,z0,x1,y1,z1,top,side,lip=None,skip='',fl=0,sfl=0,bot=False,k=1.,under=None,ltop=1.):
        """lip: a band along the upper edge"""
        V=lambda a,b,c:(a,b,c)
        if 't' not in skip: s.quad([V(x0,y1,z1),V(x1,y1,z1),V(x1,y1,z0),V(x0,y1,z0)],top,fl,k=k)
        for f,(a,b) in dict(f=((x0,z1),(x1,z1)),r=((x1,z1),(x1,z0)),b=((x1,z0),(x0,z0)),l=((x0,z0),(x0,z1))).items():
            if f in skip: continue
            yl=y1-ltop if lip and y1-y0>ltop+.05 else y0 if lip else y1; dk=.80 if y1-y0>1.5 else .90
            s.wall(a,b,y0,y1,side,sfl,vis=False)
            if yl>y0: s.wall(a,b,y0,yl,side,sfl,solid=False,ks=(k*dk,k))
            if lip: 
                L=np.hypot(b[0]-a[0],b[1]-a[1])*16; h=min(ltop,y1-y0)*16; o=(a[0]+a[1])*16; s.quad([(a[0],y1-h/16,a[1]),(b[0],y1-h/16,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],lip,0,uv=[(o,h),(o+L,h),(o+L,0),(o,0)],solid=False,k=k)
        if bot or y0>s.low+20: s.quad([V(x0,y0,z0),V(x1,y0,z0),V(x1,y0,z1),V(x0,y0,z1)],under or side,k=k*.72)
    def wall(s,a,b,y0,y1,mat,fl=0,vis=True,solid=True,ks=(1,1),uv=None):
        s.quad([(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],mat,fl,vis=vis,solid=solid,ks=[ks[0],ks[0],ks[1],ks[1]],uv=uv)
    def spiral(s,cx,cz,r0,r1,a0,a1,y0,y1,top,side,base,n=9):
        """a way up that hugs a round hill, from angle a0 to a1 (degrees, 0: towards +z), with a level landing at the top"""
        a0,a1=np.radians(a0),np.radians(a1); A=[a0+(a1-a0)*i/n for i in range(n+1)]; Y=[y0+(y1-y0)*min(1,i/(n-1)) for i in range(n+1)]; p=lambda a,r,y:(cx+np.sin(a)*r,y,cz+np.cos(a)*r); up=a1>a0; f=lambda P,*q,**k:s.quad(P if up else P[::-1],*q,**k)
        for i in range(n):
            a,b=A[i],A[i+1]; u,v=Y[i]+.04,Y[i+1]+.04; w=(r1-r0)*16; l=abs(b-a)*(r0+r1)*8; o=l*i; uv=[(0,o),(w,o),(w,o+l),(0,o+l)]; uv=uv if up else uv[::-1]
            f([p(a,r0,u),p(a,r1,u),p(b,r1,v),p(b,r0,v)],top,uv=uv); f([p(a,r1,base),p(b,r1,base),p(b,r1,v),p(a,r1,u)] if u>base+.1 else [p(a,r1,base),p(b,r1,base),p(b,r1,v)],side,uv=([(o,0),(o+l,0),(o+l,-(v-base)*16),(o,-(u-base)*16)] if u>base+.1 else [(o,0),(o+l,0),(o+l,-(v-base)*16)])[::1 if up else -1])
        f([p(a1,r0,base),p(a1,r0,Y[-1]+.04),p(a1,r1,Y[-1]+.04),p(a1,r1,base)],side)
    def steps(s,cx,cz,r0,r1,a0,da,n,y0,rise,thick,top,side,base=None):
        """wedges round a tower, each one higher"""
        p=lambda a,r,y:(cx+np.sin(a)*r,y,cz+np.cos(a)*r); k=1 if da>0 else -1
        for i in range(n):
            a,b=a0+i*da,a0+(i+1)*da; y=y0+(i+1)*rise; lo=y-thick if base is None else base; f=lambda P,*q,**w:s.quad(P[::k],*q,**w); f([p(a,r0,y),p(a,r1,y),p(b,r1,y),p(b,r0,y)],top); f([p(a,r1,lo),p(b,r1,lo),p(b,r1,y),p(a,r1,y)],side); f([p(a,r0,lo),p(a,r1,lo),p(a,r1,y),p(a,r0,y)],side); f([p(b,r1,lo),p(b,r0,lo),p(b,r0,y),p(b,r1,y)],side)
            if base is None: f([p(b,r0,lo),p(b,r1,lo),p(a,r1,lo),p(a,r0,lo)],side,k=.7)
    def ramp(s,x0,z0,x1,z1,ya,yb,axis,top,side,base=None,fl=0,lip=None,land=0):
        """a slope from ya to yb along x or z; base: how far down its sides go"""
        if land: s.quad([(x0,ya+.04,z0+land),(x1,ya+.04,z0+land),(x1,ya+.04,z0-.4),(x0,ya+.04,z0-.4)],top,fl); [s.quad(q,side) for q in([(x1,(ya if base is None else base),z0+land),(x1,(ya if base is None else base),z0),(x1,ya+.04,z0),(x1,ya+.04,z0+land)],[(x0,(ya if base is None else base),z0),(x0,(ya if base is None else base),z0+land),(x0,ya+.04,z0+land),(x0,ya+.04,z0)])]; z0+=land; ya+=.04      # a level piece that covers the round edge up there
        if base is not None and axis=='z' and 0<yb-base<.6: k=(yb-ya)/(z1-z0); z1+=1.6; yb+=1.6*k; base=min(base,yb)      # runs on into the ground, so no edge of it sticks out where the ground is uneven
        base=min(ya,yb) if base is None else base; h=(lambda x,z:ya+(yb-ya)*((x-x0)/(x1-x0) if axis=='x' else (z-z0)/(z1-z0))); c=[(x0,z1),(x1,z1),(x1,z0),(x0,z0)]; s.quad([(x,h(x,z),z) for x,z in c],top,fl)
        for a,b in zip(c,c[1:]+c[:1]):
            p=[(a[0],base,a[1]),(b[0],base,b[1]),(b[0],h(*b),b[1]),(a[0],h(*a),a[1])]
            if h(*a)-base<.01 and h(*b)-base<.01: continue
            if h(*b)-base<.01: p=[p[0],p[1],p[3]]
            elif h(*a)-base<.01: p=[p[0],p[1],p[2]]
            s.quad(p,side)
    def drum(s,cx,cz,r,y0,y1,n,top,side,lip=None,r1=None,fl=0,sfl=0,cap=True,a0=0.,k=1.,bot=False,uvw=None):
        """a round tower with n sides; r1: radius above"""
        r1=r if r1 is None else r1; A=[a0+i*2*np.pi/n for i in range(n+1)]; e=2*np.pi*r/n*16; e=(uvw or max(16,round(2*np.pi*r*16/64)*64))/n
        for i in range(n):
            a,b=A[i],A[i+1]; p=lambda t,q,y:(cx+np.sin(t)*q,y,cz+np.cos(t)*q); ns=[nrm((np.sin(t),(r-r1)/max(.1,y1-y0),np.cos(t))) for t in(a,b,b,a)]; yl=y1-1 if lip and y1-y0>1.05 else y1; rl=r1+(r-r1)*(y1-yl)/max(.01,y1-y0)
            s.quad([p(a,r,y0),p(b,r,y0),p(b,rl,yl),p(a,rl,yl)],side,sfl,uv=[(i*e,(yl-y0)*16),(i*e+e,(yl-y0)*16),(i*e+e,0),(i*e,0)],ks=[k*.82,k*.82,k,k],ns=ns)
            if lip: s.quad([p(a,rl,yl),p(b,rl,yl),p(b,r1,y1),p(a,r1,y1)],lip,sfl,uv=[(i*e,16),(i*e+e,16),(i*e+e,0),(i*e,0)],ns=ns,k=k)
            if cap: s.quad([(cx,y1,cz),p(a,r1,y1),p(b,r1,y1)],top,fl,k=k)
            if bot: s.quad([(cx,y0,cz),p(b,r,y0),p(a,r,y0)],side,k=k*.7)
    def gable(s,x0,z0,x1,z1,y,h,roof,wallm,axis='x',over=.5,fl=0,trim=None,attic=None):
        """a pitched roof over a house, ridge along axis: a slab as thick as a plank, with an underside and boards along its edges. The walls end inside it, so nothing shows through and no gap is left"""
        if axis=='x': a0,a1,b0,b1=x0,x1,z0,z1; p=lambda a,y_,b:(a,y_,b)
        else: a0,a1,b0,b1=z0,z1,x0,x1; p=lambda a,y_,b:(b,y_,a)
        bm=(b0+b1)/2; q=over*h/((b1-b0)/2); up,dn=0.,.30; f=lambda P,*o,**k:s.quad(P if axis=='x' else P[::-1],*o,**k)
        for b,sg in((b1,1),(b0,-1)):
            e=b+sg*over; l,r=(a0-over,a1+over)[::sg]
            f([p(l,y-q+up,e),p(r,y-q+up,e),p(r,y+h+up,bm),p(l,y+h+up,bm)],roof,fl); f([p(r,y-q-dn,e),p(l,y-q-dn,e),p(l,y+h-dn,bm),p(r,y+h-dn,bm)],wallm,solid=False,k=.62)
            f([p(l,y-q-dn,e),p(r,y-q-dn,e),p(r,y-q+up,e),p(l,y-q+up,e)],trim or wallm,solid=False,k=1.05)
            for a,o in((l,1),(r,-1)): f([p(a,y+h-dn,bm),p(a,y-q-dn,e),p(a,y-q+up,e),p(a,y+h+up,bm)][::o],trim or wallm,solid=False,k=1.)
        if attic:                                                        # a little window under the ridge
            w=min(.95,h*.3); c=y+h*.36; U=[(12,57),(52,57),(52,8),(12,8)]
            for a,o in((a1+.05,1),(a0-.05,-1)): P=[p(a,c-w,bm+w*o),p(a,c-w,bm-w*o),p(a,c+w*1.2,bm-w*o),p(a,c+w*1.2,bm+w*o)]; f(P,attic,solid=False,uv=U if axis=='x' else U[::-1],col=np.ones(3)*.97)
        y-=.12; f([p(a1,y,b1),p(a1,y,b0),p(a1,y+h,bm)],wallm); f([p(a0,y,b0),p(a0,y,b1),p(a0,y+h,bm)],wallm)
    def terrain(s,f,x0,z0,x1,z1,st,mat,steep='fill1',fl=None,cut=.62):
        """a landscape: f(x,z) -> height (nan: hole); mat: name or f(x,z,y)"""
        nx,nz=int(round((x1-x0)/st)),int(round((z1-z0)/st)); X=x0+np.arange(nx+1)*st; Z=z0+np.arange(nz+1)*st; H=np.array([[f(x,z) for x in X] for z in Z],float); e=.6; s.fh=f
        def N(x,z,y): a=f(x+e,z)-f(x-e,z); b=f(x,z+e)-f(x,z-e); return nrm((-(0 if np.isnan(a) else a)/(2*e),1,-(0 if np.isnan(b) else b)/(2*e)))
        NN=[[N(x,z,0) for x in X] for z in Z]
        for j in range(nz):
            for i in range(nx):
                h=[H[j+1,i],H[j+1,i+1],H[j,i+1],H[j,i]]
                if np.isnan(h).any(): continue
                P=[(X[i],h[0],Z[j+1]),(X[i+1],h[1],Z[j+1]),(X[i+1],h[2],Z[j]),(X[i],h[3],Z[j])]; ns=[NN[j+1][i],NN[j+1][i+1],NN[j][i+1],NN[j][i]]; cx,cz=X[i]+st/2,Z[j]+st/2; n=nrm(np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]))); m=mat if isinstance(mat,str) else mat(cx,cz,np.mean(h))
                if n[1]<cut and steep: m=steep
                q=fl(cx,cz) if fl else 0; d=abs(np.dot(np.subtract(P[2],P[0]),n))
                uv=None
                if n[1]<cut and steep: uv=[s.uv(p,np.array([n[0],0,n[2]])) for p in P]
                if d<.05: s.quad(P,m,q,ns=ns,uv=uv)
                else: 
                    if abs(h[0]-h[2])<=abs(h[1]-h[3]): T=((0,1,2),(0,2,3))
                    else: T=((0,1,3),(1,2,3))
                    for t in T: s.quad([P[a] for a in t],m,q,ns=[ns[a] for a in t],uv=uv and [uv[a] for a in t])
    # ---- things
    def floor(s,x,z,top=1e9):
        """height of the ground under a point"""
        b=None
        for T,n,fl,m in s.S:
            if n[1]<.05: continue
            ok=True
            for i in range(len(T)):
                p,q=T[i],T[(i+1)%len(T)]
                if (q[0]-p[0])*(z-p[2])-(q[2]-p[2])*(x-p[0])>1e-6: ok=False; break
            if ok:
                y=T[0][1]-(n[0]*(x-T[0][0])+n[2]*(z-T[0][2]))/n[1]
                if y<=top and (b is None or y>b): b=y
        return b
    def at(s,x,z,y=None,dy=0,top=1e9):
        if y is None: y=s.floor(x,z,top); assert y is not None,(s.name,'nothing below',x,z)
        return y+dy
    def put(s,t,x,z,y=None,a=0,b=0,c=0,d=0,yaw=0,dy=0,top=1e9): s.obj.append((t,x,s.at(x,z,y,dy,top),z,yaw,a,b,c,d))
    def prop(s,m,x,z,y=None,yaw=0,size=1.,r=0,h=0,climb=False,top=1e9,big=0):
        """m: number in the course's scenery set; r, h: a solid trunk"""
        y=s.at(x,z,y,0,top); s.props.append((m,x,y,z,yaw,size,big))
        if r: s.cyl.append((x,z,r,y,y+h,1 if climb else 0))
        else: s.hard(m,x,z,y,yaw,size)
        q=s.HARD.get(s.theme,{}).get(m)                                        # only round things (trees, plants, posts) have a shadow: none under boxes, furniture and fences
        if not (isinstance(q,tuple) and q[0]>0): s.shade(x,z,y+.03,-1.25*q[0]*size if isinstance(q,tuple) and q[0]<0 else max(r*1.6,.9*size))      # round things: just a rim of shadow, or they seem to float
    HARD={0:{0:(1.9,1.0,.85),1:(1.35,4.2,.45),2:.3,3:(1.7,1.65,.95),4:.45,5:(1.2,2.4,.55),6:(1.0,3.5,.75),7:(.65,4.,.4),8:(1.05,2.45,.5)},1:{2:.2,3:(1.05,1.1,.14),4:(2.,4.5,1.5,40),5:(-.5,1.05),6:(1.1,.45,.4),7:.2,8:(1.15,.84,.42)},2:{0:(.55,2.,.5),1:(-1.2,3.4),2:.15,3:(.7,1.1,.45),5:.45,6:0,7:(-.5,1.3),8:(1.1,.8,.7)},
          3:{0:1.1,1:(1.5,.8,.5),2:(-.45,1.05),4:.12,5:(-.34,.9),6:(.9,1.,.2),7:(1.1,.9,.55),8:.24},4:{0:(1.5,2.2,.5),2:(.5,5.,.5),4:(1.0,1.0,.35),5:(-.45,1.05),6:(.9,1.3,.55),7:(-.8,1.3),8:(1.2,3.,.5)},5:{1:(-.6,2.3),2:(2.,4.5,1.5,40),3:(-1.4,1.4),4:(-.75,.9),5:.2,6:(1.2,.62,.5),7:(1.,1.,.55),8:(-.7,1.2)}}
    def hard(s,m,x,z,y,yaw,k):
        """makes a piece of scenery solid without drawing anything: a number: a thin post; (-r,h): round; (w,h,d): a box. what is not in the list (bushes) can be walked through"""
        q=s.HARD.get(s.theme,{}).get(m)
        if not q: return
        if s.theme==5 and m==3: s.prism([(x+(a*np.cos(np.radians(yaw))+b*np.sin(np.radians(yaw)))*k,z+(-a*np.sin(np.radians(yaw))+b*np.cos(np.radians(yaw)))*k) for a,b in((-.62,.9),(.62,.9),(.62,1.62),(-.62,1.62))],y-.6,y+.95*k)      # the igloo's doorway sticks out: nobody walks through that
        if not isinstance(q,tuple): s.cyl.append((x,z,q*k,y-.5,y+2.*k,0)); return
        if q[0]<0: r,h=-q[0]*k,q[1]*k; P=[(x+np.sin(i*pi_/4)*r,z+np.cos(i*pi_/4)*r) for i in range(8)]
        else: w,h,d=q[0]*k,q[1]*k,q[2]*k; a=np.radians(yaw); c,n=np.cos(a),np.sin(a); P=[(x+u*c+v*n,z-u*n+v*c) for u,v in((-w,d),(w,d),(w,-d),(-w,-d))]
        for i in range(len(P)): s.quad([(P[i][0],y-.6,P[i][1]),(P[(i+1)%len(P)][0],y-.6,P[(i+1)%len(P)][1]),(P[(i+1)%len(P)][0],y+h,P[(i+1)%len(P)][1]),(P[i][0],y+h,P[i][1])],s.mats[0],q[3] if len(q)>3 else 32,vis=False)
        for j in range(1,len(P)-1,2) if len(P)==4 else (1,3,5): s.quad([(P[i][0],y+h,P[i][1]) for i in((0,j,j+1,j+2) if len(P)>4 else (0,1,2,3))],s.mats[0],32,vis=False)
    def block(s,x0,y0,z0,x1,y1,z1):
        """solid, not drawn, nothing to hold on to: for a model that stands there"""
        for a,b in(((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))): s.wall(a,b,y0,y1,s.mats[0],40,vis=False)
        s.quad([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],s.mats[0],40,vis=False)
    def prism(s,P,y0,y1):
        """solid, not drawn: a many-sided block, corners in the order of a walk round it seen from above"""
        c=np.mean(P,0); P=sorted(P,key=lambda p:np.arctan2(p[0]-c[0],p[1]-c[1]))
        for a,b in zip(P,P[1:]+P[:1]): s.wall(a,b,y0,y1,s.mats[0],40,vis=False)
        for i in range(1,len(P)-1): s.quad([(q[0],y1,q[1]) for q in(P[0],P[i],P[i+1])],s.mats[0],40,vis=False)
    def shade(s,x,z,y,r): s.dark.append((x,y,z,r,r,0,1))
    def drape(s,x,y,z,rx,rz,yaw):
        """the ground inside a turned rectangle, cut to its edges"""
        o=[]; a_=np.radians(yaw); U_=np.array([np.cos(a_),0,-np.sin(a_)]); V_=np.array([np.sin(a_),0,np.cos(a_)]); O_=np.array([x,0,z]); r=max(rx,rz)
        for T,n,fl,m in s.S:
            if n[1]<.34 or fl&32: continue
            P=[np.asarray(p,float) for p in T]
            for j in range(10):                                                   # ten corners: the kind of shadow the DS keeps off things that stand in it takes no picture, so the shape itself is round
                k=U_*np.cos(j*np.pi/5)+V_*np.sin(j*np.pi/5); g=1; c=rx*.93*np.cos(np.pi/10)
                Q=[]
                for i,p in enumerate(P):
                    q=P[(i+1)%len(P)]; a=(c-(p-O_)@k)*g; b=(c-(q-O_)@k)*g
                    if a>=0: Q.append(p)
                    if (a<0)!=(b<0): Q.append(p+(q-p)*a/(a-b))
                P=Q
                if len(P)<3: break
            if len(P)<3 or max(p[1] for p in P)<y-r*.8-.2 or min(p[1] for p in P)>y+r*.8: continue
            P=[p+np.array([0,.02,0]) for p in P]; o+=[[P[0],P[i],P[i+1],P[i+2]] for i in range(1,len(P)-2,2)]+([[P[0],P[-2],P[-1]]] if len(P)%2 else [])
        return [[p for p in q] for q in o if np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))+(np.linalg.norm(np.cross(q[2]-q[0],q[3]-q[0])) if len(q)>3 else 0)>2e-3]
    def clean(s):
        """no two surfaces in the same place, no gaps between neighbours, no dots from the other rim of a picture"""
        L=[]
        for m,P,U,c in s.R:
            P=np.array(P,float); n=sum(np.cross(P[k]-P[0],P[k+1]-P[0]) for k in range(1,len(P)-1)); l=np.linalg.norm(n)
            if l>1e-7: L.append([m,np.hstack([P,np.array(U,float),np.array(c,float)]),n/l])
        N=np.array([a[2] for a in L]); lo=np.array([a[1][:,:3].min(0) for a in L]); hi=np.array([a[1][:,:3].max(0) for a in L]); mid=(lo+hi)/2; out=[]
        def cut(R,nn,c):
            a,b=[],[]
            for i,p in enumerate(R):
                q=R[(i+1)%len(R)]; u=p[:3]@nn-c; v=q[:3]@nn-c
                (a if u>=0 else b).append(p)
                if (u<0)!=(v<0): x=p+(q-p)*u/(u-v); a.append(x); b.append(x)
            return a,b
        area=lambda R:0 if len(R)<3 else np.linalg.norm(sum(np.cross(R[k][:3]-R[0][:3],R[k+1][:3]-R[0][:3]) for k in range(1,len(R)-1)))/2
        for i,(m,Q,n) in enumerate(L):
            o=Q[:,:3].mean(0)@n; near=np.where((N@n>.9985)&(lo<hi[i]+.1).all(1)&(hi>lo[i]-.1).all(1))[0]; parts=[[q for q in Q]]
            for j in near:
                if j==i or m==L[j][0] and np.allclose(mid[i],mid[j]) and j<i: continue
                T=L[j][1][:,:3]; gap=T.mean(0)@n-o
                if not(-.004<gap<.10) or (abs(gap)<=.004 and j<i): continue                      # the other one lies on top of this one
                new=[]
                for R in parts:
                    keep=[]; rest=R
                    for k in range(len(T)):
                        e=T[(k+1)%len(T)]-T[k]; nn=np.cross(n,e); l=np.linalg.norm(nn)
                        if l<1e-6: continue
                        nn/=l; rest,b=cut(rest,nn,T[k]@nn+.10)
                        if area(b)>1e-3: keep.append(b)
                        if len(rest)<3: break
                    new+=keep if len(rest)>=3 and area(rest)>.06 else [R]
                parts=new
            for R in parts:
                if len(parts)==1 and len(R)<=4: out.append((m,np.array(R),n)); continue
                k=1
                while k<len(R)-1: t=[R[0]]+R[k:k+3]; out.append((m,np.array(t),n)); k+=2
        s.R=[]; N=np.array([a[2] for a in out]); lo=np.array([a[1][:,:3].min(0) for a in out]); hi=np.array([a[1][:,:3].max(0) for a in out])
        def goes_on(x,n):                                                       # does the same wall continue here
            for j in np.where((N@n>.97)&(lo<x+.03).all(1)&(hi>x-.03).all(1))[0]:
                T=out[j][1][:,:3]
                if abs((x-T[0])@N[j])<.03 and all(np.cross(N[j],T[(k+1)%len(T)]-T[k])@(x-T[k])>=-1e-6 for k in range(len(T))): return 1
            return 0
        for m,Q,n in out:
            P=Q[:,:3]; U=Q[:,3:5]; u0=U.mean(0); U=U-np.sign(U-u0)*np.minimum(.22,np.abs(U-u0)*.2); D=np.zeros_like(P); k=len(P)
            E=[np.cross(P[(i+1)%k]-P[i],n) for i in range(k)]; E=[e/max(1e-9,np.linalg.norm(e)) for e in E]
            G=[.035 if n[1]>.3 or goes_on((P[i]+P[(i+1)%k])/2+E[i]*.02,n) else 0 for i in range(k)]      # floors reach a hair over their walls; a wall never over a floor
            for i in range(k):
                a,b=E[i-1],E[i]; a=b if np.linalg.norm(a)<.5 else a; b=a if np.linalg.norm(b)<.5 else b; d=(a+b)/max(.35,1+a@b); ga,gb=G[i-1],G[i]; w=1+a@b
                if w>1.95: D[i]=a*max(ga,gb)
                else: t=np.linalg.solve(np.array([[1,a@b],[a@b,1]]),[ga,gb]) if w>.06 else np.zeros(2); t=t[0]*a+t[1]*b; D[i]=t*min(1,.1/max(1e-9,np.linalg.norm(t)))
            s.R.append((m,list(P+D),list(U),list(Q[:,5:])))
    def fish(s,*P,dy=.8,**k): [s.put('fish',x,z,dy=dy,**k) for x,z in P]
    def ring(s,x,z,r,n,y=None,dy=.8): [s.put('fish',x+np.sin(i*2*np.pi/n)*r,z+np.cos(i*2*np.pi/n)*r,y,dy=dy) for i in range(n)]
    def golden(s,name,x,z,y=None,kind='open',dy=1.2,arg=0,top=1e9): i=len(s.gold); y=s.at(x,z,y,dy,top); s.gold.append((name,x,y,z,kind)); s.obj.append(('gold',x,y,z,0,i,{'open':0,'crate':1,'boss':2,'blue':3,'time':4,'fifty':5}[kind],arg,0))
    # ---- out
    def pack(s,types,CH=16.,CELL=4.):
        """-> bytes of the course: header, ground for the paws, grid, display lists, props, things"""
        # what the paws feel
        V={};vl=[]
        def vi(p):
            q=tuple(int(round(c*256)) for c in p)
            if q not in V: V[q]=len(vl); vl.append(q)
            return V[q]
        A=np.array([p for T,*_ in s.S for p in T]); x0,z0=np.floor(A[:,0].min()/CELL)*CELL-CELL,np.floor(A[:,2].min()/CELL)*CELL-CELL; gw,gh=int(np.ceil((A[:,0].max()-x0)/CELL))+1,int(np.ceil((A[:,2].max()-z0)/CELL))+1; grid=[[] for _ in range(gw*gh)]; polys=b''; F=4096; s.ground=[]
        for i,(T,n,fl,m) in enumerate(s.S):
            idx=[vi(p) for p in T]; kind=0 if n[1]>.05 else 2 if n[1]<-.05 else 1; T=[np.array(vl[j])/256. for j in idx]; p=T[0]
            if kind!=1: a,b,c=-n[0]/n[1],-n[2]/n[1],p[1]+(n[0]*p[0]+n[2]*p[2])/n[1]
            else: a=b=0; c=float(np.dot(n,p))
            ys=[q[1] for q in T]; xs=[q[0] for q in T]; zs=[q[2] for q in T]; clip=lambda v:max(-2**31,min(2**31-1,int(round(v*F))))
            polys+=struct.pack('<3i3h2h4H4B2x',clip(a),clip(b),clip(c),*[int(round(v*F)) for v in n],int(np.floor(min(ys)*128)),int(np.ceil(max(ys)*128)),*(idx+[0])[:4],len(T),fl,kind,s.mat(m) if m in s.mats else 0)
            pad=.75 if kind==1 else .02
            for gz in range(int((min(zs)-pad-z0)//CELL),int((max(zs)+pad-z0)//CELL)+1):
                for gx in range(int((min(xs)-pad-x0)//CELL),int((max(xs)+pad-x0)//CELL)+1):
                    if 0<=gx<gw and 0<=gz<gh and s.touch(T,n,kind,x0+gx*CELL-pad,z0+gz*CELL-pad,CELL+2*pad): grid[gz*gw+gx].append(i)
        gi=[0];gl=[]
        for g in grid: g.sort(key=lambda i:(0 if s.S[i][1][1]>.05 else 2 if s.S[i][1][1]<-.05 else 1)); gl+=g; gi.append(len(gl))
        assert len(gl)<65536 and len(vl)<65536
        # pictures, 16 x 16 blocks to a piece; every shadow is a piece of its own
        s.clean(); ch={}
        for m,P,U,c in s.R: q=np.mean(P,0); ch.setdefault((int(q[0]//CH),int(q[2]//CH),-1-(int((q[1]+60)//s.tall) if getattr(s,'tall',0) and q[2]<-44 else 0)),{}).setdefault(m,[]).append((P,U,c))
        for di,(x,y,z,rx,rz,yaw,flat) in enumerate(s.dark): a_=np.radians(yaw); ca,sa=np.cos(a_),np.sin(a_); ch.setdefault((int(x//CH),int(z//CH),di),{}).setdefault(255,[]).extend((q,[(24+((p[0]-x)*ca-(p[2]-z)*sa)/rx*7.9*flat,24+((p[0]-x)*sa+(p[2]-z)*ca)/rz*7.9) for p in q],[np.zeros(3)]*len(q)) for q in s.drape(x,y,z,rx,rz,yaw))
        ch={k:q for k,q in((k,{m:L for m,L in ms.items() if L}) for k,ms in ch.items()) if q}; body=b''; head=[]; total=0
        for key,ms in sorted(ch.items()):
            P=np.array([p for L in ms.values() for q in L for p in q[0]]); lo,hi=P.min(0),P.max(0); ce=(lo+hi)/2; rad=np.linalg.norm(P-ce,axis=1).max(); assert np.abs(P-ce).max()<31.9,(s.name,'piece too wide',key,lo,hi); lists=[]
            for m,L in sorted(ms.items()):
                w=[]; cur=[]
                def cmd(c,*v):
                    if len(cur)==4: flush()
                    cur.append((c,v))
                def flush():
                    if not cur: return
                    x=0; [None for _ in()]; 
                    for i,(c,_) in enumerate(cur): x|=c<<8*i
                    w.append(x); [w.extend(v) for _,v in cur]; cur.clear()
                for n in(4,3):
                    Q=[q for q in L if len(q[0])==n]
                    if not Q: continue
                    cmd(0x40,1 if n==4 else 0); last=None
                    for p,u,c in Q:
                        o=np.floor(np.min(u,0)/64)*64; total+=1
                        for a,b,k in zip(p,u,c):
                            k5=tuple(int(min(31,round(v*31))) for v in k); kv=k5[0]|k5[1]<<5|k5[2]<<10
                            if kv!=last: cmd(0x20,kv); last=kv
                            t=np.round((np.asarray(b)-o)*16).astype(int); cmd(0x22,(int(t[0])&0xffff)|(int(t[1])&0xffff)<<16); g=np.round((np.asarray(a)-ce)*1024).astype(int); cmd(0x23,(int(g[0])&0xffff)|(int(g[1])&0xffff)<<16,int(g[2])&0xffff)
                flush(); lists.append((m,len(body)//4,len(w),len(L))); body+=np.array(w,'<u4').tobytes()
            head.append((ce,rad,lists))
        s.count=(total,len(s.S))
        o=[]; blob=b''
        def add(b): nonlocal blob; o.append((len(blob),0)); blob+=b+b'\0'*(-len(b)%4)
        add(np.array(vl,'<i2').tobytes()); add(polys); add(np.array(gi,'<u2').tobytes()); add(np.array(gl,'<u2').tobytes())
        pc=b'';ls=b'';nl=0
        for ce,rad,L in head: pc+=struct.pack('<4i2hI',*[int(round(v*F)) for v in ce],int(rad*F)+1,nl,len(L),0); nl+=len(L); ls+=b''.join(struct.pack('<HHII',m,n,a,b) for m,a,b,n in L)
        add(pc); add(ls); add(b''.join(struct.pack('<6i',*[int(v*F) for v in q[:5]],q[5]) for q in s.cyl)); add(b''.join(struct.pack('<3i2hii',int(x*F),int(y*F),int(z*F),m,int(yaw/360*32768)&32767,int(sz*F),big) for m,x,y,z,yaw,sz,big in s.props))
        add(b''.join(struct.pack('<3i2h4h',int(x*F),int(y*F),int(z*F),types[t],int(yaw/360*32768)&32767,*[int(v) for v in q]) for t,x,y,z,yaw,*q in s.obj)); add(body)
        lo=A.min(0); hi=A.max(0); s.bounds=(lo,hi); hd=struct.pack('<4i4H',int(x0*F),int(z0*F),int((s.water if s.water is not None else -500)*F),int(s.low*F),gw,gh,len(head),len(s.cyl))+struct.pack('<4H',len(s.props),len(s.obj),s.theme,len(s.S))+struct.pack('<4i',*[int(v*F) for v in s.start[:3]],s.start[3] if len(s.start)>3 else 16384)
        hd+=np.array([a for a,_ in o],'<u4').tobytes()+struct.pack('<4i',*[int(v*F) for v in getattr(s,'lim',(-200,-200,200,200))]); return hd+blob
    def touch(s,T,n,kind,x,z,w):
        """does the piece reach into this square"""
        P=np.array([(p[0],p[2]) for p in T]); 
        if P[:,0].max()<x or P[:,0].min()>x+w or P[:,1].max()<z or P[:,1].min()>z+w: return False
        c=np.array([(x,z),(x+w,z),(x+w,z+w),(x,z+w)])
        for i in range(len(P)):
            e=P[(i+1)%len(P)]-P[i]; m=np.array([-e[1],e[0]])
            if np.abs(m).sum()<1e-9: continue
            a=P@m; b=c@m
            if a.max()<b.min()-1e-9 or b.max()<a.min()-1e-9: return False
        return True
    def map(s,tex,w=248,h=136):
        """the course from above: colours of the ground, lit, higher parts lighter. -> picture, (x0,z0,scale)"""
        lo,hi=s.bounds; x0,z0,x1,z1=lo[0],lo[2],hi[0],hi[2]
        if getattr(s,'view',None): x0,z0,x1,z1=s.view
        k=min(w/(x1-x0),h/(z1-z0)); ox=(x0+x1)/2-w/2/k; oz=(z0+z1)/2-h/2/k; S=3; W,Hh=w*S,h*S; px=(np.arange(W)+.5)/S/k+ox; pz=(np.arange(Hh)+.5)/S/k+oz; Y=np.full((Hh,W),-1e9); I=np.zeros((Hh,W,3)); A=np.zeros((Hh,W),bool); mean={m:t for m,t in tex.items()}; top=getattr(s,'maptop',1e9)
        for m,P,U,c in s.R:
            P=np.array(P); n=np.cross(P[1]-P[0],P[-1]-P[0]); 
            if n[1]<=1e-6 or P[:,1].min()>top: continue
            a,b=max(0,int((P[:,0].min()-ox)*k*S)),min(W,int((P[:,0].max()-ox)*k*S)+2); e,f=max(0,int((P[:,2].min()-oz)*k*S)),min(Hh,int((P[:,2].max()-oz)*k*S)+2)
            if a>=b or e>=f: continue
            X,Z=np.meshgrid(px[a:b],pz[e:f]); ok=np.ones(X.shape,bool)
            for i in range(len(P)): p,q=P[i],P[(i+1)%len(P)]; ok&=(q[0]-p[0])*(Z-p[2])-(q[2]-p[2])*(X-p[0])<=1e-6
            y=P[0][1]-(n[0]*(X-P[0][0])+n[2]*(Z-P[0][2]))/n[1]; ok&=y>Y[e:f,a:b]; Y[e:f,a:b][ok]=y[ok]; I[e:f,a:b][ok]=mean[s.mats[m]]*(.55+.5*np.mean(c)); A[e:f,a:b][ok]=True
        g=np.where(A,Y,np.nan); q=np.nan_to_num(g,nan=np.nanmin(g)); r=(q-q.min())/max(1,q.max()-q.min()); I=np.clip(I*(.82+.34*r[...,None])+18,0,255); d=np.hypot(q-np.roll(q,2,0),q-np.roll(q,2,1)); I*=1-np.clip(d*.10,0,.35)[...,None]
        if s.water is not None: u=A&(Y<s.water); I[u]=I[u]*.35+C('6cbcf4')*.65; A|=False
        I=I.reshape(h,S,w,S,3); A=A.reshape(h,S,w,S); a=A.mean((1,3)); return (I*A[...,None]).sum((1,3))/np.maximum(A.sum((1,3)),1)[...,None],a,(ox,oz,k)
