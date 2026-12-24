"""Scenery for the 3DS that the DS could only show as flat pictures or simple shapes: trees with real leaves, bushes, flowers, rocks. Everything stands upright."""
import hd,kit,functools,numpy as np,mats3 as MT
from kit import *
import props,scenery3d as S3
from props import *
from foes import coat,plain,when
from PIL import Image,ImageDraw
@functools.lru_cache(None)
def pic(n):
    P={'leaf':lambda:MT.leaves(21,'4cb83c',1500,17),'apple':lambda:MT.leaves(22,'48b440',1400,17),'pink':lambda:MT.leaves(23,'50b84c',1300,16,16,('ff9cc8','ffc4e0')),'fir':lambda:MT.leaves(24,'2c9464',1700,13),'bark':MT.bark,'wood':lambda:MT.planks(2,4,MT.C('c08850',.4),1,ends=False),'stone':lambda:MT.lit(MT.tone(MT.full(MT.C('a4a8c0',.2)),MT.noise(5,10,oct=5)*.16),MT.noise(6,9,oct=5,gain=.6)*22,.4,9,.5),'plank':lambda:MT.planks(3,8,MT.C('d8a060',.35),0)}
    return P[n]()/255
def tiled(n,nu,nv,k=1.,rot=0,up=.0,lo=.80,hi=1.10):
    """a surface from mats3 wrapped round a shape; darker where it looks down"""
    im=pic(n)
    def f(P,N,A,B):
        a,b=(A*nu,B*nv) if not rot else (B*nv,A*nu); x,y=np.floor((a%1)*512).astype(int)%512,np.floor(((1-b)%1)*512).astype(int)%512; c=im[y,x]*k; l=lo+(hi-lo)*smooth(-.7,.8,N[...,1]); return np.clip(c*l[...,None],0,1)
    return f
def lumpy(c,r,seed,amp=.14,f=2.6):
    """a ball with bulges, like a crown of leaves"""
    b=ball(c,r); c=np.array(c,float); r=np.array(r,float)
    def g(u,v): p=b(u,v); d=(p-c)/r; return c+(p-c)*(1+amp*(np.sin(d[...,0]*f*1.7+seed)*np.sin(d[...,1]*f*2.1+seed*1.7)*np.sin(d[...,2]*f*1.9+seed*2.3)*1.6+.35*np.sin(d[...,0]*7+seed*3)*np.sin(d[...,1]*6+d[...,2]*7)))[...,None]
    return g
@functools.lru_cache(None)
def sprig(kind):
    """a small branch with leaves, clear between them -> 256 x 256 x 4"""
    Z=4; n=64*Z; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.RandomState(4); base={'leaf':'4cb83c','fir':'2c9464','bush':'48b048'}[kind]; c=MT.C(base,.5)
    for i in range(34):
        t=i/34; a=r.rand()*6.283; q=(1-t)**.6*n*.33; x,y=n/2+np.sin(a)*q,n/2-np.cos(a)*q; l=n*(.17+.05*r.rand()); w=l*.36; T=np.linspace(0,1,10); W=np.sin(T*np.pi)**.8*w*(1.2-.45*T); ux,uy=np.sin(a),-np.cos(a); up=[(x+ux*l*s-uy*k,y+uy*l*s+ux*k) for s,k in zip(T-.2,W)]; dn=[(x+ux*l*s+uy*k,y+uy*l*s-ux*k) for s,k in zip(T-.2,W)]; md=[(x+ux*l*s,y+uy*l*s) for s in T-.2]; k=MT.tone(c,-.30*(1-t)+.16*t+(r.rand()-.5)*.12); I=lambda v:tuple(int(q) for q in np.clip(v,0,255))+(255,); d.polygon(up+dn[::-1],I(MT.tone(k,-.10))); d.polygon(md+up[::-1],I(MT.tone(k,.12))); d.line(md,I(MT.tone(k,-.24)),2)
    a=np.asarray(im,float)/255; return a
def card(kind):
    im=sprig(kind); n=im.shape[0]
    return lambda P,N,A,B:im[np.clip(((1-B)*n).astype(int),0,n-1),np.clip((A*n).astype(int),0,n-1)]
def sprigs(m,kind,C,n,size,seed,key='spr',low=-.35,share=None):
    """small branches that stick out of a crown; C: its balls (middle, reach)"""
    r=np.random.RandomState(seed); k=0; tries=0
    while k<n and tries<4000:
        tries+=1; c,a=C[r.randint(len(C))]; c,a=np.array(c,float),np.array(a,float); d=norm(r.randn(3))
        if d[1]<low: continue
        p=c+d*a*.99
        if any(np.linalg.norm((p-np.array(q))/np.array(b))<.93 for q,b in C if tuple(q)!=tuple(c)): continue
        o=norm(d/a); t=norm(np.cross(o,norm(r.randn(3)))); b=np.cross(o,t); z=size*(.8+.4*r.rand()); u=norm(o*.75+b*.66); q=p+o*z*.10; P=[q-t*z/2-u*z*.40,q+t*z/2-u*z*.40,q+t*z/2+u*z*.60,q-t*z/2+u*z*.60]; share=m.face(P,card(kind),(32,32),share=share,double=True)
        for e in m.lists.get(m.cur,[])[-2:]: e['N0']=np.broadcast_to(norm(o+V(0,.35,0)),e['P'].shape).copy()
        k+=1
    return share
def tree(at):
    m=Model(at); b=tiled('bark',2,2); m.surf(lathe([(.46,0),(.36,.10),(.30,.40),(.265,1.1),(.25,1.9),(.30,2.6),(.2,3.0)]),9,8,b,(32,48),sym=False)
    for q,R in(([(0,1.75,0),(.42,2.3,.10),(.80,2.75,.16)],[.13,.11,.07]),([(0,1.9,0),(-.42,2.4,.14),(-.78,2.75,.2)],[.12,.10,.07])): m.surf(limb(q,R),6,3,tiled('bark',1,1),(8,12),sym=False)
    C=[((0,3.55,0),(1.30,1.08,1.25)),((-.92,2.95,.22),(.86,.70,.80)),((.92,3.02,-.10),(.88,.74,.82)),((.12,2.92,.78),(.80,.62,.62)),((-.05,2.95,-.80),(.82,.64,.62))]; L=tiled('apple',2,1.2,lo=.62,hi=1.12); s=None
    for i,(c,r) in enumerate(C): s=m.surf(lumpy(c,r,i+2),10 if i==0 else 8,6 if i==0 else 5,L,(64,48),sym=False,share=s)
    sprigs(m,'leaf',C,44,.62,3); sh=None
    for c in((.62,3.86,1.02),(-.82,3.22,.88),(1.36,3.05,.52),(-.30,4.22,.86),(.42,2.86,1.36),(-1.52,3.02,-.22),(.85,3.55,-1.02),(-.62,3.45,-1.12),(1.10,3.9,-.35),(-.95,3.98,.1)): sh=m.surf(ball(c,(.135,.13,.135)),6,4,lambda P,N,A,B:over(over(mix('c01c2c','f04848',smooth(-.5,.9,N[...,1])),(N[...,0]*-.5+N[...,1]*.62+N[...,2]*.55)>.90,rgb('ffb8a8')),B>.95,rgb('704020')),(12,12),share=sh,sym=False,fine=1)
    m.shade=.8; return m
def bush(at):
    m=Model(at); C=[((0,.46,0),(.80,.66,.66)),((-.66,.30,.12),(.54,.46,.50)),((.66,.32,.06),(.54,.47,.50)),((.10,.28,.42),(.55,.42,.42))]; s=None
    for i,(c,r) in enumerate(C): s=m.surf(lumpy(c,r,i+5,.10),9,5,tiled('pink',2,1.1,lo=.60,hi=1.12),(64,48),sym=False,share=s)
    sprigs(m,'bush',C,26,.46,7,low=.05); m.shade=.8; return m
def petals(m,c,n,l,w,paint,tilt=20,M=None,share=None,cup=.12,tex=(12,16)):
    """a ring of petals round c, flower looking to +z before M"""
    M=np.eye(3) if M is None else M; t=np.radians(tilt)
    for i in range(n):
        a=2*pi*i/n; d=V(np.sin(a),np.cos(a),0); s=V(np.cos(a),-np.sin(a),0)
        def f(u,v,d=d,s=s): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); x=(u-.5)*2; wd=np.sin(np.clip(v*.93+.07,0,1)*pi)**.62*w; r=v*l; return np.asarray(c,float)+((r*np.cos(t))[...,None]*d+(x*wd)[...,None]*s+((r*np.sin(t)+cup*(v*v)*l-(1-x*x)*wd*.35))[...,None]*V(0,0,1))@M.T
        share=m.surf(f,2,3,paint,tex,sym=False,share=share,fine=1); m.surf(f,2,3,None,tex,sym=False,share=share,fine=1,flip=True)
    return share
def leaf(m,P,w,share=None,c=('58c048','2c8434'),tex=(12,24)):
    """a leaf that bends along points P"""
    L=limb(P,[1.]*len(P)); P=np.array(P,float)
    def mid(v): t=np.asarray(v,float)*(len(P)-1); i=np.clip(t.astype(int),0,len(P)-2); q=(t-i)[...,None]; return P[i]*(1-q)+P[i+1]*q
    d=norm(P[-1]-P[0]); s=norm(np.cross(V(0,1,0),d) if abs(d[1])<.97 else V(1,0,0)); up=norm(np.cross(d,s))
    def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); x=(u-.5)*2; wd=np.sin(np.clip(v*.94+.06,0,1)*pi)**.7*w; return mid(v)+(x*wd)[...,None]*s+(np.abs(x)*wd*.35)[...,None]*up
    p=lambda Q,N,A,B:over(mix(c[1],c[0],smooth(.02,.5,np.abs(A-.5))*.8+.2)*(1-.10*((B*9+np.abs(A-.5)*5)%1<.18))[...,None],np.abs(A-.5)<.05,rgb('a8e080'))
    share=m.surf(f,2,4,p,tex,sym=False,share=share,fine=1); m.surf(f,2,4,None,tex,sym=False,share=share,fine=1,flip=True); return share
def sunflower(at):
    m=Model(at); G=plain('4cac44','28743c'); m.surf(limb([(0,0,-.05),(.03,.8,-.08),(0,1.5,-.10),(0,1.86,-.05)],[.065,.055,.05,.05]),7,5,G,(8,24)); s=leaf(m,[(.02,.55,-.06),(.32,.86,.06),(.62,.88,.14),(.84,.70,.18)],.17); leaf(m,[(0,.78,-.06),(-.30,1.08,.05),(-.58,1.10,.14),(-.80,.94,.18)],.16,s); leaf(m,[(0,.3,-.05),(-.24,.52,.10),(-.46,.50,.24)],.13,s)
    M=rot(-12,0,0); c=V(0,1.90,.02); Y=lambda P,N,A,B:mix('f09c18','ffd838',smooth(.05,.6,B))*(1-.10*(np.abs(A-.5)<.07))[...,None]; q=petals(m,c,13,.44,.105,Y,14,M); petals(m,c-M@V(0,0,.03),13,.52,.10,None,4,M@rot(0,0,13.8),q)
    m.surf(moved(lathe([(.25,-.05),(.255,.03),(.20,.075),(.10,.085),(.004,.075)]),M@rot(90),c),12,4,lambda P,N,A,B:(lambda r,h:over(mix('5c3418','8c5828',smooth(.14,.25,r)),((np.sin(r*150+h*3)*np.sin(h*21))>.35),rgb('c88c3c')))(np.linalg.norm(P-c,axis=-1),np.arctan2(P[...,0],P[...,1]-1.9)),(24,20),sym=False); m.surf(moved(lathe([(.21,0),(.12,.07),(.004,.09)]),M@rot(-90),c-M@V(0,0,.04)),9,2,G,(12,8),sym=False); return m
def tulips(at):
    """a wooden box with flowers in it"""
    m=Model(at); m.box((0,.20,0),(2.2,.40,.80),tiled('plank',1,.25),(48,10),skip='d',paints={'t':lambda P,N,A,B:over(mix('5c3c28','7c5438',noise(P,9,3)),(np.abs(A-.5)>.47)|(np.abs(B-.5)>.42),rgb('d8a468'))}); sl=None; R=np.random.RandomState(2); G=plain('4cb048','2c7c3c'); st=None; bl={}
    for i in range(7):
        x=-.84+i*.28; z=(.13,-.14)[i%2]; h=.62+.22*R.rand(); st=m.surf(limb([(x,.36,z),(x+.02,.4+h*.5,z+.015),(x,.4+h,z)],[.030,.026,.03]),5,2,G,(4,12),share=st,fine=1)
        for e in(1,-1): sl=leaf(m,[(x,.38,z),(x+e*.09,.38+h*.45,z+.05),(x+e*.15,.38+h*.74,z+.07)],.055,sl,tex=(8,20))
        k=i%4; c,d=(('ec3c4c','a81c38'),('ffcc38','e08c18'),('f478b0','c43c80'),('b478e8','7840b0'))[k]; f=lathe([(.02,0),(.115,.05),(.145,.15),(.115,.27),(.10,.31)]); g=lambda u,v,f=f,x=x,z=z,h=h:(lambda p,u_,v_:p*np.stack([1+0*v_,1+.16*v_**3*np.cos(u_*2*pi*3),1+0*v_],-1)+V(x,.4+h-.02,z))(f(u,v),*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))); bl[k]=m.surf(g,9,5,lambda P,N,A,B,c=c,d=d:mix(d,c,smooth(.0,.6,B))*(1-.16*(np.abs(((A*3)%1)-.5)>.45))[...,None],(16,12),sym=False,share=bl.get(k)); m.surf(moved(lathe([(.10,0),(.004,.02)]),t=(x,.4+h+.20,z)),9,1,None,(16,12),sym=False,share=bl[k],fine=1)
    return m
def shroom(at):
    m=Model(at); S_=[(norm(V(*q)),k) for q,k in(((-.45,.55,.7),.955),((.35,.35,.85),.968),((.05,.95,.35),.950),((-.85,.15,.5),.972),((.85,.45,.35),.958),((-.05,.05,1.),.978),((.5,.7,-.6),.956),((-.6,.5,-.65),.960),((0,.2,-1.),.968))]
    m.surf(lathe([(.30,0),(.27,.08),(.19,.28),(.175,.5),(.19,.66)]),10,5,lambda P,N,A,B:mix('d8bca4','fff4e4',smooth(0,.5,B))*(1-.07*(((A*14)%1)<.3))[...,None],(24,16),sym=False)
    m.surf(lathe([(.17,.575),(.40,.555),(.60,.585)]),14,2,lambda P,N,A,B:mix('d8b8a0','fff0dc',(np.abs(((A*28)%1)-.5)*2)),(48,8),sym=False,flip=True)
    def cap(P,N,A,B): q=norm((P-V(0,.52,0))*V(1,1.2,1)); c=mix('c01c34','f44850',smooth(.0,.9,N[...,1])); return over(over(c,np.any([(q@s)>k-.012 for s,k in S_],0),rgb('d8405c')),np.any([(q@s)>k for s,k in S_],0),rgb('fffaf0'))
    m.surf(lathe([(.60,.585),(.655,.625),(.64,.72),(.54,.88),(.36,1.02),(.17,1.085),(.004,1.10)]),14,8,cap,(64,40),sym=False); return m
def pine(at):
    m=Model(at); m.surf(lathe([(.34,0),(.24,.12),(.20,.5),(.17,1.0)]),8,3,tiled('bark',2,1),(20,16),sym=False); s=None
    for i,(y,r,h) in enumerate(((.55,1.28,1.55),(1.38,1.06,1.40),(2.15,.82,1.30),(2.85,.56,1.05))):
        def f(u,v,y=y,r=r,h=h,i=i): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; k=1+.10*np.cos(a*9+i)*(1-v)**1.5; q=r*(1-v)**.86*k; return np.stack([np.sin(a)*q,y+h*v-.10*np.cos(a*9+i)*(1-v)**2+.14*(1-v)**4*0,np.cos(a)*q],-1)
        L=tiled('fir',4,1.2,lo=.6,hi=1.1); g=lambda P,N,A,B:over(over(L(P,N,A,B),B>.17+.13*np.abs(((A*9)%1)*2-1)+.05*np.sin(A*2*pi*4),rgb('c0d4f4')),B>.205+.13*np.abs(((A*9)%1)*2-1)+.05*np.sin(A*2*pi*4),rgb('fbfdff'))
        s=m.surf(f,18,4,g,(72,44),sym=False,share=s,fine=1); m.surf(lathe([(.10,y+.30),(r*.62,y+.16),(r*1.0,y+.0)]),18,2,lambda P,N,A,B:mix('144c3c','28785c',B),(16,8),sym=False,flip=True,fine=1)
    m.shade=.8; return m
def boulder(seed,w=.85,h=.62,d=.72):
    def f(u,v):
        p=ball((0,0,0),(1,1,1))(u,v); r=np.random.RandomState(seed); q=np.full(p.shape[:-1],9.)
        for i in range(17): n=norm(r.randn(3)); q=np.minimum(q,(.86+.14*r.rand())/np.maximum(p@n,.05))
        q=np.minimum(q,1.22); return p*q[...,None]*V(w,h,d)*.92+V(0,h*.56,0)
    return f
def rock(at,snow=False):
    m=Model(at); s=tiled('stone',2,1); g=lambda P,N,A,B:over(s(P,N,A,B),N[...,1]>.62+.16*np.sin(P[...,0]*9)*np.sin(P[...,2]*8),rgb('f8fcff')) if snow else over(s(P,N,A,B),(N[...,1]>.80)&(noise(P,5,2)>.35),rgb('78b858'))
    q=m.surf(boulder(3),16,11,g,(64,48),sym=False,fine=1); m.surf(moved(boulder(5,.42,.34,.40),t=(.56,0,.46)),11,7,g,(32,24),sym=False,fine=1); m.surf(moved(boulder(8,.30,.24,.28),t=(-.52,0,.56)),10,6,g,(24,16),sym=False,fine=1); return m
def rocks(at): return rock(at,True)
def palm(at):
    m=Model(at); P=[(0,0,0),(0,1.1,0),(0,2.2,0),(0,3.2,0)]; m.surf(limb(P,[.26,.19,.16,.15]),9,12,lambda Q,N,A,B:mix('8c5c34','c08c54',np.abs(((B*13)%1)-.5)*2)*(1-.25*(((B*13)%1)<.16))[...,None],(24,48),sym=False); t=V(0,3.22,0); s=None
    for i in range(9): a=i*2*pi/9+.2; d=V(np.sin(a),0,np.cos(a)); l=1.5+.2*(i%2); u=.55 if i%2 else .30; s=frond(m,[t+d*.05,t+d*l*.4+V(0,u,0),t+d*l*.8+V(0,u*.55,0),t+d*l+V(0,-.35,0)],.34,s)
    for i in range(3): a=i*2.1+.4; m.surf(ball(t+V(np.sin(a)*.19,-.12,np.cos(a)*.19),(.14,.155,.14)),7,5,plain('8c5830','54301c'),(8,8),fine=1)
    return m
def frond(m,P,w,share):
    P=np.array(P,float); d=norm((P[-1]-P[0])*V(1,0,1)); s=V(d[2],0,-d[0])
    def mid(v): t=np.asarray(v,float)*(len(P)-1); i=np.clip(t.astype(int),0,len(P)-2); q=(t-i)[...,None]; q=q*1.; return P[i]*(1-q)+P[i+1]*q
    def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); x=(u-.5)*2; wd=w*np.sin(np.clip(v*.9+.1,0,1)*pi)**.5; return mid(v)+(x*wd)[...,None]*s-(np.abs(x)**1.5*wd*.6)[...,None]*V(0,1,0)
    def p(Q,N,A,B): x=np.abs(A-.5)*2; t=(B*15-x*1.6)%1; ed=1-.55*B**4; a=((t<.74)|(x<.16))&(x<ed); c=mix('2c9444','80d458',smooth(.1,.9,x)*.6+.3*(t/.74)); c=over(c,x<.07,rgb('c0e078')); return np.concatenate([c,a[...,None]*1.],-1)
    share=m.surf(f,4,8,p,(28,64),sym=False,share=share,fine=1); m.surf(f,4,8,None,(28,64),sym=False,share=share,fine=1,flip=True); return share
def tuft(at):
    """a tuft of grass with a few flowers: many of them stand about, so it is small"""
    m=Model(at); r=np.random.RandomState(6); im=tuftpic(); p=lambda P,N,A,B:im[np.clip(((1-B)*256).astype(int),0,255),np.clip((A*256).astype(int),0,255)]; s=None
    for i in range(3):
        a=i*pi/3+.2; d=V(np.cos(a),0,np.sin(a))*.42; s=m.face([-d,d,d+V(0,.62,0),-d+V(0,.62,0)],p,(32,32),share=s,double=True)
        for e in m.lists.get(m.cur,[])[-2:]: e['N0']=np.broadcast_to(V(0,1.,0),e['P'].shape).copy()
    m.shade=.25; return m
