"""The six worlds. Each has a sky (colours from top to bottom), a far layer 256 dots wide and a near layer 512 wide, both joining up
with themselves. Lines are coloured, not black, and everything is mixed with the colour of the air so that it stays behind the game."""
import numpy as np, random
from clay import Clay,limit
SKY=[[(255,216,168),(255,192,176),(255,160,192)],[(24,128,255),(88,196,255),(176,236,255),(255,240,224),(255,204,232)],[(40,20,136),(144,36,184),(255,72,152),(255,152,80),(255,240,136)],
     [(16,104,248),(48,184,255),(144,240,248),(255,244,208)],[(24,8,80),(56,20,128),(112,44,160)],[(16,8,88),(56,32,168),(152,80,216),(255,160,216)]]
AIR=[(255,208,216),(176,224,255),(176,72,192),(184,236,255),(56,24,112),(96,88,216)]             # the air close by
FAR=[(255,208,208),(176,214,255),(144,48,184),(176,208,255),(44,16,104),(120,88,224)]             # and far away
def mix(c,a,t): return tuple(int(round(x+(y-x)*t)) for x,y in zip(c,a))
HAZE=[(.20,.08),(.24,.08),(.22,.10),(.26,.08),(.20,.10),(.50,.34)]                                 # how much of the air is in the far and the near colours: little by day, much at night
class L(Clay):
    """a layer of scenery: colours go through the air of the world. Lines are drawn as on the map: one dot wide, never two, where one part ends on top of another"""
    def __init__(s,w,h,th,far=0):
        s.air,s.t=(FAR if far else AIR)[th],HAZE[th][0 if far else 1]; Clay.__init__(s,w,h,(0,0,0),4,True); s.pal=[mix((56,40,112),s.air,.46) if th==5 else mix((44,24,72),s.air,.30 if far else .10)]; s.I=np.zeros_like(s.C); s.part=0; s.grp=0; s.bare=0; s.same=0
    def again(s,f,x0,x1):                                                                            # what comes in again on the other side is the same thing
        if not getattr(s,'_in',0) and (x0<0 or x1>s.w): s.part+=1; s.same=s.part
        Clay.again(s,f,x0,x1)
    def col(s,c): return Clay.col(s,mix(c,s.air,s.t))
    def one(s): s.part+=1; s.grp=s.part                                                              # from here to end(): all one thing, no lines inside
    def end(s): s.grp=0
    def mark(s,W,m,edge):
        I=s.I[W]
        if s.bare: I[m]=-1; return                                                               # no line of its own; what stands on it closes its line here
        if s.same: k=s.same; s.same=k if getattr(s,'_in',0) else 0
        else: s.part+=1; k=s.part
        if edge or s.grp: I[m]=s.grp or k
        else: I[m&(I==0)]=k
    def put(s,W,m,nx,ny,ramp,add=0.0,clip=None,edge=0,em=None,shine=1): s.mark(W,m if clip is None else m&clip[W],edge); Clay.put(s,W,m,nx,ny,ramp,add,clip,0,None,shine)
    def poly(s,P,ramp,edge=0,g=(0,0),lo=.3,hi=.9,clip=None):
        from PIL import Image,ImageDraw
        xs=[p[0] for p in P]; ys=[p[1] for p in P]; a,b=min(xs)-1,max(xs)+1; W=s.win(a,min(ys)-1,b,max(ys)+1)
        if W is not None and not(getattr(s,'_in',0)):
            s.part+=1; k=s.part
            for d in(0,) if a>=0 and b<=s.w else (-s.w,0,s.w):
                W=s.win(a+d,min(ys)-1,b+d,max(ys)+1)
                if W is None: continue
                W,x,y=W; im=Image.new('L',(x.shape[1],x.shape[0]),0); ImageDraw.Draw(im).polygon([((u+d)*s.S-W[1].start,v*s.S-W[0].start) for u,v in P],fill=255); m=np.asarray(im)>0; s.same=k; s.mark(W,m if clip is None else m&clip[W],edge)
        n=s.part; Clay.poly(s,P,ramp,0,g,lo,hi,clip); s.part=max(n,s.part); s.same=0
    def done(s,_=0):
        q=s.S; H,W=s.C.shape; h,w=H//q,W//q; s.I[s.C<0]=0; s.I[(s.C>=0)&(s.I==0)]=1; cut=lambda A:A.reshape(h,q,w,q).swapaxes(1,2).reshape(h,w,q*q); B=np.sort(cut(s.C),-1); J=np.sort(cut(s.I),-1)
        def most(A,skip):                          # the value that most of the 16 have
            best=np.zeros((h,w),int); val=np.full((h,w),skip)
            for i in range(q*q): c=((A==A[...,i:i+1])&(A!=skip)).sum(-1); u=c>best; best[u]=c[u]; val[u]=A[...,i][u]
            return val,(A!=skip).sum(-1)
        c,n=most(B,-1); o=c+1; o[n<q*q/2]=0; j,_=most(J,0); j[o==0]=0
        up=np.zeros_like(j); up[1:]=j[:-1]; dn=np.zeros_like(j); dn[:-1]=j[1:]; N4=np.stack([up,dn,np.roll(j,1,1),np.roll(j,-1,1)]); o[((o>0)&(N4>j).any(0))|((o==0)&(N4>0).any(0))]=1; return o,list(s.pal)
def r3(a,b,c): return [a,b,c]
OAK=[(120,56,40),(184,96,56),(232,144,80)]; RD=[(144,24,56),(216,56,72),(255,120,112)]; GR=[(16,104,72),(48,168,80),(136,224,96)]; BL=[(32,56,144),(64,112,224),(136,184,255)]; YL=[(200,120,24),(255,200,56),(255,240,152)]; CR=[(208,152,120),(255,224,176),(255,248,224)]; ST=[(88,96,136),(144,152,184),(200,208,232)]; WT=[(176,192,224),(255,255,255),(255,255,255)]; PU=[(80,40,128),(136,80,192),(192,144,240)]; BR=[(128,40,48),(192,80,64),(232,128,88)]
# ---------------------------------------------------------------- small helpers
def cloud(c,x,y,k,r=WT,e=.6):
    c.one(); [c.ball(x+dx*k,y+dy*k,q*k,q*k*.86,r) for dx,dy,q in((-14,2,7),(-5,-4,9),(7,-3,10),(16,3,6.5))]
    c.rect(x-15*k,y+1*k,x+17*k,y+5*k,[r[1]]); c.rect(x-19*k,y+4*k,x+21*k,y+9*k,[r[0]]); c.end()
