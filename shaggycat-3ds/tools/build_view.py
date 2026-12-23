"""Everything the viewer shows -> view/romfs, view/gen"""
import hd,cast3,assets,hud,os,sys
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); O=H+'/../view'; NAMES='cat king mouse crow robo spider dog crab puffer frog bat'.split()
def size(n): return (256,256) if n in('cat','king') else None
def one(n):
    f=getattr(cast3,n)
    for s in([size(n)] if size(n) else [(128,128),(128,256),(256,256)]):
        try: at,ms=hd.build([f],*s); break
        except ValueError: continue
    m=ms[0]; b=m.pack(); p=hd.picture(at); a=assets.write(f'{O}/romfs/{n}.mdl',b); t=assets.tex(f'{O}/romfs/{n}.tx',p[...,:3],*s,most=3); return n,m.polys,a,t,s,[(q[0],len(q[1])) for q in m.anims],(p[...,3]<255).any()
if __name__=='__main__':
    os.makedirs(O+'/romfs',exist_ok=True); os.makedirs(O+'/gen',exist_ok=True); hud.font(O+'/romfs/font.tx',O+'/gen/ui_gen.h'); hud.icons(O+'/romfs/icons.tx')
    with Pool(4) as p: R=p.map(one,NAMES,1)
    for r in R: print(*r[:5],len(r[5]),'see-through' if r[6] else '')
    assets.write(O+'/gen/view.h',('static const struct { const char *name; int n; const char *an[32]; } LIST[] = {\n'+''.join('  { "%s", %d, { %s } },\n'%(r[0],len(r[5]),', '.join('"%s"'%a.upper() for a,_ in r[5])) for r in R)+'};\n').encode())
    assets.write(O+'/gen/sounds.h',b'#define SONGS "x"\n#define EFFECTS "x"\n#define ONCES 0\n')