@functools.lru_cache(None)
def tuftpic():
    n=512; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); r=np.random.RandomState(3); c=MT.C('5cc440',.55); I=lambda v:tuple(int(q) for q in np.clip(v,0,255))+(255,)
    for i in range(46): t=i/46; x=n*(.14+.72*r.rand()); l=n*(.45+.42*r.rand())*(1-.8*abs(x/n-.5)); b=(x/n-.5)*.9+r.randn()*.18; T=np.linspace(0,1,9); px=x+np.sin(b*T*1.5)*l*T; py=n-l*T; w=13*(1-T)**.8; k=MT.tone(c,-.32*(1-t)+.14*t+(r.rand()-.5)*.1); d.polygon(list(zip(px-w,py))+list(zip(px+w,py))[::-1],I(k)); d.polygon(list(zip(px,py))+list(zip(px+w,py))[::-1],I(MT.tone(k,.10)))
    for x,y,f in((150,170,'ffffff'),(330,120,'fff08c'),(250,250,'ffc4dc')):
        d.line([(x*.8+n*.1,n),(x,y)],I(MT.tone(c,-.1)),7); [d.ellipse([x+np.sin(j*1.257)*24-20,y-np.cos(j*1.257)*24-20,x+np.sin(j*1.257)*24+20,y-np.cos(j*1.257)*24+20],I(MT.C(f,.3))) for j in range(5)]; d.ellipse([x-14,y-14,x+14,y+14],(248,196,64,255))
    a=np.asarray(im.resize((256,256),3),float)/255; a[...,3]=a[...,3]>.45; return a
# ------------------------------------------------------------------ houses: stone foot, corner posts, windows with frames and shutters that stand out, a porch, a roof of overlapping rows. front: +z
@functools.lru_cache(None)
def mat(n):
    if n.startswith('roof:'): _,c,s=n.split(':'); return MT.roof(c,int(s))/255
    if n.startswith('wall:'): return MT.plaster(n[5:],12)/255
    return MT.one(n)[n]/255
def world(n,k=.25,gain=1.,ofs=(0,0),ao=None):
    """a material laid over a shape by its place in blocks, k pictures to a block; ao(P) darkens"""
    im=mat(n); h,w=im.shape[:2]
    def f(P,N,A,B):
        n_=np.abs(N); a=np.where(n_[...,0]>.7,P[...,2],P[...,0])*k+ofs[0]; b=np.where((n_[...,1]>.9),P[...,2],P[...,1])*k*(w/h)+ofs[1]; x,y=((a%1)*w).astype(int)%w,(((1-b)%1)*h).astype(int)%h; c=im[y,x]*gain; return np.clip(c*(ao(P)[...,None] if ao else 1),0,1)
    return f
def trim(c,lo=None): c=rgb(c); return lambda P,N,A,B:np.broadcast_to(c,P.shape)*(1-.13*((np.minimum(A,1-A)<.06)|(np.minimum(B,1-B)<.06)))[...,None]*(.80+.22*smooth(-.8,.9,N[...,1]))[...,None]
def glass_(lit,cur):
    """a pane with sky in it, light streaks, curtains"""
    a,b=('58b4f0','d0f0ff') if not lit else ('ffb040','fff0b0')
    def f(P,N,A,B):
        c=mix(a,b,smooth(.95,.05,B)); s=(A*1.1+B)%1; c=over(c,((s>.40)&(s<.50))|((s>.55)&(s<.585)),mix(rgb(b),(1,1,1),.6)); q=np.abs(A-.5)*2; e=.52+.30*(1-B)**.7 if 0 else .50+.34*np.abs(B-.0)**0*(1-np.clip(B,0,1))**1.4; d=q>e; fold=.88+.12*np.sin(q*34); return over(c,d,rgb(cur)*fold[...,None])*(1-.28*(B>.93))[...,None]
    return f
def window3(m,x,y,z,w,h,ry=0,lit=False,cur='ffd8e0',fr='fffaf0',shut=None,box=False,sh={},dep=.09):
    """a window on a wall that faces +z, turned by ry round the middle of the house"""
    R=rot(0,ry); c=lambda a,b,d:R@V(x+a,y+b,z+d); F=trim(fr); q=lambda k,ct,sz,p,tex,**e:sh.__setitem__(k,m.box(c(*ct),sz,p,tex,M=R,share=dict(sh[k]) if k in sh else None,**e))
    P=[c(a*w/2,b*h/2,.012) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; sh['gl']=m.face(P,glass_(lit,cur),(24,28),share=sh.get('gl'))
    for s in(-1,1): q('fv',(s*(w/2+.035),0,dep/2-.01),(.11,h+.02,dep+.02),F,(4,16),skip='bd'); q('fh',(0,s*(h/2+.035),dep/2-.012),(w+.18,.11,dep+.016),F,(16,4),skip='b')
    q('mv',(0,0,.025),(.055,h,.05),F,(4,12),skip='btd'); q('mh',(0,.02,.022),(w,.05,.05),F,(12,4),skip='brl'); q('sill',(0,-h/2-.12,.09),(w+.40,.09,.24),F,(20,4),skip='b')
    if shut:
        U=lambda P,N,A,B:rgb(shut)*(.74+.34*((B*9)%1))[...,None]*(1-.0*A)[...,None] if 0 else over(rgb(shut)*(.80+.28*((B*9)%1))[...,None],(np.abs(A-.5)>.36)|(np.abs(B-.5)>.44)|(np.abs(B-.5)<.03),rgb(shut)*1.08)
        for s in(-1,1): q('sh',(s*(w/2+.27),0,.045),(.34,h+.10,.075),U,(14,30),skip='b')
    if box:
        W=lambda P,N,A,B:over(rgb('b87440')*(.86+.18*np.sin(A*50+3*np.sin(B*5)))[...,None],np.abs(B-.5)>.40,rgb('d89458')); q('bx',(0,-h/2-.29,.20),(w+.26,.24,.30),W,(24,8),skip='b')
        for i,(X,cc) in enumerate(((-.42,'f04858'),(-.21,'ffd040'),(0,'f880b8'),(.21,'f04858'),(.42,'ffd040'))): X*=w/.9; sh['lf']=m.surf(moved(ball((0,0,0),(.13,.12,.12)),R,c(X,-h/2-.13,.20)),6,4,tiled('pink',1,.6,lo=.62,hi=1.1),(16,12),sym=False,share=sh.get('lf'),fine=1); k='b'+cc; sh[k]=m.surf(moved(ball((0,0,0),(.075,.07,.07)),R,c(X+.05*(i%2*2-1),-h/2-.02,.27)),6,4,(lambda cc:lambda P,N,A,B:over(mix(rgb(cc)*.78,cc,smooth(-.4,.7,N[...,1])),B>.80,rgb('ffe890') if cc!='ffd040' else rgb('d88020')))(cc),(8,8),sym=False,share=sh.get(k),fine=1)
def roof3(m,hx,z1,y0,y1,p,n=5,th=.13,snow=None,under='6c4030',edge='fff4e4'):
    """two slopes along x, each of n rows that lie over the next one. hx: half length, z1: half width at the eaves"""
    s_=np.hypot(z1,y1-y0); u=V(0,(y1-y0)/s_,-z1/s_); nn=V(0,z1/s_,(y1-y0)/s_); sh={}; E=trim(edge); un=lambda P,N,A,B:rgb(under)*(.72+.10*np.sin(P[...,0]*26))[...,None]
    for k in(1,-1):
        X=lambda a:V(a*k,0,0); K=lambda v:v*V(1,1,k); o=V(0,y0,z1)
        for i in range(n):
            a,b=s_*i/n,s_*(i+1)/n+(.05 if i<n-1 else 0); lo=nn*(.095 if i else .11); q0=o+u*(a-.03)+lo; q1=o+u*b+nn*.03; P=[X(-hx)+K(q0),X(hx)+K(q0),X(hx)+K(q1),X(-hx)+K(q1)]; sh['t%d'%i]=m.face(P,p(i),(128,20),share=sh.get('t%d'%i)); f0=o+u*(a-.03)+nn*(.0 if i else -.05)
            sh['l%d'%(i>0)]=m.face([X(-hx)+K(f0),X(hx)+K(f0),X(hx)+K(q0),X(-hx)+K(q0)],(lambda P_,N,A,B:p(i)(P_,N,A,B)*.72) if not(snow and i==0) else (lambda P_,N,A,B:mix('b8d0f4','e8f2ff',B)),(64,4),share=sh.get('l%d'%(i>0)))
            for s in(1,-1): Q=[X(s*hx)+K(v) for v in(o+u*a+nn*-.02,o+u*b+nn*-.02,q1,q0)]; Q=Q if s==1 else Q[::-1]; sh['e']=m.face(Q,lambda P_,N,A,B:np.broadcast_to(rgb('c8dcf8' if snow else '903028' if snow is None else 'a87030'),P_.shape)*1.,(4,4),share=sh.get('e'))
        lo_=o-nn*.05; hi_=V(0,y1,0)-nn*.05; sh['un']=m.face([X(hx-.02)+K(lo_),X(-hx+.02)+K(lo_),X(-hx+.02)+K(hi_),X(hx-.02)+K(hi_)],un,(24,12),share=sh.get('un'))
        for s in(1,-1):                                                      # the board along the gable: front, below, back
            a0,a1=o-nn*.13-u*.02,o+nn*.01-u*.02; b0=V(0,y1,0)-V(0,.13*s_/z1,0); b1=V(0,y1+.01,0); x0,x1=s*(hx-.12),s*(hx+.035)
            for (g,xx) in(((a0,b0,b1,a1),x1),((a0,b0,b1,a1),x0)): out=(xx==x1); Q=[V(xx,0,0)+K(v) for v in g]; Q=Q if (s*k*(1 if out else -1))>0 else Q[::-1]; m_='bb'; sh[m_]=m.face(Q,lambda P_,N,A,B:rgb(edge)*np.ones(P_.shape)*.96,(8,4),share=sh.get(m_))
            Q=[V(x1,0,0)+K(a0),V(x0,0,0)+K(a0),V(x0,0,0)+K(b0),V(x1,0,0)+K(b0)]; Q=Q if s*k<0 else Q[::-1]; sh['bu']=m.face(Q,lambda P_,N,A,B:rgb(edge)*np.ones(P_.shape)*.74,(4,4),share=sh.get('bu')); Q=[V(x1,0,0)+K(a1),V(x0,0,0)+K(a1),V(x0,0,0)+K(a0),V(x1,0,0)+K(a0)]; Q=Q if s*k<0 else Q[::-1]; sh['bb2']=m.face(Q,lambda P_,N,A,B:rgb(edge)*np.ones(P_.shape)*.9,(4,4),share=sh.get('bb2'))
def rows3(c,seed,n):
    def p(i):
        im=mat(f'roof:{c}:{seed}'); h,w=im.shape[:2]
        def f(P,N,A,B): x=((P[...,0]*.5+i*.13)%1*w).astype(int)%w; y=(((1.785-B*.97)*.125+i%2*.125)%1*h).astype(int)%h; return np.clip(im[y,x]*(.70+.42*smooth(0,.7,1-np.abs(B-.28)*1.3))[...,None],0,1)
        return f
    return p
def house3(at,wall,roofc,shut,doorc,kind='plaster',lit=False,seed=1):
    m=Model(at); snow=kind=='log'; sh={}; n=5; T='fffaf0' if kind!='log' else 'e8c088'
    ao=lambda P:.70+.30*smooth(.3,1.1,P[...,1])*(1-.42*smooth(2.25,2.72,P[...,1])*(np.abs(P[...,2])>1.4))
    if kind=='plaster': W=world('wall:'+wall,.25,ao=ao)
    elif kind=='board':
        b_=rgb(wall); W=lambda P,N,A,B:np.clip((b_*(1-.12*hash2(np.floor(P[...,1]/.24),0*P[...,1].astype(int),4)[...,None])+.0)*(.86+.18*((P[...,1]/.24)%1)-.34*(((P[...,1]/.24)%1)<.09))[...,None]*(1+.035*np.sin(P[...,0]*5+P[...,2]*5+np.sin(P[...,1]*47)*3))[...,None]*ao(P)[...,None],0,1)
    else: b_=rgb(wall); W=lambda P,N,A,B:np.broadcast_to(b_*.5,P.shape)*1.
    m.box((0,1.55,0),(4,2.45,3),W,(128,72) if kind!='log' else (8,8),skip='td'); gy=lambda z:4.52-abs(z)/1.95*2.0
    for s in(1,-1): m.face([(s*2,2.70,s*1.5),(s*2,2.70,-s*1.5),(s*2,4.42,-s*.02),(s*2,4.42,s*.02)],W if kind!='log' else tiled('plank',1.5,1,rot=1),(64,40),share=sh.get('ga')); 
    m.box((0,.19,0),(4.22,.42,3.22),world('stone',.5,ao=lambda P:.72+.30*smooth(0,.4,P[...,1])),(80,16),skip='d')      # the foot
    if kind!='log':
        for x in(-1,1):
            for z in(-1,1): sh['cp']=m.box((x*1.96,1.58,z*1.46),(.20,2.40,.20),trim(T),(6,40),skip='td',share=sh.get('cp'))
        for s in(1,-1): sh['bd']=m.box((0,2.62,s*1.50),(3.9,.16,.10),trim(T),(48,5),skip='brl' if s>0 else 'frl',share=sh.get('bd')); sh['be']=m.box((s*2.0,2.68,0),(.10,.15,3.0),trim(T),(5,5),skip='fb',share=sh.get('be'))
    else:
        L=tiled('bark',1,3,lo=.72,hi=1.15); L2=lambda P,N,A,B:np.clip(rgb(wall)*(.80+.30*smooth(-.6,.8,N[...,1]))[...,None]*(.90+.13*np.sin(A*38+np.sin(B*9)*2+3))[...,None],0,1); R_=lambda P,N,A,B:(lambda r:over(mix('d8a868','f0cc90',(np.sin(r*110)*.5+.5)),r>.125,rgb('7c4c28')))(np.hypot(P[...,1]-np.floor((P[...,1]-.40)/.29)*.29-.40-.145,P[...,2]-np.sign(P[...,2])*1.5))
        for i in range(8):
            y=.545+i*.29
            for s in(1,-1):
                sh['lx']=m.surf(limb([(-2.32,y,s*1.5),(2.32,y,s*1.5)],[.152,.152],ref=(0,0,s)),8,1,L2,(8,72),sym=False,share=sh.get('lx'),fine=1); y2=y+(.145 if i<7 else 0)
                if i<7: sh['lz']=m.surf(limb([(s*2.,y2,-1.84),(s*2.,y2,1.84)],[.152,.152],ref=(s,0,0)),8,1,L2,(8,56),sym=False,share=sh.get('lz'),fine=1)
                for e in(1,-1):
                    C=V(e*2.325,y,s*1.5); ring=lambda P,N,A,B,C=C:(lambda r:over(mix('d8a868','f4d49c',np.sin(r*120)*.5+.5),r>.128,rgb('7c4c28')))(np.linalg.norm(P-C,axis=-1)); sh['ex']=m.surf(moved(lathe([(.152,0),(.001,.004)]),rot(0,0,-90*e),C),8,1,(lambda P,N,A,B:mix('e8bc7c','b07c44',(np.sin(B*16)*.5+.5))*(1-.35*(B<.14))[...,None]),(16,16),sym=False,share=sh.get('ex'),fine=1)
                    if i<7: C2=V(s*2.,y2,e*1.845); sh['ex']=m.surf(moved(lathe([(.152,0),(.001,.004)]),rot(90*e),C2),8,1,None,(16,16),sym=False,share=sh['ex'],fine=1)
    off=.13 if snow else 0; sw={}; cur='ffd8e0' if kind=='plaster' else 'f4e4b0' if kind=='board' else 'e86058'
    for x in(-1.22,1.22): window3(m,x,1.62,1.5+off,.74,.90,0,lit,cur,T,shut,not snow,sw)
    for r in(90,-90): window3(m,0,1.62,2.0+off,.82,.90,r,lit,cur,T,shut,False,sw)
    window3(m,0,1.62,1.5+off,.90,.90,180,lit,cur,T,shut,False,sw)
    for r in(90,-90):                                                     # a round window in the gable
        R=rot(0,r); C=R@V(0,3.42,2.0); sh['rw']=m.surf(moved(lathe([(.25,0),(.001,.0)]),R@rot(90),C+R@V(0,0,.02)),12,1,lambda P,N,A,B:mix('ffc858' if lit else '6cc0f4','fff0b8' if lit else 'd4f0ff',smooth(-.2,.2,P[...,1]-3.42)),(16,8),sym=False,share=sh.get('rw')); sh['rf']=m.surf(moved(lathe([(.36,-.02),(.36,.07),(.25,.09),(.245,.0)]),R@rot(90),C),14,3,trim(T),(24,8),sym=False,share=sh.get('rf'),fine=1)
    # door: frame, leaf, step, a little roof on two brackets
    z=1.5+off; F=trim(T); D=rgb(doorc)
    def leaf_(P,N,A,B):
        c=np.broadcast_to(D,P.shape)*(1-.10*(((A*5)%1)<.10))[...,None]*(.90+.12*B)[...,None]; g=(np.hypot((A-.5)*1.05,(B-.74)*2.0)<.25); fr=(np.hypot((A-.5)*1.05,(B-.74)*2.0)<.31); c=over(c,fr,rgb(T)); c=over(c,g,mix('ffb848' if lit else '58b4f0','fff4c0' if lit else 'd8f4ff',smooth(.95,.55,B))); c=over(c,g&((np.abs(A-.5)<.03)|(np.abs(B-.74)<.014)),rgb(T)); p=(np.abs(A-.5)<.30)&(np.abs(B-.27)<.17); q=(np.abs(A-.5)<.25)&(np.abs(B-.27)<.145); return over(c,p&~q,D*.72)
    m.box((0,1.26,z+.02),(.86,1.74,.08),leaf_,(40,80),skip='btd'); [m.box((x,1.28,z+.05),(.13,1.80,.17),F,(5,40),skip='bd') for x in(-.49,.49)]; m.box((0,2.20,z+.05),(1.12,.14,.18),F,(28,5),skip='b'); m.surf(ball((.30,1.18,z+.10),(.055,.055,.055)),7,5,plain('ffd058','c08820'),(8,8),fine=1)
    m.box((0,.13,z+.42),(1.30,.26,.72),world('stone',.5),(32,16),skip='bd'); m.box((0,.09,z+.88),(1.05,.17,.34),world('stone',.5),(24,8),skip='bd')
    a=[]
    for s in(1,-1):
        A_,B_=V(s*.86,2.42,0),V(0,2.86,0); th=V(0,.10,0); Z0,Z1=V(0,0,z-.10),V(0,0,z+.74); q=[A_+th+Z1,A_+th+Z0,B_+th+Z0,B_+th+Z1] if s>0 else [A_+th+Z0,A_+th+Z1,B_+th+Z1,B_+th+Z0]; pr=(lambda P,N,A,B:rows3(roofc,seed,n)(0)(P[...,::-1]*1.,N,A,(B*3)%1)) if not snow else (lambda P,N,A,B:mix('d0e0fa','fdfeff',smooth(0,.5,B)))
        sh['pt']=m.face(q,pr,(32,32),share=sh.get('pt')); q=[A_+Z0,A_+Z1,B_+Z1,B_+Z0] if s>0 else [A_+Z1,A_+Z0,B_+Z0,B_+Z1]; sh['pu']=m.face(q,lambda P,N,A,B:rgb('8c5c38')*np.ones(P.shape)*.8,(4,4),share=sh.get('pu')); q=[A_+Z1,A_+Z1+th,B_+Z1+th,B_+Z1]; q=q[::-1] if s<0 else q; sh['pf']=m.face(q if 0 else q,lambda P,N,A,B:rgb(T)*np.ones(P.shape),(8,4),share=sh.get('pf')); q=[A_+Z1,A_+Z0,A_+Z0+th,A_+Z1+th]; q=q if s>0 else q[::-1]; sh['ps']=m.face(q,lambda P,N,A,B:rgb(T)*np.ones(P.shape)*.86,(4,4),share=sh.get('ps'))
        sh['br']=m.surf(limb([(s*.66,1.92,z+.02),(s*.66,2.10,z+.34),(s*.66,2.50,z+.52)],[.05,.05,.05]),5,3,plain(T,'b89870'),(4,8),share=sh.get('br'),fine=1)
    P=[(-.84,2.45,z+.66),(.84,2.45,z+.66),(0,2.88,z+.66),(0,2.88,z+.66)]; m.face(P,F if 0 else (lambda P,N,A,B:rgb(T)*np.ones(P.shape)*.9),(8,8))
    if snow:
        roof3(m,2.45,1.98,2.50,4.58,lambda i:(lambda P,N,A,B:rgb('8c5c3c')*np.ones(P.shape)),2,edge='c88c50',snow=False)
        for k in(1,-1):                                                      # one thick blanket of snow, soft and wavy at the eaves
            def bl(u,v,k=k):
                u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); x=(u-.5)*4.98*k; e=.05*np.sin(x*2.6+k)+.035*np.sin(x*5.3+2); t=np.clip((v-.18)/.82,0,1); s_=np.clip(v/.18,0,1); z=(2.07+e)*(1-t)-0*t; y=4.90-(2.07+e)*(1-t)*1.052+.05*np.sin(x*1.7+t*4)*(1-t)*t*4; h=.0; r_=(1-s_); return np.stack([x,y-.21*r_**1.0-.0*h,(z+.05*np.sin(s_*pi)-.06*r_)*k],-1)
            m.surf(bl,20,9,lambda P,N,A,B:np.clip(mix('b4ccf4','ffffff',smooth(.02,.24,B))*(.975+.05*noise(P,2.2,3))[...,None],0,1),(72,40),sym=False,fine=1)
        for e in(1,-1):
            P=lambda y,z:(e*2.49,y,z)
            for k in(1,-1): Q=[P(2.50,2.05*k),P(2.72,2.09*k),P(4.90,0),P(4.60,0)]; Q=Q if e*k<0 else Q[::-1]; m.face(Q,lambda P,N,A,B:rgb('d4e4fc')*np.ones(P.shape),(4,4),double=True)
    else: roof3(m,2.45,1.98,2.52,4.62,rows3(roofc,seed,n),n,edge=T,snow=None if seed==1 else False)
    if not snow: m.surf(limb([(-2.5,4.70,0),(2.5,4.70,0)],[.13,.13],ref=(0,1,0)),9,1,(lambda P,N,A,B:rgb(roofc)*(.80+.25*(np.abs((P[...,0]*2.0)%1-.5)<.44))[...,None]*(.8+.3*smooth(-.4,.9,N[...,1]))[...,None]) if not snow else (lambda P,N,A,B:mix('d0e0fa','ffffff',smooth(-.4,.6,N[...,1]))),(12,64),sym=False)
    if not snow: [m.surf(moved(lathe([(.13,0),(.001,.02)]),rot(0,0,-90*s),V(s*2.5,4.70,0)),9,1,lambda P,N,A,B:(rgb('dce8fc') if snow else rgb(roofc))*np.ones(P.shape)*.9,(4,4),sym=False) for s in(1,-1)]
    # chimney with a coping stone and a pot
    m.box((1.25,4.32,-.70),(.56,1.60,.52),world('bricks',.5,ao=lambda P:.80+.22*smooth(3.7,4.3,P[...,1])),(24,56),skip='d'); m.box((1.25,5.14,-.70),(.74,.15,.70),world('stone',.5),(16,5),skip=''); m.surf(lathe([(.17,5.20),(.14,5.44),(.18,5.46),(.18,5.52),(.12,5.52),(.11,5.3)],c=(1.25,0,-.70)),9,5,plain('d87c4c','8c4428'),(16,12),fine=1)
    if snow:
        m.surf(ball((1.25,5.22,-.70),(.40,.10,.37)),9,5,plain('ffffff','b8ccf0'),(12,8),fine=1); I=None
        for i in range(13):
            for k in(1,-1): x=-2.3+i*.383+.07*np.sin(i*2.3+k); l=.20+.17*abs(np.sin(i*1.9+k)); I=m.surf(lathe([(.001,-l),(.03,-l*.45),(.055,.05)],c=(x,2.55,k*1.98)),5,2,lambda P,N,A,B:mix('8cc4f8','f4fbff',B),(4,8),sym=False,share=I,fine=1)
    m.shade=.9; return m
