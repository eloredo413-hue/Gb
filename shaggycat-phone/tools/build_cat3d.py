"""Shaggy Cat 3D for the Galaxy S3: courses with baked light, surfaces, skies, models, letters -> 3d/assets, 3d/gen: python3 tools/build_cat3d.py [mats] [models] [courses[:1,2]] [skies] [hud] [data]"""
import phone,hd; TS0,SUB0=hd.TS,hd.SUB
import models as ML_
from models import *
sys.path.insert(0,phone.HP)
import build_new as BN,courses3 as courses,world3,mats3,panel3,sky3,hud,math,inspect
from build_new import art,painted,grade
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/../3d'; R=OUT+'/assets/'; CK3=phone.D3+'/../build/cache'
# the signs name the buttons on the glass: the red arrow jumps, the green paw swipes, the blue one lands with a bang
SIGNS={1:'TAP THE BIG RED BUTTON TO JUMP. THREE JUMPS WHILE RUNNING: HIGHER AND HIGHER!|JUMP INTO A CARDBOARD BOX TO GO ON A TRIP. THE DOOR OF THE HOUSE IS OPEN.',2:'THIS BOX SMELLS OF GRASS.|THE PAW SWIPES. RUN AND USE IT: A DIVE! A JUMP GETS YOU UP AGAIN.',3:'THE HOUSE LOOKS HUGE FROM IN THERE.|BLUE BUTTON IN THE AIR: LAND WITH A BANG!',4:'HOLD BLUE AND JUMP: A BACKFLIP.|RUN, HOLD BLUE AND JUMP: A LONG JUMP!',5:'THE FAT MOUSE SITS ON TOP OF THE HILL.|SWIPE AT HIM OR JUMP ON HIS HEAD: THREE TIMES!',7:'IN WATER: THE PAW DIVES, A JUMP BRINGS YOU UP AND OUT.|THE CRAB WAITS ON THE SANDBANK.',8:'JUMP AT A WALL AND JUMP AGAIN: A WALL JUMP!|DO NOT LOOK DOWN.',12:'SOMETHING SHINES DOWN THERE.|THE PAW DIVES, A JUMP BRINGS YOU UP AND OUT.'}
def art3(n): return np.asarray(Image.open(f'{H}/../art/s3_{n}.webp').convert('RGB'),float)
# ------------------------------------------------------------------ surfaces: 512 dots for 4 blocks
NEW='grass moss hedge ivy stone castle blocks cave sandb bricks cobble path roofr roofb roofg floor wood bark trellis ice top2'.split()
def snow():
    X,Y=mats3.grid(); q=mats3.noise(3,4,oct=3); w=np.sin((Y+mats3.noise(7,3,oct=2)*60+np.sin(X/512*2*np.pi)*18)/512*2*np.pi*7); hh=q*20+w*1.7+mats3.noise(8,24,oct=2)*1.4; c=mats3.mix(mats3.full((196,216,248)),mats3.full((240,246,255)),mats3.smooth(-.6,.35,q+.12*w)); o=mats3.lit(c,hh,.5,12,.22,cool=(.86,.94,1.10)); s=mats3.rnd(4,X//2,Y//2)>.9982; return np.clip(o+mats3.blur(s.astype(float),1.1)[...,None]*260,0,255)
def sand():
    X,Y=mats3.grid(); w=np.sin((Y+mats3.noise(7,4,oct=2)*40+np.sin(X/512*2*np.pi*2)*10)/512*2*np.pi*10); hh=w*2.6+mats3.noise(2,60,oct=2)*1.; c=mats3.tone(mats3.full((252,226,158)),mats3.noise(4,5,oct=2)*.08+mats3.rnd(1,X//2,Y//2)*.04-.02); h,q,m=mats3.sprinkle(8,14,5,10,[mats3.C('fff4e8',.2),mats3.C('ffc8b8',.3),mats3.C('f0dcc0',.3)]); return mats3.lit(mats3.mix(c,q,m),hh+h,.42,6,.3)
def lip(t,base):
    l=art(f'lip{t}'); assert l.shape[:2]==(256,512),l.shape; l=l[64:192]; a=l[...,3:]/255; b=base[:128]; sh=gf(np.roll(a[...,0],10,0),(7,5),mode=('nearest','wrap'))[...,None]; return b*(1-.45*sh)*(1-a)+l[...,:3]*a
def mats():
    mats3.half=lambda c:c; mats3.castle=lambda:art3('castle'); M={}
    with Pool(4) as p:
        for r in p.map(mats3.one,[k for k in mats3.FN if k not in NEW+['snow','sand']and k[:3]!='lip'],1): M.update({k:grade(v,1.10,1.05) for k,v in r.items()})
    for k in NEW: M[k]=art3(k)
    q=M['ice']; g=np.clip((120-q.min(-1))/70,0,1)[...,None]; M['ice']=q*(1-g)+np.array([226,244,255.])*g; M['snow']=snow(); M['sand']=sand(); M['floor']=grade(M['floor'],1.05,1.02)
    cap=lambda n,t:(lambda l,c:c*(l/c.mean((0,1))*.55+.45))(art(f'lip{t}')[70:110][art(f'lip{t}')[70:110][...,3]>220][:,:3].mean(0),n)
    M['grass']=np.clip(cap(M['grass'],1)*1.04,0,255); M['top1']=M['grass']; M['top4']=M['moss']; M['top5']=M['snow']
    f={t:art(f'fill{t}')[...,:3] for t in range(6)}; f[1]=grade(f[1],1.05,.96,132)
    rocky=lambda c:(lambda m,g:c*(1-m)+(np.clip(g*.92,0,255)*np.array([1.05,.97,.89]))*m)(np.clip((c[...,2:3]-c[...,:1]-46)/30,0,1),c.mean(-1,keepdims=True)); g5=f[5].mean(-1,keepdims=True); f[5]=np.clip(g5*.80*np.array([1.05,.97,.89]),0,255)      # below the snow there are rocks, not ice
    for t in range(6): M[f'fill{t}']=f[t]; M[f'lip{t}']=lip(t,f[t]); M[f'plank{t}']=np.asarray(Image.open(H+f'/../art/plank{t}.webp').convert('RGB'),float)[:,:512]
    l5=lip(5,f[5]); M['lip5']=np.concatenate([l5[:52],rocky(l5[52:])]); M['lip5i']=lip(5,M['ice']); M['lip5p']=lip(5,M['path']); M['lip1s']=lip(1,M['sand']); M['lip1p']=lip(1,M['path']); m=B.mist(); M['mist']=m; return {k:np.clip(v,0,255) for k,v in M.items()}
def size(v): return v.shape[1]//8,v.shape[0]//8
def matjob(a): m,c=a; w,h=size(c) if m!='mist' else (c.shape[1]//4,c.shape[0]//4); return phone.tex(f'{R}m_{m}.tx',c,w,h)
# ------------------------------------------------------------------ the wide land round about: 4096 x 2048 dots for half a turn, a quarter of a turn high; the horizon is at .703 of it
def cover(o,q,x,y):
    """lays a picture over the land, going on at both sides"""
    h,w=q.shape[:2]; y0,y1=max(0,y),min(o.shape[0],y+h); xs=np.arange(x,x+w)%o.shape[1]; q=q[y0-y:y1-y]; a=q[...,3:]/255; o[y0:y1,xs]=o[y0:y1,xs]*(1-a)+q[...,:3]*a
def land(j):
    t,n=j; W_,H_,HZ=4096,2048,1440; SK=dict(N.SKYS); SK.update({(1,0):[(0,'0c6cf0'),(.42,'3ca4ff'),(1,'c4f0ff')],(2,0):[(0,'4038a8'),(.30,'a848b8'),(.55,'ff7080'),(.80,'ffb858'),(1,'ffe890')],(3,0):[(0,'0c78f4'),(.6,'60c4ff'),(1,'d4f6ff')],(5,0):[(0,'1c84f0'),(.55,'78c4ff'),(1,'dcf4ff')]}); b=SK[t,n]
    rgb=lambda c:[int(c[i:i+2],16) for i in(0,2,4)]; y=np.clip((np.arange(H_)/HZ-.30)/.70,0,1); c=np.stack([np.interp(y,[q[0] for q in b],[rgb(q[1])[i] for q in b]) for i in range(3)],-1); o=np.repeat(c[:,None],W_,1)
    cl=BN.cloudset(2 if n else 1 if t==2 else 0); r=np.random.RandomState(t*7+n); L=[]
    for i in range(15): e=8+34*r.rand()**1.3; s=.28+.95*(e/42); L.append((e,(i*W_/15+r.rand()*150)%W_,s,r.randint(3),r.rand()<.5))
    for e,x,s,k,m in sorted(L):
        q=cl[k*168:k*168+168]; q=q[:,::-1] if m else q; w,h=int(512*s*1.25),int(168*s*1.25); q=np.concatenate([q[...,:3],q[...,3:]],-1); q=np.asarray(Image.fromarray(np.uint8(np.clip(q,0,255))).resize((w,h),Image.LANCZOS),float); f=np.clip((e-4)/16,0,1)*.45+.5; q[...,3]*=f*(.8 if n else 1); cover(o,q,int(x),int(HZ-e/90*H_-h/2))
    hz=np.array(rgb(b[-1][1]),float)
    # sun side to the left as on the whole picture; every second piece is turned over, so that nothing is seen twice side by side
    for l,sc,base,haze,off,ph in(('far',.60 if t!=2 else .66,{1:.66,2:.80,3:.44,5:.66}[t],.24 if not n else .12,0,0),('mid',.42 if t!=2 else .5,{1:.68,2:.86,3:.46,5:.70}[t],.10 if not n else .05,0,300)):
        q=art(f'{l}{t}{n}'); a=q[...,3:]; c=painted(np.concatenate([q[...,:3]*(a/255),a],-1),3 if l=='mid' else 4,.7); a=c[...,3:]; c=np.where(a>4,c[...,:3]/np.maximum(a/255,.02),q[...,:3]); c=c if n else grade(c,1.08,1.04); k=max(2,2*round(W_/(2048*sc)/2)); w=W_//k; h=int(1024*w/2048); c=c*(1-haze)+hz*haze
        low=np.clip((np.arange(1024)/1024-base)/.12,0,1)[:,None,None]; c=c*(1-low*.35)+hz*low*.35; q=np.asarray(Image.fromarray(np.uint8(np.clip(np.concatenate([c,a],-1),0,255))).resize((w,h),Image.LANCZOS),float); y=int(HZ-h*base)+off
        for i in range(k): cover(o,q[:,::-1] if i%2 else q,i*w+ph,y)
        end=y+h
        if end<H_: o[end:]=o[end-1:end]
    f=np.clip((np.arange(H_)-HZ-20)/260,0,1)[:,None,None]; fg=np.array(rgb({(1,0):'c4e4f4',(1,1):'2c4070',(2,0):'f0b4b4',(2,1):'3c2c5c',(3,0):'cceafa',(3,1):'24406c',(5,0):'e4eefc',(5,1):'3c5080'}[t,n]),float); o=o*(1-f*.75)+fg*f*.75
    phone.tex(f'{R}sky{t}{"n" if n else ""}.tx',np.clip(o,0,255),1024,512,'etc1',threads=2); return t,n
# ------------------------------------------------------------------ courses
def shape(n): return B.cached('shape_'+n,B.key3(n) if n in B.parts()[0] else B.stamp(*[q for q in B.TOOLS if not q.endswith('scene3.py')]),lambda n:B.model_(n)[4],n)
def prepare(MT):
    """the 3DS version's builder, told to write for the phones, finer"""
    B.R=R; B.O=OUT; B.CK=phone.CKP; B.SIZE={m:size(c) if m!='mist' else (64,64) for m,c in MT.items()}; B.TINY={}
    for m,c in MT.items(): h,w=c.shape[:2]; f=min(8,h//8,w//8); B.TINY[m]=c[...,:3].reshape(h//f,f,w//f,f,3).mean((1,3))
    ts,sub=hd.TS,hd.SUB; hd.TS,hd.SUB=TS0,SUB0
    from concurrent.futures import ProcessPoolExecutor as PP      # (says so when a helper dies)
    with PP(4) as p: B.SHAPE=dict(zip(B.SC,p.map(shape,B.SC)))
    hd.TS,hd.SUB=ts,sub
    B.assets.tex=lambda p,c,w=None,h=None,fmt=None,mip=True,**k:phone.tex(p,c,w,h,fmt,mip); s=inspect.getsource(B.course)
    for a,b in(('W,Hh=270,140','W,Hh=1024,512'),('SS=3','SS=2'),('w.bake(occ,lamps=lamps)','w.bake(occ,want=WANT,pages=3,rays=RAYS,lamps=lamps)'),("(int((ox-25/k)*4096),int((oz-50/k)*4096),int(k/1.25*4096))","(int(ox*4096),int(oz*4096),int(k*4096))"),("c=panel3.course(COL[i],np.clip(im*1.08+6,0,255),a); panel3.save(f'{R}s{i}.tx',c)","chart(i,np.clip(im*1.08+6,0,255),a)"),('+stamp(H+',"+b'%d %d'%(int(WANT*10),RAYS)+stamp(H+")): assert s.count(a)==1,a; s=s.replace(a,b)
    B.WANT=float(os.environ.get('WANT','9')); B.RAYS=int(os.environ.get('RAYS','56')); B.chart=chart; exec(s,B.__dict__)
def chart(i,im,a):
    """the place from above, with a pale edge"""
    d=edt(a>.5)-edt(a<=.5); e=np.clip(d+5,0,1); s=np.clip(gf(a,9)*1.3,0,1); al=np.maximum(e,.35*np.roll(s,5,0)*(1-a)); c=np.where((a>.02)[...,None],im,0); j=edt(a<=.02,return_distances=False,return_indices=True); c=im[j[0],j[1]]; k=np.clip(d/1.5,0,1)[...,None]; c=(c*k+np.array([255,252,240.])*(1-k)); c=np.where((e>.5)[...,None],c,np.array([40,48,90.])); phone.tex(f'{R}s{i}.tx',np.concatenate([c,al[...,None]*255],-1),256,128,'rgba4',mip=True)
def names(): return B.ITEMS+B.CAST+B.SC
def rest(i):
    if i==0: hud_()
    if i==1: phone.tex(R+'fx.tx',panel3.sparks(),64,64,'rgba')
    if i==2: phone.tex(R+'logo.tx',panel3.logo(('SHAGGY','CAT 3D')),256,128,'rgba')
    if i==3: [phone.tex(f'{R}{n}.tx',c,64,64,'rgba') for n,c in sky3.bodies()]
    if i==4: ph=Image.open(phone.D3+'/../../shaggycat-advance/tools/cat.jpg').convert('RGB'); w,h=ph.size; q=min(w/4,h/3); ph=ph.crop((int(w/2-2*q),int(h/2-1.5*q),int(w/2+2*q),int(h/2+1.5*q))).resize((1024,512),Image.LANCZOS); phone.tex(R+'photo.tx',np.asarray(ph,float),256,192)
def hud_(): import hudp; hudp.font(R+'font.tx',OUT+'/gen/ui_gen.h'); hudp.icons(R+'icons.tx'); hudp.buttons(R+'buttons.tx')
def lows(n):
    r=B.R; B.R=R; s=B.lows(n); B.R=r; return s
def data(A,ML):
    used=sorted({m for a in A for m in a[7]}|{'water','wood','goo'}); used=sorted(set(used)|{m+'n' for m in used if m[:3]=='win'}); t=['// made by tools/build_cat3d.py']; t.append('static const char *const MATS[]={'+','.join(f'"m_{m}.tx"' for m in used)+f'}};\n#define NMATS {len(used)}\n#define MIST {used.index("mist") if "mist" in used else 255}\n#define GOO {used.index("goo")}\n#define WATER {used.index("water")}\n#define WOOD {used.index("wood")}'); N_=B.ITEMS+B.CAST[1:]+B.SC
    t.append('enum { '+', '.join('X_'+n for n in N_)+' }; static const char *const MDL[]={'+','.join(f'"{n}"' for n in N_)+'};'); t.append('static const short SCN[6][20]={'+','.join('{'+','.join('X_'+n for n in w+[w[-1]]*(20-len(w)))+'}' for w in B.WORLD)+'};')
    o='static const struct { int ox, oz, k; unsigned char nmat, ngold, npage, water; const unsigned char mat[24]; const char *name, *gold[8]; } COURSE[9]={'
    for a in sorted(A): o+='{%d,%d,%d,%d,%d,%d,%d,{%s},"%s",{%s}},\n'%(*a[8],len(a[7]),len(a[6]),a[4],os.path.exists(f'{R}w{a[0]}.bin'),','.join(str(used.index(m)) for m in a[7]),a[1],','.join(f'"{g}"' for g in a[6]))
    t.append(o+'};'); t.append('static const unsigned char COURSET[9]={'+','.join(str(a[9]) for a in sorted(A))+'};'); t.append('static const int NEED[8]={'+','.join(map(str,courses.NEED))+'};'); t.append('static const char *const SIGNS[]={'+','.join('"'+SIGNS.get(i,s).replace('|','\\n')+'"' for i,s in enumerate(courses.SIGNS,1))+'};'); t.append(lows('cat')); phone.write(OUT+'/gen/data.h',('\n'.join(t)+'\n').encode())
    phone.write(OUT+'/gen/sin.c',('#include <stdint.h>\nextern const int16_t SIN[1024]; const int16_t SIN[1024]={'+','.join(str(round(4096*math.sin(i*2*math.pi/1024))) for i in range(1024))+'};\n').encode()); return used
if __name__=='__main__':
    t0=time.time(); os.makedirs(R,exist_ok=True); os.makedirs(OUT+'/gen',exist_ok=True); w=sys.argv[1:] or ['mats','models','courses','skies','hud','data']; say=lambda *s:print(*s,round(time.time()-t0),'s',flush=True); P=phone.CKP+'/'
    if 'mats' in w: M=mats(); pickle.dump(M,open(P+'mats_cat','wb')); say('surfaces')
    MT=pickle.load(open(P+'mats_cat','rb'))
    if 'models' in w: M=make(names(),R,4,0); [phone.write(R+'fishb.tx',b'') for _ in range(0)]; say('models')
    c=[a for a in w if a.startswith('courses')]
    if c:
        prepare(MT); only=[int(i) for i in c[0][8:].split(',') if i] or [2,1,3,4,5,6,7,0,8]
        with Pool(4) as p: A=p.map(B.course,only,1)
        D=pickle.load(open(P+'a_cat','rb')) if os.path.exists(P+'a_cat') else {}; D.update({a[0]:a for a in A}); pickle.dump(D,open(P+'a_cat','wb')); [print(*a[:6],round(a[10]),'s') for a in sorted(A)]; say('courses')
    if ('mats' in w or c) and os.path.exists(P+'a_cat'):
        D=pickle.load(open(P+'a_cat','rb')); used=sorted({m for a in D.values() for m in a[7]}|{'water','wood','goo'}); used+=[m+'n' for m in used if m[:3]=='win']
        with Pool(4) as p: p.map(matjob,[(m,MT[m]) for m in used],1)
        say(len(used),'surfaces written')
    if 'skies' in w:
        with Pool(2) as p: p.map(land,[(t,n) for t in(1,2,3,5) for n in(0,1)],1)
        say('skies')
    if 'hud' in w:
        with Pool(4) as p: p.map(rest,range(5),1)
        f=phone.CKP; q=B.cached('p_fish',open(f+'/p_fish.pkl','rb') and pickle.load(open(f+'/p_fish.pkl','rb'))[0],None); z=specks(q[1].astype(float)); phone.tex(R+'fishb.tx',z[...,[2,1,0]+([3] if (z[...,3]<250).any() else [])],*q[2]); say('letters')
    if 'data' in w: data(list(pickle.load(open(P+'a_cat','rb')).values()),None); say('data')
    print('done',round(time.time()-t0),'s',sum(os.path.getsize(R+f) for f in os.listdir(R))>>20,'MB')
