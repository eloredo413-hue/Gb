"""Everybody who is in Shaggy's way."""
from kit import *
sin,cos=np.sin,np.cos
from shaggy import strokes,over
def coat(a,hi=None,lo=None,nu=40,nv=8,th=.86,under=None,uy=-.45):
    """plain colour with a few short marks; under: another colour for what looks down"""
    a=rgb(a); hi=mix(a,(1,1,1),.18) if hi is None else rgb(hi); lo=mix(a,rgb('201048'),.35) if lo is None else rgb(lo)
    def f(P,N,A,B):
        c=np.broadcast_to(a,P.shape).copy(); c=over(c,strokes(A,B,nu,nv,th,1),hi); c=over(c,strokes(A,B,nu,nv,th,2),lo); c=over(c,N[...,1]<uy,lo if under is None else rgb(under)); return c
    return f
def plain(a,lo=None): return coat(a,lo=lo,th=2)
def when(p,cond,q): return lambda P,N,A,B: over(p(P,N,A,B),cond(P,N,A,B),q(P,N,A,B) if callable(q) else rgb(q))
def eyeball(look=(0,0),lid=0,pup='10081c',size=.52,iris=None,ang=0):
    """painted on a ball whose front is u=0; ang: slant of the brow"""
    def f(P,N,A,B):
        a=((A+.5)%1-.5)*2; l=(B-.5)*2; x=sin(a*pi)*cos(l*pi/2)-look[0]; y=sin(l*pi/2)-look[1]; fr=cos(a*pi)>0; c=np.broadcast_to(rgb('ffffff'),P.shape).copy()
        r=np.hypot(x,y); 
        if iris: c=over(c,fr&(r<size*1.45),rgb(iris))
        c=over(c,fr&(r<size),rgb(pup)); c=over(c,fr&(np.hypot(x+size*.4,y-size*.45)<size*.38),rgb('ffffff'))
        if lid: c=over(c,(y>lid[0]+ang*x),rgb(lid[1])); c=over(c,(y>lid[0]+ang*x)&(y<lid[0]+ang*x+.16),rgb('180820'))
        return c
    return f
def legs4(J,h,x,zf,zb,par='body',k=.55):
    for n,z in(('f',zf),('h',zb)):
        for s,q in(('L',1),('R',-1)): J[n+s]=(par,(x*q,h,z))
S=lambda t,p=0:sin(2*pi*(t+p)); C=lambda t,p=0:cos(2*pi*(t+p))
KON=48; BIG=0      # BIG: the giants get moves of their own
def knock(n):
    """beaten: the limbs are flung out and flap (0-15, in the air), stand stiff and twitch (on the back), and drop one after another"""
    def f(t):
        T=t*(KON-1); a=smooth(17,13,T); w=sin(T*1.7)*a+sin(T*2.9)*np.exp(-max(0,T-16)*.11)*(1-a)*.55; w2=cos(T*1.7)*a+sin(T*2.9+2)*np.exp(-max(0,T-16)*.11)*(1-a)*.55; L=[smooth(28+3*i,32+3*i,T) for i in range(5)]; q=lambda i,s,u,k:s*(1-L[i])+u*L[i]+k*w; hd=(-16+8*w2,0,16*w)
        if n=='mouse': return {'fL':(-24+14*w,0,q(0,72,118,26)),'fR':(-24-14*w,0,-q(1,72,118,-26)),'hL':(22-14*w,0,q(2,66,112,26)),'hR':(22+14*w,0,-q(3,66,112,-26)),'head':hd,'earL':(0,0,-14*L[1]+10*w),'earR':(0,0,14*L[2]+10*w),'t1':(0,34*w,0),'t2':(0,46*w2,0)}
        if n=='crow': return {'wL':(0,-10,20+34*w),'wR':(0,10,-20-34*w),'vL':(0,0,26*w2+10*L[1]),'vR':(0,0,-26*w2-10*L[2]),'head':(-20+8*w2,0,18*w),'jaw':(24,0,0),'tail':(16*w2,0,0)}
        if n=='robo': return {'ant':(24*w,0,q(1,0,-62,30)),'wL':(T*70 if T<30 else 2100+8*w,0,0),'wR':(-T*60 if T<30 else -1800,0,0),'br':(T*50 if T<34 else 1700,0,0)}
        if n=='spider': return {'ab':(10*w,0,0),**{f'a{i}{s}':(0,10*w2*d,(q(i,14,34,18*(-1)**i))*d) for i in range(4) for s,d in(('L',1),('R',-1))},**{f'b{i}{s}':(0,0,(q(i,-6,-66,14*(-1)**i))*d) for i in range(4) for s,d in(('L',1),('R',-1))}}
        if n=='dog': return {'fuL':(-34+20*w,0,q(0,26,52,8)),'fuR':(-34-20*w,0,-q(1,26,52,8)),'fdL':(30*L[0]+16*w2,0,0),'fdR':(30*L[1]-16*w2,0,0),'huL':(34-20*w,0,q(2,24,50,8)),'huR':(34+20*w,0,-q(3,24,50,8)),'hdL':(-34*L[2]+16*w2,0,0),'hdR':(-34*L[3]-16*w2,0,0),'head':hd,'jaw':(26,0,0),'earL':(0,0,34*max(0,w)-20*L[1]),'earR':(0,0,-34*max(0,w)+20*L[2]),'t1':(0,30*w,0),'t2':(0,30*w2,0)}
        if n=='crab': return {'cL':(-10+18*w,0,q(0,18,-26,14)),'cR':(-10-18*w,0,-q(1,18,-26,14)),'kL':(0,0,24*w2),'kR':(0,0,-24*w2),**{f'l{i}{s}':(0,16*w2*d,q(i+1,24,-28,20*(-1)**i)*d) for i in range(3) for s,d in(('L',1),('R',-1))}}
        if n=='puffer': return {'fL':(0,40*w,24*L[1]),'fR':(0,-40*w,-24*L[1]),'tail':(0,40*w2,0)}
        if n=='frog': return {'head':(-10+6*w2,0,10*w),'aL':(-30+16*w,0,q(0,40,80,12)),'aR':(-30-16*w,0,-q(1,40,80,12)),'uL':(0,-2+8*w2,q(2,18,26,14)),'uR':(0,2-8*w2,-q(3,18,26,14)),'dL':(0,40-30*L[2]+16*w,0),'dR':(0,-40+30*L[3]+16*w,0)}
        if n=='bat': return {'wL':(0,-8,10+40*w),'wR':(0,8,-10-40*w),'vL':(0,0,26*w2),'vR':(0,0,-26*w2),'earL':(0,0,-30*L[1]+14*w),'earR':(0,0,30*L[2]+14*w)}
    return f
