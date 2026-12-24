"""Branches for the modern trees, each seen from the front with nothing behind it: python foliage.py out_dir dots job..."""
import rtiles as RT
from rtiles import *
def leaves(n,seed,L,W,a,b,fold=.22,twigs=9,droop=0.):
    """a bunch of leaves round a few thin twigs: the longest ones reach to the edge of the picture"""
    r=np.random.RandomState(seed); m=[leafmat(f'lv{i}',tuple(v*k for v in a),tuple(v*k for v in b),.35,.42) for i,k in enumerate((1.,1.2,.82))]; w=timber('tw',(.36,.27,.17),(.22,.16,.10)); T=[]
    for i in range(twigs):
        t=i*2*math.pi/twigs+r.uniform(-.25,.25); l=r.uniform(1.0,1.45); c=r.uniform(-.35,.35); P=[(2+math.sin(t+c*q*q)*l*q,2+math.cos(t+c*q*q)*l*q-droop*q*q,.45*math.sin(q*2.2)*r.uniform(.4,1.2)) for q in np.linspace(0,1,7)]; tube(P,.020,w,6); T.append((P,t))
    for k in range(n):
        P,t=T[k%twigs]; q=(k//twigs+r.uniform(.2,1.))/(n/twigs); q=q**.75; j=min(5,int(q*6)); f=q*6-j; x,y,z=[P[j][e]*(1-f)+P[j+1][e]*f for e in range(3)]; s=1 if k//twigs%2 else -1; yaw=t+s*r.uniform(.25,1.15)*(1-.75*(q>.93)); l=L*r.uniform(.78,1.12)*(1.05-.25*q); V=[];F=[]
        leafshape(V,F,0,0,0,0,r.normal(-.15,.38),r.uniform(-.5,.5),l,W*l,fold,5); c_,s_=math.cos(yaw),math.sin(yaw); V=[(x+a_*c_+b_*s_,y-a_*s_+b_*c_,z+d+r.uniform(-.0,.0)) for a_,b_,d in V]; obj('lf',V,F,m[r.randint(3)])
def spray1(): leaves(120,3,.80,.52,(.40,.56,.16),(.17,.31,.07))
def spray2(): leaves(96,8,.88,.50,(.36,.52,.14),(.15,.28,.06),twigs=7)
def spray3(): leaves(150,15,.62,.56,(.34,.52,.16),(.14,.27,.07),twigs=11)
def fir():
    """a fir branch from above, its foot at the lower edge, with snow on it"""
    r=np.random.RandomState(5); m=[leafmat(f'nd{i}',tuple(v*k for v in(.13,.30,.16)),tuple(v*k for v in(.05,.15,.08)),.2,.5) for i,k in enumerate((1.,1.25,.8))]; w=timber('tw',(.33,.23,.14),(.20,.14,.09)); g=G('snw'); g.set(col=(.93,.95,.99),rough=.6,nor=g.bump(g.noise(20.,6,.7),.4,.03)); N=[[[],[]] for _ in m]
    def needles(P,l,n):
        P=np.array(P)
        for _ in range(n):
            q=r.uniform(0,len(P)-1.001); j=int(q); p=P[j]+(P[j+1]-P[j])*(q-j); d=P[j+1]-P[j]; d/=np.linalg.norm(d); a=r.uniform(.35,.95)*r.choice((-1,1)); e=np.array([d[0]*math.cos(a)-d[1]*math.sin(a),d[0]*math.sin(a)+d[1]*math.cos(a),r.uniform(-.25,.55)]); e/=np.linalg.norm(e); s=np.array([-e[1],e[0],0])*.013; L=l*r.uniform(.7,1.1); V,F=N[r.randint(3)]; o=len(V); V+=[tuple(p-s),tuple(p+s),tuple(p+e*L*.7+s*.8),tuple(p+e*L),tuple(p+e*L*.7-s*.8)]; F.append((o,o+1,o+2,o+3,o+4))
    main=[(2+.05*math.sin(t*3),t*3.75,0) for t in np.linspace(0,1,9)]; tube(main,.045,w,8); needles(main,.30,420); tips=[]
    for i in range(13):
        t=.04+i*.072; y=t*3.75; l=(1.72*(1-t)**.72+.12)
        for s in(-1,1): u=y+s*.05; P=[(2+s*l*q,u+l*.62*q-.10*l*q*q,.06*math.sin(q*3)) for q in np.linspace(0,1,6)]; tube(P,.020,w,6); needles(P,.25,int(210*l)); tips.append((P,l))
    for (V,F),k in zip(N,m): obj('nd',V,F,k)
    def snow(P,l):                                                              # it lies along the twigs in small heaps that run into one another
        P=np.array(P); n=len(P)-1; q=r.uniform(.10,.35)
        while q<.96:
            if r.rand()<.86:
                L_=r.uniform(.14,.34); k=max(4,int(L_*60))
                for e in range(k): f=(q+L_*e/k)*n; f=min(f,n-1e-3); a=int(f); p=P[a]+(P[a+1]-P[a])*(f-a); h=math.sin((e+.5)/k*math.pi)**.5; ball((p[0]+r.normal(0,.020),p[1]+.03+r.normal(0,.014),.06),(r.uniform(.055,.075)*h+.010,r.uniform(.050,.070)*h+.010,.040*h+.008),g.m,10)
            q+=r.uniform(.22,.46)
    for P,l in tips: snow(P,l)
    snow(main,1.); snow(main,1.)
def frond():
    """a palm leaf, its foot at the lower edge"""
    r=np.random.RandomState(9); m=[leafmat(f'pf{i}',tuple(v*k for v in(.42,.56,.18)),tuple(v*k for v in(.18,.33,.08)),.35,.4) for i,k in enumerate((1.,1.18,.84))]; w=timber('st',(.55,.58,.25),(.40,.42,.16)); tube([(2,t*7.55,0) for t in np.linspace(0,1,12)],.040,w,8)
    for i in range(46):
        t=.07+i/46*.92; y=t*7.7; l=1.85*(math.sin(min(1,t*.86+.14)*math.pi)**.6)*(1-.35*t)+.12
        for s in(-1,1):
            a=.95-.50*t+r.normal(0,.05); V=[];F=[]; n=7; d=r.uniform(.2,.5)
            for k in range(n): q=k/(n-1); x=2+s*l*q*math.sin(a); yy=y+l*q*math.cos(a)-.18*l*q*q; wd=.085*math.sin(min(1,q*.9+.12)*math.pi)**.6; V+=[(x,yy-wd,-d*q*q*.4),(x,yy,.05-d*q*q*.4),(x,yy+wd,-d*q*q*.4)]
            for k in range(n-1): o=k*3; F+=[(o,o+1,o+4,o+3),(o+1,o+2,o+5,o+4)]
            obj('pl',V,F,m[r.randint(3)])
if __name__=='__main__':
    import time; RT.OUTD[0]=sys.argv[1]; RT.KK[0]=int(sys.argv[2]); os.makedirs(sys.argv[1],exist_ok=True)
    for j in sys.argv[3:]: t0=time.time(); start(1); globals()[j](); bpy.context.view_layer.update(); picture(0,0,64,128 if j=='frond' else 64,j,0,0); print(j,round(time.time()-t0,1),'s',flush=True)
