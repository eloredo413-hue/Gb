"""Lower screens (320 x 240), sparks, logo: painted sharp for the 3DS. Places are the DS's dots (256 x 192)."""
import hd,assets,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as G
FT=hd.H3+'/font/lilita-one.woff'; K=1.25; SS=4
C=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float) if isinstance(h,str) else np.asarray(h,float)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
Y,X=np.mgrid[0:240,0:320]+.5; X=X/K; Y=Y/K
def rr(x0,y0,x1,y1,r):
    """how far inside a rectangle with round corners"""
    qx=np.abs(X-(x0+x1)/2)-(x1-x0)/2+r; qy=np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r; return -(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r)
def lay(c,d,q,al=1.): m=(np.clip(d*K+.5,0,1)*al)[...,None]; return c*(1-m)+q*m
def paper(a,b):
    a,b=C(a),C(b); t=(Y/192)[...,None]; c=a*(1-t)+b*t; R=np.random.RandomState(1)
    for j in range(8):
        for i in range(10):
            x,y=i*32+16*(j%2)-8,j*28+4; an=(R.rand()-.5)*.7; ca,sa=np.cos(an),np.sin(an); u=(X-x)*ca+(Y-y)*sa; v=-(X-x)*sa+(Y-y)*ca; d=np.maximum(1-np.hypot(u/5.6,(v-3+.10*np.abs(u))/4.5),0)*4.5
            for p,q in((-6,-2),(-2.3,-5.6),(2.3,-5.6),(6,-2)): d=np.maximum(d,(1-np.hypot((u-p)/2.,(v-q)/2.7))*2)
            c=lay(c,d-.6,c+(255-c)*.22)
    return c*(1-.16*smooth(.6,1.25,np.hypot((X-128)/128,(Y-96)/96)*.8))[...,None]
def card(c,x0,y0,x1,y1,col,r=9):
    q=C(col); s=rr(x0,y0+3.5,x1,y1+3.5,r); c=c*(1-.38*smooth(-3.5,2,s))[...,None]; d=rr(x0,y0,x1,y1,r); dk=q*q/255*np.array([.62,.55,.72]); c=lay(c,d,dk); c=lay(c,d-1.1,255-(255-q)*.30); t=np.clip((Y-y0)/(y1-y0),0,1)[...,None]; f=(q+(255-q)*.26)*(1-t)+q*.96*t; c=lay(c,d-2.4,f); g=smooth(y0+(y1-y0)*.52,y0+(y1-y0)*.40,Y)*np.clip((d-3.6)*K+.5,0,1); return c+(255-c)*(g*.13)[...,None]
def save(path,c): P=np.zeros((256,512,3)); P[:240,:320]=c; P[:240,320:]=c[:,-1:]; P[240:]=P[239:240]; return assets.tex(path,P,320,240,'rgb565',mip=False) if 0 else assets.tex(path,P,512,256,'rgb8',mip=False)
def course(cs,im,a):
    """im: the place from above, 270 x 140; a: where there is something"""
    c=paper(*cs[:2]); c=card(c,6,4,250,28,cs[2],10); c=card(c,12,32,244,156,'fff2d0',10); c=card(c,6,160,250,186,cs[2],10); d=edt(a>.5)-edt(a<=.5); h,w=a.shape; y,x=50,25; s=np.pad(np.clip((G(a,3)*1.3),0,1),((0,0),(0,0))); q=c[y:y+h,x:x+w]; q=q*(1-.22*np.roll(s,3,0)*(1-a))[...,None]; q=q*(1-a[...,None])+im*a[...,None]; c[y:y+h,x:x+w]=q; return c
