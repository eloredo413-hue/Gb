"""The worlds of the modern version, as a camera would see them: the same places, but real leaves and blades of grass, bark, stone, cloth and glass, a true sky and the exposure of film. python real.py out_dir scale job..., job: layer world night (near10)"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from worlds import *
import worlds as WO, scenes as SC, things as TH, pre, colorsys
MODS=(pre,TH,SC,WO)
def put(**k):
    for n,f in k.items():
        globals()[n]=f
        for m in MODS: setattr(m,n,f)
# ------------------------------------------------------------------ colours of nature
def nat(c,sat=.78,val=1.,most=.86):
    h,s,v=colorsys.rgb_to_hsv(*rgb(c))
    if T_[0]==2 and s>.3: (h,s,v)=(.03+.03*((h*13)%1),s*.85,v*.86) if h>.80 or h<.13 else (.60,s*.62,v*.72) if .55<h<=.80 else (h,s*.8,v*.8)      # the old town: burnt clay, slate, green copper
    return colorsys.hsv_to_rgb(h,min(.80,s*sat),min(most,v*val))
GR={'grass':((.400,.500,.150),(.260,.370,.095)),'leaf':((.300,.420,.140),(.150,.250,.075)),'fir':((.150,.260,.155),(.075,.145,.090)),'cyp':((.150,.260,.120),(.080,.150,.070))}
def cls(name):
    n=name.split('|')[0].lower()
    for k,L in (('snow',('snow','fsn','msn','nsn','fsn0')),('water',('sea','seaf','wfall','icf')),('cloud',('cl','flf')),('grass',('mesa','fh','fg','mg','mh','ng','ig','mgr','grass','hil','isl','g1','g2','row')),('leaf',('leaf','pf')),('cyp',('cy',)),('fir',('fir','pine')),('bark',('ptr','bark','trunk')),('sand',('sand','snd')),('rock',('cliff','ir','lr','rk','rock','mt','mrock','mound')),('wall',('hs','ct','clt','nw','wall','foot')),('stone',('ca','cm','cn','cf','hw','ce','flo','stone','cmf','cnf')),('tile',('hf',)),('floor',('flr','flr2')),('wood',('wood',)),('cloth',('cloth','cur')),('metal',('metal',)),('shiny',('shiny',)),('mist',('glowmist',)),('glow',('glow',)),('glass',('gl','pane','gls','air','vw','hl'))):
        for p in L:
            if n==p or (n.startswith(p) and (len(n)==len(p) or not n[len(p)].isalpha() or (len(n)-len(p) in(6,7,12,13) or n[len(p):len(p)+1] in '0123456789') )): return k
    return 'paint'
class G:
    """a small helper for writing shader graphs"""
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.N=s.m.node_tree.nodes; s.L=s.m.node_tree.links; s.b=s.N['Principled BSDF']; s.I=s.b.inputs; s.geo=s.N.new('ShaderNodeNewGeometry'); s.pos=s.geo.outputs['Position']
    def n(s,t,**k): q=s.N.new('ShaderNode'+t); [setattr(q,a,v) for a,v in k.items()]; return q
    def link(s,a,b): s.L.new(a,b)
    def noise(s,scale,detail=6,rough=.55,stretch=None,dist=0,vec=None):
        t=s.n('TexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Roughness'].default_value=rough; t.inputs['Distortion'].default_value=dist; v=vec or s.pos
        if stretch: q=s.n('VectorMath',operation='MULTIPLY'); s.link(v,q.inputs[0]); q.inputs[1].default_value=stretch; v=q.outputs[0]
        s.link(v,t.inputs['Vector']); return t.outputs[0]
    def voro(s,scale,feature='F1',out=0,stretch=None):
        t=s.n('TexVoronoi',feature=feature); t.inputs['Scale'].default_value=scale; v=s.pos
        if stretch: q=s.n('VectorMath',operation='MULTIPLY'); s.link(v,q.inputs[0]); q.inputs[1].default_value=stretch; v=q.outputs[0]
        s.link(v,t.inputs['Vector']); return t.outputs[out]
    def map(s,f,a,b,c=0.,d=1.): r=s.n('MapRange'); s.link(f,r.inputs[0]); [setattr(r.inputs[i+1],'default_value',v) for i,v in enumerate((a,b,c,d))]; return r.outputs[0]
    def col(s,c): r=s.n('RGB'); r.outputs[0].default_value=(*lin(c),1); return r.outputs[0]
    def mix(s,a,b,f,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); 
        for i,v in((6,a),(7,b)):
            if isinstance(v,(tuple,str)): x.inputs[i].default_value=(*lin(v),1)
            else: s.link(v,x.inputs[i])
        if isinstance(f,(int,float)): x.inputs[0].default_value=f
        else: s.link(f,x.inputs[0])
        return x.outputs[2]
    def math(s,op,a,b=0.):
        x=s.n('Math',operation=op); 
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.link(v,x.inputs[i])
        return x.outputs[0]
    def up(s): q=s.n('SeparateXYZ'); s.link(s.geo.outputs['Normal'],q.inputs[0]); return q.outputs[2]
    def bump(s,h,strength,dist=.05,before=None): u=s.n('Bump'); u.inputs['Strength'].default_value=strength; u.inputs['Distance'].default_value=dist; s.link(h,u.inputs['Height']); before and s.link(before,u.inputs['Normal']); return u.outputs[0]
    def set(s,**k):
        for a,v in k.items():
            i=s.I[{'col':'Base Color','rough':'Roughness','nor':'Normal','spec':'Specular IOR Level','metal':'Metallic','coat':'Coat Weight','sheen':'Sheen Weight','sss':'Subsurface Weight','trans':'Transmission Weight','emit':'Emission Color','power':'Emission Strength','ior':'IOR','crough':'Coat Roughness'}[a]]
            if isinstance(v,(int,float)): i.default_value=v
            elif isinstance(v,(tuple,str)): i.default_value=(*lin(v),1)
            else: s.link(v,i)
    def random(s): return s.n('ObjectInfo').outputs['Random']
HAZE=[None]; T_=[1,0]; STONE={'ca':(.47,.42,.37),'cm':(.52,.46,.39),'cn':(.50,.44,.37),'cf':(.36,.32,.28),'hw':(.33,.29,.31),'ce':(.5,.44,.38)}; PLAST=[(.86,.77,.60),(.72,.54,.46),(.88,.84,.76),(.62,.44,.38),(.84,.74,.62),(.66,.66,.62),(.80,.66,.58),(.56,.58,.60)]
def rmat(name,col='ffffff',rough=.55,spec=.4,metal=0,emit=None,power=1.,alpha=1,trans=0,vertex=False,noise=None,bump=None,coat=0,sss=0,grad=None,sheen=0):
    if (name,) in MATS: return MATS[name,]
    k=cls(name); 
    if metal and k!='metal': k='metal'
    if emit and k not in('glow','water','glass'): k='glow'
    g=G(name); d=noise[0] if noise else (grad[0] if grad else None); base=nat(col)
    if vertex: v=g.n('VertexColor',layer_name='Col'); base=g.mix(v.outputs['Color'],(.5,.5,.5),.12)
    if k in('grass','leaf','cyp','fir'):
        a,b=GR['grass' if k=='grass' else k]; h=colorsys.rgb_to_hsv(*rgb(col))[0] if not vertex else .3
        if not .20<h<.48: a=nat(col,.75,.80); b=nat(col,.85,.45)      # trees in flower or in autumn
        c=g.mix(a,b,g.map(g.noise(.55,5),.35,.65)); c=g.mix(c,tuple(v*.62 for v in rgb(b)),g.map(g.noise(5.,6),.45,.75,0,.7)); g.set(col=c,rough=.85,spec=.15,nor=g.bump(g.noise(9.,8,.7),.8,.12))
    elif k=='bark': c=g.mix((.36,.29,.22),(.17,.125,.09),g.map(g.noise(3.,8,.65,(3.,3.,.6)),.35,.62)); g.set(col=c,rough=.9,spec=.15,nor=g.bump(g.noise(4.,10,.7,(4.,4.,.5)),1.,.10))
    elif k=='snow': c=g.mix((.93,.95,.98),(.80,.86,.95),g.map(g.noise(.8,5),.4,.75)); g.set(col=c,rough=.65,spec=.35,sss=.25,nor=g.bump(g.noise(18.,8,.7),.25,.03,g.bump(g.noise(1.6,4),.5,.25))); g.I['Subsurface Radius'].default_value=(.10,.16,.25); g.I['Subsurface Scale'].default_value=.4
    elif k=='water': ice='wf' in name or 'ic' in name; dp=g.mix((.03,.30,.42),(.02,.20,.34),g.map(g.noise(.25,4),.4,.65)); g.set(col=(.80,.91,.97) if ice else dp,rough=.10 if not ice else .25,spec=.5,ior=1.33,emit=(.55,.80,.95) if ice else (.02,.30,.44),power=.10 if ice else .16,nor=g.bump(g.noise(3.2,8,.62,(1.,2.4,1.)),.7,.10,g.bump(g.noise(.7,5,.55,(1.,2.4,1.)),.8,.30))); 
    elif k=='sand': c=g.mix((.80,.69,.50),(.62,.50,.34),g.map(g.noise(1.2,7),.35,.7)); g.set(col=c,rough=.95,spec=.15,nor=g.bump(g.noise(40.,4,.8),.35,.02,g.bump(g.noise(3.,4,.5,(1.,3.,1.)),.6,.10)))
    elif k in('rock','stone'):
        col,d=(STONE.get(name[:2],col),None) if k=='stone' else (col,d); base=nat(col,.42 if k=='rock' else 1.,.72 if k=='rock' else 1.) if not vertex else base; q=g.noise(1.6,12,.62,None,.4); c=g.mix(base,tuple(v*.50 for v in rgb(nat(d or col,.45 if k=='rock' else .9,.60 if k=='rock' else .85))) if not vertex else (.25,.25,.28),g.map(q,.34,.74,0,.85)); c=g.mix(c,tuple(min(1,v*1.35+.04) for v in rgb(nat(col,.25,.75))) if not vertex else (.8,.8,.82),g.map(g.noise(7.,8,.7),.58,.76,0,.55))
        cr=g.map(g.voro(1.1,'DISTANCE_TO_EDGE'),0.,.035,1.,0.); c=g.mix(c,(.10,.09,.085),g.math('MULTIPLY',cr,.35 if k=='rock' else .0))
        if k=='rock': c=g.mix(c,g.mix(GR['grass'][0],GR['grass'][1],g.noise(3.,6)),g.math('MULTIPLY',g.map(g.up(),.55,.85),g.map(g.noise(1.2,6),.42,.60)) if not vertex else 0.)
        g.set(col=c,rough=g.map(g.noise(3.,6),.3,.7,.62,.92),spec=.3,nor=g.bump(g.noise(26.,10,.75),.45,.03,g.bump(q,.8,.16)))
    elif k in('wood','floor'):
        a,b=nat(col,.80 if k=='wood' else 1.1,.86 if k=='wood' else .80),nat(d or '5c3a1c',.80,.75 if k=='wood' else .62); R=g.random(); v=g.n('Combine'+'XYZ'); g.link(R,v.inputs[0]); g.link(R,v.inputs[1]); g.link(R,v.inputs[2]); add=g.n('VectorMath',operation='MULTIPLY_ADD'); g.link(v.outputs[0],add.inputs[0]); add.inputs[1].default_value=(37.,19.,53.); g.link(g.pos,add.inputs[2]); st=(1.1,9.,9.); q=g.noise(1.5,10,.62,st,.9,add.outputs[0]); r=g.noise(5.,6,.7,(1.2,16.,16.),0,add.outputs[0]); c=g.mix(a,b,g.map(q,.36,.66)); c=g.mix(c,tuple(v*.45 for v in rgb(b)),g.map(r,.56,.78,0,.75)); c=g.mix(c,g.mix(c,(.5,.5,.5),1.,'MULTIPLY'),g.map(R,0,1,0,.35)); g.set(col=c,rough=g.map(q,.3,.7,.38,.62) if k=='wood' else g.map(q,.3,.7,.26,.46),spec=.35,coat=.15 if k=='wood' else .10,crough=.20,nor=g.bump(r,.25,.015,g.bump(q,.30,.03)))
    elif k=='wall':
        P=PLAST; h=colorsys.rgb_to_hsv(*rgb(col)); a=P[int(h[0]*97+h[2]*31)%len(P)] if name.startswith(('hs','ct','clt','nw')) else nat(col,.55,.88); q=g.noise(.9,9,.62); c=g.mix(a,tuple(v*.70 for v in rgb(a)),g.map(q,.38,.70)); c=g.mix(c,(.30,.24,.19),g.map(g.noise(3.,10,.7,(1.6,1.6,.35)),.56,.80,0,.55)); g.set(col=c,rough=.93,spec=.15,nor=g.bump(g.noise(12.,10,.7),.35,.04,g.bump(q,.3,.08)))
    elif k=='tile': c=g.mix(nat(col,.75,.62),tuple(v*.45 for v in rgb(nat(col,.75,.62))),g.map(g.noise(1.3,12,.68,None,1.6),.40,.66)); c=g.mix(c,(.86,.82,.76),g.map(g.math('ABSOLUTE',g.math('SUBTRACT',g.noise(.9,9,.6,None,2.4),.5)),0.,.02,.8,0.)); g.set(col=c,rough=g.map(g.noise(4.,6),.3,.7,.06,.20),spec=.5,coat=.5,crough=.04)
    elif k=='cloth': a=nat(col,.85,.80); w=g.noise(60.,3,.5); c=g.mix(a,tuple(v*.55 for v in rgb(a)),g.map(g.noise(2.,6),.40,.72,0,.55)); c=g.mix(c,tuple(min(1,v*1.25+.03) for v in rgb(a)),g.map(w,.5,.7,0,.35)); g.set(col=c,rough=.92,spec=.12,sheen=.5,nor=g.bump(w,.35,.012,g.bump(g.noise(3.2,5),.35,.06)))
    elif k=='metal': a=nat(col,.80,.90,.95); c=g.mix(a,tuple(v*.5 for v in rgb(a)),g.map(g.noise(3.5,8,.65),.50,.78,0,.6)); g.set(col=c,rough=g.map(g.noise(6.,8,.65),.3,.7,max(.16,rough*.8),min(.7,rough+.25)),metal=1.,nor=g.bump(g.noise(14.,6),.08,.01))
    elif k=='shiny': g.set(col=nat(col,.88,.85),rough=g.map(g.noise(5.,6),.3,.7,.12,.25),coat=.7,crough=.06,nor=g.bump(g.noise(2.,3),.05,.02))
    elif k=='glow': g.set(col=nat(col,.8,.8),rough=.5,emit=emit or col,power=power*1.6)
    elif k=='glass':
        if emit and name!='pane': g.set(col=nat(col),rough=.12,emit=emit,power=power,coat=.6)
        else: g.set(col=(.05,.07,.09),rough=.05,spec=.8,coat=1.,crough=.03,emit='9cc4e0',power=.10)
    elif k=='cloud': g.set(col=(.92,.93,.95),rough=1.,spec=0)
    else:                                                                    # paint, plaster, glaze: a little uneven, worn and dusty
        q=g.noise(1.1,8,.6); c=base if vertex else g.mix(base,nat(d,.72,.80) if noise else tuple(v*.70 for v in rgb(base)),g.map(q,.40,.75,0,.75 if noise else .55)); c=g.mix(c,(.32,.28,.23),g.map(g.noise(4.5,9,.68),.60,.82,0,.30)); g.set(col=c,rough=g.map(g.noise(5.,6),.3,.7,max(.18,rough*.85),min(.95,rough*1.15+.08)),spec=min(.5,spec),coat=coat*.6,nor=g.bump(g.noise(22.,8,.7),.22,.015,g.bump(q,.20,.05)))
    if grad and k in('paint','rock','stone'): 
        s=g.n('SeparateXYZ'); g.link(g.pos,s.inputs[0]); i=g.I['Base Color']; f=i.links[0].from_socket; g.link(g.mix(f,tuple(v*.6 for v in nat(grad[0],.6,.7)),g.map(s.outputs[2],grad[2],grad[1],0,.7)),i)
    if alpha<1: g.I['Alpha'].default_value=alpha
    MATS[name,]=g.m; return g.m
put(mat=rmat)
# ------------------------------------------------------------------ things by the thousand: points with a turn and a size, one shape on each
def many(shape,P,R,S,name='many'):
    """shape: an object (it may lie anywhere, unseen), P: places in our axes, R: turns (x, y, z in Blender's axes), S: sizes"""
    P=np.asarray(P,float); me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).astype(np.float32).ravel()); a=me.attributes.new('turn','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(R,np.float32).ravel()); a=me.attributes.new('size','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(S,np.float32).ravel()); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    t=bpy.data.node_groups.get('gn_'+shape.name)
    if not t:
        t=bpy.data.node_groups.new('gn_'+shape.name,'GeometryNodeTree'); t.interface.new_socket('g',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('g',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=t.nodes; L=t.links; i=N.new('NodeGroupInput'); e=N.new('NodeGroupOutput'); q=N.new('GeometryNodeInstanceOnPoints'); s=N.new('GeometryNodeObjectInfo'); s.inputs['Object'].default_value=shape; s.inputs['As Instance'].default_value=True
        A=N.new('GeometryNodeInputNamedAttribute'); A.data_type='FLOAT_VECTOR'; A.inputs[0].default_value='turn'; Z=N.new('GeometryNodeInputNamedAttribute'); Z.data_type='FLOAT'; Z.inputs[0].default_value='size'; p=N.new('GeometryNodeMeshToPoints'); L.new(i.outputs[0],p.inputs[0]); L.new(p.outputs[0],q.inputs['Points']); L.new(s.outputs['Geometry'],q.inputs['Instance']); L.new(A.outputs[0],q.inputs['Rotation']); L.new(Z.outputs[0],q.inputs['Scale']); L.new(q.outputs[0],e.inputs[0])
    o.modifiers.new('g','NODES').node_group=t; return o
def hidden(o): 
    """a shape that is only ever seen through its copies"""
    c=bpy.data.collections.get('shapes') or bpy.data.collections.new('shapes'); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); return o
def leafmat(name,a,b,thru=.45,rough=.45):
    if (name,) in MATS: return MATS[name,]
    g=G(name); R=g.random(); c=g.mix(a,b,R); c=g.mix(c,tuple(v*.6 for v in rgb(b)),g.map(g.noise(1.4,5),.40,.70,0,.8)); g.set(col=c,rough=rough,spec=.35); t=g.n('BsdfTranslucent'); q=g.mix(c,(.75,.85,.25),.35); g.link(q,t.inputs[0]); x=g.n('MixShader'); x.inputs[0].default_value=thru; g.link(g.b.outputs[0],x.inputs[1]); g.link(t.outputs[0],x.inputs[2]); g.link(x.outputs[0],g.N['Material Output'].inputs[0]); MATS[name,]=g.m; return g.m
def leafshape(V,F,x,y,z,yaw,pitch,roll,l,w,fold=.25,seg=3):
    """one bent leaf, its stem at x y z"""
    o=len(V); T=np.array(Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(pitch,3,'X')@Matrix.Rotation(roll,3,'Z')); W=[0,.75,1.,.62,0] if seg==4 else [0,.95,.80,0]; n=len(W)
    for i,k in enumerate(W):
        t=i/(n-1); 
        for s in((-1,0,1) if 0<i<n-1 else (0,)): p=T@np.array([s*w*k*.5,t*l,-abs(s)*k*w*fold*.0+.30*l*t*t+abs(s)*w*fold*k]); V.append((x+p[0],y+p[1],z+p[2]))
    idx=[[o]]+[[o+1+(i-1)*3+j for j in range(3)] for i in range(1,n-1)]+[[o+1+(n-2)*3]]
    for a,b in zip(idx[:-1],idx[1:]):
        if len(a)==1: F+= [(a[0],b[1],b[0]),(a[0],b[2],b[1])]
        elif len(b)==1: F+=[(a[0],a[1],b[0]),(a[1],a[2],b[0])]
        else: F+=[(a[0],a[1],b[1],b[0]),(a[1],a[2],b[2],b[1])]
def twig(kind,m,seed=1):
    key=('twig',kind,m.name,seed)
    if key in SHAPES: return SHAPES[key]
    r=R_(seed*31+7); V=[];F=[]
    if kind=='leaf': [leafshape(V,F,r.gauss(0,.10),r.uniform(-.12,.16),r.gauss(0,.10),r.uniform(0,6.28),r.uniform(.3,1.7),r.uniform(-.6,.6),r.uniform(.12,.19),r.uniform(.075,.11)) for _ in range(26)]
    elif kind=='needle':
        for i in range(110): t=r.random(); a=r.uniform(0,6.28); leafshape(V,F,0,.02*math.sin(t*3),t*.62,a if 0 else math.sin(a)*.95,1.05+.45*math.cos(a),0,r.uniform(.09,.13)*(1.15-.5*t),.012,0)
    elif kind=='grass':
        for i in range(16): a=r.uniform(0,6.28); q=r.uniform(0,.11); leafshape(V,F,q*math.sin(a),-.01,q*math.cos(a),r.uniform(0,6.28),r.uniform(-.05,.45),0,r.uniform(.14,.34),r.uniform(.010,.018),.15,4)
    elif kind=='clover': [leafshape(V,F,r.gauss(0,.07),.02+r.uniform(0,.05),r.gauss(0,.07),r.uniform(0,6.28),r.uniform(1.1,1.5),0,.05,.045) for _ in range(20)]
    o=hidden(obj('twig_'+kind,V,F,m)); o.location=(0,0,-500); SHAPES[key]=o; return o
def scatter(m,kind,P,rnd,size,seeds=3,lean=.0,face=None):
    """P: places, face: which way each twig looks (vectors in our axes) or none: upright with any turn"""
    P=np.asarray(P,float); n=len(P); k=rnd.randint(0,seeds,n) if hasattr(rnd,'randint') else 0
    if face is None: R=np.stack([rnd.normal(0,lean,n),rnd.normal(0,lean,n),rnd.uniform(0,6.283,n)],1)
    else: f=np.asarray(face,float); f=f/np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-6); el=np.arccos(np.clip(f[:,1],-1,1)); az=np.arctan2(f[:,0],-(-f[:,2])); R=np.stack([el*0+el,0*el,az],1)
    S=size*rnd.uniform(.75,1.25,n); return [many(twig(kind,m,j+1),P[k==j],R[k==j],S[k==j]) for j in range(seeds) if (k==j).any()]
