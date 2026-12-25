"""Shaggy for the modern version, sculpted anew after his photos: one smooth body instead of parts, real eyes behind real lids, tall ears, a thin blaze, white only on his two whisker puffs, black below the mouth, a white scarf of fur on the chest, slim legs and white paws. Every corner knows how long the fur is there and which way it is combed.
python3 cat2.py out_dir   (needs: pip install scikit-image xatlas pyfqmr meshoptimizer)"""
import modern as MO,phone,hd,cast3,kit,os,sys,struct,time
import numpy as np
from numpy import sin,cos,pi
from kit import noise as kn,rgb
VOX=float(os.environ.get('VOX','.0085')); TRIS=int(os.environ.get('TRIS','11000')); TEX=int(os.environ.get('TEX','2048'))
A=lambda *v:np.array(v,np.float32)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smin(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r,yaw=0,pitch=0,roll=0):
    q=P-A(*c)
    if yaw or pitch or roll: q=q@kit.rot(pitch,yaw,roll).astype(np.float32)
    r=A(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(P,a,b,ra,rb):
    a,b=A(*a),A(*b); d=b-a; t=np.clip(((P-a)@d)/float(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def chain(P,L,R,k=.02):
    o=None
    for a,b,ra,rb in zip(L[:-1],L[1:],R[:-1],R[1:]): d=cone(P,a,b,ra,rb); o=d if o is None else smin(o,d,k)
    return o
# ------------------------------------------------------------------ the shape. x >= 0: his left half; the other one is its mirror image
C=A(0,1.055,.40); E=C+A(.143,-.004,.176); RE_=.124; GZ=nrm(A(.24,.02,1.))                  # head, eyeball, where the eye points
NO=C+A(0,-.082,.362)                                                                       # nose
EU=nrm(np.cross(A(0,1,0),GZ)); EV=np.cross(GZ,EU)
def eyeloc(P): q=P-E; return q@EU,q@EV,q@GZ
def almond(P,grow=0.):
    """<0 within the opening of the lids: a clean round line, the outer end a little higher"""
    x,y,z=eyeloc(P); a=.05; X=x*cos(a)+y*sin(a); Y=-x*sin(a)+y*cos(a); w=.100+grow; h=np.where(Y>0,.071,.082)+grow; k0=np.hypot(X/w,Y/h); k1=np.hypot(X/(w*w),Y/(h*h)); return k0*(k0-1)/np.maximum(k1,1e-6)*.9
EAR0,EAR1=C+A(.196,.190,-.045),C+A(.312,.535,-.075); EUP=nrm(EAR1-EAR0); EFW=nrm(A(.36,-.05,1.)-EUP*(A(.36,-.05,1.)@EUP)); ESD=np.cross(EUP,EFW); ELEN=float(np.linalg.norm(EAR1-EAR0))
def earloc(P): q=P-EAR0; return q@ESD,q@EUP/ELEN,q@EFW                                         # across, up (0..1), forward
def ear(P):
    s,t,f=earloc(P); tt=np.clip(t,-.35,1.); w=.146*np.clip(1-tt,0,1)**.62*(1+.10*sin(np.clip(tt,0,1)*pi))+.004; w=np.where(t<0,.146+.10*t,w); s0=.030*sin(np.clip(tt,0,1)*2.4); x=(s-s0)/np.maximum(w,.02); bowl=-.062*(1-np.clip(tt,0,1)*.6)*np.clip(1-x*x,-.6,1)+.030                       # hollow in front
    th=.017*(1-.45*np.clip(tt,0,1)); d=smax(np.abs(f-bowl)-th,(np.abs(s-s0)-w)*.85,.018); return np.where(t>1,np.maximum(d,np.linalg.norm(P-EAR1,axis=-1)-.004),d)*.80
def head(P):
    d=ell(P,C+A(0,.045,-.030),(.338,.290,.298)); d=smin(d,ell(P,C+A(.156,-.082,.035),(.180,.144,.180)),.17); d=smin(d,ell(P,C+A(.115,.150,.120),(.150,.090,.130)),.10)
    d=smin(d,cone(P,C+A(0,.030,.225),C+A(0,-.070,.318),.074,.050),.09); jaw=ell(P,C+A(0,-.196,.215),(.092,.050,.100)); d=smin(d,jaw,.06)                                      # bridge of the nose; the lower jaw stays small and lies behind the puffs
    d=smin(d,ell(P,E-GZ*.004,(RE_+.022,)*3),.060); d=smin(d,puff(P),.030); d=smax(d,-ell(P,C+A(0,-.150,.372),(.010,.075,.040)),.016)                                                                            # the groove below the nose
    return d
def puff(P): return ell(P,C+A(.057,-.146,.292),(.086,.066,.076),yaw=18)
def neck(P): return chain(P,[(0,.640,.150),(0,.800,.265),(0,.930,.340)],[.222,.208,.190])
def torso(P):
    d=ell(P,(0,.580,.125),(.252,.250,.272)); d=smin(d,ell(P,(0,.570,-.110),(.256,.232,.310)),.16); d=smin(d,ell(P,(0,.580,-.320),(.246,.238,.235)),.16); d=smin(d,neck(P),.13); d=smin(d,ell(P,(0,.660,.300),(.196,.215,.138)),.12); return d
FL=[(.128,.560,.190),(.146,.430,.220),(.160,.290,.230),(.166,.170,.244),(.169,.080,.260)]; HL=[(.138,.560,-.285),(.166,.420,-.230),(.180,.315,-.290),(.190,.205,-.380),(.192,.120,-.374),(.192,.065,-.333)]
def foot(P,x,z,l,w=.080):
    d=ell(P,(x,.054,z),(w,.054,l)); f=z+l*.66
    for i in range(4): u=(i-1.5)/1.5; d=smin(d,ell(P,(x+u*w*.68,.037,f+.028*(1-u*u)),(.0225,.038,.042),yaw=u*14),.007)
    return smax(d,-(P[...,1]-.004),.012)
def fleg(P): d=chain(P,FL,[.108,.094,.074,.064,.063],.08); d=smin(d,ell(P,(.140,.560,.185),(.096,.170,.130)),.08); return smin(d,foot(P,.171,.296,.098),.045)
def hleg(P): d=smin(ell(P,(.140,.490,-.285),(.120,.206,.205),pitch=-14),chain(P,HL,[.102,.120,.090,.060,.056,.058],.07),.08); return smin(d,foot(P,.193,-.292,.112),.045)
TL=[(0,.630,-.440),(0,.645,-.560),(0,.690,-.700),(0,.800,-.825),(0,.950,-.895),(0,1.110,-.895),(0,1.250,-.830),(0,1.350,-.735)]; TR=[.062,.058,.058,.061,.065,.066,.056,.024]
def flow(L,R,n=22):
    """the same line in many small steps, so that no bend has a corner"""
    from scipy.interpolate import CubicSpline as cs; L=np.array(L,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); t=np.linspace(0,s[-1],n); return [tuple(p) for p in cs(s,L)(t)],list(cs(s,R)(t))
TL,TR=flow(TL,TR)
def tail(P): return chain(P,TL,TR,.03)
def groups(P): return dict(head=head(P),ear=ear(P),torso=torso(P),fl=fleg(P),hl=hleg(P),tail=tail(P))
def body(P,g=None,cut=1):
    g=g or groups(P); d=smin(g['torso'],g['fl'],.10); d=smin(d,g['hl'],.11); d=smin(d,g['tail'],.07); d=smin(d,g['head'],.075); d=smin(d,g['ear'],.045)
    if cut: x,y,z=eyeloc(P); d=smax(d,-smax(almond(P),-(z+.0),.004),.010)
    return d
def grid(f,lo,hi,v):
    n=[int(math_ceil((h-l)/v))+1 for l,h in zip(lo,hi)]; ax=[l+v*np.arange(k,dtype=np.float32) for l,k in zip(lo,n)]; o=np.empty(n,np.float32)
    for i in range(0,n[0],8): P=np.stack(np.meshgrid(ax[0][i:i+8],ax[1],ax[2],indexing='ij'),-1); o[i:i+8]=f(P)
    return o
def math_ceil(x): return int(np.ceil(x-1e-6))
def grad(f,P,e=.0015): P=np.asarray(P,np.float32); return nrm(np.stack([f(P+A(*(e if i==j else 0 for j in range(3))))-f(P-A(*(e if i==j else 0 for j in range(3)))) for i in range(3)],-1))
def mesh(f,lo,hi,v,tris,half=True):
    from skimage.measure import marching_cubes as mc; import pyfqmr
    d=grid(f,lo,hi,v); P,F,_,_=mc(d,0.); P=P*v+np.array(lo); F=F[:,::-1]; s=pyfqmr.Simplify(); s.setMesh(P.astype(np.float64),F.astype(np.int32)); s.simplify_mesh(target_count=tris,aggressiveness=3,preserve_border=half,verbose=False); P,F,_=s.getMesh(); P=P.astype(np.float32); e=P[:,0]<1e-4 if half else np.zeros(len(P),bool)
    for _ in range(3): P=P-(f(P)[:,None]*grad(f,P)*.8); P[e,0]=0
    N=grad(f,P); N[e,0]=0; N=nrm(N); t=P[F]; a=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); k=np.linalg.norm(a,axis=1)>1e-10; F=F[k]; a=a[k]; w=(a*N[F].mean(1)).sum(1)<0; F[w]=F[w][:,::-1]; return P,F,N
# ------------------------------------------------------------------ his coat
def along_tail(P): L=np.array(TL); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); b=np.full(P.shape[:-1],9.); o=np.zeros(P.shape[:-1]); D=np.zeros(P.shape)
def tailparam(P):
    L=np.array(TL,float); l=np.linalg.norm(np.diff(L,axis=0),axis=1); s=np.concatenate([[0],np.cumsum(l)]); best=np.full(P.shape[:-1],9.); o=np.zeros(P.shape[:-1]); D=np.zeros(P.shape)
    for i in range(len(l)): d=(L[i+1]-L[i])/l[i]; t=np.clip((P-L[i])@d,0,l[i]); q=np.linalg.norm(P-L[i]-t[...,None]*d,axis=-1); k=q<best; best=np.where(k,q,best); o=np.where(k,(s[i]+t)/s[-1],o); D=np.where(k[...,None],d,D)
    return o,D
def which(P):
    g=groups(P); n=list(g); D=np.stack([g[k] for k in n],-1); w=np.exp(-(D-D.min(-1,keepdims=True))/.020); w/=w.sum(-1,keepdims=True); return {k:w[...,i] for i,k in enumerate(n)},g
def comb(P,N,full=0):
    """which way the hairs lie"""
    w,_=which(P); q=P-NO; hd_=nrm(q+A(0,.02,-.06)); hd_=nrm(hd_+A(0,-.75,0)*sm(.16,-.02,q[...,1])[...,None]*sm(.08,.24,np.abs(P[...,0]))[...,None]); er=np.broadcast_to(EUP,P.shape)+ESD*np.sign(earloc(P)[0])[...,None]*.25; fr=sm(.05,.22,P[...,2]); to=nrm(np.stack([0*fr,-.35-.9*fr,-1.+1.05*fr],-1)); lg=np.broadcast_to(nrm(A(0,-1,-.22)),P.shape); _,tl=tailparam(P)
    d=hd_*w['head'][...,None]+er*w['ear'][...,None]+to*w['torso'][...,None]+lg*(w['fl']+w['hl'])[...,None]+tl*w['tail'][...,None]; pw=sm(.09,.05,P[...,1])[...,None]; d=d*(1-pw)+A(0,-.35,.9)*pw; d=d-N*(d*N).sum(-1,keepdims=True); return (nrm(d+1e-6),np.linalg.norm(d,axis=-1)) if full else nrm(d+1e-6)
def wisps(P,Cm,f=60.,s=0,st=.10):
    """noise drawn out along the hairs"""
    q=P-Cm*((P*Cm).sum(-1,keepdims=True))*(1-st); return kn(q,f,s)
def white(P,N,Cm):
    """>0 where he is white"""
    x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; X,Y,Z=x-C[0],y-C[1],z-C[2]; e=(wisps(P,Cm,34,3)-.5)*.030+(wisps(P,Cm,90,5)-.5)*.016; w,g=which(P); hd_=(w['head']>.35)&(z>.45); L=[]
    bl=.003+.022*sm(.165,.02,Y)+.034*sm(.02,-.085,Y); L.append(np.where(hd_&(Y>-.110)&(Y<.175),(bl-x)*1.0+e*.35,-1))                                             # blaze: thin above, wider at the nose
    L.append(np.where(hd_,.006-puff(P)+e*.25-3.*np.maximum(0,-.196-Y),-1))                                                                        # the two puffs, nothing below them
    top=.905-.35*np.maximum(0,.33-z)-.55*x; low=.525+.75*np.maximum(0,x-.02)+.28*np.maximum(0,.30-z); nk=(z>.115+.30*np.maximum(0,.70-y))&(w['fl']<.75)&(w['head']<.80); L.append(np.where(nk,np.minimum(np.minimum(top-y,y-low),(z-.135)*.9)+e*1.2,-1))      # scarf
    L.append(np.where(z>0,.150-y,.140+.10*sm(-.36,-.30,z)-y)+e*.9)                                                        # paws
    L.append(np.where((w['torso']>.45)&(z<.30)&(z>-.42),np.minimum(np.minimum(.470-y,.215-x),np.minimum((z+.40)*.6,(.30-z)*.9))+e*1.3,-1))      # his belly
    t,_=tailparam(P); L.append(np.where(w['tail']>.5,(t-.86)*1.1+e*1.6,-1)); return np.max(np.stack(L,-1),-1)
def length(P,N):
    """0..1"""
    w,g=which(P); x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]; X,Y,Z=x,y-C[1],z-C[2]; cheek=sm(.17,.30,X)*sm(.10,-.06,Y)*sm(-.32,-.22,Y); hf=.17+.17*sm(.20,-.10,Z)+.66*cheek; mz=np.minimum(sm(.0,.10,np.linalg.norm(P-NO,axis=-1)-.035),1); hf=hf*(.30+.70*sm(.02,.18,np.linalg.norm(P-(C+A(0,-.10,.33)),axis=-1)-.05)); ey=almond(P); ex,ey_,ez=eyeloc(P); hf=np.where(ez>0,hf*np.clip((ey-.010)/.030,0,1),hf)*mz; under=sm(-.17,-.24,Y); hf=hf*(1-under)+.40*under
    s,t,f=earloc(P); inn=(N@EFW>.15); tuft=sm(.55,.05,t)*sm(.115,.03,np.abs(s+.045)); ef=np.where(inn,.07+.75*tuft,.17)*np.clip((1.02-t)*6,.25,1); bib=sm(.16,.27,z)*sm(.40,.50,y); tf=np.maximum(.33+.10*sm(.55,.42,y),bib*1.); lf=np.clip(.18+.24*sm(.02,-.05,z-np.where(z>0,.235,-.36))*sm(.10,.2,y)+.16*sm(.38,.52,y),0,1); tp,_=tailparam(P); tt=(.38+.40*sm(.05,.5,tp))*np.clip((1.0-tp)*9+.35,0,1); o=hf*w['head']+ef*w['ear']+tf*w['torso']+lf*(w['fl']+w['hl'])+tt*w['tail']; pad=sm(.016,.006,y); return np.clip(np.where(y<.11,np.minimum(o,.07),o)*(1-pad),0,1)
