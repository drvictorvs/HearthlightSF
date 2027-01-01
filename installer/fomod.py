"""Builds the installer: python3 fomod.py
Core and the optional parts come from the finished tree of the game's own menus (C), the patches from the themed copies of other mods' files (M).
Only patches whose licence or author allows it belong in the list."""
import os,sys,shutil,subprocess,hashlib,re,zlib
from xml.sax.saxutils import escape as X,quoteattr as Q
sys.path[:0]=['/work/core'];from diffed import C,M,norm
V='2.20.0';ART='/work/core/pictures/'
L=lambda *n:[x+s for x in n for s in('','_lrg')]
swf=lambda *n:['Interface/%s.swf'%x for x in n];gfx=lambda *n:['Interface/%s.gfx'%x for x in n]
P='SFSE\\Plugins\\';I='Interface\\'
# Mod Organizer 2 answers "missing" for every file that isn't an esp, esm or esl, as long as the setting use_any_file of its Fomod Installer is off, and off is what
# it comes with. This file is on every PC that runs the game, so "missing" means that the installer can't see the mods. Then a page says so.
ALWAYS='Starfield - Interface.ba2'
# key, name, author, Nexus id, may be shared, files, file that shows the mod is there, licence and note, picture
PATCH=[
 ('Transit Report','Transit Report','JerKnuts',18687,1,swf('loadingmenu','fadermenu'),P+'LSCNativeBridge.dll','GPL','transit','Its loading screen with statistics, experience, clock and badge.'),
 ('OSF Settings','OSF Settings','ozooma10',18326,1,swf(*L('osfsettingsmenu')),P+'OSFSettings.dll','GPL','osf','Cream lettering in place of white. The rest of its page already takes this look from the game\'s settings menu.'),
 ('Spacefaring Economy','Spacefaring Economy','rbt - S1NDERION',12022,1,swf(*L('spaceshipinfomenu')),'rbt_SpacefaringEconomy.esm','CC','economy','Its ship page with the added trade figures.'),
 ('Transporter','Transporter','drvictorvs',0,1,swf(*L('transportercomponent','transportercountdown','transporter_sf_countdown')),P+'Transporter_SF.dll','','transporter','The menus of the Transporter mod.'),
 ('Enhanced Subtitles','Enhanced Subtitles','Seb263',1914,1,gfx(*L('hudmessagesmenu'))+['Interface/Enhanced Subtitles - My Edits.ini'],I+'Enhanced Subtitles.ini','OWN','','Its subtitles, with Hearthlight\'s messages and quest notices around them. Brings its own Enhanced Subtitles - My Edits.ini for the colours of the text.'),
 ('Enhanced Dialogue Interface','Enhanced Dialogue Interface','Seb263',871,1,['Interface/Enhanced Dialogue Interface - Preset.ini'],I+'Enhanced Dialogue Interface.ini','INI','','Hearthlight\'s colours for its conversation menu, as a settings file that the mod reads by itself. The menu stays the mod\'s own, so let Enhanced Dialogue Interface win over Hearthlight.'),
 ('Skill Menu UI Overhaul','Skill Menu UI Overhaul','LX6R',18393,1,swf(*L('skillsmenu')),I+'SkillsMenuRedesign.ini','YES','skillmenu','Its skill menu in leather, mahogany and brass. Made from version 1.5.0.'),
]
LOW='/work/core/compact/';ROWS=['%s%s.swf'%(n,x) for n in('missionmenu','shipcrewmenu') for x in('','_lrg')]        # menus/compact.py
NIGHT='/work/core/dark/';PAGES=sorted(os.listdir(NIGHT))        # menus/night.py
OVER={'Skill Menu UI Overhaul':'/work/output/skillmenu/','Enhanced Subtitles':'/work/core/subtitles/','Enhanced Dialogue Interface':'/work/output/dialogue/'}        # skill-menu-ui-overhaul/build.sh, menus/subtitles.py, enhanced-dialogue-interface/settings.py
def source(p,f):
    q=OVER.get(p[0],'')+f.split('/')[-1];return q if p[0] in OVER and os.path.isfile(q) else M[f] if f in M else C[f]