def mouse(at):
    J=dict(body=(None,(0,.32,0)),head=('body',(0,.36,.26)),earL=('head',(.15,.62,.24)),earR=('head',(-.15,.62,.24)),t1=('body',(0,.30,-.42)),t2=('t1',(0,.28,-.68))); legs4(J,.18,.17,.18,-.22); m=Model(at,J)
    G=coat('b8a8c0','dccce0','8a789c',under='f0e4ec')
    m.surf(limb([(0,.34,-.50),(0,.34,-.44),(0,.38,-.18),(0,.36,.12),(0,.33,.36),(0,.30,.52),(0,.29,.58)],[.02,.17,(.29,.30),(.27,.27),(.20,.20),(.09,.09),.01],ref=(0,-1,0)),9,9,G,(32,48),bones=['body']*6+['head']*4)
    m.surf(ball((0,.31,.58),.058),6,3,plain('f07898'),(8,8),bones='head')
    P=when(coat('a898b4','ccbcd4','8a789c'),lambda P,N,A,B:(cos(A*2*pi)>.3)&(((P[...,0]-.24)/.15)**2+((P[...,1]-.74)/.16)**2<1),'f8a0b8'); m.surf(ball((.24,.74,.20),(.20,.21,.06),ref=(.25,0,1)),8,4,P,(32,24),bones='earL',twin=True,sym=False)
    m.surf(ball((.115,.44,.40),(.062,.085,.055),ref=(.55,.1,1)),6,4,eyeball((0,0),size=.62),(16,16),bones='head',twin=True,sym=False)
    for a,z in(('fL',.20),('hL',-.20)): m.surf(ball((.17,.07,z+.03),(.09,.07,.12)),6,3,plain('f090a8','c86888'),(8,8),bones=a,twin=True)
    m.surf(limb([(0,.30,-.42),(0,.26,-.60),(0,.30,-.80),(0,.42,-.94)],[.045,.04,.035,.008],ref=(1,0,0)),5,5,plain('f090a8','c86888'),(8,24),bones=['t1','t1','t1','t2','t2','t2'])
    def walk(t): return {'':((0,0,4*S(t)),(0,.03*abs(S(t)),0)),**{n:((-34*S(t,p),0,0),(0,.05*max(0,C(t,p)),.10*S(t,p))) for n,p in(('fL',0),('fR',.5),('hL',.5),('hR',0))},'head':(5*S(2*t),0,0),'earL':(8*S(2*t),0,0),'earR':(8*S(2*t),0,0),'t1':(0,24*S(t),0),'t2':(0,30*S(t,-.15),0)}
    m.anim('walk',12,walk); m.anim('idle',20,lambda t:{'head':(4*S(t),0,0),'earL':(6*S(2*t),0,0),'t1':(0,14*S(t),0),'t2':(0,18*S(t,-.15),0)}); return m
def crow(at):
    J=dict(body=(None,(0,.45,0)),head=('body',(0,.58,.28)),jaw=('head',(0,.55,.50)),wL=('body',(.18,.55,.06)),wR=('body',(-.18,.55,.06)),vL=('wL',(.52,.55,.0)),vR=('wR',(-.52,.55,.0)),tail=('body',(0,.46,-.36))); m=Model(at,J); B_=coat('34389c','5a68d8','1c1c5c',under='242470')
    m.surf(limb([(0,.46,-.42),(0,.46,-.36),(0,.45,-.12),(0,.46,.12),(0,.56,.28)],[.02,.13,(.22,.21),(.21,.21),.14],ref=(0,-1,0)),8,6,B_,(28,36),bones='body')
    m.surf(ball((0,.64,.34),(.20,.19,.21)),9,6,B_,(28,28),bones='head')
    m.surf(limb([(0,.62,.50),(0,.62,.66),(0,.57,.78)],[(.085,.07),(.06,.055),.008],ref=(0,1,0)),6,3,plain('ffb020','e07010'),(12,12),bones='head'); m.surf(limb([(0,.565,.48),(0,.56,.62),(0,.55,.70)],[(.07,.03),(.045,.025),.006],ref=(0,1,0)),6,2,plain('e08010'),(8,8),bones='jaw')
    m.surf(ball((.12,.69,.44),(.07,.085,.06),ref=(.6,0,1)),6,4,eyeball((.05,0),lid=(.42,'1c1c5c'),size=.45,ang=.5),(16,16),bones='head',twin=True,sym=False)
    def wing(P,N,A,B): c=B_(P,N,A,B); return over(c,(P[...,2]<-.10)&((P[...,0]*9)%1<.2),rgb('14144a'))
    m.surf(limb([(.10,.55,.06),(.34,.60,.04),(.62,.60,-.02),(.92,.56,-.14)],[(.045,.18),(.04,.24),(.035,.21),(.01,.04)],ref=(0,0,1)),6,6,wing,(32,32),bones=['wL','wL','wL','vL','vL','vL','vL'],twin=True,sym=False)
    m.surf(limb([(0,.46,-.34),(0,.46,-.52),(0,.45,-.72)],[(.08,.05),(.13,.035),(.15,.01)],ref=(0,1,0)),6,2,B_,(16,16),bones='tail')
    m.surf(limb([(.09,.30,.0),(.10,.17,.04),(.10,.16,.16)],[.03,.03,.02],ref=(1,0,0)),4,2,plain('ffa020'),(8,8),bones='body',twin=True)
    m.anim('fly',12,lambda t:{'':((0,0,0),(0,-.07*S(t,.1),0)),'wL':(0,0,42*S(t)+8),'wR':(0,0,-42*S(t)-8),'vL':(0,0,34*S(t,-.2)),'vR':(0,0,-34*S(t,-.2)),'head':(4*S(t),0,0),'jaw':(10*max(0,S(t)),0,0),'tail':(8*S(t,.3),0,0)})
    if BIG: m.anim('strut',20,lambda t:{'':((8+7*S(2*t),6*S(t),7*S(t)),(0,.10*abs(S(t)),0)),'wL':(0,-22+14*S(2*t),30+44*S(2*t)),'wR':(0,22-14*S(2*t),-30-44*S(2*t)),'vL':(0,0,20+36*S(2*t,-.2)),'vR':(0,0,-20-36*S(2*t,-.2)),'head':(-14+30*max(0,S(2*t,.1)),10*S(t),-8*S(t)),'jaw':(6+34*max(0,S(2*t,.05)),0,0),'tail':(-22+14*S(2*t),16*S(t),0)})      # wings spread, pecks and caws
    return m
def robo(at):
    J=dict(body=(None,(0,.1,0)),ant=('body',(-.18,.55,-.12)),wL=('body',(.36,.12,0)),wR=('body',(-.36,.12,0)),br=('body',(0,.10,.40))); m=Model(at,J); R=plain('e83040','a01838'); G=plain('8c98c0','586490')
    def shell(P,N,A,B):
        c=R(P,N,A,B); y=P[...,1]; z=P[...,2]; x=np.abs(P[...,0]); c=over(c,y<.20,rgb('a8b4d8')); c=over(c,(y>.20)&(y<.235),rgb('401028')); v=(z>.10)&(y>.29)&(y<.46); c=over(c,v,rgb('180c20')); c=over(c,v&(((x-.135)/.085)**2+((y-.375)/.055)**2<1)&(y<.41+.3*x-.02),rgb('ffc020')); c=over(c,(z<-.2)&(y>.26)&(y<.44)&((y*22)%1<.45)&(x<.2),rgb('701028')); return over(c,(y>.47)&(np.abs(x-.2)<.02),rgb('ff8890'))
    m.surf(lathe([(.02,.05),(.40,.06),(.44,.12),(.44,.21),(.40,.32),(.32,.46),(.20,.54),(.01,.56)]),12,7,shell,(64,48),bones='body')
    m.surf(lathe([(.17,.52),(.17,.60),(.12,.65),(.01,.66)]),8,3,G,(16,12),bones='body')
    m.surf(limb([(-.18,.54,-.14),(-.19,.68,-.18),(-.20,.82,-.20)],[.025,.022,.02]),4,2,plain('505880'),(8,8),bones='ant'); m.surf(ball((-.20,.87,-.20),.07),6,4,plain('ffd040','f08020'),(8,8),bones='ant')
    m.surf(lathe([(.01,-.05),(.13,-.05),(.13,.05),(.01,.05)]),8,3,plain('302840'),(8,8),bones='wL',twin=True) if 0 else m.surf(moved(lathe([(.01,-.05),(.13,-.05),(.13,.05),(.01,.05)]),rot(0,0,90),(.38,.13,0)),8,3,when(plain('302840'),lambda P,N,A,B:np.hypot(P[...,1]-.13,P[...,2])<.06,'a8b4d8'),(12,12),bones='wL',twin=True)
    m.surf(moved(lathe([(.01,-.30),(.075,-.30),(.075,.30),(.01,.30)]),rot(0,0,90),(0,.08,.42)),6,3,lambda P,N,A,B:np.where((((P[...,0]*9+A*1.5)%1)<.5)[...,None],rgb('ffb030'),rgb('d06818')),(16,16),bones='br',sym=False)
    m.anim('roll',8,lambda t:{'':((0,0,0),(0,.012*S(2*t),0)),'ant':(10*S(t),0,6*C(t)),'wL':(360*t,0,0),'wR':(360*t,0,0),'br':(360*t,0,0)}); return m
