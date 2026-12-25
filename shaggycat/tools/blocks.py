"""The scenery: 16 x 16 blocks of four shades (0 white - 3 black), and the background decorations."""
import numpy as np
Z=lambda v=0,h=16,w=16:np.full((h,w),v)
def A(s):                                     # drawing: space . + #
    r=[l[1:-1] for l in s.strip('\n').split('\n')]; w=len(r[0]); assert all(len(l)==w for l in r),[len(l) for l in r]
    return np.array([[' .+#'.index(c) for c in l] for l in r])
def frame(v=1):                               # a solid block: black outline, light from the top left
    t=Z(v); t[0]=t[15]=3; t[:,0]=t[:,15]=3; t[1,1:14]=0; t[1:14,1]=0; t[14,2:15]=2; t[2:15,14]=2; return t
def rivets(t,v=3):
    for y in(3,12):
        for x in(3,12): t[y,x]=v
    return t
def pawbox():
    t=rivets(frame())
    for(y,x,h,w) in((3,5,3,2),(3,9,3,2),(6,3,2,2),(6,11,2,2),(8,6,1,4),(9,5,3,6)): t[y,x:x+w]=3; t[y:y+h,x:x+w]=3
    t[3,3]=t[3,12]=1; return t
def used(): t=frame(2); t[1,1:14]=1; t[1:14,1]=1; t[14,2:15]=3; t[2:15,14]=3; return rivets(t)
def crate():
    t=frame(); t[3:13,3:13]=2; t[3,3:13]=t[12,3:13]=3; t[3:13,3]=t[3:13,12]=3
    for i in range(4,12):
        for a in(i,15-i):
            t[i,a]=1
            for b in(a-1,a+1):
                if 4<=b<=11 and t[i,b]!=1: t[i,b]=3
    for i in range(4,12): t[i,i]=t[i,15-i]=1
    return t
def spikes(l=0,r=0):
    t=Z()
    for k in(0,8):
        for y in range(2,13):
            h=1 if y<4 else 2 if y<7 else 3 if y<10 else 4
            for x in range(4-h,4+h): t[y,k+x]=3 if x in(4-h,3+h) else 1 if x<4 else 2
    t[13]=3; t[14]=1; t[15]=3
    if l: t[13:,0]=3
    if r: t[13:,15]=3
    return t
def spring(top=0):                            # a pad on a coil; top: how far it is pressed down
    t=Z(); t[top,1:15]=3; t[top+1,0]=t[top+1,15]=t[top+2,0]=t[top+2,15]=3; t[top+1,1:15]=1; t[top+2,1:15]=2; t[top+3,1:15]=3
    t[14,2:14]=3; t[15,1:15]=3; t[14,4:12]=2; a,b=top+4,14                   # the coil: a wire that winds to and fro
    for y in range(a,b):
        u=(y-a+.5)/(b-a)*2.5; k=abs(u*2%2-1)*2-1 if 0 else 1-2*abs(u%1*2-1); x=7.5+k*4.4
        for q in range(16):
            d=abs(q-x); w=2.0 if b-a>6 else 2.6
            if d<w: t[y,q]=3 if d>w-1.1 else 1
    return t
FISH=A('''
|                |
|                |
|                |
|                |
|    #####     ##|
|  ##+++++##  #+#|
| #+++++++++##++#|
|#+ #+.++.++++++#|
|#++++.++.+++++# |
| #+++.++.+##++# |
| #+++++++# #+++#|
|  ##+++##   #++#|
|    ###      ###|
|                |
|                |
|                |
''')
def bell():
    t=Z()
    for y in range(3,12):
        w=[2,3,4,4,4,5,5,6,7][y-3]; t[y,8-w:8+w]=2; t[y,8-w]=t[y,7+w]=3; t[y,8-w+1:8-w+1+(1 if w<4 else 2)]=0
    t[2,6:10]=3; t[1,7:9]=3; t[11,1:15]=3; t[12:14,7:9]=3; return t
