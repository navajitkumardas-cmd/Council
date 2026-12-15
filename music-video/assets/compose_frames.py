"""Test frames: 3D cel-shaded characters composited into the painted 2D plates.
Proves the look: 3D characters moving in a 2D world."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402
from lib3d import toon as T, characters as Ch, bikes as Bk  # noqa: E402
from lib2d import locations as L  # noqa: E402

OUT = os.path.join(HERE, "build", "frames")
os.makedirs(OUT, exist_ok=True)
D = math.radians


def catcher(size=40):
    p = T.prim("plane", "shadow_catcher", None, scale=(size, size, 1))
    p.is_shadow_catcher = True
    p["no_outline"] = True
    return p


def rider_on(bike, kind, outfit, helmet, wind=0.8):
    r, mo = Bk.BIKES[bike]()
    J = Ch.skeleton(kind, mo["pose"])
    root, _ = Ch.build(kind, outfit, mo["pose"], name="rider", ground=False, helmet=helmet, wind=wind)
    root.location = mo["seat"] + Vector((0, 0, 0.06)) - J["pelvis"]
    root.parent = r
    return r


def plate(name):
    p = os.path.join(HERE, "build", "locations", name)
    fl = None
    for f in sorted(os.listdir(p)):
        if f.endswith(".png"):
            im = Image.open(os.path.join(p, f)).convert("RGBA")
            fl = im if fl is None else Image.alpha_composite(fl, im)
    return fl


def comp(bg, fg_path, name, fin, speed=0, fg_layers=None):
    fg = Image.open(fg_path).convert("RGBA")
    if speed:  # motion smear on the background (step-printed feel)
        bgs = bg.filter(ImageFilter.BoxBlur(1))
        smear = bg.transform(bg.size, Image.AFFINE, (1, 0, speed, 0, 1, 0))
        bg = Image.blend(bgs, smear, 0.45)
    out = Image.alpha_composite(bg, fg)
    if fg_layers:
        for lay in fg_layers:
            out = Image.alpha_composite(out, lay)
    L.film(out, **fin).save(os.path.join(OUT, name + ".jpg"), quality=90)


def frame_causeway():
    T.new_scene((1920, 1080), samples=16)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("neon_night")
    b = rider_on("superbike", "him", "him_race", "full")
    b.rotation_euler = (0, 0, D(90))
    b.location = (0.2, 0, 0)
    catcher()
    T.outline_all(0.005)
    T.camera((0, 0, 1.0), yaw=0, pitch=3, dist=40, lens=50, ortho=5.6)
    T.render(os.path.join(OUT, "_fg_causeway.png"))
    bg = plate("causeway_night")
    # speed lines
    sl = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sl)
    import random
    rnd = random.Random(1)
    for _ in range(60):
        y = rnd.uniform(200, 1050)
        x = rnd.uniform(-200, 1920)
        d.line([(x, y), (x + rnd.uniform(120, 420), y)], fill=(180, 240, 255, rnd.randint(30, 90)), width=rnd.choice([1, 2, 3]))
    comp(bg, os.path.join(OUT, "_fg_causeway.png"), "frame_01_causeway_glimpse", dict(grain=0.07, halation=0.55), speed=40, fg_layers=[sl])


def frame_dusk():
    T.new_scene((1920, 1080), samples=16)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("dusk")
    bk, _ = Bk.BIKES["bobber"]()
    bk.rotation_euler = (0, 0, D(118))
    bk.location = (0.9, 0.4, 0)
    her, _ = Ch.build("her", "her_street", "arms_crossed", name="her", helmet="full", heading=-12, wind=0.5)
    her.location = (-0.55, -0.3, 0)
    catcher()
    T.outline_all(0.005)
    T.camera((0.2, 0, 0.95), yaw=8, pitch=4, dist=40, lens=50, ortho=4.6)
    T.render(os.path.join(OUT, "_fg_dusk.png"))
    comp(plate("city_dusk"), os.path.join(OUT, "_fg_dusk.png"), "frame_02_her_at_dusk", dict(grain=0.05, halation=0.4))


def frame_moth():
    T.new_scene((1920, 1080), samples=16)
    Ch.reset_cache()
    T.lights("red_room")
    for i, (x, y, hd, s) in enumerate([(-1.6, 1.8, 150, 0.9), (1.9, 2.4, 160, 0.85), (-0.2, 0, 165, 1.0)]):
        m, _ = Ch.build("moth", "moth", "zombie", name=f"moth{i}", heading=hd)
        m.location = (x, y, 0)
    catcher()
    T.outline_all(0.005)
    T.camera((0, 0, 1.1), yaw=0, pitch=5, dist=40, lens=50, ortho=7.4)
    T.render(os.path.join(OUT, "_fg_moth.png"))
    comp(plate("moth_lot"), os.path.join(OUT, "_fg_moth.png"), "frame_03_moth_man", dict(grain=0.09, halation=0.7))


def frame_freeway():
    T.new_scene((1920, 1080), samples=16)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("dawn")
    b = rider_on("cruiser", "him", "him_worn", "open", wind=0.3)
    b.rotation_euler = (0, 0, D(180))  # riding away from camera, toward the sun
    b.location = (0, 0, 0)
    catcher()
    T.outline_all(0.005)
    T.camera((0, 0, 1.0), yaw=0, pitch=6, dist=40, lens=50, ortho=5.2)
    T.render(os.path.join(OUT, "_fg_freeway.png"))
    comp(plate("freeway_dawn"), os.path.join(OUT, "_fg_freeway.png"), "frame_04_freeway_dawn", dict(grain=0.04, halation=0.3, vignette=0.2))


def frame_neon():
    """v2: him on the superbike (her sticker on the tank) in the neon street."""
    T.new_scene((1920, 1080), samples=16)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("neon_night")
    r, mo = Bk.superbike("superbike", sticker_level=0)
    J = Ch.skeleton("him", mo["pose"])
    root, _ = Ch.build("him", "him_race", mo["pose"], name="rider", ground=False, helmet="full", wind=0.6)
    root.location = mo["seat"] + Vector((0, 0, 0.06)) - J["pelvis"]
    root.parent = r
    r.rotation_euler = (0, 0, D(62))
    catcher()
    T.outline_all(0.005)
    T.camera((0.0, 0, 1.55), yaw=0, pitch=5, dist=40, lens=50, ortho=4.4)
    T.render(os.path.join(OUT, "_fg_neon.png"))
    comp(plate("neon_street"), os.path.join(OUT, "_fg_neon.png"), "frame_05_neon_street", dict(grain=0.08, halation=0.6))


def frame_crash():
    """v2: the wreck on the empty freeway."""
    T.new_scene((1920, 1080), samples=16)
    Bk.reset_cache()
    T.lights("neon_night")
    r, _ = Bk.wreck()
    r.rotation_euler = (0, 0, D(115))
    r.location = (0.5, 0, 0)
    catcher()
    T.outline_all(0.005)
    T.camera((0.0, 0, 1.6), yaw=0, pitch=16, dist=40, lens=50, ortho=5.6)
    T.render(os.path.join(OUT, "_fg_crash.png"))
    comp(plate("crash_site"), os.path.join(OUT, "_fg_crash.png"), "frame_06_crash_site", dict(grain=0.08, halation=0.55))


if __name__ == "__main__":
    import sys as _s
    which = _s.argv[1:] or ["causeway", "dusk", "moth", "freeway", "neon", "crash"]
    for f in [globals()["frame_" + w] for w in which]:
        f()
        print(f.__name__)
