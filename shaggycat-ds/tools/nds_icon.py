"""The little pictures in the DS menu: 32 x 32, 16 colours. python3 tools/nds_icon.py"""
import os,numpy as np
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__)); cat=Image.open(H+'/icons.png').convert('RGBA').crop((200,20,240,60)); cat=cat.crop(cat.getbbox())
for d,top,bot in(('new','58b4f8','80ccff'),('3d','ffc818','f8a010')):
    h=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float); g=(np.arange(128)>64)[:,None,None]*1.; im=Image.fromarray(np.uint8(np.broadcast_to(h(top)*(1-g)+h(bot)*g,(128,128,3)))).convert('RGBA'); m=Image.new('L',(128,128)); ImageDraw.Draw(m).rounded_rectangle((0,0,127,127),22,fill=255); im.putalpha(m)
    if d=='new': ImageDraw.Draw(im).rectangle((0,100,127,127),fill=(60,190,50,255)); im.putalpha(m)
    im=im.resize((32,32),Image.LANCZOS); c=cat.resize((26,int(26*cat.height/cat.width)),Image.LANCZOS); im.alpha_composite(c,(3,5 if d=='new' else 1))
    if d=='3d':
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11); ImageDraw.Draw(im).text((9,20),'3D',font=f,fill=(255,255,255,255),stroke_width=1,stroke_fill=(24,32,96,255))
    a=np.asarray(im); k=a[...,3]>127; q=Image.fromarray(a[...,:3]).quantize(15,method=2,kmeans=3,dither=0); p=[255,0,255]+q.getpalette()[:45]; o=Image.fromarray(np.where(k,np.asarray(q)+1,0).astype(np.uint8)); o.putpalette((p+[0]*48)[:48]); o.save(f'{H}/../{d}/icon.gif',transparency=0); o.convert('RGB').resize((256,256),0).save(f'/tmp/icon_{d}.png') if os.environ.get('SHOW') else 0
