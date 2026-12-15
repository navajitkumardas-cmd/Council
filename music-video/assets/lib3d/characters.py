"""Procedural, posable 3D characters: HIM (two outfits), HER (two outfits), THE MOTH MAN.

A character = proportions + outfit + pose. A pose is a set of joint angles
(forward kinematics). The body is rebuilt for each pose from a joint graph
with the Skin modifier, so any pose can be rendered: posing is just numbers.
"""
import math
import os

from mathutils import Matrix, Vector

from . import toon as T

D = math.radians
HERE = os.path.dirname(__file__)
TEX = os.path.join(HERE, "..", "build", "tex")


def Rx(a): return Matrix.Rotation(D(a), 3, 'X')
def Ry(a): return Matrix.Rotation(D(a), 3, 'Y')
def Rz(a): return Matrix.Rotation(D(a), 3, 'Z')


DOWN = Vector((0, 0, -1))
UP = Vector((0, 0, 1))

# ------------------------------------------------------------------ proportions
BODY = {
    "him": dict(h=1.0, pelvis=0.98, spine=0.18, chest=0.2, neck=0.11, head=0.118, sw=0.205, hw=0.095,
                ua=0.30, fa=0.27, th=0.45, sh=0.45, foot=0.25,
                r=dict(pelvis=(0.15, 0.11), spine=(0.135, 0.1), chest=(0.175, 0.12), neck=(0.055, 0.055),
                       sho=(0.06, 0.06), elb=(0.045, 0.045), wri=(0.036, 0.032),
                       hip=(0.085, 0.085), knee=(0.058, 0.058), ank=(0.042, 0.042))),
    "her": dict(h=0.93, pelvis=0.99, spine=0.17, chest=0.19, neck=0.115, head=0.112, sw=0.17, hw=0.1,
                ua=0.29, fa=0.26, th=0.47, sh=0.45, foot=0.23,
                r=dict(pelvis=(0.138, 0.1), spine=(0.112, 0.082), chest=(0.145, 0.105), neck=(0.045, 0.045),
                       sho=(0.048, 0.048), elb=(0.036, 0.036), wri=(0.03, 0.027),
                       hip=(0.075, 0.075), knee=(0.05, 0.05), ank=(0.035, 0.035))),
}
BODY["moth"] = dict(BODY["him"], pelvis=0.96)

# ------------------------------------------------------------------ poses (degrees)
# lean: torso forward; twist: torso yaw; hpitch/hyaw: head
# per side (l/r): sp shoulder pitch fwd, sb abduct, ey forearm yaw inward, eb elbow bend,
#                 hp hip pitch fwd, hb hip abduct, kb knee bend, fp foot pitch
Z = dict(sp=0, sb=8, ey=0, eb=8, hp=0, hb=2, kb=0, fp=0)


def side(**kw):
    d = dict(Z)
    d.update(kw)
    return d


POSES = {
    "a_pose": dict(lean=0, twist=0, hpitch=0, hyaw=0, l=side(sb=32, eb=6), r=side(sb=32, eb=6)),
    "stand": dict(lean=2, twist=0, hpitch=-2, hyaw=0, l=side(sp=-4, sb=9, eb=12), r=side(sp=4, sb=8, eb=18, hp=6, kb=8, hb=3)),
    "arms_crossed": dict(lean=-2, twist=0, hpitch=4, hyaw=-8, l=side(sp=30, sb=6, ey=80, eb=78, hb=6),
                         r=side(sp=34, sb=6, ey=86, eb=74, hp=4, kb=6, hb=8)),
    "ride_sport": dict(lean=52, twist=0, hpitch=-38, hyaw=0, l=side(sp=62, sb=16, eb=58, hp=78, hb=14, kb=128, fp=10),
                       r=side(sp=62, sb=16, eb=58, hp=78, hb=14, kb=128, fp=10)),
    "ride_cruiser": dict(lean=-6, twist=0, hpitch=2, hyaw=0, l=side(sp=52, sb=26, eb=18, hp=72, hb=12, kb=58, fp=-12),
                         r=side(sp=52, sb=26, eb=18, hp=72, hb=12, kb=58, fp=-12)),
    "ride_bobber": dict(lean=10, twist=0, hpitch=-6, hyaw=0, l=side(sp=48, sb=18, eb=30, hp=80, hb=10, kb=88),
                        r=side(sp=48, sb=18, eb=30, hp=80, hb=10, kb=88)),
    "zombie": dict(lean=14, twist=6, hpitch=-14, hyaw=6, l=side(sp=70, sb=6, eb=10, hp=18, kb=22, hb=4),
                   r=side(sp=58, sb=10, eb=24, hp=-10, kb=8, hb=4)),
    "sit_floor": dict(lean=22, twist=0, hpitch=18, hyaw=0, l=side(sp=40, sb=12, ey=30, eb=70, hp=88, hb=16, kb=120),
                      r=side(sp=40, sb=12, ey=30, eb=70, hp=80, hb=12, kb=126)),
    "smoke": dict(lean=4, twist=-10, hpitch=8, hyaw=24, l=side(sp=-2, sb=6, eb=10), r=side(sp=40, sb=-10, ey=40, eb=128, hp=5, kb=6)),
}


