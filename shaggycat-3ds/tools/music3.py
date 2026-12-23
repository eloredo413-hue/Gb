"""The music of the 3DS versions: the arrangements of the DS games, played by a whole orchestra of recorded instruments with room and stereo, and clear effects.
python3 tools/music3.py 3d|new [names]"""
import os,sys,struct,subprocess,types
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../shaggycat-ds/tools'; sys.path.insert(0,D); SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; SR=32000
src=open(D+'/audio.py').read().replace('H0=os.path.dirname(os.path.abspath(__file__))',f'H0={D!r}').split("if __name__=='__main__':"); A=types.ModuleType('a'); A.__file__=D+'/audio.py'; exec(compile(src[0],'audio','exec'),A.__dict__); G=A.G
#          sound of the General MIDI set, how loud, how many semitones up or down, where it sits (0 left .. 127)
GM=dict(steel=(114,.95,0,50),brass=(61,.92,0,78),clari=(71,.95,0,48),strings=(48,.92,0,40),vibes=(11,1.,0,84),accord=(21,.72,0,74),flute=(73,1.,0,54),pluck=(24,.95,0,80),glock=(9,.72,0,92),guitar=(25,.92,0,82),banjo=(105,.9,0,48),pizz=(45,1.05,0,42),harp=(46,1.,0,40),horn=(60,.92,0,46),celesta=(8,.86,0,88),organ=(19,.55,0,64),piano=(0,.95,0,70),tuba=(58,1.,0,72),upright=(32,1.05,0,64),bass=(33,1.,0,64),ebass=(33,1.,0,64),fuzz=(30,.5,0,84),bah=(53,.7,0,64),slap=(36,.9,0,64),timp=(47,1.1,0,60),synth=(81,.5,0,64))
DRUM=dict(k=36,s=38,h=42,H=46,o=46,x=70,w=76,W=77,C=49,t='timp',j=54,c=39,r=51,b=45,m=47,T=50)
def vl(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(o[::-1])
def midi(ev,bpm):
    """ev: (time in quarters, bytes)"""
    ev=sorted(ev,key=lambda e:(e[0],e[1][0]&0xf0!=0x80 and e[1][0]&0xf0!=0xc0 and e[1][0]&0xf0!=0xb0)); b=b'\0\xff\x51\x03'+int(60e6/bpm).to_bytes(3,'big'); t0=0
    for t,m in ev: k=max(0,int(round(t*480))); b+=vl(max(0,k-t0))+m; t0=max(t0,k)
    b+=b'\0\xff\x2f\0'; return b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(b))+b
