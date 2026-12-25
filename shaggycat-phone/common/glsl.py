"""modern.glsl as text for C: python3 glsl.py"""
import os,re; d=os.path.dirname(os.path.abspath(__file__)); t=open(d+'/modern.glsl').read(); o='// made by glsl.py from modern.glsl and deluxe.glsl\n'
t+='\n'+open(d+'/deluxe.glsl').read()
for p in re.split(r'^//@ ',t,flags=re.M)[1:]:
    n,b=p.split('\n',1); o+=f'static const char G_{n.strip()}[] =\n'+''.join('"'+l.strip().replace('\\','\\\\').replace('"','\\"')+'\\n"\n' for l in b.split('\n') if l.strip() and not l.strip().startswith('// '))+';\n'
open(d+'/modern_glsl.h','w').write(o)
