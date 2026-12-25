"""What stands about in the worlds of Shaggy Cat, modelled for pre-rendered pictures. One unit is one block; everything stands on y 0 and faces +z."""
from pre import *
import random
R_=random.Random
def M(c,r=.55,**k): return mat(f'{c}|{r}|{sorted(k.items())}',c,r,**k)
def wood(c='b87840',d='7c4a22',s=3.): return mat(f'wood{c}{d}{s}',c,.6,noise=(d,s,.75,4))
def cloth(c,d=None): return mat(f'cloth{c}',c,.95,.1,sheen=.35,noise=(d,5,.4) if d else None)
def metal(c,r=.3): return mat(f'metal{c}{r}',c,r,.5,metal=.75)
def shiny(c): return mat(f'shiny{c}',c,.18,.5,coat=.6)
def glow(c,p=1.6): return mat(f'glow{c}{p}',c,.5,emit=c,power=p)
def leafm(c,d): return mat(f'leaf{c}{d}',c,.75,.25,noise=(d,2.6,.9,3),bump=(9,.35))
NIGHT=[0]                                                                                        # 1: lamps are lit and the day is over
def pane(): return glow('ffd070',2.2) if NIGHT[0] else mat('pane','9cdcff',.08,.6,emit='70b8f0',power=.25)
def bulb(): return glow('ffe090',5. if NIGHT[0] else 1.2)
ALL={}
def thing(f):
    def g(p=(0,0,0),yaw=0,s=1.,**k):
        key=('thing',f.__name__,NIGHT[0],str(sorted(k.items())))
        if key in SHAPES: L=[]; [(L.append(o.copy()),bpy.context.scene.collection.objects.link(L[-1])) for o in SHAPES[key]]
        else: a=set(bpy.context.scene.collection.objects); f(**k); bpy.context.view_layer.update(); L=[o for o in bpy.context.scene.collection.objects if o not in a]; SHAPES[key]=[o.copy() for o in L]
        T=Matrix.Translation(B(p))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Scale(s,4)
        for o in L: o.matrix_world=T@o.matrix_world
        return L
    ALL[f.__name__]=g; g.__name__=f.__name__; return g
def ring(n,r,f,off=0): [f(r*math.sin(a),r*math.cos(a),math.degrees(a)) for a in np.linspace(0,2*math.pi,n,False)+off]
# ================================================================== house
@thing
def sofa(c='d83848',d='a01c34',pc='ffc838'):
    m=cloth(c,d); box((0,.42,0),(3.0,.5,1.25),m,.12); box((0,1.15,-.5),(2.9,1.35,.42),m,.18,pitch=-7)
    for x in(-.68,.68): box((x,.80,.10),(1.33,.36,1.12),m,.15); box((x,1.30,-.24),(1.30,.86,.34),m,.16,pitch=-10)
    for x in(-1.55,1.55): box((x,.62,.02),(.44,.95,1.32),m,.14); tube([(x,1.12,-.6),(x,1.12,.62)],.27,m,24); ball((x,1.12,.66),(.17,.17,.05),M('ffd870',.4))
    for x in(-1.4,1.4):
        for z in(-.45,.45): lathe([(.07,0),(.11,.18)],wood('6c3c1c'),(x,0,z),12)
    box((-1.0,1.22,.14),(.62,.62,.20),cloth(pc),.10,yaw=8,pitch=-16,roll=12)
@thing
def armchair(c='3c78d8',d='2450a0'):
    m=cloth(c,d); box((0,.42,0),(1.5,.5,1.2),m,.12); box((0,1.2,-.46),(1.45,1.5,.42),m,.2,pitch=-7); box((0,.82,.12),(1.05,.36,1.05),m,.15)
    for x in(-.72,.72): box((x,.66,.02),(.36,.9,1.22),m,.13); tube([(x,1.1,-.5),(x,1.1,.58)],.22,m,24)
    for x in(-.6,.6): lathe([(.07,0),(.1,.18)],wood('6c3c1c'),(x,0,.45),12)
@thing
def shelf(seed=1):
    w=wood('a86430','6c3a18',2.); r=R_(seed)
    for x in(-1.02,1.02): box((x,1.85,0),(.12,3.7,.62),w,.03)
    box((0,1.85,-.28),(2.0,3.6,.06),wood('70401f','4a2812'),.01); box((0,3.72,0),(2.24,.14,.70),w,.04); box((0,.10,.02),(2.16,.22,.66),w,.04)
    for k in range(4):
        y=.22+k*.88; k and box((0,y-.04,0),(1.96,.08,.58),w,.02); x=-.94
        while x<.86:
            if r.random()<.10 and x<.4: b=r.choice(['vase','ball']); (lathe([(.12,0),(.2,.18),(.10,.42),(.14,.5)],shiny(r.choice(['38b0c8','f0a040','e05878'])),(x+.24,y,0),24) if b=='vase' else ball((x+.22,y+.18,0),.18,shiny('f8c030'))); x+=.5; continue
            t=r.uniform(.10,.19); h=r.uniform(.48,.70); c=r.choice(['e03c40','3878d8','38a858','f0b030','8848b8','f07830','f4ecd8','28a0b0']); lean=r.choice([0,0,0,0,9]); box((x+t/2+(.05 if lean else 0),y+h/2,.02),(t-.012,h,.42),M(c,.5),.015,roll=lean); box((x+t/2+(.05 if lean else 0),y+h*.75,.235),(t*.8,.05,.01),M('ffe8a0',.4),.002,roll=lean); x+=t+(.10 if lean else 0)
@thing
def lamp(c='ffd860'):
    m=metal('e0a838'); lathe([(.42,0),(.42,.06),(.12,.12),(.05,.16)],m,n=32); tube([(0,.1,0),(0,1.4,0),(0,2.9,0)],.045,m); ball((0,1.5,0),.09,m); s=mat('shade'+str(NIGHT[0]),c,.8,emit='ffd070',power=2.4 if NIGHT[0] else .55); lathe([(.66,2.62),(.36,3.45)],s,n=40); lathe([(.68,2.58),(.68,2.66)],M('e07030',.6),n=40); lathe([(.37,3.42),(.37,3.48)],M('e07030',.6),n=40)
    if NIGHT[0]: lamp_((0,3.0,0),'ffc060',60)
def lamp_(p,c,w,r=.25): return lamp0(p,c,w,r)
from pre import lamp as lamp0
@thing
def table(c='b87038',cl=None):
    w=wood(c,'804820'); lathe([(1.35,1.42),(1.40,1.47),(1.40,1.54),(1.35,1.58)],w,n=48,s=(1,1,.7)); [tube([(x,1.45,z),(x*1.08,.7,z*1.1),(x*1.15,0,z*1.2)],[.09,.075,.055],w) for x in(-.9,.9) for z in(-.45,.45)]
    lathe([(.02,1.6),(.18,1.62),(.30,1.84),(.33,1.90),(.29,1.88)],shiny('48b0e8'),n=40); [ball((x,1.86,z),.13,shiny(c)) for x,z,c in((-.1,0,'e83c3c'),(.12,.06,'f8a020'),(.02,-.1,'78c840'))]
@thing
def plant(pc='e07038'):
    lathe([(.30,0),(.42,.55),(.47,.56),(.47,.68),(.40,.68),(.38,.62)],M(pc,.7),n=32); lathe([(.01,.60),(.39,.60)],M('5c3820',.95),n=24); r=R_(3)
    for i in range(15):
        a=i*2.4; l=r.uniform(.75,1.25); t=r.uniform(.5,1.0); x,z=math.sin(a),math.cos(a); P=[(0,.6,0),(x*l*.22,.6+t*.9,z*l*.22),(x*l*.62,.6+t*1.25,z*l*.62),(x*l,.55+t*.85,z*l)]; leaf_(P,.20,leafm('48b848','1c7c34'))
def leaf_(P,w,m,n=10):
    """a leaf along a curve"""
    P=np.array(P,float); t=np.linspace(0,1,n+1); k=len(P)-1; from math import comb; C=sum(comb(k,i)*(t**i*(1-t)**(k-i))[:,None]*P[i] for i in range(k+1)); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; S=np.cross(T,np.array([0,1,0])); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; U=np.cross(S,T); W=w*np.sin(np.clip(t*.94+.06,0,1)*math.pi)**.8; V=[];F=[]
    for i in range(n+1): V+=[C[i]-S[i]*W[i]+U[i]*W[i]*.25,C[i],C[i]+S[i]*W[i]+U[i]*W[i]*.25]
    for i in range(n): a=i*3; F+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    o=obj('leaf',V,F,m); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.015; return o
@thing
def tv():
    w=wood('9c5c30','643818',2.); box((0,.42,0),(2.4,.62,1.0),w,.05); [box((x,.42,.51),(1.05,.44,.03),wood('b87440','7c4a24'),.02) for x in(-.56,.56)]; [ball((x,.42,.54),.05,metal('ffd060')) for x in(-.12,.12)]; [lathe([(.05,0),(.08,.14)],w,(x,0,z),12) for x in(-1.0,1.0) for z in(-.35,.35)]
    b=M('e8604c',.35,coat=.4); box((0,1.50,-.02),(2.0,1.5,.86),b,.20,seg=6); box((-.22,1.52,.40),(1.38,1.12,.10),M('2c2838',.3),.12); o=ball((-.22,1.52,.40),(.60,.48,.10),mat('screen','70d0f8',.08,.6,emit='58c0f0',power=.9 if not NIGHT[0] else 2.6)); 
    ball((-.42,1.30,.485),(.26,.20,.03),glow('58c050',.8)); ball((-.05,1.22,.485),(.26,.16,.03),glow('78d868',.8)); ball((.06,1.74,.485),(.10,.10,.03),glow('ffe060',1.4))
    for y,q in((1.86,.12),(1.50,.12)): lathe([(q,0),(q*.92,.07),(.01,.07)],metal('f0f0f8'),(.74,y,.40),20,pitch=90); 
    [box((.74,1.22-i*.09,.41),(.26,.035,.03),M('982c28',.5),.01) for i in range(3)]; ball((0,2.27,0),(.16,.09,.16),M('2c2838',.4)); [(tube([(0,2.3,0),(x*.5,2.62,-.05),(x,2.98,-.1)],.022,metal('d0d4e0')),ball((x,2.98,-.1),.05,shiny('f04848'))) for x in(-.5,.5)]
@thing
def cattree():
    p=cloth('4888e0','2c5cb0'); r=mat('rope','ecc890',.9,noise=('c08c50',9,.8)); box((0,.09,0),(2.1,.18,1.3),p,.07)
    def post(x,z,y0,y1): lathe([(.15,y0),(.15,y1)],r,(x,0,z),24); [tube([(x+.155*math.sin(a),y,z+.155*math.cos(a)) for a in np.linspace(0,2*math.pi,14)],.028,M('d8a868',.9),8) for y in np.arange(y0+.05,y1,.075)]
    post(-.55,-.1,.18,3.2); post(.65,.05,.18,1.9); box((-.55,.74,-.02),(1.05,.95,.95),p,.12); lathe([(.29,0),(.29,.02)],M('241c3c',.9),(-.55,.74,.455),32,pitch=90); tube([(-.55+.30*math.sin(a),.74+.30*math.cos(a),.47) for a in np.linspace(0,2*math.pi,24)],.035,cloth('ffc848'),8)
    lathe([(.62,1.88),(.66,1.94),(.66,2.02),(.62,2.06)],p,(.65,0,.05),32); lathe([(.60,3.2),(.68,3.26),(.70,3.40),(.60,3.46),(.50,3.36),(.01,3.34)],p,(-.55,0,-.1),32); lathe([(.52,3.36),(.4,3.43),(.01,3.43)],cloth('ff9cb8'),(-.55,0,-.1),32)
    tube([(1.18,1.92,.35),(1.18,1.35,.35)],.015,M('ffffff',.8)); ball((1.18,1.22,.35),.14,cloth('f04060'))
