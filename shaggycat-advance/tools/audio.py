"""The soundtrack, played by a small sampled band (as on a 16-bit console), and the sound effects.
The tunes are the ones from the Game Boy games, arranged again: new bands, answering voices, echoes, drum fills and extra verses.
Makes gen/audio/*.xm and *.wav for maxmod's mmutil."""
import os,sys,struct,wave
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(H)+'/gen/audio/'
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def note(s): return N[s[:-1]]+12*(int(s[-1])+1)
Q={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'M7':(0,4,7,11),'m7':(0,3,7,10)}
def chord(c): r=c[:2] if len(c)>1 and c[1]=='#' else c[:1]; return N[r],Q[c[len(r):]]
def mel(s):
    o=[]; t=0
    for x in s.split():
        n,_,l=x.partition(':'); l=int(l or 2)
        if n!='-': o.append((t,note(n),l))
        t+=l
    return o,t
# ------------------------------------------------------------------ the instruments
SR=16000; rng=np.random.RandomState(3)
def wt(h,cyc=32,n=1): x=np.arange(cyc*n)/cyc*2*np.pi; return sum(a*np.sin(k*x+p) for k,a,p in h)
def tone(f,sec,h,dec,bright=0.,att=.004,noise=0,bend=0):
    """a struck or plucked sound: higher partials die sooner"""
    t=np.arange(int(sec*SR))/SR; a=sum(v*np.sin(2*np.pi*f*k*t*(1+bend*np.exp(-t*30)))*np.exp(-t*dec*(1+bright*(k-1))) for k,v in h if f*k<SR*.46); 
    if noise: a=a+rng.normal(size=len(t))*np.exp(-t*90)*noise
    return a*np.minimum(t/att,1)*np.minimum((t[-1]-t)/.01,1)
