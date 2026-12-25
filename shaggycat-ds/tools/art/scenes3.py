"""Pictures only the larger machines get: the wine cellar and the Rat King's hall, in stone that looks like stone. python scenes3.py out_dir far|near|hall night [scale]"""
import os; os.environ.setdefault('TOON','0')
from scenes import *
import scenes as SC
def stones(c,n=5,k=.62,sc=2.2):
    """n kinds of one stone: lighter, darker, some a little brown, with stains and a rough skin"""
    r=np.random.RandomState(7); L=[]
    for i in range(n): v=.72+.5*i/(n-1); w=r.uniform(-.06,.06); q=(c[0]*v*(1+w),c[1]*v,c[2]*v*(1-w)); L.append(mat(f'st{c}{i}',q,.88,.25,noise=(tuple(a*k for a in q),sc,.95,8),bump=(7,.75)))
    return L
def wall(W,z,y0,y1,m,open_=None,seed=1,deep=.5,h=(.62,.86),w=(.9,1.9)):
    """courses of stones of many lengths; goes on at both sides. open_(x, y): no stone there"""
    r=np.random.RandomState(seed); y=y0
    while y<y1:
        q=r.uniform(*h); X=[-W/2]; 
        while X[-1]<W/2-w[1]*.8: X.append(X[-1]+r.uniform(*w))
        X[-1]=W/2; o=r.uniform(0,1.2)
        for a,b in zip(X,X[1:]):
            x=((a+b)/2+o+W/2)%W-W/2
            hit=lambda l,h_:any(open_(((l+(h_-l)*d+W/2)%W)-W/2,y+e) for d in(.06,.5,.94) for e in(.12,q-.12)); zz=z+r.uniform(-.07,.07); mm=m[r.randint(len(m))]; P=[(x-(b-a)/2,x+(b-a)/2)]
            if open_ and hit(*P[0]):      # cut the stone where the opening begins
                n=8; t=[P[0][0]+(b-a)*i/n for i in range(n+1)]; P=[]
                for l,h_ in zip(t,t[1:]):
                    if hit(l,h_): continue
                    if P and abs(P[-1][1]-l)<1e-6: P[-1]=(P[-1][0],h_)
                    else: P.append((l,h_))
            for l,h_ in P: box(((l+h_)/2,y+q/2,zz),(h_-l-.045,q-.045,deep),mm,.055,seg=3)
        y+=q
