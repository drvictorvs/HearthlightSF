"""Hearthlight's modelled icons in place of Horizon's flat ones. Used by hudmenu.py, cards.py and shipbuilder.py, for the painted look only: in the minimalistic one the flat icons stay.
A table says which picture stands for which of Horizon's icons and how large it is; look.py puts the pictures into the menu, and the pen (HearthlightInk.sign) lays them where Horizon would draw.
Horizon's own drawing stays in the script behind each of them, for an icon that isn't in the table."""
import os,sys,re,glob;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../menus']
from pmethods import *
OUT='/work/art/out/'
N='ic/horizon/';J='ic/injector/';Q='mk/2';LOC='mk/23'
STONE={k.lower():'stone/'+k for k in('Thermal','Airborne','Corrosive','Radiation')}
# Horizon's name: (picture, size of its longer side in units, how far its middle lies from Horizon's)
CONTEXT=dict(person='Person',item=J+'Parcel',container='Cargo',containerLock='CargoLock',door='Door',doorLock='DoorLock',ship='Ship',vehicle='ic/signs/Vehicle',terminal='Terminal',turret='Turret',generic=LOC)
HUD={**{'i:'+k:v for k,v in dict(heart=('Heart',16,5.5,6),o2=('Tank',20,6,6),vitals=('Jets',17,5,7),planet=('Planet',20,6,6),hazard=('ic/signs/Required',17,6,6),medic=(J+'HealthPlus',16,6,6),ammo=('ic/Ammo',17,6,6),flag=(Q,17,6,7),gun=('ic/kinds/Weapon_Generic',19,7,6),
  vnheart=('Heart',25,9.5,9.5),vno2=('Tank',29,10,9.5)).items()},
 **{'x:'+k:(v,{'generic':16,'vehicle':24,'item':20,'person':20}.get(k,22)) for k,v in CONTEXT.items()},
 **{'g:'+k:(v,30) for k,v in STONE.items()},
 **{'g:'+k:(v,s) for k,v,s in(('buff','Plus',22),('injury','Blood',24),('drink','Water',24),('thirst','Thirst',25),('food','ic/kinds/Food',23),('hunger','Hunger',23),('bone','Bone',24),('burn','Fire',25),('nerve','Brain',24),('lung','Lungs',24),('bandage',J+'DrugBandage',24),
  ('gut','Stomach',24),('infect','Germ',26),('pill','Pill',23),('bolt','ic/signs/Energy',19),('diamond',Q,29),('sun','Sun',16),('moon','Moon',14),('clock','Clock',14))},'g:':('ic/signs/Required',23),
 'c:quest':(Q,15),'c:ship':('mk/32',17),'c:enemy':('ic/signs/Enemy',11),'c:enemyT':('ic/signs/Enemy',14),'c:player':('mk/45',14),'c:outpost':('ic/signs/OutpostDevelopmentIcon',18),'c:loc':(LOC,13),'c:follower':('gloss/Blank',13,0,0,5.6),
 **{'s:'+k:(v,s) for k,v,s in(('planet','Planet',36),('fauna','Paw',20),('flora','Leaf',21),('rock','Ore',20),('trait','Gem',21),('hex:warm',LOC,18),('hex:blue',LOC,18),('hex:violet',LOC,18),('hex:grey','mk/41',18),('cave','Cave',21),('struct','House',22),('qdiamond',Q,20),('vehicle','ic/signs/Vehicle',24),('person','Person',19),('diamond','ic/signs/Recon',15),
  ('ship:blue','Ship',25),('ship:violet','ShipOther',25),('ship:warm','Ship',25),('ship:grey','ShipPale',25))},**{'s:'+k:(v,27) for k,v in STONE.items()},
 **{'m:'+k:(v,s,8,8) for k,v,s in(('medical',J+'HealthPlus',17),('location',LOC,17),('quest',Q,18),('xp','Star',18),('credits','Coin',17),('reaction','Heart',17),('crew',J+'Crew',20),('crime','Cuffs',19),('busy','Clock',17),('','ic/Notes',18))},
 **{'p:'+k:(v,s) for k,v,s in(('ship','Ship',36),('station','Station',38),('space','ic/Star1',32))},
 **{'h:'+k.upper():(v,15) for k,v in STONE.items()},'h:TOXIC':('stone/Airborne',15),'h:ok':('Shield',15),'h:':('ic/signs/Required',15),
 'o:quest':(Q,16),'o:star':('Star',16),'o:weight':(J+'DrugCarry',24),'o:grenade':('ic/Throwables',27,1,-1.5),'o:ammo':('ic/Ammo',21,8,7.5),'o:ammos':('ic/Ammo',27,9.5,12),'o:bust':('Person',33),'o:jet':('Jets',34,0,1),'o:jetlit':('JetsLit',40,0,4),
 'o:info':('Info',17),'o:lock':('Lock',1.45),'o:check':('Tick',1.25),'o:tick':('Tick',15),'o:warn':('ic/signs/Required',20),'o:eye':('Eye',20)}
