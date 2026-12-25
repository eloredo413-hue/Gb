"""Everything Shaggy Cat 3D for the 3DS shows -> 3d/romfs, 3d/gen: python3 tools/build_3d.py [course numbers]"""
import hd,struct,re,sys,os,math,hashlib,pickle,time
import world3,courses3 as courses,scene3,cast3,props,scenery3d as S3,assets,hud,panel3,mats3,sky3
import numpy as np
from kit import rot
from PIL import Image
from multiprocessing import Pool
T0=time.time(); H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../3d'; R=O+'/romfs/'; CK=assets.CK
TY=dict(fish=1,blue=2,gold=3,box=4,crate=5,spring=6,lift=7,bell=8,sign=9,portal=10,milk=11,tuna=12,big=13,king=14,crumb=15,spikes=16,mouse=24,crow=25,robo=26,spider=27,dog=28,crab=29,puffer=30,frog=31,bat=32,door=20,bed=21,trophy=22,gate=23)
ITEMS='fish gold milk tuna bell basket crate boxq used spring cheese spikes sign3 doorout doorin carton3 cartonc torch3'.split(); CAST='cat king mouse crow robo spider dog crab puffer frog bat'.split()
WORLD=[list(w) for w in S3.WORLD]; WORLD[5][4]='rocks'; WORLD[3][5]='bollard'; WORLD[0]+=['bigsofa','bigtable','bigchair','biglamp','fridge','counter','stove','stool','foodbag','bowl']; WORLD[2]+=['bigclock']; WORLD[3]+=['palm']*4+['lantern3']; WORLD[1][4]='lantern3'; WORLD[4]+=['cask']; EXTRA=['tuft','palm']; SC=sorted({n for w in WORLD for n in w}|set(EXTRA)); NOSHADOW=('fence','tuft')
def fn(n): return next(getattr(m,n) for m in(scene3,cast3 if n in CAST else scene3,S3,props) if hasattr(m,n)) if n not in('pillar','pipes') else getattr(S3,n+'_3d') if not hasattr(scene3,n) else getattr(scene3,n)
def stamp(*f): h=hashlib.sha1(); [h.update(open(p,'rb').read()) for p in f]; return h.hexdigest()
TOOLS=[H+'/'+f for f in('hd.py','trace.c','cast3.py','life.py','moves.py','scene3.py','assets.py','mats3.py')]+[hd.DS+'/'+f for f in('kit.py','props.py','scenery3d.py','foes.py','shaggy.py')]
import ast,functools
@functools.lru_cache(None)
def parts():
    """scene3.py cut into its definitions: a model is only made again when something it uses has changed"""
    t=open(H+'/scene3.py').read(); D={}; rest=[]
    for q in ast.parse(t).body:
        g=ast.get_source_segment(t,q); nm=[q.name] if isinstance(q,ast.FunctionDef) else [e.id for e in q.targets if isinstance(e,ast.Name)] if isinstance(q,ast.Assign) else []
        if nm: [D.__setitem__(e,(g,{w.id for w in ast.walk(q) if isinstance(w,ast.Name)})) for e in nm]
        else: rest.append(g)
    return D,rest
def key3(n):
    D,rest=parts(); see=set(); st=[n]
    while st: k=st.pop(); (see.add(k),st.extend(D[k][1])) if k in D and k not in see else None
    return stamp(*[q for q in TOOLS if not q.endswith('scene3.py')])+hashlib.sha1('\n'.join([D[k][0] for k in sorted(see)]+rest).encode()).hexdigest()
def cached(name,key,f,*a):
    p=f'{CK}/{name}.pkl'
    if os.path.exists(p): k,v=pickle.load(open(p,'rb')); 
    else: k=None
    if k!=key: v=f(*a); pickle.dump((key,v),open(p+str(os.getpid()),'wb')); os.replace(p+str(os.getpid()),p)
    return v
