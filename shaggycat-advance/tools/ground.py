"""What the cat walks on: ground, bricks, planks, boxes, and the plants and furniture that stand on the ground. 16 x 16 blocks.
Ground and bricks know their neighbours, so every open side gets a proper edge."""
import numpy as np, random
from clay import Clay,merge,limit,turn
from cast import GREY,RED,GOLD,ORG,BLUE,PUR,STL,GRN,WOOD,CREAM,W1,W5,K5,CR5,PK5
LN=(0,0,0)
#          earth                                                         surface
G={0:([(88,40,24),(128,64,32),(176,96,48),(208,128,72),(232,160,96)],[(120,16,40),(176,32,56),(232,64,72),(255,128,112),(255,200,168)]),
   1:([(96,48,24),(144,80,40),(192,120,64),(224,160,96),(248,200,136)],[(8,88,40),(24,144,48),(72,208,64),(168,248,96),(224,255,168)]),
   2:([(72,32,88),(104,48,112),(144,72,136),(184,104,160),(216,152,192)],[(112,24,40),(168,48,48),(224,88,64),(255,144,96),(255,208,152)]),
   3:([(64,64,96),(96,104,136),(136,148,176),(176,188,208),(216,224,240)],[(104,56,32),(160,96,48),(216,152,80),(248,200,128),(255,232,184)]),
   4:([(40,40,80),(64,64,120),(96,96,160),(128,132,196),(168,176,224)],[(32,72,72),(48,120,96),(88,176,112),(152,224,136),(208,255,184)]),
   5:([(40,56,120),(64,88,168),(96,136,208),(136,184,240),(184,224,255)],[(128,152,216),(184,208,248),(248,252,255),(255,255,255),(255,255,255)]),
   6:([(48,32,88),(76,56,132),(112,92,176),(152,136,212),(204,196,244)],[(104,12,44),(160,24,56),(224,48,64),(255,120,104),(255,200,184)])}      # the throne hall
BRK={0:[(24,56,120),(40,96,184),(80,152,240),(144,200,255),(208,232,255)],1:[(104,72,56),(152,112,80),(208,168,120),(240,208,160),(255,240,208)],2:[(104,24,40),(152,48,56),(208,88,72),(240,136,104),(255,192,152)],
     6:[(64,48,112),(104,88,160),(156,144,208),(208,200,244),(248,248,255)],3:[(24,80,96),(40,128,136),(80,184,176),(144,224,208),(208,248,232)],4:[(56,48,72),(88,80,104),(128,120,144),(168,164,184),(208,208,224)],5:[(56,112,176),(96,168,224),(152,216,248),(208,240,255),(255,255,255)]}