def coat(P,N):
    Cm=comb(P,N); w,g=which(P); a=wisps(P,Cm,46,1); b=wisps(P,Cm,120,2,.07); q=kn(P,7,4); blk=rgb('141318')+(rgb('35343d')-rgb('141318'))*np.clip((a-.42)*2.2,0,1)[...,None]*.8; blk=blk*(1-.45*np.clip((.45-b)*3,0,1))[...,None]+rgb('3a3942')*np.clip((b-.66)*3,0,1)[...,None]*.5; blk=blk+(rgb('1a1716')-rgb('121115'))*(np.clip((q-.55)*3,0,1)*.5)[...,None]
    wh=rgb('fbf8f3')*(1-.13*np.clip((.45-b)*3,0,1))[...,None]*(1-.06*np.clip((q-.5)*3,0,1))[...,None]; m=sm(-.004,.004,white(P,N,Cm))[...,None]; c=blk*(1-m)+wh*m
    s,t,f=earloc(P); inn=sm(.05,.35,N@EFW)*sm(.03,.12,t)*sm(.0,.022,(.138*np.clip(1-t,0,1)**.62-np.abs(s-.030*sin(np.clip(t,0,1)*2.4))))*w['ear']; pk=rgb('c99a92')*(1-.35*sm(.3,-.05,t))[...,None]; c=c*(1-inn[...,None])+pk*inn[...,None]; tuft=inn*sm(.50,.0,t)*sm(.12,.03,np.abs(s+.045)); c=c*(1-.85*tuft[...,None])+rgb('c9c4c2')*.85*tuft[...,None]
    ez=eyeloc(P)[2]; rim=np.where(ez>0,sm(.050,.012,almond(P)),0)[...,None]; c=c*(1-rim)+rgb('08070a')*rim
    X,Y,Z=np.abs(P[...,0]),P[...,1]-C[1],P[...,2]-C[2]; ft=(Z>.22)&(w['head']>.4); lips=sm(.012,.003,np.abs(puff(P)-.0)+3*np.maximum(0,Y+.150))*(Y<-.150); gr=np.where(ft&(Y<-.095)&(Y>-.205),sm(.0085,.003,X),0); c=c*(1-.92*gr[...,None])+rgb('0c090b')*.92*gr[...,None]
    for dx,dy in((.040,-.118),(.066,-.126),(.090,-.128),(.052,-.143),(.078,-.150)): d=np.hypot(X-dx,Y-dy); k=np.where(ft,sm(.0055,.002,d),0)*.6; c=c*(1-k[...,None])+rgb('4a4448')*k[...,None]
    for bx,bz,rx,rz in((.171,.298,.033,.026),(.193,-.298,.033,.030)):
        d=np.hypot((P[...,0]-bx)/rx,(P[...,2]-bz)/rz)-1
        for i in range(4): u=(i-1.5)/1.5; f_=bz+(.090 if bz>0 else .105)*.70; d=np.minimum(d,np.hypot((P[...,0]-bx-u*.048)/.0145,(P[...,2]-f_-.026*(1-u*u))/.017)-1)
        k=sm(.25,-.05,d)*sm(.020,.010,P[...,1]); c=c*(1-k[...,None])+rgb('b57a78')*k[...,None]
    return np.clip(c,0,1)