def spider(at):
    J=dict(body=(None,(0,.42,0)),ab=('body',(0,.45,-.12)))
    for i in range(4):
        z=.20-.13*i
        for s,q in(('L',1),('R',-1)): J[f'a{i}{s}']=('body',(.16*q,.42,z)); J[f'b{i}{s}']=(f'a{i}{s}',(.50*q,.66,z*2.0))
    m=Model(at,J); U=coat('70388c','a058b8','402060')
    m.surf(ball((0,.42,.12),(.24,.21,.23)),9,6,U,(24,24),bones='body')
    m.surf(ball((0,.52,-.26),(.32,.30,.32)),10,7,when(U,lambda P,N,A,B:(np.abs(P[...,0])<.035+.12*np.abs(((P[...,2]+.6)*5)%1-.5))&(P[...,1]>.6),'ffc838'),(40,40),bones='ab')
    m.surf(ball((.105,.50,.29),(.085,.10,.07),ref=(.3,.1,1)),7,4,eyeball((0,-.05),lid=(.45,'402060'),size=.5,ang=.5),(16,16),bones='body',twin=True,sym=False); m.surf(ball((.05,.36,.335),.035),5,3,plain('ff4058'),(8,8),bones='body',twin=True)
    m.surf(limb([(.055,.32,.30),(.06,.24,.33),(.05,.17,.32)],[.03,.025,.004]),4,2,plain('ffffff'),(4,8),bones='body',twin=True)
    sh=None
    for i in range(4):
        z=.20-.13*i; q=lambda P,N,A,B:over(U(P,N,A,B),(B*5%1)<.32,rgb('ffb838')); sh=m.surf(limb([(.14,.42,z),(.32,.62,z*1.5),(.50,.66,z*2),(.66,.36,z*2.7),(.74,.02,z*3)],[.035,.04,.042,.034,.01]),4,4,q,(8,32),bones=[f'a{i}L']*2+[f'b{i}L']*3,twin=True,share=sh)
    m.anim('hang',16,lambda t:{**{f'a{i}{s}':(0,8*S(t,i*.2)*q,16*S(t,i*.17)*q) for i in range(4) for s,q in(('L',1),('R',-1))},**{f'b{i}{s}':(0,0,-14*S(t,i*.17+.1)*q) for i in range(4) for s,q in(('L',1),('R',-1))},'ab':(5*S(t),0,0)})
    m.anim('walk',12,lambda t:{'':((0,0,0),(0,.02*S(2*t),0)),**{f'a{i}{s}':(0,22*S(t,(i%2)*.5+(0 if s=='L' else .5))*q,14*max(0,C(t,(i%2)*.5+(0 if s=='L' else .5)))*q) for i in range(4) for s,q in(('L',1),('R',-1))}})
    if BIG: m.anim('rear',20,lambda t:{'':((-20+4*S(t),0,4*S(t)),(0,.10+.02*S(2*t),0)),**{f'a{i}{s}':((0,12*S(2*t,.5*(s=='L'))*q,(40+22*S(2*t,.5*(s=='L')))*q) if i==0 else (0,20*S(t,(i%2)*.5+(0 if s=='L' else .5))*q,(-6+12*max(0,C(t,(i%2)*.5+(0 if s=='L' else .5))))*q)) for i in range(4) for s,q in(('L',1),('R',-1))},**{f'b0{s}':(0,0,(20+30*S(2*t,.5*(s=='L')+.1))*q) for s,q in(('L',1),('R',-1))},'ab':(14*S(2*t),0,8*S(t))})      # reared up, the front legs beat the air
    return m
