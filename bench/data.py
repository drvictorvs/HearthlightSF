"""Sample data for the preview pictures. Item names are the game's own; the numbers are made up."""
def key(ev,k):return dict(strUserEventName=ev,strButtonName=k,aButtonName=[k],sContextName='')
KEYS=dict(uiController=0,vMappedEvents=[key(*x) for x in dict(Select='E',Accept='E',Cancel='Esc',XButton='R',YButton='F',L3='Q',R3='X',LShoulder='C',RShoulder='T',Right='G',Left='A',OpenAlmanac='J',Back='Tab',LTrigger='Z',RTrigger='V',Up='W',Down='S',Inspect='X',PreviousShip='Q',NextShip='T',Start='Esc',DISABLED='',Inventory='I',
   ShipInfo='',Crew='C',CargoHold='G',Repair='O',SelectHomeShip='H',ToggleUnits='',Interact='E').items()])
PLAT=dict(uPlatform=0,uiPlatform=0,bNintendoSwap=False)
W,AM,SU,PK,HE,AP,TH,AID,NO,RE,SP,MI,FAV=[1<<i for i in range(1,14)]
def st(*v):return [dict(iElementalType=t,fValue=x) for t,x in v]
def mods(*n):return [dict(sName=x,sDescription='',bIsLegendary=False,bLegendary=False,uRarity=0,iSortIndex=i) for i,x in enumerate(n)]
_h=[100]
def item(name,flag,value,weight,rar=0,count=1,stats=(),eq=False,fav=False,desc='',eff=(),treat=(),weapon=None,armor=None,**kw):
    _h[0]+=1
    w=dict(sBaseName=weapon['base'] if weapon else '',sAmmoType='',uAmmoCapacity=0,uAmmoCount=0,fRateOfFire=0,fRange=0,fAccuracy=0,aMods=[],uModSlots=0,sMeleeAttackSpeed='',sWeaponType='');
    if weapon:w.update(sAmmoType=weapon['ammo'],uAmmoCapacity=weapon['mag'],uAmmoCount=weapon['rounds'],fRateOfFire=weapon['rof'],fRange=weapon['range'],fAccuracy=weapon['acc'],aMods=mods(*weapon['mods']),uModSlots=weapon['slots'])
    if weapon:w['sWeaponType']={'Beowulf':'Rifle','Hard Target':'Sniper rifle','Coachman':'Shotgun','Novablast Disruptor':'Heavy','Kodama':'Rifle','Bridger':'Heavy','Rescue Axe':'Melee'}.get(weapon['base'],'Pistol')
    a=dict(fThermalResist=0,fAirborneResist=0,fCorrosiveResist=0,fRadiationResist=0,aMods=[],uModSlots=0)
    if armor:a.update(fThermalResist=armor[0],fAirborneResist=armor[1],fCorrosiveResist=armor[2],fRadiationResist=armor[3],aMods=mods(*armor[4]),uModSlots=6)
    d=dict(uHandleID=_h[0],sName=name,iFilterFlag=flag|(FAV if fav else 0),uValue=value,fWeight=weight,uWeightPrecision=1 if weight%1 else 0,uRarity=rar,uCount=count,aElementalStats=st(*stats),bIsEquipped=eq,bHasBeenViewed=True,bContraband=False,bStolen=False,bIsTagged=False,bCanFavorite=True,bIsGold=False,sDescription=desc,aEffects=list(eff),aTreatments=list(treat),WeaponInfo=w,ArmorInfo=a,fPctHPGain=0,uResourceScarcity=0,uFormID=_h[0]+4096,uType=0,bIsQuestItem=False,uElementalTypes=0)
    d.update(kw);return d
