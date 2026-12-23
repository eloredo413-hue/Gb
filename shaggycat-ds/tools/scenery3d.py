"""What Shaggy Cat 3D has for itself: solid scenery with few faces, a sign, doors and cardboard boxes, and flat pictures of plants that turn to the viewer."""
import struct
from kit import *
import props,sprites,foes
from props import *
from foes import coat,plain,when
# ------------------------------------------------------------------ solid things
def birdhouse3(at):
    """a little wooden house on a post: tiled roof with eaves, round door with a ring, a perch and a board to land on"""
    m=Model(at); bark=lambda P,N,A,B:over(np.broadcast_to(rgb('b07840'),P.shape).copy(),strokes(A,B,7,4,.7,2,.8),rgb('8c5828')); m.surf(limb([(0,0,0),(0,2.05,0)],[.13,.10]),6,1,bark,(16,32)); m.box((0,2.02,.10),(1.30,.12,1.34),planks('d89850','a06830',2,nail=False),(24,6),paints={'t':planks('e8b068','b87c40',3,nail=False)})
    W,H,D=.50,.92,.44; y=2.08; bl=lambda P,N,A,B:over(over(np.broadcast_to(rgb('78bcec'),P.shape).copy(),(A*4%1)<.10,rgb('4c8cc4')),(A*4%1>.10)&(A*4%1<.20),rgb('a4d8f8'))
    def front(P,N,A,B):
        c=bl(P,N,A,B); r=np.hypot(P[...,0],(P[...,1]-y-.60)); c=over(c,r<.30,rgb('b87840')); c=over(c,r<.265,rgb('fff0d0')); c=over(c,r<.20,rgb('5c3820')); c=over(c,(r<.20)&(P[...,1]-y-.60<-.02),rgb('3c2418')); return over(c,(np.abs(P[...,0])>.44)|(P[...,1]<y+.07),rgb('fff4e0'))
    q=lambda x,h,z:(x,y+h,z)
    m.face([q(-W,0,D),q(W,0,D),q(W,H,D),q(-W,H,D)],front,(40,36)); g=m.face([q(-W,H,D),q(W,H,D),q(0,H+.52,D),q(0,H+.52,D)],bl,(16,12)); m.face([q(W,H,-D),q(-W,H,-D),q(0,H+.52,-D),q(0,H+.52,-D)],None,share=g)
    s=m.face([q(W,0,D),q(W,0,-D),q(W,H,-D),q(W,H,D)],bl,(16,16)); m.face([q(-W,0,-D),q(-W,0,D),q(-W,H,D),q(-W,H,-D)],None,share=s); m.face([q(W,0,-D),q(-W,0,-D),q(-W,H,-D),q(W,H,-D)],None,share=s)
    R=tiles('e85040','ff8868','982830',4,3); a,b=.78,.62; e=H-.20; t=H+.62; k=.11; E=flat('fff0dc'); U=flat('8c5030'); sh=m.face([q(a,e,b),q(a,e,-b),q(0,t,-b),q(0,t,b)],R,(32,24)); m.face([q(-a,e,-b),q(-a,e,b),q(0,t,b),q(0,t,-b)],None,share=sh); ed=None; un=None
    for s_ in(1,-1):
        un=m.face([q(s_*a,e-k,-s_*b),q(s_*a,e-k,s_*b),q(0,t-k,s_*b),q(0,t-k,-s_*b)],U,(4,4),share=un); f=[q(s_*a,e-k,s_*b),q(s_*a,e-k,-s_*b),q(s_*a,e,-s_*b),q(s_*a,e,s_*b)]; ed=m.face(f,E,(4,4),share=ed)
        for z in(b,-b): f=[q(s_*a,e-k,z),q(s_*a,e,z),q(0,t,z),q(0,t-k,z)]; m.face(f if s_*z>0 else f[::-1],None,share=ed)
    m.surf(limb([(0,y+.24,D),(0,y+.24,D+.34)],[.045,.045],ref=(0,1,0)),5,1,plain('e8b068','a06830'),(4,8)); return m