def long(f,sec,h,vib=.0,att=.03,cho=0,noise=0):
    """a held sound with a clean loop at its end: (data, loop start, loop length)"""
    q=int(round(f*2/11)) if vib else 170 if cho else 32; L=int(round(SR/f*q)); f=SR*q/L     # the loop holds one wave of the vibrato, or one beat of the chorus (10 cents)
    n=int(sec*SR); t=np.arange(n+L)/SR; fl=SR/L; a=np.zeros(n+L); r=np.random.RandomState(5)
    for k,v in h:
        if f*k>SR*.46: continue
        for d in ((0,) if not cho else (-cho,0,cho)): a+=v*np.sin(2*np.pi*(f*k+d*fl*max(1,round(k*.7)))*t+r.uniform(0,6.28)+vib*2.2*k**.7*np.sin(2*np.pi*fl*t))/(3 if cho else 1)*(1+vib*np.sin(2*np.pi*fl*t))
    if noise: b=np.fft.irfft(np.fft.rfft(r.normal(size=L))*np.exp(-((np.fft.rfftfreq(L,1/SR)-f*2)/(f*1.2))**2),L); b/=np.abs(b).max(); a+=np.tile(b,(n+L)//L+1)[:n+L]*noise
    a*=np.minimum(t/att,1); return a,n,L
saw=lambda n,p=1.:[(k,1/k**p) for k in range(1,n)]
INS={}                                         # name: (data, loop start, loop length, note it was made at, volume envelope, fade)
def ins(n,d,at,env=None,fade=2000,vol=64): a,s,l=d if isinstance(d,tuple) else (d,0,0); a=np.asarray(a); a=np.round(a/np.abs(a).max()*120).astype(int); INS[n]=(a,s,l,at,env,fade,vol)
F=lambda m:440*2**((m-69)/12)
ins('piano',tone(F(60),1.1,[(1,1),(2,.55),(3,.3),(4,.22),(5,.12),(6,.08),(7,.05)],2.6,.42,noise=.05),60)
ins('vibes',tone(F(72),1.3,[(1,1),(4,.35),(10,.08)],2.4,.5),72)
ins('marimba',tone(F(67),.55,[(1,1),(4,.4),(9.2,.12)],7.5,.7,noise=.08),67)
ins('pluck',tone(F(60),.45,[(1,1),(2,.7),(3,.45),(4,.3),(5,.2),(6,.12)],8,.5,noise=.12),60)          # strings, plucked
ins('guitar',tone(F(60),.9,[(1,1),(2,.8),(3,.5),(4,.4),(5,.25),(6,.2),(7,.12),(8,.1)],3.6,.35,noise=.06),60)
ins('celesta',tone(F(84),1.0,[(1,1),(3,.16),(4.02,.22)],3.6,.6),84)
ins('steel',tone(F(67),.8,[(1,1),(2,.75),(3.02,.3),(4.05,.22),(5.1,.1)],4.2,.35,bend=.01),67)
ins('flute',long(F(72),.18,[(1,1),(2,.28),(3,.1),(4,.03)],vib=.10,att=.045,noise=.05),72,[(0,40),(6,64),(30,54),(60,0)])
ins('clari',long(F(60),.12,[(1,1),(3,.5),(5,.28),(7,.14),(9,.06),(2,.05)],vib=.05,att=.03),60,[(0,48),(4,64),(30,52),(50,0)])
ins('accord',long(F(60),.10,saw(12,1.0)+[(2,.4)],cho=1,att=.025),60,[(0,40),(4,60),(30,54),(44,0)])
ins('strings',long(F(60),.25,saw(9,1.35),cho=1,att=.14),60,[(0,16),(12,58),(50,52),(100,0)],700)
ins('brass',long(F(60),.12,[(1,1),(2,.9),(3,.75),(4,.5),(5,.35),(6,.2),(7,.12)],vib=.04,att=.022),60,[(0,30),(3,64),(12,48),(30,44),(44,0)])
ins('organ',long(F(60),.05,[(1,1),(2,.8),(3,.6),(4,.5),(6,.3),(8,.25)],cho=1,att=.006),60,[(0,64),(30,60),(38,0)])
ins('fuzz',long(F(48),.08,[(k,(1 if k%2 else .55)/k**.55) for k in range(1,15)],cho=1,att=.004),48,[(0,64),(20,48),(60,40),(70,0)])
ins('upright',tone(F(40),.8,[(1,1),(2,.6),(3,.25),(4,.12),(5,.05)],4.0,.5,noise=.05,bend=.02),40)
ins('tuba',long(F(40),.10,[(1,1),(2,.55),(3,.28),(4,.1)],att=.02),40,[(0,64),(8,44),(18,30),(30,0)])
ins('ebass',tone(F(40),.7,[(1,1),(2,.8),(3,.5),(4,.35),(5,.2),(6,.1)],3.6,.35,noise=.08),40)
t=np.arange(int(.22*SR))/SR; ins('kick',np.sin(2*np.pi*np.cumsum(150*np.exp(-t*38)+48)/SR)*np.exp(-t*15)+rng.normal(size=len(t))*np.exp(-t*300)*.3,60)
t=np.arange(int(.2*SR))/SR; ins('snare',rng.normal(size=len(t))*np.exp(-t*22)*.55+np.sin(2*np.pi*195*t)*np.exp(-t*30)*.7,60)
t=np.arange(int(.22*SR))/SR; b=rng.normal(size=len(t)); ins('brush',np.convolve(b,[1,-.7])[:len(t)]*np.sin(np.pi*np.minimum(t/.22,1))**.6*np.exp(-t*12)*.5,60)
t=np.arange(int(.05*SR))/SR; ins('hat',np.diff(rng.normal(size=len(t)+1))*np.exp(-t*95),60)
t=np.arange(int(.35*SR))/SR; ins('open',np.diff(rng.normal(size=len(t)+1))*np.exp(-t*12),60)
t=np.arange(int(.08*SR))/SR; ins('shake',np.diff(rng.normal(size=len(t)+1))*np.sin(np.pi*t/.08)**2,60)
t=np.arange(int(.12*SR))/SR; ins('wood',np.sin(2*np.pi*880*t)*np.exp(-t*55)+.5*np.sin(2*np.pi*1420*t)*np.exp(-t*80),60)
t=np.arange(int(.3*SR))/SR; ins('conga',np.sin(2*np.pi*np.cumsum(60*np.exp(-t*50)+230)/SR)*np.exp(-t*17)+rng.normal(size=len(t))*np.exp(-t*200)*.2,60)
t=np.arange(int(.7*SR))/SR; ins('crash',np.diff(rng.normal(size=len(t)+1))*np.exp(-t*5.5),60)
t=np.arange(int(.35*SR))/SR; ins('sleigh',sum(np.sin(2*np.pi*f*t+f) for f in(3310,4170,5230,6120,7010))*np.exp(-t*11)*(.6+.4*np.sin(2*np.pi*23*t)),60)
t=np.arange(int(.9*SR))/SR; ins('timp',(np.sin(2*np.pi*110*t)+.5*np.sin(2*np.pi*165*t)+.25*np.sin(2*np.pi*220*t))*np.exp(-t*5)+rng.normal(size=len(t))*np.exp(-t*120)*.2,45)
IN=list(INS); DR={'k':'kick','s':'snare','b':'brush','h':'hat','o':'open','x':'shake','w':'wood','c':'conga','C':'crash','j':'sleigh','t':'timp'}
# ------------------------------------------------------------------ the tunes: 16 steps a bar
src=os.path.join(H,'tunes.py'); exec(open(src).read())
def third(n,ch,up):
    """the chord note nearest under (or over) a melody note"""
    r,q=chord(ch); c=[x for x in range(n-(12 if not up else -3),n+(-2 if not up else 12)) if (x-r)%12 in q]; return (c[-1] if not up else c[0]) if c else n
def build(name):
    """-> list of rows; every cell (note, instrument, volume) or None"""
    s=SONGS[name]; ch=s['chords'].split(); M,L=mel(s['mel']); bars=len(ch); assert L==bars*16,(name,L,bars*16); T=[]; forms=s.get('form',1); total=L*forms; G=[[None]*CHN for _ in range(total)]
    def put(t,c,n,i,v,l=0):
        t=int(t)
        if t<total: G[t][c]=(n,i,v)
        if l and t+l<total and G[t+l][c] is None: G[t+l][c]='off'
    for f in range(forms):
        o=f*L; lead=s['lead'][f%len(s['lead'])]; harm=s.get('harm',[None])[f%len(s.get('harm',[None]))]; tr=s.get('oct',[0])[f%len(s.get('oct',[0]))]*12
        for t,n,l in M:
            put(o+t,0,n+tr,lead,50,l); put(o+t+3,1,n+tr,lead,15,l)                      # the echo, three steps later
            if harm and l>=2: put(o+t,2,third(n+tr,ch[t//16],0),harm,28,l)
        for b,c in enumerate(ch):
            r,q=chord(c); t=o+b*16; base=60+r-(12 if r>5 else 0); st=s['comp']
            if st[0]=='pad':
                for k in(0,1): put(t,3+k,base+q[k+(0 if k else 0)],st[1],24,16)
                put(t,5,base+q[2]-(12 if base+q[2]>70 else 0),st[1],22,16)
            elif st[0]=='stab':
                for p in st[2]:
                    for k in range(3): put(t+p,3+k,base+q[k],st[1],30,2)
            elif st[0]=='roll':
                S=[base+x for x in q[:3]]+[base+12+q[0]]
                for k,p in enumerate(st[2]): 
                    if p!='-': put(t+k,3+(k%3),S[int(p)]+(12 if len(st)>3 else 0),st[1],30)
            bs=36+r+(0 if r>3 else 12); bs=bs-12 if bs>47 else bs; i=s['bass'][0]
            for tok in s['bass'][1].split():
                p,d,l=tok.split(','); nx=chord(ch[(b+1)%bars])[0]; d={'r':0,'5':7,'o':12,'3':q[1],'6':9,'a':((nx-r-1)%12) if ((nx-r-1)%12)<8 else (nx-r-1)%12-12}[d]; put(t+int(p),6,bs+d,i,52,int(l))
            P=s['drums'][(b%len(s['drums']))] if not (b==bars-1 and s.get('fill')) else s['fill']
            for row,line in enumerate(P.split('|')):
                for k,x in enumerate(line):
                    if x!='.' : low=x.lower() if x not in DR else x; put(t+k,7+row,60 if low!='t' else 33+r+(12 if r<3 else 0),DR[low],{'k':54,'s':40,'b':34,'h':20,'o':18,'x':22,'w':26,'c':34,'C':28,'j':20,'t':50}[low]+(0 if k%4==0 else -5))
    return G,s
CHN=10; PAN=(118,176,84,100,128,156,128,128,168,92)
def xm(name):
    G,s=build(name); sp=s.get('speed',6); swing=s.get('swing'); used=sorted({c[1] for r in G for c in r if c and c!='off'},key=IN.index); rows=64; np_=(len(G)+rows-1)//rows
    b=b'Extended Module: '+name.encode().ljust(20)+b'\x1a'+b'shaggy cat tools    '+struct.pack('<H',0x104)+struct.pack('<I8H',276,np_,0,CHN,np_,len(used),1,sp,s['bpm'])+bytes(range(np_)).ljust(256,b'\0')
    for p in range(np_):
        d=b''; R=G[p*rows:p*rows+rows]
        for y,r in enumerate(R):
            for c,x in enumerate(r):
                fx=(8,PAN[c]) if x and x!='off' else None
                if swing and c==CHN-1 and not x: fx=(15,swing[y%2])     # swing: long and short steps
                if x=='off': d+=b'\x81'+bytes([97])
                elif x: n,i,v=x; d+=b'\x9f'+bytes([n-11,used.index(i)+1,0x10+max(1,min(64,v)),*fx])
                elif fx: d+=b'\x98'+bytes(fx)
                else: d+=b'\x80'
        b+=struct.pack('<IBHH',9,0,len(R),len(d))+d
    for n in used:
        a,ls,ll,at,env,fade,vol=INS[n]; st=12*np.log2(SR/8363)-(at-60); rel=int(np.floor(st+.5)); fine=int(round((st-rel)*128)); pts=env or []; sus=max(0,len(pts)-2)
        b+=struct.pack('<I',263)+n.encode().ljust(22,b'\0')+struct.pack('<BHI',0,1,40)+bytes(96)+b''.join(struct.pack('<HH',*q) for q in pts).ljust(48,b'\0')+bytes(48)+struct.pack('<14BHH',len(pts),0,sus,0,0,0,0,0,3 if pts else 0,0,0,0,0,0,fade,0)+bytes(20)
        d8=np.diff(np.concatenate([[0],a]))&255; b+=struct.pack('<IIIBbBBbB',len(a),ls,ll,64,max(-128,min(127,fine)),1 if ll else 0,128,rel,0)+n.encode().ljust(22,b'\0')+bytes(d8.astype(np.uint8))
    open(OUT+name+'.xm','wb').write(b)
# ------------------------------------------------------------------ sound effects
def fx():
    sr=16000; q=lambda s:np.arange(int(s*sr))/sr; sw=lambda f:np.sin(2*np.pi*np.cumsum(f)/sr); r=np.random.RandomState(9); lp=lambda a,k:np.convolve(a,np.ones(k)/k,'same'); fd=lambda t:np.clip((t[-1]-t)/.02,0,1)*np.minimum(t/.002,1); E={}
    def ring(ns,step,ln,dec=8,h=((1,1),(2,.4),(4,.2))):
        t=q(step*(len(ns)-1)+ln); a=np.zeros(len(t))
        for i,n in enumerate(ns): i0=int(i*step*sr); u=t[:len(t)-i0]; a[i0:]+=sum(v*np.sin(2*np.pi*F(n)*k*u) for k,v in h if F(n)*k<7500)*np.exp(-u*dec)*np.minimum(u/.003,1)
        return a*fd(t)
    t=q(.24); E['jump']=(sw(300+1500*t)+.4*sw(600+3000*t))*np.exp(-t*8)*fd(t)
    E['fish']=ring([88,95],.05,.28,12); E['gold']=ring([76,80,83,88,92,95],.055,.7,5)
    t=q(.2); E['swipe']=lp(r.normal(size=len(t)),3)*np.sin(np.pi*t/.2)**2*(.4+.6*np.sin(2*np.pi*7*t)**2)
    t=q(.24); E['hit']=(np.tanh(3*sw(420*np.exp(-t*14)+70))+r.normal(size=len(t))*np.exp(-t*40)*.8)*np.exp(-t*14)*fd(t)
    sys.path.insert(0,os.path.join(H,'..','..','shaggycat-3ds','tools')); import meow as MW                      # the voice of the 3DS cat, at half its rate
    from scipy import signal; voice=lambda v,k=1.0: signal.resample(np.asarray(v,float),int(len(v)*sr/MW.SR/k)); o=MW.hurt(); E['hurt']=voice(o); E['hurt2']=voice(o,1.09); E['hurt3']=voice(MW.meow(.46,((0,700),(.12,900),(.35,960),(.7,760),(1,540)),((0,.3),(.14,.8),(.42,1),(.8,.6),(1,.2)),((0,1),(.3,.6),(1,.25)),((0,0),(.03,.7),(.12,1),(.5,.85),(.8,.42),(1,0)),11,.18,.08))
    E['die']=voice(MW.meow(.95,((0,620),(.10,760),(.28,800),(.55,640),(.8,470),(1,340)),seed=5,rough=.16))
    t=q(.12); E['bump']=sw(180*np.exp(-t*12)+60)*np.exp(-t*26)*fd(t)
    E['power']=ring([67,71,74,79,83,86],.05,.5,7); E['life']=ring([76,79,88,84,86,91],.09,.6,6)
    t=q(.42); E['spring']=sw(200+520*t/.42+90*np.sin(2*np.pi*22*t)*np.exp(-t*5))*np.exp(-t*5)*fd(t)
    E['bell']=ring([84,84],.2,1.0,3.6,((1,1),(2.76,.6),(5.4,.35),(.5,.3)))
    t=q(.3); E['clank']=sum(np.sin(2*np.pi*f*t) for f in(1210,1847,2753,3391))*np.exp(-t*18)*fd(t)
    t=q(.7); E['boom']=(lp(r.normal(size=len(t)),14)*3+sw(110*np.exp(-t*5)+34))*np.exp(-t*6)*fd(t)
    t=q(.55); E['splash']=(lp(r.normal(size=len(t)),2)*np.exp(-t*8)+.5*lp(r.normal(size=len(t)),9)*np.exp(-t*4))*np.minimum(t/.015,1)*fd(t)
    t=q(.05); E['type']=(sw(620+0*t)+.3*sw(1240+0*t))*np.exp(-t*60)*fd(t)
    t=q(.3); E['pounce']=(sw(900*np.exp(-t*5)+120)+lp(r.normal(size=len(t)),4)*.5)*np.exp(-t*5)*fd(t)
    t=q(.9); g=95+30*np.sin(np.pi*t/.9)+18*np.sin(2*np.pi*27*t); E['roar']=(np.tanh(4*sw(g))*.7+lp(r.normal(size=len(t)),5)*.7)*np.minimum(t/.06,1)*np.exp(-np.maximum(t-.4,0)*6)*fd(t)
    t=q(.26); E['crack']=(r.normal(size=len(t))*(np.exp(-t*60)+.6*np.exp(-np.abs(t-.06)*90)+.4*np.exp(-np.abs(t-.11)*80))+.5*sw(300*np.exp(-t*10)+90)*np.exp(-t*20))*fd(t)
    for k,a in E.items():
        a=np.clip(a/np.abs(a).max()*.92,-1,1); w=wave.open(OUT+k+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32700).astype('<i2').tobytes()); w.close()
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); fx()
    for n in SONGS: xm(n)
    print(sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))//1024,'KB of modules and effects')
