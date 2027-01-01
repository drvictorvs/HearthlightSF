![Hearthlight](docs/header.jpg)

# Hearthlight

An interface theme for Starfield: walnut, brass, leather and lamplight, after old libraries and modern mountain lodges. It covers every menu of the game and the HUD, in normal and large text.

Status: 2.20.0, for Starfield 1.16.244 with English text. The changes since 2.8.4 were tested with the tools in this repository, not yet in the game.

This repository holds the source: the artwork, the scripts that put it into the menus, the main menu's video room, the plugin, the shaders and the installer. The finished menus aren't here because they contain Bethesda's files. You build them from your own copy of the game.

| | |
|---|---|
| ![Main menu](docs/main-menu.jpg) | ![HUD with an open container](docs/hud.jpg) |
| ![Inventory](docs/inventory.jpg) | ![Ship](docs/ship.jpg) |
| ![Skills](docs/skills.jpg) | ![Loading screen](docs/loading-screen.jpg) |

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
| Menus and HUD, with Libre Franklin as the lettering | nothing else |
| Rendered icons in the favorites menu for food, medicine, grenades, mines and clothes, by the rules of StarUI Injector (without it, one icon for each kind) | [StarUI Injector SF](https://github.com/drvictorvs/StarUIInjector-SF) 0.24.0 or later |
| Compact rows: 14 missions or 11 crew members on one screen, instead of 10 or 6 | nothing else |
| Dark pages: light ink on dark leather for the research laboratory, mission boards, terminals and kiosks, data slates and the character creator | nothing else |
| Ultrawide menus: on screens wider than 16:9, no black bars beside most menus. The inventory, containers and trade use the whole width. The data menu, status, skills, missions, crew, research, workbenches and pause menu get a wide frame and background around their contents | [SFSE](https://www.nexusmods.com/starfield/mods/106), or [Native Ultrawide Menus](https://www.nexusmods.com/starfield/mods/9410) with Hearthlight winning over it |
| Fireside room, a 4K video behind the main menu | nothing else |
| Hearthlight FX: lamplight that follows the mouse, blur behind the menus | [SFSE](https://www.nexusmods.com/starfield/mods/106), [Address Library](https://www.nexusmods.com/starfield/mods/3256), [OSF UI](https://www.nexusmods.com/starfield/mods/17711) 2.x |
| Warm tone shaders | [Luma](https://www.nexusmods.com/starfield/mods/4821) build ebe4a52, Starfield Shader Injector |
| Theme for Liftoff | [Liftoff](https://github.com/drvictorvs/Liftoff-SF) 1.2.0 or later |
| Patches for [Transit Report](https://www.nexusmods.com/starfield/mods/18687), [OSF Settings](https://www.nexusmods.com/starfield/mods/18326), [Spacefaring Economy](https://www.nexusmods.com/starfield/mods/12022), [Skill Menu UI Overhaul](https://www.nexusmods.com/starfield/mods/18393), [Enhanced Subtitles](https://www.nexusmods.com/starfield/mods/1914), [Enhanced Dialogue Interface](https://www.nexusmods.com/starfield/mods/871) (colors only, in a settings file of ours that the mod reads) and [Transporter](https://github.com/drvictorvs/Transporter-SF) | the mod in question |

Two mods can't both supply the same menu. For a mod that needs its own menus and has no patch here, such as StarUI, let that mod win.

## What is where

| Folder | Contents |
|---|---|
| `art/` | Every frame, panel, gauge and badge as a height field, lit in Blender. `signs.py` makes painted boards, dyed leather and rag paper in any colour. Finished pictures in `art/out/` |
| `menus/` | Puts the art into the game's menu movies. `build.sh` runs all steps. `flat.py` lists the flat blocks of colour that are left, `dress.py` turns them into materials by the rules in `dressrules.py`, `contrast.py` finds letters that stand out less than before. `night.py` makes the dark pages: it turns paper into dyed leather, then looks at every letter, line and sign on its new ground and lights up what would be lost. `steady.py` makes sure that every place in a menu keeps one child through all states, because scripts lose hold of a child that is replaced, and that a picture put in a clip's place still has the named child that scripts reach for. `benches.py` teaches StarUI Workbench the theme's colours, on your own copy of it. `compact.py` lowers the rows of the mission log and the crew list. `badge.py` recolours the skill badges' outline and name plate from the menu's own class. `subtitles.py` lets Hearthlight's HUD messages show the subtitles of Enhanced Subtitles. `hl/markers3.py` puts the compass markers, warnings and grenade and mine icons of `art/markers.py` into the HUD. `wide.py` gives the inventory, container and trade menus a class of our own (`wide/HearthlightPage.as`) that spreads them over a wide screen, and `widepage.py` draws the frame for it. `touching.py` measures the room between every text and the borders around it, `clear.py` and `room.py` make room, `extent.py` finds panels of the wrong size, `lighter.py` makes the finished files smaller. `widemenus.py` puts a wide frame and background around the other menus, whose contents stay in the middle |
| `art/icons.py`, `menus/icons.py`, `menus/iconsin.py`, `menus/weaponicon.py`, `menus/favorites/` | The icons of the favorites menu, the research laboratory and the HUD. The first has the designs, the second renders them (also those of the game's weapons and powers and of StarUI Injector, from their outlines), the third puts them into the movies. The fourth colours the weapon on the health panel like the ammunition's numbers. The favorites menu painted every icon in one colour, so its icon clips get a class of their own, `HearthlightIcon.as`; the menu's script stays as it is. Each weapon, power and item has a small file in `Interface/Hearthlight/Favorites`, loaded when a slot needs it |
| `menus/s1/`, `menus/hl/` | First pass (colours, lettering, buttons) and second pass (panels, gauges, letters, icons) |
| `menus/font/` | Libre Franklin in the game's font file, with the characters StarUI Injector writes behind item names (`marks.py`, drawn for this from its silhouettes; `boxes.py` centres each in a box of one size, so that they stand evenly) |
| `menus/conditions.py` | The marks of afflictions, treatments and hazards in the inventory, the item card, the data menu, the status page, the pharmaceutical lab and the notices, as the cut stones the HUD has |
| `menus/cardicons.py` | The signs of the item card and wherever else they appear: legendary effects as cut stars, mods as a cogwheel, damage as in the favorites menu, resistances as the HUD's stones. It finds them by the labels of their frames, so it works on other versions of a menu too |
| `menus/sorticons.py`, `menus/sorts/` | The signs of the categories in the inventory, containers and trade, in the wide list and in StarUI Inventory's narrow column. The menus coloured the sign by the rarity of what is equipped; the sign gets a class of its own, `HearthlightSort.as`, that undoes the colour of the row it is in, so only the letters and the row show the rarity |
| `menus/cardpanel.py`, `menus/card/` | The item card's panel for effects and mods, whose height the menu sets to fit its text: one frame for every 2 units of height, and a class that picks it, so the rims and corners keep their size |
| `text/` | The game's text and interface labels in sentence case, for German, Spanish, French, Italian, Polish and Brazilian Portuguese. `sentencecase.py` changes only what is all capitals, and gives each word the form that the language's own running text in the game gives it, so German nouns, names and acronyms keep their capitals. `names/` has the exceptions, `check.py` compares the result with the original. The result is the game's text, so it isn't here. English was made before these scripts |
| `menus/rev/` | Reads from `Starfield.exe` which pictures the game can draw |
| `fireside/` | The room behind the main menu: Blender scene, fire simulation, Bink video writer. `Notes.txt` has the steps |
| `plugin/`, `shaders/` | Hearthlight FX and the two shaders. `plugin/wide/` is HearthlightWide, which takes one flag from 17 of the game's menus while the window is wider than 16:9, so that the game doesn't put them between black bars. It finds the places by their bytes and doesn't depend on the game's version |
| `transit-report/` | Scripts and pictures of the Transit Report patch, and what changed from the original |
| `skill-menu-ui-overhaul/` | The patch for that mod, which draws its menu by script: `as3/` is a class of our own that lays painted pieces into its sprites, `script.py` adds the calls to its methods, `pieces.py` makes the pieces and adds them with the class. It also handles Fields of Expertise, which is built on that menu and adds pages of its own |
| `enhanced-dialogue-interface/` | For that mod: `settings.py` writes Hearthlight's colors as the preset file that the mod reads, which is the part in the installer. `rows.py` and `as3/` lay painted plates behind the lines, which the mod draws by script, on your own copy of its menu |
| `liftoff-theme/` | The theme for Liftoff, ready to use |
| `installer/` | Writes and tests the FOMOD installer |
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

With the folder of Fields of Expertise 0.4 it makes the patch for that mod. That one isn't in the public installer.

The patch for Enhanced Dialogue Interface is built from your own copy of version 2.0.1. The finished menus are only for your own use: the mod's author wants to be asked before changed files are shared. So the installer has just the settings file.

```
sh enhanced-dialogue-interface/build.sh "/work/input/mods/Enhanced Dialogue Interface/Interface" /work/output/dialogue
```

These, the favorites menu and the wide layouts need a Flex SDK as `/work/flex/lib/flex_sdk` and `playerglobal.swc` 11.1 in `/work/flex/` (npm packages `flex-sdk` and `playerglobal`). `build.sh` in `menus/` puts the files for Enhanced Subtitles in `/work/core/subtitles`.

To change artwork, run a script in `/work/art` (for example `python3 ring.py`) and build again. The scripts that render need the photos listed under Credits in `/work/art/src/`; `python3 standins.py` makes plain stand-ins for the ones that aren't there. The icons are finished in `art/out/ic/`. To render them again: `cd /work/core && python3 icons.py render weapons 32` (or `kinds`, `powers`, `signs`, `injector`, `food`; `MISSING=1` leaves out what is there). The last two take their outlines from a release of StarUI Injector in `/work/input/mods/StarUIInjectorSF/`. The item card's stars and cogwheel come from `cd /work/art && python3 icons.py Star1,Star2,Star3,Star4,Cog 96`, those of the inventory's categories from `python3 icons.py Crate,Throwables,Ammo,Notes,Resources,All 96`. Two sheets at a time need about 8 GB.

Hearthlight FX needs Visual Studio 2022 or later, CommonLibSF, spdlog 1.16.0 and JSON for Modern C++ 3.12.0. Set the folders at the top of `plugin/build.cmd` and run it. `plugin/wide/build.sh` makes HearthlightWide with MinGW-w64 and, if Wine is there, tests it in a small program that has the game's instructions. The shaders are compiled with the DirectX Shader Compiler:

```
dxc -T ps_6_6 -E PS -HV 2021 -WX -O3 -Fo ScaleformComposite_1FEAC_ps.bin ScaleformComposite_1FEAC.hlsl
dxc -T ps_6_6 -E PS -WX -O3 -Fo BinkMovie_1FEAD_ps.bin BinkMovie_1FEAD.hlsl
```

`python3 bench/hud.py core watch pic` shows the watch with every kind of marker (`PHC` names another `playerhudcomponents` to look at). `WIDE=2.3889 python3 bench/wide.py core inventory out.png` shows the inventory as on a 3440x1440 screen. `container` and `barter` are the other two menus, `star` in place of `core` takes StarUI Inventory's, and without `WIDE` the screen is 16:9. `WIDE=2.3889 python3 bench/many.py OUTDIR - missionmenu skillsmenu` does the same for the other menus. `bench/fresh.py` changes a movie so that Ruffle treats a replaced child as the game does. `favorites.py out.png folder` shows the favorites menu with icons of every sort. `pages.py` shows the laboratory, boards, terminals and slates, `workbench.py` the spacesuit workbench of StarUI Workbench, and `skillmenu.py` the menu of Skill Menu UI Overhaul with any clicks you list. For Fields of Expertise, `fields.py` first puts a class into the file that answers in place of the mod's plugin. `dialogue.py talk out.png` shows a conversation and `persuade` a persuasion, with a movie and the folder of its settings files if you name them. `subs.py` shows a subtitle; Ruffle refuses the class of Enhanced Subtitles until its two `AdjustPositioningAndSize` methods return the same type.

The bench also needs `playwright`, Google Chrome, [Ruffle](https://ruffle.rs) as `/work/ruffle/node_modules/@ruffle-rs/ruffle` and the game's `interface` folder as `/work/bench/van`. The installer test needs `lxml` and `pyfomod`. It answers the installer's questions about files the way Mod Organizer 2 does, with its `use_any_file` setting on and off.

## Credits

- Wood, brass, onyx and marble photos: [ambientCG](https://ambientcg.com) (CC0). Room light and leather grain, by Rob Tuytel: [Poly Haven](https://polyhaven.com) (CC0)
- Fire sound: "Fireplace" by ezwa, soundbible.com/1543 (public domain)
- Lettering: [Libre Franklin](https://github.com/googlefonts/Libre-Franklin) and Cinzel (SIL OFL 1.1)
- [Transit Report](https://github.com/JerKnuts/Transit-Report) by JerKnuts (GPL-3.0-or-later)
- [OSF Settings and OSF UI](https://github.com/ozooma10) by ozooma10 (GPL-3.0)
- Spacefaring Economy by rbt - S1NDERION (CC BY-SA 4.0)
- [Skill Menu UI Overhaul](https://www.nexusmods.com/starfield/mods/18393) by LX6R (patch made with permission)
- [Enhanced Subtitles](https://www.nexusmods.com/starfield/mods/1914) by Seb263. The patch contains nothing of it
- [Enhanced Dialogue Interface](https://www.nexusmods.com/starfield/mods/871) by Seb263. The installer contains nothing of it
- [Luma](https://github.com/EndlesslyFlowering/Starfield-Luma) by Ersh, Pumbo, Nukem, Lilium and ShortFuse, and [CommonLibSF](https://github.com/libxse/commonlibsf) (GPL-3.0 with exceptions). The plugin interface of [SFSE](https://github.com/ianpatt/sfse), by Ian Patterson (MIT)
- Tables of the Bink format: [FFmpeg](https://ffmpeg.org) (LGPL 2.1 or later)

Made with Claude (Anthropic) and ChatGPT/Codex (OpenAI).

## Licence

The code is under the [GNU GPL 3.0](LICENSE), with the [exceptions](licences/GPL%20exceptions.txt) for modding libraries. `fireside/tables.h` keeps FFmpeg's LGPL, and the fonts keep the SIL Open Font License (see `licences/`).

The artwork is not covered by it. Please ask before using it in another project.

Starfield, its interface files and its text belong to Bethesda Game Studios.
