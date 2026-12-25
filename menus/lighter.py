"""Our large pictures without the last bit of their grain: python3 lighter.py dir [files], in place, as the very last step.
Half a level of 255 is not visible in wood, leather or paper, but it is a quarter of what the movies weigh, because each picture is packed by itself.
Smooth pictures (light, shadow, enamel) keep every bit, so that no bands appear, and the game's own pictures are never touched."""
import sys,os,zlib;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import numpy as np
from movie import *
from safe import foreign as ours                                                # true for a picture the game's files don't have
from tint3 import pack
BIG=4e4
def grainy(a):
    m=(a[:,1:,0]>200)&(a[:,:-1,0]>200)
    return m.sum()>2e4 and (np.abs(a[:,1:,1:].astype(np.int16)-a[:,:-1,1:]).max(2)[m]>0).mean()>.5
def lighter(b):
    """the same picture tag, or None if there is nothing to gain"""
    w,h=u16(b,3),u16(b,5)
    if w*h<BIG:return None
    a=np.frombuffer(zlib.decompress(b[7:]),np.uint8).reshape(h,w,4)
    if not grainy(a):return None
    c=a.copy();c[...,1:]=np.minimum(np.round(a[...,1:]/2.)*2,a[...,:1]).astype(np.uint8)          # colours are stored multiplied by the cover, never above it
    z=zlib.compress(c.tobytes(),9);return b[:7]+z if len(z)<len(b)-7 else None
def run(p):
    raw=open(p,'rb').read();hd,ts=unpack(raw);own=ours(raw);out=[];n=0
    for t,b,h in ts:
        q=lighter(b) if t==36 and b[2]==5 and own(u16(b)) else None
        out.append(tag(36,q) if q else h+b);n+=bool(q)
    if n:open(p,'wb').write(pack(raw,hd,out))
    return os.path.basename(p),n,len(raw),os.path.getsize(p)
if __name__=='__main__':
    from multiprocessing import Pool
    D=sys.argv[1];F=sys.argv[2:] or [f for f in sorted(os.listdir(D)) if f.endswith(('.swf','.gfx')) and not f.startswith('fonts')]
    with Pool() as pool:R=pool.map(run,[os.path.join(D,f) for f in F],chunksize=4)
    print(sum(r[1] for r in R),'pictures in',sum(r[1]>0 for r in R),'files, %.0f -> %.0f MB'%(sum(r[2] for r in R)/1e6,sum(r[3] for r in R)/1e6))
