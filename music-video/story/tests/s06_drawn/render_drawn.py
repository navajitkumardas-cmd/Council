"""S06 drawn test (skill: drawn-anime-shot). Every drawing = the 3D rider + bike posed for
that drawing, coloured flat (toon, NO 3D outlines) and INKED by Grease Pencil Line Art,
with its own boil seed from the timesheet (lines wobble differently on every drawing).

    ASSETS=/path/to/music-video/assets python3 render_drawn.py [first last]
Output: drawings/dNNNN.png (+ wheels.json); the smear drawing is made by make_smear.py.
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "drawn-anime-shot", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "s06_3d"))
import render_rider as RR  # noqa: E402  (performance: act(), pose_at(); also sets up ASSETS on sys.path)
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from lib3d import toon as T, characters as Ch, bikes as Bk  # noqa: E402
import gp_ink  # noqa: E402

OUT = os.path.join(HERE, "drawings")
DPS = 12


def main():
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, "timesheet.csv"))) if r["kind"] != "smear"]
    args = sys.argv[1:]
    first, last = (int(args[0]), int(args[1])) if len(args) >= 2 else (0, len(rows) - 1)
    os.makedirs(OUT, exist_ok=True)
    T.new_scene(RR.RES, samples=10)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("neon_night")
    bike, mo = Bk.superbike("superbike", sticker_level=None)
    bike.rotation_euler = (0, 0, math.radians(90))
    cam = T.camera((0.0, 0, 0.82), yaw=0, pitch=2, dist=40, lens=50, ortho=3.1)
    ink = gp_ink.ink_lineart(cam, color=(0.06, 0.04, 0.09), radius=0.010)
    keep = set(o.name for o in bpy.context.scene.objects)
    sc = bpy.context.scene
    axles = {}
    for k in range(first, last + 1):
        r = rows[k]
        t = (int(r["start_frame"]) - 1) / 24.0
        P, a = RR.pose_at(t)
        bike.rotation_euler = (math.radians(a["roll"]), 0, math.radians(90))
        J = Ch.skeleton("him", P)
        root, _ = Ch.build("him", "him_race", P, name=f"rider{k}", ground=False, helmet="full", wind=a["wind"])
        root.location = mo["seat"] + Vector((0, 0, 0.06)) - J["pelvis"]
        root.parent = bike
        new = [o for o in sc.objects if o.name not in keep]
        gp_ink.set_boil(ink, int(r["boil_seed"]))  # a new wobble for every drawing
        bpy.context.view_layer.update()
        if k == first:
            for nm, y in (("rear", 0.71), ("front", -0.71)):
                c = world_to_camera_view(sc, cam, bike.matrix_world @ Vector((0, y, 0.31)))
                e = world_to_camera_view(sc, cam, bike.matrix_world @ Vector((0, y, 0.0)))
                axles[nm] = [c.x * RR.RES[0], (1 - c.y) * RR.RES[1], abs(c.y - e.y) * RR.RES[1]]
        T.render(os.path.join(OUT, f"{r['drawing_id']}.png"))
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        print("drawing", r["drawing_id"], flush=True)
    if axles:
        json.dump(dict(axles=axles, res=RR.RES), open(os.path.join(OUT, "wheels.json"), "w"))


if __name__ == "__main__":
    main()
