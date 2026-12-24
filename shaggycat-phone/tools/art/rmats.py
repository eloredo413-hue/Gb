"""The surfaces of the modern Shaggy Cat 3D, each built as a thing and looked at from the front: python rmats.py out_dir dots job...   (four blocks square; colour in even light and slopes, as in rtiles.py)"""
import rtiles as RT
from rtiles import *
from things import cloth as _c
import pickle
HERE=os.path.dirname(os.path.abspath(__file__))
def old(n): return pickle.load(open(HERE+'/../../build/cache/mats_cat','rb'))[n][...,:3]/255.
def P_(name,E=8): picture(0,0,64,64,name,E,E)
def per(L):                                                                  # the same thing one period further on every side
    return [(x+a,y+b)+tuple(r) for x,y,*r in L for a in(-4,0,4) for b in(-4,0,4) if -1.6<x+a<6.2 and -1.6<y+b<6.2]
def back(m,z=-.5): box((2,2,z-.2),(10,10,.4),m,0)
def courses_(rows,h,m,gap=.05,z=-.3,d=.5,r=.05,seed=1,jit=.02,y0=0.):
    """a wall of stones in rows; rows: the widths in each row (adding up to 4) and how far it is shifted"""
    q=R_(seed); n=len(rows)
    for j,(sh,W) in enumerate(rows):
        x=sh
        for i,w in enumerate(W):
            k=q.randrange(len(m)); dz=q.uniform(-jit,jit); t=q.uniform(-.6,.6)
            for X,Y in per([(x+w/2,y0+(j+.5)*h)]): box((X,Y,z+dz),(w-gap,h-gap,d),m[k],r,seg=5,roll=t*.6)
            x+=w
def stones3(name,A,B_,k=3,var=.13,**o): return [stone(f'{name}{i}',tuple(min(1,v*q) for v in A),tuple(v*q for v in B_),**o) for i,q in enumerate(np.linspace(1-var,1+var,k))]
def pic_mat(name,im,rough=.9,weave=0,sheen=0,sc=1.,dirt=.25,bump=.5,blur=0):
    """a picture (4 x 4 blocks) that is woven, printed or painted on"""
    h,w=im.shape[:2]; I=bpy.data.images.new(name,w,h); I.pixels.foreach_set(np.concatenate([np.clip(im[::-1],0,1),np.ones((h,w,1))],-1).astype(np.float32).ravel()); g=G(name); it=g.n('TexImage',image=I,interpolation='Cubic'); s=g.n('SeparateXYZ'); g.link(g.pos,s.inputs[0]); cb=g.n('CombineXYZ'); 
    for i,(a,q) in enumerate(((0,20.),(2,23.))): v=g.math('MULTIPLY',s.outputs[a],.25); v=g.math('ADD',v,g.math('MULTIPLY',g.math('SUBTRACT',g.noise(q*sc,3,.6),.5),.010*weave)); g.link(v,cb.inputs[i])
    g.link(cb.outputs[0],it.inputs[0]); w_=g.noise(40.*sc,5,.7); c=it.outputs[0]
    if weave: c=g.mix(c,(.02,.02,.02),g.map(w_,.50,.34,0,.55*weave)); c=g.mix(c,(.95,.92,.86),g.map(w_,.56,.74,0,.18*weave))
    c=g.mix(c,(.16,.11,.08),g.map(g.noise(1.4,8,.6),.55,.80,0,dirt)); g.set(col=c,rough=rough,spec=.15,nor=g.bump(w_,bump,.045 if weave else .012)); MATS[name,]=g.m; return g.m
def paint(name,c,rough=.45,wear=.0,under=(.42,.30,.20)):
    if (name,) in MATS: return MATS[name,]
    g=G(name); q=g.noise(1.3,8,.6); k=g.mix(c,tuple(v*.80 for v in rgb(c)),g.map(q,.36,.70)); k=g.mix(k,tuple(v*.45 for v in rgb(c)),g.map(g.noise(5.,9,.7),.58,.80,0,.35))
    if wear: k=g.mix(k,under,g.map(g.noise(3.,12,.72,(.7,2.4,2.4)),.60-.05*wear,.66-.05*wear,0,1.))
    g.set(col=k,rough=rough,spec=.4,nor=g.bump(g.noise(12.,8,.65),.22,.02)); MATS[name,]=g.m; return g.m
def stucco(name,c,d=None):
    g=G(name); q=g.noise(1.1,9,.6); f=g.noise(13.,12,.72); k=g.mix(c,d or tuple(v*.80 for v in rgb(c)),g.map(q,.36,.68)); k=g.mix(k,tuple(v*.62 for v in rgb(c)),g.map(g.noise(3.2,11,.7,(1.6,1.6,.5)),.58,.78,0,.45)); k=g.mix(k,tuple(min(1,v*1.10) for v in rgb(c)),g.map(f,.55,.70,0,.5)); g.set(col=k,rough=.95,spec=.12,nor=g.bump(f,.75,.045,g.bump(q,.5,.12))); MATS[name,]=g.m; return g.m
def glaze(name,c,rough=.12):
    g=G(name); q=g.noise(1.6,8,.6); g.set(col=g.mix(c,tuple(v*.82 for v in rgb(c)),g.map(q,.35,.70)),rough=rough,spec=.5,nor=g.bump(g.noise(2.4,4),.10,.03)); MATS[name,]=g.m; return g.m
def sill(x,y,w,m): box((x,y,.10),(w,.30,.62),m,.05,seg=4); box((x,y-.17,.02),(w-.24,.10,.40),m,.03)
# ------------------------------------------------------------------ earth, plants
def grass():
    w=wave4(9); sheet(lambda x,y:-.05+.05*w(x,y),flat('under',(.20,.29,.08))); r=np.random.RandomState(4); n=6400; P=np.stack([r.uniform(0,4,n),r.uniform(0,4,n),np.zeros(n)],1); P[:,2]=-.05+.05*w(P[:,0],P[:,1]); a=r.uniform(0,6.28,n); R=np.stack([math.pi/2+r.normal(0,.42,n),r.normal(0,.42,n),a*0+r.uniform(-3.1,3.1,n)],1); grassy(*round4(P,R,r.uniform(.60,1.10,n)*.80,Y=4.),a=(.45,.60,.16),b=(.25,.40,.08))
    for x,y,c,s in((.7,3.3,'f4f4f0',.62),(3.1,1.1,'f0d048',.55),(1.6,.8,'f4f4f0',.5)): bloom_(x,y,.22,c,s,1)
