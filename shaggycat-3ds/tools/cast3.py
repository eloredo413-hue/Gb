"""The characters of the 3DS versions: the skeletons and moves of the DS ones, but bodies modelled anew, with muzzles, cheeks, haunches, toes, feathers and shells instead of balls and tubes."""
import hd                                                               # first: it makes the kit fine
import os, numpy as np, functools
from kit import *
import kit,shaggy,foes,moves
sin,cos=np.sin,np.cos; strokes=hd.soft; hair=hd.hair
def over(c,m,d): m=np.asarray(m,float)[...,None]; return c*(1-m)+np.asarray(d,float)*m
_limb=kit.limb
def limb(P,R,ref=(0,0,1),pw=2.,cap=True):
    """a tube along points whose ends are closed, so nothing is ever seen through"""
    f=_limb(P,R,ref=ref,pw=pw); f.cap=cap; return f
def edge(d,w=.012): return np.clip(.5-np.asarray(d,float)/w,0,1)          # 1 inside (d<0), soft over w
def ell(x,y,a,b): return (np.hypot(x/a,y/b)-1)*min(a,b)
@functools.lru_cache(None)
def skeleton(f):
    a=kit.Atlas(8,8); a.dry=1; m=f(a); return m.J,m.anims
def start(at,f):
    """bones and moves of the DS; every painted eye is there a second time, crossed out, a little larger, in the part 'ko'"""
    J,A=skeleton(f); m=kit.Model(at,J); m.anims=list(A); m.anim('ko',foes.KON,foes.knock(f.__name__),False); s0=m.surf
    def surf(fn,nu,nv,paint,*a,**k):
        r=s0(fn,nu,nv,paint,*a,**k)
        if getattr(paint,'eye',0):
            U,V_=np.meshgrid(np.linspace(0,1,16,endpoint=False),np.linspace(0,1,9)); c=fn(U,V_).reshape(-1,3); c=(c.min(0)+c.max(0))/2; o,m.cur=m.cur,'ko'; s0(lambda u,v:c+(fn(u,v)-c)*1.09,nu,nv,crossed,*((20,20),)+a[1:],**k); m.cur=o
        return r
    m.surf=surf; return m
def crossed(P,N,A,B):
    a=((A+.5)%1-.5)*2; l=(B-.5)*2; x=sin(a*pi)*cos(l*pi/2); y=sin(l*pi/2); d=np.minimum(np.abs(x-y),np.abs(x+y))/1.414; return over(mix('fffaf0','c8c0d8',smooth(.5,1.1,np.hypot(x,y-.1))),(cos(a*pi)>0)*edge(d-.15,.06)*edge(np.hypot(x,y)-.80,.06),rgb('2a1440'))
def whirl(k):      # a spiral; two pictures of it, half a turn apart, make it go round
    def f(P,N,A,B): a=((A+.5)%1-.5)*2; l=(B-.5)*2; x=sin(a*pi)*cos(l*pi/2); y=sin(l*pi/2); r=np.hypot(x,y); q=np.abs(((r*2.0-np.arctan2(y,x)/(2*pi)-k)%1)-.5)*2; return over(mix('fffaf0','d8e8a8',smooth(.3,1.,r)),(cos(a*pi)>0)*smooth(.40,.60,q)*edge(r-.9,.06),rgb('2a1440'))
    return f
def iseye(f): f.eye=1; return f
def carve(f,*B):
    """a surface pushed out (or in) round some points: (place, reach (a number or three), how far)"""
    def g(u,v):
        P=f(u,v); e=2e-3; u,v=np.asarray(u,float),np.asarray(v,float); n=norm(np.cross(f(u+e,v)-f(u-e,v),f(u,np.clip(v+e,0,1))-f(u,np.clip(v-e,0,1)))); d=0
        for c,r,k in B: q=(P-np.asarray(c,float))/np.asarray(r,float); d=d+k*np.exp(-(q*q).sum(-1))
        return P+n*np.asarray(d)[...,None]
    g.cap=getattr(f,'cap',False); return g
def egg(st,c=(0,0,0)):
    """a body from cross sections along z (or any path): (centre y, z, half width, up, down[, x])"""
    st=np.array([list(s)+[0]*(6-len(s)) for s in st],float); t=np.linspace(0,1,len(st)); F=[PchipInterpolator(t,st[:,i]) for i in range(6)]; c=np.array(c,float)
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); y,z,w,a,b,x=[g(v) for g in F]; s,k=sin(2*pi*u),cos(2*pi*u); return c+c+np.stack([x+w*s,y-np.where(k>0,b,a)*k,z],-1)
    f.cap=True; return f
def fur(a,hi=None,lo=None,nu=46,nv=9,k=1.,under=None,uy=-.5):
    """short soft hair: a gentle cloud of light and dark, thin strands, darker below"""
    a=rgb(a); hi=mix(a,(1,1,1),.30) if hi is None else rgb(hi); lo=mix(a,rgb('180c38'),.35) if lo is None else rgb(lo)
    def f(P,N,A,B):
        n=noise(P,7,3)*.6+noise(P,15,8)*.4; c=mix(a,lo,smooth(.52,.30,n)*.40*k); c=over(c,smooth(.52,.74,n)*.30*k,hi); c=over(c,strokes(A,B,nu,nv,.80,1)*.42*k,hi); c=over(c,strokes(A,B,nu,nv,.80,2)*.40*k,lo); d=smooth(uy+.35,uy-.35,N[...,1]); return over(c,d*(.45 if under is None else 1.),lo if under is None else rgb(under))
    return f
def skin(a,lo=None,k=1.):
    a=rgb(a); lo=mix(a,rgb('401030'),.32) if lo is None else rgb(lo); return lambda P,N,A,B:over(mix(a,lo,smooth(.55,.30,noise(P,9,4))*.25*k),smooth(.0,-.8,N[...,1])*.45,lo)
def patch(p,d,q,w=.012):
    """d(P,N,A,B) < 0: there the other paint"""
    return lambda P,N,A,B:over(p(P,N,A,B),edge(d(P,N,A,B),w),q(P,N,A,B) if callable(q) else rgb(q))
def wob(A,n,s=0,a=.02): return a*(kit.hash2(np.floor(A*n),0*np.floor(A*n),s)-.5)*2*np.abs(sin(A*n*pi))       # ragged border of two coats
def eye(look=(0,0),lid=None,iris='e8a820',size=.62,pup=.36,ang=0,slit=1.,white='ffffff',low=None):
    """painted on a ball whose front is u=0: iris with a dark ring and lighter below, pupil, two glints, lids with a lash line"""
    def f(P,N,A,B):
        a=((A+.5)%1-.5)*2; l=(B-.5)*2; x=sin(a*pi)*cos(l*pi/2)-look[0]; y=sin(l*pi/2)-look[1]; fr=(cos(a*pi)>0)*1.; r=np.hypot(x,y); c=mix(white,'d4ccc8',smooth(.60,1.15,np.hypot(x+look[0],y+look[1]-.1)))
        c=over(c,fr*edge(r-size,.05),mix(rgb(iris)*.35,iris,smooth(size,size*.72,r))); c=over(c,fr*edge(r-size*.80,.06)*smooth(.1,-.5,y)*.65,mix(iris,'ffffff',.55)); c=over(c,fr*edge(np.hypot(x/slit,y)-pup,.05),rgb('0a0612')); c=over(c,fr*edge(np.hypot(x+size*.34,y-size*.40)-size*.24,.05),rgb('ffffff')); c=over(c,fr*edge(np.hypot(x-size*.36,y+size*.40)-size*.11,.05)*.8,rgb('ffffff'))
        for q,s in((lid,1),(low,-1)):
            if q: h=s*(q[0]+ang*x-(y+look[1])); c=over(c,edge(h,.04),rgb(q[1])); c=over(c,edge(np.abs(h)-.022,.05)*.8,rgb(q[1])*.45)
        return c
    return iseye(f)
def whiskers(m,x,y,z,bone,n=3,l=.34,c='f4f4ff',w=.0055,dz=-.10):
    s=None
    for i in range(n): q=(i-(n-1)/2); s=m.surf(limb([(x,y-q*.035,z),(x+l*.55,y-q*.075+.02,z+dz*.3),(x+l,y-q*.12-.01,z+dz)],[w,w*.8,w*.3]),3,2,lambda P,N,A,B:np.broadcast_to(rgb(c),P.shape),(4,4),bones=bone,twin=True,share=s,fine=1)
def toes(m,x,y,z,w,h,l,bone,paint,n=3,claw=None,tex=(16,16),spread=.0,up=1.9):
    """a paw that grows out of the ankle: high at the heel, sloping down to a row of round toes with pads below"""
    X=[2*(i+.5)/n-1 for i in range(n)]
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; e=(v-.5)*pi; sx,sy,sz=cos(e)*sin(a),sin(e),cos(e)*cos(a); fr=smooth(-.1,.8,sz); t=np.max([np.sqrt(np.clip(1-((sx-q*.86)*n*.98)**2,0,1)) for q in X],0); k=1+fr*(.20*t-.16)*(np.abs(sx)<1.2); wd=1+(.10+spread)*fr-.08*smooth(.2,-1,sz); hi=np.where(sy>0,(up-(up-.92)*smooth(-.75,.55,sz)+.10*t*fr),np.minimum(.72/np.maximum(-sy,.72),1)); return np.stack([x+w*sx*wd*(1+(k-1)*.25),y+h*sy*hi,z+l*(sz*k-.06)],-1)
    def p(P,N,A,B):
        c=paint(P,N,A,B); q=(P[...,0]-x)/(w*(1.10+spread)); d=np.min([np.abs(q-(X[i]+X[i+1])/2*.88) for i in range(n-1)],0); g=smooth(.10,.0,d)*smooth(z+l*.18,z+l*.62,P[...,2])*smooth(y+h*1.15,y+h*.5,P[...,1]); c=over(c,g*.55,c*.42); u_=smooth(-.55,-.8,N[...,1]); pad=np.minimum(np.min([np.hypot(q-e*.86,((P[...,2]-z)/l-.62)*1.1)-.17 for e in X],0),ell(q,(P[...,2]-z)/l+.08,.50,.34)); return over(c,u_*edge(pad,.06),rgb('e890a0'))
    m.surf(f,14,8,p,tex,bones=bone,twin=True)
    if claw:
        s=None
        for q in X: s=m.surf(limb([(x+q*.90*w*(1+spread),y-h*.05,z+l*(.94-.16*q*q)),(x+q*.92*w*(1+spread),y-h*.22,z+l*(1.10-.16*q*q)),(x+q*.92*w*(1+spread),y-h*.62,z+l*(1.20-.16*q*q))],[w*.13,w*.10,.002]),6,2,skin(claw),(8,8),bones=bone,twin=True,share=s,fine=1)
def cupear(m,P,R,n,out,ins,bone,ref=(0,0,1),depth=.35,thick=.16,tex=(28,28),pw=2.,rows=5,root=None):
    """an ear with a hollow: the front is pressed in, the rim stays round"""
    L=limb(P,R,ref=ref,pw=pw); C=limb(P,[.0001]*len(R),ref=ref)
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); p=L(u,v); c=C(u,v); a=cos(2*pi*u); d=L(0*u,v)-c; n2=np.maximum((d*d).sum(-1),1e-12); k=smooth(.10,.62,a)*smooth(0,.14,v)*smooth(1,.84,v); return p-d*(((p-c)*d).sum(-1)/n2*k*(1+depth))[...,None]
    def pt(q,N,A,B): a=cos(2*pi*A); c=out(q,N,A,B); d=smooth(.16,.40,a)*smooth(.02,.08,B)*smooth(.985,.90,B); return over(c,d,ins(q,N,A,B))
    m.surf(f,n,rows,pt,tex,bones=bend(bone,root,rows) if root else bone,twin=True)
def bend(b,root,n):
    """the foot of an ear stays in the head; only what stands out of it bends: so no edge of it ever comes out, and none sinks in"""
    k=lambda i:float(smooth(root[1],root[2],i/n)); return [(root[0],b,k(i)) if 0<k(i)<1 else b if k(i)>=1 else root[0] for i in range(n+1)]
# ------------------------------------------------------------------ Shaggy
HC=V(0,1.04,.42); F0,F1,F2=rgb('211e48'),rgb('353264'),rgb('6866a8'); F3=rgb('8a8ad2'); PK,PK2=rgb('ff9cb0'),rgb('d05c80')
def pelt(A,B,nu,nv,s=0):
    """locks of fur that lie over one another like shingles, each darker at its root and light along its tip, with single hairs in them: about -1..1. They point to where B grows"""
    A,B=np.broadcast_arrays(np.asarray(A,float),np.asarray(B,float)); o=np.zeros(A.shape); nu=int(nu)
    for k in range(4):
        a=A*nu+k/4; cu=np.floor(a); x=(a-cu)*2-1; i=cu%nu; h=kit.hash2(i,0*i,s+7+k*31); b=B*nv*(.8+.4*h)+h*9+k*.31; row=np.floor(b); u=b-row; q=kit.hash2(i,row,s+k*31); r=kit.hash2(i,row,s+99+k*31); x=x-.42*(np.sin(u*2.2+q*6.3)-np.sin(q*6.3))
        w=1.12*np.clip(1-u**2.6,0,1)*np.clip(u*5,0,1)**.5; c=np.clip((w-np.abs(x))/.34,0,1); g=-.55+1.10*u**1.3-.30*np.abs(x)**2+(r*2-1)*.42; o=o*(1-c)+g*c
    return .72*o+.34*hair(A,B,nu*3.4,nv*1.5,s+3)
def black(P,N,A,B,nu=30,nv=7,k=1.,flow=1):
    """his coat: a deep clear blue-black, lighter on top, deeper below, in soft layered locks. flow: 1 the fur points to where v grows, -1 the other way"""
    y=N[...,1]; v=B if flow>0 else 1-B; f=(.62*pelt(A,v,max(6,nu*.45),nv*.55,11)+.80*pelt(A,v,nu,nv,1))*k; c=mix(mix(F1,F0,smooth(.10,-.75,y)),F2,.30*smooth(.35,1.,y)); return np.clip(mix(mix(c,F3,np.clip(f-.05,0,1)*.95),F0*.55,np.clip(-f,0,1)*.70),0,1)