def log3(at):
    m=Model(at); b=lambda P,N,A,B:over(np.broadcast_to(rgb('a86c38'),P.shape).copy(),strokes(B,A,9,5,.65,2,.8),rgb('704420')); m.surf(limb([(-1.1,.42,0),(1.1,.42,0)],[.42]*2,ref=(0,0,1)),9,1,b,(32,24)); e=lambda P,N,A,B:np.where(((np.hypot(P[...,1]-.42,P[...,2])*9%1)<.35)[...,None],rgb('c89058'),rgb('f0c890')); sh=None
    for x in(-1.1,1.1): sh=m.surf(moved(lathe([(.42,0),(.01,.03)]),M=rot(0,0,-90 if x>0 else 90),t=(x,.42,0)),9,1,e,(16,16),share=sh)
    return m
def clock3(at): return props.clock(at)
def sign3(at):
    """a board on a post; the writing is part of the board's own picture, so nothing lies on top of anything; the post ends under the board"""
    m=Model(at); m.box((0,.43,0),(.16,.86,.12),planks('b87c40','885024',1,True,nail=False),(8,24),skip='td')
    def f(P,N,A,B):
        c=over(np.broadcast_to(rgb('d89850'),P.shape).copy(),strokes(A,B,3,14,.75,2),rgb('b87834')); x,y=np.abs(A-.5),np.abs(B-.5); c=over(c,(x>.475)|(y>.455),rgb('8c5426')); q=(x<.42)&(y<.36); c=over(c,(x<.44)&(y<.395),rgb('8c5426')); c=over(c,q,rgb('fff0cc'))
        for i,(a,b) in enumerate(((.20,.80),(.16,.84),(.22,.66))): v=.70-i*.19; c=over(c,(np.abs(B-v)<.042)&(A>a)&(A<b)&((A*9+i*.4)%1>.20),rgb('80583c'))
        c=over(c,(np.hypot((A-.76)*1.9,B-.31)<.075)|(np.hypot((A-.70)*1.9,B-.42)<.032)|(np.hypot((A-.76)*1.9,B-.45)<.032)|(np.hypot((A-.82)*1.9,B-.42)<.032),rgb('e07040')); return c
    m.box((0,1.28,.0),(1.62,.86,.16),planks('c88844','985c28',3,nail=False),(16,8),paints={'f':f,'b':planks('c88844','985c28',3)}); return m
def paw(A,B,x,y,k): 
    r=lambda a,b,s:np.hypot((A-x-a*k),(B-y-b*k))<s*k; return r(0,-.06,.15)|r(-.17,.10,.07)|r(-.06,.19,.07)|r(.06,.19,.07)|r(.17,.10,.07)
