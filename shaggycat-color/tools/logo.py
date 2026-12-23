"""The SHAGGY CAT logo: heavy condensed slanted capitals, outlined, with a deep block shadow to the lower left."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=8                                          # drawn large, then reduced
# letters on a 10 wide, 20 high grid: (outer polygons, holes)
def rr(x0,y0,x1,y1,c): return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
L={'T':(9.6,[[(0,0),(9.6,0),(9.6,4.2),(6.9,4.2),(6.9,20),(2.7,20),(2.7,4.2),(0,4.2)]],[]),
 'S':(10,[[(3.2,0),(6.8,0),(10,3.2),(10,6.8),(6.1,6.8),(6.1,4.8),(5.5,3.8),(4.5,3.8),(3.9,4.8),(3.9,6.2),(4.6,7.4),(8.6,10.2),(10,12.6),(10,16.6),(6.8,20),(3.2,20),(0,16.8),(0,13),(3.9,13),(3.9,15.2),(4.5,16.2),(5.5,16.2),(6.1,15.2),(6.1,13.4),(5.4,12.2),(1.4,9.4),(0,7),(0,3.4)]],[]),
 'H':(10.2,[[(0,0),(4,0),(4,7.8),(6.2,7.8),(6.2,0),(10.2,0),(10.2,20),(6.2,20),(6.2,12),(4,12),(4,20),(0,20)]],[]),
 'G':(10,[[(3.2,0),(6.8,0),(10,3.4),(10,7),(6,7),(6,4.8),(5.4,3.8),(4.6,3.8),(4,4.8),(4,15.2),(4.6,16.2),(5.4,16.2),(6,15.2),(6,13),(5,13),(5,9.4),(10,9.4),(10,20),(7.4,20),(6.9,18.8),(5.6,20),(3.2,20),(0,16.6),(0,3.4)]],[]),
 'Y':(10.4,[[(0,0),(4.2,0),(5.2,6.4),(6.2,0),(10.4,0),(7.2,12),(7.2,20),(3.2,20),(3.2,12)]],[]),
 'C':(10,[[(3.2,0),(6.8,0),(10,3.4),(10,7.4),(6,7.4),(6,4.8),(5.4,3.8),(4.6,3.8),(4,4.8),(4,15.2),(4.6,16.2),(5.4,16.2),(6,15.2),(6,12.4),(10,12.4),(10,16.6),(6.8,20),(3.2,20),(0,16.6),(0,3.4)]],[]),
 'A':(11,[[(3,0),(8,0),(11,20),(7,20),(6.6,16.4),(4.4,16.4),(4,20),(0,20)]],[[(5.5,5),(6.3,12.6),(4.7,12.6)]])}
def word(s,h,gap=.9,slant=.2,wide=1.0):
    """mask of a word, h pixels high, already slanted"""
    k=h*S/20; w=sum(L[c][0]*wide+gap for c in s)-gap; W=int((w+20*slant+1)*k); im=Image.new('L',(W,h*S),0); d=ImageDraw.Draw(im); x=0
    f=lambda p:[((x+a*wide+(20-b)*slant)*k,b*k) for a,b in p]
    for c in s:
        a,o,i=L[c]
        for p in o: d.polygon(f(p),fill=255)
        for p in i: d.polygon(f(p),fill=0)
        x+=a*wide+gap
    im=im.resize((round(W/S),h),Image.BOX); return np.asarray(im)>118
def grow(m,n=1):
    e=m.copy()
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            if abs(i)+abs(j)<=n+(n>1): e|=np.roll(np.roll(m,i,0),j,1)
    return e
def stamp(img,s,x,y,h,depth=6,fill=0,edge=3,rim=None,**k):
    """letters at x,y; the shadow goes down and to the left; rim is a thin light line round everything"""
    m=np.zeros(img.shape,bool); w=word(s,h,**k); m[y:y+h,x:x+w.shape[1]]=w[:img.shape[0]-y,:img.shape[1]-x]
    o=grow(m,1); sh=o.copy()
    for i in range(1,depth+1): sh|=np.roll(np.roll(o,i,0),-int(round(i*.8)),1)
    if rim is not None: img[grow(sh,1)]=rim
    img[sh]=edge; img[m]=fill; return x+w.shape[1]
