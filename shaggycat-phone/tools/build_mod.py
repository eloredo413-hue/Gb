"""Pictures of the modern New Shaggy Cat: python3 build_mod.py ground layers skies table     raw pictures: art2/ (from art/rtiles.py, art/real.py and art/clouds.c) -> modern/new, new/gen/modern.h. keep raw_dir ground_dir: packs fresh renders into art2/"""
import os,sys,subprocess,pickle,json
import numpy as np
from PIL import Image
import modern as MO,phone
HP=os.path.dirname(os.path.abspath(__file__)); A2=HP+'/../art2/'; R=HP+'/../modern/new/'; TB=HP+'/../build/layers.json'
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
def srgb(x): x=np.maximum(x,0); return np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def neutral(c):
    x=c.min(-1,keepdims=True); o=np.where(x<.08,x-6.25*x*x,.04); c=c-o; p=c.max(-1,keepdims=True); a=.76; d=1-a; n=1-d*d/(p+d-a); q=np.where(p>a,c*n/np.maximum(p,1e-6),c); g=1-1/(.15*(p-n)+1); return np.where(p>a,q*(1-g)+n*g,q)
def pfm(f):
    with open(f,'rb') as h: h.readline(); w,k=map(int,h.readline().split()); s=float(h.readline()); a=np.frombuffer(h.read(),'<f4' if s<0 else '>f4').reshape(k,w,3); return a[::-1] if 1 else a
def load(n): return np.asarray(Image.open(f'{A2}{n}.webp').convert('RGBA'),float)
def bleed(c):
    a=c[...,3]; i=edt(a<8,return_distances=False,return_indices=True); return np.concatenate([c[i[0],i[1],:3],c[...,3:]],-1)