# ------------------------------------------------------------------ skeleton
def skeleton(kind, pose):
    B = BODY[kind]
    s = B["h"]
    P = POSES[pose] if isinstance(pose, str) else pose
    J = {}
    Rt = Rz(P["twist"]) @ Rx(P["lean"])
    Rh = Rz(P["twist"] * 0.25)
    pel = Vector((0, 0, B["pelvis"] * s))
    J["pelvis"] = pel
    J["spine"] = pel + Rt @ Vector((0, 0, B["spine"] * s))
    J["chest"] = pel + Rt @ Vector((0, 0.01, (B["spine"] + B["chest"]) * s))
    J["neck"] = J["chest"] + Rt @ Vector((0, 0.01, B["neck"] * s))
    Rhd = Rt @ Rz(P["hyaw"]) @ Rx(P["hpitch"])
    J["head"] = J["neck"] + Rhd @ Vector((0, -0.012, B["head"] * 1.02 * s))
    J["Rhead"] = Rhd
    J["Rt"] = Rt
    for name, sg in (("l", 1), ("r", -1)):
        p = P[name]
        sho = J["chest"] + Rt @ Vector((sg * B["sw"] * s, 0.012, -0.035 * s))
        Rua = Rt @ Ry(-sg * p["sb"]) @ Rx(-p["sp"])
        elb = sho + Rua @ DOWN * (B["ua"] * s)
        Rfa = Rt @ Rz(-sg * p["ey"]) @ Ry(-sg * p["sb"]) @ Rx(-(p["sp"] + p["eb"]))
        wri = elb + Rfa @ DOWN * (B["fa"] * s)
        hand = wri + Rfa @ DOWN * (0.085 * s)
        hip = pel + Rh @ Vector((sg * B["hw"] * s, 0, -0.03 * s))
        Rth = Rh @ Ry(-sg * p["hb"]) @ Rx(-p["hp"])
        knee = hip + Rth @ DOWN * (B["th"] * s)
        Rsh = Rh @ Ry(-sg * p["hb"] * 0.6) @ Rx(-p["hp"] + p["kb"])
        ank = knee + Rsh @ DOWN * (B["sh"] * s)
        Rft = Rh @ Rx(p["fp"])
        toe = ank + Rft @ Vector((0, -B["foot"] * s, -0.045 * s))
        J.update({f"sho_{name}": sho, f"elb_{name}": elb, f"wri_{name}": wri, f"hand_{name}": hand,
                  f"hip_{name}": hip, f"knee_{name}": knee, f"ank_{name}": ank, f"toe_{name}": toe,
                  f"Rfa_{name}": Rfa, f"Rft_{name}": Rft})
    return J


def lift_to_ground(J, ground=0.0):
    """For standing poses: drop the skeleton so the lowest foot touches the ground."""
    low = min(J["toe_l"].z, J["toe_r"].z, J["ank_l"].z - 0.05, J["ank_r"].z - 0.05)
    d = Vector((0, 0, ground - low + 0.035))
    for k, v in J.items():
        if isinstance(v, Vector):
            J[k] = v + d
    return J


# ------------------------------------------------------------------ outfits
def C(hexs):
    hexs = hexs.lstrip("#")
    return tuple(int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4))


PAL = {
    "skin_him": C("d9a585"), "skin_her": C("e8b799"),
    "hair_him": C("2b1d18"), "hair_her": C("3a2419"),
    "black_leather": C("1d1b22"), "red": C("c8202c"), "white": C("ece6da"),
    "tan": C("c9b08e"), "dark_jeans": C("2c2f3a"), "charcoal": C("3a3840"),
    "boot": C("1a1718"), "crop": C("15141a"), "jeans_light": C("8fa3b8"),
    "cream": C("efe1c4"), "orange": C("e8692a"), "gold": C("f2b33c"),
    "bandage": C("e7dfcc"), "torn": C("26232b"), "belt": C("2a2220"), "eye": C("1a1012"),
    "lip": C("b5655d"), "brow": C("2b1d18"),
}

