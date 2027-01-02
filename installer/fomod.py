"""Builds the installer: python3 fomod.py [PARTS] [pack]
PARTS (/work/parts) holds the finished files, each part in the folder that the tables below name, laid out as in the game's Data folder. This adds the notes, the read-me
and the pages, and packs the archive.

How the pages are made:
- Core has the game's version of every menu, in Hearthlight's look. Where a mod brings its own version of a menu, there is a group of which exactly one is picked: Vanilla or
  one of the mods. An option's files go over Core's, so Vanilla needs none. No file is in two groups, so nothing is ever settled by a hidden order (fomodtest.py makes sure).
- Ultrawide is one box. It installs the plugin that takes the black bars away. The wide layout is in every version of every menu, so the box never changes which file is right.
- The character creator has a light and a dark version for each of its two owners. Flags bring in the one that fits both choices.
- The HUD has two looks, wood and brass or minimalistic, and the choice goes for every version of it. Flags bring in the files that fit both choices, out of "HUD look"
  (menus/minimal.py parts PARTS makes that folder). What both looks share is in the mod's own folder.
- Skills, factions and inventory categories have modeled icons or the earlier ones. The signs of the categories are part of the three menus, so "Category icons" has those
  menus for each look (menus/flatsorts.py makes the earlier ones). The factions' coins come with Transit Report only if the modeled emblems are picked too.
- What is ticked when a page opens: see seen() below."""
import os,sys,shutil,subprocess,zlib
from xml.sax.saxutils import escape as X,quoteattr as Q
V='2.27.2';HERE=os.path.dirname(os.path.abspath(__file__))+'/';ART=HERE+'pictures/';PARTS='/work/parts/'
L=lambda *n:[x+s for x in n for s in('','_lrg')]
swf=lambda *n:['Interface/%s.swf'%x for x in n];gfx=lambda *n:['Interface/%s.gfx'%x for x in n]
P='SFSE\\Plugins\\';I='Interface\\';D='Docs\\Hearthlight\\'
# Mod Organizer 2 answers "missing" for every file that isn't an esp, esm or esl, as long as the setting use_any_file of its Fomod Installer is off, and off is what
# it comes with. Vortex always does (its installer asks the list of plugins). This file is on every PC that runs the game, so "missing" means that the installer
# can't see the mods. Then a page says so.
ALWAYS='Starfield - Interface.ba2'
README=D+'Read me.txt'                                                  # there if an earlier Hearthlight is installed
WHOLE=I+'creditsmenu.swf'                                               # nobody changes this menu alone: there if all of the game's menus lie around as loose files
class Mod:
    """folder, name and author of a mod, its Nexus id, its files here, what shows that it is there, and a note.
    see: a file only this mod has. loose: for a mod that has nothing but menus under the game's own names, those menus; missing: a menu that it doesn't have and others do"""
    def __init__(s,key,name,by,nexus,files,see='',loose=(),missing=(),lic='',made='',note='',needs=''):
        s.key,s.name,s.by,s.nexus,s.files,s.see,s.loose,s.missing,s.lic,s.made,s.note,s.needs=key,name,by,nexus,files,see,loose,missing,lic,made,note,needs or '%s by %s'%(name,by);assert see or loose,key
M8='m8r98a4f2';ST='Stentorious'
def hz(key,name,files,part,made='0.44.4',note=''):
    """Horizon UI comes in parts that its installer lets one leave out, each with a marker file"""
    return Mod(key,name,'moragar',18726,files,I+'HorizonUI\\modules\\%s.marker'%part[0] if part else P+'HorizonUI.dll',made=made,note=note,lic='HZ',needs='Horizon UI by moragar%s'%(', with its part "%s"'%part[1] if part else ''))
