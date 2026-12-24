"""Pictures with low numbers that nothing tints: are they really the game's own?"""
import sys,os,json,zlib,hashlib,collections; sys.path[:0]=['/work/core','/work/hl','/work/core/s1']
import pics,asm
from movie import *
A=open('/work/input/Starfield/Data/Starfield - Interface.ba2','rb');G={}
for f,v in asm.S.items():
    if v[0][0]=='Game Data':
        o,p,n=v[0][2];A.seek(o);b=A.read(p or n);b=zlib.decompress(b) if p else b
        assert b[:3] in(b'FWS',b'CWS',b'GFX',b'CFX') or not f.endswith(('.swf','.gfx')),(f,b[:8]);G[f]=b
print(len(G),'files read from the game archive')
def px(b,t):
    if t in(20,36) and b[2]==5:return hashlib.sha1(b[2:7]+zlib.decompress(b[7:])).digest()
    return hashlib.sha1(b[2:]).digest()
def bitmaps(raw):return {u16(b):px(b,t) for t,b,_ in unpack(raw)[1] if t in(20,36,6,21,35,90)}
ALL={h for f,b in G.items() if f.endswith(('.swf','.gfx')) for h in bitmaps(b).values()}
if __name__=='__main__':
    for D in sys.argv[1:]:
        c=collections.Counter();bad=[]
        for f in sorted(os.listdir(D)):
            if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
            raw=open(D+'/'+f,'rb').read();B=bitmaps(raw);M,out=pics.scan(D+'/'+f);van={}
            if f in G:
                for t,b,_ in unpack(G[f])[1]:
                    if t in(2,22,32,83):
                        try:_x,fs,_i=shape(t,b);van[u16(b)]=[x[0] for x in fs]
                        except Exception:pass
            for s,ids,fl,box,res in out:
                if ids[0]>=9000:continue
                own=B.get(ids[0]) in ALL;c[own]+=1
                if not own:bad.append((f,s,ids,box,'was',[hex(x) for x in van.get(s,[])],[('tint' if t else 'plain')+(' masked' if m else '') for p,t,m in res][:3]))
        print(D,'low-numbered pictures: game\'s own',c[True],'| ours or another mod\'s',c[False])
        for x in bad[:60]:print('   ',*x)
