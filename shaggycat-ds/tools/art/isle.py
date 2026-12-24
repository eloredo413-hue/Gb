"""The world map: an island in the sea, seen from above at a slant: python isle.py out_dir land|parts...    512 x 256 dots times K. Its plan (coast, countries, road) is the one of the Game Boy Advance version."""
from things import *
import things as TH
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,zoom
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../shaggycat-advance/tools'))
import island as IL
K=int(os.environ.get('SC','2')); PIT=42; SP=math.sin(math.radians(PIT)); CP=math.cos(math.radians(PIT)); LOW=-.62
def at(x,y): return ((x-256)/16,(y-128)/16/SP)                                                       # a dot of the plan -> x, z
def light(): sky('9cc4ff','f4f6ff','c8b8a0',.80); sun((.55,-1,-.62),'fff2dc',3.3,5)
def C3(h): return np.array(rgb(h))
def mv(o,p): o.matrix_world=Matrix.Translation(B(p)); return o
def soft(m,s): return np.clip(gf(m.astype(float),s),0,1)
def noise(h,w,s,seed,o=4):
    r=np.random.default_rng(seed); O=np.zeros((h,w)); a=1; t=0
    for _ in range(o): n=zoom(r.random((int(h/s)+3,int(w/s)+3)),s+.0,order=3)[:h,:w]; O+=n*a; t+=a; a*=.55; s=max(1.6,s/2.1)
    O/=t; return np.clip((O-O.mean())/O.std()*.25+.5,0,1)
def paint(U=4):
    """what the ground looks like from straight above, U dots of paint for one of the plan; and how high it is"""
    _,T,L,d,rd,_,Z=IL.land(); h,w=256*U,512*U; up=lambda m,s=2.2:gf(np.kron(m.astype(np.float32),np.ones((U,U),np.float32)),s*U/2); z1,z2,z3,z4=[up(Z==k,3.0) for k in(1,2,3,4)]; n1,n2,n3=noise(h,w,60,1),noise(h,w,22,2),noise(h,w,9,3); D=zoom(d,U,order=1)[:h,:w]
    mix=lambda a,b,t:a+(b-a)*t[...,None]; st=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
    g=mix(C3('4cc436'),C3('2f9c34'),st(n1,.35,.8)); g=mix(g,C3('86de48'),st(n2,.55,.9)*.6); g=g*(.90+.2*n3[...,None])
    s=mix(C3('f6f9ff'),C3('c4d8f8'),st(n1,.45,.85)); s=s*(.95+.08*n3[...,None])
    a=mix(C3('ffd884'),C3('f0b85c'),st(n1,.45,.85)); y,x=np.mgrid[0:h,0:w]/U; a=a*(.95+.05*np.sin((y+3*n1*8)*1.5+x*.35)[...,None]+.08*(n3[...,None]-.5))
    # paving: rows of stones, every other row shifted
    ry=np.floor(y/4.2); rx=(x/6.4+(ry%2)*.5); fy=(y/4.2)%1; fx=rx%1; r=np.random.default_rng(4).random((80,120)); tone=r[ry.astype(int)%80,np.floor(rx).astype(int)%120]; gap=np.maximum(np.maximum(st(fy,.88,1.),st(fy,.12,0.)),np.maximum(st(fx,.92,1.),st(fx,.08,0.))); t=mix(C3('e8b488'),C3('f8d4ac'),tone)*(.93+.12*n3[...,None]); t=mix(t,C3('b07c58'),gap*.75)
    k=mix(C3('6c6488'),C3('4c4668'),st(n1,.35,.8)); k=mix(k,C3('5c7c60'),st(n2,.60,.85)*.55); k=k*(.86+.28*n3[...,None])
    wob=(n2-.5)*.7; C=g; [C:=mix(C,c,st(m+wob*.5,.42,.58)) for m,c in((z2,t),(z3,a),(z1,s),(z4,k))]
    e=up(L,2.0); sd=zoom(edt(L)-edt(~L),U,order=1)[:h,:w]; sd=gf(sd,U*.9); C=mix(C,C3('ffe6a8'),st(sd,4.2,2.6)*(1-st(z1,.4,.6))*(1-st(z4,.4,.6))*.85)                 # a little beach on top of the edge
    p=mix(C3('ffe2a4'),C3('f0c480'),st(n2,.4,.8))*(.95+.1*n3[...,None]); pk=mix(C3('b4a8d0'),C3('9488b8'),st(n2,.4,.8)); p=mix(p,pk,st(z4,.4,.6)); q=st(D+(n3-.5)*1.4,5.2,4.3); rim=st(D+(n3-.5)*1.4,7.0,5.4); C=mix(C,mix(C3('a87840'),C3('5c5080'),st(z4,.4,.6)),rim*.55*(1-st(z1,.4,.6)*.4)); C=mix(C,p,q)
    H=.0+.05*(n1-.5)*(1-q)-.05*q; return C,H,sd,rd,L,d,Z,T,D