OUTFITS = {
    # region -> material colour key
    "him_race": dict(torso="black_leather", arms="black_leather", stripe="red", legs="dark_jeans", boots="boot",
                     hands="black_leather", skin="skin_him", hair="hair_him", trim="red", collar="red"),
    "him_worn": dict(torso="tan", arms="tan", stripe=None, legs="charcoal", boots="belt", hands="skin_him",
                     skin="skin_him", hair="hair_him", trim="white", collar="tan", shirt="crop"),
    "her_street": dict(torso="crop", arms="skin_her", legs="jeans_light", boots="boot", hands="skin_her",
                       skin="skin_her", hair="hair_her", midriff=True, belt=True),
    "her_race": dict(torso="cream", arms="cream", stripe="orange", legs="jeans_light", boots="boot",
                     hands="black_leather", skin="skin_her", hair="hair_her", trim="orange", collar="orange", patch=True),
    "moth": dict(torso="torn", arms="torn", stripe=None, legs="dark_jeans", boots="skin_him", hands="skin_him",
                 skin="skin_him", hair=None, bandage=True, barefoot=True),
}

_MAT = {}


def mat(key, **kw):
    k = (key, tuple(sorted(kw.items())))
    if k not in _MAT:
        _MAT[k] = T.toon(key, PAL[key], **kw)
    return _MAT[k]


def reset_cache():
    _MAT.clear()


# ------------------------------------------------------------------ body building
SK = 1.16  # skin+subsurf shrinks the hull; compensate
BULGE = {("sho", "elb"): 1.08, ("elb", "wri"): 1.12, ("hip", "knee"): 1.06, ("knee", "ank"): 1.14}


def _skin(name, J, chain_edges, radii, m, scale=1.0, sub=2):
    # add a mid joint on limbs for muscle shape (upper arm, forearm, thigh, calf)
    J = dict(J)
    radii = dict(radii)
    new_edges = []
    for a, b in chain_edges:
        key = (a.split("_")[0], b.split("_")[0])
        if key in BULGE and a in radii and b in radii:
            mid = f"{a}~{b}"
            t = 0.38 if key[0] in ("knee", "elb") else 0.45
            J[mid] = J[a].lerp(J[b], t)
            ra, rb = radii[a], radii[b]
            radii[mid] = tuple(max(x, y) * BULGE[key] for x, y in zip(ra, rb))
            new_edges += [(a, mid), (mid, b)]
        else:
            new_edges.append((a, b))
    chain_edges = new_edges
    scale *= SK
    names = sorted({n for e in chain_edges for n in e}, key=lambda n: list(J).index(n))
    idx = {n: i for i, n in enumerate(names)}
    verts = [tuple(J[n]) for n in names]
    edges = [(idx[a], idx[b]) for a, b in chain_edges]
    rr = [tuple(x * scale for x in radii[n]) for n in names]
    return T.skin_body(name, verts, edges, rr, m, sub=sub, root=idx[names[0]])


