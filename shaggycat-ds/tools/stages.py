"""The stages of New Shaggy Cat. The pieces of the 2D games, five rows taller, and new ones for the new moves.
More letters: Y box with a ball of yarn  ! box with a big tuna  u carton to a hidden room  n carton where he comes out  x carton that ends the hidden room
g golden fish  P scratching post (the end)  q brick that only a giant cat breaks"""
import os,sys,random
H=os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(H,'../../shaggycat-advance/tools'))
import importlib.util
_s=importlib.util.spec_from_file_location('gbalevels',os.path.join(H,'../../shaggycat-advance/tools/levels.py')); L=importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
R=16; P={k:['.'*16]*5+v for k,v in L.P.items()}; E='.'*16; G='#'*16
def p(n,d):
    """rows given by number; the ground is there unless rows 14 and 15 are given"""
    r=[list(E) for _ in range(14)]+[list(G),list(G)]
    for y,s in d.items(): s=s.ljust(16,'.'); assert len(s)==16,(n,y,len(s)); r[y]=list(s)
    P[n]=[''.join(q) for q in r]
p('goal',{13:'......P.........'})
p('shaft',{4:'........g.......',**{y:'......B..B......' for y in range(6,12)}})
p('climb',{8:'...........f.f..',**{y:'....BB...BBBB...' for y in range(9,12)},12:'.........BBBB...',13:'.........BBBB...',7:'.......f........'})
p('warp',{10:'....?.?.?.......',13:'...........u....'})
p('out',{13:'...n......m.....',10:'........f.f.f...'})
p('mega',{10:'...!............',11:'.........C..C...',12:'.......C.CC.CC..',13:'.......CmCC.CCm.'})
p('mega2',{8:'.......qqqqqq...',10:'..!....q.ff.q...',11:'.......qffffq...',12:'.......qqqqqq...',13:'.......C.r..C...'})
p('yarnp',{10:'...?Y?..........',13:'.......m..m..m..'})
p('sky1',{3:'....f.f.f.......',4:'....=====.......',6:'..........f.f...',7:'..........====..',9:'......ff........',10:'.....====.......',11:'.====.....====..',13:'.....^^^^^^.....'})   # wide low steps over the spikes; the way up is for the curious
p('sky2',{3:'....g...........',4:'...===..........',6:'.........f.f....',7:'........====....',10:'...====......==.',9:'....ff..........',13:'.....m....m.....'})
p('pillars',{9:'..........f.....',10:'.....f..........',11:'.........BB.....',12:'....BB...BB.....',13:'....BB...BB.....',14:'##..BB...BB..###',15:'##..BB...BB..###'})
p('crowsky',{5:'......c.....c...',10:'...f.f..f.f.....',11:'...~~~..~~~.....',14:'##............##',15:'##............##'})
p('drop',{2:'..........g.....',3:'.........BBB....',4:'.........BBB....',5:'.....==..BBB....',8:'.....===.BBB....',9:'.........BBB....',11:'==.......BBB....',13:'...S............'})
p('bonus1',{2:'BBBBBBBBBBBBBBBB',**{y:'B...............' for y in range(3,14)},8:'B...f.f.f.f.f...',9:'B...............',11:'B..?.?.Y.?.?....'})
p('bonus2',{2:'BBBBBBBBBBBBBBBB',**{y:'...............B' for y in range(3,14)},9:'......==.......B',6:'....g..........B',7:'...BBB.........B',10:'.f.f.f.f.......B',11:'.........==....B',13:'...........x...B'})
p('bonus3',{2:'BBBBBBBBBBBBBBBB',**{y:'B...............' for y in range(3,14)},12:'B...CCCCCCCCCCCC',11:'B...CffCffCffCff',10:'B...CffCffCffCff',9:'B...CCCCCCCCCCCC'})
p('bonus4',{2:'BBBBBBBBBBBBBBBB',**{y:'...............B' for y in range(3,14)},5:'.......g.......B',6:'......===......B',9:'..===..........B',12:'...............B',13:'S..........x...B'})
P['boss']=['.'*16]*5+L.P['boss']
STAGES=[
 (0,'start boxes gap1 yarnp mice crates bell high spring shaft gap2 steps goal',''),
 (0,'start robo gap2 mega high spikes bell warp ferry dig out wall gap1 climb crates2 robo2 goal','bonus1 bonus2'),
 (1,'start crow1 frogs yarnp isle steps spikes2 bell pond sky2 lift crow2 boxes spring goal',''),
 (1,'start dog crow2 isle2 stairs climb tower bell warp ferry frogs out sky1 spikes high dog2 goal','bonus3 bonus4'),
 (2,'start crow1 crumb isle wall mega2 bell crow2 drop spikes2 ferry2 pillars dog stairs goal',''),
 (2,'start isle2 lift crow2 crumb2 dog2 bell warp tower crumb out isle crowsky wall climb ferry spikes goal','bonus1 bonus4'),
 (3,'start crabs pier ferry net yarnp bell crow1 pier shaft crumb steps bridge rest goal',''),
 (3,'start pier ferry2 crabs mega spikes2 lift bell warp net isle2 out crow2 pier ferry tower goal','bonus3 bonus2'),
 (5,'start slope mice ice frogs yarnp bell stairs sky2 crow1 ferry steps dog rest goal',''),
 (5,'start ice spikes2 bridge slope climb bell crow2 warp lift isle2 out dog2 pillars ice crates goal','bonus1 bonus4'),
 (4,'start spid tunnel gap2 robo2 yarnp bell tunnel2 nest drop ferry spikes2 spid crumb rest goal',''),
 (4,'start tunnel2 crumb2 spid mega2 tower nest bell warp lift out climb isle robo ferry2 crowsky wall goal','bonus3 bonus2'),
 (4,'boss','')]
