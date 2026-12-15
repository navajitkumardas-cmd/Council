"""Toon (cel-shaded) toolkit for Blender's Cycles engine, which is the engine
that renders headless here.

Look: flat 2-tone cel shading with hard, real cast shadows, a thin coloured
rim light on the side the rim light comes from, and inverted-hull ink outlines.
Characters render on a transparent background so they can be composited over
the painted 2D plates (3D characters in a 2D world).
"""
import math

import bpy
from mathutils import Vector, Euler

# ------------------------------------------------------------------ scene
SCENE = dict(key_dir=Vector((0.5, -0.6, 0.65)).normalized(), rim_dir=Vector((-0.8, 0.5, 0.3)).normalized(),
             rim_col=(0.3, 0.9, 1.0), rim_w=0.2, shadow_tint=(0.42, 0.36, 0.62), ink=(0.05, 0.035, 0.06))
_MATS = []


def new_scene(res=(1280, 720), samples=12, transparent=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    _INK.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.cycles.diffuse_bounces = 0
    sc.cycles.glossy_bounces = 0
    sc.cycles.transmission_bounces = 0
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.filter_width = 1.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    w = bpy.data.worlds.new("world")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[1].default_value = 0.0
    return sc


def lights(preset="neon_night", key_strength=None):
    """Lighting presets. The key light drives the cel terminator and the rim
    light colours the edges; the shadow tint is the colour of the unlit side."""
    P = {
        # name: key dir, key colour, rim dir, rim colour, shadow tint
        "neon_night": ((0.55, -0.55, 0.6), (1.0, 0.86, 0.9), (-0.8, 0.45, 0.35), (0.25, 0.95, 1.0), (0.30, 0.22, 0.48)),
        "dusk": ((-0.7, -0.4, 0.45), (1.0, 0.72, 0.6), (0.85, 0.4, 0.3), (1.0, 0.35, 0.65), (0.36, 0.25, 0.52)),
        "dawn": ((0.6, 0.5, 0.35), (1.0, 0.86, 0.72), (-0.7, -0.3, 0.4), (0.7, 0.85, 1.0), (0.55, 0.52, 0.66)),
        "red_room": ((-0.6, 0.6, 0.3), (1.0, 0.38, 0.12), (0.7, -0.2, 0.5), (1.0, 0.55, 0.2), (0.18, 0.04, 0.05)),
        "studio": ((0.5, -0.7, 0.7), (1.0, 0.97, 0.94), (-0.75, 0.55, 0.35), (0.55, 0.85, 1.0), (0.5, 0.47, 0.62)),
        "gold": ((0.4, -0.6, 0.6), (1.0, 0.85, 0.55), (-0.8, 0.4, 0.4), (1.0, 0.75, 0.3), (0.35, 0.24, 0.30)),
        "hospital": ((0.2, -0.5, 0.9), (0.92, 0.96, 1.0), (-0.8, 0.5, 0.2), (0.75, 0.85, 0.95), (0.55, 0.6, 0.68)),
    }
    kd, kc, rd, rc, st = P[preset]
    SCENE["key_dir"] = Vector(kd).normalized()
    SCENE["rim_dir"] = Vector(rd).normalized()
    SCENE["rim_col"] = rc
    SCENE["shadow_tint"] = st
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    ld = bpy.data.lights.new("key", 'SUN')
    ld.energy = key_strength or 2.6
    ld.color = lin(kc)
    ld.angle = 0.0
    lo = bpy.data.objects.new("key", ld)
    sc.collection.objects.link(lo)
    lo.rotation_euler = Vector(kd).to_track_quat('Z', 'Y').to_euler()
    for m in _MATS:
        _update(m)


# ------------------------------------------------------------------ materials
def _n(nt, kind, loc, **kw):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def toon(name, color, shadow=None, rim=1.0, gloss=0.0, emit=0.0, lift=0.0):
    """Cel material.
    color:  lit colour (linear-ish RGB, 0-1)
    shadow: unlit colour (default = colour x scene shadow tint)
    rim:    rim light amount (0 = none)
    gloss:  adds a hard specular stripe (helmets, paint, chrome)
    emit:   self-lit (lamps, neon) 0-1
    lift:   0-1, lifts the shadow toward a warm version of the base (skin: fakes light scattering under the skin)
    """
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, "ShaderNodeOutputMaterial", (900, 0))
    m["base"] = list(color)
    m["shadow"] = list(shadow) if shadow else []
    m["rim"] = rim
    m["emit"] = emit
    m["lift"] = lift
    # shadow fill (emission) + toon diffuse (lit - shadow)
    e_sh = _n(nt, "ShaderNodeEmission", (300, 200), name="SH")
    toon = _n(nt, "ShaderNodeBsdfToon", (300, 0), name="TOON")
    toon.component = 'DIFFUSE'
    toon.inputs["Size"].default_value = 0.86
    toon.inputs["Smooth"].default_value = 0.015
    add1 = _n(nt, "ShaderNodeAddShader", (500, 100))
    nt.links.new(e_sh.outputs[0], add1.inputs[0])
    nt.links.new(toon.outputs[0], add1.inputs[1])
    # rim: grazing facing x side mask
    lw = _n(nt, "ShaderNodeLayerWeight", (-400, -250))
    lw.inputs["Blend"].default_value = 0.5
    geo = _n(nt, "ShaderNodeNewGeometry", (-400, -450))
    rd = _n(nt, "ShaderNodeCombineXYZ", (-400, -650), name="RIMDIR")
    dot = _n(nt, "ShaderNodeVectorMath", (-200, -500), operation='DOT_PRODUCT')
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    nt.links.new(rd.outputs[0], dot.inputs[1])
    side = _n(nt, "ShaderNodeMath", (0, -500), operation='GREATER_THAN')
    side.inputs[1].default_value = 0.15
    nt.links.new(dot.outputs["Value"], side.inputs[0])
    edge = _n(nt, "ShaderNodeMath", (-200, -250), operation='GREATER_THAN', name="RIMW")
    nt.links.new(lw.outputs["Facing"], edge.inputs[0])
    mask = _n(nt, "ShaderNodeMath", (150, -350), operation='MULTIPLY')
    nt.links.new(edge.outputs[0], mask.inputs[0])
    nt.links.new(side.outputs[0], mask.inputs[1])
    e_rim = _n(nt, "ShaderNodeEmission", (300, -250), name="RIM")
    nt.links.new(mask.outputs[0], e_rim.inputs["Strength"])
    add2 = _n(nt, "ShaderNodeAddShader", (650, 0))
    nt.links.new(add1.outputs[0], add2.inputs[0])
    nt.links.new(e_rim.outputs[0], add2.inputs[1])
    last = add2
    if gloss:
        # hard specular stripe: toon glossy
        g = _n(nt, "ShaderNodeBsdfToon", (300, -700), name="GLOSS")
        g.component = 'GLOSSY'
        g.inputs["Size"].default_value = 0.18
        g.inputs["Smooth"].default_value = 0.02
        g.inputs["Color"].default_value = (gloss, gloss, gloss, 1)
        add3 = _n(nt, "ShaderNodeAddShader", (780, -150))
        nt.links.new(last.outputs[0], add3.inputs[0])
        nt.links.new(g.outputs[0], add3.inputs[1])
        last = add3
    if emit:
        e = _n(nt, "ShaderNodeEmission", (650, 250), name="SELF")
        mixs = _n(nt, "ShaderNodeMixShader", (820, 150))
        mixs.inputs[0].default_value = emit
        nt.links.new(last.outputs[0], mixs.inputs[1])
        nt.links.new(e.outputs[0], mixs.inputs[2])
        last = mixs
    nt.links.new(last.outputs[0], out.inputs["Surface"])
    _MATS.append(m)
    _update(m)
    return m


