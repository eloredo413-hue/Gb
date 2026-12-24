"""Writes the 3D picture the 3DS HOME Menu shows for a game: one still model with one painted picture (CGFX), a short sound (CWAV), and the parcel of both (CBMD)."""
import struct,hashlib
import numpy as np
f2u=lambda x:struct.unpack('<I',struct.pack('<f',x))[0]
class T(str): pass                          # a piece of text: kept once, at the end
class Obj:                                  # a run of 32 bit words: numbers, texts, other runs (pointers), data in the picture part
    def __init__(s,*w): s.w=list(w)
class Img:
    def __init__(s,b,align): s.b,s.align=bytes(b),align
class Dict(Obj):                            # names in a small tree, as the console searches them
    def __init__(s,items):
        s.n=len(items); mx=max(len(k) for k,_ in items); nodes=[[0xffffffff,0,0,'',None]]; bit=lambda n,b:(b>>3)<len(n) and (ord(n[b>>3])>>(b&7))&1
        def walk(name,stop=-1):
            root=0; out=nodes[0][1]
            while nodes[root][0]>nodes[out][0]>stop: root,out=out,nodes[out][2 if bit(name,nodes[out][0]) else 1]
            return out,root
        for k,v in items:
            i,_=walk(k); b=mx*8-1
            while bit(nodes[i][3],b)==bit(k,b): b-=1
            j,root=walk(k,b); me=len(nodes); nodes.append([b,j,me,k,v] if bit(k,b) else [b,me,j,k,v])
            nodes[root][2 if root and bit(k,nodes[root][0]) else 1]=me
        s.w=[0x54434944,12+16*len(nodes),s.n]
        for b,l,r,k,v in nodes: s.w+=[b,l|r<<16,T(k) if v is not None else 0,v if v is not None else 0]
def flat(o):
    r=[]
    for x in o.w: r+=flat(x) if isinstance(x,Many) else [x]
    return r
class Many(Obj): pass                       # words in place, not a pointer
def F(*v): return Many(*[float(x) for x in v])
def lay(root):
    """-> the file"""
    H=0x1c; at={}; order=[]; imgs=[]; texts=[]
    def put(o,pos):
        at[id(o)]=pos; order.append(o); pos+=4*len(flat(o))
        for x in flat(o):
            if isinstance(x,Obj) and id(x) not in at: pos=put(x,pos)
            elif isinstance(x,Img) and x not in imgs: imgs.append(x)
            elif isinstance(x,T) and x not in texts: texts.append(x)
        return pos
    end=put(root,H); ta={}
    for t in texts: ta[t]=end; end+=len(t)+1
    end=(end+8+0x7f&~0x7f)-8; p=end+8; ia={}      # the picture part starts on a whole 128
    for m in imgs: p=(p+m.align-1)&~(m.align-1); ia[id(m)]=p; p+=len(m.b)
    p=(p+0x7f)&~0x7f; b=bytearray(p); struct.pack_into('<4sHHIII4sI',b,0,b'CGFX',0xfeff,0x14,0x05000000,p,2,b'DATA',end-0x14); struct.pack_into('<4sI',b,end,b'IMAG',p-end)
    for o in order:
        q=at[id(o)]
        for x in flat(o): v=x if isinstance(x,int) else f2u(x) if isinstance(x,float) else (at[id(x)] if isinstance(x,Obj) else ia[id(x)] if isinstance(x,Img) else ta[x])-q; struct.pack_into('<I',b,q,v&0xffffffff); q+=4
    for t in texts: b[ta[t]:ta[t]+len(t)]=t.encode()
    for m in imgs: b[ia[id(m)]:ia[id(m)]+len(m.b)]=m.b
    return bytes(b)
def check(b,root,skip=()):
    """walks a file along the same tree: every place where it differs from what was meant"""
    bad=[]; seen=set()
    def go(o,p,path):
        if id(o) in seen: return
        seen.add(id(o))
        for i,x in enumerate(flat(o)):
            q=p+4*i; v,=struct.unpack_from('<I',b,q); w='%s[%d]@%x'%(path,i,q); s=v-(1<<32) if v>>31 else v
            if isinstance(x,(int,np.integer)): x&0xffffffff!=v and bad.append((w,hex(x&0xffffffff),hex(v)))
            elif isinstance(x,float): f2u(x)!=v and bad.append((w,x,struct.unpack_from('<f',b,q)[0]))
            elif v==0: bad.append((w,'pointer',0))
            elif isinstance(x,T): t=b[q+s:b.index(0,q+s)].decode('latin1'); t!=x and bad.append((w,x,t))
            elif isinstance(x,Img): b[q+s:q+s+len(x.b)]!=x.b and bad.append((w,'data'))
            else: go(x,q+s,w)
    go(root,0x1c,''); return bad
