"""Methods of a big class as P-code text, without the indentation that makes ffdec's export huge"""
import sys,os,re,hashlib,pickle,subprocess,shutil;sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/bench']
import pcode as P
CD='/work/tmp/horizon/cache/';os.makedirs(CD,exist_ok=True);os.makedirs('/work/ffdec/w',exist_ok=True)
def methods(src,cls):
    """{name: text}; getters as 'get x'. Also '' -> lines of the class head"""
    key=CD+hashlib.sha1(open(src,'rb').read()+cls.encode()).hexdigest()+'.pk'
    if os.path.exists(key):return pickle.load(open(key,'rb'))
    d='/work/ffdec/exp_'+hashlib.sha1((src+cls).encode()).hexdigest()[:8];shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    subprocess.run(['java','-Xmx3g','-jar',P.JAR,'-format','script:pcode','-selectclass',cls,'-export','script',d,src],capture_output=True,check=True)
    f=next(os.path.join(r,x) for r,_,F in os.walk(d) for x in F if x==cls.split('.')[-1]+'.pcode');M={};name=None;cur=None
    for l in open(f,encoding='utf-8'):
        s=l.strip()
        m=re.match(r'trait (method|getter|setter) (?:QName|Multiname)\(.*"([^"]+)"\)$',s)
        if m:name={'method':'','getter':'get ','setter':'set '}[m[1]]+m[2]
        elif s in('iinit','cinit') or s.startswith(('iinit','cinit')):name=s
        if s=='method' and cur is None:cur=[];dep=0
        if cur is not None:
            cur.append(s)
            if s=='end ; method':
                if name:M.setdefault(name,'\n'.join(cur)+'\n')
                cur=None;name=None
    shutil.rmtree(d);pickle.dump(M,open(key,'wb'));return M
def setmany(src,dst,edits):
    """edits: {cls:{name:text}}; iinit text not supported"""
    b,_=P.bodies(src);cur=src
    for i,(cls,E) in enumerate(edits.items()):
        short=cls.split('.')[-1];it=[]
        for n,t in E.items():
            k=(short,n) if (short,n) in b else (short+'$',n);it.append((b[k],t))
        # the command line would get too long with hundreds of methods: in portions
        for j in range(0,len(it),150):
            o=dst+'.p%d_%d'%(i,j);P.replace(cur,o,cls,it[j:j+150])
            if cur!=src:os.remove(cur)
            cur=o
    if cur==src:shutil.copyfile(src,dst)
    else:os.replace(cur,dst)
def head(t,**k):
    for a,v in k.items():t=re.sub(r'(?m)^%s \d+'%a,'%s %d'%(a,v),t)
    return t
def first(t,code,ms=None):
    """code put in right after pushscope"""
    assert t.count('\npushscope\n')>=1;t=t.replace('\npushscope\n','\npushscope\n'+code+'\n',1)
    if ms:n=int(re.search(r'(?m)^maxstack (\d+)',t)[1]);t=head(t,maxstack=max(n,ms))
    return t
def body(t,code,ms=12,lc=None):
    """the whole code of a method is another one; its head stays"""
    L=t.split('\n');c=L.index('code');e=next(i for i,l in enumerate(L) if l.startswith('end ; code'));t='\n'.join(L[:c+1])+'\n'+code.strip()+'\n'+'\n'.join(x for x in L[e:] if 1)
    # tries of the old code would point into nothing
    t=re.sub(r'(?m)^try from .*\n','',t)
    t=head(t,maxstack=ms,maxscopedepth=max(8,int(re.search(r'maxscopedepth (\d+)',t)[1])))
    if lc:t=head(t,localcount=lc)
    return t
# Hearthlight's pen in P-code, and the use of a sprite's Graphics
INK='QName(PackageNamespace(""),"HearthlightInk")';PUB='QName(PackageNamespace(""),"%s")'
G=re.compile(r'^getproperty (?:Multiname|QName)\((?:PackageNamespace\(""\),)?"graphics"')
