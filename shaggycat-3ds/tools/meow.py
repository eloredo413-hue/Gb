"""The voice of the cat: a real one, recorded ("Cat Meow 1", Pixabay sound library, free to use in works like this). Everything he says is made from that one meow, played faster or slower."""
import os,wave,numpy as np
SR=32000
def cat():
    w=wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cat.wav')); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
def said(speed=((0,1),(1,1)),part=(0,1),loud=((0,1),(1,1))):
    """speed: how fast (and so how high) over the recording; part: from where to where; loud: over what is heard"""
    x=cat(); n=len(x); a,b=part[0]*n,part[1]*(n-2); u=np.linspace(0,1,4000); s=np.interp(u,*zip(*speed)); t=np.concatenate([[0],np.cumsum((b-a)/3999/((s[1:]+s[:-1])/2))]); m=int(t[-1]); p=np.interp(np.arange(m),t,a+(b-a)*u)      # where in the recording each moment is
    up=4; from_=np.fft.rfft(x); X=np.fft.irfft(np.concatenate([from_,np.zeros((up-1)*n//2+up)])[:up*n//2+1],up*n)*up if s.max()<=1.02 else None
    if X is None: k=s.max(); f=np.fft.rfftfreq(n,1/SR); X=np.fft.irfft(np.concatenate([from_*np.clip((15400/k-f)/800,0,1),np.zeros((up-1)*n//2+up)])[:up*n//2+1],up*n)*up      # nothing folds back when it is played faster
    o=np.interp(p*up,np.arange(len(X)),X)*np.interp(np.linspace(0,1,m),*zip(*loud)); f=min(m//4,200); o[:f]*=np.linspace(0,1,f); g=min(m//4,1600); o[-g:]*=np.linspace(1,0,g)**1.3; return o/np.abs(o).max()
def meow(): return said()
def hurt(k=1.): return said(((0,1.20*k),(.3,1.36*k),(1,1.04*k)),(.12,.86),((0,1),(.45,1),(1,.55)))
def dying(): return said(((0,1.08),(.35,1.),(1,.70)))