ROUGH={('fill',0):.45,('fill',6):.16,('fill',2):.80,('top',2):.62,('top',5):.55,('lip',5):.5,('fill',4):.62,('top',4):.60,('fill',3):.60,('top',3):.72,('fill',5):.45}
THRU={('top',1):.45,('lip',1):.55,('top',5):.35,('lip',5):.4,('fill',5):.15}
SIZE=dict(fill=(64,64),top=(64,64),lip=(64,32),brick=(16,32),plank=(64,8))
GRADE={('fill',1):1.35,('top',1):np.array([2.25,2.05,1.5]),('lip',1):np.array([2.25,2.05,1.5])}      # sunlit grass
def ground(j):
    k,t=j; c=load(f'{k}{t}'); s=np.asarray(Image.open(f'{A2}{k}{t}n.webp').convert('RGB'),float)[...,:2]; s=(s-127.5)/127.5*2.2; g=GRADE.get((k,t),1.); q=c.copy(); q[...,:3]=np.clip(((c[...,:3]/255)**2.2*g),0,1)**(1/2.2)*255; al=(c[...,3]<250).any()
    if al: q=bleed(q)
    if k in('plank','brick') and al: a_=np.clip(c[...,3:]/255,0,1); q[...,:3]=c[...,:3]*a_+q[...,:3]*.20*(1-a_); al=False      # what shows between two boards is dark wood, never the country behind
    phone.tex(f'{R}{k}{t}.tx',q if al else q[...,:3],*SIZE[k],threads=1); MO.marked(f'{R}{k}{t}.tx',ROUGH.get((k,t),.88),THRU.get((k,t),0.)); MO.slopes(f'{R}{k}{t}.nx',s if k not in('fill','top') else s.reshape(s.shape[0]//2,2,s.shape[1]//2,2,2).mean((1,3))); return k,t
def layer(j):
    l,t,n=j; c=load(f'{l}{t}{n}'); m=c[...,3]; k=c.shape[0]/256; rows=np.where((m>6).any(1))[0]; full=np.where((m<249).any(1))[0]; top=max(0,int(rows[0]/k)-1); solid=int(full[-1])+1 if len(full) else 0; solid=min(256,int(-(-solid//k))+1) if solid else 0
    if n==0 and t in(1,3,5): g={'far':.74,'mid':.84,'near':.92}[l]; q=c[...,:3]; m_=q.mean(-1,keepdims=True); c[...,:3]=np.clip((m_+(q-m_)*(1.22 if t<5 else 1.45))/255,0,1)**g*255      # full sun on the land
    if t==2: q=c[...,:3]; mx=q.max(-1,keepdims=True); mn=q.min(-1,keepdims=True); R_,G_,B_=q[...,:1],q[...,1:2],q[...,2:]; v=np.clip((R_-G_)/(mx-mn+1e-3)*4-.35,0,1)*np.clip((B_-np.maximum(G_,R_*.93))/12,0,1); g_=(q@np.array([.3,.59,.11]))[...,None]; c[...,:3]=q*(1-.8*v)+.8*v*g_*np.array([1.03,1.,.97])      # no violet in the walls and chimneys
    if solid: c=bleed(c); MO.jpeg(f'{R}{l}{t}{n}.tx',c,512,256,91,1,.9)
    else: MO.jpeg(f'{R}{l}{t}{n}.tx',c[...,:3],512,256,91,1,.9)
    return [l,t,n,top,solid]
SK={'sky10':(0,5),'sky20':(1,3),'sky30':(4,8),'sky50':(3,6),'sky1':(2,5)}
def sky(n):
    k,s=SK[n]; b=HP+'/../build/clouds'
    if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(HP+'/art/clouds.c'): subprocess.check_call(['gcc','-O3','-ffast-math','-march=native','-fopenmp',HP+'/art/clouds.c','-o',b,'-lm'])
    f=f'{b}_{n}.pfm'; subprocess.check_call([b,f,'2048','1024',str(k),str(s)]); c=srgb(neutral(pfm(f)))*255; os.remove(f); r=np.random.RandomState(1); c=c+r.uniform(-.6,.6,c.shape[:2]+(1,)); MO.jpeg(f'{R}{n}.tx',np.clip(c,0,255),512,256,93,0,.9)
def worldmap(d):
    """the island in its sea: what lies under water takes its colour and fades into the deep; a little foam where the water ends. d: the folder with mapr.png and maph.png (art/realmap.py)"""
    Image.MAX_IMAGE_PIXELS=None; c=np.asarray(Image.open(d+'/mapr.png').convert('RGBA'),float)/255; h=np.asarray(Image.open(d+'/maph.png')); h=(h[...,0] if h.ndim==3 else h).astype(float)/(65535. if h.dtype==np.uint16 else 255.)*3-2; no=c[...,3]<.5; SEA=-.34; H,W=h.shape; r=np.random.RandomState(4)
    def fb(f,s,o=4): 
        q=0;t=0
        for k in range(o): g=np.random.RandomState(s*9+k).normal(size=(int(H/1024*f*2**k)+4,int(W/1024*f*2**k)+4)); z=np.asarray(Image.fromarray(np.float32(g)).resize((W,H),Image.BICUBIC),float); q=q+z*.55**k; t+=.55**k
        q/=t; return q/q.std()
    st=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); n=fb(26,1); n2=fb(80,2,3); h=gf(h,2.0); D=np.where(no,9.,SEA-h); w=st(D,-.015,.02)[...,None]; dd=np.clip(D,0,None)[...,None]; l=np.where(c[...,:3]<.04045,c[...,:3]/12.92,((c[...,:3]+.055)/1.055)**2.4)
    ca=np.exp(-np.abs(n2*.9+.35*np.roll(n,40,1))*3.2)[...,None]*.40*np.exp(-dd*2.2); T=np.exp(-dd*np.array([3.4,.75,.62])); u=l*T*.92*(1+ca)+np.array([.012,.235,.300])*(1-np.exp(-dd*np.array([2.,1.7,1.9]))); l=l*(1-w)+u*w; a=1-st(D,.30,1.45)
    e=D+.022*n+.012*n2; foam=np.clip(st(e,-.030,-.004)*st(e,.085,.02)*(.55+.45*st(n2,-.9,.7))+.42*np.exp(-((e-.20-.03*n)/.020)**2)*st(n2,-.3,.9),0,1)[...,None]*(1-no[...,None]); l=l*(1-foam)+np.array([.90,.95,.97])*foam; a=np.maximum(a,foam[...,0]*.9)
    o=np.concatenate([srgb(l)*255,a[...,None]*255],-1); return np.clip(o,0,255)
def table():
    L={tuple(q[:3]):q[3:] for q in json.load(open(TB))}; phone.write(HP+'/../new/gen/modern.h',('// made by tools/build_mod.py: from which row (of 256) there is something in the rows of country, and from which nothing can be seen through\nstatic const unsigned short LAYM[3][6][2][2]={'+','.join('{'+','.join('{'+','.join('{%d,%d}'%tuple(L.get((l,t,n),(0,256))) for n in(0,1))+'}' for t in range(6))+'}' for l in('far','mid','near'))+'};\n').encode())
if __name__=='__main__':
    from multiprocessing import Pool
    w=sys.argv[1:]; os.makedirs(A2,exist_ok=True); os.makedirs(R,exist_ok=True); PR=int(os.environ.get('PROCS','2'))
    if w[0]=='keep':
        for d in w[1:]:
            for f in sorted(os.listdir(d)):
                n=f[:-4]; o=f'{A2}{n}.webp'; p=f'{d}/{f}'
                if f.startswith('view') or os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p): continue
                if f.endswith('.png'): Image.open(p).save(o,quality=93,method=4,alpha_quality=95)
                elif f.endswith('.npy'): s=np.nan_to_num(np.load(p).astype(float)); s=np.uint8(np.clip(s/2.2*127.5+128,0,255)); Image.fromarray(np.dstack([s,np.full(s.shape[:2],128,np.uint8)])).save(f'{A2}{n}n.webp',quality=94,method=4)
    with Pool(PR) as p:
        if 'ground' in w: print(p.map(ground,[(k,t) for k in SIZE for t in range(7) if os.path.exists(f'{A2}{k}{t}.webp') and (not os.path.exists(f'{R}{k}{t}.nx') or os.path.getmtime(f'{R}{k}{t}.nx')<max(os.path.getmtime(f'{A2}{k}{t}.webp'),os.path.getmtime(__file__) if 'all' in w else 0))],1))
        if 'layers' in w:
            O={tuple(q[:3]):q[3:] for q in json.load(open(TB))} if os.path.exists(TB) else {}; J=[(l,t,n) for l in('far','mid','near') for t in range(6) for n in(0,1) if os.path.exists(f'{A2}{l}{t}{n}.webp') and ((l,t,n) not in O or not os.path.exists(f'{R}{l}{t}{n}.tx') or os.path.getmtime(f'{R}{l}{t}{n}.tx')<os.path.getmtime(f'{A2}{l}{t}{n}.webp'))]; O.update({tuple(q[:3]):q[3:] for q in p.map(layer,J,1)}); json.dump([[*k,*v] for k,v in O.items()],open(TB,'w')); print(J)
        if 'hall' in w: c=load('hall'); MO.jpeg(R+'hall.tx',c[...,:3],512,256,92,1,.9)
    if 'map' in w: Image.fromarray(np.uint8(worldmap(w[w.index('map')+1])+.5)).save(A2+'mapm.webp',quality=94,method=4,alpha_quality=95)
    if 'map' in w or 'maptx' in w: MO.jpeg(R+'map.tx',bleed(load('mapm')),512,256,92,1,.92)
    if 'skies' in w: [sky(n) for n in SK]
    if 'table' in w or 'layers' in w: table()
