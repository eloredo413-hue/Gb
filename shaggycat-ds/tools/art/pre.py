"""Pre-rendered pictures with Blender (Cycles). Run with a Python that has bpy:  python art/<script>.py
Our own axes: x right, y up, z towards the viewer. Blender's: x right, y away, z up."""
import os,sys,math
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.join(H,'..')]
import bpy
from mathutils import Matrix,Vector
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4)) if isinstance(h,str) else tuple(h)
def lin(c): return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in rgb(c))
def B(p): return (p[0],-p[2],p[1])
MATS={}; SHAPES={}
def begin(samples=48,view='Standard'):
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); SHAPES.clear(); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=samples; c.use_denoising=True; c.max_bounces=6; c.transparent_max_bounces=16; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4
    sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform=view; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS','2')); sc.render.use_persistent_data=True; return sc
# ------------------------------------------------------------------ surfaces
TOON=int(os.environ.get('TOON','1'))
def vivid(c,k=1.16):
    q=np.array(rgb(c),float); g=q.mean(); return tuple(np.clip(g+(q-g)*k,0,1)*(1 if g>.85 else 1.03)) if q.max()<.97 else tuple(np.clip(g+(q-g)*k,0,1))
def mat(name,col='ffffff',rough=.55,spec=.4,metal=0,emit=None,power=1.,alpha=1,trans=0,vertex=False,noise=None,bump=None,coat=0,sss=0,grad=None,sheen=0):
    """noise: (colour, scale, amount, detail) spots of another colour; bump: (scale, strength); grad: (colour below, y0, y1) in the world"""
    key=(name,)
    if TOON:                                                                   # calmer surfaces and fuller colours: a toy world, not a photograph
        if not isinstance(col,str) or col!='ffffff': col=vivid(col)
        if emit: emit=vivid(emit,1.06)
        if noise: c_,sc_,am_,*de_=noise; k_=rgb(col); n_=rgb(vivid(c_)); noise=(tuple(a+(b-a)*.55 for a,b in zip(k_,n_)),sc_*.7,am_*.8,1)
        if bump: bump=(bump[0]*.7,bump[1]*.3)
    if key in MATS: return MATS[key]
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; I=b.inputs; I['Roughness'].default_value=rough; I['Specular IOR Level'].default_value=spec; I['Metallic'].default_value=metal
    if coat: I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.12
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.4,.25,.2); I['Subsurface Scale'].default_value=.3
    if trans: I['Transmission Weight'].default_value=trans; I['IOR'].default_value=1.33
    if sheen: I['Sheen Weight'].default_value=sheen
    if alpha<1: I['Alpha'].default_value=alpha
    src=None
    if vertex: v=N.new('ShaderNodeVertexColor'); v.layer_name='Col'; src=v.outputs['Color']; 
    else: r=N.new('ShaderNodeRGB'); r.outputs[0].default_value=(*lin(col),1); src=r.outputs[0]
    def mixer(a,c,f): x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(a,x.inputs[6]); x.inputs[7].default_value=(*lin(c),1); L.new(f,x.inputs[0]); return x.outputs[2]
    if noise:
        c,sc,am,*de=noise; t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=de[0] if de else 2; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],t.inputs['Vector']); r=N.new('ShaderNodeMapRange'); L.new(t.outputs[0],r.inputs[0]); r.inputs[1].default_value=.5-.5*(1-am)*.4; r.inputs[2].default_value=.5+.35; src=mixer(src,c,r.outputs[0])
    if grad:
        c,y0,y1=grad; g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); r=N.new('ShaderNodeMapRange'); L.new(s.outputs[2],r.inputs[0]); r.inputs[1].default_value=y1; r.inputs[2].default_value=y0; src=mixer(src,c,r.outputs[0])
    L.new(src,I['Base Color'])
    if emit: I['Emission Color'].default_value=(*lin(emit),1); I['Emission Strength'].default_value=power
    if vertex=='glow': L.new(src,I['Emission Color']); I['Emission Strength'].default_value=power
    if bump:
        sc,st=bump[:2]; t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=3; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],t.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=.1; L.new(t.outputs[0],u.inputs['Height']); L.new(u.outputs[0],I['Normal'])
    MATS[key]=m; return m
