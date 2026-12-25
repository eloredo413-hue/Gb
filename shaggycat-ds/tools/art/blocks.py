"""Ground, blocks, things to pick up and what stands on the ground, as pictures: python blocks.py out_dir what...     One block is 16 dots; rendered K times larger."""
from things import *
import things as TH
K=4
def key(n=0): sky('88a8f0' if not n else '3c50a8','f4f4ff' if not n else '6070c0','a09080' if not n else '283058',.72 if not n else .55); sun((.55,-1,-.8),'fff4e2' if not n else 'a8b8ff',3.2 if not n else 1.5,7)
def view(x0,y0,w,h,path,pitch=0,k=K):
    """w x h dots; x0, y0: the left lower corner in blocks"""
    a=math.radians(pitch); c=bpy.context.scene.camera; c and bpy.data.objects.remove(c); camera(x0+w/32,(y0+h/32)/1.,w/16,pitch); return shoot(w*k,h*k,path)
def again(X=(-4,4),Y=()):
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.collection.objects):
        if o.type in('MESH','CURVE') and o.dimensions.x<6 and o.name!='wide':                       # what is as wide as this goes on by itself
            for dx in(0,)+tuple(X):
                for dy in(0,)+tuple(Y):
                    if dx or dy: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=Matrix.Translation(B((dx,dy,0)))@o.matrix_world
def seam(p,w,h,ex,ey,k=K):
    """rendered larger by ex, ey dots; the rest is laid over the beginning, softly"""
    from PIL import Image; a=np.asarray(Image.open(p).convert('RGBA'),float)/255
    if ex: m=np.linspace(0,1,ex*k)[None,:,None]; a[:,:ex*k]=a[:,w*k:(w+ex)*k]*(1-m)+a[:,:ex*k]*m
    if ey: m=np.linspace(0,1,ey*k)[:,None,None]; a[:ey*k]=a[h*k:(h+ey)*k]*(1-m)+a[:ey*k]*m
    Image.fromarray(np.uint8(np.clip(a[:h*k,:w*k],0,1)*255+.5)).save(p)
STONE=lambda c,i,q=.72: mat(f's{c}{i}',tuple(min(1,v*(.86+.14*i)) for v in rgb(c)),.85,noise=(tuple(v*q for v in rgb(c)),1.6,.6,3),bump=(6,.25))
def fill(t,d):
    begin(32); key(); r=R_(t+5)
    if t==1:
        box((2,2,-.6),(9,9,.4),mat('earth','a8682c',.95,.1,noise=('7c4418',1.5,.8,4),bump=(5,.6)),0)
        for i in range(26): x,y=r.uniform(0,4),r.uniform(0,4); q=r.uniform(.07,.20); o=ball((x,y,-.38),(q*r.uniform(1,1.5),q,.12),mat(f'st{i%4}',['c89058','8c5424','d8a870','b07840'][i%4],.8,noise=('6c3c18',4,.4)),24,roll=r.uniform(-40,40))
    elif t==0:                                                                 # wooden panels
        for i in range(2):
            for j in range(2):
                x,y=i*2+1,j*2+1; w=wood('b86c30','8c4a1c',1.6); box((x,y,-.5),(1.98,1.98,.5),wood('9c5624','703814',1.6),.05); box((x,y,-.30),(1.42,1.42,.30),w,.12,seg=4); [box((x+a,y+b,-.28-(.02 if b else 0)),(1.98 if b else .26,.26 if b else 1.98,.36),wood('a86028','7c401a',1.6),.05) for a,b in((-.86,0),(.86,0),(0,-.86),(0,.86))]
    elif t==2:                                                                 # the wall of the house below: smooth plaster, here and there some bricks
        box((2,2,-.40),(9,9,.4),M('f0c490',.9),0); c=['e08858','d4784c','e89868']
        for x0,y0 in((0,.5),(2,2.5)):
            for i,(x,y) in enumerate(((.5,0),(1.5,0),(0,.5),(1,.5),(.5,1.),(1.5,1.))): box((x0+x+.5,y0+y+.25,-.22),(.93,.43,.22),M(c[(i*2+int(x0))%3],.8),.10,seg=4)
    elif t==3:                                                                 # the stones of a quay, warm and dry
        box((2,2,-.33),(9,9,.4),M('a87850',.95),0)
        for j in range(4):
            X=0; W=[1.4,1.1,1.5] if j%2 else [1.2,1.6,1.2]
            for i,w in enumerate(W): box((X+w/2+(j%2)*.6,j+.5,-.3),(w-.08,.92,.5),M(['e0b888','d8ac78','ecc898'][(i*2+j)%3],.85),.15,seg=4); X+=w
    elif t==4:
        box((2,2,-.33),(9,9,.4),M('5c4ca0',.95),0)
        for j in range(4):
            W=[2,2]
            for i in range(2): box((i*2+1+(j%2),j+.5,-.3),(1.92,.93,.5),STONE('7c6cc8',(i+j*2)%3,.70),.11,seg=4)
    elif t==5:                                                                 # frozen earth: blue stones
        box((2,2,-.6),(9,9,.4),mat('fr','6c90d0',.9,noise=('4c6cb0',1.5,.8,4),bump=(5,.5)),0)
        for i in range(22): x,y=r.uniform(0,4),r.uniform(0,4); q=r.uniform(.12,.30); ball((x,y,-.40),(q*1.3,q,.16),mat(f'st{i%4}',['a8ccf4','88b0e4','c8e4ff','7ca0dc'][i%4],.35,.5,noise=('6c94d8',3,.4),coat=.3),24,roll=r.uniform(-40,40))
    else:
        for i in range(4):
            for j in range(4): box((i+.5,j+.5,-.3),(.97,.97,.5),mat('m%d'%((i+j)%2),'d8c8f4' if (i+j)%2 else '6c50b8',.25,.5,coat=.4,noise=('a890d8' if (i+j)%2 else '4c3490',1.8,.5)),.06)
    again(Y=(-4,4)); view(0,0,72,72,f'{d}/fill{t}.png'); seam(f'{d}/fill{t}.png',64,64,8 if t in(1,5) else 6,8 if t in(1,5) else 6)
