"""Skill Menu UI Overhaul with sample data: skillmenu.py out.png file.swf [steps...]"""
import sys;sys.path[:0]=['/work/bench','/work/core','/work/core/hl','/work/core/s1','/work/core/font']
from boards_data import *
from try_ import go
import fresh,shutil,os
SK["PlayerData"].update(fLevelXP=5400,fNextLevelXP=9000)
TXT=['Unarmed attacks do 25% more damage. 25% less O2 used when using a power attack.','Unarmed attacks do 50% more damage. 50% less O2 used when using a power attack.','Unarmed attacks do 75% more damage. While in a fist fight, running consumes significantly less O2.','Unarmed attacks do 100% more damage and have a chance to stagger the target, while blocked hits cost less O2 than before.','Everything above, and a knocked down target stays down longer.']
for p in PH+SO:
    n=p['uRankCount'];r=p['uRank'];p['RankDataA']=[dict(sDescription=TXT[i%5],bLocked=i>=r and p['sName']!='Fitness') for i in range(n)]
    p['RequirementsA']=[dict(text='Knock out 20 enemies in a fist fight.',uCurrentRepetitions=13,uMaxRepetitions=20)]
for p in PH+SO:p['sDescription']=p.get('sDescription') or 'Strike harder with your fists and tire less in a fist fight.'
if os.environ.get('FULL'):                                    # a finished first tier, for the prestige button
    for p in PH[:5]:p['uRank']=p['uRankCount']
out,p=sys.argv[1:3];fresh.go(p,'/work/bench/_sk.swf');W=int(os.environ.get('WAIT','9000'));steps=eval(sys.argv[3]) if len(sys.argv)>3 else (1,)
go('core','skillsmenu.swf',SK,out,steps=steps,over={'skillsmenu.swf':'/work/bench/_sk.swf','skillpatches.swf':'/work/bench/skillpatches_fix.swf','skillsmenuredesign.ini':'/work/input/mods/Skill Menu UI Overhaul/Interface/SkillsMenuRedesign.ini'},bg='transparent',wait=W)
