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
def island_():
    import island as I
    C,T,O,M,rd,at=I.make(); a,ap,lp=I.palettes(C,T,5); b,bp,op=I.palettes(O,M,9); se=I.sea(); K=[(32,112,240),(40,128,248),(128,216,255)]; sx=np.zeros((32,32),int)
    for i,k in enumerate(K): sx[(se==k).all(-1)]=i+1
    return lp,op,a,ap,b,bp,I.frame(),sx,rd,at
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
    import pickle; q=H+'/../gen/'+f.__name__+'.pkl'; src=max(os.path.getmtime(H+'/'+n) for n in('pics.py','clay.py','worlds.py','island.py'))
    if not os.path.exists(q) or os.path.getmtime(q)<src: pickle.dump(f(),open(q,'wb'))
    return pickle.load(open(q,'rb'))
from vivid import vivid
def build(emit,D,c15,pal16,tiles,words,Set):
    o,p=logo(); S=Set(0); S.add(np.zeros((8,8),int)); m=S.map(o,1); emit('LOGOT',S.data(),'u32'); D('LOGOT_N',len(S.t)); emit('LOGOM',m); emit('LOGOP',pal16(p)); assert len(S.t)<440,len(S.t)
    lp,op,L,LM,O,OM,F,SE,rd,at=cached(island_); S=Set(0); S.add(np.zeros((8,8),int)); m=S.map(L,0)+(LM<<12); f=S.map(F,14); se=S.map(SE,15); assert len(S.t)<1024
    emit('LANDT',S.data(),'u32'); D('LANDT_N',len(S.t)); emit('LANDM',m); emit('FRAMEM',f); emit('SEAM',se)
    S=Set(0); S.add(np.zeros((8,8),int)); m=S.map(O,0)+((OM+5)<<12); assert len(S.t)<=640,len(S.t); emit('THINGT',S.data(),'u32'); D('THINGT_N',len(S.t)); emit('THINGM',m)
    P=sum((pal16(q) for q in lp),[])+sum((pal16(q) for q in op),[]); P+=[0]*(224-len(P)); P+=pal16([(0,0,0),(255,248,208),(248,176,72),(64,40,128),(48,24,104)])+pal16([(24,104,232),(40,128,248),(128,216,255)]); P[0]=0; emit('ISLEP',P)
    emit('ROAD',sum(([int(round(x)),int(round(y))] for x,y in rd),[])); emit('STOP',at)
    o,p=cached(photo); emit('PHOTO',o,'u8'); emit('PHOTOP',[0]+list(c15(p))+[0]*(255-len(p))); emit('PAPER',words(tiles(paper())),'u32')
    emit('PAPERP',c15(vivid([(232,168,96),(240,180,112), (112,176,96),(128,190,110), (152,96,136),(166,110,148), (96,160,184),(112,174,196), (88,88,136),(100,100,150), (120,152,208),(136,168,220)])))
if __name__=='__main__':
    pass
    o,p=logo(); B=np.array([(120,190,240)]+p)[o]; Image.fromarray(B.astype(np.uint8)).resize((960,640),0).save(sys.argv[1]+'/alogo.png')
