"""Minimal lossless tag editor for the Starfield SWF and GFx movies."""
from pathlib import Path
import struct,zlib,collections,sys,math
u16=lambda b,i=0:struct.unpack_from('<H',b,i)[0]
u32=lambda b,i=0:struct.unpack_from('<I',b,i)[0]
w16=lambda v:struct.pack('<H',v)
w32=lambda v:struct.pack('<I',v)
class Bits:
    def __init__(self,b,i=0):self.b=b;self.p=i*8
    def get(self,n,s=False):
        p=self.p;self.p+=n
        if not n:return 0
        v=(int.from_bytes(self.b[p>>3:(self.p+7)>>3],'big')>>(-self.p%8))&((1<<n)-1)
        return v-(1<<n) if s and v>>(n-1) else v
    def pos(self):return (self.p+7)//8
    def group(self,k,m=5):
        n=self.get(m);return tuple(self.get(n,True) for _ in range(k))
def rect(b,i):
    r=Bits(b,i);return r.group(4),r.pos()
def matrix(b,i):
    r=Bits(b,i);sc=r.group(2) if r.get(1) else (65536,65536);rot=r.group(2) if r.get(1) else (0,0);tr=r.group(2)
    return tuple(round(a/65536,4) for a in sc+rot)+tuple(t/20 for t in tr),r.pos()
def xform(b,i):
    r=Bits(b,i);ad=r.get(1);mul=r.get(1);n=r.get(4)
    return (tuple(r.get(n,True) for _ in range(4)) if mul else (256,)*4,tuple(r.get(n,True) for _ in range(4)) if ad else (0,)*4),r.pos()
def name(b,i):
    j=b.index(b'\0',i);return b[i:j].decode('utf-8','replace'),j+1
def unpack(src):
    b=zlib.decompress(src[8:]) if src[:1]==b'C' else src[8:]
    assert len(b)+8==u32(src,4),(len(b),u32(src,4))
    stage,i=rect(b,0)
    return b[:i+4],list(tags(b,i+4))
def tags(b,i):
    while i<len(b):
        p=i;h=u16(b,i);i+=2;t=h>>6;n=h&63
        if n==63:n=u32(b,i);i+=4
        yield t,b[i:i+n],b[p:i]
        i+=n
        if not t:break
    assert i==len(b),(i,len(b))
def tag(t,b):
    return (w16(t<<6|len(b)) if len(b)<63 else w16(t<<6|63)+w32(len(b)))+b
def obj(t,b):
    a=b[0];q=b[1] if t!=26 else 0;i=2 if t!=26 else 1
    dep=u16(b,i);i+=2
    if q&8 or (q&16 and a&2):_,i=name(b,i)
    key=u16(b,i) if a&2 else None
    if a&2:i+=2
    mat=None;cx=None;nm=''
    if a&4:mat,i=matrix(b,i)
    start=i
    if a&8:cx,i=xform(b,i)
    end=i
    if a&16:i+=2
    if a&32:nm,i=name(b,i)
    return key,nm,dep,mat,cx,bool(a&64),start,end
def shape(t,b):
    box,i=rect(b,2)
    if t==83:_,i=rect(b,i);i+=1
    n=b[i];i+=1
    if n==255:n=u16(b,i);i+=2
    fills=[]
    for _ in range(n):
        j=i;typ=b[i];i+=1;cols=[]
        if typ==0:cols=[i];i+=4 if t>=32 else 3
        elif typ in (16,18,19):
            _,i=matrix(b,i);num=b[i]&15;i+=1
            for k in range(num):
                cols.append(i+1);i+=5 if t>=32 else 4
            if typ==19:i+=2
        elif 64<=typ<=67:_,i=matrix(b,i+2)
        else:raise ValueError(typ)
        fills.append((typ,j,i,cols))
    return box,fills,i
def txtpos(b):
    _,i=rect(b,2);flags=b[i];opt=b[i+1];i+=2
    if flags&1:i+=2
    if opt&128:_,i=name(b,i)
    if (flags&1) or (opt&128):i+=2
    pos=i if flags&4 else None
    if flags&4:i+=4
    if flags&2:i+=2
    if opt&32:i+=9
    return pos,name(b,i)[0]
def symbols(ts):
    sym={};refs=collections.defaultdict(list);masks=set()
    for t,b,h in ts:
        if t in (76,56):
            i=2
            for _ in range(u16(b)):
                k=u16(b,i);sym[k],i=name(b,i+2)
        if t==39:
            for a,d,_ in tags(b,4):
                if a in (26,70,94):
                    k,n,dep,m,c,mask,*_=obj(a,d)
                    if mask:masks.add(k)
                    if k is not None:refs[k].append((u16(b),n,dep,m,c,mask))
        if t in (26,70,94):
            k,n,dep,m,c,mask,*_=obj(t,b)
            if mask:masks.add(k)
            if k is not None:refs[k].append((0,n,dep,m,c,mask))
    return sym,refs,masks
def ancestry(k,sym,refs,n=4):
    chain=[]
    for j in range(n):
        if k in sym:chain.append(sym[k].split('.')[-1])
        if not refs.get(k):break
        k,nm,dep,m,c,mask=refs[k][0]
        if nm:chain.append(nm)
    return '/'.join(dict.fromkeys(chain))
if __name__=='__main__':
    for arg in sys.argv[1:]:
        p=Path(__file__).parent/'inputs'/(arg if '.' in arg else arg+'.swf')
        header,ts=unpack(p.read_bytes())
        print(p.name,rect(header,0),collections.Counter(t for t,b,h in ts))
        sym,refs,masks=symbols(ts)
        for t,b,h in ts:
            if t not in (2,22,32,83):continue
            k=u16(b);box,fs,i=shape(t,b);x0,x1,y0,y1=box;w=(x1-x0)/20;ht=(y1-y0)/20
            if max(w,ht)<100 or min(w,ht)<7:continue
            style=' '.join(str(typ)+':'+','.join(b[a:a+4].hex() for a in col) for typ,j,e,col in fs[:2])
            print('%4d %6.1f x %6.1f %4d %s%s %s'%(k,w,ht,len(b),'MASK ' if k in masks else '',style,ancestry(k,sym,refs)),str([(r[3][:2] if r[3] else '-',r[4]) for r in refs[k][:1] if r[4] or (r[3] and r[3][:2]!=(1,1))]))

