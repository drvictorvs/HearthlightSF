"""The bench player keeps the old child when a state places another character over it, unless both are plain shapes; the game makes a new one.
fresh.go(in, out) writes such places as 'take away, then place', with all that carries over, so that pictures from the bench show what the game shows."""
import sys;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
from movie import *
def parts(a,v):
    """a placement cut into its fields: depth, {field: bytes}, flags of the second byte"""
    f=v[0];i=1;g=0
    if a==70:g=v[1];i=2
    d=u16(v,i);i+=2;P={}
    if a==70 and g&8:
        j=v.index(b'\0',i)+1;P['class']=v[i:j];i=j
    if f&2:P['char']=v[i:i+2];i+=2
    if f&4:_,j=matrix(v,i);P['matrix']=v[i:j];i=j
    if f&8:
        b=Bits(v,i);A,M=b.get(1),b.get(1);n=b.get(4);[b.get(n) for _ in range(4*(A+M))];j=b.pos();P['color']=v[i:j];i=j
    if f&16:P['ratio']=v[i:i+2];i+=2
    if f&32:j=v.index(b'\0',i)+1;P['name']=v[i:j];i=j
    if f&64:P['clip']=v[i:i+2];i+=2
    P['rest']=v[i:];return d,P,f,g
ORDER=(('char',2),('matrix',4),('color',8),('ratio',16),('name',32),('clip',64))
def fresh(b):
    at={};out=[b[:4]];n=0
    for a,v,h in tags(b,4):
        if a in(26,70):
            d,P,f,g=parts(a,v)
            if not f&1:at[d]=dict(P,_a=a,_g=g)
            else:
                S=at.get(d,{});new='char' in P and P['char']!=S.get('char');S={**{k:x for k,x in S.items() if k!='rest' or a!=S.get('_a')},**{k:x for k,x in P.items() if k!='rest' or x}};at[d]=S
                if new and 'class' not in P:
                    fl=sum(bit for k,bit in ORDER if k in S)|(f&128);bd=b''.join(S[k] for k,_ in ORDER if k in S);n+=1
                    out.append(tag(28,w16(d)));out.append(tag(a,(bytes([fl,g]) if a==70 else bytes([fl]))+w16(d)+bd+P['rest']));continue
        elif a==28:at.pop(u16(v),None)
        elif a==5:at.pop(u16(v,2),None)
        out.append(h+v)
    return b''.join(out),n
def go(p,out):
    from rack import Mov
    M=Mov(p);n=0
    for k,x in M.db.items():
        if x[0]==39:b,c=fresh(x[1]);n+=c;x[1:3]=([b,None] if c else x[1:3])
    open(out,'wb').write(M.out());return n
if __name__=='__main__':print(go(*sys.argv[1:3]))
