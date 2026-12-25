"""Gives a model all the moves of another one with the same skeleton: python3 moves_in.py model.mdl moves_from.mdl [more models]      (the last argument is where the moves come from when --from= is used)
The modern dog was made before the dog learned to lie on his back and to get up angry: the game asked for moves that were not there."""
import struct,sys
import numpy as np
def read(f):
    b=open(f,'rb').read(); nb,sc,nl,ra,na,vo,po,nv=struct.unpack('<8i',b[:32]); at=32+nl*32; an=[struct.unpack('<2I',b[at+i*8:at+i*8+8]) for i in range(na)]
    return b,nb,sc,nl,ra,na,vo,po,nv,at,an,[np.frombuffer(b,'<i2',(t&0xffff)*nb*12,o*4) for o,t in an]
src=[a for a in sys.argv[1:] if a.startswith('--from=')][0][7:]; s=read(src)
for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
    b,nb,sc,nl,ra,na,vo,po,nv,at,an,A=read(f)
    if na>=s[5]: print(f,'has them all'); continue
    assert nb==s[1] and all(any(len(x)==len(y) and (x==y).all() for y in s[11]) for x in A),'another skeleton'      # what both know has to be the same, dot for dot
    end=max(vo+nv*28,at+na*8); first=min(o for o,_ in an)*4; assert first>=end and len(b)==max(o*4+(t&0xffff)*nb*24 for o,t in an),'something lies behind the moves'
    d=(s[5]-na)*8; tab=[x+d if i%2==0 else x for i,x in enumerate(struct.unpack(f'<{nl*8}I',b[32:at]))]; body=b[at+na*8:first]; o=at+s[5]*8+len(body); T=b''; D=b''
    for (_,t),x in zip(s[10],s[11]): T+=struct.pack('<2I',(o+len(D))//4,t); D+=x.astype('<i2').tobytes()
    assert o%4==0; n=struct.pack('<8i',nb,sc+d if sc>4096 else sc,nl,ra,s[5],vo+d,po,nv)+struct.pack(f'<{nl*8}I',*tab)+T+body+D; open(f,'wb').write(n); print(f,na,'->',s[5],'moves',len(b),'->',len(n))
