"""Procedural stylised motorcycles, v2 (no real brands, no logos).
  superbike  his red full-fairing sport bike (the fairing = his armour)
  bobber     her black hardtail bobber: low, bare, vintage two-tone tank
  cruiser    the bike he rebuilds from the wreck: long, low, upright, built for
             distance. It carries the OLD red tank with the crash gouge and
             the worn sticker
  wreck      the superbike after the crash, lying on its side

v2 adds the mechanical layer (engine covers, chain and sprockets, drilled discs,
calipers, shock spring, exhaust, triple clamps, levers, bolts) and paint as
material regions (stripes, pinstripes, panel lines, chips, scratches: see
mech.livery). Proportions, wheel positions and rider mounts are unchanged from
v1, so the riding poses in characters.py still fit.

Bikes face -Y (front wheel at -Y). Builders return (root, mounts); mounts gives
seat / grip / peg positions for posing the rider. The camera usually sees the
-X side (rider's right), so the "show" side carries the chain, exhaust and
covers.
"""
import math
import os
import random

from mathutils import Vector

from . import toon as T
from . import mech as K
from .mech import C

D = math.radians
TEX = os.path.join(os.path.dirname(__file__), "..", "build", "tex")
_M = {}
BOX = (-1.25, 1.35, 0.0, 1.4)  # livery mask rectangle in bike space (y0, y1, z0, z1)


def m(key, col, **kw):
    if key not in _M:
        _M[key] = T.toon(key, C(col) if isinstance(col, str) else col, **kw)
    return _M[key]


def reset_cache():
    _M.clear()


def mats(tire="151417", rim="1c1c20", hub="3a3a42", disc="8d9099"):
    return dict(tire=m("tire_" + tire, tire, rim=0.5), ink=m("ink_dark", "0d0c10", rim=0), rim=m("rim_" + rim, rim, gloss=0.6),
                hub=m("hub_" + hub, hub, gloss=0.5), disc=m("disc_" + disc, disc, gloss=0.9), carrier=m("carrier", "2a2a31", gloss=0.4),
                chrome=m("chrome", "d4d8de", gloss=1.1))


def _root(name, P):
    root = T.empty(name)
    for p in P:
        if p is not None and p.parent is None:
            p.parent = root
    return root


def _ow(objs, k):
    for o in objs:
        o["ow"] = k
    return objs


# ------------------------------------------------------------------ shared parts
def tank_prof(dy=0.0, dz=0.0):
    """The red sport tank (shared by the superbike, the rebuilt cruiser and the prop)."""
    pts = [(-0.42, 0.92), (-0.3, 1.06), (-0.12, 1.1), (0.06, 1.04), (0.14, 0.9), (-0.3, 0.86)]
    return [(y + dy, z + dz) for y, z in pts], [0.2, 0.3, 0.33, 0.3, 0.26, 0.24]


TANK = [(-0.43, 0.9, 0.965, 0.1), (-0.35, 0.87, 1.03, 0.16), (-0.2, 0.85, 1.06, 0.19), (-0.04, 0.84, 1.045, 0.185),
        (0.06, 0.84, 0.975, 0.15), (0.12, 0.85, 0.885, 0.1)]


def tank_loft(name, mat, dy=0.0, dz=0.0):
    """His tank (superbike, then the rebuilt cruiser, and the prop): one shape."""
    return K.loft(name, [(y + dy, a + dz, b + dz, w) for y, a, b, w in TANK], mat, e=2.7)


def paint_tank(L, dy=0.0, dz=0.0):
    """Tank regions in the superbike scheme: black knee pad, gold pinstripe, seams."""
    def s(p):
        return [(y + dy, z + dz) for y, z in p]
    L["black"].poly(s([(0.0, 0.93), (0.115, 0.925), (0.1, 1.01), (0.0, 1.025)]), smooth=1)
    L["gold"].line(s([(-0.39, 0.925), (-0.2, 0.9), (0.08, 0.905)]), 0.006, smooth=2)
    L["seam"].line(s([(-0.33, 1.035), (-0.12, 1.075), (0.05, 1.025)]), 0.003, smooth=2)


def sticker_mat(level):
    pth = os.path.join(TEX, f"sticker_{level}.png")
    if not os.path.exists(pth):
        return None
    key = f"sticker{level}"
    if key not in _M:
        _M[key] = T.image_mat(key, pth)
    return _M[key]


def tank_sticker(tank, dy=0.0, dz=0.0, level=0, side=-1):
    mt = sticker_mat(level)
    if mt is None:
        return None
    return K.stick(tank, mt, -0.16 + dy, 0.985 + dz, 0.09, side=side, name="sticker", tilt=D(-10))


def fork(name, axle, top, x, r_low, r_up, mat_low, mat_up, mat_clamp, split=0.38, clamps=(0.8, 1.0), foot=None):
    """Telescopic fork (USD or classic): two legs + triple clamps + axle feet."""
    a, t = Vector(axle), Vector(top)
    P = []
    for sx in (-x, x):
        off = Vector((sx, 0, 0))
        mid = a.lerp(t, split)
        P.append(K.tube(f"{name}_low{sx}", [a + off, mid + off], r_low, mat_low, res=3, ow=0.7))
        P.append(K.tube(f"{name}_up{sx}", [mid + off - (t - a) * 0.03, t + off], r_up, mat_up, res=3, ow=0.7))
        seal = K.lathe(f"{name}_seal{sx}", K.rounded_rect_prof(0.0, r_up * 1.08, -0.012, 0.012, 0.4), (0, 0, 0), m("ink_dark", "0d0c10", rim=0), segs=16, axis='Z')
        seal.rotation_mode = 'QUATERNION'
        seal.rotation_quaternion = (t - a).normalized().to_track_quat('Z', 'Y')
        seal.location = mid + off
        seal["no_outline"] = True
        P.append(seal)
        if foot:
            P.append(T.prim("cube", f"{name}_foot{sx}", foot, loc=a + off + Vector((0, 0.01, 0.02)), scale=(0.016, 0.03, 0.045), bevel=0.008))
            P[-1]["ow"] = 0.6
    for k, tt in enumerate(clamps):
        c = a.lerp(t, tt)
        cl = K.body(f"{name}_clamp{k}", [(c.y - 0.04, c.z - 0.012), (c.y + 0.07, c.z - 0.01), (c.y + 0.07, c.z + 0.012), (c.y - 0.04, c.z + 0.014)],
                    2 * x + 0.07, mat_clamp, rnd=0.01, smooth=1)
        cl["ow"] = 0.7
        P.append(cl)
    return P


def lever_set(name, grip, side_out, mat, chrome, bar_dir=1):
    """Grip + lever + bar-end + (right side) brake reservoir."""
    gx, gy, gz = grip
    P = [K.lathe(f"{name}_grip", [(0.0, -0.05), (0.018, -0.05), (0.02, -0.04), (0.019, 0.0), (0.02, 0.04), (0.018, 0.05), (0.0, 0.05)],
                 (gx, gy, gz), m("grip", "26221f", rim=0.4), segs=14)]
    P.append(K.lathe(f"{name}_end", [(0.0, 0.05), (0.02, 0.05), (0.02, 0.065), (0.0, 0.065)], (gx, gy, gz), chrome, segs=12))
    P[-1]["no_outline"] = True
    sx = 1 if gx > 0 else -1
    P.append(K.tube(f"{name}_lever", [(gx - sx * 0.07, gy - 0.02, gz + 0.005), (gx - sx * 0.02, gy - 0.06, gz - 0.005), (gx + sx * 0.04, gy - 0.065, gz - 0.01)],
                    0.005, mat, res=3, ow=0.5))
    P.append(T.prim("cube", f"{name}_perch", mat, loc=(gx - sx * 0.075, gy - 0.01, gz + 0.012), scale=(0.018, 0.022, 0.018), bevel=0.006))
    P[-1]["ow"] = 0.5
    if side_out:
        P.append(T.prim("cyl", f"{name}_res", m("reservoir", "2b2b31", gloss=0.5), loc=(gx - sx * 0.1, gy + 0.01, gz + 0.05), scale=(0.016, 0.016, 0.022)))
        P[-1]["ow"] = 0.5
    return P


def mirror(name, base, arm, mat, glass, r=(0.06, 0.035)):
    b = Vector(base)
    e = b + Vector(arm)
    P = [K.tube(name + "_stalk", [b, b.lerp(e, 0.5) + Vector((0, 0, 0.02)), e], 0.006, mat, res=3, ow=0.5)]
    P.append(T.prim("sphere", name + "_shell", mat, loc=e + Vector((0, 0.012, 0)), scale=(r[0], 0.02, r[1]), sub=1))
    P.append(T.prim("sphere", name + "_glass", glass, loc=e + Vector((0, -0.006, 0)), scale=(r[0] * 0.86, 0.008, r[1] * 0.82), sub=1))
    P[-1]["no_outline"] = True
    return P


def lamp(name, c, r, depth, shell, lens_col="f4f6ff", visor=None, axis_y=-1):
    """Round headlamp: chrome bucket + glowing lens + ring (+ visor)."""
    y, z = c[1], c[2]
    P = [K.lathe(name + "_bucket", [(0.0, depth), (r * 0.5, depth), (r * 0.95, depth * 0.3), (r, 0.0), (r * 1.06, -0.008), (r * 1.06, -0.016), (0.0, -0.016)],
                 c, shell, segs=40, axis='Y')]
    lens = K.lathe(name + "_lens", [(0.0, -0.016), (r * 0.9, -0.016), (r * 0.8, -0.03), (0.0, -0.034)], c, m("lens_" + lens_col, lens_col, emit=1.0, rim=0), segs=40, axis='Y')
    lens["no_outline"] = True
    P.append(lens)
    if visor:
        P.append(K.body(name + "_visor", [(y - 0.03, z + r * 0.75), (y + 0.02, z + r * 1.1), (y + 0.06, z + r * 1.05), (y + 0.02, z + r * 0.8)], r * 2.1, visor, rnd=0.004, smooth=1, x0=c[0]))
    return P


def blinker(name, c, mat_body):
    P = [K.tube(name + "_stem", [c, (c[0] * 0.8, c[1] + 0.03, c[2])], 0.006, mat_body, res=2, ow=0.5)]
    P.append(K.lathe(name, [(0.0, 0.0), (0.016, 0.0), (0.014, -0.03), (0.0, -0.04)], c, m("blink", "ffae3a", emit=0.6, rim=0), segs=12, axis='Y'))
    P[-1]["ow"] = 0.5
    return P


def plate(name, y, z, mat_bracket, tilt=-20):
    """Blank number plate (no text) on a bracket."""
    P = [T.prim("cube", name, m("plate", "d9d4c6", rim=0.5), loc=(0, y, z), scale=(0.085, 0.004, 0.055), rot=(D(tilt), 0, 0), bevel=0.004)]
    P.append(T.prim("cube", name + "_frame", mat_bracket, loc=(0, y - 0.006, z), scale=(0.09, 0.003, 0.06), rot=(D(tilt), 0, 0), bevel=0.003))
    P[-1]["ow"] = 0.6
    return P


