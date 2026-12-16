"""The 3D world at real scale, toon-shaded (environments v4).

Units are metres. X runs along the road (the camera tracks along X), Y is depth
away from the camera, Z is up. Every builder is periodic along X with period P,
so a side-on strip rendered across exactly one period tiles seamlessly.

ocean_road(): S02/S06, ocean road at night seen side-on (concept E1).
  near sidewalk | two-lane road (2 x 3.5 m) | promenade with palms (12 m) and
  sodium lamps (9 m cobra heads) | low sea wall (0.9 m) | dark bay | skyline
  of slim glass towers + pastel art-deco blocks across the water, with rooftop
  light bands that can pulse with the audio.

CC0 inputs from Poly Haven (fetch_assets.sh): the shanghai_bund HDRI (night
city fill light, never shown: skies are painted 2D), asphalt_02 and
brushed_concrete albedo maps.
"""
import math
import os
import random

import bpy
from mathutils import Vector

from . import toon as T
from . import mech as K
from .mech import C

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "..", "vendor", "polyhaven")
_M = {}


def m(key, col, **kw):
    if key not in _M:
        _M[key] = T.toon(key, C(col) if isinstance(col, str) else col, **kw)
    return _M[key]


def reset():
    _M.clear()


def vendor(rel):
    p = os.path.join(VENDOR, rel)
    if not os.path.exists(p):
        raise FileNotFoundError(f"{p} missing: run ./fetch_assets.sh")
    return p