@thing
def clock():
    w=wood('8c4c24','54280f',1.8); h=wood('b06830','783f1a',2.); g=metal('ffcc48',.22); box((0,.22,0),(1.24,.44,.72),w,.05); box((0,1.55,0),(.92,2.3,.56),h,.03); box((0,3.0,.02),(1.18,1.05,.68),w,.06); box((0,3.58,.02),(1.34,.14,.80),h,.05)
    slab([(-.60,3.64),(.60,3.64),(.34,3.86),(.12,3.92),(0,4.05),(-.12,3.92),(-.34,3.86)],.5,w,0,.05); ball((0,4.10,0),.10,g); [ball((x,3.72,.05),.09,g) for x in(-.58,.58)]
    lathe([(.43,0),(.43,.05),(.38,.06)],g,(0,3.0,.35),48,pitch=90); lathe([(.375,0),(.375,.07)],M('fffaec',.4),(0,3.0,.35),48,pitch=90); k=M('2c1c30',.4)
    for i in range(12): a=i*math.pi/6; box((.30*math.sin(a),3.0+.30*math.cos(a),.43),(.03,.075 if i%3 else .11,.012),k,.003,roll=math.degrees(a))
    for a,l,q in((-52,.18,.045),(62,.27,.032)): t=math.radians(a); box((l/2*math.sin(t),3.0+l/2*math.cos(t),.45),(q,l,.012),k,.004,roll=a)
    ball((0,3.0,.45),(.04,.04,.02),g); box((0,1.50,.285),(.64,1.75,.02),M('3c1c10',.5),.01); tube([(0,2.3,.32),(.06,1.3,.32)],.018,g); lathe([(.17,0),(.17,.03),(.01,.05)],g,(.07,1.1,.32),32,pitch=90); [lathe([(.075,0),(.075,.42)],g,(x,1.55-abs(x)*.6,.32),16) for x in(-.2,.22)]; [tube([(x,2.3,.32),(x,1.9,.32)],.01,g) for x in(-.2,.22)]
    for x in(-.36,.36): box((x,1.5,.30),(.09,1.9,.05),w,.02)
    for y in(.58,2.42): box((0,y,.30),(.80,.10,.05),w,.02)
@thing
def aquarium():
    w=wood('9c5c30','643818',2.); box((0,.42,0),(1.9,.62,.92),w,.05); [box((x,.42,.47),(.82,.44,.03),wood('b87440','7c4a24'),.02) for x in(-.44,.44)]; [ball((x,.42,.50),.045,metal('ffd060')) for x in(-.10,.10)]; [lathe([(.05,0),(.08,.14)],w,(x,0,z),12) for x in(-.8,.8) for z in(-.32,.32)]
    k=M('343048',.4); box((0,.80,0),(1.86,.13,.88),k,.03); box((0,2.02,0),(1.86,.15,.88),k,.05); box((0,1.40,-.40),(1.72,1.12,.02),mat('deepw','2c9cd8',.6,emit='2890d0',power=.55 if not NIGHT[0] else 1.6,grad=('1058a0',.8,1.9)),.004)
    for i in range(70): r=R_(i); ball((r.uniform(-.80,.80),.90+r.uniform(0,.06),r.uniform(-.34,.36)),r.uniform(.03,.07),M(r.choice(['f0d8a0','d8b070','fff0c8','c89058']),.8),10)
    def fsh(x,y,z,s,c,d):
        ball((x,y,z),(.17*s,.115*s,.07*s),shiny(c)); slab([(x-.13*s,y),(x-.30*s,y+.13*s),(x-.26*s,y),(x-.30*s,y-.13*s)],.02,shiny(d),z,.005); slab([(x-.06*s,y+.09*s),(x+.05*s,y+.09*s),(x-.05*s,y+.19*s)],.02,shiny(d),z,.005); ball((x+.10*s,y+.03*s,z+.06*s),.028*s,M('ffffff',.3)); ball((x+.112*s,y+.03*s,z+.082*s),.015*s,M('100818',.2))
    fsh(.36,1.52,.14,1.15,'ff8420','ffb040'); fsh(-.30,1.70,.0,.9,'ffd030','fff080'); fsh(-.1,1.22,.2,.8,'f04868','ff90a0'); g=leafm('48c858','188048')
    for x,h,q in((-.62,.72,0),(-.50,.50,1),(-.70,.46,2),(.66,.58,3),(.56,.40,4)): leaf_([(x,.92,-.05),(x+.12,.92+h*.4,0),(x-.12,.92+h*.75,.02),(x+.03,.92+h,0)],.055,g)
    ball((.16,.98,.05),(.17,.12,.12),M('8c80a8',.8)); ball((.34,.95,.10),(.10,.08,.09),M('a498c0',.8)); [ball((.52+.02*math.sin(i*2),1.10+i*.13,.12),.022+.004*i,mat('bub','e8faff',.05,emit='c0ecff',power=.7),12) for i in range(6)]
    gl=mat('glass','d8f4ff',.03,.6,alpha=.10); box((0,1.42,.41),(1.74,1.14,.02),gl,.005); [box((x,1.42,.40),(.035,1.12,.035),mat('edge','c8f0ff',.1,alpha=.55),.01) for x in(-.86,.86)]; slab([(-.70,1.62),(-.56,1.62),(-.30,1.90),(-.44,1.90)],.002,mat('shine','ffffff',.3,emit='ffffff',power=.5,alpha=.35),.425,0)
    if NIGHT[0]: lamp_((0,1.7,.8),'70c8ff',14)
@thing
def fireplace():
    s=mat('stone1','b0a0a8',.85,noise=('7c7084',2.4,.8,3)); r=R_(2)
    for j in range(7):
        x=-1.5+(j%2)*.1
        while x<1.5: w=r.uniform(.4,.7); w=min(w,1.5-x); (j>3 or abs(x+w/2)>.72) and box((x+w/2,.17+j*.33,0),(w-.03,.31,.8),mat(f'st{r.randrange(4)}',['b8a8b0','a090a0','c4b4b4','948898'][r.randrange(4)],.85,noise=('706478',3,.6)),.05); x+=w
    box((0,.7,-.32),(1.6,1.4,.1),M('1c1420',.95),.01); box((0,2.42,.05),(3.4,.18,1.05),wood('8c4c24','54280f'),.05); box((0,.03,.4),(3.0,.08,1.0),s,.03); [tube([(x-.45,.18+k*.16,.1+k*.05),(x+.45,.18+k*.18,.12)],.09,wood('6c3c1c')) for k,x in enumerate((-.05,.08))]
    fire((0,.3,.12),.8); [lathe([(.02,0),(.09,.03),(.05,.12),(.05,.3)],metal('ffcc48'),(x,2.51,.1),20) for x in(-1.3,1.3)]; [lathe([(.05,.3),(.05,.62)],M('fff4e0',.6),(x,2.51,.1),16) for x in(-1.3,1.3)]; [ball((x,3.2,.1),(.035,.08,.035),glow('ffc040',6)) for x in(-1.3,1.3)]; lamp_((0,.6,.7),'ff9030',50)
def fire(p,s=1.):
    x,y,z=p
    for c,k,q,d in(('ff4810',1.,3.,0),('ff9818',.72,5.,.10),('fff080',.42,7.,.20)): [lathe([(.02,0),(.16*k,.12),(.13*k,.34),(.05*k,.62),(.004,.80)],glow(c,q),(x+a*s,y,z+d*s),16,s=(s*k**.3,s*h*k**.5,s*k**.3),roll=t) for a,h,t in((-.22,.75,-10),(0,1.1,3),(.22,.8,12))]
# ================================================================== garden
def leaves(L,m,n=260,size=.17,seed=1,p=(0,0,0),light=None):
    """lumps covered with leaves: [(x,y,z,r)]"""
    r=R_(seed); V=[];F=[]; D=np.array([(0,-1,0),(.5,-.25,.12),(.42,.45,.10),(0,1,0),(-.42,.45,.10),(-.5,-.25,.12)],float); tot=sum(q[3]**2 for q in L)
    for x,y,z,q in L:
        ball((x+p[0],y+p[1],z+p[2]),(q*.93,q*.90,q*.93),m,24)
        for i in range(int(n*q*q/tot*3.2)):
            u=r.uniform(-1,1); a=r.uniform(0,6.283); h=math.sqrt(1-u*u); N=np.array([h*math.sin(a),u,h*math.cos(a)]); 
            if N[2]<-.45: continue
            c=np.array([x,y,z])+N*q*r.uniform(.90,1.04); t=np.cross(N,[0,1,0]); t=t/(np.linalg.norm(t)+1e-6); d=np.cross(N,t); d=d if d[1]<0 else -d; b=r.uniform(-.7,.7); U=-(d*math.cos(b)+t*math.sin(b)); W=np.cross(U,N); N2=N*.75+U*-.5; k=len(V); s=size*r.uniform(.75,1.25)
            V+=[tuple(c+np.array(p)+(W*e[0]+U*-e[1]*.9+N2*(e[2]+.35*(e[1]+1)*.5))*s) for e in D]; F.append([k+j for j in range(6)])
    return obj('leaves',V,F,m,False)
@thing
def tree(fruit='f03040',seed=2,c='46b43c',d='1c7c30'):
    b=mat('bark','96602f',.85,noise=('5c3616',5,.8,4),bump=(7,.6)); lathe([(.42,0),(.27,.22),(.21,.8),(.20,1.4),(.24,2.0)],b,n=20); [tube([(0,1.5,0),(x*.5,2.0,z*.5),(x,2.6,z)],[.14,.10,.06],b) for x,z in((-.8,.1),(.8,0),(.1,-.6))]
    L=[(0,3.35,0,1.12),(-1.02,2.72,.12,.80),(1.02,2.78,.05,.80),(.1,2.55,.45,.72),(-.35,3.0,.5,.7),(.55,3.4,.35,.7)]; leaves(L,leafm(c,d),330,.20,seed)
    if fruit: r=R_(seed); [(ball((x,y,z),.125,shiny(fruit)),tube([(x,y+.1,z),(x+.03,y+.2,z)],.015,b,8)) for x,y,z in((-.95,2.75,.86),(.55,3.45,1.05),(1.15,2.55,.75),(.1,2.35,1.16),(-.42,3.55,1.0))]
@thing
def bush(c='4cbc40',d='1c8434',fl='ff9cc8',seed=1):
    L=[(0,.42,0,.66),(-.66,.30,.08,.46),(.68,.32,.04,.46)]; leaves(L,leafm(c,d),230,.16,seed)
    if fl: r=R_(seed); [flower_((x,y,z),.10,fl) for x,y,z in((-.75,.52,.42),(-.18,.78,.52),(.36,.56,.60),(.86,.50,.36),(-.38,.28,.62),(.1,.24,.66))]
