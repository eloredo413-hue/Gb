"""The worlds behind the stages of the Galaxy S3 version: a storybook country in clear, clean shapes, in three rows (far, mid, near) that move at their own speed. python worlds.py out_dir layer world night [scale] -> png of 512 x 256 dots times scale; goes on at both sides. The floor of the art is at row 200."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../shaggycat-ds/tools/art'))
from scenes import *
import scenes as SC, things as TH
WD=dict(far=[34,64,64,64,44,64],mid=[36,46,46,46,40,46],near=[34,34,34,34,34,34])
T=lambda name_,*a,**k:TH.ALL[name_](*a,**k)
def soft(n,top,low,y0,y1,rough=.9,noise=None,spec=.08,**k): return mat(n,top,rough,spec,grad=(low,y0,y1),noise=noise,**k)
def dome(x,z,rx,h,m,rz=None,y=0): return ball((x,y,z),(rx,h,rz or rx*.55),m,64)
def height(D,f):
    """how high the ground is at a place: the highest of the hills D: (x, z, rx, h)"""
    def g(x,z,W=None):
        y=f(x,z)
        for X,Z,rx,h,*r in D:
            for d in(-W_[0],0,W_[0]): q=1-((x-X-d)/rx)**2-((z-Z)/(r[0] if r else rx*.55))**2; y=max(y,h*math.sqrt(q)-.05) if q>0 else y
        return y
    return g
W_=[0]
def puff(x,y,z,s=1.,c='58c844',d='1f8a3c',seed=1,trunk=1,tall=0):
    """a round tree of a few soft balls"""
    r=R_(seed); m=mat(f'pf{c}{d}',c,.85,.12,noise=(d,1.5/s,.55,3),bump=(6/s,.35)); b=mat('ptr','a86a3c',.85,noise=('6c3c1c',4,.7)); 
    if trunk: lathe([(.30*s,-.4*s),(.19*s,.4*s),(.16*s,1.3*s),(.2*s,2.0*s)],b,(x,y,z),14)
    L=[(0,2.6+tall,0,1.05),(-.85,2.1+tall*.6,.15,.78),(.88,2.15+tall*.6,.1,.80),(.05,1.95+tall*.5,.5,.80),(-.4,2.75+tall,.35,.62),(.5,2.95+tall,.1,.66)]
    for a,b_,e,q in L: ball((x+a*s*r.uniform(.9,1.1),y+b_*s,z+e*s),q*s*r.uniform(.94,1.08),m,28)
def cypress(x,y,z,s=1.,c='2c9c58',d='0f6040'): m=mat(f'cy{c}',c,.85,.1,noise=(d,1.6,.6,3),bump=(6,.4)); lathe([(.02,.2),(.42,.5),(.56,1.2),(.50,2.2),(.30,3.4),(.10,4.3),(.01,4.6)],m,(x,y,z),22,s=s)
def cone(x,y,z,s=1.,sn=1,c='2f9a78',d='145c50'):
    """a fir tree of round skirts, with snow on them"""
    m=mat(f'fir{c}',c,.85,.1,noise=(d,2.,.6,3),bump=(6,.4)); w=mat('fsn','f6fbff',.7,.2); lathe([(.16,-.3),(.13,.6)],mat('ptr','a86a3c',.85),(x,y,z),12,s=s)
    for j,(r0,y0,h) in enumerate(((1.15,.35,1.25),(.92,1.15,1.15),(.68,1.9,1.0),(.42,2.6,.95))):
        lathe([(r0*.7,y0+.06),(r0,y0),(r0*.72,y0+h*.34),(r0*.30,y0+h*.8),(.02,y0+h)],m,(x,y,z),26,s=s)
        if sn: lathe([(r0*.93,y0+h*.12),(r0*.80,y0+h*.33),(r0*.40,y0+h*.80),(.02,y0+h*1.06)],w,(x-.03*s,y+.02*s,z-.02*s),26,s=s)
def windmill(x,y,z,s=1.,roof='e04838',a=20):
    w=mat('mlw','fff4e0',.85,noise=('ecd8b8',2,.4)); lathe([(1.15,0),(1.0,1.4),(.78,3.2),(.82,3.3)],w,(x,y,z),30,s=s); lathe([(1.0,3.25),(.98,3.35),(.5,4.1),(.02,4.5)],M(roof,.5),(x,y,z),30,s=s); box((x,y+.55*s,z+1.06*s),(.5*s,1.1*s,.2*s),wood('8c5028'),.05*s); ball((x,y+2.1*s,z+.93*s),(.2*s,.26*s,.05*s),pane()); ball((x,y+3.2*s,z+1.05*s),.16*s,M('8c5028',.6))
    for k in range(4): q=math.radians(a+k*90); [box((x+math.sin(q)*(1.35)*s+math.cos(q)*.2*s,y+3.2*s+math.cos(q)*1.35*s-math.sin(q)*.2*s,z+1.12*s),(.55*s,2.2*s,.04*s),M('fffaf0',.8),.01,roll=a+k*90),box((x+math.sin(q)*1.3*s,y+3.2*s+math.cos(q)*1.3*s,z+1.16*s),(.09*s,2.5*s,.08*s),wood('a8683c'),.01,roll=a+k*90)]
def fluff(x,y,z,s=1.,c='ffffff'): m=mat('flf'+c,c,.95,.02); [ball((x+a*s,y+b*s,z),(q*s,q*s*.85,q*s*.6),m,28) for a,b,q in((-1.6,0,.62),(-.8,.35,.85),(.1,.6,1.05),(1.0,.3,.8),(1.8,0,.55),(.2,-.1,.9))]
def balloon(x,y,z,s,c,d):
    n=48; V=[];C=[];k=24
    for j in range(k+1):
        a=j/k*math.pi; r=math.sin(a)*(1 if a<1.7 else 1-.12*((a-1.7)/1.44)); h=math.cos(a)*(1. if a<1.57 else 1.35)
        for i in range(n): q=i/n*2*math.pi; V.append((r*math.sin(q),h+1.35,r*math.cos(q))); C.append(rgb(c) if (i*8//n)%2 else rgb(d))
    F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k) for i in range(n)]; place(obj('blln',V,F,mat('blln',vertex=True,rough=.5),col=C),(x,y,z),0,s); box((x,y-.62*s,z),(.42*s,.34*s,.42*s),wood('b87840'),.05*s); [tube([(x+a*s,y-.45*s,z+.2*s),(x+a*1.6*s,y+.12*s,z+.2*s)],.015*s,M('80502c',.8),6) for a in(-.19,.19)]
def peak(x,z,rx,h,q,rock='7890c8',dark='5068a8',snow='fbfdff',line=.45,rz=.7):
    n=96; V=[];F=[];C=[]; k=30; rr=np.random.RandomState(q); ph=rr.rand(8)*6.28; a_,b_,c_=(np.array(rgb(v)) for v in(rock,dark,snow))
    for j in range(k+1):
        t=j/k
        for i in range(n):
            a=i/n*2*math.pi; w=.22*math.sin(a*4+ph[0])*(1-t*.4)+.11*math.sin(a*9+ph[1]+t*5)+.05*math.sin(a*19+ph[2]+t*9); R1=rx*(1-t)**1.12*(1+w); V.append((x+R1*math.sin(a),h*t*(1+.03*math.sin(a*3+ph[3])),z+R1*math.cos(a)*rz)); l=line+.12*math.sin(a*4+ph[0]+2.6)+.06*math.sin(a*11+ph[5]); s=1/(1+math.exp(-(t-l)*30)); g=.5+.5*math.sin(a*9+ph[1]+t*5); C.append(tuple((a_*g+b_*(1-g))*(1-s)+c_*s))
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]; obj('mt',V,F,mat('mt',vertex=True,rough=.9,spec=.08),col=C)
# ------------------------------------------------------------------ light: clear, from the left above, with coloured shadows
def light(t,night,l):
    if t==0: (sky('38488c','6068b0','483048',.55),sun((-.4,-.8,-1),'98a8ff',.7,20)) if night else (sky('ffeedd','fff8ec','e0a880',1.0),sun((.55,-.75,-1.),'ffe6bc',3.0,9))
    elif t==4: (sky('5060c8','4c54b8','2c2060',.62),sun((.4,-.9,-.8),'a0b0ff',.8,22)) if not night else (sky('3850b0','3448a0','1c1c50',.5),sun((-.4,-.9,-.8),'80a8ff',.8,22))
    elif night: sky('2c44a8','5068c8','20306c',.50); sun((-.45,-.85,-.75),'a8c0ff',1.35,6)
    elif t==2: sky('b080f0','ffc8b0','8860b8',.78); sun((-.80,-.42,-.50),'ffc890',3.4,6)
    elif t==5: sky('5ca4ff','b8d8ff','90b4f4',.70); sun((.70,-.80,-.65),'fff2dc',3.2,4)
    else: sky('70b8ff','f0faff','a8c870',.80); sun((.50,-1.,-.72),'fff4dc',3.7,4)
HZ={1:('a4dcff','34549c'),2:('e88cb8','343c90'),3:('b4e8ff','30508c'),5:('b4d8ff','34509c')}
# ------------------------------------------------------------------ far
def far(t,W,night):
    r=R_(t+70); W_[0]=W
    if t==0:                                                                 # a bright room: striped paper, tall round windows that look on the garden, white panels
        p=mat('wp0','ffd98c',.95,.03); q=mat('wp1','ffcb70',.95,.03); box((0,9,-.3),(W+20,24,.2),p,0).name='plane'; [box((i*W/16+W/32,9,-.18),(W/32,24,.03),q,0).__setattr__('name','plane') for i in range(-9,9)]
        w=M('fff8ec',.45,coat=.2); s=M('f4e4cc',.6); box((0,1.4,0),(W+20,2.8,.3),w,0).name='plane'; [(box((i*W/12,1.45,.16),(W/12-.6,1.75,.06),s,.05),box((i*W/12,1.45,.20),(W/12-.95,1.4,.08),w,.06)) for i in range(-6,6)]; box((0,2.95,.18),(W+20,.24,.55),w,.08).name='plane'; box((0,.2,.2),(W+20,.4,.4),w,.06).name='plane'
        for i in range(-8,8): x=(i+.5)*W/16; [(ball((x,y+(i%2)*1.5,-.12),(.17,.17,.03),M('ff9a68',.8),20),[ball((x+.26*math.sin(a),y+(i%2)*1.5+.26*math.cos(a),-.13),(.13,.13,.02),M('ffb488',.8),14) for a in np.linspace(0,6.28,6,False)]) for y in np.arange(4.2,18,3)]
        for x,k in((-11.6,0),(0,1),(11.6,0)):
            y0,h,wd=3.9,5.0,2.35; A=[(x-wd,y0),(x+wd,y0)]+[(x+wd*math.cos(a),y0+h+wd*math.sin(a)) for a in np.linspace(0,math.pi,25)]; slab(A,.05,mat('gl%d'%night,'2c4ca0' if night else '78ccff',.4,emit='3050a8' if night else '88d4ff',power=.7 if night else 1.05),-.05,0)
            if night: ball((x+.9,y0+h+.9,.0),(.55,.55,.02),glow('fff4c8',1.7)); [ball((x+a,y0+b,.0),.05,glow('ffffff',2.4),8) for a,b in((-1.4,5.7),(-.6,4.9),(-1.6,4.1),(.2,6.6),(1.5,4.3),(-.9,3.4),(.6,3.9))]
            else: [ball((x+a,y0+b,.0),(c,c*.62,.02),glow('ffffff',1.08),20) for a,b,c in((-1.2,4.2,.55),(-.7,4.45,.62),(-.15,4.2,.5),(1.0,5.3,.5),(1.45,5.1,.42))]
            for j,(c0,cn,P) in enumerate((('74d08c','28508c',[(-2.35,2.4),(-1.5,2.9),(-.4,2.5),(.6,2.0),(1.6,2.6),(2.35,2.9)]),('58c050','1c4070',[(-2.35,1.5),(-1.2,1.2),(0,1.6),(1.1,2.0),(2.35,1.5)]),('98e058','245868',[(-2.35,.7),(-1,1.0),(.3,.7),(1.4,.8),(2.35,1.0)]))): S=np.array(P); X=np.linspace(-2.35,2.35,24); Y=np.interp(X,S[:,0],S[:,1])+.15*np.sin(X*2.1+j); slab([(x-2.35,y0),(x+2.35,y0)]+[(x+a,y0+b) for a,b in zip(X[::-1],Y[::-1])],.03,mat(f'vw{j}{night}',cn if night else c0,.8,emit=cn if night else c0,power=.55),.0+j*.03,0)
            f=M('fffdf6',.4,coat=.3); tube([(x-wd-.12,y0-.1,.25),(x-wd-.12,y0+h*.5,.25),(x-wd-.12,y0+h,.25)],.22,f,12); tube([(x+wd+.12,y0-.1,.25),(x+wd+.12,y0+h*.5,.25),(x+wd+.12,y0+h,.25)],.22,f,12); tube([(x+(wd+.12)*math.cos(a),y0+h+(wd+.12)*math.sin(a),.25) for a in np.linspace(0,math.pi,25)],.22,f,12); box((x,y0-.16,.5),(2*wd+1.1,.3,1.0),f,.08); box((x,y0+(h+wd)/2,.12),(.15,h+wd,.14),f,.03); [box((x,y0+a,.117),(2*wd,.13,.128),f,.03) for a in(1.7,3.4,5.05)]
            c=cloth('ff6858','d83c44') if k==0 else cloth('4c9cf0','2c68c4'); g=metal('ffc838',.22); tube([(x-4.1,y0+h+wd+.75,.75),(x+4.1,y0+h+wd+.75,.75)],.13,g); [ball((x+s_*4.2,y0+h+wd+.75,.75),.28,g) for s_ in(-1,1)]
            for s_ in(-1,1):
                V=[];n=44;q_=22; top=y0+h+wd+.7; H1=top-.6
                for j in range(q_+1):
                    v=j/q_; w0=2.25-1.35*math.sin(min(1,v/.60)*math.pi/2)**2 if v<.60 else .90+.75*((v-.60)/.40)**.8
                    for i in range(n+1): u=i/n; V.append((x+s_*(4.0-u*w0),top-v*H1,.75+.17*math.sin(u*31)*(.45+.55*v)))
                F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(q_) for i in range(n)]; F=F if s_<0 else [f_[::-1] for f_ in F]; obj('cur',V,F,c).modifiers.new('q','SOLIDIFY').thickness=.05; box((x+s_*3.55,top-H1*.60,.85),(1.15,.26,.5),g,.1)
        if night: [lamp0((x,8.2,2.6),'ffb860',330,.9) for x in(-5.8,5.8)]
        for x in(-5.8,5.8):                                                   # a lamp of brass with two shades between the windows
            g=metal('ffc838',.22); ball((x,7.4,.1),(.34,.5,.12),g); [(tube([(x,7.2,.2),(x+s_*.5,6.95,.6),(x+s_*.85,7.35,.7)],.06,g),lathe([(.42,0),(.24,.55)],mat('shd','fff0c8',.8,emit='ffdc90',power=.9 if not night else 3.),(x+s_*.85,7.5,.7),28)) for s_ in(-1,1)]
    elif t==1:                                                               # table mountains with waterfalls, and round hills before them, in the blue of the distance
        g=soft('mesa','a0e868','38b060',2,17,noise=('58c850',.5,.4)); k=soft('cliff','d8b088','9c7ca0',0,14,noise=('b08878',.6,.6,3),bump=(1.5,.5)); f=lambda x,z:.7*P2(x,W,2,z*.1)+.5*P2(x,W,3,1)
        for x,z,w,h in((-25,-40,5.2,10.5),(-14,-52,4.2,13.2),(6,-44,5.8,11.6),(16,-54,4.4,14.2),(27,-42,4.4,8.8)):
            lathe([(w*1.12,0),(w*.98,h*.3),(w*.92,h*.62),(w*.98,h*.9),(w*1.02,h)],k,(x,0,z),44); lathe([(w*1.10,h-.7),(w*1.14,h-.2),(w*1.02,h+.35),(w*.6,h+.8),(.02,h+.95)],g,(x,0,z),44); [ball((x+w*1.05*math.sin(a),h-.5-r.random()*.9,z+w*1.05*math.cos(a)),(.7,.8+r.random()*.7,.4),g,18) for a in np.linspace(-1.6,1.6,13)]; [puff(x+a,h+.4,z+b,r.uniform(.55,.8),'7cd860','2ca050',i) for i,(a,b) in enumerate(((-w*.5,1),(w*.35,1.5),(-.2,.2)))]
        wf=[mat(f'wfall{i}',c,.4,.5,emit=c,power=.45) for i,c in enumerate(('ffffff','c8ecff','e4f6ff'))]; [([box((x+(i-3.5)*.21,h/2-.1-abs(i-3.5)*.05,z+.1*math.sin(i*2.1)),(.25,h-.2*abs(i-3.5),.3),wf[(i*2+i//3)%3],.1) for i in range(8)],[ball((x+a,.5+b,z+.6),q,mat('flfffffff','ffffff',.95),18) for a,b,q in((-.8,0,.8),(.8,.1,.8),(0,.3,1.),(-1.4,-.2,.6),(1.5,-.2,.6))]) for x,h,z in((-23.6,10.7,-34.9),(7.6,11.8,-37.8))]
        D=[(-18,-26,10,6.2),(-2,-30,13,8.2),(16,-28,11,6.8),(29,-24,8,5.0)]; m=soft('fh','8ce470','3cb468',0,8,noise=('60cc5c',.4,.5)); [dome(x,z,a,h,m) for x,z,a,h in D]; ground(soft('fg','9cec6c','58c45c',-1,2),W,-34,60,f); y=height(D,f)
        for i in range(46): x=r.uniform(-W/2,W/2); z=r.uniform(-30,-14); s=r.uniform(.5,.9); (puff if i%4 else cypress)(x,y(x,z)-.1,z,s,seed=i) if i%4 else cypress(x,y(x,z)-.1,z,s*.9)
        for x,z,c in((-9,-20,'ff7058'),(12,-21,'5c9cf0'),(13.8,-20,'ff7058'),(24,-18,'ffb838')): T('cottage',(x,y(x,z)-.1,z),r.uniform(-20,20),.55,roof=c)
        haze(HZ[1][night],-12,-60,.72 if not night else .62)
    elif t==2:                                                               # the old town in the evening: domes, spires and a clock tower against a huge low sun; balloons
        for k,(z,n,s0,s1) in enumerate(((-44,13,1.9,3.0),(-30,12,1.4,2.1),(-18,11,1.0,1.4))):
            for i in range(n):
                x=-W/2+(i+.5+r.uniform(-.22,.22))*W/n; s=r.uniform(s0,s1); c=['a070d0','c080c8','8468c8','d888a8'][r.randrange(4)]; h=r.uniform(4,8.5); w=r.uniform(2.6,3.6); m=soft('ct'+c,c,'6c50a8',0,16,noise=(tuple(v*.8 for v in rgb(c)),.8,.4)); yy=-1.5-k*1.; box((x,yy+h*s/2,z),(w*s,h*s,2.4*s),m,.10*s); top=yy+h*s; q=(i*7+k*3)%6; t2=M('f8d0b8',.7); box((x,top,z),(w*s+.35*s,.26*s,2.7*s),t2,.06*s)
                for j in range(int(h/1.35)):
                    for e in range(3): lit=r.random()<.55; box((x+(e-1)*w*s*.30,top-(j+.85)*1.3*s,z+1.21*s),(.42*s,.66*s,.05*s),glow('ffd880',2.4 if night else 1.25) if lit else mat('dkw','50408c',.3),.05*s)
                if q==0: lathe([(1.2,0),(1.22,.35),(1.12,1.0),(.72,1.6),(.10,1.95),(.08,2.3),(.02,2.9)],soft('dm','58d0c0','2c88a8',0,20,.45,coat=.3),(x,top,z),40,s=s)
                elif q==1: lathe([(w*.72,0),(.05,3.4),(.02,4.1)],M('f06868',.6),(x,top,z),4,s=s,yaw=45,smooth=False)
                elif q==2: T('tank',(x,top,z),0,s*.8)
                elif q==3: roof=slab([(x-w*s*.62,top),(x+w*s*.62,top),(x,top+1.9*s)],2.9*s,M('e86058',.6),z,.05)
                elif q==4: [lathe([(.42,0),(.40,1.3),(.55,1.4),(.02,2.6)],M(c2,.6),(x+a*s,top,z),20,s=s) for a,c2 in((-w*.3,'ffb060'),(w*.3,'ffb060'))]
        x=9.; z=-24; m=soft('clt','f0a890','a060a0',0,16,noise=('d08888',.8,.4)); box((x,7,z),(3.2,16,3.2),m,.15); box((x,15.4,z),(3.9,.7,3.9),M('fff0dc',.6),.1); lathe([(2.55,0),(.06,4.6),(.02,5.8)],M('58b8c8',.5,coat=.2),(x,15.7,z),4,yaw=45,smooth=False); lathe([(1.25,0),(1.25,.12)],glow('fff4d0',1.5),(x,12.6,z+1.62),40,pitch=90); tube([(x+1.3*math.sin(a),12.6+1.3*math.cos(a),z+1.72) for a in np.linspace(0,6.283,40)],.12,metal('ffc838',.25),10); [box((x+a/2,12.6+b/2,z+1.80),(.10,math.hypot(a,b),.05),M('482c60',.5),.02,roll=math.degrees(math.atan2(a,b))) for a,b in((.0,1.0),(.62,.25))]
        for x,y,z,s,c,d in((-22,17,-26,1.7,'ff6858','fff0d8'),(-6,20.5,-38,1.5,'50a8f0','ffe070'),(21,18.8,-30,1.35,'ffb838','f06090')): balloon(x,y,z,s,c,d)
        haze(HZ[2][night],-6,-50,.66)
    elif t==3:                                                               # the open sea with green islands, a rock arch, white sails
        s=mat('seaf','30b0f0',.16,.6,noise=('1c88dc',.35,.6,3),bump=(.8,.3)); ground(s,W,-90,60); g=soft('ig','8ce464','2ca860',0,9,noise=('54c454',.6,.5)); rk=soft('ir','f0d0a8','a08cb0',-1,9,noise=('c8a090',.7,.6,3),bump=(1.6,.5)); sd=mat('sand','ffe8b0',.9,.05,noise=('f4cc88',1.5,.4))
        for x,z,w,h in((-24,-50,8,9),(-13,-58,6,12),(14,-54,8,10.5),(27,-48,6,7)): lathe([(w*1.05,-1),(w*.92,h*.3),(w*.80,h*.6),(w*.72,h*.78)],rk,(x,0,z),44); ball((x,h*.76,z),(w*.80,h*.30,w*.66),g,44); [ball((x+w*.74*math.sin(a),h*.72,z+w*.7*math.cos(a)),(1.,1.1+r.random(),.6),g,18) for a in np.linspace(-1.5,1.5,9)]; lathe([(w*1.35,0),(w*1.2,.35),(.1,.5)],sd,(x,-.2,z),44); [puff(x+a*w,h*1.02,z+2,.8,seed=i) for i,a in enumerate((-.35,.1,.4))]
        tube([(-3.5,-1,-40),(-3.2,4,-40),(-1.6,7.8,-40),(2.0,8.6,-40),(5.0,6.0,-40),(5.6,2,-40),(5.8,-1,-40)],[2.1,1.7,1.5,1.45,1.3,1.35,1.8],rk,28); [ball((a,b,-40+c),(1.5,1.0,1.7),g,28) for a,b,c in((-2.6,7.7,.1),(-1.2,8.9,.2),(.4,9.5,.1),(1.9,9.7,.2),(3.5,8.9,.1),(4.7,7.6,.1))]; puff(1.4,10.2,-40,.7,seed=8)
        for x,z,s_,a,c in((-20,-30,1.0,20,'ff6858'),(-8,-24,1.2,-15,'ffb038'),(10,-32,.95,30,'50a8f0'),(20,-26,1.1,10,'ff6858'),(1,-46,.8,160,'40b878')): boat((x,-.35,z),a,s_,st=c)
        [ball((r.uniform(-W/2,W/2),0,z),(r.uniform(.5,1.6),.03,.12),glow('ffffff',1.1),10) for z in np.linspace(-60,-6,60)]; haze(HZ[3][night],-16,-80,.72)
    elif t==4:                                                               # a hall of arches that runs back into blue mist
        c='7068d0' if not night else '5468c8'; m=[mat(f'ca{i}',tuple(v*q for v in rgb(c)),.85,noise=(tuple(v*q*.7 for v in rgb(c)),1.1,.6,3),bump=(3,.3)) for i,q in enumerate((.80,.92,1.06))]
        for k,z in enumerate((-34,-24,-14,-5)):
            n=5 if k<3 else 4; w=W/n; off=(k%2)*w/2
            for i in range(-1,n+1):
                x=-W/2+i*w+off+(w/2 if k==3 else 0); s=1.; 
                lathe([(1.15,0),(1.15,.7),(.85,1.0),(.80,1.3),(.80,8.2),(.95,8.5),(1.25,9.0),(1.25,9.6)],m[(i+k)%3],(x,-.5,z),20); 
                for j in range(15): q=math.pi*j/14; R1=w/2; box((x+w/2-R1*math.cos(q)*.98,8.9+R1*math.sin(q)*.95,z),(R1*.30,1.5,1.7),m[(j+i)%3],.12,roll=math.degrees(q)-90)
            box((0,8.9+w/2+4.2,z-.2),(W+20,7.4,1.2),m[1],0).name='plane'
            for i in range(-1,n+1):                                              # what fills the corners between the arches
                x=-W/2+i*w+off+(w/2 if k==3 else 0); slab([(x-w/2,8.9+w/2+.9)]+[(x-w/2+w/2*math.sin(a),8.9+w/2*math.cos(a)) for a in np.linspace(0,math.pi/2,12)]+[(x+w/2-w/2*math.sin(a),8.9+w/2*math.cos(a)) for a in np.linspace(math.pi/2,0,12)]+[(x+w/2,8.9+w/2+.9)],1.0,m[1],z-.2,0)
        ground(mat('cf','8078d8',.35,.5,noise=('5850b0',.8,.6,3),coat=.3),W,-44,10); box((0,9,-44),(W+20,30,.2),glow('a8c0ff' if not night else '7cc0ff',.9),0).name='plane'
        for x,z in((-15,-9),(4,-9),(-6,-19),(14,-19)): lamp0((x,5.5,z),'ffb060' if not night else '70a0ff',420,.5)
        haze('8898f8' if not night else '5890f0',-3,-42,.86)
    elif t==5:                                                               # a chain of high white mountains over dark blue woods
        for x,z,rx,h,q in((-26,-66,15,17,1),(-7,-74,19,24,2),(14,-68,16,18.5,3),(30,-72,15,21,4)): peak(x,z,rx,h,q)
        for x,z,rx,h,q in((-17,-50,12,9,5),(4,-52,13,10.5,6),(23,-48,12,8.5,7)): peak(x,z,rx,h,q,line=.30)
        s=soft('fsn0','ffffff','b0ccff',-1,8,.8); D=[(-14,-34,13,5.0),(9,-36,15,6.0),(28,-32,11,4.4)]; f=lambda x,z:.5*P2(x,W,2,z*.1)+.4*P2(x,W,3,2); [dome(x,z,a,h,s) for x,z,a,h in D]; ground(s,W,-60,70,f); y=height(D,f)
        for i in range(90): x=r.uniform(-W/2,W/2); z=-34+18*(i/90); cone(x,y(x,z)-.1,z,r.uniform(.6,1.05),1 if i%3 else 0,'3c9c98','205c78')
        haze(HZ[5][night],-14,-84,.70 if not night else .60)
# ------------------------------------------------------------------ mid
def mid(t,W,night):
    r=R_(t+90); W_[0]=W
    if t==0:                                                                 # large furniture along the wall
        f=mat('flr','e0a468',.35,.5,noise=('b87840',.7,.6,3),coat=.3); box((0,-.3,18),(W+20,.6,40),f,0).name='plane'
        T('shelf',(-15.0,0,-1.),0,1.75); T('fireplace',(-7.6,0,-1.0),0,1.75); bricks_((-7.6,8.2,-1.4),(3.1,8.0,.9),'e88868',mc='ffe8d8'); T('sofa',(-.4,0,-.9),0,1.55,c='38b0a0',d='1c7c78',pc='ffd048'); T('lamp',(4.0,0,-1.1),0,1.75); T('clock',(6.6,0,-1.2),0,1.65); T('shelf',(10.6,0,-1.),0,1.55); T('plant',(14.0,0,-.8),0,1.75,pc='58a8e8'); T('plant',(-11.4,0,-.7),0,1.35)
        if night: lamp0((-7.6,1.8,2.0),'ff8830',520,.5); lamp0((4.0,5.4,1.2),'ffc060',420,.5)
    elif t==1:                                                               # meadows in stripes, mills, cottages, round trees
        f=lambda x,z:.45*P2(x,W,2,z*.12)+.3*P2(x,W,3,1+z*.2); D=[(-17,-16,10,5.2),(0,-20,12,7.0),(17,-17,10,5.6)]; cs=(('9cf060','4cc048'),('7ce050','2ca844'),('b4f468','60c84c'))
        [dome(x,z,a,h,soft(f'mh{i}',cs[i][0],cs[i][1],0,h,noise=(cs[(i+1)%3][0],.35,.4))) for i,(x,z,a,h) in enumerate(D)]; ground(soft('mg','8ce850','48b83c',-1.5,1.2,noise=('68d048',.5,.4)),W,-30,40,f); y=height(D,f)
        for k,(x0,z0,h) in enumerate(((-17,-16,5.2),(17,-17,5.6))): [tube([(x0+a,y(x0+a,z0+7-q)+.04,z0+7-q) for a in np.linspace(-7,7,15)],.13,mat('row','58b040',.95) if j%2 else mat('row2','ffe070',.95),6) for j,q in enumerate(np.linspace(1.6,5.2,6))]
        windmill(-1.5,y(-1.5,-17)-.1,-17,1.05,'ff6858',18); windmill(9.4,y(9.4,-20)-.1,-20,.75,'50a0f0',40)
        for x,z,c,d in((-12.4,-10,'ff7058','4888e0'),(5.4,-10,'5c9cf0','ff9040'),(20.5,-9.5,'ffb838','58b050')): T('cottage',(x,y(x,z)-.1,z),r.uniform(-18,18),.98,roof=c,door=d)
        for i,(x,z,s) in enumerate(((-21,-11,1.3),(-16.5,-9,1.0),(-8.4,-11,1.35),(-5.6,-8,1.0),(2.2,-9,1.05),(10,-10.5,1.4),(13.5,-8,1.1),(17,-11,1.2))): puff(x,y(x,z)-.1,z,s,*(('6cd848','1f9440') if i%3 else ('ffb850','f07838') if i%2 else ('ff9cc8','e85c98')),seed=i)
        [cypress(x,y(x,z)-.1,z,s) for x,z,s in((-10.4,-14,.9),(7.6,-13,1.0),(22.4,-12,.9),(-19,-14,.8))]; [T('bush',(x,f(x,-5)-.1,-5),0,.95,fl=c) for x,c in((-19,'ffffff'),(-10,'ff80b0'),(-1,'ffe060'),(8.4,'ffffff'),(16,'ff80b0'))]
        haze(HZ[1][night],-7,-34,.42)
    elif t==2:                                                               # a street of tall narrow houses with lit windows
        cs=['ffb478','f08890','a8d8d0','ffd484','c8a0e8','f0a0b8','98c8f0']; rs=['e85850','5878d0','f08838','a05cc0']
        x=-W/2+1.4; i=0
        while x<W/2-1.2:
            w=r.uniform(3.6,4.8); w=min(w,W/2+1.4-x); h=r.uniform(6.0,10.0); z=-6+r.uniform(-1.2,.6); c=cs[i%7]; m=soft('hs'+c,c,tuple(v*.62 for v in rgb(c)),-2,h,.85,noise=(tuple(v*.86 for v in rgb(c)),1.2,.4)); X=x+w/2-1.4; box((X,h/2-3,z),(w-.06,h+6,3),m,.06); t_=M('fff4e4',.6); box((X,h-.1,z+.1),(w+.2,.28,3.2),t_,.06); q=i%3; [o.__setitem__('placed',1) for o in bpy.context.scene.collection.objects]
            if q==0: roof_(w-.1,3.0,0,2.6,M(rs[i%4],.55,noise=(tuple(v*.7 for v in rgb(rs[i%4])),1.5,.4)),.30,8,max(6,int(w*1.8))); bpy.context.view_layer.update(); L=[o for o in bpy.context.scene.collection.objects if 'placed' not in o]; [setattr(o,'matrix_world',Matrix.Translation(B((X,h-.1,z)))@o.matrix_world) for o in L if not o.name.startswith(('sun','plane'))]
            elif q==1: slab([(X-w/2,h),(X+w/2,h),(X+w/2,h+1.0),(X+w*.3,h+1.2),(X+w*.22,h+2.2),(X,h+2.8),(X-w*.22,h+2.2),(X-w*.3,h+1.2),(X-w/2,h+1.0)],.6,m,z+1.2,.05); lathe([(.5,0),(.5,.06)],glow('ffe090',1.3),(X,h+1.45,z+1.5),28,pitch=90)
            else: lathe([(w*.52,0),(w*.50,.5),(w*.40,1.5),(w*.2,2.3),(.1,2.7),(.05,3.6)],soft('dm2','60d8c8','2c90a8',4,12,.4,coat=.3),(X,h,z),44)
            for j in range(int((h+.5)/1.9)):
                for e in range(2 if w<4.2 else 3):
                    n=2 if w<4.2 else 3; a=X+(e-(n-1)/2)*w/(n+.35); y=h-1.35-j*1.9; lit=r.random()<.62; box((a,y,z+1.52),(.78,1.1,.05),glow('ffdc88',2.6 if night else 1.35) if lit else mat('dkw','584890',.25,.6),.03); [box((a+s*.45,y,z+1.56),(.12,1.24,.12),t_,.02) for s in(-1,1)]; [box((a,y+s*.60,z+1.58),(1.06,.12,.2),t_,.02) for s in(-1,1)]; box((a,y,z+1.57),(.06,1.1,.08),t_,.01); box((a,y,z+1.57),(.78,.06,.08),t_,.01)
                    if (i+j+e)%4==0: box((a,y-.78,z+1.75),(1.1,.22,.34),wood('b87040'),.03); [ball((a-.4+u*.2,y-.60,z+1.78),.13,M(['ff6080','ffe060','ffffff'][u%3],.7),10) for u in range(5)]
            for o in bpy.context.scene.collection.objects: o['placed']=1
            x+=w+.02; i+=1
        haze(HZ[2][night],-3,-20,.34)
    elif t==3:                                                               # the bay: a lighthouse on its rock, palms, huts on piles
        s=mat('sea','28b8f0',.10,.6,noise=('1490dc',.6,.6,3),bump=(1.3,.3)); ground(s,W,-40,60,lambda x,z:-.8); sd=soft('snd','fff0c0','f0c888',-1,2.4,noise=('fce0a4',1.4,.4)); g=soft('mgr','90e858','38a850',0,4,noise=('60cc48',.6,.5)); f=lambda x,z:-9.
        for x,z,a,h in((-15,-12,9.5,2.0),(14,-12,10.5,2.2)): ball((x,-1,z),(a,h+.6,a*.5),sd,48); ball((x,-1,z-.8),(a*.72,h+1.6,a*.36),g,48)
        rk=soft('lr','d8c0c8','8c80a8',-1,4,noise=('a898b0',1.,.6,3),bump=(1.8,.6)); [ball((-15.5+a,b,-13.5+c),q,rk,20) for a,b,c,q in((0,.6,0,3.0),(2.2,0,.6,2.0),(-2.4,.2,.5,2.0),(.8,1.9,.6,1.7))]; T('light',(-15.2,3.0,-13.),0,1.28)
        for x,z,a,q in((-8.4,-10,20,1.0),(-6.4,-9,200,.85),(8.6,-10,160,.95),(17.4,-9.4,10,1.1),(20.4,-11,190,.9)): T('palm',(x,.9,z),a,q*1.15)
        for x,c,d in((11.6,'ff7058','ffe8c0'),(-20.6,'50a8f0','fff4e0')): T('cottage',(x,1.6 if x>0 else .9,-11.6),-8,1.0,roof=c,wall=d)
        for x,z,s_,a,c in((-1.6,-14,1.35,18,'ff6858'),(4.6,-20,1.0,-20,'ffc038')): boat((x,-1.0,z),a,s_,st=c)
        for x,z in((13.4,-6.6),(16.,-6.4)): T('umbrella',(x,.55,z),20,.95)
        haze(HZ[3][night],-9,-36,.36)
    elif t==4:                                                               # pillars with torches, walls of barrels, chains
        c='8074dc' if not night else '6078d8'; m=[mat(f'cm{i}',tuple(v*q for v in rgb(c)),.8,noise=(tuple(v*q*.66 for v in rgb(c)),1.3,.7,3),bump=(3.5,.35)) for i,q in enumerate((.82,.95,1.08))]; box((0,-.5,16),(W+20,1.,42),mat('cmf',tuple(v*.8 for v in rgb(c)),.4,.4,noise=('403890',.9,.6),coat=.2),0).name='plane'
        for i,x in enumerate((-15,-5,5,15)):
            for j in range(16): a=(j%2)*.16; box((x,.55+j*1.06,-2.6),(2.5+a,1.0,2.0+a),m[(i+j)%3],.13)
            box((x,.4,-2.4),(3.3,.9,2.8),m[2],.15); box((x,17.2,-2.4),(3.6,1.,3.),m[2],.15); s=metal('505480',.4); box((x,6.3,-1.35),(.34,1.2,.34),s,.06); lathe([(.12,0),(.36,.5),(.40,.62)],s,(x,6.6,-.95),20); fire((x,7.15,-.95),1.15); lamp0((x,8.0,.4),'ffa040' if not night else 'ff9040',420,.4)
        for x0,n in((-10,1),(10,0)):
            for j in range(3):
                for i in range(3-j): T('barrel',(x0+(i-(2-j)/2)*1.36,.0+j*1.6,-2.0),0,1.25)
        T('chest',(0,0,-1.6),0,1.45); T('bottles',(-1.9,0,-2.2),0,1.3); T('jar',(2.4,0,-1.7),0,1.4)
        for x,l in((-12.4,5),(-7.6,3.6),(7.4,4.6),(12.6,3.4),(0,5.4)): [tube([(x+(.12*math.sin(a) if i%2 else 0),18-i*.42+.27*math.cos(a),-1.6+(0 if i%2 else .12*math.sin(a))) for a in np.linspace(0,6.283,14)],.055,metal('9098c0',.35),6) for i in range(int(l/.42))]
        haze('6c7cf0' if not night else '4878e0',0,-9,.10)
    elif t==5:                                                               # snowed-up hills with fir trees, cabins with warm windows, a frozen fall
        s=soft('msn','ffffff','a8c8ff',-1,7,.75); f=lambda x,z:.35*P2(x,W,2,z*.1)+.25*P2(x,W,3,2); D=[(-15,-17,10,5.0),(2,-21,12,7.4),(18,-17,9,5.0)]; [dome(x,z,a,h,s) for x,z,a,h in D]; ground(s,W,-34,40,f); y=height(D,f)
        for i in range(44): x=r.uniform(-W/2,W/2); z=-19+11*(i/44); abs(x+9)>2.6 and abs(x-12.5)>2.6 and abs(x-1.2)>3.2 and cone(x,y(x,z)-.1,z,r.uniform(.8,1.35),1)
        ic=mat('icf','a8e4ff',.08,.8,emit='70c0ff',power=.25,coat=.6); [tube([(1.2+a,7.2,-15.0),(1.2+a*1.1,4.6,-14.2),(1.2+a*1.15,.0,-13.6)],.5,ic,14) for a in np.linspace(-1.5,1.5,6)]; ball((1.2,.1,-11.5),(4.2,.16,2.6),ic,40)
        [ball((1.2+a,b,-14.6+c),(q,q*.7,q),s,28) for a,b,c,q in((-1.9,7.2,0,1.0),(-.7,7.5,-.1,1.0),(.6,7.5,-.1,1.05),(1.8,7.2,0,1.0),(-2.3,5.6,.4,.7),(2.4,5.4,.5,.75),(-2.5,3.8,.9,.7),(2.6,3.6,.9,.7),(-2.7,1.9,1.3,.9),(2.8,1.7,1.3,.95),(-2.9,.2,1.9,1.1),(3.1,.1,1.9,1.1))]
        for x,z in((-9,-10.5),(12.5,-10.5)): T('cabin',(x,y(x,z)-.1,z),-10 if x>0 else 12,1.12); lamp0((x,1.6,z+3.0),'ffb050',160 if night else 40,.4)
        haze(HZ[5][night],-8,-34,.36)
def hall(W):
    """the Rat King's own room: a round window of coloured glass, columns, banners, his throne"""
    c='8a68d8'; m=[mat(f'hw{i}',tuple(v*q for v in rgb(c)),.8,noise=(tuple(v*q*.7 for v in rgb(c)),1.2,.5,3),bump=(3,.25)) for i,q in enumerate((.62,.70,.78))]; g=metal('ffc030',.22); r=R_(3)
    for j in range(16):
        for i in range(-2,18): x=-W/2+i*3+(j%2)*1.5; y=j*1.25+.6; math.hypot(max(abs(x)-1.45,0),max(abs(y-9.6)-.58,0))>4.62 and box((x,y,-6),(2.9,1.16,.8),m[r.randrange(3)],.12)
    box((0,9,-6.35),(W+20,24,.4),M('5a4494',.9),0).name='plane'; cs=['ff4060','40b0ff','ffc830','50d880','c060ff','ff8838']; n=12
    for R0,R1,o in((1.25,2.7,0),(2.8,4.6,.5)):
        for i in range(n):
            a0,a1=(i+o)*2*math.pi/n+.03,(i+1+o)*2*math.pi/n-.03; P=[(R0*math.sin(a),9.6+R0*math.cos(a)) for a in np.linspace(a0,a1,6)]+[(R1*math.sin(a),9.6+R1*math.cos(a)) for a in np.linspace(a1,a0,6)]; k=cs[(i+(3 if o else 0))%6]; slab(P,.12,mat('gls'+k,k,.15,.8,emit=k,power=1.5),-5.9,0)
    [tube([(q*math.sin(a),9.6+q*math.cos(a),-5.7) for a in np.linspace(0,6.283,60)],w,g,10) for q,w in((1.2,.09),(2.75,.09),(4.75,.28))]; [tube([(1.2*math.sin(a),9.6+1.2*math.cos(a),-5.7),(2.75*math.sin(a),9.6+2.75*math.cos(a),-5.7)],.05,g,8) for a in np.arange(n)*2*math.pi/n]; [tube([(2.75*math.sin(a),9.6+2.75*math.cos(a),-5.7),(4.7*math.sin(a),9.6+4.7*math.cos(a),-5.7)],.05,g,8) for a in(np.arange(n)+.5)*2*math.pi/n]
    slab([(1.15*math.sin(a),9.6+1.15*math.cos(a)) for a in np.linspace(0,6.283,40,False)][::-1],.1,mat('glsm','ffe890',.2,.7,emit='ffe080',power=1.6),-5.9,0); y=mat('chs','ff9820',.4,emit='ff8010',power=.7); slab([(-.72,9.2),(.72,9.2),(.72,10.15),(-.72,9.75)],.12,y,-5.72,.03)
    f=mat('hf','7c50d0',.12,.6,noise=('5c34b0',1.,.5,3),coat=.7); f2=mat('hf2','f0e0ff',.12,.6,noise=('d0b8f0',1.,.5,3),coat=.7); [box((x+.0,-.25,z),(1.98,.5,1.98),(f,f2)[(i+j)%2],.02) for i,x in enumerate(np.arange(-W/2-2,W/2+3,2)) for j,z in enumerate(np.arange(-4.5,46,2))]
    rc=cloth('e02848','9c1038'); [box((0,.18+k*.36,-3.2-k*.45),(9.-k*1.5,.38,3.6-k*.7),mat('stp%d'%k,('c0a8f0','d4c0f8','e4d4ff')[k],.4,.4,coat=.3),.08) for k in range(3)]; box((0,.03,20),(3.4,.08,42),rc,.02); [box((0,.20+k*.36,-3.19-k*.45),(3.4,.42,3.66-k*.7),rc,.08) for k in range(3)]; T('throne',(0,1.05,-4.1),0,1.35)
    for x in(-15.2,-8.6,8.6,15.2): T('column',(x,0,-2.6),0,1.55,c='b498f0',h=9.6)
    for x in(-11.9,11.9): T('banner',(x,4.4,-5.2),0,2.1)
    for x in(-5.6,5.6): T('candles',(x,0,-1.6),0,1.5); lamp0((x,5.2,.6),'ffb050',420,.5)
    for x in(-11.9,11.9): T('candles',(x,0,-2.4),0,1.3); T('cheeses',(x*1.62,0,-2.8),0,1.3)
    a=new=None; sun((.0,-.75,-1.0),'ffe0c0',1.7,10)
