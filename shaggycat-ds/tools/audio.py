"""The music of both DS games. The tunes of the 2D games get second halves and a bigger band (14 voices, sharper samples, a choir that sings 'bah');
New Shaggy Cat plays them light and bouncy, Shaggy Cat 3D as an orchestra. audio.py -> new/gen/audio, 3d/gen/audio"""
import os,sys,wave
H0=os.path.dirname(os.path.abspath(__file__)); GB=os.path.join(H0,'../../shaggycat-advance/tools'); src_=open(GB+'/audio.py').read()
src_=src_.replace("SR=16000","SR=22050").replace("sr=16000","sr=22050").replace("H=os.path.dirname(os.path.abspath(__file__))",f"H={GB!r}").split("if __name__")[0]
def edit(a,b):
    global src_; assert src_.count(a)==1,(a,src_.count(a)); src_=src_.replace(a,b)
edit("CHN=10; PAN=(118,176,84,100,128,156,128,128,168,92)","CHN=14; PAN=(112,184,76,92,128,164,128,128,176,84,196,60,150,106)")
# voices 10..13: a second melody against the first, the choir, sparkle
edit("            bs=36+r+(0 if r>3 else 12)","""            if s.get('voc'):
                for p in s['voc'][b%len(s['voc'])]:
                    n1=base+q[1]; put(t+p,11,n1,'bah',30,2); put(t+p,12,base+q[2]+(0 if q[2]<8 else -12),'bah',28,2)
            if s.get('counter') and f%2==len(s['counter'])%2:
                S=[base+12+x for x in q[:3]]
                for k,(p,l) in enumerate(((0,6),(6,4),(10,6))): put(t+p,10,S[(k+b)%3],s['counter'],26,l)
            if s.get('spark') and f>0: 
                for k in range(0,16,4): put(t+k+2,13,base+24+q[(k//4+b)%3],s['spark'],16)
            bs=36+r+(0 if r>3 else 12)""")
edit("NH","NH") if 0 else None
G={'__file__':GB+'/audio.py','__name__':'gba'}; exec(compile(src_,'audio','exec'),G)
np=G['np']; SR=22050; ins,long,tone,F=G['ins'],G['long'],G['tone'],G['F']
def voice(f0,form,sec,seed=1,breath=.02):
    """a sung or miaowed sound: a buzz through moving resonances. f0(t), form(t) -> [(frequency, width, strength)]"""
    t=np.arange(int(sec*SR))/SR; f=f0(t); ph=2*np.pi*np.cumsum(f)/SR; a=np.zeros(len(t)); fm=form(t)
    for k in range(1,40):
        fk=f*k; g=sum(v/(1+((fk-c)/w)**2) for c,w,v in fm)/k**.35; a+=np.sin(ph*k+k*.7)*g*(fk<SR*.45)
    return a+np.random.RandomState(seed).normal(size=len(t))*breath*np.abs(a).max()
