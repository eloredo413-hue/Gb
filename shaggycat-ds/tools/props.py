"""Things to pick up, blocks, and the scenery of the six worlds."""
from kit import *
from foes import coat,plain,when,eyeball,S,C
from shaggy import strokes,over
sin,cos=np.sin,np.cos
def flat(c): return lambda P,N,A,B: np.broadcast_to(rgb(c),P.shape).copy()
def side(c,lo=None,hi=None):
    """by which way it looks: top light, sides plain, right and below darker"""
    c=rgb(c); lo=mix(c,rgb('201048'),.32) if lo is None else rgb(lo); hi=mix(c,(1,1,1),.22) if hi is None else rgb(hi); return lambda P,N,A,B: over(over(np.broadcast_to(c,P.shape).copy(),N[...,1]>.6,hi),N[...,1]<-.6,lo)
def planks(a,b,n=4,vert=False,line='402018',nail=True):
    a,b=rgb(a),rgb(b)
    def f(P,N,A,B):
        x,y=(B,A) if vert else (A,B); k=np.floor(y*n); c=np.where((hash2(k,k*0,3)>.5)[...,None],a,mix(a,b,.35)); c=over(c,strokes(y,x+hash2(k,0*k),n*6,5,.88,2),b); c=over(c,(y*n%1)<.10,rgb(line)); return over(c,(np.abs(np.abs(x-.5)-.43)<.03)&(np.abs(y*n%1-.55)<.12),rgb(line)) if nail else c
    return f
def framed(p,c,w=.10,line='402018'):
    c=rgb(c); return lambda P,N,A,B:over(over(p(P,N,A,B),np.maximum(np.abs(A-.5),np.abs(B-.5))>.5-w*1.3,rgb(line)),np.maximum(np.abs(A-.5),np.abs(B-.5))>.5-w,mix(c,(1,1,1),.0)) 
def bricks(a,b,m,nx=4,ny=8):
    a,b,m=rgb(a),rgb(b),rgb(m)
    def f(P,N,A,B): r=np.floor(B*ny); x=A*nx+.5*(r%2); k=np.floor(x); c=np.where((hash2(k,r,5)>.72)[...,None],b,a); c=over(c,(B*ny%1)>.84,mix(a,(1,1,1),.25)); return over(c,((B*ny%1)<.14)|((x%1)<.07),m)
    return f
def tiles(a,b,line,nx=4,ny=5):
    a,b,line=rgb(a),rgb(b),rgb(line)
    def f(P,N,A,B): r=np.floor(B*ny); x=(A*nx+.5*(r%2))%1; y=B*ny%1; e=y-.30+1.1*(x-.5)**2*1.0; c=over(np.broadcast_to(a,P.shape).copy(),y>.62,b); c=over(c,(np.abs(x-.5)>.46),line); return over(c,y<.16+.5*(np.abs(x-.5))**2*2,line)
    return f
def panes(p,wins,glass='a8dcf8',bar='fff8f0',lit=None):
    """windows painted on a wall: (x0,y0,x1,y1) in 0..1"""
    def f(P,N,A,B):
        c=p(P,N,A,B)
        for x0,y0,x1,y1 in wins:
            i=(A>x0)&(A<x1)&(B>y0)&(B<y1); w=.022; o=(A>x0-w)&(A<x1+w)&(B>y0-w*1.4)&(B<y1+w); c=over(c,o,rgb('38243c')); c=over(c,i,rgb(lit or glass)); u=(A-x0)/(x1-x0); v=(B-y0)/(y1-y0); c=over(c,i&(((u+v*.8)%1)<.22),mix(rgb(lit or glass),(1,1,1),.6)); c=over(c,i&((np.abs(u-.5)<.05)|(np.abs(v-.5)<.05)),rgb(bar))
        return c
    return f
def cyl(m,x,y0,y1,z,r,p,tex=(16,16),n=8,top=None,r2=None,cap=True,bones=None):
    r2=r if r2 is None else r2; m.surf(lathe([(r,y0),(r2,y1)],c=(x,0,z)),n,1,p,tex,sym=False,bones=bones); 
    if cap: m.surf(lathe([(r2,y1),(0.001,y1)],c=(x,0,z)),n,1,top or p,(8,8),hard=False,bones=bones)
# ------------------------------------------------------------------ items
def _fish(at,a,hi,lo,fin):
    m=Model(at,dict(body=(None,(0,0,0)),tail=('body',(0,0,-.20)))); p=when(coat(a,hi,lo,20,5,.75,under='fff0c0',uy=-.35),lambda P,N,A,B:np.abs(P[...,2]-.12)<.014,lo)
    m.surf(limb([(0,0,-.24),(0,0,-.18),(0,.01,.02),(0,0,.22),(0,-.01,.32)],[(.02,.05),(.045,.08),(.115,.20),(.09,.13),.01],ref=(0,-1,0)),6,4,p,(24,28),bones=['tail']+['body']*4,rows=[0,.18,.45,.75,1])
    m.surf(limb([(0,0,-.19),(0,0,-.30),(0,0,-.42)],[(.02,.05),(.022,.14),(.006,.22)],ref=(0,1,0)),4,1,plain(fin,lo),(12,12),bones='tail'); m.surf(limb([(0,.15,.02),(0,.26,-.05)],[(.10,.02),(.05,.006)],ref=(1,0,0)),4,1,plain(fin,lo),(8,8),bones='body')
    m.surf(ball((.085,.04,.20),.045),5,3,eyeball(size=.55),(12,12),bones='body',twin=True,sym=False); m.anim('swim',10,lambda t:{'tail':(0,26*S(t),0),'body':(0,-6*S(t),0)}); return m
def fish(at): return _fish(at,'ff8c28','ffc060','c04818','e86018')
def gold(at): return _fish(at,'ffd030','fff8a0','d88810','f0a818')
def milk(at):
    m=Model(at); m.surf(lathe([(.02,0),(.17,0),(.18,.05),(.18,.34),(.09,.46),(.09,.54)]),10,5,when(plain('f8fcff','b8c8f0'),lambda P,N,A,B:(P[...,1]>.12)&(P[...,1]<.27),'58a8f0'),(24,24)); m.surf(lathe([(.11,.52),(.11,.61),(.01,.62)]),8,2,plain('e83848'),(8,8)); return m
def yarn(at,c='f05888',hi='ff98b8',lo='a82860'):
    m=Model(at); m.surf(ball((0,0,0),.24),10,7,lambda P,N,A,B:np.where((((P[...,0]*.8+P[...,1]+P[...,2]*.5)*14)%1<.28)[...,None],rgb(lo),np.where((((P[...,0]-P[...,1]*.7)*9)%1<.25)[...,None],rgb(hi),rgb(c))),(32,32),sym=False); return m
def tuna(at):
    m=Model(at); m.surf(lathe([(.30,0),(.31,.02),(.31,.28),(.30,.30)]),12,3,when(plain('38a0e8'),lambda P,N,A,B:(np.abs(B-.5)<.26)&(np.abs((A*4)%1-.5)<.30+.1*cos((A*4%1-.5)*9)),'ffe050'),(40,16),sym=False); m.surf(lathe([(.30,.30),(.26,.28),(.24,.31),(.01,.33)]),12,3,when(plain('ff9880','d06058'),lambda P,N,A,B:B<.4,'d8e0f0'),(16,16)); return m
def bell(at):
    m=Model(at,dict(hang=(None,(0,1.35,0)),clap=('hang',(0,1.30,0)))); w=side('a06838')
    m.surf(lathe([(.02,.62),(.34,.62),(.33,.68),(.24,.78),(.20,1.02),(.12,1.18),(.01,1.22)]),12,6,when(when(plain('ffc828','e08818'),lambda P,N,A,B:np.abs(B-.42)<.05,'e08818'),lambda P,N,A,B:(np.abs((A+.13)%1-.0)<.035)&(B>.5)&(B<.8),'fff8b0'),(40,32),bones='hang',sym=False); m.surf(ball((0,.58,0),.09),6,4,plain('c06810'),(8,8),bones='clap'); m.surf(lathe([(.06,1.18),(.06,1.34)]),6,1,plain('e08818'),(8,8),bones='hang')
    J=m; m.J['post']=(None,(0,0,0)); m.names=list(m.J)
    m.box((-.52,.75,0),(.13,1.5,.13),w,(8,24),'post',skip='d'); m.box((.52,.75,0),(.13,1.5,.13),w,(8,24),'post',skip='d'); m.box((0,1.46,0),(1.34,.14,.18),w,(24,8),'post')
    m.anim('still',1,lambda t:{}); m.anim('ring',24,lambda t:{'hang':(0,0,46*sin(t*6*pi)*(1-t)),'clap':(0,0,-30*sin(t*6*pi)*(1-t))},False); return m
def basket(at):
    m=Model(at); w=lambda P,N,A,B:np.where((((np.floor(A*20)+np.floor(B*6))%2)<1)[...,None],rgb('e0a050'),rgb('a86428')); m.surf(lathe([(.62,0),(.74,.12),(.80,.42),(.72,.46)]),14,3,w,(48,16),sym=False); m.surf(lathe([(.72,.46),(.64,.22),(.01,.22)]),14,2,when(plain('e85868','a83050'),lambda P,N,A,B:((A*12)%1<.3)&(B>.5),'ff98a0'),(24,16)); return m
def heart(at):
    m=Model(at); f=lambda u,v:(lambda a,q:np.stack([q*.30*np.abs(sin(a))**1.1*np.sign(sin(a)),.05+q*.30*(cos(a)+.38*np.abs(sin(a))**1.2-.25*(cos(a)<0)*np.abs(cos(a))),(1-q*q)**.5*.13*np.sign(np.asarray(v)-.5)],-1))(2*pi*np.asarray(u,float),np.sqrt(np.clip(1-(2*np.asarray(v,float)-1)**2,0,1))); m.surf(f,12,6,plain('f03050','a01848'),(16,16)); return m
