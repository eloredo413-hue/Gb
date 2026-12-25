"""The Rat King: 48 x 48, drawn as a left half that is mirrored, so that he and his cape are even. Colours 0 none, 1 light, 2 middle, 3 dark.
Which set of colours a tile gets: the outer columns are cape (red), the crown between the ears is gold, all the rest is fur."""
import numpy as np
from PIL import Image,ImageDraw
POSES=['stand','step','jump','throw','hurt']
def half(p,arm=False):
    im=Image.new('L',(24,48),0); d=ImageDraw.Draw(im); q=1 if p=='step' else 0; arm=arm or p in('jump','hurt'); y=q
    # cape: from the shoulders outwards, with a white hem; it flies up when he jumps
    if p=='jump': d.polygon([(7,30),(3,28),(0,31),(0,42),(2,44),(4,42),(7,44)],fill=2); d.line([(7,30),(3,28),(0,31),(0,43),(2,45),(4,43),(7,45)],fill=3); d.line([(0,40),(2,42),(4,40),(7,42)],fill=1); d.line([(0,41),(2,43),(4,41),(7,43)],fill=1); d.line([(4,32),(3,38)],fill=3); d.line((2,32,1,37),fill=1)
    else: d.polygon([(7,29),(4,31),(1,37),(0,43),(0,47),(7,47)],fill=2); d.line([(7,29),(4,31),(1,37),(0,43),(0,47),(7,47)],fill=3); d.rectangle((1,43,7,46),fill=1); d.point([(2,44),(5,45)],fill=3); d.line([(5,34),(4,42)],fill=3); d.line([(3,35),(2,41)],fill=1)
    # feet
    if p=='jump': d.ellipse((12,41,20,46),fill=1,outline=3); d.line((14,46,18,46),fill=3)
    else: d.rounded_rectangle((10-q,43,20-q,47),2,fill=1,outline=3); d.line((13-q,45,13-q,46),fill=3); d.line((16-q,45,16-q,46),fill=3)
    # body with a round light belly
    d.ellipse((8,29+y,39,46),fill=2,outline=3); d.ellipse((14,34+y,33,45),fill=1); d.line((23,41+y,23,42+y),fill=2)
    # arm
    if arm: d.polygon([(13,34),(8,27),(9,23),(12,24),(16,31)],fill=2,outline=3); d.ellipse((8,19,13,24),fill=1,outline=3)
    else: d.polygon([(12,32+y),(8,34+y),(8,39+y),(13,40+y),(16,35+y)],fill=2); d.line([(14,33+y),(15,37+y),(13,40+y)],fill=3); d.ellipse((9,37+y,14,42+y),fill=1,outline=3); d.line((11,40+y,11,41+y),fill=3)
    # collar of white fur
    d.polygon([(8,30+y),(16,30+y),(24,30+y),(24,37+y),(16,36+y),(8,33+y)],fill=1); d.line([(8,34+y),(16,37+y),(24,38+y)],fill=3); d.line((8,29+y,12,29+y),fill=3); d.point([(10,31+y),(13,34+y),(17,33+y),(20,36+y)],fill=3)
    # ear
    d.ellipse((7,7+y,19,19+y),fill=2,outline=3); d.ellipse((10,10+y,16,17+y),fill=1); d.line((9,12+y,11,9+y),fill=1)
    # head: a rat's, narrow, with a long snout that hangs over the collar
    d.polygon([(24,14+y),(15,16+y),(12,20+y),(13,25+y),(17,30+y),(24,32+y)],fill=2); d.line([(24,14+y),(15,16+y),(12,20+y),(13,25+y),(17,30+y),(20,32+y)],fill=3)
    d.polygon([(24,21+y),(20,23+y),(17,27+y),(18,31+y),(21,33+y),(24,33+y)],fill=1); d.line([(18,31+y),(21,33+y),(24,33+y)],fill=3)
    # whiskers
    d.line((16,28+y,9,26+y),fill=3); d.line((17,30+y,10,31+y),fill=3); d.point([(19,28+y),(20,30+y)],fill=3)
    # eye
    if p=='hurt': d.line((14,19,18,21),fill=3); d.line((14,23,18,21),fill=3)
    else: d.rectangle((14,19+y,19,23+y),fill=1); d.line([(13,17+y),(20,21+y)],fill=3); d.line([(13,18+y),(20,22+y)],fill=3); d.line((14,24+y,18,24+y),fill=3); d.line((13,19+y,13,23+y),fill=3); d.point((19,23+y),fill=3)
    # nose, and two big teeth
    d.rectangle((21,23+y,24,26+y),fill=3); d.rectangle((22,24+y,22,24+y),fill=1); d.line((23,27+y,23,29+y),fill=3); d.line((20,30+y,23,29+y),fill=3)
    if p in('hurt','jump'): d.rectangle((20,30+y,24,34+y),fill=3); d.rectangle((21,30+y,22,32+y),fill=1)
    else: d.rectangle((20,31+y,24,35+y),fill=3); d.rectangle((21,31+y,22,34+y),fill=1)
    a=np.asarray(im).astype(int).copy()
    # crown: gold, only in the tile between the ears
    k=ImageDraw.Draw(z:=Image.new('L',(24,48),0)); k.polygon([(16,4+y),(20,9+y),(23,2+y),(24,2+y),(24,15+y),(17,15+y)],fill=2); k.line([(16,4+y),(20,9+y),(23,2+y)],fill=3); k.line([(16,4+y),(17,15+y),(24,15+y)],fill=3); k.line((18,13+y,24,13+y),fill=1); k.rectangle((22,9+y,24,11+y),fill=1); k.line((17,7+y,18,11+y),fill=1); k.line((23,5+y,23,7+y),fill=1); k.point((23,1+y),fill=3); k.point((16,3+y),fill=3)
    a[:16,16:]=np.asarray(z)[:16,16:]
    return a
def pose(p):
    h=half(p); a=np.hstack([h,h[:,::-1]])
    if p=='throw': a[:,:24]=half('stand',True)      # one arm high above his head
    if p!='hurt':                             # he looks to the left; the picture is turned when he faces the other way
        y=1 if p=='step' else 0
        for x in(15,30): a[22+y:24+y,x:x+2]=3; a[21+y,x]=3
    return a
def pal(c,r): return 'R' if c in(0,5) else 'G' if r==0 and c in(2,3) else 'K'
COL=dict(K=[(255,236,208),(156,112,168),(48,24,64)],R=[(255,248,240),(232,72,72),(72,24,48)],G=[(255,255,216),(255,200,56),(136,72,24)])
if __name__=='__main__':
    import sys
    W=Image.new('RGB',(5*300,300),(200,160,180))
    for i,p in enumerate(POSES):
        a=pose(p); im=np.zeros((48,48,3),np.uint8); im[:]=(200,160,180)
        for y in range(48):
            for x in range(48):
                if a[y,x]: im[y,x]=COL[pal(x//8,y//16)][a[y,x]-1]
        W.paste(Image.fromarray(im).resize((288,288),0),(i*300+6,6))
    W.save(sys.argv[1])
