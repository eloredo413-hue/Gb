"""The Rat King, 48 x 48, dot by dot, as he looks to the right. A sprite has three colours and ten fit on a line, so he is drawn in strips: each strip keeps
to one set of colours, and he takes five to seven sprites on a line, which leaves room for the cat. Letters: m fur, k his muzzle, teeth and collar, p pink, c belly, r red, w white, L g gold, b its brown line, # dark line."""
import numpy as np
SETS=('mk#','pc#','rw#','mp#','Lgb')
CH='.mkpcrwLgb#'
RGB=np.array([(0,0,0),(168,136,208),(255,244,224),(240,120,136),(255,224,184),(224,40,64),(255,248,240),(255,255,216),(255,200,56),(136,72,24),(40,20,56)])
def A(s,w=0):
    R=s.split(); w=w or max(map(len,R)); [print('too long:',r) for r in R if len(r)>w]; return np.array([[CH.index(c) for c in r.ljust(w,'.')[:w]] for r in R])
TOP="""
................
...............b
.........b....bL
..####..bLb...bL
.#mmmm#.bLb..bgg
#mmpppm#bgb..bgg
#mpppppmbggb.bgL
#mpppppmbgggbggL
#mpppppmbgggggLL
#mpppppmbgggggLL
#mmpppmmbggggggL
.#mmmmmmbggggggg
..#mmmmmbLLLLLLL
...#mmmmbggggggg
...#mmmmbggggggg
...#mmmmbbbbbbbb
"""
EYES=dict(angry="""
...#mmm###mmmmmmmm###mmmm#..............
...#mmm#####mmmm#####mmmm#.....####.....
...#mmmm#kk#########mmmmkk#...#pppp#....
..#mmmmm#kkk###kk###mmmkkkk###pcppp#....
...#mmmm#kkkk##kkk##mmkkkkkk##ppppp#....
...#mmmm#kkk###kk###mkkkkkkkk#pppp##....
..#mmmmmm#kk##m#k##mkkkk#kk#kk####......
...#mmmmmm####mm###kkkkkkkkkkkk#........
""",shut="""
...#mmmmmmmmmmmmmmmmmmmmm#..............
...#mmmm##mmmmmmmmm##mmmm#.....####.....
...#mmmmm##mmmmmmm##mmmmkk#...#pppp#....
..#mmmmmmmm##mmm##mmmmmkkkk###pcppp#....
...#mmmmmmmm##m##mmmmmkkkkkk##ppppp#....
...#mmmmmm##mmmmm##mmkkkkkkkk#pppp##....
..#mmmmm##mmmmmmmmm##kkk#kk#kk####......
...#mmmmmmmmmmmmkkkkkkkkkkkkkkk#........
""",giddy="""
...#mmmm####mmmm####mmmmm#..............
...#mmm#kkkk#mm#kkkk#mmmm#.....####.....
...#mm#kk###k##kk###k#mmkk#...#pppp#....
..#mmm#k#kk#k##k#kk#k#mkkkk###pcppp#....
...#mm#k#k##k##k#k##k#kkkkkk##ppppp#....
...#mmm#k#kk#mm#k#kk#kkkkkkkk#pppp##....
..#mmmmm####mmkk####kkkk#kk#kk####......
...#mmmmmmmmmmmkkkkkkkkkkkkkkkk#........
""")
MOUTH=dict(sly="""
..#mmmmmmmmmmkkkk#kk##########..........
...#mmmmmmmmkk#kkkkkk##kk#kk#...........
....#mmmmmmmkkk#######kkk#kk#...........
....##mmmmmmkkkkkkkkkk#######...........
......########kkkkkkk##.................
..............########..................
""",open="""
..#mmmmmmmmmmkkkk#k############.........
...#mmmmmmmmkkk##rrrrrr#kk#kk#..........
....#mmmmmmmkkk#rrrrrrr#kk#kk#..........
....##mmmmmmkkk#rrrrrrrr#####...........
......##mmmmkkk##rrrrrrr#k#.............
........####kkkk########kk#.............
............##kkkkkkkkkkk#..............
..............###########...............
""",teeth="""
..#mmmmmmmmmmkkkk#k#############........
...#mmmmmmmmkk#kk#kk#kk#kk#kk#..........
....#mmmmmmmkk#kk#kk#kk#kk#kk#..........
....##mmmmmmkkk##############...........
......########kkkkkkkkkkkk#.............
..............############..............
""")
DOWN="""
.............###########
...........##kkkkkkkkkkk
..........#kkkkkkkkkkkkk
..........#kk#kkkk#kkkkk
..........#kkkkkkkkkkkkk
.........#m##kkk#kkkk#kk
.......#rr#mmm##########
......#rr#mmmmm#cccccccc
.....#rrr#mmmmm#cccccccc
.....#rrr#mmmm##cccccccc
....#rrrr#mm#pppp##ccccc
....#rrrr##pppppp##ccccc
...#rrrrr##p#p#pp#cccccc
...#rrrrr#m#######cccccc
...########mmmm#cccccccc
...#wwwww#mmmmm#pccccccc
...#ww#ww##mm###ppcccccc
...#wwwww#pppppp##pppppp
...#wwww#ppppppppp##pppp
...#wwww#pppppppppp#pppp
...#wwww#pp#pp#pppp#####
...#####################
"""
UP="""
.###....................
#ppp##........##########
#pppppp#....##kkkkkkkkkk
#p#p#pp#...#kkkkkkkkkkkk
.#ppppm###kkk#kkkk#kkkkk
..##mmmmm#kkkkkkkkkkkkkk
....##mmmm##kkk#kkkk#kkk
"""
UP2="""
.....####...............
....#pppp#....##########
....#ppppp#.##kkkkkkkkkk
....#p#p#p##kkkkkkkkkkkk
.....#ppppp#k#kkkk#kkkkk
.....####mm#kkkkkkkkkkkk
......##mmmm##kk#kkkk#kk
"""
OPEN="""
...#rrr##mmmmm##########
..#rrrrr#mmmmmmmmccccccc
..#rrrrr#mmmmmmmcccccccc
.#rrrrrr#mmmmmmmcccccccc
.#rrrrrr#mmmmmmmcccccccc
.#rrrrrr#mmmmmmmcccccccc
.#rrrrrr#mmmmmmmcccccccc
.########mmmmmmmcccccccc
.#wwwwww#mmmmmmmcccccccc
.#w#www##mmmmmmmpccccccc
..#www##.#mmmmmmmppccccc
...###...##mmmmm##pppppp
........#pppppppp#######
........#pppppppppp#....
........#pp#pp#pppp#....
........############....
"""
UP+=OPEN; UP2+=OPEN
TAIL="""
..#....
.#p#...
.#p#...
..#p#..
..#pp#.
..#pp#.
.#pp#..
.#pp#..
#ppp#..
#ppp#..
#ppp##.
.#pppp#
..#ppp#
...####
"""
TAIL2="""
.##.....
#pp#....
#pp##.##
#pppp#pp
.#pppppp
..######
"""
# eyes, mouth, his arms, how far his head sinks (rows of the body go away)
KP=dict(stand=('angry','sly',DOWN,DOWN,0),step=('angry','sly',DOWN,DOWN,1),crouch=('angry','teeth',DOWN,DOWN,4),jump=('angry','open',UP,UP2,0),throw=('angry','open',DOWN,UP2,0),hurt=('shut','open',UP,UP2,1),dizzy=('giddy','open',DOWN,DOWN,2))
POSES=list(KP); HX=6
def over(a,b,x,y): h,w=b.shape; v=a[y:y+h,x:x+w]; b=b[:v.shape[0],:v.shape[1]]; v[b>0]=b[b>0]
def pose(p):
    ey,mo,l,r,dn=KP[p]; a=np.zeros((48,48),int); L=A(l,24); R=A(r,24)[:,::-1]
    if l is DOWN: t=A(TAIL); over(a,t,0,47-len(t))
    for x,h in((0,L),(24,R)): h=np.delete(h,[len(h)-1-i for i in(13,12,14,7)][:dn],0); over(a,h,x,48-len(h))
    if l is UP: t=A(TAIL2); over(a,t,0,48-len(t))
    t=A(TOP,16); over(a,np.hstack([t,t[:,::-1]]),HX,dn); over(a,np.vstack([A(EYES[ey],40),A(MOUTH[mo],40)]),HX,16+dn); return a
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
    """-> [(x, y, set, 16 x 8 dots 0-3)], the face first; the tail last, which is what goes when a line is full"""
    a=pose(p); dn=KP[p][4]; a=np.vstack([a,np.zeros((dn,48),int)]); o=[]; back=np.zeros_like(a)
    for i in(1,0,2):
        y=dn+i*16; b=a[y:y+16]; L=[]
        for x,k in cover(b): t=b[:,x:x+8]; v=np.zeros((16,8),int); [v.__setitem__(t==CH.index(q),j+1) for j,q in enumerate(SETS[k])]; L.append((x,y,k,v)); back[y:y+16,x:x+8][v>0]=t[v>0]
        o+=sorted(L,key=lambda q:(q[2]==3 and q[0]<2,(4,0,1,2,3).index(q[2]),q[0]))
    assert (back==a).all(),p; return o
if __name__=='__main__':
    import sys
    from PIL import Image
    Z=int(sys.argv[2]) if len(sys.argv)>2 else 5; I=np.zeros((48,56*len(POSES),3),np.uint8); I[:]=(96,168,160)
    for i,p in enumerate(POSES): m=pose(p); v=I[:,i*56+4:i*56+52]; v[m>0]=RGB[m[m>0]]
    Image.fromarray(I).resize((I.shape[1]*Z,48*Z),0).save(sys.argv[1])