def cottage(at): return house3(at,'fff0d4','ec6454','4c9c6c','3c84d8')
def shack(at): return house3(at,'6cc4e0','f4b848','fff4e0','e8604c','board',seed=2)
def cabin(at): return house3(at,'b47c48','a85038','c8443c','4c8c5c','log',lit=True,seed=3)
# ------------------------------------------------------------------ the television on its cabinet
def tv(at):
    m=Model(at); w=tiled('wood',1.4,.5,rot=1,lo=.8,hi=1.1); dk='54301c'
    for x in(-1,1):
        for z in(-1,1): m.surf(lathe([(.05,0),(.085,.24)],c=(x*1.0,0,z*.36)),7,1,plain('8c5830',dk),(8,8),sym=False)
    m.box((0,.55,0),(2.4,.66,1.0),w,(64,20),skip='f',paints={'t':tiled('wood',1.4,.8,rot=1)}); FR=lambda P,N,A,B:rgb('c88c54')*(.92+.10*np.sin(A*30+B*4))[...,None]
    for y in(.25,.85): m.box((0,y,.485),(2.4,.07,.05),FR,(48,4),skip='b')
    for x in(-1.165,-.40,.40,1.165): m.box((x,.55,.485),(.07,.53,.05),FR,(4,16),skip='btd')
    m.face([(-.40,.27,.36),(.40,.27,.36),(.40,.83,.36),(-.40,.83,.36)],lambda P,N,A,B:mix('241410','482c1c',B),(16,8)); m.face([(-.40,.285,.36),(-.40,.285,.50),(.40,.285,.50),(.40,.285,.36)][::1],lambda P,N,A,B:rgb('7c5030')*np.ones(P.shape),(8,4)); m.box((0,.375,.40),(.58,.15,.14),lambda P,N,A,B:over(np.broadcast_to(rgb('3c4058'),P.shape)*1.,(np.abs(B-.6)<.14)&(np.abs(A-.4)<.30),rgb('10121c')),(24,8),skip='bd')      # a box with a slot
    for x in(-.78,.78):
        m.box((x,.55,.475),(.74,.56,.05),lambda P,N,A,B:over(rgb('b47840')*(.92+.12*np.sin(B*20+np.sin(A*6)))[...,None],(np.maximum(np.abs(A-.5)/.5,np.abs(B-.5)/.5)>.80)&(np.maximum(np.abs(A-.5)/.5,np.abs(B-.5)/.5)<.86),rgb('7c4824')),(28,20),skip='btd'); m.surf(ball((x-np.sign(x)*.24,.55,.525),(.04,.04,.04)),7,5,plain('ffd468','a87820'),(6,6),fine=1)
    m.box((0,.915,0),(2.52,.09,1.10),lambda P,N,A,B:rgb('d89c60')*(.90+.10*np.sin(P[...,0]*3+np.sin(P[...,2]*9)*1.2+P[...,2]*22))[...,None],(64,12)); 
    # the set itself: a case with round corners, deeper in the middle, a curved screen
    C=V(0,1.78,-.02); hw,hh=.98,.72
    def ring(x,y,z,e=5.): 
        def g(u): a=2*pi*u; c,s=np.sin(a),np.cos(a); return np.stack([np.sign(c)*np.abs(c)**(2/e)*x,np.sign(s)*np.abs(s)**(2/e)*y,np.full(np.shape(a),z)],-1)
        return g
    def stack(L):
        def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); t=v*(len(L)-1); i=np.clip(t.astype(int),0,len(L)-2); w_=(t-i)[...,None]; G=np.stack([ring(*q)(-u) for q in L]); I,J=np.indices(u.shape); return C+G[i,I,J]*(1-w_)+G[i+1,I,J]*w_
        return f
    case=lambda P,N,A,B:mix('8c3c34','e87060',smooth(-.6,.9,N[...,1]))*(1-.0*A)[...,None]; ivory=lambda P,N,A,B:mix('d0b898','fff4dc',smooth(-.7,.8,N[...,1]))
    m.surf(stack([(.001,.001,-.46),(.50,.38,-.46),(.62,.50,-.40),(.90,.66,-.24),(hw,hh,-.16),(hw,hh,.36),(hw-.05,hh-.05,.42)]),32,6,case,(96,48),sym=False,fine=1); m.surf(stack([(hw-.05,hh-.05,.42),(hw-.10,hh-.10,.425),(hw-.13,hh-.13,.40),(.001,.001,.40)]),32,3,ivory,(64,24),sym=False,fine=1);
    SC=V(-.19,.0,.40)
    def scr(k,z0,b):
        def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); p=ring(.60*k,.50*k,0,3.6)(-u)*(1-v)[...,None]; r2=(p[...,0]/.6)**2+(p[...,1]/.5)**2; return C+SC+p+np.stack([0*v,0*v,z0+b*(1-np.clip(r2,0,1.6)/1.6)],-1)
        return f
    def bez(u,v): L=[(.60,.50,.0),(.585,.485,.045),(.53,.43,.045),(.505,.405,.0)]; u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); t=v*3; i=np.clip(t.astype(int),0,2); w_=(t-i)[...,None]; G=np.stack([ring(a,b,c,3.6)(-u) for a,b,c in L]); I,J=np.indices(u.shape); return C+SC+G[i,I,J]*(1-w_)+G[i+1,I,J]*w_
    m.surf(bez,32,3,plain('4c4458','24202c'),(48,8),sym=False,fine=1); q=lambda P:((P[...,0]-C[0]-SC[0])/.52,(P[...,1]-C[1]-SC[1])/.42)
    def show(P,N,A,B):                                                    # on the screen: a fish that leaps out of the sea
        x,y=q(P); c=mix('fff0b0','58b8f8',smooth(-.2,.9,y)); c=over(c,np.hypot(x+.55,(y-.45)*.8)<.20,rgb('fff8c8')); s=-.32+.05*np.sin(x*9); c=over(c,y<s,mix('1c64c8','48b0f0',smooth(-1,-.3,y))); c=over(c,np.abs(y-s)<.035,rgb('f4ffff')); u,v=(x-.12)*np.cos(.5)+(y-.16)*np.sin(.5),-(x-.12)*np.sin(.5)+(y-.16)*np.cos(.5); b=(u/.36)**2+(v/.19)**2; tl=(u<-.26)&(u>-.60)&(np.abs(v)<(-.20-u)*.72); fn_=(np.abs(u)<.14)&(v>.10)&(v<.30-np.abs(u)*.6); c=over(c,tl|fn_,rgb('e86820')); c=over(c,b<1,mix('ffb040','f07820',smooth(.1,-.15,v))); c=over(c,(np.abs(u-.02)<.035)&(b<1),rgb('fff0d0')); c=over(c,np.hypot(u-.21,v-.05)<.055,rgb('ffffff')); c=over(c,np.hypot(u-.225,v-.05)<.028,rgb('182040'))
        for a,b_ in((-.32,-.18),(-.22,-.08),(.46,-.16),(.40,-.05)): c=over(c,np.hypot(x-a,(y-b_)*.8)<.035,rgb('e8fbff'))
        e=np.maximum(np.abs(x),np.abs(y)); g=(x*.7-y+.9); c=mix(c,(1,1,1),.16*((g>-.02)&(g<.34))+.10*((g>.44)&(g<.54))); return np.clip(c*(1-.38*smooth(.62,1.02,e))[...,None]*(.95+.05*np.sin(P[...,1]*300))[...,None],0,1)
    m.surf(scr(.86,.005,.05),24,4,show,(16,8),sym=False,share=m.at.dry and None) if 0 else None
    G=lambda u,v:(lambda x,y:C+SC+np.stack([x*(1-.135*x*x*y*y)*.55,y*(1-.135*x*x*y*y)*.445,.004+.055*(1-np.clip((x*x+y*y)/2,0,1))],-1))(np.asarray(u,float)*2-1,np.asarray(v,float)*2-1); m.surf(G,10,8,show,(80,64),sym=False,fine=1)
    for y,r in((.36,.10),(.09,.10)): m.surf(moved(lathe([(r,0),(r,.05),(r*.86,.075),(.001,.075)]),rot(90),C+V(.63,y,.395)),12,3,lambda P,N,A,B,y=y:over(mix('a87838','ffdc90',smooth(-.4,.8,N[...,1])),(np.abs(P[...,0]-C[0]-.63)<.018)&(P[...,1]>C[1]+y),rgb('503018')),(20,8),sym=False,fine=1)
    m.box(C+V(.63,-.28,.405),(.27,.36,.03),lambda P,N,A,B:over(np.broadcast_to(rgb('6c5c58'),P.shape)*1.,((B*6)%1)<.42,rgb('2c2430')),(12,20),skip='bd')
    m.box((0,1.03,-.02),(1.3,.13,.62),trim('5c4038'),(16,4),skip='d'); m.surf(lathe([(.17,2.47),(.15,2.53),(.05,2.575),(.001,2.58)],c=(0,0,-.05)),10,3,plain('4c4458','24202c'),(12,8),fine=1); sh=None; t=None
    for s in(-1,1): sh=m.surf(limb([(s*.03,2.55,-.05),(s*.30,2.86,-.05),(s*.58,3.18,-.05)],[.022,.018,.014]),6,2,plain('d8dcec','7c84a0'),(4,8),share=sh,fine=1); t=m.surf(ball((s*.59,3.19,-.05),(.042,.042,.042)),7,5,plain('f05858','982838'),(6,6),share=t,fine=1)
    m.shade=.9; return m
# ------------------------------------------------------------------ furniture
def cush(c,sz,e=4.,M=None):
    """a cushion: a box whose edges are round, a little fuller in its middle"""
    c=np.array(c,float); x,y,z=np.array(sz,float)/2; M=np.eye(3) if M is None else M; p=2/e; s_=lambda a:np.where(np.abs(a)<1e-9,0,np.sign(a)*np.abs(a)**p)
    def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; b=(v-.5)*pi; return np.stack([x*s_(np.sin(a))*np.cos(b)**p,y*s_(np.sin(b)),z*s_(np.cos(a))*np.cos(b)**p],-1)@M.T+c
    return f
def cloth3(c,k=1.,seam=None):
    """woven cloth, darker below, a seam where |B-.5| is small"""
    c=rgb(c)
    def f(P,N,A,B):
        w=.96+.045*np.sin(P[...,0]*70*k)*np.sin(P[...,1]*70*k+P[...,2]*70*k)+.07*(noise(P,3.2,4)-.5); o=np.broadcast_to(c,P.shape)*(w*(.72+.36*smooth(-.8,.9,N[...,1])))[...,None]; return np.clip(over(o,np.abs(B-.5)<.022,c*.74) if seam else o,0,1)
    return f
def grain(a,b,k=9.,ax=0,gain=(.8,1.1)):
    """polished wood, its grain along axis ax"""
    a,b=rgb(a),rgb(b); q=[i for i in(0,1,2) if i!=ax]
    def f(P,N,A,B): x=P[...,ax]; r=P[...,q[0]]*1.0+P[...,q[1]]*1.37; t=np.sin((r*k+.35*np.sin(x*2.3+r*2)+.10*np.sin(x*7))*2*pi)*.5+.5; t=t**2.2*.55+.35*noise(P*np.array([1. if i!=ax else .12 for i in range(3)]),7,3); return np.clip(mix(a,b,t)*(gain[0]+(gain[1]-gain[0])*smooth(-.8,.9,N[...,1]))[...,None],0,1)
    return f
OAK=('d89c58','a8642c'); NUT=('a8683c','6c3a1c')
def turned(m,x,z,prof,p,n=10,tex=(16,32),sh=None): return m.surf(lathe(prof,c=(x,0,z)),n,len(prof)-1,p,tex,sym=False,share=sh,fine=1)
def sofa(at):
    m=Model(at); c='5a86dc'; d='4a72c4'; f=None
    for x in(-1.62,1.62):
        for z in(-.92,.92): f=turned(m,x,z,[(.05,0),(.09,.16),(.10,.20)],plain('8c5830','54301c'),8,(8,8),f)
    m.surf(cush((0,.42,0),(3.6,.52,2.2),9),20,6,cloth3(d),(64,24),sym=False,fine=1); m.surf(cush((0,1.28,-.90),(3.5,1.5,.62),5,rot(-7)),20,8,cloth3(d),(64,32),sym=False,fine=1)
    q=None; b=None; a=None
    for s in(-1,1): q=m.surf(cush((s*.80,.80,.20),(1.58,.40,1.72),5),20,8,cloth3(c,seam=1),(56,28),sym=False,share=q,fine=1); b=m.surf(cush((s*.80,1.42,-.55),(1.52,.96,.40),4,rot(-9)),18,8,cloth3(c),(56,32),sym=False,share=b,fine=1); a=m.surf(cush((s*1.79,.66,.0),(.44,1.06,2.24),6),20,7,cloth3(d),(32,48),sym=False,share=a,fine=1)
    r=None; k=None
    for s in(-1,1):
        r=m.surf(limb([(s*1.80,1.18,-1.12),(s*1.80,1.18,1.18)],[.225,.225],ref=(0,1,0)),12,1,cloth3(c),(24,40),sym=False,share=r,fine=1); k=m.surf(moved(lathe([(.225,0),(.20,.035),(.13,.035),(.10,.02),(.001,.03)]),rot(90),(s*1.80,1.18,1.175)),12,4,lambda P,N,A,B:mix(rgb(d)*.8,rgb(c)*1.05,smooth(.1,.9,B)),(16,10),sym=False,share=k,fine=1)
    P=lambda P,N,A,B:over(cloth3('f4c44c')(P,N,A,B),(np.abs(((P[...,0]*.8+P[...,1]*.6)*5)%1-.5)<.16),rgb('e8604c')); m.surf(cush((-1.10,1.20,-.18),(.70,.66,.24),2.8,rot(-18,14,8)),16,8,P,(32,28),sym=False,fine=1); m.surf(cush((1.18,1.16,-.20),(.62,.58,.24),2.8,rot(-18,-16,-6)),16,8,cloth3('f08c9c'),(24,24),sym=False,fine=1); m.shade=.9; return m
def shelf(at):
    m=Model(at); W=grain(*OAK,ax=1); H=grain(*OAK,ax=0); s=None
    for x in(-1.23,1.23): s=m.box((x,2.08,0),(.14,4.02,.76),W,(10,56),skip='d',share=s)
    m.box((0,2.1,-.34),(2.4,4.0,.05),lambda P,N,A,B:grain('8c5830','60381c',ax=1)(P,N,A,B)*.8,(24,40),skip='lrtdb'); m.box((0,4.13,0),(2.62,.14,.82),H,(32,6)); m.box((0,4.02,.36),(2.36,.10,.05),H,(32,4),skip='b'); m.box((0,.14,0),(2.36,.24,.72),H,(32,6),skip='dlr')
    sh=None
    for y in(1.16,2.12,3.08): sh=m.box((0,y,0),(2.36,.09,.70),H,(32,5),skip='lr',share=sh)
    r=np.random.RandomState(7); C=['e85848','4c88dc','f0b83c','58a868','9c68c8','f0e4cc','e88850','3c6090']; spine={}
    for row in range(4):
        x=-1.12; y0=.262+row*.96-(.02 if row==0 else .058); top=.80; skipat={0:(9.,9.),1:(.35,.95),2:(-.95,-.30),3:(.1,.55)}[row]
        while x<1.06:
            w=.10+.085*r.rand(); 
            if skipat[0]<x+w<skipat[1]: x=skipat[1]; continue
            if x+w>1.14: break
            h=top*(.62+.26*r.rand()); d=.44+.08*r.rand(); k=r.randint(len(C)); c=rgb(C[k]); lean=0
            B_=lambda P,N,A,B,c=c,k=k:over(over(np.broadcast_to(c,P.shape)*(.80+.24*np.sin(np.clip(A,0,1)*pi)**.5)[...,None],(np.abs(B-.84)<.03)|(np.abs(B-.14)<.03),rgb('ffe0a0') if k!=5 else rgb('c84c40')),(np.abs(B-.56)<.12)&(np.abs(A-.5)<.30)&(k%2==0),rgb('fff0d4'))
            pg=lambda P,N,A,B:rgb('fff4dc')*(.86+.12*((A*7)%1))[...,None]; e=spine.get(k); e=m.box((x+w/2,y0+h/2,.04),(w-.008,h,d),B_,(6,24),skip='bd',share=dict(e) if e else None,paints={'t':pg}); spine[k]=e; x+=w+.004
    # things between the books: a blue vase, a yarn ball, a small globe
    m.surf(lathe([(.10,0),(.18,.12),(.19,.24),(.10,.40),(.07,.48),(.11,.56),(.085,.55)],c=(.66,1.205,.06)),12,6,lambda P,N,A,B:over(mix('3478c8','a8dcff',smooth(-.5,.9,N[...,1])),np.abs(B-.36)<.05,rgb('fff4e0')),(24,16),sym=False,fine=1); ya=lambda P,N,A,B:(lambda q:mix('b02848','f87890',.5+.5*np.sin((q[...,0]*1.0+q[...,1]*1.6+.8*np.sin(q[...,2]*6))*26))*(.8+.25*smooth(-.8,.8,N[...,1]))[...,None])(P-V(-.62,2.40,.08)); m.surf(ball((-.62,2.40,.08),(.23,.23,.23)),12,8,ya,(28,20),sym=False,fine=1)
    m.surf(ball((.33,3.48,.06),(.21,.21,.21)),12,8,lambda P,N,A,B:over(mix('2870c0','68b8f0',smooth(-.6,.8,N[...,1])),noise(P,5.5,3)>.55,rgb('70b858')),(28,20),sym=False,fine=1); m.surf(lathe([(.17,3.125),(.15,3.16),(.04,3.18),(.035,3.28)],c=(.33,0,.06)),10,3,plain('e0a848','8c5c20'),(8,8),fine=1); m.shade=.9; return m
def lamp(at):
    m=Model(at); br=plain('f0c468','946020'); turned(m,0,0,[(.40,0),(.41,.05),(.36,.085),(.14,.12),(.075,.20),(.05,.26)],br,16,(16,12)); turned(m,0,0,[(.034,.24),(.034,1.30),(.07,1.36),(.075,1.42),(.034,1.48),(.034,2.62)],br,8,(8,32))
    def shade_(P,N,A,B): f=np.sin(A*2*pi*28); c=mix('f0b850','fff6d8',np.exp(-((B-.42)/.36)**2))*(.96+.045*f)[...,None]; return over(c,(B<.05)|(B>.955),rgb('e8745c'))
    m.surf(lathe([(.62,2.52),(.40,3.44)]),18,3,shade_,(48,28),sym=False,fine=1); m.surf(lathe([(.60,2.525),(.385,3.435)]),18,1,lambda P,N,A,B:mix('ffd070','fff4c8',1-B),(8,8),sym=False,flip=True,fine=1); m.surf(ball((0,2.86,0),(.13,.17,.13)),8,6,plain('fffce8','ffe898'),(8,8),fine=1); t=None
    for i in range(3): a=i*2*pi/3; t=m.surf(limb([(0,3.42,0),(np.sin(a)*.385,3.42,np.cos(a)*.385)],[.012,.012],ref=(0,1,0)),4,1,br,(4,4),share=t,fine=1)
    turned(m,0,0,[(.03,2.6),(.03,3.44),(.055,3.49),(.05,3.56),(.001,3.60)],br,7,(8,16)); m.surf(limb([(.16,2.62,.05),(.16,2.36,.05)],[.008,.008]),4,1,br,(4,4),fine=1); m.surf(ball((.16,2.34,.05),(.03,.035,.03)),6,4,br,(4,4),fine=1); m.shade=.9; return m