def moss():
    w=wave4(12); sheet(lambda x,y:-.05+.07*w(x,y),flat('under',(.12,.20,.09))); r=np.random.RandomState(6); n=9000; P=np.stack([r.uniform(0,4,n),r.uniform(0,4,n),np.zeros(n)],1); P[:,2]=-.05+.07*w(P[:,0],P[:,1]); R=np.stack([math.pi/2+r.normal(0,.6,n),r.normal(0,.6,n),r.uniform(-3.1,3.1,n)],1); grassy(*round4(P,R,r.uniform(.30,.60,n),Y=4.),name='mosg',a=(.27,.46,.17),b=(.13,.27,.09))
def leafwall(a,b,seed,flowers=()):
    a,b=[tuple(min(1,v*1.75) for v in q) for q in(a,b)]
    back(flat('dk',(.035,.06,.02)),-.55); r=np.random.RandomState(seed); w=wave4(seed+3,4,1.2); L=[]
    for z0,n,s in((-.42,1100,.30),(-.22,1500,.27),(-.02,1300,.24)):
        P=np.stack([r.uniform(0,4,n),r.uniform(0,4,n),np.zeros(n)],1); P[:,2]=z0+.13*w(P[:,0],P[:,1])+r.uniform(-.07,.07,n); R=np.stack([r.normal(-.45,.40,n),r.normal(0,.45,n),r.uniform(-1.0,1.0,n)+math.pi*0],1); L.append((P,R,r.uniform(.75,1.25,n)*s))
    P=np.concatenate([q[0] for q in L]); R=np.concatenate([q[1] for q in L]); S=np.concatenate([q[2] for q in L]); g=[]
    for i,(c,d) in enumerate(((a,b),(tuple(v*1.18 for v in a),a),(tuple(v*.8 for v in a),b))):
        m=leafmat(f'hl{i}',c,d,.35,.42); V=[];F=[]; leafshape(V,F,0,-.5,0,1.57,0,0,1.,.56,.22,5); g.append(obj(f'one{i}',V,F,m)); g[-1].hide_render=True
    P,R,S=round4(P,R,S,Y=4.); j=r.randint(0,3,len(P))
    for i in range(3): many(g[i],P[j==i],R[j==i],S[j==i],name='wide')
    for x,y,c,s in flowers:
        for X,Y in per([(x,y)]): bloom_(X,Y,.10,c,s,1)
def hedge(): leafwall((.26,.42,.12),(.12,.23,.05),3)
def ivy(): leafwall((.30,.46,.14),(.13,.25,.06),8,((.45,2.6,'e890b0',1.25),(3.5,3.25,'f4f4f0',1.3),(1.5,1.6,'f4f4f0',1.2),(3.2,1.25,'e890b0',1.3),(2.4,2.7,'f4f4f0',1.1),(.6,.5,'f4f4f0',1.2),(2.2,.15,'e890b0',1.15)))
def path():
    w=wave4(21); g=G('dirt'); q=g.noise(1.2,13,.66); f=g.noise(16.,12,.78); c=g.mix((.68,.53,.35),(.50,.36,.22),g.map(q,.34,.68)); c=g.mix(c,(.80,.68,.50),g.map(f,.55,.70,0,.7)); c=g.mix(c,(.36,.25,.15),g.map(g.noise(5.,10,.72),.58,.74,0,.6)); g.set(col=c,rough=.96,spec=.1,nor=g.bump(f,.9,.05,g.bump(q,.9,.14))); MATS['dirt',]=g.m; sheet(lambda x,y:-.10+.045*w(x,y),g.m); m=stones3('pt',(.66,.58,.47),(.46,.38,.29),3,.18); rocks(26,m,5,(.05,.15),-.13); rocks(170,m,8,(.014,.045),-.08)
def sand():
    w=wave4(31,4,1.5); g=G('sands'); f=g.noise(60.,6,.85); q=g.noise(1.1,9,.6); c=g.mix((.84,.73,.53),(.70,.57,.38),g.map(q,.36,.68)); c=g.mix(c,(.94,.86,.70),g.map(f,.56,.68,0,.6)); c=g.mix(c,(.50,.39,.26),g.map(f,.44,.34,0,.6)); g.set(col=c,rough=.95,spec=.15,nor=g.bump(f,.45,.02,g.bump(q,.5,.08))); MATS['sands',]=g.m
    sheet(lambda x,y:-.10+.030*np.sin(2*math.pi*(y*8/4+.16*w(x,y))+.5*w(y,x))**1+.03*w(x,y),g.m,n=420); m=stones3('sh',(.90,.84,.76),(.66,.54,.44),3,.12); rocks(26,m,3,(.015,.05),-.09)
def snow():
    w=wave4(5,6,1.1); g=G('snowt'); q=g.noise(1.2,6); g.set(col=g.mix((.95,.97,.99),(.86,.90,.97),g.map(q,.35,.7)),rough=.6,spec=.3,nor=g.bump(g.noise(60.,6,.8),.35,.02,g.bump(g.noise(7.,8,.6),.35,.04))); MATS['snowt',]=g.m; sheet(lambda x,y:.050*w(x,y),g.m)
