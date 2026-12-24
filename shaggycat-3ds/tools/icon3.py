"""The games' icons for the HOME Menu, 48 x 48: icon3.py 3d|new OUT.png"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import hd,cast3,assets,scenery3d as S3,scene3,numpy as np
from PIL import Image,ImageFilter
Z=768
def over(a,b): return a*(1-b[...,3:])+b[...,:3]*b[...,3:]
def halo(im,r,c,al=1.):      # a rim round a cut-out picture
    a=Image.fromarray(np.uint8(im[...,3]*255)).filter(ImageFilter.MinFilter(17)).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MaxFilter(r*2+1)).filter(ImageFilter.GaussianBlur(3)); a=np.asarray(a)/255.
    return np.dstack([np.ones(a.shape+(3,))*c,a*al])
def move(im,x,y): return np.roll(np.roll(im,int(x),1),int(y),0)
def pic(f,s,notail=0,**k):
    for z in s:
        try: m,p=assets.one(f,*z); break
        except ValueError: pass
    if notail:      # only the face matters here
        for L in m.lists.values(): L[:]=[q for q in L if np.asarray(q['P'])[...,2].mean()>-.45]
    return assets.look(m,p,Z,Z,SS=2,**k)
def make(which):
    y,x=np.mgrid[0:Z,0:Z]/Z; X,Y=x-.5,y-.55; a=np.arctan2(Y,X)
    A,B=((np.array([.18,.52,.95]),np.array([.62,.88,1.])) if which=='3d' else (np.array([.96,.42,.10]),np.array([1.,.84,.30])))
    t=np.clip(np.hypot(X,Y)/.75,0,1)[...,None]; c=B*(1-t)+A*t; ray=(np.sin(a*12)>0)[...,None]*.10; c=c+ray*(1-t*.6)
    if which=='3d':      # a green hill below
        h=.80+.10*(X*2)**2; g=np.clip((y-h)*90,0,1)[...,None]; c=c*(1-g)+(np.array([.36,.80,.22])-(y-h)[...,None]*np.array([.9,1.2,.5]))*g
    cat=pic(cast3.cat,((128,128),(128,256),(256,256)),notail=1,yaw=13 if which=='3d' else -13,pitch=2,zoom=Z*.76,at=(0,1.10,.2))
    f=halo(cat,20,1.); c=over(c,f); c=over(c,cat)
    d=np.abs(np.dstack([x-.5,y-.5])).max(-1); r=.13; q=np.abs(np.dstack([x-.5,y-.5]))-(.5-r); sd=np.hypot(*np.moveaxis(np.maximum(q,0),2,0))+np.minimum(q.max(-1),0)-r
    k=np.clip((sd+.045)*90,0,1)[...,None]; gold=np.array([1.,.86,.36])*(1-y[...,None])+np.array([.93,.56,.08])*y[...,None]; c=c*(1-k)+gold*k
    k=np.clip(1-np.abs(sd+.045)*70,0,1)[...,None]; c=c*(1-k*.6)+np.array([.45,.22,.02])*k*.6
    return Image.fromarray(np.uint8(np.clip(c,0,1)*255))
if __name__=='__main__':
    i=make(sys.argv[1]); i=i.resize((48,48),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.7,60,0)); i.save(sys.argv[2])
