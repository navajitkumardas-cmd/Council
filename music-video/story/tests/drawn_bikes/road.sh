#!/bin/bash
# the coast road rushing past, 96 pictures at 24 a second (night_ocean/shot.js, 22 m/s). LITE = local copy of the 3D Animator Lite skill
cd "$(dirname "$0")"; export CHROME_PATH=${CHROME_PATH:-$(ls -d /opt/pw-browsers/chromium-*/*/chrome | head -1)}
for k in 0 1 2; do T=$(${PY:-python3} -c "print(','.join(f'{i/24:.4f}' for i in range($k*32, $k*32+32)))"); node $LITE/render.mjs --stills=$T --n=4 --size=1280x720 --out=$PWD/out/r$k ../night_ocean > out/r$k.log 2>&1 & done; wait
mkdir -p out/road; i=0; for f in out/r0/still*.png out/r1/still*.png out/r2/still*.png; do mv $f out/road/$(printf %03d $i).png; i=$((i+1)); done; echo done $i
