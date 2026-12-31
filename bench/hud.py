"""The HUD with an open container or an item card: python3 hud.py core rack6 pic (rack0 is an empty container; TITLE sets its name)"""
import sys;sys.path.insert(0,'/work/bench')
from bench import *;import data as D
ed=sys.argv[1];inv=sys.argv[2] if len(sys.argv)>2 else 'rack';tagn=sys.argv[3] if len(sys.argv)>3 else 'now'
by={i['sName']:i for i in D.ITEMS}
A=dict(by['7.77mm Caseless'],uCount=16,iFilterFlag=4,fWeight=0,uValue=9,bIsTagged=False);G=dict(by['Modified Kodama'],sName='Grendel',uRarity=0);C=[A,G,dict(by['Refined Hard Target']),dict(by['Calibrated Beowulf'],sName='Calibrated Maelstrom'),dict(by['Advanced Coachman'])]
C=[A,G,dict(by['Refined Hard Target']),dict(by['Calibrated Beowulf'],sName='Calibrated Maelstrom'),dict(by['Med Pack'],uCount=3),dict(by['Digipick'],uCount=2)] if tagn=='pic' else C
n=int(inv[4:] or 2) if inv.startswith('rack') else 2;L=(C*4)[:n];L=([L[2]]+L[:2]+L[3:] if ed=='full' else [L[0],L[2],L[3],by['Advanced Coachman'],dict(by['Advanced Coachman'],sName='Unmitigated Violence',uRarity=4)]) if tagn=='pic' else L
btn=lambda t,e:dict(sButtonText=t,sUserEvent=e,bEnabled=True,bShow=True,uButtonType=0,sHoldText='',bIsHold=False)
mode=4 if inv.startswith('rack') else 2 if inv=='card' else 0
RO=dict(bShowRolloverActivation=True,bcancelActiveHolds=False,bCancelActiveHolds=False,uMode=mode,uDirection=0,bStealing=False,bContraband=False,bIsTrackedForCrafting=False,sHeaderText=__import__('os').environ.get('TITLE','Weapon Rack') if mode==4 else 'Landing Bay',uDoorIcon=0,uResourceColor=0,sResourceSymbol='',bIsArtifact=False,uRarity=0,fSingleItemWeight=0.0,uWeightPrecision=1,iSingleItemValue=9,ItemData=A,CompareItemData=A,bShouldCompareItems=False,aButtons=[],aButtonData=[btn('Take','QCAButton'),btn('Transfer','QCXButton')],__d=2500)
DATA=dict(ControlMapData=D.KEYS,PlatformData=D.PLAT,HUDRolloverActivationData=RO,HUDRolloverData=dict(fScreenX=880,fScreenY=370,__d=2400),HUDRolloverItemData=dict(aItems=L,__d=2700),PlayerData=D.INV['PlayerData'],PlayerFrequentData=D.INV['PlayerFrequentData'])
OV={'starui hud.ini':'/work/bench/hud.ini'} if ed=='full' else {}
if ed=='core':
    # the game moves the pointed-at widget itself; here it starts where it can be seen, with its header at rest
    import still;I='/work/core/pkg/Interface/';b=body(raw(I+'hudmenu.gfx'));a,z=b' \xaa$\x1d6RolloverWidget_mc',b' \x96\x00T`RolloverWidget_mc';assert b.count(a)==1
    b=b.replace(a,z);open('/work/bench/hudmenu_core.gfx','wb').write(b'GFX'+raw(I+'hudmenu.gfx')[3:4]+struct.pack('<I',len(b)+8)+b)
    still.still(I+'hudrolloveractivationwidget.gfx','/work/bench/act_core.gfx');OV['hudmenu.gfx']='/work/bench/hudmenu_core.gfx';OV['hudrolloveractivationwidget.swf']='/work/bench/act_core.gfx'
if ed=='full':
    import lax;lax.act(OV.get('hudrolloveractivationwidget.swf','/work/pub/m/Interface/hudrolloveractivationwidget.gfx'),'/work/bench/act_%s.gfx'%tagn);OV['hudrolloveractivationwidget.swf']='/work/bench/act_%s.gfx'%tagn
