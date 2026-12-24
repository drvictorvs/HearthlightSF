import json,os,shutil,collections
S={k.lower():v for k,v in json.load(open('/work/input/2026-12-21/cre/work/stacks.json')).items()}
M='/work/pub/m/Interface/';N='/work/core/new/Interface/';L='/work/core/live/Interface/';O='/work/core/pkg/Interface/'
MINE={'Transporter','Console 60fps'}
src=lambda f:[x[0] for x in S.get(f.lower(),[])]
from importlib import util
sp=util.spec_from_file_location('st','/work/core/s1/stage1.py');FILES=None
import re
t=open('/work/core/s1/stage1.py').read();a,b=re.findall(r"'([^']+)'\.split\(\)",t);FILES=[y for f in a.split() for y in(f.replace('.','_lrg.'),f)]+b.split()
if __name__=='__main__':
    shutil.rmtree('/work/core/pkg',ignore_errors=True);os.makedirs(O);plan={}
    for f in sorted(os.listdir(M)):
        if not f.endswith(('.swf','.gfx')):plan[f]='other';continue
        s=src(f);mods=[x for x in s if x not in('Game Data',)]
        if f.startswith('fonts_en'):plan[f]='open fonts';p=N+f
        elif f in FILES:
            plan[f]='rebuilt';p=N+f if os.path.exists(N+f) else L+f
        elif not mods:plan[f]='game';p=M+f
        elif set(mods)<=MINE:plan[f]='own';p=M+f
        else:plan[f]='LEFT OUT '+str(s);continue
        shutil.copyfile(p,O+f)
    c=collections.Counter(v.split('[')[0] for v in plan.values());print(c)
    for f,v in plan.items():
        if v not in('game','rebuilt'):print(f,'|',v,src(f))
    print('rebuilt though the game alone was the source:',[f for f in FILES if [x for x in src(f) if x!='Game Data']==[]])
    print('rebuilt, stage 2 used:',[f for f in FILES if not os.path.exists(N+f)])
    json.dump(plan,open('/work/core/plan.json','w'),indent=0)