def ice():
    g=G('icef'); q=g.noise(1.0,12,.62,None,1.); cr=g.map(g.math('ABSOLUTE',g.math('SUBTRACT',g.noise(.9,13,.62,None,2.6),.5)),0.,.012,1.,0.); c2=g.map(g.math('ABSOLUTE',g.math('SUBTRACT',g.noise(2.1,12,.62,None,1.8),.5)),0.,.010,.7,0.); v=g.map(g.voro(1.05,'DISTANCE_TO_EDGE'),0.,.022,1.,0.); c=g.mix((.66,.83,.93),(.38,.62,.80),g.map(q,.34,.68)); c=g.mix(c,(.88,.95,.99),g.map(g.noise(3.4,10,.7),.55,.72,0,.55)); c=g.mix(c,(.93,.98,1.),g.math('MAXIMUM',cr,g.math('MAXIMUM',c2,v))); g.set(col=c,rough=g.map(g.noise(5.,8),.35,.65,.06,.22),spec=.6,nor=g.bump(v,-.5,.03,g.bump(g.noise(2.2,6),.22,.05))); MATS['icef',]=g.m; back(g.m,0)
def bark():
    r=np.random.RandomState(2); w=wave4(41,5,.9); u=wave4(43,3,1.); g=G('barkm'); q=g.noise(3.,12,.7,(3.,1.,.55)); f=g.noise(9.,10,.75,(2.4,1.,.5)); c=g.mix((.44,.32,.22),(.20,.135,.085),g.map(q,.34,.66)); c=g.mix(c,(.58,.47,.36),g.map(f,.57,.75,0,.6)); c=g.mix(c,(.30,.36,.15),g.map(g.noise(1.2,9,.66),.60,.74,0,.55)); g.set(col=c,rough=.95,spec=.1,nor=g.bump(f,.9,.06,g.bump(q,.8,.10))); MATS['barkm',]=g.m
    sheet(lambda x,y:-.35+.20*np.abs(np.sin(math.pi*(x*8/4+.42*u(x,y*.999)+.15*w(x,y))))**.65+.05*w(x,y*1.),g.m,n=420)
# ------------------------------------------------------------------ stone
def cobble():
    back(stone('jo',(.34,.29,.22),(.20,.165,.12)),-.42); m=stones3('co',(.76,.66,.52),(.55,.45,.33),5,.16)
    for i,c in enumerate(packed(58,17,sx=1.05)): pebble2(c,.030,m[(i*7)%5],i+200)
    bpy.context.view_layer.update(); TI.BL.again(Y=W4)
def blocks(): back(stone('jo',(.17,.12,.20),(.09,.06,.11)),-.36); courses_([(.05,(2.1,1.9)),(.65,(1.0,1.6,1.4)),(.1,(1.7,2.3)),(1.0,(1.3,1.1,1.6))],1.,stones3('bl',(.46,.38,.50),(.28,.22,.32),4,.14,crack=.18),.05,r=.075)
def cave(): back(stone('jo',(.10,.115,.16),(.05,.06,.085)),-.36); courses_([(0,(1.5,2.5)),(.8,(1.5,1.0,1.5)),(.1,(2.0,2.0)),(1.1,(1.05,1.75,1.2))],1.,stones3('cv',(.34,.36,.45),(.185,.20,.27),4,.16,moss=.3,crack=.2),.055,r=.085,jit=.035)
def stone_(): back(stone('jo',(.33,.33,.34),(.19,.19,.20)),-.36); courses_([(0,(1.05,.95,1.1,.9)),(.45,(1.,1.15,.85,1.)),(.05,(.9,1.1,.95,1.05)),(.55,(1.1,.9,1.05,.95))],1.,stones3('sg',(.66,.66,.68),(.44,.445,.47),5,.12,moss=.15,crack=.2),.05,r=.09)
def castle(): back(stone('jo',(.42,.36,.31),(.26,.22,.18)),-.33); courses_([(.5*(j%2)+.04*(j%3),(1.05,.95,1.1,.9) if j%2 else (.95,1.05,.9,1.1)) for j in range(8)],.5,stones3('ks',(.71,.60,.51),(.50,.405,.33),5,.15,crack=.22),.04,r=.045)
def bricks(): back(stone('jo',(.66,.61,.55),(.46,.42,.37)),-.27); courses_([(.5*(j%2),(1.,1.,1.,1.)) for j in range(8)],.5,stones3('bk',(.63,.30,.22),(.43,.175,.12),5,.17,scale=2.2,crack=.12),.062,r=.030)
def sandb(): back(stone('jo',(.56,.45,.29),(.38,.29,.18)),-.30); courses_([(.5*(j%2)+.03*(j%3),(1.02,.98,1.05,.95)) for j in range(8)],.5,stones3('sb',(.84,.71,.50),(.63,.49,.31),5,.12,scale=2.,crack=.15),.045,r=.045)
def top2(): back(stone('jo',(.40,.24,.17),(.25,.14,.10)),-.36); courses_([(.5*(j%2),(1.05,.95,1.,1.)) for j in range(4)],1.,stones3('tc',(.74,.42,.27),(.54,.275,.165),4,.12,crack=.2),.05,r=.055)
def roof(k):
    A,B1=dict(r=((.74,.30,.21),(.50,.165,.11)),b=((.21,.40,.62),(.11,.235,.42)),g=((.20,.50,.34),(.10,.31,.20)))[k]; m=[stone(f'rf{k}{i}',tuple(min(1,v*q) for v in A),tuple(v*q for v in B1),scale=2.6,crack=.0,moss=.0) for i,q in enumerate((1.,.84,1.16,.72))]; back(m[3],-.55); q=R_(5); V=[]; n=14; hw=.238; L_=.66
    P=[(-hw,L_),(-hw,.20)]+[(-hw*math.cos(a),.20-.20*math.sin(a)) for a in np.linspace(0,math.pi,n)][1:-1]+[(hw,.20),(hw,L_)]
    for j in range(-2,10):
        for i in range(-2,11): x=(i+.5*(j%2))*.5+.25; y=j*.5; k_=(i%8*5+j%8*3)%4; o=slab([(a,b) for a,b in P],.055,m[k_],0,.018); o.matrix_world=Matrix.Translation(B((x+q.uniform(-.006,.006),y,-.10+q.uniform(-.008,.008))))@Matrix.Rotation(math.radians(-10.5),4,'X')@Matrix.Rotation(math.radians(q.uniform(-1.3,1.3)),4,'Y')
