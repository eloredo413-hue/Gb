"""Everything New Shaggy Cat for the 3DS shows -> new/romfs, new/gen: python3 tools/build_new3.py [models|pics]"""
import build_3d as B
from build_3d import *
import new3,ast,json
from scipy.ndimage import gaussian_filter as gf
sys.path.insert(0,H+'/../../shaggycat-advance/tools'); import island as IL
O=H+'/../new'; R=O+'/romfs/'; A=H+'/../art/'; B.R=R; NCAST=B.CAST
THINGS='fish gold milk tuna yarn crate boxq used cheese spikes bell coil post crumb3 lift3 carton3'.split()
WORLDS=[[n for n,_ in w] for w in new3.PROPS]
MAPM=dict(clock='clocktower',house3='house3_',boat0='boatr',boat1='boatb')                # names of the places on the map -> models
PLACES=[q for q in json.load(open(H+'/../../shaggycat-ds/art/map.json')) if q[0].rstrip('+') not in('rail','rails')];      # the bridge's posts are in the picture of the ground
MAPS=sorted({n.rstrip('+') for n,*_ in PLACES}|{'boat0','boat1','whale','flag','node0','node1','node2','node3'})
def named(n): return MAPM.get(n,{'log':'log3','birdhouse':'birdhouse3','rock':'rocks'}.get(n,n))
_t=open(H+'/new3.py').read(); D3={}; REST=[]
for q in ast.parse(_t).body:
    g=ast.get_source_segment(_t,q); nm=[q.name] if isinstance(q,ast.FunctionDef) else [e.id for t in q.targets for e in(t.elts if isinstance(t,ast.Tuple) else [t]) if isinstance(e,ast.Name)] if isinstance(q,ast.Assign) else []
    if nm: [D3.__setitem__(e,(g,{w.id for w in ast.walk(q) if isinstance(w,ast.Name)})) for e in nm]
    elif not isinstance(q,ast.Expr): REST.append(g)
def own(n): return hasattr(new3,n) and n in D3
_fn=B.fn; B.fn=lambda n:getattr(new3,n) if own(n) else _fn(n); _key=B.key3
def key(n):
    see=set(); st=[n]; far=set()
    while st:
        k=st.pop()
        if k in see: continue
        if k in D3: see.add(k); st.extend(D3[k][1])
        elif k in B.parts()[0]: far.add(k)
    return hashlib.sha1('\n'.join([D3[k][0] for k in sorted(see)]+REST+[_key(k) for k in sorted(far)]).encode()).hexdigest()+stamp(*[q for q in TOOLS if not q.endswith('scene3.py')])
def model(n):
    """-> name, faces, bytes, its box (x0 y0 z0 x1 y1 z1)"""
    if own(n): v=cached('n_'+n,key(n),B.model_,n)
    else: B.model(n); v=pickle.load(open(f'{CK}/m_{n}.pkl','rb'))[1]
    b,p,s,levels,_=v; q=struct.unpack('<8I',b[:32]); P=np.frombuffer(b,np.dtype([('p','<f4',3),('r','V16')]),q[7],q[5])['p']
    if own(n):
        z=p if (p[...,3]<255).any() else p[...,:3]; assets.write(R+n+'.mdl',b); assets.tex(R+n+'.tx',z,*s,most=3)
    return n,levels,len(b),[float(x) for x in(*P.min(0),*P.max(0))]
# ------------------------------------------------------------------ pictures made in Blender
def art(n): return np.asarray(Image.open(A+n+'.webp').convert('RGBA'),float)
def bleed(q):
    """clear places take the colour of their neighbours, so that no edge has a rim"""
    from scipy.ndimage import distance_transform_edt as edt
    i=edt(q[...,3]<=8,return_distances=False,return_indices=True); return np.concatenate([q[i[0],i[1],:3],q[...,3:]],-1)
def shot(j):
    k,n=j
    if k=='map': q=bleed(art('map')); assets.tex(R+'map.tx',q,512,256,'rgba8'); return
    if k=='hall': q=art('far60')[...,:3]; assets.tex(R+'hall.tx',q,512,256,'rgb565'); return
    q=bleed(art(n)); a=(q[...,3]<250).any(); assets.tex(R+n+'.tx',q if a else q[...,:3],512,256,'rgba5551' if 0 else None)
