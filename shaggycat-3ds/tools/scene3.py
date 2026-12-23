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
    m=Model(at); b=tiled('bark',2,2); m.surf(lathe([(.62,0),(.44,.10),(.32,.42),(.265,1.1),(.25,1.9),(.30,2.6),(.2,3.0)]),9,8,b,(32,48),sym=False)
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
    q=m.surf(boulder(3),16,11,g,(64,48),sym=False,fine=1); m.surf(moved(boulder(5,.42,.34,.40),t=(.92,0,.26)),11,7,g,(32,24),sym=False,fine=1); m.surf(moved(boulder(8,.30,.24,.28),t=(-.86,0,.42)),10,6,g,(24,16),sym=False,fine=1); return m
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
