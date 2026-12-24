"""Takes the Starfield logo off the title screen. The clip, its frames and labels stay (the menu's script plays them); it just holds nothing. python3 nologo.py dir (in place)"""
import sys; sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1']
import pics
from movie import *
from tint3 import pack
D=sys.argv[1].rstrip('/');p=D+'/mainmenu.swf';src=open(p,'rb').read();M=pics.Movie(p);k=[v for c,v in M.cls.items() if c.startswith('StarfieldLogoAnim')];assert len(k)==1;k=k[0];hd,ts=unpack(src);gone=0;out=[]
for t,b,h in ts:
    if t==39 and u16(b)==k:
        q=[b[:4]]
        for a,v,hh in tags(b,4):
            if a in(4,5,26,28,70):gone+=1
            else:q.append(hh+v)
        out.append(tag(39,b''.join(q)))
    else:out.append(h+b)
r=pack(src,hd,out);open(p,'wb').write(r);print(gone,'placements removed; kept',[ (a,v[:12]) for a,v,_ in tags([b for t,b,_ in unpack(r)[1] if t==39 and u16(b)==k][0],4) if a not in(1,0)])
