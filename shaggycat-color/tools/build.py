"""Makes gen/: python3 tools/build.py"""
import os,sys,pickle
import numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); R=os.path.dirname(H)+'/gen/'; os.makedirs(R,exist_ok=True)
import art,blocks as BK,scenery as SC,sprites as SP,king as KG,hall as HL,levels,music,pics
hdr=['#pragma once\n']; banks={}
def emit(b,n,v,t='uint8_t'):
    v=[int(x) for x in np.asarray(v).reshape(-1)]; hdr.append(f'extern const {t} {n}[{len(v)}];\n#define {n}_N {len(v)}\n#define {n}_B {b}\n'); banks.setdefault(b,[]).append((f'const {t} {n}[{len(v)}]={{'+','.join(map(str,v))+'};\n',len(v)*(2 if '16' in t else 1)))
def enc(t):
    t=np.asarray(t); return np.stack([np.packbits((t&1).astype(np.uint8),1)[:,0],np.packbits((t>>1&1).astype(np.uint8),1)[:,0]],1).reshape(-1).tolist()
def c15(p): p=np.clip(np.round(np.asarray(p,float).reshape(-1,3)/255*31),0,31).astype(int); return p[:,0]|p[:,1]<<5|p[:,2]<<10
def enc816(a): return sum((enc(a[r+y:r+y+8,x:x+8]) for r in range(0,a.shape[0],16) for x in range(0,a.shape[1],8) for y in(0,8)),[])
D=lambda n,v:hdr.append(f'#define {n} {v}\n')
# ---------------------------------------------------------------- sprites: tiles 0-127 in either bank of video memory
s0=[];s1=[]
def add(s,name,a): D(name,len(s)//16); s+=enc816(a); assert len(s)<=2048,(name,len(s)//16)
cat=SP.cat()
for i,(g,o,f) in enumerate(cat): D('F_'+SP.ORDER[i].upper(),i); s0+=enc816(g)
D('T_EYES',len(s0)//16)
for g,o,f in cat: s0+=enc816(o)
emit(2,'EYEX',[f for _,_,f in cat])
add(s0,'T_FISH',SP.GOLD); add(s0,'T_FISH2',SP.FISH2); [add(s0,f'T_SPRING{k}',SP.spring(k*3)) for k in(0,1,2)]; add(s0,'T_BASKET',SP.basket()); add(s0,'T_MOVER',SP.MOVER)
for i,n in enumerate(('Z','SPARK','LEAF','DROP')): add(s0,'T_'+n,SP.BITS[i])
fo=[SP.outline(SP.A(SP.ALL[n])) for n in SP.FO]
for n,a in zip('COLR',SP.LETTERS): add(s0,'T_BIG'+n,a)
for n,a in zip(SP.FO,fo): add(s1,'T_'+n.upper(),a)
add(s1,'T_CROWN',SP.CROWN)
s2=[]                                         # the second half of the first bank: poses that only a stage needs, and behind them the king
for n,a in SP.STAGE.items(): D('T_'+n.upper(),128+len(s2)//16); s2+=enc816(a)
kt=[]; kf=[]; ka=[]; k0=128+len(s2)//16; k1=188   # his tiles lie behind those poses, and what does not fit there in the second bank, behind the letters (tiles 128-186)
for p in KG.POSES:                            # every pose is a list of sprites: x, y, tile, colours
    L=KG.sprites(p); D('K_'+p.upper(),len(ka)); ka.append(len(kf)); kf.append(len(L)); print(p,max(sum(1 for q in L if q[1]<=y<q[1]+16) for y in range(48)),end=', ')
    for x,y,k,t in L:
        for f in(0,1,2,3):
            q=t[:,::-1] if f&1 else t; q=enc816(q[::-1] if f&2 else q)
            if q in kt: break
        else: f=0; q=enc816(t); kt.append(q)
        i=kt.index(q); m=(256-k0)//2; kf+=[x,y,k0+i*2 if i<m else k1+(i-m)*2,(2,3,4,5,6)[k]|f<<5|(8 if i>=m else 0)]
assert len(kt)<=m+(256-k1)//2,(len(kt),m); kt=sum(kt,[]); emit(18,'SPR2',s2); emit(18,'KINGT',kt); D('KING0',m*32); emit(11,'KF',kf); emit(11,'KFAT',ka,'uint16_t')
emit(18,'KINGPAL',np.concatenate([np.r_[0,c15([KG.RGB[KG.CH.index(c)] for c in q])] for q in KG.SETS[:4]]),'uint16_t'); print('king',len(kt)//32,'of',m+(256-k1)//2)
for n in('frog1','frog2','bat1','bat2','bath'): add(s1,'T_'+n.upper(),SP.outline(SP.A(SP.ALL[n])))
sk=SC.spikes()[:,:8]; add(s1,'T_SPIKE',sk); add(s1,'T_FLAKE',SP.FLAKE); add(s1,'T_SNOWMAN',SP.SNOWMAN); add(s1,'T_COLL',SP.COLL); th_=np.zeros((16,8),int); th_[::2,0]=3; th_[1::2,0]=1; add(s1,'T_THREAD',th_)
emit(2,'SPR0',s0); emit(2,'SPR1',s1); emit(2,'OBJPAL',np.concatenate([np.r_[0,c15(p)] for p in SP.PALS]),'uint16_t')
# ---------------------------------------------------------------- letters and signs: white on navy, never see-through
def rows(s): return np.array([[int(c) for c in r] for r in s.split()])
def g(c): return np.where(np.roll(pics.glyph(c),1,0)>0,3,1)
heart=rows('11111111 10011001 03300000 03000000 00000000 10000001 11000011 11100111'); nohe=rows('11111111 13311331 31133113 31111113 31111113 13111131 11311311 11133111')
fish=rows('11111111 11222112 12222222 23222222 22222222 12222222 11222112 11111111'); nofi=rows('11111111 11333113 13111331 31311113 31111113 13111331 11333113 11111111')
clock=rows('11111111 11333311 13111131 31131113 31131113 31133113 13111131 11333311'); face=rows('13111131 13311331 13333331 13133131 13133131 13322331 11333311 11111111'); arrow=rows('11111111 12211111 12222111 12222221 12222221 12222111 12211111 11111111')
fnt=[np.full((8,8),1)]+[g(c) for c in art.FONT]+[heart,nohe,fish,nofi,clock,face,arrow]; b0=1+len(art.FONT)
fr=np.full((8,8),1); tp=fr.copy(); tp[1]=2; tp[2]=3; tp[3]=2; lf=tp.T.copy(); tl=fr.copy(); tl[1,2:]=2; tl[2:,1]=2; tl[2,2:]=3; tl[2:,2]=3; tl[3,3:]=2; tl[3:,3]=2
fnt+=[tl,tp,tl[:,::-1],lf,lf[:,::-1],tl[::-1],tp[::-1],tl[::-1,::-1]]; D('C_FRAME',b0+7)
for i,n in enumerate(('HEART','NOHEART','GOLD','NOGOLD','CLOCK','FACE','ARROW')): D('C_'+n,b0+i)
assert 128+len(fnt)<=k1; hdr.append('#define FONTSTR "'+art.FONT+'"\n'); emit(2,'FONTT',sum((enc(t) for t in fnt),[])); assert len(fnt)<=96; emit(2,'HUDPAL',c15(SC.HUD),'uint16_t')
# ---------------------------------------------------------------- blocks
FUNC=['empty','top','inner','block','plank','crate','box','milk','used','fish','spikes','spring','crumb','bell','bk1','bk2','life','gold','spikeair','spikepit']
KIND=dict(empty=0,top=1,inner=1,block=1,plank=2,crate=17,box=33,milk=33,used=1,fish=8,spikes=4,spring=1,crumb=2,bell=64,bk1=128,bk2=128,life=33,gold=8,tuft=0,snowman=0,spikeair=4,spikepit=4)
CH={'.':'empty','#':'top','B':'block','=':'plank','C':'crate','?':'box','M':'milk','L':'life','f':'fish','^':'spikes','S':'spring','~':'crumb','K':'bell','G':'bk1','H':'bk2','g':'gold'}
EN=dict(m=1,c=2,r=3,s=4,d=5,b=6,p=7,j=8,w=9,h=20,v=21)
VAR={};NV=len(FUNC)
for n in('top','inner','plank','spikes'):
    for l,r in((1,0),(0,1),(1,1)): VAR[FUNC.index(n),l,r]=NV; FUNC.append(n); NV+=1
TUFT=NV; FUNC+=['tuft','tuft','snowman']; D('B_SNOWMAN',NV+2); NB=len(FUNC); emit(2,'KINDS',[KIND[n] for n in FUNC])
def bandtiles(Fa,Ne):
    near=[];far=[]                             # eight copies, each a pixel further along: (columns of four tiles)
    for s in range(8):
        n_=np.roll(Ne,-s,1); f_=np.roll(Fa,-s,1)
        for c in range(16):
            for r in range(4): near+=enc(n_[r*8:r*8+8,c*8:c*8+8])
        for c in range(8):
            for r in range(4): far+=enc(f_[r*8:r*8+8,c*8:c*8+8])
    return near,far
E_=None; prev=[]
for th in range(7):
    b=(4,5,6,7,8,12,16)[th]; Fa,Ne,rw=SC.bands(th)
    near,far=bandtiles(Fa,Ne) if th<6 else ([0],[0])                  # the hall stands still
    emit(b,f'NEAR{th}',near); emit(b,f'FAR{th}',far)
    a,bb=SC.ground(th); q=BK.pawbox(); tf=SC.tufts(th)
    def full(t,p): return [(t[:8],p),(t[8:],p)]
    B=[]
    def blk(t,pt,pb): B.append([(t[y:y+8,x:x+8],p) for x in(0,8) for y,p in((0,pt),(8,pb))])
    def pit(t):                                # spikes at the bottom of a pit are drawn onto the dark in there
        t=np.array(t); s=np.hstack([rw[13][0]]*2); t[8:]=np.where(t[8:]==0,s,t[8:]); return t
    def floor(t):                              # things that stand on the strip of floor are drawn onto its own pattern
        t=np.array(t); s=np.hstack([rw[11][0]]*2); t[8:]=np.where(t[8:]==0,s,t[8:]); return t
    N=None; e=Z=np.zeros((16,16),int)
    for i,n in enumerate(FUNC):
        v=next((k for k,x in VAR.items() if x==i),(0,0,0)); l,r=v[1],v[2]
        if n=='top': blk(BK.cap(a,l,r),0,0)
        elif n=='inner': blk(BK.cap(bb,l,r),0,0)
        elif n=='block': blk(SC.block(th),1,1)
        elif n=='plank': blk(SC.plank(th,l,r),1,N)
        elif n=='crate': blk(BK.crate(),2,2)
        elif n in('box','milk','life'): blk(q,2,2)
        elif n=='used': blk(BK.used(),2,2)
        elif n=='spikes': blk(floor(SC.spikes(l,r)),N,3)
        elif n=='spikepit': blk(pit(SC.spikes()),N,3)
        elif n=='crumb': blk(SC.crumb(),2,N)
        elif n=='tuft': q_=tf[i-TUFT]; blk(*((q_[0],N,q_[1]) if isinstance(q_,tuple) else (floor(q_),N,3)))
        else: blk(e,N,N)
    tl=[];mt=[];ma=[]
    def tid(t):
        k=enc(t)
        if k not in tl: tl.append(k)
        return tl.index(k)
    for m in B:
        for t,p in m: mt.append(255 if p is None else tid(t)); ma.append(0 if p is None else p)
    base=[];mask=[];at=[]
    for r in range(16):
        if 2<=r<=5: base.append(64+r-2); mask.append(7); at.append(8|4)
        elif 7<=r<=10: base.append(r-7); mask.append(15); at.append(8|(5 if r<9 else 6))
        else: base.append(tid(rw[r][0])); mask.append(0); at.append(rw[r][1])
    if th==3: D('WAVETILE',base[12])
    assert len(tl)<255,len(tl)
    emit(b,f'TILES{th}',sum(tl,[])); emit(b,f'META{th}',mt+[0]*(160-len(mt))); emit(b,f'MATT{th}',ma+[0]*(160-len(ma))); emit(b,f'ROWS{th}',base+mask+at); emit(b,f'PAL{th}',c15(SC.PAL[th] if th<6 else SC.PAL[6][:2]+HL.PALS),'uint16_t')
    prev.append((B,rw,Fa,Ne)); print(SC.WORLD[th],len(tl),'tiles',sum(n for _,n in banks[b]),'bytes')
assert len(mt)<=160
ht,hm,ha,hi,_=HL.make(); assert len(ht)<=128; emit(18,'HALLT',sum((enc(t) for t in ht),[])); emit(18,'HALLM',hm); emit(18,'HALLA',[a|8 for a in ha]); print('hall',len(ht),'tiles')
Fa,Wd=SC.living(); emit(13,'FARL',bandtiles(Fa,np.zeros((32,128),int))[1])     # the living room: the first stage. Its near strip is 64 tiles long and fills two banks, 32 columns in each: [shift][column][row]
for h in(0,1): emit(14+h,f'LONG{h}',sum((enc(np.roll(Wd,-k,1)[r*8:r*8+8,c*8:c*8+8]) for k in range(8) for c in range(h*32,h*32+32) for r in range(4)),[]))
full=np.array([[np.roll(Wd,-k,1)[:,c*8:c*8+8].any() for c in range(64)] for k in range(8)]); emit(2,'LONGHAS',[sum(int(full[k,c%64])<<k for k in range(8)) for c in range(85)])      # which of its columns are more than bare wall, at every shift
v=np.array([[np.roll(full[k],-c)[:21].sum() for c in range(64)] for k in range(8)]); print('long strip: columns to copy at once, most',v.max(),'mean %.1f'%v.mean()); assert v.max()<=15
emit(2,'FARHAS',[sum(int(np.roll(Fa,-k,1)[:,c*8:c*8+8].any())<<c for c in range(8)) for k in range(8)])
w=np.zeros((4,8,8),int)
for k in range(4): w[k]=np.roll(SC.bands(3)[2][12][0],k*2,1)
emit(2,'WAVES',sum((enc(t) for t in w),[]))
# ---------------------------------------------------------------- stages
LV=[]; import random
for i,(th,names) in enumerate(levels.STAGES):
    r=levels.build(names); w=len(r[0]); gm=np.zeros((8,w),int); en=[]
    r=[list(x) for x in r]
    for x in range(1,w-1):                     # a spider hangs from stones, not from nowhere
        if r[1][x]=='s' and r[0][x]=='.':
            for q in(x-1,x,x+1): r[0][q]='B' if r[0][q]=='.' else r[0][q]
    f=[(x,y) for y in range(8) for x in range(w) if r[y][x]=='f']
    if f:                                      # the best hidden fish of each third is golden
        for k in range(3):
            q=[p for p in f if w*k//3<=p[0]<w*(k+1)//3 and p[0]>18]; y=min(p[1] for p in q); q=[p for p in q if p[1]==y]; x,y=q[len(q)//2]; r[y][x]='g'
    for y in range(8):
        for x in range(w):
            c=r[y][x]
            if c in EN: en.append((x,y,EN[c])); c='.'
            gm[y,x]=FUNC.index(CH[c])
            if c=='#' and y and r[y-1][x]=='#': gm[y,x]=2
            if c=='^' and y!=5: gm[y,x]=FUNC.index('spikepit' if y>5 else 'spikeair')      # high up they are sprites: the scenery shows behind them
    for y in range(8):                         # no more than three fish side by side, a line of the screen holds ten sprites
        for x in range(w-10): assert sum(gm[y,x+j] in(9,17) for j in range(10))<=4,(i,x,y); assert not all(gm[y,x+j] in(9,17) for j in range(4)),(i,x,y)
    solid=lambda v:KIND[FUNC[v]]&1; o=gm.copy()
    for y in range(8):
        for x in range(w):
            v=o[y,x]
            if (v,1,0) in VAR:
                j=[0<=x+d<w and not(o[y,x+d]==v or (v!=4 and solid(o[y,x+d]))) for d in(-1,1)]
                if v==4: j=[0<=x+d<w and o[y,x+d]!=4 for d in(-1,1)]
                if any(j): gm[y,x]=VAR[v,int(j[0]),int(j[1])]
    rr=random.Random(i)
    for x in range(3,w-3):
        if names!='boss' and gm[5,x]==0 and FUNC[gm[6,x]]=='top' and rr.random()<.22 and not(gm[5,x-1] or gm[5,x+1]): gm[5,x]=TUFT+rr.randrange(2)
    if th==5:                                  # snowmen stand here and there, where nothing else is
        last=0
        for x in range(8,w-8):
            if x-last>17 and not gm[2:6,x-2:x+3].any() and all(FUNC[v] in('top','inner') for v in gm[6,x-1:x+2]) and not any(abs(e[0]-x)<3 for e in en): gm[4,x]=FUNC.index('snowman'); last=x
        print('stage',i,'snowmen',(gm==FUNC.index('snowman')).sum())
    f=gm.reshape(-1); o=[];k=0
    while k<len(f):
        n=1
        while k+n<len(f) and f[k+n]==f[k] and (k+n)%w: n+=1
        o+=[n,f[k]]; k+=n
    en.sort(); assert w<=255,w; emit(3,f'LV{i}',[w]+o); emit(3,f'EN{i}',sum((list(e) for e in en),[])+[255]); LV.append((gm,en))
D('NSTAGE',len(LV)); pickle.dump(LV,open(R+'levels.pkl','wb'))
paw=np.zeros((16,16),int)
for y,x,h,w_ in((3,4,3,2),(2,7,3,2),(3,10,3,2),(7,5,4,6),(9,4,3,8)): paw[y:y+h,x:x+w_]=1
pt=np.zeros((32,32),int); pt[:16,:16]=paw; pt[16:,16:]=paw; pt[:16,16:]=2; pt[16:,:16]=2; pt[16:,:16][paw>0]=3; pt[:16,16:][paw>0]=3
emit(2,'PAWS',sum((enc(pt[y*8:y*8+8,x*8:x*8+8]) for y in range(4) for x in range(4)),[]))
emit(2,'PAWPAL',c15([(248,176,72),(255,208,112),(240,152,56),(255,192,96), (96,184,240),(136,208,255),(72,160,224),(112,192,248), (176,136,224),(200,168,240),(152,112,208),(184,144,232), (88,200,176),(128,224,200),(64,176,160),(104,208,184), (240,128,152),(255,160,176),(224,104,136),(248,144,168), (136,184,240),(184,216,255),(112,160,224),(160,200,248), (216,120,152),(240,152,176),(192,96,136),(224,136,168)]),'uint16_t')
rd,ra=pics.curve(pics.NODES); emit(1,'ROAD',sum(([int(round(x)),int(round(y))] for x,y in rd),[])); emit(1,'STOP',ra,'uint16_t')     # the way over the map, a point for every pixel
def ways(rd,ra):
    """the map's controls follow the road: for every stage, what right, left, up and down do: 1 on to the next one, 2 back, 0 nothing"""
    G=[]
    for i,p in enumerate(ra):
        w=[0]*4
        for far in(0,1):                      # first the way the road leaves, then where the other stage lies
            for v,q in((1,i+1),(2,i-1)):
                if not 0<=q<len(ra): continue
                j=ra[q] if far else p+(9 if v==1 else -9); dx,dy=rd[j][0]-rd[p][0],rd[j][1]-rd[p][1]
                for a,b,k in((dx,dy,0),(dy,dx,3)):
                    if abs(a)>=max(4,abs(b)*(.5 if far else 1)):
                        k=k if a>0 else 5-k if k==3 else 1
                        if not w[k] and v not in(w if not far else ()): w[k]=v
        G+=w; print('stage',i,' '.join(f'{n}:{("-","next","back")[x]}' for n,x in zip(('right','left','up','down'),w)))
    return G
emit(1,'WAYS',ways(rd,ra))
# ---------------------------------------------------------------- music
SO=music.songs(); D('NSONG',len(SO))
for i,(t,once,ch) in enumerate(SO):
    for k,c in enumerate(ch): emit(3,f'SONG{i}_{k}',[t,int(once)]*(k==0)+sum(([n,l] for n,l in c),[])+[255])
emit(3,'NOTE',[0]+[int(round(2048-131072/(65.406*2**(i/12)))) for i in range(60)],'uint16_t')
# ---------------------------------------------------------------- pictures
pc=R+'pics.pkl'; src=max(os.path.getmtime(H+'/'+f) for f in('pics.py','logo.py','cat.jpg'))
if not os.path.exists(pc) or os.path.getmtime(pc)<src: pickle.dump(pics.all(),open(pc,'wb'))
for (n,I,a,p),b in zip(pickle.load(open(pc,'rb')),(9,9,10)):
    emit(b,n,sum((enc(I[y*8:y*8+8,x*8:x*8+8]) for y in range(18) for x in range(20)),[])); emit(b,n+'_A',[int(k)|(8 if j>=256 else 0) for j,k in enumerate(a)]); emit(b,n+'_P',c15(p),'uint16_t')
open(R+'assets.h','w').write('#include <stdint.h>\n'+''.join(hdr))
for k,v in banks.items():
    n=sum(x for _,x in v); assert n<=16384,(k,n); open(R+f'b{k}.c','w').write(f'#pragma bank {k}\n#include <stdint.h>\n'+''.join(x for x,_ in v))
print({k:sum(x for _,x in v) for k,v in banks.items()},'sprites',len(s0)//16,len(s1)//16,len(s2)//16+len(kt)//16,'blocks',NB)