def _bbox_minz(objs):
    import bpy
    bpy.context.view_layer.update()
    mz = 1e9
    for o in objs:
        if o.type != 'MESH':
            continue
        for v in o.bound_box:
            mz = min(mz, (o.matrix_world @ Vector(v)).z)
    return mz


# ------------------------------------------------------------------ superbike + wreck
def superbike(name="superbike", wrecked=False, color="c8202c", sticker_level=None, wear=0.08, faired=True, partial=False):
    """His 90s race replica, from blueprint B1 / livery B1d: 2080 long, 1430
    wheelbase, 1130 to the screen top, seat 830, 720 wide, 17-inch wheels.
    faired=False: THE REBUILD (B3 brief): the same frame, engine, wheels and red
    tank (with the crash scratch), fairing gone, one round headlamp, flat bars on
    risers, short solo seat, one quiet can. partial=True (with faired=False):
    S59-S62 build stage: bare frame + engine on a paddock stand, wheels and tank
    on the floor."""
    if not faired:
        wear = max(wear, 0.35)
    rnd = random.Random(7)
    P = []
    R = 0.31
    yF, yR = -0.71, 0.71
    M = mats(rim="16151a", hub="2b2b31")
    if wrecked:
        wear = 0.75
    # ---------- livery masks (painted in the side view)
    L = {k: K.Mask(BOX) for k in ("white", "gold", "black", "seam", "wear")}
    nose = [(-0.88, 0.80), (-0.74, 0.97), (-0.5, 1.05), (-0.36, 0.94), (-0.22, 0.66), (-0.3, 0.52), (-0.64, 0.70)]
    belly = [(-0.42, 0.58), (-0.1, 0.6), (0.14, 0.46), (0.12, 0.24), (-0.18, 0.18), (-0.36, 0.3)]
    tail = [(0.12, 0.8), (0.4, 0.9), (0.86, 1.02), (0.9, 0.98), (0.6, 0.82), (0.3, 0.72), (0.14, 0.72)]
    tk, tkw = tank_prof()
    if wrecked:  # torn nose: front third gone, jagged edge
        nose = [(-0.6, 0.86), (-0.55, 1.0), (-0.5, 1.05), (-0.36, 0.94), (-0.22, 0.66), (-0.3, 0.52), (-0.5, 0.62), (-0.56, 0.7), (-0.52, 0.76), (-0.6, 0.8)]
    # B1d livery: white lower side panel + belly, white tank flank, white tail band,
    # black slashes on the fairing, tiger stripes on the tail. No gold anywhere.
    L["white"].poly([(-0.32, 0.8), (-0.06, 0.87), (0.12, 0.8), (0.15, 0.5), (0.0, 0.3), (-0.2, 0.2), (-0.37, 0.24), (-0.24, 0.5)], smooth=2)
    L["white"].poly([(-0.36, 0.875), (0.08, 0.855), (0.11, 0.905), (-0.26, 0.93)], smooth=1)
    L["white"].poly([(0.14, 0.75), (0.86, 0.9), (0.9, 0.93), (0.14, 0.8)])
    for k in range(3):  # black slashes forward on the fairing
        y = -0.62 + k * 0.07
        L["black"].poly([(y, 0.9 - k * 0.03), (y + 0.03, 0.9 - k * 0.03), (y + 0.11, 0.7 - k * 0.04), (y + 0.08, 0.7 - k * 0.04)])
    L["black"].poly([(-0.36, 0.24), (-0.2, 0.2), (-0.1, 0.24), (-0.3, 0.3)])
    L["black"].poly([(0.84, 0.93), (0.93, 0.95), (0.93, 1.0), (0.86, 1.0)])
    import random as _r
    tr = _r.Random(21)
    for k in range(8):  # tiger stripes: tapered, slightly curved strokes on the tail hump
        y = 0.5 + k * 0.045 + tr.uniform(-0.01, 0.01)
        ln = tr.uniform(0.05, 0.1)
        L["black"].poly([(y, 0.995), (y + 0.012, 0.995), (y + 0.03 + ln * 0.3, 0.995 - ln), (y + 0.022 + ln * 0.3, 0.995 - ln)])
    for k in range(3):  # gills
        y = -0.5 + k * 0.05
        L["seam"].line([(y, 0.83 - k * 0.025), (y + 0.06, 0.7 - k * 0.03)], 0.011)
    paint_tank(L)
    # panel seams + fasteners
    L["seam"].line([(-0.62, 0.98), (-0.5, 0.86), (-0.34, 0.72), (-0.26, 0.6)], 0.003, smooth=2)
    L["seam"].line([(-0.4, 0.58), (-0.12, 0.58), (0.12, 0.45)], 0.003, smooth=1)
    L["seam"].line([(0.18, 0.79), (0.5, 0.88)], 0.003)
    for c in [(-0.56, 0.9), (-0.32, 0.64), (-0.12, 0.56), (0.08, 0.42), (-0.3, 0.33), (0.24, 0.8), (0.56, 0.9)]:
        L["seam"].circle(c, 0.007)
    L["wear"].wear([nose, belly, tail, tk], wear, seed=3, scratches=int(wear * 70))
    if wrecked:  # long road gouges
        for k in range(7):
            y0 = rnd.uniform(-0.5, 0.2)
            z0 = rnd.uniform(0.3, 1.0)
            L["wear"].line([(y0, z0), (y0 + rnd.uniform(0.25, 0.6), z0 + rnd.uniform(-0.06, 0.06))], rnd.uniform(0.003, 0.008))
    lay = [(L["white"].save(f"{name}_white"), C("ece6da"), 'MIX'), (L["gold"].save(f"{name}_gold"), C("ece6da"), 'MIX'),
           (L["black"].save(f"{name}_black"), C("16151a"), 'MIX'), (L["seam"].save(f"{name}_seam"), C("4a0a12"), 'MIX'),
           (L["wear"].save(f"{name}_wear"), C("cfc8bc"), 'MIX')]
    paint = K.livery(f"{name}_paint", C(color), lay, BOX, gloss=0.9)
    black = m("sb_black", "16151a", gloss=0.3)
    dark = m("engine_dark", "2a2a31", gloss=0.4)
    alu = m("alu", "a3a6ae", gloss=0.8)
    gold = m("fork_grey", "4a4c55", gloss=0.7)  # B1: no gold on his bike (gold is only hers)
    spar = m("spar", "6c6f78", gloss=0.25)
    chrome = M["chrome"]
    # ---------- wheels
    fw = K.wheel(name + "_fw", yF, R, 0.055, "y3", M, rim_stripe=m("rimstripe", "c8202c", rim=0), disc_sides=(-1, 1), disc_r=0.165, caliper_mat=gold)
    rw = K.wheel(name + "_rw", yR, R, 0.075, "y3", M, rim_stripe=m("rimstripe", "c8202c", rim=0), disc_sides=(1,), disc_r=0.11, caliper_mat=dark)
    P += rw
    # ---------- fork + front end (grouped so the wreck can turn it)
    top = (0, yF + 0.36, 0.98)
    front = list(fw)
    front += fork(name, (0, yF, R), top, 0.085, 0.02, 0.03, chrome if not wrecked else alu, gold, dark, foot=black)
    # ---------- frame, engine, swingarm, drive
    for sx in (-1, 1):
        sp = K.body(f"{name}_spar{sx}", [(-0.4, 0.97), (-0.32, 0.99), (0.08, 0.8), (0.22, 0.64), (0.22, 0.42), (0.15, 0.42), (0.15, 0.6), (0.02, 0.74), (-0.36, 0.9)],
                    0.04, spar, rnd=0.01, smooth=1, keep=(4, 5), x0=sx * 0.15)
        P.append(sp)
        P.append(K.body(f"{name}_sw{sx}", [(0.16, 0.54), (0.3, 0.52), (0.72, 0.35), (0.75, 0.29), (0.7, 0.26), (0.3, 0.41), (0.16, 0.44)],
                        0.045, alu, rnd=0.012, smooth=1, x0=sx * 0.125))
    P.append(K.cyls(name + "_pivot", [((0, 0.2, 0.48), 0.028, 0.18, 'X')], alu, verts=16))
    P.append(K.body(name + "_case", [(-0.36, 0.48), (-0.3, 0.3), (-0.1, 0.21), (0.12, 0.23), (0.2, 0.36), (0.16, 0.55), (-0.06, 0.6), (-0.3, 0.6)],
                    0.3, dark, rnd=0.03, smooth=2))
    P.append(K.body(name + "_block", [(-0.36, 0.58), (-0.12, 0.58), (-0.04, 0.8), (-0.3, 0.82)], 0.28, dark, rnd=0.02, smooth=1))
    P.append(K.body(name + "_cam", [(-0.33, 0.8), (-0.06, 0.78), (-0.05, 0.85), (-0.31, 0.88)], 0.26, m("cam_red", "8a1520", gloss=0.7), rnd=0.015, smooth=1))
    P.append(K.lathe(name + "_clutch", [(0.0, 0.0), (0.085, 0.0), (0.09, -0.012), (0.075, -0.03), (0.0, -0.032)], (-0.15, 0.02, 0.36), alu, segs=40))
    P.append(K.bolts(name + "_clb", (-0.18, 0.02, 0.36), 0.075, 8, 0.006, chrome))
    P.append(K.lathe(name + "_gen", [(0.0, 0.0), (0.06, 0.0), (0.065, 0.01), (0.05, 0.025), (0.0, 0.026)], (0.15, -0.18, 0.36), alu, segs=32))
    # radiator (seen through the fairing gaps and from the front)
    P.append(T.prim("cube", name + "_rad", m("radiator", "1d1d22"), loc=(0, -0.42, 0.66), scale=(0.17, 0.02, 0.14), rot=(D(-15), 0, 0), bevel=0.01))
    P.append(K.boxes(name + "_radfins", [((0, -0.445 + 0.0, 0.56 + k * 0.025), (0.16, 0.003, 0.002), (D(-15), 0, 0)) for k in range(9)], alu))
    P[-1]["no_outline"] = True
    # drive: chain on the show side
    cx = -0.165
    P += K.sprocket(name + "_spf", 0.12, 0.4, 0.045, 15, cx, dark)
    P += K.sprocket(name + "_spr", yR, R, 0.11, 42, cx, alu)
    P += K.chain(name + "_chain", (0.12, 0.4, 0.05), (yR, R, 0.115), cx, m("chain", "4a4a52", gloss=0.6))
    P.append(K.body(name + "_cguard", [(0.3, 0.47), (0.58, 0.4), (0.6, 0.43), (0.32, 0.5)], 0.02, black, rnd=0.004, smooth=1, x0=cx - 0.02))
    # rear shock
    P.append(K.spring(name + "_spring", (0, 0.25, 0.5), (0, 0.32, 0.76), 0.03, 7, 0.006, m("spring_red", "c8202c", gloss=0.6)))
    P.append(K.tube(name + "_shock", [(0, 0.245, 0.48), (0, 0.325, 0.79)], 0.016, dark, res=2, ow=0.5))
    # exhaust: 4 headers under the engine to a short side can
    pipe = m("pipe", "5b5d66", gloss=0.7)
    if not wrecked:
        for k, hx in enumerate((-0.09, -0.03, 0.03, 0.09)):
            P.append(K.tube(f"{name}_hdr{k}", [(hx, -0.36, 0.6), (hx * 1.1, -0.42, 0.42), (hx * 0.6, -0.32, 0.2), (hx * 0.3, -0.1, 0.15), (-0.06, 0.14, 0.18)],
                            0.015, pipe, res=4, ow=0.6))
    can_m = m("can", "3a3b42", gloss=0.9)
    tipm = m("ink_dark", "0d0c10", rim=0)
    if faired:  # B1: under-seat exhaust, twin cans exiting under the tail
        P.append(K.tube(name + "_link", [(-0.06, 0.14, 0.18), (0.0, 0.3, 0.28), (0.0, 0.4, 0.5), (0.0, 0.44, 0.64)], 0.032, pipe, res=6, ow=0.7))
        for sx in (-1, 1):
            a0, a1 = Vector((sx * 0.07, 0.44, 0.66)), Vector((sx * 0.095, 0.86 if not wrecked else 0.8, 0.82))
            P.append(K.tube(f"{name}_can{sx}", [a0, a0.lerp(a1, 0.5), a1], [0.042, 0.047, 0.043], can_m, res=6))
            P.append(K.cyls(f"{name}_tip{sx}", [(a1 + (a1 - a0).normalized() * 0.01, 0.028, 0.012, 'Y')], tipm, verts=16))
            P[-1]["no_outline"] = True
    else:  # the rebuild: one round, quiet can low on the show side
        P.append(K.tube(name + "_link", [(-0.06, 0.14, 0.18), (-0.17, 0.26, 0.25)], 0.03, pipe, res=3, ow=0.7))
        P.append(K.lathe(name + "_can", [(0.0, -0.17), (0.03, -0.17), (0.05, -0.14), (0.052, 0.14), (0.034, 0.17), (0.0, 0.17)], (0, 0, 0), can_m, segs=28, axis='Y'))
        P[-1].location = (-0.19, 0.42, 0.33)
        P[-1].rotation_euler = (D(14), 0, 0)
    # ---------- bodywork (v3: lofted panels with real panel lines)
    redm = paint
    inner = m("fairing_inner", "121116", gloss=0.2, rim=0.3)
    # B1: blunt 90s nose carrying twin round headlights
    NOSE = [(-0.935, 0.79, 0.9, 0.06), (-0.915, 0.75, 0.94, 0.135), (-0.86, 0.72, 0.98, 0.18), (-0.76, 0.69, 1.01, 0.215),
            (-0.62, 0.67, 1.02, 0.235), (-0.46, 0.66, 1.0, 0.245)]
    if wrecked:  # torn nose: the front of the cowl is gone
        NOSE = [(-0.62, 0.69, 0.99, 0.21), (-0.56, 0.66, 1.02, 0.23), (-0.46, 0.66, 1.0, 0.24)]
    if faired:
        nose_o = K.loft(name + "_cowl", NOSE, redm, ang=(-28, 208), thick=0.006, e=2.4)
        P.append(nose_o)
        P.append(K.loft(name + "_cowl_in", NOSE, inner, ang=(-28, 208), grow=-0.009, e=2.4))
    SIDE = [(-0.52, 0.42, 1.0, 0.247), (-0.4, 0.34, 0.96, 0.247), (-0.26, 0.3, 0.9, 0.232), (-0.12, 0.32, 0.78, 0.212),
            (0.0, 0.38, 0.66, 0.19), (0.06, 0.44, 0.58, 0.17)]
    for sx, ang in ((1, (-72, 42)), (-1, (138, 252))):
        if (wrecked and sx > 0) or not faired:
            continue  # the right side panel tore off in the slide / the rebuild has none
        P.append(K.loft(f"{name}_side{sx}", SIDE, redm, ang=ang, thick=0.006, e=2.8))
    BELLY = [(-0.37, 0.19, 0.56, 0.2), (-0.2, 0.15, 0.5, 0.216), (0.0, 0.17, 0.46, 0.2), (0.14, 0.22, 0.42, 0.16), (0.2, 0.27, 0.4, 0.1)]
    if faired:
        P.append(K.loft(name + "_belly", BELLY, redm, ang=(198, 342) if not wrecked else (198, 270), thick=0.006, e=2.8))
    tank = tank_loft(name + "_tank", redm)
    if partial:  # the tank sits on the garage floor next to the frame
        tank.location = (0.75, -0.25, -0.84)
    P.append(tank)
    if not partial:
        P.append(K.lathe(name + "_cap", [(0.0, 0.0), (0.035, 0.0), (0.035, 0.012), (0.0, 0.014)], (0, -0.17, 1.052), alu, segs=24, axis='Z'))
        P.append(K.bolts(name + "_capb", (0, -0.17, 1.059), 0.042, 6, 0.004, chrome, axis='Z'))
    seat_m = m("seat", "1a181c", gloss=0.25, rim=0.5)
    tl_m = m("taillight", "ff2a3a", emit=1.0, rim=0)
    if faired:  # single racing seat at 830 + seat cowl hump (B1)
        P.append(K.loft(name + "_seat", [(0.06, 0.79, 0.815, 0.1), (0.14, 0.795, 0.835, 0.125), (0.3, 0.8, 0.84, 0.12), (0.42, 0.81, 0.838, 0.1)], seat_m, e=3.4))
        P.append(K.loft(name + "_tail", [(0.1, 0.7, 0.8, 0.15), (0.3, 0.73, 0.81, 0.135), (0.44, 0.76, 0.86, 0.12), (0.54, 0.8, 0.975, 0.11),
                                         (0.72, 0.86, 1.0, 0.085), (0.9, 0.9, 0.99, 0.052)], redm, e=2.6))
        P.append(K.loft(name + "_under", [(0.35, 0.7, 0.76, 0.085), (0.6, 0.75, 0.84, 0.07), (0.88, 0.84, 0.9, 0.05)], black, e=3.0))
        for sx in (-1, 1):  # twin square tail lights (B1d)
            tl = T.prim("cube", f"{name}_tl{sx}", tl_m, loc=(sx * 0.024, 0.905, 0.945), scale=(0.02, 0.008, 0.016), bevel=0.004)
            tl["no_outline"] = True
            P.append(tl)
    elif not partial:  # the rebuild: short solo seat, cut-down tail, small lamp
        P.append(K.loft(name + "_seat", [(0.06, 0.79, 0.815, 0.1), (0.14, 0.795, 0.835, 0.125), (0.3, 0.8, 0.84, 0.115), (0.36, 0.805, 0.83, 0.09)], seat_m, e=3.4))
        P.append(K.loft(name + "_tail", [(0.1, 0.72, 0.8, 0.13), (0.3, 0.74, 0.8, 0.11), (0.48, 0.77, 0.82, 0.07)], black, e=3.0))
        tl = K.lathe(name + "_tl", [(0.0, 0.0), (0.03, 0.0), (0.028, 0.02), (0.0, 0.024)], (0, 0.5, 0.79), tl_m, segs=16, axis='Y')
        tl["no_outline"] = True
        P.append(tl)
    P.append(K.arc_lathe(name + "_hugger", K.fender_prof(R, 0.03, 0.07, crown=0.02), (0, yR, R), black, 70, 160))
    # subframe tubes under the tail (visible in the gap)
    for sx in (-0.1, 0.1):
        end = (sx * 0.7, 0.7, 0.92) if faired else (sx * 0.8, 0.52, 0.79)
        P.append(K.tube(f"{name}_sub{sx}", [(sx, 0.18, 0.66), (sx, 0.4, 0.78), end], 0.012, alu, res=2, ow=0.6))
    # pegs, heel guards, shifter
    for sx in (-1, 1):
        P.append(K.body(f"{name}_heel{sx}", [(0.16, 0.38), (0.28, 0.42), (0.3, 0.55), (0.24, 0.56), (0.16, 0.47)], 0.01, alu, rnd=0.003, smooth=1, x0=sx * 0.16))
        P.append(K.lathe(f"{name}_peg{sx}", [(0.0, 0.0), (0.012, 0.0), (0.013, sx * 0.06), (0.0, sx * 0.062)], (sx * 0.15, 0.2, 0.42), alu, segs=10))
    P.append(K.tube(name + "_shift", [(0.17, 0.12, 0.44), (0.18, 0.0, 0.43), (0.19, -0.04, 0.45)], 0.006, alu, res=2, ow=0.5))
    # ---------- cockpit: screen, lights, dash, bars, mirrors, lines
    scr_m = m("screen", "39405a", gloss=1.4, rim=1.4)
    SCR = [(-0.66, 0.975, 1.0, 0.12), (-0.58, 0.99, 1.08, 0.15), (-0.49, 0.99, 1.135, 0.16), (-0.43, 0.985, 1.12, 0.15)]
    if faired and not wrecked:
        P.append(K.loft(name + "_screen", SCR, scr_m, ang=(18, 162), thick=0.004, e=2.2))
        for sx in (-1, 1):  # twin round headlights in the nose (B1)
            P += lamp(f"{name}_hl{sx}", (sx * 0.068, -0.925, 0.845), 0.052, 0.05, black)
            P += mirror(f"{name}_mir{sx}", (sx * 0.2, -0.6, 1.0), (sx * 0.08, 0.0, 0.035), black, m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2))
        intake = K.loft(name + "_intake", [(-0.94, 0.775, 0.8, 0.05), (-0.9, 0.745, 0.79, 0.1)], m("ink_dark", "0d0c10", rim=0),
                        ang=(215, 325), grow=0.004, e=2.4, steps=1)
        intake["no_outline"] = True
        P.append(intake)
    elif not faired:
        pass
    else:
        P.append(K.loft(name + "_screen", SCR[2:], scr_m, ang=(18, 100), thick=0.004, e=2.2))  # half the screen left
        P += mirror(f"{name}_mir1", (0.2, -0.6, 1.0), (0.08, 0.0, 0.035), black, m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2))
        P.append(K.tube(name + "_cable", [(-0.2, -0.6, 1.0), (-0.24, -0.62, 0.86), (-0.25, -0.6, 0.74)], 0.004, black, res=4, ow=0.5))
        P.append(T.prim("sphere", name + "_mirdang", black, loc=(-0.26, -0.6, 0.72), scale=(0.06, 0.02, 0.035), rot=(0, D(70), 0), sub=1))
    # dash: TFT in a hooded housing, tilted to the rider (graphic only, no numbers)
    dial_m = T.image_mat("gauge_dial", K.gauge_texture("dial"))
    dash = [T.prim("cube", name + "_dashbox", black, loc=(0, -0.485, 1.07 if faired else 1.1), scale=(0.1, 0.02, 0.05), rot=(D(-58), 0, 0), bevel=0.012)]
    for sx in ((-0.047, 0.047) if faired else (0.0,)):
        dl = T.prim("plane", f"{name}_dial{sx}", dial_m, loc=(sx, -0.47, (1.082 if faired else 1.112)), scale=(0.043, 0.043, 1), rot=(D(-58), 0, D(180)))
        dl["no_outline"] = True
        dash.append(dl)
    dash.append(K.lathe(name + "_ign", [(0.0, 0.0), (0.02, 0.0), (0.02, 0.012), (0.0, 0.014)], (0, -0.42, 1.0), alu, segs=16, axis='Z'))
    for sx in (-0.085, 0.085):  # fork caps with preload adjusters
        cp = Vector(top) + Vector((sx, 0, 0))
        dash.append(K.lathe(f"{name}_fcap{sx}", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.014), (0.012, 0.016), (0.012, 0.03), (0.0, 0.03)], tuple(cp), gold, segs=18, axis='Z'))
    hose_m = m("hose", "1a1a1f", rim=0.4)
    for sx in (-1, 1):  # front brake lines: master cylinder -> both calipers
        cal = (sx * 0.075, yF + 0.165 * 0.2, R + 0.165 * 0.82 + 0.02)
        dash.append(K.hose(f"{name}_bline{sx}", [(0.16, -0.4, 0.99), (sx * 0.05, -0.5, 0.93), (sx * 0.1, -0.57, 0.75), (sx * 0.1, yF + 0.12, 0.6), cal], hose_m))
    dash.append(K.hose(name + "_clutch_c", [(-0.16, -0.4, 0.99), (-0.1, -0.46, 0.95), (-0.12, -0.44, 0.8)], hose_m))
    front += dash
    front.append(K.arc_lathe(name + "_ffender", K.fender_prof(R, 0.02, 0.05, crown=0.018), (0, yF, R), redm, 42, 108))
    steer = []
    if faired:
        for sx in (-1, 1):
            g = (sx * 0.25, -0.37, 0.97)
            if wrecked and sx < 0:
                g = (-0.22, -0.28, 0.86)  # bent clip-on
            steer.append(K.tube(f"{name}_bar{sx}", [(sx * 0.09, -0.4, 0.985), g], 0.014, black, res=2, ow=0.6))
            steer += lever_set(f"{name}_lv{sx}", g, sx > 0, alu, chrome)
    else:  # the rebuild: flat bars on risers, one round headlamp, round mirrors
        for sx in (-0.05, 0.05):
            steer.append(K.cyls(f"{name}_riser{sx}", [((sx, -0.41, 1.03), 0.016, 0.03, 'Z')], alu, verts=12))
        steer.append(K.tube(name + "_flatbar", [(-0.36, -0.39, 1.065), (-0.2, -0.41, 1.065), (0.2, -0.41, 1.065), (0.36, -0.39, 1.065)], 0.0115, black, res=4, ow=0.6))
        for sx in (-1, 1):
            steer += lever_set(f"{name}_lv{sx}", (sx * 0.4, -0.38, 1.065), sx > 0, alu, chrome)
            steer += mirror(f"{name}_mir{sx}", (sx * 0.25, -0.4, 1.07), (sx * 0.05, 0.02, 0.15), black, m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2), r=(0.045, 0.045))
        steer += lamp(name + "_hl", (0, -0.66, 0.9), 0.085, 0.1, black)
        for sx in (-1, 1):
            steer.append(K.tube(f"{name}_hlbr{sx}", [(sx * 0.085, -0.58, 0.92), (sx * 0.08, -0.64, 0.9)], 0.008, black, res=2, ow=0.5))
    front += steer
    if partial:  # S59-S62: no front end, no wheels on the bike
        import bpy as _b
        gone = {id(o) for o in front + rw if o is not None}
        P = [o for o in P if o is not None and id(o) not in gone]
        for o in front + rw:
            if o is not None:
                _b.data.objects.remove(o, do_unlink=True)
        front, rw = [], []
        st = m("stand", "2a2c33", gloss=0.3)
        P.append(T.prim("cube", name + "_stand_r", st, loc=(0, 0.62, 0.15), scale=(0.2, 0.05, 0.15), bevel=0.01))
        P.append(T.prim("cube", name + "_stand_f", st, loc=(0, -0.45, 0.17), scale=(0.18, 0.05, 0.17), bevel=0.01))
        P.append(T.prim("cube", name + "_crate", m("crate", "6a5038"), loc=(0, 0.0, 0.1), scale=(0.16, 0.2, 0.1), bevel=0.01))
        for k, (wx, wy) in enumerate(((0.95, 0.5), (-0.95, -0.2))):  # wheels lying on the floor / leaning
            Mw = mats(rim="16151a", hub="2b2b31")
            for o in K.wheel(f"{name}_loose{k}", 0.0, 0.31, 0.06 if k else 0.075, "y3", Mw, disc_sides=(1,), disc_r=0.13):
                if o.type == 'MESH':
                    o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -0.31)))
                    o.rotation_euler = (0, D(90 if k == 0 else 12), D(20 * k))
                    o.location = (wx, wy, 0.08 if k == 0 else 0.31)
                P.append(o)
    else:
        P += front
    # ---------- sticker (she puts it on his tank)
    if sticker_level is not None:
        P.append(tank_sticker(tank, level=sticker_level))
    _ow([o for o in P if o is not None and o.name.endswith(("_tire",))], 1.0)
    if wrecked:
        # front end turned hard over at the steering head, as bikes lie after a fall
        pivot = Vector((0, -0.4, 0.95))
        ax = (Vector(top) - Vector((0, yF, R))).normalized()
        import mathutils
        Rm = mathutils.Matrix.Translation(pivot) @ mathutils.Matrix.Rotation(D(32), 4, ax) @ mathutils.Matrix.Translation(-pivot)
        import bpy as _b
        _b.context.view_layer.update()
        for o in front:
            if o is not None:
                o.matrix_world = Rm @ o.matrix_world
    root = _root(name, [p for p in P if p is not None])
    if faired:
        mounts = dict(seat=Vector((0, 0.24, 0.84)), grips=Vector((0.25, -0.37, 0.97)), pegs=Vector((0.16, 0.2, 0.42)), pose="ride_sport")
    else:
        mounts = dict(seat=Vector((0, 0.2, 0.84)), grips=Vector((0.4, -0.38, 1.065)), pegs=Vector((0.16, 0.2, 0.42)), pose="ride_cruiser")
    return root, mounts