def basket():
    t=Z(0,16,32)
    for y in range(8,15):
        for x in range(2,30): t[y,x]=1 if (x//2+y//2)%2 else 2
    t[6]=3; t[6,0]=t[6,31]=0; t[7]=1; t[7,0]=t[7,31]=3; t[8,1:31]=3; t[15,3:29]=3; t[8:15,2]=3; t[8:15,29]=3
    t[2,7:25]=3; t[3,5:7]=3; t[3,25:27]=3; t[3,7:25]=0; t[4:6,5:27]=1; t[4,6:26]=0; t[4:6,4]=t[4:6,27]=3; return t
def cap(t,l,r,rows=slice(0,16)):              # close the ends with an outline
    t=t.copy()
    if l: t[rows,0]=3
    if r: t[rows,15]=3
    return t
def plank(th,l=0,r=0):
    t=Z(); t[0]=3; t[1]=0; t[2:4]=1; t[4]=2; t[5]=3
    if th==0: t[3,2:6]=2; t[2,9:13]=2
    if th==1: t[1]=1; t[1,::4]=0; t[1,1::4]=0; t[2:5]=2; t[3,3:6]=1; t[3,11:14]=1
    if th==2: t[1:5,7]=3; t[1:5,15]=3; t[1:4,6]=2; t[1:4,14]=2
    if th==4: t[3,2:6]=2; t[2,9:13]=2
    if th==6: t[2:4]=1; t[2,::4]=0; t[3,2::4]=2
    if th==5: t[1:3]=0; t[2,3:5]=1; t[2,10:13]=1
    if th==3: t[2:5]=2; t[2,3:5]=0; t[2,11:13]=0; t[3,3:5]=3; t[3,11:13]=3
    t=cap(t,l,r,slice(0,6))
    for on,xs in((l,(2,3,4)),(r,(13,12,11))):  # a bracket under each end
        if on: t[6,list(xs)]=3; t[7,list(xs[:2])]=3; t[8,xs[0]]=3
    return t
CRUMB=A('''
|################|
|#   .  #    .  #|
|#. ... # ... ..#|
|#...+.#. ..+...#|
|#++++#.+++++#++#|
| ## ### ## ##.# |
|   #  #   #  #  |
|                |
|    +      .    |
|          +     |
|                |
|                |
|                |
|                |
|                |
|                |
''')
def ground(th):
    if th==0:                                 # floorboards
        a=Z(1); a[0]=3; a[1]=0; a[7]=2; a[8]=3; a[9]=0; a[14]=2; a[15]=3; a[1:8,5]=3; a[9:15,12]=3
        for y,x,n in((3,8,5),(5,0,3),(11,3,6),(13,7,4)): a[y,x:x+n]=2
        b=Z(2); b[7]=3; b[15]=3; b[0:7,9]=3; b[8:15,3]=3; b[0,:9]=1; b[0,10:]=1; b[8,:3]=1; b[8,4:]=1
        for y,x,n in((3,2,5),(5,11,4),(11,6,6)): b[y,x:x+n]=1
    elif th==1:                               # grass over earth
        d=[3,4,5,4,3,4,6,5,3,4,5,6,4,3,5,4]; a=Z(2); a[0]=3; a[1]=0
        for x in range(16): a[2:d[x],x]=1; a[d[x],x]=3
        b=Z(2)
        for t,P in((a,((9,3),(12,10))),(b,((2,11),(6,4),(10,12),(13,6)))):
            for y,x in P: t[y,x:x+3]=1; t[y+1,x:x+3]=3
    elif th==2:                               # tiles over brick
        a=Z(1); a[0]=3
        for r in range(3):
            y=1+r*4
            for x in range(16):
                k=(x+(r%2)*4)%8; a[y:y+3,x]=1; a[y,x]=0
                if k==0: a[y:y+3,x]=3
                if k==7: a[y:y+3,x]=2
                a[y+3,x]=3
        a[13]=2; a[14]=2; a[15]=3
        b=Z(1)
        for i,y in enumerate(range(0,16,4)): b[y+3]=2; b[y:y+3,3 if i%2==0 else 11]=2
    elif th==4:                               # the boards of the pier, on beams
        a=Z(1); a[0]=3; a[1]=0; a[7]=3; a[2:7,7]=2; a[2:7,15]=2; a[6]=2; a[3,1:5]=2; a[4,10:13]=2; q=Z(3); q[:,2:7]=1; q[:,2]=0; q[:,6]=2; q[:,10:15]=1; q[:,10]=0; q[:,14]=2; a[8:]=q[8:]; a[9:11]=np.where(a[9:11]==3,2,a[9:11])
        b=q.copy(); b[4]=np.where(b[4]==3,2,b[4]); b[12]=np.where(b[12]==3,2,b[12])
    elif th==6:                               # the marble of the throne hall
        c=np.kron(np.array([[1,2],[2,1]]),np.ones((8,8),int)); c[7::8]=3; c[:,7::8]=3; c[0::8]=np.where(c[0::8]==3,3,0); a=c.copy(); a[0]=3; a[1]=0; b=c
    elif th==5:                               # snow over ice
        d=[5,6,7,6,5,6,8,7,5,6,7,8,6,5,7,6]; a=Z(1); a[0]=3
        for x in range(16): a[1:d[x],x]=0; a[d[x],x]=2
        b=Z(1)
        for t,P in((a,((11,3),(13,10))),(b,((2,11),(6,4),(10,12),(13,6)))):
            for y,x in P: t[y,x:x+3]=0; t[y+1,x+1:x+4]=2
    else:                                     # big stones
        a=Z(2)
        for y in(0,8): a[y]=3; a[y+1]=1
        a[1:8,7]=3; a[1:8,8]=1; a[9:16,15]=3; a[9:16,0]=1
        b=a                                   # the same light on every layer
    return a,b
def block(th):
    if th==6:                                 # a pillar
        t=Z(1)
        for x,v in enumerate((3,0,1,2,0,1,1,2,0,1,1,2,0,1,2,3)): t[:,x]=v
        return t
    if th==4:                                 # a shipping crate
        t=frame(1); t[2:14,2:14]=1
        for x in(4,7,10): t[2:14,x]=2; t[2:14,x+1]=0
        t[2,2:14]=3; t[13,2:14]=3; return t
    if th==5:                                 # ice
        t=frame(1)
        for k in range(4,9): t[k,12-k]=t[k,13-k]=0
        for k in range(9,12): t[k,20-k]=0
        return t
    if th==0:                                 # a shelf of books
        t=Z(3)
        for x,w,top,s in((1,3,3,1),(5,2,4,2),(8,3,2,1),(12,3,3,2)):
            t[top:13,x:x+w]=s; t[top:13,x]=0 if s==1 else 1; t[top+2,x:x+w]=3; t[10,x:x+w]=3
        t[14,1:15]=1; return t
    if th==1:
        t=frame()
        for y,x in((4,4),(4,10),(8,7),(11,3),(11,11)): t[y,x:x+2]=2; t[y+1,x+1]=2
        return t
    if th==2:
        t=Z(2)
        for y in(0,5,10,15): t[y]=3
        for y,x in((1,4),(1,12),(6,0),(6,8),(11,4),(11,12)): t[y:y+4,x]=3
        for y in(1,6,11):
            for x in range(16):
                if t[y,x]!=3: t[y,x]=1
        return t
    t=frame(2); t[1,1:14]=1; t[1:14,1]=1; t[14,2:15]=2; t[2:15,14]=2
    for y in(3,11):
        for x in(3,11): t[y,x:x+2]=0; t[y+1,x:x+2]=3
    return t
# ---------------------------------------------------------------- the background: one light grey on white
def cloud():
    y,x=np.mgrid[-1:17,-1:33]; m=(((x-8)/7.2)**2+((y-10)/4.4)**2<1)|(((x-16)/7.5)**2+((y-7.5)/6)**2<1)|(((x-24.5)/6)**2+((y-10.5)/4)**2<1)
    e=m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)); sh=m&(~np.roll(m,-2,0)|~np.roll(m,-3,0)); return (e|sh)[1:17,1:33].astype(int)
