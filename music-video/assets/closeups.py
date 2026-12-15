"""Close-up test renders for faces and hands. Usage: python3 closeups.py [faces|hands|all] [tag]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa
from mathutils import Vector  # noqa
from lib3d import toon as T, characters as Ch  # noqa
OUT = os.path.join(HERE, "build", "closeups")
os.makedirs(OUT, exist_ok=True)
TAG = sys.argv[2] if len(sys.argv) > 2 else "v"


def faces():
    T.new_scene((2000, 760), samples=16)
    Ch.reset_cache()
    T.lights("studio")
    i = 0
    for kind, outfit in (("him", "him_race"), ("her", "her_street")):
        for hd in (0, 35, 90):
            r, J = Ch.build(kind, outfit, "stand", name=f"f{i}", heading=hd, wind=0.15)
            r.location = ((i - 2.5) * 0.36, 0, 1.62 - J["head"].z)
            i += 1
    T.outline_all(0.0035)
    T.camera((0, 0, 1.64), yaw=0, pitch=0, dist=20, ortho=2.2)
    return T.render(os.path.join(OUT, f"faces_{TAG}.png"))


def hands():
    T.new_scene((2000, 900), samples=16)
    Ch.reset_cache()
    T.lights("studio")
    rows = [("him", "him_worn", "stand"), ("her", "her_race", "arms_crossed"), ("him", "him_race", "smoke")]
    for i, (k, o, p) in enumerate(rows):
        r, J = Ch.build(k, o, p, name=f"h{i}", heading=20)
        r.location = ((i - 1) * 0.75, 0, 0)
    T.outline_all(0.0035)
    T.camera((0, 0, 1.15), yaw=0, pitch=0, dist=20, ortho=2.0)
    return T.render(os.path.join(OUT, f"hands_{TAG}.png"))


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "all"
    if w in ("faces", "all"): print(faces())
    if w in ("hands", "all"): print(hands())


def hero():
    """Big 3/4 portraits + hands, for the presentation sheet."""
    T.new_scene((2000, 1000), samples=24)
    Ch.reset_cache()
    T.lights("studio")
    for i, (k, o, p, hd) in enumerate((("him", "him_worn", "stand", 28), ("her", "her_street", "stand", -28))):
        r, J = Ch.build(k, o, p, name=f"p{i}", heading=hd, wind=0.2)
        r.location = ((i - 0.5) * 0.34, 0, 1.6 - J["head"].z)
    T.outline_all(0.0022)
    T.camera((0, 0, 1.58), yaw=0, pitch=2, dist=20, ortho=0.62)
    return T.render(os.path.join(OUT, f"portraits_{TAG}.png"))


def hand_grips():
    """One hand per grip shape, laid out in a row."""
    T.new_scene((2000, 560), samples=24)
    Ch.reset_cache()
    T.lights("studio")
    from mathutils import Matrix
    grips = list(Ch.GRIPS)
    for i, g in enumerate(grips):
        J = {"wri_l": Vector(((i - (len(grips) - 1) / 2) * 0.16, 0, 0.1)),
             "Rfa_l": Matrix.Rotation(0.5, 3, 'Z')}
        h = Ch._hand(f"g{i}", J, "l", Ch.mat("skin_him"), s=1.0, grip=g)
    T.outline_all(0.0016)
    T.camera((0, 0, 0.04), yaw=-20, pitch=6, dist=20, ortho=1.25)
    return T.render(os.path.join(OUT, f"grips_{TAG}.png"))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "hero":
    print(hero()); print(hand_grips())


def rig_sheet():
    """HIM and HER base meshes, rigged, in every POSES entry (3/4 view)."""
    from lib3d import hero as H
    poses = list(Ch.POSES)
    T.new_scene((2600, 1300), samples=16)
    Ch.reset_cache()
    T.lights("studio")
    for row, kind in enumerate(("him", "her")):
        for i, pn in enumerate(poses):
            arm, body, eyes, _ = H.rig(kind, name=f"{kind}{i}")
            body.data.materials.clear(); body.data.materials.append(Ch.mat(f"skin_{kind}"))
            for e in eyes:
                e.data.materials.clear(); e.data.materials.append(Ch.mat("sclera"))
            sub = body.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
            H.pose_character(arm, body, kind, pn, ground=True,
                             loc=((i - (len(poses) - 1) / 2) * 1.0, row * 2.6, -row * 2.05), heading=25)
    T.outline_all(0.0035)
    T.camera((0, 1.3, -0.1), yaw=0, pitch=0, dist=30, ortho=9.6)
    return T.render(os.path.join(OUT, f"rig_poses_{TAG}.png"))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "rig":
    print(rig_sheet())
