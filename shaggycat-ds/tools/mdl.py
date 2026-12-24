"""Measures the packed models: how low a character comes, and where the middle of it is"""
import numpy as np
S16=lambda v:v-65536 if v&32768 else v
def points(b,l=0):
    """every corner of list l: place, bone"""
    W=np.frombuffer(b,'<u4'); sc=int(W[1])/4096; at,n=int(W[8+l*2]),int(W[9+l*2]); i=at; bone=0; P=[]
    while i<at+n:
        c=int(W[i]); i+=1
        for k in range(4):
            o=c>>8*k&255
            if o==0x14: bone=int(W[i])-2
            elif o==0x23: a,q=int(W[i]),int(W[i+1]); P.append((S16(a&65535)/4096*sc,S16(a>>16)/4096*sc,S16(q&65535)/4096*sc,bone))
            i+={0:0,0x14:1,0x22:1,0x21:1,0x23:2,0x40:1,0x20:1}[o]
    return np.array(P)
def frames(b,a):
    W=np.frombuffer(b,'<u4'); nb,nl=int(W[0]),int(W[2]); at,n=int(W[8+nl*2+a*2]),int(W[9+nl*2+a*2]); f=n&0xffff; return np.frombuffer(b,'<i2',f*nb*12,at*4).reshape(f,nb,4,3)/4096.
def posed(b,a,P=None):
    """all corners in every frame of move a: (frames, corners, 3)"""
    P=points(b) if P is None else P; B=P[:,3].astype(int); F=frames(b,a); return np.einsum('ni,fnij->fnj',np.c_[P[:,:3],np.ones(len(P))],F[:,B])
def lows(b):
    na=int(np.frombuffer(b,'<u4')[4]); P=points(b); o=[]
    for a in range(na): y=posed(b,a,P)[...,1].min(1); f=len(y); o.append([min(f,127)]+[int(np.clip(np.floor(y[int(k*f/16):max(int(k*f/16)+1,int(np.ceil((k+1)*f/16)))].min()*128),-127,127)) for k in range(16)])
    return 'enum { NLOW='+str(na)+' }; static const signed char LOW[NLOW][17]={'+','.join('{'+','.join(map(str,r))+'}' for r in o)+'};'
def body(b): y=posed(b,0)[0][:,1] if np.frombuffer(b,'<u4')[4] else points(b)[:,1]; return int((y.max()+y.min())*2048),int((y.max()-y.min())*2048)
