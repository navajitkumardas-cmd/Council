#!/usr/bin/env bash
# Phase 0 for drawn-anime-shot: can this machine render Grease Pencil headless?
# Does NOT install anything. If libEGL is missing, ask the user before installing:
#   apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgles2
set -u
out=${1:-env_report.txt}
{
  echo "date: $(date -u)"
  python3 -c "import bpy; print('bpy', bpy.app.version_string)" 2>&1 | tail -1
  command -v ffmpeg >/dev/null && echo "ffmpeg: ok" || echo "ffmpeg: MISSING"
  ldconfig -p | grep -q libEGL.so.1 && echo "libEGL: ok" || echo "libEGL: MISSING (ask before installing)"
  python3 - <<'EOF' 2>&1 | tail -1
import bpy, tempfile, os
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 64, 36
d = bpy.data.grease_pencils.new("t"); l = d.layers.new("l"); fr = l.frames.new(1)
o = bpy.data.objects.new("t", d); sc.collection.objects.link(o)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c
p = os.path.join(tempfile.mkdtemp(), "t.png"); sc.render.filepath = p
bpy.ops.render.render(write_still=True)
print("gp render:", "ok" if os.path.exists(p) else "FAILED")
EOF
} | tee "$out"