def roofr(): roof('r')
def roofb(): roof('b')
def roofg(): roof('g')
# ------------------------------------------------------------------ wood
def floor():
    back(flat('gap',(.05,.03,.02)),-.35); w=[timber(f'fl{i}',tuple(v*q for v in(.70,.46,.26)),tuple(v*q for v in(.47,.28,.14)),1.) for i,q in enumerate((.88,1.,1.12))]; q=R_(4); k=brass()
    for m in w: m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.4
    for j in range(6):
        h=4/6; s=(0,1.15,.5,1.6,.25,.95)[j]
        for i,(a,l) in enumerate(((0,2.1),(2.1,1.9))):
            for X,Y in per([(s+a+l/2,(j+.5)*h)]): box((X,Y,-.2),(l-.022,h-.022,.3),w[(j*2+i)%3],.018,seg=4); [ball((X+e*(l/2-.10),Y+f*.20,-.052),(.020,.020,.008),k,10) for e in(-1,1) for f in(-1,1)]
def wood():
    back(flat('gap',(.05,.03,.02)),-.35); w=[timber(f'wo{i}',tuple(v*q for v in(.60,.39,.23)),tuple(v*q for v in(.38,.225,.125)),1.) for i,q in enumerate((.90,1.02,1.12,.96))]
    for i in range(-1,6): o=box((0,0,0),(9.9,.965,.3),w[i%4],.03,seg=4); o.matrix_world=Matrix.Translation(B((i+.5,2,-.2+.01*(i%2))))@Matrix.Rotation(math.radians(90),4,'Y')
def siding(n=3,A=(.64,.43,.25),B__=(.42,.255,.14),grey=.2):
    w=[timber(f'sd{i}',tuple(v*q for v in A),tuple(v*q for v in B__),1.,grey) for i,q in enumerate((.90,1.,1.10))]; q=R_(7)
    for j in range(8):
        s=(0,1.7,.8,2.6,.4,2.1,1.2,3.0)[j]
        for i,(a,l) in enumerate(((0,2.2),(2.2,1.8))):
            for X,Y in per([(s+a+l/2,(j+.5)*.5)]): box((X,Y,-.23),(l-.015,.52,.10),w[(j+i*2)%3],.015,seg=3,pitch=-5)
    back(flat('gap',(.05,.03,.02)),-.36)
def stripe():
    back(flat('gap',(.05,.03,.02)),-.35); a=[paint(f'sw{i}',(.90*q,.88*q,.84*q),.55,.9,(.52,.42,.32)) for i,q in enumerate((.95,1.))]; b=[paint(f'sr{i}',(.72*q,.10*q,.085*q),.5,.8,(.46,.32,.22)) for i,q in enumerate((.92,1.06))]
    for j in range(-1,9): box((2,(j+.5)*.5,-.2),(10,.478,.3),(b if j%8<4 else a)[j%2],.025,seg=4)
def cabinet():
    w=timber('cb',(.66,.42,.22),(.44,.255,.12),1.); b=brass(); back(w,-.30)
    for i,o in enumerate((1.,3.)): 
        for a,e in((-.86,0),(.86,0)): q=box((0,0,0),(3.93,.24,.22),w,.02); q.matrix_world=Matrix.Translation(B((o+a,2,-.12)))@Matrix.Rotation(math.radians(90),4,'Y')
        for y in(.14,3.86): box((o,y,-.12),(1.50,.24,.22),w,.02)
        q=box((0,0,0),(3.1,1.16,.14),w,.05,seg=5); q.matrix_world=Matrix.Translation(B((o,2,-.13)))@Matrix.Rotation(math.radians(90),4,'Y'); [box((o+a*.70,2,-.10),(.05,3.42,.10),w,.02) for a in(-1,1)]; [box((o,2+a*1.69,-.10),(1.42,.05,.10),w,.02) for a in(-1,1)]
        x=o+(.84 if i==0 else -.84); lathe([(.09,0),(.09,.02),(.035,.03),(.035,.09),(.085,.12),(.10,.17),(.07,.22),(.002,.235)],b,(x,2.05,-.02),28,pitch=90)
def panel():
    w=paint('pn',(.86,.80,.68),.40); back(w,-.20); d=timber('sk',(.55,.36,.20),(.36,.215,.115),1.)
    box((2,.14,-.02),(9,.28,.24),d,.03); box((2,.31,-.04),(9,.05,.18),d,.02); box((2,3.86,-.02),(9,.20,.26),w,.04,seg=5); box((2,3.70,-.05),(9,.06,.18),w,.025)
    for o in(-1,1,3,5): [box((o+a*.77,1.98,-.06),(.07,2.86,.12),w,.03,seg=4) for a in(-1,1)]; [box((o,1.98+a*1.40,-.06),(1.6,.07,.12),w,.03,seg=4) for a in(-1,1)]; box((o,1.98,-.12),(1.24,2.50,.12),w,.05,seg=5)
def books():
    d=timber('bs',(.36,.22,.13),(.20,.115,.065),1.); back(d,-1.05); q=R_(12); g=brass(); C=((.46,.07,.08),(.08,.17,.40),(.09,.29,.16),(.62,.40,.10),(.34,.12,.33),(.75,.68,.54),(.50,.22,.08),(.07,.30,.34),(.17,.13,.11)); m=[]
    for i,c in enumerate(C): u=G(f'lea{i}'); f=u.noise(26.,8,.7); u.set(col=u.mix(c,tuple(v*.55 for v in c),u.map(u.noise(2.6,9,.66),.36,.72)),rough=.55,spec=.35,nor=u.bump(f,.45,.02)); MATS[f'lea{i}',]=u.m; m.append(u.m)
    for y in(0,2,4): box((2,y+.06,-.40),(9,.15,1.3),d,.03)
    for s in(0,2):
        x=.03
        while x<3.9:
            w=min(q.uniform(.17,.32),4-.03-x); w=4-.03-x if 4-.03-x-w<.14 else w; h=q.uniform(1.25,1.66); c=q.randrange(9); y=s+.14+h/2; box((x+w/2,y,-.42),(w-.012,h,.9),m[c],.045,seg=5); 
            for t in((.16,.24,.80,.88) if q.random()<.7 else (.12,.86)): box((x+w/2,s+.14+h*t,-.42),(w+.004,.022,.918),g,.008)
            if q.random()<.75 and w>.18: box((x+w/2,s+.14+h*.60,-.42),(w*.62,h*.16,.908),m[(c+4)%9] if q.random()<.5 else m[5],.01)
            x+=w
