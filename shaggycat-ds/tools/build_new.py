"""Makes new/gen for New Shaggy Cat: python3 tools/build_new.py"""
import sys,glob
from kit import *
from lib2d import *
import shaggy,foes,props,newstages,random,sprites,tiles
from artpack import *
import mapmodels
O=Out(os.path.join(H,'../new/gen'))
CK=os.path.join(H,'../build'); os.makedirs(CK,exist_ok=True)
def cached(n,f,*src):
    p=f'{CK}/{n}.pkl'; t=max(os.path.getmtime(q) for s in src for q in [os.path.join(H,s)]+glob.glob(os.path.join(H,s,'*')))
    if not os.path.exists(p) or os.path.getmtime(p)<t: pickle.dump(f(),open(p,'wb'))
    return pickle.load(open(p,'rb'))
# ------------------------------------------------------------------ models
class Small(Model):
    """the same one with fewer faces round its limbs, for the map, where he is small; he borrows the movements of the large one"""
    def surf(s,f,nu,nv,paint,tex=(32,32),*a,**k): return Model.surf(s,f,nu if k.get('cols') is not None or nu<5 else max(4,2*round(nu*.29)),nv,paint,tex,*a,**k)
    def lists_only(s):
        b=np.frombuffer(s.pack(),'<u4'); nl,na=int(b[2]),int(b[4]); e=max(int(b[8+i*2])+int(b[9+i*2]) for i in range(nl)); return b[:e].tobytes(),s.polys
def small(n):
    m=shaggy if n=='cat' else foes; keep=m.Model; m.Model=Small
    try: return build([shaggy.cat if n=='cat' else foes.king],*[g[2:] for g in GR if g[0]==n][0])[1][0].lists_only()
    finally: m.Model=keep
GR=[('cat',['cat'],128,256),('king',['king'],256,128),('items',['yarn','bell','post'],128,128)]+[(f'deco{t}',L,w,h) for t,(L,w,h) in enumerate(((['sofa','tv','table'],128,128),(['shroom','log','tulips','birdhouse'],128,64),(['chimney','tank','acunit'],128,128),(['barrel','bollard','boat','umbrella'],128,64),(['barrel','chest','lantern','jar'],128,64),(['gifts','sled','snowman','lamppost'],128,128)))]
#    which of the things in art/prop.. stand there as models instead: which one, how large, turned how far
DECO=[{0:(0,.78,-14),4:(1,.82,16),3:(2,.85,0)},{5:(0,1.2,0),8:(1,1.,12),6:(2,1.,-10),7:(3,1.,20)},{0:(0,1.1,24),1:(1,1.,0),3:(2,1.1,-22)},{2:(0,1.2,0),5:(1,1.1,0),1:(2,1.,-16),4:(3,1.1,0)},{5:(0,1.3,0),6:(1,1.1,-22),1:(2,1.,0),7:(3,1.,0)},{7:(0,1.1,14),6:(1,1.1,-20),1:(2,1.,-14),5:(3,1.,0)}]
LAMPS={(0,2),(3,0),(4,1),(5,5)}; NLAMPS={0:((-14.2,.2,2.2),(-1.9,3,6.5)),4:(),5:((-13.4,2,6),(6.6,2,6))}                       # what gives light: among the things, and in the pictures behind them (x, from y, to y)
def glowat(q,x0=0,x1=9999,y0=0,y1=9999):
    """the middle of the brightest warm dots"""
    c=q[y0:y1,x0:x1]; b=(c[...,0]*c[...,3])*(c[...,1]>.62)*(c[...,2]<c[...,0]*.93)*(c[...,0]>.9); b=b if b.sum()>3 else c[...,0]*c[...,3]*(c[...,0]>c[...,0].max()*.92); y,x=np.nonzero(b); w=b[y,x]; return x0+(x*w).sum()/w.sum(),y0+(y*w).sum()/w.sum()