# ------------------------------------------------------------------ near: what stands right behind the way
def near(t,W,night):
    r=R_(t+110); W_[0]=W
    if t==0:
        f=mat('flr2','e8b070',.3,.5,noise=('c08448',.8,.6,3),coat=.4); box((0,-.3,18),(W+20,.6,40),f,0).name='plane'
        T('armchair',(-12.4,0,-1.),16,1.5,c='ff7860',d='d04448'); T('cattree',(-3.6,0,-1.),0,1.75); T('plant',(-8.4,0,-1.),0,1.9,pc='ffb038'); T('table',(4.6,0,-1.),0,1.5); T('aquarium',(12.4,0,-1.),0,1.65); T('plant',(8.8,0,-1.),0,1.5,pc='e86058')
        for x,c in((-15.4,'48a0f0'),(-6.2,'ffc838'),(1.2,'ff6890'),(15.2,'58c060')): ball((x,.34,1.2),(.95,.40,.62),cloth(c),28); 
        if night: lamp0((12.4,2.6,1.2),'60c0ff',240,.5)
    elif t==1:
        f=lambda x,z:.2*P2(x,W,2,z*.15)+.12*P2(x,W,3,z*.3); ground(soft('ng','7ce044','3cac34',-1.2,.8,noise=('58c838',.8,.4)),W,-8,46,f)
        for i,(x,s,fr) in enumerate(((-13.6,1.85,'ff5058'),(1.4,1.65,None),(12.6,1.95,'ffb030'))): T('tree',(x,-.1,-2.6),i*50,s,seed=i+1,fruit=fr,c='68d83c',d='249038')
        for x in(-7.6,-4.0,6.8): T('fence',(x,-.05,-1.0),0,1.55,n=6)
        for x,s,c in((-16.6,1.7,'ffffff'),(-10.2,1.6,'ff90c0'),(-1.9,1.5,'ffe060'),(4.4,1.55,'ffffff'),(9.4,1.65,'ff90c0'),(16.0,1.5,'ffe060')): T('bush',(x,-.05,-.4),r.uniform(-20,20),s,fl=c,seed=int(abs(x))%5,c='60cc40',d='209034')
        for x,s in((-6.3,1.25),(-5.1,1.45),(7.6,1.4),(8.4,1.15)): T('sunflower',(x,0,-1.6),0,s)
        for i in range(70): x,z=r.uniform(-W/2,W/2),r.uniform(1,14); flower_((x,f(x,z)+.12,z),.15,r.choice(['ff80b0','ffffff','ffd848','a890ff']),'ffe060',5,30)
    elif t==2:
        a0=set(bpy.context.scene.collection.objects)
        def house(x,y,z,w,c,wc):
            a=set(bpy.context.scene.collection.objects); m=M(c,.5,noise=(tuple(v*.72 for v in rgb(c)),1.4,.4),coat=.15); box((0,-4.6,0),(w,9.6,3.4),soft('nw'+wc,wc,tuple(v*.6 for v in rgb(wc)),-6,1,noise=(tuple(v*.88 for v in rgb(wc)),1.2,.4)),.06); roof_(w,3.4,0,2.7,m,.45,8,max(6,int(w*1.6)))
            for i in range(int(w/2.2)): window_(-w/2+(i+.5)*w/int(w/2.2),-1.7,1.72,1.0,1.3)
            bpy.context.view_layer.update(); 
            for o in [o for o in bpy.context.scene.collection.objects if o not in a]: o.matrix_world=Matrix.Translation(B((x,y,z)))@o.matrix_world
        for x,y,z,w,c,wc in((-12.6,.9,-2.6,8.6,'ff6450','ffd8a0'),(-3.2,-.6,-2.0,7.8,'5c84e0','ffb8b0'),(5.4,1.2,-3.0,7.6,'ff9040','b8e0d8'),(13.4,-.2,-2.2,7.4,'e85480','ffe0a0')): house(x,y,z,w,c,wc)
        T('chimney',(-15.0,2.9,-2.6),0,1.2); T('chimney',(7.2,3.2,-3.0),0,1.2); T('tank',(-8.8,3.2,-2.8),0,1.25); T('antenna',(3.2,3.6,-3.),15,1.3); T('dish',(15.4,2.2,-2.2),-20,1.15); T('washing',(-1.4,2.2,-2.0),0,1.2); T('skylight',(-5.6,1.0,-.9),0,.9)
    elif t==3:
        ground(mat('sea2','30c0f4',.08,.6,noise=('1898e0',.8,.6,3),bump=(1.6,.3)),W,3.2,30,lambda x,z:-1.9); w=wood('e8b070','b8783c',1.2); w2=wood('f4c488','c8884c',1.2)
        [box((-W/2+.5+i,-.12,-1.2),(.95,.24,7.6),w if i%2 else w2,.05) for i in range(int(W))]; box((0,-.45,2.5),(W+20,.5,.4),wood('b87840','804c20',1.2),.05).name='plane'; [(lathe([(.40,-5),(.40,1.1),(.32,1.2),(.01,1.2)],wood('c08048','885024'),(x,0,2.6),22),tube([(x+.43*math.sin(a),.72+.03*a/6.28,2.6+.43*math.cos(a)) for a in np.linspace(0,12.56,30)],.06,mat('rope','fff0cc',.9),8)) for x in np.arange(-W/2+2.8,W/2,5.667)]
        T('shack',(-11.4,0,-2.8),6,1.55); T('palm',(-5.4,0,-2.4),20,1.7); T('nets',(-1.6,0,-1.4),0,1.4); T('umbrella',(3.6,0,-1.2),12,1.5); T('barrel',(6.6,0,-1.6),0,1.35); T('barrel',(8.0,0,-1.2),0,1.2); T('anchor',(10.4,0,-1.4),0,1.4); T('palm',(13.6,0,-2.4),190,1.55); T('nets',(15.8,0,-1.6),0,1.2)
    elif t==4:
        c='8c80e8' if not night else '6c84e0'; m=[mat(f'cn{i}',tuple(v*q for v in rgb(c)),.8,noise=(tuple(v*q*.66 for v in rgb(c)),1.3,.7,3),bump=(3.5,.35)) for i,q in enumerate((.82,.95,1.08))]; box((0,-.5,16),(W+20,1.,40),mat('cnf',tuple(v*.8 for v in rgb(c)),.4,.4,noise=('403890',.9,.6),coat=.2),0).name='plane'
        for i in range(int(W/2)): h=1.15 if i%2 else 1.35; box((-W/2+1+i*2,h/2-.1,-1.6),(1.94,h,1.4),m[(i*5)%3],.14)
        T('rack',(-11.8,1.2,-2.0),0,1.35); T('crystals',(-6.6,0,-.6),0,1.35); T('barrel',(-4.2,0,-.4),0,1.35); T('barrel',(-2.6,0,-.6),0,1.2); T('cheeses',(3.2,1.2,-2.0),0,1.35); T('crystals',(8.0,0,-.5),40,1.55); T('jar',(10.4,0,-.4),0,1.5); T('chest',(14.4,0,-.6),-8,1.4)
        for x,c2 in((-6.6,'60d0ff'),(8.0,'d080ff')): lamp0((x,2.2,1.4),c2,260,.4)
    elif t==5:
        s=soft('nsn','ffffff','b8d4ff',-1.5,1.6,.7); f=lambda x,z:.22*P2(x,W,2,z*.15)+.12*P2(x,W,3,z*.3); ground(s,W,-8,46,f)
        for i,(x,z,q) in enumerate(((-14.4,-2.8,1.9),(-10.8,-2.2,1.35),(3.0,-2.8,1.75),(12.2,-2.6,2.0),(15.6,-2.0,1.3))): T('pine',(x,-.1,z),i*50,q)
        T('snowman',(-5.8,0,-1.0),0,1.45); T('lamppost',(-1.4,0,-1.4),0,1.45); T('sled',(6.6,0,-1.0),-12,1.4); T('gifts',(8.8,0,-.8),0,1.3)
        for x in(-8.4,-3.4): T('fence',(x,-.05,-1.4),0,1.35,n=5)
        [ball((x,-.1,z),(q,q*.5,q*.6),s,28) for x,z,q in((-12,.4,1.6),(-7,.9,1.2),(1.4,.4,1.5),(5,.8,1.1),(10.4,.3,1.5),(16,.6,1.4))]
        if night: lamp0((-1.4,4.4,.2),'ffc060',300,.4)
