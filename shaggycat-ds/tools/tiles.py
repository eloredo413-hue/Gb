"""Flat tiles for New Shaggy Cat: boxes, crates, spikes and springs, and the edges of the ground. Painted eight times larger and reduced."""
import numpy as np
from PIL import Image,ImageDraw
import soft
from sprites import a3i5
Z=8
H=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
class T:
    def __init__(s,w,h): s.w,s.h=w,h; s.i=Image.new('RGBA',(w*Z,h*Z),(0,0,0,0)); s.d=ImageDraw.Draw(s.i)
    def r(s,a,b,c,d,col,q=0): s.d.rounded_rectangle([round(a*Z),round(b*Z),round(c*Z)-1,round(d*Z)-1],q*Z,H(col))
    def o(s,x,y,a,b,col): s.d.ellipse([(x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z],H(col))
    def p(s,P,col): s.d.polygon([(x*Z,y*Z) for x,y in P],H(col))
    def l(s,P,w,col): s.d.line([(x*Z,y*Z) for x,y in P],H(col),round(w*Z),'curve'); [s.o(x,y,w/2,w/2,col) for x,y in(P[0],P[-1])]
    def grad(s,a,b,c,d,top,bot):
        for y in range(round(b*Z),round(d*Z)): t=(y/Z-b)/(d-b); s.d.rectangle([a*Z,y,c*Z-1,y],tuple(round(p+(q-p)*t) for p,q in zip(H(top),H(bot))))
    def out(s):
        q=np.asarray(s.i,float).reshape(s.h,Z,s.w,Z,4); a=q[...,3:]/255; A=a.mean((1,3)); return np.concatenate([(q[...,:3]*a).mean((1,3))/np.maximum(A,1e-3)/255,A],-1)
def box(glint=None,used=False):
    t=T(16,16); ink,lo,a,b,hi,wh=('6c3000','c87008','ffd038','f0a010','fff0a0','fffce0') if not used else ('38241c','6c4c38','a88064','8c6850','c8a488','dcc0a4')
    t.r(0,0,16,16,ink,2.2); t.r(1,1,15,15,lo,1.4); t.r(1,1,14.2,14.2,hi,1.4); t.grad(2,2,14,14,a,b); t.r(2.1,1.2,9,1.9,wh,.3)
    for x in(3.1,12.9):
        for y in(3.1,12.9): t.o(x,y,.62,.62,ink if used else 'a85808'); t.o(x-.2,y-.2,.30,.30,hi)
    def paw(dx,dy,g,c):
        t.o(8+dx,10+dy,2.55+g,2.05+g,c)
        for x,y in((4.6,7.6),(6.7,5.4),(9.3,5.4),(11.4,7.6)): t.o(x+dx,y+dy,.95+g,1.2+g,c)
    if used: paw(0,0,0,'6c4c38'); paw(.35,.4,-.35,'7c5c46')
    else: paw(.1,.3,.75,'a04c08'); paw(0,0,0,'ffffff'); t.o(8.2,11,1.9,.8,'ffe0a0')
    if glint is not None:
        k=Image.new('L',t.i.size,0); x=-5+glint*8; ImageDraw.Draw(k).polygon([(p*Z,q*Z) for p,q in((x+5,1),(x+9,1),(x+4,15),(x,15))],150); m=np.asarray(t.i).copy(); v=np.asarray(k)[...,None]/255.*(m[...,3:]>0); yy,xx=np.mgrid[0:16*Z,0:16*Z]/Z; v=v*((xx>1)&(xx<15)&(yy>1)&(yy<15))[...,None]; m[...,:3]=m[...,:3]*(1-v)+255*v; t.i=Image.fromarray(m)
    return t.out()
def crate():
    t=T(16,16); ink,lo,a,hi='4c2410','a06028','d89048','f8c880'; t.r(0,0,16,16,ink,1.2)
    for i in range(3): x=3+i*3.4; t.grad(x,3,x+3.1,13,'c07c3c','a86430'); t.r(x,3,x+.6,13,'d89850')
    t.l([(3.6,12.4),(12.4,3.6)],3.7,ink); t.l([(3.4,12.6),(12.6,3.4)],2.4,a); t.l([(3.0,12.3),(12.3,3.0)],.7,hi)
    for q in((1,1,15,3.6),(1,12.4,15,15)): t.r(*q,a,.5); t.r(q[0],q[1],q[2],q[1]+.8,hi,.3); t.r(q[0],q[3]-.6,q[2],q[3],lo,.2)
    for q in((1,3.6,3.6,12.4),(12.4,3.6,15,12.4)): t.r(*q,a); t.r(q[0],q[1],q[0]+.7,q[3],hi); t.r(q[2]-.6,q[1],q[2],q[3],lo)
    t.r(3.6,3.6,12.4,4.1,ink); 
    for x in(2.4,13.6):
        for y in(2.4,13.6): t.o(x,y,.72,.72,ink); t.o(x-.15,y-.15,.38,.38,'f0f0f8')
    return t.out()
def spikes():
    t=T(16,16)
    for i in range(3): x=2.7+i*5.3; t.p([(x-2.75,16),(x,1),(x+2.75,16)],'283048'); t.p([(x-1.9,16),(x,4.4),(x+1.9,16)],'98a8c8'); t.p([(x-1.9,16),(x,4.4),(x-.1,16)],'f4f8ff'); t.p([(x+.7,16),(x+.2,7),(x+1.9,16)],'6878a0')
    t.r(0,14.2,16,16,'283048'); t.r(.6,14.9,15.4,15.6,'7888b0'); return t.out()
def plank(w,cr=False):
    t=T(w,8); t.r(0,0,w,8,'4c2410',1.6); t.r(.9,.9,w-.9,7,'a86830',1); t.r(.9,.9,w-.9,5.6,'e0a050' if not cr else 'c89060',1); t.r(1.5,1,w-1.5,1.9,'ffd890' if not cr else 'e8c090',.4)
    for x in range(8,w,16) if w>16 else (): t.r(x-.3,1,x+.3,7,'7c4418')
    for x in(2.6,w-2.6): t.o(x,3.8,.7,.7,'4c2410'); t.o(x-.15,3.65,.35,.35,'fff0d0')
    if cr: t.l([(6.2,1),(7.4,3),(6.4,4.6),(7.8,7)],.7,'4c2410'); t.l([(10.8,7),(10,5),(11.2,3.2)],.6,'4c2410')
    return t.out()
def spring():
    t=T(16,16); t.l([(4,13),(12,11),(4,8.6),(12,6.4),(5,4.6)],2.6,'283048'); t.l([(4,13),(12,11),(4,8.6),(12,6.4),(5,4.6)],1.3,'d0dcf0')
    t.r(1.5,12.4,14.5,16,'4c1420',1.2); t.r(2.3,13.2,13.7,15.2,'d04040',.7); t.r(.5,1,15.5,5.4,'4c1420',2); t.r(1.4,1.8,14.6,4.6,'e84848',1.3); t.r(2.6,2.0,13.4,2.9,'ff9c90',.4); return t.out()
def sheet():
    S=np.zeros((64,64,4)); P=lambda x,y,q:S.__setitem__((slice(y,y+q.shape[0]),slice(x,x+q.shape[1])),q)
    P(0,0,box()); [P(16*(i+1),0,box(i)) for i in range(3)]; P(0,16,box(used=True)); P(16,16,crate()); P(32,16,spikes()); P(48,16,spring()); P(0,32,plank(16,True)); P(16,32,plank(32)); return S
def edges(t):
    """shade along the left, right, lower and upper side of the ground, 64 x 16"""
    S=np.zeros((16,64,4)); ink=soft.deep(soft.C(soft.FILL[t][1]))/255*.5; al=[1,.50,.34,.20,.09]
    for k in range(4):
        for d,a in enumerate(al): S[(slice(0,16),k*16+(d if k==0 else 15-d)) if k<2 else ((15-d if k==2 else d),slice(k*16,k*16+16))]=np.append(ink,a if k<3 or not d else 0)
    return S
def ends(t,G):
    """the last piece of the top layer, its corner round: at the left, at the right, on both sides; for each of four places. 64 x 48 -> colours, solid"""
    lip=np.asarray(G[1],float); ink=soft.deep(soft.C(soft.FILL[t][1]))*.5; C=np.zeros((64,64,3)); M=np.zeros((64,64),bool); r=5.
    for k in range(3):
        for y in range(16):
            for x in range(64):
                q=x%16; d=[q+.5 if k!=1 else 99,15.5-q if k!=0 else 99]; e=99; out=False
                for v in d:
                    w=v
                    if v<r and y+.5<r: w=r-np.hypot(r-v,r-y-.5); out|=w<0
                    e=min(e,w)
                c=lip[y,x]; a=1 if e<1.05 else .42 if e<2 else .24 if e<3 else .10 if e<4 else 0; C[k*16+y,x]=c*(1-a)+ink*a; M[k*16+y,x]=not out
    return C,M
WAVE={1:('d8f6ff','68c8ff','2088e8','1458b8'),3:('d8f6ff','58c0f8','1880e0','1050b0'),4:('ecffc8','90dc70','3c9850','1c5c40'),5:('ffffff','a8e4ff','58acec','3078c0')}
def water(t):
    """64 x 64, goes on at both sides: foam, a pale edge, then deeper and deeper with bands of light"""
    foam,pale,mid,deep_=[np.array(H(c))/255. for c in WAVE[t]]; n=4; y,x=(np.mgrid[0:64*n,0:64*n]+.5)/n; w=2*np.pi/64
    s=5+1.7*np.sin(x*w*2)+.9*np.sin(x*w*3+1.); d=y-s; g=np.clip(d/34,0,1)[...,None]; c=np.where(g<.4,pale+(mid-pale)*(g/.4),mid+(deep_-mid)*(g-.4)/.6); a=.74+.16*g[...,0]
    for k,(v,m,ph,th) in enumerate(((13,2,0,1.0),(22,3,2,.9),(33,2,4,.8))): b=np.abs(y-s*.3-v-1.6*np.sin(x*w*m+ph))<th*np.clip(np.sin(x*w*(k+1)+ph)*1.4,0,1); c=np.where(b[...,None],c+(foam-c)*.42,c)
    c=np.where((d<3.2)[...,None],pale+(foam-pale)*.35,c); a=np.where(d<3.2,.86,a); c=np.where((d<1.5)[...,None],foam,c); a=np.where(d<1.5,1,a); a=np.where(d<-.4,0,a)
    A=a.reshape(64,n,64,n).mean((1,3)); C=(c*a[...,None]).reshape(64,n,64,n,3).mean((1,3))/np.maximum(A,1e-3)[...,None]; return np.concatenate([C,A[...,None]],-1)
if __name__=='__main__':
    import pickle; G=pickle.load(open('../build/paint.pkl','rb'))[2]; W=Image.new('RGB',(64*3+8,64*2+8),(120,200,250)); A=[sheet()]+[np.concatenate([ends(t,G[t])[0]/255,ends(t,G[t])[1][...,None]],-1) for t in range(6)]; 
    for i,s in enumerate(A): m=Image.fromarray(np.uint8(np.clip(s,0,1)*255)); W.paste(m,((0,0) if i==0 else (68+(i-1)%2*66,(i-1)//2*34)),m)
    W.resize((W.width*6,W.height*6),0).save('/tmp/claude-0/s/341932493820/scratchpad/x.png')
