"""The favorites menu with sample data: python3 favorites.py out.png [folder with the movies] [large] [flat]
The slots get icons of every sort: the menu's own, weapons, powers, icons of StarUI Injector (set through LoadIcon, as its plugin does) and one that is unknown."""
import sys,os;sys.path[:0]=['/work/bench']
import bench as B
N=dict(bIsPower=False,bIsEquippable=False,uCount=1,aElementalStats=[],sAmmoName='',uAmmoCount=0)
def it(name,cls,dir='',power=False,**k):return dict(N,sName=name,bIsPower=power,iconImage=dict(iFixtureType=2,sDirectory=dir,sImageName=cls),**k)
F='StarUIInjector/Favorites/';ST=[dict(iElementalType=0,fValue=46),dict(iElementalType=3,fValue=12),dict(iElementalType=2,fValue=9)]
ITEMS=[it('Beowulf','Beowulf','WeaponIcons',bIsEquippable=True,aElementalStats=ST,sAmmoName='7.77mm Caseless',uAmmoCount=212)|dict(bIsEquippable=True),it('Med Pack','Meds'),it('Grav Wave','P_GravityWave','PowersLibrary',True),it('Frag Grenade','Grenade'),
 it('Med gun','StarUIInjector.AidMedGun',F+'StarUIInjectorSFIcons'),it('Helmet','Helmet'),it('Inhaler','StarUIInjector.AidInhaler',F+'StarUIInjectorSFIcons'),it('Boots','StarUIInjector.Boots',F+'StarUIInjectorSFIcons'),
 it('Spacesuit','Spacesuit'),it('Shotgun of a mod','Rev8','WeaponIcons'),it('Mine','Mine'),it('Coffee','SettledSystemsFood.Item00003A1F',F+'SettledSystemsFood')]
def run(out,folder,big=False,select=4,items=ITEMS):
    f='favoritesmenu'+('_lrg' if big else '')+'.swf';over={q:os.path.join(folder,q) for q in os.listdir(folder) if q.endswith('.swf')}
    D=dict(FavoritesData=dict(aFavoriteItems=items,ItemToBeAssigned=dict(N,sName='',iconImage=dict(iFixtureType=-1,sDirectory='',sImageName='')),uStartingSelection=select,__d=700))
    m=B.Menu('core',f,D,'fav%d'%big,over=over,bg='#30363a',size=(2560,1440),wait=9000,extra=[folder+'/Hearthlight',os.environ.get('INJ','/work/input/mods/StarUIInjectorSF/Interface/StarUIInjector')]);m.shoot((1,),out);B.errs(m);return m
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='large'];run(a[0],a[1],'large' in sys.argv)