def fold(b):
    h=0
    for i,c in enumerate(hashlib.md5(b).digest()): h^=c<<(i&3)*8
    return h or 1
def scene(name,tex,mat,bone,P,U,I,pixels,W,H,fmt=4,gl=(0x6752,0x8033),bpp=16,ref=False):
    """ref: exactly what the well known flat banner of homebrew does, to compare with. P n 3 places, U n 2 places in the picture (0,0 = bottom left), I the corners of the faces; pixels: the picture in the console's order"""
    N=T(name); TX=T(tex); M=T(mat); BN=T(bone); E=T(''); at='Materials["%s"].'%mat; none=lambda k:[0]*k
    col=['Emission','Ambient','Diffuse','Specular0','Specular1']+['Constant%d'%i for i in range(6)]
    el=lambda ty,n,own,field,off,ln,op,kind,mt,*rest:(n,Obj(ty,T(n),own,T(field) if field else 0,off,ln,op,kind,mt,0,*rest))
    skel=Obj(0x80000000,1,T('SkeletalAnimation'),1,1,Dict([el(0x40000000,bone,BN,0,0,0,0,0,0,BN,0)]),1,Obj(8),1)
    vis=Obj(0x80000000,0,T('VisibilityAnimation'),3,2,Dict([el(0x10000000,'IsVisible',0,0,0xd4,1,0,6,1,6),el(0x01000000,'Meshes[0].IsVisible',T('0'),0,0x24,1,0,7,0,0,7)]),1,Obj(0),0)
    es=[el(0x08000000,at+'MaterialColor.'+c,M,'MaterialColor',i*16,16,0,1,i,M,1) for i,c in enumerate(col)]
    es+=[el(0x02000000,at+'TextureMappers[0].Sampler.BorderColor',M,'TextureMappers[0].Sampler',12,16,0,2,0,M,0,2),el(0x20000000,at+'TextureMappers[0].Texture',M,'TextureMappers[0]',8,4,1,3,0,M,0,3),el(0x04000000,at+'FragmentOperation.BlendOperation.BlendColor',M,'FragmentOperation.BlendOperation',4,16,0,4,0,M,4)]
    es+=[el(0x80000000,at+'TextureCoordinators[0].'+n,M,'TextureCoordinators[0]',o,l,k,5,i,M,0,5) for i,(n,o,l,k) in enumerate((('Scale',16,8,2),('Rotate',24,4,3),('Translate',28,8,2)))]
    matg=Obj(0x80000000,0,T('MaterialAnimation'),2,len(es),Dict(es),4,Obj(3,7,5,2),1)
    one,nil=F(1,1,1,1),F(0,0,0,0); eye=lambda:F(1,0,0,0, 0,1,0,0, 0,0,1,0); black=F(0,0,0,1)
    # ---- the material: the picture as it is, nothing seen through, no light of the menu's
    texr=Obj(0x20000004,0x424f5854,0x05000000,E,0,0,TX,0); mapper=Obj(0x80000000,0,texr,0,0,0x0001008e,0xff000000,0x809f0081,0,0x2206,*none(8),0x38)
    samp=Obj(0x80000000,mapper,1,black,0.0); mapper.w[3]=samp
    env=[]
    for i,r in enumerate((0xc0,0xc8,0xd0,0xd8,0xf0,0xf8)): env+=[0,0x0e300e30 if i==0 else 0x0e1f0e1f,0x804f0000|r,0,0x00010001 if i==0 else 0,0xff000000,0]
    shader=Obj(0x80000001,0x52444853,0x05000000,E,0,0,T('DefaultShader'),0)
    depth=1 if ref else 3; blend=1      # near things hide far ones
    dc=(0x41,0x00010107,0x03000000,0x00080126); bc=(0x00e40100,0x803f0100,0x76760000,0,0xff000000,0); st=(0,0x000d0105,0,0x000f0106)
    c0=(0,0,0,0,1.0,1.0,0.0,0.0,0.0,0); cn=lambda:Many(*none(10),F(1,0,0,0, 0,1,0,0, 0,0,1,0))
    m1=Many(1.0,-0.0 if ref else 0.0,0.0,0.0, 0.0,1.0,0.0,0.0, 0.0,0.0,1.0,0.0)
    fr=Obj(black,0,0,0,0,0,0,Obj(*none(6)),*env,0x10,0x000f0104,0xff000000,0x000f00fd,0,0x000200e0,0x400,0x000201c3)
    # marks by which the console tells materials apart: made from the settings
    pk=lambda *a:b''.join(struct.pack('<I',x&0xffffffff) if isinstance(x,int) else struct.pack('<f',x) for x in a); one4,blk=(1.,)*4,(0.,0.,0.,1.); idm=lambda z=0.:(1.,z,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.)
    tc=pk(0,0,0,0,0,1.,1.,0.,0.,0.)+b'\0'+pk(*idm(-0. if ref else 0.),0)+(pk(0,0,0,0,0.)+b'\0'+pk(*idm(),0))*2
    ts=pk(0,*blk,0,0,0.,0.,1,1); cl=pk(0.,0.,0.,1.,1.,1.,1.,*one4,1.,1.,1.,0.,0.,0.,*blk*6); ra=pk(0,2,0x00010040,0.); fl=pk(0,0,0,0,0)+b'\0\0'
    gl_=lambda n:(0x8577,0x84c0,0x8576) if n==0 else (0x8578,0x6210,0x8576); te=pk(*blk)
    for i in range(6): e=env[7*i:7*i+7]; te+=pk(0,*gl_(i),0x300,0x300,0x300,*gl_(i),0x302,0x302,0x302,*e[1:7])
    fo=pk(depth,2,0,blend,*blk,1)+pk(0x302,0x303,0x8006)*2+pk(*st)
    marks=[fold(q) for q in (pk(32),b'',tc,ts)]+[0]+[fold(q) for q in (cl,ra,fl)]+[0]+[fold(q) for q in (b'',te,b'\0'+pk(1,0.),fo)]+[0]
    mt=Obj(0x08000000,0x424f544d,0x06000000,M,0,0,0,0,1,nil,one,one,F(1,1,1,0),nil,*[black]*6,0,0x00ffffff,0xffffffff,0x00ffffff,0,*[0xff000000]*6,0, 0,1,0.0,2,0x00010040, depth,*dc,blend,black,*bc,*st, 1,*c0,m1,cn(),cn(), mapper,0,0,0,shader,fr,0,0,0,0,0,*marks)
    # ---- the shape
    P=np.asarray(P,'<f4'); U=np.asarray(U,'<f4'); vb=np.concatenate([P,U],1).astype('<f4').tobytes(); lo,hi=P.min(0).astype(float),P.max(0).astype(float); I=np.asarray(I).ravel(); ib=I.astype('u1' if ref else '<u2').tobytes()
    face=Obj(0x1401 if ref else 0x1403,0x100,len(ib),Img(ib,128),*none(7)); fc=Obj(1,Obj(face),1,Obj(0),0,0); sub=Obj(1,Obj(0),0,1,Obj(fc))
    att=lambda n,k,o:Obj(0x40000001,n,0,0,0,0,0,0,0,0x1406,k,1.0,o)
    inter=Obj(0x40000002,0x15,2,0,0,len(vb),Img(vb,8),0,0,20,2,Obj(att(0,3,0),att(4,2,12)))
    box=Obj(0x80000000,F(*((lo+hi)/2)),F(1,0,0,0,1,0,0,0,1),F(*(hi-lo)))
    shape=Obj(0x10000001,0x4a424f53,0,E,0,0,0,box,0.0,0.0,0.0,1,Obj(sub),0,1,Obj(inter),0)
    model=Obj(0x40000092,0x4c444d43,0x07000000,N,0,0,1,1,0,0,3,Dict([('SkeletalAnimation',skel),('VisibilityAnimation',vis),('MaterialAnimation',matg)]),F(1,1,1),F(0,0,0),F(0,0,0),eye(),eye(),1,None,1,Dict([(mat,mt)]),1,Obj(shape),0,0,1,0,0,None)
    mesh=Obj(0x01000000,0x4a424f53,0,E,0,0,0,0,model,0xffff0001,0,0,*none(12),*none(4),E,0,0,0); model.w[model.w.index(None)]=Obj(mesh)
    bn=Obj(BN,0x1dc if ref else 0x1df,0,0xffffffff,0,0,0,0,F(1,1,1),F(0,0,0),F(0,1 if ref else 0,0),F(1,0,0,0,0,1,0,1 if ref else 0,0,0,1,0),eye(),Many(1.0,-0.0,0.0,0.0,-0.0,1.0,-0.0,-1.0,0.0,-0.0,1.0,0.0) if ref else eye(),5 if ref else 0,0,0); model.w[-1]=Obj(0x02000000,0x4a424f53,0,E,0,0,1,Dict([(bone,bn)]),bn,0,2)
    data=Obj(H,W,len(pixels),Img(pixels,0x80),0,bpp,0,0)
    tx=Obj(0x20000011,0x424f5854,0x05000000,TX,0,0,H,W,gl[0],gl[1],1,0,0,fmt,data)
    return Obj(1,Dict([(name,model)]),1,Dict([(tex,tx)]),*[0]*26)