def obj(name,verts,faces,m,smooth=True,col=None,sub=0,bevel=0,parent=None,seg=2):
    """verts in our axes"""
    me=bpy.data.meshes.new(name); me.from_pydata([B(v) for v in verts],[],[list(map(int,f)) for f in faces]); me.update()
    if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=np.asarray(col,float); c=c[:,:3]; l=np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4); a.data.foreach_set('color',np.concatenate([l,np.ones((len(l),1))],1).astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if bevel: k=o.modifiers.new('b','BEVEL'); k.width=bevel; k.segments=seg; k.limit_method='ANGLE'; k.harden_normals=False
    if sub: k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=sub
    return o
def place(o,p=(0,0,0),yaw=0,s=1.,pitch=0,roll=0):
    """p in our axes, degrees; roll: clockwise for the viewer"""
    s=(s,s,s) if np.isscalar(s) else s; o.matrix_world=Matrix.Translation(B(p))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(roll),4,'Y')@Matrix.Diagonal((s[0],s[2],s[1],1)); return o
def copy(o,**k): q=o.copy(); bpy.context.scene.collection.objects.link(q); return place(q,**k)
# ------------------------------------------------------------------ simple solids
def box(p,s,m,r=.04,yaw=0,pitch=0,roll=0,seg=3):
    """centre, size, rounding"""
    x,y,z=[v/2 for v in s]; V=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=obj('box',V,F,m,True,bevel=min(r,min(s)*.45),seg=seg); 
    k=o.modifiers.new('n','WEIGHTED_NORMAL'); return place(o,p,yaw,1,pitch,roll)
def ball(p,r,m,seg=32,sq=None,**k):
    r=(r,r,r) if np.isscalar(r) else r; key=('ball',seg,m.name)
    if key not in SHAPES:
        k_=seg//2; V=[(0,-1,0)]+[(math.cos(a)*math.sin(b),math.sin(a),math.cos(a)*math.cos(b)) for a in np.linspace(-math.pi/2,math.pi/2,k_+1)[1:-1] for b in np.linspace(0,2*math.pi,seg,False)]+[(0,1,0)]; e=len(V)-1; q=1+(k_-2)*seg
        F=[(0,1+(i+1)%seg,1+i) for i in range(seg)]+[(1+j*seg+i,1+j*seg+(i+1)%seg,1+(j+1)*seg+(i+1)%seg,1+(j+1)*seg+i) for j in range(k_-2) for i in range(seg)]+[(q+i,q+(i+1)%seg,e) for i in range(seg)]; o=obj('ball',V,F,m); SHAPES[key]=o.data
    else: o=bpy.data.objects.new('ball',SHAPES[key]); bpy.context.scene.collection.objects.link(o)
    return place(o,p,s=r,**k)
def lathe(prof,m,p=(0,0,0),n=32,s=1.,smooth=True,sub=0,**k):
    """[(radius, height), ...]"""
    V=[];F=[]
    for r,y in prof: V+=[(r*math.sin(a),y,r*math.cos(a)) for a in np.linspace(0,2*math.pi,n,False)]
    for i in range(len(prof)-1): F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    F.append(list(range(n))[::-1]); F.append([(len(prof)-1)*n+j for j in range(n)]); o=obj('lathe',V,F,m,smooth,sub=sub); 
    if smooth: k_=o.modifiers.new('e','EDGE_SPLIT'); k_.split_angle=math.radians(50)
    return place(o,p,s=s,**k)
def tube(P,r,m,n=16,cyclic=False,flat=None):
    """a round line through points; r one number or one for each"""
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1.; c.bevel_resolution=max(1,n//4); c.resolution_u=8; c.use_fill_caps=True; s=c.splines.new('NURBS'); s.points.add(len(P)-1); R=[r]*len(P) if np.isscalar(r) else r
    for q,a,b in zip(s.points,P,R): q.co=(*B(a),1); q.radius=b
    s.use_endpoint_u=True; s.order_u=min(4,len(P)); s.use_cyclic_u=cyclic; c.materials.append(m); o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); return o