def model_(n):
    f=fn(n)
    for s in([(256,256)] if n in('cat','king') else [(64,64),(128,64),(128,128),(128,256),(256,256)]):
        try: at,ms=hd.build([f],*s); break
        except ValueError: continue
    m=ms[0]; b=m.pack(); p=hd.picture(at); W,Hh=at.w,at.h; T=[];U=[]
    if n in SC:                                                          # its shape, coarse, for shadows and for the view from above
        for nm,L in m.lists.items():
            for q in L:
                k=q.get('k',1); g=(slice(None,None,k),slice(None,None,k)); P=q['P'][g]; t=np.stack([q['TX'][g],q['TY'][g]],-1); f_=lambda A:np.concatenate([np.stack([A[:-1,:-1],A[:-1,1:],A[1:,1:]],2).reshape(-1,3,A.shape[-1]),np.stack([A[:-1,:-1],A[1:,1:],A[1:,:-1]],2).reshape(-1,3,A.shape[-1])]); T.append(f_(P)); U.append(f_(t))
        T,U=np.concatenate(T),np.concatenate(U); k=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-6; T,U=T[k],U[k]; c=U.mean(1).astype(int); c=p[np.clip(c[:,1],0,Hh-1),np.clip(c[:,0],0,W-1)]; k=np.ones(len(T),bool)
        col=c[:,:3]/255; T=T.astype(np.float32)
    else: col=None; T=None
    return b,np.uint8(np.clip(p,0,255)),s,m.levels,(T,col)
def model(n):
    b,p,s,polys,sh=cached('m_'+n,key3(n) if n in parts()[0] else stamp(*[q for q in TOOLS if not q.endswith('scene3.py')]),model_,n); assets.write(R+n+'.mdl',b); a=(p[...,3]<255).any(); mip=3 if n in CAST else 4; z=assets.tex(R+n+'.tx',p if a else p[...,:3],*s,most=mip,fmt='rgb8' if n=='cat' else None)      # his coat is not packed: packing leaves small squares in it
    if n=='fish': q=p.copy(); q[...,:3]=q[...,[2,1,0]]; assets.tex(R+'fishb.tx',q if a else q[...,:3],*s,most=mip)
    return n,polys,len(b),z,s,sh,a
