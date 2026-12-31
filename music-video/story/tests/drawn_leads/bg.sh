#!/bin/bash
# moving night sea behind the drawn leads: 48 pictures on twos. LITE = local copy of the 3D Animator Lite skill
cd "$(dirname "$0")"; export CHROME_PATH=${CHROME_PATH:-$(ls -d /opt/pw-browsers/chromium-*/*/chrome | head -1)}
for k in 0 1 2; do T=$(${PY:-python3} -c "print(','.join(f'{i/12:.4f}' for i in range($k*16, $k*16+16)))"); node $LITE/render.mjs --stills=$T --n=4 --size=1280x720 --q="v=0&x0=23&mx=0.0&my=0.135&mr=62&fov=26&pitch=0.03" --out=$PWD/out/bg$k ../night_ocean > out/bg$k.log 2>&1 & done; wait
mkdir -p out/bg; i=0; for f in out/bg0/still*.png out/bg1/still*.png out/bg2/still*.png; do mv $f out/bg/$(printf %03d $i).png; i=$((i+1)); done; echo $i