def flower_(p,s,c,m='ffe060',n=5,pitch=70): x,y,z=p; [ball((x+s*math.sin(a),y+s*math.cos(a)*math.sin(math.radians(pitch)),z+s*math.cos(a)*math.cos(math.radians(pitch))*-.3),(s*.72,s*.72,s*.3),M(c,.6),12) for a in np.linspace(0,6.283,n,False)]; ball((x,y,z+s*.25),s*.5,M(m,.6),12)
@thing
def sunflower():
    g=leafm('48b040','207c30'); tube([(0,0,0),(.05,.9,0),(0,1.95,.05)],.055,g); leaf_([(0,.55,0),(.4,.95,.1),(.8,.75,.15)],.18,g); leaf_([(0,.85,0),(-.4,1.25,.1),(-.8,1.05,.15)],.18,g)
    for k,(n,r,c) in enumerate(((13,.52,'ffb010'),(13,.46,'ffd428'))): ring(n,1,lambda a,b,t:leaf_([(a*.18,2.15+b*.18,.10+k*.03),(a*.36,2.15+b*.36,.18+k*.04),(a*r*1.12,2.15+b*r*1.12,.10+k*.05)],.115,M(c,.6),6),k*.24)
    ball((0,2.15,.12),(.27,.27,.12),mat('seeds','6c3c18',.9,noise=('3c1c08',14,.9),bump=(20,.8)))
@thing
def fence(n=4):
    w=M('fffcf4',.6); [slab([(x-.13,0),(x+.13,0),(x+.13,.95),(x,1.14),(x-.13,.95)],.10,w,0,.025) for x in np.arange(n)*.5-(n-1)*.25]; [box((0,y,-.09),(n*.5,.13,.07),w,.02) for y in(.36,.76)]
def roof_(W,D,y0,h,m,over=.35,rows=7,cols=9,snow=None,ridge=None):
    """two slopes of round tiles; the ridge runs along x"""
    L=math.hypot(D/2+over,h); a=math.degrees(math.atan2(h,D/2+over)); X=W+2*over
    for sd in(1,-1):
        box((0,y0+h/2-.02-over*.0,sd*(D/2+over)/2),(X,.10,L),wood('7c4826'),.02,pitch=sd*a)
        if snow: continue
        for j in range(rows):
            for i in range(cols+(j%2)):
                t=(j+.35)/rows; x=-X/2+(i+(.5 if not j%2 else 0))*X/cols; z=sd*(D/2+over)*(1-t); y=y0+h*t+.05
                if abs(x)>X/2-.02: continue
                c=lathe([(X/cols*.56,-.035),(X/cols*.56,.035)],m,(0,0,0),20,smooth=True); c.scale=(1,1,1); place(c,(x,y,z),0,(1,1,L/rows/(X/cols)*1.55),pitch=sd*(a-5))
    if not snow: tube([(-X/2-.02,y0+h+.08,0),(X/2+.02,y0+h+.08,0)],.10,ridge or m)
def window_(x,y,z,w=.8,h=.85,fr='fffaf0',sill=1):
    f=M(fr,.6); box((x,y,z),(w,h,.05),pane(),.01); [box((x+s*(w/2+.03),y,z+.03),(.09,h+.14,.10),f,.02) for s in(-1,1)]; [box((x,y+s*(h/2+.03),z+.03),(w+.14,.09,.10),f,.02) for s in(-1,1)]; box((x,y,z+.03),(.05,h,.06),f,.01); box((x,y,z+.03),(w,.05,.06),f,.01); sill and box((x,y-h/2-.09,z+.09),(w+.26,.09,.24),f,.03)
def door_(x,z,c='9c5426',w=.85,h=1.45): f=M('fffaf0',.6); box((x,h/2,z),(w,h,.08),wood(c,'643414'),.02); [box((x+s*(w/2+.05),h/2,z+.02),(.11,h+.1,.12),f,.02) for s in(-1,1)]; box((x,h+.05,z+.02),(w+.22,.12,.14),f,.03); [box((x,h*q,z+.05),(w*.62,h*.30,.03),wood('b0683a','783f1a'),.02) for q in(.30,.70)]; ball((x+w*.36,h*.47,z+.08),.05,metal('ffd060'))
@thing
def cottage(wall='ffecc4',roof='e04434',door='3878c8',chim=1,snow=0,wd=0,box_=1):
    W,D,Hh=3.5,2.6,2.05; w=mat('wall'+wall,wall,.9,noise=(tuple(v*.86 for v in rgb(wall)),2.,.5)) if not wd else None
    if wd: [tube([(-W/2-.12,.14+i*.27,z),(W/2+.12,.14+i*.27,z)],.145,wood('b06c38','70401c',3.)) for i in range(8) for z in(D/2-.06,)]; [tube([(x,.14+i*.27,D/2+.1),(x,.14+i*.27,-D/2-.1)],.145,wood('b06c38','70401c',3.)) for i in range(8) for x in(-W/2,W/2)]; box((0,Hh/2,0),(W-.1,Hh,D-.2),wood('8c5028'),.02)
    else: box((0,Hh/2,0),(W,Hh,D),w,.05); box((0,.14,0),(W+.10,.28,D+.10),mat('foot','b0a4a8',.9,noise=('80747c',4,.7)),.05); [box((x,Hh/2+.1,D/2),(.14,Hh-.3,.10),wood('8c5028','5c3014'),.02) for x in(-W/2+.05,W/2-.05)]
    h=1.45; m=M(roof,.55,noise=(tuple(v*.72 for v in rgb(roof)),1.7,.5)); 
    for x in(-W/2+.02,W/2-.02): slab([(D/2,Hh-.03),(0,Hh+h-.08),(-D/2,Hh-.03)][::-1],.08,wood('b06c38') if wd else w,0,.005).matrix_world=Matrix.Translation(B((x,0,0)))@Matrix.Rotation(math.radians(90),4,'Z')
    roof_(W,D,Hh-.24,h+.2,m,snow=snow)
    if snow: X=W+.75; r=R_(4); L=[(x,Hh-.10+(h+.2)*t+.10,s*(D/2+.35)*(1-t),(.34,.17,.32)) for s in(1,-1) for t in np.linspace(0,1,10) for x in np.arange(-X/2,X/2+.01,.30)]; blob(L,snowm(),.10,th=.5); [lathe([(.05,0),(.035,-.18),(.004,-.18-r.random()*.25)],mat('ice','d0f0ff',.05,.7,alpha=.8),(x,Hh-.20,D/2+.40),10) for x in np.arange(-X/2+.1,X/2,.31)]
    door_(0,D/2+(.10 if wd else .02),door); window_(-1.15,1.22,D/2+(.10 if wd else .02),.72,.75); window_(1.15,1.22,D/2+(.10 if wd else .02),.72,.75)
    if box_ and not snow: [(box((x,.68,D/2+.16),(.86,.18,.24),wood('8c5028'),.02),[flower_((x-.3+i*.2,.86,D/2+.22),.07,c) for i,c in enumerate(('ff6090','ffd040','ff6090','ffffff'))],[ball((x-.34+i*.17,.78,D/2+.18),.09,leafm('48b040','207c30'),10) for i in range(5)]) for x in(-1.15,1.15)]
    if chim: bricks_((.95,Hh+.95,-.35),(.52,1.5,.52),'c05848'); box((.95,Hh+1.72,-.35),(.66,.12,.66),M('d8ccd0',.8),.03); lathe([(.15,0),(.13,.26)],M('e07848',.7),(.95,Hh+1.76,-.35),20); snow and blob([(.95+a,Hh+1.82,-.35+b,.2) for a in(-.18,.18) for b in(-.18,.18)],snowm(),.08)
def snowm(): return mat('snow','f0f7ff',.8,.2,bump=(5,.12))
def bricks_(p,s,c,rows=None,mc='e8d8d0'):
    """a pier of single bricks"""
    x,y,z=p; W,Hh,D=s; n=rows or max(2,int(Hh/.2)); h=Hh/n; box(p,(W-.05,Hh,D-.05),M(mc,.95),.01); r=R_(int(W*100+Hh*10)); m=[mat(f'br{c}{i}',tuple(min(1,v*q) for v in rgb(c)),.8,noise=(tuple(v*.7 for v in rgb(c)),6,.5)) for i,q in enumerate((.85,1.,1.12))]
    for j in range(n):
        k=max(1,round(W/.42)); X=-W/2+(W/k/2 if j%2 else 0); q=[(X+i*W/k,W/k) for i in range(k if not j%2 else k-1)]; q=q+([(-W/2,W/k/2),(W/2-W/k/2,W/k/2)] if j%2 else [])
        for a,w in q: box((x+a+w/2,y-Hh/2+(j+.5)*h,z),(w-.035,h-.035,D),r.choice(m),.02,seg=2)
@thing
def shroom(c='f03848',s_='fff4e0'):
    lathe([(.26,0),(.19,.2),(.17,.45),(.2,.62)],M('fff0dc',.7),n=24); lathe([(.18,.54),(.55,.52),(.66,.60),(.62,.80),(.42,1.02),(.18,1.12),(.01,1.14)],shiny(c),n=40,sub=1)
    for a,u in((0,.55),(1.1,.35),(-1.1,.42),(2.2,.5),(-2.2,.45),(.2,.95)): h=.60+.50*u**.8; q=.64*math.sqrt(max(.02,1-u**2.2)); ball((q*math.sin(a),h,q*math.cos(a)),(.115,.10,.07),M(s_,.6),16,yaw=math.degrees(a),pitch=-u*60)
@thing
def tulips():
    box((0,.20,0),(1.9,.40,.62),wood('b87840','7c4a22'),.04); box((0,.39,0),(1.72,.05,.46),M('5c3820',.95),.01); g=leafm('48b848','207c30'); r=R_(5)
    for i,c in enumerate(('f04058','ffc828','f078b0','f04058','ffc828','f078b0')):
        x=-.75+i*.3; z=.12*(-1)**i; h=.75+r.random()*.35; tube([(x,.4,z),(x+.03,.4+h*.5,z),(x,.4+h,z)],.025,g,8); leaf_([(x,.4,z),(x+.12,.7,z+.06),(x+.18,1.0,z+.05)],.06,g); leaf_([(x,.4,z),(x-.12,.65,z+.05),(x-.18,.95,z)],.06,g); lathe([(.03,0),(.12,.06),(.135,.16),(.10,.28)],shiny(c),(x,.36+h,z),18); [ball((x+.075*math.sin(a),.62+h,z+.075*math.cos(a)),(.05,.08,.03),shiny(c),10,yaw=math.degrees(a)) for a in(0,2.1,4.2)]
@thing
def birdhouse():
    lathe([(.10,0),(.08,2.1)],wood('b07840'),n=16); box((0,2.10,.10),(1.25,.10,1.25),wood('d89850','a06830'),.03); b=wood('58b0f0','3c88c8',2.); box((0,2.55,0),(.96,.8,.8),b,.03); slab([(-.48,2.94),(.48,2.94),(0,3.42)],.8,b,0,.02); r=M('e84838',.5); rr=M('ff7860',.5)
    for sd in(1,-1): slab([(sd*x,y) for x,y in((0,3.44),(.78,2.72),(.78,2.86),(0,3.60))][::sd],1.16,r,0,.03); slab([(sd*x,y) for x,y in((.70,2.72),(.84,2.67),(.84,2.80),(.70,2.93))][::sd],1.22,rr,0,.02)
    tube([(0,3.58,-.62),(0,3.58,.62)],.075,rr,14)
    lathe([(.24,0),(.24,.03),(.18,.04)],M('fff0d0',.6),(0,2.62,.40),32,pitch=90); lathe([(.18,0),(.18,.045)],M('281410',.9),(0,2.62,.40),32,pitch=90); tube([(0,2.32,.40),(0,2.32,.66)],.035,wood('e8b068'),10)
