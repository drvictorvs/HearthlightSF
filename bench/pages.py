"""Research laboratory, mission board and terminal with sample data: python3 pages.py research|category|project|volume|board|desktop|terminal|folder|slate out.png [folder with the movies] [house] [large]"""
import sys,os;sys.path.insert(0,'/work/bench')
from try_ import go
import data as D
NO='NoTranslation'
def mat(s,name,have,put,need,col,**k):return dict(sName=name,uFormID=hash(name)&65535,uInputAmount=put,uTotalRequiredAmount=need,uInventoryAmount=have,bTracking=False,uDefaultSortIndex=0,resourceInfo=dict(sSymbol=s,uResourceColor=col,sArtName=''),**k)
def pr(i,n,p,**k):return dict(dict(uID=i,sName=n,fProgressPercentage=p,bIsNew=False,bIsLocked=False,bHasRequiredSkills=True,bHasAnyMaterials=True,bHasAllMaterials=False,bHasBeenViewed=True,fDefaultSortIndex=i),**k)
def cat(i,n,icon,num,prog=(),new=False):return dict(uID=i,sCategoryName=n,sIconName=icon,uNumAvailable=num,bHasNew=new,aProjectsInProgress=list(prog))
CAT=[cat(1,'Pharmacology','Pharmacology',5,['Performance Enhancement 1','Innovative Synthesis 2']),cat(2,'Food and Drink','Gastronomy',4,[],True),cat(3,'Outpost Development','OutpostDevelopment',7,['Manufacturing 1']),cat(4,'Equipment','Equipment',6),cat(5,'Weaponry','Weaponry',8,['Barrel Mods 1'])]
PRO=[pr(1,'Innovative Synthesis 1',1.),pr(2,'Performance Enhancement 1',.62),pr(3,'Performance Enhancement 2',0,bIsLocked=True),pr(4,'Medical Treatment 1',0,bIsNew=True),pr(5,'Medical Treatment 2',0,bHasRequiredSkills=False)]
DET=dict(sName='Performance Enhancement 1',bTracking=False,fProgressPercentage=.62,uID=2,sDescription='Study how stimulants act on the body and learn to mix better ones.',aMaterialRequirements=[mat('Ar','Argon',24,8,20,0x3b8f8a),mat('C6Hn','Benzene',12,12,12,0x8a5a2c),mat('RCOOH','Membrane',3,0,6,0x4b7d3a),mat('Nv','Neon',0,0,8,0x5a6fa0)],
 aSkillRequirements=[dict(sName='Chemistry',uRank=1,sArtName='Patch_Science_Chemistry',uRow=1,bHasSkill=True),dict(sName='Botany',uRank=2,sArtName='Patch_Science_Botany',uRow=2,bHasSkill=False)],aLinkedProjects=[dict(sName='Performance Enhancement 2',uTotalProjects=1,uCompletedProjects=0,fProgressPercentage=0),dict(sName='Medical Treatment 1',uTotalProjects=3,uCompletedProjects=1,fProgressPercentage=.33)])