def tuft(A,B,nu,nv,k,s=5,flow=-1): b=B if flow>0 else 1-B; return k*(hair(A,b,nu,nv,s)+.6*hair(A,b,nu*2.2,nv*1.6,s+1))      # where two coats meet the hairs of one lie over the other
def white(P,N,A,B,nu=26,nv=6,k=1.): y=N[...,1]; return over(mix(rgb('ffffff'),rgb('bfc4e6'),.85*smooth(.15,-.85,y)),strokes(A,B,nu,nv,.82,3)*.30*k,rgb('c8cdea'))
def headf(u,v):
    """round skull, wide cheeks, a short snout of two soft puffs with a bridge above, and no chin. The eyes lie in shallow hollows"""
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a); ax=np.abs(x); fr=smooth(0,.55,z); g=lambda q,w:np.exp(-(q/w)**2)
    wide=1+.135*g(y+.30,.34)-.05*smooth(.35,1,y); Z=.305-.035*smooth(-.1,.9,y)*(z>0); pf=g(ax-.150,.150)*g(y+.42,.170); br=g(x,.150)*g(y+.17,.23); cr=g(x,.045)*g(y+.42,.075)
    out=fr*(.160*np.maximum(pf,0)+.092*br*(1-.55*pf)-.022*cr-.020*g(ax-.50,.17)*g(y-.08,.24)+.014*g(ax-.40,.24)*g(y-.44,.14))
    return HC+np.stack([x*.405*wide+x/(ax+.05)*fr*.020*pf,y*(.338+.012*g(ax-.55,.3)*(y>0)),z*Z+out],-1)
def onhead(x,y,z=None):
    """the place on his head that lies in this direction (z: None = the front)"""
    x,y=np.asarray(x,float),np.asarray(y,float); z=np.sqrt(np.clip(1-x*x-y*y,0,1)) if z is None else np.asarray(z,float); l=np.sqrt(x*x+y*y+z*z); return headf(np.arctan2(x,z)/(2*pi),np.arcsin(np.clip(y/l,-1,1))/pi+.5)
def ruff(a0,a1,n,z,L,sink=.045,thick=.030,back=-.45):
    """fur of the cheek: one soft fringe that grows out of the head from below the ear to the jaw, swept down and back, longest in the middle, and ends in n points"""
    def f(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); s=1-np.abs(2*u-1); k=np.where(u<.5,1.,-1.)*np.minimum(1,np.minimum(s,1-s)*2*n); w=s*n; pk=1-np.abs(2*(w-np.floor(np.clip(w,0,n-1e-6)))-1); ln=L*np.sin(pi*np.clip(.03+.90*s,0,1))**.75
        th=np.radians(a0+(a1-a0)*(s+.075*v*v*np.clip(pk,0,1))); x,y=np.cos(th),np.sin(th); p=onhead(x,y,z+0*s); d=norm(np.stack([x,y-.40,back+0*s],-1)); o=norm(np.cross(np.stack([y,-x,0*x],-1),d)); o=o*np.sign(o[...,2:]); g=-sink+(sink+ln*(.12+.88*np.clip(pk,0,1)**1.25))*v
        return p+d*g[...,None]+o*(k*thick*(1-v**1.5))[...,None]
    return f
def headpaint(P,N,A,B):
    q=P-HC; x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]; c=black(P,N,A,B,46,5.5,1,-1); w=white(P,N,A,B,k=.6); e=tuft(A,B,70,7,.0085)
    blaze=.034*np.sqrt(np.clip((.215-y)/.215,0,1))+.100*smooth(.050,-.11,y); d1=np.maximum(x-blaze+e*.45,np.maximum(y-.215+e,.05-z)); chin=y+.150-.12*smooth(.14,.31,x)+e*1.2; d2=np.maximum(np.maximum(chin,x-.345+.25*np.maximum(0,-y-.2)+2.2*np.maximum(0,y+.20)**1.5),-.02-z); c=over(c,edge(np.minimum(d1,d2),.011),w)
    ink=rgb('2a1838'); ln=np.abs(y+.176+.30*np.maximum(0,.045-x)-1.35*np.maximum(0,x-.055)**1.35); c=over(c,edge(ln-.0085,.006)*(z>.2)*edge(x-.128,.014),ink); c=over(c,edge(x-.0075,.005)*(z>.2)*edge(np.abs(y+.145)-.034,.006),ink); c=over(c,smooth(.035,.0,np.hypot((x-.150)*1.0,y+.105))*(z>.1)*.0,PK)
    for dx,dy in((.100,-.118),(.128,-.130),(.104,-.146)): c=over(c,edge(np.hypot(x-dx,y-dy)-.0058,.006)*(z>.1)*.55,rgb('8c8ab4'))
    return c
def eyepaint(state):
    """large clear eyes: a bright ring of green that grows lighter below, a big dark pupil, two lights. A dark rim, but never lashes"""
    def f(P,N,A,B):
        c=headpaint(P,N,A,B); a=A*360; l=(B-.5)*180; ex=(a-31)/16.6; ey=(l-4.5)/21.2; ex=ex-.12*ey; r=np.hypot(ex,ey); lash=rgb('0e0a1c'); w=.045
        if state in('open','half'):
            c=over(c,edge(r-1.03,w),lash); i=edge(r-.885,w); g=mix('5cb01c','dcff58',smooth(.62,-.72,ey)); g=over(g,smooth(.66,.90,r)*.70,rgb('2c6410')); rd=np.hypot(ex/.52,ey/.70); g=over(g,smooth(1.6,1.0,rd)*.40,rgb('fff06c')); g=over(g,edge(np.abs(np.hypot(ex,ey+.02)-.70)-.05,.12)*smooth(-.05,-.5,ey)*.55,rgb('f8ffb0')); c=over(c,i,g); c=over(c,i*smooth(.35,.90,ey)*.45,rgb('16340a'))
            c=over(c,edge(rd-1,w*1.6),rgb('08040e')); c=over(c,smooth(.30,.0,np.hypot(ex-.04,(ey+.44)*1.2))*.35,rgb('4c3c94')); c=over(c,edge(np.hypot((ex+.25)/.30,(ey-.35)/.27)-1,w*2.8),rgb('ffffff')); c=over(c,edge(np.hypot((ex-.27)/.135,(ey+.33)/.145)-1,w*5),rgb('ffffff'))
            if state=='half': h=ey-.02-.12*ex; c=over(c,edge(r-1.10,w)*edge(-h,w),black(P,N,A,B,46,5.5,1,-1)); c=over(c,edge(r-1.06,w)*edge(np.abs(h)-.09,w),lash)
        elif state=='shut': c=over(c,edge(np.abs(ey+.30-.42*ex*ex)-.11,w)*edge(np.abs(ex)-1,w),rgb('c0c4ec'))
        elif state=='happy': c=over(c,edge(np.abs(ey-.30+.62*ex*ex)-.13,w)*edge(np.abs(ex)-1,w),rgb('e4ff78'))
        elif state[:5]=='dizzy':      # a spiral on white: two pictures of it, half a turn apart, make it go round
            c=over(c,edge(r-1.03,w),lash); i=edge(r-.90,w); th=np.arctan2(ey,ex)/(2*pi)+(.5 if state[-1]=='2' else 0); k=np.abs(((r*2.1-th)%1)-.5)*2; c=over(c,i,mix(rgb('ffffff'),rgb('d8f0a0'),smooth(.3,.9,r))); c=over(c,i*smooth(.38,.62,k),rgb('2c2464'))
        elif state=='cross': d=np.minimum(np.abs(ex-ey),np.abs(ex+ey))/1.414; c=over(c,edge(d-.15,w)*edge(r-.92,w),rgb('f4f4ff'))
        else: c=over(c,edge(np.abs(np.abs(ey)-.42*(1.0-ex)*.9)-.12,w)*edge(np.abs(ex)-.95,w),rgb('f4f4ff'))
        return c
    return f
@functools.lru_cache(None)
def dsmoves():
    class R(kit.Model): pass
    L=[]; o=kit.Model.anim; kit.Model.anim=lambda s,n,k,f,loop=True:L.append((n,k,f,loop))
    try: a=kit.Atlas(8,8); a.dry=1; m=shaggy.cat(a)
    finally: kit.Model.anim=o
    return m.J,L
@functools.lru_cache(None)
def catrig():
    J,L=dsmoves(); a=kit.Atlas(8,8); a.dry=1; m=kit.Model(a,{**J,**moves.PAW}); m.anims=[]; moves.moves(m,L); return m.J,m.anims,m.rate
def cat(at):
    """Shaggy: big head, big eyes, small round body, big white paws"""
    J_,A_,r_=catrig(); m=kit.Model(at,J_); m.anims=A_; m.rate=r_; m.ss=int(os.environ.get("CATSS",4)); T=[(0,.63,-.48),(0,.67,-.68),(0,.80,-.83),(0,1.0,-.87),(0,1.20,-.80)]; bk=lambda nu,nv:(lambda P,N,A,B:black(P,N,A,B,nu,nv)); wt=lambda nu,nv:(lambda P,N,A,B:white(P,N,A,B,nu,nv))
    def body(P,N,A,B):
        c=black(P,N,A,B,34,8,1,-1); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; an=np.arctan2(P[...,0],np.maximum(z-.05,.01)); tip=np.abs(((an/(2*pi)*13+.5)%1)-.5)*2; bib=np.maximum(np.maximum(x-(.10+.62*np.maximum(0,z-.10)),.505+.050*tip+.70*np.maximum(0,x-.03)-y),.06-z)+tuft(A,B,60,10,.010); bib=np.maximum(bib,(N[...,1]-.55)*.1); bel=np.maximum(np.maximum((N[...,1]+.30)*.16,x-.185+.10*np.clip(-z-.18,0,1)),-.40-z)+tuft(A,B,60,10,.012); bib=np.minimum(np.minimum(bib,bel),np.maximum(np.maximum(x-.15,.02-z),np.maximum(y-.60,(N[...,1]-.2)*.1))); return over(c,edge(bib,.012),white(P,N,A,B))
    torso=egg([(.590,-.575,.012,.012,.012),(.605,-.555,.095,.085,.09),(.605,-.46,.182,.145,.165),(.590,-.32,.228,.185,.220),(.580,-.14,.220,.185,.205),(.585,.04,.224,.185,.215),(.605,.18,.230,.190,.230),(.650,.29,.212,.180,.215),(.735,.36,.190,.165,.175),(.87,.39,.158,.14,.145),(.97,.40,.09,.09,.09)])
    m.surf(carve(torso,((.0,.82,.12),(.12,.10,.12),.016),((.17,.62,.22),(.09,.14,.10),.016),((-.17,.62,.22),(.09,.14,.10),.016),((.0,.60,.42),(.17,.13,.13),.042),((.0,.74,.44),(.13,.12,.12),.030)),14,14,body,(64,88),bones=['hip']*7+['root']*2+['chest']*5+['head'])
    m.surf(headf,22,17,headpaint,(112,96),bones='head')
    m.surf(ruff(4,-60,4,.08,.096),32,4,lambda P,N,A,B:black(P,N,1-np.abs(2*A-1),B,22,1.6),(96,24),bones='head',sym=False,twin=True,fine=1)      # soft fur on each cheek
    cupear(m,[(.205,1.20,.395),(.234,1.33,.400),(.266,1.445,.390),(.292,1.545,.370)],[(.168,.088),(.136,.074),(.082,.050),(.010,.010)],9,bk(16,4),lambda P,N,A,B:over(mix(PK2,PK,smooth(.10,.60,B)),strokes(A,B,30,2,.74,3)*edge(B-.42,.2)*.8,rgb('fff4fa')),'earL',ref=(-.20,0,1),tex=(36,40),rows=10,root=('head',.22,.85),pw=2.3)
    n0=onhead(0,-.205); nz=n0+V(0,.004,.010)
    def nose(u,v):      # broad above, pointed below
        P=ball((0,0,0),(1,1,1))(u,v); x,y,z=P[...,0],P[...,1],P[...,2]; return nz+np.stack([x*.056*(1+.30*y-.10*y*y),y*.036-.006*(1-x*x),z*.034],-1)
    m.surf(nose,12,8,lambda P,N,A,B:over(over(mix(PK,PK2,smooth(.35,-.7,N[...,1])),edge(np.hypot(P[...,0]*.8,P[...,1]-nz[1]-.016)-.012,.012)*.75,rgb('fff0f4')),edge(ell(np.abs(P[...,0])-.027,P[...,1]-nz[1]+.010,.010,.007),.005),rgb('8c2c54')),(20,16),bones='head',sym=False,fine=1)
    sock=lambda h:(lambda P,N,A,B:over(black(P,N,A,B,18,5.5),edge(P[...,1]-h-wob(A,12,6,.018)-tuft(A,B,34,6,.012,flow=1),.012),white(P,N,A,B,14,4)))
    fl=limb([(.115,.62,.20),(.142,.50,.225),(.156,.38,.235),(.163,.25,.245),(.167,.14,.258),(.168,.055,.268)],[(.095,.135),(.102,.124),(.086,.096),(.073,.077),(.068,.072),(.074,.076)]); m.surf(fl,10,8,sock(.165),(36,60),bones=['chest',('chest','fuL',.7),'fuL','fuL',('fuL','fdL',.5),'fdL','fdL',('fdL','fpL',.5),'fpL'],twin=True)
    toes(m,.170,.070,.292,.100,.078,.128,'fpL',lambda P,N,A,B:white(P,N,A,B,k=0),3,tex=(36,28))
    hl=limb([(.105,.66,-.27),(.148,.52,-.255),(.178,.38,-.270),(.187,.27,-.330),(.186,.185,-.378),(.184,.11,-.372),(.182,.055,-.345)],[(.085,.160),(.116,.196),(.108,.158),(.076,.098),(.059,.069),(.058,.064),(.070,.074)]); m.surf(carve(hl,((.185,.21,-.45),(.05,.05,.05),.010)),10,9,sock(.150),(36,64),bones=['hip',('hip','huL',.6),'huL','huL','huL',('huL','hdL',.35),('huL','hdL',.8),'hdL',('hdL','hpL',.6),'hpL'],twin=True)
    toes(m,.184,.068,-.278,.100,.075,.142,'hpL',lambda P,N,A,B:white(P,N,A,B,k=0),3,tex=(36,28))
    tl=limb([(0,.61,-.42)]+T+[(0,1.375,-.660)],[.076,.082,.092,.106,.116,.108,.006],ref=(1,0,0)); m.surf(tl,10,14,lambda P,N,A,B:over(black(P,N,A,B,20,10),edge(.865+wob(A,12,3,.030)+tuft(A,B,36,12,.012,flow=1)-B,.010),white(P,N,A,B,14,8)),(40,72),bones=['t1']*5+['t2']*3+['t3']*3+['t4']*4)
    def eyes(e,tx):
        m.cur=e
        def g(u,v): p=headf(u,v); d=p-HC; q=np.exp(-((np.asarray(u,float)*360-31)/14)**2-(((np.asarray(v,float)-.5)*180-4.5)/18)**2); return HC+d*(1.007+.048*q)[...,None]
        m.surf(g,7,7,eyepaint(e),(tx,tx),bones='head',sym=False,twin=True,cols=np.linspace(.034,.140,8),rows=np.linspace(.398,.660,8))
    for e in shaggy.EYES: eyes(e,64 if e in('open','half') else 44)
    m.cur='whisk'; w0=onhead(.24,-.41); whiskers(m,w0[0]-.012,w0[1],w0[2]-.012,'head',l=.36,w=.0085)
    for e in('dizzy','dizzy2','cross'): eyes(e,44 if e=='cross' else 40)
    m.cur='tongue'; q=[onhead(x,y)+norm(onhead(x,y)-HC)*o for x,y,o in((.06,-.50,-.030),(.12,-.53,.006),(.24,-.575,.020),(.36,-.60,.016),(.44,-.605,.006))]      # knocked out, it lolls over his cheek
    m.surf(limb(q,[(.030,.010),(.036,.013),(.042,.014),(.038,.012),(.012,.006)],ref=(0,1,0)),8,8,lambda P,N,A,B:over(mix(rgb('ff8ca4'),rgb('d8506c'),smooth(.35,0,B)),edge(np.abs(((A+.25)%.5)-.25)*2-.05,.05)*.5*smooth(.9,.6,B),rgb('c84868')),(24,24),bones='head',sym=False,fine=1)
    m.cur='main'; return m      # by themselves: from afar they are thinner than a dot, and only flicker
