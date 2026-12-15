"""HIM and HER built on Blender Studio's CC0 *Human Base Meshes* (stylised bodies).

Pipeline (see prepare()):
  1. load the base body + eyes, centre at the origin, facing -Y
  2. find every joint from the mesh's sculpt face sets (each body part, down to
     each finger segment, is its own face set; a joint = where two parts meet)
  3. build a deform armature with those joints, bind with the vendored
     blender-character-rigging skill (bone heat, proxy fallback)
  4. restyle: toon skin + flat painted eyes, lid lines, brows, lip tint, hair
  5. clothes = copies of the bound body, trimmed by face set and pushed out
     along the normals, so they inherit the skin weights and bend with it.
     Stripes, panels, cuffs and the zip are painted material regions.
  6. save to build/chars/<kind>_<outfit>.blend

build() appends a cached character and poses it from the same POSES / GRIPS
tables the old procedural characters use, so bikes and scenes need no changes.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import toon as T
from . import characters as Ch

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
LIB = os.path.join(ASSETS, "vendor", "human-base-meshes", "human-base-meshes-bundle-v1.4.1",
                   "human_base_meshes_bundle.blend")
CACHE = os.path.join(ASSETS, "build", "chars")
SKILLS = os.path.join(os.path.dirname(os.path.dirname(ASSETS)), ".claude", "skills")

BASE = {"him": "GEO-body_male_stylized", "her": "GEO-body_female_stylized"}

# face set ids (identical on both bodies: same topology). Left and right share ids.
FS = dict(neck=6, ear=29, scalp=44, nose=45, lip_up=47, lip_lo=48, jaw=46, throat=49,
          pelvis=258, thigh=256, shin=257, ankle=288, foot=316, toes_base=317,
          torso=259, shoulder=260, upper_arm=263, forearm=262, wrist=359, palm=273)
HEAD_SETS = {6, 27, 28, 29, 37, 44, 45, 46, 47, 48, 49}
FINGER_SETS = {272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 359}  # 359 = thumb base
TOE_SETS = {318, 319, 320, 321, 322}


# ------------------------------------------------------------------ loading
def load_base(kind):
    """Append the base body (+ eyes) into the scene; return (body, [eyes])."""
    name = BASE[kind]
    with bpy.data.libraries.load(LIB, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(name)]
    body = next(o for o in dst.objects if o.name.startswith(name) and ".eye" not in o.name)
    eyes = [o for o in dst.objects if ".eye" in o.name]
    for o in dst.objects:
        T.link(o)
        o.animation_data_clear()
        for m in list(o.modifiers):
            o.modifiers.remove(m)
    # bake world transforms, then centre the body on x=0
    bpy.context.view_layer.update()
    for o in [body] + eyes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
    cx = sum(v.co.x for v in body.data.vertices) / len(body.data.vertices)
    for o in [body] + eyes:
        o.data.transform(Matrix.Translation((-cx, 0, 0)))
    return body, eyes


def _arrays(me):
    co = np.array([v.co[:] for v in me.vertices])
    fs = np.array([d.value for d in me.attributes[".sculpt_face_set"].data])
    polys = [tuple(p.vertices) for p in me.polygons]
    return co, fs, polys


# ------------------------------------------------------------------ joints from face sets
def find_joints(body):
    """Return dict joint_name -> Vector (rest pose) plus finger chains.

    side 'l' = +X (the character's left, since it faces -Y)."""
    co, fs, polys = _arrays(body.data)
    nv = len(co)
    vsets = [set() for _ in range(nv)]
    for i, p in enumerate(polys):
        for v in p:
            vsets[v].add(fs[i])
    vsets = [frozenset(s) for s in vsets]

    def border(a, b, side=None):
        """Centroid of vertices shared by face sets a and b (optionally one side)."""
        A = a if isinstance(a, (set, frozenset)) else {a}
        B = b if isinstance(b, (set, frozenset)) else {b}
        idx = [i for i, s in enumerate(vsets) if s & A and s & B]
        if side:
            idx = [i for i in idx if (co[i, 0] > 0.002) == (side == "l") and abs(co[i, 0]) > 0.002]
        if not idx:
            raise ValueError(f"no border between {a} and {b} ({side})")
        return Vector(co[idx].mean(0))

    def region(sets, side=None):
        S = sets if isinstance(sets, (set, frozenset)) else {sets}
        idx = [i for i, s in enumerate(vsets) if s & S]
        if side:
            idx = [i for i in idx if (co[i, 0] > 0) == (side == "l")]
        return co[idx]

    J = {}
    # spine
    hip_l = border(FS["pelvis"], FS["thigh"], "l")
    hip_r = border(FS["pelvis"], FS["thigh"], "r")
    J["pelvis"] = (hip_l + hip_r) / 2 + Vector((0, 0, 0.03))
    J["spine"] = border(FS["pelvis"], FS["torso"])
    J["spine"].x = 0
    sh = region(FS["shoulder"])
    J["chest"] = Vector((0, float(region(FS["torso"])[:, 1].mean()), float(sh[:, 2].min()) - 0.02))
    J["neck"] = border(FS["neck"], {FS["torso"], FS["shoulder"]})
    J["neck"].x = 0
    J["head"] = border(FS["neck"], HEAD_SETS - {FS["neck"]})
    J["head"].x = 0
    scalp = region(FS["scalp"])
    J["head_top"] = Vector((0, float(scalp[:, 1].mean()), float(scalp[:, 2].max())))
    for sd in "lr":
        J[f"hip_{sd}"] = border(FS["pelvis"], FS["thigh"], sd)
        J[f"knee_{sd}"] = border(FS["thigh"], FS["shin"], sd)
        J[f"ank_{sd}"] = border(FS["shin"], FS["ankle"], sd)
        J[f"ball_{sd}"] = border(FS["foot"], FS["toes_base"], sd)
        toes = region(TOE_SETS, sd)
        J[f"toe_{sd}"] = Vector((float(toes[:, 0].mean()), float(toes[:, 1].min()), float(toes[:, 2].mean())))
        J[f"sho_{sd}"] = border(FS["shoulder"], FS["upper_arm"], sd)
        J[f"elb_{sd}"] = border(FS["upper_arm"], FS["forearm"], sd)
        J[f"wri_{sd}"] = border(FS["forearm"], FS["palm"], sd)
        J[f"clav_{sd}"] = Vector((0.02 if sd == "l" else -0.02, J["neck"].y + 0.01, J["neck"].z - 0.035))
        # hip joint sits inside the pelvis, not on the skin seam
        J[f"hip_{sd}"] = J[f"hip_{sd}"].lerp(Vector((J[f"hip_{sd}"].x * 0.85, J["pelvis"].y, J["pelvis"].z - 0.02)), 0.5)
    J["fingers"] = finger_chains(co, vsets, border, region)
    return J


def finger_chains(co, vsets, border, region):
    """Walk palm -> phalanx -> phalanx through face-set adjacency. Returns
    {side: {finger: [knuckle, mid, distal, tip]}} with fingers index..pinky + thumb."""
    out = {}
    for sd in "lr":
        on = (lambda i: co[i, 0] > 0.002) if sd == "l" else (lambda i: co[i, 0] < -0.002)
        adj = {}
        for i, s in enumerate(vsets):
            if len(s) > 1 and on(i):
                for a in s:
                    adj.setdefault(a, set()).update(s - {a})
        palm = FS["palm"]
        starts = [f for f in adj.get(palm, ()) if f in FINGER_SETS]
        chains = []
        for f0 in starts:
            chain = [f0]
            while True:
                # next phalanx: a neighbour that does not itself touch the palm
                nxt = [f for f in adj.get(chain[-1], ()) if f in FINGER_SETS and f not in chain
                       and palm not in adj.get(f, ())]
                if not nxt:
                    break
                chain.append(nxt[0])
            pts = [border(palm, f0, sd)]
            for a, b in zip(chain, chain[1:]):
                pts.append(border(a, b, sd))
            tipreg = region(chain[-1], sd)
            d = (pts[-1] - pts[-2]) if len(pts) > 1 else (pts[0] - border(FS["forearm"], palm, sd))
            d.normalize()
            proj = tipreg @ np.array(d[:])
            pts.append(Vector(tipreg[int(proj.argmax())]))
            chains.append((f0, pts))
        thumb = next(p for f, p in chains if f == FS["wrist"])
        rest = sorted([p for f, p in chains if f != FS["wrist"]], key=lambda c: c[0].y)
        names = ["index", "middle", "ring", "pinky"]
        out[sd] = dict(zip(names, rest))
        out[sd]["thumb"] = thumb
    return out


# ------------------------------------------------------------------ armature
D = math.radians
DOWN, UP = Vector((0, 0, -1)), Vector((0, 0, 1))
FINGER_NAMES = ["thumb", "index", "middle", "ring", "pinky"]


def _sg(sd):
    return 1 if sd == "l" else -1


def build_armature(kind, J, name=None):
    """Deform armature from the detected joints. Bones are unconnected so the
    pose code can set every bone's world matrix directly."""
    name = name or f"RIG-{kind}"
    arm_data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_data)
    T.link(arm)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(o is arm)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def bone(n, head, tail, parent=None, roll_to=None, deform=True):
        b = eb.new(n)
        b.head, b.tail = Vector(head), Vector(tail)
        if roll_to is not None:
            b.align_roll(Vector(roll_to))
        if parent:
            b.parent = eb[parent]
        b.use_deform = deform
        return b

    fwd = Vector((0, -1, 0))
    bone("hips", J["pelvis"], J["spine"], roll_to=fwd)
    bone("spine", J["spine"], J["chest"], "hips", roll_to=fwd)
    bone("chest", J["chest"], J["neck"], "spine", roll_to=fwd)
    bone("neck", J["neck"], J["head"], "chest", roll_to=fwd)
    bone("head", J["head"], J["head_top"], "neck", roll_to=fwd)
    for sd in "lr":
        sg = _sg(sd)
        bone(f"clav_{sd}", J[f"clav_{sd}"], J[f"sho_{sd}"], "chest", roll_to=UP)
        bone(f"upper_arm_{sd}", J[f"sho_{sd}"], J[f"elb_{sd}"], f"clav_{sd}", roll_to=-fwd)
        bone(f"forearm_{sd}", J[f"elb_{sd}"], J[f"wri_{sd}"], f"upper_arm_{sd}", roll_to=-fwd)
        F = J["fingers"][sd]
        # dorsal = back of the hand: finger direction x (index -> pinky), mirrored per side
        across = (F["pinky"][0] - F["index"][0]).normalized()
        along = (F["middle"][0] - J[f"wri_{sd}"]).normalized()
        dorsal = (along.cross(across) * sg).normalized()
        bone(f"hand_{sd}", J[f"wri_{sd}"], F["middle"][0], f"forearm_{sd}", roll_to=dorsal)
        # the thumb curls toward the palm's centre (just under the ring/middle knuckles)
        palm_c = (F["middle"][0] + F["ring"][0]) / 2 - dorsal * 0.025
        for fn in FINGER_NAMES:
            pts = F[fn]
            for k in range(3):
                d = (pts[k + 1] - pts[k]).normalized()
                if fn == "thumb":
                    t = palm_c - pts[k]
                    dz = -(t - d * t.dot(d)).normalized()
                else:
                    dz = (dorsal - d * dorsal.dot(d)).normalized()
                bone(f"{fn}{k + 1}_{sd}", pts[k], pts[k + 1], f"hand_{sd}" if k == 0 else f"{fn}{k}_{sd}", roll_to=dz)
        bone(f"thigh_{sd}", J[f"hip_{sd}"], J[f"knee_{sd}"], "hips", roll_to=fwd)
        bone(f"shin_{sd}", J[f"knee_{sd}"], J[f"ank_{sd}"], f"thigh_{sd}", roll_to=fwd)
        bone(f"foot_{sd}", J[f"ank_{sd}"], J[f"ball_{sd}"], f"shin_{sd}", roll_to=UP)
        bone(f"toe_{sd}", J[f"ball_{sd}"], J[f"toe_{sd}"], f"foot_{sd}", roll_to=UP)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.data.display_type = "STICK"
    return arm