def tile(): return Clay(16,16,LN)
def ground(th,l,r,t,b,v=0):
    """l r t b: is that side open?"""
    c=tile(); e,s=G[th]; R=random.Random(th*9+v); c.rect(0,0,16,16,[e[2]])
    if th==0:                                  # floor boards seen from the side
        for y in(0,8): c.rect(0,y,16,y+1,[e[1]]); c.rect(0,y+1,16,y+1.9,[e[3]]); x=(3 if y else 11); c.rect(x,y,x+1,y+8,[e[1]]); c.dot(x+2,y+3.4,e[0]); c.dot((x+14)%16,y+3.4,e[0])
    elif th==1:
        for x,y,q in(((3,4,2.4),(11,10,3),(4,13,1.6)) if not v else ((12,4,2.6),(4,10,2.2))): c.draw([(x-q,y),(x-q*.3,y-q*.8),(x+q,y-q*.2),(x+q*.6,y+q*.7),(x-q*.6,y+q*.7)],e[:1]+[e[1],e[3],e[4],e[4]],k=.7)
        for x,y in((8,2),(14,14),(1,8),(9,6)): c.dot(x,y,e[1],2,1)
    elif th in(2,4,6):                         # stones
        for y in(0,8):
            for x in((0,16) if y else (-8,8)): c.rect(x,y,x+16,y+8,[e[2]],edge=0); c.rect(x,y,x+1,y+8,[e[0]]); c.rect(x+1,y+1,x+16,y+2,[e[3]]); c.rect(x+1,y+6.9,x+16,y+8,[e[1]])
            c.rect(0,y,16,y+1,[e[0]])
        for x,y in((3,11),(4,12),(12,3),(11,4)): c.dot(x,y,e[1 if v else 3],2,1)
    elif th==3:
        for P in(((1,1),(8,.8),(8.6,6),(4,8),(.8,6)),((10,1),(15.4,1.2),(15.2,8),(10,7.4)),((1,9.4),(6,9.6),(6.4,15),(1.2,15.2)),((8,9),(15,9.6),(15.2,15),(8.4,15.2))): c.draw([(x,y,1) for x,y in P],e,k=.8,edge=.5,line=e[0])
    else:
        for P in(((0,3),(5,1),(9,4),(5,7)),((8,10),(13,8),(16,11),(12,14)),((2,12),(5,10),(6,14))): c.draw([(x,y,1) for x,y in P],[e[1],e[1],e[3],e[4],e[4]],k=.7)
    if r: c.rect(12.6,0,16,16,[e[1]])
    if l: c.rect(1,0,2.6,16,[e[3]])
    if b: c.rect(0,12.6,16,16,[e[1]])
    if t:
        if th in(1,4,5):                       # grass, moss, snow: hangs over the edge in tufts
            c.rect(0,0,16,9,[e[1]],clip=np.tile((c.y[:,:]<7.4+1.4*np.sin(c.x*np.pi/4+.8)),(1,1))); H={1:5.4,4:4.4,5:6.2}[th]; am={1:1.9,4:1.5,5:1.2}[th]
            m=c.y<H+am*(np.abs(((c.x/4)%1)-.5)*2*(1 if th!=5 else .6)+.5*np.sin(c.x*np.pi/8+1)); lx=(1.2 if l else -9); rx=(14.8 if r else 25); m&=(c.x>lx-1.2)&(c.x<rx+1.2)&(((c.x-lx-1.4)**2+(c.y-2.6)**2<9)|(c.x>lx+1.4)|(c.y>2.6))&(((c.x-rx+1.4)**2+(c.y-2.6)**2<9)|(c.x<rx-1.4)|(c.y>2.6))
            d=np.zeros_like(m); d[8:]=m[:-8]; c.C[d&~m]=c.col(LN); c.C[m]=c.col(s[2]); up=np.zeros_like(m); up[:-9]=m[9:]; c.C[m&~up&(c.y>2)]=c.col(s[1]); c.C[m&(c.y>1.2)&(c.y<2.3)]=c.col(s[3])
            if th==1:
                for x in(2,7,12): c.dot(x,3.4,s[3],1,1.6)
                for x in(4,10,14): c.dot(x,4,s[1],1,1.6)
        elif th in(0,6):                       # carpet with a fringe of gold
            c.rect(0,0,16,5,[s[2]]); c.rect(0,1,16,2,[s[3]]); c.rect(0,5,16,6.6,[GOLD[2]]); c.rect(0,6.6,16,7.6,[LN]); [c.rect(x,5,x+.9,6.6,[GOLD[1]]) for x in range(1,16,3)]; c.draw([(8,1.9),(10,3.4),(8,4.9),(6,3.4)],[GOLD[1],GOLD[1],GOLD[2],GOLD[2],GOLD[2]],light=0); c.dot(0,3,s[1],1,1); c.dot(15,3,s[1],1,1)
        elif th==2:                            # roof tiles
            c.rect(0,0,16,8,[s[1]]); 
            for x in range(-4,20,8): c.draw([(x,0,1),(x+8,0,1),(x+8,4),(x+4,8),(x,4)],s,k=.9,edge=.5)
            c.rect(0,0,16,1.6,[s[3]])
        elif th==3:                            # pier boards
            c.rect(0,0,16,6,[s[2]]); c.rect(0,1,16,2,[s[3]]); c.rect(0,5,16,6,[s[1]]); c.rect(0,6,16,7,[LN]); [c.rect(x,1,x+1,6,[s[0]]) for x in(7,15)]; [c.dot(x,3,s[0]) for x in(2,5,10,13)]
        c.rect(0,0,16,1,[LN])
    if l: c.rect(0,0,1,16,[LN])
    if r: c.rect(15,0,16,16,[LN])
    if b: c.rect(0,15,16,16,[LN])
    if t and th in(1,4,5):                     # rounded shoulders
        for q,x in((l,0),(r,15)):
            if q: c.C[0:8,int(x*8):int(x*8+8)]=-1; c.C[8:16,int((1 if x==0 else 14)*8):int((1 if x==0 else 14)*8+8)]=0
    return c.done(False)
def brick(th,l,r,t,b,v=0):
    c=tile(); e=BRK[th]; c.rect(0,0,16,16,[e[2]])
    if th==5:                                  # ice
        c.rect(0,0,16,16,e,g=(1,1),lo=.2,hi=1); c.draw([(3,1,1),(7,1,1),(1,7,1),(1,3,1)],[e[3]]*3+[e[4]]*2,light=0); c.ink([(9,13),(13,9)],e[3],.6); c.ink([(4,11),(6,9)],e[3],.4)
        c.rect(0,0,16,1,[e[3]]); c.rect(15,0,16,16,[e[1]]); c.rect(0,15,16,16,[e[1]])
    else:
        for y in(0,8):
            for x in((0,16) if y else (-8,8)): c.rect(x,y,x+1,y+8,[e[0]]); c.rect(x+1,y+1,x+16,y+2.2,[e[3]]); c.rect(x+1,y+6.6,x+16,y+8,[e[1]]); c.dot(x+2,y+1,e[4],2,1); c.rect(x+14.8,y+2,x+16,y+8,[e[1]])
            c.rect(0,y,16,y+1,[e[0]])
    if t: c.rect(0,1,16,2,[e[4]]); c.rect(0,0,16,1,[LN])
    if l: c.rect(1,1,2,16,[e[3]]); c.rect(0,0,1,16,[LN])
    if r: c.rect(14,1,15,16,[e[1]]); c.rect(15,0,16,16,[LN])
    if b: c.rect(0,15,16,16,[LN])
    return c.done(False)
