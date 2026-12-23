"""new/gen/stages.c from stages.py"""
import os,stages as T
O=os.path.join(T.H,'../new/gen'); os.makedirs(O,exist_ok=True); s='#include "../source/game.h"\n'; L=[]
for i in range(13):
    th,m,f,w,W=T.stage(i); s+=f'static const unsigned char LV{i}[]={{{",".join(map(str,m))}}};\nstatic const unsigned char EN{i}[]={{{"".join(f"{x&255},{y},{t},{x>>8}," for x,y,t in f)}0,0,255,0}};\n'; L.append(f'{{LV{i},EN{i},{w},{W},{th}}}')
open(O+'/stages.c','w').write(s+'const Stage STAGES[NSTAGE]={'+','.join(L)+'};\n')