def _carton(at,closed):
    """a cardboard box. Open: four flaps, all the same length, all folded out to the same angle"""
    m=Model(at); X,Y,Z=.68,.80,.50; a,hi,lo=rgb('d8a468'),rgb('ecc48c'),rgb('b07c48'); tape=rgb('f4e0b0')
    def card(P,N,A,B): c=over(np.broadcast_to(a,P.shape).copy(),noise(P,7,3)>.66,mix(a,hi,.45)); return c+(lo-a)*(np.clip(.22-B,0,1)*1.1)[...,None]
    def side_(front):
        def f(P,N,A,B):
            c=card(P,N,A,B); c=over(c,(np.abs(A-.5)<.055)&(B>.70),tape); c=over(c,(np.abs(np.abs(A-.5)-.055)<.010)&(B>.70),mix(tape,lo,.5)); e=(np.abs(A-.5)>(.478 if front else .465))|(B<.035); c=over(c,e,mix(a,lo,.75)); c=over(c,B>.965,hi)
            if front:
                c=over(c,paw(A*1.7,B,.85,.36,1.),rgb('8c5426'))
                for x in(.86,.93): c=over(c,((np.abs(A-x)<.008)&(B>.10)&(B<.25))|((np.abs(A-x)<(.30-B)*.42)&(B>.22)&(B<.30)),rgb('8c5426'))
            else: c=over(c,paw(A,B,.5,.36,.8),rgb('a46c38'))
            return c
        return f
    m.box((0,Y/2,0),(2*X,Y,2*Z),side_(0),(28,32),skip='td',paints={'f':side_(1),'b':side_(1)})
    if closed:
        def lid(P,N,A,B): c=card(P,N,A,B*0+1); c=over(c,np.abs(B-.5)<.012,lo); c=over(c,np.abs(A-.5)<.09,tape); c=over(c,np.abs(np.abs(A-.5)-.09)<.012,mix(tape,lo,.5)); return over(c,(np.abs(A-.5)>.475)|(np.abs(B-.5)>.465),mix(a,lo,.6))
        m.face([(-X,Y,Z),(X,Y,Z),(X,Y,-Z),(-X,Y,-Z)],lid,(32,24)); return m
    ins=lambda P,N,A,B:mix(rgb('9c6c3c'),rgb('d8a468'),np.asarray(B)*.75); x,z=X,Z; q=m.face([(x,.03,z),(-x,.03,z),(-x,Y,z),(x,Y,z)],ins,(8,12)); [m.face(F,None,share=q) for F in([(-x,.03,-z),(x,.03,-z),(x,Y,-z),(-x,Y,-z)],[(-x,.03,z),(-x,.03,-z),(-x,Y,-z),(-x,Y,z)],[(x,.03,-z),(x,.03,z),(x,Y,z),(x,Y,-z)])]
    m.face([(-x,.03,z),(x,.03,z),(x,.03,-z),(-x,.03,-z)],flat('7c5030'),(4,4)); fl=lambda P,N,A,B:over(over(card(P,N,A,B*0+1),(B>.88)|(np.abs(A-.5)>.47),hi),B<.10,lo); o,d=.24,-.12; sh=None
    for F in([(-X,Y,Z),(X,Y,Z),(X,Y+d,Z+o),(-X,Y+d,Z+o)],[(X,Y,-Z),(-X,Y,-Z),(-X,Y+d,-Z-o),(X,Y+d,-Z-o)],[(X,Y,Z),(X,Y,-Z),(X+o,Y+d,-Z),(X+o,Y+d,Z)],[(-X,Y,-Z),(-X,Y,Z),(-X-o,Y+d,Z),(-X-o,Y+d,-Z)]): sh=m.face(F,fl,(28,8),share=sh,double=True)
    return m
