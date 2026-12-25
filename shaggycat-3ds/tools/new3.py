"""Models that only New Shaggy Cat for the 3DS needs: the last props of its worlds, its blocks, and everything that stands on the world map. Made like scene3.py; one block is 1."""
import scene3
from scene3 import *
I_=np.eye(3)
def line(P,r):
    """a line whose ends are closed"""
    P=[V(*p) for p in P]; r=[r]*len(P) if np.isscalar(r) else list(r); return dict(P=[P[0]-norm(P[1]-P[0])*.003]+P+[P[-1]+norm(P[-1]-P[-2])*.003],R=[.002]+r+[.002])
def ropep(c='ecc890',d='a87c40',k=10.): return lambda P,N,A,B:mix(d,c,smooth(.05,.6,np.abs(((B*k+A)%1)-.5)*2))*(.86+.16*smooth(-.6,.8,N[...,1]))[...,None]
def painted(c,d,e=.9): return lambda P,N,A,B:mix(d,c,smooth(-.75,e,N[...,1]*.75+N[...,2]*.45-N[...,0]*.15))
def shiny_(c,d,h='ffffff',k=.93): return lambda P,N,A,B:over(mix(d,c,smooth(-.7,.8,N[...,1]*.8+N[...,2]*.4)),(N[...,0]*-.45+N[...,1]*.62+N[...,2]*.62)>k,rgb(h))
# ------------------------------------------------------------------ blocks and things of the stages
def coil(at):
    """a jump pad on a steel spring; the wire stretches between its two ends"""
    m=Model(at,dict(low=(None,(0,0,0)),top=('low',(0,.62,0)))); r=shiny_('f8485c','a01838','ffc8d0',.95); b=shiny_('5c74b8','2c3868','b8c8f8',.95)
    m.surf(cush((0,.085,0),(.94,.17,.84),7),18,5,b,(48,14),bones='low',sym=False,fine=1)
    n=50; T=np.linspace(0,1,n); P=[((.27-.05*np.exp(-((t-.5)/.5)**2)*0)*np.sin(t*2*pi*4),.245+.335*t,.27*np.cos(t*2*pi*4)) for t in T]; m.surf(lathe([(.37,.150),(.37,.215),(.34,.232),(.31,.215),(.30,.190),(.001,.190)]),20,5,b,(48,12),bones='low',sym=False,fine=1); m.surf(lathe([(.001,.600),(.35,.600),(.37,.612),(.37,.660)]),20,3,r,(48,10),bones='top',sym=False,fine=1)
    m.surf(limb(P,[.002]+[.043]*(n-2)+[.002],ref=(0,1,0)),8,n-1,shiny_('eef2ff','6c78a4','ffffff',.90),(16,96),bones=[('low','top',float(t)) for t in T],sym=False,fine=1)
    m.surf(cush((0,.715,0),(1.0,.19,.90),7),20,6,r,(56,16),bones='top',sym=False,fine=1); m.surf(lathe([(.36,.800),(.33,.822),(.001,.824)]),18,2,lambda P,N,A,B:over(np.broadcast_to(rgb('ffe0a0'),P.shape)*1.,(np.hypot(P[...,0],P[...,2]+.0)<.30)&(np.hypot(P[...,0],P[...,2])>.24),rgb('f8a830')),(32,8),bones='top',sym=False,fine=1)
    m.anim('still',1,lambda t:{}); m.anim('boing',22,lambda t:{'top':((0,0,0),(0,(-.34*smooth(0,.16,t)*(t<.2)+(t>=.2)*(-.34+.74*smooth(.2,.36,t)) if t<.36 else .40*np.cos((t-.36)*26)*np.exp(-(t-.36)*5.5)),0))},False); return m
def threads(m,c,r,p,key='yarn',bones=None,share=None):
    q=np.random.RandomState(2); sh=share
    for i in range(14):
        R=rot(q.uniform(0,360),q.uniform(0,360),q.uniform(0,360)); o=q.uniform(-.55,.55)*r; k=np.sqrt(r*r-o*o); L=[V(*c)+R@V(k*np.sin(a),o,k*np.cos(a)) for a in np.linspace(0,2*pi,17)]; sh=m.surf(limb(L,[r*.105]*17,ref=(.3,.9,.2)),5,16,p,(8,48),bones=bones,sym=False,share=sh,fine=1)
    return sh
def yarn(at):
    m=Model(at); d=lambda P,N,A,B:mix('b01c50','f85c90',smooth(-.7,.8,N[...,1]))*(.88+.12*np.sin(A*2*pi*22+B*30))[...,None]; m.surf(ball((0,.46,0),(.42,.42,.42)),14,9,d,(48,32),sym=False,fine=1); threads(m,(0,.46,0),.43,lambda P,N,A,B:mix('c02860','ff88b0',smooth(-.7,.8,N[...,1]))*(.86+.16*np.sin(B*2*pi*20+A*6))[...,None]); return m
def post(at):
    """the end of a stage: a scratching post seven blocks high with a ball of yarn on it"""
    m=Model(at); h=7.; bl=cloth3('4c88e8',.9); ye=cloth3('ffd060',.9); m.surf(cush((0,.12,0),(2.0,.24,1.5),9),22,5,bl,(64,20),sym=False,fine=1); m.surf(cush((0,.32,0),(1.30,.20,1.0),9),20,5,ye,(48,14),sym=False,fine=1); s=None
    for i in range(7): y0,y1=.38+i*(h-.38)/7,.38+(i+1)*(h-.38)/7; s=m.surf(lathe([(.215,y0),(.215,y1)]),14,1,lambda P,N,A,B:mix('a87038','f0cc90',np.abs(((B*9+A)%1)-.5)*2)*(.84+.16*np.sin(A*2*pi*9))[...,None],(24,48),sym=False,share=s,fine=1)
    m.surf(cush((0,h+.10,0),(1.36,.26,1.36),7),22,5,bl,(48,18),sym=False,fine=1); m.surf(lathe([(.10,h+.2),(.08,h+.5)]),8,1,plain('fff4e4','a89888'),(6,8),fine=1); c=(0,h+.80,0); m.surf(ball(c,(.36,.36,.36)),14,9,lambda P,N,A,B:mix('b01c50','f85c90',smooth(-.7,.8,N[...,1])),(32,24),sym=False,fine=1); threads(m,c,.37,lambda P,N,A,B:mix('c02860','ff88b0',smooth(-.7,.8,N[...,1]))*(.86+.16*np.sin(B*2*pi*20+A*6))[...,None])
    m.surf(limb([(.30,h+.62,.1),(.62,h+.20,.45),(.66,h-.2,.58),(.60,h-.8,.55),(.68,h-1.3,.52)],[.035]*5,ref=(0,0,1)),6,10,plain('ff78a4','a82858'),(6,32),fine=1); m.shade=.9; return m
def crumb3(at):
    """a board with cracks, one block wide; its top at .5"""
    m=Model(at); W=grain('c89468','8c5c38',k=8,ax=0); bk=None
    def t(P,N,A,B): c=W(P,N,A,B); x,z=P[...,0],P[...,2]; q=np.abs(x+.18-.10*np.sin(z*9)-.05*np.sin(z*23)); r=np.abs(x-.22-.09*np.sin(z*8+2)-.04*np.sin(z*27)); return over(over(c,q<.030,rgb('4c2c18')),r<.026,rgb('4c2c18'))
    def f(P,N,A,B): c=W(P,N,A,B); x,y=P[...,0],P[...,1]; q=np.abs(x+.18-.7*(y-.27)*np.sign(np.sin(y*40))*.3); r=np.abs(x-.22+.5*(y-.27)*np.sign(np.cos(y*36))*.3); return over(over(c,q<.026,rgb('4c2c18')),r<.024,rgb('4c2c18'))
    m.box((0,.40,0),(.98,.20,1.0),f,(40,10),paints={'t':t,'d':t}); m.box((0,.26,.34),(.96,.09,.10),grain('8c5c38','54341c',ax=0),(24,4)); m.box((0,.26,-.34),(.96,.09,.10),grain('8c5c38','54341c',ax=0),(24,4)); return m
def lift3(at):
    """the board that travels: two blocks wide, its top at 0"""
    m=Model(at); W=grain('d49c5c','94602c',k=6,ax=0); m.box((0,-.13,0),(1.98,.24,1.10),W,(64,10),paints={'t':lambda P,N,A,B:over(W(P,N,A,B),((B*3)%1)<.045,rgb('6c4420'))}); e=trim('ffd048'); s=None; b=None
    for x in(-.93,.93): s=m.box((x,-.13,0),(.16,.30,1.16),lambda P,N,A,B:mix('a86c14','ffd860',smooth(-.7,.8,N[...,1])),(6,24),share=s)
    for x in(-.93,.93):
        for z in(-.40,.40): b=m.surf(ball((x,.02,z),(.05,.03,.05)),7,4,plain('fff4c8','a87820'),(6,6),share=b,fine=1)
    m.box((0,-.36,0),(.62,.24,.62),plain('6474a8','343c64'),(16,8)); m.surf(lathe([(.10,-.52),(.24,-.50),(.26,-.46),(.20,-.44)]),12,3,shiny_('80e0ff','2878c0'),(16,8),fine=1); m.shade=.9; return m
