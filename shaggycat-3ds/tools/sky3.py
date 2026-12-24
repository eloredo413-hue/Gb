"""What lies far away, 1024 x 512: half a turn of the horizon, painted twice as large. It repeats sideways."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as G
import mats3 as MT
from mats3 import C,mix,tone,noise,smooth
W,H=2048,1024; HZ=720                                                   # HZ: where the horizon is
X,Y=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5)
def run(cs,p):
    cs=np.array([C(c,0) for c in cs]); t=np.clip(np.interp(np.arange(H),p,range(len(cs))),0,len(cs)-1); return np.repeat(np.stack([np.interp(t,range(len(cs)),cs[:,k]) for k in range(3)],-1)[:,None],W,1)
def sm(m,s=1.): return G(m.astype(float),(s,s),mode=('nearest','wrap'))
def clouds(c,seed,L,white=(255,255,255),low=(196,216,244),al=.96):
    """heaps of round puffs, lit from the upper left. L: x, y, size"""
    r=np.random.RandomState(seed)
    for x,y,k in L:
        h=np.zeros((H,W)); n=13; P=[]
        for i in range(n): t=(i+.5)/n*2-1; P.append((x+t*k*2.1,y-r.rand()*k*.34*(1-t*t)-k*.42*(1-abs(t))**.8,k*(.30+.44*(1-t*t)*(.7+.5*r.rand()))))
        for a,b,q in P: dx=(X-a+W/2)%W-W/2; d=1-(dx*dx+(Y-b)**2)/(q*q); h=np.maximum(h,np.sqrt(np.clip(d,0,1))*q)
        m=sm((h>0)&(Y<y+k*.16),1.6)*smooth(y+k*.20,y+k*.02,Y); hh=G(h,(k*.05+2,)*2,mode=('nearest','wrap')); gy,gx=np.gradient(hh); s=np.clip(.62-(-gx*.45-gy*.9)*-.55,0,1); s=np.clip(.55+(gx*.42+gy*.85)*.9,0,1); s=np.clip(s*.75+.35*smooth(y+k*.2,y-k*.8,Y),0,1); q=mix(np.array(low,float),np.array(white,float),smooth(.15,.80,s)); c=mix(c,q,m*al)
    return c
def ridge(c,f,top,bot,depth,tex=None,rim=.25,haze=None):
    y=f(X); m=sm(Y>y,.9); t=np.clip((Y-y)/depth,0,1); q=mix(C(top,.2),C(bot,.2),t); q=tone(q,rim*np.exp(-np.clip(Y-y,0,99)/7)); q=q if tex is None else tone(q,tex); return mix(c,q,m)
wv=lambda x,*L:sum(a*np.sin(x/W*2*np.pi*f+p) for f,a,p in L)
def wood(c,f,n,seed,k,top,bot,pine=False,snow=False):
    """a row of tree crowns along a line"""
    r=np.random.RandomState(seed); o=sorted([(r.rand()*W,r.rand()) for _ in range(n)],key=lambda q:q[1])
    for x,z in o:
        y=float(f(np.array([[x]]))[0,0])+z*k*.8; q=k*(.7+.6*r.rand()); s=int(q*2.6)+3; ix=np.arange(int(x)-s,int(x)+s+1); iy=np.arange(max(0,int(y-q*2.8)),min(H,int(y+q)+2)); XX,YY=np.meshgrid(ix,iy); a,b=C(top,.25),C(bot,.25); v=(r.rand()-.5)*.14
        if pine: t=np.clip((YY-(y-q*2.4))/(q*2.6),0,1); st=(t*4%1)*.30+.70; w=q*.80*t*st; m=smooth(.8,-.8,np.abs(XX-x)-w)*(YY>y-q*2.4)*(YY<y+q*.25); l=.45-(XX-x)/(q*1.7)-.2*(t*4%1); col=mix(b,a,np.clip(l,0,1)); col=mix(col,(250,252,255),((t*4%1)<.36)*(.9 if snow else 0))
        else:
            d=np.full(XX.shape,9.); l=np.zeros(XX.shape)
            for ox,oy,rr in((0,-.95,.80),(-.55,-.55,.60),(.55,-.52,.62),(0,-.35,.70)): u,w_=(XX-x-ox*q)/(rr*q),(YY-y-oy*q)/(rr*q); e=np.hypot(u,w_); g=e<1; l=np.where(g&(e<d)|g&(l==0),.52-u*.34-w_*.55,l); d=np.minimum(d,e)
            m=smooth(1.0,.94,d); m=np.maximum(m,((np.abs(XX-x)<q*.12)&(YY>y-q*.5)&(YY<y+q*.5))*.0); col=mix(b,a,np.clip(l+.12*np.sin(XX*.6+YY*.9)*np.sin(YY*.5-XX*.3),0,1))
        c[np.ix_(iy,ix%W)]=mix(c[np.ix_(iy,ix%W)],tone(col,v),m)
    return c
def rect(D,a,b,c,d,col):
    for k in(-W,0,W): D.rectangle([a+k,b,c+k,d],fill=tuple(int(q) for q in np.clip(col,0,255)))
def city(c,seed,base,hmin,hmax,wall,lit,haze,n=34):
    r=np.random.RandomState(seed); im=Image.fromarray(np.uint8(np.clip(c,0,255))); D=ImageDraw.Draw(im); x=0
    while x<W-30:
        w=int(44+r.rand()*76); w=min(w,W-x); h=hmin+(hmax-hmin)*r.rand()**1.5; col=tone(C(wall,.2),(r.rand()-.5)*.2); y=base-h; rect(D,x,y,x+w,H,col); rect(D,x,y,x+w*.16,H,tone(col,.12)); rect(D,x+w*.84,y,x+w,H,tone(col,-.14)); rect(D,x-3,y-6,x+w+3,y+2,tone(col,.20)); k=r.randint(5)
        if k==0: rect(D,x+w*.45,y-46,x+w*.45+4,y,tone(col,-.2))
        if k==1: rect(D,x+w*.3,y-24,x+w*.7,y,tone(col,-.06))
        if k==2:                                                          # a smaller storey on top, with a lit window or two and a rail
            rect(D,x+w*.18,y-34,x+w*.82,y-4,tone(col,.06)); rect(D,x+w*.70,y-34,x+w*.82,y-4,tone(col,-.12)); rect(D,x+w*.15,y-38,x+w*.85,y-32,tone(col,.22)); [rect(D,x+w*q,y-26,x+w*q+8,y-14,C(lit,.1) if r.rand()<.6 else tone(col,-.22)) for q in(.28,.50)]
        if k==4:                                                          # a water tank on legs
            m=x+w*.5; [rect(D,m+q,y-20,m+q+3,y,tone(col,-.25)) for q in(-12,9)]; rect(D,m-15,y-44,m+15,y-18,tone(col,-.10)); rect(D,m-15,y-44,m-9,y-18,tone(col,.06)); rect(D,m-17,y-48,m+17,y-42,tone(col,.16))
        for j in range(int((base-y)/26)):
            for i in range(int((w-14)/18)):
                on=r.rand()<.48; rect(D,x+10+i*18,y+16+j*26,x+19+i*18,y+29+j*26,C(lit,.1) if on else tone(col,-.22))
        x+=w+int(r.rand()*7)
    o=np.asarray(im,float); t=smooth(base-60,base+130,Y); return mix(o,C(haze,0),t*.92)
def house(D,x,y,s,wall,roof):
    """a small house far away, drawn four times as large and then shrunk: tiles, frames, shutters, a stone foot"""
    Z=6; w=s*Z; h=w*.60; ox,oy=int(w*.3),int(w*1.2); L=Image.new('RGBA',(int(w*1.6),int(w*1.5)),(0,0,0,0)); d=ImageDraw.Draw(L); I=lambda q:tuple(int(v) for v in np.clip(q,0,255))+(255,); X=lambda q:ox+w*q; Y=lambda q:oy-h*q; W_=C(wall,.1); R_=C(roof,.2); T=C('fffaf0',.05); r=np.random.RandomState(int(x))
    d.rectangle([X(0),Y(1),X(1),Y(0)],fill=I(W_)); d.rectangle([X(.70),Y(1),X(1),Y(0)],fill=I(tone(W_,-.12))); [d.rectangle([X(0),Y(1)+k*3,X(1),Y(1)+k*3+3],fill=I(tone(W_,-.26+.02*k)) if k<9 else None) for k in range(9)]; d.rectangle([X(-.02),Y(.09),X(1.02),Y(0)],fill=I(C('a8a8bc',.2))); [d.line([X(q),Y(.09),X(q),Y(0)],I(C('80809c',.2)),3) for q in np.linspace(0,1,9)]
    ch=[X(.70),Y(2.02),X(.80),Y(1.3)]; d.rectangle(ch,fill=I(C('c86c58',.2))); [d.line([ch[0],q,ch[2],q],I(C('984838',.2)),2) for q in np.arange(ch[1],ch[3],w*.035)]; d.rectangle([ch[0]-w*.015,ch[1]-w*.03,ch[2]+w*.015,ch[1]+w*.01],fill=I(C('c8c4d4',.2)))
    P=[(X(-.10),Y(.97)),(X(.12),Y(1.80)),(X(.88),Y(1.80)),(X(1.10),Y(.97))]; n=7
    for k in range(n):
        t0,t1=k/n,(k+1)/n; xa=lambda t:P[0][0]+(P[1][0]-P[0][0])*t; xb=lambda t:P[3][0]+(P[2][0]-P[3][0])*t; ya=lambda t:P[0][1]+(P[1][1]-P[0][1])*t; m=15
        for j in range(m): f=lambda t,q:(xa(t)+(xb(t)-xa(t))*q,ya(t)); o=.5*(k%2)/m; q0,q1=max(0,j/m-o),min(1,(j+1)/m-o+(1 if j==m-1 else 0)); d.polygon([f(t0,q0),f(t0,q1),f(t1,q1),f(t1,q0)],fill=I(tone(R_,.10*t0-.05+(r.rand()-.5)*.16)))
        d.line([(xa(t0),ya(t0)),(xb(t0),ya(t0))],I(tone(R_,-.34)),max(2,int(w*.012)))
    d.line([P[1],P[2]],I(tone(R_,.22)),int(w*.035)); d.line([P[0],P[1]],I(T),int(w*.024)); d.line([P[2],P[3]],I(T*.86),int(w*.024)); d.line([P[0],P[3]],I(T*.95),int(w*.020))
    for q in(.16,.66):
        d.rectangle([X(q)-w*.052,Y(.80),X(q+.17)+w*.052,Y(.36)],fill=I(C('5c9c78' if roof[0]=='e' else 'e8b8a0',.1))); d.rectangle([X(q)-w*.012,Y(.82),X(q+.17)+w*.012,Y(.34)],fill=I(T)); d.rectangle([X(q),Y(.79),X(q+.17),Y(.37)],fill=I(C('70bcf0',.1))); d.polygon([(X(q),Y(.50)),(X(q),Y(.62)),(X(q+.17),Y(.79)),(X(q+.17),Y(.68))],fill=I(C('c8ecff',.05))); d.line([X(q+.085),Y(.79),X(q+.085),Y(.37)],I(T),int(w*.014)); d.line([X(q),Y(.58),X(q+.17),Y(.58)],I(T),int(w*.014)); d.rectangle([X(q)-w*.03,Y(.35),X(q+.17)+w*.03,Y(.30)],fill=I(T*.94)); [d.ellipse([X(q+g)-w*.018,Y(.40)-w*.018,X(q+g)+w*.018,Y(.40)+w*.018],fill=I(C(c,.1))) for g,c in((.02,'f05060'),(.06,'ffd040'),(.10,'f05060'),(.15,'ffd040'))]
    d.rectangle([X(.42),Y(.72),X(.58),Y(0)],fill=I(T)); d.rectangle([X(.44),Y(.68),X(.56),Y(.02)],fill=I(C('4c88d0' if roof[0]=='e' else 'd8604c',.2))); d.rectangle([X(.46),Y(.62),X(.54),Y(.44)],fill=I(C('b8e4ff',.05))); d.ellipse([X(.535)-4,Y(.32)-4,X(.535)+4,Y(.32)+4],fill=(248,200,80,255)); d.polygon([(X(.38),Y(.74)),(X(.5),Y(.92)),(X(.62),Y(.74))],fill=I(tone(R_,.05))); d.line([(X(.38),Y(.74)),(X(.5),Y(.92)),(X(.62),Y(.74))],I(T),int(w*.018))
    L=L.resize((L.width//Z,L.height//Z),1); D._image.paste(L,(int(x-ox/Z),int(y-oy/Z)),L)
def make(t):
    if t==1:
        c=run(['1c74e4','48a4f8','9cd4fc','dcf2fc','dcf2fc'],[0,250,520,720,H]); c=clouds(c,3,[(300,520,120),(900,430,150),(1500,540,110),(1900,400,90),(640,620,70),(1240,630,80)]); c=ridge(c,lambda x:610+wv(x,(2,34,1),(5,18,2),(9,8,0)),'a4d0e8','b8e0e4',160,noise(4,30,W,H,3)*.05); c=ridge(c,lambda x:660+wv(x,(3,26,2),(4,18,0),(7,7,4)),'80c89c','a0dca0',120,noise(5,40,W,H,3)*.05); f=lambda x:702+wv(x,(2,14,3),(5,13,1)); c=wood(c,f,130,4,25,'6cc458','2c8c4c'); c=ridge(c,lambda x:f(x)+16,'84d850','58b844',90,noise(6,60,W,H,3)*.07); im=Image.fromarray(np.uint8(np.clip(c,0,255))); D=ImageDraw.Draw(im); [house(D,x,int(f(np.array([[x+20]]))[0,0])+44,s,'fff0dc',r) for x,s,r in((210,54,'e45848'),(330,46,'4c84d8'),(1130,56,'e45848'),(1680,48,'48a878'))]; c=np.asarray(im,float); g=lambda x:762+wv(x,(3,10,2),(7,6,1)); c=wood(c,g,90,9,34,'58c440','20803c'); return ridge(c,lambda x:g(x)+22,'5cc440','40a438',160,noise(7,70,W,H,3)*.08)
    if t==2:
        c=run(['3c48c4','8058d0','e878a8','ffb078','ffe0a8','ffe0a8'],[0,220,440,600,740,H]); c=clouds(c,5,[(260,470,100),(820,360,130),(1250,500,84),(1860,440,110),(560,600,60)],(255,232,214),(214,134,190)); c=city(c,2,760,90,260,'b088d0','ffd488','f4b4b4'); c=city(c,6,820,60,240,'7c5cb4','ffc858','f0b8b8'); return mix(c,C('f0b4b4',0),smooth(HZ-150,HZ-6,Y))
    if t==3:
        c=run(['1870e0','40a0f8','90d0fc','e0f4fc','e0f4fc'],[0,250,500,700,H]); c=clouds(c,8,[(200,470,120),(760,560,90),(1200,430,150),(1720,540,110),(980,640,60),(1980,640,64)]); c=ridge(c,lambda x:648+wv(x,(2,30,2),(3,22,4),(8,6,0))+30*smooth(200,700,np.abs((x-1300+W/2)%W-W/2)),'98c4dc','a8d4e4',90,noise(4,30,W,H,3)*.05); s=Y>HZ-6; q=run(['4cb4e8','2490dc','1c78cc'],[HZ-6,820,H]); r=np.random.RandomState(1); g=np.zeros((H,W)); 
        for i in range(700): y=HZ-2+(r.rand()**1.7)*250; l=(4+(y-HZ)*.32)*(1+r.rand()); x=r.rand()*W; th=1+(y-HZ)*.016; yy=slice(int(y),int(y+th)+1); xx=np.arange(int(x-l),int(x+l))%W; g[yy,xx]=np.maximum(g[yy,xx],.75)
        q=mix(q,(232,250,255),G(g,(0,2),mode=('nearest','wrap'))*.55); c=np.where(s[...,None],q,c); im=Image.fromarray(np.uint8(np.clip(c,0,255))); D=ImageDraw.Draw(im)
        for x,k in((420,1.),(860,.7),(1560,.85)): y=HZ+8; D.polygon([(x-30*k,y-6*k),(x+30*k,y-6*k),(x+20*k,y+7*k),(x-20*k,y+7*k)],fill=(196,72,56)); D.polygon([(x+2,y-78*k),(x+2,y-9*k),(x+30*k,y-9*k)],fill=(252,250,244)); D.polygon([(x-3,y-66*k),(x-3,y-9*k),(x-26*k,y-9*k)],fill=(240,222,206))
        return np.asarray(im,float)
    if t==5:
        c=run(['3c7ce0','78b0f4','b8dcfc','f0f6ff','f0f6ff'],[0,250,520,720,H]); c=clouds(c,11,[(420,430,110),(1050,540,90),(1640,400,130),(1980,600,60)],(255,255,255),(206,220,248))
        def peak(x,seed,n,lo,hi): r=np.random.RandomState(seed); y=np.full(np.shape(x),760.); 
        r=np.random.RandomState(4)
        for lay,(b,h1,h2,sh,li) in enumerate(((700,130,300,'8ca8dc','c4d8f8'),(740,90,210,'7898d0','b4ccf4'))):
            for i in range(9): px,h,w=(i+.5+r.randn()*.25)*W/9,h1+(h2-h1)*r.rand(),1.25+.4*r.rand(); dx=(X-px+W/2)%W-W/2; rg=noise(20+i+lay*9,60,W,H,4)*20; e=b-h+np.abs(dx+rg*.6)/w+rg*.35; m=sm(Y>e,1.); rib=noise(60+i+lay*9,14,W,H,4); snowl=smooth(2.5,-2.5,(Y-(b-h))-(h*.46+28*np.sin(dx*.09)*np.sin(dx*.041+i)+rg+rib*26)); left=smooth(4,-4,(dx+rg*1.3+rib*16)-(Y-(b-h))*.12); k_=np.clip(rib*.9+.35*np.sin((dx*.8+Y*1.1)*.045+rg*.14),-1,1)[...,None]; rock=mix(np.broadcast_to(C(sh,.1),(H,W,3)),C(li,.1),left)*(1+.13*k_); ice_=mix(np.broadcast_to(np.array([188,206,244.]),(H,W,3)),np.array([253,254,255.]),left)*(1+.05*np.clip(k_,-1,.4)); q=np.clip(mix(rock,ice_,snowl),0,255); c=mix(c,q,m)
            c=mix(c,C('e8f0fc',0),smooth(b-90,b+30,Y)*.55)
        f=lambda x:722+wv(x,(2,16,1),(5,9,3)); c=wood(c,f,150,5,26,'5ca49c','2c6c70',True,True); c=ridge(c,lambda x:f(x)+16,'f4f8ff','dce8fc',120); g=lambda x:776+wv(x,(3,11,2),(6,6,4)); c=wood(c,g,70,6,38,'48988c','1c5c5c',True,True); return ridge(c,lambda x:g(x)+24,'ffffff','e4eefc',160)
def night(c,t):
    """the same land by night: deep blue, paler towards the horizon; in the town the windows are lit"""
    if t==2: c=run(['0c1038','202058','443878','6c5494','6c5494'],[0,260,520,720,H]); c=clouds(c,5,[(260,470,100),(820,360,130),(1250,500,84),(1860,440,110),(560,600,60)],(104,92,160),(52,46,104),.7); c=city(c,2,760,90,260,'4c4484','ffd070','5c4c88'); c=city(c,6,820,60,240,'302c60','ffc048','4c4078'); return mix(c,C('3c2c5c',0),smooth(HZ-150,HZ-6,Y))
    l=(c@np.array([.3,.55,.15]))[...,None]/255; q=run(['0a1238','182a64','35508c','4c6ca4','4c6ca4'],[0,300,560,720,H]); k=smooth(HZ-130,HZ+10,Y)[...,None]; sky=q*.86+(np.clip(l-.72,0,1)*np.array([110,124,170.])); land=(c*.35+l*255*.35)*np.array([.34,.44,.86]); m=np.clip(np.abs(c-G(run([ '888888','888888'],[0,H]),0)).sum(-1,keepdims=True)*0+k,0,1); return sky*(1-m)+(land*.85+q*.15)*m
def bodies():
    """the sun, the setting sun, and the moon"""
    N=256; y,x=(np.mgrid[0:N,0:N]+.5)/N*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); out=[]
    for n,core,rim,halo in(('sun','fffdf0','ffe884','fff2b0'),('sunl','fff4d0','ffb44c','ff9c64')):
        d=smooth(.372,.360,r); ray=.10*np.cos(a*12)*smooth(.36,.60,r); g=np.clip(np.exp(-np.clip(r-.36,0,9)/.17)*.62+ray*.5*np.exp(-np.clip(r-.36,0,9)/.2),0,1)*smooth(1.,.80,r); col=mix(np.ones((N,N,3))*C(halo,0),mix(np.ones((N,N,3))*C(core,0),C(rim,0),smooth(.12,.37,r)),d); out.append((n,np.concatenate([col,(np.maximum(d,g)*255)[...,None]],-1)))
    h=noise(61,5,N,N,4); z=np.sqrt(np.clip(.36**2-r*r,0,1))/.36; c=mix(np.ones((N,N,3))*C('fffbe8',0),C('c4c8dc',0),smooth(.05,.5,h)*.7)
    for p,q,s in((-.12,-.10,.075),(.10,.06,.055),(-.04,.17,.045),(.16,-.15,.035),(-.20,.08,.03),(.03,-.22,.028)): e=np.hypot(x-p,y-q); c=mix(c,C('b4b8d0',0),smooth(s,s*.8,e)*.75); c=mix(c,C('ffffff',0),smooth(s*.25,0,np.abs(e-s))*(x+y<p+q)*.5)
    c=c*(.62+.38*smooth(0,.45,z))[...,None]; d=smooth(.366,.354,r); g=np.exp(-np.clip(r-.35,0,9)/.15)*.42*smooth(1.,.8,r); out.append(('moon',np.concatenate([mix(np.ones((N,N,3))*C('b8c8ff',0),c,d),(np.maximum(d,g)*255)[...,None]],-1))); return out
def half(c): return c.reshape(H//2,2,W//2,2,3).mean((1,3))
if __name__=='__main__':
    import sys; from multiprocessing import Pool
    with Pool(4) as p: R=p.map(make,[1,2,3,5]); R=[q for t,c in zip((1,2,3,5),R) for q in(c,night(c,t))]
    Image.fromarray(np.uint8(np.clip(np.concatenate([half(r) for r in R]),0,255))).save(sys.argv[1])
