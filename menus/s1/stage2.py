import sys,traceback; sys.path.insert(0,'/work/core/s1')
import stage1 as S,theme,b22core as B,shutil
from movie import *
S.OUT.mkdir(parents=True,exist_ok=True)
def build(f):
    src=(S.V/f).read_bytes();d,st,tex=theme.rewrite(src,f);B.TEX[f]={k:v for k,v in tex.items()}
    if Path(f).stem.removesuffix('_lrg') in B.selected:d=B.rewrite22(d,f)
    if f.startswith('playerhud'):
        import gaugecore;d=gaugecore.gauges(d,int('_lrg' in f))
    return d
if __name__=='__main__':
    for f in sys.argv[1:] or S.FILES:
        try:d=build(f)
        except Exception as e:print('FAIL',f,repr(e)[:200]);traceback.print_exc(limit=-2);continue
        (S.OUT/f).write_bytes(d)
