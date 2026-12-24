import sys,glob,collections,importlib.util
sys.path.insert(0,'/work/core/s1');from movie import *
sp=importlib.util.spec_from_file_location('avm','/work/core/hl/abc.py');avm=importlib.util.module_from_spec(sp);sp.loader.exec_module(avm)
OPS={0xd0:0,0x66:'u',0x61:'u',0x62:'u',0xd1:0}
def rd(b,i):
    n=k=0
    while True:
        v=b[i];i+=1;n|=(v&127)<<k;k+=7
        if v<128:return n,i
def hits(A,p,l):
    """offsets of: this.<X>.transform.colorTransform = local1, for the two key clips"""
    b=A.b;out=[]
    for i in range(p,p+l):
        if b[i]!=0xd0 or b[i+1]!=0x66:continue
        n,j=rd(b,i+2)
        if n>=len(A.mn) or A.mn[n][0] not in('PCButtonInstance_mc','ConsoleButtonInstance_mc'):continue
        if b[j]!=0x66:continue
        m,j2=rd(b,j+1)
        if A.mn[m][0]!='transform' or b[j2]!=0xd1 or b[j2+1]!=0x61:continue
        q,j3=rd(b,j2+2)
        if A.mn[q][0]=='colorTransform':out.append((i,j3,A.mn[n][0]))
    return out
if __name__=='__main__':
    res=collections.Counter()
    for f in sorted(glob.glob(sys.argv[1])):
        if not f.endswith(('swf','gfx')):continue
        try:h,ts=unpack(open(f,'rb').read())
        except AssertionError:continue
        for t,b,_ in ts:
            if t==82:
                try:A=avm.ABC(b)
                except Exception as e:print(f.split('/')[-1],'ABC?',repr(e));continue
                r=A.find('MinimalButton','UpdateColor')
                use=[n for n in A.mn if n[0]=='ButtonColor']
                print(f.split('/')[-1],[(x[2],hits(A,x[1],x[2])) for x in r],'ButtonColor name' if use else '')