RS=np.random.RandomState
LAY=['near']; DENS=[1.]
def leafm(c,d,snowy=0):
    h=colorsys.rgb_to_hsv(*rgb(c))[0]
    if .20<h<.48: a,b=(.420,.560,.160),(.215,.370,.085); j=(h-.33)*1.2; a,b=tuple(np.clip(np.array(a)*(1+np.array([-j*2,0,j*2])),0,1)),b
    else: a,b=nat(c,.80,.90),nat(d,.90,.70)
    return leafmat(f'leaf{c}{d}',a,b)
def shell(L,rnd,per=52.,back=-.55,squash=1.):
    """places on lumps [(x,y,z,r)], and which way is out; none inside another lump"""
    P=[];D=[]; Q=np.array([q[:4] for q in L],float)
    for i,(x,y,z,q) in enumerate(Q):
        n=max(6,int(per*12.57*q*q)); u=rnd.uniform(-1,1,n); a=rnd.uniform(0,6.283,n); h=np.sqrt(1-u*u); d=np.stack([h*np.sin(a),u,h*np.cos(a)],1); d=d[d[:,2]>back]; w=1+.24*np.sin(d[:,0]*6+i*2)*np.sin(d[:,1]*5+i)*np.cos(d[:,2]*4+i)+.13*np.sin(d[:,0]*13+i*3)*np.sin(d[:,1]*12+i); p=np.array([x,y,z])+d*(q*w*rnd.uniform(.80,1.06,len(d)))[:,None]; ok=np.ones(len(p),bool)
        for j,(X,Y,Z,R) in enumerate(Q):
            if j!=i: ok&=((p-np.array([X,Y,Z]))**2).sum(1)>(R*.84)**2
        P.append(p[ok]); D.append(d[ok])
    return np.concatenate(P),np.concatenate(D)
