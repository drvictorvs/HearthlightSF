"""StarUI Workbench keeps the theme's colours: python3 benches.py dir (in place), after steady.py.
StarUI paints a whole bench over when its settings name another colour than the one it knows as the bench's own: it multiplies plates, key hints and lines
by the difference and fills the panels with one colour. On themed pictures that made orange wood and flat panels. Here StarUI learns the theme's five colours
as the benches' own (the same five that the settings file names), so it has nothing to paint over and still writes its lists in them."""
import sys,os,re,shutil;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import pcode as P,night as N
from textwrap import dedent
OURS={(179,85,44):(236,166,101),(149,153,123):(216,194,152),(37,164,186):(143,200,200),(64,144,86):(178,194,144),(183,183,183):(234,210,188)}
CLS='M8r.Starfield.Model.BenchConfig';FN='getVanillaBenchColorWeapons'
def text(t,name):
    L=t.split('\n');i=next(i for i,l in enumerate(L) if l.strip().startswith('trait method') and '"%s")'%name in l);s=next(j for j in range(i,len(L)) if L[j].strip()=='method');n=len(L[s])-len(L[s].lstrip());e=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==n);return dedent('\n'.join(L[s:e+1]))+'\n'
def bench(p):
    b,_=P.bodies(p);m=text(P.export(p,CLS,'/work/ffdec/benches'),FN);n=0
    for a,c in OURS.items():
        hit=list(re.finditer(r'(?m)^(\s*)push(?:byte|short) %d\n\s*push(?:byte|short) %d\n\s*push(?:byte|short) %d$'%a,m));assert hit,(p,a);h=hit[-1];m=m[:h.start()]+'\n'.join(h[1]+'pushshort %d'%v for v in c)+m[h.end():];n+=1
    P.replace(p,p+'.t',CLS,[(b[(CLS.split('.')[-1]+'$',FN)],m)]);os.replace(p+'.t',p)
    return n,N.constants(p,{a[0]<<16|a[1]<<8|a[2]:c[0]<<16|c[1]<<8|c[2] for a,c in OURS.items()})
if __name__=='__main__':
    D=sys.argv[1].rstrip('/')+'/'
    for f in sorted(os.listdir(D)):
        if re.match(r'(armor|drugs|food|industrial|weapons)craftingmenu(_lrg)?\.swf$',f):print(f,*bench(D+f),flush=True)
