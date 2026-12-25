"""Shaggy's moves for the 3DS: key poses with soft curves between them, feet that stay where they are put, and a tail and ears that swing after him.
A pose: p, r = where the body is and how it is turned (degrees; +x nose down, +y to his left); hip, chest, head; L = 1: the head keeps looking ahead whatever the body does; eL, eR ears; tail = four joints;
fl fr hl hr = each paw: (outwards, up, forward, how far the toes point down) from where it stands at rest; G = 1: on the ground, 0: carried along by the body (Gf, Gh for front and hind)"""
import numpy as np
from kit import rot,smooth,norm
from scipy.interpolate import PchipInterpolator
sin,cos,pi=np.sin,np.cos,np.pi; S=lambda t,p=0:sin(2*pi*(t+p)); C=lambda t,p=0:cos(2*pi*(t+p)); A=lambda *v:np.array(v,float)
PAW=dict(fpL=('fdL',(.167,.10,.262)),fpR=('fdR',(-.167,.10,.262)),hpL=('hdL',(.181,.10,-.358)),hpR=('hdR',(-.181,.10,-.358)))      # paws that bend
FEET=dict(fl=('chest','fuL','fdL','fpL',1),fr=('chest','fuR','fdR','fpR',1),hl=('hip','huL','hdL','hpL',-1),hr=('hip','huR','hdR','hpR',-1))
SHAPE=dict(p=3,r=3,hip=3,chest=3,head=3,L=1,eL=3,eR=3,tail=12,fl=4,fr=4,hl=4,hr=4,Gf=1,Gh=1); BASE=dict(L=1.,Gf=1.,Gh=1.)
def T(a,b=0,s=0,w=0): return [(a,s*.5,0),(b,s,w),(b,s,w),(b*1.2,s,w)]
def flat(d):
    d=dict(d); g=d.pop('G',None)
    if g is not None: d.setdefault('Gf',g); d.setdefault('Gh',g)
    bad=set(d)-set(SHAPE); assert not bad,bad; return np.concatenate([np.broadcast_to(np.asarray(d.get(k,BASE.get(k,0.)),float).ravel() if k in d or k in BASE else np.zeros(n),(n,)) for k,n in SHAPE.items()])
def split(v):
    o={}; i=0
    for k,n in SHAPE.items(): o[k]=v[i:i+n]; i+=n
    return o
def orth(M):
    u,_,w=np.linalg.svd(M); q=u@w; return q if np.linalg.det(q)>0 else u@np.diag([1,1,-1])@w
def keys(K,loop,base=None):
    t=A(*[k[0] for k in K]); V=np.stack([flat({**(base or {}),**k[1]}) for k in K])
    if loop: assert t[0]==0 and t[-1]<1; n=len(t); t=np.concatenate([t-1,t,t+1,[2.]]); V=np.concatenate([V,V,V,V[:1]])
    f=PchipInterpolator(t,V); return lambda x:split(f(x))
def about(rx,q=(0,0,0),J=(0,.56,-.05)):
    """body turned about his feet instead of his middle -> p"""
    J=A(*J); return tuple(rot(rx,0,0)@J-J+A(*q))
def basis(d,side): d=norm(d); s=norm(side-d*(side@d)); return np.stack([s,d,np.cross(s,d)],1)
def reach(H,G,la,lb,pole):
    """two bones from H towards G, the joint between them on the pole's side"""
    v=G-H; D=np.linalg.norm(v); u=v/max(D,1e-9); D=np.clip(D,abs(la-lb)*1.05+.02,(la+lb)*.998); a=(D*D+la*la-lb*lb)/(2*D); h=np.sqrt(max(la*la-a*a,0)); w=pole-u*(pole@u); w=norm(w); return H+u*a+w*h,H+u*D
class Rig:
    def __init__(s,J): s.J=J; s.P={k:A(*v[1]) for k,v in J.items()}; s.names=list(J)
    def out(s,W): return [np.vstack([W[j][0].T,(W[j][1]-W[j][0]@s.P[j])[None]]) for j in s.names]
    def kid(s,W,j,R,move=0): q=s.J[j][0]; Rp,Tp=W[q]; W[j]=(Rp@R,Tp+Rp@(s.P[j]-s.P[q]+move))
    def pose(s,d):
        W={}; Rb=rot(*d['r']); W['root']=(Rb,s.P['root']+d['p']); s.kid(W,'hip',rot(*d['hip'])); s.kid(W,'chest',rot(*d['chest'])); L=d['L'][0]; Rc=W['chest'][0]; Rw=rot(0,d['r'][1],0)@rot(*d['head']); s.kid(W,'head',Rc.T@orth((1-L)*Rc@rot(*d['head'])+L*Rw)) if 1e-3<L else s.kid(W,'head',rot(*d['head']))
        s.kid(W,'earL',rot(*d['eL'])); s.kid(W,'earR',rot(*d['eR']))
        for i in range(4): s.kid(W,f't{i+1}',rot(*d['tail'][i*3:i*3+3]))
        if 'dirs' in d:      # lying round him on the floor: which way each piece goes
            H,Tp=W['hip']; at=Tp+H@(s.P['t1']-s.P['hip'])
            for i,v in enumerate(d['dirs']):
                a=s.P[f't{i+1}']; b=s.P[f't{i+2}'] if i<3 else A(0,1.33,-.70); l=np.linalg.norm(b-a); v=norm(A(*v)); y=np.clip((.100-at[1])/l,-.93,.93); h=norm(A(v[0],0,v[2])); v=h*np.sqrt(1-y*y)+A(0,y+(v[1] if i==3 else 0),0); v=norm(v); W[f't{i+1}']=(basis(v,np.cross(A(0,1,0),-h))@basis(b-a,A(1,0,0)).T,at.copy()); at=at+v*l
        for k,(par,u,l,paw,pole) in FEET.items():
            o=d[k]; x=1 if u[-1]=='L' else -1; G=d['Gf' if k[0]=='f' else 'Gh'][0]; F=s.P[paw]+A(o[0]*x,o[1],o[2]); r=s.P['root']; a=r+d['p']+Rb@(F-r); goal=G*F+(1-G)*a; Rp,Tp=W[par]; H=Tp+Rp@(s.P[u]-s.P[par]); la=np.linalg.norm(s.P[l]-s.P[u]); lb=np.linalg.norm(s.P[paw]-s.P[l]); side=Rp@A(1,0,0); K,E=reach(H,goal,la,lb,Rp@A(.0,0,pole)); 
            for j,q0,q1,n0,n1 in((u,s.P[u],s.P[l],H,K),(l,s.P[l],s.P[paw],K,E)): W[j]=(basis(n1-n0,side)@basis(q1-q0,A(1,0,0)).T,n0)
            W[paw]=(orth(G*rot(0,d['r'][1],0)+(1-G)*Rb+1e-6*np.eye(3))@rot(o[3],0,0),E)
        return W
def spring(X,V,w,z,dt,loop):
    """X (frames, n): what the muscles want; V: what the body's swing adds; -> what the soft part does"""
    N=len(X); Y=X+V; x=Y[0].copy(); v=0*x; o=np.zeros_like(X); k=6
    for c in range(4 if loop else 1):
        for i in range(N):
            for _ in range(k): v=v+(w*w*(Y[i]-x)-2*z*w*v)*dt/k; x=x+v*dt/k
            o[i]=x
    return o
def turn(R,dt,loop):
    """how fast something turns (its own axes, degrees a second)"""
    N=len(R); o=np.zeros((N,3))
    for i in range(N): a,b=(R[i-1],R[(i+1)%N]) if loop else (R[max(0,i-1)],R[min(N-1,i+1)]); D=a.T@b; o[i]=np.degrees(A(D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1])/2)/(2*dt)
    return o
def soft(tail,ears,Rh,Rk,Hy,dt,loop,k=1.):
    """tail (N 12) and ears (N 6) swing after the hips and the head"""
    w=np.clip(turn(Rh,dt,loop),-420,420); h=np.clip(turn(Rk,dt,loop),-420,420); vy=np.gradient(Hy)/dt; vy=np.clip(vy,-3,3); d=np.zeros_like(tail); e=np.zeros_like(ears)
    for i in range(4): f=(.35,.8,1.,1.2)[i]*k; d[:,i*3]=-f*(w[:,0]*.030+vy*5.); d[:,i*3+1]=-f*w[:,1]*.035; d[:,i*3+2]=-f*w[:,2]*.03
    for i in(0,1): e[:,i*3]=-h[:,0]*.030-vy*5.; e[:,i*3+2]=-h[:,2]*.03
    t=np.concatenate([spring(tail[:,i*3:i*3+3],d[:,i*3:i*3+3],(24,19,16,14)[i],.50,dt,loop) for i in range(4)],1); return t,tame(spring(ears,e,34,.42,dt,loop))