def rows_(c,z,k=.12): return c*(1-k*z[...,None])
def tops(t):
    """what one walks on, seen from above, 4 x 4 blocks: goes with the strip at its front edge"""
    N=256; Y,X=np.mgrid[0:N,0:N]+.5; lip=art(f'lip{t}'); rs=np.random.RandomState(t+3); nz=mats3.noise(5+t,6,N,N,oct=4)
    if t in(1,5):
        c=mats3.half(mats3.grass('5cc440',4,5200,26) if t==1 else mats3.snow()); m=lip[40:72][lip[40:72][...,3]>200][:,:3].mean(0) if t==1 else np.array([236,242,252.]); c=c*(m*(1.36 if t==1 else 1)/c.mean((0,1))); return np.clip(c,0,255)
    if t==2:                                                             # half pipes of clay, one row over the other
        x=(X%32)/32; z=(Y%64)/64; l=np.sin(np.pi*np.clip(x*1.04-.02,0,1)); c=np.array([240,112,84.])*(.50+.62*l**.8)[...,None]; c=c+(255-c)*(.42*np.exp(-((x-.36)/.09)**2))[...,None]; return np.clip(c*(1-.38*np.exp(-((z)/.10)**2)-.10*z)[...,None]*(1+.05*nz)[...,None],0,255)
    if t in(0,6):                                                        # a runner of red cloth
        base=np.array([206,48,58.]) if t==0 else np.array([176,30,52.]); w=np.sin(X*np.pi*.5)*np.sin(Y*np.pi*.5); c=base*(1+.05*w+.10*nz)[...,None]; u,v=(X%64)-32,(Y%64)-32; d=np.abs(u)+np.abs(v); gold=np.array([250,200,84.]); m=(np.clip(1.6-np.abs(d-20),0,1)*.85+np.clip(5-d,0,1))[...,None]; return np.clip(c*(1-m)+gold*m,0,255)
    if t==3:                                                             # boards that run away from us
        x=X%64; j=(X//64).astype(int); k=(Y//128).astype(int); v=np.array([[1.,.93,1.04,.97],[.95,1.03,.96,1.05]])[k%2,j%4]; g=np.sin(X*.55+3*np.sin(Y*.021+j*2)+j*7)*.05+np.sin(X*1.7+j)*.03; c=np.array([224,172,98.])*(v+g+.07*nz)[...,None]; e=np.minimum(x,64-x); c=c*(1-.62*np.exp(-(e/2.2)**2))[...,None]; q=np.minimum((Y+64*(j%2))%128,128-(Y+64*(j%2))%128); return np.clip(c*(1-.55*np.exp(-(q/1.8)**2))[...,None],0,255)
    x=(X+64*((Y//64)%2))%128; z=Y%64; e=np.minimum(np.minimum(x,128-x),np.minimum(z,64-z)); v=rs.uniform(.90,1.08,(4,3))[(Y//64).astype(int),((X+64*((Y//64)%2))//128).astype(int)]; c=np.array([166,156,216.])*(v+.12*nz)[...,None]; return np.clip(c*(1-.55*np.exp(-(e/3.)**2))[...,None],0,255)
def ground_(t):
    assets.tex(f'{R}fill{t}.tx',art(f'fill{t}')[...,:3],64,64,most=3); l=bleed(art(f'lip{t}')); assets.tex(f'{R}lip{t}.tx',l,64,32,'rgba5551' if 0 else 'rgba4',most=2); assets.tex(f'{R}top{t}.tx',tops(t),64,64,most=3)
    assets.tex(f'{R}brick{t}.tx',np.concatenate([art(f'brick{t}0'),art(f'brick{t}1')])[...,:3],16,32,'rgb565',most=2); assets.tex(f'{R}plank{t}.tx',np.asarray(Image.open(A+f'plank{t}.webp').convert('RGB'),float)[:,:256],64,8,'rgb565',most=2)
def clouds():
    q=np.zeros((256,256,4)); 
    for k,n in enumerate(('10','20')): c=art('cloud'+n); [q.__setitem__((slice(j*64,j*64+64),slice(k*128,k*128+128)),c[j*64:j*64+64]) for j in range(3)]
    c=art('cloud11'); q2=np.zeros((256,128,4)); q2[:192]=c; q=np.concatenate([q[:,:128]*0,q],1)*0 if 0 else q; assets.tex(R+'clouds.tx',bleed(q),64,64,'rgba8',mip=False); z=np.zeros((256,256,4)); z[:192,:128]=c; assets.tex(R+'cloudn.tx',bleed(z),64,64,'rgba8',mip=False)
def sea():
    """the open sea round the island: goes on at all sides"""
    c=mats3.half(mats3.water()); m=np.array([44,128,236.]); c=c*.55+(c.mean(-1,keepdims=True)/c.mean())**1.5*m*.45; return np.clip(c,0,255)
def wave():
    """the light in the water without its colour: each world gives it its own"""
    c=mats3.half(mats3.water()).mean(-1); c=np.clip((c-np.percentile(c,2))/(np.percentile(c,99.5)-np.percentile(c,2)),0,1); return np.repeat((110+145*c)[...,None],3,2)
def face():
    """his head as a thing to catch (one more life): cut out, with a white rim"""
    import icon3; q=icon3.pic(B.cast3.cat if hasattr(B,'cast3') else __import__('cast3').cat,((128,128),(128,256),(256,256)),notail=1,yaw=0,pitch=2,zoom=icon3.Z*.98,at=(0,1.10,.2)); h=icon3.halo(q,26,1.); c=np.zeros(q.shape); a=h[...,3:]; b=q[...,3:]; c[...,:3]=1*(1-b)+q[...,:3]*b; c[...,3]=np.maximum(a,b)[...,0]; return c.reshape(128,icon3.Z//128,128,icon3.Z//128,4).mean((1,3))*255
def game(t):
    a,b,c=[('f4a860','c86830','d84848'),('78d050','309c40','2878e0'),('b078e0','6c3cb4','f07838'),('58c0f8','1c78d0','f08838'),('7c70c8','443888','a050c8'),('98d0fc','4c8ce0','7850d0')][t]; P=panel3; p=P.paper(a,b); p=P.card(p,8,5,248,48,c,12); dk=P.C(c)*.70; p=P.lay(p,P.rr(16,29,240,41,6),dk); p=P.lay(p,P.rr(18,31,238,39,4),P.C('fff8e8')); p=P.card(p,8,57,120,118,'fff0d0',12); p=P.card(p,136,57,248,184,c,16); d=lambda r:r-np.hypot(P.X-192,P.Y-113); p=P.lay(p,d(42),dk); p=P.lay(p,d(39),P.C('ffffff')); p=P.lay(p,d(36),P.C('fff0d4')); return P.card(p,8,127,120,184,'fff0d0',12)
def halo_():
    """light round a lamp: bright in the middle, falling away softly to nothing, without a rim"""
    Y,X=np.mgrid[0:128,0:128]+.5; r=np.hypot(X-64,Y-64)/63; k=np.clip(1-r,0,1); a=(.55*k**2.2+.45*np.exp(-(r/.20)**2))*np.clip((1-r)/.25,0,1); a=a+(np.random.RandomState(1).rand(128,128)-.5)/255*1.5*(a>0); return np.dstack([np.full((128,128,3),255.),np.clip(a,0,1)*255])
def screens(i):
    if i==0: hud.font(R+'font.tx',O+'/gen/ui_gen.h')
    if i==1: hud.icons(R+'icons.tx'); assets.tex(R+'face.tx',face(),64,64,'rgba8',mip=False)
    if i==2: assets.tex(R+'fx.tx',panel3.sparks(),64,64,'rgba4',mip=False); assets.tex(R+'halo.tx',halo_(),32,32,'rgba8',mip=False); assets.tex(R+'sea.tx',sea(),64,64,most=4); assets.tex(R+'wave.tx',wave(),64,64,most=4); clouds()
    if i==3: l=panel3.logo(('NEW SHAGGY','CAT 3DS')); assets.tex(R+'logo.tx',l.reshape(256,2,512,2,4).mean((1,3)),256,128,'rgba8',mip=False)
    if i==4: panel3.save(R+'title.tx',panel3.title()); panel3.save(R+'mapp.tx',panel3.places()); [panel3.save(f'{R}game{t}.tx',game(t)) for t in range(6)]
    if i==5: [assets.tex(f'{R}{n}.tx',c,64,64,'rgba8',mip=False) for n,c in sky3.bodies()]
    if i==6: ph=Image.open(H+'/../../shaggycat-advance/tools/cat.jpg').convert('RGB'); w,h=ph.size; q=min(w/320,h/240); ph=ph.crop((int(w/2-160*q),int(h/2-120*q),int(w/2+160*q),int(h/2+120*q))).resize((320,240),Image.LANCZOS); panel3.save(R+'photo.tx',np.asarray(ph,float))
SKYS={(0,0):[(0,'5cb4ff'),(1,'c8ecff')],(1,0):[(0,'2484f4'),(.45,'64bcff'),(1,'dcf6ff')],(1,1):[(0,'0c1040'),(.5,'20307c'),(1,'5068b8')],(2,0):[(0,'3c3c98'),(.30,'a050a8'),(.55,'f87878'),(.80,'ffc070'),(1,'ffe8a0')],(2,1):[(0,'080c34'),(.55,'1c2468'),(1,'4c50a8')],(3,0):[(0,'2890fc'),(.6,'88d4ff'),(1,'e4f8ff')],(3,1):[(0,'0a1240'),(.6,'243c88'),(1,'6878c0')],(5,0):[(0,'409cf4'),(.55,'9cd4ff'),(1,'ecf8ff')],(5,1):[(0,'0c1444'),(.22,'184070'),(.38,'289c90'),(.52,'2c5c98'),(1,'5468b0')]}
if __name__=='__main__':
    t0=time.time(); os.makedirs(R,exist_ok=True); os.makedirs(O+'/gen',exist_ok=True); what=sys.argv[1:]
    ML=[]
    for n in THINGS+NCAST+['islet','balloon','cottage2','tower']+[n for w in WORLDS for n in w]+[named(n) for n in MAPS]: n not in ML and ML.append(n)
    B.SC=sorted(set(B.SC)|{n for n in ML if n not in THINGS+NCAST}); 
    if 'pics' in what: M=pickle.load(open(CK+'/new_models','rb'))
    else:
        with Pool(4) as p: M=p.map(model,sorted(ML,key=lambda n:n not in('cat','king','cottage','castle')),1)
        pickle.dump(M,open(CK+'/new_models','wb')); print('models',round(time.time()-t0),'s; faces:',' '.join(f'{m[0]}:'+'/'.join(map(str,m[1] or [0])) for m in M),flush=True)
    M={m[0]:m for m in M}; k=stamp(H+'/build_new3.py',H+'/hud.py',H+'/panel3.py',H+'/mats3.py',H+'/sky3.py')
    if 'models' not in what:
        with Pool(4) as p: a=p.map_async(shot,[('map',0),('hall',0)]+[('p',f'{w}{t}{n}') for t in range(6) for n in(0,1) for w in('far','near')],1); a.get(); p.map(ground_,range(7),1); p.map(screens,range(7),1)
    T=['// made by tools/build_new3.py','enum { '+', '.join('X_'+n for n in ML)+', NMDL }; static const char *const MDL[NMDL]={'+','.join(f'"{n}"' for n in ML)+'};']
    # the props: which model, how large, pressed flat to fit behind the way, where its middle lies, and how much room it takes in dots
    r=[]
    for w in new3.PROPS:
        q=[]
        for n,s in w:
            b=M[n][3]; W=(b[3]-b[0])*s; d=(b[5]-b[2])*s; k=min(1.,2.05/d); q.append(f'{{X_{n},{round(s*4096)},{round(k*4096)},{round((-.66-b[5]*s*k)*4096)},{round(-(b[0]+b[3])/2*s*4096)},{round(W*16)},{round(b[4]*s*16)}}}')
        r.append('{'+','.join(q)+'}')
    T.append('static const struct { short m, s, flat, z, x, w, h; } PROPS[6][9]={'+','.join(r)+'};')
    h=lambda c:int(c,16); T.append('typedef struct { float t; unsigned c; } Band; static const Band SKY[6][2][5]={'+','.join('{'+','.join('{'+','.join(f'{{{a:.3f}f,0x{c}}}' for a,c in (SKYS[t,n]+[(2,SKYS[t,n][-1][1])]*5)[:5])+'}' if (t,n) in SKYS else '{{0,0}}' for n in(0,1))+'}' for t in range(6))+'};')
    rd,at=IL.road(); T.append(f'#define NROAD {len(rd)}\nstatic const short ROAD[]={{'+','.join(f'{int(a*16)},{int(b*16)}' for a,b in rd)+'}; static const unsigned short NODEAT[13]={'+','.join(map(str,at))+'};')
    PL=sorted(PLACES,key=lambda q:-q[2]); T.append('static const struct { short x, y, s, yaw; short k; char up; } MAPT[]={'+','.join(f'{{{round(x*16)},{round(y*16)},{round(s*4096)},{round(a/360*32768)},X_{named(n.rstrip("+"))},{int(n[-1]=="+")}}}' for n,x,y,s,a in PL)+f'}};      // x and y in dots * 16\n#define NMAPT {len(PL)}'); T.append('static const unsigned char ONMAP[]={'+','.join(f'X_{named(n)}' for n in MAPS)+'};')
    T.append('// '+' '.join(f'{n}:{m[3][3]-m[3][0]:.1f}x{m[3][4]:.1f}' for n,m in M.items())); open(O+'/gen/data.h','w').write('\n'.join(T)+'\n'); print('done',round(time.time()-t0),'s',sum(os.path.getsize(R+f) for f in os.listdir(R))>>20,'MB')
