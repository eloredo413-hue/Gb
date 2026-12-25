"""Trees and bushes of the modern versions: a trunk of real bark and a crown of rendered branches (art/foliage.py) round a dark heart, so that nothing can be seen through. python3 trees.py keep <renders> | make [names]"""
import os,sys,struct,colorsys,numpy as np
from PIL import Image
import phone,hd,modern as MO
H=os.path.dirname(os.path.abspath(__file__)); A3=H+'/../art3/'; R=H+'/../modern/new/'
LEAF,WOOD,SKIN,SNOW=MO.LEAF,MO.WOOD,MO.SKIN,MO.SNOW; norm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
lin=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,np.maximum(x,0)*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def im(n,w,h,slopes=0): return np.asarray(Image.open(A3+n+('_n' if slopes else '')+'.webp').convert('RGB' if slopes else 'RGBA').resize((w,h),Image.LANCZOS),float)
# ---- the picture every tree carries: branches at the left and above, bark, the heart, fruit
def tint(c,k,lum):
    q=lin(c[...,:3]/255); a=c[...,3]>200; l=q@np.array([.2126,.7152,.0722]); m=l[a].mean() if a.any() else l.mean(); q=q*(lum/m); l=l*(lum/m); 
    if k is not None: k=lin(np.array(k,float)); k=k/(k@np.array([.2126,.7152,.0722])); t=np.clip(l/lum,.2,2.2)[...,None]; q=k*l[...,None]*(.75+.25*t)+(1-.0)*0; hi=np.clip((t-1.2)*.5,0,.35); q=q*(1-hi)+hi*l[...,None]
    return np.concatenate([np.clip(srgb(q),0,1)*255,c[...,3:]],-1)
def atlas(cells,W=1024,Hh=1024):
    o=np.zeros((Hh,W,4)); s=np.zeros((Hh,W,2))
    for (x,y,w,h),(c,sl) in cells: o[y:y+h,x:x+w]=c; s[y:y+h,x:x+w]=sl
    from scipy.ndimage import distance_transform_edt as edt; a=o[...,3]
    for (x,y,w,h),_ in cells:                                                   # what is clear takes the colour of what is next to it
        q=o[y:y+h,x:x+w]; k=q[...,3]<60
        if k.any() and not k.all(): i=edt(k,return_distances=False,return_indices=True); q[...,:3]=q[i[0],i[1],:3]
    return o,s
def cell(n,w,h,k=None,lum=.13,fade=0):
    c=tint(im(n,w,h),k,lum); s=(im(n,w,h,1)[...,:2]-127.5)/127.5*2.2 if os.path.exists(A3+n+'_n.webp') else np.zeros((h,w,2)); s=np.clip(s,-1.2,1.2)*.8
    if fade: c[...,3]=np.clip(c[...,3]*1.25,0,255); c[[0,1,-1,-2],:,3]=0; c[:,[0,1,-1,-2],3]=0
    else: c[...,3]=255
    return c,s
