"""The soft look: painted backgrounds, ground and colours in the manner of the DS games of 2006. Everything is drawn four times larger and reduced."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt
Z=4
def C(h): return np.array([int(h[i:i+2],16) for i in(0,2,4)],float) if isinstance(h,str) else np.asarray(h,float)
def grade(c):
    """colours a little lighter and calmer"""
    c=np.asarray(c,float); g=c.mean(-1,keepdims=True); return np.clip((g+(c-g)*.94)*.90+20,0,255)
class Pic:
    """a picture of w x h dots that repeats sideways"""
    def __init__(s,w,h): s.w,s.h=w,h; s.c=np.zeros((h*Z,w*Z,3)); s.a=np.zeros((h*Z,w*Z)); s.Y,s.X=np.mgrid[0:h*Z,0:w*Z]/Z
    def mask(s,f):
        """f(draw, dx) draws in dots; three times, so that the sides meet"""
        im=Image.new('L',(s.w*Z,s.h*Z),0); d=ImageDraw.Draw(im)
        for k in(-1,0,1): f(d,k*s.w)
        return np.asarray(im)>127
    def fill(s,m,top,bot=None,y0=None,y1=None,rim=0,soft=2.5,dark=0,al=1.,side=0):
        """a surface with a gentle run from top to bottom, light along its upper left edge and darker along the lower right"""
        if not m.any(): return
        top=C(top); bot=top if bot is None else C(bot); ys=np.where(m.any(1))[0]/Z; y0=ys[0] if y0 is None else y0; y1=ys[-1] if y1 is None else y1; t=np.clip((s.Y-y0)/max(1,y1-y0),0,1)[...,None]; q=top+(bot-top)*t
        if rim or dark:
            p=np.pad(m,((8*Z,8*Z),(0,0)),mode='edge'); p=np.concatenate([p[:,-8*Z:],p,p[:,:8*Z]],1).astype(float); b=gaussian_filter(p,soft*Z); gy,gx=np.gradient(b); L=((gx*.55+gy*.84)*soft*Z*2.5)[8*Z:-8*Z,8*Z:-8*Z,None]; q=q+(np.clip(L,0,1)*(255-q)*rim)+np.clip(L,-1,0)*q*dark
        m=(m*al)[...,None]; mc=np.where((s.a[...,None]==0)&(m>0),1.,m); s.c=s.c*(1-mc)+q*mc; s.a=np.maximum(s.a,m[...,0])
    def poly(s,P): return s.mask(lambda d,o:d.polygon([((x+o)*Z,y*Z) for x,y in P],fill=255))
    def oval(s,x,y,a,b): return s.mask(lambda d,o:d.ellipse(((x-a+o)*Z,(y-b)*Z,(x+a+o)*Z,(y+b)*Z),fill=255))
    def rect(s,x0,y0,x1,y1,r=0): return s.mask(lambda d,o:d.rounded_rectangle(((x0+o)*Z,y0*Z,(x1+o)*Z-1,y1*Z-1),r*Z,fill=255))
    def under(s,f): x=np.arange(s.w*Z)/Z; return s.Y>=f(x)[None]
    def done(s,back=None):
        """-> colours, solid. Edges are blended with what lies behind"""
        h,w=s.h,s.w; a=s.a.reshape(h,Z,w,Z).mean((1,3)); c=(s.c*s.a[...,None]).reshape(h,Z,w,Z,3).mean((1,3)); b=np.zeros((h,w,3)) if back is None else np.broadcast_to(back,(h,w,3)); return c+b*(1-a[...,None]),a>=.35
def run(cs,h):
    """a smooth run of colours, h lines"""
    cs=np.array([C(c) for c in cs]); t=np.linspace(0,len(cs)-1,h); return np.stack([np.interp(t,range(len(cs)),cs[:,k]) for k in range(3)],-1)
SKY=[['ffe8c8','ffe0c0','ffd4b8'],['68b8f8','98d4ff','c8ecff','f0fbff'],['8890e0','c8a0dc','ffb8b8','ffd8a8'],['60b0f8','98d8ff','d0f0ff','f0fcff'],['585888','686898','7878a4'],['88b8f0','b0d4fa','d8ecff','fff0f4']]
def cloud(p,x,y,k,c='ffffff',b='d8ecfc',al=.95):
    m=np.zeros_like(p.a,bool)
    for a,o,r,q in((-15,3,9,7),(-4,-3,12,11),(9,0,11,9),(19,4,8,6)): m|=p.oval(x+a*k,y+o*k,r*k,q*k)
    m&=p.Y<y+8*k; p.fill(m,c,b,rim=.5,soft=2,al=al)
def hills(p,base,amp,per,top,bot,ph=0,stripes=None,rim=.35):
    f=lambda x:base-amp*np.abs(np.sin((x/p.w*per+ph)*np.pi))**.9; m=p.under(f); p.fill(m,top,bot,base-amp,base+40,rim=rim,soft=3.5)
    if stripes is not None:
        u=(p.X/p.w*per+ph)%1; h=np.abs(np.sin(u*np.pi)); s=np.sin((u-.5)*18/np.maximum(.35,1)+np.sin(p.Y*.05)*.4); p.fill(m&(s>.55)&(h>.12),stripes,bot,base-amp,base+40,al=.45)
def bush(p,x,y,k,top,bot,al=1):
    m=np.zeros_like(p.a,bool)
    for a,o,r in((-14,2,10),(0,-4,14),(14,2,10)): m|=p.oval(x+a*k,y+o*k,r*k,r*k*.95)
    m&=p.Y<=y+8*k; p.fill(m,top,bot,rim=.45,soft=2.5,dark=.2,al=al)
def tree(p,x,y,k,top,bot,wood='b89070'):
    p.fill(p.poly([(x-3*k,y),(x-2*k,y-26*k),(x+2*k,y-26*k),(x+3*k,y)]),wood,rim=.2); m=np.zeros_like(p.a,bool)
    for a,o,r in((-11,-28,11),(11,-29,11),(0,-38,15),(0,-26,12)): m|=p.oval(x+a*k,y+o*k,r*k,r*k)
    p.fill(m,top,bot,rim=.5,soft=3,dark=.22)
def pine(p,x,y,k,top,bot,snow='ffffff'):
    p.fill(p.rect(x-2*k,y-8*k,x+2*k,y),'a08878')
    for i,(o,w,h) in enumerate(((-6,17,20),(-18,14,18),(-29,10,17))):
        T=[(x-w*k,y+o*k),(x,y+(o-h)*k),(x+w*k,y+o*k),(x+w*.5*k,y+(o+2.5)*k),(x-w*.5*k,y+(o+2.5)*k)]; p.fill(p.poly(T),top,bot,rim=.3,dark=.15,soft=2); p.fill(p.poly([(x-w*.55*k,y+(o-h*.42)*k),(x,y+(o-h)*k),(x+w*.55*k,y+(o-h*.42)*k),(x+w*.2*k,y+(o-h*.30)*k),(x-w*.15*k,y+(o-h*.36)*k)]),snow,'e8f4ff')
def house(p,x,y,w,h,wall,roof,lit=None,snow=False):
    p.fill(p.rect(x-w/2,y-h,x+w/2,y),wall,C(wall)*.93,rim=.15,dark=.12); r=[(x-w/2-4,y-h+2),(x-w/2+5,y-h-w*.36),(x+w/2-5,y-h-w*.36),(x+w/2+4,y-h+2)]; p.fill(p.poly(r),'ffffff' if snow else roof,'e4eefc' if snow else C(roof)*.88,rim=.35,dark=.15)
    n=max(1,int(w//16)); 
    for i in range(n): q=x-w/2+(i+.5)*w/n; p.fill(p.rect(q-4,y-h*.72,q+4,y-h*.72+9,1.5),lit or 'e8f8ff','ffffff' if not lit else C(lit)*.95)
def far(t,w=256,h=256):
    """the art's floor is at 200"""
    p=Pic(w,h); sky=run(SKY[t],192); back=np.repeat(np.concatenate([np.repeat(sky[:1],32,0),sky,np.repeat(sky[-1:],32,0)])[:h],1,0)[:,None]
    if t==0:
        p.fill(np.ones_like(p.a,bool),'fff0d8','ffe4c8'); p.fill((p.X%32<16),'ffe8cc','ffdcc0',al=.75)
        for x in(8,40,72,104,136,168,200,232):
            for y in range(12,200,28): k=(x//32+y//28)%2; p.fill(p.oval(x+8*0,y+14*k,2.4,3.4),'ffd0b0',al=.7)
        for x in(62,190):
            p.fill(p.rect(x-30,62,x+30,132,6),'fffaf0','f0dcc8',rim=.2,dark=.12); p.fill(p.rect(x-25,67,x+25,127,3),'a0dcff','e4f8ff'); m=p.rect(x-25,67,x+25,127,3); p.fill(m&p.oval(x-12,128,26,20),'b4e4a0','98d488',rim=.3); p.fill(m&p.oval(x+20,130,24,26),'a4dc94','88cc80',rim=.3); p.fill(m&(p.oval(x+4,84,9,5)|p.oval(x+11,86,7,4)),'ffffff')
            p.fill(p.rect(x-1.5,67,x+1.5,127),'fffaf0'); p.fill(p.rect(x-25,95,x+25,98),'fffaf0')
            for s in(-1,1): P=[(x+s*36,58),(x+s*10,58),(x+s*15,84),(x+s*26,104),(x+s*24,140),(x+s*37,140)]; p.fill(p.poly(P),'ffb4ac','f49c9c',rim=.2,dark=.12); p.fill(p.poly(P)&((p.X*s+p.Y*.12)%9<2.5),'e88c94',al=.4)
            p.fill(p.rect(x-40,52,x+40,60,4),'fcc8b0','f0b098',rim=.4)
        p.fill(p.Y>=164,'f4d4ac','e4bc94'); p.fill((p.Y>=164)&(p.Y<168),'fff4e0'); p.fill((p.Y>172)&(p.X%32>3)&(p.X%32<29),'f8dcb8','ecc8a0',al=.8)
    elif t==1:
        for x,y,k in((34,62,1),(120,44,.75),(196,74,1.15),(238,40,.6)): cloud(p,x,y,k)
        hills(p,168,62,2,'b4e4e8','cceedc',.15,'a4d8e4'); hills(p,182,44,3,'a4dcb8','b8e8b4',.6,'94d0b0')
    elif t==2:
        p.fill(p.oval(176,120,24,24),'fff4d0','ffe4b0'); 
        for x,y,k in((40,60,.9),(130,42,.7),(220,70,1)): cloud(p,x,y,k,'ffe8ec','f8c4d0',.8)
        r=np.random.RandomState(4); x=0
        while x<256: w_=r.randint(18,34); h_=r.randint(34,76); p.fill(p.rect(x,200-h_,x+w_,256,2),'c4a0d0','d8b4cc',120,200,rim=.12); [p.fill(p.rect(x+4+i*7,200-h_+6+j*11,x+8+i*7,200-h_+12+j*11,1),'ffe8b8',al=.8) for i in range((w_-6)//7) for j in range(4) if r.rand()<.6]; x+=w_
    elif t==3:
        for x,y,k in((30,54,1.1),(110,76,.7),(190,46,.9)): cloud(p,x,y,k)
        p.fill(p.oval(70,166,54,26)|p.oval(100,168,30,18),'b0dcd0','c8ecd4',rim=.3); p.fill(p.oval(212,168,40,16),'bce4dc','d0f0dc',rim=.3)
        p.fill(p.Y>=162,'80c8f4','58acec',162,230); 
        for i in range(46): r=np.random.RandomState(i); x,y=r.rand()*256,165+r.rand()**1.4*60; p.fill(p.oval(x,y,3+(y-160)*.1,.8),'d8f4ff',al=.75)
        for x,y,k,c in((150,166,1,'ffffff'),(28,172,1.2,'ffd8c0'),(236,164,.7,'fff0d0')): p.fill(p.poly([(x-10*k,y),(x+10*k,y),(x+7*k,y+4*k),(x-7*k,y+4*k)]),'f8a088'); p.fill(p.poly([(x,y-24*k),(x+10*k,y-3*k),(x,y-2*k)]),c,rim=.1); p.fill(p.poly([(x-1.5*k,y-20*k),(x-8*k,y-3*k),(x-1.5*k,y-2*k)]),c)
    elif t==4:
        p.fill(np.ones_like(p.a,bool),'5c5c8c','74749c'); 
        for j in range(16):
            for i in range(-1,9): x=i*32+(j%2)*16; k=np.random.RandomState(i%8+j*9).rand(); p.fill(p.rect(x+1,j*16+1,x+31,j*16+15,3),C('6c6c9c')+k*12,C('62628f')+k*12,rim=.12,dark=.10,al=.85)
        for x in(64,192):
            p.fill(p.rect(x-34,104,x+34,256,0)|p.oval(x,106,34,34),'8484b0','74749c',rim=.2,dark=.12); p.fill(p.rect(x-26,106,x+26,256)|p.oval(x,106,26,27),'44447a','52527e'); g=np.exp(-((p.X-x)**2+(p.Y-150)**2)/900); p.c+=(g*np.where(p.rect(x-26,106,x+26,256)|p.oval(x,106,26,27),1,0))[...,None]*np.array([70,46,10])
        for x in(0,128): g=np.exp(-(np.minimum(np.abs(p.X-x),256-np.abs(p.X-x))**2+(p.Y-96)**2)/700)[...,None]; p.c+=g*np.array([110,80,30]); p.fill(p.rect(x-5,88,x+5,104,3),'fff0b8','ffd890',rim=.3); p.fill(p.poly([(x-7,88),(x,81),(x+7,88)]),'8888ac')
    else:
        for x,y,k in((44,50,1),(150,66,.8),(222,40,.9)): cloud(p,x,y,k,'ffffff','e4f0ff')
        for x,b,a in((-20,170,70),(70,170,96),(160,170,78)): P=[(x-a*.75,b+12),(x-a*.2,b-a*.7),(x,b-a),(x+a*.25,b-a*.68),(x+a*.8,b+12)]; m=p.poly(P); p.fill(m,'b8cff0','d4e4fa',rim=.25,dark=.06,soft=3); p.fill(m&(p.Y<b-a*.52+3*np.sin(p.X*.5)+2*np.sin(p.X*.23)),'ffffff','f4f8ff')
        hills(p,186,34,3,'e4f0ff','f4faff',.3)
        for x in(20,48,118,170,214): pine(p,x,176+x%9,.62,'a8d0d8','b8dce0')
    return p.done(back)
def near(t,w=256,h=256):
    p=Pic(w,h); sky=run(SKY[t],192)[150]; back=np.broadcast_to(sky,(h,1,3))
    if t==0:
        for x,k in((20,0),(150,1)):
            if k==0: p.fill(p.rect(x,116,x+46,200,3),'dcb48c','cca07c',rim=.25,dark=.15); [p.fill(p.rect(x+4,121+j*20,x+42,137+j*20,1),'c09470') for j in range(4)]; [p.fill(p.rect(x+5+i*5,137+j*20-11-(i*7+j*3)%5,x+9.4+i*5,137+j*20,1),('f4a8a0','a8ccf0','b8dca8','fce0a0','d0b4e4')[(i*3+j)%5],rim=.2) for j in range(4) for i in range(7)]
            else: p.fill(p.rect(x-6,150,x+62,190,10),'b0c8ec','98b4e0',rim=.35,dark=.15); p.fill(p.rect(x-2,168,x+58,196,6),'bcd2f4','a4bee8',rim=.35,dark=.15); p.fill(p.rect(x-12,162,x+4,198,7)|p.rect(x+52,162,x+68,198,7),'a8c0ea','90acdc',rim=.35,dark=.15)
        p.fill(p.poly([(99,198),(101,130),(103,130),(105,198)]),'dcc090'); p.fill(p.poly([(88,136),(94,112),(110,112),(116,136)]),'fff0c0','ffe0a0',rim=.3); p.fill(p.oval(102,198,9,3),'d0b080'); 
        p.fill(p.oval(236,190,9,11),'f0a888','dc9078',rim=.4,dark=.15); [p.fill(p.poly([(236,182),(236+a,166-abs(a)*.1),(236+a*1.6,172)]),'a4d8a0','88c490',rim=.2) for a in(-13,-7,0,7,13)]
        p.fill(p.Y>=197,'e8c49c','d8b08c'); p.fill((p.Y>=197)&(p.Y<199),'fff0dc')
    elif t==1:
        hills(p,204,36,2,'8cd48c','a4e08c',.35,'7cc884')
        for x,k in((30,1),(160,.85),(222,1.05)): tree(p,x,196,k,'98dc90','70c080')
        for x in range(56,140,9): p.fill(p.rect(x,180,x+5,202,2),'ffffff','eaf4f4',rim=.1)
        p.fill(p.rect(54,186,140,189),'ffffff','f0f8f8'); 
        for x,k in((74,.8),(110,1),(190,.9),(250,.8)): bush(p,x,200,k,'a4e08c','7cc880')
        p.fill(p.Y>=203,'a8e088','90d080')
    elif t==2:
        for x,y,w_,h_,c,r in((34,204,58,40,'e4b8c0','d08ca0'),(104,204,50,26,'dcb0cc','b88cc0'),(168,204,64,50,'ecc0b8','d8948c'),(232,204,46,30,'d8b0d0','b48cc4')): house(p,x,y,w_,h_,c,r,'fff0b0')
        for x,y in((20,132),(184,118),(110,160)): p.fill(p.rect(x-5,y-8,x+5,y+18,1),'d49c9c','c08c98',rim=.2,dark=.1); p.fill(p.rect(x-7,y-11,x+7,y-6,2),'e8c0b4')
        p.fill(p.Y>=203,'c094b8','b088b0')
    elif t==3:
        for x,w_,h_,c,r in((40,50,30,'f8ecd8','f4a890'),(196,44,26,'d8ecf4','f8d088')): house(p,x,196,w_,h_,c,r)
        p.fill(p.poly([(116,196),(119,130),(129,130),(132,196)]),'ffffff','f0f0f0',rim=.1,dark=.15); [p.fill(p.poly([(116,196),(119,130),(129,130),(132,196)])&(p.Y>y)&(p.Y<y+11),'f8a8a0','ec9498') for y in(140,162,184)]; p.fill(p.rect(116,126,132,131,1),'b0b8cc'); p.fill(p.rect(120,117,128,126),'fff0b0'); p.fill(p.poly([(117,118),(124,109),(131,118)]),'f49c94',rim=.2)
        for x in range(8,256,32): p.fill(p.rect(x,200,x+8,256),'d0b090','bca088',rim=.2,dark=.15)
        p.fill(p.rect(0,195,256,204),'ecd0a4','d8b890'); p.fill((p.Y>=195)&(p.Y<197),'fff0d0'); [p.fill(p.rect(x,180,x+16,196,2),'e8c898','d4b084',rim=.25,dark=.12) for x in(84,152,160+80)]
        p.a[(p.Y>204)&(p.a<.5)]=0
    elif t==4:
        for x in(0,128): p.fill(p.rect(x-9,0,x+9,200),'8080a8','74749c',rim=.2,dark=.18); p.fill(p.rect(x-13,186,x+13,202,3)|p.rect(x-13,20,x+13,32,3),'9090b4','80809f',rim=.25,dark=.15)
        for x,y,r in((44,186,15),(74,186,15),(59,162,15),(180,186,15)): p.fill(p.oval(x,y,r,r),'c09c88','a08078',rim=.35,dark=.2); p.fill(p.oval(x,y,r-4,r-4),'b08c7c','a88478'); p.fill(p.oval(x,y+3,2,2),'7c6468')
        p.fill(p.rect(206,140,240,200,3),'a08488','8c747c',rim=.2,dark=.15); [p.fill(p.oval(214+i*9,150+j*13,3.6,3.6),('88b898','c48c9c','90a4cc')[(i+j)%3],rim=.4) for i in range(3) for j in range(4)]
        p.fill(p.Y>=200,'7c7ca4','6c6c94'); p.fill((p.Y>=200)&(p.Y<202),'a0a0c0')
    else:
        hills(p,204,26,2,'f4f9ff','ffffff',.1)
        for x,k in((24,1),(58,.8),(140,1.05),(170,.75),(240,.9)): pine(p,x,202,k,'84c0bc','68a8b0')
        house(p,102,203,46,30,'d8b098','ffffff','fff0b0',True); p.fill(p.rect(112,146,120,164),'c49c90'); p.fill(p.rect(110,143,122,148,2),'ffffff')
        p.fill(p.Y>=203,'fcfeff','ecf4ff')
    return p.done(back)
# ------------------------------------------------------------------ the ground: repeating pictures with soft light
FILL=[('d8a478','c89068'),('dcb484','cca070'),('b894bc','a884b0'),('bcc4d4','a8b0c4'),('9494bc','8484b0'),('b8d4f4','a4c4ec')]
LIP=[('f48c8c','e47480'),('8cdc68','60bc58'),('f4a088','e08878'),('ecc48c','d8a870'),('90c0a0','74a890'),('ffffff','e4f0ff')]
def ground(t):
    """-> fill 64x64, lip 64x16, top 64x32, brick 16x32, plank 16x8"""
    a,b=C(FILL[t][0]),C(FILL[t][1]); w=Pic(64,192); y0=64; w.fill(np.ones_like(w.a,bool),(a+b)/2); r=np.random.RandomState(3+t); al3=lambda f:[f(k*64) for k in(0,1,2)]
    if t in(1,5):                                        # earth with soft stones
        for _ in range(11):
            x,y,s=r.rand()*64,r.rand()*64,4+r.rand()*6
            for k in(0,1,2): w.fill(w.oval(x,y+k*64,s,s*.8),a+8,b+2,rim=.22,dark=.14,soft=1.2)
        for _ in range(14):
            x,y,s=r.rand()*64,r.rand()*64,1+r.rand()*1.2
            for k in(0,1,2): w.fill(w.oval(x,y+k*64,s,s*.8),b*.94)
    else:                                                 # laid stones or boards
        n=(16,0,16,16,16)[t] if t<5 else 16; L=(32,0,32,32,32)[t]
        for j in range(12):
            for i in range(3): x=i*L+(j%2)*L/2; k=np.random.RandomState((i%2)*7+(j%4)*3).rand()*10-4; w.fill(w.rect(x+.7,j*16+.7,x+L-.7,j*16+15.3,3.4 if t!=0 else 2),a+k+6,b+k,j*16,j*16+16,rim=.28,dark=.16,soft=1.3)
    c,_=w.done(); fill=c[64:128]
    a,b=C(LIP[t][0]),C(LIP[t][1]); l=Pic(64,48); l.c[:]=np.tile(np.repeat(np.repeat(fill,Z,0),Z,1),(1,1,1))[:48*Z]; l.a[:]=1
    if t in(1,4,5): e=lambda x:(8.6+2.6*np.sin(x/64*2*np.pi*4)+1.2*np.sin(x/64*2*np.pi*7+1)); sh=l.under(lambda x:0*x)&(l.Y<e(l.X)+2.6); l.fill(sh,C(FILL[t][1])*.84,al=.55); m=l.Y<e(l.X); l.fill(m,a,b,0,11); l.fill(m&(l.Y>e(l.X)-2.2),b*.93,al=.6); l.fill(l.Y<2.4,a+(255-a)*.45,a+(255-a)*.2)
    elif t==0: l.fill(l.Y<10,a,b,0,10); l.fill((l.Y>6)&(l.Y<8),'ffdc98'); l.fill(l.Y<2,a+(255-a)*.4); l.fill((l.Y>=10)&(l.Y<12),C(FILL[t][1])*.8,al=.5); l.fill((l.Y>8)&(l.Y<11)&(l.X%4<2),'ffdc98')
    elif t==2:
        for x in range(0,64,16): m=l.rect(x+.5,-6,x+15.5,11,5); l.fill(m,a,b,0,11,rim=.35,dark=.22,soft=1.4)
        l.fill((l.Y>=11)&(l.Y<13),C(FILL[t][1])*.8,al=.5)
    else:
        for x in range(0,64,16): l.fill(l.rect(x+.4,0,x+15.6,9,1.5),a,b,0,9,rim=.35,dark=.2,soft=1); l.fill(l.oval(x+4,5,1,1)|l.oval(x+12,5,1,1),b*.72)
        l.fill((l.Y>=9)&(l.Y<11.5),C(FILL[t][1])*.78,al=.55)
    lip=l.done()[0][:16]
    a=a+(255-a)*.10; q=Pic(64,96); q.fill(np.ones_like(q.a,bool),a*.985)
    for k in(0,1,2):
        r=np.random.RandomState(8+t)
        if t in(1,4,5):
            for _ in range(26): x,y=r.rand()*64,r.rand()*32; q.fill(q.oval(x,y+k*32,3+r.rand()*5,1.2+r.rand()*1.6),a+(255-a)*.22 if _%2 else b+(a-b)*.55,al=.6)
        elif t==0: q.fill((q.Y%32>3)&(q.Y%32<5.5),'ffdc98'); q.fill((q.Y%32>27)&(q.Y%32<29.5),'ffdc98'); [q.fill(q.oval(x,16+k*32,4.5,4.5),a+(255-a)*.3,al=.8) for x in(8,24,40,56)]
        elif t==2: [q.fill(q.rect(i*16+(j%2)*8+.5,j*8+.5+k*32,i*16+(j%2)*8+15.5,j*8+9+k*32,4),a,b+(a-b)*.4,rim=.3,dark=.14,soft=1.1) for j in range(4) for i in range(4)]
        else: [q.fill(q.rect(i*16+.5,k*32-1,i*16+15.5,k*32+33,1),a+(i%2)*6-3,a+(i%2)*6-6,rim=.2,dark=.14,soft=1) for i in range(4)]
    top=q.done()[0][32:64]
    BR=[('9cc8f0','7cace0'),('ecc898','d8ac7c'),('f0a498','dc8884'),('94d8d0','74c0bc'),('b0a8bc','9890a8'),('d0f0ff','a8dcf8')][t]; z=Pic(16,32); z.fill(np.ones_like(z.a,bool),C(BR[1])*.80)
    for yy in(0,16):
        if t==5: z.fill(z.rect(.4,yy+.4,15.6,yy+15.6,2.5),BR[0],BR[1],yy,yy+16,rim=.6,dark=.15,soft=1.3); z.fill(z.poly([(3,yy+10),(10,yy+3),(12,yy+3),(3,yy+12)]),'ffffff',al=.5)
        else: [z.fill(z.rect(x0+.5,yy+y+.5,x1-.5,yy+y+7.5,1.6),BR[0],BR[1],yy+y,yy+y+8,rim=.4,dark=.18,soft=.9) for y,x0,x1 in((0,0,8),(0,8,16),(8,-4,4),(8,4,12),(8,12,20))]
        if yy==16: z.fill((z.Y>=16)&(z.Y<17.6),C(BR[0])+(255-C(BR[0]))*.5)
    brick=z.done()[0]; PL=[('f49890','e07c80'),('ecc08c','d49c6c'),('ecc08c','d49c6c'),('ecc890','d4a870'),('b4b0c4','9894b0'),('c8ecff','a0d4f4')][t]; z=Pic(16,8); z.fill(np.ones_like(z.a,bool),PL[0],PL[1]); z.fill(z.Y<1.4,C(PL[0])+(255-C(PL[0]))*.45); z.fill(z.Y>6.4,C(PL[1])*.86); z.fill((z.X>7.4)&(z.X<8.4),C(PL[1])*.88,al=.7); plank=z.done()[0]
    return fill,lip,top,brick,plank
def bilateral(c,a,rs=.20,n=3):
    """strokes melt into soft shades, clear borders stay. c: h w 3, 0..1; a: solid"""
    h,w=a.shape; o=np.zeros_like(c); W=np.zeros((h,w)); P=np.pad(c,((n,n),(n,n),(0,0)),mode='edge'); A=np.pad(a.astype(float),n,mode='edge')
    for dy in range(-n,n+1):
        for dx in range(-n,n+1): q=P[n+dy:n+dy+h,n+dx:n+dx+w]; k=np.exp(-(dx*dx+dy*dy)/(2*(n*.6)**2)-((q-c)**2).sum(-1)/(2*rs*rs))*A[n+dy:n+dy+h,n+dx:n+dx+w]; o+=q*k[...,None]; W+=k
    return o/np.maximum(W,1e-6)[...,None]
if __name__=='__main__':
    from multiprocessing import Pool
    import sys
    with Pool(4) as q: F=q.map(far,range(6)); N=q.map(near,range(6)); G=q.map(ground,range(6))
    W=np.zeros((3*200,1028,3))
    for t in range(6):
        s=np.concatenate([np.repeat(run(SKY[t],192)[:1],32,0),run(SKY[t],192),np.repeat(run(SKY[t],192)[-1:],32,0)]); im=np.repeat(s[:,None],256,1)
        for c,a in(F[t],N[t]): im=np.where(a[...,None],c,im)
        im=im[32:224]; f,l,tp,b,pl=G[t]; g=im.copy(); g[160:168]=np.tile(tp[:8],(1,4,1)); g[168:184]=np.tile(l,(1,4,1)); g[184:192]=np.tile(f[:8],(1,4,1)); g[96:128,100:116]=b; g[120:128,40:88]=np.tile(pl,(1,3,1)); y,x=t//2*200,t%2*514; W[y:y+192,x:x+256]=im; W[y:y+192,x+257:x+513]=g
    Image.fromarray(np.uint8(np.clip(W,0,255))).save(sys.argv[1])