def build(kind="him", outfit="him_race", pose="stand", name=None, helmet=None, ground=True, wind=0.0, loc=(0, 0, 0), heading=0):
    """Build a posed character. Returns the root empty (all parts parented)."""
    name = name or f"{kind}_{outfit}"
    B = BODY[kind]
    s = B["h"]
    O = OUTFITS[outfit]
    J = skeleton(kind, pose)
    if ground:
        J = lift_to_ground(J)
    R = B["r"]
    parts = []
    # extra joints for radius control
    J["clav_l"] = J["chest"] + J["Rt"] @ Vector((0.09 * s, 0.01, 0.02))
    J["clav_r"] = J["chest"] + J["Rt"] @ Vector((-0.09 * s, 0.01, 0.02))
    rad = {"pelvis": R["pelvis"], "spine": R["spine"], "chest": R["chest"], "neck": R["neck"],
           "clav_l": (0.07, 0.07), "clav_r": (0.07, 0.07),
           "sho_l": R["sho"], "sho_r": R["sho"], "elb_l": R["elb"], "elb_r": R["elb"],
           "wri_l": R["wri"], "wri_r": R["wri"], "hip_l": R["hip"], "hip_r": R["hip"],
           "knee_l": R["knee"], "knee_r": R["knee"], "ank_l": R["ank"], "ank_r": R["ank"]}
    jacket = O["torso"] not in ("crop",)
    thick = 1.12 if jacket and kind != "moth" else 1.0
    # torso
    if O.get("midriff"):
        parts.append(_skin(f"{name}_waist", J, [("pelvis", "spine")], rad, mat(O["skin"]), 0.96))
        top_edges = [("spine", "chest"), ("chest", "neck"), ("chest", "clav_l"), ("clav_l", "sho_l"),
                     ("chest", "clav_r"), ("clav_r", "sho_r")]
        parts.append(_skin(f"{name}_top", J, top_edges, rad, mat(O["torso"]), 1.04))
        # belt
        parts.append(_ring(f"{name}_belt", J["pelvis"] + J["Rt"] @ Vector((0, 0, -0.02)), J["Rt"], 0.162 * s, 0.118 * s, 0.016, mat("belt")))
    else:
        edges = [("pelvis", "spine"), ("spine", "chest"), ("chest", "neck"), ("chest", "clav_l"),
                 ("clav_l", "sho_l"), ("chest", "clav_r"), ("clav_r", "sho_r")]
        trad = dict(rad, spine=tuple(x * (0.9 if thick > 1 else 1.0) for x in rad["spine"]))
        parts.append(_skin(f"{name}_torso", J, edges, trad, mat(O["torso"]), thick))
    # neck + head
    parts.append(_skin(f"{name}_neck", J, [("chest", "neck")], dict(rad, chest=(0.06, 0.06)), mat(O["skin"]), 0.95, sub=1))
    # arms
    for sd in "lr":
        arm_m = mat(O["arms"])
        parts.append(_skin(f"{name}_arm_{sd}", J, [(f"sho_{sd}", f"elb_{sd}"), (f"elb_{sd}", f"wri_{sd}")], rad, arm_m, thick))
        if O.get("midriff"):  # short sleeve
            mid = J[f"sho_{sd}"].lerp(J[f"elb_{sd}"], 0.35)
            J[f"slv_{sd}"] = mid
            parts.append(_skin(f"{name}_sleeve_{sd}", J, [(f"sho_{sd}", f"slv_{sd}")],
                               dict(rad, **{f"slv_{sd}": (0.05, 0.05)}), mat(O["torso"]), 1.12, sub=1))
        if O.get("stripe"):
            for t in (0.55, 0.62):
                c = J[f"sho_{sd}"].lerp(J[f"elb_{sd}"], t) if t < 0.6 else J[f"elb_{sd}"].lerp(J[f"wri_{sd}"], 0.25)
                d = (J[f"elb_{sd}"] - J[f"sho_{sd}"]).normalized() if t < 0.6 else (J[f"wri_{sd}"] - J[f"elb_{sd}"]).normalized()
                parts.append(_band(f"{name}_stripe_{sd}{t}", c, d, 0.052 * s, 0.022, mat(O["stripe"])))
        parts.append(_hand(f"{name}_hand_{sd}", J, sd, mat(O["hands"]), glove=O["hands"] == "black_leather", s=s))
    # legs
    baggy = 1.12 if O["legs"] == "jeans_light" else 1.0
    for sd in "lr":
        leg_r = dict(rad)
        leg_r[f"ank_{sd}"] = tuple(x * (1.5 if baggy > 1.2 else 1.1) for x in R["ank"])
        leg_r["pelvis"] = tuple(x * 0.9 for x in R["pelvis"])
        parts.append(_skin(f"{name}_leg_{sd}", J, [("pelvis", f"hip_{sd}"), (f"hip_{sd}", f"knee_{sd}"), (f"knee_{sd}", f"ank_{sd}")], leg_r, mat(O["legs"]), baggy))
        parts.append(_foot(f"{name}_foot_{sd}", J, sd, mat(O["boots"]), bare=O.get("barefoot"), s=s))
    # head
    hp = _head(name, kind, J, O, s, helmet, wind)
    parts += hp
    # jacket details
    if jacket and kind != "moth":
        parts += _jacket_details(name, J, O, s)
    if kind == "moth":
        parts += _moth_extras(name, J, s)
    root = T.empty(name, loc)
    for p in parts:
        p.parent = root
    root.rotation_euler = (0, 0, D(heading))
    root["joints"] = {k: list(v) for k, v in J.items() if isinstance(v, Vector)}
    return root, J


def _ring(name, c, Rt, rx, ry, thick, m):
    pts = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        pts.append(c + Rt @ Vector((math.cos(a) * rx, math.sin(a) * ry, 0)))
    o = T.tube(name, [tuple(p) for p in pts], [thick] * 16, m, closed=True)
    return T.to_mesh(o)