def face(at):
    import shaggy; m=Model(at); g=lambda f,s=.62:(lambda u,v:(f(u,v)-shaggy.HC)*s)
    m.surf(g(shaggy.headf),12,8,lambda P,N,A,B:shaggy.headpaint(P/.62+shaggy.HC,N,A,B),(32,32)); m.surf(g(limb([(.215,1.20,.42),(.245,1.36,.42),(.285,1.53,.40)],[(.145,.075),(.095,.05),(.008,.008)],ref=(-.15,0,1))),5,2,plain('3b3868'),(8,8),twin=True)
    m.surf(g(lambda u,v:shaggy.HC+(shaggy.headf(u,v)-shaggy.HC)*1.012),2,3,lambda P,N,A,B:shaggy.eyepaint('open')(P/.62+shaggy.HC,N,A,B),(24,24),sym=False,twin=True,cols=np.linspace(.018,.158,3),rows=np.linspace(.36,.70,4)); return m
def crate(at,small=0):
    """boards in a nailed frame with a brace across"""
    a,b,ln,hi,fr=[rgb(x) for x in('d08840','a86428','4c2410','f0b468','e8a450')]
    def p(P,N,A,B):
        if small:
            k=np.floor(A*4); c=a+(b-a)*(hash2(k,k*0,3)*.5)[...,None]; c=over(c,(A*4%1)<.25,mix(b,ln,.3)); d=np.abs(A-B); c=over(c,d<.17,ln); c=over(c,d<.105,hi); e=np.maximum(np.abs(A-.5),np.abs(B-.5)); up=(B-.5>=np.abs(A-.5))|(.5-A>=np.abs(B-.5)); c=over(c,e>.315,ln); c=over(c,e>.376,fr); return over(over(c,(e>.43)&up,mix(hi,(1,1,1),.3)),(e>.43)&~up,b)
        k=np.floor(A*5); g=A*5%1; c=a+(b-a)*(hash2(k,k*0,3)*.6)[...,None]; c=over(c,strokes(B,A,5,26,.86,2),b); c=over(c,g<.09,ln); c=over(c,(g>.09)&(g<.20),hi)
        d=np.abs(A-B); c=over(c,d<.135,ln); c=over(c,d<.105,fr); c=over(c,(A-B>-.105)&(A-B<-.07),hi); c=over(c,(A-B<.105)&(A-B>.06),b)
        e=np.maximum(np.abs(A-.5),np.abs(B-.5)); c=over(c,e>.325,ln); c=over(c,e>.355,fr); c=over(c,(e>.355)&strokes(A+B,A-B,9,22,.88,4),mix(fr,b,.6)); up=(B-.5>=np.abs(A-.5)); lf=(.5-A>=np.abs(B-.5)); c=over(c,(e>.455)&(up|lf),mix(hi,(1,1,1),.35)); c=over(c,(e>.455)&~(up|lf),b)
        for x in(.09,.91):
            for y in(.09,.91): r=np.hypot(A-x,B-y); c=over(c,r<.040,ln); c=over(c,np.hypot(A-x+.01,B-y-.01)<.017,rgb('e8e0f0'))
        return c
    m=Model(at); m.box((0,.5,0),(1,1,1),p,(16,16) if small else (32,32)); return m