def iris(P,state='open'):
    """the eyeball: a dark ring, green that turns golden round a tall round pupil, fine fibres, two lights"""
    x,y,z=eyeloc(P); x=x-.004; r=np.hypot(x,y); a=np.arctan2(y,x); R=.105; k=r/R; c=np.empty(P.shape); c[:]=rgb('d9d2c4'); fib=kn(np.stack([cos(a)*9,sin(a)*9,k*1.2],-1),2.2,3); fb2=kn(np.stack([cos(a)*22,sin(a)*22,k*2.5],-1),2.,5); g=rgb('58a820')+(rgb('ccE83c')-rgb('58a820'))*np.clip(1.25-k*1.1+(fib-.5)*.7,0,1)[...,None]; g=g+(rgb('e8c23a')-g)*(np.clip(1.15-k*1.55,0,1)*.75)[...,None]; g=g*(.72+.5*fb2)[...,None]; g=g*(1-.50*sm(.02,.08,y))[...,None]; g=g*(1+.35*sm(.0,-.07,y)*sm(1.,.6,k))[...,None]
    m=sm(1.03,.97,k)[...,None]; c=c*(1-m)+g*m; ring=np.exp(-((k-.98)/.085)**2)[...,None]; c=c*(1-.88*ring)+rgb('10180a')*.88*ring
    if state=='dizzy' or state=='dizzy2': th=a/(2*pi)+(.5 if state[-1]=='2' else 0); s=np.abs(((k*2.4-th)%1)-.5)*2; q=sm(.40,.60,s)[...,None]; c=rgb('eef2dc')*(1-q)+rgb('2c3a14')*q; return np.clip(c,0,1)
    p=np.hypot(x/.068,y/.076); q=sm(1.06,.96,p)[...,None]; c=c*(1-q)+rgb('050406')*q; h=sm(1.35,1.0,p)[...,None]*(1-q); c=c*(1-.45*h)
    for dx,dy,rx,ry,s in((-.030,.034,.027,.025,1.),(.032,-.036,.013,.012,.85)): q=sm(1.15,.80,np.hypot((x-dx)/rx,(y-dy)/ry))[...,None]*s; c=c*(1-q)+q
    return np.clip(c,0,1)
