"""The songs of the phone versions: python3 tools/songs.py out_dir [names]"""
from band import *
CH=str.split
# ---- melodies: the tunes one knows from the other versions, and new second and third parts
T=dict(
title_a="E5:4 G5:4 A5:6 G5 E5:4 D5:4 C5:8 D5:4 E5:4 G5:6 E5 D5:12 -:4 E5:4 G5:4 A5:6 C6 B5:4 A5:4 G5:8 A5:4 G5:4 E5:4 D5:4 C5:12 -:4",
title_b="A5:6 F5 C6:4 A5:4 B5:6 A5 G5:4 F5:4 G5:6 E5 B5:4 G5:4 A5 B5 C6 B5 A5:4 E5:4 F5:4 A5 C6 E6:4 D6:4 B5 C6 D6 B5 G5:4 F5:4 E5 G5 C6 E6 D6:4 C6:4 A#5:6 G5 E5:4 -:4",
title_c="E6 D6 C6 A5 G5 E5 D5 C5 E5 G5 A5 C6 E6:4 C6:4 A5 C6 F6 E6 D6 C6 A5 F5 G5 B5 D6 F6 E6 D6 B5 G5 E6:3 E6:1 D6 C6 B5 G5 E5 G5 A5 G5 C6 A5 E6 C6 A5:4 D6 B5 G5 F5 D5 G5 B5 D6 C6:4 G5:4 E5:4 -:4",
house_a="C5 E5 G5 E5 A5:4 G5 - F5 E5 D5 E5 C5:4 -:4 C5 E5 G5 E5 A5:4 C6 - B5 A5 G5 F#5 G5:4 -:4 A5 A5 F5 A5 G5 G5 E5 G5 F5 F5 D5 F5 E5:4 C5:4 D5 E5 F5 D5 G5 F5 E5 D5 C5 - G4 - C5:4 -:4",
house_b="A5 C6 E6 C6 A5:4 E5:4 G#5 B5 D6 B5 G#5:4 E5:4 A5 B5 C6 D6 E6:4 C6:4 C#6 E6 G6 E6 C#6:4 A5:4 D6 F6 A6 F6 D6:4 A5:4 C6 E6 A6 E6 C6:4 A5:4 B5 D#6 F#6 D#6 A6 F#6 D#6 B5 E6 G#5 B5 D6 E6:4 -:4",
house_c="E6 C6 G5 E5 A5 C6 E6 G6 G6 E6 C#6 A5 G5 A5 C#6 E6 F6 D6 A5 F5 C6 A5 F5 D5 B4 D5 F5 A5 B5 D6 F6 B5 C6 E6 G5 C6 E5 G5 C5 E5 A5 C#6 E6 G6 F#6 E6 C#6 A5 F#5 A5 C6 E6 D6 C6 A5 F#5 G5 B5 D6 F6 E6 D6 B5 G5",
garden_a="G5:3 A5:1 B5 D6 B5:4 G5:4 C6:3 B5:1 A5 G5 A5:4 -:4 G5:3 A5:1 B5 D6 E6:4 D6:4 C6 B5 A5 F#5 G5:4 -:4 E5 G5 B5 G5 E6:4 B5:4 C6 B5 A5 G5 F#5:4 D5:4 E5 G5 B5 G5 A5 C6 B5 A5 G5:4 F#5:4 G5:4 -:4",
garden_b="E6:4 G6 E6 D6:4 C6:4 F#6:4 A6 F#6 E6:4 D6:4 B5 D6 G6 D6 B5:4 G5:4 E6 D6 B5 G5 E5:4 -:4 C6 E6 G6 E6 C6 B5 A5 C6 D6 F#6 A6 F#6 D6 C6 B5 A5 G5 B5 D6 G6 F#6:4 E6:4 D6:6 B5 F5:4 -:4",
garden_c="B5 G5 E5 G5 B5 G5 E6 G5 C6 G5 E5 G5 C6 G5 E6 G5 B5 G5 D5 G5 B5 G5 D6 G5 A5 F#5 D5 F#5 A5 F#5 D6 F#5 B5 G5 E5 G5 B5 G5 E6 G5 C6 G5 E5 G5 C6 E6 G6 E6 A5 C6 E6 C6 G6 E6 C6 A5 F#5 A5 C6 D6 F#6:4 D6:4",
roof_a="A4 C5 E5 A5 G5:4 E5:4 F5 E5 D5 C5 E5:4 -:4 A4 C5 E5 A5 C6:4 B5:4 A5 G5 F5 E5 D5:4 -:4 F5 A5 C6 A5 E5 A5 C6 A5 D5 F5 A5 F5 E5:4 G#5:4 A5:3 G5:1 F5 E5 D5 C5 B4 D5 A4:6 - A4:4 -:4",
roof_b="C6:6 A5 E6:8 D6:6 B5 G5:8 B5:3 D6:3 E6 G6:4 E6:4 C6:3 B5:3 A5:10 A5 C6 E6 A6 G6:4 E6:4 D6 E6 D6 B5 G5:4 D5:4 E5:3 G5:3 A5:4 C6:3 D6:3 E6:8 -:8",
roof_c="F5:1 A5:1 C6 E6 D6 C6:1 A5:1 - A5 - G5:1 B5:1 D6 F6 E6 D6:1 B5:1 - G5 - E6:3 D6:1 B5 G5 E5:4 G5 B5 C6:3 B5:1 A5 G5 E5:4 - E5 F5:1 G#5:1 A5 D6 C6 B5:1 A5:1 F5 D5 - E5:1 G#5:1 B5 D6 F6 E6:1 D6:1 B5 G#5 - A5:3 C6:3 E6 A6:4 G6:4 E6:4 D6:1 C6:1 B5 G#5:4 -:4",
harbor_a="C5 F5 A5 F5 C6:4 A5:4 A#5 A5 G5 F5 D5:4 -:4 E5 G5 C6 G5 A#5:4 G5:4 A5 G5 F5 E5 F5:4 -:4 D5 F5 A#5 F5 D6:4 A#5:4 C6 A5 F5 A5 C6:4 -:4 A#5 A5 G5 E5 C5 D5 E5 G5 F5:4 A5:4 F5:4 -:4",
harbor_b="D6:3 D6:3 C6 A#5:4 F5:4 E6:3 E6:3 D6 C6:4 G5:4 C6:3 C6:3 A#5 A5:4 E5:4 F5 A5 D6 A5 F6:4 D6:4 A#5:3 D6:3 G6 F6:4 D6:4 E6 D6 C6 A#5 G5:4 C6:4 A5:3 C6:3 F6 A6:4 F6:4 D#6:3 C6:3 A5 F5:4 -:4",
harbor_c="F5 A5 C6:1 A5:1 F5 C6 - A5 - D5 F5 A#5:1 F5:1 D5 A#5 - F5 - E5 G5 C6:1 G5:1 E5 C6 - G5 - F5:3 G5:3 A5 C6:4 -:4 F6 C6 A5:1 C6:1 F6 A6 - F6 - D6 A#5 F5:1 A#5:1 D6 F6 - D6 - E6 C6 G5:1 C6:1 E6 G6 - E6 - F6:3 E6:3 D6 C6:4 -:4",
cellar_a="E5 - E5 G5 A#5:4 A5:4 E5 - E5 D5 C5:4 B4:4 E5 - E5 G5 B5:4 A#5:4 A5 G5 F#5 D#5 E5:4 -:4 C5:3 C5:1 E5 C5 D5:3 D5:1 F#5 D5 E5 F#5 G5 A5 B5:4 -:4 C6 B5 A5 G5 F#5 G5 A5 F#5 E5:6 - E5:4 -:4",
cellar_b="C6:3 B5:1 A5 E5 C6:3 B5:1 A5 E5 B5:3 A5:1 G5 E5 B4:4 E5:4 D#5 F#5 A5 C6 B5 A5 F#5 D#5 E5 G5 B5 E6 D#6:4 -:4 E6:3 D6:1 C6 A5 E6:3 D6:1 C6 A5 D6:3 C6:1 B5 G5 E5:4 B5:4 A#5 C#6 E6 C#6 A#5 G5 F#5 E5 D#5 F#5 B5 D#6 F#6:4 -:4",
cellar_c="E5:1 -:3 F5:1 -:3 F#5:1 -:3 G5:1 -:3 G#5:1 -:3 A5:1 -:3 A#5:1 -:3 B5:4 C6 B5 A#5 B5 -:4 E5:4 D#5 E5 F5 E5 -:8 E5:1 G5:1 -:2 B5:1 G5:1 -:2 C6:1 A5:1 -:2 B5:1 G5:1 -:2 A#5:1 G5:1 -:2 A5:1 F#5:1 -:2 G5:1 E5:1 -:2 F#5:4 B5 A5 G5 F#5 E5 D#5 C#5 D#5 B4:4 D#5:4 F#5:4 A5:4",
snow_a="G5:4 E5 F5 G5:4 C6:4 A5:4 F5 G5 A5:4 C6:4 G5:4 E5 F5 G5 E5 C5 E5 D5:8 -:8 C6:4 B5 A5 E5:4 A5:4 A5:4 G5 F5 C5:4 F5:4 G5 A5 B5 D6 B5:4 G5:4 C6:12 -:4",
snow_b="A5:6 C6 F6:4 E6:4 D6:6 B5 G5:4 B5:4 G5:6 B5 E6:4 D6:4 C6:6 B5 A5:4 E5:4 F5 A5 D6 F6 A6:4 F6:4 G6 F6 E6 D6 B5:4 G5:4 E6:4 G6:4 C6:4 E6:4 D6:4 A#5:4 G5:4 -:4",
snow_c="C6:8 E6:8 A5:8 C6:8 G5:8 E6:8 D6:12 -:4 C6:8 A6:8 G6:8 F6:8 F6:4 E6:4 D6:4 C6:4 B5:8 G5:8",
boss_a="E5 E5 D#5 E5 G5 E5 D#5 E5 F5 F5 E5 F5 G#5 F5 E5 F5 E5 E5 D#5 E5 A5 G5 F#5 D#5 E5 B5 A#5 B5 E5:4 -:4 A5 A5 G#5 A5 C6 A5 G#5 A5 B5 B5 A5 B5 D6 B5 A5 G5 F#5 G5 A5 F#5 B5 A5 G5 F#5 E5:4 B4:4 E5:4 -:4",
boss_b="E6:6 D6 C6:4 G5:4 F#6:6 E6 D6:4 A5:4 G6:4 F#6 E6 B5:4 E6:4 E6:12 -:4 C6 E6 G6 E6 C6 G5 E5 G5 D6 F#6 A6 F#6 D6 A5 F#5 A5 B5 D#6 F#6 A6 G6:4 F#6:4 D#6:4 F#6:4 B6:4 -:4",
boss_c="E5:8 F5:8 G5:8 F5:4 E5:4 C6:8 B5:8 A5:4 G5:4 F#5:8 E5:8 G5:8 B5:8 E6:4 D#6:4 C6:12 B5:4 A5:4 F#5:4 D#5:4 B4:4",
map_a="E5 - G5 - C6:4 B5 A5 G5 - D5 - G5:4 -:4 A5 - C6 - E6:4 D6 C6 A5:4 F5:4 G5:4 -:4",
map_b="A5 - C6 - F6:4 E6 D6 B5 - D6 - G6:4 F6 E6 E6 D6 B5 G5 E5:4 G5:4 C6 B5 A5 B5 C6:4 E6:4 F6 E6 D6 C6 A5:4 C6:4 D6 C6 B5 A5 G5:4 B5:4 C6 - E6 - G6:4 E6:4 C6:8 -:8",
mega_a="C5 C5 E5 G5 C6:4 G5:4 A#5:3 A#5:1 F5 D5 A#5:4 F5:4 A5 A5 F5 A5 C6:4 F6:4 E6 D6 C6 G5 C6:4 -:4",
mega_b="A5 A5 C6 E6 A6:4 E6:4 F6 F6 E6 D6 C6:4 A5:4 G5 C6 E6 C6 G6:4 E6:4 D6 E6 D6 B5 G5:4 -:4",
bonus_a="F5 A5 C6 A5 F6:4 C6:4 E6 D6 C6 A#5 G5:4 E5:4 F5 A5 C6 F6 A6:4 F6:4 G6 E6 C6 A#5 F6:4 -:4",
bonus_b="D6 F6 A6 F6 D6:4 A5:4 C#6 E6 G6 E6 C#6:4 A5:4 D6 E6 F6 G6 A6:4 F6:4 B5 D6 F6 D6 G6:4 -:4 E6 G6 A#6 G6 E6:4 C6:4 F6 E6 D6 C6 A5:4 F5:4 D6 B5 G5 B5 F6 D6 B5 G5 C6 E6 G6 A#6 G6:4 -:4",
end_a="G5:4 E5:4 C5:4 E5:4 A5:8 G5:8 F5:4 A5:4 C6:4 A5:4 G5:12 -:4 F5:4 G5:4 A5:4 B5:4 C6:8 E5:8 D5:4 E5:4 F5:4 D5:4 C5:12 -:4",
end_b="E6:8 D6:4 C6:4 B5:8 G5:8 A5:4 B5:4 C6:4 D6:4 E6:12 -:4 F6:8 E6:4 D6:4 C6:8 A5:8 D6:4 C6:4 B5:4 A5:4 G5:12 -:4",
slide_a="G5 E5 G5 A5 C6:4 A5 G5 E5 G5 A5 G5 E5:4 -:4 F5 A5 C6 A5 D6:4 C6 A5 G5 E5 D5 E5 C5:4 -:4 G5 E5 G5 A5 C6:4 E6:4 D6 C6 A5 C6 G5:4 E5:4 F5 A5 G5 E5 D5 E5 G5 B5 C6:4 G5:4 C6:4 -:4",
slide_b="E6:3 D6:1 C6 A5 C6:4 A5:4 G6:3 E6:1 D6 B5 D6:4 B5:4 F6 E6 D6 C6 A5 C6 D6 F6 E6:4 C6:4 G5:4 -:4 E6:3 D6:1 C6 A5 C6:4 E6:4 D6 B5 G5 B5 D6:4 G6:4 F6 D6 A5 D6 F6 E6 D6 C6 D6:4 B5:4 G5:4 -:4",
hub_a="C6:4 G5:4 E5 F5 G5:4 A5:4 C6:4 G5:8 F5:4 A5 C6 E6:4 D6 C6 D6:12 -:4 C6:4 G5:4 E5 F5 G5:4 A5:4 E6:4 D6 C6 A5:4 F5 A5 G5 F5 E5:4 D5:4 C5:12 -:4",
hub_b="E6:6 D6 C6:4 B5:4 A5:8 E5:8 F5:4 A5:4 C6 D6 C6 A5 G5:12 -:4 E6:6 D6 C6:4 E6:4 F6:4 E6:4 D6:4 C6:4 D6:4 A5:4 F#5:4 A5:4 B5:4 D6:4 G5:4 -:4",
)
S={}
def song(n,**o):
    def d(f): S[n]=(f,o); return f
    return d