lamp0=TH.lamp0
def cloud(i,k,p):
    """a heap of white puffs, flat below: 3 to 1"""
    MATS.clear(); begin(int(os.environ.get('SPP','40'))); sky('a8c4f4','ffffff','90a4d8',.62); sun((.55,-1.,-.45),'fffaf0',3.0,14); r=R_(i*7+3); m=mat('cl','ffffff',1.,.0); n=(17,13,20)[i]; w=(3.0,2.2,3.3)[i]
    for j in range(n):
        t=(j+.5)/n*2-1; q=(.34+.62*(1-t*t)**.8*r.uniform(.75,1.1)); ball((t*w,.10+q*.55,r.uniform(-.3,.3)),(q*1.06,q,q*.8),m,40)
        if abs(t)<.62: q2=q*r.uniform(.62,.85); ball((t*w*.8+r.uniform(-.2,.2),q*1.05+q2*.35,r.uniform(-.4,.1)),(q2*1.05,q2,q2*.8),m,40)
        q3=r.uniform(.22,.36); ball((t*w*1.05,.08+q3*.4,.55+r.uniform(0,.2)),(q3*1.4,q3,q3),m,32)
    box((0,-.9,0),(20,1.,8),m,0).hide_render=True; camera(0,.95,8.6,0); return shoot(256*k,84*k,p)