def archway(x,y,r,m,z=0,d=.9,legs=True,n=11):
    """cut stones round an opening: r wide to each side, its arch begins at y"""
    for i in range(n): q=-math.pi/2+(i+.5)*math.pi/n; box((x+(r+.36)*math.sin(q),y+(r+.36)*math.cos(q),z),((r+.36)*math.pi/n-.05,.78 if i!=n//2 else 1.06,d),m[(i*3)%len(m)],.05,roll=math.degrees(q),seg=3)
    if legs:
        for s in(-1,1):
            for k in range(int(y/.66)+1): box((x+s*(r+.40),.33+k*.66,z),(.86 if k%2 else .72,.62,d),m[(k*5+s)%len(m)],.05,seg=3)
def cask(x,y,z,s,m=None):
    """a barrel that lies on its side, its head towards us"""
    w=wood('94592c','4c2a12',2.4); g=metal('5c6070',.42); o=[lathe([(.01,-.9),(.62,-.9),(.72,-.45),(.76,0),(.72,.45),(.62,.86),(.56,.80),(.01,.80)],w,(x,y,z),40,s=s,pitch=90)]; [lathe([(r+.012,a-.07),(r+.03,a),(r+.012,a+.07)],g,(x,y,z),40,s=s,pitch=90) for r,a in((.66,.72),(.735,.34),(.735,-.34))]; [box((x+(k-2)*.26*s,y,z+.815*s),(.012*s,(1.12-.10*abs(k-2)**2)*s,.01),M('38200e',.9),0) for k in range(5)]; lathe([(.055,0),(.05,.16)],g,(x,y-.30*s,z+.80*s),12,s=s,pitch=90); box((x,y-.30*s,z+.98*s),(.05*s,.20*s,.05*s),g,.01)
def lantern_(x,y,z,s=1.,night=0,p=120,rod=6.):
    """hangs from the roof by a chain"""
    g=metal('3c3a40',.45); c='ffb050'; tube([(x,y+.95*s,z),(x,y+rod,z)],.035*s,g,6); lathe([(.05,.92),(.12,.86),(.34,.66),(.36,.60)],g,(x,y,z),8,s=s); lathe([(.20,.02),(.26,.60)],glow('ffcf70',5.),(x,y,z),8,s=s); [tube([(x+.21*s*math.sin(a),y+.02*s,z+.21*s*math.cos(a)),(x+.27*s*math.sin(a),y+.6*s,z+.27*s*math.cos(a))],.022*s,g,6) for a in np.arange(8)*.785]; lathe([(.02,-.10),(.26,-.04),(.27,.03)],g,(x,y,z),8,s=s); lamp0((x,y+.3*s,z+1.2),c,p,.25); lamp0((x,y+.2*s,z-.2),c,p*.5,.3)
def cellar_far(W,night):
    c=(.36,.35,.40) if not night else (.26,.30,.42); m=stones(c); mw=stones((.44,.36,.30) if not night else (.27,.29,.38)); warm='ff9a40'; box((0,8,-9),(W+20,30,.2),mat('dark','0a0a14',1.),0).name='plane'
    A=(-12.,0.,12.); R=3.5; Y=4.6
    def op(x,y): return any((abs(((x-a+W/2)%W)-W/2)<R+.55 and y<Y) or (((x-a+W/2)%W-W/2)**2+(y-Y)**2<(R+.62)**2 and y>=Y) for a in A)
    wall(W,-.6,0,19,m,op,3); [archway(a,Y,R,mw,-.35,1.25,n=13) for a in A]
    # a second room behind every arch, and what it holds
    for i,a in enumerate(A):
        z=-6.2; o2=(lambda x,y,a=a:(abs(x-a)<1.35 and y<3.4) or ((x-a)**2+(y-3.4)**2<1.2**2 and y>=3.4)) if i!=0 else None
        r=np.random.RandomState(40+i); y=0
        while y<10:
            q=r.uniform(.5,.7); x=a-5.2+r.uniform(-.6,0)
            while x<a+5.2:
                l=r.uniform(.8,1.6)
                if not(o2 and any(o2(x+l*k,y+q/2) for k in(.1,.5,.9))): box((x+l/2,y+q/2,z),(l-.04,q-.04,.5),mw[r.randint(5)],.045)
                x+=l
            y+=q
        for s in(-1,1): 
            for k in range(14): box((a+s*4.5,.3+k*.62,-3.4),(.6,.58,5.6),m[(k*3+i)%5],.05)
        if i==0:      # casks, three rows high
            for row,ys in enumerate((.95,2.45,3.95)): [cask(a-2.6+(row%2)*.86+k*1.72,ys,-3.6,1.12) for k in range(4-(row%2) if row<2 else 3)]
            [box((a,.18+q*1.5,-3.6),(7.2,.16,1.5),wood('6c4220','3a200e',2.),.03) for q in range(3)]
        elif i==1:      # stairs up into the light
            archway(a,3.4,1.35,m,z+.1,.7,n=9); [box((a,.14+k*.30,-6.6-k*.42),(2.7,.32,.6),mw[k%5],.03) for k in range(12)]; box((a,5,-12.2),(6,10,.1),glow('ffcf80' if not night else '7090d8',1.1),0); lamp0((a,4.4,-8.),'ffc070' if not night else '80a0ff',300,.6); [cask(a+s*2.5,.80,-4.4,1.0) for s in(-1,1)]; cask(a-2.5,2.3,-4.6,.9)
        else:      # a barred window high up, with shelves of cheese under it
            archway(a,3.4,1.35,m,z+.1,.7,n=9); g=glow('ffd890' if not night else 'a8c8ff',1.6); box((a,3.2,-6.7),(2.8,4.,.1),g,0); box((a,1.0,-6.4),(2.8,2.0,.4),mw[1],.05); [box((a+k*.45,3.4,-6.2),(.09,3.4,.09),metal('30323c',.5),.02) for k in range(-2,3)]; [box((a,q,-6.2),(2.7,.09,.09),metal('30323c',.5),.02) for q in(2.7,3.7)]; lamp0((a,3.6,-4.6),'ffd8a0' if not night else 'a0c0ff',220,.7)
            for s in(-1,1):
                [box((a+s*2.75,q,-4.6),(1.7,.12,1.1),wood('6c4220','3a200e',2.),.03) for q in(.7,1.9,3.1)]; [TH.cheese_((a+s*2.75+d,q+.06,-4.5),.78,col) for q,d,col in((.7,-.3,'f0b838'),(1.9,.25,'d84038'),(3.1,-.1,'f0c858'),(.7,.45,'d84038'))]
        lantern_(a+(1.7 if i%2 else -1.5),5.0,-2.6,1.05,night,300 if not night else 200,5)
    for x in(-6.,6.,18.):      # torches between the arches
        s=metal('34343c',.5); box((x,5.4,-.15),(.26,.9,.2),s,.04); lathe([(.08,0),(.24,.42),(.28,.5)],s,(x,5.7,.35),14); fire((x,6.15,.35),.85); lamp0((x,6.9,1.3),warm,330 if not night else 230,.25)
        for k in range(3): tube([(x+.9+k*.5,9.8-k*.3,.0),(x+.95+k*.5,8.6-k*.5,.1)],.03,s,6) if 0 else None
    w=wood('54331a','2a180a',1.4); [box((x,12.6,1.0),(1.0,1.1,4.6),w,.07) for x in(-18,-6,6,18)]; box((0,13.4,2.2),(W+20,.8,1.),w,.06).name='plane'
    fl=stones((.30,.29,.34) if not night else (.22,.25,.36),5,.6,1.6); r=np.random.RandomState(9)
    for j in range(8):
        n=20; z=-8+j*1.5; [box((-W/2+(i+(j%2)*.5+.5)*W/n,-.15,z),(W/n-.05,.3,1.45),fl[r.randint(5)],.05) for i in range(n)]
    box((0,-1.6,4.6),(W+20,3,.6),fl[0],.05).name='plane'
def cellar_near(W,night):
    c=(.42,.40,.46) if not night else (.30,.34,.48); m=stones(c,5); g=metal('4c4e58',.45)
    for x in(-13,4):
        for j in range(18): q=(j*7)%3; box((x,.55+j*.98,-1.6),(1.72 if j else 2.2,.94,1.7 if j else 2.2),m[(j*3)%5],.07); 
        box((x,4.4,-1.6),(1.9,.16,1.9),g,.03); lathe([(.07,0),(.22,.4),(.26,.48)],g,(x,3.3,-.35),14); fire((x,3.72,-.35),.7); lamp0((x,4.4,.7),'ffa048',170 if not night else 150,.25)
    TH.ALL['rack']((-8.4,0,-1.4),0,1.35); [TH.ALL['barrel']((x,y,-1.25),0,1.7) for x,y in((-3.6,0),(-1.9,0),(-2.75,1.86))]; TH.ALL['cheeses']((8.2,0,-1.4),0,1.3); TH.ALL['jar']((11.6,0,-1.0),0,1.35); TH.ALL['pipes']((14.4,0,-1.8),0,1.5); TH.ALL['chest']((.9,0,-1.0),-10,1.1)
    lantern_(-8.2,8.6,-.6,1.3,night,190,9); lantern_(10.4,9.4,-.6,1.3,night,190,9); box((0,-.3,0),(W+20,.6,4.4),stones((.30,.29,.34) if not night else (.22,.25,.36))[1],.02).name='plane'
def fishgold(x,z,n,seed,w=3.,h=2.2):
    """a heap of coins with the stolen golden fish on it"""
    r=np.random.RandomState(seed); g=metal('ffbe28',.22); g2=metal('f09c18',.30); ball((x,-.2,z),(w*.96,h*.93,w*.6),g2,40)
    for i in range(n):
        a=r.uniform(0,6.283); q=r.uniform(0,1)**.6; X,Z=x+w*q*math.sin(a),z+w*.62*q*math.cos(a); y=(h)*math.sqrt(max(0,1-q*q))-.18
        if y<-.1: continue
        lathe([(.01,-.03),(.17,-.03),(.18,0),(.17,.03),(.01,.03)],g if i%3 else g2,(X,max(.04,y),Z),14,pitch=r.uniform(-50,60),yaw=r.uniform(0,360))
    for k in range(5): a=-1.2+k*.6; fish_((x+w*.62*math.sin(a),h*.74*math.cos(a*.8)+.10,z+w*.5+.1),.72,'f8a020','ffd860',yaw=r.uniform(-20,20))
def hall(W,night=0):
    m=stones((.27,.24,.40),5,.6,1.8); mt=stones((.42,.37,.52),5,.65,1.8); g=metal('ffbc34',.24); red=cloth('b01830','600818'); moon='8cb0ff'
    X=(-10.6,-6.2,6.2,10.6)      # tall windows with a point
    def op(x,y): return any(abs(x-a)<1.45 and 2.6<y<10.4 for a in X) or (abs(x)<3.3 and y<12.6)
    wall(W+14,-3.4,0,19,m,op,11,.6,(.8,1.0),(1.3,2.4)); box((0,8,-4.2),(W+6,30,.1),mat('d','0c0a1c',1.),0)
    pt=lambda a,w,y0,y1,k=0:[(a-w,y0),(a+w,y0),(a+w,y1-w*1.5)]+[(a+w-(w)*math.sin(q)*1.0,y1-w*1.5+w*1.5*(1-(1-math.sin(q))**1.6)) for q in np.linspace(.15,1.35,7)]+[(a,y1)]+[(a-w+(w)*math.sin(q)*1.0,y1-w*1.5+w*1.5*(1-(1-math.sin(q))**1.6)) for q in np.linspace(1.35,.15,7)]+[(a-w,y1-w*1.5)]
    for a in X:
        slab(pt(a,1.15,3.0,10.2),.05,glow('5878d0',.75),-3.9,0); [box((a+k*.58,6.4,-3.6),(.09,7.4,.12),mt[1],.02) for k in(-1,0,1)]; [box((a,y,-3.6),(2.4,.09,.12),mt[1],.02) for y in(4.4,5.8,7.2,8.4)]; box((a,2.75,-3.1),(3.1,.42,.9),mt[3],.06)
        for s in(-1,1): [box((a+s*1.42,3.3+k*.8,-3.2),(.52,.76,.8),mt[(k*3)%5],.05) for k in range(7)]
        q=pt(a,1.42,3.0,10.7); tube([(x,y,-3.1) for x,y in q[2:-1]],.25,mt[2],8); lamp0((a,6.5,-2.2),moon,110,.9)
    # the great arch behind the throne, a curtain in it and his sign: a crowned cheese
    [box((s*3.75,.45+k*.9,-2.9),(1.05 if k%2 else .9,.86,1.4),mt[(k*2)%5],.06) for s in(-1,1) for k in range(10)]; archway(0,9.0,3.25,mt,-2.9,1.4,False,13); V=[];F=[]; n=72;p=14
    for j in range(p+1):
        for i in range(n+1): u=i/n; v=j/p; V.append(((u-.5)*6.9,12.6-v*12.5,-3.4+.22*math.sin(u*50)*(.5+.5*v)))
    F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(p) for i in range(n)]; obj('drape',V,F,red)
    lathe([(1.55,-.05),(1.62,0),(1.55,.12),(1.30,.12),(1.28,.0)],g,(0,8.0,-2.9),48,pitch=90); lathe([(.01,0),(1.32,0)],cloth('341040','1c0828'),(0,8.0,-2.92),40,pitch=90); o=slab([(-.85,-.55),(.85,-.55),(.85,.25),(-.85,-.10)],.22,M('ffc428',.4,coat=.3),-2.7,.05); place(o,(0,7.85,0),0,1); [ball((x,7.85+y,-2.57),(r_,r_,.05),M('c07808',.7),14) for x,y,r_ in((-.45,-.36,.11),(.05,-.26,.14),(.52,-.10,.13),(.45,-.42,.08))]
    slab([(-.55,8.35),(.55,8.35),(.68,9.0),(.32,8.72),(0,9.12),(-.32,8.72),(-.68,9.0)],.14,g,-2.7,.02); [ball((x,y,-2.66),.08,shiny('e83050'),12) for x,y in((-.66,9.05),(0,9.2),(.66,9.05))]
    column_=lambda x,z:(TH.ALL['column']((x,0,z),0,1.0,c='7068a0',h=12.)); [column_(x,-1.5) for x in(-13.2,-8.4,8.4,13.2)]; [column_(x,-.6) for x in(-4.6,4.6)]
    for x in(-13.2,-8.4,8.4,13.2): fire((x,5.3,-.55),.8); s=metal('34343c',.5); lathe([(.08,0),(.25,.42),(.29,.5)],s,(x,4.85,-.55),14); box((x,4.9,-.85),(.2,.7,.5),s,.03); lamp0((x,6.0,.4),'ff9438',230,.25)
    for x in(-10.8,10.8): TH.ALL['banner']((x,4.9,-1.0),0,1.0)
    [box((0,.14+k*.28,-1.6-k*.34),(6.4-k*.7,.3,3.4-k*.5),mt[(k*2)%5],.05) for k in range(4)]; throne((0,1.0,-1.9),0,1.05); [candles((x,0,.5),0,1.15) for x in(-2.9,2.9)]
    fishgold(-7.0,-.2,200,3); fishgold(7.0,-.2,200,5); fishgold(-12.4,.0,90,8,2.0,1.4); fishgold(12.6,.0,90,9,2.0,1.4)
    for x in(-1.7,1.7): TH.cheese_((x*1.35,1.12,-1.0),1.0,'f8c030'); TH.cheese_((x*1.35,1.46,-1.0),.82,'e04438')
    # two rings of candles hang from the roof
    for x in(-6.5,6.5):
        tube([(x,12.2,.4),(x,18,.4)],.05,metal('4c4650',.4),6); tube([(x+1.5*math.sin(q),11.4,.4+.9*math.cos(q)) for q in np.linspace(0,6.283,40)],.10,g,10); [tube([(x+1.5*math.sin(q),11.4,.4+.9*math.cos(q)),(x,12.4,.4)],.03,g,5) for q in np.arange(4)*1.57+.4]
        for q in np.arange(8)*.7854: a,b=x+1.5*math.sin(q),.4+.9*math.cos(q); lathe([(.07,0),(.07,.36)],M('fff0d0',.6),(a,11.45,b),12); ball((a,11.95,b),(.05,.12,.05),glow('ffc048',7),10)
        lamp0((x,11.4,1.4),'ffb050',240,.5)
    r=np.random.RandomState(2); f1=mat('m1',(.52,.47,.60),.22,.6,noise=((.38,.33,.46),1.3,.9,8),coat=.3); f2=mat('m2',(.13,.10,.22),.22,.6,noise=((.07,.05,.13),1.3,.9,8),coat=.3)
    for i in range(-13,14):
        for j in range(9): box((i*1.3+(0 if 1 else .65),-.06,-3.2+j*1.3),(1.28,.12,1.28),f1 if (i+j)%2 else f2,.02)
    box((0,-3.1,8.6),(W+20,6.,.6),m[1],.05); box((0,.03,2.6),(3.0,.06,6.4),red,.02); [box((x,.05,2.6),(.16,.07,6.4),g,.01) for x in(-1.42,1.42)]
def run(d,l,night,k=2):
    TH.NIGHT[0]=1; MATS.clear(); begin(int(os.environ.get('SPP','40'))); W=dict(far=36,near=34,hall=32)[l]; w0=512; E=0 if l=='hall' else 48
    if l=='hall': sky('6070b8','7068b0','382c50',.60); sun((-.35,-.8,-.9),'e0d0ff',1.1,20); hall(W)
    elif l=='far': sky('8c88a8','807c98','4c4048',.62 if not night else .42); sun((-.3,-.7,-.9),'b0b0ff' if night else 'ffe0c8',.8,25); cellar_far(W,night); wrap(W)
    else: sky('6c7098','5c5c80','302830',.42 if not night else .36); sun((-.4,-.9,-.8),'c8b8c8' if not night else '98a8ff',.8,20); cellar_near(W,night); wrap(W)
    ppu=w0/W; camera(E/2/ppu,(FLOOR-H0/2)/ppu,(w0+E)/ppu,6 if l=='hall' else 8); f=dict(far=f'far4{night}',near=f'near4{night}',hall='far60')[l]; a=shoot((w0+E)*k,H0*k,f'{d}/{f}.png'); from PIL import Image
    if E: m=np.linspace(0,1,E*k)[None,:,None]; o=a[:,:w0*k].copy(); p=a[:,w0*k:]; al=p[...,3:]*(1-m)+o[:,:E*k,3:]*m; o[:,:E*k,:3]=(p[...,:3]*p[...,3:]*(1-m)+o[:,:E*k,:3]*o[:,:E*k,3:]*m)/np.maximum(al,1e-4); o[:,:E*k,3:]=al; Image.fromarray(np.uint8(np.clip(o,0,1)*255+.5)).save(f'{d}/{f}.png')
if __name__=='__main__': import time; t0=time.time(); d,l,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(d,exist_ok=True); run(d,l,n,float(sys.argv[4]) if len(sys.argv)>4 and '.' in sys.argv[4] else int(sys.argv[4]) if len(sys.argv)>4 else 2); print(l,n,round(time.time()-t0,1),'s')
