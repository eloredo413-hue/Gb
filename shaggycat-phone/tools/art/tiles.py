"""What one walks on in the Galaxy S3 version: python tiles.py out_dir fill:1 lip:1 small:1 ...   One block is 16 dots, a dot is 8 pixels."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../shaggycat-ds/tools/art'))
from blocks import *
import blocks as BL
from scipy.spatial import Voronoi
K=8
def key(): sky('90b4ff','fff8ee','a89080',.80); sun((.55,-1.05,-.85),'fff2dc',3.4,6)
def packed(n,seed,N=4.,sx=1.,sy=1.,it=14):
    """n stones that fill a square that goes on at all sides: their corners"""
    r=np.random.RandomState(seed); P=r.rand(n,2)*N; O=np.array([(a,b) for a in(-1,0,1) for b in(-1,0,1)],float)*N; k0=4
    for i in range(it+1):
        A=(P[None]+O[:,None]).reshape(-1,2)*(1/sx,1/sy); v=Voronoi(A); C=[v.vertices[v.regions[v.point_region[k0*n+j]]]*(sx,sy) for j in range(n)]
        if i<it: P=np.array([.35*p+.65*c.mean(0) for p,c in zip(P,C)])
    out=[]
    for c in C:
        m=c.mean(0); a=np.argsort(np.arctan2(c[:,1]-m[1],c[:,0]-m[0])); out.append(c[a])
    return out
def pebble(c,gap,m,dep=.5,z=-.3,rnd=3,bev=.12):
    """a stone from corners: a little smaller, its corners cut round"""
    m0=c.mean(0); d=np.linalg.norm(c-m0,axis=1,keepdims=True); c=m0+(c-m0)*np.clip(1-gap/np.maximum(d,.05),.2,1)
    for _ in range(rnd): n=np.roll(c,-1,0); c=np.stack([c*.75+n*.25,c*.25+n*.75],1).reshape(-1,2)
    q=[c[0]]; [q.append(p) for p in c[1:] if np.linalg.norm(p-q[-1])>.02]; return slab([tuple(p) for p in q],dep,m,z,bev)
def rockm(n,cs,dark,rough=.75,spec=.25,coat=0.,k=.45): return [mat(f'{n}{i}',c,rough,spec,noise=(dark,2.2,k,3),bump=(5,.18),coat=coat) for i,c in enumerate(cs)]
def fill(t,d):
    begin(int(os.environ.get('SPP','40'))); key(); r=R_(t+5); E=8
    if t==1:
        box((2,2,-.6),(9,9,.4),M('6c3814',.95),0); m=rockm('e',('d08840','c07830','dc9850','b46c2c','e8a85c'),'9c5820'); 
        for i,c in enumerate(packed(26,3,sx=1.25)): pebble(c,.055,m[r.randrange(5)],bev=.17)
    elif t==0:                                                               # polished panels, each with a paw of brass
        w=wood('a04c28','74301a',1.4); q=wood('c0683a','944420',1.3)
        for i in range(2):
            for j in range(2):
                x,y=i*2+1,j*2+1; box((x,y,-.55),(2.0,2.0,.5),w,.0); box((x,y,-.30),(1.36,1.36,.30),q,.14,seg=5); [box((x+a,y+b,-.30-(.025 if a else 0)),(2.0 if b else .27,.27 if b else 2.0,.36),w,.05,seg=3) for a,b in((-.865,0),(.865,0),(0,-.865),(0,.865))]
                g=metal('ffc848',.25); [ball((x+a*.9,y+b*.9-.03,-.12),(rx,ry,.06),g,24,roll=-a*70) for a,b,rx,ry in((0,-.16,.24,.19),(-.30,.10,.085,.12),(-.11,.24,.09,.13),(.11,.24,.09,.13),(.30,.10,.085,.12))]
        E=0
    elif t==2:                                                               # large hewn stones in a warm colour, two sizes
        box((2,2,-.45),(9,9,.4),M('8c4c60',.95),0); m=rockm('b',('ffc890','f4b078','ffd8a4','e89c70'),'d08058',.8)
        for j in range(4):
            X=0
            for w,h2 in([(1.5,0),(1.,1),(1.5,0)] if j%2 else [(1.,1),(1.6,0),(1.4,0)]):
                x=X+w/2+(j%2)*.7
                if h2: [box((x,j+.25+.5*e,-.3),(w-.07,.43,.44),m[(j+e*2+int(w*2))%4],.09,seg=5) for e in(0,1)]
                else: box((x,j+.5,-.3),(w-.07,.93,.5),m[(j*2+int(X*2))%4],.12,seg=5)
                X+=w
    elif t==3:                                                               # rounded blocks of a quay with shells
        box((2,2,-.6),(9,9,.4),M('406494',.95),0); m=rockm('q',('a8c4e4','94b0d8','bcd4ee','88a4cc'),'6c8cc0',.6,.4,.15)
        for i,c in enumerate(packed(17,11,sx=1.5)): pebble(c,.06,m[r.randrange(4)],bev=.17,rnd=2)
        for x,y,c in((.72,3.3,'ff8858'),(2.95,1.35,'ffb8a0')): [ball((x+.13*math.sin(a),y+.13*math.cos(a),.01),(.065,.15,.05),M(c,.6),14,roll=math.degrees(a)) for a in np.linspace(0,6.2832,5,False)]; ball((x,y,.02),(.10,.10,.06),M(c,.6),14)
    elif t==4:
        box((2,2,-.6),(9,9,.4),M('30246c',.95),0); m=rockm('c',('8c78e0','7864cc','9c8cec','6c58b8'),'5444a4',.65,.35,.1)
        for i,c in enumerate(packed(13,5,sx=1.55)): pebble(c,.065,m[r.randrange(4)],bev=.18,rnd=2)
        for x,y in((1.0,.9),(3.1,2.6)): [lathe([(.10*s,0),(.12*s,.25*s),(.005,.42*s)],mat('cr','70e8ff',.08,.8,emit='40b8ff',power=.8,coat=1.),(x+a,y+b,-.10),6,roll=q,pitch=25,smooth=False) for a,b,s,q in((0,0,1.2,0),(-.10,-.02,.8,38),(.10,-.02,.9,-34))]
    elif t==5:
        box((2,2,-.6),(9,9,.4),M('3468b4',.7),0); m=rockm('i',('9cd4ff','80bcf4','b8e4ff','6ca8ec'),'5c98e0',.22,.7,.7,.4)
        for i,c in enumerate(packed(21,9,sx=1.2)): pebble(c,.05,m[r.randrange(4)],bev=.17,rnd=2)
    else:                                                                    # marble in two colours with gold between
        box((2,2,-.42),(9,9,.4),metal('ffc030',.25),0); E=0
        for i in range(4):
            for j in range(4): k=(i+j)%2; box((i+.5,j+.5,-.3),(.93,.93,.5),mat(f'm{k}','fff0ff' if k else '7c4cd8',.15,.6,coat=.8,noise=('d8b8f4' if k else '5428a8',1.5,.5,3)),.08,seg=4)
    BL.again(Y=(-4,4)); view(0,0,64+E,64+E,f'{d}/fill{t}.png',k=K); E and seam(f'{d}/fill{t}.png',64,64,E,E,k=K)
def tuft(x,y,z,s,m,r,n=5,h=.30): [leaf_([(x+a*.10*s,y,z),(x+a*.22*s,y+h*.6*s,z+.02),(x+a*.42*s,y+h*s*(1-abs(a)*.35),z+.06)],.055*s,r.choice(m),6) for a in np.linspace(-1,1,n)]
def lip(t,d):
    """the uppermost row: 8 dots above the ground line, 24 below"""
    begin(int(os.environ.get('SPP','48'))); key(); r=R_(t+9); P=lambda n,k,a=1.:sum(math.sin(2*math.pi*(j+1)*n+k*j*2.1)/(j+1) for j in range(3))*a
    if t==1:                                                                 # a thick soft cap of grass that hangs over in round drops
        g=mat('cap','78e03c',.6,.35,noise=('48c02c',1.5,.5,3),bump=(26,.10)); L=[]
        for i in range(32):
            x=i/8; q=.5+.5*math.sin(x*math.pi*2/1.0+.6*math.sin(x*math.pi*.5)); d_=.12+.30*q*(.75+.25*math.sin(x*math.pi*1.5)); 
            for o in(-4,0,4): L+=[(x+o,.85,.05,(.22,.24,.34)),(x+o,.80-d_*.5,.27,(.13,.17+d_*.38,.15))]
        blob([a for a in L if -.7<a[0]<4.9],g,.045,th=.42).name='wide'; mm=[mat(f'g{i}',c,.6,.3,noise=('38a828',1.6,.4)) for i,c in enumerate(('64d030','90ec48','54c42c'))]
        for i in range(17): tuft(r.uniform(0,4),.98,r.uniform(-.15,.22),r.uniform(.75,1.15),mm,r,r.choice((3,5)))
        for x,c in((.55,'ffffff'),(1.85,'ffe04c'),(3.2,'ff90c8')): flower_((x,.80,.44),.055,c,'ffd030' if c!='ffe04c' else 'ff9030',6,88)
    elif t==0:
        c=cloth('f03c50','b81c34'); g=metal('ffc838',.25); box((2,.80,-.30),(12,.40,1.2),c,.13,seg=5); box((2,.665,.30),(12,.06,.05),g,.02); box((2,.88,.30),(12,.04,.05),g,.015); [slab([(i*.5+.25-.085,.775),(i*.5+.25,.69),(i*.5+.25+.085,.775),(i*.5+.25,.86)],.05,g,.31,.012) for i in range(8)]
        f=mat('fr','ffd050',.7,.2,noise=('e8a020',4,.4))
        for i in range(24): x=(i+.5)/6; ball((x,.575,.32),(.055,.055,.05),f,14); tube([(x,.55,.32),(x,.42,.335),(x,.32,.32)],[.045,.055,.07],f,10)
    elif t==2:                                                               # a double row of glazed tiles
        m=[mat(f'rt{i}',c,.22,.6,noise=('d83020',1.6,.3),coat=.7) for i,c in enumerate(('ff6844','f45038','ff7c50'))]; box((2,.60,-.45),(12,.30,.9),M('7c2430',.8),.05)
        for i in range(8): x=(i+.5)*.5; tube([(x,.98,-.6),(x,.93,-.1),(x,.72,.30)],.245,m[i%3],28); lathe([(.25,-.02),(.26,.03),(.20,.05),(.17,.02),(.02,.02)],m[(i+1)%3],(x,.72,.30),28,pitch=70)
        for i in range(8): ball((i*.5,.53,.36),(.17,.13,.08),m[(i+2)%3],20)
        box((2,.42,.10),(12,.13,.34),M('ffe8c8',.6),.04)
    elif t==3:
        w=[wood(c,'b87840',1.1) for c in('f0bc74','e4a85c','f8cc88')]
        for i in range(4): box((i+.5,.86,-.2),(.96,.25,1.24),w[i%3],.07,seg=5); [ball((i+.5+s*.34,.88,.43),(.05,.05,.03),metal('ffd060',.3)) for s in(-1,1)]
        box((2,.62,.14),(12,.20,.3),wood('b87038','804820',1.1),.05); k=mat('rope','fff0cc',.9,noise=('d8a868',9,.7)); tube([(i*.125,.50-.16*abs(math.sin(i*.125*math.pi/1.)),.34) for i in range(-8,49)],.05,k,12); [(ball((i,.55,.37),(.11,.11,.07),k,18),lathe([(.10,-.05),(.10,.05)],k,(i,.42,.37),14,roll=0)) for i in range(4)]
    elif t==4:
        for i,(x,w) in enumerate(((.65,1.3),(1.95,1.3),(3.3,1.4))): box((x,.79,-.2),(w-.05,.42,1.2),mat(f'sl{i%2}',('c4b8fc','b0a0f0')[i%2],.6,.35,noise=('8c7cd8',1.8,.5,3),bump=(5,.18),coat=.1),.13,seg=5)
        L=[];
        for x0,x1 in((-.10,1.05),(1.75,2.55),(3.15,3.75)):
            for x in np.arange(x0,x1,.10): q=math.sin((x-x0)/(x1-x0)*math.pi); L+=[(x,.96,.12,(.14,.10+.05*q,.24)),(x,.93-.16*q*(.6+.4*math.sin(x*19)),.36,(.09,.10+.10*q,.09))]
        blob(L+[(a+4,b,c,e) for a,b,c,e in L if a<.8]+[(a-4,b,c,e) for a,b,c,e in L if a>3.4],mat('mo','58dc78',.7,.2,noise=('28a058',2.2,.6,3),bump=(24,.14)),.035,th=.42).name='wide'
    elif t==5:                                                               # deep snow that hangs over, with icicles that grow out of it
        s=mat('snw','fbfeff',.55,.4,noise=('dcecff',1.6,.4),bump=(30,.03)); L=[]; ic=mat('ice','b8ecff',.05,.9,emit='80d0ff',power=.18,coat=1.)
        for i in range(32):
            x=i/8; h=.05*math.sin(x*math.pi)+.03*math.sin(x*math.pi*2.5+1); d_=.17+.15*(.5+.5*math.sin(x*math.pi*2/1.333+.7))+.07*math.sin(x*math.pi*2)
            for o in(-4,0,4): L+=[(x+o,.92+h,.0,(.24,.20,.38)),(x+o,.80-d_*.45,.27,(.16,.17+d_*.38,.15))]
        blob([q for q in L if -.7<q[0]<4.9],s,.045,th=.42).name='wide'; [lathe([(.075,.12),(.055,-.02),(.028,-.02-l*.6),(.004,-.02-l)],ic,(x,.42+.05*math.sin(x*math.pi*2/1.333+3.8),.27),14) for x,l in((.22,.20),(.42,.32),(1.30,.18),(1.56,.34),(1.74,.20),(2.70,.30),(2.92,.18),(3.62,.24))]
    else:
        c=cloth('e02c50','9c1038'); g=metal('ffc030',.22); box((2,.86,-.3),(12,.28,1.3),c,.10,seg=5); box((2,.64,.02),(12,.20,.76),g,.06,seg=4); [(ball((i*.5+.25,.64,.41),(.075,.075,.04),shiny(['40b0ff','ff4060'][i%2]),18),ball((i*.5,.64,.41),(.03,.03,.02),g,10)) for i in range(8)]; [tube([(x,.54,.34),(x,.40,.35)],[.03,.045],g,10) for x in np.arange(.125,4,.25)]
    BL.again(); view(0,-.5,72,32,f'{d}/lip{t}.png',k=K); seam(f'{d}/lip{t}.png',64,32,8,0,k=K)
CB=['f0a850','e08048','f07868','90b4e4','9c84f4','98dcff','e0c8ff']; CP=[('e09848','9c5c28'),('e09848','9c5c28'),('d08868','8c4838'),('f0b468','b07038'),('b494e0','7454a8'),('ecd4b0','b08860'),('ffc838','c08018')]
def small(t,d):
    """one brick block (above: with a pale upper edge) and a plank of three pieces"""
    begin(int(os.environ.get('SPP','40'))); key(); c=CB[t]; m=[mat(f'b{i}',tuple(min(1,v*q) for v in rgb(c)),.45 if t!=5 else .15,.4,noise=(tuple(v*.74 for v in rgb(c)),2.6,.4,3),bump=(8,.12),coat=.25) for i,q in enumerate((.9,1.,1.1))]; mo=M(tuple(v*.45 for v in rgb(c)),.95)
    for k in range(2):
        x0=k*3; box((x0+.5,.5,-.16),(1,1,.4),mo,0); 
        for j in range(2): [box((x0+a,j*.5+.25,-.02),(w-.055,.445,.4),m[(i+j)%3],.09,seg=6) for i,(a,w) in enumerate([(.25,.5),(.75,.5)] if j else [(0,.5),(.5,.5),(1.,.5)])]
        if not k: box((x0+.5,.965,.06),(1.0,.07,.46),mat('cap',tuple(min(1,v*1.3+.08) for v in rgb(c)),.4,coat=.3),.02)
    for k in range(2): view(k*3,0,16,16,f'{d}/brick{t}{k}.png',k=K)
    wipe(); key(); w=wood(*CP[t],1.8); [box((x,.78,0),(1.96,.40,1.),w,.09,seg=5) for x in(1,3,5)]; [ball((x+s*.86,.78,.49),(.05,.05,.03),metal('ffd060',.3),14) for x in(1,3,5) for s in(-1,1)]; box((3,.56,.30),(6,.12,.2),wood(CP[t][1]),.03); view(0,.5,96,8,f'{d}/plank{t}.png',k=K)
if __name__=='__main__':
    import time
    for w in sys.argv[2:]: t0=time.time(); a=w.split(':'); globals()[a[0]](int(a[1]),sys.argv[1]); print(w,round(time.time()-t0,1),'s',flush=True)