if ed=='full':open('/work/bench/hud.ini','w').write(re.sub(r'(?m)^(s\w*Color = \d+, *\d+, *\d+)\s*$',r'\1, 100',open('/work/pub/m/Interface/StarUI HUD.ini').read()).replace('[StarUI HUD]','[StarUI HUD]\nbHudEnableBigDoorIcon = 0'))
DATA['PlayerFrequentData']=dict(D.INV['PlayerFrequentData'],fHealth=560,fMaxHealth=640,fOxygen=78,fCarbonDioxide=14,fMaxO2CO2=100,fStarPower=0,fMaxStarPower=0)
DATA['LocalEnvironmentData']=dict(bIsShipInCruiseMode=False,bIsInSpace=False,bInSpace=False,sPlanetName='Jemison',sBodyName='Jemison',sLocationName='New Atlantis',fGravity=0.91,fTemperature=14,fOxygenPercent=21,bShowPlanet=True,uAlertTimeMS=0)
DATA['LocalEnvData_Frequent']=dict(fLocalPlanetTime=0.62,bIsInCombat=False)
DATA['HudCompassData']=dict(fDirection=0.6,aMarkers=[],aMissionMarkers=[],aEnemyMarkers=[])
DATA['WeaponData']=dict(bShowAmmoAsPercent=False,uClipAmmo=30,uTotalAmmo=448,bDisplayAmmo=True,uExplosiveCount=12,uExplosiveIndicatorType=0,sIconLinkageName='')
HI={}
DATA['HUDVehicleData']=dict(bInVehicle=False)
if inv=='watch':                                      # every kind of compass marker, spread round the watch. PHC: another playerhudcomponents to look at
    import math;os=__import__('os');kind=[(1,'quest'),(4,''),(3,'offplanet'),(9,'')];q=lambda h,t,a,**k:dict(uiHandle=h,uiMarkerIconType=t,fHeading=math.radians(a),uiRelativeMarkerHeightType=0,uiMapMarkerSubCategoryType=0,fDistanceScale=1,fDistanceAlpha=1,bIsNear=False,uMapMarkerType=0,uMapMarkerCategory=0,uLocationMarkerState=0,**k)
    DATA['HudCompassData']=dict(fDirection=0.,aMarkers=[q(11,1,0),q(12,4,-105),q(13,9,105)],aMissionMarkers=[q(1,1,0),q(2,2,-42),q(3,3,42)],aEnemyMarkers=[q(31,5,-70),q(32,5,-80),q(33,5,72)],__d=3500)
    DATA['WeaponData'].update(uExplosiveIndicatorType=int(os.environ.get('THROW','1')))
if __import__('os').environ.get('WEAPON'):DATA['WeaponData'].update(sIconLinkageName=__import__('os').environ['WEAPON'],uClipAmmo=1,uTotalAmmo=2340)        # the class of a weapon in weaponicons.swf
if __import__('os').environ.get('ICONS'):OV['weaponicons.swf']=OV['weaponicons.gfx']=__import__('os').environ['ICONS']        # another weaponicons.swf
if __import__('os').environ.get('PHC'):OV['playerhudcomponents.gfx']=OV['playerhudcomponents.swf']=__import__('os').environ['PHC']
m=Menu(ed,'hudmenu.gfx',DATA,'hud_'+ed,texts={'$ItemRarity_':'','$WeaponRarityAndType_':''},over=OV,bg='transparent' if tagn=='pic' else '#4a4a44',wait=9000,**HI,extra=(['/work/input/mods/StarUI HUD/Interface'] if ed=='full' else [])+['/work/bench/van'],first=['hudrolloveractivationwidget.swf','hudrolloverwidget.swf',''])
if __name__=='__main__':
    m.shoot([1],'/work/bench/hud_%s_%s_%s.png'%(ed,inv,tagn));
    L=[re.sub(r'\s+',' ',l)[:300].replace('%cINFO%c web/src/log_adapter.rs:18%c ','') for l in m.logs if 'rror' in l or 'log_adapter' in l];[print(x) for x in L if 'verified' not in x][:30];print([a for a in m.asked][:20])