def lz11(b):
    """packed as the HOME Menu wants it"""
    b=bytes(b); n=len(b); o=bytearray(struct.pack('<I',n<<8|0x11)); i=0; last={}; prev=[-1]*n; know=0
    while i<n:
        at=len(o); o.append(0)
        for k in range(8):
            if i>=n: break
            while know<i: key=b[know:know+3]; prev[know]=last.get(key,-1); last[key]=know; know+=1
            best=d=0; j=last.get(b[i:i+3],-1); tries=0; mx=min(n-i,0x1000)
            while j>=0 and i-j<=0x1000 and tries<48 and best<mx:
                if j<i-1:
                    m=3
                    while m<mx and b[j+m]==b[i+m]: m+=1
                    if m>best: best,d=m,i-j
                j=prev[j]; tries+=1
            if best<3: o.append(b[i]); i+=1; continue
            o[at]|=0x80>>k; e=d-1; i+=best
            if best>0x110: v=best-0x111; o+=bytes((0x10|v>>12,v>>4&255,(v&15)<<4|e>>8,e&255))
            elif best>16: v=best-0x11; o+=bytes((v>>4,(v&15)<<4|e>>8,e&255))
            else: o+=bytes((best-1<<4|e>>8,e&255))
    return bytes(o)+b'\0'*(-len(o)%4)
