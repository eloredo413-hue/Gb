"""A whole band for the phone versions: every song has its own style, several parts and a real mix (each group of instruments is played by itself, then put together with room, pressure and width). Recorded instruments: MuseScore General (MIT licence).
python3 tools/band.py out_dir [names]"""
import os,sys,struct,subprocess,wave,re
import numpy as np,warnings; warnings.filterwarnings("ignore")
from scipy.signal import butter,sosfilt,fftconvolve
SF='/usr/share/sounds/sf2/MuseScore_General_Full.sf2'; SR=44100; NOTE=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
QUAL={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'6':(0,4,7,9),'m6':(0,3,7,9),'9':(0,4,7,10,14),'m9':(0,3,7,10,14),'M9':(0,4,7,11,14),'13':(0,4,10,14,21),'dim':(0,3,6,9),'m7b5':(0,3,6,10),'sus4':(0,5,7),'add9':(0,4,7,14),'5':(0,7,12),'7b9':(0,4,7,10,13),'aug':(0,4,8)}
def pit(s): m=re.match(r'([A-G])([#b]?)(-?\d)$',s); return NOTE[m[1]]+(m[2]=='#')-(m[2]=='b')+12*(int(m[3])+1)
def chord(s): s,_,b=s.partition('/'); m=re.match(r'([A-G][#b]?)(.*)$',s); r=lambda q:(NOTE[q[0]]+q.count('#')-q.count('b'))%12; return r(m[1]),QUAL[m[2]],r(b) if b else r(m[1])
def tune(s):
    """'C5 E5:4 -:2' -> (place, length, note) in sixteenths"""
    t=0; o=[]
    for w in s.replace('|',' ').split(): n,_,l=w.partition(':'); l=float(l or 2); n!='-' and o.append((t,l,pit(n))); t+=l
    return o,t