# ------------------------------------------------------------------ on the roofs
def washing(at):
    """a line with washing between two poles"""
    m=Model(at); ir=plain('a8b0c8','5c6484'); p=None; c=None
    for x in(-2.,2.): p=turned(m,x,0,[(.20,0),(.18,.06),(.055,.10),(.045,2.62),(.075,2.66),(.001,2.72)],ir,9,(8,40),p); c=m.surf(limb([(x,2.52,-.302),(x,2.52,-.30),(x,2.52,.30),(x,2.52,.302)],[.002,.035,.035,.002],ref=(0,1,0)),6,3,ir,(6,10),share=c,fine=1)
    y=lambda x:2.50-.14*(1-(x/2)**2); m.surf(limb([(x,y(x),0) for x in np.linspace(-2,2,9)],[.016]*9,ref=(0,1,0)),4,8,plain('fff8e8','a8a090'),(4,48),fine=1); s=None
    for x,w,h,c1,c2,k in((-1.25,.88,1.0,'ff7088','fff4f0',0),(-.10,.74,.72,'58a4f0','f4f8ff',1),(1.12,.98,1.20,'ffd058','fff8e0',2)):
        def f(u,v,x=x,w=w,h=h,k=k): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); X=x+(u-.5)*w; b=(1-v); return np.stack([X,y(X)-b*h-.02*np.sin(u*pi)*b,.05+.10*b*np.sin(u*8+k*2)+.05*b*np.sin(v*5+k)],-1)
        pt=lambda P,N,A,B,c1=c1,c2=c2:np.where((((B*5)%1)<.5)[...,None],rgb(c1),rgb(c2))*(.88+.14*N[...,2])[...,None]*(1-.10*((B<.03)|(B>.97)))[...,None]; m.surf(f,10,5,pt,(32,40),sym=False,fine=1,wrap=False); m.surf(lambda u,v,f=f:f(1-np.asarray(u,float),v)-V(0,0,.012),10,5,lambda P,N,A,B,pt=pt:pt(P,N,A,B)*.86,(32,40),sym=False,fine=1,wrap=False)
        for e in(-.40,.40): s=m.box((x+e*w,y(x+e*w)+.02,.02),(.05,.16,.07),plain('e8a858','9c6428'),(4,8),share=s)
    m.shade=.9; return m
def dish(at):
    """a large dish for television"""
    m=Model(at); ir=plain('a8b0c8','545c80'); m.surf(cush((0,.09,0),(1.0,.18,.86),8),16,4,trim('98a4c0'),(32,8),sym=False,fine=1); turned(m,0,0,[(.15,.12),(.12,.30),(.10,1.25),(.16,1.30),(.14,1.45),(.001,1.50)],ir,10,(16,30)); M=rot(66,14); c=V(0,1.98,.06)
    pr=[(.001,0),(.36,.05),(.72,.18),(1.02,.40),(1.20,.60)]; m.surf(moved(lathe(pr),M,c),24,4,lambda P,N,A,B:mix('c0ccdc','ffffff',smooth(-.3,.9,N[...,1]))*(1-.09*(np.abs(((B*3)%1)-.5)>.47))[...,None],(64,32),sym=False,fine=1,flip=True); m.surf(moved(lathe([(.001,-.03),(.36,.02),(.72,.15),(1.02,.37),(1.20,.60)]),M,c),24,4,plain('d8e0ec','8490b0'),(48,24),sym=False,fine=1); m.surf(moved(lathe([(1.19,.575),(1.235,.59),(1.235,.62),(1.19,.625)]),M,c),24,3,plain('f05c60','982c38'),(48,6),sym=False,fine=1,flip=True); m.surf(moved(lathe([(1.19,.575),(1.235,.59),(1.235,.62),(1.19,.625)]),M,c),24,3,plain('f05c60','982c38'),(48,6),sym=False,fine=1); f=c+M@V(0,.98,0)
    for a in(90,210,330): m.surf(limb([c+M@V(np.cos(np.radians(a))*1.0,.42,np.sin(np.radians(a))*1.0),f],[.022,.022],ref=(.2,.9,.3)),5,1,ir,(4,16),fine=1)
    m.surf(moved(lathe([(.001,-.13),(.10,-.11),(.13,.02),(.08,.12),(.001,.14)]),M,f),10,4,shiny_('f8505c','a01c30'),(16,12),fine=1); m.shade=.9; return m
def skylight(at,lit=True):
    m=Model(at); st=world('stone',.5); m.box((0,.34,0),(3.0,.68,1.5),lambda P,N,A,B:mix('6c5c94','a898d0',B)*(1-.08*(((B*4)%1)<.08))[...,None],(56,14),skip='d'); fr=trim('fff8ee')
    G=lambda P,N,A,B:mix('ffc858','fff6c0',smooth(0,.9,B)*(.7+.3*np.sin(A*pi)))*(1-.0*A)[...,None]
    for s in(1,-1): q=[(-1.36*s,.70,.62*s),(1.36*s,.70,.62*s),(1.36*s,1.42,.06*s),(-1.36*s,1.42,.06*s)]; m.face(q,G,(56,32))
    for s in(1,-1): m.face([(s*1.36,.70,s*.62),(s*1.36,.70,-s*.62),(s*1.36,1.42,-s*.06),(s*1.36,1.42,s*.06)],G,(24,32))
    b=None; e=None
    for x in(-1.36,-.45,.45,1.36):
        for s in(1,-1): b=m.surf(limb([(x,.68,s*.65),(x,1.45,s*.05)],[.045,.045],ref=(1,0,0),pw=5.),8,1,fr,(8,20),share=b,fine=1)
    for s in(1,-1): e=m.box((0,.72,s*.64),(2.84,.10,.10),fr,(48,4),share=e); m.surf(limb([(-1.36,1.08,s*.352),(1.36,1.08,s*.352)],[.032,.032],ref=(0,1,0)),6,1,fr,(6,32),fine=1)
    for s in(1,-1): m.box((s*1.36,.72,0),(.10,.10,1.36),fr,(4,24))
    m.box((0,1.46,0),(2.90,.10,.18),fr,(48,6)); m.shade=.85; return m
# ------------------------------------------------------------------ at the harbour
def anchor(at):
    m=Model(at); ir=shiny_('6c7cb4','2c3458','c0d0ff',.95); m.surf(limb([(0,.10,0),(0,.4,0),(0,1.2,0),(0,2.2,0)],[.13,.12,.10,.09],ref=(0,0,1),pw=3.),9,5,ir,(20,40),sym=False,fine=1); A=np.linspace(-1.15,1.15,13); m.surf(limb([(np.sin(a)*1.08,1.16-np.cos(a)*1.08,0) for a in A],[.05,.085,.11,.13,.14,.15,.15,.15,.14,.13,.11,.085,.05],ref=(0,0,1),pw=3.),9,12,ir,(24,64),sym=False,fine=1); f=None
    for s in(-1,1): a=1.12; p=V(s*np.sin(a)*1.08,1.16-np.cos(a)*1.08,0); d=V(s*np.cos(a),np.sin(a),0); n=V(-s*np.sin(a),np.cos(a),0)*-1; w=.27; m.surf(cush(p+d*.06,(.52,.52,.12),4.,rot(0,0,s*38+45)),12,6,ir,(20,16),sym=False,share=f,fine=1) if 0 else m.face_block([p+d*.42,p-n*w*0+V(-s*.30,.02,0),p-d*.10,p+V(s*.16,-.10,0)],.13,ir) if hasattr(m,'face_block') else wedge(m,[p+d*.40,p+V(-s*.30,.06,0),p-d*.12,p+V(s*.20,-.06,0)] if s<0 else [p+d*.40,p+V(s*.20,-.06,0),p-d*.12,p+V(-s*.30,.06,0)][::1],.13,ir,s)
    m.surf(limb([(-.62,1.92,0),(0,1.92,0),(.62,1.92,0)],[.075,.095,.075],ref=(0,1,0)),9,4,ir,(20,24),fine=1); b=None
    for s in(-1,1): b=m.surf(ball((s*.68,1.92,0),(.115,.115,.115)),9,6,ir,(12,10),share=b,fine=1)
    m.surf(limb(loop((0,2.44,0),.22,0.,2.,18) if 0 else [(np.sin(a)*.22,2.42+np.cos(a)*.22,0) for a in np.linspace(0,2*pi,17)],[.062]*17,ref=(0,0,1)),8,16,ir,(12,32),sym=False,fine=1)
    P=[(.10,2.62,.10),(.34,2.42,.20),(.38,2.0,.22),(.16,1.6,.20),(-.10,1.2,.21),(.02,.8,.24),(.34,.42,.28),(.74,.10,.34),(1.10,.055,.42),(1.42,.055,.36)]; m.surf(limb(**line(P,.055)),7,33,ropep(k=34),(12,96),fine=1); m.shade=.9; return m