@thing
def log(sn=0):
    b=mat('bark','96602f',.85,noise=('5c3616',5,.8,4),bump=(7,.6)); tube([(-1.1,.42,0),(0,.44,0),(1.1,.42,0)],.42,b,32); [(lathe([(.36,0),(.36,.02)],M('f0c890',.8),(s*1.11,.42,0),32,yaw=s*90,pitch=90),[lathe([(q,0),(q,.03),(q-.03,.03)],M('c08c50',.8),(s*1.11,.42,0),32,yaw=s*90,pitch=90) for q in(.10,.20,.30)]) for s in(-1,1)]; tube([(.35,.8,.1),(.45,1.08,.18)],[.10,.07],b); [shroom((x,y,z),0,q) for x,y,z,q in((-.45,.80,.15,.34),(-.18,.82,.05,.24))] if not sn else blob([(x,.80,0,(.3,.13,.32)) for x in np.arange(-.9,1,.3)],snowm(),.08)
# ================================================================== rooftops
@thing
def chimney(c='c85a48'):
    bricks_((0,.95,0),(1.05,1.9,.9),c); box((0,1.96,0),(1.28,.16,1.12),M('c0b4c8',.8),.04); box((0,.08,0),(1.2,.16,1.05),M('a89cb4',.8),.03); [(lathe([(.17,0),(.14,.5),(.18,.52),(.18,.60),(.13,.60),(.12,.3)],M('e88048',.7),(x,2.02,0),24)) for x in(-.27,.27)]
@thing
def tank():
    s=metal('687094',.5); [tube([(x*1.15,0,z*1.15),(x,1.5,z)],.07,s) for x in(-.7,.7) for z in(-.5,.5)]; [tube([(a*.8,.35,z),(-a*.74,1.35,z)],.035,s,8) for a in(-1,1) for z in(.53,)]; lathe([(1.12,1.45),(1.12,1.55)],s,n=40)
    for i in range(22): a=i*2*math.pi/22; box((.98*math.sin(a),2.35,.98*math.cos(a)),(.275,1.6,.10),wood(['b87840','a86c34','c4864c'][i%3],'704018'),.025,yaw=math.degrees(a))
    [lathe([(1.045,y),(1.045,y+.09)],s,n=44) for y in(1.75,2.35,2.92)]; lathe([(1.22,3.12),(1.20,3.18),(.05,3.95),(.01,3.96)],M('c85048',.55,noise=('903030',2,.5)),n=40); ball((0,4.0,0),.09,s)
@thing
def antenna():
    s=metal('c0c8e0',.3); lathe([(.22,0),(.22,.06),(.05,.10)],s,n=20); tube([(0,.05,0),(0,1.5,0),(0,2.9,0)],.04,s); [(box((0,y,0),(w,.045,.045),s,.01),[ball((q*w/2,y,0),.045,shiny('f04848'),10) for q in(-1,1)]) for y,w in((2.75,1.5),(2.42,1.2),(2.10,.9))]; box((0,2.42,0),(.05,.05,.5),s,.01)
@thing
def acunit():
    b=M('dfe4f0',.45); box((0,.62,0),(1.5,1.1,.9),b,.08); [box((x,.05,0),(.16,.12,.8),M('585c78',.6),.02) for x in(-.55,.55)]; lathe([(.45,0),(.45,.03),(.40,.04)],M('a8b0c8',.5),(-.18,.62,.45),40,pitch=90); lathe([(.40,0),(.40,.02)],M('383c58',.8),(-.18,.62,.45),40,pitch=90)
    for i in range(5): a=i*1.2566; box((-.18+.2*math.sin(a),.62+.2*math.cos(a),.48),(.16,.32,.02),M('7880a0',.5),.01,roll=math.degrees(a)+18)
    [tube([(-.18+q*math.sin(a),.62+q*math.cos(a),.52) for a in np.linspace(0,6.283,24)],.011,b,6) for q in(.12,.24,.36)]; ball((-.18,.62,.51),(.07,.07,.03),b); [box((.52,.85-i*.09,.455),(.30,.035,.02),M('9098b4',.5),.005) for i in range(6)]
@thing
def tower(c='9080c8',fl=4,seed=3):
    r=R_(seed); W,D=3.0,2.2; h=1.25; Hh=fl*h+.5; m=mat('tw'+c,c,.85,noise=(tuple(v*.74 for v in rgb(c)),1.4,.6,3)); box((0,Hh/2,0),(W,Hh,D),m,.05); t=M(tuple(min(1,v*1.25) for v in rgb(c)),.7); box((0,Hh,0),(W+.3,.30,D+.3),t,.06); box((0,.15,0),(W+.12,.3,D+.12),t,.05); [box((x,Hh/2,D/2),(.18,Hh,.12),t,.03) for x in(-W/2+.06,W/2-.06)]
    for j in range(fl):
        j and box((0,j*h+.28,D/2),(W,.08,.14),t,.02)
        for i in range(3): x=-.92+i*.92; lit=r.random()<.6; f=M('f4ecff',.6); box((x,j*h+.92,D/2+.01),(.52,.72,.04),glow('ffd878',2.6 if NIGHT[0] else 1.1) if lit else mat('dark','3c4c80',.1,.6),.01); [box((x+s*.29,j*h+.92,D/2+.04),(.07,.84,.09),f,.02) for s in(-1,1)]; [box((x,j*h+.92+s*.39,D/2+.04),(.66,.07,.10),f,.02) for s in(-1,1)]; box((x,j*h+.92,D/2+.04),(.04,.72,.05),f,.01)
@thing
def vent():
    s=metal('a8b4d0',.45); k=metal('7884a8',.5); box((0,.14,0),(.95,.28,.95),k,.05); lathe([(.30,.28),(.30,1.05)],s,n=28); [lathe([(.34,y),(.34,y+.07)],k,n=28) for y in(.42,.92)]; ball((0,1.36,0),(.56,.46,.56),s); [lathe([(.565-.01*abs(i),1.36+i*.12),(.565-.01*abs(i),1.40+i*.12)],k,n=28) for i in(-1,0,1)]; lathe([(.10,1.78),(.10,1.90),(.01,1.92)],shiny('f04848'),n=16)
@thing
def planter():
    w=wood('d89850','9c6030',1.6); box((0,.34,0),(2.3,.62,.8),w,.06); [box((x,.34,.02),(.16,.70,.86),wood('b87038','804820',1.6),.04) for x in(-1.0,0,1.0)]; box((0,.64,0),(2.1,.06,.66),M('6c4028',.9),.02); r=R_(4); g=[M(c,.8) for c in('48b838','64d048','38a030')]
    for i in range(46): x,z=r.uniform(-1.0,1.0),r.uniform(-.25,.35); h=r.uniform(.3,.62); leaf_([(x,.62,z),(x+r.uniform(-.1,.1),.62+h*.6,z+.05),(x+r.uniform(-.26,.26),.62+h,z+.16)],.09,g[i%3],6)
    for x,y,c in((-.82,1.24,'f04860'),(-.42,1.40,'ffd040'),(0,1.26,'f878b8'),(.42,1.42,'f04860'),(.84,1.24,'ffd040')): tube([(x,.62,.1),(x,y,.12)],.028,g[2],8); [ball((x+.13*math.sin(a),y+.13*math.cos(a),.18),(.095,.095,.05),M(c,.6),14) for a in np.linspace(0,6.283,6)[:-1]]; ball((x,y,.23),.075,M('fff0b0',.6),12)
@thing
def topiary():
    t=M('e0703c',.7); lathe([(.36,0),(.46,.50),(.52,.52),(.52,.66),(.44,.66),(.40,.58),(.01,.56)],t,n=32); tube([(0,.5,0),(0,1.2,0)],.07,wood('9c6030')); r=R_(6); g=[M(c,.8) for c in('40b838','58cc44','309c30')]; ball((0,1.62,0),.52,g[2])
    for i in range(150): a,b=r.uniform(0,6.283),math.acos(r.uniform(-1,1)); d=(math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)); ball((d[0]*.52,1.62+d[1]*.52,d[2]*.52),r.uniform(.10,.15),g[i%3],10)
@thing
def washing():
    s=metal('b0b8d0'); [(lathe([(.18,0),(.18,.05),(.05,.08)],s,(x,0,0),16),tube([(x,0,0),(x,1.2,0),(x,2.35,0)],.045,s),box((x,2.3,0),(.05,.05,.7),s,.01)) for x in(-1.6,1.6)]; tube([(-1.6,2.3,.1),(0,2.16,.1),(1.6,2.3,.1)],.014,M('fff8e8',.8),6)
    for x,w,h,c,d in((-1.05,.72,.85,'f04858','ffffff'),(-.10,.62,.62,'48a0f0','ffffff'),(.92,.80,1.0,'ffc838','ffffff')):
        n=14; V=[];C=[]
        for j in range(9):
            for i in range(n+1): u=i/n; v=j/8; V.append((x+(u-.5)*w,2.22-.04*math.sin(u*3.14)-v*h,.1+.07*math.sin(u*9+v*2)*v+.02)); C.append(rgb(c) if int(v*8)%2==0 else rgb(d))
        F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(8) for i in range(n)]; o=obj('cloth',V,F,mat('stripe',vertex=True,rough=.95,spec=.1),col=C); o.modifiers.new('q','SOLIDIFY').thickness=.03; [box((x+s*w*.4,2.24,.12),(.05,.14,.05),wood('e8b068'),.01) for s in(-1,1)]
@thing
def dish():
    s=metal('b8c0d8',.35); lathe([(.36,0),(.36,.08),(.09,.14),(.08,.9)],s,n=28); o=lathe([(.02,0),(.35,.05),(.68,.20),(.92,.42),(.90,.44),(.66,.24),(.34,.09),(.01,.04)],M('f0f4ff',.35),(0,1.35,.05),48); place(o,(0,1.25,.05),20,1,pitch=62); tube([(0,1.3,.1),(.22,1.75,.75)],.03,s,8); ball((.22,1.75,.75),.09,shiny('f04848'))
@thing
def skylight():
    box((0,.22,0),(2.1,.44,1.3),M('8c84a8',.7),.04)
    for sd in(1,): box((0,.72,.18),(1.9,.05,1.12),glow('ffd878',2.4 if NIGHT[0] else 1.3),.01,pitch=50); [box((x,.74,.19),(.06,.09,1.16),M('f4ecff',.6),.02,pitch=50) for x in(-.95,-.32,.32,.95)]; [box((0,.72+q*.42,.18-q*.36),(1.96,.09,.09),M('f4ecff',.6),.02) for q in(-1,0,1)]
    slab([(.60,.44),(-.60,.44),(-.24,1.14)],.06,M('a89cc4',.7),0,.01).matrix_world=Matrix.Translation(B((.98,0,0)))@Matrix.Rotation(math.radians(90),4,'Z')
