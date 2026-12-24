"""Edit single methods of a movie's script: P-code out and back in through JPEXS FFDec, then only the DoABC tag is taken over."""
import sys,re,os,subprocess,textwrap
sys.path[:0]=['/work/core/hl','/work/core/s1']
JAR='/work/ffdec/app/ffdec-cli.jar'
def bodies(path):
    """{(class, method name): index in the method body table}"""
    src=open('/work/core/hl/mm.py').read();ns={'__name__':'x'};a=sys.argv;sys.argv=['x',path]
    s=src[:src.index("hd,ts=unpack(")]+"\nhd,ts=unpack(open(%r,'rb').read())\n"%path+src[src.index("A=m.ABC("):src.index("for k,(c,n) in A.methods.items(")]
    exec(s,ns);sys.argv=a;A=ns['A'];return {A.methods[k]:i for i,k in enumerate(A.body) if k in A.methods},A
def export(path,cls,out):
    os.makedirs(out,exist_ok=True);subprocess.run(['java','-Xmx3g','-jar',JAR,'-format','script:pcode','-selectclass',cls,'-export','script',out,path],capture_output=True,check=True)
    for r,_,F in os.walk(out):
        for f in F:
            if f==cls.split('.')[-1]+'.pcode':return open(os.path.join(r,f),encoding='utf-8').read()
def method(text,name):
    """the 'method ... end ; method' block of one named method"""
    L=text.split('\n');i=next(i for i,l in enumerate(L) if l.strip()=='name "%s"'%name);s=i
    while L[s].strip()!='method':s-=1
    ind=len(L[s])-len(L[s].lstrip());e=i
    while not(L[e].strip()=='end ; method' and len(L[e])-len(L[e].lstrip())==ind):e+=1
    return textwrap.dedent('\n'.join(L[s:e+1]))+'\n'
def replace(src,dst,cls,items,tmp='/work/ffdec/w'):
    """items: [(body index, text)]"""
    a=[]
    for i,t in items:
        f=f'{tmp}/b{i}.pcode';open(f,'w',encoding='utf-8').write(t);a+=[cls,f,str(i)]
    r=subprocess.run(['java','-Xmx3g','-jar',JAR,'-replace',src,dst]+a,capture_output=True,text=True);t=(r.stdout+r.stderr);t='\n'.join(l for l in t.split('\n') if not l.startswith('Picked up'));
    if r.returncode or 'rror' in t:raise SystemExit(t)
    return t
if __name__=='__main__':
    p=sys.argv[1];b,A=bodies(p)
    for k,i in b.items():
        if k[0] and k[0].startswith('LoadingMenu'):print(i,k)
