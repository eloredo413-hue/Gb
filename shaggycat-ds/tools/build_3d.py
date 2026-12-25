"""Makes 3d/gen for Shaggy Cat 3D: python3 tools/build_3d.py (after build_new.py, whose models and pictures it shares)"""
import struct,re,sys,os,math,subprocess
from kit import *
from PIL import Image
from lib2d import *
import props,softui,courses
import build_new as BN,artpack
H3=os.path.join(H,'../../shaggycat-3ds/tools')
O=Out(os.path.join(H,'../3d/gen')); NG=os.path.join(H,'../new/gen')
TY=dict(fish=1,blue=2,gold=3,box=4,crate=5,spring=6,lift=7,bell=8,sign=9,portal=10,milk=11,tuna=12,big=13,king=14,crumb=15,spikes=16,mouse=24,crow=25,robo=26,spider=27,dog=28,crab=29,puffer=30,frog=31,bat=32,door=20,bed=21,trophy=22,gate=23)
MEAN={}
class R_: pass
def offwalls(w,r=.52):
    """no fish hangs half in a wall: what is nearer to one than half a block moves away from it"""
    L=[(np.array(t,float),np.array(n,float)) for t,n,*_ in w.S if abs(n[1])<.3]; out=[]
    for o in w.obj:
        if o[0] in('fish','blue',1,2):
            p=np.array(o[1:4],float); p0=p.copy()
            for _ in range(3):
                for t,n in L:
                    d=float((p-t[0])@n)
                    if not -.4<d<r or not t[:,1].min()-.1<p[1]<t[:,1].max()+.1: continue
                    ax=0 if abs(n[2])>abs(n[0]) else 2; q=p-n*d; A=t[:,[ax,1]]; B=np.roll(A,-1,0); e=B-A; s=e[:,0]*(q[1]-A[:,1])-e[:,1]*(q[ax]-A[:,0]); l=np.hypot(e[:,0],e[:,1])+1e-9
                    if (s/l>-.12).all() or (s/l<.12).all(): p+=np.array([n[0],0,n[2]])*(r-d)
            if np.abs(p-p0).max()>.02: o=(o[0],*[float(v) for v in p],*o[4:])
        out.append(o)
    w.obj=out
