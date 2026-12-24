"""The world map of the modern version: the same island as ever, as if photographed from a small aeroplane. python realmap.py out_dir land|high   512 x 256 dots times SC. land: the picture; high: how high the ground is that every dot shows (to let the sea in)"""
import os,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import real as RL
from real import *
import isle as I
from isle import IL,edt,gf,zoom,SP,PIT
K=int(os.environ.get('SC','8')); SEA=-.34
def st(v,a,b): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def terrain(U=4):
    _,T,L,d,rd,_,Z=IL.land(); h,w=256*U,512*U; up=lambda m,s=2.2:gf(np.kron(m.astype(np.float32),np.ones((U,U),np.float32)),s*U/2); y,x=np.mgrid[0:h,0:w]/U; X=(x-256)/16; Zz=(y-128)/16/SP
    N=lambda f,s,o=5:fbm(X,Zz,64.,f,o,.55,s); n1,n2,n3,n4=N(.35,1),N(1.1,2),N(4.,3),N(12.,4,3); D=zoom(d,U,order=1)[:h,:w]; wob=(n2-.5)*1.1+(n3-.5)*.7; z1,z2,z3,z4=[st(up(Z==k,3.4)+wob*.5,.40,.60) for k in(1,2,3,4)]; mix=lambda a,b,t:a+(np.asarray(b)-a)*t[...,None]; c=lambda *v:np.array(v,float)
    sd=zoom(edt(L)-edt(~L),U,order=1)[:h,:w]; sd=gf(sd,U*.9)+(n2-.5)*2.6+(n3-.5)*1.2
    g=mix(mix(np.broadcast_to(c(.105,.150,.030),X.shape+(3,)),c(.060,.095,.018),st(n1,.4,.65)),c(.16,.17,.05),st(n2,.55,.75)*.6); sn=mix(np.broadcast_to(c(.86,.90,.96),g.shape),c(.70,.79,.92),st(n1,.42,.66)); sa=mix(np.broadcast_to(c(.57,.44,.27),g.shape),c(.42,.31,.17),st(n2,.4,.7)); sa=sa*(.92+.16*n4[...,None])
    ry=y/4.0+(n1-.5)*.9; k=np.floor(ry); rx=x/5.4+(k%2)*.5+(n1-.5)*.7; fy,fx=ry%1,rx%1; tone=np.random.default_rng(4).random((90,130)); q=tone[k.astype(int)%90,np.floor(rx).astype(int)%130]; j=np.minimum(np.minimum(fy,1-fy)*4.0,np.minimum(fx,1-fx)*5.4); stone=st(j+(n4-.5)*.5,.18,.75); pav=mix(mix(np.broadcast_to(c(.44,.37,.29),g.shape),c(.30,.26,.22),q),c(.52,.42,.33),(q*7%1)*.6)*(.80+.4*n3[...,None]); pav=mix(np.broadcast_to(c(.10,.085,.05),g.shape),pav,stone)
    ro=mix(np.broadcast_to(c(.155,.140,.165),g.shape),c(.075,.066,.085),st(n1,.4,.62)); ro=mix(ro,c(.10,.12,.06),st(n2,.56,.70)*.6); ro=ro*(.7+.7*n3[...,None]); C=g
    for m,a in((z2,pav),(z3,sa),(z1,sn),(z4,ro)): C=mix(C,a,m)
    beach=st(sd,5.6,2.6)*(1-z1*.8)*(1-z4*.8); C=mix(C,sa,beach); road=st(D+(n3-.5)*3.0+(n2-.5)*1.6,6.4,4.4); di=mix(mix(np.broadcast_to(c(.42,.29,.165),g.shape),c(.27,.18,.095),st(n2,.42,.66)),c(.20,.18,.21),z4*.75); di=mix(di,c(.56,.54,.55),z1*.55); di=di*(.80+.45*n4[...,None]); tr=np.exp(-((D-1.9)/.9)**2)*.30; C=mix(C,di*(1-tr[...,None]),road*(1-z2*.75))
    H=.10*(n1-.5)*(1-road)-.045*road*(1-z2)+(stone*.030-.03)*z2*(1-road*.3)+.10*z1*(n1-.4)*(1-road)+z4*(1-road)*(ridge(X,Zz,64.,.9,5,7)-.35)*.22+z3*(1-road)*.018*np.sin((Zz*15+n1*14)+X*2.2)+(n3-.5)*.05*(1-z2)+.03*(1-z1)*(1-z2)*(1-road)
    e=np.clip((sd+1.5)/(2.3+1.6*(n2-.3)),0,1); e=e*e*(3-2*e); cl=(1-beach*.0); deep=SEA-.10-np.clip((-sd-1.)/9.,0,1)**.8*1.6; Y=deep+(H-deep)*e; Y=Y+(ridge(X,Zz,64.,1.6,5,3)-.4)*.20*np.clip(e*(1-e)*4,0,1)
    gy,gx=np.gradient(Y,1/16/U); sl=np.hypot(gx,gy*SP); cliff=st(sl,.9,2.0)*st(sd,3.8,1.6); lay=.5+.5*np.sin(Y*26+n2*7); ea=mix(mix(np.broadcast_to(c(.33,.215,.115),g.shape),c(.17,.105,.055),lay),c(.40,.36,.32),st(n3,.52,.62)*.7); dk=st(up(Z==4,6),.3,.7); ea=mix(ea,mix(np.broadcast_to(c(.150,.135,.160),g.shape),c(.07,.06,.08),lay),dk); wi=st(up(Z==1,6),.3,.7); ea=mix(ea,c(.40,.42,.46),wi*.7); C=mix(C,ea,cliff)
    wet=st(Y,SEA+.10,SEA+.01); und=mix(np.broadcast_to(c(.44,.36,.23),g.shape),c(.10,.12,.08),st(n1+(n3-.5)*.5,.52,.66)); C=mix(C,und*(.7+.6*n3[...,None]),st(Y,SEA+.16,SEA-.06)); C=C*(1-.42*wet[...,None])
    V=np.stack([X,Y,Zz],-1).reshape(-1,3); i=np.arange(h*w).reshape(h,w); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); me=bpy.data.meshes.new('land'); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.stack([V[:,0],-V[:,2],V[:,1]],1).astype(np.float32).ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True)
    a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([np.clip(C,0,1),np.ones(C.shape[:2]+(1,))],-1).astype(np.float32).ravel()); o=bpy.data.objects.new('land',me); bpy.context.scene.collection.objects.link(o); me.materials.append(landmat('land',.94,14.,.45))
    return dict(U=U,Y=Y,X=X,Z=Zz,g=(1-z1)*(1-z2)*(1-z3)*(1-z4)*(1-beach)*(1-road)*(1-cliff)*st(sd,2.4,3.6),snow=z1*(1-road)*(1-cliff)*st(sd,2.,4.),rock=z4*(1-road)*(1-cliff)*st(sd,2.,4.),town=z2*(1-road),sand=np.maximum(z3,beach)*(1-road)*(1-cliff),road=road*(1-z2)*st(sd,2,4),shore=st(Y,SEA-.25,SEA-.02)*st(Y,SEA+.18,SEA+.03),joint=z2*(1-stone)*(1-road*.6)*st(sd,2.,4.))
