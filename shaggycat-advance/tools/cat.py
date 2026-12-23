"""Shaggy: a tuxedo cat posed like a puppet. Every pose is a few numbers; the drawing is always the same."""
import numpy as np
from clay import Clay,merge,turn
FUR=[(18,10,44),(32,28,72),(56,58,100),(100,114,172),(100,114,172)]; WH=[(120,112,176),(176,184,232),(255,255,255)]; EYE=[(24,136,72),(144,240,64)]; PINK=[(208,80,120),(255,160,160)]
LINE=(0,0,0)
WP=[WH[0],WH[1],WH[2],WH[2],WH[2]]
def shaggy(W=32,H=32,k=1.0,ox=0,oy=0,bx=13.5,by=21,br=0,brx=7.6,bry=5.2,hx=21.2,hy=14.6,hr=0,legs=None,tail=None,eye='open',ear=0,mouth=0,squash=1,belly=0,look=0,paw=None):
    """legs: (hip x, foot x, foot y) for far front, far back, near front, near back; the body sits at bx,by"""
    c=Clay(W,H,LINE); c.tex='fur'; c.texk=max(1,k*.62); q=lambda x,y:(ox+x*k,oy+y*k); LT=FUR[4]
    legs=legs or [(18,18.5,30.4),(9,8.5,30.4),(17,17,30.4),(8,7,30.4)]; tail=tail or [(6.5,20),(3,18),(2.2,13),(4,9)]
    z=1.5*min(k,1.6)
    def leg(h,fx,fy,near):
        hyp=by+(1.2 if near else .8); up=min(1,max(0,(30.4-fy)/3+.35)); mx=(h+fx)/2+(.9 if h>12 else -1.5)*up; my=(hyp+fy)/2+(0 if h>12 else .4)
        return c.limb([q(h,hyp),q(mx,my),q(fx,fy-1.2)],[(3.0 if h<12 else 2.5)*k,1.75*k,1.35*k])
    def foot(fx,fy,near):                                                              # a paw with toes
        T=turn(*q(fx,fy),0,k*1.14); c.draw([(-1.5,-2.5),(.6,-2.6),(2.5,-1.6),(2.9,-.2),(1.8,.55),(-1.2,.55),(-1.9,-.6)],WP if near else WH[:1]*3+WH[1:2]*2,T,k=.8*k,edge=.45*k if near else .3*k,light=0)
        if near and k>1.4: [c.ink([(a,-.9),(a+.1,.3)],WH[0],.2*k,T) for a in(.6,1.7)]
    D=[FUR[0],FUR[0],FUR[1],FUR[1],FUR[1]]
    t=c.limb([q(*p) for p in tail],[1.6*k]+[1.95*k]*(len(tail)-2)+[1.0*k]); c.paint(t,FUR,k=z*.8)
    for l in legs[:2]: c.paint(leg(*l,0),D,light=0); foot(l[1],l[2],0)
    a=np.radians(br); ca,sa=np.cos(a),np.sin(a); R=lambda x,y:q(bx+x*ca-y*sa,by+x*sa+y*ca); u,v=brx/7.6,bry/5.2
    bod=c.mask([(-7.6*u,-1.6*v),(-5.6*u,-4.9*v),(-1.4*u,-4.7*v),(3.2*u,-5.1*v),(7*u,-3.8*v),(8*u,.4*v),(6.2*u,4.4*v),(1.8*u,3.9*v),(-2.4*u,4.3*v),(-6.4*u,4.6*v),(-8.2*u,2.2*v)],R)
    bod|=c.limb([R(4*u,-1.4),q(hx-1.8,hy+3)],[4.0*k,3.7*k])
    for l in legs[2:]: bod|=leg(*l,1)
    c.paint(bod,FUR,k=z)
    bib=[(8*u,-2),(9.4*u,2*v),(6.6*u,5.4*v),(5.2*u,3.4*v,1),(3.9*u,4.4*v,1),(3.9*u,1.4*v,1),(2.6*u,1.0*v,1),(4.2*u,-2.4*v)]; bm=c.mask(bib,R)|c.limb([R(5.6*u,0),q(hx+.6,hy+4)],[2.0*k,2.6*k])
    c.paint(bm&(c.C>=0),WP,k=z*.8,light=0)                                       # the white front, with a ragged edge
    if br<60: c.ink([(-6.6*u,-.8*v),(-3.4*u,-2.4*v),(-.9*u,.2*v),(-1.5*u,3*v)],FUR[0],.38*k,R); c.ink([(-5.8*u,-2.9*v),(-3.2*u,-3.5*v)],FUR[3],.45*k,R)      # the haunch
    c.ink([(2.4*u,-1*v),(3.0*u,1.2*v),(2.2*u,3.4*v)],FUR[0],.32*k,R)
    for l in legs[3:]+legs[2:3]: foot(l[1],l[2],1)
    if paw:                                                                            # a paw swinging out, claws and all
        c.paint(c.limb([R(4,1),q(*paw[0]),q(*paw[1])],[2.5*k,2.0*k,1.7*k]),FUR,k=z*.8,edge=.5*k); T=turn(*q(*paw[1]),0,k); c.draw([(-1.6,-2),(.8,-2.4),(2.4,-1),(2.4,1.2),(.8,2.3),(-1.6,1.9)],WP,T,k=.8*k,edge=.45*k,light=0)
        for d in(-1.4,.1,1.6): c.ink([(1.8,d),(3.7,d+.5)],WH[2],.42*k,T)
    T=turn(*q(hx-.6,hy-.2),hr,k*1.14); e=ear                                                       # the head: ears, cheek tufts, muzzle in one outline
    P=[(-5.9,-2.4),(-5.4-e*2.2,-9.4+e*2.8,1),(-1.5,-5.5,1),(1.7,-5.6,1),(4.7-e*1.6,-9.3+e*2.6,1),(5.9,-3.2),(6.9,-.6),(8.1,1.7),(7.3,3.9),(4.5,5.6),(.6,5.7),(-3,5.0),(-5.2,6.0,1),(-5.5,3.9,1),(-7.7,3.6,1),(-6.6,1.0,1)]
    hm=c.draw(P,FUR,T,k=z*.9,edge=.45*k)
    c.draw([(-4.9,-3.9,1),(-5.0-e*1.9,-7.6+e*2.4,1),(-2.4,-5.2,1)],PINK[:1]+PINK[:1]+PINK+PINK[1:],T,k=.6*k,clip=hm); c.draw([(2.6,-5.2,1),(4.5-e*1.4,-7.7+e*2.2,1),(5.1,-4.2,1)],PINK[:1]*2+PINK[:1]*3,T,k=.6*k,clip=hm)
    # white: a thin blaze between the eyes that opens into a muzzle below them
    c.draw([(.4,-5.4,1),(1.5,-5.3,1),(1.9,-1.4),(2.5,1.5),(5.2,1.7),(8,2.0),(7.6,4.2),(4.6,5.8),(1.4,5.4),(-1.0,3.9,1),(-.2,2.2),(.7,.6)],WH[:1]+WH[:1]+WH[2:]*3,T,k=z*.7,clip=hm,light=0)
    c.ink([(-6.9,3.2),(-4.4,2.9)],FUR[3],.3*k,T)
    E=[]
    for ex,w in((-2.0,1.55),(4.0,1.05)):                                                # eyes
        ex+=look*.3
        if eye=='open': E.append((T(ex,-.5),ex<1))
        elif eye=='shut': c.ink([(ex-w,-.8),(ex,.2),(ex+w,-.8)],WH[1] if ex<1 else LINE,.45*k,T)
        elif eye=='happy': c.ink([(ex-w,.2),(ex,-1.2),(ex+w,.2)],EYE[1],.52*k,T)
        elif eye=='ouch': c.ink([(ex-w,-1.7),(ex+w*.6,-.6)],WH[2] if ex<1 else LINE,.5*k,T); c.ink([(ex-w,.6),(ex+w*.6,-.6)],WH[2] if ex<1 else LINE,.5*k,T)
    c.draw([(4.6,1.9),(6.2,1.8),(6.4,2.5),(5.5,3.3,1),(4.5,2.7)],PINK[:1]+PINK[:1]+PINK[1:]*3,T,k=.5*k,light=0)
    if mouth: c.draw([(2.6,3.3),(4.6,3.6),(6.6,3.3),(6,5.2),(4.4,5.9),(2.9,5.1)],[LINE,(120,32,64),(120,32,64),PINK[0],PINK[0]],T,k=.6*k,edge=.3*k); c.draw([(3,4.4),(4.6,4.2),(4.4,5.3),(3.4,5.3)],PINK[:1]*5,T,light=0)
    else: c.ink([(5.3,3.2),(5.0,4.0),(3.3,4.4)],WH[0],.3*k,T); c.ink([(5.0,4.0),(6.4,4.2)],WH[0],.3*k,T)
    fix=[]
    if k<1.3:
      for (x,y),near in E:                                                             # open eyes are placed dot by dot
        x,y=int(round(x)),int(round(y))
        for r,row in enumerate((' kkk ','kwwkk','gwkkg','gkkkg',' ggg ') if near else ('kk ','wkk','wkg','kkg','gg ')):
            for p,ch in enumerate(row):
                X,Y=x-(2 if near else 1)+p,y-4+r
                if ch!=' ' and 0<=X<W and 0<=Y<H: fix.append((X,Y,{'k':LINE,'w':(255,255,255),'g':EYE[1]}[ch]))
    else:
      for (x,y),near in E:
        w=1.75 if near else 1.2; T=turn(x,y,hr,k*1.2); c.draw([(-w,-.6),(-w*.5,-2.3),(w*.6,-2.4),(w,-.8),(w*.8,1.5),(-w*.6,1.6)],[EYE[0],EYE[0],EYE[1],(208,255,160),(208,255,160)],T,k=.9*k,edge=.5*k); c.draw([(.1,-1.7),(.9,-1.5),(1.0,1),(.4,1.5),(-.2,.8)],[LINE]*5,T,light=0); c.dot(*T(-.9,-1.6),WH[2],.7*k,.8*k)
      for d in(-.5,.7,1.9): c.ink([(1.4,3+d*.5),(-3.6,2.6+d*1.5)],WH[1],.12*k,turn(*q(hx,hy),hr,k))
    return c.done(fix=fix)
