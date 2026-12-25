"""The Windows version: python3 tools/windows.py new|3d assets out      (needs zig for the compiler: pip install ziglang, and av_libglesv2.dll of ANGLE in $ANGLE)
assets: what computer.py made. out/ gets the program, game.pak and what else belongs in the package."""
import os,re,struct,subprocess,sys,shutil,io
from PIL import Image
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); g,A,O=sys.argv[1:4]; three=g=='3d'; NAME='Shaggy Cat 3D' if three else 'New Shaggy Cat'; B=f'{P}/build/win-{g}'; os.makedirs(B,exist_ok=True); os.makedirs(O,exist_ok=True)
# ---- every function of OpenGL that the engine calls is fetched from the DLL by its name
src=''.join(open(f'{P}/common/{f}').read() for f in('eng.c','gl3.c','pc3.c','tex3.c')); used=set(re.findall(r'\b(gl[A-Z]\w+) ?\(',src)); H=open('/usr/include/GLES3/gl3.h').read()+open('/usr/include/GLES2/gl2ext.h').read(); o='#include <GLES3/gl3.h>\n'; l=''
for r,n,a in re.findall(r'GL_APICALL ([\w \*]+?) ?GL_APIENTRY (gl\w+) \((.*?)\);',H):
    if n not in used or f'(GL_APIENTRY *{n}_)' in o or n.endswith(('EXT','OES')): continue
    w=[re.findall(r'(\w+)(?:\[\d*\])?$',x.strip())[0] for x in a.split(',')] if a.strip()!='void' else []; o+=f'static {r} (GL_APIENTRY *{n}_)({a}); {r} GL_APIENTRY {n}({a}) {{ {"" if r=="void" else "return "}{n}_({", ".join(w)}); }}\n'; l+=f'    {n}_ = get("{n}");\n'; used.discard(n)
