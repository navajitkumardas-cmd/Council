"""Non-living story objects (props), stylised and outlined.
Each builder returns a root empty; all face -Y and sit on z=0 unless noted."""
import math
import os

from mathutils import Vector

from . import toon as T
from .characters import C, helmet_parts
from mathutils import Matrix

D = math.radians
TEX = os.path.join(os.path.dirname(__file__), "..", "build", "tex")
_M = {}


def m(key, col, **kw):
    if key not in _M:
        _M[key] = T.toon(key, C(col), **kw)
    return _M[key]


def _root(name, parts):
    r = T.empty(name)
    for p in parts:
        p.parent = r
    return r


def helmet(kind="him", style="full"):
    """Helmet on its own (as held / on the seat)."""
    hr = 0.118 if kind == "him" else 0.112
    c = Vector((0, 0, hr * 1.25))
    ps = helmet_parts(f"helmet_{kind}_{style}", kind, c, Matrix.Identity(3), hr, style)
    return _root(f"helmet_{kind}_{style}", ps)


def sticker_tank(level=0):
    """The fuel tank alone with the sticker (rhyme object: new -> almost gone)."""
    red = m("sb_red", "c8202c", gloss=0.9)
    t = T.extrude_profile("tank", [(-0.25, 0.06), (-0.15, 0.2), (0.03, 0.24), (0.21, 0.18), (0.27, 0.04), (-0.15, 0.0)],
                          [0.2, 0.3, 0.33, 0.3, 0.26, 0.24], red, bevel=0.05, segs=4)
    parts = [t]
    if level >= 2:
        parts.append(T.to_mesh(T.tube("scratch", [(0.15, -0.16, 0.17), (0.168, -0.03, 0.16), (0.155, 0.12, 0.11)], [0.004, 0.006, 0.003],
                                      m("scratch", "e9e2d6", rim=0))))
    pth = os.path.join(TEX, f"sticker_{level}.png")
    st = T.prim("plane", "sticker", T.image_mat(f"sticker{level}", pth), loc=(0.168, 0.04, 0.145), scale=(0.05, 0.05, 1))
    st.rotation_euler = (D(90) - D(12), 0, D(90))
    st["no_outline"] = True
    parts.append(st)
    return _root(f"tank_sticker{level}", parts)


def cigarette(lit=True):
    w = m("cig_paper", "efe9df", rim=0.5)
    f = m("cig_filter", "d9a35c", rim=0.5)
    parts = [T.prim("cyl", "cig", w, loc=(0, 0, 0.004), rot=(0, D(90), 0), scale=(0.0045, 0.0045, 0.035)),
             T.prim("cyl", "cigf", f, loc=(-0.042, 0, 0.004), rot=(0, D(90), 0), scale=(0.0047, 0.0047, 0.01))]
    if lit:
        e = T.prim("sphere", "ember", m("cig_ember", "ff3b5c", emit=1.0, rim=0), loc=(0.036, 0, 0.004), scale=(0.005, 0.005, 0.005))
        e["no_outline"] = True
        parts.append(e)
    return _root("cigarette", parts)


def phone(face_down=True):
    b = m("phone", "1a1a1f", gloss=0.8)
    ps = [T.prim("cube", "phone", b, loc=(0, 0, 0.004), scale=(0.037, 0.077, 0.004), bevel=0.006)]
    if not face_down:
        sc = T.prim("cube", "screen", m("phone_screen", "f2b33c", emit=1.0, rim=0), loc=(0, 0, 0.0085), scale=(0.033, 0.071, 0.0005))
        sc["no_outline"] = True
        ps.append(sc)
    return _root("phone", ps)


def wrench():
    s = m("steel", "b9bcc4", gloss=0.9)
    ps = [T.prim("cube", "w_handle", s, loc=(0, 0, 0.006), scale=(0.11, 0.012, 0.005), bevel=0.004),
          T.prim("cyl", "w_head", s, loc=(0.125, 0, 0.006), scale=(0.024, 0.024, 0.006)),
          T.prim("cyl", "w_ring", s, loc=(-0.125, 0, 0.006), scale=(0.02, 0.02, 0.006))]
    return _root("wrench", ps)


def mirror_part():
    b = m("sb_black", "16151a", gloss=0.3)
    g = m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2)
    ps = [T.prim("sphere", "m_body", b, loc=(0, 0, 0.05), scale=(0.08, 0.025, 0.045), sub=1),
          T.prim("sphere", "m_glass", g, loc=(0, -0.012, 0.05), scale=(0.07, 0.016, 0.038), sub=1),
          T.to_mesh(T.tube("m_stalk", [(0.05, 0.02, 0.04), (0.12, 0.05, 0.0)], [0.007, 0.007], b))]
    return _root("mirror", ps)


def exhaust_quiet():
    c = m("chrome", "cfd2d8", gloss=1.0)
    return _root("exhaust", [T.prim("cyl", "ex", c, loc=(0, 0, 0.05), rot=(0, D(90), 0), scale=(0.045, 0.045, 0.3), sub=1),
                             T.prim("cyl", "ex_tip", m("pipe_dark", "3b3b42"), loc=(0.31, 0, 0.05), rot=(0, D(90), 0), scale=(0.035, 0.035, 0.02))])


