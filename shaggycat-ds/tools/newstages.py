"""new/gen/stages.c from stages.py"""
import os,stages as T
X=os.environ.get('STAGES3'); O=X or os.path.join(T.H,'../new/gen'); os.makedirs(O,exist_ok=True); s='#include "'+('../../../shaggycat-ds/new' if X else '..')+'/source/game.h"\n'; L=[]
def roomy(m,W,q):
    """nobody who walks lives in a gap where he can only turn on the spot"""
    x,y,t=q; at=lambda x,y:m[x*16+y] if 0<=x<W and y<16 else 1; solid=(1,2,4,5,6,7,8,9,10,14,21); ok=lambda x:0<=x<W and at(x,y) not in solid and (at(x,y+1) in solid or at(x,y+1) in(3,11,18,20)); a=b=x
    if t not in(1,3,6): return True
    while ok(a-1): a-=1
    while ok(b+1): b+=1
    if b-a<3: print('left out: walker',t,'at',x,'room',b-a+1)
    return b-a>=3
for i in range(13):
    th,m,f,w,W=T.stage(i); f=[q for q in f if roomy(m,W,q)]; s+=f'static const unsigned char LV{i}[]={{{",".join(map(str,m))}}};\nstatic const unsigned char EN{i}[]={{{"".join(f"{x&255},{y},{t},{x>>8}," for x,y,t in f)}0,0,255,0}};\n'; L.append(f'{{LV{i},EN{i},{w},{W},{th}}}')
open(O+'/stages.c','w').write(s+'const Stage STAGES[NSTAGE]={'+','.join(L)+'};\n')