def leaves(L,m,n=260,size=.17,seed=1,p=(0,0,0),light=None):
    rnd=RS(seed+11); P,D=shell(L,rnd); D=D+rnd.normal(0,.45,D.shape)+np.array([0,.25,0]); k=G_dark(); [ball((x+p[0],y+p[1],z+p[2]),(q*.62,q*.60,q*.62),k,20) for x,y,z,q in L]; return scatter(m,'leaf',P+np.array(p),rnd,size/.17,3,face=D)
def G_dark(): 
    if ('dark',) not in MATS: g=G('dark'); g.set(col=(.07,.11,.045),rough=1.,spec=0); MATS['dark',]=g.m
    return MATS['dark',]
def branchy(b,x,y,z,s,tips): 
    for i,(a,c,e,q) in enumerate(tips): tube([(x,y+(1.1+.1*i)*s,z),(x+a*.35*s,y+(1.4+c)*.5*s,z+e*.35*s),(x+a*s,y+c*s,z+e*s)],[.15*s,.09*s,.035*s],b,12)
def puff(x,y,z,s=1.,c='58c844',d='1f8a3c',seed=1,trunk=1,tall=0):
    r=R_(seed); L=[(a*r.uniform(.9,1.1),b_,e,q*r.uniform(.94,1.08)) for a,b_,e,q in((0,2.6+tall,0,1.05),(-.85,2.1+tall*.6,.15,.78),(.88,2.15+tall*.6,.1,.80),(.05,1.95+tall*.5,.5,.80),(-.4,2.75+tall,.35,.62),(.5,2.95+tall,.1,.66),(.1,3.35+tall,0,.55),(-1.15,2.45+tall*.5,-.1,.42),(1.2,2.6+tall*.5,.0,.40))]
    key=('puff',c,d,seed%5)
    if key not in SHAPES:
        a0=set(bpy.context.scene.collection.objects); b=mat('bark'); lathe([(.32,-.5),(.20,.2),(.15,1.1),(.12,1.8)],b,n=14); branchy(b,0,0,0,1.,L[1:5]); leaves(L,leafm(c,d),seed=seed,size=.20); bpy.context.view_layer.update(); SHAPES[key]=[o for o in bpy.context.scene.collection.objects if o not in a0]; [o.__setattr__('matrix_world',Matrix.Translation((0,0,-900))@o.matrix_world) for o in SHAPES[key]]
    T=Matrix.Translation(B((x,y,z)))@Matrix.Rotation(r.uniform(-.7,.7) if 1 else 0,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation((0,0,900))
    for o in SHAPES[key]: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=T@o.matrix_world
def cypress(x,y,z,s=1.,c='2c9c58',d='0f6040'):
    key='cyp'
    if key not in SHAPES:
        a0=set(bpy.context.scene.collection.objects); rnd=RS(5); n=1500; t=rnd.uniform(0,1,n)**.8; a=rnd.uniform(0,6.283,n); R0=np.interp(t,[0,.12,.3,.6,.85,1],[.30,.50,.56,.42,.20,.02])*(1+.10*np.sin(a*5+t*9)); P=np.stack([R0*np.sin(a),.15+t*4.4,R0*np.cos(a)],1); D=np.stack([np.sin(a)*.55,np.full(n,1.),np.cos(a)*.55],1)+rnd.normal(0,.2,(n,3)); k=G_dark(); lathe([(.02,.2),(.36,.5),(.44,1.2),(.38,2.2),(.20,3.4),(.05,4.2)],k,n=16); scatter(leafmat('cypl',(.19,.31,.12),(.09,.18,.07),.2,.6),'needle',P,rnd,.55,2,face=D); bpy.context.view_layer.update(); SHAPES[key]=[o for o in bpy.context.scene.collection.objects if o not in a0]; [o.__setattr__('matrix_world',Matrix.Translation((0,0,-900))@o.matrix_world) for o in SHAPES[key]]
    for o in SHAPES[key]: q=o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_world=Matrix.Translation(B((x,y,z)))@Matrix.Rotation(x*3,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation((0,0,900))@o.matrix_world
def needlemat(sn):
    n=f'needle{sn}'
    if (n,) in MATS: return MATS[n,]
    g=G(n); R=g.random(); c=g.mix((.170,.290,.140),(.085,.165,.095),R)
    if sn: pz=g.n('SeparateXYZ'); g.link(g.pos,pz.inputs[0]); f=g.map(g.noise(1.5,3,.45,(1.,1.,2.6)),.50-.10*sn,.60-.10*sn); c=g.mix(c,(.93,.95,.98),f)
    g.set(col=c,rough=.6,spec=.3); MATS[n,]=g.m; return g.m
def fir(sn=1,seed=1,full=1.):
    """a real fir: rings of drooping boughs with needles, snow lying on them"""
    b=mat('bark'); lathe([(.24,-.2),(.16,.4),(.10,2.),(.03,4.0)],b,n=14); rnd=RS(seed); P=[];D=[];S=[]
    for k in range(30):
        t=k/29; y=.55+3.55*t; R0=1.35*(1-t)**.85+.06; n=int(11-5*t)
        for i in range(n):
            a=(i+rnd.uniform(-.3,.3)+k*.5)*6.283/n; q=R0*rnd.uniform(.82,1.10); d=np.array([math.sin(a),0,math.cos(a)]); m=max(2,int(q/.17))
            for j in range(m):
                e=(j+.6)/m; c=np.array([0,y,0])+d*q*e+np.array([0,-.42*q*e+.16*q*e*e,0]); side=np.array([d[2],0,-d[0]])
                for sg in((-1,1,0) if j==m-1 else (-1,1)): P.append(c); D.append(d*(.85 if sg else 1.)+side*sg*.75+np.array([0,-.32,0])+rnd.normal(0,.10,3)); S.append((.42+.38*(1-e))*(.60+.40*(1-t)))
    P,D,S=np.array(P),np.array(D),np.array(S); m=needlemat(sn); f=D/np.linalg.norm(D,axis=1,keepdims=True); R=np.stack([np.arccos(np.clip(f[:,1],-1,1)),0*S,np.arctan2(f[:,0],f[:,2])],1); k=rnd.randint(0,2,len(P)); [many(twig('needle',m,j+1),P[k==j],R[k==j],S[k==j]) for j in range(2)]
TH.pine_=TH.ALL['pine']
@thing
def pine(sn=1,c='',d=''): fir(sn)
def cone(x,y,z,s=1.,sn=1,c='2f9a78',d='145c50'): TH.ALL['pine']((x,y,z),(x*77)%360,s*.98,sn=sn)
def petalmat(c): return leafmat('petal'+c,nat(c,.92,.97,.97),nat(c,.98,.80),.35,.5)
def flower_(p,s,c,m='ffe060',n=5,pitch=70):
    """broad, round petals that overlap, bent like a shallow cup; it looks at us and a little up"""
    V=[];F=[]; r=R_(int(p[0]*97+p[1]*31)%1000); n=r.choice((5,6)); s*=1.35; t=math.radians(r.uniform(28,52)); t0=r.uniform(0,1.2); R0=s*1.18; ct,st_=math.cos(t),math.sin(t); low=pitch!=70; y0=p[1]+(R0*ct+.16 if low else .03); z0=p[2]+(0 if low else .16)
    at=lambda x,y,z:(p[0]+x,y0+y*ct+z*st_,z0-y*st_+z*ct)
    if low: tube([(p[0],p[1]-.2,z0-.02),(p[0],y0,z0-.02)],.022,mat('leafst','4c9c34',.6))
    for i in range(n):
        a=t0+i*6.283/n+r.uniform(-.06,.06); o=len(V); w=s*(.62 if n==5 else .54)*r.uniform(.95,1.05); up=(i%2)*.05*s
        for t_,q in((0,.30),(.22,.72),(.48,1.),(.72,.96),(.90,.66),(1.,.22)):
            R=R0*(.10+.90*t_); z=up+s*(.05+.34*t_-.20*t_*t_)
            for k in(-1,-.5,0,.5,1): x=k*w*q; y=R-(.10*s*(t_>.95)*(k==0)); V.append(at(x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a),z+.10*s*k*k*q))
        F+=[(o+j*5+k,o+j*5+k+1,o+j*5+k+6,o+j*5+k+5) for j in range(5) for k in range(4)]
    obj('fl',V,F,petalmat(c)); q=at(0,0,.12*s); ball(q,(s*.30,s*.30,s*.22),mat('stam'+m,m,.9,bump=(9,.5)),12)
def flameimg():
    """tongues of fire, painted: white hot inside, orange and red outside"""
    if 'flame' in bpy.data.images: return bpy.data.images['flame']
    w,h=256,384; u,v=np.meshgrid(np.linspace(-1,1,w),np.linspace(0,1,h)); nz=lambda a,b,k:kit.noise(np.stack([u*a+k,v*b,u*0+k*3.1],-1))-.5
    x=u+(nz(1.6,2.6,3.)*1.0+nz(4.,6.,7.)*.35)*v; H=.60+.36*np.exp(-(x*2.6)**2)+(kit.noise(np.stack([x*3.4+9,v*.6,x*0],-1))-.5)*.75; e=np.clip(v/np.maximum(H,.12),0,1.2); wd=.80*(np.clip(e+.03,0,1)**.30)*np.clip(1-e,0,1)**.62+1e-3; d=np.clip(1-np.abs(x)/wd,0,1)*(e<1)
    st=np.clip(d*2.3,0,1); st=st*st*(3-2*st); k=np.clip(d*1.35*(1.12-.75*e),0,1)[...,None]; C=np.array([(.80,.13,.02),(1.,.42,.04),(1.,.74,.16),(1.,.94,.58),(1.,.98,.86)]); f=k*4; a_=np.clip(f.astype(int),0,3)[...,0]; c=C[a_]*(1-(f-a_[...,None]))+C[a_+1]*(f-a_[...,None]); a=st*(.55+.45*np.clip(d*3,0,1))*np.clip(v*14,0,1)
    im=bpy.data.images.new('flame',w,h,alpha=True); im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([c,a[...,None]],-1).astype(np.float32).ravel()); im.pack(); return im