NAMES=['empty','ground','brick','plank','box','milk','life','yarn','tuna','used','crate','crumb','fish','gold','spring','bell','post','spikes','cin','cout','cend','iron']
CH={'.':0,'#':1,'B':2,'=':3,'?':4,'M':5,'L':6,'Y':7,'!':8,'C':10,'~':11,'f':12,'g':13,'S':14,'K':15,'P':16,'^':17,'u':18,'n':19,'x':20,'q':21}
FOE={'m':1,'c':2,'r':3,'s':4,'d':5,'b':6,'p':7,'j':8,'w':9,'h':20,'v':21}
def stage(i):
    """-> map (columns of 16), foes (x, y, what), width of the main part, width with the hidden room"""
    th,a,b=STAGES[i]; rows=['']*R
    for n in (a+' '+b).split():
        for y in range(R): rows[y]+=P[n][y]
    w=16*len(a.split()); W=len(rows[0]); r=[list(x) for x in rows]; foes=[]
    if th==4 and i!=12:                                                        # below the ground nothing hangs in the air: stones overhead reach up to the ceiling, and a spider hangs from some
        for x in range(w):
            y=next((y for y in range(R) if r[y][x]!='.'),R); g=[c for c in(x-1,x,x+1) if 0<=c<W and r[2][c]=='g']
            if g:                                                             # the high golden fish sits on a shelf at one thick pillar; the way in is from the left
                for k in range(3,12): r[k][x]='B'
                if g[0]==x+1: continue
            if y<10 and r[y][x]=='B' and any(r[k][x]!='B' for k in range(y,14)):
                for k in range(y): r[k][x]='B'
            for y in range(1,11):
                if r[y][x]=='s':
                    for c in(x-1,x,x+1):
                        for k in range(y-1):
                            if r[k][c]=='.': r[k][c]='B'
    for x in range(W):
        for y in range(R):
            c=r[y][x]
            if c in FOE: foes.append((x,y,FOE[c])); r[y][x]='.'
    have=sum(q.count('g') for q in r); f=[(x,y) for y in range(R) for x in range(w) if r[y][x]=='f']; rr=random.Random(i+40)
    for k in range(3-have if f else 0):                                       # the best hidden fish of each part is golden
        z=[q for q in f if w*k/(3-have)<=q[0]<w*(k+1)/(3-have)]; z.sort(key=lambda q:(q[1],rr.random())); x,y=z[0]; r[y][x]='g'
    g=[(x,y) for x in range(W) for y in range(R) if r[y][x]=='g']; assert len(g)==3 or i==12,(i,g); m=bytes(CH[r[y][x]] for x in range(W) for y in range(R)); foes.sort(); return th,m,foes,w,W
if __name__=='__main__':
    for i in range(13):
        th,m,f,w,W=stage(i); print(i,th,w,W,len(f)); 