MODS={m.key:m for m in(
 Mod('StarUI Inventory','StarUI Inventory',M8,773,swf(*L('inventorymenu','containermenu','bartermenu'))+['Interface/StarUI Inventory.ini','Interface/translation/starui_inventory_en.txt'],I+'StarUI Inventory (default).ini'),
 Mod('StarUI Workbench','StarUI Workbench',M8,4966,swf(*L('armorcraftingmenu','drugscraftingmenu','foodcraftingmenu','industrialcraftingmenu','weaponscraftingmenu'))+['Interface/StarUI Workbench.ini','Interface/translation/starui_workbench_en.txt'],I+'StarUI Workbench (default).ini'),
 Mod('StarUI Outpost','StarUI Outpost',M8,5766,swf(*L('workshopmenu','workshopsharedassets'))+['Interface/StarUI Outpost.ini'],I+'StarUI Outpost (default).ini'),
 Mod('StarUI Ship Builder','StarUI Ship Builder',M8,6402,swf(*L('spaceshipeditormenu','spaceshipeditormenu_assetlibrary2'))+['Interface/StarUI Ship Builder.ini','Interface/translation/starui_shipbuilder_en.txt'],I+'StarUI Ship Builder (default).ini'),
 Mod('StarUI HUD','StarUI HUD',M8,3444,gfx(*L('hudmenu','hudrolloveractivationwidget','hudrolloverwidget'))+['Interface/StarUI HUD.ini','Interface/translation/starui_hud_en.txt'],I+'StarUI HUD (default).ini'),
 Mod('Skill Menu UI Overhaul','Skill Menu UI Overhaul','LX6R',18393,swf(*L('skillsmenu')),I+'SkillsMenuRedesign.ini',made='1.5.0'),
 Mod('Fields of Expertise','Fields of Expertise','moron30',18819,swf(*L('skillsmenu')),'CatXP.esm',made='0.4',note='Fields of Expertise is built on Skill Menu UI Overhaul by LX6R, and so is this.',needs='Fields of Expertise by moron30 and Skill Menu UI Overhaul by LX6R'),
 Mod('Aetherium','Aetherium - Schools of Power','Kilonova24',18063,swf(*L('powersmenu')),'Aetherium.esm'),
 Mod('Compact Mission Menu','Compact Mission Menu',ST,682,swf(*L('missionmenu')),loose=('missionmenu.swf','missionmenu_lrg.swf'),note='The mod includes a change by Unreleasedd.'),
 Mod('Compact Crew Menu','Compact Crew Menu',ST,3014,swf(*L('shipcrewmenu'),'hearthlight_wide_crew'),loose=('shipcrewmenu.swf','shipcrewmenu_lrg.swf')),
 Mod('CharGenMenu','CharGenMenu','Expired6978',6850,swf(*L('chargenmenu')),P+'sfee.dll'),
 Mod('Suit Protection Meter','Suit Protection Meter','Fyntastic',17863,gfx('playerhudcomponents'),loose=('playerhudcomponents.gfx',),missing=('playerhudcomponents_lrg.gfx',),note='The mod has no version for large text. With large text, the vanilla one is shown.'),
 Mod('Enhanced Subtitles','Enhanced Subtitles','Seb263',1914,gfx(*L('hudmessagesmenu'))+['Interface/Enhanced Subtitles - My Edits.ini'],I+'Enhanced Subtitles.ini',lic='OWN'),
 Mod('Faster Favorites Menu','Faster Favorites Menu',ST,1581,swf(*L('favoritesmenu')),I+'FasterFavoritesMenu.ini'),
 Mod('Ship HUD Tweaks','Ship HUD Tweaks',ST,5518,swf(*L('spaceshiphudmenu','shieldthrottlecomponent')),loose=('spaceshiphudmenu.swf','shieldthrottlecomponent.swf')),
 Mod('Grav Jump UI Overhaul','Grav Jump Component UI Overhaul','PeterMaster',15154,swf('gravjumpcomponent'),loose=('gravjumpcomponent.swf',)),
 Mod('Better Dialogue Controls','Better Dialogue Controls','Jonathan Feenstra',1223,swf(*L('dialoguemenu','shipdialoguemenu')),I+'Better Dialogue Controls.default.ini'),
 Mod('Enhanced Dialogue Interface','Enhanced Dialogue Interface','Seb263',871,['Interface/Enhanced Dialogue Interface - Preset.ini']+swf(*L('dialoguemenu')),I+'Enhanced Dialogue Interface.ini',made='2.0.1 for 120 frames per second',lic='LOOK',note='The mod reads the Preset.ini, which has Hearthlight\'s colors, after its own\nsettings. To change something, use your own\n"Enhanced Dialogue Interface - My Edits.ini", which wins over it.'),
 Mod('Planet Descriptions','Immersive Play - Planet Descriptions','fabs1',18091,swf('galaxystarmapmenu','planetinfocard','systeminfopanel'),loose=('galaxystarmapmenu.swf','planetinfocard.swf','systeminfopanel.swf'),note='The mod has no version for large text. With large text, the vanilla one is shown.'),
 Mod('Transit Report','Transit Report','JerKnuts',18687,swf('loadingmenu','fadermenu')+['Interface/TransitReport/Defaults/%s-coin.swf'%x for x in('constellation','crimson-fleet','freestar-collective','house-varuun','ryujin-industries','trackers-alliance','united-colonies')],P+'LSCNativeBridge.dll',lic='GPL'),
 Mod('Spacefaring Economy','Spacefaring Economy','rbt - S1NDERION',12022,swf(*L('spaceshipinfomenu')),'rbt_SpacefaringEconomy.esm',lic='CC'),
 Mod('OSF Settings','OSF Settings','ozooma10',18326,swf(*L('osfsettingsmenu')),P+'OSFSettings.dll',lic='GPL'),
 Mod('Transporter','Transporter','drvictorvs',0,swf(*L('transportercomponent','transportercountdown','transporter_sf_countdown')),P+'Transporter_SF.dll',lic='MINE'),
 Mod('ChronoMark MK II','ChronoMark MK II','Wekon01',18954,swf(*L('commsrelaydevice')),'CommsRelay.esm'),
 hz('Horizon UI','Horizon UI',gfx(*L('hudmenu','hudrolloveractivationwidget'))+['Interface/HorizonUI/HorizonUI.default.ini'],(),note='HorizonUI.default.ini is the mod\'s own but for one line: FontFace=0, the game\'s\nlettering. What you set in F11 is in HorizonUI.user.ini and wins over it.\n\nhudrolloveractivationwidget is not from Horizon UI. It is the game\'s list of a\ncontainer, which shows if you turn off Horizon\'s cards for it.'),
 hz('Horizon UI subtitles','Horizon UI',gfx(*L('hudmessagesmenu')),('comms','Comms (Subtitles)')),
 hz('Horizon UI quick menu','Horizon UI',swf(*L('favoritesmenu')),('quickmenu','Quick Menu (Favorites)')),
 hz('Horizon UI conversations','Horizon UI',swf(*L('dialoguemenu')),('comms_dialogue','Comms Dialogue')),
 hz('Horizon UI scanner','Horizon UI',swf(*L('monoclemenu')),('scanner','Scanner')),
 hz('Horizon UI scope','Horizon UI, scope',swf(*L('scopemenu')),('scope','Scope (hold-breath chip)')),
 Mod('Horizon Ship Builder','Horizon Ship Builder','moragar',19372,swf(*L('spaceshipeditormenu'))+['Interface/HorizonUI/shipbuilder/HorizonShipBuilder.default.ini'],P+'HorizonShipBuilder.dll',made='0.2.0.0',lic='HZ',note='HorizonShipBuilder.default.ini is the mod\'s own but for one line: Font=Game, the\ngame\'s lettering. What you set in its window is in HorizonShipBuilder.user.ini and\nwins over it.'),
)}
EDGE='Ultrawide: the contents spread to the edges of the screen.'
MIDDLE='Ultrawide: the frame and the background reach the edges of the screen, and the contents stay in the middle.'
GAME='Ultrawide: the game never puts black bars beside this menu, so the Ultrawide box changes nothing here.'
SIDES='Ultrawide: the page goes on to the edges of the screen, and the contents stay in the middle.'
class Opt:
    """an option: its name, what it says, its folder in PARTS, its picture, the mod it is for, and what makes it ticked: marks are files that are there if it was picked last time"""
    def __init__(s,name,text,folder='',pic='',mod='',marks=(),flag=(),default=False,files=()):
        s.name,s.text,s.folder,s.pic,s.mod,s.marks,s.flag,s.default,s.files=name,text,folder,pic,MODS[mod] if mod else None,tuple(marks),flag,default,files