def bind(body, arm):
    """Skin the body with the vendored rigging skill (bone heat, proxy fallback)."""
    p = os.path.join(SKILLS, "blender-character-rigging", "scripts")
    if p not in sys.path:
        sys.path.insert(0, p)
    import bind_mesh
    return bind_mesh.run(armature=arm.name, meshes=[body.name])


# ------------------------------------------------------------------ posing
def _swing(a, b):
    return a.normalized().rotation_difference(b.normalized()).to_matrix()


def _seg_rotations(P):
    """World rotation per body segment for a POSES entry (same maths as
    characters.skeleton, where every segment hangs straight at zero)."""
    Rx = lambda a: Matrix.Rotation(D(a), 3, "X")
    Ry = lambda a: Matrix.Rotation(D(a), 3, "Y")
    Rz = lambda a: Matrix.Rotation(D(a), 3, "Z")
    tw, lean = P["twist"], P["lean"]
    Rt = Rz(tw) @ Rx(lean)
    Rh = Rz(tw * 0.25)
    R = {"hips": Rz(tw * 0.25) @ Rx(lean * 0.3), "spine": Rz(tw * 0.6) @ Rx(lean * 0.7), "chest": Rt,
         "neck": Rt @ Rz(P["hyaw"] * 0.4) @ Rx(P["hpitch"] * 0.4),
         "head": Rt @ Rz(P["hyaw"]) @ Rx(P["hpitch"])}
    for sd in "lr":
        sg, p = _sg(sd), P[sd]
        R[f"upper_arm_{sd}"] = Rt @ Ry(-sg * p["sb"]) @ Rx(-p["sp"])
        R[f"forearm_{sd}"] = Rt @ Rz(-sg * p["ey"]) @ Ry(-sg * p["sb"]) @ Rx(-(p["sp"] + p["eb"]))
        R[f"thigh_{sd}"] = Rh @ Ry(-sg * p["hb"]) @ Rx(-p["hp"])
        R[f"shin_{sd}"] = Rh @ Ry(-sg * p["hb"] * 0.6) @ Rx(-p["hp"] + p["kb"])
        R[f"foot_{sd}"] = Rh @ Rx(p["fp"])
    return R


