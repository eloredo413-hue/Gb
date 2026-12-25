"""The modern Shaggy Cat 3D: python3 build_mod3.py keep <renders> | mats | courses[:1,2] | skies | data -> modern/3d, modern/gen_3d. Surfaces: art3/ (from art/rmats.py) and art2/; light with bounces: gi.c"""
import build_cat3d as C
from build_cat3d import *
import re,struct,subprocess,modern as MO,ctypes as ct,build_mod as BM
from PIL import ImageFile; ImageFile.MAXBLOCK=1<<25
C.courses.ROOMY=True      # these phones have room for more
A3=H+'/../art3/'; R3=H+'/../modern/3d/'; G3=H+'/../modern/gen_3d/'; TMP=phone.CKP+'/'; BIG=2048
lin=lambda c:np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4)
# what is taken from the modern flat game: its ground, its edges
SAME={'top1':'top1','top4':'top4','top5':'top5','snow':'top5'}
ROUGH=dict(castle=.58,stone=.46,cave=.6,plank1=.6,ice=.12,check=.18,tile=.20,wtile=.16,gold=.30,metal=.42,floor=.24,goo=.10,door=.55,win=.75,cabinet=.50,panel=.55,toy=.35,clothb=.95,clothg=.95,clothr=.95,curtain=.92,rug=.97,snow=.62,top5=.55,lip5=.5,wood=.72,rock=.86,rocksnow=.78,stripe=.65,water=.1,roofr=.72,roofb=.72,roofg=.72,stain=.5,books=.6,sandb=.85)
# how bright each one is on the average (light, not paint)
LUM=dict(grass=.150,top1=.150,moss=.085,top4=.085,hedge=.105,ivy=.120,bark=.115,path=.34,rock=.27,sand=.55,snow=.80,top5=.80,ice=.62,stone=.42,castle=.40,cobble=.36,blocks=.20,cave=.135,sandb=.46,bricks=.175,top2=.27,roofr=.165,roofb=.130,roofg=.140,floor=.27,wood=.24,stripe=.36,cabinet=.21,panel=.74,books=.12,clothb=.085,clothg=.10,clothr=.11,curtain=.095,rug=.23,paper=.56,tile=.40,wtile=.66,check=.33,metal=.27,gold=.42,toy=.24,banner=.10,goo=.26,plaster=.66,wallv=.33,win=.50,winv=.36,wins=.30,door=.36,stain=.27,trellis=.15,fill1=.17,fill3=.30,fill4=.11,fill5=.42,plank1=.22,plank2=.22,plank3=.24)
def pic(n): return np.asarray(Image.open(n).convert('RGBA'),float)
CLEAN=dict(gold=((1.05,1.02,.62),.5),paper=((1.13,.99,.60),.6),panel=((1.05,1.0,.93),.85),plaster=((1.05,1.0,.92),.6))
def art_(m):
    """picture (0..255) and slopes of a surface, or None"""
    f=A3+m+'.webp'
    if os.path.exists(f): c=pic(f)[...,:3]; s=pic(A3+m+'_n.webp')[...,:2]
    elif m in SAME or m[:4]=='fill' or m[:5]=='plank' or m[:3]=='top': n=SAME.get(m,m); q=BM.A2+n+'.webp'; c=pic(q); s=pic(BM.A2+n+'n.webp')[...,:2]; c=c[...,:3]
    else: return None
    q=lin(c/255)
    if m in CLEAN:                                                            # new paint on old walls: fewer stains, warmer
        t,k=CLEAN[m]; l=(q@np.array([.2126,.7152,.0722])); b=gf(np.where(l>np.median(l)*.45,l,np.median(l)),(q.shape[0]/14,q.shape[0]/14 if m!='paper' else .1),mode='wrap'); q=q*((np.median(b)/np.maximum(b,1e-3))**k)[...,None]; sat=(q.max(-1)-q.min(-1))/np.maximum(q.max(-1),1e-4); w=np.clip(1-(sat-.62)*5,0,1)[...,None]; q=q*(1+(np.array(t)-1)*w)
    u=(q@np.array([.2126,.7152,.0722])).mean(); g=LUM[m]/u if m in LUM else 1.; q=q*g; p=q.max(-1,keepdims=True); q*=np.where(p>.8,(.8+.2*(1-np.exp(-(p-.8)/.2)))/np.maximum(p,1e-6),1); print(m,round(g,2)) if g>3 or g<.4 else 0; c=np.clip(srgb(q),0,1)*255; return c,(s-127.5)/127.5*2.2
