#!/bin/bash
# LITE = path to a local copy of the 3D Animator Lite skill (github.com/codesiddhant/3d-animator-lite), ASSETS = environments assets
cd "$(dirname "$0")"; export CHROME_PATH=${CHROME_PATH:-$(ls -d /opt/pw-browsers/chromium-*/*/chrome | head -1)}
T=$(python3 -c "print(','.join(f'{i/12:.4f}' for i in range(60)))")
node $LITE/render.mjs --stills=$T --n=6 --size=1280x720 . > out/bg.log 2>&1 &
python3 rider.py out/rt 0 60 1280 > out/r.log 2>&1 &
wait; (python3 comp.py 0 30 & python3 comp.py 30 60 & wait)
ffmpeg -v error -y -framerate 12 -i out/c_%03d.png -vf "fps=24,format=yuv420p" -crf 16 out/s06_night_ocean.mp4
