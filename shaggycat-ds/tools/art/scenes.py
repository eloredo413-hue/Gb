"""The painted worlds behind the stages: python scenes.py out_dir far|near|sky world night [scale]   -> png, 512 x 256 dots times scale, goes on at both sides. The floor of the art is at row 200."""
from things import *
import things as TH
W0=512; H0=256; FLOOR=200
WU=dict(far=[44,52,60,60,36,52,16],near=[34,40,40,40,34,40,16])                                      # how many units one picture is wide
def haze(c,z0,z1,most):
    """whatever lies far back takes the colour of the air. z0: nothing yet, z1: most"""
    for m in list(MATS.values()):
        N=m.node_tree.nodes; L=m.node_tree.links; o=N['Material Output']; f=o.inputs[0].links[0].from_socket; e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(c),1); g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); r=N.new('ShaderNodeMapRange'); L.new(s.outputs[1],r.inputs[0]); r.inputs[1].default_value=-z0; r.inputs[2].default_value=-z1; r.inputs[4].default_value=most; x=N.new('ShaderNodeMixShader'); L.new(r.outputs[0],x.inputs[0]); L.new(f,x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
def wrap(W):
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.collection.objects):
        if o.type not in('MESH','CURVE','LIGHT') or o.name.startswith(('sun','plane')): continue
        X=[(o.matrix_world@Vector(v)).x for v in o.bound_box] if o.type!='LIGHT' else [o.matrix_world.translation.x]
        for d in(-W,W):
            if max(X)+d>-W/2-7 and min(X)+d<W/2+9: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=Matrix.Translation((d,0,0))@o.matrix_world
def ground(m,W,z0,z1,f=None,n=220,k=60):
    """a floor from z0 (far) to z1; f(x, z) its height"""
    X=np.linspace(-W/2-8,W/2+10,n+1); Z=np.linspace(z0,z1,k+1); V=[(x,f(x,z) if f else 0,z) for z in Z for x in X]; F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(k) for i in range(n)]; o=obj('plane',V,F,m); o.name='plane_g'; return o
def mound(x,z,rx,h,m,rz=None): o=ball((x,0,z),(rx,h,rz or rx*.6),m,48); return o
def P2(x,W,k,ph=0): return math.sin(2*math.pi*k*x/W+ph)
def cloud(k=0,s=1.,p=(0,0,0)):
    m=mat('cl','ffffff',.95,.05,sss=.0); L=[[(-1.9,.1,0,.62),(-1.1,.42,0,.85),(-.1,.78,0,1.12),(1.0,.45,.1,.9),(1.9,.12,0,.62),(.5,.2,.4,.8),(-.7,.1,.4,.8)],[(-1.2,.1,0,.6),(-.35,.5,0,.9),(.55,.35,.1,.8),(1.3,.05,0,.55),(.1,.05,.4,.7)],[(-2.4,.05,0,.5),(-1.5,.35,0,.8),(-.5,.25,.2,.75),(.4,.62,0,1.0),(1.5,.35,.1,.8),(2.4,.05,0,.5)]][k]; L=[(x,max(y,.0),z,r) for x,y,z,r in L]
    o=blob(L,m,.09,p,s,th=.35); return o
# ------------------------------------------------------------------ light
def light(t,night):
    if t in(0,):
        if night: sky('304080','5058a0','402838',.40); sun((-.35,-.8,-1),'90a0ff',.55,20); 
        else: sky('fff0dc','fff4e4','c89878',.95); sun((-.45,-.8,-1),'ffe8c8',2.7,14)
    elif t==4: sky('5058b0','4048a0','281c50',.55 if not night else .34); sun((-.4,-.9,-.8),'98a0ff',.75 if not night else .5,25)
    elif t==6: sky('8070c8','7868c0','382860',.70); sun((-.4,-.9,-.8),'ffd8c0',1.5,18)
    elif night: sky('28388c','4454a8','20284c',.42); sun((.45,-.9,-.7),'9cb4ff',1.15,8)
    elif t==2: sky('a878e0','ffc0b8','7858a0',.72); sun((-.75,-.42,-.55),'ffd0a0',3.0,8)
    elif t==5: sky('5898ff','a8ccff','88a8f0',.62); sun((-.75,-.75,-.6),'fff0d8',3.1)
    else: sky('78b8ff','f0f8ff','a0b070',.75); sun((-.5,-1,-.75),'fff2dc',3.5)
