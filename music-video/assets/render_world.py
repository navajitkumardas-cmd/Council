"""Render the 3D world as side-on, tileable parallax strips for the 2D comp.

    python3 -I render_world.py s06 [far|mid|all]

S06 ocean road at night (concept E1). Output: build/world/s06/
  sky.png         1920x1080  painted 2D sky (ukiyo-e clouds, stars, moon)
  far.png         3840x1080  bay + skyline, bands OFF   (one period = 1200 m)
  far_bands.png   3840x1080  rooftop light bands + their reflections only:
                             add it over far.png, scaled by the audio level
  haze.png        1920x1080  painted haze over the water
  mid.png         3840x1080  promenade: sea wall, palms, sodium lamps (96 m)
  road.png        3840x1080  two-lane road + near sidewalk, lamp pools (96 m)
  preview.jpg     1920x1080  everything stacked (first 1920 px of each strip)
Strips tile seamlessly in X. Scroll speeds for a tracking camera: road 1.0,
mid 1.0 (same plane group), far = 96/1200 of that (it is 12.5x wider per strip).
Horizon y=540, sea-wall top ~700, road from ~740 (matches tests/s06 layout).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: E402
from lib3d import toon as T, world as Wd  # noqa: E402

D = math.radians
SW, SH = 3840, 1080


def out_dir(name):
    p = os.path.join(HERE, "build", "world", name)
    os.makedirs(p, exist_ok=True)
    return p


def far_layer(o, P=1200.0, samples=24, water=True, y0=1100.0):
    T.new_scene((SW, SH), samples=samples)
    Wd.reset()
    Wd.night_light(hdri_strength=0.25, moon=0.5)
    Wd.skyline(P, y0=y0)
    if water:
        Wd.bay(-0.2 * P, 1.2 * P, 4.0, 2600.0)
    else:  # city ground under the towers (the boulevard blocks hide it)
        T.prim("plane", "ground", Wd.m("cityground", "14121e"), loc=(P / 2, 1400, 0), scale=(P, 1500, 1))
    pitch = 2.0
    Wd.ortho_strip(P, SW, SH, pitch, P / 2, 0.0, 1150.0 * math.tan(D(pitch)) + 0.0)
    T.render(os.path.join(o, "_far_on.png"))
    for mt in bpy.data.materials:
        if mt.name.startswith("roofband_"):
            mt.node_tree.nodes["EM"].inputs["Strength"].default_value = 0.0
    T.render(os.path.join(o, "far.png"))
    on = np.asarray(Image.open(os.path.join(o, "_far_on.png")).convert("RGBA")).astype(np.int16)
    off = np.asarray(Image.open(os.path.join(o, "far.png")).convert("RGBA")).astype(np.int16)
    diff = np.clip(on[..., :3] - off[..., :3], 0, 255)
    a = diff.max(-1)
    Image.fromarray(np.dstack([np.clip(diff * 255 / np.maximum(a[..., None], 1), 0, 255), a]).astype(np.uint8), "RGBA").save(os.path.join(o, "far_bands.png"))


def near_layers(o, P=96.0, samples=20, kind="s06"):
    T.new_scene((SW, SH), samples=samples)
    Wd.reset()
    Wd.night_light(hdri_strength=0.3, moon=0.9)  # first: T.lights() deletes every light in the scene
    L = Wd.ocean_road(P) if kind == "s06" else Wd.boulevard(P)
    T.outline_all(0.03)
    if kind == "s06":  # 40 px/m, pitch 21 deg; road front edge ~y 880 px, sea-wall top ~700
        Wd.ortho_strip(P, SW, SH, 21.0, P / 2, -30.0, 20.6)
    else:  # boulevard: pitch 12 deg so the 4-storey fronts fit; road front ~y 900
        Wd.ortho_strip(P, SW, SH, 12.0, P / 2, -40.0, 17.7)
    mid = [o2 for o2 in bpy.context.scene.objects if o2.type == 'MESH' and not _in_road(o2, L)]
    road = [o2 for o2 in bpy.context.scene.objects if o2.type == 'MESH' and _in_road(o2, L)]
    for ob in road:
        ob.visible_camera = False
    T.render(os.path.join(o, "mid.png"))
    for ob in road:
        ob.visible_camera = True
    for ob in mid:
        ob.visible_camera = False  # still cast shadows / block light onto the road
    T.render(os.path.join(o, "road.png"))


def _in_road(ob, L):
    names = {r.name for r in L["road"]}
    p = ob
    while p is not None:
        if p.name in names:
            return True
        p = p.parent
    return False


def sky_layer(o):
    from lib2d import locations as Lc
    sky = Lc.gradient([(0, "#03040f"), (0.3, "#0b1236"), (0.46, "#22205a"), (0.5, "#3a2a6c"), (0.52, "#4a2f70")], seed=21)
    sky = Lc.stars(sky, 260, seed=22, ymax=0.42)
    d = ImageDraw.Draw(sky)
    # moon behind the scene (upper right), soft halo
    sky = Lc.glow(sky, [(1500, 170, 110, "#cfe0ff", 70)], blur=50)
    d = ImageDraw.Draw(sky)
    d.ellipse([1470, 140, 1530, 200], fill=Lc.hx("#eef2ff"))
    # ukiyo-e cloud bands: flat-bottomed scalloped shapes, moonlit edges
    import random
    R = random.Random(5)
    cl = Lc.layer()
    dc = ImageDraw.Draw(cl)
    for k in range(6):
        y = R.uniform(150, 420)
        x = R.uniform(-200, 1700)
        ln = R.uniform(380, 760)
        col = Lc.hx("#2a2d66" if y > 300 else "#1c2050", 235)
        for j in range(int(ln / 60)):
            r = R.uniform(26, 48)
            cx = x + j * 60
            dc.ellipse([cx - r, y - r, cx + r, y + r * 0.3], fill=col)
        dc.rectangle([x - 30, y, x + ln, y + 14], fill=col)
        dc.line([(x, y - 20), (x + ln, y - 20)], fill=Lc.hx("#8fa0e0", 40), width=2)
    sky = Image.alpha_composite(sky, cl.filter(ImageFilter.GaussianBlur(1.2)))
    sky = Lc.brush(sky, 0.06, seed=3)
    sky.save(os.path.join(o, "sky.png"))
    hz = Lc.layer()
    dh = ImageDraw.Draw(hz)
    for k in range(40):
        y = 520 + k * 4
        dh.line([(0, y), (1920, y)], fill=(150, 120, 210, int(70 * math.exp(-((y - 545) / 40) ** 2))), width=4)
    hz.filter(ImageFilter.GaussianBlur(6)).save(os.path.join(o, "haze.png"))


def preview(o):
    from lib2d import locations as Lc
    W = 1920
    im = Image.open(os.path.join(o, "sky.png")).convert("RGBA")
    for n in ("far.png", "far_bands.png", "haze.png", "mid.png", "road.png"):
        p = os.path.join(o, n)
        if not os.path.exists(p):
            continue
        L = Image.open(p).convert("RGBA")
        if L.width > W:
            L = L.crop((0, 0, W, L.height))
        im = Image.alpha_composite(im, L)
    Lc.film(im, grain=0.06, halation=0.45).save(os.path.join(o, "preview.jpg"), quality=90)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "s06"
    part = sys.argv[2] if len(sys.argv) > 2 else "all"
    o = out_dir(which)
    if part in ("sky", "all"):
        sky_layer(o)
    if part in ("far", "all"):
        far_layer(o, water=(which == "s06"), y0=1100.0 if which == "s06" else 500.0)
    if part in ("mid", "all"):
        near_layers(o, kind="s06" if which == "s06" else "boulevard")
    preview(o)
    print(o)