def tame(e): return np.tanh(e/38.)*38.                                                       # ears never fold down onto the head
def make(m,name,n,fn,loop=True,rate=2,sw=1.):
    g=Rig(m.J); N=n*rate; D=[fn(i/N if loop else i/(N-1)) for i in range(N)]; X=[d.pop('dirs',None) for d in D]; D=[d if isinstance(d.get('p'),np.ndarray) and len(d)==len(SHAPE) else split(flat(d)) for d in D]; [d.update(dirs=x) for d,x in zip(D,X) if x]; W=[g.pose(d) for d in D]; dt=1/(30*rate)
    t,e=soft(np.stack([d['tail'] for d in D]),np.stack([np.concatenate([d['eL'],d['eR']]) for d in D]),[w['hip'][0] for w in W],[w['head'][0] for w in W],np.array([w['hip'][1][1] for w in W]),dt,loop,sw)
    for d,a,b in zip(D,t,e): d['tail'],d['eL'],d['eR']=a,b[:3],b[3:]
    m.anims.append((name,np.array([g.out(g.pose(d)) for d in D]),loop)); m.rate={**m.rate,name:rate}
def old(m,name,n,fn,loop,rate=2):
    """a move of the DS version, twice as fine, with paws that give and a tail and ears that swing"""
    g=Rig(m.J); N=n*rate; dt=1/(30*rate); D=[]
    for i in range(N): D.append({k:v if not np.isscalar(v[0]) else (v,(0,0,0)) for k,v in fn(i/N if loop else i/(N-1)).items()})
    ang=lambda k:np.array([d.get(k,((0,0,0),))[0] for d in D],float); r={k:ang(k) for k in m.J}
    def world(r):
        F=[]
        for i,d in enumerate(D):
            q=d.get('',((0,0,0),(0,0,0))); G=rot(*q[0]); W={}
            for j in m.J:
                R=rot(*r[j][i]); mv=A(*d[j][1]) if j in d else 0
                if m.J[j][0] is None: W[j]=(G@R,G@(g.P[j]+mv)+A(*q[1]))
                else: g.kid(W,j,R,mv)
            F.append(W)
        return F
    W=world(r); t,e=soft(np.concatenate([r[f't{i}'] for i in range(1,5)],1),np.concatenate([r['earL'],r['earR']],1),[w['hip'][0] for w in W],[w['head'][0] for w in W],np.array([w['hip'][1][1] for w in W]),dt,loop,.7)
    for i in range(4): r[f't{i+1}']=t[:,i*3:i*3+3]
    r['earL'],r['earR']=e[:,:3],e[:,3:]
    for a,b,c in(('fdL','fuL','fpL'),('fdR','fuR','fpR'),('hdL','huL','hpL'),('hdR','huR','hpR')): s_=(r[a]+r[b])[:,:1]; v=np.gradient(s_[:,0]); v=(np.roll(s_[:,0],-1)-np.roll(s_[:,0],1))/2 if loop else v; r[c]=np.stack([spring((12-.9*np.clip(v*rate,-22,22))[:,None],0*s_,30,.6,dt,loop)[:,0],0*v,0*v],1)
    m.anims.append((name,np.array([g.out(w) for w in world(r)]),loop)); m.rate={**m.rate,name:rate}
def step(t,on,ahead,back,lift,push=34,air=58,land=-14):
    """one paw over a stride: planted from t = 0 to `on`, then lifted and brought forward -> up, forward, toes"""
    t%=1
    if t<on: q=t/on; z=ahead+(back-ahead)*q; h=smooth(.62,1,q); return h*.055,z,push*h+land*(1-smooth(0,.16,q))
    q=(t-on)/(1-on); z=back+(ahead-back)*smooth(-.10,1.0,q)*1.; z=back+(ahead-back)*(q*q*(3-2*q)); return .055*(1-q)**2+lift*sin(pi*q**.85),z,push+(air-push)*sin(pi*min(1,q*1.25))*(q<.8)+(land-push)*smooth(.35,1,q)
