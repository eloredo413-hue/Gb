"""the sign of the modern Shaggy Cat 3D, painted anew: weathered planks, a carved frame, and a sheet of paper with the paw of the cat"""
import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import phone, modern as MO
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf
H=os.path.dirname(os.path.abspath(__file__)); K=8; N=512*K//2; K=N//512                                  # the old sheet had 512 dots
w=np.asarray(Image.open(H+'/../art3/wood.webp').convert('RGB').resize((1024,1024),Image.LANCZOS),float)/255; wh=np.where(np.arange(1024)[:,None]%256<0,0,1)*w.mean(-1)
c=np.tile(w,(2,2,1))[:N,:N]*np.array([.98,.86,.70])*1.12; h=np.tile(wh,(2,2))[:N,:N]*.6
r=lambda x0,y0,x1,y1:(slice(int(y0*K),int(y1*K)),slice(int(x0*K),int(x1*K)))
q=r(0,0,64,192); c[q]=np.rot90(np.tile(w,(1,1,1)))[:q[0].stop,:q[1].stop]*np.array([.80,.66,.52]) if q[0].stop<=1024 else c[q]
F=Image.new('L',(128*16,64*16),0); d=ImageDraw.Draw(F); f=ImageFont.truetype(H+'/font/nunito-black.woff',210); d.text((760,175),'HINT!',font=f,fill=255,anchor='lt')
R=np.random.RandomState(3)
for y,a,b in((500,760,1640),(620,760,1560),(740,760,1330)):                                             # neat lines of handwriting
    x=a
    while x<b:
        l=R.randint(60,170); d.rounded_rectangle((x,y,min(x+l,b),y+38),19,fill=225); x+=l+44
P=Image.new('L',F.size,0); d=ImageDraw.Draw(P); cx,cy=500,560; e=lambda x,y,a,b:d.ellipse((cx+x-a,cy+y-b,cx+x+a,cy+y+b),fill=255); e(0,70,130,105); e(-62,118,66,58); e(62,118,66,58)
for x,y in((-165,-55),(-62,-140),(62,-140),(165,-55)): e(x,y,50,66)
s=(128*K,64*K); ink,paw=[np.asarray(i.resize(s,Image.LANCZOS),float)/255 for i in(F,P)]; y,x=np.mgrid[0:s[1],0:s[0]]/K; m=np.minimum(np.minimum(x,128-x),np.minimum(y,64-y)); st=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
sheet=st(9.4,9.9,m+.5*np.sin(x*.9)*.25+.4*np.sin(y*1.3)*.25); g=r(0,192,128,256); wood=c[g]*(.62+.5*st(1,5,m)-.28*st(6.6,8.6,m)*(1-sheet))[...,None]; n=gf(R.rand(*x.shape),(1.2,1.2)); n=(n-n.mean())/n.std(); n2=gf(R.rand(*x.shape),(22,30)); n2=(n2-n2.mean())/n2.std()
paper=np.array([.955,.905,.775])*(1+.012*n+.022*n2)[...,None]*(1-.16*(1-st(9.4,15,m)))[...,None]; paper=paper*(1-paw[...,None])+np.array([.86,.36,.13])*paw[...,None]*(1+.03*n)[...,None]; paper=paper*(1-ink[...,None])+np.array([.27,.17,.12])*ink[...,None]
o=wood*(1-sheet[...,None])+paper*sheet[...,None]; hh=st(0,3.4,m)*.9-st(6.4,7.6,m)*.7+sheet*.35+.02*n-.03*ink-.02*paw+h[g]*.35*(1-sheet)
for px,py in((12.6,12.6),(115.4,12.6),(12.6,51.4),(115.4,51.4)): v=np.hypot(x-px,y-py); k=1-st(1.3,1.6,v); o=o*(1-k[...,None])+np.array([.70,.52,.20])*(1.15-.35*st(0,1.4,v))[...,None]*k[...,None]; hh=hh+np.sqrt(np.clip(1-(v/1.6)**2,0,1))*.45      # brass tacks
c[g]=o; h[g]=hh
for a in(0,1):                                                                                            # the planks behind and below
    z=r(128,196,512,250) if not a else r(0,260,190,314); t=(np.arange(z[0].stop-z[0].start)/K)%18; l=np.minimum(t,18-t); k=st(0,.8,l)[:,None]; c[z]*=(.25+.75*k)[...,None]; h[z]=h[z]*.5+k*.8
h=gf(h,1.); gy,gx=np.gradient(h); o_=H+'/../modern/3d/sign3'; phone.tex(o_+'.tx',np.clip(c,0,1)*255,64,64,threads=3); MO.slopes(o_+'.nx',phone.half(np.stack([-gx,gy],-1)*5.),3)
Image.fromarray(np.uint8(np.clip(c[r(0,190,128,316)],0,1)*255)).save(sys.argv[1]) if len(sys.argv)>1 else None
