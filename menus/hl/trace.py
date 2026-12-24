from filt import *
from swfdraw import Movie
import os,collections
def parents(M):
    P={}
    for k,(t,b) in M.db.items():
        if t==39:
            for a,v,_ in tags(b,4):
                if a in(26,70):
                    r,n,d,m,c,mask,*_=obj(a,v)
                    if r is not None:P.setdefault(r,[]).append((k,n,d,c))
    return P
def has_text(M,k,d=0):
    if k not in M.db:return []
    t,b=M.db[k]
    if t==37:return [k]
    if t!=39 or d>5:return []
    o=[]
    for r in {obj(a,v)[0] for a,v,_ in tags(b,4) if a in(26,70)}-{None}:o+=has_text(M,r,d+1)
    return o
def sites(M):
    """one line per (clip, child) that carries a hard shadow over text"""
    P=parents(M);inv={k:n for n,k in M.cls.items()};out=[]
    for k,(t,b) in M.db.items():
        if t!=39:continue
        dep={};seen={}
        for a,v,_ in tags(b,4):
            if a in(26,70):
                r,n,d,m,c,*_=obj(a,v)
                if r is not None:dep[d]=(r,n)
                if a==70 and v[1]&1:
                    for q in filters(v)[2]:
                        if q[0]==0 and d in dep:
                            r2,n2=dep[d];s=show(*q)
                            if 'blur 0.0' in s:seen.setdefault((d,r2,n2),collections.Counter())[s[7:]]+=1
        for (d,r2,n2),C in seen.items():
            tx=has_text(M,r2)
            if tx:out.append((k,inv.get(k),d,r2,n2,tx,C))
    return out,P,inv
def chain(P,inv,x,n=6):
    o=[]
    for _ in range(n):
        if x not in P:break
        y=P[x][0];o.append((y[1] or '-',inv.get(y[0],y[0]),y[3] if y[3] and (any(y[3][1][:3]) or y[3][0][:3]!=(256,)*3) else ''));x=y[0]
    return o
def shadowed(M):
    """clips whose text carries a hard shadow: {sprite id}, plus the depths that show them, with every tint over time"""
    S,P,inv=sites(M);hot={}
    for k,c,d,r,nm,tx,C in S:hot.setdefault(k,set()).add((d,nm))
    res=[];seen=set();todo=[(k,0) for k in hot]
    for k in hot:
        for d,nm in hot[k]:res.append((k,d,nm,0))
    while todo:
        k,l=todo.pop()
        if (k) in seen or l>5:continue
        seen.add(k)
        for u,n,d,c in P.get(k,[]):
            if (u,d,n,l+1) not in res:res.append((u,d,n,l+1))
            todo.append((u,l+1))
    out=[]
    for k,d,nm,l in res:
        fr=1;L=[];lab='';on=False
        for a,v,_ in tags(M.db[k][1],4):
            if a==43:lab=name(v,0)[0]
            if a==1:fr+=1
            if a in(26,70):
                r,n,dd,m,c,*_=obj(a,v)
                if dd==d:
                    if r is not None:on=True
                    L.append((fr,lab,c))
        out.append((k,d,nm,l,L))
    return out,P,inv,S
