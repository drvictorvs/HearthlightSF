"""Checks minimal.py's files against the painted ones: python3 mincheck.py PAINTED MINIMALISTIC
Only shapes may differ (and the few sprites that minimal.py copies or edits). Names, classes, scripts, frames and the placements of every sprite stay, no picture is new, and
every new shape has plain colours only, which the game can draw in every mode."""
import sys;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
from swfdraw import *
def place(M,b):return [(a,obj(a,v)[1:]) if a in(26,70) else (a,v if a in(43,28,5) else 0) for a,v,_ in tags(b,4) if a in(1,5,26,28,43,70)]
def check(p,q):
    A,B=Movie(p),Movie(q);assert A.sy==B.sy and A.cls==B.cls,'classes'
    name=lambda M:sorted(str(obj(a,v)[1]) for t,b in M.db.values() if t==39 for a,v,_ in tags(b,4) if a in(26,70) and obj(a,v)[1])
    la,lb=name(A),name(B);lost=[x for x in set(la) if la.count(x)>lb.count(x)];assert not lost,('lost names',lost)
    code=lambda M:[b for t,b,_ in M.ts if t in(82,59,12,72)] if hasattr(M,'ts') else []
    assert code(A)==code(B),'scripts';edited=[];new=grown=0
    for k,(t,b) in B.db.items():
        o=A.db.get(k)
        if t==39 and o and o[1]!=b:
            edited.append(k);a1=sum(a==1 for a,_v,_h in tags(o[1],4));assert a1==sum(a==1 for a,_v,_h in tags(b,4)),('frames',k)
        if t in(2,22,32,83) and (not o or o[1]!=b):
            fs=shape(t,b)[1];assert all(f[0]==0 for f in fs),('a fill that is not plain',k,[f[0] for f in fs]);new+=1
            if o:
                x,y=rect(o[1],2)[0],rect(b,2)[0];assert y[0]<=x[0]and y[1]>=x[1]and y[2]<=x[2]and y[3]>=x[3]and max(abs(i-j) for i,j in zip(x,y))<=800,('box',k,x,y);grown+=x!=y      # a case takes the place of its separate foot
        if t in(20,21,35,36,90,1001,1009) :assert o and o[1]==b,('picture',k)
    gone=[k for k,(t,b) in A.db.items() if k not in B.db and t not in(20,21,35,36,90,1001,1009)];assert not gone,('gone',gone)
    return dict(shapes=new,larger=grown,sprites=edited)
if __name__=='__main__':print(*check(*sys.argv[1:3]))