def spots(A,m,per,rnd):
    """places by chance where the mask lets something grow; per: how many on a square unit"""
    h,w=m.shape; n=int(per*32*32*.5/SP*1.0); i,j=rnd.randint(0,h,n),rnd.randint(0,w,n); ok=rnd.uniform(0,1,n)<m[i,j]; i,j=i[ok],j[ok]; return np.stack([A['X'][i,j]+rnd.uniform(-.008,.008,len(i)),A['Y'][i,j],A['Z'][i,j]+rnd.uniform(-.01,.01,len(i))],1)
def pebble(seed,m):
    key=('peb',seed,m.name)
    if key in SHAPES: return SHAPES[key]
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.); r=R_(seed); a=[r.uniform(0,6.28) for _ in range(6)]
    for v in bm.verts: p=v.co; k=1+.14*math.sin(p.x*2.3+a[0])+.12*math.sin(p.y*2.9+a[1])+.10*math.sin(p.z*3.1+a[2])+.05*math.sin(p.x*6+p.y*5+a[3]); v.co=Vector((p.x*k*1.15,p.y*k*.9,p.z*k*.62))
    me=bpy.data.meshes.new('peb'); bm.to_mesh(me); [setattr(q,'use_smooth',True) for q in me.polygons]; o=bpy.data.objects.new('peb',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); hidden(o); o.location=(0,0,-500); SHAPES[key]=o; return o
def stones(P,rnd,s0,s1,m,p=2.2):
    if not len(P): return
    k=rnd.randint(0,3,len(P)); S=s0+(s1-s0)*rnd.uniform(0,1,len(P))**p; R=np.stack([rnd.normal(0,.2,len(P)),rnd.normal(0,.2,len(P)),rnd.uniform(0,6.28,len(P))],1); [many(pebble(i,m),P[k==i],R[k==i],S[k==i],'pebs') for i in range(3) if (k==i).any()]
