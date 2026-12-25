"""The five worlds in colour. Each has eight palettes of four colours, blocks in front, and two bands of scenery that scroll slower.
Rows of 8 pixels: 0-1 and 6 plain sky, 2-5 the far band (64 wide), 7-10 the near band (128 wide), 11 the strip behind the grass, 12-15 inside pits."""
import numpy as np
from PIL import Image,ImageDraw
import blocks as BK
Z=BK.Z
def L(w,h): im=Image.new('L',(w,h),0); return im,ImageDraw.Draw(im)
def wrap(w,h,f):                              # draw something so that it joins up with itself
    W,_=L(w*3,h); a=np.zeros((h,w*3),int); im=Image.new('L',(w*3,h),0); d=ImageDraw.Draw(im)
    for k in(0,1,2): f(d,k*w)
    return np.asarray(im)[:,w:2*w].astype(int)
WORLD=['house','garden','roof','harbor','cellar','snow','hall']
# palettes: 0 ground, 1 blocks and planks, 2 boxes, 3 spikes and strip 11, 4 sky and far band, 5 near band top, 6 near band bottom
PAL=[
 [[(255,224,160),(232,168,96),(176,104,64),(72,32,48)],[(255,240,200),(224,88,80),(72,120,176),(56,32,64)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(208,152,104),(240,240,248),(144,144,176),(64,40,56)],
  [(255,236,192),(244,208,152),(136,208,248),(176,112,80)],[(255,236,192),(104,184,96),(248,184,72),(136,80,72)],[(255,236,192),(224,96,96),(160,56,88),(96,56,72)]],
 [[(184,240,96),(80,192,80),(168,104,64),(64,40,56)],[(248,240,216),(200,184,168),(136,120,136),(56,48,72)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(80,192,80),(240,248,255),(152,160,184),(32,72,72)],
  [(96,176,248),(160,224,255),(255,255,255),(208,232,248)],[(160,224,255),(192,240,144),(88,184,88),(24,88,80)],[(192,240,144),(88,184,88),(24,88,80),(168,104,64)]],
 [[(255,184,144),(224,104,96),(152,56,88),(64,24,64)],[(240,216,208),(200,136,144),(136,80,120),(56,24,64)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(136,96,168),(248,240,255),(176,160,208),(48,24,72)],
  [(120,104,200),(232,136,184),(255,184,152),(255,232,192)],[(255,184,152),(184,120,184),(136,96,168),(255,240,144)],[(184,120,184),(136,96,168),(104,72,144),(255,240,144)]],
 [[(255,224,168),(224,160,104),(160,96,72),(48,40,80)],[(255,240,216),(240,112,80),(176,56,72),(48,32,72)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(72,168,232),(248,248,255),(152,176,200),(24,48,104)],
  [(80,192,240),(168,232,248),(255,255,255),(224,240,248)],[(168,232,248),(255,255,255),(240,96,80),(64,88,152)],[(72,168,232),(176,232,248),(192,112,80),(48,136,208)]],
 [[(184,208,216),(120,152,176),(80,104,136),(32,32,64)],[(232,232,224),(152,168,176),(96,112,144),(32,32,64)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(96,88,120),(240,240,248),(168,168,200),(40,32,64)],
  [(128,120,160),(104,96,136),(176,168,208),(64,56,88)],[(128,120,160),(255,216,128),(200,120,72),(72,40,56)],[(128,120,160),(255,216,128),(200,120,72),(72,40,56)]],
 [[(255,255,255),(176,216,248),(104,144,216),(40,40,96)],[(240,252,255),(136,208,248),(72,144,216),(32,40,96)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(208,228,248),(255,255,255),(136,152,208),(40,48,104)],
  [(88,152,232),(168,212,248),(255,255,255),(136,172,232)],[(136,172,232),(255,255,255),(40,136,112),(32,56,96)],[(136,172,232),(255,255,255),(40,136,112),(32,56,96)]],
 [[(255,244,216),(232,200,152),(168,112,96),(64,32,56)],[(255,248,232),(216,200,208),(152,136,168),(48,32,72)],[(255,248,184),(248,192,56),(192,112,40),(72,40,40)],[(224,80,96),(255,216,112),(176,48,80),(72,24,56)],
  [(248,216,208),(232,184,184),(224,80,96),(160,96,136)],[(248,216,208),(255,208,88),(224,80,96),(128,64,112)],[(248,216,208),(255,208,88),(224,80,96),(128,64,112)]]]     # the hall of the Rat King
HUD=[(224,56,72),(24,24,72),(248,192,64),(255,255,255)]
def dith(a,b,n):                              # a row that turns from a into b
    t=np.full((8,8),a); B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
    for y in range(8):
        for x in range(8):
            if B[y%4,x%4]<(y+.5)/8*n: t[y,x]=b
    return t
def cloud(d,x,y,s,w,sh):
    for dx,dy,r in((0,4,5),(7,1,7),(15,0,8),(23,3,6)): d.ellipse((x+dx*s-r*s,y+dy*s-r*s+2,x+dx*s+r*s,y+dy*s+r*s+2),fill=sh)
    for dx,dy,r in((0,4,5),(7,1,7),(15,0,8),(23,3,6)): d.ellipse((x+dx*s-r*s,y+dy*s-r*s,x+dx*s+r*s,y+dy*s+r*s),fill=w)
def cat(d,x,y):                               # a portrait of a certain cat
    d.rectangle((x,y,x+13,y+13),fill=2); d.rectangle((x+1,y+1,x+12,y+12),fill=0); d.polygon([(x+3,y+3),(x+5,y+5),(x+8,y+5),(x+10,y+3),(x+10,y+10),(x+3,y+10)],fill=3); d.point([(x+5,y+7),(x+8,y+7)],fill=1); d.line((x+6,y+9,x+7,y+9),fill=0); d.rectangle((x+4,y+11,x+9,y+12),fill=3)