def moves(m,ds):
    """all of them, in the order of the DS version (ds: its (name, frames, function, loop))"""
    pulse=lambda t,c,w:np.exp(-((((t-c+.5)%1)-.5)/w)**2); f=lambda x,s:(x[0],x[1],x[2],x[3])
    def idle(t):
        b=S(2*t); w=S(t); look=16*(smooth(.30,.36,t)-smooth(.52,.58,t))-13*(smooth(.70,.75,t)-smooth(.90,.95,t))
        return dict(p=(.018*w,-.010+.013*b,0),r=(.6*b,0,1.5*w),hip=(-1.2*b,0,-3.0*w),chest=(2.6*b,0,2.2*w),head=(-2.4*b+3*abs(look)/16,look*1.25,4.5*w),eL=(0,0,-13*pulse(t,.40,.012)-9*pulse(t,.44,.010)),eR=(0,0,14*pulse(t,.80,.012)),tail=[(2+4*b,12*w,0),(5*b,21*S(t,-.10),0),(6*b,27*S(t,-.20),0),(8+12*S(2*t,-.2),34*S(t,-.30),0)])
    make(m,'idle',72,idle)
    def walk(t):
        d={}
        for k,ph in(('hl',0),('fl',.75),('hr',.5),('fr',.25)): u,z,a=step(t+ph,.58,.17,-.18,.125 if k[0]=='f' else .100); d[k]=(-.035,u,z+(0 if k[0]=='f' else .02),a)
        return dict(p=(.020*S(t,.10),-.020+.026*C(2*t,.05),0),r=(2.2*S(2*t),0,2.4*S(t)),hip=(3*S(2*t,.1),7*S(t,.0),6.5*S(t,.1)),chest=(3*S(2*t,.35),-7*S(t,.0),-5*S(t,.05)),head=(5*S(2*t,.2)+1,3*S(t),3.5*S(t)),eL=(-4+5*S(2*t,.1),0,0),eR=(-4+5*S(2*t,.1),0,0),tail=[(10+4*S(2*t),9*S(t),0),(-6+7*S(2*t,-.05),17*S(t,-.12),0),(-4+8*S(2*t,-.15),23*S(t,-.24),0),(8+13*S(2*t,-.25),28*S(t,-.36),0)],**d)
    make(m,'walk',16,walk)
    def run(t):      # a gallop: hind legs push him off, he flies stretched out, lands on the front paws, gathers with a round back
        d={}
        for k,ph in(('hl',-.02),('hr',-.10),('fl',-.44),('fr',-.54)): u,z,a=step(t+ph,.27,.36,-.36,.165 if k[0]=='f' else .15,46,86,-24); d[k]=(-.062 if k[0]=='f' else .085,u,z+(.0 if k[0]=='f' else .08),a)
        g=C(t,.03); q=C(t,-.36)                                               # g = 1: gathered; q = 1: stretched
        return dict(p=(0,-.045+.050*C(2*t,.06)+.020*S(t,.1),.03*S(t,-.1)),r=(-9*S(t,.02),0,1.5*S(t)),hip=(-19*g+9*q,0,0),chest=(15*g-9*q,0,-1.5*S(t)),head=(5-4*S(t,.05),0,0),L=.82,eL=(-30+6*q,0,-6),eR=(-30+6*q,0,6),tail=[(-20+14*S(t,.1),0,0),(-20+14*S(t,-.02),4*S(t),0),(-16+18*S(t,-.14),5*S(t,-.1),0),(-6+22*S(t,-.26),6*S(t,-.2),0)],**d)
    make(m,'run',14,run)
    AIR=dict(G=0,L=.6)
    make(m,'jump',12,keys([
        (0,dict(p=(0,-.07,0),r=(-10,0,0),hip=(-14,0,0),chest=(10,0,0),head=(2,0,0),fl=(0,.03,.06,20),fr=(0,.01,.02,14),hl=(0,0,.05,0),hr=(0,0,.02,0),eL=(-24,0,0),eR=(-24,0,0),tail=T(-26,-18),**AIR)),
        (.20,dict(p=(0,.05,.03),r=(-36,0,0),hip=(16,0,0),chest=(-16,0,0),head=(-10,0,0),fl=(.02,.25,.28,30),fr=(.0,.20,.22,40),hl=(0,-.02,-.20,64),hr=(0,-.02,-.17,66),eL=(-34,0,-6),eR=(-34,0,6),tail=T(-34,-22),**AIR)),
        (.55,dict(p=(0,.07,.02),r=(-26,0,0),hip=(4,0,0),chest=(-4,0,0),head=(-2,0,0),fl=(.01,.25,.14,78),fr=(.0,.20,.18,58),hl=(0,.05,-.17,62),hr=(0,.10,-.05,44),eL=(-18,0,-3),eR=(-18,0,3),tail=T(-14,-6,10),**AIR)),
        (1,dict(p=(0,.05,0),r=(-9,0,0),hip=(-16,0,0),chest=(14,0,0),head=(5,0,0),fl=(.02,.20,.09,70),fr=(.02,.16,.13,54),hl=(.02,.14,.06,30),hr=(.02,.17,.10,24),eL=(0,0,0),eR=(0,0,0),tail=T(10,8,-8),**AIR))],0),False)
    def fall(t): b=S(t); c=S(t,.25); return dict(p=(0,.02,0),r=(11+2.5*b,0,3.5*c),hip=(-6+3*c,0,4*b),chest=(-6-3*c,0,-4*b),head=(9+2*b,0,4*c),fl=(.095,.065+.055*b,.14+.060*c,-16-22*c),fr=(.095,.065-.055*b,.12-.060*c,-16+22*c),hl=(.07,.075+.045*c,.03-.070*b,18+22*b),hr=(.07,.080-.045*c,-.01+.070*b,18-22*b),eL=(16+5*S(2*t),0,12),eR=(16+5*S(2*t,.3),0,-12),tail=[(26,14*b,0),(20+10*c,22*S(t,-.1),0),(14+13*S(t,.1),28*S(t,-.2),0),(8+16*S(t),34*S(t,-.3),0)],G=0,L=.6)
    make(m,'fall',10,fall)
    tuck=dict(G=0,L=0,head=(38,0,0),hip=(-34,0,0),chest=(34,0,0),fl=(.01,.21,.0,80),fr=(.01,.19,.02,80),hl=(-.02,.20,.20,30),hr=(-.02,.18,.22,30),eL=(-22,0,0),eR=(-22,0,0),tail=T(27,18)); opn=dict(G=0,L=0,head=(6,0,0),hip=(-6,0,0),chest=(6,0,0),fl=(.03,.15,.14,50),fr=(.03,.12,.17,50),hl=(.03,.06,-.08,56),hr=(.03,.08,-.05,56),eL=(-30,0,-8),eR=(-30,0,8),tail=T(10,10))
    kf=keys([(0,opn),(.20,tuck),(.70,tuck),(.86,{**opn,'hip':(-14,0,0),'chest':(14,0,0)})],1)
    def flip(t): d=kf(t); d['r']=A(-360*(t-.055*S(t)),0,6*S(t)); d['p']=A(0,.09+.03*S(t),0); return d
    make(m,'flip',14,flip,True,3,.35)
    # one paw drawn far back, then a slap right across in front of him while the others hold the floor
    make(m,'swipe',10,keys([
        (0,dict(p=(0,-.02,0),tail=T(0,0),eL=(-8,0,0),eR=(-8,0,0))),
        (.20,dict(p=(.035,-.045,-.07),r=(-13,-22,3),hip=(0,12,0),chest=(-12,-22,-6),head=(3,14,-4),fr=(.21,.40,-.02,46),fl=(.03,0,.05,0),hl=(.03,0,.03,0),hr=(.05,0,-.05,10),eL=(-30,0,-6),eR=(-30,0,6),tail=T(-14,-8,26))),
        (.36,dict(p=(.01,-.02,.05),r=(-9,4,0),hip=(0,2,0),chest=(-12,4,3),head=(5,-3,2),fr=(.10,.42,.34,-26),fl=(.03,0,.04,4),hl=(.03,0,.0,8),hr=(.05,0,-.05,30),eL=(-36,0,-8),eR=(-36,0,8),tail=T(-6,-6,-6))),
        (.50,dict(p=(-.045,-.045,.09),r=(0,24,-5),hip=(0,-10,0),chest=(0,26,8),head=(6,-15,6),fr=(-.30,.27,.24,24),fl=(.04,0,.02,10),hl=(.04,0,-.03,16),hr=(.04,.02,-.06,42),eL=(-28,0,-6),eR=(-28,0,6),tail=T(4,6,-34))),
        (.68,dict(p=(-.035,-.05,.06),r=(2,20,-4),hip=(0,-8,0),chest=(4,18,6),head=(5,-12,4),fr=(-.24,.13,.16,40),fl=(.03,0,.02,6),hl=(.03,0,-.01,8),hr=(.03,.01,-.03,22),eL=(-14,0,0),eR=(-14,0,0),tail=T(4,6,-26))),
        (1,dict(p=(0,-.015,.01),tail=T(0,0,-6)))],0),False,3)
    def pounce(t): b=S(t); c=C(t); return dict(p=(0,.10,0),r=(76+2*b,0,2*c),hip=(-10+2*c,0,0),chest=(-10,0,0),head=(-42+2*b,0,2*c),L=0,G=0,fl=(.035+.01*b,.10,.42,-34),fr=(.035-.01*b,.07,.40,-34),hl=(.05,.03+.02*c,-.17,60+8*b),hr=(.05,.05-.02*c,-.14,60-8*b),eL=(-40+7*S(2*t),0,-10),eR=(-40+7*S(2*t,.4),0,10),tail=[(4,8*b,0),(8+6*c,14*S(t,-.12),0),(6+9*S(t,.13),18*S(t,-.24),0),(4+12*S(t),24*S(t,-.36),0)])
    make(m,'pounce',8,pounce)
    def hurt(t): b=S(t); c=C(t); return dict(p=(0,.07+.02*abs(b),-.02),r=(-30+4*c,5*b,9*b),hip=(-22+5*c,6*b,0),chest=(20-5*c,-6*b,-6*b),head=(-14+7*c,-7*b,10*b),L=.15,G=0,fl=(.17+.03*b,.26+.05*c,.12+.05*b,-24+18*c),fr=(.17-.03*b,.26-.05*c,.12-.05*b,-24-18*c),hl=(.12,.10+.05*b,.16+.04*c,-16+16*b),hr=(.12,.10-.05*b,.16-.04*c,-16-16*b),eL=(18,0,34+7*c),eR=(18,0,-34-7*c),tail=[(34,14*b,0),(-46,22*S(t,-.1),0),(48,26*S(t,-.2),0),(-40,30*S(t,-.3),0)])
    make(m,'hurt',10,hurt)
    # knocked out, with all the drama of a cat: flung up in a star, down on his hind legs, reeling round with the stars, a paw to his brow, over backwards like a plank, a bounce, four stiff legs in the air, a last twitch, and one after the other they drop; the tail comes last
    st=lambda **k:{**dict(L=0,Gf=0,Gh=1,r=(-68,0,0),p=(0,.10,-.27),hip=(-4,0,0),chest=(4,0,0),head=(60,0,0),fl=(.02,.03,-.10,50),fr=(.02,.03,-.10,50),hl=(.03,0,.04,0),hr=(.03,0,.04,0),eL=(10,0,14),eR=(10,0,-14),tail=T(40,10)),**k}
    fly=lambda **k:{**dict(L=0,G=0,r=(-46,0,0),p=(0,.34,-.10),hip=(8,0,0),chest=(-10,0,0),head=(30,0,0),fl=(.24,.22,.12,-30),fr=(.24,.22,.12,-30),hl=(.20,.08,-.06,10),hr=(.20,.08,-.06,10),eL=(-10,0,20),eR=(-10,0,-20),tail=T(-10,-24)),**k}
    bk=lambda **k:{**dict(L=0,G=0,r=(-168,0,0),p=(0,-.29,-.30),hip=(-6,0,0),chest=(20,0,0),head=(56,0,0),fl=(.0,.02,-.02,20),fr=(.0,.02,-.02,20),hl=(.0,.03,.04,20),hr=(.0,.03,.04,20),eL=(-6,0,10),eR=(-6,0,-10),tail=T(-62,-26)),**k}
    f=lambda n:n/111.; stiff=dict(fl=(-.02,-.07,-.04,-30),fr=(-.02,-.07,-.04,-30),hl=(-.01,-.09,.10,-30),hr=(-.01,-.09,.10,-30)); limp=dict(fl=(.20,.22,.06,60)),dict(fr=(.20,.22,.04,60)),dict(hl=(.15,.16,-.02,50)),dict(hr=(.15,.16,-.02,50))
    m1,m2,m3,m4={**stiff,**limp[0]},{**stiff,**limp[0],**limp[1]},{**stiff,**limp[0],**limp[1],**limp[2]},{**limp[0],**limp[1],**limp[2],**limp[3]}
    make(m,'dead',112,keys([
        (0,dict(L=0,G=0,p=(0,.02,0),r=(-10,0,0),head=(-10,0,0),fl=(.06,.06,.06,10),fr=(.06,.06,.06,10),hl=(.04,.02,.03,10),hr=(.04,.02,.03,10),eL=(20,0,20),eR=(20,0,-20),tail=T(20,14))),
        (f(5),fly()),(f(7),fly(p=(0,.40,-.12),r=(-48,0,7))),(f(9),fly(p=(0,.42,-.12),r=(-48,0,-7))),(f(11),fly(p=(0,.38,-.14),r=(-50,0,4))),
        (f(17),st(p=(0,-.06,-.22),r=(-58,0,0),head=(48,0,0),hl=(.07,0,.06,0),hr=(.07,0,.06,0))),
        (f(23),st(p=(.03,.11,-.27),r=(-70,10,-8),head=(60,-8,10),hr=(.05,.07,.06,20))),
        (f(31),st(p=(-.05,.08,-.25),r=(-66,-14,12),head=(52,14,-20),hl=(.07,.08,.04,24),fl=(.10,.05,-.06,60),tail=T(40,10,-20))),
        (f(39),st(p=(.06,.08,-.29),r=(-72,16,-15),head=(60,-12,20),hr=(.09,.09,.06,24),fr=(.12,.05,-.06,60),tail=T(44,10,24))),
        (f(47),st(p=(-.05,.07,-.26),r=(-66,-12,15),head=(50,12,-24),hl=(.09,.08,.02,24),fl=(.12,.05,-.08,60),tail=T(44,10,-24))),
        (f(54),st(p=(.0,.11,-.28),r=(-74,4,2),head=(60,-4,6),fr=(.06,.22,.20,40),fl=(.10,.04,-.02,30),tail=T(52,14,10))),
        (f(59),st(p=(.0,.12,-.31),r=(-84,6,3),chest=(-8,0,0),head=(50,-14,12),fr=(-.01,.31,.38,60),fl=(.22,.02,.10,-10),tail=T(60,18,10))),
        (f(67),st(p=(.0,.12,-.34),r=(-90,7,4),chest=(-12,0,0),head=(44,-18,16),fr=(-.01,.32,.40,60),fl=(.24,.02,.14,-20),tail=T(66,26,50))),
        (f(72),bk(Gh=.5,r=(-122,3,2),p=(0,.14,-.42),chest=(0,0,0),head=(40,-6,6),fr=(.10,.20,.20,10),fl=(.20,.05,.14,-20),tail=T(-30,-34,110))),(f(74.5),bk(p=(0,-.01,-.36),r=(-150,0,0),chest=(6,0,0),head=(50,0,0),tail=T(-94,-50,20),**stiff)),
        (f(76),bk(chest=(16,0,0),tail=T(-92,-48,0),**stiff)),(f(79),bk(p=(0,-.18,-.31),head=(48,0,0),tail=T(-40,-24),**stiff)),(f(82),bk(tail=T(-50,-24),**stiff)),(f(84),bk(p=(0,-.265,-.30),tail=T(-48,-22),**stiff)),(f(86),bk(tail=T(-46,-22),**stiff)),
        (f(89),bk(tail=T(-46,-22),**{**stiff,'hl':(-.01,.06,.04,50),'fr':(-.02,.05,.0,50)})),(f(90.5),bk(tail=T(-46,-22),**stiff)),(f(92),bk(tail=T(-46,-22),**{**stiff,'hl':(-.01,.04,.04,40),'fr':(-.02,.03,.0,40)})),(f(94),bk(tail=T(-46,-22),**stiff)),
        (f(96),bk(tail=T(-46,-22),**m1)),(f(98),bk(head=(56,0,7),tail=T(-46,-22),**m2)),(f(100),bk(head=(56,0,9),tail=T(-90,-20),**m3)),(f(102),bk(head=(56,0,10),tail=T(-96,-18),**m4)),(f(105),bk(head=(56,0,10),tail=T(-92,-18),**m4)),
        (1,bk(head=(56,0,10),tail=T(-44,-22),**m4))],0),False)
    def skid(t): b=S(t); c=C(t); return dict(p=(0,-.150+.006*b,-.10),r=(-20+1.2*b,0,1.2*c),hip=(-10,0,1.5*b),chest=(8+1*c,0,-1.5*b),head=(1.5*b-3,0,2*c),fl=(.05,.035+.006*b,.23,-30),fr=(.05,.035-.006*b,.16,-30),hl=(.05,.012+.006*c,.24,-20),hr=(.05,.012-.006*c,.17,-20),eL=(18+5*b,0,8),eR=(18+5*c,0,-8),tail=[(30,8*b,0),(20+5*b,14*S(t,-.12),0),(14+8*S(t,-.1),18*S(t,-.24),0),(6+10*S(t,-.2),22*S(t,-.36),0)])
    make(m,'skid',8,skid)
    # ---- on walls, trunks and ledges. The rules keep him .42 of a block from the wall: that is WZ here, and every sole lies exactly in that plane, so he neither hangs in the air nor goes through
    WZ=.42*4096/2700; FZ=WZ-.10-.262; HZ=WZ-.10+.358; LY=1.05*4096/2700; RZ=WZ-.255+.05                        # how far forward front and hind paws go to touch it; how high the ledge is that he hangs from; how close his belly comes
    tl=lambda b,k=1.:[(36,8*b*k,0),(22,12*b*k,0),(12,16*b*k,0),(-8,20*b*k,0)]
    def upright(y,**k): return {**dict(p=(0,y-.56,RZ),r=(-82,0,0),hip=(-4,0,0),chest=(2,0,0),L=0,head=(26,0,0),G=1,eL=(-16,0,-6),eR=(-16,0,6)),**k}
    def paw(t,on,hi,lo):      # up a wall: the claws hold while the body goes past, then the paw lets go and reaches up
        t%=1
        if t<on: return hi+(lo-hi)*t/on,0
        q=(t-on)/(1-on); return lo+(hi-lo)*(q*q*(3-2*q)),.10*sin(pi*q)
    def grip(t):
        Y=.80; d={}; b=S(t,.05)
        for k,ph in(('fl',0),('hr',.06),('fr',.5),('hl',.56)): h=Y+(.28 if k[0]=='f' else -.24); u,a=paw(t+ph,.54,h+(.35 if k[0]=='f' else .06),h+(-.11 if k[0]=='f' else -.37)); d[k]=(.125 if k[0]=='f' else .07,u-.10,(FZ if k[0]=='f' else HZ)-a,-88+a*160)
        return upright(Y+.015*C(2*t),r=(-82,0,5*b),hip=(-4,0,-7*b),chest=(2,0,6*b),head=(26+2*C(2*t),0,-5*b),tail=tl(S(t,-.1)),**d)
    make(m,'grip',12,grip)
    def across(x0,w,t,on):      # sideways, towards -x
        t%=1
        if t<on: return x0-w+2*w*t/on,0
        q=(t-on)/(1-on); return x0+w-2*w*(q*q*(3-2*q)),.09*sin(pi*q)
    def side(t):
        Y=.80; d={}; b=S(t)
        for k,ph in(('fr',0),('hr',.12),('fl',.5),('hl',.62)): x=1 if k[1]=='l' else -1; u,a=across(0,.105,t+ph,.56); d[k]=((.06 if k[0]=='f' else .10)+x*u,Y+(.28+.20 if k[0]=='f' else -.24-.16)-.10,(FZ if k[0]=='f' else HZ)-a,-88+a*160)
        return upright(Y+.012*C(2*t),r=(-82,0,3*b),hip=(-4,0,-4*b),chest=(2,0,3*b),head=(24,0,8),tail=tl(S(t,-.1),1.4),**d)
    make(m,'side',9,side)
    # sliding down a wall he has jumped at: claws out, paws slip and catch again, hind legs tread for a hold
    def wall(t):
        Y=.80; b=S(t); c=C(t); sl=lambda p:(lambda q:.075*(q/.8 if q<.8 else 1-smooth(.8,1,q)))((t+p)%1)
        return upright(Y+.01*c,r=(-80+1.5*c,0,2.5*b),hip=(-2,0,-4*b),head=(20+2*c,10*S(t,.1),-2*b),fl=(.09,Y+.28+.24+sl(0)-.10,FZ,-88),fr=(.09,Y+.28+.29+sl(.5)-.10,FZ,-88),hl=(.09,Y-.24-.20+.05*b-.10,HZ-.03*max(0,c),-84),hr=(.09,Y-.24-.13-.05*b-.10,HZ-.03*max(0,-c),-84),eL=(-24,0,-10),eR=(-24,0,10),tail=[(36,8*b,0),(22+4*c,14*S(t,-.1),0),(12,20*S(t,-.2),0),(-8,26*S(t,-.3),0)])
    make(m,'wall',14,wall)
    # hanging from a ledge: soles on top of it, belly to the wall, the hind legs feel for a hold one after the other
    def hang(t): b=S(t); c=C(t); Y=LY-.47; k=lambda p:max(0,S(t,p))**2; return upright(Y+.012*S(2*t),r=(-84,0,1.5*b),hip=(4,0,-3*b),head=(34+2*c,9*b,0),fl=(.0,LY,FZ+.20,0),fr=(.0,LY,FZ+.20,0),hl=(.02,Y-.24-.34+.10*k(0)-.10,HZ-.04*k(0),-66),hr=(.02,Y-.24-.34+.10*k(.5)-.10,HZ-.04*k(.5),-66),eL=(-10,0,-4),eR=(-10,0,4),tail=tl(S(t,-.1),1.8))
    make(m,'hang',32,hang)
    def shuffle(t):      # hand over hand along the ledge, the body swinging after
        d={}; b=S(t); Y=LY-.47
        for k,ph in(('fr',0),('fl',.5)): x=1 if k[1]=='l' else -1; u,a=across(0,.085,t+ph,.58); d[k]=(.02+x*u,LY+a*.8,FZ+.20-a*.3,-a*200)
        return upright(Y+.02*C(2*t),r=(-84,0,5*b),hip=(4,0,-9*S(t,-.06)),head=(32,0,6),hl=(.03,Y-.24-.32+.05*b-.10,HZ-.02,-66),hr=(.03,Y-.24-.32-.05*b-.10,HZ-.02,-66),tail=tl(S(t,-.15),2.),**d)
    make(m,'shuffle',10,shuffle)
    # up over the edge. The rules lift him in seven ticks and carry him .95 of a block forward in the next five: his front paws stay where they are on the ledge meanwhile, the hind ones run up the wall and hop onto it
    def climb(t):
        k=t*11; s=min(1,(k+1)/7); q=np.clip((k-6)/5,0,1); L_=LY*(1-s); e=smooth(0,1,s); X=.95*4096/2700*q; w=smooth(.35,.95,s); n=smooth(0,.9,q)
        hy=(LY-.47-.24-.34)*(1-s)+(-.30)*s; f=smooth(.38,1,q); g1=smooth(.05,.62,q); g2=smooth(.25,.82,q)
        fr=lambda o:(.02,L_+.10*sin(pi*smooth(.38+o,1,q)),(FZ+.20-X)*(1-smooth(.38+o,1,q)),12*sin(pi*smooth(.38+o,1,q)))
        hd=lambda g,o:(.03,(hy+o*(1-s)+.12*max(0,sin(pi*min(1,2*s+o*3)))-.10*0)*(1-g)+.16*sin(pi*g),(HZ-X)*(1-g),-70*(1-w)*(1-g)-30*w*(1-g)+20*sin(pi*g))
        y=(LY-.47)*(1-s)+.50*s; y=y+.12*sin(pi*s)*0-.05*sin(pi*n)
        return dict(p=(0,y-.56+.035*n,RZ*(1-w)+.16*w*(1-n)),r=(-84+52*w+32*n,0,3*sin(pi*s)),hip=(4-22*w*(1-n),0,0),chest=(2+10*w*(1-n),0,0),head=(4,0,0),L=w,G=1,fl=fr(0),fr=fr(.08),hl=hd(g1,.08),hr=hd(g2,0),eL=(-20*(1-n),0,0),eR=(-20*(1-n),0,0),tail=[(36-30*w,0,0),(22-14*w,8*sin(pi*s),0),(12,0,0),(-4,0,0)])
    make(m,'climb',12,climb,False,2,.4)
    # flat on the ground with his behind in the air, winding himself up for the leap
    def crouch(t): b=S(2*t); c=C(2*t); w=.35+.65*smooth(.0,.25,t)*(1-smooth(.85,1,t)); tr=lambda p:.020*max(0,sin(2*pi*(2*t+p)))*w; return dict(p=(.026*b*w,-.185+.004*c,.0),r=(7,0,0),hip=(6,4*b*w,-7*b*w),chest=(-3,-2*b*w,4*b*w),head=(6,-1.5*b*w,1.5*b*w),fl=(.03,0,.13,-4),fr=(.03,0,.09,-4),hl=(.03,tr(0),.10,8),hr=(.03,tr(.5),.07,8),eL=(-12,0,6),eR=(-12,0,-6),tail=[(-16,8*b*w,0),(-20,10*S(2*t,-.15),0),(2,18*S(2*t,-.3),0),(22,30*S(2*t,-.45),0)])
    make(m,'crouch',24,crouch)
    def sit(t):
        b=S(3*t); l=18*(smooth(.12,.17,t)-smooth(.33,.38,t))-20*(smooth(.52,.57,t)-smooth(.76,.81,t)); k=smooth(.56,.60,t)-smooth(.74,.78,t); fl=.5+.5*S(4*t)
        return dict(p=(0,-.092+.004*b,-.015),r=(-40+.5*b,0,0),hip=(-16,0,0),chest=(5+.8*b,0,0),head=(1-1.2*b+3*k,l,9*k-3*l/18),fl=(-.045,0,-.055,0),fr=(-.045,0,-.055,0),hl=(.055,.0,.20,0),hr=(.055,.0,.20,0),eL=(0,0,-14*pulse(t,.25,.009)-10*pulse(t,.28,.008)),eR=(0,0,14*pulse(t,.66,.009)),dirs=[(.45,0,-.9),(1,0,-.10),(.80,0,.80),(.30+.10*S(4*t),.22*fl,1)])
    make(m,'sit',96,sit)
    # curled up: chin on his paws, tail round him, the whole cat rising and falling with every breath
    def sleep(t): b=S(t); d=S(t,-.08); return dict(p=(0,-.252+.010*b,0),r=(-1.2*b,0,4),hip=(2,-20,0),chest=(4+1.6*b,16,0),head=(15-1.6*d,20,9),fl=(-.06,-.01,.12,4),fr=(-.02,-.01,.08,4),hl=(.05,.0,.22,0),hr=(.07,.0,.17,0),eL=(6,0,8-12*pulse(t,.55,.02)),eR=(6,0,-8),dirs=[(.55,0,-.85),(1,0,.15),(.42,0,1),(-.05,.03+.02*b,1)],L=.9)
    make(m,'sleep',84,sleep)
    def crawl(t):      # belly to the floor, elbows out, one diagonal pair after the other
        d={}
        for k,ph in(('hl',0),('fr',.04),('hr',.5),('fl',.54)): u,z,a=step(t+ph,.60,.13,-.13,.055,24,40,-8); d[k]=(.05,u,z+(.08 if k[0]=='f' else .10),a)
        return dict(p=(.012*S(t),-.200+.006*C(2*t),0),r=(2,0,2*S(t)),hip=(2,8*S(t),-5*S(t)),chest=(-3,-7*S(t),4*S(t)),head=(5+1.5*S(2*t),0,0),eL=(-14,0,4),eR=(-14,0,-4),tail=[(-14,8*S(t),0),(4,12*S(t,-.12),0),(6,16*S(t,-.24),0),(8,20*S(t,-.36),0)],**d)
    make(m,'crawl',16,crawl)
    make(m,'slam',12,keys([(0,dict(L=.5,G=0,tail=T(0,0),fl=(0,.04,0,20),fr=(0,.04,0,20),hl=(0,.04,0,20),hr=(0,.04,0,20))),
        (.40,dict(p=(0,.17,0),r=(-10,0,0),hip=(-26,0,0),chest=(26,0,0),head=(10,0,0),L=.3,G=0,fl=(-.02,.24,.05,70),fr=(-.02,.22,.07,70),hl=(.03,.19,.05,34),hr=(.03,.21,.03,34),eL=(-26,0,0),eR=(-26,0,0),tail=T(30,20))),
        (.60,dict(p=(0,.20,0),r=(-6,0,0),hip=(-22,0,0),chest=(22,0,0),head=(6,0,0),L=.4,G=0,fl=(-.01,.24,.05,60),fr=(-.01,.23,.06,60),hl=(.03,.19,.04,30),hr=(.03,.20,.03,30),eL=(-10,0,0),eR=(-10,0,0),tail=T(34,24))),
        (.84,dict(p=(0,.03,0),r=(3,0,0),head=(8,0,0),L=.7,G=0,fl=(.07,-.02,.03,-14),fr=(.07,-.02,.03,-14),hl=(.07,-.02,-.02,-8),hr=(.07,-.02,-.02,-8),eL=(16,0,14),eR=(16,0,-14),tail=T(34,12))),
        (1,dict(p=(0,.02,0),r=(3,0,0),head=(8,0,0),L=.7,G=0,fl=(.07,-.01,.03,-10),fr=(.07,-.01,.03,-10),hl=(.07,-.01,-.02,-6),hr=(.07,-.01,-.02,-6),eL=(14,0,14),eR=(14,0,-14),tail=T(30,10)))],0),False)
    def clawfix(g):
        def f(t):
            d=dict(g(t))
            for a in('fuL','fuR'):
                r=d[a]; r=r if np.isscalar(r[0]) else r[0]; d[a]=(max(r[0],-97),r[1],r[2]+(6 if a=='fuL' else -6)*(r[0]<-60))
            return d
        return f
    def win(t):      # he dances on his hind legs: a step to each side with a swing of the hips, a paw in the air every time, then both paws up and a little leap
        d=S(2*t); q=smooth(.50,.56,t)*(1-smooth(.95,1,t)); w=(1-q)*d; b=abs(S(2*t)); h=sin(pi*np.clip((t-.66)/.24,0,1)); c=np.exp(-((t-.63)/.035)**2)+np.exp(-((t-.925)/.030)**2); up=lambda x:max(0.,x); a=h>.02
        return dict(p=(.075*w,.175+.035*b*(1-q)+.34*h-.075*c,-.13),r=(-66+6*c-5*h,-14*w,9*w),hip=(4*c,9*w,-9*w),chest=(-3*h,-9*w,5*w),head=(2-7*h+4*c,-7*w,-11*w),
            fl=(.05+.17*q,.05-.04*q,.05+.27*up(w)+.30*q-.10*c,-14+20*up(w)),fr=(.05+.17*q,.05-.04*q,.05+.27*up(-w)+.30*q-.10*c,-14+20*up(-w)),Gf=0,
            hl=(.035+.03*q,.075*up(-w)+.40*h,.10,26*up(-w)+34*h),hr=(.035+.03*q,.075*up(w)+.40*h,.10,26*up(w)+34*h),eL=(-9*h+7*c,0,5*w+9*c),eR=(-9*h+7*c,0,5*w-9*c),tail=[(38+6*b,20*w,0),(20-14*h,30*S(2*t,-.12),0),(14-10*h,34*S(2*t,-.22),0),(6,38*S(2*t,-.32),0)])
    make(m,'win',72,win)
    ds=[(n,k,clawfix(g) if n in('claw','claw2') else g,lp) for n,k,g,lp in ds]; done={a[0] for a in m.anims}
    for n,k,g,lp in ds:
        if n not in done: old(m,n,k,g,lp)
    o=[q[0] for q in ds]+['side','shuffle']; m.anims.sort(key=lambda a:o.index(a[0])); assert [a[0] for a in m.anims]==o
