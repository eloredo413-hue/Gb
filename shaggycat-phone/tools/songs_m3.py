"""The songs of the modern Shaggy Cat 3D: the tunes of its places, each with a band of its own, much larger than before; new middle parts"""
from songs_m import *
T.update(
title_m3="E6:6 C6 A5:4 C6:4 B5:6 G5 E5:8 A5:6 C6 F6:4 C6:4 E6:4 D6 C6 G5:8 F5:4 A5:4 D6:4 F6:4 E6:6 C6 A5:8 F#5:4 A5:4 D6:4 E6:4 D6:8 B5:4 G5:4",
harbor_m3="D6:4 F6 D6 A#5:4 D6:4 C6:4 A5 C6 F5:4 A5:4 G5 C6 E6 G6 E6:4 C6:4 F6:4 E6 D6 A5:8 D6 F6 A#5 D6 F6:4 D6:4 C6 F6 A5 C6 F6:4 C6:4 D6 B5 G5 B5 D6:4 F6:4 E6:6 C6 G5:4 -:4",
snow_m3="C6:4 E6:4 A5:8 B5:4 G5:4 E5:8 A5:4 C6:4 F6:4 C6:4 G5:6 C6 E6:8 D6:4 F6:4 A5:8 C6:4 E6:4 A5:8 A5 C6 F6:4 C6:4 A5:4 B5:4 D6:4 G5:8",
)
def play(B,t,c,*L):
    """L: (tune, instrument, stem, how loud, pan, how high, more)"""
    for q in L: m,i,s,v,p,u=q[:6]; B.lead(t,T.get(m,m),i,s,v,p,u,**(dict(ch=c)|(q[6] if len(q)>6 else {})))