POWER={os.path.basename(p)[:-4]:'ic/powers/'+os.path.basename(p)[:-4] for p in sorted(glob.glob(OUT+'ic/powers/*.npz'))}
HUD.update({'w:ArtifactPower_'+k:(v,3.3) for k,v in POWER.items()})
# the scales that Horizon gives with an icon, where they aren't 1: a picture is made for each size that is really seen
SCALES={'s:planet':(1,.78),**{'s:hex:'+h:(1,1.15) for h in('warm','blue','violet','grey')},**{'s:ship:'+h:(.6,1,1.15) for h in('warm','blue','violet','grey')},'s:vehicle':(.8,1.15),'s:qdiamond':(1,.75),'o:weight':(.9,.65),'o:grenade':(.6,),'o:lock':(10,20),'o:check':(9,18),**{k:(9,) for k in HUD if k[:2]=='w:'},**{'x:'+k:(1,1.3) for k in CONTEXT}}
MESSAGES={'t:%d'%k:(v,s) for k,v,s in((0,Q,20),(1,'QuestNew',23),(2,'Tick',21),(3,'Tick',21),(4,'Cross',18))}
MESSAGES.update({'v:'+k:(v,s) for k,v,s in(('credits','Coin',23),('crew',J+'Crew',26),('medical',J+'HealthPlus',20),('pause','Pause',20),('rx1','Up1',20),('rx2','Up2',21),('rx-1','Down1',20),('rx-2','Down2',21),('','Info',22))});MESSAGES['o:person']=('Person',40)
DIALOGUE={'o:person':('Person',40),'d:speech':(J+'DrugSpeech',1.12),'d:ok':('Tick',1.1),'d:no':('Cross',1.)}
DSCALES={'d:speech':(20,),'d:ok':(20,),'d:no':(20,)}
MARKS={k:v for k,v in HUD.items() if k=='s:vehicle' or k[:6] in('s:hex:','s:ship')}
# the ship builder: kinds of parts, and the signs that tell the player something. What belongs to its windows (arrows, crosses, pins, eyes, docks, ticks on a button) stays a line in the brass's colour
PARTS={**{'b:cat:'+k:(v,s) for k,v,s in(('weapons','Gun',1.3),('engines','Engine',1.25),('reactors','Reactor',1.2),('gravdrives','GravDrive',1.2),('shields','Shield',1.15),('fueltanks','Fuel',1.2),('cargo','Cargo',1.15),('cockpits','Cockpit',1.25),('habs','Hab',1.25),('bays','Bay',1.25),('dockers','Docker',1.2),('gear','Legs',1.2),('structural','Truss',1.25),('equipment','Gear',1.15),('other',LOC,1.05))},
 **{'b:'+k:(v,s) for k,v,s in(('warn','ic/signs/Required',1.1),('alert','ic/signs/Error',1.1),('info','Info',1.1),('question','Query',1.1),('globe','Planet',1.15),('lock','Lock',1.15),('checkCircle','Tick',1.1),('xCircle','Cross',1.),('pause','Pause',1.1))}}
PSCALES={k:(14,18,24) if k[2:5]=='cat' else (14,20) for k in PARTS}
PX=2.2                                  # pixels for one unit at the size it is seen at: enough for 4K, not so much that 1440p skips some
def full(p):return p if '/' in p else N+p
def library(table,scales={}):
    """(pieces for look.add, text of the class HearthlightSigns)"""
    import look
    need={}
    for k,v in table.items():
        for s in scales.get(k,(1,)):need.setdefault(full(v[0]),set()).add(round(v[1]*s,1))
    more={};art=[];n=0
    for p,S in sorted(need.items()):
        got=[]
        for s in sorted(S,reverse=True):
            if not got or s<got[-1]/1.3:got.append(s)
        L=[]
        for s in sorted(got):
            c='Sign%d'%n;n+=1;w,h=look.sign_size(p,round(s*PX));more[c]=('icon:%s:%d'%(p,round(s*PX)),w,h,None,None);m=max(w,h);L.append('[%s,Hearthlight%s,%.4f,%.4f]'%(s,c,w/m,h/m))
        art.append('"%s": [%s]'%(p,','.join(L)))
    txt='package\n{\n   /** written by signs.py: what stands for which of Horizon\'s icons, and the pictures by size */\n   public class HearthlightSigns\n   {\n      public static const LIST:Object = {%s};\n      public static const ART:Object = {%s};\n   }\n}\n'%(
     ',\n         '.join('"%s": ["%s",%s]'%(k,full(v[0]),','.join('%s'%x for x in (tuple(v[1:])+(0,0))[:max(3,len(v)-1)])) for k,v in table.items()),',\n         '.join(art))
    return more,txt