def window():
    w=Z(0,32,32); w[1:29,3:29]=1; w[3:14,5:15]=0; w[3:14,17:27]=0; w[16:27,5:15]=0; w[16:27,17:27]=0; w[29:31,1:31]=1
    for y0,x0 in((4,6),(17,18)):
        for i in range(5): w[y0+4-i,x0+i]=1
        for i in range(3): w[y0+6-i,x0+2+i]=1
    return w
LAMP=np.vstack([A('''
|                |
|     ......     |
|     .    .     |
|    .      .    |
|    .      .    |
|   .        .   |
|   .        .   |
|  ............  |
|       ..       |
|       ..       |
|       ..       |
|       ..       |
|       ..       |
|       ..       |
|       ..       |
|       ..       |
'''),A('\n'.join(['|       ..       |']*12+['|      ....      |','|    ........    |','|   ..........   |','|   ..........   |']))])
PICTURE=A('''
|                |
| .............. |
| .            . |
| . .......... . |
| . .        . . |
| . .   ..   . . |
| . .  .... .. . |
| . . ........ . |
| . . ........ . |
| . .  .... .. . |
| . .   ..   . . |
| . .        . . |
| . .......... . |
| .            . |
| .............. |
|                |
''')
FENCE=A('''
|   .       .    |
|  ...     ...   |
| .....   .....  |
| .   .   .   .  |
| .   .   .   .  |
|..   .....   ...|
|..   .....   ...|
| .   .   .   .  |
| .   .   .   .  |
| .   .   .   .  |
| .   .   .   .  |
|..   .....   ...|
|..   .....   ...|
| .   .   .   .  |
| .   .   .   .  |
| .....   .....  |
''')
FLOWER=A('''
|                |
|   .. ..        |
|  .......       |
|  ...  ..       |
|  ..  ...       |
|  .......       |
|   .. ..   . .  |
|     .    ..... |
|     .    ..... |
|  .  .     ...  |
|  .. .      .   |
|   ...  .   .   |
|     . ..   .   |
|     ...  . .   |
|     .     ..   |
|     .      .   |
''')
def moon():
    y,x=np.mgrid[0:32,0:32]; return ((((x-15)**2+(y-16)**2<170)&((x-20.5)**2+(y-13)**2>=125))).astype(int)