G1=lambda: mat('grass','4cc030',.9,.1,noise=('2c9428',1.1,.7,4))
G2=lambda: mat('grass2','7cdc48',.9,.1,noise=('4cb438',.8,.7,4))
# ------------------------------------------------------------------ far
def far(t,W,night):
    r=R_(t+3)
    if t==0:
        wp=mat('paper','f8d890' ,.9,.1); st=mat('paper2','f0bc68',.9,.1); box((0,8,-.2),(W+20,22,.2),wp,0).name='plane'
        for i in range(-11,11): x=(i+.5)*W/22; box((x,8,-.08),(W/44,22,.03),st,.0); [flower_((x+W/44,y+(i%2)*1.1,.02),.13,'e86850','ffe060',5,85) for y in np.arange(3.6,17,2.2) if min(abs((x+W/44-q+W/2)%W-W/2) for q in(-14.5,-3.2,8.4,18.4))>3.3 or not 3.9<y+(i%2)*1.1<11.2 if min(abs(x+W/44-q) for q in(-8.8,2.7,13.3))>1.8 or not 5.7<y+(i%2)*1.1<9]
        wn=wood('a85c2c','783c18',1.5); wd=wood('c87840','985024',1.5); box((0,1.2,0),(W+20,2.4,.2),wn,0).name='plane'; [box((i*W/14,1.25,.12),(W/14-.5,1.7,.12),wd,.06) for i in range(-7,7)]; box((0,-.3,5),(W+20,.6,10),wood('a86030','7c421c',1.),0).name='plane'; box((0,2.5,.10),(W+20,.26,.45),wn,.05).name='plane'; box((0,.15,.15),(W+20,.34,.35),wn,.05).name='plane'
        for x,k in((-14.5,0),(-3.2,1),(8.4,0),(18.4,1)):
            y=7.1; w=2.1; h=2.35; f=M('fff6e6',.5); box((x,y,-.02),(2*w,2*h,.05),mat('air','3c5cb0' if night else '78c4ff',.4,emit='2c4488' if night else '78c4ff',power=.55 if night else .9),0)
            if night: ball((x+.9,y+1.2 if x==-3.2 else -50,.02),(.42,.42,.02),glow('fff4c8',1.6)); [ball((x+a,y+b,.02),.045,glow('ffffff',2),8) for a,b in((-1.4,1.7),(-.6,.9),(-1.2,.3),(.1,1.8),(1.5,.2))]
            else: [ball((x+a,y+b,.03),(c,c*.6,.03),glow('ffffff',1.),16) for a,b,c in((-.9,1.2,.5),(-.45,1.35,.45),(.9,.8,.42),(1.25,.72,.3))]
            [slab([(x+q*w,y-h),(x+q*w+(.01),y-h+.02)]+[(x+max(-w,min(w,a)),y-h+b) for a,b in P],.05,mat('hl%d%d'%(j,night),c,.8,emit=c,power=.25),.04+j*.03,0) for j,(q,c,P) in enumerate(((1,'244878' if night else '58b848',[(1.4,1.2),(.4,1.75),(-.6,1.5),(-1.4,.9),(-2.1,.8),(-2.1,0)]),(1,'1c3860' if night else '80d850',[(1.6,.75),(.8,.55),(-.3,.65),(-1.2,1.05),(-2.1,1.3),(-2.1,0)])))]
            [box((x+s*(w+.14),y,.2),(.34,2*h+.6,.42),f,.06) for s in(-1,1)]; [box((x,y+s*(h+.14),.2),(2*w+.6,.34,.42),f,.06) for s in(-1,1)]; box((x,y,.15),(.17,2*h,.18),f,.03); box((x,y+.4,.15),(2*w,.17,.18),f,.03); box((x,y-h-.42,.38),(2*w+1.2,.22,.8),f,.05)
            c=cloth('e84848' if k==0 else '3c84d8','a82838' if k==0 else '2858a0'); g=metal('ffc838',.25); tube([(x-3.4,y+3.25,.75),(x+3.4,y+3.25,.75)],.11,g); [ball((x+s*3.5,y+3.25,.75),.22,g) for s in(-1,1)]
            for s in(-1,1):
                V=[];n=36;q=16
                for j in range(q+1):
                    v=j/q; w0=1.75-1.0*math.sin(min(1,v/.62)*math.pi/2)**2 if v<.62 else .75+.65*((v-.62)/.38); x0=3.25
                    for i in range(n+1): u=i/n; V.append((x+s*(x0-u*w0),y+3.2-v*6.6,.75+.16*math.sin(u*28)*(.5+.5*v)))
                F=[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(q) for i in range(n)]; F=F if s<0 else [f_[::-1] for f_ in F]; o=obj('cur',V,F,c); o.modifiers.new('q','SOLIDIFY').thickness=.05; box((x+s*2.88,y+3.2-6.6*.62,.85),(1.0,.22,.5),g,.08)
        for x,c1,kind in((-8.8,'ffd060','fish'),(2.7,'a0d8f0','hill'),(13.3,'f8b0b8','cat')):
            g=metal('e8a830',.3); [box((x+sx*1.35,7.3,.2),(.26,2.5,.3),g,.06) for sx in(-1,1)]; [box((x,7.3+sy*1.13,.2),(2.96,.26,.3),g,.06) for sy in(-1,1)]; box((x,7.3,.05),(2.6,2.2,.1),M(c1,.8),0)
            if kind=='fish': fish_((x+.1,7.3,.18),1.05,'f07028','ffb040')
            elif kind=='cat': k=M('342c48',.7); ball((x,7.05,.12),(.62,.55,.08),k); [slab([(x+s*.18,7.45),(x+s*.62,7.2),(x+s*.58,8.0)][::s],.1,k,.14,.02) for s in(-1,1)]; ball((x,6.86,.19),(.30,.26,.06),M('ffffff',.7)); [ball((x+s*.25,7.18,.2),(.13,.15,.04),glow('b8e848',.7)) for s in(-1,1)]; [ball((x+s*.25,7.18,.235),(.045,.12,.02),M('100818',.4)) for s in(-1,1)]; ball((x,6.98,.25),(.07,.05,.03),M('ff90a0',.5))
            else: [slab([(x+a,6.22+max(0,b)) for a,b in [(-1.28,0)]+[(e*1.28,h_*(1-(e-c_)**2/q_)) for e in np.linspace(-1,1,17)]+[(1.28,0)]][::-1],.05,M(cc,.8),.12+k_*.03,0) for k_,(cc,h_,c_,q_) in enumerate((('58b848',.95,-.4,.9),('80d850',.62,.5,1.4)))]; ball((x+.6,7.9,.12),(.25,.25,.05),M('ffe050',.6))
        if night: [lamp0((x,9.0,3.0),'ffb860',260,.8) for x in(-9,2.7,13.3)]
    elif t==1:
        f=lambda x,z: .55*P2(x,W,2,z*.12)+.4*P2(x,W,3,1+z*.2)-.02*z; ground(G1(),W,-46,46,f); h1=mat('hil1','58c878',.95,.05,noise=('34a45c',.35,.8,3)); h2=mat('hil2','8cdc58',.95,.05,noise=('58bc44',.4,.8,3))
        for x,z,rx,h in((-21,-34,10,9.5),(-6,-38,12,12.5),(12,-36,11,10.2),(24,-39,8,11.5)): mound(x,z,rx,h,h1)
        for x,z,rx,h in((-15,-22,9,7.2),(3,-24,10,8.6),(19,-21,9,6.6)): mound(x,z,rx,h,h2)
        def hgt(x,z): 
            y=f(x,z)
            for X,Z,rx,h in((-21,-34,10,9.5),(-6,-38,12,12.5),(12,-36,11,10.2),(24,-39,8,11.5),(-15,-22,9,7.2),(3,-24,10,8.6),(19,-21,9,6.6)):
                for d in(-W,0,W): q=1-((x-X-d)/rx)**2-((z-Z)/(rx*.6))**2; y=max(y,h*math.sqrt(q)-.1) if q>0 else y
            return y
        for i in range(54):
            x=r.uniform(-W/2,W/2); z=r.uniform(-32,-9); s=r.uniform(.42,.72); (TH.ALL['tree'] if i%4 else TH.ALL['bush'])((x,hgt(x,z)-.1,z),r.uniform(-40,40),s,**(dict(fruit=None,seed=i%3) if i%4 else dict(fl=None)))
        for x,z,ro in((-17,-17,'e84838'),(-1,-19,'f0a030'),(1.8,-17.5,'4888e0'),(15,-16,'e84838')): TH.ALL['cottage']((x,hgt(x,z)-.1,z),r.uniform(-25,25),.62,roof=ro)
        haze('3c5490' if night else 'a8dcf8',-14,-48,.55 if night else .62)
    elif t==2:
        for k,(z,n,s0,s1) in enumerate(((-30,15,1.5,2.2),(-18,13,1.05,1.5),(-8,11,.75,1.05))):
            for i in range(n):
                x=-W/2+(i+.5+r.uniform(-.2,.2))*W/n; s=r.uniform(s0,s1); c=['8c6cc0','a878c8','7060b8','c080b0'][r.randrange(4)]; q=r.random(); fl=r.choice([3,4,5,6]); yy=-3.0-k*1.2
                tower((x,yy,z),r.uniform(-12,12),s,c=c,fl=fl,seed=i+k*20); box((x,yy-6*s,z),(3*s,12*s,2.2*s),mat('tw'+c,c),0); top=yy+(fl*1.25+.6)*s
                if q<.3: tank((x,top,z),0,s*.75)
                elif q<.5: antenna((x+.4,top,z),20,s)
                elif q<.66: lathe([(1.15,0),(1.1,.4),(.85,1.0),(.4,1.4),(.02,1.6),(.03,2.4)],M('58b8a0',.5),(x,top,z),32,s=s)
                elif q<.8: lathe([(1.5,0),(.04,3.2),(.03,3.9)],M('d05870',.6),(x,top,z),4,s=s,yaw=45,smooth=False)
        haze('38448c' if night else 'b068c0',-4,-34,.50 if night else .62)
    elif t==3:
        s=mat('sea','2c98e8',.12,.6,noise=('1c78d0',.5,.6,3),bump=(1.2,.35)); ground(s,W,-60,30); g=G1(); sd=mat('sand','f8dc98',.9,.1,noise=('e0b868',2,.5))
        for x,z,rx,h in((-20,-34,9,7.5),(-14,-36,6,5),(17,-38,11,9),(25,-36,6,5.5)): mound(x,z,rx,h,mat('isl','58b868',.95,.05,noise=('348c50',.5,.8,3))); mound(x,z,rx*1.15,.8,sd)
        for x,z,rx in((-3,-20,3.6),(12,-17,2.6)): mound(x,z,rx,1.3,sd); mound(x,z,rx*.75,1.9,g); [TH.ALL['palm']((x+a,1.4,z+b),c,.72) for a,b,c in((-1,0,20),(.9,.3,200))]
        TH.ALL['light']((22,0,-14),0,.95); mound(22,-14,3.2,1.0,mat('rk','8c90a8',.9,noise=('60647c',2,.7)))
        for x,z,s_,a,c in((-24,-22,.95,20,'f04848'),(-9,-13,1.05,-15,'f08030'),(5,-28,.8,30,'40a0e8'),(16,-25,.8,10,'ffc838'),(-16,-9,1.1,160,'38b070')): boat((x,-.35,z),a,s_,st=c)
        haze('34508c' if night else 'b8e8ff',-14,-52,.6)
    elif t==4:
        c='6858b8' if not night else '4c5cac'; m=[mat(f'ce{i}',tuple(v*q for v in rgb(c)),.85,noise=(tuple(v*q*.62 for v in rgb(c)),1.4,.8,3),bump=(4,.35)) for i,q in enumerate((.72,.85,1.,1.12))]; dk=M('120c2c',.95); box((0,8,-2.4),(W+20,30,.2),mat('back','2c2058',.95),0).name='plane'
        A=[-13.5,-4.5,4.5,13.5]
        def arch(x,y,g=0):
            for a in A:
                if abs(x-a)<2.7+g and y<5.2: return True
                if (x-a)**2+(y-5.2)**2<(2.7+g)**2 and y>=5.2: return True
            return False
        for j in range(17):
            n=16; 
            for i in range(-1,n+1):
                w=W/n; x=-W/2+(i+(j%2)*.5+.5)*w; X=(x+W/2)%W-W/2
                if arch(X,j*1.05+.5,.35): continue
                box((x,j*1.05+.5,-.3+r.uniform(-.05,.05)),(w-.07,.98,.8),m[(i*7+j*5)%4],.09)
        for a in A:
            for i in range(9): q=-1.40+i*2.80/8; box((a+3.12*math.sin(q),5.15+3.12*math.cos(q),-.1),(1.03,.95 if i!=4 else 1.3,1.3),m[2+i%2],.08,roll=math.degrees(q))
            for s in(-1,1): [box((a+s*3.05,.5+k*1.02,-.1),(.9,.98,1.3),m[1+k%3],.08) for k in range(5)]
            if A.index(a)%2==0:                                              # a passage with steps, or a barred window with light behind it
                for k in range(7): box((a,.2+k*.42,-1.4-k*.55),(5.2,.45,1.0),m[k%3],.05)
                slab([(a-1.25,2.0),(a+1.25,2.0)]+[(a+1.25*math.cos(q),4.6+1.25*math.sin(q)) for q in np.linspace(0,math.pi,13)],.05,glow('ffa040' if not night else '6090ff',1.0),-2.2,0); slab([(a-1.5,2.0),(a+1.5,2.0)]+[(a+1.5*math.cos(q),4.6+1.5*math.sin(q)) for q in np.linspace(0,math.pi,13)],.05,m[3],-2.26,0); lamp0((a,4.0,-.9),'ff9030' if not night else '6088ff',160 if not night else 120,.4)
            else:
                box((a,2.9,-1.0),(5.4,5.8,.5),m[1],0); g=glow('ffc060' if not night else '9cc4ff',1.1 if not night else 1.5); lathe([(1.9,0),(1.9,.1)],g,(a,4.7,-.75),40,pitch=90); [box((a+k*.72,4.7,-.55),(.14,3.9,.14),metal('383c58',.5),.03) for k in(-2,-1,0,1,2)]; box((a,4.7,-.55),(3.9,.14,.14),metal('383c58',.5),.03); tube([(a+1.95*math.sin(q),4.7+1.95*math.cos(q),-.6) for q in np.linspace(0,6.283,40)],.22,m[3],10); lamp0((a,4.7,1.6),'ffa850' if not night else '80a8ff',60 if not night else 130,.8)
        for x in(-9,0,9,18):
            s=metal('404464',.45); box((x,5.6,.35),(.3,1.1,.3),s,.05); lathe([(.10,0),(.30,.5),(.34,.6)],s,(x,5.9,.75),16); fire((x,6.4,.75),.95 if not night else .7); lamp0((x,7.2,1.6),'ff9030',240 if not night else 90,.3)
        box((0,-.6,2),(W+20,1.2,8),mat('flo',tuple(v*.6 for v in rgb(c)),.8,noise=('201848',1.2,.7)),0).name='plane'
    elif t==5:
        s=snowm(); f=lambda x,z: .5*P2(x,W,2,z*.1)+.5*P2(x,W,3,2+z*.15); ground(s,W,-60,46,f); rk=mat('mrock','6c84b8',.9,noise=('44588c',.5,.8,4))
        for x,z,rx,h,q in((-20,-50,12,10.5,1),(-5,-54,14,14.5,2),(12,-50,12,10,3),(24,-55,11,12.5,4)):
            n=64; V=[];F=[];C=[]; k=22; rr=np.random.RandomState(q); ph=rr.rand(6)*6.28
            for j in range(k+1):
                t_=j/k
                for i in range(n): a=i/n*2*math.pi; ridge=1+.20*math.sin(a*5+ph[0])*(1-t_*.5)+.10*math.sin(a*11+ph[1]+t_*4)+.05*math.sin(a*23+ph[2]); R1=rx*(1-t_)**1.15*ridge; V.append((x+R1*math.sin(a),h*t_*(1+.03*math.sin(a*3+ph[3])),z+R1*math.cos(a)*.7)); line=.50+.13*math.sin(a*5+ph[4])+.07*math.sin(a*13+ph[5]); C.append(rgb('f8fcff') if t_>line else rgb('7890c0') if math.sin(a*11+ph[1]+t_*4)>-.2 else rgb('5870a4'))
            F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]; obj('mt',V,F,mat('mt',vertex=True,rough=.9,spec=.1),col=C)
        for x,z,rx,h in((-13,-34,12,4.2),(8,-36,14,5.2),(23,-33,9,3.6)): mound(x,z,rx,h,s)
        def hgt(x,z):
            y=f(x,z)
            for X,Z,rx,h in((-13,-34,12,4.2),(8,-36,14,5.2),(23,-33,9,3.6)):
                for d in(-W,0,W): q=1-((x-X-d)/rx)**2-((z-Z)/(rx*.6))**2; y=max(y,h*math.sqrt(q)-.1) if q>0 else y
            return y
        L0=TH.ALL['pine']((0,-90,0)); 
        for i in range(64):
            x=r.uniform(-W/2,W/2); z=-34+26*(i/64); sc=r.uniform(.55,.95); T=Matrix.Translation(B((x,hgt(x,z)-.1+90*sc,z)))@Matrix.Rotation(r.uniform(0,6),4,'Z')@Matrix.Scale(sc,4)
            for o in L0: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=T@o.matrix_world
        for x,z in((-18,-14),(4,-16),(17,-13)): TH.ALL['cabin']((x,hgt(x,z)-.1,z),r.uniform(-25,25),.66)
        haze('3c4c98' if night else 'a0c8ff',-14,-62,.5)
    else:
        box((0,8,-3.6),(W+4,24,.1),M('2c2060',.9),0); box((0,6,-3.3),(6.4,12.4,.06),M('382050',.9),0); c='5c4c9c'; m=[mat(f'hs{i}',tuple(v*q for v in rgb(c)),.8,noise=(tuple(v*q*.6 for v in rgb(c)),1.4,.7,3),bump=(4,.25)) for i,q in enumerate((.8,.92,1.05))]; r=R_(8)
        for j in range(18):
            for i in range(-1,9):
                x=-W/2+(i+(j%2)*.5+.5)*2; y=j*1.0+.5
                if (abs(x)<3.4 and y<9) or (x*x+(y-9)**2<3.4**2): continue
                box((x,y,-3.2),(1.94,.95,.6),m[r.randrange(3)],.06)
        g=metal('ffc030',.25); tube([(-3.2,1,-2.9)]+[(3.2*math.sin(q),9+3.2*math.cos(q),-2.9) for q in np.linspace(-1.57,1.57,25)]+[(3.2,1,-2.9)],.26,g,14)      # the great window
        for a in range(12):
            for k,(r0,r1) in enumerate(((.55,1.65),(1.75,3.0))):
                q0,q1=a*math.pi/6+.03,(a+1)*math.pi/6-.03; col=['ff4060','ffc030','40a0ff','40d080','b060ff','ff8030'][(a+k*2)%6]; P=[(r0*math.sin(q0),9+r0*math.cos(q0)),(r0*math.sin(q1),9+r0*math.cos(q1)),(r1*math.sin(q1),9+r1*math.cos(q1)),(r1*math.sin((q0+q1)/2),9+r1*math.cos((q0+q1)/2)),(r1*math.sin(q0),9+r1*math.cos(q0))]; slab(P[::-1],.06,glow(col,1.0),-3.1,0)
        ball((0,9,-3.05),(.45,.45,.1),glow('fff0a0',1.6)); [box((x,3.2,-3.1),(1.4,5.4,.06),glow(cc,.8),0) for x,cc in((-2.25,'5080ff'),(2.25,'5080ff'),(-.75,'8858e0'),(.75,'8858e0'))]; [box((x,3.2,-3.0),(.12,5.5,.12),g,.03) for x in(-3,-1.5,0,1.5,3)]; [box((0,y,-3.0),(6.2,.12,.12),g,.03) for y in(1.6,3.2,4.8,6.0)]
        lamp0((0,9,-1.5),'c0a0ff',260,1.5)
        for x in(-6.9,-4.4,4.4,6.9): column((x,0,-1.7 if abs(x)<5 else -.8),0,.92,h=11.)
        for x in(-5.65,5.65): banner((x,4.6,-1.9),0,1.25)
        throne((0,.0,-1.2),0,1.12); [candles((x,0,.35),0,1.12) for x in(-3.1,3.1)]
        for i in range(-10,11):
            for j in range(14): box((i*1.0+.5,-.06,-3+j*1.0),(.98,.12,.98),mat('t1','d8c8f4',.25,.6,coat=.4) if (i+j)%2 else mat('t2','5038a0',.25,.6,coat=.4),.02)
        box((0,.02,1.5),(3.0,.06,8),cloth('d02440','8c1030'),.02); [box((x,.04,1.5),(.18,.07,8),g,.01) for x in(-1.42,1.42)]
        tube([(-9,12.6,-1.2),(-6,11.4,-1.0),(-3,12.4,-1.2),(0,11.7,-1.0),(3,12.4,-1.2),(6,11.4,-1.0),(9,12.6,-1.2)],.42,cloth('d02440','8c1030'),16); tube([(-9,12.2,-1.),(-6,11.0,-.7),(-3,12.0,-1.),(0,11.3,-.7),(3,12.0,-1.),(6,11.0,-.7),(9,12.2,-1.)],.10,g,10)