def hill(c,x,y,w,h,r,dots=1,e=.8):
    P=[(x+w*np.sin(a),y-h*np.cos(a)) for a in np.linspace(-1.571,1.571,40)]; c.poly(P+[(x+w,170),(x-w,170)],[r[1]],edge=e)
    c.poly([(x-w*.62+w*.62*np.sin(a)*.5,y-h*.98*np.cos(a)*.8) for a in np.linspace(-1.2,1.2,20)]+[(x-w*.7,y)],[r[2]]) if dots>1 else None
    if dots:
        for k in range(1,4):
            for a in np.linspace(-1.2,1.2,3+2*k): c.ball(x+w*k*.24*np.sin(a),y-h+h*.28*k+(1-np.cos(a))*h*.3*k*.5,1.6,2.3,[r[0]])
def window(c,x,y,w,h,view):
    c.rect(x-3,y-3,x+w+3,y+h+3,OAK,edge=.7); c.rect(x,y,x+w,y+h,[(136,208,255)]); m=c.C.copy(); c.ball(x+w*.3,y+h*1.1,w*.5,h*.5,GR,shine=0); c.ball(x+w*.85,y+h*1.15,w*.45,h*.6,GR,shine=0); c.ball(x+w*.7,y+h*.3,w*.16,h*.1,WT); c.ball(x+w*.6,y+h*.33,w*.12,h*.08,WT)
    Y,X=slice(int((y+h)*4),int((y+h*2)*4)),slice(None); c.C[Y,X]=m[Y,X]; q=slice(int((x+w)*4),int((x+w*2)*4)); c.C[:,q]=m[:,q]; q=slice(max(0,int((x-w)*4)),int(x*4)); c.C[:,q]=m[:,q]
    c.rect(x-3,y+h,x+w+3,y+h+3.6,OAK); c.rect(x+w/2-1,y,x+w/2+1,y+h,[OAK[2]]); c.rect(x,y+h*.45,x+w,y+h*.45+2,[OAK[2]])
    for s,a in((-1,x-5),(1,x+w+5)): c.poly([(a+s*2,y-6),(a-s*w*.36,y-6),(a-s*w*.22,y+h*.45),(a-s*2,y+h*.62),(a,y+h+6),(a+s*4,y+h+6)],RD,g=(-s*1,0),edge=.7,lo=.1,hi=1)
    c.tube([(x-9,y-6),(x+w+9,y-6)],1.4,YL,edge=.5)
def tree(c,x,y,k,r=GR,trunk=OAK):
    c.poly([(x-3*k,y),(x-2*k,y-22*k),(x+2*k,y-22*k),(x+3*k,y)],trunk,g=(1,0),edge=.6)
    B=((-9,-24,9),(9,-25,9),(0,-34,11),(0,-23,8))
    c.one(); [c.ball(x+a*k,y+b*k,q*k,q*k*.9,r) for a,b,q in B]; c.end()
def pine(c,x,y,k,snow=1):
    c.rect(x-2*k,y-6*k,x+2*k,y,OAK,edge=.6); G=[(16,64,88),(32,104,112),(72,152,144)]
    for i in range(3):
        w=(13-i*3)*k; b=y-(4+i*10)*k; c.poly([(x,b-15*k),(x+w,b),(x+w*.5,b+1.6*k),(x,b),(x-w*.5,b+1.6*k),(x-w,b)],G,edge=.7,g=(1,.3),lo=.1,hi=1)
        if snow: c.poly([(x,b-15*k),(x+w*.55,b-7*k),(x+w*.2,b-8.6*k),(x,b-6*k),(x-w*.3,b-8.6*k),(x-w*.55,b-7*k)],WT,g=(1,0))
def lamp(c,x,y,h,glow=YL):
    c.tube([(x,y),(x,y-h)],1.3,ST,edge=.6); c.ball(x,y,4,2,ST,edge=.5); c.poly([(x-4,y-h-9),(x+4,y-h-9),(x+3,y-h),(x-3,y-h)],[glow[1],glow[2]],edge=.8); c.poly([(x-5,y-h-9),(x,y-h-14),(x+5,y-h-9)],ST,edge=.7)
def house(c,x,y,w,h,wall,roof,n=2,snow=0,lit=1):
    c.rect(x,y-h,x+w,y,wall,g=(1,0),edge=.7,lo=.1,hi=1.2); c.poly([(x-4,y-h+1),(x+w*.16,y-h-w*.34),(x+w*.84,y-h-w*.34),(x+w+4,y-h+1)],roof,g=(.3,1),edge=.7)
    if snow: c.poly([(x-2,y-h-3),(x+w*.16,y-h-w*.36-2),(x+w*.84,y-h-w*.36-2),(x+w+2,y-h-3)]+[(x+w*(1-i/8),y-h-(5 if i%2 else 1.4)) for i in range(9)],WT,g=(0,-1),edge=.5)
    for i in range(n):
        a=x+w*(i+.5)/n; c.rect(a-3.4,y-h+6,a+3.4,y-h+15,[YL[1] if lit else BL[2]],edge=.9); c.rect(a-.5,y-h+6,a+.5,y-h+15,[wall[0]]); c.rect(a-3.4,y-h+10,a+3.4,y-h+11,[wall[0]])