def rebuild(name="rebuild", sticker_level=3, partial=False):
    """THE REBUILD: his own superbike stripped to an upright naked bike (replaces the cruiser)."""
    r, mo = superbike(name, sticker_level=None if partial else sticker_level, faired=False, partial=partial, wear=0.45)
    return r, mo


def wreck(name="wreck"):
    """The superbike lying on its right (+X) side after the crash, front turned
    over, nose torn, gouged paint. Shards and a fluid stain around it."""
    import bpy
    inner, _ = superbike(name + "_bike", wrecked=True)
    inner.rotation_euler = (0, D(78), 0)
    kids = [c for c in inner.children_recursive]
    mz = _bbox_minz(kids)
    inner.location = (0, 0, -mz - 0.005)
    root = T.empty(name)
    inner.parent = root
    rnd = random.Random(11)
    P = []
    import bpy as _b
    pal = [_b.data.materials.get(name + "_bike_paint"), m("sb_black", "16151a", gloss=0.3), m("shard_white", "ece6da", gloss=0.6)]
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.45, 1.0)
        cx, cy = math.cos(a) * rr * 1.0 - 0.1, math.sin(a) * rr * 0.6 - 0.2
        pts = [(cx + math.cos(t) * rnd.uniform(0.02, 0.08), cy + math.sin(t) * rnd.uniform(0.02, 0.08)) for t in [k * 2 * math.pi / 6 for k in range(6)]]
        sh = K.flat(f"{name}_shard{i}", pts, pal[i % 3] or pal[1], z=0.0, thick=0.008)
        sh["ow"] = 0.5
        P.append(sh)
    # glass crumbs
    P.append(K.boxes(name + "_glass", [((rnd.uniform(-0.9, 0.6), rnd.uniform(-0.8, 0.2), 0.004), (0.008, 0.006, 0.003), (0, 0, rnd.uniform(0, 3))) for _ in range(40)],
                     m("glass_bits", "bfd6e6", gloss=1.2, rim=1.5)))
    P[-1]["no_outline"] = True
    # fluid stain (flat, dark, glossy, no outline)
    st = []
    for k in range(32):
        t = 2 * math.pi * k / 32
        st.append((0.15 + math.cos(t) * (0.42 + 0.1 * math.sin(t * 5)), 0.1 + math.sin(t) * (0.28 + 0.07 * math.cos(t * 3))))
    stain = K.flat(name + "_stain", st, m("stain", "0b0a0f", gloss=1.2, rim=0.0), z=0.0, thick=0.002)
    stain["no_outline"] = True
    P.append(stain)
    for p in P:
        p.parent = root
    return root, dict(seat=Vector((0, 0, 0)), grips=Vector((0, 0, 0)), pegs=Vector((0, 0, 0)), pose=None)


