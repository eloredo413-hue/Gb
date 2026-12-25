"""What the modern versions add to the files of the phones: what every surface is made of, how long its hairs are, slopes, JPEG pictures, finer surfaces. python3 modern.py models out_dir [names] | detail out_file"""
import phone,os,sys,time,struct,ctypes,subprocess,hashlib,io,pickle
os.environ['CATSS']='2'
import hd; hd.TS=8; hd.SUB=3; hd.EDGE=12
import numpy as np
from PIL import Image
from phone import half,write
import colorsys
CK=phone.CKP+'/modern'; os.makedirs(CK,exist_ok=True)
PAINT,FUR,WET,WOOD,STONE,METAL,CLOTH,LEAF,GLASS,GOLD,SNOW,SKIN,ENAMEL,FOOD,GLOW,YARN=range(16)
def _eac():
    so=phone.HP+'/../build/eac.so'; c=phone.HP+'/eac.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): t=so+str(os.getpid()); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC',c,'-o',t,'-lpthread']); os.replace(t,so)
    return ctypes.CDLL(so)
def eac(a,threads=1): a=np.ascontiguousarray(a,np.uint8); h,w,n=a.shape; o=np.zeros(((h+3)//4)*((w+3)//4)*8*n,np.uint8); _eac().eac(ctypes.c_void_p(a.ctypes.data),ctypes.c_void_p(o.ctypes.data),w,h,n,threads); return o.tobytes()
def slopes(path,s,threads=1):
    """s: height x width x 2, the slopes to the right and up, about -1..1"""
    H,W=s.shape[:2]; q=np.asarray(s,float)[::-1]; key=hashlib.sha1(np.float32(q).tobytes()+b'n1').hexdigest(); cp=f'{CK}/{key}.n'
    if not os.path.exists(cp):
        L=[]
        while True:
            l=np.sqrt(1+(q**2).sum(-1,keepdims=True)); L.append(eac(np.clip((q/l*.5+.5)*255+.5,0,255),threads))
            if max(q.shape[:2])==1: break
            q=half(q)
        t=cp+str(os.getpid()); open(t,'wb').write(struct.pack('<I',len(L))+b''.join(L)); os.replace(t,cp)
    b=open(cp,'rb').read(); return write(path,struct.pack('<8H',W//4,H//4,W,H,7,struct.unpack('<I',b[:4])[0]-1,0,0)+b[4:])
def jpeg(path,c,w,h,q=90,mip=1,rough=.8,thru=0.,qa=88):
    """a large picture; its clearness is a second, grey one"""
    c=np.uint8(np.clip(np.asarray(c,float)+.5,0,255))[::-1]; al=c.shape[2]==4 and c[...,3].min()<250; e=lambda a,q:(lambda f:(Image.fromarray(np.ascontiguousarray(a)).save(f,'JPEG',quality=q,subsampling=0 if q>91 else 2,optimize=True),f.getvalue())[1])(io.BytesIO())
    a=e(c[...,:3],q); b=e(c[...,3],qa) if al else b''; return write(path,struct.pack('<8H',w,h,c.shape[1],c.shape[0],8,mip,int(al),int(rough*255)|int(thru*255)<<8)+struct.pack('<I',len(a))+a+b)
def marked(path,rough,thru=0.): b=bytearray(open(path,'rb').read()); b[14:16]=struct.pack('<H',int(rough*255)|int(thru*255)<<8); write(path,bytes(b))
# ------------------------------------------------------------------ of what things are made
OWN=('sunflower','tulips')      # flowers of our own: flora.py
HAIRY={'cat','king','mouse','dog','bat','spider','crow'}
WOODY={'basket','crate','boxq','post','lift3','table','shelf','clock','barrel','rack','chest','sled','tank','door3','cask','bigtable','boat','boat0','boat1','log3','fence','birdhouse3','bollard','pillar','sofa','stool','doorin','doorout','turned','OAK','NUT'}
METALLY={'coil','spring','tuna','antenna','dish','acunit','pipes','anchor','lamppost','torchpost','torch3','lantern','robo','node0','node1','node2','node3','spikes','stove','fridge','bell'}
STONY={'chimney','castle','house0','house1','house2','house3','house4','tower','igloo','rocks','rock','boulder','light','cottage','cottage2','shack','cabin','peak0','peak1','peak2','jar','crumb3'}
WINDOWS={'cottage','cottage2','shack','cabin','house0','house1','house2','house3','house4','skylight'}
LEAFY={'tree','treeg','treeo','treep','bush','bushp','bushy','sunflower','tulips','plant','pine','palm','leaf','frond','sprig','sprigs','petals','tuft'}
CLOTHY={'sofa','cattree','cloth3','cloth4','cush','umbrella','washing','nets','bigsofa','bigchair','mat','flag'}
def of(n,part,bone,c,P):
    k,f=of_(n,part,bone,c,P); return k,(np.ones(P.shape[:-1]) if k==GLASS and not(n=='cat' and part!='main') else f)
def of_(n,part,bone,c,P):
    """(material, how long the hairs are at every corner)"""
    h,s,v=colorsys.rgb_to_hsv(*np.clip(c,0,1)); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; r=np.ptp(P.reshape(-1,3),axis=0).max(); gold=.102<h<.17 and s>.45 and v>.5; pink=(h>.88 or h<.045) and s>.22 and v>.6; O=np.zeros(P.shape[:-1])
    y0,y1=y.min(),y.max(); e=np.sort(np.ptp(P.reshape(-1,3),axis=0))
    if n=='lamppost' and y0>2.75 and y1<3.22 and v>.85 and s>.2 or n=='lamp' and y0>2.4 and v>.9 and s<.5 and r>.2 or n=='light' and y0>5.4 and y1<6.3 and v>.8 and .08<h<.18 and r>.6 or n=='tv' and .5<h<.62 and s>.25 and y0>1.2 and e[0]<.12 or n in('aquarium','lantern') and v>.6 and (.45<h<.62 if n=='aquarium' else .08<h<.17 and s>.25) and r>.3: return GLOW,O+1      # lamps and screens
    if n in WINDOWS and e[0]<.06 and .42<e[1]<1.05 and (e[2]-e[1])/e[2]<.25 and y0>1. and v>.8 and (.48<h<.62 and .1<s<.45 or .05<h<.15 and s>.4 and v>.9): return GLOW,O+.5      # windows: glass by day, lit when it is dark
    if n in('mouse','king') and v>.8 and s<.24 and np.sort(np.ptp(P.reshape(-1,3),axis=0))[1]<(.12 if n=='mouse' else .10): return ENAMEL,O                    # whiskers, eyelights
    if n=='king' and bone=='head' and v>.8 and s<.24: return ENAMEL,O                # whiskers, teeth
    if n in HAIRY:
        if part not in('main',):
            if n=='cat' and part not in('whisk','tongue'): q=P-np.array([0,1.04,.42]); e=np.hypot((np.abs(q[...,0])-.165)/.115,(q[...,1]-.030)/.120); return GLASS,np.clip((1.06-e)*7,0,1)*(part!='shut')      # wet inside the eye, dull round it
            return (SKIN if 'tong' in part or pink and part!='whisk' else GLASS if part!='whisk' else FUR),O+(part!='whisk')
        if n=='cat':
            if r<.14: return (ENAMEL if v>.8 and s<.2 else SKIN),O                     # nose, claws
            if bone.startswith('ear') or 'ear' in bone: return FUR,np.where(P[...,2]>.40,.30,.42)*np.clip((1.545-y)*9,.15,1)
            if bone=='head':
                q=P-np.array([0,1.04,.42]); X,Y,Z=np.abs(q[...,0]),q[...,1],q[...,2]; e=np.hypot((X-.165)/.115,(Y-.030)/.120)+9*(Z<.1); front=np.clip(Z*4,0,1); f=.62-.30*front; f=np.minimum(f,np.clip((e-1.0)*.9,0,1)+.0); m=np.hypot((X-.05)/.12,(Y+.15)/.06); f=np.minimum(f,np.where(Z>.2,np.clip((m-.8)*.35,.05,1),1)); f=np.maximum(f,np.clip((X-.28)*5,0,1)*np.clip((.12-Y)*5,0,1)*.95); return FUR,f
            if bone.startswith('t'): return FUR,np.clip(.72+.35*np.clip((y-.7)*2,0,1),0,1)*np.clip((np.hypot(np.hypot(x,y-1.375),z+.660)-.0)*9,.2,1)
            if y.max()<.17: return FUR,np.full(P.shape[:-1],.24)                         # toes
            if bone in('chest','hip') and r<.75: return FUR,np.clip((y-.05)*2.0,.24,.62)
            return FUR,np.clip(.62+.5*np.clip((z-.28)*3,0,1)-.0*y,0,1)
        if n=='king':
            if gold: return GOLD,O
            if (h>.93 or h<.03) and s>.6 or .70<h<.92 and s>.4: return CLOTH,O
            if r<.16 or pink: return (ENAMEL if v>.75 and s<.3 else SKIN),O
            return FUR,np.full(P.shape[:-1],.75 if r>.5 else .4)
        if r<.12 or pink: return (GLASS if v<.35 or r<.16 and s<.25 else SKIN),O
        if n=='crow' and gold: return ENAMEL,O
        if n=='dog' and s>.7 and (h<.04 or h>.55): return CLOTH,O
        if n=='mouse' and bone=='head': e=np.sqrt(((x-.112)/.062)**2+((y-.445)/.080)**2+((P[...,2]-.40)/.09)**2); return FUR,.62*np.clip((e-1.05)*1.6,0,1)*np.clip((.60-P[...,2])*6,.1,1)
        return FUR,np.full(P.shape[:-1],.8 if r>.4 else .4)
    if n in('frog','fish','gold','puffer','whale'): return (GOLD if n=='gold' else WET if r>.12 else GLASS),O
    if n=='crab': return (ENAMEL if r>.12 else GLASS),O
    if n=='yarn': return YARN,O
    if n=='cheese' or n=='milk' and v>.9: return (FOOD if n=='cheese' else ENAMEL),O
    if n in OWN: return (WOOD if .02<h<.13 and .25<s<.95 and y.max()<.45 else SKIN),O
    if n in('snowman','igloo'): return (SNOW if v>.8 and s<.25 else CLOTH if s>.5 else PAINT),O
    if n in('crystals','shardp','shardt','shardv'): return GLASS,O
    if gold and n not in LEAFY|WOODY|STONY|{'carton','carton3','cartonc'}: return GOLD,O
    if v>.85 and s<.14 and n in LEAFY|STONY: return (SNOW if n in('pine','cabin','peak0','peak1','peak2') else PAINT),O
    if n in LEAFY or (.2<h<.45 and s>.35 and n not in METALLY): return (WOOD if h<.12 and s>.3 and v<.8 else LEAF),O
    if n in WOODY and .02<h<.13 and s>.25: return WOOD,O
    if n in CLOTHY: return (WOOD if .02<h<.12 and s>.4 and v<.65 else CLOTH),O
    if n in METALLY and s<.35: return METAL,O
    if n in STONY: return (WOOD if .03<h<.11 and s>.45 and v<.62 else STONE if s<.5 else PAINT),O
    if .03<h<.11 and .35<s and v<.75: return WOOD,O
    return PAINT,O
REAL=of; hd.REAL=of
import assets; assets.CK=CK
import build_3d as B, build_new3 as N, cast3; B.CK=N.CK=CK
_r=cast3.rgb
def coats():
    """his coat as real black fur has it: nearly black, with cool light on it; what is painted here is only colour, for the light does all the shading"""
    C=cast3; C.F0,C.F1,C.F2,C.F3=_r('0c0c10'),_r('17171c'),_r('2a2a31'),_r('43434d'); C.PK,C.PK2=_r('d6b0aa'),_r('a87672')
    def black(P,N,A,B,nu=30,nv=7,k=1.,flow=1):
        v=B if flow>0 else 1-B; f=(.62*C.pelt(A,v,max(6,nu*.45),nv*.55,11)+.80*C.pelt(A,v,nu,nv,1))*k; return np.clip(C.mix(C.mix(np.broadcast_to(C.F1,P.shape),C.F3,np.clip(f-.05,0,1)*.7),C.F0*.7,np.clip(-f,0,1)*.7),0,1)
    def white(P,N,A,B,nu=26,nv=6,k=1.): return C.over(np.broadcast_to(_r('f6f3ee'),P.shape),C.strokes(A,B,nu,nv,.82,3)*.35*k,_r('dcd8d4'))
    C.black,C.white=black,white; w0=C.whiskers; C.whiskers=lambda m,x,y,z,b,n=3,l=.34,c='f4f4ff',w=.0055,dz=-.10:w0(m,x,y,z,b,n,l,'fbfaf6',w*.42,dz)
coats()
def model_(n):
    import flora; hd.NAME=n; f=getattr(flora,n) if n in OWN else B.fn(n)
    for s in([(256,256)] if n in('cat','king') else [(64,64),(128,64),(128,128),(128,256),(256,256)]):
        try: at,ms=hd.build([f],*s); break
        except ValueError: continue
    m=ms[0]; b=m.pack(); return b,np.uint8(np.clip(hd.picture(at),0,255)),s,m.levels,np.float16(getattr(at,'slope',np.zeros(at.img.shape[:2]+(2,))))
def natural(p,n):
    """paint as it is outdoors: less sweet"""
    c=p[...,:3]/255.; l=(c@np.array([.3,.59,.11]))[...,None]; k=1. if n in('cat',) else .84
    if n=='gold': y=np.clip((c[...,:1]-c[...,2:])*9-.15,0,1); c=c*(1-y)+y*np.stack([.55+.45*l[...,0]**.6,.98*l[...,0]**.95*.765,.55*l[...,0]**2.2*.45],-1)        # real gold is warm, not green
    if n=='crow': c=c*.45+.55*l*np.array([.50,.60,1.05])            # a crow: nearly black, blue where the light catches it
    VIO=dict(tower=(.34,1.30,.88,.70),skylight=(.75,1.02,1.,.96),lamppost=(.75,.67,.75,.88),pillar=(.75,1.10,1.02,.90),torchpost=(.75,1.10,1.02,.90),bollard=(.75,.82,.86,.90),chimney=(.75,1.05,1.,.93),acunit=(.75,.98,1.,1.),dish=(.75,.98,1.,1.),sled=(.5,1.,1.,1.),spikes=(.75,.96,1.,1.04))
    if n in VIO: t,*k_=VIO[n]; q=np.clip((c[...,2:]-c[...,:1])*9,0,1)*np.clip((c[...,2:]-c[...,1:2])*14,0,1)*np.clip((t-(c.max(-1,keepdims=True)-c.min(-1,keepdims=True))/(c.max(-1,keepdims=True)+1e-3))*12+.4,0,1); c=c*(1-q)+q*l*np.array(k_)      # brick, stone and iron in their own colours, not violet
    c=l+(c-l)*k; c=c**1.08*.95; return np.concatenate([np.clip(c*255,0,255),p[...,3:]],-1)
def model(a):
    from models import specks
    n,R=a; key=(N.key(n) if N.own(n) else B.key3(n) if n in B.parts()[0] else B.stamp(*[q for q in B.TOOLS if not q.endswith('scene3.py')]))+f'{hd.TS}{hd.SUB}'+hashlib.sha1(open(__file__,'rb').read().split(b'# ---- end of rules')[0]).hexdigest()[:8]+(hashlib.sha1(open(os.path.dirname(os.path.abspath(__file__))+'/flora.py','rb').read()).hexdigest()[:8] if n in OWN else '')
    b,p,s,levels,sl=B.cached('m_'+n,key,model_,n); z=specks(p.astype(float)); z=natural(z,n); a=(p[...,3]<250).any(); write(f'{CK}/{n}.raw',b); import rounder; rounder.rounded(f'{CK}/{n}.raw',f'{R}/{n}.mdl'); phone.tex(f'{R}/{n}.tx',z if a else z[...,:3],*s); q=np.float64(sl); q=half(q) if q.shape[0]>1024 else q; slopes(f'{R}/{n}.nx',q); return n,levels,len(b)
# ---- end of rules
def detail(path):
    """eight fine surfaces, 256 dots square, that repeat: worn paint, skin, wood, stone, brushed metal, cloth, leaf, wool. slope x, slope y, height, roughness"""
    from scipy.ndimage import gaussian_filter as gf
    n=256; r=np.random.RandomState(5); fr=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n)))+1e-6
    def fb(p,sx=1.,sy=1.,s=0): f=np.hypot(np.fft.fftfreq(n)[None]*sx,np.fft.fftfreq(n)[:,None]*sy)+2e-3; q=np.fft.ifft2(np.fft.fft2(np.random.RandomState(s).normal(size=(n,n)))*f**-p).real; q=(q-q.mean())/q.std(); return q
    U,V=np.meshgrid(np.arange(n)/n,np.arange(n)/n); cells=lambda k,s:(lambda P:(lambda D:(np.sort(D,0)[0],np.sort(D,0)[1]))(np.stack([np.hypot((U-x+.5)%1-.5,(V-y+.5)%1-.5) for x,y in P])))(np.random.RandomState(s).uniform(0,1,(k,2)))
    L=[]; sm=lambda a,k=1.:gf(a,k,mode='wrap')
    h=fb(1.6,s=1)*.3+np.where(fb(1.2,s=2)>1.9,-.8,0); L.append((sm(h),.35))
    d1,d2=cells(700,3); h=np.clip((d2-d1)*n/5,0,1)**.6; L.append((sm(h,.8)*1.2,.9))
    w=fb(1.5,.10,1.6,4); h=np.sin(w*3.+V*2*np.pi*14)*.5+fb(1.,.05,2.,5)*.5; L.append((sm(h,.7),.9))
    h=fb(1.45,s=6)*.6+np.minimum(fb(1.1,s=7),0)*.4; L.append((sm(h,.6),1.4))
    h=fb(.6,.02,1.6,8)*.5+fb(1.5,s=9)*.3; L.append((sm(h,.5),.3))
    k=32; a=np.sin(U*2*np.pi*k); b=np.sin(V*2*np.pi*k); o=((np.floor(U*k*2)+np.floor(V*k*2))%2); h=np.where(o>0,np.abs(a),np.abs(b))+fb(.8,s=10)*.18; L.append((sm(h,.9),1.1))
    d1,d2=cells(60,11); h=np.clip((d2-d1)*n/3.,0,1)*.8-.6*np.exp(-((d2-d1)*n/1.6)**2)+fb(1.3,s=12)*.25; L.append((sm(h,1.),.8))
    h=np.zeros((n,n)); 
    for q,(kx,ky,am) in enumerate(((9,40,1.),(14,37,.8),(5,43,.7),(-7,41,.9),(-12,36,.7))): h=np.maximum(h,np.abs(np.sin(np.pi*(U*kx+V*ky)+fb(1.8,s=20+q)*.5))**1.5*am+fb(1.5,s=30+q)*.15)
    L.append((sm(h+fb(.7,s=40)*.16,.7),1.6)); o=[]
    for h,k in L: gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; z=(h-h.mean())/(h.std()+1e-6); o.append(np.stack([np.clip(.5-gx*.7,0,1),np.clip(.5-gy*.7,0,1),np.clip(.5+z*.16,0,1),np.clip(.5-z*.12,0,1)],-1))
    open(path,'wb').write(np.uint8(np.stack(o)*255+.5).tobytes())
if __name__=='__main__':
    t=time.time(); w=sys.argv[1]
    if w=='detail': detail(sys.argv[2])
    if w=='models':
        from multiprocessing import Pool; from models import names; R=sys.argv[2]; os.makedirs(R,exist_ok=True); ML=sys.argv[3:] or [n for n in names() if n!='cat']      # the cat has a sculptor of his own: cat2.py
        with Pool(int(os.environ.get('PROCS','4'))) as p: M=p.map(model,[(n,R) for n in sorted(ML,key=lambda n:n not in('cat','king','cottage','castle'))],1)
        print(round(time.time()-t),'s',' '.join(f'{m[0]}:{m[1][0]}' for m in M))
