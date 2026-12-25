"""Sound effects of the phone versions: real bells, drums, harps and brass, together with sounds made here -> name.pcm, 44100 a second, 16 bits: python3 tools/fx.py out_dir"""
import sys,os,tempfile
from band import *
from scipy.signal import resample_poly
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../shaggycat-3ds/tools')
NAMES='jump fish swipe hit hurt bump power life spring bell clank boom gold splash type pounce roar crack count wall flip throw warp item meow grow down'.split()
def old():
    """the ones the consoles have, as a base"""
    import music3; d=tempfile.mkdtemp(); music3.effects(d,NAMES); return {n:resample_poly(np.fromfile(f'{d}/{n}.pcm','<i2')/32768.,441,320) for n in NAMES}
class Still:
    def randn(s,*a): return np.zeros(a) if a else 0.
def play(L,sec,space=.9,seed=1):
    """L: (instrument, seconds, length, note, loudness 0..1) or ('d', seconds, drum, loudness)"""
    B=Band(120,seed=seed); B.R=Still(); q=8                       # sixteenths: 1/8 s
    for e in L:
        if e[0]=='d': B.drums(0,0,{},stem='drums'); c=B.ev.setdefault('drums',[]); c+=[(e[1],1,bytes([0x99,e[2],int(e[3]*127)])),(e[1]+.1,0,bytes([0x89,e[2],0]))]
        else: i,t,l,n,v=e; B.put('spark',B.chan('spark',i,64,110),t*q,l*q,n if isinstance(n,int) else pit(n),v,0)
    out=np.zeros(int(sec*SR)); T=f'/tmp/fxb_{os.getpid()}'
    for st,ev in B.ev.items():
        open(T+'.mid','wb').write(midi(B.pre.get(st,[]),ev)); subprocess.check_call(['fluidsynth','-ni','-q','-r',str(SR),'-g','.5','-R','0','-C','0','-O','float','-T','wav','-F',T+'.wav',SF,T+'.mid'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        from scipy.io import wavfile; a=wavfile.read(T+'.wav')[1].astype(float).mean(1)[:len(out)]; out[:len(a)]+=a
    return out/max(1e-9,np.abs(out).max())
def tail(a,sec,k,bright=6000): w=np.pad(a,(0,int(sec*SR))); r=room(np.stack([w,w],1),max(.2,sec*1.5),bright,.006).mean(1); return w+r/max(1e-9,np.abs(r).max())*np.abs(a).max()*k
def add(*L):
    n=max(len(a)+int(t*SR) for a,_,t in L); o=np.zeros(n)
    for a,g,t in L: i=int(t*SR); o[i:i+len(a)]+=a*g
    return o
def arp(i,notes,step,l,v=.9,t0=0): return [(i,t0+k*step,l,n,min(1,v*(.82+.18*k/max(1,len(notes)-1)))) for k,n in enumerate(notes)]
def make():
    O=old(); q=lambda s:np.arange(int(s*SR))/SR; r=np.random.RandomState(3); ns=lambda n:r.randn(n); ph=lambda f:2*np.pi*np.cumsum(f)/SR; bp=lambda a,l,h:sosfilt(butter(2,[l,h],'bp',fs=SR,output='sos'),a); en=lambda t,a,k:np.minimum(t/a,1)*np.exp(-t*k); E={}; W=str.split
    t=q(.30); f=330+980*(t/.3)**.6; E['jump']=add(((np.sin(ph(f))+.25*np.sin(ph(2*f))+.10*np.sin(ph(3*f)))*en(t,.008,8.5),.8,0),(bp(ns(len(t)),1500,6500)*en(t,.02,15),.05,0))      # a slide whistle, and air
    E['fish']=add((play(arp(9,W('E6 A6'),.065,.4)+arp(8,W('E6 A6'),.065,.4,.7)+arp(98,W('E6 A6'),.065,.3,.35),.7),.9,0))
    E['gold']=add((play(arp(9,W('E5 G#5 B5 E6 G#6 B6'),.07,.9)+arp(8,W('E5 G#5 B5 E6 G#6 B6'),.07,.9)+arp(46,W('E4 G#4 B4 E5 G#5 B5 E6'),.05,1.2,.8)+[(14,.42,1.6,'E5',.6),(48,.40,.9,'E5',.6),(48,.40,.9,'B5',.6),(48,.40,.9,'G#5',.6)],2.3),1,0))
    E['power']=add((play(arp(46,W('C4 E4 G4 C5 E5 G5 C6 E6 G6 C7'),.032,.9)+arp(61,W('C4 E4 G4'),.0,.7,.9,.30)+arp(56,W('C5 E5 G5'),0,.7,.85,.30)+arp(9,W('C6 E6 G6 C7'),.05,.8,.8,.30),1.5),1,0),(O['power'],.25,0))
    E['life']=add((play(arp(9,W('G5 B5 D6 G6 D6 G6'),.085,.7)+arp(73,W('G5 B5 D6 G6 D6 G6'),.085,.12,.8)+arp(12,W('G4 B4 D5 G5 D5 G5'),.085,.4,.8)+arp(56,W('G4 B4 D5 G5'),0,.5,.7,.52),1.6),1,0))
    E['item']=add((play(arp(12,W('A4 C#5 E5 A5 F#5 C#6 E6 A6'),.05,.3)+arp(45,W('A4 C#5 E5 A5 F#5 C#6 E6 A6'),.05,.2,.8),.8),1,0))
    E['count']=add((play([(115,0,.1,'C6',.8),(12,0,.1,'C6',.7)],.18),1,0)); E['type']=add((play([(115,0,.1,'C7',.7)],.12),1,0))
    E['bell']=add((play([(14,0,2,'A5',.95),(9,0,1.5,'A6',.7),(14,.0,2,'E5',.5)],2.2),1,0),(O['bell'],.35,0)); E['clank']=add((O['clank'],.7,0),(play([('d',0,56,.9),('d',0,76,.6)],.5),.55,0))
    E['boom']=add((play([(116,0,1,'C2',1.),(47,0,1.4,'C2',.95),('d',0,36,1.),('d',0,57,.7)],1.6),.8,0),(O['boom'],.9,0)); E['hit']=add((O['hit'],.8,0),(play([('d',0,38,.6),(116,0,.3,'G3',.8)],.35),.45,0)); E['bump']=add((O['bump'],.7,0),(play([(115,0,.1,'C4',.9),('d',0,64,.7)],.3),.5,0))
    t=q(.55); f=170*(1+1.9*t)+70*np.sin(2*np.pi*(19-9*t)*t)*np.exp(-t*3); E['spring']=add((sum(np.sin(ph(f*k))/k**1.3 for k in(1,2,3,5))*en(t,.004,5.5),.6,0),(O['spring'],.35,0))
    t=q(.26); s=np.sin(np.pi*np.clip(t/.2,0,1))**2; E['swipe']=add((bp(ns(len(t)),1800,9000)*s,.4,0),(bp(ns(len(t)),600,1800)*s*np.exp(-t*5),.25,.01)); E['throw']=add((O['throw'],.7,0),(bp(ns(len(t)),900,5000)*s,.12,0)); E['flip']=add((O['flip'],.7,0),(play(arp(46,W('C5 E5 G5 C6 E6'),.045,.4),.7),.4,0)); E['pounce']=add((O['pounce'],.85,0),(play(arp(12,W('G5 E5 C5'),.05,.12),.35),.3,0))
    t=q(.9); w=bp(ns(len(t)),300,5200)*np.minimum(t/.012,1)*np.exp(-t*5.2)*(.7+.3*np.sin(2*np.pi*23*t)); D=[]
    for i in range(14): u=q(.10); f=(420+900*r.rand())*(1+u*(4+5*r.rand())); D.append((np.sin(ph(f))*en(u,.004,34),.22*(1-i/18),.10+.045*i+.02*r.rand()))
    E['splash']=add((w,.5,0),(O['splash'],.4,0),*D); E['crack']=add((O['crack'],.8,0),(play([('d',0,64,.7),(115,0,.1,'C3',.8),(115,.05,.1,'E3',.7),(115,.11,.1,'A2',.7)],.4),.5,0)); E['wall']=O['wall']
    E['warp']=add((O['warp'],.6,0),(play(arp(46,W('C7 A6 F6 D6 B5 G5 E5 C5 A4 F4 D4'),.035,.5),1.0),.7,0)); E['grow']=add((O['grow'],.45,0),(play([(47,k*.05,.2,'C3',.45+.03*k) for k in range(17)]+arp(48,W('C4 E4 G4 C5'),.0,.35)+arp(48,W('D4 F#4 A4 D5'),0,.35,.9,.3)+arp(61,W('E4 G#4 B4 E5'),0,.6,1.,.6),1.5),.9,0))
    E['down']=add((O['down'],.6,0),(play([(56,0,.16,'E5',.8),(56,.14,.16,'D#5',.75),(56,.28,.16,'D5',.7),(56,.42,.5,'C#5',.7)],1.1),.5,0)); E['roar']=add((O['roar'],.95,0),(play([(58,.02,.8,'C2',.8),(47,0,1,'C2',.9)],1.2),.4,0)); E['meow']=O['meow']; E['hurt']=O['hurt']
    return E
LOUD=dict(meow=.55,hurt=.55,type=.32,count=.42,swipe=.5,wall=.45,flip=.55,fish=.5,jump=.5,splash=.7,item=.62,bump=.62,throw=.55,clank=.62,spring=.62,pounce=.6)
DRY=('type','count','wall','meow','hurt','bump')
def write(d):
    os.makedirs(d,exist_ok=True)
    for n,a in make().items():
        a=a/np.abs(a).max(); a=tail(a,.25 if n in DRY else .5,.05 if n in DRY else .17); e=np.abs(a)>.0012; a=a[:min(len(a),int(np.nonzero(e)[0][-1])+800)]; k=np.arange(len(a)); a=a*np.clip((len(a)-k)/(.02*SR),0,1); a=a/np.abs(a).max()*LOUD.get(n,.8); (a*32700).astype('<i2').tofile(f'{d}/{n}.pcm'); print(n,round(len(a)/SR,2),end='  ')
    print()
if __name__=='__main__': write(sys.argv[1])