def lip(t,d):
    """the uppermost row: 8 dots above the ground line, 24 below. Behind it stands the earth of the fill"""
    begin(48); key(); r=R_(t+9)
    if t==1:
        g=[mat(f'g{i}',c,.8,.2,noise=('249028',1.4,.6,3)) for i,c in enumerate(('58d038','44c030','70e048'))]; box((2,.80,-.30),(12,.44,.9),g[1],.10)
        for i in range(120):                                                    # tufts that hang over the edge
            x=r.uniform(0,4); l=r.uniform(.22,.52); s=r.uniform(-.14,.14); leaf_([(x,.98,.12),(x+s*.4,.98,.32),(x+s,.98-l*.7,.34),(x+s*1.3,.98-l*1.25,.26)],.085,g[i%3],6)
        for i in range(90): x=r.uniform(0,4); z=r.uniform(-.5,.2); h=r.uniform(.16,.34); s=r.uniform(-.12,.12); leaf_([(x,.95,z),(x+s*.3,.98+h*.6,z),(x+s,1.0+h,z+.03)],.05,g[i%3],5)
    elif t==0:
        c=cloth('e03848','a81c30'); g=mat('gold','ffc838',.5,.4,noise=('e09818',3,.5)); box((2,.80,-.30),(12,.42,1.2),c,.12); box((2,.60,.31),(12,.10,.06),g,.02); box((2,.88,.305),(12,.05,.05),g,.02)
        for i in range(32): x=(i+.5)/8; tube([(x,.58,.32),(x+r.uniform(-.01,.01),.46,.33),(x,.34,.32)],[.040,.036,.026],g,8)
    elif t==2:
        m=[mat(f'rt{i}',c,.35,.45,coat=.35) for i,c in enumerate(('f0601c','e85018','fa7a2c'))]; box((2,.80,-.45),(12,.40,.9),M('983024',.8),.05); led=M('fff0dc',.7)
        box((2,.36,.10),(12,.26,.95),led,.07); box((2,.18,-.02),(12,.14,.8),M('d8b8a8',.8),.03)
        for i in range(8):
            x=(i+.5)*.5; tube([(x,1.10,-.5),(x,1.02,-.05),(x,.62,.40)],.25,m[i%3],22); lathe([(.255,0),(.255,.05),(.17,.07)],m[(i+1)%3],(x,.60,.42),24,pitch=68)
    elif t==3:
        w=[wood(c,'9c6030',1.2) for c in('e0a860','d09850','ecb870')]
        for i in range(4): box((i+.5,.86,-.2),(.95,.28,1.2),w[i%3],.07); [ball((i+.5+s*.34,.88,.41),(.05,.05,.03),metal('707c98')) for s in(-1,1)]
        box((2,.58,.10),(12,.24,.34),wood('a86c34','70421c',1.2),.06); box((2,.42,.02),(12,.10,.3),wood('7c4c24','543014',1.2),.03)
    elif t==4:
        for i,(x,w) in enumerate(((.65,1.3),(1.95,1.3),(3.3,1.4))): box((x,.78,-.2),(w-.05,.42,1.2),STONE('b0a4e8',1+i%2,.78),.10,seg=4)
        g=[mat(f'mo{i}',c,.95,.05,noise=('2c7038',3,.6)) for i,c in enumerate(('58b050','48a048','70c860'))]
        blob([(x+r.uniform(-.1,.1),.97,.20+r.uniform(-.1,.1),(.17,.07,.16)) for x in(.1,.32,.55,.8,1.9,2.1,2.35,3.3,3.5,3.95)],g[0],.05,th=.4); [leaf_([(x,.96,.38),(x,.88,.44),(x+.02,.96-l,.42)],.075,g[i%3],5) for i,(x,l) in enumerate([(r.choice([.1,.32,.55,.8,1.9,2.1,2.35,3.3,3.5])+r.uniform(-.12,.12),r.uniform(.16,.42)) for _ in range(34)])]
    elif t==5:
        s=snowm(); X=np.arange(0,4,.25); L=[]
        for i,x in enumerate(X): h=.10+.07*math.sin(x*math.pi)+.05*math.sin(x*math.pi*2.5+1)*1; d_=.20+.13*math.sin(x*math.pi*1.5+.7)+.08*math.sin(x*math.pi*3); L+=[(x+o,.90,.02,(.24,.17+h*.4,.36)) for o in(-4,0,4)]; L+=[(x+o,.74-d_*.45,.28,(.17,.16+d_*.3,.13)) for o in(-4,0,4)]
        blob([q for q in L if -.6<q[0]<4.6],s,.05,th=.42).name='wide'; [lathe([(.05,0),(.03,-.16),(.004,-.18-r.random()*.22)],mat('ice','d0f0ff',.05,.7,alpha=.85),(x,.42-.05*math.sin(x*3),.24),10) for x in(.3,.8,1.55,2.1,2.75,3.4,3.75)]
    else:
        c=cloth('d02440','8c1030'); g=metal('ffc030',.25); box((2,.86,-.3),(12,.28,1.3),c,.08); box((2,.66,.0),(12,.16,.75),g,.04); [ball((i*.5+.25,.66,.39),(.06,.06,.03),shiny(['40a0ff','e83050'][i%2]),12) for i in range(8)]
    again(); view(0,-.5,72,32,f'{d}/lip{t}.png'); seam(f'{d}/lip{t}.png',64,32,6,0)