# ---- hooks
def q(f,n):return 'callproperty '+PUB%f+', %d'%n
def sign(to,kind,x,y,k='pushbyte 1',a='pushbyte 1',col='pushbyte 0'):
    L=['getlex '+INK]
    for z in(to,kind,x,y,k,a,col):L+=[z] if isinstance(z,str) else z
    return L+[q('sign',7)]
def sole(to,kind,x='pushbyte 0',y='pushbyte 0',k='pushbyte 1',a='pushbyte 1',col='pushbyte 0',keep='pushfalse'):
    L=['getlex '+INK]
    for z in(to,kind,x,y,k,a,col,keep):L+=[z] if isinstance(z,str) else z
    return L+[q('sole',8)]
def kind(pre,*loc):return ['pushstring "%s"'%pre]+[x for l in loc for x in([l,'add'] if isinstance(l,str) else list(l)+['add'])]
_n=[0]
def orelse(cond,then=('returnvoid',)):
    """the condition's yes ends the method (or does 'then')"""
    _n[0]+=1;l='hlsign%d'%_n[0];return '\n'.join([*cond,'iffalse '+l,*then,l+':'])
def start(t,code,ms=14):return first(t,code,ms)
def boundary(L,i):
    """the line where the statement that line i belongs to begins: after the last call, assignment or label"""
    while i>0 and not re.match(r'(callpropvoid|setlocal|setproperty|initproperty|pop$|pushscope|jump|iffalse|iftrue|if|ofs\w+:|hl\w+:|kill)',L[i-1]):i-=1
    return i
def prior(t,marker,code,nth=0,back=0,ms=14):
    """code put in before the statement that holds the nth line that matches marker, or 'back' statements earlier"""
    L=t.split('\n');at=[i for i,l in enumerate(L) if re.search(marker,l)];assert len(at)>nth,marker;i=boundary(L,at[nth])
    for _ in range(back):i=boundary(L,i-1)
    t='\n'.join(L[:i]+code.split('\n')+L[i:]);return head(t,maxstack=max(ms,int(re.search(r'(?m)^maxstack (\d+)',t)[1])+6))