KO=0
def dog(at):
    J=dict(body=(None,(0,.52,0)),head=('body',(0,.78,.36)),jaw=('head',(0,.76,.60)),earL=('head',(.16,1.12,.38)),earR=('head',(-.16,1.12,.38)),t1=('body',(0,.66,-.40)),t2=('t1',(0,.90,-.50)))
    for n,z in(('f',.24),('h',-.28)):
        for s,q in(('L',1),('R',-1)): J[n+'u'+s]=('body',(.15*q,.46,z)); J[n+'d'+s]=(n+'u'+s,(.16*q,.23,z))
    m=Model(at,J); O=coat('f08828','ffb858','c05c18'); W=rgb('fff4e0'); bel=lambda P,N,A,B:(P[...,2]>.12)&(np.abs(P[...,0])<.16)&(P[...,1]<.70)&(N[...,2]>.1)|(N[...,1]<-.6)
    m.surf(limb([(0,.54,-.48),(0,.55,-.42),(0,.54,-.18),(0,.55,.12),(0,.66,.34),(0,.78,.42)],[.02,.16,(.21,.20),(.23,.22),(.18,.19),.10],ref=(0,-1,0)),9,8,when(O,bel,'fff4e0'),(32,48),bones='body')
    def hf(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a); mz=np.exp(-(x/.42)**2-((y+.30)/.30)**2)*np.clip(z,0,1); return np.stack([x*.31*(1-.25*mz),.92+y*.27,.42+z*.27+.30*mz],-1)
    face=when(when(O,lambda P,N,A,B:(P[...,1]<.86+.10*smooth(.10,.24,np.abs(P[...,0])))&(P[...,2]>.44),'fff4e0'),lambda P,N,A,B:(np.abs(np.abs(P[...,0])-.12)<.045)&(P[...,1]>1.06)&(P[...,1]<1.11)&(P[...,2]>.4),'fff4e0')
    m.surf(hf,12,8,face,(48,40),bones='head'); m.surf(ball((0,.885,.915),(.075,.058,.06)),6,4,plain('201018'),(8,8),bones='head')
    m.surf(limb([(0,.735,.56),(0,.72,.72),(0,.735,.84)],[(.11,.03),(.09,.03),.01],ref=(0,1,0)),6,3,when(plain('fff4e0'),lambda P,N,A,B:(N[...,1]>.2)&(np.abs(P[...,0])<.06),'f07090'),(12,16),bones='jaw')
    m.surf(ball((.125,.985,.645),(.062,.08,.05),ref=(.45,.1,1)),6,4,when(plain('f8a040'),lambda P,N,A,B:np.abs(P[...,1]-.965-.9*np.abs(np.abs(P[...,0])-.125))<.022,'401808') if KO else eyeball((0,0),lid=(.5,'c05c18'),size=.62,ang=.4),(16,16),bones='head',twin=True,sym=False)
    m.surf(limb([(.17,1.08,.38),(.20,1.24,.40),(.21,1.40,.42)],[(.10,.05),(.065,.035),.006],ref=(0,0,1)),6,3,when(O,lambda P,N,A,B:(cos(A*2*pi)>.5)&(B<.7),'f8a0a0'),(16,16),bones='earL',twin=True)
    lg=when(O,lambda P,N,A,B:P[...,1]<.13,'fff4e0'); sh=None
    for n,z,r in(('f',.24,.10),('h',-.28,.14)): m.surf(limb([(.13,.54,z),(.155,.36,z+.01),(.165,.20,z),(.165,.07,z+.01)],[(.09,r),(.09,r),.065,.065]),6,5,lg,(16,24),bones=[n+'uL']*3+[n+'dL']*3,twin=True); sh=m.surf(ball((.165,.065,z+.05),(.085,.065,.115)),6,3,plain('fff4e0','d8c0b0'),(12,12),bones=n+'dL',twin=True,share=sh)
    m.surf(limb([(0,.64,-.42),(0,.82,-.54),(0,1.0,-.50),(0,1.04,-.36)],[.08,.11,.10,.01],ref=(1,0,0)),6,6,when(O,lambda P,N,A,B:B>.62,'fff4e0'),(16,24),bones=['t1']*3+['t2']*4)
    def sit(t): return {'':((-34,0,0),(0,-.16,.05)),'head':(34+2*S(t),4*S(t,.2),0),'fuL':(28,0,0),'fuR':(28,0,0),'huL':(-46,0,14),'huR':(-46,0,-14),'hdL':(84,0,0),'hdR':(84,0,0),'t1':(24,24*S(2*t),0),'jaw':(6+6*S(2*t),0,0)}
    m.anim('sit',24,sit)
    def run(t): g=C(t); h=S(t); return {'':((7*h,0,0),(0,.07*abs(h),0)),'fuL':(-50*g,0,0),'fuR':(-50*C(t,-.08),0,0),'fdL':(60*max(0,-h),0,0),'fdR':(60*max(0,-h),0,0),'huL':(50*g,0,0),'huR':(50*C(t,-.08),0,0),'hdL':(50*max(0,h),0,0),'hdR':(50*max(0,h),0,0),'head':(-8*h,0,0),'jaw':(18,0,0),'earL':(-36,0,0),'earR':(-36,0,0),'t1':(-20,14*S(2*t),0)}
    m.anim('run',12,run); m.anim('stand',20,lambda t:{'head':(3*S(t),0,0),'t1':(0,26*S(2*t),0),'jaw':(6+6*S(2*t),0,0)})
    def walk(t):      # one paw after the other, the tail up and wagging, the nose low and busy
        def leg(p): h=S(t,p); f=max(0,C(t,p)); return -26*h,34*f
        a,b,c,d=leg(0),leg(.5),leg(.75),leg(.25); return {'':((0,0,1.5*S(t)),(0,.018*C(2*t),0)),'fuL':(a[0],0,0),'fdL':(a[1],0,0),'fuR':(b[0],0,0),'fdR':(b[1],0,0),'huL':(c[0],0,0),'hdL':(c[1]*.8,0,0),'huR':(d[0],0,0),'hdR':(d[1]*.8,0,0),'head':(8+3*S(2*t),5*S(t),0),'jaw':(10+5*S(2*t),0,0),'earL':(-6+6*S(2*t,.1),0,0),'earR':(-6+6*S(2*t,.1),0,0),'t1':(6,26*S(2*t),0),'t2':(0,18*S(2*t,-.15),0)}
    m.anim('walk',16,walk)
    if KO: m.anim('ko',8,lambda t:{'fuL':(-58,0,0),'fuR':(-34,0,0),'fdL':(24,0,0),'fdR':(40,0,0),'huL':(52,0,0),'huR':(30,0,0),'hdL':(26,0,0),'hdR':(44,0,0),'head':(-16,0,0),'jaw':(26,0,0),'earL':(-30,0,0),'earR':(-30,0,0),'t1':(-30,0,0)})      # knocked out: eyes shut, legs in the air
    return m
def crab(at):
    J=dict(body=(None,(0,.30,0)),cL=('body',(.36,.36,.16)),cR=('body',(-.36,.36,.16)),kL=('cL',(.56,.62,.24)),kR=('cR',(-.56,.62,.24)))
    for i in range(3):
        for s,q in(('L',1),('R',-1)): J[f'l{i}{s}']=('body',(.32*q,.24,.10-.14*i))
    m=Model(at,J); R=coat('f04828','ff8850','b02040')
    m.surf(ball((0,.32,0),(.44,.25,.32)),12,7,when(when(R,lambda P,N,A,B:P[...,1]<.24,'ffe0b8'),lambda P,N,A,B:(P[...,2]>.1)&(np.abs(P[...,1]-.27-1.1*P[...,0]**2)<.02)&(np.abs(P[...,0])<.17),'48102c'),(56,40),bones='body')
    m.surf(limb([(.12,.50,.14),(.13,.62,.18)],[.04,.04]),5,1,plain('d03830'),(8,8),bones='body',twin=True); m.surf(ball((.135,.70,.19),(.095,.11,.09)),7,5,eyeball((0,0),size=.5,lid=(.55,'d03830'),ang=.3),(16,16),bones='body',twin=True,sym=False)
    m.surf(limb([(.32,.34,.14),(.50,.42,.20),(.57,.60,.24)],[.06,.055,.06]),5,2,R,(8,12),bones='cL',twin=True)
    m.surf(ball((.60,.76,.26),(.14,.19,.10)),8,5,when(R,lambda P,N,A,B:(P[...,1]>.74)&(np.abs(P[...,0]-.60+.02)<.028+.12*np.maximum(0,P[...,1]-.80)),'501030'),(24,24),bones='kL',twin=True,sym=False)
    sh=None
    for i in range(3): z=.10-.14*i; sh=m.surf(limb([(.30,.24,z),(.46,.26,z),(.54,.02,z-.02)],[.045,.045,.01]),4,2,plain('d03830','901838'),(8,12),bones=f'l{i}L',twin=True,share=sh)
    m.anim('walk',12,lambda t:{'':((0,0,5*S(t)),(0,.02*abs(S(t)),0)),**{f'l{i}{s}':(0,20*S(t,i*.33+(0 if q>0 else .5)),12*max(0,C(t,i*.33+(0 if q>0 else .5)))*q) for i in range(3) for s,q in(('L',1),('R',-1))},'cL':(0,0,8*S(t)),'cR':(0,0,8*S(t)),'kL':(0,0,10*S(2*t)),'kR':(0,0,-10*S(2*t))})
    if BIG: m.anim('menace',20,lambda t:{'':((-6+3*S(2*t),0,7*S(t)),(.05*S(t),.03*abs(S(2*t)),0)),**{f'l{i}{s}':(0,28*S(2*t,i*.33+(0 if q>0 else .5)),18*max(0,C(2*t,i*.33+(0 if q>0 else .5)))*q) for i in range(3) for s,q in(('L',1),('R',-1))},'cL':(-14*max(0,S(t)),0,24+20*S(t)),'cR':(-14*max(0,-S(t)),0,-24+20*S(t)),'kL':(0,16*S(4*t),-20+34*max(0,S(4*t))),'kR':(0,-16*S(4*t),20-34*max(0,S(4*t)))})      # up on his toes, claws raised by turns and snapping
    return m