# ================================================================== harbour
@thing
def light(rail=1):
    w,r=M('fffaf4',.6),M('e83838',.55); H_=[(1.0,.35),(.62,4.6)]; f=lambda y:1.0-(y-.35)*.0895; box((0,.17,0),(2.3,.34,2.3),mat('rockb','8c90a8',.9,noise=('60647c',2,.7)),.10)
    for i in range(5): y0,y1=.35+i*.85,.35+(i+1)*.85; lathe([(f(y0),y0),(f(y1),y1)],[r,w][i%2],n=48)
    d=M('485478',.5); lathe([(.80,4.60),(.95,4.70),(.95,4.80)],d,n=48); rail and (ring(12,.88,lambda a,b,t:tube([(a,4.8,b),(a,5.12,b)],.022,w,6)),tube([(.88*math.sin(a),5.12,.88*math.cos(a)) for a in np.linspace(0,6.283,40)],.026,w,8)); lathe([(.46,4.80),(.46,5.55)],glow('ffe890',5 if NIGHT[0] else 1.4),n=32); ring(6,.48,lambda a,b,t:box((a,5.17,b),(.05,.75,.05),d,.01)); lathe([(.66,5.52),(.62,5.62),(.10,6.15),(.01,6.18)],r,n=40); ball((0,6.22,0),.09,metal('ffd060'))
    box((0,.98,.93),(.44,.86,.14),wood('8c5028'),.04); [box((0,y,f(y)+.01),(.26,.36,.10),pane(),.03) for y in(2.2,3.5)]
    if NIGHT[0]: lamp_((0,5.2,1.6),'ffe0a0',90)
@thing
def boat(sail='ffffff',st='f08030',hull='fffaf0',low='d83038'):
    V=[];n=24;Pf=[(0,.02),(.35,.10),(.62,.42),(.72,.78),(.66,.78),(.56,.46),(.30,.18),(0,.14)]
    for i in range(n+1):
        t=i/n*2-1; w=max(.02,(1-abs(t)**2.6)**.6)*(1 if t<0 else .97); rise=.30*t*t*(1.25 if t>0 else .8)
        for x,y in Pf: V.append((t*1.75,y+(.78-y)*.62*abs(t)**3+rise,x*w))
        for x,y in Pf: V.append((t*1.75,y+(.78-y)*.62*abs(t)**3+rise,-x*w))
    k=len(Pf); F=[]; C=[]
    for i in range(n):
        for j in range(k-1): a=i*2*k+j; b=a+2*k; F+=[(a,b,b+1,a+1),(a+k,a+k+1,b+k+1,b+k)]
    for v in V: C.append(rgb(low) if v[1]<.44+.34*(v[0]/1.75)**2 else rgb(hull))
    o=obj('hull',V,F,mat('hullv',vertex=True,rough=.4,spec=.4),col=C); q=o.modifiers.new('w','WELD'); q.merge_threshold=.004; box((0,.50,0),(2.5,.06,.95),wood('d8a060','a87038'),.02); [tube([(-1.72,1.02 if s else 1.02,0)]+[(t*1.72,.80+.30*t*t*(1.25 if t>0 else .8),s*.70*max(.02,(1-abs(t)**2.6)**.6)) for t in np.linspace(-.95,.95,12)]+[(1.74,1.16,0)],.05,wood('a05c2c'),8) for s in(-1,1)]
    tube([(-.05,.4,0),(-.05,2.2,0),(-.05,4.0,0)],[.07,.06,.045],wood('b87840')); tube([(-.05,1.16,0),(1.45,1.10,0)],.045,wood('b87840'))
    def cl(P,c,bulge):
        a,b,c_=[np.array(p,float) for p in P]; n=14; V=[];C=[];I={}
        for i in range(n+1):
            for j in range(n+1-i): u,v=i/n,j/n; p=a*(1-u-v)+b*u+c_*v; w=27*u*v*(1-u-v); p=p+np.array([0,0,bulge])*w; I[i,j]=len(V); V.append(p); C.append(rgb(c) if int(v*7)%2 else rgb(sail))
        F=[(I[i,j],I[i+1,j],I[i,j+1]) for i in range(n) for j in range(n-i)]+[(I[i+1,j],I[i+1,j+1],I[i,j+1]) for i in range(n) for j in range(n-i-1)]; o=obj('sail',V,F,mat('sailv',vertex=True,rough=.9,spec=.1),col=C); o.modifiers.new('q','SOLIDIFY').thickness=.03
    cl([(.02,1.22,0),(1.42,1.18,0),(.0,3.85,0)],st,.30); cl([(-.12,1.10,0),(-1.62,1.12,0),(-.10,3.55,0)],sail,.25); slab([(-.05,3.98),(-.62,3.84),(-.05,3.70)],.03,M('f03040',.6),0,.005)
@thing
def barrel(c='b87038',b='586080',sn=0):
    P=[(.36,0),(.44,.22),(.485,.5),(.485,.6),(.44,.88),(.36,1.10)]
    for i in range(16):
        a=i*2*math.pi/16; V=[];F=[]; q=math.pi/16*.93
        for r,y in P: V+=[(r*math.sin(a+s*q),y,r*math.cos(a+s*q)) for s in(-1,-.33,.33,1)]
        for j in range(len(P)-1): F+=[(j*4+k,j*4+k+1,j*4+5+k,j*4+4+k) for k in range(3)]
        obj('stave',V,F,wood([c,tuple(v*.88 for v in rgb(c)),tuple(min(1,v*1.1) for v in rgb(c))][i%3],'6c3c18'))
    lathe([(.34,.02),(.40,.3),(.45,.55),(.40,.8),(.34,1.06),(.01,1.06)],M('5c3418',.9),n=32); m=metal(b,.4); [lathe([(r,y),(r2,y+.09)],m,n=40) for r,r2,y in((.405,.44,.10),(.485,.50,.36),(.50,.485,.66),(.44,.405,.91))]
@thing
def shack(): cottage((0,0,0),0,1,wall='78c8e8',roof='f0b030',door='e05838',chim=0,box_=0); box((0,2.10,1.70),(1.5,.56,.10),wood('fff0d0','e0c898'),.03); fish_((0,2.10,1.79),.36,'3880d8','2c60b0')
@thing
def umbrella():
    tube([(0,0,0),(0,1.2,0),(0,2.4,0)],.045,M('fff8e8',.6)); n=8
    for i in range(n):
        V=[];k=7;q=5
        for j in range(k+1):
            t=j/k; r=1.28*math.sin(t*1.38)/math.sin(1.38); y=2.45-.72*(1-math.cos(t*1.38))/(1-math.cos(1.38))
            for l in range(q+1): a=(i+l/q)*2*math.pi/n; s=1-.05*math.sin(l/q*math.pi)*t; V.append((r*s*math.sin(a),y-.05*math.sin(l/q*math.pi)*0,r*s*math.cos(a)))
        F=[(j*(q+1)+l,(j+1)*(q+1)+l,(j+1)*(q+1)+l+1,j*(q+1)+l+1) for j in range(k) for l in range(q)]; o=obj('u',V,F,cloth(['f03848','fffaf0'][i%2])); o.modifiers.new('q','SOLIDIFY').thickness=.03
    ball((0,2.50,0),.08,shiny('ffc838'))
@thing
def bollard(): m=M('3c4468',.45); lathe([(.36,0),(.36,.06),(.26,.10),(.22,.55),(.24,.62),(.38,.68),(.38,.84),(.28,.94),(.01,.97)],m,n=36); [tube([((.265+.01*i%2)*math.sin(a),.22+i*.085+.01*math.sin(a),.265*math.cos(a)) for a in np.linspace(0,6.283,22)],.05,mat('rope','ecc890',.9,noise=('c08c50',9,.8)),10) for i in range(4)]
@thing
def anchor():
    m=metal('485878',.4); tube([(0,.35,0),(0,1.4,0),(0,2.4,0)],.10,m); tube([(-1.0,.95,0),(-.85,.45,0),(-.4,.14,0),(0,.08,0),(.4,.14,0),(.85,.45,0),(1.0,.95,0)],[.05,.09,.11,.13,.11,.09,.05],m); [slab([(s*1.02,1.22),(s*.72,.82),(s*1.22,.72)][::s],.14,m,0,.03) for s in(-1,1)]; tube([(-.6,2.05,0),(.6,2.05,0)],.08,m); [ball((x,2.05,0),.12,m) for x in(-.62,.62)]; tube([(.20*math.sin(a),2.60+.20*math.cos(a),0) for a in np.linspace(0,6.283,20)],.055,m,10); tube([(.18,2.55,.05),(.5,2.0,.25),(.25,1.4,.22),(-.3,1.0,.2),(-.2,.5,.28),(.5,.12,.4),(1.3,.05,.3)],.05,mat('rope','ecc890',.9,noise=('c08c50',9,.8)),10)
@thing
def nets(): crate((-.45,0,-.1),6); crate((.62,0,.1),-8,.9); crate((-.42,1.0,-.1),-10,.88); [ball((x,y,z),.14,shiny(c)) for x,y,z,c in((.5,1.0,.2,'f07030'),(.74,.99,.12,'fff8f0'),(.62,1.0,-.15,'f07030'))]; fish_((-.42,1.98,.05),.30,'58a8e8','3878c0')
@thing
def palm():
    b=mat('bark2','c08850',.85,noise=('8c5828',5,.7,4)); P=[(0,0,0),(.12,1.2,0),(.02,2.4,0),(-.30,3.4,0)]; from math import comb
    C=[sum(comb(3,i)*t**i*(1-t)**(3-i)*np.array(P[i]) for i in range(4)) for t in np.linspace(0,1,13)]; [lathe([(.20-.007*i,0),(.25-.008*i,.30)],b,tuple(c),16,roll=(7-i*1.9)) for i,c in enumerate(C[:-1])]; T=C[-1]+np.array([0,.2,0]); g=leafm('48b840','1c7c30')
    for i in range(9):
        a=i*.698+.2; d=np.array([math.sin(a),0,math.cos(a)]); Q=[T,T+d*.7+[0,.55,0],T+d*1.4+[0,.35,0],T+d*1.9+[0,-.55,0]]; tube([tuple(q) for q in Q],.03,g,6)
        for j in range(1,15): t=j/15; c=sum(comb(3,k)*t**k*(1-t)**(3-k)*np.array(Q[k]) for k in range(4)); sd=np.array([d[2],0,-d[0]]); l=.62*math.sin(min(1,t*1.05+.12)*3.0)**.7; [leaf_([tuple(c),tuple(c+(sd*s*.5+d*.28)*l+[0,-.06,0]),tuple(c+(sd*s*.85+d*.55)*l+[0,-.32*l-.1,0])],.055,g,4) for s in(-1,1)]
    [ball((T[0]+.17*math.sin(a),T[1]-.08,.17*math.cos(a)),.14,wood('8c5028')) for a in(0,2.1,4.2)]
def fish_(p,s,c,d,yaw=0):
    x,y,z=p; ball((x,y,z),(.52*s,.34*s,.18*s),shiny(c)); slab([(x-.42*s,y),(x-.90*s,y+.36*s),(x-.76*s,y),(x-.90*s,y-.36*s)],.08*s,shiny(d),z,.02*s); slab([(x-.18*s,y+.28*s),(x+.16*s,y+.28*s),(x-.16*s,y+.54*s)],.07*s,shiny(d),z,.02*s); ball((x+.30*s,y+.07*s,z+.13*s),.085*s,M('ffffff',.3)); ball((x+.33*s,y+.07*s,z+.20*s),.045*s,M('100818',.2))