FX=lambda k:k.startswith('SFSE/Plugins/HearthlightFX') or k.startswith('SFSE/Plugins/OSF/')
LI=lambda k:k.startswith('SFSE/Plugins/Liftoff/');WI=lambda k:k.startswith('SFSE/Plugins/HearthlightWide');SH=lambda k:k.startswith('shadersfx/')
def put(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True);shutil.copyfile(src,dst)
    b=open(dst,'rb').read()
    if b[:3]==b'CWS':open(dst,'wb').write(b[:8]+zlib.compress(zlib.decompress(b[8:]),0))       # stored: the archive finds shared pictures
crlf=lambda s:s.replace('\r\n','\n').replace('\n','\r\n').encode()
def note(p):
    k,n,a,i,free,fs,see,lic,pic,d=p;t=['HEARTHLIGHT %s - PATCH FOR %s'%(V,n.upper()),'',('Hearthlight\'s HUD messages for %s, by %s.' if lic=='OWN' else 'Hearthlight\'s colours for %s, by %s.' if lic=='INI' else 'Themed versions of files from %s, by %s.')%(n,a)]
    if i:t+=['nexusmods.com/starfield/mods/%d'%i]
    t+=['The original mod is needed. '+('Its menu is not included, so let the mod win\nover Hearthlight.' if lic=='INI' else 'Let this patch win over it.'),'','FILES']+['  '+f for f in fs]
    if lic=='GPL':t+=['','LICENCE','The files are under the GNU GPL 3.0, like the original.' if k!='Transit Report' else 'The files are under the GNU GPL 3.0 or later, like the original\'s code.',
        {'Transit Report':'Changed: the look, the layout of the loading screen and its scripts, and\nHearthlight\'s own badge. The original\'s artwork is not included.','OSF Settings':'Changed: the colour of the lettering. Its scripts are as they were.'}[k],'The source of the changes is at github.com/drvictorvs/HearthlightSF.','The licence is in Docs\\Hearthlight\\GPL-3.0.txt.']+(['github.com/JerKnuts/Transit-Report'] if k=='Transit Report' else ['github.com/ozooma10/osf-settings'])
    if lic=='CC':t+=['','LICENCE','The files are under Creative Commons Attribution-ShareAlike 4.0, like the','original: creativecommons.org/licenses/by-sa/4.0','Changed: the look of the ship information menu.']
    if lic=='OWN':t+=['','The two menu files are Hearthlight\'s own, made from the game\'s files. They load','the subtitles from the original mod and contain nothing of it.']
    if lic=='INI':t+=['','The file is Hearthlight\'s own and contains nothing of the mod. The mod reads it\nafter its own settings. To change something, use your own\n"Enhanced Dialogue Interface - My Edits.ini", which wins over it.']
    if lic=='YES':t+=['','Made from the files of version 1.5.0 and shared with LX6R\'s permission.','Changed: the look. The menu works as before.']
    return '\n'.join(t)+'\n'
def build():
    W='/work/core/fomod/';shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'fomod/images')
    ps=[p for p in PATCH if p[4]];own={f for p in PATCH for f in p[5] if p[0]=='Transporter'}
    for k,s in C.items():
        if k.startswith('Docs/'):continue
        d='Video/' if k.startswith('Video/') else 'Hearthlight FX/' if FX(k) else 'Liftoff theme/' if LI(k) else 'Ultrawide menus/' if WI(k) else 'Warm tone shaders/' if SH(k) else None if k in own else 'Core/'
        if d is None:continue
        put(s,W+({'Video/':'Fireside video/'}.get(d,d))+k)
    D=W+'Core/Docs/Hearthlight/';os.makedirs(D);open(D+'Read me.txt','wb').write(crlf(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'Read me.txt'),encoding='utf-8').read()))
    for f in('GPL-3.0.txt','GPL exceptions.txt','Libre Franklin OFL 1.1.txt'):shutil.copyfile('/work/core/pkg/Docs/Hearthlight/'+f,D+f)
    for f in ROWS:put(LOW+f,W+'Compact rows/Interface/'+f)
    for f in PAGES:put(NIGHT+f,W+'Dark pages/Interface/'+f)
    for p in ps:
        for f in p[5]:put(source(p,f),W+'Patches/%s/'%p[0]+f)
        if p[0]!='Transporter':
            q=W+'Patches/%s/Docs/Hearthlight/'%p[0];os.makedirs(q);open(q+'Patch - %s.txt'%p[0],'wb').write(crlf(note(p)))
    return pages(W)
