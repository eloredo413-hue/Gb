"""Letters, small pictures and buttons of the modern versions: python3 hudm.py hud_dir shots_dir -> modern/new, modern/gen/ui_gen.h. hud_dir: from art/hudart.py and goldlogo.py; shots_dir: name0.png name1.png, the same thing before black and before grey"""
import phone,os,sys,hud
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as G
HP=os.path.dirname(os.path.abspath(__file__)); R=HP+'/../modern/new/'; HD=HP+'/../modern/gen/'; FONT=HP+'/font/nunito-black.woff'
CHARS="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.-':,/+%&()><*"; LH=64
def font():
    """white letters; below them the same ones with a soft dark halo that keeps them legible before anything"""
    k=4; f=ImageFont.truetype(FONT,200); b=f.getbbox('H'); f=ImageFont.truetype(FONT,200*LH*k/(b[3]-b[1])); base=f.getbbox('H')[1]; N=1024; L=np.zeros((N,N)); A=np.zeros((N,N)); m=13; x=m+2; y=m+2; Q=[]; H=LH+2*m
    for c in CHARS:
        q=f.getbbox(c); w=int(np.ceil((q[2]-q[0])/k))
        if x+w+m+2>N: x=m+2; y+=H+4
        d=hud.field(lambda d,k:d.text((m*k-q[0],m*k-base),c,font=f,fill=255),w+2*m,H,k)+.6; s=np.clip(d+.5,0,1); h=np.clip(np.exp(-(np.clip(-d,0,None)/6.0)**2)*.80-.02,0,1); h=np.maximum(h,np.roll(h,2,0)*.96); e=np.minimum(np.arange(H),np.arange(H)[::-1])[:,None]; e2=np.minimum(np.arange(w+2*m),np.arange(w+2*m)[::-1])[None]; h=h*np.clip(np.minimum(e,e2)/4,0,1); a=s+(1-s)*h; v=np.linspace(1.02,.90,H)[:,None].clip(0,1); g=(slice(y-m,y-m+H),slice(x-m,x+w+m)); A[g]=np.maximum(A[g],s); L[g]=1; g=(slice(y-m+512,y-m+512+H),g[1]); A[g]=np.maximum(A[g],a); L[g]=np.where(a>0,s*v/np.maximum(a,1e-3)+.02,L[g]); Q.append((x,y,w)); x+=w+2*m+2
    print('letters end at',y+H); assert y+H<405 or not A[404:510,908:1012].any(); cx,cy,r=960,456,48; Y,X=np.mgrid[0:N,0:N]+.5; d=np.hypot(X-cx,Y-cy); q=d<r+2; assert not A[q].any(),'disc'; A=np.where(q,np.clip(r-d+.5,0,1),A); L=np.where(q,1,L); i=edt(A<=0,return_distances=False,return_indices=True); L=L[i[0],i[1]]
    phone.tex(R+'font.tx',np.stack([L.clip(0,1)*255]*3+[A*255],-1),256,256,'la'); phone.write(HD+'ui_gen.h',('#pragma once\n#define LH %d\n#define FONTSTR "%s"\nstatic const struct { short x, y, w; } GLY[] = { %s };\n#define DISC_X %d\n#define DISC_Y %d\n#define DISC_R %d\n'%(LH,CHARS,', '.join('{ %d, %d, %d }'%g for g in Q),cx,cy,r-1)).encode())
def cut(d,n,g=200/255.):
    """what is solid shows the same before both"""
    a,b=[np.asarray(Image.open(f'{d}/{n}{i}.png').convert('RGB'),float)/255 for i in(0,1)]; al=1-np.clip((b-a).mean(-1)/max((b-a).mean(-1).max(),.1),0,1); al=np.clip((al-.04)/.92,0,1); c=np.clip(a/np.maximum(al,.05)[...,None],0,1); return np.concatenate([c,al[...,None]],-1)
def fit(q,z=256,m=14):
    a=q[...,3]>.1; r=np.where(a.any(1))[0]; c=np.where(a.any(0))[0]; q=q[r[0]:r[-1]+1,c[0]:c[-1]+1]; h,w=q.shape[:2]; k=(z-2*m)/max(h,w); p=q.copy(); p[...,:3]*=p[...,3:]; im=np.stack([np.asarray(Image.fromarray(np.float32(p[...,i])).resize((max(1,round(w*k)),max(1,round(h*k))),Image.LANCZOS)) for i in range(4)],-1).clip(0,1); o=np.zeros((z,z,4)); y,x=(z-im.shape[0])//2,(z-im.shape[1])//2; o[y:y+im.shape[0],x:x+im.shape[1]]=im; o[...,:3]/=np.maximum(o[...,3:],1e-3); return o.clip(0,1)
def halo(q,r=5.,k=.62):
    a=q[...,3]; h=np.clip(G(np.float64(a>.4),r)*1.7,0,1)*k; h=np.maximum(h,np.roll(h,4,0)*.95); n=a+(1-a)*h; return np.concatenate([q[...,:3]*(a/np.maximum(n,1e-4))[...,None],n[...,None]],-1)
