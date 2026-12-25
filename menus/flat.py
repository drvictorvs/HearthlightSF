"""What the menus still draw as plain blocks of colour: python3 flat.py dir|files [--out file.json] [--min units2]
Every clip is followed through its states; a solid or gradient fill counts with the colour and size it has on screen. The result is a list to look through, not a list of faults."""
import sys,os,json,colorsys;sys.path[:0]=['/work/core/hl','/work/core','/work/core/s1','/work/core/font']
from movie import *
import swfdraw as SD,touching as T
def area(edges):
    s=0
    for (a,c,b) in edges:
        if c is None:s+=a[0]*b[1]-b[0]*a[1]
        else:s+=(a[0]*c[1]-c[0]*a[1]+c[0]*b[1]-b[0]*c[1])*2/3+(a[0]*b[1]-b[0]*a[1])/3
    return abs(s)/800
_m={}
def fills(M,k):
    """[(colour, box, area)] of a shape's solid fills"""
    if k not in _m:
        F,L,P,Q=M.shape(k);o=[]
        for i,e in P.items():
            f=F[i-1]
            if f[0]=='b':continue
            c=f[1] if f[0]=='c' else ('grad',)+max(f[3],key=lambda s:s[1][3])[1];x=[p[0] for q in e for p in(q[0],q[2])];y=[p[1] for q in e for p in(q[0],q[2])];o.append((c,(min(x)/20,max(x)/20,min(y)/20,max(y)/20),area(e)))
        _m[k]=o
    return _m[k]
def walk(M,k,frame,m=(1,1,0,0,0,0),c=SD.ID,d=0,path=()):
    if d>8:return
    for dep,(r,n,mm,cc,mask) in sorted(T.shown(M.db[k][1],frame).items()):
        if r not in M.db or mask:continue
        t=M.db[r][0];q=T.mul(m,mm);e=SD.mulc(c,cc)
        if t in(2,22,32,83):yield r,q,e,path+((n or '#%d'%r),)
        elif t==39:yield from walk(M,r,T.states(M.db[r][1])[0][1],q,e,d+1,path+((n or '#%d'%r),))
def scan(p,least=350):
    _m.clear();M=SD.Movie(p);inv={v:k for k,v in M.cls.items()};M.db[0]=(39,b'\0\0\1\0'+b''.join(h+v for t,v,h in M.ts if t in(1,4,5,26,28,43,70)));R={}
    for k,(t,b) in list(M.db.items()):
        if t!=39:continue
        for lab,fr in T.states(b)[:40]:
            for r,m,e,pa in walk(M,k,fr):
                for c,bx,ar in fills(M,r):
                    g=c[0]=='grad';col=SD.cx(c[1:] if g else c,e);s=abs(m[0]*m[1]-m[2]*m[3]);A=ar*s;a=col[3]/255
                    if A*a<least or a<.04:continue
                    w,h=(bx[1]-bx[0])*(m[0]**2+m[2]**2)**.5,(bx[3]-bx[2])*(m[1]**2+m[3]**2)**.5;key=(r,tuple(int(v)//6 for v in col[:3]),round(a,1));v=dict(shape=r,rgb='%02x%02x%02x'%tuple(int(q) for q in col[:3]),a=round(a,2),w=round(w),h=round(h),area=round(A),full=round(A/max(w*h,1),2),at=inv.get(k,k),k=k,frame=fr,label=lab,path='/'.join(pa),grad=g)
                    if key not in R or len(pa)>R[key]['n'] or (len(pa)==R[key]['n'] and A>R[key]['area']):R[key]=dict(v,n=len(pa))
    return list(R.values())
if __name__=='__main__':
    a=sys.argv[1:];g=lambda n,d:(a.pop(a.index(n)+1),a.remove(n))[0] if n in a else d;out=g('--out',None);least=float(g('--min',350));res={}
    for d in a:
        for f in(sorted(os.listdir(d)) if os.path.isdir(d) else [os.path.basename(d)]):
            p=os.path.join(d,f) if os.path.isdir(d) else d
            if f.endswith(('.swf','.gfx')) and not f.startswith('fonts'):res[p]=scan(p,least);print(f,len(res[p]),flush=True)
    if out:json.dump(res,open(out,'w'),indent=0)
