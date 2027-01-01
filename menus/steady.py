"""One clip for life: python3 steady.py ORIGINALS THEMED [all] (two folders, in place), or  python3 steady.py ORIGINAL THEMED OUT [all] for one movie
A menu's own clip often keeps one child through all its states and only colours it. dress.py gives a state a picture of its own by putting another character
there, and to the game that is a new child: whatever a script did to the old one (hid it, gave it a height, listens to it) is lost, and for a moment the
child's name leads nowhere. StarUI hides the game's row plates when a row is made, so they came back, twice as high as its rows; and its list of
buildings stopped after the first one, because the row's border was gone when the script asked for its width.
Here every such place gets its one child back. It shows the brightest of its pictures, and the other states are that picture seen in another colour.
Without 'all' only children with a name are treated (the game's own scripts reach no others); with it every one, for movies with somebody else's scripts."""
import sys,os;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import numpy as np,cairocffi as cairo
import swfdraw as SD,dress as D,resize as RS
from rack import Mov,SAFE
from resize import prune
from movie import *
from tools22 import mat
SKIP=('ExecuteButtonBackground_mc',)                                                           # the sweep of a held key is drawn picture by picture, and its scripts leave it alone
PLAIN=('CreateButton',)                                                                       # a press button whose own plate no script touches: it keeps its gold leaf when pressed
def births(b):
    """{depth: [frame]}: when a new child appears at a depth"""
    fr=1;at={};O={}
    for a,v,_ in tags(b,4):
        if a in(26,70):
            o=obj(a,v)
            if o[0] is not None or not v[0]&1 and a==70:
                if v[0]&1 and at.get(o[2])==o[0]:continue
                O.setdefault(o[2],[]).append(fr);at[o[2]]=o[0]
        elif a==28:at.pop(u16(v),None)
        elif a==5:at.pop(u16(v,2),None)
        elif a==1:fr+=1
    return O
def names(b):
    N={}
    for a,v,_ in tags(b,4):
        if a in(26,70):
            o=obj(a,v)
            if o[1]:N[o[2]]=o[1]
    return N
def kids(M,k):
    R={};fr=1
    for t,v,_ in tags(M.db[k][1],4):
        if t in(26,70):
            o=obj(t,v)
            if o[0] is not None:R.setdefault(o[2],[]).append((fr,o[0]))
        elif t==1:fr+=1
    return R
bare=lambda c:c.split('.')[-1]
def match(A,B):
    """the clips of two movies that stand for each other: by class, then place by place"""
    P=[];seen=set();st=[(bare(c),A.cls[c],B.cls[c]) for c in sorted(A.cls) if c in B.cls]
    while st:
        c,a,b=st.pop()
        if (a,b) in seen or A.db.get(a,[0])[0]!=39 or B.db.get(b,[0])[0]!=39:continue
        seen.add((a,b));P.append((c,a,b));ka,kb=kids(A,a),kids(B,b)
        for d,L in ka.items():
            for f,x in L:st+=[(c+'/%d'%d,x,y) for g,y in kb.get(d,[]) if g==f]
    return P
def faults(A,B,every=False):
    """[(clip's name, clip, depth, child's name, frames that bring a new child, frames that did so before)]"""
    R=[];seen=set();name={k:bare(c) for c,k in B.cls.items()}
    for c,a,b in match(A,B):
        x,y=births(A.db[a][1]),births(B.db[b][1]);n=names(A.db[a][1])
        for d in y:
            extra=[f for f in y[d] if f not in x.get(d,[])]
            if extra and x.get(d) and (every or n.get(d)) and n.get(d) not in SKIP and (n.get(d) or name.get(b,'') not in PLAIN) and (b,d) not in seen:seen.add((b,d));R.append((c,b,d,n.get(d,''),y[d],x[d]))
    return R
