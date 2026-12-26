#!/bin/bash
# ./run.sh <res> <muestras> [nobuild]   construye, hornea, exporta y empaqueta
set -e; cd "$(dirname "$0")"; B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup"
[ "$3" = nobuild ] || $B -P blender/build.py 2>&1 | grep -E "rror|line " || true
rm -f bake/*.npy   # salida regenerable de este script
for s in day dusk night; do for try in 1 2 3; do
  $B -P blender/bake.py -- $s $1 $2 > bake/$s.log 2>&1 || echo "intento $try de $s: codigo $?"
  [ -f bake/${s}_PS.npy ] && break; tail -3 bake/$s.log; done
  [ -f bake/${s}_PS.npy ] || { echo "FALLO $s"; exit 1; }; grep -c BAKED bake/$s.log; done
.venv/bin/python blender/post.py & ($B -P blender/export.py 2>&1 | grep -E "EXPORT|rror"; cd tools && node pack.mjs) & wait
.venv/bin/python -c "import json;json.dump(json.load(open('blender/scene.json'))['col'],open('web/col.json','w'),separators=(',',':'))"
du -ch web/* | tail -1