def mouse(at):
    m=start(at,foes.mouse); S_=lambda t,p=0:sin(2*pi*(t+p)); C_=lambda t,p=0:cos(2*pi*(t+p)); i=[a[0] for a in m.anims].index('walk'); m.anims=list(m.anims)
    m.anim('walk',12,lambda t:{'':((0,0,4*S_(t)),(0,.03*abs(S_(t)),0)),**{n:((-30*S_(t,p),0,0),(0,.05*max(0,C_(t,p)),.08*S_(t,p)+(.02 if n[0]=='f' else -.03))) for n,p in(('fL',0),('fR',.5),('hL',.5),('hR',0))},'head':(5*S_(2*t),0,0),'earL':(8*S_(2*t),0,0),'earR':(8*S_(2*t),0,0),'t1':(0,24*S_(t),0),'t2':(0,30*S_(t,-.15),0)}); m.anims[i]=m.anims.pop(); G=fur('a094b0','d4c8dc','6c607e'); bel=lambda P,N,A,B:P[...,1]-.235-.30*np.maximum(0,P[...,2]-.30)+wob(A,40,2,.012); C_=patch(G,bel,fur('f0e4ea','ffffff','c4b0c4'),.02)
    bd=egg([(.30,-.50,.02,.02,.02),(.31,-.47,.12,.12,.11),(.33,-.36,.235,.215,.18),(.36,-.18,.265,.245,.215),(.355,.0,.235,.235,.20),(.345,.14,.195,.195,.175),(.35,.26,.16,.16,.15)]); m.surf(carve(bd,((.24,.24,-.20),(.10,.15,.16),.045),((-.24,.24,-.20),(.10,.15,.16),.045),((.2,.25,.13),(.08,.12,.09),.02),((-.2,.25,.13),(.08,.12,.09),.02)),14,10,C_,(48,48),bones='body')
    hd_=egg([(.36,.12,.05,.05,.05),(.37,.16,.16,.15,.14),(.39,.26,.205,.195,.165),(.375,.38,.170,.160,.140),(.335,.49,.105,.095,.090),(.315,.565,.068,.058,.055),(.310,.60,.02,.02,.02)]); m.surf(carve(hd_,((.14,.32,.36),(.09,.08,.09),.026),((-.14,.32,.36),(.09,.08,.09),.026),((0,.46,.33),(.05,.08,.12),-.006),((.0,.245,.50),(.05,.03,.06),.012)),14,10,patch(C_,lambda P,N,A,B:np.maximum(np.abs(P[...,1]-.268-.5*np.abs(P[...,0]))-.006,np.maximum(np.abs(P[...,0])-.07,.47-P[...,2])),'40243c',.006),(48,48),bones='head')
    m.surf(ball((0,.322,.605),(.044,.036,.034)),9,6,skin('f07898'),(12,12),bones='head'); m.surf(limb([(.018,.262,.545),(.018,.215,.553)],[(.018,.010),(.016,.007)],ref=(0,0,1),pw=4),6,1,skin('fff8e4','e0c890'),(8,8),bones='head',twin=True)
    cupear(m,[(.115,.50,.225),(.150,.565,.215),(.195,.665,.205),(.235,.775,.195),(.255,.835,.188),(.262,.855,.185)],[(.060,.050),(.120,.055),(.165,.055),(.140,.048),(.075,.036),(.01,.01)],12,G,skin('f4a4b8','c86888'),'earL',ref=(.35,0,1),depth=.30,tex=(40,36),rows=8,root=('head',.12,.62))
    m.surf(ball((.112,.445,.375),(.052,.070,.044),ref=(.62,.12,1)),10,7,eye((.05,.10),size=.80,pup=.60,iris='54283c'),(28,28),bones='head',twin=True,sym=False); whiskers(m,.075,.315,.52,'head',3,.24)
    for b,z in(('fL',.18),('hL',-.22)):
        m.surf(limb([(.165,.26,z-.01),(.180,.17,z),(.178,.09,z+.01),(.176,.045,z+.03)],[(.07 if b=='fL' else .095,.08 if b=='fL' else .13),(.058,.066),.040,.036]),8,4,patch(G,lambda P,N,A,B:P[...,1]-.075,skin('f4a0b4','c06080'),.03),(16,20),bones=['body',b,b,b,b],twin=True); toes(m,.178,.038,z+.065,.060,.036,.085,b,skin('f4a0b4','c06080'),4,'f8e8e0',(16,16),.10)
    m.surf(limb([(0,.30,-.44),(0,.25,-.60),(0,.24,-.78),(0,.34,-.94),(0,.48,-.98)],[.050,.040,.032,.024,.005],ref=(1,0,0)),8,10,lambda P,N,A,B:over(skin('f0a0b0','c06880')(P,N,A,B),edge(np.abs((B*26)%1-.5)-.12,.1)*.35,rgb('b05878')),(16,56),bones=['t1']*4+['t2']*7); return m
def plume(a,b,c,rows=9,cols=22):
    """feathers that lie over each other like tiles, each with a dark rim and a light quill"""
    a,b,c=rgb(a),rgb(b),rgb(c)
    def f(P,N,A,B):
        y=(1-B)*rows; r=np.floor(y); t=y-r; x=A*cols+(r%2)*.5; q=np.floor(x); s=(x-q)*2-1; k=kit.hash2(q,r,3); lim=1-s*s*.55; o=mix(a,b,(1-t)*.10+k*.22); o=over(o,edge(np.abs(s)-.05,.05)*.35*(t<lim),b); o=over(o,smooth(lim-.30,lim-.02,t)*.42,c); return over(o,(t>lim)*1.,mix(a,c,.22))
    return f
def crow(at):
    m=start(at,foes.crow); U=plume('2c3490','5468d4','15164c'); D=rgb('1a1a54')
    bd=egg([(.47,-.42,.02,.02,.02),(.47,-.38,.09,.07,.07),(.465,-.24,.165,.13,.14),(.455,-.06,.205,.175,.185),(.47,.10,.195,.180,.180),(.53,.22,.150,.150,.145),(.60,.28,.12,.12,.12)]); m.surf(carve(bd,((0,.36,.12),(.14,.10,.12),.022)),14,10,patch(U,lambda P,N,A,B:np.maximum(P[...,1]-.42-.25*P[...,2],-P[...,2]-.12)+.03,plume('4858b8','7c90e8','2c3490',9,20),.05),(48,48),bones='body')
    def hh(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a); return np.stack([x*.182*(1-.18*np.clip(z,0,1)),.645+y*(.175+.02*np.clip(-z,0,1)),.33+z*np.where(z>0,.205,.20)+.02*np.exp(-(x/.4)**2-(y/.4)**2)*(z>0)],-1)
    m.surf(hh,14,10,plume('2c3490','5468d4','15164c',9,18),(40,40),bones='head')
    s=None
    for i,(x,h,b) in enumerate(((0,.17,-.11),(.03,.14,-.14),(-.03,.14,-.14),(0,.12,-.17))): s=m.surf(limb([(x*.6,.79-.02*i,.32-.05*i),(x,.86-.02*i,.27-.05*i),(x*1.6,.80+h-.03*i,.32+b-.06*i)],[(.035,.022),(.03,.018),.003],ref=(0,0,1)),6,3,lambda P,N,A,B:mix('2c3490','6c80e8',B),(8,16),bones='head',share=s)
    BK=lambda P,N,A,B:over(over(mix('f8a41c','ffd060',smooth(-.1,.8,N[...,1])),smooth(-.2,-.8,N[...,1])*.6,rgb('c05c10')),edge(np.hypot(P[...,0]*np.sign(P[...,0])-.034,P[...,1]-.655)-.010,.008)*edge(P[...,2]-.60,.02),rgb('6c3008'))
    m.surf(limb([(0,.625,.47),(0,.645,.56),(0,.635,.66),(0,.585,.755),(0,.555,.775)],[(.090,.062),(.070,.052),(.050,.040),(.022,.018),.003],ref=(0,1,0),pw=2.2),10,8,BK,(28,28),bones='head'); m.surf(limb([(0,.570,.47),(0,.560,.58),(0,.560,.69)],[(.075,.030),(.052,.024),.005],ref=(0,1,0)),9,4,lambda P,N,A,B:over(BK(P,N,A,B)*.88,smooth(.3,.7,N[...,1]),rgb('b03048')),(20,16),bones='jaw')
    m.surf(ball((.102,.690,.440),(.056,.070,.050),ref=(.66,.05,1)),10,7,eye((.05,-.05),(.40,'1c1c5c'),'f0b020',.58,.34,.42),(28,28),bones='head',twin=True,sym=False)
    # wings: one thick shaped blade of small feathers, long rounded ones fan out from under it
    A0=V(.09,.56,.08); LE=[V(.09,.56,.10),V(.30,.625,.17),V(.54,.625,.15),V(.76,.60,.06),V(.90,.575,-.04)]; CH=[.30,.34,.32,.24,.10]; md=[p-V(0,.012,c/2) for p,c in zip(LE,CH)]; cov=plume('2c3490','5468d4','15164c',12,11)
    m.surf(limb(md,[(c/2,h) for c,h in zip(CH,(.060,.058,.046,.032,.014))],ref=(0,1,0)),14,9,lambda P,N,A,B:over(over(np.broadcast_to(rgb('2c3490'),P.shape),(lambda s,r_:(lambda f_:smooth(.55,1,f_)*.45)((s*5.)%1))(np.abs(((A+.25)%1)-.5)*2,0),rgb('14164c')),smooth(.3,.9,np.abs(sin(B*26+np.floor((np.abs(((A+.25)%1)-.5)*2)*5)*1.6)))*.35,rgb('5c70dc')),(56,56),bones=['wL']*4+['vL']*6,twin=True,sym=False); S_=None
    for i in range(12):
        t=i/11; k=t*3.72; n_=int(min(k,3)); w_=k-n_; p=LE[n_]*(1-w_)+LE[n_+1]*w_-V(0,.020+.006*(i%2),.42*(CH[n_]*(1-w_)+CH[n_+1]*w_)); L=.26+.18*smooth(.25,.8,t); an=np.radians(3+70*t**1.7); d=V(sin(an),-.03,-cos(an)); w=.062-.014*t; q=lambda P,N,A,B:over(over(mix('20247c','3c4cb8',.35+.5*np.abs(cos(2*pi*A))),smooth(.55,1,B)*.7,rgb('12123c')),edge(np.abs(sin(2*pi*A))-.10,.10)*smooth(1,.6,B)*.45,rgb('8494ec')); S_=m.surf(limb([p,p+d*L*.45+V(0,.010,0),p+d*L*.82+V(0,.004,0),p+d*L-V(0,.008,0)],[(w,.012),(w*1.12,.011),(w*.86,.007),(w*.12,.002)],ref=(0,1,0),cap=False),8,6,q,(20,36),bones='wL' if t<.50 else 'vL',twin=True,sym=False,share=S_,fine=1)
    s=None
    for i,(a,l) in enumerate(((0,.42),(9,.40),(-9,.40),(19,.35),(-19,.35))): r=np.radians(a); d=V(sin(r),-.03-.012*abs(i),-cos(r)); p=V(sin(r)*.05,.47-.006*i,-.34); s=m.surf(limb([p,p+d*l*.5,p+d*l],[(.045,.014),(.052,.010),(.030,.003)],ref=(0,1,0)),6,3,lambda P,N,A,B:over(mix('1c2070','4456c4',.3+.4*(1-B)),edge(np.abs(sin(2*pi*A))-.14,.08)*.4,rgb('7c90e8')),(16,28),bones='tail',share=s,sym=False,fine=1)
    m.surf(limb([(.085,.33,-.01),(.092,.25,.01),(.10,.17,.02)],[(.052,.06),(.036,.04),.020]),8,3,U,(16,16),bones='body',twin=True); m.surf(limb([(.10,.20,.02),(.10,.12,.04)],[.016,.015]),6,1,skin('f8a020','b05c10'),(8,8),bones='body',twin=True); s=None
    for dx,dz in((0,.13),(.055,.10),(-.055,.10),(0,-.07)): s=m.surf(limb([(.10,.118,.04),(.10+dx*.6,.110,.04+dz*.6),(.10+dx,.075,.04+dz)],[.016,.014,.003]),5,2,skin('f8a020','b05c10'),(8,8),bones='body',twin=True,share=s,fine=1)
    return m
