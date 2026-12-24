"""The voice of the cat, over the whole range of hearing. A cat's throat is a source of sharp pulses 600 times a second, with a little breath and roughness; its mouth, ten centimetres long, opens and closes: m-i-a-o-u. Every overtone is made on its own, so nothing hisses or folds back."""
import numpy as np
SR=32000
def curve(u,L):
    """smooth through the points (when, how much)"""
    from scipy.interpolate import PchipInterpolator as C
    x,y=zip(*L); return C(x,y)(u)
def smooth(n,sec,r):
    """a slow, irregular wander, about -1..1"""
    k=max(4,int(n/SR/sec)+4); from_=np.linspace(0,1,k); return np.interp(np.linspace(0,1,n),from_,r.normal(size=k)*.6)
def meow(sec=.78,pitch=((0,470),(.10,585),(.32,700),(.52,672),(.75,560),(1,430)),mouth=((0,0),(.09,.12),(.20,.55),(.38,1),(.58,.92),(.80,.45),(1,.08)),front=((0,1),(.12,1),(.35,.42),(.6,.2),(1,0)),loud=((0,0),(.03,.22),(.10,.42),(.24,.86),(.38,1),(.58,.90),(.78,.55),(.92,.20),(1,0)),seed=3,rough=.10,breath=.05):
    """pitch: Hz over the length; mouth: how far open; front: 1 the tongue at the front (i), 0 at the back (u); loud"""
    r=np.random.RandomState(seed); n=int(sec*SR); t=np.arange(n)/SR; u=t/sec; f0=curve(u,pitch)*(1+.007*smooth(n,.018,r)+.012*smooth(n,.09,r)+.008*np.sin(2*np.pi*(6.2+1.2*u)*t)*np.clip((u-.3)/.2,0,1)); a=np.clip(curve(u,mouth),0,1.05); fr=np.clip(curve(u,front),0,1); A=np.clip(curve(u,loud),0,None)
    # the resonances of the mouth: middle, width, strength
    F=[(620+880*a+90*fr,120+120*a,1.),(1750+650*a+1650*fr*(1-.35*a),190+120*a,.82),(4000+500*a+350*fr,330,.62),(5900+450*a,480,.48),(8000+500*a,700,.34),(10400+400*a,950,.22),(13000+0*a,1300,.14)]
    def H(f):                                                             # what the mouth lets through at f
        g=sum(k/np.sqrt(1+((f-m)/(w))**2) for m,w,k in F); nose=(1-a)**2; g=g*(1-.75*nose*(f>1400)*np.clip((f-1400)/1500,0,1)); return g+.03*np.exp(-f/5000)
    ph=2*np.pi*np.cumsum(f0)/SR; o=np.zeros(n); press=.5+.5*A                        # the louder, the brighter
    for h in range(1,40):
        f=f0*h; k=np.clip((15200-f)/1200,0,1)
        if k.max()<=0: break
        src=h**-(1.55-.55*press); shim=1+.10*smooth(n,.022,r); o+=np.sin(ph*h+r.rand()*.9*(h>1)+.05*h*.3*smooth(n,.012,r))*H(f)*src*shim*k
    # roughness: every second pulse is a little different; breath that comes in puffs, through the same mouth
    s=sum(np.sin(ph*(h+.5)+h)*H(f0*(h+.5))*(h+.5)**-1.1*np.clip((14000-f0*(h+.5))/1000,0,1) for h in range(1,18)); o+=s*rough*curve(u,((0,.7),(.2,.15),(.6,.25),(.8,1),(1,1.2)))
    N=512; hop=128; w=np.hanning(N+1)[:-1]; z=r.normal(size=n+2*N); b=np.zeros(n+2*N); fq=np.fft.rfftfreq(N,1/SR)
    for i in range(0,n+N,hop): j=min(n-1,max(0,i-N//2)); g=sum(k/np.sqrt(1+((fq-m[j])/(1.6*(w_[j] if np.ndim(w_) else w_)))**2) for m,w_,k in F)*np.clip(fq/900,0,1)*np.clip((15000-fq)/2000,0,1); b[i:i+N]+=np.fft.irfft(np.fft.rfft(z[i:i+N]*w)*g,N)*w
    b=b[N//2:N//2+n]; o/=np.sqrt((o**2).mean()); b/=np.sqrt((b**2).mean()); o=(o+b*breath*(1+.6*np.sin(ph))*(1+2.2*np.clip(u-.72,0,1)/.28))*A
    e=np.clip(np.minimum(t/.012,(sec-t)/.05),0,1); o*=e; return o/np.abs(o).max()
def hurt(): return meow(.40,((0,760),(.12,980),(.35,1060),(.7,840),(1,600)),((0,.35),(.12,.9),(.4,1),(.8,.7),(1,.3)),((0,1),(.3,.7),(1,.3)),((0,0),(.03,.7),(.12,1),(.5,.85),(.8,.42),(1,0)),7,.24,.09)