def wedge(m,Q,d,p,s=1):
    """a flat shape with four corners, d thick"""
    Q=[V(*q) for q in Q]; n=np.cross(Q[1]-Q[0],Q[2]-Q[0]); Q=Q if n[2]>0 else Q[::-1]; o=V(0,0,d/2); m.face([q+o for q in Q],p,(20,20)); m.face([q-o for q in Q[::-1]],p,(20,20)); [m.face([Q[i]-o,Q[(i+1)%4]-o,Q[(i+1)%4]+o,Q[i]+o],p,(16,6)) for i in range(4)]
def slat(m,c,s,yaw,sh={}):
    """a wooden crate"""
    M=rot(0,yaw); w=grain('d8a058','8c5828',k=7,ax=0); F=lambda P,N,A,B:(lambda e,d:over(over(np.clip(rgb('b07c40')*(.80+.22*hash2(np.floor(B*5),0*B.astype(int),3))[...,None]*(1-.5*(((B*5)%1)<.07))[...,None],0,1),np.abs(A-B)<.09,rgb('d8a058')*(.92+.1*np.sin(A*30))[...,None]),e<.13,rgb('dca860')*(.9+.12*np.sin((A+B)*34))[...,None]))(np.minimum(np.minimum(A,1-A),np.minimum(B,1-B)),0); sh['k']=m.box(c,(s,s,s),F,(40,40),M=M,share=sh.get('k'))
def nets(at):
    """crates of fish, a coil of rope and a net with floats"""
    m=Model(at); sh={}; slat(m,(-.50,.46,-.12),.92,6,sh); slat(m,(.56,.42,-.05),.84,-9,sh); slat(m,(-.44,1.33,-.12),.80,-11,sh); f=None
    for x,z,y in((.36,.0,-8),(.60,-.14,20),(.80,.06,4)): f=m.surf(moved(ball((0,0,0),(.24,.10,.11)),rot(0,y,12),(x,.90,z)),10,6,lambda P,N,A,B:over(mix('2c6cb8','a8e0ff',smooth(-.4,.8,N[...,1]*-1)),np.abs(B-.9)<.03,rgb('102040')),(20,12),share=f,fine=1)
    b=None
    for i,(x,z,c) in enumerate(((-.92,.62,'f05868'),(-.55,.78,'fff4e4'),(-.15,.72,'f05868'),(.25,.80,'fff4e4'),(.62,.70,'f05868'))): m.surf(ball((x,.12,z),(.12,.12,.12)),9,6,shiny_(c,'903040' if c[0:2]=='f0' else 'a89888'),(12,10),fine=1)
    m.surf(limb(**line([(-1.1,.045,.60),(-.75,.05,.80),(-.35,.05,.70),(.05,.05,.86),(.45,.05,.70),(.85,.045,.78)],.03)),5,14,ropep(k=26),(6,48),fine=1); m.shade=.9; return m
