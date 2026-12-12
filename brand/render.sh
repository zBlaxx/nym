#!/bin/sh
# render.sh <svg> <png> <w> <h>  (fond transparent)
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --hide-scrollbars \
  --default-background-color=00000000 --screenshot="$(cygpath -aw "$2")" --window-size="$3,$4" \
  "file:///$(cygpath -am "$1")" >/dev/null 2>&1
