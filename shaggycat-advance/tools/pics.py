"""The logo, the world map, the paw print paper of the menus and the photo at the end."""
import os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import logo as LG
from clay import Clay
import worlds as WO
def logo():
    I=np.zeros((160,240),int); LG.stamp(I,'SHAGGY',34,10,42,7,fill=1,edge=2,rim=3,gap=1.1); LG.stamp(I,'CAT',98,58,40,7,fill=1,edge=2,rim=3,wide=1.15,gap=1.1)
    F=I==1; O=I.copy(); y=np.arange(160)[:,None]                      # letters: cream, going to gold lower down, with a worn edge
    for y0,h in((10,42),(58,40)):
        m=F&(y>=y0)&(y<y0+h); t=(y-y0)/h; x=np.arange(240)[None]; n=((x*7+y*13)%5)/5*.10
        for k,a in enumerate((0,.42,.62,.80)): O[m&(t+n>=a)]=4+k
    e=(I==2); up=np.zeros_like(e); up[1:]=F[:-1]; O[(I==2)]=2; d=np.zeros_like(e); d[4:,:-3]=(F)[:-4,3:]; O[e&d&~up]=8
    return O,[(24,14,40),(112,20,48),(255,255,255),(255,250,226),(255,232,168),(255,208,104),(248,168,64),(184,36,64)] if 0 else [(255,0,255),(112,20,48),(20,12,36),(255,250,226),(255,232,168),(255,208,104),(248,168,64),(176,40,60)]
NODES=[(28,120),(58,106),(38,78),(60,50),(94,54),(104,84),(130,106),(164,114),(190,94),(214,68),(192,40),(162,32),(136,52)]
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
class M(WO.L):
    def col(s,c): return Clay.col(s,c)
