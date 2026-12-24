"""Letters and small pictures for the 3DS versions."""
import hd,kit,assets,cast3,props,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
H=os.path.dirname(os.path.abspath(__file__))
CHARS="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?.-':,/+%&()><*"
def field(draw,w,h,k=8):
    """signed distance in dots, inside positive; draw(d,k) paints white on a picture k times as large"""
    im=Image.new('L',(w*k,h*k),0); draw(ImageDraw.Draw(im),k); a=np.asarray(im)>127; d=(edt(a)-edt(~a))/k; return d.reshape(h,k,w,k).mean((1,3))
def font(out,hdr):
    k=8; f=ImageFont.truetype(H+'/font/lilita-one.woff',200); b=f.getbbox('H'); size=200*24*k/(b[3]-b[1]); f=ImageFont.truetype(H+'/font/lilita-one.woff',size); base=f.getbbox('H')[1]; W=[f.getbbox(c) for c in CHARS]; L=np.zeros((512,512)); A=np.zeros((512,512)); x=6; y=8; G=[]      # rows far enough apart that no letter ever shows the edge of the one below it
    for c,q in zip(CHARS,W):
        w=int(np.ceil((q[2]-q[0])/k)); 
        if x+w+6>512: x=6; y+=44
        d=field(lambda d,k:d.text((6*k-q[0],5*k-base),c,font=f,fill=255),w+12,34,k); g=(slice(y-5,y+29),slice(x-6,x+w+6)); s=np.clip(d+.5,0,1); o=np.clip(d+3.4,0,1); v=np.linspace(1.04,.84,34)[:,None].clip(0,1)
        A[g]=np.maximum(A[g],s); L[g]=1; g=(slice(y+251,y+285),g[1]); A[g]=np.maximum(A[g],o); L[g]=np.where(o>0,np.maximum(L[g],.14*(1-s)+v*s),L[g]); G.append((x,y,w)); x+=w+11
    assert y<=150,y; cx,cy,r=480,216,16; Y,X=np.mgrid[0:512,0:512]+.5; d=np.hypot(X-cx,Y-cy); m=d<r+2; assert not A[m].any(),'disc'; A=np.where(m,np.clip(r-d+.5,0,1),A); L=np.where(m,1,L)
    i=edt(A<=0,return_distances=False,return_indices=True); L=L[i[0],i[1]]; assets.tex(out,np.stack([L*255]*3+[A*255],-1),128,128,'la8'); esc=CHARS.replace('\\','\\\\').replace('"','\\"')
    assets.write(hdr,('#pragma once\n#define FONTSTR "%s"\nstatic const struct { short x, y, w; } GLY[] = { %s };\n#define DISC_X %d\n#define DISC_Y %d\n#define DISC_R %d\n'%(esc,', '.join('{ %d, %d, %d }'%g for g in G),cx,cy,r-1)).encode()); return A,L
def rim(im,w=1.7,col=(38,30,66)):
    """a dark line round a picture, h w 4 0..1"""
    a=im[...,3]; d=edt(a<.5)-edt(a>=.5); o=np.clip(w+.5-d,0,1); return np.concatenate([im[...,:3]*a[...,None]+np.array(col)/255*(1-a[...,None]),np.maximum(o,a)[...,None]],-1)
def heart(col,n=64):
    k=4; Y,X=(np.mgrid[0:n*k,0:n*k]+.5)/(n*k); x,y=(X-.5)*2.45,(.56-Y)*2.5; q=(x*x+y*y-1)**3-x*x*y**3<0; q=q.reshape(n,k,n,k).mean((1,3)); d=edt(q>.5); Y,X=(np.mgrid[0:n,0:n]+.5)/n; c=np.array(col)/255.; b=np.clip(d/9,0,1)[...,None]; s=np.clip(1.15-Y*.75,0,1.1)[...,None]; rgb=c*(.62+.38*b)*s+.10; g=np.exp(-(((X-.33)/.10)**2+((Y-.30)/.075)**2)*1.2)[...,None]; return np.concatenate([np.clip(rgb+g*.75,0,1),q[...,None]],-1)
