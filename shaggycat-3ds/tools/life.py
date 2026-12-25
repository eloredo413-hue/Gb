"""How everybody moves who is in Shaggy's way: whole bodies that breathe, squash and stretch, heads that look about, tails, ears and feelers that come after. They take the place of the DS moves of the same names.
lively(m, name) changes the moves of a model; the order stays, a new move goes in before 'ko', which is always the last."""
import numpy as np
from scipy.interpolate import PchipInterpolator
pi=np.pi; S=lambda t,p=0:np.sin(2*pi*(t+p)); C=lambda t,p=0:np.cos(2*pi*(t+p)); up=lambda x:max(0.,x)
def sm(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def blip(t,c,w): return np.exp(-(((t-c+.5)%1-.5)/w)**2)                      # something short at c, once a round
def track(K,loop=True):
    """soft curve through (time, value or tuple)"""
    t=np.array([k[0] for k in K],float); V=np.array([np.ravel(k[1]) for k in K],float)
    if loop: t=np.concatenate([t-1,t,t+1]); V=np.concatenate([V]*3)
    f=PchipInterpolator(t,V); return lambda x:f(x)
def sq(k):      # squash and stretch: k > 0 taller. what is taller is thinner
    return (1-.5*k,1+k,1-.5*k)
def mouse():
    def walk(t):      # it scurries: two hops a round, nose down and sniffing, the tail in waves behind
        h=abs(S(t)); d={'':((5-9*C(2*t,.08),0,6*S(t)),(0,.055*h,0)),'body':((0,7*S(t,.1),0),(0,0,0),(1-.05*C(2*t),1+.06*C(2*t,.02),1+.07*S(2*t))),'head':(-7+11*C(2*t,.2),-6*S(t,.1),-5*S(t)),'earL':(-14+16*S(2*t,-.1),0,5*S(t)),'earR':(-14+16*S(2*t,-.16),0,5*S(t)),'t1':(12+10*C(2*t),30*S(t,-.08),0),'t2':(-14+16*C(2*t,-.12),42*S(t,-.24),0)}
        for n,p in(('fL',0),('fR',.42),('hL',.5),('hR',.92)): d[n]=((-46*S(t,p),0,0),(0,.075*up(C(t,p)),.10*S(t,p)+(.02 if n[0]=='f' else -.03)))
        return d
    def idle(t):
        q=blip(t,.3,.07)+blip(t,.62,.05); return {'':((-4*q,0,0),(0,0,0)),'body':((0,0,2*S(t)),(0,0,0),sq(.035*S(2*t))),'head':(4*S(8*t)*(.3+q)-10*q,20*sm(.25,.32,t)*(1-sm(.5,.58,t))-22*sm(.6,.66,t)*(1-sm(.88,.95,t)),4*S(t)),'earL':(-16*blip(t,.45,.02)+6*S(2*t),0,-18*blip(t,.47,.015)),'earR':(-16*blip(t,.78,.02),0,18*blip(t,.80,.015)),'t1':(6*S(2*t),26*S(t),0),'t2':(10*S(2*t,-.1),38*S(t,-.18),0)}
    return dict(walk=(12,walk,True,3),idle=(66,idle,True,2))
def crow():
    def fly(t):      # a quick stroke down, slow up with folded tips; the body is lifted by every stroke, the head stays calm
        a=track([(0,48),(.18,30),(.42,-38),(.52,-40),(.74,6),(.9,40)]); w=float(a(t)[0]); f=float(track([(0,-8),(.2,-26),(.42,8),(.6,58),(.8,46),(.94,8)])(t)[0]); b=S(t,-.24)
        return {'':((-6+7*S(t,.05),0,3*S(t,.2)),(0,-.10*b,0)),'body':((0,0,0),(0,0,0),(1,1+.04*b,1-.03*b)),'wL':(8*S(t,.2),-10*S(t,.1),w),'wR':(8*S(t,.2),10*S(t,.1),-w),'vL':(0,0,f),'vR':(0,0,-f),'head':(6-8*S(t,.02),0,-3*S(t,.2)),'jaw':(16*blip(t,.45,.12),0,0),'tail':(12+15*S(t,.25),0,8*S(t,.1))}
    return dict(fly=(12,fly,True,3))
def robo():
    def roll(t):      # its motor shakes it, it rocks over its wheels, the feeler whips after
        return {'':((3*S(t),0,3.5*S(t,.25)),(0,.022*abs(S(2*t)),0)),'body':((0,3*S(t),0),(0,.010*S(6*t),0),(1+.02*S(2*t),1-.03*S(2*t),1+.02*S(2*t))),'ant':(22*S(t,-.12)+6*S(5*t),0,20*S(t,.13)),'wL':(720*t,0,0),'wR':(720*t,0,0),'br':(1440*t,0,0)}
    return dict(roll=(16,roll,True,2))
def spider():
    L=(('L',1),('R',-1))
    def hang(t):      # it sways on its thread, pulls its legs up and lets them go again, one after the other
        k=.5-.5*C(t); return {'':((6*S(t),14*S(t,.1),5*S(t,.3)),(0,.05*S(2*t),0)),'body':((0,0,0),(0,0,0),sq(.05*S(2*t))),'ab':(12*S(t,-.12),0,0),**{f'a{i}{s}':(0,(12*S(t,i*.21))*q,(22*S(t,i*.19)+16*k)*q) for i in range(4) for s,q in L},**{f'b{i}{s}':(0,0,(-24*S(t,i*.19+.12)-18*k)*q) for i in range(4) for s,q in L}}
    def walk(t):
        def leg(i,s): p=(i%2)*.5+(0 if s=='L' else .5); return S(t,p),up(C(t,p))
        d={'':((3*S(2*t),4*S(t),4*S(t)),(0,.045*abs(S(2*t)),0)),'body':((0,0,0),(0,0,0),sq(.05*C(2*t))),'ab':(9*S(2*t,-.15),0,6*S(t,-.1))}
        for i in range(4):
            for s,q in L: a,h=leg(i,s); d[f'a{i}{s}']=(0,28*a*q,24*h*q); d[f'b{i}{s}']=(0,0,-20*h*q)
        return d
    return dict(hang=(44,hang,True,2),walk=(12,walk,True,3))
def dog():
    def sit(t):      # panting with his whole chest; he cocks his head, an ear flicks, the tail beats the floor
        p=S(6*t); ck=16*sm(.34,.40,t)*(1-sm(.60,.66,t))-12*sm(.72,.77,t)*(1-sm(.93,.98,t)); lk=14*sm(.05,.12,t)*(1-sm(.26,.33,t))
        return {'':((-30+.8*p,0,0),(0,-.065+.006*p,.05)),'body':((0,0,0),(0,0,0),(1+.022*p,1,1+.030*p)),'head':(30+3*p+2*S(t),lk+4*S(t,.2),ck),'fuL':(24-.8*p,0,0),'fuR':(24-.8*p,0,0),'huL':(-62,0,14),'huR':(-62,0,-14),'hdL':(96,0,0),'hdR':(96,0,0),'t1':(24,38*S(4*t),0),'t2':(0,30*S(4*t,-.14),0),'jaw':(12+8*p,0,0),'earL':(4*p,0,-26*blip(t,.5,.012)+16*blip(t,.52,.012)),'earR':(4*p,0,24*blip(t,.83,.012)-14*blip(t,.85,.012))}
    def run(t):      # a real gallop: he gathers, flings himself forward, flies, and comes down on his front paws
        g,h=C(t),S(t); d={'':((13*h,0,2.5*S(t,.1)),(0,.02+.11*abs(h),.05*g)),'body':((0,0,0),(0,0,0),(1+.05*g,1+.05*g,1-.11*g)),'head':(-14*h+6*g,0,-2.5*S(t,.1)),'jaw':(20+9*S(2*t),0,0),'earL':(-34+26*S(t,-.2),0,10*g),'earR':(-34+26*S(t,-.26),0,-10*g),'t1':(-26+24*S(t,.4),14*S(2*t),0),'t2':(20*S(t,.25),12*S(2*t,-.1),0)}
        for n,p,a,b in(('fuL',0,-14,-52),('fuR',-.09,-14,-52),('huL',.02,14,50),('huR',-.07,14,50)): d[n]=(a+b*C(t,p),0,2 if n[2]=='L' else -2)
        for n,p in(('fdL',0),('fdR',-.09)): d[n]=(74*up(-S(t,p)),0,0)
        for n,p in(('hdL',.02),('hdR',-.07)): d[n]=(62*up(S(t,p)),0,0)
        return d
    def stand(t):
        p=S(4*t); q=sm(.3,.36,t)*(1-sm(.6,.66,t)); return {'':((0,0,1.5*S(t)),(0,.008*p,0)),'body':((0,0,0),(0,0,0),(1+.02*p,1,1+.025*p)),'head':(4*S(2*t)-8*q,18*q-10*sm(.7,.75,t)*(1-sm(.92,.97,t)),12*q),'t1':(6,36*S(3*t),0),'t2':(0,28*S(3*t,-.14),0),'jaw':(10+8*p,0,0),'earL':(5*p,0,-22*blip(t,.2,.015)),'earR':(5*p,0,22*blip(t,.68,.015))}
    def walk(t):      # one paw after the other, a spring in every step, nose low and busy
        def leg(p): return -32*S(t,p),46*up(C(t,p))
        a,b,c,d=leg(0),leg(.5),leg(.75),leg(.25)
        return {'':((2.5*S(2*t),0,3.5*S(t)),(0,.030*C(2*t),0)),'body':((0,5*S(t),0),(0,0,0),sq(.03*C(2*t,.05))),'fuL':(a[0],0,0),'fdL':(a[1],0,0),'fuR':(b[0],0,0),'fdR':(b[1],0,0),'huL':(c[0],0,0),'hdL':(c[1]*.85,0,0),'huR':(d[0],0,0),'hdR':(d[1]*.85,0,0),'head':(9+7*S(2*t,.1),10*S(t),4*S(t,.2)),'jaw':(12+8*S(2*t),0,0),'earL':(-6+18*S(2*t,.1),0,6*S(t)),'earR':(-6+18*S(2*t,.1),0,6*S(t)),'t1':(6,38*S(2*t),0),'t2':(0,30*S(2*t,-.15),0)}
    def dizzy(t):      # down flat like a rug with all paws out; he pushes himself up, sits there while his head goes round and round, and shakes it off at the end
        fl=1-sm(.26,.40,t); imp=np.exp(-(t/.05)**2); up_=1-fl; k=up_*(1-sm(.80,.87,t)); w=2*pi*(t-.36)*4.2; sh=sm(.82,.88,t)*(1-sm(.96,1.,t)); tw=blip(t,.10,.012)+blip(t,.18,.012); push=np.exp(-((t-.33)/.05)**2)
        return {'':((-30*up_+10*push,0,(9*np.sin(w-.8))*k),(0,-.345*fl-.05*imp-.065*up_,.05*up_)),'body':((0,0,0),(0,0,0),(1+.26*imp,1-.30*imp,1+.16*imp)),
            'head':(4*fl+30*up_+15*np.cos(w)*k-10*push,30*np.sin(26*t*pi)*sh,19*np.sin(w)*k+12*fl),'jaw':(16+8*S(3*t),0,0),'fuL':(-78*fl+24*up_,-24*fl,0),'fuR':(-78*fl+24*up_,24*fl,0),'fdL':(56*fl,0,0),'fdR':(56*fl,0,0),'huL':(66*fl-62*up_,26*fl,14*up_),'huR':(66*fl-62*up_,-26*fl,-14*up_),'hdL':(-50*fl+96*up_,0,0),'hdR':(-50*fl+96*up_,0,0),
            't1':(-26*fl+24*up_-30*tw,14*np.sin(w)*k,0),'t2':(-20*fl-20*tw,18*np.sin(w-.6)*k,0),'earL':(-6*fl+12*np.cos(w-.7)*k,0,30*fl+14*np.sin(w)*k+40*np.sin(26*t*pi+1)*sh),'earR':(-6*fl+12*np.cos(w-.7)*k,0,-30*fl+14*np.sin(w)*k+40*np.sin(26*t*pi+1)*sh)}
    def mad(t):      # stiff legs, hackles up, two barks
        b=blip(t,.25,.07)+blip(t,.72,.07); r=S(6*t); return {'':((-7*b,0,2.5*r),(0,.05*b,-.03*b)),'body':((0,0,0),(0,0,0),(1.05,1.06+.05*b,.98)),'head':(14-30*b,3*r,0),'jaw':(6+34*b,0,0),'fuL':(-12*b,0,5),'fuR':(-12*b,0,-5),'huL':(8,0,5),'huR':(8,0,-5),'earL':(-30,0,-14),'earR':(-30,0,14),'t1':(-34,8*r,0),'t2':(-20,10*r,0)}
    return dict(sit=(60,sit,True,2),run=(12,run,True,3),stand=(48,stand,True,2),walk=(18,walk,True,2),dizzy=(56,dizzy,False,2),mad=(24,mad,True,2))
def crab():
    def walk(t):      # sideways: it rocks from one row of legs to the other, claws up and clapping
        d={'':((3*S(2*t),6*S(t),9*S(t)),(.02*S(t),.045*abs(S(t)),0)),'body':((0,0,0),(0,0,0),sq(.05*C(2*t))),'cL':(10*S(t,.1),-8*S(t),16*S(t,.05)+6),'cR':(10*S(t,.35),-8*S(t),16*S(t,.05)-6),'kL':(0,0,24*up(S(2*t))**.6-4),'kR':(0,0,-24*up(S(2*t,.5))**.6+4)}
        for i in range(3):
            for s,q in(('L',1),('R',-1)): p=i*.33+(0 if q>0 else .5); d[f'l{i}{s}']=(0,28*S(t,p),24*up(C(t,p))*q)
        return d
    return dict(walk=(14,walk,True,3))
def puffer():
    def swim(t):      # it breathes itself round and thin again, and rows with its small fins
        b=.075*S(t); return {'':((5*S(t,.3),6*S(t,.1),6*S(t)),(0,.045*S(t,.05),0)),'body':((0,0,0),(0,0,0),(1+b,1+b,1+b*.6)),'fL':(18*S(3*t,.2),46*S(3*t),0),'fR':(18*S(3*t,.2),-46*S(3*t),0),'tail':(0,44*S(2*t),0)}
    return dict(swim=(24,swim,True,2))
def frog():
    def sit(t):      # the throat goes, he shifts his weight, looks round, and lifts a hand
        th=S(5*t); lk=22*sm(.22,.27,t)*(1-sm(.46,.51,t))-20*sm(.60,.65,t)*(1-sm(.86,.92,t)); hand=blip(t,.36,.05); cro=sm(.70,.73,t)*(1-sm(.80,.84,t))
        return {'':((-3*cro,0,2.5*S(t)),(0,0,0)),'body':((-1.5*th,0,0),(0,.012*S(t)+.02*cro,0),(1+.020*th+.05*cro,1+.020*th+.06*cro,1+.015*th)),'head':(4*S(t)+5*th*cro-12*cro,lk,-lk*.35+2*S(2*t)),'aL':(-4*S(t)-26*hand,0,10*hand),'aR':(-4*S(t),0,-3*S(t)),'uL':(3*S(t),0,-3*S(t)),'uR':(3*S(t),0,-3*S(t)),'dL':(0,0,0),'dR':(0,0,0)}
    K=[(0,dict(r=24,y=-.04,k=-.20,h=-20,a=20,u=-10,d=-6)),(.10,dict(r=-42,y=.04,k=.22,h=20,a=48,u=148,d=-100)),(.32,dict(r=-24,y=.05,k=.16,h=12,a=-42,u=160,d=-92)),(.54,dict(r=-4,y=.05,k=-.02,h=6,a=-14,u=70,d=-40)),(.78,dict(r=14,y=.04,k=.06,h=-8,a=44,u=4,d=-4)),(1,dict(r=16,y=.02,k=.08,h=-12,a=30,u=-6,d=4))]
    f=track([(t,[v[q] for q in 'ry']+[v[q] for q in 'khaud']) for t,v in K],False)
    def leap(t):      # gathered, then one long line from hands to toes, legs drawn up under him, hands out for the ground
        r,y,k,h,a,u,d=f(t); w=4*np.sin(t*9); return {'':((r,0,w),(0,y,0)),'body':((0,0,0),(0,0,0),(1-.4*k,1-.15*k,1+k)),'head':(h,0,-w),'aL':(-a,0,16),'aR':(-a,0,-16),'uL':(u,0,-12),'uR':(u,0,12),'dL':(d,0,0),'dR':(d,0,0)}
    return dict(sit=(96,sit,True,2),leap=(24,leap,False,2))
def bat():
    def fly(t):      # the wings scoop: down wide, up folded; body and ears bob after every stroke
        w=float(track([(0,52),(.16,38),(.44,-46),(.54,-44),(.78,14),(.92,46)])(t)[0]); f=float(track([(0,-14),(.2,-34),(.44,12),(.62,66),(.82,44),(.95,0)])(t)[0]); b=S(t,-.24)
        return {'':((8+8*S(t,.1),0,4*S(t,.3)),(0,-.12*b,0)),'body':((0,0,0),(0,0,0),sq(.06*b)),'wL':(10*S(t,.2),14*S(t,.1),w),'wR':(10*S(t,.2),-14*S(t,.1),-w),'vL':(0,0,f),'vR':(0,0,-f),'earL':(18*S(t,.2),0,8*b),'earR':(18*S(t,.2),0,-8*b)}
    def hang(t):      # asleep, wrapped in his wings: he breathes, sways, and an ear twitches
        b=S(2*t); q=blip(t,.55,.03); return {'body':(5*S(t),0,180+4*S(t,.2)),'wL':(0,-62-5*b-14*q,-14-4*b),'wR':(0,62+5*b+14*q,14+4*b),'vL':(0,-74,0),'vR':(0,74,0),'earL':(8*S(t)-30*blip(t,.3,.02),0,0),'earR':(8*S(t)-30*blip(t,.72,.02),0,0)}
    return dict(fly=(10,fly,True,3),hang=(60,hang,True,2))
ALL=dict(mouse=mouse,crow=crow,robo=robo,spider=spider,dog=dog,crab=crab,puffer=puffer,frog=frog,bat=bat)
def lively(m,n):
    if n not in ALL: return m
    m.anims=list(m.anims); m.rate=dict(m.rate)
    for a,(k,f,loop,rate) in ALL[n]().items():
        N=[x[0] for x in m.anims]; m.anim(a,k*rate,f,loop); q=m.anims.pop(); m.rate[a]=rate
        if a in N: m.anims[N.index(a)]=q
        else: m.anims.insert(len(m.anims)-(m.anims[-1][0]=='ko'),q)
    return m