def terrain():
    C,H,sd,rd,L,d,Z,T,D=paint(); h,w=H.shape; k=2; ys,xs=np.arange(0,h,k),np.arange(0,w,k); S=sd[::k,::k]; h2,w2=S.shape; X=(xs/4-256)/16; Zz=(ys/4-128)/16/SP; hh=H[::k,::k]; n=noise(h2,w2,7,9)-.5
    e=np.clip((S+1.2)/2.0,0,1); e=e*e*(3-2*e); Y=LOW+(hh-LOW)*e; V=np.stack([np.broadcast_to(X,(h2,w2)),Y,np.broadcast_to(Zz[:,None],(h2,w2))],-1); q=S+n*2.2; ring=q>-8.2; i=np.arange(h2*w2).reshape(h2,w2); f=ring[:-1,:-1]&ring[1:,1:]&ring[1:,:-1]&ring[:-1,1:]; F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1)[f]
    c=C[::k,::k].copy(); t=lambda v,a,b:np.clip((v-a)/(b-a),0,1)[...,None]; dk=(Z==4); dk=gf(np.kron(dk.astype(np.float32),np.ones((2,2),np.float32)),6)[:h2,:w2]; near=np.broadcast_to((xs/4>366)&True,(h2,w2))&(ys[:,None]/4<216)
    band=.5+.5*np.sin((Y*22+n*2.5)); earth=C3('c07c48')*(1-band[...,None])+C3('9c5c34')*band[...,None]; rock=C3('7c74a4')*(1-band[...,None])+C3('585080')*band[...,None]; earth=np.where(near[...,None],rock,earth)
    side=np.clip((e-.03)/.1,0,1)*np.clip((.93-e)/.10,0,1); c=c*(1-side[...,None])+earth*side[...,None]
    sea=C3('58d4ec')*np.ones(3); w_=t(q,-6.6,-7.6); fo=np.maximum(w_[...,0],t(q,-2.6,-1.4)[...,0]*(1-0)); col=sea+(C3('a8f0f8')-sea)*t(q,-6.,-2.)*.5; col=col+(1-col)*fo[...,None]; m=t(e,.05,.02); c=c*(1-m)+col*m
    o=obj('wide',V.reshape(-1,3),F,mat('land',vertex=True,rough=.9,spec=.15,bump=(14,.12)),col=c.reshape(-1,3)); return rd,L,d,Z,T
def peak(p,r,h,c='7c78c0',seed=0,face=0,snow='f8fbff'):
    R=np.random.default_rng(seed); n,m=72,36; a=np.linspace(0,2*np.pi,n,False); ph=R.uniform(0,6.28,6); rid=1+.13*np.sin(a*5+ph[0])+.09*np.sin(a*9+ph[1])+.05*np.sin(a*15+ph[2]); V=[];C=[]
    for j in range(m+1):
        t=j/m; rr=r*(1-t)**.86*(1+(rid-1)*(1-t*.6)); y=h*t; line=.56+.07*np.sin(a*7+ph[3])+.05*np.sin(a*13+ph[4]); s=np.clip((t-line)*22,0,1)[:,None]; V+=[(x,y,z) for x,z in zip(rr*np.sin(a),rr*np.cos(a))]; k=C3(c)*(.82+.25*t); C.append(k*(1-s)+C3(snow)*s)
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]; o=obj('peak',V,F,mat('pk',vertex=True,rough=.85,bump=(6,.25)),col=np.concatenate(C)); place(o,p)
    if face:
        f=lambda y:r*(1-y/h)**.86*1.03
        for s in(-1,1): y=h*.40; ball((p[0]+s*r*.20,p[1]+y,p[2]+f(y)*.99),(r*.055,r*.10,.08),shiny('201838'),16)
        tube([(p[0]+u*r*.12,p[1]+h*.31-(1-u*u)*r*.05,p[2]+f(h*.31)*(1.16-.05*abs(u))) for u in(-1,-.5,0,.5,1)],r*.026,shiny('201838'))