# ------------------------------------------------------------------ bones
def bones(P,names,side):
    w,g=which(P); x,y,z=P[...,0],P[...,1],P[...,2]; O={n:np.zeros(P.shape[:-1]) for n in names}; L='L' if side>0 else 'R'
    def seq(m,t,L_):
        """L_: bones and the places between them, softly"""
        r=1.; 
        for i,(b,c,s) in enumerate(L_):
            k=sm(c-s,c+s,t) if c is not None else 0.; O[b]+=m*r*(1-k); r=r*k
    ax=(y-.80)*.75+(z-.27)*.45; seq(w['torso'],ax,[('__',-.02,.10),('head',None,0)]) if 0 else None
    nk=sm(-.055,.075,(y-.835)*.80+(z-.300)*.45)*sm(.10,.20,z); O['head']+=w['torso']*nk; t=w['torso']*(1-nk); k1=sm(-.28,-.10,z); k2=sm(-.06,.12,z); O['hip']+=t*(1-k1); O['root']+=t*k1*(1-k2); O['chest']+=t*k1*k2; hk=sm(-.10,.03,(y-.835)*.80+(z-.300)*.45); O['head']+=w['head']*hk; O['chest']+=w['head']*(1-hk)
    _,et,_=earloc(P); q=sm(.10,.42,et); O['ear'+L]+=w['ear']*q; O['head']+=w['ear']*(1-q)
    seq(w['fl'],-y,[('chest',-.52,.075),('fu'+L,-.255,.060),('fd'+L,-.110,.030),('fp'+L,None,0)]); seq(w['hl'],-y+.0*z,[('hip',-.52,.09),('hu'+L,-.255,.060),('hd'+L,-.110,.030),('hp'+L,None,0)])
    tp,_=tailparam(P); seq(w['tail'],tp,[('t1',.27,.09),('t2',.44,.08),('t3',.62,.09),('t4',None,0)]) if 't4' in names else None; return np.stack([O[n] for n in names],-1)