PLAIN=np.zeros((32,1),int)
def living():
    """the first stage: windows in the far band, and a near strip four times as long as the others, 512 dots. Nine pieces of furniture, every one standing on the floor, with bare wall between them (only what is not wall is copied while playing)."""
    def far(d,x):
        d.rectangle((x+10,0,x+45,31),fill=3); d.rectangle((x+13,3,x+42,28),fill=2); d.rectangle((x+27,3,x+28,28),fill=3); d.rectangle((x+13,14,x+42,15),fill=3)
        for a,b in((16,9),(32,20)):
            for k in range(3): d.line((x+a+k,b+3,x+a+5+k,b-2),fill=0)
        d.polygon([(x+10,2),(x+21,2),(x+15,14),(x+14,29),(x+10,29)],fill=1); d.polygon([(x+45,2),(x+34,2),(x+40,14),(x+41,29),(x+45,29)],fill=1)
        for a in(11,14,17): d.line((x+a,4,x+a-(a-11)//2,27),fill=0)
        for a in(44,41,38): d.line((x+a,4,x+a+(44-a)//2,27),fill=0)
        d.rectangle((x+8,0,x+47,2),fill=3); d.rectangle((x+8,29,x+47,31),fill=3); d.line((x+8,29,x+47,29),fill=1)
    def palm(d,x):
        for b,c,e in((14,1,9),(14,3,3),(14,9,0),(14,12,0),(14,18,3),(14,21,9)): d.line((x+11,b,x+c,e),fill=1,width=2); d.line((x+c,e,x+c+(2 if c<11 else -2),e+4),fill=1)
        d.line((x+11,4,x+11,16),fill=3); d.polygon([(x+4,16),(x+18,16),(x+16,31),(x+6,31)],fill=1); d.rectangle((x+3,16,x+19,18),fill=2); d.line((x+6,31,x+16,31),fill=3); d.line((x+7,20,x+8,28),fill=0)
    def books(d,x):
        d.rectangle((x,0,x+23,31),fill=3)
        for t in(2,9,17,25):
            h=5; d.rectangle((x+2,t,x+21,t+h),fill=0); q=x+2
            for k,(w,c,o) in enumerate(((3,2,0),(2,1,1),(3,1,0),(2,2,2),(3,2,1),(3,1,0),(2,2,0))):
                if (k+t)%5!=3: d.rectangle((q,t+o,q+w-1,t+h),fill=(c if t<16 or k%2 else 1)); d.line((q+w-1,t+o,q+w-1,t+h),fill=3)
                q+=w
    def sofa(d,x):                            # everything from row 16 down is in the red colours, above that in green and yellow
        d.rounded_rectangle((x+5,16,x+40,30),3,fill=1); d.line((x+22,17,x+22,23),fill=2); d.rectangle((x+6,24,x+39,26),fill=2); d.rounded_rectangle((x,18,x+8,30),3,fill=2); d.rounded_rectangle((x+37,18,x+45,30),3,fill=2); d.line((x+2,20,x+2,27),fill=1); d.line((x+39,20,x+39,27),fill=1)
        d.polygon([(x+10,18),(x+17,17),(x+18,23),(x+11,24)],fill=2); d.line((x+12,20,x+16,19),fill=0); d.rectangle((x+3,30,x+42,30),fill=3); d.rectangle((x+3,31,x+5,31),fill=3); d.rectangle((x+40,31,x+42,31),fill=3)
    def lamp(d,x):
        d.polygon([(x+1,11),(x+5,1),(x+12,1),(x+16,11)],fill=2); d.line((x+1,11,x+16,11),fill=3); d.line((x+6,3,x+4,9),fill=0); d.rectangle((x+8,12,x+9,29),fill=3); d.rectangle((x+4,30,x+13,31),fill=3)
    def tower(d,x):                           # for climbing and scratching, with a den
        d.rounded_rectangle((x+13,0,x+27,2),1,fill=2); d.line((x+13,3,x+27,3),fill=3); d.rectangle((x+19,4,x+22,28),fill=2)
        for k in range(5,28,3): d.line((x+19,k+1,x+22,k),fill=3)
        d.rounded_rectangle((x+1,12,x+18,14),1,fill=2); d.line((x+1,15,x+18,15),fill=3); d.rectangle((x+3,16,x+16,28),fill=1); d.ellipse((x+5,18,x+14,29),fill=3); d.rectangle((x,29,x+28,31),fill=3); d.line((x+1,29,x+27,29),fill=2)
        d.line((x+25,4,x+25,8),fill=3); d.ellipse((x+23,8,x+27,12),fill=1)
    def tv(d,x):
        d.line((x+10,2,x+7,-2),fill=3); d.line((x+16,2,x+20,-2),fill=3); d.rounded_rectangle((x+2,2,x+27,17),2,fill=3); d.rectangle((x+5,4,x+20,15),fill=1); d.line((x+8,11,x+12,6),fill=0); d.line((x+11,12,x+15,7),fill=0); d.rectangle((x+23,5,x+24,6),fill=1); d.rectangle((x+23,9,x+24,10),fill=0)
        d.rectangle((x,18,x+29,31),fill=3); d.rectangle((x+2,20,x+13,29),fill=2); d.rectangle((x+16,20,x+27,29),fill=2); d.line((x+2,20,x+13,20),fill=1); d.line((x+16,20,x+27,20),fill=1); d.point([(x+12,25),(x+17,25)],fill=0)
    def tallclock(d,x):
        d.polygon([(x+1,4),(x+8,-1),(x+15,4)],fill=3); d.rectangle((x+1,4,x+15,31),fill=3); d.ellipse((x+3,4,x+13,14),fill=0); d.line((x+8,9,x+8,6),fill=3); d.line((x+8,9,x+10,10),fill=3); d.rectangle((x+4,16,x+12,27),fill=1); d.line((x+8,16,x+8,22),fill=3); d.ellipse((x+6,21,x+10,25),fill=2); d.rectangle((x,29,x+16,31),fill=3); d.line((x+1,29,x+15,29),fill=2)
    def hearth(d,x):                          # bricks, logs and a fire; on the mantelpiece a little plant, a clock and two candles
        d.rectangle((x+3,16,x+36,31),fill=2)
        for r,y in enumerate(range(18,31,4)):
            d.line((x+3,y,x+36,y),fill=3)
            for c in range(x+3+(r%2)*4,x+37,8): d.line((c,y-3,c,y),fill=3)
        d.rectangle((x,13,x+39,15),fill=3); d.line((x+1,13,x+38,13),fill=2); d.rectangle((x+9,18,x+30,31),fill=3); d.polygon([(x+12,29),(x+14,23),(x+16,25),(x+20,18),(x+23,25),(x+26,22),(x+27,29)],fill=1); d.polygon([(x+17,29),(x+20,23),(x+23,29)],fill=0); d.rectangle((x+11,29,x+28,30),fill=2)
        d.rectangle((x+15,11,x+25,12),fill=3); d.ellipse((x+15,2,x+25,12),fill=3); d.ellipse((x+17,4,x+23,10),fill=0); d.line((x+20,7,x+20,5),fill=3); d.line((x+20,7,x+21,7),fill=3)
        for c in(29,34): d.rectangle((x+c,7,x+c+1,12),fill=2); d.line((x+c,4,x+c,5),fill=2); d.line((x+c-1,12,x+c+2,12),fill=3)
        d.rectangle((x+5,9,x+9,12),fill=3); d.ellipse((x+3,3,x+11,9),fill=1); d.point([(x+5,5),(x+8,6)],fill=2)
    def piano(d,x):
        d.rectangle((x+1,1,x+31,17),fill=3); d.line((x+1,1,x+31,1),fill=2); d.rectangle((x+4,4,x+28,12),fill=2); d.rectangle((x+11,5,x+21,11),fill=0); d.line((x+13,7,x+19,7),fill=3); d.line((x+13,9,x+18,9),fill=3)
        d.rectangle((x,16,x+33,20),fill=3); d.rectangle((x+2,17,x+31,18),fill=0); [d.point((c,17),fill=3) for c in range(x+4,x+31,3)]; d.rectangle((x+3,21,x+29,28),fill=2); d.rectangle((x+1,21,x+3,31),fill=3); d.rectangle((x+29,21,x+32,31),fill=3); d.rectangle((x+3,29,x+29,29),fill=3); d.rectangle((x+14,29,x+15,31),fill=1); d.rectangle((x+18,29,x+19,31),fill=1)
    N=[(palm,5,22),(sofa,62,46),(lamp,135,18),(books,179,24),(hearth,234,40),(tower,292,29),(tallclock,357,17),(piano,401,34),(tv,454,30)]      # spaced so that the most to copy in one blank is as little as can be
    for i,(f,x,w) in enumerate(N): n=(N[i+1][1] if i<8 else 512+N[0][1])-x-w; assert n>=14,(f.__name__,n)
    return wrap(64,32,far),wrap(512,32,lambda d,x:[f(d,x+a) for f,a,_ in N])
def bands(th):
    """far 32x64, near 32x128, and the plain rows {row:(tile, palette)}"""
    F=np.full((8,8),0)
    if th==0:
        def far(d,x):
            d.rectangle((x+4,6,x+33,31),fill=3); d.rectangle((x+7,9,x+30,28),fill=2); d.rectangle((x+18,9,x+19,28),fill=3); d.rectangle((x+2,29,x+35,31),fill=3); d.line((x+2,29,x+35,29),fill=1)
            d.rectangle((x+2,2,x+35,3),fill=3)
            for k in range(4): d.pieslice((x+3+k*8,-3,x+10+k*8,13),0,180,fill=1); d.line((x+6+k*8,5,x+6+k*8,9),fill=0)
            d.polygon([(x+9,28),(x+15,28),(x+14,24),(x+10,24)],fill=1); d.line((x+12,23,x+12,19),fill=3); d.ellipse((x+10,16,x+14,20),fill=1)
            d.rectangle((x+39,3,x+62,4),fill=3)                                     # pans on a rail, a shelf with jars
            for a,r in((44,4),(56,3)): d.line((x+a,5,x+a,9),fill=3); d.ellipse((x+a-r,9,x+a+r,9+2*r),fill=3); d.ellipse((x+a-r+2,11,x+a+r-2,7+2*r),fill=1)
            d.rectangle((x+38,29,x+62,30),fill=3)
            for a,c in((40,1),(48,2),(56,1)): d.rectangle((x+a,22,x+a+5,28),fill=c); d.rectangle((x+a,20,x+a+5,21),fill=3)
        def near(d,x):
            d.rounded_rectangle((x+2,0,x+22,31),2,fill=3); d.rectangle((x+4,2,x+20,11),fill=0); d.rectangle((x+4,14,x+20,29),fill=0); d.rectangle((x+17,5,x+18,9),fill=3); d.rectangle((x+17,18,x+18,24),fill=3)
            d.rectangle((x+7,4,x+10,7),fill=2); d.rectangle((x+12,6,x+14,9),fill=1)                                                        # notes on the fridge
            d.rectangle((x+27,14,x+72,15),fill=3); d.rectangle((x+28,16,x+71,31),fill=2)                                                  # cupboards and a stove
            for a in(29,60): d.rectangle((x+a,18,x+a+10,29),fill=1); d.rectangle((x+a+(8 if a<40 else 2),22,x+a+(8 if a<40 else 2),24),fill=3)
            d.rectangle((x+42,16,x+57,31),fill=3); d.rectangle((x+44,21,x+55,28),fill=2); d.rectangle((x+46,23,x+53,26),fill=1); [d.point((x+k,18),fill=0) for k in(45,48,51,54)]
            d.rectangle((x+43,7,x+55,13),fill=2); d.rectangle((x+42,6,x+56,7),fill=3); d.rectangle((x+48,4,x+50,5),fill=3); d.line((x+40,9,x+42,9),fill=3); d.line((x+56,9,x+58,9),fill=3)
            d.rounded_rectangle((x+29,5,x+37,13),2,fill=1); d.rectangle((x+31,3,x+35,4),fill=3); d.line((x+38,7,x+40,10),fill=1)            # kettle
            d.rectangle((x+62,4,x+69,13),fill=3); d.rectangle((x+63,7,x+68,12),fill=1); d.line((x+64,3,x+64,1),fill=2); d.line((x+67,3,x+68,0),fill=2)
            d.rectangle((x+76,14,x+104,15),fill=3); d.rectangle((x+76,16,x+104,17),fill=1); d.rectangle((x+79,18,x+80,31),fill=3); d.rectangle((x+100,18,x+101,31),fill=3)    # a table with fruit, a stool
            d.polygon([(x+83,9),(x+97,9),(x+94,13),(x+86,13)],fill=3); d.ellipse((x+84,4,x+89,9),fill=2); d.ellipse((x+91,4,x+96,9),fill=2); d.ellipse((x+87,2,x+93,8),fill=1)
            d.rectangle((x+85,24,x+95,25),fill=2); d.line((x+86,26,x+86,31),fill=2); d.line((x+94,26,x+94,31),fill=2)
            d.rectangle((x+115,2,x+118,15),fill=2); d.rectangle((x+115,16,x+118,29),fill=1)                                              # a scratching post for the cat
            for k in range(4,29,3): d.line((x+115,k,x+118,k-1),fill=3)
            d.rounded_rectangle((x+109,0,x+124,3),1,fill=3); d.rounded_rectangle((x+116,13,x+127,15),1,fill=3); d.rectangle((x+108,29,x+125,31),fill=3); d.line((x+110,3,x+110,8),fill=3); d.ellipse((x+108,8,x+112,12),fill=1)
        top=F.copy(); top[0:2]=3; top[2]=1; top[4]=3; top[5]=1
        strip=F.copy(); strip[0]=3; strip[1]=2; strip[7]=2
        rows={0:(top,4),1:(F,4),6:(F,4),11:(strip,3)}
    elif th==1:
        far=lambda d,x:(cloud(d,x+12,12,1,2,3),cloud(d,x+44,24,.6,2,3))
        def near(d,x):
            for a,r in((14,40),(66,46),(112,36)): d.ellipse((x+a-r,24-r*.5,x+a+r,24+r*.7),fill=1)
        rows={0:(F,4),1:(dith(0,1,1),4),6:(F+1,4),11:(None,3)}
    elif th==2:
        far=lambda d,x:(d.ellipse((x+6,14,x+46,18),fill=2),d.ellipse((x+14,11,x+34,17),fill=3),d.ellipse((x+38,24,x+62,27),fill=2),d.ellipse((x+0,3,x+18,5),fill=0),d.ellipse((x+30,2,x+58,4),fill=0))
        def near(d,x):
            for a,w,t in((0,14,12),(16,10,5),(28,16,14),(46,12,8),(60,14,3),(76,12,11),(90,16,6),(108,10,13),(118,8,9)): d.rectangle((x+a,t,x+a+w,31),fill=1)
            for a,w,t in((6,14,15),(24,10,10),(40,14,13),(56,12,15),(70,10,9),(84,14,14),(100,12,10),(114,12,15)):
                d.rectangle((x+a,t,x+a+w,31),fill=2)
                for yy in range(t+3,31,4):
                    for xx in range(x+a+2,x+a+w-1,4):
                        if (xx*7+yy*3-x*7)%5<3: d.rectangle((xx,yy,xx+1,yy+1),fill=3)
        rows={0:(F,4),1:(dith(0,1,1),4),6:(dith(1,2,1.1),4),11:(None,3)}
    elif th==3:
        def far(d,x):
            cloud(d,x+30,18,1,2,3)
            for a,b in((8,8),(16,4)): d.line((x+a-3,b-2,x+a,b),fill=2); d.line((x+a,b,x+a+3,b-2),fill=2)
        def near(d,x):
            d.rectangle((x+20,2,x+26,15),fill=1); d.rectangle((x+20,5,x+26,7),fill=2); d.rectangle((x+20,11,x+26,13),fill=2); d.rectangle((x+19,0,x+27,2),fill=3)
            d.polygon([(x+70,1),(x+70,14),(x+56,14)],fill=1); d.polygon([(x+73,3),(x+73,14),(x+84,14)],fill=2); d.line((x+71,0,x+71,15),fill=3)
            d.polygon([(x+110,8),(x+110,14),(x+104,14)],fill=2)
        rows={0:(F,4),1:(dith(0,1,1),4),6:(F+1,4),11:(None,3)}
    elif th==5:                                # snowy mountains; pines and a snowman on white hills
        def far(d,x):
            d.rectangle((x,27,x+63,31),fill=3)
            for a,t,w in((20,3,24),(50,13,16)):
                d.polygon([(x+a-w,31),(x+a,t),(x+a+w,31)],fill=3); h=(31-t)*2//5
                d.polygon([(x+a,t),(x+a-h*w//(31-t),t+h),(x+a-h*w//(31-t)//2,t+h-2),(x+a-1,t+h+2),(x+a+h*w//(31-t)//2,t+h-2),(x+a+h*w//(31-t),t+h)],fill=2)
        def near(d,x):
            for a,r in((24,40),(84,34),(120,28)): d.ellipse((x+a-r,32-r*.45,x+a+r,32+r*.45),fill=1)
            for a,t,s in((14,3,1.),(46,9,.8),(74,6,.7),(104,1,1.),(122,12,.7)):
                b=t+int(24*s); d.rectangle((x+a-1,b,x+a+1,b+4),fill=3)
                for k in range(3):
                    y=t+int(k*7*s); w=int((5+k*2)*s); d.polygon([(x+a,y),(x+a-w,y+int(10*s)),(x+a+w,y+int(10*s))],fill=2); d.line((x+a,y,x+a-w//2,y+int(5*s)),fill=1); d.line((x+a-w,y+int(10*s),x+a-w+3,y+int(10*s)),fill=1)
        rows={0:(F,4),1:(dith(0,1,1),4),6:(F+3,4),11:(None,3)}
    elif th==6:                                # the lens stands still here: far and near make one picture. Windows and banners, below them a throne, cheese and candles
        def far(d,x):
            d.rectangle((x+2,6,x+21,31),fill=3); d.pieslice((x+2,-3,x+21,15),180,360,fill=3); d.rectangle((x+4,6,x+19,31),fill=1); d.pieslice((x+4,-1,x+19,13),180,360,fill=1)
            for a in(4,12): d.polygon([(x+a+3,8),(x+a+6,14),(x+a+3,20),(x+a,14)],fill=2); d.polygon([(x+a+3,21),(x+a+6,26),(x+a+3,31),(x+a,26)],fill=2)
            d.rectangle((x+11,-1,x+12,31),fill=3); d.line((x+4,20,x+19,20),fill=3)
            d.rectangle((x+32,0,x+55,1),fill=3); d.polygon([(x+34,2),(x+53,2),(x+53,27),(x+44,31),(x+43,31),(x+34,27)],fill=2); d.line((x+34,2,x+34,27),fill=3); d.line((x+53,2,x+53,27),fill=3); d.line((x+34,27,x+43,31),fill=3); d.line((x+44,31,x+53,27),fill=3)
            d.polygon([(x+38,17),(x+38,9),(x+41,12),(x+43,8),(x+44,8),(x+46,12),(x+49,9),(x+49,17)],fill=0); d.line((x+38,19,x+49,19),fill=0)
        def near(d,x):
            d.rounded_rectangle((x+66,-4,x+93,31),3,fill=3); d.rounded_rectangle((x+68,-2,x+91,19),2,fill=1); d.rounded_rectangle((x+71,1,x+88,18),2,fill=2); d.rectangle((x+68,20,x+91,24),fill=2); d.line((x+68,20,x+91,20),fill=1); d.rectangle((x+63,14,x+68,31),fill=3); d.rectangle((x+91,14,x+96,31),fill=3); d.rectangle((x+64,15,x+67,29),fill=1); d.rectangle((x+92,15,x+95,29),fill=1); d.rectangle((x+69,26,x+90,29),fill=1)      # the throne
            for q in(75,80,85): d.point([(x+q,6),(x+q,12)],fill=1)
            d.rectangle((x+15,10,x+16,29),fill=3); d.rectangle((x+11,30,x+20,31),fill=3); d.line((x+8,12,x+23,12),fill=3); d.line((x+8,9,x+8,12),fill=3); d.line((x+23,9,x+23,12),fill=3)                       # candles
            for q in(8,15,22): d.rectangle((x+q,5,x+q+1,10),fill=1); d.line((x+q,2,x+q,4),fill=2)
            for a,b,w in((34,31,16),(46,31,12),(40,22,12)):                        # cheese
                d.polygon([(x+a,b),(x+a,b-6),(x+a+w,b-9),(x+a+w,b)],fill=3); d.polygon([(x+a+1,b-1),(x+a+1,b-5),(x+a+w-1,b-5),(x+a+w-1,b-1)],fill=1); d.line((x+a+2,b-6,x+a+w-1,b-8),fill=0); d.rectangle((x+a+4,b-4,x+a+5,b-3),fill=3); d.point((x+a+w-3,b-2),fill=3)
            for a,b,w in((106,31,14),(117,31,9)): d.polygon([(x+a,b),(x+a,b-6),(x+a+w,b-9),(x+a+w,b)],fill=3); d.polygon([(x+a+1,b-1),(x+a+1,b-5),(x+a+w-1,b-5),(x+a+w-1,b-1)],fill=1); d.rectangle((x+a+4,b-4,x+a+5,b-3),fill=3)
        top=F.copy(); top[0:2]=3; top[2]=2; top[3:5]=1; top[5]=3
        rail=F.copy(); rail[1]=3; rail[2]=1; rail[3]=3; rail[4,::2]=1; strip=F.copy(); strip[0]=3; strip[1]=1; strip[6]=2
        rows={0:(top,4),1:(F,4),6:(rail,5),11:(strip,3)}
    else:
        def far(d,x):                          # stones with light on their upper edge, a barred window, and pipes that run from the one along the ceiling to the one below
            for y in range(0,32,8):
                for k in range(4):
                    a=x+k*16+(y//8%2)*8; d.rectangle((a,y,a+15,y+7),fill=1 if (k*3+y//8)%5==0 else 0); d.line((a,y+7,a+15,y+7),fill=3); d.line((a+15,y,a+15,y+7),fill=3); d.line((a+1,y,a+14,y),fill=2); d.line((a+1,y+6,a+14,y+6),fill=1); d.line((a,y+1,a,y+5),fill=2 if (k+y//8)%3==0 else 0)
            d.rectangle((x+8,8,x+29,28),fill=3); d.pieslice((x+8,1,x+29,18),180,360,fill=3); d.rectangle((x+10,9,x+27,26),fill=1); d.pieslice((x+10,3,x+27,16),180,360,fill=1); d.ellipse((x+17,7,x+23,13),fill=2)
            for q in(14,19,24): d.line((x+q,3,x+q,27),fill=3)
            d.line((x+9,18,x+28,18),fill=3); d.rectangle((x+6,27,x+31,29),fill=2); d.line((x+6,30,x+31,30),fill=3)
            for a in(44,54):                   # two pipes
                d.rectangle((x+a-1,0,x+a+6,31),fill=3); d.rectangle((x+a,0,x+a+5,31),fill=1); d.line((x+a+1,0,x+a+1,31),fill=2); d.line((x+a+2,0,x+a+2,31),fill=2); d.line((x+a+3,0,x+a+3,31),fill=0)
                for y in(0,14 if a==44 else 20,28): d.rectangle((x+a-2,y,x+a+7,y+3),fill=3); d.rectangle((x+a-1,y+(1 if y else 0),x+a+6,y+2),fill=0); d.line((x+a,y+1,x+a+2,y+1),fill=2)
        def barrel(d,x,y,w=19,h=23):
            d.rounded_rectangle((x,y,x+w,y+h),4,fill=3); d.rounded_rectangle((x+1,y+1,x+w-1,y+h-1),4,fill=2); d.rectangle((x+3,y+2,x+5,y+h-2),fill=1); d.line((x+7,y+2,x+7,y+h-2),fill=3); d.line((x+12,y+2,x+12,y+h-2),fill=3); d.line((x+w-2,y+4,x+w-2,y+h-4),fill=3); d.line((x+w-3,y+3,x+w-3,y+h-3),fill=3) if 0 else None
            for q in(4,h-6): d.rectangle((x,y+q,x+w,y+q+2),fill=3); d.line((x+2,y+q+1,x+6,y+q+1),fill=1)
        def near(d,x):
            barrel(d,x+4,8); barrel(d,x+25,8); d.ellipse((x+34,17,x+39,22),fill=3); d.ellipse((x+35,18,x+38,21),fill=1)
            d.rectangle((x+54,1,x+94,31),fill=3); d.rectangle((x+56,3,x+92,14),fill=0); d.rectangle((x+56,18,x+92,29),fill=0); d.line((x+54,1,x+94,1),fill=2); d.line((x+55,16,x+93,16),fill=2)      # shelves: cheese above, bottles below
            for a in(58,75):
                d.polygon([(x+a,14),(x+a,9),(x+a+13,4),(x+a+13,14)],fill=3); d.polygon([(x+a+1,13),(x+a+1,10),(x+a+12,6),(x+a+12,13)],fill=1); d.line((x+a+1,13,x+a+12,13),fill=2); d.rectangle((x+a+4,10,x+a+5,11),fill=2); d.rectangle((x+a+9,9,x+a+10,10),fill=2)
            for k in range(6): a=x+58+k*6; d.rectangle((a,22,a+3,29),fill=2 if k%2 else 3); d.rectangle((a+1,19,a+2,22),fill=3); d.line((a,23,a,28),fill=1)
            d.rectangle((x+102,13,x+121,31),fill=3); d.rectangle((x+103,14,x+120,30),fill=2); d.line((x+103,14,x+120,14),fill=1); d.rectangle((x+106,17,x+117,27),fill=3); d.rectangle((x+107,18,x+116,26),fill=2); d.line((x+107,26,x+116,18),fill=1); d.line((x+107,25,x+115,18),fill=1); d.line((x+103,15,x+103,30),fill=1)      # a crate, a sack on it
            d.polygon([(x+105,13),(x+106,7),(x+110,4),(x+115,4),(x+118,8),(x+119,13)],fill=3); d.polygon([(x+107,12),(x+108,8),(x+110,6),(x+114,6),(x+116,9),(x+117,12)],fill=1); d.rectangle((x+110,2,x+114,4),fill=3); d.line((x+114,8,x+115,12),fill=2)
        pipe=lambda r:np.repeat(np.array(r)[:,None],8,1); top=np.full((8,8),3); top[7]=1; top[1:6,:]=1; top[1]=0; top[5]=3
        rows={0:(top,4),1:(pipe([3,0,2,2,0,1,1,3]),4),6:(pipe([3,0,2,2,0,1,1,3]),4),11:(None,3)}
    Fa=wrap(64,32,far); Ne=wrap(128,32,near)
    if th in(1,2,3,5): Fa=np.where(Fa==0,1,Fa) if th!=2 else np.where(wrap(64,32,far)==0,1,Fa)
    if th==1:                                  # real trees on the hills, light from the left. The bottom half has other colours: there are the trunks
        def tree(d,x,b,r):                     # colours here: 1 light green, 2 leaf, 3 dark, 4 bark, 5 bark in the light
            w=max(1,r//5); d.polygon([(x-w,b-r),(x+w,b-r),(x+w,b-2),(x+w+2,b),(x-w-2,b),(x-w,b-2)],fill=4); d.line((x+w,b-r,x+w,b-2),fill=3); d.line((x-w-2,b,x+w+2,b),fill=3)
            c=[(0,-1.35,.72),(-.62,-.85,.6),(.62,-.85,.6),(0,-.75,.7)]; y=b-r*.75
            for dx,dy,q in c: d.ellipse((x+(dx-q)*r-1,y+(dy-q+.35)*r-1,x+(dx+q)*r+1,y+(dy+q+.35)*r+1),fill=3)
            for dx,dy,q in c: d.ellipse((x+(dx-q)*r,y+(dy-q+.35)*r,x+(dx+q)*r,y+(dy+q+.35)*r),fill=2)
            for dx,dy,q in c[:2]: d.arc((x+(dx-q)*r+1,y+(dy-q+.35)*r+1,x+(dx+q)*r-1,y+(dy+q+.35)*r-1),180,285,fill=1)
            for dx,dy in((.5,-.55),(.1,-.2),(-.5,-.3),(.75,-.25)): d.line((x+dx*r-1,y+(dy+.35)*r,x+dx*r+1,y+(dy+.35)*r),fill=3)
        def bush(d,x,r):
            for q,c in((1,3),(0,2)): d.ellipse((x-r-q,31-r-q,x+r+q,31+r),fill=c); d.ellipse((x+r*.4-q,33-r-q,x+r*2+q,34+r),fill=c)
            d.arc((x-r+1,32-r,x+r-1,31+r),190,280,fill=1); d.point((x+int(r*1.2),35-r),fill=1)
        t=wrap(128,32,lambda d,x:[tree(d,x+a,b,r) for a,b,r in((50,25,7),(118,24,7),(20,28,10.5),(84,28,10.5))]+[bush(d,x+a,r) for a,r in((40,5),(104,6),(66,4),(4,4))])
        up=t[:16]; Ne[:16]=np.where(up==0,Ne[:16],np.where(up==4,3,up)); lo=t[16:]; Ne[16:]=np.select([lo==0,lo==1,lo==2,lo==3],[0,0,1,2],3)
        for a,b in((8,8),(31,10),(60,7),(74,12),(98,9),(122,9)): Ne[16+b,a:a+3]=np.where(Ne[16+b,a:a+3]==0,1,Ne[16+b,a:a+3])
    if th==2: Ne[16:]=np.where(Ne[16:]==0,0,np.where(Ne[16:]==1,0,np.where(Ne[16:]==2,1,3))); Ne[24:]=np.where(np.add.outer(np.arange(8),np.arange(128))%2&(np.arange(8)[:,None]>3)&(Ne[24:]!=3),np.minimum(Ne[24:]+0,1),Ne[24:])
    if th==3:
        s=np.zeros((16,128),int); s[0]=1
        for y in range(2,16):
            for x in range(128):
                if y<4 and (x*3+y*37)%29<4: s[y,x]=1
        im=Image.fromarray(s.astype(np.uint8)); d=ImageDraw.Draw(im); d.polygon([(54,0),(88,0),(84,6),(58,6)],fill=2); d.line((56,6,86,6),fill=3); d.polygon([(102,0),(116,0),(113,4),(105,4)],fill=2); d.rectangle((14,0,32,2),fill=2); s=np.asarray(im).astype(int).copy()
        for y,x,n in((5,20,6),(7,70,8),(8,110,6),(10,40,7),(11,92,8),(13,8,6),(14,62,9),(13,120,6),(9,2,5)):      # small waves: a light line above a darker one
            for q in range(n): s[y,(x+q)%128]=1; s[y+1,(x+q+2)%128]=3
        Ne[16:]=s
    t=np.zeros((8,8),int); rows[11]=(t if rows[11][0] is None else rows[11][0],3)
    d1=dith(0,3,.7); d1[0:]=d1
    if th==3:
        w=np.zeros((8,8),int); w[1,0:4]=1; w[0,4:8]=1; w2=np.zeros((8,8),int); w2[4,3:5]=1
        rows.update({12:(w,3),13:(w2,3),14:(np.zeros((8,8),int),3),15:(np.zeros((8,8),int),3)})
    else: rows.update({12:(dith(0,3,1),3),13:(np.full((8,8),3),3),14:(np.full((8,8),3),3),15:(np.full((8,8),3),3)})
    return Fa,Ne,rows
# ---------------------------------------------------------------- blocks in front
def ground(th):
    if th==1:
        d=[4,5,6,5,4,5,7,6,4,5,6,7,5,4,6,5]; a=Z(2); a[0]=0
        for x in range(16): a[1:d[x],x]=1; a[d[x],x]=3; a[1,x]=0 if x%3 else 1; a[2,x]=0 if x%5==1 else 1
        b=Z(2)
        for t,P in((a,((10,3),(13,10))),(b,((2,11),(6,4),(10,12),(13,6)))):
            for y,x in P: t[y,x:x+3]=3; t[y+1,x+1:x+3]=3
        return a,b
    if th==3:
        a=Z(1); a[0]=0; a[7]=3; a[1:7,7]=2; a[1:7,15]=2; a[6]=2; a[3,1:5]=2; a[4,10:13]=2; a[8:]=3; a[8:,2:7]=1; a[8:,2]=0; a[8:,6]=2; a[8:,10:15]=1; a[8:,10]=0; a[8:,14]=2; a[9:11]=np.where(a[9:11]==3,2,a[9:11])
        b=a.copy(); b[:8]=a[8:]; b[1:3]=a[15]; b[8:]=a[8:]; b[9:11]=a[15]; b[4,:]=np.where(b[4]==3,2,b[4]); return a,b
    if th==4: a=BK.ground(3)[0]; return a,a       # the same light on every layer of bricks
    if th==6:                                  # marble
        c=np.kron(np.array([[1,2],[2,1]]),np.ones((8,8),int)); c[7::8]=3; c[:,7::8]=3; c[0::8]=np.where(c[0::8]==3,3,0); a=c.copy(); a[0]=3; a[1]=0; return a,c
    if th==5:                                  # snow over blue ice
        d=[4,5,6,5,4,5,7,6,4,5,6,7,5,4,6,5]; a=Z(2); b=Z(2)
        for x in range(16): a[0:d[x],x]=0; a[d[x],x]=1; a[d[x]+1,x]=3 if x%4 in(1,2) else 2
        for t,P in((a,((10,3),(13,10))),(b,((2,11),(6,4),(10,12),(13,6)))):
            for y,x in P: t[y,x:x+3]=1; t[y+1,x+1:x+3]=3
        return a,b
    return BK.ground(th)
def iceblock():
    t=BK.frame(1)
    for k in range(4,9): t[k,12-k]=0; t[k,13-k]=0
    for k in range(9,12): t[k,20-k]=0
    return t
def pillar():
    t=Z(1)
    for x,v in enumerate((3,0,1,2,0,1,1,2,0,1,1,2,0,1,2,3)): t[:,x]=v
    return t
def block(th): return pillar() if th==6 else iceblock() if th==5 else BK.block({3:3,4:3,6:3}.get(th,th)) if th!=3 else crateblock()
def crateblock():                             # a shipping crate
    t=BK.frame(1); t[2:14,2:14]=1
    for x in(4,7,10): t[2:14,x]=2; t[2:14,x+1]=0
    t[2,2:14]=3; t[13,2:14]=3; return t
def plank(th,l=0,r=0):
    t=Z(); t[0]=3; t[1]=0; t[2:5]=1; t[5]=2; t[6]=3; t[7]=3
    if th in(0,3): t[3,2:6]=2; t[4,9:13]=2
    if th==1: t[2:5]=1; t[2,::4]=0; t[4,2::4]=2
    if th==2: t[1:6,7]=3; t[1:6,15]=3
    if th==5: t[1:3]=0; t[2,3:5]=1; t[2,10:13]=1; t[3]=1; t[4,::5]=0
    if th==6: t[2:4]=1; t[2,::4]=0; t[3,2::4]=2
    if th==4: t[3,3:5]=3; t[3,11:13]=3; t[2,3:5]=0; t[2,11:13]=0
    if l: t[0:8,0]=3
    if r: t[0:8,15]=3
    return t
def crumb():
    t=BK.CRUMB.copy(); t[:8]=np.where(BK.CRUMB[:8]==0,0,BK.CRUMB[:8]); t[0]=3; t[1:6,0]=3; t[1:6,15]=3; t[5]=[3,2,2,3,2,2,2,3,3,2,2,2,3,2,2,3]; t[6]=3; t[7]=[3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3]; t[8:]=0; return t
def spikes(l=0,r=0):                          # the lower half only, on the strip's colour
    t=Z()
    for k in(0,8):
        for y in range(8,14):
            h=(1,2,2,3,4,4)[y-8]
            for x in range(4-h,4+h): t[y,k+x]=3 if x in(4-h,3+h) else 1 if x<4 else 2
    t[14]=2; t[15]=3
    if l: t[14:,0]=3
    if r: t[14:,15]=3
    return t
def tufts(th):                                # plants and things that the cat walks behind
    A=BK.A; e='|                |\n'*8
    if th==0: return [A(e+'''|                |
|                |
|                |
|                |
|  .+.+.+.+.+.   |
| .............  |
| +++++++++++++  |
| #############  |'''),A(e+'''|                |
|                |
|                |
|       ###      |
|      #..+#     |
|      #.++#  ## |
|      #+++###   |
|       ###      |''')]
    if th==1:                                  # in the colours of the grass: 0 light, 1 the grass itself, 2 brown, 3 dark
        G=lambda t:(np.vstack([Z(0,8,16),np.array([[int(c) for c in r] for r in t.split()])]),0)
        return [G('''1111133331111111
1111300113111111
1113010111333111
1130111111301311
1131111131111311
1113331333333111
1111132231132111
1111132231132111'''),G('''1111111111111111
1101111111111111
1010111110111111
1101131101013111
3113131110131131
1331311313113311
1133313131133111
1113331113331111''')]
    if th==2: return [A(e+'''|    ########    |
|    #.....+#    |
|    ########    |
|     #..+#      |
|     #..+#      |
|     #..+#      |
|   ##########   |
|  #....+++++++# |'''),A(e+'''|  ############  |
| #............# |
| #.###.#.#.#.+# |
| ##+.+##.#.#.+# |
| ##.+.##.#.#.+# |
| #.###.#.#.#.+# |
| ############## |
|  ##        ##  |''')]
    if th==3: return [A(e+'''|     ######     |
|    #......#    |
|     ######     |
|      #.+#      |
|      #.+#      |
|    ###.+###    |
|    #......#    |
|    ########    |'''),A(e+'''|                |
|                |
|    ########    |
|   #........#   |
|  #++++++++++#  |
|  #..........#  |
|  #++++++++++#  |
|   ##########   |''')]
    if th==5: return [A(e+'''|                |
|      ....      |
|    ...+....    |
|   ..+..#+..#   |
|  #.##+.##.##   |
|  ##+##+#+##+#  |
|  #+##+##+##+#  |
|   ##########   |'''),A(e+'''|                |
|                |
|     ....       |
|   ........ ..  |
|  #...++.......#|
| #..#+++..++.#++|
| #++++#++++##+++|
|  ############# |''')]
    return [A(e+'''|                |
|                |
|                |
|       ##       |
|      #..#  ##  |
|     ##++###..# |
|       ##  #++# |
|       ##   ##  |'''),A(e+'''|                |
|                |
|                |
|                |
|    ####        |
|   #..++#  ###  |
|  #..+++###.+## |
|  ############# |''')]