def fire(p,s=1.):
    x,y,z=p; k=('glow_fire',)
    if k not in MATS:
        m=bpy.data.materials.new('glow_fire'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; o=N['Material Output']; t=N.new('ShaderNodeTexImage'); t.image=flameimg(); t.extension='CLIP'; e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=2**-EXPO[0]*1.25; L.new(t.outputs[0],e.inputs[0]); q=N.new('ShaderNodeBsdfTransparent'); X=N.new('ShaderNodeMixShader'); L.new(t.outputs[1],X.inputs[0]); L.new(q.outputs[0],X.inputs[1]); L.new(e.outputs[0],X.inputs[2]); L.new(X.outputs[0],o.inputs[0]); MATS[k]=m
    for a,d,q in((0,.30,1.),): 
        w,h=.80*s*q,2.05*s*q; o=obj('fire',[(x+a-w,y-.10*s,z+d*s),(x+a+w,y-.10*s,z+d*s),(x+a+w,y+h,z+d*s),(x+a-w,y+h,z+d*s)],[(0,1,2,3)],MATS[k],False); u=o.data.uv_layers.new(name='u'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1])
def grassmat():
    if ('gblade',) in MATS: return MATS['gblade',]
    m=leafmat('gblade',(.470,.600,.160),(.270,.440,.085),.5,.4); return m
def meadow(P,rnd,size=1.,dens=1.):
    """blades of grass, clover and little flowers at these places"""
    n=len(P); k=rnd.uniform(0,1,n); scatter(grassmat(),'grass',P[k<.86],rnd,size,3,lean=.16); scatter(leafmat('clover',(.33,.52,.16),(.19,.36,.09),.3),'clover',P[k>=.86],rnd,size*1.1,2,lean=.1)
def ground(m,W,z0,z1,f=None,n=220,k=60):
    o=SC_ground(m,W,z0,z1,f,n if cls(m.name)!='water' else 60,k); c=cls(m.name)
    if c=='grass':
        rnd=RS(int(W)+7); l=LAY[0]; zf={'near':(z0,z1),'mid':(max(z0,-20),14),'far':(max(z0,-30),6)}[l]; per={'near':75,'mid':26,'far':7}[l]*DENS[0]; A=(W+6)*(zf[1]-zf[0]); N_=int(A*per); X=rnd.uniform(-W/2-3,W/2+4,N_); Z=rnd.uniform(zf[0],zf[1],N_); Y=np.array([f(a,b) if f else 0 for a,b in zip(X,Z)]); meadow(np.stack([X,Y,Z],1),rnd,{'near':1.,'mid':1.35,'far':2.2}[l])
    return o
SC_ground=SC.ground
def dome(x,z,rx,h,m,rz=None,y=0):
    rz=rz or rx*.55; o=ball((x,y,z),(rx,h,rz),m,96)
    if cls(m.name)=='grass':
        l=LAY[0]; rnd=RS(int(abs(x)*7+h*13)); N_=int({'near':75,'mid':30,'far':8}[l]*DENS[0]*rx*(h+rz)*3.0); u=rnd.uniform(-1,1,N_*2); a=rnd.uniform(-1.9,1.9,N_*2); q=np.sqrt(1-u*u)*0+1; el=np.arcsin(rnd.uniform(0,1,N_*2)); d=np.stack([np.cos(el)*np.sin(a),np.sin(el),np.cos(el)*np.cos(a)],1); P=np.array([x,y,z])+d*np.array([rx,h,rz]); meadow(P,rnd,{'near':1.,'mid':1.35,'far':2.2}[l])
    return o
# ------------------------------------------------------------------ land: heights that go on at both sides, woods on them, air before them
import kit
def pnoise(x,z,W,f,s=0):
    """smooth noise, 0..1, the same again after W units of x; f: waves per unit"""
    n=max(1,round(W*f)); x=np.asarray(x,float)/W*n; z=np.asarray(z,float)*f; i,j=np.floor(x).astype(np.int64),np.floor(z).astype(np.int64); a,b=x-i,z-j; a=a*a*a*(a*(a*6-15)+10); b=b*b*b*(b*(b*6-15)+10); h=lambda p,q:kit.hash2(p%n+1000,q+1000,s); return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
def fbm(x,z,W,f,o=5,g=.5,s=0): return sum(g**k*pnoise(x,z,W,f*2**k,s+k) for k in range(o))/sum(g**k for k in range(o))
def ridge(x,z,W,f,o=6,s=0):
    t=0; w=1.; n=0
    for k in range(o): v=1-abs(2*pnoise(x,z,W,f*2**k,s+k)-1); v=v*v*w; t=t+v*.5**k; n+=.5**k; w=np.clip(v*1.6,0,1)
    return t/n
class Land:
    """rows: how high it is at (x, z): a function of arrays"""
    def __init__(s,W,z0,z1,f,m,n=500,k=260,col=None,pad=8):
        s.f=f; X=np.linspace(-W/2-pad,W/2+pad,n+1); Z=np.linspace(z0,z1,k+1); x,z=np.meshgrid(X,Z); y=f(x,z); V=np.stack([x,y,z],-1).reshape(-1,3); i=np.arange((n+1)*(k+1)).reshape(k+1,n+1); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        me=bpy.data.meshes.new('plane_land'); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.stack([V[:,0],-V[:,2],V[:,1]],1).astype(np.float32).ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True)
        if col is not None:
            e=.05; sl=np.hypot((f(x+e,z)-f(x-e,z))/(2*e),(f(x,z+e)-f(x,z-e))/(2*e)); c=col(x,y,z,sl); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([c,np.ones(c.shape[:2]+(1,))],-1).astype(np.float32).ravel())
        o=bpy.data.objects.new('plane_land',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); s.o=o
    def __call__(s,x,z): return float(s.f(np.array([x]),np.array([z]))[0])
