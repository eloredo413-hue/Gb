"""Songs and effects -> assets and gen/sounds.h: python3 tools/build_sound.py new|3d|m|m3 [names]. m and m3: the modern versions"""
import sys,os,time
from multiprocessing import Pool
import songs as Q,songs_m,songs_m3,fx,fx_m
H=os.path.dirname(os.path.abspath(__file__)); LISTS=dict(new='title house garden roof harbor cellar snow boss clear over end map mega bonus'.split())
LISTS['3d']='title house garden roof harbor cellar snow boss clear over end map mega slide hub'.split(); LISTS['m']=LISTS['new']; LISTS['m3']=LISTS['3d']; PLACE=dict(m=('modern/new','modern/gen_new'),m3=('modern/3d','modern/gen_3d'))
if __name__=='__main__':
    t=time.time(); k=sys.argv[1]; L=LISTS[k]; W=sys.argv[2:]; R,GD=[f'{H}/../{x}' for x in PLACE.get(k,(k+'/assets',k+'/gen'))]; os.makedirs(R,exist_ok=True); os.makedirs(GD,exist_ok=True); st=os.path.join(H,'../build/again_'+k+'.txt'); ag=dict((a,int(b)) for a,b in (x.split() for x in open(st))) if os.path.exists(st) else {}; J=[n for n in L if not W or n in W]
    with Pool(int(os.environ.get('PROCS','3'))) as p:
        for n,(s,a) in zip(J,p.starmap(Q.render,[(Q.name(n,k),f'{R}/{n}.ogg',{'3d':2,'m':3,'m3':3}.get(k,5)) for n in J],1)): ag[n]=a; print(s)
    open(st,'w').write('\n'.join(f'{a} {b}' for a,b in ag.items())); (not W or 'fx' in W) and (fx_m if k in PLACE else fx).write(R)
    open(GD+'/sounds.h','w').write('#define SONGS '+','.join(f'"{n}"' for n in L)+'\n#define EFFECTS '+','.join(f'"{n}"' for n in fx.NAMES)+'\n#define ONCES '+','.join(str(int(bool(Q.S[Q.name(n,k)][1].get('once')))) for n in L)+'\n#define AGAINS '+','.join(str(ag.get(n,0)) for n in L)+'\n'); print(round(time.time()-t),'s')