def loc(n):return 'getlocal%d'%n if n<4 else 'getlocal %d'%n
def hud(M,E):
    """E: the edits made so far; the hooks go into them"""
    ME='QName(PrivateNamespace("HUDMenu"),"%s")';T=lambda f:E.get(f,M[f]);own=lambda v:['getlocal0','getproperty '+ME%v]
    def put(f,cond,then=('returnvoid',)):E[f]=start(T(f),orelse(cond,then))
    put('hzIconDraw',sole(loc(1),kind('i:',loc(2))))
    for f,v in(('hzPpLayout','hzPp'),('hzDrawCompassMarkers','hzCmpMarks'),('hzJ19Sync','hzJ19Bolt')):E[f]=penned(T(f),v)
    # the context icons come through hzIconDraw, which hands on the sprite's Graphics: a pen in their case
    t=T('hzIconDraw');L=t.split('\n');i=[n for n,l in enumerate(L) if G.match(l)];assert len(i)==1;L[i[0]:i[0]+1]=['getlex '+INK,'swap','callproperty '+PUB%'card'+', 1'];E['hzIconDraw']=head('\n'.join(L),maxstack=14)
    put('hzTgCtxGenericArt',sign(loc(1),'pushstring "x:generic"','pushbyte 0','pushbyte 0'))
    put('hzT19CtxFill',sign(loc(1),kind('x:',loc(2)),loc(3),loc(4),[loc(5),'pushbyte 18','divide']))
    put('hzGlyph',sign(loc(1),kind('g:',loc(2)),loc(3),loc(4)))
    put('hzT19Star',sign(loc(1),'pushstring "o:star"',loc(2),loc(3)))
    put('hz26Weight',sign(loc(1),'pushstring "o:weight"',loc(2),loc(3),loc(5)))
    put('hz26Grenade',sign(loc(1),'pushstring "o:grenade"',loc(2),loc(3),loc(5)))
    put('hz30Lock',sign(loc(1),'pushstring "o:lock"',loc(2),loc(3),loc(4)));put('hz30Check',sign(loc(1),'pushstring "o:check"',loc(2),loc(3),loc(4)));put('hzsCheck',sign(loc(1),'pushstring "o:tick"',loc(2),loc(3),loc(5)))
    put('hzEqDrawAmmoIcon',sole(own('hzEqAmmoIcon'),'pushstring "o:ammos"'))
    put('hzCmpMark19',sign(loc(1),kind('c:',loc(2)),loc(3),own('hzCmpMY'),'pushbyte 1',loc(4),['getlocal0','callproperty '+ME%'hz27FolCol'+', 0']))
    put('hzsIcon',sign(loc(1),kind('s:',loc(2)),loc(3),loc(4),loc(6),'pushbyte 1',loc(5)))
    put('hzMsglogKindIcon',sign(loc(1),kind('m:',loc(4)),loc(2),loc(3),'pushbyte 1',[loc(6),'pushdouble 1.1','multiply']))
    # the seal of a power, on its dish
    put('hz26PowIcon',sole(own('hz26PowGly'),kind('w:',own('hz26PowKey')),loc(1),loc(2),loc(3)),[*own('hz26PowHold'),'pushfalse','setproperty '+PUB%'visible',*own('hz26PowGly'),'pushtrue','setproperty '+PUB%'visible',*own('hz26PowGly'),loc(4),'iffalse hldim','pushbyte 1','jump hldone','hldim:','pushdouble 0.75','hldone:','convert_d','setproperty '+PUB%'alpha','returnvoid'])
    # the captain's portrait: the disc and its ring stay
    t=T('hz26Bust');E['hz26Bust']=prior(t,r'pushdouble 0\.95$',orelse(sign(loc(1),'pushstring "o:bust"',loc(2),loc(3))))
    # the settings window's round i: what makes it a button comes last and stays
    for f in('hz51InfoIcon','hz35InfoIcon'):
        t=T(f);L=t.split('\n');e=max(i for i,l in enumerate(L) if '"hzSetHits"' in l);e=boundary(L,e);L[e:e]=['hlhits:'];t='\n'.join(L)
        c='\n'.join([*sign(loc(2),'pushstring "o:info"',loc(3),loc(4),'pushbyte 1',[loc(7),'iffalse hlda','pushbyte 1','jump hldb','hlda:','pushdouble 0.85','hldb:','convert_d']),'iftrue hlhits'])
        if f=='hz51InfoIcon':L=t.split('\n');d=next(i for i,l in enumerate(L) if '"hz51Disk"' in l);d=max(i for i,l in enumerate(L[:d]) if l.startswith('setlocal'))+1;L[d:d]=c.split('\n');E[f]=head('\n'.join(L),maxstack=14)      # before the whole call: one of its values is chosen by a condition
        else:E[f]=first(t,c,14)
    E['hz37DrawWarn']=warn(T('hz37DrawWarn'))
    E['hz26StDraw']=prior(T('hz26StDraw'),r'pushdouble 16\.5$',orelse(sign(loc(13),'pushstring "o:eye"','pushbyte 24',loc(15))),back=1)
    # the jetpack on its disc
    t=T('hzJ19Draw');L=t.split('\n');c=[i for i,l in enumerate(L) if l.startswith('callpropvoid') and '"clear"' in l];assert len(c)==2;g=L[c[1]-1];e=boundary(L,next(i for i,l in enumerate(L) if '"hzJ19Sync"' in l));assert L[e]=='getlocal0',L[e-2:e+2]
    L[e:e]=['hljet:'];L[c[1]+1:c[1]+1]=[*sign(g,['pushstring "o:jet"',*own('hzJetRech'),'iffalse hlja','pushstring ""','jump hljb','hlja:','pushstring "lit"','hljb:','add'],'pushbyte 0','pushbyte 0'),'iftrue hljet'];E['hzJ19Draw']=head('\n'.join(L),maxstack=16)
    E['hzQDraw19']=leap(T('hzQDraw19'),r'pushbyte 1$',sign(loc(2),'pushstring "o:quest"','pushbyte 20','pushbyte 18'),r'"hzQSync"',nth=-1)      # the small diamond of the compact quest strip
    # the strip that warns of a hazard: its stone in place of a bar and a dot
    t=T('hzHsDraw');L=t.split('\n');a=next(i for i,l in enumerate(L) if '"hzPanel"' in l)+1;e=boundary(L,next(i for i,l in enumerate(L) if '"hzHsCm"' in l));assert sum('"drawCircle"' in l for l in L[a:e])==1 and sum('"drawRoundRect"' in l for l in L[a:e])==1
    L[e:e]=['hlhaz:'];L[a:a]=[*sign(loc(1),['pushstring "h:"',*own('hzHsSt'),'pushbyte 1','ifeq hlhb','pushstring "ok"','jump hlhd','hlhb:',*own('hzHsSrc'),'pushbyte 4','ifne hlhc','pushstring "RADIATION"','jump hlhd','hlhc:',*own('hzHsWord'),'coerce_s','hlhd:','add'],'pushdouble 13.5',[loc(4),'pushbyte 2','divide'],col=loc(8)),'iftrue hlhaz'];E['hzHsDraw']=head('\n'.join(L),maxstack=16)
    # the cartridges beside the ammunition
    t=T('hzE19Draw');E['hzE19Draw']=cart(t,own,ME)
    # the weapon in hand
    t=T('hzE19PlaceIcons');i=t.rindex('\nreturnvoid\n');E['hzE19PlaceIcons']=head(t[:i]+'\n'+'\n'.join(['getlex '+INK,*own('hzE19Sym'),*own('hzE19SymObj'),*own('hzE19SymName'),'getlocal0','callproperty '+ME%'hzE19Box'+', 0','callpropvoid '+PUB%'arms'+', 4'])+t[i:],maxstack=10)
    # a ship, a station or open space on the card of the place
    t=T('hzPpDrawIcon');L=t.split('\n');i=[n for n,l in enumerate(L) if '"hzPpKind"' in l and L[n+1]=='coerce_s'];assert len(i)==1;dsc=next(L[n-1] for n,l in enumerate(L) if G.match(l));L[i[0]-1:i[0]-1]=orelse(sole(dsc,kind('p:',own('hzPpKind')),keep='pushtrue')).split('\n');E['hzPpDrawIcon']=head('\n'.join(L),maxstack=16)
    return E