def lin(c):
    """sRGB (what we design in) -> linear (what Cycles wants)."""
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c[:3]]


def _update(m):
    nt = m.node_tree
    base = lin(m["base"])
    sh = lin(m["shadow"]) if m["shadow"] else [base[i] * lin(SCENE["shadow_tint"])[i] for i in range(3)]
    lf = m.get("lift", 0.0)
    if lf:
        warm = (1.0, 0.62, 0.55)
        sh = [sh[i] * (1 - lf) + base[i] * warm[i] * lf for i in range(3)]
    nt.nodes["SH"].inputs["Color"].default_value = (*sh, 1)
    nt.nodes["SH"].inputs["Strength"].default_value = 1.0
    lit = [max(0.0, base[i] - sh[i]) for i in range(3)]
    nt.nodes["TOON"].inputs["Color"].default_value = (*lit, 1)
    r = SCENE["rim_dir"]
    rd = nt.nodes["RIMDIR"]
    rd.inputs[0].default_value, rd.inputs[1].default_value, rd.inputs[2].default_value = r
    nt.nodes["RIMW"].inputs[1].default_value = 1.0 - SCENE["rim_w"]
    rc = lin(SCENE["rim_col"])
    k = m["rim"]
    nt.nodes["RIM"].inputs["Color"].default_value = (rc[0] * k, rc[1] * k, rc[2] * k, 1)
    if "SELF" in nt.nodes:
        nt.nodes["SELF"].inputs["Color"].default_value = (*base, 1)
        nt.nodes["SELF"].inputs["Strength"].default_value = 1.0


