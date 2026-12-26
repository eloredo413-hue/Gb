"""The browser game as one single page that starts with a double click: python3 tools/onefile.py folder out.html      (folder: what web.py made)"""
import base64,os,re,sys
D,O=sys.argv[1:3]; t=open(D+'/index.html').read(); b=lambda f: base64.b64encode(open(f'{D}/{f}','rb').read()).decode()
assert 'front.jpg' in t; t=t.replace('front.jpg','data:image/jpeg;base64,'+b('front.jpg'))
f=['game.js','game.wasm']+['data/'+x for x in sorted(os.listdir(D+'/data'))]
i=t.rindex('<script>'); t=t[:i]+''.join(f'<script type="text/plain" id="f:{x}">{b(x)}</script>\n' for x in f)+t[i:]
open(O,'w').write(t); print(O,len(t)>>20,'MB')
