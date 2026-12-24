import sys;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
import rack
from movie import *
M=rack.Mov('/work/bench/van/skillpatches.swf');n=0
for k,x in M.db.items():
    if x[0]==39 and b'SkillLabel_mc\0' in x[1]:
        have={b[:b.index(b'\0')] for a,b,_ in tags(x[1],4) if a==43};x[1]=x[1][:4]+b''.join(tag(43,b'Rank%d\0'%i) for i in range(1,6) if b'Rank%d'%i not in have)+x[1][4:];x[2]=None;n+=1;print(k,have)
open('/work/bench/skillpatches_fix.swf','wb').write(M.out());print(n)
