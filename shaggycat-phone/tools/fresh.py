"""The computer version: greens as fresh as in the sun. Reads finished pictures of the modern version and writes brighter ones into modern/pc (Shaggy Cat 3D) and modern/pcn (New Shaggy Cat)"""
import os,struct,io,sys,numpy as np
from PIL import Image
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/modern/'
OUT=sys.argv[1] if len(sys.argv)>1 else D+'pc/'
# how much the light of the greens is multiplied (red, green, blue), and how much rough grain is taken out
SET={'m_grass':((1.75,2.15,1.35),.45),'m_top1':((1.65,2.3,1.2),.45),'mapg':((1.15,1.35,.95),.2),'m_moss':((1.7,1.9,1.1),.3),'m_lip1':((1.6,2.1,1.2),.2),'m_lip1p':((1.6,2.1,1.2),.2),'m_lip1s':((1.6,2.1,1.2),.2),'m_hedge':((1.6,1.75,1.3),0),'m_ivy':((1.6,1.75,1.3),0),'m_trellis':((1.5,1.7,1.3),0)}
# stones and earth: lighter cracks, a little brighter (power, light)
STONE={'m_fill1':(.80,1.10),'m_fill3':(.80,1.08),'m_fill4':(.84,1.15),'m_rock':(.80,1.10),'m_path':(.90,1.10),'m_cobble':(.82,1.08),'m_bricks':(.86,1.08),'m_bark':(.84,1.12),'m_cave':(.86,1.05),'m_top4':(.86,1.15)}
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4); un=lambda a:np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def blur(a,r):
    for ax in (0,1):
        o=0
        for k in range(-r,r+1): o=o+np.roll(a,k,ax)*(r+1-abs(k))
        a=o/(r+1)**2
    return a
def plucked(a,top=0):
    """the painted flowers go: real ones stand there now. What is not green is covered with a piece of the same lawn from elsewhere"""
    r,g,b=a[...,0],a[...,1],a[...,2]; m=np.clip((np.maximum(r*1.02,b*1.6)-g)/np.maximum(g,.02)*6,0,1); m=np.clip(blur(m,8)*9,0,1); m=blur(m,3)
    if top: m*=np.clip((np.arange(len(m))/len(m)-top)*12,0,1)[:,None]
    for dx,dy in((377,0),(-140,0),(251,0),(500,0),(77,0)) if top else ((377,211),(-190,333),(251,-420),(500,90)):
        c=np.roll(a,(dy,dx),(0,1)); mc=np.roll(m,(dy,dx),(0,1)); k=(m*(1-mc))[...,None]; a=a*(1-k)+c*k; m=np.minimum(m,mc)
    return a
def stone(src,dst,p,l):
    b=open(src,'rb').read(); z=struct.unpack('<I',b[16:20])[0]; a=lin(np.asarray(Image.open(io.BytesIO(b[20:20+z])).convert('RGB'),float)/255); y=a.mean(-1,keepdims=True); m=y.mean(); o=a*(np.maximum(y,1e-3)/m)**(p-1)*l; save(b,z,o,dst)
def save(b,z,o,dst):
    f=io.BytesIO(); Image.fromarray((np.clip(un(np.clip(o,0,1)),0,1)*255+.5).astype(np.uint8)).save(f,'JPEG',quality=90,subsampling=0); f=f.getvalue(); f+=b'\0'*(-len(f)%4) if z%4==0 else b''; open(dst,'wb').write(b[:16]+struct.pack('<I',len(f))+f+b[20+z:]); print(os.path.basename(dst),len(b),'->',20+len(f)+len(b)-20-z)
def one(src,dst,mul,soft):
    b=open(src,'rb').read(); z=struct.unpack('<I',b[16:20])[0]; a=lin(np.asarray(Image.open(io.BytesIO(b[20:20+z])).convert('RGB'),float)/255)
    if 'grass' in src or 'top1' in src: a=plucked(a)
    if 'lip1' in src: a=plucked(a,.36)
    r,g,bl=a[...,0],a[...,1],a[...,2]; k=np.clip((g-np.maximum(r*.92,bl*1.05))/np.maximum(g,1e-3)*5,0,1); k=blur(k,2)[...,None]
    q=a*(1-soft)+blur(a,6)*soft if soft else a; save(b,z,a*(1-k)+q*np.array(mul)*k,dst)
import concurrent.futures as cf
def job(d,o,n):      # d: 3d or new, o: where to, n: the picture
    k='m_'+n if 'm_'+n in SET or 'm_'+n in STONE else n
    if k in STONE: stone(D+d+'/'+n+'.tx',o+n+'.tx',*STONE[k])
    else: one(D+d+'/'+n+'.tx',o+n+'.tx',*SET[k])
J=[]
for d,o in (('3d',OUT),('new',D+'pcn/')):
    os.makedirs(o,exist_ok=True); J+=[(d,o,n) for k in (*SET,*STONE) for n in {k,k[2:] if k[:2]=='m_' else k} if os.path.exists(D+d+'/'+n+'.tx') and not (d=='3d' and n[:2]!='m_') and open(D+d+'/'+n+'.tx','rb').read(10)[8]==8]
if __name__=='__main__':
    with cf.ProcessPoolExecutor(4) as e: list(e.map(job,*zip(*J)))