# ------------------------------------------------------------------ bobber (hers)
def bobber(name="bobber", wear=0.05):
    P = []
    R = 0.32
    yF, yR = -0.72, 0.68
    M = mats(tire="171518", rim="121116", hub="121116")
    blk = m("bb_black", "121116", gloss=1.0)
    chrome = M["chrome"]
    leather = m("leather_brown", "6a4128", gloss=0.25)
    eng = m("engine_dsilver", "8a8d95", gloss=0.7)
    # two-tone tank: cream panel with orange pinstripe (her race-jacket colours)
    tk = [(-0.46, 0.9), (-0.38, 1.06), (-0.16, 1.1), (0.04, 1.02), (0.02, 0.88), (-0.4, 0.84)]
    tkw = [0.16, 0.24, 0.26, 0.2, 0.16, 0.16]
    L = {k: K.Mask(BOX) for k in ("cream", "orange", "wear")}
    panel = [(-0.4, 0.93), (-0.32, 1.03), (-0.16, 1.06), (-0.02, 1.0), (-0.02, 0.92), (-0.2, 0.9)]
    L["cream"].poly(panel, smooth=2)
    L["orange"].poly(panel, smooth=2)
    L["orange"].grow(0.008)
    L["orange"].line([(-0.38, 0.87), (0.0, 0.865)], 0.004)
    fender_pts = [(yR + math.sin(t) * (R + 0.06), R + math.cos(t) * (R + 0.06)) for t in [x * 0.2 for x in range(-1, 9)]]
    fender_pts += [(yR + math.sin(t) * (R + 0.025), R + math.cos(t) * (R + 0.025)) for t in [x * 0.2 for x in range(8, -2, -1)]]
    L["orange"].line([(yR + math.sin(t) * (R + 0.045), R + math.cos(t) * (R + 0.045)) for t in [x * 0.1 for x in range(-2, 15)]], 0.004)
    L["wear"].wear([tk, fender_pts], wear, seed=5, scratches=6)
    lay = [(L["orange"].save(f"{name}_orange"), C("e8782a"), 'MIX'), (L["cream"].save(f"{name}_cream"), C("efe3c8"), 'MIX'),
           (L["wear"].save(f"{name}_wear"), C("9a9690"), 'MIX')]
    paint = K.livery(f"{name}_paint", C("121116"), lay, BOX, gloss=1.0)
    P += K.wheel(name + "_fw", yF, R, 0.072, "wire", M, disc_sides=(-1,), disc_r=0.11, caliper_mat=blk, tread=True)
    P += K.wheel(name + "_rw", yR, R, 0.085, "wire", M, disc_sides=(1,), disc_r=0.1, caliper_mat=blk, tread=True)
    top = (0, yF + 0.3, 1.0)
    P += fork(name, (0, yF, R), top, 0.075, 0.019, 0.024, chrome, blk, blk, split=0.42, clamps=(0.78, 1.0), foot=blk)
    # rubber fork gaiters
    for sx in (-0.075, 0.075):
        a, t = Vector((sx, yF, R)), Vector((sx, top[1], top[2]))
        P.append(K.tube(f"{name}_gaiter{sx}", [a.lerp(t, 0.25), a.lerp(t, 0.42)], [0.024, 0.026], m("rubber", "1b1a1d", rim=0.4), res=2, ow=0.6))
    # hardtail frame (twin tubes) + backbone
    for sx in (-0.07, 0.07):
        P.append(K.tube(f"{name}_frame{sx}", [(sx, -0.42, 0.95), (sx, -0.1, 0.86), (sx, 0.22, 0.7), (sx, 0.45, 0.42), (sx, yR, R)], 0.022, blk, res=3, ow=0.7))
        P.append(K.tube(f"{name}_down{sx}", [(sx, -0.42, 0.92), (sx, -0.38, 0.3), (sx, 0.05, 0.2), (sx, 0.4, 0.26), (sx, yR, R)], 0.022, blk, res=3, ow=0.7))
    P.append(K.cyls(name + "_neck", [((0, -0.43, 0.94), 0.035, 0.06, 'Z')], blk))
    # parallel twin: round cases (both sides), finned barrels + heads, carbs
    P.append(K.body(name + "_crank", [(-0.3, 0.42), (-0.22, 0.28), (0.0, 0.24), (0.14, 0.3), (0.16, 0.44), (-0.02, 0.5), (-0.26, 0.5)], 0.24, eng, rnd=0.03))
    for sx in (-1, 1):
        P.append(K.lathe(f"{name}_case{sx}", [(0.0, 0.0), (0.1, 0.0), (0.105, sx * 0.012), (0.085, sx * 0.03), (0.0, sx * 0.034)], (sx * 0.12, -0.1, 0.36), m("alu_pol", "c9ccd2", gloss=1.0), segs=40))
        P.append(K.bolts(f"{name}_caseb{sx}", (sx * 0.152, -0.1, 0.36), 0.088, 8, 0.005, chrome))
        P.append(K.lathe(f"{name}_case2{sx}", [(0.0, 0.0), (0.06, 0.0), (0.064, sx * 0.01), (0.05, sx * 0.022), (0.0, sx * 0.024)], (sx * 0.12, 0.08, 0.34), m("alu_pol", "c9ccd2", gloss=1.0), segs=32))
    fin = []
    for k in range(12):
        a = k * 0.014
        fin += [(0.07, a), (0.092, a + 0.002), (0.092, a + 0.008), (0.07, a + 0.01)]
    fin = [(0.0, 0.0)] + fin + [(0.0, fin[-1][1])]
    for sx in (-0.05, 0.05):
        b = K.lathe(f"{name}_barrel{sx}", fin, (0, 0, 0), eng, segs=28, axis='Z')
        b.location = (sx, -0.12, 0.47)
        b.rotation_euler = (D(-12), 0, 0)
        b.scale = (0.7, 1, 1)
        b["ow"] = 0.6
        P.append(b)
    P.append(K.body(name + "_head", [(-0.23, 0.62), (-0.02, 0.62), (0.0, 0.72), (-0.21, 0.74)], 0.22, eng, rnd=0.025))
    for k in range(4):
        P.append(K.boxes(f"{name}_hfin{k}", [((0, -0.115 + 0.0, 0.645 + k * 0.022), (0.12, 0.115, 0.004), (D(-5), 0, 0))], eng))
        P[-1]["ow"] = 0.4
    P.append(K.body(name + "_rocker", [(-0.2, 0.735), (-0.02, 0.715), (-0.03, 0.77), (-0.18, 0.78)], 0.16, m("alu_pol", "c9ccd2", gloss=1.0), rnd=0.015))
    for sx in (-1, 1):
        P.append(K.lathe(f"{name}_carb{sx}", [(0.0, 0.0), (0.028, 0.0), (0.03, 0.06), (0.04, 0.07), (0.04, 0.1), (0.0, 0.1)], (sx * 0.06, -0.01, 0.66), chrome, segs=20, axis='Y'))
    # oil tank + battery box under the seat
    P.append(K.lathe(name + "_oil", [(0.0, -0.08), (0.06, -0.08), (0.065, -0.07), (0.065, 0.07), (0.06, 0.08), (0.0, 0.08)], (0, 0.3, 0.52), blk, segs=24))
    P.append(T.prim("cube", name + "_batt", blk, loc=(0, 0.2, 0.36), scale=(0.07, 0.06, 0.06), bevel=0.012))
    # tank + cap
    tank = K.loft(name + "_tank", [(-0.47, 0.9, 0.96, 0.07), (-0.4, 0.87, 1.05, 0.11), (-0.26, 0.86, 1.1, 0.13), (-0.1, 0.86, 1.08, 0.125), (0.0, 0.87, 1.02, 0.1), (0.04, 0.89, 0.95, 0.07)], paint, e=2.4)
    P.append(tank)
    P.append(K.lathe(name + "_cap", [(0.0, 0.0), (0.028, 0.0), (0.028, 0.014), (0.0, 0.016)], (0.0, -0.2, 1.09), chrome, segs=20, axis='Z'))
    # sprung solo seat
    P.append(K.body(name + "_seat", [(0.0, 0.79), (0.1, 0.82), (0.28, 0.835), (0.3, 0.8), (0.2, 0.77), (0.02, 0.765)], [0.16, 0.24, 0.28, 0.24, 0.24, 0.16], leather, rnd=0.03))
    P.append(K.tube(name + "_stitch", [(0.135 * s, y, 0.83) for s, y in ((1, 0.06), (1, 0.18), (1, 0.27))], 0.002, m("stitch", "e8c99a", rim=0), res=2, ow=0.0))
    P[-1]["no_outline"] = True
    for sx in (-0.07, 0.07):
        P.append(K.spring(f"{name}_spring{sx}", (sx, 0.27, 0.62), (sx, 0.27, 0.77), 0.017, 6, 0.004, chrome))
    # bobbed rear fender + struts + tail light
    P.append(K.arc_lathe(name + "_fender", K.fender_prof(R, 0.035, 0.11, crown=0.03, skirt=0.035, t=0.006), (0, yR, R), paint, 22, 168, segs=44))
    P.append(K.arc_lathe(name + "_ffender", K.fender_prof(R, 0.03, 0.075, crown=0.02, skirt=0.02, t=0.005), (0, yF, R), blk, 52, 128, segs=30))
    hose_m = m("hose", "1a1a1f", rim=0.4)
    P.append(K.hose(name + "_bline", [(0.28, -0.38, 1.05), (0.1, -0.47, 0.98), (-0.09, -0.56, 0.75), (-0.1, yF + 0.08, 0.5), (-0.1, yF + 0.02, R + 0.1)], hose_m))
    P.append(K.hose(name + "_clutch_c", [(-0.28, -0.38, 1.05), (-0.12, -0.46, 0.96), (-0.08, -0.4, 0.75), (-0.12, -0.2, 0.45)], hose_m))
    P.append(K.hose(name + "_throttle", [(0.33, -0.34, 1.05), (0.15, -0.44, 0.98), (0.06, -0.2, 0.75), (0.06, 0.0, 0.66)], hose_m, r=0.0035))
    for sx in (-1, 1):  # headlamp ears on the fork
        P.append(K.tube(f"{name}_ear{sx}", [(sx * 0.075, yF + 0.27, 0.93), (sx * 0.06, yF + 0.2, 0.9)], 0.008, blk, res=2, ow=0.5))
    for sx in (-0.1, 0.1):
        P.append(K.tube(f"{name}_strut{sx}", [(sx * 1.05, yR, R), (sx * 1.05, yR + 0.1, R + 0.3)], 0.009, blk, res=2, ow=0.6))
    P.append(K.lathe(name + "_tail", [(0.0, 0.0), (0.024, 0.0), (0.02, 0.025), (0.0, 0.028)], (0, yR + 0.29, 0.585), m("taillight", "ff2a3a", emit=1.0, rim=0), segs=16, axis='Y'))
    P += plate(name + "_plate", yR + 0.25, 0.42, blk, tilt=0)
    # headlight, drag bars, levers, small speedo, mirror
    P += lamp(name + "_hl", (0, yF + 0.17, 0.88), 0.075, 0.09, chrome)
    for sx in (-1, 1):
        P.append(K.tube(f"{name}_bar{sx}", [(0, -0.43, 1.02), (sx * 0.15, -0.44, 1.04), (sx * 0.3, -0.37, 1.05)], 0.012, blk, res=3, ow=0.6))
        P += lever_set(f"{name}_lv{sx}", (sx * 0.35, -0.36, 1.05), False, chrome, chrome)
        P.append(K.lathe(f"{name}_peg{sx}", [(0.0, 0.0), (0.013, 0.0), (0.014, sx * 0.07), (0.0, sx * 0.072)], (sx * 0.15, -0.02, 0.33), m("rubber", "1b1a1d", rim=0.4), segs=10))
    P.append(K.lathe(name + "_speedo", [(0.0, 0.0), (0.035, 0.0), (0.035, 0.03), (0.0, 0.03)], (0.0, -0.44, 1.05), chrome, segs=20, axis='Z'))
    dial = T.prim("plane", name + "_dial", T.image_mat("gauge_dial", K.gauge_texture("dial")), loc=(0, -0.44, 1.0815), scale=(0.032, 0.032, 1), rot=(D(-20), 0, D(180)))
    dial["no_outline"] = True
    P.append(dial)
    P += mirror(name + "_mir", (-0.24, -0.4, 1.05), (-0.03, 0.02, 0.16), blk, m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2), r=(0.035, 0.035))
    # exhaust: two upswept peashooters, both on the left (+X); chain on the show side
    for k, z in enumerate((0.3, 0.24)):
        P.append(K.tube(f"{name}_pipe{k}", [(0.06 + 0.04 * k, -0.2, 0.62 - k * 0.04), (0.14, -0.26, 0.4), (0.18, 0.05, z), (0.18, 0.55, z + 0.08), (0.18, 0.78, z + 0.13)],
                        0.022, chrome, res=5, ow=0.8))
        P.append(K.cyls(f"{name}_ptip{k}", [((0.18, 0.79, z + 0.135), 0.017, 0.01, 'Y')], m("ink_dark", "0d0c10", rim=0)))
        P[-1]["no_outline"] = True
    cx = -0.15
    P += K.sprocket(name + "_spf", 0.08, 0.34, 0.045, 15, cx, blk)
    P += K.sprocket(name + "_spr", yR, R, 0.1, 40, cx, chrome)
    P += K.chain(name + "_chain", (0.08, 0.34, 0.05), (yR, R, 0.105), cx, m("chain", "4a4a52", gloss=0.6))
    root = _root(name, P)
    mounts = dict(seat=Vector((0, 0.16, 0.82)), grips=Vector((0.35, -0.36, 1.05)), pegs=Vector((0.18, -0.02, 0.33)), pose="ride_bobber")
    return root, mounts


