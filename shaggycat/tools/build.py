"""Makes gen/: python3 tools/build.py"""
import os,sys,random
import numpy as np
from PIL import Image,ImageEnhance,ImageFilter,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); R=os.path.dirname(H)+'/gen/'; os.makedirs(R,exist_ok=True)
import art,levels,music,logo as LG
hdr=['#pragma once\n']; banks={k:[f'#pragma bank {k}\n#include <gbdk/platform.h>\n'] for k in(1,2,3)}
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
cat=[outline(spr(s)) for s in art.CAT.values()]; foes=[outline(spr(s)) for s in art.FOES.values()]
emit(2,'CATS',sum((enc816(a) for a in cat),[])); emit(2,'FOES',sum((enc816(a) for a in foes),[]))
for i,n in enumerate(art.CAT): hdr.append(f'#define F_{n.upper()} {i}\n')
for i,n in enumerate(art.FOES): hdr.append(f'#define T_{n.upper()} {len(cat)*4+i*4}\n')
def king(s):
    a=spr(s); assert a.shape==(32,32),a.shape; return a
k1=king(art.KING1); k2=np.vstack([np.zeros((2,32),int),k1[:22],k1[24:]])
def enck(a): return sum((enc(a[r*16+y:r*16+y+8,x:x+8]) for r in(0,1) for x in range(0,32,8) for y in(0,8)),[])
emit(2,'KING',enck(k1)+enck(k2))
hdr.append(f'#define FOE0 {len(cat)*4}\n')
# ---------------------------------------------------------------- font: heavy letters, black on white
def glyph(c):
    t=np.zeros((8,8),int)
    if c in art.G:
        b=bytes.fromhex(art.G[c])
        for x in range(5):
            for y in range(7):
                if b[x]>>y&1: t[y,x+1]=3; t[y,x+2]=3
        if c in art.WIDE:
            t[:7,:7]=[[3*(q=='#') for q in r.ljust(7,'.')] for r in art.WIDE[c].split()]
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
Z=lambda v=0:np.full((16,16),v)
def mk(s): return np.array([[' .+#'.index(c) for c in r] for r in s.strip('\n').split('\n')])
box=Z(1); box[0]=box[15]=3; box[:,0]=box[:,15]=3; box[1:15,1]=0; box[1,1:15]=0; box[14,2:15]=2; box[2:15,14]=2
for y,x in((2,2),(2,13),(13,2),(13,13)): box[y,x]=3
yarn=box.copy()
for r in ("5678","49","3 A","3","4","567","","8"): pass
paw=mk("""
                
                
                
    ##  ##      
    ##  ##      
  ## #  # ##    
  ##      ##    
     ####       
    ######      
   ########     
   ########     
    ##  ##      
                
                
                
                """.replace('\n                """','')) if 0 else None
def pawon(t):
    t=t.copy()
    for (y,x,h,w) in((3,5,3,2),(3,9,3,2),(5,2,3,2),(5,12,3,2),(7,5,5,6),(8,4,4,8)): t[y:y+h,x:x+w]=3
    return t
q=pawon(box); used=Z(2); used[0]=used[15]=3; used[:,0]=used[:,15]=3; used[4:12,4:12]=1
crate=Z(1); 
for i in range(16): crate[i,i]=2; crate[i,15-i]=2; crate[i,max(0,i-1)]=2; crate[i,min(15,16-i)]=2
crate[:3]=1; crate[13:]=1; crate[:,:3]=1; crate[:,13:]=1; crate[0]=crate[15]=3; crate[:,0]=crate[:,15]=3; crate[3,3:13]=3; crate[12,3:13]=3; crate[3:13,3]=3; crate[3:13,12]=3
fishb=mk("""
                
                
                
                
     ####       
    #++++#   #  
   #+++++.# ##  
  # .+++++.#+#  
  # #++++++#+#  
  #+++++++.#+#  
   #++++++# ##  
    #++++#   #  
     ####       
                
                
                """.rstrip(' ').rstrip('\n')) if 0 else None
def fishblock():
    t=Z()
    for y in range(16):
        for x in range(16):
            d=((x-6)/5.2)**2+((y-8)/3.7)**2
            if d<=1: t[y,x]=2
            elif d<=1.55: t[y,x]=3
    for i,(a,b) in enumerate(((7,9),(6,10),(5,11),(4,12))): t[a:b+1,11+i]=2; t[a,11+i]=3; t[b,11+i]=3
    t[4:13,14]=3; t[7,3]=0; t[7,4]=3; t[6:11,7]=1; t[9:11,3:7]=1; return t
