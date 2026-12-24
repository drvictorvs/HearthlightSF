"""every placement of a panel picture with the size it really reaches: own timeline's largest, and the names scripts can reach it by"""
import sys,os,json,collections; sys.path[:0]=['/work/core','/work/hl','/work/core/s1']
import pics
from movie import *
def timeline(M):
    """sprite -> list of dict(char,name,depth,ms) ; the root is sprite 0"""
    R={}
    def one(body):
        cur={};rows=[]
        for a,v,_ in tags(body,0):
            if a in(26,70):
                o=obj(a,v)
                if o[0] is not None:
                    keep=cur.get(o[2]) if v[0]&1 else None
                    m=o[3] or(keep['ms'][-1] if keep else None) or(1,1,0,0,0,0);cur[o[2]]=dict(char=o[0],name=o[1] or(keep['name'] if keep else None),depth=o[2],ms=[m]);rows.append(cur[o[2]])
                elif o[2] in cur and o[3]:cur[o[2]]['ms'].append(o[3])
            elif a in(5,28):cur.pop(u16(v,2) if a==5 else u16(v),None)
        return rows
    for k,(t,b) in M.db.items():
        if t==39:R[k]=one(b[4:])
    R[0]=one(b''.join(h+b for t,b,h in M.ts if t in(26,70,5,28)))
    return R
gx=lambda m:(m[0]**2+m[2]**2)**.5
gy=lambda m:(m[1]**2+m[3]**2)**.5
def big(ms):return max(gx(m) for m in ms),max(gy(m) for m in ms)
FAMS={e:json.load(open(f'/work/core/fam_{e}.json')) for e in('core','full') if os.path.exists(f'/work/core/fam_{e}.json')}
def fam(ed,f,s):
    q=FAMS[ed].get(f,{}).get(str(s));return q[0] if q else None
def look(D,f,ed):
    """rows: shape, pic size, unit placement (who places it, name), size reached"""
    from lowids import ALL,bitmaps
    M=pics.Movie(D+f);P=pics.picshapes(M);B=bitmaps(open(D+f,'rb').read());sz={u16(b):(u16(b,3),u16(b,5)) for t,b,_ in M.ts if t in(20,36)};T=timeline(M);inv=collections.defaultdict(list)
    for k,v in M.cls.items():inv[v].append(k) if isinstance(v,int) else inv[k].append(v)
    par=collections.defaultdict(list)
    for k,rows in T.items():
        for r in rows:par[r['char']].append((k,r))
    memo={}
    def upscale(k,d=0,seen=()):
        if k==0 or d>9 or k in seen:return 1,1
        if k in memo:return memo[k]
        L=par.get(k,[]);best=(1,1)
        if L:
            c=[]
            for q,r in L:
                ux,uy=upscale(q,d+1,seen+(k,));bx,by=big(r['ms']);c.append((ux*bx,uy*by))
            best=max(c,key=lambda z:z[0]*z[1])
        memo[k]=best;return best
    out=[]
    for s,(ids,fl,box,t) in P.items():
        if len(ids)!=1 or len(fl)!=1 or ids[0] not in sz or B.get(ids[0]) in ALL:continue
        a,j,e,c=[x for x in shape(t,M.db[s][1])[1] if x[0]>=64][0];(sx,sy,*_r),_m=matrix(M.db[s][1],j+3);pw,ph=sz[ids[0]];art=(pw*abs(sx)/20,ph*abs(sy)/20)
        W,H=box[1]-box[0],box[3]-box[2]
        units=[]
        for q,r in par.get(s,[]):
            wrap=q!=0 and len({x['char'] for x in T[q]})==1 and len(T[q])==1 and not inv.get(q) and par.get(q)
            if wrap:
                bx,by=big(r['ms'])
                for q2,r2 in par[q]:units.append((q2,r2,q,bx,by))
            else:units.append((q,r,None,1,1))
        if not units:units=[(None,None,None,1,1)]
        for q,r,w,bx,by in units:
            rx,ry=big(r['ms']) if r else(1,1);ux,uy=upscale(q) if q else(1,1);W2,H2=W*rx*bx*ux,H*ry*by*uy
            out.append(dict(f=f,shape=s,pic=ids[0],px=(pw,ph),box=(round(W,1),round(H,1)),art=(round(art[0],1),round(art[1],1)),fam=fam(ed,f,s),wrap=w,inside=q,incls=(inv.get(q) or [None])[0] if q is not None else None,name=r['name'] if r else None,depth=r['depth'] if r else None,frames=len(r['ms']) if r else 0,size=(round(W2,1),round(H2,1)),scale=(round(W2/W,3),round(H2/H,3))))
    return out
