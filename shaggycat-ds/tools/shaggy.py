"""Shaggy, a tuxedo cat."""
from kit import *
F0,F1,F2=rgb('2c2854'),rgb('3b3868'),rgb('56558e'); W0,W1=rgb('c4cef0'),rgb('ffffff'); PK,PK2=rgb('f08098'),rgb('c04870'); K=rgb('08040e')
sin,cos=np.sin,np.cos
def strokes(A,B,nu,nv,th=.7,s=0,ln=.75):
    cu=np.floor(A*nu); cv=B*nv+hash2(cu,0*cu,s+7)*9; return (hash2(cu,np.floor(cv),s)>th)&((cv%1)<ln)
def fur(P,N,A,B,nu=44,nv=9,a=F1,hi=F2,lo=F0,th=.8):
    c=np.broadcast_to(a,P.shape).copy(); c[strokes(A,B,nu,nv,th,1)]=hi; c[strokes(A,B,nu,nv,th,2)]=lo; c[N[...,1]<-.55]=lo; return c
def white(P,N,A,B,nu=40,nv=8):
    c=np.broadcast_to(W1,P.shape).copy(); c[strokes(A,B,nu,nv,.86,3)]=W0; return c
def over(c,m,d): return np.where(m[...,None],d,c)
HC=V(0,1.03,.44)
def headf(u,v):
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a)
    wide=1+.13*np.exp(-((y+.28)/.34)**2)-.06*smooth(.3,1,y); tuft=.05*np.exp(-((np.abs(x)-.86)/.16)**2-((y+.42)/.2)**2); muz=np.exp(-(x/.44)**2-((y+.36)/.27)**2)*smooth(0,.7,z)
    return HC+np.stack([x*.415*wide+np.sign(x)*tuft,y*.335-tuft*.7,z*np.where(z>0,.325,.31)+.125*muz],-1)
def headpaint(P,N,A,B):
    q=P-HC; x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]; c=fur(P,N,A,B,44,8,th=.88); j=.018*(hash2(np.floor(B*60),0*A.astype(int),5)-.5)
    blaze=.018+.15*smooth(.03,-.12,y)+.05*smooth(.1,-.02,y)+j; c=over(c,(z>.08)&(x<blaze)&(y<.17),white(P,N,A,B)); c=over(c,(z>-.02)&(y<-.17+.25*smooth(.15,.36,x))&(x<.33),white(P,N,A,B))
    m=(z>.2)&(np.abs(y+.155+.25*np.maximum(0,.05-x)-.9*np.maximum(0,x-.055)**1.3)<.0095)&(x<.12); c=over(c,m,K); c=over(c,(z>.2)&(x<.008)&(y<-.12)&(y>-.17),K)
    for dx,dy in((.10,-.10),(.125,-.125),(.09,-.135)): c=over(c,(z>.1)&((x-dx)**2+(y-dy)**2<.0085**2),rgb('8890b8'))
    return c
EYES=('open','half','shut','happy','ouch')
def eyepaint(state):
    def f(P,N,A,B):
        c=headpaint(P,N,A,B); a=A*360; l=(B-.5)*180; ex=(a-31)/16.5; ey=(l-4)/21.5; ex=ex-.10*ey; r=np.hypot(ex,ey)
        if state in('open','half'):
            c=over(c,r<1.06,K); i=r<.86; c=over(c,i,rgb('c8ec48')); c=over(c,i&(ey>.42),rgb('78b030')); c=over(c,i&(ey<-.35),rgb('f0ff90')); c=over(c,np.hypot(ex/.56,ey/.74)<1,K); c=over(c,np.hypot((ex+.16)/.26,(ey-.36)/.26)<1,W1); c=over(c,np.hypot((ex-.2)/.11,(ey+.34)/.13)<1,W1)
            if state=='half': c=over(c,(r<1.1)&(ey>.02+.12*ex),F1); c=over(c,(r<1.06)&(np.abs(ey-.02-.12*ex)<.10),K)
        elif state=='shut': c=over(c,(np.abs(ey+.30-.42*ex*ex)<.13)&(np.abs(ex)<1),rgb('c8d0f0'))
        elif state=='happy': c=over(c,(np.abs(ey-.30+.62*ex*ex)<.15)&(np.abs(ex)<1),rgb('e0ff70'))
        else: c=over(c,(np.abs(np.abs(ey)-.42*(1.0-ex)*.9)<.14)&(np.abs(ex)<.95),W1)
        return c
    return f