def plank(th,l,r):
    c=tile(); e=G[th][1] if th in(0,3) else WOOD if th in(1,2) else BRK[th]; X0,X1=(0 if l else -4),(16 if r else 20)
    c.draw([(X0,0,1),(X1,0,1),(X1,5.4),(X1-1.6,7,1),(X0+1.6,7,1),(X0,5.4)],e,k=1); c.rect(max(X0,0),0,min(X1,16),1,[LN]); c.rect(0,1,16,2,[e[3]],clip=c.C>0)
    for x in(2.6,10.6): c.ink([(x,3.4),(x+3.4,3.6)],e[1],.4)
    if not th in(0,): [c.rect(x,1,x+.9,6,[e[1]]) for x in((7,) if l or r else (7,15))]
    o,p=c.done(False); o=o.copy(); m=o>0; m2=np.zeros_like(m); m2[1:]=m[:-1]; o[m2&~m]=1; m=o>0
    if l: o[1:7,0]=1
    if r: o[1:7,15]=1
    return o,p
def box(k):
    """0 fish, 1 milk, 2 used, 3 life, 4 crate, 5 crumbling board, 6 spikes, 7 spikes left end, 8 right, 9 both"""
    c=tile()
    if k in(0,1,3):
        e=[GOLD,BLUE,None,GRN][k]; c.rect(0,0,16,16,[LN]); c.draw([(1,1.6,1),(1.6,1,1),(14.4,1,1),(15,1.6,1),(15,14.4,1),(14.4,15,1),(1.6,15,1),(1,14.4,1)],e,k=1.1); c.rect(3,3,13,13,[e[1]]); c.rect(3.6,3.6,13,13,[e[2]]); [c.dot(x,y,e[4]) for x,y in((2,2),(13,2),(2,13),(13,13))]
        if k==0: c.draw([(3.4,5.4,1),(5.6,8),(3.4,10.8,1),(6.6,9.6),(9.6,11.2),(13,8),(9.6,4.8),(6.6,6.6)],W5,k=.7,edge=.6,light=0); c.dot(10.4,6.8,LN,1.1,1.1)
        if k==1: c.draw([(6,4,1),(10,4,1),(10,6),(11.4,8),(11.4,12.2),(4.6,12.2),(4.6,8),(6,6)],W5,k=.8,edge=.6,light=0); c.rect(5.8,3.4,10.2,5,[RED[2]]); c.rect(4.8,9,11.2,10.6,[RED[2]])
        if k==3: c.draw([(4,3.6,1),(6.4,5.4,1),(9.6,5.4,1),(12,3.6,1),(12.4,9),(8,12.8),(3.6,9)],W5,k=.8,edge=.6,light=0); c.dot(5.6,7.4,LN,1.2,1.8); c.dot(9.4,7.4,LN,1.2,1.8); c.dot(7.4,10,PK5[1],1.2,.9)
    if k==2: e=[(56,40,48),(88,64,64),(120,92,84),(152,124,108),(184,156,136)]; c.rect(0,0,16,16,[LN]); c.rect(1,1,15,15,e,g=(1,1)); c.rect(3,3,13,13,[e[1]]); [c.dot(x,y,e[0]) for x,y in((2,2),(13,2),(2,13),(13,13))]
    if k==4:
        e=WOOD; c.rect(0,0,16,16,[LN]); c.rect(1,1,15,15,[e[2]]); c.rect(3.6,3.6,12.4,12.4,[e[0]]); [c.rect(x,3.6,x+2,12.4,[e[1]]) for x in(4,6.8,9.6)]; c.ink([(4,12),(12,4)],e[0],1.7); c.ink([(4,12),(12,4)],e[3],1.1); c.rect(1,1,15,2,[e[4]]); c.rect(1,1,2,15,[e[3]]); c.rect(1,14,15,15,[e[1]]); c.rect(14,2,15,15,[e[1]]); [c.dot(x,y,e[0]) for x,y in((2,2),(13,2),(2,13),(13,13))]
    if k==5:
        e=[(96,56,24),(152,96,40),(224,160,72),(255,216,128),(255,240,184)]; c.draw([(0,0,1),(16,0,1),(16,5,1),(14,7,1),(12,5.4,1),(10,8,1),(7,6,1),(5,8.4,1),(3,6,1),(0,7,1)],e,k=.9); c.ink([(5,1),(6.4,3.4),(4.8,5)],e[0],.5); c.ink([(11,1),(10,3),(12,4.6)],e[0],.5); c.rect(0,0,16,1,[LN]); o,p=c.done(False); m=o>0; m2=np.zeros_like(m); m2[1:]=m[:-1]; o=o.copy(); o[m2&~m]=1; o[0]=1; o[1:7,0]=o[1:7,15]=1; return o,p      # every board falls by itself, so each has its own line
    if k>=6:
        # two spikes to a block, dot by dot: both alike, eight dots apart, so the row stays even from block to block
        P=["...kk...","...kk...","..kwmk..","..kwmk..","..kwmk..",".kwlmdk.",".kwlmdk.",".kwlmdk.","kwllmddk","kwllmddk","kwllmddk","kkkkkkkk","dddddddd"]
        q=[LN,STL[1],STL[2],STL[3],STL[4]]; o=np.zeros((16,16),int)
        for y,row in enumerate(P):
            for x in range(16): o[y+3,x]=".kdmlw".index(row[x%8])
        return o,q
    return c.done(False)