def _finger_curls(grip, sd):
    """Local (x-curl, z-spread) degrees per finger bone for a GRIPS entry."""
    G = Ch.GRIPS.get(grip, Ch.GRIPS["relaxed"])
    out = {}
    spread = G.get("spread", 1.0)
    for i, fn in enumerate(["index", "middle", "ring", "pinky"]):
        for k, c in enumerate(G["f"][i]):
            out[f"{fn}{k + 1}_{sd}"] = (c, (Ch.FINGERS[i][3] * spread * 0.6) if k == 0 else 0)
    tb, tt, op = G["th"]
    out[f"thumb1_{sd}"] = (op * 0.6, 0)
    out[f"thumb2_{sd}"] = (tb, 0)
    out[f"thumb3_{sd}"] = (tt, 0)
    return out


CURL_SIGN = -1   # curl toward the palm = rotation about local X, this sign (checked by render)


def pose(arm, pose_name, offset=Vector()):
    """Pose the armature from a POSES entry (name or dict). Returns posed joints."""
    P = Ch.POSES[pose_name] if isinstance(pose_name, str) else pose_name
    R = _seg_rotations(P)
    grips = P.get("grip") or {}
    local = {}
    for sd in "lr":
        local.update(_finger_curls(grips.get(sd, "relaxed"), sd))
    zero = {}   # rest direction -> hanging direction, so the A-pose maps onto the zero pose
    for b in arm.data.bones:
        n = b.name.rsplit("_", 1)[0]
        if n in ("upper_arm", "forearm", "thigh", "shin"):
            zero[b.name] = _swing(b.tail_local - b.head_local, DOWN)
    # hands: straighten the wrist (the base mesh rests with a slight droop)
    zero_hand = {}
    for sd in "lr":
        hb = arm.data.bones[f"hand_{sd}"]
        zero_hand[sd] = _swing(hb.tail_local - hb.head_local, DOWN)
    Pm = {}
    for b in _ordered(arm.data.bones):
        rest = b.matrix_local
        if b.parent:
            base = Pm[b.parent.name] @ b.parent.matrix_local.inverted() @ rest
        else:
            base = Matrix.Translation(offset) @ rest
        n = b.name
        side = n[-1] if n[-2:] in ("_l", "_r") else None
        key = n
        if n in R:
            Rw = R[n] @ zero.get(n, Matrix.Identity(3)) @ rest.to_3x3()
        elif side and n.startswith("hand_"):
            Rw = R[f"forearm_{side}"] @ zero_hand[side] @ rest.to_3x3()
        else:
            Rw = None
        if Rw is not None:
            M = Matrix.Translation(base.translation) @ Rw.to_4x4()
        else:
            M = base
            if key in local:
                c, spr = local[key]
                M = base @ (Matrix.Rotation(D(spr), 4, "Z") @ Matrix.Rotation(D(c) * CURL_SIGN, 4, "X"))
        Pm[n] = M
        arm.pose.bones[n].matrix_basis = base.inverted() @ M
    bpy.context.view_layer.update()
    return Pm