def carton3(at): return _carton(at,0)
def cartonc(at): return _carton(at,1)
def _door(at,out):
    """a door that stands open: white frame, a step, a leaf with panels, and a painted view of what is behind. Faces +z. out: seen from the garden, warm light inside"""
    m=Model(at); w=flat('fff6e8'); fr=lambda P,N,A,B:over(np.broadcast_to(rgb('fff6e8'),P.shape).copy(),np.abs(A-.5)>.34,rgb('dccdb8'))
    for x in(-1.12,1.12): m.box((x,1.5,.10),(.26,3.0,.24),fr,(8,16),skip='td')
    m.box((0,3.12,.11),(2.70,.28,.30),lambda P,N,A,B:over(np.broadcast_to(rgb('fff6e8'),P.shape).copy(),(B<.2),rgb('d0bfa8')),(16,8)); m.box((0,.04,.16),(2.5,.08,.36),planks('c88848','905828',1,nail=False),(16,6),skip='d')
    def view(P,N,A,B):
        x,y=(A-.5)*2,B; c=np.zeros(P.shape)
        if out:                                                            # a hall: striped paper, a picture, a lamp's glow, floor boards that run to the back
            c[:]=rgb('ffd890'); c=over(c,(A*9%1)<.5,rgb('ffcc7c')); c=over(c,(y<.46),rgb('e8a868')); c=over(c,(y<.46)&((A*7%1)<.12),rgb('c88448')); c=over(c,np.abs(y-.46)<.014,rgb('fff0d0')); f=y<.24; k=x/(np.clip(.52-y,.05,1)); c=over(c,f,rgb('c07c40')); c=over(c,f&((k*3%1)<.14),rgb('8c5428')); c=over(c,(y<.17)&(np.abs(k)<.95),rgb('e05848')); c=over(c,(y<.17)&(np.abs(np.abs(k)-.80)<.07),rgb('ffe0a0'))
            c=over(c,(np.abs(A-.5)<.20)&(y>.56)&(y<.80),rgb('a06030')); c=over(c,(np.abs(A-.5)<.155)&(y>.59)&(y<.77),rgb('a8e0f8')); c=over(c,(np.abs(A-.5)<.155)&(y>.59)&(y<.655+.03*np.sin(A*20)),rgb('68b850')); g=np.clip(1-np.hypot(x*.8,(y-.95)*1.6),0,1)[...,None]; return c+(rgb('fff8d8')-c)*g*.65
        c[:]=rgb('58b4f8'); c=c+(rgb('d8f4ff')-c)*np.clip(1.35-y*1.25,0,1)[...,None]                                   # the garden: sky, clouds, hills, hedge and the way to the gate
        for a,b,r in((.22,.86,.09),(.33,.89,.10),(.44,.86,.08),(.72,.74,.07),(.82,.76,.085)): c=over(c,(np.hypot(A-a,(y-b)*1.5)<r),rgb('ffffff'))
        c=over(c,y<.50+.07*np.sin(A*7+1),rgb('98dca0')); c=over(c,y<.44+.05*np.sin(A*9+4),rgb('6cc470')); c=over(c,y<.41+.012*np.sin(A*40),rgb('3c9844')); c=over(c,y<.33,rgb('78d858')); c=over(c,(y<.33)&(np.abs(x)<.16+(.33-y)*1.9),rgb('f0d898')); c=over(c,(y>.27)&(y<.36)&(np.abs(x)>.34)&((A*13%1)<.62),rgb('ffffff')); return over(c,(np.abs(y-.32)<.012)&(np.abs(x)>.34),rgb('ffffff'))
    m.face([(-1.0,.06,.03),(1.0,.06,.03),(1.0,3.0,.03),(-1.0,3.0,.03)],view,(48,64))
    def leaf(P,N,A,B):
        a,hi,lo=rgb('3c88d8'),rgb('78b8f4'),rgb('2460a8'); c=np.broadcast_to(a,P.shape).copy(); x,y=np.abs(A-.5),B
        for y0,y1 in((.07,.34),(.40,.60)):
            for s in(-1,1): X=(A-.5-s*.20); q=(np.abs(X)<.145)&(y>y0)&(y<y1); c=over(c,q,lo); c=over(c,q&(X<.115)&(y>y0+.022),hi); c=over(c,(np.abs(X)<.115)&(y>y0+.022)&(y<y1-.022),a)
        q=(x<.34)&(y>.67)&(y<.93); c=over(c,q,rgb('fff6e8')); c=over(c,(x<.29)&(x>.03)&(y>.69)&(y<.91),rgb('b8e8ff')); c=over(c,(x<.29)&(x>.03)&(y>.69)&(y<.91)&(((A+B*1.4)*5%1)<.3),rgb('e8faff')); c=over(c,(x>.46)|(B<.02)|(B>.98),lo); return over(c,np.hypot(A-.87,(B-.47)*2.6)<.055,rgb('ffd040'))
    M=rot(0,-112,0); q=lambda x,y,z:M@V(x,y,z)+V(.98,0,.24); L=1.9; t=.09                                          # hinged on the right, swung towards the viewer
    s=m.face([q(0,.08,0),q(0,.08,0)+M@V(-L,0,0),q(-L,2.94,0),q(0,2.94,0)],leaf,(36,64),double=False) if 0 else None
    A_=[q(-L,.08,t),q(0,.08,t),q(0,2.94,t),q(-L,2.94,t)]; B_=[q(0,.08,-t),q(-L,.08,-t),q(-L,2.94,-t),q(0,2.94,-t)]; s=m.face(A_,lambda P,N,A,B:leaf(P,N,1-A,B),(36,64)); m.surf(lambda u,v:(np.asarray(B_[0])+(np.asarray(B_[1])-B_[0])*np.asarray(u,float)[...,None])*(1-np.asarray(v,float))[...,None]+(np.asarray(B_[3])+(np.asarray(B_[2])-B_[3])*np.asarray(u,float)[...,None])*np.asarray(v,float)[...,None],1,1,None,sym=False,hard=True,share=s)
    e=flat('2c68b0'); m.face([q(-L,.08,-t),q(-L,.08,t),q(-L,2.94,t),q(-L,2.94,-t)],e,(4,4)); m.face([q(-L,2.94,t),q(0,2.94,t),q(0,2.94,-t),q(-L,2.94,-t)],e,(4,4)); return m