def title(): return card(paper('58a8f8','2060d0'),20,56,236,134,'fff0d0',18)
def places(): c=paper('50c0f0','2078d0'); c=card(c,8,5,248,42,'f09820',14); c=card(c,8,50,248,144,'fff0d0',16); return card(c,8,153,248,184,'3858d0',14)
# ---- the logo: letters like gold bars, bevelled, on a blue plate
def logo(rows,W=1024,H=512,out=None):
    f=lambda s:ImageFont.truetype(FT,s); M=np.zeros((H,W)); pad=46; hs=[(H-2*pad-20*(len(rows)-1))/len(rows)]*len(rows); y=pad; A=np.zeros((H,W)); I=np.zeros((H,W)); 
    for r,(t,h) in enumerate(zip(rows,hs)):
        s=int(h*1.36); w=lambda s:sum(f(s).getlength(ch) for ch in t)+len(t)*s*.02
        while w(s)>W-2*pad-20: s-=2
        x=(W-w(s))/2; ft=f(s); b=ft.getbbox('H'); hh=b[3]-b[1]; yy=y+(h-hh)/2
        for i,ch in enumerate(t): im=Image.new('L',(W,H),0); dy=(6 if i%2 else -6)*(len(t)>3); ImageDraw.Draw(im).text((x,yy-b[1]+dy),ch,font=ft,fill=255); m=np.asarray(im,float)/255; A=np.maximum(A,m); v=(np.arange(H)[:,None]-yy-dy)/hh; I=np.where(m>.02,v+np.zeros_like(m),I); x+=ft.getlength(ch)+s*.02
        y+=h+20
    q=np.pad(A>.5,2); d=(edt(q)-edt(~q))[2:-2,2:-2]; o=d+20; c=np.zeros((H,W,3)); al=np.zeros((H,W)); yy,xx=np.mgrid[0:H,0:W]
    def put(m,col): nonlocal c,al; m=np.clip(m,0,1); c=c*(1-m[...,None])+np.broadcast_to(col,c.shape)*m[...,None]; al=np.maximum(al,m)
    sh=np.max([np.roll(o,k,0) for k in range(0,17,2)],0); put(sh+.5,C('0c1848')); t=np.clip(yy/H,0,1)[...,None]; put(o+.5,C('5a8cf4')*(1-t)+C('2040b0')*t); put(o-3+.5,C('3c68dc')*(1-t)+C('1c3494')*t); put(d+6.5,C('ffffff')); put(d+.5,C('8a4a08'))
    v=np.clip(I,0,1)[...,None]; top,mid,lo,bot=C('fff4a0'),C('ffc818'),C('e88c0c'),C('ffd850'); g=np.where(v<.52,top+(mid-top)*(v/.52)**.8,lo+(bot-lo)*((v-.52)/.48)); put(d-2.5+.5,g)
    b=G(np.clip(d,0,16),2.2); gy,gx=np.gradient(b); l=np.clip(-(gx*.5+gy*.85),-1,1); k=(np.clip(d-2.5,0,1)*smooth(17,8,d))[...,None]; c=c+(np.where(l[...,None]>0,255-c,c*-.55)*np.abs(l)[...,None]*k)*.85; s=np.exp(-((xx-yy*.45-W*.22)/26)**2)+.7*np.exp(-((xx-yy*.45-W*.66)/18)**2); c=c+(255-c)*(s*np.clip(d-3,0,1)*.45)[...,None]; return np.concatenate([np.clip(c,0,255),al[...,None]*255],-1)
