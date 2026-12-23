"""The letters: eight dots high, white over pale blue with a dark line round them."""
import numpy as np, sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../shaggycat-color/tools'))
import art
FONT=art.FONT+"/+%"
EX={'/':"......## .....##. ....##.. ...##... ..##.... .##..... ##......",'+':"........ ..##.... ..##.... ######.. ..##.... ..##.... ........",'%':"##...##. ##..##.. ...##... ..##.... .##..... ##..##.. #...##.."}
def glyph(c):
    t=np.zeros((8,8),int)
    if c in EX: t[:7]=[[q=='#' for q in r] for r in EX[c].split()]
    elif c in art.WIDE: t[:7,:7]=[[q=='#' for q in r.ljust(7,'.')] for r in art.WIDE[c].split()]
    elif c in art.G:
        b=bytes.fromhex(art.G[c])
        for x in range(5):
            for y in range(7):
                if b[x]>>y&1: t[y,x+1]=t[y,x+2]=1
    return t
def tiles():
    """1 = line, 2 white, 3 pale; the line goes down and right so that neighbouring letters fit"""
    o=[np.zeros((8,8),int)]
    for c in FONT:
        g=glyph(c)>0; r=np.zeros((8,8),int); s=np.zeros((8,8),bool); s[1:]|=g[:-1]; s[:,1:]|=g[:,:-1]; s[1:,1:]|=g[:-1,:-1]; r[s]=1; r[g]=2; r[4:][g[4:]]=3; o.append(r)
    return o