b=voice(lambda t:F(60)*(1-.02*np.exp(-t*30)),lambda t:[(420+430*np.minimum(t/.035,1),110,1),(1150,130,.6),(2600,200,.22)],.26); t=np.arange(len(b))/SR; ins('bah',b*np.minimum(t/.012,1)*np.exp(-np.maximum(t-.09,0)*16)*np.minimum((t[-1]-t)/.01,1),60)
ins('harp',tone(F(67),1.1,[(1,1),(2,.5),(3,.28),(4,.14),(5,.06)],3.2,.45,noise=.04),67); ins('horn',long(F(55),.16,[(1,1),(2,.8),(3,.42),(4,.2),(5,.09)],vib=.03,att=.06),55,[(0,20),(5,60),(30,56),(56,0)])
ins('banjo',tone(F(67),.5,[(1,.7),(2,1),(3,.9),(4,.7),(5,.5),(6,.4),(7,.25)],7,.18,noise=.2),67); ins('pizz',tone(F(60),.3,[(1,1),(2,.6),(3,.35),(4,.15)],13,.4,noise=.10),60)
ins('glock',tone(F(84),1.1,[(1,1),(2.76,.4),(5.4,.15)],4.2,.5),84); G['IN'][:]=list(G['INS']); S0=dict(G['SONGS'])
B=dict(
 house=("F G7 Em Am F G7 C G7","A5:4 C6:4 F5:4 A5:4 B5:4 D6:4 G5:8 G5 B5 E6:4 B5:4 G5:4 A5:6 G5 E5:4 -:4 F5 A5 C6 A5 F5:4 D5:4 G5 B5 D6 B5 G5:4 F5:4 E5 G5 C6 G5 E6:4 C6:4 D6:4 B5:4 G5:4 -:4"),
 garden=("C D7 Bm Em C D7 G D7","E5:3 G5:1 C6:4 B5:4 A5:4 F#5:3 A5:1 D6:4 C6:4 A5:4 B5 D6 F#5 B5 D6:4 B5:4 G5:6 F#5 E5:4 -:4 C6 B5 A5 G5 E5:4 G5:4 A5 B5 C6 D6 C6:4 A5:4 B5 A5 G5 B5 D6:4 G6:4 F#6:4 D6:4 A5:4 -:4"),
 roof=("Dm G C F Dm E7 Am E7","F5:3 E5:1 D5:4 F5:4 A5:4 G5:3 F5:1 D5:4 G5:4 B5:4 C6:6 B5 G5:4 E5:4 A5:6 G5 F5:4 C5:4 D5 F5 A5 D6 C6:4 A5:4 B5 A5 G#5 B5 E6:4 D6:4 C6 B5 A5 E5 A5:4 C6:4 B5:4 G#5:4 E5:4 -:4"),
 harbor=("Dm A# F C Dm A# C7 C7","D5 F5 A5 D6 A5:4 F5:4 D5 F5 A#5 D6 C6:4 A#5:4 A5:4 C6 A5 F5:4 C5:4 E5 G5 C6 E6 D6:4 C6:4 A5 D6 F6 D6 A5:4 F5:4 G5 A#5 D6 A#5 F5:4 D5:4 C5 E5 G5 A#5 C6:4 G5:4 A#5 A5 G5 E5 C5:4 -:4"),
 cellar=("Am Em B7 Em Am Em F B7","C6:3 B5:1 A5:4 E5:4 A5:4 B5:3 A5:1 G5:4 E5:4 B4:4 D#5 F#5 A5 F#5 B5:4 A5:4 G5:6 F#5 E5:4 -:4 A5 C6 E6 C6 A5:4 E5:4 G5 B5 E6 B5 G5:4 E5:4 F5 A5 C6 A5 F5:4 C5:4 B4 D#5 F#5 A5 B5:4 -:4"),
 snow=("F G Em Am Dm G7 C C7","A5:4 C6 A5 F5:4 A5:4 B5:4 D6 B5 G5:4 B5:4 G5:4 B5:4 E6:8 C6:6 B5 A5:4 E5:4 F5:4 A5:4 D6:4 C6:4 B5:4 G5:4 D5:4 F5:4 E5:4 G5:4 C6:4 E6:4 D6:4 A#5:4 G5:4 -:4"),
 title=("F G Em Am Dm G7 C C","A5:4 F5:4 A5 C6 F6:4 B5:4 G5:4 B5 D6 G6:4 E6:6 D6 B5:4 G5:4 C6:6 B5 A5:4 E5:4 F5:4 A5 D6 C6:4 A5:4 G5:4 B5 D6 F6:4 D6:4 E6:4 C6:4 G5:4 E5:4 C6:12 -:4"),
 map=("Dm G7 C A7","F5 A5 D6:4 C6:4 A5:4 B5 D6 G5:4 F5:4 D5:4 E5 G5 C6:4 G5:4 E5:4 C#5 E5 A5:4 G5:4 E5:4"))
D2=["k..h..h.k..h..h.|x.x.w.x.x.wxs.wx","k..h..h.k.kh..h.|x.x.w.x.xw.xs.xx"]; ORCH=["t.......t.......|j...j...j...j...","t.......t...t...|j...j...j...j.jj"]
def make(n,over,out=None):
    s=dict(S0[n]); 
    if n in B: s['chords']+=' '+B[n][0]; s['mel']+=' '+B[n][1]; s['form']=2
    s.update(over); G['SONGS'][out or n]=s; return out or n