def clock(n=64):
    im=Image.new('RGBA',(n*4,n*4)); d=ImageDraw.Draw(im); c=n*2; e=lambda r,f:d.ellipse((c-r*4,c-r*4,c+r*4,c+r*4),fill=f); e(25,(240,96,64,255)); e(20,(255,250,236,255))
    for i in range(12): a=i*np.pi/6; x,y=np.sin(a),np.cos(a); d.line((c+x*62,c-y*62,c+x*74,c-y*74),fill=(110,96,140,255),width=6)
    d.line((c,c,c,c-56),fill=(48,40,80,255),width=12); d.line((c,c,c+38,c+18),fill=(48,40,80,255),width=12); d.ellipse((c-10,c-10,c+10,c+10),fill=(240,96,64,255)); q=np.asarray(im,float)/255; q[...,:3]*=q[...,3:]; q=q.reshape(n,4,n,4,4).mean((1,3)); q[...,:3]/=np.maximum(q[...,3:],1e-6); return q
def lock(n=64):
    im=Image.new('RGBA',(n*4,n*4)); d=ImageDraw.Draw(im); d.arc((76,34,180,150),180,360,fill=(196,200,220,255),width=22); d.rectangle((76,90,97,128),fill=(196,200,220,255)); d.rectangle((159,90,180,128),fill=(168,172,200,255)); d.rounded_rectangle((52,112,204,222),18,fill=(224,144,24,255)); d.rounded_rectangle((52,112,204,206),18,fill=(248,196,64,255)); d.rounded_rectangle((62,120,194,150),12,fill=(255,226,136,255)); d.ellipse((110,142,146,178),fill=(72,44,40,255)); d.polygon([(121,166),(135,166),(141,202),(115,202)],fill=(72,44,40,255)); q=np.asarray(im,float)/255; q[...,:3]*=q[...,3:]; q=q.reshape(n,4,n,4,4).mean((1,3)); q[...,:3]/=np.maximum(q[...,3:],1e-6); return q
def pics():
    N=64; o=[]; it={f:getattr(props,f) for f in('fish','gold','milk','yarn','tuna')}
    for i,(n,f) in enumerate(it.items()): m,p=assets.one(f,64,64) if n!='tuna' else assets.one(f,128,128); im=assets.look(m,p,54,54,{'fish':90,'gold':90}.get(n,20),14 if i>1 else 4); o.append(np.pad(im,((5,5),(5,5),(0,0))))
    m,p=assets.one(cast3.cat,256,256); at=[a for a in m.anims][0][0]; b=m.names.index('head') if 'head' in m.names else 0; im=assets.look(m,p,58,58,0,4,anim=at,frame=0,zoom=56,at=(0,1.16,.42)); o.append(np.pad(im,((3,3),(3,3),(0,0)))); return o
def icons(out):
    pale=lambda q:np.concatenate([(q[...,:3].mean(-1,keepdims=True)*.42+.50)*np.array([.86,.82,.80]),q[...,3:]],-1)
    o=pics()+[heart((236,40,64)),heart((104,100,136)),clock(),lock()]; o.append(pale(o[1])); S=np.zeros((256,256,4))
    for i,q in enumerate(o): S[i//4*64:i//4*64+64,i%4*64:i%4*64+64]=rim(q)
    i=edt(S[...,3]<=0,return_distances=False,return_indices=True); c=S[i[0],i[1],:3]; assets.tex(out,np.concatenate([c,S[...,3:]],-1)*255,64,64,'rgba8'); return S
if __name__=='__main__':
    o=sys.argv[1]; A,L=font(o+'/font.tx',o+'/ui_gen.h'); I=icons(o+'/icons.tx'); bg=np.array([90,150,220])/255.; f=np.array([1,.85,.28]); a=np.kron(A,np.ones((2,2)))[...,None]; l=np.kron(L,np.ones((2,2)))[...,None]; F=bg*(1-a)+l*f*a; J=np.kron(I,np.ones((2,2,1))); J=bg*(1-J[...,3:])+J[...,:3]*J[...,3:]; Image.fromarray(np.uint8(np.concatenate([F,np.pad(J,((0,0),(0,512),(0,0)))],0).clip(0,1)*255)).save(o+'/look.png')
