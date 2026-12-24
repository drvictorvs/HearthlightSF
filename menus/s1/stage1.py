import sys,os,traceback; sys.path.insert(0,'/work/core/s1')
import theme,lettering,upper
from movie import *
V=Path('/work/input/mods/Vanilla Interface/interface'); OUT=Path('/work/core/live/Interface'); OUT.mkdir(parents=True,exist_ok=True)
def keep(b):
    s=upper.spans(b)
    for i,n in s:b=b[:i]+b'\x02'*n+b[i+n:]
    return b,len(s)
lettering.preserve_case=keep
two=lambda f:[f.replace('.','_lrg.'),f]
FILES=[]
for f in 'hudmenu.gfx hudrolloveractivationwidget.gfx hudrolloverwidget.gfx inventorymenu.swf containermenu.swf bartermenu.swf armorcraftingmenu.swf drugscraftingmenu.swf foodcraftingmenu.swf industrialcraftingmenu.swf weaponscraftingmenu.swf spaceshipeditormenu.swf spaceshipeditormenu_assetlibrary2.swf workshopmenu.swf workshopsharedassets.swf missionmenu.swf shipcrewmenu.swf favoritesmenu.swf spaceshiphudmenu.swf shieldthrottlecomponent.swf dialoguemenu.swf shipdialoguemenu.swf hudmessagesmenu.gfx chargenmenu.swf powersmenu.swf skillsmenu.swf spaceshipinfomenu.swf playerhudcomponents.gfx'.split():FILES+=two(f)
FILES+='galaxystarmapmenu.swf planetinfocard.swf systeminfopanel.swf gravjumpcomponent.swf mainmenu.swf loadingmenu.swf fadermenu.swf'.split()
if __name__=='__main__':
    for f in sys.argv[1:] or FILES:
        src=(V/f).read_bytes()
        try:d,st,tex=theme.rewrite(src,f)
        except Exception as e:print('FAIL',f,repr(e)[:150]);traceback.print_exc(limit=-1);continue
        if d is None:d=src
        (OUT/f).write_bytes(d);print(f,len(src),len(d),st,sorted(tex))
