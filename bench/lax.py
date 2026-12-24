"""Bench only: the game lets a colour be set to nothing and a clip be removed that is not there; the test player does not."""
import sys;sys.path.insert(0,'/work/bench')
from bench import *
CELL='updateBase'
CT='findpropstrict QName(PackageNamespace("flash.geom"),"ColorTransform")\nconstructprop QName(PackageNamespace("flash.geom"),"ColorTransform"), 0'
def nonull(m):
    m=re.sub(r'(?m)^(\s*)pushnull$(?!\n\s*coerce QName\(PackageNamespace\("__AS3__|\n\s*coerce TypeName|\n\s*coerce QName\(PackageNamespace\(""\),"Object")',lambda q:'\n'.join(q[1]+l for l in CT.split('\n')),m);return re.sub(r'maxstack (\d+)',lambda q:'maxstack %d'%(int(q[1])+2),m)
def early(m):i=m.index('pushscope\n')+10;return m[:i]+'returnvoid\n'
def edit(src,dst,L):
    """L: [(class path, method, function on its P-code, kind)]"""
    b,A=P.bodies(src);cur=src;tmp=dst+'.t'
    for n,(cls,name,fn,*k) in enumerate(L):
        t=P.export(cur,cls,'/work/ffdec/lx%d'%n);short=cls.split('.')[-1];ctor=name==short
        if ctor:m=method_text_ctor(t)
        else:m=method_text(t,name,k[0] if k else 'trait method')
        key=(short,name) if (short,name) in b else (short+'$',name) if (short+'$',name) in b else next(q for q in b if q[0] and q[0].rstrip('$')==short and str(q[1]).split(' ')[-1]==name)
        x=fn(m)
        if x.rstrip().endswith('returnvoid'):       # cut short: close the block again
            x=x+m[m.index('end ; code'):] if 'end ; code' in m else x
        P.replace(cur,tmp,cls,[(b[key],x)]);shutil.copyfile(tmp,dst);cur=dst
    if os.path.exists(tmp):os.remove(tmp)
def method_text_ctor(t):
    L=t.split('\n');i=next(i for i,l in enumerate(L) if l.strip()=='iinit');s=next(j for j in range(i,len(L)) if L[j].strip()=='method') if i is not None else 0
    ind=len(L[s])-len(L[s].lstrip());e=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind);return textwrap.dedent('\n'.join(L[s:e+1]))+'\n'
def act(src,dst):
    edit(src,dst,[('M8r.Starfield.Service.HudCardFix','fixColors',nonull),('M8r.Starfield.Service.HudCardFix','SetItemData',nonull),('M8r.Starfield.Component.LootListEntry','applyRarityColor',nonull),('M8r.Starfield.Component.ColumnedList.CellBase','updateContent' if 0 else CELL,nonull),('M8r.Starfield.Mod.ModRollActi','updateDoorIcon',early)])
if __name__=='__main__':act(sys.argv[1],sys.argv[2])
