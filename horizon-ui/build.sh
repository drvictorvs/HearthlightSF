# Hearthlight for Horizon UI 0.44.4 and Horizon Ship Builder 0.2.0.0: build.sh SRCDIR OUTDIR   (SRCDIR holds the menus of both mods in one folder)
# The menus are the mods' own in a new look, made with moragar's permission. They are not in this repository.
# Run ../workspace.sh first. Needs a Flex SDK and playerglobal.swc 11.1, like the patch for Skill Menu UI Overhaul.
# settings.py makes the two settings files that go with them.
# OUTDIR gets "wood" (painted cards) and "plain" (flat cards with a brass rim, for the minimalistic HUD: the HUD and the messages only).
set -e
SRC=$1; O=$2; H=$(cd "$(dirname "$0")" && pwd); T=/work/tmp/horizon/build; F=$(cd "$SRC" && ls *.gfx *.swf)
cd /work/core; rm -rf live/Interface/* new/Interface/* $T; mkdir -p live/Interface new/Interface $T/m $T/d $T/s "$O/wood" "$O/plain"
# 1. the game's own parts in these menus: the general steps of menus/build.sh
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
# 2. what Horizon draws by script
for f in $F; do case $f in
  hudmenu*) python3 "$H/hudmenu.py" $T/d/$f "$O/wood/$f"; python3 "$H/hudmenu.py" $T/d/$f "$O/plain/$f" plain;;
  hudmessagesmenu*) python3 "$H/cards.py" $T/d/$f "$O/wood/$f"; python3 "$H/cards.py" $T/d/$f "$O/plain/$f" plain;;
  spaceshipeditormenu*) python3 "$H/shipbuilder.py" $T/d/$f "$O/wood/$f";;
  *) python3 "$H/cards.py" $T/d/$f "$O/wood/$f";;
esac; done
# 3. a name of its own for every script block, and checks
python3 blocknames.py "$O/wood" "$O/plain"
for d in wood plain; do python3 "$H/balance.py" "$O/$d"/*; done          # no method may leave the stack uneven
python3 steady.py "$SRC" "$O/wood" all; python3 drawcheck.py "$O/wood"; python3 drawcheck.py "$O/plain"