class Mesh_:
    def __init__(s): s.V=[]; s.F=[]; s.n=0; s.L=[[] for _ in range(4)]
    def add(s,P,N,T,ao,cl,F,lv=(0,1,2,3)):
        P,N,T=[np.asarray(q,float).reshape(-1,k) for q,k in((P,3),(N,3),(T,2))]; ao=np.broadcast_to(np.asarray(ao,float).ravel(),(len(P),)); v=np.zeros(len(P),[('p','<f4',3),('t','<f4',2),('n','i1',4),('b','u1',4)]); v['p']=P; v['t']=np.stack([T[:,0],1-T[:,1]],1); v['n'][:,:3]=np.round(norm(N)*127); v['n'][:,3]=np.round(np.clip(ao,0,1)*127); v['b'][:,2]=255; v['b'][:,3]=cl*16; F=np.asarray(F).reshape(-1,3)+s.n; s.V.append(v); s.n+=len(P)
        for l in lv: s.L[l].append(F)
    def write(s,path):
        V=np.concatenate(s.V); F=[np.concatenate(l) if l else np.zeros((0,3),int) for l in s.L]; F=[hd.inorder(f,len(V)) for f in F]; assert len(V)<65536; at=8+2*len(F); t=[]; body=b''
        for f in F: t+=[at*4+len(body),f.size]; body+=f.astype('<u2').tobytes(); body+=b'\0'*(-len(body)%4)
        P=V['p']; h=[0,4096,1,int(np.linalg.norm(P,axis=1).max()*4096),0,at*4+len(body),F[0].size//3,len(V)]; phone.write(path,np.array(h+t,'<u4').tobytes()+body+V.tobytes()); return [len(f) for f in F],len(V)
def grid(nu,nv,wrap=1): i=np.arange(nu*nv).reshape(nv,nu); a,b,c,d=i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]; return np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)])
def limb(m,C,Rr,box,n=13,bumps=.05,rep=1.,cl=WOOD,lv=(0,1,2,3),seed=1,roots=0):
    """a trunk along C. box: its place in the picture"""
    from scipy.interpolate import CubicSpline as cs
    C=np.array(C,float); k=np.linspace(0,1,len(C)); f=cs(k,C); g=np.interp; nv=max(5,int(np.linalg.norm(np.diff(C,axis=0),axis=1).sum()/.22)); v=np.linspace(0,1,nv); a=np.linspace(0,2*np.pi,n+1); P=f(v); D=norm(f(v,1)); u=norm(np.cross(D,[0,0,1.])); w=np.cross(D,u); q=np.random.RandomState(seed); ph=q.uniform(0,6,4)
    r=g(v,k,Rr)[:,None]*(1+bumps*np.sin(a*3+ph[0]+v[:,None]*2)+bumps*.7*np.sin(a*5+ph[1]-v[:,None]*3)); 
    if roots: r*=1+roots*np.exp(-v[:,None]*nv*.22/.16)*(.6+.8*np.clip(np.sin(a*5+ph[2]),0,1))
    X=P[:,None]+r[...,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None]); N=np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None]; x,y,W,Hh=box; L=np.linalg.norm(C[-1]-C[0]); tv=(v*L/2.6*rep)%1.0001 if L>2.6 else v*L/2.6*rep; T=np.stack(np.broadcast_arrays((x+3+(W-6)*np.linspace(0,1,n+1)[None])/1024,((y+Hh-3)-(Hh-6)*tv[:,None])/1024),-1); m.add(X,N,T,np.clip(.45+v*1.2,0,1)[:,None]*np.ones(n+1) if roots else .8,cl,grid(n+1,nv),lv)
def blob(m,c,r,box,seed,amp=.10,n=(12,8),scale=.80,lum=.45,lv=(0,1,2,3),cl=LEAF):
    """the dark heart of a crown"""
    a=np.linspace(0,2*np.pi,n[0]+1); b=np.linspace(-np.pi/2,np.pi/2,n[1]); A,B_=np.meshgrid(a,b); d=np.stack([np.cos(B_)*np.sin(A),np.sin(B_),np.cos(B_)*np.cos(A)],-1); q=np.random.RandomState(seed).uniform(0,6,3); k=1+amp*(np.sin(d[...,0]*3+q[0])*np.sin(d[...,1]*4+q[1])+np.sin(d[...,2]*4+q[2])*.6); P=np.array(c)+d*np.array(r)*scale*k[...,None]; x,y,W,Hh=box; T=np.stack([(x+3+(W-6)*np.abs(((A/(2*np.pi)*2)%2)-1))/1024,(y+3+(Hh-6)*(.5-B_/np.pi))/1024],-1); m.add(P,d/np.array(r),T,lum*(.6+.4*(d[...,1]*.5+.5)),cl,grid(n[0]+1,n[1])[:,::-1] if 0 else grid(n[0]+1,n[1]),lv)
