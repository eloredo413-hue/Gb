"""New Shaggy Cat for the Galaxy S3: art, models, letters -> new/assets, new/gen: python3 tools/build_new.py [models] [pics] [hud] [data]"""
import models as ML_
from models import *
import new3,mats3,panel3,sky3,island as IL
from PIL import Image
from scipy.ndimage import uniform_filter as uf,gaussian_filter as gf,distance_transform_edt as edt
ART=HB=os.path.dirname(os.path.abspath(__file__))+'/../art/'; OUT=os.path.dirname(os.path.abspath(__file__))+'/../new'; R=OUT+'/assets/'
def art(n): return np.asarray(Image.open(f'{ART}{n}.webp').convert('RGBA'),float)
def painted(c,r=4,al=.85):
    """like strokes of a brush: every dot takes the mean of the calmest of the four fields round it. goes on at both sides"""
    p=np.pad(c,((r*2,r*2),(r*2,r*2),(0,0)),'wrap'); p[:r*2]=p[r*2:r*2+1]; p[-r*2:]=p[-r*2-1:-r*2]; k=r+1; m=uf(p,(k,k,0)); v=uf(p*p,(k,k,0)).sum(-1)-(m*m).sum(-1); o=(k-1)//2+(k-1)%2; best=None
    for a in(-o,o):
        for b in(-o,o):
            M=np.roll(m,(a,b),(0,1)); V=np.roll(v,(a,b),(0,1))
            if best is None: best,B_=V.copy(),M.copy()
            else: q=V<best; best[q]=V[q]; B_[q]=M[q]
    return c*(1-al)+B_[r*2:-r*2,r*2:-r*2]*al
def grade(c,sat=1.12,con=1.10,mid=118.):
    """clear, strong colours by day"""
    l=c@np.array([.30,.59,.11]); c=l[...,None]+(c-l[...,None])*sat; return np.clip((c-mid)*con+mid,0,255)