def penned(t,v):
    """the sprites whose name begins with v draw with the pen"""
    L=t.split('\n');o=[];n=0
    for i,l in enumerate(L):
        if G.match(l) and v in L[i-1]:o+=['getlex '+INK,'swap','callproperty '+PUB%'card'+', 1'];n+=1
        else:o.append(l)
    assert n,v;return head('\n'.join(o),maxstack=int(re.search(r'(?m)^maxstack (\d+)',t)[1])+2)
def warn(t):
    """the triangle beside a warning in the settings window: its words come after it"""
    L=t.split('\n');w=boundary(L,next(i for i,l in enumerate(L) if '"hzWT"' in l));L[w:w]=['hlwords:'];t='\n'.join(L);f=[i for i,l in enumerate(L) if '"beginFill"' in l];m=[i for i,l in enumerate(L) if '"moveTo"' in l][0];b=max(i for i in f if i<m);i=boundary(L,b)
    a=L[i:b];x,y=L[m-4],L[m-3];assert x.startswith('getlocal') and y.startswith('getlocal') and L[m-5]==a[0],L[m-6:m]
    L[i:i]=[*sign(a[0],'pushstring "o:warn"',x,y),'iftrue hlwords'];return head('\n'.join(L),maxstack=14)
def cart(t,own,ME):
    L=t.split('\n');c=next(i for i,l in enumerate(L) if '"hzE19Cart"' in l);i=boundary(L,c);e=max(n for n,l in enumerate(L) if '"hzE19Clip"' in l);e=boundary(L,e);L[e:e]=['hlclip:'];L[i:i]=[*sole(own('hzE19Cart'),'pushstring "o:ammo"'),'iftrue hlclip'];return head('\n'.join(L),maxstack=14)