def cone(r,h,m,p,n=32): return lathe([(r,0),(r*1.02,.04),(r*.5,h*.52),(.02,h)],m,p,n)
def house(p,w,h,wall,roof,yaw=0,seed=0):
    """a tall narrow house of the town with a pointed roof"""
    x,y,z=p; m=mat('hw'+wall,wall,.85,noise=(tuple(v*.86 for v in rgb(wall)),2.2,.4)); r=M(roof,.55,noise=(tuple(v*.7 for v in rgb(roof)),3.,.5)); box((x,y+h/2,z),(w,h,w*.8),m,.05); 
    for i in range(13): t=i/13; ww=w*(1.30-t*1.18); box((x,y+h+t*w*1.22+w*.05,z),(ww,w*.115,ww*.86),r,.03)
    ball((x,y+h+w*1.32,z),.10,metal('ffd060'),16); lathe([(w*.17,0),(w*.17,.05)],pane() if 0 else glow('ffd860',1.),(x,y+h+w*.30,z+w*.50),24,pitch=80); q=.42 if w<1.6 else .5; box((x,y+.45,z+w*.40),(q,.9,.10),wood('9c5426','643414'),.05)
    for j in range(max(1,int((h-1.0)/.85))): [box((x+s*w*.27,y+1.42+j*.85,z+w*.40),(w*.24,.46,.08),glow('ffdc70',.9),.03) for s in(-1,1)]; [box((x+s*w*.27,y+1.18+j*.85,z+w*.42),(w*.30,.07,.12),M('ffffff',.6),.02) for s in(-1,1)]
def clocktower(p,s=1.):
    x,y,z=p; w=mat('ct','ff8cb4',.8,noise=('e86c98',2.2,.4)); e=mat('cte','8454c8',.6,noise=('6438a0',3.,.4)); box((x,y+1.9,z),(1.5,3.8,1.3),w,.06); [box((x+a*.72,y+1.9,z+.62),(.16,3.8,.16),M('ffd0e0',.7),.04) for a in(-1,1)]; box((x,y+3.85,z),(1.75,.18,1.55),M('ffd0e0',.7),.05); box((x,y+4.5,z),(1.62,1.2,1.35),e,.16)
    [mv(slab([(-.36,0),(.36,0),(a*.30,.85)],.5,e,0,.05),(x+a*.46,y+4.95,z+.1)) for a in(-1,1)]; [ball((x+a*.38,y+4.5,z+.68),(.15,.18,.05),glow('ffe060',1.4),20) for a in(-1,1)]
    lathe([(.52,0),(.56,.06),(.50,.10)],metal('ffcc50'),(x,y+3.0,z+.62),36,pitch=90); lathe([(.46,.0),(.46,.05)],M('fffaf0',.4),(x,y+3.0,z+.72),36,pitch=90); [box((x+dx*.13,y+3.0+dy*.13,z+.80),a,shiny('302048'),.01,roll=r) for dx,dy,a,r in((0,1,(.06,.36,.04),0),(1,0,(.28,.06,.04),0))]
    slab([(-.32,0),(.32,0),(.32,.7),(.2,.95),(0,1.05),(-.2,.95),(-.32,.7)],.12,wood('9c5426','643414'),0,.04).matrix_world=Matrix.Translation(B((x,y,z+.68))); box((x,y+1.75,z+.66),(.4,.5,.06),glow('ffdc70',.9),.03)