def bays(f,a1,a2,cx,top=.262):
    """the robot's round body with a well for each wheel and an open bay in front for the brush: columns stand at the edges, the wall goes in there"""
    q=np.array([0,a1*.5,a1,a1+.02,a2,a2+.02,(a2+pi/2)/2,pi/2]); ang=np.concatenate([pi/2-q[::-1]][:1]+[pi/2+q[1:],3*pi/2-q[::-1][1:],3*pi/2+q[1:]])/(2*pi); n=len(ang)-1; k=np.linspace(0,1,n+1)
    def g(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); w=np.floor(u); P=np.array(f(np.interp(u-w,k,ang),v)); x,y,z=P[...,0],P[...,1],P[...,2]; c=np.abs(z)<WZ+.004; P[...,0]=np.where(c&(y<top)&(np.abs(x)>cx),np.sign(x)*cx,x); P[...,2]=np.where((np.abs(x)<BX+.004)&(z>0)&(y<.212),np.minimum(z,.285),P[...,2]); return P
    g.n=n; return g
WZ,BX=.160,.330
def under(f,x,z):
    """the underside of a surface at (x, z): its height there"""
    u,v=np.meshgrid(np.linspace(0,1,241),np.linspace(0,.6,241)); P=f(u,v).reshape(-1,3); d=np.hypot(P[:,0]-x,P[:,2]-z); q=P[d<max(.010,d.min()+.004)]; return float(q[:,1].min())
def robo(at):
    """the cleaning robot: a proper machine with bumper, seam, vents, buttons and a brush of bristles"""
    m=start(at,foes.robo); of=lambda r:(np.arcsin(WZ/r),np.arccos(BX/r)); met=lambda c,hi='ffffff':(lambda P,N,A,B:over(mix(c,rgb(c)*.55,smooth(.1,-.6,N[...,1])),smooth(.55,.95,N[...,1])*.25,rgb(hi)))
    def shell(P,N,A,B):
        c=met('e23240','ff9c98')(P,N,A,B); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; c=over(c,edge(np.abs(y-.225)-.012,.008),rgb('4c0c1c')); v=np.maximum(np.maximum(np.abs(y-.365)-.080,x-.30),.10-z); c=over(c,edge(v-.014,.008),rgb('d8dcec')); c=over(c,edge(v,.008),mix('100c1c','2c3450',smooth(.30,.45,y))); e=np.maximum(ell(x-.13,y-.362,.070,.052),y-.385-.35*x+.028); c=over(c,edge(e-.014,.02)*edge(v,.01)*.5,rgb('ff8c18')); c=over(c,edge(e,.008),mix('ff9c10','fff080',smooth(.33,.40,y))); c=over(c,edge(np.maximum(np.maximum(np.abs(y-.34)-.07,x-.16),z+.22),.008)*(np.abs(((y*28)%1)-.5)<.26),rgb('3c0814')); return over(c,edge(np.abs(np.abs(P[...,0])-.215)-.016,.008)*(y>.455)*(z<.30),rgb('fff0e0'))
    sh_=bays(lathe([(.0005,.075),(.39,.075),(.405,.10),(.412,.14),(.415,.205),(.415,.215),(.411,.258),(.400,.268),(.380,.285)]),*of(.408),.330); m.surf(lathe([(.412,.254),(.4095,.275),(.402,.305),(.390,.338),(.375,.370),(.352,.406),(.325,.440),(.297,.469),(.265,.495),(.195,.530),(.09,.548),(.01,.55)]),24,11,shell,(96,56),bones='body'); m.surf(sh_,sh_.n,8,lambda P,N,A,B:over(shell(P,N,A,B),np.maximum((np.abs(P[...,2])<WZ+.008)&(np.abs(P[...,0])<.40)&(np.abs(P[...,0])>.31)&(P[...,1]<.2625),(P[...,2]>0)&(np.abs(P[...,0])<BX+.004)&(P[...,1]<.214))*.92,rgb('20202c')),(80,32),bones='body')
    bm=bays(lathe([(.395,.095),(.452,.105),(.470,.135),(.470,.175),(.452,.200),(.395,.208)]),*of(.462),.322); bm_=bm; bm=lambda u,v:(lambda P:P-np.where((np.abs(P[...,0])<BX+.004)&(P[...,2]>0),1,0)[...,None]*np.array([0,0,.012]))(bm_(u,v)); m.surf(bm,bm_.n,5,lambda P,N,A,B:over(met('8c96b8','ffffff')(P,N,A,B),edge(np.abs(B-.5)-.10,.05),rgb('3c4258')),(64,16),bones='body')
    m.surf(lathe([(.180,.525),(.180,.575),(.165,.605),(.130,.622),(.125,.606),(.095,.606),(.085,.632),(.01,.640)]),14,7,lambda P,N,A,B:over(met('a8b0cc','ffffff')(P,N,A,B),edge(np.hypot(P[...,0],P[...,2])-.088,.006),mix('38d8a0','c8ffe8',smooth(.60,.64,P[...,1]))),(40,24),bones='body')
    m.surf(lathe([(.004,-.025),(.035,-.012),(.035,.03),(.022,.05),(.013,.06),(.011,.33),(.01,.34)],c=(-.18,.505,-.14)),8,5,met('5c6484','c8d0e8'),(8,24),bones='ant'); m.surf(ball((-.18,.875,-.14),.055),10,7,lambda P,N,A,B:over(mix('ffc428','ff7c10',smooth(.2,-.7,N[...,1])),edge(np.hypot(P[...,0]+.20,P[...,1]-.90)-.012,.012),rgb('fffce0')),(16,16),bones='ant')
    wl=lambda P,N,A,B:(lambda r,a:over(over(over(mix('2c2c38','484858',(np.abs(((a*20)%1)-.5)<.25)*(r>.098)),edge(r-.080,.006),rgb('c8cee0')),edge(r-.062,.006)*(np.abs(((a*5)%1)-.5)>.22),rgb('4c5468')),edge(r-.024,.006),rgb('f0f4ff')))(np.hypot(P[...,1]-.12,P[...,2]),np.arctan2(P[...,2],P[...,1]-.12)/(2*pi)+.5)
    m.surf(moved(lathe([(.01,-.055),(.09,-.055),(.112,-.042),(.119,0),(.112,.042),(.09,.052),(.076,.042),(.01,.047)]),rot(0,0,-90),(.420,.12,0)),16,7,wl,(48,48),bones='wL',twin=True,sym=False)
    m.surf(moved(lathe([(.014,-.332),(.016,-.30),(.040,-.298),(.040,.298),(.016,.30),(.014,.332)]),rot(0,0,90),(0,.10,.40)),8,5,skin('f09020','a04c10'),(16,32),bones='br'); s=None
    for i in range(6):
        def br(u,v,i=i): v=np.asarray(v,float); a=i*pi/3+v*pi*.9; return np.stack(np.broadcast_arrays(-.28+.56*v,.10+cos(a)*(.034+.060*np.asarray(u)),.40+sin(a)*(.034+.060*np.asarray(u))),-1)
        k=lambda P,N,A,B:over(mix('ffd048','f0a028',A),(np.abs(((B*40)%1)-.5)<.12)*.6,rgb('a85c10')); s=m.surf(br,1,8,k,(8,48),bones='br',sym=False,share=s,fine=1); m.surf(br,1,8,None,(8,48),bones='br',sym=False,share=s,flip=True,fine=1)
    def visor(u,v): y=.283+.162*np.asarray(v,float); r=np.interp(y,[.275,.305,.338,.370,.406,.440,.469],[.4095,.402,.390,.375,.352,.325,.297])+.006; q=(np.asarray(u,float)-.5)*2*np.arcsin(.31/.39); return np.stack(np.broadcast_arrays(r*sin(q),y,r*cos(q)),-1)
    def off(P,N,A,B): x,y=np.abs(P[...,0])-.13,P[...,1]-.362; d=np.minimum(np.abs(x-y),np.abs(x+y))/1.414; return over(over(rgb('140f22')+0*P,edge(d-.030,.03)*edge(np.hypot(x,y)-.070,.02)*.5,rgb('c83018')),edge(d-.014,.008)*edge(np.hypot(x,y)-.060,.008),rgb('ffb040'))
    m.cur='ko'; m.surf(visor,12,4,off,(64,20),bones='body',sym=False); m.cur='main'
    return m
def spider(at):
    m=start(at,foes.spider); U=fur('6c3488','b070cc','341a50',50,10); st=patch(U,lambda P,N,A,B:np.maximum(np.abs(P[...,0])-.030-.105*np.abs(((P[...,2]+.62)*4.4)%1-.5),.52-P[...,1]),fur('ffbc30','ffe070','d87c10'),.014)
    ce=egg([(.42,-.12,.02,.02,.02),(.425,-.08,.13,.11,.12),(.425,.06,.205,.160,.165),(.43,.20,.200,.170,.155),(.42,.30,.140,.130,.115),(.41,.345,.03,.03,.03)]); m.surf(carve(ce,((0,.57,-.02),(.05,.08,.08),-.012),((.11,.52,.24),(.08,.06,.09),.025),((-.11,.52,.24),(.08,.06,.09),.025)),14,10,U,(48,40),bones='body')
    ab=egg([(.42,-.655,.012,.012,.012),(.44,-.62,.09,.08,.08),(.49,-.52,.215,.195,.18),(.525,-.38,.290,.255,.235),(.51,-.24,.255,.215,.21),(.47,-.13,.11,.10,.10),(.45,-.10,.03,.03,.03)]); m.surf(ab,16,12,st,(56,64),bones='ab')
    m.surf(ball((.088,.475,.300),(.070,.085,.052),ref=(.34,.10,1)),10,7,eye((-.02,-.05),(.42,'4c2468'),'f04848',.62,.32,.42),(28,28),bones='body',twin=True,sym=False); m.surf(ball((.158,.545,.235),(.034,.036,.028),ref=(.6,.4,1)),7,5,eye(size=.8,pup=.5,iris='f04848'),(12,12),bones='body',twin=True,sym=False)
    m.surf(limb([(.055,.375,.310),(.062,.320,.345),(.060,.265,.350)],[(.040,.036),(.036,.034),.026]),8,3,U,(16,16),bones='body',twin=True); m.surf(limb([(.060,.275,.352),(.054,.215,.362),(.040,.165,.345)],[.022,.016,.003]),6,3,skin('fff4e0','d8b890'),(8,16),bones='body',twin=True)
    lg=lambda P,N,A,B:over(U(P,N,A,B),edge(np.abs(((B*4.2+.15)%1)-.5)-.17,.03),fur('ffb42c','ffe070','c86c10',20,20)(P,N,A,B)); s=None
    for i in range(4):
        z=.20-.13*i; m0=[(.13,.415,z*.9),(.23,.52,z*1.2),(.36,.655,z*1.6),(.50,.670,z*2.0),(.61,.50,z*2.45),(.68,.26,z*2.8),(.745,.02,z*3.0)]; s=m.surf(limb(m0,[.036,.046,.040,.044,.032,.024,.007]),7,12,lg,(16,72),bones=[f'a{i}L']*7+[f'b{i}L']*6,twin=True,share=s,fine=1)
    return m
def resit(m):      # all four feet on the floor
    m.anims=list(m.anims); i=[a[0] for a in m.anims].index('sit'); m.anim('sit',24,lambda t:{'':((-30,0,0),(0,-.065,.05)),'head':(30+2*sin(2*pi*t),4*sin(2*pi*(t+.2)),0),'fuL':(24,0,0),'fuR':(24,0,0),'huL':(-62,0,14),'huR':(-62,0,-14),'hdL':(96,0,0),'hdR':(96,0,0),'t1':(24,24*sin(4*pi*t),0),'jaw':(6+6*sin(4*pi*t),0,0)}); m.anims[i]=m.anims.pop(); i=[a[0] for a in m.anims].index('run'); S_=lambda t,p=0:sin(2*pi*(t+p)); C_=lambda t,p=0:cos(2*pi*(t+p))
    m.anim('run',12,lambda t:(lambda g,h:{'':((7*h,0,0),(0,.07*abs(h),0)),'fuL':(-14-38*g,0,2),'fuR':(-14-38*C_(t,-.08),0,-2),'fdL':(54*max(0,-h),0,0),'fdR':(54*max(0,-h),0,0),'huL':(14+36*g,0,-2),'huR':(14+36*C_(t,-.08),0,2),'hdL':(46*max(0,h),0,0),'hdR':(46*max(0,h),0,0),'head':(-8*h,0,0),'jaw':(18,0,0),'earL':(-36,0,0),'earR':(-36,0,0),'t1':(-20,14*S_(2*t),0)})(C_(t),S_(t))); m.anims[i]=m.anims.pop()
