"""Makes gen/: python3 tools/build.py"""
import os,sys,random
import numpy as np
from PIL import Image,ImageEnhance,ImageFilter,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); R=os.path.dirname(H)+'/gen/'; os.makedirs(R,exist_ok=True)
import art,levels,music,logo as LG,blocks as BK
BK_=(0,1,2,4,3,5,6)                           # house, garden, roof, harbor, cellar, snow, the king's hall: which drawings
hdr=['#pragma once\n']; banks={k:[f'#pragma bank {k}\n#include <gbdk/platform.h>\n'] for k in(1,2,3,6)}
def emit(b,n,v,t='uint8_t'):
    v=[int(x) for x in v]; hdr.append(f'extern const {t} {n}[{len(v)}];\n#define {n}_N {len(v)}\n'); banks[b].append(f'const {t} {n}[{len(v)}]={{'+','.join(map(str,v))+'};\n')
def enc(t):                                   # 8 x 8 of 0-3 to 16 bytes
    o=[]
    for r in t: o+= [int(''.join(str(int(x)&1) for x in r),2),int(''.join(str(int(x)>>1) for x in r),2)]
    return o
# ---------------------------------------------------------------- sprites
def spr(s):
    a=np.array([['.o+#'.index(c) for c in r] for r in s.strip('\n').split('\n')]); return a
def outline(a):
    b=a.copy();h,w=a.shape
    for y in range(h):
        for x in range(w):
            if a[y,x]==0 and any(0<=y+j<h and 0<=x+i<w and a[y+j,x+i]==1 for i,j in((1,0),(-1,0),(0,1),(0,-1))): b[y,x]=3
    return b
def enc816(a):
    o=[]
    for x in range(0,a.shape[1],8):
        for y in range(0,a.shape[0],8): o+=enc(a[y:y+8,x:x+8])
    return o
