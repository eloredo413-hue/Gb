"""Does anything on the map stand inside something else, or over the edge? Every model cut into slices, the outline of each slice against those of its neighbours: python3 tools/mapcheck.py"""
import sys,json,math,numpy as np
from scipy.spatial import ConvexHull
import mapmodels
SP=math.sin(math.radians(42)); D=mapmodels.load(); H=.25
def slices(n,x,y,s,yaw):
    a=math.radians(yaw); c,d=math.cos(a),math.sin(a); o={}; up=.72 if n[-1]=='+' else 0
    for q in D[n.rstrip('+')]:
        P=q['P']*s; I=np.linspace(0,1,7); Q=[]
        for j in range(P.shape[0]-1):
            for u in I: Q.append(P[j]*(1-u)+P[j+1]*u)
        Q=np.concatenate(Q); X=(x-256)/16+Q[:,0]*c+Q[:,2]*d; Z=(y-128)/16/SP-Q[:,0]*d+Q[:,2]*c; k=np.floor((Q[:,1]+up-.01*(up==0))/H+.12*(up>0)+1e-6).astype(int)
        for i in np.unique(k): o.setdefault(i,[]).append(np.c_[X,Z][k==i])
    R={}
    for i,v in o.items():
        v=np.concatenate(v)
        if len(v)>3 and np.ptp(v[:,0])>.01 and np.ptp(v[:,1])>.01: R[i]=v[ConvexHull(v,qhull_options='QJ').vertices]
    return R
def deep(A,B):
    """how far two outlines reach into each other (0: apart)"""
    m=9.
    for P in(A,B):
        e=np.roll(P,-1,0)-P; n=np.c_[e[:,1],-e[:,0]]; l=np.linalg.norm(n,axis=1); n=n[l>1e-6]/l[l>1e-6][:,None]
        for v in n: a,b=A@v,B@v; m=min(m,min(a.max(),b.max())-max(a.min(),b.min()))
        if m<=0: return 0
    return m
if __name__=='__main__':
    L=[(q,slices(*q)) for q in mapmodels.places()]; bad=0
    for i,(p,A) in enumerate(L):
        for q,B in L[i+1:]:
            if abs(p[1]-q[1])>110 or abs(p[2]-q[2])>90 or {p[0][:4],q[0][:4]}=={'peak'}: continue      # mountains grow out of one another
            m=max([deep(A[k],B[k]) for k in A if k in B],default=0)*16
            if m>1.: bad+=1; print('%s (%g, %g) and %s (%g, %g): %.1f dots'%(p[0],p[1],p[2],q[0],q[1],q[2],m))
    print(len(L),'things,',bad,'touch')
