"""Flat pictures for the DS: textures from index pictures, tile layers, panels for the lower screen, letters. Used by both games."""
import os,sys,pickle
import numpy as np
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(H,'../../shaggycat-advance/tools'); sys.path.append(G)
import lz
from vivid import vivid
def c15(p): p=np.clip(np.round(np.asarray(p,float).reshape(-1,3)/255*31),0,31).astype(int); return p[:,0]|p[:,1]<<5|p[:,2]<<10
class Out:
    def __init__(s,d): s.d=d; os.makedirs(d,exist_ok=True); s.names=[]; s.h=[]; s.size=0
    def bin(s,n,b,t='u8'):
        b=bytes(b); b+=b'\0'*(-len(b)%4); p=f'{s.d}/{n}.bin'
        if not os.path.exists(p) or open(p,'rb').read()!=b: open(p,'wb').write(b)
        s.names.append(n); s.h.append(f'extern const {t} {n}[];\n'); s.size+=len(b)
    def lz(s,n,b): s.bin(n,lz.pack(bytes(b)))
    def d_(s,n,v): s.h.append(f'#define {n} {v}\n')
    def raw(s,t): s.h.append(t+'\n')
    def bg(s,t,F,N,sky):
        """two painted layers of 256 x 256 with one palette of 255 colours"""
        px=np.concatenate([F[0][F[1]],N[0][N[1]]]).astype(np.uint8); u=np.array(Image.fromarray(px[None]).quantize(255,method=0,dither=0).getpalette()[:765]).reshape(-1,3).astype(int); tot=0
        for k,(c,a) in(('far',F),('near',N)):
            c=c.reshape(-1,1,3); i=np.concatenate([((q-u[None])**2).sum(-1).argmin(-1) for q in np.array_split(c,16)]).reshape(256,256)+1; i[~a]=0; K={};T=[];M=np.zeros((32,32),int)
            for y in range(32):
                for x in range(32):
                    z=i[y*8:y*8+8,x*8:x*8+8].astype(np.uint8)
                    for f,q in enumerate((z,z[:,::-1],z[::-1],z[::-1,::-1])):
                        if q.tobytes() in K: M[y,x]=K[q.tobytes()]|f<<10; break
                    else: K[z.tobytes()]=len(T); M[y,x]=len(T); T.append(z.tobytes())
            tot+=-(-len(T)*64//16384); s.lz(f'B_{k}{t}',b''.join(T)); s.lz(f'B_{k}m{t}',M.astype('<u2').tobytes())
        assert tot<=7,tot; s.bin(f'B_farp{t}',np.concatenate([[0],c15(u)]).astype('<u2').tobytes(),'u16'); s.bin(f'B_sky{t}',c15(sky).astype('<u2').tobytes(),'u16')
    def bgtab(s):
        for n in('far','farm','near','nearm'): s.raw(f'static const u8 *const BG_{n}[6]={{'+','.join(f'B_{n}{i}' for i in range(6))+'};')
        for n in('farp','sky'): s.raw(f'static const u16 *const BG_{n}[6]={{'+','.join(f'B_{n}{i}' for i in range(6))+'};')
    def done(s):
        open(s.d+'/data.s','w').write('    .section .rodata\n'+''.join(f'    .balign 4\n    .global {n}\n{n}:\n    .incbin "gen/{n}.bin"\n' for n in s.names)+f'@ {s.size}\n'); open(s.d+'/data.h','w').write('#pragma once\n#include <nds.h>\n'+''.join(s.h)); print(s.size//1024,'KB')
def tex(I,pal,key=True):
    """index picture -> texture file; 16 colours if they are enough. key: colour 0 is see-through"""
    I=np.asarray(I); h,w=I.shape; n=len(pal); b4=n<=16; hd=np.array([w,h,(3 if b4 else 4)|(8 if key else 0),n,0,0],'<u2').tobytes(); p=c15(pal).astype('<u2').tobytes(); p+=b'\0'*(-len(p)%4); I=I.astype(np.uint8); return lz.pack(hd+p+((I[:,::2]|I[:,1::2]<<4).tobytes() if b4 else I.tobytes()))
def rgbtex(C,A=None,n=16):
    """a coloured picture (0..255) -> texture with n colours"""
    C=np.asarray(C).astype(np.uint8); h,w=C.shape[:2]; A=np.ones((h,w),bool) if A is None else A; k=not A.all(); px=C[A].reshape(1,-1,3); m=n-1 if k else n; q=np.unique(px[0],axis=0)
    if len(q)>m: q=np.array(Image.fromarray(px).quantize(m,method=0,dither=0).getpalette()[:m*3]).reshape(-1,3); q=np.unique(q,axis=0)
    d=((C.reshape(-1,1,3).astype(int)-q[None].astype(int))**2).sum(-1).argmin(-1).reshape(h,w); return tex(np.where(A,d+1,0) if k else d,np.vstack([[255,0,255],q]) if k else q,k)
def pic8(C):
    """a whole screen in 256 colours: palette, then the dots"""
    im=Image.fromarray(np.asarray(C).astype(np.uint8)).quantize(256,method=0,dither=0); p=(im.getpalette()+[0]*768)[:768]; return c15(p).astype('<u2').tobytes()+np.asarray(im).astype(np.uint8).tobytes()
def obj4(I):
    I=np.asarray(I); return b''.join((I[y:y+8,x:x+8][:,::2]|I[y:y+8,x:x+8][:,1::2]<<4).astype(np.uint8).tobytes() for y in range(0,I.shape[0],8) for x in range(0,I.shape[1],8))
def layer(I):
    """4-bit tile layer -> tiles, map of a 512 x 256 screen"""
    k={};T=[];M=np.zeros((I.shape[0]//8,I.shape[1]//8),int)
    for y in range(M.shape[0]):
        for x in range(M.shape[1]):
            t=I[y*8:y*8+8,x*8:x*8+8]
            for f,q in enumerate((t,t[:,::-1],t[::-1],t[::-1,::-1])):
                i=k.get(q.tobytes())
                if i is not None: M[y,x]=i|f<<10; break
            else: k[t.tobytes()]=len(T); M[y,x]=len(T); T.append(t.copy())
    assert len(T)<=1024,len(T); return b''.join(obj4(t) for t in T),np.concatenate([M[:,:32],M[:,32:]]).astype('<u2').tobytes(),len(T)
# ---------------------------------------------------------------- drawing
def rrect(d,x0,y0,x1,y1,r,fill,line=(16,12,36),lw=2):
    d.rounded_rectangle((x0,y0,x1,y1),r,fill=line); d.rounded_rectangle((x0+lw,y0+lw,x1-lw,y1-lw),max(0,r-lw),fill=fill)
def panel(d,x0,y0,x1,y1,c,r=8):
    """a flat card: line, light upper edge, dark lower edge"""
    c=np.array(c); li=tuple(int(v) for v in np.clip(c+(255-c)*.45,0,255)); dk=tuple(int(v) for v in np.clip(c*.68+np.array([12,0,24]),0,255)); rrect(d,x0,y0,x1,y1,r,dk); d.rounded_rectangle((x0+2,y0+2,x1-2,y1-5),r-2,fill=li); d.rounded_rectangle((x0+2,y0+4,x1-2,y1-5),r-2,fill=tuple(int(v) for v in c))
def paws(a,b,w=256,h=192,s=32):
    """the paw print paper"""
    import pics; p=np.array([a,a,b])[pics.paper()]; p=np.tile(p,(h//32+1,w//32+1,1))[:h,:w]; return Image.fromarray(p.astype(np.uint8))
def fontbits():
    import font; T=font.tiles(); return font.FONT,b''.join(np.asarray(t).astype(np.uint8).tobytes() for t in T)