# ------------------------------------------------------------------ the Rat King
def keyed(K):
    """[(t, {joint: (rx, ry, rz) or (rx, ry, rz, x, y, z)})] -> a move in the DS version's way"""
    J=sorted({j for _,d in K for j in d}); t=[k[0] for k in K]; V=np.array([np.concatenate([np.r_[np.asarray(d.get(j,(0,)*6),float),np.zeros(6)][:6] for j in J]) for _,d in K]); f=PchipInterpolator(t,V)
    return lambda x:(lambda v:{j:(tuple(v[i*6:i*6+3]),tuple(v[i*6+3:i*6+6])) for i,j in enumerate(J)})(f(x))
CAPE=[(0,1.72,-.88),(0,1.40,-.96),(0,1.05,-1.01),(0,.72,-1.075),(0,.40,-1.12)]
def king(J,ds):
    """-> joints, moves, rates. The cape is a chain of four, moved by its weight, the air and his body, which it cannot get into"""
    J={k:v for k,v in J.items() if k not in('c1','c2')}
    for i in range(4): J[f'c{i+1}']=(f'c{i}' if i else 'chest',CAPE[i])
    g=Rig(J); D={n:(k,f,lp) for n,k,f,lp in ds}; wind=dict(charge=(0,.8,-9.),jump=(0,7.,-2.5),walk=(0,.2,-1.6),stomp=(0,0,0),hurt=(0,1.,-4.5))
    sq=lambda y,r=0,sp=0,f=0:{'':(0,0,0,0,-y,0),'legL':(r,0,sp,0,y,0),'legR':(r,0,-sp,0,y,0),'fL':(-r,0,-sp*.8),'fR':(-r,0,sp*.8)}
    D['stomp']=(16,keyed([      # down from a jump: the whole weight comes after the feet, then he comes back up with a jolt
        (0,{**sq(-.05,0,4),'chest':(-4,0,0),'head':(-10,0,0),'jaw':(22,0,0),'uL':(-20,0,92),'uR':(-20,0,-92),'dL':(-26,0,20),'dR':(-26,0,-20),'hL':(-20,0,0),'hR':(-20,0,0),'t1':(-26,0,0),'t2':(-20,0,0),'earL':(-24,0,0),'earR':(-24,0,0)}),
        (.16,{**sq(.20,0,12),'chest':(20,0,0),'head':(16,0,0),'jaw':(2,0,0),'uL':(-6,0,8),'uR':(-6,0,-8),'dL':(-30,0,-6),'dR':(-30,0,6),'hL':(34,0,0),'hR':(34,0,0),'t1':(14,0,0),'t2':(16,0,0),'earL':(26,0,8),'earR':(26,0,-8)}),
        (.30,{**sq(.25,0,14),'chest':(27,0,0),'head':(4,0,0),'jaw':(16,0,0),'uL':(-14,0,2),'uR':(-14,0,-2),'dL':(-22,0,-8),'dR':(-22,0,8),'hL':(20,0,0),'hR':(20,0,0),'t1':(-10,0,0),'t2':(-14,0,0),'earL':(-14,0,0),'earR':(-14,0,0)}),
        (.52,{**sq(-.03,0,4),'chest':(-9,0,0),'head':(-14,0,0),'jaw':(26,0,0),'uL':(-24,0,34),'uR':(-24,0,-34),'dL':(-46,0,0),'dR':(-46,0,0),'hL':(-10,0,0),'hR':(-10,0,0),'t1':(-14,0,0),'t2':(8,0,0),'earL':(8,0,0),'earR':(8,0,0)}),
        (.74,{**sq(.07,0,3),'chest':(7,0,0),'head':(3,0,0),'jaw':(10,0,0),'uL':(0,0,4),'uR':(0,0,-4),'dL':(-18,0,0),'dR':(-18,0,0),'t1':(4,0,0)}),(1,{'jaw':(6,0,0),'dL':(-8,0,0),'dR':(-8,0,0)})]),False)
    def fall(t):          # hit: he rears up, rows with his arms on his heels, goes over like a tree, bounces twice, and his legs drop last
        s=keyed([(0,{'':(-6,0,0),'head':(-16,0,0),'jaw':(26,0,0),'uL':(-30,0,60),'uR':(-30,0,-60),'dL':(-30,0,0),'dR':(-30,0,0)}),
            (.09,{'':(-13,0,5,0,.10,0),'chest':(-14,0,0),'head':(-22,8,8),'jaw':(33,0,0),'uL':(-70,0,96),'uR':(-40,0,-96),'dL':(-30,0,10),'dR':(-30,0,-10),'legL':(8,0,6),'legR':(8,0,-6),'fL':(28,0,0),'fR':(28,0,0),'earL':(-30,0,0),'earR':(-30,0,0),'t1':(-20,0,0)}),
            (.22,{'':(9,0,-7),'chest':(12,-10,0),'head':(10,-12,-10),'jaw':(18,0,0),'uL':(60,0,84),'uR':(-80,0,-90),'dL':(-24,0,0),'dR':(-36,0,0),'legR':(-24,0,-4,0,.06,0),'fR':(-14,0,0),'t1':(10,14,0)}),
            (.36,{'':(-20,0,6,0,.05,-.05),'chest':(-14,10,0),'head':(-6,14,8),'jaw':(30,0,0),'uL':(-110,0,90),'uR':(70,0,-84),'dL':(-20,0,0),'dR':(-30,0,0),'legL':(-22,0,8,0,.03,0),'legR':(4,0,-4),'fL':(-22,0,0),'earL':(-20,0,10),'earR':(-20,0,-10),'t1':(-24,-14,0)}),
            (.46,{'':(-50,0,2,0,.40,-.28),'chest':(-6,0,0),'head':(4,0,0),'jaw':(30,0,0),'uL':(-60,0,100),'uR':(-60,0,-100),'legL':(-4,0,16),'legR':(-4,0,-16),'fL':(0,0,0),'fR':(0,0,0),'t1':(-46,0,0),'t2':(-20,0,0)}),
            (.55,{'':(-88,0,0,0,1.07,-.80),'chest':(-4,0,0),'head':(-22,0,0),'jaw':(35,0,0),'uL':(-20,0,96),'uR':(-20,0,-96),'dL':(-20,0,0),'dR':(-20,0,0),'legL':(-40,0,20),'legR':(-46,0,-20),'fL':(4,0,0),'fR':(4,0,0),'t1':(-72,0,0),'t2':(-20,0,0),'t3':(-10,0,0)}),
            (.62,{'':(-80,0,4,0,1.27,-.88),'chest':(6,0,0),'head':(8,0,4),'jaw':(20,0,0),'uL':(-50,0,84),'uR':(-50,0,-84),'dL':(-50,0,0),'dR':(-50,0,0),'legL':(-52,0,18),'legR':(-46,0,-18),'fL':(8,0,0),'fR':(8,0,0),'t1':(-66,0,0),'t2':(-10,0,0)}),
            (.69,{'':(-90,0,0,0,1.07,-.93),'chest':(-2,0,0),'head':(-14,0,8),'jaw':(28,0,0),'uL':(-14,0,88),'uR':(-14,0,-92),'dL':(-6,0,0),'dR':(-6,0,0),'legL':(-50,0,20),'legR':(-58,0,-20),'t1':(-74,0,0),'t2':(-14,0,0)}),
            (.75,{'':(-88,0,2,0,1.11,-.95),'chest':(2,0,0),'head':(2,0,10),'jaw':(20,0,0),'uL':(-20,0,86),'uR':(-20,0,-88),'dL':(-14,0,0),'dR':(-14,0,0),'legL':(-52,0,20),'legR':(-60,0,-20),'t1':(-74,0,0),'t2':(-12,0,0)}),
            (.84,{'':(-90,0,0,0,1.07,-.95),'head':(-10,0,16),'jaw':(24,0,0),'uL':(-10,0,88),'uR':(-10,0,-92),'legL':(-14,0,22),'legR':(-46,0,-22),'t1':(-74,0,0),'t2':(-14,0,0)}),
            (.92,{'':(-90,0,0,0,1.07,-.95),'head':(-8,0,20),'jaw':(26,0,0),'uL':(-10,0,88),'uR':(-10,0,-92),'legL':(-18,0,24),'legR':(-4,0,-22),'t1':(-74,0,0),'t2':(-14,0,0)}),
            (1,{'':(-90,0,0,0,1.07,-.95),'head':(-10,0,22),'jaw':(26,0,0),'uL':(-10,0,88),'uR':(-10,0,-92),'legL':(-14,0,24),'legR':(-10,0,-22),'t1':(-74,0,0),'t2':(-14,0,0)})])(t); return s
    D['fall']=(48,fall,False); M=[]; rate={}
    body=dict(y=np.array([.30,.45,.72,1.05,1.42,1.80,2.08]),z=np.array([.40,.46,.72,.80,.74,.62,.46])+.095)      # how far his back reaches behind the middle, up along it (fur and thickness of the cloth added)
    for n,_,_,_ in ds:
        k,f,lp=D[n]; rt=2; N=k*rt; dt=1/(30*rt); F=[]
        for i in range(N):
            d={a:(b if not np.isscalar(b[0]) else (b,(0,0,0))) for a,b in f(i/N if lp else i/(N-1)).items()}; q=d.get('',((0,0,0),(0,0,0))); G=rot(*q[0]); W={}
            if 'crown' in d and n!='fall': a,b=d['crown'][0],d['crown'][1]; d['crown']=(tuple(.35*np.asarray(a)),tuple(.12*np.asarray(b)))
            if n=='dizzy':
                for a,x in(('uL',1),('uR',-1)): r=d[a][0]; d[a]=((r[0],r[1],r[2]+x*40),d[a][1])
            if n=='dizzy':
                for a in('dL','dR'): d[a]=((-34,0,0),(0,0,0))
            if n in('hurt','throw','roar','fall','crash'):      # the root of his tail stays in the middle, in the slit of the cape, and low
                r=d.get('t1',((0,0,0),))[0]; d['t1']=((min(r[0],0) if n!='fall' else r[0],r[1]*.05,r[2]*.05),(0,-.07*(t_ if (t_:=smooth(0,.1,i/N)) and not lp else 1),0))
            if n in('hurt','throw','crash'):
                for a in('t2','t3'):
                    if a in d: r=d[a][0]; d[a]=((r[0],r[1]*.3,r[2]*.3),d[a][1])
            if n=='throw': r=d['chest'][0]; d['chest']=((r[0],r[1]*.62,r[2]),d['chest'][1])
            if n=='charge':
                k_,m_=d['']; d['']=(k_,(m_[0],m_[1]+.06,m_[2]))
                for a,x in(('legL',1),('legR',-1)): z=x*sin(2*pi*i/N); d[a]=((-22*z,0,4*x),(0,-.06+.05*max(0,x*cos(2*pi*i/N)),.22*z))
            for j in J:
                if j[0]=='c' and j[1:].isdigit(): continue
                e=d.get(j,((0,0,0),(0,0,0))); R=rot(*e[0]); mv=A(*e[1])
                if J[j][0] is None: W[j]=(G@R,G@(g.P[j]+mv)+A(*q[1]))
                else: g.kid(W,j,R,mv)
            F.append(W)
        ground(F,g,n,N)
        if n=='fall':      # the crown is thrown off, turns over in the air and comes to lie on the floor
            i0=int(.44*N); R0,T0=F[i0]['crown']; Tb=T0[1]; fl=.36; te=.80*N-i0; g_=(Tb+3.4*te*dt*0-fl)
            for i in range(i0,N):
                q=min(1,(i-i0)/te); y=T0[1]*(1-q)+.14*q+4*1.25*q*(1-q); b=max(0,(i-i0-te)/(N-1-i0-te+1e-9)); y+=.30*4*b*(1-b)*(b<1)*.6; F[i]['crown']=(R0@rot(-250*q-18*sin(pi*min(1,b)),0,30*q),A(T0[0]+.35*q+.10*b,y,T0[2]-2.3*q-.25*b)); rg=[(r*cos(a)-0,y_-g.P['crown'][1],.20-g.P['crown'][2]+r*sin(a)) for a in np.linspace(0,2*pi,16) for r,y_ in((.37,2.85),(.40,3.26))]; Rq,Tq=F[i]['crown']; lo=min((Rq@A(*v))[1] for v in rg)+Tq[1]; F[i]['crown']=(Rq,Tq+A(0,max(0,.01-lo),0))
        X=cape(F,g,body,dt,lp,A(*wind.get(n,(0,0,-.3))),n)
        for W,c in zip(F,X): W.update(c)
        M.append((n,np.array([g.out(W) for W in F]),lp)); rate[n]=rt
    return J,M,rate
