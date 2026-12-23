"""Makes new/gen for New Shaggy Cat: python3 tools/build_new.py"""
import sys
from kit import *
from lib2d import *
import shaggy,foes,props,newstages,random,sprites,tiles
O=Out(os.path.join(H,'../new/gen'))
CK=os.path.join(H,'../build'); os.makedirs(CK,exist_ok=True)
def cached(n,f,*src):
    p=f'{CK}/{n}.pkl'; t=max(os.path.getmtime(os.path.join(H,q)) for q in src)
    if not os.path.exists(p) or os.path.getmtime(p)<t: pickle.dump(f(),open(p,'wb'))
    return pickle.load(open(p,'rb'))
# ------------------------------------------------------------------ models
GR=[('cat',['cat'],128,256),('foes','mouse crow robo spider dog crab puffer frog bat'.split(),256,256),('king',['king'],256,128),('items',props.ITEMS,128,256)]+[(f'scene{i}',list(s)+(['treelow','bushlow'] if i==1 else []),256,128) for i,s in enumerate(props.SCENE)]+[(f'more{i}',list(s),128,128) for i,s in enumerate(props.MORE)]
def models(g):
    k,L,w,h=g; at,ms=build([shaggy.cat if n=='cat' else getattr(foes,n) if hasattr(foes,n) and k in('foes','king') else getattr(props,n) for n in L],w,h); return [(n,m.pack()) for n,m in zip(L,ms)],texture(at)
def allmodels():
    from multiprocessing import Pool
    with Pool(4) as p: return p.map(models,GR,1)
def softland(C,T):
    from scipy.ndimage import gaussian_filter; import soft
    C=C.astype(float); k=(C.sum(-1)==0)&T; C[k]=(136,120,96); C=soft.grade(soft.bilateral(C/255,T,rs=.24,n=3)*255); C=np.stack([gaussian_filter(C[...,i],.6) for i in range(3)],-1); g=C.mean(-1,keepdims=True); return np.clip((g+(C-g)*1.15)*1.0+6,0,255)
