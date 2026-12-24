"""Put every class after its base class in an ABC block (Ruffle needs that order, the game does not)."""
O1={0x04,0x05,0x06,0x08,0x25,0x2c,0x2d,0x2e,0x2f,0x31,0x40,0x41,0x42,0x49,0x53,0x55,0x56,0x57 and 0x5a,0x58,0x59,0x5a,0x5d,0x5e,0x5f,0x60,0x61,0x62,0x63,0x65,0x66,0x67,0x68,0x6a,0x6c,0x6d,0x6e,0x6f,0x80,0x86,0x92,0x94,0xb2,0xc2,0xc3,0xf0,0xf1,0xf2}
O2={0x32,0x43,0x44,0x45,0x46,0x4a,0x4c,0x4e,0x4f}
def enc(n):
    r=b''
    while 1:
        c=n&127;n>>=7
        if n:r+=bytes([c|128])
        else:return r+bytes([c])
def newclasses(b,s,e):
    """positions of newclass operands; also says whether the body jumps"""
    i=s;r=[];jump=False
    def sk(i):
        while b[i]&128:i+=1
        return i+1
    while i<e:
        o=b[i];i+=1
        if o==0x58:r.append((i,sk(i)));i=sk(i)
        elif o in O1:i=sk(i)
        elif o in O2:i=sk(sk(i))
        elif o==0x24:i+=1
        elif 0x0c<=o<=0x1a:i+=3;jump=True
        elif o==0x1b:
            jump=True;i+=3;n=0;k=0
            while 1:
                c=b[i];i+=1;n|=(c&127)<<k;k+=7
                if c<128:break
            i+=3*(n+1)
        elif o==0xef:i+=1;i=sk(i);i+=1;i=sk(i)
    assert i==e,hex(o);return r,jump
def reorder(v):
    h=v.index(b'\0',4)+1;p=[h+4]
    def u():
        r=k=0
        while 1:
            c=v[p[0]];p[0]+=1;r|=(c&127)<<k;k+=7
            if c<128:return r
    [u() for _ in range(max(0,u()-1))];[u() for _ in range(max(0,u()-1))];n=u();p[0]+=8*max(0,n-1)
    for _ in range(max(0,u()-1)):n=u();p[0]+=n
    for _ in range(max(0,u()-1)):p[0]+=1;u()
    for _ in range(max(0,u()-1)):[u() for _ in range(u())]
    M=[None];mk={}
    for _ in range(max(0,u()-1)):
        k=v[p[0]];p[0]+=1
        if k in(7,13):M.append((u(),u()))
        elif k in(15,16):u();M.append(None)
        elif k in(17,18):M.append(None)
        elif k in(9,14):u();u();M.append(None)
        elif k in(27,28):u();M.append(None)
        elif k==29:u();[u() for _ in range(u())];M.append(None)
        else:raise ValueError(k)
    for _ in range(u()):
        n=u();u();[u() for _ in range(n)];u();f=v[p[0]];p[0]+=1
        if f&8:
            for _ in range(u()):u();p[0]+=1
        if f&128:[u() for _ in range(n)]
    for _ in range(u()):u();[u() for _ in range(2*u())]
    fix=[]                                        # (start,end,class index)
    def traits():
        for _ in range(u()):
            u();k=v[p[0]];p[0]+=1;a=k>>4;k&=15
            if k in(0,6):
                u();u()
                if u():p[0]+=1
            else:
                u();s=p[0];c=u()
                if k==4:fix.append((s,p[0],c))
            if a&4:[u() for _ in range(u())]
    nc=u();I=[];C=[];names=[]
    for _ in range(nc):
        s=p[0];n=u();b=u();f=v[p[0]];p[0]+=1
        if f&8:u()
        [u() for _ in range(u())];u();traits();I.append((s,p[0]));names.append((M[n],M[b]))
    for _ in range(nc):s=p[0];u();traits();C.append((s,p[0]))
    assert not fix
    where={n:i for i,(n,_) in enumerate(names)};order=[];seen=set()
    def go(i):
        if i in seen:return
        seen.add(i);b=where.get(names[i][1])
        if b is not None:go(b)
        order.append(i)
    for i in range(nc):go(i)
    if order==list(range(nc)):return v
    new={o:i for i,o in enumerate(order)}
    out=v[:I[0][0]]+b''.join(v[a:b] for a,b in(I[i] for i in order))+b''.join(v[a:b] for a,b in(C[i] for i in order));last=p[0]
    for _ in range(u()):u();traits()
    B=[]
    for _ in range(u()):
        for _ in range(5):u()
        ls=p[0];n=u();s=p[0];p[0]=s+n;q,j=newclasses(v,s,s+n)
        if q:B.append((ls,s,s+n,q,j))
        for _ in range(u()):[u() for _ in range(5)]
        traits()
    assert p[0]==len(v)
    ed=[(s,e,enc(new[c])) for s,e,c in fix]
    for ls,s,e,q,j in B:
        body=b'';k=s
        for a,b,in q:
            c=0
            for t,x in enumerate(v[a:b]):c|=(x&127)<<7*t
            body+=v[k:a]+enc(new[c]);k=b
        body+=v[k:e];assert not j or len(body)==e-s;ed.append((ls,e,enc(len(body))+body))
    for s,e,x in sorted(ed):out+=v[last:s]+x;last=e
    return out+v[last:]

