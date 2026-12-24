"""Effects of the modern versions: air, wood, water, stone and metal as they really sound, with a little music in the rewards"""
from fx import *
import fx
from scipy.signal import stft,istft
q=lambda s:np.arange(int(s*SR))/SR
def air(sec,f,oct_=.7,seed=1):
    """noise whose colour moves: f(t) is its middle in Hz"""
    n=int(sec*SR); a=np.random.RandomState(seed).randn(n); F,T,Z=stft(a,SR,nperseg=512,noverlap=448); c=np.asarray(f(T),float)*np.ones(len(T)); Z*=np.exp(-.5*(np.log2(np.maximum(F,20)[:,None]/c[None])/oct_)**2); o=istft(Z,SR,nperseg=512,noverlap=448)[1][:n]; o=np.pad(o,(0,n-len(o))); return o/np.abs(o).max()
def modes(sec,L,seed=1,click=.3):
    """a thing that is struck: (Hz, how fast it dies, loudness)"""
    t=q(sec); r=np.random.RandomState(seed); o=sum(g*np.sin(2*np.pi*f*t+r.uniform(0,6))*np.exp(-t*k) for f,k,g in L); o+=click*r.randn(len(t))*np.exp(-t*900); return o/np.abs(o).max()
def wood(f=300,sec=.25,seed=1,k=38): return modes(sec,[(f,k,1),(f*2.57,k*1.5,.6),(f*4.9,k*2.3,.35),(f*7.6,k*3.5,.2)],seed,.35)
def stonek(f=700,sec=.2,seed=1): return modes(sec,[(f,70,1),(f*1.83,95,.7),(f*2.71,130,.5),(f*4.1,180,.3)],seed,.8)
def metal(f=900,sec=.9,seed=1): return modes(sec,[(f,6,1),(f*1.51,8,.8),(f*2.32,10,.6),(f*3.11,13,.45),(f*4.72,18,.3),(f*6.1,24,.2)],seed,.3)
def thud(f=95,sec=.35,k=13): t=q(sec); return np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*45)))/SR)*np.exp(-t*k)*np.minimum(t/.002,1)
def grains(sec,n,make,seed=1,p=1.5,fall=1.):
    r=np.random.RandomState(seed); return add(*[(make(i,r),(1-fall*.8*u)*r.uniform(.4,1),u*sec) for i,u in enumerate(np.sort(r.uniform(0,1,n)**p))])