def choice(n):return 'Choice - %s.txt'%n
def one(name,wide,vanilla,*mods,pic='',flag=()):
    """a group for one menu. mods: (key, text, picture, folder, files) or finished options, and the one that wins if several are there comes first.
    An option with the folder '' gets its files from BOTH below"""
    O=[Opt('Vanilla','%s\n\n%s'%(vanilla,wide),pic=pic,default=True,flag=flag and(flag[0],'Vanilla'))]
    for m in reversed(mods):
        if isinstance(m,tuple):
            k,text,pc,folder,files=tuple(m)+('',None,None)[len(m)-2:];q=MODS[k]
            m=Opt(q.name,'%s%s\n\n%s\n\nNeeds %s%s. Let Hearthlight win over it.%s'%(text,' Made from version %s.'%q.made if q.made else '',wide,q.needs,' (Nexus mod %d)'%q.nexus if q.nexus else '','' if q.see else '\n\nThis mod has no file by which an installer could tell it. So this is preselected if it was your choice the last time, or the first time if another mod supplies this menu.'),'Patches/'+k if folder is None else folder,pc,k,flag=flag and(flag[0],k),files=files or q.files)
        O.insert(1,m)
    return (name,'SelectExactlyOne',O)
BDC=lambda *n:swf(*L(*n))
LOOK=('Look of the HUD','SelectExactlyOne',[
 Opt('Wood and brass','The HUD in walnut, leather and brass, like the menus.\n\nThis goes for the container list, the item card, the watch, the health panel, the subtitles\' notices, hiding and the enemy\'s health, in the version you pick below.\n\n'+GAME,pic='hud',default=True,flag=('HUD','Wood')),
 Opt('Minimalistic','The same HUD without wood, leather and glass: dark see-through grounds, thin brass lines and slim bars. Everything stays in its place, with its icons and colors.\n\nThis goes for the container list, the item card, the watch, the health panel, the notices, hiding and the enemy\'s health, in the version you pick below, vanilla or a mod\'s. Also for the messages of ChronoMark MK II, and for Horizon UI\'s cards, its F11 window and its subtitles.\n\nThe favorites menu, conversations, the cockpit, the grav jump gauge, the menus and the key caps keep wood and brass, whichever mod they are from.\n\n'+GAME,'HUD look/Minimalistic/Minimalistic choice','hudminimal',marks=(choice('Minimalistic HUD'),),flag=('HUD','Minimalistic'))])