def minrot(a,b):
    """the smallest turn that brings direction a to b"""
    a,b=norm(a),norm(b); v=np.cross(a,b); c=a@b
    if c>1-1e-9: return np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+max(c,-.999))
def along(a,b,l,low,back):
    """b, a length l from a, but no lower than `low`: it slides away over the floor instead"""
    if b[1]>=low: return b
    dy=np.clip(low-a[1],-.985*l,.985*l); h=A(b[0]-a[0],0,b[2]-a[2]); h=h-back*min(0,h@back); n=np.linalg.norm(h); h=h+back*max(0,.25*l-n); return a+norm(h)*np.sqrt(l*l-dy*dy)+A(0,dy,0)
SOLE=[(.36,0,-.20),(.60,0,-.22),(.36,0,.55),(.80,0,.50),(.60,0,1.0),(.47,0,.98),(.74,0,.92)]
def ground(F,g,name,n):
    """feet flat on the floor and never in it, the tail lying on it"""
    tip=A(.06,.95,-2.08); V=[g.P['t2']-g.P['t1'],g.P['t3']-g.P['t2'],tip-g.P['t3']]; rad=(.21,.16,.09)
    for i,W in enumerate(F):
        fl=1. if name!='jump' else 0.; fl=fl if name!='fall' else 1-smooth(.36,.46,i/len(F)); sole={}
        if fl>0:
            for x,b in((1,'fL'),(-1,'fR')):
                P=np.array([(a*x,c,d) for a,c,d in SOLE])-g.P[b]; low=(P@W[b][0].T)[:,1].min()+W[b][1][1]; k=smooth(-.02,.16,-low)*fl; f=W[b][0][:,2]; yaw=basis(A(0,1,0),np.cross(A(0,1,0),A(f[0],0,f[2]))); W[b]=(orth((1-k)*W[b][0]+k*yaw),W[b][1]); sole[b]=(P@W[b][0].T)[:,1].min()+W[b][1][1]
            up=max(0,-max(sole.values()))*fl
            for j in W: W[j]=(W[j][0],W[j][1]+A(0,up,0))
            for x,b in((1,'fL'),(-1,'fR')):
                e=max(0,-(sole[b]+up))*fl
                for j in(b,'leg'+b[1]): W[j]=(W[j][0],W[j][1]+A(0,e,0))
        back=-W['root'][0][:,2]*1.; back=A(back[0],0,back[2]) if abs(back[1])<.8 else A(W['root'][0][0,1],0,W['root'][0][2,1])*-1; back=norm(back+A(0,0,-1e-3))
        T0=['t1','t2','t3']; a=W['t1'][1]
        for q,j in enumerate(T0):
            b=a+W[j][0]@V[q]; b2=along(a,b,np.linalg.norm(V[q]),rad[q],back); M=minrot(b-a,b2-a)
            for k in T0[q:]: W[k]=(M@W[k][0],W[k][1])
            W[j]=(W[j][0],a.copy()); a=b2