# ------------------------------------------------------------------ cruiser (rebuilt)
def cruiser(name="cruiser", sticker_level=3):
    """His rebuilt bike. Long, low, raked; the old red tank (gouged) + worn sticker,
    olive tins, V-twin, bedroll on the rack: built for distance."""
    P = []
    R = 0.33
    yF, yR = -0.9, 0.695  # 1595 mm wheelbase (Director's spec for the classic cruiser)
    M = mats(tire="171518", rim="17161b", hub="2a2a30")
    blk = m("cr_black", "17161b", gloss=0.5)
    chrome = M["chrome"]
    eng = m("engine_silver", "a7a9b0", gloss=0.7)
    # olive tins livery: cream pinstripe, chips, road grime
    def ring(yc, r0, r1, a0, a1, n=24):  # fender skirt silhouette in side view (angles: 0 = front, 90 = top)
        o = [(yc - math.cos(D(a0 + (a1 - a0) * k / n)) * r1, R + math.sin(D(a0 + (a1 - a0) * k / n)) * r1) for k in range(n + 1)]
        i = [(yc - math.cos(D(a0 + (a1 - a0) * k / n)) * r0, R + math.sin(D(a0 + (a1 - a0) * k / n)) * r0) for k in range(n, -1, -1)]
        return o + i
    RFA, FFA = (18, 178), (28, 152)
    rf = ring(yR, R - 0.03, R + 0.08, *RFA)
    ff = ring(yF, R - 0.02, R + 0.06, *FFA)
    Lo = {k: K.Mask(BOX) for k in ("cream", "wear", "grime")}
    Lo["cream"].line(ring(yR, R + 0.012, R + 0.012, 24, 172)[:25], 0.005)
    Lo["cream"].line(ring(yF, R + 0.012, R + 0.012, 34, 146)[:25], 0.005)
    Lo["wear"].wear([rf, ff], 0.45, seed=8, scratches=20)
    Lo["grime"].wear([rf, ff], 0.0, seed=9)
    Lo["grime"].poly([(1.0, 0.38), (1.15, 0.38), (1.15, 0.5), (0.95, 0.48)])
    Lo["grime"].poly([(yF - 0.32, 0.38), (yF - 0.12, 0.38), (yF - 0.18, 0.5), (yF - 0.32, 0.46)])
    olive = K.livery(f"{name}_olive", C("4a4e40"), [(Lo["cream"].save(f"{name}_cream"), C("e9dcc0"), 'MIX'), (Lo["wear"].save(f"{name}_owear"), C("8d8676"), 'MIX'),
                                                    (Lo["grime"].save(f"{name}_grime"), C("8a7f72"), 'MULTIPLY')], BOX, gloss=0.35)
    # the old tank: superbike scheme moved to the cruiser's tank seat, heavily worn + the crash gouge
    dy, dz = -0.13, -0.02
    tk = [(y + dy, z + dz) for y, z in [(-0.43, 0.95), (-0.35, 1.06), (-0.2, 1.1), (-0.04, 1.08), (0.08, 1.01), (0.14, 0.92), (0.0, 0.86), (-0.3, 0.87)]]
    Lt = {k: K.Mask(BOX) for k in ("white", "gold", "black", "seam", "wear")}
    paint_tank(Lt, dy, dz)
    Lt["wear"].wear([tk], 0.6, seed=12, scratches=26)
    for k in range(4):  # the gouge from the crash
        Lt["wear"].line([(-0.6 + k * 0.012, 0.99 - k * 0.012), (-0.45, 0.985 - k * 0.01), (-0.3, 0.95 - k * 0.012)], 0.004 - k * 0.0006, smooth=1)
    red = K.livery(f"{name}_tank", C("b81e2a"), [(Lt["gold"].save(f"{name}_tgold"), C("d9a03a"), 'MIX'), (Lt["black"].save(f"{name}_tblack"), C("16151a"), 'MIX'),
                                                   (Lt["seam"].save(f"{name}_tseam"), C("4a0a12"), 'MIX'), (Lt["wear"].save(f"{name}_twear"), C("cfc8bc"), 'MIX')], BOX, gloss=0.7)
    P += K.wheel(name + "_fw", yF, R, 0.07, "wire", M, disc_sides=(-1,), disc_r=0.14, caliper_mat=blk)
    P += K.wheel(name + "_rw", yR, R, 0.09, "wire", M, disc_sides=(1,), disc_r=0.13, caliper_mat=blk, tread=True)
    top = (0, yF + 0.5, 1.02)
    P += fork(name, (0, yF, R), top, 0.085, 0.024, 0.03, chrome, chrome, chrome, split=0.4, clamps=(0.72, 0.95), foot=blk)
    # frame: double cradle, rear loop over the wheel; swingarm + twin shocks (classic)
    for sx in (-0.08, 0.08):
        P.append(K.tube(f"{name}_frame{sx}", [(sx, -0.5, 0.98), (sx, -0.05, 0.86), (sx, 0.3, 0.66), (sx * 1.35, 0.62, 0.7), (sx * 1.35, 0.9, 0.66)], 0.022, blk, res=3, ow=0.7))
        P.append(K.tube(f"{name}_down{sx}", [(sx, -0.5, 0.94), (sx, -0.44, 0.28), (sx, 0.1, 0.22), (sx, 0.27, 0.3), (sx, 0.3, 0.66)], 0.022, blk, res=3, ow=0.7))
        P.append(K.tube(f"{name}_sarm{sx}", [(sx * 1.4, 0.27, 0.33), (sx * 1.45, yR, R)], 0.02, blk, res=2, ow=0.7))
        sxx = sx * 1.7
        P.append(K.spring(f"{name}_shk{sx}", (sxx, yR - 0.06, R + 0.06), (sxx, 0.56, 0.66), 0.03, 8, 0.0055, chrome))
        P.append(K.tube(f"{name}_shkb{sx}", [(sxx, yR - 0.065, R + 0.04), (sxx, 0.555, 0.68)], 0.016, blk, res=2, ow=0.5))
        for e_ in ((sxx, yR - 0.065, R + 0.04), (sxx, 0.555, 0.68)):
            P.append(K.cyls(f"{name}_shkeye{sx}{e_[1]}", [(e_, 0.02, 0.012, 'X')], chrome, verts=12))
    P.append(K.cyls(name + "_pivot", [((0, 0.27, 0.33), 0.022, 0.15, 'X')], chrome, verts=14))
    P.append(K.cyls(name + "_neck", [((0, -0.5, 0.96), 0.038, 0.07, 'Z')], blk))
    # V-twin: crankcase, two finned barrels at 45 deg, heads, pushrods, air cleaner
    P.append(K.body(name + "_crank", [(-0.3, 0.42), (-0.22, 0.26), (0.02, 0.22), (0.16, 0.28), (0.18, 0.42), (-0.02, 0.48), (-0.24, 0.48)], 0.24, eng, rnd=0.03))
    fin = []
    for k in range(13):
        a = k * 0.015
        fin += [(0.07, a), (0.1, a + 0.003), (0.1, a + 0.009), (0.07, a + 0.012)]
    fin = [(0.0, 0.0)] + fin + [(0.0, fin[-1][1])]
    for k, (ang, y0) in enumerate(((-24, -0.14), (24, 0.02))):
        b = K.lathe(f"{name}_barrel{k}", fin, (0, 0, 0), eng, segs=28, axis='Z')
        b.location = (0, y0, 0.44)
        b.rotation_euler = (D(ang), 0, 0)
        b["ow"] = 0.6
        P.append(b)
        hy = y0 + math.sin(D(-ang)) * 0.0 + (-0.09 if k == 0 else 0.09)
        P.append(T.prim("cube", f"{name}_head{k}", eng, loc=(0, hy, 0.66), scale=(0.1, 0.075, 0.045), rot=(D(ang), 0, 0), bevel=0.02))
        P.append(T.prim("cube", f"{name}_rock{k}", chrome, loc=(0, hy, 0.715), scale=(0.08, 0.06, 0.025), rot=(D(ang), 0, 0), bevel=0.015))
        P[-1]["ow"] = 0.6
    for k in range(2):
        P.append(K.tube(f"{name}_pushrod{k}", [(-0.05, -0.03 + k * 0.02, 0.4), (-0.05, -0.06 + k * 0.05, 0.66)], 0.008, chrome, res=2, ow=0.5))
    P.append(K.lathe(name + "_air", [(0.0, 0.0), (0.1, 0.0), (0.105, -0.015), (0.09, -0.045), (0.0, -0.05)], (-0.13, -0.04, 0.6), chrome, segs=36))
    P.append(K.bolts(name + "_airb", (-0.18, -0.04, 0.6), 0.0, 1, 0.012, chrome))
    # primary + belt on the left, covers on the right
    P.append(K.body(name + "_primary", [(-0.1, 0.36), (0.02, 0.24), (0.36, 0.26), (0.42, 0.34), (0.34, 0.42), (0.0, 0.46)], 0.03, chrome, rnd=0.012, x0=0.16))
    P.append(K.lathe(name + "_cam", [(0.0, 0.0), (0.06, 0.0), (0.064, -0.012), (0.05, -0.025), (0.0, -0.026)], (-0.13, 0.08, 0.36), chrome, segs=28))
    P.append(K.tube(name + "_belt", [(0.16, 0.36, 0.34), (0.16, yR, R + 0.13)], 0.012, m("belt", "1b1a1e", rim=0.3), res=2, ow=0.5))
    P.append(K.lathe(name + "_pulley", K.rounded_rect_prof(0.02, 0.15, -0.012, 0.012, 0.3), (0.16, yR, R), chrome, segs=40))
    # the old red tank
    tank = tank_loft(name + "_tankbody", red, dy, dz)
    P.append(tank)
    P.append(K.lathe(name + "_cap", [(0.0, 0.0), (0.035, 0.0), (0.035, 0.012), (0.0, 0.014)], (0, -0.27, 1.075), m("alu", "a3a6ae", gloss=0.8), segs=24, axis='Z'))
    st = tank_sticker(tank, dy, dz, level=sticker_level) if sticker_level is not None else None
    if st:
        P.append(st)
    # seat (2-up step seat, stitched), rack + bedroll
    P.append(K.body(name + "_seat", [(-0.08, 0.76), (0.02, 0.8), (0.22, 0.79), (0.3, 0.84), (0.42, 0.84), (0.46, 0.79), (0.3, 0.72), (-0.04, 0.7)],
                    [0.22, 0.3, 0.34, 0.26, 0.24, 0.22, 0.26, 0.22], m("leather_black", "241f1c", gloss=0.2), rnd=0.035))
    P.append(K.tube(name + "_stitch", [(-0.15, 0.0, 0.785), (-0.17, 0.12, 0.79), (-0.15, 0.24, 0.79)], 0.002, m("stitch", "b9a888", rim=0), res=2, ow=0.0))
    P[-1]["no_outline"] = True
    for sx in (-0.12, 0.12):
        P.append(K.tube(f"{name}_rack{sx}", [(sx, 0.45, 0.78), (sx, 0.7, 0.86), (sx, 0.86, 0.86)], 0.009, chrome, res=2, ow=0.6))
        P.append(K.tube(f"{name}_rstrut{sx}", [(sx * 1.1, 0.84, 0.86), (sx * 1.15, 0.9, 0.68)], 0.009, chrome, res=2, ow=0.6))
    roll = K.lathe(name + "_roll", [(0.0, -0.2), (0.085, -0.2), (0.095, -0.18), (0.095, 0.18), (0.085, 0.2), (0.0, 0.2)], (0, 0.72, 0.95), m("canvas", "8a7a5a", rim=0.6), segs=28)
    P.append(roll)
    for sx in (-0.12, 0.12):
        P.append(K.lathe(f"{name}_strap{sx}", K.rounded_rect_prof(0.093, 0.1, sx - 0.012, sx + 0.012, 0.3), (0, 0.72, 0.95), m("strap", "3a2a1e", rim=0.4), segs=28))
        P[-1]["no_outline"] = True
    # fenders, oil tank, footboards, bars, lights
    P.append(K.arc_lathe(name + "_fender", K.fender_prof(R, 0.045, 0.135, crown=0.035, skirt=0.07, t=0.007), (0, yR, R), olive, *RFA, segs=48))
    P.append(K.arc_lathe(name + "_ffender", K.fender_prof(R, 0.035, 0.09, crown=0.025, skirt=0.05, t=0.006), (0, yF, R), olive, *FFA, segs=40))
    for sx in (-1, 1):  # fender rails + front fender stays
        P.append(K.tube(f"{name}_frail{sx}", [(sx * 0.15, yR - 0.15, 0.66), (sx * 0.15, yR + 0.25, 0.62), (sx * 0.15, yR + 0.36, 0.44)], 0.008, chrome, res=3, ow=0.5))
    hose_m = m("hose", "1a1a1f", rim=0.4)
    P.append(K.hose(name + "_bline", [(0.33, -0.42, 1.1), (0.15, -0.52, 1.02), (-0.08, -0.62, 0.8), (-0.1, yF + 0.1, 0.55), (-0.1, yF + 0.03, R + 0.14)], hose_m))
    P.append(K.hose(name + "_clutch_c", [(-0.33, -0.42, 1.1), (-0.15, -0.5, 1.0), (-0.1, -0.45, 0.75), (-0.12, -0.2, 0.42)], hose_m))
    P.append(K.hose(name + "_throttle", [(0.4, -0.37, 1.1), (0.2, -0.47, 1.02), (0.06, -0.3, 0.8), (0.0, -0.05, 0.62)], hose_m, r=0.0035))
    P.append(K.lathe(name + "_oil", [(0.0, -0.09), (0.07, -0.09), (0.075, -0.08), (0.075, 0.08), (0.07, 0.09), (0.0, 0.09)], (0, 0.32, 0.5), olive, segs=24))
    for sx in (-1, 1):
        P.append(K.body(f"{name}_board{sx}", [(-0.56, 0.31), (-0.28, 0.31), (-0.27, 0.33), (-0.55, 0.335)], 0.12, blk, rnd=0.006, smooth=1, x0=sx * 0.26))
        P.append(K.boxes(f"{name}_ribs{sx}", [((sx * 0.26, -0.42 + 0.0, 0.337), (0.055, 0.004, 0.003), (0, 0, 0))] +
                         [((sx * 0.26, -0.52 + k * 0.03, 0.337), (0.055, 0.004, 0.003), (0, 0, 0)) for k in range(8)], m("rubber", "1b1a1d", rim=0.4)))
        P[-1]["no_outline"] = True
        P.append(K.tube(f"{name}_bar{sx}", [(sx * 0.03, -0.6, 1.06), (sx * 0.27, -0.6, 1.14), (sx * 0.38, -0.42, 1.1)], 0.014, chrome, res=3, ow=0.7))
        P += lever_set(f"{name}_lv{sx}", (sx * 0.41, -0.38, 1.1), False, chrome, chrome)
        P += mirror(f"{name}_mir{sx}", (sx * 0.28, -0.52, 1.12), (sx * 0.06, 0.03, 0.12), chrome, m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2), r=(0.04, 0.04))
        P += blinker(f"{name}_blf{sx}", (sx * 0.14, -0.74, 0.86), chrome)
        P += blinker(f"{name}_blr{sx}", (sx * 0.15, 1.0, 0.6), chrome)
    P.append(K.tube(name + "_heel", [(-0.27, -0.62, 0.36), (-0.27, -0.5, 0.44)], 0.008, chrome, res=2, ow=0.5))
    P += lamp(name + "_hl", (0, -0.66, 0.9), 0.1, 0.12, chrome, visor=blk)
    for sx in (-0.1, 0.1):
        P.append(K.tube(f"{name}_hlbr{sx}", [(sx, -0.6, 0.86), (sx, -0.52, 0.86)], 0.008, chrome, res=2, ow=0.5))
    P.append(K.lathe(name + "_speedo", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.035), (0.0, 0.035)], (0.0, -0.6, 1.08), chrome, segs=24, axis='Z'))
    dial = T.prim("plane", name + "_dial", T.image_mat("gauge_dial", K.gauge_texture("dial")), loc=(0, -0.6, 1.1165), scale=(0.046, 0.046, 1), rot=(D(-20), 0, D(180)))
    dial["no_outline"] = True
    P.append(dial)
    P.append(K.lathe(name + "_tail", [(0.0, 0.0), (0.035, 0.0), (0.03, 0.03), (0.0, 0.034)], (0, 1.035, 0.61), m("taillight", "ff2a3a", emit=1.0, rim=0), segs=16, axis='Y'))
    P += plate(name + "_plate", 1.08, 0.44, blk, tilt=10)
    # twin staggered pipes on the show side, with heat shields
    for k in range(2):
        pts = [(-0.06, -0.2 + k * 0.2, 0.6 - k * 0.04), (-0.18, -0.24 + k * 0.18, 0.4 - k * 0.04), (-0.2, 0.15, 0.3 - k * 0.06), (-0.2, 0.95, 0.34 - k * 0.07)]
        P.append(K.tube(f"{name}_pipe{k}", pts, 0.03, chrome, res=5, ow=0.8))
        P.append(K.tube(f"{name}_shield{k}", [(-0.23, -0.17 + k * 0.17, 0.38 - k * 0.06), (-0.225, 0.05 + k * 0.1, 0.3 - k * 0.06)], 0.022, chrome, res=2, ow=0.6))
        P.append(K.cyls(f"{name}_ptip{k}", [((-0.2, 0.96, 0.34 - k * 0.07), 0.024, 0.01, 'Y')], m("ink_dark", "0d0c10", rim=0)))
        P[-1]["no_outline"] = True
    root = _root(name, P)
    mounts = dict(seat=Vector((0, 0.08, 0.76)), grips=Vector((0.41, -0.38, 1.1)), pegs=Vector((0.26, -0.42, 0.33)), pose="ride_cruiser")
    return root, mounts