# every song: sec(B,t,name) plays one part; order: names and bars; the first `intro` parts come only once
SWR='7.565.567.565.56'                                                                            # the ride of a swing drummer
@song('title',bpm=132,mx=dict(bass=.85),swing=.30,order=[('i',4),('a',8),('a2',8),('b',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.7,4600))
def _(B,t,p):
    A=CH('C Am7 F G7 CM7 Am7 Dm7+G7 C6'); Bb=CH('FM7 G7 Em7 Am7 Dm7 G7 CM7 C7'); B.key=2 if p in('a3',) else 0
    jazz={51:SWR,44:'....5.......5...',36:'5.......4.......',38:'....2..3....2..4'}; big={51:'7...7.587...7.58',44:'....6.......6...',36:'7.....4.7.......',38:'....8..2....8..3'}
    if p=='i':
        c=CH('C Am7 Dm7 G7'); r="G5:3 G5:1 C6 E6:6 C6:4 A5:3 A5:1 C6 E6:6 C6:4 D6 F6 D6 A5 F5:4 A5:4 B5:3 B5:1 D6 F6:2 -:4 G6:4"
        B.lead(t,r,56,'horns',.86,74,-12,second=.8,ch=c); B.lead(t,r,65,'horns',.7,54,-12); B.lead(t,r,57,'horns',.7,88,-24); B.bass(t,c,32,'w'); B.comp(t,c,0,'0-3-8 6-2-7 12-2-8',pan=46); B.drums(t,3,big); B.drums(t,3,{42:'...............5'}); B.crash(t); B.fill(t+48,2); B.drums(t+48,1,{36:'8...8.......8...'}); return
    c=Bb if p[0]=='b' else A; soft=p in('a','c'); B.crash(t)
    B.bass(t,c,32,'w'); B.comp(t,c,0,'2-1.5-6 6-1.5-5 10-1.5-6 14-1.5-7/0-3-5 6-1.5-6 14-1.5-6',vol=.5,pan=44); B.comp(t,c,26,'0-1.6-4 4-1.4-7 8-1.6-4 12-1.4-7',vol=.42,pan=88,mid=55)
    if p=='a': B.lead(t,T['title_a'],66,vol=.80,pan=58,up=-12,slide=1,hold=1); B.lead(t,T['title_a'],11,'spark',.5,84)
    if p in('a2','a3'): B.lead(t,T['title_a'],56,'lead',.84,64,-12 if B.key==0 else -12,second=.62,ch=c,slide=1); B.lead(t,T['title_a'],65,'horns',.6,40,-12); B.lead(t,T['title_a'],57,'horns',.62,92,-24); B.comp(t,c,48,'0-15-5',stem='pad',vol=.42,pan=64,mid=67,hold=1); B.comp(t+0,c,61,'6-1.4-8 14-1.4-8/6-1.4-7 10-1-7 12-2-8',stem='horns',vol=.62,pan=76,mid=62)
    if p=='b': B.lead(t,T['title_b'],71,vol=.80,pan=54,hold=1); B.comp(t,c,48,'0-15.5-5',stem='pad',vol=.46,mid=66,hold=1); B.comp(t,c,11,'0-3-4 3-1-3 6-6-5',stem='spark',vol=.42,pan=90,mid=72)
    if p=='b2': B.lead(t,T['title_b'],56,vol=.82,pan=64,up=-12,second=.6,ch=c,slide=1); B.lead(t,T['title_b'],71,'spark',.5,40); B.comp(t,c,48,'0-15.5-6',stem='pad',vol=.5,mid=66,hold=1); B.comp(t,c,61,'2-1-7 6-1.4-8 14-1.4-8/0-2-7 6-1.4-7 12-2-8',stem='horns',vol=.6,pan=80,mid=60)
    if p=='c': B.lead(t,T['title_c'],0,vol=.78,pan=60); B.lead(t,T['title_c'],26,'spark',.5,92,-12); B.comp(t,c,65,'0-1-7 3-1.2-7/10-1-6 14-1.2-8',stem='horns',vol=.4,pan=42,mid=58)
    B.drums(t,8 if soft else 8,jazz if soft else big,kit=0); B.fill(t+112,1 if p in('a','b') else 3)
@song('house',bpm=168,swing=.28,order=[('i',2),('a',8),('a2',8),('b',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.1,5200))
def _(B,t,p):
    A=CH('C6 G7+C6 C6 D9+G7 FM7+C6 G7+C6 G7 C6'); Bb=CH('Am6 E7 Am6 A7 Dm6 Am6 B7 E7'); Cc=CH('C6 A7 Dm7 G7 C6 A7 D9 G7'); pump='0-1.7-6 4-1.1-9 8-1.7-6 12-1.1-9/0-1.7-6 4-1.1-9 8-1.7-6 12-1.1-8 14-.8-5'
    c={'i':CH('C6 G7'),'a':A,'b':Bb,'c':Cc}[p[0]]
    B.comp(t,c,25,pump,vol=.72,pan=34,mid=54,strum=.09,lvl=104); B.comp(t,c,24,pump,vol=.62,pan=94,mid=57,strum=.12,lvl=100); B.bass(t,c,32,'1@0-3.4 5@8-3.4/1@0-3.4 5@8-2.6 n@12-3' if p!='c' else 'w',vol=.9)
    if p=='i': B.lead(t,"G4:1 A4:1 C5 D#5:1 E5:1 G5 A5:1 G5:1 D#5:1 E5:1 C5 - G5 B5 D6 F6 E6 D6 B5 G5",26,vol=.7); return
    if p=='a': B.lead(t,T['house_a'],71,vol=.82,pan=56,hold=1,slide=1)
    if p=='a2': B.lead(t,T['house_a'],40,vol=.80,pan=72,hold=1,slide=1); B.lead(t,T['house_a'],21,'horns',.55,40,-12); B.comp(t,c,11,'2-1-5 6-1-4 10-1-5 14-1-6',stem='spark',vol=.45,pan=90,mid=72)
    if p=='b': B.lead(t,T['house_b'],40,vol=.82,pan=60,hold=1,slide=1,second=.42,ch=c); B.comp(t,c,21,'0-15-4',stem='pad',vol=.42,pan=44,mid=62,hold=1)
    if p=='b2': B.lead(t,T['house_b'],71,vol=.8,pan=50,hold=1); B.lead(t,T['house_b'],40,'horns',.62,86,-12,hold=1); B.comp(t,c,21,'0-15-5',stem='pad',vol=.46,pan=64,mid=62,hold=1)
    if p=='c': B.lead(t,T['house_c'],26,vol=.84,pan=64,up=-12,slide=1); B.lead(t,T['house_c'],11,'spark',.42,88)
    if p=='a3': B.lead(t,T['house_a'],71,vol=.80,pan=50,hold=1); B.lead(t,T['house_a'],40,'horns',.66,84,0,hold=1,second=.5,ch=c); B.comp(t,c,21,'0-15-5',stem='pad',vol=.46,pan=64,mid=64,hold=1); B.lead(t,T['house_a'],9,'spark',.34,96,12)
    B.drums(t,8,{38:'2.323.322.323.42',44:'....5.......5...',36:'4.......3.......'},kit=40,vol=.72); 
    if p in('a3','b2'): B.drums(t,8,{54:'....6.......6..3'},kit=40,stem='perc')
    B.drums(t+112,1,{38:'........5.6.7.78'},kit=40)
@song('garden',bpm=128,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.4,5200))
def _(B,t,p):
    A=CH('G D7 GM7 D7+G Em7 D7 C+D7 D7+G'); Bb=CH('C D G Em C D G G7'); Cc=CH('Em C G D Em C Am7 D7'); uke='0-1.6-7 4-1.2-6 6-1.2-8 10-1.2-7 12-1.2-6 14-1.2-7'; c={'i':CH('G C G D7'),'a':A,'b':Bb,'c':Cc}[p[0]]; full=p not in('i','c')
    B.comp(t,c,24,uke,vol=.70,pan=36,mid=67,strum=.13,lvl=106); 
    if p!='i': B.comp(t,c,25,'0-3-5 4-1.5-8 8-3-5 10-1.5-4 12-1.5-8 14-1.5-5',vol=.52,pan=96,mid=55,strum=.10)
    if p=='i': B.lead(t,"G5 B5 D6 B5 G5:4 -:4 E5 G5 C6 G5 E5:4 -:4 G5 B5 D6 G6 F#6 D6 B5 G5 A5:4 C6:4 F#5:4 D5:4",9,'spark',.55,72); B.drums(t,4,{39:'....7.......7...',36:'7.......7.......'}); B.drums(t,4,{54:'..4...4...4...4.'},stem='perc'); B.bass(t+32,c[2:],32,'1@0-3 5@8-3'); return
    B.bass(t,c,32,'1@0-3 1@6-1.6 5@8-3 6@12-3/1@0-3 5@6-1.6 8@8-3 n@14-1.6' if full else '1@0-7 5@8-7')
    if p in('a','a3'): B.lead(t,T['garden_a'],78,vol=.62,pan=62,up=0,hold=1,slide=1,lvl=96); B.lead(t,T['garden_a'],9,'spark',.36,92)
    if p=='a2': B.lead(t,T['garden_a'],73,vol=.80,pan=54,hold=1); B.lead(t,T['garden_a'],105,'horns',.62,88,-12)
    if p=='a3': B.lead(t,T['garden_a'],73,'horns',.62,40,0,hold=1,second=.6,ch=c); B.comp(t,c,48,'0-15.5-6',stem='pad',vol=.5,mid=66,hold=1); B.comp(t,c,105,'0-1-6 2-1-t5 3-1-06 6-1-t5 8-1-6 10-1-t5 11-1-06 14-1-t5',vol=.4,pan=110,mid=62)
    if p=='b': B.lead(t,T['garden_b'],73,vol=.80,pan=58,hold=1,up=-0); B.comp(t,c,21,'0-15.5-5',stem='pad',vol=.46,pan=50,mid=64,hold=1); B.lead(t,T['garden_b'],9,'spark',.30,96)
    if p=='b2': B.lead(t,T['garden_b'],78,vol=.60,pan=60,hold=1,lvl=94); B.lead(t,T['garden_b'],40,'horns',.62,84,-12,hold=1,second=.55,ch=c); B.comp(t,c,48,'0-15.5-6',stem='pad',vol=.52,mid=64,hold=1)
    if p=='c': B.lead(t,T['garden_c'],105,vol=.76,pan=70); B.lead(t,T['garden_c'],12,'spark',.42,40); B.comp(t,c,49,'0-15.8-5',stem='pad',vol=.55,mid=62,hold=1); B.drums(t,4,{36:'6...6...6...6...',70:'4.3.4.3.4.3.4.3.'}); B.drums(t+64,4,{36:'7...7...7...7...',39:'....6.......6...',70:'5353535353535353'}); B.fill(t+112,2); return
    B.drums(t,8,{36:'8.....5.8...5...',39:'....7.......7...',38:'....6.......6..2',42:'5.4.5.4.5.4.5.44'}); B.drums(t,8,{54:'..5...5...5...5.',70:'4343434343434343'},stem='perc'); B.crash(t,55,'6'); B.fill(t+112,1)
@song('roof',bpm=108,sw16=.16,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.5,3800))
def _(B,t,p):
    A=CH('Am9 Dm9 Am9 Dm9 FM7 Dm9+E7b9 Bm7b5+E7b9 Am9'); Bb=CH('FM9 G13 Em7 Am9 FM9 G13 Am9 E7b9'); Cc=CH('Dm9 G13 CM9 FM9 Bm7b5 E7b9 Am9 E7b9'); c={'i':CH('Am9 Dm9 Am9 E7b9'),'a':A,'b':Bb,'c':Cc}[p[0]]
    B.bass(t,c,36,'1@0-1.6 1g@2.5-.5 8@3-.8 1@6-1.6 7@8-.9 8@10-.9 5@11-.8 1@14-.9 ng@15-.7/1@0-1.6 8@3-.8 5@6-1 7@7-.8 8@10-1.4 1g@12-.4 n@14-1.7',vol=.84)
    B.comp(t,c,4,'0-2.5-6 3-1-4 7-3-6 14-1.5-5/0-5-6 10-1-5 11-4-6',vol=.56,pan=46,mid=60)
    B.comp(t,c,28,'2-.4-t5 3-.4-t4 6-.4-t6 9-.4-t4 11-.4-t5 14-.4-t6 15-.4-t4',vol=.44,pan=100,mid=64)
    if p!='i': B.comp(t,c,7,'1-.5-b5 3-.5-t6 5-.4-b4 7-.6-t6 9-.5-b5 10-.5-t5 13-.6-t6',vol=.36,pan=22,mid=58)
    hits='0-.8-8 3-.8-7/10-.7-7 11-.7-8 14-1.6-8'
    if p=='i': B.lead(t,"A5:1 -:1 C6:1 -:1 E6:3 D6:1 C6:1 A5:1 -:6 F5:1 -:1 A5:1 -:1 C6:3 A5:1 G5:1 E5:1 -:6 A5:1 -:1 C6:1 -:1 E6:3 G6:1 E6:1 D6:1 C6:1 A5:1 -:4 G#5:2 B5:2 D6:2 F6:2 E6:4 -:4",73,vol=.74,pan=76)
    if p=='a': B.lead(t,T['roof_a'],66,vol=.84,pan=58,up=0,slide=1,hold=1); B.comp(t,c,61,'/14-1.4-7',stem='horns',vol=.6,pan=84,mid=62)
    if p in('a2','a3'): B.lead(t,T['roof_a'],66,vol=.80,pan=54,slide=1,hold=1); B.lead(t,T['roof_a'],59,'horns',.6,84,0,second=.7,ch=c); B.comp(t,c,61,hits,stem='horns',vol=.66,pan=70,mid=64)
    if p=='b': B.lead(t,T['roof_b'],73,vol=.80,pan=70,hold=1); B.comp(t,c,48,'0-15.8-5',stem='pad',vol=.52,mid=66,hold=1)
    if p=='b2': B.lead(t,T['roof_b'],56,vol=.8,pan=66,up=-12,hold=1,second=.6,ch=c); B.lead(t,T['roof_b'],66,'horns',.62,40,-12,hold=1); B.comp(t,c,48,'0-15.8-6',stem='pad',vol=.55,mid=67,hold=1)
    if p=='c': B.lead(t,T['roof_c'],4,vol=.86,pan=60,up=0); B.lead(t,T['roof_c'],11,'spark',.40,92); B.comp(t,c,53,'0-15.8-4',stem='pad',vol=.40,mid=64,hold=1)
    B.drums(t,8 if p!='i' else 4,{36:'8..3..7...8..4..' if p!='c' else '7..3..6...7.....',38:'....8..2.2..8..3' if p!='c' else '........8.......',42:'6354635463546354'},kit=8); B.drums(t,8 if p!='i' else 4,{46:'..............5.'},kit=8); B.drums(t,8 if p!='i' else 4,{70:'3232323232323232',63:'...5...5..5...5.',64:'5.....5.....5...'},stem='perc'); B.crash(t); B.fill(t+(112 if p!='i' else 48),0)
