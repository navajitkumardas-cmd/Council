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


BACK_Z = [0.95, 1.38]
HEAD_SCALE = 0.9  # the stylised base heads read young; a smaller head reads adult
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
            wf = P[side].get("wf", 0)      # wrist flex: + rolls the throttle back
            if wf:
                Rw = Rw @ Matrix.Rotation(D(wf) * CURL_SIGN, 3, "X")
        else:
            Rw = None
        if Rw is not None:
            M = Matrix.Translation(base.translation) @ Rw.to_4x4()
        else:
            M = base
            if key in local:
                c, spr = local[key]
                M = base @ (Matrix.Rotation(D(spr), 4, "Z") @ Matrix.Rotation(D(c) * CURL_SIGN, 4, "X"))
        if n == "head":
            M = M @ Matrix.Scale(HEAD_SCALE, 4)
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
    return arm, body, eyes, J


def posed_joints(arm, Pm):
    """Joint positions in world space, named like characters.skeleton()."""
    h = lambda b: Pm[b].translation.copy()
    t = lambda b: Pm[b] @ Vector((0, arm.data.bones[b].length, 0))
    J = dict(pelvis=h("hips"), spine=h("spine"), chest=h("chest"), neck=h("neck"), head=h("head"),
             head_top=t("head"))
    for sd in "lr":
        J.update({f"sho_{sd}": h(f"upper_arm_{sd}"), f"elb_{sd}": h(f"forearm_{sd}"),
                  f"wri_{sd}": h(f"hand_{sd}"), f"hand_{sd}": t(f"hand_{sd}"),
                  f"hip_{sd}": h(f"thigh_{sd}"), f"knee_{sd}": h(f"shin_{sd}"),
                  f"ank_{sd}": h(f"foot_{sd}"), f"toe_{sd}": t(f"toe_{sd}")})
    return J


def pose_character(arm, body, kind, pose_name, ground=True, loc=(0, 0, 0), heading=0, meshes=()):
    """Pose and place. ground=True: lowest point of the body on z=0.
    ground=False (riders): pelvis lands where characters.skeleton() puts it, so the
    bike seat offsets used for the old characters still apply.
    The offset is baked into the root bone, so the rig object sits at `loc` and the
    returned joints are relative to it (like characters.build)."""
    arm.location, arm.rotation_euler = (0, 0, 0), (0, 0, 0)
    Pm = pose(arm, pose_name)
    if ground:
        dg = bpy.context.evaluated_depsgraph_get()
        z0 = 1e9
        for ob in (body, *meshes):
            ev = ob.evaluated_get(dg)
            z0 = min(z0, min((ev.matrix_world @ v.co).z for v in ev.data.vertices))
        off = Vector((0, 0, -z0))
    else:
        B = Ch.BODY[kind]
        off = Vector((0, 0, B["pelvis"] * B["h"])) - Pm["hips"].translation
    Pm = pose(arm, pose_name, offset=off)
    arm.location = Vector(loc)
    arm.rotation_euler = (0, 0, D(heading))
    bpy.context.view_layer.update()
    J = posed_joints(arm, Pm)
    P = Ch.POSES[pose_name] if isinstance(pose_name, str) else pose_name
    R = _seg_rotations(P)
    J["Rt"], J["Rhead"] = R["chest"], R["head"]
    for sd in "lr":
        J[f"Rfa_{sd}"], J[f"Rft_{sd}"] = R[f"forearm_{sd}"], R[f"foot_{sd}"]
    J["_Pm"] = Pm
    return J


# ------------------------------------------------------------------ restyle: face
def _attach(objs, arm, bone):
    """Parent objects to a bone, keeping their current world placement (rig in rest)."""
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent, o.parent_type, o.parent_bone = arm, "BONE", bone
        bpy.context.view_layer.update()
        o.matrix_world = mw