def dead(p,s=1.,yaw=0,seed=0):
    r=R_(seed); m=wood('6c5478','443054',2.); x,y,z=p; tube([(x,y,z),(x+.05*s,y+.8*s,z),(x-.06*s,y+1.5*s,z)],[.20*s,.14*s,.09*s],m,12)
    for k,(a,b,l) in enumerate(((-1,.9,.9),(1,1.1,.8),(-.6,1.4,.8),(.7,1.45,.9))): tube([(x,y+b*s,z),(x+a*.35*l*s,y+(b+.22)*s,z),(x+a*.62*l*s,y+(b+.75)*s,z+.1*s)],[.085*s,.06*s,.02*s],m,10); tube([(x+a*.35*l*s,y+(b+.22)*s,z),(x+a*.72*l*s,y+(b+.30)*s,z)],[.05*s,.015*s],m,8)
def shard(p,s,c): [lathe([(.16*k,0),(.20*k,.55*k),(.02,1.0*k)],mat('cr'+c,c,.12,.6,emit=c,power=.35,coat=.6),(p[0]+dx*s,p[1],p[2]+dz*s),6,s*h,roll=q,smooth=False) for dx,dz,k,h,q in((0,0,1.5,1.,4),(-.28,.1,1.1,.9,-16),(.30,.12,1.0,.85,20))]
def castle(p,s=1.,flags=1,k=8):
    x,y,z=p; st=mat('cas','8078ac',.85,noise=('5c5488',2.4,.6,3),bump=(5,.3)); dk=mat('casd','645c90',.85,noise=('484070',2.4,.6,3)); rf=M('b8406c',.55,noise=('842850',3.,.5)); rp=M('5c3c98',.55,noise=('402870',3.,.5)); X=lambda a,b,c:(x+a*s,y+b*s,z+c*s)
    def tow(a,c,r,h,m,rh): lathe([(r*1.12,0),(r,.3),(r,h),(r*1.18,h+.12),(r*1.18,h+.42)],st,X(a,0,c),28,s); [box(X(a+r*1.12*math.sin(q),h+.52,c+r*1.12*math.cos(q)),(.2*s,.26*s,.2*s),st,.03,yaw=math.degrees(q)) for q in np.linspace(0,2*np.pi,k+1)[:-1]]; lathe([(r*1.02,0),(r*.5,rh*.5),(.02,rh)],m,X(a,h+.36,c),28,s); box(X(a,h*.62,c+r*.98),(.26*s,.5*s,.12*s),glow('ffc848',1.6),.03); tube([X(a,h+rh+.2,c),X(a,h+rh+.9,c)],.03*s,metal('d0a040')); flags and slab([(0,0),(.55*s,.14*s),(0,.32*s)],.03,M('e83848',.6),0,.005).__setattr__('matrix_world',Matrix.Translation(B(X(a,h+rh+.52,c))))
    box(X(0,1.5,-.6),(5.0*s,3.0*s,2.4*s),st,.06); box(X(0,2.5,-1.6),(3.2*s,5.0*s,1.6*s),dk,.06); [box(X(-2.2+i*.63,3.18,.5),(.36*s,.36*s,.3*s),st,.04) for i in range(8)]; [box(X(-1.35+i*.54,5.16,-.9),(.32*s,.34*s,.3*s),dk,.04) for i in range(6)]
    tow(-2.7,.1,.78,3.3,rf,1.9); tow(2.7,.1,.78,3.3,rf,1.9); tow(-1.05,-1.9,.70,5.9,rp,2.1); tow(1.05,-1.9,.70,5.9,rp,2.1); [box(X(a,4.0,-.76),(.34*s,.6*s,.1*s),glow('ffc848',1.6),.03) for a in(-.9,0,.9)]
    slab([(a*s,b*s) for a,b in((-1.0,0),(1.0,0),(1.0,1.0),(.75,1.55),(0,1.85),(-.75,1.55),(-1.0,1.0))],.3*s,M('180c28',.9),0,.02).matrix_world=Matrix.Translation(B(X(0,0,.52)))         # the gate is a mouth, the windows above it are eyes
    [mv(slab([(-.14*s,0),(.14*s,0),(0,-.38*s)][::-1],.12*s,M('fff8e8',.5),0,.01),X(a,1.62-abs(a)*.28,.70)) for a in(-.55,0,.55)]; [ball(X(a*.95,2.35,.62),(.34*s,.24*s,.08*s),glow('ffcc30',1.8),24,roll=a*14) for a in(-1,1)]; [ball(X(a*.88,2.33,.70),(.09*s,.2*s,.05*s),M('300818',.3),16) for a in(-1,1)]; [box(X(a*.98,2.68,.66),(.9*s,.16*s,.14*s),dk,.03,roll=a*16) for a in(-1,1)]