open(B+'/win_gl.c','w').write(o+'void gl_load(void *(*get)(const char *)) {\n'+l+'}\n'); print('not in the header:',sorted(u for u in used if not u.endswith('EXT')))
# ---- icon and particulars
ic=Image.open(f'{P}/android/res-{"3d-m" if three else "new-m"}/drawable-xxxhdpi/icon.png').convert('RGBA'); ic.resize((256,256),3).save(B+'/icon.ico',sizes=[(s,s) for s in(16,20,24,32,40,48,64,128,256)])
open(B+'/app.manifest','w').write('''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"><trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo>
<compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"><application><supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/></application></compatibility>
<application xmlns="urn:schemas-microsoft-com:asm.v3"><windowsSettings><dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2</dpiAwareness><activeCodePage xmlns="http://schemas.microsoft.com/SMI/2019/WindowsSettings">UTF-8</activeCodePage></windowsSettings></application></assembly>
''')
open(B+'/app.rc','w').write(f'''1 ICON "icon.ico"
1 24 "app.manifest"
1 VERSIONINFO
FILEVERSION 1,0,0,0
PRODUCTVERSION 1,0,0,0
FILEOS 0x40004L
FILETYPE 0x1L
{{ BLOCK "StringFileInfo" {{ BLOCK "040904b0" {{ VALUE "FileDescription", "{NAME}" VALUE "ProductName", "{NAME}" VALUE "FileVersion", "1.0" VALUE "ProductVersion", "1.0" VALUE "OriginalFilename", "{NAME}.exe" }} }} BLOCK "VarFileInfo" {{ VALUE "Translation", 0x409, 0x4b0 }} }}
''')
# ---- the program
subprocess.run([sys.executable,P+'/common/glsl.py'],check=True); inc=B+'/inc'; os.makedirs(inc,exist_ok=True)
for d in('GLES3','GLES2','EGL','KHR'): shutil.copytree('/usr/include/'+d,f'{inc}/{d}',dirs_exist_ok=True)
mod=P+'/'+('3d/gen/sin.c' if three else '../shaggycat-ds/new/source/game.c'); S=[f'{P}/{g}/source/{f}' for f in sorted(os.listdir(f'{P}/{g}/source')) if f.endswith('.c')]+[mod]+([] if three else [P+'/new/gen/stages.c'])+[f'{P}/common/{f}' for f in('eng.c','ui.c','sound.c','plat_win.c')]+[B+'/win_gl.c',B+'/app.rc']
zig=[sys.executable,'-m','ziglang','cc','-target','x86_64-windows-gnu']; exe=f'{O}/{NAME}.exe'
r=subprocess.run(zig+['-std=gnu11','-fcommon','-O2','-s','-Wall','-Wno-unused-function','-Wno-unused-variable','-Wno-misleading-indentation','-Wno-shift-negative-value','-Wno-dangling-else','-Wno-parentheses','-Wno-missing-braces','-fno-sanitize=all','-DVIEW=view_w','-DMAPW=512','-DMODERN','-DDELUXE','-DBESIDE=1','-DGL_GLES_PROTOTYPES=1','-DKHRONOS_STATIC=1',f'-DGAMENAME="{NAME}"']+sys.argv[4:]+['-include',P+'/common/viewdecl.h']+['-I'+x for x in(P+'/common',f'{P}/modern/gen_{g}',P+'/modern/gen',f'{P}/{g}/gen',P+'/../shaggycat-ds/3d/source',inc,B)]+S+['-o',exe,'-municode','-Wl,--subsystem,windows','-lgdi32','-luser32','-lwinmm','-lshell32','-lole32','-lpthread'],capture_output=True,text=True)
print('\n'.join(x[:260] for x in r.stderr.split('\n') if 'error' in x or ('warning' in x and 'stb_' not in x))[:6000]); 
if r.returncode: print(r.stderr[-1500:]); sys.exit('did not build')
# ---- everything else in one file
shutil.copy(f'{P}/{g}/warm.txt',A); fs=sorted(f for f in os.listdir(A) if os.path.isfile(f'{A}/{f}')); at=12+56*len(fs); at=(at+15)&~15; T=b'SHAGPAK1'+struct.pack('<i',len(fs)); D=b''; body=[]
for f in fs: z=os.path.getsize(f'{A}/{f}'); assert len(f)<48; T+=struct.pack('<48sII',f.encode(),at,z); body.append((f,at,z)); at=(at+z+15)&~15
with open(O+'/game.pak','wb') as w:
    w.write(T)
    for f,a,z in body: w.write(b'\0'*(a-w.tell())); w.write(open(f'{A}/{f}','rb').read())
shutil.copy(os.environ['ANGLE']+'/runtimes/win-x64/native/av_libglesv2.dll',O); shutil.copy(os.environ['ANGLE']+'/LICENSE',O+'/ANGLE license.txt')
KEYS={'new':"""  Arrows or A D        walk            Shift          run, and throw the yarn
  Space                jump            S or Down      pounce in the air, crouch
  Tab                  spare item      Esc            pause""",'3d':"""  W A S D              run             Mouse          look around (or Q and E)
  Space                jump            Left click, X  paw; while running: a dive
  Shift, right click   crouch, bang    R              look ahead of the cat
  Tab                  map             Esc            pause"""}[g]
open(O+'/READ ME.txt','w',newline='\r\n',encoding='utf-8').write(f"""{NAME} for Windows 10 and 11 (64 bit)

START
  1. Unpack the whole folder first (right click the zip, "Extract all").
  2. Open "{NAME}.exe". The files next to it have to stay with it.
  Windows may say that it does not know this program: "More info", then "Run anyway".
  The first start takes a little longer.

KEYS
{KEYS}
  F1 all keys          F2 graphics     F11 full screen
  In menus: Space or Enter is yes, Backspace is back. Gamepads work too.

LEVEL SELECT CODE (on the title screen)
  Up, Down, Left, Right, Space, X, Tab

IF IT IS SLOW
  F2 goes through the graphics levels: BEST, HIGH, MEDIUM, FAST.
  The game also turns them down by itself when a computer cannot keep up.

Saved games and a log are in the folder %APPDATA%\\{NAME}
""")
print(NAME,{f:os.path.getsize(f'{O}/{f}')>>10 for f in sorted(os.listdir(O))})
