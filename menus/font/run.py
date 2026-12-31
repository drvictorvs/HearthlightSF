from make import *
import json
W={'NB Architekt Light':(397,0),'NB Architekt':(725,0),'NB Grotesk R Semibold':(568,0),'NB Grotesk R Bold':(725,640)}
OUT='/work/core/new/Interface/'
T={w:inst(w) for w in {a for a,_ in W.values()}}
CR=b'Copyright 2020 The Libre Franklin Project Authors (https://github.com/googlefonts/Libre-Franklin). SIL Open Font License 1.1.'
import make
_g=make.glyph
make.glyph=lambda con,k,dx=0:_g(con,k,0);import marks;MARKS=marks.glyphs(_g)            # extra spacing goes after the letter, as in the current file
for f in('fonts_en.gfx','fonts_en.swf'):
    src=open(U+'mods/Vanilla Interface/interface/'+f,'rb').read();hd,ts=unpack(src);out=[];ids={}
    print(f,{t:sum(1 for a,*_ in ts if a==t) for t in sorted({a for a,*_ in ts})})
    for t,b,h in ts:
        if t==75:
            F=parse(b);n=F['name'].rstrip(b'\0').decode()
            if n in W:
                w,tr=W[n];ex={0xE0F0:-1,0x2010:0x2D,0x2011:0x2D,0x2015:0x2014,0x2212:0x2D,0xFF0D:0x2D,0xFE58:0x2014,0xFE63:0x2D,0x2215:0x2044,0x2219:0xB7,0xAD:0x2D,0x3C0:0x3C0,0xA0:0x20}
                nb,miss,A=build(F,T[w],tr,ex);nb=merge(nb,MARKS);ids[F['id']]=n;out.append(tag(75,nb));print('  ',n,len(b),'->',len(nb),'from the game font:',[hex(c) for c in miss]);continue
        if t in(88,73) and u16(b) in ids:
            if t==73:continue
            nm,i=name(b,2);out.append(tag(88,b[:i]+CR+b'\0'));continue
        out.append(h+b)
    body=hd+b''.join(out);r=src[:4]+w32(len(body)+8)+(zlib.compress(body,9) if src[:1]==b'C' else body);unpack(r);open(OUT+f,'wb').write(r);print('  ',len(src),len(r))