class Mean:
    """mean colour and cover of a character, as drawn"""
    def __init__(s,V):s.V=V;s.m={}
    def box(s,k,d=0):
        x=s.V.db.get(k)
        if not x or d>8:return None
        if x[0] in(2,22,32,83):return [v/20 for v in shape(x[0],x[1])[0]]
        if x[0]!=39:return None
        B=[]
        for a,v,_ in tags(x[1],4):
            if a==1:break
            if a in(26,70):
                o=obj(a,v);b=o[0] is not None and s.box(o[0],d+1);m=o[3] or(1,1,0,0,0,0)
                if b:P=[(m[0]*p+m[3]*q+m[4],m[2]*p+m[1]*q+m[5]) for p in b[:2] for q in b[2:]];B.append((min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P)))
        return [min(b[0] for b in B),max(b[1] for b in B),min(b[2] for b in B),max(b[3] for b in B)] if B else None
    def draw(s,g,k,cx,d=0):
        x=s.V.db.get(k)
        if not x or d>8:return
        if x[0] in(2,22,32,83):SD.draw(s.V,g,k,cx);return
        if x[0]!=39:return
        for a,v,_ in tags(x[1],4):
            if a==1:break
            if a in(26,70):
                o=obj(a,v)
                if o[0] is None or o[5]:continue
                m=o[3] or(1,1,0,0,0,0);g.save();g.transform(cairo.Matrix(m[0],m[2],m[3],m[1],m[4],m[5]));s.draw(g,o[0],SD.mulc(cx,o[4] or SD.ID),d+1);g.restore()
    def __call__(s,k):
        if k not in s.m:
            b=s.box(k)
            if not b:s.m[k]=None;return None
            w,h=max(b[1]-b[0],.1),max(b[3]-b[2],.1);W,H=min(200,max(8,int(w))),min(120,max(8,int(h)));sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);g=cairo.Context(sf);g.scale(W/w,H/h);g.translate(-b[0],-b[2]);s.draw(g,k,SD.ID)
            a=np.ndarray((H,W,4),np.uint8,sf.get_data()).astype(np.float64);al=a[...,3].sum();s.m[k]=(a[...,2::-1].reshape(-1,3).sum(0)*255/max(al,1),al/255/W/H,any(True for _ in pictures(s.V,k)))
        return s.m[k]
def pictures(V,k,d=0):
    x=V.db.get(k)
    if not x or d>8:return
    if x[0] in(2,22,32,83):yield from(f[1] for f in V.shape(k)[0] if f[0]=='b')
    elif x[0]==39:
        for a,v,_ in tags(x[1],4):
            if a in(26,70) and obj(a,v)[0] is not None:yield from pictures(V,obj(a,v)[0],d+1)
def through(c,cx):return np.array([min(255,max(0,c[i]*cx[0][i]/256+cx[1][i])) for i in range(3)])
def move(a,v,base,cx,first):
    """the placement with the one child, or with none if the child is there already"""
    if not first:
        if a==26:v=bytes([v[0]&~2|1])+v[1:3]+(v[5:] if v[0]&2 else v[3:])
        else:
            i=4
            if v[1]&8 or(v[1]&16 and v[0]&2):e=v.index(b'\0',i);v=bytes([v[0],v[1]&~24])+v[2:4]+v[e+1:]
            if v[0]&2:v=v[:i]+v[i+2:]
            v=bytes([v[0]&~2|1])+v[1:]
        return D.edit(a,v,None,cx) if cx else v
    return D.edit(a,v,base,cx)
def steady(pa,pb,out,every=False,log=None):
    A,V=SD.Movie(pa),SD.Movie(pb);M=Mov(pb);mean=Mean(V);n=0;F=faults(A,V,every)
    for c,k,d,name,new,old in F:
        T=tags(M.db[k][1],4);cur=None;cx=SD.ID;Y=[]
        T=list(T)
        for a,v,_ in T:
            if a in(26,70) and obj(a,v)[2]==d and obj(a,v)[0] is not None and obj(a,v)[0] not in Y:Y.append(obj(a,v)[0])
        S={y:mean(y) for y in Y}
        if any(q is None for q in S.values()):
            if log is not None:log.append(('left',c,d,name,'cannot be drawn'))
            continue
        lum=lambda q:q[0]@[.3,.59,.11];pic=[y for y in Y if S[y][2]] or Y;base=max(pic,key=lambda y:lum(S[y]));B=S[base]
        def same(y,x):
            """this child in this colour, shown with the one child"""
            if y==base:return x
            to=through(S[y][0],x);al=(x[0][3]/256+0)*min(1.,S[y][1]/max(B[1],.01));m=[int(round(min(256,256*to[i]/max(B[0][i],1)))) for i in range(3)];add=[int(round(max(0,min(255,to[i]-B[0][i])))) for i in range(3)]
            return ((*m,int(round(min(256,256*al)))),(*add,x[1][3]))
        body=[M.db[k][1][:4]];fr=1;alive=False
        for i,(a,v,h) in enumerate(T):
            if a==1:fr+=1
            if a in(26,70) and obj(a,v)[2]==d:
                o=obj(a,v);swap=o[0] is not None and o[0]!=cur;first=o[0] is not None and not(alive and fr not in old) and not(v[0]&1 and alive and o[0]==cur)
                if not v[0]&1:cx=SD.ID
                if o[0] is not None:cur=o[0]
                if o[4] is not None:cx=o[4]
                if cur is not None:
                    x=same(cur,cx) if swap or o[4] is not None or first else None
                    if x is not None and x==SD.ID:x=SAFE
                    if o[0] is None:v=D.edit(a,v,None,x) if x else v
                    else:v=move(a,v,base,x,first)
                    alive=True
                body.append(tag(a,v));continue
            if a==28 and u16(v)==d or a==5 and u16(v,2)==d:
                nxt=[f for f in new if f>=fr]
                if nxt and nxt[0]==fr and fr not in old and alive:continue                # taken away only to bring another picture
                alive=False;cur=None
            body.append(h+v)
        x=M.db[k];x[1]=b''.join(body);x[2]=None;n+=1
        if log is not None:log.append(('steady',c,d,name,len(Y),'pictures ->',base))
    if n or pb!=out:open(out,'wb').write(prune(M.out()) if n else open(pb,'rb').read())
    return n
