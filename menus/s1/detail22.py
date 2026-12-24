"""Small AVM2 presentation changes, guarded by original code bytes from Trace22."""
from pathlib import Path
import re,struct
from collections import Counter

def enc(n):
    assert 0<=n<2**32
    return bytes([n]) if n<128 else bytes([128|(n&127)])+enc(n>>7)

def read(b,i):
    n=s=0
    while True:
        u=b[i];i+=1;n|=(u&127)<<s;s+=7
        if u<128:return n,i

colors={
2371393:0x282421,1450034:0x161c1e,4281449:0xc99758,4491519:0xffc562,9079434:0xe6bc87,2964045:0x302b27,
3359565:0x343533,1851978:0x243735,2501714:0x323239,3750700:0x43352a,
10957101:0x853d2d,2321037:0x346775,7296394:0x654965,4218432:0x506648,11570018:0xab7435,9209518:0x867d5b}

def palette(b):
    i=b.index(b'\0',4)+5
    out=b[:i];seen=set()
    for _ in range(2):
        count,j=read(b,i);out+=b[i:j];i=j
        for k in range(1,count):
            n,j=read(b,i)
            if n in colors:
                out+=enc(colors[n]);seen.add(n)
            else:out+=b[i:j]
            i=j
    count,i2=read(b,i);j=i2+max(count-1,0)*8
    out+=b[i:i2]
    for p in range(i2,j,8):
        n=struct.unpack_from('<d',b,p)[0]
        if n in colors:out+=struct.pack('<d',colors[n]);seen.add(n)
        else:out+=b[p:p+8]
    assert {2371393,1450034,4281449,3359565}<=seen,seen
    return out+b[j:].replace(b'\x09SEARCH...',b'\x09Search...')

def ring(ops):
    # AVM2, typed parameters remain those of RdRing(Graphics,x,y,w,h,r,thickness,color).
    # Use the existing Graphics methods. Each drawRect has max stack depth 7.
    def invoke(name,count):return b'\x4f'+enc(ops[name])+enc(count)
    def local(i):return bytes([0x62,i])
    def p(n):return bytes([0x24,n&255]) if -128<=n<=127 else b'\x25'+enc(n)
    def rgb(n):return p(n>>10)+p(10)+b'\xa5'+p(n&1023)+b'\xa9'
    G=b'\xd1';x=b'\xd2';y=b'\xd3';w=local(4);h=local(5);col=local(8)
    def add(a,k):return a+p(abs(k))+(b'\xa0' if k>0 else b'\xa1') if k else a
    def rect(a,b,c,d):return G+a+b+c+d+invoke('drawRect',4)
    def fill(color,alpha,*rs):
        return G+(rgb(color) if type(color)==int else color)+p(alpha)+p(100)+b'\xa3'+invoke('beginFill',2)+b''.join(rs)+G+invoke('endFill',0)
    R=x+w+b'\xa0';B=y+h+b'\xa0'
    def top(i,j=1):return rect(add(x,i),add(y,i),add(w,-2*i),p(j))
    def bottom(i,j=1):return rect(add(x,i),add(B,-i-j),add(w,-2*i),p(j))
    def sides(i,j=1):return [rect(add(q,k),add(y,i+j),p(j),add(h,-2*(i+j))) for q,k in ((x,i),(R,-i-j))]
    def rim(i,j,color,alpha):return fill(color,alpha,top(i,j),bottom(i,j),*sides(i,j))
    # Four edges leave the original category and focus colors visible.
    code=b'\xd0\x30'+rim(0,3,0x0d0907,97)+rim(1,1,col,97)+fill(0xffeac0,42,top(0),sides(0)[0])+fill(0x8e6035,65,bottom(2))
    # Deep rails only on the two large, variable-width windows.
    big=rim(2,7,0x53311f,100)+rim(8,1,0xe1a358,90)+rim(9,1,0x0a0705,100)
    for i,c,a in [(3,0x8f4f2b,95),(4,0x452617,95),(6,0x956446,59),(7,0x201410,100),(10,0x080402,57),(11,0x0a0805,29)]:
        big+=fill(c,a,top(i),bottom(i),*sides(i))
    for offset,length,j in [(17,83,5),(54,13,3),(104,38,6),(127,26,4),(165,35,5),(216,19,3)]:
        big+=fill(0xd58d48,42,rect(add(x,offset),add(y,j),p(length),p(1)),rect(add(R,-offset-length),add(B,-j),p(length),p(1)))
    for a in (x,add(R,-11)):
        for b in (y,add(B,-11)):
            big+=fill(0x191413,100,rect(add(a,2),add(b,2),p(7),p(7)))+fill(0xe4b26d,100,rect(add(a,4),add(b,4),p(3),p(3)))+fill(0xffe0aa,100,rect(add(a,4),add(b,4),p(2),p(1)))
    return code+local(6)+p(16)+b'\x15'+len(big).to_bytes(3,'little')+big+b'\x47'

