"""The Rat King, 48 x 48, dot by dot: he faces us, and his two sides are the same but for his eyes and, when he throws, his arms. A sprite has three colours and ten fit
on a line, so he is drawn in strips: each strip keeps to one set of colours, and he takes six or seven sprites on a line, which leaves room for the cat.
Letters: m fur, k cream (muzzle, teeth, collar, belly), p pink, r red, w white, L g gold, b its brown line, # dark line. All pictures are the left half, 24 dots."""
import numpy as np
SETS=('mk#','pk#','rw#','mp#','Lgb')
CH='.mkprwLgb#'
RGB=np.array([(0,0,0),(160,116,176),(255,236,208),(240,128,140),(228,56,64),(255,248,240),(255,255,216),(255,200,56),(136,72,24),(48,24,64)])
def A(s):
    R=s.split(); [print('wrong length:',len(r),r) for r in R if len(r)!=24]; return np.array([[CH.index(c) for c in r.ljust(24,'.')[:24]] for r in R])
TOP="""
........................
.......................b
................b.....bL
................bb....bL
................bLb...bg
..........####..bLb..bgg
........##mmmm##bgb..bgL
.......#mmmmmmmmbgLb.bgL
......#mmmppppmmbgLgbggg
......#mmppppppmbgLgggLL
......#mppppppppbgLgggLL
......#mppppppppbgLggggL
......#mppppppppbggggggg
......#mmpppppppbLLLLLLL
......#mmppppppmbggggggg
.......#mmppppmmbbbbbbbb
"""
BROW="""
.......#mmmmmmmmmmmmmmmm
........##mmmmmmmmmmmmmm
"""
EYES=dict(angry="""
..........#m###mmmmmmmmm
..........#m######mmmmmm
..........#mm#kk####mmmm
..........#mm#kkkk###mmm
.......#..#mm#kkkkk#mkkk
........###mm#kkkkk#k###
..........#mmm#kkk#k#ppp
......#####mmmm###mk#ppp
""",shut="""
..........#mmmmmmmmmmmmm
..........#m###mmmmmmmmm
..........#mmm###mmmmmmm
..........#mmmmm###mmmmm
.......#..#mmm###mmmmkkk
........###m###mmmmmk###
..........#mmmmmmmmk#ppp
......#####mmmmmmmmk#ppp
""",giddy="""
..........#mmm####mmmmmm
..........#mm#kkkk#mmmmm
..........#m#kk###k#mmmm
..........#m#k#kk#k#mmmm
.......#..#m#k#k##k#mkkk
........###mm#k#kk#mk###
..........#mmm####mk#ppp
......#####mmmmmmmmk#ppp
""")
MOUTH=dict(sly="""
...........#mmmmmmkkk#pp
...........##mmmmkkkk###
.............#mmmkkkkkk#
..............##mkk#kkk#
................#kkkkkk#
................##kkk###
..................###kk#
....................#kk#
....................####
""",open="""
...........#mmmmmmkkk#pp
...........##mmmmkkkk###
.............#mmmkkkkkk#
..............##mkk#k###
................#kkk#kk#
................#kk##kk#
................#kk#####
.................#k##ppp
.................##k#ppp
..................##kkkk
....................####
""",teeth="""
...........#mmmmmmkkk#pp
...........##mmmmkkkk###
.............#mmmkkkkkk#
..............##mkkkkkk#
................#k######
................#k#kk#kk
................#k#kk#kk
.................#k#####
..................##kkkk
....................####
""")
DOWN="""
...........#############
.........##kkkkkkkkkkkkk
........#kk#kkkkkkkkkkkk
........#kkkkkkkkkkkkkkk
........##kk#kkkkkkkkkkk
.....###########kkkk#kkk
...##rrr#mmmmmm##kkkkkkk
..#rrrrr#mmmmmmm####kkkk
..#rr#rr#mmmmmmmkkk#####
.#rrr#rr#mmm#mmmkkkkkkkk
.#rr#rrr#mm#mmmmkkkkkkkk
.#rr#rr##mm#mm###kkkkkkk
#rrr#rr##mm#mm#ppp#kkkkk
#rr#rrr##mmm##pppp#kkkkk
#rr#rr#r#mmmm#p#p##kkkkk
#rr#rr#r#mmmmm####kkkkkk
#r#rrr#r#mm#####kkkkkkkk
#w#rrw#w##ppppppp#kkkkkk
#wwwww#w#ppppppppp#ppkkk
#ww#wwww#pp#pp#ppp######
.##.####.#########......
"""
UP="""
...###..................
..#ppp#.................
.#ppppp#................
.#p#p#p#................
.#ppppp#................
..#pppp#................
..#mmmm#................
...#mmmm################
...#mmmm#kkkkkkkkkkkkkkk
....#mmm#kk#kkkkkkkkkkkk
....#mmm#kkkkkkkkkkkkkkk
.....#mm##kk#kkkkkkkkkkk
.....###########kkkk#kkk
..##rrrr#mmmmmm##kkkkkkk
.#rrrrrr#mmmmmmm####kkkk
.#rrr#rr#mmmmmmmkkk#####
#rrr#rrr#mmmmmmmkkkkkkkk
#rr#rrrr#mmmmmmmkkkkkkkk
#rr#rr#r#mmmmmmmkkkkkkkk
#r#rrr#r#mmmmmmmkkkkkkkk
#w#rr#rr#mmmmmmmkkkkkkkk
#ww#r#rr#mmmmmmmpkkkkkkk
.#wwww#r#mmmmmmm#pkkkkkk
..##www##mm######ppkkkkk
....#####pppppppp#######
........#pppppppppp#....
........#ppp#pp#ppp#....
.........##########.....
"""
FIST='\n'.join(UP.split()[:13]+DOWN.split()[6:9]+[r[:9]+'m'*7+'k'*8 for r in DOWN.split()[9:16]]+DOWN.split()[16:])      # he stands, one arm up
# eyes, mouth, his arms, how far his head sinks (rows of the body go away)
KP=dict(stand=('angry','sly',DOWN,DOWN,0),step=('angry','sly',DOWN,DOWN,1),crouch=('angry','teeth',DOWN,DOWN,4),jump=('angry','open',UP,UP,0),throw=('angry','open',DOWN,FIST,0),hurt=('shut','open',UP,UP,1),dizzy=('giddy','open',DOWN,DOWN,2))
POSES=list(KP)
def over(a,b,y): v=a[y:y+len(b)]; b=b[:len(v)]; v[b>0]=b[b>0]
def pose(p):
    ey,mo,l,r,dn=KP[p]; a=np.zeros((48,48),int)
    for f,h in((1,A(r)),(0,A(l))): h=np.delete(h,[len(h)-1-i for i in(11,10,12,4)][:dn],0); o=np.zeros((48,24),int); over(o,h,48-len(h)); a[:,24*f:24*f+24]=o[:,::-1] if f else o
    h=np.vstack([A(TOP),A(BROW),A(EYES[ey]),A(MOUTH[mo])]); h=np.hstack([h,h[:,::-1]])
    if ey=='angry': h[21:24,16:18]=9; h[21:24,31:33]=9; h[20,31]=9; h[21,16]=2; h[21,31]=2                      # he looks to the right
    h[24,22]=2; over(a,h,dn); return a