def pebmat(n,a,b): g=G(n); R=g.random(); q=g.noise(9.,8,.65); c=g.mix(g.mix(a,b,R),(.05,.045,.04),g.map(q,.52,.80,0,.6)); g.set(col=c,rough=.85,spec=.3,nor=g.bump(g.noise(30.,8,.7),.4,.01)); return g.m
def grow(A,S,dens=1.):
    r=RS(3); m=grassmat(); P=spots(A,A['g'],330*dens,r); k=r.uniform(0,1,len(P)); scatter(m,'grass',P[k<.90],r,.40,3,lean=.20); scatter(leafmat('clover',(.33,.52,.16),(.19,.36,.09),.3),'clover',P[k>=.90],r,.55,2,lean=.1); dry=leafmat('dry',(.62,.55,.28),(.38,.32,.14),.35,.6)
    scatter(dry,'grass',spots(A,A['g'],16*dens,r),r,.42,2,lean=.25); scatter(leafmat('gjoint',(.30,.40,.12),(.17,.26,.06),.4),'grass',spots(A,A['joint'],150*dens,r),r,.17,2,lean=.25); scatter(dry,'grass',spots(A,A['rock']*(fbm(A['X'],A['Z'],64.,.8,3,.5,8)>.54),46*dens,r),r,.40,2,lean=.3); scatter(dry,'grass',spots(A,A['snow'],1.0*dens,r),r,.42,2,lean=.25); scatter(leafmat('dune',(.50,.55,.24),(.32,.37,.13),.35),'grass',spots(A,A['sand']*(fbm(A['X'],A['Z'],64.,1.1,3,.5,9)>.58),30*dens,r),r,.55,2,lean=.3)
    pb,pg,pd=pebmat('pebb',(.42,.33,.23),(.25,.20,.15)),pebmat('pebg',(.48,.46,.43),(.26,.25,.25)),pebmat('pebd',(.17,.155,.18),(.07,.065,.08)); stones(spots(A,A['road'],26*dens,r),r,.008,.035,pb); stones(spots(A,A['sand'],5*dens,r),r,.008,.040,pg,3); stones(spots(A,A['rock'],14*dens,r),r,.015,.13,pd,3.2); stones(spots(A,A['g'],1.6*dens,r),r,.015,.07,pg,2.6); stones(spots(A,A['shore'],16*dens,r),r,.02,.15,pebmat('pebw',(.26,.22,.17),(.11,.10,.09)),2.4); stones(spots(A,A['snow'],.8*dens,r),r,.02,.09,pg,2.6)
    for x,y,z,q,c,u,v in S:
        if z==0 and q<.62: a,b=I.at(x,y); i,j=min(1023,int(y*A['U'])),min(2047,int(x*A['U'])); A['g'][i,j]>.5 and [flower_((a+dx,A['Y'][i,j]+.085+.03*u,b+dz),.040,c,pitch=55) for dx,dz in((0,0),(.10+.05*u,.06),(-.07,.09+.06*v))[:1+int(u*3)]]
def scene(spp):
    RL.T_[:]=1,0; sc=begin(spp); EXPO[0]=.78; sc.view_settings.exposure=.78; truesky(42,150,.115); sun((.52,-.80,-.34),'fff0d8',4.3,.6); return sc
def land(d):
    global A; scene(int(os.environ.get('SPP','32'))); P,S=I.plan(); A=terrain(); grow(A,S,float(os.environ.get('DENS','1'))); I.bridge(); camera(0,0,32,PIT,dist=60); part=os.environ.get('PART')
    if part: a,b,c,e=map(float,part.split(',')); sc=bpy.context.scene; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_min_y,sc.render.border_max_x,sc.render.border_max_y=a,b,c,e
    shoot(512*K,256*K,d+('/mpart.png' if part else '/mapr.png'))
def high(d):
    """red: height, 0 at -2, 1 at +1"""
    sc=scene(1); sc.view_settings.view_transform='Raw'; sc.view_settings.exposure=0; sc.cycles.use_denoising=False; I.plan(); terrain(); I.bridge(); g=bpy.data.materials.new('h'); g.use_nodes=True; N=g.node_tree.nodes; L=g.node_tree.links; p=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(p.outputs['Position'],s.inputs[0]); r=N.new('ShaderNodeMapRange'); L.new(s.outputs[2],r.inputs[0]); r.inputs[1].default_value=-2; r.inputs[2].default_value=1; e=N.new('ShaderNodeEmission'); L.new(r.outputs[0],e.inputs[0]); L.new(e.outputs[0],N['Material Output'].inputs[0]); [o.data.materials.__setitem__(i,g) for o in bpy.data.objects if o.type=='MESH' for i in range(len(o.data.materials))]; camera(0,0,32,PIT,dist=60); sc.render.image_settings.color_depth='16'; shoot(512*K,256*K,d+'/maph.png')
if __name__=='__main__':
    d=sys.argv[1]; os.makedirs(d,exist_ok=True)
    for w in sys.argv[2:]: t0=time.time(); globals()[w](d); print(w,round(time.time()-t0,1),'s',flush=True)