def image_mat(name, path, emit=True):
    """Flat image (decals, wings, sticker) with alpha; unlit."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, "ShaderNodeOutputMaterial", (600, 0))
    tex = _n(nt, "ShaderNodeTexImage", (0, 0))
    tex.image = bpy.data.images.load(path)
    tex.interpolation = 'Linear'
    e = _n(nt, "ShaderNodeEmission", (250, 50))
    nt.links.new(tex.outputs["Color"], e.inputs["Color"])
    tr = _n(nt, "ShaderNodeBsdfTransparent", (250, -100))
    mx = _n(nt, "ShaderNodeMixShader", (430, 0))
    nt.links.new(tex.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


_INK = {}


def ink_mat(color=None):
    color = color or SCENE["ink"]
    key = tuple(round(c, 3) for c in color)
    if key in _INK:
        return _INK[key]
    m = bpy.data.materials.new("ink")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, "ShaderNodeOutputMaterial", (600, 0))
    geo = _n(nt, "ShaderNodeNewGeometry", (0, 200))
    lp = _n(nt, "ShaderNodeLightPath", (0, 0))
    e = _n(nt, "ShaderNodeEmission", (200, -150))
    e.inputs["Color"].default_value = (*lin(color), 1)
    tr = _n(nt, "ShaderNodeBsdfTransparent", (200, 0))
    mx = _n(nt, "ShaderNodeMaximum" if False else "ShaderNodeMath", (200, 200), operation='MAXIMUM')
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[1])
    ms = _n(nt, "ShaderNodeMixShader", (400, 0))
    nt.links.new(mx.outputs[0], ms.inputs[0])
    nt.links.new(e.outputs[0], ms.inputs[1])
    nt.links.new(tr.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    _INK[key] = m
    return m


def outline(obj, width=0.008, color=None):
    """Inverted hull outline."""
    if obj.type != 'MESH':
        return obj
    ink = ink_mat(color)
    obj.data.materials.append(ink)
    mod = obj.modifiers.new("outline", 'SOLIDIFY')
    mod.thickness = -width
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(obj.data.materials) - 1
    mod.use_quality_normals = True
    return obj


# ------------------------------------------------------------------ geometry helpers
def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_obj(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o)
    if mat:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return o


def prim(kind, name, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), sub=0, bevel=0.0, smooth=True, **kw):
    ops = {
        "cube": bpy.ops.mesh.primitive_cube_add,
        "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
        "cyl": bpy.ops.mesh.primitive_cylinder_add,
        "cone": bpy.ops.mesh.primitive_cone_add,
        "torus": bpy.ops.mesh.primitive_torus_add,
        "plane": bpy.ops.mesh.primitive_plane_add,
        "ico": bpy.ops.mesh.primitive_ico_sphere_add,
    }
    if kind == "sphere":
        kw.setdefault("segments", 32)
        kw.setdefault("ring_count", 16)
    if kind == "cyl":
        kw.setdefault("vertices", 24)
    ops[kind](location=loc, rotation=rot, **kw)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if mat:
        o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("bevel", 'BEVEL')
        b.width = bevel
        b.segments = 3
        b.limit_method = 'ANGLE'
    if sub:
        s = o.modifiers.new("sub", 'SUBSURF')
        s.levels = s.render_levels = sub
    if smooth and o.type == 'MESH':
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def tube(name, pts, radii, mat, res=10, closed=False, taper_end=True):
    """Smooth tube along points (bezier curve with per-point radius)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 4
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p, r in zip(sp.bezier_points, pts, radii):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = r
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu)
    link(o)
    if mat:
        cu.materials.append(mat)
    return o