def door():
    back(stucco('st',(.92,.83,.70),(.80,.68,.54)),0); f=paint('fr',(.90,.88,.82),.4,.25); b=paint('do',(.10,.24,.50),.35,.25); k=brass()
    box((2.0,1.76,-.02),(2.5,3.56,.30),f,.05); box((2.0,1.68,.04),(1.98,3.40,.24),b,.04); [box((2.0+a*.5,1.68,.165),(.02,3.3,.02),flat('ln',(.04,.09,.2)),.002) for a in(-1,0,1)]
    for y,h in((.78,.98),): [box((2.,y+a*h/2,.18),(1.5,.09,.07),b,.03) for a in(-1,1)]; [box((2.+a*.72,y,.18),(.09,h,.07),b,.03) for a in(-1,1)]; box((2.,y,.15),(1.16,.66,.08),b,.05)
    glass(2.0,2.46,1.34,1.14,f,1,.17); lathe([(.11,0),(.11,.02),(.04,.03),(.04,.10),(.10,.13),(.115,.19),(.07,.25),(.002,.265)],k,(2.78,1.66,.15),28,pitch=90); box((2.0,.05,.2),(2.6,.12,.5),stone('stp',(.6,.58,.54),(.42,.40,.37)),.03)
def glass(x,y,w,h,f,night,z=.06,cur=1):
    """a window: panes with the sky in them, a curtain behind, bars and a frame"""
    g=G('pane3'); s=g.n('SeparateXYZ'); g.link(g.pos,s.inputs[0]); q=g.noise(1.1,8,.6,(1.,1.,1.8)); t=g.map(s.outputs[2],y-h/2,y+h/2); c=g.mix((.60,.75,.86),(.24,.45,.68),t); c=g.mix(c,(.93,.96,.98),g.map(q,.52,.70,0,.8)); d=g.math('ADD',s.outputs[0],g.math('MULTIPLY',s.outputs[2],.7)); st=g.map(g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('MULTIPLY',d,.62)),.5)),.05,.09,.30,0.); g.set(col=g.mix(c,(.97,.99,1.),st),rough=.05,spec=.6); MATS['pane3',]=g.m; box((x,y,z),(w,h,.03),g.m,0)
    if cur:
        m=paint('cu',(.93,.88,.80),.95); 
        for a in(-1,1):
            n=26; V=[];F=[]
            for j in range(13):
                v=j/12; wd=w*(.30-.14*math.sin(min(1,v*1.25)*math.pi)**2*0-.12*v+.10*v*v)
                for i in range(n): u=i/(n-1); V.append((x+a*(w/2-u*wd),y+h/2-v*h,z+.03+.018*math.sin(u*26)))
            F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(12) for i in range(n-1)]; obj('cur',V,F,m)
    [box((x+a*w/2,y,z+.05),(.13,h+.13,.17),f,.03) for a in(-1,1)]; [box((x,y+a*h/2,z+.045),(w+.02,.13,.15),f,.03) for a in(-1,1)]; box((x,y,z+.05),(.075,h,.10),f,.02); box((x,y,z+.045),(w,.075,.085),f,.02)
def window(m): 
    f=paint('fr',(.92,.90,.85),.4,.2); box((2,2.14,.02),(2.56,2.80,.18),f,.04); glass(2,2.14,2.02,2.28,f,0,.11); sill(2,.66,2.78,f); box((2,3.62,.10),(2.74,.16,.40),f,.04)
def win(): back(stucco('st',(.92,.83,.70),(.80,.68,.54)),0); window(0)
def winv(): back(stucco('sv',(.80,.56,.52),(.70,.45,.42)),0); window(0)
def wins(): siding(); window(0)
def plaster(): back(stucco('st',(.92,.83,.70),(.80,.68,.54)),0)
def wallv(): back(stucco('sv',(.80,.56,.52),(.70,.45,.42)),0)
def trellis():
    leafwall((.17,.30,.09),(.08,.16,.04),14); w=timber('tr',(.62,.44,.27),(.42,.27,.15),1.,.3); k=iron()
    for i in range(-1,6):
        q=box((0,0,0),(9.9,.17,.10),w,.02); q.matrix_world=Matrix.Translation(B((i+.5,2,.30)))@Matrix.Rotation(math.radians(90),4,'Y'); box((2,i+.5,.38),(9.9,.17,.09),w,.02); [ball((j+.5,i+.5,.43),(.028,.028,.014),k,10) for j in range(-1,6)]
    r=np.random.RandomState(5); g=leafmat('tl',(.32,.50,.15),(.15,.28,.07),.35,.42); V=[];F=[]; leafshape(V,F,0,-.5,0,1.57,0,0,1.,.6,.22,5); o=obj('onet',V,F,g); o.hide_render=True; P=[]
    for x0,f in((.5,0.),(2.5,2.)):
        T_2=np.linspace(-.6,5.2,60); L=[(x0+.22*math.sin(t*math.pi*.5*2+f),float(t),.47) for t in T_2]; tube(L,.022,timber('vn',(.36,.28,.16),(.22,.16,.09)),8)
        for t in r.uniform(0,4,95): P.append((x0+.22*math.sin(t*math.pi+f)+r.normal(0,.13),t,.50+r.uniform(-.02,.08)))
    P=np.array(P); n=len(P); R=np.stack([r.normal(-.35,.35,n),r.normal(0,.4,n),r.uniform(-1.6,1.6,n)],1); many(o,*round4(P,R,r.uniform(.16,.27,n),Y=4.),name='wide')
    for x,y,c in((.62,2.6,'f4f4f0'),(2.75,3.4,'e890b0'),(2.4,1.5,'f4f4f0'),(.42,.7,'e890b0')): [bloom_(X,Y,.40,c,1.1,1) for X,Y in per([(x,y)])]
