"""The last touch on every palette: stronger colours, deeper shadows that lean to violet, lighter lights. Black, white and hue stay."""
import numpy as np
def vivid(p,sat=1.4,con=.55,tint=1.0):
    p=np.asarray(p,float).reshape(-1,3)/255; L=p@[.299,.587,.114]; C=p-L[:,None]; s=p.max(1)-p.min(1)
    N=L+con*(L-.42)*L*(1-L)*2.2                                       # contrast: both ends stay where they are
    N=np.where(N>L,L+(N-L)*np.clip(1-1.5*s,0,1),N)                       # strong light colours (gold, orange) stay strong
    N=N-.075*np.clip(s*2.2-.9,0,1)*np.clip(L*4-1.6,0,1)*(p[:,0]>p[:,2])      # and get a little deeper, so that they glow against the sky
    k=1+(sat-1)*np.clip(s*6,0,1)*(1.15-.6*s); C=C*k[:,None]           # greys stay grey, pale colours gain the most
    w=(np.clip(1-N*1.7,0,1)*np.clip(L*9,0,1)*np.clip(s*8,0,1)*tint)[:,None]; C=C+w*np.array([.030,-.045,.085])
    hi=np.where(C>0,(1-N[:,None])/np.maximum(C,1e-6),np.where(C<0,N[:,None]/np.maximum(-C,1e-6),9)).min(1); C=C*np.minimum(hi,1)[:,None]   # as strong as the screen allows, without changing the hue
    return np.clip(N[:,None]+C,0,1)*255
