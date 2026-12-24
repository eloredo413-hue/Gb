"""What one walks on, and what the walls are made of, in Shaggy Cat 3D for the phones: python tiles3.py out_dir name ...   4 x 4 blocks each, 512 x 512 pixels; seen from straight above (or from in front, for walls)."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tiles import *
import blocks as BL
def again_(X=(-4,4),Y=()):
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.collection.objects):
        if o.type in('MESH','CURVE') and not o.name.startswith('wide'):
            for dx in(0,)+tuple(X):
                for dy in(0,)+tuple(Y):
                    if dx or dy: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=Matrix.Translation(B((dx,dy,0)))@o.matrix_world
BL.again=again_
def over(): sky('b8d0ff','fffaf0','b0a898',.95); sun((.45,-.80,-1.35),'fff4e0',2.7,14)      # for floors: from above, soft
def merge(name,L,m,smooth=True):
    """many small pieces as one: [(corners, faces), ...]"""
    V=[];F=[]
    for v,f in L: k=len(V); V+=[tuple(p) for p in v]; F+=[tuple(i+k for i in q) for q in f]
    o=obj(name,V,F,m,smooth); o.name='wide'; return o
def wrap(P,r):
    """every place, and once more beyond the edge if it lies near one"""
    return [(x+a,y+b,*q) for x,y,*q in P for a in(-4,0,4) for b in(-4,0,4) if -r<x+a<4.6+r and -r<y+b<4.6+r]
def blades(P,l,w,seed,lay=.8,n=4):
    """blades of grass; the eye looks down on them: they lean over by lay"""
    r=np.random.RandomState(seed); L=[]
    for x,y,z,a,s in P:
        t=np.linspace(0,1,n+1); ln=l*s; h=ln*np.sin(t*1.5)*.62; d=ln*lay*t**1.5; X=x+np.cos(a)*d; Y=y+np.sin(a)*d; wd=w*s*(1-t**1.8)*np.where(t<.1,.8,1)+.0015; nx,ny=-np.sin(a),np.cos(a); V=[]
        for i in range(n+1): V+=[(X[i]-nx*wd[i],Y[i]-ny*wd[i],z+h[i]),(X[i]+nx*wd[i],Y[i]+ny*wd[i],z+h[i])]
        L.append((V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]))
    return L
def done(d,n,E=5,k=K): view(0,0,64+E,64+E,f'{d}/{n}.png',k=k); E and seam(f'{d}/{n}.png',64,64,E,E,k=k)
def spots(seed,n,lo=.6): r=np.random.RandomState(seed); return [(x,y,0.,a,lo+(1.3-lo)*s) for x,y,a,s in zip(r.rand(n)*4,r.rand(n)*4,r.rand(n)*6.283,r.rand(n))]
def field(d,n,cols,deep,seed=1,num=5200,l=.26,w=.030,flowers=()):
    begin(int(os.environ.get('SPP','48'))); over(); box((2,2,-.1),(12,12,.1),M(deep,.95),0).name='wide'; P=spots(seed,num); c=len(cols)
    for i,h in enumerate(cols): merge(f'g{i}',blades(wrap(P[i::c],.4),l,w,seed+i),mat(f'g{i}',h,.55,.35,sss=.0))
    for x,y,h in flowers:
        for a,b,*_ in wrap([(x,y)],.3): [ball((a+.075*math.sin(q),b+.075*math.cos(q),.23),(.058,.058,.02),M(h,.6),12) for q in np.linspace(0,6.283,6,False)]; ball((a,b,.245),(.038,.038,.022),M('ffc020' if h!='ffe04c' else 'ff9030',.5),12)
    done(d,n)
def grass(d): field(d,'grass',('5cd02c','74e03c','4cc028','86ea4c','60d434'),'2c9420',1,flowers=((.62,.7,'ffffff'),(1.02,.55,'ffffff'),(2.9,1.35,'ffe04c'),(1.7,2.75,'ff9ccc'),(3.45,3.2,'ffffff'),(.5,3.3,'ffe04c'),(2.35,3.62,'ff9ccc')))
def moss(d): field(d,'moss',('3cb478','50c88c','34a070','60d898'),'1c6c54',4,4600,.22)
def hedge(d,n='hedge',fl=()):
    """a wall of round leaves, in layers"""
    begin(int(os.environ.get('SPP','48'))); key(); box((2,2,-.75),(12,12,.1),M('0c5424',.95),0).name='wide'; r=np.random.RandomState(8); cols=('48bc40','60d048','38a83c','78e054'); L=[[] for _ in cols]
    for lay,(z,num,s) in enumerate(((-.50,620,.17),(-.30,620,.17),(-.12,560,.16))):
        for x,y,q,a,e in zip(r.rand(num)*4,r.rand(num)*4,r.rand(num),r.rand(num)*6.283,r.rand(num)):
            for X,Y,*_ in wrap([(x,y)],.4):
                k=s*(.8+.5*q); t=np.linspace(0,1,6); u=(t-.45)*2*k; wd=k*.62*np.sin(np.pi*np.clip(t*.94+.05,0,1))**.8; c_,s_=math.cos(a),math.sin(a); tl=.5*(e-.3); V=[]
                for i in range(6):
                    for g in(-1,0,1): p=u[i]; o=g*wd[i]; V.append((X+c_*p-s_*o,Y+s_*p+c_*o,z+p*tl+(0 if g else -.035)*1.-(t[i]-.45)**2*k*.9+e*.10))
                L[int(q*997)%len(cols)].append((V,[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(5) for j in(0,1)]))
    for i,h in enumerate(cols): merge(f'l{i}',L[i],mat(f'l{i}',h,.42,.45,coat=.15))
    for x,y,h in fl:
        for a,b,*_ in wrap([(x,y)],.3): [ball((a+.115*math.sin(q),b+.115*math.cos(q),.10),(.092,.092,.03),M(h,.6),14) for q in np.linspace(0,6.283,5,False)]; ball((a,b,.13),(.06,.06,.035),M('ffc828',.5),14)
    done(d,n)
def ivy(d): hedge(d,'ivy',((.6,.8,'ffffff'),(2.2,.5,'ff9ccc'),(1.5,1.9,'ffffff'),(3.3,1.6,'ff9ccc'),(.45,2.9,'ff9ccc'),(2.5,3.0,'ffffff'),(3.6,3.55,'ffffff')))
def rows(d,n,m,gap,H,W,rough=.07,bev=.10,seed=0,g=.05,dep=.5,jit=.0,E=5,light=None):
    """courses of stone: H rows in 4 blocks, about W long each"""
    begin(int(os.environ.get('SPP','44'))); (light or key)(); m=m(); r=R_(seed); box((2,2,-.5),(12,12,.4),M(gap,.95),0).name='wide'; h=4/H
    for j in range(H):
        L=[]; x=0
        while x<4-1e-6:
            w=W*(1+(r.random()-.5)*2*jit); w=4-x if x+w>4-W*.6 else w; L.append((x,w)); x+=w
        o=(j%2)*W/2+(r.random()*.3 if jit else 0)
        for x,w in L: X=x+w/2+o; X=X-4 if X-w/2>=4 else X; box((X,(j+.5)*h,-.28+(r.random()-.5)*.05),(w-g,h-g,dep),m[r.randrange(len(m))],min(bev,h*.3),yaw=(r.random()-.5)*rough*12,pitch=(r.random()-.5)*rough*14,seg=5)
    BL.again(Y=(-4,4)); done(d,n,E)
def stone(d): rows(d,'stone',lambda:rockm('st',('dcdcf0','c8c8e4','e8e8f8','b8bcdc'),'9ca0c8',.8),'7478a4',4,1.,seed=4,bev=.13)
def top2(d): rows(d,'top2',lambda:rockm('tp',('ff9858','f48448','ffac70','e87440'),'cc5c34',.6,.35,.1),'a04830',4,1.,seed=12,bev=.07,g=.05,light=over)
def castle(d): rows(d,'castle',lambda:rockm('ca',('f0cdbc','dcb4a8','fcdcc8','cfa49c'),'b08484',.8),'7c5460',8,1.,seed=2,bev=.09)
def blocks(d): rows(d,'blocks',lambda:rockm('bl',('b48cf0','a078e0','c49cfc','9068cc'),'7c58bc',.7,.3,.1),'4c2c80',4,1.5,seed=6,jit=.3,bev=.14)
def cave(d): rows(d,'cave',lambda:rockm('cv',('8c88e4','7c74d0','a09cf0','6860b8'),'544c9c',.65,.35,.1),'2c2460',4,1.6,seed=8,jit=.35,bev=.15)
def sandb(d): rows(d,'sandb',lambda:rockm('sb',('ffdc84','f8c868','ffe89c','ecb858'),'d89c40',.8),'b07830',8,1.,seed=14,bev=.09)
def bricks(d): rows(d,'bricks',lambda:rockm('br',('f07858','e06448','fc8c68','d05844'),'b04434',.75),'fff0dc',8,1.,seed=10,bev=.06,g=.06)
def kitchen(d): rows(d,'kitchen',lambda:[mat(f'k{i}',c,.12,.6,noise=('f4dcc0',1.2,.35),coat=.5) for i,c in enumerate(('fffaf0','fff4e4'))],'c8ac8c',2,2.,seed=9,bev=.07,rough=0,g=.05,light=over)
def cobble(d):
    begin(int(os.environ.get('SPP','44'))); over(); r=R_(5); box((2,2,-.6),(12,12,.4),M('a07c50',.95),0).name='wide'; m=rockm('co',('f8dcb0','e8c490','ffe8c4','d8b080','f0d0a8'),'c49860',.75)
    for i,c in enumerate(packed(46,21,sx=1.1)): pebble(c,.012,m[r.randrange(5)],bev=.16,rnd=2)
    BL.again(Y=(-4,4)); done(d,'cobble',8)
def path(d):
    """trodden earth, warm and soft, with flat stones let in"""
    begin(int(os.environ.get('SPP','44'))); over(); r=R_(3); box((2,2,-.1),(14,14,.2),mat('earth','f4c884',.9,.15,noise=('dca45c',.9,.55,3),bump=(3.2,.35)),0).name='wide'; m=rockm('pa',('ffe4b4','e8bc80','d8a870','fff0cc'),'c89858',.8); q=[(r.uniform(0,4),r.uniform(0,4),r.uniform(.035,.13)) for _ in range(64)]
    for i,(x,y,s) in enumerate(q): ball((x,y,-.01),(s*r.uniform(.9,1.3),s*r.uniform(.7,1.),s*.42),m[i%4],20)
    BL.again(Y=(-4,4)); done(d,'path',8)
def roof(d,n,c,k2):
    """round glazed tiles that lie over each other"""
    begin(int(os.environ.get('SPP','44'))); key(); m=[mat(f'{n}{i}',tuple(min(1,v*q) for v in rgb(c)),.25,.5,noise=(k2,1.5,.35),coat=.55) for i,q in enumerate((.88,1.,1.12))]; r=R_(3); box((2,2,-.9),(12,12,.1),M(k2,.9),0).name='wide'; w=.5; h=.5
    for j in range(-1,9):
        for i in range(-1,9):
            x=(i+.5)*w+(j%2)*w/2; y=j*h; P=[(-.232,.60),(-.232,.10)]+[(.232*math.sin(a),.05-.205*math.cos(a)) for a in np.linspace(-1.35,1.35,9)]+[(.232,.10),(.232,.60)]; o=slab(P,.10,m[r.randrange(3)],0,.035); o.name='wide'; o.matrix_world=Matrix.Translation(B((x,y+.16,-.32)))@Matrix.Rotation(math.radians(-14),4,'X')
    done(d,n,0)
def roofr(d): roof(d,'roofr','ff5c44','b82c2c')
def roofb(d): roof(d,'roofb','4490fc','2050b8')
def roofg(d): roof(d,'roofg','38c884','1c8458')
def boards(d,n,cs,H=4,W=0,axis=0,light=None,nails=1,seed=1,s=1.6,g=.05,gap='6c3c18'):
    """boards side by side; W: how long each piece is (0: endless)"""
    begin(int(os.environ.get('SPP','44'))); (light or key)(); r=R_(seed); box((2,2,-.5),(12,12,.4),M(gap,.95),0).name='wide'; h=4/H; m=[wood(a,b,s) for a,b in cs]; dot_=mat('nail','c0b0a0',.35,.5,metal=.5)
    for j in range(H):
        o=r.choice((0,.7,1.3,2.1)); 
        for x in(np.arange(0,4,W) if W else [0]):
            w=W or 9.; X=x+(W or 4)/2+(o if W else 0); X=X-4 if W and X-w/2>=4 else X; c,z=((X,(j+.5)*h,-.28),(w-(g if W else 0),h-g,.5)); c,z=(c,z) if axis==0 else ((c[1],c[0],c[2]),(z[1],z[0],z[2])); q=box(c,z,m[r.randrange(len(m))],.05,seg=4)
            if not W: q.name='wide'
            if W and nails: [ball((X+a*(w/2-.13),(j+.5)*h+b*(h/2-.17),-.03),(.045,.045,.03),dot_,12) for a in(-1,1) for b in(-1,1)]
    BL.again(Y=(-4,4)); done(d,n,0 if not W else 5)
def grain(d,n,axis=0,amt=.10,seed=1):
    """long fine lines along the wood"""
    from PIL import Image
    from scipy.ndimage import gaussian_filter as gf
    p=f'{d}/{n}.png'; a=np.asarray(Image.open(p).convert('RGBA'),float); r=np.random.RandomState(seed); f=lambda s,q:(lambda g:g/g.std())(gf(r.randn(512,512),(s,q),mode='wrap')); yy,xx=np.mgrid[0:512,0:512]; w=gf(r.randn(512,512),(14,46),mode='wrap'); w=(w/w.std()*9).astype(int); g=.6*f(.8,38)+.6*f(2.2,60)+.35*f(5,70); g=g[(yy+w)%512,xx]; g=g if axis==0 else g.T; m=np.clip((a[...,:3].max(-1)-90)/60,0,1); a[...,:3]=np.clip(a[...,:3]*(1+(amt*np.clip(g,-2.2,1.4)*m)[...,None]*np.array([.88,1.,1.08])),0,255); Image.fromarray(np.uint8(a)).save(p)
WD=[('f0b068','c47c3c'),('e4a058','b46c30'),('fcc07c','d08c48')]
def floor(d): boards(d,'floor',WD,4,2.,light=over,seed=1); grain(d,'floor')
def woodv(d): boards(d,'wood',[('d08c50','985828'),('c4803f','8c4c20'),('dc9c5c','a46430')],4,0,1,nails=0,seed=2); grain(d,'wood',1,.13,2)
def bark(d):
    begin(int(os.environ.get('SPP','44'))); key(); r=R_(7); box((2,2,-.6),(12,12,.4),M('50280f',.95),0).name='wide'; m=[wood(a,b,1.2) for a,b in(('b07040','78441f'),('9c6034','683818'),('c08048','885028'))]
    for i in range(24):
        x0=(i+.5)*4/24; f=lambda y:x0+.07*math.sin(y*math.pi/2+i*1.9)+.05*math.sin(y*math.pi+i*2.7); w=lambda y:.155+.025*math.sin(y*math.pi+i*1.3); Y=np.linspace(-.6,5,44); g=[r.uniform(0,4) for _ in range(2)]
        for o in(-4,0,4):
            if -.5<x0+o<5.1: t=tube([(f(y%4)+o,y,-.32+.07*(i%3)) for y in Y],[max(.03,w(y%4)*(1-.40*sum(math.exp(-(((y-a+2)%4-2)/.10)**2) for a in g))) for y in Y],m[i%3],14); t.name='wide'
    done(d,'bark',0); grain(d,'bark',1,.12,5)
def trellis(d):
    """a lattice of boards in front of a hedge, with leaves that climb over it"""
    begin(int(os.environ.get('SPP','44'))); key(); box((2,2,-1.2),(12,12,.1),M('0c4c28',.95),0).name='wide'; w=[wood('f4c080','c48848',1.5),wood('e8ac68','b47838',1.5)]; r=R_(9); g=[mat(f'v{i}',c,.42,.45,coat=.15) for i,c in enumerate(('4cc454','38b048','64d860'))]
    for i in range(4): box((i+.5,2,-.40),(.20,14,.16),w[0],.03,seg=4).name='wide'; box((2,i+.5,-.26),(12,.20,.16),w[1],.03,seg=4).name='wide'; [ball((i+.5,j+.5,-.17),(.045,.045,.03),metal('d0c0a0'),12) for j in range(4)]
    for k in range(230):
        s=k%2; y=r.uniform(0,4); x=(1.0+1.95*s)+.28*math.sin(y*math.pi+s*2)+r.gauss(0,.17); a=r.uniform(0,6.28); l=r.uniform(.14,.24); z=r.uniform(-.14,.0); leaf_([(x,y,z),(x+math.cos(a)*l*.6,y+math.sin(a)*l*.6,z+.08),(x+math.cos(a)*l*1.25,y+math.sin(a)*l*1.25,z)],l*.44,g[k%3],6)
    for x,y,c in((.9,.8,'ff9ccc'),(1.2,2.6,'ffffff'),(3.0,1.5,'ffffff'),(2.8,3.4,'ff9ccc')): flower_((x,y,.10),.085,c,'ffc828',5,88)
    BL.again(Y=(-4,4)); done(d,'trellis',0)
def ice(d):
    begin(int(os.environ.get('SPP','44'))); over(); r=R_(9); box((2,2,-.6),(12,12,.4),M('d8f0ff',.6),0).name='wide'; m=[mat(f'i{i}',c,.10,.7,noise=('dff4ff',.8,.5,2),coat=.7) for i,c in enumerate(('70c4fc','58b0f4','8cd4ff','4ca4ec'))]
    for i,c in enumerate(packed(13,12)): pebble(c,.014,m[r.randrange(4)],bev=.05,rnd=0)
    BL.again(Y=(-4,4)); done(d,'ice',6)
if __name__=='__main__':
    import time
    for w in sys.argv[2:]: t0=time.time(); globals()[w](sys.argv[1]); print(w,round(time.time()-t0,1),'s',flush=True)