def crown(m,C,n,size,boxes,seed,low=-.55,lift=.35,lv=(0,1,2,3),out=.92,flowers=None,cl=LEAF,tilt=.55):
    """branches all over the balls C (middle, reach), each looking outwards; the light meets them as if the crown were round"""
    r=np.random.RandomState(seed); C=[(np.array(c,float),np.array(a,float)) for c,a in C]; w=np.array([(a[0]*a[1]*a[2])**(2/3) for _,a in C]); w/=w.sum(); mid=sum(c*q for (c,_),q in zip(C,w)); P_=[]; tries=0; gap=size*.42
    if n>300:                                                                  # many: throw a lot at once, then keep those that are far enough from each other
        from scipy.spatial import cKDTree as KD; N_=n*40; i=r.choice(len(C),N_,p=w); c_=np.array([c for c,_ in C])[i]; a_=np.array([a for _,a in C])[i]; d=norm(r.randn(N_,3)); p=c_+d*a_*out*r.uniform(.93,1.05,(N_,1)); ok=d[:,1]>=low
        for j,(q,b) in enumerate(C): ok&=(i==j)|(np.linalg.norm((p-q)/(b*out),axis=1)>=.90)
        p,nn=p[ok],norm(d/a_)[ok]; K=KD(p); best=None
        for _ in range(14):
            dead=np.zeros(len(p),bool); keep=[]
            for z in range(len(p)):
                if dead[z]: continue
                keep.append(z); dead[K.query_ball_point(p[z],gap)]=True
                if len(keep)>=n: break
            best=keep
            if len(keep)>=n: break
            gap*=.90
        P_=[(p[z],nn[z]) for z in best]
    while len(P_)<n and tries<n*400 and n<=300:
        tries+=1; 
        if tries%(n*40)==0: gap*=.85
        c,a=C[r.choice(len(C),p=w)]; d=norm(r.randn(3)); p=c+d*a*out*r.uniform(.93,1.05)
        if d[1]<low or any(np.linalg.norm((p-q)/(b*out))<.90 for q,b in C if q is not c) or any(np.linalg.norm(p-q[0])<gap for q in P_): continue
        P_.append((p,norm(d/a)))
    lo=min(p[0][1] for p in P_); hi=max(p[0][1] for p in P_)
    for i,(p,o) in enumerate(P_):
        o2=norm(o+r.normal(0,tilt*.5,3)); u=norm(np.cross(o2,r.randn(3))); v=np.cross(o2,u); z=size*r.uniform(.85,1.2)/2; x,y,W,Hh=boxes[r.randint(len(boxes))] if not flowers or r.rand()>flowers[1] else flowers[0]; f=r.randint(2)*2-1; q=norm(o*.62+norm(p-mid)*.55+np.array([0,lift,0])); h=(p[1]-lo)/max(hi-lo,1e-3); ao=(.50+.50*h)*r.uniform(.82,1.08); G=[(-1,-1),(0,-1),(1,-1),(-1,0),(0,0),(1,0),(-1,1),(0,1),(1,1)]; X=[p+u*a*z*f+v*b*z-o2*.22*z*(a*a+b*b) for a,b in G]; NN=[norm(q+.42*(u*a*f+v*b)) for a,b in G]; T=[((x+2+(W-4)*(a+1)/2)/1024,(y+2+(Hh-4)*(1-(b+1)/2))/1024) for a,b in G]
        L0=[l for l in lv if l<2]; m.add(X,NN,T,ao,cl,[(0,1,4),(0,4,3),(1,2,5),(1,5,4),(3,4,7),(3,7,6),(4,5,8),(4,8,7)],L0)
        if i%2==0 or n<30: k=1.45; X=[p+u*a*z*f*k+v*b*z*k-o2*.1*z for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; T=[((x+2+(W-4)*(a+1)/2)/1024,(y+2+(Hh-4)*(1-(b+1)/2))/1024) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; m.add(X,[q]*4,T,ao,cl,[(0,1,2),(0,2,3)],[l for l in lv if l>1])
    return P_
S1,S2,S3,BK,HT,FR,F2=(0,0,512,512),(512,0,512,512),(0,512,512,512),(512,512,256,512),(768,512,256,256),(768,768,128,128),(896,768,128,128)
def ballpic(c0,c1,hi):
    y,x=np.mgrid[0:128,0:128]/127.; t=np.clip(y*1.1+.12*np.sin(x*25)*.3,0,1)[...,None]; c=np.array(c0)*(1-t)+np.array(c1)*t; return np.concatenate([c*255*(1-.10*(np.sin(x*180)*np.sin(y*150)>.93))[...,None],np.full((128,128,1),255.)],-1),np.zeros((128,128,2))
def leafy(k,lum,k2=None,blossom=None):
    c=[(S1,cell('spray1',512,512,k,lum,1)),(S2,cell('spray2',512,512,k2 or k,lum,1)),(S3,cell('spray3',512,512,k,lum,1)),(BK,cell('bark',256,512,None,.115)),(HT,cell('hedge',256,256,k,lum*.30)),(FR,ballpic((.86,.16,.13),(.60,.04,.07),1)),(F2,ballpic((.95,.80,.50),(.85,.62,.25),1))]
    if blossom:
        def put(x0,y0,n,seed,R_):
            q=c[[S1,S2,S3].index((x0,y0,512,512))][1][0]; r=np.random.RandomState(seed); yy,xx=np.mgrid[0:512,0:512]
            for _ in range(n):
                a=r.uniform(0,6.28); d=r.uniform(20,190); X,Y=256+d*np.cos(a),256+d*np.sin(a); rr=np.hypot(xx-X,yy-Y); th=np.arctan2(yy-Y,xx-X)+a; e=R_*r.uniform(.8,1.1)*(.78+.22*np.abs(np.cos(th*2.5))); k=np.clip((e-rr)/1.5,0,1)[...,None]; sh=(.72+.28*np.clip(rr/e,0,1)-.10*np.abs(np.sin(th*2.5))**8)[...,None]; o=np.array(blossom)*255*sh; o=np.where((rr<R_*.22)[...,None],np.array([240,190,50.]),o); q[...,:3]=q[...,:3]*(1-k)+o*k; q[...,3]=np.maximum(q[...,3],k[...,0]*255)
        put(0,0,9,1,34); put(512,0,7,2,36); put(0,512,10,3,28)
    return c
def fruit(m,P,rad,box,cl=SKIN):
    a=np.linspace(0,2*np.pi,11); b=np.linspace(-np.pi/2,np.pi/2,8); A,B_=np.meshgrid(a,b)
    for p in P: k=1-.16*np.exp(-((B_-np.pi/2)/.45)**2)-.08*np.exp(-((B_+np.pi/2)/.4)**2); d=np.stack([np.cos(B_)*np.sin(A),np.sin(B_),np.cos(B_)*np.cos(A)],-1); x,y,W,Hh=box; m.add(np.array(p)+d*rad*k[...,None],d,np.stack([(x+2+(W-4)*A/(2*np.pi))/1024,(y+2+(Hh-4)*(.5-B_/np.pi))/1024],-1),.85,cl,grid(11,8),(0,1)); m.add([[p[0]-.012,p[1]+rad*.8,p[2]],[p[0]+.012,p[1]+rad*.8,p[2]],[p[0]+.03,p[1]+rad*1.5,p[2]]],[[0,0,1]]*3,[((BK[0]+40)/1024,(BK[1]+40)/1024)]*3,.7,WOOD,[(0,1,2)],(0,))
def surface(C,seed,n,low=-.3,k=.97,gap=.8):
    r=np.random.RandomState(seed); o=[]
    while len(o)<n:
        i=r.randint(len(C)); c,a=np.array(C[i][0],float),np.array(C[i][1],float); d=norm(r.randn(3)); p=c+d*a*k
        if d[1]<low or d[1]>.8 or any(np.linalg.norm((p-np.array(q))/np.array(b))<1.0 for j,(q,b) in enumerate(C) if j!=i) or any(np.linalg.norm(p-q)<gap for q in o): continue
        o.append(p)
    return o
def tree():
    m=Mesh_(); limb(m,[(0,-.05,0),(.03,.7,0),(-.03,1.5,.02),(.02,2.3,0),(0,3.2,0)],[.40,.29,.25,.24,.16],BK,17,roots=.42); limb(m,[(0,1.75,0),(.40,2.3,.10),(.88,2.85,.16)],[.15,.12,.07],BK,9,lv=(0,1,2),seed=2); limb(m,[(0,1.9,0),(-.42,2.4,.14),(-.88,2.85,.2)],[.14,.11,.07],BK,9,lv=(0,1,2),seed=3); limb(m,[(0,2.0,0),(.10,2.5,-.40),(0,2.9,-.8)],[.12,.10,.06],BK,8,lv=(0,1),seed=4)
    C=[((0,3.55,0),(1.30,1.08,1.25)),((-.92,2.95,.22),(.86,.70,.80)),((.92,3.02,-.10),(.88,.74,.82)),((.12,2.92,.78),(.80,.62,.62)),((-.05,2.95,-.80),(.82,.64,.62))]
    for i,(c,r) in enumerate(C): blob(m,c,r,HT,i,scale=.78)
    crown(m,C,185,.92,[S1,S2,S3],3,-.75,tilt=1.0); fruit(m,surface(C,5,11),.135,FR); return m,leafy(None,.135)
def small(k,k2,lum,seed,blossom=None):
    m=Mesh_(); limb(m,[(0,-.05,0),(.02,.6,0),(-.02,1.3,0),(0,2.5,0)],[.34,.24,.20,.16],BK,15,roots=.4,seed=seed); C=[((0,2.95,0),(1.22,1.05,1.15)),((-.82,2.55,.25),(.78,.66,.76)),((.82,2.60,-.05),(.80,.68,.78)),((.10,2.50,.72),(.76,.60,.62))]
    for i,(c,r) in enumerate(C): blob(m,c,r,HT,i,scale=.78)
    crown(m,C,140,.90,[S1,S2,S3],seed,-.7,tilt=1.0); return m,leafy(k,lum,k2,blossom)
def treeg(): return small(None,(.50,.68,.16),.15,11)
def treeo(): return small((.95,.48,.10),(.98,.66,.14),.24,12)
def treep(): return small((.98,.56,.74),(1.,.70,.84),.40,13,(1.,.86,.93))
def shrub(seed,blossom,n=92,size=.62):
    m=Mesh_(); C=[((0,.46,0),(.80,.66,.66)),((-.66,.30,.12),(.54,.46,.50)),((.66,.32,.06),(.54,.47,.50)),((.10,.28,.42),(.55,.42,.42))]
    for i,(c,r) in enumerate(C): blob(m,c,r,HT,i,scale=.80,n=(11,7))
    crown(m,C,n,size,[S3,S1,S2],seed,-.42,.45,tilt=.9); return m,leafy(None,.125,None,blossom)
def bush(): return shrub(21,(1.,.62,.78))
def bushp(): return shrub(22,(1.,.62,.80))
def bushy(): return shrub(23,(1.,.86,.36))
def pine():
    """tiers of drooping branches with snow on them round a dark cone"""
    m=Mesh_(); limb(m,[(0,-.05,0),(0,.6,0),(0,2.2,0),(0,3.55,0)],[.27,.19,.12,.03],BK,13,roots=.35); r=np.random.RandomState(4); a=np.linspace(0,2*np.pi,13); K=np.array([(.70,.62),(.95,.80),(1.9,.50),(2.7,.24),(3.4,.02)]); A,I=np.meshgrid(a,np.arange(5)); P=np.stack([np.sin(A)*K[I,1]*.62,K[I,0],np.cos(A)*K[I,1]*.62],-1); m.add(P,np.stack([np.sin(A),A*0+.4,np.cos(A)],-1),np.stack([(HT[0]+4+240*np.abs((A/np.pi)%2-1))/1024,(HT[1]+4+240*I/4)/1024],-1),.35,LEAF,grid(13,5)); x,y,W,Hh=S1
    T_=13
    for t in range(T_):
        q=t/(T_-1); y0=.80+2.85*q**.86; l=(1.36*(1-q)**.95+.33)*(1 if t%2==0 else .86); n=max(5,int(8.5*(1-q)**.6+3.6)); 
        for i in range(n):
            b=(i+.5*(t%2)+r.uniform(-.12,.12))*2*np.pi/n+t*.3; d=np.array([np.sin(b),0,np.cos(b)]); s=np.array([np.cos(b),0,-np.sin(b)]); L=l*r.uniform(.90,1.10); wd=L*.62+.06; dr=(.34+.20*(1-q))*(1 if t%2==0 else .75)-.55*max(0,q-.8); G=[];NN=[];T=[]; nv=5
            for j in range(nv):
                v=j/(nv-1); c=np.array([0,y0,0])+d*(.04+L*v)+np.array([0,.10*np.sin(v*np.pi)-dr*L*v*v*.9+.02,0])
                for e in(-1,0,1): G.append(c+s*e*wd-np.array([0,.16*wd*abs(e),0])); NN.append(norm(np.array([0,1.,0])+d*.55+s*e*.35)); T.append(((x+3+(W-6)*(e+1)/2)/1024,(y+Hh-3-(Hh-6)*v)/1024))
            F=[]; 
            for j in range(nv-1): o=j*3; F+=[(o,o+3,o+4),(o,o+4,o+1),(o+1,o+4,o+5),(o+1,o+5,o+2)]
            ao=np.repeat(np.clip(.45+.62*np.linspace(0,1,nv),0,1),3)*r.uniform(.85,1.05); m.add(G,NN,T,ao,LEAF,F,(0,1)); m.add([G[0]+(G[0]-G[1])*.2,G[2]+(G[2]-G[1])*.2,G[14]+(G[14]-G[13])*.2,G[12]+(G[12]-G[13])*.2],[NN[7]]*4,[T[0],T[2],T[14],T[12]],.8,LEAF,[(0,1,2),(0,2,3)],(2,3))
    for i in range(3):                                                          # the tip: three branches that stand up
        b=i*np.pi/3; s=np.array([np.cos(b),0,np.sin(b)]); d=np.array([-s[2],0,s[0]]); m.add([np.array([0,3.42,0])-s*.17,np.array([0,3.42,0])+s*.17,np.array([0,4.12,0])+s*.17,np.array([0,4.12,0])-s*.17],[norm(d*.4+np.array([0,.9,0]))]*4,[((x+3)/1024,(y+Hh-3)/1024),((x+W-3)/1024,(y+Hh-3)/1024),((x+W-3)/1024,(y+3)/1024),((x+3)/1024,(y+3)/1024)],.95,LEAF,[(0,1,2),(0,2,3)])
    c=cell('fir',512,512,None,.30,1); return m,[(S1,c),(BK,cell('bark',256,512,None,.10)),(HT,cell('hedge',256,256,(.25,.42,.30),.03)),(S2,c),(S3,c)]
def palm():
    m=Mesh_(); limb(m,[(0,-.05,0),(.05,1.0,0),(.03,2.2,0),(0,3.25,0)],[.27,.18,.15,.14],BK,13,bumps=.02,roots=.35,rep=2.2); r=np.random.RandomState(2); t=np.array([0,3.22,0.])
    for i in range(21):
        a=i*2.39996+.2; k=i/20; d=np.array([np.sin(a),0,np.cos(a)]); s=np.array([d[2],0,-d[0]]); up=1.05-1.35*k; l=2.35-.35*abs(k-.6); w=.60; nv=9; G=[];NN=[];T=[]; v_=np.linspace(0,1,nv); p=t+d*.04; e=up
        for j,v in enumerate(v_):
            g=np.array([0,1,0])*np.sin(e)+d*np.cos(e); n=norm(np.cross(g,s)); n=n if n[1]>0 else -n
            for q in(-1,0,1): G.append(p+s*q*w-n*.30*w*abs(q)*(.4+.6*v)); NN.append(norm(n+s*q*.5+np.array([0,.25,0]))); T.append(((3+250*(q+1)/2)/1024,(1021-1018*v)/1024))
            p=p+g*l/(nv-1); e-=(.24+.10*v)*(1.05 if k<.7 else .8)
        F=[]
        for j in range(nv-1): o=j*3; F+=[(o,o+3,o+4),(o,o+4,o+1),(o+1,o+4,o+5),(o+1,o+5,o+2)]
        m.add(G,NN,T,np.repeat(np.clip(.55+.5*v_,0,1),3),LEAF,F,(0,1,2)); sel=[0,2,12,14,24,26]; m.add([G[q] for q in sel],[NN[q] for q in sel],[T[q] for q in sel],.85,LEAF,[(0,2,3),(0,3,1),(2,4,5),(2,5,3)],(3,))
    fruit(m,[t+np.array([np.sin(b)*.20,-.16,np.cos(b)*.20]) for b in(.4,2.5,4.6)],.15,FR,WOOD); f=cell('frond',256,1024,None,.17,1); b=ballpic((.42,.28,.15),(.22,.14,.07),1); return m,[((0,0,256,1024),f),(BK,cell('bark',256,512,(.62,.50,.36),.20)),(FR,b)]
def bark_(m,C,Rr,around,seed,roots=0,n=8,ph0=0.,lv=(0,1,2,3),st=.075,ridges=.020):
    """the trunk or a limb of a very old tree: bark laid round it as often as is needed for its true size, with knots and ribs"""
    from scipy.interpolate import CubicSpline as cs
    C=np.array(C,float); k=np.linspace(0,1,len(C)); f=cs(k,C); Ln=np.linalg.norm(np.diff(f(np.linspace(0,1,60)),axis=0),axis=1).sum(); wide=2*np.pi*np.mean(Rr)/around; tall=wide*2; S_=max(1,int(round(Ln/tall))); per=max(3,int(np.ceil(Ln/S_/st))); nv=S_*per+1; na=around*n; v=np.linspace(0,1,nv); a=np.linspace(0,2*np.pi,na+1); P=f(v); D=norm(f(v,1)); u=norm(np.cross(D,[0,0,1.])); w=np.cross(D,u); ph=np.random.RandomState(seed).uniform(0,6.28,9); V=v[:,None]*Ln
    r=np.interp(v,k,Rr)[:,None]*(1+.05*np.sin(a*3+ph[0]+V*1.1)+.035*np.sin(a*5+ph[1]-V*1.7)+ridges*np.sin(a*9+ph[2]+1.2*np.sin(V*2.3+ph[3]))+ridges*.7*np.sin(a*17+ph[4]+1.6*np.sin(V*3.1+ph[5]))+.018*np.sin(V*7+a*2+ph[6]))
    if roots: r=r*(1+roots*np.exp(-V/.17)*(.35+1.3*np.clip(np.sin(a*6+ph[7]+.4*np.sin(a*2)),0,1)**1.4))
    X=P[:,None]+r[...,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None]); X[:,-1]=X[:,0]; du=np.roll(X[:,:-1],-1,1)-np.roll(X[:,:-1],1,1); du=np.concatenate([du,du[:,:1]],1); dv=np.gradient(X,axis=0); N=norm(np.cross(du,dv)); O=X-P[:,None]; N*=np.sign((N*O).sum(-1,keepdims=True)); x,y,W,Hh=BK
    for s in range(S_):
        for i in range(around):
            A=slice(i*n,i*n+n+1); B_=slice(s*per,s*per+per+1); g=np.linspace(0,1,n+1); h=np.linspace(0,1,per+1); g=g if i%2==0 else 1-g; h=h if s%2==0 else 1-h; T=np.stack(np.broadcast_arrays((x+3+(W-6)*g[None])/1024,((y+Hh-3)-(Hh-6)*h[:,None])/1024),-1); low=.55+.45*np.clip(V[B_]/.5,0,1) if roots else np.ones((per+1,1))*.9; m.add(X[B_,A],N[B_,A],T,np.broadcast_to(low,(per+1,n+1)),WOOD,grid(n+1,per+1),lv)
def bigtree():
    """the old tree with the house in it: the shape of 'tree', but made for its true size (five and a half times as large); its picture is the one of 'tree'"""
    m=Mesh_(); bark_(m,[(0,-.05,0),(.03,.7,0),(-.03,1.5,.02),(.02,2.3,0),(0,3.2,0)],[.36,.285,.25,.235,.14],6,17,roots=.42)
    for q,(C,R_) in enumerate((([(0,1.72,0),(.40,2.3,.10),(.88,2.85,.16)],[.15,.12,.06]),([(0,1.87,0),(-.42,2.4,.14),(-.88,2.85,.2)],[.14,.11,.06]),([(0,1.97,0),(.10,2.5,-.40),(0,2.9,-.8)],[.12,.10,.05]),([(.02,2.1,0),(.10,2.6,.45),(.14,3.0,.80)],[.11,.09,.05]),([(.45,2.36,.10),(.72,2.45,.42),(.95,2.70,.70)],[.07,.05,.03]),([(-.45,2.42,.14),(-.80,2.5,-.18),(-1.1,2.75,-.42)],[.07,.05,.03]))): bark_(m,C,R_,4 if q<4 else 2,q+2,n=6,st=.10,lv=(0,1,2) if q<4 else (0,1),ridges=.03)
    C=[((0,3.55,0),(1.30,1.08,1.25)),((-.92,2.95,.22),(.86,.70,.80)),((.92,3.02,-.10),(.88,.74,.82)),((.12,2.92,.78),(.80,.62,.62)),((-.05,2.95,-.80),(.82,.64,.62))]
    for i,(c,r) in enumerate(C): blob(m,c,r,HT,i,scale=.80,n=(24,14),lv=(0,1)); blob(m,c,r,HT,i,scale=.78,lv=(2,3))
    crown(m,C,1150,.37,[S1,S2,S3],3,-.75,tilt=1.0); crown(m,[(c,tuple(np.array(r)*.90)) for c,r in C],420,.42,[S1,S2,S3],5,-.95,tilt=1.0,lv=(0,1)); fruit(m,surface(C,5,34,k=1.0,gap=.25),.034,FR); l,v=m.write(H+'/../modern/3d/bigtree.mdl'); print('bigtree',l,v)
ALL='tree treeg treeo treep bush bushp bushy pine palm'.split()
def make(n):
    m,c=globals()[n](); l,v=m.write(f'{R}{n}.mdl'); o,s=atlas(c); big=n in('tree','bush','pine','palm')
    if not big: o=o.reshape(512,2,512,2,4).mean((1,3)); s=s.reshape(512,2,512,2,2).mean((1,3))
    phone.tex(f'{R}{n}.tx',o,256,256); s=s if s.shape[0]<=512 else s.reshape(512,2,512,2,2).mean((1,3)); MO.slopes(f'{R}{n}.nx',s); return n,l,v
if __name__=='__main__':
    w=sys.argv[1:]
    if w[0]=='keep':
        import subprocess
        for f in sorted(os.listdir(w[1])):
            p=w[1]+'/'+f; n=f[:-4]
            if f.endswith('.png'): Image.open(p).save(A3+n+'.webp',quality=93,method=4,alpha_quality=95)
            elif f.endswith('.npy'): s=np.nan_to_num(np.load(p).astype(float)); s=np.uint8(np.clip(s/2.2*127.5+128,0,255)); Image.fromarray(np.dstack([s,np.full(s.shape[:2],128,np.uint8)])).save(A3+n+'_n.webp',quality=92,method=4)
        w=w[2:]
    if 'big' in w: bigtree()
    if 'make' in w:
        from multiprocessing import Pool
        with Pool(int(os.environ.get('PROCS','2'))) as p: print(*p.map(make,w[w.index('make')+1:] or ALL,1),sep='\n')