@song('harbor',bpm=120,order=[('i',4),('a',8),('a2',8),('b',8),('c',8),('b2',8),('a3',8)],intro=1,space=(1.2,5600))
def _(B,t,p):
    A=CH('F A# C F A# F C7 F'); Bb=CH('A# C Am Dm Gm C7 F F7'); Cc=CH('F A# C7 F F A# C7 F'); c={'i':CH('F A# C7 F'),'a':A,'b':Bb,'c':Cc}[p[0]]
    B.bass(t,c,33,'1@0-2.6 3@6-1.5 5@8-2.6 8@14-1.5/1@0-2.6 5@6-1.5 8@8-1.5 5@11-1.2 n@14-1.5',vol=.92)
    B.comp(t,c,25,'2-1-7 3-.6-4 6-1-8 10-1-7 11-.6-4 14-1-8',vol=.56,pan=98,mid=60,strum=.05); B.comp(t,c,12,'0-1-b6 2-1-t5 3-1-06 5-1-t4 6-1-t6 8-1-b6 10-1-t5 11-1-06 14-1-t6',vol=.50,pan=30,mid=64)
    if p=='i': B.lead(t,"F5:3 A5:3 C6 F6:4 C6:4 D6:3 A#5:3 F5 D5:4 -:4 E5:3 G5:3 C6 E6:4 G6:4 F6:3 C6:3 A5 F5:4 -:4",114,vol=.84,pan=60,second=.55,ch=c)
    if p=='a': B.lead(t,T['harbor_a'],114,vol=.86,pan=60,second=.40,ch=c)
    if p=='a2': B.lead(t,T['harbor_a'],114,vol=.80,pan=52); B.lead(t,T['harbor_a'],73,'horns',.62,88,0,hold=1); B.comp(t,c,61,'0-1-7 3-1-6/6-1-6 11-1-6 14-1.4-8',stem='horns',vol=.55,pan=74,mid=62)
    if p=='b': B.lead(t,T['harbor_b'],56,vol=.80,pan=60,up=-12,second=.66,ch=c,slide=1); B.lead(t,T['harbor_b'],114,'spark',.42,92); B.comp(t,c,21,'0-2-6 3-2-5 6-8-6',stem='pad',vol=.45,pan=40,mid=62)
    if p=='c': B.lead(t,T['harbor_c'],12,vol=.86,pan=66); B.lead(t,T['harbor_c'],114,'spark',.5,40,0); B.comp(t,c,53,'0-3-6 6-6-5',stem='pad',vol=.42,mid=64)
    if p=='b2': B.lead(t,T['harbor_b'],114,vol=.80,pan=56,second=.45,ch=c); B.lead(t,T['harbor_b'],56,'horns',.70,84,-12,second=.6,ch=c); B.comp(t,c,48,'0-15.5-5',stem='pad',vol=.46,mid=66,hold=1)
    if p=='a3': B.lead(t,T['harbor_a'],114,vol=.82,pan=60,second=.5,ch=c); B.lead(t,T['harbor_a'],56,'horns',.64,84,-12,second=.6,ch=c); B.lead(t,T['harbor_a'],72,'spark',.36,44,0); B.comp(t,c,48,'0-15.5-5',stem='pad',vol=.46,mid=66,hold=1)
    n=8 if p!='i' else 4; B.drums(t,n,{36:'8...8...8...8...',38:'...6..6....6..6.',42:'5.5.5.5.5.5.5.5.',46:'..............4.'} if p!='c' else {36:'8...8...8...8...'}); B.drums(t,n,{63:'..5...7...5...77',62:'7.....5.7.......',64:'....6..5....6...',70:'5353535353535353',73:'7..7..7.7..7..7.',56:'6...4.4.6...4.4.' if p in('c','a3','b2') else '................'},stem='perc'); B.crash(t); B.fill(t+(112 if n==8 else 48),3 if p in('a2','b2') else 1)
    if p in('b','c'): B.drums(t+96,2,{66:'......5....65...',65:'....7.....7...77'},stem='perc')
