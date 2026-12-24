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
    C,T,O,M,rd,at,be=I.make(); a,ap,lp=I.palettes(C,T,5); b,bp,op=I.palettes(O,M,9); se=I.sea(); K=[(80,156,232),(92,168,240),(176,224,252)]; sx=np.zeros((32,32),int)
    for i,k in enumerate(K): sx[(se==k).all(-1)]=i+1
    return lp,op,a,ap,b,bp,I.frame(),sx,rd,at,be
def photo():
    """the real Shaggy, in the photo's own colours, a little brighter for the small screen"""
    im=Image.open(H+'/cat.jpg').convert('RGB').crop((66,0,1729,1109)).resize((240,160),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,70,2)); a=np.asarray(im,float)/255; a=np.clip(a**.72*1.12,0,1)
    g=a.mean(-1,keepdims=True); a=np.clip(g+(a-g)*1.35,0,1)*255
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
    lp,op,L,LM,O,OM,F,SE,rd,at,be=cached(island_); S=Set(0); S.add(np.zeros((8,8),int)); m=S.map(L,0)+(LM<<12); f=S.map(F,14); se=S.map(SE,15); assert len(S.t)<=1024,len(S.t)
    emit('LANDT',S.data(),'u32'); D('LANDT_N',len(S.t)); emit('LANDM',m); emit('FRAMEM',f); emit('SEAM',se)
    S=Set(0); S.add(np.zeros((8,8),int)); m=S.map(O,0)+((OM+5)<<12); assert len(S.t)<=640,len(S.t); emit('THINGT',S.data(),'u32'); D('THINGT_N',len(S.t)); emit('THINGM',m)
    soft=lambda q:pal16(q,sat=1.25,con=.35,tint=.4); P=sum((soft(q) for q in lp),[])+sum((soft(q) for q in op),[]); P+=[0]*(224-len(P)); P+=pal16([(0,0,0),(255,248,208),(248,176,72),(64,40,128),(48,24,104)])+soft([(80,156,232),(92,168,240),(176,224,252)]); P[0]=0; emit('ISLEP',P)
    emit('ROAD',sum(([int(round(x)),int(round(y))] for x,y in rd),[])); emit('STOP',at); emit('HIDE',be,'u8')
    o,p=cached(photo); emit('PHOTO',o,'u8'); emit('PHOTOP',[0]+list(c15(p))+[0]*(255-len(p))); emit('PAPER',words(tiles(paper())),'u32')
    emit('PAPERP',c15(vivid([(232,168,96),(240,180,112), (112,176,96),(128,190,110), (152,96,136),(166,110,148), (96,160,184),(112,174,196), (88,88,136),(100,100,150), (120,152,208),(136,168,220)])))
if __name__=='__main__':
    pass
    o,p=logo(); B=np.array([(120,190,240)]+p)[o]; Image.fromarray(B.astype(np.uint8)).resize((960,640),0).save(sys.argv[1]+'/alogo.png')
