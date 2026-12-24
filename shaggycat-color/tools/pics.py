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
T8=lambda *P:[(x*8+3.5,y*8+3.5) for x,y in P]                      # the middle of a tile
NODES=T8((3,14),(8,14),(8,10),(4,6),(8,3),(13,3),(13,7),(17,7),(17,10),(17,14),(14,14),(11,14),(11,12))
BENDS={2:T8((8,6)),3:T8((4,3))}                                   # after these stages the road turns a corner
def curve(P,r=5):
    """the road: straight pieces along the tiles, with round corners; a point for every pixel, and where each stage is on it"""
    o=[]; at=[]; L=[]
    for i,p in enumerate(P): L+=[(p,1)]+[(q,0) for q in BENDS.get(i,[])]
    pt=[np.array(p) for p,_ in L]; O=[]
    for i,(p,s) in enumerate(L):
        p=np.array(p)
        if 0<i<len(L)-1:
            a=pt[i-1]-p; b=pt[i+1]-p; a/=np.linalg.norm(a); b/=np.linalg.norm(b)
            if abs(a@b)<.1:                                       # a quarter of a circle
                c=p+(a+b)*r; q=[c-(b*np.cos(t)+a*np.sin(t))*r for t in np.linspace(0,np.pi/2,9)]; O+=[(k,s and n==4) for n,k in enumerate(q)]; continue
        O.append((p,s))
    d=np.r_[0,np.cumsum([np.linalg.norm(O[i+1][0]-O[i][0]) for i in range(len(O)-1)])]; xs=[p[0] for p,_ in O]; ys=[p[1] for p,_ in O]; n=int(round(d[-1]))
    o=[(np.interp(k*d[-1]/n,d,xs),np.interp(k*d[-1]/n,d,ys)) for k in range(n+1)]; at=[int(round(d[i]*n/d[-1])) for i,(p,s) in enumerate(O) if s]; assert len(at)==len(P); return o,at
def disc(pts,rad):
    yy,xx=np.mgrid[0:144,0:160]; m=np.zeros((144,160),bool)
    for x,y in pts: m|=(xx-x)**2+(yy-y)**2<=rad*rad
    return m
def rim(m):                                                       # the last pixel inside: an outline that is one pixel everywhere
    return m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1))
