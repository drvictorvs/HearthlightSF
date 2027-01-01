# Hearthlight for Enhanced Dialogue Interface 2.0.1: build.sh SRCDIR OUTDIR   (SRCDIR holds the mod's dialoguemenu.swf and dialoguemenu_lrg.swf)
# The two movies are the mod's own in a new look. Its author asks to be asked before changed files are shared: keep them to yourself. settings.py makes the part that is free to share.
# Run ../workspace.sh first. Needs a Flex SDK and playerglobal.swc 11.1, like the patch for Skill Menu UI Overhaul.
set -e
SRC=$1; O=$2; H=$(cd "$(dirname "$0")" && pwd); T=/work/tmp/dialogue; F="dialoguemenu.swf dialoguemenu_lrg.swf"
cd /work/core; rm -rf live/Interface/* new/Interface/* $T; mkdir -p live/Interface new/Interface $T/m $T/d $T/s $O
# 1. the general steps of menus/build.sh: persuasion, key hints, letters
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
# 2. the lines, which the mod draws by script, and its settings
for f in $F; do python3 "$H/rows.py" $T/d/$f "$O/$f"; done
python3 "$H/settings.py" "$O"
# 3. checks
python3 steady.py "$SRC" "$O" all; python3 drawcheck.py "$O"
