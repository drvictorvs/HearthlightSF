from movie import *
import hashlib,json
from collections import Counter
ROOT=Path(__file__).absolute().parent
ART=ROOT/'art'
INVENTORY={'inventorymenu','bartermenu','containermenu'}
class WriteBits:
    def __init__(self):self.bits=''
    def num(self,n,v):
        if n:
            assert -(1<<(n-1))<=v<(1<<n)
            self.bits+=format(v&((1<<n)-1),f'0{n}b')
    def group(self,*vals):
        n=max(signed(v) for v in vals)
        self.num(5,n)
        for v in vals:self.num(n,v)
    def done(self):
        s=self.bits+'0'*(-len(self.bits)%8)
        return int(s,2).to_bytes(len(s)//8,'big')
def signed(v):return (v if v>=0 else ~v).bit_length()+1
def mat(sx=1.,sy=1.,x=0,y=0):
    w=WriteBits();sc=sx!=1 or sy!=1;w.num(1,int(sc))
    if sc:w.group(round(sx*65536),round(sy*65536))
    w.num(1,0);w.group(round(x),round(y));return w.done()
def cxform(mult,add):
    w=WriteBits();a=any(add);n=max(signed(v) for v in mult+add);w.num(1,int(a));w.num(1,1);w.num(4,n)
    for v in mult+(add if a else ()):w.num(n,v)
    d=w.done();assert xform(d,0)[0]==(mult,add)
    return d
def placement(k,depth,m=b'\0'):
    return tag(26,b'\x06'+w16(depth)+w16(k)+m)
def image_fill(tex,ref,box):
    k,w,h=ref
    x0,x1,y0,y1=box
    return b'\x41'+w16(k)+mat((x1-x0)/w,(y1-y0)/h,x0,y0)
def image_shape(k,tex,ref,w,h):
    # SWF Shape3, four axis-aligned edges, a single bitmap fill on the right.
    bits=WriteBits();bits.group(0,w,0,h);box=bits.done()
    edges=WriteBits();edges.num(4,1);edges.num(4,0)
    edges.num(6,4);edges.num(1,1)
    for v,vertical in [(w,0),(h,1),(-w,0),(-h,1)]:
        n=signed(v);assert n<=17
        edges.num(2,3);edges.num(4,n-2);edges.num(1,0);edges.num(1,vertical);edges.num(n,v)
    edges.num(6,0)
    return tag(32,w16(k)+box+b'\x01'+image_fill(tex,ref,(0,w,0,h))+b'\0'+edges.done())