def table(at):
    m=Model(at); W=grain(*OAK,k=5,ax=0); m.surf(cush((0,1.60,0),(3.4,.16,1.9),14),28,4,W,(80,44),sym=False,fine=1) if 0 else m.box((0,1.60,0),(3.4,.14,1.9),W,(88,8),paints={'t':lambda P,N,A,B:over(W(P,N,A,B),((B*4)%1)<.035,rgb('8c5424'))})
    for s in(1,-1): m.box((0,1.42,s*.74),(2.86,.22,.08),grain(*OAK,ax=0),(48,6),skip='td'); m.box((s*1.48,1.42,0),(.08,.22,1.44),grain(*OAK,ax=2),(8,6),skip='td')
    t=None
    for x in(-1.46,1.46):
        for z in(-.72,.72): t=turned(m,x,z,[(.06,0),(.085,.05),(.06,.12),(.075,.45),(.105,.80),(.07,1.0),(.10,1.06),(.07,1.12),(.115,1.20),(.115,1.54)],grain(*OAK,ax=1),10,(16,40),t)
    Y=1.672; m.box((0,Y+.004,0),(1.9,.012,.86),lambda P,N,A,B:over(over(np.broadcast_to(rgb('fff4e0'),P.shape)*1.,((A*14)%1<.5)&(np.abs(B-.5)>.34)&(np.abs(B-.5)<.42),rgb('e8604c')),(np.abs(A-.5)>.485)|(np.abs(B-.5)>.465),rgb('e8604c')),(56,28),skip='d')
    bl=lambda P,N,A,B:over(over(mix('2c6cc0','84c8f8',smooth(-.7,.8,N[...,1])),np.abs(P[...,1]-Y-.19)<.022,rgb('fff4e0')),P[...,1]<Y+.04,rgb('2458a0')); m.surf(lathe([(.16,Y+.012),(.17,Y+.04),(.30,Y+.16),(.36,Y+.29),(.335,Y+.29),(.28,Y+.17),(.10,Y+.08),(.001,Y+.075)],c=(-.25,0,0)),16,7,bl,(40,24),sym=False,fine=1); f=None
    for i,(x,z,y,c,d) in enumerate(((-.36,.05,.20,'f05848','a82438'),(-.12,.10,.20,'f8c038','c07818'),(-.23,-.12,.21,'78c050','3c7c2c'),(-.24,.03,.31,'f08838','b04c18'))): m.surf(ball((x,Y+y,z),(.115,.108,.115)),9,6,plain(c,d),(12,12),fine=1); m.surf(limb([(x,Y+y+.09,z),(x+.015,Y+y+.145,z)],[.012,.012]),4,1,plain('6c4424'),(4,4),fine=1)
    m.surf(lathe([(.11,Y+.012),(.125,Y+.03),(.125,Y+.24),(.105,Y+.24),(.10,Y+.10),(.001,Y+.09)],c=(.62,0,.16)),12,5,lambda P,N,A,B:over(mix('d84c40','ff8c74',smooth(-.6,.8,N[...,1])),(np.abs(P[...,1]-Y-.13)<.03),rgb('fff4e0')),(24,16),sym=False,fine=1); m.surf(limb([(.74,Y+.19,.16),(.83,Y+.18,.16),(.84,Y+.10,.16),(.74,Y+.07,.16)],[.02]*4,ref=(0,0,1)),6,6,plain('ff8c74','c04438'),(4,8),fine=1); m.shade=.9; return m
def cattree(at):
    m=Model(at); c=cloth3('ecd8bc',.8); dk=cloth3('d8b890',.8); sis=lambda P,N,A,B:mix('b88c54','ecd0a0',np.abs(((P[...,1]*13+A)%1)-.5)*2)*(.86+.14*np.sin(A*2*pi*9))[...,None]
    m.surf(cush((0,.12,0),(2.0,.24,1.5),10),20,5,dk,(56,20),sym=False,fine=1)
    for x,z,a,b in((-.55,0,.22,3.36),(.62,.1,.22,1.92)): turned(m,x,z,[(.15,a),(.15,b)],sis,12,(20,48)); turned(m,x,z,[(.19,a-.01),(.19,a+.06),(.15,a+.08)],dk,12,(8,6))
    m.surf(cush((.60,1.96,.05),(1.12,.16,1.12),8),20,5,c,(40,16),sym=False,fine=1); m.surf(cush((-.55,3.40,0),(1.24,.18,1.2),8),20,5,c,(40,16),sym=False,fine=1)
    m.surf(lathe([(.50,3.48),(.57,3.55),(.55,3.66),(.47,3.68),(.40,3.60),(.001,3.565)],c=(-.55,0,0)),16,5,lambda P,N,A,B:over(cloth3('f0809c')(P,N,A,B),B>.62,cloth3('ffb4c4')(P,N,A,B)),(40,20),sym=False,fine=1)
    m.surf(cush((-.52,1.02,.05),(1.02,.98,1.02),7),24,8,c,(48,32),sym=False,fine=1); C=V(-.52,1.0,.578); m.surf(moved(lathe([(.30,-.012),(.001,-.004)]),rot(90),C),16,1,lambda P,N,A,B:mix('2c1c28','5c4048',smooth(.2,-.3,P[...,1]-1.0)),(16,8),sym=False,fine=1); m.surf(moved(lathe([(.30,-.02),(.31,.04),(.36,.045),(.38,-.02)]),rot(90),C),16,3,lambda P,N,A,B:cloth3('d8b890')(P,N,A,B),(24,8),sym=False,fine=1,flip=True)
    e=None
    for s in(-1,1): e=m.face([(-.52+s*.40-.13,1.49,.42),(-.52+s*.40+.13,1.49,.42),(-.52+s*.43,1.74,.42),(-.52+s*.43,1.74,.42)],lambda P,N,A,B:over(cloth3('ecd8bc')(P,N,A,B),(np.abs(A-.5)<.26)&(B<.72),rgb('f0a0b0')),(10,10),share=e,double=True)
    m.surf(limb([(.98,1.92,.42),(.98,1.32,.42)],[.010,.010]),4,1,plain('f4ecd8'),(4,8),fine=1); m.surf(ball((.98,1.24,.42),(.115,.115,.115)),10,7,lambda P,N,A,B:mix('b02838','ff7c70',.5+.5*np.sin((P[...,0]+P[...,1]*1.5+.4*np.sin(P[...,2]*14))*62)),(16,14),sym=False,fine=1); m.shade=.9; return m
def clock(at):
    m=Model(at); W=grain(*NUT,ax=1); H=grain(*NUT,ax=0); g=plain('f8cc60','986818')
    m.box((0,.10,0),(1.30,.18,.80),H,(24,4),skip='d'); m.box((0,.44,0),(1.16,.52,.70),W,(20,12),skip='td',paints={'f':lambda P,N,A,B:over(W(P,N,A,B),(np.maximum(np.abs(A-.5),np.abs(B-.5))>.34)&(np.maximum(np.abs(A-.5),np.abs(B-.5))<.385),rgb('4c2410'))}); m.box((0,.73,0),(1.24,.08,.76),H,(24,4))
    for s in(-1,1): m.box((s*.40,1.72,0),(.15,1.92,.56),W,(6,40),skip='td')
    m.box((0,1.72,-.24),(.70,1.92,.06),lambda P,N,A,B:mix('2c140c','6c3c20',B*.6+.2)*1.,(16,32),skip='btdlr'); m.box((0,.84,.02),(.70,.16,.52),H,(16,5),skip='bd'); m.box((0,2.60,.02),(.70,.16,.52),H,(16,5),skip='bt')
    m.surf(limb([(0,2.56,-.08),(0,1.24,-.08)],[.016,.016]),5,1,g,(4,16),fine=1); m.surf(moved(lathe([(.001,-.05),(.15,-.03),(.165,0),(.15,.03),(.001,.05)]),rot(90),(0,1.22,-.08)),14,4,g,(16,12),fine=1); w=None
    for s in(-1,1): m.surf(limb([(s*.20,2.56,.03),(s*.20,1.86-s*.14,.03)],[.010,.010]),4,1,g,(4,8),fine=1); w=turned(m,s*.20,.03,[(.001,1.56-s*.14),(.055,1.58-s*.14),(.055,1.84-s*.14),(.001,1.87-s*.14)],g,8,(8,12),w)
    m.box((0,2.74,0),(1.24,.10,.76),H,(24,4)); m.box((0,3.24,0),(1.10,.92,.68),W,(20,20),skip='td')
    C=V(0,3.24,.345); m.surf(moved(lathe([(.42,-.02),(.42,.05),(.37,.07),(.355,.02)]),rot(90),C),24,3,g,(32,8),sym=False,fine=1)
    def face_(P,N,A,B):
        x,y=P[...,0]/.36,(P[...,1]-3.24)/.36; r=np.hypot(x,y); a=np.arctan2(x,y); c=mix('fff8e4','f0dcb4',smooth(.5,1.,r)); t=np.abs(((a/(2*pi)*12+.5)%1)-.5)/12*2*pi*r; c=over(c,(r>.74)&(r<.90)&(t<.035),rgb('503020')); 
        for an,l,w_ in((60,.46,.055),(0,.68,.038)): q=np.radians(an); u=x*np.sin(q)+y*np.cos(q); v=x*np.cos(q)-y*np.sin(q); c=over(c,(u>-.08)&(u<l)&(np.abs(v)<w_*(1-.6*u/l)),rgb('281810'))
        return over(c,r<.07,rgb('d89c30'))
    m.surf(moved(lathe([(.36,.022),(.001,.022)]),rot(90),C),24,1,face_,(8,8),sym=False) if 0 else m.face([C+V(x,y,.012) for x,y in((-.37,-.37),(.37,-.37),(.37,.37),(-.37,.37))],lambda P,N,A,B:over(W(P,N,A,B),np.hypot(P[...,0],P[...,1]-3.24)<.40,face_(P,N,A,B)),(48,48))
    m.box((0,3.75,0),(1.30,.12,.80),H,(24,4)); t=None
    m.surf(moved(limb([(-.58,3.80,0),(-.30,3.98,0),(0,4.02,0),(.30,3.98,0),(.58,3.80,0)],[(.06,.26)]*5,ref=(0,1,0))),10,8,H,(16,32),sym=False,fine=1); b=None
    for x in(-.56,0,.56): b=m.surf(moved(lathe([(.05,-.12),(.045,0),(.075,.05),(.06,.12),(.001,.15)]),t=(x,4.0 if x else 4.19,.0)),9,4,g,(8,10),share=b,fine=1)
    m.shade=.9; return m
def aquarium(at):
    m=Model(at); W=grain(*OAK,ax=0); m.box((0,.10,0),(2.0,.18,.92),W,(32,4),skip='td'); m.box((0,.60,0),(2.08,.86,.98),W,(40,16),skip='td'); m.box((0,1.06,0),(2.1,.10,1.0),W,(48,8)); h=None; k=None
    for s in(-1,1): h=m.box((s*.51,.60,.495),(.96,.74,.05),lambda P,N,A,B:over(grain('e4ac68','b87438',ax=0)(P,N,A,B),(np.maximum(np.abs(A-.5),np.abs(B-.5))>.39)&(np.maximum(np.abs(A-.5),np.abs(B-.5))<.43),rgb('8c5424')),(28,20),skip='btd',share=h); k=m.surf(ball((s*.12,.62,.545),(.04,.04,.04)),7,5,plain('f8cc60','986818'),(6,6),share=k,fine=1)
    y0,y1=1.12,2.34; w=lambda P,N,A,B:mix('1c78c4','8cdcfc',smooth(y0,y1,P[...,1]))
    # water behind the pane: back, floor with stones, plants, fish that hang in it; the front stays open like clear glass
    m.face([(-.93,y0,-.40),(.93,y0,-.40),(.93,y1,-.40),(-.93,y1,-.40)],lambda P,N,A,B:mix(mix('1868b4','78d0f8',B**.8),(1,1,1),.12*(np.sin(A*17+B*5)>.75)*(B>.25)),(48,28))
    for s in(-1,1): Q=[(s*.93,y0,.40*s),(s*.93,y0,-.40*s),(s*.93,y1,-.40*s),(s*.93,y1,.40*s)]; m.face(Q,lambda P,N,A,B:mix('2880cc','a0e4fc',B),(12,16)); Q=[(s*.93,y0,-.40*s),(s*.93,y0,.40*s),(s*.93,y1,.40*s),(s*.93,y1,-.40*s)]; m.face(Q,lambda P,N,A,B:mix('1c70bc','68c4f0',B),(12,16))
    m.face([(.93,y0,-.40),(-.93,y0,-.40),(-.93,y1,-.40),(.93,y1,-.40)],lambda P,N,A,B:mix('2880cc','a0e4fc',B),(16,16)); m.surf(lambda u,v:np.stack(np.broadcast_arrays(-.93+1.86*np.asarray(u,float),1.24+.05*np.sin(np.asarray(u,float)*9)+.10*(1-np.asarray(v,float))*0+.07*np.asarray(v,float),.40-.80*np.asarray(v,float)),-1),10,3,lambda P,N,A,B:mix('d8a860','fff0c0',noise(P,16,2)),(48,16),sym=False,fine=1); m.face([(-.93,y0,.40),(.93,y0,.40),(.93,1.245,.40),(-.93,1.245,.40)],lambda P,N,A,B:mix('b88c50','f0d49c',noise(P,18,2)),(48,6))
    r=np.random.RandomState(3); st=None
    for x,z,q in((.62,.05,.13),(.40,-.10,.09),(-.70,-.05,.11)): st=m.surf(moved(boulder(4,1,.8,.9),t=(x,1.25,z),s=q),9,6,plain('8890b0','545878'),(12,10),share=st,fine=1)
    G=plain('4cc468','187848'); pl=None
    for x,z,hh in((-.62,.12,.72),(-.50,-.05,.90),(-.40,.14,.55),(.74,-.14,.80),(.60,-.2,.60)): pl=leaf(m,[(x,1.26,z),(x+.06,1.26+hh*.35,z+.02),(x-.05,1.26+hh*.7,z),(x+.02,1.26+hh,z+.02)],.06,pl,tex=(8,20))
    fs=None
    for x,y,z,s,c in((.10,1.92,.16,1.,('ffa838','e85818')),(-.12,1.56,.06,.72,('ffe048','e8a018')),(.42,1.62,-.08,.8,('ff7c8c','c83058'))):
        b=lambda u,v,s=s,x=x,y=y,z=z:ball((0,0,0),(.20*s,.115*s,.06*s))(u,v)+V(x,y,z); m.surf(b,10,7,lambda P,N,A,B,x=x,y=y,s=s,c=c:over(over(over(mix(c[1],c[0],smooth(-.6,.6,N[...,1])),np.abs((P[...,0]-x)/s-.03)<.022,rgb('fff4e4')),np.hypot((P[...,0]-x)/s-.12,(P[...,1]-y)/s-.02)<.028,rgb('ffffff')),np.hypot((P[...,0]-x)/s-.126,(P[...,1]-y)/s-.02)<.015,rgb('101828')),(20,14),sym=False,fine=1); X=x-.17*s; m.face([(X+.03*s,y-.01,z),(X+.03*s,y+.01,z),(X-.13*s,y+.11*s,z),(X-.13*s,y-.11*s,z)],plain(c[1]),(6,6),double=True); m.face([(x-.06*s,y+.10*s,z),(x+.06*s,y+.10*s,z),(x-.02*s,y+.18*s,z),(x-.10*s,y+.16*s,z)],plain(c[1]),(4,4),double=True)
    b=None
    for i,(x,y) in enumerate(((.72,1.55),(.76,1.78),(.70,2.02),(.75,2.2))): b=m.surf(ball((x,y,-.02),(.026,.026,.026)),6,4,plain('ffffff','a8e4ff'),(6,6),share=b,fine=1)
    fr=trim('505c84'); e=None
    for x in(-.955,.955):
        for z in(-.415,.415): e=m.box((x,1.72,z),(.05,1.24,.05),fr,(4,16),skip='td',share=e)
    m.box((0,1.125,0),(1.96,.05,.88),fr,(32,4),skip='d'); m.box((0,2.40,0),(2.02,.13,.94),fr,(32,5)); m.box((0,2.47,0),(.9,.05,.4),trim('707ca8'),(16,4),skip='d'); m.shade=.9; return m
# ------------------------------------------------------------------ garden
def birdhouse3(at):
    m=Model(at); turned(m,0,0,[(.17,0),(.13,.10),(.11,.5),(.10,1.55)],tiled('bark',1,2),9,(20,40)); w=None
    for s in(-1,1): w=m.surf(limb([(s*.08,1.16,0),(s*.40,1.50,0)],[.045,.045]),5,1,grain(*NUT,ax=1),(8,12),sym=False,share=w,fine=1)
    m.box((0,1.55,.06),(1.42,.10,1.30),grain(*OAK,ax=0),(40,6),paints={'t':grain(*OAK,ax=0)}); b=rgb('62a8e0'); W=lambda P,N,A,B:np.clip(b*(.86+.18*((P[...,1]/.15)%1)-.36*(((P[...,1]/.15)%1)<.10))[...,None]*(.78+.26*smooth(1.6,2.1,P[...,1]))[...,None],0,1); T=trim('fff6e4')
    m.box((0,2.06,0),(1.04,.94,.92),W,(28,24),skip='td'); g=None
    for k in(1,-1): g=m.face([(-.52*k,2.50,.46*k),(.52*k,2.50,.46*k),(0,3.10,.46*k),(0,3.10,.46*k)],W,(28,16),share=g)
    c=None
    for x in(-.52,.52):
        for z in(-.46,.46): c=m.box((x,2.06,z),(.09,.94,.09),T,(4,20),skip='td',share=c)
    rows=rows3('f06858',4,3); z1,y0,y1=.76,2.34,3.24; sl=np.hypot(z1,y1-y0); sh={}; F,R_=.66,-.60; W2=lambda k:(lambda P,N,A,B:rgb('fff6e4')*k*np.ones(P.shape)); n=5
    for k in(1,-1):                                                          # two solid slopes; every row of shingles has closed ends, and a board covers them front and back
        u=V(-k*z1/sl,(y1-y0)/sl,0); nn=V(k*(y1-y0)/sl,z1/sl,0); o=V(k*z1,y0,0); at_=lambda a,h,z:(o+u*a+nn*h+V(0,0,z)) if a<sl-1e-6 else V(0,y1+h*sl/z1,z)
        def q(key,P,p,tex,flip=False): P=P if (k>0)!=flip else P[::-1]; sh[key]=m.face(P if k>0 else P[1:]+P[:1] if 0 else P,p,tex,share=sh.get(key))
        z0,z9=(F,R_) if k>0 else (R_,F)
        for i in range(n):
            a,e=sl*i/n,sl*(i+1)/n; P=[at_(a-.012,.075,z0),at_(a-.012,.075,z9),at_(e,.035,z9),at_(e,.035,z0)]; sh['t%d'%i]=m.face(P,lambda P,N,A,B,i=i:rows(i)(P[...,::-1]*1.35,N,A,B),(40,12),share=sh.get('t%d'%i)); sh['l']=m.face([at_(a-.012,-.02 if i==0 else .025,z0),at_(a-.012,-.02 if i==0 else .025,z9),at_(a-.012,.075,z9),at_(a-.012,.075,z0)],lambda P,N,A,B:rgb('a83428')*(.8+.3*B)[...,None],(8,4),share=sh.get('l'))
        sh['u']=m.face([at_(-.012,-.02,z9),at_(-.012,-.02,z0),at_(sl,-.02,z0),at_(sl,-.02,z9)],lambda P,N,A,B:rgb('9c6c44')*(.75+.2*B)[...,None],(8,8),share=sh.get('u'))
        for f,b_ in((F-.02,F+.05),(R_-.05,R_+.02)):                          # the board: front, back, above, below, foot
            C4=[at_(-.05,-.075,0),at_(sl,-.075,0),at_(sl,.105,0),at_(-.05,.105,0)]; Zf,Zb=(V(0,0,b_),V(0,0,f)); A4=[c+Zf for c in C4]; B4=[c+Zb for c in C4]
            if k<0: A4_,B4_=A4,B4[::-1]
            else: A4_,B4_=A4[::-1],B4
            sh['gf']=m.face(A4_,W2(1.),(6,6),share=sh.get('gf')); m.face(B4_,W2(1.),(6,6),share=sh['gf'])
            for i,j,kk,g in((3,2,'gt',1.05),(0,1,'gb',.74),(0,3,'ge',.88)):
                P=[C4[i]+Zf,C4[i]+Zb,C4[j]+Zb,C4[j]+Zf]; nrm=np.cross(P[1]-P[0],P[3]-P[0]); want={'gt':nn,'gb':-nn,'ge':-u}[kk]; P=P if nrm@want>0 else P[::-1]; sh[kk]=m.face(P,W2(g),(4,4),share=sh.get(kk))
    m.surf(limb([(0,y1+.085,R_+.01),(0,y1+.085,F-.01)],[.062,.062],ref=(0,1,0)),8,1,plain('f06858','a03024'),(8,16),sym=False,fine=1); C=V(0,2.30,.462)
    m.surf(moved(lathe([(.21,.004),(.001,.004)]),rot(90),C),14,1,lambda P,N,A,B:mix('1c1014','503428',smooth(2.35,2.10,P[...,1])),(12,6),sym=False,fine=1); m.surf(moved(lathe([(.21,-.01),(.215,.05),(.275,.05),(.285,-.01)]),rot(90),C),16,3,T,(20,8),sym=False,fine=1,flip=True); m.surf(moved(lathe([(.035,0),(.035,.26),(.05,.29),(.001,.31)]),rot(90),(0,1.90,.45)),7,3,plain('f0c060','a87028'),(8,10),sym=False,fine=1); m.shade=.9; return m