def eye_mat(kind):
    """Flat painted eye on a sphere: sclera, iris, pupil and a catchlight, keyed on the
    angle from the eye's forward axis (-Y in object space)."""
    name = f"eye_paint_{kind}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda t: nt.nodes.new(t)
    tc = N("ShaderNodeTexCoord")
    nrm = N("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    sep = N("ShaderNodeSeparateXYZ"); nt.links.new(nrm.outputs[0], sep.inputs[0])
    neg = N("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1
    nt.links.new(sep.outputs["Y"], neg.inputs[0])
    ramp = N("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    iris = Ch.PAL["iris_him" if kind == "him" else "iris_her"]
    el[0].position, el[0].color = 0.0, (*T.lin(Ch.PAL["sclera"]), 1)
    k0 = 0.84 if kind == "him" else 0.80
    el[1].position, el[1].color = k0, (*T.lin(iris), 1)
    e = el.new(k0 + 0.06); e.color = (*T.lin(tuple(c * 1.35 for c in iris)), 1)   # lighter lower iris ring
    e = el.new(0.955); e.color = (*T.lin(Ch.PAL["pupil"]), 1)
    nt.links.new(neg.outputs[0], ramp.inputs[0])
    # the upper lid shades the top of the eye
    sh = N("ShaderNodeMath"); sh.operation = "GREATER_THAN"; sh.inputs[1].default_value = 0.42
    nt.links.new(sep.outputs["Z"], sh.inputs[0])
    shade = N("ShaderNodeMix"); shade.data_type = "RGBA"; shade.blend_type = "MULTIPLY"
    nt.links.new(sh.outputs[0], shade.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], shade.inputs[6])
    shade.inputs[7].default_value = (0.55, 0.45, 0.45, 1)
    # catchlight
    dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector((0.42, -0.82, 0.38)).normalized()
    nt.links.new(nrm.outputs[0], dot.inputs[0])
    gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.988
    nt.links.new(dot.outputs["Value"], gt.inputs[0])
    mix = N("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    nt.links.new(shade.outputs[2], mix.inputs[6])
    mix.inputs[7].default_value = (1, 1, 1, 1)
    em = N("ShaderNodeEmission"); nt.links.new(mix.outputs[2], em.inputs[0])
    out = N("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _eye_center(e):
    co = np.array([v.co[:] for v in e.data.vertices])
    c = co.mean(0)
    front = co[:, 1].min()
    return Vector(c), float(c[1] - front)


def make_eyes(kind, old_eyes):
    """Replace the base mesh's eyeballs with painted spheres. Returns [(obj, centre, r)]."""
    out = []
    for e in old_eyes:
        c, r = _eye_center(e)
        sd = "l" if c.x > 0 else "r"
        bpy.data.objects.remove(e, do_unlink=True)
        o = T.prim("sphere", f"eye_{kind}_{sd}", eye_mat(kind), loc=tuple(c), scale=(r, r, r),
                   segments=32, ring_count=16)
        o["no_outline"] = True
        out.append((o, c, r, sd))
    return out


def _vsets(body):
    co, fs, polys = _arrays(body.data)
    vsets = [set() for _ in range(len(co))]
    for i, p in enumerate(polys):
        for v in p:
            vsets[v].add(fs[i])
    return co, fs, polys, vsets


def lash_lines(body, eyes, kind, m):
    """Heavy upper lash line + thin lower line, traced along the inner edge of the lid
    ring (face set 28). Her upper line flicks out at the corner."""
    co, fs, polys, vsets = _vsets(body)
    lid = np.array([i for i, s in enumerate(vsets) if 28 in s])
    out = []
    fem = kind == "her"
    for o, c, r, sd in eyes:
        sg = _sg(sd)
        P = co[lid] - np.array(c[:])
        P = P[(np.abs(P[:, 0]) < r * 1.9) & (P[:, 1] < 0.004) & (np.abs(P[:, 2]) < r * 1.6)]
        ang = np.degrees(np.arctan2(P[:, 2], P[:, 0] * sg))     # 0 = outer corner, 90 = top
        rad = np.hypot(P[:, 0], P[:, 2])
        for upper in (True, False):
            pts = []
            rng = range(-4, 186, 9) if upper else range(200, 345, 12)
            for a in rng:
                d = ((ang - a + 180) % 360) - 180
                sel = np.abs(d) < 6
                if not sel.any():
                    continue
                k = np.argmin(np.where(sel, rad, 9))
                q = Vector(P[k]) + c + Vector((0, -0.0016, 0))
                pts.append(q)
            if len(pts) < 3:
                continue
            if not upper:
                pts = pts[1:-1]
            n = len(pts)
            if upper:
                w = 0.0011 if not fem else 0.0019
                radii = [w * (0.55 + 0.9 * math.sin(math.pi * min(1, (i + 0.6) / n))) for i in range(n)]
                if fem:  # wing flick at the outer corner (first point is the outer corner)
                    q0, q1 = pts[0], pts[1]
                    pts.insert(0, q0 + (q0 - q1).normalized() * r * 0.5 + Vector((0, 0.002, r * 0.28)))
                    radii.insert(0, w * 0.25)
            else:
                radii = [0.0007] * n
            t = T.tube(f"lash_{kind}_{sd}{'u' if upper else 'l'}", [tuple(p) for p in pts], radii, m, res=4)
            t = T.to_mesh(t)
            t["no_outline"] = True
            out.append(t)
    return out


def brows(body, eyes, kind, m):
    """Tapered brows ray-cast onto the forehead above each eye."""
    me = body.data
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    fem = kind == "her"
    out = []
    for o, c, r, sd in eyes:
        sg = _sg(sd)
        pts, radii = [], []
        for i in range(7):
            u = i / 6                                   # 0 inner .. 1 outer
            x = c.x + sg * r * (-0.95 + 2.25 * u)
            arch = math.sin(math.pi * min(1, u * (1.25 if fem else 1.1)))
            z = c.z + r * (1.42 + (0.42 if fem else 0.22) * arch - (0.35 * u ** 2 if fem else 0.1 * u))
            hit = bvh.ray_cast(Vector((x, c.y - 0.2, z)), Vector((0, 1, 0)))
            if hit[0] is None:
                continue
            pts.append(hit[0] + hit[1] * 0.0012)
            base = 0.0042 if not fem else 0.0029
            radii.append(base * (1.0 - 0.75 * u ** 1.6))
        t = T.to_mesh(T.tube(f"brow_{kind}_{sd}", [tuple(p) for p in pts], radii, m, res=5))
        t.scale = (1, 1, 1)
        # flatten onto the skin: squash along the surface normal (≈ -Y)
        for v in t.data.vertices:
            pass
        t["no_outline"] = True
        out.append(t)
    return out


def head_frame(body):
    """Head centre + radius in the units characters._hair / helmet_parts expect
    (their skull is a sphere scaled 0.84 x 0.95 x 1.08 around c)."""
    co, fs, polys = _arrays(body.data)
    vs = set()
    for i, p in enumerate(polys):
        if fs[i] == FS["scalp"]:
            vs.update(p)
    S = co[list(vs)]
    hw = (S[:, 0].max() - S[:, 0].min()) / 2
    hr = hw / 0.84
    top = S[:, 2].max()
    c = Vector((0, float((S[:, 1].max() + S[:, 1].min()) / 2), float(top - 1.08 * hr)))
    return c, hr


# ------------------------------------------------------------------ restyle: clothes
def _face_info(body):
    me = body.data
    co, fs, polys = _arrays(me)
    cen = np.array([p.center[:] for p in me.polygons])
    return fs, cen


def _t_along(cen, a, b):
    a, b = np.array(a[:]), np.array(b[:])
    d = b - a
    return ((cen - a) @ d) / (d @ d)


def regions(body, J):
    """Boolean masks per garment region, from face sets + cuts relative to the joints."""
    fs, cen = _face_info(body)
    x, y, z = cen[:, 0], cen[:, 1], cen[:, 2]
    R = {}
    isin = lambda *ids: np.isin(fs, ids)
    arm_up, arm_lo = isin(FS["upper_arm"]), isin(FS["forearm"])
    t_up = np.where(x > 0, _t_along(cen, J["sho_l"], J["elb_l"]), _t_along(cen, J["sho_r"], J["elb_r"]))
    t_lo = np.where(x > 0, _t_along(cen, J["elb_l"], J["wri_l"]), _t_along(cen, J["elb_r"], J["wri_r"]))
    waist = J["pelvis"].z + 0.075
    R["torso"] = isin(FS["torso"], FS["shoulder"])
    R["shoulder"] = isin(FS["shoulder"])
    R["pelvis_hi"] = isin(FS["pelvis"]) & (z >= waist - 0.035)
    R["pelvis_lo"] = isin(FS["pelvis"]) & (z < waist)
    R["upper_arm"], R["forearm"] = arm_up, arm_lo
    R["t_up"], R["t_lo"] = t_up, t_lo
    R["neck_lo"] = isin(FS["neck"]) & (z < J["neck"].z + 0.03) & (z > J["neck"].z - 0.06)
    R["thigh"], R["shin"] = isin(FS["thigh"]), isin(FS["shin"])
    ank = (J["ank_l"].z + J["ank_r"].z) / 2
    R["ank_z"] = ank
    R["boot"] = isin(FS["ankle"], FS["foot"], FS["toes_base"], *TOE_SETS) | (isin(FS["shin"]) & (z < ank + 0.17))
    R["hand"] = isin(FS["palm"], *FINGER_SETS) | (arm_lo & (t_lo > 0.9))
    lips = isin(FS["lip_up"], FS["lip_lo"])
    mc = cen[lips].mean(0) if lips.any() else np.zeros(3)
    R["lip"] = lips & (np.abs(x) < 0.024) & (np.abs(z - mc[2]) < 0.011) & (y < mc[1] + 0.006)
    # hair cap: the head set above a hairline that drops from the forehead to the nape
    hs = isin(FS["scalp"])
    top, yf, yb = z[hs].max(), y[hs].min() + 0.05, y[hs].max() - 0.03
    f = np.clip((y - yf) / (yb - yf), 0, 1)
    hairline = (top - 0.075) * (1 - f) + (top - 0.215) * f
    temple = (np.abs(x) > 0.075) & (z > top - 0.15) & (y > yf + 0.02)
    R["haircap"] = hs & ((z > hairline) | temple)
    nrm = np.array([p.normal[:] for p in body.data.polygons])
    stripe = np.zeros(len(fs), bool)
    for sd, a, b, c2 in (("l", "sho_l", "elb_l", "wri_l"), ("r", "sho_r", "elb_r", "wri_r")):
        sg = 1 if sd == "l" else -1
        for (p0, p1), part in (((J[a], J[b]), arm_up), ((J[b], J[c2]), arm_lo)):
            d = (p1 - p0).normalized()
            out_ = Vector((-d.z, 0, d.x))                        # outer side of the arm (A-pose)
            if out_.z < 0:
                out_ = -out_
            out_.normalize()
            stripe |= part & ((x > 0) == (sg > 0)) & (nrm @ np.array(out_[:]) > 0.8)
    R["sleeve_stripe"] = stripe
    BACK_Z[:] = [waist + 0.03, J["neck"].z - 0.06]
    zo = np.clip((z - (waist + 0.08)) / ((J["chest"].z + 0.1) - (waist + 0.08)), 0, 1)
    wopen = 0.05 + 0.07 * zo
    front = (y < 0) & (z > waist - 0.05) & (z < J["neck"].z - 0.02)
    R["opening"] = R["torso"] & front & (np.abs(x) < wopen)
    R["tee_under"] = R["torso"] & front & (np.abs(x) < wopen + 0.04) | (R["neck_lo"] & (y < 0))
    R["lapel"] = R["torso"] & front & (np.abs(x) >= wopen) & (np.abs(x) < wopen + 0.04) & (z > J["chest"].z - 0.06)
    R["back"] = R["torso"] & (y > 0.02) & (z > waist + 0.03) & (z < J["neck"].z - 0.06) & (np.abs(x) < 0.17)
    R["tee"] = isin(FS["torso"]) & (y < 0) & (np.abs(x) < 0.05 + 0.25 * np.clip(z - (J["chest"].z + 0.02), 0, 1)) & (z > waist + 0.02)
    R["x"], R["y"], R["z"] = x, y, z
    R["waist"], R["spine_z"], R["chest_z"] = waist, J["spine"].z, J["chest"].z
    return R


def outfit_layers(outfit, R):
    """[(layer, mask, push, {region material key: mask}, base key, hem z)] for an outfit."""
    O = Ch.OUTFITS[outfit]
    x, y, z = R["x"], R["y"], R["z"]
    L = []
    zip_band = (np.abs(x) < 0.0065) & (y < -0.02) & (z < R["chest_z"] + 0.12)
    if O["torso"] == "crop":                      # her_street: cropped top, short sleeves
        top = (R["torso"] & (z > R["spine_z"] + 0.07)) | (R["upper_arm"] & (R["t_up"] < 0.33))
        L.append(("top", top, 0.0035, {}, "crop", R["spine_z"] + 0.07))
    else:
        jk = R["torso"] | R["pelvis_hi"] | R["upper_arm"] | R["forearm"] | R["neck_lo"]
        jk &= ~(R["forearm"] & (R["t_lo"] > 0.93))
        if outfit == "him_race":                 # A1: open front over a black tee
            jk &= ~R["opening"] & ~(R["neck_lo"] & (R["y"] < -0.01))
            L.append(("tee", R["tee_under"], 0.0045, {}, "tee", None))
            L.append(("lapel", R["lapel"], 0.02, {}, "lapel", None))
            L.append(("collar", R["neck_lo"] & (R["y"] > -0.04), 0.02, {}, O["torso"], None))
        regions_ = {}
        if O.get("collar"):
            regions_[O["collar"]] = R["neck_lo"]
        cuff = R["forearm"] & (R["t_lo"] > 0.82)
        if outfit == "him_race":         # A1: open biker jacket, black tee, one red stripe down each sleeve
            regions_.pop(O.get("collar"), None)
            regions_["red"] = R["sleeve_stripe"]
        elif O.get("stripe"):
            band = (R["upper_arm"] & (np.abs(R["t_up"] - 0.62) < 0.05)) | (R["upper_arm"] & (np.abs(R["t_up"] - 0.76) < 0.03))
            regions_[O["stripe"]] = R["shoulder"] | band | cuff | regions_.get(O["stripe"], False)
        if O.get("trim"):
            regions_[O["trim"]] = zip_band | regions_.get(O["trim"], False)
        L.append(("jacket", jk, 0.011, regions_, O["torso"], R["waist"] - 0.035))
        if outfit == "him_race":
            L.append(("backart", R["back"], 0.0124, {}, "img:" + tiger_texture(), None))
    legs = R["pelvis_lo"] | R["thigh"] | R["shin"]
    baggy = O["legs"] == "jeans_light"
    ank = R["ank_z"]
    if outfit == "him_race":
        legs = legs & ~(R["boot"] & (z < ank + 0.02))
        L.append(("jeans", legs, 0.0115, {}, O["legs"], R["waist"],
                  lambda co, a=ank: 0.016 * float(np.clip((a + 0.2 - co.z) / 0.2, 0, 1))))
    else:
        L.append(("jeans", legs, 0.007 if not baggy else 0.0105, {}, O["legs"], R["waist"]))
    if O.get("belt"):
        L.append(("belt", R["pelvis_lo"] & (z > R["waist"] - 0.03), 0.013, {}, "belt", R["waist"]))
    if outfit == "him_race":   # chunky engineer boots: thick toe, flat sole
        L.append(("boots", R["boot"] & (z < ank + 0.09), 0.016, {"sole": z < 0.03}, O["boots"], None,
                  lambda co: 0.012 * float(np.clip((0.06 - co.z) / 0.06, 0, 1))))
    else:
        L.append(("boots", R["boot"], 0.0135, {}, O["boots"], None))
    if O["hands"] == "black_leather":
        L.append(("gloves", R["hand"], 0.0028, {}, "black_leather", None))
    return L


def make_garment(body, name, mask, push, base_key, regions_, hem=None, extra=None):
    """Copy of the skinned body: keep the masked faces, push them out along the normals
    (so they keep the skin weights and bend with it), paint material regions."""
    import bmesh
    g = body.copy()
    g.data = body.data.copy()
    g.name = g.data.name = name
    T.link(g)
    for mod in list(g.modifiers):
        if mod.type != "ARMATURE":
            g.modifiers.remove(mod)
    me = g.data
    me.materials.clear()
    keys = [base_key] + [k for k in regions_ if k != base_key]
    for k in keys:
        me.materials.append(back_mat(k[4:]) if k.startswith("img:") else Ch.mat(k))
    if base_key.startswith("img:"):      # planar UVs over the back (rest pose, viewed from behind)
        uv = me.uv_layers.active or me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (0.5 - co.x / 0.36, (co.z - BACK_Z[0]) / (BACK_Z[1] - BACK_Z[0]))
    for i, p in enumerate(me.polygons):
        mi = 0
        for j, k in enumerate(keys[1:], 1):
            if np.asarray(regions_[k])[i] if not isinstance(regions_[k], bool) else False:
                mi = j
        p.material_index = mi
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not mask[f.index]], context="FACES")
    bm.normal_update()
    if hem is not None:   # straighten a horizontal hem: snap open-edge verts near the cut
        for v in bm.verts:
            if v.is_boundary and abs(v.co.z - hem) < 0.03:
                v.co.z = hem
    for v in bm.verts:
        v.co += v.normal * (push + (extra(v.co) if extra else 0.0))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    sub = g.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    return g


def hide_covered(body, masks):
    """Delete body faces fully hidden under garments (keeps a one-face ring at each
    garment edge), so skin cannot poke through at bends."""
    import bmesh
    cover = np.zeros(len(body.data.polygons), bool)
    for m in masks:
        cover |= m
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.faces.ensure_lookup_table()
    edge_v = set()
    for f in bm.faces:
        if not cover[f.index]:
            edge_v.update(v.index for v in f.verts)
    kill = [f for f in bm.faces if cover[f.index] and not any(v.index in edge_v for v in f.verts)]
    # grow the kept ring by one more face so nothing peeks at the hem
    ring = set()
    for f in bm.faces:
        if cover[f.index] and f not in kill:
            ring.update(v.index for v in f.verts)
    kill = [f for f in kill if not any(v.index in ring for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(body.data)
    bm.free()


# ------------------------------------------------------------------ public build
def build(kind="him", outfit="him_race", pose="stand", name=None, helmet=None, ground=True, wind=0.0,
          loc=(0, 0, 0), heading=0):
    """Rigged, restyled, dressed and posed character. Same signature and return value
    as characters.build: (root, J) with J relative to root."""
    name = name or f"{kind}_{outfit}"
    O = Ch.OUTFITS[outfit]
    arm, body, old_eyes, J0 = rig(kind, name=name)
    # skin + lips
    me = body.data
    me.materials.clear()
    me.materials.append(Ch.mat(O["skin"]))
    me.materials.append(Ch.mat("lip_him" if kind == "him" else "lip"))
    R = regions(body, J0)
    lip = R["lip"]
    for i, p in enumerate(me.polygons):
        p.material_index = 1 if lip[i] else 0
    if O.get("patch"):
        pth = os.path.join(Ch.TEX, "sticker_0.png")
        if os.path.exists(pth):
            d = (J0["elb_l"] - J0["sho_l"]).normalized()
            a = J0["sho_l"].lerp(J0["elb_l"], 0.32)
            out_dir = (Vector((1, 0, 0)) - d * d.x).normalized()
            bvh = BVHTree.FromPolygons([v.co for v in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])
            hit = bvh.ray_cast(a + out_dir * 0.2, -out_dir)
            cc = (hit[0] if hit[0] is not None else a + out_dir * 0.05) + out_dir * 0.0135
            pl = T.prim("plane", f"{name}_patch", T.image_mat("patch", pth), loc=tuple(cc), scale=(0.04, 0.04, 1))
            pl.rotation_euler = out_dir.to_track_quat("Z", "Y").to_euler()
            pl["no_outline"] = True
            _attach([pl], arm, "upper_arm_l")
    sub = body.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    # clothes
    layers = outfit_layers(outfit, R)
    garments = [make_garment(body, f"{name}_{L_[0]}", L_[1], L_[2], L_[4], L_[3], L_[5], L_[6] if len(L_) > 6 else None)
                for L_ in layers]
    if O.get("hair") and helmet != "full":   # hair cap = the scalp, pushed out (before faces are removed)
        cap = R["haircap"]
        garments.append(make_garment(body, f"{name}_haircap", cap, 0.007 if kind == "him" else 0.009, O["hair"], {}))
    hide_covered(body, [L[1] & ~R["neck_lo"] for L in layers if L[0] not in ("gloves", "lapel", "collar")])
    # face
    head_parts = []
    face_visible = helmet != "full"
    eyes = make_eyes(kind, old_eyes)
    head_parts += [e[0] for e in eyes]
    if face_visible:
        head_parts += lash_lines(body, eyes, kind, Ch.mat("lid"))
        head_parts += brows(body, eyes, kind, Ch.mat("brow"))
    c, hr = head_frame(body)
    if O.get("hair") and helmet != "full":
        hm = Ch.mat(O["hair"])
        if helmet != "open":
            head_parts += hair_strands(body, kind, c, hr, hm, wind, name)
    if helmet:
        # sized to the real head: the base heads are larger than the old sphere skulls
        hp = Ch.helmet_parts(name, kind, c + Vector((0, 0.004, -0.028)), Matrix.Identity(3), hr * 1.16, helmet)
        keep = [o for o in hp if not o.name.startswith(f"{name}_hstripe")]   # A1: plain glossy black
        for o in hp:
            if o not in keep:
                bpy.data.objects.remove(o, do_unlink=True)
        head_parts += keep
    _attach(head_parts, arm, "head")
    if outfit == "him_race":
        head_parts_zip = jacket_zips(J0, R, name)
        for bone, objs in head_parts_zip.items():
            _attach(objs, arm, bone)
    # pose
    J = pose_character(arm, body, kind, pose, ground=ground, loc=loc, heading=heading, meshes=garments)
    P = Ch.POSES[pose] if isinstance(pose, str) else pose
    for sd in "lr":
        if (P.get("grip") or {}).get(sd) == "cig":
            from . import props as Pr
            Pm = J["_Pm"]
            a = (Pm[f"index2_{sd}"].translation + Pm[f"middle2_{sd}"].translation) / 2
            cig = Pr.cigarette(lit=True)
            cig.location = a
            cig.rotation_euler = (Pm[f"index2_{sd}"].to_3x3() @ Matrix.Rotation(D(90), 3, "Z")).to_euler()
            mw = arm.matrix_world @ Matrix.Translation(a) @ cig.rotation_euler.to_matrix().to_4x4()
            cig.matrix_world = mw
            _attach([cig], arm, f"index2_{sd}")
    arm.name = name
    arm["joints"] = {k: list(v) for k, v in J.items() if isinstance(v, Vector)}
    return arm, J


def hair_strands(body, kind, c, hr, m, wind, name):
    """Him: short tousled tufts swept forward/up. Her: shoulder-length strands with a
    side-part fringe, blown back by `wind`. Roots are ray-cast onto the head."""
    import random
    me = body.data
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    rnd = random.Random(7 if kind == "him" else 11)
    out = []

    def surf(theta, el, lift=0.0):
        """Point on the head surface at azimuth theta (0 = front, + = character's left)
        and elevation el (radians), pushed out by `lift`."""
        d = Vector((math.sin(theta) * math.cos(el), -math.cos(theta) * math.cos(el), math.sin(el)))
        hit = bvh.ray_cast(c + d * hr * 3, -d)
        p = hit[0] if hit[0] is not None else c + d * hr
        return p + d * lift, d

    if kind == "him":
        # A1: thick, flat messy mop. Clumps lie along the scalp and fall down/forward:
        # a ragged fringe over the brow, sides over the ear tops, nape covered.
        for i in range(70):
            th = rnd.uniform(-3.14, 3.14)
            el = rnd.uniform(0.55, 1.35) if abs(th) < 1.2 else rnd.uniform(0.2, 1.2)
            p0, d = surf(th, el, 0.002)
            down = Vector((0, 0, -1)) - d * (-d.z)          # tangent pointing down the head
            down = down.normalized() if down.length > 1e-4 else Vector((0, -1, 0))
            front = abs(th) < 1.0
            flow = (down * 0.8 + Vector((0, -0.9 if front else 0, 0)) + Vector((math.sin(th) * 0.25, 0, 0))).normalized()
            L = rnd.uniform(0.06, 0.09) if front else rnd.uniform(0.05, 0.08)
            p1 = p0 + flow * L * 0.5 + d * 0.016
            p2 = p0 + flow * L + d * 0.006
            if front and el > 0.8:          # fringe tips hang over the forehead
                p2 += Vector((0, -0.006, -0.018 * rnd.uniform(0.5, 1.2)))
            t = T.tube(f"{name}_tuft{i}", [tuple(p0), tuple(p1), tuple(p2)],
                       [0.019, 0.015, 0.002], m, res=5)
            out.append(T.to_mesh(t))
        for i in range(8):                   # a few loose strands kicked up on the crown
            th = rnd.uniform(-1.2, 1.2)
            p0, d = surf(th, rnd.uniform(1.0, 1.4), 0.004)
            p2 = p0 + d * 0.03 + Vector((rnd.uniform(-0.02, 0.02), rnd.uniform(0.0, 0.02), 0))
            out.append(T.to_mesh(T.tube(f"{name}_kick{i}", [tuple(p0), tuple(p0.lerp(p2, 0.5) + d * 0.006), tuple(p2)],
                                        [0.008, 0.006, 0.001], m, res=4)))
    else:
        n = 64
        for i in range(n):
            th = -2.6 + 5.2 * i / (n - 1)
            if abs(th) < 0.62:        # keep the face open; the fringe covers the front
                continue
            el = rnd.uniform(0.35, 0.65)
            p0, d = surf(th, el, -0.002)
            side = Vector((math.sin(th), 0, 0)).normalized() if abs(math.sin(th)) > 0.05 else Vector()
            back = abs(th) > 2.0
            ln = rnd.uniform(0.25, 0.31) * (0.92 if back else 1.0)
            w = wind * (0.8 + rnd.uniform(0, 0.5))
            hor = Vector((math.sin(th), -math.cos(th) * 0.4, 0)).normalized()
            p1 = p0 + hor * 0.016 + Vector((0, 0, 0.004))
            p2 = p0 + hor * 0.03 + Vector((0, w * 0.06, -ln * 0.45))
            p3 = p0 + hor * 0.03 + Vector((0, 0.02 + w * 0.16, -ln + w * 0.05))
            t = T.tube(f"{name}_strand{i}", [tuple(p0), tuple(p1), tuple(p2), tuple(p3)],
                       [0.024, 0.028, 0.022, 0.005], m, res=5)
            out.append(T.to_mesh(t))
        # side-part fringe sweeping across the forehead to the right
        for i, (th, el, drop) in enumerate([(0.55, 1.15, 0.09), (0.3, 1.2, 0.1), (0.05, 1.2, 0.08), (-0.2, 1.1, 0.06)]):
            p0, d = surf(th, el, 0.004)
            p1, _ = surf(th - 0.35, el - 0.35, 0.013)
            p2, _ = surf(th - 0.75, el - 0.75, 0.008)
            p2 += Vector((0, 0, -drop * 0.3))
            t = T.tube(f"{name}_fringe{i}", [tuple(p0), tuple(p1), tuple(p2)], [0.017, 0.014, 0.003], m, res=5)
            out.append(T.to_mesh(t))
    return out


def back_mat(path):
    """Embroidered back panel: image over toon-shaded leather; transparent outside the art."""
    name = "backart_" + os.path.basename(path)
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = T.image_mat(name, path)
    return m


def tiger_texture():
    """Procedural embroidered back piece (A1): a red tiger climbing diagonally, head
    up-left and snarling, tail curling down-right, over cream ukiyo-e wave curls.
    Built from swept circles so the silhouette stays organic. Cached PNG."""
    from PIL import Image, ImageDraw, ImageFilter
    out = os.path.join(ASSETS, "build", "tex", "tiger_back2.png")
    if os.path.exists(out):
        return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    S = 2048
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    RED, DRED, CREAM, INK, SEA = (196, 58, 40, 255), (140, 30, 24, 255), (236, 224, 196, 255), (20, 16, 18, 255), (120, 140, 150, 255)

    def bez(P, n=60):
        out_ = []
        for i in range(n + 1):
            t = i / n
            pts = list(P)
            while len(pts) > 1:
                pts = [(pts[k][0] * (1 - t) + pts[k + 1][0] * t, pts[k][1] * (1 - t) + pts[k + 1][1] * t) for k in range(len(pts) - 1)]
            out_.append(pts[0])
        return out_

    def sweep(path, r0, r1, col, edge=None):
        n = len(path)
        if edge:
            for i, (x, y) in enumerate(path):
                r = r0 + (r1 - r0) * i / (n - 1) + 10
                d.ellipse((x - r, y - r, x + r, y + r), fill=edge)
        for i, (x, y) in enumerate(path):
            r = r0 + (r1 - r0) * i / (n - 1)
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def stripes(path, r0, r1, every, frac=0.85, w=16):
        n = len(path)
        for i in range(2, n - 2, every):
            (x0, y0), (x1, y1) = path[i - 1], path[i + 1]
            tx, ty = x1 - x0, y1 - y0
            L = math.hypot(tx, ty) or 1
            nx, ny = -ty / L, tx / L
            r = (r0 + (r1 - r0) * i / (n - 1)) * frac
            x, y = path[i]
            for sg in (1, -1):
                pts = [(x + nx * r * sg, y + ny * r * sg), (x + nx * r * 0.35 * sg + tx / L * 18, y + ny * r * 0.35 * sg + ty / L * 18)]
                d.line(pts, fill=INK, width=w)

    # waves (behind): cream curls with sea-grey lines
    for cx, cy, R in ((420, 1700, 300), (900, 1780, 260), (1420, 1720, 320), (1750, 1500, 220), (1700, 500, 230), (1880, 760, 160)):
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=CREAM)
        for k in range(1, 5):
            rr = R * (1 - k * 0.2)
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 200, 520, fill=SEA, width=14)
        for j in range(7):                       # foam fingers
            ang = math.radians(200 + j * 20)
            fx, fy = cx + math.cos(ang) * R, cy + math.sin(ang) * R
            d.ellipse((fx - 40, fy - 40, fx + 40, fy + 40), fill=CREAM, outline=SEA, width=8)
    # tail
    tail = bez([(1320, 1350), (1600, 1450), (1700, 1250), (1560, 1080)])
    sweep(tail, 46, 30, RED, INK)
    stripes(tail, 46, 30, 8, 1.0, 14)
    # legs (behind body first)
    for P, r in (([(1250, 1250), (1350, 1450), (1300, 1620)], 70), ([(820, 800), (620, 900), (520, 1000)], 62)):
        path = bez(P, 30); sweep(path, r, r * 0.7, DRED, INK); stripes(path, r, r * 0.7, 7, 1.0, 12)
    # body: spine from haunch (lower right) to shoulders (upper left)
    body = bez([(1300, 1300), (1150, 1050), (900, 950), (760, 700)], 70)
    sweep(body, 190, 150, RED, INK)
    stripes(body, 190, 150, 6, 0.95, 20)
    # front legs (in front)
    for P, r in (([(1280, 1250), (1150, 1450), (1000, 1580)], 72), ([(760, 760), (560, 640), (430, 520)], 64)):
        path = bez(P, 30); sweep(path, r, r * 0.7, RED, INK); stripes(path, r, r * 0.7, 7, 1.0, 12)
        x, y = path[-1]
        d.ellipse((x - 75, y - 60, x + 75, y + 60), fill=CREAM, outline=INK, width=10)
        for c_ in (-40, 0, 40):
            d.line([(x + c_, y - 30), (x + c_ - 20, y - 90)], fill=INK, width=10)
    # head: snarling, facing up-left
    hx, hy = 640, 520
    d.polygon([(hx - 40, hy - 170), (hx + 40, hy - 260), (hx + 90, hy - 150)], fill=RED, outline=INK, width=10)
    d.polygon([(hx + 120, hy - 80), (hx + 250, hy - 120), (hx + 190, hy + 10)], fill=RED, outline=INK, width=10)
    d.ellipse((hx - 190, hy - 190, hx + 190, hy + 170), fill=RED, outline=INK, width=14)
    d.ellipse((hx - 230, hy - 20, hx - 40, hy + 140), fill=CREAM, outline=INK, width=10)      # muzzle
    d.polygon([(hx - 260, hy + 60), (hx - 80, hy + 90), (hx - 230, hy + 210)], fill=(110, 20, 24, 255), outline=INK, width=10)  # open jaw
    for fx in (-220, -150):
        d.polygon([(hx + fx, hy + 70), (hx + fx + 22, hy + 70), (hx + fx + 10, hy + 130)], fill=CREAM)
    d.ellipse((hx - 120, hy - 90, hx - 50, hy - 40), fill=(240, 200, 60, 255), outline=INK, width=10)  # eye
    d.ellipse((hx - 95, hy - 75, hx - 75, hy - 55), fill=INK)
    for k in range(5):                                     # head stripes
        a0 = math.radians(-60 + k * 28)
        d.line([(hx + math.cos(a0) * 180, hy + math.sin(a0) * 175), (hx + math.cos(a0) * 90, hy + math.sin(a0) * 80)], fill=INK, width=16)
    d.line([(hx - 200, hy - 10), (hx - 260, hy - 40)], fill=CREAM, width=6)
    d.line([(hx - 200, hy + 20), (hx - 270, hy + 20)], fill=CREAM, width=6)
    im = im.filter(ImageFilter.SMOOTH_MORE).resize((1024, 1024), Image.LANCZOS)
    im.save(out)
    return out

def jacket_zips(J, R, name):
    """A1 jacket hardware: zip along the left front edge, diagonal chest-pocket zip,
    cuff zips. Rigid tubes, parented to the bone they ride on."""
    zm = Ch.mat("zip")
    out = {"spine": [], "chest": [], "forearm_l": [], "forearm_r": []}
    waist = R["waist"]
    pts = []
    for k in range(7):
        zz = waist - 0.03 + (J["chest"].z + 0.06 - (waist - 0.03)) * k / 6
        zo = np.clip((zz - (waist + 0.08)) / ((J["chest"].z + 0.1) - (waist + 0.08)), 0, 1)
        xx = 0.05 + 0.07 * zo + 0.006
        # front surface depth at that height
        sel = R["torso"] & (np.abs(R["z"] - zz) < 0.015) & (np.abs(R["x"] - xx) < 0.015) & (R["y"] < 0)
        yy = float(R["y"][sel].min()) - 0.017 if sel.any() else -0.13
        pts.append((xx, yy, zz))
    out["spine"].append(T.to_mesh(T.tube(f"{name}_zip_front", pts, [0.0022] * len(pts), zm, res=4)))
    c = J["chest"]
    p0 = (-0.11, c.y - 0.115, c.z + 0.02)
    p1 = (-0.05, c.y - 0.125, c.z - 0.06)
    out["chest"].append(T.to_mesh(T.tube(f"{name}_zip_pocket", [p0, p1], [0.0022, 0.0022], zm, res=4)))
    for sd in "lr":
        w, e = J[f"wri_{sd}"], J[f"elb_{sd}"]
        a = w.lerp(e, 0.05)
        b = w.lerp(e, 0.28)
        sg = 1 if sd == "l" else -1
        off = Vector((sg * 0.0, 0.032, 0))      # zips on the back of the cuff
        out[f"forearm_{sd}"].append(T.to_mesh(T.tube(f"{name}_zip_cuff_{sd}", [tuple(a + off), tuple(b + off)], [0.002, 0.002], zm, res=4)))
    for objs in out.values():
        for o in objs:
            o["no_outline"] = True
    return out
