"""The icons of the modern games: the cat of the game itself, photographed in the game: python3 tools/icon_m.py picture x y size res_dir [preview]   (x y size: the square to cut out, 0..1 of the picture's width)"""
import sys,os,numpy as np; from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
f,x,y,s,R=sys.argv[1:6]; im=Image.open(f).convert('RGB'); x,y,s=[int(float(v)*im.width) for v in(x,y,s)]; n=1024; a=im.crop((x,y,x+s,y+s)).resize((n,n),Image.LANCZOS)
yy,xx=np.mgrid[0:n,0:n]/n; far=np.clip((.42-yy)/.16,0,1)[...,None]; q=np.asarray(a,float); q=np.asarray(ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.14)).enhance(1.12).filter(ImageFilter.UnsharpMask(3,45,2)),float); q*=(1-.55*np.clip(np.hypot(xx-.5,yy-.52)-.42,0,1)/.3)[...,None]; a=Image.fromarray(np.uint8(np.clip(q,0,255))).convert('RGBA')
k=4; m=Image.new('L',(n*2,n*2),0); ImageDraw.Draw(m).rounded_rectangle((28,28,2*n-29,2*n-29),2*n*.215,fill=255); m=m.resize((n,n),Image.LANCZOS); a.putalpha(m)
g=Image.new('L',(n*2,n*2),0); ImageDraw.Draw(g).rounded_rectangle((38,38,2*n-39,2*n-39),2*n*.21,outline=150,width=16); g=g.resize((n,n),Image.LANCZOS); w=Image.new('RGBA',(n,n),(255,246,224,0)); w.putalpha(g); a=Image.alpha_composite(a,w)
for d,p in dict(mdpi=48,hdpi=72,xhdpi=96,xxhdpi=144,xxxhdpi=192).items(): os.makedirs(f'{R}/drawable-{d}',exist_ok=True); a.resize((p,p),Image.LANCZOS).save(f'{R}/drawable-{d}/icon.png',optimize=True)
if len(sys.argv)>6: a.save(sys.argv[6])
