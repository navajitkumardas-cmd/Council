"""LAST LIGHT props built by the Director (round 15), for the environments session to adopt.

Same conventions as assets/lib3d/props.py on claude/environments: each builder returns a
root empty, faces -Y, sits on z=0 unless noted, uses the toon materials, no brands, logos
or readable text. Sizes are real-world metres.

Run with the environments branch's lib3d on the path:
  ASSETS=/path/to/music-video/assets python3 props_sheet.py OUT_DIR
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

from lib3d import toon as T
from lib3d import mech as K

D = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
_M = {}


def m(key, col, **kw):
    if key not in _M:
        _M[key] = T.toon(key, K.C(col) if isinstance(col, str) else col, **kw)
    return _M[key]


def _root(name, parts):
    r = T.empty(name)
    for p in parts:
        if p is not None and p.parent is None:
            p.parent = r
    return r


def toon_tex(name, path, shade=0.40, gloss=0.0, rim=0.5):
    """Toon material whose colour comes from an image (UV). Shadow = image x shade x the
    scene's shadow tint, lit = the rest, so it follows the same cel lighting as T.toon."""
    mt = T.toon(name, (1, 1, 1), rim=rim, gloss=gloss)
    nt = mt.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    tint = T.lin(T.SCENE["shadow_tint"])
    sh = nt.nodes.new("ShaderNodeMix"); sh.data_type = "RGBA"; sh.blend_type = "MULTIPLY"
    sh.inputs[0].default_value = 1.0
    sh.inputs[7].default_value = (tint[0] * shade, tint[1] * shade, tint[2] * shade, 1)
    lit = nt.nodes.new("ShaderNodeMix"); lit.data_type = "RGBA"; lit.blend_type = "MULTIPLY"
    lit.inputs[0].default_value = 1.0
    lit.inputs[7].default_value = (1 - shade * tint[0], 1 - shade * tint[1], 1 - shade * tint[2], 1)
    nt.links.new(tex.outputs["Color"], sh.inputs[6])
    nt.links.new(tex.outputs["Color"], lit.inputs[6])
    nt.links.new(sh.outputs[2], nt.nodes["SH"].inputs["Color"])
    nt.links.new(lit.outputs[2], nt.nodes["TOON"].inputs["Color"])
    return mt


def _smooth_boundary(me, iters=6):
    """Relax the open edge of a height-field mesh along the outline (x, z only), so the
    grid's staircase becomes a clean curve."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bnd = [v for v in bm.verts if v.is_boundary]
    for _ in range(iters):
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                ax = (nb[0].co.x + nb[1].co.x) / 2; az = (nb[0].co.z + nb[1].co.z) / 2
                new[v] = (0.5 * v.co.x + 0.5 * ax, 0.5 * v.co.z + 0.5 * az)
        for v, (x, z) in new.items():
            v.co.x, v.co.z = x, z
    bm.to_mesh(me)
    bm.free()


def heightfield(name, height, alpha, size, relief, thick, mat):
    """Mesh from a height map: top surface displaced by `height` (0..1) x relief, cut to
    `alpha`, with a solidify for the plate's thickness. size = (w, h) in metres."""
    hgt = np.asarray(height, np.float32)
    al = np.asarray(alpha, np.float32) > 0.5
    ny, nx = hgt.shape
    w, h = size
    idx = -np.ones((ny, nx), np.int64)
    verts, uvs = [], []
    for j in range(ny):
        for i in range(nx):
            if al[j, i] or (j + 1 < ny and al[j + 1, i]) or (i + 1 < nx and al[j, i + 1]):
                idx[j, i] = len(verts)
                verts.append(((i / (nx - 1) - 0.5) * w, 0.0, (0.5 - j / (ny - 1)) * h))
                uvs.append((i / (nx - 1), 1 - j / (ny - 1)))
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if al[j, i] and al[j + 1, i] and al[j, i + 1] and al[j + 1, i + 1]:
                a, b, c, d = idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i]
                faces.append((int(a), int(d), int(c), int(b)))
    used = sorted({v for f in faces for v in f})
    remap = {v: k for k, v in enumerate(used)}
    vv = []
    for v in used:
        x, _, z = verts[v]
        i = int(round((x / w + 0.5) * (nx - 1)))
        j = int(round((0.5 - z / h) * (ny - 1)))
        vv.append((x, -hgt[j, i] * relief, z))       # relief toward -Y (the front)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vv, [], [tuple(remap[v] for v in f) for f in faces])
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = uvs[used[me.loops[li].vertex_index]]
    for p in me.polygons:
        p.use_smooth = True
    _smooth_boundary(me, iters=6)
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    so = o.modifiers.new("plate", "SOLIDIFY")
    so.thickness = thick
    so.offset = 1.0                                   # grow backwards (+Y)
    so.use_even_offset = True
    return o


# ------------------------------------------------------------------ the key charm
CHARM_PX = 768            # texture / height-map resolution over the charm's bounding box
CHARM_W, CHARM_H = 0.030, 0.036     # 30 mm wide, 36 mm tall including the ring tab


