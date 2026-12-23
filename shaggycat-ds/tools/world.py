"""Builds the courses of Shaggy Cat 3D: solid shapes with soft baked light, what the paws feel, and the little map. Lengths in blocks."""
import numpy as np,struct
from soft import C
SUN=np.array([.42,.80,.43]); SUN=SUN/np.linalg.norm(SUN)
SLIDE,HURT,CLIMB,NOGRAB,DEEP=1,2,4,8,16
def nrm(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
class World:
    def __init__(s,name,theme,mats,water=None,low=-12,amb=('a8b4d8','fff4e0'),inside=False):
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
            yl=y1-ltop if lip and y1-y0>ltop+.05 else y1; dk=.80 if y1-y0>1.5 else .90
            s.wall(a,b,y0,y1,side,sfl,vis=False)
            if yl>y0: s.wall(a,b,y0,yl,side,sfl,solid=False,ks=(k*dk,k))
            if lip: 
                L=np.hypot(b[0]-a[0],b[1]-a[1])*16; h=min(ltop,y1-y0)*16; o=(a[0]+a[1])*16; s.quad([(a[0],y1-h/16,a[1]),(b[0],y1-h/16,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],lip,0,uv=[(o,h),(o+L,h),(o+L,0),(o,0)],solid=False,k=k)
        if bot or y0>s.low+20: s.quad([V(x0,y0,z0),V(x1,y0,z0),V(x1,y0,z1),V(x0,y0,z1)],under or side,k=k*.72)
    def wall(s,a,b,y0,y1,mat,fl=0,vis=True,solid=True,ks=(1,1),uv=None):
        s.quad([(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],mat,fl,vis=vis,solid=solid,ks=[ks[0],ks[0],ks[1],ks[1]],uv=uv)
    def ramp(s,x0,z0,x1,z1,ya,yb,axis,top,side,base=None,fl=0,lip=None):
        """a slope from ya to yb along x or z; base: how far down its sides go"""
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
    def gable(s,x0,z0,x1,z1,y,h,roof,wallm,axis='x',over=.5,fl=0):
        """a pitched roof over a house, ridge along axis"""
        if axis=='x':
            zm=(z0+z1)/2; q=over*h/((z1-z0)/2); s.quad([(x0-over,y-q,z1+over),(x1+over,y-q,z1+over),(x1+over,y+h,zm),(x0-over,y+h,zm)],roof,fl); s.quad([(x1+over,y-q,z0-over),(x0-over,y-q,z0-over),(x0-over,y+h,zm),(x1+over,y+h,zm)],roof,fl); s.quad([(x1,y,z1),(x1,y,z0),(x1,y+h,zm)],wallm); s.quad([(x0,y,z0),(x0,y,z1),(x0,y+h,zm)],wallm)
            for sx,sg in((x0-over,-1),(x1+over,1)):                                   # the underside of the eaves
                pass
        else:
            xm=(x0+x1)/2; q=over*h/((x1-x0)/2); s.quad([(x1+over,y-q,z1+over),(x1+over,y-q,z0-over),(xm,y+h,z0-over),(xm,y+h,z1+over)],roof,fl); s.quad([(x0-over,y-q,z0-over),(x0-over,y-q,z1+over),(xm,y+h,z1+over),(xm,y+h,z0-over)],roof,fl); s.quad([(x0,y,z1),(x1,y,z1),(xm,y+h,z1)],wallm); s.quad([(x1,y,z0),(x0,y,z0),(xm,y+h,z0)],wallm)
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
        s.shade(x,z,y+.03,max(r*1.6,.9*size))
    def shade(s,x,z,y,r): s.dark.append((x,y,z,r))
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
        # pictures, 16 x 16 blocks to a piece
        ch={}
        for m,P,U,c in s.R: q=np.mean(P,0); ch.setdefault((int(q[0]//CH),int(q[2]//CH)),{}).setdefault(m,[]).append((P,U,c))
        for x,y,z,r in s.dark: ch.setdefault((int(x//CH),int(z//CH)),{}).setdefault(255,[]).append(([(x-r,y,z+r),(x+r,y,z+r),(x+r,y,z-r),(x-r,y,z-r)],[(16,32),(32,32),(32,16),(16,16)],[np.zeros(3)]*4))
        body=b''; head=[]; total=0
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
