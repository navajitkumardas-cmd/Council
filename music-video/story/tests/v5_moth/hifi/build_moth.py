"""THE MOTH MAN, high-fidelity rebuild from the ground up (user's design, round 14).

The user's painting, rebuilt as a 3D model rendered as 2D:
  body   CC0 Blender Studio human base mesh (stylised male), auto-rigged by the character
         session's hero.rig() (read only), posed in the painting's reach; rendered as a
         dark body traced by WHITE Line Art ink (the painting's white line figure)
  head   a pale cocoon: a wrapped, folded shell over the head, twisting into the neck
  wings  4K procedural luna-moth wings (make_wings.py), fore + hind, on flap bones
         rooted at the shoulder blades

Usage (Blender as a Python module):
  ASSETS=/path/to/music-video/assets python3 build_moth.py OUT_DIR [frames] [res_scale]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.environ.get("ASSETS", os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "assets")))
sys.path.insert(0, ASSETS)
SKILL = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".claude", "skills", "drawn-anime-shot", "scripts"))
sys.path.insert(0, SKILL)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from lib3d import toon as T, hero  # noqa: E402
import gp_ink  # noqa: E402

# Pose: armature-space directions per bone (the character faces -Y, up is +Z, its left is +X).
# From the painting: torso pitched forward, neck craned out, both arms reaching straight
# ahead at shoulder height, the upper arm a little higher, wrists limp and hands curled.
REACH = {
    "spine": (0, -0.22, 1), "chest": (0, -0.42, 1), "neck": (0, -1.0, 1), "head": (0, -1, 0.55),
    "upper_arm_l": (0.12, -1, 0.05), "forearm_l": (0.04, -1, 0.16), "hand_l": (0, -0.55, -0.85),
    "upper_arm_r": (-0.12, -1, -0.38), "forearm_r": (-0.04, -1, -0.12), "hand_r": (0, -0.45, -0.9),
    "thigh_l": (0, -0.30, -1), "shin_l": (0, 0.05, -1),
    "thigh_r": (0, 0.22, -1), "shin_r": (0, 0.42, -1),
}
CURL = 0.55   # finger curl per joint (radians): the painting's hanging, half-closed hands


def aim(arm, bone, d):
    pb = arm.pose.bones[bone]
    bpy.context.view_layer.update()
    M = pb.matrix.copy()
    q = M.col[1].xyz.normalized().rotation_difference(Vector(d).normalized())
    R = q.to_matrix().to_4x4() @ M.to_3x3().to_4x4()
    R.translation = M.translation
    pb.matrix = R


def pose(arm, P, reach=0.0, breath=0.0):
    """Apply the reach pose; `reach` lifts/extends the arms a little (animated longing)."""
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)
    order = ["spine", "chest", "neck", "head", "upper_arm_l", "forearm_l", "hand_l",
             "upper_arm_r", "forearm_r", "hand_r", "thigh_l", "shin_l", "thigh_r", "shin_r"]
    for b in order:
        if b not in arm.pose.bones:
            continue
        d = Vector(P[b])
        if b.startswith(("upper_arm", "forearm")):
            d.z += 0.12 * reach
        if b == "chest":
            d.y -= 0.08 * reach
            d.z += 0.03 * breath
        aim(arm, b, d)
    for pb in arm.pose.bones:
        n = pb.name
        if n[:-2].rstrip("123") in ("index", "middle", "ring", "pinky") and n[-1] in "lr":
            pb.rotation_euler = (CURL, 0, 0)
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (CURL, 0, 0)
    bpy.context.view_layer.update()


def holdout_mat():
    m = bpy.data.materials.new("holdout")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    h = nt.nodes.new("ShaderNodeHoldout")
    nt.links.new(h.outputs[0], o.inputs["Surface"])
    return m


def cocoon(center, fwd, size=(0.150, 0.190, 0.158), mat=None, seed=0):
    """The pale wrapped head: a shell whose folds radiate from where it twists into the neck."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=80, radius=1.0)
    folds = []
    for v in bm.verts:
        x, y, z = v.co
        phi = math.atan2(z, x)
        t = (y + 1) / 2                             # 0 at the back pole (neck), 1 at the front
        twist = 2.4 * (1 - t)                       # folds spiral in as they reach the neck
        crumple = (math.sin(13.1 * x + 7.3 * y) * math.sin(11.7 * z - 5.1 * y + 1.1) * math.sin(9.3 * x + 12.9 * z))
        d = (0.030 * math.sin(7 * phi + twist * 3 + 0.7 + 0.8 * math.sin(3 * phi + 4 * t))
             + 0.016 * math.sin(17 * phi - 5 * t + 1.3) + 0.020 * crumple) * (0.35 + 0.65 * math.sin(math.pi * min(1, t * 1.15)))
        bulge = 1 + 0.10 * t - 0.25 * max(0, 0.25 - t) * 4      # fuller at the face, pinched at the neck
        r = (1 + d) * bulge
        v.co = Vector((x * r * size[0], y * r * size[1], z * r * size[2]))
        folds.append(d)
    me = bpy.data.meshes.new("cocoon")
    bm.to_mesh(me)
    bm.free()
    lo, hi = min(folds), max(folds)
    at = me.attributes.new("fold", "FLOAT", "POINT")
    for i, f in enumerate(folds):
        at.data[i].value = (f - lo) / (hi - lo + 1e-9)
    for p_ in me.polygons:
        p_.use_smooth = True
    o = bpy.data.objects.new("cocoon", me)
    T.link(o)
    if mat:
        me.materials.append(mat)
    # local +Y is the face direction
    q = Vector((0, 1, 0)).rotation_difference(Vector(fwd).normalized())
    o.matrix_world = Matrix.Translation(center) @ q.to_matrix().to_4x4()
    return o