def _band(name, c, d, r, w, m):
    o = T.prim("cyl", name, m, loc=tuple(c), scale=(r, r, w))
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def _hand(name, J, sd, m, glove=False, s=1.0):
    w, h, Rfa = J[f"wri_{sd}"], J[f"hand_{sd}"], J[f"Rfa_{sd}"]
    c = w.lerp(h, 0.55)
    o = T.prim("sphere", name, m, loc=tuple(c), scale=(0.03 * s, 0.042 * s, 0.06 * s), sub=1)
    o.rotation_euler = Rfa.to_euler()
    sg = 1 if sd == "l" else -1
    th = T.prim("sphere", name + "_thumb", m, loc=tuple(w.lerp(h, 0.45) + Rfa @ Vector((-sg * 0.02, -0.03, 0)) * s),
                scale=(0.016 * s, 0.016 * s, 0.035 * s), sub=1)
    th.rotation_euler = (Rfa @ Rx(-25)).to_euler()
    th.parent = None
    if glove:
        cuff = _band(name + "_cuff", w + (h - w) * 0.05, (h - w).normalized(), 0.044 * s, 0.03, m)
        return _join([o, th, cuff], name)
    return _join([o, th], name)


def _foot(name, J, sd, m, bare=False, s=1.0):
    a, t, Rft = J[f"ank_{sd}"], J[f"toe_{sd}"], J[f"Rft_{sd}"]
    c = a.lerp(t, 0.5) + Vector((0, 0, -0.012))
    o = T.prim("cube", name, m, loc=tuple(c), scale=(0.05 * s, 0.14 * s, 0.045 * s), sub=2, bevel=0.02)
    o.rotation_euler = Rft.to_euler()
    if not bare:
        shaft = T.prim("cyl", name + "_shaft", m, loc=tuple(a + Vector((0, 0, 0.06))), scale=(0.052 * s, 0.056 * s, 0.09 * s), sub=1)
        sole = T.prim("cube", name + "_sole", mat("boot") if m.name != "boot" else m, loc=tuple(c + Vector((0, 0, -0.04 * s))),
                      scale=(0.054 * s, 0.15 * s, 0.012 * s), bevel=0.01)
        sole.rotation_euler = Rft.to_euler()
        return _join([o, shaft, sole], name)
    return o


def _join(objs, name):
    import bpy
    for o in objs:
        for mo in o.modifiers:
            pass
    ctx = bpy.context
    for ob in ctx.view_layer.objects:
        ob.select_set(False)
    # apply modifiers so join keeps shapes
    for o in objs:
        ctx.view_layer.objects.active = o
        o.select_set(True)
        for mo in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mo.name)
            except Exception:
                pass
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    ctx.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = ctx.active_object
    j.name = name
    for p in j.data.polygons:
        p.use_smooth = True
    return j


