"""Parse PlaceObject3 fully, filters included."""
import sys;sys.path.insert(0,'/work/core/hl');sys.path.insert(0,'/work/core/s1')
from tools22 import *
import struct
FL={0:23,1:9,2:15,3:27,6:80}
def filters(v):
    """(offset of the filter list, end, [(type,bytes)]) of a type 70 tag body, or None"""
    f1,f2=v[0],v[1]
    if not f2&1:return None
    r,nm,d,m,c,mask,s,e=obj(70,v)
    # after the colour transform come ratio, name, clip depth, then filters
    i=e
    if f1&16:i+=2
    if f1&32:i=v.index(b'\0',i)+1
    if f1&64:i+=2
    n=v[i];j=i+1;L=[]
    for _ in range(n):
        t=v[j];ln=FL[t] if t in FL else None
        if t in(4,7):ln=1+v[j+1]*5+19
        if t==5:ln=2+8+v[j+1]*v[j+2]*4+5
        L.append((t,v[j+1:j+1+ln]));j+=1+ln
    return i,j,L
def show(t,b):
    if t in(0,):
        c=b[:4].hex();bx,by,an,di=[struct.unpack_from('<i',b,4+4*k)[0]/65536 for k in range(4)];st=struct.unpack_from('<H',b,20)[0]/256;return 'shadow %s blur %.1f,%.1f ang %.0f° dist %.2f str %.2f flags %02x'%(c,bx,by,an*57.2958,di,st,b[22])
    if t==2:
        c=b[:4].hex();bx,by=[struct.unpack_from('<i',b,4+4*k)[0]/65536 for k in range(2)];return 'glow %s blur %.1f,%.1f str %.2f flags %02x'%(c,bx,by,struct.unpack_from('<H',b,12)[0]/256,b[14])
    if t==1:return 'blur %.1f'%(struct.unpack_from('<i',b,0)[0]/65536)
    return 'type %d %s'%(t,b.hex()[:40])