def layer(j):
    l,t,n=j; q=art(f'{l}{t}{n}'); a=q[...,3:]; c=q[...,:3]
    if l!='near' and t not in(0,): r=dict(far=5,mid=3)[l]; w=painted(np.concatenate([c*(a/255),a],-1),r); a=w[...,3:]; c=np.where(a>4,w[...,:3]/np.maximum(a/255,.02),c)
    if not n: c=grade(c)
    i=edt(a[...,0]<=8,return_distances=False,return_indices=True); c=c[i[0],i[1]]; a=np.clip((a-6)*255/243,0,255); m=a[...,0]; rows=np.where((m>6).any(1))[0]; full=np.where((m<249).any(1))[0]; top=int(rows[0]) if len(rows) else 0; solid=int(full[-1])+1 if len(full) else 0; k=q.shape[0]/256
    phone.tex(f'{R}{l}{t}{n}.tx',np.concatenate([np.clip(c,0,255),a],-1),512,256,'etc1a' if solid>0 else 'etc1',mip=False,threads=1); return (l,t,n),max(0,int(top/k)-1),min(256,int(-(-solid//k))+1) if solid else 0
def tops(t):
    lip=art(f'lip{t}'); c=N.tops(t); c=np.asarray(Image.fromarray(np.uint8(c)).resize((512,512),Image.LANCZOS),float); m=lip[84:120][lip[84:120][...,3]>220][:,:3].mean(0); 
    if t in(1,): c=c*(m*1.10/c.mean((0,1)))
    if t==5: l=c.mean(-1,keepdims=True); c=232+(c-l)*.9+(l-l.mean())*.45+np.array([-6,2,12.])
    return grade(np.clip(c,0,255),1.08,1.04)
def ground(t):
    f=lambda c:grade(c,1.10,1.08); phone.tex(f'{R}fill{t}.tx',f(art(f'fill{t}')[...,:3]),64,64); l=art(f'lip{t}'); i=edt(l[...,3]<=8,return_distances=False,return_indices=True); phone.tex(f'{R}lip{t}.tx',np.concatenate([f(l[i[0],i[1],:3]),l[...,3:]],-1),64,32,'rgba' if t!=0 else 'rgba'); phone.tex(f'{R}top{t}.tx',tops(t),64,64)
    even=lambda c:c*(c.mean((0,1))/gf(c,(20,20,0),mode='wrap')); phone.tex(f'{R}brick{t}.tx',f(np.concatenate([even(art(f'brick{t}{k}')[...,:3]) for k in(0,1)])),16,32); phone.tex(f'{R}plank{t}.tx',f(np.asarray(Image.open(ART+f'plank{t}.webp').convert('RGB'),float)[:,:512]),64,8)
def clean(q):
    """the ground of the map is black where a thing stands on it: there it takes what lies round it"""
    from scipy.ndimage import binary_dilation as bd,binary_opening as bo
    m=(q[...,:3].max(-1)<34)&(q[...,3]>200); m=bd(bo(m,iterations=2),iterations=7); i=edt(m,return_distances=False,return_indices=True); c=q[i[0],i[1],:3]; w=gf(m.astype(float),4)[...,None]; s=gf(c,(9,9,0)); q=q.copy(); q[...,:3]=np.where(m[...,None],s,q[...,:3]*(1-w)+s*w if 0 else q[...,:3]); return q
def rest(i):
    if i==0 and os.path.exists(ART+'map.webp'): q=art('map'); q=clean(q); a=q[...,3:]; j=edt(a[...,0]<=8,return_distances=False,return_indices=True); phone.tex(R+'map.tx',np.concatenate([q[j[0],j[1],:3],a],-1),512,256,'etc1a')
    if i==1: phone.tex(R+'hall.tx',grade(art('hall')[...,:3],1.08,1.08),512,256,mip=False)
    if i==2: phone.tex(R+'fx.tx',panel3.sparks(),64,64,'rgba'); phone.tex(R+'face.tx',N.face(),64,64,'rgba'); phone.tex(R+'sea.tx',N.sea(),64,64); phone.tex(R+'wave.tx',N.wave(),64,64)
    if i==3: phone.tex(R+'logo.tx',panel3.logo(('NEW SHAGGY','CAT')),256,128,'rgba4' if 0 else 'rgba')
    if i==4: [phone.tex(f'{R}{n}.tx',c,64,64,'rgba') for n,c in sky3.bodies()]
    if i==5 and os.path.exists(ART+'cloud2.webp'):
        for k,n in enumerate(('clouds','cloudl','cloudn')): phone.tex(f'{R}{n}.tx',cloudset(k),128,128,'rgba')
    if i==6: ph=Image.open(phone.D3+'/../../shaggycat-advance/tools/cat.jpg').convert('RGB'); w,h=ph.size; q=min(w/4,h/3); ph=ph.crop((int(w/2-2*q),int(h/2-1.5*q),int(w/2+2*q),int(h/2+1.5*q))).resize((1024,512),Image.LANCZOS); phone.tex(R+'photo.tx',np.asarray(ph,float),256,192)
def cloudset(k):
    """three clouds below one another; day, evening, night"""
    o=np.zeros((512,512,4))
    for i in range(3):
        q=art(f'cloud{i}'); a=q[...,3:]/255; w=painted(np.concatenate([q[...,:3]*a,q[...,3:]],-1),4,.9); a=gf(w[...,3:],(1.3,1.3,0)); c=w[...,:3]/np.maximum(w[...,3:]/255,.02); l=np.clip((c@np.array([.3,.59,.11])/255-.45)/.52,0,1)[...,None]; lo,hi=((np.array(x) for x in(((150,186,236),(255,255,255)),((186,96,150),(255,214,170)),((34,48,112),(120,146,214)))[k])); c=lo+(hi-lo)*l; j=edt(a[...,0]<=8,return_distances=False,return_indices=True); o[i*168:i*168+168]=np.asarray(Image.fromarray(np.uint8(np.clip(np.concatenate([c[j[0],j[1]],a],-1),0,255))).resize((512,168),Image.LANCZOS),float)
    return o
def data(M,L):
    ML=names(); M={m[0]:m for m in M}; T=['// made by tools/build_new.py','enum { '+', '.join('X_'+n for n in ML)+', NMDL }; static const char *const MDL[NMDL]={'+','.join(f'"{n}"' for n in ML)+'};']
    r=[]                                                                                             # the props: which model, how large, pressed flat to fit behind the way, where its middle lies, and how much room it takes in dots
    for w in new3.PROPS:
        q=[]
        for n,s in w: b=M[n][3]; W=(b[3]-b[0])*s; d=(b[5]-b[2])*s; k=min(1.,2.05/d); q.append(f'{{X_{n},{round(s*4096)},{round(k*4096)},{round((-.66-b[5]*s*k)*4096)},{round(-(b[0]+b[3])/2*s*4096)},{round(W*16)},{round(b[4]*s*16)}}}')
        r.append('{'+','.join(q)+'}')
    T.append('static const struct { short m, s, flat, z, x, w, h; } PROPS[6][9]={'+','.join(r)+'};')
    SK=dict(N.SKYS); SK.update({(1,0):[(0,'0c6cf0'),(.42,'3ca4ff'),(1,'c4f0ff')],(2,0):[(0,'4038a8'),(.30,'a848b8'),(.55,'ff7080'),(.80,'ffb858'),(1,'ffe890')],(3,0):[(0,'0c78f4'),(.6,'60c4ff'),(1,'d4f6ff')],(5,0):[(0,'1c84f0'),(.55,'78c4ff'),(1,'dcf4ff')]}); T.append('typedef struct { float t; unsigned c; } Band; static const Band SKY[6][2][5]={'+','.join('{'+','.join('{'+','.join(f'{{{a:.3f}f,0x{c}}}' for a,c in (SK[t,n]+[(2,SK[t,n][-1][1])]*5)[:5])+'}' if (t,n) in SK and t not in(0,4) else '{{0,0}}' for n in(0,1))+'}' for t in range(6))+'};')
    D={k:(a,b) for k,a,b in L}; T.append('static const unsigned short LAY[3][6][2][2]={'+','.join('{'+','.join('{'+','.join('{%d,%d}'%D[l,t,n] for n in(0,1))+'}' for t in range(6))+'}' for l in('far','mid','near'))+'};      // from which row (of 256) there is something, and from which nothing can be seen through')
    rd,at=IL.road(); T.append(f'#define NROAD {len(rd)}\nstatic const short ROAD[]={{'+','.join(f'{int(a*16)},{int(b*16)}' for a,b in rd)+'}; static const unsigned short NODEAT[13]={'+','.join(map(str,at))+'};')
    PL=sorted(N.PLACES,key=lambda q:-q[2]); T.append('static const struct { short x, y, s, yaw; short k; char up; } MAPT[]={'+','.join(f'{{{round(x*16)},{round(y*16)},{round(s*4096)},{round(a/360*32768)},X_{N.named(n.rstrip("+"))},{int(n[-1]=="+")}}}' for n,x,y,s,a in PL)+f'}};      // x and y in dots * 16\n#define NMAPT {len(PL)}'); T.append('static const unsigned char ONMAP[]={'+','.join(f'X_{N.named(n)}' for n in N.MAPS)+'};')
    phone.write(OUT+'/gen/data.h',('\n'.join(T)+'\n').encode())
if __name__=='__main__':
    t0=time.time(); os.makedirs(R,exist_ok=True); os.makedirs(OUT+'/gen',exist_ok=True); w=sys.argv[1:] or ['models','pics','hud','data']; say=lambda s:print(s,round(time.time()-t0),'s',flush=True)
    if 'models' in w: M=make(names(),R,4,1); pickle.dump(M,open(phone.CKP+'/m_new','wb')); say('models')
    if 'pics' in w:
        OLD={k:(a,b) for k,a,b in pickle.load(open(phone.CKP+'/l_new','rb')) if os.path.exists(R+f'{k[0]}{k[1]}{k[2]}.tx') and os.path.getmtime(R+f'{k[0]}{k[1]}{k[2]}.tx')>max(os.path.getmtime(f'{ART}{k[0]}{k[1]}{k[2]}.webp'),os.path.getmtime(__file__) if 'all' in w else 0)} if os.path.exists(phone.CKP+'/l_new') else {}
        with Pool(4) as p: L=p.map(layer,[(l,t,n) for l in('far','mid','near') for t in range(6) for n in(0,1) if os.path.exists(f'{ART}{l}{t}{n}.webp') and (l,t,n) not in OLD],1); L+=[(k,a,b) for k,(a,b) in OLD.items()]; pickle.dump(L,open(phone.CKP+'/l_new','wb')); say('layers'); p.map(ground,range(7),1); p.map(rest,range(7),1); say('pictures')
    if 'hud' in w: import hudp; hudp.font(R+'font.tx',OUT+'/gen/ui_gen.h'); hudp.icons(R+'icons.tx'); hudp.buttons(R+'buttons.tx'); say('letters')
    if 'data' in w:
        L=pickle.load(open(phone.CKP+'/l_new','rb')); h={k for k,_,_ in L}; L+=[((l,t,n),0,256) for l in('far','mid','near') for t in range(6) for n in(0,1) if (l,t,n) not in h]; data(pickle.load(open(phone.CKP+'/m_new','rb')),L)
    print('done',round(time.time()-t0),'s',sum(os.path.getsize(R+f) for f in os.listdir(R))>>20,'MB')
