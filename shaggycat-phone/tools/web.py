"""The browser version: python3 tools/web.py new|3d assets out      (needs emcc). assets: what computer.py made, with smaller pictures (its third and fourth word). out/ is the whole page."""
import os,struct,subprocess,sys,shutil,zlib,concurrent.futures as cf
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); g,A,O=sys.argv[1:4]; three=g=='3d'; NAME='Shaggy Cat 3D' if three else 'New Shaggy Cat'; os.makedirs(O,exist_ok=True); B=f'{P}/build/web-{g}'; os.makedirs(B,exist_ok=True)
subprocess.run([sys.executable,P+'/common/glsl.py'],check=True); S=[f'{P}/{g}/source/{f}' for f in sorted(os.listdir(f'{P}/{g}/source')) if f.endswith('.c')]+[P+'/'+('3d/gen/sin.c' if three else '../shaggycat-ds/new/source/game.c')]+([] if three else [P+'/new/gen/stages.c'])+[f'{P}/common/{f}' for f in('eng.c','ui.c','sound.c','plat_web.c')]
F=['-std=gnu11','-O3','-msimd128','-w','-DVIEW=view_w','-DMAPW=512','-DMODERN','-DDELUXE','-DBESIDE=0','-include',P+'/common/viewdecl.h']+['-I'+x for x in(P+'/common',f'{P}/modern/gen_{g}',P+'/modern/gen',f'{P}/{g}/gen',P+'/../shaggycat-ds/3d/source')]+sys.argv[4:]
open(B+'/weak.h','w').write('#pragma weak down\n')      # the rules and the engine both say "down" and mean the same one
ps=[(o:=f'{B}/{os.path.basename(s)}.o',subprocess.Popen(['emcc','-c',s,'-o',o]+F+(['-include',B+'/weak.h'] if s.endswith('/game.c') else []))) for s in S]
if any(p.wait() for _,p in ps): sys.exit('did not build')
subprocess.run(['emcc','-O3','-o',O+'/game.js']+[o for o,_ in ps]+['-sUSE_WEBGL2=1','-sFULL_ES3=0','-sMAX_WEBGL_VERSION=2','-sMIN_WEBGL_VERSION=2','-sASYNCIFY=1','-sASYNCIFY_IGNORE_INDIRECT=1','-sASYNCIFY_STACK_SIZE=65536','-sALLOW_MEMORY_GROWTH=1','-sINITIAL_MEMORY=268435456','-sMAXIMUM_MEMORY=2147483648','-sTOTAL_STACK=2097152','-sFORCE_FILESYSTEM=1','-sENVIRONMENT=web','-sEXPORTED_RUNTIME_METHODS=FS,wasmBinary','-sEXIT_RUNTIME=0','-lm'],check=True)
def small(f):      # what is not a photograph or music already gets smaller; the page unpacks it
    b=open(f'{A}/{f}','rb').read(); c=zlib.compressobj(9,zlib.DEFLATED,-15); z=c.compress(b)+c.flush(); return (f,z,len(b)) if len(z)<len(b)*.9 else (f,b,len(b))
shutil.copy(f'{P}/{g}/warm.txt',A); fs=sorted(f for f in os.listdir(A) if os.path.isfile(f'{A}/{f}')); packs=[[]]; z=0
with cf.ThreadPoolExecutor(4) as ex:
    for q in ex.map(small,fs):
        if z+len(q[1])>12e6: packs.append([]); z=0
        packs[-1].append(q); z+=len(q[1])
L=[['game.wasm',os.path.getsize(O+'/game.wasm')]]; os.makedirs(O+'/data',exist_ok=True)
for k,q in enumerate(packs):
    at=12+60*len(q); T=b'SHAGPAK2'+struct.pack('<i',len(q)); D=b''.join(b for _,b,_ in q); o=at
    for f,b,n in q: T+=struct.pack('<48sIII',f.encode(),o,len(b),n); o+=len(b)
    n=f'data/part{k+1}.bin'; open(f'{O}/{n}','wb').write(T+D); L.append([n,len(T+D)])
for f in os.listdir(O+'/data'):
    if f'data/{f}' not in [n for n,_ in L]: os.remove(f'{O}/data/{f}')
KEYS='<b>W A S D</b> run, <b>mouse</b> looks around, <b>Space</b> jumps, <b>click</b> for the paw, <b>Shift</b> crouches and bangs. Gamepads work too.' if three else '<b>Arrows</b> or <b>A D</b> walk, <b>Shift</b> runs, <b>Space</b> jumps, <b>S</b> pounces. Gamepads work too.'
SEARCH=('A 3D platform game for the browser: Shaggy, a black and white tuxedo cat, runs, climbs and jumps through his yard, a harbour, a snowy mountain and more in search of golden fish, against the Rat King. Played with keyboard and mouse or a gamepad; meadows, clouds, water and nights are drawn live in WebGL.' if three else 'A side-scrolling platform game for the browser: Shaggy, a black and white tuxedo cat, runs and jumps through twelve stages by day and night, from the living room over the rooftops to the harbour, against the Rat King. Played with keyboard or a gamepad; drawn live in 3D with WebGL.')
t=open(P+'/web/index.html').read()
for a,b in(('TITLE',NAME),('KEYS',KEYS),('SEARCH',SEARCH),('KEY','shaggy3d' if three else 'newshaggy'),('PACKS',str(L).replace("'",'"'))): t=t.replace(f'@{a}@',b)
open(O+'/index.html','w').write(t); fr=f'{P}/web/front-{g}.jpg'
if os.path.exists(fr): shutil.copy(fr,O+'/front.jpg')
print(NAME,L,sum(n for _,n in L)>>20,'MB')