def log3(at):
    m=Model(at); f0=limb([(-1.10,.42,0),(-.4,.425,0),(.4,.42,0),(1.10,.42,0)],[.40,.385,.39,.41],ref=(0,1,0)); 
    def f(u,v): p=f0(u,v); u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); c=V(0,.42,0)*1.; d=(p-c)*V(0,1,1); return p+d*(.035*np.sin(u*2*pi*7+np.sin(v*6)))[...,None]
    bk=tiled('bark',2.4,2.6,rot=0); m.surf(f,18,8,lambda P,N,A,B:over(bk(P,N,A,B),(N[...,1]>.72)&(noise(P,2.6,5)>.50),mix('5c9c3c','8cd058',noise(P,9,2))),(80,48),sym=False,fine=1); e=None
    def ring(P,N,A,B): r=np.hypot(P[...,1]-.42,P[...,2])+.012*np.sin(np.arctan2(P[...,1]-.42,P[...,2])*3); return over(over(mix('d8a868','f4d8a4',.5+.5*np.sin(r*78)),r>.355,rgb('70482c')),(np.abs(np.sin(np.arctan2(P[...,1]-.42,P[...,2])*2.5+1))<.05)&(r>.12)&(r<.30),rgb('a87440'))
    for s in(-1,1): e=m.surf(moved(lathe([(.405,-.01),(.38,.02),(.001,.02)]),rot(0,0,-90*s),(s*1.10,.42,0)),18,2,(lambda P,N,A,B:mix(rgb('70482c'),mix('d8a868','f4d8a4',.5+.5*np.sin(B*30)),(B>.42)*1.)),(24,28),sym=False,share=e,fine=1)
    m.surf(limb([(.42,.70,.05),(.50,.92,.10),(.55,1.02,.12)],[.12,.10,.085]),8,2,bk,(12,12),sym=False,fine=1); m.surf(ball((.55,1.02,.12),(.085,.02,.085)),8,4,lambda P,N,A,B:rgb('e8c490')*np.ones(P.shape),(6,6),fine=1); c=None; t=None
    for x,z,h in((-.55,.14,.30),(-.74,.02,.22),(-.42,-.08,.19)): t=turned(m,x,z,[(.045,.76),(.04,.78+h)],plain('fff0dc','c8a888'),7,(6,8),t); c=m.surf(lathe([(.035,.76+h),(.13,.76+h),(.12,.82+h),(.07,.88+h),(.001,.90+h)],c=(x,0,z)),10,4,lambda P,N,A,B:over(mix('d86830','ffa860',smooth(-.2,.9,N[...,1])),B<.25,rgb('f8dcc0')),(16,10),sym=False,share=c,fine=1)
    m.shade=.9; return m
def fence(at):
    m=Model(at); w=lambda P,N,A,B:np.clip(rgb('fffaf0')*(.93+.05*np.sin(P[...,0]*38+np.sin(P[...,1]*5)*1.4)+.05*smooth(.1,.5,P[...,1])-.03)[...,None],0,1); r=None; p=None; t=None
    for y in(.34,.76): r=m.box((0,y,-.045),(2.0,.12,.06),w,(32,4),share=r)
    for x in(-.75,-.25,.25,.75):
        p=m.box((x,.48,.012),(.24,.94,.06),w,(8,28),skip='td',share=p); q=[(x-.12,.95),(x+.12,.95),(x,1.10)]
        for k in(1,-1): Q=[(q[0][0],.95,.012+.03*k),(q[1][0],.95,.012+.03*k),(x,1.10,.012+.03*k),(x,1.10,.012+.03*k)]; t=m.face(Q if k>0 else [Q[1],Q[0],Q[2],Q[3]],w,(6,6),share=t)
        for s in(1,-1): Q=[(x+s*.12,.95,.042),(x+s*.12,.95,-.018),(x,1.10,-.018),(x,1.10,.042)]; m.face(Q if s>0 else [Q[1],Q[0],Q[3],Q[2]],w,(6,6),share=t)
        for y in(.34,.76): m.surf(ball((x,y,.043),(.022,.022,.012)),5,3,plain('b8bcc8','70748c'),(4,4),fine=1) if 0 else None
    m.shade=.9; return m
# ------------------------------------------------------------------ over the roofs
def chimney(at):
    m=Model(at); st=world('stone',.5); m.box((0,.10,0),(1.14,.20,1.04),st,(24,6),skip='d'); m.box((0,.98,0),(.98,1.70,.88),world('bricks',.42,ao=lambda P:.76+.26*smooth(.1,.9,P[...,1])),(44,64),skip='td'); m.box((0,1.74,0),(1.08,.12,.98),world('bricks',.42),(40,6)); m.box((0,1.89,0),(1.20,.18,1.10),st,(24,6)); t=None; h=None
    for x,q in((-.25,1.),(.25,.86)): t=m.surf(lathe([(.19,1.96),(.16,2.04),(.145,1.98+.36*q),(.19,1.99+.36*q),(.19,2.03+.40*q),(.14,2.03+.40*q),(.13,2.0)],c=(x,0,0)),12,6,plain('e07c4c','8c4024'),(24,20),share=t,fine=1); h=m.surf(lathe([(.135,2.12),(.001,2.12)],c=(x,0,0)),8,1,plain('2c1c20'),(4,4),share=h)
    m.shade=.9; return m
def tank(at):
    m=Model(at); ir=plain('7880a8','40466c'); l=None; b=None
    for a in range(4): x,z=.84*(1 if a in(0,3) else -1),.84*(1 if a<2 else -1); l=m.surf(limb([(x*1.06,0,z*1.06),(x*.94,1.52,z*.94)],[.075,.075]),7,1,ir,(8,24),share=l,fine=1); m.surf(limb([(x*1.06,.0,z*1.06),(x*1.06,.05,z*1.06)],[.14,.14]),7,1,ir,(8,4),fine=1)
    for a in range(4):
        R=rot(0,90*a)
        for s in(1,-1): b=m.surf(limb([R@V(-.86*s,.28,.86),R@V(.80*s,1.34,.80)],[.028,.028]),5,1,ir,(4,16),share=b,fine=1)
    m.surf(lathe([(.001,1.46),(1.24,1.47),(1.27,1.52),(1.24,1.57)]),20,3,grain(*NUT,ax=0),(32,10),sym=False,fine=1)
    wd=lambda P,N,A,B:(lambda k,q:np.clip(mix('c48448','e4ac68',hash2(k,k*0,3))*(1-.42*(np.abs(q-.5)>.455))[...,None]*(.93+.07*np.sin(P[...,1]*3+k*2.1+np.sin(q*9)))[...,None]*(.80+.24*smooth(1.5,2.4,P[...,1]))[...,None],0,1))(np.floor(A*22).astype(int),(A*22)%1); m.surf(lathe([(1.20,1.55),(1.22,2.4),(1.18,3.30)]),22,2,wd,(128,48),sym=False,fine=1); h=None
    for y,r in((1.78,1.215),(2.42,1.225),(3.06,1.20)): h=m.surf(lathe([(r-.01,y-.055),(r+.025,y-.045),(r+.025,y+.045),(r-.01,y+.055)]),22,3,ir,(32,5),sym=False,share=h,fine=1)
    m.surf(lathe([(1.18,3.26),(1.40,3.22),(1.40,3.28),(.72,3.74),(.06,4.10),(.001,4.10)]),22,5,lambda P,N,A,B:mix('4c68a8','98b8ec',smooth(-.2,1.,N[...,1]))*(1-.16*(np.abs(((A*22)%1)-.5)>.46))[...,None],(88,32),sym=False,fine=1); m.surf(ball((0,4.13,0),(.10,.09,.10)),8,6,plain('f8cc60','986818'),(8,8),fine=1); m.shade=.9
    for x in(-.17,.17): m.surf(limb([(x,.1,1.34),(x,3.20,1.30)],[.026,.026]),5,1,ir,(4,24),fine=1)
    q=None
    for i in range(10): q=m.surf(limb([(-.17,.30+i*.30,1.335-.004*i),(.17,.30+i*.30,1.335-.004*i)],[.020,.020],ref=(0,1,0)),5,1,ir,(4,6),share=q,fine=1)
    return m
def antenna(at):
    m=Model(at); ir=plain('c4ccdc','6c7494'); turned(m,0,0,[(.20,0),(.18,.05),(.06,.09),(.04,.2),(.035,2.76),(.05,2.79),(.001,2.82)],ir,8,(8,40)); m.surf(limb([(0,2.62,-.55),(0,2.62,.60)],[.026,.026],ref=(0,1,0)),6,1,ir,(6,16),fine=1); b=None; e=None
    for z,l in((-.50,.74),(-.26,.64),(-.02,.56),(.22,.48),(.46,.40)):
        b=m.surf(limb([(-l,2.63,z),(l,2.63,z)],[.017,.017],ref=(0,1,0)),5,1,ir,(4,24),share=b,fine=1)
        for s in(1,-1): e=m.surf(ball((s*l,2.63,z),(.030,.030,.030)),6,4,plain('f05c50','982c30'),(4,4),share=e,fine=1)
    m.surf(limb([(0,1.86,0),(0,1.86,.10)],[.03,.03],ref=(0,1,0)),6,1,ir,(4,4),fine=1); D=lambda v:moved(lathe([(.001,0),(.20,.03),(.36,.10),(.42,.17)]),rot(62),(.0,1.86,.10)); m.surf(D(0),16,3,lambda P,N,A,B:mix('b8c4dc','ffffff',smooth(-.2,.9,N[...,1]))*(1-.10*(np.abs(B-.66)<.03))[...,None],(28,16),sym=False,fine=1,flip=True); m.surf(D(0),16,3,plain('dce4f0','8c98b8'),(16,12),sym=False,fine=1); m.surf(limb([(0,1.90,.12),(0,2.02,.44)],[.014,.014]),4,1,ir,(4,8),fine=1); m.surf(ball((0,2.03,.46),(.045,.045,.045)),6,5,plain('f05c50','982c30'),(4,4),fine=1); m.shade=.9; return m
def acunit(at):
    m=Model(at); c=trim('e4e8f0'); m.box((0,.60,0),(1.38,.94,.80),c,(24,20),skip='d',paints={'l':lambda P,N,A,B:over(np.broadcast_to(rgb('d8dce8'),P.shape)*1.,(np.abs(A-.5)<.36)&(B>.22)&(B<.80)&(((B*17)%1)<.48),rgb('6c7494')),'r':lambda P,N,A,B:over(np.broadcast_to(rgb('d8dce8'),P.shape)*1.,(np.abs(A-.5)<.36)&(B>.22)&(B<.80)&(((B*17)%1)<.48),rgb('6c7494'))}); m.box((0,1.075,0),(1.44,.05,.88),c,(24,4)); f=None; C=V(-.18,.59,.40)
    for x in(-.52,.52): f=m.box((x,.07,0),(.16,.14,.84),trim('505878'),(6,4),skip='d',share=f)
    m.surf(moved(lathe([(.40,-.12),(.001,-.12)]),rot(90),C),18,1,plain('282c40'),(8,8),sym=False) if 0 else m.surf(moved(lathe([(.385,.006),(.001,.006)]),rot(90),C),18,1,lambda P,N,A,B:(lambda x,y:(lambda r,a:over(mix('20243c','3c4468',smooth(.40,.1,r)),((a+r*1.4)%1<.62)&(r<.36),mix('8c98b8','c4d0e4',(a+r*1.4)%1)))(np.hypot(x,y),(np.arctan2(y,x)/(2*pi)*5)%1))(P[...,0]-C[0],P[...,1]-C[1]),(8,8),sym=False) if 0 else m.face([C+V(x,y,.004) for x,y in((-.42,-.42),(.42,-.42),(.42,.42),(-.42,.42))],lambda P,N,A,B:(lambda x,y:(lambda r,a:over(over(over(np.broadcast_to(rgb('e4e8f0'),P.shape)*1.,r<.39,rgb('242840')),((a+r*1.4)%1<.62)&(r<.36),mix('7c88ac','b8c4dc',(a+r*1.4)%1)),r<.09,rgb('e4e8f0')))(np.hypot(x,y),(np.arctan2(y,x)/(2*pi)*5)%1))(P[...,0]-C[0],P[...,1]-C[1]),(48,48))
    m.surf(moved(lathe([(.38,0),(.385,.05),(.43,.05),(.44,0)]),rot(90),C),20,3,trim('b8c0d4'),(24,6),sym=False,fine=1,flip=True); g=None
    for r in(.10,.20,.30): m.surf(moved(lathe([(r-.008,.035),(r,.045),(r+.008,.035)]),rot(90),C),18,2,plain('f0f4fc','9ca4c0'),(16,4),sym=False,fine=1,flip=True)
    for a in(0,45,90,135): d=V(np.cos(np.radians(a)),np.sin(np.radians(a)),0)*.40; g=m.surf(limb([C-d+V(0,0,.04),C+d+V(0,0,.04)],[.009,.009]),4,1,plain('f0f4fc','9ca4c0'),(4,8),share=g,fine=1)
    m.box((.49,.72,.405),(.26,.40,.02),lambda P,N,A,B:over(over(np.broadcast_to(rgb('c8cede'),P.shape)*1.,((B*7)%1)<.4,rgb('8088a4')),B>.86,rgb('c8cede')),(12,16),skip='bd'); m.surf(ball((.42,.40,.41),(.03,.03,.02)),6,4,plain('60e080'),(4,4),fine=1); m.surf(limb([(.70,.36,-.1),(.80,.36,-.1),(.84,.26,-.1),(.84,0,-.1)],[.045]*4,ref=(0,0,1)),7,6,plain('505878','30344c'),(6,16),fine=1); m.shade=.9; return m
def tower(at):
    m=Model(at); W=world('wall:b8a8dc',.25,ao=lambda P:.78+.24*smooth(0,3,P[...,1])); T='f8ecf4'; m.box((0,.35,0),(3.86,.70,3.26),world('stone',.4),(64,12),skip='d'); m.box((0,4.1,0),(3.6,7.6,3.0),W,(56,112),skip='td'); c=None; b=None; sw={}
    for x in(-1.8,1.8):
        for z in(-1.5,1.5): c=m.box((x,4.2,z),(.26,7.2,.26),lambda P,N,A,B:rgb('e8dce8')*(.80+.24*(((P[...,1]/.42)%1)>.10))[...,None],(6,96),skip='td',share=c)
    for y in(2.60,4.55,6.50): b=m.box((0,y,0),(3.76,.12,3.16),trim(T),(48,4),skip='',share=b)
    def win_(lit,cur):
        g=glass_(lit,cur); return lambda P,N,A,B:(lambda x,y:over(over(over(np.broadcast_to(rgb(T),P.shape)*(.90+.12*B)[...,None],(np.abs(x)<1)&(np.abs(y)<1),g(P,N,x*.5+.5,y*.5+.5)*(1-.35*smooth(.75,1.,np.maximum(x,y)))[...,None]),(np.abs(x)<.07)&(np.abs(y)<1),rgb(T)*.95),(np.abs(y-.1)<.045)&(np.abs(x)<1),rgb(T)*.95))((A-.5)*2/.76,(B-.5)*2/.84)
    k=0; q=None
    for y in(1.66,3.55,5.55):
        for r,zz,X in((0,1.5,(-1.08,0,1.08)),(90,1.8,(-.68,.68)),(180,1.5,(-1.08,0,1.08)),(270,1.8,(-.68,.68))):
            for x in X: lit=(k*7)%5<2; k+=1; R=rot(0,r); sw[lit]=m.box(R@V(x,y,zz+.03),(.78,1.18,.07),trim(T),(20,30),M=R,skip='bd',paints={'f':win_(lit,'ffd8e0')},share=sw.get(lit)); q=m.box(R@V(x,y-.62,zz+.08),(.94,.09,.18),trim(T),(16,4),M=R,skip='b',share=q)
    m.box((0,7.62,0),(3.78,.36,3.18),lambda P,N,A,B:over(over(np.broadcast_to(rgb('b49cd0'),P.shape)*1.,(B>.45)&(((A*15)%1)<.5),rgb('f8ecf4')),B<.14,rgb('f8ecf4')),(64,10),skip='td'); t=None
    m.box((0,7.92,0),(4.0,.22,3.4),trim(T),(48,6)); m.box((0,8.08,0),(3.8,.20,3.2),trim('d0bcd8'),(48,6),paints={'t':lambda P,N,A,B:over(np.broadcast_to(rgb('8c7ca4'),P.shape)*1.,(np.abs(A-.5)>.46)|(np.abs(B-.5)>.455),rgb('f8ecf4'))}); d=None
    pass
    m.box((0,1.16,1.52),(.02,.02,.02),trim(T),(4,4)) if 0 else None; m.shade=.9; return m
# ------------------------------------------------------------------ the harbor
def light(at):
    m=Model(at); st=world('stone',.4); m.surf(lathe([(1.15,0),(1.12,.40),(1.02,.48),(.98,.48)]),20,3,lambda P,N,A,B:(lambda im:im[((1-(P[...,1]*.8)%1)*255).astype(int)%256,((A*3)%1*255).astype(int)%256]*(.75+.3*smooth(-.2,.8,N[...,1]))[...,None])(mat('stone')),(80,20),sym=False,fine=1)
    def wall_(P,N,A,B): y=P[...,1]; c=np.where((((y-.48)/.94)%2<1)[...,None],rgb('fff8ee'),rgb('ec4c48')); return np.clip(c*(.88+.10*noise(P,3,2)+.05*np.sin(A*2*pi*3))[...,None]*(1-.10*(((y*3.2)%1)<.06))[...,None]*(.80+.22*smooth(.4,1.4,y))[...,None]*(1-.20*smooth(4.8,5.2,y))[...,None],0,1)
    m.surf(lathe([(.98,.46),(.86,1.6),(.76,2.9),(.68,4.1),(.62,5.18)]),20,6,wall_,(80,120),sym=False,fine=1); sw={}
    for y,r in((1.75,.86),(3.35,.735)): window3(m,0,y,r-.02,.36,.56,40 if y<2 else -35,False,'ffd8e0','fffaf0',None,False,sw)
    D=lambda P,N,A,B:over(over(rgb('3c7cc8')*(1-.12*(((A*5)%1)<.12))[...,None],np.hypot((A-.5),(B-.74)*1.7)<.20,rgb('b8e4ff')),(np.abs(A-.5)>.44)|(B>.965),rgb('fffaf0')); m.box((0,1.05,.93),(.62,1.14,.10),D,(24,40),skip='bd'); m.surf(moved(lathe([(.36,-.06),(.36,.05),(.001,.05)]),rot(90),(0,1.60,.93)),14,2,plain('fffaf0','c8b8a8'),(12,6),sym=False,fine=1); m.surf(ball((.20,1.0,1.0),(.035,.035,.035)),6,4,plain('f8cc60','986818'),(4,4),fine=1); m.box((0,.40,1.10),(.80,.16,.34),st,(16,6),skip='b')
    m.surf(lathe([(.60,5.10),(.72,5.18),(.98,5.24),(1.0,5.30),(.98,5.36),(.44,5.37)]),20,5,plain('6470a0','343c64'),(24,16),sym=False,fine=1); r_=None; ir=plain('fff4e4','a8a0b0')
    for i in range(14): a=i*2*pi/14; r_=m.surf(limb([(np.sin(a)*.92,5.35,np.cos(a)*.92),(np.sin(a)*.92,5.68,np.cos(a)*.92)],[.018,.018]),4,1,ir,(4,8),share=r_,fine=1)
    f=lambda y:(lambda u,v:(lambda a,b:np.stack([np.sin(a)*(.92+.024*np.cos(b)),y+.024*np.sin(b),np.cos(a)*(.92+.024*np.cos(b))],-1))(*np.broadcast_arrays(2*pi*np.asarray(u,float),-2*pi*np.asarray(v,float)))); h=m.surf(f(5.68),20,4,ir,(16,4),sym=False,fine=1,flip=False); m.surf(f(5.52),20,4,ir,(16,4),sym=False,fine=1,share=h)
    m.surf(lathe([(.50,5.36),(.50,5.50),(.46,5.52)]),14,2,plain('ec4c48','982838'),(16,6),sym=False,fine=1); m.surf(lathe([(.46,5.50),(.46,6.18)]),14,1,lambda P,N,A,B:over(mix('ffc440','fffce0',np.exp(-((B-.5)/.30)**2))*(1-.10*(((A*7+B)%1)<.2))[...,None],((A*7)%1<.09)|((A*7)%1>.91),rgb('525c88')),(56,24),sym=False,fine=1); m.surf(lathe([(.60,6.12),(.62,6.18),(.40,6.46),(.16,6.66),(.07,6.70),(.09,6.78),(.06,6.86),(.001,6.90)]),16,7,plain('f0544c','8c2438'),(24,24),sym=False,fine=1); m.surf(limb([(0,6.85,0),(0,7.05,0)],[.014,.010]),4,1,ir,(4,4),fine=1); m.shade=.9; return m
