"""Renders the icons that are still flat, in the manner of art/icons.py: python3 icons.py render GROUP [samples] [first last]
GROUP: kinds (the favorites menu's own), weapons and powers (the game's WeaponIcons and PowersLibrary), injector and food (StarUI Injector's icons), signs (research
laboratory, HUD). The pictures go to art/out/ic/<group>/. The injector's icons are taken from its release: INJECTOR=folder with Interface and SFSE."""
import sys,os,re,math,glob
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from swfdraw import Movie,draw
from movie import *
GAME='/work/input/mods/Vanilla Interface/interface/';INJ=os.environ.get('INJECTOR','/work/input/mods/StarUIInjectorSF/');OUT='/work/art/out/ic/'
FIT={'weapons':70.,'injector':62.,'food':60.,'powers':66.,'signs':62.}
def extent(M,k,frame=1,frames={}):
    import cairocffi as cairo;q=cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA,None);draw(M,cairo.Context(q),k,frame=frame,frames=frames);return q.ink_extents()
def cover(M,k,fit,frame=1,frames={},box=None,size=None):
    """how a clip covers a design's square, and its place: units a unit of the clip, middle of the clip"""
    import cairocffi as cairo,numpy as np,icons_art as A
    x,y,w,h=box or extent(M,k,frame,frames);z=fit/max(w,h);n=round(A.CELL*A.RI);s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n);g=cairo.Context(s);g.translate(n/2,n/2);g.scale(A.RI*z,A.RI*z);g.translate(-x-w/2,-y-h/2);draw(M,g,k,frame=frame,frames=frames)
    a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(n,n,4).astype(np.float32);return a[...,3]/255,a[...,2::-1],z,(x+w/2,y+h/2)
def colours():
    """class -> the colour of the first rule that names it"""
    R={}
    for f in sorted(glob.glob(INJ+'SFSE/Plugins/StarUIInjector/*.ini')):
        for l in open(f,encoding='utf-8-sig',errors='replace'):
            if l.startswith(';') or '=' not in l:continue
            r=l.split('=',1)[1].split(';')[0];m=re.search(r',\s*([0-9A-Fa-f]{6})\s*$',r)
            if m:
                for c in re.findall(r'(?:StarUIInjector|SettledSystemsFood)\.(\w+)',r)[:1]:R.setdefault(c,m[1])
    return R
OWN=dict(AidInhaler='4E9FB8',AidInjectorPen='D25A48',AidAutoInjector='5E8FC4',AidMedGun='6FB6DA',AidPouchBandage='8FB56A',AidPouchSyringe='5FA79A',AidPouchInhaler='6C9CC8',AidPouchSpray='A988C4',AidPouchPen='D0A04A',AidPillBottle='D8833C',AidAuroraVial='7FD0C0',AidWhiteout='C9D3D6',AidStim='CF5548',AidSpecimenJar='7FB85A',
 GrenadeFrag='7E8F4C',GrenadeImpact='C96A3A',GrenadeShrapnel='B9A05A',GrenadeVortex='7C6CC0',MineFrag='8C8F5C',MineStun='5AA6C8',TeslaPylon='7F8FE0',HealthPlus='F03C3C',DrugHealth='D8443C',Shirt='2F6F7C',Pants='4A5F86',Hat='7A4A28',Boots='7A4622',Belt='7A4622',Gloves='8A5A30',Jacket='6B2E24',Backpack='8A4A22',Mask='5E6E58',CyberArm='A8B0B4',Headphones='3E5E74')
# blades of steel, the axe on a walnut shaft, dark wheels under the vehicles; everything else is ivory and walnut
MADE={**{k:dict(plate='steel',hang='steel') for k in 'BarrowKnife CombatKnife Crucible OsmiumDagger RedeemerBlade Ripshank Tanto UCNavalCutlass Va_ruunPainblade Wakizashi'.split()},
 **{k:dict(plate='wood:6a3a1c',hang='steel') for k in('RescueAxe','Trencher')},**{k:dict(hang='dark') for k in('Rev8','Deimog','Varuun')}}
