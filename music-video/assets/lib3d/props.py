"""Non-living story objects (props), v2: stylised, outlined, with the mechanical
and wear layer from mech.py. No brands, no logos, no readable text.
Each builder returns a root empty; all face -Y and sit on z=0 unless noted.
characters.py calls cigarette(lit=True): keep its size and signature."""
import math
import os
import random

from mathutils import Matrix, Vector

from . import toon as T
from . import mech as K
from .characters import C, helmet_parts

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
        if p is not None and p.parent is None:
            p.parent = r
    return r


def _lay(o, rz=0.0, loc=(0, 0, 0)):
    """A part modelled in the side plane (profile y,z / width x) laid flat on the ground."""
    o.rotation_euler = (0, D(90), rz)
    o.location = loc
    return o


# ------------------------------------------------------------------ hand props
def helmet(kind="him", style="full"):
    """Helmet on its own (as held / on the seat). Geometry lives with the characters."""
    hr = 0.118 if kind == "him" else 0.112
    c = Vector((0, 0, hr * 1.25))
    ps = helmet_parts(f"helmet_{kind}_{style}", kind, c, Matrix.Identity(3), hr, style)
    return _root(f"helmet_{kind}_{style}", ps)


def sticker_tank(level=0):
    """The fuel tank alone with the sticker (rhyme object: new -> almost gone).
    Same geometry and paint scheme as the superbike tank; level >= 2 carries the
    crash gouge and chipped paint (it is the tank on the rebuilt cruiser)."""
    from . import bikes as Bk
    dz = -0.86
    tk, tkw = Bk.tank_prof(0, dz)
    L = {k: K.Mask((-0.6, 0.4, -0.1, 0.4)) for k in ("white", "gold", "black", "seam", "wear")}
    Bk.paint_tank(L, 0, dz)
    worn = level >= 2
    if worn:
        L["wear"].wear([tk], 0.6, seed=12, scratches=26)
        for k in range(4):
            L["wear"].line([(-0.47 + k * 0.012, 0.13 - k * 0.012), (-0.32, 0.125 - k * 0.01), (-0.17, 0.09 - k * 0.012)], 0.004 - k * 0.0006, smooth=1)
    lay = [(L["gold"].save(f"tank{level}_gold"), C("f2b33c" if not worn else "d9a03a"), 'MIX'), (L["black"].save(f"tank{level}_black"), C("16151a"), 'MIX'),
           (L["seam"].save(f"tank{level}_seam"), C("4a0a12"), 'MIX'), (L["wear"].save(f"tank{level}_wear"), C("cfc8bc"), 'MIX')]
    paint = K.livery(f"tank{level}_paint", C("c8202c" if not worn else "b81e2a"), lay, (-0.6, 0.4, -0.1, 0.4), gloss=0.9 if not worn else 0.7)
    t = Bk.tank_loft("tank", paint, 0, dz)
    parts = [t, K.lathe("tank_cap", [(0.0, 0.0), (0.035, 0.0), (0.035, 0.012), (0.0, 0.014)], (0, -0.14, 1.095 + dz), m("alu", "a3a6ae", gloss=0.8), segs=24, axis='Z')]
    st = Bk.tank_sticker(t, 0, dz, level=level)
    if st:
        parts.append(st)
    return _root(f"tank_sticker{level}", parts)


def cigarette(lit=True):
    w = m("cig_paper", "efe9df", rim=0.5)
    f = m("cig_filter", "d9a35c", rim=0.5)
    parts = [T.prim("cyl", "cig", w, loc=(0, 0, 0.004), rot=(0, D(90), 0), scale=(0.0045, 0.0045, 0.035)),
             T.prim("cyl", "cigf", f, loc=(-0.042, 0, 0.004), rot=(0, D(90), 0), scale=(0.0047, 0.0047, 0.01))]
    band = T.prim("cyl", "cigb", m("cig_band", "c9a24a", rim=0), loc=(-0.0315, 0, 0.004), rot=(0, D(90), 0), scale=(0.0048, 0.0048, 0.0008))
    band["no_outline"] = True
    parts.append(band)
    if lit:
        ash = T.prim("cyl", "cig_ash", m("cig_ash", "8d8a86", rim=0.3), loc=(0.0335, 0, 0.004), rot=(0, D(90), 0), scale=(0.0044, 0.0044, 0.0025))
        ash["no_outline"] = True
        e = T.prim("sphere", "ember", m("cig_ember", "ff3b5c", emit=1.0, rim=0), loc=(0.037, 0, 0.004), scale=(0.0042, 0.0042, 0.0042))
        e["no_outline"] = True
        parts += [ash, e]
    return _root("cigarette", parts)


def phone(face_down=True):
    """Plain slab phone: rounded body, camera bump, side keys. Face-up shows an
    abstract lock screen (glow + bars, no text)."""
    body = m("phone", "1d1c22", gloss=0.8)
    ps = [T.prim("cube", "phone", body, loc=(0, 0, 0.0045), scale=(0.037, 0.077, 0.0045), bevel=0.008)]
    ps[0].modifiers["bevel"].segments = 4
    ps.append(T.prim("cube", "phone_band", m("phone_band", "6d6f78", gloss=0.9), loc=(0, 0, 0.0045), scale=(0.0372, 0.0772, 0.0015), bevel=0.008))
    ps[-1]["no_outline"] = True
    for k, (y, ln) in enumerate(((-0.03, 0.012), (-0.008, 0.012), (0.02, 0.018))):
        ps.append(T.prim("cube", f"key{k}", m("phone_band", "6d6f78", gloss=0.9), loc=(-0.0378, y, 0.0045), scale=(0.001, ln / 2, 0.0012)))
        ps[-1]["no_outline"] = True
    if face_down:  # we see the back: camera bump + lenses
        ps.append(K.lathe("cam_bump", [(0.0, 0.0), (0.012, 0.0), (0.012, 0.0012), (0.011, 0.0016), (0.0, 0.0016)], (0.018, 0.058, 0.009), m("phone", "1d1c22", gloss=0.8), segs=20, axis='Z'))
        for dy in (-0.0035, 0.0035):
            ps.append(K.lathe(f"lens{dy}", [(0.0, 0.0), (0.004, 0.0), (0.004, 0.0005), (0.0, 0.0005)], (0.018, 0.058 + dy, 0.0106), m("lens_glass", "3a4a6a", gloss=1.4, rim=1.2), segs=16, axis='Z'))
            ps[-1]["no_outline"] = True
    else:
        sc = T.prim("cube", "screen", m("phone_screen", "f2b33c", emit=1.0, rim=0), loc=(0, 0, 0.0091), scale=(0.034, 0.073, 0.0003), bevel=0.006)
        sc["no_outline"] = True
        ps.append(sc)
        for k, w in enumerate((0.018, 0.026, 0.012)):
            b = T.prim("cube", f"ui{k}", m("phone_ui", "fff3d6", emit=1.0, rim=0), loc=(0, 0.035 - k * 0.012, 0.0095), scale=(w, 0.0025, 0.0002))
            b["no_outline"] = True
            ps.append(b)
    return _root("phone", ps)