def drops(sec,n,seed=1,lo=500,hi=2200):
    def d(i,r): u=q(.09); f=r.uniform(lo,hi)*(1+u*r.uniform(2,7)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(u/.003,1)*np.exp(-u*r.uniform(35,70))
    return grains(sec,n,d,seed)
def make():
    E=BASE(); en=lambda a,at,k:a*np.minimum(np.arange(len(a))/SR/at,1)*np.exp(-np.arange(len(a))/SR*k); W=str.split
    paw=lambda s:en(air(.09,lambda t:420+0*t,1.0,s),.003,45)
    E['jump']=add((en(air(.30,lambda t:500+5200*np.minimum(t/.25,1)**.8,.8,3),.05,8),.62,0),(paw(4),.7,0),(thud(130,.12,40),.35,0),(play(arp(12,W('E5 B5'),.05,.12,.8)+arp(46,W('E5 G#5 B5 E6'),.025,.35,.7),.55),.42,0))
    E['fish']=add((play(arp(8,W('E6 A6'),.06,.6)+arp(11,W('E6 A6'),.06,.7,.6)+arp(9,W('A6'),.0,.5,.35,.06),.9),.9,0),(drops(.08,2,3,1400,2600),.12,0))
    E['swipe']=add((en(air(.24,lambda t:900+5600*np.sin(np.pi*np.minimum(t/.2,1)),.6,5),.03,7),.8,0),(en(air(.18,lambda t:300+500*t/.2,.7,6),.03,12),.3,0))
    E['hit']=add((thud(120,.22,22),.9,0),(en(air(.12,lambda t:2200-9000*t,1.1,7),.001,38),.7,0),(wood(260,.15,8),.35,.004))
    E['bump']=add((wood(210,.22,9,34),.9,0),(thud(90,.16,30),.6,0)); E['pounce']=add((en(air(.34,lambda t:4200*np.exp(-t*7)+260,.7,10),.02,6),.8,0),(paw(11),.6,.0),(play(arp(12,W('G5 E5 C5'),.05,.12),.35),.25,0))
    E['crack']=add((grains(.42,34,lambda i,r:wood(r.uniform(260,1500),.10,i+20,r.uniform(45,110)),12,2.2),1.,0),(thud(105,.3,18),.75,0),(en(air(.3,lambda t:2600+0*t,1.3,13),.001,16),.45,0))
    E['clank']=add((metal(640,.8,14),.8,0),(stonek(900,.15,15),.5,0)); E['bell']=add((BASE.O['bell'],1.,0),(metal(1318,1.6,16),.12,0))
    E['spring']=add((BASE.O['spring'],.75,0),(metal(220,.5,17),.25,0),(en(air(.25,lambda t:700+3500*t/.25,.6,18),.04,9),.22,0))
    E['throw']=add((en(air(.28,lambda t:700+3800*np.sin(np.pi*np.minimum(t/.24,1)),.5,19),.04,7),.8,0),(paw(20),.35,0)); E['flip']=add((en(air(.36,lambda t:900+3000*np.abs(np.sin(2*np.pi*3.2*t)),.5,21),.03,5),.6,0),(play(arp(46,W('C5 E5 G5 C6 E6'),.04,.4),.7),.45,0))
    E['wall']=add((en(air(.22,lambda t:1700-3500*t,1.0,22),.004,16),.7,0),(paw(23),.8,0),(stonek(420,.1,24),.25,0))
    E['splash']=add((en(air(1.1,lambda t:500+2600*np.exp(-t*3),1.4,25),.012,4.6),.9,0),(thud(75,.3,12),.6,0),(drops(.85,26,26),.34,.12),(en(air(.5,lambda t:5200+0*t,.8,27),.09,8),.25,.05))
    E['boom']=add((thud(52,1.3,3.4),1.,0),(en(air(1.4,lambda t:240+1500*np.exp(-t*9),1.3,28),.004,3.8),.9,0),(grains(.9,40,lambda i,r:stonek(r.uniform(260,1400),.10,i+60),29,1.6),.38,.08),(BASE.O['boom'],.35,0))
    t=q(1.25); g=np.random.RandomState(31).randn(len(t)); g=np.cumsum(g-g.mean()); g=sosfilt(butter(2,[14,60],'bp',fs=SR,output='sos'),g); g/=np.abs(g).max(); f0=92*(1+.35*np.sin(np.pi*np.minimum(t/1.1,1)))*(1+.10*g); p=2*np.pi*np.cumsum(f0)/SR; s=sum(np.sin(p*k+k)/k**.55 for k in range(1,26))*(1+.8*g); from scipy.signal import iirpeak,lfilter
    v=sum(lfilter(*iirpeak(fc,qf,fs=SR),s)*a for fc,qf,a in((430,3.,1.),(880,4.,.8),(1650,5.,.45),(2700,5.,.3))); v=v/np.abs(v).max()+.22*air(1.25,lambda t:900+0*t,1.2,32); E['roar']=add((v*np.minimum(t/.06,1)*np.clip((1.22-t)/.45,0,1),.9,0),(BASE.O['roar'],.30,0),(thud(48,.9,4),.4,0))
    E['type']=add((wood(1500,.05,40,120),.8,0)); E['count']=add((wood(900,.10,41,60),.9,0),(play([(12,0,.1,'C6',.7)],.18),.5,0)); E['hurt']=add((BASE.O['hurt'],.8,0),(thud(130,.16,26),.5,0),(en(air(.1,lambda t:1800+0*t,1.,42),.001,40),.35,0))
    E['warp']=add((air(.9,lambda t:300+4200*(t/.9)**2,.45,43)*np.sin(np.pi*np.minimum(q(.9)/.9,1)),.5,0),(BASE.O['warp'],.6,0))
    return E
def BASE(): BASE.O=OLD(); return dict(BASE.O)
OLD=fx.make; WET=dict(jump=.10,swipe=.10,throw=.10,hit=.12,crack=.16)
def write(d): fx.make=make; fx.LOUD.update(jump=.46,crack=.72,hit=.72,splash=.72,swipe=.46,roar=.85,boom=.9); fx.write(d)
if __name__=='__main__': write(sys.argv[1])