def models(g):
    k,L,w,h=g; at,ms=build([shaggy.cat if n=='cat' else getattr(foes,n) if hasattr(foes,n) and k=='king' else getattr(props,n) for n in L],w,h); return [(n,m.pack()) for n,m in zip(L,ms)],texture(at)
def allmodels():
    from multiprocessing import Pool
    with Pool(4) as p: return p.map(models,GR,1)
def facepic(_=0):
    """the cat's head for the box with one more life, without an outline"""
    keep,ink=props.Model,sprites.draw_ink; props.Model=sprites.Big; sprites.draw_ink=0; m=props.face(Atlas(8,8)); props.Model=keep; P=sprites.draw(m,None,0,0,23.5,sprites.clib(),(32,32),12); sprites.draw_ink=ink; return P
def lipends(t):
    """the last piece of what lies on the ground, its corner round: at the left, at the right, on both sides; for each of four places. 64 x 96"""
    lip=pic(f'lip{t}'); fil=pic(f'fill{t}'); C=np.zeros((96,64,4)); r=5.
    for k in range(3):
        b=np.concatenate([np.zeros((8,64,4)),np.concatenate([fil[:6,:,:3],np.ones((6,64,1))],-1),np.zeros((18,64,4))]); a=lip[...,3:]; o=a+b[...,3:]*(1-a); q=np.concatenate([(lip[...,:3]*a+b[...,:3]*b[...,3:]*(1-a))/np.maximum(o,1e-4),o],-1)
        for x in range(64):
            for y in range(32):
                u=x%16; e=min(u+.5 if k!=1 else 99,15.5-u if k!=0 else 99); v=y-7.5
                if t in(1,5): v+=2.5                                         # grass and snow stand up above the ground
                if t==2: v+=3
                if e<r and v<r: w=r-np.hypot(r-e,r-v); q[y,x,3]*=np.clip(w+.5,0,1)
                q[y,x,:3]*=1-.30*max(0,1-e/4.)**2
        C[k*32:k*32+32]=q
    return C
def shades():
    """light along the left side, shade along the right side and below; light along the upper side of bricks. 64 x 16"""
    S=np.zeros((16,64,4)); T=[((1,1,1),(.40,.28,.16,.08,.03)),((.06,.03,.16),(.46,.36,.24,.14,.06)),((.06,.03,.16),(.50,.38,.26,.16,.08,.04)),((1,1,1),(.42,.20,.06))]
    for k,(c,L) in enumerate(T):
        for d,a in enumerate(L): S[(slice(0,16),k*16+(d if k==0 else 15-d)) if k<2 else ((15-d if k==2 else d),slice(k*16,k*16+16))]=(*c,a)
    return S
#             top of the sky ... down to the horizon, at which height
SKYS={(0,0):[(0,'5cb4ff'),(1,'c8ecff')],(1,0):[(0,'2c8cf8'),(.45,'6cc0ff'),(1,'dcf6ff')],(1,1):[(0,'0c1040'),(.5,'20307c'),(1,'5068b8')],(2,0):[(0,'3c3c98'),(.30,'a050a8'),(.55,'f87878'),(.80,'ffc070'),(1,'ffe8a0')],(2,1):[(0,'080c34'),(.55,'1c2468'),(1,'4c50a8')],(3,0):[(0,'3098ff'),(.6,'90d8ff'),(1,'e4f8ff')],(3,1):[(0,'0a1240'),(.6,'243c88'),(1,'6878c0')],(5,0):[(0,'4ca4f8'),(.55,'a4d8ff'),(1,'ecf8ff')],(5,1):[(0,'0c1444'),(.22,'184070'),(.38,'289c90'),(.52,'2c5c98'),(1,'5468b0')]}
def skyrun(L,n=192,end=140):
    h=lambda c:np.array([int(c[i:i+2],16) for i in(0,2,4)],float); o=[]
    for y in range(n):
        t=min(1,y/end); i=max(j for j in range(len(L)) if L[j][0]<=t); i=min(i,len(L)-2); (a,c),(b,d)=L[i:i+2]; o.append(h(c)+(h(d)-h(c))*np.clip((t-a)/(b-a),0,1))
    return np.array(o)