def icons(H,T):
    o=[fit(cut(T,n)) for n in('fish','gold','milk','yarn','tuna','cat')]+[fit(np.asarray(Image.open(f'{H}/{n}.png').convert('RGBA'),float)/255) for n in('heart','heart0','clock','lock')]; g=o[1]; l=g[...,:3].mean(-1,keepdims=True); o.append(np.concatenate([np.clip(l*.55+.10,0,1)*np.array([.80,.88,1.05]),g[...,3:]*.80],-1).clip(0,1)); S_=np.zeros((1024,1024,4))
    for i,q in enumerate(o): S_[i//4*256:i//4*256+256,i%4*256:i%4*256+256]=halo(q)
    phone.tex(R+'icons.tx',S_*255,128,128,'rgba'); return S_
def buttons():
    """clear glass: a bright edge, a soft light above, hardly anything between. the cells are those of hudp.py"""
    S_=np.zeros((1024,1024,4)); S_[...,:3]=1; y,x=(np.mgrid[0:256,0:256]+.5)/128-1; r=np.hypot(x,y); aa=lambda d:np.clip(d*128+.5,0,1)
    def put(k,al,l=None): j,i=k//4*256,k%4*256; S_[j:j+256,i:i+256,:3]=np.clip(np.ones((256,256)) if l is None else l,0,1)[...,None]; S_[j:j+256,i:i+256,3]=np.clip(al,0,1)
    ring=np.exp(-((r-.905)/.028)**2); inner=np.clip((r-.55)/.36,0,1)**2; shine=np.exp(-((x/.60)**2+((y+.50)/.24)**2)*1.4); body=aa(.945-r)
    put(0,body*np.maximum(.46+.20*inner+.16*shine,ring*(.75+.25*np.clip(-y,0,1))),.62+.30*shine+.38*ring-.10*y); put(5,aa(.93-r)*np.maximum(.62+.2*shine,ring),.80+.2*shine-.12*y+.2*ring)
    def glyph(f): im=Image.new('L',(1024,1024),0); f(ImageDraw.Draw(im)); a=np.asarray(im,float).reshape(256,4,256,4).mean((1,3))/255; d=edt(a>.5)-edt(a<=.5); return a,d
    def g(k,f): a,d=glyph(f); h=np.exp(-(np.clip(-d,0,None)/8.)**2)*.42; n=a+(1-a)*h; put(k,n,a*np.clip(1.0-.06*y,0,1)/np.maximum(n,1e-3))
    P=lambda d,p,w=60:(d.polygon(p,fill=255),d.line(p+p[:2],fill=255,width=w,joint='curve'),[d.ellipse((a-w/2,b-w/2,a+w/2,b+w/2),fill=255) for a,b in p])
    g(1,lambda d:(d.line([(272,640),(512,384),(752,640)],fill=255,width=100,joint='curve'),[d.ellipse((a-50,b-50,a+50,b+50),fill=255) for a,b in((272,640),(752,640),(512,384))])); g(2,lambda d:(P(d,[(512,220),(760,490),(264,490)],80),d.rounded_rectangle((416,470,608,810),50,fill=255)))
    g(3,lambda d:(d.ellipse((310,480,714,820),fill=255),[d.ellipse((a-84,b-112,a+84,b+112),fill=255) for a,b in((226,446),(412,290),(612,290),(798,446))])); g(4,lambda d:[d.rounded_rectangle((a,270,a+140,754),60,fill=255) for a in(320,564)])
    g(8,lambda d:(P(d,[(512,640),(750,390),(274,390)],80),d.rounded_rectangle((420,200,604,420),50,fill=255),d.rounded_rectangle((222,742,802,826),42,fill=255))); g(9,lambda d:[d.polygon(q,fill=255) for q in([(200,290),(384,220),(384,734),(200,804)],[(420,220),(604,290),(604,804),(420,734)],[(640,290),(824,220),(824,734),(640,804)])])
    F=ImageFont.truetype(FONT,620)
    for k,c in((6,'A'),(7,'B')): b=F.getbbox(c); g(k,lambda d:d.text((512-(b[0]+b[2])/2,512-(b[1]+b[3])/2),c,font=F,fill=255))
    phone.tex(R+'buttons.tx',S_*255,256,256,'la'); return S_
if __name__=='__main__':
    H,T=sys.argv[1:3]; os.makedirs(HD,exist_ok=True); font(); I=icons(H,T); B=buttons(); [phone.tex(f'{R}{o}.tx',np.asarray(Image.open(f'{H}/{n}.png').convert('RGBA'),float),256,128,'rgba') for n,o in(('logo_new','logo'),('logo_3d','logo3'))]
    bg=np.array([.30,.45,.62]); W=np.ones((1024,2048,3))*bg; W[:,:1024]=bg*(1-I[...,3:])+I[...,:3]*I[...,3:]; W[:,1024:]=bg*(1-B[...,3:])+B[...,:3]*B[...,3:]; Image.fromarray(np.uint8(W.clip(0,1)*255)).save(os.environ.get('SHOW','/tmp/hud.png'))