MENUS=[
 ('Items, building and ships',[
  one('Inventory, containers and trade',EDGE,'The game\'s own inventory in Hearthlight\'s look.',('StarUI Inventory','StarUI Inventory in Hearthlight\'s look. Brings its own StarUI Inventory.ini.'),pic='inventory',flag=('Items',)),
  one('Workbenches',MIDDLE,'The game\'s own five workbenches in Hearthlight\'s look.',('StarUI Workbench','StarUI Workbench in Hearthlight\'s look. Brings its own StarUI Workbench.ini.')),
  one('Outpost building and ship decoration',GAME,'The game\'s own building menu in Hearthlight\'s look.',('StarUI Outpost','StarUI Outpost in Hearthlight\'s look. Brings its own StarUI Outpost.ini.')),
  one('Ship builder',GAME,'The game\'s own ship builder in Hearthlight\'s look.',
   ('Horizon Ship Builder','Horizon\'s ship builder in Hearthlight\'s look: parts list, power, statistics, colors, Ship Services, and its settings, which all keep working. For the standalone Horizon UI - Ship Builder Reimagined and for the ship builder that comes with Horizon UI. It starts with the game\'s lettering.','horizonship'),
   ('StarUI Ship Builder','StarUI Ship Builder in Hearthlight\'s look. Brings its own StarUI Ship Builder.ini.')),
  one('Ship page',GAME,'The game\'s own ship page in Hearthlight\'s look.',('Spacefaring Economy','The ship page with the mod\'s trade figures, in Hearthlight\'s look.','economy'),pic='ship')]),
 ('Character and missions',[
  one('Skills',MIDDLE,'The game\'s own skill menu in Hearthlight\'s look.',
   ('Fields of Expertise','Its skill menu with the prestige pages and the XP log, in leather, mahogany and brass. It contains Skill Menu UI Overhaul, so you don\'t need to pick that one.','fields'),
   ('Skill Menu UI Overhaul','Its skill menu in leather, mahogany and brass.','skillmenu'),pic='skills'),
  one('Powers',GAME,'The game\'s own powers menu in Hearthlight\'s look.',('Aetherium','Its powers menu in Hearthlight\'s look.')),
  one('Mission log',MIDDLE,'The game\'s own mission log in Hearthlight\'s look: 10 missions on one screen.',
   ('Compact Mission Menu','Its mission log in Hearthlight\'s look.'),
   Opt('Vanilla, compact rows','The game\'s own mission log with Hearthlight\'s lower rows: 14 missions on one screen. The names keep their size, and there is a version for large text.\n\nNeeds no other mod.\n\n'+MIDDLE,'Compact rows/Mission log','rowslow',marks=(choice('Compact mission log'),),files=swf(*L('missionmenu'))),pic='rows'),
  one('Crew list',MIDDLE,'The game\'s own crew list in Hearthlight\'s look: 6 crew members on one screen.',
   ('Compact Crew Menu','Its crew list in Hearthlight\'s look.'),
   Opt('Vanilla, compact rows','The game\'s own crew list with Hearthlight\'s lower rows: 11 crew members on one screen. The names keep their size, and there is a version for large text.\n\nNeeds no other mod.\n\n'+MIDDLE,'Compact rows/Crew list','rowslow',marks=(choice('Compact crew list'),),files=swf(*L('shipcrewmenu'))),pic='rows'),
  one('Character creator',SIDES,'The game\'s own character creator in Hearthlight\'s look, on light paper or dark leather as you picked on the first page.',
   ('CharGenMenu','CharGenMenu in Hearthlight\'s look, on light paper or dark leather as you picked on the first page.','','',()),flag=('Creator',))]),
 ('HUD',[
  LOOK,
  one('Container list, item card and messages',GAME,'The game\'s own HUD in Hearthlight\'s look.',
   ('Horizon UI','Horizon\'s whole HUD and its F11 window, in the look that you picked above. With wood and brass, its bars are glass tubes with liquid and its icons are modeled like Hearthlight\'s own; minimalistic keeps both flat.\n\nEverything in F11 keeps working, also other colors and fonts. The modeled icons keep their own colors. It starts with the game\'s lettering. Horizon\'s cards take the place of the watch and the health panel, so the choice below only shows if you turn on the game\'s watch in F11.','horizon'),
   ('StarUI HUD','StarUI HUD in Hearthlight\'s look. Brings its own StarUI HUD.ini.','hud'),pic='hudgame',flag=('List',)),
  one('Watch and health',GAME,'The game\'s own watch and health panel in Hearthlight\'s look.',('Suit Protection Meter','Its watch and health panel in Hearthlight\'s look, for normal text. With large text, the vanilla one is shown, because the mod has none.'),pic='hudgame',flag=('Watch',)),
  one('Subtitles',GAME,'The game\'s own subtitles and notices in Hearthlight\'s look.',
   ('Horizon UI subtitles','Horizon\'s subtitles, messages and reactions, in the look that you picked above.','horizontalk'),
   ('Enhanced Subtitles','The mod\'s subtitles, with Hearthlight\'s messages and quest notices around them. Brings its own Enhanced Subtitles - My Edits.ini for the colors of the text.'),flag=('Messages',)),
  one('Favorites',GAME,'The game\'s own favorites menu in Hearthlight\'s look.',
   ('Horizon UI quick menu','Horizon\'s quick menu in Hearthlight\'s look, with Hearthlight\'s modeled icons.','horizonfav'),
   ('Faster Favorites Menu','Its favorites menu in Hearthlight\'s look.')),
  one('Hand scanner',GAME,'The game\'s own hand scanner in Hearthlight\'s look.',('Horizon UI scanner','Horizon\'s hand scanner in Hearthlight\'s look. Its cards are drawn by Horizon\'s HUD, so pick Horizon UI for the container list, item card and messages too.','horizonscan')),
  one('Cockpit',GAME,'The game\'s own cockpit HUD in Hearthlight\'s look.',('Ship HUD Tweaks','Its cockpit HUD in Hearthlight\'s look.')),
  one('Grav jump gauge',GAME,'The game\'s own grav jump gauge in Hearthlight\'s look.',('Grav Jump UI Overhaul','Its grav jump gauge in Hearthlight\'s look.'))]),
 ('Dialogue and travel',[
  one('Conversations',GAME,'The game\'s own conversation menu in Hearthlight\'s look.',
   ('Horizon UI conversations','Horizon\'s conversation menu and persuasion in Hearthlight\'s look.','horizontalk'),
   ('Enhanced Dialogue Interface','Its conversation menu and persuasion, with painted plates behind the lines.'),
   ('Better Dialogue Controls','Its conversation menu in Hearthlight\'s look. The dialogue by radio is the next choice.','','Patches/Better Dialogue Controls/Conversations',BDC('dialoguemenu'))),
  one('Dialogue by radio',GAME,'The game\'s own dialogue with other ships in Hearthlight\'s look.',
   ('Better Dialogue Controls','Its dialogue with other ships in Hearthlight\'s look. It goes with any choice for the conversations.','','Patches/Better Dialogue Controls/Radio',BDC('shipdialoguemenu'))),
  one('Star map',GAME,'The game\'s own star map and planet cards in Hearthlight\'s look.',('Planet Descriptions','The star map and planet cards with its descriptions, in Hearthlight\'s look, for normal text. With large text, the vanilla ones are shown, because the mod has none.')),
  one('Loading screen',GAME,'The game\'s own loading screen in Hearthlight\'s look.',('Transit Report','Its loading screen with statistics, experience, clock and badge, in Hearthlight\'s look. With the modeled faction icons, its badges match them.','transit'),pic='loading',flag=('Loading',))]),
]
def extra(k,text,pic='',flag=()):
    q=MODS[k];return Opt(q.name,'%s\n\nNeeds %s%s. Let Hearthlight win over it.'%(text,q.needs,' (Nexus mod %d)'%q.nexus if q.nexus else ''),'Patches/'+k,pic,k,files=q.files,flag=flag)
