# Hearthlight for Skill Menu UI Overhaul: build.sh SRCDIR OUTDIR   (SRCDIR holds the mod's skillsmenu.swf and skillsmenu_lrg.swf, version 1.5.0)
# The same for Fields of Expertise 0.4, which is built on that menu: give it the folder with that mod's two files.
# Run ../workspace.sh first. Needs a Flex SDK (npm flex-sdk) and playerglobal.swc 11.1 (npm playerglobal), see FLEX and PLAYERGLOBAL in pieces.py.
set -e
SRC=$1; O=$2; H=$(cd "$(dirname "$0")" && pwd); T=/work/tmp/skillmenu; F="skillsmenu.swf skillsmenu_lrg.swf"
cd /work/core; rm -rf live/Interface/* new/Interface/* $T; mkdir -p live/Interface new/Interface $T/m $T/d $T/s $O
# 1. the general steps of menus/build.sh: page frame, star map, letters, key hints
python3 - "$SRC" $F <<'P'
import sys;sys.path.insert(0,'/work/core/s1')
import stage1 as S,stage2 as T;from pathlib import Path
S.V=Path(sys.argv[1])
for f in sys.argv[2:]:(S.OUT/f).write_bytes(T.build(f))
P
(cd hl && python3 all3.py $F)
cp live/Interface/* $T/m/; [ -z "$(ls new/Interface)" ] || cp new/Interface/* $T/m/
python3 safe.py $T/m $T/s; [ -z "$(ls $T/s)" ] || cp $T/s/* $T/m/
python3 resize.py $T/m $T/d core
python3 touch.py $T/d; python3 room.py $T/d; python3 dress.py $T/d; python3 clear.py $T/d
rm -f $T/s/*; python3 safe.py $T/d $T/s; [ -z "$(ls $T/s)" ] || cp $T/s/* $T/d/
python3 lighter.py $T/d
# 2. the panels, rows and gauges that the mod draws by script
for f in $F; do python3 "$H/script.py" $T/d/$f $T/$f; python3 "$H/pieces.py" $T/$f "$O/$f"; done
for f in $F; do python3 plates.py "$O/$f"; done              # the gold under the chosen skill, in place of the square tile
# 3. a name of its own for every script block, and checks
python3 blocknames.py "$O"
python3 steady.py "$SRC" "$O" all; python3 drawcheck.py "$O"
