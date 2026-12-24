"""new/gen/stages.c: the stages of the 3DS version. Half as long again as those of the DS version, with new pieces between the old ones (letters: see stages.py)"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'../../shaggycat-ds/tools'))
import stages as T
p=T.p; up=lambda a,b,s:{y:s for y in range(a,b)}
# --- two ways, one above the other
p('road1',{3:'..........f.f.f.',4:'.........=======',6:'.....f..........',7:'....====........',8:'f...............',9:'==..............',11:'.....f..f..f....',13:'S.......m.....m.'})
p('road2',{3:'.f.f.....f......',4:'=====...====....',7:'.............ff.',8:'............===.',11:'..f..f..........',13:'.....^^^....m...'})
p('zig',{3:'........f.f.....',4:'.......=====....',6:'...f............',7:'..====..........',8:'..........f.....',9:'.........====...',10:'....f...........',11:'...====.........',13:'.........m....m.'})
p('floors',{5:'......f..f......',6:'.....======.....',9:'..f..........f..',10:'.=====....=====.',13:'....m......m....'})
# --- over the drop
p('hops',{8:'......f..f......',9:'......====......',10:'...f........f...',11:'...==......==...',14:'##............##',15:'##............##'})
p('longa',{10:'....f..f...f..f.',11:'...~~~~...~~~~..',14:'###.............',15:'###.............'})
p('longb',{9:'....f...........',10:'...===.....f..f.',11:'.=........~~~~~.',14:'...............#',15:'...............#'})
p('ferry3',{7:'.......c........',10:'....f..f..f.....',13:'...h............',14:'##............##',15:'##............##'})
p('isle3',{9:'....f......f....',10:'...===....===...',13:'.......m........',14:'##....####....##',15:'##....####....##'})
p('lift3',{3:'...........f.f..',4:'..........=====.',7:'.........f..f...',8:'.........====...',12:'......v.........',13:'..m.............',14:'####........####',15:'####........####'})
# --- built things
p('gate',{4:'......f..f......',5:'.....======.....',8:'...BB......BB...',9:'...BB......BB...',10:'...BB.f..f.BB...',11:'...BBBBBBBBBB...',12:'................',13:'......m...m.....'})
p('fort',{8:'........r.......',9:'.....BBBBBB.....',10:'.....BBBBBB.....',11:'...BBBBBBBBBB...',12:'...BBBBBBBBBB...',13:'..BBBBBBBBBBBB..'})
p('hilla',{8:'............f.f.',9:'...........BBBBB',10:'........f..BBBBB',11:'.......BBBBBBBBB',12:'.......BBBBBBBBB',13:'...BBBBBBBBBBBBB'})
p('hillb',{8:'.f.....C........',9:'BBBBBBBBB...f...',10:'BBBBBBBBB.......',11:'BBBBBBBBBBBBB...',12:'BBBBBBBBBBBBB...',13:'BBBBBBBBBBBBB..m'})
p('stairs3',{4:'...........f.f.f',5:'...........=====',7:'......ff........',8:'......===.......',10:'..ff............',11:'..===...........',13:'........S...m...'})
p('shaft2',{4:'.......L........',**{y:'.....B...B......' for y in range(5,12)},13:'...........m....'})
p('nook',{5:'.......BBBBB....',6:'.......B........',7:'.......B.g......',8:'.......BBBBB==..',10:'...f............',11:'..====......f...',12:'...........===..',13:'.....m..........'})
p('pyr',{7:'.......ff.......',8:'.......CC.......',9:'......CCCC......',10:'......CffC......',11:'.....CCCCCC.....',12:'....CCCMMCCC....',13:'...CCCCCCCCCC.m.'})
# --- thorns
p('thorn1',{9:'.....f....f.....',10:'....===..===....',12:'................',13:'...^^^^^^^^^^...'})
p('thorn2',{7:'......f...f.....',8:'.....===.===....',11:'..===........===',13:'.....^^^..^^^...'})
# --- each with its own dwellers
p('birds',{7:'...c....c.......',10:'.....f.f.f.f....',11:'....=========...',13:'.....m...m......'})
p('robots',{7:'....f......f....',8:'...====..====...',10:'.......?M.......',13:'...C...r....r.C.'})
p('dogs',{9:'....f.f..f.f....',10:'....====.====...',13:'..C....d.....d..'})
p('leap',{10:'...f...f....f...',13:'j.........j.....',14:'###..###..###..#',15:'###..###..###..#'})
p('puffs',{9:'....f...f...f...',14:'###..##..##..###',15:'###p.##p.##p.###'})
p('docks',{7:'........f.f.....',8:'.......=====....',10:'..f..........f..',11:'.===........===.',13:'......b.........',14:'##..######..####',15:'##p.######p.####'})
p('crabs2',{9:'.....fff........',10:'....C...C.......',11:'...CC...CC......',12:'..CCC...CCC.....',13:'.CCCC.b.CCCC..b.'})
p('webs',{8:'...s....s....s..',10:'.....f....f.....',13:'....m.....r.....'})
p('bats',{8:'...w...w....w...',9:'....f....f......',10:'...===..===.....',13:'...^^^^^^^^.....'})
p('vault',{7:'BBBBB..BBBB..BBB',8:'................',9:'..f.f.....f.f...',10:'.=====...=====..',13:'....^^^^^^^^..m.'})
p('igloos',{8:'.........f.f....',10:'.....f...BBB....',11:'.........BBB....',12:'....BBB..BBB....',13:'....BBB..BBB..m.',14:'##..BBB..BBB..##',15:'##..BBB..BBB..##'})
p('drifts',{8:'.........f.f....',9:'........BBBB....',10:'....f...BBBB....',11:'...BBB..BBBB....',12:'...BBB..BBBB..j.',13:'.BBBBB..BBBBBB..'})
T.STAGES[:]=[
 (0,'start boxes gap1 yarnp mice zig crates floors bell high spring road1 road2 shaft gap2 steps gate mice hops rest goal',''),
 (0,'start robo gap2 mega high spikes robots stairs3 bell warp ferry fort dig out wall gap1 climb thorn1 crates2 robo2 lift3 goal','bonus1 bonus2'),
 (1,'start crow1 frogs yarnp isle hilla hillb steps spikes2 leap bell pond sky2 birds lift crow2 zig isle3 boxes spring goal',''),
 (1,'start dog crow2 isle2 stairs climb dogs tower road1 road2 bell warp ferry3 frogs out sky1 spikes nook high longa longb dog2 goal','bonus3 bonus4'),
 (2,'start crow1 crumb isle floors wall mega2 birds hops bell crow2 drop spikes2 stairs3 ferry2 pillars shaft2 dog isle3 stairs goal',''),
 (2,'start isle2 lift crow2 crumb2 dogs zig dog2 bell warp tower thorn2 crumb out isle longa longb crowsky wall fort climb ferry3 spikes goal','bonus1 bonus4'),
 (3,'start crabs pier ferry docks net yarnp crabs2 pyr bell crow1 pier shaft puffs crumb steps bridge isle3 rest goal',''),
 (3,'start pier ferry2 crabs mega docks spikes2 lift3 bell warp net isle2 out crabs2 crow2 puffs pier hops ferry3 stairs3 tower goal','bonus3 bonus2'),
 (5,'start slope mice ice drifts frogs yarnp igloos stairs bell sky2 crow1 hilla hillb ferry steps leap dog gate rest goal',''),
 (5,'start ice spikes2 bridge slope drifts climb dogs bell crow2 warp lift3 isle2 out thorn2 dog2 igloos pillars longa longb ice crates goal','bonus1 bonus4'),
 (4,'start spid tunnel gap2 robo2 yarnp webs bats bell tunnel2 nest drop ferry vault spikes2 hops spid robots crumb rest goal',''),
 (4,'start tunnel2 crumb2 spid mega2 webs tower nest bell warp lift3 bats out climb isle vault robo ferry2 thorn1 crowsky wall fort goal','bonus3 bonus2'),
 (4,'boss','')]
if __name__=='__main__':
    os.environ['STAGES3']=os.path.join(H,'../new/gen'); import newstages
    for i in range(13): th,m,f,w,W=T.stage(i); assert W<=512; print(i,'columns',w,W,'foes',len(f))
