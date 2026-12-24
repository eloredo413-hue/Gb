"""Files for the phones: import this before anything else of the 3DS tools. The models come out finer, with pictures twice as large; textures as ETC1 (which every phone reads) or plain."""
import os,sys,struct,ctypes,subprocess,hashlib
import numpy as np
from PIL import Image
HP=os.path.dirname(os.path.abspath(__file__)); D3=HP+'/../../shaggycat-3ds/tools'; sys.path[:0]=[HP,D3]
CKP=HP+'/../build/cache'; os.makedirs(CKP,exist_ok=True)
def _lib():
    so=HP+'/../build/etc1.so'; c=HP+'/etc1.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): t=so+str(os.getpid()); subprocess.check_call(['gcc','-O3','-march=native','-shared','-fPIC',c,'-o',t,'-lpthread','-lm']); os.replace(t,so)
    return ctypes.CDLL(so)
def etc1(c,threads=1):
    h,w=c.shape[:2]; p=np.pad(c,((0,-h%4),(0,-w%4),(0,0)),'edge'); p=np.ascontiguousarray(p,np.uint8); o=np.zeros(p.shape[0]*p.shape[1]//2,np.uint8); _lib().etc1(ctypes.c_void_p(p.ctypes.data),p.shape[1],p.shape[0],ctypes.c_void_p(o.ctypes.data),threads); return o.tobytes()
def half(c): h,w=c.shape[:2]; c=c[:h-h%2 or 1,:w-w%2 or 1]; a=c if h<2 else (c[::2]+c[1::2])/2; return a if w<2 else (a[:,::2]+a[:,1::2])/2
def pack(c,fmt):
    u=np.uint8(np.clip(c,0,255)+.5)
    if fmt==0: return u.tobytes()
    if fmt==1: v=np.clip(c+(np.indices(c.shape[:2]).sum(0)%2)[...,None]*np.array([4,2,4.])-np.array([2,1,2]),0,255).astype(np.uint16); return ((v[...,0]>>3)<<11|(v[...,1]>>2)<<5|v[...,2]>>3).astype('<u2').tobytes()
    if fmt==4: v=np.clip(c/17+.5,0,15).astype(np.uint16); return (v[...,0]<<12|v[...,1]<<8|v[...,2]<<4|v[...,3]).astype('<u2').tobytes()
    if fmt==5: return np.stack([u[...,0],u[...,3]],-1).tobytes()
FM=dict(rgba=0,rgb565=1,etc1=2,etc1a=3,rgba4=4,la=5)
def tex(path,c,w=None,h=None,fmt=None,mip=True,threads=1):
    """c: height x width x 3 or 4, 0..255. w, h: its size in the dots the games count in"""
    c=np.asarray(c,float); H,W=c.shape[:2]; assert W&(W-1)==0 and H&(H-1)==0 and max(W,H)<=4096,(path,W,H); al=c.shape[2]==4 and (c[...,3]<250).any(); fmt=fmt or ('etc1a' if al else 'etc1'); w,h=w or W//4,h or H//4; f=FM[fmt]
    key=hashlib.sha1(np.uint8(np.clip(c,0,255)).tobytes()+repr((c.shape,fmt,mip,'v2')).encode()).hexdigest(); cp=f'{CKP}/{key}.t'
    if not os.path.exists(cp):
        q=c[::-1]; rgb=q[...,:3]; a=q[...,3:] if c.shape[2]==4 else np.full((H,W,1),255.); L=[]                       # clear dots do not tint their neighbours when it shrinks
        while True:
            L.append((rgb,a)); 
            if not mip or min(rgb.shape[:2])<=4: break
            s=half(rgb*(a+1)); n=half(a+1); rgb=s/n; a=half(a)
        if mip:                                                                          # down to a single dot
            while max(L[-1][0].shape[:2])>1: rgb,a=L[-1]; L.append((half(rgb),half(a)))
        if f in(2,3): b=b''.join(etc1(np.uint8(np.clip(r,0,255)+.5),threads) for r,_ in L)+(b''.join(etc1(np.repeat(np.uint8(np.clip(a,0,255)+.5),3,2),threads) for _,a in L) if f==3 else b'')
        else: b=b''.join(pack(np.concatenate([r,a],-1) if f!=1 else r,f) for r,a in L)
        t=cp+str(os.getpid()); open(t,'wb').write(struct.pack('<I',len(L))+b); os.replace(t,cp)
    b=open(cp,'rb').read(); lv=struct.unpack('<I',b[:4])[0]-1; write(path,struct.pack('<8H',w,h,W,H,f,lv,int(al),0)+b[4:]); return len(b)
def write(path,b):
    if not os.path.exists(path) or open(path,'rb').read()!=b: open(path,'wb').write(b)
    return len(b)