@song('cellar',bpm=112,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.4,3000))
def _(B,t,p):
    A=CH('Em C Em B7+Em C+D Em Am+B7 Em'); Bb=CH('Am6 Em B7 Em Am6 Em F#7 B7'); Cc=CH('Em Em C7+Em Em Em+Am6 Em+B7 B7 B7'); c={'i':CH('Em Em C7 B7'),'a':A,'b':Bb,'c':Cc}[p[0]]
    B.bass(t,c,43,'1@0-1.4 5@4-1.2 1@8-1.4 5@12-1.2/1@0-1.4 5l@4-1.2 1@8-1.4 n@12-1.2 ng@14-1.2',vol=.9,lo=28); B.lead(t,'',58)
    B.comp(t,c,45,'4-.8-t7 6-.8-t4 12-.8-t7 14-.8-t5',vol=.72,pan=34,mid=60); B.comp(t,c,6,'0-.8-b5 3-.8-t5 4-.8-t6 8-.8-b5 11-.8-t5 12-.8-t6',vol=.42,pan=96,mid=60)
    if p=='i': B.lead(t,"E5:1 -:7 B5:1 -:7 A#5:1 -:7 G5:1 -:7 E5:1 G5:1 A#5:1 C6:1 -:12 D#5:1 F#5:1 A5:1 C6:1 B5:4 -:8",8,'spark',.7,76); B.comp(t,c,53,'0-15.8-5',stem='pad',vol=.6,mid=60,hold=1); B.drums(t,4,{76:'6..5..6.....5...',77:'....5.......5.5.'},stem='perc'); return
    if p=='a': B.lead(t,T['cellar_a'],70,vol=.86,pan=58,up=-24,art=.72); B.lead(t,T['cellar_a'],45,'spark',.62,84,0,art=.5)
    if p=='a2': B.lead(t,T['cellar_a'],71,vol=.80,pan=54,up=-12,art=.8); B.lead(t,T['cellar_a'],13,'spark',.46,88,0,art=.6); B.lead(t,T['cellar_a'],70,'horns',.62,40,-24,art=.7)
    if p=='b': B.lead(t,T['cellar_b'],40,vol=.80,pan=66,hold=1,slide=1); B.comp(t,c,48,'0-2-6 6-1.4-5 8-6-6',stem='pad',vol=.46,mid=60)
    if p=='b2': B.lead(t,T['cellar_b'],40,vol=.80,pan=70,hold=1,slide=1); B.lead(t,T['cellar_b'],21,'horns',.62,44,-12,second=.5,ch=c); B.comp(t,c,49,'0-15.8-6',stem='pad',vol=.50,mid=58,hold=1); B.lead(t,T['cellar_b'],8,'spark',.34,96)
    if p=='c': B.lead(t,T['cellar_c'],8,vol=.82,pan=70); B.lead(t,T['cellar_c'],45,'spark',.6,40,-12); B.comp(t,c,52,'0-15.8-5',stem='pad',vol=.62,mid=57,hold=1); B.drums(t,8,{47:'7...............',41:'..........4.5.6.'},kit=48,vol=.7)
    if p=='a3': B.lead(t,T['cellar_a'],40,vol=.76,pan=70,art=.8,hold=1); B.lead(t,T['cellar_a'],71,'horns',.66,40,-12,art=.8,second=.55,ch=c); B.lead(t,T['cellar_a'],58,'horns',.62,60,-36,art=.7); B.lead(t,T['cellar_a'],13,'spark',.42,92,0,art=.6); B.comp(t,c,52,'0-15.8-5',stem='pad',vol=.50,mid=60,hold=1)
    B.drums(t,8,{76:'6...4.6...6.4...',77:'....6.......6.5.',39:'....4.......4...' if p in('b','b2') else '................',85:'7..5..7.7...5555' if p in('b','b2') else '7.......7.....5.'},stem='perc'); B.drums(t,8,{36:'7.......6.......',38:'....3..2....3.33',42:'....4.......4...'},kit=40,vol=.8)
    if p in('b2','a3'): B.drums(t,8,{54:'....5.......5...'},stem='perc'); B.crash(t,57,'5')