def spotted(at):
    m=props.Model(at); S_=[norm(V(*q)) for q in((-.45,.55,.7),(.35,.35,.85),(.05,.95,.35),(-.85,.15,.5),(.85,.45,.35),(-.05,.05,1.))]; m.surf(limb([(0,0,0),(0,.3,0),(0,.62,0)],[.24,.17,.20]),7,3,plain('fff0d8','d0b0b0'),(12,12))
    def cap(P,N,A,B): q=norm((P-V(0,.55,0))*V(1,1.25,1)); c=over(np.broadcast_to(rgb('f04050'),P.shape).copy(),P[...,1]<.60,rgb('f0d8c0')); return over(c,(P[...,1]>.62)&np.any([(q@s)>.962 for s in S_],0),rgb('fff8f0'))
    m.surf(lathe([(.16,.52),(.62,.56),(.58,.78),(.36,1.0),(.01,1.08)]),10,4,cap,(32,24),sym=False); return m
def doorout(at): return _door(at,1)
def doorin(at): return _door(at,0)
props_=lambda *L:[getattr(props,n) for n in L]
SOLID=[('s0',[props.sofa,props.shelf,props.table,props.tv,props.cattree,props.clock,props.aquarium],256,128),('s1',[props.fence,props.cottage,birdhouse3,log3],128,128),('s2',[props.chimney,props.tank,props.acunit,props.tower],256,128),('s3',[props.light,props.boat,props.barrel,props.shack],256,128),('s4',[props.rack,props.pillar,props.pipes,props.barrel],256,128),('s5',[props.cabin,props.igloo,props.rock],256,128),
       ('sign',[sign3],64,64),('doors',[doorout,doorin,carton3,cartonc],256,128)]
FO=[(f'f_{n}',[getattr(foes,n)],0,0) for n in 'mouse crow robo spider dog crab puffer frog bat'.split()]
def solid(g):
    k,L,w,h=g
    for w,h in(((w,h),) if w else ((64,64),(128,64),(128,128))):
        try: at,ms=build(L,w,h); break
        except ValueError:
            if (w,h)==(128,128) or not g[2]==0: raise
    return k,[(f.__name__,m.pack()) for f,m in zip(L,ms)],texture(at),(w,h)
