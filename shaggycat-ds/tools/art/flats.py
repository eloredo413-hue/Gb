"""Plants and stones for Shaggy Cat 3D (DS), where they are flat pictures that turn to the lens: python flats.py out_dir
Drawn the way the great workstations of 1996 drew: smooth round puffs, one strong light, a shine on everything, a blue light from behind."""
from blocks import *
from things import *
def wax(c,d=None,r=.34,coat=.35): return mat('wax'+c+(d or ''),c,r,.5,coat=coat,grad=(d,-.2,3.6) if d else None)
def leaf3(n,c,d,y0,y1): return mat('sgi'+n,c,.42,.5,coat=.25,grad=(d,y0,y1),bump=(5,1.6))
def trunk_(h=2.0): b=mat('sgib','b87838',.5,.5,coat=.2,noise=('6c3c14',4,.9,3),bump=(6,1.6)); lathe([(.50,0),(.34,.16),(.25,.6),(.22,1.2),(.27,h)],b,n=28); return b
def tree3(p=(0,0,0),yaw=0,s=1.,**k):
    b=trunk_(2.1); [tube([(0,1.5,0),(x*.5,2.0,z*.5),(x,2.6,z)],[.16,.11,.07],b) for x,z in((-.8,.1),(.8,0))]; g=leaf3('t','58d83c','106c2c',1.7,4.0); r=np.random.RandomState(3)
    for x,y,z,q in((0,3.40,-.1,1.02),(-1.12,2.72,.05,.82),(1.12,2.76,.0,.82),(0,2.62,.50,.80),(-.62,3.30,.42,.66),(.66,3.42,.36,.66),(-.62,2.42,.72,.52),(.66,2.44,.70,.54),(-1.55,2.48,.3,.44),(1.56,2.50,.25,.44),(.05,3.02,.98,.50),(0,4.02,.1,.50)): ball((x,y,z),(q,q*.93,q),g,40)
    for x,y,z in((-1.05,2.75,.90),(.62,3.55,1.02),(1.15,2.62,.86),(.05,2.52,1.42),(-.52,3.62,1.06)): ball((x,y,z),.17,wax('ff2838',None,.16,.8),24); ball((x+.02,y+.17,z),(.03,.05,.03),wax('5c3414'),12)
def bush3(p=(0,0,0),yaw=0,s=1.,**k):
    g=leaf3('b','5cdc40','128034',.0,1.1); [ball((x,y,z),(q,q*.95,q*.8),g,36) for x,y,z,q in((0,.50,0,.62),(-.66,.34,.08,.48),(.68,.36,.04,.48),(-.32,.36,.40,.40),(.34,.34,.42,.40),(-1.04,.22,.1,.30),(1.06,.22,.1,.30))]
    for x,y,z in((-.72,.52,.62),(-.12,.84,.56),(.42,.62,.80),(.92,.48,.52),(-.30,.40,.84),(.12,.26,.84)):
        [ball((x+.10*math.sin(a),y+.10*math.cos(a),z),(.075,.075,.04),wax('ff84c0',None,.3),14) for a in np.arange(5)*1.2566]; ball((x,y,z+.05),.05,wax('ffe040',None,.3),12)
def pine3(p=(0,0,0),yaw=0,s=1.,**k):
    b=trunk_(1.0); g=mat('sgip','24b070',.40,.5,coat=.3,grad=('0a4c3c',.3,4.4),bump=(6,1.5)); sn=mat('sgis','fbfdff',.35,.5,coat=.3,sss=.2)
    for i in range(5):
        y=.62+i*.74; R=1.14-i*.18; n=10-i; lathe([(.02,y+1.18),(R*.42,y+.62),(R*.80,y+.20),(R*.93,y+.02),(R*.80,y-.06),(R*.3,y+.02)],g,n=40)
        for j in range(n): a=(j+(i&1)*.5)*2*math.pi/n; ball((R*.88*math.sin(a),y+.05,R*.88*math.cos(a)),(R*.27,R*.17,R*.27),g,20); ball((R*.72*math.sin(a),y+.23,R*.72*math.cos(a)),(R*.21,R*.09,R*.21),sn,18)
    ball((0,4.72,0),(.20,.30,.20),sn,24); lathe([(.36,4.24),(.24,4.42),(.05,4.72)],sn,n=24)
def rock3(p=(0,0,0),yaw=0,s=1.,**k): ALL_['rock']((0,0,0),0,1.)
FULL=dict(tulips=1,sunflower=1,palm=1)
def shiny_():
    """the same plants as in the flat game, in glossy wax"""
    for m in bpy.data.materials:
        q=m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if q and not q.inputs['Emission Strength'].default_value>.5 or q: q.inputs['Roughness'].default_value=.36; q.inputs['Coat Weight'].default_value=.3; q.inputs['Coat Roughness'].default_value=.15
def light3(): sun((.55,-.75,-.75),'fff6e4',4.6,9); sun((-.9,-.15,.55),'70a8ff',2.2,10); sun((-.7,.1,-.8),'c8dcff',.7,20); sky('88b8f0','e8f0ff','6c9c68',.62)
ALL_=TH.ALL
L=[('tree',tree3,4.7,4.7,128,128),('bush',bush3,2.9,1.45,64,32),('pine',pine3,2.6,5.2,64,128),('rock',0,3.0,1.5,64,32),('palm',0,4.4,4.4,128,128),('tulips',0,2.0,2.0,64,64),('sunflower',0,1.5,3.0,32,64),('shroom',0,1.7,1.7,64,64)]
if __name__=='__main__':
    d=sys.argv[1]; os.makedirs(d,exist_ok=True)
    for n,k,w,h,W,H in L:
        if len(sys.argv)>2 and n not in sys.argv[2:]: continue
        begin(48); light3(); (k or (lambda:ALL_[n]((0,0,0),0,1.)))(); c=bpy.context.scene.camera; c and bpy.data.objects.remove(c); 0 if k else shiny_(); camera(0,h/2-.06,w,6); shoot(W*4,H*4,f'{d}/flat_{n}.png')