# ------------------------------------------------------------------ cloth, paper, tiles, metal
def quilt(n,c): m=wool('qu'+n,c); f=lambda x,y:-.22+.22*(np.abs(np.sin(math.pi*(x+y)*1.))*np.abs(np.sin(math.pi*(x-y)*1.)))**.42; sheet(f,m,n=460); b=wool('qb'+n,tuple(v*.8 for v in c)); [ball((i*.5,j*.5,-.17),(.055,.055,.035),b,14) for i in range(-1,11) for j in range(-1,11) if (i+j)%2==0]
def clothb(): quilt('b',(.15,.27,.52))
def clothg(): quilt('g',(.17,.40,.24))
def clothr(): quilt('r',(.58,.12,.12))
def curtain():
    m=wool('cur',(.60,.11,.12)); sheet(lambda x,y:-.25+.17*np.sin(2*math.pi*(x*8/4)+.35*np.sin(2*math.pi*x/4*2))+.03*np.sin(2*math.pi*(x*20/4)),m,n=460); g=wool('dot',(.84,.70,.42)); z=lambda x:-.25+.17*math.sin(2*math.pi*(x*2)+.35*math.sin(math.pi*x)); [ball((x,(j+.25*(i%2))*.5,z(x)+.008),(.035,.035,.012),g,12) for i,x in enumerate(np.arange(-1.875,6,.5)) for j in range(-1,11)]
def rug(): back(pic_mat('rugm',np.clip(old('rug')**1.25*np.array([.80,.70,.62])+.02,0,1),.95,1.,dirt=.2,bump=.9),0)
def paper():
    from PIL import ImageDraw,ImageFilter; n=2048; im=Image.new('RGB',(n,n)); d=ImageDraw.Draw(im); a,b=(222,208,172),(204,186,144); q=n//8
    for i in range(8): d.rectangle((i*q,0,i*q+q,n),fill=a if i%2 else b); d.rectangle((i*q-5,0,i*q+5,n),fill=(178,148,92)); d.rectangle((i*q+16,0,i*q+19,n),fill=(190,164,112)); d.rectangle((i*q+q-19,0,i*q+q-16,n),fill=(190,164,112))
    d.rectangle((n-5,0,n,n),fill=(178,148,92))
    def rose(x,y,s,c):
        for k,(l,w) in enumerate(((1.9,.55),(1.9,.55),(1.5,.5))): 
            t=(.6,2.5,1.57)[k]; ex,ey=x+math.cos(t)*l*s,y+math.sin(t)*l*s; nx,ny=-math.sin(t)*w*s*.5,math.cos(t)*w*s*.5; mx,my=(x+ex)/2,(y+ey)/2; d.polygon([(x,y),(mx+nx,my+ny),(ex,ey),(mx-nx,my-ny)],fill=(104,122,74)); d.line([(x,y),(ex,ey)],fill=(82,98,58),width=4)
        d.line([(x,y),(x+s*.2,y+s*2.9)],fill=(96,112,68),width=9)
        for k in range(7): t=k*.8976; px,py=x+math.cos(t)*s*.55,y+math.sin(t)*s*.55; d.ellipse((px-s*.5,py-s*.5,px+s*.5,py+s*.5),fill=tuple(int(v*(.90 if k%2 else 1.)) for v in c))
        for k in range(6): t=k*1.047+.5; px,py=x+math.cos(t)*s*.27,y+math.sin(t)*s*.27; d.ellipse((px-s*.33,py-s*.33,px+s*.33,py+s*.33),fill=tuple(int(v*(.80 if k%2 else .88)) for v in c))
        d.ellipse((x-s*.24,y-s*.24,x+s*.24,y+s*.24),fill=tuple(int(v*.66) for v in c)); d.arc((x-s*.15,y-s*.15,x+s*.15,y+s*.15),30,300,fill=tuple(int(v*.5) for v in c),width=5)
    for i in range(4):
        for j in range(2): rose((i*2+1.5)*q,(j*4+1.+2*(i%2))*q,64,((186,86,82),(196,112,92))[j]); rose((i*2+1.5)*q-14,(j*4+2.9+2*(i%2))*q-32,30,(206,150,120)); 
    back(pic_mat('wp',np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)),float)/255,.85,.22,sc=1.6,dirt=.22,bump=.25),0)
def tile_(name,m,n,gap,r,grout,z=.0): back(grout,-.03); h=4/n; [box((X,Y,-.05),(h-gap,h-gap,.14),m(i,j),r,seg=5) for i in range(n) for j in range(n) for X,Y in per([((i+.5)*h,(j+.5)*h)])]
def tile(): a=glaze('ta',(.86,.82,.72)); b=glaze('tb',(.20,.42,.60)); tile_('t',lambda i,j:b if (i+j)%2 else a,4,.05,.035,stone('gr',(.62,.59,.54),(.44,.41,.37)))
def wtile(): a=glaze('wa',(.90,.91,.90)); b=glaze('wb',(.18,.40,.58)); tile_('w',lambda i,j:b if j==4 else a,8,.035,.03,stone('gr',(.66,.65,.62),(.48,.47,.44)))
def check():
    A=stone('mw',(.88,.84,.78),(.76,.71,.66),vein=(.48,.40,.38),scale=.9); D=stone('md',(.33,.09,.20),(.19,.045,.115),vein=(.68,.52,.46),scale=.9); g=brass(); back(g,-.04)
    for m in(A,D): u=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(u.inputs['Normal'].links)]
    for i in range(-1,5):
        for j in range(-1,5): e=.49; c=.17; slab([(i+.5+a,j+.5+b) for a,b in((-e+c,-e),(e-c,-e),(e,-e+c),(e,e-c),(e-c,e),(-e+c,e),(-e,e-c),(-e,-e+c))],.10,A if (i+j)%2 else D,-.05,.018)
    [box((i,j,-.05),(.225,.225,.12),g,.02,roll=45) for i in range(-1,6) for j in range(-1,6)]