def to_mesh(o):
    """Convert curve/modified object to a mesh (needed for outlines on curves)."""
    bpy.context.view_layer.objects.active = o
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def skin_body(name, joints, edges, radii, mat, sub=2, root=0):
    """Organic limb/torso mesh from a joint graph using the Skin modifier.
    joints: list of xyz, edges: list of (i, j), radii: list of (rx, ry)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(j) for j in joints], edges, [])
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o)
    if mat:
        me.materials.append(mat)
    sk = o.modifiers.new("skin", 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    if not me.skin_vertices:
        me.skin_vertices.new()
    for v, r in zip(me.skin_vertices[0].data, radii):
        v.radius = r
        v.use_root = False
    me.skin_vertices[0].data[root].use_root = True
    s = o.modifiers.new("sub", 'SUBSURF')
    s.levels = s.render_levels = sub
    return o


def parent(children, par):
    for c in children:
        c.parent = par
    return par


def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    link(e)
    e.location = loc
    return e


# ------------------------------------------------------------------ camera / render
def camera(target=(0, 0, 1), yaw=20, pitch=8, dist=6.0, lens=50, ortho=None, shift=(0, 0)):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_end = 500
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    cd.shift_x, cd.shift_y = shift
    c = bpy.data.objects.new("cam", cd)
    link(c)
    y, p = math.radians(yaw), math.radians(pitch)
    t = Vector(target)
    c.location = t + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist
    c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c


def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def outline_all(width=0.008, skip=()):
    for o in list(bpy.context.scene.objects):
        if o.type in ('MESH',) and not o.name.startswith(tuple(skip)) and not o.get("no_outline"):
            if "outline" not in o.modifiers:
                outline(o, width * o.get("ow", 1.0))


def extrude_profile(name, pts, width, mat, bevel=0.02, segs=3, sub=0, x0=0.0):
    """Side-profile shape: pts = [(y, z), ...] (closed polygon in the bike's side plane),
    extruded along X. width: number or list (one per point) for tapering."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts)
    ws = width if isinstance(width, (list, tuple)) else [width] * n
    L = [bm.verts.new((x0 - w / 2, y, z)) for (y, z), w in zip(pts, ws)]
    Rv = [bm.verts.new((x0 + w / 2, y, z)) for (y, z), w in zip(pts, ws)]
    bm.faces.new(L[::-1])
    bm.faces.new(Rv)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((L[i], L[j], Rv[j], Rv[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o)
    me.materials.append(mat)
    if bevel:
        b = o.modifiers.new("bevel", 'BEVEL')
        b.width = bevel
        b.segments = segs
        b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(40)
    if sub:
        s = o.modifiers.new("sub", 'SUBSURF')
        s.levels = s.render_levels = sub
    for p in me.polygons:
        p.use_smooth = True
    o.data.shade_auto_smooth if hasattr(o.data, "shade_auto_smooth") else None
    return o
