#!/bin/bash
# ./look.sh <salida.jpg> <col> <WxH> vistas...  (dos navegadores en paralelo)
cd "$(dirname "$0")"; o=$1;c=$2;z=$3;shift 3;n=$(( ($#+1)/2 )); (cd tools; node shot.mjs ../blender/shots $z "${@:1:$n}" & [ $# -gt 1 ] && node shot.mjs ../blender/shots $z "${@:$((n+1))}" & wait)
f=();for v in "$@";do f+=("blender/shots/${v/:/_}.png");done; .venv/bin/python blender/grid.py $o $c "${f[@]}"
.venv/bin/python -c "from PIL import Image;i=Image.open('$o');i.thumbnail((1950,1950));i.save('$o')"