def _head(name, kind, J, O, s, helmet, wind):
    import bpy
    parts = []
    c, Rh = J["head"], J["Rhead"]
    hr = BODY[kind]["head"] * s
    skin = mat(O["skin"])
    # skull + jaw from a deformed sphere
    o = T.prim("sphere", f"{name}_head", skin, loc=(0, 0, 0), scale=(1, 1, 1), segments=40, ring_count=24)
    me = o.data
    fem = kind == "her"
    for v in me.vertices:
        x, y, z = v.co
        sx, sy, sz = (0.80 if fem else 0.84), 0.95, 1.08
        if z < 0:  # jaw taper
            t = -z
            k = 1 - (0.30 if fem else 0.24) * t ** 1.4
            sx *= k
            sy *= 1 - 0.12 * t
            if y < 0:
                sy *= 1 - 0.05 * t
        if y < -0.2 and abs(z + 0.25) < 0.4:  # cheek / face plane flatten
            sy *= 0.96
        v.co = Vector((x * sx, y * sy, z * sz)) * hr
    o.location = c
    o.rotation_euler = Rh.to_euler()
    sub = o.modifiers.new("sub", 'SUBSURF')
    sub.levels = sub.render_levels = 1
    parts.append(o)

    def at(local):
        return tuple(c + Rh @ (Vector(local) * hr))

    # ears
    for sg in (1, -1):
        e = T.prim("sphere", f"{name}_ear{sg}", skin, loc=at((sg * 0.76, 0.08, -0.08)), scale=(0.014 * s, 0.03 * s, 0.045 * s), sub=1)
        e.rotation_euler = (Rh @ Rz(sg * 15)).to_euler()
        parts.append(e)
    face_visible = not (helmet == "full" or O.get("bandage"))
    if face_visible:
        # nose
        n = T.prim("cone", f"{name}_nose", skin, loc=at((0, -0.93, -0.1)), scale=(0.022 * s, 0.03 * s, 0.05 * s), vertices=8, sub=1)
        n.rotation_euler = (Rh @ Rx(-160)).to_euler()
        parts.append(n)
        eyem = mat("eye", rim=0.0)
        for sg in (1, -1):
            ey = T.prim("sphere", f"{name}_eye{sg}", eyem, loc=at((sg * 0.36, -0.86, 0.08)),
                        scale=(0.019 * s, 0.008 * s, (0.012 if fem else 0.0095) * s), sub=1)
            ey.rotation_euler = (Rh @ Rz(sg * 18) @ Ry(sg * (-8 if fem else 4))).to_euler()
            ey["no_outline"] = True
            parts.append(ey)
            br = T.prim("cube", f"{name}_brow{sg}", mat("brow", rim=0.0), loc=at((sg * 0.36, -0.88, 0.3)),
                        scale=(0.024 * s, 0.005 * s, 0.0045 * s), sub=1)
            br.rotation_euler = (Rh @ Rz(sg * 16) @ Ry(sg * (6 if fem else -6))).to_euler()
            br["no_outline"] = True
            parts.append(br)
        mo = T.prim("cube", f"{name}_mouth", mat("lip", rim=0.0), loc=at((0, -0.86, -0.42)),
                    scale=(0.026 * s, 0.005 * s, 0.004 * s), sub=1)
        mo.rotation_euler = Rh.to_euler()
        mo["no_outline"] = True
        parts.append(mo)
    # hair
    if O.get("hair") and helmet != "full":
        parts += _hair(name, kind, c, Rh, hr, mat(O["hair"]), wind, helmet)
    if O.get("bandage"):
        parts += _bandages(name, c, Rh, hr)
    if helmet:
        parts += helmet_parts(name, kind, c, Rh, hr, helmet)
    return parts


def _hair(name, kind, c, Rh, hr, m, wind, helmet):
    import random
    rnd = random.Random(7 if kind == "him" else 11)
    out = []

    def P(x, y, z):
        return tuple(c + Rh @ (Vector((x, y, z)) * hr))
    if kind == "him":
        # messy wavy crop: a cap plus tousled locks
        cap = T.prim("sphere", f"{name}_haircap", m, loc=P(0, 0.14, 0.36), scale=(0.9 * hr, 0.94 * hr, 0.74 * hr), sub=1)
        cap.rotation_euler = Rh.to_euler()
        out.append(cap)
        if helmet == "open":
            return out
        for i in range(16):
            a = rnd.uniform(-2.6, 2.6)
            el = rnd.uniform(0.2, 0.9)
            bx, by, bz = math.sin(a) * math.cos(el) * 0.95, -math.cos(a) * math.cos(el) * 0.95 + 0.08, math.sin(el) * 0.95 + 0.12
            front = by < -0.3
            dx, dy, dz = bx * 0.25 + rnd.uniform(-0.15, 0.15), (by * 0.2 - 0.25 if front else by * 0.35), (-0.35 if front else rnd.uniform(-0.3, 0.1))
            pts = [P(bx * 0.8, by * 0.8, bz * 0.95), P(bx + dx * 0.5, by + dy * 0.5, bz + 0.12), P(bx + dx, by + dy, bz + dz)]
            o = T.tube(f"{name}_lock{i}", pts, [0.3 * hr, 0.22 * hr, 0.03 * hr], m, res=6)
            o.scale = (1, 1, 1)
            out.append(T.to_mesh(o))
    else:
        cap = T.prim("sphere", f"{name}_haircap", m, loc=P(0, 0.12, 0.34), scale=(0.88 * hr, 0.94 * hr, 0.76 * hr), sub=1)
        cap.rotation_euler = Rh.to_euler()
        out.append(cap)
        n = 30
        for i in range(n):
            a = -2.3 + 4.6 * i / (n - 1)
            bx, by = math.sin(a) * 0.86, -math.cos(a) * 0.86 + 0.1
            if by < -0.55:  # leave the face open, side part fringe
                continue
            ln = rnd.uniform(2.4, 3.1)
            wx = wind * (0.9 + rnd.uniform(0, 0.6))
            pts = [P(bx * 0.9, by * 0.9, 0.62), P(bx * 1.08, by * 1.08 + 0.1, 0.0),
                   P(bx * 1.12 + wx * 0.3, by * 1.1 + 0.2 + wx * 0.6, -ln * 0.5),
                   P(bx * 1.0 + wx * 0.8, by * 1.0 + 0.3 + wx * 1.4, -ln + wx * 0.6)]
            o = T.tube(f"{name}_strand{i}", pts, [0.2 * hr, 0.22 * hr, 0.17 * hr, 0.04 * hr], m, res=6)
            out.append(T.to_mesh(o))
        # fringe
        for i, (fx, fz) in enumerate([(-0.45, 0.5), (-0.15, 0.62), (0.2, 0.6)]):
            pts = [P(fx, -0.7, fz + 0.25), P(fx * 1.3, -0.97, fz - 0.05), P(fx * 1.6, -0.9, fz - 0.45)]
            out.append(T.to_mesh(T.tube(f"{name}_fringe{i}", pts, [0.12 * hr, 0.1 * hr, 0.02 * hr], m, res=6)))
    return out


