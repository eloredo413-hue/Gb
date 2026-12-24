"""The gold logo of the modern versions: letters like cushions of polished gold on a dark blue enamel plate. goldlogo.py out.png "NEW SHAGGY" CAT"""
import sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as G
FT=os.path.dirname(os.path.abspath(__file__))+'/../../shaggycat-3ds/tools/font/lilita-one.woff'
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rows_(rows,W,H,pad,share):
    """masks of the letters"""
    f=lambda s:ImageFont.truetype(FT,s); A=np.zeros((H,W)); gap=int(H*.045); hh=H-2*pad-gap*(len(rows)-1); y=pad
    for t,q in zip(rows,share):
        h=hh*q; s=int(h*1.42); wd=lambda s:sum(f(s).getlength(c) for c in t)+len(t)*s*.045
        while wd(s)>W-2*pad: s-=4
        ft=f(s); b=ft.getbbox('H'); x=(W-wd(s))/2+s*.022; yy=y+(h-(b[3]-b[1]))/2-b[1]
        for i,c in enumerate(t): im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((x,yy+(h*.022 if i%2 else -h*.022)*(len(t)>3)),c,font=ft,fill=255); A=np.maximum(A,np.asarray(im,float)/255); x+=ft.getlength(c)+s*.045
        y+=h+gap
    return A
def env(N,rough=0.):
    """a bright studio: warm ground, a clear horizon, a tall window to the left above, a smaller one to the right"""
    x,y,z=N[...,0],N[...,1],N[...,2]; r=np.stack([2*z*x,2*z*y,2*z*z-1],-1); u,v,w=r[...,0],r[...,1],r[...,2]; s=.05+rough; c=np.zeros(N.shape); c[:]=(.34,.24,.15); k=lambda a,b:sm(a-s,b+s,v)[...,None]
    c=c*(1-k(-.30,-.05))+np.array([.95,.78,.52])*k(-.30,-.05); c=c*(1-k(.02,.10))+np.array([.30,.30,.36])*k(.02,.10); c=c*(1-k(.16,.55))+np.array([.86,.90,1.])*k(.16,.55); c=c*(1-k(.72,.98))+np.array([.45,.55,.80])*k(.72,.98)
    b=lambda u0,u1,v0,v1:(sm(u0-s,u0+s,u)*sm(u1+s,u1-s,u)*sm(v0-s,v0+s,v)*sm(v1+s,v1-s,v))[...,None]; c=c+np.array([3.2,3.0,2.7])*b(-.80,-.38,.30,.80)+np.array([1.5,1.6,1.9])*b(.52,.80,.05,.55)+np.array([1.2,.8,.5])*b(-.4,.5,-.95,-.72); return c
def dome(d,R,h,p=.55): return h*(1-(1-np.clip(d/R,0,1))**2)**p
def normal(H_,s): gy,gx=np.gradient(G(H_,s)); n=np.stack([-gx,gy,np.ones_like(gx)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def logo(rows,share,out,W=2048,H=1024,ss=2):
    W*=ss; H*=ss; u=H/1024; A=rows_(rows,W,H,int(66*u),share); q=A>.5; d=edt(q)-edt(~q); d=np.where(np.abs(d)<2,(A-.5)*2,d); r=np.random.RandomState(3); o=np.zeros((H,W,3)); al=np.zeros((H,W))
    def put(m,c):
        nonlocal o,al; m=np.clip(m,0,1)[...,None]; o=o*(1-m)+c*m; al=al*(1-m[...,0])+m[...,0]
    fine=G(r.normal(size=(H,W)),(.8*u,9*u)); fine/=fine.std()
    P=d+34*u; n=normal(dome(P,15*u,13*u),1.2*u); F=(1-n[...,2])**2; navy=np.array([.012,.036,.15])*(1.2+1.6*n[...,1:2].clip(0,1)); col=navy+env(n,.02)*(.05+.35*F[...,None]); sh=np.clip(1-np.exp(-np.clip(-np.roll(d,int(9*u),0),0,None)/(13*u)),.15,1)[...,None]; put(P/1.4+.5,col*sh)
    P=d+9*u; n=normal(dome(P,7*u,7*u),1.*u); put(P/1.4+.5,env(n,.03)*np.array([.93,.94,.97])*.9)                                          # a silver edge
    n=normal(dome(d,30*u,26*u,.5)+dome(d,74*u,15*u,.7)+dome(d,6*u,3*u)+fine*.028*u,1.6*u); e=env(n,.02); g=np.array([1.,.61,.15]); f=((1-n[...,2:])**5)*.6; col=e*(g*(1-f)+f)*1.08; v=np.linspace(1.08,.90,H)[:,None,None]; edge=np.clip(d/(5*u),0,1)[...,None]; col=col*v*(.55+.45*edge); put(d/1.4+.5,col)
    p=o.max(-1,keepdims=True); k=np.where(p>.8,1-.04/(p-.6),p)/np.maximum(p,1e-6); w=1-1/(.2*np.maximum(p-.95,0)+1); o=o*k*(1-w)+w*np.minimum(p,1.); o=np.where(o<=.0031308,o*12.92,1.055*np.maximum(o,1e-9)**(1/2.4)-.055)
    s=np.clip(G((d+34*u>0).astype(float),12*u),0,1); s=np.roll(s,int(14*u),0)*.55; a2=al+(1-al)*s; o=o*(al/np.maximum(a2,1e-6))[...,None]; q=np.concatenate([o*a2[...,None],a2[...,None]],-1).reshape(H//ss,ss,W//ss,ss,4).mean((1,3)); a=q[...,3:]; Image.fromarray(np.uint8(np.clip(np.concatenate([q[...,:3]/np.maximum(a,1e-6),a],-1),0,1)*255+.5)).save(out)
if __name__=='__main__': logo(sys.argv[2:],(.40,.60) if len(sys.argv)>3 else (1.,),sys.argv[1])
