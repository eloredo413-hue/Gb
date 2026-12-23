"""Original tunes: a melody in notation, chords for harmony and bass, and a drum pattern."""
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def note(s): return 1+N[s[:-1]]+12*(int(s[-1])-2)          # C2 = 1
def mel(s):
    o=[]
    for t in s.split():
        n,_,l=t.partition(':'); o+= [(0 if n=='-' else note(n),int(l or 2))]
    return o
Q={'':(0,4,7),'m':(0,3,7),'7':(0,4,10)}
def chord(c):
    r=c[:2] if len(c)>1 and c[1]=='#' else c[:1]; return N[r],Q[c[len(r):]]
def arp(ch,style):
    o=[]
    for c in ch.split():
        r,q=chord(c)
        if style=='a':
            for k in (0,1,2,1)*2: o.append((1+r+q[k]+24,2))
        elif style=='s': o+=[(0,2),(1+r+q[1]+24,1),(0,1),(0,2),(1+r+q[2]+24,1),(0,1)]*2 if 0 else sum([[(0,2),(1+r+q[1+k%2]+24,2)] for k in range(4)],[])
        else: o+=[(1+r+q[1]+24,8),(1+r+q[2]+24,8)]
    return o
def bass(ch,style):
    o=[]
    for c in ch.split():
        r,q=chord(c)
        if style=='w': o+=[(1+r,3),(0,1),(1+r+7,3),(0,1)]*2
        elif style=='r': o+=[(1+r+(12 if k%2 else 0),2) for k in range(8)]
        else: o+=[(1+r,12),(1+r+7,4)]
    return o
def drum(n,pat): return [({'k':1,'s':2,'h':3,'-':0}[c],2) for c in pat]*n
S={}
S['title']=(8,"E5:4 G5:4 A5:6 G5:2 E5:4 D5:4 C5:8 D5:4 E5:4 G5:6 E5:2 D5:12 -:4 E5:4 G5:4 A5:6 C6:2 B5:4 A5:4 G5:8 A5:4 G5:4 E5:4 D5:4 C5:12 -:4","C Am F G C Am G C",'l','l',"k-h-s-h-")
S['house']=(6,"C5 E5 G5 E5 A5:4 G5 -:2 F5 E5 D5 E5 C5:4 -:4 C5 E5 G5 E5 A5:4 C6 -:2 B5 A5 G5 F#5 G5:4 -:4 A5 A5 F5 A5 G5 G5 E5 G5 F5 F5 D5 F5 E5:4 C5:4 D5 E5 F5 D5 G5 F5 E5 D5 C5 -:2 G4 -:2 C5:4 -:4","C G7 C G F C G7 C",'s','w',"khshkhsh")
S['garden']=(6,"G5:3 A5:1 B5 D6 B5:4 G5:4 C6:3 B5:1 A5 G5 A5:4 -:4 G5:3 A5:1 B5 D6 E6:4 D6:4 C6 B5 A5 F#5 G5:4 -:4 E5 G5 B5 G5 E6:4 B5:4 C6 B5 A5 G5 F#5:4 D5:4 E5 G5 B5 G5 A5 C6 B5 A5 G5:4 F#5:4 G5:4 -:4","G D7 G G Em D7 C G",'a','w',"k-hhs-h-")
S['roof']=(6,"A4 C5 E5 A5 G5:4 E5:4 F5 E5 D5 C5 E5:4 -:4 A4 C5 E5 A5 C6:4 B5:4 A5 G5 F5 E5 D5:4 -:4 F5 A5 C6 A5 E5 A5 C6 A5 D5 F5 A5 F5 E5:4 G#5:4 A5:3 G5:1 F5 E5 D5 C5 B4 D5 A4:6 -:2 A4:4 -:4","Am Dm Am Dm F Am E7 Am",'a','r',"k-s-kks-")
S['cellar']=(7,"E5 - E5 G5 A#5:4 A5:4 E5 - E5 D5 C5:4 B4:4 E5 - E5 G5 B5:4 A#5:4 A5 G5 F#5 D#5 E5:4 -:4 C5:3 C5:1 E5 C5 D5:3 D5:1 F#5 D5 E5 F#5 G5 A5 B5:4 -:4 C6 B5 A5 G5 F#5 G5 A5 F#5 E5:6 -:2 E5:4 -:4","Em C Em B7 C Em Am Em",'s','r',"k--hs-kh")
S['boss']=(4,"E5 E5 D#5 E5 G5 E5 D#5 E5 F5 F5 E5 F5 G#5 F5 E5 F5 E5 E5 D#5 E5 A5 G5 F#5 D#5 E5 B5 A#5 B5 E5:4 -:4 A5 A5 G#5 A5 C6 A5 G#5 A5 B5 B5 A5 B5 D6 B5 A5 G5 F#5 G5 A5 F#5 B5 A5 G5 F#5 E5:4 B4:4 E5:4 -:4","Em F Em Em Am G B7 Em",'s','r',"khshkksh")
S['clear']=(5,"C5 E5 G5 C6 E6:4 D6 B5 C6:8 -:8","C C",'s','w',"kksskssk")
S['over']=(9,"C5:4 B4:4 A#4:4 A4:4 G#4:8 G4:8","C G",'l','l',"k-------")
S['end']=(8,"G5:4 E5:4 C5:4 E5:4 A5:8 G5:8 F5:4 A5:4 C6:4 A5:4 G5:12 -:4 F5:4 G5:4 A5:4 B5:4 C6:8 E5:8 D5:4 E5:4 F5:4 D5:4 C5:12 -:4","C F F C F C G C",'a','l',"k-h-s-h-")
S['harbor']=(6,"C5 F5 A5 F5 C6:4 A5:4 A#5 A5 G5 F5 D5:4 -:4 E5 G5 C6 G5 A#5:4 G5:4 A5 G5 F5 E5 F5:4 -:4 D5 F5 A#5 F5 D6:4 A#5:4 C6 A5 F5 A5 C6:4 -:4 A#5 A5 G5 E5 C5 D5 E5 G5 F5:4 A5:4 F5:4 -:4","F A# C F A# F C F",'s','w',"k-hhs-kh")
S['map']=(7,"E5 - G5 - C6:4 B5 A5 G5 - D5 - G5:4 -:4 A5 - C6 - E6:4 D6 C6 A5:4 F5:4 G5:4 -:4","C G Am F",'a','w',"k-h-s-h-")
S['snow']=(6,"G5:4 E5 F5 G5:4 C6:4 A5:4 F5 G5 A5:4 C6:4 G5:4 E5 F5 G5 E5 C5 E5 D5:8 -:8 C6:4 B5 A5 E5:4 A5:4 A5:4 G5 F5 C5:4 F5:4 G5 A5 B5 D6 B5:4 G5:4 C6:12 -:4","C F C G Am F G7 C",'a','w',"h-h-h-hh")
ORDER=['title','house','garden','roof','harbor','cellar','snow','boss','clear','over','end','map']
def songs():
    R=[]
    for n in ORDER:
        t,m,c,h,b,d=S[n]; M=mel(m); L=sum(l for _,l in M); bars=len(c.split()); 
        assert L==bars*16,(n,L,bars*16)
        R.append((t,n in('clear','over'),[M,arp(c,h),bass(c,b),drum(bars,d)]))
        for ch in R[-1][2]: assert sum(l for _,l in ch)==L,(n,sum(l for _,l in ch),L)
    return R
if __name__=='__main__': songs()
