# icon.py picture.ppm out-folder : the app's icon, from a picture taken by the game itself (built with -DICON): round corners, a light frame, a soft edge
import sys,os; from PIL import Image,ImageDraw,ImageFilter
s=1536; p=Image.open(sys.argv[1]).convert('RGB').resize((s,s),Image.LANCZOS); C=(255,255,255) if len(sys.argv)<4 else tuple(int(sys.argv[3][i:i+2],16) for i in(0,2,4))
def box(d,r): m=Image.new('L',(s,s)); ImageDraw.Draw(m).rounded_rectangle((d,d,s-1-d,s-1-d),r,fill=255); return m
o=Image.new('RGBA',(s,s)); sh=box(60,300).filter(ImageFilter.GaussianBlur(20)); o.paste((10,20,60,170),(0,14),sh.point(lambda v:v*2//3)); o.paste(C+(255,),(0,0),box(44,290)); q=p.resize((s-176,s-176),Image.LANCZOS); t=Image.new('RGB',(s,s)); t.paste(q,(88,88)); o.paste(t,(0,0),box(88,250))
for d,n in(('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144)): f=f'{sys.argv[2]}/drawable-{d}'; os.makedirs(f,exist_ok=True); o.resize((n,n),Image.LANCZOS).save(f+'/icon.png')
o.resize((512,512),Image.LANCZOS).save(sys.argv[2]+'/icon512.png')