ALWAYS_ON=('Always installed','SelectAll',[Opt('Hearthlight menus and HUD','The theme for the game\'s own menus and HUD, normal and large text. Made for Starfield 1.16.244.\n\nFor menus that other mods change too, the next pages ask which version you want. "Vanilla" always means the game\'s own menu in Hearthlight\'s look.\n\nThe pictures here are renders of the mod\'s files with sample data.',pic='core')])
FIRST=('Look and screen',[ALWAYS_ON,
 ('Screen','SelectAny',[Opt('Ultrawide','For screens wider than 16:9. The game shows its big menus between black bars. With this, every menu that you pick on the next pages is ultrawide, whichever mod it comes from. Each choice says what that looks like.\n\nThe black bars stay beside the main menu, whose video is 16:9, and beside Creations, the login window, terminals, slates and documents. On 32:9 the frame of most menus stops a little beyond 21:9.\n\nNeeds SFSE. On a 16:9 screen nothing changes. Native Ultrawide Menus (Nexus mod 9410) takes the bars away too. If you use it, leave this out and let Hearthlight win.','Ultrawide menus','wide',marks=(P+'HearthlightWide.dll',))]),
 ('Behind the main menu','SelectExactlyOne',[Opt('Fireside room','A lodge library with a burning fire while it snows outside. 4K, 60 frames per second, 120 MB.\n\nReplaces the main menu video.','Fireside video','video',default=True),
  Opt('Keep the current video','The game\'s planet, or the video of another mod.','Choices/Keep the current video','keep',marks=(choice('Current main menu video'),))]),
 ('Research laboratory, boards, computers, slates and character creator','SelectExactlyOne',[Opt('Dark leather','Light ink on dark leather, in the colors of each faction.','Dark pages/Pages','pagedark',default=True,flag=('Pages','Dark')),
  Opt('Light paper','Dark ink on paper.','Choices/Light paper','pagelight',marks=(choice('Light paper'),),flag=('Pages','Light'))]),
 ('Lettering','SelectExactlyOne',[Opt('Franklin Gothic','The typeface Hearthlight is drawn for. Includes the icon characters of IconSortingTags (Nexus mod 312), so let Hearthlight win over it.','Franklin Gothic',default=True),
  Opt('Libre Franklin','The open typeface of the same family. Includes the icon characters of IconSortingTags (Nexus mod 312) too.','Choices/Libre Franklin',marks=(choice('Libre Franklin'),))]),
 ('The game\'s text','SelectExactlyOne',[Opt('Sentence case','The game\'s text and the labels of its menus with fewer capitals, for %s. The game reads only the files of its own language. Japanese and Chinese have no capitals. Expansions and creations keep their own text.\n\nAfter a game update that brings new text, pick the other one until Hearthlight is updated, or new lines are missing.','Sentence case text',default=True),
  Opt('As in the game','The game\'s own text and labels, or those of another mod.','Choices/Game text',marks=(choice('Game text'),))])])
ICONS=('Icons',[
 ('Skill icons','SelectExactlyOne',[Opt('Modeled','A modeled badge for each of the 84 skills, in the colors of its group. The badge shows the rank: a lighter ground and a brighter rim each time, a second line at rank 3 and a stone at rank 4.\n\nFor the skill menu, whichever version you pick, and everywhere else the game shows a skill.\n\nA skill that another mod adds shows its group\'s general picture.','Skill icons','iconskills',default=True),
  Opt('As in the game','The game\'s own flat badges, with another drawing for each rank, or those of another mod.','Choices/Skill icons of the game','iconskillsold',marks=(choice('Skill icons of the game'),))]),
 ('Faction icons','SelectExactlyOne',[Opt('Modeled','Modeled emblems of the factions for the mission log and the mission board. If you pick Transit Report for the loading screen, its badges get them too.','Faction icons','iconfactions',default=True,flag=('Emblems','Modeled')),
  Opt('As in the game','The game\'s own flat emblems, or those of another mod. Transit Report keeps its own badges.','Choices/Faction icons of the game','iconfactionsold',marks=(choice('Faction icons of the game'),),flag=('Emblems','Game'))]),
 ('Category icons in the inventory','SelectExactlyOne',[Opt('Modeled','Modeled icons for the categories of the inventory, containers and trade, in the version of these menus that you pick on the next page. They keep their own colors. The rarity of what is equipped shows in a row\'s letters and ground.',pic='iconsort',default=True,flag=('Signs','Modeled')),
  Opt('One color','The game\'s own flat icons in one color. A row\'s icon takes the color of the rarity of what is equipped.\n\nGoes for the version of these menus that you pick on the next page.','Choices/Category icons in one color','iconsortold',marks=(choice('Category icons in one color'),),flag=('Signs','Flat'))])])