def cat(at):
    J=dict(root=(None,(0,.56,-.05)),hip=('root',(0,.56,-.16)),chest=('root',(0,.57,.06)),head=('chest',(0,.76,.34)),earL=('head',(.20,1.27,.40)),earR=('head',(-.20,1.27,.40)))
    for s,x in(('L',1),('R',-1)): J.update({'fu'+s:('chest',(.14*x,.50,.24)),'fd'+s:('fu'+s,(.16*x,.25,.25)),'hu'+s:('hip',(.14*x,.48,-.28)),'hd'+s:('hu'+s,(.18*x,.23,-.36))})
    T=[(0,.63,-.48),(0,.67,-.68),(0,.80,-.83),(0,1.0,-.87),(0,1.20,-.80)]
    for i in range(4): J[f't{i+1}']=(f't{i}' if i else 'hip',T[i])
    m=Model(at,J)
    def body(P,N,A,B):
        c=fur(P,N,A,B,48,9,th=.86); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; j=.03*(hash2(np.floor(B*46),0*A.astype(int),4)-.5); return over(c,((z>.02)&(x<.05+.6*np.maximum(0,z-.02)+j)&(N[...,1]<.25)&(y<.66))|((np.abs(z+.08)<.36)&(N[...,1]<-.22+4*j)&(x<.15+j)),white(P,N,A,B))
    m.surf(limb([(0,.57,-.55),(0,.57,-.50),(0,.555,-.34),(0,.55,-.10),(0,.575,.14),(0,.64,.32),(0,.74,.42)],[.015,.13,(.225,.215),(.205,.195),(.225,.215),(.19,.205),.12],ref=(0,-1,0)),10,9,body,(40,64),bones=['hip','hip','hip','hip','root','root','chest','chest','chest','chest'])
    m.surf(headf,14,10,headpaint,(72,72),bones='head')
    def ear(P,N,A,B): c=fur(P,N,A,B,20,6); return over(c,(cos(A*2*pi)>.62)&(B<.74)&(B>.06),np.where((B>.42)[...,None],PK,PK2))
    m.surf(limb([(.215,1.20,.42),(.245,1.36,.42),(.285,1.53,.40)],[(.145,.075),(.095,.05),(.008,.008)],ref=(-.15,0,1)),6,3,ear,(24,24),bones='earL',sym=True,twin=True)
    m.surf(ball(HC+V(0,-.085,.405),(.043,.030,.028)),6,3,lambda P,N,A,B:over(np.broadcast_to(PK,P.shape),N[...,1]<-.1,PK2),(8,8),bones='head')
    leg=lambda P,N,A,B:over(fur(P,N,A,B,20,7),P[...,1]<.15+.02*(hash2(np.floor(A*22),0*A.astype(int),6)),white(P,N,A,B,16,6))
    m.surf(limb([(.13,.56,.22),(.15,.42,.24),(.16,.25,.25),(.165,.07,.265)],[(.10,.12),(.095,.105),.072,.066]),7,5,leg,(24,32),bones=['fuL','fuL','fuL','fdL','fdL','fdL'],twin=True)
    def paw(P,N,A,B): c=white(P,N,A,B); q=np.abs(P[...,0]-P[...,0].mean()); return over(c,(N[...,2]>.35)&(P[...,1]<.10)&(np.abs(q-.031)<.0075),rgb('8088b8'))
    m.surf(ball((.168,.075,.30),(.096,.075,.125)),8,4,paw,(24,20),bones='fdL',twin=True)
    m.surf(limb([(.12,.60,-.28),(.16,.45,-.27),(.185,.28,-.35),(.185,.17,-.38),(.18,.06,-.34)],[(.085,.15),(.10,.175),(.075,.10),.06,.062]),7,6,leg,(24,32),bones=['huL','huL','huL','huL','hdL','hdL','hdL'],twin=True)
    m.surf(ball((.18,.07,-.27),(.092,.07,.135)),8,4,paw,(24,20),bones='hdL',twin=True)
    m.surf(limb(T+[(0,1.27,-.74)],[.085,.085,.088,.092,.08,.012],ref=(1,0,0)),7,10,lambda P,N,A,B:fur(P,N,A,B,20,14),(24,40),bones=['t1','t1','t1','t2','t2','t3','t3','t4','t4','t4','t4'])
    for e in EYES:
        m.cur=e; g=lambda u,v:HC+(headf(u,v)-HC)*1.012; m.surf(g,3,4,eyepaint(e),(40,40),bones='head',sym=False,twin=True,cols=np.linspace(.018,.158,4),rows=np.linspace(.36,.70,5))
    anims(m); return m
