#!/bin/bash
# the in-between pictures of the sea, so it moves at 24 a second: out/bg24/000..095
cd "$(dirname "$0")"; export CHROME_PATH=${CHROME_PATH:-$(ls -d /opt/pw-browsers/chromium-*/*/chrome | head -1)}
for k in 0 1 2; do T=$(${PY:-python3} -c "print(','.join(f'{i/12+1/24:.4f}' for i in range($k*16, $k*16+16)))"); node $LITE/render.mjs --stills=$T --n=4 --size=1280x720 --q="v=0&x0=23&mx=0.0&my=0.135&mr=62&fov=26&pitch=0.03" --out=$PWD/out/bh$k ../night_ocean > out/bh$k.log 2>&1 & done; wait
mkdir -p out/bg24; i=0; for f in out/bh0/still*.png out/bh1/still*.png out/bh2/still*.png; do cp out/bg/$(printf %03d $i).png out/bg24/$(printf %03d $((2*i))).png; mv $f out/bg24/$(printf %03d $((2*i+1))).png; i=$((i+1)); done; echo $i