def boat(at):
    m=Model(at); L=1.75
    def hull(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; s=np.sin(a); q=np.abs(s); wd=np.where(s>0,(1-q**2.4)**.62,(1-q**3.4)**.50); t=v; return np.stack([L*s*(.80+.20*t),.02+.74*t**1.3+.20*q**3*t,np.sign(np.cos(a))*.62*wd*(.30+.70*t**.55)],-1)
    H=lambda P,N,A,B:over(over(over(mix('e4d8c8','fffaf0',smooth(.2,.8,B))*(1-.10*(((B*7)%1)<.10))[...,None],B<.42,mix('8c2434','e44c50',smooth(0,.42,B))),np.abs(B-.44)<.022,rgb('3c5c9c')),B>.93,rgb('b87440')); m.surf(hull,28,8,H,(112,36),sym=False,fine=1)
    m.surf(lambda u,v:hull(u,1-0*np.asarray(v,float))*np.stack([1-.0*np.asarray(v,float)-np.asarray(v,float)*.08]*1+[1+0*np.asarray(v,float)]+[1-.13*np.asarray(v,float)],-1)+V(0,.035,0),28,1,grain(*NUT,ax=0),(64,5),sym=False,fine=1) if 0 else None
    def deck(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); p=hull(u,.88+0*v); return np.stack([p[...,0]*(1-v)*.99,.66+.13*np.abs(p[...,0]/L)**3*(1-v),p[...,2]*(1-v)*.99],-1)
    m.surf(deck,28,2,lambda P,N,A,B:np.clip(mix('d89c5c','f0c484',hash2(np.floor(P[...,2]*9),0*P[...,2].astype(int),3))*(1-.36*(((P[...,2]*9)%1)<.10))[...,None],0,1),(64,24),sym=False,fine=1)
    m.surf(cush((-.62,.86,0),(.98,.50,.62),6),18,7,trim('fff6e8') if 0 else (lambda P,N,A,B:mix('d8c8b4','fffaf0',smooth(-.6,.8,N[...,1]))),(40,20),sym=False,fine=1); m.surf(cush((-.62,1.12,0),(1.10,.09,.72),8),16,4,plain('4c88c8','284c84'),(24,8),sym=False,fine=1); c=None
    for x in(-.88,-.62,-.36):
        for s in(1,-1): c=m.surf(moved(lathe([(.085,0),(.085,.02),(.062,.03),(.001,.03)]),rot(90*s),(x,.90,s*.305)),10,3,lambda P,N,A,B:over(mix('5cb0ec','c8ecff',B),B<.55,rgb('d0a048')),(10,8),sym=False,share=c,fine=1)
    m.surf(lathe([(.06,.66),(.05,1.4),(.04,3.80),(.055,3.83),(.001,3.90)],c=(.10,0,0)),8,4,grain(*OAK,ax=1),(10,56),sym=False,fine=1); m.surf(limb([(.10,1.34,0),(1.55,1.30,0)],[.035,.028],ref=(0,1,0)),6,1,grain(*OAK,ax=0),(8,24),fine=1)
    def sail(P0,P1,P2,b):
        P0,P1,P2=(np.array(q,float) for q in(P0,P1,P2))
        def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); p=(P0*(1-u)[...,None]+P1*u[...,None])*(1-v)[...,None]+P2*v[...,None]; return p+V(0,0,b)*(np.sin(np.clip(u,0,1)*pi)*(1-v)*np.sin(np.clip(v*.85+.15,0,1)*pi))[...,None]
        return f
    p1=lambda P,N,A,B:over(over(rgb('fffaf0')*(.94+.06*np.sin(P[...,1]*19))[...,None],(P[...,1]>2.30)&(P[...,1]<2.52),rgb('4c94dc')),(P[...,1]>1.95)&(P[...,1]<2.17),rgb('4c94dc')); s1=sail((.16,1.42,0),(1.48,1.38,0),(.15,3.74,0),.26); s2=sail((-1.52,1.02,0),(.03,1.36,0),(.05,3.52,0),.20); t=m.surf(s1,6,8,p1,(40,56),sym=False,fine=1); m.surf(s1,6,8,None,(40,56),sym=False,share=t,fine=1,flip=True); t=m.surf(s2,6,8,lambda P,N,A,B:over(rgb('f47c54')*(.94+.06*np.sin(P[...,1]*19))[...,None],(np.abs(A-.5)>.47)|(B<.03),rgb('fff0dc')),(32,48),sym=False,fine=1); m.surf(s2,6,8,None,(32,48),sym=False,share=t,fine=1,flip=True)
    for q in(((-1.66,.86,0),(.07,3.76,0)),((1.56,.90,0),(.12,3.76,0))): m.surf(limb(q,[.010,.010]),4,1,plain('6c5c50'),(4,8),fine=1)
    m.face([(.10,3.80,0),(.10,3.66,0),(-.26,3.73,.04),(-.26,3.73,.04)],plain('ffd048'),(6,6),double=True); r=None
    for s in(1,-1): r=m.surf(moved(lathe([(.10,-.03),(.16,-.02),(.16,.03),(.10,.04)]),rot(90*s),(.72,.60,s*.585)),12,3,lambda P,N,A,B:np.where((((A*4)%1)<.5)[...,None],rgb('f05048'),rgb('fffaf0')),(16,6),sym=False,share=r,fine=1)
    m.shade=.9; return m
def barrel(at):
    m=Model(at); wd=lambda P,N,A,B:(lambda k,q:np.clip(mix('b87440','e0a058',hash2(k,k*0,5))*(1-.45*(np.abs(q-.5)>.44))[...,None]*(.93+.07*np.sin(P[...,1]*7+k*2.3+np.sin(q*8)))[...,None],0,1))(np.floor(A*14).astype(int),(A*14)%1); m.surf(lathe([(.375,0),(.43,.15),(.47,.35),(.48,.525),(.47,.70),(.43,.90),(.375,1.05),(.335,1.05),(.33,.99)]),20,8,wd,(84,40),sym=False,fine=1); h=None; ir=plain('8890b4','40466c')
    for y,r in((.13,.425),(.35,.473),(.70,.473),(.92,.425)): k=(.01 if y>.5 else -.01); h=m.surf(lathe([(r-.01,y-.045),(r+.018-k,y-.040),(r+.018+k,y+.040),(r-.01,y+.045)][::1]),20,3,ir,(24,4),sym=False,share=h,fine=1)
    m.surf(lathe([(.335,.99),(.001,.99)]),14,1,plain('d89c58'),(4,4),sym=False) if 0 else m.surf(lambda u,v:np.stack(np.broadcast_arrays((np.asarray(u,float)*2-1)*.30,1.0,(1-np.asarray(v,float)*2)*.30),-1)*1.,1,1,plain('d89c58'),(4,4),sym=False) if 0 else None
    m.surf(lathe([(.336,.985),(.18,.985),(.001,.985)]),16,2,lambda P,N,A,B:np.clip(mix('c08048','e4a860',hash2(np.floor(P[...,0]*9),0*P[...,0].astype(int),3))*(1-.4*(((P[...,0]*9)%1)<.12))[...,None],0,1),(28,20),sym=False,fine=1); m.surf(lathe([(.05,.98),(.045,1.025),(.001,1.03)],c=(.12,0,.10)),7,2,plain('8c5830','54301c'),(4,4),fine=1); m.shade=.9; return m
def umbrella(at):
    m=Model(at); turned(m,0,0,[(.34,0),(.36,.05),(.30,.12),(.10,.16),(.09,.30)],plain('fff4e4','b0a090'),14,(16,10)); turned(m,0,0,[(.042,.2),(.042,2.60)],lambda P,N,A,B:np.where((((P[...,1]*1.6+A)%1)<.5)[...,None],rgb('fff8ee'),rgb('7cc0ec')),8,(12,40)); n=8
    def top_(d):
        def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; r=1.25*np.cos(v*pi/2)**.92; k=1-.055*np.abs(np.sin(a*n/2))*(1-v)*1.6; return np.stack([np.sin(a)*r*k,1.86+d+.66*np.sin(v*pi/2)**1.0-.0*v,np.cos(a)*r*k],-1)
        return f
    st=lambda P,N,A,B:np.where((((A*n/2)%1)<.5)[...,None],rgb('f05450'),rgb('fffaf0'))*(.90+.12*smooth(0,.5,B)-.10*(np.abs(((A*n)%1)-.5)>.47))[...,None]; m.surf(top_(0),32,7,st,(96,32),sym=False,fine=1); m.surf(top_(-.015),32,7,lambda P,N,A,B:st(P,N,A,B)*.74,(64,16),sym=False,fine=1,flip=True)
    def val(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); p=top_(0)(u,0*v); return p-V(0,1,0)*((1-v)*(.13+.05*np.abs(np.sin(2*pi*u*n))))[...,None]
    vl=m.surf(val,64,1,lambda P,N,A,B:over(st(P,N,A,1+0*B),B<.22,rgb('ffd048')),(96,8),sym=False,fine=1); m.surf(val,64,1,None,(96,8),sym=False,share=vl,fine=1,flip=True); m.surf(ball((0,2.60,0),(.07,.09,.07)),8,6,plain('ffd048','b87c18'),(8,8),fine=1); r=None
    for i in range(n): a=i*2*pi/n; r=m.surf(limb([(np.sin(a)*.04,1.98,np.cos(a)*.04),(np.sin(a)*.74,2.27,np.cos(a)*.74)],[.013,.013]),4,1,plain('e8e0d4','988c84'),(4,8),share=r,fine=1)
    m.shade=.9; return m
