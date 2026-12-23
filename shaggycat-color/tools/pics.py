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
NODES=[(22,92),(40,72),(30,46),(56,30),(80,52),(98,70),(116,48),(140,40),(136,70),(118,94),(82,100)]
def worldmap():
    im=Image.new('RGB',(160,144),(120,200,96)); d=ImageDraw.Draw(im); K=(40,32,64)
    for y in range(0,128,4):                                          # mown grass
        for x in range((y//4%2)*4,160,8): d.point((x,y),fill=(96,176,80)); d.point((x+1,y),fill=(96,176,80))
    d.polygon([(160,0),(108,0),(112,10),(124,18),(122,28),(134,32),(160,30)],fill=(56,152,224)); d.line([(108,0),(112,10),(124,18),(122,28),(134,32),(160,30)],fill=(248,224,152),width=3)
    for x,y in((128,6),(144,12),(134,20),(152,22),(120,8)): d.line((x,y,x+5,y),fill=(168,224,248))
    for a,b in zip(NODES,NODES[1:]): d.line([a,b],fill=(168,112,64),width=5)
    for a,b in zip(NODES,NODES[1:]): d.line([a,b],fill=(248,224,152),width=3)
    def tree(x,y): d.ellipse((x-5,y-6,x+5,y+4),fill=(48,136,72),outline=K); d.ellipse((x-3,y-5,x+1,y-1),fill=(128,208,96)); d.rectangle((x-1,y+4,x+1,y+7),fill=(136,80,56))
    for p in((12,28),(44,16),(18,60),(70,16),(66,68),(96,24),(150,90),(60,116),(28,118),(100,118),(8,112)): tree(*p)
    def house(x,y,w,h,wall,roof):
        d.rectangle((x,y,x+w,y+h),fill=wall,outline=K); d.polygon([(x-3,y),(x+w//2,y-10),(x+w+3,y)],fill=roof,outline=K); d.rectangle((x+w//2-2,y+h-7,x+w//2+2,y+h),fill=(136,80,56)); d.rectangle((x+3,y+3,x+5,y+5),fill=(255,240,144)); d.rectangle((x+w-5,y+3,x+w-3,y+5),fill=(255,240,144))
    house(4,76,22,12,(255,232,192),(216,72,72))
    for x in range(20,52,4):                                          # garden
        d.point((x,36),fill=(255,136,176)); d.point((x+2,39),fill=(255,240,144)); d.point((x+1,58),fill=(255,136,176))
    for x,h in((74,18),(84,26),(95,20)):                              # town
        d.rectangle((x,48-h+14,x+9,48),fill=(152,112,184),outline=K)
        for y in range(48-h+17,46,4): d.point((x+3,y),fill=(255,240,144)); d.point((x+6,y),fill=(255,240,144))
    d.polygon([(140,14),(140,2),(150,12)],fill=(255,255,255),outline=K); d.polygon([(134,15),(152,15),(149,20),(137,20)],fill=(200,96,64),outline=K)
    d.rectangle((124,30,128,42),fill=(255,255,255),outline=K); d.rectangle((124,26,128,30),fill=(232,72,72),outline=K)
    d.ellipse((66,84,98,106),fill=(128,136,152),outline=K); d.ellipse((72,88,92,106),fill=(56,48,80),outline=K); d.rectangle((66,103,98,107),fill=(120,200,96))   # the cellar door
    d.polygon([(76,82),(76,74),(79,78),(82,73),(85,78),(88,74),(88,82)],fill=(255,208,72),outline=K)
    d.rectangle((0,128,160,144),fill=NAVY); d.line((0,127,160,127),fill=(248,184,64)); d.line((0,126,160,126),fill=(248,184,64)); return np.asarray(im,float)
def nodes(A):
    im=Image.fromarray(A.astype(np.uint8)); d=ImageDraw.Draw(im)
    for x,y in NODES: d.ellipse((x-4,y-3,x+4,y+3),fill=(255,255,255),outline=(40,32,64)); d.ellipse((x-2,y-1,x+2,y+1),fill=(232,72,72))
    return np.asarray(im,float)
def all():
    R=[]
    for n,A,k,s,t,hot in(('TITLE',title(),7,.65,9,(64,65,66)),('ENDPIC',ending(),8,.65,7,(85,86,88,105,106,108)),('MAPPIC',nodes(worldmap()),7,0,10,())):
        a,p=fit(A,k,trials=t,hot=hot); I=dither(A,a,p,s); R.append((n,I,a,p))
    return R
if __name__=='__main__':
    o=Image.new('RGB',(3*484,436))
    for i,(n,I,a,p) in enumerate(all()): o.paste(Image.fromarray(p[a[np.arange(144)[:,None]//8*20+np.arange(160)//8],I].astype(np.uint8)).resize((480,432),0),(i*484,0))
    o.save(sys.argv[1])
