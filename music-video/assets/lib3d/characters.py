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


POSES = {  # optional grip=dict(l=..., r=...) picks hand shapes from GRIPS
    "a_pose": dict(lean=0, twist=0, hpitch=0, hyaw=0, l=side(sb=32, eb=6), r=side(sb=32, eb=6)),
    "stand": dict(lean=2, twist=0, hpitch=-2, hyaw=0, l=side(sp=-4, sb=9, eb=12), r=side(sp=4, sb=8, eb=18, hp=6, kb=8, hb=3)),
    "arms_crossed": dict(grip=dict(l="tuck", r="tuck"), lean=-2, twist=0, hpitch=4, hyaw=-8, l=side(sp=30, sb=6, ey=80, eb=78, hb=6),
                         r=side(sp=34, sb=6, ey=86, eb=74, hp=4, kb=6, hb=8)),
    "ride_sport": dict(grip=dict(l="grip", r="grip"), lean=52, twist=0, hpitch=-38, hyaw=0, l=side(sp=62, sb=16, eb=58, hp=78, hb=14, kb=128, fp=10),
                       r=side(sp=62, sb=16, eb=58, hp=78, hb=14, kb=128, fp=10)),
    "ride_cruiser": dict(grip=dict(l="grip", r="grip"), lean=-6, twist=0, hpitch=2, hyaw=0, l=side(sp=52, sb=26, eb=18, hp=72, hb=12, kb=58, fp=-12),
                         r=side(sp=52, sb=26, eb=18, hp=72, hb=12, kb=58, fp=-12)),
    "ride_bobber": dict(grip=dict(l="grip", r="grip"), lean=10, twist=0, hpitch=-6, hyaw=0, l=side(sp=48, sb=18, eb=30, hp=80, hb=10, kb=88),
                        r=side(sp=48, sb=18, eb=30, hp=80, hb=10, kb=88)),
    "zombie": dict(grip=dict(l="reach", r="reach"), lean=14, twist=6, hpitch=-14, hyaw=6, l=side(sp=70, sb=6, eb=10, hp=18, kb=22, hb=4),
                   r=side(sp=58, sb=10, eb=24, hp=-10, kb=8, hb=4)),
    "sit_floor": dict(grip=dict(l="relaxed", r="relaxed"), lean=22, twist=0, hpitch=18, hyaw=0, l=side(sp=40, sb=12, ey=30, eb=70, hp=88, hb=16, kb=120),
                      r=side(sp=40, sb=12, ey=30, eb=70, hp=80, hb=12, kb=126)),
    "smoke": dict(grip=dict(l="relaxed", r="cig"), lean=4, twist=-10, hpitch=8, hyaw=24, l=side(sp=-2, sb=6, eb=10), r=side(sp=40, sb=-10, ey=40, eb=128, hp=5, kb=6)),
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
    "lip_him": C("b97a66"), "lip_line": C("5a2a26"), "sclera": C("f3ece4"), "iris_him": C("4a2c1c"),
    "iris_her": C("8a5326"), "pupil": C("120b0c"), "catch": C("ffffff"), "lid": C("1c1214"),
    "nostril": C("8c4a3e"), "zip": C("b8bcc6"), "tee": C("3a3940"), "lapel": C("2b2a30"), "sole": C("0e0c0d"),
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
        if key.startswith("skin"):
            kw = dict(kw)
            kw.setdefault("lift", 0.45)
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


USE_HERO = True   # HIM and HER come from lib3d.hero (rigged CC0 base meshes); the moth man stays here


def build(kind="him", outfit="him_race", pose="stand", name=None, helmet=None, ground=True, wind=0.0, loc=(0, 0, 0), heading=0):
    """Build a posed character. Returns the root empty (all parts parented)."""
    if USE_HERO and kind in ("him", "her"):
        from . import hero
        return hero.build(kind, outfit, pose, name=name, helmet=helmet, ground=ground, wind=wind, loc=loc, heading=heading)
    name = name or f"{kind}_{outfit}"
    B = BODY[kind]
    s = B["h"]
    O = OUTFITS[outfit]
    J = skeleton(kind, pose)
    P = POSES[pose] if isinstance(pose, str) else pose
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
        grip = (P.get("grip") or {}).get(sd, "relaxed")
        hnd = _hand(f"{name}_hand_{sd}", J, sd, mat(O["hands"]), glove=O["hands"] == "black_leather", s=s,
                    grip=grip, fem=kind == "her")
        parts.append(hnd)
        if grip == "cig":
            from . import props as Pr
            cig = Pr.cigarette(lit=True)
            cig.location = Vector(hnd["cig_anchor"])
            sgn = 1 if sd == "l" else -1
            cig.rotation_euler = (J[f"Rfa_{sd}"] @ Rz(90 - sgn * 90) @ Ry(-20)).to_euler()
            parts.append(cig)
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


# finger curl per grip, degrees per joint (base, mid, tip); thumb gets (base, tip, opposition)
GRIPS = {
    "relaxed": dict(f=[(12, 18, 10), (15, 22, 12), (18, 26, 14), (22, 30, 16)], th=(10, 12, 20)),
    "fist":    dict(f=[(82, 95, 60)] * 4, th=(40, 50, 60)),
    "grip":    dict(f=[(58, 62, 40), (60, 66, 44), (62, 68, 46), (64, 70, 48)], th=(30, 35, 55)),
    "tuck":    dict(f=[(34, 40, 22), (36, 42, 24), (40, 46, 26), (44, 50, 28)], th=(15, 15, 35)),
    "reach":   dict(f=[(4, 8, 4), (6, 10, 6), (8, 12, 6), (10, 14, 8)], th=(0, 5, 5), spread=1.8),
    "cig":     dict(f=[(10, 12, 6), (12, 14, 8), (75, 85, 55), (80, 90, 60)], th=(25, 30, 45)),
    "point":   dict(f=[(0, 4, 2), (80, 90, 60), (82, 92, 60), (84, 94, 60)], th=(35, 40, 55)),
}
FINGERS = [  # (y at knuckle, length, radius, spread deg)   index -> pinky
    (-0.0265, 0.072, 0.0102, -5), (-0.0088, 0.079, 0.0104, -1.5), (0.0088, 0.074, 0.0098, 2), (0.025, 0.058, 0.0088, 6)]


def _fdir(sg, curl, spread):
    """Finger direction in hand space: -Z = along the hand, -sg*X = into the palm."""
    a, sp = D(curl), D(spread)
    return Vector((-sg * math.sin(a), math.sin(sp) * math.cos(a), -math.cos(a) * math.cos(sp))).normalized()


def _hand(name, J, sd, m, glove=False, s=1.0, grip="relaxed", fem=False):
    """Palm + four 3-joint fingers + 2-joint thumb, curled by `grip`."""
    w, Rfa = J[f"wri_{sd}"], J[f"Rfa_{sd}"]
    sg = 1 if sd == "l" else -1
    G = GRIPS.get(grip, GRIPS["relaxed"])
    ls = s * (0.94 if fem else 1.0)          # length scale
    rs = s * (0.84 if fem else 1.0) * (1.12 if glove else 1.0)  # thickness scale

    def W(v):  # hand space -> world
        return w + Rfa @ (Vector(v) * 1.0)

    parts = []
    palm = T.prim("sphere", name + "_palm", m, loc=tuple(W((sg * 0.002 * ls, -0.001, -0.05 * ls))),
                  scale=(0.0145 * rs, 0.038 * rs * (1.05 if glove else 1), 0.048 * ls), sub=1)
    palm.rotation_euler = Rfa.to_euler()
    parts.append(palm)
    tips = {}
    for i, (y, L, r, spr) in enumerate(FINGERS):
        cb, cm, ct = G["f"][i]
        spr *= G.get("spread", 1.0)
        p = Vector((sg * 0.002, y * rs, -0.084 * ls))
        pts, rad = [p + Vector((0, 0, 0.012 * ls))], [r * rs]
        segs = (0.46, 0.3, 0.24)
        curl = 0
        for k, c in enumerate((cb, cm, ct)):
            curl += c
            p = p + _fdir(sg, curl, spr) * (L * ls * segs[k])
            pts.append(p)
            rad.append(r * rs * (0.96, 0.9, 0.78)[k])
        tips[i] = (pts, rad)
        t = T.tube(f"{name}_f{i}", [W(q) for q in pts], rad, m, res=6)
        t.data.bevel_resolution = 3
        parts.append(T.to_mesh(t))
    # thumb: from the heel of the palm, lying along the front edge; curls across the palm with grip
    tb, tt, op = G["th"]
    base = Vector((-sg * 0.007, -0.026 * rs, -0.03 * ls))
    d_open = Vector((-sg * 0.32, -0.78, -0.54)).normalized()
    d_shut = Vector((-sg * 0.7, 0.42, -0.58)).normalized()
    pts, rad = [base], [0.0125 * rs]
    p, acc = base, op * 0.6
    for k, (Ls, c) in enumerate(((0.032, tb), (0.027, tt), (0.022, tt * 0.7))):
        acc += c
        t = min(1.0, acc / 140)
        d = d_open.lerp(d_shut, t).normalized()
        p = p + d * Ls * ls
        pts.append(p)
        rad.append(0.0105 * rs * (1.0, 0.92, 0.8)[k])
    t = T.tube(f"{name}_th", [W(q) for q in pts], rad, m, res=6)
    t.data.bevel_resolution = 3
    parts.append(T.to_mesh(t))
    if glove:
        h = w + Rfa @ Vector((0, 0, -0.01))
        parts.append(_band(name + "_cuff", h, (Rfa @ DOWN).normalized(), 0.044 * s, 0.03, m))
    o = _fuse(parts, name, voxel=0.0021 * s, smooth=3)
    o["tips"] = [list(W(tips[1][0][2]))]  # middle finger mid joint (prop anchor)
    o["cig_anchor"] = list(W((tips[0][0][2] + tips[1][0][2]) * 0.5))
    return o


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


def _fuse(objs, name, voxel=0.004, smooth=6):
    """Join + voxel remesh + smooth: one closed surface with a clean silhouette."""
    import bpy
    o = _join(objs, name)
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob == o)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    # never let a bad scale explode the voxel grid
    span = max(o.dimensions) if max(o.dimensions) > 0 else 1.0
    voxel = max(voxel, span / 220)
    rm = o.modifiers.new("remesh", 'REMESH')
    rm.mode = 'VOXEL'
    rm.voxel_size = voxel
    sm = o.modifiers.new("smooth", 'SMOOTH')
    sm.factor, sm.iterations = 0.8, smooth
    bpy.context.view_layer.objects.active = o
    for mo in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=mo.name)
    for p in o.data.polygons:
        p.use_smooth = True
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
        if y < 0:
            fr = -y  # 0 back .. 1 front
            g = lambda cx, cz, rx, rz: math.exp(-(((abs(x) - cx) / rx) ** 2 + ((z - cz) / rz) ** 2))
            sy *= 1 - 0.07 * g(0.36, 0.06, 0.2, 0.13) * fr        # eye sockets
            sy *= 1 + 0.03 * g(0.33, 0.27, 0.3, 0.07) * fr        # brow ridge
            sx *= 1 + (0.03 if fem else 0.05) * g(0.62, -0.18, 0.2, 0.2)  # cheekbones
            sy *= 1 + 0.04 * g(0.0, -0.86, 0.2, 0.12) * fr        # chin
        v.co = Vector((x * sx, y * sy, z * sz)) * hr
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co / hr for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    o.location = c
    o.rotation_euler = Rh.to_euler()
    sub = o.modifiers.new("sub", 'SUBSURF')
    sub.levels = sub.render_levels = 1
    parts.append(o)

    def at(local):
        return tuple(c + Rh @ (Vector(local) * hr))

    # ears
    for sg in (1, -1):
        e = T.prim("sphere", f"{name}_ear{sg}", skin, loc=at((sg * 0.82, 0.08, -0.06)), scale=(0.02 * s, 0.032 * s, 0.05 * s), sub=1)
        e.rotation_euler = (Rh @ Rz(sg * 15)).to_euler()
        parts.append(e)
    face_visible = not (helmet == "full" or O.get("bandage"))
    if face_visible:
        parts += _face(name, kind, at, Rh, s, skin, bvh)
    # skull + ears + nose -> one remeshed surface, so the ink line wraps the whole profile
    fuse = [p for p in parts if p.get("fuse") or p.name.startswith((f"{name}_head", f"{name}_ear"))]
    rest = [p for p in parts if p not in fuse]
    parts = [_fuse(fuse, f"{name}_head", voxel=0.0042 * s)] + rest
    # hair
    if O.get("hair") and helmet != "full":
        parts += _hair(name, kind, c, Rh, hr, mat(O["hair"]), wind, helmet)
    if O.get("bandage"):
        parts += _bandages(name, c, Rh, hr)
    if helmet:
        parts += helmet_parts(name, kind, c, Rh, hr, helmet)
    return parts