# ================================================================== cellar
@thing
def rack():
    w=wood('7c4420','4a2410'); [box((x,1.2,0),(.14,2.4,1.0),w,.03) for x in(-1.55,0,1.55)]; [box((0,y,0),(3.2,.13,1.0),w,.03) for y in(.08,1.2,2.4)]
    for x in(-.78,.78):
        for y in(.62,1.75):
            for i in range(14): a=i*2*math.pi/14; box((x+.44*math.sin(a),y+.44*math.cos(a),0),(.195,.09,.96),wood(['b87038','a4622e'][i%2],'6c3c18'),.02,roll=math.degrees(a))
            lathe([(.42,0),(.42,.02)],wood('d89850','a06830',4.),(x,y,.44),32,pitch=90); [lathe([(.475,0),(.475,.07)],metal('586080',.4),(x,y,z),36,pitch=90) for z in(.38,-.2)]; lathe([(.07,0),(.05,.10)],wood('6c3c18'),(x,y-.22,.46),14,pitch=90)
@thing
def lantern():
    s=metal('404464',.45); lathe([(.36,0),(.36,.08),(.12,.14),(.07,.2)],s,n=28); tube([(0,.1,0),(0,1.4,0),(0,2.5,0),(.15,3.05,0),(.55,3.12,0),(.78,2.85,0)],.06,s); lathe([(.05,2.82),(.28,2.62),(.30,2.58)],s,(.78,0,0),6); lathe([(.20,2.02),(.25,2.58)],glow('ffc850',5 if not NIGHT[0] else 3),(.78,0,0),6); [tube([(.78+.21*math.sin(a),2.02,.21*math.cos(a)),(.78+.27*math.sin(a),2.58,.27*math.cos(a))],.025,s,6) for a in np.arange(6)*1.0472]; lathe([(.24,1.94),(.26,2.02)],s,(.78,0,0),6); lamp_((.78,2.3,.9),'ffa040',45)
@thing
def pillar(c='7c74b0'):
    s=mat('ps'+c,c,.85,noise=('544c88',2.2,.8,3),bump=(6,.3)); [box((0,.25+.36*i+.18,0),(.98-.0*i,.34,.90),s,.05) for i in range(6)]; box((0,.12,0),(1.45,.26,1.3),s,.06); box((0,2.50,0),(1.35,.20,1.2),s,.06); lathe([(.18,2.6),(.30,2.66),(.60,2.95),(.66,3.05),(.58,3.05),(.40,2.95)],metal('484c70',.4),n=36); fire((0,2.92,0),1.2); lamp_((0,3.6,1.0),'ff9030',70)
@thing
def pipes():
    g=mat('pipe','3cb088',.35,.5,coat=.4); [tube(P,.24,g,24) for P in([(-1.1,0,0),(-1.1,1.4,0),(-1.1,2.1,0),(-.8,2.5,0),(-.2,2.6,0),(.3,2.6,0),(.85,2.5,0),(1.1,2.1,0),(1.1,1.2,0),(1.1,0,0)],)]; o=M('f09038',.35,coat=.4); tube([(-.45,0,.1),(-.45,.8,.1),(-.4,1.2,.1),(0,1.35,.1),(.4,1.2,.1),(.45,.8,.1),(.45,0,.1)],.16,o,20)
    for x in(-1.1,1.1): [lathe([(.33,y),(.33,y+.16)],g,(x,0,0),28) for y in(.04,1.35)]
    lathe([(.34,0),(.34,.12),(.28,.14)],metal('ffcc48'),(0,2.62,.2),36,pitch=90); lathe([(.28,0),(.28,.15)],M('fffaf0',.5),(0,2.62,.2),36,pitch=90); box((.05,2.70,.36),(.03,.22,.01),M('d02830',.5),.002,roll=35); r=shiny('e83040'); tube([(1.1+.24*math.sin(a),1.75+.24*math.cos(a),.36) for a in np.linspace(0,6.283,28)],.05,r,10); [box((1.1,1.75,.36),(.46,.05,.05),r,.01,roll=q) for q in(0,60,120)]; tube([(1.1,1.75,.1),(1.1,1.75,.38)],.05,metal('c0c8d8'),8)
@thing
def bottles():
    w=wood('9c5c30','643818'); box((0,1.02,0),(2.4,.12,.85),w,.03); [box((x,.5,z),(.13,1.0,.13),w,.02) for x in(-1.05,1.05) for z in(-.3,.3)]; box((0,.35,0),(2.2,.09,.7),w,.02)
    for i,c in enumerate(('38b068','d83858','3880e0','f0a828','a050d0')): m=mat('bot'+c,c,.06,.7,emit=c,power=.35,coat=.6); lathe([(.15,0),(.16,.04),(.16,.42),(.06,.58),(.055,.78),(.075,.80),(.075,.86),(.01,.86)],m,(-.85+i*.42,1.08,.05*(-1)**i),24); lathe([(.05,.86),(.045,.93)],wood('d8a060'),(-.85+i*.42,1.08,.05*(-1)**i),12); lathe([(.165,.14),(.165,.32)],M('fff0d0',.8),(-.85+i*.42,1.08,.05*(-1)**i),24)
    barrel((-.5,.40,0),0,.5); cheese_((.55,.40,0),.8)
def cheese_(p,s,c='ffc828',yaw=0): x,y,z=p; lathe([(.42,0),(.46,.04),(.46,.30),(.42,.34),(.01,.34)],M(c,.45,coat=.2),p,36,s=s)
@thing
def chest():
    w=wood('a4602c','643414',2.5); g=metal('ffc030',.25); box((0,.42,0),(1.9,.84,1.15),w,.04); 
    V=[];F=[]
    for x in(-.95,.95): V+=[(x,.86+.50*math.sin(a),.575*math.cos(a)) for a in np.linspace(0,math.pi,13)]
    F=[(i,i+13,i+14,i+1) for i in range(12)]+[list(range(13)),list(range(25,12,-1))]; obj('lid',V,F,w).modifiers.new('e','EDGE_SPLIT').split_angle=.8
    for x in(-.88,.88,0):
        P=[(x,.86+.52*math.sin(a),.595*math.cos(a)) for a in np.linspace(0,math.pi,17)]; tube(P,.055 if x else .045,g,8); box((x,.43,.58),(.13,.84,.05),g,.02)
    box((0,.82,.60),(1.94,.09,.05),g,.02); box((0,.06,.58),(1.94,.10,.05),g,.02); box((0,.76,.63),(.34,.38,.10),g,.05); ball((0,.76,.685),(.05,.06,.02),M('2c1408',.8)); box((0,.68,.685),(.035,.10,.02),M('2c1408',.8),.005)
@thing
def jar():
    for x,z,s,c,d in((-.35,0,1.,'e08048','38b0a0'),(.62,.15,.70,'d06838','ffd060')):
        P=[(.28,0),(.44,.25),(.54,.65),(.50,1.05),(.32,1.32),(.27,1.45),(.36,1.56),(.35,1.62),(.26,1.58),(.22,1.4)]; lathe(P,M(c,.6,coat=.25),(x,0,z),40,s=s,sub=1); [lathe([(q+.012,y),(q2+.012,y+.09)],M(d,.6),(x,0,z),40,s=s) for q,q2,y in((.53,.548,.52),(.545,.53,.72))]; ring(9,.555*s,lambda a,b,t:ball((x+a,.66*s,z+b),.035*s,M('fff0d0',.6),8))
@thing
def cheeses():
    w=wood('8c5028','54280f'); [box((x,1.5,z),(.13,3.0,.13),w,.02) for x in(-1.05,1.05) for z in(-.32,.32)]; [box((0,y,0),(2.3,.10,.85),w,.02) for y in(.45,1.4,2.35)]; [cheese_((x,y,0),s,c) for x,y,s,c in((-.5,.5,1.,'f04838'),(.52,.5,1.,'ffc828'),(-.05,1.45,1.05,'ffc828'),(-.55,2.4,.9,'ffc828'),(.45,2.4,1.,'f04838'))]; slab([(.62,1.45),(1.0,1.45),(1.0,1.75),(.62,1.62)],.5,M('ffd850',.5),0,.02)
# ================================================================== snow
@thing
def pine(sn=1,c='2c8c58',d='0f5038'):
    b=mat('bark','96602f',.85,noise=('5c3616',5,.8,4),bump=(7,.6)); lathe([(.24,0),(.17,.3),(.14,1.0)],b,n=16); g=leafm(c,d); r=R_(6); T=5
    for k in range(T):
        y=.72+k*.66; R0=1.28-k*.215; n=17-k*2
        for i in range(n):
            a=(i+(k%2)*.5)*2*math.pi/n; q=R0*r.uniform(.92,1.06); x,z=math.sin(a),math.cos(a); leaf_([(x*.05,y+.72,z*.05),(x*q*.5,y+.46,z*q*.5),(x*q*.9,y+.10,z*q*.9),(x*q,y-.10,z*q)],.26*R0+.05,g,6)
        lathe([(.02,y+.80),(R0*.55,y+.30),(R0*.86,y+.04),(R0*.5,y+.02)],g,n=24)
        if sn: S=snowm(); L=[(q_*R0*math.sin(a),y+.80-q_*R0*.62+.02,q_*R0*math.cos(a),(.24-.02*k,.10,.24-.02*k)) for q_,m_ in((.12,3),(.42,7),(.74,11)) for a in np.arange(m_)*2*math.pi/m_+k*.4 if q_<.6 or r.random()<.62]; blob(L,S,.09,th=.45)
    ball((0,.72+T*.66+.12,0),(.10,.16,.10),snowm() if sn else g)
@thing
def snowman():
    s=snowm(); lathe([(.9,0),(.7,.08),(.01,.12)],s,n=32); ball((0,.62,0),.68,s); ball((0,1.48,0),.50,s); ball((0,2.16,0),.38,s); k=M('241c30',.4); lathe([(.50,0),(.50,.06),(.32,.07),(.30,.53),(.01,.54)],k,(-.03,2.42,0),36,roll=-6); lathe([(.325,.08),(.32,.20)],shiny('e83848'),(-.03,2.42,0),36,roll=-6)
    [ball((x,2.24,.34),.05,k,12) for x in(-.13,.13)]; o=lathe([(.075,0),(.01,.42)],M('ff8828',.6),(0,2.12,.34),14); place(o,(0,2.12,.33),0,1,pitch=82); [ball((.17*math.sin(a),2.02-.06*math.cos(a*1.4)*1.2+.02,.34),.026,k,8) for a in np.linspace(-1,1,5)]; [ball((0,y,z),.055,k,12) for y,z in((1.25,.47),(1.48,.50),(1.70,.45))]
    c=cloth('30a868'); tube([(.38*math.sin(a),1.84+.03*math.sin(a*2),.38*math.cos(a)) for a in np.linspace(0,6.283,26)],.11,c,14); tube([(.18,1.80,.40),(.26,1.5,.50),(.22,1.15,.54)],[.10,.10,.12],c); b=wood('70401c'); [(tube([(s_*.45,1.55,0),(s_*.85,1.85,.05),(s_*1.15,2.1,.05)],.035,b,8),tube([(s_*.95,1.93,.05),(s_*1.2,1.86,.1)],.022,b,6)) for s_ in(-1,1)]