def metal():
    g=G('stl'); q=g.noise(1.4,11,.66); f=g.noise(3.,8,.7,(18.,1.,.6)); c=g.mix((.52,.55,.60),(.36,.385,.43),g.map(q,.36,.68)); c=g.mix(c,(.66,.68,.70),g.map(f,.55,.74,0,.5)); c=g.mix(c,(.40,.24,.14),g.map(g.noise(2.2,12,.72),.62,.72,0,.8)); g.set(col=c,rough=.45,spec=.5,nor=g.bump(f,.18,.01,g.bump(q,.3,.06))); MATS['stl',]=g.m; back(flat('gap',(.05,.05,.06)),-.12)
    for i in range(-1,3):
        for j in range(-1,3): x,y=i*2+1,j*2+1; box((x,y,-.10),(1.955,1.955,.24),g.m,.05,seg=5); [ball((x+a*.80,y+b*.80,.02),(.085,.085,.05),g.m,20) for a in(-1,1) for b in(-1,1)]; [box((x+a*.80,y+b*.80,.0),(.24,.24,.04),g.m,.02) for a in(-1,1) for b in(-1,1)]
def gold():
    g=G('gld'); d_=g.map(g.noise(3.,10,.68),.50,.78,0,.7); g.set(col=g.mix((.92,.68,.26),(.50,.31,.09),d_),rough=.35,spec=.7,nor=g.bump(g.noise(9.,8,.65),.22,.03)); MATS['gld',]=g.m; back(flat('gap',(.18,.10,.03)),-.12)
    for i in range(-1,5):
        for j in range(-1,5): x,y=i+.5,j+.5; box((x,y,-.10),(.965,.965,.24),g.m,.06,seg=6); lathe([(.24,.02),(.24,.05),(.21,.065),(.19,.04),(.002,.035)],g.m,(x,y,0),36,pitch=90); [ball((x+a*.12*(1 if b else 0),y+(.07 if b else -.05),.045),(.05 if b else .09,.05 if b else .07,.02),g.m,16) for a,b in((0,0),(-1,1),(1,1))]; ball((x,y+.12,.045),(.045,.055,.02),g.m,16)
def toy():
    back(paint('tb0',(.80,.62,.42),.5),-.25); C=(('tr',(.70,.12,.10),0,1),('tu',(.10,.30,.66),1,1),('ty',(.86,.60,.10),0,0),('tg',(.14,.50,.24),1,0)); w=paint('tw',(.92,.90,.85),.35)
    for n,c,i,j in C:
        x,y=i*2+1,j*2+1; m=paint(n,c,.28,.12,(.66,.48,.30)); box((x,y,-.16),(1.88,1.88,.40),m,.16,seg=7); box((x,y,.03),(1.52,1.52,.05),m,.12,seg=5); ball((x,y-.20,.05),(.36,.29,.06),w,30); [ball((x+a,y+b,.05),(.115,.155,.055),w,22,roll=-a*50) for a,b in((-.42,.12),(-.16,.34),(.16,.34),(.42,.12))]
def banner():
    m=wool('bnr',(.56,.055,.085)); g=wool('bng',(.80,.58,.22),(.56,.37,.11),1.4); f=lambda x,y:-.10+.09*np.sin(2*math.pi*x/4*3)+.03*np.sin(2*math.pi*x/4*7+1); back(m,-.35); sheet(f,m,-.2,4.2,-.2,4.2,300)
    def lay(P,h=.03,m_=g): 
        from PIL import ImageDraw; im=Image.new('L',(240,240)); ImageDraw.Draw(im).polygon([(x*60,y*60) for x,y in P],fill=1); I=np.pad(np.asarray(im)>0,((0,1),(0,1)))
        X,Y=np.meshgrid(np.linspace(0,4,241),np.linspace(0,4,241)); V=np.stack([X,Y,f(X,Y)+h],-1).reshape(-1,3); F=[(j*241+i,j*241+i+1,(j+1)*241+i+1,(j+1)*241+i) for j in range(240) for i in range(240) if I[j,i]]; o=obj('em',[tuple(v) for v in V],F,m_); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.03
    for x in(.32,3.68): lay([(x-.12,0),(x+.12,0),(x+.12,4),(x-.12,4)])
    lay([(1.28,2.36),(2.72,2.36),(2.88,3.18),(2.40,2.80),(2.0,3.42),(1.60,2.80),(1.12,3.18)]); [ball((x,y,f(x,y)+.05),(.10,.10,.04),g,18) for x,y in((1.12,3.24),(2.0,3.50),(2.88,3.24))]
    lay([(1.05,.86),(2.95,.86),(2.95,1.86),(1.05,1.18)]); [ball((x,y,f(x,y)+.035),(r_,r_,.02),m,20) for x,y,r_ in((1.75,1.08,.11),(2.45,1.20,.16),(2.66,1.60,.10))]
    box((2,.40,.05),(4.4,.10,.10),g,.03); [tube([(x,.38,f(x,0)+.06),(x+.01*math.sin(x*50),.02,f(x,0)+.05)],.022,g,6) for x in np.arange(0,4.02,.05)]
