"""Makes gen/ for the game: python3 tools/build.py"""
import os,sys,random,struct
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); R=os.path.dirname(H)+'/gen/'; os.makedirs(R,exist_ok=True)
import cat,cast,worlds as WO,ground as GD,levels,font,pics
from clay import merge,limit
bin_=[]; asm=['.section .rodata\n']; hdr=['#pragma once\n']; host=['#include "assets.h"\n']
def emit(n,v,t='u16'):
    v=np.asarray(v).reshape(-1); dt={'u8':'<u1','u16':'<u2','u32':'<u4','s16':'<i2'}[t]; v.astype(np.int64).astype(dt).tofile(R+n.lower()+'.bin'); hdr.append(f'extern const {t} {n}[{len(v)}];\n'); asm.append(f'.global {n}\n.balign 4\n{n}: .incbin "gen/{n.lower()}.bin"\n')
D=lambda n,v:hdr.append(f'#define {n} {v}\n')
def c15(p): p=np.clip(np.round(np.asarray(p,float).reshape(-1,3)/255*31),0,31).astype(int); return p[:,0]|p[:,1]<<5|p[:,2]<<10
from vivid import vivid
def pal16(p,n=16,**k): v=[0]+list(c15(vivid(p,**k))); assert len(v)<=n,len(v); return v+[0]*(n-len(v))
def enc(t): t=np.asarray(t); return (t[:,::2]|t[:,1::2]<<4).astype(np.uint8).tobytes()
def tiles(a): return b''.join(enc(a[y:y+8,x:x+8]) for y in range(0,a.shape[0],8) for x in range(0,a.shape[1],8))
def words(b): return np.frombuffer(b,'<u4')
class Set:
    """a set of tiles without doubles; mirror images count as doubles"""
    def __init__(s,first): s.t=[];s.k={};s.first=first
    def add(s,t):
        for f,q in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
            i=s.k.get(q.tobytes())
            if i is not None: return i+s.first|f<<10
        s.k[t.tobytes()]=len(s.t); s.t.append(t.copy()); return len(s.t)-1+s.first
    def map(s,a,p): return np.array([[s.add(a[y:y+8,x:x+8])|p<<12 for x in range(0,a.shape[1],8)] for y in range(0,a.shape[0],8)])
    def data(s): return words(b''.join(enc(t) for t in s.t))
import hashlib,pickle as PK
def kept(name,files,f):
    """pictures that take long are kept until their drawing changes"""
    k=hashlib.md5(b''.join(open(H+'/'+x+'.py','rb').read() for x in files)).hexdigest()[:12]; d=os.path.dirname(H)+'/build/kept/'; os.makedirs(d,exist_ok=True); n=d+name+'.'+k
    if not os.path.exists(n):
        for x in os.listdir(d):
            if x.startswith(name+'.'): os.remove(d+x)
        v=f(); PK.dump(v,open(n+'.tmp','wb')); os.replace(n+'.tmp',n)
    return PK.load(open(n,'rb'))
# ---------------------------------------------------------------- sprites
A,p,N=kept('cat',('clay','cat'),cat.frames); emit('CATT',words(b''.join(tiles(a) for a in A)),'u32'); emit('CATP',pal16(p)); big=kept('big',('clay','cat'),cat.bigframes); emit('BIGT',words(b''.join(tiles(a) for a in big[0])),'u32'); emit('BIGP',pal16(big[1]))
for n,f in N.items(): D('F_'+n.upper(),f[0]); D('N_'+n.upper(),len(f))
GR=kept('cast',('clay','cat','cast'),cast.groups); row=[]
for i,(n,(A,p)) in enumerate(GR.items()):
    h,w=A[0].shape; emit('G_'+n.upper(),words(b''.join(tiles(a) for a in A)),'u32'); emit('GP_'+n.upper(),pal16(p)); D('GR_'+n.upper(),i); row.append(f'{{G_{n.upper()},GP_{n.upper()},{len(A)},{w//8*h//8}}}')