STAR=A('''
|                |
|                |
|        .       |
|        .       |
|       . .      |
|     ..   ..    |
|       . .      |
|        .       |
|        .       |
|                |
|                |
|                |
|  .             |
| ...            |
|  .             |
|                |
''')
def town():
    t=Z(0,64,32); t[5:,1:15]=1; t[3:5,3:6]=1; t[13:,15:31]=1; t[13:,15]=0    # the lower half shows where there is no roof in front
    for y in range(8,64,6):
        for x in(4,9): t[y:y+3,x:x+3]=0
    for y in range(20,64,6):
        for x in(18,22,26): t[y:y+3,x:x+2]=0
    return t
def pipe():                                   # from the ceiling to the floor
    p=Z(); p[:,4]=p[:,11]=1; p[:,8:10]=1; j=p.copy(); j[5:10,2:14]=1; j[6:9,3:13]=0; j[7,4:12]=1
    return np.vstack([p,j,p,p,j,p])
CRACK=A('''
|                |
|  ............  |
|  .     .    .  |
|  .     .    .  |
|  .     .    .  |
|................|
|.    .      .  .|
|.    .      .  .|
|.    .      .  .|
|................|
|   .     .   .  |
|   .     .   .  |
|   .     .   .  |
|   ...........  |
|                |
|                |
''')
VENT=A('''
|                |
|                |
| .............. |
| .            . |
| . .......... . |
| .            . |
| . .......... . |
| .            . |
| . .......... . |
| .            . |
| . .......... . |
| .            . |
| .............. |
|                |
|                |
|                |
''')
def sketch(w,h,f):
    from PIL import Image,ImageDraw
    im=Image.new('L',(w,h),0); f(ImageDraw.Draw(im)); return np.asarray(im).astype(int)
def boat(d):
    d.polygon([(14,2),(14,20),(3,20)],outline=1); d.polygon([(17,5),(17,20),(27,20)],outline=1); d.line((15,0,15,24),fill=1); d.polygon([(2,24),(30,24),(26,31),(6,31)],outline=1); d.line((4,27,28,27),fill=1)
def light(d):
    d.rectangle((5,6,10,13),outline=1); d.polygon([(4,6),(8,1),(11,6)],outline=1); d.line((3,14,12,14),fill=1); d.line((4,14,2,63),fill=1); d.line((11,14,13,63),fill=1)
    for y in(22,36,50): d.rectangle((4,y,11,y+6),fill=1)
def pine(d):
    d.rectangle((14,42,17,47),outline=1)
    for k,(y,w) in enumerate(((2,6),(12,9),(24,13))): d.polygon([(15,y),(15-w,y+16),(16+w,y+16)],fill=0,outline=1); d.line((15-w+3,y+14,16+w-3,y+14),fill=1)
def snowman(d):
    d.ellipse((1,14,14,30),outline=1); d.ellipse((3,5,12,14),fill=0,outline=1); d.rectangle((5,0,10,4),fill=1); d.line((3,5,12,5),fill=1); d.point([(6,9),(9,9),(8,18),(8,22),(8,26)],fill=1); d.line((3,15,12,15),fill=1)