# ------------------------------------------------------------------ in the cellar
def chest(at):
    m=Model(at); W=lambda P,N,A,B:np.clip(mix('8c5428','c88848',hash2(np.floor(P[...,1]*6.5),0*P[...,1].astype(int),6)*.7+.2)*(1-.40*(((P[...,1]*6.5)%1)<.09))[...,None]*(.94+.07*np.sin(P[...,0]*9+np.sin(P[...,1]*30)))[...,None],0,1); g=shiny_('ffd048','a06c10','fff8d0',.92); m.box((0,.46,0),(1.90,.86,1.10),W,(64,28),skip='t')
    def lid(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=(v)*pi; return np.stack([(u-.5)*1.94,.90+np.sin(a)*.44,np.cos(a)*.57],-1)
    m.surf(lid,1,9,lambda P,N,A,B:np.clip(mix('94582c','d09450',hash2(np.floor(B*8),0*B.astype(int),6)*.7+.2)*(1-.40*(((B*8)%1)<.09))[...,None],0,1),(56,48),sym=False,fine=1,wrap=False)
    for s in(1,-1):
        def cap(u,v,s=s): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=u*pi; return np.stack([s*.97+0*a,.90+np.sin(a)*.44*v,s*-np.cos(a)*.57*v*1.],-1)
        m.surf(cap,9,1,lambda P,N,A,B:rgb('b07c40')*(.9+.12*np.sin(P[...,1]*24))[...,None],(28,12),sym=False,fine=1,wrap=False,flip=True)
    b=None; q=None
    for x in(-.86,0,.86):
        def band(u,v,x=x): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=v*pi; e=np.abs(u-.5)*2; k=np.where(e>.99,.90,1.); return np.stack([x+np.clip((u-.5)*1.4,-.5,.5)*.17,.90+np.sin(a)*.475*k,np.cos(a)*.605*k],-1)
        q=m.surf(band,4,9,g,(12,40),sym=False,share=q,fine=1,wrap=False,cols=(0,.14,.5,.86,1))
        for s in(1,-1): b=m.box((x,.45,s*.56),(.17,.90,.07),g,(6,28),share=b)
    e=None
    for y in(.06,.88): e=m.box((0,y,0),(1.98,.10,1.18),g,(56,5),share=e,skip='')
    m.box((0,.86,.62),(.34,.40,.09),g,(16,18)); m.box((0,.82,.67),(.09,.16,.03),plain('402810'),(6,8)); s=None
    for x in(-.62,-.30,.30,.62): s=m.surf(ball((x,.88,.61),(.035,.035,.02)),6,4,plain('fff8d8','a87820'),(4,4),share=s,fine=1)
    m.shade=.9; return m
def jar(at):
    m=Model(at)
    def clay(a,b,c): return lambda P,N,A,B:over(over(over(mix(b,a,smooth(-.7,.8,N[...,0]*-.4+N[...,1]*.6+N[...,2]*.5))*(1-.05*np.sin(B*90))[...,None],np.abs(B-.56)<.055,rgb(c)),np.abs(B-.56)>.075,mix(b,a,smooth(-.7,.8,N[...,0]*-.4+N[...,1]*.6+N[...,2]*.5))*(1-.05*np.sin(B*90))[...,None]),(np.abs(B-.56)<.04)&((((A*12)%1)-.5)**2+((B-.56)*16)**2<.09),rgb('fff0c8'))
    m.surf(lathe([(.30,0),(.34,.03),(.52,.34),(.62,.74),(.60,1.06),(.44,1.36),(.30,1.50),(.28,1.62),(.38,1.70),(.38,1.76),(.30,1.76),(.22,1.60),(.001,1.40)],c=(-.34,0,-.05)),20,13,clay('e88858','a04828','3cb0a0'),(72,64),sym=False,fine=1); m.surf(lathe([(.20,0),(.23,.02),(.35,.24),(.40,.50),(.36,.74),(.24,.90),(.20,.98),(.27,1.03),(.27,1.07),(.20,1.07),(.14,.98),(.001,.84)],c=(.62,0,.16)),18,12,clay('f0b068','b06430','e05068'),(56,48),sym=False,fine=1); h=None
    for s in(-1,1): h=m.surf(limb([(-.34+s*.42,1.38,-.05),(-.34+s*.66,1.42,-.05),(-.34+s*.74,1.20,-.05),(-.34+s*.58,1.02,-.05)],[.05,.055,.055,.045],ref=(0,0,1)),7,8,plain('e08050','94442c'),(8,20),share=h,fine=1)
    m.shade=.9; return m
def wheel(m,c,r,h,col,d,cut=False,sh=None):
    f=lathe([(.001,c[1]),(r*.94,c[1]),(r,c[1]+.03),(r,c[1]+h-.03),(r*.94,c[1]+h),(.001,c[1]+h)],c=(c[0],0,c[2])); return m.surf(f,18,5,lambda P,N,A,B:over(mix(d,col,smooth(-.6,.8,N[...,1]*.7+N[...,2]*.5)),(B>.72)&(noise(P,9,3)>.66),rgb(d)),(40,16),sym=False,share=sh,fine=1)
def cheeses(at):
    """a high rack with cheeses"""
    m=Model(at); W=grain('8c5c38','54341c',ax=1); H=grain('a06c40','68401f',ax=0); p=None; b=None
    for x in(-1.28,1.28):
        for z in(-.36,.36): p=m.box((x,1.72,z),(.15,3.44,.15),W,(8,72),skip='d',share=p)
    for y in(.52,1.62,2.72): b=m.box((0,y,0),(2.66,.12,.86),H,(56,6),share=b)
    a=k=None
    for x,y,r,h,c,d in((-.62,.58,.46,.36,'f0505c','982030'),(.50,.58,.50,.40,'ffc83c','b87814'),(-.30,1.68,.54,.40,'ffd048','b87c18'),(.78,1.68,.34,.30,'ffe080','c89030'),(-.66,2.78,.44,.36,'ffc83c','b87814'),(.52,2.78,.50,.38,'f0505c','982030')): wheel(m,(x,y,0),r,h,c,d)
    m.shade=.9; return m
# ------------------------------------------------------------------ in the snow
def present(m,c,s,col,rib,yaw=0,bow=1):
    sh={}
    M=rot(0,yaw); k=col; f=lambda P,N,A,B:over(np.broadcast_to(rgb(col),P.shape)*(.84+.18*B)[...,None],np.abs(A-.5)<.085,rgb(rib)); t=lambda P,N,A,B:over(np.broadcast_to(rgb(col),P.shape)*1.06,(np.abs(A-.5)<.085)|(np.abs(B-.5)<.085),rgb(rib)); c=V(*c); m.box(c+V(0,s[1]*.44,0),(s[0],s[1]*.88,s[2]),f,(28,24),M=M,skip='td'); m.box(c+V(0,s[1]*.92,0),(s[0]*1.07,s[1]*.20,s[2]*1.07),f,(28,8),M=M,skip='',paints={'t':t}); y=c[1]+s[1]*1.02; q=min(s)*.26
    if not bow: return
    for e in(-1,1): P=[V(0,y,0),V(e*q*.7,y+q*.95,0),V(e*q*1.5,y+q*.75,0),V(e*q*1.3,y+q*.1,0),V(0,y,0)]; sh[rib]=m.surf(limb([V(c[0],0,c[2])+M@p for p in P],[(q*.12,q*.30),(q*.10,q*.38),(q*.12,q*.42),(q*.10,q*.34),(q*.08,q*.22)],ref=(0,0,1)),6,10,shiny_(rib,'808080' if rib=='fff4e4' else 'a01c30'),(8,24),share=sh.get(rib),fine=1)
    m.surf(ball((c[0],y+q*.12,c[2]),(q*.26,q*.22,q*.26)),7,5,plain(rib),(6,6),fine=1)
def gifts(at):
    m=Model(at); present(m,(-.46,0,-.10),(1.06,.98,.98),'4890f0','fff4e4',4,bow=0); present(m,(.70,0,.12),(.86,.76,.82),'f05058','ffd048',-10); present(m,(-.42,1.004,-.10),(.72,.62,.70),'48b868','ff8890',16); m.shade=.9; return m
def sled(at):
    m=Model(at); r=shiny_('f04c5c','981c34','ffc0c8',.95); a=None; s=None; W=grain('d8a058','94602c',ax=0)
    for z in(-.42,.42): a=m.surf(limb(**line([(-1.45,.075,z),(-.6,.06,z),(.6,.06,z),(1.25,.08,z),(1.62,.32,z),(1.62,.68,z),(1.34,.80,z),(1.18,.62,z)],.06),ref=(0,0,1)),7,27,r,(8,72),share=a,fine=1)
    for x in(-.95,0,.85):
        for z in(-.42,.42): s=m.surf(limb([(x,.08,z),(x+.04,.40,z)],[.042,.042],ref=(0,0,1)),6,1,r,(6,10),share=s,fine=1)
    for z in(-.36,0,.36): m.box((-.05,.45,z),(2.5,.08,.30),W,(56,5))
    m.box((-.95,.39,0),(.12,.08,1.0),W,(5,24)); m.box((.85,.39,0),(.12,.08,1.0),W,(5,24)); present(m,(-.50,.492,0),(.86,.76,.78),'4890f0','fff4e4',3,bow=0); present(m,(.42,.49,.04),(.66,.60,.64),'f05058','ffd048',-12); present(m,(-.46,1.272,0),(.54,.48,.52),'48b868','ff8890',14); m.shade=.9; return m
def shard_(m,p,k,h,q,pitch,c,d,e,sh=None):
    """a six-sided crystal, leaning by q"""
    M=rot(pitch,0,q); f=moved(lathe([(.16*k,0),(.215*k,.58*k*h),(.0015,1.06*k*h)]),M,p); g=lambda P,N,A,B:(lambda j:np.clip(over(mix(d,mix(c,e,hash2(j,0*j,5)*.65+.15*B),smooth(-.05,.35,B)+.15),np.abs(((A*6)%1)-.5)>.455,mix(c,e,.8*np.ones(A.shape))),0,1))(np.floor(A*6).astype(int)); return m.surf(f,6,2,g,(48,32),sym=False,hard=True,share=sh)
def cluster(c,d,e,base=True):
    def f(at):
        m=Model(at); s=None
        for x,z,k,h,q,t in((0,-.05,1.95,1.,3,0),(-.42,.05,1.45,.95,18,4),(.46,.02,1.42,.95,-20,4),(-.86,.12,1.0,.95,34,8),(.90,.10,.95,.95,-36,8),(.12,.34,.92,.9,-6,16)): s=shard_(m,(x,.05+abs(q)*.0022-(0 if base else .16),z),k,h,q,t,c,d,e,s)
        if base: m.surf(cush((0,.05,.06),(2.4,.24,1.3),5),20,5,SNOWP,(48,12),sym=False,fine=1)
        m.shade=.45; return m
    return f
crystals=cluster('64e4fc','2c94d8','e8fdff')
def cottage2(at): return house3(at,'f8d8b8','f0904c','8c68c0','7048a0',seed=4)
def armlamp(at): return scene3.lamp(at)
PROPS=[[('sofa',.95),('shelf',.98),('lamp',1.05),('table',1.1),('tv',1.1),('plant',1.25),('cattree',1.),('clock',.95),('aquarium',1.15)],
 [('tree',.98),('bush',1.05),('sunflower',1.45),('fence',1.4),('cottage',.98),('shroom',1.5),('tulips',1.1),('birdhouse3',1.05),('log3',1.25)],
 [('chimney',1.25),('tank',.98),('antenna',1.3),('acunit',1.45),('ventpipe',1.25),('washing',1.),('flowerbox',1.3),('dish',1.1),('skylight',1.0)],
 [('light',.66),('boat',1.0),('barrel',1.55),('shack',.98),('umbrella',1.22),('bollard',1.55),('anchor',1.05),('nets',1.25),('palm',1.25)],
 [('rack',1.20),('pillar',1.),('torchpost',1.),('pipes',.80),('bottles',1.45),('barrel',1.6),('chest',1.3),('jar',1.15),('cheeses',.98)],
 [('pine',1.12),('snowman',1.0),('cabin',.98),('igloo',1.05),('rocks',1.6),('lamppost',1.15),('sled',1.1),('gifts',1.35),('crystals',1.1)]]
def ventpipe(at):
    """two bent pipes of tin that let the warm air out"""
    m=Model(at); t=shiny_('b8c8e0','586890','ffffff',.94); m.surf(cush((0,.07,0),(1.7,.14,.92),8),18,4,trim('8c98b8'),(40,8),sym=False,fine=1); a=None; c=None
    for x,h,k in((-.40,1.35,1),(.42,.92,1)):
        a=m.surf(limb([(x,.10,0),(x,h*.6,0),(x,h,0),(x,h+.26,.10),(x,h+.34,.30),(x,h+.30,.46)],[.20,.20,.20,.205,.21,.21],ref=(1,0,0)),14,12,t,(40,48),sym=False,share=a,fine=1); c=m.surf(moved(lathe([(.21,-.02),(.27,-.02),(.27,.08),(.20,.10),(.17,.02),(.001,0.0)]),rot(96),(x,h+.295,.46)),16,5,lambda P,N,A,B:over(mix('586890','c8d8f0',smooth(-.6,.9,N[...,1]+.3*N[...,2])),B>.78,rgb('1c2038')),(40,20),sym=False,share=c,fine=1)
        for y in(.32,h*.72): m.surf(lathe([(.20,y-.05),(.235,y-.03),(.235,y+.03),(.20,y+.05)],c=(x,0,0)),14,3,t,(32,6),sym=False,fine=1)
    m.shade=.9; return m
def flowerbox(at):
    """a long wooden box with flowers"""
    m=Model(at); W=grain('c07840','7c4820',k=6,ax=0); m.box((0,.34,0),(2.1,.52,.72),W,(60,18),skip=''); b=None
    for y in(.12,.56): b=m.box((0,y,0),(2.2,.10,.82),W,(60,6),share=b)
    for x in(-.85,.85): m.box((x,.05,0),(.16,.12,.80),W,(6,10))
    m.box((0,.605,0),(2.0,.04,.66),plain('6c4024','4c2810'),(20,6)); lf=None; q=np.random.RandomState(4); g=plain('58c040','1c7830'); C=[('ff6890','c02860'),('ffd848','e09010'),('ffffff','c8c8f0'),('ff8848','d04818')]; F={}
    for i in range(9):
        x=-.88+i*.22; z=.16*((i%3)-1); h=.34+.16*q.rand(); m.surf(limb([(x,.60,z),(x+.03,.60+h*.5,z),(x,.60+h,z)],[.022,.020,.018]),5,2,g,(4,10),fine=1); lf=m.surf(ball((x+.07,.70,z+.06),(.15,.12,.06),ref=(.3,0,1)),7,4,g,(8,8),share=lf,fine=1); k=i%4; c,d=C[k]
        for a in range(5): r=a*2*pi/5; F[k]=m.surf(ball((x+.095*np.cos(r),.62+h+.095*np.sin(r),z+.05),(.070,.070,.030)),7,4,plain(c,d),(6,6),share=F.get(k),fine=1)
        F['m']=m.surf(ball((x,.62+h,z+.075),(.052,.052,.035)),7,4,plain('ffe070' if k!=1 else 'a85c20','c08018' if k!=1 else '6c3410'),(4,4),share=F.get('m'),fine=1)
    m.shade=.9; return m
# ------------------------------------------------------------------ far behind the way
def islet(at):
    """a little island: a hump of sand and grass with stones at its rim. its top is at 0, eight wide"""
    m=Model(at)
    def f(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; r=np.sin(v*pi*.5)**.8*4.0*(1+.07*np.sin(a*3+1)+.05*np.sin(a*5)); y=-1.7*(1-np.cos(v*pi*.5)**.55); return np.stack([r*np.sin(a),y,r*.62*np.cos(a)],-1)
    F=lambda u,v:f(u,1-np.asarray(v,float)); m.surf(F,26,9,lambda P,N,A,B:over(over(mix('e0b468','ffe8a8',smooth(.2,.9,N[...,1])),noise(P,1.4,3)*.35+P[...,1]>-.42,mix('3c9c34','7cdc50',smooth(.3,.9,noise(P,3,5)))),P[...,1]<-1.25,rgb('b88848')),(96,48),sym=False,fine=1); k=None; st=world('stone',.6) if 0 else plain('b0b8d0','5c6488')
    for a,r,s_ in((15,3.5,.42),(48,3.7,.30),(110,3.6,.50),(200,3.6,.44),(255,3.7,.34),(300,3.5,.55),(335,3.6,.30)): b=np.radians(a); k=m.surf(ball((r*np.sin(b),-1.15,r*.62*np.cos(b)),(s_*1.3,s_,s_)),9,6,st,(16,12),share=k,fine=1)
    m.shade=.8; return m
def balloon(at):
    """a hot-air balloon with stripes and a basket"""
    m=Model(at); C=['f04c58','ffd048','f8f4ec','4898f0']; p=lambda P,N,A,B:np.choose((np.floor(A*12)%4).astype(int)[...,None],[rgb(c)*np.ones(P.shape) for c in C])*(.72+.34*smooth(-.7,.8,N[...,1]*.7-N[...,0]*.4+N[...,2]*.3))[...,None]*(1-.18*(np.abs(((A*12)%1)-.5)>.46))[...,None]
    m.surf(lathe([(.30,1.62),(.55,1.95),(1.00,2.55),(1.28,3.15),(1.33,3.75),(1.15,4.35),(.75,4.78),(.35,4.95),(.001,5.0)]),24,16,p,(192,96),sym=False,fine=1); w=grain('c88c4c','7c4c20',k=14,ax=0); m.surf(cush((0,.36,0),(.72,.66,.72),6),16,6,w,(48,24),sym=False,fine=1); m.surf(lathe([(.36,.74),(.001,.745)]),12,1,plain('3c2414'),(8,4),fine=1); m.surf(lathe([(.33,.66),(.42,.68),(.42,.76),(.33,.78)]),16,3,plain('7c4420','4c2810'),(32,6),sym=False,fine=1); r=None
    for a in(45,135,225,315): b=np.radians(a); r=m.surf(limb([(.34*np.sin(b),.72,.34*np.cos(b)),(.34*np.sin(b),1.66,.34*np.cos(b))],[.018,.018]),4,1,plain('fff0d0','a08050'),(4,12),share=r,fine=1)
    m.shade=.85; return m
def torchpost(at):
    """a short pillar with a bowl of fire; the game paints the flame at (0, 2.62, 0)"""
    m=Model(at); st=world('stone',.45); tn=lambda P,N,A,B:st(P,N,A,B)*V(.96,.86,1.16); m.box((0,.16,0),(1.24,.32,1.24),tn,(28,8),skip='d'); m.box((0,.44,0),(1.02,.26,1.02),tn,(24,6),skip='d')
    for i in range(5): m.box((0,.74+i*.30,0),(.80+.02*(i%2),.285,.80+.02*(i%2)),lambda P,N,A,B,i=i:tn(P,N,A,B)*(.92+.05*((i*3)%4)),(20,8),skip='',M=rot(0,(i%2)*2-1))
    m.box((0,2.20,0),(1.10,.18,1.10),tn,(24,5)); ir=lambda P,N,A,B:mix('2c2838','8c88ac',smooth(-.6,.95,N[...,1]*.8+N[...,2]*.35)); m.surf(lathe([(.22,2.28),(.30,2.32),(.52,2.50),(.62,2.68),(.60,2.70),(.50,2.62)]),16,5,ir,(40,16),sym=False,fine=1); m.surf(lathe([(.54,2.60),(.30,2.66),(.001,2.68)]),14,2,lambda P,N,A,B:mix('d84810','fff0a0',smooth(.35,.65,noise(P,15,4))),(24,12),sym=False,fine=1); m.shade=.9; return m
# ------------------------------------------------------------------ the world map
def bricks(c,d,k=2.2,lo=.78): return lambda P,N,A,B:(lambda x,y:(lambda r,q:np.clip(mix(d,c,hash2(np.floor(q),r.astype(int),5)*.55+.45)*(1-.30*((y%1<.10)|(q%1<.055)))[...,None]*(lo+.26*smooth(-.4,.8,N[...,1]+N[...,2]*.5))[...,None],0,1))(np.floor(y),x*.5+.5*(np.floor(y)%2)))((np.where(np.abs(N[...,2])>.6,P[...,0],P[...,2]) if N.shape[-1]==3 else A)*k,P[...,1]*k)
def round_(c,d,n,k=2.2,lo=.80): return lambda P,N,A,B:(lambda x,y:(lambda r,q:np.clip(mix(d,c,hash2(np.floor(q)%n,r.astype(int),5)*.55+.45)*(1-.30*((y%1<.10)|(q%1<.07)))[...,None]*(lo+.24*smooth(-.6,.9,N[...,0]*-.5+N[...,2]*.7))[...,None],0,1))(np.floor(y),x+.5*(np.floor(y)%2)))(A*n,P[...,1]*k)
def cone_(c,d,rows=9): return lambda P,N,A,B:np.clip(mix(d,c,.35+.65*smooth(-.7,.8,N[...,0]*-.5+N[...,2]*.6+N[...,1]*.4))*(1-.22*(((B*rows)%1)<.16))[...,None]*(1-.12*((((A*22+.5*(np.floor(B*rows)%2))%1)<.10)))[...,None],0,1)
GLOW=lambda P,N,A,B:over(mix('ffb038','fff2a0',np.exp(-(((A-.5)/.5)**2+((B-.45)/.6)**2)*1.2)),(np.abs(A-.5)<.05)|(np.abs(B-.5)<.045),rgb('6c4a60'))
def castle(at):
    """the castle of the Rat King: its gate is a mouth, the windows above are eyes"""
    m=Model(at); st=bricks('9488c4','6c60a0'); dk=bricks('7c70b0','584c8c'); rf=cone_('e85870','8c2440'); rp=cone_('8858d0','4c2888'); sh={}
    m.box((0,1.5,-.6),(5.0,3.0,2.4),st,(88,52),skip='d'); m.box((0,3.9,-1.6),(3.2,2.4,1.6),dk,(56,40),skip='d')
    for x in np.linspace(-2.25,2.25,8): sh['b']=m.box((x,3.17,.47),(.38,.36,.28),dk,(8,8),skip='d',share=sh.get('b'))
    for x in np.linspace(-1.4,1.4,6): sh['b2']=m.box((x,5.25,-.92),(.34,.34,.26),dk,(8,8),skip='d',share=sh.get('b2'))
    for x,z,r,h,p,rh,k in((-2.7,.1,.78,3.3,rf,1.9,'a'),(2.7,.1,.78,3.3,rf,1.9,'a'),(-1.05,-1.9,.70,5.9,rp,2.1,'c'),(1.05,-1.9,.70,5.9,rp,2.1,'c')):
        sh[k+'w']=m.surf(lathe([(r*1.12,0),(r,.3),(r,h),(r*1.20,h+.14),(r*1.20,h+.44),(r*.9,h+.44)],c=(x,0,z)),18,5,round_('9488c4','6c60a0',10),(72,64),sym=False,share=sh.get(k+'w'),fine=1)
        for a in np.linspace(0,2*pi,9)[:-1]: sh['t']=m.box((x+r*1.12*np.sin(a),h+.54,z+r*1.12*np.cos(a)),(.22,.26,.20),dk,(6,6),skip='d',M=rot(0,np.degrees(a)),share=sh.get('t'))
        sh[k+'r']=m.surf(lathe([(r*1.06,h+.42),(r*1.02,h+.46),(r*.52,h+.46+rh*.5),(.05,h+.4+rh),(.001,h+.46+rh)],c=(x,0,z)),18,4,p,(64,48),sym=False,share=sh.get(k+'r'),fine=1); sh[k+'p']=m.surf(limb([(x,h+rh+.3,z),(x,h+rh+1.05,z)],[.035,.028]),6,1,plain('e8c058','9c7020'),(4,8),share=sh.get(k+'p'),fine=1); sh['g']=m.surf(ball((x,h+rh+1.08,z),(.06,.06,.06)),7,5,plain('ffe078','a87820'),(6,6),share=sh.get('g'),fine=1); sh['w']=m.box((x,h*.62,z+r*.98),(.30,.54,.10),trim('6c60a0'),(8,14),skip='bd',paints={'f':GLOW},share=sh.get('w'))
    for x in(-.9,0,.9): sh['w2']=m.box((x,4.05,-.78),(.42,.66,.08),trim('584c8c'),(12,18),skip='bd',paints={'f':GLOW},share=sh.get('w2'))
    def gate(P,N,A,B): x=(A-.5)*2.3; y=B*2.0; ins=((x/1.0)**2+(np.maximum(y-.85,0)/1.0)**2<1)&(np.abs(x)<1.); rim=((x/1.13)**2+(np.maximum(y-.85,0)/1.13)**2<1); tee=(y>1.18-.0*x)&(((x*1.75+10.5)%1-.5)*1.1>-.5); q=np.abs(((x*1.7+.5)%1)-.5); fang=(y>np.sqrt(np.maximum(0,1-(x)**2))+.85-(.42*(1-q*2.2)));low=(y<.30*(1-q*2.4)); return over(over(over(np.broadcast_to(rgb('8478b8'),P.shape)*1.,rim,rgb('4c4078')),ins,mix('2c1038','10061c',B)),ins&(fang|low)&(q<.42),rgb('fff4dc'))
    m.face([(-1.15,0,.63),(1.15,0,.63),(1.15,2.,.63),(-1.15,2.,.63)],gate,(64,56)); 
    def eye_(s): return lambda P,N,A,B:(lambda x,y:over(over(over(np.broadcast_to(rgb('8478b8'),P.shape)*1.,(x*x+(y*1.25)**2<1)&(y<.62-.45*x*s),rgb('4c4078')),(x*x*1.25+(y*1.6)**2<1)&(y<.42-.45*x*s),mix('ff9820','ffe860',.5-.5*y)),(((x+.12*s)/.22)**2+(y/.55)**2<1)&(y<.42-.45*x*s),rgb('300818')))((A-.5)*2,(B-.5)*2)
    for s in(-1,1): m.face([(s*.98-.46,2.02,.625),(s*.98+.46,2.02,.625),(s*.98+.46,2.72,.625),(s*.98-.46,2.72,.625)],eye_(s),(32,24))
    m.shade=.85; return m
def flag(at):
    m=Model(at); f=lambda u,v:(lambda u,v:np.stack([u*.60,(1-u)*(v-.5)*.36+.02,0*u],-1))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))); p=plain('ff5868','c02840'); s=m.surf(f,4,2,p,(16,12),sym=False,fine=1,wrap=False); m.surf(f,4,2,p,(16,12),sym=False,fine=1,wrap=False,flip=True,share=s); return m