def cape(F,g,body,dt,loop,wind,name=''):
    P=[A(*p) for p in CAPE]; L=[np.linalg.norm(P[i+1]-P[i]) for i in range(4)]; off=P[0]-g.P['chest']; D0=[norm(P[i+1]-P[i]) for i in range(4)]; N=len(F); sub=8; h=dt/sub; up=F[0]['chest'][0]; Q=[F[0]['chest'][1]+up@(p-g.P['chest']) for p in P]; V=[np.zeros(3) for _ in P]; O=[None]*N; sd=up@A(1,0,0)
    def inside(p,Rr,Tr,Rc,Tc):      # his back: out of it, backwards the way his shoulders face
        q=Rr.T@(p-Tr)+g.P['root']; c=Rc.T@(p-Tc)+g.P['chest']; k=smooth(1.0,1.6,q[1]); y=(1-k)*q[1]+k*c[1]
        if not -.1<y<2.2: return p
        b=np.interp(y,body['y'],body['z']); dq=b+q[2]; dc=b+c[2]; push=(1-k)*dq+k*dc      # > 0: how deep
        back=-orth((1-k)*Rr+k*Rc)[:,2]; bc=-Rc[:,2]; return p+(back*max(0,push))
    for c in range(3 if loop else 2):
        for i in range(N) if loop or c else [0]*24:      # it hangs still before a move begins
            a=F[i-1] if i or loop else F[0]; b=F[i]
            for s in range(sub):
                w=(s+1)/sub; Rc=orth(a['chest'][0]*(1-w)+b['chest'][0]*w); Tc=a['chest'][1]*(1-w)+b['chest'][1]*w; Rr=orth(a['root'][0]*(1-w)+b['root'][0]*w); Tr=a['root'][1]*(1-w)+b['root'][1]*w; old_=[q.copy() for q in Q]; Q[0]=Tc+Rc@off; e_=Rc@A(1,0,0); fe=norm(A(e_[0],0,e_[2])); fr=norm(A(Rr[0,0],0,Rr[2,0])); se=[norm(e_*(1-k)+norm(fe+fr*k)*k) for k in(0,.25,.6,.9,1)]      # the hem hangs level, whatever the shoulders do
                gust=wind*(1+.25*sin(2*pi*((i+w)/N)*(3 if loop else 0)))
                if name=='stomp': gust=A(0,9.*np.exp(-(i*dt/.10)**2),0)
                if name=='fall': gust=A(0,5.*np.exp(-((i/N-.50)/.05)**2),0)
                for j in range(1,5): V[j]=V[j]+h*(A(0,-9.,0)+3.2*(gust-V[j])); Q[j]=Q[j]+V[j]*h; Q[j]=Q[j]+(Q[j-1]+Rc@(D0[j-1]*L[j-1])-Q[j])*(.030,.018,.010,.008)[j-1]
                for _ in range(4):
                    for j in range(1,5):
                        d=Q[j]-Q[j-1]; Q[j]=Q[j-1]+d/max(1e-6,np.linalg.norm(d))*L[j-1]
                        if j>1: # no sharp folds
                            u=norm(Q[j-1]-Q[j-2]); d=norm(Q[j]-Q[j-1]); c_=u@d
                            if c_<.55: d=norm(d+u*(.62-c_)); Q[j]=Q[j-1]+d*L[j-1]
                        l_=(Q[j]-Q[0])@e_; Q[j]=Q[j]-e_*(l_-np.clip(l_,-.03*j,.03*j)); rx=Rr[:,0]; Q[j]=Q[j]-rx*((Q[j]-Tr)@rx)*(0,0,.25,.6,.8)[j]; Q[j]=inside(Q[j],Rr,Tr,Rc,Tc); bk=-Rr[:,2]; bk=norm(A(bk[0],0,bk[2])+A(0,0,-1e-3)); Q[j]=along(Q[j-1],Q[j],L[j-1],.17+.10*(name=='crash')+.17*(name=='fall')*smooth(.28,.34,i/N)*(1-smooth(.56,.66,i/N))+abs(se[j][1])*1.2,bk)
                for j in range(1,5): V[j]=(Q[j]-old_[j])/h; m_=np.linalg.norm(V[j]); V[j]*=min(1,9/max(m_,1e-6))
                sd=se
            W={}
            for j in range(4): d=norm(Q[j+1]-Q[j]); d=norm(d-sd[j+1]*(d@sd[j+1])); W[f'c{j+1}']=(basis(d,sd[j+1])@basis(D0[j],A(1,0,0)).T,Q[j].copy())
            O[i]=W
    return O
