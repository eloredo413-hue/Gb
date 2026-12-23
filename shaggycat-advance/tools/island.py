"""The map: an island of 512 x 256 dots in two layers (land, and the things on it) over a moving sea."""
import numpy as np, random, os
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from clay import Clay,turn
W,H=512,256; K=(0,0,0)
NODES=[(62,196,0),(88,212),(118,206,1),(134,176),(100,154,2),(56,142),(44,104),(72,80,3),(110,92),(146,84,4),(178,76),(212,94,5),(214,126),(196,152,6),(212,186),(258,192,7),(300,188),(316,158,8),(306,124),(326,92,9),(360,84),(400,88,10),(406,114),(401,142,11),(412,172),(456,166,12)]
def road():
    P=[np.array(n[:2],float) for n in NODES]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]; at=[]
    for i in range(1,len(Q)-2):
        if len(NODES[i-1])>2: at.append(len(o))
        a,b,c,d=Q[i-1:i+3]; n=int(np.hypot(*(c-b))); o+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in np.arange(n)/n]
    return o+[P[-1]],at+[len(o)]
def blob(P):
    im=Image.new('L',(W*4,H*4),0); ImageDraw.Draw(im).polygon([(x*4,y*4) for x,y in Clay(1,1).curve(P)],fill=255); return np.asarray(im.resize((W,H),Image.BOX))>127