def wrench():
    """Combination spanner: open jaw + ring end, I-beam handle, worn chrome."""
    s = m("steel", "b9bcc4", gloss=1.0)
    # top-view profile in (y, z) -> laid flat. y along the tool, z across it.
    head = [(0.1, 0.0)] + [(0.125 + math.cos(t) * 0.026, math.sin(t) * 0.026) for t in [D(a) for a in range(-150, 151, 20)]]
    prof = [(-0.12, -0.009), (0.09, -0.01), (0.11, -0.022), (0.15, -0.026), (0.155, -0.012), (0.132, -0.009), (0.132, 0.009), (0.155, 0.012),
            (0.15, 0.026), (0.11, 0.022), (0.09, 0.01), (-0.12, 0.009), (-0.135, 0.02), (-0.16, 0.022), (-0.18, 0.0), (-0.16, -0.022), (-0.135, -0.02)]
    w = K.body("w_body", prof, 0.008, s, rnd=0.002, smooth=2, keep=(4, 5, 6, 7))
    _lay(w, loc=(0, 0, 0.004))
    hole = K.cyls("w_ring", [((0.0, -0.157, 0.0085), 0.011, 0.001, 'Z')], m("ink_dark", "0d0c10", rim=0), verts=12)
    hole["no_outline"] = True
    groove = K.boxes("w_groove", [((0.0, -0.01, 0.0085), (0.0025, 0.08, 0.0006), (0, 0, 0))], m("steel_dark", "7d808a", gloss=0.6))
    groove["no_outline"] = True
    return _root("wrench", [w, hole, groove])


def mirror_part():
    b = m("sb_black", "16151a", gloss=0.3)
    g = m("mirror_glass", "9fb6c8", gloss=1.4, rim=1.2)
    ps = [T.prim("sphere", "m_body", b, loc=(0, 0, 0.05), scale=(0.08, 0.025, 0.045), sub=1),
          T.prim("sphere", "m_glass", g, loc=(0, -0.012, 0.05), scale=(0.07, 0.016, 0.038), sub=1),
          K.tube("m_stalk", [(0.05, 0.02, 0.04), (0.09, 0.04, 0.02), (0.12, 0.05, 0.0)], 0.007, b, res=3),
          T.prim("cube", "m_mount", m("alu", "a3a6ae", gloss=0.8), loc=(0.125, 0.05, 0.0), scale=(0.015, 0.02, 0.008), bevel=0.004)]
    ps[1]["no_outline"] = True
    # crack across the glass (the mirror he breaks) as an ink line
    ps.append(K.tube("m_crack", [(-0.04, -0.03, 0.075), (-0.005, -0.03, 0.05), (0.02, -0.03, 0.058), (0.05, -0.03, 0.035)], 0.0012,
                     m("ink_dark", "0d0c10", rim=0), res=2, ow=0))
    ps[-1]["no_outline"] = True
    return _root("mirror", ps)


def exhaust_quiet():
    """The quiet aftermarket can he fits to the cruiser: round muffler, clamp,
    mounting tab, heat-blued link pipe."""
    c = m("chrome", "d4d8de", gloss=1.1)
    prof = [(0.0, -0.17), (0.03, -0.17), (0.045, -0.15), (0.05, -0.12), (0.05, 0.13), (0.046, 0.15), (0.036, 0.155), (0.036, 0.165), (0.0, 0.165)]
    ps = [K.lathe("ex_can", prof, (0, 0, 0.06), c, segs=36, axis='Y')]
    link = K.lathe("ex_link", [(0.0, -0.3), (0.022, -0.3), (0.022, -0.16), (0.0, -0.16)], (0, 0, 0.06), m("pipe_blue", "6a6f9a", gloss=0.9), segs=20, axis='Y')
    ps.append(link)
    ps.append(K.lathe("ex_clamp", K.rounded_rect_prof(0.05, 0.056, -0.012, 0.012, 0.4), (0, 0.06, 0.06), m("steel_dark", "7d808a", gloss=0.6), segs=36, axis='Y'))
    ps.append(T.prim("cube", "ex_tab", m("steel_dark", "7d808a", gloss=0.6), loc=(0, 0.06, 0.125), scale=(0.008, 0.018, 0.012), bevel=0.003))
    tip = K.cyls("ex_tip", [((0, 0.166, 0.06), 0.03, 0.002, 'Y')], m("ink_dark", "0d0c10", rim=0), verts=24)
    tip["no_outline"] = True
    ps.append(tip)
    return _root("exhaust", ps)


