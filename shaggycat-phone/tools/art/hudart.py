"""What lies over the picture in the modern versions, as real things: python hudart.py out_dir [heart heart0 clock lock]"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from real import *
import numpy as np
from PIL import Image
def studio(k=1.):
    """a room with bright windows: that is what metal needs to look like metal"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; tc=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],s.inputs[0]); r=N.new('ShaderNodeValToRGB'); m=N.new('ShaderNodeMapRange'); m.inputs[1].default_value=-1; L.new(s.outputs[2],m.inputs[0]); L.new(m.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.10,.06,.03,1); e[1].position=1; e[1].color=(.50,.62,.90,1)
    for p,c in((.44,(.16,.10,.06,1)),(.50,(.9,.80,.62,1)),(.58,(.28,.32,.42,1)),(.74,(1.5,1.45,1.35,1)),(.84,(.35,.42,.60,1))): q=e.new(p); q.color=c
    L.new(r.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=k
    def soft(p,s,pw,c=(1,1,1)): l=bpy.data.lights.new('a','AREA'); l.energy=pw; l.size=s; l.color=c; o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=B(p); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-Vector(B(p))).to_track_quat('-Z','Y')
    soft((-4,6,7),3.5,520,(1,.96,.88)); soft((6,2,6),2.5,150,(.75,.85,1)); soft((0,-5,5),3,60,(1,.8,.6))
def begin_(spp): sc=begin(spp); sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=.15; return sc
def metal(name,c,rough=.18,b=.02,bs=9.,coat=0): 
    g=G(name); q=g.noise(bs,9,.62); g.set(col=g.mix(c,tuple(v*.72 for v in rgb(c)),g.map(q,.45,.75)),rough=rough,spec=.5,nor=g.bump(q,.25,b)); g.I['Metallic'].default_value=1.; g.I['Roughness'].default_value=rough
    if coat: g.I['Coat Weight'].default_value=coat
    return g.m
def enamel(name,c,rough=.12): g=G(name); g.set(col=c,rough=rough,spec=.5); g.I['Coat Weight'].default_value=1.; g.I['Coat Roughness'].default_value=.05; return g.m
def picture(n,cx,cy,w,px,py): camera(cx,cy,w,0); q=shoot(px,py); Image.fromarray(np.uint8(np.clip(q,0,1)*255+.5)).save(f'{sys.argv[1]}/{n}.png')
def heart_(full):
    begin_(120); studio(.9); n=140; k=70; V=[];F=[]; T=np.linspace(0,2*math.pi,n,False); hx=16*np.sin(T)**3/17.; hy=(13*np.cos(T)-5*np.cos(2*T)-2*np.cos(3*T)-np.cos(4*T))/17.
    for s in(1,-1):
        for j in range(k+1): a=j/k*math.pi/2; c,z=math.sin(a)**.80,math.cos(a)**1.*.46*s; V+=[(x*c,(y+.10)*c-.10,z) for x,y in zip(hx,hy)]
    for q in(0,1): o=q*(k+1)*n; F+=[((o+j*n+i,o+(j+1)*n+i,o+(j+1)*n+(i+1)%n,o+j*n+(i+1)%n) if q==0 else (o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i)) for j in range(k) for i in range(n)]
    g=G('heart'+str(full)); g.set(col=(.72,.012,.035) if full else (.16,.17,.24),rough=.10 if full else .22,spec=.5); g.I['Coat Weight'].default_value=1.; g.I['Coat Roughness'].default_value=.03
    if full: g.I['Subsurface Weight'].default_value=.25; g.I['Subsurface Radius'].default_value=(.5,.08,.05)
    o=obj('h',V,F,g.m); r=metal('rim',(1.,.74,.32) if full else (.42,.42,.50),.2,.004); tube([(x*1.02,y*1.02,0) for x,y in zip(hx[::4],hy[::4])],.055,r,16,cyclic=True); picture('heart' if full else 'heart0',0,-.02,2.45,256,256)
def heart(): heart_(1)
def heart0(): heart_(0)
def clock():
    begin_(100); studio(.95); g=metal('gold',(1.,.70,.24),.18,.01); w=enamel('dial',(.90,.89,.85),.25); k=enamel('ink',(.02,.025,.05),.2); r=enamel('red',(.75,.03,.03),.2); lathe([(.93,-.1),(.93,.10),(.001,.10)],w,(0,0,0),96,pitch=90); lathe([(1.06,-.16),(1.10,-.06),(1.10,.10),(1.05,.19),(.97,.20),(.90,.12),(.90,.02)],g,(0,0,0),96,pitch=90)
    for i in range(12): a=i*math.pi/6; L_=.17 if i%3==0 else .09; box((math.sin(a)*(.83-L_/2),math.cos(a)*(.83-L_/2),.11),(.055 if i%3==0 else .035,L_,.03),k,.01,roll=-math.degrees(a))
    for a,l,q in((-52,.42,.085),(38,.62,.065)): t=math.radians(a); box((math.sin(t)*l/2,math.cos(t)*l/2,.15),(q,l+.1,.035),k,.015,roll=-a)
    ball((0,0,.17),(.09,.09,.06),r,32); picture('clock',0,0,2.45,256,256)
def lock():
    begin_(100); studio(.95); g=metal('gold',(1.,.70,.24),.20,.02); s=metal('steel',(.75,.76,.80),.18,.01); k=enamel('ink',(.01,.01,.02),.3); box((0,-.32,0),(1.45,1.12,.5),g,.16,seg=8); a=np.linspace(0,math.pi,15); tube([(.46,.10,0)]+[(.46*math.cos(t),.44+.46*math.sin(t),0) for t in a]+[(-.46,.10,0)],.115,s,24); ball((0,-.24,.25),(.15,.15,.03),k,32); box((0,-.46,.255),(.12,.34,.03),k,.02); picture('lock',0,.0,2.45,256,256)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True); w=sys.argv[2:]
    for n in('heart','heart0','clock','lock'):
        if n in w: globals()[n]()
