![Hearthlight](docs/header.jpg)

# Hearthlight

An interface theme for Starfield: walnut, brass, leather and lamplight, after old libraries and modern mountain lodges. It covers every menu of the game and the HUD, in normal and large text.

Status: 2.22.0, for Starfield 1.16.244. The menus were checked with English text. The changes since 2.8.4 were tested with the tools in this repository, not yet in the game.

This repository holds the source: the artwork, the scripts that put it into the menus, the main menu's video room, the plugin, the shaders and the installer. The finished menus aren't here because they contain Bethesda's files. You build them from your own copy of the game.

| | |
|---|---|
| ![Main menu](docs/main-menu.jpg) | ![HUD with an open container](docs/hud.jpg) |
| ![Inventory](docs/inventory.jpg) | ![Ship](docs/ship.jpg) |
| ![Skills](docs/skills.jpg) | ![Loading screen](docs/loading-screen.jpg) |

The HUD in its other look, minimalistic:

![The minimalistic HUD with an open container](docs/hud-minimalistic.jpg)

Horizon UI's HUD in Hearthlight's look:

![Horizon UI's cards in leather and brass](docs/horizon-ui.jpg)

Compact rows:

![Mission log and crew list with compact rows](docs/compact-rows.jpg)

Light and dark pages:

![Research laboratory, mission board and terminal on light paper](docs/pages-light.jpg)
![The same on dark leather](docs/pages-dark.jpg)

Menus on an ultrawide screen:

![The mission log at 3440 x 1440 without and with the plugin, the research laboratory, the inventory and the pause menu](docs/ultrawide.jpg)

Patch for Skill Menu UI Overhaul:

![Skill Menu UI Overhaul before and after](docs/skill-menu-ui-overhaul.jpg)

These are renders of the mod's files with sample data, not screenshots.

## Parts

| Part | Needs |
|---|---|
| Menus and HUD, with Franklin Gothic or Libre Franklin as the lettering | nothing else |
| Rendered icons in the favorites menu for food, medicine, grenades, mines and clothes, by the rules of StarUI Injector (without it, one icon for each kind) | [StarUI Injector SF](https://github.com/drvictorvs/StarUIInjector-SF) 0.24.0 or later |
| Minimalistic HUD: dark see-through grounds, thin brass lines and slim bars in place of wood, leather and glass. For the container list, item card, watch, health panel, notices, hiding and the enemy's health, and for the versions of StarUI HUD, Horizon UI, Suit Protection Meter, Enhanced Subtitles and ChronoMark MK II. The cockpit, the favorites menu and the key caps keep the other look | nothing else |
| Compact rows: 14 missions or 11 crew members on one screen, instead of 10 or 6 | nothing else |
| Dark pages: light ink on dark leather for the research laboratory, mission boards, terminals and kiosks, data slates and the character creator. Light paper is the other choice | nothing else |
| Sentence case text: the game's text and the labels of its menus with fewer capitals, in English, German, Spanish, French, Italian, Polish and Brazilian Portuguese | nothing else |
| Ultrawide: on screens wider than 16:9, no black bars beside most menus, the game's and those of the mods below alike. The inventory, containers and trade use the whole width. The data menu, status, skills, missions, crew, research, workbenches, pause menu and character creator get a wide frame and background around their contents. Bars stay beside the main menu, Creations, the login window, terminals, slates and documents | [SFSE](https://www.nexusmods.com/starfield/mods/106), or [Native Ultrawide Menus](https://www.nexusmods.com/starfield/mods/9410) with Hearthlight winning over it |
| Fireside room, a 4K video behind the main menu | nothing else |
| Hearthlight FX: lamplight that follows the mouse, blur behind the menus | [SFSE](https://www.nexusmods.com/starfield/mods/106), [Address Library](https://www.nexusmods.com/starfield/mods/3256), [OSF UI](https://www.nexusmods.com/starfield/mods/17711) 2.x |
| Warm tone shaders | [Luma](https://www.nexusmods.com/starfield/mods/4821) build ebe4a52, Starfield Shader Injector |
| Theme for Liftoff | [Liftoff](https://github.com/drvictorvs/Liftoff-SF) 1.2.0 or later |
| Menus that only one mod has: [OSF Settings](https://www.nexusmods.com/starfield/mods/18326), [ChronoMark MK II](https://www.nexusmods.com/starfield/mods/18954), the scope card of [Horizon UI](https://www.nexusmods.com/starfield/mods/18726) and [Transporter](https://github.com/drvictorvs/Transporter-SF) | the mod in question |

## Mods with menus of their own

The installer asks once for each menu. Vanilla is the game's own menu in Hearthlight's look. The others are the menus of these mods in the same look, and need the mod. All of them have an ultrawide version.

| Menu | Besides Vanilla |
|---|---|
| Inventory, containers and trade | [StarUI Inventory](https://www.nexusmods.com/starfield/mods/773) |
| Workbenches | [StarUI Workbench](https://www.nexusmods.com/starfield/mods/4966) |
| Outpost building and ship decoration | [StarUI Outpost](https://www.nexusmods.com/starfield/mods/5766) |
| Ship builder | [Horizon Ship Builder](https://www.nexusmods.com/starfield/mods/19372), [StarUI Ship Builder](https://www.nexusmods.com/starfield/mods/6402) |
| Ship page | [Spacefaring Economy](https://www.nexusmods.com/starfield/mods/12022) |
| Skills | [Fields of Expertise](https://www.nexusmods.com/starfield/mods/18819), [Skill Menu UI Overhaul](https://www.nexusmods.com/starfield/mods/18393) |
| Powers | [Aetherium - Schools of Power](https://www.nexusmods.com/starfield/mods/18063) |
| Mission log | [Compact Mission Menu](https://www.nexusmods.com/starfield/mods/682), compact rows |
| Crew list | [Compact Crew Menu](https://www.nexusmods.com/starfield/mods/3014), compact rows |
| Character creator | [CharGenMenu](https://www.nexusmods.com/starfield/mods/6850) |
| Container list, item card and messages | [Horizon UI](https://www.nexusmods.com/starfield/mods/18726) (its whole HUD and the F11 window), [StarUI HUD](https://www.nexusmods.com/starfield/mods/3444) |
| Watch and health | [Suit Protection Meter](https://www.nexusmods.com/starfield/mods/17863) |
| Subtitles | [Horizon UI](https://www.nexusmods.com/starfield/mods/18726), [Enhanced Subtitles](https://www.nexusmods.com/starfield/mods/1914) |
| Favorites | [Horizon UI](https://www.nexusmods.com/starfield/mods/18726), [Faster Favorites Menu](https://www.nexusmods.com/starfield/mods/1581) |
| Hand scanner | [Horizon UI](https://www.nexusmods.com/starfield/mods/18726), together with its HUD |
| Cockpit | [Ship HUD Tweaks](https://www.nexusmods.com/starfield/mods/5518) |
| Grav jump gauge | [Grav Jump Component UI Overhaul](https://www.nexusmods.com/starfield/mods/15154) |
| Conversations | [Horizon UI](https://www.nexusmods.com/starfield/mods/18726), [Enhanced Dialogue Interface](https://www.nexusmods.com/starfield/mods/871), [Better Dialogue Controls](https://www.nexusmods.com/starfield/mods/1223) |
| Dialogue by radio | [Better Dialogue Controls](https://www.nexusmods.com/starfield/mods/1223) |
| Star map | [Immersive Play - Planet Descriptions](https://www.nexusmods.com/starfield/mods/18091) |
| Loading screen | [Transit Report](https://www.nexusmods.com/starfield/mods/18687) |

The installer preselects the mods it finds. In Mod Organizer 2 that needs the setting `use_any_file` of its Fomod Installer, under Settings > Plugins. Without it, and in Vortex, an installer sees only esm, esp and esl files, and a page says so. For a mod that isn't here and brings a menu of its own, pick Vanilla and let that mod win.

The Horizon menus are made from Horizon UI 0.44.4 and Horizon Ship Builder 0.2.0.0. The ship builder works with the [standalone mod](https://www.nexusmods.com/starfield/mods/19372) and with the one in Horizon UI's own installer; the standalone doesn't need the rest of Horizon UI. The settings in Horizon's F11 window keep working. After an update of Horizon, pick Vanilla and let Horizon win until there is a new version here.

## What is where

| Folder | Contents |
|---|---|
| `art/` | Every frame, panel, gauge and badge as a height field, lit in Blender. `signs.py` makes painted boards, dyed leather and rag paper in any colour. Finished pictures in `art/out/` |
| `menus/` | Puts the art into the game's menu movies. `build.sh` runs all steps. `flat.py` lists the flat blocks of colour that are left, `dress.py` turns them into materials by the rules in `dressrules.py`, `contrast.py` finds letters that stand out less than before. `night.py` makes the dark pages: it turns paper into dyed leather, then looks at every letter, line and sign on its new ground and lights up what would be lost. `steady.py` makes sure that every place in a menu keeps one child through all states, because scripts lose hold of a child that is replaced, and that a picture put in a clip's place still has the named child that scripts reach for. `benches.py` teaches StarUI Workbench the theme's colours, on your own copy of it. `compact.py` lowers the rows of the mission log and the crew list. `badge.py` recolours the skill badges' outline and name plate from the menu's own class. `subtitles.py` lets Hearthlight's HUD messages show the subtitles of Enhanced Subtitles. `hl/markers3.py` puts the compass markers, warnings and grenade and mine icons of `art/markers.py` into the HUD. `wide.py` gives the inventory, container and trade menus a class of our own (`wide/HearthlightPage.as`) that spreads them over a wide screen, and `widepage.py` draws the frame for it. `touching.py` measures the room between every text and the borders around it, `clear.py` and `room.py` make room, `extent.py` finds panels of the wrong size, `lighter.py` makes the finished files smaller. `widemenus.py` puts a wide frame and background around the other menus, whose contents stay in the middle |
| `art/STYLE.md`, `art/catalogue.py` | How icons and other pictures look and how to make one that matches. The second puts the finished icons on [one sheet](docs/icons.jpg), at any size |
| `art/icons.py`, `menus/icons.py`, `menus/iconsin.py`, `menus/weaponicon.py`, `menus/favorites/` | The icons of the favorites menu, the research laboratory and the HUD. The first has the designs, the second renders them (also those of the game's weapons and powers and of StarUI Injector, from their outlines), the third puts them into the movies. The fourth colours the weapon on the health panel like the ammunition's numbers. The favorites menu painted every icon in one colour, so its icon clips get a class of their own, `HearthlightIcon.as`; the menu's script stays as it is. Each weapon, power and item has a small file in `Interface/Hearthlight/Favorites`, loaded when a slot needs it |
| `menus/s1/`, `menus/hl/` | First pass (colours, lettering, buttons) and second pass (panels, gauges, letters, icons) |
| `menus/font/` | Libre Franklin in the game's font file, with the characters StarUI Injector writes behind item names (`marks.py`, drawn for this from its silhouettes; `boxes.py` centres each in a box of one size, so that they stand evenly) |
| `menus/conditions.py` | The marks of afflictions, treatments and hazards in the inventory, the item card, the data menu, the status page, the pharmaceutical lab and the notices, as the cut stones the HUD has |
| `menus/cardicons.py` | The signs of the item card and wherever else they appear: legendary effects as cut stars, mods as a cogwheel, damage as in the favorites menu, resistances as the HUD's stones. It finds them by the labels of their frames, so it works on other versions of a menu too |
| `menus/sorticons.py`, `menus/sorts/` | The signs of the categories in the inventory, containers and trade, in the wide list and in StarUI Inventory's narrow column. The menus coloured the sign by the rarity of what is equipped; the sign gets a class of its own, `HearthlightSort.as`, that undoes the colour of the row it is in, so only the letters and the row show the rarity |
| `art/skills.py`, `art/trace.py`, `menus/skillicons.py` | The skills' signs, their badges and the factions' emblems of the mission log. The first has the designs and renders them, the second takes the contours of hands, faces and animals from the game's symbols in `/work/input`, the third puts the finished castings into `skillpatches` and `factions`, the libraries every menu takes them from, and makes the large badges of the skills' pages (`textures`). `menus/coins.py` makes the same emblems into the coins of Transit Report's loading screen |
| `menus/shipmenu.py` | The ship menu: modeled signs on the overview card, and the power of the systems and the reactor as flat bars of gold without the frames and wires around them, and a plain header over the card. Works on a mod's version of the menu too |
| `menus/blocknames.py` | Gives every script block of a movie a name of its own. The game skips a second block with the name of one it has read, and the Flex compiler calls all of them `frame1`. Run it last, after every step that adds a class; `--check` only looks |
| `menus/cardpanel.py`, `menus/card/` | The item card's panel for effects and mods, whose height the menu sets to fit its text: one frame for every 2 units of height, and a class that picks it, so the rims and corners keep their size |
| `text/` | The game's text and interface labels in sentence case, for English, German, Spanish, French, Italian, Polish and Brazilian Portuguese. `sentencecase.py` changes only what is all capitals, and gives each word the form that the language's own running text in the game gives it, so German nouns, names and acronyms keep their capitals. `names/` has the exceptions, `check.py` compares the result with the original. The result is the game's text, so it isn't here. |
| `menus/minimal.py`, `menus/mincheck.py` | The minimalistic HUD, made from the finished one: only shapes change, into plain colours, which the game can draw in every mode. Names, places and scripts stay. `minimal.py parts FOLDER` makes the installer's part `HUD look`. The second compares the two looks and stops if anything else differs |
| `menus/rev/` | Reads from `Starfield.exe` which pictures the game can draw |
| `fireside/` | The room behind the main menu: Blender scene, fire simulation, Bink video writer. `Notes.txt` has the steps |
| `plugin/`, `shaders/` | Hearthlight FX and the two shaders. `plugin/wide/` is HearthlightWide, which takes one flag from 18 of the game's menus while the window is wider than 16:9, so that the game doesn't put them between black bars. It finds the places by their bytes and doesn't depend on the game's version |
| `transit-report/` | Scripts and pictures of the Transit Report patch, and what changed from the original |
| `menus/plates.py`, `menus/plates/` | The gold piece under the chosen skill, in the shape of its badge, for the game's skill menu and the themed ones of Skill Menu UI Overhaul and Fields of Expertise. `HearthlightChosen.as` shows it in the clip that had the badge's outline |
| `menus/undye.py` | Takes the game's one-color dye off two emblems, in the quest log (quests without a faction) and on the mission board (Ryujin): on an emblem with a ground it leaves a plain square |
| `menus/flatsorts.py` | The inventory, container and trade menus with the categories' flat signs, for the installer's choice: takes them from the original files and leaves everything else as it is in the finished ones |
| `skill-menu-ui-overhaul/` | The patch for that mod, which draws its menu by script: `as3/` is a class of our own that lays painted pieces into its sprites, `script.py` adds the calls to its methods, `pieces.py` makes the pieces and adds them with the class. It also handles Fields of Expertise, which is built on that menu and adds pages of its own |
| `enhanced-dialogue-interface/` | For that mod: `settings.py` writes Hearthlight's colors as the preset file that the mod reads. `rows.py` and `as3/` lay painted plates behind the lines, which the mod draws by script |
| `horizon-ui/` | For Horizon UI and its ship builder, which draw everything by script. `as3/HearthlightInk.as` is a pen that takes the place of a sprite's `graphics`: it lays painted pieces under cards, windows and rows, and turns bars into brass tubes with glass over the liquid. `hudmenu.py`, `cards.py` and `shipbuilder.py` hand it to their drawing functions and change nothing else in their scripts, `signs.py` says which rendered icon stands for which of Horizon's flat ones and puts it in the same place (an icon that has no picture stays as Horizon draws it, and so do all of them in the minimalistic look), `look.py` makes the pieces and the colours, `settings.py` lets them start with the game's lettering. `build.sh` runs it all on your own copy of the mod, and `balance.py` follows the stack through every changed script, because the game drops a method that leaves it uneven |
| `liftoff-theme/` | The theme for Liftoff, ready to use |
| `menus/widecreator.py`, `menus/wide/` | The wide layouts. The first does the character creator: the parts of its page go on beyond the stage as mirrored copies, and a class of ours tells the game where the character stands. It works on the game's menu and on CharGenMenu's |
| `installer/` | Writes and tests the FOMOD installer. The tables in `fomod.py` list every choice, the files it brings and what preselects it |
| `bench/` | Runs whole menus outside the game with sample data |

## Build

The scripts run on Linux with Python 3.13, a C compiler, Java and `7z`:

```
pip install numpy scipy opencv-python pillow cairocffi fonttools skia-pathops shapely unicorn capstone pefile bpy
./workspace.sh
```

`workspace.sh` copies everything to `/work`, where the scripts expect it. Then add what can't be included:

| Put | At |
|---|---|
| The game's `interface` folder, unpacked from `Starfield - Interface.ba2` | `/work/input/mods/Vanilla Interface/interface/` |
| `Starfield - Interface.ba2` | `/work/input/Starfield/Data/` |
| `Starfield.exe`, for the check at the end | anywhere under `/work/input/` |
| [JPEXS Free Flash Decompiler](https://github.com/jindrapetrik/jpexs-decompiler) | `/work/ffdec/`, with the program in `app/` |

```
sh menus/build.sh                      # all 63 menus of the first pass's list, well over a quarter of an hour on two cores
sh menus/build.sh inventorymenu.swf    # or only some
```

The finished menus are in `/work/core/done`, and the mission log and crew list with compact rows in `/work/core/compact` (built when the two menus are, in both text sizes). The dark pages are in `/work/core/dark`. For each folder, one of the last lines has to say `pictures of ours that could crash: 0`: the game crashes on a picture it has no pipeline for. The [modding notes](https://github.com/drvictorvs/StarfieldModdingNotes) explain why.

`python3 dress.py done --list`, in `/work/core`, shows what the rules in `dressrules.py` match, with the size and the colour each block has on screen. `python3 contrast.py before after` compares the letters of two folders in every state.

`python3 touching.py done --out near.json`, in `/work/core`, lists how close each text comes to a line or a rim. Look at the short distances before changing anything: many belong to states that never show together, to filler text or to clips a script moves.

This is the working source, not a polished build system. The list in `menus/s1/stage1.py` names the 63 menus that were built from the game's files in this form. The simpler ones went through the same steps in earlier versions and can be built by name.

The patch for Skill Menu UI Overhaul is built from the mod's own two files, version 1.5.0:

```
sh skill-menu-ui-overhaul/build.sh "/work/input/mods/Skill Menu UI Overhaul/Interface" /work/output/skillmenu
```

With the folder of Fields of Expertise 0.4 it makes the patch for that mod.

The patch for Enhanced Dialogue Interface is built from version 2.0.1, the one for 120 frames per second.

```
sh enhanced-dialogue-interface/build.sh "/work/input/mods/Enhanced Dialogue Interface/Interface" /work/output/dialogue
```

These, the favorites menu and the wide layouts need a Flex SDK as `/work/flex/lib/flex_sdk` and `playerglobal.swc` 11.1 in `/work/flex/` (npm packages `flex-sdk` and `playerglobal`). `build.sh` in `menus/` puts the files for Enhanced Subtitles in `/work/core/subtitles`.

To change artwork, run a script in `/work/art` (for example `python3 ring.py`) and build again. The scripts that render need the photos listed under Credits in `/work/art/src/`; `python3 standins.py` makes plain stand-ins for the ones that aren't there. The icons are finished in `art/out/ic/`. To render them again: `cd /work/core && python3 icons.py render weapons 32` (or `kinds`, `powers`, `signs`, `injector`, `food`; `MISSING=1` leaves out what is there). The last two take their outlines from a release of StarUI Injector in `/work/input/mods/StarUIInjectorSF/`. The item card's stars and cogwheel come from `cd /work/art && python3 icons.py Star1,Star2,Star3,Star4,Cog 96`, those of the inventory's categories from `python3 icons.py Crate,Throwables,Ammo,Notes,Resources,All 96`. The ship menu's signs and bars come from `python3 icons.py ship 64`. Two sheets at a time need about 8 GB.

Hearthlight FX needs Visual Studio 2022 or later, CommonLibSF, spdlog 1.16.0 and JSON for Modern C++ 3.12.0. Set the folders at the top of `plugin/build.cmd` and run it. `plugin/wide/build.sh` makes HearthlightWide with MinGW-w64 and, if Wine is there, tests it in a small program that has the game's instructions. The shaders are compiled with the DirectX Shader Compiler:

```
dxc -T ps_6_6 -E PS -HV 2021 -WX -O3 -Fo ScaleformComposite_1FEAC_ps.bin ScaleformComposite_1FEAC.hlsl
dxc -T ps_6_6 -E PS -WX -O3 -Fo BinkMovie_1FEAD_ps.bin BinkMovie_1FEAD.hlsl
```

`python3 bench/hud.py core watch pic` shows the watch with every kind of marker (`PHC` names another `playerhudcomponents` to look at). `WIDE=2.3889 python3 bench/wide.py core inventory out.png` shows the inventory as on a 3440x1440 screen. `container` and `barter` are the other two menus, `star` in place of `core` takes StarUI Inventory's, and without `WIDE` the screen is 16:9. `WIDE=2.3889 python3 bench/many.py OUTDIR - missionmenu skillsmenu` does the same for the other menus. `bench/fresh.py` changes a movie so that Ruffle treats a replaced child as the game does. `favorites.py out.png folder` shows the favorites menu with icons of every sort. `pages.py` shows the laboratory, boards, terminals and slates, `workbench.py` the spacesuit workbench of StarUI Workbench, and `skillmenu.py` the menu of Skill Menu UI Overhaul with any clicks you list. For Fields of Expertise, `fields.py` first puts a class into the file that answers in place of the mod's plugin. `dialogue.py talk out.png` shows a conversation and `persuade` a persuasion, with a movie and the folder of its settings files if you name them. `notices.py PREFIX core` shows the notices of a mission, a place and a level, and hiding with an enemy's health. `subs.py` shows a subtitle; Ruffle refuses the class of Enhanced Subtitles until its two `AdjustPositioningAndSize` methods return the same type.

The bench also needs `playwright`, Google Chrome, [Ruffle](https://ruffle.rs) as `/work/ruffle/node_modules/@ruffle-rs/ruffle` and the game's `interface` folder as `/work/bench/van`.

The installer is made from a folder that holds each part in a folder of its own, laid out like the game's `Data` folder, under the names that the tables in `installer/fomod.py` give (`Core`, `Dark pages/Pages`, `Patches/StarUI Inventory` and so on):

```
python3 menus/minimal.py parts /work/parts      # the HUD's second look
python3 installer/fomod.py /work/parts pack
python3 installer/fomodtest.py /work/parts
```

The test needs `lxml` and `pyfomod`. It goes through every pair of choices and 3000 random whole installs and checks that each gives exactly the files that were picked. It answers the installer's questions about files the way Mod Organizer 2 does, with its `use_any_file` setting on and off. A list of the files in a setup as the second argument shows what opens preselected there.

## Credits

- Wood, brass, onyx and marble photos: [ambientCG](https://ambientcg.com) (CC0). Room light and leather grain, by Rob Tuytel: [Poly Haven](https://polyhaven.com) (CC0)
- Fire sound: "Fireplace" by ezwa, soundbible.com/1543 (public domain)
- Lettering: [Libre Franklin](https://github.com/googlefonts/Libre-Franklin) and Cinzel (SIL OFL 1.1)
- [Transit Report](https://github.com/JerKnuts/Transit-Report) by JerKnuts (GPL-3.0-or-later)
- [OSF Settings and OSF UI](https://github.com/ozooma10) by ozooma10 (GPL-3.0)
- Spacefaring Economy by rbt - S1NDERION (CC BY-SA 4.0)
- With permission: StarUI by m8r98a4f2; Compact Mission Menu (with a change by Unreleasedd), Compact Crew Menu, Faster Favorites Menu and Ship HUD Tweaks by Stentorious; [Skill Menu UI Overhaul](https://www.nexusmods.com/starfield/mods/18393) by LX6R; Fields of Expertise by moron30; Aetherium by Kilonova24; Better Dialogue Controls by Jonathan Feenstra; [Horizon UI](https://github.com/moragar360/HorizonUI-Starfield) and Horizon Ship Builder by moragar; Planet Descriptions by fabs1; CharGenMenu by Expired6978; ChronoMark MK II by Wekon01; Suit Protection Meter by Fyntastic; Grav Jump Component UI Overhaul by PeterMaster; the icon characters of [IconSortingTags](https://www.nexusmods.com/starfield/mods/312); Franklin Gothic
- [Enhanced Subtitles](https://www.nexusmods.com/starfield/mods/1914) by Seb263. The patch contains nothing of it
- [Enhanced Dialogue Interface](https://www.nexusmods.com/starfield/mods/871) by Seb263. Only the look was changed
- [Luma](https://github.com/EndlesslyFlowering/Starfield-Luma) by Ersh, Pumbo, Nukem, Lilium and ShortFuse, and [CommonLibSF](https://github.com/libxse/commonlibsf) (GPL-3.0 with exceptions). The plugin interface of [SFSE](https://github.com/ianpatt/sfse), by Ian Patterson (MIT)
- Tables of the Bink format: [FFmpeg](https://ffmpeg.org) (LGPL 2.1 or later)

Made with Claude (Anthropic) and ChatGPT/Codex (OpenAI).

## Licence

The code is under the [GNU GPL 3.0](LICENSE), with the [exceptions](licences/GPL%20exceptions.txt) for modding libraries. `fireside/tables.h` keeps FFmpeg's LGPL, and the fonts keep the SIL Open Font License (see `licences/`).

The artwork is not covered by it. Please ask before using it in another project.

Starfield, its interface files and its text belong to Bethesda Game Studios.