def lin3(c): return np.array(lin(c))
def landmat(name,rough=.92,scale=6.,strength=.6):
    """colour from the corners, finer spots and bumps over it"""
    if (name,) in MATS: return MATS[name,]
    g=G(name); v=g.n('VertexColor',layer_name='Col').outputs[0]; q=g.noise(scale*.35,9,.65); c=g.mix(v,g.mix(v,(.45,.45,.45),1.,'MULTIPLY'),g.map(q,.42,.68,0,.85)); g.set(col=c,rough=rough,spec=.15,nor=g.bump(g.noise(scale,10,.72),strength,.15)); MATS[name,]=g.m; return g.m
def treeshape(kind):
    """a far tree as one light mesh, to stand in thousands"""
    key=('ftree',kind)
    if key in SHAPES: return SHAPES[key]
    r=R_(len(kind)); V=[];F=[]
    if kind in('fir','snowfir'):
        for i in range(420): t=r.random(); a=r.uniform(0,6.283); q=(1-t)**.9*.46*r.uniform(.45,1.05); leafshape(V,F,q*math.sin(a),.12+t*2.0,q*math.cos(a),a,r.uniform(1.5,2.1),0,.26*(1.1-t*.6),.13,.1)
        m=needlemat(0 if kind=='fir' else 1)
    else:
        for i in range(620):
            k=r.randrange(5); c=((0,1.05,0,.48),(-.36,.82,.05,.34),(.38,.86,0,.34),(.05,.78,.25,.33),(.1,1.38,0,.30))[k]; u=r.uniform(-.8,1); a=r.uniform(0,6.283); h=math.sqrt(1-u*u); q=c[3]*r.uniform(.8,1.1); leafshape(V,F,c[0]+q*h*math.sin(a),c[1]+q*u,c[2]+q*h*math.cos(a),a+r.gauss(0,.5),r.uniform(.4,1.6),r.uniform(-.5,.5),.17,.13,.2)
        m=leafmat('fleaf'+kind,*{'oak':((.300,.430,.130),(.150,.270,.070)),'lime':((.420,.520,.150),(.240,.370,.080)),'red':((.62,.40,.14),(.44,.22,.08))}[kind],.3,.6)
    o=hidden(obj('ftree_'+kind,V,F,m)); o.location=(0,0,-500); SHAPES[key]=o; return o
def woods(L,W,n,z0,z1,size,kinds,seed=1,where=None):
    """trees by the thousand. where(x, y, z, slope): how likely one stands there"""
    rnd=RS(seed); X=rnd.uniform(-W/2-4,W/2+4,n); Z=rnd.uniform(z0,z1,n); Y=L.f(X,Z); e=.1; sl=np.hypot((L.f(X+e,Z)-L.f(X-e,Z))/(2*e),(L.f(X,Z+e)-L.f(X,Z-e))/(2*e)); ok=rnd.uniform(0,1,n)<(where(X,Y,Z,sl) if where else 1.); X,Y,Z=X[ok],Y[ok],Z[ok]; k=rnd.randint(0,len(kinds),len(X)); S=size*rnd.uniform(.65,1.25,len(X)); P=np.stack([X,Y-.05,Z],1); R=np.stack([0*X,0*X,rnd.uniform(0,6.283,len(X))],1); [many(treeshape(q),P[k==i],R[k==i],S[k==i],'plane_wood') for i,q in enumerate(kinds)]
def air(c,z0,z1,most,curve=1.):
    """the air between here and there. c: its colour as it shall look"""
    for m in list(MATS.values()):
        if m.name.startswith(('glow','sky')): continue
        N=m.node_tree.nodes; L=m.node_tree.links; o=N['Material Output']
        if not o.inputs[0].links: continue
        f=o.inputs[0].links[0].from_socket; e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(c),1); e.inputs[1].default_value=2**-EXPO[0]; g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); r=N.new('ShaderNodeMapRange'); L.new(s.outputs[1],r.inputs[0]); r.inputs[1].default_value=-z0; r.inputs[2].default_value=-z1; p=N.new('ShaderNodeMath'); p.operation='POWER'; L.new(r.outputs[0],p.inputs[0]); p.inputs[1].default_value=curve; k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(p.outputs[0],k.inputs[0]); k.inputs[1].default_value=most; x=N.new('ShaderNodeMixShader'); L.new(k.outputs[0],x.inputs[0]); L.new(f,x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
AIR={0:('fff0dc','203058'),4:('2a3240','182440'),1:('a9c8ea','18264a'),2:('e0a088','232a55'),3:('a8d0ee','1a2c50'),5:('b8d2f0','1c2c54')}
def haze(c,z0,z1,most):
    if T_[0]==4: return air(AIR[4][T_[1]],z0,z1*1.3,most*.75,1.)
    air(AIR[T_[0]][T_[1]] if T_[0] in AIR else c,z0,z1*1.1,most*.62,1.15)
def far(t,W,night):
    W_[0]=W
    if t==0: WO_far(t,W,night); return view_(night)
    if t==3: return far3(W,night)
    if t==4:
        far4(W,night)
        for o in bpy.context.scene.collection.objects:      # the end of the hall: only a little light falls there
            if o.type=='MESH' and len(o.data.materials) and o.data.materials[0].name.startswith('glow') and max(o.dimensions)>30:
                g=G('glow_end'); z=g.n('SeparateXYZ'); g.link(g.pos,z.inputs[0]); g.set(col=(0,0,0),spec=0,emit=g.mix((.10,.12,.17) if not night else (.05,.09,.20),(.52,.50,.46) if not night else (.22,.36,.66),g.map(z.outputs[2],-1,16)),power=.75); o.data.materials.clear(); o.data.materials.append(g.m)
        return
    if t==5: return far5(W,night)
    if t!=1: return WO_far(t,W,night)
    # green country: rolling hills with woods and fields, a chain of mountains behind them
    def f(x,z):
        d=np.clip((-z-6)/40,0,1); hills=2.2*fbm(x,z,W,.055,4,.45,3)*(1+2.2*d)+1.2*d*3; m=np.clip((-z-46)/22,0,1); m=m*m*(3-2*m); return -1.2+hills+m*(1.5+10.5*ridge(x,z,W,.050,7,14))
    def c(x,y,z,s):
        g=fbm(x,z,W,.5,4,.5,21)[...,None]; field=pnoise(x,z*1.3,W,.13,31)[...,None]; o=lin3((.36,.46,.17))*(1-g)+lin3((.25,.36,.10))*g; o=np.where((field>.62)&(z[...,None]>-44),lin3((.66,.60,.28)),o); o=np.where((field<.24)&(z[...,None]>-44),lin3((.44,.55,.20)),o); r=np.clip((s-.75)*3,0,1)[...,None]*(z[...,None]<-46); o=o*(1-r)+lin3((.45,.43,.42))*(.7+.6*g)*r; sn=np.clip((y-10.6+2.2*(g[...,0]-.5)*3)*1.4,0,1)*np.clip(1.9-s,0,1)*(z<-46); return o*(1-sn[...,None])+lin3((.92,.94,.97))*sn[...,None]
    L=Land(W,-92,14,f,landmat('land'),620,420,c); woods(L,W,15000,-60,-7,.95,('oak','lime','fir'),5,lambda x,y,z,s:np.clip((fbm(x,z,W,.11,3,.5,41)-.50)*9,.015,1)*(s<1.2)*np.clip((9.6-y)/3,0,1)); r=R_(5)
    for x,z,c_ in((-19,-17,'e05848'),(-9,-24,'c87848'),(3,-15,'4878b0'),(13.8,-22,'d86848'),(25,-16,'b89058')): T('cottage',(x,L(x,z)-.12,z),r.uniform(-30,30),.62,roof=c_)
    haze(0,-10,-88,1.18 if not night else 1.1)
WO_far=WO.far
def view_(night):
    """what stands before the windows: our own countryside, as a picture"""
    p=os.path.join(OUT[0],f'view{night}.png'); ok=os.path.exists(p); g=G('glow_view'); 
    if ok:
        im=g.n('TexImage'); im.image=bpy.data.images.load(p); im.extension='REPEAT'; q=g.n('VectorMath',operation='MULTIPLY_ADD'); s=g.n('SeparateXYZ'); g.link(g.pos,s.inputs[0]); c=g.n('CombineXYZ'); g.link(s.outputs[0],c.inputs[0]); g.link(s.outputs[2],c.inputs[1]); g.link(c.outputs[0],q.inputs[0]); q.inputs[1].default_value=(1/26.,1/13.,1); q.inputs[2].default_value=(.1,.12,0); g.link(q.outputs[0],im.inputs[0]); g.set(col=(0,0,0),spec=0,rough=1.,emit=im.outputs[0],power=2**-EXPO[0]*(1.0 if not night else 1.1))
    for o in list(bpy.context.scene.collection.objects):
        m=o.data.materials[0].name if o.type=='MESH' and len(o.data.materials) else ''
        if m.startswith('gl%d'%night): o.data.materials[0]=g.m
        elif m.startswith('vw') or (m.startswith('glow') and o.type=='MESH' and abs(o.matrix_world.translation.y)<.06): bpy.data.objects.remove(o)
def snowcol(line,W):
    def c(x,y,z,s):
        g=fbm(x,z,W,.5,5,.5,21); r=np.clip((s-1.15+(g-.5)*1.1)*3.2,0,1); r=np.maximum(r,np.clip((line-y+(g-.5)*3)*.8,0,1)*np.clip((s-.55)*2.5,0,1)); st=(.75+.5*fbm(x,y*2.2,W,.35,4,.55,51))[...,None]; return lin3((.90,.93,.97))*(1-r[...,None])+lin3((.36,.36,.40))*st*r[...,None]
    return c
def far5(W,night):
    def f(x,z):
        d=np.clip((-z-10)/30,0,1); m=np.clip((-z-40)/26,0,1); m=m*m*(3-2*m); return -1.+1.6*fbm(x,z,W,.05,4,.45,3)*(1+1.4*d)+1.2*d+m*(1.5+13.5*ridge(x,z,W,.050,7,23))
    L=Land(W,-96,30,f,landmat('snowl',.7,7.,.45),760,520,snowcol(4.,W)); L.o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.3
    woods(L,W,16000,-58,-12,1.0,('snowfir',),6,lambda x,y,z,s:np.clip((fbm(x,z,W,.10,3,.5,43)-.46)*9,.02,1)*(s<1.3)*np.clip((11-y)/3,0,1)); haze(0,-14,-92,1.15)
def far3(W,night):
    """the open sea with green, rocky islands and white sails"""
    s=mat('seaf','30b0f0'); ground(s,W,-90,60); r=R_(73)
    for i,(x,z,w,h) in enumerate(((-24,-50,9,9),(-12,-60,7.5,13),(14,-56,10,12),(27,-46,6.5,7),(3,-66,8,8.5))):
        n=150; X,Z=np.meshgrid(np.linspace(-1.35,1.35,n),np.linspace(-1.35,1.35,n)); q=np.hypot(X,Z)+(kit.noise(np.stack([X*1.6+i*9,Z*1.6,X*0],-1))-.5)*.5; e=np.clip((1.-q)*2.6,0,1); top=.62+.38*np.clip(1-q*q*.9,0,1); y=h*(e*e*(3-2*e))*top; y=y+(kit.noise(np.stack([X*7+i*9,Z*7,X*0],-1))-.5)*h*.10*e+(kit.noise(np.stack([X*17+i*9,Z*17,X*0],-1))-.5)*h*.05*e-.5
        gy,gx=np.gradient(y,2.7/n*w); sl=np.hypot(gx,gy); g_=kit.noise(np.stack([X*22,Z*22,X*0+i],-1)); gr=np.clip((1.35-sl)*2.2,0,1)*np.clip((y-.35)*1.6,0,1); st=(.70+.55*kit.noise(np.stack([X*5,y*3.2/w*6,Z*5],-1)))[...,None]; sand=np.clip((.75-y)*1.8,0,1)[...,None]; c=lin3((.60,.53,.44))*st*(1-gr[...,None])+(lin3((.30,.42,.13))*(1-g_[...,None])+lin3((.19,.31,.08))*g_[...,None])*gr[...,None]; c=c*(1-sand)+lin3((.86,.76,.56))*sand
        V=np.stack([x+X*w,y,z+Z*w*.8],-1).reshape(-1,3); I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); o=obj('isl_',[tuple(v) for v in V],[tuple(v) for v in F],landmat('isle',.9,3.,.7)); a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([c,np.ones((n,n,1))],-1).astype(np.float32).ravel())
        rnd=RS(i); k=rnd.randint(8,n-8,(900,2)); ok=(gr[k[:,0],k[:,1]]>.6)&(rnd.uniform(0,1,900)<.55); k=k[ok]; P=np.stack([x+X[k[:,0],k[:,1]]*w,y[k[:,0],k[:,1]]-.05,z+Z[k[:,0],k[:,1]]*w*.8],1); R=np.stack([0*P[:,0],0*P[:,0],rnd.uniform(0,6.28,len(P))],1); [many(treeshape(q),P[j::3],R[j::3],rnd.uniform(.5,1.05,len(P[j::3]))) for j,q in enumerate(('oak','lime','oak'))]
    for x,z,s_,a,c in((-20,-30,1.0,20,'e05848'),(-8,-24,1.2,-15,'e8a038'),(10,-32,.95,30,'4890d0'),(20,-26,1.1,10,'e05848'),(1,-46,.8,160,'40a070')): boat((x,-.35,z),a,s_,st=c)
    haze(0,-16,-84,1.05)
