"""Enhanced Subtitles: python3 subtitles.py THEMED OUT (folders). Hearthlight's own hudmessagesmenu.gfx and _lrg shows that mod's subtitles.
The mod (Seb263, nexusmods.com/starfield/mods/1914) keeps its subtitles in a movie of its own, enhanced_subtitles.swf, inside its archive. The HUD file only has to load
that movie and to give its class HudDialogue the place of the game's group at the bottom centre. That is all this does, on Hearthlight's version of the game's current
file: nothing of the mod is copied, and it has to be installed."""
import sys,os;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
from movie import *
from tint3 import pack
GROUP=b'BottomCenterGroup_mc\0'
def matrix(x,y):
    """a matrix that only moves, in twips"""
    n=max(v.bit_length() for v in(x,y))+1;s='00'+format(n,'05b')+''.join(format(v&(1<<n)-1,'0%db'%n) for v in(x,y));s+='0'*(-len(s)%8);return int(s,2).to_bytes(len(s)//8,'big')
def run(src,dst):
    raw=open(src,'rb').read();hd,ts=unpack(raw);out=[];n=0
    for t,b,h in ts:
        if t==39 and GROUP in b:
            r=[b[:4]]
            for a,v,h2 in tags(b,4):
                q=h2+v
                if a==26 and v.endswith(GROUP):
                    out.append(tag(71,b'enhanced_subtitles.swf\0'+b'\1\0'+w16(0)));q=tag(70,bytes([0x24,0x08])+v[1:3]+b'HudDialogue\0'+matrix(18330,20180)+GROUP);n+=1
                elif a in(26,70) and GROUP in v:raise SystemExit('placed in another way: '+src)
                r.append(q)
            b=b''.join(r);h=None
        out.append(h+b if h is not None else tag(t,b))
    assert n==1,(src,n);open(dst,'wb').write(pack(raw,hd,out))
if __name__=='__main__':
    for f in('hudmessagesmenu.gfx','hudmessagesmenu_lrg.gfx'):run(os.path.join(sys.argv[1],f),os.path.join(sys.argv[2],f));print(f)
