"""Takes the flat dye off the factions' coloured emblems: python3 undye.py FILE...     (missionmenu and missionboard, with and without _lrg; changes them in place)
The game paints two of them over in one colour: NoFaction in the quest log (its own colour, so nothing is lost) and Ryujin Industries on the mission board (gold). On an
emblem with a ground of its own that leaves a plain square. Dyes that only change the opacity stay: they hide an emblem on purpose. Safe to run twice."""
import sys,re,struct,zlib
def matrix(s,i):
    for _ in range(2):
        i+=1
        if s[i-1]=='1':i+=5+2*int(s[i:i+5],2)
    return i+5+2*int(s[i:i+5],2)
def undyed(v):
    """a PlaceObject3 without its colour record, if that replaces every colour by one"""
    if not v[0]&8:return v
    i=4
    if v[1]&8 or v[1]&16 and v[0]&2:i=v.index(b'\0',i)+1
    if v[0]&2:i+=2
    if v[0]&4:i+=-(-matrix(''.join(format(q,'08b') for q in v[i:]),0)//8)
    s=''.join(format(q,'08b') for q in v[i:]);add,mul,n=int(s[0]),int(s[1]),int(s[2:6],2);end=i+-(-(6+4*n*(add+mul))//8)
    return bytes([v[0]&~8])+v[1:i]+v[end:] if mul and int(s[6:6+3*n] or '0',2)==0 else v
def each(b,i,put):
    while i<len(b):
        h=struct.unpack_from('<H',b,i)[0];t,l=h>>6,h&63;j=i+2
        if l==63:l=struct.unpack_from('<I',b,j)[0];j+=4
        put(t,b[j:j+l],b[i:j+l]);i=j+l
def tag(t,b):return struct.pack('<H',t<<6|min(len(b),63))+(struct.pack('<I',len(b)) if len(b)>62 else b'')+b
def run(p):
    f=open(p,'rb').read();z=f[:1]==b'C';b=zlib.decompress(f[8:]) if z else f[8:];n=[];head=-(-(5+4*(b[0]>>3))//8)+4;o=[b[:head]]
    def inner(t,v,raw):
        if t==70 and re.search(rb'[A-Za-z]ColorIcon\0',v):
            w=undyed(v)
            if w!=v:n.append(re.search(rb'[A-Za-z]+ColorIcon',v)[0].decode());raw=tag(t,w)
        s.append(raw)
    def outer(t,v,raw):
        if t==39 and b'ColorIcon\0' in v:
            s[:]=[v[:4]];k=len(n);each(v,4,inner)
            if len(n)>k:raw=tag(39,b''.join(s))
        o.append(raw)
    s=[];each(b,head,outer);b=b''.join(o)
    if n:open(p,'wb').write(f[:4]+struct.pack('<I',len(b)+8)+(zlib.compress(b,9) if z else b))
    return n
if __name__=='__main__':
    for p in sys.argv[1:]:print(p,run(p))
