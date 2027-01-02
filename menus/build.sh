#!/bin/sh
# From the game's own menus to finished ones: build.sh [file ...]. Without names it does every menu in the list of s1/stage1.py.
# Run ../workspace.sh first and put the inputs named in README.md in place. The result is in /work/core/done,
# the mission log and crew list with lower rows in /work/core/compact, and the dark pages in /work/core/dark.
set -e
cd /work/core
rm -rf /work/core/live/Interface/* /work/core/new/Interface/* /work/core/merged /work/core/done /work/core/safe /work/core/low /work/core/compact /work/core/dark /work/core/flat
mkdir -p merged done dark
GAME='/work/input/mods/Vanilla Interface/interface'
python3 s1/stage2.py "$@"                                   # colours, lettering, buttons
(cd hl && python3 all3.py "$@")                             # panels, gauges, letters, icons
cp live/Interface/* merged/
[ -z "$(ls new/Interface)" ] || cp new/Interface/* merged/
if [ -f merged/loadingmenu.swf ]; then (cd hl && python3 loadcore.py ../merged/loadingmenu.swf ../merged/loadingmenu.new) && mv merged/loadingmenu.new merged/loadingmenu.swf; fi
python3 safe.py merged safe; [ -z "$(ls safe)" ] || cp safe/* merged/   # a tint on every picture: the game can't draw them without
python3 resize.py merged done core                          # every panel picture at the size it is drawn at
python3 touch.py done                                       # ship menu strips, key caps, rated headers
if [ -f done/loadingmenu.swf ] && [ -f done/fadermenu.swf ]; then python3 corebadge.py done; fi
if [ -f done/mainmenu.swf ]; then python3 nologo.py done; fi
python3 rack.py done core                                   # open container panel, item card
if [ -f done/shipcrewmenu.swf ]; then python3 crewlook.py done; fi        # skill labels, column heads
python3 room.py done                                        # texts a finer rim can't free, the watch's pages
for x in missionmenu missionmenu_lrg missionboard missionboard_lrg; do [ ! -f done/$x.swf ] || python3 undye.py done/$x.swf; done     # also on Compact Mission Menu's
for f in researchmenu missionboard genesisterminalmenu genesisterminalkiosk_assetlibrary terminalassetlibrary dataslatemenu chargenmenu; do for x in '' _lrg; do [ ! -f done/$f$x.swf ] || cp done/$f$x.swf dark/; done; done
python3 dress.py done                                       # the flat blocks that are left become materials
python3 clear.py done                                       # finer rims where letters come too close
rm -f safe/*; python3 safe.py done safe; [ -z "$(ls safe)" ] || cp safe/* done/          # again, for the new pictures
python3 lighter.py done                                     # large grainy pictures lose their last bit
python3 steady.py "$GAME" done                              # every place keeps its one child, as in the game's own file
for x in '' _lrg; do                                        # the gold under the chosen skill, the badges' grey name plate; the game's file with the subtitles of Enhanced Subtitles
  [ ! -f done/skillsmenu$x.swf ] || { python3 badge.py done/skillsmenu$x.swf; python3 plates.py done/skillsmenu$x.swf; }
done
if [ -f done/hudmessagesmenu.gfx ] && [ -f done/hudmessagesmenu_lrg.gfx ]; then mkdir -p subtitles; python3 subtitles.py done subtitles; fi
if [ -n "$(ls dark)" ]; then                                # the same menus on dark leather
  python3 night.py dark; python3 clear.py dark; python3 night.py --ink dark
  python3 iconsin.py dark; rm -f dark/hearthlight_researchicons.swf       # the research laboratory's icons; the file they come from is the same as in done
  rm -f safe/*; python3 safe.py dark safe; [ -z "$(ls safe)" ] || cp safe/* dark/
  python3 lighter.py dark; python3 steady.py "$GAME" dark; python3 drawcheck.py dark
fi
if [ $# = 0 ]; then (cd font && python3 run.py); cp new/Interface/fonts_en.* done/; fi       # Libre Franklin
for x in '' _lrg; do f=done/playerhudcomponents$x.gfx; [ ! -f $f ] || (cd hl && python3 markers3.py ../$f ../$f); done      # compass markers, warnings, grenade and mine (art/markers.py)
if [ -f done/favoritesmenu.swf ] || [ -f done/researchmenu.swf ] || [ -f done/playerhudcomponents.gfx ]; then       # the icons that were flat (icons.py), after the markers
  python3 iconsin.py done; rm -f safe/*; python3 safe.py done safe; [ -z "$(ls safe)" ] || cp safe/* done/; python3 steady.py "$GAME" done
fi
for x in '' _lrg; do f=done/playerhudcomponents$x.gfx; [ ! -f $f ] || python3 weaponicon.py $f; done       # the weapon on the health panel, coloured like the ammunition's numbers
python3 conditions.py done; python3 cardicons.py done; rm -f safe/*; python3 safe.py done safe; [ -z "$(ls safe)" ] || cp safe/* done/; python3 steady.py "$GAME" done       # afflictions, treatments and hazards as cut stones, like the HUD's; stars, mods, damage and resistances on the item card and elsewhere
W=; for m in inventorymenu containermenu bartermenu; do for x in '' _lrg; do [ ! -f done/$m$x.swf ] || W="$W $m$x.swf"; done; done
if [ -n "$W" ]; then python3 wide.py done $W; fi             # inventory, containers and trade on screens wider than 16:9 (needs the Flex SDK, see README.md)
if [ -n "$W" ]; then python3 sorticons.py done; rm -f safe/*; python3 safe.py done safe; [ -z "$(ls safe)" ] || cp safe/* done/; python3 steady.py "$GAME" done; fi       # the categories' signs; needs the Flex SDK too
if [ $# = 0 ]; then python3 flatsorts.py "$GAME" done flat; fi     # the same three with the flat signs, for the installer; for StarUI Inventory: flatsorts.py ITS_INTERFACE_FOLDER DONE OUT
if [ -f done/inventorymenu.swf ]; then python3 widepage.py done/inventorymenu.swf done; fi      # and the frame they load there
for f in invitemcard fanfaremenu; do for x in .swf .gfx _lrg.swf _lrg.gfx; do [ ! -f done/$f$x ] || python3 cardpanel.py done/$f$x; done; done      # the item card's lower panel at every height (needs the Flex SDK too); last, so nothing takes its frames apart
W=; for f in done/*.swf; do m=$(basename $f .swf); case ${m%_lrg} in datamenu|statusmenu|skillsmenu|missionmenu|shipcrewmenu|researchmenu|pausebackgroundassets|workshopbuildermenu|*craftingmenu) W="$W $m.swf";; esac; done
if [ -n "$W" ]; then python3 widemenus.py done $W; fi        # the other menus: contents in the middle, a wide page around them
if [ $# = 0 ]; then python3 widepage.py others done done; python3 widemenus.py dark researchmenu.swf researchmenu_lrg.swf; python3 widepage.py others dark dark done research; fi       # and their wide pages
for d in done dark; do W=; for x in '' _lrg; do [ ! -f $d/chargenmenu$x.swf ] || W="$W chargenmenu$x.swf"; done; [ -z "$W" ] || python3 widecreator.py $d $W; done      # the character creator: its page goes on beyond the stage
if [ -f done/spaceshipinfomenu.swf ]; then python3 shipmenu.py done; fi       # the ship menu's signs, and its power as bars of gold
if [ $# = 0 ]; then python3 skillicons.py done; python3 skillicons.py /work/core/skilltextures textures; fi       # skills and quest emblems (art/skills.py); the folder Textures goes beside Interface
if [ $# = 0 ]; then python3 coins.py /work/core/coins; fi     # the same emblems for the Transit Report patch
python3 blocknames.py done dark                             # every script block needs a name of its own, or the game skips it
python3 drawcheck.py done                                   # "could crash" has to be 0
if [ -f merged/missionmenu_lrg.swf ] && [ -f merged/shipcrewmenu_lrg.swf ]; then            # the lists with lower rows, in /work/core/compact
  python3 compact.py merged low; python3 resize.py low compact core; python3 crewlook.py compact; python3 room.py compact; python3 dress.py compact; python3 clear.py compact
  rm -f safe/*; python3 safe.py compact safe; [ -z "$(ls safe)" ] || cp safe/* compact/
  python3 lighter.py compact; python3 steady.py "$GAME" compact; python3 widemenus.py compact missionmenu.swf missionmenu_lrg.swf shipcrewmenu.swf shipcrewmenu_lrg.swf; python3 blocknames.py compact
  python3 drawcheck.py compact
fi
