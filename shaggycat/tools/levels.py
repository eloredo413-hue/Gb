"""Levels are strung together from 16 x 8 pieces.
. air  # ground  B block  = thin platform  C crate  ? box with fish  M box with milk  L box with a life
f fish  ^ spikes  S spring cushion  ~ crumbling plank  K bell (checkpoint)  G basket
m mouse  c crow  r robot  s spider  d dog"""
P = {}
def p(n, s): 
    r = s.strip('\n').split('\n'); assert len(r) == 8 and all(len(x) == 16 for x in r), (n, [len(x) for x in r]); P[n] = r
E_="................\n"; GG="################\n################"
p('start',E_*4+"........f.f.f...\n"+E_+GG)
p('boxes',E_*2+".....?.M........\n"+E_*2+"...........m....\n"+GG)
p('crates',E_*2+".......fff......\n"+E_+".......C.C......\n....C..CCC..m...\n"+GG)
p('steps',E_*2+".........ff.....\n.........BB.....\n......BB.BB.....\n...BB.BB.BB..m..\n"+GG)
p('gap1',E_*3+".......ff.......\n......f..f......\n"+E_+"#######..#######\n#######..#######")
p('gap2',E_*3+".....f....f.....\n......====......\n"+E_+"#####......#####\n#####......#####")
p('high',E_+"......ffff......\n......====......\n"+E_+"..===......===..\n.....m...m......\n"+GG)
p('mice',E_*3+"......?..?......\n"+E_+"....m....m...m..\n"+GG)
p('crow1',E_*2+"........c.......\n"+E_+"..f.f.f..f.f.f..\n"+E_+GG)
p('crow2',E_+"......c.....c...\n"+E_+"......fff.......\n.....=====......\n"+E_+"####.......#####\n####.......#####")
p('robo',E_*2+".......?M?......\n"+E_*2+"....C......r....\n"+GG)
p('robo2',E_*2+"....fff...fff...\n....===...===...\n"+E_+".....r......r...\n"+GG)
p('spid',E_*1+".....s....s.....\n"+E_*2+"...f..f..f..f...\n"+E_+GG)
p('spikes',E_*3+"....f......f....\n"+E_+"....^^....^^....\n"+GG)
p('spikes2',E_*3+"......fff.......\n......===....f..\n"+"...^^^^^^^^.....\n"+GG)
p('dog',E_*2+"...?....?.......\n"+E_*2+"...C......d.....\n"+GG)
p('dog2',E_*2+"......fff.......\n......===.......\n"+E_+"...d.....C...d..\n"+GG)
p('spring',E_+"........ffff....\n........====....\n"+E_*2+".....S.......m..\n"+GG)
p('wall',"...........ff...\n"+E_+"..........BBB...\n..........BBB...\n......=...BBB...\n......S...BBB...\n"+GG)
p('crumb',E_*3+"....f..f..f.....\n...~~.~~.~~.....\n"+E_+"##...........###\n##...........###")
p('crumb2',E_*2+"......f....f....\n.....~~~..~~~...\n"+E_+"..=.............\n##............##\n##............##")
p('isle',E_*2+".....f....f.....\n"+E_*2+"....fm...f......\n###.###.###.####\n###.###.###.####")
p('isle2',E_+".......c........\n"+E_*3+"..........m.....\n##..##..####..##\n##..##..####..##")
p('tower',E_+"......f.L.......\n......====......\n"+E_+"...==......==...\n"+E_+"######^^^^######\n################")
p('tunnel',"BBBBBBBBBBBBB...\nBBBBBBBBBBBBB...\n....f.f..f.f....\nBBBBBBBBBBBBB===\n................\n....m...r....m==\n"+GG)
p('tunnel2',"BBBBBBBBBBBBBBBB\n"+E_*3+".....^......^...\n.f...B..s...B.f.\n"+GG)
p('bell',E_*5+".......K........\n"+GG)
p('rest',E_*2+"....?.M.?.......\n"+E_*3+GG)
p('goal',E_*5+"...........GH...\n"+GG)
p('boss',"................\n................\n................\n................\n................\n................\n"+GG)
P['boss']=["B........B......","B........B......","B........B......","B........B......","B==....==B......","B........B......","################","################"]
P['boss']=[r[:10] for r in P['boss']]
STAGES=[
 (0,'start boxes gap1 mice crates bell high spring gap2 steps goal'),
 (0,'start robo gap2 high spikes bell mice wall gap1 robo2 rest goal'),
 (1,'start crow1 isle steps spikes2 bell dog gap2 crow2 boxes spring goal'),
 (1,'start dog crow2 isle2 tower bell robo spikes high crow1 dog2 goal'),
 (2,'start crow1 crumb isle wall bell crow2 spikes2 crumb2 dog gap2 goal'),
 (2,'start isle2 crow2 crumb2 dog2 tower bell crumb isle wall crow1 spikes goal'),
 (3,'start spid tunnel gap2 robo2 bell tunnel2 spikes2 spid crumb mice rest goal'),
 (3,'start tunnel2 dog2 crumb2 spid tower bell tunnel isle robo wall spikes rest goal'),
 (3,'boss')]
def build(names):
    r=['']*8
    for n in names.split():
        for i in range(8): r[i]+=P[n][i]
    return r