# ------------------------------------------------------------------ near
def near(t,W,night):
    r=R_(t+30)
    if t==0:
        f=wood('b8703c','8c4c24',1.); [box((0,-.1,-2+j*.95),(W+20,.2,.93),f if j%2 else wood('c47c44','985428',1.),.02).__setattr__('name','plane') for j in range(40)]
        ru=cloth('d84858','982838'); [box((x,.03,-.2),(9,.06,3.6),ru,.03) for x in(-6,)]; [box((x,.05,-.2),(8.2,.06,2.9),cloth('f8c848','d89828'),.03) for x in(-6,)]; [box((x,.07,-.2),(7.4,.06,2.3),ru,.03) for x in(-6,)]
        w=wood('8c4c24','54280f',1.8); 
        x=-14.2; bricks_((x,6.4,-1.9),(3.4,9.2,.9),'c86050'); TH.ALL['fireplace']((x,0,-1.5),0,1.35)
        for i in range(9): box((13.0+i*.62-2.5,.32+i*.62,-1.7),(.72,.64+i*0,2.0),w if i%2 else wood('a86430','783c18'),.04); box((13.0+i*.62-2.5,(.32+i*.62)/2,-1.75),(.66,.32+i*.62,1.8),wood('b87840','8c5426'),.02); tube([(13.0+i*.62-2.5,.6+i*.62,-.75),(13.0+i*.62-2.5,1.9+i*.62,-.75)],.06,M('fff4e4',.6),8)
        tube([(10.3,1.95,-.75),(12.9,4.5,-.75),(15.6,7.15,-.75)],.12,w,12)
        TH.ALL['shelf']((-9.6,0,-1.6),0,1.35); TH.ALL['lamp']((-1.9,0,-1.5),0,1.25); TH.ALL['sofa']((-5.6,0,-1.6),0,1.2,c='3c78d8',d='2450a0',pc='ff7850'); TH.ALL['plant']((1.0,0,-1.6),0,1.5); TH.ALL['clock']((3.6,0,-1.7),0,1.35); TH.ALL['armchair']((7.0,0,-1.5),-12,1.15,c='38a860',d='1c7040')
        if night: lamp0((-14.2,1.3,1.4),'ff8830',330,.5); lamp0((-1.9,4.0,.9),'ffc060',260,.4)
    elif t==1:
        f=lambda x,z: .25*P2(x,W,2,z*.15)+.15*P2(x,W,3,z*.3); ground(G2(),W,-10,46,f)
        for x,s,k in((-17,1.55,1),(-3.6,1.35,2),(9.4,1.65,4),(17.5,1.2,3)): TH.ALL['tree']((x,-.1,-3.2),k*9-20,s,seed=k,fruit='f03040' if k%2 else 'ffb030')
        TH.ALL['cottage']((2.8,-.05,-3.4),-16,1.32); TH.ALL['cottage']((-10.6,-.05,-3.6),14,1.22,roof='3c88e0',door='f0a030',wall='fff4e0')
        for x in(-6.6,-13.4,6.6,13.4): TH.ALL['fence']((x,-.05,-1.4),0,1.15,n=6)
        for x,s,c in((-15.2,1.25,'ff9cc8'),(-5.2,1.1,'ffe060'),(-.6,1.2,'ff8090'),(7.6,1.15,'ffffff'),(12.4,1.35,'ff9cc8'),(18.6,1.1,'ffe060')): TH.ALL['bush']((x,-.05,-.9),r.uniform(-20,20),s,fl=c,seed=int(x)%5)
        for i in range(60): x,z=r.uniform(-W/2,W/2),r.uniform(1,14); flower_((x,f(x,z)+.12,z),.13,r.choice(['ff80b0','ffffff','ffd848','a080ff']),'ffe060',5,30)
    elif t==2:
        def rf(x,y,z,w,c,s=1.): roof_x(x,y,z,w,c,s)
        def roof_x(x,y,z,w,c,s):
            a=set(bpy.context.scene.collection.objects); m=M(c,.55,noise=(tuple(v*.66 for v in rgb(c)),1.5,.5)); wl=mat('rw%d'%int(x),{-15:'ffe0b0',-5:'a8d8e0',3:'f0b8c8',12:'ffd890'}[int(x)],.9,noise=({-15:'e8c088',-5:'88bccc',3:'d898b0',12:'e8bc70'}[int(x)],1.2,.4)); box((0,-3.6,0),(w,7.6,3.4),wl,.05); roof_(w,3.4,0,2.5,m,.45,8,max(6,int(w*1.7)))
            for i in range(int(w/2.1)): window_(-w/2+(i+.5)*w/int(w/2.1),-1.6,1.72,.95,1.2)
            bpy.context.view_layer.update(); T=Matrix.Translation(B((x,y,z)))@Matrix.Scale(s,4)
            for o in [o for o in bpy.context.scene.collection.objects if o not in a]: o.matrix_world=T@o.matrix_world
        for x,y,z,w,c in((-15,.6,-3,8.4,'e04838'),(-5.4,-.9,-2,7.2,'e88038'),(3.4,.9,-3.4,8.2,'d84058'),(12.6,-.6,-2.2,7.6,'e04838')): roof_x(x,y,z,w,c,1.)
        TH.ALL['chimney']((-17,2.5,-3.0),0,1.0); TH.ALL['chimney']((5.6,2.7,-3.4),0,1.1); TH.ALL['chimney']((-7,.9,-2.2),0,.95); TH.ALL['tank']((-11.6,3.0,-3.2),0,1.05); TH.ALL['antenna']((1.4,3.3,-3.4),15,1.15); TH.ALL['dish']((14.4,1.7,-2.2),-20,1.0); TH.ALL['washing']((9.0,-.1,-3.8),0,1.15); TH.ALL['tower']((18.8,-3.5,-5.),0,1.35,c='9870c8',fl=5,seed=5); TH.ALL['tower']((-1.0,-4.,-6.),0,1.25,c='b070b8',fl=6,seed=9)
    elif t==3:
        ground(mat('sea2','2890e8',.10,.6,noise=('1868c8',.7,.6,3),bump=(1.6,.4)),W,3.2,30,lambda x,z:-1.9); w=wood('c88848','985c2c',1.2)
        for i in range(int(W)): box((-W/2+.5+i*1.0,-.12,-1.2),(.96,.24,7.6),w if i%2 else wood('d89850','a86834',1.2),.03)
        box((0,-.42,2.5),(W+20,.45,.35),wood('9c6030','6c3c1a',1.2),.04).name='plane'; [lathe([(.34,-5),(.34,.55),(.26,.62),(.01,.62)],wood('a06430','6c3c1a'),(x,0,2.6),20) for x in np.arange(-W/2+2.5,W/2,5)]
        TH.ALL['shack']((-14,0,-2.4),12,1.35); TH.ALL['cottage']((8.6,0,-2.6),-12,1.35,wall='fff0d8',roof='e84838',door='38a060'); TH.ALL['light']((-3.4,0,-3.2),0,1.5); TH.ALL['nets']((-8.4,0,-1.0),8,1.15); TH.ALL['palm']((2.6,0,-3.),-20,1.35); TH.ALL['barrel']((4.6,0,-1.0),0,1.25); TH.ALL['barrel']((5.7,0,-1.3),0,1.25,c='4890d8',b='c0c8d8'); TH.ALL['umbrella']((13.6,0,-1.2),0,1.35); TH.ALL['boat']((17.6,-.6,-1.6),8,1.35,st='40a0e8')
        # a crane
        y_=M('ffc028',.4); k=M('485070',.5); [box((-19.2+s*.6,3.2,-2.6),(.22,6.4,.22),y_,.03) for s in(-1,1)]; [tube([(-19.8,.6+i*1.1,-2.5),(-18.6,1.7+i*1.1,-2.5)],.07,y_,8) for i in range(5)]; box((-17.2,6.6,-2.6),(7.4,.42,.42),y_,.05); box((-19.2,7.1,-2.6),(1.5,1.2,1.1),M('e84838',.4),.10); box((-19.2,7.2,-2.02),(1.0,.55,.05),pane(),.02); tube([(-14.4,6.4,-2.6),(-14.4,4.6,-2.6)],.04,k,6); tube([(-14.4,4.6,-2.6),(-14.2,4.3,-2.6),(-14.4,4.05,-2.6),(-14.6,4.3,-2.6)],.07,k,8)
        if night: [lamp0((x,4.6,1.5),'ffc070',120,.4) for x in(-14,8.6)]
    elif t==4:
        c='7c6cd0' if not night else '6074c4'; m=[mat(f'nc{i}',tuple(v*q for v in rgb(c)),.8,noise=(tuple(v*q*.6 for v in rgb(c)),1.8,.7,3),bump=(5,.3)) for i,q in enumerate((.85,1.,1.12))]
        for x in(-13,4): [box((x,.6+j*1.02,-1.6),(1.7+(.5 if j in(0,) else 0),.98,1.7+(.5 if j==0 else 0)),m[j%3],.09) for j in range(18)]
        TH.ALL['rack']((-8.4,0,-1.4),0,1.35); TH.ALL['barrel']((-3.6,0,-1.2),0,1.7); TH.ALL['barrel']((-1.9,0,-1.3),0,1.7); TH.ALL['barrel']((-2.75,1.86,-1.3),0,1.7); TH.ALL['cheeses']((8.2,0,-1.4),0,1.3); TH.ALL['jar']((11.6,0,-1.0),0,1.35); TH.ALL['pipes']((14.4,0,-1.8),0,1.5); TH.ALL['chest']((.9,0,-1.0),-10,1.1)
        g=mat('pipe','3cb088',.35,.5,coat=.4); tube([(-17,20,-.9),(-17,13,-.9),(-16.9,11.6,-.9),(-16.2,11.4,-.9),(-6,11.4,-.9),(-5.2,11.6,-.9),(-5.1,13,-.9),(-5.1,20,-.9)],.32,g,20); box((0,-.35,2),(W+20,.7,9),mat('flo2',tuple(v*.72 for v in rgb(c)),.7,noise=('30245c',1.2,.7),bump=(3,.3)),0).name='plane'
        for x in(-13,4): lamp0((x+2,3.4,2.2),'ffa050' if not night else '80a0ff',150 if not night else 60,.5)
    elif t==5:
        f=lambda x,z:.22*P2(x,W,2,z*.15)+.15*P2(x,W,3,z*.3); ground(snowm(),W,-10,46,f)
        for x,s,z in((-18,1.5,-3),(-15.6,1.15,-2.2),(-4.4,1.4,-3),(-2.2,1.05,-2.2),(8.6,1.55,-3.2),(11,1.2,-2.4),(18,1.1,-2.4)): TH.ALL['pine']((x,-.1,z),x*31,s)
        TH.ALL['cabin']((-10,-.05,-3.4),14,1.35); TH.ALL['cabin']((3.6,-.05,-3.6),-12,1.3); TH.ALL['igloo']((14.6,-.05,-2.2),-10,1.35); TH.ALL['snowman']((-6.7,-.05,-1.2),-10,1.25); TH.ALL['lamppost']((-13.4,0,-1.2),0,1.3); TH.ALL['lamppost']((6.6,0,-1.2),0,1.3); TH.ALL['rock']((.7,-.05,-1.),20,1.15)
        if night: [lamp0((x,1.8,.8),'ffb050',110,.5) for x in(-10,3.6)]