def two(W,F,n_=2,P=None,names=()):
    """softened over the net, then the two strongest"""
    n=len(W); a=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); from scipy.sparse import coo_matrix as cm; M=cm((np.ones(len(a)*2),(np.concatenate([a[:,0],a[:,1]]),np.concatenate([a[:,1],a[:,0]]))),(n,n)).tocsr(); M.data[:]=1; dg=np.asarray(M.sum(1)).ravel()
    for _ in range(n_): W=.5*W+.5*(M@W)/np.maximum(dg,1)[:,None]
    if P is not None:      # where his two halves meet nothing may hang on a leg or an ear, or the seam opens when he lifts his arms
        k=sm(.0,.045,np.abs(P[:,0])); cut=np.zeros(n)
        for i,m in enumerate(names):
            if m[-1:]in'LR': cut+=W[:,i]*(1-k); W[:,i]*=k
        f=sm(-.12,.06,P[:,2]); W[:,names.index('chest')]+=cut*f; W[:,names.index('hip')]+=cut*(1-f)
    o=np.argsort(-W,1)[:,:2]; a,b=np.take_along_axis(W,o,1).T; return o[:,0],o[:,1],a/np.maximum(a+b,1e-9)
# ------------------------------------------------------------------ the picture of his skin
def unwrap(P,F,N,res,scale=None):
    import xatlas; a=xatlas.Atlas(); a.add_mesh(P.astype(np.float32),F.astype(np.uint32),N.astype(np.float32)); c=xatlas.ChartOptions(); c.max_cost=16.; c.normal_deviation_weight=.6; c.max_iterations=3; p=xatlas.PackOptions(); p.padding=6; p.resolution=res; p.bilinear=True; p.create_image=False; a.generate(c,p); v,f,uv=a[0]; return v,f.astype(int),uv
def bake(P,F,uv,N,W,H,fn,out,x0=0,y0=0,extra=None):
    """paints every dot of the picture that belongs to a face: fn(places, directions)"""
    T=uv[F]*A(W,H); D=np.linalg.norm(T.max(1)-T.min(1),axis=1); LP=[];LX=[];LN=[]
    for i in range(len(F)):
        t=T[i]; a=np.floor(t.min(0)-1.5).astype(int); b=np.ceil(t.max(0)+1.5).astype(int); X,Y=np.meshgrid(np.arange(a[0],b[0]),np.arange(a[1],b[1])); q=np.stack([X.ravel()+.5,Y.ravel()+.5],-1); e0,e1=t[1]-t[0],t[2]-t[0]; dt=e0[0]*e1[1]-e0[1]*e1[0]
        if abs(dt)<1e-9: continue
        d=q-t[0]; u=(d[:,0]*e1[1]-d[:,1]*e1[0])/dt; v=(e0[0]*d[:,1]-e0[1]*d[:,0])/dt; pad=1.6/max(np.sqrt(abs(dt)),.6); k=(u>-pad)&(v>-pad)&(u+v<1+pad)
        if not k.any(): continue
        u,v=u[k][:,None],v[k][:,None]; LP.append(P[F[i,0]]*(1-u-v)+P[F[i,1]]*u+P[F[i,2]]*v); LN.append(N[F[i,0]]*(1-u-v)+N[F[i,1]]*u+N[F[i,2]]*v); inside=((u>=0)&(v>=0)&(u+v<=1)).ravel(); LX.append(np.concatenate([q[k].astype(int),inside[:,None].astype(int)],1))
    LP,LN,LX=np.concatenate(LP),nrm(np.concatenate(LN)),np.concatenate(LX); o=np.argsort(LX[:,2],kind='stable'); LP,LN,LX=LP[o],LN[o],LX[o]; col=np.concatenate([fn(LP[i:i+200000],LN[i:i+200000]) for i in range(0,len(LP),200000)]); k=(LX[:,0]>=0)&(LX[:,0]<W)&(LX[:,1]>=0)&(LX[:,1]<H); out[y0+LX[k,1],x0+LX[k,0],:3]=col[k]; out[y0+LX[k,1],x0+LX[k,0],3]=1
def ballmesh(n,m,rng=None):
    """part of a sphere round the direction the eye looks at: angles from it"""
    t=np.linspace(0,rng or 1.5,m)[:,None]; a=np.linspace(0,2*pi,n,endpoint=True)[None]; d=sin(t)[...,None]*(cos(a)[...,None]*EU+sin(a)[...,None]*EV)+cos(t)[...,None]*GZ*np.ones_like(a)[...,None]; I=np.arange(n*m).reshape(m,n); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]); return d.reshape(-1,3),F
def lid(state):
    """a lid is a piece of a slightly larger ball: how far down it reaches"""
    n,m=33,25; u=np.linspace(-1.12,1.12,n); v=np.linspace(0,1,m); U,V=np.meshgrid(u,v); a=.16; k=np.sqrt(np.clip(1-np.abs(U/1.12)**2.3,0,1)); top=1.02*k+.10; bot={'half':.12-.10*U**2,'shut':-.60*k-.04,'happy':-.60*k-.04,'ouch':-.60*k-.04}[state]; bot=np.where(state=='half',np.minimum(bot,top),bot) if state=='half' else -1.02*k-.10; Y=top*(1-V)+bot*V; X=U; X,Y=X*cos(a)-Y*sin(a),X*sin(a)+Y*cos(a); X=X*.93; Y=Y*.86; r=np.hypot(X,Y)+1e-9; t=np.arcsin(np.clip(r*.112/(RE_+.004)*.98,0,.999)); d=(sin(t)/r)[...,None]*(X[...,None]*EU+Y[...,None]*EV)+cos(t)[...,None]*GZ
    P=E+d*(RE_+.0045+.007*(1-(2*V-1)**6)[...,None]); I=np.arange(n*m).reshape(m,n); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]); P=P.reshape(-1,3).astype(np.float32); return P,F,nrm(d.reshape(-1,3)),np.stack([U.ravel(),V.ravel()],-1)