def down(a,k): o=np.zeros_like(a); o[k:]=a[:-k]; return o
def land():
    """-> colours (h,w,3) and where there is land"""
    y,x=np.mgrid[0:H,0:W]; C=np.zeros((H,W,3),int); rd,at=road(); im=Image.new('L',(W,H),255); [im.putpixel((int(a),int(b)),0) for a,b in rd]; d=edt(np.asarray(im)>0); near=edt(np.asarray(im)>0,return_indices=True)[1]
    main=blob([(14,120),(20,72),(50,44),(100,34),(160,30),(216,38),(262,34),(304,30),(342,44),(352,80),(350,120),(348,160),(338,196),(300,216),(262,212),(236,200),(214,204),(178,196),(158,206),(140,230),(92,236),(40,228),(16,194),(22,156)])
    isle=blob([(376,64),(396,40),(440,28),(484,44),(498,88),(494,140),(498,176),(474,200),(424,202),(388,190),(378,150),(384,104)])
    L=main|isle
    for a,b,q in((372,226,13),(26,30,10),(292,240,10),(24,250,0)): L|=((x-a)/1.6)**2+(y-b)**2<q*q
    snow=blob([(276,20),(360,20),(366,130),(356,200),(328,182),(286,172),(292,130),(268,100),(284,60)])&main; town=blob([(116,36),(160,26),(252,28),(258,80),(238,112),(196,112),(150,104),(112,110),(122,70)])&main
    sand=blob([(172,150),(216,136),(282,176),(312,190),(300,230),(160,230),(160,190)])&main
    G=[(24,136,72),(56,184,72),(120,224,88)]; Sn=[(136,160,232),(200,216,255),(255,255,255)]; Tn=[(184,96,72),(232,152,96),(255,196,136)]; Sd=[(208,136,64),(248,200,112),(255,232,168)]; Dk=[(72,32,120),(112,64,168),(152,104,208)]
    u,v=x%16,y%16; tuft=((u==3)&(v>=4)&(v<=5))|((u==5)&(v>=3)&(v<=5))|((u==7)&(v==5))|((u==11)&(v>=12)&(v<=13))|((u==13)&(v>=11)&(v<=13)); lite=((u-12)**2+(v-4)**2<3)|((u-4)**2+(v-12)**2<3)
    brick=(v%8==0)|((u==0)&(v<8))|((u==8)&(v>=8))
    for m,r,t in((L,G,tuft),(snow,Sn,lite),(town,Tn,brick),(sand,Sd,lite),(isle,Dk,tuft)):
        C[m]=r[1]; C[m&t]=r[0]
        e=edt(m); rim=m&(e<=2.2)&~(edt(L)<=3); C[rim]=r[0]                        # where one country meets the next
        C[m&(edt(L)<=4)&(edt(L)>1)&(y<edt(~L,return_indices=True)[1][0]+0)&False]=r[2]
        up=m&~down(L,3); C[up]=r[2]
    # the cliff under the south side
    T=L.copy(); D=np.zeros((H,W),int)
    for k in range(9,0,-1): s=down(L,k)&~L; D[s]=k
    cl=D>0; CL=np.array([(184,104,72),(144,72,64),(96,40,72)]); base=np.where((x>366)[...,None],np.array([(136,88,184),(96,56,144),(56,24,96)])[np.clip((D-1)//3,0,2)],CL[np.clip((D-1)//3,0,2)]); C[cl]=base[cl]; C[cl&((x%8==3)&(D>2)&(D<7))]=(80,32,72); T|=cl
    # the road
    R=d<=4.6; C[(d<=6)&L]=(104,48,56); C[R]=(255,220,152); C[R&((x%8==2)&(y%8==3)|(x%8==6)&(y%8==7))]=(224,160,96); C[R&(np.roll(R,-1,0)==0)]=(224,160,96)
    dk=(x>366)&R&L; C[dk&(C==(255,220,152)).all(-1)]=(224,192,248); C[dk&(C==(224,160,96)).all(-1)]=(168,128,216)
    br=(d<=6.2)&~L; C[br]=(216,128,64); C[br&(x%4==0)]=(136,64,48); C[br&(d>4.6)]=(255,184,96); T|=br                         # the bridge
    # one black line round everything, then sand foam
    o=~T&(edt(~T)<1.2); C[o]=K; T|=o; q=edt(~T); f=(q>0)&(q<=2.3); C[f]=(224,252,255); T|=f; f=(q>4.2)&(q<=5.4)&((x+y)%16<11); C[f]=(136,224,255); T|=f
    return C,T,L,d,rd,at
# ------------------------------------------------------------------ things
def tri(a,b,c): return [a,b,c]
RED=tri((160,16,64),(240,56,72),(255,144,120)); ORG=tri((200,72,32),(255,144,40),(255,208,96)); YEL=tri((216,128,16),(255,208,48),(255,244,152)); GRN=tri((16,112,72),(48,184,80),(152,240,104)); TEA=tri((16,96,128),(40,176,184),(144,240,216)); BLU=tri((40,56,184),(72,136,255),(152,216,255)); PUR=tri((88,32,152),(152,80,224),(216,160,255)); PNK=tri((200,48,136),(255,120,184),(255,200,224)); CRM=tri((224,152,120),(255,232,184),(255,252,232)); WHT=tri((160,176,240),(240,244,255),(255,255,255)); WOD=tri((112,48,40),(192,104,56),(240,168,96)); STO=tri((72,40,120),(120,88,176),(176,152,224))
ramp=lambda r:[r[0],r[0],r[1],r[2],r[2]]
class T(Clay):
    def __init__(s,w,h): Clay.__init__(s,w,h,K,6); s.tex='flat'
    def P(s,p,r,k=1.2,**q): return s.draw([(a,b,1) for a,b in p],ramp(r),k=k,edge=q.pop('edge',.8),**q)
    def O(s,x,y,a,b,r,k=1.2,**q): return s.draw([(x+a*np.cos(t),y+b*np.sin(t)) for t in np.linspace(0,6.283,12,endpoint=False)],ramp(r),k=k,edge=q.pop('edge',.8),**q)
    def B(s,x,y,w,h,r,k=1.2,**q): return s.P([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],r,k,**q)
    def pane(s,x,y,w=4,h=5): s.rect(x-1,y-1,x+w+1,y+h+1,[(88,32,72)]); s.rect(x,y,x+w,y+h,[(255,232,104)])
def cottage():
    c=T(56,56); c.B(38,10,7,14,RED); c.B(9,28,38,25,CRM); c.P([(2,32),(14,10),(42,10),(54,32)],RED,2); [c.ink([(a,31),(a+4,12)],RED[0],.4) for a in(14,24,34)]; c.P([(20,30),(28,18),(36,30)],CRM); c.O(28,26,3,3,YEL,.5)
    c.draw([(23,54,1),(23,42),(28,37),(33,42),(33,54,1)],ramp(WOD),k=1,edge=.8); c.dot(31,46,(255,232,104)); c.pane(13,38,6,6); c.pane(38,38,6,6); [c.O(a,52,2.4,2.4,r,.6,edge=.5) for a,r in((12,PNK),(17,YEL),(39,YEL),(44,PNK))]; return c
def tree(r):
    c=T(24,32); c.B(10,19,4,11,WOD,.8); c.draw([(3,14),(6,6),(12,2),(18,6),(21,14),(18,21),(12,22),(6,21)],ramp(r),k=2.2,edge=.8); [c.dot(a,b,r[2],2,1) for a,b in((8,8),(13,12),(7,14))]; return c
def pine(): 
    c=T(24,32); c.B(10,25,4,6,WOD,.6); [c.P([(12-w,y+9),(12,y),(12+w,y+9)],TEA,1.3) for w,y in((10,17),(8,10),(6,3))]; [c.P([(12-w,y+4),(12,y-.5),(12+w,y+4),(12,y+5)],WHT,.6,edge=0) for w,y in((4,17),(4,10),(4,3))]; return c
def flower(r):
    c=T(16,24); c.tube([(8,10),(8,22)],1,[GRN[0]]); c.O(4.6,18,3,1.6,GRN,.5,edge=.4); [c.O(8+4*np.cos(a),7+4*np.sin(a),2.6,2.6,r,.5,edge=.5) for a in np.arange(6)*1.047]; c.O(8,7,2.8,2.8,WOD if r is YEL else YEL,.6,edge=.4); return c
def sunflower():
    c=T(24,48); c.tube([(12,18),(11,34),(12,46)],1.4,[GRN[1]]); c.O(6,34,5,2.4,TEA,.8); c.O(18,38,5,2.4,TEA,.8); [c.O(12+7.4*np.cos(a),12+7.4*np.sin(a),3.2,3.2,YEL,.7,edge=.6) for a in np.arange(9)*.698]; c.O(12,12,5.8,5.8,WOD,1.2); c.dot(9.4,11,K,1.6,2.4); c.dot(13.4,11,K,1.6,2.4); c.ink([(9.6,14.6),(12,16),(14.4,14.6)],K,.4); return c
def shroom(r):
    c=T(24,24); c.draw([(8,22,1),(9,12),(15,12),(16,22,1)],ramp(CRM),k=1,edge=.8); c.draw([(2,14,1),(4,6),(12,2),(20,6),(22,14,1)],ramp(r),k=1.8,edge=.8); [c.ball(a,b,q,q,[(255,255,255)]) for a,b,q in((8,8,1.8),(15,6,1.5),(17,11,1.3))]; c.dot(10,17,K,1,2); c.dot(13.4,17,K,1,2); return c
def house(r,w,h,lean=0,wall=CRM):
    c=T(w+12,h+30); x=6; t=lean; B=h+29; c.P([(x,B),(x+t,28),(x+w+t,28),(x+w,B)],wall,1.6); c.P([(x-4+t,30),(x+w/2+t*2,4),(x+w+4+t,30)],r,2); c.O(x+w/2+t*1.5,21,2.4,2.4,YEL,.5)
    for y in range(35,B-14,11): [c.pane(x+a+t*.6,y) for a in(4,w-8)]
    c.draw([(x+w/2-3.6,B,1),(x+w/2-3.6,B-7),(x+w/2,B-10),(x+w/2+3.6,B-7),(x+w/2+3.6,B,1)],ramp(WOD),k=.8,edge=.7); return c
def clock():
    c=T(40,80); c.P([(9,79),(11,32),(29,32),(31,79)],PNK,2); c.P([(8,34),(8,12),(15,22),(25,22),(32,12),(32,34)],PUR,1.6); c.O(20,42,7,7,CRM,1); c.tube([(20,42),(20,37)],.6,[K]); c.tube([(20,42),(23,43)],.6,[K]); c.dot(14,27,(255,240,104),3,3); c.dot(23,27,(255,240,104),3,3); c.pane(18,54); c.draw([(15,79,1),(15,70),(20,66),(25,70),(25,79,1)],ramp(WOD),k=.8,edge=.7); return c      # a clock tower with the ears of a cat
def light():
    c=T(32,72); c.P([(7,71),(11,24),(21,24),(25,71)],WHT,2)
    for a,b in((32,40),(50,59)): c.P([(11-(a-24)*.085,a),(21+(a-24)*.085,a),(21+(b-24)*.085,b),(11-(b-24)*.085,b)],RED,1.4,edge=0)
    c.B(8,21,16,4,BLU,.8); c.B(11,11,10,10,YEL,1); c.P([(8,12),(16,2),(24,12)],RED,1.2); return c
def boat(r,s=0):
    c=T(48,48); c.tube([(23,4),(23,34)],1,[WOD[0]]); c.P([(25,6),(25,30),(42,30)],WHT,1.6); c.P([(21,10),(21,30),(7,30)],r,1.4); c.P([(23,2),(31,4.6),(23,7)],YEL,.5); c.draw([(3,34,1),(45,34,1),(38,44),(24,46),(10,44)],ramp(WOD),k=1.6,edge=.8); c.rect(5,36,43,38,[(255,255,255)]); return c
def whale():
    c=T(48,32); c.draw([(3,18),(8,9),(20,7),(32,14),(38,14),(38,8),(35,3,1),(41,5),(46,2,1),(45,9),(42,18),(34,27),(18,29),(6,26)],ramp(BLU),k=2,edge=.8); c.draw([(4,21),(14,23),(28,24),(18,28),(7,26)],ramp(WHT),k=.8); c.dot(11,16,K,2,3); c.dot(11,16,(255,255,255),1,1); c.ink([(5,20),(9,21),(13,20)],BLU[0],.5); return c
def peak(w,h,r=STO):
    c=T(w,h); m=c.P([(2,h-1),(w*.36,h*.3),(w*.48,3),(w*.62,h*.26),(w-2,h-1)],r,3); c.P([(w*.3,h*.42),(w*.36,h*.3),(w*.48,3),(w*.62,h*.26),(w*.73,h*.44),(w*.62,h*.38),(w*.54,h*.5),(w*.45,h*.37),(w*.37,h*.48)],WHT,1.6); y=h*.66; c.dot(w*.38,y,K,2,3); c.dot(w*.56,y,K,2,3); c.ink([(w*.42,y+5),(w*.48,y+6.4),(w*.54,y+5)],K,.5); return c                                 # sleepy mountains
def snowman():
    c=T(24,32); c.O(12,24,8,7,WHT,1.6); c.O(12,12,6,6,WHT,1.2); c.B(7,2,10,5,PUR,.8); c.rect(4,7,20,8.4,[PUR[0]]); c.dot(10,11,K,1,2); c.dot(14,11,K,1,2); c.P([(12,14),(18,15),(12,16)],ORG,.4,edge=.3); c.rect(6,17,18,19.4,[RED[1]]); return c
def igloo():
    c=T(40,28); c.draw([(3,27,1),(5,12),(18,3),(31,12),(33,27,1)],ramp(WHT),k=2.4,edge=.8); [c.ink([(5+a,b),(31-a,b)],WHT[0],.4) for a,b in((-1,20),(2,13))]; c.draw([(24,27,1),(25,18),(31,15),(37,18),(38,27,1)],ramp(BLU),k=1,edge=.8); c.draw([(28,27,1),(29,21),(31.4,19.6),(34,21),(34.6,27,1)],[(40,16,88)]*5,k=1); return c
def castle():
    c=T(96,104); B=103
    for x,w,t in((8,20,42),(68,20,42),(30,16,24),(50,16,24)):
        c.B(x,t,w,B-t,STO,2); c.P([(x-4,t+2),(x+w/2,t-24+(0 if w>16 else 2)),(x+w+4,t+2)],PNK if w>16 else PUR,2); c.pane(x+w/2-2,t+10); c.pane(x+w/2-2,t+26)
    c.O(24,22,7,7,STO,1); c.O(72,22,7,7,STO,1); c.O(24,22,4,4,PNK,.6,edge=.3); c.O(72,22,4,4,PNK,.6,edge=.3)
    c.P([(20,B),(20,60),(26,60),(26,55),(33,55),(33,60),(41,60),(41,55),(55,55),(55,60),(63,60),(63,55),(70,55),(70,60),(76,60),(76,B)],STO,2.4); [c.ink([(a,b),(a+7,b)],STO[0],.5) for a,b in((25,70),(62,74),(28,92),(60,90))]
    c.O(39,70,4.4,3.4,YEL,.8); c.O(57,70,4.4,3.4,YEL,.8); c.dot(39,69,RED[0],2,3); c.dot(56,69,RED[0],2,3); c.ink([(33,65),(43,68)],K,.7); c.ink([(63,65),(53,68)],K,.7)
    c.draw([(34,B,1),(35,86),(48,79),(61,86),(62,B,1)],[(32,8,64)]*5,k=1,edge=1); [c.P([(a,84+abs(a-46.5)*.18),(a+4,84+abs(a-46.5)*.18),(a+2,90)],WHT,.4,edge=0) for a in(39,45,51)]; return c      # the gate is a hungry mouth
def crystal(r):
    c=T(16,24); c.P([(8,1),(13,8),(11,22),(5,22),(3,8)],r,1.4); c.ink([(8,2),(7,21)],r[2],.5); return c
def deadtree():
    c=T(24,32); c.tube([(12,31),(12,18),(8,8),(5,4)],[2.6,2,1.2,.6],[PUR[0]]); c.tube([(12,18),(17,11),(20,5)],[1.6,1,.6],[PUR[0]]); c.tube([(9,11),(12,5)],[.9,.5],[PUR[0]]); return c
def crate():
    c=T(16,16); c.B(2,3,12,12,ORG,1); c.ink([(3,4),(13,14)],WOD[0],.6); c.ink([(13,4),(3,14)],WOD[0],.6); return c
def fence():
    c=T(16,16); [c.P([(x,15),(x,6),(x+1.6,4),(x+3.2,6),(x+3.2,15)],WHT,.7,edge=.6) for x in(1.4,6.4,11.4)]; return c
def objects(L,d):
    C=np.zeros((H,W,3),int); M=np.zeros((H,W),bool); R=random.Random(8); used=np.zeros((H,W),bool)
    pics={}; get=lambda f,*a:pics.setdefault((f.__name__,str(a)),f(*a).done())
    def put(x,b,f,*a):
        o,p=get(f,*a); h,w=o.shape; x0,y0=(int(x)-w//2)&~7,((int(b)+4)&~7)-h; return y0+h,x0,y0,o,p
    Z=[put(60,186,cottage),put(24,192,fence),put(24,176,shroom,RED),put(140,56,house,BLU,20,24,2),put(166,64,house,RED,20,34,-2),put(196,80,clock),put(228,64,house,TEA,20,28,-2),put(240,86,house,ORG,24,16,2),put(120,72,house,PUR,18,18,1),
       put(164,200,light),put(240,170,crate),put(228,174,crate),put(448,248,boat,RED),put(196,248,boat,TEA),put(376,40,whale),
       put(300,64,peak,56,56),put(340,70,peak,40,40,BLU),put(280,56,peak,40,36,BLU),put(340,136,igloo),put(292,116,snowman),
       put(464,160,castle),put(392,72,deadtree),put(480,184,deadtree),put(388,168,deadtree),put(424,72,crystal,PNK),put(440,192,crystal,TEA),put(376+10,120,crystal,TEA),put(488,72,crystal,PNK),
       put(28,96,sunflower),put(88,72,sunflower),put(76,120,shroom,PNK),put(104,128,shroom,RED),put(372,228,shroom,RED),put(26,32,flower,YEL),put(292,240,flower,PNK)]
    for _,x0,y0,o,p in Z: a,b=max(0,y0),max(0,x0); q=o[a-y0:H-y0,b-x0:W-x0]>0; used[a:a+q.shape[0],b:b+q.shape[1]]|=q
    big=edt(~used); lz=edt(L)
    def ok(x,b,q): b=min(b,H-1); x=min(x,W-1); return 0<=x and L[b,x] and lz[b,x]>5 and d[max(0,b-3),x]>q and d[max(0,b-14),x]>q-1 and d[max(0,b-26),x]>q-3 and big[max(0,b-5),x]>7
    n=0
    for _ in range(1500):
        x,b=R.randrange(2,63)*8,R.randrange(4,30)*8; f=None
        if x>366: f=(deadtree,) if n%3==0 else (crystal,R.choice([PNK,TEA]))
        elif x>282 and b<196: f=(pine,)
        elif 112<x<256 and b<112: f=(tree,PNK)
        elif x>164 and b>150: f=(crate,)
        elif b<136: f=R.choice([(flower,YEL),(flower,PNK),(flower,PNK),(tree,GRN),(tree,PNK)])
        else: f=R.choice([(tree,GRN),(tree,GRN),(tree,ORG),(flower,YEL)])
        if ok(x,b,15):
            Z.append(put(x,b,*f)); n+=1; q=np.ones((H,W),bool); q[max(0,b-6),x]=False; big=np.minimum(big,np.hypot(np.arange(W)[None]-x,(np.arange(H)[:,None]-b+5)*1.3)-8)
    for _,x0,y0,o,p in sorted(Z,key=lambda z:z[0]):
        P=np.array([K]+list(p)); a,b=max(0,y0),max(0,x0); q=o[a-y0:H-y0,b-x0:W-x0]; m=q>0; s=(slice(a,a+q.shape[0]),slice(b,b+q.shape[1])); C[s][m]=P[q[m]]; M[s]|=m
    return C,M
def sea():
    y,x=np.mgrid[0:32,0:32]; C=np.zeros((32,32,3),int); C[:]=(32,112,240); C[(y+(x//4%2))%16<2]=(40,128,248)
    for a,b in((4,5),(20,13),(10,21),(26,29)):
        for k in range(9): C[(b+(0 if k in(0,1,7,8) else -1 if k in(2,6) else -2))%32,(a+k)%32]=(128,216,255)
    return C
def frame():
    """the plate for the name of the place, and two small ones above -> indices 160 x 240: 0 clear, 1 black, 2 light rim, 3 rim, 4 plate, 5 plate shade"""
    im=Image.new('P',(240,160),0); d=ImageDraw.Draw(im)
    for x0,y0,x1,y1 in((4,132,235,157),(3,3,82,22),(187,3,236,22)):
        d.rounded_rectangle((x0,y0,x1,y1),6,fill=1); d.rounded_rectangle((x0+1,y0+1,x1-1,y1-1),5,fill=3); d.rounded_rectangle((x0+1,y0+1,x1-1,y1-2),5,fill=2); d.rounded_rectangle((x0+3,y0+3,x1-3,y1-3),3,fill=1); d.rounded_rectangle((x0+4,y0+4,x1-4,y1-4),2,fill=4); d.rectangle((x0+5,y1-6,x1-5,y1-4),fill=5)
    return np.asarray(im).astype(int)
def palettes(C,M,n):
    """tiles of 15 colours at most, shared out over n palettes -> indices, palette of each tile, palettes"""
    h,w=M.shape; key=C[...,0]<<16|C[...,1]<<8|C[...,2]; sets=[]
    for y in range(0,h,8):
        for x in range(0,w,8): sets.append((frozenset(np.unique(key[y:y+8,x:x+8][M[y:y+8,x:x+8]]).tolist()),y//8,x//8))
    U=sorted({s for s,_,_ in sets if s},key=lambda s:(-len(s),sorted(s))); U=[s for s in U if not any(s<t for t in U)]; R=random.Random(1); best=None
    for go in range(400):                              # packing: the best of many tries
        G=[]
        for s in sorted(U,key=lambda s:-len(s)+R.random()*(go and 6)):
            c=[(len(s-g)+R.random()*.5,i) for i,g in enumerate(G) if len(g|s)<=15]
            if c and (min(c)[0]<4 or len(G)>=n): G[min(c)[1]]=G[min(c)[1]]|s
            else: G.append(s)
        if best is None or len(G)<len(best): best=G
        if len(best)<=n: break
    # more kinds of tiles than palettes: drop the palettes that hurt least; their tiles take the nearest colours of another one
    rgb=lambda k:np.array([k>>16,k>>8&255,k&255],float); cnt={}
    for s,_,_ in sets: cnt[s]=cnt.get(s,0)+1
    def cost(s,g): return 0 if s<=g else sum(min(((rgb(a)-rgb(b))**2).sum() for b in g) if a not in g else 0 for a in s)
    G=list(best); CO={}; co=lambda s,g:CO.setdefault((s,g),cost(s,g))
    while len(G)>n:
        t=[(sum(c*min(co(s,g) for j,g in enumerate(G) if j!=i) for s,c in cnt.items() if s),i) for i in range(len(G))]; G.pop(min(t)[1])
    I=np.zeros((h,w),int); Pn=np.zeros((h//8,w//8),int); L=[sorted(g) for g in G]; bad=0
    for s,y,x in sets:
        if not s: continue
        i=min(range(len(G)),key=lambda i:co(s,G[i])); bad+=co(s,G[i])>0; Pn[y,x]=i; A=np.array([rgb(k) for k in L[i]]); k=C[y*8:y*8+8,x*8:x*8+8].astype(float); m=M[y*8:y*8+8,x*8:x*8+8]
        I[y*8:y*8+8,x*8:x*8+8]=np.where(m,((k[:,:,None]-A)**2).sum(-1).argmin(-1)+1,0)
    print('palettes',len(best),'->',len(G),'tiles with a changed colour',bad)
    return I,Pn,[[(k>>16,k>>8&255,k&255) for k in g] for g in L]
def make(): C,T_,L,d,rd,at=land(); O,M=objects(L,d); return C,T_,O,M,rd,at
if __name__=='__main__':
    import sys
    from vivid import vivid
    C,T_,O,M,rd,at=make(); s=np.tile(sea(),(8,16,1)); I=np.where(T_[...,None],C,s); I=np.where(M[...,None],O,I); I=vivid(I.reshape(-1,3),1.2).reshape(H,W,3)
    im=Image.fromarray(I.astype(np.uint8)); dr=ImageDraw.Draw(im); [dr.ellipse((rd[a][0]-6,rd[a][1]-4,rd[a][0]+6,rd[a][1]+4),fill=(255,60,60),outline=0) for a in at]; im.resize((W*3,H*3),0).save(sys.argv[1])
    for A,m,n in((C,T_,5),(O,M,8)):
        i,p,g=palettes(A,m,n); t={(i[y:y+8,x:x+8]).tobytes() for y in range(0,H,8) for x in range(0,W,8)}; print(len(g),[len(q) for q in g],len(t))
