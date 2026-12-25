"""Shaggy: a tuxedo cat posed like a puppet. Every pose is a few numbers; the drawing is always the same."""
import numpy as np
from clay import Clay,merge,turn
FUR=[(18,10,44),(32,28,72),(56,58,100),(100,114,172),(100,114,172)]; WH=[(120,112,176),(176,184,232),(255,255,255)]; EYE=[(88,136,40),(192,232,64)]; PINK=[(208,80,120),(255,160,160)]
LINE=(0,0,0)
WP=[WH[0],WH[1],WH[2],WH[2],WH[2]]
CO=[(16,14,34),(28,28,54),(50,52,88),(98,114,176),(98,114,176)]; W3=[(136,142,190),(200,208,240),(255,255,255)]; EY=[(72,140,40),(184,236,64)]
# the face is set dot by dot: k black, w white, s its shade, g and G the green of the eyes, p pink, r the mouth, . the coat
EYES={'open':[' ggg     gg  ','gwkkg w wkg  ','gkkkg w kkg  ','gkkkg wwkkg  ',' GGG wwwwGG  '],'shut':['             ','      w      ','      w      ','l   l wwl l  ',' lll wwwwll  '],
 'happy':['             ',' ggg  w  gg  ','g   g w g  g ','      ww     ','     wwww    '],'ouch':['ll    w    l ','  ll  w  ll  ','   ll wwl    ','  ll wwwwll  ','ll  wwwww  l ']}
