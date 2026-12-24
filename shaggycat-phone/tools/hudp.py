"""Letters, small pictures and the painted buttons of the phone versions."""
import phone,os,sys
import hd,kit,assets,cast3,props
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as G
import hud
CHARS="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.-':,/+%&()><*"; LH=64; FONT=phone.D3+'/font/lilita-one.woff'
def font(out,hdr):
    k=4; f=ImageFont.truetype(FONT,200); b=f.getbbox('H'); f=ImageFont.truetype(FONT,200*LH*k/(b[3]-b[1])); base=f.getbbox('H')[1]; N=1024; L=np.zeros((N,N)); A=np.zeros((N,N)); m=13; x=m+2; y=m+2; G_=[]; H=LH+2*m
    for c in CHARS:
        q=f.getbbox(c); w=int(np.ceil((q[2]-q[0])/k))
        if x+w+m+2>N-0: x=m+2; y+=H+4
        d=hud.field(lambda d,k:d.text((m*k-q[0],m*k-base),c,font=f,fill=255),w+2*m,H,k); s=np.clip(d+.5,0,1); o=np.clip(d+7.6,0,1); v=np.linspace(1.03,.86,H)[:,None].clip(0,1); g=(slice(y-m,y-m+H),slice(x-m,x+w+m))
        A[g]=np.maximum(A[g],s); L[g]=1; g=(slice(y-m+512,y-m+512+H),g[1]); A[g]=np.maximum(A[g],o); L[g]=np.where(o>0,np.maximum(L[g],.13*(1-s)+v*s),L[g]); G_.append((x,y,w)); x+=w+2*m+2
    print('letters end at',y+H); cx,cy,r=960,456,48; Y,X=np.mgrid[0:N,0:N]+.5; d=np.hypot(X-cx,Y-cy); q=d<r+2; assert not A[q].any(),'disc'; A=np.where(q,np.clip(r-d+.5,0,1),A); L=np.where(q,1,L)
    i=edt(A<=0,return_distances=False,return_indices=True); L=L[i[0],i[1]]; phone.tex(out,np.stack([L*255]*3+[A*255],-1),256,256,'la'); esc=CHARS
    phone.write(hdr,('#pragma once\n#define LH %d\n#define FONTSTR "%s"\nstatic const struct { short x, y, w; } GLY[] = { %s };\n#define DISC_X %d\n#define DISC_Y %d\n#define DISC_R %d\n'%(LH,esc,', '.join('{ %d, %d, %d }'%g for g in G_),cx,cy,r-1)).encode()); return A,L
def pics():
    o=[]
    for i,n in enumerate(('fish','gold','milk','yarn','tuna')): z=256; m,p=assets.one(getattr(props,n),z,z); im=assets.look(m,p,108,108,{'fish':90,'gold':90}.get(n,20),14 if i>1 else 4); o.append(np.pad(im,((10,10),(10,10),(0,0))))
    m,p=assets.one(cast3.cat,512,512); at=[a for a in m.anims][0][0]; im=assets.look(m,p,116,116,0,4,anim=at,frame=0,zoom=112,at=(0,1.16,.42)); o.append(np.pad(im,((6,6),(6,6),(0,0)))); return o