def anims(m):
    S=lambda t,p=0:sin(2*pi*(t+p)); C=lambda t,p=0:cos(2*pi*(t+p))
    def tail(a,b=0,s=0): return {'t1':(a,s*.5,0),'t2':(b,s,0),'t3':(b,s,0),'t4':(b*1.2,s,0)}
    def idle(t): b=S(t); return {'':((0,0,0),(0,b*.006,0)),'chest':(b*1.5,0,0),'head':(-b*1.5,2*S(t,.2),0),**tail(0,6*S(t),14*S(t,.1)),'earL':(0,0,-6*(np.exp(-((t-.6)/.03)**2))),'earR':(0,0,0)}
    m.anim('idle',32,idle)
    def stepleg(t,am,lift): 
        t%=1; a=am*(1-4*t) if t<.5 else am*(-1+4*(t-.5)); u=0 if t<.5 else sin((t-.5)*2*pi); return -a,u*lift
    def walk(t):
        d={}
        for n,ph,k in(('fuL',.5,-1),('fuR',0,-1),('huL',0,1),('huR',.5,1)): a,u=stepleg(t+ph,24,46); d[n]=(a-u*.35*(1 if k<0 else .2),0,0); d[n.replace('u','d',1) if 0 else n[0]+'d'+n[2]]=(u if k<0 else u*.9-0,0,0)
        return {'':((0,0,0),(0,.012*S(2*t),0)),'hip':(0,0,3*S(t)),'chest':(0,0,-3*S(t)),'head':(2*S(2*t),0,2*S(t)),**d,**tail(-6,4,16*S(t,.2))}
    m.anim('walk',16,walk)
    def run(t):
        g=C(t); h=S(t); d={'fuL':(-g*52+4,0,0),'fuR':(-C(t,-.07)*52+4,0,0),'fdL':(max(0,-S(t,.02))*75,0,0),'fdR':(max(0,-S(t,-.05))*75,0,0),'huL':(g*50-6,0,0),'huR':(C(t,-.07)*50-6,0,0),'hdL':(max(0,h)*62,0,0),'hdR':(max(0,S(t,-.07))*62,0,0)}
        return {'':((5*h,0,0),(0,.05*abs(h)-.02,0)),'hip':(-g*13,0,0),'chest':(g*11,0,0),'head':(-g*8-4-4*h,0,0),**d,'earL':(-32,0,0),'earR':(-32,0,0),**tail(-34,-12+9*h,5*S(t,.2))}
    m.anim('run',14,run)
    def jump(t): k=smooth(0,.6,t); return {'':((-20*k,0,0),(0,0,0)),'fuL':(-78*k,0,6),'fuR':(-62*k,0,-6),'fdL':(38*k,0,0),'fdR':(46*k,0,0),'huL':(52*k,0,0),'huR':(38*k,0,0),'hdL':(12*k,0,0),'hdR':(34*k,0,0),'head':(10*k,0,0),'earL':(-22*k,0,0),'earR':(-22*k,0,0),**tail(-30*k,-14*k)}
    m.anim('jump',6,jump,False)
    def fall(t): b=S(t); return {'':((12,0,0),(0,0,0)),'fuL':(-52+4*b,0,22),'fuR':(-46-4*b,0,-22),'fdL':(22,0,0),'fdR':(28,0,0),'huL':(-26,0,14),'huR':(-18,0,-14),'hdL':(30,0,0),'hdR':(38,0,0),'head':(-8,0,0),'earL':(14,0,10),'earR':(14,0,-10),**tail(26+5*b,12)}
    m.anim('fall',8,fall)
    def flip(t): return {'root':((-360*t,0,0),(0,.08,0)),'hip':(-22,0,0),'chest':(26,0,0),'head':(26,0,0),'fuL':(-62,0,0),'fuR':(-62,0,0),'fdL':(84,0,0),'fdR':(84,0,0),'huL':(-58,0,0),'huR':(-58,0,0),'hdL':(80,0,0),'hdR':(80,0,0),**tail(40,34)}
    m.anim('flip',12,flip)
    def swipe(t): a=smooth(0,.3,t)-smooth(.7,1,t); w=-1+2*smooth(.12,.5,t); return {'':((-24*a,-26*w*a,0),(0,.02,0)),'chest':(-6*a,-12*w*a,0),'head':(18*a,10*w*a,0),'fuL':(-14*a,0,0),'fuR':(-104*a,30*w*a,0),'fdR':(6*a,0,0),'huL':(20*a,0,0),'huR':(26*a,0,0),'earL':(-24*a,0,0),'earR':(-24*a,0,0),**tail(-10*a,10*a,-24*w*a)}
    m.anim('swipe',10,swipe,False)
    def pounce(t): return {'root':((78,0,0),(0,.10,0)),'hip':(-20,0,0),'chest':(8,0,0),'head':(-62,0,0),'fuL':(-86,0,8),'fuR':(-86,0,-8),'fdL':(10,0,0),'fdR':(10,0,0),'huL':(46,0,10),'huR':(46,0,-10),'hdL':(20,0,0),'hdR':(20,0,0),'earL':(-34,0,0),'earR':(-34,0,0),**tail(14+6*S(t),16)}
    m.anim('pounce',6,pounce)
    def hurt(t): b=S(t); return {'root':((-26,0,8*b),(0,.05,0)),'head':(22,0,10*b),'fuL':(-70,0,40),'fuR':(-70,0,-40),'huL':(-40,0,30),'huR':(-40,0,-30),'earL':(-30,0,26),'earR':(-30,0,-26),**tail(-20,-20,30*b)}
    m.anim('hurt',8,hurt)
    def dead(t): k=smooth(0,1,t); return {'root':((0,0,88*k),(0,-.36*k,0)),'head':(8*k,0,-14*k),'fuL':(-40*k,0,0),'fuR':(-22*k,0,-14*k),'huL':(34*k,0,0),'huR':(20*k,0,-14*k),**tail(-40*k,-10*k)}
    m.anim('dead',10,dead,False)
    def skid(t): b=S(t); return {'':((-14,0,0),(0,-.06,-.04)),'fuL':(-44,0,8),'fuR':(-38,0,-8),'huL':(-34,0,8),'huR':(-28,0,-8),'hdL':(20,0,0),'hdR':(20,0,0),'head':(12,0,3*b),'earL':(20,0,0),'earR':(20,0,0),**tail(24,10,8*b)}
    m.anim('skid',4,skid)
    def wall(t): b=S(t); return {'':((-74,0,0),(0,.10,.10)),'hip':(6,0,0),'head':(52,0,0),'fuL':(-88+4*b,0,16),'fuR':(-104-4*b,0,-16),'fdL':(16,0,0),'fdR':(16,0,0),'huL':(-58,0,18),'huR':(-70,0,-18),'hdL':(66,0,0),'hdR':(66,0,0),**tail(34,18,10*b)}
    m.anim('wall',6,wall)
    def crouch(t): b=S(t); return {'':((2,0,0),(0,-.20,0)),'chest':(8,0,0),'head':(-4,0,0),'fuL':(-66,0,6),'fuR':(-66,0,-6),'fdL':(88,0,0),'fdR':(88,0,0),'huL':(-52,0,10),'huR':(-52,0,-10),'hdL':(74,0,0),'hdR':(74,0,0),**tail(-26,-6,24*b)}
    m.anim('crouch',12,crouch)
    def sit(t): b=S(t); return {'':((-38,0,0),(0,-.17,.05)),'hip':(-14,0,0),'chest':(4,0,0),'head':(36+b,4*S(t,.3),4*S(t,.1)),'fuL':(32,0,2),'fuR':(32,0,-2),'fdL':(6,0,0),'fdR':(6,0,0),'huL':(-38,0,16),'huR':(-38,0,-16),'hdL':(84,0,0),'hdR':(84,0,0),'t1':(-38,20,0),'t2':(-24,42,0),'t3':(-22,42,0),'t4':(-10,36+18*b,0)}
    m.anim('sit',32,sit)
    def sleep(t): b=S(t); return {'':((0,0,0),(0,-.36+.01*b,0)),'chest':(4,0,0,),'head':(24,22,10),'fuL':(-82,0,6),'fuR':(-82,0,-6),'fdL':(94,0,0),'fdR':(94,0,0),'huL':(-66,0,12),'huR':(-66,0,-12),'hdL':(80,0,0),'hdR':(80,0,0),'earL':(8,0,8),'earR':(8,0,-8),'t1':(-22,46,0),'t2':(-24,46,0),'t3':(-24,46,0),'t4':(-20,40,0)}
    m.anim('sleep',32,sleep)
    def win(t): b=abs(S(t)); s=S(t); return {'':((-58,0,8*s),(0,.12+.16*b,.06)),'hip':(-4,0,0),'head':(50,0,-10*s),'fuL':(-92+26*s,0,34),'fuR':(-92-26*s,0,-34),'fdL':(-14,0,0),'fdR':(-14,0,0),'huL':(56-16*b,0,8),'huR':(56-16*b,0,-8),'hdL':(8,0,0),'hdR':(8,0,0),**tail(26,18,30*s)}
    m.anim('win',20,win)
    def swim(t): g=S(t); return {'':((-6,0,3*C(t)),(0,.03*C(t),0)),'head':(-8,0,-3*C(t)),'fuL':(-50+46*g,0,12),'fuR':(-50-46*g,0,-12),'fdL':(34*max(0,C(t)),0,0),'fdR':(34*max(0,-C(t)),0,0),'huL':(26-36*g,0,10),'huR':(26+36*g,0,-10),'hdL':(30*max(0,-C(t)),0,0),'hdR':(30*max(0,C(t)),0,0),'earL':(-12,0,0),'earR':(-12,0,0),**tail(-36,-14,24*S(t,.3))}
    m.anim('swim',18,swim)
    def climb(t): g=S(t); return {'':((-84,0,0),(0,.10,0)),'head':(48,0,0),'fuL':(-80+30*g,0,26),'fuR':(-80-30*g,0,-26),'fdL':(24-20*g,0,0),'fdR':(24+20*g,0,0),'huL':(-46-26*g,0,30),'huR':(-46+26*g,0,-30),'hdL':(60+20*g,0,0),'hdR':(60-20*g,0,0),**tail(40,12,16*g)}
    m.anim('climb',16,climb)
    def hang(t): b=S(t); return {'':((-86,0,0),(0,-.02,-.02)),'head':(40,0,0),'fuL':(-92,0,10),'fuR':(-92,0,-10),'fdL':(-4,0,0),'fdR':(-4,0,0),'huL':(74+10*b,0,4),'huR':(74-10*b,0,-4),'hdL':(20,0,0),'hdR':(20,0,0),**tail(36,10,14*b)}
    m.anim('hang',16,hang)
    def slam(t):
        g=smooth(0,.42,t)*(1-smooth(.55,.95,t)); d=smooth(.55,.95,t)              # gathers himself in the air, then drops on four stiff legs
        return {'root':((-10*g+4*d,0,0),(0,.16*g+.02*d,0)),'hip':(-34*g-6*d,0,0),'chest':(34*g+6*d,0,0),'head':(16*g-16*d,0,0),'fuL':(-76*g-14*d,0,16*d),'fuR':(-76*g-14*d,0,-16*d),'fdL':(96*g+4*d,0,0),'fdR':(96*g+4*d,0,0),'huL':(-46*g+10*d,0,16*d),'huR':(-46*g+10*d,0,-16*d),'hdL':(78*g-6*d,0,0),'hdR':(78*g-6*d,0,0),'earL':(-26*g+14*d,0,14*d),'earR':(-26*g+14*d,0,-14*d),**tail(30*g+16*d,24*g-10*d)}
    def dive(t): return {'':((6,0,0),(0,0,0)),'head':(-10,0,0),'fuL':(-86,0,10),'fuR':(-86,0,-10),'huL':(82,0,8),'huR':(82,0,-8),'hdL':(8,0,0),'hdR':(8,0,0),'earL':(-34,0,0),'earR':(-34,0,0),**tail(-46,-16,8*S(t))}
    m.anim('dive',6,dive); m.anim('slam',12,slam,False)
    def grip(t):                                                               # flat against a trunk or a wall: one front paw and the hind paw across from it reach at a time
        g=S(t); k=C(t); return {'':((-88,0,4*g),(0,0,0)),'hip':(-6,0,-7*g),'chest':(4,0,7*g),'head':(38,0,-4*g),'fuL':(-34-34*g,0,14),'fuR':(-34+34*g,0,-14),'fdL':(16+20*max(0,k),0,0),'fdR':(16+20*max(0,-k),0,0),'huL':(8+32*g,0,16),'huR':(8-32*g,0,-16),'hdL':(20+34*max(0,-k),0,0),'hdR':(20+34*max(0,k),0,0),'earL':(-14,0,0),'earR':(-14,0,0),**tail(46,10,16*g)}
    m.anim('grip',16,grip)
    # three blows, one after another: a leap up with the right paw, the left paw back across, and a whirl on the hind legs with tail and claws out
    def blow(sd):
        a_,b_=('R','L') if sd>0 else ('L','R')
        def f(t):
            w=smooth(0,.14,t)*(1-smooth(.14,.30,t)); up=smooth(0,.18,t)*(1-smooth(.68,1,t)); k=smooth(.14,.36,t); tw=(-.55*w+(-1+2*k)*up)*sd; hop=np.sin(np.clip(t/.62,0,1)*pi)
            return {'':((-46*up+20*k*up,-44*tw,-10*tw),(0,.26*hop,-.10*w+.34*k*up)),'chest':(-6*up,-20*tw,0),'head':(30*up-8*k*up,30*tw,0),'fu'+a_:(-128*up*(1-k)-70*up*k,sd*(-34+92*k)*up,sd*-40*(1-k)*up),'fd'+a_:(-18*up,0,0),'fu'+b_:(-34*up,0,sd*26*up),'fd'+b_:(52*up,0,0),'huL':(34*up-10*hop,0,12*up),'huR':(34*up-10*hop,0,-12*up),'hdL':(14*hop,0,0),'hdR':(14*hop,0,0),'earL':(-30*up,0,0),'earR':(-30*up,0,0),**tail(-26*up,-14*up,46*tw)}
        return f
    m.anim('claw',13,blow(1),False); m.anim('claw2',13,blow(-1),False)
    def whirl(t):
        e=smooth(.06,.70,t); up=smooth(0,.16,t)*(1-smooth(.74,1,t)); hop=np.sin(np.clip(t/.80,0,1)*pi)
        return {'':((-30*up,-380*e+20*smooth(.7,1,t),0),(0,.46*hop,.06*up)),'head':(22*up,-14*up,0),'fuL':(-84*up,0,54*up),'fuR':(-84*up,0,-54*up),'huL':(30*up,0,24*up),'huR':(-46*up,0,-20*up),'hdL':(20*up,0,0),'earL':(-34*up,0,0),'earR':(-34*up,0,0),**tail(-52*up,-14*up,34*up)}
    m.anim('whirl',15,whirl,False)
    def crawl(t):                                                              # on the belly: crouched, each paw planted while the body goes over it, then lifted forward; opposite corners together
        d={}; R=np.radians; q=lambda n:np.array(m.J[n][1],float)
        for n,ph,a0,b0 in(('fuL',0,-66,88),('fuR',.5,-66,88),('huL',.5,-52,74),('huR',0,-52,74)):
            lo=n[0]+'d'+n[2]; l1=np.linalg.norm(q(n)-q(lo)); l2=l1*.95; p=(t+ph)%1
            z=-(l1*np.sin(R(a0))+l2*np.sin(R(a0+b0))); y=-(l1*np.cos(R(a0))+l2*np.cos(R(a0+b0))); A=(l1+l2)*.36
            z+=A*(1-4*p) if p<.5 else A*(-1+2*smooth(.5,1,p)); y+=0 if p<.5 else (l1+l2)*.17*np.sin((p-.5)*2*pi)
            r=min(np.hypot(z,y),(l1+l2)*.985); b=np.arccos(np.clip((r*r-l1*l1-l2*l2)/(2*l1*l2),-1,1)); a=np.arctan2(-z,-y)-np.arctan2(l2*np.sin(b),l1+l2*np.cos(b))
            d[n]=(np.degrees(a),0,(6 if n[0]=='f' else 10)*(1 if n[2]=='L' else -1)); d[lo]=(np.degrees(b),0,0)
        g=C(t); return {'':((2,0,0),(0,-.19+.012*S(2*t),0)),'hip':(0,5*g,3*g),'chest':(8,-6*g,-4*g),'head':(-8+2*S(2*t),3*g,2*g),**d,'earL':(-12,0,0),'earR':(-12,0,0),**tail(-22,-6,26*S(t,.15))}
    m.anim('crawl',16,crawl)
