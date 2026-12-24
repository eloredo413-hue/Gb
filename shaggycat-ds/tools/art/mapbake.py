"""The models of the world map: a few faces each, and on them a picture of the fine model with all its light and shade: python mapbake.py out.pkl name...
Every light model is laid round the fine one; Blender then looks from outside at each dot of its surface and writes down what the fine one shows there."""
import isle, pickle
from isle import *
from mathutils.bvhtree import BVHTree
UP=2; pi=math.pi
class Lo:
    """surfaces: rows of points from below to above, columns to the right as seen from outside"""
    def __init__(s,den,tree=None): s.L=[]; s.den=den; s.tree=tree; s.key={}
    def grid(s,P,den=1.,w=0,h=0,back=False,same=None):
        P=np.array(P,float)
        if same is not None:                                                                              # looks like an earlier one: its picture again
            if same in s.key: s.L.append(dict(P=P,w=0,h=0,share=s.key[same])); return len(s.L)-1
            s.key[same]=len(s.L)
        d=s.den*den; W=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1).max()*d; H=np.linalg.norm(np.diff(P,axis=0),axis=2).sum(0).max()*d; ev=lambda v:max(2,int(round(v/2))*2); s.L.append(dict(P=P,w=w or ev(W),h=h or ev(H),share=None)); k=len(s.L)-1
        if back: s.L.append(dict(P=P[:,::-1].copy(),w=0,h=0,share=k))                                     # the other side of a thin thing: the same picture
        return k
    def quad(s,a,b,c,d,**k): return s.grid([[a,b],[d,c]],**k)
    def box(s,c,z,skip='bd',yaw=0,top=(1,1),**k):
        x,y,w=[v/2 for v in z]; q=math.radians(yaw); C,S=math.cos(q),math.sin(q)
        def p(a,b,e): X,Z=a*x*(top[0] if b>0 else 1),e*w*(top[1] if b>0 else 1); return (c[0]+X*C+Z*S,c[1]+b*y,c[2]-X*S+Z*C)
        F=dict(f=((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),r=((1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)),b=((1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)),l=((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),t=((-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)),d=((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)))
        for n,v in F.items():
            if n not in skip: s.quad(*[p(*e) for e in v],**{**k,**({'same':k['same']+n} if 'same' in k else {})})
    def lathe(s,prof,c=(0,0,0),n=8,at=0.,out=None,**k):
        o=1/math.cos(pi/n)**.6 if out is None else out; A=np.linspace(0,2*pi,n+1)+at; f=lambda A,**k:s.grid([[(c[0]+r*o*math.sin(a),c[1]+y,c[2]+r*o*math.cos(a)) for a in A] for r,y in prof],**k)
        if n<7 or at or 'w' in k: return f(A,**k)
        g=n//2+1 if n%2==0 else n//2+2; i=-(g//2)+(0 if g%2 else .5); A=(np.arange(n+1)+i)*2*pi/n; f(A[:g+1],**k); f(A[g:],**{**k,'w':4,**({'same':k['same']+'b'} if 'same' in k else {})})      # what never faces the viewer gets a tiny picture
    def tier(s,prof,c=(0,0,0),**k):
        """four slanting sides: [(half width, half depth, y)]"""
        K=[(-1,1),(1,1),(1,-1),(-1,-1),(-1,1)]
        for i in(0,1,3): s.grid([[(c[0]+K[j][0]*a,c[1]+y,c[2]+K[j][1]*b) for j in(i,i+1)] for a,b,y in prof],**k)
    def tube(s,P,R,n=3,**k):
        P=np.array(P,float); G=[]
        for i,p in enumerate(P):
            t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); f=np.array([0,0,1.])-t[2]*t; f/=np.linalg.norm(f)+1e-9; e=np.cross(t,f); G.append([tuple(p+R[i]*(e*math.sin(a)+f*math.cos(a))) for a in np.linspace(0,2*pi,n+1)])
        return s.grid(G,**k)
    def fit(s,c,n,E,r=3.,pole=1,q=62,wide=(1,1,1),k_=1.,**k):
        """a lump: rays from outside towards c find where the fine model begins; E: how high the rows look, degrees"""
        A=np.linspace(0,2*pi,n+1); G=[]; C=np.array(c,float); J=[(a,b) for a in(-13,-6,0,6,13) for b in(-13,-6,0,6,13)]
        def reach(a,e):
            o=[]
            for u,v in J:
                x,y=a+math.radians(u),math.radians(e+v); d=np.array([math.cos(y)*math.sin(x),math.sin(y),math.cos(y)*math.cos(x)]); h=s.tree.ray_cast(Vector(B(C+d*r)),Vector(B(-d)),r); o.append(r-h[3] if h[0] is not None else 0)
            o=[v for v in o if v>0]; return np.percentile(o,q)*k_ if len(o)>4 else .1
        for e in E:
            if abs(e)>=89: t=reach(0,e); G.append([tuple(C+[0,math.copysign(t,e),0])]*(n+1)); continue
            y=math.radians(e); R=[reach(a,e) for a in A[:-1]]; R.append(R[0]); G.append([tuple(C+np.array([math.cos(y)*math.sin(a),math.sin(y),math.cos(y)*math.cos(a)])*t) for a,t in zip(A,R)])
        G=np.array(G); G[...,1]=np.maximum(G[...,1],0); return s.grid(G,**k)
# ------------------------------------------------------------------ the light models, sizes as in the fine ones
def l_castle(m):
    def tow(a,c,r,h,rh):
        T_='A' if r>.72 else 'B'; m.lathe(([(r*1.08,0),(r,.4)] if r>.72 else [(r,2.95)])+[(r,h),(r*1.19,h+.13),(r*1.19,h+.42),(r*.95,h+.42)],(a,0,c),8); [m.box((a+r*1.12*math.sin(q),h+.53,c+r*1.12*math.cos(q)),(.22,.26,.22),'d'+('b' if math.cos(q)>-.1 else 'f'),math.degrees(q),den=.7,same=f'm{j}') for j,q in enumerate(np.linspace(0,2*pi,9)[:-1])]; m.lathe([(r*1.04,0),(.01,rh+.02)],(a,h+.36,c),8); m.tube([(a,h+rh+.2,c),(a,h+rh+1.1,c)],[.05,.05],3,w=2,h=4,same='pole')
    m.box((0,1.5,-.6),(5.,3.,2.4)); m.box((0,4.0,-1.6),(3.2,2.,1.6)); [m.box((-2.2+i*.63,3.17,.45),(.36,.36,.3),'bd',den=.8,same='w') for i in(4,0,1,2,3,5,6,7)]; [m.box((-1.35+i*.54,5.15,-.95),(.32,.34,.3),'bd',den=.8,same='x') for i in(3,0,1,2,4,5)]
    tow(-2.7,.1,.78,3.3,1.9); tow(2.7,.1,.78,3.3,1.9); tow(-1.05,-1.9,.70,5.9,2.1); tow(1.05,-1.9,.70,5.9,2.1)
def l_flag(m): m.quad((0,0,0),(.55,.13,0),(.55,.15,0),(0,.32,0),back=True)
def l_house(m,a,h):
    w=a; m.box((0,h/2,0),(w,h,w*.8),'btd'); m.tier([(w*.655,w*.565,h-.01),(w*.655,w*.565,h+w*.11),(.015,.015,h+w*1.33)]); m.lathe([(0,-.12),(.11,0),(0,.12)],(0,h+w*1.32,0),4,w=8,h=4)
def l_clock(m):
    m.box((0,1.9,0),(1.56,3.8,1.36),'btd'); m.box((0,3.85,0),(1.76,.19,1.56),'bd'); m.box((0,4.5,0),(1.62,1.2,1.35),'bd')
    for a in(-1,1): x,y=a*.46,4.95; q=lambda u,v,z:(x+u,y+v,.1+z); A,B_,C_=(-.36,.1),(.36,.1),(a*.30,.86); m.quad(q(*A,.25),q(*B_,.25),q(*C_,.25),q(*C_,.25)); m.quad(q(*B_,.25),q(*B_,-.25),q(*C_,-.25),q(*C_,.25)); m.quad(q(*A,-.25),q(*A,.25),q(*C_,.25),q(*C_,-.25)); m.quad(q(*B_,-.25),q(*A,-.25),q(*C_,-.25),q(*C_,-.25))
def l_peak(m,r,h): m.lathe([(r*(1-t)**.86*1.02,h*t-.05) for t in(.02,.2,.45,.72,1)],n=10,out=1.03,den=.75)
def l_cottage(m,chim=1):
    X,Z,y0,y1,r,ex=1.76,1.32,1.86,3.60,1.68,2.13; m.box((0,1.07,0),(2*X,2.14,2*Z),'btd'); q=lambda s:[(s*X,2.1,s*Z),(s*X,2.1,-s*Z),(s*X,3.46,0),(s*X,3.46,0)]; m.quad(*q(1)); m.quad(*q(-1)); th=.17
    for s in(1,-1):
        A=[(-s*ex,y0,s*r),(s*ex,y0,s*r),(s*ex,y1,0),(-s*ex,y1,0)]; D=[(a,b-th,c) for a,b,c in A]; m.quad(*A); m.quad(D[1],D[0],D[3],D[2],w=8,h=8); s>0 and m.quad(D[0],D[1],A[1],A[0]); m.quad(D[1],D[2],A[2],A[1]); m.quad(D[3],D[0],A[0],A[3])
    if chim: m.box((.95,3.0,-.35),(.54,1.5,.54),'bd'); m.box((.95,3.77,-.35),(.68,.13,.68),'bd'); m.box((.95,3.95,-.35),(.27,.25,.27),'bd')
    else: m.box((0,2.10,1.70),(1.5,.56,.12),'bd')
def l_light(m):
    m.box((0,.17,0),(2.3,.34,2.3),'bd'); m.lathe([(1.0,.34),(.62,4.55)],n=8); m.lathe([(.62,4.5),(.96,4.71),(.96,4.81),(.44,4.81)],n=8); m.lathe([(.49,4.80),(.49,5.54)],n=6); m.lathe([(.67,5.49),(.60,5.66),(.0,6.28)],n=8)
def l_crate(m): m.box((0,.5,0),(1.,1.,.97),'bd')
def l_umbrella(m): m.tube([(0,0,0),(0,2.3,0)],[.055,.055],3,w=2,h=8); f=lambda t:(1.28*math.sin(t*1.38)/math.sin(1.38)+.01,2.47-.72*(1-math.cos(t*1.38))/(1-math.cos(1.38))); m.lathe([f(1.),f(.62),f(.28),(0,2.52)],n=8,out=1.); m.lathe([(0,2.42),(.09,2.5),(0,2.60)],n=4,w=8,h=4)
def l_fence(m): [m.box((x,.56,0),(.26,1.12,.10),'bd',top=(.6,1)) for x in np.arange(4)*.5-.75]; [m.box((0,y,-.09),(2.,.13,.07),'brld') for y in(.36,.76)]
def l_sunflower(m):
    m.tube([(0,0,0),(.05,.9,0),(0,1.95,.03)],[.07,.07,.07],3); [m.quad((s*.02,y,0),(s*.4,y+.25,.17),(s*.85,y+.17,.14),(s*.4,y+.42,.03),back=True) if s>0 else m.quad((s*.85,y+.17,.14),(s*.4,y+.25,.17),(s*.02,y,0),(s*.4,y+.42,.03),back=True) for s,y in((1,.55),(-1,.88))]
    A=np.linspace(0,2*pi,9); c=(0,2.15); f=lambda r,z:[(c[0]-r*math.sin(a),c[1]+r*math.cos(a),z) for a in A]; m.grid([f(.60,.12),f(.27,.22),f(0,.26)]); m.grid([f(0,.02),f(.60,.12)][::1],w=16,h=4)
def l_shroom(m): m.lathe([(.26,0),(.18,.3),(.19,.6)],n=6); m.lathe([(.50,.52),(.665,.62),(.62,.82),(.40,1.04),(0,1.15)],n=8)
def l_tulips(m):
    m.box((0,.20,0),(1.9,.42,.62),'bd'); r=TH.R_(5)
    for i in range(6): x=-.75+i*.3; z=.12*(-1)**i; h=.75+r.random()*.35; m.tube([(x,.4,z),(x+.02,.42+h,z)],[.04,.04],3,w=4,h=6); m.lathe([(.05,0),(.17,.13),(.0,.34)],(x,.36+h,z),4,w=8,h=6)
def l_igloo(m):
    m.lathe([(1.52*math.cos(a),1.55*math.sin(a)) for a in np.radians((0,24,48,70,90))],n=10); A=np.linspace(-1,1,6)*1.62; g=[[(.77*math.sin(a),max(0,.10+.79*math.cos(a)),z) for z in(2.2,1.0)] for a in A]; m.grid([[q[0] for q in g[::1]]][:0] or [[g[i][1] for i in range(6)][::-1],[g[i][0] for i in range(6)][::-1]][::1]) if 0 else m.grid([[g[i][0] for i in range(6)],[g[i][1] for i in range(6)]])
    p=lambda a,z,r=.77:(r*math.sin(a),max(0,.10+(r+.02)*math.cos(a)),z)
    for i in range(5): a,b=A[i],A[i+1]; m.quad(p(a,2.2,.50),p(b,2.2,.50),p(b,2.2),p(a,2.2))
    m.quad((-.52,0,2.17),(.52,0,2.17),(.40,.55,2.17),(-.40,.55,2.17))
def l_snowman(m):
    m.lathe([(.68,.0),(.70,.45),(.56,.98),(.47,1.10),(.52,1.45),(.50,1.86),(.40,2.16),(.27,2.46)],n=8)
    i=len(m.L); m.lathe([(.51,2.42),(.51,2.50),(.33,2.50),(.31,2.97),(0,2.98)],(0,0,0),8); a=math.radians(-6)
    for q in m.L[i:]: P=q['P']-[0,2.42,0]; q['P']=np.stack([P[...,0]*math.cos(a)+P[...,1]*math.sin(a),-P[...,0]*math.sin(a)+P[...,1]*math.cos(a),P[...,2]],-1)+[-.03,2.42,0]
    [m.tube([(s*.42,1.53,0),(s*1.17,2.11,.05)],[.065,.0],3) for s in(-1,1)]; m.tube([(0,2.12,.30),(0,2.17,.76)],[.09,.0],4)
def l_tree(m): m.lathe([(.38,0),(.20,2.2)],n=4,at=.4); m.fit((0,2.95,.08),7,(-62,-24,14,50,90))
def l_bush(m): m.fit((0,.05,.03),7,(0,38,90))
def l_pine(m):
    m.lathe([(.23,0),(.15,.9)],n=4)
    for k in range(5): y=.72+k*.66; R=1.28-k*.215; m.lathe([(R*.98,y-.07),(R*.16+.03 if k<4 else 0,y+.72 if k<4 else y+.98)],n=6,at=k*.5)
def l_dead(m):
    m.tube([(0,-.0,0),(.05,.8,0),(-.05,1.45,0),(-.07,1.56,0)],[.20,.14,.09,0],5)
    for a,b,l in((-1,.9,.9),(1,1.1,.8),(-.6,1.4,.8),(.7,1.45,.9)): m.tube([(0,b,0),(a*.35*l,b+.22,0),(a*.62*l,b+.75,.1)],[.09,.065,.015],3); m.tube([(a*.35*l,b+.22,0),(a*.72*l,b+.30,0)],[.055,.01],3)
def l_shard(m):
    for dx,dz,k,h,q in((0,0,1.5,1.,4),(-.28,.1,1.1,.9,-16),(.30,.12,1.0,.85,20)):
        i=len(m.L); m.lathe([(.15*k,-.12*k),(.20*k,.55*k),(0,1.0*k)],n=5,out=1.01); P=m.L[i]['P']*h; a=math.radians(q); m.L[i]['P']=np.stack([P[...,0]*math.cos(a)+P[...,1]*math.sin(a)+dx,-P[...,0]*math.sin(a)+P[...,1]*math.cos(a),P[...,2]+dz],-1)
def l_rail(m):
    for Q in isle.ropes(isle.span())[1]:
        for x,z in Q: m.box((x,.30,z),(.15,.61,.15),'bd',w=2,h=8)
        for a,b in zip(Q,Q[1:]):
            R=[(a[0],.44,a[1]),((a[0]+b[0])/2,.38,(a[1]+b[1])/2),(b[0],.44,b[1])]; e=.055; m.grid([[(x,y-e,z+e) for x,y,z in R],[(x,y+e,z+e) for x,y,z in R],[(x,y+e,z-e) for x,y,z in R]],w=12,h=4)
def hull(t):
    w=max(.02,(1-abs(t)**2.6)**.6)*(1 if t<0 else .97); rise=.30*t*t*(1.25 if t>0 else .8); return [(t*1.75,y+(.78-y)*.62*abs(t)**3+rise,x*w) for x,y in((0,.02),(.63,.42),(.73,.79))]
def l_boat(m):
    T=(-1,-.72,-.3,.3,.72,1); H=[hull(t) for t in T]; f=lambda p,s:(p[0],p[1],p[2]*s); m.grid([[f(H[i][j],1) for i in range(6)] for j in range(3)]); m.grid([[f(H[5-i][j],-1) for i in range(6)] for j in range(3)]); m.grid([[f(H[i][2],1) for i in range(6)],[f(H[i][2],-1) for i in range(6)]])
    m.tube([(-.05,.5,0),(-.05,4.0,0)],[.08,.06],3)
    def sail(a,b,c,g):
        a,b,c=[np.array(v,float) for v in(a,b,c)]; o=(a+b+c)/3+[0,0,g]
        for p,q in((a,b),(b,c),(c,a)): m.quad(p,q,o,o,back=True)
    sail((.0,1.12,.02),(1.45,1.10,.02),(.0,3.87,.02),.28); sail((-1.65,1.10,.02),(-.10,1.08,.02),(-.10,3.57,.02),.24); m.quad((-.62,3.83,.0),(-.05,3.70,.0),(-.05,3.98,.0),(-.62,3.85,.0),back=True)
def l_whale(m):
    X=[(-1.66,.34,.0),(-1.58,.34,.10),(-1.36,.35,.40),(-.75,.36,.72),(.1,.37,.74),(.85,.42,.47),(1.25,.62,.32),(1.60,1.08,.12),(1.66,1.16,0)]; G=[]
    for x,y,r in X:
        g=[]
        for a in np.linspace(0,2*pi,9):
            o=[]
            for dx in(-.1,0,.1):
                for da in(-.2,0,.2): d=np.array([0,math.cos(a+da),math.sin(a+da)]); h=m.tree.ray_cast(Vector(B(np.array([x+dx,y,0])+d*2.5)),Vector(B(-d)),2.45); h[0] is not None and o.append(2.5-h[3])
            R=float(np.median(o)) if o and r>.12 else r; g.append((x,y+R*math.cos(a),R*math.sin(a)))
        G.append(g)
    m.grid(np.array(G),den=1.9)
    for s in(-1,1): m.quad((1.50,1.0,s*.02),(1.62,1.05,s*.32),(1.74,1.42,s*.58),(1.56,1.40,s*.20),back=True)
LOW={**{f'house{i}':(lambda m,a=a,h=h:l_house(m,a,h)) for i,(_,_,a,h) in enumerate(TOWN)},**{f'peak{i}':(lambda m,r=r,h=h:l_peak(m,r,h)) for i,(r,h,*_) in enumerate(PEAK)},'shack':lambda m:l_cottage(m,0),**{n:l_tree for n in('treeg','treeo','treep')},**{n:l_bush for n in('bushp','bushy')},**{n:l_shard for n in('shardp','shardt','shardv')},'boat0':l_boat,'boat1':l_boat}
for n in 'castle flag clock cottage light crate umbrella fence sunflower shroom tulips igloo snowman pine dead rail whale'.split(): LOW[n]=globals()['l_'+n]
SIZE=dict(castle=.74,cottage=.52,shack=.40,light=.5,crate=.72,umbrella=.52,fence=.45,sunflower=.62,shroom=.62,tulips=.52,igloo=.5,snowman=.62,treeg=.36,treeo=.32,treep=.34,bushp=.45,bushy=.42,pine=.38,dead=.9,shardp=.75,shardt=.75,shardv=.7,boat0=.62,boat1=.62,whale=.55,flag=.74)
GAIN=dict(treeg=1.45,treeo=1.25,treep=1.2,bushp=1.5,bushy=1.5,pine=1.25,dead=1.5); DIM=dict(whale=1e-4,snowman=1e-4,peak0=.02,peak1=.02,peak2=.02,treeg=.018,treeo=.02,treep=.03,bushp=.018,bushy=.018,pine=.012)
def solid(L):
    """all surfaces of these objects, for looking up where they are"""
    V=[];F=[];n=0; D=bpy.context.evaluated_depsgraph_get()
    for o in L:
        e=o.evaluated_get(D); me=e.to_mesh(); me.transform(o.matrix_world); V+=[tuple(v.co) for v in me.vertices]; F+=[[i+n for i in p.vertices] for p in me.polygons]; n+=len(me.vertices); e.to_mesh_clear()
    return BVHTree.FromPolygons(V,F)
def bake(name,spp=24,out=.16,sub=3):
    import time; TI=[time.time()]; tick=lambda:TI.append(time.time()); begin(spp); bpy.context.scene.cycles.max_bounces=3; bpy.context.scene.cycles.use_denoising=False; light(); a=set(bpy.context.scene.collection.objects); FINE[name]((0,0,0),0,1.); bpy.context.view_layer.update(); L=[o for o in bpy.context.scene.collection.objects if o not in a]; tree=solid(L); m=Lo(16*SIZE.get(name,1.)*1.12,tree); tick(); LOW[name](m); tick()
    gc=dict(castle='5c5478',dead='5c5478',shardp='5c5478',shardt='5c5478',shardv='5c5478',igloo='e8f0ff',snowman='e8f0ff',pine='e8f0ff',peak0='e8f0ff',peak1='e8f0ff',peak2='e8f0ff',boat0='4898e8',boat1='4898e8',whale='4898e8',crate='f0c878',umbrella='f0c878',light='f0c878',shack='f0c878').get(name,'f0d0a8' if name[:5] in('house','clock') else '58b83c'); g=obj('g',[(-9,-.01,9),(9,-.01,9),(9,-.01,-9),(-9,-.01,-9)],[(0,1,2,3)],M(gc,.9),False)
    # the pictures side by side on one sheet
    W=128; x=y=hh=0
    for q in sorted([q for q in m.L if q['share'] is None],key=lambda q:-q['h']):
        if x+q['w']>W: y+=hh; x=hh=0
        q['at']=(x,y); x+=q['w']; hh=max(hh,q['h'])
    H=y+hh; V=[];F=[];U=[]
    for q in m.L:
        if q['share'] is not None: continue
        P=q['P']; r,c=P.shape[:2]; n=len(V); I=np.linspace(0,r-1,(r-1)*sub+1); J=np.linspace(0,c-1,(c-1)*sub+1); ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).max(1))]; ln/=ln[-1]; q['v']=ln
        G=np.array([[(lambda i,j,u,v:(P[i,j]*(1-v)+P[i,j+1]*v)*(1-u)+(P[i+1,j]*(1-v)+P[i+1,j+1]*v)*u)(min(int(a),r-2),min(int(b),c-2),a-min(int(a),r-2),b-min(int(b),c-2)) for b in J] for a in I])
        for G_ in(G,): V+=[tuple(p) for p in G_.reshape(-1,3)]
        k=len(J); X,Y=q['at']; vv=np.interp(I,np.arange(r),ln); uv=lambda i,j:((X+j/(k-1)*q['w'])/W,1-(Y+(1-vv[i])*q['h'])/H)
        for i in range(len(I)-1):
            for j in range(k-1): F.append((n+i*k+j,n+i*k+j+1,n+(i+1)*k+j+1,n+(i+1)*k+j)); U+=[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)]
    mt=bpy.data.materials.new('low'); mt.use_nodes=True; im=bpy.data.images.new('b',W*UP,H*UP,alpha=True,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.generated_color=(0,0,0,0); nd=mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image=im; mt.node_tree.nodes.active=nd
    o=obj('low',V,F,mt,False); l=o.data.uv_layers.new(name='u'); l.data.foreach_set('uv',np.array(U,np.float32).ravel()); bpy.context.view_layer.update()
    for q in bpy.context.scene.objects: q.select_set(q in L)
    o.select_set(True); bpy.context.view_layer.objects.active=o; b=bpy.context.scene.render.bake; b.use_selected_to_active=True; b.cage_extrusion=dict(peak0=.3,peak1=.45,peak2=.3,pine=.30,snowman=.09,tulips=.05,rail=.05,flag=.05).get(name,out); b.max_ray_distance=0; b.margin=0; b.use_clear=True; tick(); bpy.ops.object.bake(type='COMBINED'); tick()
    A=np.array(im.pixels[:],np.float32).reshape(H*UP,W*UP,4)[::-1]; ok=A[...,3]>.01; hit=ok&(A[...,:3].max(-1)>DIM.get(name,.004)); used=np.zeros((H*UP,W*UP),bool)
    for q in m.L:
        if q['share'] is None: X,Y=q['at']; used[Y*UP:(Y+q['h'])*UP,X*UP:(X+q['w'])*UP]=1
    i=edt(~hit,return_distances=False,return_indices=True) if hit.any() else None; C=A[i[0],i[1],:3]
    for q in m.L:                                                       # a dot that missed takes the colour of its neighbour in the same picture
        if q['share'] is None:
            X,Y=q['at']; s_=(slice(Y*UP,(Y+q['h'])*UP),slice(X*UP,(X+q['w'])*UP)); h_=hit[s_]
            if h_.any(): i=edt(~h_,return_distances=False,return_indices=True); C[s_]=A[s_][i[0],i[1],:3]
    C=C.reshape(H,UP,W,UP,3).mean((1,3))*GAIN.get(name,1.); C=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-9)**(1/2.4)-.055); R=[]
    for q in m.L:
        if q['share'] is None: X,Y=q['at']; R.append(dict(P=q['P'],v=q['v'],img=np.clip(C[Y:Y+q['h'],X:X+q['w']],0,1)))
        else: R.append(dict(P=q['P'],v=m.L[q['share']]['v'],img=None,share=q['share']))
    print(name,sum((q['P'].shape[0]-1)*(q['P'].shape[1]-1) for q in m.L),'faces',W,H,'missed %.3f'%(1-hit[used].mean()),*['%.1f'%(b-a) for a,b in zip(TI,TI[1:])],flush=True); return R
if __name__=='__main__':
    isle.plan(); out=sys.argv[1]; R={}
    for n in sys.argv[2:] or LOW: R[n]=bake(n,int(os.environ.get('SPP','32'))); pickle.dump(R,open(out,'wb'))
