"""The icons of the modern games: the cat of the game itself before its own painted meadow (new) or its evening roofs (3d): python3 tools/icon_m.py shots_dir res_dir new|3d"""
import sys,os,numpy as np; from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
S,R,K=sys.argv[1:4]; H=os.path.dirname(os.path.abspath(__file__)); n=1024
def cut(k):      # taken before black and before grey: the difference tells what is see-through
    a,b=[np.asarray(Image.open(f'{S}/{k}{i}.png').convert('RGB')).astype(float) for i in(0,1)]; al=np.clip(1-(b-a).mean(2)/200.,0,1); al[al<.03]=0; c=np.clip(a/np.maximum(al,.02)[...,None],0,255); return Image.fromarray(np.dstack([c,al*255]).astype('u1'),'RGBA')
def fit(im,h): b=im.getchannel('A').getbbox(); im=im.crop(b); return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
bg=Image.new('RGB',(n,n),(118,180,236)); t='10' if K=='new' else '20'
for w,x,y,h,bl in((f'far{t}',.10,-.10,1.0,7),(f'mid{t}',.34,.04,1.02,4)):
    f=f'{H}/../art2/{w}.webp'
    if os.path.exists(f): p=Image.open(f).convert('RGBA'); k=n*h/p.height; p=p.resize((int(p.width*k),int(n*h)),Image.LANCZOS); p=p.filter(ImageFilter.GaussianBlur(bl)); x0=int(p.width*x); p=p.crop((x0,0,x0+n,p.height)); bg.paste(p,(0,int(n*y)),p)
bg=ImageEnhance.Color(bg).enhance(1.12); g=np.linspace(0,1,n)[:,None,None]; a=np.asarray(bg).astype(float); a*=1-.38*np.clip(g-.55,0,1)/.45; yy,xx=np.mgrid[0:n,0:n]/n; a+=70*np.exp(-((xx-.5)**2+(yy-.36)**2)/.09)[...,None]; bg=Image.fromarray(np.clip(a,0,255).astype('u1')).convert('RGBA')
cat=fit(cut('cat'),int(n*.93)); x=(n-cat.width)//2-int(n*.03); y=int(n*.085)
sh=Image.new('RGBA',(n,n)); sh.paste((8,14,30,150),(x+14,y+22),cat.getchannel('A').point(lambda v:v*150//255)); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26))); rim=Image.new('RGBA',(n,n)); rim.paste((255,240,200,255),(x-5,y-7),cat.getchannel('A')); bg.alpha_composite(Image.blend(Image.new('RGBA',(n,n),(255,240,200,0)),rim.filter(ImageFilter.GaussianBlur(9)),.75)); bg.alpha_composite(cat,(x,y))
f=fit(cut('fish' if K=='new' else 'gold'),int(n*.30)); fx,fy=n-f.width-int(n*.055),int(n*.69); sh=Image.new('RGBA',(n,n)); sh.paste((8,14,30,170),(fx+8,fy+16),f.getchannel('A')); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); bg.alpha_composite(f,(fx,fy))
def box(d,r): m=Image.new('L',(n,n)); ImageDraw.Draw(m).rounded_rectangle((d,d,n-1-d,n-1-d),r,fill=255); return m
o=Image.new('RGBA',(n,n)); o.paste((4,8,20,150),(0,10),box(34,206).filter(ImageFilter.GaussianBlur(14))); e=np.zeros((n,n,3)); u=(np.linspace(0,1,n)[:,None]+np.linspace(0,1,n)[None])/2
for i in range(3): e[...,i]=np.interp(u,(0,.3,.5,.72,1),[(255,232,255,176,250),(238,176,226,112,214),(176,60,140,24,120)][i])
o.paste(Image.fromarray(e.astype('u1')),(0,0),box(26,206)); o.paste(bg.convert('RGB'),(0,0),box(50,184))
for d,z in(('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)): q=f'{R}/drawable-{d}'; os.makedirs(q,exist_ok=True); o.resize((z,z),Image.LANCZOS).save(q+'/icon.png')
o.resize((512,512),Image.LANCZOS).save(R+'/icon512.png')
