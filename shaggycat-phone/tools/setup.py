"""The PC app as one file that installs itself: python3 tools/setup.py new|3d folder out.exe      (needs makensis; folder: what windows.py made)"""
import os,subprocess,sys
from PIL import Image
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); g,F,O=sys.argv[1:4]; three=g=='3d'; NAME='Shaggy Cat 3D' if three else 'New Shaggy Cat'; B=f'{P}/build/win-{g}'
Image.open(f'{P}/web/side-{g}.jpg').convert('RGB').save(B+'/side.bmp')
z=sum(os.path.getsize(f'{F}/{f}') for f in os.listdir(F))
r=subprocess.run(['makensis','-V2',f'-DNAME={NAME}','-DKEY='+NAME.replace(' ',''),f'-DFROM={os.path.abspath(F)}',f'-DOUT={os.path.abspath(O)}',f'-DART={B}',f'-DSIZE={z>>10}',f'-DMB={(z>>20)+1}',P+'/tools/setup.nsi'],capture_output=True,text=True); print(r.stdout[-1500:],r.stderr[-1500:]); r.returncode and sys.exit('did not build'); print(O,os.path.getsize(O)>>20,'MB')