def petrol_pump():
    body = m("pump_white", "e6e2da", gloss=0.2)
    red = m("pump_red", "c23a3a")
    ps = [T.prim("cube", "pump", body, loc=(0, 0, 0.8), scale=(0.28, 0.2, 0.8), bevel=0.04),
          T.prim("cube", "pump_top", red, loc=(0, 0, 1.68), scale=(0.3, 0.22, 0.1), bevel=0.03),
          T.prim("cube", "pump_scr", m("pump_screen", "7fe8d8", emit=0.9, rim=0), loc=(0, -0.205, 1.25), scale=(0.16, 0.005, 0.1)),
          T.to_mesh(T.tube("hose", [(0.22, -0.1, 1.1), (0.38, -0.22, 0.6), (0.33, -0.25, 0.25), (0.29, -0.21, 0.9)], [0.02] * 4, m("hose", "1c1c22")))]
    return _root("petrol_pump", ps)


def lamp_post(bent=False):
    g = m("post", "2c2e36", gloss=0.3)
    top = (0.0, -0.9, 5.4) if not bent else (0.6, -0.7, 4.6)
    ps = [T.to_mesh(T.tube("post", [(0, 0, 0), (0, 0, 3.0), (0, -0.2, 5.0), top], [0.07, 0.06, 0.05, 0.045], g)),
          T.prim("cube", "lamp", m("lamp_glow", "ffd9a0", emit=1.0, rim=0), loc=(top[0], top[1] - 0.1, top[2] - 0.08), scale=(0.18, 0.28, 0.04), bevel=0.02)]
    return _root("lamp_post", ps)


def palm(h=6.6, lean=8):
    trunk = m("palm_trunk", "6b5a4c")
    leaf = m("palm_leaf", "2f4a3a")
    pts = [(0, 0, 0), (math.sin(D(lean)) * h * 0.4, 0, h * 0.4), (math.sin(D(lean)) * h, 0, h)]
    ps = [T.to_mesh(T.tube("trunk", pts, [0.22, 0.17, 0.13], trunk))]
    top = Vector(pts[-1])
    for i in range(11):
        a = 2 * math.pi * i / 11
        d = Vector((math.cos(a), math.sin(a), 0))
        p1 = top + d * 1.2 + Vector((0, 0, 0.5))
        p2 = top + d * 2.6 + Vector((0, 0, -0.6))
        ps.append(T.to_mesh(T.tube(f"frond{i}", [tuple(top), tuple(p1), tuple(p2)], [0.08, 0.3, 0.02], leaf)))
    return _root("palm", ps)


def hospital_bed():
    w = m("sheet", "e9ecef")
    f = m("bed_frame", "8a919c", gloss=0.4)
    ps = [T.prim("cube", "mattress", w, loc=(0, 0, 0.6), scale=(0.48, 1.0, 0.1), bevel=0.06, sub=1),
          T.prim("cube", "pillow", w, loc=(0, 0.82, 0.74), scale=(0.36, 0.16, 0.06), bevel=0.05, sub=1),
          T.prim("cube", "frame", f, loc=(0, 0, 0.45), scale=(0.5, 1.02, 0.04), bevel=0.01)]
    for x in (-0.46, 0.46):
        for y in (-0.95, 0.95):
            ps.append(T.prim("cyl", "leg", f, loc=(x, y, 0.22), scale=(0.025, 0.025, 0.22)))
    ps.append(T.to_mesh(T.tube("headrail", [(-0.5, 1.02, 0.5), (-0.5, 1.02, 1.0), (0.5, 1.02, 1.0), (0.5, 1.02, 0.5)], [0.025] * 4, f)))
    return _root("hospital_bed", ps)


def sheet_over_bike():
    """The dust sheet hiding the wreck (the slipped corner reveals the tank)."""
    w = m("dust_sheet", "b7b1a6")
    v, f = [], []
    nx, ny = 14, 22
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * 0.9, (j / ny - 0.5) * 2.2
            z = 1.05 * math.exp(-((x / 0.42) ** 4)) * (0.55 + 0.45 * math.exp(-((y / 1.1) ** 6))) + 0.03 * math.sin(i * 1.3 + j * 0.7)
            if j < 4 and x > 0:  # slipped corner
                z *= 0.45
            v.append((x * (1 + 0.25 * (1 - z)), y, max(0.01, z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = T.mesh_obj("sheet", v, f, w)
    s = o.modifiers.new("sub", 'SUBSURF')
    s.levels = s.render_levels = 1
    return _root("sheet_over_bike", [o])


PROPS = {
    "helmet_him_full": lambda: helmet("him", "full"), "helmet_her_full": lambda: helmet("her", "full"),
    "helmet_him_open": lambda: helmet("him", "open"),
    "tank_sticker0": lambda: sticker_tank(0), "tank_sticker3": lambda: sticker_tank(3),
    "cigarette": cigarette, "phone": phone, "wrench": wrench, "mirror": mirror_part, "exhaust": exhaust_quiet,
    "petrol_pump": petrol_pump, "lamp_post": lamp_post, "lamp_post_bent": lambda: lamp_post(True), "palm": palm,
    "hospital_bed": hospital_bed, "sheet_over_bike": sheet_over_bike,
}