def bollard(at):
    m=Model(at); ir=plain('5c6694','282c4c'); m.surf(lathe([(.36,0),(.36,.07),(.27,.13),(.215,.22),(.215,.56),(.25,.62),(.35,.68),(.36,.76),(.31,.85),(.16,.905),(.001,.92)]),26,10,ir,(32,32),sym=False,fine=1)
    def rope(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*4*v; b=2*pi*u; R=.245; y=.27+.24*v; return np.stack([np.sin(a)*(R+.040*np.cos(b)),y-.040*np.sin(b),np.cos(a)*(R+.040*np.cos(b))],-1)
    m.surf(rope,7,88,lambda P,N,A,B:mix('a87c48','f0d498',.5+.5*np.sin((A*3+B*190)*2*pi*.5)),(16,96),sym=False,fine=1); b=None
    for i in range(6): a=i*pi/3; b=m.surf(ball((np.sin(a)*.315,.075,np.cos(a)*.315),(.035,.025,.035)),6,4,plain('98a4cc','4c5478'),(4,4),share=b,fine=1)
    m.shade=.9; return m
# ------------------------------------------------------------------ the cellar
def rack(at):
    m=Model(at); W=grain('94603c','5c341c',ax=1); H=grain('94603c','5c341c',ax=0); p=None; q=None
    for x in(-1.44,0,1.44):
        for z in(-.40,.40): p=m.box((x,1.21,z),(.18,2.40,.16),W,(8,56),skip='d',share=p)
        for y in(.12,1.24,2.34): q=m.box((x,y,0),(.13,.13,.66),grain('94603c','5c341c',ax=2),(8,6),skip='fb',share=q)
    b=None
    for y in(.12,1.24,2.34):
        for z in(-.40,.40): b=m.box((0,y,z+(.06 if z>0 else -.06)),(3.06,.14,.08),H,(48,6),skip='',share=b)
    wd=lambda P,N,A,B:(lambda k,g:np.clip(mix('b87440','dc9c58',hash2(k,k*0,5))*(1-.45*(np.abs(g-.5)>.44))[...,None]*(.93+.07*np.sin(B*9+k*2.3))[...,None],0,1))(np.floor(A*12).astype(int),(A*12)%1); s=None; h=None; e=None; t=None; ir=plain('8890b4','40466c'); M=rot(90)
    for x in(-.72,.72):
        for y in(.71,1.83):
            c=(x,y-.0,0); s=m.surf(moved(lathe([(.36,-.46),(.42,-.22),(.44,0),(.42,.22),(.36,.46),(.325,.46),(.32,.42)]),M,c),14,6,wd,(56,28),sym=False,share=s,fine=1); e=m.surf(moved(lathe([(.325,.425),(.15,.425),(.001,.425)]),M,c),14,2,lambda P,N,A,B:np.clip(mix('c08048','e4a860',hash2(np.floor(A*6),0*A.astype(int),3))*(1-.25*(B<.10))[...,None]*(.94+.06*np.sin(B*30))[...,None],0,1),(24,16),sym=False,share=e,fine=1)
            for z,r in((-.33,.395),(-.14,.437),(.14,.437),(.33,.395)): h=m.surf(moved(lathe([(r-.01,z-.035),(r+.015,z-.032),(r+.015,z+.032),(r-.01,z+.035)]),M,c),14,3,ir,(16,4),sym=False,share=h,fine=1)
            t=m.surf(moved(lathe([(.045,.42),(.040,.56),(.001,.56)]),M,(x,y-.20,0)),7,2,plain('e0b058','845018'),(6,8),share=t,fine=1); m.surf(limb([(x-.05,y-.15,.51),(x+.05,y-.15,.51)],[.018,.018],ref=(0,1,0)),5,1,plain('e0b058','845018'),(4,4),fine=1)
    m.shade=.9; return m
def lantern(at):      # hangs from a chain; y=0 is where it is hung
    m=Model(at); ir=plain('7880ac','383c60'); l=None
    for i in range(5): y=.16-i*.145; M=rot(0,90*(i%2)); l=m.surf((lambda M,y:lambda u,v:(lambda a,b:np.stack([(.042+.014*np.cos(b))*np.cos(a),y+(.085+.014*np.cos(b))*np.sin(a),.014*np.sin(b)],-1)@M.T)(*np.broadcast_arrays(2*pi*np.asarray(v,float),2*pi*np.asarray(u,float))))(M,y),5,8,ir,(4,12),sym=False,share=l,fine=1)
    m.surf(lathe([(.10,-.74),(.30,-.755),(.315,-.73),(.16,-.60),(.06,-.56),(.05,-.50),(.001,-.48)]),12,6,ir,(24,16),sym=False,fine=1); g=lambda P,N,A,B:mix('ff9c28','fffcd0',np.exp(-(((B-.42)/.30)**2)-((((A*6)%1)-.5)/.42)**2)); m.surf(lathe([(.20,-1.16),(.235,-.75)]),6,1,g,(48,24),sym=False,hard=True); p=None
    for i in range(6): a=i*pi/3; p=m.surf(limb([(np.sin(a)*.215,-1.17,np.cos(a)*.215),(np.sin(a)*.245,-.74,np.cos(a)*.245)],[.022,.022]),5,1,ir,(4,12),share=p,fine=1)
    m.surf(lathe([(.001,-1.29),(.05,-1.28),(.06,-1.24),(.26,-1.20),(.27,-1.16),(.10,-1.15)]),12,5,ir,(24,12),sym=False,fine=1); m.shade=.6; return m
def pillar(at):
    m=Model(at); s=lambda k,ao=None:world('blocks',k,1.12,ao=ao); m.box((0,.14,0),(1.20,.26,1.20),s(.5),(32,8),skip='d'); m.surf(cush((0,.36,0),(1.10,.22,1.10),8),16,5,s(.5),(40,8),sym=False,fine=1); m.box((0,2.52,0),(.84,4.2,.84),s(.60,lambda P:.72+.30*smooth(.4,1.3,P[...,1])*(1-.4*smooth(4.0,4.6,P[...,1]))),(44,128),skip='td'); m.surf(cush((0,4.62,0),(1.02,.20,1.02),8),16,5,s(.5),(40,8),sym=False,fine=1); m.box((0,4.87,0),(1.20,.34,1.20),s(.5),(32,8)); ir=plain('7880ac','383c60'); b=None
    for y in(1.30,3.70): m.box((0,y,0),(.92,.14,.92),lambda P,N,A,B:over(mix('484e78','8088b4',smooth(0,.9,B)),np.hypot(((A*3)%1-.5)*1.0,(B-.5)*.46)<.12,rgb('b0b8dc')),(32,6),skip='') 
    m.shade=.9; return m
def pipes(at):
    m=Model(at); G=lambda P,N,A,B:mix('246c50','74dca0',smooth(-.7,.9,N[...,1]*.5+N[...,2]*.6+N[...,0]*.3)); K=lambda P,N,A,B:mix('8c4420','ffb070',smooth(-.7,.9,N[...,1]*.5+N[...,2]*.6+N[...,0]*.3)); I=plain('8890b4','40466c'); a=.34
    def bend(P,r):
        Q=[np.array(P[0],float)]; T=[]
        for i in range(1,len(P)-1): p0,p,p1=(np.array(P[j],float) for j in(i-1,i,i+1)); d0,d1=norm(p-p0),norm(p1-p); Q+= [p-d0*r,p-d0*r*.35+d1*r*.10,p+d1*r*.35-d0*r*.10,p+d1*r]
        return Q+[np.array(P[-1],float)]
    import cast3; tb=lambda P,r:cast3.limb(P,[r]*len(P),ref=(0,0,1)); Q=bend([(-.50,0,0),(-.50,2.10,0),(.93,2.10,0),(.93,5.0,0)],.34); m.surf(tb(Q,.225),14,36,G,(32,128),sym=False,fine=1); f=None
    for c,M in(((-.50,.55,0),0),((-.50,1.55,0),0),((.21,2.10,0),1),((.93,2.75,0),0),((.93,4.45,0),0)): R=rot(0,0,90) if M else np.eye(3); f=m.surf(moved(lathe([(.22,-.09),(.28,-.08),(.28,.08),(.22,.09)]),R,c),14,3,G,(24,6),sym=False,share=f,fine=1)
    m.surf(tb(bend([(.30,0,-.02),(.30,5.0,-.02)],.1)[:1]+[np.array(q,float) for q in((.30,1.2,-.24),(.30,2.9,-.24),(.30,5.0,-.02))],.10),10,20,K,(16,96),sym=False,fine=1) if 0 else m.surf(limb([(.44,0,-.42),(.44,5.0,-.42)],[.105,.105]),10,1,K,(16,96),sym=False,fine=1); b=None
    for y in(.8,2.6,4.2): b=m.surf(lathe([(.10,y-.07),(.14,y-.06),(.14,y+.06),(.10,y+.07)],c=(.44,0,-.42)),10,3,I,(16,4),sym=False,share=b,fine=1)
    W=V(-.50,1.05,.22); m.surf(moved(lathe([(.075,0),(.06,.16)]),rot(90),W),8,1,I,(8,6),sym=False,fine=1); m.surf((lambda u,v:(lambda a,b:np.stack([(.185+.035*np.cos(b))*np.sin(a),(.185+.035*np.cos(b))*np.cos(a),.035*np.sin(b)],-1))(*np.broadcast_arrays(2*pi*np.asarray(v,float),2*pi*np.asarray(u,float)))+W+V(0,0,.17)),6,16,plain('f05448','8c2030'),(8,32),sym=False,fine=1); s=None
    for t in(0,60,120): d=V(np.cos(np.radians(t)),np.sin(np.radians(t)),0)*.18; s=m.surf(limb([W+V(0,0,.17)-d,W+V(0,0,.17)+d],[.020,.020]),5,1,plain('f05448','8c2030'),(4,8),share=s,fine=1)
    m.surf(moved(lathe([(.17,0),(.17,.05),(.145,.06)]),rot(90),(.93,3.6,.21)),14,2,I,(16,4),sym=False,fine=1); m.face([(.93+x,3.6+y,.262) for x,y in((-.15,-.15),(.15,-.15),(.15,.15),(-.15,.15))],lambda P,N,A,B:(lambda x,y,r:np.concatenate([over(over(over(rgb('fffaf0')*np.ones(P.shape),(r>.62)&(r<.84)&(np.abs(((np.arctan2(y,x)/(2*pi)*10)%1)-.5)<.12),rgb('404468')),(np.abs(x*.6-y*.8)<.07)&(x*.8+y*.6>-.1)&(r<.72),rgb('e84c40')),r<.12,rgb('404468')),((r<.98)*1.)[...,None]],-1))((A-.5)*2,(B-.5)*2,np.hypot(A-.5,B-.5)*2),(20,20)); m.shade=.9; return m
def bottles(at):
    m=Model(at); W=grain('94603c','5c341c',ax=0); m.box((0,.80,0),(2.0,.10,.60),W,(48,6),paints={'t':W}); g=None
    for x in(-.82,.82): g=m.box((x,.38,0),(.12,.76,.50),grain('94603c','5c341c',ax=1),(8,24),skip='d',share=g)
    m.box((0,.30,0),(1.62,.08,.44),W,(40,6),skip='lr'); cor=None; lb=None; sh=None
    for x,z,c,d,h,t in((-.74,.02,'58c878','186838',.60,0),(-.40,-.04,'e87088','8c1c48',.70,1),(-.04,.04,'58a8f0','18488c',.56,2),(.32,-.02,'f8c050','a86410',.70,0),(.68,.03,'b080e8','54289c',.60,1)):
        y=.852; r=.125; prof=[(.115,y),(r,y+.03),(r,y+h*.52),(.10,y+h*.66),(.043,y+h*.76),(.04,y+h*.93),(.055,y+h*.94),(.055,y+h)] if t!=2 else [(.10,y),(.16,y+.08),(.17,y+.20),(.12,y+.32),(.045,y+.40),(.04,y+.52),(.055,y+.53),(.055,y+h)]
        G=lambda P,N,A,B,c=c,d=d:over(mix(d,c,smooth(-.3,.95,N[...,0]*-.5+N[...,2]*.5+N[...,1]*.4)),(N[...,0]*-.75+N[...,2]*.60>.93)&(B>.12),(1,1,1)); m.surf(lathe(prof,c=(x,0,z)),12,7,G,(20,28),sym=False,fine=1); cor=m.surf(lathe([(.036,y+h-.02),(.040,y+h+.06),(.001,y+h+.06)],c=(x,0,z)),7,2,plain('d8a868','8c6030'),(6,4),share=cor,fine=1); L=(lambda P,N,A,B,c=c:over(over(np.broadcast_to(rgb('fff4dc'),P.shape)*1.,(B<.12)|(B>.88),rgb(c)),np.hypot((((A+.5)%1)-.5)*3.2,(B-.5)*.8)<.20,rgb(c))); y0,y1,R=(y+.10,y+.29,r+.004) if t!=2 else (y+.10,y+.21,.172); m.surf(lathe([(R if t!=2 else .166,y0),(R,y1)],c=(x,0,z)),12,1,L,(28,12),sym=False,fine=1)
    c=None
    for x,q in((-.42,0),(.02,20),(.44,-15)): m.box((x,.43,0),(.34,.19,.28),lambda P,N,A,B:over(rgb('c88c4c')*(.9+.1*np.sin(A*20))[...,None],((B*3)%1<.10)|(np.abs(A-.5)>.44),rgb('7c4c28')),(20,12),M=rot(0,q),skip='d') if 0 else None
    for x,c_ in((-.5,'d86848'),(0,'5890c8'),(.5,'70a858')): m.surf(lathe([(.11,.34),(.13,.37),(.13,.56),(.10,.60)],c=(x,0,0)),12,3,plain(c_),(12,10),fine=1); m.surf(lathe([(.115,.59),(.118,.65),(.001,.66)],c=(x,0,0)),12,2,plain('e0e4f0','787c98'),(10,6),fine=1)
    m.shade=.9; return m
# ------------------------------------------------------------------ snow
SNOWP=lambda P,N,A,B:mix('a8c0ec','ffffff',smooth(-.75,.55,N[...,1]*.8+N[...,2]*.25+.12*(noise(P,5,3)-.5)))
def snowman(at):
    m=Model(at); s=None
    for y,r,q in((.60,.70,.90),(1.42,.50,.92),(2.02,.36,.96)): s=m.surf(lumpy((0,y,0),(r,r*q,r),y,.025,1.4),16,11,SNOWP,(40,28),sym=False,share=s,fine=1)
    b=None
    for y,z in((1.62,.455),(1.40,.500),(1.18,.455)): b=m.surf(ball((0,y,z),(.048,.048,.030)),8,5,plain('484c70','10121c'),(6,6),share=b,fine=1)
    e=None
    for x in(-.125,.125): e=m.surf(ball((x,2.12,.325),(.050,.062,.035)),9,6,lambda P,N,A,B:over(plain('34384c','0c0e18')(P,N,A,B),N[...,1]*.6+N[...,2]*.6-N[...,0]*.3>.86,(1,1,1)),(8,8),sym=False,share=e,fine=1)
    m.surf(moved(lathe([(.070,-.03),(.055,.12),(.028,.27),(.001,.36)]),rot(84),(0,2.0,.33)),9,4,lambda P,N,A,B:mix('d86818','ffa848',smooth(-.4,.9,N[...,1]))*(1-.14*(((B*6)%1)<.15))[...,None],(12,20),sym=False,fine=1); k=None
    for i in range(5): a=-.50+i*.25; k=m.surf(ball((np.sin(a)*.315,1.885-.035*np.cos(a*3.),np.cos(a)*.315),(.022,.022,.018)),6,4,plain('40445c','10121c'),(4,4),share=k,fine=1)
    kn=lambda P,N,A,B:np.where(((np.floor(A*10))%2<1)[...,None],rgb('e84c50'),rgb('48a868'))*(.80+.10*np.sin(B*40)*np.sin(A*160)+.18*smooth(-.6,.8,N[...,1]))[...,None]; m.surf(lathe([(.33,1.66),(.40,1.69),(.42,1.77),(.39,1.85),(.31,1.87)]),18,4,kn,(80,14),sym=False,fine=1); m.surf(cush((.20,1.45,.46),(.20,.52,.09),5,rot(-8,8,6)),12,7,lambda P,N,A,B:over(np.where((np.floor((P[...,1]-1.2)*10)%2<1)[...,None],rgb('e84c50'),rgb('48a868'))*(.86+.16*smooth(-.6,.8,N[...,2]))[...,None],P[...,1]<1.235,rgb('fff4e0')),(16,28),sym=False,fine=1)
    ht=lambda P,N,A,B:mix('181c34','545c8c',smooth(-.4,.9,N[...,1]*.6+N[...,2]*.5)); m.surf(lathe([(.30,2.285),(.46,2.29),(.47,2.32),(.45,2.345),(.29,2.36),(.27,2.55),(.29,2.80),(.27,2.83),(.001,2.83)]),18,8,ht,(32,24),sym=False,fine=1); m.surf(lathe([(.290,2.36),(.300,2.375),(.286,2.46),(.27,2.47)]),18,3,plain('f05450','98283c'),(20,6),sym=False,fine=1); a=None; t=None
    for s_ in(-1,1): a=m.surf(limb([(s_*.40,1.52,0),(s_*.70,1.72,.04),(s_*.96,1.96,.06)],[.040,.032,.018]),6,3,tiled('bark',1,2),(8,20),share=a,fine=1); [m.surf(limb(q,[.018,.010]),5,1,tiled('bark',1,1),(4,8),fine=1) for q in(((s_*.80,1.81,.05),(s_*.80,1.98,.12)),((s_*.86,1.86,.05),(s_*1.0,1.86,.10)))]
    m.surf(ball((.34,2.43,.02),(.06,.06,.06)),7,5,plain('ffd048','b87c18'),(6,6),fine=1) if 0 else None; m.shade=.9; return m
def igloo(at):
    m=Model(at); r_=[0,.25,.50,.74,.92,1.]; 
    def dome(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; b=v*pi/2; return np.stack([1.5*np.cos(b)**.92*np.sin(a),1.52*np.sin(b),1.5*np.cos(b)**.92*np.cos(a)],-1)
    def blk(nx,rows,key):
        def f(P,N,A,B): t=B*rows; r=np.floor(t); x=A*np.maximum(3,np.round(nx*np.cos(np.clip(r/rows,0,1)*pi/2)**.8))+.5*(r%2); e=np.minimum(np.minimum(t%1,1-t%1)*1.,np.minimum(x%1,1-x%1)*1.6); c=mix('c0dafa','ffffff',hash2(np.floor(x),r,4)*.45+.45*(t%1)); return np.clip(mix('78a4e0',c,smooth(.01,.10,e))*(1.04-.10*smooth(.10,.0,e))[...,None],0,1)
        return f
    m.surf(dome,26,12,blk(13,5,0),(112,56),sym=False,fine=1)
    pr=lambda s,z0,z1,x=1.:(lambda u,v:(lambda a,t:np.stack([np.sin(a)*.62*s,np.maximum(0,.02+np.cos(a)*.86*s) if 0 else np.cos(a)*.86*s,z0+(z1-z0)*t],-1))(*np.broadcast_arrays((np.asarray(u,float)-.5)*pi*1.0,np.asarray(v,float))))
    arch=lambda P,N,A,B:(lambda x,y:np.clip(mix('78a4e0',mix('c8dffa','ffffff',hash2(np.floor(x),np.floor(y),2)*.6+.3),smooth(.01,.10,np.minimum(np.minimum(x%1,1-x%1),np.minimum(y%1,1-y%1)))),0,1))(A*7,B*2); m.surf(pr(1.,1.10,2.0),16,2,arch,(64,20),sym=False,fine=1,wrap=False,flip=True); lip=lambda u,v:(lambda a,t:np.stack([np.sin(a)*(.62-.16*t),np.cos(a)*(.86-.18*t),2.0+.05*np.sin(t*pi)],-1))(*np.broadcast_arrays((np.asarray(u,float)-.5)*pi,np.asarray(v,float))); m.surf(lip,16,3,lambda P,N,A,B:(mix('78a4e0',mix('d8e8fc','ffffff',hash2(np.floor(A*7),0*A.astype(int),2)),smooth(.01,.10,np.minimum((A*7)%1,1-(A*7)%1)))),(64,8),sym=False,fine=1,wrap=False,flip=True)
    m.surf(lambda u,v:(lambda a,t:np.stack([np.sin(a)*.46,np.cos(a)*.68,2.0-.48*t],-1))(*np.broadcast_arrays((np.asarray(u,float)-.5)*pi,np.asarray(v,float))),14,1,lambda P,N,A,B:mix('6c98d8','1c3058',B),(16,12),sym=False,fine=1,wrap=False); m.surf(lambda u,v:(lambda a,t:np.stack([np.sin(a)*.46*(1-t),np.cos(a)*.68*(1-t),1.52+0*t],-1))(*np.broadcast_arrays((np.asarray(u,float)-.5)*pi,np.asarray(v,float))),14,1,lambda P,N,A,B:mix('142444','ffb850',.55*smooth(.5,.0,P[...,1])),(12,10),sym=False,wrap=False,flip=True); s=None
    for x,z,q in((.95,1.62,.30),(-.98,1.58,.34),(-1.42,.55,.26),(1.45,-.2,.24)): s=m.surf(lumpy((x,.04,z),(q*1.4,q*.75,q),q*9,.05),9,6,SNOWP,(20,12),sym=False,share=s,fine=1)
    m.surf(lumpy((0,1.52,0),(.34,.10,.32),2,.06),10,5,SNOWP,(16,8),sym=False,fine=1); m.shade=.9; return m
def lamppost(at):
    m=Model(at); ir=plain('5c6898','262c50'); turned(m,0,0,[(.24,0),(.25,.08),(.19,.14),(.17,.34),(.10,.42),(.13,.48),(.07,.56),(.055,2.30),(.09,2.35),(.055,2.42),(.06,2.66),(.12,2.72),(.17,2.76),(.17,2.80)],ir,10,(20,56)); 
    g=lambda P,N,A,B:mix('ffb440','fffce0',np.exp(-(((B-.45)/.32)**2)-((((A*6)%1)-.5)/.40)**2)); m.surf(lathe([(.14,2.80),(.25,3.20)]),6,1,g,(48,24),sym=False,hard=True); p=None
    for i in range(6): a=i*pi/3; p=m.surf(limb([(np.sin(a)*.150,2.79,np.cos(a)*.150),(np.sin(a)*.262,3.21,np.cos(a)*.262)],[.018,.018]),5,1,ir,(4,12),share=p,fine=1)
    m.surf(lathe([(.25,3.19),(.33,3.20),(.33,3.24),(.18,3.36),(.06,3.42),(.001,3.42)]),12,5,ir,(16,12),sym=False,fine=1); m.surf(lathe([(.345,3.235),(.35,3.27),(.24,3.38),(.10,3.46),(.001,3.475)]),12,4,SNOWP,(20,12),sym=False,fine=1); m.surf(ball((0,3.49,0),(.035,.045,.035)),6,5,plain('f8cc60','986818'),(4,4),fine=1); m.surf(limb([(-.26,2.36,0),(.26,2.36,0)],[.022,.022],ref=(0,1,0)),5,1,ir,(4,12),fine=1)
    b=None
    for s in(-1,1): b=m.surf(ball((s*.27,2.36,0),(.035,.035,.035)),6,5,plain('f8cc60','986818'),(4,4),share=b,fine=1)
    M=V(0,2.36,.075); w=m.surf((lambda u,v:(lambda a,b_:np.stack([(.17+.05*np.cos(b_))*np.sin(a),(.17+.05*np.cos(b_))*np.cos(a),.05*np.sin(b_)],-1))(*np.broadcast_arrays(2*pi*np.asarray(v,float),2*pi*np.asarray(u,float)))+M),6,16,lambda P,N,A,B:over(mix('1c6838','68c868',noise(P,22,2)),hash2(np.floor(B*26),np.floor(A*4),6)>.90,rgb('f05048')),(14,48),sym=False,fine=1)
    for s in(-1,1): m.surf(ball(M+V(s*.065,-.18,.05),(.07,.042,.03)),7,5,plain('f05450','98283c'),(6,6),fine=1)
    m.surf(ball(M+V(0,-.18,.065),(.03,.03,.03)),6,4,plain('f05450','98283c'),(4,4),fine=1); m.shade=.9; return m
# ------------------------------------------------------------------ furniture of the big house, made for size 4: tops and sides where the course has them
def loop(c,x,z,r,e=7.,n=28):
    """a cord that lies round a cushion"""
    a=np.arange(n+1)*2*pi/n; s_=lambda t:np.where(np.abs(t)<1e-9,0,np.sign(t)*np.abs(t)**(2/e)); return limb([(c[0]+x*s_(np.sin(t)),c[1],c[2]+z*s_(np.cos(t))) for t in a],[r]*(n+1),ref=(0,1,0))
def cloth4(c,k=1.):
    """cloth of a couch: a soft weave with little diamonds in it"""
    c=rgb(c); lt=np.minimum(c*1.22+.04,1)
    def f(P,N,A,B):
        q=np.abs(N); h=np.where(q[...,0]>np.maximum(q[...,1],q[...,2]),P[...,2],P[...,0]); v=np.where(q[...,1]>np.maximum(q[...,0],q[...,2]),P[...,2],P[...,1]); a,b=((h+v)*4.2*k)%1-.5,((h-v)*4.2*k)%1-.5; o=mix(c,lt,.13*((a*b)>0))
        w=.97+.03*np.sin(P[...,0]*90)*np.sin(P[...,1]*90+P[...,2]*90)+.06*(noise(P,3.2,4)-.5); return np.clip(o*(w*(.70+.38*smooth(-.8,.9,N[...,1])))[...,None],0,1)
    return f
def bigsofa(at):
    m=Model(at); c='5484dc'; d='426cc4'; pp=plain('8cb4f4','3c60b0'); L=cloth4(c); D=cloth4(d); f=None
    for x in(-2.02,2.02):
        for z in(-.86,.86): f=turned(m,x,z,[(.06,0),(.10,.05),(.075,.09),(.12,.17),(.12,.20)],plain('9c6034','54301c'),10,(12,12),f)
    m.surf(cush((0,.315,.0),(3.62,.31,1.94),12),24,6,D,(96,20),sym=False,fine=1); m.surf(cush((0,.98,-.80),(3.62,1.62,.48),9),24,8,D,(96,48),sym=False,fine=1)
    q=b=a=p=None; k=None; t=None
    for s in(-1,1):
        q=m.surf(cush((s*.875,.600,.13),(1.74,.31,1.66),9),28,8,L,(80,56),sym=False,share=q,fine=1); m.surf(loop((s*.875,.60,.13),.873,.833,.020,9,28),5,28,pp,(4,32),sym=False,fine=1)
        B=cush((s*.875,1.27,-.515),(1.72,1.14,.40),5); X=[(s*.875+i*.50,1.27+j*.27) for i in(-1,0,1) for j in(-1,1)]
        def tuft(u,v,B=B,X=X):                                                # the cloth is drawn in where a button sits
            P=B(u,v).copy(); f_=P[...,2]>-.515
            for x,y in X: P[...,2]-=np.where(f_,.075*np.exp(-((P[...,0]-x)**2+(P[...,1]-y)**2)/.020),0)
            return P
        b=m.surf(tuft,36,16,L,(80,64),sym=False,share=b,fine=1)
        for x,y in X: k=m.surf(ball((x,y,-.375),(.045,.045,.030)),8,4,pp,(8,6),share=k,fine=1)
        a=m.surf(cush((s*2.025,.62,.0),(.50,.96,2.06),7),22,8,D,(48,56),sym=False,share=a,fine=1)      # the arm, and the thick roll on it
        r=lambda u,v,s=s:(lambda g:np.stack([s*2.025+g[...,0]*.29,1.02+np.minimum(g[...,1]*.24,.18),g[...,2]],-1))(cush((0,0,0),(2,2,2.1),2.6)(u,v)*V(1,1,1)); 
        prof=lathe([(.001,-1.09),(.13,-1.09),(.225,-1.06),(.255,-1.0),(.255,1.0),(.225,1.06),(.13,1.09),(.001,1.09)]); t=m.surf(lambda u,v,s=s:(lambda g:np.stack([s*2.025+g[...,0]*1.10,1.0+np.minimum(-g[...,2]*.96,.205),g[...,1]],-1))(prof(u,v)),18,7,L,(56,56),sym=False,share=t,fine=1)
        for z in(1.075,): m.surf(moved(lathe([(.11,0),(.085,.03),(.001,.045)]),rot(90),(s*2.025,1.0,z)),12,3,pp,(12,8),sym=False,fine=1)
    sq=lambda P,N,A,B:over(over(cloth3('e8504c')(P,N,A,B),np.abs(((P[...,0]*3.4)%1)-.5)<.07,rgb('ffd070')),np.abs(((P[...,2]*3.4)%1)-.5)<.07,rgb('ffd070'))
    m.surf(cush((-.75,.875,.10),(1.0,.25,.90),4.5),24,8,sq,(56,48),sym=False,fine=1); m.surf(loop((-.75,.872,.10),.502,.452,.018,4.5,24),5,24,plain('ffdc88','b07830'),(4,24),sym=False,fine=1)
    m.shade=.9; return m
def bigtable(at):
    m=Model(at); W=grain(*OAK,k=5,ax=0); m.surf(cush((0,1.675,0),(3.76,.15,2.26),16),40,6,lambda P,N,A,B:over(W(P,N,A,B),(np.abs(((P[...,2]*2.2)%1)-.5)>.485)&(N[...,1]>.6),rgb('8c5424')),(128,88),sym=False,fine=1)
    for s in(1,-1): m.box((0,1.53,s*.90),(3.1,.16,.07),W,(64,6),skip='t'); m.box((s*1.60,1.53,0),(.07,.16,1.66),grain(*OAK,ax=2),(8,40),skip='t')
    t=None
    for x in(-1.60,1.60):
        for z in(-.875,.875): t=turned(m,x,z,[(.07,0),(.105,.05),(.075,.14),(.085,.40),(.125,.74),(.085,1.0),(.12,1.06),(.08,1.12),(.135,1.22),(.135,1.62)],grain(*OAK,ax=1),14,(32,72),t)
    ck=lambda P,N,A,B:(lambda x,z:np.clip(mix(mix('fffaf0','f4a09c',((x*4)%1<.5)*.5+((z*4)%1<.5)*.5),'e4504c',((x*4)%1<.5)&((z*4)%1<.5))*(.80+.22*smooth(-.2,.9,N[...,1]))[...,None],0,1))(P[...,0]+np.where(np.abs(P[...,0])>1.88,P[...,1],0),P[...,2])
    def runner(u,v):                                                          # a cloth over the middle that hangs down at both ends
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); s=(u-.5)*2*2.42; z=(.5-v)*1.36; e=1.905; r=.05; a=np.abs(s); h=np.clip(a-e,0,None); x=np.sign(s)*np.where(a<e,a,e+r*np.minimum(h/r,1)); y=np.where(a<e,1.757,1.757-np.maximum(h-r*.5,0)); return np.stack([x+np.sign(s)*.014*(1+np.sin(z*16))*np.clip(h*4,0,1),y,z],-1)
    m.surf(runner,40,12,ck,(128,56),sym=False,fine=1); m.surf(lambda u,v:runner(1-np.asarray(u,float),v)*V(.995,1,1)-V(0,.004,0),40,2,lambda P,N,A,B:np.broadcast_to(rgb('c89890'),P.shape)*1.,(16,8),sym=False,fine=1)
    Y=1.758; pl=lambda P,N,A,B:(lambda r:over(over(np.broadcast_to(rgb('fdf6ea'),P.shape)*(.84+.18*smooth(-.4,.9,N[...,1]))[...,None],np.abs(r-.355)<.018,rgb('3c78d0')),np.abs(r-.315)<.007,rgb('3c78d0')))(np.hypot(P[...,0]-.5,P[...,2]+.125)); m.surf(lathe([(.17,Y),(.20,Y+.02),(.33,Y+.07),(.405,Y+.112),(.39,Y+.117),(.30,Y+.085),(.20,Y+.060),(.001,Y+.055)],c=(.5,0,-.125)),24,7,pl,(48,32),sym=False,fine=1)
    fi=lambda P,N,A,B:over(np.clip(mix('f07828','ffb85c',smooth(-.5,.9,N[...,1]))*1.,0,1),np.abs(((P[...,0]*17)%1)-.5)<.14,rgb('d8601c')); m.surf(ball((.47,Y+.105,-.125),(.19,.05,.085)),14,6,fi,(32,20),sym=False,fine=1); m.surf(ball((.70,Y+.105,-.125),(.075,.028,.10)),8,4,plain('f07828','b84c14'),(12,8),sym=False,fine=1); m.surf(ball((.355,Y+.145,-.095),(.016,.016,.016)),6,4,plain('2c2030','100810'),(4,4),sym=False,fine=1)
    mg=lambda P,N,A,B:(lambda y:over(over(mix('2c8c54','6cd08c',smooth(-.7,.8,N[...,1]+N[...,0]*.4)),np.abs(y-.20)<.05,rgb('fff6e4')),np.abs(y-.20)<.012,rgb('2c8c54')))(P[...,1]-Y); C=(-.75,0,.125); m.surf(lathe([(.17,Y),(.20,Y+.02),(.215,Y+.10),(.215,Y+.375),(.205,Y+.392),(.185,Y+.375),(.18,Y+.33)],c=C),18,6,mg,(48,32),sym=False,fine=1); m.surf(lathe([(.183,Y+.335),(.001,Y+.335)],c=C),18,1,lambda P,N,A,B:mix('fff0d8','e8c8a0',np.hypot(P[...,0]-C[0],P[...,2]-C[2])*5),(16,8),sym=False,fine=1)
    m.surf(limb([(-.545,Y+.31,.125),(-.44,Y+.31,.125),(-.40,Y+.20,.125),(-.44,Y+.09,.125),(-.545,Y+.09,.125)],[.028]*5,ref=(0,0,1)),8,10,plain('6cd08c','2c8c54'),(8,20),sym=False,fine=1); m.shade=.9; return m
def bigchair(at):
    m=Model(at); W=grain(*OAK,ax=1); H=grain(*OAK,ax=2); t=None; r=None
    for x in(-.34,.34):
        for z in(-.34,.34): t=turned(m,x,z,[(.045,0),(.065,.04),(.05,.12),(.065,.42),(.05,.55),(.07,.60),(.07,.72)],W,10,(16,40),t)
    for z in(-.34,.34): m.surf(limb([(-.33,.25,z),(.33,.25,z)],[.028,.028]),7,1,grain(*OAK,ax=0),(8,24),sym=False,fine=1)
    m.surf(cush((0,.735,0),(.89,.10,.89),10),24,5,grain(*OAK,ax=0),(48,40),sym=False,fine=1); m.surf(cush((.02,.805,0),(.78,.10,.80),6),24,6,cloth3('e0504c'),(48,40),sym=False,fine=1); m.surf(loop((.02,.80,0),.392,.402,.013,6,24),5,24,plain('ffb09c','a83838'),(4,16),sym=False,fine=1)
    for z in(-.37,.37): r=m.surf(limb([(-.455,.70,z),(-.46,1.3,z),(-.465,1.90,z)],[.050,.045,.040],ref=(0,0,1)),9,3,W,(12,56),sym=False,share=r,fine=1); m.surf(ball((-.465,1.93,z),(.06,.055,.06)),9,6,plain('d89c58','a8642c'),(10,8),sym=False,fine=1)
    for y,h in((1.76,.22),(1.12,.12)): m.surf(cush((-.465,y,0),(.05,h,.70),8),20,6,H,(48,20),sym=False,fine=1)
    s=None
    for z in(-.22,-.075,.075,.22): s=m.surf(cush((-.465,1.42,z),(.035,.58,.075),6),12,4,W,(12,40),sym=False,share=s,fine=1)
    m.shade=.9; return m
def biglamp(at):
    m=Model(at); sh=lambda P,N,A,B:np.clip(mix('e85450','ff9c84',smooth(-.8,.9,N[...,1]))*(1+.07*np.sin(A*2*pi*24))[...,None],0,1); gd=plain('ffdc88','b47c30')
    m.surf(lathe([(1.10,3.10),(1.08,3.20),(1.0,3.285),(.92,3.30),(.30,3.302),(.001,3.302)]),32,5,sh,(96,40),sym=False,fine=1); m.surf(lathe([(.001,3.24),(.95,3.22),(1.09,3.10)]),32,2,lambda P,N,A,B:mix('fff4c0','f4b070',np.hypot(P[...,0],P[...,2])),(48,16),sym=False,fine=1); m.surf(lathe([(1.09,3.075),(1.13,3.10),(1.09,3.13)]),32,2,gd,(24,6),sym=False,fine=1)
    m.surf(ball((0,3.06,0),(.20,.20,.20)),14,8,lambda P,N,A,B:np.broadcast_to(rgb('fffbe0'),P.shape)*1.,(8,8),sym=False,fine=1); m.surf(lathe([(.17,3.30),(.13,3.36),(.05,3.40),(.022,3.44),(.022,4.5)]),10,4,gd,(12,24),sym=False,fine=1); m.shade=1.; return m
# ------------------------------------------------------------------ the giant kitchen, the clock tower, the wine cellar
MINT=('a8e4d4','5cac9c')
def enamel(a,b,k=.0): return lambda P,N,A,B:np.clip(mix(a,b,.5-.5*smooth(-.6,.9,N[...,1])+k)+.02*np.sin(P[...,1:2]*5),0,1)
def handle(m,a,b,out=(0,0,.09),r=.026,p=None): a,b,o=V(*a),V(*b),V(*out); m.surf(limb([a,a+o,b+o,b],[r]*4,ref=(1,0,0) if abs(a[0]-b[0])<.01 else (0,1,0)),7,8,p or plain('f0f4fc','8890a8'),(8,16),sym=False,fine=1)
def fridge(at):
    m=Model(at); E=enamel('b8ece0','5cae9e'); ln=plain('f4f8fc','a0a8bc')
    m.surf(cush((0,1.86,-.10),(1.72,3.48,1.28),12),28,8,E,(64,72),sym=False,fine=1)
    for y,h in((1.33,2.26),(3.02,1.08)): m.surf(cush((0,y,.60),(1.66,h,.24),9),28,8,E,(72,int(h*36)),sym=False,fine=1)
    handle(m,(-.62,1.55,.71),(-.62,2.25,.71)); handle(m,(-.62,2.70,.71),(-.62,3.12,.71))
    m.surf(cush((.38,3.26,.725),(.56,.16,.03),5),14,4,ln,(16,8),sym=False,fine=1)
    for x,y,c in((.35,2.12,'f05858'),(-.05,1.92,'ffc840'),(.55,1.72,'5898f0')): m.surf(ball((x,y,.735),(.05,.05,.03)),9,5,plain(c,'804040'),(8,8),sym=False,fine=1)
    m.face([(.10,1.42,.737),(.62,1.46,.737),(.60,2.08,.737),(.08,2.04,.737)],lambda P,N,A,B:(lambda x,y:over(over(over(over(np.broadcast_to(rgb('fffaf0'),P.shape)*1.,((x-.5)/.26)**2+((y-.42)/.24)**2<1,rgb('343048')),(np.abs(x-.32)+np.abs(y-.66)*.7<.12)|(np.abs(x-.68)+np.abs(y-.66)*.7<.12),rgb('343048')),((x-.5)/.13)**2+((y-.33)/.11)**2<1,rgb('ffffff')),(np.hypot(x-.40,y-.47)<.035)|(np.hypot(x-.60,y-.47)<.035),rgb('a8e060')))(A,B),(32,40))
    for x in(-.66,.66):
        for z in(-.55,.45): m.surf(lathe([(.09,0),(.07,.14)],c=(x,0,z)),9,1,plain('5c6078','282c40'),(8,8),sym=False,fine=1)
    m.shade=.9; return m
def counter(at):
    m=Model(at); W=enamel('fff4e0','d4b898'); K=grain(*OAK,k=5,ax=0)
    m.box((0,.10,-.06),(4.92,.20,1.30),plain('8c6c50','54402c'),(64,8),skip='tdlrb'); m.box((0,.77,-.03),(4.98,1.16,1.40),W,(96,24),skip='tdb')
    d=None; q=None
    for i in range(6):
        x=-2.07+i*.828; d=m.surf(cush((x,.64,.69),(.77,.80,.09),12),20,6,lambda P,N,A,B,x=x:(lambda r:over(np.clip(mix('fffaec','d8c0a0',.5-.5*smooth(-.6,.9,N[...,1])),0,1),(r>.80)&(r<.88),rgb('dcc4a4')))(np.maximum(np.abs(P[...,0]-x)/.385,np.abs(P[...,1]-.64)/.40)),(40,40),sym=False,share=d,fine=1); s=1 if i%2==0 else -1; m.surf(ball((x+s*.28,.72,.755),(.038,.038,.035)),9,5,plain('ffd880','a87830'),(8,6),sym=False,fine=1)
        if i!=1: q=m.surf(cush((x,1.21,.69),(.77,.24,.09),10),18,5,lambda P,N,A,B:np.clip(mix('fffaec','d8c0a0',.5-.5*smooth(-.6,.9,N[...,1])),0,1),(32,14),sym=False,share=q,fine=1); m.surf(ball((x,1.21,.755),(.038,.038,.035)),9,5,plain('ffd880','a87830'),(8,6),sym=False,fine=1)
    m.surf(cush((0,1.425,.0),(5.0,.15,1.50),20),44,6,K,(160,56),sym=False,fine=1)
    m.surf(cush((-1.20,1.488,.0),(1.24,.05,.98),8),28,5,plain('f4f8ff','98a4bc'),(40,20),sym=False,fine=1)
    m.face([(-1.74,1.516,.41),(-.66,1.516,.41),(-.66,1.516,-.41),(-1.74,1.516,-.41)],lambda P,N,A,B:(lambda e,n:over(mix('58b8e8','a8e4fc',n),e>.90,rgb('8c9cb4')))(np.maximum(np.abs(A-.5),np.abs(B-.5))*2,noise(P*3,3.1,5)),(56,40))
    m.surf(limb([(-1.20,1.50,-.56),(-1.20,1.95,-.56),(-1.20,2.10,-.40),(-1.20,2.06,-.18),(-1.20,1.94,-.12)],[.05,.045,.042,.042,.045],ref=(1,0,0)),10,16,plain('f4f8ff','8890a8'),(12,40),sym=False,fine=1)
    for s,c in((-1,'5898f0'),(1,'f05858')): m.surf(lathe([(.06,1.50),(.05,1.60),(.085,1.62),(.085,1.67),(.001,1.69)],c=(-1.20+s*.22,0,-.56)),12,4,plain('f4f8ff','8890a8'),(12,8),sym=False,fine=1); m.surf(ball((-1.20+s*.22,1.69,-.56),(.035,.02,.035)),8,4,plain(c,c),(4,4),sym=False,fine=1)
    m.shade=.9; return m
def stove(at):
    m=Model(at); W=enamel('fff8ec','ccb8a4'); I=plain('4c5068','20222e'); G=plain('f4f8ff','8890a8')
    m.surf(cush((0,.76,-.02),(1.72,1.40,1.42),14),28,7,W,(72,56),sym=False,fine=1); m.surf(cush((0,1.44,0),(1.75,.12,1.50),12),28,5,I,(64,40),sym=False,fine=1)
    m.surf(cush((0,.62,.70),(1.40,.86,.08),9),24,6,W,(40,24),sym=False,fine=1)
    m.face([(-.52,.32,.743),(.52,.32,.743),(.52,.82,.743),(-.52,.82,.743)],lambda P,N,A,B:(lambda x,y:over(over(np.broadcast_to(rgb('343848'),P.shape)*1.,np.maximum(np.abs(x)/.47,np.abs(y-.57)/.20)<1,np.clip(mix('ffb858','9c3818',np.hypot(x,(y-.44)*2)*1.7),0,1)),(np.abs(x)<.47)&((np.abs(y-.50)<.010)|(np.abs(y-.64)<.010)),rgb('5c3020')))(P[...,0],P[...,1]),(64,32)); handle(m,(-.50,.98,.735),(.50,.98,.735),(0,0,.08))
    k=None
    for i in range(5): k=m.surf(moved(lathe([(.075,0),(.07,.05),(.05,.07),(.001,.07)]),rot(90),(-.56+i*.28,1.20,.69)),12,4,lambda P,N,A,B:mix('f05c50','a83030',.5-.5*N[...,1]),(12,8),sym=False,share=k,fine=1)
    for x in(-.42,.42):
        for z in(-.34,.34): m.surf(lathe([(.27,1.500),(.27,1.522),(.22,1.522),(.22,1.504),(.001,1.504)],c=(x,0,z)),20,4,lambda P,N,A,B,x=x,z=z:over(np.clip(mix('70748c','2c2e3c',.5-.5*N[...,1]),0,1),np.hypot(P[...,0]-x,P[...,2]-z)<.20,rgb('242632')),(24,12),sym=False,fine=1)
    P_=lambda P,N,A,B:over(np.clip(mix('ff7464','a82c30',.5-.5*smooth(-.6,.9,N[...,1]+N[...,0]*.4)),0,1),np.abs(P[...,1]-1.92)<.02,rgb('fff0e0')); c=(.36,0,.0)
    m.surf(lathe([(.30,1.525),(.38,1.55),(.40,1.65),(.40,2.05),(.42,2.07),(.42,2.10)],c=c),22,5,P_,(56,28),sym=False,fine=1); m.surf(lathe([(.42,2.10),(.36,2.145),(.15,2.150),(.001,2.150)],c=c),22,3,lambda P,N,A,B:np.clip(mix('ff8c7c','c03c3c',np.hypot(P[...,0]-.36,P[...,2])*1.6),0,1),(24,16),sym=False,fine=1); m.surf(ball((.36,2.19,0),(.07,.045,.07)),10,6,plain('ffd880','a87830'),(8,8),sym=False,fine=1)
    for s in(-1,1): m.surf(limb([(.36+s*.39,1.96,-.09),(.36+s*.51,1.98,-.07),(.36+s*.51,1.98,.07),(.36+s*.39,1.96,.09)],[.025]*4,ref=(0,1,0)),6,7,G,(6,12),sym=False,fine=1)
    m.shade=.9; return m
def stool(at):
    m=Model(at); W=grain(*OAK,ax=1); t=None
    for i in range(4): a=pi/4+i*pi/2; x,z=np.sin(a),np.cos(a); m.surf(limb([(x*.36,0,z*.36),(x*.31,.45,z*.31),(x*.25,.88,z*.25)],[.036,.048,.040],ref=(0,0,1)),9,4,W,(12,40),sym=False,fine=1); b=a+pi/2; m.surf(limb([(x*.32,.32,z*.32),(np.sin(b)*.32,.32,np.cos(b)*.32)],[.022,.022]),7,1,grain(*OAK,ax=0),(8,16),sym=False,fine=1)
    m.surf(lathe([(.001,.85),(.36,.86),(.42,.90),(.41,.93),(.37,.94)]),24,4,grain(*OAK,ax=0),(48,12),sym=False,fine=1); m.surf(lathe([(.385,.935),(.40,.965),(.35,.995),(.20,1.0),(.001,1.0)]),24,4,lambda P,N,A,B:np.clip(over(cloth3('f0b83c')(P,N,A,B),np.abs(np.hypot(P[...,0],P[...,2])-.27)<.016,rgb('fff4d0')),0,1),(40,24),sym=False,fine=1); m.shade=.9; return m
def foodbag(at):
    m=Model(at); c='f08c3c'
    def lab(P,N,A,B):
        x,y=P[...,0],P[...,1]; o=np.clip(mix('ffa858','c8602c',.5-.5*smooth(-.6,.9,N[...,1]+N[...,2]*.3)),0,1); return over(o,(np.abs(y-.17)<.02)|(np.abs(y-.93)<.015),rgb('ffe4a0'))
    def bag(u,v):
        g=cush((0,.52,0),(.72,1.04,.44),7)(u,v); q=np.clip((g[...,1]-.72)/.30,0,1); g=g.copy(); g[...,2]*=1-.72*q; g[...,0]*=1+.03*np.sin(g[...,1]*14); return g
    m.surf(bag,28,14,lab,(64,64),sym=False,fine=1)
    def tag(P,N,A,B): x,y=P[...,0],P[...,1]; rr=np.hypot(x/.25,(y-.53)/.21); o=np.concatenate([over(np.broadcast_to(rgb('fff6e4'),P.shape)*1.,rr>.88,rgb('c84838')),(rr<1)[...,None]*1.],-1); b=((x+.03)/.13)**2+((y-.53)/.070)**2; t=(x>.07)&(x<.17)&(np.abs(y-.53)<(x-.04)*.62); o[(b<1)|t]=[*rgb('3c84dc'),1]; o[np.hypot(x+.09,y-.545)<.016]=[1,1,1,1]; o[np.hypot(x+.09,y-.545)<.008]=[.1,.1,.2,1]; return o
    m.face([(-.25,.32,.226),(.25,.32,.226),(.25,.74,.226),(-.25,.74,.226)],tag,(64,56)); m.shade=.9; return m
def bowl(at):
    m=Model(at); R=lambda P,N,A,B:over(np.clip(mix('5cb0f8','2860b4',.5-.5*smooth(-.7,.8,N[...,1]+N[...,0]*.3)),0,1),(np.abs(P[...,1]-.15)<.055)&(np.abs(((A*8)%1)-.5)<.30),rgb('fff6e4')); m.surf(lathe([(.50,0),(.48,.04),(.40,.26),(.415,.30),(.385,.30),(.36,.24)]),24,5,R,(64,28),sym=False,fine=1); m.surf(lathe([(.372,.255),(.20,.285),(.001,.295)]),24,3,lambda P,N,A,B:mix('8c5430','c88850',noise(P*14,3,3)),(32,24),sym=False,fine=1); s=None; r=np.random.RandomState(4)
    for i in range(16): a=i*2.4; d=.32*np.sqrt((i+.5)/16); s=m.surf(ball((np.sin(a)*d,.295-.05*d,np.cos(a)*d),(.052,.03,.045)),7,4,plain('d89858','8c5028'),(8,6),share=s,fine=1)
    m.shade=.9; return m
def bigclock(at):
    m=Model(at)
    def face(P,N,A,B):
        x,y=P[...,0],P[...,1]; r=np.hypot(x,y); a=np.arctan2(x,y); o=np.clip(mix('fffaea','f0dcb4',r*r),0,1); h=np.abs(((a/(2*pi)*12+.5)%1)-.5)/12*2*pi*r; o=over(o,(r>.72)&(r<.88)&(h<.030),rgb('4c3850')); q=np.abs(((a/(2*pi)*4+.5)%1)-.5)/4*2*pi*r; o=over(o,(r>.66)&(r<.88)&(q<.052),rgb('c84838')); o=over(o,(np.abs(r-.93)<.012),rgb('4c3850'))
        for t,l,w in((np.radians(305),.48,.050),(np.radians(48),.70,.034)): u=x*np.sin(t)+y*np.cos(t); v=np.abs(x*np.cos(t)-y*np.sin(t)); o=over(o,(u>-.10)&(u<l)&(v<w*(1-.55*np.clip(u/l,0,1))),rgb('343048'))
        return over(o,r<.075,rgb('e8b040'))
    m.surf(moved(lathe([(.93,.02),(.5,.03),(.001,.03)]),rot(90)),32,2,face,(112,112),sym=False,fine=1); m.surf(moved(lathe([(1.02,-.03),(1.05,.05),(1.0,.10),(.94,.07),(.92,.02)]),rot(90)),32,4,plain('ffd880','a87430'),(64,12),sym=False,fine=1); m.shade=.95; return m
def cask(at):
    """a big wine barrel on its side, its front towards +z"""
    m=Model(at); C=(0,1.22,0); st=lambda P,N,A,B:(lambda k,q:np.clip(mix('a8683c','d8985c',hash2(k,k*0,5))*(1-.45*(np.abs(q-.5)>.45))[...,None]*(.72+.34*smooth(-.8,.9,N[...,1]))[...,None],0,1))(np.floor(A*22).astype(int),(A*22)%1)
    m.surf(moved(lathe([(.86,-1.2),(.96,-.6),(1.0,0),(.96,.6),(.86,1.2)]),rot(90),C),26,8,st,(112,56),sym=False,fine=1); ir=plain('7c8098','34364a'); h=None
    for y,r in((-1.06,.885),(-.5,.975),(.5,.975),(1.06,.885)): m.surf(moved(lathe([(r-.01,y-.07),(r+.03,y-.06),(r+.03,y+.06),(r-.01,y+.07)]),rot(90),C),26,3,ir,(40,6),sym=False,fine=1)
    hd_=lambda P,N,A,B:np.clip(mix('b87848','e4a868',hash2(np.floor(P[...,0]*4.4+9),0*P[...,0].astype(int),3))*(1-.4*(((P[...,0]*4.4)%1)<.07))[...,None],0,1)
    for s in(1,-1): m.surf(moved(lathe([(.862,1.2),(.80,1.2),(.78,1.13),(.30,1.13),(.001,1.13)]),rot(90) if s>0 else rot(90)@rot(180),C),26,4,hd_,(80,56),sym=False,fine=1)
    m.surf(limb([(0,.78,1.12),(0,.78,1.40)],[.06,.05]),9,2,plain('ffd880','a87430'),(8,8),sym=False,fine=1); m.surf(limb([(0,.80,1.36),(0,.66,1.38)],[.045,.04],ref=(1,0,0)),8,2,plain('ffd880','a87430'),(8,8),sym=False,fine=1); m.surf(limb([(-.10,.90,1.30),(.10,.90,1.30)],[.028,.028]),7,1,plain('ffd880','a87430'),(6,6),sym=False,fine=1); m.surf(limb([(0,.80,1.30),(0,.90,1.30)],[.025,.025],ref=(1,0,0)),6,1,plain('ffd880','a87430'),(6,6),sym=False,fine=1)
    for z in(-.75,.75): m.box((0,.13,z),(1.9,.26,.26),grain('94603c','5c341c',ax=0),(40,8),skip='d'); [m.box((s*.74,.40,z),(.36,.34,.22),grain('94603c','5c341c',ax=0),(12,10),skip='d') for s in(-1,1)]
    m.shade=.9; return m
