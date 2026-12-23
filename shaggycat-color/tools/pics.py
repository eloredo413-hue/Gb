"""Full-screen colour pictures: the title and ending from the photo, and the world map."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import logo as LG, art
q5=lambda c:np.clip(np.round(np.asarray(c,float)/255*31),0,31)*255/31
W=np.array([.75,.9,.65])
def fit(A,npal,seed=1,trials=6,hot=()):
    """RGB 144x160 -> index picture, palette of every tile, palettes"""
    rng=np.random.default_rng(seed); T=A.reshape(18,8,20,8,3).transpose(0,2,1,3,4).reshape(360,64,3).astype(float)
    T0=T; T=np.concatenate([T]+[T[list(hot)]]*25) if hot else T; NT=len(T)
    def km(P,C,n):
        if C is None: l=P@[.3,.6,.1]; o=np.argsort(l); C=np.array([P[s].mean(0) for s in np.array_split(o,4)])
        for _ in range(n):
            a=(((P[:,None]-C)*W)**2).sum(-1).argmin(1); C=np.array([P[a==i].mean(0) if (a==i).any() else P[rng.integers(len(P))] for i in range(4)])
        return C
    best=None; m=np.c_[T.mean(1),T.std(1)*.8]
    for _ in range(trials):
        C=m[rng.choice(NT,npal,False)]
        for _ in range(12):
            a=((m[:,None]-C)**2).sum(-1).argmin(1); C=np.array([m[a==i].mean(0) if (a==i).any() else m[rng.integers(NT)] for i in range(npal)])
        pal=None
        for it in range(10):
            pal=np.array([km(T[a==i].reshape(-1,3) if (a==i).any() else T[rng.integers(NT)],None if pal is None else pal[i],4) for i in range(npal)])
            e=(((T[:,None,:,None]-pal[None,:,None])*W)**2).sum(-1).min(-1).sum(-1); a=e.argmin(1)
        E=e.min(1).sum()
        if best is None or E<best[0]: best=(E,q5(pal))
    pal=best[1]; T=T0; a=(((T[:,None,:,None]-pal[None,:,None])*W)**2).sum(-1).min(-1).sum(-1).argmin(1); return a,pal
def dither(A,a,pal,s):
    B=A.astype(float).copy(); I=np.zeros((144,160),int)
    for y in range(144):
        for x in (range(160) if y%2==0 else range(159,-1,-1)):
            p=pal[a[y//8*20+x//8]]; c=np.clip(B[y,x],0,255); i=(((p-c)*W)**2).sum(-1).argmin(); I[y,x]=i; e=(c-p[i])*s; d=1 if y%2==0 else -1
            for dx,dy,k in((d,0,7),(-d,1,3),(0,1,5),(d,1,1)):
                if 0<=x+dx<160 and y+dy<144: B[y+dy,x+dx]+=e*k/16
    return I
def ramp(L,stops):
    x=[s[0] for s in stops]; return np.stack([np.interp(L,x,[s[1][k] for s in stops]) for k in range(3)],-1)
def colour_photo():
    """the photo is black and white: the floor becomes warm wood, the cat keeps its tuxedo and gets green eyes"""
    im=Image.open(H+'/cat.jpg').convert('L'); L=np.asarray(im,float)
    P=[(236,130),(262,108),(300,140),(345,175),(395,165),(440,100),(462,86),(468,190),(494,240),(496,296),(530,322),(530,350),(570,343),(640,346),(740,408),(832,488),(892,590),(918,690),(926,838),(1000,825),(1120,788),(1220,728),(1270,680),(1272,580),(1300,570),(1346,620),(1354,700),(1322,762),(1240,832),(1100,900),(950,955),(880,960),(850,998),(800,1016),(640,1022),(540,1024),(512,1008),(440,1014),(398,995),(403,948),(455,935),(455,850),(430,740),(380,650),(340,600),(290,562),(254,515),(248,460),(242,340),(236,230)]
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon(P,fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(4)),float)[...,None]/255
    floor=ramp(L,[(0,(38,18,22)),(45,(104,54,38)),(90,(176,104,60)),(140,(226,158,96)),(255,(255,226,170))])
    fur=ramp(L,[(0,(10,10,20)),(40,(28,30,52)),(90,(96,100,132)),(170,(206,204,222)),(230,(255,250,244)),(255,(255,255,255))])
    A=floor*(1-m)+fur*m
    def tint(cx,cy,rx,ry,stops):
        t=Image.new('L',im.size,0); ImageDraw.Draw(t).ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=255); t=np.asarray(t.filter(ImageFilter.GaussianBlur(3)),float)[...,None]/255
        return A*(1-t)+ramp(L,stops)*t
    for c in((351,259,24,17),(452,249,20,18)): A=tint(*c,[(0,(10,12,18)),(110,(56,120,32)),(200,(136,208,40)),(255,(192,248,72))])
    for c in((268,190,20,42),(447,152,14,34)): A=tint(*c,[(0,(18,10,20)),(60,(110,60,72)),(150,(220,150,150)),(255,(255,214,206))])
    return Image.fromarray(np.clip(A,0,255).astype(np.uint8))
def shrink(im,box,w,h,g=1.):
    a=np.asarray(im.crop(box).resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,90,2)),float)/255; return np.clip(a**g*1.08,0,1)*255
def glyph(c):
    t=np.zeros((8,8),int)
    if c in art.WIDE: t[:7,:7]=[[q=='#' for q in r.ljust(7,'.')] for r in art.WIDE[c].split()]
    elif c in art.G:
        b=bytes.fromhex(art.G[c])
        for x in range(5):
            for y in range(7):
                if b[x]>>y&1: t[y,x+1]=t[y,x+2]=1
    return t
def write(A,s,x,y,col,edge=None):
    m=np.zeros(A.shape[:2],bool)
    for c in s:
        g=glyph(c)>0; m[y:y+8,x:x+8]|=g; x+=8
    if edge is not None: A[LG.grow(m,2)]=edge
    A[m]=col
NAVY=(24,24,72); CREAM=(255,244,214)
def title():
    A=np.zeros((144,160,3)); A[:]=NAVY; A[:128]=shrink(colour_photo(),(60,0,1373,1050),160,128,.78)
    I=np.zeros((144,160),int); LG.stamp(I,'SHAGGY',63,4,25,5,fill=1,edge=2,rim=3,gap=1.1); LG.stamp(I,'CAT',92,38,27,6,fill=1,edge=2,rim=3,wide=1.15,gap=1.1)
    for k,c in((1,CREAM),(2,(176,32,64)),(3,(24,16,40))): A[I==k]=c
    A[126:128]=(248,184,64); return A
def ending():
    A=np.zeros((144,160,3)); A[:]=NAVY; A[:112]=shrink(colour_photo(),(120,60,920,620),160,112,.75); A[111:113]=(248,184,64)
    write(A,'THE FISH IS SAVED!',8,118,CREAM); write(A,'GOOD KITTY!',36,131,(248,200,88)); return A
NODES=[(22,93),(41,74),(32,48),(54,33),(77,49),(96,67),(119,61),(139,44),(148,68),(140,91),(121,104),(106,88),(80,100)]
def curve(P,step=1.0):
    """a smooth line through the points, one point every pixel or so; also where each given point comes on it"""
    P=[np.array(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]; at=[]
    for i in range(1,len(Q)-2):
        a,b,c,e=Q[i-1:i+3]; t0=0; t1=t0+np.linalg.norm(b-a)**.5; t2=t1+np.linalg.norm(c-b)**.5; t3=t2+np.linalg.norm(e-c)**.5
        def f(t):
            A1=(t1-t)/(t1-t0)*a+(t-t0)/(t1-t0)*b; A2=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c; A3=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*e
            B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2; B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3; return (t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2
        F=np.array([f(t) for t in np.linspace(t1,t2,400)]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(F,axis=0),axis=1))]; n=max(2,int(round(L[-1]/step)))
        at.append(len(o)); o+=[(np.interp(k*L[-1]/n,L,F[:,0]),np.interp(k*L[-1]/n,L,F[:,1])) for k in range(n)]
    at.append(len(o)); o.append(tuple(P[-1])); return o,at
def stroke(im,pts,rad,col,dy=0):
    a=np.asarray(im).copy(); yy,xx=np.mgrid[0:144,0:160]; m=np.zeros((144,160),bool)
    for x,y in pts: m|=(xx-x)**2+(yy-y-dy)**2<=rad*rad
    a[m]=col; return Image.fromarray(a)
G,G2,CR,BR,K_,RED=(120,200,96),(96,176,80),(248,224,152),(136,72,48),(40,32,64),(232,72,72); SEA,FOAM,DG,PU,GO=(56,152,224),(216,240,255),(40,128,72),(136,136,176),(255,208,72)
MAPPAL=[(G,DG,K_,(136,88,56)),(G,CR,BR,RED),(G,CR,K_,RED),(G,PU,K_,GO),(SEA,FOAM,CR,G),(SEA,FOAM,K_,RED),(CR,FOAM,BR,RED)]   # chosen by hand, so that every edge keeps one colour
def worldmap():
    im=Image.new('RGB',(160,144),G); d=ImageDraw.Draw(im); K=K_
    for y in range(0,128,4):                                          # mown grass
        for x in range((y//4%2)*4,160,8): d.point((x,y),fill=G2); d.point((x+1,y),fill=G2)
    sea,_=curve([(104,-8),(109,5),(116,15),(119,24),(132,30),(148,29),(168,31)])
    im=stroke(im,sea,3.2,CR); d=ImageDraw.Draw(im); d.polygon([(168,-8)]+[(x+1,y-1) for x,y in sea]+[(168,-8)],fill=SEA); im=stroke(im,sea,1.6,CR); d=ImageDraw.Draw(im)
    for x,y in((120,4),(152,24),(124,13),(130,22)): d.line((x,y,x+4,y),fill=FOAM)
    road,_=curve(NODES); road=[q for q in road if not(70<q[0]<97 and q[1]>80)]
    im=stroke(im,road,3.7,BR,.5); im=stroke(im,road,2.7,CR); d=ImageDraw.Draw(im)
    def tree(x,y): d.rectangle((x-1,y+4,x+1,y+7),fill=(136,88,56)); d.ellipse((x-5,y-6,x+5,y+4),fill=DG,outline=K); d.ellipse((x-3,y-4,x,y-1),fill=G)
    for t in((12,28),(36,12),(12,56),(76,16),(58,68),(52,112),(28,112),(100,116),(8,112)): tree(*t)
    m=Image.new('L',(160,144),0); q=ImageDraw.Draw(m); q.ellipse((128,72,170,115),fill=255); q.ellipse((136,66,175,100),fill=255); snow=np.asarray(m)>0; a=np.asarray(im).copy(); a[snow]=FOAM; im=Image.fromarray(a)      # the snowy hill, with a snowman and firs
    pt=[q for q in road if snow[min(143,int(q[1])),min(159,int(q[0]))]]; im=stroke(im,pt,3.7,BR,.5); im=stroke(im,pt,2.7,CR); d=ImageDraw.Draw(im)
    for x,y in((156,78),(156,92)): d.polygon([(x,y-7),(x-5,y+2),(x+5,y+2)],fill=G); d.line((x,y+3,x,y+4),fill=G)
    d.ellipse((144,104,151,111),fill=FOAM,outline=BR); d.ellipse((145,98,150,103),fill=FOAM,outline=BR); d.line((145,104,150,104),fill=RED)
    for x,y in((58,8),(62,12),(20,42),(16,12),(48,90),(72,116),(44,100),(90,72),(112,78)): d.point((x,y),fill=CR); d.point((x+1,y+1),fill=CR); d.point((x-1,y+1),fill=CR); d.point((x,y+2),fill=CR)      # flowers
    x,y,w,h=3,75,20,12                                               # home
    d.rectangle((x,y,x+w,y+h),fill=CR,outline=K); d.polygon([(x-3,y),(x+w//2,y-10),(x+w+3,y)],fill=RED,outline=K); d.rectangle((x+w//2-2,y+h-7,x+w//2+2,y+h),fill=K); d.rectangle((x+3,y+4,x+5,y+6),fill=K); d.rectangle((x+w-5,y+4,x+w-3,y+6),fill=K)
    for x,h in((88,11),(97,20),(107,14)):                             # town
        d.rectangle((x,48-h,x+10,48),fill=PU,outline=K)
        for y in range(51-h,46,4): d.rectangle((x+3,y,x+4,y+1),fill=GO); d.rectangle((x+7,y,x+8,y+1),fill=GO)
    d.polygon([(141,14),(141,2),(151,12),(141,12)],fill=FOAM,outline=K); d.polygon([(136,15),(152,15),(149,20),(139,20)],fill=RED,outline=K)
    d.rectangle((153,41,158,53),fill=CR,outline=K); d.rectangle((153,36,158,41),fill=RED,outline=K); d.line((154,47,157,47),fill=RED)
    d.ellipse((64,84,95,106),fill=PU,outline=K); d.ellipse((70,88,89,106),fill=K); d.rectangle((64,104,95,107),fill=G)   # the cellar door
    im=stroke(im,[q for q in road if q[0]>98 and not snow[min(143,int(q[1])),min(159,int(q[0]))]],2.7,CR); d=ImageDraw.Draw(im)
    d.polygon([(74,82),(74,74),(77,78),(80,73),(83,78),(86,74),(86,82)],fill=GO,outline=K)
    d.rectangle((0,128,160,144),fill=NAVY); d.line((0,126,160,126),fill=GO); d.line((0,127,160,127),fill=GO); return np.asarray(im,float)
def nodes(A):
    im=Image.fromarray(A.astype(np.uint8)); d=ImageDraw.Draw(im)
    for x,y in NODES: d.ellipse((x-5,y-4,x+5,y+4),fill=CR,outline=BR if x!=80 else K_); d.ellipse((x-2,y-2,x+2,y+2),fill=RED)
    return np.asarray(im,float)
def byhand(A,pals):
    """every tile gets the set of colours that suits it best"""
    P=np.array(pals,float); T=A.reshape(18,8,20,8,3).swapaxes(1,2).reshape(360,64,3); e=((T[:,None,:,None]-P[None,:,None])**2).sum(-1); a=e.min(-1).sum(-1).argmin(1); I=e[np.arange(360),a].argmin(-1)
    return I.reshape(18,20,8,8).swapaxes(1,2).reshape(144,160),a,P
def all():
    R=[]
    for n,A,k,s,t,hot in(('TITLE',title(),7,.65,9,(64,65,66)),('ENDPIC',ending(),8,.65,7,(85,86,88,105,106,108))):
        a,p=fit(A,k,trials=t,hot=hot); I=dither(A,a,p,s); R.append((n,I,a,p))
    I,a,p=byhand(nodes(worldmap()),MAPPAL); R.append(('MAPPIC',I,a,p))
    return R
if __name__=='__main__':
    o=Image.new('RGB',(3*484,436))
    for i,(n,I,a,p) in enumerate(all()): o.paste(Image.fromarray(p[a[np.arange(144)[:,None]//8*20+np.arange(160)//8],I].astype(np.uint8)).resize((480,432),0),(i*484,0))
    o.save(sys.argv[1])