@song('snow',bpm=118,swing=.10,order=[('i',4),('a',8),('b',8),('a2',8),('c',8),('b2',8),('a3',8)],intro=1,space=(2.2,5000))
def _(B,t,p):
    A=CH('C F C G Am7 FM7 G7 C'); Bb=CH('F G Em7 Am7 Dm7 G C C7'); Cc=CH('Am FM7 C G Am F Dm7 G7'); c={'i':CH('C F Am7 G7'),'a':A,'b':Bb,'c':Cc}[p[0]]; n=4 if p=='i' else 8; B.key=2 if p=='a3' else 0
    B.comp(t,c,46,'0-3-07 2-3-17 4-3-26 6-3-36 8-3-47 10-3-36 12-3-26 14-3-16',vol=.52,pan=36,mid=55); B.drums(t,n,{83:'5.4.6.4.5.4.6.4.'},stem='perc',vol=.75)
    if p=='i': B.lead(t,"C6:2 E6 G6 E6 C6:4 -:4 A5 C6 F6 C6 A5:4 -:4 E6 C6 A5 C6 E6 G6 A6:4 G6:4 F6:4 D6:4 B5:4",8,'spark',.72,70); return
    B.bass(t,c,32,'1@0-3 5@8-3 6@12-2/1@0-3 5@8-3 n@14-1.6'); B.comp(t,c,45,'2-.8-t4 4-.8-t7 6-.8-t4 10-.8-t4 12-.8-t7 14-.8-t4',vol=.55,pan=92,mid=64)
    if p=='a': B.lead(t,T['snow_a'],8,vol=.86,pan=60,up=0); B.lead(t,T['snow_a'],73,'horns',.6,50,0,hold=1); B.comp(t,c,48,'0-15.8-4',stem='pad',vol=.42,mid=62,hold=1)
    if p=='b': B.lead(t,T['snow_b'],40,vol=.8,pan=48,hold=1,slide=1); B.lead(t,T['snow_b'],48,'pad',.55,60,-12,hold=1); B.comp(t,c,60,'0-7.5-5 8-7.5-5',stem='horns',vol=.5,pan=76,mid=55,hold=1)
    if p=='a2': B.lead(t,T['snow_a'],71,vol=.78,pan=54,hold=1); B.lead(t,T['snow_a'],9,'spark',.42,92,0); B.comp(t,c,48,'0-15.8-5',stem='pad',vol=.48,mid=64,hold=1); B.lead(t,T['snow_a'],60,'horns',.5,80,-12,hold=1)
    if p=='c': B.lead(t,T['snow_c'],52,vol=.74,pan=64,up=-0,hold=1); B.lead(t,T['snow_c'],60,'horns',.62,82,-12,hold=1); B.comp(t,c,48,'0-15.9-6',stem='pad',vol=.6,mid=62,hold=1); B.comp(t,c,8,'0-1-t4 3-1-t3 6-1-t4 9-1-t3 12-1-t4',stem='spark',vol=.4,pan=94,mid=74); B.drums(t+96,2,{47:'3.3.3.4.4.5.5.67'},kit=48)
    if p in('b2','a3'): M=T['snow_b' if p=='b2' else 'snow_a']; B.lead(t,M,56,vol=.72,pan=62,up=-12,hold=1,second=.6,ch=c); B.lead(t,M,48,'pad',.66,56,0,hold=1); B.lead(t,M,9,'spark',.44,92,0); B.lead(t,M,60,'horns',.6,84,-12,hold=1); B.comp(t,c,48,'0-15.8-5',stem='pad',vol=.4,mid=55,hold=1)
    if p!='c': B.drums(t,8,{36:'6.......5.......',38:'....3..2....3...',42:'3.2.4.2.3.2.4.2.'} if p in('a','b') else {36:'7.....4.7.......',38:'....6.......6..3',42:'4.3.5.3.4.3.5.3.'},kit=40 if p in('a','b') else 0); B.crash(t,49 if p[-1:] in '23' else 55,'5'); B.fill(t+112,2 if p[-1:] in '23' else 0,.6)
