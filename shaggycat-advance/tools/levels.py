"""Levels are strung together from pieces 16 blocks wide and 11 high.
. air  # ground  B brick  = thin platform  C crate  ? box with fish  M box with milk  L box with a life
f fish  ^ spikes  S spring cushion  ~ crumbling board  K bell (checkpoint)  G basket
m mouse  c bird  r robot  s spider  d dog  b crab  p puffer fish  j frog  w bat  h ferry  v lift"""
import re
P = {}
def p(n, s, *up):
    """8 rows get three more above; up adds things: (column, row of 11, text)"""
    r = s.strip('\n').split('\n'); assert len(r) in (8, 11) and all(len(x) == 16 for x in r), (n, [len(x) for x in r])
    r = [list(x) for x in ['.' * 16] * (11 - len(r)) + r]
    for x, y, t in up: r[y][x:x + len(t)] = t
    assert all(len(x) == 16 for x in r), n; P[n] = [''.join(x) for x in r]
E_="................\n"; GG="################\n################"
p('start',E_*4+"........f.f.f...\n"+E_+GG)
p('boxes',E_*2+".....?.M........\n"+E_*2+"...........m....\n"+GG)
p('crates',E_*2+".......fff......\n"+E_+".......C.C......\n....C..CCC..m...\n"+GG)
p('steps',E_*2+".........ff.....\n.........BB.....\n......BB.BB.....\n...BB.BB.BB..m..\n"+GG,(12, 4, '==='),(12, 2, 'fff'))
p('gap1',E_*3+".......ff.......\n......f..f......\n"+E_+"#######..#######\n#######..#######")
p('gap2',E_*3+".....f....f.....\n......====......\n"+E_+"#####......#####\n#####......#####")
p('high',E_+"......ffff......\n......====......\n"+E_+"..===......===..\n.....m...m......\n"+GG,(7, 3, '==='),(12, 2, '=='),(12, 1, 'ff'))
p('mice',E_*3+"......?..?......\n"+E_+"....m....m...m..\n"+GG)
p('crow1',E_*2+"........c.......\n"+E_+"..f..f....f..f..\n"+E_+GG)
p('crow2',E_+"......c.....c...\n"+E_+"......fff.......\n.....=====......\n"+E_+"####.......#####\n####.......#####")
p('robo',E_*2+".......?M?......\n"+E_*2+"....C......r....\n"+GG)
p('robo2',E_*2+"....f.f...f.f...\n....===...===...\n"+E_+".....r......r...\n"+GG,(7, 4, '==='),(7, 3, '.f.'))
p('spid',E_*1+".....s....s.....\n"+E_*2+"...f...f...f....\n"+E_+GG)
p('spikes',E_*3+"....f......f....\n"+E_+"....^^....^^....\n"+GG)
p('spikes2',E_*3+"......fff.......\n......===....f..\n"+"...^^^^^^^^.....\n"+GG,(12, 4, '==='),(12, 3, '.f.'))
p('dog',E_*2+"...?....?.......\n"+E_*2+"...C......d.....\n"+GG)
p('dog2',E_*2+"......fff.......\n......===.......\n"+E_+"...d.....C...d..\n"+GG)
p('spring',E_+"........ffff....\n........====....\n"+E_*2+".....S.......m..\n"+GG,(2, 3, '=='),(2, 2, 'ff'))
p('wall',"..........fff...\n"+E_+"..........BBB...\n..........BBB...\n..........BBB...\n......S...BBB...\n"+GG,(1, 3, '==='),(1, 2, 'f.f'))
p('crumb',E_*3+"...ff.ff.ff.....\n...~~.~~.~~.....\n"+E_+"##...........###\n##...........###")
p('crumb2',E_*2+"......f....f....\n.....~~~..~~~...\n"+E_+"..=.............\n##............##\n##............##")
p('isle',E_*2+"...f...f...f....\n"+E_*2+".....m...f......\n###.###.###.####\n###.###.###.####")
p('isle2',E_+".......c........\n"+E_*3+"..........m.....\n##..##..####..##\n##..##..####..##")
p('tower',E_+"......f.L.f.....\n......=====.....\n"+E_+"...==......==...\n"+E_+"######^^^^######\n################",(12, 3, '==='),(12, 2, 'f.f'))
p('tunnel',"BBBBBBBBBBBBB...\nBBBBBBBBBBBBB...\n....f....f.f....\nBBBBBBBBBBBBB===\n................\n....m...r....m==\n"+GG,(0,4,'.............'))
p('tunnel2',"BBBBBBBBBBBBBBBB\n"+E_*3+".....^......^...\n.f...B..s...B.f.\n"+GG)
p('bell',E_*5+".......K........\n"+GG)
p('rest',E_*2+"....?.M.?.......\n"+E_*3+GG,(1, 7, '=='),(6, 3, '==='),(6, 2, 'fff'))
p('goal',E_*5+"...........GH...\n"+GG)
p('boss',"................\n................\n................\n................\n................\n................\n"+GG)
p('ferry',E_*3+"......f..f......\n"+E_*2+"###h.........###\n###..........###")
p('ferry2',E_*2+"......ff........\n......==........\n"+E_+"..............m.\n###h.........###\n###..........###")
p('lift',"...........ff...\n"+E_+"..........BBBB..\n..........BBBB..\n..........BBBB..\n.......v..BBBB..\n"+GG,(4, 3, '==='),(4, 2, 'fff'))
p('pier',E_*3+"....f.....f.....\n"+E_+"........b.......\n####..#####..###\n####p.#####p.###")
p('crabs',E_*3+".....?....?.....\n"+E_+"....b....C...b..\n"+GG)
p('net',E_+".......f.f......\n......=====.....\n"+E_+"..===......===..\n....b...m....b..\n"+GG,(1, 3, '==='),(1, 2, 'f.f'))