if __name__=='__main__':
    R=cached('models',allmodels,'kit.py','props.py','foes.py','shaggy.py'); seen=set()
    for (k,L,_,_),(ms,t) in zip(GR,R):
        if k=='foes': continue                                            # these are drawn as sprites
        O.lz('T_'+k,t)
        for n,b in ms: O.bin('M_'+n+('' if n not in seen else '_'+k),b,'u32'); seen.add(n)
    O.raw('static const u32 *const MORE[6][3]={'+','.join('{'+','.join('M_'+n for n in s)+'}' for s in props.MORE)+'};\nstatic const u8 *const T_more[6]={'+','.join(f'T_more{i}' for i in range(6))+'};\nstatic const u32 *const PROPS[6][6]={'+','.join('{'+','.join('M_'+(n if f'scene{i}'==[g[0] for g in GR if n in g[1]][0] else n+f'_scene{i}') for n in s)+'}' for i,s in enumerate(props.SCENE))+'};\nstatic const u8 *const T_scene[6]={'+','.join(f'T_scene{i}' for i in range(6))+'};')
    SP=cached('sprites',sprites.allofthem,'sprites.py','raster.c','foes.py','kit.py','shaggy.py'); rows=[]
    for r in SP: t,(w,h,per,foot,acts,N),_=sprites.sheet(r); O.bin('SP_'+r[0],t); acts=(acts*3)[:3]; rows.append(f'{{{w},{h},{per},{foot},{N if r[0] not in("spider","crab") else 0},{{'+','.join('{%d,%d,%d}'%a for a in acts)+'}}')
    O.raw('typedef struct { u8 w, h, per, foot, n; struct { u8 at, n, len; } a[3]; } Sheet;      // n: pictures in all, the last two are for turning round; 0: he always looks at us\nstatic const Sheet SHEET[10]={{0},'+','.join(rows)+'};\nstatic const u8 *const T_spr[10]={0,'+','.join('SP_'+r[0] for r in SP)+'};')
    # -------------------------------------------------------------- the ground of the six worlds
    import soft
    def paint():
        from multiprocessing import Pool
        with Pool(4) as p: return p.map(soft.far,range(6),1),p.map(soft.near,range(6),1),p.map(soft.ground,range(6),1)
    FAR,NEAR,GRD=cached('paint',paint,'soft.py')
    O.bin('T_tiles',tiles.a3i5(tiles.sheet()))
    for t in range(6): O.bin(f'T_edge{t}',tiles.a3i5(tiles.edges(t))); O.bin(f'T_ends{t}',rgbtex(*tiles.ends(t,GRD[t]),256))
    for t in tiles.WAVE: O.bin(f'T_water{t}',tiles.a3i5(tiles.water(t)))
    O.raw('static const u8 *const T_water[6]={0,T_water1,0,T_water3,T_water4,T_water5};')
    for n in('ends','edge'): O.raw(f'static const u8 *const T_{n}[6]={{'+','.join(f'T_{n}{i}' for i in range(6))+'};')
    for t in range(6):
        for n,c in zip('fill lip top brick plank'.split(),GRD[t]): n!='top' and O.bin(f'G_{n}{t}',rgbtex(c,None,64))
    for n in 'fill lip brick plank'.split(): O.raw(f'static const u8 *const GT_{n}[6]={{'+','.join(f'G_{n}{i}' for i in range(6))+'};')
    for t in range(6): O.bg(t,FAR[t],NEAR[t],soft.run(soft.SKY[t],192))
    O.bgtab()
    # -------------------------------------------------------------- small things that face the camera: 16 pictures of 16 x 16
    F=np.zeros((64,64),int); Y,X=np.mgrid[0:16,0:16]-7.5
    def put(k,m,v): F[k//4*16:k//4*16+16,k%4*16:k%4*16+16][m]=v
    r=np.hypot(X,Y); a=np.arctan2(X,-Y)
    st=lambda R,n=5:r<R*(.62+.38*np.abs(((a/(2*pi)*n)%1)*2-1)**.8)[...] if n else 0
    star=lambda R:r<R*(.50+.50*np.abs(((a/(2*pi)*5+.5)%1)*2-1)); put(0,star(8),1); put(0,star(6),3); put(0,star(6)&(X+Y>2),2)
    put(1,r<6.8,1); put(1,r<5.6,3); put(1,(r<5.6)&(X+Y>2.5),2)                                         # dust
    put(2,(np.abs(X)+np.abs(Y)*.8<6.5),1); put(2,(np.abs(X)+np.abs(Y)*.8<5),3); put(2,(np.abs(X)+np.abs(Y)*.8<5)&(X+Y>0),2)     # splinter
    d=(np.hypot(X,Y-2)<4.6)|((Y<2)&(np.abs(X)<(Y+8)*.45)); put(3,d,1); d=(np.hypot(X,Y-2)<3.3)|((Y<2)&(np.abs(X)<(Y+6)*.4)); put(3,d,3); put(3,d&(X>1),2)  # drop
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
    # -------------------------------------------------------------- the map: 8 pieces of 128 x 128 with 15 colours each, and what stands on it
    import island as IL
    C,T,L,d,rd,at=cached('land',IL.land,'../../shaggycat-advance/tools/island.py'); C=softland(C,T)
    for k in range(8): x,y=k%4*128,k//4*128; O.bin(f'MP_{k}',rgbtex(C[y:y+128,x:x+128],T[y:y+128,x:x+128]))
    O.raw('static const u8 *const MP_[8]={'+','.join(f'MP_{k}' for k in range(8))+'};'); se=np.uint8(np.clip(np.asarray(IL.sea())*.85+np.array([20,44,46]),0,255)); O.bin('T_sea',rgbtex(np.tile(se,(2,2,1))[:64,:64]))
    O.bin('ROAD',np.array([(int(a*16),int(b*16)) for a,b in rd],'<i2').tobytes(),'s16'); O.d_('NROAD',len(rd)); O.raw('static const u16 NODEAT[13]={'+','.join(map(str,at))+'};')
    rr=random.Random(5); Z=[]; ok=lambda x,y,q:0<=x<512 and 0<=y<256 and L[y,x] and d[y,x]>q and d[max(0,y-8),x]>q-3 and L[max(0,y-6),x] and L[min(255,y+7),x]
    for x,y,s,i,z in((66,176,1,4,.62),(166,58,3,3,.5),(228,54,1,4,.5),(196,64,3,5,.7),(170,214,3,0,.62),(228,168,3,3,.55),(338,128,5,3,.8),(294,112,5,1,.85),(302,52,5,2,.55),(200,248,3,1,.7),(16,60,3,1,.6),(400,238,3,1,.7)): Z.append((x,y,s,i,z))
    for _ in range(900):
        x,y=rr.randrange(8,504),rr.randrange(20,226); s,i,z=(4,rr.choice([1,5]),.6) if x>366 else (5,rr.choice([0,0,0,4]),.5) if x>282 and y<190 else (1,rr.choice([0,1]),.42) if 112<x<256 and y<112 else (3,2,.6) if x>164 and y>150 else (1,rr.choice([0,0,1,2,5]),.5)
        if s==4: continue
        if ok(x,y,12) and all(np.hypot(x-a,(y-b))>23 for a,b,*_ in Z): Z.append((x,y,s,i,z))
    print('map things',len(Z)); O.raw(f'#define NMAPT {len(Z)}\nstatic const struct {{ s16 x, y; u8 s, i; s16 z; }} MAPT[NMAPT]={{'+','.join(f'{{{x},{y},{s},{i},{int(z*4096)}}}' for x,y,s,i,z in Z)+'};')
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
