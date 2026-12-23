"""assets of the model viewer: viewbuild.py names...  -> ../view/gen"""
import os,sys
from kit import *
import lz,shaggy,foes
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../view/gen'; os.makedirs(O,exist_ok=True)
want=sys.argv[1:] or ['cat']; M=[];TX=[];MT=[];ats={}
G={}
for n in want:
    k,w,h=('cat',128,256) if n=='cat' else ('king',256,128) if n=='king' else ('foes',256,256)
    if n in('cat','king') or hasattr(foes,n) and foes.__dict__[n].__module__=='foes': f=shaggy.cat if n=='cat' else getattr(foes,n)
    else: import props; f,k,w,h=props.get(n)
    G.setdefault(k,(w,h,[]))[2].append((n,f))
R={}
for i,(k,(w,h,L)) in enumerate(G.items()):
    at,ms=build([f for _,f in L],w,h); ats[k]=(at,i); print(k,'atlas',at.y,'of',h)
    for (n,_),m in zip(L,ms): R[n]=(m,i)
for n in want: m,i=R[n]; b=m.pack(); print(n,m.polys,len(b),end='; '); open(f'{O}/m{len(M)}.bin','wb').write(b); M.append(f'm{len(M)}'); MT.append(i)
for k,(at,i) in ats.items(): open(f'{O}/t{i}.bin','wb').write(lz.pack(texture(at))); TX.append(f't{i}'); Image.fromarray(np.uint8(at.img[...,:3]*255)).save(f'{O}/t{i}.png')
s='    .section .rodata\n'
for n in M+TX: s+=f'    .balign 4\n    .global {n}\n{n}:\n    .incbin "gen/{n}.bin"\n'
s+='@ '+' '.join(want)+'\n'
open(O+'/data.s','w').write(s); open(O+'/list.h','w').write('extern const u8 '+','.join(f'{n}[]' for n in M+TX)+f';\n#define NM {len(M)}\n#define NT {len(TX)}\nstatic const Model *const MODELS[]={{{",".join("(const Model*)"+n for n in M)}}};\nstatic const void *const TEXS[]={{{",".join(TX)}}};\nstatic const u8 MTEX[]={{{",".join(map(str,MT))}}};\n')