def lows(n):
    """how low the lowest point of a character comes, for each move in 16 parts (1/128 of a block): the game lifts it by that much, so that nothing sinks into the ground"""
    b=open(R+n+'.mdl','rb').read(); nb,_,nl,_,na,vo,_,nv=struct.unpack('<8I',b[:32]); v=np.frombuffer(b,np.dtype([('p','<f4',3),('t','<f4',2),('n','i1',4),('b','u1',4)]),nv,vo); P=np.c_[v['p'],np.ones(nv)]; w=v['b'][:,3:4]/255.; o=[]
    for a in range(na):
        at,f=struct.unpack_from('<2I',b,32+(nl*8+a*2)*4); f&=0xffff; M=np.frombuffer(b,'<i2',f*nb*12,at*4).reshape(f,nb,4,3)/4096.; y=np.array([((np.einsum('ni,ni->n',P,q[v['b'][:,0]//3,:,1]))*(1-w[:,0])+np.einsum('ni,ni->n',P,q[v['b'][:,1]//3,:,1])*w[:,0]).min() for q in M]); o.append([f//4]+[int(np.clip(np.floor(y[int(k*f/16):max(int(k*f/16)+1,int(np.ceil((k+1)*f/16)))].min()*128),-127,127)) for k in range(16)])
    return 'enum { NLOW='+str(na)+' }; static const signed char LOW[NLOW][17]={'+','.join('{'+','.join(map(str,r))+'}' for r in o)+'};'
def mist(): c=panel3.C('efb4b2'); a=np.linspace(0,1,256)**1.25; return np.concatenate([np.ones((256,64,3))*c,np.repeat((a*255)[:,None,None],64,1)],-1)
def place(P,x,y,z,yaw,s): return P*s@rot(0,yaw,0).T+[x,y,z]
HANG=('biglamp','lantern','bigclock','boat')
def offwalls(w,r=.52):
    """no fish hangs half in a wall: what is nearer to one than half a block moves away from it"""
    L=[(np.array(t,float),np.array(n,float)) for t,n,fl,m in w.S if abs(n[1])<.3]; out=[]
    for o in w.obj:
        if o[0] in('fish','blue',1,2):
            p=np.array(o[1:4],float); p0=p.copy()
            for _ in range(3):
                for t,n in L:
                    d=float((p-t[0])@n)
                    if not -.4<d<r or not t[:,1].min()-.1<p[1]<t[:,1].max()+.1: continue
                    ax=0 if abs(n[2])>abs(n[0]) else 2; q=p-n*d; A=t[:,[ax,1]]; B=np.roll(A,-1,0); e=B-A; s=e[:,0]*(q[1]-A[:,1])-e[:,1]*(q[ax]-A[:,0]); l=np.hypot(e[:,0],e[:,1])+1e-9
                    if (s/l>-.12).all() or (s/l<.12).all(): p+=np.array([n[0],0,n[2]])*(r-d)
            if np.abs(p-p0).max()>.02: o=(o[0],*[float(v) for v in p],*o[4:])
        out.append(o)
    w.obj=out
def settle(w,shape):
    """everything stands on the ground with its whole foot: on a slope it goes in until the lowest side touches too"""
    F=np.array([[t[0],t[k],t[k+1]] for t,n,fl,m in w.S if n[1]>.25 for k in range(1,len(t)-1)],float); a,b,c=F[:,0],F[:,1],F[:,2]; D=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(b[:,2]-a[:,2])*(c[:,0]-a[:,0]); out=[]
    def ground(x,z,y):
        with np.errstate(all='ignore'): u=((x-a[:,0])*(c[:,2]-a[:,2])-(z-a[:,2])*(c[:,0]-a[:,0]))/D; v=((z-a[:,2])*(b[:,0]-a[:,0])-(x-a[:,0])*(b[:,2]-a[:,2]))/D
        k=(u>-1e-3)&(v>-1e-3)&(u+v<1.001); h=(a[:,1]+u*(b[:,1]-a[:,1])+v*(c[:,1]-a[:,1]))[k]; h=h[h<y+.6]; return h.max() if len(h) else -99
    for q in w.props:
        m,x,y,z,yaw,s,big=q; n=WORLD[w.theme][m] if m<100 else None
        if n and n not in HANG:
            P=shape(n).reshape(-1,3); P=P[P[:,1]<P[:,1].min()+.06/max(s,1)]; P=np.unique(np.round(place(P,x,y,z,yaw,s),2),axis=0); P=P[::max(1,len(P)//40)]; g=np.array([p[1]-ground(p[0],p[2],p[1]) for p in P]); d=g[g<.75]
            if len(d): y-=max(d.max() if d.max()-d.min()>.02 and w.theme in(1,3,5) else d.min(),0)
        out.append((m,x,float(y),z,yaw,s,big))
    w.props=out
def course(i):
    t0=time.time(); w=courses.ALL[i](); w.clean(); settle(w,lambda n:SHAPE[n][0]); offwalls(w); T=[];C=[]
    size=lambda m:SIZE.get(m,(64,64)); G=[(m,Q,n) for m,Q,n in w.F if w.mats[m]!='mist']; gt=[];gm=[];gu=[]
    for m,Q,n in G:
        for a,b,c in world3.tri(Q): gt.append(Q[[a,b,c],:3]); gm.append(m); gu.append(Q[[a,b,c],3:5])
    gt=np.array(gt); gm=np.array(gm); gu=np.array(gu); far_=lambda q,ax,lo,hi:((q[...,ax]<lo).all(1)|(q[...,ax]>hi).all(1)); occ=[gt[~((gt[:,:,2].max(1)<-44)&(far_(gt,0,-29.9,29.9)|far_(gt,1,-1e9,49.9)|far_(gt,2,-111.9,-52.1)))] if getattr(w,'sink',None) else gt]      # the walls of the shaft with the slide let the light in
    for m,x,y,z,yaw,s,big in w.props:
        if m>=100: T.append(np.zeros((0,3,3))); C.append(np.zeros((0,3))); continue      # smoke and fire
        n=WORLD[w.theme][m]; P,c=SHAPE[n]
        q=place(P,x,y,z,yaw,s); T.append(q); C.append(c)
        if n not in NOSHADOW: occ.append(q)
    occ=np.concatenate(occ); lamps=[(x,y,z,*(np.array(q)*2.6),r*1.5,.5) for x,y,z,r,q in w.glow]
    key=hashlib.sha1(pickle.dumps([[(m,Q.round(5).tobytes()) for m,Q,n in w.F],occ.round(4).tobytes(),lamps])+stamp(H+'/world3.py',H+'/trace.c').encode()).hexdigest(); cp=f'{CK}/light{i}.pkl'; old=pickle.load(open(cp,'rb')) if os.path.exists(cp) else (None,)
    if old[0]==key: _,I,w.luv,w.page,w.density=old
    else: I=w.bake(occ,lamps=lamps); pickle.dump((key,I,w.luv,w.page,w.density),open(cp,'wb'))
    # how bright it is where the cat goes and where things stand: one number for every block, at most three floors above each other
    r=world3.rules(w,TY); lo,hi=w.bounds; x0,z0=int(np.floor(lo[0])),int(np.floor(lo[2])); nx,nz=int(np.ceil(hi[0]))-x0,int(np.ceil(hi[2]))-z0; up=[(np.array(t),n) for t,n,fl,m in w.S if n[1]>.3]; F=[[] for _ in range(nx*nz)]
    for t,n in up:
        a,b=np.floor(t.min(0)-[x0,0,z0]-.5).astype(int),np.ceil(t.max(0)-[x0,0,z0]-.5).astype(int); gx,gz=np.meshgrid(np.arange(max(0,a[0]),min(nx-1,b[0])+1),np.arange(max(0,a[2]),min(nz-1,b[2])+1)); X,Z=gx+x0+.5,gz+z0+.5; ok=np.ones(X.shape,bool)
        for k in range(len(t)): p,q=t[k],t[(k+1)%len(t)]; ok&=(q[0]-p[0])*(Z-p[2])-(q[2]-p[2])*(X-p[0])<=1e-6
        y=t[0][1]-(n[0]*(X-t[0][0])+n[2]*(Z-t[0][2]))/n[1]; [F[a_*nx+b_].append(float(c)) for a_,b_,c in zip(gz[ok],gx[ok],y[ok])]
    P=[];J=[]
    for j,L in enumerate(F):
        L=sorted(L); L=[y for k,y in enumerate(L) if k==len(L)-1 or L[k+1]-y>1.2][-3:]; P+=[(j%nx+x0+.5,y+.75,j//nx+z0+.5) for y in L]; J+=[(j,k) for k in range(len(L))]
    P=np.array(P); N=np.tile([[0,1.,0]],(len(P),1)); b=w.shine(P,N,np.ones(len(P)),occ,24,lamps).mean(1); ref=.88*(world3.rgb(world3.SKY[w.theme][1]).mean())+.78*.8*world3.rgb(world3.SKY[w.theme][0]).mean() if not(w.inside or w.theme==4) else .80 if w.theme==0 else .60; gr=np.zeros((nx*nz,3,2),np.int16)-[[[32000,0]]]*1; gr=gr.astype(np.int16)
    for (j,k),p,v in zip(J,P,b): gr[j,k]=(round((p[1]-.75)*128),round(256*np.clip(v/ref,.35,1.25)))
    pp=np.array([(x,y+.9*s,z) for m,x,y,z,yaw,s,big in w.props] or [(0,0,0)]); d=np.array([.42,.45,.43]); pv=[]
    for (m,x,y,z,yaw,s,big) in w.props: j=int(np.clip(z-z0,0,nz-1))*nx+int(np.clip(x-x0,0,nx-1)); c=[a for a in gr[j] if a[1]>0]; pv.append(int(min(c,key=lambda a:abs(a[0]-y*128))[1]) if c else 256)
    # props stand in their own shade: ask a ring round them instead
    q=[];
    for (m,x,y,z,yaw,s,big) in w.props: P_,_=SHAPE[WORLD[w.theme][m]] if m<100 else (np.ones((1,3,3))*.3,0); r_=max(.6,np.abs(P_[...,[0,2]]).max()*s)+.4; hh=P_[...,1].max()*s*.6; q+=[(x+np.sin(a)*r_,y+hh,z+np.cos(a)*r_) for a in np.arange(8)*np.pi/4]
    if q: b=w.shine(np.array(q),np.tile([[0,1.,0]],(len(q),1)),np.ones(len(q)),occ,16,lamps).mean(1).reshape(-1,8); pv=[int(256*np.clip(np.sort(v)[4:].mean()/ref,.45,1.2)) for v in b]
    # rules with the light of each prop packed beside its size
    off=np.frombuffer(r[56-16+8:56-16+8+40],'<u4') if 0 else None; w.props=[(m,x,y,z,yaw,s,int(big)|v<<8) for (m,x,y,z,yaw,s,big),v in zip(w.props,pv)]; r=world3.rules(w,TY)
    g=world3.ground(w,size); assets.write(f'{R}c{i}.bin',r); assets.write(f'{R}g{i}.bin',g); assets.write(f'{R}h{i}.bin',struct.pack('<4i',x0,z0,nx,nz)+gr.astype('<i2').tobytes())
    D=(np.random.RandomState(1).rand(1024,1024,1)-.5); top=0
    for k in range(len(I)): assets.tex(f'{R}l{i}_{k}.tx',np.clip(I[k]*127.5+D*5,0,255),1024,1024,'rgb565',mip=False)
    if w.water is not None: assets.write(f'{R}w{i}.bin',water(w,gt,x0,z0,nx,nz))
    # the place from above
    W,Hh=270,140; vw=getattr(w,'view',None) or (lo[0],lo[2],hi[0],hi[2]); k=min(W/(vw[2]-vw[0]),Hh/(vw[3]-vw[1])); ox,oz=(vw[0]+vw[2])/2-W/2/k,(vw[1]+vw[3])/2-Hh/2/k; SS=3; X,Z=np.meshgrid((np.arange(W*SS)+.5)/SS/k+ox,(np.arange(Hh*SS)+.5)/SS/k+oz); mt=getattr(w,'maptop',1e9); keep=(gt[:,:,1].min(1)<mt)&(np.cross(gt[:,1]-gt[:,0],gt[:,2]-gt[:,0])[:,1]>1e-9); lv=np.array([l is not None for l in w.luv]); GL=[];GP=[]
    for (m,Q,n),l,pg in zip(w.F,w.luv,w.page):
        if w.mats[m]=='mist': continue
        for a,b,c in world3.tri(Q): GL.append(l[[a,b,c]] if l is not None else np.zeros((3,2))); GP.append(pg if l is not None else 9)
    GL=np.array(GL)[keep]; GP=np.array(GP)[keep]; mt_=gm[keep]; mu=gu[keep]; PT=[t for t,(m,*_) in zip(T,w.props)]; PC=C; pt=np.concatenate(PT) if PT else np.zeros((0,3,3)); pc=np.concatenate(PC) if PC else np.zeros((0,3)); kp=pt[:,:,1].max(1)<mt+2; pt,pc=pt[kp],pc[kp]; A=np.concatenate([gt[keep],pt]); o=np.stack([X,np.full_like(X,90.),Z],-1).reshape(-1,3).astype(np.float32); L=hd.clib(); import ctypes as ct
    if SKIPMAP: return i,w.name,w.count,round(w.density,2),len(I),[len(r)//1024,len(g)//1024],[g_[0] for g_ in w.gold],w.mats,None,w.theme,time.time()-t0
    L.cast.argtypes=[ct.c_void_p]*3+[ct.c_int]+[ct.c_void_p]*2; B=np.ascontiguousarray(A,np.float32); t=L.tree(B.ctypes.data,len(B)); I_=np.zeros(len(o),np.int32); bc=np.zeros((len(o),2),np.float32); d=np.tile(np.float32([[1e-5,-1,1e-5]]),(len(o),1)); L.cast(t,o.ctypes.data,d.ctypes.data,len(o),I_.ctypes.data,bc.ctypes.data); L.untree(t); wt=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); col=np.zeros((len(o),3)); hit=I_>=0; ng=keep.sum(); nr=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9
    for m in np.unique(mt_): s=hit&(I_<ng); s[s]=mt_[I_[s]]==m; uv=(mu[I_[s]]*wt[s][...,None]).sum(1); tx=TINY[w.mats[m]]; hh,ww=tx.shape[:2]; sz=size(w.mats[m]); col[s]=tx[np.clip(((uv[:,1]/sz[1])%1*hh).astype(int),0,hh-1),np.clip(((uv[:,0]/sz[0])%1*ww).astype(int),0,ww-1)]
    s=hit&(I_<ng); uv=(GL[I_[s]]*wt[s][...,None]).sum(1); pg=np.minimum(GP[I_[s]],len(I)-1); li=I[pg,np.clip(((1-uv[:,1])*1024).astype(int),0,1023),np.clip((uv[:,0]*1024).astype(int),0,1023)]; li=np.where(GP[I_[s]][:,None]==9,1,li); col[s]*=np.clip(li*1.05,.35,1.5); s=hit&(I_>=ng); col[s]=pc[I_[s]-ng]*255*(.62+.5*np.abs(nr[I_[s]])@np.array([[.2],[.7],[.2]]))
    yy=(A[np.maximum(I_,0),:,1]*wt).sum(1)
    if w.water is not None: s=hit&(yy<w.water); col[s]=col[s]*.35+panel3.C('58b4f0')*.65
    col=col.reshape(Hh,SS,W,SS,3); h_=hit.reshape(Hh,SS,W,SS).astype(float); a=h_.mean((1,3)); im=(col*h_[...,None]).sum((1,3))/np.maximum(h_.sum((1,3)),1)[...,None]
    c=panel3.course(COL[i],np.clip(im*1.08+6,0,255),a); panel3.save(f'{R}s{i}.tx',c); return i,w.name,w.count,round(w.density,2),len(I),[len(r)//1024,len(g)//1024],[g_[0] for g_ in w.gold],w.mats,(int((ox-25/k)*4096),int((oz-50/k)*4096),int(k/1.25*4096)),w.theme,time.time()-t0
def water(w,gt,x0,z0,nx,nz):
    """the surface of the water, one block to a square: clear and pale where it is shallow, a line of foam along the shore"""
    import ctypes as ct
    st=1.; w.lim=getattr(w,'lim',(-200,-200,200,200)); ax,az=max(x0,w.lim[0]-4),max(z0,w.lim[1]-4); bx,bz=min(x0+nx,w.lim[2]+4),min(z0+nz,w.lim[3]+4); far=w.theme==3; X=np.arange(np.floor(ax),np.ceil(bx)+.1,st); Z=np.arange(np.floor(az),np.ceil(bz)+.1,st); GX,GZ=np.meshgrid(X,Z); o=np.stack([GX+.003,np.full_like(GX,w.water),GZ+.002],-1).reshape(-1,3).astype(np.float32); L=hd.clib(); L.cast.argtypes=[ct.c_void_p]*3+[ct.c_int]+[ct.c_void_p]*2; B=np.ascontiguousarray(gt,np.float32); t=L.tree(B.ctypes.data,len(B))
    def shot(o,dy): I=np.zeros(len(o),np.int32); bc=np.zeros((len(o),2),np.float32); d=np.tile(np.float32([[1e-5,dy,1e-5]]),(len(o),1)); o=np.ascontiguousarray(o,np.float32); L.cast(t,o.ctypes.data,d.ctypes.data,len(o),I.ctypes.data,bc.ctypes.data); wt=np.stack([1-bc.sum(1),bc[:,0],bc[:,1]],1); y=(gt[np.maximum(I,0),:,1]*wt).sum(1); n=np.cross(gt[:,1]-gt[:,0],gt[:,2]-gt[:,0])[np.maximum(I,0),1]; return np.where(I>=0,abs(y-w.water),99.),n,I>=0
    dn,_,hd_=shot(o,-1); up,nu,hu=shot(o,1); dep=np.where(hu&(nu>0),-up,np.where(hd_,dn,8. if far else 30)).reshape(GX.shape); L.untree(t)      # a floor right above: land
    deep,shal=((np.array([24,112,196.]),np.array([84,206,222.])) if w.theme!=4 else (np.array([28,104,92.]),np.array([90,170,140.]))); k=np.clip(dep/3.2,0,1)[...,None]; c=(shal*(1-k)+deep*k)/255*(1. if w.theme!=4 else .8); fo=np.clip(1-np.clip(dep,0,9)/.42,0,1)*(dep>-.6); c=c*(1-fo[...,None]*.75)+fo[...,None]*.75; a=np.clip(.50+.36*k[...,0]+.25*fo,0,.92); V=[];pc=[];ls=[];ix=[]
    if any(q[0]=='king' for q in w.obj): c=1-.30*fo[...,None]*np.ones(3); a=np.ones_like(a)      # goo: thick, darker where it touches the wall
    def vert(x,z,c,a): V.append((x,0,z,x/4,-z/4,x/5.7+.3,z/5.7+.1,int(c[0]*255)|int(c[1]*255)<<8|int(c[2]*255)<<16|int(a*255)<<24)); return len(V)-1
    ok=~((dep[:-1,:-1]<0)&(dep[:-1,1:]<0)&(dep[1:,1:]<0)&(dep[1:,:-1]<0)); id_={}
    def at(j,i):
        if (j,i) not in id_: id_[j,i]=vert(X[i],Z[j],c[j,i],a[j,i])
        return id_[j,i]
    for J in range(0,ok.shape[0],16):
        for I in range(0,ok.shape[1],16):
            f=len(ix)
            for j in range(J,min(J+16,ok.shape[0])):
                for i in range(I,min(I+16,ok.shape[1])):
                    if ok[j,i]: p,q,r_,s_=at(j+1,i),at(j+1,i+1),at(j,i+1),at(j,i); ix+=[p,q,r_,p,r_,s_]
            if len(ix)>f: pc.append((X[I]+8,w.water,Z[J]+8,12.,len(ls),1)); ls.append((0,0,f,len(ix)-f))
    if far:                                                              # the open sea all round, out to where the painted one begins
        xs=[X[0]-170,X[0]-80,X[0]-30,X[0],X[-1],X[-1]+30,X[-1]+80,X[-1]+170]; zs=[Z[0]-170,Z[0]-80,Z[0]-30,Z[0],Z[-1],Z[-1]+30,Z[-1]+80,Z[-1]+170]; f=len(ix); g=np.array([[vert(x,z,deep/255,.90) for x in xs] for z in zs])
        for j in range(7):
            for i in range(7):
                if i==3 and j==3: continue
                ix+=[g[j+1,i],g[j+1,i+1],g[j,i+1],g[j+1,i],g[j,i+1],g[j,i]]
        pc.append((0,w.water,0,300.,len(ls),1)); ls.append((0,0,f,len(ix)-f))
    v=np.zeros(len(V),[('p','<f4',7),('c','<u4')]); v['p']=[q[:7] for q in V]; v['c']=[q[7] for q in V]; assert len(V)<65536
    return struct.pack('<8i',len(pc),len(ls),len(ix),len(V),0,0,0,0)+b''.join(struct.pack('<4i2hI',*[int(q*4096) for q in p[:4]],p[4],p[5],0) for p in pc)+b''.join(struct.pack('<2H2I',*l) for l in ls)+np.array(ix,'<u2').tobytes()+b'\0'*(len(ix)%2*2)+v.tobytes()
COL=[('58c0a0','2c8c80','f09820'),('78d050','309c40','2878e0'),('f8a050','d06030','d83840'),('50b4f8','1c70d0','e89830'),('a868d0','6c3ca4','e87830'),('88c0fc','4484dc','7050d0'),('7870c0','443c8c','389c68'),('b05870','702848','e0a020'),('58c0a0','2c8c80','f09820')]; SKIPMAP=0
def screens(i):
    if i==0: hud.font(R+'font.tx',O+'/gen/ui_gen.h')
    if i==1: hud.icons(R+'icons.tx')
    if i==2: assets.tex(R+'fx.tx',panel3.sparks(),64,64,'rgba4',mip=False); import shutil; [shutil.copy(H+'/../new/romfs/'+a,R+b) for a,b in [('halo.tx','halo.tx'),('hall.tx','bk6.tx')]+[(f'far{t}0.tx',f'bk{t}.tx') for t in range(6)]]      # the glow, and the paintings for the loading screens
    if i==3: l=panel3.logo(('SHAGGY','CAT 3DS')); assets.tex(R+'logo.tx',l.reshape(256,2,512,2,4).mean((1,3)),256,128,'rgba8',mip=False)
    if i==4: panel3.save(R+'title.tx',panel3.title()); panel3.save(R+'plain.tx',panel3.paper('58a8f8','2060d0'))
    print('screen',i,round(time.time()-T0),'s',flush=True)
def matjob(a): m,c=a; h,w=c.shape[:2]; return assets.tex(f'{R}m_{m}.tx',c,w//4,h//4,most=5)
if __name__=='__main__':
    only=[int(a) for a in sys.argv[1:] if a.isdigit()]; t0=time.time(); os.makedirs(R,exist_ok=True); os.makedirs(O+'/gen',exist_ok=True)
    MT=cached('mats3',stamp(H+'/mats3.py'),mats3.make); MT['mist']=mist(); SIZE={m:(c.shape[1]//4,c.shape[0]//4) for m,c in MT.items()}
    TINY={}
    for m,c in MT.items(): h,w=c.shape[:2]; f=min(8,h//8,w//8); TINY[m]=c[...,:3].reshape(h//f,f,w//f,f,3).mean((1,3))
    names=ITEMS+CAST+SC
    with Pool(4) as p: ML=p.map(model,sorted(names,key=lambda n:n not in('cat','king','tree')),1)
    SHAPE={m[0]:m[5] for m in ML if m[0] in SC}; print('models',round(time.time()-t0),'s; faces:',' '.join(f'{m[0]}:'+'/'.join(map(str,m[1])) for m in ML))
    with Pool(4) as p: A=p.map(course,only or [2,1,3,4,5,6,7,0,8],1); used=sorted({m for a in A for m in a[7]}|{'water','wood','goo'}); used=sorted(set(used)|{m+'n' for m in used if m[:3]=='win'})      # windows have a second picture for the night
    for a in sorted(A): print(*a[:6],round(a[10]),'s')
    with Pool(4) as p:
        q=p.map_async(matjob,[(m,MT[m]) for m in used],1); sk=p.map_async(sky3.make,[1,2,3,5],1) if not os.path.exists(R+'sky1.tx') or os.path.getmtime(R+'sky1.tx')<os.path.getmtime(H+'/sky3.py') else None; q.get()
        if sk: [assets.tex(f'{R}sky{t}.tx',sky3.half(c),1024,512) and assets.tex(f'{R}sky{t}n.tx',sky3.half(sky3.night(c,t)),1024,512) and os.utime(f'{R}sky{t}.tx') for t,c in zip((1,2,3,5),sk.get())]; [assets.tex(f'{R}{n}.tx',c,64,64,'rgba8',mip=False) for n,c in sky3.bodies()]
    k=stamp(H+'/hud.py',H+'/panel3.py',*TOOLS); kf=CK+'/screens3d'
    if not os.path.exists(kf) or open(kf).read()!=k or not os.path.exists(R+'logo.tx'):
        with Pool(4) as p: p.map(screens,range(5),1)
        open(kf,'w').write(k)
    ph=Image.open(next(p for p in(H+'/../../shaggycat-advance/tools/cat.jpg',hd.DS+'/cat.jpg') if os.path.exists(p))).convert('RGB'); w,h=ph.size; q=min(w/320,h/240); ph=ph.crop((int(w/2-160*q),int(h/2-120*q),int(w/2+160*q),int(h/2+120*q))).resize((320,240),Image.LANCZOS); panel3.save(R+'photo.tx',np.asarray(ph,float))
    if not only:
        t=['// made by tools/build_3d.py']; t.append('static const char *const MATS[]={'+','.join(f'"m_{m}.tx"' for m in used)+f'}};\n#define NMATS {len(used)}\n#define MIST {used.index("mist") if "mist" in used else 255}\n#define GOO {used.index("goo")}\n#define WATER {used.index("water")}\n#define WOOD {used.index("wood")}'); N=ITEMS+CAST[1:]+SC
        t.append('enum { '+', '.join('X_'+n for n in N)+' }; static const char *const MDL[]={'+','.join(f'"{n}"' for n in N)+'};'); t.append('static const short SCN[6][20]={'+','.join('{'+','.join('X_'+n for n in w+[w[-1]]*(20-len(w)))+'}' for w in WORLD)+'};')
        o='static const struct { int ox, oz, k; unsigned char nmat, ngold, npage; const unsigned char mat[24]; const char *name, *gold[8]; } COURSE[9]={'
        for a in sorted(A): o+='{%d,%d,%d,%d,%d,%d,{%s},"%s",{%s}},\n'%(*a[8],len(a[7]),len(a[6]),a[4],','.join(str(used.index(m)) for m in a[7]),a[1],','.join(f'"{g}"' for g in a[6]))
        t.append(o+'};'); t.append('static const unsigned char COURSET[9]={'+','.join(str(a[9]) for a in sorted(A))+'};'); t.append('static const int NEED[8]={'+','.join(map(str,courses.NEED))+'};'); t.append('static const char *const SIGNS[]={'+','.join('"'+s.replace('|','\\n')+'"' for s in courses.SIGNS)+'};'); t.append(lows('cat')); assets.write(O+'/gen/data.h','\n'.join(t).encode()+b'\n')
        assets.write(O+'/gen/sin.c',('#include <stdint.h>\nextern const int16_t SIN[1024]; const int16_t SIN[1024]={'+','.join(str(round(4096*math.sin(i*2*math.pi/1024))) for i in range(1024))+'};\n').encode())
    print(round(time.time()-t0),'s,',sum(os.path.getsize(R+f) for f in os.listdir(R))>>20,'MB')