def jobs(group):
    import icons_art as A,numpy as np
    J=[]
    if group=='kinds':
        J=[(k,f) for k,f in A.HERO.items()]
    elif group in('weapons','injector','food'):
        M=Movie({'weapons':GAME+'weaponicons.swf','injector':INJ+'Interface/StarUIInjector/StarUIInjectorSF Icons.swf','food':INJ+'Interface/StarUIInjector/SettledSystemsFood.swf'}[group]);C={**colours(),**OWN}
        for i,k in enumerate(sorted(M.cls)):
            def f(k=k,i=i):
                a=cover(M,M.cls[k],FIT[group])[0]
                return A.casting(a,1+i%9,**MADE.get(k,{})) if group=='weapons' else A.flat(a,A.toned(C[k]) if k in C else A.IVORY,1+i%9,label_=group=='food' and k not in('Item00003A22','Item00003A23'))
            J.append((k,f))
    if group=='injector':
        cu={'GrenadeFrag':A.olive,**{k:(lambda k=k,h=h:A.solid(cover(M,M.cls[k],62.)[0],A.toned(C[k]) if k in OWN else A.toned(h),A.toned(h),3)) for k,h in dict(MineFrag='D8A040',MineCryo='8FD0F0',MineInferno='F08A3C').items()}}
        J=[(k,cu.get(k,f)) for k,f in J]
    if group=='powers':
        M=Movie(GAME+'playerhudcomponents.gfx');J=[(k[14:],lambda k=k,i=i:A.medallion(cover(M,M.cls[k],62.,box=(771.5,349.5,377,377))[0],1+i%5)) for i,k in enumerate(sorted(q for q in M.cls if q.startswith('ArtifactPower_')))]
    if group=='signs':
        R,H,I=(Movie(p) for p in(GAME+'researchmenu.swf',GAME+'playerhudcomponents.gfx',GAME+'researchicons.swf'));J=list(A.SIGNS.items())
        def sign(M,k,tone,**q):return lambda:A.flat(cover(M,k,62.)[0],tone,3,**q)
        for n,k in(('Chevrons',214),('Arrow',242)):J.append((n,sign(R,k,A.IVORY,rim=2.2,w=1.6)))
        for n,k,t in(('Done',51,A.MOSS),('Doing',52,A.IVORY),('Ready',53,A.AMBER)):J.append((n,sign(R,k,t,rim=1.,w=.4)))
        for i,k in enumerate((69,71,73,75)):J.append(('Corner%d'%i,sign(H,k,A.IVORY,rim=6.,w=4.)))
        T=dict(GastronomyIcon=A.toned('D8B45A'),PharmacologyIcon=A.toned('5FA79A'),WeaponryIcon=A.toned('8FA0AC'),DefaultResearchIcon=A.AQUA)
        for n,t in T.items():J.append((n,lambda n=n,t=t:A.flat(cover(I,I.cls[n],64.)[0],t,3,colours={1:A.GARNET,2:A.IVORY} if n[0]=='P' else None)))
        J.append(('Legendary',lambda:A.flat(cover(I,15,66.)[0],A.AMBER,3)))
    return J
if __name__=='__main__':
    # the module of the same name in art/
    import importlib.util;s=importlib.util.spec_from_file_location('icons_art','/work/art/icons.py');A=importlib.util.module_from_spec(s);sys.modules['icons_art']=A;os.chdir('/work/art');s.loader.exec_module(A)
    if sys.argv[1]=='render':
        g=sys.argv[2];n=int(sys.argv[3]) if len(sys.argv)>3 else 64;J=jobs(g)
        if len(sys.argv)>4:J=J[int(sys.argv[4]):int(sys.argv[5])] if sys.argv[4].isdigit() else [j for j in J if j[0] in sys.argv[4].split(',')]
        if 'MISSING' in os.environ:J=[j for j in J if not os.path.exists(OUT+g+'/'+j[0]+'.npz')]          # only what isn't there yet
        if J:A.sheets(J,n,out=OUT+g+'/')
        if os.environ.get('SHOW'):A.contact([j[0] for j in J],os.environ['SHOW'],out=OUT+g+'/',cols=6,cell=230)
