"""Bike review renders: turnaround (side, 3/4 front, 3/4 rear, top) plus
close-ups (engine, cockpit) for each bike, laid out on one sheet per bike.

Usage: python3 bike_turnarounds.py <tag> [bike ...]
  -> build/turnarounds/<tag>/<bike>_<view>.png and sheets/turnaround_<bike>_<tag>.jpg
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from lib3d import toon as T, bikes as Bk  # noqa: E402

D = math.radians
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG, GOLD, TXT = (22, 20, 28), (242, 179, 60), (232, 228, 236)

VIEWS = [  # name, bike heading, cam target, yaw, pitch, ortho / lens
    ("side", 90, (0, 0, 0.6), 0, 4, dict(ortho=2.6)),
    ("front34", 35, (0, 0, 0.6), 0, 8, dict(ortho=2.4)),
    ("rear34", -145, (0, 0, 0.6), 0, 8, dict(ortho=2.4)),
    ("top", 90, (0, 0, 0.4), 0, 89, dict(ortho=2.6)),
]
# close-ups (perspective): engine on the show (-X) side, cockpit over the bars
CLOSE = {  # engine: 3/4 low on the show (-X) side; cockpit: the rider's eye over the bars
    "engine": lambda b: dict(target=(0.0, b.get("eng_y", -0.05), 0.42), pos=(-1.25, b.get("eng_y", -0.05) - 0.45, 0.62), lens=50),
    "cockpit": lambda b: dict(target=(0, b.get("dash_y", -0.5) - 0.2, b.get("dash_z", 0.98) - 0.12), pos=(0, b.get("dash_y", -0.5) + 0.42, b.get("dash_z", 0.98) + 0.32), lens=30),
}
CLOSE_TARGETS = {"superbike": dict(eng_y=0.0, dash_y=-0.47, dash_z=1.08), "her_naked": dict(eng_y=-0.1, dash_y=-0.45, dash_z=1.03),
                 "rebuild": dict(eng_y=0.0, dash_y=-0.47, dash_z=1.1), "bobber": dict(eng_y=-0.08, dash_y=-0.44, dash_z=1.06),
                 "cruiser": dict(eng_y=-0.05, dash_y=-0.6, dash_z=1.1)}


def cam_at(pos, target, lens):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start = 0.01
    c = bpy.data.objects.new("cam", cd)
    T.link(c)
    c.location = pos
    c.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c


def render_bike(tag, bid):
    out = os.path.join(HERE, "build", "turnarounds", tag)
    os.makedirs(out, exist_ok=True)
    paths = []
    for name, hd, tgt, yaw, pitch, kw in VIEWS:
        T.new_scene((1200, 800), samples=12)
        Bk.reset_cache()
        T.lights("studio")
        r, _ = Bk.BIKES[bid]()
        r.rotation_euler = (0, 0, D(hd))
        T.outline_all(0.0035)
        T.camera(tgt, yaw=yaw, pitch=pitch, dist=20, **kw)
        paths.append(T.render(os.path.join(out, f"{bid}_{name}.png")))
    for name, f in CLOSE.items():
        T.new_scene((1200, 800), samples=16)
        Bk.reset_cache()
        T.lights("studio")
        r, _ = Bk.BIKES[bid]()
        T.outline_all(0.0025)
        c = f(CLOSE_TARGETS.get(bid, {}))
        cam_at(c["pos"], c["target"], c["lens"])
        paths.append(T.render(os.path.join(out, f"{bid}_{name}.png")))
    return paths


def sheet(tag, bid, paths):
    W, H = 600, 400
    S = Image.new("RGB", (3 * W + 80, 80 + 2 * (H + 40)), BG)
    d = ImageDraw.Draw(S)
    d.text((20, 18), f"{bid.upper()} · {tag}: side · 3/4 front · 3/4 rear | top · engine · cockpit", font=ImageFont.truetype(F, 30), fill=GOLD)
    labels = ["side", "3/4 front", "3/4 rear", "top", "engine close-up", "cockpit close-up"]
    for i, (p, lb) in enumerate(zip(paths, labels)):
        im = Image.open(p).convert("RGBA").resize((W, H))
        x, y = 20 + (i % 3) * (W + 20), 70 + (i // 3) * (H + 40)
        S.paste((34, 32, 42), (x, y, x + W, y + H))
        S.paste(im, (x, y), im)
        d.text((x + 8, y + H + 6), lb, font=ImageFont.truetype(F, 20), fill=TXT)
    p = os.path.join(HERE, "sheets", f"turnaround_{bid}_{tag}.jpg")
    S.save(p, quality=88)
    return p


if __name__ == "__main__":
    tag = sys.argv[1]
    for bid in sys.argv[2:] or ["superbike", "her_naked", "rebuild"]:
        print(sheet(tag, bid, render_bike(tag, bid)))
