"""Shaggy: a tuxedo cat posed like a puppet. Every pose is a few numbers; the drawing is always the same."""
import numpy as np
from clay import Clay,merge,turn
FUR=[(18,10,44),(32,28,72),(56,58,100),(100,114,172),(100,114,172)]; WH=[(120,112,176),(176,184,232),(255,255,255)]; EYE=[(88,136,40),(192,232,64)]; PINK=[(208,80,120),(255,160,160)]
LINE=(0,0,0)
WP=[WH[0],WH[1],WH[2],WH[2],WH[2]]
def shaggy(W=32,H=32,k=1.0,ox=0,oy=0,bx=13.5,by=21,br=0,brx=7.6,bry=5.2,hx=21.2,hy=14.6,hr=0,legs=None,tail=None,eye='open',ear=0,mouth=0,squash=1,belly=0,look=0,paw=None):
    """legs: (hip x, foot x, foot y) for far front, far back, near front, near back; the body sits at bx,by"""
    c=Clay(W,H,LINE,m=6); c.tex='fur'; c.texk=max(1,k*.62); q=lambda x,y:(ox+x*k,oy+y*k); LT=FUR[4]
    legs=legs or [(18,18.5,30.4),(9,8.5,30.4),(17,17,30.4),(8,7,30.4)]; tail=tail or [(6.5,20),(3,18),(2.2,13),(4,9)]
    z=1.5*min(k,1.6)
    def leg(h,fx,fy,near):
        hyp=by+(1.2 if near else .8); up=min(1,max(0,(30.4-fy)/3+.35)); mx=(h+fx)/2+(.9 if h>12 else -1.5)*up; my=(hyp+fy)/2+(0 if h>12 else .4)
        return c.limb([q(h,hyp),q(mx,my),q(fx,fy-1.2)],[(3.0 if h<12 else 2.5)*k,1.75*k,1.35*k])
    def foot(fx,fy,near):                                                              # a paw with toes
        T=turn(*q(fx,fy),0,k*1.14); c.draw([(-1.5,-2.5),(.6,-2.6),(2.5,-1.6),(2.9,-.2),(1.8,.55),(-1.2,.55),(-1.9,-.6)],WP if near else WH[:1]*3+WH[1:2]*2,T,k=.8*k,edge=.45*k if near else .3*k,light=0)
        if near and k>1.4: [c.ink([(a,-.9),(a+.1,.3)],WH[0],.2*k,T) for a in(.6,1.7)]
    D=[FUR[0],FUR[0],FUR[1],FUR[1],FUR[1]]
    tail=[(max(p[0],2.9),p[1]) for p in tail]                                              # the tail keeps room for its line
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
    c.draw([(2.4,-5.2,1),(3.5,-2.2),(5.4,.2),(8,1.4),(7.6,4),(4.6,5.8),(1.4,5.4),(-.9,3.8,1),(.5,2.2),(1.5,-.2)],WH[:1]+WH[:1]+WH[2:]*3,T,k=z*.7,clip=hm,light=0)
    c.ink([(-6.9,3.2),(-4.4,2.9)],FUR[3],.3*k,T)
    E=[]
    for ex,w in((-.8,1.55),(4.6,1.05)):                                                # eyes
        ex+=look*.3
        if eye=='open': E.append((T(ex,-.5),ex<2))
        elif eye=='shut': c.ink([(ex-w,-.8),(ex,.2),(ex+w,-.8)],WH[1] if ex<2 else LINE,.45*k,T)
        elif eye=='happy': c.ink([(ex-w,.2),(ex,-1.2),(ex+w,.2)],EYE[1],.52*k,T)
        elif eye=='ouch': c.ink([(ex-w,-1.7),(ex+w*.6,-.6)],WH[2] if ex<2 else LINE,.5*k,T); c.ink([(ex-w,.6),(ex+w*.6,-.6)],WH[2] if ex<2 else LINE,.5*k,T)
    c.draw([(5.9,1.3),(7.3,1.4),(7.5,2.2),(6.5,2.7,1),(5.8,2.1)],[FUR[1]]*5,T,k=.5*k,light=0)
    if mouth: c.draw([(2,2.8),(4.3,3),(6,2.7),(5.4,5),(3.8,5.6),(2.4,4.8)],[LINE,(120,32,64),(120,32,64),PINK[0],PINK[0]],T,k=.6*k,edge=.3*k); c.draw([(3,4.4),(4.6,4.2),(4.4,5.3),(3.4,5.3)],PINK[:1]*5,T,light=0)
    else: c.ink([(6.3,2.8),(5.6,3.8),(3.6,4.1)],WH[0],.3*k,T); c.ink([(5.6,3.8),(6.8,3.9)],WH[0],.3*k,T)
    fix=[]
    if k<1.3:
      for (x,y),near in E:                                                             # open eyes are placed dot by dot
        x,y=int(round(x)),int(round(y))
        for r,row in enumerate((' kkk ','kwwgk','kwkkk','kgkkk','kgkkk',' ggg ') if near else ('kk','wk','kk','gg')):
            for p,ch in enumerate(row):
                X,Y=x-(2 if near else 1)+p,y-3+r
                if ch!=' ' and 0<=X<W and 0<=Y<H: fix.append((X,Y,{'k':LINE,'w':(255,255,255),'g':EYE[1]}[ch]))
    else:
      for (x,y),near in E:
        w=1.75 if near else 1.2; T=turn(x,y,hr,k*1.2); c.draw([(-w,-.6),(-w*.5,-2.3),(w*.6,-2.4),(w,-.8),(w*.8,1.5),(-w*.6,1.6)],[EYE[0],EYE[0],EYE[1],(208,255,160),(208,255,160)],T,k=.9*k,edge=.5*k); c.draw([(.1,-1.7),(.9,-1.5),(1.0,1),(.4,1.5),(-.2,.8)],[LINE]*5,T,light=0); c.dot(*T(-.9,-1.6),WH[2],.7*k,.8*k)
      for d in(-.5,.7,1.9): c.ink([(1.4,3+d*.5),(-3.6,2.6+d*1.5)],WH[1],.12*k,turn(*q(hx,hy),hr,k))
    return c.done(fix=fix)