def town(a,h,roofc,seed=0):
    def f(at):
        m=Model(at); w=a*.5; W=world('wall:fff0d0',.25,ao=lambda P:.76+.26*smooth(0,1.,P[...,1])*(1-.35*smooth(h-.35,h,P[...,1]))); m.box((0,h/2,0),(a,h,a*.9),W,(48,48),skip='td'); T=trim('e8b878'); m.box((0,.10,0),(a*1.06,.20,a*.96),world('stone',.4),(40,6),skip='d'); s={}
        for x in(-1,1):
            for z in(-1,1): s['c']=m.box((x*w*.97,h/2,z*w*.87),(.13,h,.13),T,(5,24),skip='td',share=s.get('c'))
        e=w*1.30; ez=e*.92; rh=a*1.02+.35; rows=9
        R_=lambda P,N,A,B:np.clip(rgb(roofc)*(.74+.34*smooth(-.8,.9,N[...,0]*-.6+N[...,2]*.5+N[...,1]*.5))[...,None]*(1-.30*(((B*rows)%1)<.14))[...,None]*(.90+.16*hash2(np.floor(A*9+.5*(np.floor(B*rows)%2)).astype(int),np.floor(B*rows).astype(int),seed))[...,None]*(1-.18*((((A*9+.5*(np.floor(B*rows)%2))%1)<.08)))[...,None],0,1)
        C=[(-e,ez),(e,ez),(e,-ez),(-e,-ez)]
        for i in range(4):
            (x0,z0),(x1,z1)=C[i],C[(i+1)%4]; g=lambda u,v,x0=x0,z0=z0,x1=x1,z1=z1:(lambda u,v:(lambda k:np.stack([(x0+(x1-x0)*u)*k,h-.10+rh*v,(z0+(z1-z0)*u)*k],-1))((1-v)**1.18+.012))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))); s['r']=m.surf(g,1,7,R_,(44,48),sym=False,hard=False,share=s.get('r'),fine=1,wrap=False)
        m.face([(-e,h-.10,-ez),(e,h-.10,-ez),(e,h-.10,ez),(-e,h-.10,ez)],plain('7c5040','7c5040'),(8,8)); m.surf(ball((0,h+rh-.08,0),(.10,.12,.10)),8,6,shiny_('ffd048','b07c18'),(8,8),fine=1); y=h+rh*.26; z=ez*.80
        m.surf(moved(lathe([(.33,-.55),(.33,.04),(.28,.06),(.27,.03)]),rot(90),(0,y,z)),16,3,trim('fff4dc'),(24,10),sym=False,fine=1); m.surf(moved(lathe([(.275,.035),(.001,.035)]),rot(90),(0,y,z)),16,1,lambda P,N,A,B:over(mix('ffb838','fff4a8',B),(np.abs(P[...,0])<.028)|(np.abs(P[...,1]-y)<.028),rgb('9c6430')),(24,16),sym=False,fine=1)
        def win(lit): return lambda P,N,A,B:over(over(over(mix('ffb838','fff4a8',B) if lit else mix('78b8f0','d8f4ff',B),(np.abs(A-.5)<.05)|(np.abs(B-.5)<.045),rgb('fffaf0')),(np.abs(A-.5)>.40)|(np.abs(B-.5)>.42),rgb('fffaf0')),B<0,0)
        if h>1.4:
            for x in(-.42,.42) if h<2 else (-.42,.42): s['w']=m.box((x*a*.72,h-.55,a*.45+.02),(.42,.52,.06),trim('fffaf0'),(14,18),skip='bd',paints={'f':win(1)},share=s.get('w'))
        for q in(-1,1): s['v']=m.box((q*(w+.02),h*.55,0),(.06,.52,.44),trim('fffaf0'),(14,18),skip='bd',paints={'r':win(0),'l':win(0)},share=s.get('v'))
        m.box((0,.44,a*.45+.03),(.50,.86,.08),trim('fffaf0'),(16,28),skip='bd',paints={'f':lambda P,N,A,B:over(over(rgb('a05828')*(1-.2*(((A*4)%1)<.12))[...,None],np.hypot(A-.78,(B-.45)*1.7)<.07,rgb('ffd860')),(np.abs(A-.5)>.40)|(B>.92),rgb('fffaf0'))}); m.box((0,.07,a*.45+.18),(.66,.14,.26),world('stone',.4),(12,4),skip='bd'); m.shade=.9; return m
    return f
