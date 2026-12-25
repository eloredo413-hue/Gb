"""The hall of the Rat King, 160 x 96 behind the fight. It stands still, so every tile may be its own."""
import numpy as np
from PIL import Image,ImageDraw
LW,W,DW,NV=(136,208,192),(96,176,168),(56,128,136),(24,40,72)
GO,GL,GB=(248,192,56),(255,240,176),(144,72,24); R1,R2,R3=(248,104,96),(208,40,72),(112,16,56); NS,MO=(40,64,144),(255,248,200)
PALS=[(W,DW,LW,NV),(W,GO,GL,NV),(GL,GO,R2,R3),(R1,R2,R3,GO),(W,R2,R3,GO)]      # wall; gold before the wall; the seat; curtain; the curtain's edge. In the order of the machine's palettes 2-6
def draw():
    im=Image.new('RGB',(160,96),W); d=ImageDraw.Draw(im)
    for x in range(0,160,16):                 # wallpaper: stripes with a little crown in each
        d.line((x,16,x,95),fill=DW); d.line((x+1,16,x+1,95),fill=LW)
        for y in range(26+(x//16%2)*12,84,24): d.point([(x+6,y),(x+9,y),(x+12,y)],fill=LW); d.line((x+6,y+1,x+12,y+1),fill=LW); d.line((x+7,y+2,x+11,y+2),fill=DW)
    d.rectangle((0,80,160,95),fill=W); d.line((0,79,160,79),fill=NV); d.line((0,80,160,80),fill=LW)            # panels below
    for x in range(2,160,16): d.rectangle((x+1,84,x+12,93),fill=W,outline=DW); d.line((x+2,94,x+13,94),fill=LW); d.line((x+13,85,x+13,94),fill=LW)
    # the throne, on two steps
    d.rectangle((48,90,111,96),fill=GO,outline=NV); d.line((49,91,110,91),fill=GL); d.rectangle((56,84,103,90),fill=GO,outline=NV); d.line((57,85,102,85),fill=GL)
    d.rounded_rectangle((63,28,96,84),4,fill=GO,outline=NV); d.rounded_rectangle((64,29,95,83),3,outline=GL); d.rounded_rectangle((68,34,91,62),3,fill=R2,outline=R3)
    for y in range(39,60,7):
        for x in range(73 if y//7%2 else 77,88,8): d.point([(x,y),(x+1,y),(x,y+1),(x+1,y+1)],fill=GL)
    d.rounded_rectangle((66,62,93,71),2,fill=R2,outline=R3); d.line((69,64,90,64),fill=GO); d.rectangle((68,72,91,83),fill=GO); d.line((68,72,91,72),fill=R3)
    for x in(72,80,88): d.line((x-1,75,x-1,81),fill=GL); d.line((x,75,x,81),fill=R3)
    for x in(56,95): d.rounded_rectangle((x,54,x+8,60),2,fill=GO,outline=NV); d.line((x+2,56,x+6,56),fill=GL); d.rectangle((x+1,60,x+7,84),fill=GO,outline=NV); d.line((x+3,62,x+3,82),fill=GL)
    for x in(63,96): d.ellipse((x-4,24,x+4,32),fill=GO,outline=NV); d.point((x-1,27),fill=GL)
    d.polygon([(70,29),(68,17),(74,22),(79,13),(80,13),(85,22),(91,17),(89,29)],fill=GO,outline=NV); d.line((71,26,88,26),fill=GL); d.rectangle((78,20,81,23),fill=GL)
    a=np.asarray(im).copy()
    # curtains at both sides, each gathered by a gold cord
    c=np.full((96,32),-1)
    for y in range(96):
        w=30-(16*np.sin(np.pi*min(y,58)/58/2)**2 if y<58 else 16-(y-58)*.2)
        for x in range(int(w)+1): u=(x/w*5)%1; c[y,x]=3 if x>=int(w) else 2 if u<.22 else 0 if .5<u<.72 else 1
    c[55:60,:16]=np.where(c[55:60,:16]>=0,4,-1); C=np.array([R1,R2,R3,R3,GO],np.uint8)
    for s in(0,1):
        q=a[:,16:48] if not s else a[:,112:144][:,::-1]; q[c>=0]=C[c[c>=0]]
    for x in range(160):                      # the valance, with a gold hem
        k=x%16; h=10+int(round(5*np.sin(np.pi*(k+.5)/16))); a[:h,x]=R2; a[:8,x]=R3 if k in(0,15) else R1 if k in(5,6,10) else R2; a[8:h,x]=R3 if k in(0,15) else R2; a[h-2:h,x]=GO; a[h,x]=R3
    a[0:2]=R3; a[2]=GO
    return a
def windows(a):                               # a tall window with the moon on each side of the throne would have to share its tiles; candles stand there instead
    im=Image.fromarray(a); d=ImageDraw.Draw(im)
    for X in(51,108):
        d.rectangle((X-1,56,X,88),fill=GO); d.line((X+1,56,X+1,88),fill=NV); d.rectangle((X-4,88,X+4,90),fill=GO,outline=NV); d.line((X-5,54,X+5,54),fill=GO); d.line((X-5,55,X+5,55),fill=NV)
        for x in(X-5,X,X+5): d.rectangle((x-1,47,x+1,53),fill=GL); d.line((x+1,47,x+1,53),fill=GO); d.point([(x,45),(x,44)],fill=GO); d.point((x,46),fill=NV)
    return np.asarray(im)
def make():
    """-> tiles, map of 20 x 12, attributes (palette 2-6, bit 5 and 6 mirror)"""
    A=windows(draw()).astype(float); P=np.array(PALS,float); T=A.reshape(12,8,20,8,3).swapaxes(1,2).reshape(240,64,3)
    e=((T[:,None,:,None]-P[None,:,None])**2*np.array([.75,.9,.65])).sum(-1); a=e.min(-1).sum(-1).argmin(1); I=e[np.arange(240),a].argmin(-1).reshape(240,8,8)
    bad=[(k%20,k//20) for k in range(240) if e[k,a[k]].min(-1).sum()>0]; tl=[]; mp=[]; at=[]
    for t,p in zip(I,a):
        for f in range(4):
            q=t[:,::-1] if f&1 else t; q=q[::-1] if f&2 else q; k=q.tobytes()
            if k in tl: mp.append(tl.index(k)); at.append(p+2|f<<5); break
        else: tl.append(t.tobytes()); mp.append(len(tl)-1); at.append(p+2)
    img=P[a[:,None,None],I].reshape(12,20,8,8,3).swapaxes(1,2).reshape(96,160,3).astype(np.uint8)
    return [np.frombuffer(t,int).reshape(8,8) for t in tl],mp,at,img,bad
if __name__=='__main__':
    import sys
    t,m,a,i,b=make(); print(len(t),'tiles; with a colour too many:',len(b),b); o=Image.new('RGB',(970,290)); o.paste(Image.fromarray(windows(draw()).astype(np.uint8)).resize((480,288),0),(0,0)); o.paste(Image.fromarray(i).resize((480,288),0),(486,0)); o.save(sys.argv[1])