class Band:
    def __init__(s,bpm,swing=0,sw16=0,seed=1,key=0): s.q=60/bpm; s.swing,s.sw16,s.key=swing,sw16,key; s.R=np.random.RandomState(seed); s.ev={}; s.pre={}; s.ch={}; s.bar=0; s.last={}; s.marks=[]
    def when(s,t):
        """sixteenths -> seconds, with the lilt of the style"""
        q,f=divmod(t/4,1)
        if s.swing: m=.5+s.swing/2; f=f/.5*m if f<.5 else m+(f-.5)/.5*(1-m)
        if s.sw16: h,g=divmod(f*2,1); m=.5+s.sw16/2; g=g/.5*m if g<.5 else m+(g-.5)/.5*(1-m); f=(h+g)/2
        return (q+f)*s.q
    def chan(s,stem,ins,pan,vol,bank=0):
        k=(stem,ins,pan)
        if k not in s.ch:
            used=[c for (st,*_),c in s.ch.items() if st==stem]; c=next(c for c in range(16) if c!=9 and c not in used); s.ch[k]=c; e=s.pre.setdefault(stem,[]); e+=[bytes([0xb0|c,0,bank]),bytes([0xc0|c,ins]),bytes([0xb0|c,10,pan]),bytes([0xb0|c,7,vol]),bytes([0xb0|c,91,0]),bytes([0xb0|c,93,0])]
        return s.ch[k]
    def put(s,stem,c,t,l,n,v,tight=.006,late=0.):
        a=s.when(t)+s.R.randn()*tight+late; b=max(a+.045,s.when(t+l)-.012); v=int(np.clip(v*127+s.R.randn()*3.2,6,127)); n=int(n)
        while n>108: n-=12
        s.ev.setdefault(stem,[]).extend([(max(0,a),1,bytes([0x90|c,n,v])),(b,0,bytes([0x80|c,n,0]))])
    def swell(s,stem,c,t,l,a,b):
        n=max(2,int(l)); [s.ev.setdefault(stem,[]).append((s.when(t+l*i/n),.5,bytes([0xb0|c,11,int(np.clip(a+(b-a)*np.sin(np.pi*min(1,i/n*1.1)),0,127))]))) for i in range(n+1)]
    # ---- the players. t0: where the part begins, in sixteenths; ch: chords, one a bar
    def lead(s,t0,mel,ins,stem='lead',vol=.80,pan=64,up=0,art=.94,second=None,ch=None,slide=0,late=0.,lvl=104,hold=0):
        """second: also play the next chord note below, that loud"""
        N,_=tune(mel); c=s.chan(stem,ins,pan,lvl); w=[]
        for i,(t,l,n) in enumerate(N):
            v=vol*(1.08 if t%8==0 else 1.0 if t%4==0 else .90)*(1+.10*np.sin(np.pi*(t%64)/64)); k=n+up+s.key; L=l*art if l>1.5 else l*.9
            if slide and l>=4 and i%3==0: s.put(stem,c,t0+t-.45,.4,k-1,v*.55,.002); 
            if l>=5 and hold: s.swell(stem,c,t0+t,l,86,122)
            elif hold: s.ev.setdefault(stem,[]).append((s.when(t0+t)-.004,.4,bytes([0xb0|c,11,112])))
            if l>=6: s.ev.setdefault(stem,[]).extend([(s.when(t0+t+2.5),.5,bytes([0xb0|c,1,46])),(s.when(t0+t+l)-.02,.5,bytes([0xb0|c,1,0]))])
            s.put(stem,c,t0+t,L,k,v,.005,late)
            if second and ch and (l>=2 or t%4==0):
                C_=ch[int(t//16)%len(ch)].split('+'); r,q,_=chord(C_[int(t%16*len(C_)//16)]); P=sorted({(r+x)%12 for x in q[:4]}); m=n-3
                while m%12 not in P: m-=1
                s.put(stem,c,t0+t,L,m+up+s.key,v*second,.007,late)
    def comp(s,t0,ch,ins,pat,stem='keys',vol=.55,pan=50,mid=60,lvl=92,strum=0.,n=4,hold=0,rep=1):
        """pat: 'place-length-loudness' ...; loudness 1..9. voices move as little as they can. a letter in front of the loudness: b only the lowest, t only the upper ones, 0-7 just that voice"""
        c=s.chan(stem,ins,pan,lvl); prev=s.last.get((stem,ins,pan)); P=pat.split('/')
        for i,x in enumerate(ch):
            for h,x_ in enumerate(x.split('+')):
                r,q,_=chord(x_); q=q[-n:] if len(q)>n else q; best=None; H=len(x.split('+')); pc=[(r+k)%12 for k in q]
                for d in range(-7,8):
                    v=sorted(mid+d+((p-(mid+d))%12) for p in pc); k=sum(abs(a-b) for a,b in zip(v,prev)) if prev and len(prev)==len(v) else abs(np.mean(v)-mid-5)*2; k+=abs(np.mean(v)-mid-5)*.7
                    if best is None or k<best[0]: best=(k,v)
                v=prev=best[1]
                for e in P[i%len(P)].split():
                    m=re.match(r'([\d.]+)-([\d.]+)-(\w*?)(\d)$',e); a,l,w,u=float(m[1]),float(m[2]),m[3],int(m[4])
                    if H>1 and not(h*16/H<=a<(h+1)*16/H): continue
                    vv=v if not w else v[:1] if w=='b' else v[1:] if w=='t' else [ (v+[k+12 for k in v]+[k+24 for k in v])[int(z,16)] for z in w]
                    if hold: s.swell(stem,c,t0+i*16+a,l,60+u*4,72+u*6)
                    for j,k in enumerate(vv): s.put(stem,c,t0+i*16+a+strum*j,l,k+s.key,vol*(.40+.6*u/9),.004)
            s.last[(stem,ins,pan)]=prev
    def bass(s,t0,ch,ins,pat,stem='bass',vol=.86,lvl=112,lo=28):
        """pat: 'degree@place-length' with 1 3 5 7 8 = notes of the chord, 6 the sixth, n = half a step below the next root, w a whole walking bar"""
        c=s.chan(stem,ins,64,lvl); P=pat.split('/'); at=lambda p:lo+((p-lo)%12)
        for i,x in enumerate(ch):
            C=x.split('+'); nx=chord(ch[(i+1)%len(ch)].split('+')[0])[2]
            if P[i%len(P)]=='w':
                L=[]
                for h,x_ in enumerate(C): r,q,b=chord(x_); L+=[b,(r+q[1])%12,(r+q[2])%12,(nx+(1 if s.R.rand()<.5 else -1))%12] if len(C)==1 else [b,(r+q[1 if h else 2])%12]
                if s.R.rand()<.35 and len(C)==1: L[1],L[2]=L[2],(chord(x)[0]+9)%12
                y=at(L[0]+s.key)
                for j,p in enumerate(L): p=(p+s.key)%12; y=min((p+12*o for o in range(2,5) if lo<=p+12*o<=lo+22),key=lambda z:abs(z-y)+(.1 if z<y else 0)); s.put(stem,c,t0+i*16+j*4,3.7,y,vol*(1.05 if j%2==0 else .95),.005); 
                if s.R.rand()<.3: s.put(stem,c,t0+i*16+14,1.4,y,vol*.6)
                continue
            for e in P[i%len(P)].split():
                d,a,l=re.match(r'([\w.]+)@([\d.]+)-([\d.]+)',e).groups(); a=float(a); r,q,b=chord(C[min(len(C)-1,int(a*len(C)//16))]); g=d.endswith('g'); d=d.rstrip('g')
                p=at((b if d=='1' else r)+s.key)+(0 if d in '18' else q[1] if d=='3' else q[2] if d=='5' else 9 if d=='6' else (q[3] if len(q)>3 else 10) if d=='7' else 0)+(12 if d=='8' else 0)
                if d=='n': p=at(nx+s.key)-1
                if d=='5l': p=at(r+s.key)+q[2]-12
                if p>lo+26: p-=12
                s.put(stem,c,t0+i*16+a,float(l),p,vol*(.45 if g else 1),.004)
    def drums(s,t0,bars,pat,kit=0,vol=.9,stem='drums',lvl=108):
        """pat: {note: 'x...' of 16 or 32 signs}; 1..9 how loud"""
        e=s.pre.setdefault(stem,[]); k=bytes([0xc9,kit]); 
        if not e: e+=[k,bytes([0xb9,7,lvl]),bytes([0xb9,91,0])]
        elif k not in e: s.ev.setdefault(stem,[]).append((max(0,s.when(t0)-.03),.1,k))
        for n,p in pat.items():
            for i in range(bars):
                P=p.split('/'); w=P[i%len(P)]
                for j,x in enumerate(w):
                    if x!='.': a=s.when(t0+i*16+j*16/len(w))+s.R.randn()*.0035; v=int(np.clip(int(x)/9*vol*127*(1+s.R.randn()*.05),5,127)); s.ev.setdefault(stem,[]).extend([(max(0,a),1,bytes([0x99,n,v])),(a+.12,0,bytes([0x89,n,0]))])
    def fill(s,t0,kind=0,vol=.85,stem='drums'):
        F=['38:..5.6.77 48:4.......','38:5.55 45:....66.. 43:......88','38:3344 38:....5678','48:66...... 45:..66.... 43:....77.. 41:......88'][kind%4]
        for w in F.split(): n,p=w.split(':'); s.drums(t0+8,1,{int(n):p+'.'*(8-len(p))+'........'},vol=vol,stem=stem)
    def crash(s,t0,n=49,v='8',stem='drums'): s.drums(t0,1,{n:v+'...............'},stem=stem)
def vl(n):
    o=[n&127]; n>>=7
    while n: o.append(n&127|128); n>>=7
    return bytes(o[::-1])
def midi(pre,ev):
    b=b'\0\xff\x51\x03'+int(5e5).to_bytes(3,'big')+b''.join(b'\0'+m for m in pre); T=0
    for t,_,m in sorted(ev,key=lambda e:(e[0],e[1])): k=int(round(t*44100)); b+=vl(max(0,k-T))+m; T=max(T,k)
    b+=b'\0\xff\x2f\0'; return b'MThd'+struct.pack('>IHHH',6,0,1,22050)+b'MTrk'+struct.pack('>I',len(b))+b
def sos(a,k,f,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),a,axis=0)
def shelf(a,f,g): return a+(sos(a,'hp',f,1))*(10**(g/20)-1)
_IR={}; LV={}                                                                # LV: how loud each group is while it plays
def room(a,sec,bright,pre=.018):
    k=(sec,bright)
    if k not in _IR:
        r=np.random.RandomState(7); n=int(sec*SR); t=np.arange(n)/SR; h=r.randn(n,2)*np.exp(-t*6.9/sec)[:,None]; lo=sos(h,'lp',bright); hi=(h-lo)*np.exp(-t*14/sec)[:,None]; h=lo+hi*.5; e=np.zeros((int(.09*SR),2))
        for i in range(18): e[int((.008+.078*r.rand())*SR),r.randint(2)]+=r.choice([-1,1])*(1-.045*i)
        h[:len(e)]+=e*1.6; h=np.concatenate([np.zeros((int(pre*SR),2)),h]); _IR[k]=sos(h/np.sqrt((h**2).sum(0)),'hp',180)
    return np.stack([fftconvolve(a[:,c],_IR[k][:,c])[:len(a)] for c in(0,1)],1)
def press(a,thr,ratio,att=.008,rel=.16,make=1.):
    """a compressor over both sides, in steps of 32 samples"""
    n=len(a)//32; e=np.abs(a[:n*32]).max(1).reshape(n,32).max(1); g=np.zeros(n); y=0; A,R_=np.exp(-32/SR/att),np.exp(-32/SR/rel)
    for i,x in enumerate(e): y=x+(y-x)*(A if x>y else R_); g[i]=y
    G=np.where(g>thr,(np.maximum(g,1e-6)/thr)**(1/ratio-1),1.); G=np.interp(np.arange(len(a)),np.arange(n)*32+16,G); return a*G[:,None]*make
#        gain, high pass, brightness dB above 5 kHz, room, width, compressor
MIX=dict(drums=(1.0,32,3.0,.10,1.0,(.40,3)),perc=(.80,140,1.5,.16,1.25,None),bass=(.80,34,0,.02,.35,(.30,4)),keys=(.80,120,1.0,.20,1.15,None),pad=(.62,170,.5,.36,1.35,None),lead=(1.02,150,1.2,.22,.8,(.42,2.4)),horns=(.82,130,1.0,.24,1.15,(.45,2.5)),spark=(.55,320,1.5,.34,1.3,None))
def mix(B,secs,name,space=(1.5,4200),mx={},loud=.150):
    out=np.zeros((int(secs*SR),2)); wet=np.zeros_like(out); T=f'/tmp/band_{os.getpid()}'
    for st,ev in B.ev.items():
        open(T+'.mid','wb').write(midi(B.pre.get(st,[]),ev)); subprocess.check_call(['fluidsynth','-ni','-q','-r',str(SR),'-g','.42','-R','0','-C','0','-O','float','-T','wav','-o','synth.polyphony=600','-F',T+'.wav',SF,T+'.mid'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        from scipy.io import wavfile; a=wavfile.read(T+'.wav')[1].astype(float); a=np.pad(a[:len(out)],((0,max(0,len(out)-len(a))),(0,0))); g,hp,br,rv,wd,cp=MIX[st]; g*=mx.get(st,1); a=sos(a,'hp',hp); a=shelf(a,5000,br) if br else a; p=np.quantile(np.abs(a).max(1),.995)+1e-9; a*=.5/p
        if cp: a=press(a,*cp); a*=.5/(np.quantile(np.abs(a).max(1),.995)+1e-9)
        m,d=a.mean(1,keepdims=True),(a[:,:1]-a[:,1:])/2*wd; a=np.concatenate([m+d,m-d],1)*g; LV.setdefault(name,{})[st]=20*np.log10(np.sqrt((a**2).mean(1).reshape(-1)[np.abs(a).max(1)>.004].mean())+1e-9); out+=a; wet+=a*rv
    [os.remove(T+x) for x in('.mid','.wav')]
    o=out+room(wet,*space)*1.0; o=shelf(sos(o,'hp',28),5200,2.6); lo=sos(o,'lp',160); s=o-lo; o=lo.mean(1,keepdims=True)+s; o=press(o,.62,1.8,.012,.22); r=np.sqrt((o**2).mean()); o*=loud/r; o=press(o,.80,6,.002,.09); o=np.tanh(o*1.02)/1.02; return np.clip(o,-.985,.985)
def save(path,a,q=5): 
    T=f'/tmp/bw_{os.getpid()}.wav'; w=wave.open(T,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); d=np.random.RandomState(1).rand(*a.shape)-.5; w.writeframes(np.int16(np.clip(a*32600+d,-32768,32767)).tobytes()); w.close(); subprocess.check_call(['oggenc','-Q','-q',str(q),'-o',path,T]); os.remove(T)