def dog(at):
    m=start(at,foes.dog); resit(m); O=fur('ec8428','ffc070','a84c14',50,9); W=fur('fff6e4','ffffff','d8c0a0',46,8,.6)
    bd=egg([(.56,-.475,.015,.015,.015),(.57,-.455,.09,.08,.08),(.565,-.36,.170,.140,.165),(.555,-.20,.188,.160,.175),(.555,-.02,.190,.165,.175),(.565,.12,.215,.180,.205),(.62,.26,.205,.185,.210),(.72,.35,.175,.170,.180),(.84,.39,.150,.14,.15),(.93,.40,.09,.09,.09)]); bel=lambda P,N,A,B:np.minimum(np.maximum(np.maximum(.08-P[...,2],np.abs(P[...,0])-.135-.05*P[...,2]+wob(B,30,2,.02)),np.maximum(P[...,1]-.98,N[...,1]-.45)),.55+N[...,1])
    m.surf(carve(bd,((0,.50,.33),(.13,.16,.10),.040),((.17,.58,.20),(.07,.15,.10),.018),((-.17,.58,.20),(.07,.15,.10),.018)),14,13,patch(O,bel,W,.03),(48,64),bones='body')
    def hf(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a); ax=np.abs(x); fr=np.clip(z,0,1); g=lambda q,w:np.exp(-(q/w)**2); sn=g(x,.32)*np.where(y>-.30,g(y+.30,.27),g(y+.30,.40))*fr
        return np.stack([x*.290*(1+.13*g(y+.25,.3)*(1-fr*.8))*(1-.10*sn),.935+y*(.255-.02*fr)+.015*sn,.405+z*.235+.330*sn+.020*g(ax-.40,.25)*g(y-.36,.18)*fr-.022*g(ax-.42,.18)*g(y-.10,.2)*fr],-1)
    def fc(P,N,A,B):
        c=O(P,N,A,B); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; w=W(P,N,A,B); c=over(c,edge(np.maximum(y-.875-.16*smooth(.07,.22,x)+.10*smooth(.7,.95,z)*(x<.1)+wob(A,50,3,.012),.42-z),.02),w); c=over(c,edge(ell(x-.105,y-1.085,.040,.022)+.0,.012)*(z>.4),w); c=over(c,edge(np.maximum(np.maximum(N[...,1]+.62,x-.075),.52-z),.02),mix('7c2034','a03c50',.4)); return c
    m.surf(hf,18,13,fc,(72,64),bones='head'); m.surf(carve(ball((0,.905,.895),(.066,.052,.055)),((0,.86,.95),(.014,.05,.04),-.008)),10,7,lambda P,N,A,B:over(mix('2c2028','140c14',smooth(.3,-.4,N[...,1])),edge(ell(P[...,0],P[...,1]-.930,.026,.010),.01)*.8,rgb('a89cb0')),(20,16),bones='head')
    lip=lambda P,N,A,B:over(over(patch(W,lambda P,N,A,B:.30-N[...,1],mix('8c2438','a83c50',.5) if 0 else skin('a03048','6c1828'))(P,N,A,B),edge(np.abs(N[...,1]-.24)-.10,.06),rgb('40202c')),0*B,rgb('ffffff'))
    gum=lambda x,z:under(hf,x,z); zz=(.52,.60,.69,.77,.825); J_=[min(gum(0,z),gum(.05,z)) for z in zz]
    m.surf(limb([(0,y-d,z) for y,z,d in zip(J_,zz,(.030,.044,.046,.044,.034))],[(.100,.036),(.094,.038),(.082,.034),(.062,.027),.010],ref=(0,1,0)),12,8,lip,(32,32),bones='jaw')
    m.surf(limb([(0,y-d,z) for y,z,d in zip(J_,(.55,.63,.71,.775,.80),(.010,.010,.012,.018,.022))],[(.050,.009),(.052,.012),(.046,.012),(.030,.009),.003],ref=(0,1,0)),9,7,lambda P,N,A,B:over(skin('f0788c','b84458')(P,N,A,B),edge(np.abs(P[...,0])-.004,.008)*(N[...,1]>.3)*.6,rgb('a83c54')),(20,24),bones='jaw')
    s=None
    for x,z,l in((.050,.800,.044),(.060,.735,.024),(.070,.675,.022)): y=gum(x,z)+.012; s=m.surf(limb([(x,y,z),(x,y-.012-l*.5,z+.002),(x-.002,y-.012-l,z-.004)],[.014,.010,.001]),6,3,skin('fffaf0','d8ccb8'),(8,8),bones='head',twin=True,share=s,fine=1)
    y=J_[3]-.044+.018; m.surf(limb([(.040,y,.785),(.041,y+.022,.787),(.039,y+.036,.783)],[.011,.008,.001]),6,3,skin('fffaf0','d8ccb8'),(8,8),bones='jaw',twin=True,fine=1)
    m.surf(ball((.112,.985,.618),(.052,.066,.042),ref=(.50,.12,1)),10,7,eye((0,0),(.48,'c8641c'),'6c3818',.74,.50,.35),(32,32),bones='head',twin=True,sym=False)
    cupear(m,[(.150,1.08,.37),(.172,1.19,.385),(.192,1.31,.395),(.205,1.42,.395)],[(.108,.062),(.088,.052),(.050,.034),(.006,.006)],9,O,lambda P,N,A,B:mix('d87c80','ffc4b4',smooth(.1,.8,B)),'earL',ref=(.12,0,1),tex=(24,28),rows=8,root=('head',.12,.62))
    lg=lambda P,N,A,B:over(O(P,N,A,B),edge(P[...,1]-.15-wob(A,20,3,.03),.02),W(P,N,A,B))
    m.surf(limb([(.115,.62,.22),(.140,.48,.235),(.152,.36,.24),(.158,.24,.235),(.163,.13,.245),(.165,.06,.255)],[(.085,.120),(.095,.115),(.075,.080),(.058,.062),(.050,.054),(.058,.060)]),10,8,lg,(28,44),bones=['body','fuL','fuL','fuL','fuL','fdL','fdL','fdL','fdL'],twin=True); toes(m,.166,.058,.288,.080,.062,.112,'fdL',W,4,'40302c',(32,24))
    m.surf(limb([(.105,.64,-.27),(.145,.50,-.265),(.165,.36,-.265),(.172,.25,-.315),(.172,.16,-.345),(.170,.06,-.310)],[(.080,.145),(.110,.175),(.090,.125),(.058,.072),(.048,.054),(.058,.060)]),10,8,lg,(28,44),bones=['body','huL','huL','huL','huL','hdL','hdL','hdL','hdL'],twin=True); toes(m,.171,.058,-.250,.080,.062,.120,'hdL',W,4,'40302c',(32,24))
    m.surf(limb([(0,.62,-.40),(0,.73,-.52),(0,.88,-.58),(0,1.02,-.53),(0,1.07,-.40),(0,1.03,-.31)],[.060,.105,.135,.130,.085,.006],ref=(1,0,0)),10,11,patch(O,lambda P,N,A,B:.62+wob(A,16,3,.05)-B,W,.04),(32,48),bones=['t1']*6+['t2']*6); return m
def crab(at):
    m=start(at,foes.crab); sh_=lambda P:noise(P,11,3); Rd=lambda P,N,A,B:over(over(mix('ec4422','ff9060',smooth(.45,.95,N[...,1])*.6),edge(sh_(P)-.30,.10)*.5,rgb('b82028')),smooth(-.1,-.7,N[...,1])*.6,rgb('a81c30')); Cr=skin('ffe4c0','d89c70')
    def sh(u,v):      # a wide shell with a rim that has points, flatter below
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a); rim=np.exp(-((y-.05)/.16)**2); pt=np.clip(cos(a*11),0,1)**2*rim*(np.abs(sin(a))>.35); w=.445*(1+.10*rim+.075*pt); d=.315*(1+.09*rim+.06*pt); up=y*np.where(y>0,.215,.165); up=up+.022*np.exp(-((np.abs(x)-.42)/.22)**2-((z-.05)/.35)**2)*(y>0); return np.stack([x*w*(1+.06*np.clip(z,-1,1)),.325+up,z*d],-1)
    m.surf(sh,24,12,patch(patch(Rd,lambda P,N,A,B:P[...,1]-.305,Cr,.012),lambda P,N,A,B:np.maximum(np.maximum(np.abs(P[...,1]-.262-1.0*P[...,0]**2)-.011,np.abs(P[...,0])-.155),.1-P[...,2]),'4c1428',.008),(80,56),bones='body')
    m.surf(limb([(.115,.48,.19),(.125,.56,.215),(.13,.64,.225)],[.038,.030,.034]),8,3,Rd,(12,16),bones='body',twin=True); m.surf(ball((.135,.705,.23),(.082,.095,.076),ref=(.12,.05,1)),12,8,eye((0,-.02),(.50,'d83c28'),'38a8b8',.62,.36,.30),(32,32),bones='body',twin=True,sym=False)
    m.surf(limb([(.33,.335,.16),(.43,.355,.21),(.52,.45,.24),(.565,.565,.25)],[.050,.066,.056,.048]),9,6,Rd,(20,28),bones=['cL']*7,twin=True)
    # each claw is one single piece: a heart of a mitt with a notch cut in from above
    TH=np.radians([0,30,58,80,92,99,106,114,124,142,175,215,255,285,320,360]); RR=np.array([.165,.205,.268,.330,.312,.200,.085,.170,.262,.225,.172,.150,.150,.146,.150,.165]); from scipy.interpolate import PchipInterpolator as PC; ro=PC(TH,RR); cc=V(.605,.695,.255)
    def claw(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; e=(v-.5)*pi; q=np.clip(cos(e),0,1)**.75; q=np.where((v<=1e-6)|(v>=1-1e-6),0,q); R=ro(np.where(u>=1,0,a)); x=cos(a)*R*q; y=sin(a)*R*q; return cc+np.stack([x,y,sin(e)*(.100-.040*np.clip(y/.30,0,1))],-1)
    US=np.array(sorted(set(np.round(np.concatenate([np.linspace(0,60,5),np.linspace(68,150,15),np.linspace(165,360,12)])/360,4))))
    cl=lambda P,N,A,B:(lambda q:over(over(Rd(P,N,A,B),smooth(.20,.31,q[...,1]),rgb('fff0dc')),smooth(.055,.0,np.hypot(q[...,0]+.02+.24*q[...,1],np.minimum(0,q[...,1]-.07)))*smooth(.0,.06,q[...,1])*.45,rgb('8c1828')))(P-cc)
    m.surf(claw,len(US)-1,8,cl,(64,40),bones='kL',twin=True,sym=False,cols=US)
    s=None
    for i in range(3): z=.10-.14*i; s=m.surf(limb([(.33,.27,z),(.43,.315,z*1.15),(.515,.27,z*1.3),(.555,.14,z*1.45-.01),(.575,.0,z*1.5-.02)],[.036,.046,.036,.028,.005]),7,8,lambda P,N,A,B:over(Rd(P,N,A,B),edge(np.abs(np.abs(B-.47)-.0)-.02,.02),rgb('8c1828')),(16,36),bones=f'l{i}L',twin=True,share=s)
    return m
def puffer(at):
    """round only where such a fish is round: a blunt head with brows and a beak of a mouth, a tail stem, ribbed fins"""
    m=start(at,foes.puffer); Y=lambda P,N,A,B:over(over(mix('ffb424','ffd860',smooth(.2,.9,N[...,1])*.5),smooth(.58,.66,noise(P,8,3))*smooth(.44,.56,P[...,1]),rgb('d8641c')),(strokes(A,B,40,14,.85,4)*.3),rgb('fff0a0'))
    bd=egg([(.46,-.44,.015,.02,.02),(.46,-.40,.055,.08,.08),(.46,-.31,.130,.150,.150),(.45,-.17,.285,.260,.290),(.445,.02,.360,.320,.350),(.45,.18,.340,.310,.325),(.455,.31,.245,.240,.225),(.44,.385,.135,.130,.110),(.42,.41,.02,.02,.02)]); W=skin('fff6e0','d8b890'); m.surf(carve(bd,((.19,.70,.24),(.11,.06,.10),.030),((-.19,.70,.24),(.11,.06,.10),.030),((.24,.36,.26),(.10,.09,.09),.022),((-.24,.36,.26),(.10,.09,.09),.022)),18,14,patch(Y,lambda P,N,A,B:P[...,1]-.375+.10*P[...,2]+.012*sin(A*60),W,.03),(64,64),bones='body')
    lip=lambda s:limb([(-.080,.415,.375),(-.045,.415+.022*s,.418),(0,.415+.028*s,.430),(.045,.415+.022*s,.418),(.080,.415,.375)],[.006,.019,.023,.019,.006],ref=(0,1,0)); q=m.surf(lip(1),8,8,skin('f0905c','b04c28'),(16,24),bones='body'); m.surf(lip(-1),8,8,None,(16,24),bones='body',share=q); m.surf(ball((0,.415,.405),(.060,.026,.03)),8,4,skin('501028','300818'),(8,8),bones='body')
    m.surf(ball((.205,.585,.262),(.090,.105,.070),ref=(.62,.12,1)),12,8,eye((0,-.03),(.44,'e8861c'),'38b0a0',.66,.36,.36),(32,32),bones='body',twin=True,sym=False)
    def fin(P0,ax,ay,n,w0,w1,l,bone,tw,amp=.012):
        P0,ax,ay=(np.asarray(q,float) for q in(P0,ax,ay)); nn=np.cross(ax,ay); f=lambda u,v:(lambda u,v:P0+ax*(v*l*(1-.18*np.abs(u*2-1)**2+.05*np.cos(u*n*2*pi)))[...,None]+ay*((u-.5)*(w0+(w1-w0)*v))[...,None]+nn*(amp*np.cos(u*n*2*pi)*v)[...,None])(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))); p=lambda P,N,A,B:over(mix('f08820','ffc850',B*.6),edge(np.abs(((A*n)%1)-.5)-.10,.08)*.6,rgb('b84c10')); q=m.surf(f,2*n,4,p,(32,32),bones=bone,sym=False,twin=tw,fine=1); m.surf(f,2*n,4,None,(32,32),bones=bone,sym=False,twin=tw,share=q,flip=True,fine=1)
    fin((.335,.42,.02),norm(V(.85,.10,-.55)),V(0,1,0),5,.10,.30,.27,'fL',True); fin((0,.46,-.38),V(0,.04,-1.),V(0,1,0),6,.10,.36,.26,'tail',False); fin((0,.72,-.12),norm(V(0,.8,-.6)),norm(V(0,.6,.8)),4,.20,.24,.15,'body',False)
    s=None; r=np.random.RandomState(4); pts=[]
    for i in range(64):
        y=1-2*(i+.5)/64; a=i*2.39996; d=V(np.sqrt(1-y*y)*sin(a),y,np.sqrt(1-y*y)*cos(a))
        if d[2]>.45 and abs(d[1])<.6 or d[0]<-.02 or d[2]<-.86 or(abs(d[0])>.8 and abs(d[1])<.3): continue
        pts.append(d)
    T=np.array([bd(u,v) for u in np.linspace(0,1,40,0) for v in np.linspace(.2,.92,30)]); C0=V(0,.45,0)
    for d in pts: p=T[((T-C0)@d/np.linalg.norm(T-C0,axis=1)).argmax()]; s=m.surf(limb([p-d*.02,p+d*.04-V(0,0,.01),p+d*.115-V(0,0,.04)],[.024,.014,.002],ref=(1,.3,.2)),5,2,lambda P,N,A,B:mix('f0a030','fffbe0',B),(8,8),bones='body',share=s,twin=abs(d[0])>.05,fine=1)
    return m