def _charm_maps(state, seed=4):
    """Colour, height and alpha maps of the enamel charm (K18 emblem: gold half-sun with
    rays over three wave bands, on cream enamel, in a gold rim). state 0 pristine,
    2 burned but saved, 3 half gone."""
    from PIL import Image, ImageDraw, ImageFilter
    S = 3                                     # supersample
    W, H = CHARM_PX, int(CHARM_PX * CHARM_H / CHARM_W)
    w, h = W * S, H * S
    mm = w / (CHARM_W * 1000)                 # pixels per millimetre
    plate = Image.new("L", (w, h), 0)
    pd = ImageDraw.Draw(plate)
    top = 6.0 * mm                            # tab height above the square
    sq = [0.4 * mm, top, w - 0.4 * mm, top + 29.2 * mm]
    pd.rounded_rectangle(sq, radius=5.5 * mm, fill=255)
    cx = w / 2
    pd.ellipse([cx - 3.6 * mm, 0.6 * mm, cx + 3.6 * mm, 7.8 * mm], fill=255)          # ring tab
    pd.rectangle([cx - 2.4 * mm, 3.5 * mm, cx + 2.4 * mm, top + 2 * mm], fill=255)
    pd.ellipse([cx - 1.5 * mm, 2.7 * mm, cx + 1.5 * mm, 5.7 * mm], fill=0)             # the hole
    rim = Image.new("L", (w, h), 0)
    rd = ImageDraw.Draw(rim)
    rd.rounded_rectangle(sq, radius=5.5 * mm, fill=255)
    rd.rounded_rectangle([sq[0] + 1.5 * mm, sq[1] + 1.5 * mm, sq[2] - 1.5 * mm, sq[3] - 1.5 * mm], radius=4.2 * mm, fill=0)
    emb = Image.new("L", (w, h), 0)
    ed = ImageDraw.Draw(emb)
    sy = top + 15.0 * mm                       # horizon
    R = 6.2 * mm
    ed.pieslice([cx - R, sy - R, cx + R, sy + R], 180, 360, fill=255)                 # half sun
    for k in range(9):                                                                # rays
        a = math.radians(180 + 18 + k * 18)
        r0, r1 = R + 1.3 * mm, R + 4.6 * mm - (1.1 * mm if k % 2 else 0)
        ed.line([(cx + r0 * math.cos(a), sy + r0 * math.sin(a)), (cx + r1 * math.cos(a), sy + r1 * math.sin(a))],
                fill=255, width=max(1, int(0.72 * mm)))
    for b in range(3):                                                                # waves
        yb = sy + (2.2 + 2.7 * b) * mm
        pts = [(sq[0] + 4.0 * mm + t * (sq[2] - sq[0] - 8.0 * mm),
                yb + 0.9 * mm * math.sin(t * math.pi * 2.6 + b * 0.9)) for t in np.linspace(0, 1, 80)]
        ed.line(pts, fill=255, width=int(0.95 * mm), joint="curve")
    rng = np.random.default_rng(seed)
    pl = np.asarray(plate, np.float32) / 255
    ri = np.asarray(rim, np.float32) / 255
    em = np.asarray(emb, np.float32) / 255
    gold_m = np.maximum(ri, em)
    tab = np.zeros_like(pl); tab[: int(top + 0.8 * mm), :] = 1; tab *= pl
    gold_m = np.maximum(gold_m, tab)
    # height: enamel sits low, gold stands proud and is domed by blurring
    hgt = 0.35 * pl + 0.65 * np.asarray(Image.fromarray((gold_m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.22 * mm)), np.float32) / 255 * pl
    import cv2
    inner = (pl > 0.99).astype(np.float32)          # carry the full height out to the edge: a clean wall, no ripple
    hgt = np.where(inner > 0, hgt, cv2.dilate(hgt * inner, np.ones((int(mm * 0.8) | 1, int(mm * 0.8) | 1), np.uint8)))
    gold = np.array([0.86, 0.66, 0.24]); enamel = np.array([0.94, 0.88, 0.73])
    fine = rng.normal(0, 1, (h // 8, w // 8)).astype(np.float32)
    import cv2
    fine = cv2.resize(cv2.GaussianBlur(fine, (0, 0), 1.5), (w, h), interpolation=cv2.INTER_CUBIC)
    col = enamel * (1 - gold_m[..., None]) + gold * gold_m[..., None]
    col *= (1 + 0.03 * fine)[..., None]
    # cheap gift-shop wear: gold rubbed brighter on raised edges
    col += (gold_m * 0.08)[..., None] * np.array([1, 0.9, 0.6])
    alpha = pl.copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if state >= 2:
        # the crash fire caught the lower-right side: blistered, blackened enamel
        dist = np.hypot((xx - (w * 0.95)) / w, (yy - (h * 0.98)) / h)
        n2 = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 24, w // 24)).astype(np.float32), (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC)
        burn = np.clip((0.50 - dist + 0.09 * n2) / 0.16, 0, 1)
        char = np.array([0.07, 0.05, 0.045]); scorch = np.array([0.42, 0.24, 0.10])
        mid = np.clip(burn * 2, 0, 1)[..., None]
        col = col * (1 - mid) + (col * 0.5 + scorch * 0.5) * mid
        col = col * (1 - np.clip(burn * 2 - 1, 0, 1)[..., None]) + char * np.clip(burn * 2 - 1, 0, 1)[..., None]
        blist = (cv2.resize(rng.random((h // 14, w // 14)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST) > 0.82)
        blist = cv2.GaussianBlur(blist.astype(np.float32), (0, 0), 0.6 * mm)
        hgt = hgt + 0.18 * blist * burn * pl
    if state >= 3:
        # the burnt half chipped away along a ragged line; the top of the sun remains, faded
        edge = 0.50 + 0.035 * np.sin(xx / w * 23) + 0.03 * np.sin(xx / w * 51 + 1.7) + 0.02 * n2
        keep = (yy / h < edge + 0.10 * (xx / w - 0.5)).astype(np.float32)
        alpha = alpha * keep
        near = cv2.GaussianBlur((1 - keep), (0, 0), 0.8 * mm)
        col = col * (1 - 0.7 * np.clip(near * 2, 0, 1)[..., None]) + np.array([0.16, 0.11, 0.07]) * 0.7 * np.clip(near * 2, 0, 1)[..., None]
        grey = col.mean(2, keepdims=True)
        col = (col * 0.55 + grey * 0.45) * 0.82             # years in the light: faded
    rgb = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    hm = cv2.resize(hgt, (int(W / 1.4), int(H / 1.4)), interpolation=cv2.INTER_AREA)
    am = cv2.resize(alpha, (int(W / 1.4), int(H / 1.4)), interpolation=cv2.INTER_AREA)
    return rgb, hm, am


def key_charm(state=0):
    """THE KEY CHARM (S00, S18, S19, S33, S58, S64-S68). Hangs from its tab; origin at the
    hole. state 0 pristine / 2 burned but saved / 3 half gone."""
    os.makedirs(TEX, exist_ok=True)
    rgb, hm, am = _charm_maps(state)
    path = os.path.join(TEX, f"key_charm_{state}.png")
    rgb.save(path)
    mat = toon_tex(f"charm{state}_mat", path, shade=0.30, gloss=0.0, rim=0.25)
    o = heightfield(f"charm{state}", hm, am, (CHARM_W, CHARM_H), relief=0.0006, thick=0.0012, mat=mat)
    o.location.z = -(CHARM_H / 2 - (4.2 / 36) * CHARM_H)   # the hole (4.2 mm below the top) sits at the origin
    o.data.materials.append(m("charm_back" + str(state), "b8902f" if state < 3 else "8f7a4e", rim=0.5, gloss=0.2))
    o.modifiers["plate"].material_offset = 1          # back and edge: plain metal, not the enamel picture
    o["no_outline"] = True                          # the stepped height-field edge makes a hairy hull
    return _root(f"key_charm_{state}", [o])


def bike_key():
    """His plain bike key (same key in both bikes): black rubber head, steel blade with a
    laser-cut wave track. Origin at the ring hole; hangs down along -Z. ~62 mm long."""
    rub = m("key_rubber", "2a292f", rim=0.7, gloss=0.12)
    steel = m("key_steel", "b9bec6", rim=0.9, gloss=1.0)
    groove = m("key_groove", "6d727a", rim=0.2)
    head = [(0.0, 0.004), (0.010, 0.0), (0.016, -0.010), (0.016, -0.024), (0.010, -0.030),
            (-0.010, -0.030), (-0.016, -0.024), (-0.016, -0.010), (-0.010, 0.0)]
    head = K.chaikin(head, it=3)
    hd = K.flat("key_head", head, rub, z=-0.0045, thick=0.009)
    hd.rotation_euler = (D(90), 0, 0)
    hole = T.prim("cyl", "key_hole", m("key_hole", "050506", rim=0), loc=(0, 0, -0.0035), scale=(0.0028, 0.0028, 0.0052), rot=(D(90), 0, 0))
    hole["no_outline"] = True
    blade = K.flat("key_blade", [(-0.0045, -0.029), (0.0045, -0.029), (0.0045, -0.062), (0.0010, -0.066), (-0.0045, -0.062)],
                   steel, z=-0.0013, thick=0.0026)
    blade.rotation_euler = (D(90), 0, 0)
    track = [(0.0012 * math.sin(t * 9) , -0.031 - t * 0.030 / 3.2) for t in np.linspace(0, 3.2, 40)]
    gr = K.tube("key_track", [(x, -0.00135, z) for x, z in track], 0.0006, groove, res=3, ow=0)
    gr["no_outline"] = True
    collar = T.prim("cube", "key_collar", steel, loc=(0, 0, -0.0305), scale=(0.0068, 0.0032, 0.0018), bevel=0.0008)
    seam = K.tube("key_seam", [(x, -0.0046, z) for x, z in K.chaikin([(0.0135, -0.012), (0.0135, -0.023), (0.008, -0.0285), (-0.008, -0.0285), (-0.0135, -0.023), (-0.0135, -0.012)], it=2, closed=False)],
                  0.00035, m("key_seam", "141317", rim=0), res=3, ow=0)
    seam["no_outline"] = True
    for o in (hd, blade, collar):
        o["ow"] = 0.08
    return _root("bike_key", [hd, hole, blade, gr, collar, seam])


def keyring(state=0, n_turns=2):
    """Split ring with the key and the charm, as clipped to his key (the S18 hero insert).
    Origin at the ring's centre."""
    steel = m("ring_steel", "c3c7cf", rim=0.9, gloss=1.1)
    R, r = 0.012, 0.0008
    pts = []
    for t in np.linspace(0, 2 * math.pi * n_turns, 120):
        pts.append((R * math.cos(t), 0.0006 * (t / (2 * math.pi)) - 0.0006, R * math.sin(t)))
    ring = K.tube("split_ring", pts, r, steel, res=5, ow=0.05)
    key = bike_key()
    key.location = (0.0, 0.0, -R)
    key.rotation_euler = (0, D(-14), 0)
    ch = key_charm(state)
    ch.location = (-0.004, -0.004, -R + 0.001)
    ch.rotation_euler = (0, D(16), D(-8))
    return _root(f"keyring_{state}", [ring, key, ch])


# ------------------------------------------------------------------ garage + room
def _grid(name, nx, nz, fn, mat, uv=True):
    """Grid mesh; fn(u, v) -> (x, y, z) with u, v in 0..1."""
    vs, fs = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            vs.append(fn(i / nx, j / nz))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = T.mesh_obj(name, vs, fs, mat)
    if uv:
        lay = o.data.uv_layers.new(name="UVMap")
        for poly in o.data.polygons:
            for li in poly.loop_indices:
                k = o.data.loops[li].vertex_index
                lay.data[li].uv = ((k % (nx + 1)) / nx, (k // (nx + 1)) / nz)
    return o


def _rust_tex(name, w=1024, h=1024, base=(0.36, 0.42, 0.46), seed=7, streaks=True):
    """Painted steel with rust bloom and run streaks (no text, no marks)."""
    import cv2
    from PIL import Image
    rng = np.random.default_rng(seed)
    low = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 32, w // 32)).astype(np.float32), (0, 0), 1.2), (w, h), interpolation=cv2.INTER_CUBIC)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0)
    col = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
    col *= (1 + 0.06 * low + 0.03 * fine)[..., None]
    rust = np.clip((low - 0.9) / 0.8, 0, 1)
    if streaks:
        st = np.zeros((h, w), np.float32)
        for _ in range(26):
            x = int(rng.uniform(0, w)); y0 = int(rng.uniform(0, h * 0.6)); L = int(rng.uniform(h * 0.1, h * 0.45))
            cv2.line(st, (x, y0), (x + int(rng.normal(0, 4)), min(h - 1, y0 + L)), float(rng.uniform(0.3, 0.8)), int(rng.uniform(2, 6)))
        st = cv2.GaussianBlur(st, (0, 0), 3)
        rust = np.clip(rust + st * 0.7, 0, 1)
    rc = np.array([0.45, 0.24, 0.12], np.float32)
    col = col * (1 - rust[..., None]) + rc * (0.8 + 0.3 * fine[..., None] * 0.2) * rust[..., None]
    os.makedirs(TEX, exist_ok=True)
    path = os.path.join(TEX, name + ".png")
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(path)
    return path


def garage_door(open_=0.0, width=2.6, height=2.4):
    """Roll-up garage door (S52 he pulls it down; S58 he stops in front of it). Corrugated
    slats, side guide rails, drum housing, bottom bar with a handle. open_ 0 = shut,
    1 = rolled up. Origin at the bottom centre of the opening, faces -Y."""
    paint = toon_tex("garage_door_mat", _rust_tex("garage_door", base=(0.40, 0.46, 0.50)), shade=0.38, rim=0.4)
    steel = m("gd_steel", "5c6168", rim=0.6, gloss=0.3)
    dark = m("gd_dark", "1d1e22", rim=0.2)
    h = height * (1 - open_) + 0.05
    pitch = 0.075
    door = _grid("gd_slats", 8, max(4, int(h / pitch * 6)),
                 lambda u, v: ((u - 0.5) * width, -0.012 * math.sin(v * h / pitch * 2 * math.pi) ** 2, height - v * h), paint)
    for p_ in door.data.polygons:
        p_.use_smooth = False
    parts = [door]
    parts.append(T.prim("cube", "gd_bottom", steel, loc=(0, -0.01, height - h + 0.03), scale=(width / 2, 0.025, 0.03), bevel=0.006))
    parts.append(T.prim("cube", "gd_handle", dark, loc=(0, -0.05, height - h + 0.07), scale=(0.08, 0.012, 0.012), bevel=0.004))
    for sx in (-1, 1):
        parts.append(T.prim("cube", f"gd_rail{sx}", steel, loc=(sx * (width / 2 + 0.035), 0.0, height / 2), scale=(0.035, 0.05, height / 2 + 0.05), bevel=0.006))
    drum = T.prim("cyl", "gd_drum", paint, loc=(0, 0.12, height + 0.22 + 0.06 * open_), scale=(0.22 + 0.05 * open_, 0.22 + 0.05 * open_, width / 2 + 0.06), rot=(0, D(90), 0))
    parts.append(drum)
    parts.append(T.prim("cube", "gd_hood", steel, loc=(0, -0.02, height + 0.24), scale=(width / 2 + 0.08, 0.03, 0.26), bevel=0.008))
    lock = T.prim("cyl", "gd_lock", m("gd_chrome", "c9ccd2", rim=0.9, gloss=1.0), loc=(width * 0.36, -0.04, height - h + 0.07), scale=(0.018, 0.018, 0.02), rot=(D(90), 0, 0))
    parts.append(lock)
    return _root("garage_door", parts)


def wall_clock(hh=3, mm_=7, ss=0.0, d=0.30):
    """Plain wall clock (S54): white face, black rim, tick marks, no numbers. Set the time
    per frame; the second hand jumps once a second. Origin at the centre; faces -Y."""
    rim = m("clock_rim", "1b1b1f", rim=0.7, gloss=0.4)
    face = m("clock_face", "ecebe6", rim=0.3)
    ink = m("clock_ink", "141417", rim=0)
    r = d / 2
    parts = [K.lathe("clock_case", [(0.0, 0.0), (r, 0.0), (r + 0.012, -0.01), (r + 0.012, -0.035), (r - 0.004, -0.042), (0.0, -0.036)],
                     (0, 0, 0), rim, segs=64, axis='Y')]
    fc = T.prim("cyl", "clock_face", face, loc=(0, -0.036, 0), scale=(r - 0.004, r - 0.004, 0.002), rot=(D(90), 0, 0))
    fc["no_outline"] = True
    parts.append(fc)
    for k in range(60):
        a = 2 * math.pi * k / 60
        big = k % 5 == 0
        L = 0.022 if big else 0.008
        w = 0.0045 if big else 0.0016
        rr = r - 0.016 - L / 2
        t = T.prim("cube", f"tick{k}", ink, loc=(rr * math.sin(a), -0.039, rr * math.cos(a)), scale=(w / 2, 0.0008, L / 2), rot=(0, a, 0))
        t["no_outline"] = True
        parts.append(t)
    def hand(name, length, width, ang, y, mat, tail=0.02):
        o = T.prim("cube", name, mat, loc=(0, y, 0), scale=(width / 2, 0.0008, (length + tail) / 2))
        o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, (length - tail) / 2 / ((length + tail) / 2))))
        o.rotation_euler = (0, ang, 0)
        o["no_outline"] = True
        return o
    sec = math.floor(ss)
    parts.append(hand("hand_h", r * 0.52, 0.010, 2 * math.pi * ((hh % 12) + mm_ / 60) / 12, -0.041, ink))
    parts.append(hand("hand_m", r * 0.78, 0.007, 2 * math.pi * (mm_ + ss / 60) / 60, -0.043, ink))
    parts.append(hand("hand_s", r * 0.84, 0.0022, 2 * math.pi * sec / 60, -0.045, m("clock_sec", "2a2a30", rim=0), tail=0.045))
    parts.append(T.prim("cyl", "clock_pin", ink, loc=(0, -0.046, 0), scale=(0.006, 0.006, 0.003), rot=(D(90), 0, 0)))
    parts.append(T.prim("sphere", "clock_glass", m("clock_glass", "dfe6ea", rim=1.2, gloss=1.2), loc=(0, -0.040, 0), scale=(r - 0.004, 0.012, r - 0.004)))
    parts[-1]["no_outline"] = True
    parts[-1].hide_render = True                  # glass off by default: it hides the hands in a cel render
    return _root("wall_clock", parts)


def _hexbolt(name, L, d, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    head = T.prim("cyl", name + "_head", mat, loc=(0, 0, 0), scale=(d * 0.85, d * 0.85, d * 0.33), vertices=6)
    shank = T.prim("cyl", name + "_shank", mat, loc=(0, 0, -L / 2 - d * 0.3), scale=(d / 2, d / 2, L / 2), vertices=12)
    thr = K.spring(name + "_thread", (0, 0, -d * 0.4 - L * 0.4), (0, 0, -d * 0.35 - L), d / 2, int(L / (d * 0.18)), d * 0.07, mat)
    shank.parent = head; thr.parent = head
    head.location, head.rotation_euler = loc, rot
    return head


def rag(name="rag", size=0.32, seed=3):
    """Shop rag: crumpled cloth, oil stained (subdivided grid with fold noise)."""
    rng = random.Random(seed)
    waves = [(rng.uniform(1.5, 4.5), rng.uniform(1.5, 4.5), rng.uniform(0, 6), rng.uniform(0.004, 0.010)) for _ in range(6)]
    def fn(u, v):
        x, y = (u - 0.5) * size, (v - 0.5) * size * 0.8
        z = 0.004 + sum(a * math.sin(fx * u * 6.28 + ph) * math.sin(fy * v * 6.28 + ph * 0.7) for fx, fy, ph, a in waves)
        z += 0.03 * math.exp(-((u - 0.45) ** 2 + (v - 0.5) ** 2) / 0.03)            # bunched in the middle
        return (x + 0.012 * math.sin(v * 9 + 1), y + 0.01 * math.sin(u * 7), max(0.001, z))
    from PIL import Image
    import cv2
    rg = np.random.default_rng(seed)
    t = np.ones((512, 512, 3), np.float32) * np.array([0.72, 0.30, 0.22])               # faded red shop rag
    st = cv2.GaussianBlur((rg.random((512, 512)) > 0.996).astype(np.float32), (0, 0), 14) * 40
    t *= (1 - np.clip(st, 0, 0.75))[..., None]
    weave = (np.sin(np.arange(512) * 1.6)[None, :] * np.sin(np.arange(512) * 1.6)[:, None]) * 0.04
    t *= (1 + weave)[..., None]
    os.makedirs(TEX, exist_ok=True)
    pth = os.path.join(TEX, "rag.png")
    Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)).save(pth)
    o = _grid(name, 40, 32, fn, toon_tex("rag_mat", pth, shade=0.45, rim=0.3))
    o["no_outline"] = True
    return o


def bike_parts():
    """Garage insert dressing (S59-S62): hex bolts and washers, a frame tube with a welded
    lug, an oily rag and a rear paddock stand. Laid out on the floor around the origin."""
    steel = m("bp_steel", "a9aeb6", rim=0.8, gloss=0.8)
    zinc = m("bp_zinc", "c7c2a0", rim=0.7, gloss=0.6)
    paint = m("bp_frame", "1e1f24", rim=0.8, gloss=0.5)
    stand = m("bp_stand", "b3271f", rim=0.6, gloss=0.3)
    rub = m("bp_rubber", "161619", rim=0.2)
    parts = []
    rng = random.Random(11)
    for k in range(9):
        L = rng.choice((0.025, 0.035, 0.045)); d = rng.choice((0.008, 0.010))
        b = _hexbolt(f"bolt{k}", L, d, rng.choice((steel, zinc)), loc=(0.25 + rng.uniform(-0.12, 0.12), -0.15 + rng.uniform(-0.1, 0.1), d / 2),
                     rot=(D(90), 0, rng.uniform(0, 6.28)))
        parts.append(b)
    for k in range(5):
        w = K.lathe(f"washer{k}", [(0.0045, 0.0), (0.009, 0.0), (0.009, 0.0016), (0.0045, 0.0016)],
                    (0.18 + rng.uniform(-0.1, 0.12), -0.25 + rng.uniform(-0.06, 0.06), 0.0), steel, segs=24, axis='Z')
        parts.append(w)
    tube = K.tube("frame_tube", [(-0.55, 0.05, 0.022), (-0.25, 0.02, 0.022), (-0.05, 0.08, 0.022)], 0.021, paint, res=14)
    lug = T.prim("cyl", "frame_lug", paint, loc=(-0.24, 0.02, 0.03), scale=(0.03, 0.03, 0.03), rot=(D(90), 0, D(20)))
    tab = T.prim("cube", "frame_tab", paint, loc=(-0.20, -0.02, 0.02), scale=(0.035, 0.004, 0.02), bevel=0.002)
    parts += [tube, lug, tab]
    r = rag(); r.location = (0.05, 0.25, 0.0); r.rotation_euler = (0, 0, D(25)); parts.append(r)
    # rear paddock stand: uprights with hook pads, crossbar, wheels, long handle
    st_parts = []
    for sx in (-1, 1):
        st_parts.append(K.tube(f"stand_up{sx}", [(sx * 0.21, 0.0, 0.04), (sx * 0.21, 0.02, 0.30), (sx * 0.21, 0.0, 0.36)], 0.014, stand, res=10))
        st_parts.append(T.prim("cube", f"stand_pad{sx}", rub, loc=(sx * 0.21, -0.01, 0.37), scale=(0.025, 0.03, 0.015), bevel=0.005))
        st_parts.append(T.prim("cyl", f"stand_wheel{sx}", rub, loc=(sx * 0.23, 0.0, 0.035), scale=(0.035, 0.035, 0.015), rot=(0, D(90), 0)))
    st_parts.append(K.tube("stand_bar", [(-0.21, 0.0, 0.06), (0.21, 0.0, 0.06)], 0.016, stand, res=10))
    st_parts.append(K.tube("stand_handle", [(0, 0.0, 0.06), (0, 0.35, 0.10), (0, 0.80, 0.24)], 0.014, stand, res=10))
    sr = _root("paddock_stand", st_parts)
    sr.location = (0.75, 0.2, 0); sr.rotation_euler = (0, 0, D(-30))
    parts.append(sr)
    return _root("bike_parts", parts)


def cig_pack_ashtray():
    """S51: an unbranded crushed pack, a full ashtray and a small bin. No logos, no text:
    the pack is plain grey-white with one dull band."""
    glass = m("ash_glass", "8e9aa0", rim=1.1, gloss=1.0)
    ash = m("ash_ash", "6f6a66", rim=0.2)
    paper = m("cig_paper", "e9e6de", rim=0.4)
    filt = m("cig_filter", "c79a5a", rim=0.3)
    burnt = m("cig_burnt", "2a2522", rim=0)
    band = m("pack_band", "6c7078", rim=0.4)
    packm = m("pack", "d9d8d3", rim=0.5)
    bin_m = m("bin", "2b2d31", rim=0.5)
    parts = [K.lathe("ashtray", [(0.0, 0.0), (0.06, 0.0), (0.065, 0.028), (0.058, 0.03), (0.05, 0.008), (0.0, 0.008)],
                     (0, 0, 0), glass, segs=40, axis='Z')]
    parts.append(T.prim("cyl", "ash_pile", ash, loc=(0, 0, 0.012), scale=(0.048, 0.048, 0.005)))
    rng = random.Random(5)
    for k in range(9):
        a = rng.uniform(0, 6.28); r0 = rng.uniform(0.0, 0.03)
        L = rng.uniform(0.018, 0.035)
        p0 = Vector((r0 * math.cos(a), r0 * math.sin(a), 0.017))
        dvec = Vector((math.cos(a + rng.uniform(-1, 1)), math.sin(a + rng.uniform(-1, 1)), rng.uniform(0.15, 0.5))).normalized()
        f_ = K.tube(f"butt{k}", [p0, p0 + dvec * 0.016], 0.0038, filt, res=6, ow=0.3)
        pp = K.tube(f"buttp{k}", [p0 + dvec * 0.016, p0 + dvec * (0.016 + L * 0.6)], 0.0037, paper, res=6, ow=0.3)
        tip = T.prim("sphere", f"butt_tip{k}", burnt, loc=tuple(p0 + dvec * (0.016 + L * 0.6)), scale=(0.004, 0.004, 0.004))
        parts += [f_, pp, tip]
    pk = T.prim("cube", "pack", packm, loc=(0.14, 0.05, 0.022), scale=(0.028, 0.011, 0.044), rot=(D(84), D(8), D(30)), bevel=0.003)
    sd = pk.modifiers.new("crush", "SIMPLE_DEFORM"); sd.deform_method = "TWIST"; sd.angle = D(28)
    bd = pk.modifiers.new("crush2", "SIMPLE_DEFORM"); bd.deform_method = "BEND"; bd.angle = D(22)
    pb = T.prim("cube", "pack_band", band, loc=(0.14, 0.05, 0.022), scale=(0.0285, 0.0115, 0.008), rot=(D(84), D(8), D(30)))
    for mm_ in (sd, bd):
        mo = pb.modifiers.new(mm_.name, "SIMPLE_DEFORM"); mo.deform_method = mm_.deform_method; mo.angle = mm_.angle
    parts += [pk, pb]
    bn = K.lathe("bin", [(0.0, 0.0), (0.11, 0.0), (0.13, 0.30), (0.125, 0.30), (0.105, 0.006), (0.0, 0.006)],
                 (-0.30, 0.15, 0), bin_m, segs=32, axis='Z')
    parts.append(bn)
    for k in range(4):
        cp = T.prim("ico", f"crumple{k}", paper, loc=(-0.30 + rng.uniform(-0.05, 0.05), 0.15 + rng.uniform(-0.05, 0.05), 0.27 + rng.uniform(0, 0.04)),
                    scale=(0.045, 0.04, 0.04), sub=1, smooth=False)
        dm = cp.modifiers.new("crumple", "DISPLACE"); tx = bpy.data.textures.new(f"crumple{k}", "VORONOI"); tx.noise_scale = 0.4
        dm.texture = tx; dm.strength = 0.012
        parts.append(cp)
    return _root("cig_pack_ashtray", parts)


def wing_stubs_burnt():
    """V10 (S50): two charred moth-wing stubs on the hospital floor, from the same 4K
    luna wing as the moth man (story/tests/v5_moth/hifi/make_wings.py), burnt back from a
    ragged edge, curling. Lies on z=0."""
    import cv2
    from PIL import Image
    import importlib.util
    src = os.path.join(TEX, "wing_src")
    fw = os.path.join(src, "forewing.png")
    if not os.path.exists(fw):
        spec = importlib.util.spec_from_file_location("make_wings", os.path.join(HERE, "..", "tests", "v5_moth", "hifi", "make_wings.py"))
        mw = importlib.util.module_from_spec(spec); spec.loader.exec_module(mw)
        import sys as _s
        argv = _s.argv; _s.argv = ["make_wings", src]; mw.main(); _s.argv = argv
    out = []
    rng = np.random.default_rng(9)
    for k, (fn, root) in enumerate((("forewing.png", (0.07, 0.935)), ("hindwing.png", (0.07, 0.07)))):
        im = np.asarray(Image.open(os.path.join(src, fn)).convert("RGBA").resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255
        h, w = im.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dist = np.hypot(xx / w - root[0], yy / h - root[1])
        n = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (h // 16, w // 16)).astype(np.float32), (0, 0), 1.3), (w, h), interpolation=cv2.INTER_CUBIC)
        edge = 0.36 + 0.05 * n + 0.03 * np.sin(np.arctan2(yy / h - root[1], xx / w - root[0]) * 17)
        ang = np.arctan2(yy / h - root[1], xx / w - root[0]); edge = edge + 0.012 * np.sin(ang * 61) + 0.006 * np.sin(ang * 143 + 1)
        keep = (dist < edge).astype(np.float32)
        char = np.clip((dist - (edge - 0.26)) / 0.22 + 0.25 * n, 0, 1) ** 0.8
        rgb = im[..., :3] * (1 - char[..., None]) + np.array([0.05, 0.04, 0.035]) * char[..., None]
        rgb = rgb * (1 - 0.5 * np.clip(char * 3 - 2, 0, 1))[..., None] + np.array([0.35, 0.16, 0.05]) * 0.5 * np.clip(char * 3 - 2, 0, 1)[..., None] * (rng.random((h, w, 1)) > 0.97)
        rgb = (rgb * 0.6 + rgb.mean(2, keepdims=True) * 0.4) * 0.7   # dulled and smoked: the glow is gone
        a = im[..., 3] * keep
        pth = os.path.join(TEX, f"wing_stub_{k}.png")
        Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a]) * 255).astype(np.uint8)).save(pth)
        sz = 0.75
        def fn_(u, v, k=k):
            x, y = (u - root[0]) * sz, ((1 - v) - (1 - root[1])) * sz * (1 if k == 0 else 1)
            curl = 0.05 * (max(0, math.hypot(u - root[0], v - (1 - root[1])) - 0.18)) ** 1.4 * 6
            return (x, y, 0.002 + curl)
        mt = T.image_mat(f"wing_stub_mat{k}", pth)
        em = next(nn for nn in mt.node_tree.nodes if nn.type == "EMISSION")
        em.inputs["Strength"].default_value = 0.55
        o = _grid(f"wing_stub{k}", 48, 48, fn_, mt)
        o["no_outline"] = True
        o.location = (k * 0.12, k * -0.05, 0.0)
        o.rotation_euler = (0, 0, D(-20 + k * 70))
        out.append(o)
    return _root("wing_stubs_burnt", out)


# ------------------------------------------------------------------ street + her
def traffic_light(state="red", h=3.4):
    """S19: a single traffic light, red (the light he stops at, the charm in his hand).
    Pole + three-lens head with visors; only the chosen lens glows. Origin at the pole's foot."""
    pole = m("tl_pole", "3a3d44", rim=0.7, gloss=0.3)
    box = m("tl_box", "1c1d22", rim=0.6, gloss=0.2)
    off = m("tl_off", "26262b", rim=0.3, gloss=0.6)
    lit = {"red": "ff3b2a", "amber": "ffb02a", "green": "3dff9a"}
    parts = [K.tube("tl_pole", [(0, 0, 0), (0, 0, h)], 0.06, pole, res=16),
             T.prim("cyl", "tl_base", pole, loc=(0, 0, 0.05), scale=(0.11, 0.11, 0.05)),
             T.prim("cube", "tl_head", box, loc=(0, -0.14, h - 0.45), scale=(0.17, 0.12, 0.52), bevel=0.03),
             T.prim("cube", "tl_back", box, loc=(0, -0.03, h - 0.45), scale=(0.23, 0.012, 0.58), bevel=0.01)]
    for k, name in enumerate(("red", "amber", "green")):
        z = h - 0.45 + 0.34 - k * 0.34
        on = name == state
        lm = m(f"tl_{name}_{'on' if on else 'off'}", lit[name] if on else "2b2a2e", emit=1.0 if on else 0.0, rim=0.2, gloss=0.4)
        lens = T.prim("cyl", f"tl_lens_{name}", lm, loc=(0, -0.265, z), scale=(0.11, 0.11, 0.008), rot=(D(90), 0, 0))
        vis = T.prim("cube", f"tl_visor_{name}", box, loc=(0, -0.36, z + 0.115), scale=(0.135, 0.10, 0.008), rot=(D(-12), 0, 0), bevel=0.004)
        parts += [lens, vis]
        if on:
            g = T.prim("sphere", f"tl_glow_{name}", m(f"tl_glow_{name}", lit[name], emit=1.0, rim=0), loc=(0, -0.27, z), scale=(0.095, 0.03, 0.095))
            g["no_outline"] = True
            parts.append(g)
    return _root("traffic_light", parts)


def _billboard_art(kind, w=1600, h=640, seed=2):
    """Abstract billboard faces: NO text, NO logos. 'visor' = a gold visor glint sweeping
    across deep blue; 'sun' = half-sun shapes over bands (her motif, distorted, repeated)."""
    import cv2
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", (w, h), (12, 18, 48))
    d = ImageDraw.Draw(im)
    if kind == "visor":
        for k in range(h):
            t = k / h
            d.line([(0, k), (w, k)], fill=(int(10 + 30 * t), int(16 + 20 * t), int(60 + 50 * t)))
        d.chord([w * 0.18, h * 0.10, w * 0.82, h * 1.45], 180, 360, fill=(20, 22, 30))         # visor shape
        d.chord([w * 0.24, h * 0.30, w * 0.76, h * 1.25], 180, 360, fill=(36, 44, 70))
        glint = Image.new("L", (w, h), 0)
        ImageDraw.Draw(glint).polygon([(w * 0.42, h * 0.32), (w * 0.52, h * 0.32), (w * 0.40, h * 0.95), (w * 0.30, h * 0.95)], fill=255)
        glint = glint.filter(ImageFilter.GaussianBlur(14))
        a = np.asarray(glint, np.float32)[..., None] / 255
        arr = np.asarray(im, np.float32) * (1 - a) + np.array([255, 205, 110]) * a
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    else:
        for k in range(h):
            t = k / h
            d.line([(0, k), (w, k)], fill=(int(60 + 120 * t), int(20 + 40 * t), int(70 + 30 * t)))
        for j, cx in enumerate((0.2, 0.5, 0.8)):
            R = h * (0.22 + 0.06 * j)
            d.pieslice([w * cx - R, h * 0.55 - R, w * cx + R, h * 0.55 + R], 180, 360, fill=(255, 196 - j * 20, 90))
        for b in range(4):
            y = h * (0.62 + 0.09 * b)
            d.line([(x, y + 10 * math.sin(x / 70 + b)) for x in range(0, w, 8)], fill=(255, 150, 200), width=12)
    path = os.path.join(TEX, f"billboard_{kind}.png")
    os.makedirs(TEX, exist_ok=True)
    im.save(path)
    return path


def billboards():
    """S30: two roadside billboards on steel legs with lamp arms. Abstract art only: a gold
    visor glint, and half-sun shapes (her motif, repeated: she is everywhere). No text."""
    steel = m("bb_steel", "3c4047", rim=0.7, gloss=0.3)
    frame = m("bb_frame", "1d1f25", rim=0.6)
    parts = []
    for k, (kind, x) in enumerate((("visor", -4.2), ("sun", 4.2))):
        W_, H_ = 6.4, 2.56
        z0 = 4.2
        face = T.prim("plane", f"bb_face{k}", T.image_mat(f"bb_art{k}", _billboard_art(kind)), loc=(x, -0.06, z0 + H_ / 2),
                      scale=(W_ / 2, H_ / 2, 1), rot=(D(90), 0, 0))
        face["no_outline"] = True
        uv = face.data.uv_layers.active
        parts += [face, T.prim("cube", f"bb_frame{k}", frame, loc=(x, 0.0, z0 + H_ / 2), scale=(W_ / 2 + 0.08, 0.05, H_ / 2 + 0.08), bevel=0.02)]
        for sx in (-1, 1):
            parts.append(K.tube(f"bb_leg{k}{sx}", [(x + sx * W_ * 0.3, 0.2, 0), (x + sx * W_ * 0.3, 0.2, z0)], 0.11, steel, res=12))
        parts.append(T.prim("cube", f"bb_walk{k}", steel, loc=(x, -0.35, z0 - 0.08), scale=(W_ / 2, 0.3, 0.02)))
        for j in range(3):
            lx = x - W_ * 0.33 + j * W_ * 0.33
            parts.append(K.tube(f"bb_arm{k}{j}", [(lx, -0.05, z0 - 0.05), (lx, -0.75, z0 - 0.15)], 0.025, steel, res=8))
            parts.append(T.prim("cube", f"bb_lamp{k}{j}", m("bb_lamp", "f2efe6", emit=1.0, rim=0), loc=(lx, -0.78, z0 - 0.18), scale=(0.16, 0.06, 0.04)))
    return _root("billboards", parts)


def headphones_her():
    """Her headphones worn round the neck (ref 21), unbranded: a matte band in her gold
    accent, cushioned cups. Modelled resting open on the neck: origin at the neck centre."""
    band = m("hp_band", "2b2a30", rim=0.8)
    gold = m("hp_gold", "d9a441", rim=0.9, gloss=0.8)
    cush = m("hp_cushion", "17161b", rim=0.3)
    R = 0.085
    arc = [(R * 1.02 * math.cos(a), 0.035 * math.sin(a * 2) * 0, -0.02 + R * 1.05 * math.sin(a) * 0.55) for a in np.linspace(D(200), D(340), 24)]
    arc = [(x, -0.07 - 0.06 * (1 - abs(x) / R), z - 0.03) for x, _, z in arc]           # hangs forward over the collarbone
    parts = [K.tube("hp_band", arc, 0.009, band, res=10)]
    for sx in (-1, 1):
        cx = sx * R * 1.0
        cup = T.prim("cyl", f"hp_cup{sx}", band, loc=(cx, -0.02, 0.0), scale=(0.045, 0.045, 0.013), rot=(0, D(90), D(sx * 18)), bevel=0.006)
        ring = T.prim("torus", f"hp_ring{sx}", gold, loc=(cx + sx * 0.014, -0.02, 0.0), scale=(1, 1, 1), rot=(0, D(90), D(sx * 18)),
                      major_radius=0.044, minor_radius=0.0035)
        pad = T.prim("cyl", f"hp_pad{sx}", cush, loc=(cx - sx * 0.016, -0.02, 0.0), scale=(0.042, 0.042, 0.007), rot=(0, D(90), D(sx * 18)), bevel=0.008)
        yoke = K.tube(f"hp_yoke{sx}", [(cx, -0.02, 0.05), (cx + sx * 0.004, -0.04, 0.045), arc[0 if sx < 0 else -1]], 0.0045, gold, res=6)
        parts += [cup, ring, pad, yoke]
    return _root("headphones_her", parts)


PROPS = {
    "key_charm_0": lambda: key_charm(0), "key_charm_2": lambda: key_charm(2), "key_charm_3": lambda: key_charm(3),
    "bike_key": bike_key,
    "keyring_0": lambda: keyring(0), "keyring_2": lambda: keyring(2), "keyring_3": lambda: keyring(3),
    "garage_door": garage_door, "garage_door_half": lambda: garage_door(0.5),
    "wall_clock": wall_clock, "bike_parts": bike_parts, "cig_pack_ashtray": cig_pack_ashtray,
    "wing_stubs_burnt": wing_stubs_burnt,
    "traffic_light": traffic_light, "billboards": billboards, "headphones_her": headphones_her,
}