def lidpaint(state):
    def f(P,N):
        x,y,z=eyeloc(P); a=.16; X=(x*cos(a)+y*sin(a))/.112; Y=(-x*sin(a)+y*cos(a))/.100; b=kn(P,60,2); c=rgb('121115')*(.75+.6*b)[...,None]; ln=rgb('b9b4bc')
        if state=='shut': d=np.abs(Y+.34-.42*X*X)-.055; k=sm(.07,-.02,d)*sm(1.0,.80,np.abs(X))
        elif state=='happy': d=np.abs(Y-.28+.66*X*X)-.065; k=sm(.07,-.02,d)*sm(1.0,.84,np.abs(X))
        elif state=='ouch': d=np.abs(np.abs(Y)-.46*(.86-X)*.9)-.075; k=sm(.07,-.02,d)*sm(.92,.80,np.abs(X))
        elif state=='cross': d=np.minimum(np.abs(X-Y),np.abs(X+Y))/1.414-.09; k=sm(.07,-.02,d)*sm(.80,.66,np.hypot(X,Y)); ln=rgb('e8e4ea')
        else: k=0*Y
        return c*(1-k[...,None])+ln*k[...,None]
    return f
def tubes(L,w0,w1,n=5,seg=9):
    V=[];F=[];N=[]
    for p0,p1,p2 in L:
        o=len(V); t=np.linspace(0,1,seg)[:,None]; p=(1-t)**2*A(*p0)+2*t*(1-t)*A(*p1)+t*t*A(*p2); d=nrm(np.gradient(p,axis=0)); s=nrm(np.cross(d,A(.1,1,.2))); u=np.cross(d,s)
        for i in range(seg):
            r=w0+(w1-w0)*t[i,0]
            for k in range(n): a=2*pi*k/n; q=s[i]*cos(a)+u[i]*sin(a); V.append(p[i]+q*r); N.append(q)
        for i in range(seg-1):
            for k in range(n): a,b,c,e=o+i*n+k,o+i*n+(k+1)%n,o+(i+1)*n+(k+1)%n,o+(i+1)*n+k; F+=[(a,b,c),(a,c,e)]
    return np.array(V,np.float32),np.array(F),np.array(N,np.float32)
def nosef(P):
    q=P-(NO+A(0,.004,.004)); x,y,z=q[...,0],q[...,1],q[...,2]; w=.047*(1+.30*np.clip(y/.03,-1.6,1)); d=ell(q,(0,0,0),(1,1,1)) if 0 else (np.sqrt((x/w)**2+(y/.031)**2+(z/.030)**2)-1)*.030; d=smax(d,-ell(P,NO+A(.024,-.006,.030),(.0085,.0065,.014),roll=-25),.006); return smax(d,-ell(P,NO+A(0,-.026,.032),(.003,.018,.012)),.006)