cat=[outline(spr(s)) for s in art.CAT.values()]; cat[-1:-1]=[np.rot90(cat[-2],-1)]                # hit, a quarter turn further, dazed
COMMON=['cheese','milk','life','puff1','puff2','fishy','bits','wave','bell0','bell1','bell2']; foes=[art.bell(int(n[4])) if n[:4]=='bell' else spr(art.FOES[n]) if n in('bits','wave') else outline(spr(art.FOES[n])) for n in COMMON]
emit(6,'CATS',sum((enc816(a) for a in cat),[])); emit(6,'FOES',sum((enc816(a) for a in foes),[]))
# the animals of a stage are loaded with it: numbers as in E_, and 10 is the ferry
mv=np.zeros((16,32),int); mv[0,1:31]=3; mv[1:7,0]=mv[1:7,31]=3; mv[1:7,1:31]=2; mv[1,1:31]=1; mv[2,1:31]=1; mv[7,1:31]=3
for x in(4,14,24): mv[3:5,x:x+3]=1; mv[5,x:x+3]=3
mv[8:11,13:19]=3; mv[8:10,14:18]=2
ANI=[outline(spr(art.FOES[n])) for n in art.FOES if n not in COMMON]; ZOO=[[]]+[[outline(spr(art.FOES[q])) for q in n.split()] for n in('mouse1 mouse2','crow1 crow2','robo1 robo2','spid1 spid2','dog1 dog2 dogfly dogturn dogko1 dogko2','crab1 crab2','jump1 jump2','frog1 frog2','bat1 bat2 bath')]+[[mv]]
zt=[sum((enc816(a) for a in z),[]) for z in ZOO]; emit(6,'ZOO',sum(zt,[])); at=np.r_[0,np.cumsum([len(z)//16 for z in zt])]; emit(6,'ZOOAT',at)
for i,n in enumerate([*list(art.CAT)[:-1],'spin','daze']): hdr.append(f'#define F_{n.upper()} {i}\n')
for i,n in enumerate(COMMON): hdr.append(f'#define T_{n.upper()} {len(cat)*4+i*4}\n')
def king(s):
    a=spr(s); assert a.shape==(32,32),a.shape; return a
k1=king(art.KING1); k2=np.vstack([np.zeros((2,32),int),k1[:22],k1[24:]])
def enck(a): return sum((enc(a[r*16+y:r*16+y+8,x:x+8]) for r in(0,1) for x in range(0,32,8) for y in(0,8)),[])
emit(6,'KING',enck(k1)+enck(k2))
hdr.append(f'#define T_FREE {len(cat)*4+len(COMMON)*4}\n')
# ---------------------------------------------------------------- font: heavy letters, black on white
def glyph(c):
    t=np.zeros((8,8),int)
    if c in art.G:
        b=bytes.fromhex(art.G[c])
        for x in range(5):
            for y in range(7):
                if b[x]>>y&1: t[y+1,x+1]=3; t[y+1,x+2]=3
        if c in art.WIDE:
            t[1:8,:7]=[[3*(q=='#') for q in r.ljust(7,'.')] for r in art.WIDE[c].split()]
    return t
def rows(s): return np.array([[int(c) for c in r] for r in s.split()])
heart=rows('00000000 03303300 33333330 33333330 03333300 00333000 00030000 00000000'); nohe=rows('00000000 01101100 10010010 10000010 01000100 00101000 00010000 00000000')
fish=rows('00000000 00333003 03222333 32123223 32222223 03222333 00333003 00000000'); clock=rows('00333300 03000030 30030003 30030003 30033303 30000003 03000030 00333300')
face=rows('03000030 03300330 03333330 33333333 31133113 33133133 03311330 00333300'); bar=np.full((8,8),3)
fnt=[np.zeros((8,8),int)]+[glyph(c) for c in art.FONT]+[heart,nohe,fish,clock,face,bar]
NF=len(fnt); emit(2,'FONTT',sum((enc(t) for t in fnt),[])); base=1+len(art.FONT)
for i,n in enumerate(('HEART','NOHEART','FISH','CLOCK','FACE','BLACK')): hdr.append(f'#define C_{n} {base+i}\n')
hdr.append('#define FONTSTR "'+art.FONT+'"\n#define NFONT %d\n'%NF)
# ---------------------------------------------------------------- scenery, 16 x 16 blocks
FUNC=['empty','top','inner','block','plank','crate','box','milk','used','fish','spikes','spring','crumb','bell','bk1','bk2','life','spring1','spring2']
# what each does: 1 solid, 2 thin, 4 hurts, 8 fish, 16 breakable, 32 box, 64 bell, 128 goal
KIND=dict(empty=0,top=1,inner=1,block=1,plank=2,crate=17,box=33,milk=33,used=1,fish=8,spikes=4,spring=1,crumb=2,bell=64,bk1=128,bk2=128,life=33,spring1=1,spring2=1)
CH={'.':'empty','#':'top','B':'block','=':'plank','C':'crate','?':'box','M':'milk','L':'life','f':'fish','^':'spikes','S':'spring','~':'crumb','K':'bell','G':'bk1','H':'bk2'}
EN=dict(m=1,c=2,r=3,s=4,d=5,b=6,p=7,j=8,w=9,h=20,v=21)
themes=[]
# ends of ground, planks and spikes get their own pieces: (block, open on the left, open on the right) -> number
VAR={};NV=len(FUNC)
for n in('top','inner','plank','spikes'):
    for l,r in((1,0),(0,1),(1,1)): VAR[FUNC.index(n),l,r]=NV; FUNC.append(n); NV+=1
FUNC+=['sea','deep']; KIND.update(sea=0,deep=0); SEA=NV; NV+=2
HALL=NV; FUNC+=['ledge']*4; KIND.update(ledge=2); NV+=4       # the ledges in the king's hall, with his curtains behind them
for thm in range(7):
    th=BK_[thm]; e,D=BK.back(th); a,b=BK.ground(th); bk=BK.basket(); q=BK.pawbox()
    B=[e,a,b,BK.block(th),BK.plank(th),BK.crate(),q,q,BK.used(),BK.FISH,BK.spikes(),BK.spring(),BK.CRUMB,BK.bell(),bk[:,:16],bk[:,16:],q,BK.spring(3),BK.spring(6)]
    B+=[None]*(NV-len(B))
    for (n,l,r),k in VAR.items():
        f=FUNC[n]; B[k]=BK.cap(a if f=='top' else b,l,r) if f in('top','inner') else BK.plank(th,l,r) if f=='plank' else BK.spikes(l,r)
    B[SEA],B[SEA+1]=BK.sea() if thm==3 else (e,e); B[HALL:HALL+4]=[e]*4
    if thm==6:
        for k,(x,l,r) in enumerate(((1,0,0),(2,0,1),(7,1,0),(8,0,0))): q=BK.plank(6,l,r); q=np.where(q>0,q,D['hall'][64:80,x*16:x*16+16]); q[1,1:15]=0; B[HALL+k]=q
    dec={}
    for n,im in D.items():
        ids=[]
        for x in range(0,im.shape[1],16):
            ids.append([])
            for y in range(0,im.shape[0],16):
                t=im[y:y+16,x:x+16]; t=e if t.max()==0 else t
                k=next((i for i,o in enumerate(B) if i in(0,*range(NV,len(B))) and (o==t).all()),None)
                if k is None: k=len(B); B.append(t)
                ids[-1].append(k)
        dec[n]=ids
    tl=[];mp=[]
    for m in B:
        for x in(0,8):
            for y in(0,8):
                k=enc(m[y:y+8,x:x+8])
                if k not in tl: tl.append(k)
                mp.append(tl.index(k)+NF)
    assert len(tl)+NF<=256 and len(B)<=96,(thm,len(tl),len(B)); print('theme',thm,len(B),'blocks',len(tl),'tiles')
    emit(2,f'TILES{thm}',sum(tl,[])); emit(2,f'META{thm}',mp); themes.append((B,dec,len(tl)+NF))
emit(2,'KINDS',[KIND[n] for n in FUNC])
# ---------------------------------------------------------------- levels
LV=[]
for i,(th,names) in enumerate(levels.STAGES):
    r=levels.build(names); w=len(r[0]); g=np.zeros((8,w),int); en=[]
    for x in range(1,w-1):                          # a spider hangs from stones, not from nowhere
        if r[1][x]=='s' and r[0][x]=='.': r[0]=r[0][:x-1]+''.join('B' if q=='.' else q for q in r[0][x-1:x+2])+r[0][x+2:]
    for y in range(8):
        for x in range(w):
            c=r[y][x]
            if c in EN: en.append((x,y,EN[c])); c='.'
            g[y,x]=FUNC.index(CH[c])
            if c=='#' and y and r[y-1][x]=='#': g[y,x]=2
            if th==3 and y>5 and c=='.': g[y,x]=SEA+y-6
    # decorations behind
    rr=random.Random(i+3); dec=themes[th][1]
    def fits(x,y,ids): return x+len(ids)<w and all(0<=y+j<8 and g[y+j,x+k]==0 for k in range(len(ids)) for j in range(min(6-y if y<6 else 9,len(ids[0]))))
    def put(x,y,ids):
        for k in range(len(ids)):
            for j in range(len(ids[0])):
                if y+j<6 or g[y+j,x+k]==0: g[y+j,x+k]=ids[k][j]
    def drain(x):                                   # over a pit a pipe goes on down
        for k in range(2):
            if g[6+k,x]==0: g[6+k,x]=dec['pipe'][0][0]
    def floor(x): 
        return all(g[6,x+k]==1 for k in range(2)) if x+2<w else False
    if names!='boss':
        x=1; moon=False
        while x<w-3:
            n=rr.choice(list(dec)); ids=dec[n]
            y={'window':2,'lamp':4,'frame':rr.choice((2,3)),'cloud':rr.choice((0,1)),'fence':5,'flower':5,'moon':0,'star':rr.choice((0,1,2)),'town':4,'pipe':0,'crack':rr.choice((1,3)),'boat':4,'light':2,'pine':3,'snowman':4,'flake':rr.choice((0,1,2)),'vent':rr.choice((2,3))}[n]
            if n=='moon' and moon: x+=1; continue
            moon|=n=='moon'
            if (n not in('lamp','fence','flower','boat','light','pine','snowman') or floor(x)) and fits(x,y,ids) : put(x,y,ids); n=='pipe' and drain(x); x+=len(ids)
            x+=rr.choice((1,2,3))
    else:
        for x in range(1,9):
            for y in range(6): g[y,x]=HALL+(0,0,1,0,0,0,0,2,3)[x] if y==4 and x in(1,2,7,8) else dec['hall'][x][y]
    # close the open ends
    solid=lambda v:KIND[FUNC[v]]&1 if v<NV else 0
    o=g.copy()
    for y in range(8):
        for x in range(w):
            v=o[y,x]
            if (v,1,0) in VAR:
                j=[0<=x+i<w and not(o[y,x+i]==v or solid(o[y,x+i])) for i in(-1,1)]
                if any(j): g[y,x]=VAR[v,int(j[0]),int(j[1])]
    f=g.reshape(-1); o=[];k=0
    while k<len(f):
        n=1
        while k+n<len(f) and f[k+n]==f[k] and (k+n)%w: n+=1
        o+=[n,f[k]]; k+=n
    en.sort(); assert w<=250; ty={min(e[2],20) for e in en}; n=len(cat)*4+len(COMMON)*4
    for k in [len(zt[10 if t==20 else t])//16 for t in dict.fromkeys(min(e[2],20) for e in en)]+[32]*(names=='boss'):      # as in load()
        if n<=128<n+k: n=max(128,themes[th][2]+3&252)
        n+=k
    assert n<=256,(i,n,themes[th][2]); print('stage',i,'sprite tiles',n,'scenery',themes[th][2])
    emit(3,f'LV{i}',[w]+o); emit(3,f'EN{i}',sum((list(e) for e in en),[])+[255]); LV.append((th,g,r,en))
hdr.append(f'#define NSTAGE {len(LV)}\n')
# ---------------------------------------------------------------- music
for i,(t,once,ch) in enumerate(music.songs()):
    for k,c in enumerate(ch): emit(3,f'SONG{i}_{k}',[t,int(once)]*(k==0)+sum(([n,l*1] for n,l in c),[])+[255])
F=[int(round(2048-131072/(65.406*2**(i/12)))) for i in range(0,60)]
emit(3,'NOTE',[0]+F,'uint16_t')
# ---------------------------------------------------------------- full-screen pictures from the photo
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
def big(c,s=3):
    t=glyph(c)>0; return np.kron(t,np.ones((s,s),int))
def photo(box,w,h,g=1.0,lo=8,hi=215):
    im=Image.open(H+'/cat.jpg').convert('L'); im=im.crop(box).resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,90,2))
    a=np.clip((np.asarray(im,float)-lo)/(hi-lo),0,1)**g*3
    v=np.floor(a+BAY[np.arange(h)[:,None]%4,np.arange(w)%4]*.75+.12).clip(0,3).astype(int); return 3-v
def text(img,s,x,y,sc,col,edge=None):
    for c in s:
        if c!=' ':
            t=big(c,sc); m=np.zeros_like(img,bool); h,w=t.shape; yy=min(h,img.shape[0]-y); xx=min(w,img.shape[1]-x); m[y:y+yy,x:x+xx]=t[:yy,:xx]>0
            if edge is not None:
                e=m.copy()
                for i in(-1,0,1):
                    for j in(-1,0,1): e|=np.roll(np.roll(m,i,0),j,1)
                e|=np.roll(np.roll(m,2,0),2,1)|np.roll(np.roll(m,1,0),2,1)|np.roll(np.roll(m,2,0),1,1)
                img[e]=edge
            img[m]=col
        x+=7*sc+(sc>1)
def pic(name,img,b):
    assert img.shape==(144,160); o=[]
    for y in range(18):
        for x in range(20): o+=enc(img[y*8:y*8+8,x*8:x*8+8])
    emit(b,name,o); Image.fromarray(np.array([255,170,85,0],np.uint8)[img]).save(R+name.lower()+'.png')
t=np.full((144,160),3); W,Hh=1373,1194
t[0:128]=photo((60,0,60+1313,1050),160,128,.85)
def logo(img):                               # the name stands to the right of the cat
    LG.stamp(img,'SHAGGY',63,4,25,5,rim=0,wide=1.0,gap=1.1); LG.stamp(img,'CAT',92,38,27,6,rim=0,wide=1.15,gap=1.1)
logo(t); t[126:128]=0; text(t,'PRESS START',42,131,1,0)
pic('TITLE',t,1)
e_=np.full((144,160),3); e_[0:112]=photo((120,60,120+800,60+560),160,112,.8); e_[111:113]=0; text(e_,'THE FISH IS SAVED!',18,117,1,0); text(e_,'GOOD KITTY!',42,130,1,0)
pic('ENDPIC',e_,1)
hdr.append(f'#define NSONG {len(music.ORDER)}\n'); open(R+'assets.h','w').write('#include <stdint.h>\n'+''.join(hdr))
for k,v in banks.items(): open(R+f'b{k}.c','w').write(''.join(v))
print({k:sum(x.count(',')+1 for x in v[1:]) for k,v in banks.items()})
# ---------------------------------------------------------------- pictures to look at
C=np.array([255,170,85,0],np.uint8)
if __name__=='__main__':
    s=np.zeros((7*17,14*17),int)
    for i,a in enumerate(cat+foes+ANI): s[i//14*17:i//14*17+16,i%14*17:i%14*17+16]=a
    s[68:100,0:32]=k1; s[68:100,40:72]=k2; sp=np.array([230,255,120,0],np.uint8)[s]; Image.fromarray(sp).resize((14*17*5,119*5),0).save(R+'sprites.png')
    for i,(th,g,r,en) in enumerate(LV):
        B=themes[th][0]; im=np.vstack([np.hstack([B[g[y,x]] for x in range(g.shape[1])]) for y in range(8)]); Image.fromarray(C[im]).save(R+f'level{i}.png')
    import pickle; pickle.dump([(g,en) for _,g,_,en in LV],open(R+'levels.pkl','wb'))
