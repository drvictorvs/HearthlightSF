"""Checks an installer folder: python3 fomodtest.py [PARTS] [file with the names of files that the mods in a setup have]
The format's own rules, then installs as Mod Organizer 2 makes them: what opens preselected, and what every combination of choices puts in place."""
import sys,os,itertools,random
import pyfomod;from lxml import etree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fomod as F
PLUGIN=('.esp','.esm','.esl')
def tree(d):return {os.path.relpath(os.path.join(a,f),d).replace(os.sep,'/').lower():os.path.join(a,f) for a,_,x in os.walk(d) for f in x}
class Pack:
    def __init__(s,W):
        s.W=W;s.d=etree.parse(W+'fomod/ModuleConfig.xml');s.T={};x=etree.XMLSchema(etree.parse(os.path.join(os.path.dirname(pyfomod.__file__),'fomod.xsd')));assert x.validate(s.d),x.error_log
        for f in s.d.iter('folder'):
            p=f.get('source').replace('\\','/');assert os.path.isdir(W+p),p;assert not f.get('destination');s.T.setdefault(p,tree(W+p));assert s.T[p],'empty: '+p
        for i in s.d.iter('image','moduleImage'):assert os.path.isfile(W+i.get('path').replace('\\','/')),i.get('path')
        s.core=s.T['Core'];s.steps=s.d.findall('installSteps/installStep')
    def holds(s,q,have,anyfile):
        """as MO2 answers: without use_any_file only plugins can be found"""
        return all((x.get('state')!='Missing')==(x.get('file').lower() in have and(anyfile or x.get('file').lower().endswith(PLUGIN))) for x in q.iter('fileDependency'))
    def open(s,have=(),anyfile=True,change={}):
        """{(step, group): [names]} as the pages open, like FomodInstallerDialog::activateCurrentPage, then with the changes"""
        have={x.lower().replace('/','\\') for x in have}|{F.ALWAYS.lower()};R={}
        for st in s.steps:
            v=st.find('visible')
            if v is not None and not s.holds(v,have,anyfile):continue
            for g in st.iter('group'):
                t=g.get('type');k=(st.get('name'),g.get('name'));L=[]
                for p in g.iter('plugin'):
                    y=p.find('typeDescriptor/type')
                    if y is None:y=next((q.find('type') for q in p.iter('pattern') if s.holds(q.find('dependencies'),have,anyfile)),p.find('typeDescriptor/dependencyType/defaultType'))
                    L.append((p.get('name'),y.get('name')))
                rec=[n for n,y in L if y in('Recommended','Required')]
                if t=='SelectExactlyOne':assert len(rec)==1,(k,rec)
                R[k]=change.get(k[1],rec)
        return R
    def install(s,picks):
        """{target: (source folder, file)}. Two folders with one file, neither of them Core, would be settled by a hidden order: that must not happen"""
        flags={};src=[]
        for st in s.steps:
            for g in st.iter('group'):
                for p in g.iter('plugin'):
                    if p.get('name') in picks.get((st.get('name'),g.get('name')),()):
                        src+=[f.get('source').replace('\\','/') for f in p.find('files')];flags.update({f.get('name'):f.text for f in p.iter('flag')})
        for q in s.d.findall('conditionalFileInstalls/patterns/pattern'):
            if all(flags.get(x.get('flag'))==x.get('value') for x in q.iter('flagDependency')):src+=[f.get('source').replace('\\','/') for f in q.find('files')]
        o={k:('Core',v) for k,v in s.core.items()};n=0
        for p in src:
            for k,v in s.T[p].items():
                assert o.get(k,('Core',))[0]=='Core','%s is in %s and %s'%(k,o[k][0],p);o[k]=(p,v)
        return o
