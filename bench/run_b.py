import sys;sys.path.insert(0,'/work/bench')
from boards_data import *
from try_ import go
import data as D
W=sys.argv[1]
if W=='ship':go('core','spaceshipinfomenu.swf',SHIP,'/work/bench/b_ship.png',bg='transparent',wait=7000)
if W=='skills':go('core','skillsmenu.swf',SK,'/work/bench/b_skills.png',over={'skillpatches.swf':'/work/bench/skillpatches_fix.swf'},bg='transparent',wait=9000)
if W=='main':go('core','mainmenu.swf',dict(MainMenuStateData=dict(uCurrentState=9,bUseLargeInterface=False,sVersionText='1.16.244',__d=900),MainMenuListData=dict(aMainMenuList=[dict(sActionText=t,sConfirmText='',text=t,uActionType=i,bDisabled=False) for i,t in enumerate(('Continue','New','Load','Settings','Creations','Credits','Quit'))],__d=1100),MainMenuGamerInfoData=dict(sGamerTag='Captain',sGamerIcon=''),MainMenuMOTDData=dict(bShowMessage=False),PEOData=dict(bShow=False)),'/work/bench/b_main.png',bg='transparent',wait=8000)
