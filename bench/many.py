"""Many menus on any screen shape with sample data: WIDE=2.3889 python3 many.py OUTDIR [folder with the movies or -] menu ...      WIDE as in wide.py"""
import sys,os;sys.path[:0]=['/work/bench']
from bench import *;import data as D,pages as PG
def lists():import lists as l;return l
def tables():import boards_data as b;return b
def table(m):
    if m=='missionmenu':return lists().MD,(1,)
    if m=='shipcrewmenu':return lists().CD,(1,)
    if m=='skillsmenu':return tables().SK,(1,)
    if m=='researchmenu':return PG.RES,(2,(500,250,'click'),2,(500,250,'click'),3)
    if m=='missionboard':return dict(MissionList=dict(aListDataA=PG.MIS,bUpdatesInfo=True,__d=900),MissionInfo=dict(PG.INF,__d=1200),FactionData=dict(iFaction=PG.FN['Constellation'],__d=500),ListWrapData=dict(bDisableListWrap=False)),(2,)
    if m=='genesisterminalmenu':return PG.term('Constellation','terminal'),(4,)
    if m=='dataslatemenu':return PG.SLATE,(2,)
    if m=='statusmenu':return dict(D.INV),(2,)
    if m=='datamenu':return dict(D.INV,GraphicsInfoData={},DataInventoryProvider=dict(EquippedPowerName='',EquippedPowerImage='',EquippedWeaponName='',__d=700),FireForgetEventData=dict(aEvents=[dict(sEventName='DataMenu_Open')],__d=1500),DataMenuData=dict(bMenuShouldBeHidden=False,uiSubMenuState=int(os.environ.get('SUB','0')),ShipAvailable=True,PowersAvailable=True,fShipHealthPercent=.8,fShipHealPercent=0,sPlayerShipName='Frontier',iPowerClass=0,iCrew=3,iJumpRange=20,sPlayerLocationName='New Atlantis',CurrentSystemBodyInfo=dict(focusedCelestialBodyName='Jemison'),fSurveyPercent=.4,__d=900)),(3,)
    if m=='pausemenu':return dict(GraphicsInfoData=dict(uWidth=3440,__d=600)),(2,)
    if m.endswith('craftingmenu'):return dict(ListWrapData=dict(bDisableListWrap=False),PlayerInventoryData=dict(aItems=[])),(2,)
    return {},(2,)
def go(m,out,folder=''):
    d,st=table(m.replace("_lrg",""));d=dict(dict(ControlMapData=D.KEYS,PlatformData=D.PLAT),**d);f=m+'.swf';over={q:os.path.join(folder,q) for q in(os.listdir(folder) if folder else ()) if q.endswith('.swf')}
    x=Menu('core',f,d,'many_%s_%d'%(m,EDGE),over=over,bg='#454f5c',wait=int(os.environ.get('WAIT','8'))*1000,size=(1920,1080),extra=['/work/bench/van'],first=True);x.shoot(st,out);print('==',m);errs(x,4)
if __name__=='__main__':
    o,F=sys.argv[1:3];os.makedirs(o,exist_ok=True)
    for m in sys.argv[3:]:
        try:go(m,o+'/'+m+'.png','' if F=='-' else F)
        except Exception as e:print('==',m,'FAILED',repr(e)[:300])