def stain():
    castle(); s=stone('arc',(.80,.74,.64),(.60,.53,.44)); X,Y0,W2,Y1=2.,.30,.94,2.55; back(flat('ld',(.05,.05,.055)),-.10) if 0 else None
    out=lambda e:[(X-W2-e,Y0),(X+W2+e,Y0)]+[(X+(W2+e)*math.cos(a),Y1+(W2+e)*math.sin(a)) for a in np.linspace(0,math.pi,24)]
    slab(out(0),.10,flat('ld',(.04,.04,.045)),.02,.0); O,I=out(.20),out(0.); n=len(O)
    for i in range(n): a,b,c,d=O[i],O[(i+1)%n],I[(i+1)%n],I[i]; slab([a,b,c,d],.34,s,.06,.02)
    box((X,.22,.10),(2.6,.24,.55),s,.05); J=[((.62,.03,.05),(.85,.12,.08)),((.04,.14,.60),(.10,.36,.85)),((.88,.52,.05),(.95,.74,.20)),((.04,.42,.18),(.18,.70,.30)),((.36,.07,.58),(.60,.24,.85)),((.82,.26,.05),(.95,.48,.12))]; gl=[]
    for k,(a,b) in enumerate(J): q=G(f'j{k}'); q.set(col=q.mix(a,b,q.map(q.noise(2.4,6,.62),.32,.70)),rough=.08,spec=.6,nor=q.bump(q.noise(9.,4),.4,.03)); MATS[f'j{k}',]=q.m; gl.append(q.m)
    ld=flat('ld2',(.09,.09,.10),.5); q=R_(3)
    def pane(P,k): slab(P,.05,gl[k%6],.08,0); [slab([(a[0]+u*.021,a[1]+v*.021),(b[0]+u*.021,b[1]+v*.021),(b[0]-u*.021,b[1]-v*.021),(a[0]-u*.021,a[1]-v*.021)],.05,ld,.11,0) for a,b in zip(P,P[1:]+P[:1]) for d in [math.hypot(b[0]-a[0],b[1]-a[1])] if d>1e-4 for u,v in [(-(b[1]-a[1])/d,(b[0]-a[0])/d)]]
    po=lambda R,a:(X+R*math.sin(a),Y1+R*math.cos(a)); g=brass()
    for i in range(12): a,b=i*math.pi/6,(i+1)*math.pi/6; pane([po(.92,t) for t in np.linspace(b,a,6)]+[po(.62,t) for t in np.linspace(a,b,6)],i*5+i//6)
    for i in range(6): a,b=i*math.pi/3+.26,(i+1)*math.pi/3+.26; pane([po(.60,t) for t in np.linspace(b,a,8)]+[po(.02,a)],1+i%2*3)
    slab([(X-.34,Y1-.22),(X+.34,Y1-.22),(X+.42,Y1+.20),(X+.18,Y1),(X,Y1+.32),(X-.18,Y1),(X-.42,Y1+.20)],.07,g,.13,.01); [ball((X+a,Y1+b,.15),(.05,.05,.03),g,14) for a,b in((-.42,.24),(0,.36),(.42,.24))]
    [box((X+s_*.47,2.16,.045),(.94,1.04,.05),gl[3 if s_>0 else 0],0) for s_ in(-1,1)]; box((X,1.62,.10),(1.9,.05,.06),ld,0); [box((X+s_*.80,1.98,.09),(.04,.70,.05),ld,0) for s_ in(-1,1)]
    for j in range(5):
        for i in range(4): y=.36+j*.250; x=X-.92+i*.46; pane([(x+.0,y),(x+.46,y),(x+.46,y+.25),(x+.0,y+.25)],i*2+j*3+(i*j)%2)
def goo():
    w=wave4(51,4,1.2); g=G('goom'); q=g.noise(1.2,7,.6,None,1.5); c=g.mix((.32,.62,.05),(.12,.36,.02),g.map(q,.38,.62)); c=g.mix(c,(.62,.85,.16),g.map(g.noise(1.7,3,.5,None,1.),.56,.66,0,.8)); g.set(col=c,rough=.05,spec=.6,nor=g.bump(q,.5,.12)); MATS['goom',]=g.m; sheet(lambda x,y:-.10+.05*w(x,y),g.m,n=300); r=R_(5)
    for _ in range(26): x,y,s=r.uniform(0,4),r.uniform(0,4),r.uniform(.03,.13); [ball((X,Y,-.10),(s,s,s*.8),g.m,24) for X,Y in per([(x,y)])]
def tufts():
    """eight tufts of grass side by side, half a block wide each, some with flowers: they stand on the lawns"""
    r=np.random.RandomState(3); m=[leafmat(f'tf{i}',a,b,.35,.5) for i,(a,b) in enumerate((((.36,.50,.12),(.17,.29,.05)),((.46,.58,.17),(.22,.34,.07)),((.28,.42,.09),(.13,.24,.04))))]
    for c in range(8):
        for i in range(74 if c<5 else 52):
            u=r.normal(0,.20); u=np.clip(u,-.40,.40); x0=c+.5+u*.62; h=r.uniform(.42,.93)*(1-.55*abs(u)); lean=u*.75+r.normal(0,.10); cur=r.normal(0,.10)+u*.25; w=r.uniform(.013,.022); z=r.uniform(-.25,.25); V=[];F=[]; n=9; tw=r.uniform(-.5,.5)
            for k in range(n): t=k/(n-1); x=x0+lean*h*t+cur*t*t; y=h*(t-.13*t*t*abs(lean)*2)-.02; q=w*(1-t**2.2)+.0012; x=np.clip(x,c+.02,c+.98); V+=[(x-q,y,z+tw*q),(x,y,z+.35*q),(x+q,y,z-tw*q)]
            for k in range(n-1): a=k*3; F+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
            obj('tb',V,F,m[r.randint(3)])
        if c>4:
            for j in range(3 if c<7 else 2):
                x=c+.5+(-.24,.03,.25)[j]*(1 if c<7 else 1.1)+r.uniform(-.03,.03); y=(.62,.80,.55)[j]+r.uniform(-.05,.05); tube([(c+.5+(x-c-.5)*.35,-.02,.1),((x+c+.5)/2,y*.55,.22),(x,y,.27)],.010,m[2],6); bloom_(x,y,.16,('f6f6f0','f4c838','e0506c')[c-5],.62,0)
NAMES=dict(stone=stone_)
WHOLE='banner books cabinet door panel win winv wins stain toy check rug paper tile wtile gold metal bricks castle sandb top2 stripe curtain clothb clothg clothr stone blocks cave roofr roofb roofg'.split()      # these repeat by themselves; the others are laid over their own beginning
if __name__=='__main__':
    import time; RT.OUTD[0]=sys.argv[1]; RT.KK[0]=int(sys.argv[2]); os.makedirs(sys.argv[1],exist_ok=True)
    for j in sys.argv[3:]:
        if j=='tufts': t0=time.time(); start(1); tufts(); bpy.context.view_layer.update(); picture(0,0,128,16,'tufts',0,0); print(j,round(time.time()-t0,1),'s',flush=True); continue
        t0=time.time(); start(1); (NAMES.get(j) or globals()[j])(); bpy.context.view_layer.update(); P_(j,0 if j in WHOLE else 8); print(j,round(time.time()-t0,1),'s',flush=True)