def clouds():
    """a layer of its own: tiles of 16 colours, a map of 512 x 256, and the colours by day, at sunset, by night"""
    D=[pic(f'cloud{k}') for k in('10','20','11')]; a=D[0][...,3]>.5; X=np.concatenate([d[...,:3] for d in D],-1); P=palette(X[a],12); I=np.where(a,near_(P,X.reshape(-1,9)).reshape(a.shape)+1,0); st=np.zeros((8,24),int)
    for y,x,c in((3,3,14),(2,3,13),(4,3,13),(3,2,13),(3,4,13),(3,12,14),(5,21,13)): st[y,x]=c
    T=[np.zeros((8,8),int)];K={T[0].tobytes():0}; M=np.zeros((2,32,64),int)
    def tile(q):
        for f,g in enumerate((q,q[:,::-1],q[::-1],q[::-1,::-1])):
            if g.tobytes() in K: return K[g.tobytes()]|f<<10
        K[q.tobytes()]=len(T); T.append(q.copy()); return len(T)-1
    for k,x,y in((0,3,4),(1,17,8),(2,30,3),(1,43,6),(0,52,10),(2,12,12)):
        for j in range(4):
            for i in range(8): v=tile(I[k*32+j*8:k*32+j*8+8,i*8:i*8+8]); M[0,y+j,(x+i)%64]=v or M[0,y+j,(x+i)%64]
    r=random.Random(4); M[1]=0
    for k,x,y in((2,8,9),(1,37,11)):
        for j in range(4):
            for i in range(8): M[1,y+j,(x+i)%64]=tile(I[k*32+j*8:k*32+j*8+8,i*8:i*8+8])
    for _ in range(64):
        x,y=r.randrange(64),r.randrange(20)
        if not M[1,y,x]: M[1,y,x]=tile(st[:,(k:=r.choice([0,1,1,2,2,2]))*8:k*8+8])
    assert len(T)<=128,len(T); f=np.array([[0,0,0]]+[[0,0,0]]*15,float); R=[]
    for n in range(3): c=np.zeros((16,3)); c[1:1+len(P)]=P[:,n*3:n*3+3]*255; c[13]=(150,160,230); c[14]=(255,250,220); R.append(c)
    print('sky tiles',len(T)); return b''.join(obj4(t) for t in T),[(np.where(m>0,m+384,0)+(1<<12)*0) for m in M],R
