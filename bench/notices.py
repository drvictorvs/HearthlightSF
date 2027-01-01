"""The short notices of the HUD: notices.py out_prefix [core|full]. Messages, a new mission, a place found and a level gained (hudmessagesmenu); hiding and an enemy's health (hudmenu)."""
import sys,os;sys.path[:0]=['/work/bench']
from try_ import go,re
import data as D
out=sys.argv[1];ed=sys.argv[2] if len(sys.argv)>2 else 'core';BG=os.environ.get('BG','#6e675c');R=os.environ.get('RUN','')
q=dict(uQuestID=7,uDisplayedQuestID=7,strQuestName='Further into the Unknown',strQuestLongName='',strObjectiveName='Talk to Noel at the Lodge',strObjectiveText='Talk to Noel at the Lodge',sText='Talk to Noel at the Lodge',uQuestType=1,iFaction=0,uFaction=0,bActiveQuest=True,bAlwaysUp=False,aRewards=[],bIsTimed=False,iObjectiveIndex=0,bShowObjectives=True,ObjectiveDataA=[dict(strObjectiveText='Talk to Noel at the Lodge',strText='Talk to Noel at the Lodge',uObjectiveID=10,uObjectiveUID=10,uID=10,uiObjectiveID=10,bCompleted=False,bFailed=False,bDormant=False,bComplete=False)],uObjectiveIndex=10)
T=dict(QuestUpdateData=dict(QuestUpdatesA=[dict(q,uType=3)],__d=1500),
 HUDMessageData=dict(bClearMessages=False,NextMessage=dict(sText='Med Pack added. (3)',sSound=''),__d=3600),
 HUDLocationData=dict(LocationsA=[dict(uCelestialType=0,sIconLinkageName='',uPoiType=1,sLocationName='Abandoned Mine',bDiscovered=True,sSubtitle='Discovered')],__d=2500),
 XPData=dict(XPUpdatesA=[dict(uiXPAmount=120,fProgressPercent=.6,bShowLevelUp=True,uiNewLevel=24)],__d=2500),
 CurrentSubtitleData=dict(bShouldDisplay=True,sSpeakerName='Sarah Morgan',sSubtitleText="We should keep an eye on that ridge.",__d=1500))
only=os.environ.get('ONLY')
if only:T={k:v for k,v in T.items() if k in only.split(',')}
which=os.environ.get('WHICH','both')
if which!='hud':go(ed,'hudmessagesmenu.gfx',T,out+'_msg.png',steps=(1,),wait=int(os.environ.get('WAIT','5600')),bg=BG)
H=dict(HUDVehicleData=dict(bInVehicle=False),PlayerData=D.INV['PlayerData'],PlayerFrequentData=D.INV['PlayerFrequentData'],
 HUDStealthData=dict(bSneaking=True,bShowMeter=True,bShowSoundLevels=True,fPercent=60,fSecondaryPercent=0,fLowestDetectionLevel=1,uSneakMode=2,uNextSneakMode=2,bIsInCombat=False,uSoundLevel=2,uNumPips=2,__d=2500),
 HudEnemyData=dict(uTargetUnderCrosshairID=5,EnemiesA=[dict(uID=5,bOnScreen=True,bIsLegendary=False,uLegendaryRank=0,uLegendaryModifier1Index=0,uLegendaryModifier2Index=0,uLegendaryModifier3Index=0,fHealth=.7,fElectromagneticHealth=.6,bIsStunned=False,sName='Spacer Scum',fScreenPositionX=.5,fScreenPositionY=.72,uEnemyDifficultyLevel=18)],__d=2500),
 TutorialTips=dict(sText='Hold the scanner button to look around.',__d=2500),HudCrosshairData=dict(uCrosshairType=1,__d=2000))
if which!='msg':go(ed,'hudmenu.gfx',H,out+'_hud.png',steps=(1,),wait=6000,bg=BG)