BLIND=('Your mods can\'t be seen',[('Please read this','SelectAll',[Opt('The next pages can\'t preselect your mods','Your mod manager doesn\'t tell this installer which files your mods have. So on the next pages most menus start at "Vanilla", even if you have a mod for them. Only mods with an esm are recognized. Pick the others yourself.\n\nMod Organizer 2 can change that, and you only need to do it once: close this installer, open Settings > Plugins > Fomod Installer, set use_any_file to true, and install Hearthlight again.\n\nVortex has no such setting.')])])
LAST=('Extras',[('Menus that only these mods have','SelectAny',[extra('OSF Settings','Its page with cream lettering in place of white. The rest already takes this look from the game\'s settings menu.','osf'),
  extra('Transporter','The menus of the Transporter mod.','transporter'),extra('ChronoMark MK II','Its calls and messages in Hearthlight\'s look.',flag=('ChronoMark','Yes')),
  extra('Horizon UI scope','Horizon\'s little card that shows your breath in a scope, in Hearthlight\'s look. Made from version 0.44.4.')]),
 ('Light, shaders and themes','SelectAny',[Opt('Hearthlight FX','Lamplight follows the mouse across the menus, and the view behind them is blurred.\n\nNeeds SFSE, Address Library for SFSE and OSF UI 2.x.','Hearthlight FX','fx',marks=(P+'OSFUI.dll',)),
  Opt('Warm tone shaders','The grays the menus still draw by themselves take a warm tone, and 1080p menu videos get a frosted pane.\n\nNeeds Luma (build ebe4a52) and Starfield Shader Injector. Leave this out with any other build of Luma. The installer can\'t tell the build, so this is preselected only if it was your choice the last time.','Warm tone shaders','shaders',marks=('shadersfx\\ScaleformComposite\\ScaleformComposite_1FEAC_ps.bin',)),
  Opt('Theme for Liftoff','Liftoff\'s progress box, drawn to match the loading screen.\n\nNeeds Liftoff 1.2.0 or later.','Liftoff theme','liftoff',marks=(P+'Liftoff.dll',))])])
STEPS=[FIRST,ICONS,BLIND,*MENUS,LAST]
# flags -> folder, for the menus that two choices decide. The second flag is that of the menu's own group
BOTH=[((('Pages','Dark'),('Creator','Vanilla')),'Dark pages/Character creator'),((('Pages','Light'),('Creator','CharGenMenu')),'Patches/CharGenMenu/Light paper'),((('Pages','Dark'),('Creator','CharGenMenu')),'Patches/CharGenMenu/Dark leather')]
BOTH+=[((('Signs','Flat'),('Items','Vanilla')),'Category icons/One color/Vanilla'),*[((('Signs',a),('Items','StarUI Inventory')),'Category icons/%s/StarUI Inventory'%b) for a,b in(('Modeled','Modeled'),('Flat','One color'))],
 ((('Emblems','Modeled'),('Loading','Transit Report')),'Faction icons for Transit Report')]
for _flag,_part,*_mods in(('List','Container list','Horizon UI','StarUI HUD'),('Watch','Watch and health','Suit Protection Meter'),('Messages','Subtitles','Horizon UI subtitles','Enhanced Subtitles')):
    BOTH+=[((('HUD','Minimalistic'),(_flag,'Vanilla')),'HUD look/Minimalistic/'+_part)]
    for _mod in _mods:BOTH+=[((('HUD','Wood'),(_flag,_mod)),'HUD look/Wood and brass/'+_mod),((('HUD','Minimalistic'),(_flag,_mod)),'HUD look/Minimalistic/'+_mod)]
BOTH+=[((('HUD',a),('ChronoMark','Yes')),'HUD look/%s/ChronoMark MK II'%b) for a,b in(('Wood','Wood and brass'),('Minimalistic','Minimalistic'))]
LANGUAGES=dict(en='English',de='German',es='Spanish',fr='French',it='Italian',ja='Japanese',pl='Polish',ptbr='Brazilian Portuguese',zhhans='Simplified Chinese')
def languages(W):
    n=[LANGUAGES[k] for k in LANGUAGES if os.path.exists(W+'Sentence case text/Strings/starfield_%s.strings'%k)];assert n,'no text files';return n[0] if len(n)==1 else ', '.join(n[:-1])+' and '+n[-1]
