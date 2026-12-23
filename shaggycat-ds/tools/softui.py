"""Logo and lower screens in the soft look."""
import soft,numpy as np
from soft import *
from PIL import Image
from PIL import ImageFont
import soft; soft.TONE=0.
FT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
class LG:
    def word(c,hh):
        """a fat round letter, hh high"""
        if c==" ": return np.zeros((hh,int(hh*.28)),bool)
        f=ImageFont.truetype(FT,int(hh*1.18)); x0,y0,x1,y1=f.getbbox(c); r=int(hh*.045); w,h=x1-x0,y1-y0; im=Image.new('L',(w+6*r,hh+6*r)); ImageDraw.Draw(im).text((3*r-x0,3*r-f.getbbox('H')[1]),c,font=f,fill=255); a=np.asarray(im)>127; d=edt(~a); a=d<=r*1.6; a=edt(a)>r*.6; a=a[2*r:-2*r+1]; x=np.where(a.any(0))[0]; return a[:,x[0]:x[-1]+1]
def logo(small,big=('SHAGGY','CAT'),w=256,h=128):
    p=Pic(w,h); cs=['e82028','f88808','f8c800','28b030','1878e8','8838d0']; M=[]
    def word(s,x,y,hh,**k):
        x*=Z
        for i,c in enumerate(s):
            q=LG.word(c,hh*Z,**k); m=np.zeros_like(p.a,bool); yy=int((y+(2.5 if i%2 else 0)*(hh>20))*Z); q=q[:m.shape[0]-yy]; x0=int(x); q=q[:,:m.shape[1]-x0]; m[yy:yy+q.shape[0],x0:x0+q.shape[1]]=q; M.append((m,c,i)); x+=q.shape[1]+hh*Z*.045
        return x
    W=lambda s,hh,**k:sum(LG.word(c,hh*Z,**k).shape[1]+hh*Z*.045 for c in s)/Z
    q=40
    while max(W(b,q) for b in big)>240: q-=1
    H=40 if q>=40 else q+0; ws=W(big[0],q); wc=W(big[1],q+4); word(small,(w-ws)/2+4,3,20); word(big[0],(w-ws)/2,28,q); n0=len(M); word(big[1],(w-wc)/2,28+q+7,q+4)
    A=np.zeros_like(p.a,bool)
    for m,_,_ in M: A|=m
    d=edt(~A)/Z; o=d<3.4; sh=np.zeros_like(o); 
    for k in range(1,5*Z): sh[k:]|=o[:-k]
    p.fill(sh,'101848','080c30'); p.fill(o,'2848a8','182c78',rim=.35); p.fill(d<1.5,'ffffff'); 
    M=[t for t in M if t[0].any()]
    for m,c,i in M:                                      # polished gold: bright above, a dark line across the middle, warm below
        ys=np.where(m.any(1))[0]; a,b=ys[0]/Z,(ys[-1]+1)/Z; k=a+(b-a)*.52; e=edt(m)/Z; p.fill(m,'6c3404'); f=e>.75
        p.fill(f&(p.Y<k),'fff6b0','ffc818',a,k); p.fill(f&(p.Y>=k),'e08c08','ffdc48',k,b); f2=f&(e<1.9)
        p.fill(f2&(p.Y<k),'fffce0','ffe470',a,k); p.fill(f2&(p.Y>=k),'ffc020','b86408',k,b)
    return p.done()
def card(p,x0,y0,x1,y1,c,r=9):
    c=C(c); p.fill(p.rect(x0,y0+3,x1,y1+3,r),deep(c)*.7); p.fill(p.rect(x0,y0,x1,y1,r),deep(c)); p.fill(p.rect(x0+1.2,y0+1.2,x1-1.2,y1-1.6,r-1),lite(lite(c)),lite(c)); p.fill(p.rect(x0+3,y0+3,x1-3,y1-3.2,r-2.6),lite(c)*.55+c*.45,c)
def paper(a,b):
    p=Pic(256,192); a,b=C(a),C(b); p.fill(np.ones_like(p.a,bool),a,b)
    for j in range(7):
        for i in range(8):
            x,y=i*32+16*(j%2)+8,j*32+8; m=p.oval(x,y+3,5.5,4.5)
            for u,v in((-6,-2),(-2.3,-5.5),(2.3,-5.5),(6,-2)): m|=p.oval(x+u,y+v,1.9,2.5)
            p.fill(m,a+(255-a)*.28,b+(255-b)*.28)
    return p
COL=[('f8a050','d06030','d83840'),('78d050','309c40','2878e0'),('a868d0','6c3ca4','e87830'),('50b4f8','1c70d0','e89830'),('7870c0','443c8c','389c68'),('88c0fc','4484dc','7050d0')]
def game(t):
    a,b,c=COL[t]; p=paper(a,b); card(p,8,5,248,48,c,12); p.fill(p.rect(16,29,240,41,6),C(c)*.72); p.fill(p.rect(18,31,238,39,4),'fffdf4','fff4dc'); card(p,8,57,120,118,'fff4dc',12); card(p,136,57,248,184,c,16); p.fill(p.oval(192,113,42,42),C(c)*.76); p.fill(p.oval(192,113,39,39),'ffffff'); p.fill(p.oval(192,113,36,36),'fff8e4','fce8c4'); card(p,8,127,120,184,'fff4dc',12); return p.done()[0]
def title(): p=paper('58a8f8','2060d0'); card(p,20,56,236,134,'fff4dc',18); return p.done()[0]
def map_(): p=paper('50c0f0','2078d0'); card(p,8,5,248,42,'f09820',14); card(p,8,50,248,144,'fff4dc',16); card(p,8,153,248,184,'3858d0',14); return p.done()[0]