BO=((0,6,10),(0,6,12)); X=('stab','banjo',(4,6,12,14))
NEW=[('title',dict(bpm=126,lead=['steel','brass'],harm=['clari','strings'],voc=((0,6),(0,6,12)),counter='clari',spark='glock')),('house',dict(bpm=152,lead=['clari','steel'],harm=['vibes','accord'],voc=((4,12),(4,10,12)),counter='vibes')),
 ('garden',dict(bpm=144,lead=['steel','flute'],harm=['accord','steel'],voc=((0,3),(8,11)),comp=('stab','guitar',(4,7,12,14)),drums=D2,counter='pluck',spark='glock')),('roof',dict(bpm=132,voc=((6,),(6,14)),lead=['clari','accord'],counter='pizz')),
 ('harbor',dict(bpm=138,lead=['steel','accord'],harm=['flute','steel'],voc=((2,10),(2,6,10)),counter='vibes')),('cellar',dict(bpm=112,lead=['pizz','clari'],harm=['clari','vibes'],voc=((0,),(12,)),counter='celesta')),('snow',dict(bpm=126,lead=['glock','flute'],harm=['vibes','celesta'],comp=('stab','pizz',(0,4,8,12)),voc=((0,8),(4,)),counter='clari',spark='celesta')),
 ('boss',dict(bpm=156,voc=((0,3,6),(0,3,6)),counter='brass')),('clear',dict(voc=((0,4,8),(0,4,8)))),('over',{}),('end',dict(voc=((0,8),(0,8)),counter='horn',spark='harp')),('map',dict(bpm=132,voc=((4,12),(4,12,14)),lead=['pizz','flute'],harm=['accord','pluck']))]
OR=[('title',dict(bpm=116,lead=['brass','strings'],harm=['horn','flute'],comp=('roll','harp','0-1-2-3-2-1-2-3-'),counter='horn',spark='glock')),('house',dict(bpm=126,lead=['flute','strings'],harm=['clari','flute'],comp=('stab','pizz',(0,4,8,10,12)),counter='horn')),
 ('garden',dict(bpm=128,lead=['brass','flute'],harm=['horn','strings'],comp=('stab','piano',(0,3,6,8,11,14)),drums=D2,counter='strings',spark='glock')),('roof',dict(bpm=118,lead=['strings','accord'],harm=['horn','clari'],comp=('stab','pizz',(0,3,6,8,11,14)),counter='flute')),
 ('harbor',dict(bpm=104,lead=['vibes','flute'],harm=['flute','vibes'],comp=('roll','harp','0-1-2-3-2-1-2-1-'),drums=["j...x...j...x...|................"],fill="j...x...j.j.x.xx|................",counter='strings',spark='celesta')),('cellar',dict(bpm=96,lead=['clari','horn'],harm=['strings','clari'],comp=('pad','strings'),counter='celesta')),('snow',dict(bpm=118,lead=['flute','celesta'],harm=['strings','horn'],comp=('roll','harp','0-2-1-3-0-2-1-3-'),counter='horn')),
 ('boss',dict(bpm=144,lead=['brass','strings'],harm=['horn','brass'],comp=('stab','strings',(0,3,6,10,12)),counter='organ')),('clear',dict(lead=['brass'],harm=['horn'],spark='glock')),('over',dict(lead=['strings'],harm=['horn'])),('end',dict(lead=['strings','brass'],harm=['horn','strings'],comp=('roll','harp',"0-1-2-3-2-1-2-3-"),counter='flute',spark='glock')),('map',dict(bpm=112,lead=['harp','flute'],harm=['clari','strings'],comp=('pad','strings'),counter='horn'))]