def portrait(sway=0,eye='open'):
    """the cat of the title, 64 x 64, drawn for that size: sitting, the head turned a little to the right, every part clear of the next"""
    c=Clay(64,64,LINE); c.tex='fur'; c.texk=1.5; W5=[WH[0],WH[1],WH[2],WH[2],WH[2]]; P5=[PINK[0],PINK[0],PINK[1],PINK[1],PINK[1]]
    c.paint(c.limb([(20,57),(11,59),(6.4,53),(7.6-sway,45),(12-sway*2.4,40)],[3.4,3.6,3.6,3.3,2.2]),FUR,k=2)                                       # tail
    body=c.mask([(24,32),(17.5,41),(14.6,51),(15,59),(19,62,1),(46,62,1),(47.4,52),(46.4,41),(43,32)]); c.paint(body,FUR,k=2.4)
    c.draw([(29,33),(44,33),(45.4,41),(43.6,48),(41,51,1),(39.4,48.6,1),(37.4,53,1),(35,49,1),(32.4,51,1),(30.4,45)],W5,k=1.8,clip=body,light=0)                  # the shirt front
    for x in(31.6,41.6): c.draw([(x-3.6,47),(x+3.4,47),(x+3.4,59),(x-3.4,59)],FUR,k=1.4,edge=.55,clip=body)                                   # forelegs
    c.draw([(31,49,1),(35,47),(39,47),(43,49,1),(41,44),(33,44)],W5,k=1,light=0,clip=body)
    c.draw([(16,57),(17.4,48),(23,44.6),(28,48.6),(28.6,56),(26,61),(18,61)],FUR,k=2,edge=.6,clip=body)                                       # haunch
    for x,w in((23.6,5.4),(31.8,4.6),(42,4.6)): c.draw([(x-w,60),(x-w*.7,57),(x+w*.3,56.6),(x+w,58.6),(x+w,61.6),(x-w,62.2)],W5,k=1.2,edge=.6,light=0); [c.ink([(x+a,59.8),(x+a,61.6)],WH[0],.32) for a in(-.6,1.8)]
    head=c.draw([(12.6,19),(13.2,9),(14.6,1.2,1),(25.4,6.6,1),(33,5.6),(40.6,6.6,1),(51,1.2,1),(52.6,9.6),(53.6,19),(52.4,26),(55,29.4,1),(50,31),(44,35.4),(33.4,36.8),(22.6,35.6),(15.8,31.4),(10.6,30.2,1),(13,26)],FUR,k=2.6,edge=.7)
    for q in([(16.4,11.6,1),(16.6,5,1),(23,9,1)],[(49.6,11.6,1),(49.2,5,1),(43,9,1)]): c.draw(q,P5,k=1.2,edge=.5,clip=head,light=0,tex='flat')
    c.draw([(33.4,5,1),(36.2,5,1),(36.4,14),(38,21),(41.6,25),(46.6,27.4),(47,32),(42,35.6),(34.6,37),(27.4,35.2),(24.4,31.4),(26.4,27),(31.4,24.4),(33.4,20)],W5,k=1.7,clip=head,light=0)
    for x,w in((24.4,5.0),(45.2,4.2)):                                                  # eyes: a black rim, the iris in two greens, the pupil, one hard glint
        if eye=='shut': c.ink([(x-w,18.6),(x-w*.4,21),(x+w*.4,21),(x+w,18.6)],WH[1],.75); continue
        E=lambda a,b,y=18:[(x+w*a*np.cos(t),y+6.2*b*np.sin(t)) for t in np.linspace(0,6.283,14,endpoint=False)]
        c.draw(E(1,1),[LINE]*5,light=0,tex='flat'); m=c.draw(E(.84,.86),[EYE[0]]*2+[EYE[1]]*3,k=.01,light=0,tex='flat'); c.draw(E(.84,.34,14.2),[EYE[0]]*5,light=0,clip=m,tex='flat')
        c.draw([(x+.5+w*.44*np.cos(t),18+4.6*np.sin(t)) for t in np.linspace(0,6.283,12,endpoint=False)],[LINE]*5,light=0,tex='flat'); c.rect(x-w*.62,13.6,x-w*.62+2.2,16.8,[WH[2]]); c.rect(x+w*.3,21,x+w*.3+1.1,22.2,[WH[2]])
    c.draw([(33.6,26),(36.6,25.4),(39.6,26),(38.4,28.2),(36.6,29.4,1),(34.8,28.2)],P5,k=1,edge=.45,tex='flat')
    c.ink([(36.6,29.4),(36.4,31),(33.6,32.4),(31,31.4)],WH[0],.45); c.ink([(36.4,31),(39,32.4),(42,31.4)],WH[0],.45)
    for a,b in((27.6,1),(30.4,2.4)): c.ink([(21.6,a+1.4),(14.4,a+b-1.2)],WH[1],.33); c.ink([(48.8,a+1),(52,a+b-1.4)],WH[1],.33)
    return c.done()