# ------------------------------------------------------------------ her naked bike (B2)
def her_naked(name="her_naked", wear=0.04):
    """Her naked superbike, from blueprint B2 / detail B2d: 2110 long, 1480
    wheelbase, 1080 tall, seat 810, 800 wide bars, 17-inch five-spoke wheels.
    Short and muscular: big high rounded tank with knee cut-outs right behind the
    round headlamp, seat stepping up into a short upswept tail that ends over
    the rear axle, twin under-tail cans. Matte black, a GOLD TRELLIS (the only
    gold on any bike) wrapping the L-twin, single-sided swingarm. No logos."""
    P = []
    R = 0.31
    yF, yR = -0.74, 0.74
    M = mats(tire="151417", rim="141317", hub="1d1c22")
    gold = m("trellis_gold", "d6a23a", gloss=0.6)
    matte = m("her_matte", "141317", gloss=0.1, rim=0.7)
    blk = m("her_satin", "0c0b0f", gloss=0.25)
    dark = m("engine_dark", "2a2a31", gloss=0.4)
    fins = m("her_fins", "8a8d95", gloss=0.5)
    alu = m("alu", "a3a6ae", gloss=0.8)
    chrome = M["chrome"]
    # tank livery: matte black, knee cut-outs as darker satin panels, a grey cut line
    L = {k: K.Mask(BOX) for k in ("panel", "seam", "wear")}
    L["panel"].poly([(-0.2, 0.84), (0.06, 0.83), (0.1, 0.9), (-0.02, 0.95), (-0.16, 0.93)], smooth=2)
    L["seam"].line([(-0.47, 0.96), (-0.26, 1.04), (0.04, 1.0)], 0.003, smooth=1)
    L["wear"].wear([[(-0.5, 0.86), (0.12, 0.83), (0.12, 1.08), (-0.5, 1.08)]], wear, seed=31, scratches=4)
    paint = K.livery(name + "_paint", C("17161a"), [(L["panel"].save(name + "_panel"), C("08080a"), 'MIX'),
                                                    (L["seam"].save(name + "_seam"), C("5a5860"), 'MIX'),
                                                    (L["wear"].save(name + "_wear"), C("5a5860"), 'MIX')], BOX, gloss=0.06)
    # running gear: five-spoke wheels, USD fork + twin discs, single-sided swingarm
    P += K.wheel(name + "_rw", yR, R, 0.08, "five", M, disc_sides=(1,), disc_r=0.11, caliper_mat=dark)
    P += K.wheel(name + "_fw", yF, R, 0.06, "five", M, disc_sides=(-1, 1), disc_r=0.16, caliper_mat=dark)
    top = (0, yF + 0.33, 0.93)
    P += fork(name, (0, yF, R), top, 0.08, 0.02, 0.031, dark, blk, dark, foot=blk)
    P.append(K.arc_lathe(name + "_ffender", K.fender_prof(R, 0.02, 0.055, crown=0.016), (0, yF, R), matte, 40, 112))
    P.append(K.body(name + "_ssa", [(0.14, 0.5), (0.3, 0.5), (0.72, 0.38), (0.78, 0.33), (0.78, 0.27), (0.7, 0.25), (0.3, 0.36), (0.14, 0.4)],
                    0.06, alu, rnd=0.016, x0=-0.13))  # single-sided: only on the show side, the right of the wheel stays open
    P.append(K.lathe(name + "_hubcarrier", [(0.0, -0.06), (0.09, -0.06), (0.09, 0.0), (0.0, 0.0)], (-0.1, yR, R), alu, segs=24))
    P.append(K.spring(name + "_spring", (0, 0.22, 0.47), (0, 0.3, 0.68), 0.028, 7, 0.006, m("her_spring", "1d1c22", gloss=0.6)))
    P += K.sprocket(name + "_spf", 0.1, 0.36, 0.045, 15, 0.15, dark)
    P += K.sprocket(name + "_spr", yR, R, 0.11, 42, 0.15, alu)
    P += K.chain(name + "_chain", (0.1, 0.36, 0.05), (yR, R, 0.115), 0.15, m("chain", "4a4a52", gloss=0.6))
    # L-twin: cases; front cylinder nearly horizontal, rear one near vertical; light fins read through the trellis
    P.append(K.body(name + "_case", [(-0.3, 0.36), (-0.2, 0.24), (0.08, 0.22), (0.18, 0.3), (0.16, 0.46), (-0.04, 0.5), (-0.26, 0.47)], 0.25, dark, rnd=0.03))
    fin = []
    for k in range(10):
        a = k * 0.016
        fin += [(0.066, a), (0.094, a + 0.003), (0.094, a + 0.01), (0.066, a + 0.013)]
    fin = [(0.0, 0.0)] + fin + [(0.0, fin[-1][1])]
    for k, (ang, loc, hd) in enumerate(((-74, (0, -0.22, 0.42), (0, -0.42, 0.47)), (-10, (0, 0.02, 0.48), (0, 0.05, 0.68)))):
        b = K.lathe(f"{name}_cyl{k}", fin, (0, 0, 0), fins, segs=24, axis='Z')
        b.location = loc
        b.rotation_euler = (D(ang), 0, 0)
        b["ow"] = 0.5
        P.append(b)
        P.append(T.prim("cube", f"{name}_head{k}", dark, loc=hd, scale=(0.085, 0.06, 0.06), rot=(D(ang), 0, 0), bevel=0.02))
        P.append(T.prim("cube", f"{name}_cam{k}", m("her_camcover", "c8a040", gloss=0.4) if False else blk, loc=Vector(hd) + Vector((-0.09, 0, 0)),
                        scale=(0.008, 0.05, 0.05), rot=(D(ang), 0, 0), bevel=0.006))
    P.append(K.lathe(name + "_clutch", [(0.0, 0.0), (0.075, 0.0), (0.08, -0.012), (0.065, -0.028), (0.0, -0.03)], (-0.13, 0.02, 0.34), alu, segs=36))
    P.append(K.bolts(name + "_clb", (-0.16, 0.02, 0.34), 0.065, 6, 0.005, chrome))
    P.append(T.prim("cube", name + "_rad", m("radiator", "1d1d22"), loc=(0, -0.42, 0.66), scale=(0.13, 0.02, 0.08), rot=(D(-12), 0, 0), bevel=0.01))
    # the gold trellis: two rails per side hugging the engine, many small triangles, thin tube
    up = [(-0.39, 0.9), (-0.28, 0.875), (-0.16, 0.85), (-0.04, 0.82), (0.06, 0.79), (0.13, 0.72), (0.18, 0.62), (0.2, 0.52)]
    lo = [(-0.35, 0.73), (-0.3, 0.64), (-0.21, 0.6), (-0.1, 0.6), (0.0, 0.6), (0.06, 0.56), (0.1, 0.5), (0.14, 0.44)]
    rt = 0.011
    for sx in (-0.105, 0.105):
        for i in range(len(up) - 1):
            P.append(K.tube(f"{name}_u{sx}{i}", [(sx, *up[i]), (sx, *up[i + 1])], rt, gold, res=2, ow=0.45))
            P.append(K.tube(f"{name}_l{sx}{i}", [(sx, *lo[i]), (sx, *lo[i + 1])], rt, gold, res=2, ow=0.45))
            P.append(K.tube(f"{name}_d{sx}{i}", [(sx, *lo[i]), (sx, *up[i + 1])], rt * 0.9, gold, res=2, ow=0.45))
        for i in range(len(up)):
            P.append(K.tube(f"{name}_v{sx}{i}", [(sx, *up[i]), (sx, *lo[i])], rt * 0.9, gold, res=2, ow=0.45))
        # rear subframe trellis up to the tail
        sub = [(0.06, 0.79), (0.3, 0.8), (0.52, 0.85)]
        for i in range(len(sub) - 1):
            P.append(K.tube(f"{name}_s{sx}{i}", [(sx * 0.85, *sub[i]), (sx * 0.8, *sub[i + 1])], rt * 0.85, gold, res=2, ow=0.45))
        P.append(K.tube(f"{name}_sd{sx}", [(sx, *up[5]), (sx * 0.8, 0.3, 0.8)], rt * 0.85, gold, res=2, ow=0.45))
        P.append(K.tube(f"{name}_sd2{sx}", [(sx, *up[6]), (sx * 0.8, 0.52, 0.85)], rt * 0.85, gold, res=2, ow=0.45))
    for i in range(0, len(up), 2):
        P.append(K.tube(f"{name}_xu{i}", [(-0.105, *up[i]), (0.105, *up[i])], rt * 0.9, gold, res=2, ow=0.4))
    P.append(K.cyls(name + "_head_tube", [((0, -0.37, 0.82), 0.03, 0.1, 'Z')], gold, verts=14))
    # tank (big, high, rounded, right behind the lamp), seat, short upswept tail
    tank = K.loft(name + "_tank", [(-0.52, 0.86, 0.97, 0.1), (-0.44, 0.83, 1.07, 0.175), (-0.28, 0.82, 1.11, 0.205), (-0.1, 0.82, 1.095, 0.195),
                                   (0.04, 0.82, 1.01, 0.16), (0.1, 0.83, 0.91, 0.11)], paint, e=2.6)
    P.append(tank)
    P.append(K.lathe(name + "_cap", [(0.0, 0.0), (0.032, 0.0), (0.032, 0.01), (0.0, 0.012)], (0, -0.2, 1.105), alu, segs=20, axis='Z'))
    P.append(K.loft(name + "_seat", [(0.08, 0.79, 0.81, 0.1), (0.16, 0.792, 0.82, 0.13), (0.3, 0.8, 0.83, 0.115), (0.4, 0.82, 0.85, 0.09)],
                    m("her_seat", "1a181c", gloss=0.15, rim=0.5), e=3.4))
    P.append(K.loft(name + "_tail", [(0.32, 0.78, 0.86, 0.105), (0.46, 0.81, 0.93, 0.09), (0.62, 0.87, 0.98, 0.06), (0.73, 0.92, 0.98, 0.02)], matte, e=2.6))
    led = K.loft(name + "_led", [(0.66, 0.9, 0.915, 0.04), (0.735, 0.93, 0.945, 0.015)], m("taillight", "ff2a3a", emit=1.0, rim=0), e=2.2, steps=1)
    led["no_outline"] = True
    P.append(led)
    P.append(K.arc_lathe(name + "_hugger", K.fender_prof(R, 0.03, 0.065, crown=0.016), (0, yR, R), matte, 70, 150))
    P += plate(name + "_plate", 0.9, 0.62, blk, tilt=-25)
    # twin under-tail cans (B2): short, faceted, exiting under the tail
    pipe = m("pipe", "5b5d66", gloss=0.7)
    P.append(K.tube(name + "_hdr0", [(0, -0.48, 0.42), (-0.05, -0.4, 0.22), (-0.04, 0.0, 0.18), (0.0, 0.24, 0.3), (0.0, 0.34, 0.6)], 0.026, pipe, res=6, ow=0.6))
    P.append(K.tube(name + "_hdr1", [(0, 0.08, 0.74), (0.03, 0.2, 0.7), (0.0, 0.34, 0.62)], 0.026, pipe, res=4, ow=0.6))
    for sx in (-1, 1):
        a0, a1 = Vector((sx * 0.07, 0.38, 0.68)), Vector((sx * 0.085, 0.7, 0.85))
        P.append(K.loft(f"{name}_can{sx}", [(a0.y, a0.z - 0.04, a0.z + 0.04, 0.04, a0.x), (a1.y, a1.z - 0.045, a1.z + 0.045, 0.045, a1.x)],
                        m("her_can", "1d1c22", gloss=0.35), e=3.0, steps=1))
        P.append(K.cyls(f"{name}_tip{sx}", [(a1 + Vector((0, 0.005, 0)), 0.025, 0.006, 'Y')], m("ink_dark", "0d0c10", rim=0), verts=14))
        P[-1]["no_outline"] = True
    # cockpit: round headlamp + flyscreen, wide flat bar, round instrument, mirrors
    P += lamp(name + "_hl", (0, yF + 0.2, 0.88), 0.09, 0.1, matte)
    P.append(K.loft(name + "_fly", [(yF + 0.19, 0.94, 1.05, 0.09), (yF + 0.25, 0.97, 1.08, 0.1)], m("screen", "39405a", gloss=1.4, rim=1.4),
                    ang=(20, 160), thick=0.004, e=2.2, steps=1))
    P.append(K.tube(name + "_bar", [(-0.4, -0.38, 1.02), (-0.2, -0.41, 1.02), (0.2, -0.41, 1.02), (0.4, -0.38, 1.02)], 0.0115, blk, res=4, ow=0.6))
    for sx in (-1, 1):
        P += lever_set(f"{name}_lv{sx}", (sx * 0.42, -0.37, 1.02), sx > 0, alu, chrome)
        P += mirror(f"{name}_mir{sx}", (sx * 0.28, -0.4, 1.03), (sx * 0.06, 0.02, 0.14), blk, m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2), r=(0.05, 0.035))
        P.append(K.lathe(f"{name}_peg{sx}", [(0.0, 0.0), (0.012, 0.0), (0.013, sx * 0.06), (0.0, sx * 0.062)], (sx * 0.15, 0.18, 0.38), alu, segs=10))
    dial = T.prim("plane", name + "_dial", T.image_mat("gauge_dial", K.gauge_texture("dial")), loc=(0, -0.46, 1.05), scale=(0.04, 0.04, 1), rot=(D(-35), 0, D(180)))
    dial["no_outline"] = True
    P.append(dial)
    P.append(K.lathe(name + "_dialcup", [(0.0, -0.02), (0.045, -0.02), (0.048, 0.004), (0.0, 0.004)], (0, -0.46, 1.046), blk, segs=24, axis='Z'))
    root = _root(name, P)
    mounts = dict(seat=Vector((0, 0.16, 0.81)), grips=Vector((0.42, -0.37, 1.02)), pegs=Vector((0.15, 0.18, 0.38)), pose="ride_bobber")
    return root, mounts


BIKES = {"superbike": superbike, "bobber": bobber, "cruiser": lambda: rebuild("cruiser"), "cruiser_classic": cruiser, "wreck": wreck,
         "rebuild": rebuild, "rebuild_partial": lambda: rebuild("rebuild_partial", partial=True), "her_naked": her_naked,
         "superbike_sticker": lambda: superbike("superbike_sticker", sticker_level=0)}