RES=dict(ResearchCategoriesData=dict(aCategories=CAT,__d=900),ResearchProjectsData=dict(aProjects=PRO,__d=1000),ResearchProjectDetailsData=dict(DET,__d=1100),ResearchPopupData=dict(aOverflowedItems=[],sName='',aUnlockedProjects=[]),ListWrapData=dict(bDisableListWrap=False))
def mis(i,n,c,f,on=False):return dict(uID=i,sName=n,fCurrencyReward=c,iFaction=f,bAccepted=on,bCompleted=False)
MIS=[mis(1,'Cargo: Deliver Iron to Cydonia',3200,-1),mis(2,'Passenger: Bring the Scientist to Akila City',4650,-1),mis(3,'Survey: Scan Beta Marae I',5100,6,True),mis(4,'Destroy the Crimson Fleet Ship in Cheyenne',6400,1),mis(5,'Cargo: Deliver Sealant to Neon',2900,2),mis(6,'Clear the Spacer Outpost on Leonis VII',5800,4),mis(7,'Passenger: Bring the Tourists to Paradiso',3900,-1)]
INF=dict(sTitle=MIS[0]['sName'],sType='Transport',sDescription='A mining crew in Cydonia waits for its iron. Bring it to the mission board there before the time runs out.',fReward=3200.,aDetailsDataA=[dict(sTitle=a,sPrimaryText=b,sSecondaryText=c) for a,b,c in(('DESTINATION','Cydonia','Mars, Sol'),('CARGO','Iron','450 mass'),('TIME LEFT','2 days','4 hours'),('ISSUED BY','Trade Authority',''))])
FN=dict(None_=-1,UnitedColonies=1,Ryujin=2,HouseVaruun=3,Freestar=4,Crimson=5,Constellation=6,TrackersAlliance=7,TerranArmada=8)
GN={n:i for i,n in enumerate('Constellation Freestar Generic NASA Ryujin SlaytonAerospace UnitedColonies CrimsonFleet TrackersAlliance HouseVaruun ShipUpgrade TerranArmada'.split())}
def ic(i,n,style=1,lock=False):return dict(iIconId=i,sIconName=n,bIsLocked=lock,iIconStyle=style,iParentStackLevel=0,bIsMinimized=False)
ICO=[ic(1,'Station log'),ic(2,'Letters',2),ic(3,'Supply list'),ic(4,'Security',2,True),ic(5,'Notes on the roof')]
TXT='The storm took the relay on the ridge again. Mateo climbed up after breakfast and had it running before noon, which is a record even for him.\n\nWe have water for nine days and coffee for four. I have written to New Atlantis about the coffee.\n\nIf the supply ship comes on Thursday, somebody please keep the good lamp out of the airlock. It does not like the cold.'
def term(h,view):
    t=dict(FactionData=dict(iFactionId=GN[h],__d=300),DesktopViewData=dict(bInitialized=True,aIcons=ICO,__d=1200),ItemActionData=dict(iItemActionType=-1,iMenuItemIndex=0))
    t['FolderViewData']=dict(bInitialized=view=='folder',bIsKiosk=False,bCreatesNewWindow=True,sHeader='Letters',aIcons=ICO[:4],__d=6500);t['DocumentViewData']=dict(bInitialized=view=='terminal',bIsKiosk=False,bCreatesNewWindow=True,sHeader='Station log',sBody=TXT,aIcons=[],__d=6500);return t
SLATE=dict(DataSlateData=dict(uType=3,sTitle='Harvest in the greenhouse',sLeftHeaderText='Dr. Ana Moreira',sRightHeaderText='2329-04-11',bAudioIsPlaying=False,sBodyText="<header text='FIRST WEEK' text='Cydonia'>"+TXT.replace('\n\n',' ')+"<header text='SECOND WEEK' text='Akila City'>The tomatoes are ahead of the plan. The beans are not, and nobody can say why. We changed the lamps over the last row and will look again on Friday.",__d=700))
def run(what,out,folder='',house='',big=False):
    X='_lrg' if big else ''
    if what in('research','category','project','volume'):f,d,st='researchmenu',RES,(2,)+(((500,250,'click'),2,(500,250,'click'),3) if what!='research' else ())+(((350,390,'click'),2,(350,390,'click'),3) if what in('project','volume') else ())+(((350,530,'click'),2,(350,530,'click'),3) if what=='volume' else ())
    if what=='volume':d=dict(RES,ResearchProjectDetailsData=dict(RES['ResearchProjectDetailsData'],aSkillRequirements=[dict(q,bHasSkill=True) for q in DET['aSkillRequirements']]))
    if what=='board':f,d,st='missionboard',dict(MissionList=dict(aListDataA=MIS,bUpdatesInfo=True,__d=900),MissionInfo=dict(INF,__d=1200),FactionData=dict(iFaction=FN[house or 'Constellation'],__d=500),ListWrapData=dict(bDisableListWrap=False)),(2,)+(((1200,370,'move'),2) if os.environ.get('HOVER') else ())
    if what=='slate':f,d,st='dataslatemenu',SLATE,(2,)
    if what in('desktop','terminal','folder'):f,d,st='genesisterminalmenu',term(house or 'Constellation',what),(4,)
    f+=X+'.swf';F=os.listdir(folder) if folder else ()
    over={q:os.path.join(folder,q) for q in F if q.endswith('.swf')}
    if f.startswith('research'):
        import labels;p='/work/bench/_labels.swf';labels.go(over.get(f,'/work/core/pkg/Interface/'+f),p);over[f]=p
    import fresh;p='/work/bench/_fresh.swf';fresh.go(over.get(f,'/work/core/pkg/Interface/'+f),p);over[f]=p
    return go('core',f,d,out,steps=st,over=over,bg='#20262a',wait=int(os.environ.get('WAIT','20'))*1000)
if __name__=='__main__':
    a=[q for q in sys.argv[1:] if q!='large'];run(*a[:4],big='large' in sys.argv)