# ------------------------------------------------------------------ flat things: name, picture size
FLAT=[('tree',128,128),('bush',64,32),('sunflower',64,64),('shroom',64,64),('tulips',64,64),('plant',64,64),('lamp',64,128),('antenna',64,64),('umbrella',64,64),('bollard',32,32),('lantern',32,64),('bottles',64,64),('pine',64,128),('snowman',64,128),('lamppost',32,128)]
FAR=[('fish',32,16),('bluefish',32,16)]+[(n,32,32) for n in 'mouse crow robo spider dog crab puffer frog bat'.split()]; FLAT+=FAR      # small things far away: too many faces for a few dots
def leafy(n,w,h):
    """a tree or a bush, painted leaf by leaf: dark ones below and behind first, light ones on top -> rgba, half width, height in blocks"""
    Z=6; W,H=w*Z,h*Z; im=np.zeros((H,W,4)); Y,X=np.mgrid[0:H,0:W]; R=np.random.RandomState(5 if n=='tree' else 9); k=(H-Z*2)/(4.62 if n=='tree' else 1.12); cx=W/2; by=H-Z; T=[rgb(c) for c in('145038','1c7040','2c9848','48bc50','78dc60','b0f07c')]
    def oval(x,y,a,b,r,c):
        s=int(max(a,b))+2; x0,x1,y0,y1=max(0,int(x)-s),min(W,int(x)+s+1),max(0,int(y)-s),min(H,int(y)+s+1)
        if x0>=x1 or y0>=y1: return
        dx,dy=X[y0:y1,x0:x1]-x,Y[y0:y1,x0:x1]-y; q=((dx*np.cos(r)+dy*np.sin(r))/a)**2+((-dx*np.sin(r)+dy*np.cos(r))/b)**2<1; im[y0:y1,x0:x1][q]=(*c,1)
    if n=='tree':
        B=[(0,3.45,1.42,1.12),(-1.0,2.78,.80,.68),(1.0,2.84,.82,.70),(.05,2.55,.95,.52)]; v=(by-Y)/k; u=(X-cx)/k; r=.20+.20*np.exp(-v*4.5)+.05*np.clip(v-1.6,0,2); q=(v>=0)&(v<2.7)&(np.abs(u)<r); t=u/np.maximum(r,.01)
        c=np.where((t<-.45)[...,None],rgb('c88850'),np.where((t<.35)[...,None],rgb('a06434'),rgb('70401f'))); g=np.sin(t*7+np.sin(v*5)*1.3+v*1.1)>.80; c=np.where(g[...,None],c*.74,c); c=np.where((v>1.75+.12*np.sin(u*20))[...,None],c*.62,c); im[q]=np.concatenate([c,np.ones(c.shape[:2]+(1,))],-1)[q]; s,N,fl=.155,900,9
    else: B=[(0,.55,.72,.54),(-.68,.36,.46,.36),(.70,.38,.46,.38)]; s,N,fl=.10,620,13
    P=[]
    for i in range(N):
        x,y,a,b=B[R.choice(len(B),p=np.array([p[2]*p[3] for p in B])/sum(p[2]*p[3] for p in B))]; r=R.rand()**.5; t=R.rand()*2*pi; px,py=x+np.sin(t)*r*a,y+np.cos(t)*r*b; l=(py-y)/b*.62-(px-x)/a*.34+.30*(1-r)
        for X_,Y_,A_,B_ in B:                                              # in the shade of the part above
            if Y_>y and abs(px-X_)<A_*.9 and py<Y_-B_*.55 and py>Y_-B_*1.5: l-=.38
        P.append((l+R.randn()*.12,px,py,R.rand()*pi))
    for x,y,a,b in B: oval(cx+x*k,by-y*k,a*k*.97,b*k*.97,0,T[0])
    for l,px,py,r in sorted(P): c=T[int(np.clip((l+.62)*4.3,0,5))]; oval(cx+px*k,max(by-py*k,s*k*.5),s*k,s*k*.58,r,c)
    for i in range(fl):                                                   # apples, or blossoms
        x,y,a,b=B[i%len(B)]; t=i*2.4; px,py=x+np.sin(t)*a*.62,y+np.cos(t)*b*.55
        if n=='tree': r=.105*k; oval(cx+px*k,by-py*k,r*1.12,r*1.12,0,rgb('8c1830')); oval(cx+px*k,by-py*k,r,r,0,rgb('e83848')); oval(cx+px*k-r*.32,by-py*k-r*.35,r*.36,r*.30,0,rgb('ffb0a8'))
        else: r=.055*k; [oval(cx+px*k+np.sin(j*1.257)*r,by-py*k+np.cos(j*1.257)*r,r*.8,r*.8,0,rgb('ffb4d4')) for j in range(5)]; oval(cx+px*k,by-py*k,r*.6,r*.6,0,rgb('fff0a0'))
    q=im.reshape(h,Z,w,Z,4); al=q[...,3].mean((1,3)); c=(q[...,:3]*q[...,3:]).mean((1,3))/np.maximum(al,1e-3)[...,None]; return np.concatenate([c,al[...,None]],-1),k/Z