def make(path):
    t0=time.time(); J,An,rate=cast3.catrig(); names=list(J); T8=TEX; img=np.zeros((T8,T8,4),np.float32); lists={}; allV=[]
    say=lambda *a:print(*a,round(time.time()-t0,1),'s',flush=True)
    # places in the picture: the body takes the lower four fifths, eyes and small things the strip above
    strip=T8//5; bh=T8-strip
    def add(name,P,F,N,uv,b0,b1,w,cl,fl,Cm,lean):
        """uv 0..1 over the whole picture, y from above. his other half comes by itself"""
        V=np.concatenate([P,uv[:,:1],1-uv[:,1:],N,b0[:,None],b1[:,None],w[:,None],np.full((len(P),1),cl),np.broadcast_to(np.asarray(fl,float).reshape(-1,1),(len(P),1)),Cm,np.broadcast_to(np.asarray(lean,float).reshape(-1,1),(len(P),1))],1); lists.setdefault(name,[]).append((V,F))
    sw=np.array([names.index(n[:-1]+'R') if n[-1]=='L' and n[:-1]+'R' in names else i for i,n in enumerate(names)])
    def both(name,P,F,N,uv,b0,b1,w,cl,fl,Cm,lean):
        add(name,P,F,N,uv,b0,b1,w,cl,fl,Cm,lean); M=A(-1,1,1); add(name,P*M,F[:,::-1],N*M,uv,sw[b0],sw[b1],w,cl,fl,Cm*M,lean)
    one=lambda P,b:(np.full(len(P),names.index(b)),np.full(len(P),names.index(b)),np.ones(len(P)))
    P,F,N=mesh(body,(0,-.03,-1.03),(.56,1.72,.88),VOX,TRIS); say('body',len(P),len(F)); v,f,uv=unwrap(P,F,N,2048); say('unwrapped',len(v)-len(P),'at seams'); P,N=P[v],N[v]; F=f; asp=uv.max(0); uv=uv/asp if asp.max()>1.5 else uv; uv=uv*A(1,bh/T8)*.998+A(.001,strip/T8)
    W=bones(P,names,1); u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True); inv=inv.ravel(); i0=np.zeros(len(u),int); i0[inv]=np.arange(len(P)); b0,b1,w=[q[inv] for q in two(W[i0],inv[F],2,P[i0],list(names))]; Cm,cl_=comb(P,N,1); fl=length(P,N); lean=np.clip(.55+.30*sm(.25,.7,fl),0,1)*sm(.10,.50,cl_); fl=fl*(.45+.55*sm(.05,.45,cl_)); both('main',P,F,N,uv,b0,b1,w,MO.FUR,fl,Cm,lean); say('bones')
    bake(P,F,uv,N,T8,T8,coat,img); say('coat')
    # the strip: squares of its height
    def patch(k,P,F,N,q,fn,w=1.): u=q*A(strip*w-8,strip-8)/T8+A(k*strip+4,4)/T8; bake(P,F,u,N,T8,T8,fn,img); return u
    P,F,N=mesh(nosef,tuple(NO-A(0,.055,.05)*A(0,1,1)),tuple(NO+A(.075,.055,.06)),.0022,900); q=(P-NO)[:,:2]*A(1/.075,-1/.11)+A(0,.5); u=patch(4,P,F,N,q,lambda P,N:(rgb('1d1719')*(.8+.5*kn(P,160,3))[...,None])*(1-.6*sm(.006,-.002,ell(P,NO+A(.024,-.006,.022),(.0085,.0065,.02),roll=-25)))[...,None],.5); both('main',P,F,N,u,*one(P,'head'),MO.WET,0*P[:,0],N*0+A(0,-1,0),0*P[:,0])
    eb,ef=ballmesh(41,20,1.30); eP=E+eb*RE_; bulge=.010*np.exp(-(np.linalg.norm(eP-E-GZ*RE_,axis=1)/.075)**2); eP=(eP+GZ*bulge[:,None]).astype(np.float32); eN=nrm(eb+0); eq=np.stack([(eP-E)@EU,-(eP-E)@EV],-1)/.26+.5; tex={}
    for k,s in((0,'open'),(1,'dizzy'),(2,'dizzy2')): tex[s]=patch(k,eP,ef,eN,eq,lambda P,N,s=s:iris(P,s))
    z=np.ones(len(eP)); hb=one(eP,'head'); dn=np.broadcast_to(A(0,-1,0),eP.shape)
    lu={}; 
    for k,s in enumerate(('half','shut','happy','ouch','cross')):
        lP,lF,lN,q=lid(s if s!='cross' else 'shut'); q=q/A(2.24,1)+A(.5,0); lu[s]=(lP,lF,lN,(q*A(strip*.46-8,strip*.5-8)+A((4.55+(k%3)*.46 if 0 else 3)*strip+4+(k%2)*strip*.5,4+(k//2)*strip*.34))/T8 if 0 else q)
    # five lids in two squares: each a third of a square high
    for k,s in enumerate(('half','shut','happy','ouch','cross')):
        lP,lF,lN,q=lu[s]; cw,ch=strip*.5,strip/3; u=(q*A(cw-8,ch-8)+A(3*strip+(k%2)*cw+4,(k//2)*ch+4))/T8; bake(lP,lF,u,lN,T8,T8,lidpaint(s),img); lu[s]=(lP,lF,lN,u)
    for s in shaggy_eyes(): 
        if s=='open' or s=='half': both(s,eP,ef,eN,tex['open'],*hb,MO.GLASS,z,dn,z)
        if s!='open': lP,lF,lN,u=lu[s]; both(s,lP,lF,lN,u,*one(lP,'head'),MO.FUR,0*lP[:,0]+.0,np.broadcast_to(A(0,-1,0),lP.shape),0*lP[:,0]+.8)
    B0=C+A(.050,-.140,.355); L=[]; r=np.random.RandomState(4)
    for i,(dy,ln,up,bk) in enumerate(((.020,.34,.060,.16),(.006,.40,.020,.14),(-.010,.38,-.045,.15),(-.024,.28,-.100,.18),(.014,.24,.095,.20))): s=B0+A(.010+.012*(i%2),dy,-.004*i); e=s+A(ln*.92,up-.05,-bk*ln*2.4); L.append((s,s+A(ln*.45,up*.9+.035,-bk*ln*.5),e))
    P,F,N=tubes(L,.0030,.0009); u=np.broadcast_to(A(4.75*strip,strip*.5)/T8,(len(P),2)); y0,x0=int(strip*.3),int(4.55*strip); img[y0:int(strip*.7),x0:min(T8,x0+int(strip*.4))]=(*rgb('f4f1ec'),1); both('whisk',P,F,N,u,*one(P,'head'),MO.FUR,0*P[:,0],np.broadcast_to(A(0,-1,0),P.shape),0*P[:,0])
    for s in('dizzy','dizzy2'): both(s,eP,ef,eN,tex[s],*hb,MO.GLASS,z,dn,z)
    lP,lF,lN,u=lu['cross']; both('cross',lP,lF,lN,u,*one(lP,'head'),MO.FUR,0*lP[:,0],np.broadcast_to(A(0,-1,0),lP.shape),0*lP[:,0])
    q0=np.array([C+A(*v) for v in((.012,-.192,.285),(.030,-.204,.335),(.058,-.226,.368),(.082,-.254,.376),(.096,-.284,.366))]); R0=np.array([(.024,.010),(.029,.012),(.032,.012),(.029,.010),(.0,.0)]); P=[];F=[];n=17; m_=17; tt=np.linspace(0,1,m_); from scipy.interpolate import CubicSpline as CS; q=CS(np.linspace(0,1,5),q0)(tt).astype(np.float32); R=[(float(np.interp(t,[0,.25,.5,.75],R0[:4,0]))*(1-np.clip((t-.72)/.28,0,1)**2.4)**.5+.0005,float(np.interp(t,[0,.25,.5,.75,1],[.010,.012,.012,.010,.006]))*(1-np.clip((t-.80)/.20,0,1)**2.4)**.5+.0004) for t in tt]
    for i,(c,rr) in enumerate(zip(q,R)):
        d=nrm(q[min(i+1,m_-1)]-q[max(i-1,0)]); s=nrm(np.cross(d,A(0,.5,1))); u_=np.cross(d,s)
        for k in range(n): a=2*pi*k/(n-1); P.append(c+s*cos(a)*rr[0]+u_*sin(a)*rr[1])
    for i in range(m_-1):
        for k in range(n-1): a,b,c,e=i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k; F+=[(a,b,c),(a,c,e)]
    P=np.array(P,np.float32); F=np.array(F); ct=np.repeat(np.array(q),n,0); N=nrm(P-ct); t=P[F]; a=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); w_=(a*N[F].mean(1)).sum(1)<0; F[w_]=F[w_][:,::-1]; tu=np.stack([np.tile(np.linspace(0,1,n),m_),np.repeat(np.linspace(0,1,m_),n)],-1); u=(tu*A(strip*.2,strip*.25)+A(4.55*strip,strip*.74))/T8; bake(P,F,u,N,T8,T8,lambda P,N:rgb('d4666f')*(.86+.28*kn(P,110,1))[...,None],img); add('tongue',P,F,N,u,*one(P,'head'),MO.SKIN,0*P[:,0],np.broadcast_to(A(0,-1,0),P.shape),0*P[:,0]); say('eyes and all')
    write(path,names,J,An,rate,lists,img); say('written')
def shaggy_eyes(): import shaggy; return shaggy.EYES
def write(path,names,J,An,rate,lists,img):
    order=['main',*shaggy_eyes(),'whisk','dizzy','dizzy2','cross','tongue']; V=[];F=[];nv=0
    for n in order:
        idx=[]
        for v,f in lists[n]: V.append(v); idx.append(f+nv); nv+=len(v)
        F.append(np.concatenate(idx))
    V=np.vstack(V); K=np.round(V*np.array([8192]*3+[4096]*2+[127]*3+[1,1,255]+[1,15]+[60]*3+[60])).astype(np.int64); _,fi,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); V=V[fi]; F=[inv[f] for f in F]; F=[f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])] for f in F]; assert len(V)<65536,len(V)
    fw=hd.fewer; low=[fw(V,f,.5,.006,0) for f in F]; far=[fw(V,f,.16,.022,1) for f in F]; vf=[fw(V,f,.05,.07,1) for f in F]; less=lambda a,b:[p if len(p)<len(q) else q for p,q in zip(a,b)]; far=less(far,low); vf=less(vf,far); nl=len(F); F=F+low+far+vf; levels=[sum(map(len,F[k*nl:k*nl+nl])) for k in range(4)]; F=[hd.inorder(f,len(V)) for f in F]
    P,N=V[:,:3].astype(np.float32),V[:,5:8].astype(np.float32); Q=P*A(1,1,1); Q[:,0]=np.abs(Q[:,0]); M=N.copy(); M[:,0]*=np.where(P[:,0]<0,-1,1); o=np.zeros(len(P)); hs=(.03,.07,.14,.22)
    for h in hs: o+=np.clip((h-body(Q+M*h,cut=0))/h,0,1)*.5
    ao=np.clip(1-o/len(hs)*1.35,.25,1); reach=float(np.linalg.norm(P,axis=1).max())
    nb=len(names); head_=[nb,4096,nl,int(reach*4096),len(An),0,sum(map(len,F[:nl])),len(V)]; at=8+2*len(F)+2*len(An); t=[]; body_=b''
    for f in F: t+=[at*4+len(body_),f.size]; body_+=f.astype('<u2').tobytes(); body_+=b'\0'*(-len(body_)%4)
    head_[5]=at*4+len(body_); r=np.zeros(len(V),[('p','<f4',3),('t','<f4',2),('n','i1',4),('b','u1',4)]); r['p']=P; r['t']=V[:,3:5]; r['n'][:,:3]=np.round(N*127); r['n'][:,3]=np.round(ao*127); w=np.round(V[:,10]*255); r['b'][:,0]=V[:,8]*3; r['b'][:,1]=V[:,9]*3; r['b'][:,2]=w; r['b'][:,3]=np.round(V[:,11])*16+np.round(np.clip(V[:,12],0,1)*15); body_+=r.tobytes()
    for n,a,loop in An: t+=[at+len(body_)//4,len(a)|int(bool(loop))<<16|(rate.get(n,1)-1)<<20]; body_+=np.clip(np.round(a*4096),-32767,32767).astype('<i2').tobytes(); body_+=b'\0'*(-len(body_)%4)
    cm=np.concatenate([np.round(V[:,13:16]*127),np.round(V[:,16:17]*127)],1).astype('i1'); head_[1]=at*4+len(body_); body_+=cm.tobytes(); open(path+'/cat.mdl','wb').write(np.array(head_+t,'<u4').tobytes()+body_); print('corners',len(V),'faces',levels)
    from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
    a=img[...,3]>.5; i=edt(~a,return_distances=False,return_indices=True); c=img[...,:3][i[0],i[1]]; phone.tex(path+'/cat.tx',c*255,threads=4); g=gf(c@np.array([.35,.5,.15]),1.0); g=np.clip(g-gf(g,10),-.2,.2); dy,dx=np.gradient(g); q=np.stack([-dx,dy],-1)*2.; q[:TEX//5]=0; MO.slopes(path+'/cat.nx',phone.half(q),4); phone.Image.fromarray(np.uint8(np.clip(c,0,1)*255)).save(os.environ.get('SHOW','/tmp/cat2.png'))
if __name__=='__main__': make(sys.argv[1])