MEGA=dict(bpm=168,speed=6,form=2,chords="C A# F C",mel="C5 C5 E5 G5 C6:4 G5:4 A#5:3 A#5:1 F5 D5 A#5:4 F5:4 A5 A5 F5 A5 C6:4 F6:4 E6 D6 C6 G5 C6:4 -:4",lead=['brass','organ'],harm=['organ','brass'],comp=('stab','fuzz',(0,3,6,8,11,14)),bass=('tuba',"0,r,2 2,r,2 4,5,2 6,r,2 8,r,2 10,r,2 12,5,2 14,o,2"),drums=["k.s.k.s.k.s.k.ss|h.hhh.hhh.hhh.hh"],fill="k.s.k.s.ssssssss|C...............",voc=((0,3,6),(8,11,14)))
BONUS=dict(bpm=156,speed=6,form=3,chords="F C7 F C7",mel="F5 A5 C6 A5 F6:4 C6:4 E6 D6 C6 A#5 G5:4 E5:4 F5 A5 C6 F6 A6:4 F6:4 G6 E6 C6 A#5 F6:4 -:4",lead=['glock','steel','flute'],harm=['vibes','clari','glock'],comp=('stab','pizz',(2,6,10,14)),bass=('upright',"0,r,3 4,5,3 8,r,3 12,5,3"),drums=["k..hs..hk..hs..h|x.x.x.x.x.x.x.xx"],fill="k..hs..hk.s.ssss|x.x.x.x.........",voc=((4,12),(4,12)))
SLIDE=dict(bpm=172,speed=6,form=2,lead=['banjo','accord'],harm=['guitar','banjo'],comp=('stab','guitar',(2,6,10,14)),bass=('upright',"0,r,3 4,5,3 8,r,3 12,5,3"),drums=["k.w.s.w.k.w.s.ww|x.xxx.xxx.xxx.xx"],fill="k.w.s.w.k.s.ssss|x.x.x...........",counter='flute')
# one tune of its own for the night of every world: slow and quiet
LB=["k.......b.......|x...x...x...x...","k.....k.b.......|x...x...x...x.x."]
def night(bpm,ch,mel,lead,harm,comp,bass="0,r,6 8,5,6",drums=LB,**k): return dict(bpm=bpm,speed=6,form=2,chords=ch,mel=mel,lead=lead,harm=harm,comp=comp,bass=('upright',bass),drums=drums,fill="k.......b...b...|x...x...x.x.x.x.",**k)
NIGHT=dict(
 nhouse=night(92,"C Am F G Em Am Dm G7","E5:6 G5:2 E5:4 C5:4 A5:8 G5:4 E5:4 F5:6 A5:2 C6:4 A5:4 G5:12 -:4 B5:6 G5:2 E5:4 G5:4 C6:6 B5:2 A5:4 E5:4 F5:4 A5:4 D5:4 F5:4 B4:4 D5:4 G5:4 -:4",['celesta','flute'],['vibes','clari'],('pad','strings'),spark='glock'),
 ngarden=night(104,"Am D Am D F G Em Am","A5:3 C6:1 E6:6 D6:2 C6:4 A5:6 F#5:2 A5:8 E5:3 A5:1 C6:6 B5:2 A5:4 F#5:6 D5:2 F#5:8 A5:4 C6:4 F6:4 E6:4 D6:6 B5:2 G5:8 B5:4 G5:4 E5:4 G5:4 A5:12 -:4",['flute','clari'],['clari','flute'],('roll','guitar','0-1-2-3-2-1-2-1-'),drums=["w.......w...w...|x.x...x.x.x...x."]),
 nroof=night(100,"Em A Em A C B7 Em B7","B5:3 G5:1 E5:4 G5 A5 B5:4 C#6:6 B5 A5:4 E5:4 G5:3 E5:1 B4:4 E5 G5 B5:4 A5:8 C#6:4 A5:4 E6:4 D6 C6 G5:4 E5:4 D#5:4 F#5:4 A5:4 B5:4 G5:6 F#5 E5:8 F#5 A5 B5 D#6 B5:4 -:4",['clari','vibes'],['vibes','clari'],('stab','vibes',(4,12)),bass="0,r,3 4,3,3 8,5,3 12,a,3",drums=["k...b...k...b...|x..xx..xx..xx..x"]),
 nharbor=night(96,"D Bm G A D Bm Em A","F#5:6 A5:2 D6:8 B5:6 F#5:2 D5:8 G5:4 B5:4 D6:4 B5:4 C#6:6 B5 A5:8 A5:6 F#5 D6:8 D6:4 B5:4 F#5:4 B5:4 G5:4 E5:4 B5:4 G5:4 A5:12 -:4",['vibes','accord'],['flute','vibes'],('roll','guitar','0-1-2-1-3-1-2-1-'),drums=["k.......x.......|x.......x......."],counter='strings'),
 ncellar=night(88,"Dm A7 Dm A# Gm Dm A7 Dm","D5 F5 A5 D6 A5:4 F5:4 E5 G5 A5 C#6 A5:4 E5:4 F5:3 E5:1 D5:4 A5:4 F5:4 A#5:6 A5 F5:4 D5:4 G5 A#5 D6 G6 D6:4 A#5:4 A5:6 F5 D5:8 C#5:4 E5:4 G5:4 A5:4 D5:12 -:4",['pizz','celesta'],['clari','pizz'],('pad','strings'),drums=["k.......w.......|................","k.......w.....w.|................"]),
 nsnow=night(90,"G D Em C G D C D7","D6:6 B5 G5:4 B5:4 A5:8 F#5:4 D5:4 B5:6 G5 E5:4 G5:4 C6:8 G5:4 E5:4 B5:4 D6:4 G6:4 D6:4 F#6:6 E6 D6:4 A5:4 E6:4 C6:4 G5:4 C6:4 A5:6 F#5 D5:4 -:4",['celesta','flute'],['vibes','celesta'],('pad','strings'),drums=["j...j...j...j...|................"],spark='glock'))
