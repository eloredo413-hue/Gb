"""Makes 3d/gen for Shaggy Cat 3D: python3 tools/build_3d.py (after build_new.py, whose models and pictures it shares)"""
import struct,re,sys,os,math
from kit import *
from PIL import Image
from lib2d import *
import props,soft,softui,mats,courses
import build_new as BN,scenery3d as S3
O=Out(os.path.join(H,'../3d/gen')); NG=os.path.join(H,'../new/gen')
TY=dict(fish=1,blue=2,gold=3,box=4,crate=5,spring=6,lift=7,bell=8,sign=9,portal=10,milk=11,tuna=12,big=13,king=14,crumb=15,spikes=16,mouse=24,crow=25,robo=26,spider=27,dog=28,crab=29,puffer=30,frog=31,bat=32,door=20,bed=21,trophy=22,gate=23)
MEAN={}; PACKED=('cat','king')                                 # big ones: unpacked when needed. A flash card's loader gives up on a program of more than about 2.5 MB
class R_: pass
def one(i): w=courses.ALL[i](); b=w.pack(TY); r=R_(); r.mats=list(w.mats); r.name=w.name; r.gold=[(g[0],) for g in w.gold]; r.count=w.count; r.pic=w.map(MEAN,216,112); return r,b
FLOORS=('floor','clothr')                                      # indoors the ground is boards and carpets seen from low down: one more step, and all of them sooner
def levels(c,m):
    """the surface, and two smaller ones for pieces further away: without them fine lines glitter as the view turns. Dark lines are a little paler than in the flat game"""
    from scipy.ndimage import gaussian_filter as G
    c=np.asarray(c,float); s=np.stack([G(c[...,i],7,mode='wrap') for i in range(3)],-1); d=c-s; k=.85 if m in('win','winv','wins','door','books','toy','metal') else .34 if m in FLOORS else .62; c=np.clip(s+np.where(d<0,d*k,d*.85),0,255); o=[c]
    for _ in range(3 if m in FLOORS else 2): h,w=c.shape[:2]; a,b=2 if h>8 else 1,2 if w>8 else 1; c=c.reshape(h//a,a,w//b,b,3).mean((1,3)); f=c.mean((0,1)); o.append(f+(c-f)*((.9,.62,.4) if m in FLOORS else (.95,.85))[_])
    return o
def mist(c,h):
    c5=[min(31,int(v/8)) for v in c]; a=np.clip(np.round(31*(np.linspace(0,1,h)**1.25)),0,31).astype(np.uint8); import lz
    return lz.pack(struct.pack('<HHHHI',8,h,6,8,0)+struct.pack('<8H',*[c5[0]|c5[1]<<5|c5[2]<<10]*8)+np.repeat(a<<3,8).tobytes())
if __name__=='__main__':
    from multiprocessing import Pool
    R=pickle.load(open(BN.CK+'/models.pkl','rb')); seen=set()
    for (k,L,_,_),(ms,t) in zip(BN.GR,R):
        if k.startswith('more') or k.startswith('scene') or k=='foes': continue
        if k=='cat':                                                      # seen from behind most of the time: the black coat a little lighter, so its shape shows
            n=struct.unpack('<HHHHI',t[:12])[3]; q=np.frombuffer(t[12:12+n*2],'<u2').astype(int); c=np.stack([q&31,q>>5&31,q>>10&31],-1).astype(float); l=c.mean(-1,keepdims=True); w_=np.clip((13-l)/9,0,1); c=c*(1+.22*w_)+w_*np.array([1.7,1.7,2.0]); m_=c.mean(-1,keepdims=True); c=c+(m_-c)*.45*w_; c=np.clip(np.round(c),0,31).astype(int); t=t[:12]+(c[:,0]|c[:,1]<<5|c[:,2]<<10).astype('<u2').tobytes()+t[12+n*2:]
        O.lz('T_'+k,t)
        if k=='items': n=struct.unpack('<HHHHI',t[:12])[3]; q=np.frombuffer(t[12:12+n*2],'<u2').copy(); q=(q&0x3e0)|(q>>10&31)|(q&31)<<10; O.lz('T_blue',t[:12]+q.astype('<u2').tobytes()+t[12+n*2:])
        for n,b in ms: nn='M_'+n+('' if n not in seen else '_'+k); O.lz(nn,b) if n in PACKED else O.bin(nn,b,'u32'); seen.add(n)
    SO,FL=BN.cached('scenery3d',S3.make,'scenery3d.py','kit.py','props.py','foes.py','sprites.py','raster.c'); FN=[f[0] for f in FL]
    for k,ms,t,_ in SO: O.lz('T_'+k,t); [O.bin('M_'+n+('' if n not in seen else '_'+k),b,'u32') or seen.add(n) for n,b in ms]
    for n,t,_,_ in FL: O.lz('F_'+n,t)
    O.raw('static const u8 *const FLATT[]={'+','.join('F_'+n for n in FN)+'};\nstatic const short FLATS[][3]={'+','.join('{%d,%d,%d}'%tuple(round(v*512) for v in d) for _,_,d,_ in FL)+'};\nstatic const u8 FLATWH[][2]={'+','.join('{%d,%d}'%(w,h) for _,w,h in S3.FLAT)+'};')
    P9=[list(w)+[None]*(9-len(w)) for w in S3.WORLD]; O.raw('static const u32 *const SCN[6][9]={'+','.join('{'+','.join('0' if n is None or n in FN else 'M_'+(n if n!='barrel' or i==3 else 'barrel_s4') for n in w)+'}' for i,w in enumerate(P9))+'};\nstatic const signed char SCF[6][9]={'+','.join('{'+','.join(str(FN.index(n)) if n in FN else '-1' for n in w)+'}' for w in P9)+'};')
    O.raw('static const u8 *const T_scene[6]={'+','.join(f'T_s{i}' for i in range(6))+'};\nstatic const u32 *const M_foe[10]={0,M_mouse,M_crow,M_robo,M_spider,M_dog,M_crab,M_puffer,M_frog,M_bat};\nstatic const u8 *const T_foe[10]={0,T_f_mouse,T_f_crow,T_f_robo,T_f_spider,T_f_dog,T_f_crab,T_f_puffer,T_f_frog,T_f_bat};')
    for n,t in(('T_fx','u8'),('FONTB','u8'),('ICOT','u8'),('ICOP','u16'),('BIGICO','u8'),('S_photo','u8')): O.bin(n,open(f'{NG}/{n}.bin','rb').read(),t)
    h=open(NG+'/data.h').read(); O.raw('\n'.join(re.findall(r'#define (?:FONTSTR|NICO) .*',h)))
    FAR,NEAR,GRD=pickle.load(open(BN.CK+'/paint.pkl','rb')); M=BN.cached('mats',mats.make,'mats.py','soft.py'); T=dict(M)
    for t in range(6):
        for n,c in zip('fill lip top brick plank'.split(),GRD[t]): T[n+str(t)]=c
    def small(c,a):
        c=np.asarray(c,float); im=Image.fromarray(np.uint8(np.clip(c,0,255))).resize((128,128),1); al=np.asarray(Image.fromarray(np.uint8(np.asarray(a,bool)*255)).resize((128,128),1))>127; q=np.zeros((256,256,3)); m=np.zeros((256,256),bool); im=np.asarray(im,float); q[:128,:128]=q[:128,128:]=im; m[:128,:128]=m[:128,128:]=al; q[128:]=im[-1].mean(0); m[128:]=True; return q,m
    T['mist']=np.zeros((64,8,3))+np.asarray(small(*FAR[2])[0],float)[200,0]      # clear above, thick below
    MEAN.update({m:np.asarray(v,float).reshape(-1,3).mean(0) for m,v in T.items()})
    with Pool(4) as p: A=p.map(one,range(len(courses.ALL)),1)
    used=sorted({m for w,_ in A for m in w.mats}|{'water'}); [O.bin(f'{k}_{m}',rgbtex(c,None,16)) for m in used if m!='mist' for k,c in zip('XYZV',levels(T[m],m))]; [O.bin(f'{k}_mist',mist(T['mist'][0,0],h)) for k,h in(('X',64),('Y',32),('Z',16))]; O.raw(f'#define MISTMAT {used.index("mist")}'); [O.raw(f'static const u8 *const {k}_[]={{'+','.join(f'{k}_{m}' for m in used)+'};') for k in 'XYZ']; O.raw('static const u8 *const V_[]={'+','.join(f'V_{m}' if m in FLOORS else '0' for m in used)+'};'); O.raw('static const u16 MSIZE[]={'+','.join(str(np.asarray(T[m]).shape[1]|np.asarray(T[m]).shape[0]<<8) for m in used)+'};')
    # pictures behind: only outdoors
    for t in(1,2,3,5): f_=small(*FAR[t]); O.raw(f'#define HAZE{t} 0x'+''.join('%02x'%int(v) for v in f_[0][200,0])); O.bg(t,f_,(NEAR[t][0],np.zeros((256,256),bool)),soft.run(soft.SKY[t],192))
    for n in('far','farm','near','nearm','farp','sky'): O.raw(f'static const {"u16" if n in("farp","sky") else "u8"} *const BG_{n}[6]={{0,B_{n}1,B_{n}2,B_{n}3,0,B_{n}5}};')
    big=0; HD='static const struct { const u8 *d; const u8 *map; int ox, oz, k; u8 nmat, ngold; const u8 *mat; const char *name, *gold[6]; } COURSE[9]={'
    COL=[('58c0a0','2c8c80','f09820'),('78d050','309c40','2878e0'),('f8a050','d06030','d83840'),('50b4f8','1c70d0','e89830'),('a868d0','6c3ca4','e87830'),('88c0fc','4484dc','7050d0'),('7870c0','443c8c','389c68'),('b05870','702848','e0a020'),('58c0a0','2c8c80','f09820')]
    for i,(w,b) in enumerate(A):
        O.lz(f'C_{i}',b); os.makedirs(O.d+'/raw',exist_ok=True); open(f'{O.d}/raw/C_{i}.bin','wb').write(b); big=max(big,len(b)); O.raw(f'static const u8 CM_{i}[]={{'+','.join(str(used.index(m)) for m in w.mats)+'};'); im,a,(ox,oz,k)=w.pic
        p=softui.paper(*COL[i][:2]); softui.card(p,6,4,250,28,COL[i][2],10); softui.card(p,14,32,242,156,'fff0c8',10); softui.card(p,6,160,250,186,COL[i][2],10); c=p.done()[0]; c[38:150,20:236]=c[38:150,20:236]*(1-a[...,None])+im*a[...,None]; O.lz(f'S_{i}',pic8(c)); O.raw(f'// {w.name}: {w.count}, {len(b)//1024} KB')
        HD+=f'{{C_{i},S_{i},{int((ox-20/k)*4096)},{int((oz-38/k)*4096)},{int(k*4096)},{len(w.mats)},{len(w.gold)},CM_{i},"{w.name}",{{'+','.join(f'"{g[0]}"' for g in w.gold)+'}},'
    O.raw(HD+'};'); O.raw(f'#define BIGGEST {big}'); O.raw('static const int NEED[8]={'+','.join(map(str,courses.NEED))+'};'); O.raw('static const char *const SIGNS[]={'+','.join('"'+s.replace('|','\\n')+'"' for s in courses.SIGNS)+'};')
    c,a_=softui.logo('',('SHAGGY','CAT 3D')); O.bin('T_logo',rgbtex(c,a_,256)); O.lz('S_title',pic8(softui.title())); O.lz('S_menu',pic8(softui.map_()))
    open(O.d+'/sin.c','w').write('#include <stdint.h>\nextern const int16_t SIN[1024]; const int16_t SIN[1024]={'+','.join(str(round(4096*math.sin(i*2*math.pi/1024))) for i in range(1024))+'};\n'); O.done(); print(sum(len(b) for _,b in A)//1024,'KB courses')