MK='ChronoMark MK II';HUD={'Container list, item card and messages':'Container list','Watch and health':'Watch and health','Subtitles':'Subtitles','Menus that only these mods have':''}
def main(W,have):
    P=Pack(W);print('format rules, folders and pictures: passed');base=P.open()
    groups=[(st.get('name'),g.get('name'),g.get('type'),[p.get('name') for p in g.iter('plugin')]) for st in P.steps for g in st.iter('group')]
    sets=lambda t,N:[[n] for n in N] if t=='SelectExactlyOne' else [list(c) for r in range(len(N)+1) for c in itertools.combinations(N,r)] if t=='SelectAny' else [N]
    # which files belong to a group
    own={};opt={(s,g,o.name):o for s,g,o in F.options()}
    for s,g,t,N in groups:
        for n in N:
            o=opt[s,g,n];fs=set(P.T[o.folder]) if o.folder else set()
            both=[set(P.T[f]) for c,f in F.BOTH if o.flag and c[1]==tuple(o.flag)];fs|=set().union(*both)      # what two choices decide belongs to the menu's own group
            for f in fs:
                if not f.startswith('docs/'):assert own.setdefault(f,g)==g,(f,own[f],g)
            if o.files and o.folder:assert {x.lower() for x in o.files}=={x for x in fs if not x.startswith('docs/')} and all(b==both[0] for b in both),(n,o.folder)
    print('no file is in two groups:',len(own),'files that depend on a choice')
    # every option of every group beside every option of every other one, and every combination of the two boxes that share the character creator
    n=0;alone={}
    start={(s,g):[N[0]] if t=='SelectExactlyOne' else N if t=='SelectAll' else [] for s,g,t,N in groups}
    def check(picks):
        nonlocal n
        n+=1;r=P.install(picks);creator=picks['Character and missions','Character creator'][0],picks['Look and screen',PAGES][0]
        want={}
        for s,g,t,N in groups:
            for name in picks.get((s,g),()):
                o=opt[s,g,name]
                if o.folder:want.update({k:o.folder for k in P.T[o.folder]})
        f={('Vanilla','Dark leather'):'Dark pages/Character creator',('CharGenMenu','Light paper'):'Patches/CharGenMenu/Light paper',('CharGenMenu','Dark leather'):'Patches/CharGenMenu/Dark leather'}.get(creator)
        if f:want.update({k:f for k in P.T[f]})
        look=picks['HUD','Look of the HUD'][0]
        for g,part in HUD.items():
            m=picks.get(('HUD',g) if part else ('Extras',g),['Vanilla']);m=(opt['HUD',g,m[0]].flag[1] if m[0]!='Vanilla' else 'Vanilla') if part else MK if MK in m else ''
            if m and not(look=='Wood and brass' and m=='Vanilla'):f='HUD look/%s/%s'%(look,part if m=='Vanilla' else m);want.update({k:f for k in P.T[f]})
        signs=picks['Icons','Category icons in the inventory'][0];items=picks['Items, building and ships','Inventory, containers and trade'][0]
        if (signs,items)!=('Modeled','Vanilla'):f='Category icons/%s/%s'%(signs,items);want.update({k:f for k in P.T[f]})
        if picks['Icons','Faction icons'][0]=='Modeled' and picks['Dialogue and travel','Loading screen'][0]=='Transit Report':f='Faction icons for Transit Report';want.update({k:f for k in P.T[f]})
        assert all(r[k][0]==want.get(k,'Core') for k in r) and not set(want)-set(r),'not what was picked'
        return r
    PAGES=next(g for s,g,t,N in groups if 'Dark leather' in N)
    for (s1,g1,t1,N1),(s2,g2,t2,N2) in itertools.combinations(groups,2):
        for a in sets(t1,N1):
            for b in sets(t2,N2):check({**start,(s1,g1):a,(s2,g2):b})
    R=random.Random(1)
    for _ in range(3000):check({(s,g):R.choice(sets(t,N)) for s,g,t,N in groups})
    print('every pair of choices and 3000 whole installs:',n,'combinations, each gives exactly the files that were picked')
    a=check(start);b=check({**start,('Look and screen','Screen'):['Ultrawide']});print('Ultrawide adds only:',sorted(set(b)-set(a)),'and changes:',[k for k in a if a[k]!=b[k]])
    wide=('inventorymenu containermenu bartermenu armorcraftingmenu drugscraftingmenu foodcraftingmenu industrialcraftingmenu weaponscraftingmenu datamenu statusmenu skillsmenu missionmenu shipcrewmenu researchmenu pausebackgroundassets chargenmenu workshopbuildermenu').split();c=0
    import zlib
    for p,T in P.T.items():
        for k,f in T.items():
            m=k.split('/')[-1].replace('_lrg','')[:-4]
            if k.startswith('interface/') and m in wide:
                q=open(f,'rb').read();q=zlib.decompress(q[8:]) if q[:3]==b'CWS' else q;c+=1;assert b'HearthlightWide' in q or b'HearthlightPage' in q or m=='workshopbuildermenu','no wide layout: %s/%s'%(p,k)
    sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/../menus'];import blocknames as N;B=[p for p in N.files([W]) if N.doubles(N.movie(p)[1])];assert not B,B;print('every script block has a name of its own')
    print('wide layout in all',c,'versions of the',len(wide),'menus that the plugin frees')
    def show(title,picks):
        print('\n'+title)
        for (s,g),v in picks.items():
            if g not in('Always installed','Please read this'):print('   %-32s %s'%(g[:32],', '.join(v) or '-'))
    show('NO OTHER MODS, first install',base)
    if have:
        show('THIS SETUP, its mods seen',P.open(have));show('THIS SETUP, use_any_file off, or Vortex',P.open(have,False))
        first=[x for x in have if 'docs' not in x.lower()[:5] and x.lower() not in('interface/creditsmenu.swf','interface/playerhudcomponents_lrg.gfx','sfse/plugins/hearthlightwide.dll') and not x.lower().startswith('shadersfx')]
        q=P.open(first);print('\nFirst install with the same mods, other than with an earlier Hearthlight:',{k[1]:(v,P.open(have)[k]) for k,v in q.items() if v!=P.open(have)[k]} or 'the same')
if __name__=='__main__':
    a=sys.argv[1:];W=(a[0].rstrip('/') if a else F.PARTS.rstrip('/'))+'/';main(W,[l.strip() for l in open(a[1],encoding='utf-8') if l.strip()] if len(a)>1 else [])
