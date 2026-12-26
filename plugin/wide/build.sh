#!/bin/sh
# HearthlightWide.dll with MinGW-w64 (Debian and Ubuntu: g++-mingw-w64-x86-64), and its test under Wine if there is one.
set -e
cd "$(dirname "$0")"; O=${1:-out}; mkdir -p "$O"
CXX="x86_64-w64-mingw32-g++ -std=c++20 -O2 -Wall -Wextra -static -s"
$CXX -shared -Wl,--dynamicbase,--nxcompat,--high-entropy-va,--no-insert-timestamp HearthlightWide.cpp -o "$O/HearthlightWide.dll" -lshell32 -lole32 -luuid -luser32
$CXX test.cpp -o "$O/test.exe" -luser32
if command -v wine >/dev/null; then cd "$O" && env -i HOME="$HOME" PATH="$PATH" DISPLAY="$DISPLAY" WINEDEBUG=-all wine test.exe HearthlightWide.dll; fi