D('NGROUP',len(GR)); hdr.append('typedef struct { const u32 *t; const u16 *p; u8 n, size; } Group;\n#ifdef TABLES\nconst Group GROUPS[] = { '+', '.join(row)+' };\n#endif\nextern const Group GROUPS[];\n')
FT=font.tiles(); emit('FONTT',words(b''.join(enc(t) for t in FT)),'u32'); emit('FONTP',pal16([(16,12,40),(255,255,255),(176,212,255)])); D('FONTT_N',len(FT)); hdr.append('#define FONTSTR "'+font.FONT+'"\n')
# ---------------------------------------------------------------- blocks
FUNC=['empty','box','milk','life','used','crate','crumb','fish','gold','spring','bell','basket','basket2','spikes']; KIND=dict(empty=0,box=33,milk=33,life=33,used=1,crate=17,crumb=2,fish=8,gold=8,spring=1,bell=64,basket=128,basket2=128,spikes=4,ground=1,brick=1,plank=2,deco=0)
for i,n in enumerate(FUNC): D('B_'+n.upper(),i)
B_GR=16; B_BR=48; B_PL=64; B_DE=68   # ground 16 x 2, brick, plank, decorations
KI=[KIND[n] for n in FUNC]+[0]*2+[1]*32+[1]*16+[2]*4+[0]*60; emit('KINDS',KI,'u8'); L4=[(l,r,t,b) for b in(0,1) for t in(0,1) for r in(0,1) for l in(0,1)]
LIQ=[None,((24,96,208),(72,168,248),(200,240,255)),None,((16,80,200),(64,152,248),(208,240,255)),((32,120,40),(96,208,72),(216,255,160)),((40,96,200),(120,184,248),(240,250,255))]
lay=kept('layers',('clay','worlds'),WO.layers)
def less(l):                                   # two layers give up a colour: number 15 stands for the sky
    A,p=l; p=[tuple(c) for c in p]; A=[np.asarray(a).copy() for a in A]
    while len(p)>14:
        n=np.bincount(np.concatenate([a.reshape(-1) for a in A]),minlength=len(p)+1)[1:]; q=np.array(p,float); d=((q[:,None]-q[None])**2).sum(-1)*np.minimum(n[:,None],n[None]); d[np.diag_indices(len(p))]=1e18; i,j=sorted(np.unravel_index(d.argmin(),d.shape),key=lambda k:-n[k])
        for a in A: a[a==j+1]=i+1; a[a>j+1]-=1
        del p[j]
    return A,p
