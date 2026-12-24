"""The game's menu fonts under the names the menus ask for, as a font file for the test player. Usage: fonts.py fonts_en.gfx out.swf"""
import sys;sys.path[:0]=['/work/core/s1']
from movie import *
WANT=(b'$NB_Grotesk_Semibold',b'$NB_Grotesk_Bold',b'$MAIN_Font',b'$MAIN_Font_Bold')
def names(b):
    i=2;r={}
    for _ in range(u16(b)):e=b.index(b'\0',i+2);r[b[i+2:e]]=u16(b,i);i=e+1
    return r
_,ts=unpack(open(sys.argv[1],'rb').read());F={u16(b):b for t,b,_ in ts if t==75};N=names(next(b for t,b,_ in ts if t==76));o=[]
for k,n in enumerate(WANT):b=F[N[n]];o.append(tag(75,w16(300+k)+bytes([b[2]&0xfe])+b[3:4]+bytes([len(n)+1])+n+b'\0'+b[5+b[4]:]))
d=bytes.fromhex('68001f400007d000001e0100')+tag(69,b'\x08\0\0\0')+b''.join(o)+tag(1,b'')+tag(0,b'');open(sys.argv[2],'wb').write(b'FWS\x0f'+w32(len(d)+8)+d)