CB=['d89850','c87048','b86c50','d0a878','8874d0','a0ccf4','c0b0e8']; CP=[('d08c48','8c5426'),('c88448','7c4a20'),('b87858','744030'),('d8a05c','905c2c'),('a080c0','604888'),('d8c0a0','987858'),('ffc838','c08018')]
def small(t,d):
    """one brick block (above: with a pale upper edge) and a plank of three pieces"""
    begin(32); key(); c=CB[t]; m=[mat(f'b{i}',tuple(min(1,v*q) for v in rgb(c)),.8,noise=(tuple(v*.72 for v in rgb(c)),3,.5,3),bump=(8,.2)) for i,q in enumerate((.9,1.,1.1))]; mo=M(tuple(v*.78 for v in rgb(c)),.95)
    for k in range(2):
        x0=k*3; box((x0+.5,.5,-.09),(1,1,.4),mo,0); 
        for j in range(2): [box((x0+a,j*.5+.25,-.02),(w-.05,.45,.4),m[(i+j)%3],.06,seg=4) for i,(a,w) in enumerate([(.25,.5),(.75,.5)] if j else [(0,.5),(.5,.5),(1.,.5)])]
        if not k: box((x0+.5,.965,.04),(1.0,.07,.46),mat('cap',tuple(min(1,v*1.25+.05) for v in rgb(c)),.7),.02)
    cam_=bpy.data.objects.new; 
    for k in range(2): view(k*3,0,16,16,f'{d}/brick{t}{k}.png')
    wipe(); key(); w=wood(*CP[t],2.2); [box((x,.78,0),(1.96,.40,1.),w,.07) for x in(1,3,5)]; [ball((x+s*.86,.78,.49),(.045,.045,.03),metal('e8ecf8'),12) for x in(1,3,5) for s in(-1,1)]; box((3,.56,.30),(6,.12,.2),wood(CP[t][1]),.03); view(0,.5,96,8,f'{d}/plank{t}.png')