def cocoon_mat():
    """Pale cream shell, lit from the left (the spotlight), fold valleys shaded green-grey
    as in the painting. Emission-based so it renders the same in any engine."""
    m = bpy.data.materials.new("cocoon_shell")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    N = lambda k: nt.nodes.new(k)
    out = N("ShaderNodeOutputMaterial")
    em = N("ShaderNodeEmission")
    fold = N("ShaderNodeAttribute"); fold.attribute_name = "fold"
    geo = N("ShaderNodeNewGeometry")
    dot = N("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (-0.85, -0.25, 0.45)          # toward the lamp
    lam = N("ShaderNodeMapRange"); lam.inputs[1].default_value = -0.6; lam.inputs[2].default_value = 1.0
    lam.inputs[3].default_value = 0.50; lam.inputs[4].default_value = 1.0
    fr = N("ShaderNodeLayerWeight"); fr.inputs[0].default_value = 0.35
    rim = N("ShaderNodeMapRange"); rim.inputs[3].default_value = 1.0; rim.inputs[4].default_value = 0.72
    mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mul2 = N("ShaderNodeMath"); mul2.operation = "MULTIPLY"
    ramp = N("ShaderNodeValToRGB")                              # fold valley -> ridge colour
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.42, 0.46, 0.36, 1)   # green-grey valleys
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.96, 0.93, 0.80, 1)   # cream ridges
    sc = N("ShaderNodeVectorMath"); sc.operation = "SCALE"
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    nt.links.new(dot.outputs["Value"], lam.inputs[0])
    nt.links.new(fr.outputs["Facing"], rim.inputs[0])
    nt.links.new(lam.outputs[0], mul.inputs[0])
    nt.links.new(rim.outputs[0], mul.inputs[1])
    nt.links.new(fold.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], sc.inputs[0])
    nt.links.new(mul.outputs[0], sc.inputs["Scale"])
    nt.links.new(sc.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def wing_plane(name, tex, size, root_uv, mat_emit=1.0):
    u0, v0 = root_uv
    vs = [(-u0 * size, 0, -v0 * size), ((1 - u0) * size, 0, -v0 * size),
          ((1 - u0) * size, 0, (1 - v0) * size), (-u0 * size, 0, (1 - v0) * size)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, (a, b) in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = (a, b)
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(T.image_mat(name + "_mat", tex))
    return o


def bone_world(arm, b):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ pb.head, arm.matrix_world @ pb.tail


def attach(o, arm, bone):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent, o.parent_type, o.parent_bone = arm, "BONE", bone
    bpy.context.view_layer.update()
    o.matrix_world = mw


def build(res=(1920, 1080), tex=os.path.join(HERE, "tex")):
    T.new_scene(res=res, samples=8, transparent=True)
    T.lights("studio")
    arm, body, eyes, J = hero.rig("him", name="moth")
    for e in eyes:
        bpy.data.objects.remove(e, do_unlink=True)
    # the body is never seen as a surface: it only hides what is behind it and carries the ink
    body.data.materials.clear()
    body.data.materials.append(holdout_mat())
    arm.rotation_euler = (0, 0, -math.pi / 2)        # face screen-left (toward the light)
    pose(arm, REACH)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    arm.location.z -= min((ev.matrix_world @ v.co).z for v in ev.data.vertices)
    bpy.context.view_layer.update()

    # light from the LEFT, where the spotlight is: the cocoon's lit side faces the lamp
    key = bpy.data.objects["key"]
    kd = Vector((-0.92, -0.25, 0.30)).normalized()
    key.rotation_euler = kd.to_track_quat("Z", "Y").to_euler()
    T.SCENE["key_dir"] = kd
    cream = T.toon("sash", (0.93, 0.90, 0.78), shadow=(0.62, 0.60, 0.50), rim=0.6)
    shell = cocoon_mat()

    hh, ht = bone_world(arm, "head")
    fwd = Vector((-1, 0, -0.30)).normalized()
    head = cocoon(hh + (ht - hh) * 0.50 + fwd * 0.005, fwd, mat=shell)
    attach(head, arm, "head")
    # wing root between the shoulder blades
    ch, ct = bone_world(arm, "chest")
    back = Vector((1, 0, 0))
    root = ct + back * 0.10 - Vector((0, 0, 0.10))
    nape = hh + back * 0.06
    sash = T.tube("sash", [hh + back * 0.14 + Vector((0, -0.04, 0.03)), nape + back * 0.12 + Vector((0, -0.08, -0.08)),
                           root + Vector((0.04, -0.12, 0.06)), root + Vector((0.08, -0.12, -0.06))],
                  [0.022, 0.018, 0.015, 0.010], shell)
    attach(sash, arm, "chest")

    wings = {}
    for side, dy, tint in (("near", -0.06, 1.0), ("far", 0.07, 0.72)):
        piv = bpy.data.objects.new(f"pivot_{side}", None)
        T.link(piv)
        piv.location = root + Vector((0, dy, 0))
        fl = bpy.data.objects.new(f"flap_{side}", None)
        T.link(fl)
        fl.parent = piv
        fw = wing_plane(f"fore_{side}", os.path.join(tex, "forewing.png"), 1.10, (0.07, 0.065))
        hw = wing_plane(f"hind_{side}", os.path.join(tex, "hindwing.png"), 0.95, (0.07, 0.93))
        for w in (fw, hw):
            w.parent = fl
        hw.location = (0.02, 0.004 if side == "near" else -0.004, -0.05)
        fw.rotation_euler = (0, math.radians(-12 if side == "near" else -26), 0)   # in-plane: more upright; far one higher
        hw.rotation_euler = (0, math.radians(-2 if side == "near" else -10), 0)
        for w in (fw, hw):
            em = next(n for n in w.data.materials[0].node_tree.nodes if n.type == "EMISSION")
            em.inputs["Strength"].default_value = tint
        attach(piv, arm, "chest")
        wings[side] = (fl, fw, hw)
    return arm, body, head, sash, wings


def flap(wings, t):
    """Real flap: the wings swing in depth about the body axis (foreshortening), the hind
    pair trailing the fore pair, the far pair a beat behind the near one."""
    for side, lag in (("near", 0.0), ("far", 0.18)):
        piv, fw, hw = wings[side]
        a = 0.5 - 0.5 * math.cos(2 * math.pi * (t - lag) / 1.7)
        piv.rotation_euler = (0, 0, math.radians(6 + 50 * a) * (-1 if side == "near" else 1))
        hw.rotation_euler.z = math.radians(-10 * (0.5 - 0.5 * math.cos(2 * math.pi * (t - lag - 0.12) / 1.7)))


def render_passes(path_base, ink, body, head, sash, wings):
    allw = [o for v in wings.values() for o in v[1:]]
    def vis(objs, on):
        for o in objs:
            o.hide_render = not on
    only = os.environ.get("PASSES", "wings,ink,head").split(",")
    vis(allw, True); vis([head, sash, ink], False)
    if "wings" in only:
        T.render(path_base + "_wings.png")
    vis(allw, False); vis([ink], True)
    if "ink" in only:
        T.render(path_base + "_ink.png")
    vis([ink], False); vis([head, sash], True)
    if "head" in only:
        T.render(path_base + "_head.png")
    vis(allw + [ink], True)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    sc = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    os.makedirs(out, exist_ok=True)
    arm, body, head, sash, wings = build((int(1920 * sc), int(1080 * sc)))
    cam = T.camera((0.32, 0, 1.12), yaw=-18, pitch=4, dist=30, lens=50, ortho=4.1)
    ink = gp_ink.ink_lineart(cam, color=(1, 1, 1), radius=0.0085, name="ink")
    la = ink.modifiers["lineart"]
    la.source_type = "OBJECT"
    la.source_object = body
    import json
    marks = {}
    for k in range(n):                       # one drawing per k, exposed on twos at 24 fps
        t = k * 2 / 24.0
        pulse = math.exp(-((t * 96 / 60) % 1.0) * 4)
        pose(arm, REACH, reach=math.sin(t * 2.2) + 0.3 * pulse, breath=math.sin(t * 1.3))
        flap(wings, t)
        gp_ink.set_boil(ink, 1000 + k)
        bpy.context.view_layer.update()
        render_passes(os.path.join(out, f"d{k:04d}"), ink, body, head, sash, wings)
        from bpy_extras.object_utils import world_to_camera_view
        hp = world_to_camera_view(bpy.context.scene, cam, head.matrix_world.translation)
        marks[f"d{k:04d}"] = {"head": [hp.x, 1 - hp.y]}
        json.dump(marks, open(os.path.join(out, "marks.json"), "w"))
        print("drawing", k, flush=True)


if __name__ == "__main__":
    main()
