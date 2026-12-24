"""All pipeline keys the game prepares for Scaleform (technique 0xAB)"""
import sys; sys.path.insert(0,'/work/core/rev')
from emu import *
def table(t=0xab):
    p=call(0x2a435f0,t)-BASE; o=off(p); raw=D[o:o+32]
    n=struct.unpack_from('<H',raw,2)[0]; a,b=struct.unpack_from('<QQ',raw,8)
    q=off(a-BASE) if a else None
    return n,raw.hex(),[struct.unpack_from('<Q',D,q+8*i)[0] for i in range(n)] if q else None
if __name__=='__main__':
    n,raw,K=table(); print(n,raw); print(len(set(K)))
    import collections
    f=collections.Counter((k>>25)<<25 & ~0x1feab for k in K)
    for k in K[:12]: print(hex(k))
