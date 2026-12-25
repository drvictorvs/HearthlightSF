"""The mission log and the crew list with sample data: python3 lists.py mission|crew out.png [movie] [large]"""
import sys;sys.path.insert(0,'/work/bench')
from try_ import go
import data as D
NONE,UC,RY,VA,FC,CF,CO,TA=-1,1,2,3,4,5,6,7
_q=[100]
def q(name,typ,fac,obj=(),left=-1,on=False,done=False,misc=False,desc='',**k):
    _q[0]+=1;i=_q[0]
    O=[dict(sName=o[1:] if o[0] in '+!' else o,bComplete=o[0]=='+',bFailed=o[0]=='!',bActive=on,bIsMiscObjective=misc,uOwnerQuestFormID=i,uIndex=n,uInstanceID=0,bCanShowOnMap=True,iType=typ) for n,o in enumerate(obj)]
    return dict(uID=0 if misc else i,uInstanceID=0,sName=name,iType=typ,iFaction=fac,bActive=on,bComplete=done,bFailed=False,iRemainingTime=left,sDescription=desc,strFactionIconName='',bIsMiscQuest=misc,aObjectives=O,**k)
Q=[q('All That Money Can Buy',1,CO,['+Go to Neon','+Meet with the seller at the Astral Lounge','Complete the deal','Return the Artifact to the Lodge'],on=True,desc='Walter has arranged to buy an Artifact on Neon. I should go along and make sure that the deal goes well.'),
 q('Starborn',1,CO,['Talk to Vladimir']),q('Deep Cover',2,CF,['Report to Commander Ikande']),q('Job Gone Wrong',2,FC,['Talk to the hostage taker']),
 q('Grunt Work',2,UC,['Speak to Commander Tuala']),q('Back to the Grind',2,RY,['Apply at the Infinity LTD kiosk']),
 q('Cargo Haul: Deliver Nutrient to Cydonia, Mars',4,NONE,['Deliver Nutrient'],left=2*1440+300),q('Pirates: Destroy the Crimson Fleet Ship in Cheyenne',4,NONE,['Destroy the ship'],left=190),
 q('Survey Beta Marae I',4,NONE,['Survey the planet'],left=95),q('The Empty Nest',2,FC,['Talk to Sam Coe']),q('Failure to Communicate',2,FC,['Defend the Waggoner Farm']),
 q('Loose Ends',2,CF,['Find Austin Rake']),q('First Contact',3,NONE,['Hail the ECS Constant']),q('Operation Starseed',3,NONE,['Find the source of the signal']),
 q('A Tree Grows in New Atlantis',3,UC,['+Talk to Kelton Frush','Collect the data from the sensors']),
 q('Misc',3,NONE,['Talk to the bartender at the Viewport','Buy a drink','Listen to the news in the Well'],misc=True),
 q('One Small Step',1,CO,['+Go to the Lodge'],done=True),q('The Old Neighborhood',1,CO,['+Find Moara'],done=True),q('Into the Unknown',1,CO,['+Talk to Barrett'],done=True)]
