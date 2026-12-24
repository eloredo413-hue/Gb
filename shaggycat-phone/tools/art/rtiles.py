"""What one walks on in the modern version: python rtiles.py out_dir dots job...  job: fill1 lip1 top1 small1. Every picture comes twice: its colour in even light (.png), for the game's own sun shines on it, and the slopes of its surface (.npy). One block is 16 dots; dots: pixels a dot"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from real import *
import real as RE, importlib.util as IU
q_=IU.spec_from_file_location('tiles_s3',os.path.join(os.path.dirname(os.path.abspath(__file__)),'tiles.py')); TI=IU.module_from_spec(q_); q_.loader.exec_module(TI); packed=TI.packed
import numpy as np
from PIL import Image
OUTD=['.']; KK=[16]; W4=(-4,4)
def start(t,spp=0):
    T_[:]=[t if t<6 else 0,0]; begin(int(os.environ.get('SPP','32'))); sc=bpy.context.scene; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0; sc.view_settings.look='None'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.; sc.cycles.max_bounces=3; bpy.context.view_layer.use_pass_normal=True
def picture(x0,y0,w,h,name,ex=0,ey=0):
    """w x h dots from the left lower corner x0 y0 (blocks), plus ex, ey more that are laid softly over the beginning, so that it goes on without a seam"""
    import OpenEXR
    k=KK[0]; c=bpy.context.scene.camera; c and bpy.data.objects.remove(c); W_,H_=w+ex,h+ey; camera(x0+W_/32,y0+H_/32,W_/16,0); sc=bpy.context.scene; r=sc.render; r.resolution_x=W_*k; r.resolution_y=H_*k; r.resolution_percentage=100; i=r.image_settings
    try: i.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32'; p=f'{OUTD[0]}/{name}_{os.getpid()}.exr'; r.filepath=p; bpy.ops.render.render(write_still=True); f=OpenEXR.File(p); ch={}
    for part in f.parts:
        for n,q in part.channels.items(): ch[n]=np.asarray(q.pixels,float)
    os.remove(p); g=lambda s:next((v for n,v in ch.items() if n.endswith(s)),None)
    def layer(s):
        for n,v in ch.items():
            if n.endswith(s): return v if v.ndim==3 else np.stack([ch[n[:-1]+q] for q in(n[-1],)],-1)
    keys=list(ch); C=next((ch[n] for n in keys if n.endswith('Combined') or n.endswith('Combined.RGBA')),None); N=next((ch[n] for n in keys if 'Normal' in n and ch[n].ndim==3),None)
    if C is None: C=np.stack([ch[next(n for n in keys if n.endswith('Combined.'+q))] for q in 'RGBA'],-1)
    if N is None: N=np.stack([ch[next(n for n in keys if n.endswith('Normal.'+q))] for q in 'XYZ'],-1)
    a=np.clip(C[...,3:],0,1); rgb=np.clip(C[...,:3]/np.maximum(a,1e-3),0,1); s=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055); f_=np.maximum(-N[...,1],.12); S=np.stack([N[...,0]/f_,N[...,2]/f_],-1); S=np.clip(np.where(a>.02,S,0),-2.2,2.2)
    Q=np.concatenate([s*a,a,S],-1)
    if ey: n=ey*k; m=np.linspace(0,1,n)[:,None,None]; m=m*m*(3-2*m); Q[-n:]=Q[-n:]*(1-m)+Q[:n]*m; Q=Q[n:]                # rows from above: the surplus is at the top
    if ex: n=ex*k; m=np.linspace(0,1,n)[None,:,None]; m=m*m*(3-2*m); Q[:,:n]=Q[:,:n]*m+Q[:,-n:]*(1-m); Q=Q[:,:-n]
    a=Q[...,3:4]; Image.fromarray(np.uint8(np.clip(np.concatenate([Q[...,:3]/np.maximum(a,1e-3),a],-1),0,1)*255+.5)).save(f'{OUTD[0]}/{name}.png'); np.save(f'{OUTD[0]}/{name}.npy',np.float16(Q[...,4:]))
# ------------------------------------------------------------------ stuff
def flat(name,col,rough=.9): g=G(name); g.set(col=col,rough=rough,spec=.1); MATS[name,]=g.m; return g.m
def soil():
    if ('soil',) in MATS: return MATS['soil',]
    g=G('soil'); q=g.noise(1.3,14,.70); f=g.noise(9.,12,.75); c=g.mix((.44,.31,.20),(.22,.145,.09),g.map(q,.36,.64)); c=g.mix(c,(.55,.42,.29),g.map(f,.55,.72,0,.7)); c=g.mix(c,(.13,.085,.055),g.map(g.noise(3.4,9,.7),.55,.70,0,.8)); g.set(col=c,rough=.95,spec=.1,nor=g.bump(f,.9,.07,g.bump(q,1.,.22))); MATS['soil',]=g.m; return g.m
def stone(name,a,b,moss=0,scale=1.6,wet=0,vein=0,crack=.55):
    if (name,) in MATS: return MATS[name,]
    g=G(name); R=g.random(); q=g.noise(scale,13,.64,None,.5); f=g.noise(24.,10,.75); c=g.mix(a,b,g.map(q,.32,.70)); c=g.mix(c,tuple(min(1,v*1.30+.03) for v in rgb(a)),g.map(R,0,1,0,.55)); c=g.mix(c,tuple(v*.45 for v in rgb(b)),g.map(g.math('ABSOLUTE',g.math('SUBTRACT',g.noise(scale*.8,10,.6,None,1.),.5)),0.,.022,crack,0.)); c=g.mix(c,tuple(min(1,v*1.2) for v in rgb(a)),g.map(f,.56,.72,0,.5))
    if vein: c=g.mix(c,vein,g.map(g.math('ABSOLUTE',g.math('SUBTRACT',g.noise(scale*.6,12,.62,None,1.6),.5)),0.,.030,.85,0.))
    if moss: c=g.mix(c,g.mix((.30,.38,.12),(.16,.23,.07),g.noise(7.,8)),g.map(g.math('ADD',g.noise(1.1,9,.68),g.math('MULTIPLY',g.up(),.10)),.60-.08*moss,.72-.08*moss))
    g.set(col=c,rough=.88,spec=.25,nor=g.bump(f,.55,.035,g.bump(q,.9,.14))); MATS[name,]=g.m; return g.m
def timber(name,a,b,sx=1.,grey=0.):
    """boards: long grain along x, knots, cracks, weather"""
    if (name,) in MATS: return MATS[name,]
    g=G(name); R=g.random(); v=g.n('CombineXYZ'); [g.link(R,v.inputs[i]) for i in range(3)]; ad=g.n('VectorMath',operation='MULTIPLY_ADD'); g.link(v.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=(37.,19.,53.); g.link(g.pos,ad.inputs[2]); p=ad.outputs[0]; st=(.8*sx,7.,7.); w=g.noise(1.0,4,.5,(.5*sx,1.6,1.6),0,p); r=g.math('FRACT',g.math('MULTIPLY',g.math('ADD',w,g.math('MULTIPLY',g.noise(1.2,8,.6,st,0,p),.25)),9.)); r=g.map(g.math('ABSOLUTE',g.math('SUBTRACT',r,.5)),0,.5); f=g.noise(3.,12,.72,(.6*sx,14.,14.),0,p)
    c=g.mix(a,b,g.math('MULTIPLY',r,.75)); c=g.mix(c,tuple(q*.55 for q in rgb(b)),g.map(f,.55,.74,0,.85)); c=g.mix(c,tuple(min(1,q*1.35) for q in rgb(a)),g.map(R,0,1,0,.45)); 
    if grey: c=g.mix(c,(.58,.56,.52),g.map(g.noise(1.4,9,.62,(.6,2.,2.),0,p),.40,.66,0,grey))
    g.set(col=c,rough=.75,spec=.3,nor=g.bump(f,.7,.03,g.bump(r,.25,.02))); MATS[name,]=g.m; return g.m
def wool(name,a,b=None,sc=1.):
    if (name,) in MATS: return MATS[name,]
    g=G(name); w=g.noise(34.*sc,6,.7); q=g.noise(2.2,8,.6); c=g.mix(a,b or tuple(v*.62 for v in rgb(a)),g.map(q,.38,.70)); c=g.mix(c,tuple(min(1,v*1.35+.03) for v in rgb(a)),g.map(w,.52,.68,0,.6)); c=g.mix(c,tuple(v*.45 for v in rgb(a)),g.map(w,.46,.34,0,.7)); g.set(col=c,rough=.95,spec=.05,nor=g.bump(w,.9,.05)); MATS[name,]=g.m; return g.m
def iron(name='iron',c=(.24,.23,.23),r=(.36,.20,.12)):
    if (name,) in MATS: return MATS[name,]
    g=G(name); q=g.mix(c,r,g.map(g.noise(4.,10,.7),.45,.66)); g.set(col=q,rough=.7,spec=.4,nor=g.bump(g.noise(14.,8,.7),.4,.03)); MATS[name,]=g.m; return g.m
def brass(name='brass'):
    if (name,) in MATS: return MATS[name,]
    g=G(name); q=g.mix((.80,.62,.28),(.46,.32,.13),g.map(g.noise(5.,9,.65),.45,.72)); g.set(col=q,rough=.5,spec=.6,nor=g.bump(g.noise(10.,6),.12,.02)); MATS[name,]=g.m; return g.m
def lump(P,F,seed,m,amp=.10,fr=1.5):
    """a stone: a ball with an uneven skin"""
    for o_ in(): pass
def rocks(n,m,seed,rs,z=-.05,flat_=.55,fam=6,X=4.,Y=4.,keep=None):
    """stones that lie half in the earth, no two over one another; they go on at all sides"""
    from kit import noise as kn
    r=np.random.RandomState(seed); SH=[]
    g_=(1+5**.5)/2; d=np.array([(-1,g_,0),(1,g_,0),(-1,-g_,0),(1,-g_,0),(0,-1,g_),(0,1,g_),(0,-1,-g_),(0,1,-g_),(g_,0,-1),(g_,0,1),(-g_,0,-1),(-g_,0,1)]); d/=np.linalg.norm(d,axis=1,keepdims=True); F=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    for _ in range(3): e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel().reshape(3,-1)+len(d); q=d[u].sum(1); d=np.concatenate([d,q/np.linalg.norm(q,axis=1,keepdims=True)]); F=np.concatenate([np.stack(k,1) for k in((F[:,0],i[0],i[2]),(F[:,1],i[1],i[0]),(F[:,2],i[2],i[1]),(i[0],i[1],i[2]))])
    F=[tuple(int(v) for v in f) for f in F]
    for f in range(fam*len(m)): q=np.random.RandomState(f+77); e=np.sign(d)*np.abs(d)**.82*(1+sum(h*np.sin(d@q.normal(0,k,3)+q.uniform(0,6.28)) for h,k in((.10,1.6),(.09,2.2),(.05,3.6),(.035,6.),(.018,11.))))[:,None]; o=obj(f'ro{seed}_{f}',[tuple(p) for p in e],F,m[f%len(m)]); SH.append(o)
    L=[]; t=0
    while len(L)<n and t<n*60:
        t+=1; x,y=r.uniform(0,X),r.uniform(0,Y); s=rs[0]+(rs[1]-rs[0])*r.uniform()**2.2*(1-.55*len(L)/n); 
        if keep and not keep(x,y,s): continue
        if all(math.hypot((x-a+X/2)%X-X/2,(y-b+Y/2)%Y-Y/2)>(s+c)*.86 for a,b,c in L): L.append((x,y,s))
    for i,(x,y,s) in enumerate(L):
        o=SH[r.randint(len(SH))]; R=Matrix.Rotation(r.uniform(-.7,.7),4,'Y')@Matrix.Rotation(r.uniform(-.4,.4),4,'X'); Sx=Matrix.Diagonal((s*r.uniform(.95,1.25),s*flat_,s*r.uniform(.68,.92),1))
        for a in(-X,0,X):
            for b in(-Y,0,Y):
                if -s*1.3<x+a<X+.6+s*1.3 and -s*1.3<y+b<Y+.6+s*1.3: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=Matrix.Translation(B((x+a,y+b,z)))@R@Sx
    for o in SH: o.matrix_world=Matrix.Translation((0,0,-500)); bpy.context.scene.collection.objects.unlink(o)
    return L
def sheet(f,m,x0=-.6,x1=5.2,y0=-.6,y1=5.2,n=220,name='wide'):
    """a surface z=f(x,y) that faces us"""
    X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,n)); Z=f(X,Y); V=np.stack([X,Y,Z],-1).reshape(-1,3); F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]; o=obj(name,[tuple(p) for p in V],F,m); o.name=name; return o
def wave4(seed,k=5,p=1.3,X=4.,Y=4.):
    r=np.random.RandomState(seed); L=[(a,b,r.uniform(0,6.28),1/math.hypot(a,b)**p) for a in range(-k,k+1) for b in range(0,k+1) if a or b]; s=sum(q[3]**2 for q in L)**.5
    return lambda x,y:sum(w*np.cos(2*math.pi*(a*x/X+b*y/Y)+f) for a,b,f,w in L)/s
def blades(name='bl',a=(.42,.54,.15),b=(.24,.36,.08)): return leafmat(name,a,b,.35,.5)
def bloom_(x,y,z,c,s,up=1):
    """a small flower with five broad, round petals. up=1: seen from above on the ground, 0: it looks at us (our y is the height)"""
    r=np.random.RandomState(int(x*90+y*31)%997); n=5; t0=r.uniform(0,6.28); R0=.135*s; z+=.17; e=rgb(c)
    for i in range(n):
        a=t0+i*6.283/n; V=[];F=[]; o=0; w=.069*s; q_=(1.,.86,.95,.82,.90)[i]
        for t_,q in((0,.30),(.22,.72),(.48,1.),(.72,.96),(.90,.66),(1.,.22)):
            for k in(-1,-.5,0,.5,1): X=k*w*q; Y=R0*(.10+.90*t_); V.append((x+X*math.cos(a)+Y*math.sin(a),y-X*math.sin(a)+Y*math.cos(a),z+.05*s+(i%2)*.006+.05*s*t_*(1-.4*t_)+.016*s*k*k*q))
        F=[(j*5+k,j*5+k+1,j*5+k+6,j*5+k+5) for j in range(5) for k in range(4)]; C=[tuple(min(1.,v*q_*(.62+.42*(k_//5)/5.)*(1-.13*(k_%5==2))) for v in e) for k_ in range(30)]; m=G('petv'); m.set(col=m.n('VertexColor',layer_name='Col').outputs['Color'],rough=.6,spec=.2); obj('bl_',V,F,m.m,True,np.array(C))
    ball((x,y,z+.062*s),(.040*s,.040*s,.030*s),mat('stamb','f0c030',.8),12)
# ------------------------------------------------------------------ fronts
def fill(t):
    start(t); E=8
    if t==1:
        w=wave4(3); sheet(lambda x,y:-.10+.085*w(x,y),soil()); m=[stone('st%d'%i,a,b) for i,(a,b) in enumerate((((.56,.50,.42),(.36,.31,.26)),((.50,.42,.33),(.32,.25,.19)),((.60,.57,.52),(.42,.39,.36))))]; rocks(30,m,5,(.10,.36),-.14); rocks(140,m,8,(.022,.075),-.05)
    elif t==0:
        w=timber('pan',(.46,.27,.15),(.27,.145,.075)); q=timber('pan2',(.52,.31,.17),(.31,.17,.09)); E=0; b=brass()
        for i in range(-1,3):
            for j in range(-1,3):
                x,y=i*2+1,j*2+1; box((x,y,-.62),(2.0,2.0,.4),w,0); box((x,y,-.34),(1.44,1.44,.30),q,.13,seg=6); [box((x+a_,y+b_,-.30-(.02 if a_ else 0)),((2.0 if b_ else .27),(.27 if b_ else 2.0),.36),w,.035,seg=3) for a_,b_ in((-.865,0),(.865,0),(0,-.865),(0,.865))]; [box((x+a_*.70,y+b_*.70,-.22),((1.46 if b_ else .055),(.055 if b_ else 1.46),.12),w,.025,seg=4) for a_,b_ in((-1,0),(1,0),(0,-1),(0,1))]
                [ball((x+a_*.62,y+b_*.62-.02,-.17),(rx*.62,ry*.62,.035),b,20,roll=-a_*70) for a_,b_,rx,ry in((0,-.16,.24,.19),(-.30,.10,.085,.12),(-.11,.24,.09,.13),(.11,.24,.09,.13),(.30,.10,.085,.12))]
    elif t==2:
        box((2,2,-.42),(9,9,.4),stone('mor',(.52,.46,.38),(.38,.33,.27)),0); m=[stone(f'as{i}',a,b) for i,(a,b) in enumerate((((.74,.62,.45),(.54,.42,.29)),((.68,.54,.38),(.48,.36,.25)),((.78,.69,.54),(.58,.48,.35))))]; r=R_(4)
        for j in range(-1,6):
            X=0; J=j%4
            for w,h2 in([(1.5,0),(1.,1),(1.5,0)] if J%2 else [(1.,1),(1.6,0),(1.4,0)]):
                x=X+w/2+(J%2)*.7; X+=w
                for o in W4+(0,):
                    if h2: [box((x+o,j+.25+.5*e,-.32+.02*((j+e)%2)),(w-.05,.45,.44),m[(J+e*2+int(w*2))%3],.055,seg=5) for e in(0,1)]
                    else: box((x+o,j+.5,-.31+.02*(J%3)),(w-.05,.95,.5),m[(J*2+int(X*2))%3],.07,seg=6)
    elif t==3:
        box((2,2,-.6),(9,9,.4),stone('mor3',(.34,.34,.31),(.20,.21,.19)),0); m=[stone(f'gr{i}',a,b,moss=.35) for i,(a,b) in enumerate((((.56,.57,.57),(.37,.38,.39)),((.50,.50,.48),(.33,.33,.32)),((.62,.60,.56),(.44,.42,.39))))]
        for i,c in enumerate(packed(20,11,sx=1.5)): pebble2(c,.035,m[i%3],i)
        s=stone('barn',(.80,.78,.72),(.60,.57,.50)); r=R_(3); 
        for cx,cy in((.6,.5),(3.1,2.6),(1.9,1.6)): [lathe([(.040*q,0),(.028*q,.05*q),(.018*q,.055*q),(.010*q,.03*q)],s,(cx+r.gauss(0,.18),cy+r.gauss(0,.13),-.10),10,pitch=90) for q in [r.uniform(.6,1.3) for _ in range(26)]]
        o='c8683c'; g=stone('star',(.74,.38,.20),(.55,.24,.12)); x,y=2.95,1.35; [tube([(x,y,.0),(x+.09*math.sin(a),y+.09*math.cos(a),.005),(x+.19*math.sin(a+.12),y+.19*math.cos(a+.12),-.02)],[.050,.038,.012],g,12) for a in np.linspace(.2,6.4832,5,False)]
    elif t==4:
        box((2,2,-.62),(9,9,.4),stone('mor4',(.20,.18,.17),(.12,.11,.10)),0); m=[stone(f'ce{i}x',a,b,moss=.12) for i,(a,b) in enumerate((((.42,.38,.36),(.26,.23,.22)),((.37,.35,.35),(.22,.21,.22)),((.46,.41,.36),(.30,.26,.22))))]
        for i,c in enumerate(packed(15,5,sx=1.55)): pebble2(c,.045,m[i%3],i+40)
    elif t==5:
        box((2,2,-.62),(9,9,.4),stone('mor5',(.62,.70,.78),(.36,.44,.54)),0); m=[stone(f'ic{i}x',a,b) for i,(a,b) in enumerate((((.52,.56,.62),(.34,.38,.44)),((.58,.63,.70),(.40,.45,.52)),((.46,.50,.56),(.30,.33,.40))))]
        for i,c in enumerate(packed(21,9,sx=1.2)): pebble2(c,.04,m[i%3],i+80)
        g=G('frost'); a=g.math('MULTIPLY',g.map(g.up(),.10,.75),g.map(g.noise(3.,10,.7),.36,.60)); g.set(col=(.93,.96,1.),rough=.8,spec=.2); g.I['Alpha'].default_value=1.; g.link(a,g.I['Alpha']); MATS['frost',]=g.m
        for o in list(bpy.context.scene.collection.objects):
            if o.name.startswith('pb'): q=o.copy(); q.data=o.data.copy(); q.data.materials.clear(); q.data.materials.append(g.m); bpy.context.scene.collection.objects.link(q); q.location.y-=.012; q.location.z+=.006
    else:
        E=0; box((2,2,-.42),(9,9,.4),brass('br6'),0); A=stone('mw',(.88,.86,.83),(.76,.73,.71),vein=(.42,.38,.40),scale=.9); D=stone('md',(.17,.11,.17),(.08,.05,.09),vein=(.62,.52,.42),scale=.9)
        for m in(A,D): n=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(n.inputs['Normal'].links)]
        for i in range(-1,5):
            for j in range(-1,5): box((i+.5,j+.5,-.3),(.955,.955,.5),A if (i+j)%2 else D,.03,seg=4)
    bpy.context.view_layer.update(); 
    if t not in(0,1,2,6): TI.BL.again(Y=W4)      # the stones in the soil went round by themselves
    picture(0,0,64,64,f'fill{t}',E,E)
def pebble2(c,gap,m,i):
    """a wall stone: its outline from the packing, its face uneven"""
    m0=c.mean(0); d=np.linalg.norm(c-m0,axis=1,keepdims=True); c=m0+(c-m0)*np.clip(1-gap/np.maximum(d,.05),.2,1); r=np.random.RandomState(i)
    for _ in range(3): n=np.roll(c,-1,0); c=np.stack([c*.80+n*.20,c*.20+n*.80],1).reshape(-1,2)
    n=np.roll(c,-1,0); c=np.concatenate([c+(n-c)*q for q in np.linspace(0,1,10,endpoint=False)])
    a=np.arctan2(c[:,1]-m0[1],c[:,0]-m0[0]); o=np.argsort(a); n=72; T=np.linspace(-math.pi,math.pi,n,endpoint=False); R=np.interp(T,a[o],np.linalg.norm(c-m0,axis=1)[o],period=2*math.pi); R*=1+.03*np.sin(T*5+i)+.02*np.sin(T*11+i*3); V=[];F=[]; prof=[(1.,-.30),(1.,-.06),(.985,-.005),(.95,.045),(.88,.085),(.76,.105),(.58,.115),(.36,.12),(.16,.12)]; w=[r.uniform(0,6.28) for _ in range(4)]; tl=r.uniform(-.05,.05,2)
    for q,z in prof:
        for k in range(n): x,y=math.cos(T[k])*R[k]*q,math.sin(T[k])*R[k]*q; V.append((m0[0]+x,m0[1]+y,-.24+z+(.030*math.sin(x*4+w[0])*math.sin(y*5+w[1])+.018*math.sin(x*9+w[2]+y*7)+tl[0]*x+tl[1]*y)*(1 if z>0 else 0)))
    for j in range(len(prof)-1): F+=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n)]
    F.append(tuple((len(prof)-1)*n+k for k in range(n))); o=obj(f'pb{i}',V,F,m,sub=1); return o
# ------------------------------------------------------------------ tops, seen from above: up in the picture is away from us
def grassy(P,R,S,name='bl',**k): m=blades(name,**k); r=np.random.RandomState(len(P)); j=r.randint(0,4,len(P)); [many(twig('grass',m,i+1),P[j==i],R[j==i],S[j==i],name='wide') for i in range(4)]
def round4(P,R,S,X=4.,Y=None):
    A=[(P+np.array([a,b,0.]),R,S) for a in(-X,0,X) for b in((-Y,0,Y) if Y else (0,))]; P=np.concatenate([a[0] for a in A]); R=np.concatenate([a[1] for a in A]); S=np.concatenate([a[2] for a in A]); k=(P[:,0]>-.8)&(P[:,0]<5.4)&((P[:,1]>-.8)&(P[:,1]<5.4) if Y else True); return P[k],R[k],S[k]
def top(t):
    start(t); E=8; r=np.random.RandomState(t+3)
    if t==1:
        w=wave4(9); sheet(lambda x,y:-.05+.05*w(x,y),flat('under',(.20,.27,.08))); n=5200; P=np.stack([r.uniform(0,4,n),r.uniform(0,4,n),np.zeros(n)],1); P[:,2]=-.05+.05*w(P[:,0],P[:,1]); R=np.stack([math.pi/2+r.normal(0,.34,n)-.25,r.normal(0,.30,n),r.uniform(-3.1,3.1,n)*0],1); grassy(*round4(P,R,r.uniform(.65,1.15,n)*.85,Y=4.)); 
        for x,y,c in((.8,3.2,'f4f4f0'),(2.4,1.2,'f0d048'),(3.4,2.9,'e890b0'),(1.5,.5,'f4f4f0')): bloom_(x,y,.24,c,1.0,1)
    elif t in(0,6):
        E=0; from PIL import Image as I_; n=512; Y,X=np.mgrid[0:n,0:n]/n*4; c=np.zeros((n,n,3)); 
        if t==0:
            navy,red,cream,gold=[np.array(rgb(q)) for q in('1c2c48','7c1c22','d8c8a4','b08838')]; c[:]=red; u,v=(X%2)-1,(Y%2)-1; d=np.abs(u)+np.abs(v)*.8; c[d<.80]=cream; c[d<.74]=navy; c[d<.50]=gold; c[d<.45]=red; k=np.hypot(u,v); a=np.arctan2(v,u); c[k<.26+.06*np.cos(a*8)]=cream; c[k<.18+.04*np.cos(a*8)]=navy; c[k<.07]=gold; e=np.abs(((X+1)%2)-1)+np.abs(((Y+1)%2)-1)*.8; c[e<.34]=navy; c[e<.28]=cream; c[e<.20]=red; q=((np.floor(X*8)+np.floor(Y*8))%2>0)&(d>.86)&(e>.40)&(np.hypot((X*4)%1-.5,(Y*4)%1-.5)<.20); c[q]=gold
        else: c[:]=rgb('8c1424'); q=np.hypot((X*1.%1)-.5,(Y*1.%1)-.5); a=np.arctan2((Y%1)-.5,(X%1)-.5); c[q<.20+.05*np.cos(a*4)]=rgb('a88430'); c[q<.15+.04*np.cos(a*4)]=rgb('8c1424'); c[q<.05]=rgb('a88430')
        im=bpy.data.images.new('rug',n,n); im.pixels.foreach_set(np.concatenate([c[::-1],np.ones((n,n,1))],-1).astype(np.float32).ravel()); g=G('rug'); it=g.n('TexImage',image=im,interpolation='Cubic'); v=g.n('VectorMath',operation='MULTIPLY'); g.link(g.pos,v.inputs[0]); v.inputs[1].default_value=(.25,0,.25); sp=g.n('SeparateXYZ'); g.link(v.outputs[0],sp.inputs[0]); cb=g.n('CombineXYZ'); jit=g.noise(20.,3,.6); g.link(g.math('ADD',sp.outputs[0],g.math('MULTIPLY',g.math('SUBTRACT',jit,.5),.012)),cb.inputs[0]); g.link(g.math('ADD',sp.outputs[2],g.math('MULTIPLY',g.math('SUBTRACT',g.noise(23.,3,.6),.5),.012)),cb.inputs[1]); g.link(cb.outputs[0],it.inputs[0]); w=g.noise(40.,5,.7); c_=g.mix(it.outputs[0],(.02,.02,.02),g.map(w,.50,.34,0,.6)); c_=g.mix(c_,(.9,.86,.8),g.map(w,.56,.74,0,.16)); c_=g.mix(c_,(.10,.07,.05),g.map(g.noise(1.4,8,.6),.55,.80,0,.35)); g.set(col=c_,rough=.95,spec=.05,nor=g.bump(w,.9,.045)); MATS['rug',]=g.m; box((2,2,-.3),(9,9,.3),g.m,0); E=8
    elif t==2:
        m=[RE.mat(f'rt{i}',c) for i,c in enumerate(('c86844','b85c3c','d07c50','a85038'))]; box((2,2,-.5),(9,9,.2),m[3],0); q=R_(5)
        for j in range(-1,6):
            for i in range(-1,11): x=(i+.5)*.5; y=j*1.; o=tube([(x,y+1.12,-.20),(x,y-.02,-.02)],[.200,.235],m[(i%8*5+j%4*3)%4],24); tube([(x+.25,y+1.1,-.36),(x+.25,y-.02,-.24)],[.22,.22],m[(i%8*3+j%4*7+1)%4],16)
    elif t==3:
        w=[timber(f'dk{i}',(.52,.43,.33),(.33,.25,.18),1.,.55) for i in range(3)]; k=iron()
        for i in range(-2,11): y=(i+.5)*.5; L_=[-4,-1.4,.6+(i%2),2.6,4.6+(i%2),6.6]; [ (box(((a+b)/2,y,-.2),(b-a-.03,.465,.3),w[(i%8+q)%3],.03,seg=4),[ball((a+.12,y+s*.13,-.045),(.028,.028,.012),k,10) for s in(-1,1)]) for q,(a,b) in enumerate(zip(L_[:-1],L_[1:]))]
        box((2,2,-.62),(9,9,.3),stone('undk',(.10,.085,.07),(.06,.05,.04)),0); E=8
    elif t==4:
        m=[stone(f'fl{i}',a,b,moss=.10) for i,(a,b) in enumerate((((.50,.46,.43),(.33,.30,.28)),((.45,.43,.42),(.29,.28,.28)),((.54,.49,.43),(.37,.33,.28))))]; sheet(lambda x,y:-.29+0*x,stone('jo',(.24,.21,.18),(.14,.12,.10),moss=.6),n=8)
        for i,c in enumerate(packed(9,17,sx=1.1)): pebble2(c,.030,m[i%3],i+120)
    elif t==5:
        w=wave4(5,6,1.1); g=G('snowt'); q=g.noise(1.2,6); g.set(col=g.mix((.94,.96,.99),(.86,.90,.97),g.map(q,.35,.7)),rough=.6,spec=.3,nor=g.bump(g.noise(60.,6,.8),.35,.02,g.bump(g.noise(7.,8,.6),.35,.04))); MATS['snowt',]=g.m; sheet(lambda x,y:.055*w(x,y),g.m)
    bpy.context.view_layer.update()
    if t==4: TI.BL.again(Y=W4)
    picture(0,0,64,64,f'top{t}',E,E)
# ------------------------------------------------------------------ edges: 8 dots above the line one walks on, 24 below
def lip(t):
    start(t); r=np.random.RandomState(t+20); P1=lambda x,k,a=1.:sum(np.sin(2*math.pi*(j+1)*x/4+k*j*2.1)/(j+1)**.8 for j in range(4))*a
    if t==1:
        deep_=lambda x:.20+.13*(.5+.5*np.sin(x*math.pi*2+.6*np.sin(x*math.pi*.5)))+.05*np.sin(x*math.pi*1.5+1); L=[]
        for i in range(32):
            x=i/8; d=float(deep_(x)); 
            for o in(-4,0,4): L+=[(x+o,.80,-.05,(.22,.17,.34)),(x+o,.80-d*.5,.20,(.13,.13+d*.42,.13))]
        blob([a for a in L if -.7<a[0]<4.9],flat('cap',(.21,.27,.08)),.05,th=.42).name='wide'; n=2600; x=r.uniform(0,4,n); u=r.uniform(0,1,n); d=deep_(x); a=np.where(u<.40,r.normal(.10,.28,n),r.uniform(.6,2.3,n)); k=np.clip((a-.4)/1.7,0,1); y=np.where(u<.40,.93,.93-k*(d+.16)); z=np.where(u<.40,r.uniform(-.30,.24,n),.20+.14*np.sin(np.clip(k,0,1)*math.pi)); P=np.stack([x,y,z],1); R=np.stack([a,r.normal(0,.25,n),0*a],1); grassy(*round4(P,R,np.where(u<.40,r.uniform(.8,1.45,n),r.uniform(.6,1.05,n)))); 
        for x,y_,c,s in((.42,.70,'f4f4f0',.92),(1.36,.56,'e890b0',.78),(2.62,.74,'f0d048',.76),(3.38,.60,'b8a0f0',.86)): 
            for o in W4+(0,): bloom_(x+o,y_,.46,c,s,1)
    elif t==0:
        c=wool('ru',(.42,.10,.12)); b=wool('ru2',(.13,.18,.29)); f=wool('fr0',(.80,.72,.55),(.60,.50,.34),2.); box((2,.78,-.30),(12,.42,1.3),c,.14,seg=6); box((2,.655,.352),(12,.12,.012),b,.004); [box((i*.25+.125-.5,.655,.360),(.075,.075,.006),f,.002,roll=45) for i in range(-2,22)]; box((2,.722,.352),(12,.022,.018),f,.004); box((2,.588,.352),(12,.022,.018),f,.004)
        for i in range(-3,51):
            x=(i+.5)/12+r.uniform(-.008,.008) if 0<=i<48 else (i+.5)/12; [tube([(x+q*.006,.56,.30),(x+q*.016,.46,.335+.01*abs(q)),(x+q*.030+.01*math.sin(i*2.4),.32+.02*math.sin(i*1.7),.33)],[.012,.011,.006],f,6) for q in(-2,-1,0,1,2)]; ball((x,.535,.32),(.030,.024,.028),f,10)
    elif t==2:
        m=[RE.mat(f'rt{i}',c) for i,c in enumerate(('c86844','b85c3c','d07c50','a85038'))]; box((2,.56,-.45),(12,.26,1.2),stone('eav',(.66,.55,.42),(.46,.36,.26)),.04)
        for i in range(-1,10): x=(i+.5)*.5; lathe([(.240,-1.),(.240,-.015),(.232,.0),(.205,.0),(.198,-.012),(.198,-.10)],m[(i%8*3)%4],(x,.755,.42),40,pitch=84); lathe([(.215,-.055),(.10,-.050),(.002,-.045)],stone('mort',(.62,.56,.48),(.46,.40,.33)),(x,.755,.42),32,pitch=84); lathe([(.185,-1.),(.185,-.012),(.178,.0),(.158,.0),(.152,-.012),(.152,-.10)],m[(i%8*5+1)%4],(x+.25,.665,.30),36,pitch=94); lathe([(.17,-.05),(.08,-.045),(.002,-.04)],stone('mort2',(.34,.28,.23),(.24,.19,.15)),(x+.25,.665,.30),28,pitch=94)
        box((2,.38,.02),(12,.12,.50),stone('eav2',(.72,.62,.48),(.52,.42,.31)),.03)
    elif t==3:
        w=[timber(f'dk{i}',(.52,.43,.33),(.33,.25,.18),1.,.55) for i in range(3)]; k=iron(); 
        for i in range(-2,6): x=i+.5; box((x,.86,-.2),(.965,.24,1.28),timber('dkx%d'%(i%3),(.52,.43,.33),(.33,.25,.18),1.,.5),.04,seg=5); [ball((x+s*.36,.87,.45),(.035,.035,.018),k,14) for s in(-1,1)]
        box((2,.60,.14),(12,.24,.3),timber('beam',(.40,.31,.23),(.24,.17,.12),1.,.4),.04); g=wool('rope',(.66,.56,.40),(.44,.35,.23),1.); U=np.linspace(-1,5,260); yy=.50-.17*np.abs(np.sin(U*math.pi)); [tube([(float(x),float(y+.022*math.sin(x*70+q*2.094)),float(.36+.022*math.cos(x*70+q*2.094))) for x,y in zip(U,yy)],.026,g,8) for q in range(3)]; [(lathe([(.060,-.05),(.075,-.02),(.075,.02),(.060,.05)],k,(i,.52,.36),18),) for i in range(-1,6)]
    elif t==4:
        m=[stone(f'sl{i}',a,b,moss=.25) for i,(a,b) in enumerate((((.52,.48,.45),(.34,.31,.29)),((.46,.44,.43),(.30,.29,.29))))]
        for i,(x,w) in enumerate(((.65,1.3),(1.95,1.3),(3.3,1.4))): [box((x+o,.80,-.2),(w-.03,.40,1.24),m[i%2],.055,seg=6) for o in W4+(0,)]
        n=900; g=np.array([(.45,.75),(2.1,.50),(3.45,.42)]); j=r.randint(0,3,n); x=g[j,0]+r.normal(0,1,n)*g[j,1]*.45; a=r.uniform(.0,2.2,n); k=np.clip((a-.5)/1.7,0,1); y=np.where(a<.6,.995,.99-k*(.10+.30*np.exp(-((x-g[j,0])/g[j,1]/.45)**2)*r.uniform(.3,1,n))); z=np.where(a<.6,r.uniform(-.3,.40,n),.425); R=np.stack([a,r.normal(0,.3,n),0*a],1); P=np.stack([x%4,y,z],1); grassy(*round4(P,R,r.uniform(.22,.42,n)),name='mosb',a=(.36,.44,.14),b=(.20,.28,.07)); 
    elif t==5:
        g=G('snowl'); g.set(col=g.mix((.95,.97,1.),(.87,.91,.98),g.map(g.noise(1.4,6),.35,.7)),rough=.6,spec=.3,sss=.2,nor=g.bump(g.noise(55.,6,.8),.4,.02,g.bump(g.noise(6.,8,.6),.4,.05))); MATS['snowl',]=g.m; L=[]; ic=G('icl'); ic.set(col=ic.mix((.80,.90,.97),(.62,.77,.90),ic.map(ic.noise(5.,6,.6,(1.,1.,.4)),.4,.7)),rough=.1,spec=.6); MATS['icl',]=ic.m
        for i in range(48):
            x=i/12; h=.05*math.sin(x*math.pi)+.03*math.sin(x*math.pi*2.5+1)*0+.02*math.sin(x*math.pi*3+1); d_=.17+.13*(.5+.5*math.sin(x*math.pi*1.5+.7))+.06*math.sin(x*math.pi*2.5)
            for o in(-4,0,4): L+=[(x+o,.90+h,.0,(.20,.20,.38)),(x+o,.80-d_*.45,.24,(.13,.15+d_*.40,.15))]
        blob([q for q in L if -.7<q[0]<4.9],g.m,.04,th=.42).name='wide'; [[lathe([(.055,.14),(.040,-.02),(.030+.004*q,-.02-l*.35),(.018,-.02-l*.7),(.003,-.02-l)],ic.m,(x+o+q*.052,.42+.05*math.sin(x*4),.24),12) for o in W4+(0,)] for x,l,q in((.22,.20,0),(.30,.30,1),(.42,.16,0),(1.30,.18,0),(1.42,.36,0),(1.56,.24,1),(2.70,.30,0),(2.80,.14,1),(2.92,.20,0),(3.62,.26,0),(3.74,.16,0))]
    else:
        c=wool('hall',(.52,.06,.12)); g=brass('br6'); f=wool('frh',(.74,.58,.26),(.50,.36,.14),2.); box((2,.84,-.3),(12,.31,1.3),c,.11,seg=6); box((2,.63,.02),(12,.15,.76),g,.05,seg=5); box((2,.63,.40),(12,.03,.03),g,.01); 
        for i in range(-3,51): x=(i+.5)/12; [tube([(x+q*.006,.56,.33),(x+q*.014,.46,.355),(x+q*.026,.35+.015*math.sin(i*1.9),.35)],[.012,.011,.006],f,6) for q in(-2,-1,0,1,2)]
    picture(0,-.5,64,32,f'lip{t}',8,0)
BR=[((.58,.34,.25),(.40,.21,.15)),((.56,.36,.25),(.38,.23,.15)),((.62,.36,.26),(.44,.23,.16)),((.54,.54,.54),(.36,.37,.38)),((.40,.36,.36),(.25,.22,.23)),((.66,.76,.84),(.46,.57,.67)),((.72,.68,.68),(.55,.50,.52))]; PL=[((.56,.36,.20),(.35,.20,.10)),((.60,.43,.27),(.38,.25,.14)),((.46,.33,.25),(.28,.19,.14)),((.56,.48,.38),(.36,.29,.21)),((.38,.30,.25),(.22,.16,.13)),((.60,.50,.39),(.40,.31,.22)),((.62,.40,.16),(.38,.22,.07))]
def small(t):
    """a wall's block, its upper half with a coping, the lower one without; and boards half a block thick"""
    start(t); m=[stone(f'bk{i}',tuple(min(1,v*q) for v in BR[t][0]),tuple(v*q for v in BR[t][1]),scale=2.4) for i,q in enumerate((.88,1.,1.10))]; mo=stone('jnt',tuple(v*.62+.10 for v in BR[t][0]),tuple(v*.5+.05 for v in BR[t][1])); cp=stone('cop',tuple(min(1,v*.5+.38) for v in BR[t][0]),tuple(v*.6+.22 for v in BR[t][1]))
    for k in range(2):
        for i in range(-1,3):
            x=i+.0; box((x+.5,k+.5,-.20),(1,1,.4),mo,0)
            for j in range(4): a,w=((.25,.5),(.75,.5)) if j%2 else ((0,.5),(.5,.5)),.5; [box((x+q[0],k+j*.25+.125,-.02+.008*((j*3+n)%3)),(w-.030,.222,.4),m[(j*2+n+k)%3],.028,seg=5) for n,q in enumerate(a)]
            if k: box((x+.5,1.955,.05),(.992,.085,.50),cp,.022,seg=4)
    picture(0,0,16,32,f'brick{t}',4,0); wipe(); w=[timber(f'pk{i}',PL[t][0],PL[t][1],1.) for i in range(3)]; k=iron() if t!=6 else brass(); L_=[-2.,-.02,1.32,2.66,3.98,5.32,6.6]
    for i,(a,b) in enumerate(zip(L_[:-1],L_[1:])): box(((a+b)/2,.76,0),(b-a-.022,.46,1.),w[i%3],.035,seg=5); [[ball((q,.76+s*.12,.495),(.024,.024,.014),k,12) for s in(-1,1)] for q in(a+.10,b-.10)]
    box((2,.53,.30),(12,.06,.2),w[1],.01); picture(0,.5,64,8,f'plank{t}',4,0)
if __name__=='__main__':
    import time; OUTD[0]=sys.argv[1]; KK[0]=int(sys.argv[2]); os.makedirs(OUTD[0],exist_ok=True)
    for j in sys.argv[3:]: t0=time.time(); globals()[j[:-1]](int(j[-1])); print(j,round(time.time()-t0,1),'s',flush=True)