def helmet_parts(name, kind, c, Rh, hr, style):
    """style: 'full' (full-face, visor), 'open' (open-face)."""
    out = []

    def P(x, y, z):
        return tuple(c + Rh @ (Vector((x, y, z)) * hr))
    if kind == "her":
        shell, visor = T.toon("helmet_her", C("121116"), gloss=0.9), T.toon("visor_gold", C("f2b33c"), shadow=C("8a4a12"), gloss=1.2, rim=1.4)
    else:
        shell, visor = T.toon("helmet_him", C("16151a"), gloss=0.8), T.toon("visor_smoke", C("2a2c38"), shadow=C("0d0e14"), gloss=1.3, rim=1.2)
    if style == "full":
        h = T.prim("sphere", f"{name}_helmet", shell, loc=P(0, 0.08, 0.1), scale=(1.18 * hr, 1.24 * hr, 1.24 * hr), sub=1, segments=40, ring_count=24)
        h.rotation_euler = Rh.to_euler()
        chin = T.prim("sphere", f"{name}_chin", shell, loc=P(0, -0.38, -0.6), scale=(0.98 * hr, 0.9 * hr, 0.62 * hr), sub=1)
        chin.rotation_euler = Rh.to_euler()
        v = T.prim("sphere", f"{name}_visor", visor, loc=P(0, -0.3, 0.12), scale=(1.12 * hr, 0.93 * hr, 0.6 * hr), sub=1, segments=40, ring_count=20)
        v.rotation_euler = (Rh @ Rx(-8)).to_euler()
        out += [h, chin, v]
        if kind == "him":  # red racing stripe
            st = T.prim("cube", f"{name}_hstripe", mat("red"), loc=P(0, 0.05, 1.38), scale=(0.14 * hr, 1.1 * hr, 0.03 * hr), sub=2)
            st.rotation_euler = Rh.to_euler()
            out.append(st)
    else:  # open face, matte, with a peak
        sh2 = T.toon("helmet_open", C("4a4540"), gloss=0.25)
        h = T.prim("sphere", f"{name}_helmet", sh2, loc=P(0, 0.08, 0.28), scale=(1.12 * hr, 1.15 * hr, 1.0 * hr), sub=1, segments=40, ring_count=24)
        h.rotation_euler = Rh.to_euler()
        rim = T.prim("torus", f"{name}_hrim", mat("belt"), loc=P(0, 0.08, -0.05), major_radius=1.0, minor_radius=0.06)
        rim.scale = (1.12 * hr, 1.15 * hr, 1.0 * hr)
        rim.rotation_euler = Rh.to_euler()
        out += [h, rim]
    return out


def _bandages(name, c, Rh, hr):
    import random
    rnd = random.Random(3)
    m = mat("bandage")
    out = []
    for i in range(9):
        z = -0.75 + i * 0.2
        tilt = rnd.uniform(-14, 14)
        o = T.prim("torus", f"{name}_bnd{i}", m, loc=tuple(c + Rh @ (Vector((0, 0, z)) * hr)), major_radius=1.0, minor_radius=0.1)
        k = math.sqrt(max(0.05, 1 - (z / 1.1) ** 2))
        o.scale = (0.9 * k * hr, 1.0 * k * hr, 1.0 * hr * 0.9)
        o.rotation_euler = (Rh @ Rx(tilt) @ Ry(rnd.uniform(-8, 8))).to_euler()
        out.append(o)
    # loose trailing ends
    for i in range(2):
        pts = [tuple(c + Rh @ (Vector(p) * hr)) for p in ([(0.5, 0.75, 0.2), (0.7, 1.3, -0.3), (0.6, 1.6, -1.2)] if i == 0
                                                        else [(-0.4, 0.8, -0.3), (-0.6, 1.2, -0.9), (-0.5, 1.4, -1.7)])]
        out.append(T.to_mesh(T.tube(f"{name}_tail{i}", pts, [0.1 * hr, 0.09 * hr, 0.07 * hr], m)))
    eyeg = T.toon("eye_glint", C("ffd36a"), emit=1.0, rim=0)
    for sg in (1, -1):
        g = T.prim("sphere", f"{name}_glint{sg}", eyeg, loc=tuple(c + Rh @ (Vector((sg * 0.34, -1.02, 0.08)) * hr)),
                   scale=(0.012, 0.006, 0.009))
        g["no_outline"] = True
        out.append(g)
    return out