def seen(o):
    """when an option is ticked by itself: a list of conditions, each a list of (file, state) that all have to hold; any of them is enough
    - a file that only the mod has
    - for a mod without such a file, Hearthlight's own note on it, which is there if it was picked the last time. And if Hearthlight isn't there yet, the mod's menus under the
      game's names: something supplies them, and it isn't the whole set of the game's menus
    - for options that need no mod, a note or file of their own, there if they were picked the last time"""
    R=[[(m if '\\' in m else D+m,'Active')] for m in o.marks];m=o.mod
    if m and m.see:R.append([(m.see,'Active')])
    elif m:R+=[[(D+'Patch - %s.txt'%m.key,'Active')],[(README,'Missing'),(WHOLE,'Missing')]+[(I+f,'Active') for f in m.loose]+[(I+f,'Missing') for f in m.missing]]
    return R
crlf=lambda s:s.replace('\r\n','\n').replace('\n','\r\n').encode()
def note(m,files=None):
    """the text file that an option leaves in Docs/Hearthlight"""
    t=['HEARTHLIGHT %s - PATCH FOR %s'%(V,m.name.upper()),'',('Hearthlight\'s HUD messages for %s, by %s.' if m.lic=='OWN' else 'Themed versions of files from %s, by %s.')%(m.name,m.by)]
    if m.nexus:t+=['nexusmods.com/starfield/mods/%d'%m.nexus]
    t+=['The original mod is needed. Let Hearthlight win over it.','','FILES']+['  '+f for f in files or m.files]
    if m.made:t+=['','Made from version %s.'%m.made]
    if m.note:t+=['',m.note]
    if m.lic=='GPL':t+=['','LICENSE','The files are under the GNU GPL 3.0 or later, like the original\'s code.' if m.key=='Transit Report' else 'The files are under the GNU GPL 3.0, like the original.',
        {'Transit Report':'Changed: the look, the layout of the loading screen and its scripts, and\nHearthlight\'s own badge, and its own emblems of the factions (the seven coins)\nif you picked the modeled faction icons. The original\'s artwork is not included.','OSF Settings':'Changed: the color of the lettering. Its scripts are as they were.'}[m.key],'The source of the changes is at github.com/drvictorvs/HearthlightSF.','The license is in Docs\\Hearthlight\\GPL-3.0.txt.',{'Transit Report':'github.com/JerKnuts/Transit-Report','OSF Settings':'github.com/ozooma10/osf-settings'}[m.key]]
    elif m.lic=='CC':t+=['','LICENSE','The files are under Creative Commons Attribution-ShareAlike 4.0, like the','original: creativecommons.org/licenses/by-sa/4.0','Changed: the look of the ship information menu.']
    elif m.lic=='OWN':t+=['','The two menu files are Hearthlight\'s own, made from the game\'s files. They load','the subtitles from the original mod and contain nothing of it.']
    elif m.lic=='HZ':t+=['','Changed: only the look. Shared with the author\'s permission.','','Horizon UI\'s own scripts are under the GNU GPL 3.0, and so are the changes to them.','github.com/moragar360/HorizonUI-Starfield','The source of the changes is at github.com/drvictorvs/HearthlightSF, in horizon-ui.','The license is in Docs\\Hearthlight\\GPL-3.0.txt.']
    elif m.lic=='LOOK':t+=['','Changed: only the look.']
    elif m.lic!='MINE':t+=['','Changed: the look. Shared with the author\'s permission.']
    return '\n'.join(t)+'\n'
def write(p,b):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.lexists(p):os.remove(p)                                  # the parts are hard links
    open(p,'wb').write(b)
def options():return [(s,g,o) for s,G in STEPS for g,_t,O in G for o in O]
def docs(W):
    """the notes and the read-me. A note's name is how seen() knows the last choice"""
    d='/Docs/Hearthlight/'
    for _s,_g,o in options():
        if o.mod and o.mod.lic!='MINE' and o.folder:
            k=o.mod.key;half=o.folder.split('/')[-1] if o.folder!='Patches/'+k else '';write(W+o.folder+d+'Patch - %s%s.txt'%(k,', '+half.lower() if half else ''),crlf(note(o.mod,o.files)))
        for c in o.marks:
            if c.startswith('Choice - '):write(W+o.folder+d+c,crlf('Hearthlight\'s installer reads the name of this file to see what you picked\nthe last time: %s.\n'%(c[9:-4])))
    for f in('Light paper','Dark leather'):write(W+'Patches/CharGenMenu/'+f+d+'Patch - CharGenMenu.txt',crlf(note(MODS['CharGenMenu'])))
    t=open(HERE+'Read me.txt',encoding='utf-8').read();assert t.startswith('HEARTHLIGHT '+V),'version in the read-me';write(W+'Core'+d+'Read me.txt',crlf(t))
