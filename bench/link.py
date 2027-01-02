"""Join a movie with the movies it borrows clips from, so a plain player can show it."""
import sys;sys.path[:0]=['/work/core/hl','/work/core/s1']
from movie import *
import struct
def imports(ts):
    r=[]
    for t,v,_ in ts:
        if t in(57,71):r.append(v[:v.index(b'\0')].decode())
    return r
def read(ts):
    """the script blocks that the game reads: a second one of the same name in a movie is skipped there (menus/blocknames.py)"""
    seen=set();r=[]
    for x in ts:
        if x[0]==82:
            n=x[1][4:x[1].index(b'\0',4)]
            if n and n in seen:print('  the game skips a script block named',n.decode());continue
            seen.add(n)
        r.append(x)
    return r
def symbols_(ts):
    r=[]
    for t,v,_ in ts:
        if t==76:
            i=2
            for _ in range(u16(v)):e=v.index(b'\0',i+2);r.append((u16(v,i),v[i+2:e].decode()));i=e+1
    return r
def place3(v,mp,cls):
    """class name to number, and numbers shifted; keeps everything else"""
    f,f2=v[0],v[1];i=4;name=None
    if f2&8 or(f2&16 and f&2):e=v.index(b'\0',i);name=v[i:e].decode();i=e+1
    if f&2:c=w16(mp(u16(v,i)));i+=2
    elif name is not None and name in cls:c=w16(cls[name]);f|=2
    elif name is not None:return None
    else:c=b''
    return bytes([f,f2&~8])+v[2:4]+c+v[i:]
def move(ts,off,cls):
    mp=(lambda i:off.get(i,65535) if i else 0);out=[];classed={i for i,_s in symbols_(ts)}
    def pl(seq):
        q=[]
        for a,v,h in seq:
            if a==26 and v[0]&2:v=v[:3]+w16(mp(u16(v,3)))+v[5:]
            elif a==70:
                v=place3(v,mp,cls)
                if v is None:continue
            elif a==5:v=w16(mp(u16(v)))+v[2:]
            else:q.append(h+v);continue
            q.append(tag(a,v))
        return b''.join(q)
    for t,v,h in ts:
        if t in(2,22,32,83):
            b=bytearray(v)
            for a,j,e,c in shape(t,v)[1]:
                if a in(0x40,0x41,0x42,0x43) and u16(v,j+1)!=65535:b[j+1:j+3]=w16(mp(u16(v,j+1)))
            b[0:2]=w16(mp(u16(v)));out.append((t,bytes(b)))
        elif t==39:
            q=pl(tags(v,4))
            if u16(v) in classed and b'unselected\0' not in v:q=tag(43,b'selected\0')+tag(43,b'unselected\0')+q      # the game ignores a missing label, Ruffle does not
            out.append((t,w16(mp(u16(v)))+v[2:4]+q))
        elif t in(46,84,6,20,21,35,36,90,48,75,11,33,78,73,74,88,10,13,62):out.append((t,w16(mp(u16(v)))+v[2:]))
        elif t==37:
            _r,i=rect(v,2);f1,f2=v[i],v[i+1];b=bytearray(v)
            if f1&1:b[i+2:i+4]=w16(mp(u16(v,i+2)))
            b[0:2]=w16(mp(u16(v)));out.append((t,bytes(b)))
        elif t in(26,70,5):out.append((t,pl([(t,v,h)])))
        else:out.append((t,None))
    return out
def join(load,entry,skip=('fonts_en.swf','invmenufix.swf','hudmenufix.swf'),first=False):
    """load(name) -> uncompressed movie bytes; returns one movie"""
    main=load(entry);order=[];seen={entry.lower()}
    def walk(n):
        for u in imports(unpack(load(n))[1]):
            k=u.lower()
            if k in seen or k in skip:continue
            b=load(k)
            if b is None:print('  not found:',u);continue
            seen.add(k);walk(k);order.append(k)
    walk(entry);hd,ts=unpack(main);ts=read(ts);DEF=(2,22,32,83,39,46,84,6,20,21,35,36,90,48,75,37);n=[1];cls={};parts=[]
    def number(q):
        d={}
        for t,v,_ in q:
            if t in DEF and u16(v) not in d:d[u16(v)]=n[0];n[0]+=1
        return d
    m0=number(ts)
    for i,s in symbols_(ts):cls.setdefault(s,m0.get(i,0))
    for k in order:
        q=read(unpack(load(k))[1]);o=number(q);parts.append((k,q,o))
        for i,s in symbols_(q):
            if i in o:cls.setdefault(s,o[i])
    assert n[0]<65000
    pre=[];abc=[];sym=[]
    def emit(q,o):
        L=[]
        for (t,v,h),(t2,n) in zip(q,move(q,o,cls)):
            if t in(26,70,5):L.append((t,n))                      # already a finished tag
            elif n is not None:L.append((t,tag(t,n)))
            else:L.append((t,h+v))
        return L
    for k,q,o in parts:
        for (t,v,h),(_t,x) in zip(q,emit(q,o)):
            if t in(2,22,32,83,39,46,84,6,20,21,35,36,90,48,75,37,78,73,74,88):pre.append(x)
            elif t==82:abc.append((82,v,k))
        sym+=[(o[i],s) for i,s in symbols_(q) if i in o]
    out=[];done=False;have={s for _,s in symbols_(ts)}
    for (t,v,h),(_t,x) in zip(ts,emit(ts,m0)):
        if t in(57,71):continue
        if t in(2,22,32,83,39,46,84,6,20,21,35,36,90) and not done:out+=pre;done=True
        if t==82:
            q=abc+[(82,v,'')];pr=[''] if first is True else list(first or ());q=sorted(q,key=lambda z:pr.index(z[2]) if z[2] in pr else len(pr)) if pr else q
            out+=q;abc=[];continue
        if t==76:
            L=[(m0.get(i,0),s) for i,s in symbols_(ts)]+sym;q=w16(len(L))+b''.join(w16(i)+s.encode()+b'\0' for i,s in L);out.append(tag(76,q));continue
        out.append(x)
    import reorder as RO;seen=set()
    for i,x in enumerate(out):
        if isinstance(x,tuple):out[i]=tag(82,RO.dedupe(x[1],seen))
    d=(hd[8:] if hd[:3] in(b'FWS',b'CWS') else hd)+b''.join(out);return b'FWS'+main[3:4]+struct.pack('<I',len(d)+8)+d,order
