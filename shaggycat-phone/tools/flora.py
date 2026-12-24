"""Flowers of the modern versions: broad petals that overlap, smooth stems, leaves with a rib"""
import numpy as np
from scene3 import *
def petal(m,P,paint,tex,share,nu=4,nv=7):
    """P(x -1..1, v 0..1) -> places; seen from both sides"""
    f=lambda u,v:(lambda u,v:P((u-.5)*2,v))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)))
    share=m.surf(f,nu,nv,paint,tex,sym=False,share=share,fine=1); m.surf(f,nu,nv,None,tex,sym=False,share=share,fine=1,flip=True); return share
def blade(m,P,w,share=None,c=('62b848','2f7c30'),tex=(12,32),nv=8):
    """a long leaf along P, folded a little along its rib"""
    from scipy.interpolate import CubicSpline as cs
    P=np.array(P,float); t=np.linspace(0,1,len(P)); C=cs(t,P); d=norm(P[-1]-P[0]); s=norm(np.cross(V(0,1,0),d) if abs(d[1])<.97 else V(1,0,0)); up=norm(np.cross(d,s))
    def f(x,v): q=np.clip(v,0,1); wd=w*np.sin(np.clip(q*.93+.07,0,1)*pi)**.62; return C(q)+(x*wd)[...,None]*s+(np.abs(x)**1.4*wd*.42)[...,None]*up
    p=lambda P,N,A,B:mix(c[1],c[0],np.clip(.35+.5*np.abs(A-.5)*2*(1-B*.3)+.25*B,0,1))*(1+.10*np.exp(-((A-.5)/.035)**2))[...,None]*(1-.05*(np.abs(((B*9+np.abs(A-.5)*5)%1)-.5)>.44))[...,None]
    return petal(m,f,p,tex,share,4,nv)
def sunflower(at):
    m=Model(at); G=plain('58ac44','2c743a'); m.surf(limb([(0,0,-.05),(.02,.45,-.07),(.03,.9,-.08),(0,1.4,-.10),(0,1.86,-.05)],[.062,.055,.052,.05,.05]),12,9,G,(8,24)); s=blade(m,[(.02,.55,-.06),(.30,.88,.04),(.62,.92,.13),(.88,.68,.20)],.20); blade(m,[(0,.80,-.06),(-.28,1.12,.04),(-.58,1.14,.14),(-.82,.92,.20)],.19,s); blade(m,[(0,.3,-.05),(-.22,.52,.08),(-.44,.52,.18),(-.60,.38,.24)],.15,s)
    M=rot(-12,0,0); c=V(0,1.90,.02)
    def ring(n,l,w,tilt,z0,off,seed,share):
        r=np.random.RandomState(seed); t=np.radians(tilt)
        for i in range(n):
            a=2*pi*(i+off)/n+r.uniform(-.05,.05); L=l*r.uniform(.94,1.07); W=w*r.uniform(.94,1.05); d=V(np.sin(a),np.cos(a),0); s=V(np.cos(a),-np.sin(a),0); tw=r.uniform(-.25,.25)
            def f(x,v): q=.19+L*v; wd=W*np.where(v<.42,.55+.45*np.sin(np.clip(v/.42,0,1)*pi/2),np.clip(1-((v-.42)/.58)**2.3,0,1)**.62); return c+((q*np.cos(t))[...,None]*d+(x*wd)[...,None]*s+(z0+q*np.sin(t)-.16*L*v*v+.05*np.sin(v*pi)+(x*x*.30+x*tw)*wd)[...,None]*V(0,0,1))@M.T
            Y=lambda P,N,A,B:mix('e07c08','ffc81c',smooth(.0,.55,B))*(1-.09*np.exp(-((A-.5)/.05)**2)-.05*np.exp(-((np.abs(A-.5)-.25)/.03)**2))[...,None]
            share=petal(m,f,Y,(16,24),share)
        return share
    q=ring(15,.40,.112,-4,-.035,0,1,None); ring(15,.36,.108,9,.0,.5,2,q)
    m.surf(moved(lathe([(.25,-.05),(.258,.03),(.215,.085),(.11,.105),(.004,.09)]),M@rot(90),c),24,6,lambda P,N,A,B:(lambda r,h:over(mix('4c2c14','8c5828',smooth(.12,.25,r)),((np.sin(r*150+h*3)*np.sin(h*21))>.35),rgb('b87c34')))(np.linalg.norm(P-c,axis=-1),np.arctan2(P[...,0],P[...,1]-1.9)),(24,20),sym=False); m.surf(moved(lathe([(.23,0),(.15,.07),(.004,.10)]),M@rot(-90),c-M@V(0,0,.045)),18,3,G,(12,8),sym=False); return m
def tulips(at):
    """a wooden box with tulips in it: six petals each, three inside and three outside"""
    m=Model(at); m.box((0,.20,0),(2.2,.40,.80),tiled('plank',1,.25),(48,10),skip='d',paints={'t':lambda P,N,A,B:over(mix('4c3020','6c4830',noise(P,9,3)),(np.abs(A-.5)>.47)|(np.abs(B-.5)>.42),rgb('d8a468'))}); sl=None; R=np.random.RandomState(2); G=plain('62b450','327c3c'); st=None; bl={}
    for i in range(7):
        x=-.84+i*.28; z=(.13,-.14)[i%2]; h=.60+.22*R.rand(); st=m.surf(limb([(x,.36,z),(x+.015,.4+h*.35,z+.01),(x+.02,.4+h*.7,z+.012),(x,.4+h+.02,z)],[.028,.025,.025,.030]),9,4,G,(4,12),share=st,fine=1)
        for e in(1,-1): k_=R.uniform(.85,1.15); sl=blade(m,[(x+e*.01,.37,z),(x+e*.07*k_,.38+h*.32,z+.05),(x+e*.13*k_,.38+h*.62*k_,z+.09),(x+e*.21*k_,.38+h*.80*k_,z+.13)],.062,sl,tex=(8,24),nv=7)
        k=i%4; c,d=(('f03848','a8142c'),('ffd23c','e89414'),('f880b8','c83c80'),('a878e8','6838a8'))[k]; a0=R.uniform(0,2); y0=.4+h-.01; op=R.uniform(.92,1.14)
        for j in range(6):
            o=j%2; a=a0+j*pi/3; k0=1. if o else .90; H=.37 if o else .385
            def f(x,v): r=np.interp(v,[0,.1,.25,.45,.65,.85,1.],[.012,.080,.128,.146,.140,.122,.108])*k0*np.where(v>.5,1+(op-1)*(v-.5)*2,1); w=1.02*np.where(v<.45,.80+.20*v/.45,np.clip(1-((v-.45)/.55)**2.2,0,1)**.55); q=a+x*w; r=r*(1+.045*x*x*o-.03*np.abs(x)*(1-o)); y=H*(v**.92)-.012*x*x; return np.stack([x_+r*np.sin(q),y0+y,z+r*np.cos(q)],-1)
            x_=x; Y=lambda P,N,A,B,c=c,d=d:mix(d,c,smooth(.0,.62,B+.18*np.abs(A-.5)))*(1-.10*np.exp(-((A-.5)/.05)**2)*(B<.93)-.035*(np.sin(A*60+np.sin(B*7))>.55))[...,None]
            bl[k]=petal(m,f,Y,(20,24),bl.get(k),4,7)
        m.surf(moved(lathe([(.024,0),(.022,.17),(.004,.20)]),t=(x,y0,z)),8,2,plain('d8d060','90a040'),(4,8),sym=False) if i==0 else None
    return m
