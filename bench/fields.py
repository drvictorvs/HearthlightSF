"""Fields of Expertise with made-up levels and bonuses: fields.py in.swf out.swf. The menu gets a class that answers in place of the mod's plugin; then use skillmenu.py.
QUEUE=4 shows a prestige of that category as already queued."""
import sys,os,subprocess,re;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import pcode as P
from tint3 import unpack,pack
from benches import text
src,dst=sys.argv[1:3];F=os.environ.get('FLEX','/work/flex/lib/flex_sdk');PG=os.environ.get('PLAYERGLOBAL','/work/flex/playerglobal.swc');W='/work/tmp/fields/';os.makedirs(W,exist_ok=True)
subprocess.run(['java','-Xmx1g','-jar',F+'/lib/mxmlc.jar','+flexlib='+F+'/frameworks','-load-config=','-external-library-path='+PG,'-library-path=','-source-path=/work/bench','-static-link-runtime-shared-libraries=true','-debug=false','-target-player=11.1.0','-swf-version=14','-output',W+'b.swf','/work/bench/HearthlightBench.as'],check=True,capture_output=True)
abc=[b for t,b,_ in unpack(open(W+'b.swf','rb').read())[1] if t==82]
b,_=P.bodies(src);t=P.export(src,'SkillsMenu','/work/ffdec/fields');m=text(t,'RdReadPlayer').split('\n')      # the first method that asks the plugin
i=next(i for i,l in enumerate(m) if l.strip()=='pushscope')+1
m[i:i]=['getlocal0','getlex QName(PackageNamespace(""),"HearthlightBench")','getproperty QName(PackageNamespace(""),"points")','setproperty QName(PackageNamespace(""),"SkillsCatGetPoints")']
if os.environ.get('QUEUE'):m[i:i]=['getlocal0','pushbyte '+os.environ['QUEUE'],'setproperty QName(PrivateNamespace("SkillsMenu"),"RdPrPending")']
P.replace(src,dst,'SkillsMenu',[(b[('SkillsMenu','RdReadPlayer')],'\n'.join(m))])
d=open(dst,'rb').read();hd,ts=unpack(d);r=[]
for c,x,h in ts:
    r.append(h+x)
    if c==82 and abc:r+=[(82<<6|63).to_bytes(2,'little')+len(a).to_bytes(4,'little')+a for a in abc];abc=None
open(dst,'wb').write(pack(d,hd,r))