def puffer(at):
    J=dict(body=(None,(0,.45,0)),fL=('body',(.36,.42,0)),fR=('body',(-.36,.42,0)),tail=('body',(0,.46,-.36))); m=Model(at,J); Y=coat('ffb828','ffe070','e07018')
    m.surf(ball((0,.45,0),(.38,.36,.38)),12,8,when(when(Y,lambda P,N,A,B:P[...,1]<.40-.1*P[...,2],'fff0d0'),lambda P,N,A,B:(P[...,1]>.6)&(noise(P,7,3)>.62),'e87818'),(48,48),bones='body')
    m.surf(ball((0,.40,.40),(.11,.075,.06)),7,4,when(plain('ff6888','d03868'),lambda P,N,A,B:((P[...,0]/.06)**2+((P[...,1]-.40)/.03)**2<1),'601030'),(16,12),bones='body')
    m.surf(ball((.20,.60,.27),(.105,.12,.09),ref=(.5,.1,1)),8,5,eyeball((0,0),size=.5,lid=(.5,'e07018'),ang=.4),(16,16),bones='body',twin=True,sym=False)
    m.surf(limb([(.34,.42,.04),(.48,.44,-.02),(.60,.46,-.08)],[(.05,.02),(.13,.02),(.12,.006)],ref=(0,0,1)),4,2,plain('f08020','c85818'),(8,8),bones='fL',twin=True); m.surf(limb([(0,.46,-.34),(0,.46,-.46),(0,.46,-.62)],[(.02,.07),(.02,.17),(.006,.20)],ref=(0,1,0)),6,2,plain('f08020','c85818'),(8,8),bones='tail')
    sh=None
    for a,e in((0,90),(0,50),(180,50),(90,45),(60,10),(120,10),(180,10),(140,48),(40,-35),(140,-35)):
        for tw in((1,) if a in(0,180) else (1,-1)):
            d=V(sin(np.radians(a))*cos(np.radians(e))*tw,sin(np.radians(e)),cos(np.radians(a))*cos(np.radians(e))); c=V(0,.45,0); sh=m.surf(limb([c+d*.33,c+d*.50],[.05,.004],ref=(1,.3,.2)),4,1,plain('fff0a0','f0a030'),(4,4),bones='body',share=sh)
    m.anim('swim',12,lambda t:{'':((0,0,3*S(t)),(0,.02*S(t),0)),'fL':(0,34*S(2*t),0),'fR':(0,-34*S(2*t),0),'tail':(0,32*S(t),0)}); return m
def frog(at):
    J=dict(body=(None,(0,.26,-.05)),head=('body',(0,.42,.12)),aL=('body',(.20,.28,.22)),aR=('body',(-.20,.28,.22)),uL=('body',(.24,.24,-.20)),uR=('body',(-.24,.24,-.20)),dL=('uL',(.38,.24,.10)),dR=('uR',(-.38,.24,.10)))
    m=Model(at,J); G=coat('40b838','80e058','1c7838'); bl=lambda P,N,A,B:(P[...,1]<.34)&(P[...,2]>-.05)
    m.surf(limb([(0,.20,-.42),(0,.22,-.36),(0,.29,-.10),(0,.38,.14),(0,.42,.32)],[.02,.16,(.28,.21),(.27,.21),(.14,.12)],ref=(0,-1,0)),9,7,when(when(G,bl,'fff0c8'),lambda P,N,A,B:(P[...,1]>.42)&(noise(P,8,5)>.64),'1c7838'),(40,40),bones='body')
    m.surf(ball((0,.46,.20),(.30,.17,.22)),11,6,when(when(G,lambda P,N,A,B:P[...,1]<.42,'fff0c8'),lambda P,N,A,B:(P[...,2]>.2)&(np.abs(P[...,1]-.425-.4*P[...,0]**2)<.013),'184828'),(48,32),bones='head')
    m.surf(ball((.16,.62,.22),(.115,.125,.11)),8,6,when(eyeball((0,0),size=.5),lambda P,N,A,B:(P[...,2]<.24)|(P[...,1]>.70),'40b838'),(24,20),bones='head',twin=True,sym=False)
    m.surf(limb([(.20,.28,.20),(.25,.14,.26),(.25,.03,.30)],[.06,.05,.05]),5,2,G,(8,12),bones='aL',twin=True); m.surf(ball((.25,.03,.36),(.09,.03,.10)),6,3,plain('e8f080','a0c040'),(8,8),bones='aL',twin=True)
    m.surf(limb([(.22,.26,-.24),(.34,.30,-.10),(.40,.22,.08)],[(.10,.12),(.10,.11),.06],ref=(0,1,0)),6,3,G,(16,16),bones=['uL','uL','uL','dL'],twin=True); m.surf(limb([(.40,.20,.08),(.40,.10,-.10),(.40,.05,-.20)],[.055,.05,.045],ref=(1,0,0)),5,2,G,(8,12),bones='dL',twin=True); m.surf(ball((.40,.035,-.08),(.10,.035,.18)),6,3,plain('e8f080','a0c040'),(8,8),bones='dL',twin=True)
    m.anim('sit',20,lambda t:{'body':((0,0,0),(0,.012*S(t),0)),'head':(3*S(t),0,0)}); m.anim('leap',4,lambda t:{'':((-26,0,0),(0,.05,0)),'aL':(-60,0,20),'aR':(-60,0,-20),'uL':(96,0,-10),'uR':(96,0,10),'dL':(110,0,0),'dR':(110,0,0),'head':(14,0,0)})
    if BIG: m.anim('croak',24,lambda t:{'':((-5*S(t),0,3*S(t)),(0,0,0)),'body':((0,0,0),(0,-.035+.045*S(2*t),0)),'head':(-12+12*S(2*t,.1),9*S(t),5*S(t)),'aL':(10*S(2*t),0,8+8*S(2*t)),'aR':(10*S(2*t),0,-8-8*S(2*t)),'uL':(-5*S(2*t),6*S(t),0),'uR':(-5*S(2*t),6*S(t),0)})      # puffs himself up, looks round
    return m
def bat(at):
    J=dict(body=(None,(0,.42,0)),earL=('body',(.13,.66,0)),earR=('body',(-.13,.66,0)),wL=('body',(.18,.46,0)),wR=('body',(-.18,.46,0)),vL=('wL',(.52,.56,-.02)),vR=('wR',(-.52,.56,-.02))); m=Model(at,J); U=coat('683090','9858c0','381858')
    m.surf(ball((0,.44,0),(.25,.25,.22)),10,7,when(U,lambda P,N,A,B:(P[...,1]<.36)&(P[...,2]>.06)&(np.abs(P[...,0])<.13),'c898d8'),(32,32),bones='body')
    m.surf(ball((.095,.50,.18),(.08,.09,.06),ref=(.3,0,1)),7,4,eyeball((0,-.1),lid=(.35,'381858'),size=.42,iris='ffd030',ang=.6),(16,16),bones='body',twin=True,sym=False); m.surf(limb([(.05,.355,.20),(.05,.27,.215)],[.028,.003]),4,1,plain('ffffff'),(4,4),bones='body',twin=True)
    m.surf(limb([(.13,.60,.0),(.17,.76,.0),(.20,.90,0)],[(.10,.05),(.065,.03),.005]),5,2,when(U,lambda P,N,A,B:(cos(A*2*pi)>.5)&(B<.7),'e088a8'),(12,12),bones='earL',twin=True)
    f=lambda u,v:np.stack(np.broadcast_arrays(.16+.80*v,.44+.14*sin(np.asarray(v)*pi*.8)+.12*np.asarray(u)-(1-np.asarray(u))*(.32-.18*v+.10*np.abs(sin(np.asarray(v)*pi*3))),-.02-.0*np.asarray(u)),-1)
    wp=lambda P,N,A,B:over(np.broadcast_to(rgb('8848b0'),P.shape),(B*3%1<.12)|(A>.88),rgb('381858'))
    sh=m.surf(f,2,6,wp,(16,32),bones=['wL','wL','wL','wL','vL','vL','vL'],twin=True,sym=False,hard=False); m.surf(f,2,6,None,(16,32),bones=['wL','wL','wL','wL','vL','vL','vL'],twin=True,sym=False,share=sh,flip=True)
    m.anim('fly',10,lambda t:{'':((8,0,0),(0,-.08*S(t,.1),0)),'wL':(0,10,44*S(t)),'wR':(0,-10,-44*S(t)),'vL':(0,0,40*S(t,-.2)),'vR':(0,0,-40*S(t,-.2))})
    m.anim('hang',16,lambda t:{'body':(180+3*S(t),0,0),'wL':(0,-66,-12),'wR':(0,66,12),'vL':(0,-60,0),'vR':(0,60,0),'earL':(6*S(2*t),0,0)}); return m