H_=dict(hold=1); SL=dict(hold=1,slide=1); TW=lambda v:dict(second=v); HT=lambda v:dict(hold=1,second=v)
def roll(B,t,n): B.drums(t+(n-1)*16,1,{47:'....3.4.4.5.5678',38:'........2.3.4567'},kit=48,stem='perc')
@song('title_m3',bpm=112,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(3.1,5000),loud=.142)      # the great journey: starts with a music box, ends with everybody
def _(B,t,p):
    A=CH('C Am7 Em G7 C Am7 Dm7+G7 C'); Bb=CH('F G Em Am Dm7 G C C7'); Cc=CH('Am Em F C Dm7 Am D9 G7'); c={'i':CH('C F Am7 G7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); B.key=2 if p=='a3' else 0; big=p in('a2','b2','a3')
    B.comp(t,c,46,arp(HARP,5),stem='spark',vol=.58,mid=60,pan=38); B.comp(t,c,49,'0-15.9-5',stem='pad',vol=.44 if not big else .60,mid=62,hold=1)
    if p=='i': play(B,t,c,("E6:2 G6 C7:4 G6:4 E6:4 F6 A6 C7:4 A6:4 F6:4 E6 G6 C7:4 A6:4 E6:4 D6 F6 G6:4 B6:8",8,'spark',.85,76,0)); B.comp(t+32,c[2:],52,'0-15.9-6',stem='horns',vol=.6,mid=62,hold=1); B.bass(t,c,43,'1@0-15.6',vol=.6); roll(B,t,4); return
    cello(B,t,c,.7 if not big else .86,'1@0-6 5@8-6' if p in('a','b') else '1@0-2.6 1@4-1.2 1@6-1.2 5@8-2.6 5@12-1.2 1@14-1.2')
    if p=='a': play(B,t,c,('title_a',68,'lead',.80,60,0,H_),('title_a',11,'spark',.34,96,0)); B.comp(t,c,45,'0-1.2-6 4-1-5 8-1.2-6 12-1-5',vol=.56,mid=57,pan=84)
    if p=='b': play(B,t,c,('title_b',60,'lead',.84,78,0,HT(.55)),('title_b',73,'spark',.5,50,0,H_)); timp(B,t,c,.45)
    if p=='c': play(B,t,c,('title_m3',42,'lead',.86,70,-12,SL),('title_m3',69,'horns',.5,46,0,H_)); B.comp(t,c,52,'0-15.9-6',stem='horns',vol=.55,mid=62,hold=1); B.comp(t,c,0,'0-2-06 2-2-24 4-2-35 6-2-24 8-2-46 10-2-34 12-2-25 14-2-34',vol=.52,pan=50,mid=60)
    if big:
        M='title_'+p[0]; B.comp(t,c,48,RUN,stem='pad',vol=.54,mid=61,pan=44); play(B,t,c,(M,56 if p!='b2' else 48,'lead',.84,60,0 if p!='b2' else 0,HT(.62)),(M,60,'horns',.78,84,-12,H_),(M,48 if p!='b2' else 72,'spark',.58,44,0,H_)); timp(B,t,c,.8)
        B.drums(t,n,{38:'6.445.4.6.445.55',36:'8...4...7...4...',49:'................'},kit=48,vol=.74); B.bass(t,c,116,'1@0-2 1@6-1 5@8-2 1@14-1',stem='perc',vol=.7,lo=40); B.crash(t,49,'8')
        if p=='a3': B.comp(t,c,52,'0-15.9-8',stem='horns',vol=.62,mid=62,hold=1); play(B,t,c,(M,9,'spark',.42,100,12)); B.crash(t+64,49,'7')
    roll(B,t,n)
@song('hub_m3',bpm=112,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.8,5400),mx=dict(drums=.62),loud=.138)      # a sunny morning in the yard: guitars, a clarinet, strings
def _(B,t,p):
    A=CH('CM9 Am9+CM9 FM9 G13 CM9 Am9 Dm9+G13 C6'); Bb=CH('Am9 FM9 Dm9 CM9 Am9 Dm9 D9 G13'); Cc=CH('FM9 Fm6 Em7 Am9 Dm9 G13 CM9 G13'); c={'i':CH('CM9 Am9 Dm9 G13'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('b','a2','b2','a3')
    B.comp(t,c,24,'0-1.6-b7 0-2-t6 3-1.6-t5 6-1.6-t7 8-1.6-b6 11-1.6-t5 14-1.6-t6/0-1.6-b7 2-1.6-t5 6-1.6-t7 8-1.6-b6 10-1.6-t5 13-1.4-t5',vol=.76,pan=32,mid=58,strum=.05,lvl=106); B.comp(t,c,25,'2-1-t4 6-1-t5 10-1-t4 14-1-t5',vol=.40,pan=98,mid=62,strum=.06)
    if p=='i': play(B,t,c,("G5 B5 D6 E6 D6:4 B5:4 C6 B5 A5 G5 E5:8 F5 A5 C6 E6 D6:4 A5:4 B5:3 A5:1 G5 F5 E5:4 D5:4",24,'spark',.8,72,0)); return
    B.bass(t,c,32,'1@0-2.8 5@3-.8 5@4-3 5@11-.8 1@12-3/1@0-2.8 5@3-.8 5@4-3 n@14-1.6',vol=.86); B.drums(t,n,{37:'4..4..4...4..4..',36:'6...4.5.6...4...',42:'3.4.3.4.3.4.3.4.'},kit=40,vol=.72); B.drums(t,n,{70:'4232423242324232',64:'....3.33....3.3.'},stem='perc')
    if big: B.comp(t,c,49,'0-15.8-5',stem='pad',vol=.56,mid=64,hold=1)
    if p=='a': play(B,t,c,('hub_a',71,'lead',.82,62,0,H_))
    if p=='b': play(B,t,c,('hub_b',73,'lead',.76,56,0,H_),('hub_b',42,'horns',.6,88,-12,H_)); B.comp(t,c,46,arp(HARP,4),stem='spark',vol=.46,mid=60,pan=90)
    if p=='a2': play(B,t,c,('hub_a',40,'lead',.80,52,0,SL),('hub_a',71,'horns',.56,86,-12,H_),('hub_a',9,'spark',.34,100,12))
    if p=='c': play(B,t,c,('hub_c',0,'lead',.80,60,0),('hub_c',68,'horns',.5,86,0,H_)); B.comp(t,c,44,'0-15.8-4',stem='pad',vol=.42,mid=64,hold=1)
    if p=='b2': play(B,t,c,('hub_b',48,'lead',.76,50,0,H_),('hub_b',60,'horns',.6,84,-12,H_),('hub_b',73,'spark',.5,96,12)); B.comp(t,c,45,'0-1-6 3-1-5 6-1-6 8-1-5 11-1-5 14-1-6',vol=.5,mid=62,pan=86)
    if p=='a3': play(B,t,c,('hub_a',59,'lead',.78,60,0,HT(.45)),('hub_a',73,'horns',.56,40,0,H_),('hub_a',12,'spark',.5,96,0)); B.crash(t,49,'4')
    B.fill(t+(n-1)*16,0,.5)
@song('slide_m3',bpm=168,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.1,5000),loud=.160)      # down the endless slide: a surf band before a whole orchestra
def _(B,t,p):
    A=CH('C Am F C C F+C Dm7+G7 C'); Bb=CH('Am G F C Am G Dm7 G7'); Cc=CH('Am Am Dm Am E7 E7 Am G7'); c={'i':CH('Am G F E7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('b','a2','b2','a3')
    B.bass(t,c,33,'1@0-1.7 1@2-1.7 5@4-1.7 1@6-1.7 1@8-1.7 1@10-1.7 5@12-1.7 6@14-1.7/1@0-1.7 1@2-1.7 5@4-1.7 1@6-1.7 8@8-1.7 6@10-1.7 5@12-1.7 n@14-1.7',vol=.92); B.comp(t,c,27,'0-1.6-b6 2-.8-t5 3-.8-t4 6-1.4-t7 10-.8-t5 11-.8-t4 14-1.4-t7',vol=.50,pan=28,mid=55); B.comp(t,c,48,RUN,stem='pad',vol=.46 if big or p=='i' else .30,mid=62,pan=92)
    if p=='i': play(B,t,c,("E6:1 E6:1 E6:1 E6:1 D6:1 D6:1 D6:1 D6:1 C6:1 C6:1 C6:1 C6:1 B5:1 B5:1 A5:1 A5:1 D6:1 D6:1 D6:1 D6:1 C6:1 C6:1 C6:1 C6:1 B5:1 B5:1 B5:1 B5:1 A5:1 A5:1 G5:1 G5:1 C6:1 C6:1 C6:1 C6:1 B5:1 B5:1 B5:1 B5:1 A5:1 A5:1 A5:1 A5:1 G5:1 G5:1 F5:1 F5:1 E5 G#5 B5 D6 E6:4 -:4",27,'lead',.88,60,-12,dict(lvl=112))); B.comp(t,c,57,'0-7.5-7 8-7.5-7',stem='horns',vol=.55,mid=54,hold=1)
    if p=='a': play(B,t,c,('slide_a',27,'lead',.88,58,-12,dict(slide=1,lvl=112)),('slide_a',13,'spark',.42,92,0))
    if p=='b': play(B,t,c,('slide_b',56,'lead',.84,62,-12,HT(.6)),('slide_b',48,'spark',.60,40,0,H_)); B.comp(t,c,60,'0-15.6-6',stem='horns',vol=.5,mid=57,hold=1,pan=88)
    if p=='a2': play(B,t,c,('slide_a',66,'lead',.82,60,-12,dict(slide=1,second=.5)),('slide_a',27,'horns',.74,88,-12),('slide_a',72,'spark',.42,40,0)); B.comp(t,c,61,'0-1.2-7 6-1-7 12-1.2-7',stem='horns',vol=.5,mid=58,pan=80)
    if p=='c': play(B,t,c,('slide_c',27,'lead',.90,60,-12,dict(lvl=114)),('slide_c',56,'horns',.62,88,0,dict(art=.7))); B.bass(t,c,116,'1@0-2 1@6-1 1@8-2 1@14-1',stem='perc',vol=.7,lo=40)
    if p=='b2': play(B,t,c,('slide_b',29,'lead',.76,60,-12,SL|dict(lvl=108)),('slide_b',48,'spark',.62,40,0,H_),('slide_b',60,'horns',.72,86,-12,H_)); B.comp(t,c,52,'0-15.6-6',stem='pad',vol=.42,mid=62,hold=1)
    if p=='a3': play(B,t,c,('slide_a',27,'lead',.86,54,-12,dict(slide=1,lvl=112)),('slide_a',56,'horns',.74,84,0,TW(.6)),('slide_a',48,'spark',.56,40,0)); B.comp(t,c,57,'0-3-7 6-1.5-6 8-3-7 14-1.5-6',stem='horns',vol=.5,mid=53,pan=100)
    B.drums(t,n,{36:'8...7...8.7.7...',38:'....8..7....8...',42:'5.4.5.4.5.4.5.4.'} if p!='c' else {36:'8...8...8...8...',38:'....8..7..7.8...',45:'7.55....7.55....',43:'....7.55....7.55'},vol=.92); B.drums(t,n,{54:'....6.......6...'},stem='perc'); B.crash(t); B.fill(t+(n-1)*16,2 if p in('i','b') else 3)
@song('garden_m3',bpm=116,sw16=.10,order=[('i',2),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.4,5400),mx=dict(drums=.55),loud=.140)      # a reel that a whole village joins in
def _(B,t,p):
    A=CH('G D Em C+D G D C+D G'); Bb=CH('Em D C G Em D C+D G'); Cc=CH('Em C G D Em C Am7 D7'); c={'i':CH('G D'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('a2','b2','a3')
    B.comp(t,c,25,'0-2-7 2-1-t4 4-1.5-7 6-1-t5 8-2-7 10-1-t4 12-1.5-7 14-1-t5 15-1-t4' if p!='c' else '0-3-5 6-2-4 8-3-5 14-2-4',vol=.62,pan=34,mid=57,strum=.07,lvl=104); B.drums(t,n,{45:'7..45.4.6..45.44' if p!='c' else '6.....4.5.......'},kit=48,vol=.74,stem='perc')
    if p=='i': play(B,t,c,("D5:1 G5:1 B5:1 D6:1 G6:4 D6:1 B5:1 G5:1 D5:1 B5:4 D5:1 F#5:1 A5:1 D6:1 F#6:4 D6:1 C6:1 A5:1 F#5:1 D5:4",46,'spark',.74,80,0)); return
    B.bass(t,c,32,'1@0-3 5@4-2 1@8-3 5@12-2' if p!='c' else '1@0-7 5@8-7',vol=.84); B.comp(t,c,49,'0-15.6-5',stem='pad',vol=.36 if not big else .54,pan=60,mid=62,hold=1)
    if p=='a': play(B,t,c,('reel_a',110,'lead',.80,54,0))
    if p=='b': play(B,t,c,('reel_b',78,'lead',.60,62,0,H_|dict(lvl=98)),('reel_b',46,'spark',.55,92,0)); B.comp(t,c,21,'0-15.6-4',stem='horns',vol=.36,pan=86,mid=60,hold=1)
    if p=='c': play(B,t,c,('garden_m',42,'lead',.86,70,-12,SL),('garden_m',68,'horns',.56,46,0,H_)); B.comp(t,c,46,arp(HARP,5),stem='spark',vol=.62,mid=58,pan=92)
    if p=='a2': play(B,t,c,('reel_a',110,'lead',.78,48,0,TW(.45)),('reel_a',78,'horns',.46,78,0),('reel_a',60,'spark',.55,90,-12,H_))
    if p=='b2': play(B,t,c,('reel_b',48,'lead',.76,50,0,H_),('reel_b',60,'horns',.70,84,-12,H_),('reel_b',110,'spark',.5,40,0)); cello(B,t,c,.7); timp(B,t,c,.5)
    if p=='a3': play(B,t,c,('reel_a',110,'lead',.80,48,0,TW(.45)),('reel_a',72,'spark',.44,96,0),('reel_a',56,'horns',.62,82,-12,dict(second=.5,art=.8))); B.comp(t,c,48,'0-1-6 3-1-5 6-1-6 8-1-6 11-1-5 14-1-6',stem='pad',vol=.46,mid=64); timp(B,t,c,.6)
    if big: B.drums(t,n,{38:'3.4.5.343.4.5.34',36:'7.......6.......',54:'....5.......5...'},kit=48,vol=.62); B.crash(t,49,'6')
    B.fill(t+(n-1)*16,0,.5) if p!='c' else roll(B,t,n)
@song('house_m3',bpm=104,sw16=.22,order=[('i',2),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.2,5200),loud=.140)      # a lazy big band in the living room
def _(B,t,p):
    A=CH('F F A# F F D7 G7+C7 F'); Bb=CH('Dm A7 Dm D7 Gm G7 C7 C7'); Cc=CH('C6 A7 Dm7 G7 C6 A7 D9 G7'); c={'i':CH('F C7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); B.key=5 if p=='c' else 0; big=p in('a2','b2','a3')
    B.bass(t,c,32,'1@0-3 3@4-3 5@8-3 6@12-3/1@0-3 5@4-3 6@8-3 n@12-3',vol=.92); B.comp(t,c,0,'2-1-5 7-1-6 10-1-5 15-1-6/3-1-6 6-1-5 11-1-6 14-1-5',vol=.56,pan=44,mid=60); B.drums(t,n,{42:'5...5.4.5...5.4.',51:'4...5..34...5..3',37:'....5.......5...'} if not big else {51:'6...6..46...6..4',38:'....6..2....6..3',36:'5...4...5...4..3',44:'....5.......5...'},kit=40 if not big else 32,vol=.70)
    if p=='i': play(B,t,c,("C5:1 F5:1 A5:1 C6:1 F6:1 C6:1 A5:1 F5:1 G#5:1 A5:1 C6:2 F5:4 E5:1 G5:1 A#5:1 C6:1 E6:1 C6:1 A#5:1 G5:1 C6:4 -:4",11,'spark',.9,70,0)); return
    if p=='a': play(B,t,c,('rag_a',11,'lead',.86,66,0))
    if p=='b': play(B,t,c,('rag_b',71,'lead',.82,58,0,SL),('rag_b',26,'spark',.4,92,-12))
    if p=='a2': play(B,t,c,('rag_a',59,'lead',.82,58,0,dict(slide=1,second=.5)),('rag_a',66,'horns',.6,86,-12,dict(second=.5))); B.comp(t,c,61,'/6-1-7 14-1-8',stem='horns',vol=.55,pan=40,mid=60)
    if p=='c': play(B,t,c,('house_m',72,'lead',.62,62,0,dict(art=.8,lvl=98)),('house_m',45,'spark',.62,86,-12)); B.comp(t,c,49,'0-15.6-4',stem='pad',vol=.42,mid=62,hold=1)
    if p=='b2': play(B,t,c,('rag_b',56,'lead',.82,60,0,dict(slide=1,second=.6)),('rag_b',57,'horns',.62,88,-12)); B.comp(t,c,65,'0-5-6 6-1-7 8-5-6 14-1-7',stem='horns',vol=.46,pan=38,mid=58)
    if p=='a3': play(B,t,c,('rag_a',56,'lead',.82,56,0,TW(.6)),('rag_a',66,'horns',.64,88,-12,TW(.5)),('rag_a',11,'spark',.5,96,0),); B.comp(t,c,61,'2-1-6 6-1-7 10-1-6 14-1-8',stem='horns',vol=.5,pan=40,mid=58); B.crash(t,49,'6')
    B.fill(t+(n-1)*16,0 if not big else 2,.6)
@song('harbor_m3',bpm=116,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.7,5200),loud=.145)      # warm wind: steel pans, marimba, trumpets, congas
def _(B,t,p):
    A=CH('F A# C F A# F C7 F'); Bb=CH('A# C Am Dm Gm C7 F F7'); Cc=CH('A# F C Dm A# F G7 C7'); c={'i':CH('F Dm A# C7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('b','a2','b2','a3')
    B.comp(t,c,24,'0-1.2-7 3-1.2-5 6-1.2-7 8-1.2-5 11-1.2-6 14-1.2-6',vol=.62,pan=34,mid=60,strum=.05); B.comp(t,c,12,'0-1-06 2-1-24 3-1-15 6-1-26 8-1-04 10-1-25 11-1-14 14-1-26',vol=.62,pan=94,mid=62); B.bass(t,c,33,'1@0-2.6 5@3-2.6 1@6-1.6 5@10-1.6 1@12-1.6 3@14-1.6/1@0-2.6 5@3-2.6 8@6-1.6 5@10-1.6 n@14-1.6',vol=.92)
    B.drums(t,n,{64:'5..5..6.5..5.66.',63:'..4.....4.4.....',70:'5353535353535353',75:'5..5..5...5.5...'},stem='perc',vol=.9); B.drums(t,n,{36:'7...7...7...7...',37:'...5..5....5..5.',42:'..5...5...5...5.'},kit=0,vol=.72)
    if p=='i': play(B,t,c,("F5:3 F5:1 A5 C6 F6:4 -:4 D6:3 D6:1 A5 F5 D5:4 -:4 A#5:3 A#5:1 D6 F6 A#5:4 -:4 C6 D6 E6 G6 C6:4 -:4",114,'lead',.86,58,0)); return
    if big: B.comp(t,c,49,'0-15.6-5',stem='pad',vol=.46,mid=64,hold=1)
    if p=='a': play(B,t,c,('harbor_a',114,'lead',.88,60,0))
    if p=='b': play(B,t,c,('harbor_b',56,'lead',.82,62,0,HT(.55)),('harbor_b',114,'spark',.52,92,0)); B.comp(t,c,57,'0-1.4-7 6-1-6 12-1.2-7',stem='horns',vol=.46,mid=55,pan=98)
    if p=='a2': play(B,t,c,('harbor_a',73,'lead',.76,58,0),('harbor_a',12,'spark',.56,94,0),('harbor_a',56,'horns',.60,40,-12,dict(second=.5,art=.7)))
    if p=='c': play(B,t,c,('harbor_m3',24,'lead',.86,60,0),('harbor_m3',114,'spark',.5,92,0)); B.comp(t,c,52,'0-15.6-5',stem='pad',vol=.42,mid=62,hold=1)
    if p=='b2': play(B,t,c,('harbor_b',48,'lead',.76,50,0,H_),('harbor_b',60,'horns',.70,86,-12,H_),('harbor_b',114,'spark',.55,94,0)); B.crash(t,49,'6')
    if p=='a3': play(B,t,c,('harbor_a',114,'lead',.86,60,0,TW(.45)),('harbor_a',56,'horns',.70,84,0,dict(second=.55,art=.8)),('harbor_a',72,'spark',.42,40,0)); B.comp(t,c,57,'0-3-7 6-1.5-6 8-3-7 14-1.5-6',stem='horns',vol=.48,mid=53,pan=100); B.crash(t,49,'7')
    B.fill(t+(n-1)*16,1 if not big else 3,.7)
@song('roof_m3',bpm=112,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.0,4800),mx=dict(drums=.6),loud=.142)      # a great tango: bandoneon, solo violin, piano, all the strings
def _(B,t,p):
    A=CH('Am Dm6 Am Dm6 F Dm6+E7 Bm7b5+E7 Am'); Bb=CH('F G Em Am F G Am E7'); Cc=CH('Dm Am E7 Am Dm Am B7 E7'); c={'i':CH('Am Dm6 E7 Am'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('a2','b2','a3')
    q='0-1.2-9 3-1.2-7 6-1.2-8 8-1.2-6 11-1.2-7 14-1-7' if p[0]!='b' else '0-3-6 6-1.5-5 8-3-6 14-1.5-5'; B.comp(t,c,0,q,vol=.60,pan=46,mid=52); B.comp(t,c,48,q if p[0]!='b' else '0-15.8-6',stem='pad',vol=.58,pan=74,mid=61,hold=p[0]=='b'); B.bass(t,c,43,'1@0-1.6 1@3-1.4 5@6-1.6 8@8-1.6 5@11-1.4 1@14-1.4/1@0-1.6 1@3-1.4 5@6-1.6 8@8-1.6 5@11-1.4 n@14-1.4',vol=.92)
    if p=='i': play(B,t,c,("E6:3 D#6:1 E6:4 C6:4 A5:4 F6:3 E6:1 D6:4 A5:4 F5:4 G#5 B5 D6 F6 E6:4 D6:4 C6:3 B5:1 A5:6 -:6",40,'lead',.86,58,0,SL)); return
    if p=='a': play(B,t,c,('roof_a',23,'lead',.86,60,12,dict(art=.86,hold=1)))
    if p=='b': play(B,t,c,('roof_b',40,'lead',.84,56,0,SL),('roof_b',42,'horns',.62,88,-12,H_)); B.comp(t,c,46,arp(HARP,5),stem='spark',vol=.54,mid=58,pan=94)
    if p=='a2': play(B,t,c,('roof_a',48,'lead',.78,50,12,H_),('roof_a',23,'horns',.68,86,0,dict(second=.55,art=.85)),('roof_a',0,'spark',.5,94,0))
    if p=='c': play(B,t,c,('tango_c',42,'lead',.86,64,-12,SL),('tango_c',0,'spark',.52,92,0)); B.comp(t,c,44,'0-15.8-5',stem='horns',vol=.46,mid=62,hold=1)
    if p=='b2': play(B,t,c,('roof_b',48,'lead',.78,50,0,H_),('roof_b',60,'horns',.66,84,-12,H_),('roof_b',23,'spark',.56,94,0,H_)); timp(B,t,c,.5)
    if p=='a3': play(B,t,c,('roof_a',40,'lead',.84,56,12,SL|dict(second=.5)),('roof_a',23,'horns',.72,86,0,dict(second=.55,art=.85)),('roof_a',56,'spark',.42,40,0,dict(art=.7))); B.comp(t,c,57,'0-1.2-7 6-1.2-7 11-1.2-6',stem='horns',vol=.46,mid=54,pan=96); timp(B,t,c,.6); B.crash(t,49,'6')
    B.drums(t,n,{37:'5.......5.....4.' if p[0]!='b' else '....4.......4...',36:'6...4...6...4...',42:'..3...3...3...33'},kit=40,vol=.7); B.drums(t,n,{75:'6..6..6...6.6...' if big or p=='c' else '................',70:'3.3.3.3.3.3.3.3.'},stem='perc',vol=.8); B.drums(t+(n-1)*16,1,{38:'........3.4.5566'},kit=48)
@song('snow_m3',bpm=96,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(3.4,5600),mx=dict(drums=.55),loud=.138)      # the hill under the stars: a piano, a cello, then the whole sky
def _(B,t,p):
    A=CH('CM9 FM9 CM9 G Am9 FM9 G7 C'); Bb=CH('FM9 G Em7 Am9 Dm9 G CM9 C7'); Cc=CH('Am Em F C Dm Am F G7'); c={'i':CH('CM9 FM9 Am9 G'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('a2','b2','a3')
    B.comp(t,c,0,'0-2-06 1-2-13 2-2-25 3-2-14 4-2-36 5-2-24 6-2-15 7-2-23 8-2-06 9-2-14 10-2-25 11-2-14 12-2-36 13-2-24 14-2-25 15-2-13',vol=.66,pan=46,mid=62); B.drums(t,n,{83:'4...3...4...3...'},stem='perc',vol=.7)
    if p=='i': play(B,t,c,("E6:4 G6:4 B6:4 G6:4 A6:4 G6:4 E6:4 C6:4 E6:4 G6:4 C7:4 B6:4 D6:8 G5:8",8,'spark',.72,78,0)); return
    B.comp(t,c,49,'0-15.9-5',stem='pad',vol=.42 if not big else .62,mid=62,hold=1); B.bass(t,c,43,'1@0-7.6 5@8-7.6',vol=.62 if not big else .84)
    if p=='a': play(B,t,c,('snow_a',42,'lead',.86,68,-12,SL),('snow_a',8,'spark',.44,96,0))
    if p=='b': play(B,t,c,('snow_b',68,'lead',.78,58,0,H_),('snow_b',49,'horns',.5,84,0,H_)); B.comp(t,c,46,arp(HARP,4),stem='spark',vol=.5,mid=62,pan=92)
    if p=='a2': play(B,t,c,('snow_a',48,'lead',.76,50,0,H_),('snow_a',60,'horns',.68,84,-12,HT(.5)),('snow_a',9,'spark',.42,100,0)); timp(B,t,c,.45)
    if p=='c': play(B,t,c,('snow_m3',53,'lead',.78,62,0,H_),('snow_m3',42,'horns',.66,84,-12,H_)); B.comp(t,c,52,'0-15.9-6',stem='horns',vol=.5,mid=60,hold=1)
    if p=='b2': play(B,t,c,('snow_b',48,'lead',.78,50,0,H_),('snow_b',60,'horns',.72,84,-12,H_),('snow_b',73,'spark',.48,96,12)); B.comp(t,c,52,'0-15.9-6',stem='horns',vol=.48,mid=62,hold=1); timp(B,t,c,.6)
    if p=='a3': play(B,t,c,('snow_a',48,'lead',.80,52,0,H_),('snow_a',56,'horns',.64,80,0,HT(.55)),('snow_a',9,'spark',.44,100,12)); B.comp(t,c,52,'0-15.9-7',stem='horns',vol=.56,mid=62,hold=1); timp(B,t,c,.7); B.crash(t,49,'6')
    if big: B.drums(t,n,{36:'7.....4.6.......',38:'....4.......4..2',42:'3.2.3.2.3.2.3.2.'},kit=48,vol=.62)
    roll(B,t,n)
@song('cellar_m3',bpm=84,sw16=.16,mx=dict(drums=.62),order=[('i',2),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(3.6,3600),loud=.138)      # torchlight on wet stone: low woodwind, plucked strings, a slow heartbeat
def _(B,t,p):
    A=CH('Em9 CM9 Em9 B7b9+Em9 CM9+D9 Em9 Am9+B7b9 Em9'); Bb=CH('Am9 Em9 B7b9 Em9+B7b9 Am9 Em9 F#7 B7b9'); Cc=CH('Em Em C7+Em Em Em+Am6 Em+B7 B7 B7'); c={'i':CH('Em9 Em9'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('a2','b2','a3')
    B.bass(t,c,43,'1@0-2.6 1@6-1.4 5@10-2.4/1@0-2.6 5@6-2 1@10-2 n@14-1.6',vol=.92,lo=28); B.comp(t,c,45,'0-1-6 3-1-4 6-1-5 8-1-6 11-1-4 14-1-5',vol=.62,mid=60,pan=38); B.comp(t,c,44,'0-15.9-4',stem='pad',vol=.42,mid=64,hold=1); B.drums(t,n,{41:'7..5......5.....',47:'..........3...3.'},kit=48,stem='perc',vol=.8)
    if p=='i': play(B,t,c,("B5:1 -:3 E6:1 -:3 D6:1 -:3 B5:1 -:3 A#5:1 -:3 B5:1 -:11",8,'spark',.8,84,0)); return
    if p=='a': play(B,t,c,('cellar_a',70,'lead',.86,62,-12),('cellar_a',11,'spark',.4,94,0))
    if p=='b': play(B,t,c,('cellar_b',69,'lead',.82,58,0,H_)); B.comp(t,c,46,'0-2-06 3-2-25 6-2-15 10-2-36 13-2-25',stem='spark',vol=.58,mid=62,pan=94)
    if p=='a2': play(B,t,c,('cellar_a',59,'lead',.84,60,0,SL),('cellar_a',42,'horns',.66,86,-12,H_)); B.comp(t,c,52,'0-15.8-5',stem='horns',vol=.42,mid=58,hold=1)
    if p=='c': play(B,t,c,('cellar_c',0,'lead',.78,60,0),('cellar_c',70,'horns',.66,42,-12),('cellar_c',9,'spark',.36,98,0)); B.comp(t,c,53,'0-15.8-5',stem='pad',vol=.46,mid=60,hold=1)
    if p=='b2': play(B,t,c,('cellar_b',48,'lead',.76,50,0,H_),('cellar_b',60,'horns',.66,86,-12,H_)); B.comp(t,c,52,'0-15.8-6',stem='horns',vol=.44,mid=58,hold=1)
    if p=='a3': play(B,t,c,('cellar_a',40,'lead',.82,54,0,SL),('cellar_a',59,'horns',.64,84,0,dict(second=.45)),('cellar_a',11,'spark',.44,96,0)); timp(B,t,c,.5)
    B.drums(t,n,{36:'7..3....3.6.....',38:'....5..2.2..5..3',42:'4243424342434244'} if p!='c' else {36:'7.......5.......',37:'....4.......4...'},kit=40,vol=.72); B.drums(t,n,{76:'......4.......4.' if big else '................',77:'...3.......3....' if big else '................'},stem='perc'); B.crash(t,51,'4')
@song('boss_m3',bpm=152,order=[('i',4),('a',8),('a2',8),('b',8),('c',8),('a3',8),('b2',8)],intro=1,space=(2.2,4400),loud=.162)      # the king's own army: great drums, brass, a choir, an organ, a guitar with teeth
def _(B,t,p):
    A=CH('E F E E Am G B7 E'); Bb=CH('C D Em Em C D B7 B7'); Cc=CH('E F E F Am Am B7 B7'); c={'i':CH('E F E B7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('a2','a3','b2')
    chug='1@0-1.2 1@2-.8 1@3-.8 1@4-1.2 1@6-.8 1@7-.8 5@8-1.2 1@10-.8 1@11-.8 1@12-1.2 5@14-1.2'; B.bass(t,c,43,chug,vol=.95); B.bass(t,c,33,chug,vol=.62); B.comp(t,c,48,RUN,stem='pad',vol=.60,mid=60,pan=46); B.bass(t,c,30,'1@0-3.4 1@4-.8 1@6-.8 1@8-3.4 1@12-.8 1@14-.8',stem='keys',vol=.34,lo=40)
    B.bass(t,c,116,'1@0-2 1@3-1 1@6-1 5@8-2 1@11-1 1@14-1',stem='perc',vol=.90,lo=40); B.drums(t,n,{36:'9...7...9...7...',38:'5.4.7.445.4.7.55'},kit=48,vol=.86); B.drums(t,n,{54:'..5...5...5...5.',63:'..44.44...44.444'},stem='perc',vol=.7); B.crash(t,49,'8')
    if p=='i': M="E5:1 F5:1 G#5:1 A5:1 B5 G#5 E5:4 -:4 F5:1 G#5:1 A5:1 C6:1 D6 A5 F5:4 -:4 E6:1 D6:1 B5:1 G#5:1 B5 D6 E6:4 -:4 D#6 F#6 A6 F#6 B5:4 -:4"; play(B,t,c,(M,56,'lead',.86,56,0,TW(.7)),(M,48,'spark',.62,44,0),(M,60,'horns',.7,86,-12)); B.comp(t,c,19,'0-15.6-7',stem='pad',vol=.44,mid=55,hold=1); B.comp(t,c,52,'0-7.6-7 8-7.6-7',stem='horns',vol=.5,mid=62,hold=1)
    if p=='a': play(B,t,c,('boss_a',48,'lead',.82,54,0,dict(art=.8)),('boss_a',57,'horns',.66,86,-12,dict(art=.8)))
    if p=='a2': play(B,t,c,('boss_a',56,'lead',.84,60,0,dict(art=.82,second=.6)),('boss_a',48,'spark',.62,44,0,dict(art=.8)),('boss_a',57,'horns',.7,88,-12,dict(art=.8))); B.comp(t,c,52,'0-7.6-7 8-7.6-7',stem='horns',vol=.48,mid=62,hold=1)
    if p=='b': play(B,t,c,('boss_b',60,'lead',.86,74,0,HT(.55)),('boss_b',48,'spark',.62,44,0,H_)); B.comp(t,c,52,'0-15.6-7',stem='horns',vol=.55,mid=62,hold=1); B.comp(t,c,19,'0-15.6-6',stem='pad',vol=.36,mid=58,hold=1)
    if p=='c': play(B,t,c,('balkan_c',71,'lead',.84,60,0),('balkan_c',40,'spark',.62,92,0),('balkan_c',30,'horns',.36,40,-12,dict(lvl=100))); B.comp(t,c,57,'2-.9-8 6-.9-8 10-.9-8 14-.9-8',stem='horns',vol=.56,mid=54,pan=96)
    if p=='a3': play(B,t,c,('boss_a',56,'lead',.84,58,0,dict(art=.82,second=.6)),('boss_a',72,'spark',.44,96,0,dict(art=.8)),('boss_a',57,'horns',.72,88,-12,dict(art=.8))); B.comp(t,c,52,'0-7.6-8 8-7.6-8',stem='horns',vol=.55,mid=62,hold=1); B.comp(t,c,19,'0-15.6-6',stem='pad',vol=.36,mid=58,hold=1)
    if p=='b2': play(B,t,c,('boss_b',56,'lead',.84,60,0,HT(.55)),('boss_b',48,'spark',.66,44,0,H_),('boss_b',60,'horns',.76,86,-12,H_)); B.comp(t,c,52,'0-15.6-8',stem='horns',vol=.56,mid=62,hold=1); B.comp(t,c,19,'0-15.6-7',stem='pad',vol=.38,mid=58,hold=1); timp(B,t,c,.7)
    B.drums(t+(n-1)*16,1,{47:'5.5.6.6.7.7.8888',41:'........6.7.7788'},kit=48,stem='perc'); big and B.crash(t+64,49,'7')
for n_ in('clear','over','end','map','mega'): S[n_+'_m3']=S[n_+'_m']