def frog(at):
    m=start(at,foes.frog); G=lambda P,N,A,B:over(over(mix('3cac38','8ce060',smooth(.2,.9,N[...,1])*.7),smooth(.60,.66,noise(P,9,5))*smooth(.40,.46,P[...,1])*smooth(.16,.08,P[...,2]),rgb('1c7038')),smooth(-.1,-.7,N[...,1])*.6,rgb('1c6838')); W=skin('fff4d0','d8c888')
    bd=egg([(.20,-.44,.001,.001,.001),(.21,-.41,.09,.07,.07),(.25,-.28,.185,.155,.13),(.30,-.12,.235,.195,.18),(.335,.04,.250,.185,.205),(.36,.18,.225,.165,.195),(.38,.28,.15,.12,.14),(.385,.335,.085,.07,.08),(.387,.355,.001,.001,.001)]); m.surf(carve(bd,((.09,.45,-.14),(.03,.10,.26),.012),((-.09,.45,-.14),(.03,.10,.26),.012),((.17,.21,-.25),(.09,.10,.13),.025),((-.17,.21,-.25),(.09,.10,.13),.025)),16,12,patch(G,lambda P,N,A,B:np.maximum(P[...,1]-.30-.12*P[...,2],-.12-P[...,2]),W,.03),(48,56),bones='body')
    hd_=egg([(.42,-.06,.04,.04,.04),(.43,-.02,.17,.10,.10),(.435,.10,.275,.130,.130),(.43,.24,.290,.120,.120),(.42,.36,.225,.098,.095),(.41,.43,.115,.060,.055),(.405,.455,.001,.001,.001)]); mouth=lambda P,N,A,B:np.maximum(np.abs(P[...,1]-.412-.30*P[...,0]**2)-.010,.02-P[...,2]); m.surf(carve(hd_,((0,.34,.27),(.16,.05,.12),.022),((.15,.53,.20),(.10,.06,.10),.03),((-.15,.53,.20),(.10,.06,.10),.03)),20,12,patch(patch(patch(G,lambda P,N,A,B:P[...,1]-.412-.30*P[...,0]**2,W,.012),mouth,'20401c',.008),lambda P,N,A,B:np.maximum(ell(np.abs(P[...,0])-.040,P[...,1]-.478,.011,.008),.3-P[...,2]),'184020',.006),(80,56),bones='head')
    m.surf(ball((.155,.590,.215),(.098,.108,.094),ref=(.36,.10,1)),14,10,iseye(lambda P,N,A,B:(lambda e,d:over(e,edge(-d,.01),G(P,N,A,B)))(eye((0,0),(.56,'3cac38'),'f0a828',.70,.40,.10,.85)(P,N,A,B),.215-.35*(P[...,1]-.59)-P[...,2])),(32,28),bones='head',twin=True,sym=False)
    m.surf(limb([(.185,.30,.17),(.235,.235,.215),(.262,.145,.225),(.250,.045,.265)],[(.068,.075),(.058,.062),(.042,.046),(.034,.034)]),9,6,G,(20,28),bones='aL',twin=True); s=None
    def foot(x,z,L,b,s,sp=1.):
        for a in(-46,-15,15,46): r=np.radians(a*sp+6); d=V(sin(r),0,cos(r)); p=V(x,.034,z); s=m.surf(limb([p,p+d*L*.55+V(0,.004,0),p+d*L*.86-V(0,.010,0),p+d*L*1.06-V(0,.012,0)],[(.024,.022),(.016,.015),(.030,.020),(.008,.006)],ref=(0,1,0)),6,5,skin('b8e858','6ca030'),(12,20),bones=b,twin=True,share=s,fine=1)
        w=lambda u,v:(lambda u,v:(lambda r:np.stack([x+sin(r)*v*L*.66,.030+.004*np.cos((u-.5)*6*pi)*v,z+cos(r)*v*L*.66],-1))(np.radians((u-.5)*92*sp+6)))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))); q=m.surf(w,6,2,skin('98d048','5c9028'),(16,16),bones=b,twin=True,sym=False,fine=1); m.surf(lambda u,v:w(u,v)-V(0,.003,0),6,2,None,(16,16),bones=b,twin=True,sym=False,share=q,flip=True,fine=1); return s
    s=foot(.252,.275,.155,'aL',s)
    m.surf(limb([(.170,.245,-.30),(.255,.275,-.255),(.350,.300,-.125),(.405,.275,.045),(.422,.245,.105),(.428,.225,.140)],[(.075,.080),(.105,.115),(.100,.110),(.070,.074),(.050,.050),.002],ref=(0,1,0)),11,8,G,(32,36),bones=['uL']*9,twin=True); m.surf(limb([(.427,.275,.135),(.425,.235,.105),(.430,.155,.02),(.418,.085,-.10),(.405,.050,-.185)],[.004,.050,(.056,.062),.044,.034],ref=(1,0,0)),9,7,G,(20,28),bones='dL',twin=True); foot(.405,-.17,.30,'dL',s,.72); return m
def bat(at):
    m=start(at,foes.bat); U=fur('644090','a074c8','30184c',44,8); Lt=fur('c49cd4','f0d8f4','8c60a4',40,8); SK=skin('9050a8','482060')
    bd=egg([(.20,-.02,.015,.015,.015),(.23,-.02,.07,.06,.06),(.31,-.01,.135,.11,.12),(.40,.0,.165,.13,.15),(.475,.0,.145,.12,.13)]); bdy=lambda u,v:(lambda u,v:np.stack([np.interp(v,[0,.12,.45,.75,1],[.012,.085,.150,.160,.125])*sin(2*pi*u),.18+.32*v,np.interp(v,[0,.12,.45,.75,1],[.012,.080,.135,.140,.110])*cos(2*pi*u)],-1))(*np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float))); m.surf(bdy,12,8,patch(U,lambda P,N,A,B:np.maximum(np.abs(P[...,0])-.075+wob(B,24,2,.02),.02-P[...,2]),Lt,.02),(32,36),bones='body')
    def hf(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; l=(v-.5)*pi; x,y,z=cos(l)*sin(a),sin(l),cos(l)*cos(a); ax=np.abs(x); fr=np.clip(z,0,1); g=lambda q,w:np.exp(-(q/w)**2); return np.stack([x*.215*(1+.10*g(y+.3,.35)),.545+y*.185,.015+z*.185+.055*g(ax-.13,.22)*g(y+.42,.24)*fr+.022*g(ax-.45,.25)*g(y-.45,.18)*fr-.015*g(ax-.45,.2)*g(y-.05,.25)*fr],-1)
    m.surf(hf,16,12,patch(patch(U,lambda P,N,A,B:np.maximum(P[...,1]-.490+.10*np.abs(P[...,0]),.05-P[...,2]),Lt,.02),lambda P,N,A,B:np.maximum(np.abs(P[...,1]-.452-1.2*P[...,0]**2)-.006,np.maximum(np.abs(P[...,0])-.10,.1-P[...,2])),'2c1034',.006),(52,48),bones='body')
    m.surf(carve(ball((0,.505,.235),(.036,.026,.024)),((0,.54,.25),(.012,.03,.03),-.006)),8,6,skin('f08098','a04060'),(12,12),bones='body'); m.surf(ball((.092,.560,.165),(.062,.066,.040),ref=(.42,.06,1)),10,7,eye((0,-.05),(.36,'48286c'),'ffcc28',.72,.32,.50,.6),(32,32),bones='body',twin=True,sym=False); m.surf(limb([(.045,.458,.215),(.045,.400,.228)],[.018,.002]),6,2,skin('ffffff','d8d0e0'),(8,8),bones='body',twin=True,fine=1)
    cupear(m,[(.120,.66,.01),(.150,.755,.015),(.185,.86,.01),(.215,.965,-.005)],[(.088,.050),(.092,.048),(.058,.034),(.005,.005)],10,U,skin('f098b0','a85078'),'earL',ref=(.20,0,1),tex=(28,32),rows=8,root=('body',.12,.62))
    i=[a[0] for a in m.anims].index('hang'); S_=lambda t:sin(2*pi*t); m.anims=list(m.anims)
    m.anim('hang',16,lambda t:{'body':(3*S_(t),0,180),'wL':(0,-62-2*S_(2*t),-14),'wR':(0,62+2*S_(2*t),14),'vL':(0,-74,0),'vR':(0,74,0),'earL':(6*S_(2*t),0,0)}); m.anims[i]=m.anims.pop()
    # wings: an arm, three long fingers and a skin that hangs between them
    TIP=[V(.99,.60,-.05),V(.90,.27,-.05),V(.66,.18,-.03),V(.40,.21,-.01),V(.13,.30,0)]; SH,EL=V(.13,.455,-.015),V(.52,.56,-.02); WB=['body',('body','wL',.25),'wL','wL',('wL','vL',.12),('wL','vL',.38),('wL','vL',.75)]; arm=lambda v:SH*(1-v)[...,None]+EL*v[...,None]+np.stack([0*v,.12*v*(1-v),0*v],-1)
    def mem(u,v):      # u: from the leading edge to the body; v: out from the elbow
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); t=u*3; i=np.clip(t.astype(int),0,2); w=(t-i); T_=np.array(TIP); e=T_[i]*(1-w)[...,None]+T_[i+1]*w[...,None]; sag=np.sin(w*pi); e=e+(EL-e)*(.20*sag)[...,None]; p=EL+(e-EL)*v[...,None]; return p+np.stack([0*v,0*v,-.05*sag*v],-1)
    wp=lambda P,N,A,B:over(mix('8848a8','5c2c80',smooth(.2,1,B)),edge(np.abs(((A*3+.5)%1)-.5)-.05,.04)*.5,rgb('c080d8')); us=np.linspace(0,1,13); q=m.surf(mem,12,3,wp,(48,24),bones=['vL']*4,sym=False,twin=True,fine=1); m.surf(mem,12,3,None,(48,24),bones=['vL']*4,sym=False,twin=True,share=q,flip=True,fine=1)
    def inn(u,v): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); b=TIP[4]*(1-v)[...,None]+TIP[3]*v[...,None]+np.stack([0*v,.07*np.sin(v*pi),-.03*np.sin(v*pi)],-1); return arm(v)*(1-u)[...,None]+b*u[...,None]
    ib=WB[:-1]+['vL']; q=m.surf(inn,4,6,lambda P,N,A,B:mix('8848a8','6c3490',A),(16,16),bones=ib,sym=False,twin=True,flip=True); m.surf(inn,4,6,None,(16,16),bones=ib,sym=False,twin=True,share=q)
    m.surf(limb([arm(np.array(v)) for v in np.linspace(0,1,7)],[.040,.034,.029,.026,.025,.025,.024]),7,6,U,(16,24),bones=ib,twin=True); s=None
    for T_ in TIP[:4]: s=m.surf(limb([EL,(EL+T_)/2+V(0,.012,0),T_],[.021,.013,.005]),6,4,SK,(8,24),bones='vL',twin=True,share=s,fine=1)
    m.surf(limb([EL,EL+V(.01,.05,.02),EL+V(-.02,.085,.04)],[.018,.013,.002]),5,2,skin('f0e0f0','a890b8'),(8,8),bones='vL',twin=True,fine=1); s=None
    for x in(.045,.085): s=m.surf(limb([(x,.22,.02),(x,.165,.035),(x+.005,.135,.075)],[.022,.016,.003]),5,3,SK,(8,12),bones='body',twin=True,share=s,fine=1)
    return m

def velvet(a,hi,lo): return lambda P,N,A,B:over(mix(a,lo,smooth(.55,.30,noise(P*np.array([2.,.35,2.]),5,2))*.6),smooth(.60,.80,noise(P*np.array([2.,.35,2.]),5,7))*.35,rgb(hi))
GOLD=lambda P,N,A,B:over(over(np.broadcast_to(rgb('f4b428'),P.shape),smooth(.2,.9,N[...,1])*.6,rgb('ffe890')),smooth(.0,-.7,N[...,1])*.7,rgb('b06810'))
gem=lambda c:lambda P,N,A,B:over(over(mix(c,rgb(c)*.45,smooth(.2,-.7,N[...,1])),smooth(.75,.95,N[...,1]*.7+N[...,2]*.5)*.8,rgb('ffffff')),0,rgb(c))
def ermine(sp=.16,n=9):      # white fur with small black tails
    f=fur('faf4f0','ffffff','c0b4c8',70,6,.8)
    def g(P,N,A,B): c=f(P,N,A,B); a,b=A*n,B*3; r=np.floor(b); x=(a+(r%2)*.5)%1-.5; y=b-r-.5; return over(c,edge(np.maximum(np.hypot(x*1.6,np.minimum(0,y+.15)*1.2)-.11-.10*(y+.15)*(y>-.15),y-.22),.05),rgb('241430'))
    return g
@functools.lru_cache(None)
def kingrig():
    L=[]; o=kit.Model.anim; kit.Model.anim=lambda s,n,k,f,loop=True:L.append((n,k,f,loop))
    try: a=kit.Atlas(8,8); a.dry=1; m=foes.king(a)
    finally: kit.Model.anim=o
    return moves.king(m.J,L)
