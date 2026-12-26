"""What dress.py makes of the flat blocks that were left: movie, colour, size in units, material. First match wins."""
import re
RULES=[]
def r(m,c,s,mat,p=None,al=None,a=(0,1.1),edge=1.4,grow=None,force=False,f=(.5,1.1),k='fill',box=False,t=False,of=99,whole=False,trim=0):
    """m movie, c colour on screen (regular expressions), s smallest and largest width and height, p host clip/name/label, al opacity times this, a opacity on screen,
    f how much of its box it fills, k fill or line, grow the size a script gives it, box fills the whole box whatever the outline was, t one white picture tinted for every colour, of largest number of blocks in the shape, whole takes the box of the outline drawn round it, trim units cut off below"""
    RULES.append(dict(m=re.compile('(?:%s)$'%m),c=c and re.compile(c),s=s,mat=mat,p=p and re.compile(p),al=al,a=a,edge=edge,grow=grow,force=force,f=(0,1.1) if k=='line' and f==(.5,1.1) else f,k=k,box=box,t=t,of=of,whole=whole,trim=trim))
A=9999;NOBAR=r'^(?!.*(Slider|Fill_mc|Catcher|BoundClip|ScrollBar|Mask))'
# ---- the workbenches. Each keeps its colour, as paint: title boards, chosen rows, the batten on the left
BENCH='(?:armor|drugs|food|industrial|weapons)craftingmenu|workshopbuildermenu';ACC='646754|816a52|2f6c4f|25a4ba|943821|c[89]b56[01]';LIGHT='d8c298|ead2bc|eca665|c[89]b56[01]';DEEP='409056|25a4ba';ROW=LIGHT+'|'+DEEP
PLATE=BENCH+'|recipespage|workshoppage'
r(PLATE,'e29620|c[89]b56[01]',(200,A,50,A),'press0',a=(.9,1),p='CreateButton');r(PLATE,'(?!ff|33)......',(200,A,50,A),'press1',a=(.9,1),f=(.9,1.1),p='CreateButton')
OFF=r'CreateButton/[^/]*/(?!Disabled)'
r(PLATE,None,(200,A,50,A),'gone',f=(0,.3),p=OFF);r(PLATE,'331917',(200,A,0,8),'gone',k='line',p=OFF);r(PLATE,'331917',(200,A,0,8),'gone',p=OFF);r(PLATE,None,(200,A,50,A),'tone:c8a468',al=1.6,f=(0,.3),p='CreateButton')
r(BENCH,ROW,(150,A,25,42),'choice',p='ComponentsList_Entry|RequirementsList_Entry')
r(BENCH,ROW,(50,A,20,44),'plate',a=(.25,.35),al=3.2,p=NOBAR);r(BENCH,ROW,(50,A,20,44),'dark',a=(.05,.15),al=9,p=NOBAR)
for c,o in(('2f6c4f','347657'),('816a52','8b7258'),('646754','6b6e5a'),('c[89]b56[01]','d3bf69'),('943821','a23f26')):r(BENCH,c,(500,A,24,60),'sign/.6:'+o,a=(.85,1),p=NOBAR)
r(BENCH,ACC,(500,A,24,60),'sign/.6',a=(.85,1),p=NOBAR)
DR='drugscraftingmenu';GR='b7b7b7'                                            # its large text movie has grey where the other has the bench's colours
r(DR,GR,(500,A,24,60),'sign/.6:8b7258',a=(.85,1),p='ConfirmationPopup|DirectoryHolder');r(DR,GR,(50,A,20,44),'plate',a=(.25,.35),al=3.2,p=NOBAR);r(DR,GR,(50,A,20,44),'dark',a=(.05,.15),al=9,p=NOBAR);r(DR,GR,(60,A,44,90),'choice',a=(.85,1),p='Entry');r(DR,GR,(60,A,44,90),'hide',a=(.25,.8),p='Entry');r(DR,GR,(150,A,25,42),'choice',p='ComponentsList_Entry|RequirementsList_Entry')
r(BENCH,LIGHT,(60,A,44,90),'choice',a=(.85,1),p='Entry');r(BENCH,DEEP,(60,A,44,90),'sign',a=(.85,1),p='Entry');r(BENCH,ROW,(60,A,44,90),'hide',a=(.25,.8),p='Entry')
r(BENCH,None,(18,60,300,A),'plate/v',f=(.3,.75),box=True)
r('industrialcraftingmenu','0d3a4f',(150,A,40,A),'panel',al=1.25);r('industrialcraftingmenu','0d3a4f',(40,A,8,A),'plain',al=1.25)
r('industrialcraftingmenu','8fc8c8',(40,A,0,A),'tone:c8a468',k='line');r('industrialcraftingmenu','8fc8c8',(200,A,100,A),'tone:c8a468',f=(0,.2))
# ---- resources, recipes, places
PAGE='locationspage|resourcepage|recipespage|workshoppage|almanacmenu'
r('resourcepage|recipespage','0c111a',(480,540,715,A),'panel',al=1.12,trim=46);r(PAGE,'0c111a',(300,A,300,A),'panel',al=1.12);r(PAGE,'142128',(400,900,500,A),'panel',p='SystemBodyList|LocationsPage|root')
r(PAGE,'050a0d|0c1114',(200,A,60,A),'dark',al=1.25);r(PAGE,'171c1e|161e1e|151d2b|392e24',(200,A,20,70),'plate')
r(PAGE,'d8b782',(500,A,30,45),'choice',a=(.9,1),p=NOBAR);r(PAGE,'26292f|1e1f21',(100,A,28,60),'dark',a=(.4,.6),al=2)
r(PAGE,'d8b782',(100,A,20,40),'dark',a=(.15,.3),al=3.6);r(PAGE,'b7b7b7',(200,A,24,40),'choice~',p='Nameplate')
# ---- skills
r('skillsmenu','a7312d|236a8d|6f558a|405e40|b08b42',(300,A,24,90),'sign');r('skillsmenu','0e141f',(200,A,100,A),'panel',al=1.25,p=NOBAR);r('skillsmenu','142128',(500,1800,60,150),'panel',p=NOBAR);r('skillsmenu','0e141f',(500,A,30,100),'dark',p=NOBAR)
r('skillsmenu','d8b782',(150,A,30,70),'choice',p='Tab_');r('skillsmenu','00a2e4',(200,A,60,A),'hide:a8712e',al=2.6)
# ---- research: rag paper on the bench
r('researchmenu','d9cbb2',(200,A,20,A),'sheet:dccba4',p=NOBAR);r('researchmenu','c5cbc6|ccd1cc',(60,A,20,A),'sheet:dccba4')
r('researchmenu','5f6e70',(40,70,40,70),'plate',a=(.9,1),p='NewIcon');r('researchmenu','d8b782',(40,70,40,70),'choice',a=(.9,1),p='NewIcon');r('researchmenu',None,(60,90,60,90),'sheet:cdc09a',a=(.2,.48),al=2.4,p='MiniCategoryListButton/ButtonBackground');r('researchmenu',None,(60,90,60,90),'choice',a=(.48,1),al=1.25,p='MiniCategoryListButton/ButtonBackground');r('researchmenu','5f6e70',(400,A,80,130),'plate',a=(.9,1),p='MissingReqsBanner');r('researchmenu','5f6e70',(60,A,30,80),'plate',a=(.5,1),al=1.25);r('researchmenu','5f6e70',(60,A,30,80),'sheet:cdc09a',a=(.2,.45),al=2.4);r('researchmenu','e71c24',(100,A,30,120),'sheet:dc9c86',al=3);r('researchmenu','d8b782',(100,A,14,60),'choice',p='Material')
# ---- the outpost builder
SHOP='workshopmenu|workshopsharedassets|workshopquickmenu'
r(SHOP,'201d10',(200,A,120,A),'panel',al=1.25);r(SHOP,'201d10',(600,A,60,120),'panel',al=1.25);r(SHOP,'201d10',(100,A,24,60),'dark',al=1.25,a=(.5,1))
r(SHOP,'c[89]b56[01]|e9bb7e',(200,A,28,120),'choice',a=(.8,1),p=NOBAR);r(SHOP,'423b20',(200,A,28,120),'dark');r(SHOP,'312c18',(200,A,28,120),'dark',al=.6);r(SHOP,'877b48',(200,A,28,120),'choice',al=.6);r(SHOP,'e9bb7e|c[89]b56[01]',(150,A,24,120),'choice',a=(.8,1),p=NOBAR)
r(SHOP,'e9bb7e|d8b782',(150,A,20,60),'dark',a=(.12,.3),al=3.6);r(SHOP,'ff0000',(300,A,30,90),'hide:7d2015',a=(.05,.3),al=5,p='DisplayMessage')
r('workshoptargetmenu','000000',(200,A,150,A),'panel',a=(.1,.4),al=5);r('workshoptargetmenu','e29726',(150,A,20,120),'choice',a=(.8,1));r('workshoptargetmenu','e29726',(500,A,36,60),'choice',p='Popup');r('workshoptargetmenu','e29726',(150,A,20,120),'dark',a=(.3,.7),al=2)
# ---- the ship builder
YARD='spaceshipeditormenu|spaceshipeditormenu_assetlibrary2?|spaceshipinfomenu|spaceshipiteminfocard|weapongroupassignmentmenu|shipcrewassignmenu|shiprefuelmenu'
r('spaceshipeditormenu','09111d',(200,A,80,A),'plain',al=1.25,p='ShipTree');r('spaceshipeditormenu_assetlibrary','d8b782',(200,A,20,40),'choice/.55',a=(.85,1),p='WeaponGroup');r(YARD,'09111d',(200,A,80,A),'panel',al=1.25);r(YARD,'ff0036',(150,A,20,120),'hide:59151c',a=(.15,.4),al=3.2);r(YARD,'df921e|faaf40',(150,A,40,120),'hide:553711',a=(.15,.4),al=3.2);r(YARD,'25b7c6',(150,A,40,120),'hide:1d5258',a=(.15,.4),al=3.2)
r(YARD,'df921e',(200,A,24,60),'sign:f0a23a');r(YARD,'d8b782|ffe7bd',(200,A,20,80),'choice',a=(.85,1),p=NOBAR.replace('Mask','Mask|Swatch|ColorHSB|Pointer'))
r(YARD,'d8b782',(200,A,18,70),'dark',a=(.12,.3),al=3.8,p=NOBAR);r(YARD,'b7b7b7',(120,A,18,40),'dark',a=(.12,.3),al=3.8);r(YARD,'d8b782',(100,200,45,80),'plate',a=(.46,.6),al=1.9,p=NOBAR.replace('Mask','Mask|Swatch|ColorHSB|Pointer'))
r('spaceshipeditormenu_assetlibrary','09111d',(18,60,300,A),'plate/v.6',al=5);r('spaceshipeditormenu_assetlibrary','ffffff',(10,40,5,60),'clear',f=(.2,.75))
r('workshoptargetmenu','00cc33',(15,80,15,80),'tone:7aa65c')
# ---- star map
MAP='jumpdatapanel|galaxystarmapmenu|factionbounty|starmaptemplate|planetinfocard|inspectmenu|galaxy2dmap|systeminfopanel'
r(MAP,'d8b782',(250,A,20,40),'choice',a=(.9,1),p='ListEntry');r(MAP,'09111d',(300,A,60,170),'plain',al=1.25);r(MAP,'09111d',(300,A,60,A),'panel',al=1.25);r(MAP,'09111d',(300,A,20,60),'dark',al=1.25);r(MAP,'e7cfa9',(300,A,24,50),'choice',al=1.25);r(MAP,'d8b782',(120,A,24,40),'choice~',a=(.7,1),al=1.34,p='Nameplate')
r(MAP,'9f1f34',(100,A,20,40),'hide:7a2029',whole=True);r(MAP,'d8b782|a5dede',(100,A,20,42),'dark',a=(.12,.3),al=3.6,p=NOBAR,whole=True);r('inspectmenu','e29620|d8b782',(60,A,20,A),'tone:c98f36',p='Warning',f=(0,.7));r(MAP,'423529',(250,A,60,130),'dark',p='Scan');r(MAP,'17100b',(300,A,40,90),'dark',al=1.18)
# ---- pages of text and small windows
r('installedcontentpanel|creationslibrarypanel|docacceptmenu','000000',(200,A,90,A),'panel',a=(.7,1),al=1.12,p='LoadPanel|Menu|root|^[^/]*/[0-9]+/')
r('installedcontentpanel|creationslibrarypanel|helppanel|docacceptmenu|bethesdanetlogin|pickpocketmenu','ffe7bd',(300,A,28,60),'choice',a=(.85,1),p=NOBAR.replace('Mask','Mask|Entry'));r('bethesdanetlogin','3d3126',(300,A,150,A),'panel',al=1.12)
r('textinputmenu','64523f',(200,A,30,70),'dark',a=(.3,.7),al=2);r('loadpanel|savepanel|mainmenu_loadpanel|starbornselectpanel','000000',(900,A,30,80),'dark',al=1.55)
r('inventorymenu','060607',(500,A,300,A),'panel');r('photomodemenu','000000',(400,A,150,A),'panel',a=(.6,.95),al=1.25);r('photomodemenu|photogallerymenu','000000',(120,A,30,90),'dark',a=(.5,.95),al=1.25)
r('powersmenu','d8b782',(300,A,24,50),'choice',p=NOBAR);r('shipcrewassignmenu','d8b782',(300,A,24,90),'choice')
# ---- favourites
r('favoritesmenu','d8b782',(250,A,24,50),'choice',p=NOBAR);r('favoritesmenu','000000',(60,110,60,110),'slot0',a=(.4,.8),al=1.7);r('favoritesmenu','d8b782|b7b7b7',(60,110,60,110),'slot1',p='Tier|Entry')
# ---- talking, and notes on the HUD
r('dialoguemenu','000000',(500,A,24,80),'dark',al=1.5,p='Base|BG');r('shipdialoguemenu','000000',(500,A,20,80),'dark',al=1.4);r('shipdialoguemenu','e29726',(500,A,20,80),'choice');r('shipdialoguemenu','e52027',(500,A,20,80),'sign:d9594c')
r('hudmenu|hudmessagesmenu','000000',(200,A,30,90),'dark',a=(.4,.8),al=1.5,p='Tip');r('hudmenu|hudmessagesmenu','d8b782',(40,60,40,60),'choice',p='Tip');r('hudmenu','000000',(44,60,44,60),'slot0',al=1.2,p='Social|#48|/')
r('hudmessagesmenu','00ccff|73ccdf',(60,A,8,20),'tone:d99a3c',p='Fill');r('monoclemenu','409e6f',(200,A,24,70),'sign:57a87c')
# ---- settings
SET='settingspanel|mainmenu_settingspanel'
r(SET,'035b74',(400,A,40,90),'dark');r(SET,'142128',(80,200,30,60),'dark',al=1.25);r(SET,'0388ad',(80,200,30,60),'sign');r(SET,'ffe7bd',(120,260,45,80),'dark',a=(.12,.3),al=4)
r(SET,None,(18,60,300,A),'plate/v',f=(.3,.75),box=True);r(SET,'035b74|00c8d9|00c5d9|2a8f86|0388ad',(40,A,20,A),'tone:c69d5a',f=(0,.45));r(SET,'035b74',(80,200,20,60),'gone',k='line',p='Binding');r(SET,'035b74|00c8d9|00c5d9|2a8f86|0388ad',(40,A,0,A),'tone:c69d5a',k='line')
# ---- mission boards: paper on a painted board, in each faction's colours
MB='missionboard'
r(MB,'eaebeb|ebecec|ededed|cccccc|e5e7e6',(500,A,200,A),'sheet:e6dcc2',t=True);r(MB,'ffffff',(500,A,200,A),'sheet:efe8d8',t=True)
r(MB,None,(500,A,40,80),'sign',a=(.9,1),t=True,p='MissionInfo|AvailableMissions');r(MB,None,(800,A,28,44),'sign',a=(.9,1),t=True,p='AvailableMissions');r(MB,'c9b561',(800,A,28,44),'plate',a=(.4,.6),al=1.9,p='AvailableMissions')
r(MB,'c9b561',(800,A,80,A),'plate',a=(.4,.6),al=1.9,p='MissionEntry_NoFaction');r(MB,None,(800,A,80,A),'sign',a=(.9,1),t=True,p='MissionEntry_(?!.*Border_mc)');r(MB,None,(800,A,80,A),'sign',a=(.4,.6),al=.8,t=True,p='MissionEntry_(?!.*Border_mc)')
# ---- terminals: the windows are folders and sheets of paper; the desktops behind them are the machine's own
GT='genesisterminalmenu';WIN='FolderView|DocumentView|PopupWindow'
r(GT,'d1d8e0|d6f7ff',(900,A,600,A),'sheet:dcdccc',a=(.9,1),t=True,p=WIN);r(GT,'cccccc|ebecec|d4d0cd|9d9ea0',(900,A,600,A),'sheet:ddd2bb',a=(.9,1),t=True,p=WIN)
r(GT,'d1c1a7|e8dcc6|ffe7bd',(900,A,600,A),'sheet',a=(.9,1),t=True,p=WIN);r(GT,'0b192b|891d1b|588685|1d5b84|707079|09111d|0a2337',(900,A,600,A),'hide',a=(.7,1),t=True,p=WIN)
r(GT,'e42229|e5b13a|e47742',(30,120,200,A),'sign/v',a=(.9,1),t=True,p=WIN)
# ---- the character's file
CG='chargenmenu'
r(CG,'233b45|243b45',(300,A,24,60),'dark',a=(.9,1),p=r'^(?!.*(CharGenMenu|344|Stepper|ToggleOption|UserID|#385|#118))');r(CG,'233b45|243b45',(140,A,28,40),'hide/.5:1f3640',a=(.9,1),p='AdditionalSliders');r(CG,'233b45|243b45',(140,A,28,140),'hide:1f3640',a=(.9,1),p=r'^(?!.*(CharGenMenu|344|#118))')
r(CG,'cad2cc',(800,A,40,80),'sheet:c9c3a6',a=(.4,.6),al=2,t=True);r(CG,'d8b782',(250,400,300,400),'sheet:d9bd8c',a=(.6,.9),al=1.3);r(CG,'607377',(600,A,80,120),'sheet:aeb0a0',al=2.6);r(CG,'d8b782',(600,A,40,120),'choice',a=(.4,.9),al=1.33)
r(CG,'8a9894',(1500,A,100,A),'sheet:b9b79f',p='CharGenMenu',of=3);r(CG,'233b45',(1500,A,24,40),'plate',p='CharGenMenu',of=3);r(CG,'d8b782',(300,A,30,50),'choice',a=(.9,1),p='Header')
# ---- smaller things
BADGE='datamenu|statusmenu|hudmessagesmenu|commsrelaydevice';BP=r'/(Triangle|Square|Polygon|Diamond|Cirlce|Circle)_|/hundredsMC'
r(BADGE,None,(80,160,75,160),'gilt',a=(.2,1),f=(0,.42),p=BP);r(BADGE,None,(8,160,20,160),'hide',a=(.2,1),edge=0,f=(.2,.985),p=BP);r(BADGE,None,(80,160,75,160),'tone:c08a3c',k='line',p=BP)
r('dataslatemenu','778585|384342',(200,A,40,120),'plate');r('dataslatemenu','aab5b9',(200,A,40,120),'sheet:dacfae')
r('locationspage','142128|0c111a',(480,540,70,95),'plain',p='LocationsPage');r('resourcepage|recipespage','0c111a',(480,540,70,95),'plain');r('locationspage|planetinfocard','b7b7b7|d8b782',(340,440,55,75),'dark',a=(.12,.3),al=3)
r('fanfaremenu','d8b782',(300,A,24,50),'choice',a=(.8,1),al=1.1);r('hudmessagesmenu|commsrelaydevice','d8b782',(240,320,30,50),'choice',p='LevelUpWidget')
r('dialoguecrewskillswidget','d8b782',(150,300,30,60),'plate',a=(.4,.6),al=2,p='CrewSkillsContainer');r('weapongroupassignmentmenu','d8b782',(120,A,14,50),'plate',a=(.4,.6),al=1.9)
r('hudcrewbuffs','000000',(300,A,24,40),'dark',a=(.7,.9),al=1.2);r('spaceshipiteminfocard|spaceshipinfomenu','d8b782',(200,A,60,120),'dark',a=(.12,.3),al=3.8);r('workshopsharedassets','ff0036',(200,A,20,40),'hide:59151c',a=(.12,.3),al=4)
r('spaceshipeditormenu_assetlibrary2','d8b782',(100,400,24,70),'plate',a=(.35,.45),al=2.4,p='ModuleSelection')
GK='genesisterminalkiosk_assetlibrary'
r(GK,None,(700,A,60,90),'sign',a=(.9,1),t=True,p='Background');r(GK,'ffe7bd',(1200,A,500,A),'sheet:e9dbb8',al=1.25,t=True)
r(GT,'[cdb][0-9a-f]d[78]?.*|ffe7bd|ede7b3|a79b89|9dc2c6|d8b782|b5a696|bed9e9',(120,180,70,130),'sheet',a=(.9,1),p='IconBackground');r(GT,None,(120,180,20,130),'sign',a=(.9,1),f=(.45,1.1),p='IconBackground')
BAN='planetinfocard|monoclemenu'
r(BAN,'ffe7bd',(340,520,30,90),'choice~',a=(.7,1),force=True);r(BAN,'e0b460|ea7a49|c7233b|2f4c79|2d4e7b|2f4d79',(60,240,30,90),'sign~',a=(.9,1),edge=0,f=(.3,.97),force=True)
r('planetinfocard|galaxystarmapmenu','423529',(250,A,60,130),'dark',a=(.8,1))
# ---- pictures of the earlier passes that were too dark or too light for their letters: movie, clip, state, material
REPAINT=[(re.compile('(?:%s)$'%m),re.compile(c+'$'),re.compile(l+'$'),mat) for m,c,l,mat in(
 ('fanfaremenu','Header_41','Rare','sign:7fd0df'),('fanfaremenu','Header_41','Epic','sign:a08be6'),('fanfaremenu','Header_41','Legendary|Exotic','sign:eec162'),
 ('spaceshipeditormenu|spaceshipinfomenu','StatEntry','unselected','dark'),
 ('missionboard','MissionEntry_(Constellation|HouseVaruun|TrackersAlliance)','Registered','sign:86825f'),('missionboard','MissionEntry_UnitedColonies','Registered','sign:b5b08c'))]
