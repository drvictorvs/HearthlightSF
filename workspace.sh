#!/bin/sh
# The scripts expect everything under /work. This copies them there. Run it again after changing a script.
set -e
R=$(cd "$(dirname "$0")" && pwd)
mkdir -p /work/core/live/Interface /work/core/new/Interface /work/core/pkg/Interface /work/bench /work/fireside /work/tmp \
         /work/hl/live/Interface /work/hl/new/Interface /work/pub/m/Interface /work/ruffle/ls /work/fireside/tiles /work/fireside/fire/full /work/fireside/out
for d in /work/core/hl/tex /work/art/src /work/input /work/output; do [ -e "$d" ] || mkdir -p "$d"; done
cp -r --remove-destination "$R/menus/." "$R/installer/." /work/core/
cp -r --remove-destination "$R/art/." /work/art/
cp -r --remove-destination "$R/bench/." /work/bench/
cp -r --remove-destination "$R/fireside/." /work/fireside/
link() { [ -e "$2" ] || ln -s "$1" "$2"; }
link /work/core/live /work/core/hl/live
link /work/core/new /work/core/hl/new
link /work/art /work/core/hl/forge
link /work/art /work/hl/forge
link /work/core/hl/tex /work/hl/tex
# menus taken from other installed mods are worked on in a folder of their own, with the same scripts
for f in "$R"/menus/hl/*.py; do sed 's#/work/core/hl#/work/hl#g' "$f" > "/work/hl/$(basename "$f")"; done
python3 /work/core/s1/packart.py
echo "ready: /work"