def cover(b):
    """the fewest sprites that show every dot of a strip 16 high -> [(x, set)]"""
    from scipy.optimize import milp,LinearConstraint,Bounds
    from scipy.sparse import csc_matrix
    ys,xs=np.nonzero(b); at={v:i for i,v in enumerate(zip(ys,xs))}; V=[];r=[];c=[]
    for k,s in enumerate(SETS):
        ok=np.isin(b,[CH.index(q) for q in s])
        for x in range(0,41):
            q=[at[y,u] for u in range(x,x+8) for y in range(16) if ok[y,u]]
            if q: r+=q; c+=[len(V)]*len(q); V.append((x,k))
    M=csc_matrix((np.ones(len(r)),(r,c)),shape=(len(ys),len(V))); n=np.asarray(M.sum(0)).ravel()
    z=milp(1000-n*.01,constraints=LinearConstraint(M,1,np.inf),integrality=np.ones(len(V)),bounds=Bounds(0,1)); return [V[i] for i in np.nonzero(z.x>.5)[0]]
def sprites(p):
    """-> [(x, y, set, 16 x 8 dots 0-3)], the face first; the edge of his robe last, which is what goes when a line is full"""
    a=pose(p); dn=KP[p][4]; a=np.vstack([a,np.zeros((dn,48),int)]); o=[]; back=np.zeros_like(a)
    for i in(1,0,2):
        y=dn+i*16; b=a[y:y+16]; L=[]
        for x,k in cover(b): t=b[:,x:x+8]; v=np.zeros((16,8),int); [v.__setitem__(t==CH.index(q),j+1) for j,q in enumerate(SETS[k])]; L.append((x,y,k,v)); back[y:y+16,x:x+8][v>0]=t[v>0]
        o+=sorted(L,key=lambda q:((1,2,4,3,0)[q[2]],q[0]))
    assert (back==a).all(),p; return o
if __name__=='__main__':
    import sys
    from PIL import Image
    Z=int(sys.argv[2]) if len(sys.argv)>2 else 5; I=np.zeros((48,56*len(POSES),3),np.uint8); I[:]=(96,168,160)
    for i,p in enumerate(POSES): m=pose(p); v=I[:,i*56+4:i*56+52]; v[m>0]=RGB[m[m>0]]
    Image.fromarray(I).resize((I.shape[1]*Z,48*Z),0).save(sys.argv[1])