def far4(W,night):
    """a vaulted hall: round pillars, arches of wedge stones, brickwork above them, row behind row into the mist"""
    c='7068d0' if not night else '5468c8'; m=[mat(f'ca{i}',tuple(v*q for v in rgb(c)),.85,noise=(tuple(v*q*.7 for v in rgb(c)),1.1,.6,3),bump=(3,.3)) for i,q in enumerate((.80,.92,1.06))]; r=R_(44)
    dark=G('camort'); dark.set(col=(.085,.072,.062),rough=.95,spec=.1); MATS['camort',]=dark.m; dark=dark.m; Y=8.86; top=19.5
    for k,z in enumerate((-34,-24,-14,-5)):
        n=5 if k<3 else 4; w=W/n; off=(k%2)*w/2+(w/2 if k==3 else 0); Ro=w/2-.03; Ri=Ro-(.95 if k<3 else 1.1); C=[-W/2+i*w+off+w/2 for i in range(-2,n+2)]
        for cx in C[2:-2]:                                                   # once round only: wrap() repeats them on both sides
            lathe([(1.15,0),(1.15,.7),(.85,1.0),(.80,1.3),(.80,8.2),(.95,8.5),(1.25,8.9),(1.25,9.4)],m[1],(cx-w/2,-.5,z),24)
            N=13
            for j in range(N):
                a,b=math.pi*j/N+.012,math.pi*(j+1)/N-.012; A=np.linspace(a,b,4); e=.16 if j==N//2 else 0.; P=[(cx+Ri*math.cos(q),Y+Ri*math.sin(q)) for q in A[::-1]]; O=[(cx+(Ro+e)*math.cos(q),Y+(Ro+e)*math.sin(q)) for q in A]
                slab(O+P,1.7+2*e,m[int(r.integers(3)) if hasattr(r,'integers') else r.randint(0,2)],z,.05)
            Rm=(Ri+Ro)/2; X=np.linspace(-w/2,w/2,41); H=np.where(np.abs(X)<Rm,np.sqrt(np.maximum(Rm*Rm-X*X,0)),0.); V=[];F=[]
            for i,(x,h) in enumerate(zip(X,H)): V+=[(cx+x,Y+h-.1,z+.42),(cx+x,top,z+.42)]; i<40 and F.append((2*i,2*i+2,2*i+3,2*i+1))
            obj('spandrel',V,F,dark,False)
        bh,bw=(.62,1.5); Z=int((top-Y)/bh)+1; cols=int(round(W/bw)); bw=W/cols
        for j in range(Z):
            for i in range(cols):
                x=-W/2+(i+.5*(j%2))*bw; y=Y+(j+.5)*bh; near=min(math.hypot(max(abs(x-cx)-bw/2,0),max(y-Y-bh/2,0)) for cx in C)
                L=[(x,bw)] if near>=Ri+.12 else [(x+(q-1.5)*bw/4,bw/4) for q in range(4)]
                for x,b_ in L:
                    if len(L)>1 and min(math.hypot(max(abs(x-cx)-b_/2,0),max(y-Y-bh/2,0)) for cx in C)<Ri+.05: continue
                    box((x,y,z+.12),(b_-(.05 if len(L)<2 else 0),bh-.05,1.0+r.uniform(-.05,.05)),m[(i*7+j*3+(i*j)%5)%3],.06)
    ground(mat('cf','8078d8',.35,.5,noise=('5850b0',.8,.6,3),coat=.3),W,-44,10); box((0,9,-44),(W+20,30,.2),glow('a8c0ff' if not night else '7cc0ff',.9),0).name='plane'
    for x,z in((-15,-9),(4,-9),(-6,-19),(14,-19),(-13,-29),(8,-29)): lamp0((x,5.5,z),'ffb060' if not night else '70a0ff',1500,.5)
    haze('8898f8' if not night else '5890f0',-3,-42,.86)