def onto(f,x,y,sink=.0):
    """the point of a surface straight ahead of (x, y)"""
    u,v=np.meshgrid(np.linspace(0,1,161),np.linspace(0,1,161)); P=f(u,v).reshape(-1,3); d=np.hypot(P[:,0]-x,P[:,1]-y); q=P[d<max(.02,d.min()+.012)]; return V(x,y,q[:,2].max()-sink)
def king(at):
    """the Rat King: hunched and heavy, a long snout with a jaw that really opens, five-fingered hands, a fur ruff and a split cape that hangs behind his arms and round his tail"""
    J_,A_,r_=kingrig(); m=kit.Model(at,J_); m.anims=list(A_); m.rate=r_; m.tiny=.75; m.thin=1; G=fur('7c6888','b8a4c4','443454',64,12); SK=skin('ee98a4','a85068'); m.tag={}
    def tag(n): m.tag[n]=len(m.lists.get('main',[]))
    BEL=fur('ecd0bc','fff0e0','b89494',56,10,.8)
    bel=lambda P,N,A,B:np.maximum(np.abs(P[...,0])-np.interp(P[...,1],[.40,.6,1.0,1.4,1.8,2.1],[.05,.36,.54,.52,.40,.30])+wob(B,26,3,.06),.05-P[...,2])
    tag('body'); bd=limb([(0,.40,-.02),(0,.44,-.02),(0,.72,.0),(0,1.05,.06),(0,1.42,.0),(0,1.80,-.06),(0,2.08,.02),(0,2.34,.12)],[.01,(.50,.46),(.78,.72),(.86,.82),(.88,.72),(.80,.56),(.52,.42),(.34,.32)],pw=2.25); m.surf(carve(bd,((.34,1.66,.46),(.30,.20,.24),.07),((-.34,1.66,.46),(.30,.20,.24),.07),((0,1.05,.86),(.42,.38,.3),.07),((0,1.62,.52),(.07,.22,.2),-.03),((0,.98,.90),(.05,.05,.2),-.05)),20,15,patch(G,bel,BEL,.05),(64,56),bones=['root']*5+[('root','chest',x) for x in(.12,.30,.50,.70,.88)]+['chest']*2+[('chest','head',x) for x in(.15,.40,.70)]+['head'])
    # head
    MO=skin('9c2844','5c1028'); tag('head')
    hp=patch(patch(G,lambda P,N,A,B:np.maximum(P[...,1]-2.42+.10*(P[...,2]-.6)+wob(B,40,5,.03)-.05*smooth(.9,1.2,P[...,2]),.30-P[...,2]),fur('e4c8c8','fff0ec','b08c98',60,14,.7),.05),lambda P,N,A,B:np.maximum(np.maximum(N[...,1]+.80,.45-P[...,2]),P[...,1]-2.32),MO,.05)
    def face(P,N,A,B):
        c=hp(P,N,A,B); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; c=over(c,smooth(.24,.13,np.hypot(x-.25,(y-2.71)*1.1))*(z>.4)*.75,rgb('3c2c4c')); w=np.maximum(np.abs(((z-.25*x)*13)%1-.5)-.10,np.maximum(np.maximum(.86-z,z-1.16),2.42-y)); c=over(c,edge(w,.05)*.5,rgb('3c2c4c'))
        for a,b in((1.10,2.33),(1.16,2.31),(1.04,2.32),(1.19,2.345)): c=over(c,edge(np.hypot(z-a,y-b)-.011,.01)*.8,rgb('4c3450'))
        return c
    hd_=egg([(2.46,-.22,.02,.02,.02),(2.48,-.14,.33,.27,.30),(2.51,.10,.49,.39,.42),(2.50,.36,.54,.41,.36),(2.45,.62,.46,.33,.23),(2.38,.86,.315,.235,.13),(2.335,1.08,.225,.165,.09),(2.32,1.26,.165,.115,.07),(2.32,1.36,.09,.065,.045),(2.32,1.39,.004,.004,.004)])
    skull=carve(hd_,((.25,2.90,.52),(.17,.09,.14),.075),((-.25,2.90,.52),(.17,.09,.14),.075),((.52,2.40,.42),(.12,.16,.20),.07),((-.52,2.40,.42),(.12,.16,.20),.07),((.27,2.70,.68),(.11,.11,.14),-.05),((-.27,2.70,.68),(.11,.11,.14),-.05),((.17,2.31,1.12),(.09,.08,.13),.035),((-.17,2.31,1.12),(.09,.08,.13),.035)); m.surf(skull,20,15,face,(72,56),bones='head')
    m.surf(carve(ball((0,2.36,1.39),(.125,.095,.085)),((0,2.36,1.49),(.022,.10,.06),-.018)),12,8,lambda P,N,A,B:over(over(np.broadcast_to(rgb('e87890'),P.shape),smooth(.1,-.7,N[...,1])*.8,rgb('9c3858')),edge(ell(np.abs(P[...,0])-.055,P[...,1]-2.335,.026,.018),.012),rgb('4c1024')),(20,16),bones='head')
    whiskers(m,.19,2.34,1.18,'head',3,.62,'e8e0f0',.011,-.22)
    tag('jaw'); m.surf(egg([(2.20,.34,.10,.03,.04),(2.17,.40,.37,.05,.12),(2.13,.62,.345,.045,.13),(2.14,.88,.250,.045,.105),(2.175,1.08,.165,.04,.075),(2.19,1.19,.075,.03,.04),(2.195,1.215,.004,.004,.004)]),16,9,patch(fur('d8b8bc','fff0ec','a07c8c',50,10,.7),lambda P,N,A,B:np.maximum(.45-N[...,1],np.abs(P[...,0])-.32+.20*(P[...,2]-.4)),MO,.05),(20,16),bones='jaw')
    m.surf(limb([(0,2.185,.48),(0,2.215,.70),(0,2.205,.92),(0,2.225,1.06)],[(.15,.04),(.15,.045),(.11,.035),.01],ref=(0,1,0)),10,6,lambda P,N,A,B:over(skin('ec6c84','a83450')(P,N,A,B),edge(np.abs(P[...,0])-.012,.02)*.5,rgb('9c2c48')),(16,16),bones='jaw')
    tooth=lambda x,y,z,h,w,lean=.03,flat=.6:limb([(x,y,z),(x*.99,y-h*.55,z+lean*.8),(x*.97,y-h,z+lean)],[(w,w*flat),(w*.92,w*flat*.8),(w*(.5 if abs(h)>.2 else .06),.010)],pw=2.6)
    IV=lambda P,N,A,B:over(mix('fffaea','e0c48c',smooth(.35,.0,B)),(np.abs(((A*9)%1)-.5)<.1)*.12,rgb('a88850')); s=m.surf(tooth(.066,2.29,1.225,.25,.062),8,5,IV,(16,20),bones='head',twin=True)
    for x,z,h,w in((.170,1.05,.13,.034),(.215,.92,.11,.032),(.262,.78,.10,.030)): m.surf(tooth(x,2.375-(1.2-z)*.10-(.02 if z<1 else .06),z,h+.03,w,.02,.9),6,3,IV,(8,12),bones='head',twin=True,fine=1)
    m.surf(tooth(.055,2.20,1.12,-.13,.045),7,3,IV,(12,12),bones='jaw',twin=True,fine=1)
    for x,z in((.150,.98),(.195,.84),(.245,.70)): m.surf(tooth(x,2.17,z,-.10,.028,.02,.9),6,3,IV,(8,12),bones='jaw',twin=True,fine=1)
    tag('face'); m.surf(ball((.250,2.705,.735),(.128,.135,.090),ref=(.36,.16,1)),12,9,eye((-.10,-.08),(.24,'54405f'),'ffb418',.56,.26,.55,.75,'fff4dc',(-.72,'54405f')),(32,28),bones='head',twin=True,sym=False)
    brow=[onto(skull,x,y,k) for x,y,k in((.050,2.700,.020),(.150,2.765,.022),(.270,2.815,.026),(.380,2.815,.030),(.455,2.770,.045))]; m.surf(limb(brow,[(.030,.035),(.052,.052),(.058,.054),(.044,.044),(.006,.006)],ref=(0,1,0)),10,10,fur('3c2c48','6c5878','1c1028',14,10),(20,32),bones='head',twin=True); s=None
    for y,l,z in((2.60,.17,.24),(2.52,.19,.27),(2.44,.15,.30)): s=m.surf(limb([(.44,y,z),(.55,y+.005,z-.05),(.52+l,y+.01,z-.15)],[(.06,.10),(.05,.085),.006],ref=(0,1,0)),8,3,G,(16,16),bones='head',twin=True,share=s)      # cheek fur: short, and always above the ruff
    cupear(m,[(.36,2.70,.14),(.47,2.80,.14),(.60,2.95,.13),(.70,3.10,.11),(.75,3.20,.10),(.77,3.235,.095)],[(.10,.09),(.23,.10),(.310,.10),(.27,.09),(.16,.07),(.01,.01)],16,G,lambda P,N,A,B:over(over(skin('f09ca8','a84c68')(P,N,A,B),edge(np.abs(np.abs(((A+.5)%1)-.5)-.06-.10*B)-.008,.02)*.35,rgb('c05874')),strokes(A,B,40,3,.7,2)*edge(B-.30,.2)*.6,rgb('d8c4dc')),'earL',ref=(.22,0,1),depth=.42,tex=(32,28),rows=9,root=('head',.12,.62))
    # crown
    tag('crown'); cc=V(0,0,.20); m.surf(lathe([(.300,2.86),(.352,2.855),(.360,2.875),(.350,2.895),(.352,2.985),(.366,3.005),(.360,3.025),(.315,3.025)],c=cc),20,8,GOLD,(52,16),bones='crown'); m.surf(ball(cc+V(0,2.95,0),(.315,.17,.315)),12,7,velvet('c01c3c','ff6478','700c24'),(32,24),bones='crown'); s=None
    for i in range(6):
        a=2*pi*i/6; d=V(sin(a),0,cos(a)); b=cc+d*.345; s=m.surf(limb([b+V(0,3.0,0),b+V(0,3.09,0)+d*.02,b+V(0,3.21,0)+d*.055],[(.130,.022),(.075,.020),(.022,.014)],ref=d,pw=2.6),8,3,GOLD,(20,16),bones='crown'); m.surf(ball(b+V(0,3.235,0)+d*.06,.036),8,5,GOLD,(8,8),bones='crown'); m.surf(ball(b+V(0,3.07,0)+d*.035,(.032,.040,.018),ref=d),7,5,gem(('e82848','2c9cf0','38c868')[i%3]),(8,8),bones='crown')
        d=V(sin(a+pi/6),0,cos(a+pi/6)); m.surf(ball(cc+d*.352+V(0,2.94,0),(.036,.026,.018),ref=d),7,5,gem(('38c868','e82848','2c9cf0')[i%3]),(8,8),bones='crown')
    # ruff: a thick ring of fur with a wavy edge
    tag('ruff')
    def ruff(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); a=2*pi*u; fr=np.clip(cos(a),0,1)**1.3; bk=np.clip(-cos(a),0,1); t=v*2*pi; L=1+.05*np.abs(cos(a*9))*1.; rw=.20*L; rh=.115+.02*bk; cx=.60; cz=.58; y=2.16-.44*fr+.04*bk; il=.60; r1=-cos(t); up=sin(t); return np.stack([sin(a)*(cx+rw*r1*-1*1.0),y+rh*up-.16*(-r1*-1+0)*0-.13*(r1*-1),-.05+cos(a)*(cz+rw*1.05*r1*-1)+.09*fr],-1)
    m.surf(ruff,24,8,ermine(n=14),(76,28),bones='chest'); 
    m.surf(limb([(0,1.60,.80),(0,1.54,.835),(0,1.40,.86),(0,1.27,.86),(0,1.245,.855)],[(.03,.02),(.09,.035),(.125,.045),(.08,.035),.005],ref=(0,0,1)),12,7,lambda P,N,A,B:over(GOLD(P,N,A,B),edge(np.maximum(ell(P[...,0],P[...,1]-1.41,.070,.085),.88-P[...,2]),.01),gem('e02848')(P,N,A,B)),(28,28),bones='chest')
    # arms
    tag('arm'); ar=limb([(.60,1.70,-.02),(.79,1.66,.0),(1.00,1.55,.0),(1.17,1.40,.02),(1.25,1.27,.09),(1.255,1.13,.21),(1.235,1.0,.33),(1.22,.92,.40)],[.14,(.225,.24),(.245,.25),(.215,.22),(.205,.205),(.225,.225),(.185,.185),(.13,.13)]); m.surf(carve(ar,((1.05,1.62,.22),(.16,.16,.14),.045),((1.26,1.32,-.12),(.10,.10,.10),.04)),14,13,G,(36,44),bones=['uL']*7+['dL']*7,twin=True)
    m.surf(limb([(1.215,1.30,-.10),(1.235,1.27,-.17),(1.23,1.21,-.215)],[(.09,.09),(.06,.07),.004],ref=(1,0,0)),8,3,G,(16,20),bones='dL',twin=True)
    m.surf(limb([(1.252,1.115,.225),(1.247,1.081,.255),(1.235,.999,.327),(1.230,.965,.357)],[(.222,.222),(.240,.240),(.222,.222),(.196,.196)],cap=False),16,5,lambda P,N,A,B:over(over(GOLD(P,N,A,B),edge(np.abs(np.abs(B-.5)-.30)-.03,.02),rgb('985410')),edge(np.hypot((((A*8)%1)-.5)*1.5,(B-.5)*1.6)-.20,.05),gem('38a8f0')(P,N,A,B)),(48,20),bones='dL',twin=True)
    # hands: palm with a heel and knuckles, four fingers in three joints, a thumb across
    W_=V(1.222,.925,.395); D_=norm(V(-.04,-.72,.69)); X_=V(1,0,0); K_=norm(np.cross(X_,D_)); K_=K_ if K_[2]>0 else -K_      # D: along the hand, K: back of the hand (forward and up)
    at_=lambda x,d,k=0.:W_+X_*x+D_*d+K_*k; tag('hand'); pm=limb([at_(0,-.05),at_(0,.02),at_(0,.13),at_(-.005,.24),at_(-.005,.31),at_(-.005,.335)],[(.105,.095),(.125,.095),(.175,.098),(.190,.080),(.165,.060),(.08,.02)],ref=K_); back=lambda P,N,A,B:over(over(SK(P,N,A,B),smooth(.45,.0,B)*smooth(-.2,.4,cos(2*pi*A))*.85,G(P,N,A,B)),edge(np.abs(((P[...,0]-1.225+.19)*10.5)%1-.5)-.06,.08)*smooth(.55,.8,B)*smooth(.2,.7,cos(2*pi*A))*.35,rgb('a85068'))
    m.surf(carve(pm,*[(at_(x,.27,.07),(.038,.05,.05),.026) for x in(-.140,-.050,.042,.132)],(at_(-.10,.10,-.09),(.08,.09,.06),.03),(at_(0,.17,-.10),(.07,.06,.05),-.02)),16,9,back,(32,24),bones='hL',twin=True)
    def finger(x,sp,L,w,b='hL',base=None,bend=(.05,-.05,-.20,-.36),cl=.12):
        p0=at_(x,.25,.012) if base is None else base; dx=X_*sp; q=[p0,p0+(D_+dx)*L*.40+K_*bend[0]*.6,p0+(D_*.92+dx*.95)*L*.74+K_*bend[1],p0+(D_*.78+dx*.85)*L*1.05+K_*bend[2],p0+(D_*.72+dx*.8)*L*1.13+K_*(bend[2]-.03)]; f=limb(q,[(w,w),(w*.92,w*.92),(w*.96,w*.94),(w*.78,w*.74),.004],ref=K_); c=[q[1],q[2]]; m.surf(carve(f,(c[0]+K_*w*.8,(w*1.2,)*3,.010),(c[1]+K_*w*.8,(w*1.2,)*3,.009)),10,10,lambda P,N,A,B:over(SK(P,N,A,B),edge(np.minimum(np.abs(B-.36),np.abs(B-.66))-.006,.03)*smooth(0,.8,cos(2*pi*A))*.45,rgb('a04c64')),(12,24),bones=b,twin=True); e=q[3]; m.surf(limb([e+K_*w*.18,e+(D_*.62+dx*.6)*cl*.62-K_*.030+K_*w*.2,e+(D_*.85+dx*.6)*cl-K_*.105],[(w*.56,w*.50),(w*.42,w*.40),.003],ref=K_),7,4,IV,(8,12),bones=b,twin=True,fine=1)
    finger(-.135,-.16,.27,.054); finger(-.047,-.04,.31,.056); finger(.044,.07,.30,.054); finger(.128,.20,.25,.048)
    th=at_(-.135,.07,-.02); q=[th,th+V(-.10,-.05,.09),th+V(-.165,-.13,.17),th+V(-.175,-.215,.235),th+V(-.174,-.235,.25)]; m.surf(limb(q,[(.070,.070),(.066,.066),(.058,.058),(.046,.046),.004],ref=K_),10,8,SK,(20,28),bones='hL',twin=True); m.surf(limb([q[3],q[3]+V(-.005,-.06,.045),q[3]+V(.005,-.145,.055)],[.032,.024,.003],ref=K_),7,4,IV,(8,12),bones='hL',twin=True,fine=1)
    # legs
    tag('leg'); m.surf(carve(limb([(.34,.92,-.02),(.46,.74,.03),(.52,.54,.04),(.515,.36,-.02),(.495,.22,-.05),(.49,.15,-.04)],[.20,(.36,.40),(.36,.40),(.27,.29),(.175,.185),(.14,.15)]),((.56,.60,.38),(.18,.18,.14),.05)),14,9,G,(36,32),bones=['legL']*8+['fL']*2,twin=True)
    def ft(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); z=np.interp(v,[0,.06,.2,.4,.65,.85,1],[-.24,-.215,-.12,.10,.40,.60,.68]); w=np.interp(v,[0,.06,.2,.4,.65,.85,1],[.004,.10,.145,.150,.195,.215,.13]); h=np.interp(v,[0,.06,.2,.4,.65,.85,1],[.004,.10,.17,.165,.110,.080,.045]); a=2*pi*u; c=cos(a); s=sin(a); return np.stack([.49+.10*np.clip(z+.1,0,1)+w*s,np.where(c>0,.075-.070*np.clip(c,0,1)**.6,.075-h*c),z],-1)
    m.surf(ft,14,10,lambda P,N,A,B:over(SK(P,N,A,B),smooth(.10,-.12,P[...,2])*smooth(.07,.14,P[...,1]),G(P,N,A,B)),(32,36),bones='fL',twin=True); s=None
    for x,sp,L,w in((-.150,-.10,.20,.062),(-.052,.0,.25,.064),(.050,.10,.25,.062),(.150,.22,.20,.056)):
        b=V(.565+x,.075,.60); d=V(sp,0,1); m.surf(limb([b,b+d*L*.5+V(0,.030,0),b+d*L*.95-V(0,.012,0),b+d*L*1.12-V(0,.02,0)],[(w,.055),(w*1.02,.056),(w*.95,.048),.005],ref=(0,1,0)),9,6,lambda P,N,A,B:over(SK(P,N,A,B),edge(np.abs(B-.48)-.01,.04)*smooth(0,.8,N[...,1])*.4,rgb('a04c64')),(20,24),bones='fL',twin=True); e=b+d*L; m.surf(limb([e+V(0,.012,0),e+d*.09+V(0,-.004,0),e+d*.17-V(0,.055,0)],[(.036,.030),(.028,.024),.003],ref=(0,1,0)),7,4,IV,(8,12),bones='fL',twin=True,fine=1)
    tag('tail'); m.surf(limb([(0,.62,-.50),(0,.42,-.88),(.0,.25,-1.25),(.05,.20,-1.60),(.13,.42,-1.96),(.12,.74,-2.10),(.06,.95,-2.06)],[.20,.155,.125,.095,.066,.040,.006],ref=(1,0,0)),12,22,lambda P,N,A,B:over(over(SK(P,N,A,B),edge(np.abs(((B*34+.04*sin(A*2*pi*3))%1)-.5)-.10,.12)*.45,rgb('a04862')),smooth(.10,.0,B),G(P,N,A,B)),(16,84),bones=['t1']*8+['t2']*8+['t3']*7)
    # cape: hangs out of the ruff itself, well clear of his back, behind the arms, split round the tail, with folds and a fur hem
    TOP,FORK,LOW=2.07,1.16,.38; wide=lambda y:np.interp(y,[.38,.8,1.2,1.6,1.86,2.07],[1.16,1.13,1.04,.90,.76,.63]); slit=lambda y:.50*np.sqrt(np.clip((FORK-y)/(FORK-LOW),0,1))**1.3
    def cl(x,y): q=x/wide(y); k=np.interp(y,[.38,.8,1.1,1.45,1.75,1.92,2.07],[1.12,1.06,1.01,.95,.875,.80,.72]); z=-k+np.abs(q)**2.6*np.interp(y,[.38,1.2,1.9],[.20,.24,.22])-.045*cos(q*pi*5)*np.clip((TOP-y)/1.5,0,1)**.8*(1-.3*np.abs(q)); return np.stack([x,y,z],-1)
    def cb(y):      # which piece of the chain cloth at this height hangs on
        for b,lo,up in((.72,'c4','c3'),(1.05,'c3','c2'),(1.40,'c2','c1'),(1.72,'c1','chest')):
            if y<b+.17: w=float(smooth(b-.17,b+.17,y)); return lo if w<.01 else (lo,up,w)
        return 'chest'
    tag('cape'); vel=velvet('c02038','f05468','6c0c24'); lining=velvet('7c1838','a83858','4c0820'); cpt=lambda P,N,A,B:over(vel(P,N,A,B),smooth(.45,-.6,cos(P[...,0]/wide(P[...,1])*pi*5))*.55,rgb('5c0820'))
    Y0=np.array([.38,.52,.66,.80,.93,1.05,FORK]); Y1=np.array([FORK-.018,1.29,1.43,1.57,1.71,1.88,TOP])
    for n_,Y,sd,tx in((20,Y1,0,(48,20)),(10,Y0,1,(24,24)),(10,Y0,-1,(24,24))):
        def cp(u,v,Y=Y,sd=sd): u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); y=Y[0]+(Y[-1]-Y[0])*v; w=wide(y); return cl(w*(1-2*u) if not sd else (slit(y)+(w-slit(y))*(1-u) if sd>0 else -(slit(y)+(w-slit(y))*u)),y)
        r=(Y-Y[0])/(Y[-1]-Y[0]); B_=[cb(y) for y in Y]; m.surf(cp,n_,6,cpt,tx,bones=B_,sym=False,rows=r); m.surf(cp,n_,6,lining,(tx[0]//2,12),bones=B_,sym=False,flip=True,rows=r)
    ys=[.38,.50,.66,.82,.97,1.09]; half=[cl(np.array(slit(LOW)+(wide(LOW)-slit(LOW))*a),np.array(LOW)) for a in(1,.84,.68,.52,.36,.20,.06)]+[cl(np.array(slit(y)),np.array(y)) for y in ys[1:]]; pts=half+[cl(np.array(0.),np.array(FORK))]+[p*V(-1,1,1) for p in half[::-1]]; nr=len(pts)-1
    m.surf(limb(pts,[.055]+[.066]*(nr-1)+[.055],ref=(0,0,-1)),8,nr,lambda P,N,A,B:ermine(n=2)(P,N,B,A),(20,88),bones=[cb(p[1]) for p in pts])
    for s_ in(1,-1): m.surf(limb([cl(np.array(s_*wide(y)),np.array(y)) for y in np.linspace(LOW,TOP,12)],[.050]*12,ref=(0,0,-1)),7,11,fur('faf4f0','ffffff','c0b4c8',12,20),(8,32),bones=[cb(y) for y in np.linspace(LOW,TOP,12)])
    m.tag['end']=len(m.lists.get('main',[])); be=ball((.250,2.705,.735),(.128,.135,.090),ref=(.36,.16,1)); c_=V(.250,2.705,.735)
    for n_,pt in(('ko',crossed),('whirl',whirl(0)),('whirl2',whirl(.5))): m.cur=n_; m.surf(lambda u,v:c_+(be(u,v)-c_)*1.09,12,9,pt,(24,24),bones='head',twin=True,sym=False)      # beaten; dazed
    m.cur='main'; return m
def clash(m,A,B,anims=None,every=1):
    """how deep points of the parts in A go into the closed parts in B, for every frame of every move: {move: [depth...]}"""
    from scipy.spatial import cKDTree
    T=m.tag; ks=list(T); L=m.lists['main']; m._normals(L); end=lambda n:T[ks[ks.index(n)+1]]
    def pts(ns,M):
        P=[];N=[]
        for n in ns:
            for q in L[T[n]:end(n)]:
                p=q['P']; nn=q.get('N0',q.get('N')); w=np.asarray(q['w'],float)[:,None,None]; b0,b1=np.asarray(q['b0']),np.asarray(q['b1']); R,t=M[:,:3],M[:,3]; f=lambda b,v,k:np.einsum('ric,rcd->rid',v,R[b])+(t[b][:,None] if k else 0); P.append((f(b0,p,1)*(1-w)+f(b1,p,1)*w).reshape(-1,3)); N.append((f(b0,nn,0)*(1-w)+f(b1,nn,0)*w).reshape(-1,3))
        return np.concatenate(P),np.concatenate(N)
    out={}
    for a in m.anims:
        if anims and a[0] not in anims: continue
        r=[]
        for M in a[1][::every]: p,_=pts(A,M); b,n=pts(B,M); d,i=cKDTree(b).query(p); h=((p-b[i])*n[i]).sum(1); r.append(max(0,-(h[d<.30]).min()) if (d<.30).any() else 0)
        out[a[0]]=np.round(r,3)
    return out

def settled(f):
    """the lively moves; whoever stands or walks has his lowest point just on the ground in every picture. knocked out they lie on their back or are pressed flat: no limb may then reach further out than the body does, or it would be in the ground"""
    import functools,life
    @functools.wraps(f)
    def g(at):
        m=life.lively(f(at),f.__name__); Q=[q for q in m.lists.get('main',[]) if q.get('w') is not None]
        if not Q or m.anims[-1][0]!='ko': return m
        R=np.concatenate([np.asarray(q['P'])[...,1].ravel() for q in Q]); g0=R.min()
        for i,(n,A,l) in enumerate(m.anims[:-1]):
            on=dict(sit=1,idle=1,stand=1,walk=1,roll=1,run=0).get(n)
            if on is None or (f.__name__,n)==('mouse','walk'): on=0 if n=='walk' else None
            if on is None: continue
            A=np.array(A,float)
            for k in range(len(A)):
                r,t=A[k][:,:3,1],A[k][:,3,1]; y=9.
                for q in Q: w=np.asarray(q['w'],float)[:,None]; h=lambda b:np.einsum('ric,rc->ri',q['P'],r[b])+t[b][:,None]; y=min(y,(h(np.asarray(q['b0']))*(1-w)+h(np.asarray(q['b1']))*w).min())
                A[k][:,3,1]+=g0-y if on else max(0,g0-y)
            m.anims[i]=(n,A,l)
        n,A,l=m.anims[-1]; A=np.array(A,float); lo,hi=min(0,R.min()),R.max()
        for k in range(len(A)):
            r,t=A[k][:,:3,1],A[k][:,3,1]; Y=[]
            for q in Q: w=np.asarray(q['w'],float)[:,None]; h=lambda b:np.einsum('ric,rc->ri',q['P'],r[b])+t[b][:,None]; Y.append((h(np.asarray(q['b0']))*(1-w)+h(np.asarray(q['b1']))*w).ravel())
            Y=np.concatenate(Y); up,dn=max(0,lo-Y.min()),max(0,Y.max()-hi) if k>12 else 0; A[k][:,3,1]+=up-dn
        m.anims[-1]=(n,A,l); return m
    return g
for n_ in 'mouse crow robo spider dog crab puffer frog bat'.split(): globals()[n_]=settled(globals()[n_])