lay=[(less(f),less(n) if t==4 else n) for t,(f,n) in enumerate(lay)]; Wt=[]; prev=[]
def art(th): return [GD.ground(th,*q,v) for v in(0,1) for q in L4],[GD.brick(th,*q) for q in L4]+[GD.plank(th,l,r) for r in(0,1) for l in(0,1)],GD.deco(th)
from multiprocessing import Pool
with Pool(4) as p_: ART=p_.map(art,range(6),1)
HA=[GD.ground(6,*q,0) for q in L4],[GD.plank(6,l,r) for r in(0,1) for l in(0,1)]
for th in range(6):
    S=Set(0); S.add(np.zeros((8,8),int)); pals=np.zeros((16,16),int)
    gr,gp=limit(*merge(ART[th][0])); br,bp=limit(*merge(ART[th][1])); bx,xp=limit(*merge([GD.box(k) for k in(0,1,3)])); ms,mp=limit(*merge([GD.box(k) for k in(2,4,5,6)]))
    de=ART[th][2]; half=[limit(*merge([d[2] for d in de[i::4]])) for i in range(4)]
    pals[1]=pal16(gp); pals[2]=pal16(bp); pals[3]=pal16(xp); pals[4]=pal16(mp); DP=(5,6,11,12); [pals.__setitem__(DP[i],pal16(half[i][1])) for i in range(4)]; pals[7]=pal16(lay[th][1][1],sat=1.25,con=.15 if th==5 else .35,tint=.4); pals[8]=pal16(lay[th][0][1],sat=1.2,con=.1 if th==5 else .3,tint=.2); pals[0]=pal16([(16,12,40),(255,255,255),(176,212,255)])
    MT=np.zeros((128,4),int); assert pals[8][15]==0 and (th!=4 or pals[7][15]==0)          # number 15 is the sky
    def blk(i,a,p): MT[i]=S.map(a,p).reshape(-1)
    for k,(n,q) in enumerate((('box',0),('milk',1),('life',2))): blk(FUNC.index(n),bx[k],3)
    for k,n in enumerate(('used','crate','crumb','spikes')): blk(FUNC.index(n),ms[k],4)
    for i in range(32): blk(B_GR+i,gr[i],1)
    for i in range(16): blk(B_BR+i,br[i],2)
    for i in range(4): blk(B_PL+i,br[16+i],2)
    dl=[]; at=B_DE
    for i,(w,h,_) in enumerate(de):
        a=half[i%4][0][i//4]; dl.append((w,h,at))
        for y in range(h):
            for x in range(w): blk(at,a[y*16:y*16+16,x*16:x*16+16],DP[i%4]); at+=1
    assert at<=128
    # the front layer: liquid and light, seen through
    fl=np.zeros((16,4),int); wt=len(S.t)
    if LIQ[th]:
        q=LIQ[th]; pals[9]=pal16([tuple(v*(.5 if th in(4,5) else 1) for v in c_) for c_ in q]); x=np.arange(16); an=[]
        for f in range(4):                     # the surface moves; its two tiles are replaced as it goes
            s=2.4+1.3*np.sin((x/16+f/4)*2*np.pi); y=np.arange(8)[:,None]; an.append(np.where(y<s,0,np.where(y<s+1.4,3,np.where(y<s+2.4,2,1))))
        for t in(an[0][:,:8],an[0][:,8:]): S.k[('w',len(S.t))]=len(S.t); S.t.append(t.copy())
        body=np.full((8,8),1); body2=body.copy(); body2[2,2:6]=2; body2[3,1:3]=2; body2[3,5:7]=2; body[5,1:4]=2; body[1,5:7]=2
        if th==4: body2[4:7,3:6]=[[0,3,0],[3,1,2],[0,2,0]]; body2[4,3]=body2[4,5]=body2[6,3]=body2[6,5]=1      # the slime has bubbles
        b1=S.add(body); b2=S.add(body2); v=9<<12; fl[1]=[wt|v,wt+1|v,b1|v,b2|v]; fl[2]=[b1|v,b2|v,b2|v,b1|v]; emit(f'WAVE{th}',words(b''.join(enc(a[:,i:i+8]) for a in an for i in(0,8))),'u32')
    else: emit(f'WAVE{th}',[0],'u32')
    if th in(2,4,5):                           # light round a lamp, 3 x 3 blocks, brighter to the middle
        y,x=np.mgrid[0:48,0:48]; r=np.hypot(x-23.5,y-23.5); g=np.clip(((24-r)/24)*6+((x+y)%2)*.5,0,6).astype(int); pals[10]=pal16([(c*.18*k,c2*.18*k,c3*.18*k) for k,(c,c2,c3) in enumerate([(200,150,60)]*6,1)]); m=S.map(g,10)
        for j in range(3):
            for i in range(3): fl[4+j*3+i]=m[j*2:j*2+2,i*2:i*2+2].reshape(-1)
    np_=len(S.t); emit(f'TILES{th}',S.data(),'u32'); emit(f'BLOCKS{th}',MT); emit(f'FBLOCKS{th}',fl)
    q=[]; first=np_
    for k,(A,_) in ((7,lay[th][1]),(8,lay[th][0])):
        a=A[0]
        base=0 if first<512 and k==7 else 1 if k==7 else 2
        if k==8 : base=min(2,first//512)
        first=max(first,base*512); s=Set(first-base*512); a=np.where(a==0,15,a) if k==8 else a; fire=[]
        if len(A)>1:                           # the tiles where the fire burns are its own, and they are replaced as it goes
            fire=[(y,x) for y in range(0,a.shape[0],8) for x in range(0,a.shape[1],8) if any((b[y:y+8,x:x+8]!=a[y:y+8,x:x+8]).any() for b in A[1:])]; s.t=[a[y:y+8,x:x+8].copy() for y,x in fire]
        m=s.map(a,k)
        for i,(y,x) in enumerate(fire): m[y//8,x//8]=i+s.first|k<<12
        if k==7: emit(f'FIRE{th}',words(b''.join(enc(b[y:y+8,x:x+8]) for b in A for y,x in fire)) if fire else [0],'u32'); nfire=len(fire); assert nfire<=32,nfire
        q.append((base,first,len(s.t))); emit(f'{"NEAR" if k==7 else "FAR"}T{th}',s.data(),'u32'); emit(f'{"NEAR" if k==7 else "FAR"}M{th}',m); assert first-base*512+len(s.t)<=1024; first+=len(s.t)
    assert first<=1600,(th,first); emit(f'BGPAL{th}',pals); emit(f'SKY{th}',c15(WO.sky(th)))
    print('world',th,'tiles',np_,q[0][2],q[1][2],'of 1600:',first); Wt.append(f'{{TILES{th},NEART{th},FART{th},BLOCKS{th},FBLOCKS{th},NEARM{th},FARM{th},BGPAL{th},SKY{th},WAVE{th},FIRE{th},{np_},{q[0][2]},{q[1][2]},{q[0][0]},{q[1][0]},{q[0][1]},{q[1][1]},{wt},{nfire}}}'); prev.append((MT,S,pals,dl))
hdr.append('#ifdef TABLES\nconst u16 CHIMNEYS[6][5][2] = { '+', '.join('{'+','.join('{%d,%d}'%q for q in __import__('worlds').CHIMNEYS.get(t,[])+[(0,0)])+'}' for t in range(6))+' };\n#endif\nextern const u16 CHIMNEYS[6][5][2];\n')
hdr.append('typedef struct { const u32 *tiles, *neart, *fart; const u16 *blocks, *fblocks, *nearm, *farm, *pal, *sky; const u32 *wave, *fire; u16 nt, nn, nf, nb, fb, na, fa, wt, nfire; } World;\n#ifdef TABLES\nconst World WORLDS[] = { '+', '.join(Wt)+' };\n#endif\nextern const World WORLDS[];\n')
# ---------------------------------------------------------------- the Rat King's platform: one picture that the hardware can turn, 256 colours
def arena():
    from clay import Clay
    K=(0,0,0); A=np.zeros((256,256,3),int); M=np.zeros((256,256),bool)
    def paste(o,p,x,y): q=np.array([K]+list(p))[o]; m=o>0; A[y:y+o.shape[0],x:x+o.shape[1]][m]=q[m]; M[y:y+o.shape[0],x:x+o.shape[1]]|=m
    ST=[(40,16,72),(72,48,128),(112,88,176),(168,152,224),(168,152,224)]; GD_=[(136,56,24),(216,120,32),(255,200,56),(255,248,160),(255,248,160)]
    c=Clay(256,64,K,4); c.tex='flat'; c.draw([(36,0,1),(220,0,1),(196,10),(166,16),(152,40,1),(104,40,1),(90,16),(60,10)],ST,k=4)
    for x in range(48,212,22): c.ink([(x,1),(128+(x-128)*.72,14)],ST[0],.6)
    paste(*c.done(),0,158)
    for x in(2,3,12,13):                           # the two shelves on their posts
        if x in(3,12): c=Clay(16,32,K); c.tex='flat'; c.draw([(5,0,1),(11,0,1),(11,26,1),(5,26,1)],ST,k=1); paste(*c.done(),(x-(x==3)*0)*16,118)
        paste(*HA[1][(x in(2,12))+2*(x in(3,13))],x*16,112)
    for x in range(2,14): paste(*HA[0][(x==2)+2*(x==13)+4+8],x*16,144)
    c=Clay(48,48,K,6); c.tex='flat'
    for a in range(8): T=__import__('clay').turn(24,24,a*45); c.draw([(-4,-21,1),(4,-21,1),(5,-12,1),(-5,-12,1)],GD_,T,k=1.6)
    c.draw([(24+16*np.cos(t),24+16*np.sin(t)) for t in np.linspace(0,6.283,20,endpoint=False)],GD_,k=2.6); c.draw([(24+7*np.cos(t),24+7*np.sin(t)) for t in np.linspace(0,6.283,14,endpoint=False)],ST,k=1.4,edge=.8); paste(*c.done(),104,150)
    key=A[...,0]<<16|A[...,1]<<8|A[...,2]; C=sorted(set(key[M].tolist())); assert len(C)<=95,len(C); I=np.where(M,np.searchsorted(C,key)+17,0); T=[np.zeros((8,8),int)]; k={T[0].tobytes():0}; m=[]
    for y in range(0,256,8):
        for x in range(0,256,8):
            t=I[y:y+8,x:x+8]; b=t.tobytes()
            if b not in k: k[b]=len(T); T.append(t)
            m.append(k[b])
    assert len(T)<=256,len(T); emit('ARENAT',words(b''.join(t.astype(np.uint8).tobytes() for t in T)),'u32'); D('ARENAT_N',len(T)); emit('ARENAM',[m[i]|m[i+1]<<8 for i in range(0,1024,2)]); emit('ARENAP',[0]+list(c15(vivid([(q>>16,q>>8&255,q&255) for q in C])))+[0]*(95-len(C))); print('arena',len(T),'tiles',len(C),'colours')
arena()
def hall():
    import island as IS
    C=kept('hall',('clay','worlds'),WO.hall); C=np.rint(C*.88+np.array((14,14,40))*.12).astype(int); a,ap,lp=IS.palettes(C,np.ones(C.shape[:2],bool),6); S=Set(0); m=S.map(a,0)+(np.array([7,8,11,12,13,14])[ap]<<12); assert len(S.t)<=850,len(S.t)
    emit('HALLT',S.data(),'u32'); D('HALLT_N',len(S.t)); emit('HALLM',m); emit('HALLP',sum((pal16(q,sat=1.1,con=.2,tint=.2) for q in lp),[])); emit('GOOP',pal16([(16,92,40),(56,176,48),(168,248,112)])); print('hall',len(S.t),'tiles',len(lp),'palettes')
hall()
# ---------------------------------------------------------------- stages
CH={'.':'empty','C':'crate','?':'box','M':'milk','L':'life','f':'fish','^':'spikes','S':'spring','~':'crumb','K':'bell','G':'basket','H':'basket2','g':'gold'}
EN=dict(m=1,c=2,r=3,s=4,d=5,b=6,p=7,j=8,w=9,h=20,v=21); Lt=[]; LVP=[]
for i,(th,names) in enumerate(levels.STAGES):
    r=[list(x) for x in levels.build(names,th==4)]; w=len(r[0]); f=[(x,y) for y in range(11) for x in range(w) if r[y][x]=='f']; en=[]; rr=random.Random(i+40)
    if f:                                      # the best hidden fish of each third is golden
        for k in range(3):
            q=[p for p in f if w*k//3<=p[0]<w*(k+1)//3 and p[0]>18]; y=min(p[1] for p in q); q=[p for p in q if p[1]==y]; x,y=q[len(q)//2]; r[y][x]='g'
    gm=np.zeros((11,w),int); fm=np.zeros((11,w),int); S='#B'; at=lambda x,y:r[min(y,10)][x] if 0<=x<w and y>=0 else ('#' if y>=0 and 0<=y else '.')
    for y in range(11):
        for x in range(w):
            c=r[y][x]
            if c in EN: en.append((x,y,EN[c])); continue
            if c in S:
                o=[(at(x+dx,y+dy) if 0<=x+dx<w else c) for dx,dy in((-1,0),(1,0),(0,-1),(0,1))]; b=sum((o[k]!=c if c=='B' else o[k] not in S)<<k for k in range(4)); 
                if y==10: b&=~8
                gm[y,x]=B_BR+b if c=='B' else B_GR+b+16*rr.randrange(2)
            elif c=='=': gm[y,x]=B_PL+(at(x-1,y)!='=')+2*(at(x+1,y)!='=')
            else: gm[y,x]=FUNC.index(CH[c])
    dl=prev[th][3]; x=2; bag=[]; last=-1         # decorations on free ground: every kind once before one comes again
    while x<w-3:
        if not bag: bag=[q for q in range(len(dl))]; rr.shuffle(bag); bag=bag[1:]+bag[:1] if bag[-1]==last else bag
        k=bag[-1]; dw,dh,b=dl[k]
        if names!='boss' and rr.random()<.34 and all(gm[8,x+a]==0 and gm[8-dh+1:9,x+a].sum()==0 and r[8][x+a]=='.' and B_GR<=gm[9,x+a]<B_GR+32 for a in range(dw)):
            for yy in range(dh):
                for a in range(dw): gm[9-dh+yy,x+a]=b+yy*dw+a
            if (th,k) in((4,1),):
                for yy in range(3): 
                    for a in range(3): fm[6+yy,x-1+a]=4+yy*3+a
            x+=dw+1; last=bag.pop()
        x+=1
    if LIQ[th]:
        for x in range(w):
            if r[10][x] not in S: fm[10,x]=1
    if names=='boss': gm[:]=np.where(gm>0,gm,0)
    en.sort(); LVP.append((gm.copy(),[list(e) for e in en])); D(f'W_{i}',w); emit(f'LV{i}',gm.T,'u8'); emit(f'FV{i}',fm.T,'u8'); emit(f'EN{i}',sum((list(e) for e in en),[])+[255],'u8'); Lt.append(f'{{LV{i},FV{i},EN{i},{w},{th}}}')
import pickle; pickle.dump(LVP,open(R+'levels.pkl','wb')); pickle.dump(KI,open(R+'kinds.pkl','wb')); D('NSTAGE',len(levels.STAGES)); hdr.append('typedef struct { const u8 *map, *front, *foes; u16 w; u8 theme; } Stage;\n#ifdef TABLES\nconst Stage STAGES[] = { '+', '.join(Lt)+' };\n#endif\nextern const Stage STAGES[];\n')
emit('SINT',np.round(np.sin(np.arange(320)/128*np.pi)*256),'s16')
pics.build(emit,D,c15,pal16,tiles,words,Set)
open(R+'assets.h','w').write('#include "types.h"\n'+''.join(hdr).replace('#pragma once\n','')); open(R+'assets.s','w').write(''.join(asm))
print(sum(os.path.getsize(R+f) for f in os.listdir(R) if f.endswith('.bin'))//1024,'KB')