def go(d,layer,t,night,k):
    if t==6:
        MATS.clear(); begin(int(os.environ.get('SPP','40'))); W=36.; sky('9078d8','8068c8','402868',.62); hall(W); ppu=W0/W; camera(0,(190-H0/2)/ppu,W,5); a=shoot(W0*k,H0*k,f'{d}/hall.png'); return
    if layer=='cloud': cloud(t,k,f'{d}/cloud{t}.png'); return
    TH.NIGHT[0]=night; MATS.clear(); begin(int(os.environ.get('SPP','40'))); W=WD[layer][t]; E=40; light(t,night,layer); dict(far=far,mid=mid,near=near)[layer](t,W,night); wrap(W); ppu=W0/W; camera(E/2/ppu,(FLOOR-H0/2)/ppu,(W0+E)/ppu,8 if t else 5); p=f'{d}/{layer}{t}{night}.png'; a=shoot((W0+E)*k,H0*k,p)
    from PIL import Image; m=np.linspace(0,1,E*k)[None,:,None]; o=a[:,:W0*k].copy(); p_=a[:,W0*k:]; al=p_[...,3:]*(1-m)+o[:,:E*k,3:]*m; o[:,:E*k,:3]=(p_[...,:3]*p_[...,3:]*(1-m)+o[:,:E*k,:3]*o[:,:E*k,3:]*m)/np.maximum(al,1e-4); o[:,:E*k,3:]=al; Image.fromarray(np.uint8(np.clip(o,0,1)*255+.5)).save(p)
if __name__=='__main__':
    import time
    for j in sys.argv[3:]: t0=time.time(); go(sys.argv[1],j[:-2],int(j[-2]),int(j[-1]),int(sys.argv[2])); print(j,round(time.time()-t0,1),'s',flush=True)