def _ordered(bones):
    out = []
    def walk(b):
        out.append(b)
        for c in b.children:
            walk(c)
    for b in bones:
        if b.parent is None:
            walk(b)
    return out


# ------------------------------------------------------------------ one-call rigged character
def rig(kind, name=None):
    """Load the base body, rig and skin it. Returns (armature, body, eyes)."""
    name = name or kind
    body, eyes = load_base(kind)
    body.name = f"{name}_body"
    J = find_joints(body)
    arm = build_armature(kind, J, name=f"{name}_rig")
    report = bind(body, arm)
    bad = [m for m, r in report["meshes"].items() if r["unweighted_verts"]]
    if bad:
        raise RuntimeError(f"unweighted vertices after binding: {report}")
    bpy.context.view_layer.update()
    for e in eyes:
        mw = e.matrix_world.copy()
        e.parent, e.parent_type, e.parent_bone = arm, "BONE", "head"
        bpy.context.view_layer.update()
        e.matrix_world = mw
    for p in body.data.polygons:
        p.use_smooth = True
    arm.hide_render = True
    return arm, body, eyes


def posed_joints(arm, Pm):
    """Joint positions in world space, named like characters.skeleton()."""
    W = arm.matrix_world
    h = lambda b: W @ Pm[b].translation
    t = lambda b: W @ (Pm[b] @ Vector((0, arm.data.bones[b].length, 0)))
    J = dict(pelvis=h("hips"), spine=h("spine"), chest=h("chest"), neck=h("neck"), head=h("head"),
             head_top=t("head"))
    for sd in "lr":
        J.update({f"sho_{sd}": h(f"upper_arm_{sd}"), f"elb_{sd}": h(f"forearm_{sd}"),
                  f"wri_{sd}": h(f"hand_{sd}"), f"hand_{sd}": t(f"hand_{sd}"),
                  f"hip_{sd}": h(f"thigh_{sd}"), f"knee_{sd}": h(f"shin_{sd}"),
                  f"ank_{sd}": h(f"foot_{sd}"), f"toe_{sd}": t(f"toe_{sd}")})
    return J


def pose_character(arm, body, kind, pose_name, ground=True, loc=(0, 0, 0), heading=0):
    """Pose and place. ground=True: lowest point of the body on z=0.
    ground=False (riders): pelvis lands where characters.skeleton() puts it, so the
    bike seat offsets used for the old characters still apply. Returns posed joints."""
    arm.location = (0, 0, 0)
    arm.rotation_euler = (0, 0, 0)
    Pm = pose(arm, pose_name)
    if ground:
        dg = bpy.context.evaluated_depsgraph_get()
        ev = body.evaluated_get(dg)
        z0 = min((ev.matrix_world @ v.co).z for v in ev.data.vertices)
        off = Vector((0, 0, -z0))
    else:
        B = Ch.BODY[kind]
        off = Vector((0, 0, B["pelvis"] * B["h"])) - Pm["hips"].translation
    arm.location = off + Vector(loc)
    arm.rotation_euler = (0, 0, D(heading))
    bpy.context.view_layer.update()
    return posed_joints(arm, Pm)
