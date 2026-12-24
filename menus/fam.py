"""which master material (panel, plate, choice, dark) a shape was cut from"""
import sys,os,json; sys.path[:0]=['/work/core/hl','/work/hl','/work/core/s1']
import panels3 as P3, build3 as B, zlib
from movie import *
def families(path):
    ts=unpack(open(path,'rb').read())[1];im={u16(b):B.key(zlib.decompress(b[7:])) for t,b,_ in ts if t==36 and b[2]==5};r={}
    for t,b,_ in ts:
        if t in(2,22,32,83):
            _x,fs,_i=shape(t,b)
            for x in fs:
                if x[0]>=64 and u16(b,x[1]+1) in im:r[u16(b)]=(P3.FAM.get(im[u16(b,x[1]+1)]),im[u16(b,x[1]+1)])
    return r
if __name__=='__main__':
    import asm
    for n,D in(('core',None),('full','/work/hl/live/Interface/')):
        out={}
        names=sorted(f for f in os.listdir('/work/core/chk' if n=='core' else '/work/core/chk2') if f.endswith(('.swf','.gfx')))
        for f in names:
            p=(D or('/work/core/live/Interface/' if f in asm.FILES else '/work/hl/live/Interface/'))+f
            if not os.path.exists(p) and f.endswith('.swf'):p=p[:-3]+'gfx'
            if os.path.exists(p):out[f]=families(p)
            else:print('no source',f)
        json.dump(out,open(f'/work/core/fam_{n}.json','w'))
        print(n,len(out),'files')