SNOUT={0:['  .wwwwkkwww ','ss.wwwwwkwwww','  swwwwkwkwws','ss.ssss   ss '],1:['   wwwwkkwww ','  wwwwwwkwwww','  swwwrrrrwws','   ss.rpp.s  ']}
def shaggy(W=32,H=32,k=1.0,ox=0,oy=0,bx=13.5,by=21,br=0,brx=7.6,bry=5.2,hx=21.2,hy=14.6,hr=0,legs=None,tail=None,eye='open',ear=0,mouth=0,paw=None):
    """legs: (hip x, foot x, foot y) for far front, far back, near front, near back; the body sits at bx,by"""
    c=Clay(W,H,LINE,m=6); c.tex='flat'; q=lambda x,y:(ox+x*k,oy+y*k); FA=[CO[0],CO[0],CO[1],CO[1],CO[1]]; WN=[W3[0],W3[1],W3[2],W3[2],W3[2]]; WF=[W3[0],W3[0],W3[1],W3[1],W3[1]]
    legs=legs or [(18,18.5,30.4),(9,8.5,30.4),(17,17,30.4),(8,7,30.4)]; tail=tail or [(6.5,20),(3,18),(2.2,13),(4,9)]
    def leg(h,fx,fy,near):                                                             # slim, black down to the paw
        hyp=by+(1.2 if near else .8); up=min(1,max(0,(30.4-fy)/3+.35)); mx=(h+fx)/2+(.9 if h>12 else -1.5)*up; my=(hyp+fy)/2+(0 if h>12 else .4)
        return c.limb([q(h,hyp),q(mx,my),q(fx,fy-1.2)],[(3.3 if h<12 else 2.6)*k,1.9*k,1.45*k])
    def foot(fx,fy,near): c.draw([(-1.6,-2.0),(.3,-2.4),(2.0,-1.8),(2.5,-.4),(1.8,.55),(-1.3,.55),(-1.9,-.5)],WN if near else WF,turn(*q(fx,fy),0,k),k=.7*k,edge=.42*k,light=0)
    tail=[(max(p[0],2.9),p[1]) for p in tail]                                              # the tail keeps room for its line
    t=c.limb([q(*p) for p in tail],[1.7*k]+[2.0*k]*(len(tail)-2)+[1.45*k]); c.paint(t,CO,k=1.1); x,y=q(*tail[-1]); c.paint(t&(np.hypot(c.x-x,c.y-y)<2.5*k),WN,k=.6,light=0)      # and its white tip
    for l in legs[:2]: c.paint(leg(*l,0),FA,light=0); foot(l[1],l[2],0)
    a=np.radians(br); ca,sa=np.cos(a),np.sin(a); R=lambda x,y:q(bx+x*ca-y*sa,by+x*sa+y*ca); u,v=brx/7.6,bry/5.2
    bod=c.mask([(-7.9*u,-1.2*v),(-6.4*u,-4.6*v),(-2*u,-5.3*v),(3.2*u,-5.2*v),(7*u,-3.8*v),(8*u,.4*v),(6.2*u,4.4*v),(1.8*u,4.3*v),(-2.4*u,4.6*v),(-6.6*u,4.7*v),(-8.4*u,2.2*v)],R)
    bod|=c.limb([R(4*u,-1.4),q(hx-1.8,hy+3)],[4.0*k,3.7*k])
    for l in legs[2:]: bod|=leg(*l,1)
    c.paint(bod,CO,k=1.35*k)
    bm=c.mask([(8.4*u,-3.2*v),(9.6*u,1.0*v),(7.6*u,4.2*v),(5.6*u,4.9*v,1),(4.9*u,2.6*v,1),(3.2*u,2.7*v,1),(3.5*u,.5*v,1),(1.9*u,-.2*v,1),(3.6*u,-3*v)],R)|c.limb([R(5.4*u,-.4),q(hx+.4,hy+4)],[2.6*k,3.0*k])
    c.paint(bm&(c.C>=0),WN,k=1.0*k,light=0)                                      # the white scarf, with a ragged edge
    if br<60: c.ink([(-5.6*u,-2.6*v),(-2.6*u,-1.6*v),(-1.6*u,1.0*v),(-2.4*u,3.4*v)],CO[0],.40*k,R)      # the haunch: one clean line
    for l in legs[3:]+legs[2:3]: foot(l[1],l[2],1)
    if paw:                                                                            # a paw swinging out, claws and all
        c.paint(c.limb([R(4,1),q(*paw[0]),q(*paw[1])],[2.5*k,2.0*k,1.7*k]),CO,k=1.2*k,edge=.5*k); T=turn(*q(*paw[1]),0,k); c.draw([(-1.6,-2),(.8,-2.4),(2.4,-1),(2.4,1.2),(.8,2.3),(-1.6,1.9)],WN,T,k=.8*k,edge=.45*k,light=0)
        for d in(-1.4,.1,1.6): c.ink([(1.8,d),(3.7,d+.5)],W3[2],.42*k,T)
    # the head: round, tall ears, a little cheek fur, and only a hint of a snout
    T=turn(*q(hx-.4,hy-.2),hr,k); e=ear; far=[(1.9,-5.3,1),(6.6-e*2.2,-10.6+e*3.4,1),(7.6,-2.8,1)]; nr=[(-7.0,-2.2,1),(-6.4-e*2.6,-10.8+e*3.6,1),(-.9,-5.5,1)]
    c.draw(far,CO,T,k=.8*k,edge=.45*k); c.draw([(3.6,-5.0,1),(6.2-e*2.0,-8.7+e*2.8,1),(6.7,-3.6,1)],[PINK[0]]*5,T,k=.5*k,light=0)
    hm=c.mask([(-7.2,-.6),(-6.3,-3.9),(-3.4,-5.7),(1.2,-6.1),(5.4,-5.0),(7.5,-2.0),(8.3,1.2),(7.9,3.6),(5.4,5.4),(1.2,6.0),(-3.2,5.6),(-5.6,5.1),(-7.7,4.9,1),(-7.0,3.2),(-8.3,2.5,1)],T)|c.mask(nr,T); c.paint(hm,CO,k=1.25*k,edge=.45*k)
    c.draw([(-5.7,-3.4,1),(-5.9-e*2.3,-8.6+e*3.0,1),(-2.4,-5.2,1)],[PINK[0],PINK[0],PINK[1],PINK[1],PINK[1]],T,k=.6*k,light=0)
    fix=[]; cx,cy=T(0,0); r=np.radians(hr); A=EYES[eye]+SNOUT[int(bool(mouth))]; CH={'k':LINE,'w':W3[2],'s':W3[1],'g':EY[1],'G':EY[0],'l':W3[1],'p':PINK[1],'r':(120,32,64)}
    if abs(hr)<25:                                                                     # a tilted head: whole rows and columns are shifted, so that no dot gets lost
        sh=np.tan(r)*.85
        for j,row in enumerate(A):
            for i,ch in enumerate(row):
                if ch not in ' .': X=i-4.5; Y=j-2.6; fix.append((int(np.floor(cx-round(sh*(Y-1))+X+.5)),int(np.floor(cy+round(sh*(X-1.5))+Y+.5)),CH[ch]))
    else:                                                                              # turned far round: every dot looks up which part of the face lies there
        for y in range(H):
            for x in range(W):
                dx,dy=x-cx,y-cy; i=int(np.floor(dx*np.cos(r)+dy*np.sin(r)+4.5+.5)); j=int(np.floor(-dx*np.sin(r)+dy*np.cos(r)+2.6+.5))
                if 0<=j<len(A) and 0<=i<len(A[j]) and A[j][i] not in ' .': fix.append((x,y,CH[A[j][i]]))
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
    add('hurt',br=-18,by=20,hx=18.8,hy=13,hr=-9,legs=[(18,24,22),(9,5,28),(16,22,26),(8,3.4,25)],tail=[(6.6,22),(3.4,20),(3.4,15),(1.4,12)],eye='ouch',mouth=1,ear=.9)
    for i in range(2): add('flop',bx=14.2,by=21.4,brx=5.6,bry=6.6,br=-6+i*12,hx=16.4,hy=13,hr=-9+i*18,legs=[(17,26.8,11.4+i*7),(11,[22.4,20.4][i],30.2-i*1.6),(12,4.8,18.4-i*7),(12,[7.6,9.6][i],28.6+i*1.6)],tail=[(9,25),(5.4,25.5),(3.4,23+i*2),(3.0,19+i*4)],ear=.8,mouth=1,eye='ouch')      # a yelp, all four paws in the air
    add('crouch',by=24.4,bry=4.6,brx=8,hx=21.6,hy=20.4,legs=[(18,20,30.4),(9,9,30.4),(17,18.6,30.4),(8,7,30.4)],tail=[(6,24),(2.6,24),(1.6,20),(3.4,17)],ear=.35)
    for i in range(2): add('win',bx=13.6,by=22,brx=5.4,bry=7,br=-8,hx=16.6,hy=11.6,legs=[(17,26.6+i*.4,17.6-i*3.4),(10,10.6,30.4),(12,5.6-i*.6,18.6-i*3.4),(13,15.4,30.4)],tail=[(9,27),(5,28),(3,24),(4.4-i*1.4,20)],eye='happy',mouth=1)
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
