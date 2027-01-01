"""The fonts with all of IconSortingTags' icon characters: python3 istfonts.py THEIR_FONTS FONTS...      (in place)
THEIR_FONTS is IconSortingTags' Interface/fonts_en.gfx (Nexus Mods 312). It is another author's work, shared with permission in the installer, so it isn't in this repository.
Every character of the private use area that a font lacks is copied with its outline, width and bounds into the font of the same name. The ones behind item names
(SHOWN) are resized and centred in equal boxes (menus/font/boxes.py), and the axe gets a shorter handle. Give it fonts without the icons: it keeps what is there. Oxygen (U+F2AB) is the tank of menus/font/marks.py."""
import sys,os;sys.path[:0]=['/work/core/font','/work/core/s1','/work/core']
from make import *
import boxes as B,marks as Q
SHOWN=set(Q.MARKS)
def main(theirs,files):
    S={n:F for n,F in fonts(theirs).items()}
    for p in files:
        s=open(p,'rb').read();hd,ts=unpack(s);out=[];n=0
        for t,b,h in ts:
            if t==75:
                q=parse(b)['name'].rstrip(b'\0').decode();F=S.get(q)
                more={c:(g,a,r) for c,g,a,r in zip(F['codes'],F['glyphs'],F['adv'],F['bounds']) if 0xE000<=c<=0xF8FF} if F and 'NB ' in q else {}
                if len(more)>100:
                    for c in SHOWN&set(more):
                        C=B.outline(more[c][0]);C=B.shorter(C,.12,.42) if c==0xF192 else C;more[c]=B.boxed(C,c,glyph)
                    Q.MARKS={0xF2AB:Q.MARKS[0xF2AB]};more.update(Q.glyphs(glyph))
                    x=merge(b,more);out.append(tag(75,x));n+=1;print('  ',q,len(more),'icons,',len(parse(x)['codes']),'characters');continue
            out.append(h+b)
        assert n==4,n;body=hd+b''.join(out);r=s[:4]+w32(len(body)+8)+(zlib.compress(body,9) if s[:1]==b'C' else body);unpack(r);open(p,'wb').write(r);print(p,len(s),len(r))
main(sys.argv[1],sys.argv[2:])
