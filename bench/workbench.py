"""Spacesuit workbench of StarUI Workbench with sample data: python3 workbench.py out.png [folder with the movies] [settings.ini]. First the inventory, then the mod slots."""
import sys,os;sys.path.insert(0,'/work/bench')
from bench import *;import data as D
def suit(i,n,m,v,r=0):return dict(uHandleID=i,uFormID=i,sName=n,fWeight=m,uValue=v,uCount=1,uRarity=r,uResourceScarcity=0,iFilterFlag=128,uWeightPrecision=2,bCanRename=True,bIsEquipped=i==1,bContraband=False,bStolen=False,bNew=False,aEffects=[],iconImage=dict(sImageName='',sDirectory='',iFixtureType=0),aTreatments=[],
 aElementalStats=[dict(iElementalType=0,fValue=59.),dict(iElementalType=1,fValue=51.),dict(iElementalType=2,fValue=56.)],ArmorInfo=dict(fThermalResist=0.,fCorrosiveResist=5.,fAirborneResist=5.,fRadiationResist=20.,aMods=[]),sDescription='')
SUITS=[suit(1,'Advanced Constellation Space Helmet',3.04,4138,1),suit(2,'Mark I Space Helmet',4.1,5450,3),suit(3,'Mantis Space Helmet',4.6,5900,3),suit(4,'Deep Mining Space Helmet',3.7,1090),suit(5,'Ground Crew Space Helmet',3.5,1250)]
SLOT=[('Slot 1','EM Shielding',1),('Slot 2','Explosive Shielding',1),('Slot 3','No Mod',1),('Slot 4','No Mod',1),('Skin','Constellation Skin',1),('Upgrade Module','No Upgrade',1),('Legendary Rank 1','None',1),('Legendary Rank 2','None',0),('Legendary Rank 3','None',0),('Legendary Rank 4','None',0)]
DATA=dict(ControlMapData=D.KEYS,PlatformData=D.PLAT,ListWrapData=dict(bDisableListWrap=False),PlayerInventoryData=dict(aItems=[]),PlayerArmorInventoryData=dict(aItems=SUITS,__d=2500),ActiveModItemData=dict(uCurrentItemHandle=1,__d=2600),
 ItemModSlotsDirectoryData=dict(aModSlots=[dict(uID=i,sName=a,uSlotType=0,uItemType=2,uQualityLevel=0,CurrentMod=dict(uID=i,sName=b,bPlayerEditable=bool(e))) for i,(a,b,e) in enumerate(SLOT)],__d=20000),
 ItemModInfoCardData=dict(SUITS[0],__d=2700),CraftingRequirementsData=dict(bTracking=False,aCostRequirements=[],aSkillRequirements=[],aConditionRequirements=[]),ItemModDirectoryData=dict(sType='',aMods=[]))
out=sys.argv[1];d=sys.argv[2] if len(sys.argv)>2 else '';ini=sys.argv[3] if len(sys.argv)>3 else ''
ov={f:os.path.join(d,f) for f in os.listdir(d) if f.endswith('.swf')} if d else {}
if ini:ov['starui workbench.ini']=ov['starui workbench (default).ini']=ini      # the player loads them in any order, the game one after the other: here one file holds both
import lax,fresh                                                                      # the test player does not let a colour be set to nothing
lax.edit(ov.get('armorcraftingmenu.swf') or ED['full']+'armorcraftingmenu.swf','/work/bench/_wb.swf',[('M8r.Starfield.Component.ColumnedList.CellBase',lax.CELL,lax.nonull)]);ov['armorcraftingmenu.swf']='/work/bench/_wb.swf'
fresh.go('/work/bench/_wb.swf','/work/bench/_wb.swf')
m=Menu('full','armorcraftingmenu.swf',DATA,'wb',over=ov,size=(2560,1440),bg='#5a564c',wait=int(os.environ.get('WAIT','11'))*1000,extra=['/work/input/mods/StarUI Workbench/Interface'])
m.shoot([(750,636,'move'),1,out.replace('.png','_1.png'),(750,636,'click'),1,(750,636,'click'),9,(900,700,'move'),1.5],out)
import collections
[print(k,re.sub(r'\s+',' ',l).split('%c')[-1][:230]) for l,k in collections.Counter(m.logs).most_common(60) if ('Error' in l or os.environ.get('ALL')) and 'favicon' not in l and 'Icons.swf' not in l]