def blocks(d):
    L=[('crate',{},16,16,0),('prize',{},16,16,0),('prize',dict(used=1),16,16,0),('spikes',{},16,16,0),('crumb',{},16,8,.5)]
    for i,(n,k,w,h,y) in enumerate(L):
        begin(48); key(); 
        if n=='crumb': w_=wood('d8a878','94603c',2.2); [slab(P,1.,w_,0,.03) for P in([(-.49,.56),(-.12,.56),(-.03,.76),(-.14,.99),(-.49,.99)],[(-.06,.56),(.24,.56),(.17,.78),(.27,.99),(-.08,.99),(.03,.78)],[(.30,.56),(.49,.56),(.49,.99),(.33,.99),(.23,.78)])]
        else: TH.ALL[n]((0,0,0),0,1,**k)
        view(-.5,y,w,h,f'{d}/{n}{k.get("used","")}.png')
    for i,q in enumerate((0,.35,.62,-.45)): begin(48); key(); spr(q); view(-.75,0,24,32,f'{d}/spring{i}.png')
def spr(q): TH.ALL['spring']((0,0,0),0,1,h=1-q)
# ------------------------------------------------------------------ what stands on the ground: name, how, size
PROPS=[[('sofa',{},.95),('shelf',{},.98),('lamp',{},.95),('table',{},1.),('tv',{},1.),('plant',{},1.25),('cattree',{},1.),('clock',{},.92),('aquarium',{},1.05)],
 [('tree',{},.98),('bush',{},1.05),('sunflower',{},1.05),('fence',{},1.),('cottage',{},1.18),('shroom',{},1.35),('tulips',{},1.),('birdhouse',{},1.),('log',{},1.)],
 [('chimney',{},1.15),('tank',{},1.),('antenna',{},1.),('acunit',{},1.1),('vent',{},1.2),('washing',{},1.05),('planter',{},1.05),('dish',{},1.15),('topiary',{},1.1)],
 [('light',{},.95),('boat',{},1.0),('barrel',{},1.25),('shack',{},1.18),('umbrella',{},1.1),('bollard',{},1.15),('anchor',{},.85),('nets',{},.95),('palm',{},1.)],
 [('rack',{},1.05),('lantern',{},1.),('pillar',{},.95),('pipes',{},1.05),('bottles',{},1.05),('barrel',{},1.35),('chest',{},1.1),('jar',{},1.),('cheeses',{},.95)],
 [('pine',{},.98),('snowman',{},1.0),('cabin',{},1.18),('igloo',{},1.1),('rock',{},1.2),('lamppost',{},1.),('sled',{},1.1),('gifts',{},1.1),('crystals',{},1.1)]]
def props(t,n,d):
    """each one alone, with room round it; the packer cuts it out. The foot is 4 dots above the lower edge"""
    for i,(m,k,s) in enumerate(PROPS[t]):
        TH.NIGHT[0]=n; begin(48); key(n); TH.ALL[m]((0,0,0),0 if m not in('cottage','cabin','shack','igloo') else -9,s,**k); view(-4,-.25,128,128,f'{d}/prop{t}{n}{i}.png',5,3)
ONLY=os.environ.get('ONLY','gold bell')
def items(d):
    def one(n,f,w,h,y0,k=K,s=48): begin(s); key(); f(); view(-w/32,y0,w,h,f'{d}/{n}.png',6,k)
    one('milk',lambda:TH.ALL['milk']((0,.04,0),0,1.12),24,24,-.06); one('tuna',lambda:TH.ALL['tuna']((0,.05,0),0,1.25),24,16,-.04); one('yarn',lambda:yarn_((0,.5,0),.46),16,16,0); one('cheese',lambda:TH.ALL['cheese']((0,.12,0),-16,1.05),24,16,0); one('carton',lambda:TH.ALL['carton']((0,0,0),0,1.0),32,24,-.06)
    for i in range(8): one(f'fish{i}',lambda:TH.ALL['fishy']((0,.5,0),45*math.sin(i*math.pi/4),.98),24,16,0)
    for i in range(12): 'gold' in ONLY and one(f'gold{i}',lambda:TH.ALL['fishy']((0,.75,0),i*30,1.55,c='gold'),32,24,0)
    for i in range(5): 'bell' in ONLY and one(f'bell{i}',lambda:TH.ALL['bell']((0,0,0),0,1.,sw=-26+i*13),48,48,-.06)
    one('post',lambda:TH.ALL['post']((0,0,0),0,1.,h=7.),48,144,-.06)
if __name__=='__main__':
    import time; t0=time.time(); d=sys.argv[1]; os.makedirs(d,exist_ok=True)
    for w in sys.argv[2:]:
        a=w.split(':'); f=globals()[a[0]]; f(*[int(x) for x in a[1:]],d)
    print(sys.argv[2:],round(time.time()-t0,1),'s')