FX='jump fish swipe hit hurt bump power life spring bell clank boom gold splash type pounce roar crack count wall flip throw warp item meow grow down'.split()
sys.path.insert(0,os.path.join(H0,'../../shaggycat-3ds/tools')); import meow as CAT
def real(a):
    """the cat's real voice, the one of the 3DS game"""
    n=int(len(a)*SR/CAT.SR); k=np.ones(3)/3; return np.interp(np.arange(n)*CAT.SR/SR,np.arange(len(a)),np.convolve(a,k,'same'))
def fx(d):
    G['OUT']=d; G['fx'](); sr=SR; q=lambda s:np.arange(int(s*sr))/sr; sw=lambda f:np.sin(2*np.pi*np.cumsum(f)/sr); fd=lambda t:np.clip((t[-1]-t)/.02,0,1)*np.minimum(t/.003,1); r=np.random.RandomState(2); E={}
    E['meow']=real(CAT.meow()); E['hurt']=real(CAT.hurt()); t=q(.07); E['count']=sw(900+0*t)*np.exp(-t*50)*fd(t); t=q(.14); E['wall']=np.convolve(r.normal(size=len(t)),np.ones(5)/5,'same')*np.exp(-t*22)*fd(t)
    t=q(.42); E['flip']=(sw(420+900*t)+.4*sw(840+1800*t))*(.6+.4*np.sin(2*np.pi*16*t))*np.exp(-t*4.5)*fd(t); t=q(.16); E['throw']=sw(900-3200*t)*np.exp(-t*14)*fd(t); t=q(.5); E['warp']=(sw(700*np.exp(-t*3.2)+90)+.5*sw(1400*np.exp(-t*3.2)+180))*(.55+.45*np.sign(np.sin(2*np.pi*13*t)))*np.exp(-t*2)*fd(t)
    t=q(.5); st=np.floor(t/.06); E['item']=sw(440*2**((st%4*4+st//4*5)/12))*np.exp(-(t%.06)*18)*np.exp(-t*2)*fd(t); t=q(.8); E['grow']=(sw(120+500*t+60*np.sign(np.sin(2*np.pi*11*t)))+.5*sw(240+1000*t))*fd(t); t=q(.5); E['down']=sw(620*np.exp(-t*3.5)+100+70*np.sign(np.sin(2*np.pi*12*t)))*np.exp(-t*2.5)*fd(t)
    for k,a in E.items(): a=np.clip(a/np.abs(a).max()*.9,-1,1); w=wave.open(d+k+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32700).astype('<i2').tobytes()); w.close()
PLAIN=('clear','over','end','title')
def rich(n,g,s):
    """more of an arrangement: phrases that swell and breathe, long notes that sing, drum fills into every new line, then a quiet middle part with a slow build, and the tune once more a step higher with the whole band"""
    CH=len(g[0]); DR=G['DR']; tim=lambda v,k=0:(40+k,DR['t'],v); f=s.get('form',1); L=len(g)//f; drums=(7,8,9); g=[list(r) for r in g]
    if n not in PLAIN and L%64==0 and L>=128:
        q=min(L,128 if L%128==0 else L); a=(f-1)*L; mid=[list(r) for r in g[a:a+q]]; soft={'brass':'flute','strings':'celesta','clari':'flute','accord':'clari','organ':'flute','banjo':'pluck','vibes':'harp','horn':'clari','celesta':'harp'}
        for y,r in enumerate(mid):
            for c in range(CH):
                x=r[c]
                if not x or x=='off': continue
                if c in drums: r[c]=None
                elif c==6 and y%16: r[c]='off' if y%16==12 else None
                elif c in(3,4,5) and y%8 in(2,6): r[c]=None
                else: r[c]=(x[0],soft.get(x[1],x[1]) if c<3 else x[1],int(x[2]*(.72 if c>2 else .84)))
            if y>=q-32 and y%2==0: r[8]=(60,DR['h'],8+(y-q+32)//3)
            if y>=q-16: r[7]=tim(14+(y-q+16)*3,0 if y<q-8 else 2)
        top=[list(r) for r in g[:L]]
        for y,r in enumerate(top):
            for c in range(CH):
                x=r[c]
                if x and x!='off' and c not in drums: r[c]=(x[0]+2,x[1],min(64,int(x[2]*1.1)))
            x=r[0]
            if x and x!='off' and x[0]<84 and (not r[13] or r[13]=='off'): r[13]=(x[0]+12,'glock',24)
            elif x=='off' and not r[13]: r[13]='off'
        g+=mid+top; f=3
    for y,r in enumerate(g):                                                 # dynamics
        k=(y%64)/64; m=.86+.16*np.sin(np.pi*min(1,k*1.15))+(.05 if y%16==0 else 0)
        for c in range(CH):
            x=r[c]
            if x and x!='off': r[c]=(x[0],x[1],max(1,min(64,int(x[2]*(m if c not in drums else 1.)+((y*7+c*5)%5-2)*(.8 if c not in(0,) else .3)))))
    if n not in PLAIN and any(r[7] and r[7]!='off' for r in g):
        for y in range(0,len(g),64):
            if y+64<len(g) and any(r[7] for r in g[y+32:y+48]):             # a small fill at the end of each line, a crash on the next
                for k,v in((58,30),(60,36),(61,30),(62,44),(63,50)): g[y+k][7]=(60,DR['s'],v)
                g[y+64][9]=(60,DR['C'],26) if CH>9 else g[y+64][9]
    s=dict(s); sing={}                                                       # vibrato on the held notes of the tune
    for c in(0,10):
        st=None
        for y,r in enumerate(g):
            x=r[c]
            if x=='off': st=None
            elif x: st=y
            elif st is not None and 4<=y-st<16: sing[y,c]=(4,0x52 if c==0 else 0x42)
    s['sing']=sing; return g,s
def write(d,L):
    """every tune in one file, so that they share their instruments: music.xm, tune n starts at order STARTS[n]"""
    import struct
    os.makedirs(d,exist_ok=True); [os.remove(d+f) for f in os.listdir(d) if f.endswith(('.xm','.wav'))]; fx(d); CHN,PAN,IN,INS=G['CHN'],G['PAN'],G['IN'],G['INS']
    for f in FX:                                                             # effects in 8 bits
        w=wave.open(d+f+'.wav'); r=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float); w.close(); w=wave.open(d+f+'.wav','wb'); w.setnchannels(1); w.setsampwidth(1); w.setframerate(r); w.writeframes((np.round(x/257)+128).clip(0,255).astype(np.uint8).tobytes()); w.close()
    SG=[rich(n,*G['build'](n)) for n in L]; used=sorted({c[1] for g,_ in SG for r in g for c in r if c and c!='off'},key=IN.index); body=b''; st=[]; k=0; H=''; quiet=sum(-(-len(g)//64) for g,_ in SG)
    for n,(g,s) in zip(L,SG):
        st.append(k); np_=-(-len(g)//64); end=quiet if n in('clear','over') else k
        for p in range(np_):
            d_=b''; R=g[p*64:p*64+64]
            for y,r in enumerate(R):
                E={c:v for (y_,c),v in s['sing'].items() if y_==p*64+y}; free=[c for c in range(CHN) if not r[c]] or [CHN-1]
                if p==0 and y==0: E[free[-1]]=(15,s['bpm'])
                if p==np_-1 and y==len(R)-1: E[free[0]]=(11,end)
                for c,x in enumerate(r):
                    e=E.get(c) or ((8,PAN[c]) if x and x!='off' else None)
                    if x=='off': d_+=b'\x81'+bytes([97]) if not e else b'\x99'+bytes([97,*e])
                    elif x: d_+=b'\x9f'+bytes([x[0]-11,used.index(x[1])+1,0x10+max(1,min(64,x[2])),*e])
                    elif e: d_+=b'\x98'+bytes(e)
                    else: d_+=b'\x80'
            body+=struct.pack('<IBHH',9,0,len(R),len(d_))+d_
        k+=np_
    d_=b'\x81a'*CHN+(b'\x80'*CHN)*62+b'\x98'+bytes([11,quiet])+b'\x80'*(CHN-1); body+=struct.pack('<IBHH',9,0,64,len(d_))+d_; k+=1; assert k<256,k
    b=b'Extended Module: '+b'shaggy cat'.ljust(20)+b'\x1a'+b'shaggy cat tools    '+struct.pack('<H',0x104)+struct.pack('<I8H',276,k,0,CHN,k,len(used),1,6,125)+bytes(range(k)).ljust(256,b'\0')+body
    for n in used:
        a,ls,ll,at,env,fade,vol=INS[n]; q=12*np.log2(SR/8363)-(at-60); rel=int(np.floor(q+.5)); fine=int(round((q-rel)*128)); pts=env or []; sus=max(0,len(pts)-2)
        b+=struct.pack('<I',263)+n.encode().ljust(22,b'\0')+struct.pack('<BHI',0,1,40)+bytes(96)+b''.join(struct.pack('<HH',*v) for v in pts).ljust(48,b'\0')+bytes(48)+struct.pack('<14BHH',len(pts),0,sus,0,0,0,0,0,3 if pts else 0,0,0,0,0,0,fade,0)+bytes(20)
        d8=np.diff(np.concatenate([[0],a]))&255; b+=struct.pack('<IIIBbBBbB',len(a),ls,ll,64,max(-128,min(127,fine)),1 if ll else 0,128,rel,0)+n.encode().ljust(22,b'\0')+bytes(d8.astype(np.uint8))
    open(d+'music.xm','wb').write(b); open(d+'../order.h','w').write('#define FX_LIST '+', '.join('SFX_'+f.upper() for f in FX)+'\n#define STARTS '+', '.join(map(str,st))+'\n'); print(d.split('/')[-4],sum(os.path.getsize(d+f) for f in os.listdir(d))//1024,'KB',k,'patterns',len(used),'instruments')
if __name__=='__main__':
    O='title house garden roof harbor cellar snow boss clear over end map'.split(); R=os.path.join(H0,'..')
    for n,o in NEW: make(n,o)
    G['SONGS']['mega']=MEGA; G['SONGS']['bonus']=BONUS; G['SONGS'].update(NIGHT); write(R+'/new/gen/audio/',O+['mega','bonus']+list(NIGHT))
    for n,o in OR: make(n,o)
    make('garden',SLIDE,'slide'); make('house',dict(bpm=100,lead=['harp','flute'],harm=['clari','strings'],comp=('pad','strings'),counter='horn',drums=ORCH,fill="t.......t...t.tt|j...j...j.j.j.jj"),'hub'); write(R+'/3d/gen/audio/',O+['mega','slide','hub'])