def deco(th):
    """things that stand on the ground: (width, height in blocks, picture). Every world has a dozen kinds, with straight or evenly stepped sides
    and one coloured line all round, because they are not there to be touched"""
    from clay import Toon,turn
    from worlds import AIR,mix
    BLK_=(16,10,32); D=[]; LINE=mix((56,32,96),AIR[th],.30 if th==5 else .10); air=AIR[th]; tt=.24 if th==5 else .06; q4=lambda r:[r[0],r[1],r[2],r[2] if len(r)<4 else r[3],r[2] if len(r)<4 else r[3]]
    GY=STL; WD=WOOD; CR=[(192,120,88),(232,176,128),(255,232,184),(255,248,224),(255,248,224)]
    class Prop:
        def __init__(s,w,h): s.c=Toon(16*w,16*h,LINE); s.w,s.h=w,h; D.append(s)
        def sh(s,P,r,**k): return s.c.draw([(x,y,1) for x,y in P],q4([mix(v,air,tt) for v in r]),**{**dict(k=1,edge=1),**k})
        def soft(s,P,r,**k): return s.c.draw(P,q4([mix(v,air,tt) for v in r]),**{**dict(k=1,edge=1),**k})
        def box(s,x0,y0,x1,y1,r,**k): return s.sh([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],r,**k)
        def oval(s,x,y,a,b,r,**k): return s.c.oval(x,y,a,b,q4([mix(v,air,tt) for v in r]),**{**dict(k=1,edge=1),**k})
        def flat(s,x0,y0,x1,y1,col,clip=None): return s.box(x0,y0,x1,y1,[col]*4,edge=0,light=0,clip=clip)
        def line(s,P,col,w=.5): s.c.ink(P,mix(col,air,tt),w)
        def done(s):
            o=s.c.low()[6:6+16*s.h,6:6+16*s.w]; return s.w,s.h,(o,list(s.c.pal))
    def pot(p,y,r=BRK[1]): b=16*p.h; p.sh([(3,y+3),(13,y+3),(12,b),(4,b)],r); p.box(2,y,14,y+4,r,k=.7)
    def flower(p,col,mid):
        p.box(7,9,9,16,GRN,k=.4); [p.sh([(8,15),(8+u*3,11),(8+u*6,11),(8+u*4,15)],GRN,k=.5) for u in(-1,1)]; [p.oval(8+3.4*np.cos(a),6.8+3.4*np.sin(a),2.3,2.3,col,k=.5) for a in np.arange(5)*2*np.pi/5-np.pi/2]; p.oval(8,6.8,2,2,mid,k=.4)
    def lampp(p):
        p.box(7,12,9,30,GY,k=.4); p.box(4,29,12,32,GY,k=.5); p.box(4,5,12,13,[GOLD[1],GOLD[2],GOLD[3],GOLD[4]],k=.8); p.flat(7.5,5,8.5,13,GOLD[1]); p.sh([(2,6),(8,1),(14,6)],GY,k=.6); p.box(3,12,13,14,GY,k=.4)
    if th==0:
        p=Prop(1,1); m=p.oval(7.4,10.2,5.8,5.8,RED,k=1.2); [p.line(P,RED[k_],.42) for P,k_ in(([(3,8.4),(7,6.8),(11.6,8)],3),([(2.4,11.4),(7.4,9.6),(12.4,11)],1),([(4,14),(8,12),(11.8,13)],3))]; p.box(12,14,15,16,RED,k=.3)                 # yarn
        p=Prop(1,2); [p.soft([(8+a*.3-1.2,19),(8+a*.8-1.5,13),(8+a,b,1),(8+a*.8+1.3,13.4),(8+a*.3+1.2,19)],GRN,k=.6) for a,b in((-6.4,9),(6.4,9),(-3.4,4.6),(3.4,4.6),(0,2))]; pot(p,18,BRK[2])
        p=Prop(2,1); p.box(2,9,30,16,PUR,k=1.4); p.box(5,6,27,10,[PUR[1],PUR[2],PUR[3],PUR[4]],k=1); [p.flat(x,11,x+2,13,GOLD[2]) for x in(7,15,23)]                                                                           # his bed
        p=Prop(1,1); p.sh([(2,16),(2,12),(5,9),(11,9),(14,12),(14,16)],GY,k=1); p.oval(4.6,8,2.4,2.4,PK5,k=.5); p.box(11,13,13,15,[BLK_]*4,k=.3,edge=0); p.line([(2.5,14.5),(1.5,11.5)],PK5[2],.5)                                              # a wind-up mouse
        p=Prop(1,1); [p.box(x0,y,x1,y+4,r,k=.6) for x0,x1,y,r in((1,15,12,BLUE),(3,14,8,GRN),(2,12,4,RED))]; [p.flat(x,y+1,x+1,y+3,W5[2]) for x,y in((12,12),(11,8),(9,4))]                                                              # books
        p=Prop(1,2); p.box(6,24,10,30,WD,k=.6); p.box(3,29,13,32,WD,k=.6); p.box(1,20,15,24,WD,k=.7); p.sh([(5,20),(3,14),(6,10),(10,10),(13,14),(11,20)],BLUE,k=1.1); [p.line([(8,10),(8+a,4)],GRN[1],.5) for a in(-3,0,3)]; [p.oval(8+a,b,2,2,r,k=.5) for a,b,r in((-4,4,RED),(0,2.6,GOLD),(4,4,PUR))]      # flowers on a stool
        p=Prop(1,1); m=p.oval(8,9.4,6.4,6.4,GOLD,k=1.2); p.flat(1,8,15,11,RED[2],clip=m)                                                                                                                                                # a ball
        p=Prop(1,2); p.box(5,8,11,28,CR,k=1); [p.flat(5,y,11,y+1,CR[0]) for y in range(10,28,3)]; p.box(1,28,15,32,BLUE,k=.7); p.box(2,4,14,8,BLUE,k=.7)                                                                               # to scratch on
        p=Prop(2,1); p.box(2,4,30,16,WD,k=1.2); p.box(6,7,14,16,[BLK_,(64,32,48),(64,32,48)],k=.5,light=0); p.box(18,7,27,12,[WD[1],WD[3],WD[4]],k=.6)                                                                                 # a cardboard house
        p=Prop(1,1); p.box(2,7,14,16,[BRK[2][1],BRK[2][2],BRK[2][3]],k=.9); p.box(2,7,14,10,BLUE,k=.6); p.sh([(5,7),(8,3),(11,7)],W5[1:],k=.5)                                                                                          # tissues
        p=Prop(1,1); p.sh([(2,11),(14,11),(12,16),(4,16)],BLUE,k=.9); p.box(1,9,15,12,BLUE,k=.6); p.flat(6,13,10,14,W5[2])                                                                                                               # his bowl, empty
    if th==1:
        p=Prop(1,1); flower(p,RED,GOLD); p=Prop(1,1); flower(p,GOLD,ORG); p=Prop(1,1); flower(p,PUR,GOLD); p=Prop(1,1); flower(p,W5[1:],GOLD)
        p=Prop(1,1); p.box(5,9,11,16,CR,k=.8); m=p.soft([(1,10,1),(2,5),(8,2),(14,5),(15,10,1)],RED,k=1.2); [p.oval(x,y,a,a,W5[1:],k=.3,edge=0,light=0,clip=m) for x,y,a in((5,6.4,1.6),(11,6.4,1.6),(8,3.4,1.2))]
        p=Prop(2,1); [p.oval(x,y,r,r,GRN,k=1.2) for x,y,r in((6,12,5),(26,12,5),(12,8,6),(20,8,6),(16,12,6))]; p.c.C[(p.c.y>16)]=-1; [p.oval(x,y,1.4,1.4,RED,k=.3) for x,y in((6,11),(12,6),(16,11),(20,6),(26,11))]
        p=Prop(1,1); [p.sh([(x-2,16),(x+a,y),(x+2,16)],g_,k=.5) for x,a,y,g_ in((3,-1,8,GRN),(13,1,8,GRN),(6,-1,4,GRN),(10,1,5,GRN))]
        p=Prop(1,2); p.box(7,14,9,32,WD,k=.5); p.box(3,4,13,15,WD,k=1); p.oval(8,9.6,2,2,[BLK_]*4,k=.3,light=0); p.sh([(1,6),(8,1),(15,6)],RED,k=.8); p.box(6,12,10,14,WD,k=.3)                                                          # a bird house
        p=Prop(1,2); p.box(7,18,9,32,WD,k=.5); p.box(1,8,15,19,WD,k=1); [p.oval(x,y,a,a,[WD[0]]*4,k=.3,edge=0,light=0) for x,y,a in((8,15,2.2),(5,12.4,1.1),(8,11.2,1.1),(11,12.4,1.1))]                                                 # a sign with a paw
        p=Prop(1,1); p.box(4,7,12,16,GY,k=1); p.sh([(12,12),(14,7),(15,8),(13,14)],GY,k=.5); p.line([(5,7),(5,4),(10,4),(10,7)],GY[1],.6); p.flat(5,10,11,12,BLUE[2])                                                                  # a watering can
        p=Prop(1,1); p.sh([(1,16),(2,11),(6,8),(11,8),(15,12),(15,16)],GY,k=1.1); p.sh([(6,16),(7,13),(11,12),(13,16)],GY,k=.6)
        p=Prop(2,1); p.box(3,8,29,16,WD,k=1.3); p.oval(27,12,3,4,CR,k=.8); p.oval(27,12,1.2,1.8,[WD[1]]*4,k=.3,edge=0,light=0); [p.flat(x,y,x+5,y+1,WD[0]) for x,y in((7,11),(14,13),(17,10))]; p.oval(9,8,3,1.6,GRN,k=.5)          # a log
    if th==2:
        p=Prop(1,1); p.box(4,8,12,16,GY,k=.9); [p.flat(5,y,11,y+1,GY[0]) for y in(11,13)]; p.sh([(1,8),(8,2),(15,8)],GY,k=.7)
        p=Prop(1,2); p.box(7,4,9,32,GY,k=.4); [p.box(8-w,y,8+w,y+2,GY,k=.3) for w,y in((7,3),(5,8),(7,13))]; p.box(4,29,12,32,GY,k=.5)
        p=Prop(1,2); [p.oval(8,y,r,r,GRN,k=1.1) for y,r in((19,4.6),(12,3.8),(6,2.8))]; p.box(7.4,22,8.6,24,WD,k=.3); pot(p,22)                                                                                                    # a clipped little tree
        p=Prop(2,1); p.box(2,5,30,15,GY,k=1.2); [p.box(x,14,x+4,16,GY,k=.3) for x in(4,24)]; [p.flat(x,7,x+1,13,GY[0]) for x in(5,8,11,14)]; p.oval(23,10,4,4,[GY[0],GY[1],GY[1]],k=.6); p.line([(20.4,7.4),(25.6,12.6)],GY[3],.5); p.line([(25.6,7.4),(20.4,12.6)],GY[3],.5)
        p=Prop(1,1); p.box(7,9,9,16,GY,k=.4); p.box(4,14,12,16,GY,k=.3); p.soft([(2,3),(4,11),(12,13),(13,11,1),(3,2,1)],GY,k=.9); p.line([(7,7),(12,3)],GY[1],.6); p.oval(12.4,2.8,1.4,1.4,RED,k=.3)                                    # a dish
        p=Prop(1,2); p.box(3,8,13,32,BRK[1],k=1.2); [p.flat(3,y,13,y+1,BRK[1][0]) for y in(14,19,24,29)]; [p.flat(x,y,x+1,y+5,BRK[1][0]) for x,y in((8,9),(5,15),(10,15),(8,20),(5,25),(10,25))]; p.box(1,4,15,9,GY,k=.6)               # a chimney
        p=Prop(2,1); p.sh([(2,16),(6,6),(26,6),(30,16)],GY,k=.9); p.sh([(5,15),(8,8),(15,8),(15,15)],[GOLD[1],GOLD[2],GOLD[3]],k=.7); p.sh([(17,15),(17,8),(24,8),(27,15)],[GOLD[1],GOLD[2],GOLD[3]],k=.7)                         # a lit skylight
        p=Prop(1,1); p.box(3,5,13,16,WD,k=1); [p.box(2,y,14,y+2,GY,k=.3) for y in(7,12)]                                                                                                                                                  # a rain barrel
        p=Prop(1,2); p.box(6,8,10,32,GY,k=.6); p.box(2,8,10,12,GY,k=.6); p.box(1,11,5,14,GY,k=.4); p.box(4,29,12,32,GY,k=.5)                                                                                                             # a vent pipe
    if th==3:
        p=Prop(1,1); p.box(5,7,11,16,GY,k=.9); p.box(2,4,14,8,GY,k=.8); [p.flat(5,y,11,y+1,CR[1]) for y in(10,12)]                                                                                                                       # a bollard
        p=Prop(1,1); m=np.logical_or.reduce([p.c.mask([(x,y,1) for x,y in((-2.4,1),(0,-7),(2.4,1))],turn(8,9.6,a)) for a in(0,72,144,216,288)]); p.c.paint(m,q4([mix(v,air,tt) for v in ORG]),k=1,edge=1); [p.c.dot(8+x,10+y,mix(ORG[4],air,tt)) for x,y in((-.5,-4),(-3,-1),(2,-1),(-2,2),(1,2))]
        p=Prop(1,1); p.soft([(8,16,1),(1,11),(3,5),(8,3),(13,5),(15,11)],PK5,k=1.1); [p.line([(8,14.4),(8+a,5.6)],PK5[1],.4) for a in(-4,0,4)]; p.box(5,14,11,16,PK5,k=.4)
        p=Prop(1,1); m=p.oval(8,9.4,6.6,6.6,W5[1:],k=1); [p.box(x,y,x+w,y+h,RED,k=.4,edge=0,light=0,clip=m) for x,y,w,h in((6,2,4,4),(6,12,4,4),(1,7.4,4,4),(11,7.4,4,4))]; p.oval(8,9.4,2.8,2.8,[BLUE[1]]*4,k=.4,light=0)              # a life ring
        p=Prop(1,2); m=p.soft([(3,16,1),(13,16,1),(14.6,24),(13,32,1),(3,32,1),(1.4,24)],WD,k=1.2); [p.flat(x,16,x+1,32,WD[0]) for x in(5,10)]; [p.box(1,y,15,y+2,GY,k=.3,clip=m) for y in(18,28)]                                       # a barrel
        p=Prop(1,1); p.sh([(3,7),(13,7),(12,16),(4,16)],GY,k=1); p.sh([(5,7),(4,2),(7,4),(8,7)],BLUE,k=.5); p.sh([(9,7),(10,1),(13,3),(11,7)],ORG,k=.5)                                                                                  # a bucket of fish
        p=Prop(2,1); p.box(2,6,30,16,WD,k=1.1); [p.box(x,8,x+3,15,[WD[0]]*4,k=.3,light=0) for x in(5,11,17,23)]; p.box(2,5,30,8,WD,k=.6)                                                                                                    # a lobster pot
        p=Prop(1,1); [p.oval(8,y,6,2.4,CR,k=.7) for y in(13.6,10.4,7.2)]; p.oval(8,7,2.6,1,[CR[0]]*4,k=.3,light=0)                                                                                                                       # a coil of rope
        p=Prop(2,2); p.soft([(3,20,1),(5.4,18.6),(8,24.6),(14,27.4),(14,14,1),(18,14,1),(18,27.4),(24,24.6),(26.6,18.6),(29,20,1),(27.4,26),(22,30.6),(16,32),(10,30.6),(4.6,26)],GY,k=.9); p.box(9,14.6,23,17.4,GY,k=.5); p.oval(16,10.6,3.4,3.4,GY,k=.7); p.oval(16,10.6,1.3,1.3,[BLUE[1]]*4,k=.3,light=0)      # an anchor
    if th==4:
        MU=[(24,80,120),(40,128,168),(80,200,224),(168,248,248)]
        p=Prop(1,1); [(p.box(x-1,y,x+1,16,[MU[0],MU[1],MU[1]],k=.3),p.soft([(x-w,y+1,1),(x-w*.6,y-w*1.1),(x+w*.6,y-w*1.1),(x+w,y+1,1)],MU,k=.7)) for x,y,w in((5,9,4),(12,12,3))]
        p=Prop(1,2); lampp(p)
        p=Prop(2,1); m=p.box(2,4,30,16,WD,k=1.4); [p.box(x,4,x+3,16,GY,k=.5) for x in(6,23)]; p.oval(16,10,2.6,2.6,GOLD,k=.5); p.flat(2,8,6,9,WD[0]); p.flat(9,8,13,9,WD[0]); p.flat(19,8,23,9,WD[0])                                      # a chest
        p=Prop(1,1); p.sh([(2,14),(13,5),(14,14)],[GOLD[1],GOLD[2],GOLD[3]],k=.9); [p.oval(x,y,a,a,[GOLD[1]]*4,k=.3,edge=0,light=0) for x,y,a in((6,12,1.1),(11,9,1.4),(12,12.4,.8))]; p.box(1,14,15,16,GY,k=.3)                      # cheese
        p=Prop(1,1); p.box(2,8,6,16,GRN,k=.6); p.box(3,4,5,8,GRN,k=.3); p.box(8,6,13,16,RED,k=.7); p.box(9,2,12,6,RED,k=.4); p.flat(8,10,13,13,CR[2])                                                                                    # bottles
        p=Prop(1,2); [p.box(x,30-h,x+4,30,CR,k=.6) for x,h in((2,8),(6,14),(10,5))]; [p.sh([(x+2,26-h),(x+3.6,28.4-h),(x+2,30-h),(x+.4,28.4-h)],[GOLD[2],GOLD[3],GOLD[3]],k=.3,light=0) for x,h in((2,8),(6,14),(10,5))]; p.box(1,29,15,32,GY,k=.5)      # candles
        p=Prop(1,1); p.sh([(3,6),(8,6),(8,11),(14,12),(15,16),(3,16)],WD,k=.9); p.flat(3,14.4,15,15.4,WD[0]); p.box(2,4,9,7,WD,k=.4)                                                                                                       # an old boot
        p=Prop(1,1); p.line([(3,8),(4,3),(8,1.6),(12,3),(13,8)],GY[1],.6); p.sh([(2,7),(14,7),(12,16),(4,16)],WD,k=1); [p.flat(x,8,x+1,16,WD[0]) for x in(6,9)]; [p.box(a_,y,b_,y+2,GY,k=.3) for a_,b_,y in((2,14,7),(3,13,12))]                          # a bucket
        p=Prop(1,1); p.sh([(4,16),(2,11),(4,7),(12,7),(14,11),(12,16)],[BRK[2][1],BRK[2][2],BRK[2][3]],k=1); p.box(4,4,12,7,[BRK[2][1],BRK[2][2],BRK[2][3]],k=.4); p.flat(2,10,14,11,BRK[2][1])                                         # a jar
        p=Prop(2,2); [(p.soft([(x-6,32,1),(x+6,32,1),(x+7,26),(x+5,y+6),(x+2,y+4),(x-2,y+4),(x-5,y+6),(x-7,26)],CR,k=1.2),p.sh([(x-3.6,y),(x+3.6,y),(x+2,y+4),(x-2,y+4)],CR,k=.4),p.box(x-2.4,y+3.4,x+2.4,y+5,RED,k=.3)) for x,y in((8,13),(23,15))]      # sacks of grain, tied up
    if th==5:
        PN=[(16,64,72),(24,104,96),(48,152,120),(96,200,152)]; SN=W5[1:]; IC=BRK[5]
        p=Prop(2,3); p.box(14,42,18,48,WD,k=.5)
        for y,w in((43,14),(33,11.4),(23,8.6),(14,5.6)): p.sh([(16,y-w*.9-3),(16+w,y-2),(16+w,y),(16-w,y),(16-w,y-2)],PN,k=1.2)
        for y,w in((43,14),(33,11.4),(23,8.6),(14,5.6)): h_=w*.9+3; p.sh([(16,y-h_),(16+w*.62,y-h_*.42),(16+w*.36,y-h_*.3),(16+w*.16,y-h_*.42),(16,y-h_*.26),(16-w*.2,y-h_*.42),(16-w*.4,y-h_*.3),(16-w*.62,y-h_*.42)],SN,k=.5,edge=0)
        p=Prop(1,1); p.oval(8,16,7.4,7,SN,k=1.3); p.c.C[(p.c.y>16)]=-1
        p=Prop(1,1); [p.sh([(x-w,16),(x-w,y+4),(x,y),(x+w,y+4),(x+w,16)],IC,k=.8) for x,y,w in((5,4,3),(12,8,2.4))]
        p=Prop(2,1); p.box(2,9,28,16,WD,k=1.1); p.oval(27,12.5,3,3.5,CR,k=.7); m=p.box(3,7,25,10,SN,k=.4); 
        p=Prop(2,3); p.oval(16,38.4,11,9.6,SN,k=1.8); p.oval(16,22.6,8.2,7.6,SN,k=1.4); p.box(10.6,5,21.4,16,PUR,k=.9); p.box(7.6,14.4,24.4,17.4,PUR,k=.4); p.flat(11,12,21,14,RED[2]); [p.flat(x,20,x+2,23,LINE) for x in(12,18)]; [p.flat(15,y,17,y+2,LINE) for y in(35,40)]; p.sh([(15.4,23),(24,24.6),(15.4,26.4)],ORG,k=.4,light=0); p.box(9,27.6,23,31,RED,k=.6); p.box(18.4,30,22,38,RED,k=.5)      # a snowman
        p=Prop(1,2); lampp(p); p.sh([(2,6),(8,1),(14,6),(11,6),(8,4),(5,6)],SN,k=.3,edge=0,light=0)
        p=Prop(2,1); p.box(3,8,27,11,RED,k=.6); [p.box(x,10,x+2,15,WD,k=.3) for x in(7,21)]; p.box(2,14,29,16,GY,k=.4); p.box(28,11,30,16,GY,k=.3)                                                                                      # a sledge
        p=Prop(1,1); p.box(2,6,14,16,RED,k=1); p.box(7,6,9,16,GOLD,k=.4,light=0); p.box(1,4,15,8,RED,k=.5); p.box(7,4,9,8,GOLD,k=.3,light=0); [p.oval(8+u*3,2.6,2.4,1.7,GOLD,k=.4) for u in(-1,1)]                                        # a present
        p=Prop(1,2); p.box(7,18,9,32,WD,k=.5); p.box(1,9,15,19,WD,k=1); p.box(1,7,15,10,SN,k=.5); [p.oval(x,y,a,a,[WD[0]]*4,k=.3,edge=0,light=0) for x,y,a in((8,16,1.9),(5,13.6,1),(8,12.6,1),(11,13.6,1))]
        p=Prop(1,1); p.sh([(1,16),(2,11),(6,8),(11,8),(15,12),(15,16)],GY,k=1.1); p.sh([(2,11),(6,8),(11,8),(15,12),(12,12),(9,10),(6,12)],SN,k=.4,edge=0,light=0)
    return [p.done() for p in D]
if __name__=='__main__':
    import sys
    from PIL import Image
    from clay import rgb
    W=Image.new('RGB',(20*16,6*52),(120,170,200))
    def put(o,x,y): W.paste(Image.fromarray(rgb(*o)),(x,y))
    for t in range(6):
        Y=t*52
        for j in range(3):
            for i in range(4): put(ground(t,i==0,i==3,j==0,j==2,(i+j)%2),4+i*16,Y+2+j*16)
        for j in range(3):
            for i in range(2): put(brick(t,i==0,i==1,j==0,j==2),76+i*16,Y+2+j*16)
        for i in range(3): put(plank(t,i==0,i==2),116+i*16,Y+4)
        for k in range(4): put(box([0,1,3,2][k]),116+k*16,Y+18)
        for k in range(3): put(box([4,5,6][k]),116+k*18,Y+36)
        x=184
        for w,h,o in deco(t): put(o,x,Y+2+(2-h)*16); x+=w*16+4
    W=W.resize((1280,1248),0); W.save(sys.argv[1])