srgb=BM.srgb
def edge_(t,base,flat=0):
    """an edge that hangs over what lies behind it, with its shade on it"""
    l=pic(BM.A2+f'lip{t}.webp'); n=pic(BM.A2+f'lip{t}n.webp')[...,:2]; q=l.shape[0]//4; o=l[...,3]>240; g={0:.10,1:.16,2:.27,3:.30,4:.10,5:.80}[t]/(lin(l[...,:3][o]/255)@np.array([.2126,.7152,.0722])).mean(); c=np.clip(srgb(lin(l[...,:3]/255)*g),0,1)*255; b,bs=base; k=l.shape[1]//b.shape[1]; l=np.concatenate([c,l[...,3:]],-1)[q:3*q]; n=(n[q:3*q]-127.5)/127.5*2.2
    if k>1: f=lambda x:x.reshape(x.shape[0]//k,k,x.shape[1]//k,k,-1).mean((1,3)); l=f(l); n=f(n)
    if flat:                                                                  # on level ground nothing hangs: a rounded rim without icicles
        from scipy.ndimage import grey_opening as go; a=l[...,3]; w=l.shape[1]; a=go(np.concatenate([a,a,a],1),(1,w//9))[:,w:2*w]; a=gf(a,(w/150,w/90),mode=('nearest','wrap')); l=np.dstack([l[...,:3],np.clip((a-127)*3+127,0,255)])
    a=l[...,3:]/255; h=l.shape[0]; b=b[:h]; bs=bs[:h]; w=l.shape[1]/512; sh=gf(np.roll(a[...,0],int(9*w),0),(6*w,4*w),mode=('nearest','wrap'))[...,None]; return b*(1-.55*sh)*(1-a)+l[...,:3]*a,bs*(1-a)+n*a
def panes(m,c):
    """the same wall by night: behind the panes a lamp burns. Its clearness says what shines"""
    H_=c.shape[0]; y,x=np.mgrid[0:H_,0:H_]; x=(x+.5)/H_*4; y=4-(y+.5)/H_*4; st=lambda d:np.clip(d*H_/4/2+.5,0,1); a=st(1.01-.065-abs(x-2))*st(1.14-.065-abs(y-2.14))*(1-st(.038-abs(x-2)))*(1-st(.038-abs(y-2.14)))
    q=c/255; sat=q[...,2]-q[...,0]; cur=np.clip(1-sat*6,0,1)*np.clip((q.mean(-1)-.35)*3,0,1); t=np.clip((y-1)/2.3,0,1); warm=np.stack([.98-.10*t,.70-.12*t,.34-.12*t],-1)*(.78+.22*np.exp(-((x-2)**2+(y-2.0)**2)*1.1))[...,None]; w=np.where(cur[...,None]>.5,q*np.array([1.0,.74,.42]),warm); o=c*(1-a[...,None])+w*255*a[...,None]; return np.concatenate([o,a[...,None]*255],-1)
def surfaces(M0):
    """all surfaces: name -> (picture, slopes); what is not made yet comes from the version before"""
    M={}
    for m in M0:
        if m=='mist': continue
        r=art_(m)
        if r: M[m]=r
    for v,w in(('plasterv','wallv'),):
        if w in M: M[v]=M[w]
    if 'cobble' in M: c,q=M['cobble']; l=lin(c/255); g=l@np.array([.2126,.7152,.0722]); M['cobble']=(np.clip(srgb((g[...,None]*.62+l*.38)*np.array([.80,.74,.67])),0,1)*255,q)      # grey harbour stones, not yellow ones
    if 'rock' in M:      # the sides of hills and tiers: real rock with earth and moss in its hollows, not a wall of dots
        c,q=M['rock']; l=lin(c/255); h=gf(l.mean(-1),6,mode='wrap'); k=np.clip((np.median(h)-h)/h.std()*.9-.1,0,1)[...,None]; M['fill1']=(np.clip(srgb(l*np.array([1.0,.90,.76])*(1-k)*.92+np.array([.075,.060,.022])*k),0,1)*255,q*1.15); M['fill5']=M['rocksnow']
    for t in range(6):
        if os.path.exists(BM.A2+f'lip{t}.webp') and f'fill{t}' in M: M[f'lip{t}']=edge_(t,M[f'fill{t}'])
    for n,t,b in(('lip5i',5,'ice'),('lip5p',5,'path'),('lip1s',1,'sand'),('lip1p',1,'path')):
        if b in M: M[n]=edge_(t,M[b],t==5)
    for w in('win','winv','wins'):
        if w in M: M[w+'n']=(panes(w,M[w][0]),M[w][1])
    return M
def matm(a):
    m,c,s=a; w,h=c.shape[1]*64//max(c.shape[1],c.shape[0]),c.shape[0]*64//max(c.shape[1],c.shape[0]); MO.jpeg(f'{R3}m_{m}.tx',c,w,h,89,1,ROUGH.get(m.rstrip('n') if m[:3]=='win' else m,.88),.0,90)
    if s is not None: H_=s.shape[0]; k=max(1,max(s.shape[:2])//512); s=s.reshape(H_//k,k,s.shape[1]//k,k,2).mean((1,3)) if k>1 else s; l=np.sqrt(1+(s**2).sum(-1,keepdims=True)); q=np.concatenate([s/l*127.5+127.5,np.full(s.shape[:2]+(1,),128.)],-1); MO.jpeg(f'{R3}m_{m}.nx',q,w,h,84,1,.5,0)
    return m
# ------------------------------------------------------------------ light
#        above, at the edge of the sky (both against the light from above), the sun; how far a ray looks, rays to the sun, how soft it is, what is left where no ray gets out, how far away the sun may be hidden
ENV={0:((1,.97,.92),(1.05,.98,.88),(0,0,0),7,20,.42,.55,6.),1:((1,1,1),(1.15,1.12,1.02),(3.3,3.0,2.5),60,16,.035,.32,200),2:((1,1,1),(1.35,1.12,1.0),(3.2,2.5,1.9),60,16,.045,.34,200),3:((1,1,1),(1.15,1.12,1.05),(3.3,3.05,2.6),60,16,.035,.32,200),4:((1,1,1),(1,1,1),(0,0,0),6,20,.42,.42,6.),5:((1,1,1),(1.1,1.1,1.1),(3.0,2.9,2.7),60,16,.04,.34,200)}
def gilib():
    so=TMP+'gi.so'; c=H+'/gi.c'; tr=H+'/../../shaggycat-3ds/tools/trace.c'
    if not os.path.exists(so) or os.path.getmtime(so)<max(os.path.getmtime(c),os.path.getmtime(tr)): t=so+str(os.getpid()); subprocess.check_call(['gcc','-O3','-ffast-math','-march=native','-shared','-fPIC',c,'-o',t,'-lm']); os.replace(t,so)
    L=ct.CDLL(so); L.tree.restype=ct.c_void_p; L.tree.argtypes=[ct.c_void_p,ct.c_int]; L.untree.argtypes=[ct.c_void_p]; L.gi.argtypes=[ct.c_void_p]*4+[ct.c_int]*2+[ct.c_void_p]*2+[ct.c_float,ct.c_void_p,ct.c_int]+[ct.c_void_p]*3; return L
def shine_m(s,own,P,N,K,chart,occ,kol,rays,lamps):
    """own: which surface each dot of the pages belongs to; -> light (4 numbers: sky and bounces in three colours, sun)"""
    from concurrent.futures import ThreadPoolExecutor as TP
    e=ENV[s.theme]; env=np.array([*e[0],*e[1],*e[2],e[3],e[4],e[5],e[6],e[7]],np.float32); sun=np.array(world3.SUN,np.float32); L=gilib(); T=np.ascontiguousarray(occ,np.float32); kol=np.ascontiguousarray(kol,np.float32); assert len(kol)==len(T),(len(kol),len(T)); t=L.tree(T.ctypes.data,len(T)); J=np.array(lamps,np.float32).reshape(-1,8); J=np.ascontiguousarray(J)
    def ask(p,n,turn,rays,e_):
        p,n=np.ascontiguousarray(p,np.float32),np.ascontiguousarray(n,np.float32); turn=np.ascontiguousarray(turn,np.uint8); m=len(p); o=np.zeros((m,3),np.float32); v=np.zeros(m,np.float32); q=8192; e_=np.ascontiguousarray(e_,np.float32)
        def job(i): c=min(q,m-i); L.gi(t,kol.ctypes.data,p.ctypes.data+i*12,n.ctypes.data+i*12,c,rays,e_.ctypes.data,sun.ctypes.data,.03,J.ctypes.data,len(J),o.ctypes.data+i*12,v.ctypes.data+i*4,turn.ctypes.data+i)
        with TP(THR) as pool: list(pool.map(job,range(0,m,q)))
        return o,v
    used,S,_=own.shape; out=np.zeros((used,S,S,4),np.float32); no=env.copy(); no[10]=0
    for k in range(used):
        w=own[k]>=0; yy,xx=np.nonzero(w); _,v=ask(P[k][w],N[k][w],(xx%4+yy%4*4),0,env); out[k][w,3]=v            # the sun: every dot
        h=w[::2,::2]; hy,hx=np.nonzero(h); g,_=ask(P[k][::2,::2][h],N[k][::2,::2][h],(hx%4+hy%4*4),rays,no); G=np.zeros((S//2,S//2,3),np.float32); G[h]=g; ch=np.where(w,chart[own[k]],-1); hc=ch[::2,::2]; hp=P[k][::2,::2]; hn=N[k][::2,::2]
        def soft(src,cs,ps,ns,ct_,pt,nt,off,scale,rad):                                                             # the mean of its neighbours on the same piece
            a=np.zeros(ct_.shape+(3,),np.float32); b=np.zeros(ct_.shape+(1,),np.float32); Y,X=np.mgrid[0:ct_.shape[0],0:ct_.shape[1]]; Y=Y//scale; X=X//scale; H_=cs.shape[0]
            for dy,dx,wg in off:
                y=np.clip(Y+dy,0,H_-1); x=np.clip(X+dx,0,H_-1); ok=(cs[y,x]==ct_)&(ct_>=0); q=((ps[y,x]-pt)**2).sum(-1); m=(ok&(q<rad*rad)&((ns[y,x]*nt).sum(-1)>.8))[...,None]*np.float32(wg); a+=src[y,x]*m; b+=m
            return a/np.maximum(b,1e-6),b[...,0]>0
        O5=[(y,x,1.) for y in range(-2,2) for x in range(-2,2)]; O5+=[(y+1,x+1,1.) for y in range(-2,2) for x in range(-2,2)]; d=s.density/2; G,_=soft(G,hc,hp,hn,hc,hp,hn,O5,1,5/d); G,_=soft(G,hc,hp,hn,hc,hp,hn,[(y,x,1.) for y in(-1,0,1) for x in(-1,0,1)],1,5/d) if 1 else (G,0)
        F,ok=soft(G,hc,hp,hn,ch,P[k],N[k],[(0,0,2.),(1,0,1.),(0,1,1.),(1,1,1.),(-1,0,.5),(0,-1,.5)],2,4/d); miss=w&~ok
        if miss.any(): yy,xx=np.nonzero(miss); g,_=ask(P[k][miss],N[k][miss],(xx%4+yy%4*4),rays,no); F[miss]=g
        out[k][...,:3]=np.where(w[...,None],F,0)
    L.untree(t); w=own>=0
    if len(J):
        pp,nn=P[w],N[w]; l=hd.clib(); l.tree.restype=ct.c_void_p; t=l.tree(T.ctypes.data,len(T)); lc=np.zeros((len(pp),3),np.float32); pp=np.ascontiguousarray(pp); nn=np.ascontiguousarray(nn); l.lamps.argtypes=[ct.c_void_p]*3+[ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_float,ct.c_void_p]; q=8192
        with TP(THR) as pool: list(pool.map(lambda i:l.lamps(t,pp.ctypes.data+i*12,nn.ctypes.data+i*12,min(q,len(pp)-i),J.ctypes.data,len(J),8,.03,lc.ctypes.data+i*12),range(0,len(pp),q)))
        l.untree(t); z=out[w]; z[:,:3]+=lc; out[w]=z
    z=out[w]; z[:,:3]*=(.55+.45*np.clip(K[w],.55,1.2))[:,None]; out[w]=z; return out
def page_m(i,k,I): c=np.clip(srgb(np.clip(I[...,:3]/4,0,1)),0,1)*255+(np.random.RandomState(k).rand(*I.shape[:2],1)-.5); MO.jpeg(f'{R3}l{i}_{k}.tx',np.concatenate([c,I[...,3:]*255],-1),1024,1024,90,1,.8,0,88)
LAWN=dict(grass=3.4,top1=3.4,moss=2.2,top4=1.6)
def plant(i,w,occ):
    """tufts of grass on all lawns that lie open: where, how lit, which way they look, how tall, which one. They are kept away from walls and from all that stands there"""
    T=[];L=[];G_=[];D=[]
    for (m,Q,n),l,pg in zip(w.F,w.luv,w.page):
        d=LAWN.get(w.mats[m],0)
        if not d or n[1]<.80 or l is None or pg>2: continue
        for a,b,c in world3.tri(Q): T.append(Q[[a,b,c],:3]); L.append(l[[a,b,c]]); G_.append(pg); D.append(d)
    if not T: assets_write(f'{R3}t{i}.bin',b''); return 0
    T,L,G_,D=np.array(T),np.array(L),np.array(G_),np.array(D); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; r=np.random.RandomState(i); N=int((ar*D).sum()); N=min(N,60000); k=r.choice(len(T),N,p=ar*D/(ar*D).sum()); u,v=r.rand(N),r.rand(N); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]; wt=np.stack([1-u-v,u,v],1); P=(T[k]*wt[...,None]).sum(1); uv=(L[k]*wt[...,None]).sum(1)
    l=hd.clib(); l.tree.restype=ct.c_void_p; l.cast.argtypes=[ct.c_void_p]*3+[ct.c_int]+[ct.c_void_p]*2; B_=np.ascontiguousarray(occ,np.float32); t=l.tree(B_.ctypes.data,len(B_)); ok=np.ones(N,bool)
    for d,far,y in[((1e-4,1,1e-4),.7,.02)]+[((math.cos(a),0.,math.sin(a)),.26,.12) for a in np.arange(8)*math.pi/4+.1]:
        o=np.ascontiguousarray(P+[0,y,0],np.float32); e=np.tile(np.float32([d]),(N,1)); e=np.ascontiguousarray(e); I=np.zeros(N,np.int32); bc=np.zeros((N,2),np.float32); l.cast(t,o.ctypes.data,e.ctypes.data,N,I.ctypes.data,bc.ctypes.data); hp=(B_[np.maximum(I,0)]*np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1)[...,None]).sum(1); ok&=~((I>=0)&(np.linalg.norm(hp-o,axis=1)<far))
    l.untree(t); P,uv,k=P[ok],uv[ok],k[ok]; N=len(P); pg=G_[k]; q=np.floor(P/12).astype(int); key=((q[:,0]+512)*1024+q[:,2]+512)*4+pg; o=np.argsort(key,kind='stable'); P,uv,pg,key=P[o],uv[o],pg[o],key[o]; h=np.clip(r.normal(.36,.07,N),.20,.52); kind=np.where(r.rand(N)<.075,r.randint(5,8,N),r.randint(0,5,N)); h=np.where(kind>4,np.maximum(h,.40),h)
    c=np.zeros(N,[('p','<f4',3),('l','<u2',2),('b','u1',4)]); c['p']=P; c['l']=np.clip(uv*65535,0,65535); c['b']=np.stack([r.randint(0,256,N),np.uint8(h*255),kind,r.randint(0,256,N)],1); e=np.flatnonzero(np.r_[True,key[1:]!=key[:-1],True]); H_=[]
    for a,b in zip(e[:-1],e[1:]): lo,hi=P[a:b].min(0),P[a:b].max(0); m_=(lo+hi)/2; H_.append(struct.pack('<4i4h',*[int(v*4096) for v in m_],int((np.linalg.norm(P[a:b]-m_,axis=1).max()+.6)*4096),int(pg[a]),0,0,0)+struct.pack('<2I',a,b-a))
    assets_write(f'{R3}t{i}.bin',struct.pack('<2i',len(H_),N)+b''.join(H_)+c.tobytes()); return N
def assets_write(p,b): phone.write(p,b)
def weed(i):
    """tufts that no light reaches stand under a ramp, in a step or in a wall: out with them"""
    import io; from scipy.ndimage import minimum_filter; dark=20 if i==6 else 66
    p=f'{R3}t{i}.bin'; b=open(p,'rb').read() if os.path.exists(p) else b''
    if len(b)<=8: return
    H,N=struct.unpack('<2i',b[:8]); c=np.frombuffer(b[8+H*32:],[('p','<f4',3),('l','<u2',2),('b','u1',4)]); hd_=[struct.unpack('<4i4h2I',b[8+k*32:40+k*32]) for k in range(H)]; pics={}; out=[]; heads=[]; n=0
    for h in hd_:
        g,q=c[h[8]:h[8]+h[9]],h[4]
        if q not in pics: t=open(f'{R3}l{i}_{q}.tx','rb').read(); pics[q]=np.asarray(Image.open(io.BytesIO(t[20:20+struct.unpack('<I',t[16:20])[0]])).convert('RGB'),float).mean(-1); pics[q]=minimum_filter(pics[q],7)
        m=pics[q]; u=g['l']/65535.; g=g[m[np.clip((u[:,1]*m.shape[0]).astype(int),0,m.shape[0]-1),np.clip((u[:,0]*m.shape[1]).astype(int),0,m.shape[1]-1)]>=dark]
        if len(g): heads.append(struct.pack('<4i4h',*h[:8])+struct.pack('<2I',n,len(g))); out.append(g.tobytes()); n+=len(g)
    phone.write(p,struct.pack('<2i',len(heads),n)+b''.join(heads)+b''.join(out)); print('course',i,'tufts',N,'->',n)
def chart_m(i,im,a):
    f=phone.tex; phone.tex=lambda p,c,w,h,fmt=None,mip=True,**k:MO.jpeg(p,c,w,h,90,1,.8,0,90); C.chart(i,im,a); phone.tex=f
def prep(MT):
    C.R=R3; C.OUT=H+'/../modern/gen_3d'; q=C.R; C.prepare(MT); B.R=R3; B.shine_m=shine_m; B.page_m=page_m; B.lin=lin; W=world3.World
    b=inspect.getsource(W.bake); b='def bake_m'+b.split('def bake',1)[1]
    def r(s,a,c): assert s.count(a)==1,a; return s.replace(a,c)
    b=r(b,'lamps=()):','lamps=(),kol=None):'); i=b.index("        w=own>=0; pp,nn=P[w],N[w]"); j=b.index("        if getattr(s,'sink',None):"); b=b[:i]+"        cid=np.zeros(len(s.F),int)\n        for gi_,g_ in enumerate(G): cid[g_]=gi_\n        w=own>=0; pp=P[w]; s.density=D; s.fill_=w.mean(); I=s.shine_m(own,P,N,K,cid,occ,kol,rays,lamps); L=I[w]\n"+b[j:]
    b=r(b,"I=np.zeros((used,S,S,3),np.float32); I[w]=L","I[w]=L"); b=b.replace("L[q]=np.maximum(L[q],.55)*k_+np.minimum(1,mt[own[w][q]])*(1-k_)","L[q,:3]=np.maximum(L[q,:3],.55)*k_+np.minimum(1,mt[own[w][q]])*(1-k_); L[q,3:]*=k_")
    e={**world3.__dict__,'shine_m':shine_m}; exec(b,e); W.bake_m=e['bake_m']; W.shine_m=shine_m
    s=SRC[0]
    for a,c in(("w.bake(occ,want=WANT,pages=3,rays=RAYS,lamps=lamps)","w.bake_m(occ,want=WANT,pages=3,rays=RAYS,S=2048,lamps=lamps,kol=kol); q_=I.reshape(len(I),1024,2,1024,2,4).mean((2,4)); w.imap=np.clip(q_[...,:3]*.62+q_[...,3:]*.62,0,1.6)"),
        ("occ.append(q)","occ.append(q); OC.append(lin(np.clip(np.asarray(c,float),0,1)))"),("    for m,x,y,z,yaw,s,big in w.props:\n        if m>=100: T.append","    mc=np.array([lin(TINY.get(q,np.full((1,1,3),160.))/255).mean((0,1)) for q in w.mats]); OC=[mc[gm][np.isin(np.ascontiguousarray(gt.reshape(len(gt),-1)).view('V72').ravel(),np.ascontiguousarray(occ[0].reshape(len(occ[0]),-1)).view('V72').ravel())] if len(occ[0])!=len(gt) else mc[gm]]\n    for m,x,y,z,yaw,s,big in w.props:\n        if m>=100: T.append"),
        ("occ=np.concatenate(occ);","occ=np.concatenate(occ); kol=np.minimum(np.concatenate(OC),.75);"),("light{i}.pkl","lightm{i}.pkl"),("g=world3.ground(w,size);","g=world3.ground(w,size); print(i,plant(i,w,occ),'tufts',flush=True);"),("_,I,w.luv,w.page,w.density=old","_,I,w.luv,w.page,w.density,w.imap=old"),("(key,I,w.luv,w.page,w.density)","(key,I,w.luv,w.page,w.density,w.imap)"),("li=I[pg,","li=w.imap[pg,"),("stamp(H+'/world3.py',H+'/trace.c')","kol.round(3).tobytes()+stamp(H+'/world3.py',H+'/trace.c',GI_C)"),
        ("assets.tex(f'{R}l{i}_{k}.tx',np.clip(I[k]*127.5+D*5,0,255),1024,1024,'rgb565',mip=False)","page_m(i,k,I[k])")): s=r(s,a,c)
    B.plant=plant; B.GI_C=H+'/gi.c'; B.chart=chart_m; exec(s,B.__dict__)
SRC=[None]
# ------------------------------------------------------------------ water: two squares to a block, and every corner knows how deep it is there; the foam and the waves are the shader's
def deepwater():
    import inspect; q=inspect.getsource(B.water)
    for a,b in(('st=1.;','st=.5; DEP=[9.,0.];'),('x/5.7+.3,z/5.7+.1,','DEP[0],1.+DEP[1],'),('id_[j,i]=vert(X[i],Z[j],c[j,i],a[j,i])','DEP[0]=float(np.clip(dep[j,i],-1,9)); DEP[1]=float(SH[j,i]); id_[j,i]=vert(X[i],Z[j],c[j,i],a[j,i])'),('range(0,ok.shape[0],16)','range(0,ok.shape[0],32)'),('range(0,ok.shape[1],16)','range(0,ok.shape[1],32)'),('min(J+16,','min(J+32,'),('min(I+16,','min(I+32,'),('    if far:   ','    DEP[0]=9.; DEP[1]=0.\n    if far:   '),('8. if far else 30)).reshape(GX.shape);','8. if far else 30)); o2=o.copy(); o2[:,1]+=1.6; h2,n2,k2=shot(o2,-1); dep=np.where(~hd_&k2&(n2>0)&(h2<1.61),-h2,dep).reshape(GX.shape); SH=np.minimum(__import__("scipy.ndimage").ndimage.distance_transform_edt(dep>.04)*.5,6);')): assert q.count(a)==1,a; q=q.replace(a,b)
    exec(q,B.__dict__)
deepwater()
# ------------------------------------------------------------------ what lies round the courses: true clouds, and land from the rendered layers of New Shaggy Cat
def panorama(j):
    """half a turn wide; the horizon at .703 of the height"""
    import build_mod as BM
    from PIL import Image
    t,n=j; W_,H_,HZ=4096,2048,1440; b=H+'/../build/clouds'; k,s=((2,5),(0,11),(1,3),(4,8),0,(3,9))[0 if n else t]; f=f'{H}/../build/cl3_{"n" if n else t}.pfm'
    if not os.path.exists(f): subprocess.check_call([b,f,str(W_),str(H_),str(k),str(s)])
    lin=BM.pfm(f).astype(float)[H_-HZ:]; c=BM.srgb(BM.neutral(lin))*255; o=np.concatenate([c,np.repeat(c[-1:],H_-HZ,0)]); hz=c[-60:].mean((0,1))
    def lay(l,k,base,tall,haze,ph,low=.35):
        q=Image.open(f'{BM.A2}{l}{t}{n}.webp').convert('RGBA'); w=W_//k; h=int(1024*w/2048*tall); a=np.asarray(q,float); a=np.concatenate([a[...,:3]*(a[...,3:]/255),a[...,3:]],-1); P_=32; a=np.concatenate([a[:,-P_*2048//w:],a,a[:,:P_*2048//w]],1); a=np.stack([np.asarray(Image.fromarray(np.float32(a[...,i])).resize((w+2*(P_*2048//w)*w//2048,h),Image.LANCZOS)) for i in range(4)],-1).clip(0,255); a=a[:,(a.shape[1]-w)//2:][:,:w]; al=a[...,3:]; c=a[...,:3]*255/np.maximum(al,1)
        if l=='far' and t in(1,5):                                               # peaks that the picture cut off get a ridge of their own
            R_=np.random.RandomState(5+t); u=np.arange(w)/w; z=sum(np.interp(u*m%1*32,np.arange(33),(lambda v:np.append(v,v[0]))(R_.uniform(-1,1,32)))*.5**e for e,m in enumerate((1,2,4,8,16))) if 0 else sum(np.interp(u*m,np.arange(m+1),(lambda v:np.append(v,v[0]))(R_.uniform(-1,1,m)))*g for m,g in((7,1.),(17,.6),(40,.32),(97,.16),(230,.08))); z=(z-z.min())/np.ptp(z); e=.012*h+z*.105*h; al=al*np.clip((np.arange(h)[:,None]-e[None])/1.5+.5,0,1)[...,None]
        g=np.clip((base-np.arange(h)/h)/max(base,.01),0,1)[:,None,None]; hh=haze*(1-.45*g**1.5); m_=c.mean(-1,keepdims=True) if not n else 0; c=(np.clip((m_+(c-m_)*1.12)/255,0,1)**.74*255 if not n else c*np.array([.40,.46,.72]))*(1-hh)+hz*hh; y=int(HZ-h*base)
        for i in range(k):
            x=i*w+ph; xs=np.arange(x,x+w)%W_; y1=min(H_,y+h); y0=max(0,y); q=al[y0-y:y1-y]/255; o[y0:y1,xs]=o[y0:y1,xs]*(1-q)+c[y0-y:y1-y]*q
        z=int(y+h*.955); o[z:]=np.stack([__import__('scipy.ndimage').ndimage.gaussian_filter1d(o[z-6:z].mean(0)[:,i],40,mode='wrap') for i in range(3)],-1) if z<H_ else o[z:]
    L={1:(('far',2,.80,.78,.30,0),('mid',3,.74,.95,.12,500)),2:(('far',2,.86,.80,.34,0),('mid',3,.80,.95,.12,420)),3:(('far',3,.385,1.,.20,300),('mid',2,.57,.75,.06,900)),5:(('far',2,.86,.80,.22,0),('mid',3,.78,.95,.08,460))}[t]
    L=L[:t!=2]      # hills in the haze; all that is nearer is real (far3.py)
    for l in L: lay(*l[:4],l[4]*(.5 if n else 1),l[5])
    f=np.clip((np.arange(H_)-HZ-150)/260,0,1)[:,None,None]; o=o*(1-f*.45)+hz*f*.45; o+=np.random.RandomState(1).uniform(-.6,.6,o.shape[:2]+(1,)); MO.jpeg(f'{R3}/sky{t}{"n" if n else ""}.tx',np.clip(o,0,255),1024,512,91 if not n else 88,0,.9); Image.fromarray(np.uint8(np.clip(o,0,255))).resize((1024,512),Image.LANCZOS).save(f'{H}/../build/art/pan{t}{n}.png'); return t,n,[int(v) for v in hz]
if __name__=='__main__':
    t0=time.time(); w=sys.argv[1:]; say=lambda *s:print(*s,round(time.time()-t0),'s',flush=True); os.makedirs(A3,exist_ok=True); os.makedirs(R3,exist_ok=True); os.makedirs(G3,exist_ok=True); PR=int(os.environ.get('PROCS','2')); THR=int(os.environ.get('THR','2'))
    if w[0]=='keep':
        for f in sorted(os.listdir(w[1])):
            n=f[:-4]; p=w[1]+'/'+f; o=A3+n+('_n' if f.endswith('.npy') else '')+'.webp'
            if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p) or not f.endswith(('.png','.npy')): continue
            if n=='tufts': Image.open(p).save(o,quality=93,method=4,alpha_quality=95); continue
            if f.endswith('.png'): Image.open(p).convert('RGB').save(o,quality=93,method=4)
            else: s=np.nan_to_num(np.load(p).astype(float)); s=np.uint8(np.clip(s/2.2*127.5+128,0,255)); Image.fromarray(np.dstack([s,np.full(s.shape[:2],128,np.uint8)])).save(o,quality=94,method=4)
        w=w[2:]
    M0=pickle.load(open(TMP+'mats_cat','rb')); M0['rock']=M0['rocksnow']=np.zeros((512,512,3)); M=surfaces(M0); names_=sorted(pickle.load(open(TMP+'a_cat','rb')).values()); used=sorted({m for a in names_ for m in a[7]}|{'water','wood','goo','moss','rock','rocksnow'}); used+=[m+'n' for m in used if m[:3]=='win']
    if 'mats' in w:
        with Pool(PR) as p: d=p.map(matm,[(m,*M[m]) for m in used if m in M],1)
        c=pic(A3+'tufts.webp'); a=c[...,3]>250; u=(lin(c[...,:3][a]/255)@np.array([.2126,.7152,.0722])).mean(); c=np.concatenate([np.clip(srgb(lin(c[...,:3]/255)*.17/u),0,1)*255,c[...,3:]],-1); phone.tex(f'{R3}tufts.tx',BM.bleed(c),128,16); MO.marked(f'{R3}tufts.tx',.7,.5)
        say(len(d),'surfaces; still from before:',*[m for m in used if m not in M])
    c=[a for a in w if a.startswith('courses')]
    if c:
        MT={m:(np.asarray(Image.fromarray(np.uint8(np.clip(M[m][0][...,:3],0,255))).resize((v.shape[1],v.shape[0]),Image.LANCZOS),float) if m in M else v) for m,v in M0.items()}; o_=C.inspect.getsource; import builtins
        ps=inspect.getsource(C.prepare).replace('exec(s,B.__dict__)','SRC_[0]=s; exec(s,B.__dict__)'); C.SRC_=SRC; exec(ps,C.__dict__); prep(MT); only=[int(i) for i in c[0][8:].split(',') if i] or [1,3,5,7,2,4,6,0,8]
        from concurrent.futures import ProcessPoolExecutor as PP,as_completed as done      # says so when a helper dies; every finished course is kept at once
        with PP(PR) as p:
            for q in done([p.submit(B.course,i) for i in only]):
                a=q.result(); D=pickle.load(open(TMP+'a_cat3m','rb')) if os.path.exists(TMP+'a_cat3m') else {}; D[a[0]]=a; pickle.dump(D,open(TMP+'a_cat3m','wb')); print(*a[:6],round(a[10]),'s',flush=True)
        say('courses')
    if 'skies' in w:
        J=[(t,n) for t in(1,2,3,5) for n in(0,1) if os.path.exists(f'{H}/../art2/far{t}{n}.webp') and os.path.exists(f'{H}/../art2/mid{t}{n}.webp')]
        with Pool(PR) as p: print(p.map(panorama,J,1)); say('skies')
    if c or 'weed' in w: [weed(i) for i in range(9)]
    if 'data' in w:
        [phone.write(f'{R3}t{i}.bin',b'\0'*8) for i in range(9) if not os.path.exists(f'{R3}t{i}.bin')]
        D=pickle.load(open(TMP+'a_cat','rb')); D.update(pickle.load(open(TMP+'a_cat3m','rb'))); C.R=H+'/../3d/assets/'; C.OUT=G3+'tmp'; os.makedirs(G3+'tmp/gen',exist_ok=True); C.data(list(D.values()),None); os.replace(G3+'tmp/gen/data.h',G3+'data.h'); say('data')
