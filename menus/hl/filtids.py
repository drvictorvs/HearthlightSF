"""Which of the game's effects a filter needs, and whether the game can draw it (Starfield 1.16.244).
Ported from +32C84F0 (flag byte -> mode) and +2AD2220 (mode -> effect). OK holds the effects that +2AC86A0 gives a
real feature word; for the others it answers -1, no pipeline matches and the game dies at +29D1225."""
import struct
OK={0x200000,0x280000,0x2a0000,0x300000,0x302800}
def effects(t,b):
    """effects of one filter record (type, body without the type byte), in draw order"""
    if t==6:return [0x200000]
    fx=lambda o:struct.unpack_from('<i',b,o)[0]/65536
    if t==1:x,y,fl,ps,m=fx(0),fx(4),0,b[8]>>3,0
    elif t in(0,2,3):
        o=8 if t==3 else 4;f=b[-1];x,y=fx(o),fx(o+4);ps=f&(15 if t==3 else 31);m={0:1,2:2,3:3}[t]
        fl=(0x20 if f&0x80 else 0)|(0x10 if f&0x40 else 0)|(0 if f&0x20 else 0x40)|(0x80 if t==3 and f&0x10 else 0)
    elif t in(4,7):
        n=b[0];o=1+5*n;f=b[-1];x,y=fx(o),fx(o+4);ps=f&15;m=4 if t==4 else 5
        fl=(0x20 if f&0x80 else 0)|(0x10 if f&0x40 else 0)|(0 if f&0x20 else 0x40)|(0x80 if f&0x10 else 0)
    else:return [-1]
    big=x*y>=12800/400;base=0x280000 if big else 0x2a0000   # both blurs are supported, so the split does not matter here
    n=max(ps,1)*(2 if big else 1);L=[base]*(n-1)
    if m==0:return L+[base]
    v={1:0x300000,2:0x300000,3:0x350000,4:0x308000,5:0x344000}[m]
    if fl&0x20:v+=0x1000 if(v>>18&1 or m==4) else 0x800
    elif fl&0x80 or(m==1 and fl&0x50==0x40):v+=0x400
    if fl&0x50:v+=0x2000
    return L+[v]
def bad(t,b):return [e for e in effects(t,b) if e not in OK]
