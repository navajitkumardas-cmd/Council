"""Render every Director prop as a toon turnaround (front 3/4 + back 3/4) and a labelled
contact sheet. Usage:
  ASSETS=/path/to/music-video/assets python3 props_sheet.py OUT_DIR [name ...]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.environ.get("ASSETS", os.path.abspath(os.path.join(HERE, "..", "..", "assets")))
sys.path.insert(0, ASSETS)
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from lib3d import toon as T  # noqa: E402
import dir_props as P  # noqa: E402

RES = 640


def bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        for v in ev.data.vertices:
            p = ev.matrix_world @ v.co
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return lo, hi


def shoot(name, out):
    T.new_scene(res=(RES, RES), samples=16, transparent=True)
    T.lights("studio")
    P._M.clear()
    P.PROPS[name]()
    bpy.context.view_layer.update()
    lo, hi = bbox(bpy.context.scene.objects)
    size = max(hi - lo)
    T.outline_all(width=size * 0.012)
    c = (lo + hi) / 2
    paths = []
    for tag, yaw in (("a", 28), ("b", 208)):
        for o in [o for o in bpy.context.scene.objects if o.type == "CAMERA"]:
            bpy.data.objects.remove(o)
        T.camera(tuple(c), yaw=yaw, pitch=14, dist=size * 20, lens=50, ortho=size * 1.35)
        p = os.path.join(out, f"{name}_{tag}.png")
        T.render(p)
        paths.append(p)
    return paths, size


def sheet(out, items):
    from PIL import Image, ImageDraw
    cols = 4
    cell = 320
    rows = math.ceil(len(items) * 2 / cols)
    S = Image.new("RGB", (cols * cell, rows * (cell + 26)), (46, 46, 54))
    d = ImageDraw.Draw(S)
    k = 0
    for name, paths, size in items:
        for p in paths:
            im = Image.open(p).convert("RGBA").resize((cell, cell), Image.LANCZOS)
            x, y = (k % cols) * cell, (k // cols) * (cell + 26)
            bg = Image.new("RGBA", (cell, cell), (58, 58, 68, 255))
            bg.alpha_composite(im)
            S.paste(bg.convert("RGB"), (x, y + 26))
            d.text((x + 8, y + 6), f"{name}  ({size * 1000:.0f} mm)" if size < 1 else f"{name}  ({size:.2f} m)", fill=(235, 235, 235))
            k += 1
    S.save(os.path.join(out, "props_sheet.jpg"), quality=90)


def main():
    out = sys.argv[1]
    names = sys.argv[2:] or list(P.PROPS)
    os.makedirs(out, exist_ok=True)
    items = []
    for n in names:
        paths, size = shoot(n, out)
        items.append((n, paths, size))
        print("prop", n, flush=True)
    sheet(out, items)


if __name__ == "__main__":
    main()
