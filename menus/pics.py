"""Pictures under a mask, and whether anything tints them"""
import sys,os,collections; sys.path[:0]=['/work/hl','/work/core/s1']
from swfdraw import Movie
from movie import *
PIC=(0x40,0x41,0x42,0x43)
def picshapes(M):
    r={}
    for k,(t,b) in M.db.items():
        if t in(2,22,32,83):
            try:box,fs,_=shape(t,b)
            except Exception:continue
            p=[u16(b,j+1) for a,j,e,c in fs if a in PIC and u16(b,j+1)!=65535]
            if p:r[k]=(p,[a for a,*_ in fs],[round(x/20,1) for x in box],t)
    return r
def ident(c):return c is None or(tuple(c[0])==(256,)*4 and tuple(c[1])==(0,)*4)
def walk(M):
    """per sprite: placements as (frame, depth, char, name, cxforms seen, under static mask)"""
    out={}
    for k,(t,b) in M.db.items():
        if t!=39:continue
        fr=1;cur={};rows=[];masks={}
        for a,v,_ in tags(b,4):
            if a==1:fr+=1
            elif a in(26,70):
                q=obj(a,v);d=q[2]
                if q[0] is not None:
                    cur[d]=dict(char=q[0],name=q[1] or (cur.get(d,{}).get('name') if v[0]&1 else None),cx=[q[4]],masked=False,depth=d,fr=fr);rows.append(cur[d])
                    if v[0]&64:
                        i=None;masks[d]=clipd(a,v);cur[d]['mask']=masks[d]
                    else:masks.pop(d,None)
                elif d in cur and q[4] is not None:cur[d]['cx'].append(q[4])
                if any(m<d<=e for m,e in masks.items()) and d in cur:cur[d]['masked']=True
                if d in masks:
                    for e,c in cur.items():
                        if d<e<=masks[d]:c['masked']=True
            elif a in(5,28):
                d=u16(v,2) if a==5 else u16(v);cur.pop(d,None);masks.pop(d,None)
        out[k]=rows
    return out
def clipd(a,v):
    r=obj(a,v);i=r[7]                                                      # end of colour transform
    f=v[0]
    if f&16:i+=2
    if f&32:i=v.index(b'\0',i)+1
    return u16(v,i)
def scan(p):
    M=Movie(p);P=picshapes(M);W=walk(M);par=collections.defaultdict(list)
    for k,rows in W.items():
        for r in rows:par[r['char']].append((k,r))
    res=[]
    def up(ch,tint,mask,path,seen):
        L=par.get(ch,[])
        if not L:res.append((path,tint,mask));return
        for k,r in L:
            if k in seen:continue
            up(k,tint or all(not ident(c) for c in r['cx']),mask or r['masked'],path+[(k,r['name'],r['depth'])],seen|{k})
    out=[]
    for s,(ids,fl,box,t) in P.items():
        res.clear();up(s,False,False,[],{s})
        out.append((s,ids,fl,box,list(res)))
    return M,out
if __name__=='__main__':
    D=sys.argv[1];n=0;mix=0
    for f in sorted(os.listdir(D)):
        if not f.endswith(('.swf','.gfx')):continue
        M,out=scan(D+f)
        for s,ids,fl,box,res in out:
            if len(set(fl))>1 or len(fl)>1:mix+=1;print('MIXED',f,s,[hex(x) for x in fl],box)
            bad=[r for r in res if r[2] and not r[1]]
            if bad:
                n+=1;print('MASKED untinted',f,'shape',s,'pic',ids,box,'|',len(bad),'/'.join('%s'%(x[1] or x[0]) for x in bad[0][0]))
    print(n,'masked untinted pictures',mix,'mixed fills')