def pages(W,art=ART):
    """fomod/ for the folders in W"""
    os.makedirs(W+'fomod/images',exist_ok=True);used=set();o=[]
    dep=lambda c:''.join('<fileDependency file=%s state="%s"/>'%(Q(f),s) for f,s in c)
    pat=lambda c,t:'<pattern><dependencies operator="And">%s</dependencies><type name="%s"/></pattern>'%(dep(c),t)
    def kind(x,O,t):
        if t=='SelectAll':return '<type name="Required"/>'
        R=[]
        if t=='SelectExactlyOne':                                       # only one may be recommended: the first option gives way to all others, and each of those to the ones above it
            i=O.index(x);R=[(c,'Optional') for y in(O[1:i] if i else O[1:]) for c in seen(y)]
        R+=[(c,'Recommended') for c in seen(x)];d='Recommended' if x.default else 'Optional'
        return '<dependencyType><defaultType name="%s"/><patterns>%s</patterns></dependencyType>'%(d,''.join(pat(*r) for r in R)) if R else '<type name="%s"/>'%d
    def plug(x,O,t):
        text=x.text%languages(W) if '%s' in x.text else x.text
        o.append('          <plugin name=%s>\n            <description>%s</description>'%(Q(x.name),X(text)))
        if x.pic:used.add(x.pic);o.append('            <image path="fomod\\images\\%s.png"/>'%x.pic)
        o.append('            <files>'+('<folder source=%s destination="" priority="10"/>'%Q(x.folder.replace('/','\\')) if x.folder else '')+'</files>')
        if x.flag:o.append('            <conditionFlags><flag name=%s>%s</flag></conditionFlags>'%(Q(x.flag[0]),X(x.flag[1])))
        o.append('            <typeDescriptor>%s</typeDescriptor>\n          </plugin>'%kind(x,O,t))
    for s,G in STEPS:
        o.append('    <installStep name=%s>\n%s      <optionalFileGroups order="Explicit">'%(Q(s),'      <visible><fileDependency file=%s state="Missing"/></visible>\n'%Q(ALWAYS) if s==BLIND[0] else ''))
        for n,t,O in G:
            o.append('        <group name=%s type="%s">\n        <plugins order="Explicit">'%(Q(n),t));[plug(x,O,t) for x in O];o.append('        </plugins>\n        </group>')
        o.append('      </optionalFileGroups>\n    </installStep>')
    both='\n'.join('      <pattern>\n        <dependencies operator="And">%s</dependencies>\n        <files><folder source=%s destination="" priority="10"/></files>\n      </pattern>'%(''.join('<flagDependency flag=%s value=%s/>'%(Q(a),Q(b)) for a,b in F),Q(f.replace('/','\\'))) for F,f in BOTH)
    x='<?xml version="1.0" encoding="UTF-8"?>\n<config xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://qconsulting.ca/fo3/ModConfig5.0.xsd">\n  <moduleName>Hearthlight</moduleName>\n  <moduleImage path="fomod\\images\\header.png"/>\n  <requiredInstallFiles>\n    <folder source="Core" destination="" priority="0"/>\n  </requiredInstallFiles>\n  <installSteps order="Explicit">\n'+'\n'.join(o)+'\n  </installSteps>\n  <conditionalFileInstalls>\n    <patterns>\n'+both+'\n    </patterns>\n  </conditionalFileInstalls>\n</config>\n'
    write(W+'fomod/ModuleConfig.xml',crlf(x))
    write(W+'fomod/info.xml',crlf('<?xml version="1.0" encoding="UTF-8"?>\n<fomod>\n  <Name>Hearthlight</Name>\n  <Author>drvictorvs</Author>\n  <Version>%s</Version>\n  <Description>An interface theme for Starfield: walnut, brass, leather and lamplight.</Description>\n  <Groups>\n    <element>User Interface</element>\n  </Groups>\n</fomod>\n'%V))
    for n in used|{'header'}:shutil.copyfile(art+n+'.png',W+'fomod/images/%s.png'%n)
    shutil.copyfile(art+'header.png',W+'fomod/screenshot.png');return W
def blocknames(W):
    """no movie may have two script blocks of one name, or the game skips the second (menus/blocknames.py, beside this file in /work/core)"""
    sys.path[:0]=[HERE,HERE+'../menus'];import blocknames as N
    for p in N.files([W]):
        if N.run(p):print('script blocks renamed:',os.path.relpath(p,W))
def stored(W):
    """menus uncompressed: the archive finds the pictures that several of them share"""
    for a,_,F in os.walk(W):
        for f in F:
            p=os.path.join(a,f)
            if f.endswith(('.swf','.gfx')):
                with open(p,'rb') as h:b=h.read(8);b+=h.read() if b[:3]==b'CWS' else b''
                if b[:3]==b'CWS' and b[8:10]!=b'\x78\x01':write(p,b[:8]+zlib.compress(zlib.decompress(b[8:]),0))
def pack(W,out):
    # sorted by file name (qs), a menu and its patches lie side by side and share their pictures. The skill badges are in a .gfx too, too far from
    # the .swf for that, so they go in by themselves. The archive has to stay under 500 MiB, the limit of where it is kept
    if os.path.exists(out):os.remove(out)
    z=lambda *a:subprocess.run(['7z','a','-t7z','-bd','-bso0',*a],cwd=W,check=True);rest=[x for x in sorted(os.listdir(W)) if x not in('fomod','Fireside video')]
    z('-m0=lzma','-mx=5','-ms=on',out,'fomod');z('-m0=lzma','-mx=5','-md=192m','-mqs=on','-ms=on','-mmt=2','-xr!skillpatches*',out,*rest);z('-m0=lzma','-mx=5','-ms=on',out,'-ir!Skill icons/Interface/skillpatches*');z('-m0=copy',out,'Fireside video')
OUT='/work/output/Hearthlight %s - Installer.7z'%V
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='pack'];W=(a[0].rstrip('/') if a else PARTS.rstrip('/'))+'/';blocknames(W);stored(W);docs(W);pages(W)
    if 'pack' in sys.argv:pack(W,OUT);print(OUT,os.path.getsize(OUT)>>20,'MB')