G,CR,BR,K_,RED=(128,208,96),(255,232,168),(136,72,48),(40,32,72),(232,72,72); SEA,FOAM,DG,PU,GO=(64,160,232),(232,248,255),(40,136,80),(160,152,200),(255,208,72); VI,WD=(176,96,168),(176,112,64)
MAPPAL=[(G,DG,K_,WD),(G,CR,BR,RED),(G,PU,K_,GO),(G,VI,K_,GO),(SEA,FOAM,CR,G),(SEA,FOAM,K_,RED),(FOAM,CR,BR,RED)]   # chosen by hand, so that every edge keeps one colour
def worldmap():
    im=Image.new('RGB',(160,144),G); d=ImageDraw.Draw(im); K=K_
    yy,xx=np.mgrid[0:144,0:160]; road,_=curve(NODES); m=disc(road,4.05)
    # the sea with its beach, and the snow: both have soft, round edges
    sea=(((xx-164)/46.)**2+((yy+4)/52.)**2<1)|((xx>119)&(yy<14)); beach=disc(np.argwhere(rim(sea))[:,::-1],3.2)&~sea; beach|=(xx>118)&(yy<8)&~sea
    a=np.asarray(im).copy(); a[beach]=CR; a[sea]=SEA; a[rim(sea)&(xx<158)&(yy>1)]=FOAM
    snow=(xx>121+np.round(1.6*np.sin(yy/4.3)))&(yy>73+np.round(1.4*np.sin(xx/5.)))&(np.maximum(0,128-xx)**2+np.maximum(0,80-yy)**2<62)&(yy<128); a[snow]=FOAM; a[rim(snow)&(xx<159)&(yy<127)]=SEA
    im=Image.fromarray(a); d=ImageDraw.Draw(im)
    for x,y in((124,4),(141,27),(133,33)): d.line((x,y,x+3,y),fill=FOAM); d.line((x+2,y+1,x+5,y+1),fill=FOAM)
    def tree(c,r):                                                # its top left tile; 16 x 16
        x,y=c*8,r*8; d.rectangle((x+6,y+11,x+9,y+14),fill=WD,outline=K); d.ellipse((x+1,y,x+14,y+12),fill=DG,outline=K); d.ellipse((x+4,y+2,x+8,y+5),fill=G); d.point([(x+10,y+8),(x+6,y+8)],fill=G)
    def bush(c,r): x,y=c*8,r*8; d.ellipse((x,y,x+7,y+8),fill=DG,outline=K); d.line((x+1,y+7,x+6,y+7),fill=K); d.point((x+3,y+2),fill=G); d.point((x+2,y+3),fill=G)
    def tuft(c,r,q=0): x,y=c*8+1+q,r*8+3-q; d.line((x,y,x+1,y+2),fill=DG); d.line((x+4,y,x+3,y+2),fill=DG); d.line((x+2,y+1,x+2,y+2),fill=DG)
    def flower(c,r):
        for x,y in((c*8+2,r*8+5),(c*8+5,r*8+2)): d.line((x-1,y,x+1,y),fill=CR); d.line((x,y-1,x,y+1),fill=CR); d.point((x,y),fill=RED)
    for t in((0,0),(2,0),(0,2),(2,3),(6,4),(5,7),(0,8),(10,0),(5,0),(6,11),(12,12)): tree(*t)
    for t in((0,12),(0,13),(13,9),(9,12),(10,15),(5,15),(13,0),(7,1),(14,5)): bush(*t)
    for x in((4,1),(9,1),(1,4),(5,5),(5,9),(9,11),(7,13),(2,15),(15,5),(9,8),(12,1),(3,8),(6,9),(14,9),(2,9)): tuft(*x)
    for x in((3,2),(7,0),(0,5),(5,4),(7,8),(0,10),(6,13),(12,15),(10,13),(14,4),(3,9),(9,9),(9,0),(0,15)): flower(*x)
    a=np.asarray(im).copy(); q=((xx-11.5)/12.2)**2+((yy-55.5)/7.6)**2; a[q<1]=CR; a[((xx-11.5)/9.6)**2+((yy-55.5)/5.4)**2<1]=SEA; im=Image.fromarray(a); d=ImageDraw.Draw(im); d.line((8,53,12,53),fill=FOAM); d.line((12,57,15,57),fill=FOAM)      # a pond
    # home
    x,y=8,86; d.rectangle((x+3,y+10,x+36,y+25),fill=CR,outline=BR); d.polygon([(x,y+10),(x+9,y),(x+30,y),(x+39,y+10)],fill=RED,outline=BR)
    for q in(3,6): d.line((x+10-q+1,y+q,x+29+q-1,y+q),fill=BR)
    d.rectangle((x+27,y-4,x+31,y+1),fill=CR,outline=BR); d.rectangle((x+16,y+14,x+23,y+25),fill=BR); d.rectangle((x+17,y+15,x+22,y+25),fill=RED); d.point((x+21,y+20),fill=CR)
    for q in(6,28): d.rectangle((x+q,y+14,x+q+6,y+20),fill=BR); d.rectangle((x+q+1,y+15,x+q+5,y+19),fill=G); d.line((x+q+3,y+15,x+q+3,y+19),fill=BR)
    # town: two towers and a small house in one row
    for x,t,w in((72,38,11),(82,33,13)):
        d.rectangle((x,t,x+w-1,61),fill=PU,outline=K)
        for q in range(t+3,55,5):
            for c in(x+2,x+w-5): d.rectangle((c,q,c+2,q+2),fill=GO)
        d.rectangle((x+w//2-1,57,x+w//2+1,61),fill=K)
    d.rectangle((96,49,103,61),fill=CR,outline=BR); d.polygon([(96,49),(99,43),(100,43),(103,49)],fill=RED,outline=BR); d.rectangle((98,56,100,61),fill=BR); d.rectangle((98,51,101,53),fill=BR); d.line((99,52,100,52),fill=RED)
    # the castle of the Rat King
    d.rectangle((85,73,98,95),fill=VI,outline=K)
    for x in(80,96):
        d.rectangle((x,80,x+7,95),fill=VI,outline=K); d.polygon([(x,80),(x+3,72),(x+4,72),(x+7,80)],fill=GO,outline=K); d.rectangle((x+3,84,x+4,87),fill=K)
    for x in(85,90,95): d.rectangle((x,71,x+3,75),fill=VI,outline=K)
    d.rectangle((86,74,97,76),fill=VI); d.polygon([(87,82),(87,77),(89,79),(91,76),(92,76),(94,79),(96,77),(96,82)],fill=GO,outline=K); d.ellipse((87,85,96,95),fill=K); d.rectangle((87,90,96,95),fill=K)
    d.line((91,65,91,70),fill=K); d.polygon([(92,65),(96,66),(92,68)],fill=GO)
    # harbour: a boat and a lighthouse on its rock
    d.polygon([(136,15),(136,2),(147,13),(147,14)],fill=FOAM,outline=K); d.polygon([(129,16),(151,16),(147,22),(133,22)],fill=RED,outline=K); d.line((133,19,148,19),fill=FOAM)
    d.polygon([(151,36),(153,14),(157,14),(159,36)],fill=FOAM,outline=K); d.rectangle((153,18,157,21),fill=RED); d.rectangle((152,27,158,30),fill=RED); d.rectangle((153,8,157,14),fill=RED,outline=K); d.line((153,7,157,7),fill=K); d.point((155,6),fill=K); d.polygon([(147,39),(150,35),(160,35),(160,39)],fill=K); d.line((152,36,157,36),fill=FOAM)
    # the snowy hill
    def fir(x,y):
        for q,w in((0,3),(4,5),(8,7)): d.polygon([(x,y+q),(x-w,y+q+5),(x+w,y+q+5)],fill=G,outline=SEA)
        d.rectangle((x-1,y+13,x+1,y+14),fill=SEA)
    for x,y in((127,89),(152,89),(152,73) if 0 else (151,96) if 0 else (127,89)): fir(x,y)
    for x,y in((154,83),(126,123),(152,122)): d.line((x,y,x+3,y),fill=SEA)
    a=np.asarray(im).copy(); a[m]=CR; a[rim(m)]=BR; im=Image.fromarray(a); d=ImageDraw.Draw(im)
    d.rectangle((0,128,160,144),fill=K); return np.asarray(im,float)
def nodes(A):
    A=A.copy()
    for x,y in NODES[:-1]: m=disc([(x,y)],5.6); A[m]=RED; A[rim(m)]=BR; A[int(y-1.5):int(y+.5),int(x-2.5):int(x-.5)]=CR
    x,y=NODES[-1]; m=disc([(x,y)],4.1); A[int(y-3.5):int(y+4.5),int(x-3.5):int(x+4.5)]=G; A[m]=GO; A[rim(m)]=K_      # the last one, before the gate
    return A
def byhand(A,pals):
    """every tile gets the set of colours that suits it best"""
    P=np.array(pals,float); T=A.reshape(18,8,20,8,3).swapaxes(1,2).reshape(360,64,3); e=((T[:,None,:,None]-P[None,:,None])**2).sum(-1); a=e.min(-1).sum(-1).argmin(1); off=[(k%20,k//20) for k in range(320) if e[k,a[k]].min(-1).sum()>0]; print('map tiles with a colour too many:',off); I=e[np.arange(360),a].argmin(-1)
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