house0=town(1.35,1.25,'9060d8',1); house1=town(1.45,1.5,'4c8cf0',2); house2=town(1.45,2.5,'f05050',3); house3_=town(1.5,1.8,'30b0a8',4); house4=town(1.6,1.25,'f89838',5)
def clocktower(at):
    """a pink tower with a clock; its roof has the ears and eyes of a cat"""
    m=Model(at); W=bricks('ff94bc','e06c9c',2.6,.86); T=trim('fff4ec'); m.box((0,1.75,0),(1.5,3.5,1.4),W,(48,96),skip='td'); c=None
    for x in(-.75,.75):
        for z in(-.70,.70): c=m.box((x,1.75,z),(.16,3.5,.16),T,(5,56),skip='td',share=c)
    m.box((0,.12,0),(1.72,.24,1.62),world('stone',.4),(40,6),skip='d'); m.box((0,3.56,0),(1.86,.18,1.76),T,(40,5)); m.box((0,4.06,0),(1.60,.88,1.50),lambda P,N,A,B:mix('6c40b0','a878ec',smooth(-.8,.9,N[...,1]*.4+N[...,2]*.5-N[...,0]*.4))*(.95+.07*np.sin(P[...,1]*30))[...,None],(40,24),skip='d')
    P_=lambda P,N,A,B:mix('6038a0','a878ec',smooth(-.8,.9,N[...,0]*-.4+N[...,2]*.5+N[...,1]*.4)); 
    for s in(-1,1): q=[V(s*.80,4.48,.72),V(s*.16,4.48,.72),V(s*.80,4.48,-.72),V(s*.16,4.48,-.72)]; tp=V(s*.66,5.22,.0); a,b,c_,d=(q[1],q[0],q[2],q[3]) if s>0 else (q[0],q[1],q[3],q[2]); [m.face([u,v,tp,tp],P_,(20,20)) for u,v in((a,b),(b,c_),(c_,d),(d,a))]; m.face([a+(tp-a)*.12+(b-a)*.16+V(0,0,.02),b+(tp-b)*.12+(a-b)*.16+V(0,0,.02),a*.13+b*.13+tp*.74+V(0,0,.03),a*.13+b*.13+tp*.74+V(0,0,.03)],plain('ffa8cc','e878a8'),(12,12))
    e=None
    for s in(-1,1): m.surf(moved(ball((0,0,0),(.21,.23,.06)),rot(0,0,s*8),(s*.36,4.10,.75)),12,8,lambda P,N,A,B,s=s:over(over(mix('ffc840','fff490',smooth(3.9,4.3,P[...,1])),((P[...,0]-s*.34)/.055)**2+((P[...,1]-4.10)/.17)**2<1,rgb('281430')),np.hypot(P[...,0]-s*.36+.07,P[...,1]-4.19)<.04,(1,1,1)),(20,16),sym=False,fine=1)
    m.surf(ball((0,3.90,.78),(.075,.055,.05)),8,5,plain('ff90b8','c84c80'),(8,6),fine=1); M=rot(90); cy=2.78
    m.surf(moved(lathe([(.50,-.05),(.56,.0),(.56,.06),(.47,.08),(.46,.05)]),M,(0,cy,.72)),20,4,shiny_('ffc848','a87018'),(48,10),sym=False,fine=1); m.surf(moved(lathe([(.465,.05),(.001,.05)]),M,(0,cy,.72)),20,1,lambda P,N,A,B:(lambda x,y:(lambda r,a:over(over(over(np.broadcast_to(rgb('fffaf0'),P.shape)*1.,(np.abs(((a/(2*pi)*12+.5)%1)-.5)<.12)&(r>.36)&(r<.43),rgb('483060')),((np.abs(x)<.03)&(y>-.04)&(y<.32))|((np.abs(y)<.03)&(x>-.04)&(x<.23)),rgb('483060')),r<.05,rgb('f05050')))(np.hypot(x,y),np.arctan2(y,x)))(P[...,0],P[...,1]-cy),(48,32),sym=False,fine=1)
    m.box((0,1.62,.71),(.44,.60,.06),trim('fffaf0'),(14,18),skip='bd',paints={'f':GLOW}); m.box((0,.55,.72),(.66,1.06,.08),trim('fffaf0'),(18,28),skip='bd',paints={'f':lambda P,N,A,B:over(over(rgb('a05828')*(1-.2*(((A*4)%1)<.12))[...,None],np.hypot(A-.78,(B-.45)*1.7)<.06,rgb('ffd860')),(np.abs(A-.5)>.42)|(B>.94),rgb('fffaf0'))}); m.shade=.88; return m