def leap(t,frm,cond,to,nth=0,ms=14):
    """where the condition says yes, what lies between two statements is left out; 'to' finds the line in the text after 'frm'"""
    _n[0]+=1;l='hlsign%d'%_n[0];L=t.split('\n');a=[i for i,x in enumerate(L) if re.search(frm,x)][nth];b=next(i for i in range(a+1,len(L)) if re.search(to,L[i]));b=boundary(L,b);a=boundary(L,a);assert a<b
    L[b:b]=[l+':'];L[a:a]=[*cond,'iftrue '+l];return head('\n'.join(L),maxstack=max(ms,int(re.search(r'(?m)^maxstack (\d+)',t)[1])+8))
def speaker(t,after):
    """the person in the ring of the speaker's card: pushdouble 0.9 begins the head"""
    return leap(t,r'pushdouble 0\.9$',sign('getlocal 6','pushstring "o:person"',['pushbyte 46','getlocal2','multiply'],['pushbyte 43','getlocal2','multiply'],loc(2)),after)
def messages(M,E):
    T=lambda f:E.get(f,M[f])
    E['hzcToastIcon']=first(T('hzcToastIcon'),orelse(sign(loc(1),kind('t:',loc(2)),loc(3),loc(4),loc(5))),14)
    # (g,glyph,dir,cx,cy,z,col): a reaction has one or two arrows, up or down
    E['hzcV3Icon']=first(T('hzcV3Icon'),orelse(sign(loc(1),['pushstring "v:"',loc(2),'add',loc(2),'pushstring "rx"','ifeq hlrx','pushstring ""','jump hlrxd','hlrx:',loc(3),'convert_s','hlrxd:','add'],loc(4),loc(5),loc(6))),14)
    E['hzcDrawSpeaker']=speaker(T('hzcDrawSpeaker'),r'"hzcSet"');return E
def dialogue(M,E):
    T=lambda f:E.get(f,M[f]);mid=lambda p,s,f:[loc(p),loc(s),'pushdouble %s'%f,'multiply','add']
    E['hzdDrawSpeaker']=speaker(T('hzdDrawSpeaker'),r'"hzdText"')
    E['hzdPmSpeech']=first(T('hzdPmSpeech'),orelse(sign(loc(1),'pushstring "d:speech"',mid(2,4,.5),mid(3,4,.5),loc(4))),14)
    E['hzdPmMark']=first(T('hzdPmMark'),orelse(sign(loc(1),['pushstring "d:"',loc(6),'iffalse hlno','pushstring "ok"','jump hlmk','hlno:','pushstring "no"','hlmk:','add'],mid(2,4,.5),mid(3,4,.5),loc(4))),14);return E
def scanner(M,E):
    """the marks on the world: Horizon draws the icon and then the distance"""
    E['hzsHostMkPaint']=leap(E.get('hzsHostMkPaint',M['hzsHostMkPaint']),r'"graphics"',sole(loc(1),kind('s:',loc(4)),k='pushdouble 1.15',col=loc(6)),r'"numChildren"');return E
def quick(M,E):
    """icons that Hearthlight has a picture of are not painted in one colour"""
    _n[0]+=1;l='hlsign%d'%_n[0];H_='QName(PackageNamespace(""),"%s")'
    # the slots past the twelfth get their icon from the script: one of the same kind
    old='constructprop QName(PackageNamespace("Components"),"ImageFixture"), 0';x=E.get('hzqExtMake',M['hzqExtMake']);find='findpropstrict QName(PackageNamespace("Components"),"ImageFixture")';assert x.count(old)==1 and x.count(find)==1
    E['hzqExtMake']=x.replace(old,'constructprop '+H_%'HearthlightIcon'+', 0').replace(find,'findpropstrict '+H_%'HearthlightIcon')
    E['hzqApplyIconTint']=first(E.get('hzqApplyIconTint',M['hzqApplyIconTint']),'\n'.join([loc(1),'getlex '+H_%'HearthlightIcon','istypelate','iffalse '+l,loc(1),'getproperty '+PUB%'modelled','iffalse '+l,loc(1),'getproperty '+PUB%'transform','findpropstrict QName(PackageNamespace("flash.geom"),"ColorTransform")','constructprop QName(PackageNamespace("flash.geom"),"ColorTransform"), 0','setproperty '+PUB%'colorTransform','returnvoid',l+':']),6)
    return E
def builder(M,E):
    """icon(g,kind,x,y,size,colour,alpha): x and y are its upper left corner"""
    mid=lambda p:[loc(p),loc(5),'pushbyte 2','divide','add']
    E['icon']=first(E.get('icon',M['icon']),orelse(sign(loc(1),kind('b:',loc(2)),mid(3),mid(4),loc(5),loc(7),loc(6))),14);return E
