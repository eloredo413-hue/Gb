"""Natural rock for cliffs and mountains: split faces of stone in layers, with cracks. -> art3/rock.webp, rock_n.webp"""
import numpy as np,os
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf
S=1024; r=np.random.RandomState(8); A=os.path.dirname(os.path.abspath(__file__))+'/../art3/'
def noise(b,seed):
    q=np.random.RandomState(seed); f=np.fft.fftfreq(S)*S; k=np.hypot(*np.meshgrid(f,f)); a=np.where(k>0,1/np.maximum(k,1)**b,0); a[k>S*.35]=0; n=np.fft.ifft2(a*np.exp(2j*np.pi*q.rand(S,S))).real; return (n-n.mean())/n.std()
Y,X=np.mgrid[0:S,0:S]/S
def cells(n,ax,ay,warp,seed):
    """split faces: each has a slope of its own; -> height, distance to the crack, number"""
    q=np.random.RandomState(seed); P=q.rand(n,2); wx,wy=noise(1.9,seed+1)*warp,noise(1.9,seed+2)*warp; T=np.concatenate([P+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); I=np.tile(np.arange(n),9); t=cKDTree(T*[ax,ay]); p=np.stack([(X+wx).ravel(),(Y+wy).ravel()],1); d,i=t.query(p*[ax,ay],2); g=q.uniform(-1,1,(n,2)); b=q.uniform(0,1,n); e=(p-T[i[:,0]]); k=I[i[:,0]]; return (b[k]*.5+(g[k]*e*[ax,ay]).sum(1)*n**.5*.55).reshape(S,S),((d[:,1]-d[:,0])*n**.5).reshape(S,S),b[k].reshape(S,S),k.reshape(S,S)
h1,c1,b1,_=cells(26,1.,1.9,.035,1); h2,c2,b2,_=cells(170,1.,1.7,.018,20); h3,c3,b3,_=cells(900,1.,1.4,.008,40)
crack=lambda c,w:np.clip(1-c/w,0,1)**1.5
H=h1*1.0+h2*.42+h3*.14-crack(c1,.10)*.55-crack(c2,.12)*.20+noise(1.6,70)*.05+noise(1.,71)*.018; H=gf(H,.8,mode='wrap')
z=H*26; sx=(np.roll(z,-1,1)-np.roll(z,1,1))/2; sy=(np.roll(z,-1,0)-np.roll(z,1,0))/2; s=np.stack([-sx,sy],-1); s=s/np.maximum(1,np.linalg.norm(s,axis=-1,keepdims=True)/1.5)
u=np.clip((H-gf(H,28,mode='wrap'))*.55+.5,0,1); base=np.array([.50,.44,.385]); warm=np.array([.62,.50,.38]); cool=np.array([.40,.42,.46]); t=(b1*.6+b2*.4)[...,None]; c=base*(1-abs(t-.5)*1.2)+np.where(t>.5,warm,cool)*abs(t-.5)*1.2; lay=np.sin((Y*7+noise(1.9,90)*.10)*2*np.pi)[...,None]*.05; c=c*(1+lay)*(.62+.62*u[...,None])*(1-.55*crack(c1,.07)[...,None])*(1-.32*crack(c2,.09)[...,None])*(1+noise(1.1,91)[...,None]*.045); li=np.clip((noise(1.7,95)-1.15)*2,0,1)[...,None]*u[...,None]; c=c*(1-li*.5)+np.array([.50,.52,.33])*li*.5
Image.fromarray(np.uint8(np.clip(c,0,1)*255)).save(A+'rock.webp',quality=93,method=4); Image.fromarray(np.dstack([np.uint8(np.clip(s/2.2*127.5+127.5,0,255)),np.full((S,S),128,np.uint8)])).save(A+'rock_n.webp',quality=94,method=4)

# the same rock under snow: it lies on every ledge
up=np.clip(gf(s[...,1],3,mode='wrap')*-.9+(gf(H,5,mode='wrap')-gf(H,40,mode='wrap'))*.5+noise(1.8,120)*.16+.42,0,1); k=np.clip((up-.38)*5,0,1); k=k*k*(3-2*k); k=gf(k,1.2,mode='wrap')[...,None]; edge=np.clip(gf(k[...,0],7,mode='wrap')-k[...,0],0,1)[...,None]
c2=c*(1-.35*edge)*.95*(1-k)+np.array([.93,.96,1.])*(.95+.05*noise(1.3,130)[...,None])*k; n2=s*(1-.75*k); Image.fromarray(np.uint8(np.clip(c2,0,1)*255)).save(A+'rocksnow.webp',quality=93,method=4); Image.fromarray(np.dstack([np.uint8(np.clip(n2/2.2*127.5+127.5,0,255)),np.full((S,S),128,np.uint8)])).save(A+'rocksnow_n.webp',quality=94,method=4); print('snow',k.mean())
