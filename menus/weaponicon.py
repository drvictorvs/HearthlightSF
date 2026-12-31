"""python3 weaponicon.py playerhudcomponents.gfx ... (in place)
The weapon on the health panel in the colour of the ammunition's numbers and with their shadow, in place of white with a white glow.
The panel loads the picture from WeaponIcons.swf, where it is white, so this also colours what a mod like Ammo Type Icons and Labels adds to it there."""
import sys,re
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core']
from movie import *
from meters3 import with_cx
from filt import filters
from tint3 import pack
HOLDER,NUMBER='EquippedWeaponIconHolder_mc','EquippedWeaponAmmo_mc'
def places(b):return [(a,v,obj(a,v) if a in(26,70) else None) for a,v,_ in tags(b,4)]
def colour(db,k):
    """the colour written in the text of the field that clip k holds"""
    f=[o[0] for a,v,o in places(db[k][1]) if o and o[0]][0];t,b=db[f];assert t==37;return bytes.fromhex(re.search(rb'color="#([0-9a-fA-F]{6})"',b)[1].decode())
def run(path):
    src=open(path,'rb').read();hd,ts=unpack(src);db={u16(b):(t,b) for t,b,_ in ts if t in(37,39)};out=[];n=0
    for t,b,h in ts:
        if t==39 and HOLDER.encode()+b'\0' in b:
            P=places(b);at={o[1]:(o[2],o[0],v) for a,v,o in P if o and o[1] in(HOLDER,NUMBER)};d=at[HOLDER][0];c=colour(db,at[NUMBER][1]);i,j,_=filters(at[NUMBER][2]);shadow=at[NUMBER][2][i:j];q=[b[:4]]
            for a,v,o in P:
                if o and o[2]==d:
                    if o[4]:v=with_cx(a,v,lambda x:((*(round(256*k/255) for k in c),x[0][3]),x[1]))
                    if filters(v):i,j,_=filters(v);v=v[:i]+shadow+v[j:];n+=1
                q.append(tag(a,v))
            b=b''.join(q);h=tag(39,b)[:-len(b)]
        out.append(h+b)
    assert n,path;new=pack(src,hd,out);open(path,'wb').write(new);print(path.split('/')[-1],'weapon in',c.hex(),'with the shadow of the numbers,',n,'places')
if __name__=='__main__':
    for p in sys.argv[1:]:run(p)
