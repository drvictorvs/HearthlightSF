"""python3 badge.py skillsmenu.swf ... (in place). The outline of a skill badge under the pointer turns amber, and the glow of one that is ready for its next rank green.
Both are blue in skillpatches.swf, the game's library of badges, and the plate with the badge's name is grey: it turns to brass. Here the skill menu's own class for a badge colours all three, so that library stays as it is."""
import sys,os;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import pcode as P
from textwrap import dedent
CLS='PatchClip';TONE={'SkillHighlight_mc':(0,0,0,255,190,92),'Highlight_mc':(0,0,0,143,208,110),'SkillNameplate_mc':(1.22,.96,.64,0,0,0)}
def ctor(t):
    """the constructor: the method that switches the outline off"""
    L=t.split('\n');k=next(i for i,l in enumerate(L) if '"SkillHighlight_mc"' in l and L[i+1].strip()=='pushfalse');s=max(j for j in range(k) if L[j].strip()=='method');n=len(L[s])-len(L[s].lstrip());e=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==n);return dedent('\n'.join(L[s:e+1]))+'\n'
def run(p):
    b,_=P.bodies(p);m=ctor(P.export(p,CLS,'/work/ffdec/badge'));assert m.count('returnvoid')==1 and 'ColorTransform' not in m
    x=''.join('getlocal0\ngetproperty QName(PackageNamespace(""),"%s")\ngetproperty QName(PackageNamespace(""),"transform")\nfindpropstrict QName(PackageNamespace("flash.geom"),"ColorTransform")\npushdouble %s\npushdouble %s\npushdouble %s\npushbyte 1\npushshort %d\npushshort %d\npushshort %d\npushbyte 0\nconstructprop QName(PackageNamespace("flash.geom"),"ColorTransform"), 8\nsetproperty QName(PackageNamespace(""),"colorTransform")\n'%((n,)+c) for n,c in TONE.items())
    L=m.split('\n');k=next(i for i,l in enumerate(L) if l.strip()=='returnvoid');L[k:k]=x.strip().split('\n');i=next(i for i,l in enumerate(L) if l.strip().startswith('maxstack'));L[i]='maxstack %d'%max(12,int(L[i].split()[1]))
    P.replace(p,p+'.t',CLS,[(b[(CLS,'<init>')],'\n'.join(L))]);os.replace(p+'.t',p)
if __name__=='__main__':
    for p in sys.argv[1:]:run(p);print(os.path.basename(p))
