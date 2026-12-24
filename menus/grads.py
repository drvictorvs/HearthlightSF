import sys,os,collections; sys.path[:0]=['/work/core','/work/hl','/work/core/s1']
import pics,hashlib
from lowids import G,ALL,bitmaps
from movie import *
def shapes(raw):
    r={}
    for t,b,_ in unpack(raw)[1]:
        if t in(2,22,32,83):
            try:_x,fs,_i=shape(t,b);r[u16(b)]=(b[2:],fs,_x)
            except Exception:pass
    return r
GS={hashlib.sha1(v[0]).digest() for f,b in G.items() if f.endswith(('.swf','.gfx')) for v in shapes(b).values()}
if __name__=='__main__':
    for D in sys.argv[1:]:
        n=0
        for f in sorted(os.listdir(D)):
            if f.endswith(('.swf','.gfx')) and not f.startswith('fonts'):
                for k,(b,fs,box) in shapes(open(D+'/'+f,'rb').read()).items():
                    if any(x[0] in(0x10,0x12,0x13) for x in fs) and hashlib.sha1(b).digest() not in GS:
                        n+=1
                        if n<30:print(f,k,[hex(x[0]) for x in fs],[round(v/20,1) for v in box])
        print(D,'gradient shapes that are not the game\'s:',n)