def _jacket_details(name, J, O, s):
    out = []
    Rt = J["Rt"]
    # zipper / front seam
    top = J["neck"] + Rt @ Vector((0.0, -0.06, -0.05))
    bot = J["pelvis"] + Rt @ Vector((0.02, -0.132, -0.02))
    mid = J["spine"] + Rt @ Vector((0.015, -0.125, 0.05))
    out.append(T.to_mesh(T.tube(f"{name}_zip", [tuple(top), tuple(mid), tuple(bot)], [0.006, 0.006, 0.006], mat(O.get("trim") or "white"))))
    # collar
    col = _ring(f"{name}_collar", J["neck"] + Rt @ Vector((0, 0.0, -0.05)), Rt, 0.07 * s, 0.066 * s, 0.024, mat(O.get("collar") or O["torso"]))
    out.append(col)
    # hem band
    out.append(_ring(f"{name}_hem", J["pelvis"] + Rt @ Vector((0, 0, -0.01)), Rt, 0.158 * s, 0.116 * s, 0.014, mat(O["torso"])))
    if O.get("stripe") and O["torso"] != "tan":  # race jacket chest panels + shoulder armour
        for sg in (1, -1):
            arm = T.prim("sphere", f"{name}_sharmor{sg}", mat(O["stripe"]), loc=tuple(J["sho_l" if sg > 0 else "sho_r"] + Rt @ Vector((sg * 0.03, 0, 0.03))),
                         scale=(0.05 * s, 0.056 * s, 0.024 * s), sub=1)
            out.append(arm)
    if O.get("patch"):  # her half-sun patch on the left sleeve
        import bpy
        pth = os.path.join(TEX, "sticker_0.png")
        if os.path.exists(pth):
            c = J["sho_l"].lerp(J["elb_l"], 0.3)
            d = (J["elb_l"] - J["sho_l"]).normalized()
            pl = T.prim("plane", f"{name}_patch", T.image_mat("patch", pth), loc=tuple(c + Vector((0.058 * s, 0, 0))), scale=(0.045, 0.045, 1))
            pl.rotation_euler = (d.to_track_quat('Y', 'Z').to_matrix() @ Ry(90)).to_euler()
            pl["no_outline"] = True
            out.append(pl)
    return out


def _moth_extras(name, J, s):
    out = []
    pth = os.path.join(TEX, "moth_wing.png")
    if os.path.exists(pth):
        wm = T.image_mat("moth_wing", pth)
        Rt = J["Rt"]
        base = J["chest"] + Rt @ Vector((0, 0.17, 0.06))
        for sg in (1, -1):
            pl = T.prim("plane", f"{name}_wing{sg}", wm, loc=(0, 0, 0), scale=(0.4, 0.5, 1))
            # mirror for the right wing via negative x scale; hinge at inner edge
            pl.data.transform(Matrix.Translation((1.0, -0.15, 0)))
            pl.scale = (sg * 0.4, 0.5, 1)
            pl.location = tuple(base)
            pl.rotation_euler = (Rt @ Rz(sg * -22) @ Rx(90) @ Ry(sg * -18)).to_euler()
            pl["no_outline"] = True
            out.append(pl)
    # torn jacket rags at hem
    import random
    rnd = random.Random(5)
    for i in range(6):
        a = -1.2 + i * 0.5
        p0 = J["pelvis"] + J["Rt"] @ Vector((math.sin(a) * 0.15, -math.cos(a) * 0.12, 0.0))
        pts = [tuple(p0), tuple(p0 + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.02, 0.02), -0.1 - rnd.uniform(0, 0.08))))]
        out.append(T.to_mesh(T.tube(f"{name}_rag{i}", pts, [0.03, 0.005], mat("torn"))))
    return out