MD=dict(QuestData=dict(aQuests=Q,__d=1500),MissionMenuStateData=dict(aOpenQuestIds=[Q[0]['uID']],uCategoryIndex=0,bShowOnlyActiveQTs=True,__d=1800),ListWrapData=dict(bDisableListWrap=False))
def sk(name,art,cat,rank,a):return dict(sName=name,iconImage=dict(sImageName='Patch_'+art,sDirectory=''),uType=cat,uRank=rank,uAssignmentType=a)
def c(name,typ,a,where,star,body,skills,new=False):_q[0]+=1;return dict(uHandle=_q[0],sName=name,uType=typ,uAssignmentType=a,sAssignment=where,sParentStarName=star,sParentBodyName=body,sFallbackLocationName='',bNew=new,bReassignDisabled=False,aSkills=[sk(*s) for s in skills])
S,O,X,N=0,1,2,3
CREW=[c('Sarah Morgan',3,S,'Hearthlight','Alpha Centauri','Jemison',[('Astrodynamics','Science_Astrodynamics',2,4,0),('Lasers','Combat_Lasers',1,3,3),('Leadership','Social_Leadership',5,2,0),('Botany','Science_Botany',2,1,1)]),
 c('Sam Coe',3,S,'Hearthlight','Alpha Centauri','Jemison',[('Piloting','Technology_Piloting',3,4,0),('Rifle Certification','Combat_RifleCertification',1,3,3),('Payloads','Technology_Payloads',3,2,0),('Geology','Science_Geology',2,1,1)]),
 c('Vasco',3,S,'Hearthlight','Alpha Centauri','Jemison',[('EM Weapon Systems','Technology_EMWeaponSystems',3,1,0),('Shield Systems','Technology_ShieldSystems',3,2,0),('Aneutronic Fusion','Science_AneutronicFusion',2,1,0)]),
 c('Heller',2,O,'Lodge Outpost','Narion','Vectera',[('Geology','Science_Geology',2,2,1),('Outpost Engineering','Science_OutpostEngineering',2,1,1)],True),
 c('Lin',2,O,'Lodge Outpost','Narion','Vectera',[('Demolitions','Combat_Demolitions',1,1,3),('Outpost Management','Social_OutpostManagement',5,3,1)]),
 c('Barrett',3,N,'The Lodge','Alpha Centauri','Jemison',[('Starship Engineering','Technology_StarshipEngineering',3,4,0),('Particle Beam Weapon Systems','Technology_ParticleBeamWeaponSystems',3,3,0),('Robotics','Technology_Robotics',3,2,1),('Gastronomy','Social_Gastronomy',5,1,1)]),
 c('Omari Hassan',2,S,'Hearthlight','Alpha Centauri','Jemison',[('Shield Systems','Technology_ShieldSystems',3,3,0),('Starship Engineering','Technology_StarshipEngineering',3,1,0)]),
 c('Jessamine Griffin',2,N,'The Key','Kryx','',[('Ballistic Weapon Systems','Technology_BallisticWeaponSystems',3,2,0),('Theft','Social_Theft',5,1,3)]),
 c('Marika Boros',2,S,'Hearthlight','Alpha Centauri','Jemison',[('Ballistics','Combat_Ballistics',1,2,3),('Shotgun Certification','Combat_ShotgunCertification',1,1,3),('Particle Beams','Combat_ParticleBeams',1,1,3)]),
 c('Mathis Castillo',2,N,'Unassigned','Kryx','',[('Demolitions','Combat_Demolitions',1,2,3),('Intimidation','Social_Intimidation',5,1,3)]),
 c('Missile Weapon Specialist',1,S,'Hearthlight','Alpha Centauri','Jemison',[('Missile Weapon Systems','Technology_MissileWeaponSystems',3,1,0)]),
 c('Outpost Management Specialist',1,O,'Lodge Outpost','Narion','Vectera',[('Outpost Management','Social_OutpostManagement',5,1,1)]),
 c('Adoring Fan',2,N,'New Atlantis','Alpha Centauri','Jemison',[('Weight Lifting','Physical_WeightLifting',4,1,1),('Concealment','Physical_Concealment',4,1,3),('Scavenging','Social_Scavenging',5,1,3)])]
CD=dict(ShipCrewData=dict(CrewInfoA=CREW,__d=1500),ListWrapData=dict(bDisableListWrap=False))
if __name__=='__main__':
    w,out=sys.argv[1:3];mv=sys.argv[3] if len(sys.argv)>3 else None;big='large' in sys.argv;steps=eval(sys.argv[5]) if len(sys.argv)>5 else (1,)
    f=('missionmenu' if w=='mission' else 'shipcrewmenu')+('_lrg' if big else '')+'.swf'
    go('core',f,MD if w=='mission' else CD,out,steps=steps,wait=7000,over={f:mv} if mv else {},bg='#20262a')