def peak(r,h,c,seed,face=1):
    def f(at):
        m=Model(at); R=np.random.RandomState(seed); ph=R.uniform(0,6.28,6)
        def g(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; rid=1+.10*np.sin(a*5+ph[0])+.06*np.sin(a*9+ph[1]); q=r*(1-v)**.86*(1+(rid-1)*(1-v*.6))+.004; return np.stack([q*np.sin(a),h*v-.05,q*np.cos(a)],-1)
        def p(P,N,A,B): a=A*2*pi; ln=.55+.07*np.sin(a*7+ph[3])+.05*np.sin(a*13+ph[4]); l=smooth(-.7,.9,N[...,0]*-.6+N[...,2]*.35+N[...,1]*.5); return over(np.clip(rgb(c)*(.62+.50*l+.10*noise(P*3,2,seed))[...,None],0,1),B>ln,np.clip(mix('b8ccf4','ffffff',l*1.2),0,1))
        m.surf(g,24,9,p,(128,72),sym=False,fine=1); y=h*.40; fz=lambda y:r*(1-y/h)**.86*1.02; e=None
        for s in(-1,1): e=m.surf(ball((s*r*.20,y,fz(y)*.985),(r*.062,r*.105,.07)),10,7,lambda P,N,A,B:over(plain('38285c','18102c')(P,N,A,B),N[...,1]*.7+N[...,2]*.5-N[...,0]*.35>.86,(1,1,1)),(12,14),sym=False,share=e,fine=1)
        y=h*.31; m.surf(limb(**line([(q*r*.13,y-(1-q*q)*r*.05,fz(y)*(1.04-.03*abs(q))) for q in(-1,-.5,0,.5,1)],r*.026)),6,12,plain('38285c','18102c'),(6,20),fine=1); m.shade=.9; return m
    return f
peak0=peak(1.35,2.3,'7cacf0',1); peak1=peak(2.0,3.7,'8c80d0',2); peak2=peak(1.40,2.4,'6c98ec',3)
def dead(at):
    m=Model(at); b=lambda P,N,A,B:mix('483858','8c749c',smooth(-.7,.8,N[...,0]*-.4+N[...,1]*.5+N[...,2]*.5))*(.9+.1*np.sin(P[...,1]*30+A*20))[...,None]; m.surf(limb(**line([(0,0,0),(.05,.8,0),(-.06,1.5,0)],[.20,.14,.09])),9,8,b,(24,32),sym=False,fine=1); s=u=None
    for a,y,l in((-1,.9,.9),(1,1.1,.8),(-.6,1.4,.8),(.7,1.45,.9)): s=m.surf(limb(**line([(0,y,0),(a*.35*l,y+.22,.03),(a*.62*l,y+.75,.1)],[.085,.06,.02])),6,8,b,(8,20),share=s,fine=1); u=m.surf(limb(**line([(a*.35*l,y+.22,.03),(a*.72*l,y+.30,.03)],[.05,.015])),5,4,b,(6,10),share=u,fine=1)
    m.shade=.9; return m
def shards(c,d,e):
    g=cluster(c,d,e,False); return g
shardt=shards('58f0e8','20a8c0','e0fffc'); shardp=shards('ff90d0','c04890','ffe0f4'); shardv=shards('b890ff','6c48c8','ece0ff')
def whale(at):
    m=Model(at,dict(body=(None,(0,0,0)),tail=('body',(1.05,.5,0)))); bl=lambda P,N,A,B:over(mix('2c68d0','6cb0ff',smooth(-.8,.8,N[...,1])),(P[...,1]<.18+.10*np.sin(P[...,0]*3))&(np.abs(N[...,1])<2)&(N[...,1]<.15),mix('c4d8f4','ffffff',smooth(-.8,.4,N[...,1])))
    prof=[(-1.62,.02,.30),(-1.52,.30,.34),(-1.2,.56,.38),(-.6,.76,.42),(0,.74,.42),(.6,.52,.42),(1.05,.30,.52),(1.4,.20,.78),(1.6,.13,1.02),(1.66,.01,1.08)]
    m.surf(limb([(x,y,0) for x,r,y in prof],[(r*1.0,r*.92) for x,r,y in prof],ref=(0,0,1)),16,9,bl,(96,56),bones=['body']*6+['tail']*4,sym=False); f=None
    for s in(-1,1): f=m.surf(cush((1.80,1.12,s*.34),(.40,.12,.62),2.6,rot(s*12,s*28,24)),12,6,bl,(20,14),bones='tail',share=f,fine=1); m.surf(moved(cush((0,0,0),(.62,.12,.36),2.6),rot(s*30,s*-30,0),(-.55,.05,s*.74)),12,6,bl,(20,12),bones='body',fine=1); m.surf(ball((-1.14,.44,s*.52),(.075,.10,.05)),8,6,lambda P,N,A,B,s=s:over(plain('28304c','0c1020')(P,N,A,B),N[...,1]*.8+N[...,2]*.4*s>.86,(1,1,1)),(8,10),bones='body',fine=1)
    m.surf(ball((-.35,1.14,0),(.12,.05,.12)),9,5,plain('4078d0','1c3c80'),(8,6),bones='body',fine=1); m.anim('swim',48,lambda t:{'tail':((0,0,16*np.sin(t*2*pi)),(0,0,0))}); return m
def treec(leafc,n=5):
    """a small round tree in another colour"""
    def f(at):
        m=Model(at); m.surf(lathe([(.40,0),(.30,.12),(.22,.7),(.20,1.6),(.24,2.2)]),9,6,tiled('bark',2,2),(28,40),sym=False); a,b,hi=[rgb(q) for q in leafc]; s=None
        def L(P,N,A,B): im=pic('leaf'); q=im[((B*1.2%1)*511).astype(int),((A*2%1)*511).astype(int)][...,1]; q=(q-q.min())/max(1e-6,np.ptp(q)); l=np.clip(.20+.62*q+.42*smooth(-.7,.9,N[...,1])-.20,0,1)[...,None]; return np.where(l<.5,a+(b-a)*l*2,b+(hi-b)*(l*2-1))
        for i,(c,r) in enumerate([((0,2.95,0),(1.22,1.05,1.15)),((-.82,2.55,.25),(.78,.66,.76)),((.82,2.60,-.05),(.80,.68,.78)),((.10,2.50,.72),(.76,.60,.62))]): s=m.surf(lumpy(c,r,i+3),10 if i==0 else 8,6 if i==0 else 5,L,(64,48),sym=False,share=s)
        m.shade=.8; return m
    return f
treeg=treec(('2c8434','4cb43c','a4ec64')); treeo=treec(('c05c18','f49038','ffd080')); treep=treec(('d0508c','fb8cc0','ffd0e4'))
def bushc(fl):
    def f(at):
        m=Model(at); s=None
        for i,(c,r) in enumerate([((0,.46,0),(.80,.66,.66)),((-.66,.30,.12),(.54,.46,.50)),((.66,.32,.06),(.54,.47,.50)),((.10,.28,.42),(.55,.42,.42))]): s=m.surf(lumpy(c,r,i+5,.10),9,5,tiled('leaf',2,1.1,lo=.62,hi=1.14),(48,36),sym=False,share=s,fine=1)
        f=None
        for x,y,z in((-.5,.62,.50),(.2,.86,.60),(.75,.60,.42),(-.15,.42,.84),(.42,.36,.80),(-.86,.36,.48),(-.1,1.10,.10)): f=m.surf(ball((x,y,z),(.105,.085,.105)),7,4,lambda P,N,A,B:over(np.broadcast_to(rgb(fl),P.shape)*(.8+.2*B)[...,None],B>.80,rgb('ffe068')),(8,8),share=f,fine=1)
        m.shade=.8; return m
    return f
bushp=bushc('ff9ccc'); bushy=bushc('ffe45c')
def rails(P2):
    """posts and ropes of the bridge: two lines of (x, z)"""
    def f(at):
        m=Model(at); p=r_=None; W=grain('b8783c','74481c',ax=1)
        for Q in P2:
            for x,z in Q: p=turned(m,x,z,[(.085,0),(.085,.54),(.095,.56),(.06,.64),(.001,.66)],W,7,(12,24),p)
            for (a,b),(c,d) in zip(Q,Q[1:]): r_=m.surf(limb([(a,.46,b),((a+c)/2,.36,(b+d)/2),(c,.46,d)],[.045]*3,ref=(0,1,0)),6,6,ropep(k=8),(8,24),share=r_,fine=1)
        m.shade=.9; return m
    return f
def node(c,d):
    """a button of coloured glass in a polished ring"""
    def f(at):
        m=Model(at); gd=lambda P,N,A,B:(lambda n:over(over(mix(mix('8c4c0c','ffc030',smooth(-.55,.25,n)),'fff2b0',smooth(.35,.85,n)),(np.abs(n-.02)<.07),rgb('a8640c')),n>.93,rgb('ffffff')))(N[...,1]*.62+N[...,2]*.62-N[...,0]*.42)
        m.surf(lathe([(.60,0),(.625,.035),(.625,.075),(.605,.115),(.565,.145),(.515,.150),(.475,.130),(.460,.095)]),44,9,gd,(128,28),sym=False,fine=1)
        def gl(P,N,A,B):
            x,z=P[...,0]/.465,P[...,2]/.465; r=np.hypot(x,z); q=mix(d,c,smooth(.95,.10,r)); q=mix(q,rgb(c)*.45+.55,.55*np.exp(-(((x-.18)/.55)**2+((z-.52)/.30)**2)*1.6)); h=np.exp(-((((x+.20)*.90+(z+.42)*.30)/.36)**2+(((z+.42)*.95-(x+.20)*.25)/.17)**2)**2*1.1); q=mix(q,(1,1,1),.95*h); q=mix(q,(1,1,1),.95*smooth(.075,.045,np.hypot(x-.44,z+.40))); return mix(q,mix(d,'000000',.35),smooth(.90,1.0,r)*.7)
        m.surf(lambda u,v:(lambda k:np.stack([k*np.sin(2*pi*np.asarray(u,float))*np.ones_like(np.asarray(v,float)),.095+.185*np.sqrt(np.maximum(0,1-(k/.47)**2)),k*np.cos(2*pi*np.asarray(u,float))*np.ones_like(np.asarray(v,float))],-1))(np.maximum(1e-3,.465*np.cos(np.asarray(v,float)*pi/2))*np.ones_like(np.asarray(u,float))),40,9,gl,(128,96),sym=False,fine=1); return m
    return f
node0=node('9c98b4','6c6888'); node1=node('ff5060','b81c34'); node2=node('4ca8ff','1c60c8'); node3=node('ffd038','d08810')
def boatc(h0,h1,a,b,c):
    """a small sailing boat for the map"""
    def f(at):
        m=Model(at); hp=lambda P,N,A,B:over(mix(h1,h0,smooth(-.6,.7,N[...,1]+N[...,2]*.6)),(P[...,1]>.36)&(N[...,1]<.6),rgb('fff8ec'))
        def hull(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); x=(u-.5)*2; w=np.sqrt(np.maximum(0,1-np.abs(x)**2.6)); a=pi*v; return np.stack([x*1.25*(1-.12*(1-np.sin(a*.5+.0))),.46+.10*x*x-np.sin(a)*(.42+.05*w)*(.35+.65*w),np.cos(a)*.44*w],-1)
        s=m.surf(hull,16,8,hp,(48,32),sym=False,fine=1,wrap=False,flip=True); m.surf(hull,16,8,hp,(48,32),sym=False,fine=1,wrap=False,share=s); m.surf(lambda u,v:(lambda u,v:(lambda x:np.stack([x*1.10,.46+.10*x*x,(v-.5)*-.88*np.sqrt(np.maximum(0,1-np.abs(x)**2.6))],-1))((u-.5)*2))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))),16,2,tiled('wood',.7,.4,rot=1),(40,16),sym=False,fine=1,wrap=False)
        m.surf(limb(**line([(.05,.42,0),(.05,2.5,0)],[.05,.032])),7,3,plain('c89058','7c4c28'),(6,24),fine=1); cl=(a,b,c)
        def sail(s): return lambda u,v:(lambda u,v:np.stack([.05+s*(.07+(1-v)*(.95 if s>0 else .68)*u),.66+v*(1.75 if s>0 else 1.5),.16*np.sin(u*pi)*(1-v)**.7],-1))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)))
        for s in(1,-1):
            p=lambda P,N,A,B,s=s:np.stack([np.choose((np.floor(B*(5 if s>0 else 4)).astype(int))%2,[rgb(a if s>0 else c)[i],rgb(b if s>0 else 'fffaf0')[i]]) for i in range(3)],-1)*(.86+.16*N[...,2]*np.sign(N[...,2]))[...,None]
            m.surf(sail(s),6,7,p,(24,36),sym=False,fine=1,wrap=False,flip=s<0); m.surf(sail(s),6,7,p,(24,36),sym=False,fine=1,wrap=False,flip=s>0)
        m.shade=.9; return m
    return f
boatr=boatc('f05058','a02030','fffaf0','f05860','ffd050'); boatb=boatc('4890f0','2050a8','fffaf0','58a8f8','ff8898')