def named(M,k):
    """{name: [characters]} of a clip's own named children"""
    x=M.db.get(k);R={}
    if not x or x[0]!=39:return R
    for t,v,_ in tags(x[1],4):
        if t in(26,70):
            o=obj(t,v)
            if o[0] is not None and o[1]:R.setdefault(o[1],[]).append(o[0])
    return R
def lost(A,B):
    """[(path, original child, clip in B, its name in B, themed child, names its scripts can no longer find)]: a picture put in a clip's place has none of the clip's own
    children, and a script that reaches for one stops there (the game sets BG_mc.Base_mc.height for a line of persuasion: without it the list stays empty)"""
    R=[];seen=set();st=[(bare(c),A.cls[c],B.cls[c]) for c in sorted(A.cls) if c in B.cls]
    while st:
        c,a,b=st.pop()
        if (a,b) in seen:continue
        seen.add((a,b));ka,kb=named(A,a),named(B,b)
        for n,L in ka.items():
            if n not in kb:continue
            want=set(named(A,L[0]))
            for y in kb[n]:
                miss=sorted(want-set(named(B,y)))
                if miss:R.append((c+'/'+n,L[0],b,n,y,miss))
            st.append((c+'/'+n,L[0],kb[n][0]))
    return R
def keep(pa,pb,out):
    """a picture that took the place of a clip with one named child becomes that child: the clip's name leads to a holder, and the child's name to the picture"""
    A,V=SD.Movie(pa),SD.Movie(pb);F=lost(A,V);M=Mov(pb);n=0
    for c,a,b,name,y,miss in F:
        if len(miss)!=1 or named(V,y) or len(named(A,a))!=1:continue
        k=next(M.ids);M.before(b,tag(39,w16(k)+w16(1)+tag(26,bytes([2|4|32])+w16(1)+w16(y)+mat(1,1,0,0)+miss[0].encode()+b'\0')+tag(1,b'')+tag(0,b'')))
        def fn(fr,lab,t,v,full,o):
            if o and o[0]==y and o[1]==name:i=3 if t==26 else 4;assert t==26;return tag(t,v[:i]+w16(k)+v[i+2:])
        M.sprite(b,fn);n+=1
    if n or pb!=out:open(out,'wb').write(M.out() if n else open(pb,'rb').read())
    return n,lost(A,SD.Movie(out))
def folder(A,B,every=False):
    """every movie of a folder, in place"""
    O={f.lower():f for f in os.listdir(A)}
    for f in sorted(os.listdir(B)):
        if f.lower() in O and f.endswith(('.swf','.gfx')) and not f.startswith('fonts'):
            n=steady(A+'/'+O[f.lower()],B+'/'+f,B+'/'+f,every);left=faults(SD.Movie(A+'/'+O[f.lower()]),SD.Movie(B+'/'+f),every)
            m,gone=keep(A+'/'+O[f.lower()],B+'/'+f,B+'/'+f)
            if n or left or m or gone:print(f,n,'places,',m,'names kept',*(['STILL A NEW CHILD:',*left] if left else []),*(['A NAME LEADS NOWHERE:',*gone] if gone else []),flush=True)
if __name__=='__main__':
    a=[q for q in sys.argv[1:] if q!='all'];ev='all' in sys.argv
    if len(a)==2:folder(*a,ev)
    else:L=[];n=steady(*a,every=ev,log=L);print(*keep(a[0],a[2],a[2]));print(os.path.basename(a[1]),n,'places');[print('   ',*l) for l in L]
