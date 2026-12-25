"""Drawing for the sprites in the flat style of the early 16-bit games: one plain colour for each part, one hard
shadow under it, a small shine on the big ones and a heavy dark line round everything. Shapes are drawn eight times
too large, then turned into clean pixels. A ramp lists the colours of a material from dark to light."""
import numpy as np
S=8
def tones(r):
    """shadow, plain colour, shine"""
    n=len(r); b=n-1 if n<3 or (n==3 and min(r[-1])>250) else n//2
    return r[max(0,b-1)],r[b],r[min(n-1,b+1)]
def turn(ox,oy,r=0,k=1.0,f=1,ky=1.0):
    """places a drawing: local point -> picture"""
    a=np.radians(r); c,s=np.cos(a),np.sin(a); return lambda x,y:(ox+(x*k*f)*c-(y*k*ky)*s,oy+(x*k*f)*s+(y*k*ky)*c)
class Clay:
    def __init__(s,w,h,line=(0,0,0),S=S,wrap=False,m=0):   # m: spare room all round, so that nothing is cut off while drawing
        s.w,s.h,s.S,s.wrap,s.m=w,h,S,wrap,m; s.C=np.full(((h+2*m)*S,(w+2*m)*S),-1,int); s.pal=[line]; s.line=line
    @property
    def x(s): return np.broadcast_to((np.arange(s.C.shape[1])+.5)/s.S-s.m,s.C.shape)
    @property
    def y(s): return np.broadcast_to(((np.arange(s.C.shape[0])+.5)/s.S-s.m)[:,None],s.C.shape)
    def col(s,c):
        c=tuple(int(v) for v in c)
        if c not in s.pal: s.pal.append(c)
        return s.pal.index(c)
    def win(s,x0,y0,x1,y1):
        """the part of the picture round a shape: slices and coordinates"""
        x0,x1,y0,y1=x0+s.m,x1+s.m,y0+s.m,y1+s.m; a,b=max(0,int(y0*s.S)-1),min(s.C.shape[0],int(y1*s.S)+2); c,d=max(0,int(x0*s.S)-1),min(s.C.shape[1],int(x1*s.S)+2)
        if a>=b or c>=d: return None
        y,x=np.mgrid[a:b,c:d]; return (slice(a,b),slice(c,d)),(x+.5)/s.S-s.m,(y+.5)/s.S-s.m
    def again(s,f,x0,x1):                              # a picture that joins up with itself: what sticks out on one side comes in on the other
        if s.wrap and not getattr(s,'_in',0) and (x0<0 or x1>s.w):
            s._in=1
            for d in(-s.w,s.w):
                if x0+d<s.w and x1+d>0: f(d)
            s._in=0
    def put(s,W,m,nx,ny,ramp,add=0.0,clip=None,edge=0,em=None,shine=1):
        C=s.C[W]
        if clip is not None: clip=clip[W]; m=m&clip
        if edge and em is not None: C[(em&~m) if clip is None else (em&~m&clip)]=0
        nx,ny=nx[m],ny[m]; q=min(C.shape)/s.S; sh,ba,li=[s.col(c) for c in tones(ramp)]; o=np.full(nx.shape,ba)
        if q>4: o[nx*.42+ny*.9>(.56 if add<=0 else .74)]=sh                      # the shadow: a crescent below, with a hard edge
        if q>9 and shine: o[((nx+.40)*.8+(ny+.50)*.6)**2*3+((ny+.50)*.8-(nx+.40)*.6)**2*9<.13]=li   # the shine: one slanted fleck
        C[m]=o
    def ball(s,cx,cy,rx,ry,ramp,rot=0,edge=0,**k):
        q=max(rx,ry)+edge+.3; s.again(lambda d:s.ball(cx+d,cy,rx,ry,ramp,rot,edge,**k),cx-q,cx+q); W=s.win(cx-q,cy-q,cx+q,cy+q)
        if W is None: return
        W,x,y=W; a=np.radians(rot); dx,dy=x-cx,y-cy; u=(dx*np.cos(a)+dy*np.sin(a))/rx; v=(-dx*np.sin(a)+dy*np.cos(a))/ry; em=None
        if edge: em=((u*rx/(rx+edge))**2+(v*ry/(ry+edge))**2)<=1
        s.put(W,u*u+v*v<=1,u*np.cos(a)-v*np.sin(a),u*np.sin(a)+v*np.cos(a),ramp,edge=edge,em=em,**k)
    def tube(s,P,R,ramp,edge=0,flat=0,**k):
        """a thick line through points P with radii R"""
        P=[np.array(p,float) for p in P]; R=[R]*len(P) if np.isscalar(R) else R
        q=max(R)+edge+1.5; xs=[p[0] for p in P]; ys=[p[1] for p in P]; s.again(lambda d:s.tube([p+np.array([d,0]) for p in P],R,ramp,edge,flat,**k),min(xs)-q,max(xs)+q)
        if len(P)>2:                                   # a smooth curve
            Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[];rr=[]
            for i in range(1,len(Q)-2):
                for t in np.linspace(0,1,9)[:8 if i<len(Q)-3 else 9]:
                    a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); rr.append(R[i-1]+(R[i]-R[i-1])*t)
            P,R=o,rr; xs=[p[0] for p in P]; ys=[p[1] for p in P]
        W=s.win(min(xs)-q,min(ys)-q,max(xs)+q,max(ys)+q)
        if W is None: return
        W,x,y=W; best=np.full(x.shape,9.); BX=np.zeros(x.shape); BY=np.zeros(x.shape); em=np.zeros(x.shape,bool)
        for a,b,ra,rb in zip(P,P[1:],R,R[1:]):
            d=b-a; L=max(d@d,1e-6); t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/L,0,1); r=np.maximum(ra+(rb-ra)*t,.05); dx=x-a[0]-t*d[0]; dy=y-a[1]-t*d[1]; q=np.hypot(dx,dy)/r
            u=q<best; best=np.where(u,q,best); BX=np.where(u,dx/r,BX); BY=np.where(u,dy/r,BY)
            if edge: em|=np.hypot(dx,dy)<=r+edge
        s.put(W,best<=1,BX*(1-flat),BY*(1-flat),ramp,edge=edge,em=em,shine=0,**k)
    def poly(s,P,ramp,edge=0,g=(0,0),lo=.3,hi=.9,clip=None):
        """a flat shape; the light runs across it along g (0,0 = plain middle tone)"""
        from PIL import Image,ImageDraw
        xs=[p[0] for p in P]; ys=[p[1] for p in P]; q=edge+1; s.again(lambda d:s.poly([(x+d,y) for x,y in P],ramp,edge,g,lo,hi,clip),min(xs)-q,max(xs)+q); W=s.win(min(xs)-q,min(ys)-q,max(xs)+q,max(ys)+q)
        if W is None: return
        W,x,y=W; ox,oy=W[1].start,W[0].start; C=s.C[W]; im=Image.new('L',(x.shape[1],x.shape[0]),0); d=ImageDraw.Draw(im); q=[((a+s.m)*s.S-ox,(b+s.m)*s.S-oy) for a,b in P]; d.polygon(q,fill=255); m=np.asarray(im)>0
        if clip is not None: m=m&clip[W]
        if edge: d.line(q+[q[0],q[1]],fill=255,width=int(edge*2*s.S),joint='curve'); C[(np.asarray(im)>0)&~m]=0
        if g==(0,0): l=np.full(m.shape,.6)
        else:
            t=x*g[0]+y*g[1]; v=[a*g[0]+b*g[1] for a,b in P]; a,b=min(v),max(v); l=hi+(lo-hi)*np.clip((t-a)/max(b-a,1e-6),0,1)
        sh,ba,li=[s.col(c) for c in tones(ramp)]; C[m]=np.where(l<lo+(hi-lo)*.33,sh,ba)[m]
    def rect(s,x0,y0,x1,y1,ramp,**k): s.poly([(x0,y0),(x1-1/s.S,y0),(x1-1/s.S,y1-1/s.S),(x0,y1-1/s.S)],ramp,**k)
    # ---- drawn outlines: the way the characters are made
    def curve(s,P,T=None):
        """a closed line through points; (x,y,1) is a sharp corner, (x,y) a soft one"""
        n=len(P); Q=[(T(p[0],p[1]) if T else (p[0],p[1])) for p in P]; Q=[np.array(q,float) for q in Q]; k=[len(p)>2 for p in P]; o=[]
        for i in range(n):
            b,c=Q[i],Q[(i+1)%n]; a=b if k[i] else Q[i-1]; d=c if k[(i+1)%n] else Q[(i+2)%n]; m=(c-a)/2 if not k[i] else (c-b)*.6; q=(d-b)/2 if not k[(i+1)%n] else (c-b)*.6
            for t in np.linspace(0,1,9)[:-1]: o.append((2*t**3-3*t*t+1)*b+(t**3-2*t*t+t)*m+(-2*t**3+3*t*t)*c+(t**3-t*t)*q)
        return o
    def mask(s,P,T=None):
        from PIL import Image,ImageDraw
        im=Image.new('L',s.C.shape[::-1],0); ImageDraw.Draw(im).polygon([(float(x+s.m)*s.S,float(y+s.m)*s.S) for x,y in s.curve(P,T)],fill=255); return np.asarray(im)>0
    def limb(s,P,R,T=None):
        """mask of a tapering limb through points P with half widths R"""
        if T: P=[T(*p) for p in P]
        k=Clay(s.w,s.h,S=s.S,m=s.m); k.tube(P,R,[(1,1,1)]); return k.C>=0
    def paint(s,m,ramp,k=1.5,edge=0,clip=None,light=1,line=0,tex=None):
        """fills a whole outline: shadow bands follow its lower right side, a streak of light its upper left"""
        def sh(a,x,y):
            x,y=int(round(x*s.S)),int(round(y*s.S)); o=np.zeros_like(a); H,W=a.shape; o[max(0,y):H+min(0,y),max(0,x):W+min(0,x)]=a[max(0,-y):H-max(0,y),max(0,-x):W-max(0,x)]; return o
        if clip is not None: m=m&clip
        if edge:
            e=m.copy()
            for a in np.arange(0,360,30): e|=sh(m,edge*np.cos(np.radians(a)),edge*np.sin(np.radians(a)))
            if clip is not None: e&=clip
            s.C[e&~m]=s.col(ramp[0]) if isinstance(line,int) else s.col(line); s.inner=ramp[0]; s.lines=getattr(s,'lines',set())|{tuple(ramp[0])}
        r=list(ramp); r=[r[0]]*(5-len(r))+r if len(r)<5 else r; c=[s.col(v) for v in r]; s.C[m]=c[2]
        # three tones at most: plain colour, one shadow along the lower right, one crisp light along the upper left. Fur, feathers
        # and scales only shape the border of the shadow and leave a few short marks, two dots or longer
        tex=getattr(s,'tex','flat') if tex is None else tex; z=getattr(s,'texk',1); X=(s.x/z).astype(int); Y=(s.y/z).astype(int)
        if light: s.C[m&~sh(m,.45*k,.7*k)&sh(m,-2.2*k,-.6*k)&sh(m,-.4*k,-2.4*k)]=c[3]
        s.C[m&~sh(m,-.7*k,-1.1*k)]=c[1]
        tooth={'fur':(X+Y)%4<2,'feather':(X-Y)%5<3,'scale':(X+Y//2*2)%4<2,'skin':(X//2+Y//2)%3==0}.get(tex)
        if tooth is not None and k>1.2: s.C[m&~sh(m,-1.25*k,-1.9*k)&tooth]=c[1]
        if tooth is not None and k>1.2 and light:
            deep=m&sh(m,1.6*k,1.8*k)&sh(m,-1.8*k,-2.6*k); q={'fur':((X+Y)%9==0)&((X-Y)%12<4),'feather':(Y%5==0)&((X+Y)%7<4),'scale':(Y%4==0)&((X+Y//4*3)%6<3),'skin':(X%7<2)&((Y+X//7*3)%7<2)}[tex]; s.C[deep&q]=c[1]
        return m
    def draw(s,P,ramp,T=None,**k): return s.paint(s.mask(P,T),ramp,**k)
    def ink(s,P,c=None,w=.42,T=None):
        """a drawn line: folds, fur, whiskers"""
        if T: P=[T(*p) for p in P]
        s.tube(P,w,[c or getattr(s,'inner',s.line)])
    def dot(s,x,y,c,w=1,h=1): x+=s.m; y+=s.m; s.C[max(0,int(y*s.S)):int((y+h)*s.S),max(0,int(x*s.S)):int((x+w)*s.S)]=s.col(c)
    def done(s,outline=True,fix=()):
        """the finished picture. One with spare room is fitted into its frame whole: moved by a dot or two, or made a little smaller, but its outline is never cut"""
        if not s.m: return s.raw(outline,fix)
        m=s.m; fix=[(x+m,y+m,c) for x,y,c in fix]
        for _ in range(5):
            o,p=s.raw(outline,fix); ys,xs=np.nonzero(o)
            if not len(ys): return o[m:-m,m:-m],p
            a,b,c,d=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            if b-a<=s.w and d-c<=s.h: break
            fx,fy=min(1,(s.w-.3)/(b-a)),min(1,(s.h-.3)/(d-c)); X0,Y0=(a+b)/2,d                  # shrink towards the feet
            H,W=s.C.shape; yi=np.round(((np.arange(H)+.5)/s.S-Y0)/fy*s.S+Y0*s.S-.5).astype(int); xi=np.round(((np.arange(W)+.5)/s.S-X0)/fx*s.S+X0*s.S-.5).astype(int)
            N=s.C[np.clip(yi,0,H-1)][:,np.clip(xi,0,W-1)].copy(); N[(yi<0)|(yi>=H)]=-1; N[:,(xi<0)|(xi>=W)]=-1; s.C=N; fix=[(int(round((x+.5-X0)*fx+X0-.5)),int(round((y+.5-Y0)*fy+Y0-.5)),q) for x,y,q in fix]
        x=min(max(m,b-s.w),a); y=min(max(m,d-s.h),c); return o[y:y+s.h,x:x+s.w],p
    def raw(s,outline=True,fix=()):
        """-> index picture (0 = see-through, 1 = line, 2.. = colours) and palette"""
        S=s.S; H,W=s.h+2*s.m,s.w+2*s.m; B=s.C.reshape(H,S,W,S).swapaxes(1,2).reshape(H,W,S*S); n=len(s.pal); cnt=np.stack([(B==i).sum(-1) for i in range(n)],-1); cov=cnt.sum(-1)/(S*S)
        w=np.ones(n); w[0]=1.15; o=(cnt*w).argmax(-1)+1; o[cov<.5]=0
        if not outline:                                # thin lines in the scenery stay whole: where a line is thinner than a dot, the dot it covers most is taken
            q=cnt[...,0]/(S*S); p=np.pad(q,1); a=(q>=p[1:-1,:-2])&(q>p[1:-1,2:]); b=(q>=p[:-2,1:-1])&(q>p[2:,1:-1]); o[(q>.22)&(a|b)&(cov>=.4)]=1
        if outline:                                    # no stray dots: a lone one takes the colour most of its neighbours have
            for _ in range(2):
                p=np.pad(o,1); N8=np.stack([p[1+j:p.shape[0]-1+j,1+i:p.shape[1]-1+i] for j in(-1,0,1) for i in(-1,0,1) if i or j]); lone=(o>1)&((N8==o).sum(0)==0)
                for y,x in zip(*np.nonzero(lone)): v=N8[:,y,x]; v=v[v>0]; o[y,x]=np.bincount(v).argmax() if len(v) else 0
        for x,y,c in fix:
            if o[y,x]>0: o[y,x]=s.col(c)+1
        if outline:                                    # one dark line, one dot wide, all the way round: lines already at the rim make way for it
            dark=[i+1 for i,c in enumerate(s.pal) if i and sum(c)<230 and c in getattr(s,'lines',())]
            for _ in range(2):
                p=np.pad(o==0,1); n=p[2:,1:-1]|p[:-2,1:-1]|p[1:-1,2:]|p[1:-1,:-2]; o[((o==1)|np.isin(o,dark))&n]=0
            m=o>0; e=np.zeros_like(m); e[1:]|=m[:-1]; e[:-1]|=m[1:]; e[:,1:]|=m[:,:-1]; e[:,:-1]|=m[:,1:]; o[e&~m]=1
        return o,list(s.pal)
class Toon(Clay):
    """every part remembers its place in the pile: a line is drawn where one part ends on top of another, one dot wide, never two"""
    def __init__(s,w,h,line=(0,0,0)): Clay.__init__(s,w,h,line,m=6); s.tex='flat'; s.I=np.zeros_like(s.C); s.part=0; s.soft=set()
    def paint(s,m,ramp,k=1.5,edge=0,clip=None,light=1,line=0,tex=None):
        """edge 1: a line round this part; 0: it lies flat on what is under it"""
        if clip is not None: m=m&clip
        s.part+=1; o=Clay.paint(s,m,ramp,k,0,None,light,0,tex)
        if edge: s.I[m]=s.part
        else: s.I[m&(s.I==0)]=s.part
        return o
    def oval(s,x,y,a,b,ramp,rot=0,**k): r=np.radians(rot); return s.draw([(x+a*np.cos(t)*np.cos(r)-b*np.sin(t)*np.sin(r),y+a*np.cos(t)*np.sin(r)+b*np.sin(t)*np.cos(r)) for t in np.linspace(0,2*np.pi,14,endpoint=False)],ramp,**k)
    def low(s):
        """-> the picture in dots with its margin (0 clear, 1 line, 2.. colours)"""
        s.I[s.C<0]=0; s.I[(s.C>=0)&(s.I==0)]=1; q=s.S; H,W=s.C.shape; h,w=H//q,W//q; B=s.C.reshape(h,q,w,q).swapaxes(1,2).reshape(h,w,q*q); J=s.I.reshape(h,q,w,q).swapaxes(1,2).reshape(h,w,q*q); n=len(s.pal); cnt=np.stack([(B==i).sum(-1) for i in range(n)],-1); o=cnt.argmax(-1)+1; o[cnt.sum(-1)<q*q/2]=0
        for _ in range(2):                             # no stray dots: a lone one takes the colour most of its neighbours have
            p=np.pad(o,1); N8=np.stack([p[1+j:p.shape[0]-1+j,1+i:p.shape[1]-1+i] for j in(-1,0,1) for i in(-1,0,1) if i or j]); lone=(o>1)&((N8==o).sum(0)==0)
            for y,x in zip(*np.nonzero(lone)):
                if o[y,x]-1 in s.soft: continue
                v=N8[:,y,x]; v=v[v>0]; o[y,x]=np.bincount(v).argmax() if len(v) else 0
        P=np.stack([(J==i).sum(-1) for i in range(s.part+2)],-1); P[...,0]=0; j=np.where(o>0,P.argmax(-1),0)
        p=np.pad(j,1); N4=np.stack([p[2:,1:-1],p[:-2,1:-1],p[1:-1,2:],p[1:-1,:-2]]); ln=(o>0)&(N4>j).any(0); out=(o==0)&(N4>0).any(0); o[ln|out]=1; return o
    def scale(s,f,x,y):
        """makes what is drawn smaller or larger; the point x, y (with the margin) stays"""
        H,W=s.C.shape; yi=np.round(((np.arange(H)+.5)/s.S-y)/f*s.S+y*s.S-.5).astype(int); xi=np.round(((np.arange(W)+.5)/s.S-x)/f*s.S+x*s.S-.5).astype(int); bad=(yi<0)|(yi>=H); bax=(xi<0)|(xi>=W); yi=np.clip(yi,0,H-1); xi=np.clip(xi,0,W-1)
        for n,v in(('C',-1),('I',0)): q=getattr(s,n)[yi][:,xi].copy(); q[bad]=v; q[:,bax]=v; setattr(s,n,q)
    def done(s,fit=0,fix=()):
        m=s.m
        for _ in range(4 if fit else 1):               # a sprite that is too large is made a little smaller, so that its outline stays whole
            o=s.low(); ys,xs=np.nonzero(o); a,b,c,d=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            if not fit or (b-a<=s.w and d-c<=s.h): break
            s.scale(min((s.w-.4)/(b-a),(s.h-.4)/(d-c),1),(a+b)/2,d)
        if fit:                                        # a sprite: moved by a dot or two so that nothing is cut off
            x=min(max(m,xs.max()+1-s.w),xs.min()); y=min(max(m,ys.max()+1-s.h),ys.min())
            for u,v,q in fix: o[v+m,u+m]=s.col(q)+1    # single dots: crosses for eyes
            return o[y:y+s.h,x:x+s.w],list(s.pal)
        y1=max(ys.max()+1,m+s.h); a=max(0,m-xs.min(),xs.max()+1-m-s.w); a=(a+7)//8*8; t=max(0,m-ys.min()); t=(t+7)//8*8; F=np.zeros((s.h+t,s.w+2*a),int); dy=y1-(m+s.h)
        for y,x in zip(ys,xs): F[y-m-dy+t if y-m-dy+t>=0 else 0,x-m+a]=o[y,x]
        return F,list(s.pal)
def merge(frames,order=None):
    """one palette for several pictures"""
    pal=[]; out=[]
    for o,p in frames:
        for c in p:
            if c not in pal: pal.append(c)
    for o,p in frames:
        t=np.array([0]+[pal.index(c)+1 for c in p]); out.append(t[o])
    used=sorted({int(v) for a in out for v in np.unique(a)}-{0}); re={0:0}; re.update({v:i+1 for i,v in enumerate(used)}); T=np.array([re.get(i,0) for i in range(len(pal)+1)])
    return [T[a] for a in out],[pal[v-1] for v in used]
def limit(A,pal,n=15):
    """joins the two closest colours until the palette fits, the rarer one gives way"""
    pal=[tuple(p) for p in pal]; A=[a.copy() for a in A]; cnt=np.zeros(len(pal)+1,int)
    for a in A: cnt+=np.bincount(a.reshape(-1),minlength=len(pal)+1)
    live=list(range(1,len(pal)+1)); T=np.arange(len(pal)+1)
    while len(live)>n:
        b=min(((sum((x-y)**2 for x,y in zip(pal[i-1],pal[j-1]))*min(cnt[i],cnt[j])**.7,i,j) for k,i in enumerate(live) for j in live[k+1:]))
        i,j=(b[1],b[2]) if cnt[b[1]]>=cnt[b[2]] else (b[2],b[1]); T[T==j]=i; cnt[i]+=cnt[j]; live.remove(j)
    R=np.zeros(len(pal)+1,int)
    for k,v in enumerate(live): R[v]=k+1
    return [R[T[a]] for a in A],[pal[v-1] for v in live]
def rgb(o,pal,bg=(120,170,200)):
    P=np.array([bg]+list(pal)); return P[o].astype(np.uint8)