# ------------------------------------------------------------------ materials
def textured_toon(name, col, img_rel, scale=(1, 1), mix=0.55, **kw):
    kw.setdefault("rim", 0.0)  # flat ground surfaces: keep the rim light off the kerb edges
    """Toon material whose lit/shadow colours are modulated by a CC0 albedo map
    (greyscale detail only, so the palette stays ours): breaks up flat bands."""
    mt = T.toon(name, C(col), **kw)
    nt = mt.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(vendor(img_rel), check_existing=True)
    tx.projection = 'BOX'
    tx.projection_blend = 0.2
    nt.links.new(mp.outputs[0], tx.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(tx.outputs["Color"], bw.inputs[0])
    # detail factor around 1.0
    k = nt.nodes.new("ShaderNodeMapRange")
    k.inputs["From Min"].default_value = 0.0
    k.inputs["From Max"].default_value = 1.0
    k.inputs["To Min"].default_value = 1.0 - mix
    k.inputs["To Max"].default_value = 1.0 + mix
    nt.links.new(bw.outputs[0], k.inputs["Value"])
    for node in ("SH", "TOON"):
        sock = nt.nodes[node].inputs["Color"]
        base = list(sock.default_value)[:3]
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.name = node + "_BASE"
        rgb.outputs[0].default_value = (*base, 1)
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type = 'RGBA'
        mul.blend_type = 'MULTIPLY'
        ins = {i.identifier: i for i in mul.inputs}
        ins["Factor_Float"].default_value = 1.0
        nt.links.new(rgb.outputs[0], ins["A_Color"])
        cm = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(k.outputs[0], cm.inputs[i])
        nt.links.new(cm.outputs[0], ins["B_Color"])
        out = [o for o in mul.outputs if o.identifier == "Result_Color"][0]
        nt.links.new(out, sock)
    mt["textured"] = True
    return mt


def refresh_textured():
    """After T.lights() changed the shadow tint, copy the new constants into the
    RGB nodes that feed the textured toon materials."""
    for mt in bpy.data.materials:
        if mt.get("textured"):
            T._update(mt)
            nt = mt.node_tree
            for node in ("SH", "TOON"):
                link = nt.nodes[node].inputs["Color"].links
                # _update wrote default_value on the (linked) socket; mirror it into the RGB node
                nt.nodes[node + "_BASE"].outputs[0].default_value = nt.nodes[node].inputs["Color"].default_value[:]


def window_mat(name, glass, lit_cols=("fff1c8", "9ff6ff"), lit_frac=0.3, win=(2.2, 3.4), strength=2.2, bias=0.0, rim=0.6):
    """Facade material: toon glass/wall + a procedural grid of windows, a random
    share of them lit (emission). Grid in object X (along the facade) and Z."""
    mt = T.toon(name, C(glass), gloss=0.4, rim=rim)
    nt = mt.node_tree
    out = nt.nodes["Material Output"] if "Material Output" in nt.nodes else [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    surf = out.inputs["Surface"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")  # world position: windows keep their real size on any block
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    gx = nt.nodes.new("ShaderNodeMath")
    gx.operation = 'ADD'
    nt.links.new(sep.outputs["X"], gx.inputs[0])
    nt.links.new(sep.outputs["Y"], gx.inputs[1])
    com = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(gx.outputs[0], com.inputs["X"])
    nt.links.new(sep.outputs["Z"], com.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = win[0]
    br.inputs["Row Height"].default_value = win[1]
    br.inputs["Mortar Size"].default_value = 0.32
    br.inputs["Color1"].default_value = (0, 0, 0, 1)
    br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Bias"].default_value = bias
    nt.links.new(com.outputs[0], br.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(br.outputs["Color"], bw.inputs[0])
    lit = nt.nodes.new("ShaderNodeMath")
    lit.operation = 'GREATER_THAN'
    lit.inputs[1].default_value = 1.0 - lit_frac
    nt.links.new(bw.outputs[0], lit.inputs[0])
    frame = nt.nodes.new("ShaderNodeMath")  # mortar -> 0 (window frames stay dark)
    frame.operation = 'LESS_THAN'
    frame.inputs[1].default_value = 0.5
    nt.links.new(br.outputs["Fac"], frame.inputs[0])
    mk0 = nt.nodes.new("ShaderNodeMath")
    mk0.operation = 'MULTIPLY'
    nt.links.new(lit.outputs[0], mk0.inputs[0])
    nt.links.new(frame.outputs[0], mk0.inputs[1])
    # windows only on walls: vertical faces (|normal.z| < 0.5), roofs stay plain
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sn.inputs[0])
    az = nt.nodes.new("ShaderNodeMath")
    az.operation = 'ABSOLUTE'
    nt.links.new(sn.outputs["Z"], az.inputs[0])
    wall = nt.nodes.new("ShaderNodeMath")
    wall.operation = 'LESS_THAN'
    wall.inputs[1].default_value = 0.5
    nt.links.new(az.outputs[0], wall.inputs[0])
    mk = nt.nodes.new("ShaderNodeMath")
    mk.operation = 'MULTIPLY'
    nt.links.new(mk0.outputs[0], mk.inputs[0])
    nt.links.new(wall.outputs[0], mk.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.05
    nt.links.new(com.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].color = (*T.lin(C(lit_cols[0])), 1)
    cr.color_ramp.elements[1].position = 0.55
    cr.color_ramp.elements[1].color = (*T.lin(C(lit_cols[1])), 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "WINDOWS"
    em.inputs["Strength"].default_value = strength
    nt.links.new(cr.outputs[0], em.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mk.outputs[0], mx.inputs[0])
    nt.links.new(surf, mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return mt


def emit_mat(name, col, strength=3.0):
    mt = bpy.data.materials.new(name)
    try:
        mt.use_nodes = True
    except Exception:
        pass
    nt = mt.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.name = "EM"
    e.inputs["Color"].default_value = (*T.lin(C(col)), 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return mt


def water_mat(name="bay", deep="070a1c", gloss=0.85, ripple=60.0):
    """Night water: dark body + sharp glossy reflection broken into long
    horizontal ripples, so every light smears into a vertical streak."""
    mt = bpy.data.materials.new(name)
    try:
        mt.use_nodes = True
    except Exception:
        pass
    nt = mt.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    body = nt.nodes.new("ShaderNodeEmission")
    body.inputs["Color"].default_value = (*T.lin(C(deep)), 1)
    body.inputs["Strength"].default_value = 1.0
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.06
    gl.inputs["Color"].default_value = (gloss, gloss, gloss, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'Y'
    wv.inputs["Scale"].default_value = ripple
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], gl.inputs["Normal"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    nt.links.new(bp.outputs[0], lw.inputs["Normal"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mx.inputs[0])
    nt.links.new(body.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    ad = nt.nodes.new("ShaderNodeAddShader")  # keep a floor of reflection even straight down
    g2 = nt.nodes.new("ShaderNodeBsdfGlossy")
    g2.inputs["Roughness"].default_value = 0.06
    g2.inputs["Color"].default_value = (0.35, 0.35, 0.35, 1)
    nt.links.new(bp.outputs[0], g2.inputs["Normal"])
    nt.links.new(mx.outputs[0], ad.inputs[0])
    nt.links.new(g2.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], o.inputs["Surface"])
    return mt


# ------------------------------------------------------------------ lighting
def night_light(hdri_strength=0.35, moon=0.9):
    """HDRI fill (never seen: film is transparent, skies are painted) + a cool
    moon from behind the scene as the rim/key, + toon palette for night."""
    sc = bpy.context.scene
    T.lights("neon_night")
    T.SCENE["shadow_tint"] = (0.16, 0.17, 0.32)
    T.SCENE["rim_col"] = (0.45, 0.85, 1.0)
    for mt in T._MATS:
        T._update(mt)
    refresh_textured()
    for o in [o for o in sc.objects if o.type == 'LIGHT' and o.name == "key"]:
        o.data.energy = moon
        o.data.color = T.lin((0.72, 0.8, 1.0))
        o.rotation_euler = Vector((0.15, 0.9, 0.55)).to_track_quat('Z', 'Y').to_euler()  # from behind (+Y), high
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(vendor("shanghai_bund/shanghai_bund_1k.hdr"), check_existing=True)
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = hdri_strength
    # what reflections (and the camera) see: the painted night sky colour, not the photo
    sky = nt.nodes.new("ShaderNodeBackground")
    sky.inputs["Color"].default_value = (*T.lin((0.06, 0.07, 0.2)), 1)
    sky.inputs["Strength"].default_value = 1.0
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = 'MAXIMUM'
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mx.outputs[0], ms.inputs[0])
    nt.links.new(bg.outputs[0], ms.inputs[1])
    nt.links.new(sky.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    sc.cycles.use_denoising = True
    sc.cycles.glossy_bounces = 1
    sc.cycles.max_bounces = 3


def sodium(loc, power=7000.0, name="sodium", cone=78):
    """Sodium lamp: a downward spot, so each lamp throws its own pool."""
    ld = bpy.data.lights.new(name, 'SPOT')
    ld.energy = power
    ld.color = T.lin((1.0, 0.6, 0.26))
    ld.shadow_soft_size = 0.15
    ld.spot_size = D(cone)
    ld.spot_blend = 0.25
    lo = bpy.data.objects.new(name, ld)
    T.link(lo)
    lo.location = loc
    lo.rotation_euler = (0, 0, 0)  # spots point down -Z by default
    return lo


# ------------------------------------------------------------------ street furniture (real scale)
def cobra_lamp(name, x, y, h=9.0, arm=2.4, toward=-1, lit=True):
    """Highway sodium lamp: tapered pole on a flange, curved arm out over the
    road, cobra head with a glowing lens and a point light under it."""
    g = m("lamp_pole", "3a3e48", gloss=0.35)
    P = [K.lathe(name + "_base", [(0.0, 0.0), (0.2, 0.0), (0.2, 0.06), (0.13, 0.12), (0.12, 0.5), (0.0, 0.5)], (x, y, 0), g, segs=16, axis='Z'),
         K.tube(name + "_pole", [(x, y, 0.4), (x, y, h * 0.6), (x, y, h - 0.4), (x, y + toward * 0.5, h + 0.1), (x, y + toward * arm, h + 0.05)],
                [0.11, 0.09, 0.075, 0.06, 0.055], g, res=10)]
    hy = y + toward * (arm + 0.35)
    head = K.loft(name + "_head", [(hy - toward * 0.45, h - 0.05, h + 0.12, 0.12), (hy, h - 0.14, h + 0.16, 0.2), (hy + toward * 0.45, h - 0.06, h + 0.1, 0.13)],
                  g, e=2.4, steps=2)
    # loft runs along Y; rotate the stations' meaning: we want it along Y anyway (arm points in Y)
    P.append(head)
    for o in P[-1:]:
        o.location.x = x
    lens = K.loft(name + "_lens", [(hy - toward * 0.36, h - 0.16, h - 0.08, 0.15), (hy + toward * 0.36, h - 0.15, h - 0.09, 0.11)],
                  emit_mat("sodium_lens", "ffc27a", 6.0) if lit else m("lens_off", "6a6050"), e=2.2, steps=1)
    lens.location.x = x
    lens["no_outline"] = True
    P.append(lens)
    if lit:
        P.append(sodium((x, hy, h - 0.35), name=name + "_L"))
    return P


def palm_tree(name, x, y, h=12.0, lean=0.0, seed=0):
    """Real-scale palm (trunk 10-15 m): the props palm scaled, its own lean."""
    from . import props as Pr
    k = 1.7  # the prop palm's crown is sized for a 6-7 m tree: build small, scale up
    r = Pr.palm(h=h / k, lean=lean, seed=seed)
    r.name = name
    r.scale = (k, k, k)
    r.location = (x, y, 0)
    r.rotation_euler = (0, 0, random.Random(seed).uniform(0, 6.28))
    return r


def sea_wall(name, x0, x1, y, h=0.9, t=0.45):
    conc = textured_toon("seawall", "b9b4c8", "brushed_concrete/brushed_concrete_diff_1k.jpg", scale=(0.5, 0.5), mix=0.35)
    P = [T.prim("cube", name, conc, loc=((x0 + x1) / 2, y, h / 2), scale=((x1 - x0) / 2, t / 2, h / 2)),
         T.prim("cube", name + "_cap", conc, loc=((x0 + x1) / 2, y - 0.04, h + 0.05), scale=((x1 - x0) / 2, t / 2 + 0.08, 0.05))]
    rail = m("rail", "8a90a0", gloss=0.6)
    P.append(K.tube(name + "_rail", [(x0, y, h + 1.05), (x1, y, h + 1.05)], 0.035, rail, res=2))
    P.append(K.tube(name + "_rail2", [(x0, y, h + 0.6), (x1, y, h + 0.6)], 0.02, rail, res=2))
    posts = [((x, y, h + 0.55), 0.035, 0.5, 'Z') for x in [x0 + 0.5 + k * 2.0 for k in range(int((x1 - x0) / 2.0))]]
    P.append(K.cyls(name + "_posts", posts, rail, verts=8))
    for k in range(int((x1 - x0) / 6.0)):  # expansion joints
        j = T.prim("cube", f"{name}_j{k}", m("joint", "403c4a"), loc=(x0 + 6.0 * (k + 1), y - t / 2 - 0.005, h / 2), scale=(0.012, 0.005, h / 2))
        j["no_outline"] = True
        P.append(j)
    return P


# ------------------------------------------------------------------ city across the bay
TOWER_GLASS = ["1d2a44", "22304a", "2a2440", "1a2a3a"]
DECO_PASTEL = ["f3c9d6", "f6e3c4", "cfe6e2", "e9d4f0", "f4d9b0"]
BANDS = ["ff4fa0", "5ff4ff", "ffd45a", "b07aff"]


def skyline(P, y0=1100.0, depth=260.0, seed=3, bands_on=True):
    """Slim glass towers and low pastel art-deco blocks across the bay, periodic
    over [0, P). Rooftop light bands use materials named roofband_* (pulse them
    by their emission strength, or render with bands_on False for the base)."""
    rnd = random.Random(seed)
    objs = []
    x = 0.0
    i = 0
    while x < P:
        tower = rnd.random() < 0.62
        if tower:
            slim = rnd.random() < 0.5
            w, d = (rnd.uniform(16, 26), rnd.uniform(16, 24)) if slim else (rnd.uniform(26, 40), rnd.uniform(22, 32))
            h = rnd.choice([rnd.uniform(50, 90), rnd.uniform(90, 150), rnd.uniform(70, 115)])
        else:
            w, d, h = rnd.uniform(30, 60), rnd.uniform(22, 36), rnd.uniform(14, 34)
        y = y0 + rnd.uniform(0, depth) + (0 if tower else -rnd.uniform(60, 160))
        for dx in (0.0, -P, P):  # wrap copies so the strip tiles
            cx = x + w / 2 + dx
            if cx + w / 2 < -0.1 * P or cx - w / 2 > 1.1 * P:
                continue
            if tower:
                mt = window_mat(f"glass{i % 4}", TOWER_GLASS[i % 4], lit_cols=(("fff1c8", "9ff6ff"), ("ffd9a0", "fff1c8"), ("9ff6ff", "c8e8ff"), ("ffe2a8", "ffb46a"))[i % 4],
                                lit_frac=(0.16, 0.24, 0.12, 0.2)[i % 4], win=(2.4, 3.6), strength=(2.0, 2.6, 1.6, 2.2)[i % 4])
                b = T.prim("cube", f"tower{i}_{dx:.0f}", mt, loc=(cx, y, h / 2), scale=(w / 2, d / 2, h / 2))
                objs.append(b)
                # setback crown + mast on some
                if i % 3 == 0:
                    objs.append(T.prim("cube", f"crown{i}_{dx:.0f}", mt, loc=(cx, y, h + 6), scale=(w * 0.32, d * 0.32, 6)))
                    objs.append(K.tube(f"mast{i}_{dx:.0f}", [(cx, y, h + 12), (cx, y, h + 30)], 0.6, m("mast", "2a2a36"), res=2))
                top = h + (12 if i % 3 == 0 else 0)
            else:
                col = DECO_PASTEL[i % len(DECO_PASTEL)]
                mt = window_mat(f"deco{i % 5}", col, lit_cols=("ffe2a8", "fff1c8"), lit_frac=0.35, win=(3.0, 3.4))
                b = T.prim("cube", f"deco{i}_{dx:.0f}", mt, loc=(cx, y, h / 2), scale=(w / 2, d / 2, h / 2))
                objs.append(b)
                # eyebrow ledges + stepped parapet (deco)
                led = m(f"ledge{i % 5}", col)
                for k in range(int(h / 6.8)):
                    objs.append(T.prim("cube", f"ledge{i}_{k}_{dx:.0f}", led, loc=(cx, y - d / 2 - 0.6, 3.4 + k * 6.8), scale=(w / 2 + 0.4, 0.6, 0.25)))
                objs.append(T.prim("cube", f"step{i}_{dx:.0f}", led, loc=(cx, y, h + 3), scale=(w * 0.22, d * 0.3, 3)))
                top = h
            # rooftop light band
            bc = BANDS[i % len(BANDS)]
            bm = emit_mat(f"roofband_{i}", bc, 5.0 if bands_on else 0.0)
            bw = (w if tower else w * 0.44) / 2 + 0.3
            objs.append(T.prim("cube", f"band{i}_{dx:.0f}", bm, loc=(cx, y, top - 1.2), scale=(bw, (d if tower else d * 0.6) / 2 + 0.3, 0.8)))
            # neon edge on some deco blocks
            if not tower and i % 2 == 0:
                objs.append(T.prim("cube", f"neon{i}_{dx:.0f}", emit_mat(f"neon_{i}", BANDS[(i + 1) % 4], 4.0), loc=(cx, y - d / 2 - 0.2, h * 0.55),
                                   scale=(w / 2, 0.2, 0.3)))
        x += w * (0.55 if tower else 0.9) + rnd.uniform(0, 10)  # overlap in depth: towers stand behind and between the low blocks
        i += 1
    for o in objs:
        o["no_outline"] = True  # no ink in the far distance
    return objs


def bay(x0, x1, y0, y1):
    return T.prim("plane", "bay", water_mat(), loc=((x0 + x1) / 2, (y0 + y1) / 2, 0.0), scale=((x1 - x0) / 2, (y1 - y0) / 2, 1))


# ------------------------------------------------------------------ the S06 ocean road
ROAD = dict(lane=3.5, sidewalk=3.0, promenade=2.6, wall_y=10.5)


def ocean_road(P=96.0, palm_every=12.0, lamp_every=24.0, seed=11):
    """Mid + road layers of the S06 ocean road, periodic over [0, P).
    Returns dict(road=[...], mid=[...], lights=[...])."""
    rnd = random.Random(seed)
    road_w = 2 * ROAD["lane"]
    asph = textured_toon("asphalt", "3a3a4a", "asphalt_02/asphalt_02_diff_1k.jpg", scale=(0.25, 0.25), mix=0.45)
    walk = textured_toon("sidewalk", "8c889a", "brushed_concrete/brushed_concrete_diff_1k.jpg", scale=(0.4, 0.4), mix=0.3)
    L = dict(road=[], mid=[], lights=[])
    x0, x1 = -0.1 * P, 1.1 * P
    L["road"].append(T.prim("cube", "road", asph, loc=(P / 2, road_w / 2, -0.05), scale=((x1 - x0) / 2, road_w / 2, 0.05)))
    L["road"].append(T.prim("cube", "sidewalk_near", walk, loc=(P / 2, -ROAD["sidewalk"] / 2, 0.075), scale=((x1 - x0) / 2, ROAD["sidewalk"] / 2, 0.075)))
    L["road"].append(T.prim("cube", "verge_near", m("verge", "23202e", rim=0.0), loc=(P / 2, -ROAD["sidewalk"] - 6, 0.06), scale=((x1 - x0) / 2, 6, 0.06)))
    paint_w = m("line_white", "e8e4d8", rim=0.0)
    paint_y = m("line_yellow", "e8b84a", rim=0.0)
    for yy in (0.25, road_w - 0.25):  # edge lines
        L["road"].append(T.prim("cube", f"edge{yy}", paint_w, loc=(P / 2, yy, 0.004), scale=((x1 - x0) / 2, 0.08, 0.004)))
    for yy in (road_w / 2 - 0.12, road_w / 2 + 0.12):  # double yellow centre line
        L["road"].append(T.prim("cube", f"centre{yy}", paint_y, loc=(P / 2, yy, 0.004), scale=((x1 - x0) / 2, 0.06, 0.004)))
    for o in L["road"]:
        o["ow"] = 0.6
    # far kerb + promenade + sea wall
    py0 = road_w
    L["mid"].append(T.prim("cube", "kerb", walk, loc=(P / 2, py0 + ROAD["promenade"] / 2, 0.075), scale=((x1 - x0) / 2, ROAD["promenade"] / 2, 0.075)))
    L["mid"] += sea_wall("seawall", x0, x1, py0 + ROAD["promenade"] + 0.25)
    # palms and lamps, periodic, with wrap copies
    for k in range(int(P / palm_every)):
        x = palm_every * (k + 0.5)
        for dx in (0.0, -P, P):
            if -0.1 * P <= x + dx <= 1.1 * P:
                L["mid"].append(palm_tree(f"palm{k}_{dx:.0f}", x + dx, py0 + 1.5, h=rnd.uniform(11.0, 14.0), lean=rnd.uniform(-5, 7), seed=k))
    for k in range(int(P / lamp_every)):
        x = lamp_every * (k + 1)
        for dx in (0.0, -P, P):
            if -0.1 * P <= x + dx <= 1.1 * P:
                parts = cobra_lamp(f"lamp{k}_{dx:.0f}", x + dx, py0 + 0.55, toward=-1)
                L["mid"] += [p for p in parts if p.type != 'LIGHT']
                L["lights"] += [p for p in parts if p.type == 'LIGHT']
    return L


# ------------------------------------------------------------------ cameras for side-on strips
def ortho_strip(P, px_w, px_h, pitch, cx, cy, cz):
    """Orthographic side-on camera that covers exactly one period P in X."""
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = px_w, px_h
    cd = bpy.data.cameras.new("strip")
    cd.type = 'ORTHO'
    cd.ortho_scale = P
    cd.clip_end = 5000
    c = bpy.data.objects.new("strip", cd)
    T.link(c)
    c.location = (cx, cy, cz)
    c.rotation_euler = (D(90 - pitch), 0, 0)
    sc.camera = c
    return c


# ------------------------------------------------------------------ boulevard (S04/S28/S30/S33/S46)
NEON = ["ff3c6a", "3cf0d8", "ffd45a", "ff5fd0", "7a7aff", "ff9a3c"]


def deco_block(name, x0, x1, y, h, col, rnd, neon=True):
    """3-4 storey Miami art-deco hotel front: pastel box, lit windows, eyebrow
    ledges, rounded corner tower, shopfront glow, a vertical neon fin and an
    abstract glyph sign (rings / chevrons, never letters)."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    d = 14.0
    mt = window_mat(f"deco_{name}", col, lit_cols=("ffe2a8", "fff1c8"), lit_frac=rnd.uniform(0.35, 0.55), win=(1.6, 3.3), strength=1.3, rim=0.15)
    P = [T.prim("cube", name, mt, loc=(cx, y + d / 2, h / 2), scale=(w / 2, d / 2, h / 2))]
    led = m(f"ledge_{col}", col, rim=0.15)
    for k in range(1, int(h / 3.3)):
        P.append(T.prim("cube", f"{name}_ledge{k}", led, loc=(cx, y - 0.35, k * 3.3 + 0.9), scale=(w / 2 + 0.25, 0.35, 0.12)))
    # stepped parapet + corner drum
    P.append(T.prim("cube", f"{name}_par", led, loc=(cx, y + 0.6, h + 1.0), scale=(w * 0.18, 0.6, 1.0)))
    P.append(K.lathe(f"{name}_drum", [(0.0, 0.0), (2.2, 0.0), (2.2, h + 2.5), (1.6, h + 3.2), (0.0, h + 3.2)], (x0 + 2.2, y + 2.2, 0), m(f"drum_{col}", col), segs=24, axis='Z'))
    # shopfront glow + dark frame
    sh = emit_mat(f"shop_{name}", rnd.choice(["ffcf8a", "9ff6ff", "ff9ac8", "fff1c8"]), 0.55)
    P.append(T.prim("cube", f"{name}_shop", sh, loc=(cx, y - 0.05, 1.6), scale=(w / 2 - 1.0, 0.05, 1.3)))
    P.append(T.prim("cube", f"{name}_awn", m(f"awn{rnd.randint(0, 2)}", rnd.choice(["c23a5a", "2a8a8a", "d08a2a"])), loc=(cx, y - 0.9, 3.15),
                    scale=(w / 2 - 0.6, 0.9, 0.08), rot=(D(-14), 0, 0)))
    if neon:
        c = rnd.choice(NEON)
        nm = emit_mat(f"neon_{name}", c, 5.0)
        fx = x0 + w * rnd.uniform(0.55, 0.8)
        P.append(T.prim("cube", f"{name}_fin", m("fin_dark", "1a1a24"), loc=(fx, y - 0.6, h * 0.55), scale=(0.25, 0.6, h * 0.35)))
        P.append(T.prim("cube", f"{name}_finneon", nm, loc=(fx, y - 1.22, h * 0.55), scale=(0.08, 0.03, h * 0.33)))
        for k in range(3):  # glyphs on the fin: rings and crosses
            z = h * 0.3 + k * h * 0.17
            if (k + rnd.randint(0, 1)) % 2:
                P.append(K.lathe(f"{name}_ring{k}", K.rounded_rect_prof(0.32, 0.42, -0.04, 0.04, 0.4), (fx, y - 1.25, z), nm, segs=20, axis='Y'))
            else:
                P.append(T.prim("cube", f"{name}_cr{k}a", nm, loc=(fx, y - 1.25, z), scale=(0.38, 0.03, 0.05)))
                P.append(T.prim("cube", f"{name}_cr{k}b", nm, loc=(fx, y - 1.25, z), scale=(0.05, 0.03, 0.38)))
        # a neon band under the parapet
        P.append(T.prim("cube", f"{name}_band", emit_mat(f"band_{name}", rnd.choice(NEON), 4.0), loc=(cx, y - 0.06, h - 0.5), scale=(w / 2 - 0.5, 0.04, 0.1)))
    return P


def boulevard(P=96.0, seed=21):
    """Wide neon boulevard at night, side-on: near sidewalk | 2 lanes | palm
    median with double-arm lamps | 2 lanes | far sidewalk | art-deco blocks."""
    rnd = random.Random(seed)
    asph = textured_toon("asphalt", "3a3a4a", "asphalt_02/asphalt_02_diff_1k.jpg", scale=(0.25, 0.25), mix=0.45)
    walk = textured_toon("sidewalk", "8c889a", "brushed_concrete/brushed_concrete_diff_1k.jpg", scale=(0.4, 0.4), mix=0.3)
    L = dict(road=[], mid=[], lights=[])
    x0, x1 = -0.1 * P, 1.1 * P
    lane = ROAD["lane"]
    med0, med1 = 2 * lane, 2 * lane + 2.4
    far0 = med1 + 2 * lane
    L["road"].append(T.prim("cube", "road", asph, loc=(P / 2, far0 / 2, -0.05), scale=((x1 - x0) / 2, far0 / 2, 0.05)))
    L["road"].append(T.prim("cube", "sidewalk_near", walk, loc=(P / 2, -1.5, 0.075), scale=((x1 - x0) / 2, 1.5, 0.075)))
    L["road"].append(T.prim("cube", "verge_near", m("verge", "23202e", rim=0.0), loc=(P / 2, -9, 0.06), scale=((x1 - x0) / 2, 6, 0.06)))
    pw, py = m("line_white", "e8e4d8", rim=0.0), m("line_yellow", "e8b84a", rim=0.0)
    for yy in (0.25, med0 - 0.2, med1 + 0.2, far0 - 0.25):
        L["road"].append(T.prim("cube", f"edge{yy}", pw if yy in (0.25, far0 - 0.25) else py, loc=(P / 2, yy, 0.004), scale=((x1 - x0) / 2, 0.08, 0.004)))
    for yy in (lane, med1 + lane):  # dashed lane dividers
        for k in range(int(P / 12) + 2):
            L["road"].append(T.prim("cube", f"dash{yy}_{k}", pw, loc=(k * 12.0 - 6, yy, 0.004), scale=(1.5, 0.07, 0.004)))
    L["road"].append(T.prim("cube", "median", m("median", "4a5a4a", rim=0.0), loc=(P / 2, (med0 + med1) / 2, 0.1), scale=((x1 - x0) / 2, 1.2, 0.1)))
    for o in L["road"]:
        o["ow"] = 0.6
    for k in range(int(P / 12)):
        x = 12.0 * (k + 0.5)
        for dx in (0.0, -P, P):
            if x0 <= x + dx <= x1:
                L["road"].append(palm_tree(f"mpalm{k}_{dx:.0f}", x + dx, (med0 + med1) / 2, h=rnd.uniform(10, 12.5), lean=rnd.uniform(-4, 4), seed=40 + k))
    for k in range(int(P / 24)):
        x = 24.0 * (k + 1)
        for dx in (0.0, -P, P):
            if x0 <= x + dx <= x1:
                for tw in (-1, 1):
                    parts = cobra_lamp(f"blamp{k}_{dx:.0f}_{tw}", x + dx, (med0 + med1) / 2, toward=tw, arm=2.8)
                    L["road"] += [p for p in parts if p.type != 'LIGHT' and not (tw > 0 and p.name.endswith(("_base", "_pole")))]
                    L["lights"] += [p for p in parts if p.type == 'LIGHT']
    L["mid"].append(T.prim("cube", "sidewalk_far", walk, loc=(P / 2, far0 + 2.0, 0.075), scale=((x1 - x0) / 2, 2.0, 0.075)))
    x = 0.0
    k = 0
    blocks = []
    while x < P:
        w = rnd.uniform(14, 26)
        blocks.append((x, x + w, rnd.uniform(10.5, 14.0), DECO_PASTEL[k % len(DECO_PASTEL)]))
        x += w + rnd.uniform(0.0, 2.5)
        k += 1
    scale = P / x  # stretch the row so it closes exactly on the period (tiles)
    for k, (a, b, h, col) in enumerate(blocks):
        for dx in (0.0, -P, P):
            aa, bb = a * scale + dx, b * scale + dx - 0.6
            if bb < x0 or aa > x1:
                continue
            L["mid"] += deco_block(f"deco{k}_{dx:.0f}", aa, bb, far0 + 4.2, h, col, random.Random(seed * 100 + k))
    return L
