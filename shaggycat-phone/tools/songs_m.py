"""The songs of the modern New Shaggy: the same tunes, played by a film orchestra, a fiddle band, a cafe trio; and new middle parts"""
from songs import *
T.update(
title_m="A5:6 B5 C6:4 E6:4 C6:6 A5 F5:4 A5:4 G5:6 C6 E6:4 D6 C6 B5:8 D6:4 G5:4 A5:6 B5 C6:4 E6:4 F6:6 E6 C6:4 A5:4 D6:4 F6:4 A6:4 F6:4 G6:8 F6:4 D6:4",
house_m="E5 G5 C6 E6 D6 C6 A5 G5 C#5 E5 G5 A5 C#6:4 A5:4 D6 C6 A5 F5 D5 F5 A5 D6 B5:3 G5:1 D6 B5 G5:4 -:4 E6 D6 C6 G5 E5 G5 C6 E6 G6 E6 C#6 A5 E5:4 A5:4 F#5 A5 C6 E6 D6 C6 A5 F#5 G5 B5 D6 F6 B5:4 -:4",
garden_m="B5:6 E6 D6:4 B5:4 C6:6 B5 G5:8 B5:4 G5 B5 D6:4 G6:4 F#6:6 D6 A5:8 G6:6 F#6 E6:4 B5:4 E6:6 D6 C6:4 G5:4 A5:4 C6 E6 G6:4 E6:4 F#6:6 E6 D6:4 A5:4",
roof_m="D6:6 F6 E6 C6 A5:4 F5:3 A5:1 D6 F6 B5:4 G5:4 E6:6 D6 B5 G5 E5:4 A5 C6 E6 G6 E6:4 C6:4 D6 F6 A6 F6 D6 B5 A5 F5 E5 G#5 B5 D6 E6:4 G#5:4 C6 B5 A5 E5 C6:4 E6:4 D6 B5 G#5 B5 E5:4 -:4",
harbor_m="D6:4 A5 D6 F6:4 E6 D6 F6:4 D6 A#5 D6:4 F5:4 C6:4 A5 C6 F6:4 A6:4 G6:4 E6 C6 G5:4 C6:4 D6:4 F6 A6 G6 F6 E6 D6 F6:4 D6 F6 A#5:4 D6:4 E6 G6 E6 C6 A#5 G5 E5 G5 C6:6 E6 G6:4 -:4",
snow_m="E6:6 D6 C6:4 A5:4 E6:6 C6 A5:4 C6:4 G5:6 C6 E6:4 G6:4 D6:8 B5:4 G5:4 C6:6 E6 A6:4 E6:4 F6:6 E6 C6:4 A5:4 A5:4 D6:4 F6:4 E6:4 D6:6 F6 B5:4 G5:4",
boss_m="E5:4 G5:4 B5:4 G5:4 F5:4 A5:4 C6:8 E6:4 B5:4 G5:4 E5:4 F5 G5 A5 C6 F6:8 A5:4 C6:4 E6:4 C6:4 A5 B5 C6 E6 A6:8 F#5:4 A5:4 B5:4 D#6:4 F#6:8 D#6:4 B5:4",
map_m="C6:4 E6 G6 E6:4 C6:4 D6 B5 G5 B5 D6:4 -:4 C6:4 A5 C6 E6:4 A5:4 A5 C6 F6:4 G5 B5 D6:4",
)
HARP='0-2-02 2-2-1 4-2-2 6-2-3 8-2-4 10-2-3 12-2-2 14-2-1'; UPS='0-1.8-0 1-1-1 2-1-2 3-1-3 4-1.8-4 5-1-3 6-1-2 7-1-1 8-1.8-0 9-1-1 10-1-2 11-1-3 12-1.8-4 13-1-3 14-1-2 15-1-1'
arp=lambda p,v:' '.join('-'.join(w.split('-')[:2])+'-'+w.split('-')[2]+str(v) for w in p.split())
RUN='0-1.2-8 2-.9-5 3-.7-4 4-1.2-7 6-.9-5 7-.7-4 8-1.2-8 10-.9-5 11-.7-4 12-1.2-7 14-.9-5 15-.7-4'
def strings(B,t,c,v=.55,mid=62,pan=54): B.comp(t,c,49,'0-15.9-6',stem='pad',vol=v,mid=mid,pan=pan,hold=1); B.comp(t,c,48,'0-15.9-5',stem='pad',vol=v*.72,mid=mid+9,pan=128-pan,hold=1,n=3)
def cello(B,t,c,v=.8,p='1@0-7.6 5@8-7.6'): B.bass(t,c,43,p,vol=v); B.bass(t,c,42,p,vol=v*.7,lo=36)
def timp(B,t,c,v=.7): B.bass(t,c,47,'1@0-3 1@14-1.6/1@0-3 5@8-3',stem='perc',vol=v,lo=38)
@song('title_m',bpm=126,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.9,4600),loud=.140)      # an overture
def _(B,t,p):
    A=CH('C Am7 Em G7 C Am7 Dm7+G7 C'); Bb=CH('F G Em Am Dm7 G C C7'); Cc=CH('Am F C G Am F Dm7 G7'); c={'i':CH('F G C G'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); B.key=2 if p=='a3' else 0
    if p=='i':
        B.comp(t,c,44,'0-15.9-6',stem='pad',vol=.62,mid=66,hold=1); B.comp(t,c,46,arp(UPS,6),stem='spark',vol=.62,mid=60,pan=40); B.lead(t,"C5:4 F5:4 A5:4 C6:4 B5:6 D6 G5:8 E5:4 G5:4 C6:4 E6:4 D6:12 -:4",60,'horns',.82,76,0,hold=1,second=.7,ch=c); cello(B,t,c); timp(B,t,c); B.drums(t+32,2,{49:'5...............',38:'................/2.2.3.3.4.5.6.78'},kit=48); return
    if p=='a': B.comp(t,c,45,'0-1.2-7 4-1-5 8-1.2-6 12-1-5',vol=.6,mid=57,pan=46); B.comp(t,c,46,arp(HARP,5),stem='spark',vol=.56,mid=60,pan=92); B.bass(t,c,45,'1@0-2 5@8-2'); B.lead(t,T['title_a'],73,vol=.80,pan=60,hold=1); strings(B,t,c,.36)
    if p=='b': strings(B,t,c,.5); B.lead(t,T['title_b'],40,vol=.82,pan=48,hold=1); B.lead(t,T['title_b'],42,'horns',.62,88,-12,hold=1); cello(B,t,c,.72); B.comp(t,c,46,arp(HARP,5),stem='spark',vol=.52,mid=60,pan=92); timp(B,t,c,.5)
    if p=='a2': B.comp(t,c,48,RUN,stem='pad',vol=.56,mid=60,pan=44); B.lead(t,T['title_a'],60,vol=.88,pan=72,hold=1,second=.62,ch=c); B.lead(t,T['title_a'],72,'spark',.4,96,12); cello(B,t,c,.8,'1@0-3 1@6-1.6 5@8-3 1@14-1.6'); timp(B,t,c); B.drums(t,8,{38:'5.334.3.5.334.44',36:'7.......5.......'},kit=48,vol=.6)
    if p=='c': B.comp(t,c,52,'0-15.9-7',stem='horns',vol=.72,mid=62,hold=1); B.lead(t,T['title_m'],48,vol=.80,pan=54,hold=1); B.lead(t,T['title_m'],68,'spark',.5,84); cello(B,t,c,.8); B.bass(t,c,58,'1@0-7.5 5@8-7.5',stem='horns',vol=.45); B.drums(t,8,{47:'7.....5.6.......',41:'....5.......5.6.'},kit=48,stem='perc',vol=.75); strings(B,t,c,.4)
    if p=='b2': B.comp(t,c,48,RUN,stem='pad',vol=.5,mid=62,pan=44); B.lead(t,T['title_b'],56,vol=.82,pan=60,hold=1,second=.62,ch=c,up=-12); B.lead(t,T['title_b'],48,'spark',.62,44,0,hold=1); B.lead(t,T['title_b'],60,'horns',.66,86,-12,hold=1); cello(B,t,c); timp(B,t,c); B.drums(t,8,{38:'5.334.3.5.334.44',36:'7.......5.......'},kit=48,vol=.68)
    if p=='a3': B.comp(t,c,48,RUN,stem='pad',vol=.55,mid=62,pan=44); B.lead(t,T['title_a'],56,vol=.88,pan=60,second=.7,ch=c); B.lead(t,T['title_a'],48,'spark',.68,46,12,hold=1); B.lead(t,T['title_a'],60,'horns',.80,84,-12,hold=1); B.comp(t,c,52,'0-15.9-7',stem='horns',vol=.55,mid=62,hold=1); B.lead(t,T['title_a'],9,'spark',.4,100,12); cello(B,t,c,.85,'1@0-3 1@6-1.6 5@8-3 1@14-1.6'); timp(B,t,c,.85); B.drums(t,8,{38:'6.445.4.6.445.55',36:'8.......6.......'},kit=48,vol=.78); B.crash(t+64,49,'7')
    if p!='a': B.crash(t,49,'7'); 
    B.drums(t+(n-1)*16,1,{47:'....3.4.4.5.5678',38:'........2.3.4567'},kit=48,stem='perc')
@song('house_m',bpm=126,sw16=0,order=[('i',2),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.3,5200))      # up to something: plucked strings and woodwind on tiptoe
def _(B,t,p):
    A=CH('C6 G7+C6 C6 D9+G7 FM7+C6 G7+C6 G7 C6'); Bb=CH('Am6 E7 Am6 A7 Dm6 Am6 B7 E7'); Cc=CH('C6 A7 Dm7 G7 C6 A7 D9 G7'); c={'i':CH('C6 G7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c)
    B.bass(t,c,45,'1@0-2 5@4-2 1@8-2 5@12-2/1@0-2 5@4-2 1@8-2 n@14-1.4',vol=.88); B.comp(t,c,45,'2-1-7 6-1-6 10-1-7 14-1-6',vol=.66,mid=60,pan=42)
    if p=='i': B.lead(t,"C5:1 -:1 E5:1 -:1 G5:1 -:1 A5:1 -:1 G5 E5 C5 E5 D5:1 -:1 F5:1 -:1 B5:1 -:1 D6:1 -:1 B5:4 G5:4",70,'horns',.8,74,-12); B.drums(t,2,{42:'3...3...3...3...',37:'....4.......4...'},kit=40); return
    big=p in('a2','b2','a3'); B.drums(t,n,{42:'4.3.5.3.4.3.5.33',36:'6.......5.......',37:'....5.......5...'} if not big else {42:'4.345.344.345.34',36:'7.....4.6.......',38:'....5..2....5..3'},kit=40); B.drums(t,n,{76:'....3.......3.4.' if p!='c' else '4..4..4.4..4..4.'},stem='perc')
    if p=='a': B.lead(t,T['house_a'],71,vol=.82,pan=60); B.lead(t,T['house_a'],8,'spark',.5,96)
    if p=='b': B.lead(t,T['house_b'],70,vol=.84,pan=70,up=-12); B.lead(t,T['house_b'],73,'horns',.6,48); B.comp(t,c,49,'0-15.5-4',stem='pad',vol=.42,mid=62,hold=1)
    if p=='a2': B.lead(t,T['house_a'],73,vol=.8,pan=56); B.lead(t,T['house_a'],68,'horns',.7,82,second=.5,ch=c); B.lead(t,T['house_a'],13,'spark',.5,98); B.comp(t,c,48,'0-1-7 4-1-6 8-1-7 12-1-6',stem='pad',vol=.5,mid=64)
    if p=='c': B.lead(t,T['house_m'],12,vol=.86,pan=54); B.lead(t,T['house_m'],71,'horns',.62,84,-12); B.lead(t,T['house_m'],72,'spark',.36,40)
    if p=='b2': B.lead(t,T['house_b'],40,vol=.8,pan=54,art=.6); B.lead(t,T['house_b'],71,'horns',.7,80); B.lead(t,T['house_b'],11,'spark',.44,98); B.comp(t,c,59,'2-1.2-7 6-1.2-6 10-1.2-7 14-1.2-7',stem='horns',vol=.5,mid=60,pan=96); B.comp(t,c,49,'0-15.5-4',stem='pad',vol=.4,mid=62,hold=1)
    if p=='a3': B.lead(t,T['house_a'],59,vol=.84,pan=62,second=.55,ch=c); B.lead(t,T['house_a'],71,'horns',.7,42); B.lead(t,T['house_a'],13,'spark',.55,98,12); B.comp(t,c,48,'0-1-7 4-1-7 8-1-7 12-1-7',stem='pad',vol=.56,mid=64); B.comp(t,c,57,'0-1.4-6 6-1.4-7 12-1.4-7',stem='horns',vol=.5,mid=55,pan=96)
    B.fill(t+(n-1)*16,0 if not big else 2,.6)
@song('garden_m',bpm=102,order=[('i',2),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.6,5400),mx=dict(drums=.55),loud=.138)      # a morning in the country
def _(B,t,p):
    A=CH('G D7 GM7 D7+G Em7 D7 C+D7 D7+G'); Bb=CH('C D G Em C D G G7'); Cc=CH('Em C G D Em C Am7 D7'); c={'i':CH('G D7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); full=p in('b','a2','b2','a3')
    B.comp(t,c,46,arp(HARP,6),stem='keys',vol=.72,mid=60,pan=42)
    if p=='i': B.lead(t,"D6:6 B5 G5:8 A5:6 F#5 D5:8",68,vol=.7,pan=60,hold=1); B.drums(t,2,{81:'4...............'},stem='perc'); B.comp(t,c,49,'0-15.9-4',stem='pad',vol=.5,mid=64,hold=1); return
    strings(B,t,c,.46 if full else .32); B.bass(t,c,32,'1@0-6 5@8-6' if not full else '1@0-6 5@8-4 n@14-1.6',vol=.74); B.drums(t,n,{70:'3.2.4.2.3.2.4.23',54:'....2.......3...'},stem='perc')
    if p=='a': B.lead(t,T['garden_a'],68,vol=.80,pan=60,hold=1); 
    if p=='b': B.lead(t,T['garden_b'],73,vol=.80,pan=56,hold=1); B.lead(t,T['garden_b'],40,'horns',.5,84,-12,hold=1)
    if p=='a2': B.lead(t,T['garden_a'],40,vol=.82,pan=50,hold=1,slide=1); B.lead(t,T['garden_a'],42,'horns',.62,88,-12,hold=1); B.lead(t,T['garden_a'],8,'spark',.36,100,12)
    if p=='c': B.lead(t,T['garden_m'],75,vol=.80,pan=62,hold=1,slide=1); B.comp(t,c,108,'0-2-06 3-2-25 6-2-15 8-2-36 11-2-25 14-2-15',stem='spark',vol=.60,mid=66,pan=92); B.drums(t,n,{36:'5.....3.5.......',62:'..3...4...3..34.',63:'....4.......4...'},stem='perc')
    if p=='b2': B.lead(t,T['garden_b'],48,vol=.76,pan=50,hold=1); B.lead(t,T['garden_b'],73,'spark',.55,94,12,hold=1); B.lead(t,T['garden_b'],60,'horns',.66,84,-12,hold=1)
    if p=='a3': B.lead(t,T['garden_a'],48,vol=.74,pan=52,hold=1); B.lead(t,T['garden_a'],73,'spark',.60,96,12); B.lead(t,T['garden_a'],60,'horns',.72,84,-12,hold=1,second=.6,ch=c); B.crash(t,49,'4')
    if full: B.drums(t,n,{36:'6.......4.....3.',38:'....3.......3...',42:'3.2.3.2.3.2.3.2.'},kit=40)
@song('roof_m',bpm=112,sw16=.24,order=[('i',2),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.4,5000))      # a cafe at dusk: guitars, accordion, a violin
def _(B,t,p):
    A=CH('Am7 Dm6 Am7 Dm6 F Dm6+E7 Bm7b5+E7 Am6'); Bb=CH('FM7 G7 Em7 Am7 FM7 G7 Am7 E7'); Cc=CH('Dm7 G7 CM7 F6 Bm7b5 E7 Am6 E7'); c={'i':CH('Am6 E7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c)
    B.comp(t,c,25,'0-1.3-6 4-.8-9 8-1.3-6 12-.8-9 15-.6-3',vol=.80,pan=34,mid=57,strum=.10); B.comp(t,c,26,'4-.8-8 12-.8-8',vol=.5,pan=98,mid=60,strum=.08); B.bass(t,c,32,'1@0-3.4 5@8-3.4/1@0-3.4 5@8-3 n@14-1.6',vol=.9)
    if p=='i': B.lead(t,"E5 A5 C6 E6 A6:4 E6:4 D6 B5 G#5 B5 E5:4 -:4",21,vol=.72,pan=60); return
    if p!='a': B.drums(t,n,{42:'3.3.5.3.3.3.5.33',37:'....4.......4...',36:'5.......4.......'},kit=40,vol=.8)
    if p=='a': B.lead(t,T['roof_a'],21,vol=.76,pan=60,hold=1,slide=1)
    if p=='b': B.lead(t,T['roof_b'],40,vol=.84,pan=54,hold=1,slide=1); B.comp(t,c,21,'0-15.6-4',stem='pad',vol=.42,mid=62,pan=88,hold=1)
    if p=='a2': B.lead(t,T['roof_a'],40,vol=.82,pan=52,hold=1,slide=1); B.lead(t,T['roof_a'],21,'horns',.66,86,second=.6,ch=c); B.lead(t,T['roof_a'],11,'spark',.34,100)
    if p=='c': B.lead(t,T['roof_m'],26,vol=.86,pan=60,slide=1); B.lead(t,T['roof_m'],71,'horns',.5,88,-12); B.comp(t,c,49,'0-15.6-4',stem='pad',vol=.42,mid=64,hold=1)
    if p=='b2': B.lead(t,T['roof_b'],21,vol=.76,pan=62,hold=1); B.lead(t,T['roof_b'],40,'horns',.72,42,-12,hold=1,slide=1); strings(B,t,c,.4)
    if p=='a3': B.lead(t,T['roof_a'],71,vol=.8,pan=60,hold=1,slide=1); B.lead(t,T['roof_a'],40,'horns',.7,40,12); B.lead(t,T['roof_a'],21,'spark',.62,92,second=.6,ch=c); strings(B,t,c,.44)
    B.drums(t+(n-1)*16,1,{38:'........3.3.4456'},kit=40)
@song('harbor_m',bpm=112,swing=.33,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.0,5000))      # out to sea: fiddles, whistles and horns
def _(B,t,p):
    A=CH('F A# C F A# F C7 F'); Bb=CH('A# C Am Dm Gm C7 F F7'); Cc=CH('Dm A# F C Dm A# C7 C7'); c={'i':CH('F A# C7 F'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('b','a2','b2','a3')
    B.comp(t,c,25,'0-3-7 4-1.6-5 6-1.6-6 8-3-7 12-1.6-5 14-1.6-6',vol=.60,pan=36,mid=57,strum=.12); B.bass(t,c,43,'1@0-5 1@6-1.6 5@8-5 n@14-1.6',vol=.85); B.bass(t,c,32,'1@0-3 5@8-3',vol=.7); B.drums(t,n,{41:'8.....4.6...4.5.',43:'....5.......5...'},stem='perc',vol=.75); B.drums(t,n,{54:'..4.6.4...4.6.4.'},stem='perc',vol=.8)
    if p=='i': B.lead(t,"C5 F5 A5 C6 F6:4 C6:4 D6 A#5 F5 A#5 D6:4 -:4 E6 C6 G5 A#5 C6 E6 G6 E6 F6:6 C6 A5:4 F5:4",78,vol=.72,pan=60); return
    if big: strings(B,t,c,.46); B.drums(t,n,{38:'....6.......6..3',36:'7.....4.6.......',42:'4.3.5.3.4.3.5.3.'},vol=.8); B.crash(t,49,'6')
    if p=='a': B.lead(t,T['harbor_a'],110,vol=.84,pan=54,slide=1); B.lead(t,T['harbor_a'],21,'horns',.5,90)
    if p=='b': B.lead(t,T['harbor_b'],60,vol=.86,pan=76,up=-12,hold=1,second=.6,ch=c); B.lead(t,T['harbor_b'],48,'spark',.55,46,0,hold=1)
    if p=='a2': B.lead(t,T['harbor_a'],78,vol=.72,pan=58); B.lead(t,T['harbor_a'],110,'horns',.74,40,second=.6,ch=c); B.lead(t,T['harbor_a'],60,'spark',.5,90,-12)
    if p=='c': B.lead(t,T['harbor_m'],72,vol=.78,pan=60,up=0); B.comp(t,c,109,'0-15.8-5',stem='pad',vol=.30,mid=57,n=2,hold=1); B.lead(t,T['harbor_m'],40,'horns',.6,40,-12); B.drums(t,n,{38:'3.334.333.334.44'},kit=48,vol=.6)
    if p=='b2': B.lead(t,T['harbor_b'],56,vol=.82,pan=62,up=-12,hold=1,second=.6,ch=c); B.lead(t,T['harbor_b'],48,'spark',.62,44,0,hold=1); B.lead(t,T['harbor_b'],60,'horns',.7,86,-12,hold=1)
    if p=='a3': B.lead(t,T['harbor_a'],110,vol=.84,pan=50,second=.6,ch=c); B.lead(t,T['harbor_a'],72,'spark',.5,96,12); B.lead(t,T['harbor_a'],56,'horns',.74,80,0,second=.55,ch=c); B.comp(t,c,57,'0-3-7 6-1.5-6 8-3-7 14-1.5-6',stem='horns',vol=.5,mid=53,pan=100)
    B.fill(t+(n-1)*16,1 if not big else 3,.7)
@song('cellar_m',bpm=94,sw16=.18,mx=dict(drums=.6),order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(3.4,3400),loud=.135)      # something moves in the dark
def _(B,t,p):
    A=CH('Em C Em B7+Em C+D Em Am+B7 Em'); Bb=CH('Am6 Em B7 Em Am6 Em F#7 B7'); Cc=CH('Em Em C7+Em Em Em+Am6 Em+B7 B7 B7'); c={'i':CH('Em Em C7 B7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c)
    B.bass(t,c,45,'1@0-2 5@6-1.5 1@8-2 n@14-1.4/1@0-2 1@3-1 5@8-2 n@14-1.4',vol=.95); B.comp(t,c,44,'0-15.9-4',stem='pad',vol=.42,mid=64,hold=1,pan=50); B.drums(t,n,{47:'5.......3.......',41:'......3.......3.'},kit=48,stem='perc',vol=.7)
    if p=='i': B.lead(t,"E5:3 -:5 B5:3 -:5 G5:3 -:5 A#5:3 -:5 E6:3 -:5 C6:3 -:5 D#6:3 -:5 B5:3 -:5",8,'spark',.8,84); return
    B.drums(t,n,{42:'3..23..23..23..2',37:'....5.......5..3',36:'5.....4...4.....'},kit=40); B.drums(t,n,{76:'..3.......3..3..',77:'......3.......4.'},stem='perc')
    if p=='a': B.lead(t,T['cellar_a'],70,vol=.86,pan=66,up=-12); B.lead(t,T['cellar_a'],45,'horns',.6,40)
    if p=='b': B.lead(t,T['cellar_b'],71,vol=.82,pan=56,hold=1); B.comp(t,c,8,'0-2-06 3-2-25 6-2-15 10-2-36 13-2-25',stem='spark',vol=.62,mid=72,pan=94)
    if p=='a2': B.lead(t,T['cellar_a'],59,vol=.84,pan=60,slide=1); B.lead(t,T['cellar_a'],70,'horns',.7,86,-12); B.comp(t,c,52,'0-15.8-5',stem='horns',vol=.45,mid=60,hold=1)
    if p=='c': B.lead(t,T['cellar_c'],13,vol=.80,pan=60); B.lead(t,T['cellar_c'],45,'horns',.7,40,-12); B.comp(t,c,53,'0-15.8-5',stem='pad',vol=.45,mid=60,hold=1); B.lead(t,T['cellar_c'],8,'spark',.5,98)
    if p=='b2': B.lead(t,T['cellar_b'],40,vol=.8,pan=52,hold=1,slide=1); B.lead(t,T['cellar_b'],42,'horns',.7,86,-12,hold=1); B.comp(t,c,48,'0-1-7 3-1-5 6-1-6 8-1-7 11-1-5 14-1-6',stem='pad',vol=.5,mid=62)
    if p=='a3': B.lead(t,T['cellar_a'],57,vol=.86,pan=64,up=-12,second=.5,ch=c); B.lead(t,T['cellar_a'],59,'horns',.7,40); B.lead(t,T['cellar_a'],13,'spark',.5,98,12); B.comp(t,c,52,'0-15.8-6',stem='horns',vol=.5,mid=60,hold=1); timp(B,t,c,.6)
@song('snow_m',bpm=108,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(3.2,5600),mx=dict(drums=.5),loud=.138)      # first snow: celesta, harp, a choir far away
def _(B,t,p):
    A=CH('C F C G Am7 FM7 G7 C'); Bb=CH('F G Em7 Am7 Dm7 G C C7'); Cc=CH('Am FM7 C G Am F Dm7 G7'); c={'i':CH('C F Am7 G7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); B.key=2 if p=='a3' else 0; full=p in('b','a2','b2','a3')
    B.comp(t,c,8,'0-2-26 2-2-14 4-2-35 6-2-14 8-2-46 10-2-24 12-2-35 14-2-14',stem='spark',vol=.62,mid=72,pan=88); B.comp(t,c,46,arp(HARP,5),vol=.62,mid=55,pan=40); B.drums(t,n,{83:'4.3.5.3.4.3.5.3.'},stem='perc',vol=.8)
    if p=='i': B.comp(t,c,49,'0-15.9-5',stem='pad',vol=.5,mid=64,hold=1); B.lead(t,"G5:8 C6:8 A5:8 C6:8 E6:8 C6:8 D6:12 -:4",52,'horns',.62,64,hold=1); return
    strings(B,t,c,.5 if full else .34); cello(B,t,c,.7 if full else .5)
    if p=='a': B.lead(t,T['snow_a'],8,vol=.84,pan=60); B.lead(t,T['snow_a'],73,'horns',.55,48,hold=1)
    if p=='b': B.lead(t,T['snow_b'],40,vol=.80,pan=50,hold=1); B.lead(t,T['snow_b'],68,'horns',.55,86,hold=1)
    if p=='a2': B.lead(t,T['snow_a'],60,vol=.84,pan=74,hold=1,second=.6,ch=c); B.lead(t,T['snow_a'],9,'spark',.5,100,12); 
    if p=='c': B.lead(t,T['snow_m'],73,vol=.78,pan=58,hold=1); B.comp(t,c,52,'0-15.9-6',stem='horns',vol=.62,mid=62,hold=1); B.lead(t,T['snow_m'],10,'spark',.5,98,12)
    if p=='b2': B.lead(t,T['snow_b'],48,vol=.76,pan=50,hold=1); B.lead(t,T['snow_b'],60,'horns',.68,84,-12,hold=1); B.lead(t,T['snow_b'],73,'spark',.5,96,12)
    if p=='a3': B.lead(t,T['snow_a'],48,vol=.78,pan=52,hold=1); B.lead(t,T['snow_a'],56,'horns',.62,80,0,hold=1,second=.6,ch=c); B.lead(t,T['snow_a'],14,'spark',.40,64); B.comp(t,c,52,'0-15.9-7',stem='horns',vol=.55,mid=62,hold=1); timp(B,t,c,.6); B.crash(t,49,'5')
    if full: B.drums(t,n,{36:'6.......5.......',38:'....2.......2..2'},kit=48,vol=.7)
@song('boss_m',bpm=156,order=[('i',4),('a',8),('a2',8),('b',8),('c',8),('a3',8),('b2',8)],intro=1,space=(2.4,4000),loud=.155)      # the king of rats: low strings, brass, a choir, great drums
def _(B,t,p):
    full=lambda c:[x.replace('E5','Em').replace('A5','Am').replace('B5','B7').replace('F5','F').replace('G5','G').replace('C5','C').replace('D5','D') for x in c]
    A=full(CH('E5 F5 E5 E5+B5 A5 G5 B5 E5')); Bb=full(CH('C5 D5 E5 E5 C5 D5 B5 B5')); Cc=CH('Em F Em F Am Am B7 B7'); c={'i':CH('Em F Em B7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); big=p in('a2','a3','b2')
    chug='1@0-1.2 1@2-.8 1@3-.8 1@4-1.2 1@6-.8 1@7-.8 5@8-1.2 1@10-.8 1@11-.8 1@12-1.2 5@14-1.2'; B.bass(t,c,42,chug,vol=.95,lo=36); B.bass(t,c,43,chug,vol=.9); B.comp(t,c,48,RUN,stem='pad',vol=.62,mid=60,pan=46)
    B.bass(t,c,116,'1@0-2 1@3-1 1@6-1 5@8-2 1@11-1 1@14-1',stem='perc',vol=.85,lo=40); B.drums(t,n,{36:'9.....6.8.....6.',38:'5.445.446.445.66'},kit=48,vol=.85); B.crash(t,49,'8')
    if p=='i': B.comp(t,c,57,'0-7.5-8 8-7.5-7',stem='horns',vol=.7,mid=52,hold=1); B.comp(t,c,52,'0-15.8-7',stem='horns',vol=.6,mid=62,hold=1); B.lead(t+48,"D#5:4 F#5:4 A5:4 B5:4",60,vol=.8,pan=80,second=.6,ch=['B7']); return
    if p=='a': B.lead(t,T['boss_a'],48,vol=.84,pan=56,art=.7); B.lead(t,T['boss_a'],71,'horns',.6,90,art=.7)
    if p=='a2': B.lead(t,T['boss_a'],48,vol=.80,pan=52,art=.7); B.lead(t,T['boss_a'],57,'horns',.72,84,-12,art=.7,second=.5,ch=c); B.comp(t,c,52,'0-7.6-7 8-7.6-7',stem='pad',vol=.55,mid=62,hold=1)
    if p=='b': B.lead(t,T['boss_b'],60,vol=.88,pan=74,up=-12,hold=1,second=.6,ch=c); B.lead(t,T['boss_b'],48,'spark',.62,44,0,hold=1); B.bass(t,c,58,'1@0-7.5 5@8-7.5',stem='horns',vol=.55)
    if p=='c': B.comp(t,c,52,'0-15.8-8',stem='horns',vol=.72,mid=62,hold=1); B.comp(t,c,19,'0-15.8-5',stem='pad',vol=.34,mid=55); B.lead(t,T['boss_m'],56,vol=.82,pan=60,hold=1,second=.6,ch=c,up=-0); B.lead(t,T['boss_m'],48,'spark',.6,44,hold=1)
    if p=='a3': B.lead(t,T['boss_a'],56,vol=.86,pan=60,art=.7,second=.6,ch=c); B.lead(t,T['boss_a'],48,'spark',.62,44,12,art=.7); B.lead(t,T['boss_a'],57,'horns',.72,88,-12,art=.7); B.comp(t,c,52,'0-7.6-8 8-7.6-8',stem='pad',vol=.6,mid=62,hold=1)
    if p=='b2': B.lead(t,T['boss_b'],56,vol=.86,pan=60,up=-12,hold=1,second=.65,ch=c); B.lead(t,T['boss_b'],48,'spark',.66,44,0,hold=1); B.lead(t,T['boss_b'],60,'horns',.8,86,-12,hold=1); B.comp(t,c,52,'0-15.8-8',stem='pad',vol=.6,mid=62,hold=1); B.bass(t,c,58,'1@0-7.5 5@8-7.5',stem='horns',vol=.5)
    B.drums(t+(n-1)*16,1,{47:'5.5.6.6.7.7.8888',41:'........6.7.7788'},kit=48,stem='perc'); big and B.crash(t+64,49,'7')
@song('clear_m',bpm=138,once=1,order=[('a',5)],space=(2.6,4800))
def _(B,t,p):
    c=CH('C F G7 C C'); M="C5 E5 G5 C6 E6:4 C6:4 A5 C6 F6 A5 C6:4 A5:4 G5 B5 D6 G6 F6 D6 B5 G5 C6:3 C6:1 C6 D6 E6:4 G6:4 C6:12"
    B.lead(t,M,56,vol=.88,pan=60,second=.7,ch=c); B.lead(t,M,60,'horns',.82,84,-12,hold=1); B.lead(t,M,48,'spark',.62,44,0,hold=1); B.lead(t,M,9,'spark',.44,100,12); B.comp(t,c[:4],48,RUN,stem='pad',vol=.55,mid=62); B.comp(t+64,['C'],48,'0-12-8',stem='pad',vol=.7,mid=66); cello(B,t,c[:4],.8,'1@0-3 1@6-1.6 5@8-3 1@14-1.6'); B.bass(t+64,['C'],43,'1@0-10'); B.comp(t,c,46,arp(UPS,5),stem='keys',vol=.55,mid=60)
    timp(B,t,c[:4],.8); B.drums(t,3,{38:'5.445.446.445.55',36:'8.......7.......'},kit=48,vol=.8); B.drums(t+48,1,{38:'3.4.5.6.7.7.8888',47:'....5...6.6.7788'},kit=48); B.crash(t,49,'8'); B.crash(t+64,49,'9'); B.drums(t+64,1,{36:'9...............'},kit=48)
@song('over_m',bpm=66,once=1,order=[('a',5)],space=(3.2,3800),loud=.120)
def _(B,t,p):
    c=CH('Am E7 F E7 Am'); M="C5:4 B4:4 A4:8 G#4:4 A4:4 B4:8 A4:4 G4:4 F4:8 E4:6 G#4 B4:4 E5:4 A4:14"
    B.lead(t,M,42,vol=.82,pan=60,hold=1,slide=1); B.lead(t,M,69,'horns',.45,84,0,hold=1); B.comp(t,c,0,'0-4-06 4-3-14 6-2-24 8-4-35 12-3-24',vol=.62,pan=50,mid=57); B.comp(t,c,49,'0-15.9-4',stem='pad',vol=.5,mid=60,hold=1); B.bass(t,c,43,'1@0-15',vol=.6)
@song('end_m',bpm=84,order=[('a',8),('b',8),('a2',8),('b2',8),('a3',8)],intro=0,space=(3.0,4800),mx=dict(drums=.5),loud=.138)      # home again
def _(B,t,p):
    A=CH('C F FM7 C F C+Am7 G7 C'); Bb=CH('Am7 Em7 F CM7 Dm7 Am7 D9 G7'); c=A if p[0]=='a' else Bb; B.key=2 if p=='a3' else 0; M=T['end_'+p[0]]
    B.comp(t,c,0,'0-4-06 2-2-14 4-2-25 6-2-34 8-4-15 10-2-24 12-2-35 14-2-24',vol=.70,pan=52,mid=57); B.bass(t,c,32 if p in('a','b') else 43,'1@0-7.5 5@8-7.5',vol=.72)
    if p!='a': strings(B,t,c,.46 if p in('b','a2') else .56)
    if p=='a': B.lead(t,M,0,vol=.80,pan=60,up=0)
    if p=='b': B.lead(t,M,68,vol=.78,pan=62,hold=1); B.comp(t,c,46,arp(HARP,4),stem='spark',vol=.5,mid=60,pan=92)
    if p=='a2': B.lead(t,M,42,vol=.84,pan=70,hold=1,slide=1,up=-12); B.lead(t,M,40,'horns',.6,46,0,hold=1); B.drums(t,8,{42:'2.2.3.2.2.2.3.2.',37:'....3.......3...',36:'5.......4.......'},kit=40)
    if p=='b2': B.lead(t,M,48,vol=.78,pan=52,hold=1); B.lead(t,M,60,'horns',.7,86,-12,hold=1); B.comp(t,c,46,arp(HARP,5),stem='spark',vol=.55,mid=60,pan=92); timp(B,t,c,.45)
    if p=='a3': B.lead(t,M,48,vol=.8,pan=52,hold=1); B.lead(t,M,60,'horns',.76,86,-12,hold=1,second=.6,ch=c); B.lead(t,M,73,'spark',.55,96,12,hold=1); B.comp(t,c,52,'0-15.9-7',stem='horns',vol=.62,mid=62,hold=1); timp(B,t,c,.65); B.crash(t,49,'6'); B.drums(t,8,{36:'6.......5.......'},kit=48)
@song('map_m',bpm=116,sw16=.10,order=[('i',2),('a',8),('b',8),('c',8),('a2',8),('b2',8)],intro=1,space=(1.8,5000))      # on the road
def _(B,t,p):
    A=CH('C G7 Am FM7+G7')*2; Bb=CH('F G Em7 Am7 F G C C'); Cc=CH('C G Am F+G')*2; c={'i':CH('C G7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=len(c); two=lambda k:(T[k]+' ')*2
    B.comp(t,c,25,'0-1.6-7 3-1-4 4-1.4-8 6-1.4-5 8-1.6-6 10-1.4-5 12-1.4-8 14-1.4-5',vol=.70,pan=36,mid=60,strum=.12); B.comp(t,c,24,'0-3-06 3-2-24 6-2-35 8-3-15 11-2-34 14-2-24',vol=.58,pan=92,mid=57); B.drums(t,n,{70:'4.3.5.3.4.3.5.34',39:'....5.......5...'},stem='perc')
    if p=='i': return
    B.bass(t,c,32,'1@0-3 1@6-1.6 5@8-3 6@12-1.6 n@14-1.6',vol=.88); B.drums(t,n,{36:'7.....5.7.......',38:'....4.......4..2',42:'3.3.4.3.3.3.4.3.'},kit=40)
    if p=='a': B.lead(t,two('map_a'),78,vol=.66,pan=60,slide=1); 
    if p=='b': B.lead(t,T['map_b'],40,vol=.80,pan=52,hold=1,slide=1); B.lead(t,T['map_b'],73,'horns',.5,88)
    if p=='c': B.lead(t,two('map_m'),105,vol=.76,pan=64); B.lead(t,two('map_m'),12,'spark',.5,92); strings(B,t,c,.34)
    if p=='a2': B.lead(t,two('map_a'),60,vol=.82,pan=72,hold=1,second=.6,ch=c); B.lead(t,two('map_a'),78,'horns',.46,48,0); strings(B,t,c,.46)
    if p=='b2': B.lead(t,T['map_b'],48,vol=.78,pan=50,hold=1); B.lead(t,T['map_b'],56,'horns',.62,84,-12,hold=1,second=.5,ch=c); B.lead(t,T['map_b'],72,'spark',.4,98,12); strings(B,t,c,.46); B.crash(t,49,'5')
    B.fill(t+(n-1)*16,0,.6)
@song('mega_m',bpm=168,order=[('a',4),('b',4),('a2',4),('b2',4)],intro=0,space=(2.0,4600),loud=.165)
def _(B,t,p):
    A=CH('C A# F C'); Bb=CH('Am F C G'); c=A if p[0]=='a' else Bb; B.key=2; M=(T['mega_a'] if p[0]=='a' else T['mega_b'])
    B.comp(t,c,48,RUN,stem='pad',vol=.62,mid=62,pan=44); B.bass(t,c,43,'1@0-1.2 1@2-1 1@4-1.2 1@6-1 1@8-1.2 1@10-1 5@12-1.2 n@14-1',vol=.9); B.bass(t,c,58,'1@0-3 5@8-3',stem='horns',vol=.6); B.bass(t,c,116,'1@0-2 1@6-1 1@8-2 1@14-1',stem='perc',vol=.85,lo=40)
    B.drums(t,4,{36:'9...6...9...6...',38:'5.446.445.446.66'},kit=48,vol=.9); B.drums(t,4,{54:'..6...6...6...6.'},stem='perc'); B.lead(t,M,56,vol=.88,pan=60,second=.65,ch=c); B.lead(t,M,60,'horns',.8,86,-12); B.lead(t,M,48 if p[-1]!='2' else 72,'spark',.6,44,0 if p[-1]!='2' else 12); B.crash(t,49,'8')
    if p[-1]=='2': B.comp(t,c,52,'0-15.8-7',stem='pad',vol=.55,mid=62,hold=1)
    B.drums(t+48,1,{47:'....5.5.6.6.7788'},kit=48,stem='perc')
@song('bonus_m',bpm=142,order=[('a',4),('a2',4),('b',8),('a3',4)],intro=0,space=(1.3,5400))      # a little gallop
def _(B,t,p):
    A=CH('F6 C7 F6 C7+F6'); Bb=CH('Dm A7 Dm G7 C7 F6 G7 C7'); c=A if p[0]=='a' else Bb; n=len(c); M=T['bonus_'+p[0]]
    B.bass(t,c,58,'1@0-1.6 5@4-1.6 1@8-1.6 5@12-1.6',vol=.9); B.bass(t,c,45,'1@0-1.6 5@4-1.6 1@8-1.6 n@14-1.2',vol=.7); B.comp(t,c,45,'2-1-7 3-.8-4 6-1-7 7-.8-4 10-1-7 11-.8-4 14-1-7 15-.8-4',vol=.64,mid=62,pan=40); B.comp(t,c,21,'2-1-6 6-1-6 10-1-6 14-1-6',vol=.42,mid=60,pan=92)
    B.drums(t,n,{36:'7...5...7...5...',38:'..5...5...5..355',42:'3.3.3.3.3.3.3.3.'},kit=40); B.drums(t,n,{54:'..5...5...5...5.',76:'....4.......4.4.'},stem='perc')
    B.lead(t,M,13,vol=.80,pan=60); B.lead(t,M,72 if p!='b' else 71,'horns',.5,84); p in('a2','a3') and B.lead(t,M,56,'spark',.55,42,second=.5,ch=c); B.crash(t,55,'6')