def bigframes():
    """looking, blinking, the tail to and fro"""
    from clay import limit
    return limit(*merge([portrait(s,e) for s,e in((0,'open'),(.6,'open'),(1.2,'open'),(0,'shut'))]))
def swing(t,front):                            # a paw through one step: t 0..1; on the ground it goes back, in the air it comes forward
    t%=1
    return (1-4*t if t<.5 else -1+4*(t-.5), 0 if t<.5 else np.sin((t-.5)*2*np.pi))
def poses():
    F=[]
    def add(name,**k): F.append((name,k))
    for i in range(4):                         # breathing; the tail sways
        b=[0,.35,.5,.2][i]; s=np.sin(i*np.pi/2); add('stand',by=21+b*.5,hy=14.6+b,tail=[(6.5,20),(3,18.5),(2+s*.6,13.5),(3.6+s*1.8,9.2)])
    for i in range(8):
        t=i/8; L=[]
        for h,ph,n in((18,.5,0),(9,0,0),(17,0,1),(8,.5,1)):
            d,u=swing(t+ph,h>12); L.append((h,h+d*3.2,30.4-u*2.4))
        s=np.sin(t*4*np.pi); add('walk',legs=L,by=20.8+s*.35,hy=14.4+s*.5,tail=[(6.5,19.6),(3,18.6),(1.8,14),(3.4+np.sin(t*2*np.pi)*1.2,9.6)])
    for i in range(8):                         # a gallop: gather and stretch
        t=i/8*2*np.pi; g=np.cos(t); L=[(18,18+g*7.0,30.2-max(0,np.sin(t))*4-1),(8,8-g*6.6,30.2-max(0,-np.sin(t))*3.4-1),(17,17+g*6.0+1,30.4-max(0,np.sin(t-.5))*4),(8.5,8.5-g*6.0-1,30.4-max(0,-np.sin(t-.5))*3.4)]
        add('run',legs=L,by=20.6-abs(np.sin(t))*1.2,br=-7*np.sin(t),brx=7.6+g*.8,bry=5.1-g*.35,hx=21.8+g*.8,hy=15.2-abs(np.sin(t))*1.1,hr=-4,ear=.55,tail=[(6,19),(2.6,17.4),(-.0+1,16+np.sin(t)*1.6),(1,12.5+np.sin(t)*2)])
    add('jump',br=-28,by=20,bx=13.5,hx=20.4,hy=12.4,hr=-14,legs=[(17.5,23.8,20.6),(9,5.0,29.8),(17,22,23.4),(8.5,3.4,28)],tail=[(7,23),(4,26),(1.8,24),(1.4,19.6)],ear=.3)
    add('top',br=-6,by=19.6,hx=21.4,hy=14,legs=[(18,22.8,24.6),(9,6.6,27),(17,20.6,26),(8.5,5,26)],tail=[(6.4,19),(3,18.4),(1.6,15),(1.6,10.8)])
    add('fall',br=20,by=19,bx=13,hx=20.8,hy=17,hr=10,legs=[(17,22.6,28),(8.6,5.6,24.2),(16,20,29.8),(8,4,22.6)],tail=[(7,16),(5,12),(3.4,8),(5,4.4)],ear=.7)
    add('skid',br=10,by=22.6,bx=12.4,hx=18.4,hy=16.8,hr=-6,legs=[(17,24.4,30.4),(9,10.4,30.4),(16,22.4,30.4),(8,8.6,30.4)],tail=[(5.4,22),(2.4,19),(2.4,14),(5,10.6)],ear=.8,mouth=1)
    P=[((19,17),(17.5,11)),((23.5,14),(26,13.4)),((23.5,18),(27.2,20.4)),((21.5,21),(23.8,25.6))]
    for i,p in enumerate(P): add('swipe',hx=18.6+[-.4,.8,1.2,.6][i],hy=15.4,by=21,br=-5+i*3,paw=p,legs=[(18,18.5,30.4),(9,7.6,30.4),(16,16,30.4),(8,6,30.4)],mouth=int(i in(1,2)),ear=.3)
    for i in range(4):                         # sitting, the tail tip taps
        s=[0,.6,1,.6][i]; add('sit',bx=12.6,by=23.6,brx=6.2,bry=6.4,br=-34,hx=17.4,hy=12.8,legs=[(16,17.6,30.4),(9,12.6,30.6),(15,15.8,30.4),(9,11.4,30.6)],tail=[(7,28.4),(4,29.4),(1.8,28.4),(1.6,26-s*2.6)],eye='shut' if i==3 else 'open')
    for i in range(2): add('sleep',bx=14,by=25.6-i*.5,brx=9.4,bry=5.0+i*.45,hx=21.4,hy=24.6-i*.25,hr=8,legs=[(19,22,30.4),(9,11,30.6),(18,24,30.6),(9,9,30.6)],tail=[(5.4,27.6),(3,30),(8,30.6),(13.4,30.2)],eye='shut')
    add('hurt',br=-18,by=20,hx=18.8,hy=13,hr=-18,legs=[(18,24,22),(9,5,28),(16,22,26),(8,3.4,25)],tail=[(6.6,22),(3.4,20),(3.4,15),(1.4,12)],eye='ouch',mouth=1,ear=.9)
    for i in range(2): add('flop',br=90,bx=15.6,by=17.6+i*.5,brx=6.4,bry=6,hx=16.4,hy=22.4+i*.5,hr=34,legs=[(18,23,22),(12,10,8.4),(13,8.6,23),(19,20.4,8.6)],tail=[(15,11),(14,7),(16.4+i*2,4),(14.6+i*3,1.6)],ear=.9,mouth=1)
    add('crouch',by=24.4,bry=4.6,brx=8,hx=21.6,hy=20.4,legs=[(18,20,30.4),(9,9,30.4),(17,18.6,30.4),(8,7,30.4)],tail=[(6,24),(2.6,24),(1.6,20),(3.4,17)],ear=.35)
    for i in range(2): add('win',bx=13.6,by=22,brx=5.4,bry=7,br=-8,hx=16.6,hy=11.6,legs=[(17,23+i,14.6-i*2),(10,10.6,30.4),(12,8.4-i,16.4-i*2),(13,15.4,30.4)],tail=[(9,27),(5,28),(3,24),(4.4-i*1.4,20)],eye='happy',mouth=1)
    return F
def draw(k): return shaggy(**k)
def frames():
    from multiprocessing import Pool
    P=poses(); names=[]
    with Pool(4) as p: A,pal=merge(p.map(draw,[k for _,k in P],3))
    for n,_ in P:
        if n not in names: names.append(n)
    return A,pal,{n:[i for i,(m,_) in enumerate(P) if m==n] for n in names}
if __name__=='__main__':
    import sys
    from PIL import Image
    from clay import rgb
    A,pal,N=frames(); print(len(A),'frames',len(pal),'colours',N); c=10; r=(len(A)+c-1)//c; W=np.zeros((r*32,c*32),int)
    for i,a in enumerate(A): W[i//c*32:i//c*32+32,i%c*32:i%c*32+32]=a
    Image.fromarray(rgb(W,pal)).resize((c*128,r*128),0).save(sys.argv[1])