BR=[None]
def span(): P=[(x,y) for x,y in RD if 348<x<388 and 60<y<100]; return P
def bridge():
    """its boards lie on the ground picture; posts and ropes are a model"""
    w=wood('e8a860','a86c34',2.); P=span()
    for i in range(0,len(P)-1,3): X,Z=at(*P[i]); box((X,.03,Z),(.165,.12,1.02/SP*.9),w,.03)
def ropes(P):
    """posts every nine steps, and what is between them, about the middle of the bridge"""
    m=P[len(P)//2]; o=at(*m); Q=P[::9]+([P[-1]] if (len(P)-1)%9>3 else []); return m,[[(at(x,y)[0]-o[0],at(x,y)[1]+s*.60-o[1]) for x,y in Q] for s in(-1,1)]
@thing
def rail():
    for Q in ropes(span())[1]: [tube([(a[0],.44,a[1]),((a[0]+b[0])/2,.37,(a[1]+b[1])/2),(b[0],.44,b[1])],.045,mat('rope','ecc890',.9),10) for a,b in zip(Q,Q[1:])]; [lathe([(.075,0),(.075,.54),(.05,.60),(.01,.61)],wood('a86c34','70421c'),(x,0,z),12) for x,z in Q]
@thing
def whale():
    b=mat('wh','4c90f0',.3,.5,noise=('3470d8',1.5,.4),coat=.5); w=mat('whb','f0f6ff',.4,.4); blob([(-.2,.35,0,(1.35,.72,.75)),(.75,.35,0,(.8,.45,.45)),(1.25,.60,0,(.35,.35,.25))],b,.06); blob([(-.55,.10,.10,(1.05,.42,.70))],w,.06); [ball((1.62+s*.02,1.12+.03*s,s*.30+.05),(.16,.42,.26),b,24,roll=22,pitch=s*30) for s in(-1,1)]; tube([(1.25,.6,0),(1.5,.9,0),(1.6,1.1,0)],[.24,.16,.10],b,16); ball((-1.02,.46,.61),(.13,.15,.07),shiny('181830'),16); ball((-1.0,.50,.66),.03,glow('ffffff',1.),8); pass
# every thing on the map is a model of its own (mapbake.py makes a light one with the same look for the DS): name -> the fine one, standing at the middle
TOWN=[('fff0d0','8450c8',1.35,1.25),('fff0d0','4078e0',1.45,1.5),('fff0d0','e84848',1.45,2.5),('fff0d0','28a8a0',1.5,1.8),('fff0d0','f89030',1.6,1.25)]
PEAK=[(1.35,2.3,'6c98e0',1,1),(2.0,3.7,'7468b8',2,1),(1.40,2.4,'5c84d8',3,1)]
def one_(n,f): f.__name__=n; return thing(f)
FINE=dict(castle=one_('castle_',lambda:castle((0,0,0),1.,0)),flag=one_('flag',lambda:slab([(0,0),(.55,.14),(0,.32)],.04,M('e83848',.6),0,.005)),clock=one_('clocktower_',lambda:clocktower((0,0,0))),dead=one_('dead_',lambda:dead((0,0,0))),rail=rail,whale=whale,snowman=TH.ALL['snowman'])
for i,(w,r,a,h) in enumerate(TOWN): FINE[f'house{i}']=one_(f'house{i}',lambda w=w,r=r,a=a,h=h:house((0,0,0),a,h,w,r))
for i,(r,h,c,s,f) in enumerate(PEAK): FINE[f'peak{i}']=one_(f'peak{i}',lambda r=r,h=h,c=c,s=s,f=f:peak((0,-.05,0),r,h,c,s,f))
for n,c in(('shardp','ff70b8'),('shardt','40d8d0'),('shardv','b070ff')): FINE[n]=one_(n,lambda c=c:shard((0,0,0),1.,c))
F_=lambda n,m,**k:FINE.__setitem__(n,lambda p=(0,0,0),yaw=0,s=1.:TH.ALL[m](p,yaw,s,**k))
for n in('cottage','umbrella','fence','sunflower','shroom','tulips','igloo','crate','shack','pine'): F_(n,n)
F_('light','light',rail=0); F_('treeg','tree'); F_('treeo','tree',fruit='ff9030',c='f09040',d='c05820'); F_('treep','tree',fruit='ffe0f0',c='ff94c0',d='e05890'); F_('bushp','bush'); F_('bushy','bush',fl='ffe060')
F_('boat0','boat',st='38b0a8',hull='d88850',low='8c4c28'); F_('boat1','boat',st='f04848',hull='d88850',low='8c4c28')
#         how far it reaches from its middle, in dots of the plan at size 1: to the side, to the front and back (on the ground), and up
def places():
    """-> [(name, x, y, size, yaw)], and the small things that stay in the picture of the ground"""
    P=[]; A=lambda n,x,y,s,yaw=0:P.append((n,float(x),float(y),float(s),float(yaw)))
    A('cottage',64,182,.52); A('fence',26.4,190,.45); A('fence',40.8,190,.45)
    A('house0',113,71,1); A('house1',134,54,1); A('house2',167,63,1); A('clock',197,75,1); A('house3',228,59,1); A('house4',243,84,1)
    A('light',163,199,.50); A('crate',236,172,.72); A('crate',249,172,.72); A('crate',276,206,.72); A('crate',290,206,.72); P.append(('crate+',242.5,172.,.66,0.)); A('umbrella',220,160,.52); A('shack',264,161,.40)
    A('peak0',282,50,1); A('peak1',304,58,1); A('peak2',333,65,1); A('igloo',334,136,.50); A('snowman',293,116,.62); A('castle',457,148,.74)
    for x,y,s in((392,70,.95),(473,202,.80),(389,168,.85),(428,66,.7)): A('dead',x,y,s)
    for x,y,c,s in((418,66,'p',.8),(405,199,'t',.8),(385,116,'t',.7),(487,78,'p',.75),(408,48,'p',.65),(424,44,'t',.7),(442,40,'p',.6),(456,44,'t',.75),(473,56,'t',.65),(436,204,'v',.7),(489,108,'v',.5)): A('shard'+c,x,y,s)
    for x,y,s in((28,92,.55),(86,68,.62),(24,34,.62)): A('sunflower',x,y,s)
    for x,y,s in((76,118,.60),(103,126,.60),(372,226,.62),(22,170,.45)): A('shroom',x,y,s)
    A('tulips',292,238,.52)
    # what grows by chance, never on the road or in front of it
    r=random.Random(8); N=[(64,182,30),(134,54,18),(167,63,17),(197,75,17),(228,59,18),(243,84,19),(113,71,20),(163,199,12),(242,172,18),(283,206,16),(282,50,27),(304,58,38),(333,65,29),(292,238,24),(372,226,14),(22,170,12),(334,141,27),(293,116,13),(457,148,44),(220,160,12),(264,161,18),(76,124,20),(103,132,20),(28,92,10),(86,68,10),(35,189,18)]
    lz=edt(L_); KIND=[('treeg',.34,16,30),('treeo',.30,14,27),('treep',.32,15,28),('bushp',.42,9,11),('pine',.36,11,30),('bushy',.38,8,10)]
    for _ in range(9000):
        x,y=r.uniform(6,506),r.uniform(16,250); X,Y=int(x),int(y); z=Z_[Y,X]
        if not L_[Y,X] or lz[Y,X]<6: continue
        k=4 if z==1 else r.choice([0,0,0,1,2,3,5]) if z==0 else 2 if z==2 else None
        if k is None or z==2 and r.random()<.5: continue
        m,s,g,hh=KIND[k]; y0=max(0,Y-hh); w=g//2+1
        if d_[y0:Y+4,max(0,X-w):X+w].min()<8.5: continue
        if y<44 and x<44 or any(((x-a)/1.)**2+((y-b)*1.25)**2<(q_*.72+g*.62)**2 for a,b,q_ in N): continue
        N.append((x,y,g)); A(m,x,y,s*r.uniform(.92,1.10),r.uniform(-25,25))
    P=[q for q in P if q[0]!='pine' or abs(q[1]-334)>16 or not 136<q[2]<172]                         # nothing in front of the igloo's door
    S=[]; fl=['ff70a8','ffd840','ffffff','a878f0','ff8c40']; c=0
    for _ in range(9000):                                                                 # small flowers, tufts, pebbles
        x,y=r.uniform(6,506),r.uniform(16,250); X,Y=int(x),int(y); z=Z_[Y,X]
        if not L_[Y,X] or lz[Y,X]<4 or d_[Y,X]<8 or any((x-a)**2+((y-b)*1.3)**2<(q_*.5)**2 for a,b,q_ in N): continue
        c+=1; S.append((x,y,z,r.random(),r.choice(fl),r.random(),r.random()))
        if c>520: break
    return P,S
def small(S):
    for x,y,z,q,c,u,v in S:
        a,b=at(x,y)
        if z==0: (flower_((a,.10,b),.075,c,pitch=30) if q<.42 else [leaf_([(a+e*.05,0,b),(a+e*.09,.13,b),(a+e*.17,.24,b)],.05,mat('tuft','6cd840',.8),4) for e in(-1,0,1)])
        elif z==1: q<.25 and ball((a,.0,b),(.12+u*.18,.07,.12),mat('snow','f0f7ff',.8,.2),16)
        elif z in(2,3): q<.22 and ball((a,.02,b),(.09,.06,.08),M(['e8c890','c89860','fff0d8'][int(u*3)],.7),12)
        else: q<.5 and ball((a,.02,b),(.08+u*.12,.06+v*.08,.1),mat('rk','7c7498',.85,noise=('544c74',4,.5)),12)
def stand(P,seen=False):
    """the models in their places: the picture of the ground shows only the shadows they throw"""
    for n,x,y,s,yaw in P:
        a,b=at(x,y)
        for o in FINE[n.rstrip('+')]((a,.72 if n[-1]=='+' else 0,b),yaw,s): o.visible_camera=seen
def nodes(d):
    """the round places of the road: closed, next, done, all fish found"""
    for i,(c,e) in enumerate((('8c88a0','68647c'),('ff3c48','b81c30'),('3c9cff','1c60c8'),('ffc828','d08810'))):
        begin(48); light(); lathe([(.56,0),(.56,.08),(.50,.13)],M('fffaf0',.5),(0,0,0),40); ball((0,.10,0),(.42,.17,.42),mat(f'n{i}',c,.2,.5,coat=.6,noise=(e,1.,.2)),40); camera(0,0,2,PIT); shoot(32*K,32*K,f'{d}/node{i}.png')
def plan(): global RD,L_,d_,Z_; _,_,L_,d_,RD,_,Z_=IL.land(); return places()
if __name__=='__main__':
    d=sys.argv[1]; os.makedirs(d,exist_ok=True); import time; t0=time.time(); P,S=plan(); P_=P+[('rail',*ropes(span())[0],1.,0.)]; import json; json.dump([[n,*map(lambda v:round(float(v),3),q)] for n,*q in P_],open(d+'/map.json','w'))
    for w in sys.argv[2:]:
        begin(int(os.environ.get('SPP','32'))); light()
        if w in('land','all','bare'):                                                              # all: how it looks with the fine models
            terrain(); bridge(); small(S); w=='bare' or stand(P_,w=='all'); camera(0,0,32,PIT,dist=60); shoot(512*K,256*K,f'{d}/{dict(land="map",all="mapall",bare="mapbare")[w]}.png')
        elif w=='nodes': nodes(d)
        print(w,len(P),round(time.time()-t0,1),'s')
