"""Render the asset turnaround sheets (characters, bikes, props).
Usage: python3 build_sheets.py [characters|bikes|props|all]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
from lib3d import toon as T, characters as Ch, bikes as Bk  # noqa: E402

OUT = os.path.join(HERE, "build", "sheets")
os.makedirs(OUT, exist_ok=True)

CHAR_ROWS = [
    # id, kind, outfit, helmet, signature pose, sig helmet, light
    ("him_race", "him", "him_race", None, "smoke", None, "neon_night"),
    ("him_worn", "him", "him_worn", None, "stand", "open", "dawn"),
    ("her_street", "her", "her_street", None, "arms_crossed", "full", "neon_night"),
    ("her_race", "her", "her_race", None, "arms_crossed", None, "gold"),
    ("moth_man", "moth", "moth", None, "zombie", None, "red_room"),
]


def char_row(cid, kind, outfit, helmet, sig, sig_helmet, light):
    T.new_scene((2000, 620), samples=12)
    Ch.reset_cache()
    T.lights("studio")
    for i, hd in enumerate((0, 40, 90, 180)):
        r, _ = Ch.build(kind, outfit, "stand" if kind != "moth" else "a_pose", name=f"{cid}{i}", helmet=helmet, heading=hd, wind=0.15)
        r.location = ((i - 2) * 1.2, 0, 0)
    r, _ = Ch.build(kind, outfit, sig, name=f"{cid}sig", helmet=sig_helmet, heading=18, wind=0.35)
    r.location = (2 * 1.2 + 0.25, 0, 0)
    T.outline_all(0.0045)
    T.camera((0.12, 0, 0.98), yaw=0, pitch=2, dist=30, lens=50, ortho=6.6)
    return T.render(os.path.join(OUT, f"char_{cid}.png"))


def bike_row(bid, rider, pitch=6, views=None, spacing=2.05):
    T.new_scene((2000, 560), samples=12)
    Ch.reset_cache()
    Bk.reset_cache()
    T.lights("studio")
    views = views or [(90, False), (35, False), (-150, False), (90, True)]
    for i, (hd, ride) in enumerate(views):
        r, mo = Bk.BIKES[bid]()
        r.name = f"{bid}{i}"
        off = Vector(((i - (len(views) - 1) / 2) * spacing, 0, 0))
        r.location = off
        r.rotation_euler = (0, 0, __import__("math").radians(hd))
        if ride and rider:
            kind, outfit, hel = rider
            J = Ch.skeleton(kind, mo["pose"])
            root, _ = Ch.build(kind, outfit, mo["pose"], name=f"rider{i}", ground=False, helmet=hel, wind=0.6)
            root.location = mo["seat"] + Vector((0, 0, 0.06)) - J["pelvis"]
            root.parent = r
    T.outline_all(0.0045)
    T.camera((0, 0, 0.62 if pitch < 15 else 0.2), yaw=0, pitch=pitch, dist=30, lens=50, ortho=8.4)
    return T.render(os.path.join(OUT, f"bike_{bid}.png"))


BIKE_ROWS = [("superbike", ("him", "him_race", "full"), {}), ("her_naked", ("her", "her_race", "full"), {}),
             ("rebuild", ("him", "him_worn", "open"), {}),
             ("rebuild_partial", None, dict(pitch=14, views=[(90, False), (35, False), (-140, False)], spacing=2.75)),
             ("wreck", None, dict(pitch=28, views=[(90, False), (20, False), (-130, False)], spacing=2.75)),
             ("superbike_sticker", None, dict(pitch=10, views=[(70, False), (110, False), (-60, False), (-110, False)]))]

if __name__ == "__main__":
    what = sys.argv[-1] if len(sys.argv) > 1 else "all"
    if what.startswith("bike:"):  # one bike row, e.g. bike:wreck
        print(bike_row(*[r for r in BIKE_ROWS if r[0] == what[5:]][0][:2], **[r for r in BIKE_ROWS if r[0] == what[5:]][0][2]))
    if what in ("characters", "all"):
        for row in CHAR_ROWS:
            print(char_row(*row))
    if what in ("bikes", "all"):
        for bid, rider, kw in BIKE_ROWS:
            print(bike_row(bid, rider, **kw))


def props_sheet():
    from lib3d import props as Pr
    import math
    Pr._M.clear()
    # small props close-up row, big props row
    small = ["helmet_him_full", "helmet_her_full", "helmet_him_open", "tank_sticker0", "tank_sticker3", "cigarette", "phone", "phone_up", "wrench",
             "mirror", "exhaust", "sticker_loose", "moth_small"]
    T.new_scene((2400, 420), samples=12)
    T.lights("studio")
    scl = {"cigarette": 5.0, "phone": 3.0, "phone_up": 3.0, "wrench": 2.0, "mirror": 2.6, "exhaust": 1.2, "sticker_loose": 3.0, "moth_small": 9.0}
    for i, k in enumerate(small):
        r = Pr.PROPS[k]()
        r.location = ((i - 6) * 0.47, 0, 0)
        s = scl.get(k, 1.0)
        r.scale = (s, s, s)
        r.rotation_euler = (0, 0, math.radians(30 if "tank" not in k else -60))
    T.outline_all(0.003)
    T.camera((0, 0, 0.18), yaw=0, pitch=14, dist=30, lens=50, ortho=6.5)
    T.render(os.path.join(OUT, "props_small.png"))
    Pr._M.clear()
    T.new_scene((2400, 900), samples=12)
    T.lights("studio")
    big = ["petrol_pump", "lamp_post", "lamp_post_bent", "palm", "hospital_bed", "sheet_over_bike"]
    xs = [-8.5, -5.6, -3.0, 0.6, 4.2, 7.6]
    for x, k in zip(xs, big):
        r = Pr.PROPS[k]()
        r.location = (x, 0, 0)
        r.rotation_euler = (0, 0, math.radians(25))
    T.outline_all(0.01)
    T.camera((0, 0, 3.9), yaw=0, pitch=3, dist=60, lens=50, ortho=22)
    T.render(os.path.join(OUT, "props_big.png"))
    # v2: street, crash-site, beach, garage and lot props
    Pr._M.clear()
    T.new_scene((2400, 700), samples=12)
    T.lights("studio")
    row = [("guardrail_bent", -9.0, 70, 0.7), ("traffic_cone", -6.6, 25, 1.4), ("road_flare", -5.6, 25, 3.0), ("road_sign", -3.4, 20, 1.0),
           ("lifeguard_tower", 0.4, 30, 1.0), ("toolbox", 3.4, 25, 1.4), ("jerry_can", 4.6, 25, 1.4), ("dumpster", 7.0, 25, 1.0),
           ("chainlink_fence", 10.6, 35, 0.8)]
    for k, x, rz, sc in row:
        r = Pr.PROPS[k]()
        r.location = (x, 0, 0)
        r.scale = (sc, sc, sc)
        r.rotation_euler = (0, 0, math.radians(rz))
    T.outline_all(0.01)
    T.camera((0.4, 0, 2.1), yaw=0, pitch=8, dist=60, lens=50, ortho=24)
    T.render(os.path.join(OUT, "props_set2.png"))


if __name__ == "__main__" and sys.argv[-1] in ("props", "all"):
    props_sheet()