def render(mid,wav,gain=.55): subprocess.check_call(['fluidsynth','-ni','-q','-r',str(SR),'-g',str(gain),'-R','1','-C','1','-o','synth.reverb.room-size=0.62','-o','synth.reverb.damp=0.35','-o','synth.reverb.level=0.55','-o','synth.reverb.width=0.9','-o','synth.chorus.level=0.6','-o','synth.polyphony=512','-F',wav,SF,mid],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def song(n,out,kind,once):
    import wave
    from scipy.signal import butter,sosfilt,sosfiltfilt
    g,s=A.rich(n,*G['build'](n)); dr={v:k for k,v in G['DR'].items()}; q=4*s.get('speed',6)*2.5/s['bpm']; bpm=60/q; R=np.random.RandomState(len(g)); ch={}; ev=[]; used=set()
    def chan(key,prog,pan,vol=100):
        if key in ch: return ch[key]
        c=[c for c in range(16) if c!=9][len(ch)%15]; ch[key]=c; ev.extend([(0,bytes([0xc0|c,prog])),(0,bytes([0xb0|c,10,pan])),(0,bytes([0xb0|c,7,vol])),(0,bytes([0xb0|c,91,58])),(0,bytes([0xb0|c,93,18]))]); return c
    ev+=[(0,bytes([0xb9,7,96])),(0,bytes([0xb9,91,40]))]; CH=len(g[0])
    for c in range(CH):
        for y,r in enumerate(g):
            x=r[c]
            if not x or x=='off': continue
            used.add(x[1]); t=y/4+R.randn()*.006
            if x[1] in dr:
                d=DRUM.get(dr[x[1]],42)
                if d=='timp': k=chan('timp',47,58); ev+=[(t,bytes([0x90|k,43,min(127,int(x[2]*2.1))])),(t+.9,bytes([0x80|k,43,0]))]; continue
                ev+=[(t,bytes([0x99,d,max(1,min(127,int(x[2]*1.75)))])),(t+.2,bytes([0x89,d,0]))]; continue
            p,v,tr,pan=GM.get(x[1],(0,.8,0,64)); e=y+1
            while e<len(g) and not g[e][c]: e+=1
            e=min(e,y+32,len(g)); L=(e-y)/4; note=x[0]+tr
            while note>104: note-=12
            k=chan((x[1],c if c<3 or c==10 else 9),p,int(np.clip(pan+(c%3-1)*8,8,120)),112 if c==0 else 92); vel=int(np.clip(x[2]*1.72*v*(1.10 if c==0 else .92)+R.randn()*2.5,8,124)); ev+=[(t,bytes([0x90|k,note,vel])),(t+max(.12,L*(.97 if L>.5 else .92)),bytes([0x80|k,note,0]))]
            if c==0 and kind=='3d' and x[1] in('brass','strings','flute') and L>=.75: k=chan('sus',49 if x[1]!='strings' else 60,64,70); ev+=[(t,bytes([0x90|k,note-(12 if note>76 else 0),int(vel*.55)])),(t+L*.97,bytes([0x80|k,note-(12 if note>76 else 0),0]))]      # the tune is held by a second section
    miss=[u for u in used if u not in GM and u not in dr]; T=f'/tmp/mus_{os.getpid()}'; open(T+'.mid','wb').write(midi(ev,bpm)); render(T+'.mid',T+'.wav'); w=wave.open(T+'.wav'); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768; w.close(); N=int(len(g)/4*q*SR)
    if len(a)<N: a=np.pad(a,((0,N-len(a)),(0,0)))
    if once: a=a[:N+int(1.6*SR)]; f=np.clip((len(a)-np.arange(len(a)))/(1.2*SR),0,1)[:,None]; a=a*f
    else: tail=a[N:N+3*SR]; a=a[:N].copy(); a[:len(tail)]+=tail[:len(a)]
    lo=sosfilt(butter(2,40,'hp',fs=SR,output='sos'),a,axis=0); a=lo; rms=np.sqrt((a**2).mean()); a=a*(.135/max(rms,1e-6)); a=np.tanh(a*1.05)/1.05*.96; w=wave.open(T+'.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32700).astype('<i2').tobytes()); w.close(); subprocess.check_call(['oggenc','-Q','-q','3.5','-o',out,T+'.wav']); [os.remove(T+x) for x in('.mid','.wav')]
    return f'{n} {len(a)/SR:.0f} s {os.path.getsize(out)>>10} KB'+(f' unknown {miss}' if miss else '')
# ---- effects: 32 kHz would be wasted on the small speakers; 22 kHz, in 16 bits, with a little room round them
def effects(d,names):
    from scipy.signal import butter,sosfilt
    S=22050; r=np.random.RandomState(4); q=lambda s:np.arange(int(s*S))/S; ph=lambda f:2*np.pi*np.cumsum(f)/S; ns=lambda n:r.normal(size=n); bp=lambda a,l,h:sosfilt(butter(2,[l,h],'bp',fs=S,output='sos'),a); lp=lambda a,h:sosfilt(butter(2,h,'lp',fs=S,output='sos'),a); en=lambda t,a,k:np.minimum(t/a,1)*np.exp(-t*k); E={}
    def bell(f,sec,k,part=((1,1),(2.01,.45),(2.98,.28),(4.2,.18),(5.4,.10))): t=q(sec); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k*(.7+.5*m**.8)) for m,a in part)*np.minimum(t/.002,1)
    def at(L,sec):
        o=np.zeros(int(sec*S))
        for t0,a in L: i=int(t0*S); a=a[:max(0,len(o)-i)]; o[i:i+len(a)]+=a
        return o
    def room(a,k=.16,sec=.25): n=int(sec*S); h=ns(n)*np.exp(-np.arange(n)/S*16); h=lp(h,5200); w=np.convolve(a,h)[:len(a)+n//2]; w*=np.abs(a).max()/max(1e-9,np.abs(w).max()); o=np.zeros(len(w)); o[:len(a)]=a; return o+w*k
    t=q(.30); E['jump']=(np.sin(ph(300+900*t**.7))+.35*np.sin(ph(600+1800*t**.7)))*en(t,.006,9)+bp(ns(len(t)),900,4000)*.10*en(t,.01,16)
    E['fish']=at([(0,bell(1318.5,.35,9)),(.065,bell(1760,.45,7))],.5); t=q(.20); E['swipe']=bp(ns(len(t)),1400,7000)*np.sin(np.pi*np.clip(t/.18,0,1))**2+.3*bp(ns(len(t)),500,1400)*en(t,.03,14)
    t=q(.26); E['hit']=np.sin(ph(210*np.exp(-t*14)+70))*en(t,.002,13)+.55*bp(ns(len(t)),500,5200)*en(t,.001,32); t=q(.16); E['bump']=np.sin(ph(150*np.exp(-t*10)+80))*en(t,.002,22)+.2*lp(ns(len(t)),900)*en(t,.001,40)
    E['power']=at([(i*.07,bell(f,.6,6)*.8) for i,f in enumerate((523,659,784,1047,1319))],.95); E['life']=at([(i*.09,bell(f,.7,5)) for i,f in enumerate((784,988,1175,1568,1175,1568))],1.2); t=q(.45); E['spring']=np.sin(ph(210+520*t+130*np.sin(2*np.pi*17*t)*np.exp(-t*4)))*en(t,.004,6)+.3*np.sin(ph(630+1500*t))*en(t,.004,12)
    E['bell']=bell(880,1.3,2.6,((.5,.4),(1,1),(1.19,.5),(1.56,.3),(2,.5),(2.51,.35),(3.01,.2),(4.1,.15))); E['clank']=bell(620,.4,11,((1,1),(1.47,.8),(2.09,.7),(2.56,.6),(3.9,.4),(5.3,.3)))+.3*at([(0,bp(ns(int(.05*S)),1500,8000))],.4)*1.
    t=q(.9); E['boom']=lp(ns(len(t)),1200)*en(t,.002,5.5)*1.3+np.sin(ph(95*np.exp(-t*5)+34))*en(t,.002,4.5)*.9; E['crack']=at([(i*.026+.02*r.rand(),bp(ns(int(.07*S)),500+600*r.rand(),6500)*np.exp(-np.arange(int(.07*S))/S*60)*(1-.09*i)) for i in range(9)],.4)
    E['gold']=at([(i*.085,bell(f,1.2,3.2)) for i,f in enumerate((659,831,988,1319))]+[(.36,bell(1661,1.4,2.6)*.7),(.36,bell(1976,1.4,2.6)*.6)],1.9); t=q(.7); w=bp(ns(len(t)),350,3800)*en(t,.012,6.5); E['splash']=w+at([(.10+.05*i,(lambda u:np.sin(ph((500+260*i)*(1+u*5)))*en(u,.004,26))(q(.12))*.25) for i in range(6)],.7)
    t=q(.045); E['type']=np.sin(ph(1250+0*t))*en(t,.002,70); t=q(.09); E['count']=(np.sin(ph(980+0*t))+.4*np.sin(ph(1960+0*t)))*en(t,.002,45); t=q(.34); E['pounce']=bp(ns(len(t)),700,5200)*np.sin(np.pi*np.clip(t/.3,0,1))**1.5*.8+np.sin(ph(260+700*t))*en(t,.02,8)*.5
    t=q(1.1); f=110+26*np.sin(2*np.pi*5*t)-34*t; v=sum(np.sin(ph(f*k)+k)*np.exp(-((k*110-520)/420)**2) for k in range(1,16)); E['roar']=(v*(1+.7*np.sin(2*np.pi*31*t))+.9*lp(ns(len(t)),900))*np.minimum(t/.06,1)*np.exp(-np.maximum(t-.55,0)*5)
    t=q(.16); E['wall']=bp(ns(len(t)),1200,5200)*en(t,.004,22)*(1+.8*np.sign(np.sin(2*np.pi*60*t))); t=q(.45); E['flip']=np.sin(ph(420+1000*t))*en(t,.01,5)*(.6+.4*np.sin(2*np.pi*15*t))+.35*bp(ns(len(t)),1500,6000)*(.5+.5*np.sin(2*np.pi*7*t))*en(t,.02,6); t=q(.2); E['throw']=np.sin(ph(900-3000*t))*en(t,.004,14)+.3*bp(ns(len(t)),900,4000)*en(t,.01,18)
    t=q(.75); E['warp']=(np.sin(ph(900*np.exp(-t*2.6)+110))+.5*np.sin(ph(1800*np.exp(-t*2.6)+220)))*(.6+.4*np.sin(2*np.pi*13*t))*en(t,.01,2.4); E['item']=at([(i*.055,bell(440*2**(k/12),.35,10)) for i,k in enumerate((0,4,7,12,9,16,19,24))],.8); t=q(.9); E['grow']=(np.sin(ph(130+520*t+30*np.sin(2*np.pi*9*t)))+.4*np.sin(ph(260+1040*t)))*np.minimum(t/.02,1)*np.clip((.9-t)/.15,0,1); t=q(.55); E['down']=(np.sin(ph(640*np.exp(-t*3)+100))+.4*np.sin(ph(1280*np.exp(-t*3)+200)))*en(t,.004,3.6)
    E['meow']=A.meow(520,.62,1); E['hurt']=A.meow(720,.40,2)
    for k in names: a=room(E[k],.05 if k in('type','count','wall') else .16); e=len(a); a=a*np.clip((e-np.arange(e))/(.02*S),0,1); a=a/np.abs(a).max()*{'type':.35,'count':.42,'swipe':.6,'wall':.5,'flip':.6,'fish':.62,'jump':.6,'splash':.7}.get(k,.8); (a*32700).astype('<i2').tofile(f'{d}/{k}.pcm')
if __name__=='__main__':
    from multiprocessing import Pool
    kind=sys.argv[1]; O='title house garden roof harbor cellar snow boss clear over end map'.split(); W=H+f'/../{kind}/romfs'; os.makedirs(W,exist_ok=True)
    if kind=='new': [A.make(n,o) for n,o in A.NEW]; G['SONGS']['mega']=A.MEGA; G['SONGS']['bonus']=A.BONUS; L=O+['mega','bonus']
    else: G['SONGS']['mega']=A.MEGA; [A.make(n,o) for n,o in A.OR]; A.make('garden',A.SLIDE,'slide'); A.make('house',dict(bpm=100,lead=['harp','flute'],harm=['clari','strings'],comp=('pad','strings'),counter='horn',drums=A.ORCH,fill="t.......t...t.tt|j...j...j.j.j.jj"),'hub'); L=O+['mega','slide','hub']
    ON=('clear','over','end') if kind=='3d' else ('clear','over'); J=[(n,f'{W}/{n}.ogg',kind,n in ON) for n in L if len(sys.argv)<3 or n in sys.argv[2:]]
    with Pool(4) as p:
        for r in p.starmap(song,J,1): print(r)
    effects(W,A.FX); os.makedirs(W+'/../gen',exist_ok=True); open(W+'/../gen/sounds.h','w').write('#define SONGS '+','.join(f'"{n}"' for n in L)+'\n#define EFFECTS '+','.join(f'"{n}"' for n in A.FX)+'\n#define ONCES '+','.join(str(int(n in ON)) for n in L)+'\n')