def scripts(v):
    """[[(kind byte position, class index start, end, class name)]] for each script, by walking the block once more"""
    h=v.index(b'\0',4)+1;p=[h+4]
    def u():
        r=k=0
        while 1:
            c=v[p[0]];p[0]+=1;r|=(c&127)<<k;k+=7
            if c<128:return r
    [u() for _ in range(max(0,u()-1))];[u() for _ in range(max(0,u()-1))];n=u();p[0]+=8*max(0,n-1);S=[b'']
    for _ in range(max(0,u()-1)):n=u();S.append(v[p[0]:p[0]+n]);p[0]+=n
    N=[0]
    for _ in range(max(0,u()-1)):p[0]+=1;N.append(u())
    for _ in range(max(0,u()-1)):[u() for _ in range(u())]
    M=[b'']
    for _ in range(max(0,u()-1)):
        k=v[p[0]];p[0]+=1
        if k in(7,13):a=u();M.append(S[N[a]]+b':'+S[u()])
        elif k in(15,16):M.append(S[u()])
        elif k in(17,18):M.append(b'')
        elif k in(9,14):u();u();M.append(b'')
        elif k in(27,28):u();M.append(b'')
        elif k==29:u();[u() for _ in range(u())];M.append(b'')
    for _ in range(u()):
        n=u();u();[u() for _ in range(n)];u();f=v[p[0]];p[0]+=1
        if f&8:
            for _ in range(u()):u();p[0]+=1
        if f&128:[u() for _ in range(n)]
    for _ in range(u()):u();[u() for _ in range(2*u())]
    def traits(out=None):
        for _ in range(u()):
            nm=u();kp=p[0];k=v[kp];p[0]+=1;a=k>>4;k&=15
            if k in(0,6):
                u();u()
                if u():p[0]+=1
            else:
                u();s=p[0];u()
                if k==4 and out is not None:out.append((kp,s,p[0],M[nm]))
            if a&4:[u() for _ in range(u())]
    nc=u()
    for _ in range(nc):
        u();u();f=v[p[0]];p[0]+=1
        if f&8:u()
        [u() for _ in range(u())];u();traits()
    for _ in range(nc):u();traits()
    R=[]
    for _ in range(u()):u();o=[];traits(o);R.append(o)
    return R

def unseal(v):
    """[[(kind byte position, class index start, end, class name)]] for each script, by walking the block once more"""
    h=v.index(b'\0',4)+1;p=[h+4]
    def u():
        r=k=0
        while 1:
            c=v[p[0]];p[0]+=1;r|=(c&127)<<k;k+=7
            if c<128:return r
    [u() for _ in range(max(0,u()-1))];[u() for _ in range(max(0,u()-1))];n=u();p[0]+=8*max(0,n-1);S=[b'']
    for _ in range(max(0,u()-1)):n=u();S.append(v[p[0]:p[0]+n]);p[0]+=n
    N=[0]
    for _ in range(max(0,u()-1)):p[0]+=1;N.append(u())
    for _ in range(max(0,u()-1)):[u() for _ in range(u())]
    M=[b'']
    for _ in range(max(0,u()-1)):
        k=v[p[0]];p[0]+=1
        if k in(7,13):a=u();M.append(S[N[a]]+b':'+S[u()])
        elif k in(15,16):M.append(S[u()])
        elif k in(17,18):M.append(b'')
        elif k in(9,14):u();u();M.append(b'')
        elif k in(27,28):u();M.append(b'')
        elif k==29:u();[u() for _ in range(u())];M.append(b'')
    for _ in range(u()):
        n=u();u();[u() for _ in range(n)];u();f=v[p[0]];p[0]+=1
        if f&8:
            for _ in range(u()):u();p[0]+=1
        if f&128:[u() for _ in range(n)]
    for _ in range(u()):u();[u() for _ in range(2*u())]
    def traits(out=None):
        for _ in range(u()):
            nm=u();kp=p[0];k=v[kp];p[0]+=1;a=k>>4;k&=15
            if k in(0,6):
                u();u()
                if u():p[0]+=1
            else:
                u();s=p[0];u()
                if k==4 and out is not None:out.append((kp,s,p[0],M[nm]))
            if a&4:[u() for _ in range(u())]
    nc=u();F=[]
    for _ in range(nc):
        u();u();f=v[p[0]];F.append(p[0]);p[0]+=1
        if f&8:u()
        [u() for _ in range(u())];u();traits()
    w=bytearray(v)
    for i in F:w[i]&=0xfe
    return bytes(w)