# ---------------------------------------------------------------- far layers
def far(th):
    c=L(256,168,th,1); R=random.Random(th+5)
    if th==0:
        for x in range(0,256,32): c.rect(x,0,x+16,168,[(255,200,152)]); c.rect(x+15,0,x+16,168,[(240,168,128)])
        for x in range(0,256,16):
            for y in range(10+(x//16%2)*12,110,24): c.poly([(x+8,y-3),(x+10.4,y),(x+8,y+3),(x+5.6,y)],[RD[2]])
        window(c,34,26,46,46,0); window(c,170,26,46,46,0)
        c.rect(104,30,140,56,YL,edge=.8,g=(0,1)); c.rect(107,33,137,53,[(120,192,232)]); c.ball(121,43,8,5,[RD[1],RD[2],RD[2]]); c.poly([(114,43),(108.6,38),(108.6,48)],[RD[1]]); c.ball(125,42,1.2,1.4,[(40,24,64)])
        c.ball(155,74,0.1,0.1,RD); c.rect(0,112,256,168,[(184,96,64)]); c.rect(0,110,256,115,OAK,edge=.7)
        for x in range(0,256,32): c.rect(x+4,120,x+28,164,[(208,120,80)],edge=.7); c.rect(x+4,120,x+28,122,[(240,160,104)])
    if th==1:
        c.ball(204,30,13,13,[YL[1],YL[1],YL[2]]); [cloud(c,x,y,k) for x,y,k in((36,55,.8),(100,54,.65),(164,55,.8),(226,53,.6),(30,9,.6),(120,9,.5))]          # the rows with the sun hold nothing else: they stand still
        H1=[(56,152,152),(88,192,168),(152,232,192)]; H2=[(40,152,88),(88,208,104),(168,240,128)]
        for x,y,w,h in((20,120,46,44),(110,124,60,58),(196,120,40,36),(250,122,40,50)): hill(c,x,y,w,h,H1)
        for x,y,w,h in((66,142,44,34),(158,146,56,44),(232,142,36,26),(2,146,40,26)): hill(c,x,y,w,h,H2)
        c.rect(0,146,256,168,[H2[1]])
        for x in(30,96,190,214): tree(c,x,150,.55)
    if th==2:
        c.ball(220,96,34,34,[(255,216,120),(255,240,176),(255,240,176)],shine=0)
        for y in(96,104,112,120): h=(33.4**2-(y+1.4-96)**2)**.5-1; c.rect(220-h,y,220+h,y+1.4+(y-96)*.09,[(255,168,120)])      # no further than the sun
        for x,y,k in((150,34,.9),(30,22,.7),(90,54,.6),(236,30,.7)): cloud(c,x,y,k,[(200,72,136),(248,136,144),(255,184,144)])
        A=[(88,40,120),(120,56,144)]; x=0
        def row(ws,lo,hi):                       # buildings side by side, exactly once around
            o=[]; x=0
            while x<256: w=R.choice(ws); w=256-x if 256-x-w<min(ws) else w; o.append((x,w,R.randrange(lo,hi))); x+=w
            return o
        def panes(x,w,h,n,sx,sy,ww,wh,rgb,p,hid=()):   # windows in even rows, all of each on its own wall; none that a building in front cuts off
            k=max(1,int((w-6+sx-ww)//sx)); a0=x+(w-(k-1)*sx-ww)/2
            for i in range(k):
                for b in range(6,int(h-wh-2),sy):
                    a=a0+i*sx; y=150-h+b
                    if R.random()<p and not any(a+ww>X-1.5 and a<X+W+1.5 and y+wh>150-H-1.5 for X,W,H in hid): c.rect(a,y,a+ww,y+wh,[rgb])
        back=row((16,20,24,28),32,72); front=row((22,28,34),14,38)
        for x,w,h in back: c.rect(x,150-h,x+w,168,[A[1]],edge=.6); R.random()<.3 and c.tube([(x+w/2,150-h),(x+w/2,142-h)],.6,[A[1]]); panes(x,w,h,0,5,8,2,3,YL[1],.5,front)
        for x,w,h in front: c.rect(x,150-h,x+w,168,[(72,32,104)],edge=.6); panes(x,w,h,0,6,8,2.4,3.4,(255,176,72),.55)
    if th==3:
        c.ball(226,30,12,12,[YL[1],YL[1],YL[2]]); [cloud(c,x,y,k) for x,y,k in((108,30,1),(186,50,.7),(20,60,.6),(56,22,.7))]
        c.rect(0,100,256,168,[(64,144,224)]); c.rect(0,100,256,102,[(176,224,255)])
        for i,y in enumerate(range(108,168,7)):
            for x in range((i*23)%32,256+32,32+i%2*8): c.tube([(x,y),(x+4+i*.6,y-1.2),(x+8+i*1.2,y)],.5+i*.06,[(152,216,255)])
        for x,w in((150,46),(196,30)): hill(c,x,104,w,20,[(48,136,120),(88,184,128),(160,224,144)],0); 
        c.C[108*4:,:]=np.where(np.isin(c.C[108*4:,:],[c.col(v) for v in((88,184,128),)]),c.col((64,144,224)),c.C[108*4:,:]); c.I[104*4+2:]=-1; c.rect(100,104,232,106,[(176,224,255)])
        c.poly([(160,88),(163,52),(173,52),(176,88)],WT,g=(1,0),edge=.7,lo=.1); [c.poly([(160+3*(1-t),88-36*(1-t)),(176-3*(1-t),88-36*(1-t)),(176-3*(1-t)+.6,88-36*(1-t)+7),(160+3*(1-t)-.6,88-36*(1-t)+7)],[RD[1]]) for t in(.2,.6)]; c.rect(162,44,174,52,[YL[1]],edge=.8); c.poly([(160,44),(168,36),(176,44)],RD,edge=.7,g=(1,0))
        for x,y,k in((40,112,1),(224,120,1.2)): c.poly([(x-14*k,y),(x+14*k,y),(x+9*k,y+6*k),(x-9*k,y+6*k)],RD,edge=.6,g=(0,1)); c.tube([(x,y),(x,y-24*k)],.8,OAK); c.poly([(x+1.5*k,y-24*k),(x+12*k,y-3*k),(x+1.5*k,y-3*k)],WT,g=(1,0),edge=.6); c.poly([(x-1.5*k,y-21*k),(x-9*k,y-3*k),(x-1.5*k,y-3*k)],YL,g=(1,0),edge=.6)
    if th==4:
        A=[(56,48,104),(80,72,144),(112,104,184)]
        for y in range(0,168,12):
            for x in range(0,256,32):
                if R.random()<.36: q=x+(y//12%2)*16; c.rect(q+1,y+1,q+31,y+11,[A[0] if R.random()<.6 else A[1]])
        for x in(64,192):
            P=[(x-26,168),(x-26,76)]+[(x-26*np.cos(a),76-28*np.sin(a)) for a in np.linspace(0,np.pi,20)]+[(x+26,76),(x+26,168)]
            c.poly([(x+(a-x)*1.28,b-7*(b<140)) for a,b in P],A,edge=.7); c.poly(P,[(16,12,40)],edge=.8)
            for k in range(9): a=np.pi*(k+.5)/9; c.tube([(x-27*np.cos(a),76-29*np.sin(a)),(x-33*np.cos(a),76-35*np.sin(a))],.5,[(24,16,56)])
            for dx,dy in((-9,20),(8,34)): [c.ball(x+dx+e,76+dy,1.6,2.2,[YL[1]]) for e in(-3,3)]
        for x in(0,128): c.rect(x-9,0,x+9,168,A,edge=.8,g=(1,0),lo=.1); c.rect(x-13,8,x+13,16,A,edge=.8,g=(0,1)); c.rect(x-13,146,x+13,156,A,edge=.8,g=(0,1))
    if th==5:
        c.bare=1
        for i,(a,b,q) in enumerate(((22,10,(80,232,184)),(40,8,(96,168,248)),(12,6,(176,128,248)))): c.tube([(x,a+b*np.sin(x/256*2*np.pi*(1+i%2)+i*2)) for x in range(-20,277,24)],[3-i*.6]*13,[q])
        for _ in range(46): x,y=R.randrange(256),R.randrange(90); c.rect(x,y,x+1,y+1,[(255,255,255)])
        c.bare=0; c.ball(206,36,15,15,[(224,216,176),(255,248,208),(255,248,208)],shine=0,edge=1); [c.ball(206+a,36+b,q,q,[(224,216,176)]) for a,b,q in((-5,-4,3),(5,3,4),(-3,7,2))]
        M=[(48,64,144),(88,112,192),(144,168,232)]
        for x,w,h in((30,60,72),(120,72,92),(214,64,66)):
            c.poly([(x-w,150),(x,150-h),(x+w,150)],M,edge=.8,g=(1,0),lo=.1,hi=1.1); q=h*.38; k=w*.38; c.poly([(x,150-h),(x+k,150-h+q),(x+k*.5,150-h+q*.75),(x+k*.1,150-h+q*1.15),(x-k*.4,150-h+q*.8),(x-k,150-h+q)],WT,g=(1,0),lo=.2)
        for x in range(0,256,19): pine(c,x+R.randrange(8),152+R.randrange(4),.7+R.random()*.35,0)
        c.rect(0,150,256,168,[(152,176,232)]); [c.ball(x,154,26,7,[(192,212,248)]) for x in range(0,256,42)]
    return c.done(False)
# ---------------------------------------------------------------- near layers: things stand at y = 134
ROOFS=[(6,78,18,1),(136,60,34,0),(204,92,10,1),(306,42,12,0),(352,64,30,1),(456,50,14,1)]
CHIMNEYS={2:[(int(x+w*.68+5),int(134-h-w*.3-17)) for x,w,h,ch in ROOFS if ch],1:[(289,64)],5:[(136,65),(424,65)]}      # where smoke comes out
def near(th):
    c=L(512,168,th); B=134
    if th==0:
        W=[(136,64,48),(192,104,64),(232,152,96)]; c.rect(0,B,512,168,[W[0]]); c.rect(0,B-1,512,B+3,W,edge=.7,g=(0,1)); [c.rect(x,B+4,x+1,168,[(104,40,40)]) for x in range(0,512,24)]
        def sofa(x):
            c.rect(x+4,B-34,x+76,B-6,RD,edge=.8,g=(0,1)); [c.rect(x+a,B-31,x+a+20,B-16,RD[1:],edge=.6,g=(0,1)) for a in(9,31,53)]; c.rect(x+8,B-16,x+72,B-8,RD,edge=.7,g=(0,1)); c.ball(x+5,B-19,6,6,RD,edge=.8); c.rect(x,B-18,x+10,B-3,RD,edge=.7,g=(1,0)); c.ball(x+75,B-19,6,6,RD,edge=.8); c.rect(x+70,B-18,x+80,B-3,RD,edge=.7,g=(1,0)); c.poly([(x+17,B-28),(x+30,B-25),(x+27,B-13),(x+14,B-16)],YL,edge=.6,g=(0,1))
        def shelf(x):
            c.rect(x,B-76,x+44,B,OAK,edge=.8,g=(1,0),lo=.1); r=random.Random(x)
            for y in(B-72,B-49,B-26):
                c.rect(x+4,y,x+40,y+19,[(88,40,48)],edge=.6); q=x+5
                while q<x+35: w=r.choice((3,4,5)); h=r.choice((12,15,17)); c.rect(q,y+19-h,q+w,y+19,r.choice((RD,GR,BL,YL)),edge=.4,g=(1,0)); q+=w+.8+(r.random()<.15)*6
        def flamp(x): c.tube([(x,B),(x,B-52)],1.2,YL,edge=.6); c.ball(x,B-1,7,2.4,YL,edge=.6); c.poly([(x-6,B-70),(x+6,B-70),(x+12,B-50),(x-12,B-50)],YL,g=(1,0),edge=.8,lo=.1,hi=1.4)
        def plant(x):
            for a in(-60,-32,-8,20,48,70): c.tube([(x,B-14),(x+np.sin(np.radians(a))*13,B-32),(x+np.sin(np.radians(a))*24,B-28-np.cos(np.radians(a))*14)],[1.6,3.4,.6],GR,edge=.7)
            c.poly([(x-9,B-16),(x+9,B-16),(x+6,B),(x-6,B)],BR,edge=.8,g=(1,0),lo=.1); c.rect(x-10,B-19,x+10,B-15,BR,edge=.7,g=(0,1))
        def bowl(x): c.rect(x-20,B-24,x+20,B-20,OAK,edge=.7,g=(0,1)); [c.rect(x+a-1.6,B-20,x+a+1.6,B,OAK,edge=.6,g=(1,0)) for a in(-16,16)]; c.ball(x,B-34,12,10.6,[BL[1],(160,224,255),WT[1]],edge=.8); c.rect(x-7,B-46,x+7,B-42,[(208,240,255)],edge=.5); c.ball(x+1,B-33,4,2.6,[RD[1],(255,144,56),(255,200,120)],edge=.5); c.poly([(x-2,B-33),(x-6.4,B-36),(x-6.4,B-30)],[(255,144,56)],edge=.5)
        def cattree(x):
            c.rect(x-3.4,B-58,x+3.4,B,CR,edge=.7,g=(1,0),lo=.1); [c.tube([(x-3,B-y),(x+3,B-y-2)],.4,[CR[0]]) for y in range(5,56,4)]; c.rect(x-18,B-5,x+18,B,BL,edge=.7,g=(0,1)); c.rect(x-15,B-62,x+15,B-57,BL,edge=.7,g=(0,1)); c.rect(x-20,B-33,x+4,B-28,BL,edge=.7,g=(0,1)); c.tube([(x+11,B-57),(x+11,B-46)],.4,WT[:1]); c.ball(x+11,B-43,3.2,3.2,RD,edge=.6)
        sofa(18); flamp(116); shelf(136); plant(204); bowl(250); cattree(306); shelf(340); shelf(385); plant(446); flamp(486)
    if th==1:
        def fence(x0,x1):
            for y in(B-20,B-9): c.rect(x0,y,x1,y+4,WT,edge=.6,g=(0,1))
            for x in range(x0+4,x1-4,12): c.poly([(x,B+2),(x,B-25),(x+4,B-30),(x+8,B-25),(x+8,B+2)],WT,edge=.7,g=(1,0),lo=.1)
        def bush(x,k): 
            q=((-14,-6,10),(0,-11,13),(14,-6,10)); c.one(); [c.ball(x+a*k,B+b*k,r*k,r*k,GR) for a,b,r in q]; c.end(); [c.ball(x+a*k,B+b*k,1.6,1.6,[RD[2]],edge=.5) for a,b in((-14,-8),(-4,-15),(7,-7),(15,-9))]
        def sunflower(x,h):
            c.tube([(x,B),(x+1.5,B-h/2),(x,B-h)],1.3,GR,edge=.6); [c.ball(x+s*5,B-h*.4,4.6,2,GR,rot=-s*24,edge=.6) for s in(-1,1)]; [c.ball(x+np.cos(a)*7,B-h+np.sin(a)*7,3.4,3.4,YL,edge=.6) for a in np.linspace(0,6.28,9)[:-1]]; c.ball(x,B-h,5.4,5.4,OAK,edge=.5)
        fence(0,132); bush(24,1.1); sunflower(60,42); sunflower(76,34); sunflower(92,46); tree(c,162,B+2,1.5); bush(202,1.2); fence(228,340); house(c,248,B,54,34,CR,RD,2,lit=0); c.rect(284,B-66,294,B-47,BR,edge=.7,g=(1,0)); c.rect(282,B-69,296,B-65,CR,edge=.6,g=(0,1)); sunflower(322,38); bush(352,.9); tree(c,398,B+2,1.25); tree(c,430,B+2,1.7); bush(470,1.3); fence(492,520)
        c.bare=1; c.rect(0,B,512,168,[(56,168,72)]); [c.ball(x,B+1,9,4,[GR[1],(104,208,88),GR[2]]) for x in range(0,512,15)]; [c.ball(x*37%512,B+10+x*7%22,2.4,1.4,[(40,136,64)]) for x in range(50)]
    if th==2:
        P=[(56,24,96),(88,40,120),(128,64,152)]; T=[(88,24,80),(136,40,96),(184,72,112)]
        def rf(x,w,h,ch=1):
            c.rect(x,B-h,x+w,168,P,g=(1,0),edge=.8,lo=.1); c.poly([(x-5,B-h),(x+w*.14,B-h-w*.3),(x+w*.86,B-h-w*.3),(x+w+5,B-h)],T,g=(.2,1),edge=.8)
            for k in range(1,3):                                                # rows of tiles, from one slope of the roof to the other and no further
                l=x-5+(5+w*.14)*k/3+2.5; n=int((x+w+x-2*l)//8); q0=x+w/2-n*4; y=B-h-w*.1*k
                c.tube([p for j in range(n) for p in((q0+j*8,y),(q0+j*8+4,y+2))]+[(q0+n*8,y)],.45,[T[0]])
            m=int((w-14+7)//18); 
            for a in [x+w/2-(m*18-9)/2+j*18 for j in range(m)]: c.rect(a,B-h+10,a+9,B-h+23,[YL[1]],edge=.9); c.rect(a+4,B-h+10,a+5,B-h+23,[T[0]]); c.rect(a,B-h+15.5,a+9,B-h+16.5,[T[0]]); c.rect(a-1.6,B-h+23,a+10.6,B-h+25,[P[2]],edge=.4)
            if ch: a=x+w*.68; c.rect(a,B-h-w*.3-14,a+10,B-h-w*.16,T,edge=.8,g=(1,0),lo=.1); c.rect(a-2,B-h-w*.3-17,a+12,B-h-w*.3-13,P,edge=.7,g=(0,1))
        def tank(x):
            [c.tube([(x+a,B+10),(x+a*.8,B-34)],1.2,P,edge=.6) for a in(-12,0,12)]; c.tube([(x-11,B-8),(x+10,B-30)],.7,P); c.tube([(x+11,B-8),(x-10,B-30)],.7,P); c.rect(x-14,B-62,x+14,B-34,OAK,edge=.8,g=(1,0),lo=.1); [c.rect(x-14,B-y,x+14,B-y+1.6,[P[0]]) for y in(56,42)]; c.poly([(x-17,B-61),(x,B-76),(x+17,B-61)],T,edge=.8,g=(1,0),lo=.1)
        for x,w,h,ch in ROOFS[:3]: rf(x,w,h,ch)
        tank(112); c.tube([(320,B),(320,B-50)],1,P,edge=.6); [c.tube([(320-w,B-y),(320+w,B-y)],.8,P,edge=.5) for w,y in((10,48),(7,41),(12,34))]; rf(*ROOFS[3]); rf(*ROOFS[4]); tank(440); rf(*ROOFS[5])
        c.rect(0,B+18,512,168,[P[0]])
    if th==3:
        W=[(136,80,64),(192,128,88),(232,176,120)]
        def boat(x,r):
            c.tube([(x,B-14),(x,B-86)],1.5,OAK,edge=.7); c.poly([(x+3,B-82),(x+30,B-26),(x+3,B-26)],WT,g=(1,.4),edge=.8,lo=.2); c.poly([(x-3,B-74),(x-22,B-26),(x-3,B-26)],r,g=(1,0),edge=.8,lo=.2); c.poly([(x-3,B-86),(x-13,B-82),(x-3,B-78)],RD,edge=.6); c.poly([(x-34,B-20),(x+36,B-20),(x+26,B+2),(x-26,B+2)],r,edge=.8,g=(0,1),lo=.1,hi=1); c.rect(x-34,B-20,x+36,B-16,WT,edge=.6,g=(0,1)); [c.ball(x+a,B-10,2.6,2.6,[YL[1]],edge=.8) for a in(-14,0,14)]
        def crates(x): [(c.rect(x+a,B-b-18,x+a+18,B-b,W,edge=.8,g=(1,1)),c.rect(x+a+3,B-b-15,x+a+15,B-b-3,[W[0]],edge=.4),c.tube([(x+a+3,B-b-3),(x+a+15,B-b-15)],1.4,[W[2]])) for a,b in((0,0),(19,0),(9,18.6))]
        def shack(x): house(c,x,B,58,34,[(40,112,152),(80,168,208),(136,208,232)],RD,2,lit=0); c.rect(x+22,B-54,x+36,B-46,WT,edge=.6,g=(0,1)); c.ball(x+29,B-50,3.4,2.4,[RD[1]])
        def drum(x,r): c.rect(x,B-24,x+17,B,r,edge=.8,g=(1,0),lo=.1); [c.rect(x-1,B-y,x+18,B-y+2.6,r[1:],edge=.4) for y in(24,14,3)]
        def crane(x): c.poly([(x,B),(x+5,B-92),(x+13,B-92),(x+18,B)],YL,edge=.8,g=(1,0),lo=.1); [c.tube([(x+1+k,B-k*17),(x+17-k,B-k*17-15)],1,[YL[0]]) for k in range(5)]; c.rect(x-34,B-98,x+30,B-91,YL,edge=.8,g=(0,1)); c.rect(x+18,B-92,x+30,B-80,ST,edge=.8,g=(1,0)); c.tube([(x-28,B-91),(x-28,B-58)],.6,ST); c.tube([(x-28,B-58),(x-25,B-54),(x-29,B-51)],.9,ST)
        boat(52,BL); crates(100); shack(150); drum(218,BL); drum(238,RD); crane(296); crates(330); boat(420,GR); drum(470,YL); crates(488)
        c.rect(0,B,512,B+8,W,edge=.8,g=(0,1),lo=.1); [c.rect(x,B,x+1,B+8,[W[0]]) for x in range(0,512,16)]; [c.rect(x,B+9,x+8,168,W,edge=.8,g=(1,0),lo=.1) for x in range(10,512,48)]
    if th==4:
        W=[(96,48,72),(144,80,80),(192,120,96)]; S=[(64,56,112),(96,88,152),(144,136,200)]; M=[(48,104,112),(80,152,144),(144,208,184)]
        def barrel(x,b=0): c.ball(x,B-14-b,12,15,W,edge=.8); c.C[int((B-b)*4):int((B-b+5)*4),int((x-14)*4):int((x+14)*4)]=-1 if not b else c.C[int((B-b)*4):int((B-b+5)*4),int((x-14)*4):int((x+14)*4)]; [c.tube([(x-11.4+k,B-y-b),(x,B-y+1.6-b),(x+11.4-k,B-y-b)],1.1,S,edge=.4) for y,k in((22,1),(8,.4))]
        def pipe(P): c.tube(P,4,M,edge=.8); [c.ball(a,b,5.6,5.6,M,edge=.7) for a,b in P[1:-1]]
        def rack(x):
            c.rect(x,B-56,x+58,B,W,edge=.8,g=(0,1)); 
            for j in range(3):
                for i in range(4): c.ball(x+8+i*14,B-47+j*18,6,6,[(40,24,56)],edge=.6); c.ball(x+8+i*14,B-47+j*18,3.6,3.6,[GR,RD,BL][(i+j)%3],edge=.4)
        def lant(x): c.tube([(x,0),(x,38)],.5,S,edge=.5); c.poly([(x-5,54),(x-6,42),(x+6,42),(x+5,54)],[YL[1],YL[2]],edge=.9); c.poly([(x-8,42),(x,35),(x+8,42)],S,edge=.7); c.rect(x-6,54,x+6,57,S,edge=.6)
        def web(x,s): [c.tube([(x,0),(x+s*30*np.cos(a),30*np.sin(a))],.35,[S[2]]) for a in(.1,.5,.9,1.3)]; [c.tube([(x+s*q*np.cos(a),q*np.sin(a)) for a in(.1,.5,.9,1.3)],.35,[S[2]]) for q in(9,18,26)]
        barrel(20); barrel(46); barrel(33,27); c.tube([(74,0),(74,84)],4,M,edge=.8); c.tube([(74,84),(118,84)],4,M,edge=.8); c.ball(74,84,6.4,6.4,M,edge=.8); c.tube([(118,84),(118,B)],4,M,edge=.8); c.ball(118,84,6.4,6.4,M,edge=.8); lant(150); rack(166); web(256,1); barrel(256); c.rect(282,B-34,330,B,S,edge=.8,g=(1,1)); c.ball(306,B-17,11,11,[YL[0],(255,136,56),YL[1]],edge=1.2); [c.rect(a,B-29,a+1.6,B-5,[S[0]]) for a in(299,306,313)]; c.tube([(306,B-34),(306,0)],5,S,edge=.8); lant(356); rack(374); web(512,-1); barrel(454); barrel(482); barrel(468,27); c.tube([(440,0),(440,46)],3,M,edge=.8); c.tube([(440,46),(512,46)],3,M,edge=.8); c.ball(440,46,5,5,M,edge=.8)
        c.rect(0,B,512,168,[(40,32,80)]); c.rect(0,B-1,512,B+5,S,edge=.7,g=(0,1)); [c.rect(x,B,x+1,B+5,[S[0]]) for x in range(0,512,20)]
    if th==5:
        for x,k in((20,1.9),(60,1.4),(176,1.6),(296,2.1),(334,1.3),(452,1.8),(492,1.5)): pine(c,x,B+2,k)
        house(c,92,B,58,32,OAK,RD,2,1); house(c,210,B,48,28,[(120,64,104),(168,96,136),(208,144,176)],BL,2,1); house(c,382,B,54,34,OAK,GR,2,1); c.rect(132,B-66,140,B-48,BR,edge=.7,g=(1,0)); c.rect(130,B-69,142,B-65,WT,edge=.5); c.rect(420,B-66,428,B-50,BR,edge=.7,g=(1,0)); c.rect(418,B-69,430,B-65,WT,edge=.5)
        lamp(c,166,B,40); lamp(c,364,B,40); lamp(c,276,B,40)
        x=350; c.ball(x,B-7,10,9,WT,edge=.8); c.ball(x,B-21,7.4,7,WT,edge=.8); c.poly([(x-5,B-27),(x+5,B-27),(x+4,B-36),(x-4,B-36)],PU,edge=.7,g=(1,0)); c.rect(x-7,B-29,x+7,B-26,PU,edge=.6); [c.ball(x+a,B-22,.9,1.2,[(40,24,64)]) for a in(-2.6,2.6)]; c.poly([(x,B-20),(x+7,B-18.6),(x,B-17.6)],[(255,136,48)],edge=.4); c.tube([(x-6,B-15),(x,B-13.4),(x+6,B-15)],1.6,RD,edge=.5)
        c.bare=1; c.rect(0,B,512,168,[(208,228,255)]); [c.ball(x,B+2,16,6,WT) for x in range(0,512,26)]; [c.ball(x*41%512,B+12+x*7%18,5,1.4,[(168,196,240)]) for x in range(34)]
    return c.done(False)
def hall():
    """the Rat King's throne hall, 256 x 168 in full colour: stained glass, his throne on its steps, pillars, banners, candles, and the green goo below"""
    from clay import Toon,turn
    c=Toon(256,168,(20,14,44)); X=124; NV=[(24,32,72),(34,46,98),(46,62,124),(64,84,156)]; GO=[(136,68,16),(208,128,24),(252,192,48),(255,240,144)]; RB=[(96,12,44),(152,24,56),(216,48,64),(255,112,96)]; MB=[(96,88,144),(152,144,200),(208,204,240),(248,248,255)]; q4=lambda r:[r[0],r[1],r[2],r[2],r[3]]
    box=lambda x0,y0,x1,y1,r,**k:c.draw([(x0,y0,1),(x1,y0,1),(x1,y1,1),(x0,y1,1)],r if len(r)==5 else [r[0]]*5,**{**dict(k=1,edge=1),**k}); fl=dict(edge=0,light=0)
    box(-6,-6,262,174,[NV[1]],**fl)
    for y in range(-4,150,14):                                                          # big stones
        for x in range(-28,262,28):
            u=x+(y//14%2)*14; t=(u*7+y*3)%5; box(u+1,y+1,u+27,y+13,[NV[2] if t<2 else NV[1]],**fl); box(u+1,y+1,u+27,y+2,[NV[3] if t<2 else NV[2]],**fl); box(u,y,u+28,y+1,[NV[0]],**fl); box(u,y,u+1,y+14,[NV[0]],**fl)
    def arch(x,y0,y1,w): return [(x-w,y1,1),(x-w,y0+w,1)]+[(x-w*np.cos(a),y0+w-w*1.1*np.sin(a),1) for a in np.linspace(.15,np.pi-.15,17)]+[(x+w,y0+w,1),(x+w,y1,1)]
    # the great window
    c.draw(arch(X,10,92,37),q4(MB),k=1.6,edge=1); m=c.draw(arch(X,15,88,31.5),[(24,40,112)]*5,edge=1,light=0); GL=[(40,88,200),(64,152,232),(144,56,184),(216,64,112),(32,152,144),(88,208,152)]
    for k in range(12):                                                                 # rays of coloured glass from the middle
        a0,a1=[2*np.pi*(k+u)/12-.26 for u in(0,1)]; c.draw([(X,50,1),(X+70*np.cos(a0),50+70*np.sin(a0),1),(X+70*np.cos(a1),50+70*np.sin(a1),1)],[GL[k%6]]*5,clip=m,edge=1,light=0)
    c.oval(X,50,19,19,q4(GO),k=1.4,edge=1); c.oval(X,50,16,16,[(72,20,96)]*5,edge=1,light=0)
    G2=[GO[1],GO[1],GO[2],GO[3],GO[3]]                                                 # his own face in the middle, with its crown
    for u in(-1,1): c.oval(X+u*8.4,45.4,4.6,4.8,G2,edge=1); c.oval(X+u*8.4,45.8,2.4,2.6,[RB[2]]*5,light=0)
    c.draw([(X-8,48),(X,42.6),(X+8,48),(X+5,56),(X,61.4),(X-5,56)],G2,k=1,edge=1); [c.oval(X+u*3.4,51,1.3,1.6,[(20,14,44)]*5,light=0) for u in(-1,1)]; c.oval(X,59.6,1.7,1.4,[RB[2]]*5,edge=1,light=0); c.draw([(X-7,45,1),(X-8.6,36.6,1),(X-3.6,40.4,1),(X,34.6,1),(X+3.6,40.4,1),(X+8.6,36.6,1),(X+7,45,1)],q4(RB),k=.8,edge=1)
    # banners with a piece of cheese
    for x in(27,221):
        box(x-17,24,x+17,28,q4(GO)); [c.oval(x+u*18,26,2.6,2.6,q4(GO),edge=1) for u in(-1,1)]
        c.draw([(x-14,28,1),(x+14,28,1),(x+14,84,1),(x+7,78,1),(x,90,1),(x-7,78,1),(x-14,84,1)],q4(RB),k=1.6,edge=1); c.draw([(x-11,29,1),(x-9.4,29,1),(x-9.4,76,1),(x-11,77.6,1)],[GO[1]]*5,light=0); c.draw([(x+9.4,29,1),(x+11,29,1),(x+11,77.6,1),(x+9.4,76,1)],[GO[1]]*5,light=0)
        c.draw([(x-8,56,1),(x+5,45,1),(x+8,55,1)],[GO[3]]*5,edge=1,light=0); c.draw([(x-8,56,1),(x+8,55,1),(x+8,64,1),(x-8,65,1)],[GO[1],GO[1],GO[2],GO[2],GO[2]],k=1,edge=1,light=0); [c.oval(x+u,v,r,r,[GO[0]]*5,light=0) for u,v,r in((-3.6,60.4,1.7),(3.4,58.8,1.3),(1,62.6,1))]
    # the floor: a balcony of marble with checks that run to the middle
    box(-6,122,262,142,[(56,36,96)],k=0,light=0); Y=[122,126,131,137,142]
    for j in range(4):
        for i in range(-14,14):
            if (i+j)%2: a=lambda v,y:X+v*(12+(y-122)*.42); y0,y1=Y[j],Y[j+1]; c.draw([(a(i,y0),y0,1),(a(i+1,y0),y0,1),(a(i+1,y1),y1,1),(a(i,y1),y1,1)],[(104,72,152)]*5,**fl)
    # pillars, with a garland of red cloth between them
    for s_ in(-1,1):
        x0=X+s_*62; x1=X+s_*140; c.draw([(x0,12),((x0+x1)/2,34),(x1,12),(x1,20),((x0+x1)/2,46),(x0,20)],q4(RB),k=1.8,edge=1)
        c.draw([(X+s_*62,10),(X+s_*50,24),(X+s_*40,10),(X+s_*40,16),(X+s_*50,34),(X+s_*62,20)],q4(RB),k=1.4,edge=1)
    for x in(62,186):
        box(x-9,14,x+9,120,q4(MB),k=2.4); [c.ink([(x+u,20),(x+u,112)],MB[0],.45) for u in(-3.6,1.6)]
        box(x-13,8,x+13,14,q4(GO)); c.draw([(x-11,14,1),(x+11,14,1),(x+9,21,1),(x-9,21,1)],q4(GO),k=1,edge=1); box(x-15,-6,x+15,8,q4(MB),k=1.6)
        box(x-11,110,x+11,117,q4(GO)); box(x-14,117,x+14,125,q4(MB),k=1.4); [c.oval(x+u,17.4,1.4,1.4,[RB[2]]*5,light=0) for u in(-5,0,5)]
    # the throne on its three steps, a carpet down the middle
    for k in range(3): box(X-26-k*8,112+k*5,X+26+k*8,118+k*5,q4(MB),k=1.2)
    c.draw([(X-11,112,1),(X+11,112,1),(X+20,142,1),(X-20,142,1)],[RB[1],RB[1],RB[2],RB[2],RB[2]],k=1.4,edge=1,light=0); [c.ink([(X+u*9,112),(X+u*17.2,142)],GO[2],.6) for u in(-1,1)]; [c.ink([(X-11.4-k*3,117+k*5),(X+11.4+k*3,117+k*5)],RB[0],.5) for k in(0,1,2)]
    c.draw([(X-15,112,1),(X-15,76,1),(X-12,67),(X,62),(X+12,67),(X+15,76,1),(X+15,112,1)],q4(GO),k=1.6,edge=1); mm=c.draw([(X-10.6,104,1),(X-10.6,78,1),(X-8,72),(X,68.6),(X+8,72),(X+10.6,78,1),(X+10.6,104,1)],q4(RB),k=1.6,edge=1)
    [c.oval(X+u,v,1.1,1.1,[GO[2]]*5,light=0) for u,v in((0,76),(-5,82),(5,82),(0,88),(-5,94),(5,94))]
    for u in(-1,1): c.oval(X+u*15,68,3,3,q4(GO),edge=1); box(X+u*17-3.4,92,X+u*17+3.4,112,q4(GO)); c.oval(X+u*17,91,4.6,3.6,q4(GO),k=1,edge=1)
    c.draw([(X-12,99,1),(X+12,99,1),(X+13,106,1),(X-13,106,1)],q4(RB),k=1.2,edge=1); box(X-13.4,106,X+13.4,112,q4(GO)); c.draw([(X-7,64,1),(X-9,54,1),(X-3.4,58.6,1),(X,51.6,1),(X+3.4,58.6,1),(X+9,54,1),(X+7,64,1)],q4(GO),k=1.2,edge=1); c.oval(X,60.8,1.8,1.7,q4(RB),edge=1)
    # candles on tall golden stands
    for x in(88,160,34,214):
        b=126; c.draw([(x-7,b,1),(x-1,b-5,1),(x+1,b-5,1),(x+7,b,1)],q4(GO),edge=1); box(x-1,92,x+1,b-4,[GO[2]]); c.ink([(x-9,90),(x-7,96),(x,97),(x+7,96),(x+9,90)],GO[2],1.1); c.ink([(x-9,90.6),(x-6.4,97),(x,98.2),(x+6.4,97),(x+9,90.6)],GO[0],.4)
        for u,v in((-9,90),(0,88),(9,90)): box(x+u-1.6,v-8,x+u+1.6,v,[MB[3]]); c.draw([(x+u,v-16),(x+u+2.4,v-10.6),(x+u,v-8),(x+u-2.4,v-10.6)],[(255,120,32),(255,120,32),(255,216,64),(255,216,64),(255,216,64)],k=.8,edge=1,light=0); c.oval(x+u,v-10.4,1,1.5,[(255,252,216)]*5,light=0)
    # the front of the balcony, and the goo that runs down it
    box(-6,142,262,148,q4(GO),k=1.4); [c.oval(x,145,1.5,1.5,q4(RB),edge=1) for x in range(4,256,24)]; box(-6,148,262,176,[(30,24,64)],light=0)
    for x in range(-12,262,24): box(x,149,x+22,157,[(48,40,96)],k=1,light=0); box(x+12,159,x+34,170,[(48,40,96)],k=1,light=0)
    SL=[(16,96,56),(40,160,56),(112,224,72),(208,255,136)]
    for x,l,w in((18,11,5),(52,16,6),(84,8,4.4),(108,15,5.4),(142,10,5),(170,17,6),(204,9,4.6),(232,14,5.6)): c.draw([(x-w*1.7,147.6),(x+w*1.7,147.6),(x+w*.7,151),(x+w*.62,148+l),(x,151+l),(x-w*.62,148+l),(x-w*.7,151)],q4(SL),k=1,edge=1)
    o=c.low()[6:174,6:262]; return np.array([(20,14,44)]+list(c.pal)[0:])[o] if 0 else np.array([(0,0,0)]+list(c.pal))[o]
def job(a): return (far if a[0] else near)(a[1])
def layers():
    from multiprocessing import Pool
    with Pool(4) as p: R=p.map(job,[(1,t) for t in range(6)]+[(0,t) for t in range(6)],1)
    return [(limit([R[t][0]],R[t][1]),limit([R[t+6][0]],R[t+6][1])) for t in range(6)]
def sky(th):
    S=np.array(SKY[th],float); t=np.linspace(0,len(S)-1,168); i=np.minimum(t.astype(int),len(S)-2); return S[i]+(S[i+1]-S[i])*(t-i)[:,None]
if __name__=='__main__':
    import sys
    if sys.argv[1]=='hall':
        from PIL import Image
        Image.fromarray(hall().astype(np.uint8)).resize((1024,672),0).save(sys.argv[2]); sys.exit()
    from PIL import Image
    W=np.zeros((168*6,512,3),np.uint8)
    for t,((A,p),(B,q)) in enumerate(layers()):
        v=np.repeat(sky(t)[:,None],512,1); a=np.tile(A[0],(1,2)); v=np.where(a[...,None]>0,np.array([(0,0,0)]+p)[a],v); b=B[0]; v=np.where(b[...,None]>0,np.array([(0,0,0)]+q)[b],v); W[t*168:t*168+168]=v; print(t,len(p),len(q))
    Image.fromarray(W).resize((1024,2016),0).save(sys.argv[1])