@thing
def cabin(): cottage((0,0,0),0,1,wd=1,snow=1,door='c83c38')
@thing
def igloo():
    m=mat('iceb','dcf0ff',.35,.5,sss=.3,bump=(3,.2)); r=1.5
    for j in range(6):
        t0,t1=j*.235,(j+1)*.235-.018; n=max(5,15-j*2)
        for i in range(n):
            a0=(i+(j%2)*.5)*2*math.pi/n; a1=a0+2*math.pi/n-.03/max(.2,math.cos(t0)); V=[]
            am=(a0+a1)/2; 
            if j<3 and abs((am+math.pi)%(2*math.pi)-math.pi)<.36: continue
            for q in(r,r-.22):
                for t in(t0,(t0+t1)/2,t1):
                    for a in(a0,(a0*2+a1)/3,(a0+2*a1)/3,a1): V.append((q*math.cos(t)*math.sin(a),q*math.sin(t)*1.02,q*math.cos(t)*math.cos(a)))
            F=[(k*4+l,k*4+l+1,k*4+l+5,k*4+l+4) for k in range(2) for l in range(3)]+[(12+k*4+l+4,12+k*4+l+5,12+k*4+l+1,12+k*4+l) for k in range(2) for l in range(3)]+[(l+1,l,12+l,13+l) for l in range(3)]+[(8+l,9+l,21+l,20+l) for l in range(3)]+[(k*4,k*4+4,k*4+16,k*4+12) for k in range(2)]+[(k*4+7,k*4+3,k*4+15,k*4+19) for k in range(2)]; obj('b',V,F,m,True,bevel=.03)
    ball((0,1.42,0),(.42,.12,.42),m)
    for i in range(9):
        a=-1.45+i*2.9/8; box((.62*math.sin(a),.10+.66*math.cos(a),1.72),(.30,.24,.95),m,.05,roll=math.degrees(a))
    [box((s*.62,.10,1.72),(.24,.22,.95),m,.04) for s in(-1,1)]; box((0,.34,1.0),(.86,.68,.05),M('243468',.9),.01); box((0,.90,1.10),(1.15,.26,.30),m,.06); box((0,.01,1.7),(1.05,.03,1.0),M('b8d4f0',.8),.01)
@thing
def rock(c='98a8c8',sn=1):
    r=R_(3); o=ball((0,0,0),1,mat('rk'+c,c,.9,noise=('60709c',2.4,.8,3),bump=(3,.5)),24); o.data=o.data.copy()
    for v in o.data.vertices: n=v.co.normalized(); k=1+.14*math.sin(n.x*4+1)*math.cos(n.y*5)+.10*math.sin(n.z*7+n.x*3); v.co=n*k
    place(o,(0,.36,0),20,(.95,.62,.7)); place(copy(o),(.85,.18,.2),70,(.42,.32,.38)); sn and blob([(x,.90-.22*x*x,z,(.34,.13,.30)) for x in(-.5,-.2,.1,.4) for z in(-.2,.15)],snowm(),.08,th=.5)
@thing
def lamppost():
    s=metal('38406c',.45); lathe([(.26,0),(.26,.1),(.16,.18),(.12,.4),(.07,.5)],s,n=24); tube([(0,.4,0),(0,1.5,0),(0,2.75,0)],.06,s); lathe([(.11,2.72),(.13,2.8)],s,n=20); lathe([(.14,2.8),(.26,3.3)],glow('ffdc80',4.5 if NIGHT[0] else 1.5),n=6); [tube([(.15*math.sin(a),2.8,.15*math.cos(a)),(.27*math.sin(a),3.3,.27*math.cos(a))],.022,s,6) for a in np.arange(6)*1.0472]; lathe([(.36,3.28),(.33,3.34),(.06,3.58),(.01,3.60)],s,n=6); blob([(a,3.52-.3*abs(a)-.2*abs(b),b,(.17,.08,.17)) for a in(-.18,0,.18) for b in(-.15,.12)],snowm(),.06,th=.5)
    if NIGHT[0]: lamp_((0,3.0,.7),'ffc060',40)
@thing
def sled():
    r=shiny('e83848'); [tube([(-1.2,.35,z),(-1.0,.08,z),(-.3,.06,z),(.7,.06,z),(1.15,.12,z),(1.38,.42,z),(1.25,.70,z),(1.02,.62,z)],.055,r,12) for z in(-.38,.38)]; [box((0,.44,z),(2.1,.07,.19),wood('d89850','a06830'),.02) for z in(-.36,-.12,.12,.36)]; [box((x,.26,0),(.09,.34,.85),r,.02) for x in(-.65,.65)]; gifts((-.15,.47,0),0,.62)
@thing
def gifts():
    for x,z,w,h,c,rb,y in((-.45,0,1.05,.95,'3c90f0','fff8f0',0),(.62,.12,.82,.72,'e83848','ffd848',0),(-.40,-.02,.78,.70,'38b058','ff5868',.95)):
        box((x,y+h*.42,z),(w,h*.84,w*.9),M(c,.45),.03); box((x,y+h*.88,z),(w+.08,h*.22,w*.9+.08),M(c,.45),.03); q=shiny(rb); box((x,y+h*.5,z),(.16*w+.02,h+.02,w*.9+.10),q,.01); box((x,y+h*.5,z),(w+.10,h+.02,.16*w+.02),q,.01); [tube([(x,y+h,z),(x+s*.20*w,y+h+.20*w,z+.02),(x+s*.32*w,y+h+.10*w,z+.04),(x,y+h+.02,z+.03)],.055*w,q,10) for s in(-1,1)]; ball((x,y+h+.04,z+.02),.075*w,q)
@thing
def crystals():
    m=mat('cry','88dcff',.06,.8,emit='58b8f8',power=.55 if not NIGHT[0] else 1.3,coat=.5); [lathe([(q*.75,0),(q,h*.25),(q*.92,h*.72),(.01,h)],m,(x,0,z),6,roll=t,smooth=False) for x,z,q,h,t in((0,-.1,.34,2.2,0),(-.55,.0,.24,1.45,-24),(.58,0,.26,1.6,24),(-.30,.35,.17,.9,-14),(.34,.36,.16,.85,16))]; blob([(x,.03,z,(.35,.14,.3)) for x in(-.6,-.2,.2,.6) for z in(0,.3)],snowm(),.08,th=.5)
# ================================================================== throne hall
@thing
def throne():
    g=metal('ffc030',.22); r=cloth('d02440','8c1030'); box((0,.15,0),(3.4,.3,2.2),mat('step','a890d8',.6,noise=('8068b8',2,.5)),.05); box((0,.42,0),(2.7,.26,1.8),mat('step2','b8a0e4',.6,noise=('8c74c4',2,.5)),.05); box((0,1.15,.05),(1.75,.42,1.2),g,.08); box((0,1.42,.12),(1.5,.24,1.05),r,.10)
    slab([(-.95,.6),(.95,.6),(1.0,3.6),(.62,4.0),(0,4.35),(-.62,4.0),(-1.0,3.6)],.26,g,-.55,.07); slab([(-.68,1.4),(.68,1.4),(.72,3.4),(.42,3.72),(0,3.92),(-.42,3.72),(-.72,3.4)],.14,r,-.38,.06); [ball((x,y,-.27),.05,g,10) for x in(-.36,0,.36) for y in(1.9,2.4,2.9)]; [box((s*.98,1.45,.10),(.28,.9,1.25),g,.08) for s in(-1,1)]; [box((s*.98,1.95,.12),(.34,.14,1.2),r,.06) for s in(-1,1)]; [ball((s*.98,1.98,.74),.19,g) for s in(-1,1)]; [(ball((s*.98,3.78,-.5),.17,g),ball((s*.98,.75,.6),.14,g)) for s in(-1,1)]
    ball((0,4.42,-.5),(.34,.30,.2),g); [ball((s*.30,4.72,-.5),(.17,.17,.08),g) for s in(-1,1)]; ball((0,4.32,-.28),(.09,.07,.09),shiny('e83050')); [ball((s*.12,4.48,-.32),.045,shiny('e83050'),10) for s in(-1,1)]
@thing
def banner(c='c82038'):
    g=metal('ffc030',.25); tube([(-.95,3.9,0),(.95,3.9,0)],.06,g); [ball((s*1.0,3.9,0),.11,g) for s in(-1,1)]; slab([(-.8,3.85),(-.8,.7),(-.4,1.05),(0,.55),(.4,1.05),(.8,.7),(.8,3.85)],.05,cloth(c,'8c1030'),0,.01); [slab([(x,3.85),(x,.9),(x+.09,.95),(x+.09,3.85)],.06,g,.01,.005) for x in(-.75,.66)]; o=slab([(-.42,2.1),(.42,2.1),(.42,2.72),(-.42,2.45)],.07,M('ffc828',.5),.02,.02); [ball((x,y,.07),(.08,.07,.03),M('d89010',.7),12) for x,y in((-.18,2.26),(.12,2.42),(.26,2.22))]
@thing
def candles(n=3):
    g=metal('ffc030',.25); lathe([(.42,0),(.42,.07),(.12,.16),(.06,.3)],g,n=30); tube([(0,.2,0),(0,1.2,0),(0,2.3,0)],.055,g); ball((0,1.2,0),.11,g)
    for x in((-.55,0,.55)): x and tube([(0,1.75,0),(x*.6,1.68,0),(x,1.9,0),(x,2.15,0)],.045,g); lathe([(.05,0),(.15,.05),(.13,.09)],g,(x,2.12+(.2 if not x else 0),0),20); lathe([(.07,0),(.07,.42)],M('fff4e0',.6),(x,2.2+(.2 if not x else 0),0),16); ball((x,2.74+(.2 if not x else 0),0),(.045,.11,.045),glow('ffb830',8),12)
    lamp_((0,2.9,.6),'ffa040',40)
@thing
def column(c='a898d8',h=9.):
    s=mat('col'+c,c,.6,noise=(tuple(v*.75 for v in rgb(c)),1.6,.6,3)); g=metal('ffc030',.25); box((0,.2,0),(1.5,.4,1.5),s,.06); lathe([(.70,.4),(.70,.55),(.58,.62)],g,n=40)
    n=14; V=[];F=[]
    for y in(.6,h): V+=[((.52-.03*(i%2)*2)*math.sin(a),y,(.52-.03*(i%2)*2)*math.cos(a)) for i,a in enumerate(np.linspace(0,6.2832,n*2,False))]
    F=[(i,(i+1)%(2*n),(i+1)%(2*n)+2*n,i+2*n) for i in range(2*n)]; obj('shaft',V,F,s); lathe([(.58,h),(.72,h+.12),(.72,h+.25)],g,n=40); box((0,h+.42,0),(1.6,.36,1.6),s,.06)
# ================================================================== what the game needs: blocks and things to pick up
@thing
def crate(p=0):
    w=wood('c88444','8c5426',3.); d=wood('a4662e','6c3f1a',3.); L=.47
    for i in range(4): box((-.33+i*.22,.5,0),(.205,.9,.84),d,.02)
    for sz in(-1,1):
        for y in(.09,.91): box((0,y,sz*.44),(1.,.18,.12),w,.03)
        for x in(-.41,.41): box((x,.5,sz*.44),(.18,.72,.11),w,.03)
        box((0,.5,sz*.44),(.17,.96,.08),w,.02,roll=45)
        [ball((x,y,sz*.50),(.03,.03,.015),metal('e0e4f0'),10) for x in(-.41,.41) for y in(.09,.91)]
    for sx in(-1,1): [box((sx*.44,y,0),(.11,.18,.84),w,.03) for y in(.09,.91)]
    box((0,.93,0),(.84,.08,.84),d,.02)
