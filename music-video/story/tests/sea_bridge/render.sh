#!/bin/bash
# LITE = local copy of the 3D Animator Lite skill (github.com/codesiddhant/3d-animator-lite). 8 s at 24 fps, three browsers at once.
cd "$(dirname "$0")"; export CHROME_PATH=${CHROME_PATH:-$(ls -d /opt/pw-browsers/chromium-*/*/chrome | head -1)}; rm -rf out/p?
for k in 0 1 2; do T=$(python3 -c "print(','.join(f'{i/24:.4f}' for i in range($k*64, $k*64+64)))"); node $LITE/render.mjs --stills=$T --n=6 --size=1024x576 --out=out/p$k . > out/p$k.log 2>&1 & done; wait
python3 - <<'P'
import glob, os
F = sorted(sum((glob.glob(f'out/p{k}/still_*.png') for k in range(3)), []), key=lambda p: float(p[-9:-4])); print(len(F)); os.makedirs('out/f', exist_ok=True)
for i, p in enumerate(F): os.replace(p, f'out/f/{i:04d}.png')
P
ffmpeg -v error -y -framerate 24 -i out/f/%04d.png -vf "scale=1280:-2:flags=lanczos,format=yuv420p" -crf 15 out/sea_bridge.mp4