def flatpic(g):
    """the model, drawn from the front at eight times the size and made small: 15 colours and a clear one -> texture, width, height and foot in blocks"""
    n,w,h=g
    if n in('tree','bush'): a,k=leafy(n,w,h); return indexed(n,w,h,a,k,1)
    sprites.draw_ink=0; keep=props.Model; props.Model=sprites.Big; K=[(o,o.Model) for o in(foes,)]; foes.Model=sprites.Big
    import kit
    blue=n=='bluefish'; far=n in[f[0] for f in FAR]; yw=np.radians(90 if 'fish' in n else 35 if far else 0); m=(spotted if n=='shroom' else getattr(props,'fish') if 'fish' in n else getattr(foes if far else props,n))(Atlas(8,8)); props.Model=keep; foes.Model=K[0][1]; sh=.125
    P=np.vstack([np.stack([(p[0][...,0]*np.cos(yw)+p[0][...,2]*np.sin(yw)).ravel(),(p[0][...,1]-p[0][...,2]*sh).ravel()],1) for p in m.parts]); lo,hi=P.min(0),P.max(0); hw=np.abs(P[:,0]).max(); k=min((w/2-1)/hw,(h-2)/(hi[1]-lo[1])); foot=1-lo[1]*k
    a=sprites.draw(m,0 if getattr(m,'anims',None) else None,0,np.degrees(yw),k,sprites.clib(),(w,h),foot,sh); a=a[...,[2,1,0,3]] if blue else a; return indexed(n,w,h,a,k,foot)
def indexed(n,w,h,a,k,foot):
    q=a[...,3]>.45; c=np.uint8(np.clip(a[...,:3],0,1)*255+.5); im=Image.fromarray(c[q][None]); pal=np.array(im.quantize(15,method=0,dither=0,kmeans=3).getpalette()[:45],float); pal=np.concatenate([pal,np.zeros(45-len(pal))]).reshape(-1,3); I=((c[:,:,None,:].astype(float)-pal)**2).sum(-1).argmin(-1)+1; I[~q]=0
    pal=np.vstack([[90,140,90],pal]); v=np.clip(np.round(pal/255*31),0,31).astype(int); p=(v[:,0]|v[:,1]<<5|v[:,2]<<10).astype('<u2').tobytes(); d=(I[:,0::2]|I[:,1::2]<<4).astype(np.uint8).tobytes(); return n,struct.pack('<HHHHI',w,h,3|8,16,len(d))+p+d,(w/k,h/k,-foot/k),a
#        what stands in each world, number by number (6 to 8: only the first two worlds)
WORLD=[('sofa','shelf','lamp','table','plant','tv','cattree','clock','aquarium'),('tree','bush','sunflower','fence','cottage','shroom','tulips','birdhouse3','log3'),('chimney','tank','antenna','acunit','tower','plant'),('light','boat','barrel','shack','umbrella','bollard'),('rack','lantern','pillar','pipes','bottles','barrel'),('pine','snowman','cabin','igloo','rock','lamppost')]
def make():
    from multiprocessing import Pool
    with Pool(4) as p: return p.map(solid,SOLID+FO,1),p.map(flatpic,FLAT,1)
if __name__=='__main__':
    S,F=make(); print([(k,s,len(t),[(n,struct.unpack('<I',b[24:28])[0]) for n,b in ms]) for k,ms,t,s in S]); W=Image.new('RGB',(1040,280),(110,170,110)); x=y=0
    for n,t,d,a in F:
        s=Image.fromarray(np.uint8(np.clip(a,0,1)*255))
        if x+s.width>1040: x=0; y+=132
        W.paste(s,(x,y),s); x+=s.width+4
    W.resize((2080,560),0).save('/tmp/claude-0/s/341932493820/scratchpad/x.png')