def dedupe(v,seen):
    """A class an earlier movie already gave the player is renamed here, so every use finds the first one, as in the game."""
    h=v.index(b'\0',4)+1;p=[h+4]
    def u():
        r=k=0
        while 1:
            c=v[p[0]];p[0]+=1;r|=(c&127)<<k;k+=7
            if c<128:return r
    [u() for _ in range(max(0,u()-1))];[u() for _ in range(max(0,u()-1))];n=u();p[0]+=8*max(0,n-1);S=[b''];s0=p[0];ns=u();s1=p[0]
    for _ in range(max(0,ns-1)):n=u();S.append(v[p[0]:p[0]+n]);p[0]+=n
    sE=p[0];N=[0]
    for _ in range(max(0,u()-1)):p[0]+=1;N.append(u())
    for _ in range(max(0,u()-1)):[u() for _ in range(u())]
    m0=p[0];nm=u();m1=p[0];M=[b''];Q=[None]
    for _ in range(max(0,nm-1)):
        k=v[p[0]];p[0]+=1;q=None
        if k in(7,13):a=u();b=u();M.append(S[N[a]]+b':'+S[b]);q=(k,a,b)
        elif k in(15,16):M.append(S[u()])
        elif k in(17,18):M.append(b'')
        elif k in(9,14):u();u();M.append(b'')
        elif k in(27,28):u();M.append(b'')
        elif k==29:u();[u() for _ in range(u())];M.append(b'')
        Q.append(q)
    mE=p[0]
    for _ in range(u()):
        n=u();u();[u() for _ in range(n)];u();f=v[p[0]];p[0]+=1
        if f&8:
            for _ in range(u()):u();p[0]+=1
        if f&128:[u() for _ in range(n)]
    for _ in range(u()):u();[u() for _ in range(2*u())]
    def traits(out=None):
        for _ in range(u()):
            a0=p[0];i=u();a1=p[0];k=v[p[0]];p[0]+=1;a=k>>4;k&=15
            if k in(0,6):
                u();u()
                if u():p[0]+=1
            else:
                u();u()
                if k==4 and out is not None:out.append((a0,a1,i))
            if a&4:[u() for _ in range(u())]
    nc=u();I=[]
    for _ in range(nc):
        a0=p[0];i=u();I.append((a0,p[0],i));u();f=v[p[0]];p[0]+=1
        if f&8:u()
        [u() for _ in range(u())];u();traits()
    for _ in range(nc):u();traits()
    T=[];init={}
    for _ in range(u()):o=[];m=u();traits(o);T+=o;init[m]=[i for *_q,i in o]
    names={M[i] for *_q,i in I};dup={i for *_q,i in I if M[i] in seen}|{i for *_q,i in T if M[i] in seen};seen|=names
    if not dup:return v
    new={};addS=b'';addM=b''
    for j,i in enumerate(sorted(dup)):
        k,a,b=Q[i];x=S[b]+b'__%d'%len(seen);addS+=enc(len(x))+x;addM+=bytes([k])+enc(a)+enc(ns+j);new[i]=nm+j
    ed=[(s0,s1,enc(ns+len(dup))),(sE,sE,addS),(m0,m1,enc(nm+len(dup))),(mE,mE,addM)]+[(a,b,enc(new[i])) for a,b,i in I+T if i in dup]
    for _ in range(u()):
        m=u();[u() for _ in range(4)];ls=p[0];n=u();s=p[0];e=s+n;p[0]=e
        if m in init and dup&set(init[m]):
            i=s;out=[];jump=False;fp=None
            def sk(i):
                while v[i]&128:i+=1
                return i+1
            while i<e:
                o=v[i];j=i;i+=1
                if o==0x5d:fp=(i,sk(i));i=sk(i)
                elif o==0x68:
                    q=i;r=0
                    while 1:
                        c=v[i];r|=(c&127)<<7*(i-q);i+=1
                        if c<128:break
                    if r in dup:out+=([(*fp,enc(new[r]))] if fp else [])+[(q,i,enc(new[r]))]
                    fp=None
                elif o in O1:i=sk(i)
                elif o in O2:i=sk(sk(i))
                elif o==0x24:i+=1
                elif 0x0c<=o<=0x1a:i+=3;jump=True
                elif o==0xef:i+=1;i=sk(i);i+=1;i=sk(i)
            assert not jump;c=b'';k=s
            for a,b,x in out:c+=v[k:a]+x;k=b
            c+=v[k:e];ed.append((ls,e,enc(len(c))+c))
        for _ in range(u()):[u() for _ in range(5)]
        traits()
    out=b'';last=0
    for s,e,x in sorted(ed,key=lambda t:(t[0],t[1])):out+=v[last:s]+x;last=e
    return out+v[last:]