def hall_(W):
    """the Rat King's hall: cut stone, a round window of leaded glass, velvet, gold, candles on polished marble. What the game shows lies between x -8 and 8"""
    r=R_(3); g=G('gild'); d_=g.map(g.noise(5.,8,.65),.52,.80,0,.55); g.set(col=g.mix((.95,.66,.24),(.42,.24,.07),d_),rough=g.map(g.noise(9.,6),.3,.7,.20,.42),metal=1.,nor=g.bump(g.noise(22.,5),.10,.01)); gold=MATS['gild',]=g.m
    mo=G('hmort'); mo.set(col=(.055,.045,.050),rough=1.,spec=.05); mo=MATS['hmort',]=mo.m; stones=[]
    for k,(a,b) in enumerate((((.36,.31,.33),(.20,.165,.18)),((.30,.255,.285),(.155,.125,.15)),((.41,.35,.35),(.24,.19,.19)))):
        q=G(f'hst{k}'); n=q.noise(1.7,12,.62,None,.5); c=q.mix(a,b,q.map(n,.34,.70)); c=q.mix(c,(.10,.08,.09),q.map(q.noise(5.,10,.7),.56,.80,0,.6)); q.set(col=c,rough=.88,spec=.22,nor=q.bump(q.noise(24.,10,.75),.55,.03,q.bump(n,1.,.20))); MATS[f'hst{k}',]=q.m; stones.append(q.m)
    def marble(k,a,b,v,rough=.10):
        q=G(k); n=q.noise(.9,12,.62,None,2.2); c=q.mix(a,b,q.map(n,.35,.68)); ve=q.map(q.math('ABSOLUTE',q.math('SUBTRACT',q.noise(1.3,12,.60,None,3.4),.5)),0.,.022,1.,0.); q.set(col=q.mix(c,v,q.math('MULTIPLY',ve,.75)),rough=q.map(q.noise(7.,6),.3,.7,rough*.7,rough*1.6),spec=.5,coat=.5,crough=.03); MATS[k,]=q.m; return q.m
    white=marble('mwh',(.66,.62,.60),(.42,.38,.40),(.22,.18,.20)); black=marble('mbk',(.050,.038,.055),(.016,.013,.020),(.50,.44,.42)); red=marble('mrd',(.20,.035,.045),(.085,.014,.022),(.55,.42,.38)); velvet=cloth('b01028','70081a'); 
    Y=9.6; Ri,Ro=4.72,5.85; bh=.98; bw=2.35; hit=lambda x,y,w,h,R:math.hypot(max(abs(x)-w/2,0),max(abs(y-Y)-h/2,0))<R
    box((0,9,-6.75),(W+20,30,.2),mo,0).name='plane'
    for j in range(17):
        o=(.5*(j%2)+r.uniform(-.1,.1))*bw; y=1.5+(j+.5)*bh; x=-W/2-3+o
        while x<W/2+3:
            w=bw*r.uniform(.72,1.25); L=[(x+w/2,y,w,bh)] 
            if hit(x+w/2,y,w,bh,Ri+.1): L=[(x+(a+.5)*w/6,y+(b-1)*bh/3,w/6+.03,bh/3+.03) for a in range(6) for b in range(3)]
            for X,Y_,w_,h_ in L:
                if len(L)>1 and hit(X,Y_,w_,h_,Ri+.1): continue
                box((X,Y_,-6.2+r.uniform(-.05,.05)*(len(L)<2)),(w_-(.05 if len(L)<2 else 0),h_-(.05 if len(L)<2 else 0),1.),stones[r.randrange(3)],.07 if len(L)<2 else .01)
            x+=w
    N=28
    for i in range(N):                                                       # the ring of wedge stones, every seventh one gilded with a rat's head
        a,b=2*math.pi*i/N+.012,2*math.pi*(i+1)/N-.012; e=.14 if i%7==0 else 0.; A=np.linspace(a,b,4); slab([((Ro+e)*math.sin(t),Y+(Ro+e)*math.cos(t)) for t in A[::-1]]+[(Ri*math.sin(t),Y+Ri*math.cos(t)) for t in A],1.35+e,stones[(i*5+i//3)%3],-5.95,.06)
    JW=[((.62,.02,.04),(.95,.16,.08)),((.02,.12,.62),(.10,.42,.95)),((.90,.48,.03),(1.,.78,.20)),((.02,.40,.16),(.22,.80,.30)),((.36,.04,.62),(.68,.26,.95)),((.85,.22,.02),(1.,.52,.10))]; gl=[]
    for k,(a,b) in enumerate(JW):
        q=G(f'jew{k}'); f=q.map(q.noise(1.1,5,.6,None,1.),.30,.72); c=q.mix(a,b,f); w_=q.map(q.noise(9.,3,.5),.62,.80,0,.35); q.set(col=(.02,.02,.02),rough=.10,spec=.6,emit=q.mix(c,(1.,.95,.85),w_),power=q.math('MULTIPLY',q.map(q.noise(.8,3),.3,.7,.55,1.35),1.7),nor=q.bump(q.noise(7.,4),.4,.03)); MATS[f'jew{k}',]=q.m; gl.append(q.m)
    lead=G('lead'); lead.set(col=(.05,.05,.055),rough=.45,metal=.9); lead=lead.m; n=12; pol=lambda R,a:(R*math.sin(a),Y+R*math.cos(a)); Z=-6.15; box((0,Y,-6.6),(9.6,9.6,.05),lead,0)
    def pane(P,k): slab(P,.06,gl[k],Z,0); tube([(x,y,Z+.05) for x,y in P+P[:1]],.022,lead,6)
    for i in range(n):                                                       # petals within, a wreath of diamonds, round eyes, and narrow lights outside
        a=2*math.pi*i/n; h=math.pi/n; P=lambda R0,R1,a0,a1,m=5:[pol(R1,t) for t in np.linspace(a1,a0,m)]+[pol(R0,t) for t in np.linspace(a0,a1,m)]
        pane(P(1.28,1.86,a-h,a+h),(i*2+1)%6); pane(P(1.90,2.62,a-h,a),(i+2)%6); pane(P(1.90,2.62,a,a+h),(i+4)%6)
        c=pol(3.32,a); R_e=.50; pane([(c[0]+R_e*math.sin(t),c[1]+R_e*math.cos(t)) for t in np.linspace(0,-6.283,18,False)],(i*2)%6); pane([(c[0]+.22*math.sin(t),c[1]+.22*math.cos(t)) for t in np.linspace(0,-6.283,12,False)],2) if 0 else None
        for s_ in(-1,1): Q=[pol(2.70,a+s_*.02),pol(2.70,a+s_*(h-.02)),pol(3.92,a+s_*(h-.02)),pol(3.92,a+s_*.03),*[(c[0]+.56*math.sin(t),c[1]+.56*math.cos(t)) for t in (a+s_*np.linspace(.12,math.pi-.12,9))]]; pane(Q if s_<0 else Q[::-1],(i+(1 if s_>0 else 5))%6)
        for q in range(2): a0=a-h+q*h; pane(P(4.00,4.70,a0,a0+h,4),(i*3+q*2+1)%6)
    for R,w in((1.24,.10),(2.66,.085),(3.96,.10),(4.74,.17)): tube([(*pol(R,a),-5.95) for a in np.linspace(0,6.283,72)],w,gold,12)
    for i in range(n): a=2*math.pi*(i+.5)/n; tube([(*pol(1.24,a),-5.95),(*pol(2.66,a),-5.95)],.055,gold,8); tube([(*pol(2.66,a),-5.95),(*pol(4.72,a),-5.95)],.065,gold,8); ball((*pol(2.66,a),-5.9),.13,gold,16); ball((*pol(3.96,a),-5.9),.12,gold,16)
    q=G('jewm'); q.set(col=(.02,.02,.02),rough=.15,emit=q.mix((1.,.80,.42),(1.,.92,.68),q.map(q.noise(2.,4),.3,.7)),power=2.1); slab([pol(1.2,t) for t in np.linspace(0,-6.283,40,False)],.06,q.m,Z,0)
    q=G('chw'); q.set(col=(.95,.50,.05),rough=.45,emit=(.98,.42,.03),power=.55,nor=q.bump(q.noise(6.,4),.3,.03)); slab([(-.74,9.14),(.74,9.14),(.74,10.16),(-.74,9.74)],.12,q.m,-5.98,.03); q=G('chh'); q.set(col=(.35,.13,.01),rough=.6,emit=(.45,.17,.01),power=.5); [ball((x,y,-5.90),(e,e*.85,.03),q.m,16) for x,y,e in((-.36,9.40,.13),(.12,9.62,.16),(.48,9.36,.11),(.42,9.86,.10))]
    # below: panelled oak, a moulding, the floor, the steps
    oak=mat('oak','6a4028',.45,.5,noise=('3a2010',1.,.6,3)); box((0,.75,-5.55),(W+20,1.5,.5),oak,.02); box((0,1.55,-5.45),(W+20,.16,.75),oak,.05); box((0,.12,-5.35),(W+20,.24,.5),oak,.05)
    for i in range(-9,10): box((i*2.0,.86,-5.27),(1.62,.98,.10),oak,.05); box((i*2.0,.86,-5.20),(1.22,.62,.10),oak,.05)
    for i,x in enumerate(np.arange(-W/2-2,W/2+3,2)):
        for j,z in enumerate(np.arange(-4.4,46,2)): box((x,-.25,z),(1.985,.5,1.985),(black,white)[(i+j)%2],.012)
    [box((0,.18+k*.36,-3.2-k*.45),(9.-k*1.5,.38,3.6-k*.7),white,.05) for k in range(3)]; q=G('runner'); q.set(col=q.mix((.36,.020,.045),(.22,.010,.028),q.map(q.noise(3.,6),.4,.7)),rough=1.,spec=.02,nor=q.bump(q.noise(40.,4),.4,.02)); box((0,.03,20),(3.3,.06,42),q.m,.02); [box((0,.20+k*.36,-3.19-k*.45),(3.3,.42,3.66-k*.7),velvet,.06) for k in range(3)]; [box((s_*1.52,.045,20),(.10,.06,42),gold,.01) for s_ in(-1,1)]; [box((s_*1.52,.21+k*.36,-3.18-k*.45),(.10,.425,3.68-k*.7),gold,.01) for k in range(3) for s_ in(-1,1)]
    MATS['step',]=white; MATS['step2',]=white; T('throne',(0,1.05,-4.1),0,1.35)
    for x in(-15.4,-8.45,8.45,15.4):                                         # red marble columns on gilded feet
        box((x,.45,-3.0),(2.1,.9,2.1),stones[2],.06); lathe([(.98,.9),(1.0,1.05),(.90,1.2),(.96,1.35),(.80,1.5)],gold,(x,0,-3.0),48); lathe([(.74,1.5),(.76,4.),(.66,15.)],red,(x,0,-3.0),48); lathe([(.70,14.8),(.95,15.),(.75,15.2),(1.2,16.)],gold,(x,0,-3.0),48)
    for x in(-6.75,6.75):                                                    # velvet banners with the crown of rats, in folds
        V=[];F=[]; nx,ny=26,30
        for j in range(ny+1):
            for i in range(nx+1): u=i/nx*2-1; v=j/ny; y=13.6-v*(8.3-1.0*abs(u)); V.append((x+u*.95,y,-4.9+.10*math.sin(u*9.5+x)*(.35+.65*v)+.05*math.sin(u*4+v*5)))
        F=[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(ny) for i in range(nx)]; obj('flag',V,F,velvet)
        E=[V[ny*(nx+1)+i] for i in range(nx+1)]; tube([(a,b,c+.02) for a,b,c in E],.05,gold,8); [tube([(a,b,c),(a,b-.22,c+.02)],.018,gold,5) for a,b,c in E]; [tube([(V[j*(nx+1)+i][0]+(.07 if i==0 else -.07),V[j*(nx+1)+i][1],V[j*(nx+1)+i][2]+.03) for j in range(0,ny+1,2)],.028,gold,6) for i in(0,nx)]
        c=(x,8.0,-4.70); slab([(x-.52,7.62),(x+.52,7.62),(x+.66,8.42),(x+.30,8.02),(x,8.62),(x-.30,8.02),(x-.66,8.42)],.06,gold,-4.68,.02); [ball((x+a,b,-4.68),.075,gold,16) for a,b in((-.66,8.47),(0,8.68),(.66,8.47))]; [ball((x+a,7.80,-4.63),.055,mat('shr','e02040',.15,emit='e02040',power=.3),14) for a in(-.28,0,.28)]
    for x in(-5.35,5.35):                                                    # tall candle stands
        z=-2.2; lathe([(.62,0),(.62,.08),(.30,.16),(.12,.34),(.08,.6),(.16,.9),(.07,1.2),(.06,2.6),(.17,2.9),(.06,3.2),(.06,4.1)],gold,(x,0,z),32)
        for a in(-1.0,-.5,0,.5,1.0):
            h=4.55-abs(a)*.55; a and tube([(x,3.45-abs(a)*.25,z),(x+a*.55,3.25-abs(a)*.2,z),(x+a,h-.5,z),(x+a,h-.18,z)],.035,gold,8); lathe([(.05,0),(.17,.05),(.15,.09)],gold,(x+a,h-.20,z),20); lathe([(.068,0),(.066,.40),(.05,.44)],mat('wax','fff0d8',.5,sss=.4,emit='ffb870',power=.12),(x+a,h-.12,z),14); fire((x+a,h+.33,z+.05),.24)
        tube([(x,4.0,z),(x,4.4,z)],.035,gold,8); lamp0((x,4.9,z+1.1),'ffa850',900,.35)
    for x in(-3.55,3.55): T('cheeses',(x,0,-3.6),0,.92) if 0 else None
    for x,s_ in((-3.4,1),(3.4,-1)):                                          # what he has gathered: heaps of gold
        for i in range(260):
            a=r.uniform(0,6.283); q=abs(r.gauss(0,.42)); h=max(0.,.62-q*.75)*r.uniform(.55,1.); lathe([(.001,0),(.115,0),(.115,.025),(.001,.025)],gold,(x+math.cos(a)*q*1.25,.04+h,-1.05+math.sin(a)*q*.8),14)
    for x in(-3.4,3.4): lamp0((x*1.05,2.6,.4),'ffc870',260,.4)
    lamp0((0,9.6,-3.2),'c0a0ff',700,2.); sun((-.25,-.75,-1.0),'ffd8b0',.95,8); sun((.65,-.35,-.5),'8c78e0',.45,20)
def shafts(p):
    """light that falls through the coloured glass into the dusty air of the hall: the window smeared downwards to the left"""
    from PIL import Image; from scipy.ndimage import gaussian_filter,zoom; im=Image.open(p).convert('RGB'); a=(np.asarray(im)/255.)**2.2; H,W_=a.shape[:2]; k=4; b=a[:H//k*k,:W_//k*k].reshape(H//k,k,W_//k,k,3).mean((1,3)); h,w=b.shape[:2]; y,x=np.mgrid[0:h,0:w]; u=(x-w/2)/w*36; ppu=w/36; v=None
    top=b*np.clip((b.max(-1,keepdims=True)-.22)/.4,0,1); cy=np.argmax(top.sum((1,2))) ; m=(np.hypot(x-w/2,(y-(h/2-(9.6-(190-H0/2)/(W0/36.))*ppu)))<4.8*ppu)[...,None]; top=top*m; o=np.zeros_like(b); n=110; bands=.35+.65*np.clip(np.sin((x-w/2-(y-h/2)*-.45)/ppu*2.1)*.7+np.sin((x-w/2-(y-h/2)*-.45)/ppu*4.7+1)*.5+.25,0,1)[...,None]
    for i in range(n): dx,dy=int(-i*.085*ppu*1.0*.45),int(i*.085*ppu); q=np.zeros_like(top); q[dy:,:w+dx if dx else w]=top[:h-dy,-dx:] if dy or dx else top; o+=gaussian_filter(q,(.6+i*.05,.6+i*.05,0))*(1-i/n)**.8/n
    o=o*bands*.62; glow=gaussian_filter(top,(9,9,0))*.10; s=zoom(o+glow,(H/h,W_/w,1),order=1); a=1-(1-np.clip(a,0,1))*(1-np.clip(s,0,1)); yy,xx=np.mgrid[0:H,0:W_]; vg=1-.35*np.clip((np.abs(xx/W_-.5)*36-5.)/6,0,1)[...,None]; Image.fromarray(np.uint8(np.clip((a*vg)**(1/2.2),0,1)*255+.5)).save(p)
OUT=['.']
# ------------------------------------------------------------------ sun, sky and film
def begin(samples=48,view=None):
    sc=pre_begin(samples); sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=EXPO[0]; c=sc.cycles; c.max_bounces=8; c.diffuse_bounces=4; c.transmission_bounces=4; c.sample_clamp_indirect=6; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; return sc
pre_begin=pre.begin; EXPO=[.75]
def truesky(el,az,power=.09,sunpow=1.,dust=1.,size=1.2):
    """el, az: degrees, where the sun stands; from the left front above by default"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; s=N.new('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in s.bl_rna.properties['sky_type'].enum_items.keys() else 'NISHITA'; s.sun_disc=False; s.sun_elevation=math.radians(el); s.sun_rotation=math.radians(az)
    for a,v in(('air_density',1.),('dust_density',dust),('aerosol_density',dust),('ozone_density',1.2)): hasattr(s,a) and setattr(s,a,v)
    L.new(s.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=power
NX={1:.95,3:.55,2:.45,0:.35,4:.15}; EX={0:.25,1:.75,2:.28,3:.60,4:.55,5:.25,6:.55}
def sky2(c,p):
    """more light from the open sky"""
    N=bpy.context.scene.world.node_tree.nodes; L=bpy.context.scene.world.node_tree.links; b=N.new('ShaderNodeBackground'); b.inputs[0].default_value=(*lin(c),1); b.inputs[1].default_value=p; a=N.new('ShaderNodeAddShader'); o=N['World Output']; L.new(N['Background'].outputs[0],a.inputs[0]); L.new(b.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0])
def light(t,night,l):
    EXPO[0]=EX[t]+(NX.get(t,0) if night else 0); bpy.context.scene.view_settings.exposure=EXPO[0]
    if t==0:
        if night: sky('203058','2c3864','30241c',.30); sun((-.35,-.8,-1),'8ca4e8',.5,12)
        else: sky('dce4f0','f0f0f0','b89878',.62); sun((.45,-.75,-1.),'ffe2b8',3.0,5)
    elif t==4: sky('a8b0c4','b8b4b0','6c5c50',.62) if not night else sky('5068a0','4c64a0','2c3458',.50); sun((-.4,-.9,-.8),'ffe4c4' if not night else '88a4e0',1.7 if not night else .8,14)
    elif night: sky('1c2c58','30426c','141c30',.42); sun((-.45,-.85,-.75),'a8c0f0',1.5,1.5)
    elif t==2: truesky(9,215,.12,dust=1.2); sky2('8c90c8',.55); sun((-.80,-.46,-.62),'ffc898',3.5,1.2)
    elif t==5: truesky(28,140,.09); sun((.70,-.62,-.55),'fff0dc',3.6,.8)
    else: truesky(36,140,.10); sun((.55,-.85,-.75),'fff0d6',4.6,.8)
@thing
def sunflower():
    """two rows of pointed petals that bend back, a dark face full of seeds"""
    g=leafmat('sfl',(.34,.50,.13),(.20,.34,.07),.4); st=mat('leafst','4c9c34',.6); tube([(0,-.1,0),(.05,.9,0),(0,1.95,.05)],.045,st); r=R_(4)
    for y,a in((.55,0),(.85,3.3),(1.2,.6),(.32,3.8)): V=[];F=[]; leafshape(V,F,.03,y,.03,1.57+a,.75,0,.62,.36,.18,4); obj('lf',V,F,g)
    for k,(n,l,e) in enumerate(((21,.40,(.98,.52,.03)),(19,.36,(.99,.66,.05)))):
        V=[];F=[]
        for i in range(n):
            o=len(V); a=(i+.5*k)*6.283/n+r.uniform(-.06,.06); L_=l*r.uniform(.9,1.1); w=.135; up=r.uniform(.05,.12)
            for t,q in((0,.45),(.3,.95),(.62,.80),(.88,.36),(1.,0.)):
                R0=.20+L_*t; z=.10+k*.035+up*math.sin(t*2.6)-.10*t*t
                for s_ in(-1,0,1): x=s_*w*q*.5; V.append((R0*math.sin(a)+x*math.cos(a),2.15+R0*math.cos(a)-x*math.sin(a),z+(.018 if s_==0 else 0.)))
            F+=[(o+j*3+i_,o+j*3+i_+1,o+j*3+i_+4,o+j*3+i_+3) for j in range(4) for i_ in(0,1)]
        obj('pt',V,F,leafmat('spt%d'%k,e,tuple(v*.78 for v in e),.45,.5))
    ball((0,2.15,.09),(.245,.245,.085),mat('seeds','5c3418',.9,noise=('241006',16,.9),bump=(24,.9)),40); m=mat('seedr','8c5c1c',.9,noise=('4c2c0c',20,.8)); P=[(.232*math.sin(a),2.15+.232*math.cos(a),.12) for a in np.linspace(0,6.283,60,False)]; [ball(p,(.022,.022,.03),m,8) for p in P]
put(fire=fire,leafm=leafm,leaves=leaves,puff=puff,cypress=cypress,cone=cone,flower_=flower_,ground=ground,dome=dome,begin=begin,light=light,haze=haze,far=far,hall=hall_)
if __name__=='__main__':
    import time; d,k=sys.argv[1],int(sys.argv[2]); OUT[0]=d
    for j in sys.argv[3:]: t0=time.time(); LAY[0]=j[:-2]; T_[:]=int(j[-2]),int(j[-1]); WO.go(d,j[:-2],int(j[-2]),int(j[-1]),k); j.startswith('hall') and shafts(d+'/hall.png'); print(j,round(time.time()-t0,1),'s',flush=True)