def orb(n,d):
    q=pic('orb'+n); i=Image.fromarray(np.uint8(q*255)).resize((d,d),Image.LANCZOS); o=Image.new('RGBA',(64,64)); o.paste(i,((64-d)//2,(64-d)//2)); q=np.asarray(o,float)/255; a=q[...,3]>.5; P=palette(q[a][:,:3],14); I=np.where(a,near_(P,q[...,:3].reshape(-1,3)).reshape(64,64)+1,0); c=np.zeros((16,3)); c[1:1+len(P)]=P*255; return obj4(I),c15(c)
def ripples():
    """the sea of the map: 64 x 64, goes on at all sides, 15 blues"""
    r=np.random.default_rng(6); P=r.random((17,2))*64; y,x=np.mgrid[0:64,0:64]+.5; D=np.sort(np.stack([np.hypot((x-a+32)%64-32,((y-b+32)%64-32)*1.7) for a,b in P]),0); e=np.clip((D[1]-D[0])/5.5,0,1); l=(1-e)**2.2; s=.5+.5*np.sin((x+y*2)*2*np.pi/64); v=.18+.16*s+.72*l; I=np.clip((v*14).astype(int),0,14); a,b,c=[np.array(q) for q in((30,112,224),(60,152,244),(150,214,255))]; C=np.array([[0,0,0]]+[(a+(b-a)*min(1,k/7) if k<7 else b+(c-b)*(k-7)/7) for k in range(15)],float); return I+1,C
def map_():
    """the island: two layers side by side, 512 x 256"""
    m=pic('map'); f=m.copy(); g=m.copy(); f[:,256:]=0; g[:,:256]=0; n=lambda q:len(np.unique(np.flatnonzero((q[...,3]>.5).reshape(32,8,64,8).any((1,3))))); print('map',n(f),n(g)); return layer(f,None,(0,32),1024),layer(g,None,(0,32),768)
def job(j): return backgrounds(j) if isinstance(j,int) else map_() if j=='map' else clouds()
if __name__=='__main__':
    O.raw('typedef struct { u8 u, v, w, h; s16 ox, oy; u8 g; } Pic;      // where on the sheet, how large, from the anchor (middle of the foot) to the left upper corner, which colours')
    R=cached('models_new',allmodels,'kit.py','props.py','foes.py','shaggy.py'); seen=set(); first={}
    for (k,L,_,_),(ms,t) in zip(GR,R):
        O.lz('T_'+k,t)
        for n,b in ms: first.setdefault(n,k); O.bin('M_'+n+('' if n not in seen else '_'+k),b,'u32'); seen.add(n)
    SM=cached('models_small',lambda:[small('cat'),small('king')],'kit.py','props.py','foes.py','shaggy.py','build_new.py'); [(O.bin('L_'+n,b,'u32'),O.d_('LEN_'+n,len(b)),print('small',n,p,'faces')) for n,(b,p) in zip(('cat','king'),SM)]
    SP=cached('sprites',sprites.allofthem,'sprites.py','raster.c','foes.py','kit.py','shaggy.py'); rows=[]
    for r in SP: t,(w,h,per,foot,acts,N),_=sprites.sheet(r); O.bin('SP_'+r[0],t); acts=(acts*3)[:3]; rows.append(f'{{{w},{h},{per},{foot},{N if r[0] not in("spider","crab") else 0},{{'+','.join('{%d,%d,%d}'%a for a in acts)+'}}')
    O.raw('typedef struct { u8 w, h, per, foot, n; struct { u8 at, n, len; } a[3]; } Sheet;      // n: pictures in all, the last two are for turning round; 0: he always looks at us\nstatic const Sheet SHEET[10]={{0},'+','.join(rows)+'};\nstatic const u8 *const T_spr[10]={0,'+','.join('SP_'+r[0] for r in SP)+'};')
    # -------------------------------------------------------------- the worlds behind the stages, by day and by night
    def layers():
        from multiprocessing import Pool
        with Pool(4) as p: return p.map(job,['map',0,1,2,3,4,5,6,'sky'],1)
    BM,*BG,(ct,cm,cp)=cached('layers',layers,'artpack.py','../art','build_new.py'); 
    def lay(n,q): O.lz('B_'+n,q[0]); O.lz('M_'+n,q[1]); O.bin('P_'+n,np.concatenate([c15(q[2]),c15(q[3])]).astype('<u2').tobytes(),'u16')
    for t in range(7): lay(f'far{t}',BG[t][0]); BG[t][1] and lay(f'near{t}',BG[t][1])
    O.raw('static const Layer FAR[7]={'+','.join(f'{{B_far{t},M_far{t},P_far{t},{int(t<6)}}}' for t in range(7))+'},NEAR[7]={'+','.join(f'{{B_near{t},M_near{t},P_near{t},1}}' for t in range(6))+',{0}};')
    lay('mapl',BM[0]); lay('mapr',BM[1]); O.raw('static const Layer MAPL={B_mapl,M_mapl,P_mapl,1},MAPR={B_mapr,M_mapr,P_mapr,1};')
    split=lambda m:np.concatenate([m[:,:32],m[:,32:]]).astype('<u2').tobytes()
    O.lz('B_sky',ct); [O.lz(f'M_sky{i}',split(m)) for i,m in enumerate(cm)]; O.bin('P_sky',c15(np.concatenate(cp)).astype('<u2').tobytes(),'u16')
    ri,rc=ripples(); O.lz('B_sea',obj4(ri)); O.lz('M_sea',split(np.array([[y%8*8+x%8+384 for x in range(64)] for y in range(32)]))); O.bin('P_sea',c15(rc).astype('<u2').tobytes(),'u16')
    for (t,n),L in SKYS.items(): O.bin(f'B_sky{t}{n}',c15(skyrun(L)).astype('<u2').tobytes(),'u16')
    O.raw('static const u16 *const SKY[7][2]={'+','.join('{'+','.join(f'B_sky{t}{n}' if (t,n) in SKYS else '0' for n in(0,1))+'}' for t in range(7))+'};')
    for i,(n,d) in enumerate((('10',44),('20',60),('11',46))): a,c=orb(n,d); O.lz(f'ORB{i}',a); O.bin(f'ORBP{i}',c.astype('<u2').tobytes(),'u16')
    O.raw('static const u8 *const ORB[3]={ORB0,ORB1,ORB2}; static const u16 *const ORBP[3]={ORBP0,ORBP1,ORBP2};      // sun, low sun, moon')
    # -------------------------------------------------------------- pictures of things
    A=Sheet(); fa=facepic()
    O.raw('static const struct { const u32 *m; u16 s; s16 yaw; } DECO[6][4]={'+','.join('{'+','.join('{%s,%d,%d}'%('M_'+L+('' if first[L]==f'deco{t}' else f'_deco{t}'),d[k][1]*4096,d[k][2]/360*32768) for k in sorted(d,key=lambda k:d[k][0]) for L in [GR[3+t][1][d[k][0]]])+'}' for t,d in enumerate(DECO))+'}; static const u8 *const T_deco[6]={'+','.join(f'T_deco{t}' for t in range(6))+'};      // models among the things on the ground')
    O.raw('static const s8 DECOK[6][9]={'+','.join('{'+','.join(str(d[k][0] if k in d else -1) for k in range(9))+'}' for d in DECO)+'};')
    gl=[]
    for t in range(6):
        for i in range(9):
            if (t,i) in LAMPS: x,y=glowat(pic(f'prop{t}1{i}')); gl.append((t,i,round(x-64),round(y-124)))
    O.raw('static const struct { u8 t, k; s8 x, y; } LAMP[]={'+','.join('{%d,%d,%d,%d}'%q for q in gl)+'};      // where they shine, from the foot'); nl=[]
    for t,L in NLAMPS.items():
        for x,a,b in L: W=(34,40,40,40,34,40)[t]; p=512/W; c=int((x/W+.5)*512); y=lambda v:int(200-v*p); u,v=glowat(pic(f'near{t}1'),max(0,c-24),c+24,y(b),y(a)); nl.append((t,round(u),round(v)))
    O.raw('static const struct { u8 t; s16 x, y; } NLAMP[]={'+','.join('{%d,%d,%d}'%q for q in nl)+'};      // in the pictures behind'); print('lamps',gl,nl)
    r_=np.hypot(*(np.mgrid[0:32,0:32]-15.5))/16; al=np.clip(np.round(31*np.clip(1-r_,0,1)**1.7*.62),0,31).astype(int); d_=(al<<3|np.where(r_<.22,2,np.where(r_<.5,1,0))).astype(np.uint8).tobytes(); O.bin('T_glow',lz.pack(np.array([32,32,6,8,0,0],'<u2').tobytes()+c15(np.array([(255,168,60),(255,204,104),(255,240,190)]+[(255,168,60)]*5)).astype('<u2').tobytes()+d_))
    for n,g in(('prize','box'),('prize1','box'),('crate','crate'),('spikes','spikes'),('crumb','crate'),('milk','milk'),('tuna','tuna'),('yarn','yarn'),('cheese','cheese'),('carton','crate')): A.add(n,g,pic(n))
    A.add('face','face',fa,ay=20); A.L[-1]['oy']+=0
    for i in range(4): A.add(f'spring{i}','spring',pic(f'spring{i}'))
    for i in range(8): A.add(f'fish{i}','fish',pic(f'fish{i}'))
    for i in range(12): A.add(f'gold{i}','gold',pic(f'gold{i}'))
    A.pack(); A.out(O,'things')
    for i,q in enumerate(A.L): O.d_('I_'+q['n'].upper(),i)
    for t in range(6):
        A=Sheet()
        for i in range(9): A.add(f'p{i}',i,pic(f'prop{t}0{i}'),pic(f'prop{t}1{i}'),ay=124)
        A.pack(); A.out(O,f'props{t}',True)
    O.raw('static const Pic *const PROPS[6]={'+','.join(f'P_props{t}' for t in range(6))+'}; static const u8 *const T_props[6]={'+','.join(f'T_props{t}' for t in range(6))+'}; static const u16 *const C_props[6]={'+','.join(f'C_props{t}' for t in range(6))+'};')
    A=Sheet()
    for i in range(4): A.add(f'node{i}','node',pic(f'node{i}'),ay=16)
    A.pack(); A.out(O,'map')
    # the things on the map: models that carry their own light
    MM=cached('mapmodels',mapmodels.build,'mapmodels.py','../art/mapmodels.npz','artpack.py'); L=[]
    for i,(tx,ms) in enumerate(MM): O.lz(f'T_mm{i}',tx); [(O.lz('MM_'+n,b),L.append((n,i,len(b)))) for n,b,_ in ms]
    ix={n:i for i,(n,_,_) in enumerate(L)}; O.raw('static const u8 *const T_mm[3]={T_mm0,T_mm1,T_mm2}; static const struct { const u8 *m; u8 t; u16 len; } MMODEL[]={'+','.join(f'{{MM_{n},{t},{l}}}' for n,t,l in L)+'};'); O.d_('NMM',len(L)); [O.d_('MM_'+n.upper(),i) for n,i in ix.items() if n in('castle','flag','boat0','boat1','whale','treeg','pine')]
    PL=sorted(mapmodels.places(),key=lambda q:-q[2]); O.raw('static const struct { s16 x, y, s, yaw; u8 k, up; } MAPT[]={'+','.join(f'{{{round(x*16)},{round(y*16)},{round(s*4096)},{round(a/360*32768)},{ix[n.rstrip("+")]},{int(n[-1]=="+")}}}' for n,x,y,s,a in PL)+'};      // x and y in dots * 16'); O.d_('NMAPT',len(PL))
    # -------------------------------------------------------------- the ground
    A5=tiles.a3i5; O.bin('T_edge',A5(shades()))
    for t in range(7):
        O.bin(f'G_fill{t}',rgbtex(pic(f'fill{t}')[...,:3]*255,None,96)); O.bin(f'G_lip{t}',A5(pic(f'lip{t}'))); e=lipends(t); O.bin(f'G_ends{t}',A5(np.concatenate([e,np.zeros((32,64,4))])))
        O.bin(f'G_brick{t}',rgbtex(np.concatenate([pic(f'brick{t}{k}') for k in(1,0)])[...,:3]*255,None,48)); O.bin(f'G_plank{t}',A5(pic(f'plank{t}')[:,:64]))
    for n in 'fill lip ends brick plank'.split(): O.raw(f'static const u8 *const GT_{n}[7]={{'+','.join(f'G_{n}{i}' for i in range(7))+'};')
    for t in tiles.WAVE: O.bin(f'T_water{t}',A5(tiles.water(t)))
    O.raw('static const u8 *const T_water[6]={0,T_water1,0,T_water3,T_water4,T_water5};')
    # -------------------------------------------------------------- small things that face the camera: 16 pictures of 16 x 16
    F=np.zeros((64,64),int); Y,X=np.mgrid[0:16,0:16]-7.5
    def put(k,m,v): F[k//4*16:k//4*16+16,k%4*16:k%4*16+16][m]=v
    r=np.hypot(X,Y); a=np.arctan2(X,-Y)
    st=lambda R,n=5:r<R*(.62+.38*np.abs(((a/(2*pi)*n)%1)*2-1)**.8)[...] if n else 0
    star=lambda R:r<R*(.50+.50*np.abs(((a/(2*pi)*5+.5)%1)*2-1)); put(0,star(7.4),3); put(0,star(7.4)&(X+Y>2),2)
    put(1,r<6.2,3); put(1,(r<6.2)&(X+Y>2.5),2)                                         # dust
    put(2,(np.abs(X)+np.abs(Y)*.8<5),3); put(2,(np.abs(X)+np.abs(Y)*.8<5)&(X+Y>0),2)     # splinter
    d=(np.hypot(X,Y-2)<4.6)|((Y<2)&(np.abs(X)<(Y+8)*.45)); d=(np.hypot(X,Y-2)<3.3)|((Y<2)&(np.abs(X)<(Y+6)*.4)); put(3,d,3); put(3,d&(X>1),2)  # drop
    z=((np.abs(Y+5)<1.6)|(np.abs(Y-5)<1.6)|(np.abs(X+Y)<1.8))&(np.abs(X)<6)&(np.abs(Y)<6.6); put(4,z,3); put(4,~z&(np.roll(z,1,0)|np.roll(z,-1,0)|np.roll(z,1,1)|np.roll(z,-1,1)),1)
    put(5,(r<7.6),4)                                                                                 # shadow
    put(6,(r<7.8)&(r>5.6),3)                                                                         # ring
    put(7,r<7.6,1); put(7,r<6.2,3); put(7,(r<6.2)&(r>4.4),2)                                          # stage button
    put(8,np.ones((16,16),bool),3); put(8,(Y>-7)&(((X+8).astype(int)+(Y>-4)*4)%16<9)&(np.abs(Y+4.5)<1),2)   # water body
    w=2.2+1.4*np.sin((X+8)/16*2*pi); put(9,Y+8>w,3); put(9,(Y+8>w)&(Y+8<w+2),5); put(9,(Y+8>w+4)&(Y+8<w+5.2),2)
    lf=(np.hypot(X-3,Y+3)<8)&(np.hypot(X+3,Y-3)<8); put(10,lf,1); lf=(np.hypot(X-3.5,Y+3.5)<7.3)&(np.hypot(X+3.5,Y-3.5)<7.3); put(10,lf,3); put(10,lf&(np.abs(X+Y)<.8),2)
    k=(a/(2*pi)*9)%1; put(11,r<(4.6+3.4*np.abs(k*2-1)*(1+.18*np.sin(a*3+1))),3)                                         # a burst of fire, spikes all round
    cl=lambda s:np.min([np.hypot(X-x,Y-y)-q*s for x,y,q in((-3.4,1.6,3.6),(3.2,2.2,3.7),(-1.6,-2.8,3.9),(2.6,-2.2,3.6),(0,3.4,3.4),(0,0,4))],0)<0; put(12,cl(1),2); put(12,np.min([np.hypot(X-x,Y-y)-q for x,y,q in((-3.8,.8,2.4),(2.8,1.4,2.4),(-2.0,-3.6,2.7),(2.2,-3.0,2.4),(-.6,-.6,2.6))],0)<0,3)      # a lump of smoke
    for i,(lx,h,q) in enumerate(((-1.6,7.6,.2),(1.4,7.9,-.6),(.2,6.8,1.1))):                                        # tongues of flame, three shapes that take turns
        v=(8-Y)/16; w=5.6*np.sin(np.clip(v*1.05+.12,0,1)**.62*pi)**.9*(1-v*.35); cx=lx*v**1.6*2.2+q*np.sin(v*6); fl=(np.abs(X-cx)<w)&(v>0)&(v<h/8.2); put(13+i,fl,3)
    O.bin('T_fx',tex(F,[(255,0,255),(96,80,96),(200,200,216),(255,255,255),(24,20,48),(255,255,255)]))
    # -------------------------------------------------------------- the road on the map
    import island as IL
    rd,at=IL.road(); O.bin('ROAD',np.array([(int(a*16),int(b*16)) for a,b in rd],'<i2').tobytes(),'s16'); O.d_('NROAD',len(rd)); O.raw('static const u16 NODEAT[13]={'+','.join(map(str,at))+'};')
    # -------------------------------------------------------------- letters, small pictures, logo
    fs,fb=fontbits(); O.bin('FONTB',fb); O.raw('#define FONTSTR "'+fs+'"'); ic=np.asarray(Image.open(H+'/icons.png').convert('RGBA')).astype(int); k_=ic[...,:3].sum(-1)<60; ic[k_,:3]=(32,24,56)
    sm=[ic[0:16,k*40:k*40+16] for k in range(6)]; hh=['.XX...XX........','XRRX.XRRX.......','XRWRXRRRX.......','XRRRRRRRX.......','XRRRRRRDX.......','.XRRRRDX........','..XRRDX.........','...XDX..........','....X...........']
    def px(rows,m,ox=0,oy=0): o=np.zeros((16,16,4),int); [o.__setitem__((y+oy,x+ox),m[c]+(255,)) for y,r in enumerate(rows) for x,c in enumerate(r) if c in m]; return o
    HM=dict(X=(88,8,32),R=(248,40,56),D=(184,16,48),W=(255,208,208)); he=px(hh,HM,3,3); h0=px(hh,dict(X=(48,44,72),R=(112,108,140),D=(88,84,116),W=(144,140,168)),3,3); ck=px(['....XXXXX...','..XXWWWWWXX.','.XWWWWKWWWWX','.XWWWWKWWWWX','XWWWWWKWWWWWX','XWWWWWKKKKWWX','XWWWWWWWWWWWX','.XWWWWWWWWWX','.XWWWWWWWWWX','..XXWWWWWXX.','....XXXXX...'],dict(X=(88,80,120),W=(255,250,240),K=(224,64,64)),2,2)
    al=sm+[he,h0,ck]; allp=np.concatenate([q.reshape(-1,4) for q in al]); qp=np.unique(allp[allp[:,3]>0][:,:3],axis=0); pi_=Image.fromarray(allp[allp[:,3]>0][None,:,:3].astype(np.uint8)).quantize(47,method=0,dither=0); 
    b=b'';P=b''
    for q in al:                                                          # each has its own 15 colours
        m=q[...,3]>0; px_=q[m][:,:3].astype(np.uint8)[None]; u=np.unique(px_[0],axis=0); u=u if len(u)<=15 else np.unique(np.array(Image.fromarray(px_).quantize(15,method=0,dither=0).getpalette()[:45]).reshape(-1,3),axis=0); i=((q[...,None,:3]-u[None,None])**2).sum(-1).argmin(-1)+1; b+=obj4(np.where(m,i,0)); v=list(c15(u)); P+=np.array([0]+v+[0]*(15-len(v)),'<u2').tobytes()
    O.bin('ICOT',b); O.bin('ICOP',P,'u16'); O.d_('NICO',len(al)); big=np.concatenate([ic[20:60,k*40:k*40+40] for k in range(6)]); O.lz('BIGICO',(c15(big[...,:3].reshape(-1,3))|(big[...,3].reshape(-1)>0)<<15).astype('<u2').tobytes())
    import softui; c,a_=softui.logo('NEW'); O.bin('T_logo',rgbtex(c,a_,256))
    # -------------------------------------------------------------- the lower screen
    for t in range(6): O.lz(f'S_game{t}',pic8(softui.game(t)))
    O.raw('static const u8 *const S_game[6]={'+','.join(f'S_game{i}' for i in range(6))+'};'); O.lz('S_title',pic8(softui.title())); O.lz('S_map',pic8(softui.map_()))
    ph=Image.open(G+'/cat.jpg').convert('RGB'); w,h=ph.size; q=min(w/256,h/192); ph=ph.crop((int(w/2-128*q),int(h/2-96*q),int(w/2+128*q),int(h/2+96*q))).resize((256,192),Image.LANCZOS); p=np.asarray(ph,float)/255; p=np.clip(p**.72*1.12,0,1); g_=p.mean(-1,keepdims=True); O.lz('S_photo',(c15(np.clip(g_+(p-g_)*1.3,0,1)*255)|32768).astype('<u2').tobytes())
    O.done()