# ------------------------------------------------------------------ set props
def petrol_pump():
    """3am station pump: two-tone body, display panels, nozzle in its holster,
    coiled hose, lit header (abstract stripes, no text), crash posts."""
    body = m("pump_white", "e6e2da", gloss=0.2)
    red = m("pump_red", "c23a3a", gloss=0.3)
    dark = m("pump_dark", "2a2c33", gloss=0.4)
    ps = [T.prim("cube", "plinth", m("concrete", "9a968e"), loc=(0, 0, 0.06), scale=(0.42, 0.32, 0.06), bevel=0.02),
          T.prim("cube", "pump", body, loc=(0, 0, 0.84), scale=(0.28, 0.2, 0.72), bevel=0.04),
          T.prim("cube", "pump_band", red, loc=(0, 0, 0.42), scale=(0.285, 0.205, 0.14), bevel=0.03),
          T.prim("cube", "pump_top", red, loc=(0, 0, 1.68), scale=(0.31, 0.23, 0.12), bevel=0.03)]
    hdr = T.prim("cube", "pump_hdr", m("pump_glow", "fff1d0", emit=0.85, rim=0), loc=(0, -0.232, 1.68), scale=(0.27, 0.004, 0.085), bevel=0.01)
    hdr["no_outline"] = True
    ps.append(hdr)
    for k in range(3):
        s = T.prim("cube", f"hdr_s{k}", m("pump_red", "c23a3a"), loc=(-0.14 + k * 0.14, -0.237, 1.68), scale=(0.035, 0.002, 0.06), rot=(0, D(20), 0))
        s["no_outline"] = True
        ps.append(s)
    for k, z in enumerate((1.36, 1.2)):
        ps.append(T.prim("cube", f"disp{k}", dark, loc=(0, -0.203, z), scale=(0.2, 0.004, 0.06), bevel=0.01))
        for j in range(5):
            d = T.prim("cube", f"dig{k}{j}", m("pump_digit", "7fe8d8", emit=1.0, rim=0), loc=(-0.12 + j * 0.06, -0.208, z), scale=(0.018, 0.002, 0.032))
            d["no_outline"] = True
            ps.append(d)
    for j in range(3):  # grade buttons
        ps.append(T.prim("cube", f"btn{j}", m("pump_btn", ["e8b23a", "5fb06a", "4a8ad4"][j]), loc=(-0.12 + j * 0.12, -0.205, 1.0), scale=(0.04, 0.006, 0.025), bevel=0.006))
    ps.append(T.prim("cube", "holster", dark, loc=(0.29, -0.02, 1.0), scale=(0.025, 0.07, 0.1), bevel=0.01))
    noz = K.tube("nozzle", [(0.32, -0.05, 1.06), (0.33, -0.08, 0.98), (0.33, -0.12, 0.9)], [0.02, 0.018, 0.008], dark, res=3, ow=0.7)
    ps.append(noz)
    ps.append(K.tube("hose", [(0.3, 0.05, 1.5), (0.42, 0.0, 1.1), (0.46, -0.14, 0.45), (0.4, -0.2, 0.25), (0.36, -0.1, 0.6), (0.33, -0.05, 1.06)], 0.017, m("hose", "1c1c22"), res=8))
    for sx in (-1, 1):
        ps.append(K.lathe(f"post{sx}", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.9), (0.03, 0.93), (0.0, 0.93)], (sx * 0.52, -0.3, 0.0), m("post_yellow", "e8b23a", gloss=0.3), segs=20, axis='Z'))
        ps.append(K.lathe(f"postb{sx}", K.rounded_rect_prof(0.0, 0.052, 0.55, 0.65, 0.2), (sx * 0.52, -0.3, 0.0), m("ink_dark", "0d0c10", rim=0), segs=20, axis='Z'))
        ps[-1]["no_outline"] = True
    return _root("petrol_pump", ps)


def lamp_post(bent=False, head="cobra"):
    """Street light: flared base, access door, tapered pole, cobra head with
    glowing lens. bent=True: the knocked lamp at the glimpse spot."""
    g = m("post", "2c2e36", gloss=0.3)
    top = (0.0, -0.9, 5.4) if not bent else (0.6, -0.7, 4.6)
    mid = (0, -0.2, 5.0) if not bent else (0.35, -0.1, 3.9)
    ps = [K.lathe("base", [(0.0, 0.0), (0.16, 0.0), (0.16, 0.05), (0.1, 0.12), (0.085, 0.45), (0.0, 0.45)], (0, 0, 0), g, segs=24, axis='Z'),
          K.tube("post", [(0, 0, 0.4), (0, 0, 3.0), mid, top], [0.075, 0.062, 0.05, 0.045], g, res=10),
          T.prim("cube", "door", m("post_door", "3a3d47", gloss=0.3), loc=(0, -0.082, 0.3), scale=(0.035, 0.006, 0.08), bevel=0.004)]
    t = Vector(top)
    hd = K.body("lamp_head", [(-0.12, -0.03), (0.2, -0.05), (0.34, 0.0), (0.2, 0.06), (-0.12, 0.05)], 0.26, g, rnd=0.05)
    hd.rotation_euler = (D(0), 0, D(-90) if not bent else D(-60))
    hd.location = t + Vector((0, 0, 0.02))
    lens = K.body("lamp_lens", [(-0.08, -0.06), (0.24, -0.07), (0.26, -0.05), (-0.08, -0.04)], 0.2, m("lamp_glow", "ffd9a0", emit=1.0, rim=0), rnd=0.03)
    lens.rotation_euler = hd.rotation_euler
    lens.location = hd.location
    lens["no_outline"] = True
    ps += [hd, lens]
    if bent:  # scraped paint where the bike hit it
        ps.append(K.boxes("scrape", [((0.0, -0.065, 1.0 + k * 0.05), (0.03, 0.01, 0.008), (0, 0, 0)) for k in range(4)], m("scrape_metal", "b9b4aa", gloss=0.6)))
        ps[-1]["no_outline"] = True
    return _root("lamp_post", ps)