def icons(out):
    pale=lambda q:np.concatenate([(q[...,:3].mean(-1,keepdims=True)*.42+.50)*np.array([.86,.82,.80]),q[...,3:]],-1); up=lambda q:np.asarray(Image.fromarray(np.uint8(np.clip(q,0,1)*255)).resize((128,128),Image.LANCZOS),float)/255
    o=pics()+[hud.heart((246,40,70),128),hud.heart((104,100,136),128),up(hud.clock(64)),up(hud.lock(64))]; o.append(pale(o[1])); S=np.zeros((512,512,4))
    for i,q in enumerate(o): S[i//4*128:i//4*128+128,i%4*128:i%4*128+128]=hud.rim(q,3.2)
    i=edt(S[...,3]<=0,return_distances=False,return_indices=True); c=S[i[0],i[1],:3]; phone.tex(out,np.concatenate([c,S[...,3:]],-1)*255,128,128,'rgba'); return S
def buttons(out):
    """cells of 256 dots: 0 a glass button (white: it is tinted), 1 an arrow, 2 jump, 3 a paw, 5 a knob, 6 A, 7 B, 4 pause, 8 down with a bang, 9 a map"""
    S=np.zeros((1024,1024,4)); S[...,:3]=1; y,x=(np.mgrid[0:256,0:256]+.5)/128-1; r=np.hypot(x,y); aa=lambda d:np.clip(d*128+.5,0,1)
    def put(k,al,l=None): j,i=k//4*256,k%4*256; S[j:j+256,i:i+256,:3]=np.clip(np.ones((256,256)) if l is None else l,0,1)[...,None]; S[j:j+256,i:i+256,3]=al
    shine=np.exp(-((x/.62)**2+((y+.52)/.26)**2)*1.3); put(0,aa(.955-r)*np.where(r>.86,1.,.80+.12*shine),np.where(r>.86,1.,.80-.16*y+.38*shine)*1.)
    def glyph(f): im=Image.new('L',(1024,1024),0); f(ImageDraw.Draw(im)); a=np.asarray(im,float).reshape(256,4,256,4).mean((1,3))/255; d=edt(a>.5)-edt(a<=.5); return a,d
    def g(k,f): a,d=glyph(f); o=np.clip(d+9,0,1)*.8; put(k,np.maximum(a,o),np.where(d>0,np.clip(1.02-.10*y,0,1),.10))
    P=lambda d,p,w=60:(d.polygon(p,fill=255),d.line(p+p[:2],fill=255,width=w,joint='curve'),[d.ellipse((a-w/2,b-w/2,a+w/2,b+w/2),fill=255) for a,b in p])
    g(1,lambda d:P(d,[(512,300),(760,660),(264,660)],90)); g(2,lambda d:(P(d,[(512,200),(780,500),(244,500)],80),d.rounded_rectangle((400,480,624,820),40,fill=255)))
    g(3,lambda d:(d.ellipse((300,480,724,840),fill=255),[d.ellipse((a-88,b-116,a+88,b+116),fill=255) for a,b in((220,440),(410,280),(614,280),(804,440))]))
    g(4,lambda d:[d.rounded_rectangle((a,250,a+170,774),50,fill=255) for a in(290,564)]); put(5,aa(.93-r)*np.where(r>.78,1.,.86),np.where(r>.78,1.,.86-.12*y+.3*shine))
    g(8,lambda d:(P(d,[(512,640),(760,380),(264,380)],80),d.rounded_rectangle((410,190,614,420),40,fill=255),d.rounded_rectangle((212,740,812,832),46,fill=255)))
    g(9,lambda d:[d.polygon(q,fill=255) for q in([(200,290),(384,220),(384,734),(200,804)],[(420,220),(604,290),(604,804),(420,734)],[(640,290),(824,220),(824,734),(640,804)])])
    F=ImageFont.truetype(FONT,640)
    for k,c in((6,'A'),(7,'B')): b=F.getbbox(c); g(k,lambda d:d.text((512-(b[0]+b[2])/2,512-(b[1]+b[3])/2),c,font=F,fill=255))
    phone.tex(out,S*255,256,256,'la'); return S
if __name__=='__main__':
    o=sys.argv[1]; A,L=font(o+'/font.tx',o+'/ui_gen.h'); I=icons(o+'/icons.tx'); B=buttons(o+'/buttons.tx'); bg=np.array([90,150,220])/255.
    W=np.ones((1536,1536,3))*bg; f=lambda c,a:W; q=np.stack([L]*3+[A],-1); W[:1024,:1024]=bg*(1-q[...,3:])+q[...,:3]*q[...,3:]*np.array([1,.85,.28]); W[1024:,:1024]=bg*(1-B[:512,:,3:])+B[:512,:,:3]*B[:512,:,3:]; W[:512,1024:]=bg*(1-I[...,3:])+I[...,:3]*I[...,3:]; Image.fromarray(np.uint8(W.clip(0,1)*255)).save(o+'/look.png')
