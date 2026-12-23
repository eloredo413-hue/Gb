"""Surfaces of Shaggy Cat 3D in the soft look: 64 x 64 dots for 4 x 4 blocks unless noted. all of them repeat."""
import numpy as np
from soft import *
import soft
def P_(w=64,h=64,c='ffffff',b=None): p=Pic(w,h); p.fill(np.ones_like(p.a,bool),c,b); return p
def specks(p,c,n,s,seed,al=.6,a=1.,b=.7):
    r=np.random.RandomState(seed)
    for _ in range(n): x,y,q=r.rand()*p.w,r.rand()*p.h,s*(.6+.8*r.rand()); p.fill(both(p,lambda d:p.oval(x,y+d,q*a,q*b)),c,al=al)
def tiles(c,d,w,h,off,r=2.,rim=.3,seed=1,j=8):
    p=P_(64,64,deep(C(d))); R=np.random.RandomState(seed)
    for y in range(0,64,h):
        for x in range(-w,64,w): k=R.rand()*j-j/2; slab(p,x+(y//h%2)*off,y,x+(y//h%2)*off+w,y+h,C(c)*.6+C(d)*.4+k,r,min(w,h)/9+.5,x//w*3+y//h,.22 if w>16 else .12)
    return p
def make():
    import soft; soft.TONE=.85
    M={}; o=lambda n,p:M.__setitem__(n,np.clip(p.done()[0],0,255))
    p=P_(64,64,'f4dca4'); specks(p,'fcecc0',16,4,1); specks(p,'e4c488',14,2.4,2,.6); specks(p,'fff8e0',9,1.1,3,.9); o('path',p)
    p=P_(64,64,'fce8b8'); specks(p,'fff4d4',14,6,4,.6,1.6,.5); specks(p,'f0d49c',12,5,5,.45,1.7,.4); o('sand',p)
    p=P_(64,64,'94dc78'); specks(p,'a8e88c',16,5,6,.7); specks(p,'80cc6c',14,3.4,7,.55); specks(p,'c4f4a4',10,1.1,8,.9); o('grass',p)
    p=P_(64,64,'fafdff'); specks(p,'ffffff',12,6,9,.9); specks(p,'e4eefc',12,4.4,10,.6); o('snow',p)
    o('stone',tiles('d0d0dc','b8b8cc',16,16,8,4)); o('cobble',tiles('e4d0b8','ccb498',16,16,8,5)); o('blocks',tiles('b4a8cc','9c90b8',32,16,16,2.5)); o('cave',tiles('a0a0c8','8888b4',32,16,16,4,.35)); o('kitchen',tiles('fff8ec','f0e4d4',32,32,0,1.5,.2)); o('ice',tiles('d4f0ff','a8d8f8',32,32,16,3,.6)); o('bricks',tiles('f0b0a0','dc9488',16,8,8,1.4)); o('roofr',tiles('f49484','e07468',16,16,8,5.5,.35)); o('roofb',tiles('90b8ec','7098d8',16,16,8,5.5,.35)); o('roofg',tiles('98d0b4','78b498',16,16,8,5.5,.35)); o('metal',tiles('c0c8d8','a4acc4',32,32,0,2.5,.3))
    p=P_(64,64,'e4b884'); [slab(p,-2,y,66,y+16,C('e4b478')+k*2,1.2,1.5,y,.25) for y,k in((0,4),(16,-5),(32,3),(48,-2))]; [p.fill(p.rect(x,y+1,x+1.2,y+15),C('b88858'),al=.8) for x,y in((20,0),(52,16),(8,32),(38,48))]; o('floor',p)
    p=P_(64,64,'d8a070'); [slab(p,x,-3,x+16,68,C('d49c64')+k*2,1.2,1.5,x,.3) for x,k in((0,3),(16,-4),(32,5),(48,-3))]; o('wood',p)
    p=P_(64,64,'fff4e4','fcecd8'); specks(p,'fffaf0',10,6,11,.6); specks(p,'f4e0c8',8,4,12,.35); o('plaster',p)
    p=P_(64,64,'e8e4f0','e0dcec'); specks(p,'f0ecf8',10,6,11,.6); specks(p,'d4cce4',8,4,12,.35); o('plasterv',p)
    p=P_(64,64,'ffecd0'); [p.fill(p.rect(x,-9,x+16,73),'ffe2c4') for x in(0,32)]; [p.fill(p.oval(x+8,y,2.6,3.6)|p.oval(x+8,y-4,1.4,1.8),'ffc4b4',al=.8) for x,y in((0,16),(16,48),(32,16),(48,48))]; o('paper',p)
    p=P_(64,64,'f8dcbc'); [p.fill(p.rect(x+3,8,x+29,56,3),'fce8cc','f0ccA4',rim=.35,dark=.2,soft=1.2) for x in(0,32)]; p.fill(p.rect(-9,0,73,4),'fff6e8'); p.fill(p.rect(-9,59,73,64),'e4b890'); o('panel',p)
    def window(wall,lit,p): 
        p.fill(p.rect(14,10,50,56,5),'ffffff','ece4e0',rim=.1,dark=.18); q=p.rect(18,14,46,52,3); p.fill(q,lit[0],lit[1]); p.fill(q&(((p.X+p.Y)%64>20)&((p.X+p.Y)%64<30)),'ffffff',al=.3); p.fill(p.rect(31,14,33,52),'ffffff'); p.fill(p.rect(18,31,46,33),'ffffff'); p.fill(p.rect(10,54,54,59,2),'ffffff','e0d4d0',rim=.2,dark=.15); return p
    o('win',window(0,('8cd0fc','d4f0ff'),P_(64,64,'fff4e4','fcecd8'))); o('winv',window(0,('ffc85c','ffe8a0'),P_(64,64,'e4c0d0','d8b0c8'))); o('wins',window(0,('8cd0fc','d4f0ff'),P_(64,64,'ecd0b0','e0c0a0'))); o('wallv',P_(64,64,'e4c0d0','d8b0c8'))
    p=P_(64,64,'fff4e4','fcecd8'); p.fill(p.rect(12,6,52,73,8),'ffffff','ece4e0'); p.fill(p.rect(16,10,48,73,6),'7cb8f0','5c98dc',rim=.3,dark=.15); p.fill(p.rect(21,16,43,34,4),'d8f0ff','ffffff'); p.fill(p.rect(25,46,39,64,5),'a8d4fc','90c0f4',rim=.3); p.fill(p.oval(44,40,2,2),'ffe080',rim=.5); o('door',p)
    r=np.random.RandomState(3); p=P_(64,64,'a8785c'); 
    for y in(0,32):
        x=1
        while x<62: w=min(63-x,r.randint(4,9)); h=r.randint(20,29); c=['f49890','94c0f4','a8dc9c','fcd888','c8a8e8','f8b888','8cd4cc'][r.randint(7)]; p.fill(p.rect(x,y+31-h,x+w-.6,y+31,1),c,C(c)*.92,rim=.3,dark=.2,soft=.9); p.fill(p.rect(x+.8,y+31-h+4,x+w-1.4,y+31-h+6),'ffffff',al=.6); x+=w
        p.fill(p.rect(-9,y+30.6,73,y+33),'e4b48c')
    p.fill(p.rect(-9,-2,73,1),'e4b48c'); o('books',p)
    for n,c,d in(('clothb','a4c0f4','8cacec'),('clothr','f8a8a4','f09490'),('clothg','b0e0b4','98d0a4')):
        p=P_(64,64,c); [p.fill(both(p,lambda e:p.oval(x,y+e,6.4,6.4)),C(c)+(255-C(c))*.22,d,rim=.2,dark=.1) for x,y in((8,8),(40,8),(24,24),(56,24),(8,40),(40,40),(24,56),(56,56))]; o(n,p)
    p=P_(64,64,'fc9c98','f08c8c'); [p.fill(p.rect(x+2,-9,x+9,73,3),'ffb4ac','f8a09c',rim=.25,soft=2) for x in range(0,64,16)]; o('curtain',p)
    p=P_(64,64,'7ccc74'); r=np.random.RandomState(8)
    for i in range(46): x,y,s=r.rand()*64,r.rand()*64,4+r.rand()*3; p.fill(both(p,lambda d:p.oval(x,y+d,s,s*.85)),'9ce48c','74c46c',rim=.3,dark=.2,soft=1.2)
    o('hedge',p); specks(p,'ffc4dc',9,1.8,4,.95,1,1); o('ivy',p)
    p=P_(64,64,'8c6848','7c5a3c'); r=np.random.RandomState(4)
    for x in range(0,64,16): p.fill(p.rect(x+5,-9,x+11,73,1),'e8bc84','c8935c',rim=.35,dark=.25,soft=1.2)
    for y in range(0,64,16): p.fill(p.rect(-9,y+5,73,y+11,1),'f4cc94','d49f66',rim=.35,dark=.25,soft=1.2)
    for i in range(20): x,y,s=(8,40)[i%2]+r.randn()*4.5,r.rand()*64,3.6+r.rand()*2; p.fill(both(p,lambda d:p.oval(x,y+d,s,s*.8)),'84d870','4ca850',rim=.35,dark=.25,soft=1.2)
    specks(p,'ffb8d4',7,1.9,4,1,1,1); o('trellis',p)
    p=P_(64,64,'c89470'); [p.fill(p.rect(x+.6,-9,x+w-.6,73,2),C('d09c78')+k,C('c08c68')+k,rim=.3,dark=.2,soft=1.4) for x,w,k in((0,9,4),(9,12,-6),(21,8,6),(29,13,-3),(42,9,5),(51,13,-5))]; o('bark',p)
    p=P_(64,64,'f8c0a8'); [p.fill(p.rect(x+1,y+1,x+31,y+31,4),c,C(c)*.92,rim=.4,dark=.2,soft=1.5) for x,y,c in((0,0,'f8a4a0'),(32,0,'a0c8f8'),(0,32,'fce09c'),(32,32,'acE0a8'))]; [p.fill(p.oval(x+16,y+18,6,5)|p.oval(x+8,y+11,2.2,3)|p.oval(x+13,y+8,2.2,3)|p.oval(x+19,y+8,2.2,3)|p.oval(x+24,y+11,2.2,3),'ffffff',al=.9) for x in(0,32) for y in(0,32)]; o('toy',p)
    p=P_(64,64,'7cc8f8'); r=np.random.RandomState(2); 
    for i in range(13): x,y,s=r.rand()*64,r.rand()*64,5+r.rand()*5; p.fill(both(p,lambda d:p.oval(x,y+d,s,s*.55)&~p.oval(x+.4,y+d+1.1,s*.86,s*.42)),'d0f0ff',al=.75)
    o('water',p)
    p=P_(64,64,'fff0d0','ffe4b8'); [p.fill(p.rect(-9,y,73,y+8),c) for y,c in((8,'f8a4a0'),(48,'f8a4a0'))]; [p.fill(p.poly([(x,32),(x+8,22),(x+16,32),(x+8,42)]),'94c4f4','7cb0ec',rim=.3) for x in range(0,64,16)]; o('rug',p)
    p=P_(64,64,'ffffff','ececf0'); p.fill(p.Y>=32,'f8a09c','ec908c'); p.fill((p.Y>=32)&(p.Y<33.5),'ffc4bc'); o('stripe',p)
    p=P_(64,64,'f4c4a0','e8b08c'); p.fill(p.rect(-9,0,73,3),'fff0d8'); p.fill(p.rect(-9,61,73,64),'d09c78'); [p.fill(p.rect(x+2,8,x+30,56,2),'f8d0b0','ecbc98',rim=.3,dark=.15) for x in(0,32)]; [p.fill(p.oval(x+26,32,1.8,1.8),'ffe49c') for x in(0,32)]; o('cabinet',p)
    return M
if __name__=='__main__':
    import sys; from PIL import Image
    M=make(); n=list(M); W=np.zeros((-(-len(n)//10)*66,660,3)); [W.__setitem__((slice(i//10*66,i//10*66+M[k].shape[0]),slice(i%10*66,i%10*66+64)),M[k]) for i,k in enumerate(n)]; print(n); Image.fromarray(np.uint8(np.clip(W,0,255))).resize((1320,W.shape[0]*2),0).save(sys.argv[1])