@song('boss',bpm=158,order=[('i',4),('a',8),('a2',8),('b',8),('c',8),('a3',8),('b2',8)],intro=1,space=(1.8,3400),loud=.17)
def _(B,t,p):
    A=CH('E5 F5 E5 E5+B5 A5 G5 B5 E5'); Bb=CH('C5 D5 E5 E5 C5 D5 B5 B5'); Cc=CH('E5+F5 E5 C5+E5 A5+B5 E5 E5+B5 C5 B5'); q={'5':''}; full=lambda c:[x.replace('E5','Em').replace('A5','Am').replace('B5','B7').replace('F5','F').replace('G5','G').replace('C5','C').replace('D5','D') for x in c]
    c={'i':CH('E5 F5 E5 B5'),'a':A,'b':Bb,'c':Cc}[p[0]]; f=full(c); n=4 if p=='i' else 8; chug='0-1.6-9 2-.6-6 3-.6-6 4-1.6-8 6-.6-6 7-.6-6 8-1.6-9 10-.6-6 11-.6-6 12-1.6-8 14-1.2-7'; hold='0-7.6-8 8-7.6-8'
    g=chug if p[0]!='b' else hold; B.comp(t,c,30,g,vol=.62,pan=14,mid=42,n=3,lvl=96); B.comp(t,c,29,g,vol=.62,pan=114,mid=42,n=3,lvl=96); B.bass(t,c,34,'1@0-1.6 1@2-.8 1@3-.8 1@4-1.6 1@6-.8 1@7-.8 1@8-1.6 1@10-.8 1@11-.8 1@12-1.6 5@14-1.6',vol=.92)
    B.comp(t,f,48,'0-.8-7 2-.8-4 3-.8-4 4-.8-6 6-.8-4 7-.8-4 8-.8-7 10-.8-4 11-.8-4 12-.8-6 14-.8-5' if p[0]!='b' else '0-15.8-7',stem='pad',vol=.60,mid=62,hold=p[0]=='b')
    if p=='i': B.comp(t,f,61,'0-3-9 6-1.4-8 8-6-9',stem='horns',vol=.78,pan=64,mid=52); B.comp(t,f,52,'0-15.8-7',stem='pad',vol=.6,mid=60,hold=1)
    if p=='a': B.lead(t,T['boss_a'],61,vol=.84,pan=60,up=-12,art=.8); B.lead(t,T['boss_a'],48,'spark',.6,84,0,art=.7)
    if p in('a2','a3'): B.lead(t,T['boss_a'],61,vol=.84,pan=60,up=-12,art=.8,second=.5,ch=f); B.lead(t,T['boss_a'],48,'spark',.62,90,0,art=.7); B.lead(t,T['boss_a'],30,'horns',.55,40,-12); B.comp(t,f,19,'0-15.8-6',stem='pad',vol=.34,mid=60)
    if p in('b','b2'): B.lead(t,T['boss_b'],30,vol=.74,pan=62,up=-12,hold=1,slide=1); B.lead(t,T['boss_b'],56,'horns',.70,84,-12,hold=1); B.comp(t,f,52,'0-15.8-7',stem='pad',vol=.62,mid=62,hold=1)
    if p=='b2': B.lead(t,T['boss_b'],48,'spark',.62,44,0,hold=1); 
    if p=='c': B.lead(t,T['boss_c'],52,vol=.80,pan=64,hold=1); B.lead(t,T['boss_c'],60,'horns',.8,76,-12,hold=1); B.lead(t,T['boss_c'],58,'horns',.7,56,-24); B.comp(t,f,47,'0-1-b9 6-1-b6 8-1-b8 14-1-b7',stem='perc',vol=.8,mid=40)
    D={36:'8.55..5.8.55..5.',38:'....8.......8..3',42:'6.5.6.5.6.5.6.5.'} if p[0]=='a' else {36:'8..5..8...8.....',38:'........9.......',51:'7...6...7...6...'} if p[0]=='b' else {36:'8.558.558.558.55',45:'........5.6.....',43:'............67..',38:'....6.......8...'}
    B.drums(t,n,D,kit=16,vol=.95); B.crash(t); B.drums(t+(n//2)*16,1,{57:'8...............'},kit=16); B.fill(t+(n-1)*16,3 if p!='i' else 1,.95); B.drums(t,n,{47:'8.......6.......' if p!='i' else '8...8...8.8.8888'},kit=48,stem='perc',vol=.8)
@song('map',bpm=122,order=[('i',2),('a',8),('b',8),('a2',8),('b2',8)],intro=1,space=(1.5,5000))
def _(B,t,p):
    A=CH('C G7 Am FM7+G7')*2; Bb=CH('F G Em7 Am7 F G C C'); c={'i':CH('C G7'),'a':A,'b':Bb}[p[0]]; n=2 if p=='i' else 8
    B.comp(t,c,25,'0-2-7 3-1-5 4-1.4-8 7-1-5 8-2-7 11-1-5 12-1.4-8 14-1.4-6',vol=.58,pan=30,mid=58,strum=.08); B.comp(t,c,24,'0-1-05 2-1-15 4-1-25 6-1-35 8-1-05 10-1-25 12-1-35 14-1-25',vol=.52,pan=98,mid=67); B.bass(t,c,32,'1@0-3 5@6-1.6 1@8-3 5@12-3/1@0-3 5@6-1.6 8@8-3 n@14-1.6')
    M=T['map_a']*1; 
    if p=='i': B.lead(t,"G5 A5 B5 C6 D6 E6 F6 G6 D6 B5 G5 B5 D6:4 -:4",72,vol=.7); B.drums(t,2,{36:'7...7...7...7...',37:'..5...5...5..55.'}); return
    if p=='a': B.lead(t,M+' '+M,72,vol=.80,pan=60,art=.85); B.lead(t,M+' '+M,24,'spark',.55,88,0)
    if p=='b': B.lead(t,T['map_b'],40,vol=.80,pan=52,hold=1,slide=1); B.comp(t,c,21,'0-15.6-5',stem='pad',vol=.45,mid=62,hold=1); B.lead(t,T['map_b'],9,'spark',.32,96)
    if p=='a2': B.lead(t,M+' '+M,40,vol=.76,pan=50,hold=1); B.lead(t,M+' '+M,72,'horns',.62,84,0,second=.6,ch=c); B.comp(t,c,60,'0-7-5 8-7-5',stem='horns',vol=.5,pan=70,mid=55,hold=1); B.comp(t,c,48,'0-15.6-5',stem='pad',vol=.48,mid=66,hold=1)
    if p=='b2': B.lead(t,T['map_b'],72,vol=.74,pan=60,hold=1); B.lead(t,T['map_b'],56,'horns',.72,76,-12,second=.62,ch=c,hold=1); B.lead(t,T['map_b'],9,'spark',.36,96); B.comp(t,c,48,'0-15.6-6',stem='pad',vol=.52,mid=66,hold=1)
    B.drums(t,8,{36:'8.....5.8.......',38:'....7..2....7.33',42:'5.4.5.4.5.4.5.4.'}); B.drums(t,8,{54:'....6.......6...',70:'4343434343434343',64:'..5....5..5.....'},stem='perc'); B.crash(t,55,'6'); B.fill(t+112,1)
@song('mega',bpm=176,order=[('a',4),('b',4),('a2',4),('b2',4)],intro=0,space=(1.2,4600),loud=.17)
def _(B,t,p):
    A=CH('C A# F C'); Bb=CH('Am F C G'); c=A if p[0]=='a' else Bb; B.key=2
    B.comp(t,c,30,'2-1.2-8 6-1.2-9 10-1.2-8 14-1.2-9',vol=.56,pan=22,mid=52,n=3); B.comp(t,c,18,'2-1.2-7 6-1.2-8 10-1.2-7 14-1.2-8',vol=.6,pan=104,mid=62); B.bass(t,c,33,'1@0-1.8 3@2-1.8 5@4-1.8 6@6-1.8 8@8-1.8 6@10-1.8 5@12-1.8 n@14-1.8',vol=.9)
    M=T['mega_'+p[0]]; B.lead(t,M,56,vol=.86,pan=60,up=-12,second=.7,ch=c); B.lead(t,M,65,'horns',.7,40,-12); B.lead(t,M,57,'horns',.72,88,-24)
    if p[-1]=='2': B.lead(t,M,29,'spark',.6,74,-12); B.lead(t,M,72,'spark',.4,96,0)
    B.drums(t,4,{36:'8...8...8...8...',38:'....8.......8..4',42:'5.7.5.7.5.7.5.7.'},vol=.95); B.drums(t,4,{54:'....7.......7...',56:'5...5...5...5...' if p[0]=='b' else '................'},stem='perc'); B.crash(t); B.fill(t+48,1 if p[-1]=='2' else 0)
@song('bonus',bpm=126,sw16=.22,order=[('a',4),('a2',4),('b',8),('a3',4)],intro=0,space=(1.1,5200))
def _(B,t,p):
    A=CH('F6 C7 F6 C7+F6'); Bb=CH('Dm A7 Dm G7 C7 F6 G7 C7'); c=A if p[0]=='a' else Bb; n=len(c)
    B.comp(t,c,3,'0-1.4-b8 2-1-t7 4-1.4-b7 6-1-t8 8-1.4-b8 10-1-t7 12-1.4-b7 14-1-t8',vol=.62,pan=44,mid=58); B.bass(t,c,32,'1@0-1.6 5@4-1.6 1@8-1.6 5@12-1.6/1@0-1.6 5@4-1.6 8@8-1.6 n@12-1.6 ng@14-1',vol=.95); B.comp(t,c,26,'2-.9-7 6-.9-8 10-.9-7 14-.9-8',vol=.4,pan=98,mid=60)
    M=T['bonus_'+p[0]]; w=dict(a=71,a2=59,b=71,a3=56)[p]; B.lead(t,M,w,vol=.8,pan=60,up=-12 if w!=71 else 0,second=.6 if p!='a' else None,ch=c,slide=1)
    if p!='a': B.lead(t,M,13,'spark',.45,92,0); B.comp(t,c,61,'3-.8-7 6-1-8/0-1-7 11-.8-7 14-1-8',stem='horns',vol=.6,pan=78,mid=62)
    B.drums(t,n,{36:'9...9...9...9...',39:'....7.......7...',46:'..6...6...6...6.',42:'5..35..35..35..3'},kit=0); B.drums(t,n,{70:'5353535353535353',54:'..5...5...5...5.'},stem='perc'); B.crash(t); B.fill(t+(n-1)*16,0)
@song('clear',bpm=150,once=1,order=[('a',5)],space=(1.7,5200))
def _(B,t,p):
    c=CH('C F G7 C C'); M="C5 E5 G5 C6 E6:4 C6:4 A5 C6 F6 A5 C6:4 A5:4 G5 B5 D6 G6 F6 D6 B5 G5 C6:3 C6:1 C6 D6 E6:4 G6:4 C6:12"
    B.lead(t,M,56,vol=.88,pan=60,up=-0,second=.7,ch=c); B.lead(t,M,61,'horns',.8,80,-12); B.lead(t,M,73,'spark',.5,44,0); B.lead(t,M,9,'spark',.5,96,0); B.comp(t,c[:4],48,'0-15-7',stem='pad',vol=.6,mid=64); B.comp(t+64,['C'],48,'0-12-8',stem='pad',vol=.7,mid=66); B.bass(t,c[:4],32,'1@0-3 5@4-3 8@8-3 5@12-3'); B.bass(t+64,['C'],32,'1@0-10'); B.comp(t,c[:4],0,'0-1.5-7 4-1.5-6 8-1.5-7 12-1.5-6'); B.comp(t+64,['C'],0,'0-10-9')
    B.drums(t,3,{36:'8...7...8...7...',38:'....7..4....7.44',42:'5.5.5.5.5.5.5.5.'}); B.drums(t+48,1,{38:'3.4.5.6.7.7.8888',36:'8.......8.......'}); B.crash(t); B.crash(t+64,49,'9'); B.crash(t+64,36,'9'); B.crash(t+64,57,'8')
@song('over',bpm=76,once=1,mx=dict(drums=.3),order=[('a',5)],space=(2.4,3600))
def _(B,t,p):
    c=CH('Am E7 F E7 Am'); M="C5:4 B4:4 A4:8 G#4:4 A4:4 B4:8 A4:4 G4:4 F4:8 E4:6 G#4 B4:4 E5:4 A4:14"
    B.lead(t,M,59,vol=.74,pan=60,up=12,hold=1,slide=1); B.lead(t,M,70,'horns',.6,80,0,hold=1); B.comp(t,c,48,'0-15.8-5',stem='pad',vol=.6,mid=57,hold=1); B.comp(t,c,0,'0-7-b5 2-6-t4 8-7-b5 10-6-t4',vol=.5); B.bass(t,c,32,'1@0-7 5@8-7',vol=.7); B.drums(t,4,{38:'....2.......2...',42:'2...2...2...2...'},kit=40,vol=.8)
@song('end',bpm=92,mx=dict(drums=.72),swing=.12,order=[('a',8),('b',8),('a2',8),('b2',8),('a3',8)],intro=0,space=(2.2,4600))
def _(B,t,p):
    A=CH('C F FM7 C F C+Am7 G7 C'); Bb=CH('Am7 Em7 F CM7 Dm7 Am7 D9 G7'); c=A if p[0]=='a' else Bb; B.key=2 if p=='a3' else 0; M=T['end_'+p[0]]
    B.comp(t,c,0,'0-4-b6 2-3-t4 4-3-t5 6-2-15 8-4-b5 10-3-t4 12-3-t5 14-2-25',vol=.62,pan=54,mid=60); B.bass(t,c,32,'1@0-6 5@8-5 n@14-1.6',vol=.8)
    if p!='a': B.comp(t,c,48,'0-15.9-6',stem='pad',vol=.6,mid=62,hold=1); B.drums(t,8,{36:'7.....4.6.......',38:'....5.......5..2',42:'3.3.4.3.3.3.4.3.'} if p!='b' else {36:'5.......5.......',37:'....5.......5...',42:'3.2.3.2.3.2.3.2.'}); B.comp(t,c,25,'0-3-5 4-2-6 8-3-5 12-2-6',vol=.4,pan=96,mid=57,strum=.12)
    if p=='a': B.lead(t,M,0,vol=.76,pan=64,up=0); B.comp(t,c,48,'0-15.9-3',stem='pad',vol=.4,mid=60,hold=1)
    if p=='b': B.lead(t,M,73,vol=.76,pan=60,hold=1)
    if p=='a2': B.lead(t,M,40,vol=.8,pan=54,hold=1,slide=1); B.lead(t,M,60,'horns',.6,80,-12,hold=1)
    if p=='b2': B.lead(t,M,66,vol=.8,pan=60,up=-12,hold=1,slide=1); B.lead(t,M,48,'pad',.6,60,0,hold=1); B.crash(t,49,'5')
    if p=='a3': B.lead(t,M,56,vol=.76,pan=60,up=-12,hold=1,second=.6,ch=c); B.lead(t,M,48,'pad',.68,60,0,hold=1); B.lead(t,M,9,'spark',.42,92,0); B.comp(t,c,52,'0-15.9-6',stem='pad',vol=.5,mid=62,hold=1); B.crash(t,49,'7')
def render(n,path,q=5,only=None):
    f,o=S[n]; key=o.get('key',0); B=Band(o['bpm'],o.get('swing',0),o.get('sw16',0),seed=len(n)*7+3); t=0; at=[]; L=o['order']; I=o.get('intro',0); once=o.get('once'); L2=L if once else L+[L[I]]
    if not once: n4=sum(b*4 for _,b in L[I:]); B.q=round(n4*B.q*SR/64)*64/(n4*SR)                # whole blocks of the synthesizer: the second time round sounds exactly like the first
    for i,(p,b) in enumerate(L2): B.R=np.random.RandomState(hash_(n+p)); B.key=0; B.last={}; f(B,t,p); at.append(t); t+=b*16
    x=32 if not once else 0; body=sum(b*16 for _,b in L); a0=B.when(at[I]+x) if not once else 0; end=B.when(body+x) if not once else B.when(body)+o['space'][0]+.4; a=mix(B,end+(.05 if not once else 0),n,o['space'],o.get('mx',{}),o.get('loud',.150)); N=int(round(end*SR)); a=a[:N]
    if not once: j=int(round(a0*SR)); k=int(.22*SR); w=np.linspace(0,1,k)[:,None]; w=w*w*(3-2*w); a[-k:]=a[-k:]*(1-w)+a[j-k:j]*w      # the end becomes the very same sound that lies before the place where it goes on
    if once: k=int(1.0*SR); a[-k:]*=np.linspace(1,0,k)[:,None]**1.5
    save(path,a,q); return ' '.join(f'{k} {v:.0f}' for k,v in LV[n].items())+f' | {n} {N/SR:.1f} s, again from {a0:.2f}, {os.path.getsize(path)>>10} KB',int(round(a0*SR))
def name(n,k):
    """the song that game k plays for n: its own, if there is one"""
    return n+'_'+k if n+'_'+k in S else n
def hash_(s): import zlib; return zlib.crc32(s.encode())&0x7fffffff
if __name__=='__main__':
    import time; from multiprocessing import Pool
    t0=time.time(); d=sys.argv[1]; os.makedirs(d,exist_ok=True); W=sys.argv[2:] or list(S)
    with Pool(int(os.environ.get('PROCS','2'))) as p: R=p.starmap(render,[(n,f'{d}/{n}.ogg') for n in W],1)
    [print(r) for r,_ in R]; print(round(time.time()-t0),'s')