def _face(name, kind, at, Rh, s, skin, bvh=None):
    """Stylised face: almond eyes (white, iris, pupil, catchlight), heavy upper lid line,
    tapered brows, a nose built from bridge + tip, lip line + lower lip. All in head units."""
    fem = kind == "her"
    out = []

    def surf(x, z, off=0.0):  # point on the front of the head surface (head units), ray-cast on the sculpt
        if bvh is not None:
            hit = bvh.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
            if hit[0] is not None:
                return Vector((x, hit[0].y - off, z))
        sx, sz = (0.80 if fem else 0.84), 1.08
        q = 1 - (x / sx) ** 2 - (z / sz) ** 2
        return Vector((x, -0.95 * math.sqrt(max(q, 0.02)) - off, z))

    def flat(o):
        o["no_outline"] = True
        out.append(o)
        return o

    def tub(nm, pts, rad, m):
        t = T.tube(f"{name}_{nm}", [at(p) for p in pts], [r * HR for r in rad], m, res=8)
        t.data.bevel_resolution = 2
        return flat(T.to_mesh(t))

    HR = BODY[kind]["head"] * s
    ew, eh = (0.165, 0.105) if fem else (0.16, 0.08)     # eye half width / height
    ex, ez = 0.35, 0.05
    for sg in (1, -1):
        c = surf(sg * ex, ez, -0.035)                    # eye centre, sunk into the socket
        E = Rh @ Rz(sg * 20)
        def ep(dx, dz, dy=0.0):
            return c + (Rz(sg * 20) @ Vector((sg * dx, dy, dz)))
        o = T.prim("sphere", f"{name}_scl{sg}", mat("sclera", rim=0.0), loc=at(c), scale=(ew * HR, 0.045 * HR, eh * HR), sub=1)
        o.rotation_euler = (E @ Ry(sg * (-6 if fem else 3))).to_euler()
        flat(o)
        irc = ep(-0.012, -0.004, -0.03)
        ir = T.prim("sphere", f"{name}_iris{sg}", mat("iris_her" if fem else "iris_him", rim=0.0), loc=at(irc),
                    scale=(0.072 * HR, 0.03 * HR, (0.088 if fem else 0.074) * HR), sub=1)
        ir.rotation_euler = E.to_euler()
        flat(ir)
        pu = T.prim("sphere", f"{name}_pup{sg}", mat("pupil", rim=0.0), loc=at(ep(-0.012, -0.004, -0.045)),
                    scale=(0.036 * HR, 0.02 * HR, 0.042 * HR), sub=1)
        pu.rotation_euler = E.to_euler()
        flat(pu)
        ca = T.prim("sphere", f"{name}_cat{sg}", mat("catch", rim=0.0, emit=1.0), loc=at(ep(0.018, 0.03, -0.062)),
                    scale=(0.018 * HR, 0.01 * HR, 0.018 * HR), sub=1)
        flat(ca)
        # upper lid: thick, dark, follows the top of the almond; women get a lifted outer flick
        lid = [ep(-ew * 0.95, -0.005, -0.012), ep(-ew * 0.45, eh * 0.85, -0.03), ep(ew * 0.2, eh * 1.0, -0.03),
               ep(ew * 0.95, eh * 0.35, -0.01)]
        lr = [0.009, 0.02, 0.024, 0.016]
        if fem:
            lid.append(ep(ew * 1.28, eh * 0.75, 0.0))
            lr.append(0.004)
        tub(f"lid{sg}", lid, lr, mat("lid", rim=0.0))
        # lower lid: short soft line on the outer half
        tub(f"llid{sg}", [ep(-ew * 0.1, -eh * 0.92, -0.02), ep(ew * 0.55, -eh * 0.7, -0.015), ep(ew * 0.9, -eh * 0.2, -0.008)],
            [0.004, 0.007, 0.004], mat("nostril", rim=0.0))
        # brow
        if fem:
            bp, br = [(0.12, 0.2), (0.3, 0.3), (0.5, 0.25)], [0.018, 0.017, 0.006]
        else:
            bp, br = [(0.11, 0.19), (0.3, 0.25), (0.52, 0.21)], [0.03, 0.03, 0.014]
        tub(f"brow{sg}", [surf(sg * x, z, 0.012) for x, z in bp], br, mat("brow", rim=0.0))
    # nose: bridge wedge + rounded tip + nostril shadow line (no outline: shaped by light)
    br = T.tube(f"{name}_nbr", [at(surf(0, 0.06, -0.03)), at(surf(0, -0.07, 0.0)), at(surf(0, -0.19, 0.035))],
                [0.04 * HR, 0.05 * HR, 0.062 * HR], skin, res=8)
    flat(T.to_mesh(br))["fuse"] = True
    tip = T.prim("sphere", f"{name}_ntip", skin, loc=at(surf(0, -0.22, 0.03)),
                 scale=((0.07 if fem else 0.085) * HR, 0.065 * HR, 0.06 * HR), sub=1)
    tip.rotation_euler = Rh.to_euler()
    flat(tip)["fuse"] = True
    tub("nos", [surf(-0.1, -0.28, 0.004), surf(-0.03, -0.3, 0.03), surf(0.03, -0.3, 0.03), surf(0.1, -0.28, 0.004)],
        [0.006, 0.011, 0.011, 0.006], mat("nostril", rim=0.0))
    # mouth: dark parting line with a slight cupid curve, then lower lip
    mw = 0.17 if fem else 0.19
    tub("mline", [surf(-mw, -0.46, -0.004), surf(-mw * 0.35, -0.44, 0.003), surf(0, -0.45, 0.005),
                  surf(mw * 0.35, -0.44, 0.003), surf(mw, -0.46, -0.004)],
        [0.006, 0.011, 0.012, 0.011, 0.006], mat("lip_line", rim=0.0))
    ll = T.prim("sphere", f"{name}_llip", mat("lip" if fem else "lip_him", rim=0.0, lift=0.5),
                loc=at(surf(0, -0.52, -0.022)), scale=(mw * 0.62 * HR, 0.04 * HR, (0.05 if fem else 0.035) * HR), sub=1)
    ll.rotation_euler = Rh.to_euler()
    flat(ll)
    if fem:
        ul = T.prim("sphere", f"{name}_ulip", mat("lip", rim=0.0, lift=0.5), loc=at(surf(0, -0.415, -0.017)),
                    scale=(mw * 0.7 * HR, 0.03 * HR, 0.028 * HR), sub=1)
        ul.rotation_euler = Rh.to_euler()
        flat(ul)
    return out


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