def pelt(a,hi,lo):
    """fur without hard dashes: long soft locks running down, lighter on top"""
    def f(P,N,A,B):
        q=P*np.array([1,.33,1.]); n=noise(q,5.5,3)*.6+noise(q,11,8)*.4; c=mix(a,lo,smooth(.52,.40,n)*.55); c=over(c,n>.61,mix(a,hi,.75)); return c+(rgb(hi)-c)*(np.clip(N[...,1],0,1)**2)[...,None]*.35
    return f
def king(at):
    """the Rat King: heavy shoulders, a long toothy snout pushed forward, crown, cape and ermine"""
    J=dict(root=(None,(0,.85,0)),chest=('root',(0,1.15,-.05)),head=('chest',(0,2.24,.16)),jaw=('head',(0,2.24,.50)),crown=('head',(0,2.86,.22)),earL=('head',(.42,2.76,.18)),earR=('head',(-.42,2.76,.18)),uL=('chest',(.78,1.76,.0)),uR=('chest',(-.78,1.76,.0)),dL=('uL',(1.24,1.34,.06)),dR=('uR',(-1.24,1.34,.06)),hL=('dL',(1.22,.90,.42)),hR=('dR',(-1.22,.90,.42)),legL=('root',(.42,.72,0)),legR=('root',(-.42,.72,0)),fL=('legL',(.48,.20,.0)),fR=('legR',(-.48,.20,.0)),t1=('root',(0,.55,-.68)),t2=('t1',(0,.25,-1.35)),t3=('t2',(.1,.36,-1.95)),c1=('chest',(0,1.80,-.62)),c2=('c1',(0,1.05,-1.0)))
    m=Model(at,J); G=pelt('8a7690','b49cb8','5c4868'); PK=plain('f098a4','b85c78'); IV=plain('fff6dc','d8c090')
    def body(P,N,A,B):
        c=G(P,N,A,B); y=P[...,1]; z=np.abs(((A*26)%1)-.5)*.16; w=np.interp(y,[.38,.6,1.0,1.4,1.8,2.1],[.05,.40,.58,.56,.44,.32])+z-.04; c=over(c,(np.abs(P[...,0])<w)&(P[...,2]>.1),mix('f4dcc4','dcb8a4',(noise(P*np.array([1,.4,1]),7,2)<.42)*.8))
        return c
    m.surf(limb([(0,.34,-.02),(0,.42,-.02),(0,.72,-.02),(0,1.05,.02),(0,1.45,-.04),(0,1.85,-.04),(0,2.12,.06)],[.05,(.58,.50),(.80,.72),(.86,.80),(.90,.74),(.76,.58),(.36,.34)],pw=2.3),12,8,body,(64,64),bones=['root']*5+['chest']*4)
    lift=V(0,.14,.16); surf_=m.surf; m.surf=lambda f,*q,**w:surf_((lambda u,v:f(u,v)+lift) if w.get('bones') in('head','jaw','crown','earL') else f,*q,**w)
    # head: one long wedge from the neck to the nose, wide at the cheeks
    def hp(P,N,A,B):
        c=G(P,N,A,B); y,z,x=P[...,1],P[...,2],np.abs(P[...,0]); c=over(c,(y<2.20-.05*z+.03*np.abs(((A*20)%1)-.5))&(z>.15),mix('e8ccc0','c8a0a0',.0*x)); c=over(c,(np.hypot(x-.24,(y-2.55)*1.1)<.24)&(z>.3),rgb('5c4468')); return over(c,(z>.72)&(z<1.1)&(y>2.12)&(((z*14)%1<.3)&((y*16)%1<.35)),rgb('4c3858'))
    m.surf(limb([(0,2.32,-.36),(0,2.33,-.28),(0,2.36,.04),(0,2.34,.36),(0,2.25,.66),(0,2.18,.94),(0,2.15,1.16),(0,2.15,1.22)],[.02,(.34,.30),(.50,.44),(.54,.42),(.35,.28),(.24,.18),(.17,.13),.02],ref=(0,1,0),pw=2.25),10,8,hp,(56,56),bones='head')
    m.surf(ball((0,2.22,1.22),(.13,.10,.10)),6,4,plain('e87088','a03858'),(12,12),bones='head')
    m.surf(limb([(0,1.98,.22),(0,1.92,.55),(0,1.95,.86),(0,2.0,1.02)],[(.36,.10),(.30,.09),(.18,.06),.02],ref=(0,1,0)),7,3,when(plain('d8b8b0','a08090'),lambda P,N,A,B:(N[...,1]>.35),'8c1c38'),(24,24),bones='jaw')
    tooth=lambda x,y,z,h,w:limb([(x,y,z),(x,y-h,z+.03)],[(w,w*.6),(w*.45 if h>0 else w*.3,.012)])
    sh=m.surf(tooth(.068,2.06,1.06,.22,.064),4,1,IV,(8,8),bones='head',twin=True)
    for x,z,h in((.17,.86,.13),(.24,.66,.11)): m.surf(tooth(x,2.10-(.9-z)*.10,z,h,.045),3,1,None,(8,8),bones='head',twin=True,share=sh)
    m.surf(tooth(.14,1.98,.88,-.13,.045),3,1,None,(8,8),bones='jaw',twin=True,share=sh)
    m.surf(ball((.235,2.565,.56),(.165,.165,.12),ref=(.35,.30,1)),7,5,eyeball((-.05,-.10),lid=(.20,'5c4468'),size=.34,iris='ffb820',ang=.65),(28,28),bones='head',twin=True,sym=False)
    m.surf(limb([(.05,2.60,.72),(.22,2.71,.66),(.46,2.80,.44)],[(.05,.05),(.07,.07),(.03,.03)],ref=(0,1,0)),5,2,plain('4c3858','342440'),(8,8),bones='head',twin=True)      # brows that meet in a scowl
    m.surf(limb([(.36,2.35,.34),(.64,2.36,.16)],[(.13,.10),.01],ref=(0,0,1)),4,1,G,(12,12),bones='head',twin=True)                                   # tufts on the cheeks
    m.surf(ball((.62,2.84,-.02),(.33,.38,.08),ref=(.25,0,1)),9,5,when(G,lambda P,N,A,B:(cos(A*2*pi)>.1)&(((P[...,0]-.62)/.23)**2+((P[...,1]-2.82)/.28)**2<1),'e88c9c'),(40,28),bones='earL',twin=True,sym=False)
    def cr(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; r=.33+.10*v; h=2.66+v*(.20+.26*np.abs(((u*5+.5)%1)*2-1)); return np.stack([sin(a)*r,h,.05+cos(a)*r*.92],-1)
    gold=lambda P,N,A,B:over(over(over(np.broadcast_to(rgb('ffcc30'),P.shape),B<.24,rgb('e08c14')),(np.abs(((A*5+.5)%1)-.5)<.10)&(np.abs(B-.44)<.14),rgb('e83050')),(np.abs(((A*5)%1)-.5)<.07)&(np.abs(B-.12)<.07),rgb('60c8ff')); us=np.linspace(0,1,11); q=m.surf(cr,10,1,gold,(64,20),bones='crown',sym=False,cols=us); m.surf(cr,10,1,None,(64,20),bones='crown',sym=False,cols=us,share=q,flip=True)
    def collar(u,v):      # a thick ring of fur close round the neck, low in front, high behind: it lies on the shoulders, and arms and jaw swing free of it
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; fr=np.clip(cos(a),0,1)**1.3; bk=np.clip(-cos(a),0,1); t=v*2*pi; o=cos(t); return np.stack([sin(a)*(.60+.20*o),2.16-.44*fr+.04*bk+(.115+.02*bk)*sin(t)-.13*o,-.05+cos(a)*(.58+.21*o)+.09*fr],-1)
    m.surf(collar,14,6,lambda P,N,A,B:over(mix('fffaf0','d8d0e0',(noise(P,6,3)<.45)*.6),(np.abs(((A*7)%1)-.5)<.07)&((B<.06)|(B>.86)),rgb('241430')),(56,24),bones='chest')
    m.surf(limb([(.70,1.74,.0),(1.02,1.58,.0),(1.24,1.32,.05),(1.24,1.10,.24),(1.22,.92,.40)],[.24,.25,.22,.27,.17]),7,6,G,(24,36),bones=['uL','uL','uL','uL','dL','dL','dL'],twin=True)
    m.surf(limb([(1.225,1.02,.31),(1.22,.90,.42)],[.235,.225]),7,1,lambda P,N,A,B:over(np.broadcast_to(rgb('ffcc30'),P.shape).copy(),(B<.2)|(B>.8),rgb('d08818')),(12,8),bones='dL',twin=True)
    m.surf(limb([(1.22,.92,.40),(1.21,.80,.52),(1.19,.70,.62)],[.14,(.20,.13),(.17,.09)],ref=(1,0,0)),6,2,PK,(16,16),bones='hL',twin=True)
    sh=None
    for a in(-.13,0,.13): sh=m.surf(limb([(1.19+a,.73,.60),(1.18+a*1.3,.60,.72),(1.17+a*1.2,.50,.70)],[.065,.055,.008],ref=(1,0,0)),4,2,lambda P,N,A,B:over(PK(P,N,A,B),B>.62,rgb('fff6dc')),(8,12),bones='hL',twin=True,share=sh)
    m.surf(limb([(.38,.86,.0),(.48,.58,.05),(.50,.30,.03),(.48,.20,.0)],[.34,(.38,.38),(.34,.34),.20]),8,3,G,(24,20),bones='legL',twin=True)
    m.surf(limb([(.48,.12,-.20),(.49,.13,-.05),(.52,.12,.35),(.55,.10,.66),(.56,.08,.74)],[.03,(.17,.12),(.22,.12),(.23,.08),.02],ref=(0,1,0)),7,4,lambda P,N,A,B:over(PK(P,N,A,B),(P[...,2]>.52)&(np.abs(((P[...,0]*7)%1)-.5)<.12),rgb('a04868')),(24,24),bones='fL',twin=True)
    sh=None
    for a in(-.13,.02,.16): sh=m.surf(limb([(.54+a,.09,.66),(.55+a*1.1,.04,.84)],[.05,.006]),3,1,IV,(4,4),bones='fL',twin=True,share=sh)
    m.surf(limb([(0,.55,-.55),(0,.28,-1.05),(.05,.20,-1.55),(.15,.50,-1.98),(.1,.85,-2.05)],[.18,.14,.11,.06,.01],ref=(1,0,0)),6,8,when(PK,lambda P,N,A,B:(B*14%1)<.3,'c87088'),(12,48),bones=['t1']*3+['t2']*3+['t3']*3)
    def cp(u,v):          # hangs behind the arms, split round the tail
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); q=(u-.5)*2; x=-q*np.interp(v,[0,.3,.6,.85,1],[1.16,1.12,1.02,.84,.64]); lo=.44+.62*np.exp(-(x/.32)**2)-.06*np.abs(x); y=lo+(2.07-lo)*v; k=np.interp(y,[.40,.8,1.1,1.45,1.75,1.92,2.07],[1.12,1.06,1.01,.95,.875,.80,.72]); z=-k+np.abs(q)**2.6*np.interp(v,[0,.6,1],[.20,.24,.22])-.045*cos(q*pi*5)*(1-v)**.8*(1-.3*np.abs(q)); return np.stack([x,y,z],-1)
    cpt=lambda P,N,A,B:over(over(over(np.broadcast_to(rgb('c82440'),P.shape),np.abs(((A*5+.5)%1)-.5)>.30,rgb('981838')),(B>.10)&(B<.14),rgb('ffc830')),B<.10,mix('fff4e4','241430',((A*13)%1<.22)*(B>.03)*1.)); cb=['c2','c2','c1','c1','chest','chest']; cv=[0,.2,.4,.65,.9,1]; q=m.surf(cp,12,5,cpt,(64,40),bones=cb,sym=False,rows=cv); m.surf(cp,12,5,None,(64,40),bones=cb,sym=False,share=q,flip=True,rows=cv)
    tail=lambda t,k=1,h=0:{'t1':(h,14*k*S(t),0),'t2':(0,18*k*S(t,-.2),0),'t3':(0,22*k*S(t,-.4),0)}; bob=lambda t,a,p=0:a*S(t,p)
    m.anim('idle',30,lambda t:{'':((0,0,2.5*S(t)),(.03*S(t),-.03+.03*C(2*t),0)),'chest':(4+3*C(2*t),0,2*S(t)),'head':(-4-3*C(2*t,-.1),10*S(t),-4*S(t)),'jaw':(5+4*C(2*t),0,0),'uL':(6*C(2*t),0,4+4*C(2*t,-.1)),'uR':(6*C(2*t),0,-4-4*C(2*t,-.1)),'dL':(-8-6*C(2*t),0,0),'dR':(-8-6*C(2*t),0,0),'hL':(10*S(2*t),0,0),'hR':(10*S(2*t,.3),0,0),'earL':(9*max(0,S(3*t)),0,0),'earR':(9*max(0,S(3*t,.4)),0,0),'c1':(5+3*S(t),0,0),'c2':(5+4*S(t,-.2),0,0),**tail(t)})
    def walk(t): return {'':((5,7*S(t),7*S(t)),(.06*S(t),.09*abs(C(t)),0)),'legL':((-40*S(t),0,0),(0,.10*max(0,C(t)),0)),'legR':((40*S(t),0,0),(0,.10*max(0,-C(t)),0)),'fL':(24*max(0,-S(t))-26*max(0,C(t)),0,0),'fR':(24*max(0,S(t))-26*max(0,-C(t)),0,0),'chest':(4,-12*S(t),-4*S(t)),'uL':(34*S(t),0,8),'uR':(-34*S(t),0,-8),'dL':(-26-12*S(t),0,0),'dR':(-26+12*S(t),0,0),'head':(-6,6*S(t),-5*S(t)),'jaw':(6+4*C(2*t),0,0),'crown':(0,0,3*S(t)),'c1':(12+4*C(2*t),0,3*S(t)),'c2':(12+8*C(2*t,-.15),0,0),**tail(t,1.3)}
    m.anim('walk',18,walk)
    m.anim('jump',8,lambda t:{'':((-6,0,0),(0,.05,0)),'uL':(-20,0,96),'uR':(-20,0,-96),'dL':(-20,0,30),'dR':(-20,0,-30),'jaw':(30,0,0),'legL':(30,0,8),'legR':(30,0,-8),'fL':(24,0,0),'fR':(24,0,0),'c1':(40+8*S(t),0,0),'c2':(30+8*S(t),0,0),'t1':(-30,0,0)})
    m.anim('throw',16,lambda t:{'':((0,0,0),(0,0,.12*smooth(.35,.6,t))),'chest':(-10*smooth(0,.35,t)+24*smooth(.35,.6,t),-40*smooth(0,.35,t)+78*smooth(.35,.6,t),0),'uR':(-150*smooth(0,.35,t)+110*smooth(.38,.6,t),0,-40),'dR':(-70*smooth(0,.35,t)+60*smooth(.4,.6,t),0,0),'hR':(-30+50*smooth(.45,.6,t),0,0),'head':(0,26*smooth(0,.35,t)-46*smooth(.35,.6,t),0),'jaw':(28*smooth(.3,.5,t),0,0),'uL':(-34*smooth(0,.35,t)+44*smooth(.35,.6,t),0,18),'dL':(-30,0,0),'legR':(18*smooth(.35,.6,t),0,0),'legL':(-14*smooth(.35,.6,t),0,0),'c1':(10+18*smooth(.4,.7,t),0,0)},False)
    m.anim('stomp',10,lambda t:{'':((0,0,0),(0,-.20*(1-t),0)),'chest':(18*(1-t),0,0),'head':(10*(1-t),0,0),'uL':(-10,0,-20+24*(1-t)),'uR':(-10,0,20-24*(1-t)),'legL':(-20*(1-t),0,14*(1-t)),'legR':(-20*(1-t),0,-14*(1-t)),'crown':((0,0,0),(0,.12*sin(t*pi),0))},False)
    m.anim('hurt',10,lambda t:{'':((-12,0,9*S(t)),(0,.08*abs(S(t)),0)),'chest':(-10,8*S(t),0),'head':(-14+8*S(2*t),0,14*S(t)),'jaw':(28,0,0),'uL':(-50,0,80+20*S(2*t)),'uR':(-50,0,-80+20*S(2*t)),'dL':(-40,0,0),'dR':(-40,0,0),'crown':((0,0,18*S(t)),(0,.20+.06*C(2*t),0)),'legL':(-20+14*S(2*t),0,8),'legR':(-20-14*S(2*t),0,-8),'earL':(-20,0,0),'earR':(-20,0,0),'c1':(26,0,0),**tail(2*t,1.6,-20)})
    m.anim('dizzy',30,lambda t:{'':((5*S(t),0,9*C(t)),(.10*C(t),-.06,.06*S(t))),'chest':(12+4*S(t,.1),0,6*C(t,.1)),'head':(4+8*S(t,.2),14*S(t),16*C(t,.2)),'jaw':(12+4*S(2*t),0,0),'uL':(10+10*S(t),0,-12),'uR':(10-10*S(t),0,12),'dL':(8,0,0),'dR':(8,0,0),'legL':(-10*S(t),0,6),'legR':(10*S(t),0,-6),'crown':((10*S(t),0,16*C(t)),(0,.03,0)),'earL':(22,0,14),'earR':(22,0,-14),**tail(t,.6)})
    m.anim('charge',12,lambda t:{'':((26,0,4*S(t)),(0,.10*abs(C(t))-.06,0)),'chest':(12,10*S(t),0),'head':(-26,-6*S(t),0),'legL':((-58*S(t),0,0),(0,.16*max(0,C(t)),0)),'legR':((58*S(t),0,0),(0,.16*max(0,-C(t)),0)),'fL':(34*max(0,-S(t)),0,0),'fR':(34*max(0,S(t)),0,0),'uL':(-50+44*S(t),0,16),'uR':(-50-44*S(t),0,-16),'dL':(-50,0,0),'dR':(-50,0,0),'jaw':(26+6*C(2*t),0,0),'earL':(-34,0,0),'earR':(-34,0,0),'c1':(48+8*S(2*t),0,0),'c2':(22+14*S(2*t,-.2),0,0),**tail(2*t,1.,-24)})
    m.anim('roar',30,lambda t:(lambda k,q:{'':((-10*k,0,0),(0,.04*k,0)),'chest':(16*(1-k)-14*k,0,2*q),'head':(14*(1-k)-26*k+2*q,6*q,0),'jaw':(6+27*k+3*q,0,0),'uL':(-20*k,0,70*k-14*(1-k)),'uR':(-20*k,0,-70*k+14*(1-k)),'dL':(-60*k,0,0),'dR':(-60*k,0,0),'hL':(-30*k,0,0),'hR':(-30*k,0,0),'earL':(-20*k+4*q,0,0),'earR':(-20*k-4*q,0,0),'crown':((0,0,3*q*k),(0,.05*k*abs(q),0)),'c1':(16*k+5*q,0,0),'c2':(12*k+6*q,0,0),**tail(2*t,1.2,-12*k)})(smooth(.10,.32,t)*(1-smooth(.82,1,t)),S(8*t)))
    m.anim('fall',26,lambda t:(lambda k,b:{'':((-86*k,0,0),(0,-.10*k+.5*sin(min(1,t/.5)*pi)*(t<.5)+b,-.5*k)),'chest':(8*k,0,0),'head':(-10+16*k,0,18*k),'jaw':(28,0,0),'uL':(-60*(1-k),0,86),'uR':(-60*(1-k),0,-86),'dL':(-16,0,0),'dR':(-16,0,0),'legL':(-40*k,0,16*k),'legR':(-28*k,0,-16*k),'crown':((0,0,40*k),(.1*k,.30*sin(min(1,t/.6)*pi),0)),'c1':(-6*k,0,0)})(smooth(.15,.55,t),.10*abs(sin((t-.55)/.45*2*pi))*(1-t)*(t>.55)),False)
    m.anim('laugh',14,lambda t:{'':((-6,0,0),(0,.05*abs(S(2*t)),0)),'chest':(-8+6*S(2*t),0,0),'head':(-20+7*S(2*t,.1),0,4*S(t)),'jaw':(18+9*S(2*t),0,0),'uL':(-30,0,-24),'uR':(-30,0,24),'dL':(-76,0,-20),'dR':(-76,0,20),'crown':((0,0,0),(0,.05*abs(S(2*t,.1)),0)),'c1':(6+5*S(2*t),0,0),**tail(t,1.5)})
    m.anim('crash',10,lambda t:{'':((-30*sin(t*pi)-4*t,0,8*t),(0,.24*sin(t*pi),-.35*t)),'chest':(-14*(1-t)+10*t,0,0),'head':(-30*(1-t)+14*t,0,14*t),'jaw':(28-10*t,0,0),'uL':(-80*(1-t),0,60*(1-t)-10*t),'uR':(-80*(1-t),0,-60*(1-t)+10*t),'legL':(-40*(1-t),0,6),'legR':(-30*(1-t),0,-6),'crown':((20*(1-t),0,16*t),(0,.40*sin(t*pi),0)),'c1':(-6,0,0),'t1':(-20*(1-t),0,0)},False)
    m.anim('paw',14,lambda t:{'':((18,0,0),(0,-.08+.02*S(2*t),-.08)),'chest':(16,0,3*S(t)),'head':(-22+4*S(2*t),0,0),'jaw':(10+8*S(2*t),0,0),'legR':((-26+44*t if t<.7 else 5-31*(t-.7)/.3,0,0),(0,.16*(t>.7)*sin((t-.7)/.3*pi),0)),'fR':(20*(t<.7),0,0),'legL':(10,0,4),'uL':(-24,0,34),'uR':(-24,0,-34),'dL':(-60,0,0),'dR':(-60,0,0),'earL':(-30,0,0),'earR':(-30,0,0),'c1':(22+3*S(2*t),0,0),'c2':(16,0,0),**tail(2*t,1.,-16)}); return m