fsh=fishblock()
def spikes(kind):
    t=Z()
    for k in range(4):
        for y in range(16):
            w=y//5
            for x in range(-w,w+1):
                X=k*4+2+x
                if 0<=X<16 and y>2: t[y,X]=3 if abs(x)==w else 1
    t[15]=3; return t
spring=Z(); spring[8:12,1:15]=3; spring[9:11,2:14]=1; spring[9,3:13:2]=2; spring[12:15,4:6]=3; spring[12:15,10:12]=3; spring[13,5:11]=3; spring[15,2:14]=3
bell=Z()
for y in range(3,12):
    w=[2,3,4,4,4,5,5,6,7][y-3]; bell[y,8-w:8+w]=2; bell[y,8-w]=3; bell[y,7+w]=3; bell[y,8-w+1]=0
bell[2,6:10]=3; bell[1,7:9]=3; bell[11,1:15]=3; bell[12:14,7:9]=3
def basket():
    t=np.zeros((16,32),int); t[7:15,2:30]=2
    for y in range(8,15):
        for x in range(2,30):
            t[y,x]=1 if (x//2+y//2)%2 else 2
    t[7]=0; t[6:8,1:31]=3; t[15,3:29]=3; t[7:15,1:3]=3; t[7:15,29:31]=3
    t[3:6,5:27]=1; t[2,7:25]=3; t[3:6,4]=3; t[3:6,27]=3; t[4,6:26:3]=0; return t
bk=basket()
rnd=random.Random(5)
def ground(th):
    a,b=Z(1),Z(1)
    if th==0:                                # floorboards, like the photo
        a=Z(1); a[0]=3; a[1]=0; a[8]=3; a[15]=3; a[1:8,5]=3; a[9:15,12]=3
        for y,x,n in((3,7,6),(5,0,4),(11,2,7),(13,6,5),(4,12,3),(6,8,5)): a[y,x:x+n]=2
        b=Z(2); b[7]=3; b[15]=3; b[0:7,9]=3; b[8:15,3]=3
        for y,x,n in((2,1,6),(4,10,5),(10,5,6),(12,9,5)): b[y,x:x+n]=1
    elif th==1:
        a=Z(2); a[0:5]=1; a[0]=3
        for x in range(16): a[1:3+[2,4,3,1,3,5,2,3,1,4,3,2,5,3,2,3][x],x]=1; a[3+[2,4,3,1,3,5,2,3,1,4,3,2,5,3,2,3][x],x]=3
        a[1,::3]=0; b=Z(2)
        for y,x in((3,4),(9,11),(12,2),(6,13)): b[y,x:x+2]=1; b[y+1,x:x+2]=3
        a[11,5:7]=1; a[12,5:7]=3; a[13,12:14]=1
    elif th==2:
        a=Z(1); a[0]=3; a[1]=0
        for r in range(4):
            y=2+r*4
            for x in range(16):
                k=(x+(r%2)*4)%8
                if y+3<16: a[y+3,x]=3 if 1<=k<=6 else a[y+3,x]
                if k in(0,7) : a[y:y+3,x]=3 if k==0 else 2
        b=Z(1); 
        for y in range(0,16,4): b[y+3]=2; b[y:y+3,(y//4%2)*8+3 if y//4%2==0 else 11]=2
        b[0]=3
    else:
        a=Z(2)
        for y in(0,8): a[y]=3; a[y+1]=1; a[y+7]=3
        a[1:8,7]=3; a[1:8,8]=1; a[9:15,15]=3; a[9:15,0]=1; a[0]=3
        b=a.copy(); b[a==1]=2
    return a,b
def block(th):
    t=Z(1); t[0]=t[15]=3; t[:,0]=t[:,15]=3; t[1,1:15]=0
    if th==0:                                # books
        t=Z(1); t[0]=t[15]=3
        for x,s,h in((0,2,2),(3,1,4),(6,3,1),(8,1,3),(11,2,2),(14,1,4)): t[1:15,x:x+3]=s; t[1:15,x]=3; t[h+2,x+1:x+3]=0
        t[0]=3; t[1,::2]=3; t[15]=3
    elif th==1: 
        for y,x in((4,4),(7,10),(11,5),(3,11),(12,12)): t[y,x:x+2]=2; t[y+1,x+1]=2
        t[14,1:15]=2; t[1:15,14]=2
    elif th==2:
        t=Z(2)
        for y in(0,5,10,15): t[y]=3
        for y,x in((1,4),(1,12),(6,8),(6,0),(11,4),(11,12)): t[y:y+4,x]=3; t[y,x+1:x+4]=1
    else:
        t[2:14,2:14]=2; t[2,2:14]=1; t[13,3:14]=3; t[3:14,13]=3
        for y,x in((3,3),(3,11),(11,3),(11,11)): t[y,x]=0
    return t
def plank(th):
    t=Z(); t[0]=3; t[1:5]=1; t[1]=0; t[5]=3; t[4,::3]=2
    if th==1: t[1:5]=2; t[1,::2]=1; t[6,1::5]=2; t[7,1::10]=2
    if th==2: t[1:5,::4]=3
    if th==3: t[1:5]=2; t[2]=0; t[1:5,7]=3
    t[6,2:4]=3; t[7,2]=3; t[6,12:14]=3; t[7,13]=3; return t
crumb=Z(); crumb[0]=3; crumb[1:5]=1; crumb[5,::2]=3; crumb[1:5,5]=3; crumb[2:5,6]=0; crumb[1:4,11]=3; crumb[3,1:4]=2; crumb[4,8:10]=2; crumb[6,3]=2; crumb[7,12]=2
def back(th):
    """empty block, then decorations (name -> list of 16x16 rows)"""
    e=Z(); D={}
    if th==0:
        e[4,4]=1; e[12,12]=1
        w=np.zeros((32,32),int); w[0:30,2:30]=1; w[1:29,3:29]=0; w[1:29,15:17]=1; w[14:16,3:29]=1; w[30:32,0:32]=1; w[3:8,5:7]=1; w[4:12,22]=1; D['window']=w
        l=np.zeros((32,16),int); l[2:10,3:13]=1; l[10:28,7:9]=1; l[28:32,4:12]=1; l[2,3:5]=0; l[2,11:13]=0; D['lamp']=l
        f=np.zeros((16,16),int); f[1:15,1:15]=1; f[3:13,3:13]=0; f[5:11,5:7]=1; f[8:11,5:11]=1; f[5:8,9:11]=1; D['frame']=f
    elif th==1:
        c=np.zeros((16,32),int)
        for y in range(16):
            for x in range(32):
                i=min(((x-8)/7)**2+((y-9)/5)**2,((x-16)/8)**2+((y-7)/6)**2,((x-24)/6)**2+((y-10)/4)**2)
                if .8<=i<=1.05: c[y,x]=1
        D['cloud']=c
        f=np.zeros((16,16),int)
        for x in(1,9): f[2:16,x:x+5]=1; f[1,x+1:x+4]=1; f[3:16,x+2]=0
        f[6:8]=1; f[12:14]=1; D['fence']=np.hstack([f,f])
        b=np.zeros((16,16),int); b[9:16,7]=1; b[12,5:7]=1; b[11,8:10]=1; b[3:9,5:10]=1; b[5:7,6:9]=0; b[4,3:5]=1; b[7,10:12]=1; D['flower']=b
    elif th==2:
        m=np.zeros((32,32),int)
        for y in range(32):
            for x in range(32):
                if (x-16)**2+(y-16)**2<190: m[y,x]=1
                if (x-21)**2+(y-13)**2<120: m[y,x]=0
        D['moon']=m
        s=np.zeros((16,16),int); s[5,8]=1; s[7,8]=1; s[6,7]=1; s[6,9]=1; s[13,2]=1; D['star']=s
        t=np.zeros((32,32),int); t[6:,0:14]=1; t[14:,14:32]=1
        for y,x in((9,3),(9,8),(15,3),(21,8),(17,18),(17,24),(24,18),(27,3)): t[y:y+3,x:x+2]=0
        D['town']=t
    else:
        e[7,0:16]=0; e[3,2:7]=1; e[11,9:14]=1
        p_=np.zeros((32,16),int); p_[:,4:12]=1; p_[:,6]=0; p_[12:16,2:14]=1; p_[13,3:13]=0; D['pipe']=p_
        c=np.zeros((16,16),int); 
        for k in range(12): c[k,0]=1; c[0,k]=1; c[min(15,12-k),k]=1
        c[5,0:8]=1; c[0:8,5]=1; D['web']=c
        v=np.zeros((16,16),int); v[3:13,1:15]=1
        for y in(5,8,11): v[y,3:13]=0
        D['vent']=v
    return e,D
FUNC=['empty','top','inner','block','plank','crate','box','milk','used','fish','spikes','spring','crumb','bell','bk1','bk2','life']
# what each does: 1 solid, 2 thin, 4 hurts, 8 fish, 16 breakable, 32 box, 64 bell, 128 goal
KIND=dict(empty=0,top=1,inner=1,block=1,plank=2,crate=17,box=33,milk=33,used=1,fish=8,spikes=4,spring=1,crumb=2,bell=64,bk1=128,bk2=128,life=33)
CH={'.':'empty','#':'top','B':'block','=':'plank','C':'crate','?':'box','M':'milk','L':'life','f':'fish','^':'spikes','S':'spring','~':'crumb','K':'bell','G':'bk1','H':'bk2'}
EN={'m':1,'c':2,'r':3,'s':4,'d':5}
themes=[]
for th in range(4):
    e,D=back(th); a,b=ground(th)
    B=[e,a,b,block(th),plank(th),crate,q,q,used,fsh,spikes(th),spring,crumb,bell,bk[:,:16],bk[:,16:],q]
    dec={}
    for n,im in D.items():
        ids=[]
        for x in range(0,im.shape[1],16):
            ids.append([]) 
            for y in range(0,im.shape[0],16):
                t=im[y:y+16,x:x+16]; ids[-1].append(len(B)); B.append(np.maximum(t,e) if t.max()==0 else t)
        dec[n]=ids
    for i in(4,9,10,11,12,13,14,15): B[i]=np.where((B[i]==0)&(B[0]>0)&(i!=11),0,B[i])
    tl=[];mp=[]
    for m in B:
        for x in(0,8):
            for y in(0,8):
                k=enc(m[y:y+8,x:x+8])
                if k not in tl: tl.append(k)
                mp.append(tl.index(k)+NF)
    assert len(tl)+NF<=256 and len(B)<=40,(th,len(tl),len(B)); print('theme',th,len(B),'blocks',len(tl),'tiles')
    emit(2,f'TILES{th}',sum(tl,[])); emit(2,f'META{th}',mp); themes.append((B,dec))
emit(2,'KINDS',[KIND[n] for n in FUNC])
# ---------------------------------------------------------------- levels
LV=[]
for i,(th,names) in enumerate(levels.STAGES):
    r=levels.build(names); w=len(r[0]); g=np.zeros((8,w),int); en=[]
    for y in range(8):
        for x in range(w):
            c=r[y][x]
            if c in EN: en.append((x,y,EN[c])); c='.'
            g[y,x]=FUNC.index(CH[c])
            if c=='#' and y and r[y-1][x]=='#': g[y,x]=2
    # decorations behind
    rr=random.Random(i+3); dec=themes[th][1]
    def fits(x,y,ids): return x+len(ids)<w and all(0<=y+j<8 and g[y+j,x+k]==0 for k in range(len(ids)) for j in range(len(ids[0])))
    def put(x,y,ids):
        for k in range(len(ids)):
            for j in range(len(ids[0])): g[y+j,x+k]=ids[k][j]
    def floor(x): 
        return all(g[6,x+k]==1 for k in range(2)) if x+2<w else False
    if names!='boss':
        x=1; moon=False
        while x<w-3:
            n=rr.choice(list(dec)); ids=dec[n]
            y={'window':2,'lamp':4,'frame':rr.choice((2,3)),'cloud':rr.choice((0,1)),'fence':5,'flower':5,'moon':0,'star':rr.choice((0,1,2)),'town':4,'pipe':rr.choice((0,2)),'web':rr.choice((0,1)),'vent':rr.choice((2,3))}[n]
            if n=='moon' and moon: x+=1; continue
            moon|=n=='moon'
            if (n not in('lamp','fence','flower') or floor(x)) and fits(x,y,ids) : put(x,y,ids); x+=len(ids)
            x+=rr.choice((1,2,3))
    else:
        for x,y,n in((2,1,'vent'),(7,0,'web'),(4,1,'pipe')): put(x,y,dec[n])
    f=g.reshape(-1); o=[];k=0
    while k<len(f):
        n=1
        while k+n<len(f) and f[k+n]==f[k] and (k+n)%w: n+=1
        o+=[n,f[k]]; k+=n
    en.sort(); assert w<=250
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
open(R+'assets.h','w').write('#include <stdint.h>\n'+''.join(hdr))
for k,v in banks.items(): open(R+f'b{k}.c','w').write(''.join(v))
print({k:sum(x.count(',')+1 for x in v[1:]) for k,v in banks.items()})
# ---------------------------------------------------------------- pictures to look at
C=np.array([255,170,85,0],np.uint8)
if __name__=='__main__':
    s=np.zeros((5*17,14*17),int)
    for i,a in enumerate(cat+foes): s[i//14*17:i//14*17+16,i%14*17:i%14*17+16]=a
    s[51:83,0:32]=k1; s[51:83,40:72]=k2; sp=np.array([230,255,120,0],np.uint8)[s]; Image.fromarray(sp).resize((14*17*5,85*5),0).save(R+'sprites.png')
    for i,(th,g,r,en) in enumerate(LV):
        B=themes[th][0]; im=np.vstack([np.hstack([B[g[y,x]] for x in range(g.shape[1])]) for y in range(8)]); Image.fromarray(C[im]).save(R+f'level{i}.png')
    import pickle; pickle.dump([(g,en) for _,g,_,en in LV],open(R+'levels.pkl','wb'))