FLAKE=A('\n'.join(['|                |']*3+['|       .        |','|     . . .      |','|      ...       |','|    .......     |','|      ...       |','|     . . .      |','|       .        |']+['|                |']*2+['|            .   |','|           ...  |','|            .   |','|                |']))
def throne():                                 # the Rat King's hall: curtains, candles and the throne; 160 x 96
    from PIL import Image,ImageDraw
    im=Image.new('L',(160,96),0); d=ImageDraw.Draw(im)
    for y in range(6):                        # a papered wall
        for x in range(10):
            X,Y=x*16+8,y*16+8
            d.line((X,Y-2,X,Y+2),fill=1); d.line((X-2,Y,X+2,Y),fill=1); d.point([(X-1,Y-1),(X+1,Y-1),(X-1,Y+1),(X+1,Y+1)],fill=1); d.point((X-8,Y-8),fill=1)
    # the throne: a high back with a crown on it, a cushion, arms, two steps
    d.rectangle((66,32,93,82),fill=0,outline=2); d.rectangle((68,34,91,80),outline=1); d.rectangle((70,36,89,60),fill=1)
    for y in range(40,60,8):
        for x in range(74 if y//8%2 else 78,88,8): d.rectangle((x,y,x+1,y+1),fill=0)
    d.rectangle((64,28,69,33),fill=0,outline=2); d.rectangle((90,28,95,33),fill=0,outline=2); d.point([(66,30),(92,30)],fill=1)
    d.polygon([(71,32),(71,22),(75,27),(79,19),(80,19),(84,27),(88,22),(88,32)],fill=1,outline=2); d.rectangle((72,30,87,31),fill=0)
    d.rectangle((62,56,69,82),fill=0,outline=2); d.rectangle((90,56,97,82),fill=0,outline=2); d.rectangle((60,52,70,57),fill=1,outline=2); d.rectangle((89,52,99,57),fill=1,outline=2)
    d.rectangle((70,62,89,70),fill=0,outline=2); d.rectangle((72,64,87,66),fill=1); d.line((65,60,65,80),fill=1); d.line((94,60,94,80),fill=1)
    d.rectangle((56,83,103,89),fill=0,outline=2); d.line((58,85,101,85),fill=1); d.rectangle((48,89,111,96),fill=0,outline=2); d.line((50,91,109,91),fill=1); d.line((50,93,109,93),fill=1)
    for X in(40,120):                         # candles
        d.rectangle((X-1,50,X,90),fill=1); d.rectangle((X-5,90,X+4,95),fill=1); d.line((X-7,95,X+6,95),fill=2)
        d.arc((X-8,38,X+7,57),0,180,fill=2); d.line((X-1,46,X-1,58),fill=2); d.line((X,46,X,58),fill=2)
        for x,y in((X-8,46),(X-1,42),(X+6,46)):
            d.rectangle((x-1,y-7,x+2,y),fill=0,outline=2); d.line((x,y-12,x,y-9),fill=2); d.line((x+1,y-11,x+1,y-9),fill=2)
    a=np.asarray(im).astype(int).copy()
    c=np.zeros((96,24),int)-1                 # a curtain, gathered by a cord
    for y in range(96):
        w=22-(13*np.sin(np.pi*min(y,58)/58/2)**2 if y<58 else 13-(y-58)*.17)
        for x in range(int(w)+1):
            u=x/w*4; c[y,x]=2 if x>=int(w) or u%1<.2 else 1 if u%1<.62 else 0
    c[56:60]=-1; c[56:60,:12]=1; c[55,:12]=c[60,:12]=2; c[56:60,11]=2; c[57,:11]=0
    for s in(0,1):
        q=a[:,16:40] if not s else a[:,120:144][:,::-1]; q[c>=0]=c[c>=0]
    for x in range(160):                      # the valance above
        k=x%16; h=12+int(round(4*np.sin(np.pi*(k+.5)/16))); a[:h,x]=1; a[h-3,x]=0; a[h,x]=2; a[:h-4,x]=2 if k in(0,) else 0 if k in(5,6,10) else 1
    a[0]=2; a[1]=0
    return a
def sea():                                    # the top of the water, and below
    a=Z(1); a[:3]=0
    for x in range(16): y=(2,2,1,1,2,2,3,3)[x%8]; a[:y,x]=0; a[y,x]=3; a[y+1,x]=0
    b=Z(1)
    for t,P in((a,((8,2),(12,9))),(b,((2,10),(6,3),(11,8),(14,1)))):
        for y,x in P: t[y,x:x+4]=2
    return a,b
def back(th):
    e=Z()
    if th==4: return e,dict(cloud=cloud(),boat=sketch(32,32,boat),light=sketch(16,64,light))
    if th==5: return e,dict(cloud=cloud(),pine=sketch(32,48,pine),snowman=sketch(16,32,snowman),flake=FLAKE)
    if th==0: e[4,4]=e[12,12]=1; return e,dict(window=window(),lamp=LAMP,frame=PICTURE)
    if th==1: return e,dict(cloud=cloud(),fence=np.hstack([FENCE,FENCE]),flower=FLOWER)
    if th==2: return e,dict(moon=moon(),star=STAR,town=town())
    if th==6: return e,dict(hall=throne())
    e[3,2:7]=1; e[11,9:14]=1; return e,dict(pipe=pipe(),crack=CRACK,vent=VENT)