def palm(h=6.6, lean=8, seed=3):
    """Sabal / royal-palm mix: ringed trunk, crown shaft, drooping pinnate fronds
    with serrated leaflets, a coconut cluster."""
    rnd = random.Random(seed)
    trunk = m("palm_trunk", "7a6656")
    ring = m("palm_ring", "5a4a3e")
    leaf = m("palm_leaf", "2f4a3a")
    leaf2 = m("palm_leaf2", "3e5e45")
    lx = math.sin(D(lean))
    pts = [(0, 0, 0), (lx * h * 0.35, 0, h * 0.4), (lx * h * 0.8, 0, h * 0.8), (lx * h, 0, h)]
    ps = [K.tube("trunk", pts, [0.24, 0.18, 0.16, 0.14], trunk, res=12)]
    ri = []
    for k in range(26):  # leaf-scar rings
        t = (k + 0.5) / 26
        z = h * t
        x = lx * h * (t ** 1.4)
        ri.append(((x, 0, z), 0.24 - 0.1 * t + 0.008, 0.012, 'Z'))
    rr = K.cyls("rings", ri, ring, verts=16)
    rr["no_outline"] = True
    ps.append(rr)
    top = Vector(pts[-1])
    ps.append(K.tube("crownshaft", [top - Vector((0, 0, 0.5)), top + Vector((0, 0, 0.1))], [0.16, 0.13], m("palm_shaft", "6f7a4a"), res=4))
    nut = m("coconut", "5a4630", gloss=0.2)
    for k in range(5):
        a = k * 1.3
        ps.append(T.prim("sphere", f"nut{k}", nut, loc=top + Vector((math.cos(a) * 0.16, math.sin(a) * 0.16, -0.42 - 0.05 * (k % 2))), scale=(0.09, 0.09, 0.1), sub=1))
    for i in range(13):
        a = 2 * math.pi * i / 13 + rnd.uniform(-0.15, 0.15)
        d = Vector((math.cos(a), math.sin(a), 0))
        up = rnd.uniform(0.2, 0.9)
        ln = rnd.uniform(2.3, 3.0)
        spine = [top + d * (ln * t) + Vector((0, 0, up * math.sin(t * math.pi) * 1.0 - (t ** 2) * 1.6)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        ps.append(K.tube(f"rachis{i}", spine, [0.05, 0.04, 0.03, 0.02, 0.01], leaf, res=6, ow=0.6))
        # leaflets: one ribbon each side, serrated edge, as one mesh per frond
        import bmesh
        import bpy
        bm = bmesh.new()
        side = d.cross(Vector((0, 0, 1))).normalized()
        N = 18
        for s in (-1, 1):
            prev = None
            for k in range(N + 1):
                t = k / N
                p = _bez(spine, t)
                wd = (0.55 * math.sin(math.pi * min(1, t * 1.1)) + 0.05) * (1.0 if k % 2 else 0.72)
                droop = Vector((0, 0, -wd * 0.45))
                v0 = bm.verts.new(p)
                v1 = bm.verts.new(p + side * s * wd + droop + d * 0.12)
                if prev:
                    bm.faces.new((prev[0], v0, v1, prev[1]) if s > 0 else (prev[0], prev[1], v1, v0))
                prev = (v0, v1)
        me = bpy.data.meshes.new(f"frond{i}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f"frond{i}", me)
        T.link(o)
        me.materials.append(leaf if i % 2 else leaf2)
        sol = o.modifiers.new("thick", 'SOLIDIFY')
        sol.thickness = 0.015
        o["ow"] = 0.6
        ps.append(o)
    return _root("palm", ps)


def _bez(pts, t):
    """Catmull-Rom through pts (for frond spines)."""
    n = len(pts) - 1
    f = t * n
    i = min(n - 1, int(f))
    u = f - i
    p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n, i + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


def hospital_bed():
    """Adjustable bed: raised head section, folded blanket, side rails, castors,
    IV stand with bag and line."""
    w = m("sheet", "e9ecef")
    bl = m("blanket", "9fb3c8")
    f = m("bed_frame", "8a919c", gloss=0.4)
    ps = [T.prim("cube", "mattress", w, loc=(0, -0.25, 0.6), scale=(0.48, 0.75, 0.1), bevel=0.06, sub=1),
          T.prim("cube", "headsect", w, loc=(0, 0.72, 0.78), scale=(0.48, 0.28, 0.08), rot=(D(-35), 0, 0), bevel=0.05, sub=1),
          T.prim("cube", "pillow", w, loc=(0, 0.8, 0.92), scale=(0.34, 0.15, 0.06), rot=(D(-35), 0, 0), bevel=0.05, sub=1),
          T.prim("cube", "blanket", bl, loc=(0, -0.5, 0.71), scale=(0.5, 0.5, 0.03), bevel=0.03, sub=1),
          T.prim("cube", "fold", w, loc=(0, -0.02, 0.73), scale=(0.5, 0.05, 0.035), bevel=0.03, sub=1),
          T.prim("cube", "frame", f, loc=(0, 0, 0.45), scale=(0.5, 1.02, 0.04), bevel=0.01)]
    for x in (-0.44, 0.44):
        for y in (-0.92, 0.92):
            ps.append(T.prim("cyl", "leg", f, loc=(x, y, 0.27), scale=(0.025, 0.025, 0.2)))
            ps.append(K.lathe(f"castor{x}{y}", [(0.0, -0.02), (0.05, -0.02), (0.055, 0.0), (0.05, 0.02), (0.0, 0.02)], (x, y, 0.055), m("castor", "2a2c33"), segs=16))
    ps.append(K.tube("headrail", [(-0.5, 1.02, 0.5), (-0.5, 1.02, 1.05), (0.5, 1.02, 1.05), (0.5, 1.02, 0.5)], 0.025, f, res=4))
    ps.append(K.tube("footrail", [(-0.5, -1.02, 0.5), (-0.5, -1.02, 0.8), (0.5, -1.02, 0.8), (0.5, -1.02, 0.5)], 0.025, f, res=4))
    for sx in (-1, 1):
        for z in (0.78, 0.86):
            ps.append(K.tube(f"rail{sx}{z}", [(sx * 0.52, 0.0, z), (sx * 0.52, 0.8, z)], 0.012, f, res=2, ow=0.6))
        for y in (0.05, 0.75):
            ps.append(K.tube(f"railp{sx}{y}", [(sx * 0.52, y, 0.5), (sx * 0.52, y, 0.86)], 0.012, f, res=2, ow=0.6))
    # IV stand
    ps.append(K.lathe("iv_base", [(0.0, 0.0), (0.18, 0.0), (0.18, 0.02), (0.0, 0.03)], (0.85, 0.7, 0.0), f, segs=5, axis='Z'))
    ps.append(K.tube("iv_pole", [(0.85, 0.7, 0.0), (0.85, 0.7, 1.9)], 0.012, f, res=2))
    ps.append(K.tube("iv_hook", [(0.75, 0.7, 1.9), (0.95, 0.7, 1.9)], 0.008, f, res=2, ow=0.6))
    ps.append(K.body("iv_bag", [(0.64, 1.6), (0.76, 1.6), (0.77, 1.85), (0.63, 1.85)], 0.04, m("iv_bag", "dfe9ef", gloss=1.0, rim=1.3), rnd=0.015, x0=0.75))
    ps.append(K.tube("iv_line", [(0.75, 0.7, 1.6), (0.7, 0.6, 1.1), (0.45, 0.35, 0.82)], 0.003, m("iv_line", "c9d6de", rim=0.5), res=6, ow=0.0))
    ps[-1]["no_outline"] = True
    return _root("hospital_bed", ps)


def sheet_over_bike():
    """The dust sheet hiding the wreck (the slipped corner reveals the tank)."""
    w = m("dust_sheet", "b7b1a6")
    v, f = [], []
    nx, ny = 18, 28
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * 0.9, (j / ny - 0.5) * 2.2
            z = 1.05 * math.exp(-((x / 0.42) ** 4)) * (0.55 + 0.45 * math.exp(-((y / 1.1) ** 6))) + 0.03 * math.sin(i * 1.3 + j * 0.7)
            z += 0.012 * math.sin(y * 18 + x * 3) * (1 - z)  # hanging folds
            if j < 5 and x > 0:  # slipped corner
                z *= 0.45
            v.append((x * (1 + 0.25 * (1 - z)), y, max(0.01, z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = T.mesh_obj("sheet", v, f, w)
    s = o.modifiers.new("sub", 'SUBSURF')
    s.levels = s.render_levels = 1
    # the red tank corner showing under the slipped edge
    peek = K.body("peek", [(-1.0, 0.3), (-0.8, 0.42), (-0.7, 0.36), (-0.8, 0.28)], 0.2, m("sb_red", "b81e2a", gloss=0.7), rnd=0.04)
    peek.location = (0.12, 0, 0)
    return _root("sheet_over_bike", [o, peek])


# ------------------------------------------------------------------ v2 additions (freeway, crash site, beach, garage, lot)
def guardrail(n=3, span=2.0, bent=0.0):
    """W-beam guardrail on I-posts. bent>0 crumples the middle span (crash site)."""
    import bmesh
    import bpy
    steel = m("rail_steel", "aeb2ba", gloss=0.7)
    post = m("rail_post", "6b6f78", gloss=0.3)
    ps = []
    L = n * span
    for k in range(n + 1):
        y = -L / 2 + k * span
        ps.append(T.prim("cube", f"post{k}", post, loc=(0.06, y, 0.38), scale=(0.04, 0.05, 0.38), bevel=0.006))
        ps.append(T.prim("cube", f"block{k}", post, loc=(0.0, y, 0.55), scale=(0.05, 0.04, 0.09), bevel=0.006))
        ps.append(K.bolts(f"bolt{k}", (-0.13, y, 0.55), 0.0, 1, 0.012, steel))
    # W profile across (x, z), swept along y
    w = [(0.0, 0.43), (-0.04, 0.47), (-0.08, 0.51), (-0.05, 0.55), (-0.08, 0.59), (-0.04, 0.63), (0.0, 0.67)]
    bm = bmesh.new()
    rows = []
    N = 60
    for i in range(N + 1):
        y = -L / 2 + L * i / N
        dent = bent * math.exp(-((y / (span * 0.6)) ** 2))
        rows.append([bm.verts.new((x - 0.1 + dent * 0.35, y, z - dent * 0.08 * math.sin(i))) for x, z in w])
    for a, b in zip(rows[:-1], rows[1:]):
        for j in range(len(w) - 1):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    me = bpy.data.meshes.new("wbeam")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("wbeam", me)
    T.link(o)
    me.materials.append(steel)
    sol = o.modifiers.new("thick", 'SOLIDIFY')
    sol.thickness = 0.006
    for p in me.polygons:
        p.use_smooth = True
    ps.append(o)
    # reflector tabs
    for k in range(n):
        y = -L / 2 + (k + 0.5) * span
        r = T.prim("cube", f"refl{k}", m("reflector", "ffb02e", emit=0.7, rim=0), loc=(-0.19, y, 0.55), scale=(0.004, 0.03, 0.02))
        r["no_outline"] = True
        ps.append(r)
    return _root("guardrail", ps)


def traffic_cone():
    o = m("cone_orange", "ff6a2a", gloss=0.3)
    w = m("cone_white", "f2efe8", gloss=0.3)
    ps = [T.prim("cube", "cone_base", m("cone_base", "1d1c22"), loc=(0, 0, 0.015), scale=(0.19, 0.19, 0.015), bevel=0.03),
          K.lathe("cone", [(0.0, 0.03), (0.16, 0.03), (0.035, 0.7), (0.0, 0.7)], (0, 0, 0), o, segs=32, axis='Z')]
    for k, (z0, z1) in enumerate(((0.3, 0.38), (0.48, 0.55))):
        r0, r1 = 0.16 - (z0 - 0.03) / 0.67 * 0.125, 0.16 - (z1 - 0.03) / 0.67 * 0.125
        b = K.lathe(f"band{k}", [(0.0, z0), (r0 + 0.002, z0), (r1 + 0.002, z1), (0.0, z1)], (0, 0, 0), w, segs=32, axis='Z')
        b["no_outline"] = True
        ps.append(b)
    return _root("traffic_cone", ps)


def road_flare():
    """Burning road flare (crash site): red tube, white-hot tip, glow."""
    ps = [K.lathe("flare", [(0.0, -0.13), (0.018, -0.13), (0.018, 0.13), (0.0, 0.13)], (0, 0, 0.02), m("flare_red", "c81a2a", gloss=0.3), segs=16)]
    ps[0].rotation_euler = (0, 0, D(20))
    tip = T.prim("sphere", "flare_fire", m("flare_fire", "fff0d0", emit=1.0, rim=0), loc=(0.125, 0.045, 0.03), scale=(0.03, 0.03, 0.04))
    tip["no_outline"] = True
    gl = T.prim("sphere", "flare_glow", m("flare_glow", "ff3a3a", emit=1.0, rim=0), loc=(0.13, 0.047, 0.06), scale=(0.05, 0.05, 0.08))
    gl["no_outline"] = True
    return _root("road_flare", ps + [tip, gl])


def lifeguard_tower():
    """Beach lifeguard hut on stilts: pastel boards, ramp, railing, flag pole
    (plain flag, no symbol)."""
    wall = m("hut_wall", "f3b5c8", gloss=0.1)
    trim = m("hut_trim", "9fe3dc", gloss=0.1)
    wood = m("hut_wood", "b08a64")
    ps = []
    for x in (-0.9, 0.9):
        for y in (-0.8, 0.8):
            ps.append(T.prim("cube", "stilt", wood, loc=(x, y, 0.85), scale=(0.06, 0.06, 0.85), bevel=0.01))
    ps.append(T.prim("cube", "deck", wood, loc=(0, -0.2, 1.72), scale=(1.15, 1.25, 0.05), bevel=0.01))
    ps.append(K.body("hut", [(-0.65, 1.77), (0.95, 1.77), (0.95, 3.0), (-0.65, 3.0)], 1.8, wall, rnd=0.03, keep=(0, 1, 2, 3)))
    for k in range(6):  # clapboard lines
        b = T.prim("cube", f"board{k}", m("hut_line", "c98a9e"), loc=(0, -0.66, 1.9 + k * 0.18), scale=(0.9, 0.006, 0.008))
        b["no_outline"] = True
        ps.append(b)
    ps.append(T.prim("cube", "window", m("hut_glass", "2a3a5a", gloss=1.4, rim=1.2), loc=(0, -0.665, 2.5), scale=(0.55, 0.01, 0.25), bevel=0.02))
    ps.append(T.prim("cube", "winframe", trim, loc=(0, -0.66, 2.5), scale=(0.6, 0.01, 0.3), bevel=0.02))
    ps.append(K.body("roof", [(-0.9, 2.98), (1.2, 2.98), (0.15, 3.5)], 2.2, trim, rnd=0.02, keep=(0, 1, 2)))
    ps.append(T.prim("cube", "ramp", wood, loc=(0, -2.1, 0.86), scale=(0.45, 1.0, 0.04), rot=(D(-42), 0, 0), bevel=0.01))
    for sx in (-1.12, 1.12):
        ps.append(K.tube(f"rail{sx}", [(sx, -1.4, 1.75), (sx, -1.4, 2.25), (sx, 1.0, 2.25)], 0.025, trim, res=2))
    ps.append(K.tube("rail_f", [(-1.12, -1.4, 2.25), (1.12, -1.4, 2.25)], 0.025, trim, res=2))
    ps.append(K.tube("flagpole", [(1.05, 0.9, 3.0), (1.05, 0.9, 4.4)], 0.02, m("pole", "e6e2da"), res=2))
    ps.append(K.body("flag", [(0.9, 4.0), (0.9, 4.4), (0.4, 4.3), (0.45, 4.1)], 0.01, m("flag", "e8782a"), rnd=0.003, x0=1.05))
    return _root("lifeguard_tower", ps)


def toolbox():
    """Rolling tool chest (garage): drawers, handles, castors, a rag."""
    red = m("chest_red", "8a1d24", gloss=0.6)
    steel = m("steel", "b9bcc4", gloss=1.0)
    ps = [T.prim("cube", "chest", red, loc=(0, 0, 0.55), scale=(0.35, 0.24, 0.45), bevel=0.02)]
    for k in range(6):
        z = 0.2 + k * 0.13 + (0.05 if k > 3 else 0)
        h = 0.05 if k < 4 else 0.035
        dr = T.prim("cube", f"drawer{k}", m("chest_dk", "6a151b", gloss=0.5), loc=(0, -0.242, z), scale=(0.32, 0.004, h), bevel=0.004)
        dr["no_outline"] = True
        ps.append(dr)
        ps.append(K.tube(f"handle{k}", [(-0.22, -0.255, z + h * 0.4), (0.22, -0.255, z + h * 0.4)], 0.006, steel, res=2, ow=0.5))
    for x in (-0.3, 0.3):
        for y in (-0.18, 0.18):
            ps.append(K.lathe(f"castor{x}{y}", [(0.0, -0.015), (0.04, -0.015), (0.04, 0.015), (0.0, 0.015)], (x, y, 0.045), m("castor", "2a2c33"), segs=14))
    ps.append(K.body("rag", [(-0.1, 1.0), (0.12, 1.0), (0.14, 0.86), (0.08, 0.7), (0.02, 0.82), (-0.06, 0.72), (-0.1, 0.9)], 0.04, m("rag", "c9a876"), rnd=0.015, x0=0.37))
    return _root("toolbox", ps)


def jerry_can():
    g = m("can_green", "4a5a3a", gloss=0.4)
    ps = [K.body("can", [(-0.17, 0.0), (0.17, 0.0), (0.17, 0.44), (0.1, 0.47), (-0.17, 0.47)], 0.16, g, rnd=0.02, keep=(0, 1))]
    for k in (-1, 1):  # the X stamp on the side (relief as a darker region)
        ps.append(K.tube(f"x{k}", [(-0.081, -0.12, 0.08 if k > 0 else 0.38), (-0.081, 0.12, 0.38 if k > 0 else 0.08)], 0.012, m("can_dk", "3a4a2e"), res=2, ow=0))
        ps[-1]["no_outline"] = True
    for y in (-0.05, 0.03, 0.11):
        ps.append(K.tube(f"handle{y}", [(0, y - 0.02, 0.47), (0, y, 0.53), (0, y + 0.02, 0.47)], 0.012, g, res=3, ow=0.6))
    ps.append(K.lathe("spout", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.05), (0.0, 0.05)], (0, 0.13, 0.45), m("can_cap", "2a2c33"), segs=14, axis='Z'))
    return _root("jerry_can", ps)


def road_sign(kind="arrow"):
    """Overhead-style freeway sign panel on a post: green, white border, arrows
    and blank bars (no text, no route numbers)."""
    ps = [K.tube("pole", [(0, 0.1, 0), (0, 0.1, 3.2)], 0.06, m("post", "2c2e36", gloss=0.3), res=2)]
    ps.append(T.prim("cube", "panel", m("sign_green", "1f6a4a", gloss=0.2), loc=(0, 0, 3.6), scale=(1.1, 0.03, 0.55), bevel=0.02))
    ps.append(T.prim("cube", "border", m("sign_white", "f2efe8"), loc=(0, 0.005, 3.6), scale=(1.06, 0.03, 0.51), bevel=0.015))
    ps.append(T.prim("cube", "inner", m("sign_green", "1f6a4a", gloss=0.2), loc=(0, -0.002, 3.6), scale=(1.02, 0.032, 0.47), bevel=0.01))
    for k, w in enumerate((0.55, 0.38)):
        b = T.prim("cube", f"bar{k}", m("sign_white", "f2efe8"), loc=(-0.3, -0.035, 3.75 - k * 0.2), scale=(w * 0.5, 0.002, 0.045))
        b["no_outline"] = True
        ps.append(b)
    ar = K.body("arrow", [(0.0, 0.0), (0.14, 0.0), (0.14, 0.24), (0.24, 0.24), (0.07, 0.42), (-0.1, 0.24), (0.0, 0.24)], 0.01, m("sign_white", "f2efe8"),
                rnd=0.0, smooth=0, keep=tuple(range(7)))
    ar.rotation_euler = (0, 0, D(90))
    ar.location = (0.65, -0.035, 3.35)
    ar["no_outline"] = True
    ps.append(ar)
    return _root("road_sign", ps)


def chainlink_fence(n=3, span=2.4, h=2.0):
    """Chain-link fence (moth lot): posts, top rail, diamond mesh as a
    see-through grid of thin wires, a torn flap."""
    import bmesh
    import bpy
    g = m("fence", "7d8088", gloss=0.5)
    ps = []
    L = n * span
    for k in range(n + 1):
        y = -L / 2 + k * span
        ps.append(K.tube(f"post{k}", [(0, y, 0), (0, y, h + 0.05)], 0.035, g, res=2))
    ps.append(K.tube("toprail", [(0, -L / 2, h), (0, L / 2, h)], 0.022, g, res=2))
    bm = bmesh.new()
    st = 0.12
    rnd = random.Random(4)
    for s in (-1, 1):
        y = -L / 2
        while y < L / 2:
            p0 = Vector((0, y, 0.05))
            p1 = Vector((0, y + s * h * 0.9, h - 0.03))
            if not (-L / 2 <= p1.y <= L / 2):
                t = ((L / 2 if s > 0 else -L / 2) - y) / (s * h * 0.9)
                p1 = p0.lerp(p1, t)
            if not (0.3 < y < 1.2 and rnd.random() < 0.6):  # torn gap
                v = p1 - p0
                M4 = Matrix.Translation((p0 + p1) / 2) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
                bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=0.0035, radius2=0.0035, depth=v.length, matrix=M4)
            y += st
    me = bpy.data.meshes.new("mesh")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("mesh", me)
    T.link(o)
    me.materials.append(g)
    o["no_outline"] = True
    ps.append(o)
    return _root("chainlink_fence", ps)


def dumpster():
    b = m("dumpster", "2f5a4a", gloss=0.3)
    ps = [K.body("bin", [(-0.9, 0.12), (0.9, 0.12), (1.0, 1.2), (-1.0, 1.2)], 1.1, b, rnd=0.03, keep=(0, 1, 2, 3))]
    ps[0].rotation_euler = (0, 0, D(90))
    ps.append(T.prim("cube", "lid", m("lid", "1d1c22", gloss=0.4), loc=(0, 0.1, 1.28), scale=(1.02, 0.6, 0.03), rot=(D(-12), 0, 0), bevel=0.01))
    for x in (-0.8, 0.8):
        for y in (-0.4, 0.4):
            ps.append(K.lathe(f"castor{x}{y}", [(0.0, -0.03), (0.07, -0.03), (0.07, 0.03), (0.0, 0.03)], (x, y, 0.07), m("castor", "2a2c33"), segs=14))
    rust = K.boxes("rust", [((-0.56 + k * 0.4, -0.555 + 0.0, 0.3 + (k % 2) * 0.3), (0.12, 0.004, 0.08), (0, 0, 0)) for k in range(4)], m("rust", "7a4a2a"))
    rust["no_outline"] = True
    ps.append(rust)
    return _root("dumpster", ps)


def sticker_loose(peel=0.55):
    """S18: the sticker held before it goes on the tank. Face up, with the white
    backing paper half peeled and curling away from one corner."""
    import bmesh
    import bpy
    pth = os.path.join(TEX, "sticker_0.png")
    ps = []
    sz = 0.09
    base = sz * 0.44  # lifted so the curl (below the sticker) clears the ground
    bpy.ops.mesh.primitive_plane_add(size=sz, location=(0, 0, base + 0.0012))
    face = bpy.context.active_object
    face.name = "sticker_face"
    face.data.materials.append(T.image_mat("sticker_loose_face", pth))
    face["no_outline"] = True
    ps.append(face)
    # backing paper: a grid that curls up along -Y from the peel line
    bm = bmesh.new()
    nx, ny = 6, 14
    rows = []
    for j in range(ny + 1):
        v = j / ny
        y = (v - 0.5) * sz
        z = base
        yy = y
        if v < peel:  # peeled part curls down and back under the sticker
            t = (peel - v) / peel
            ang = t * math.pi * 0.9
            rad = sz * 0.22
            y0 = (peel - 0.5) * sz
            yy = y0 - math.sin(ang) * rad
            z = base - (1 - math.cos(ang)) * rad
        rows.append([bm.verts.new(((i / nx - 0.5) * sz, yy, z)) for i in range(nx + 1)])
    for a, b in zip(rows[:-1], rows[1:]):
        for i in range(nx):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    me = bpy.data.meshes.new("backing")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("backing", me)
    T.link(o)
    me.materials.append(m("backing_paper", "f4f1ea", rim=0.6))
    sol = o.modifiers.new("thick", 'SOLIDIFY')
    sol.thickness = 0.0008
    for pg in me.polygons:
        pg.use_smooth = True
    o["ow"] = 0.4
    ps.append(o)
    return _root("sticker_loose", ps)


def moth_small():
    """V13 (S68-69): one small real moth, dusty grey-brown, wings half open.
    About 4 cm across; scale up for close-ups."""
    body = m("moth_body", "6a5a4a", rim=0.5)
    wing = m("moth_wing", "9a8a76", rim=0.8)
    vein = m("moth_vein", "5a4a3c", rim=0)
    ps = [T.prim("sphere", "thorax", body, loc=(0, -0.004, 0.004), scale=(0.0035, 0.005, 0.0032), sub=1),
          T.prim("sphere", "abdomen", body, loc=(0, 0.007, 0.003), scale=(0.0028, 0.009, 0.0026), sub=1),
          T.prim("sphere", "head", body, loc=(0, -0.0105, 0.004), scale=(0.0025, 0.0022, 0.0024), sub=1)]
    for sx in (-1, 1):
        ps.append(K.tube(f"antenna{sx}", [(sx * 0.001, -0.012, 0.005), (sx * 0.005, -0.017, 0.007), (sx * 0.009, -0.02, 0.008)],
                         [0.0004, 0.0004, 0.0009], body, res=3, ow=0.2))
        fw = [(-0.007, 0.0), (-0.005, 0.019), (0.012, 0.023), (0.017, 0.008), (0.009, 0.0)]     # forewing (y, x-out), swept back
        hw = [(0.0, 0.0), (0.004, 0.013), (0.013, 0.014), (0.015, 0.003)]                        # hindwing
        for k, (pts, z) in enumerate(((fw, 0.0045), (hw, 0.0038))):
            w = K.flat(f"wing{sx}{k}", [(sx * (0.002 + xo), y) for y, xo in pts], wing, z=z, thick=0.0004)
            w.rotation_euler = (0, sx * D(-14), 0)
            w["ow"] = 0.25
            ps.append(w)
        ps.append(K.tube(f"vein{sx}", [(sx * 0.003, -0.006, 0.0052), (sx * 0.011, 0.004, 0.0052), (sx * 0.017, 0.012, 0.0052)], 0.0003, vein, res=2, ow=0))
        ps[-1]["no_outline"] = True
        spot = T.prim("sphere", f"spot{sx}", vein, loc=(sx * 0.012, 0.002, 0.0052), scale=(0.0018, 0.0018, 0.0003))
        spot["no_outline"] = True
        ps.append(spot)
    return _root("moth_small", ps)


def gauge_cluster(kind="tft"):
    """Dash for the POV shots (S03, S04, S33, S36): hooded housing + glowing face.
    Graphic only, no numbers or text. kind 'tft' (superbike) or 'dial' (cruiser)."""
    path = K.gauge_texture(kind)
    blk = m("dash_black", "121116", gloss=0.3)
    if kind == "tft":
        ps = [T.prim("cube", "dash_box", blk, loc=(0, 0, 0.05), scale=(0.1, 0.03, 0.055), bevel=0.012),
              T.prim("cube", "dash_hood", blk, loc=(0, -0.02, 0.112), scale=(0.105, 0.035, 0.006), rot=(D(-12), 0, 0), bevel=0.004)]
        sc = T.prim("plane", "dash_face", T.image_mat("gauge_tft_prop", path), loc=(0, 0.031, 0.05), scale=(0.088, 0.044, 1), rot=(D(90), 0, D(180)))
    else:
        ps = [K.lathe("dash_cup", [(0.0, -0.05), (0.055, -0.05), (0.06, 0.0), (0.064, 0.008), (0.0, 0.008)], (0, 0, 0.06), m("chrome", "d4d8de", gloss=1.1), segs=36, axis='Y')]
        sc = T.prim("plane", "dash_face", T.image_mat("gauge_dial_prop", path), loc=(0, 0.009, 0.06), scale=(0.055, 0.055, 1), rot=(D(90), 0, D(180)))
    sc["no_outline"] = True
    ps.append(sc)
    return _root("gauge_cluster", ps)


PROPS = {
    "helmet_him_full": lambda: helmet("him", "full"), "helmet_her_full": lambda: helmet("her", "full"),
    "helmet_him_open": lambda: helmet("him", "open"),
    "tank_sticker0": lambda: sticker_tank(0), "tank_sticker3": lambda: sticker_tank(3),
    "cigarette": cigarette, "phone": phone, "phone_up": lambda: phone(False), "wrench": wrench, "mirror": mirror_part, "exhaust": exhaust_quiet,
    "petrol_pump": petrol_pump, "lamp_post": lamp_post, "lamp_post_bent": lambda: lamp_post(True), "palm": palm,
    "hospital_bed": hospital_bed, "sheet_over_bike": sheet_over_bike,
    "guardrail": guardrail, "guardrail_bent": lambda: guardrail(bent=0.6), "traffic_cone": traffic_cone, "road_flare": road_flare,
    "lifeguard_tower": lifeguard_tower, "toolbox": toolbox, "jerry_can": jerry_can, "road_sign": road_sign,
    "chainlink_fence": chainlink_fence, "dumpster": dumpster, "sticker_loose": sticker_loose, "moth_small": moth_small,
    "gauge_cluster": gauge_cluster, "gauge_dial": lambda: gauge_cluster("dial"),
}
