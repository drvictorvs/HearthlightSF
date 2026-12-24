"""Run the core loading screen's own script in Ruffle with made-up data"""
import sys;sys.path[:0]=['/work/core/hl']
import lstest as T,pcode as P,loadcore as LC,textwrap,os
def fake(path,out,state):
    d,_=T.S[state] if state in T.S else state
    b,A=P.bodies(path);e=P.export(path,'scaleform.gfx.Extensions','/work/ffdec/pe')
    m=LC.by_trait(e.replace('trait getter','trait method'),'visibleRect') if False else None
    L=e.split('\n');i=next(i for i,l in enumerate(L) if 'trait getter' in l and '"visibleRect")' in l);s=next(j for j in range(i,len(L)) if L[j].strip()=='method');ind=len(L[s])-len(L[s].lstrip());z=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind)
    m=textwrap.dedent('\n'.join(L[s:z+1]))
    R='findpropstrict QName(PackageNamespace("flash.geom"),"Rectangle")\npushbyte 0\npushbyte 0\npushshort 1920\npushshort 1080\nconstructprop QName(PackageNamespace("flash.geom"),"Rectangle"), 4\nreturnvalue'
    x=[l.strip() for l in m.split('\n')];c=x.index('code');en=next(j for j in range(c,len(x)) if x[j].startswith('end ; code'));k=next((j for j in range(c+1,en) if x[j].startswith('findpropstrict') or x[j].startswith('getlex') or x[j].startswith('finddef')),c+1)
    m='\n'.join(x[:k]+R.split('\n')+x[en:])+'\n'
    P.replace(path,out+'.t','scaleform.gfx.Extensions',[(b[('Extensions$','get visibleRect')],m)])
    t=P.export(path,'LoadingMenu','/work/ffdec/pc');L=t.split('\n');idx=[i for i,l in enumerate(L) if l.strip()=='method'];s=idx[1];ind=len(L[s])-len(L[s].lstrip());z=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind)
    c=[l.strip() for l in L[s:z+1]];r=max(i for i,l in enumerate(c) if l=='returnvoid')
    add=['getlocal0','pushbyte 64','pushbyte 36','callpropvoid QName(PackageNamespace(""),"SetSafeRect"), 2','getlocal0','findpropstrict QName(PackageNamespace("Shared.AS3.Data"),"FromClientDataEvent")','findpropstrict QName(PackageNamespace("Shared.AS3.Data"),"UIDataFromClient")',T.obj(d),'constructprop QName(PackageNamespace("Shared.AS3.Data"),"UIDataFromClient"), 1','constructprop QName(PackageNamespace("Shared.AS3.Data"),"FromClientDataEvent"), 1','callpropvoid QName(PrivateNamespace(null,"13"),"OnLoadingMenuDataUpdate"), 1']
    c='\n'.join(c[:r]+add+c[r:])+'\n';import re;c=re.sub(r'maxstack \d+','maxstack 160',c)
    up=LC.by_trait(t,'OnLoadingMenuDataUpdate').replace('"$$Level ','"Level ')
    P.replace(out+'.t',out,'LoadingMenu',[(b[('LoadingMenu','<init>')],c),(b[('LoadingMenu','OnLoadingMenuDataUpdate')],up)]);os.remove(out+'.t')
if __name__=='__main__':
    N=sys.argv[2].split(',')
    for n in N:fake(sys.argv[1],'/work/ruffle/ls/k%s.swf'%n,n)
    T.shoot(['k'+n for n in N])