def worldmap():
    c=M(240,160,1,0); c.wrap=False; c.pal=[(40,28,48)]; c.S=4; R=np.random.RandomState(4)
    c.rect(0,0,240,160,[(48,120,200)])
    for y in range(4,160,7):
        for x in range((y*13)%22,240,22): c.tube([(x,y),(x+4,y-1.2),(x+8,y)],.5,[(104,176,232)])
    land=[(6,30),(20,14),(48,20),(76,10),(104,18),(128,6),(170,4),(206,10),(232,26),(236,60),(230,92),(210,112),(190,126),(172,128),(150,122),(128,128),(110,122),(92,132),(66,130),(40,142),(12,138),(4,112),(10,84),(3,56)]
    for off,col in((6,(120,200,240)),(3.4,(232,208,144))):
        m=c.mask(land); c.paint(m,[col]*5,light=0,edge=off,line=col)
    c.draw(land,[(64,120,56),(80,140,64),(108,172,80),(140,196,100),(140,196,100)],k=2.4,tex='fur')
    snow=[(172,66),(186,58),(206,44),(228,50),(231,72),(226,92),(208,106),(188,110),(176,96)]; c.draw(snow,[(168,184,216),(192,208,232),(240,246,255),(255,255,255),(255,255,255)],k=2)
    dark=[(118,34),(130,14),(160,9),(200,14),(214,30),(206,48),(180,52),(156,48),(138,66),(122,58)]; c.draw(dark,[(60,56,72),(76,72,92),(104,100,124),(132,128,152),(132,128,152)],k=2,tex='skin')
    rd,at=curve(NODES); P=[rd[i] for i in range(0,len(rd),6)]+[rd[-1]]
    c.tube(P,4.0,[(96,64,48)]); c.tube(P,3.0,[(224,196,140)]); 
    for i in range(3,len(rd),7): c.dot(rd[i][0]-.5,rd[i][1]-.5+(i%3-1),(188,152,100),1.4,1)
    def tree(x,y,k=1,pine=0):
        if pine: WO.pine(c,x,y,.55*k); return
        c.rect(x-1.4,y-4,x+1.4,y,[(104,64,40)],edge=.5); c.draw([(x-6*k,y-7*k),(x-5*k,y-11*k),(x-1,y-14*k),(x+4*k,y-12*k),(x+6*k,y-8*k),(x+4*k,y-4*k),(x-4*k,y-3.6*k)],[(32,72,40),(44,96,48),(64,132,60),(100,168,76),(100,168,76)],k=1.2,edge=.6,tex='fur')
    for x,y,k in((14,52,1),(22,40,1.1),(34,36,.9),(16,66,.9),(62,30,1),(70,26,.8),(80,72,1),(72,84,.9),(22,96,.8),(84,116,1),(94,120,.9),(60,128,.9),(142,82,1),(152,88,.8),(128,84,.8),(150,74,.9)): tree(x,y,k)
    for x,y,k in((200,62,1),(222,88,1),(210,90,.9),(184,76,.9),(226,60,.8),(196,108,.8)): tree(x,y,k,1)
    for x,y in((48,62),(52,66),(24,82),(26,86),(50,88),(68,62),(72,58),(46,42),(50,38)):
        for a,b in((-1,0),(1,0),(0,-1),(0,1)): c.dot(x+a,y+b,[(240,96,104),(255,216,80),(248,248,255)][(x+y)%3])
        c.dot(x,y,(255,240,160))
    WO.house(c,8,116,24,14,[(200,152,112),(240,208,160),(255,236,200)],[(120,32,40),(184,56,56),(224,104,88)],1)       # home
    for x,h,w in((74,18,13),(88,30,12),(100,20,13)):                                                                    # town
        c.rect(x,46-h,x+w,46,[(120,72,96),(160,100,120),(188,132,144)],g=(1,0),edge=.6,lo=.1); [c.rect(x+a,46-b,x+a+2,49-b,[(255,216,112)]) for a in(2.6,7.6) for b in range(6,h-2,6)]; c.rect(x-1,45-h,x+w+1,47-h,[(88,48,72)],edge=.4)
    x,y=170,134; c.draw([(x-13,y),(x+13,y),(x+9,y+7),(x-9,y+7)],[(104,32,40),(136,44,48),(188,64,60),(220,108,92),(220,108,92)],k=1,edge=.6); c.tube([(x,y),(x,y-19)],.7,[(96,60,40)]); c.poly([(x+1.4,y-19),(x+11,y-3),(x+1.4,y-3)],[(200,208,228),(248,248,252),(255,255,255)],g=(1,0),edge=.5)
    c.poly([(141,122),(142.6,100),(148.4,100),(150,122)],[(200,200,216),(248,248,252),(255,255,255)],g=(1,0),edge=.6); c.rect(142.2,106,149,110,[(200,64,60)]); c.rect(141.6,114,149.6,118,[(200,64,60)]); c.rect(142,95,149,100,[(255,224,112)],edge=.6); c.poly([(140.6,95),(145.5,89),(150.4,95)],[(200,64,60)],edge=.6)   # lighthouse
    for x,k in((208,1.),(222,.8)): c.poly([(x-16*k,48),(x,48-26*k),(x+16*k,48)],[(88,104,152),(128,148,196),(168,188,224)],g=(1,0),edge=.6,lo=.1,hi=1.1); c.poly([(x,48-26*k),(x+7*k,48-14*k),(x+2*k,48-17*k),(x-2*k,48-13*k),(x-7*k,48-14*k)],[(255,255,255)])
    x,y=138,42                                                                                                          # the castle of the Rat King
    S3=[(52,44,68),(80,72,100),(116,108,140)]; c.rect(x-15,y-18,x+15,y,S3,g=(1,0),edge=.7,lo=.1)
    for a in(-17,9): c.rect(x+a,y-27,x+a+8,y,S3,g=(1,0),edge=.7,lo=.1); c.poly([(x+a-2,y-27),(x+a+4,y-37),(x+a+10,y-27)],[(96,28,48),(152,44,60),(192,80,84)],g=(1,0),edge=.6); c.rect(x+a+2.6,y-21,x+a+5.4,y-16,[(255,200,80)])
    for a in(-8,-2,4): c.rect(x+a,y-21,x+a+4,y-17,S3,edge=.6)
    c.draw([(x-5,y,1),(x-5,y-8),(x,y-13),(x+5,y-8),(x+5,y,1)],[(24,16,32)]*5,light=0,edge=.6)
    for i,(x,y) in enumerate(NODES):
        r=6 if i<12 else 7.4; c.draw([(x-r,y),(x,y-r*.76),(x+r,y),(x,y+r*.76)],[(104,84,72),(148,124,104),(208,192,168),(240,232,212),(240,232,212)],k=.9,edge=.7,tex='skin')
    o,p=c.done(False); return o,p,rd,at