p('frogs',E_*3+"....f......f....\n"+E_+"....j......j....\n"+GG,(6,5,'====='),(7,4,'f.f'))
p('pond',E_*3+"......f..f......\n"+E_+"..j..........j..\n####..####..####\n####..####..####")
p('stairs',"................\n.......f.f......\n......=====.....\n................\n...==.......==..\n................\n................\n.==..........==.\n................\n####........####\n####........####",(1,7,'.==.........==.'),(4,5,'==....=='),(3,5,'..'))
p('stairs',"................\n......f..f......\n......====......\n................\n................\n...===....===...\n................\n==............==\n................\n####........####\n####........####",(7,4,'=='),(6,8,'f..f'))
p('dig',"................\n................\n................\n................\n................\n................\n......f..f......\n....CCCCCCCC....\n..m.CffCCffC....\n"+GG)
p('nest',E_+"...w.......w....\n"+E_+"......fff.......\n......===.......\n"+E_+GG,(11,4,'==='),(11,3,'f.f'))
p('ice',"................\n................\n................\n................\n....f....f......\n................\n........BBB.....\n...BBB..BBB..==.\n...BBB..BBB.....\n####........####\n####........####",(3,9,'###'),(3,10,'###'),(8,9,'###'),(8,10,'###'))
p('slope',"................\n................\n................\n................\n......ff.ff.....\n................\n......BBBBB.....\n....BBBBBBBBB...\n..BBBBBBBBBBBBj.\n"+GG)
p('bridge',"................\n................\n................\n................\n....f..?..f.....\n................\n................\n................\n.~~~..~~~~..~~~.\n#..............#\n#..............#")
p('crates2',"................\n................\n................\n.......L........\n................\n................\n......CC........\n.....CCCC.......\n....CCCCCC..r...\n"+GG)
P['boss']=['B........B......']*8+['B==....==B......']+['################']*2
P['boss']=['................']*7+['..==........==..']+['................']+['..############..']+['................']      # a platform that tilts on its axle, over slime
for _n,_r in P.items():                     # fish that lie on a row keep the same distance, and lie in the middle of what is under them
    for _q in _r:
        for _m in re.finditer(r'f(?:\.{0,2}f)+',_q): _x=[i for i,c in enumerate(_m.group()) if c=='f']; _g=[b-a for a,b in zip(_x,_x[1:])]; assert _g==_g[::-1],(_n,_q)
STAGES=[
 (0,'start boxes gap1 mice crates bell high spring gap2 steps goal'),
 (0,'start robo gap2 high spikes bell ferry dig wall gap1 crates2 robo2 rest goal'),
 (1,'start crow1 frogs isle steps spikes2 bell pond lift crow2 boxes spring goal'),
 (1,'start dog crow2 isle2 stairs tower bell ferry frogs spikes high crow1 dog2 goal'),
 (2,'start crow1 crumb isle wall bell crow2 spikes2 ferry2 dog stairs goal'),
 (2,'start isle2 lift crow2 crumb2 dog2 bell tower crumb isle wall crow1 ferry spikes goal'),
 (3,'start crabs pier ferry net bell crow1 pier crumb steps bridge rest goal'),
 (3,'start pier ferry2 crabs spikes2 lift bell net isle2 crow2 pier ferry tower goal'),
 (5,'start slope mice ice frogs bell stairs crow1 ferry steps dog rest goal'),
 (5,'start ice spikes2 bridge slope bell crow2 lift isle2 dog2 stairs ice crates goal'),
 (4,'start spid tunnel gap2 robo2 bell tunnel2 nest ferry spikes2 spid crumb rest goal'),
 (4,'start tunnel2 crumb2 spid tower nest bell lift tunnel isle robo ferry2 wall spikes goal'),
 (4,'boss')]
def build(names,cellar=False):
    r=['']*11
    for n in names.split():
        for i in range(11): r[i]+=P[n][i]
    if cellar and names!='boss':               # below the ground nothing hangs in the air: stones overhead reach up to the ceiling, and a spider hangs from some
        g=[list(x) for x in r]
        for x in range(len(g[0])):
            y=next((y for y in range(11) if g[y][x]!='.'),11)
            if y<5 and g[y][x]=='B' and any(g[k][x]!='B' for k in range(y,9)):
                for k in range(y): g[k][x]='B'
            for y in range(1,6):
                if g[y][x]=='s':
                    for a in(x-1,x,x+1):
                        for k in range(y-1):
                            if g[k][a]=='.': g[k][a]='B'
        r=[''.join(x) for x in g]
    return r
