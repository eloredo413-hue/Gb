"""(Color: at most three fish in a row, a line of its screen holds ten sprites) Levels are strung together from 16 x 8 pieces.
. air  # ground  B block  = thin platform  C crate  ? box with fish  M box with milk  L box with a life
f fish  ^ spikes  S spring cushion  ~ crumbling plank  K bell (checkpoint)  G basket
m mouse  j frog  w bat  c crow  r robot  s spider  d dog  b crab  p puffer fish  h ferry  v lift"""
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
p('high',E_+"......fff.......\n......===.......\n"+E_+"..===......===..\n.....m...m......\n"+GG)
p('mice',E_*3+"......?..?......\n"+E_+"....m....m...m..\n"+GG)
p('crow1',E_*2+"........c.......\n"+E_+"..f..f....f..f..\n"+E_+GG)
p('crow2',E_+"......c.....c...\n"+E_*2+"......fff.......\n.....=====......\n####.......#####\n####.......#####")
p('robo',E_*2+".......?M?......\n"+E_*2+"....C......r....\n"+GG)
p('robo2',E_*3+"....f.f...f.f...\n....===...===...\n.....r......r...\n"+GG)
p('spid',E_*1+".....s....s.....\n"+E_*2+"...f...f...f....\n"+E_+GG)
p('spikes',E_*3+"....f......f....\n"+E_+"....^^....^^....\n"+GG)
p('spikes2',E_*3+"......ff........\n.....====....f..\n....^^^^^^......\n"+GG)
p('dog',E_*2+"...?....?.......\n"+E_*2+"...C......d.....\n"+GG)
p('dog2',E_*2+"......fff.......\n......===.......\n"+E_+"...d.....C...d..\n"+GG)
p('spring',E_+"........fff.....\n........===.....\n"+E_*2+".....S.......m..\n"+GG)
p('wall',"..........fff...\n"+E_+"..........BBB...\n..........BBB...\n..........BBB...\n......S...BBB...\n"+GG)
p('crumb',E_*3+"....f..f..f.....\n...~~.~~~.~~....\n"+E_+"##...........###\n##...........###")
p('crumb2',E_*2+"......f....f....\n.....~~~..~~~...\n"+E_+"..=.............\n##............##\n##............##")
p('isle',E_*2+".....f...f......\n"+E_+".....f...f......\n.....m..........\n###.###.###.####\n###.###.###.####")
p('isle2',E_+".......c........\n"+E_*3+"..........m.....\n##..##..####..##\n##..##..####..##")
p('tower',E_+"......f.L.f.....\n......=====.....\n"+E_+"...==......==...\n"+E_+"######^^^^######\n################")
p('tunnel',"BBBBBBBBBBBBB...\nBBBBBBBBBBBBB...\n....f...f...f...\nBBBBBBBBBBBBB===\n................\n....m...r....m==\n"+GG)
p('tunnel2',"BBBBBBBBBBBBBBBB\n"+E_*3+".....^......^...\n.f...B..s...B.f.\n"+GG)
p('bell',E_*5+".......K........\n"+GG)
p('rest',E_*2+"....?.M.?.......\n"+E_*3+GG)
p('goal',E_*5+"...........GH...\n"+GG)
p('boss',"................\n................\n................\n................\n................\n................\n"+GG)
p('ferry',E_*3+"......f..f......\n"+E_*2+"###h.........###\n###..........###")
p('ferry2',E_*3+"......ff........\n......==........\n..............m.\n###h.........###\n###..........###")
p('lift',"...........ff...\n"+E_+"..........BBBB..\n..........BBBB..\n..........BBBB..\n.......v..BBBB..\n"+GG)
p('pier',E_*3+"....ff.....ff...\n"+E_+"........b.......\n####..#####..###\n####p.#####p.###")
p('crabs',E_*3+".....?....?.....\n"+E_+"....b....C...b..\n"+GG)
p('net',E_+".......f.f......\n......=====.....\n"+E_+"..===......===..\n....b...m....b..\n"+GG)
p('frogs',E_*2+".......f.f......\n....f.......f...\n......=====.....\n....j......j....\n"+GG)
p('pond',E_*3+"......f..f......\n"+E_+"..j..........j..\n####..####..####\n####..####..####")
p('stairs',E_+"......f..f......\n......====......\n"+E_+"...===....===...\n......f..f......\n####........####\n####........####")
p('dig',E_*3+"......f..f......\n....CCCCCCCC....\n..m.CCfCCfCC....\n"+GG)
p('nest',"...w.......w....\n"+E_*2+"......fff.......\n......===.......\n"+E_+GG)
p('ice',E_+"....f....f......\n"+E_+"........BBB.....\n...BBB..BBB..==.\n...BBB..BBB.....\n######..###.####\n######..###.####")
p('slope',E_+"......ff.ff.....\n"+E_+"......BBBBB.....\n....BBBBBBBBB...\n..BBBBBBBBBBBBj.\n"+GG)
p('bridge',E_*3+"..f....??....f..\n"+E_*2+"#~~~..~~~~..~~~#\n#..............#")
p('bridge2',E_*2+"..f....??....f..\n"+E_*2+"B~~~..~~~~..~~~B\n#..............#\n#..............#")   # over the water: clear of the waves
p('crates2',".......L........\n"+E_*2+"......CC........\n.....CCCC.......\n....CCCCCC..r...\n"+GG)
P['boss']=["B........B......","B........B......","B........B......","B........B......","B==....==B......","B........B......","################","################"]
P['boss']=[r[:10] for r in P['boss']]
P['steps2']=P['steps'][:5]+[P['steps'][5][:15]+'B']+P['steps'][6:]              # one more step at its end
STAGES=[
 (0,'start boxes gap1 mice crates bell high spring gap2 steps goal'),
 (0,'start robo gap2 high spikes bell ferry dig wall gap1 crates2 robo2 rest goal'),
 (1,'start crow1 frogs isle steps spikes2 bell pond lift crow2 boxes spring goal'),
 (1,'start dog crow2 isle2 stairs tower bell ferry frogs spikes high crow1 dog2 goal'),
 (2,'start crow1 crumb isle wall bell crow2 spikes2 ferry2 dog stairs goal'),
 (2,'start isle2 lift crow2 crumb2 dog2 bell tower crumb isle wall crow1 ferry spikes goal'),
 (3,'start crabs pier ferry net bell crow1 pier crumb steps2 bridge2 rest goal'),
 (3,'start pier ferry2 crabs spikes2 lift bell net isle2 crow2 pier ferry tower goal'),
 (5,'start slope mice ice frogs bell stairs crow1 ferry steps dog rest goal'),
 (5,'start ice spikes2 bridge slope bell crow2 lift isle2 dog2 stairs ice crates goal'),
 (4,'start spid tunnel gap2 robo2 bell tunnel2 nest ferry spikes2 spid crumb rest goal'),
 (4,'start tunnel2 crumb2 spid tower nest bell lift tunnel isle robo ferry2 wall spikes goal'),
 (6,'boss')]
def build(names):
    r=['']*8
    for n in names.split():
        for i in range(8): r[i]+=P[n][i]
    return r
