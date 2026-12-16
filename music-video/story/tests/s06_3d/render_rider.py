"""S06 "3D drawn as 2D" test, stage 1: render the 3D rider on the 3D superbike as
flat anime cels (toon shading + ink outlines, transparent background), one
render per DRAWING. 72 frames on twos = 36 drawings. The rider acts: tuck,
bumps, a glance toward the sea, back down, a throttle twist.

Reads the asset library read-only. Point ASSETS at the newest asset code
(default: the repo's music-video/assets):
    ASSETS=/path/to/music-video/assets python3 story/tests/s06_3d/render_rider.py [first last]
Output: story/tests/s06_3d/cels/d0000.png ... + wheels.json (projected axles)
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.environ.get("ASSETS", os.path.abspath(os.path.join(HERE, "..", "..", "..", "assets")))
sys.path.insert(0, ASSETS)
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from lib3d import toon as T, characters as Ch, bikes as Bk  # noqa: E402

RES = (1600, 900)
NDRAW = 36          # 72 frames at 24 fps, on twos
DPS = 12            # drawings per second
OUT = os.path.join(HERE, "cels")
D = math.radians


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def act(t):
    """The performance, as offsets to the ride_sport pose, at time t (s)."""
    glance = ease((t - 0.9) / 0.25) * (1 - ease((t - 1.75) / 0.3))   # look toward the sea, then back
    situp = ease((t - 0.85) / 0.3) * (1 - ease((t - 1.8) / 0.35))    # rises a little while he looks
    tuck = ease((t - 2.1) / 0.3)                                       # drops low again, twists the throttle
    bump = math.exp(-((t % 1.3) * 9))
    weave = math.sin(t * 2.6)
    return dict(lean=-9 * situp + 5 * tuck - 3 * bump, hpitch=10 * situp - 6 * tuck + 4 * bump,
                hyaw=-28 * glance, twist=3 * weave - 6 * glance, wrist=12 * tuck, wind=0.55 + 0.35 * abs(math.sin(t * 9.0)),
                roll=1.6 * weave)


def pose_at(t):
    P = copy.deepcopy(Ch.POSES["ride_sport"])
    a = act(t)
    P["lean"] += a["lean"]
    P["hpitch"] += a["hpitch"]
    P["hyaw"] += a["hyaw"]
    P["twist"] += a["twist"]
    P["r"]["wf"] = P["r"].get("wf", 0) + a["wrist"]  # wrist flex (hero rig); "hb" is hip abduction
    return P, a


def main():
    first, last = 0, NDRAW - 1
    if len(sys.argv) > 1 and "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
    else:
        args = sys.argv[1:]
    if len(args) >= 2:
        first, last = int(args[0]), int(args[1])
    os.makedirs(OUT, exist_ok=True)
    T.new_scene(RES, samples=10)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("neon_night")
    bike, mo = Bk.superbike("superbike", sticker_level=None)
    bike.rotation_euler = (0, 0, D(90))  # nose to screen-right
    T.outline_all(0.005)
    cam = T.camera((0.0, 0, 0.82), yaw=0, pitch=2, dist=40, lens=50, ortho=3.1)
    keep = set(o.name for o in bpy.context.scene.objects)  # bike, lights, camera: everything but the rider
    sc = bpy.context.scene
    axles = {}
    for k in range(first, last + 1):
        t = k / DPS
        P, a = pose_at(t)
        bike.rotation_euler = (D(a["roll"]), 0, D(90))
        J = Ch.skeleton("him", P)
        root, _ = Ch.build("him", "him_race", P, name=f"rider{k}", ground=False, helmet="full", wind=a["wind"])
        root.location = mo["seat"] + Vector((0, 0, 0.06)) - J["pelvis"]
        root.parent = bike
        new = [o for o in sc.objects if o.name not in keep]
        for o in new:
            if o.type == 'MESH' and "outline" not in o.modifiers:
                T.outline(o, 0.005 * o.get("ow", 1.0))
        bpy.context.view_layer.update()
        if k == first:
            for nm, y in (("rear", 0.71), ("front", -0.71)):
                p = bike.matrix_world @ Vector((0, y, 0.31))
                edge = bike.matrix_world @ Vector((0, y, 0.0))
                c = world_to_camera_view(sc, cam, p)
                e = world_to_camera_view(sc, cam, edge)
                axles[nm] = [c.x * RES[0], (1 - c.y) * RES[1], abs(c.y - e.y) * RES[1]]
        T.render(os.path.join(OUT, f"d{k:04d}.png"))
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        print("drawing", k, flush=True)
    if axles:
        json.dump(dict(axles=axles, res=RES), open(os.path.join(OUT, "wheels.json"), "w"))


if __name__ == "__main__":
    main()
