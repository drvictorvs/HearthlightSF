"""Tiny AVM2 reader: enough to find one method's code by class and name."""
import struct
class ABC:
    def __init__(s,b):
        s.b=b;s.i=0;i=b.index(b'\0',4)+1;s.i=i+4       # DoABC2: flags, name, then ABC
        u=s.u30;n=u();s.ints=[u() for _ in range(max(n-1,0))];n=u();[u() for _ in range(max(n-1,0))]
        n=u();s.i+=8*max(n-1,0);n=u();s.str=['']
        for _ in range(max(n-1,0)):
            l=u();s.str.append(b[s.i:s.i+l].decode('utf8','replace'));s.i+=l
        n=u();s.ns=[(0,0)]
        for _ in range(max(n-1,0)):k=b[s.i];s.i+=1;s.ns.append((k,u()))
        n=u();s.nss=[()]
        for _ in range(max(n-1,0)):c=u();s.nss.append(tuple(u() for _ in range(c)))
        n=u();s.mn=[('*',)]
        for _ in range(max(n-1,0)):
            k=b[s.i];s.i+=1
            if k in(7,13):a=u();c=u();s.mn.append((s.str[c],))
            elif k in(15,16):s.mn.append((s.str[u()],))
            elif k in(17,18):s.mn.append(('?',))
            elif k in(9,14):c=u();u();s.mn.append((s.str[c],))
            elif k in(27,28):u();s.mn.append(('[]',))
            elif k==29:q=u();c=u();[u() for _ in range(c)];s.mn.append(('<%d>'%q,))
            else:raise ValueError(k)
        n=u()
        for _ in range(n):
            pc=u();u();[u() for _ in range(pc)];u();fl=b[s.i];s.i+=1
            if fl&8:
                c=u()
                for _ in range(c):u();s.i+=1
            if fl&128:[u() for _ in range(pc)]
        n=u()
        for _ in range(n):
            u();c=u();[u() for _ in range(2*c)]
        nc=u();s.methods={};s.super={};inst=[]
        for _ in range(nc):
            nm=s.mn[u()][0];sp=s.mn[u()][0];fl=b[s.i];s.i+=1
            if fl&8:u()
            c=u();[u() for _ in range(c)];ii=u();s.super[nm]=sp;inst.append(nm);s.methods[ii]=(nm,'<init>');s.traits(nm)
        for j in range(nc):u();s.traits(inst[j]+'$')
        n=u()
        for _ in range(n):u();s.traits('script')
        n=u();s.body={}
        for _ in range(n):
            m=u();st=u();lo=u();u();u();l=u();p=s.i;s.i+=l;e=u()
            for _ in range(e):[u() for _ in range(5)]
            s.traits(None);s.body[m]=(p,l,st,e)
        assert s.i==len(b),(s.i,len(b))
    def u30(s):
        n=k=0
        while True:
            v=s.b[s.i];s.i+=1;n|=(v&127)<<k;k+=7
            if v<128:return n
    def traits(s,cls):
        u=s.u30
        for _ in range(u()):
            nm=s.mn[u()][0];k=s.b[s.i];s.i+=1;t=k&15
            if t in(0,6):
                u();u();v=u()
                if v:s.i+=1
            elif t in(1,2,3):u();m=u();s.methods[m]=(cls,('get ','set ')[t-2]+nm if t in(2,3) else nm)
            else:u();u()
            if k&64:[u() for _ in range(u())]
    def find(s,cls,name):
        return [(m,)+s.body[m] for m,(c,n) in s.methods.items() if c==cls and n==name and m in s.body]
