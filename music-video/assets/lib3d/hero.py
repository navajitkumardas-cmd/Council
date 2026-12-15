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