def boxq(at,used=0,small=0):
    """a gold block with bevelled edges, a sunken panel with a raised paw, and a stud in every corner; used: dull bronze, empty and dented"""
    m=Model(at); G=[rgb(x) for x in(('ffc020','ffe878','e08808','8c4808','fff8c8') if not used else ('a87c58','c8a07c','80583c','4c3024','d8b898'))]; a,hi,lo,ink,wh=G
    def front(P,N,A,B):
        t=np.clip(B,0,1)[...,None]; c=a+(hi-a)*np.clip(t*1.3-.55,0,1)+(lo-a)*np.clip(.42-t,0,1); x,y=np.abs(A-.5),np.abs(B-.5); e=np.maximum(x,y); r=np.maximum(np.maximum(x,y),(x+y)*.80)
        c=over(c,(r>.335)&(r<.375),ink); c=over(c,(r>.300)&(r<=.335)&(A-B<0.0),lo); c=over(c,(r>.300)&(r<=.335)&(A-B>=0.0),hi)       # the rim of the panel: shade above, light below
        for sx in(.085,.915):
            for sy in(.085,.915): d=np.hypot(A-sx,B-sy); c=over(c,d<.052,ink); c=over(c,d<.036,hi); c=over(c,np.hypot(A-sx+.012,B-sy-.012)<.016,wh)
        def paw(ox,oy,k=1.):
            q=((A-.5-ox)/(.155*k))**2+((B-.40-oy)/(.120*k))**2<1; q|=(((A-.5-ox)/(.10*k))**2+((B-.345-oy)/(.09*k))**2<1)
            for x_,y_ in((.315,.535),(.430,.640),(.570,.640),(.685,.535)): q|=((A-x_-ox)/(.058*k))**2+((B-y_-oy)/(.076*k))**2<1
            return q
        if not used: c=over(c,paw(.016,-.022,1.16),ink); c=over(c,paw(0,0,1.10),rgb('a03c08')); c=over(c,paw(0,0,.92),rgb('ffffff')); c=over(c,paw(0,0,.92)&(B<.42),rgb('ffe0a8')); c=over(c,paw(0,0,.92)&(B<.32),rgb('f8b868'))
        else: c=over(c,paw(0,0,1.0),lo); c=over(c,paw(.012,-.016,.86),mix(a,lo,.5)); c=over(c,(np.abs(A-.74-.05*sin(B*30))<.012)&(B>.66)&(B<.86),ink)
        return c
    def front_s(P,N,A,B):                                                    # for the 2.5D game, where a block is 16 dots wide: few bold shapes
        t=np.clip(B,0,1)[...,None]; c=a+(hi-a)*np.clip(t*1.5-.7,0,1)+(lo-a)*np.clip(.36-t,0,1); x,y=np.abs(A-.5),np.abs(B-.5); c=over(c,(np.abs(x-.43)<.036)&(np.abs(y-.43)<.036),ink)
        def paw(k,oy=0):
            q=((A-.5)/(.205*k))**2+((B-.33-oy)/(.165*k))**2<1
            for x_,y_ in((.215,.55),(.395,.735),(.605,.735),(.785,.55)): q|=((A-x_)/(.075*k*(1.12 if k>1 else 1)))**2+((B-y_-oy)/(.100*k*(1.05 if k>1 else 1)))**2<1
            return q
        if used: return over(c,paw(1.),lo)
        c=over(c,paw(1.38),rgb('a84408')); c=over(c,paw(1.),rgb('ffffff')); return over(c,paw(1.)&(B<.27),rgb('ffd890'))
    def side_(P,N,A,B): c=a+(lo-a)*np.clip(.9-B*.9,0,1)[...,None]; x,y=np.abs(A-.5),np.abs(B-.5); r=np.maximum(np.maximum(x,y),(x+y)*.80); c=over(c,(r>.335)&(r<.375),ink); return over(c,r<.30,mix(a,lo,.6))
    def top(P,N,A,B): x,y=np.abs(A-.5),np.abs(B-.5); r=np.maximum(np.maximum(x,y),(x+y)*.80); c=np.broadcast_to(hi,P.shape).copy(); c=over(c,(r>.335)&(r<.375),mix(ink,a,.4)); return over(c,r<.30,mix(hi,a,.5))
    d=.065; i=.5-d; sh={}; FR=dict(f=((1,0,0),(0,1,0),(0,0,1)),r=((0,0,-1),(0,1,0),(1,0,0)),b=((-1,0,0),(0,1,0),(0,0,-1)),l=((0,0,1),(0,1,0),(-1,0,0)),t=((1,0,0),(0,0,-1),(0,1,0)),d=((1,0,0),(0,0,1),(0,-1,0)))
    for k,(X,Y,Z) in FR.items():
        X,Y,Z=V(*X),V(*Y),V(*Z); o=V(0,.5,0)+Z*.5; q=[o+X*i*u+Y*i*v for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; g=k if k in 'ft' else 's'; sh[g]=m.face(q,dict(f=front_s if small else front,t=top).get(g,side_),((14,14) if small else (36,36)) if g=='f' else (12,12),share=sh.get(g))
    bev=lambda c:(lambda P,N,A,B:over(np.broadcast_to(rgb(c),P.shape).copy(),(A<.0),ink)); C_=V(0,.5,0); LT,MD,DK=mix(hi,wh,.6),a,mix(lo,ink,.35)
    for z in(1,-1):
        for s_ in(1,-1):
            for ax in range(3 if z>0 else 3):                               # twelve edges
                if ax==0: q=[(-i*s_,s_*i,z*.5),(i*s_,s_*i,z*.5),(i*s_,s_*.5,z*i),(-i*s_,s_*.5,z*i)]; col=LT if s_>0 else DK
                elif ax==1: q=[(s_*i,-i*s_,z*.5),(s_*.5,-i*s_,z*i),(s_*.5,i*s_,z*i),(s_*i,i*s_,z*.5)]; col=LT if s_<0 else DK
                else: q=[(z*.5,s_*i,i*s_*z),(z*.5,s_*i,-i*s_*z),(z*i,s_*.5,-i*s_*z),(z*i,s_*.5,i*s_*z)]; col=LT if s_>0 else DK
                P=[np.array(p) for p in q]; n=np.cross(P[1]-P[0],P[2]-P[0]); P=P if n@sum(P)>0 else P[::-1]; key='LT' if col is LT else 'DK'; sh[key]=m.face([p+C_ for p in P],(lambda c:lambda P,N,A,B:np.broadcast_to(c,P.shape).copy())(col),(4,4),share=sh.get(key))
    for x in(1,-1):
        for y in(1,-1):
            for z in(1,-1): P=[np.array(p,float) for p in((x*i,y*i,z*.5),(x*.5,y*i,z*i),(x*i,y*.5,z*i))]; P=P if np.cross(P[1]-P[0],P[2]-P[0])@sum(P)>0 else P[::-1]; m.face([P[0]+C_,P[1]+C_,P[2]+C_,P[2]+C_],None,(4,4),share=sh['LT' if y>0 else 'DK'])
    return m
def used(at): return boxq(at,1)
def carton(at):
    """an open cardboard box: walls with an inside, four flaps folded out from the rim"""
    m=Model(at); card=coat('cc9860','dcac74','b8844c',8,3,.92); tape='ecd4a4'; X,Y,Z=.68,.84,.50
    paw=lambda P,N,A,B:(np.hypot((A-.5)*1.5,B-.36)<.13)|np.any([np.hypot((A-.5-x)*1.5,B-y)<.055 for x,y in((-.15,.52),(-.055,.61),(.055,.61),(.15,.52))],0)
    front=when(when(card,lambda P,N,A,B:(np.abs(A-.5)<.05)&(B>.78),tape),paw,'8c5c30'); m.box((0,Y/2,0),(2*X,Y,2*Z),front,(24,16),skip='td',paints={'l':when(card,lambda P,N,A,B:(np.abs(A-.5)<.07)&(B>.7),tape),'r':when(card,lambda P,N,A,B:(np.abs(A-.5)<.07)&(B>.7),tape)})
    ins=lambda P,N,A,B:rgb('a87444')*(.45+.55*np.asarray(B)[...,None]); x,z=X-.02,Z-.02; q=m.face([(x,.03,z),(-x,.03,z),(-x,Y,z),(x,Y,z)],ins,(8,8)); [m.face(F,ins,(8,8),share=q) for F in([(-x,.03,-z),(x,.03,-z),(x,Y,-z),(-x,Y,-z)],[(-x,.03,z),(-x,.03,-z),(-x,Y,-z),(-x,Y,z)],[(x,.03,-z),(x,.03,z),(x,Y,z),(x,Y,-z)])]
    m.face([(-x,.03,z),(x,.03,z),(x,.03,-z),(-x,.03,-z)],flat('5c3c24'),(4,4)); fl=when(card,lambda P,N,A,B:B>.90,'ecc48c'); sh=None; o,d=.17,-.13      # all four flaps the same length, all folded out to the same angle
    for F in([(-X,Y,Z),(X,Y,Z),(X,Y+d,Z+o),(-X,Y+d,Z+o)],[(X,Y,-Z),(-X,Y,-Z),(-X,Y+d,-Z-o),(X,Y+d,-Z-o)],[(X,Y,Z),(X,Y,-Z),(X+o,Y+d,-Z),(X+o,Y+d,Z)],[(-X,Y,-Z),(-X,Y,Z),(-X-o,Y+d,Z),(-X-o,Y+d,-Z)]): sh=m.face(F,fl,(24,8),share=sh,double=True)
    return m
def post(at):
    """the end of a stage: a scratching post"""
    m=Model(at,dict(base=(None,(0,0,0)),flag=(None,(0,6.6,0)))); rope=lambda P,N,A,B:np.where((((B*24+A*2)%1)<.26)[...,None],rgb('b07838'),rgb('e8c080')); car=coat('4878d8','78a8f8','2c4898',12,4,.8)
    bf=lambda c,hi,lo:(lambda P,N,A,B:over(over(over(np.broadcast_to(rgb(c),P.shape).copy(),B>.70,rgb(hi)),B<.24,rgb(lo)),(np.abs(A-.5)>.478),rgb(lo)))
    for y,h,x,z,(c,hi,lo) in((.13,.26,1.7,1.5,('3c70d0','88b8ff','20408c')),(.35,.18,1.15,1.0,('e8b84c','ffe898','a87020'))): m.box((0,y,0),(x,h,z),bf(c,hi,lo),(24,8),'base',skip='td'); m.box((0,y,0),(x,h,z),flat(hi),(8,8),'base',skip='frbld')
    m.surf(lathe([(.15,.2),(.15,6.4)]),7,1,rope,(16,64),sym=False,bones='base'); m.surf(lathe([(.02,6.38),(.42,6.40),(.42,6.56),(.02,6.58)]),10,3,car,(24,8),bones='base',sym=False)
    m.surf(limb([(0,6.55,0),(0,6.95,0)],[.03,.03]),4,1,plain('fff0c0'),(4,8),bones='flag'); m.surf(ball((0,7.12,0),.20),8,6,lambda P,N,A,B:np.where((((P[...,0]+P[...,1])*12)%1<.3)[...,None],rgb('a82860'),rgb('f05888')),(16,16),bones='flag',sym=False)
    m.anim('sway',20,lambda t:{'flag':(0,0,10*S(t))}); return m
def spring(at):
    m=Model(at,dict(low=(None,(0,0,0)),top=('low',(0,.34,0)))); p=when(coat('e84868','ff90a0','982850',16,4,.85),lambda P,N,A,B:np.abs(B-.5)<.07,'ffd048'); m.surf(limb([(0,.0,0),(0,.02,0),(0,.20,0),(0,.42,0),(0,.44,0)],[.05,(.42,.42),(.52,.52),(.40,.40),.02],ref=(0,0,1),pw=3.4),12,7,p,(32,20),bones=['low']*4+['top']*4,sym=False); m.surf(ball((0,.45,0),(.07,.04,.07)),6,3,plain('ffd048'),(8,8),bones='top')
    m.anim('still',1,lambda t:{}); m.anim('boing',12,lambda t:{'top':((0,0,0),(0,max(-.15,.42*sin(t*3.5*pi)*(1-t)),0))},False); return m
def cheese(at):
    m=Model(at); p=lambda P,N,A,B:over(np.broadcast_to(rgb('ffd040'),P.shape).copy(),noise(P,6.5,4)>.68,rgb('d88c18')); a,b,c=(-.28,-.2,.24),(.28,-.2,.24),(0,-.2,-.34); u=lambda q:(q[0],.18,q[2]); m.face([a,b,u(b),u(a)],p,(16,16)); m.face([b,c,u(c),u(b)],p,(16,16)); m.face([c,a,u(a),u(c)],p,(16,16)); m.face([u(a),u(b),u(c),u(c)],p,(16,16)); m.face([c,c,b,a][::1],p,(16,16)); return m
def spikes(at):
    m=Model(at); sh=None; p=when(plain('c8d4f0','8088b8'),lambda P,N,A,B:N[...,0]>.2,'8890c0')
    for x in(-.33,0,.33):
        for z in(-.62,0): sh=m.surf(limb([(x,0,z),(x,.62,z)],[.165,.006]),4,1,p,(8,12),share=sh,sym=False)
    return m
def board(at): m=Model(at); m.box((0,-.13,0),(2,.26,1.5),planks('e0a058','b06c30',2),(32,12),paints={'t':planks('f0b868','c88040',4),'f':planks('d09048','a06028',1)}); return m
def crumb(at): m=Model(at); m.box((0,-.11,0),(1,.22,1.5),planks('c08858','885030',1),(16,8),paints={'t':when(planks('d8a470','a06c40',3),lambda P,N,A,B:(np.abs(A-.5-.18*sin(B*9))<.05),'4a2818')}); return m
def cloudp(at): m=Model(at); [m.surf(ball(c,r),8,5,plain('ffffff','c8dcf8'),(8,8)) for c,r in(((0,0,0),(.6,.34,.4)),((-.55,-.08,0),(.4,.24,.32)),((.55,-.08,0),(.42,.26,.32)))]; return m
def key(at): return fish(at)
ITEMS='fish gold milk yarn tuna bell basket face crate boxq used carton post spring cheese spikes board crumb'.split()
# ------------------------------------------------------------------ scenery. World 0: the house
def sofa(at):
    m=Model(at); p=coat('4878c8','78a8f0','2c4888',24,5,.88); c=coat('6090e0','90c0ff','3858a0',16,4,.88); m.box((0,.55,-.1),(3.6,.7,1.5),p,(32,16),skip='d'); m.box((0,1.35,-.70),(3.6,1.5,.5),p,(32,16),skip='d',top=.96); sh=None
    for s in(-1,1): sh=m.surf(limb([(s*1.75,.2,-.8),(s*1.75,.95,-.8+.0),(s*1.75,1.0,.55),(s*1.75,.2,.70)],[(.28,.28)]*4,ref=(1,0,0)),6,5,p,(16,24),share=sh); 
    [m.box((x,1.02,.05),(1.5,.34,1.25),c,(24,16),top=.93) for x in(-.76,.76)]; m.box((-1.1,1.45,-.25),(.7,.6,.22),when(plain('ffc838'),lambda P,N,A,B:np.abs(A-B)<.12,'e84858'),(16,16),M=rot(-14,0,8)); return m
def shelf(at):
    m=Model(at); w=planks('a86838','703c20',3,True)
    def books(P,N,A,B):
        r=np.floor(B*4); x=A*13; k=np.floor(x); C_=np.array([rgb(q) for q in('e04848','4888d8','48b058','ffc038','a058c0','f08838','f0e8d8')]); c=C_[(hash2(k,r,9)*7).astype(int)%7]; h=.55+.35*hash2(k,r,4); y=B*4%1; c=over(c,(x%1)<.12,rgb('2c1420')); c=over(c,np.abs(y-.4)<.05,mix((.5,.3,.3),(1,1,.8),.8)); c=over(c,y>h,rgb('48241c')); c=over(c,y<.13,rgb('c88850')); return over(c,(A<.05)|(A>.95)|(B>.965),rgb('c88850'))
    m.box((0,2.1,0),(2.6,4.2,.8),w,(16,32),paints={'f':books,'t':flat('c88850')},skip='d'); return m
def lamp(at): m=Model(at); cyl(m,0,0,.12,0,.42,side('705030'),(8,8)); cyl(m,0,.1,3.0,0,.05,plain('e0b048'),(8,16),5,cap=False); m.surf(lathe([(.62,2.75),(.34,3.6),(.01,3.6)]),10,2,when(plain('fff0a0','f0b850'),lambda P,N,A,B:B<.09,'e07038'),(24,20)); return m
def table(at):
    m=Model(at); w=planks('c07838','884818',4); m.box((0,1.55,0),(3.4,.18,1.9),w,(32,8),paints={'t':planks('d89048','a86028',5)}); sh=None
    for x in(-1.5,1.5):
        for z in(-.8,.8): sh=m.box((x,.73,z),(.2,1.46,.2),w,(8,24),skip='td',share=sh)
    m.surf(lathe([(.02,1.66),(.30,1.68),(.36,1.95),(.30,2.0)]),10,3,when(plain('58c8f0'),lambda P,N,A,B:np.abs(B-.6)<.12,'ffffff'),(24,12)); return m
def plant(at):
    m=Model(at); m.surf(lathe([(.26,0),(.40,.55),(.46,.55),(.46,.70),(.02,.66)]),9,4,when(plain('d86838','903820'),lambda P,N,A,B:B>.92,'482818'),(24,20)); g=coat('38a848','70d868','186838',12,5,.8); sh=None
    for i in range(7): a=i/7*2*pi+.3; r=.9 if i%2 else .6; h=1.5 if i%2 else 2.0; sh=m.surf(limb([(0,.6,0),(sin(a)*r*.45,h*.85,cos(a)*r*.45),(sin(a)*r,h*.86,cos(a)*r)],[(.03,.05),(.05,.26),(.006,.02)],ref=(cos(a),0,-sin(a))),4,4,g,(12,24),share=sh)
    return m
def tv(at): m=Model(at); m.box((0,.45,0),(2.4,.9,1.0),planks('b87840','704020',2),(24,16),skip='d'); m.box((0,1.65,0),(2.0,1.5,.8),side('403850'),(16,16),paints={'f':lambda P,N,A,B:over(over(np.broadcast_to(rgb('403850'),P.shape).copy(),(np.abs(A-.44)<.36)&(np.abs(B-.5)<.38),np.where((B<.42)[...,None],rgb('58c058'),rgb('78d0ff'))),(A>.86)&(np.abs(B*4%1-.5)<.2)&(B>.4),rgb('f0c040'))},skip='d',top=.94); [m.surf(limb([(0,2.4,-.1),(s*.5,3.1,-.1)],[.025,.02]),4,1,plain('b0b8d8'),(4,8)) for s in(-1,1)]; return m
# world 1: the garden
def tree(at,lf=('30a048','70d860','186838'),fruit='f03848'):
    m=Model(at); b=lambda P,N,A,B:over(np.broadcast_to(rgb('9c6030'),P.shape).copy(),strokes(A,B,9,4,.7,2,.8),rgb('683818')); at.trunk=m.surf(limb([(0,0,0),(.05,.9,0),(-.03,1.8,0),(0,2.6,0)],[.36,.22,.20,.26]),6,3,b,(24,32)); L=coat(lf[0],lf[1],lf[2],30,9,.76,uy=-.35); L=when(L,lambda P,N,A,B:(noise(P,2.6,8)>.80)&(N[...,1]>-.3),fruit) if fruit else L
    for c,r in(((0,3.4,0),(1.35,1.15,1.25)),((-.85,2.9,.25),(.85,.72,.8)),((.85,3.0,-.15),(.85,.75,.8))): at.leaf=m.surf(ball(c,r),*((9,6) if c[0]==0 else (7,5)),L,(40,40))
    return m
def bush(at): m=Model(at); L=when(coat('38b050','80e068','1c7840',20,6,.75),lambda P,N,A,B:noise(P,4,8)>.80,'ffb0d0'); at.shrub=[m.surf(ball(c,r),*((8,5) if c[0]==0 else (7,4)),L,(32,24)) for c,r in(((0,.42,0),(.75,.62,.6)),((-.62,.28,.1),(.5,.42,.45)),((.62,.30,.05),(.5,.44,.45)))]; return m
# the same two with few faces, for the island map where dozens stand together
def treelow(at):
    m=Model(at); m.surf(limb([(0,0,0),(-.03,1.8,0),(0,2.6,0)],[.36,.20,.26]),4,1,None,(24,32),share=at.trunk)
    for c,r in(((0,3.4,0),(1.35,1.15,1.25)),((-.85,2.9,.25),(.85,.72,.8)),((.85,3.0,-.15),(.85,.75,.8))): m.surf(ball(c,r),*((7,4) if c[0]==0 else (5,3)),None,(40,40),share=at.leaf)
    return m
def bushlow(at): m=Model(at); [m.surf(ball(c,r),6,3,None,(32,24),share=at.shrub[0]) for c,r in(((0,.42,0),(.75,.62,.6)),((-.62,.28,.1),(.5,.42,.45)),((.62,.30,.05),(.5,.44,.45)))]; return m
def sunflower(at):
    m=Model(at); m.surf(limb([(0,0,-.06),(.05,.8,-.09),(0,1.5,-.12),(0,1.84,-.06)],[.06,.05,.045,.03]),5,3,plain('38a040','1c7030'),(8,16)); m.surf(limb([(.03,.7,0),(.35,1.0,.1),(.62,.9,.15)],[(.02,.03),(.03,.18),(.004,.01)],ref=(0,0,1)),4,3,plain('48b848','1c7030'),(8,12),twin=True)
    q=lambda P,N,A,B:(lambda r,a:over(over(np.broadcast_to(rgb('ffc820'),P.shape).copy(),(a%1)<.14,rgb('d88810')),r<.30,rgb('784018')))(np.hypot(P[...,0],P[...,1]-1.85),np.arctan2(P[...,0],P[...,1]-1.85)/(2*pi)*11+5)
    m.surf(moved(lathe([(.01,.10),(.28,.12),(.56,.04),(.56,-.02),(.01,-.06)]),rot(84),(0,1.85,.10)),11,4,q,(40,40),sym=False); return m
def fence(at): m=Model(at); w=plain('fff8f0','c0c0e0'); [m.box((x,.55,0),(.24,1.1,.10),w,(8,16),skip='d') for x in(-.75,-.25,.25,.75)]; [m.box((0,y,-.07),(2.0,.13,.06),w,(16,4),skip='d') for y in(.35,.8)]; return m
def snowroof(P,N,A,B):
    """tiles along the eaves, thick snow above them with a scalloped edge and soft drifts"""
    e=.20+.055*sin(A*31)+.035*sin(A*13+1); c=tiles('b04838','d87058','702030')(P,N,A,B); t=np.clip((B-e)/(1-e),0,1); s=rgb('c8dcf8')+(rgb('ffffff')-rgb('c8dcf8'))*np.clip(t*2.2+.15*sin(A*19+B*9),0,1)[...,None]
    s=over(s,(np.abs(B-.52-.05*sin(A*17+2))<.022)&(sin(A*23)>-.1),rgb('dce8fc')); s=over(s,(np.abs(B-.76-.04*sin(A*14))<.020)&(sin(A*17+1)>.1),rgb('dce8fc')); c=over(c,B>e-.05,rgb('6c2c48')); return over(over(c,B>e,s),(B>e)&(B<e+.05),rgb('9cb8e8'))
def cottage(at,wall='fff0d0',roof=('e04838','ff8860','901c30'),snow=False):
    m=Model(at); W=coat(wall,'ffffff',mix(rgb(wall),rgb('8060a0'),.25),14,6,.92); f=when(panes(W,((.12,.38,.36,.72),(.64,.38,.88,.72)),lit='ffe078' if snow else None),lambda P,N,A,B:(np.abs(A-.5)<.09)&(B<.62),'8c4828'); m.box((0,1.45,0),(4,2.90,3),W,(24,24),paints={'f':f,'r':panes(W,((.3,.4,.7,.72),),lit='ffe078' if snow else None),'l':panes(W,((.3,.4,.7,.72),),lit='ffe078' if snow else None)},skip='td')
    R=snowroof if snow else tiles(*roof); Q=[(-2.4,2.6,1.95),(2.4,2.6,1.95),(2.4,4.6,0),(-2.4,4.6,0)]; sh=m.face(Q,R,(48,32)); m.face([(-a,b,-c) for a,b,c in Q],R,(48,32),share=sh)
    U=flat(mix(rgb(roof[2]),rgb('201018'),.25)) if not snow else flat('6c4030'); E=flat('e4ecfc') if snow else flat(roof[1]); u=.24                    # the roof is a slab: a board along each end and along the eaves, and an underside, well clear of the walls
    for s in(1,-1):
        m.face([(-s*2.4,2.6-u,s*1.95),(s*2.4,2.6-u,s*1.95),(s*2.4,2.6,s*1.95),(-s*2.4,2.6,s*1.95)],E,(4,4)); m.face([(s*2.4,2.6-u,s*1.95),(-s*2.4,2.6-u,s*1.95),(-s*2.4,4.6-u,0),(s*2.4,4.6-u,0)],U,(4,4))
        for k in(1,-1): q=[(s*2.4,2.6-u,k*1.95),(s*2.4,4.6-u,0),(s*2.4,4.6,0),(s*2.4,2.6,k*1.95)]; m.face(q if s*k<0 else q[::-1],E,(4,4))
        m.face([(s*2.0,2.88,1.5*s),(s*2.0,2.88,-1.5*s),(s*2.0,4.46,0),(s*2.0,4.46,0)],W,(16,16))
    m.box((1.2,4.3,.62),(.55,1.6,.5),bricks('c86850','e08868','703040',2,5),(16,24),skip='d'); return m
def shroom(at): m=Model(at); m.surf(limb([(0,0,0),(0,.3,0),(0,.62,0)],[.24,.17,.20]),7,3,plain('fff0d8','d0b0b0'),(12,12)); m.surf(lathe([(.16,.52),(.62,.56),(.58,.78),(.36,1.0),(.01,1.08)]),10,4,when(when(plain('f04058','a02048'),lambda P,N,A,B:(noise(P,4.2,2)>.66)&(P[...,1]>.58),'fff8f0'),lambda P,N,A,B:B<.24,'f0d8c0'),(32,24)); return m
# world 2: over the roofs
def chimney(at): m=Model(at); m.box((0,.9,0),(1.0,1.8,.9),bricks('c86050','e08068','68283c',3,7),(24,40),skip='d'); m.box((0,1.88,0),(1.2,.22,1.1),side('b0a0b8'),(8,8)); [cyl(m,x,1.95,2.4,0,.17,plain('d87848','903828'),(12,8),7,flat('301828')) for x in(-.24,.24)]; return m
def tank(at):
    m=Model(at); sh=None
    for x in(-.8,.8):
        for z in(-.7,.7): sh=m.box((x,.75,z),(.14,1.5,.14),side('606888'),(4,8),skip='td',share=sh)
    m.surf(lathe([(1.15,1.5),(1.2,1.55),(1.2,3.3)]),12,2,planks('c08048','804820',14,False) if 0 else (lambda P,N,A,B:over(over(np.where((((A*14)%1)<.10)[...,None],rgb('603018'),rgb('c88850')),strokes(A,B,40,4,.85,2),rgb('a06830')),(np.abs(B-.25)<.035)|(np.abs(B-.75)<.035),rgb('585c80'))),(56,32),sym=False); m.surf(lathe([(1.35,3.25),(.01,4.2)]),12,1,plain('808cb8','505888'),(16,16)); return m
def antenna(at): m=Model(at); cyl(m,0,0,2.8,0,.05,plain('a8b0d0'),(4,8),5,cap=False); [m.box((0,y,0),(w,.05,.05),side('a8b0d0'),(8,4)) for y,w in((2.7,1.5),(2.35,1.2),(2.0,.9))]; return m
def acunit(at): m=Model(at); m.box((0,.55,0),(1.4,1.1,.9),side('d8dcec','9098b8'),(24,24),paints={'f':lambda P,N,A,B:(lambda r,a:over(over(np.broadcast_to(rgb('d8dcec'),P.shape).copy(),r<.40,rgb('485070')),(r<.36)&((a%1)<.42)&(r>.08),rgb('8890b0')))(np.hypot(A-.5,B-.5),np.arctan2(A-.5,B-.5)/(2*pi)*4+r_(A,B))},skip='d'); return m
def r_(A,B): return np.hypot(A-.5,B-.5)*1.2+4
def tower(at,c=('8878b0','a898c8','584878')):
    m=Model(at); W=panes(bricks(c[0],c[1],c[2],5,16),[(x,y,x+.17,y+.13) for x in(.12,.415,.71) for y in(.10,.32,.54,.76)],glass='6078b8',lit='ffd868'); m.box((0,4,0),(3.6,8,3),W,(48,64),skip='td',paints={'r':bricks(c[0],c[1],c[2],3,16),'l':bricks(c[0],c[1],c[2],3,16)}); m.box((0,8.1,0),(3.9,.3,3.3),side('d8c8e0'),(8,8)); return m
# world 3: the harbor
def light(at):
    m=Model(at); m.surf(lathe([(1.15,0),(1.05,.5),(.95,.5),(.62,5.2)]),12,3,lambda P,N,A,B:np.where(((((P[...,1]-.5)/.95)%2)<1)[...,None],rgb('f04848'),rgb('fff8f0'))*np.where((P[...,1]<.5)[...,None],.62,1.) if 0 else np.where((P[...,1]<.55)[...,None],rgb('8088a8'),np.where(((((P[...,1]-.55)/.95)%2)<1)[...,None],rgb('fff8f0'),rgb('f04848'))),(24,64),rows=[0,.334,.667,1]); m.surf(lathe([(.62,5.2),(.92,5.25),(.92,5.4),(.5,5.42)]),12,3,plain('585c80'),(8,8)); cyl(m,0,5.4,6.2,0,.48,lambda P,N,A,B:np.where((((A*8)%1)<.16)[...,None],rgb('585c80'),rgb('ffe868')),(32,12),8,cap=False); m.surf(lathe([(.66,6.15),(.01,6.95)]),10,1,plain('f04848','981c38'),(12,12)); return m
def boat(at):
    m=Model(at); hull=lambda P,N,A,B:over(np.broadcast_to(rgb('fff4e8'),P.shape).copy(),P[...,1]<.42,rgb('d83848')); f=lambda u,v:(lambda a,t:np.stack([1.75*sin(a)*(.72+.28*t),.0+.85*t+.12*np.abs(sin(a))**3*t,.62*cos(a)*(1-.55*np.abs(sin(a))**3)*(.6+.4*t)],-1))(2*pi*np.asarray(u,float),np.asarray(v,float)); m.surf(f,12,2,hull,(40,20)); m.surf(lambda u,v:f(u,1-np.asarray(v)*0)*np.stack([1-np.asarray(v)*.999,1+0*np.asarray(v),1-np.asarray(v)*.999],-1),12,1,planks('d89850','a06830',4),(16,16))
    cyl(m,0,.7,3.9,0,.06,plain('a06838'),(4,8),5,cap=False); s1=[(.10,1.2,0),(1.45,1.2,.1),(.10,3.8,0),(.10,3.8,0)]; s2=[(-1.2,1.3,.05),(-.1,1.3,0),(-.1,3.4,0),(-.1,3.4,0)]; m.face(s1,when(plain('ffffff'),lambda P,N,A,B:(B*4%1)<.2,'78b8f0'),(24,24),double=True); m.face(s2,plain('ff8858'),(16,16),double=True); return m
def barrel(at,c=('c07838','e8a860','703c18'),band='5c6488'): m=Model(at); m.surf(lathe([(.36,0),(.48,.35),(.48,.70),(.36,1.05)]),10,3,lambda P,N,A,B:over(np.where((((A*10)%1)<.12)[...,None],rgb(c[2]),np.where((hash2(np.floor(A*10),0*np.floor(A*10),2)>.6)[...,None],rgb(c[1]),rgb(c[0]))),(np.abs(B-.17)<.05)|(np.abs(B-.83)<.05),rgb(band)),(40,24),sym=False); m.surf(lathe([(.36,1.05),(.33,1.0),(.01,1.0)]),10,2,plain(c[0]),(12,8)); return m
def shack(at): return cottage(at,'78c8e0',('f0b040','ffd878','985820'))
def umbrella(at): m=Model(at); cyl(m,0,0,2.3,0,.05,plain('fff0d8'),(4,8),5,cap=False); u=lambda P,N,A,B:np.where((((A*8)%1)<.5)[...,None],rgb('f04858'),rgb('fff8f0')); sh=m.surf(lathe([(1.25,1.85),(.75,2.3),(.01,2.5)]),8,2,u,(32,16),sym=False,hard=False); m.surf(lathe([(1.25,1.85),(.75,2.3),(.01,2.5)]),8,2,None,(32,16),sym=False,share=sh,flip=True); return m
def bollard(at): m=Model(at); m.surf(lathe([(.30,0),(.24,.1),(.24,.6),(.36,.68),(.34,.86),(.01,.92)]),8,5,when(plain('485078','282c50'),lambda P,N,A,B:(P[...,1]>.25)&(P[...,1]<.45),'e8c080'),(16,16)); return m
# world 4: the cellar
def rack(at):
    m=Model(at); w=planks('885040','502838',3); [m.box((x,1.23,0),(.18,2.46,1.0),w,(8,24),skip='d') for x in(-1.45,0,1.45)]; [m.box((x,y,0),(1.27,.12,.96),w,(16,4),skip='rl') for x in(-.725,.725) for y in(.07,1.23,2.36)];      # every barrel lies on a board
    p=lambda P,N,A,B:(lambda r:over(over(np.broadcast_to(rgb('b07040'),P.shape).copy(),((P[...,0]*7)%1)<.14,rgb('683820')),(r>.42),rgb('686890')))(np.hypot(P[...,0]-np.round(P[...,0]/1.45-.5)*1.45-.725,(P[...,1]-.55)%1.1-.55+.0)) ; sh=None
    for x in(-.725,.725):
        for y in(.64,1.80): c=V(x,y,0); sh2=m.surf(moved(lathe([(.42,-.5),(.52,0),(.42,.5)]),rot(90),c),9,2,lambda P,N,A,B:over(np.where((((A*9)%1)<.12)[...,None],rgb('683820'),rgb('b07040')),np.abs(np.abs(B-.5)-.36)<.05,rgb('686890')),(24,16),share=sh,sym=False); sh=sh or sh2; m.surf(moved(lathe([(.42,.5),(.38,.46),(.01,.46)]),rot(90),c),9,2,when(plain('c08850','804828'),lambda P,N,A,B:(np.abs(P[...,0]-x)<.07)&(np.abs(P[...,1]-y+.18)<.07),'382030'),(16,16))
    return m
def lantern(at):      # hangs from an iron stand with a foot
    m=Model(at); ir=plain('6c7098','383c60'); m.surf(lathe([(.42,0),(.42,.16),(.20,.17),(.18,.30),(.01,.32)]),8,4,ir,(8,8)); m.surf(limb([(0,.2,0),(0,1.7,0),(0,2.9,0),(.16,3.32,0),(.55,3.42,0),(.80,3.20,0)],[.075,.065,.06,.055,.05,.04],ref=(0,0,1)),6,7,ir,(8,24)); m.box((.80,3.08,0),(.05,.30,.05),flat('a0a4c8'),(4,4)); X=(.80,0,0)
    m.surf(lathe([(.03,3.02),(.12,2.94),(.36,2.76),(.30,2.70)],c=X),8,3,ir,(16,8)); m.surf(lathe([(.25,1.98),(.30,2.70)],c=X),8,1,lambda P,N,A,B:np.where((((A*4)%1)<.14)[...,None],rgb('4c5078'),mix('ffb840','fff8b8',np.exp(-((B-.45)/.32)**2))),(32,16),sym=False); m.surf(lathe([(.01,1.86),(.33,1.90),(.25,1.99)],c=X),8,2,ir,(8,8)); return m
def lantern_3d(at): m=Model(at); m.box((0,-.2,0),(.05,.8,.05),side('585878'),(4,4)); m.surf(lathe([(.02,-.56),(.30,-.64),(.24,-.72)]),6,2,plain('686890'),(8,8)); m.surf(lathe([(.20,-1.2),(.24,-.72)]),6,1,lambda P,N,A,B:np.where((((A*6)%1)<.16)[...,None],rgb('484868'),rgb('fff090')),(24,12),sym=False); m.surf(lathe([(.01,-1.28),(.26,-1.24),(.20,-1.18)]),6,2,plain('686890'),(8,8)); return m
def pillar(at):       # a stone stand with a bowl of fire on it
    m=Model(at); s=bricks('7c78a8','9890c0','40386c',2,5); m.box((0,.18,0),(1.35,.36,1.2),side('9890c0'),(8,8),skip='d'); m.box((0,1.22,0),(.86,1.74,.8),s,(20,32),skip='td'); m.box((0,2.2,0),(1.2,.26,1.1),side('a8a0d0'),(8,8)); ir=plain('5c5c80','303050'); m.surf(lathe([(.20,2.33),(.26,2.44),(.62,2.72),(.68,2.86),(.56,2.86),(.40,2.78),(.01,2.76)]),10,6,lambda P,N,A,B:over(ir(P,N,A,B),B>.86,rgb('ff9030')),(24,16)); sh=None
    for x,z,h,r in((0,0,.92,.34),(-.24,.10,.62,.22),(.25,.08,.68,.23)): sh=m.surf(limb([(x,2.74,z),(x*1.25,2.74+h*.35,z),(x*.8+.05,2.74+h*.72,z),(x*.6-.04,2.74+h,z)],[r*.8,r,r*.55,.01],ref=(0,0,1)),6,4,lambda P,N,A,B:over(over(np.broadcast_to(rgb('ff7820'),P.shape).copy(),B<.66+.10*np.cos(A*4*pi),rgb('ffb830')),B<.36+.08*np.cos(A*4*pi),rgb('fff4a0')),(12,24),share=sh)
    return m
def pillar_3d(at): m=Model(at); s=bricks('7c78a8','9890c0','40386c',2,8); m.box((0,2.5,0),(.9,5,.9),s,(24,64),skip='td'); m.box((0,.25,0),(1.2,.5,1.2),side('9890c0'),(8,8),skip='d'); m.box((0,4.8,0),(1.2,.5,1.2),side('9890c0'),(8,8)); return m
def pipes(at):        # out of the floor and back into it, with a gauge and a red valve
    m=Model(at); g=when(plain('58b088','28685c'),lambda P,N,A,B:(np.abs(B-.20)<.02)|(np.abs(B-.80)<.02),'a8ecc8'); fl=plain('78c8a0','306c60'); co=when(plain('d08048','884028'),lambda P,N,A,B:(np.abs(B-.27)<.025)|(np.abs(B-.73)<.025),'ffc890')
    m.surf(limb([(-1.05,0,0),(-1.05,1.0,0),(-1.05,1.75,0),(-.80,2.25,0),(-.30,2.42,0),(.30,2.42,0),(.80,2.25,0),(1.05,1.75,0),(1.05,1.0,0),(1.05,0,0)],[.24]*10,ref=(0,0,1)),8,14,g,(16,56)); m.surf(limb([(-.48,0,.05),(-.48,.8,.05),(-.40,1.22,.05),(0,1.40,.05),(.40,1.22,.05),(.48,.8,.05),(.48,0,.05)],[.14]*7,ref=(0,0,1)),6,9,co,(8,48)); sh=None
    for x,r in((-1.05,.37),(1.05,.37)): sh=m.surf(lathe([(r,0),(r,.16),(r*.7,.20)],c=(x,0,0)),8,2,fl,(16,8),share=sh)
    for y in(.95,): [m.surf(lathe([(.25,y-.09),(.32,y-.08),(.32,y+.08),(.25,y+.09)],c=(x,0,0)),8,3,fl,(16,8),share=sh) for x in(-1.05,1.05)]
    fa=lambda P,N,A,B:(lambda r,x,y:over(over(over(np.broadcast_to(rgb('fff8e8'),P.shape).copy(),(r>.62)&(r<.82)&((np.arctan2(y,x)*9/pi)%1<.35),rgb('50507c')),(np.abs(y-x*.9)<.13)&(x>-.1)&(r<.66),rgb('e83848')),r>.84,rgb('d8a040')))(np.hypot(P[...,0],P[...,1]-2.42)/.40,P[...,0]/.40,(P[...,1]-2.42)/.40); m.surf(ball((0,2.42,.22),(.40,.40,.10)),10,4,fa,(28,28),sym=False)
    m.surf(moved(lathe([(.10,0),(.12,.10),(.30,.12),(.30,.20),(.05,.22),(.01,.22)]),rot(90,0,0),(1.05,1.5,.18)),9,5,lambda P,N,A,B:np.where(((np.hypot(P[...,0]-1.05,P[...,1]-1.5)>.12)&(np.hypot(P[...,0]-1.05,P[...,1]-1.5)<.20)&(((A*4)%1)>.3))[...,None],rgb('7c1828'),rgb('e84050')),(20,20),sym=False); return m
def pipes_3d(at): m=Model(at); g=when(plain('58b088','28685c'),lambda P,N,A,B:((B*3)%1)<.10,'98e8b8'); m.surf(limb([(-.5,0,0),(-.5,1.6,0),(-.3,2.1,0),(.5,2.2,0),(.9,2.7,0),(.9,5,0)],[.26]*6,ref=(0,0,1)),8,9,g,(20,64)); m.surf(limb([(.35,0,.1),(.35,5,.1)],[.17,.17]),7,1,when(plain('d08048','884028'),lambda P,N,A,B:((B*4)%1)<.08,'ffc080'),(12,48)); return m
def bottles(at):
    m=Model(at); m.box((0,.95,0),(2.0,.12,.6),planks('885040','502838',1),(16,8)); cs=('48a068','a04868','4878b8','c08838')
    for i,c in enumerate(cs): x=-.72+i*.48; m.surf(lathe([(.14,1.0),(.15,1.38),(.05,1.52),(.05,1.72),(.001,1.73)],c=(x,0,0)),6,4,when(plain(c),lambda P,N,A,B:(B>.12)&(B<.4),'fff0d8'),(12,16))
    [m.box((x,.45,0),(.12,.9,.5),side('885040'),(4,8),skip='td') for x in(-.85,.85)]; return m
# world 5: the snowy hill
def pine(at):
    m=Model(at); m.surf(limb([(0,0,0),(0,.9,0)],[.22,.18]),6,1,plain('885038','502830'),(8,8)); g=lambda P,N,A,B:over(coat('208868','48b888','145848',24,4,.8)(P,N,A,B),B>.52+.16*np.abs(((A*7)%1)*2-1),rgb('ffffff')); sh=None
    for y,r,h in((.6,1.25,1.5),(1.55,1.0,1.35),(2.45,.72,1.35)): sh=m.surf(lathe([(r*.35,y+.08),(r,y),(.01,y+h)]),9,2,g,(40,32),share=sh)
    return m
def snowman(at):
    m=Model(at); w=plain('ffffff','b8ccf4'); m.surf(ball((0,.55,0),(.68,.60,.66)),10,6,w,(16,16)); m.surf(ball((0,1.35,0),(.48,.44,.46)),10,6,when(w,lambda P,N,A,B:(np.abs(P[...,0])<.05)&(P[...,2]>.3)&(((P[...,1]-1.2)*5)%1<.4),'282040'),(32,32)); m.surf(ball((0,1.98,0),(.36,.34,.34)),10,6,when(w,lambda P,N,A,B:(P[...,2]>.15)&((np.hypot(np.abs(P[...,0])-.13,P[...,1]-2.05)<.05)|(np.abs(P[...,1]-1.86-1.6*P[...,0]**2)<.022)&(np.abs(P[...,0])<.15)),'201838'),(32,32))
    m.surf(limb([(0,1.96,.30),(0,1.94,.66)],[.07,.008]),5,1,plain('ff8820','c05010'),(8,8)); m.surf(lathe([(.42,2.24),(.42,2.30),(.27,2.32),(.27,2.72),(.01,2.74)]),9,4,when(plain('383860','202040'),lambda P,N,A,B:(P[...,1]>2.33)&(P[...,1]<2.44),'e84050'),(16,20)); m.surf(lathe([(.40,1.62),(.46,1.70),(.36,1.80)]),10,2,lambda P,N,A,B:np.where((((A*8)%1)<.5)[...,None],rgb('e84050'),rgb('48b060')),(32,8),sym=False); m.surf(limb([(.42,1.4,0),(.95,1.75,.05)],[.04,.02]),4,1,plain('784830'),(4,8),twin=True); return m
def cabin(at): return cottage(at,'b87848',snow=True)
def igloo(at): m=Model(at); b=bricks('d8ecff','ffffff','88b0e8',10,5); m.surf(lathe([(1.5,0),(1.42,.6),(1.05,1.15),(.5,1.45),(.01,1.52)]),14,4,b,(64,32),sym=False); m.surf(limb([(0,.05,1.2),(0,.05,2.0)],[(.62,.80),(.62,.80)],ref=(0,1,0)),9,1,bricks('d8ecff','ffffff','88b0e8',8,2),(32,12),sym=False); m.surf(moved(ball((0,0,0),(.50,.66,.02)),t=(0,.05,2.0)),9,2,flat('283860'),(4,4)); return m
def rock(at,c=('90a0c8','c8d8f0','586898')): m=Model(at); m.surf(lambda u,v:ball((0,.35,0),(.85,.62,.7))(u,v)*(1+.0*np.asarray(v))[...,None] if 0 else ball((0,.35,0),(.85,.62,.7))(u,v),7,4,coat(c[0],c[1],c[2],10,4,.7),(24,24),hard=True); return m
def lamppost(at): m=Model(at); cyl(m,0,0,.3,0,.2,plain('404870'),(8,8),6); cyl(m,0,.3,2.7,0,.06,plain('505888'),(4,8),5,cap=False); m.surf(lathe([(.10,2.7),(.26,3.2)]),6,1,flat('ffe890'),(8,8)); m.surf(lathe([(.36,3.18),(.02,3.5)]),6,1,plain('ffffff','a8b8e8'),(8,8)); return m
SCENE=[('sofa','shelf','lamp','table','plant','tv'),('tree','bush','sunflower','fence','cottage','shroom'),('chimney','tank','antenna','acunit','tower','plant'),('light','boat','barrel','shack','umbrella','bollard'),('rack','lantern','pillar','pipes','bottles','barrel'),('pine','snowman','cabin','igloo','rock','lamppost')]
# ------------------------------------------------------------------ more of each place, for New Shaggy Cat only
def legs(m,w,d,h,p,t=.14):
    for x in(-w,w):
        for z in(-d,d): m.box((x,h/2,z),(t,h,t),p,(8,16),skip='td')
def cattree(at):
    m=Model(at); c=side('f0dcc0','c8a888'); m.box((0,.12,0),(2.0,.24,1.5),c,(16,8),skip='d'); [cyl(m,x,.24,h,z,.15,planks('e8c890','b08850',9,line='906838',nail=False),(16,32),7,cap=False) for x,z,h in((-.55,0,3.3),(.6,.1,1.9))]; m.box((.55,1.98,.05),(1.1,.16,1.1),c,(12,8)); m.box((-.55,3.4,0),(1.25,.18,1.2),c,(12,8)); m.surf(ball((-.55,3.55,0),(.52,.16,.5)),8,4,plain('e87890','b04868'),(12,8)); m.box((-.5,1.0,.05),(1.0,.95,1.0),c,(20,20),paints={'f':lambda P,N,A,B:np.where((np.hypot(A-.5,B-.45)<.33)[...,None],rgb('583848'),rgb('e8d0b0'))}); cyl(m,.95,1.35,1.9,.35,.015,flat('806050'),(4,4),3,cap=False); m.surf(ball((.95,1.25,.35),(.13,.13,.13)),6,4,plain('f05060','a02840'),(8,8)); return m
def clock(at):
    m=Model(at); w=planks('a05830','703418',2,True); f=lambda P,N,A,B:over(over(over(np.broadcast_to(rgb('a05830'),P.shape).copy(),np.hypot((A-.5)*1.1,(B-.82)*3.6)<.40,rgb('fff4d8')),((np.abs(A-.5)<.03)&(B>.82)&(B<.90))|((np.abs(B-.82)<.008)&(A>.5)&(A<.74)),rgb('402018')),(np.abs(A-.5)<.24)&(B>.16)&(B<.62),np.where((np.hypot((A-.5)*1.1,(B-.28)*3.6)<.15)[...,None],rgb('ffd040'),np.where((np.abs(A-.5)<.02)[...,None],rgb('e0a830'),rgb('482010'))))
    m.box((0,.2,0),(1.3,.4,.8),w,(16,8),skip='d'); m.box((0,2.0,0),(1.05,3.3,.65),w,(16,40),skip='td',paints={'f':f}); m.box((0,3.75,0),(1.3,.22,.8),w,(16,8)); m.box((0,3.98,0),(.7,.26,.5),w,(12,8)); return m
def aquarium(at):
    m=Model(at); w=planks('d0a070','986840',3); m.box((0,.55,0),(2.1,1.1,1.0),w,(24,16),skip='d'); g=lambda P,N,A,B:over(over(over(np.where((B>.88)[...,None],rgb('e8f8ff'),np.where((B<.14)[...,None],rgb('f0d890'),rgb('58c0f0'))),(np.abs(A-.24-.05*sin(B*16))<.035)&(B<.7),rgb('38a050')),(np.hypot((A-.60)*2,(B-.52)*1.4)<.15)|((np.abs(A-.72)<.05)&(np.abs(B-.52)<(A-.67)*1.6)),rgb('ff8c28')),(np.hypot((A-.82)*2,(B-.3)*1.4)<.10),rgb('ffd838')); m.box((0,1.75,0),(1.9,1.25,.85),g,(40,24),skip='d',paints={'t':side('a8e8ff'),'l':plain('58c0f0'),'r':plain('58c0f0')}); m.box((0,2.42,0),(2.0,.12,.95),side('404868'),(8,8)); return m
def tulips(at):
    m=Model(at); m.box((0,.2,0),(2.2,.4,.8),planks('c08048','885028',2),(24,8),skip='d')
    for i,(x,h,c) in enumerate(((-.8,1.25,('f04860','a82040')),(-.4,1.5,('ffd040','d08818')),(0,1.2,('f878b0','b84078')),(.42,1.55,('f04860','a82040')),(.82,1.3,('ffd040','d08818')))): cyl(m,x,.4,h,0,.035,flat('389040'),(4,8),4,cap=False); m.surf(lathe([(.02,h-.05),(.17,h+.1),(.13,h+.36),(.01,h+.28)],c=(x,0,0)),6,3,plain(*c),(8,8)); m.surf(limb([(x,.4,.05),(x+.12,.75,.12),(x+.2,1.0,.1)],[.02,.07,.01]),4,2,plain('48a850','287038'),(4,8))
    return m
def birdhouse(at):    # a small house: walls up into a gable, and a roof that comes down over them
    m=Model(at); cyl(m,0,0,2.1,0,.09,plain('b88050','785030'),(6,16),6,cap=False); w=side('78c8f0','4888c0'); m.box((0,2.06,.06),(1.22,.10,1.08),planks('d89850','a06830',2),(12,8))
    f=lambda P,N,A,B:(lambda r:over(over(np.broadcast_to(rgb('78c8f0'),P.shape).copy(),r<.27,rgb('fff8e8')),r<.195,rgb('304060')))(np.hypot(P[...,0],P[...,1]-2.60)); m.box((0,2.5,0),(1.0,.80,.8),w,(24,20),skip='td',paints={'f':f})
    for s in(1,-1): m.face([(-s*.5,2.9,s*.4),(s*.5,2.9,s*.4),(0,3.42,s*.4),(0,3.42,s*.4)],f,(16,12))
    r=planks('e85848','a83028',4); a=np.arctan2(.84,.74); L=np.hypot(.84,.74); n=V(sin(a),cos(a),0); sh=None
    for s in(-1,1): c=V(.37,3.54-.42,0)-n*.06; sh=m.box((s*c[0],c[1],0),(L,.12,1.12),r,(16,12),M=rot(0,0,-s*np.degrees(a)),share=sh)
    return m
def log(at):
    m=Model(at); b=lambda P,N,A,B:over(np.broadcast_to(rgb('a86c38'),P.shape).copy(),strokes(B,A,9,5,.65,2,.8),rgb('704420')); m.surf(limb([(-1.1,.42,0),(0,.42,0),(1.1,.42,0)],[.42]*3,ref=(0,0,1)),9,2,b,(24,24)); e=lambda P,N,A,B:np.where(((np.hypot(P[...,1]-.42,P[...,2])*9%1)<.35)[...,None],rgb('c89058'),rgb('f0c890'))
    for x in(-1.1,1.1): m.surf(ball((x,.42,0),(.03,.40,.40)),6,8,e,(12,12))
    m.surf(limb([(-.4,.7,.1),(-.4,1.0,.1)],[.10,.07]),6,1,plain('fff0d8','d0b0b0'),(6,6)); m.surf(ball((-.4,1.05,.1),(.26,.18,.26)),8,4,when(plain('f0a040','b06020'),lambda P,N,A,B:noise(P,6,3)>.7,'fff8f0'),(12,12)); return m
def washing(at):
    m=Model(at); [cyl(m,x,0,2.5,0,.06,plain('c8ccd8','8088a0'),(4,8),5,cap=False) for x in(-1.6,1.6)]; m.box((0,2.4,0),(3.2,.04,.04),flat('f0f0f8'),(4,4))
    for x,w,h,c in((-1.0,.8,1.0,('f86878','fff8f0')),(-.05,.7,.75,('58b0f0','fff8f0')),(.95,.85,1.1,('ffd050','fff8f0'))): m.box((x,2.4-h/2,0),(w,h,.05),(lambda c:lambda P,N,A,B:np.where(((B*4%1)<.45)[...,None],rgb(c[0]),rgb(c[1])))(c),(16,16))
    return m
def dish(at):
    m=Model(at); cyl(m,0,0,.2,0,.5,side('8088a8'),(8,8)); cyl(m,0,.2,1.3,0,.09,plain('a8b0d0'),(4,8),6,cap=False); M=rot(-38,24,0); sh=m.surf(moved(lathe([(.02,0),(.5,.10),(.95,.38)]),M=M@rot(90,0,0),t=(0,1.6,0)),12,3,plain('f0f4ff','a0a8c8'),(24,16)); m.surf(moved(lathe([(.02,0),(.5,.10),(.95,.38)]),M=M@rot(90,0,0),t=(0,1.6,0)),12,3,None,(24,16),share=sh,flip=True); q=M@V(0,0,.75); m.surf(limb([(0,1.6,0),tuple(q+V(0,1.6,0))],[.04,.04]),4,1,plain('8088a8'),(4,4)); m.surf(ball(q+V(0,1.6,0),(.11,.11,.11)),6,4,plain('f05060','a02840'),(6,6)); return m
def skylight(at):
    m=Model(at); m.box((0,.3,0),(2.2,.6,1.4),side('9088a8','605878'),(12,8),skip='d'); g=lambda P,N,A,B:np.where(((np.abs(A*3%1-.5)>.42)|(np.abs(B-.5)>.42))[...,None],rgb('c8c0dc'),np.where((((A*2+B)%1)<.25)[...,None],rgb('fffbd0'),rgb('ffe070')))
    for s in(-1,1): m.box((0,.92,s*.36),(2.0,.08,.98),g,(32,16),M=rot(s*40,0,0))
    [m.box((x,.85,0),(.06,.62,.9),flat('9088a8'),(4,4),top=.1) for x in(-.98,.98)]; return m
def anchor(at):
    m=Model(at); c=plain('6878a0','384468'); m.surf(limb([(0,.3,0),(0,2.2,0)],[.11,.10]),6,1,c,(8,16)); m.surf(limb([(-.95,1.0,0),(-.62,.42,0),(0,.16,0),(.62,.42,0),(.95,1.0,0)],[.04,.13,.15,.13,.04],ref=(0,0,1)),7,6,c,(24,12)); m.surf(limb([(-.55,1.8,0),(.55,1.8,0)],[.08,.08],ref=(0,0,1)),6,1,c,(8,8)); m.surf(limb([(0,2.2,0),(.2,2.4,0),(0,2.6,0),(-.2,2.4,0),(0,2.2,0)],[.05]*5,ref=(0,0,1)),5,8,c,(8,8)); return m
def nets(at):
    m=Model(at); w=planks('d0a060','906030',3); m.box((-.35,.45,0),(1.5,.9,1.1),w,(24,16),skip='d'); m.box((.75,.35,.1),(.8,.7,.9),w,(16,12),skip='d'); m.box((-.45,1.25,0),(1.1,.7,.9),w,(16,12)); [m.surf(ball((x,y,z),(.30,.13,.12)),6,4,plain(*c),(8,8)) for x,y,z,c in((.7,.76,.25,('88b8e0','4878a8')),(.8,.82,-.1,('f09060','b05030')),(-.45,1.66,.1,('88b8e0','4878a8')))]; return m
def palm(at):
    m=Model(at); m.surf(limb([(0,0,0),(.18,1.2,0),(.10,2.4,0),(-.10,3.4,0)],[.22,.17,.15,.14]),7,6,lambda P,N,A,B:np.where(((B*11%1)<.22)[...,None],rgb('805028'),rgb('c89058')),(12,40)); g=coat('40b058','88e070','207840',8,5,.7); sh=None
    for i in range(7): a=i/7*2*pi+.2; h=.35+.12*(i%2); sh=m.surf(limb([(-.1,3.4,0),(-.1+sin(a)*.8,3.4+h,cos(a)*.8),(-.1+sin(a)*1.55,3.0+h*.4,cos(a)*1.55)],[(.05,.08),(.05,.30),(.01,.03)],ref=(cos(a),0,-sin(a))),4,4,g,(12,24),share=sh)
    [m.surf(ball((-.1+x,3.25,z),(.15,.16,.15)),6,4,plain('a06838','603818'),(6,6)) for x,z in((.16,.14),(-.17,.1))]; return m
def chest(at):
    m=Model(at); w=planks('a86030','703818',3); b=lambda P,N,A,B:over(w(P,N,A,B),(np.abs(A-.5)>.42)|(np.abs(A-.5)<.07),rgb('f0b838')); m.box((0,.45,0),(1.8,.9,1.1),w,(32,16),skip='d',paints={'f':b}); m.surf(limb([(-.9,.9,0),(.9,.9,0)],[(.50,.55),(.50,.55)],ref=(0,0,1)),10,1,b,(24,24)); [m.surf(ball((x,.9,0),(.03,.49,.54)),6,8,plain('a86030','703818'),(8,8)) for x in(-.9,.9)]; m.box((0,.86,.58),(.26,.32,.08),side('ffd858'),(8,8)); return m
def jar(at):
    m=Model(at); f=lambda P,N,A,B:over(np.where((((A*10+(B*8//1)*.5)%1)<.5)[...,None],rgb('c87048'),rgb('d88858')),(np.abs(B-.62)<.05)|(np.abs(B-.35)<.03),rgb('58b0a0'))
    for x,z,k in((-.5,0,1.),(.55,.1,.72)): m.surf(lathe([(.30*k,0),(.58*k,.55*k),(.50*k,1.1*k),(.26*k,1.45*k),(.34*k,1.65*k),(.24*k,1.62*k)],c=(x,0,z)),10,5,f,(32,24),sym=False)
    return m
def cheeses(at):
    m=Model(at); w=planks('906040','583420',2,True); [m.box((x,1.5,z),(.14,3.0,.14),w,(8,24),skip='d') for x in(-1.1,1.1) for z in(-.4,.4)]
    for y in(.5,1.5,2.5): m.box((0,y,0),(2.4,.12,1.0),planks('b07848','784828',2),(16,8))
    for i,(x,y) in enumerate(((-.55,.56),(.5,.56),(-.1,1.56),(-.6,2.56),(.5,2.56))): m.surf(lathe([(.42,0),(.45,.1),(.45,.32),(.40,.42),(.01,.42)],c=(x,y,0)),9,4,when(plain('ffd040','d89020') if i%2 else plain('e85048','a02828'),lambda P,N,A,B:B>.8,'ffe890'),(16,12))
    return m
def sled(at):
    m=Model(at); r=plain('e84858','a02038'); [m.surf(limb([(-1.2,.12,z),(.9,.12,z),(1.35,.35,z),(1.3,.72,z)],[.06]*4,ref=(0,0,1)),5,5,r,(16,6)) for z in(-.42,.42)]; [m.box((x,.32,z),(.1,.4,.1),r,(4,4),skip='td') for x in(-.8,.6) for z in(-.42,.42)]; m.box((-.1,.56,0),(2.2,.12,1.1),planks('e0a858','a06c30',3),(24,8),paints={'t':planks('f0c070','b07838',4)}); m.surf(ball((-.55,.9,0),(.42,.38,.4)),8,5,plain('b88050','785030'),(16,12)); return m
def gifts(at):
    m=Model(at)
    for (x,z,w,h),a,b in(((-.45,0,1.1,1.0),'48a8f0','fff8f0'),((.62,.1,.85,.75),'f04858','ffd848'),((-.35,0,.7,.6),'58c068','f04858')):
        y=1.0 if a=='58c068' else 0; m.box((x,y+h/2,z),(w,h,w),(lambda a,b:lambda P,N,A,B:np.where((np.abs(A-.5)<.10)[...,None],rgb(b),rgb(a)))(a,b),(16,16),skip='d'); [m.surf(ball((x+s*.13,y+h+.09,z),(.14,.09,.09)),6,4,plain(b),(6,6)) for s in(-1,1)]
    return m
def crystals(at):
    m=Model(at); c=lambda P,N,A,B:np.where((((A*5)%1)<.5)[...,None],rgb('c0f0ff'),rgb('78c8f8'))+(B[...,None]*50 if np.ndim(B) else 0)
    for x,z,r,h,t in((0,0,.42,2.1,0),(-.62,.1,.30,1.3,14),(.60,.05,.32,1.5,-13),(.15,.42,.22,.8,-4)): m.surf(moved(lathe([(r*.8,0),(r,h*.68),(.01,h)]),M=rot(0,0,t),t=(x,0,z)),5,2,lambda P,N,A,B:np.clip(c(P,N,A,B),0,255) if c(P,N,A,B).max()>1.5 else c(P,N,A,B),(16,16),sym=False,hard=True)
    return m
MORE=[('cattree','clock','aquarium'),('tulips','birdhouse','log'),('washing','dish','skylight'),('anchor','nets','palm'),('chest','jar','cheeses'),('sled','gifts','crystals')]
def get(n):
    if n in('treelow','bushlow'): return globals()[n],'scene1',256,128
    if n in ITEMS: return globals()[n],'items',128,256
    t=[i for i,s in enumerate(MORE) if n in s]
    if t: return globals()[n],f'more{t[0]}',128,128
    t=[i for i,s in enumerate(SCENE) if n in s][0]; return globals()[n],f'scene{t}',256,128
