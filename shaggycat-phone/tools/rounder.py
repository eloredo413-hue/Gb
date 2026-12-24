"""Makes the outlines of finished models round: every edge whose ends face different ways is split and its middle laid on the curve that both ends ask for. rounder.py out_dir in_dir names..."""
import os,sys,struct
import numpy as np
import phone,hd
VT=np.dtype([('p','<f4',3),('t','<f4',2),('n','i1',4),('b','u1',4)])
def load(p):
    b=open(p,'rb').read(); h=list(struct.unpack('<8i',b[:32])); nl=h[2]; T=np.frombuffer(b,'<i4',8*nl,32).reshape(4*nl,2) if 0 else np.frombuffer(b,'<i4',8*nl,32).reshape(-1,2); F=[np.frombuffer(b,'<u2',c,o).reshape(-1,3).astype(np.int64) for o,c in T]; V=np.frombuffer(b,VT,h[7],h[5]); at=(8+8*nl)*4; A=np.frombuffer(b,'<u4',2*h[4],at).reshape(-1,2) if h[4] else None; return b,h,F,V,A
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def once(F,V,reach,ang,small,cap):
    """F: list of index lists; V: structured corners. one round of splitting"""
    P=V['p'].astype(float); N=unit(V['n'][:,:3].astype(float)); W=np.unique(np.round(P/reach*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel()
    f=np.concatenate(F); E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); s=W[E[:,0]]>W[E[:,1]]; E[s]=E[s][:,::-1]; key=W[E[:,0]]*(W.max()+1)+W[E[:,1]]; k,first,g=np.unique(key,return_index=True,return_inverse=True); g=g.ravel(); n=len(k)
    # at both ends: do the faces along this edge agree on the way it looks there?
    p,q=P[E[first,0]],P[E[first,1]]; d=q-p; L=np.linalg.norm(d,axis=1); t=[]; big=np.zeros(n)
    for e in(0,1):
        M=N[E[:,e]]; a=M[first]; dot=(M*a[g]).sum(1); lo=np.full(n,2.); np.minimum.at(lo,g,dot); far=np.zeros(n,int); far[g[dot<=lo[g]+1e-9]]=np.where(dot<=lo[g]+1e-9)[0]; b=M[far]; sheet=lo<-.6; hard=(lo<.94)&~sheet; m=np.where(sheet[:,None],unit(a-b),unit(a+b)); flat=d-(d*m).sum(1,keepdims=True)*m; c=unit(np.cross(a,b)); cr=c*(c*d).sum(1,keepdims=True); t.append(np.where(hard[:,None],cr,flat))
    q0=N[E[:,0]]; q1=N[E[:,1]]; an=np.degrees(np.arccos(np.clip((q0*q1).sum(1),-1,1))); np.maximum.at(big,g,an); mid=(p+q)/2; off=(t[0]-t[1])/8; l=np.linalg.norm(off,axis=1); off*=np.minimum(1,.16*L/np.maximum(l,1e-9))[:,None]; bend=np.linalg.norm(off,axis=1); split=(big>ang)&(big<150)&(bend>small*reach)&(L>.004*reach)
    if split.sum()*3+sum(map(len,F))>cap: o=np.sort(bend[split])[::-1]; split&=bend>o[min(len(o)-1,max(0,(cap-sum(map(len,F)))//3))]
    # new corners: one for every pair of corners, so the seams in the picture stay
    e2=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); ek=e2[:,0]*len(V)+e2[:,1]; uk,ui,ug=np.unique(ek,return_index=True,return_inverse=True); ug=ug.ravel(); us=split[g[ui]]; num=np.where(us,len(V)+np.cumsum(us)-1,-1); a,b=e2[ui[us],0],e2[ui[us],1]; gi=g[ui[us]]
    R=np.zeros(us.sum(),VT); R['p']=mid[gi]+off[gi]; R['t']=(V['t'][a]+V['t'][b])/2; dd=P[b]-P[a]; ns=N[a]+N[b]; v=2*(dd*ns).sum(1)/np.maximum((dd*dd).sum(1),1e-12); h=unit(ns-v[:,None]*dd); m=unit(.25*ns+.5*h); R['n'][:,:3]=np.round(m*127); R['n'][:,3]=(V['n'][a,3].astype(int)+V['n'][b,3])//2; same=(V['b'][a,0]==V['b'][b,0])&(V['b'][a,1]==V['b'][b,1])
    A,B=V['b'][a].astype(int),V['b'][b].astype(int); R['b'][:,0]=A[:,0]; R['b'][:,1]=A[:,1]; R['b'][:,2]=np.where(same,(A[:,2]+B[:,2])//2,A[:,2]); R['b'][:,3]=(A[:,3]&240)|(((A[:,3]&15)+(B[:,3]&15))//2)
    for i in np.where(~same)[0]:
        w={}; 
        for z in(A[i],B[i]): w[z[0]]=w.get(z[0],0)+z[2]; w[z[1]]=w.get(z[1],0)+255-z[2]
        o=sorted(w.items(),key=lambda q:-q[1])[:2]; o=o if len(o)>1 else o*2; x,y=o[0][1],o[1][1] if o[0][0]!=o[1][0] else 0; R['b'][i,0]=o[0][0]; R['b'][i,1]=o[1][0]; R['b'][i,2]=round(255*x/max(1,x+y))
    m=num[ug].reshape(3,-1).T; out=[]; at=0; V2=np.concatenate([V,R])
    for q in F:
        c=m[at:at+len(q)]; at+=len(q); o=[]; k=(c>=0).sum(1); o.append(q[k==0]); z=k==3; a,b,d=q[z].T; x,y,w=c[z].T; o+=[np.stack(i,1) for i in((a,x,w),(x,b,y),(w,y,d),(x,y,w))]
        for r in range(3):      # turned so that the edge in question comes first
            Q=np.roll(q,-r,1); C=np.roll(c,-r,1); z=(k==1)&(C[:,0]>=0); a,b,d=Q[z].T; x=C[z,0]; o+=[np.stack((a,x,d),1),np.stack((x,b,d),1)]; z=(k==2)&(C[:,2]<0); a,b,d=Q[z].T; x,y=C[z,0],C[z,1]; o.append(np.stack((x,b,y),1)); s=np.linalg.norm(V2['p'][a]-V2['p'][y],axis=1)<np.linalg.norm(V2['p'][x]-V2['p'][d],axis=1); o+=[np.where(s[:,None],np.stack((a,x,y),1),np.stack((a,x,d),1)),np.where(s[:,None],np.stack((a,y,d),1),np.stack((x,y,d),1))]
        out.append(np.concatenate(o))
    return out,V2,int(split.sum())
def rounded(src,dst,rounds=2,ang=9.,small=.0009,cap=16000):
    b,h,F,V,A=load(src); nl=h[2]; reach=h[3]/4096.; G=F[:nl]; n0=sum(map(len,G)); U=V.copy()
    if n0<cap*.7:
        for i in range(rounds):
            G,U,n=once(G,U,reach,ang,small,cap)
            if not n or len(U)>60000: break
    G=[hd.inorder(g,len(U)) for g in G]; L=G+F[:3*nl]; head=h[:]; head[7]=len(U); head[6]=sum(map(len,G)); body=b''; t=[]; at=8+2*len(L)+2*h[4]; rest=b[h[5]+V.nbytes:]; a0=h[5]+V.nbytes
    for f in L: t+=[at*4+len(body),f.size]; body+=f.astype('<u2').tobytes(); body+=b'\0'*(-len(body)%4)
    head[5]=at*4+len(body); body+=U.tobytes(); end=at*4+len(body); 
    if h[4]: assert (end-a0)%4==0 and A[0,0]*4==a0,'moves'; t+=(A.astype(np.int64)+np.array([[(end-a0)//4,0]])).ravel().tolist()
    open(dst,'wb').write(struct.pack('<8i',*head)+np.array(t,'<u4').tobytes()+body+rest); return n0,head[6],len(U)
if __name__=='__main__':
    O,I=sys.argv[1:3]; os.makedirs(O,exist_ok=True); names=sys.argv[3:] or sorted(n[:-4] for n in os.listdir(I) if n.endswith('.mdl') and n!='cat.mdl')
    for n in names: print(n,*rounded(f'{I}/{n}.mdl',f'{O}/{n}.mdl'),end='; ')
    print()