def one(i): w=courses.ALL[i](); offwalls(w); b=w.pack(TY); r=R_(); r.mats=list(w.mats); r.name=w.name; r.gold=[(g[0],) for g in w.gold]; r.count=w.count; r.pic=w.map(MEAN,216,112); return r,b
FLOORS=('floor','clothr')                                      # indoors the ground is boards and carpets seen from low down: one more step, and all of them sooner
def levels(c,m):
    """the surface, and two smaller ones for pieces further away: without them fine lines glitter as the view turns. Dark lines are a little paler than in the flat game"""
    from scipy.ndimage import gaussian_filter as G
    c=np.asarray(c,float); s=np.stack([G(c[...,i],7,mode='wrap') for i in range(3)],-1); d=c-s; k=.85 if m in('win','winv','wins','door','books','toy','metal') else .34 if m in FLOORS else .62; c=np.clip(s+np.where(d<0,d*k,d*.85),0,255); o=[c]
    for _ in range(3 if m in FLOORS else 2): h,w=c.shape[:2]; a,b=2 if h>8 else 1,2 if w>8 else 1; c=c.reshape(h//a,a,w//b,b,3).mean((1,3)); f=c.mean((0,1)); o.append(f+(c-f)*((.9,.62,.4) if m in FLOORS else (.95,.85))[_])
    return o
def glow(c,m):
    """marks what lights up at night: the panes, all of them, curtains as well, and nothing but them; they have colours of their own. And the screen of a television"""
    from lib2d import tex; import zlib,lz; c=np.asarray(c).clip(0,255).astype(np.uint8); h,w=c.shape[:2]; X,Y=np.meshgrid((np.arange(w)+.5)*64/w,(np.arange(h)+.5)*64/h); on=(X>18.2)&(X<45.8)&(Y>13.2)&(Y<51)&(np.abs(X-32)>1.3)&(np.abs(Y-31)>1.3) if m!='tv' else (X>6)&(X<48)&(Y>8)&(Y<54)
    P=[];I=np.zeros((h,w),int)
    for a,n in((~on,8),(on,8)): px=c[a].reshape(1,-1,3); q=np.unique(px[0],axis=0); q=q if len(q)<=n else np.unique(np.array(Image.fromarray(px).quantize(n,method=0,dither=0).getpalette()[:n*3]).reshape(-1,3),axis=0); I[a]=sum(map(len,P))+((px[0][:,None].astype(int)-q[None].astype(int))**2).sum(-1).argmin(-1); P.append(q)
    t=tex(I,np.vstack(P),0); t=zlib.decompressobj(-15).decompress(t[4:]); n=struct.unpack('<HHHHI',t[:12])[3]; q=np.frombuffer(t[12:12+n*2],'<u2').copy(); q[len(P[0]):sum(map(len,P))]|=0x8000; return lz.pack(t[:12]+q.tobytes()+t[12+n*2:])
def telly():
    """the front of a television: a wooden frame, a round screen with a cartoon of a fish, knobs and a loudspeaker"""
    S=4; X,Y=np.meshgrid((np.arange(64*S)+.5)/S,(np.arange(64*S)+.5)/S); r=lambda x0,y0,x1,y1,q:np.hypot(np.maximum(np.maximum(x0+q-X,X-x1+q),0),np.maximum(np.maximum(y0+q-Y,Y-y1+q),0))-q; C_=lambda h:np.array(rgb(h))*255; o=np.broadcast_to(C_('a86a3c'),(64*S,64*S,3)).copy(); o*=(1+.05*np.sin(Y*2.2+np.sin(X*.2)))[...,None]
    P=lambda m,c:o.__setitem__(m,C_(c)); P(r(1.5,3,62.5,61,4)<0,'8a5028'); P(r(3,5,50.5,57,7)<0,'2c2634'); s=r(6,8,48,54,8)<0; y=np.clip((Y-8)/46,0,1)[...,None]; o[s]=(C_('58c8f8')*(1-y)+C_('2468d8')*y)[s]
    for x,yy in((13,20),(40,14),(36,44)): P(s&(np.abs(np.hypot(X-x,Y-yy)-2.2)<.6),'d8f4ff')
    f=lambda x,yy,k,c,d:(P(s&(np.hypot((X-x)/(9*k),(Y-yy)/(5.5*k))<1),c),P(s&(X>x+7*k)&(X<x+14*k)&(np.abs(Y-yy)<(X-x-6*k)*.8),c),P(s&(np.hypot(X-x+4.5*k,Y-yy+1.2*k)<1.7*k),'ffffff'),P(s&(np.hypot(X-x+5*k,Y-yy+1.2*k)<.9*k),'181020'),P(s&(np.abs(X-x-1*k)<1.1*k)&(np.abs(Y-yy)<4.6*k),d)); f(25,31,1.,'ff9828','fff0d0')
    P(s&(Y>48-1.5*np.sin(X*.5)),'e8c878'); o[s&(np.abs(X+Y-26)<2.2)]=o[s&(np.abs(X+Y-26)<2.2)]*.6+100
    for yy,c in((14,'f0d8a0'),(25,'f0d8a0')): P(np.hypot(X-56.5,Y-yy)<4,'5c3018'); P(np.hypot(X-56.2,Y-yy+.3)<3.2,c); P((np.abs(X-56.2)<.5)&(Y>yy-3)&(Y<yy),'5c3018')
    P((X>52.8)&(X<60.4)&(Y>34)&(Y<55)&(Y%3.2<1.5),'4c2814'); return o.clip(0,255).reshape(64,S,64,S,3).mean((1,3))
def flames(n=8):
    """a tongue of fire in so many pictures: white and yellow at its heart, red at the rim, soft edges. 8 colours, 32 steps from clear to solid"""
    from scipy.ndimage import gaussian_filter as G; r=np.random.RandomState(5); H_,W_=32,32; N=G(r.rand(96,W_),(3.2,2.6),mode='wrap'); N=(N-N.min())/np.ptp(N); N2=G(r.rand(96,W_),(1.6,1.4),mode='wrap'); N2=(N2-N2.min())/np.ptp(N2); o=[]; X,Y=np.meshgrid((np.arange(W_)+.5)/W_*2-1,1-(np.arange(H_)+.5)/H_)
    for i in range(n):
        a=np.roll(N,-i*16,0)[:H_]; b=np.roll(N2,-i*16,0)[:H_]; x=X+(a-.5)*1.1*Y; w=.62*np.clip(Y+.10,0,1)**.35*np.clip(1-Y,0,1)**.75*1.35; v=1-np.abs(x)/np.maximum(w,1e-3); v=v*(1.15-.55*Y)-(1-b)*.55*Y*1.2; v=np.where(Y<.07,v*np.clip(Y/.07,0,1),v); o.append(v)
    V=np.concatenate(o); al=np.clip(np.round(31*np.clip(V*3.2,0,1)),0,31).astype(int); ix=np.clip(np.floor(np.clip(V,0,.93)*8.6),0,7).astype(int); P=[(214,48,16),(240,84,20),(250,120,28),(255,160,36),(255,196,56),(255,222,96),(255,240,150),(255,252,222)]
    return np.array([W_,H_*n,6,8,0,0],'<u2').tobytes()+(c15(np.array(P)).astype('<u2')|0x8000).tobytes()+(al<<3|ix).astype(np.uint8).tobytes()
def mist(c,h):
    c5=[min(31,int(v/8)) for v in c]; a=np.clip(np.round(31*(np.linspace(0,1,h)**1.25)),0,31).astype(np.uint8); import lz
    return lz.pack(struct.pack('<HHHHI',8,h,6,8,0)+struct.pack('<8H',*[c5[0]|c5[1]<<5|c5[2]<<10]*8)+np.repeat(a<<3,8).tobytes())
#        what stands in each world, number by number. Small things and plants are pictures that turn to the lens, the rest are models
WORLD=[('sofa','shelf','lamp','table','plant','tv','cattree','clock','aquarium'),('tree','bush','sunflower','fence','lantern3','shroom','tulips','birdhouse3','log3'),(None,None,'antenna','acunit',None,'plant'),(None,'boat','barrel',None,'umbrella','bollard','palm','lantern3'),('rack','lantern',None,None,'bottles','barrel'),('pine','snowman',None,'igloo','rock','lamppost')]      # None: built out of walls and roofs by courses.py
FOES='mouse crow robo spider dog crab puffer frog bat'.split()
def other(code,name,*src):
    """work that needs a Python of its own, because it changes the kit"""
    def f():
        out=f'{BN.CK}/{name}_.pkl'; subprocess.run([sys.executable,*code,out],check=True,stdout=subprocess.DEVNULL); return pickle.load(open(out,'rb'))
    return BN.cached(name,f,*src)
def models3(): return other([H+'/low.py'],'low','low.py','../art','kit.py','props.py','foes.py','shaggy.py','scenery3d.py',*[H3+'/'+f for f in('hd.py','scene3.py','cast3.py','moves.py')])
def mats3(): return other(['-c',f'import sys; sys.path[:0]=[{H3!r},{H!r}]; import pickle,mats3; pickle.dump(dict(mats3.make()),open(sys.argv[1],"wb"))'],'mats3',H3+'/mats3.py')
def small3(a): a=np.asarray(a,float); h,w=a.shape[:2]; return a.reshape(h//4,4,w//4,4,3).mean((1,3))
def pic4(a): return rgbtex(a[...,:3]*255,a[...,3]>.5,16)
#        the land far away, once by day and once by night: how high the horizon lies in the picture, and the haze in which its foot is lost
LAND={1:(176,'b8e8b0','2c4478'),2:(190,'c890b8','4b4895'),3:(168,'a4dcf4','28487c'),5:(188,'dcecfc','4c64a8')}
def land(t):
    y0,*hz=LAND[t]; o=[]
    for n in(0,1):
        q=artpack.pic(f'far{t}{n}'); up=y0-104; d=np.zeros_like(q); d[:256-up]=q[up:]; d[256-up:]=q[-1:] if q[-1,:,3].min()>.5 else d[256-up:]; c=np.array(rgb(hz[n])); y=np.arange(256)[:,None,None]; k=np.clip((y-(96 if t!=2 else 60))/(56. if t!=2 else 90.),0,1)**1.2; s=y>104; a=np.maximum(d[...,3:],s); d[...,:3]=np.where(d[...,3:]>.5,d[...,:3],c); f=np.clip((k-.3)/.35,0,1); d[...,:3]=d[...,:3]*(1-f)+d[...,:3].mean(1,keepdims=True)*f; d[...,:3]=d[...,:3]*(1-k)+c*k;      # deep in the haze nothing differs from left to right, or its tiles make rows of dashes
        d[...,3:]=a; o.append(d)
    return artpack.layer(o[0],o[1],(0,32),1024)
if __name__=='__main__':
    from multiprocessing import Pool
    LOW,FL=models3(); ALLM={}; seen=set()
    for k,ms,t,*_ in LOW:
        O.lz('T_'+k,t); [(ALLM.__setitem__(n if n not in seen else n+'_'+k,b),seen.add(n)) for n,b,_ in ms]
        if k=='items': n=struct.unpack('<HHHHI',t[:12])[3]; q=np.frombuffer(t[12:12+n*2],'<u2').copy(); q=(q&0x3e0)|(q>>10&31)|(q&31)<<10; O.lz('T_blue',t[:12]+q.astype('<u2').tobytes()+t[12+n*2:])
    NM=list(ALLM); [O.lz('ZM_'+n,ALLM[n]) for n in NM]; O.raw('static const u8 *const MZ[]={'+','.join('ZM_'+n for n in NM)+'};\nstatic u32 *MD[sizeof MZ/sizeof *MZ];\n'+'\n'.join(f'#define M_{n} MD[{i}]\n#define I_{n} {i}' for i,n in enumerate(NM)))
    FN=[f[0] for f in FL]; [O.lz('F_'+n,t) for n,t,_,_ in FL]
    O.raw('static const u8 *const FLATT[]={'+','.join('F_'+n for n in FN)+'};\nstatic const short FLATS[][3]={'+','.join('{%d,%d,%d}'%tuple(round(v*512) for v in d) for _,_,d,_ in FL)+'};\nstatic const u8 FLATWH[][2]={'+','.join('{%d,%d}'%a.shape[1::-1] for _,_,_,a in FL)+f'}};\n#define FLATN {len(FN)}\n#define FLATFOE {FN.index("mouse")-1}\n#define FLATLAMP {FN.index("lamppost")}      // and the one after it: the same lamp without snow')
    P9=[list(w)+[None]*(9-len(w)) for w in WORLD]; MI=lambda n,i:NM.index(n if n!='barrel' or i==3 else 'barrel_s4'); O.raw('static const short SCN[6][9]={'+','.join('{'+','.join('-1' if n is None or n in FN else str(MI(n,i)) for n in w)+'}' for i,w in enumerate(P9))+'};\nstatic const signed char SCF[6][9]={'+','.join('{'+','.join(str(FN.index(n)) if n in FN else '-1' for n in w)+'}' for w in P9)+'};')
    O.raw('static const u8 *const T_scene[6]={'+','.join(f'T_s{i}' for i in range(6))+'};\nstatic const u8 FOEI[10]={0,'+','.join(str(NM.index(n)) for n in FOES)+'};\nstatic const u8 *const T_foe[10]={0,'+','.join('T_f_'+n for n in FOES)+'};')
    # how low the lowest point of the cat comes in each move, in 16 parts (1/128 of a block): the game lifts him by that much. And how high the middle of every enemy is, and half his height
    import mdl; O.raw(mdl.lows(ALLM['cat'])); O.raw('static const short BODY[10][2]={{0},'+','.join('{%d,%d}'%mdl.body(ALLM[n]) for n in FOES)+'};')
    # fish, turning: painted by the same hand as in the flat game
    for n,c in(('fish',8),):
        P=[artpack.pic(f'{n}{i}') for i in range(c)]; h,w=P[0].shape[:2]; A=np.zeros((32 if n=='gold' else 16,32,4)); X=[]
        for q in P: a=A.copy(); y=(A.shape[0]-h)//2; x=(32-w)//2; a[y:y+h,x:x+w]=q; X.append(a)
        X=np.concatenate(X); [O.bin(f'T_{n}{i}',pic4(q)) for i,q in enumerate(np.split(X,c))]
        if n=='fish': [O.bin(f'T_blue{i}',pic4(np.concatenate([q[...,[2,1,0]]*[.75,1.1,1.1],q[...,3:]],-1).clip(0,1))) for i,q in enumerate(np.split(X,c))]
        O.raw(f'static const u8 *const T_{n}s[]={{'+','.join(f'T_{n}{i}' for i in range(c))+'};')
    for n,q,z in(('sun','orb10',64),('sunl','orb20',64),('moon','orb11',64)): a=artpack.pic(q); y,x=np.where(a[...,3]>.02); a=a[y.min():y.max()+1,x.min():x.max()+1]; O.bin('T_'+n,pic4(np.asarray(Image.fromarray(np.uint8(a*255)).resize((z,z),4),float)/255))
    st=np.zeros((8,8,4)); [st.__setitem__(p_,(1,1,.9,1)) for p_ in((3,3),(3,4),(4,3),(4,4),(2,3),(5,4),(3,2),(4,5))]; O.bin('T_starp',pic4(st))
    O.raw('static const u8 *const T_blues[]={'+','.join(f'T_blue{i}' for i in range(8))+'};')
    for n,t in(('T_fx','u8'),('FONTB','u8'),('ICOT','u8'),('ICOP','u16'),('BIGICO','u8'),('S_photo','u8')): O.bin(n,open(f'{NG}/{n}.bin','rb').read(),t)
    h=open(NG+'/data.h').read(); O.raw('\n'.join(re.findall(r'#define (?:FONTSTR|NICO) .*',h)))
    T={k:small3(v) for k,v in mats3().items()}
    import zlib,lz; g=zlib.decompressobj(-15).decompress(open(f'{NG}/T_glow.bin','rb').read()[4:]); O.lz('T_glow',g[:12]+(np.frombuffer(g[12:28],'<u2')|0x8000).astype('<u2').tobytes()+g[28:])      # marked as light: night does not darken it
    T['tv']=telly(); O.lz('T_flame',flames())
    T['mist']=np.zeros((64,8,3))+np.array(rgb(LAND[2][1]))*255      # clear above, thick below
    MEAN.update({m:np.asarray(v,float).reshape(-1,3).mean(0) for m,v in T.items()})
    with Pool(4) as p: A=p.map(one,range(len(courses.ALL)),1)
    used=sorted({m for w,_ in A for m in w.mats}|{'water','goo'}); [O.bin(f'{k}_{m}',glow(c,m) if m in('win','winv','wins','tv') else rgbtex(c,None,16)) for m in used if m!='mist' for k,c in zip('XYZV',levels(T[m],m))]; [O.bin(f'{k}_mist',mist(T['mist'][0,0],h)) for k,h in(('X',64),('Y',32),('Z',16))]; O.raw(f'#define MISTMAT {used.index("mist")}'); [O.raw(f'static const u8 *const {k}_[]={{'+','.join(f'{k}_{m}' for m in used)+'};') for k in 'XYZ']; O.raw('static const u8 *const V_[]={'+','.join(f'V_{m}' if m in FLOORS else '0' for m in used)+'};'); O.raw('static const u16 MSIZE[]={'+','.join(str(np.asarray(T[m]).shape[1]|np.asarray(T[m]).shape[0]<<8) for m in used)+'};')
    # the land and the sky behind: only outdoors, by day and by night
    for (t,_),(a,m,d,n,_) in zip(LAND.items(),BN.cached('land3',lambda:[land(t) for t in LAND],'../art','artpack.py','build_3d.py')): O.lz(f'B_land{t}',a); O.lz(f'M_land{t}',m); O.bin(f'P_land{t}',np.concatenate([c15(d),c15(n)]).astype('<u2').tobytes(),'u16')
    O.raw('static const Layer LAND[6]={'+','.join(f'{{B_land{t},M_land{t},P_land{t},1}}' if t in LAND else '{0}' for t in range(6))+'};\nstatic const u32 HAZE[2][6]={'+','.join('{'+','.join('0x'+LAND[t][1+n] if t in LAND else '0' for t in range(6))+'}' for n in(0,1))+'};')
    SK=BN.SKYS; [O.bin(f'SKY{t}{n}',c15(BN.skyrun(SK[(t,n)])).astype('<u2').tobytes(),'u16') for t in LAND for n in(0,1)]; O.raw('static const u16 *const SKYS[6][2]={'+','.join('{'+','.join(f'SKY{t}{n}' if t in LAND else '0' for n in(0,1))+'}' for t in range(6))+'};')
    big=0; HD='static const struct { const u8 *d; const u8 *map; int ox, oz, k; u8 nmat, ngold; const u8 *mat; const char *name, *gold[6]; } COURSE[9]={'
    COL=[('58c0a0','2c8c80','f09820'),('78d050','309c40','2878e0'),('f8a050','d06030','d83840'),('50b4f8','1c70d0','e89830'),('a868d0','6c3ca4','e87830'),('88c0fc','4484dc','7050d0'),('7870c0','443c8c','389c68'),('b05870','702848','e0a020'),('58c0a0','2c8c80','f09820')]
    for i,(w,b) in enumerate(A):
        O.lz(f'C_{i}',b); os.makedirs(O.d+'/raw',exist_ok=True); open(f'{O.d}/raw/C_{i}.bin','wb').write(b); big=max(big,len(b)); O.raw(f'static const u8 CM_{i}[]={{'+','.join(str(used.index(m)) for m in w.mats)+'};'); im,a,(ox,oz,k)=w.pic
        p=softui.paper(*COL[i][:2]); softui.card(p,6,4,250,28,COL[i][2],10); softui.card(p,14,32,242,156,'fff0c8',10); softui.card(p,6,160,250,186,COL[i][2],10); c=p.done()[0]; c[38:150,20:236]=c[38:150,20:236]*(1-a[...,None])+im*a[...,None]; O.lz(f'S_{i}',pic8(c)); O.raw(f'// {w.name}: {w.count}, {len(b)//1024} KB')
        HD+=f'{{C_{i},S_{i},{int((ox-20/k)*4096)},{int((oz-38/k)*4096)},{int(k*4096)},{len(w.mats)},{len(w.gold)},CM_{i},"{w.name}",{{'+','.join(f'"{g[0]}"' for g in w.gold)+'}},'
    O.raw(HD+'};'); O.raw(f'#define BIGGEST {big}'); O.raw('static const int NEED[8]={'+','.join(map(str,courses.NEED))+'};'); O.raw('static const char *const SIGNS[]={'+','.join('"'+s.replace('|','\\n')+'"' for s in courses.SIGNS)+'};')
    c,a_=softui.logo('',('SHAGGY','CAT 3D')); O.bin('T_logo',rgbtex(c,a_,256)); O.lz('S_title',pic8(softui.title())); O.lz('S_menu',pic8(softui.map_()))
    open(O.d+'/sin.c','w').write('#include <stdint.h>\nextern const int16_t SIN[1024]; const int16_t SIN[1024]={'+','.join(str(round(4096*math.sin(i*2*math.pi/1024))) for i in range(1024))+'};\n'); O.done(); print(sum(len(b) for _,b in A)//1024,'KB courses')