def skyart(t,night,s):
    """clouds: 3 pictures of 64 x 32; a sun or a moon 64 x 64"""
    if night: sky('4458b0','8090d8','303c78',.55); sun((.45,-.9,-.7),'a8b8ff',1.3,8)
    elif t==2: sky('b068c8','ffb0a0','d06888',.7); sun((-.75,-.5,-.5),'ffb878',3.2,8)
    else: sky('a8d4ff','ffffff','88b0e8',.82); sun((-.4,-1,-.6),'fff8ec',2.9,10)
def go(d,layer,t,night,k=2):
    TH.NIGHT[0]=night; MATS.clear(); begin(int(os.environ.get('SPP','40'))); 
    if layer=='sky':
        skyart(t,night,k); [cloud(i,1.,(0,-i*3.,0)) for i in range(3)]; camera(0,-2.55,6.4,2); a=shoot(64*k,96*k,f'{d}/cloud{t}{night}.png'); wipe()
        begin(40)
        if night: sky('8090d0','b0b8f0','606898',.4); sun((-.5,-.5,-.9),'fff0d8',3.6,3); ball((0,0,0),1.,mat('moon','f0e4d0',.95,.0,noise=('b0a4b0',1.9,.9,3),bump=(2.6,.5)),64); [lathe([(q*.72,.0),(q,.05),(q*.8,.0)],mat('crat','d0c4c0',.95),(1.0*x,1.0*y,math.sqrt(max(0,1-x*x-y*y))-.01),24,pitch=90-y*50,yaw=x*60) for x,y,q in((-.35,.3,.18),(.3,-.1,.24),(-.1,-.5,.15),(.45,.5,.12))]
        else: sky(power=.2); ball((0,0,0),1.,mat('sunny','fff4b0' if t!=2 else 'ffe8a0',.5,emit='ffe878' if t!=2 else 'ffc860',power=1.0),64)
        camera(0,0,2.1,0); shoot(64*k,64*k,f'{d}/orb{t}{night}.png'); return
    W=WU[layer][t]; w0=256 if t==6 else W0; E=0 if t==6 else 48; light(t,night); layer=='near' and t==4 and (sky('9890f0','8078d8','40306c',.75 if not night else .55),sun((-.4,-.9,-.8),'c8c0ff' if not night else '90a8ff',1.3 if not night else 1.0,20)); (far if layer=='far' else near)(t,W,night); t!=6 and wrap(W); ppu=w0/W; c=camera(E/2/ppu,(FLOOR-H0/2)/ppu,(w0+E)/ppu,8 if t not in(6,) else 6)
    a=shoot((w0+E)*k,H0*k,f'{d}/{layer}{t}{night}.png'); from PIL import Image
    if E: m=np.linspace(0,1,E*k)[None,:,None]; o=a[:,:w0*k].copy(); p=a[:,w0*k:]; al=p[...,3:]*(1-m)+o[:,:E*k,3:]*m; o[:,:E*k,:3]=(p[...,:3]*p[...,3:]*(1-m)+o[:,:E*k,:3]*o[:,:E*k,3:]*m)/np.maximum(al,1e-4); o[:,:E*k,3:]=al; Image.fromarray(np.uint8(np.clip(o,0,1)*255+.5)).save(f'{d}/{layer}{t}{night}.png')
if __name__=='__main__': import time; t0=time.time(); d,l,t,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(d,exist_ok=True); go(d,l,t,n,int(sys.argv[5]) if len(sys.argv)>5 else 2); print(l,t,n,round(time.time()-t0,1),'s')