@thing
def prize(used=0,glint=0):
    """the box with the paw"""
    a=M('ffc020',.28,coat=.5) if not used else M('a07858',.8); e=M('f09010',.3,coat=.5) if not used else M('7c5840',.8); w=M('fffcf0',.35) if not used else M('866448',.85); box((0,.5,0),(.92,.92,.92),a,.10,seg=5)
    for z in(-1,1): [box((0,y,z*.44),(1.,.14,.12),e,.05) for y in(.07,.93)]; [box((x,.5,z*.44),(.14,1.,.12),e,.05) for x in(-.43,.43)]
    for x in(-1,1): [box((x*.44,y,0),(.12,.14,.9),e,.05) for y in(.07,.93)]
    [ball((x,y,.50),(.045,.045,.03),metal('ffe8a0') if not used else M('5c4030',.8),12) for x in(-.43,.43) for y in(.07,.93)]; z=.465
    ball((0,.38,z),(.19,.145,.07 if not used else .02),w); [ball((x,y,z),(.075,.095,.06 if not used else .02),w,20) for x,y in((-.23,.55),(-.085,.67),(.085,.67),(.23,.55))]
@thing
def carton():
    c=mat('card','d8a468',.9,noise=('c08c50',2.,.5)); i=M('8c5c30',.95); X,Y,Z=.68,.80,.50; t=.04
    [box((0,Y/2,s*Z),(2*X,Y,t),c,.01) for s in(-1,1)]; [box((s*X,Y/2,0),(t,Y,2*Z),c,.01) for s in(-1,1)]; box((0,.06,0),(2*X,.03,2*Z),i,.005); [box((0,Y-.05,s*(Z+.13)),(2*X-.02,t*.8,.30),c,.01,pitch=s*24) for s in(-1,1)]; [box((s*(X+.13),Y-.05,0),(.30,t*.8,2*Z-.02),c,.01,roll=s*24) for s in(-1,1)]; k=M('8c5426',.9)
    ball((0,.36,Z+.018),(.14,.105,.006),k); [ball((x,y,Z+.018),(.05,.065,.006),k,14) for x,y in((-.17,.50),(-.06,.58),(.06,.58),(.17,.50))]; box((0,Y-.14,Z+.02),(.13,.26,.01),M('f4e4b8',.7),.002)
@thing
def bell(sw=0):
    w=wood('9c5c2c','643414'); g=mat('bellg','ffc418',.16,.7,metal=.3,coat=.9,emit='ff9800',power=.12); [box((x,1.35,0),(.17,2.7,.22),w,.03) for x in(-.9,.9)]; [box((x,.08,0),(.40,.16,.62),w,.03) for x in(-.9,.9)]; box((0,2.66,0),(2.3,.20,.28),w,.05); [box((s*.68,2.42,0),(.10,.52,.12),w,.02,roll=s*45) for s in(-1,1)]
    a=set(bpy.context.scene.collection.objects); lathe([(.66,0),(.62,.05),(.50,.22),(.40,.55),(.34,.82),(.20,.98),(.01,1.02)],g,(0,-1.35,0),48,sub=1); lathe([(.67,-1.36),(.69,-1.31),(.64,-1.25)],g,n=48); lathe([(.475,-1.08),(.50,-1.05),(.465,-1.02)],g,n=48); tube([(0,-.34,0),(0,-.1,0),(0,.06,0)],.05,g); ball((0,-1.38,0),.15,g); bpy.context.view_layer.update()
    for o in set(bpy.context.scene.collection.objects)-a: o.matrix_world=Matrix.Translation(B((0,2.52,0)))@Matrix.Rotation(math.radians(sw),4,'Y')@o.matrix_world
@thing
def post(h=7.):
    b=cloth('3c7ce0','2450a8'); r=mat('rope','ecc890',.9,noise=('c08c50',9,.8)); box((0,.10,0),(2.0,.20,1.3),b,.08); box((0,.28,0),(1.3,.18,.95),cloth('ffd060'),.06); lathe([(.20,.3),(.20,h)],r,n=24); [tube([(.205*math.sin(a),y+.03*a/6.28,.205*math.cos(a)) for a in np.linspace(0,6.283,16)],.035,M('dcae70',.9),8) for y in np.arange(.4,h,.095)]
    lathe([(.60,h),(.68,h+.05),(.68,h+.16),(.60,h+.20)],b,n=36); tube([(0,h+.1,0),(0,h+.55,0)],.05,M('fff8f0',.6)); yarn_((0,h+.78,0),.30)
def yarn_(p,r,c='f04880'):
    m=cloth(c,tuple(v*.6 for v in rgb(c))); ball(p,r*.95,m); q=R_(2); x,y,z=p
    for i in range(16):
        A=Matrix.Rotation(q.uniform(0,6.28),3,'X')@Matrix.Rotation(q.uniform(0,6.28),3,'Z'); o=q.uniform(-.55,.55)*r; k=math.sqrt(r*r-o*o); P=[A@Vector((k*math.sin(a),o,k*math.cos(a))) for a in np.linspace(0,6.283,24)]; tube([(x+v.x,y+v.y,z+v.z) for v in P],r*.10,m,8)
@thing
def yarn(): yarn_((0,.45,0),.45); tube([(.3,.12,.3),(.6,.05,.4),(.8,.04,.25)],.045,cloth('f04880'),8)
@thing
def milk():
    g=M('fcfeff',.12,coat=.8); lathe([(.24,0),(.27,.04),(.27,.52),(.17,.72),(.14,.90),(.17,.92),(.17,.98)],g,n=36,sub=1); lathe([(.185,.90),(.185,1.02),(.01,1.04)],shiny('e83040'),n=30); lathe([(.276,.14),(.276,.44)],M('48a8f0',.4),n=36); [ball((x,y,.27),(.03,.035,.012),M('ffffff',.5),10) for x,y in((-.07,.33),(0,.37),(.07,.33))]; ball((0,.25,.272),(.06,.05,.012),M('ffffff',.5))
@thing
def tuna(): m=metal('d8dcec',.2); lathe([(.46,0),(.48,.03),(.48,.40),(.46,.43),(.40,.43),(.39,.38),(.01,.38)],m,n=44); lathe([(.486,.07),(.486,.34)],shiny('e83848'),n=44); fish_((0,.205,.47),.30,'ffd838','ffb020'); tube([(.12*math.sin(a),.45,.08+.12*math.cos(a)) for a in np.linspace(0,6.283,20)],.022,m,8)
@thing
def fishy(c='ff8418',d='e05808',hi='ffd080'):
    """a plump fish, 1.0 long, its middle at 0"""
    m=mat('fish'+c,c,.16,.6,coat=.8,noise=(hi,2.4,.35)) if c!='gold' else mat('goldf','ffc010',.16,.7,metal=.25,coat=.9,emit='ffa000',power=.16); f=shiny(d) if c!='gold' else mat('goldg','ffdc48',.2,.6,metal=.2,coat=.6,emit='ffb000',power=.12); k=12
    lathe([(.01,-.44),(.10,-.38),(.22,-.24),(.295,-.05),(.29,.10),(.22,.26),(.12,.37),(.01,.42)],m,n=32,s=(.62,1,1),roll=90,sub=1).matrix_world=Matrix.Rotation(math.radians(90),4,'Y')@Matrix.Diagonal((1.05,.62,1,1))
    slab([(-.34,.07),(-.50,.24),(-.72,.36),(-.70,.16),(-.60,.0),(-.70,-.16),(-.72,-.36),(-.50,-.24),(-.34,-.07)][::-1],.075,f,0,.03)
    slab([(-.20,.22),(.16,.24),(.06,.40),(-.10,.42),(-.24,.34)][::1],.07,f,0,.03); slab([(-.14,-.22),(-.02,-.36),(.10,-.24)],.06,f,0,.02)
    for s in(-1,1): ball((.24,.06,s*.145),(.085,.09,.05),M('ffffff',.15)); ball((.262,.06,s*.182),(.042,.055,.025),M('180c20',.1)); ball((.278,.09,s*.202),(.015,.017,.008),glow('ffffff',1.5)); leaf_([(.06,-.05,s*.17),(-.06,-.12,s*.27),(-.18,-.18,s*.30)],.075,f,6)
@thing
def cheese():
    c=M('ffc828',.4,coat=.3,sss=.2); slab([(-.46,.04),(.46,.04),(.46,.30),(-.46,.62)],.62,c,0,.05); [ball((x,y,.30),(s,s*.9,.05),M('d88c10',.6),16) for x,y,s in((-.22,.36,.10),(.10,.20,.08),(.02,.42,.055),(-.34,.16,.06),(.32,.20,.05))]
@thing
def spikes():
    m=metal('b8c4dc',.25); box((0,.05,0),(1.,.10,.8),M('485070',.5),.03); [lathe([(.155,.06),(.07,.55),(.005,.96)],m,(x,0,z),20) for x in(-.33,0,.33) for z in(.12,)]
@thing
def spring(k=0,h=1.):
    r=shiny('f03840'); m=mat('coil','f4f6ff',.2,.6,metal=.35,coat=.5,emit='c0c8e0',power=.18); y1=.80*h; box((0,.08,0),(.92,.16,.74),r,.06); P=[(.27*math.sin(t*2*math.pi*3.5),.17+(y1-.25)*t,.27*math.cos(t*2*math.pi*3.5)) for t in np.linspace(0,1,60)]; tube(P,.055,m,12); box((0,y1+.08,0),(1.0,.18,.80),r,.08); box((0,y1+.165,0),(.70,.03,.5),M('ffb0a8',.5),.01)
@thing
def plank(n=1,c='c88448',d='8c5426'):
    w=wood(c,d,2.5); [box((i-(n-1)/2,.40,0),(.985,.18,1.0),w,.04) for i in range(n)]; [box((i-(n-1)/2,.27,.40),(.985,.10,.10),wood(d),.02) for i in range(n)]; [ball((i-(n-1)/2+s*.40,.42,.50),(.035,.035,.02),metal('e8ecf8'),10) for i in range(n) for s in(-1,1)]
@thing
def crumb():
    w=wood('d0a078','8c5c38',2.5); k=M('4a2818',.95)
    for P in([(-.49,.31),(-.10,.31),(-.02,.40),(-.13,.49),(-.49,.49)],[(-.05,.31),(.24,.31),(.17,.40),(.26,.49),(-.09,.49),(.03,.40)],[(.29,.31),(.49,.31),(.49,.49),(.31,.49),(.22,.40)]): slab(P,1.0,w,0,.025)
    [box((x,.27,.38),(.30,.07,.08),wood('8c5c38'),.02,roll=r) for x,r in((-.3,3),(.05,-4),(.36,2))]
if __name__=='__main__':
    import time; t=time.time(); sel=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else list(ALL); NIGHT[0]=int(sys.argv[3]) if len(sys.argv)>3 else 0; begin(24); sky(power=.35 if NIGHT[0] else .8); sun((-.5,-1,-.8),'88a0ff' if NIGHT[0] else 'fff4e0',.9 if NIGHT[0] else 3.5); C=int(sys.argv[4]) if len(sys.argv)>4 else 11
    for i,n in enumerate(sel): r,c=divmod(i,C); ALL[n]((c*4.2,-r*5.6,0),yaw=18)
    rows=-(-len(sel)//C); camera((C-1)*2.1,2.2-(rows-1)*2.8,C*4.2+.6,8); shoot(1600,int(1600*(rows*5.6+1.2)/(C*4.2+.6)),sys.argv[1]); print(round(time.time()-t,1),'s')