def slab(P,d,m,z=0,r=.04,y=None):
    """a flat shape: outline in x, y (counterclockwise), thick d, its middle at z. y: lying on the ground instead, the outline is x, z"""
    n=len(P); V=[(a,b,z+d/2) for a,b in P]+[(a,b,z-d/2) for a,b in P]; F=[list(range(n)),list(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    if y is not None: V=[(a,y+c-z,-b) for a,b,c in V]
    return obj('slab',V,F,m,True,bevel=r,seg=3)
def blob(L,m,res=.08,p=(0,0,0),s=1.,yaw=0,th=.6):
    """round lumps that melt into each other: [(x, y, z, r), ...] or (x,y,z,(rx,ry,rz))"""
    d=bpy.data.metaballs.new('mb'); d.resolution=d.render_resolution=res; d.threshold=th; o=bpy.data.objects.new('mb',d); bpy.context.scene.collection.objects.link(o)
    for x,y,z,r in L:
        e=d.elements.new(); e.co=B((x,y,z))
        if np.isscalar(r): e.radius=r*1.42
        else: e.type='ELLIPSOID'; e.radius=1.42; e.size_x,e.size_y,e.size_z=r[0],r[2],r[1]
    d.materials.append(m); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q=bpy.data.objects.new('blob',me); bpy.context.scene.collection.objects.link(q); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return place(q,p,yaw,s)
def text(t,m,p=(0,0,0),size=1.,d=.05,yaw=0): c=bpy.data.curves.new('x','FONT'); c.body=t; c.size=size; c.extrude=d; c.bevel_depth=d*.3; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(m); o=bpy.data.objects.new('x',c); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation(B(p))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(90),4,'X'); return o
# ------------------------------------------------------------------ the models of the games themselves, as fine meshes
def model(fn,p=(0,0,0),yaw=0,s=1.,rough=.6,spec=.35,anim=None,frame=0,mt=None,**k):
    """fn: a function of props.py or foes.py. One object with the painted colours"""
    import kit,sprites,importlib
    mod=sys.modules[fn.__module__]; keep=mod.Model; mod.Model=sprites.Big
    try: m=fn(kit.Atlas(8,8))
    finally: mod.Model=keep
    T=m.anims[anim][1][frame] if m.anims and anim is not None else np.tile(np.eye(4,3),(max(1,len(m.names)),1,1)); V=[];F=[];C=[];n=0
    for P,c,b0,b1,w,fl in m.parts:
        X=[np.einsum('rci,rij->rcj',P,T[b][:,:3])+T[b][:,3][:,None] for b in(b0,b1)] if m.names else [P,P]; X=X[0]*(1-w[:,None,None])+X[1]*w[:,None,None]; r,q=X.shape[:2]; i=np.arange(r*q).reshape(r,q)+n; f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); F.append(f if not fl else f[:,::-1]); V.append(X.reshape(-1,3)); C.append(c.reshape(-1,c.shape[-1])); n+=r*q
    V,F,C=np.concatenate(V),np.concatenate(F),np.concatenate(C); o=obj(fn.__name__,V,F,mt or mat('painted',vertex=True,rough=rough,spec=spec)); 
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=np.clip(C[:,:3],0,1); l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); a.data.foreach_set('color',np.concatenate([l,np.ones((len(l),1))],1).astype(np.float32).ravel()); k_=o.modifiers.new('w','WELD'); k_.merge_threshold=.0005; return place(o,p,yaw,s,**k)
# ------------------------------------------------------------------ light, camera, picture
def sun(d,col='fff4e0',power=3.5,soft=6):
    """d: where the light travels, our axes; soft: degrees"""
    l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.color=lin(col); l.angle=math.radians(soft); o=bpy.data.objects.new('sun',l); bpy.context.scene.collection.objects.link(o); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(B(d)).to_track_quat('-Z','Y'); return o
def lamp(p,col,power,r=.2): l=bpy.data.lights.new('l','POINT'); l.energy=power; l.color=lin(col); l.shadow_soft_size=r; o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=B(p); return o
def sky(top='88b8f0',low='e8f0ff',ground='90a070',power=.8):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; g=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'],s.inputs[0]); r=N.new('ShaderNodeValToRGB'); m=N.new('ShaderNodeMapRange'); L.new(s.outputs[2],m.inputs[0]); m.inputs[1].default_value=-1; L.new(m.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].color=(*lin(ground),1); e[0].position=.42; e[1].color=(*lin(top),1); q=e.new(.52); q.color=(*lin(low),1); L.new(r.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=power
def camera(cx,cy,w,pitch=8,dist=60,persp=None):
    """flat view of w units across, looking at (cx, cy, 0) from a little above"""
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; a=math.radians(pitch); o.location=B((cx,cy+dist*math.sin(a),dist*math.cos(a))); o.rotation_euler=(math.radians(90)-a,0,0); c.clip_end=500
    if persp: c.type='PERSP'; c.angle=math.radians(persp)
    else: c.type='ORTHO'; c.ortho_scale=w
    c.sensor_fit='HORIZONTAL'; return o
def shoot(w,h,path=None):
    """-> h x w x 4, 0..1, colours as on a screen, not multiplied"""
    sc=bpy.context.scene; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; p=path or f'/tmp/claude-0/s/341932493820/scratchpad/bl/r{os.getpid()}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True); from PIL import Image; return np.asarray(Image.open(p).convert('RGBA'),float)/255
def hide(L,on=True):
    for o in L: o.hide_render=on
def wipe():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