def unlz11(b):
    n=struct.unpack_from('<I',b)[0]>>8; o=bytearray(); i=4; assert b[0]==0x11
    while len(o)<n:
        f=b[i]; i+=1
        for k in range(8):
            if len(o)>=n: break
            if not f&0x80>>k: o.append(b[i]); i+=1; continue
            t=b[i]>>4
            if t==0: l=((b[i]&15)<<4|b[i+1]>>4)+0x11; e=(b[i+1]&15)<<8|b[i+2]; i+=3
            elif t==1: l=((b[i]&15)<<12|b[i+1]<<4|b[i+2]>>4)+0x111; e=(b[i+2]&15)<<8|b[i+3]; i+=4
            else: l=t+1; e=(b[i]&15)<<8|b[i+1]; i+=2
            for _ in range(l): o.append(o[-e-1])
    return bytes(o)
def cwav(x,rate):
    """x: frames, two sides, 16 bit"""
    x=np.asarray(x,'<i2'); n=len(x); assert x.shape[1]==2 and n/rate<3; one=x[:,0].tobytes(); step=len(one)+31&~31; body=one.ljust(step,b'\0')+x[:,1].tobytes().ljust(step,b'\0'); dn=0x20+len(body)
    ch=b''.join(struct.pack('<HHIHHII',0x1f00,0,0x18+c*step,0,0,0xffffffff,0) for c in(0,1)); info=(b'INFO'+struct.pack('<IBBHIIIII',0,1,0,0,rate,0,n,0,2)+struct.pack('<HHIHHI',0x7100,0,0x14,0x7100,0,0x28)+ch); L=len(info)+31&~31; info=info[:4]+struct.pack('<I',L)+info[8:]
    h=b'CWAV'+struct.pack('<HHIIHHHHIIHHII',0xfeff,0x40,0x02010000,0x40+L+dn,2,0,0x7000,0,0x40,L,0x7001,0,0x40+L,dn); return h.ljust(0x40,b'\0')+info.ljust(L,b'\0')+(b'DATA'+struct.pack('<I',dn)).ljust(0x20,b'\0')+body
def parcel(cg,snd):
    """the banner file: one model for every language, and the sound"""
    assert len(cg)<=0x80000,len(cg); z=lz11(cg); assert unlz11(z)==cg; z=z.ljust((0x88+len(z)+15&~15)-0x88,b'\0'); return b'CBMD'+struct.pack('<II',0,0x88)+bytes(0x78)+struct.pack('<I',0x88+len(z))+z+snd
