import os,zlib,hashlib
def norm(p):
    b=open(p,'rb').read()
    if b[:3] in(b'CWS',b'CFX'):return b[:1]+b[3:4]+hashlib.sha1(zlib.decompress(b[8:])).digest()
    return hashlib.sha1(b).digest()
def tree(d):return {os.path.relpath(os.path.join(a,f),d).replace(os.sep,'/'):os.path.join(a,f) for a,_,x in os.walk(d) for f in x}
C=tree('/work/core/pkg');M=tree('/work/pub/m')
if __name__=='__main__':
    for r,T in(('r1',C),('r2',M)):
        R=tree('/work/core/'+r);bad=[k for k in R if 'Interface/'+k not in T or norm(R[k])!=norm(T['Interface/'+k])];print(r,len(R),'unlike the package:',bad)
    d=sorted(k for k in set(C)|set(M) if k not in C or k not in M or norm(C[k])!=norm(M[k]))
    print(len(d));[print(('C ' if k in C else '- ')+('M ' if k in M else '- ')+k) for k in d]