COAT=[tuple(int((sum(q)/3*.62+v*.38)*.80) for v in q) for q in FUR]      # his coat is really black: less blue than in the game
def portrait(sway=0,eye='open'):
    """the cat of the title, 128 x 64 (two sprites): the real Shaggy as in the photo, sitting side on and looking round. The points are read off the photo;
    the picture is mirrored, and the head is drawn larger"""
    c=Clay(128,64,LINE,m=6); c.tex='fur'; c.texk=1.5; W5=[WH[0],WH[1],WH[2],WH[2],WH[2]]; z=.0595
    B=lambda x,y:(18+(1640-x)*z,63.2-(1020-y)*z); HS=1.47; H=lambda x,y:B(650+(x-640)*HS,432+(y-392)*HS)
    t=sway*26
    c.paint(c.limb([B(1130,930),B(1300,890),B(1450,820),B(1560+t*.4,730),B(1592+t,640),B(1572+t*1.8,560)],[3.4,3.3,3.0,2.9,2.9,2.1]),COAT,k=1.8)
    # far foreleg, body, near foreleg
    c.paint(c.limb([B(650,640),B(715,800),B(728,950)],[4.2,2.6,2.3]),[COAT[0],COAT[0],COAT[1],COAT[1],COAT[1]],light=0)
    body=c.mask([(515,350),(508,440),(535,540),(610,640),(690,760),(760,880),(780,1012,1),(1090,1012,1),(1165,960),(1200,850),(1190,720),(1140,580),(1060,460),(950,365),(840,335),(700,300)],B); c.paint(body,COAT,k=2.6)
    leg=c.limb([B(775,640),B(800,800),B(830,960)],[5.2,3.7,3.2])&body; c.paint(leg,COAT,k=1.6,edge=.5,clip=body)
    c.draw([(880,800),(980,730),(1090,740),(1165,830),(1150,950),(1040,1000),(900,1000),(860,900)],COAT,B,k=2.2,edge=.55,clip=body)                          # the haunch
    c.draw([(500,330),(505,440),(530,545),(590,625),(612,560,1),(655,575,1),(672,505,1),(722,500,1),(742,432,1),(792,420,1),(800,340),(760,300)],W5,B,k=1.8,light=0,clip=body)      # the white collar
    c.draw([(768,740),(778,690),(812,672,1),(806,720),(778,765,1)],W5,B,k=.8,light=0,clip=body)                                                           # the spot on the elbow
    c.draw([(960,1012),(985,972),(1060,955,1),(1100,985),(1085,1012)],W5,B,k=.8,light=0,clip=body)                                                       # and on the hind foot
    for x,y in((722,968),(845,985)):
        X,Y=B(x,y); c.draw([(X-4.0,Y+2.0),(X-3.8,Y-1.2),(X-1,Y-2.9),(X+2.8,Y-2.2),(X+4.2,Y-.2),(X+4.0,Y+2.2)],W5,k=1,edge=.55,light=0); [c.ink([(X+a,Y-.2),(X+a,Y+1.8)],WH[0],.3) for a in(.6,2.4)]
    # the head
    hd=c.draw([(516,104,1),(497,190),(500,290),(520,345),(590,388),(660,398),(728,372),(764,310),(762,235),(742,178),(728,82,1),(668,158,1),(598,166,1)],COAT,H,k=2.2,edge=.7)
    P5=[PINK[0],PINK[0],PINK[1],PINK[1],PINK[1]]
    c.draw([(520,142,1),(514,205),(530,226,1),(566,176,1)],P5,H,k=.8,edge=.45,light=0,clip=hd,tex='flat'); c.draw([(721,122,1),(690,170,1),(712,196,1),(733,184)],P5,H,k=.8,edge=.45,light=0,clip=hd,tex='flat')
    c.draw([(671,188,1),(660,240),(640,292),(606,322),(604,346),(640,366),(676,362),(712,352),(722,318),(704,280),(688,240)],W5,H,k=1.1,light=0,clip=hd)                    # the wedge between the eyes and the white lips
    c.draw([(664,286),(684,276),(704,288),(698,306),(682,316,1),(666,306)],[COAT[1]]*3+[COAT[3]]*2,H,k=.7,tex='flat')                                                        # the dark nose
    c.draw([(690,338),(728,320),(745,345),(712,392),(660,398),(668,366)],COAT,H,k=1,light=0,clip=hd)                                                                       # and the dark chin
    c.ink([H(682,316),H(680,334),H(650,346),H(626,338)],WH[0],.42)
    fix=[]
    for (x,y),near in((H(602,243),1),(H(733,238),0)):
        x,y=int(round(x)),int(round(y))
        G=((' kkkk ','kggggk','gwkkgg','gkkkkg','ggkkgg',' gggg ') if near else (' kkk','kggg','gwkg','gkkg','gkkg',' ggg')) if eye=='open' else (('      ','      ','      ','l    l',' llll ','      ') if near else ('    ','    ','    ','l  l',' ll ','    '))
        for r,row in enumerate(G):
            for p,ch in enumerate(row):
                if ch!=' ': fix.append((x-(3 if near else 2)+p,y-3+r,{'k':LINE,'w':(255,255,255),'g':EYE[1] if r>1 else EYE[0],'l':WH[1]}[ch]))
    for a,b in(((618,330),(560,318)),((620,342),(566,350))): c.ink([H(*a),H(*b)],WH[1],.33)
    return c.done(fix=fix)
def bigframes():
    """looking, blinking, the tail to and fro; the left half of all four pictures, then the right half"""
    from clay import limit
    A,p=limit(*merge([portrait(s,e) for s,e in((0,'open'),(.6,'open'),(1.2,'open'),(0,'shut'))])); return [a[:,x:x+64] for a in A for x in(0,64)],p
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
