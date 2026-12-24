import sys,json;sys.path.insert(0,'/work/bench')
from bench import *;import data as D
def go(ed,f,data,out,steps=(1,),wait=6000,texts={},bg='#3a3f40',**k):
    base=dict(ControlMapData=D.KEYS,PlatformData=D.PLAT);base.update(data);m=Menu(ed,f,base,'try',texts=texts,bg=bg,wait=wait,extra=['/work/bench/van'],first=True,**k);m.shoot(list(steps),out)
    L=[re.sub(r'\s+',' ',l)[:330] for l in m.logs if 'rror' in l and 'favicon' not in l and 'Failed to load' not in l];[print('  ',x.split('%c')[-1][:330]) for x in dict.fromkeys(L)];print(f,[a for a in m.asked if not a[1]][:6]);return m
if __name__=='__main__':
    for f in sys.argv[1:]:go('core',f,{},'/work/bench/try_%s.png'%f.split('.')[0])
