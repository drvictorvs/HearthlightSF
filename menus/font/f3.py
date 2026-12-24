import sys,struct; sys.path.insert(0,'/work/core/s1')
from movie import *
def parse(b):
    """DefineFont3 -> dict"""
    n=b[4];nm=b[5:5+n];fl=b[2];g=u16(b,5+n);o=7+n;wo=fl&8;sz=4 if wo else 2;rd=u32 if wo else u16
    off=[rd(b,o+k*sz) for k in range(g+1)];codes=[u16(b,o+off[g]+2*k) for k in range(g)];lay=o+off[g]+2*g
    F=dict(id=u16(b),flags=fl,lang=b[3],name=nm,glyphs=[b[o+off[k]:o+off[k+1]] for k in range(g)],codes=codes)
    if fl&0x80:
        asc,desc,lead=struct.unpack_from('<HHh',b,lay);i=lay+6;F.update(asc=asc,desc=desc,lead=lead,adv=[struct.unpack_from('<h',b,i+2*k)[0] for k in range(g)]);i+=2*g
        r=[]
        for _ in range(g):q,i=rect(b,i);r.append(q)
        F['bounds']=r;F['kern']=b[i:]
    return F