def photo():
    """the photo is black and white: the floor becomes warm wood, the cat keeps its tuxedo and gets green eyes"""
    im=Image.open(H+'/cat.jpg').convert('L'); L=np.asarray(im,float); ramp=lambda L,st:np.stack([np.interp(L,[s[0] for s in st],[s[1][k] for s in st]) for k in range(3)],-1)
    P=[(236,130),(262,108),(300,140),(345,175),(395,165),(440,100),(462,86),(468,190),(494,240),(496,296),(530,322),(530,350),(570,343),(640,346),(740,408),(832,488),(892,590),(918,690),(926,838),(1000,825),(1120,788),(1220,728),(1270,680),(1272,580),(1300,570),(1346,620),(1354,700),(1322,762),(1240,832),(1100,900),(950,955),(880,960),(850,998),(800,1016),(640,1022),(540,1024),(512,1008),(440,1014),(398,995),(403,948),(455,935),(455,850),(430,740),(380,650),(340,600),(290,562),(254,515),(248,460),(242,340),(236,230)]
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon(P,fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(4)),float)[...,None]/255
    A=ramp(L,[(0,(38,18,22)),(45,(104,54,38)),(90,(176,104,60)),(140,(226,158,96)),(255,(255,226,170))])*(1-m)+ramp(L,[(0,(10,10,20)),(40,(28,30,52)),(90,(96,100,132)),(170,(206,204,222)),(230,(255,250,244)),(255,(255,255,255))])*m
    def tint(cx,cy,rx,ry,st):
        t=Image.new('L',im.size,0); ImageDraw.Draw(t).ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=255); t=np.asarray(t.filter(ImageFilter.GaussianBlur(3)),float)[...,None]/255; return A*(1-t)+ramp(L,st)*t
    for q in((351,259,24,17),(452,249,20,18)): A=tint(*q,[(0,(10,12,18)),(110,(56,120,32)),(200,(136,208,40)),(255,(192,248,72))])
    for q in((268,190,20,42),(447,152,14,34)): A=tint(*q,[(0,(18,10,20)),(60,(110,60,72)),(150,(220,150,150)),(255,(255,214,206))])
    im=Image.fromarray(np.clip(A,0,255).astype(np.uint8)).crop((100,30,1300,830)).resize((240,160),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,80,2)); a=np.asarray(im,float)/255; a=np.clip(a**.78*1.06,0,1)*255
    q=Image.fromarray(a.astype(np.uint8)).quantize(220,dither=Image.Dither.FLOYDSTEINBERG); return np.asarray(q).astype(int)+1,np.array(q.getpalette()[:660]).reshape(-1,3)
def paper():
    pt=np.full((32,32),1); paw=np.zeros((16,16),int)
    for y,x,h,w in((3,4,3,2),(2,7,3,2),(3,10,3,2),(7,5,4,6),(9,4,3,8)): paw[y:y+h,x:x+w]=1
    pt[:16,16:]=2; pt[16:,:16]=2; pt[:16,:16][paw>0]=2; pt[16:,16:][paw>0]=2; pt[16:,:16][paw>0]=1; pt[:16,16:][paw>0]=1; return pt
def cached(f):
    """the slow pictures are kept until their source changes"""
    import pickle; q=H+'/../gen/'+f.__name__+'.pkl'; src=max(os.path.getmtime(H+'/'+n) for n in('pics.py','clay.py','worlds.py'))
    if not os.path.exists(q) or os.path.getmtime(q)<src: pickle.dump(f(),open(q,'wb'))
    return pickle.load(open(q,'rb'))
def build(emit,D,c15,pal16,tiles,words,Set):
    o,p=logo(); S=Set(0); S.add(np.zeros((8,8),int)); m=S.map(o,1); emit('LOGOT',S.data(),'u32'); D('LOGOT_N',len(S.t)); emit('LOGOM',m); emit('LOGOP',pal16(p)); assert len(S.t)<440,len(S.t)
    o,p,rd,at=cached(worldmap); assert len(p)<240; emit('MAPPIC',o,'u8'); emit('MAPPAL',[0]+list(c15(p))+[0]*(255-len(p))); emit('ROAD',sum(([int(round(x)),int(round(y))] for x,y in rd),[]),'u8'); emit('STOP',at)
    o,p=cached(photo); emit('PHOTO',o,'u8'); emit('PHOTOP',[0]+list(c15(p))+[0]*(255-len(p))); emit('PAPER',words(tiles(paper())),'u32')
    emit('PAPERP',c15([(232,168,96),(240,180,112), (112,176,96),(128,190,110), (152,96,136),(166,110,148), (96,160,184),(112,174,196), (88,88,136),(100,100,150), (120,152,208),(136,168,220)]))
if __name__=='__main__':
    o,p,_,_=worldmap(); A=np.array([(0,0,0)]+p)[o]; Image.fromarray(A.astype(np.uint8)).resize((960,640),0).save(sys.argv[1]+'/amap.png')
    o,p=logo(); B=np.array([(120,190,240)]+p)[o]; Image.fromarray(B.astype(np.uint8)).resize((960,640),0).save(sys.argv[1]+'/alogo.png')