def gun(base,ammo,mag,rounds,rof,rng,acc,slots,*m):return dict(base=base,ammo=ammo,mag=mag,rounds=rounds,rof=rof,range=rng,acc=acc,slots=slots,mods=m)
ITEMS=[item('Calibrated Beowulf',W,11840,4.55,2,stats=((0,96),),fav=True,eq=True,weapon=gun('Beowulf','7.77mm',30,418,50,40,70.1,8,'Long Barrel','Recon Laser Sight','Medium Scope','Tactical Grip','Extended Magazine','Compensator')),
 item('Refined Hard Target',W,17205,5.1,1,stats=((0,162),),fav=True,weapon=gun('Hard Target','.50 MI',7,64,25,96,74.3,8,'Long Barrel','Recon Laser Sight','Long Scope','Binary Trigger')),
 item('Advanced Coachman',W,14420,3.35,3,stats=((0,214),),weapon=gun('Coachman','Shotgun',2,96,33,14,53.7,7,'Double Barrel','Hornet Nest','Tactical Grip')),
 item('Novablast Disruptor',W,9430,2.85,0,stats=((2,133),),weapon=gun('Novablast Disruptor','Light Fuse',4,152,30,28,68.8,6,'Standard Muzzle')),
 item('Old Earth Pistol',W,3110,1.0,0,stats=((0,38),),weapon=gun('Old Earth Pistol','.45 ACP',9,231,67,16,64.0,8,'Suppressor','Reflex Sight')),
 item('Equinox',W,5290,2.65,0,stats=((3,31),),weapon=gun('Equinox','3KV LZR',20,640,67,32,69.2,7,'Stabilizing Barrel','Recon Laser Sight')),
 item('Modified Kodama',W,7650,2.1,1,stats=((0,26),),weapon=gun('Kodama','1.5KV',66,780,170,20,55.4,7,'Compensator','Drum Magazine')),
 item('Lawgiver',W,4275,1.35,0,stats=((0,52),),weapon=gun('Lawgiver','.45 CAL',5,118,30,18,61.9,8,'Light Compensator')),
 item('Bridger',W,16100,5.55,0,stats=((0,217),),weapon=gun('Bridger','40mm XPL',4,18,60,44,58.0,6,'Laser Sight')),
 item('Rescue Axe',W,820,1.6,0,stats=((0,33),),weapon=gun('Rescue Axe','',0,0,50,2,100,0)),
 item('Calibrated Constellation Spacesuit',SU,6200,8.4,1,stats=((0,82),(3,92),(2,78)),eq=True,armor=(10,10,10,10,('Weave Fabric',))),
 item('Constellation Pack',PK,4100,5.0,0,stats=((0,30),(3,34),(2,28)),eq=True,armor=(0,0,0,20,('Boostpack',))),
 item('Constellation Space Helmet',HE,3900,3.0,0,stats=((0,34),(3,38),(2,30)),eq=True,armor=(5,10,5,0,())),
 item('Explorer Outfit',AP,1200,1.0,0,stats=((0,8),(3,8),(2,8)),eq=True,armor=(5,0,0,0,())),
 item('Frag Grenade',TH,300,.5,0,12,stats=((0,120),)),item('Med Pack',AID,565,.1,0,14,eff=('Restores 4% Health/s for 8s',),treat=()),
 item('7.77mm Caseless',AM,3,0,0,418),item('Digipick',MI,35,0,0,9),item('Iron',RE,8,.5,0,46),item('Slate: Lodge Notes',NO,5,.1)]
def cat(name,f,feat=None,count=None):
    c=[i for i in ITEMS if i['iFilterFlag']&f];it=next((i for i in c if i['bIsEquipped']),None) if feat else None
    return dict(sName=name,iFilterFlags=f,uTotalItemCount=count if count is not None else sum(i['uCount'] for i in c),bHasGold=False,bShowFeaturedItem=bool(it),sFeaturedItemName=it['sName'] if it else '',uFeaturedItemHandle=it['uHandleID'] if it else 0,uSecondaryFeaturedItemHandle=0,uFeaturedItemRarity=it['uRarity'] if it else 0)
CATS=[cat('New items',1,count=3),cat('Weapons',W,1),cat('Throwables',TH),cat('Ammo',AM),cat('Spacesuits',SU,1),cat('Packs',PK,1),cat('Helmets',HE,1),cat('Apparel',AP,1),cat('Aid',AID),cat('Notes',NO),cat('Resources',RE),cat('Misc',MI)]
INV=dict(ControlMapData=KEYS,PlatformData=PLAT,ListWrapData=dict(bWrap=True,bListWrap=True),FireForgetEventData=dict(aEvents=[dict(sEventName='Inventory_AllowItemPreviews')],__d=1200),PersonalEffectsData=dict(aPersonalEffects=[]),PlayerData=dict(bShowHelmetInBreathable=True,bShowSuitInSettlements=True,bIsAboardOwnedShip=True,uLevel=36,sName='Captain',bIsInBreathableArea=True,bIsInSettlement=False),
 PlayerFrequentData=dict(fMaxHealth=640,fHealth=560,fHealthBarDamage=0,fHealthGainPct=0.0,fCarryWeight=152,fMaxCarryWeight=235),DataInventoryProvider=dict(CanPaperDollPreviewFilterFlags=SU|PK|HE|AP,__d=1100),
 PlayerInventoryData=dict(uCoin=184230,fEncumbrance=152,fMaxEncumbrance=235,aItems=ITEMS,aCategories=CATS,bShowHelmet=True,__d=700))