def pages(W,art=ART):
    """fomod/ for the folders in W"""
    ps=[p for p in PATCH if p[4]];os.makedirs(W+'fomod/images',exist_ok=True);used=set();o=[]
    def plug(n,desc,folder='',pic='',see='',typ='Optional',prio=10):
        o.append('          <plugin name=%s>'%Q(n));o.append('            <description>%s</description>'%X(desc))
        if pic:used.add(pic);o.append('            <image path="fomod\\images\\%s.png"/>'%pic)
        o.append('            <files>'+('<folder source=%s destination="" priority="%d"/>'%(Q(folder),prio) if folder else '')+'</files>')
        if see:o.append('            <typeDescriptor><dependencyType><defaultType name="Optional"/><patterns><pattern><dependencies operator="And"><fileDependency file=%s state="Active"/></dependencies><type name="Recommended"/></pattern></patterns></dependencyType></typeDescriptor>'%Q(see))
        else:o.append('            <typeDescriptor><type name="%s"/></typeDescriptor>'%typ)
        o.append('          </plugin>')
    def step(n,visible=''):o.append('    <installStep name=%s>\n%s      <optionalFileGroups order="Explicit">'%(Q(n),visible))
    def group(n,t):o.append('        <group name=%s type="%s">\n        <plugins order="Explicit">'%(Q(n),t))
    def eg():o.append('        </plugins>\n        </group>')
    def es():o.append('      </optionalFileGroups>\n    </installStep>')
    step('Menus and main menu');group('Always installed','SelectAll')
    plug('Hearthlight menus and HUD','The theme for the game\'s own menus and HUD, normal and large text, with Libre Franklin as its lettering. Made for Starfield 1.16.244, English text.\n\nThe pictures here are renders of the mod\'s files with sample data.','', 'core',typ='Required');eg()
    group('Behind the main menu','SelectExactlyOne')
    plug('Fireside room','A lodge library with a burning fire while it snows outside. 4K, 60 frames per second, 120 MB.\n\nReplaces the main menu video, so leave it out if another mod\'s video should stay.','Fireside video','video',typ='Recommended')
    plug('Keep the current video','The game\'s planet, or the video of another mod.','','keep');eg()
    group('Rows of the mission log and the crew list','SelectExactlyOne')
    plug('The game\'s rows','As high as in the game: 10 missions or 6 crew members on one screen.','','rows',typ='Recommended')
    plug('Compact rows','Lower rows, so 14 missions or 11 crew members fit on one screen. The names keep their size, and there is a version for large text.','Compact rows','rowslow',prio=5);eg()
    group('Pages of the research laboratory, computers and boards','SelectExactlyOne')
    plug('Light paper','Dark ink on paper for the research laboratory, mission boards, terminals and kiosks, data slates and the character creator.','','pagelight',typ='Recommended')
    plug('Dark leather','Light ink on dark leather for the same menus, in the colours of each faction.','Dark pages','pagedark',typ='Optional',prio=5);eg()
    es()
    step('Your mods can\'t be seen','      <visible><fileDependency file=%s state="Missing"/></visible>\n'%Q(ALWAYS));group('Please read this','SelectAll')
    plug('The next pages can\'t tick the boxes for you','Mod Organizer 2 hides the files of your mods from installers, unless you allow it. So the next two pages don\'t know which mods you have, apart from those with an esm.\n\nTo allow it, close this installer and open Settings > Plugins > Fomod Installer. Set use_any_file to true, then install Hearthlight again. You only need to do this once.\n\nOr go on, and tick the boxes yourself.',typ='Required');eg();es()
    step('Extras');group('Each one needs the mods named in its description','SelectAny')
    plug('Ultrawide menus','For screens wider than 16:9. The game shows its big menus between black bars. This small plugin takes them away, and Hearthlight\'s menus fill the screen.\n\nThe inventory, containers and trade use the whole width for their contents. In the data menu, status, skills, missions, crew, research, the workbenches and the pause menu the frame and the background go to the edges, and the contents stay in the middle. The outpost builder and the mission board show the game beside them. On 32:9 the frame stops a little beyond 21:9.\n\nNeeds SFSE. Leave it out on a 16:9 screen, where nothing changes. Native Ultrawide Menus (Nexus mod 9410) takes the bars away too. If you use it, leave this out and let Hearthlight win.','Ultrawide menus','wide')
    plug('Hearthlight FX','Lamplight follows the mouse across the menus, and the view behind them is blurred.\n\nNeeds SFSE, Address Library for SFSE and OSF UI 2.x.','Hearthlight FX','fx',P+'OSFUI.dll')
    plug('Warm tone shaders','The greys the menus still draw by themselves take a warm tone, and 1080p menu videos get a frosted pane.\n\nNeeds Luma (build ebe4a52) and Starfield Shader Injector. Leave this out with any other build of Luma.','Warm tone shaders','shaders')
    plug('Theme for Liftoff','Liftoff\'s progress box, drawn to match the loading screen.\n\nNeeds Liftoff 1.2.0 or later.','Liftoff theme','liftoff',P+'Liftoff.dll');eg();es()
    step('Patches for other mods');group('Only for mods you have installed','SelectAny')
    for k,n,a,i,free,fs,see,lic,pic,d in ps:
        plug(n,'%s\n\nNeeds %s by %s%s.%s'%(d,n,a,' (Nexus mod %d)'%i if i else '','' if see else '\n\nThe installer can\'t tell if you have this mod, so please check.'),'Patches\\'+k,pic,see)
    eg();es()
    x='<?xml version="1.0" encoding="UTF-8"?>\n<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">\n  <moduleName>Hearthlight</moduleName>\n  <moduleImage path="fomod\\images\\header.png"/>\n  <requiredInstallFiles>\n    <folder source="Core" destination="" priority="0"/>\n  </requiredInstallFiles>\n  <installSteps order="Explicit">\n'+'\n'.join(o)+'\n  </installSteps>\n</config>\n'
    open(W+'fomod/ModuleConfig.xml','wb').write(crlf(x))
    open(W+'fomod/info.xml','wb').write(crlf('<?xml version="1.0" encoding="UTF-8"?>\n<fomod>\n  <Name>Hearthlight</Name>\n  <Author>drvictorvs</Author>\n  <Version>%s</Version>\n  <Description>An interface theme for Starfield: walnut, brass, leather and lamplight.</Description>\n  <Groups>\n    <element>User Interface</element>\n  </Groups>\n</fomod>\n'%V))
    for n in used|{'header'}:shutil.copyfile(art+n+'.png',W+'fomod/images/%s.png'%n)
    shutil.copyfile(art+'header.png',W+'fomod/screenshot.png');return W
def pack(W,out):
    # sorted by file name (qs), a menu and its patches lie side by side and share their pictures
    if os.path.exists(out):os.remove(out)
    z=lambda *a:subprocess.run(['7z','a','-t7z','-bd','-bso0',*a],cwd=W,check=True);rest=[x for x in sorted(os.listdir(W)) if x not in('fomod','Fireside video')]
    z('-m0=lzma','-mx=5','-ms=on',out,'fomod');z('-m0=lzma','-mx=5','-md=192m','-mqs=on','-ms=on','-mmt=2',out,*rest);z('-m0=copy',out,'Fireside video')
OUT='/work/output/Hearthlight %s - Installer.7z'%V
if __name__=='__main__':
    W=build()
    if 'pack' in sys.argv:pack(W,OUT)