# ---- sparks, 4 x 4 pictures of 64 dots
def sparks():
    N=64; o=np.zeros((256,256,4)); o[...,:3]=255; y,x=(np.mgrid[0:N,0:N]+.5)/N*2-1; r=np.hypot(x,y); a=np.arctan2(x,-y); W=np.ones((N,N,3))
    def put(k,al,c=None): j,i=k//4*N,k%4*N; o[j:j+N,i:i+N,:3]=np.clip((W if c is None else c)*255,0,255); o[j:j+N,i:i+N,3]=np.clip(al,0,1)*255
    aa=lambda d:np.clip(d*N/2+.5,0,1); s=lambda R,q=.50:(lambda t:R*q*np.sin(np.pi/5)/np.maximum(q*np.sin(np.pi/5)*np.cos(t)+(1-q*np.cos(np.pi/5))*np.sin(t),1e-3)-r)(np.abs(((a/(2*np.pi)*5+.5)%1)-.5)*2*np.pi/5); put(0,aa(s(.92)),np.where((s(.70)>0)[...,None],1.,.80)*(1-.12*smooth(-.2,.7,x+y))[...,None])
    b=np.max([1-np.hypot(x-p,y-q)/k for p,q,k in((0,0,.62),(-.42,.12,.46),(.42,.16,.44),(-.18,-.40,.44),(.26,-.34,.46),(.05,.42,.42))],0); L=np.clip(.86-.28*y-.16*x,.6,1); put(1,smooth(0,.42,b),np.repeat(L[...,None],3,2)*np.array([1,.98,.95])); put(12,smooth(0,.35,b),np.repeat(np.clip(L*.9+.10*np.sin(x*9)*np.sin(y*8),.45,1)[...,None],3,2))
    d=.86-(np.abs(x)+np.abs(y)*.8); put(2,aa(d),np.where((x+y*.4>0)[...,None],.74,1.)*np.where((d<.12)[...,None],.82,1.)); q=np.maximum(.54-np.hypot(x,y-.30),np.where(y<.3,(y+.92)*.42-np.abs(x),-1)); g=np.exp(-((x+.17)**2+(y-.2)**2)/.02); put(3,aa(q),np.clip(.72+.2*y+.0*x+g,0,1)[...,None]*np.ones(3))
    im=Image.new('L',(N*4,N*4),0); f=ImageFont.truetype(FT,250); bb=f.getbbox('Z'); ImageDraw.Draw(im).text((N*2-(bb[0]+bb[2])/2,N*2-(bb[1]+bb[3])/2),'Z',font=f,fill=255); z=np.asarray(im,float).reshape(N,4,N,4).mean((1,3))/255; e=edt(z>.5)-edt(z<=.5); put(4,np.clip(e+3.5,0,1),np.where((e>0)[...,None],1.,np.array([.32,.30,.55])))
    put(5,smooth(1.,.0,r)*1.,W); ring=smooth(1.,.86,r)*smooth(.50,.84,r); put(6,ring+.18*(r<.86)+.8*np.exp(-((x+.38)**2+(y+.42)**2)/.02)*(r<.9)); v=np.maximum(np.where((y>-.05),.62-(y+.05)*.80-np.abs(x),-1),np.minimum(.30-np.abs(x),np.where(y<0,y+.86,-1))); v=np.maximum(np.minimum(.30-np.abs(x),.86-np.abs(y-.0)-.0)*(y<0)+(-1)*(y>=0),np.where(y>=-.08,(.86-y)*.74-np.abs(x),-1)); dd=edt(v>0)-edt(v<=0); put(7,np.clip(dd+4.5,0,1),np.where((dd>0)[...,None],np.clip(1.04-.2*(y+.5),0,1)[...,None]*np.ones(3),np.array([.42,.22,.05])))
    put(8,smooth(1.,.0,r)**1.6); put(9,np.maximum(np.exp(-(x/.06)**2-(y/.55)**2),np.exp(-(y/.06)**2-(x/.55)**2))+np.exp(-(r/.16)**2)); put(10,smooth(.98,.80,r)*smooth(.60,.84,r))
    k=(a/(2*np.pi)*9)%1; put(11,aa(.52+.44*np.abs(k*2-1)*(1+.18*np.sin(a*3+1))-r))
    for i,(lx,h,q) in enumerate(((-.2,.95,.03),(.18,1.,-.08),(.03,.86,.14))): v=(1-y)/2; w=.72*np.sin(np.clip(v*1.05+.12,0,1)**.62*np.pi)**.9*(1-v*.35); cx=lx*v**1.6*2+q*np.sin(v*6); e=np.minimum(w-np.abs(x-cx),(h-v)*.8); put(13+i,smooth(0,.16,e)*(v>0),np.repeat(np.clip(.72+.5*smooth(0,.5,e),0,1)[...,None],3,2))
    return o
if __name__=='__main__':
    import sys; O=np.ones((760,1040,3))*90; l=logo(('SHAGGY','CAT 3DS')); q=l.reshape(256,2,512,2,4).mean((1,3)); O[:256,:512]=O[:256,:512]*(1-q[...,3:]/255)+q[...,:3]*q[...,3:]/255; s=sparks(); O[:256,520:776]=O[:256,520:776]*(1-s[...,3:]/255)+s[...,:3]*s[...,3:]/255; im=np.ones((140,270,3))*np.array([90,190,80.]); a=np.zeros((140,270)); a[10:130,60:210]=1; O[260:500,:320]=course(('78d050','309c40','2878e0'),im,a); O[260:500,330:650]=title(); O[260:500,660:980]=places(); Image.fromarray(np.uint8(np.clip(O,0,255))).save(sys.argv[1])