def tier(code,seq,ops):
    # The first rounded rect in RdDrawBand is the resizable tier plate.
    i=next(i for i,s in enumerate(seq) if s[1]=='callpropvoid' and s[3]=='drawRoundRect')
    assert seq[i+3][3]=='endFill' and seq[i+4][1]=='getlocal0'
    cut=seq[i+4][0]
    G=code[seq[i+1][0]:seq[i+3][0]]
    assert G[:3]==b'\x62\x07\x66' and [x[2] for x in seq[i-8:i-6]]==['8','6']
    for pos,op,*_ in seq:
        assert op!='lookupswitch'
        if 12<=code[pos]<=26:
            to=pos+4+int.from_bytes(code[pos+1:pos+4],'little',signed=True)
            assert (pos<cut)==(to<cut)
    def p(n):return bytes([36,n]) if n<128 else b'\x25'+enc(n)
    def invoke(fn,n):return b'\x4f'+enc(ops[fn])+enc(n)
    def arg(n):return p(n) if isinstance(n,int) else n
    def r(x,y,w,h):return G+b''.join(map(arg,[x,y,w,h]))+invoke('drawRect',4)
    def W(n):return b'\x62\x08'+p(n)+b'\xa1'
    def H(n):return b'\x62\x06'+p(n)+b'\xa1'
    def layer(c,a,*rects):
        return (G+p(c>>10)+p(10)+b'\xa5'+p(c&1023)+b'\xa9'+p(a)+p(100)+b'\xa3'
                +invoke('beginFill',2)+b''.join(rects)+G+invoke('endFill',0))
    face=layer(0x100c09,80,r(0,0,W(0),3),r(0,H(4),W(0),4),r(0,3,3,H(7)),r(W(3),3,3,H(7)))
    face+=layer(0x6c3d23,86,r(3,3,W(6),22))
    face+=layer(0x28160d,48,r(3,16,W(6),9),r(3,7,W(6),2))
    face+=layer(0xf7c57c,64,r(2,1,W(4),1),r(2,25,W(4),1),r(1,2,1,H(5)),r(W(2),2,1,H(5)),r(2,H(3),W(4),1))
    face+=layer(0x100a05,43,r(3,26,W(6),3),r(3,H(7),W(6),3))
    face+=layer(0xffce8a,12,r(11,4,96,1),r(43,6,77,1),r(W(120),5,100,1),r(3,3,W(6),5))
    return code[:cut]+face+code[cut:]

def scripts(b,f):
    skills=f.startswith('skills');ship=f.startswith('spaceship')
    lines=Path(f+'.trace').read_text(encoding='utf8',errors='replace').splitlines()
    ops={};methods=[]
    for ln in lines:
        if ln.startswith('@ '):
            _,cls,fn,stack,exc,hexcode=ln.split()
            seq=[];methods.append((cls,fn,int(stack),int(exc),bytes.fromhex(hexcode),seq))
        else:
            off,op,num,*rest=ln.split()
            name=rest[0] if rest else ''
            if op in ('initproperty','callpropvoid'):ops[name]=int(num)
            seq.append((int(off),op,num,name))
    changed=Counter()
    for cls,fn,stack,exc,old,seq in methods:
        code=bytearray(old)
        if skills and fn=='RdRing':
            assert stack>=7 and exc==0
            code=ring(ops);changed['frame']+=1
        elif skills and fn=='RdDrawBand':
            assert stack>=7 and not exc
            code=tier(old,seq,ops);changed['tier']+=1
        elif skills and fn.startswith('Rd'):
            for i,(off,op,num,name) in enumerate(seq):
                if op=='callpropvoid' and name=='drawRoundRect' and i>=2:
                    if all(s[1]=='pushbyte' and s[2] in ('8','10','12','36') for s in seq[i-2:i]):
                        for s in seq[i-2:i]:code[s[0]+1]=2
                        changed['square']+=1
        elif ship and cls=='ButtonBar' and fn=='Initialize':
            assert stack>=2 and not exc and code[-1]==71 and len(code)==13
            code=code[:-1]+b'\xd0\x24\x10\x68'+enc(ops['fHorizontalPadding'])+b'\xd0\x24\x06\x68'+enc(ops['fVerticalPadding'])+b'\x47'
            changed['padding']+=1
        elif cls=='InventoryModsBase' and fn in ('addLeftCatList','addLeftSubCatList','noLeftCatListAnimation'):
            before=42 if fn=='addLeftSubCatList' else 10
            for pos,op,num,name in seq:
                if op=='pushbyte' and int(num)==before:code[pos+1]+=24;changed['inset']+=1
        if old==code:continue
        full=enc(len(old))+old+b'\0' if not exc else enc(len(old))+old
        assert b.count(full)==1,(f,fn)
        b=b.replace(full,enc(len(code))+code+(b'\0' if not exc else b''))
    if skills:
        assert changed['frame']==1 and changed['square']>=4,changed
        b=palette(b)
    elif ship:assert changed['padding']==1,changed
    else:assert changed['inset']==3,changed
    print(f,dict(changed))
    return b

