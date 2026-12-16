"""Mechanical-detail kit for the non-living assets (bikes, props).

Built on toon.py (same cel material, same inverted-hull ink), adding:
  * body()      rounded "pillow" bodywork from a side profile (fairings, tanks,
                seats): the profile is smoothed (Chaikin) and its edges rolled
                inward, so panels read as pressed metal and not as cut card.
  * lathe()     revolved parts (tyres, rims, hubs, covers, mufflers, lamps).
  * livery()    paint scheme as MATERIAL REGIONS: masks painted in 2D in the
                bike's side view (PIL) and projected across the part in the
                shader. Stripes, panel lines, chips and scratches are therefore
                crisp cel regions, with no texture painting on UVs.
  * wheel(), disc(), sprocket(), chain(), spring(), bolts(), stick()...

Coordinates follow bikes.py: X = across the bike, Y = length (front = -Y),
Z = up. Profiles are [(y, z), ...] in the side plane.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from . import toon as T

D = math.radians
TEX = os.path.join(os.path.dirname(__file__), "..", "build", "tex")
LIV_DIR = os.path.join(TEX, "livery")


def C(hexs):
    hexs = hexs.lstrip("#")
    return tuple(int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ------------------------------------------------------------------ profile maths
def chaikin(pts, it=2, keep=(), closed=True):
    """Corner-cutting smoothing. pts: tuples (y, z, extra attrs...).
    keep: indices of corners that stay sharp. Open paths keep their end points."""
    pts = [tuple(p) for p in pts]
    keep = set(keep)
    if not closed:
        keep |= {0, len(pts) - 1}
    for _ in range(it):
        n = len(pts)
        out, nk = [], set()
        for i in range(n):
            p = pts[i]
            if i in keep:
                nk.add(len(out))
                out.append(p)
                continue
            a, b = pts[i - 1], pts[(i + 1) % n]
            out.append(tuple(pa * 0.25 + pp * 0.75 for pa, pp in zip(a, p)))
            out.append(tuple(pp * 0.75 + pb * 0.25 for pp, pb in zip(p, b)))
        pts, keep = out, nk
    return pts


def _area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def _offset(pts, d):
    """Inset a closed 2D polygon by d (positive = inward), per-vertex miter (clamped)."""
    n = len(pts)
    s = 1 if _area(pts) > 0 else -1  # CCW -> inward normal is left of the edge
    out = []
    for i in range(n):
        a, p, b = Vector(pts[i - 1][:2]), Vector(pts[i][:2]), Vector(pts[(i + 1) % n][:2])
        e1, e2 = (p - a), (b - p)
        if e1.length < 1e-9 or e2.length < 1e-9:
            out.append(tuple(p))
            continue
        n1 = Vector((-e1.y, e1.x)).normalized() * s
        n2 = Vector((-e2.y, e2.x)).normalized() * s
        nm = (n1 + n2)
        if nm.length < 1e-6:
            nm = n1
        nm.normalize()
        k = min(2.0, 1.0 / max(0.3, nm.dot(n1)))
        q = p + nm * d * k
        out.append((q.x, q.y))
    return out


# ------------------------------------------------------------------ geometry
def body(name, pts, width, mat, rnd=0.035, rings=4, smooth=2, keep=(), x0=0.0, half=None):
    """Rounded bodywork panel from a side profile.
    pts: [(y, z)] closed polygon; width: number or per-point list (full width in X).
    rnd: how far (m) the edge rolls in toward the side face. keep: sharp corners.
    half: None (both sides) or +1/-1 (one side shell only, for side panels)."""
    ws = width if isinstance(width, (list, tuple)) else [width] * len(pts)
    P = chaikin([(y, z, w) for (y, z), w in zip(pts, ws)], smooth, keep)
    prof = [(p[0], p[1]) for p in P]
    wid = [p[2] for p in P]
    bm = bmesh.new()
    loops = []
    sides = (-1, 1) if half is None else (half,)
    ks = list(range(-rings, rings + 1)) if half is None else list(range(0, rings + 1))
    for k in ks:
        th = (k / rings) * math.pi / 2
        inset = rnd * (1 - math.cos(th))
        ring2 = _offset(prof, inset) if inset > 1e-6 else prof
        sgn = 1 if half is None else half
        loop = [bm.verts.new((x0 + sgn * math.sin(th) * w / 2, y, z)) for (y, z), w in zip(ring2, wid)]
        loops.append(loop)
    n = len(prof)
    for a, b in zip(loops[:-1], loops[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    caps = [bm.faces.new(loops[-1]), bm.faces.new(loops[0][::-1])]
    bmesh.ops.poke(bm, faces=caps)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    return o


def lathe(name, prof, center, mat, segs=48, axis='X', smooth=True):
    """Revolve a closed profile [(radius, axial), ...] around an axis through center.
    axis 'X' = wheel axle direction."""
    cx, cy, cz = center
    bm = bmesh.new()
    rings = []
    for s in range(segs):
        t = 2 * math.pi * s / segs
        c, si = math.cos(t), math.sin(t)
        if axis == 'X':
            rings.append([bm.verts.new((cx + a, cy + r * c, cz + r * si)) for r, a in prof])
        elif axis == 'Y':
            rings.append([bm.verts.new((cx + r * c, cy + a, cz + r * si)) for r, a in prof])
        else:
            rings.append([bm.verts.new((cx + r * c, cy + r * si, cz + a)) for r, a in prof])
    n = len(prof)
    for s in range(segs):
        a, b = rings[s], rings[(s + 1) % segs]
        for i in range(n - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    return o


def rounded_rect_prof(r_in, r_out, a0, a1, rr=0.3):
    """Closed lathe profile (radius, axial) for a ring of rectangular-ish section
    with rounded corners (rr = corner radius as fraction of the smaller side)."""
    h, w = r_out - r_in, a1 - a0
    c = min(h, w) * rr
    pts = []
    for (cr, ca, a0d) in ((r_out - c, a1 - c, 0), (r_out - c, a0 + c, 90), (r_in + c, a0 + c, 180), (r_in + c, a1 - c, 270)):
        for k in range(4):
            t = D(a0d + k * 30)
            pts.append((cr + math.cos(t) * c, ca + math.sin(t) * c))
    pts.append(pts[0])
    return pts


def boxes(name, items, mat):
    """Many small boxes as one mesh. items: (center, (sx, sy, sz) half sizes, rot_euler)."""
    bm = bmesh.new()
    for c, s, r in items:
        M = Matrix.Translation(c) @ Euler(r).to_matrix().to_4x4() @ Matrix.Diagonal((s[0] * 2, s[1] * 2, s[2] * 2, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    return o


def cyls(name, items, mat, verts=12):
    """Many small cylinders as one mesh. items: (center, radius, half_len, axis 'X'|'Y'|'Z')."""
    bm = bmesh.new()
    rot = {'X': Matrix.Rotation(D(90), 4, 'Y'), 'Y': Matrix.Rotation(D(90), 4, 'X'), 'Z': Matrix.Identity(4)}
    for c, r, hl, ax in items:
        M = Matrix.Translation(c) @ rot[ax]
        bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=hl * 2, matrix=M)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    return o


def bolts(name, center, r, n, size, mat, axis='X', phase=0.0):
    """Ring of hex bolt heads (e.g. on a cover or disc carrier)."""
    cx, cy, cz = center
    it = []
    for i in range(n):
        t = phase + 2 * math.pi * i / n
        if axis == 'X':
            p = (cx, cy + math.cos(t) * r, cz + math.sin(t) * r)
        else:
            p = (cx + math.cos(t) * r, cy, cz + math.sin(t) * r)
        it.append((p, size, size * 0.5, axis))
    o = cyls(name, it, mat, verts=6)
    o["no_outline"] = True
    return o


def tube(name, pts, r, mat, res=6, ow=1.0):
    radii = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    o = T.to_mesh(T.tube(name, [tuple(p) for p in pts], radii, mat, res=res))
    o["ow"] = ow
    return o


def spring(name, p0, p1, r, turns, wire, mat):
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0)
    L = ax.length
    z = ax.normalized()
    x = z.orthogonal().normalized()
    y = z.cross(x)
    pts = []
    N = int(turns * 12)
    for i in range(N + 1):
        t = i / N
        a = 2 * math.pi * turns * t
        pts.append(p0 + z * L * t + (x * math.cos(a) + y * math.sin(a)) * r)
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = wire
    cu.bevel_resolution = 2
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (*p, 1)
    o = bpy.data.objects.new(name, cu)
    T.link(o)
    cu.materials.append(mat)
    o = T.to_mesh(o)
    o["ow"] = 0.5
    return o


def gear_prof(y, z, r, teeth, depth):
    pts = []
    for i in range(teeth * 4):
        t = 2 * math.pi * i / (teeth * 4)
        rr = r if (i % 4) in (0, 1) else r - depth
        pts.append((y + math.cos(t) * rr, z + math.sin(t) * rr))
    return pts


def sprocket(name, y, z, r, teeth, x, mat, hub_mat=None, thick=0.008):
    o = T.extrude_profile(name, gear_prof(y, z, r, teeth, r * 0.12), thick, mat, bevel=0.0, x0=x)
    o["ow"] = 0.5
    parts = [o]
    # lightening holes read as dark dots
    if r > 0.07:
        it = [((x + math.copysign(thick / 2 + 0.001, x), y + math.cos(a) * r * 0.55, z + math.sin(a) * r * 0.55), r * 0.16, 0.0015, 'X')
              for a in [2 * math.pi * k / 5 for k in range(5)]]
        h = cyls(name + "_holes", it, hub_mat or T.toon("ink_dark", C("0d0c10"), rim=0), verts=14)
        h["no_outline"] = True
        parts.append(h)
    return parts


def chain(name, a, b, x, mat, pitch=0.0155):
    """Chain loop around two sprockets a=(y, z, r), b=(y, z, r): outer tangent path
    + a link plate every pitch (one mesh)."""
    (ya, za, ra), (yb, zb, rb) = a, b
    ca, cb = Vector((ya, za)), Vector((yb, zb))
    d = cb - ca
    L = d.length
    ang = math.atan2(d.y, d.x)
    beta = math.acos(max(-1, min(1, (ra - rb) / L)))
    path = []
    # around b (rear), then back along the lower run, around a, upper run
    def arc(c, r, t0, t1, n=24):
        return [c + Vector((math.cos(t0 + (t1 - t0) * i / n), math.sin(t0 + (t1 - t0) * i / n))) * r for i in range(n + 1)]
    path += arc(ca, ra, ang + beta, ang + 2 * math.pi - beta, 18)
    path += arc(cb, rb, ang - beta, ang + beta, 30)
    pts = path + [path[0]]
    items = []
    acc = 0.0
    for p, q in zip(pts[:-1], pts[1:]):
        seg = (q - p)
        sl = seg.length
        t = 0.0
        while acc + (sl - t) >= pitch:
            t += pitch - acc
            acc = 0.0
            c = p + seg * (t / sl)
            rot = math.atan2(seg.y, seg.x)
            for sx in (-0.006, 0.006):
                items.append(((x + sx, c.x, c.y), (0.0015, pitch * 0.55, 0.0055), (-rot, 0, 0)))
        acc += sl - t
    o = boxes(name, items, mat)
    o["no_outline"] = True
    # a dark core so the chain reads as one band at distance
    core = tube(name + "_core", [(x, p.x, p.y) for p in pts[::2]] + [(x, pts[0].x, pts[0].y)], 0.0045, T.toon("ink_dark", C("0d0c10"), rim=0), res=2, ow=0.4)
    return [o, core]


def disc(name, y, z, r, x, mat_disc, mat_carrier, holes=True, wavy=True):
    """Brake rotor: (wavy) ring + carrier + drilled holes."""
    ps = []
    if wavy:
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            rr = r * (1 + 0.035 * math.cos(t * 12))
            pts.append((y + math.cos(t) * rr, z + math.sin(t) * rr))
        o = T.extrude_profile(name, pts, 0.005, mat_disc, bevel=0.0, x0=x)
    else:
        o = lathe(name, [(r * 0.7, -0.0025), (r, -0.0025), (r, 0.0025), (r * 0.7, 0.0025), (r * 0.7, -0.0025)], (x, y, z), mat_disc, segs=48)
    o["ow"] = 0.5
    ps.append(o)
    car = lathe(name + "_car", rounded_rect_prof(r * 0.3, r * 0.7, -0.004, 0.004, 0.4), (x, y, z), mat_carrier, segs=40)
    car["ow"] = 0.5
    ps.append(car)
    ps.append(bolts(name + "_btn", (x + math.copysign(0.005, x if x else 1), y, z), r * 0.7, 8 if r > 0.13 else 5, r * 0.04, mat_disc))
    if holes:
        it = []
        for ring, n, ph in ((0.8, 18, 0.0), (0.9, 18, math.pi / 18)):
            for k in range(n):
                t = ph + 2 * math.pi * k / n
                it.append(((x, y + math.cos(t) * r * ring, z + math.sin(t) * r * ring), r * 0.028, 0.0035, 'X'))
        h = cyls(name + "_drill", it, T.toon("ink_dark", C("0d0c10"), rim=0), verts=8)
        h["no_outline"] = True
        ps.append(h)
    return ps


def wheel(name, y, R, tw, style, M, rim_stripe=None, disc_sides=(1,), disc_r=None, caliper_mat=None, tread=False):
    """Full wheel. style: 'y3' (sport 3 split spokes), 'spoke10' (cast cruiser),
    'wire' (laced, 36 crossed spokes), 'solid' (disc wheel).
    M: dict of materials: tire, rim, hub, disc, carrier, chrome."""
    P = []
    z = R
    # tyre: rounded tread section revolved
    rt = R - tw * 1.6
    tp = []
    for k in range(13):
        t = D(-90 + 180 * k / 12)
        tp.append((R - tw * 0.55 + math.cos(t) * tw * 0.55, math.sin(t) * tw * 0.95))
    tp = [(rt, -tw * 0.8)] + tp + [(rt, tw * 0.8), (rt, -tw * 0.8)]
    tire = lathe(name + "_tire", tp, (0, y, z), M["tire"], segs=64)
    P.append(tire)
    # tread grooves / blocks as ink rings and ticks
    grooves = []
    for a in ((-0.45, 0.45) if not tread else (-0.55, 0.0, 0.55)):
        grooves.append(lathe(name + f"_gr{a}", rounded_rect_prof(R - 0.004, R + 0.0015, a * tw - 0.003, a * tw + 0.003, 0.5), (0, y, z), M["ink"], segs=64))
    for g in grooves:
        g["no_outline"] = True
    P += grooves
    if tread:
        it = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            for sx in (-1, 1):
                it.append(((sx * tw * 0.72, y + math.cos(t) * (R - tw * 0.2), z + math.sin(t) * (R - tw * 0.2)), (0.004, 0.012, 0.012), (t, 0, 0)))
        tb = boxes(name + "_tread", it, M["ink"])
        tb["no_outline"] = True
        P.append(tb)
    # rim: channel with a lip on each side
    rim = lathe(name + "_rim", rounded_rect_prof(rt - 0.028, rt + 0.004, -tw * 0.75, tw * 0.75, 0.35), (0, y, z), M["rim"], segs=64)
    rim["ow"] = 0.6
    P.append(rim)
    if rim_stripe:
        for sx in (-1, 1):
            st = lathe(name + f"_rs{sx}", rounded_rect_prof(rt - 0.012, rt - 0.002, sx * tw * 0.76 - 0.0015, sx * tw * 0.76 + 0.0015, 0.4), (0, y, z), rim_stripe, segs=64)
            st["no_outline"] = True
            P.append(st)
    # hub
    hub = lathe(name + "_hub", [(0.0, -tw * 1.05), (0.05, -tw * 1.05), (0.058, -tw * 0.6), (0.045, 0.0), (0.058, tw * 0.6), (0.05, tw * 1.05), (0.0, tw * 1.05)],
                (0, y, z), M["hub"], segs=32)
    hub["ow"] = 0.6
    P.append(hub)
    P.append(lathe(name + "_axle", [(0.0, -tw * 1.5), (0.016, -tw * 1.5), (0.016, tw * 1.5), (0.0, tw * 1.5)], (0, y, z), M["chrome"], segs=12))
    P[-1]["no_outline"] = True
    ri = rt - 0.026
    if style == "y3":
        for i in range(3):
            a = 2 * math.pi * i / 3 + D(90)
            for off in (-0.16, 0.16):
                p0 = Vector((0, y + math.cos(a) * 0.05, z + math.sin(a) * 0.05))
                pm = Vector((0, y + math.cos(a + off * 0.3) * ri * 0.5, z + math.sin(a + off * 0.3) * ri * 0.5))
                p1 = Vector((0, y + math.cos(a + off) * ri, z + math.sin(a + off) * ri))
                P.append(tube(f"{name}_sp{i}{off}", [p0, pm, p1], [0.014, 0.01, 0.009], M["rim"], res=4, ow=0.5))
    elif style == "five":  # five-spoke cast, spokes widening toward the rim
        for i in range(5):
            a = 2 * math.pi * i / 5 + D(90)
            p0 = Vector((0, y + math.cos(a) * 0.05, z + math.sin(a) * 0.05))
            p1 = Vector((0, y + math.cos(a + 0.05) * ri, z + math.sin(a + 0.05) * ri))
            P.append(tube(f"{name}_sp{i}", [p0, p0.lerp(p1, 0.5), p1], [0.02, 0.016, 0.026], M["rim"], res=4, ow=0.5))
    elif style == "spoke10":
        for i in range(10):
            a = 2 * math.pi * i / 10
            p0 = Vector((0, y + math.cos(a) * 0.05, z + math.sin(a) * 0.05))
            p1 = Vector((0, y + math.cos(a + 0.08) * ri, z + math.sin(a + 0.08) * ri))
            P.append(tube(f"{name}_sp{i}", [p0, p0.lerp(p1, 0.5), p1], [0.012, 0.009, 0.011], M["rim"], res=4, ow=0.5))
    elif style == "wire":
        it = []
        for i in range(36):
            a = 2 * math.pi * i / 36
            side = 0.035 if i % 2 else -0.035
            lean = 0.55 if (i // 2) % 2 else -0.55
            p0 = Vector((side, y + math.cos(a) * 0.048, z + math.sin(a) * 0.048))
            p1 = Vector((side * 0.25, y + math.cos(a + lean) * ri, z + math.sin(a + lean) * ri))
            it.append((p0, p1))
        bm = bmesh.new()
        for p0, p1 in it:
            v = p1 - p0
            M4 = Matrix.Translation((p0 + p1) / 2) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=0.0022, radius2=0.0022, depth=v.length, matrix=M4)
        me = bpy.data.meshes.new(name + "_wire")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name + "_wire", me)
        T.link(o)
        me.materials.append(M["chrome"])
        o["no_outline"] = True
        P.append(o)
    # brakes
    dr = disc_r or R * 0.52
    for sx in disc_sides:
        P += disc(f"{name}_disc{sx}", y, z, dr, sx * (tw + 0.012), M["disc"], M["carrier"], holes=dr > 0.12)
        if caliper_mat:
            cy, cz = y + dr * 0.2, z + dr * 0.82
            cal = body(f"{name}_cal{sx}", [(cy - 0.06, cz - 0.03), (cy + 0.05, cz - 0.04), (cy + 0.06, cz + 0.02), (cy - 0.05, cz + 0.035)], 0.034,
                       caliper_mat, rnd=0.008, smooth=2, x0=sx * (tw + 0.02))
            cal["ow"] = 0.6
            P.append(cal)
            P.append(bolts(f"{name}_calb{sx}", (sx * (tw + 0.038), cy, cz), 0.032, 2, 0.006, M["chrome"], phase=D(160)))
    return P


def stick(target, mat, y, z, size, side=-1, name="decal", lift=0.0015, tilt=0.0):
    """Place a flat decal (image material) on a body surface by ray-casting from
    the given side (-1 = -X side). Returns the plane or None."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = target.evaluated_get(dg)
    mw = target.matrix_world
    inv = mw.inverted()
    origin = inv @ Vector((side * 2.0, y, z))
    direc = (inv.to_3x3() @ Vector((-side, 0, 0))).normalized()
    ok, loc, nrm, _ = ev.ray_cast(origin, direc)
    if not ok:
        return None
    loc = mw @ loc
    nrm = (mw.to_3x3() @ nrm).normalized()
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc + nrm * lift)
    o = bpy.context.active_object
    o.name = name
    q = nrm.to_track_quat('Z', 'Y')
    o.rotation_euler = q.to_euler()
    o.rotation_euler.rotate_axis('Z', D(90 * -side) + tilt)
    o.data.materials.append(mat)
    o["no_outline"] = True
    return o


def join(objs, name):
    objs = [o for o in objs if o is not None]
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = objs[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    o = vl.objects.active
    o.name = name
    return o


# ------------------------------------------------------------------ livery (material regions)
_LIV = []


def _mix(nt, a, b, fac, blend='MIX', loc=(0, 0)):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = 'RGBA'
    n.blend_type = blend
    n.location = loc
    ins = {i.identifier: i for i in n.inputs}
    for key, v in (("Factor_Float", fac), ("A_Color", a), ("B_Color", b)):
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, ins[key])
        elif isinstance(v, (int, float)):
            ins[key].default_value = v
        else:
            ins[key].default_value = (*v, 1)
    return [o for o in n.outputs if o.identifier == "Result_Color"][0]


def livery(name, base, layers, box, gloss=0.0, rim=1.0):
    """Toon material whose base colour is split into regions by side-view masks.
    base: sRGB colour; layers: [(mask_png, sRGB colour, blend)] applied in order;
    blend 'MIX' paints the colour, 'MULTIPLY' darkens (dirt, panel shading).
    box: (y0, y1, z0, z1) bike-space rectangle the masks cover."""
    m = T.toon(name, base, rim=rim, gloss=gloss)
    nt = m.node_tree
    y0, y1, z0, z1 = box
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-1400, 600)
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = 'MULTIPLY_ADD'
    vm.location = (-1200, 600)
    nt.links.new(tc.outputs["Object"], vm.inputs[0])
    vm.inputs[1].default_value = (0, 1 / (y1 - y0), 1 / (z1 - z0))
    vm.inputs[2].default_value = (0, -y0 / (y1 - y0), -z0 / (z1 - z0))
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-1050, 600)
    nt.links.new(vm.outputs[0], sep.inputs[0])
    com = nt.nodes.new("ShaderNodeCombineXYZ")
    com.location = (-900, 600)
    nt.links.new(sep.outputs["Y"], com.inputs["X"])
    nt.links.new(sep.outputs["Z"], com.inputs["Y"])
    col = T.lin(base)
    cur = None
    # side-facing mask: the regions are painted in side view, so they only apply
    # where the surface faces sideways (|normal.x| > 0.3, soft-free threshold);
    # tops and fronts keep the base colour instead of smeared stripes
    sn = nt.nodes.new("ShaderNodeSeparateXYZ")
    sn.location = (-1050, 300)
    nt.links.new(tc.outputs["Normal"], sn.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = 'ABSOLUTE'
    ab.location = (-900, 300)
    nt.links.new(sn.outputs["X"], ab.inputs[0])
    side = nt.nodes.new("ShaderNodeMath")
    side.operation = 'GREATER_THAN'
    side.inputs[1].default_value = 0.3
    side.location = (-750, 300)
    nt.links.new(ab.outputs[0], side.inputs[0])
    for i, (path, c, blend) in enumerate(layers):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.location = (-750, 600 - i * 260)
        tex.image = bpy.data.images.load(path, check_existing=True)
        tex.image.colorspace_settings.name = 'Non-Color'
        tex.extension = 'CLIP'
        tex.interpolation = 'Linear'
        nt.links.new(com.outputs[0], tex.inputs["Vector"])
        th = nt.nodes.new("ShaderNodeMath")
        th.operation = 'GREATER_THAN'
        th.inputs[1].default_value = 0.5
        th.location = (-500, 600 - i * 260)
        nt.links.new(tex.outputs["Color"], th.inputs[0])
        fac = nt.nodes.new("ShaderNodeMath")
        fac.operation = 'MULTIPLY'
        fac.location = (-420, 600 - i * 260)
        nt.links.new(th.outputs[0], fac.inputs[0])
        nt.links.new(side.outputs[0], fac.inputs[1])
        cur = _mix(nt, cur if cur is not None else col, T.lin(c), fac.outputs[0], blend, loc=(-300, 600 - i * 260))
    tint = nt.nodes.new("ShaderNodeRGB")
    tint.name = "LIVTINT"
    tint.location = (-300, 900)
    sh = _mix(nt, cur, tint.outputs[0], 1.0, 'MULTIPLY', loc=(-100, 700))
    lit = _mix(nt, cur, sh, 1.0, 'SUBTRACT', loc=(100, 500))
    nt.links.new(sh, nt.nodes["SH"].inputs["Color"])
    nt.links.new(lit, nt.nodes["TOON"].inputs["Color"])
    _LIV.append(m)
    _refresh(m)
    return m


def _refresh(m):
    try:
        m.node_tree.nodes["LIVTINT"].outputs[0].default_value = (*T.lin(T.SCENE["shadow_tint"]), 1)
    except ReferenceError:
        pass


if not getattr(T.lights, "_mech_wrapped", False):
    _orig_lights = T.lights

    def _lights(*a, **k):
        _orig_lights(*a, **k)
        for mm in list(_LIV):
            try:
                _refresh(mm)
            except ReferenceError:
                _LIV.remove(mm)
    _lights._mech_wrapped = True
    T.lights = _lights


class Mask:
    """2D canvas in bike side-view space for painting livery masks (PIL)."""

    def __init__(self, box, ppm=900):
        from PIL import Image, ImageDraw
        self.box = box
        y0, y1, z0, z1 = box
        self.w, self.h = int((y1 - y0) * ppm), int((z1 - z0) * ppm)
        self.ppm = ppm
        self.im = Image.new("L", (self.w, self.h), 0)
        self.d = ImageDraw.Draw(self.im)

    def px(self, p):
        y0, y1, z0, z1 = self.box
        return ((p[0] - y0) / (y1 - y0) * self.w, (1 - (p[1] - z0) / (z1 - z0)) * self.h)

    def poly(self, pts, v=255, smooth=0):
        if smooth:
            pts = chaikin(pts, smooth)
        self.d.polygon([self.px(p) for p in pts], fill=v)

    def line(self, pts, w_m, v=255, smooth=0):
        if smooth:
            pts = chaikin(pts, smooth, closed=False)
        self.d.line([self.px(p) for p in pts], fill=v, width=max(1, int(w_m * self.ppm)), joint="curve")

    def circle(self, c, r, v=255, outline=None, w_m=0.004):
        x, y = self.px(c)
        rp = r * self.ppm
        if outline:
            self.d.ellipse([x - rp, y - rp, x + rp, y + rp], outline=v, width=max(1, int(w_m * self.ppm)))
        else:
            self.d.ellipse([x - rp, y - rp, x + rp, y + rp], fill=v)

    def wear(self, sil_polys, amount, seed=0, scratches=0):
        """Chips along the edges of the given silhouettes + random scratches.
        amount 0..1."""
        from PIL import Image, ImageDraw, ImageFilter, ImageChops
        import numpy as np
        if amount <= 0 and not scratches:
            return self
        sil = Image.new("L", (self.w, self.h), 0)
        sd = ImageDraw.Draw(sil)
        for p in sil_polys:
            sd.polygon([self.px(q) for q in p], fill=255)
        k = max(3, int(0.012 * self.ppm) | 1)
        er = sil.filter(ImageFilter.MinFilter(k))
        band = ImageChops.subtract(sil, er)
        rng = np.random.default_rng(seed)
        n = rng.random((self.h // 6 + 1, self.w // 6 + 1))
        nz = Image.fromarray((n * 255).astype(np.uint8)).resize((self.w, self.h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
        thr = int(255 * (1 - amount * 0.55))
        chips = nz.point(lambda v: 255 if v > thr else 0)
        chips = ImageChops.multiply(chips, band.filter(ImageFilter.MaxFilter(5)))
        self.im = ImageChops.lighter(self.im, chips)
        self.d = ImageDraw.Draw(self.im)
        rnd = random.Random(seed)
        bb = [self.px(q) for p in sil_polys for q in p]
        if bb and scratches:
            xs, ys = [b[0] for b in bb], [b[1] for b in bb]
            for _ in range(scratches):
                x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
                ln = rnd.uniform(0.02, 0.12) * self.ppm
                a = rnd.uniform(-0.35, 0.35)
                pts = [(x + math.cos(a) * ln * t, y + math.sin(a) * ln * t + rnd.uniform(-1, 1)) for t in (0, 0.3, 0.6, 1)]
                self.d.line(pts, fill=255, width=rnd.choice([1, 2, 2, 3]))
            self.im = ImageChops.multiply(self.im, sil.filter(ImageFilter.MinFilter(3)))
            self.d = ImageDraw.Draw(self.im)
        return self

    def grow(self, m_):
        from PIL import ImageDraw, ImageFilter
        k = max(3, int(m_ * self.ppm) * 2 + 1)
        self.im = self.im.filter(ImageFilter.MaxFilter(k))
        self.d = ImageDraw.Draw(self.im)
        return self

    def save(self, name):
        os.makedirs(LIV_DIR, exist_ok=True)
        p = os.path.join(LIV_DIR, name + ".png")
        self.im.save(p)
        return p


def flat(name, pts, mat, z=0.0, thick=0.004):
    """Flat polygon lying on the ground (shards, stains, decals on the road)."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z)) for x, y in pts]
    hi = [bm.verts.new((x, y, z + thick)) for x, y in pts]
    bm.faces.new(hi)
    bm.faces.new(lo[::-1])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    return o


# ------------------------------------------------------------------ v3: lofted bodywork (true 3D panels)
def _se(t, e):
    c, s = math.cos(t), math.sin(t)
    return (math.copysign(abs(c) ** (2 / e), c), math.copysign(abs(s) ** (2 / e), s))


def loft(name, stations, mat, n=28, e=2.6, ang=None, grow=0.0, thick=0.0, steps=3, cap=True):
    """Bodywork lofted through cross-sections along Y.
    stations: [(y, zlo, zhi, half_width[, x_centre])] front to back.
    Section = superellipse (e: 2 round ... 4 boxy). ang=(a0, a1) degrees keeps only
    that arc (0 = +X side, 90 = top, 180 = -X, 270 = bottom) -> an open PANEL;
    thick>0 solidifies it. grow offsets outward (decals/lenses that sit on a
    panel). steps: Catmull-Rom samples between stations (smooth plan/profile)."""
    st = [tuple(s) + ((0.0,) if len(s) == 4 else ()) for s in stations]
    # smooth the station table
    if steps > 1 and len(st) > 2:
        sm = []
        for i in range(len(st) - 1):
            p0, p1, p2, p3 = st[max(0, i - 1)], st[i], st[i + 1], st[min(len(st) - 1, i + 2)]
            for k in range(steps):
                u = k / steps
                sm.append(tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
                                for a, b, c, d in zip(p0, p1, p2, p3)))
        sm.append(st[-1])
        st = sm
    if ang:
        a0, a1 = D(ang[0]), D(ang[1])
        ts = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
        closed = False
    else:
        ts = [2 * math.pi * k / n for k in range(n)]
        closed = True
    bm = bmesh.new()
    rings = []
    for y, zlo, zhi, hw, xc in st:
        zc, hz = (zlo + zhi) / 2, max(1e-4, (zhi - zlo) / 2)
        ring = []
        for t in ts:
            cx, sz = _se(t, e)
            ring.append(bm.verts.new((xc + cx * (max(hw, 1e-4) + grow), y, zc + sz * (hz + grow))))
        rings.append(ring)
    m_ = len(ts)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(m_ if closed else m_ - 1):
            j = (i + 1) % m_
            bm.faces.new((a[i], b[i], b[j], a[j]))
    if closed and cap:
        for r in (rings[0], rings[-1][::-1]):
            f = bm.faces.new(r)
            bmesh.ops.poke(bm, faces=[f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    if thick:
        s = o.modifiers.new("thick", 'SOLIDIFY')
        s.thickness = thick
        s.offset = -1.0
    return o


def arc_lathe(name, prof, center, mat, a0, a1, segs=40):
    """Partial revolve around X (fenders that wrap a wheel). prof: [(radius, axial)]
    closed cross-section; a0..a1 degrees (0 = front/-Y, 90 = top, 180 = rear)."""
    cx, cy, cz = center
    bm = bmesh.new()
    rings = []
    for s in range(segs + 1):
        t = D(a0 + (a1 - a0) * s / segs)
        c, si = -math.cos(t), math.sin(t)
        rings.append([bm.verts.new((cx + a, cy + r * c, cz + r * si)) for r, a in prof])
    n = len(prof)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    for r in (rings[0], rings[-1][::-1]):
        if len(set(r)) > 2:
            bm.faces.new(r[:-1] if r[0].co == r[-1].co else r)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    T.link(o)
    me.materials.append(mat)
    return o


def fender_prof(R, gap, w, crown=0.03, t=0.006, skirt=0.0):
    """Cross-section of a fender over a tyre of radius R: domed crown and, for
    classic fenders, deep side skirts reaching down toward the axle."""
    outer, inner_ = [], []
    if skirt:
        outer.append((R + gap - skirt, -w))
    for k in range(13):
        a = D(-90 + 180 * k / 12)
        outer.append((R + gap + crown * math.cos(a), math.sin(a) * w))
    if skirt:
        outer.append((R + gap - skirt, w))
    for r, ax in outer[::-1]:
        inner_.append((r - t, ax * (w - t) / w))
    pts = outer + inner_
    pts.append(pts[0])
    return pts


def hose(name, pts, mat, r=0.0045):
    """Brake hose / cable: smooth tube, thin ink."""
    return tube(name, pts, r, mat, res=8, ow=0.35)


def gauge_texture(kind="tft", path=None):
    """Instrument faces (graphic only, no numbers or text).
    tft: dark screen, sweeping tacho bar into the red, shift lights, bar readouts.
    dial: round analogue face with ticks and a needle."""
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(TEX, exist_ok=True)
    path = path or os.path.join(TEX, f"gauge_{kind}.png")
    S = 512
    im = Image.new("RGBA", (S, S if kind == "dial" else S // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == "tft":
        Wd, Hd = S, S // 2
        d.rounded_rectangle([4, 4, Wd - 4, Hd - 4], radius=28, fill=(10, 12, 20, 255))
        # tacho: arc of segments, lit up to ~80%, last ones red
        cx, cy, r0, r1 = Wd * 0.5, Hd * 1.05, Hd * 0.62, Hd * 0.9
        N = 36
        for k in range(N):
            a0 = math.radians(200 + k * 140 / N)
            a1 = math.radians(200 + (k + 0.7) * 140 / N)
            lit = k < N * 0.82
            col = (255, 60, 70, 255) if k > N * 0.7 else (255, 196, 90, 255) if k > N * 0.5 else (110, 240, 230, 255)
            if not lit:
                col = (40, 44, 60, 255)
            pts = [(cx + math.cos(a0) * r0, cy + math.sin(a0) * r0), (cx + math.cos(a0) * r1, cy + math.sin(a0) * r1),
                   (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1), (cx + math.cos(a1) * r0, cy + math.sin(a1) * r0)]
            d.polygon(pts, fill=col)
        for k in range(6):  # shift lights
            c = (255, 70, 70, 255) if k > 3 else (255, 200, 90, 255)
            d.ellipse([Wd * 0.3 + k * 40, 18, Wd * 0.3 + k * 40 + 22, 40], fill=c)
        for k, w in enumerate((0.55, 0.35, 0.7)):  # readout bars (no digits)
            d.rounded_rectangle([40, Hd - 70 + k * 18, 40 + 150 * w, Hd - 60 + k * 18], radius=4, fill=(150, 230, 255, 255))
        d.rounded_rectangle([Wd * 0.43, Hd * 0.55, Wd * 0.57, Hd * 0.8], radius=10, outline=(150, 230, 255, 255), width=5)
        glow = im.filter(ImageFilter.GaussianBlur(6))
        im = Image.alpha_composite(glow, im)
    else:
        d.ellipse([6, 6, S - 6, S - 6], fill=(232, 226, 210, 255), outline=(30, 30, 34, 255), width=14)
        c = S / 2
        for k in range(41):
            a = math.radians(140 + k * 260 / 40)
            r0 = S * (0.36 if k % 5 else 0.32)
            col = (200, 40, 40, 255) if k > 33 else (20, 20, 24, 255)
            d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0), (c + math.cos(a) * S * 0.42, c + math.sin(a) * S * 0.42)], fill=col, width=6 if k % 5 == 0 else 3)
        a = math.radians(140 + 0.38 * 260)
        d.line([(c, c), (c + math.cos(a) * S * 0.38, c + math.sin(a) * S * 0.38)], fill=(230, 90, 30, 255), width=10)
        d.ellipse([c - 22, c - 22, c + 22, c + 22], fill=(30, 30, 34, 255))
    im.save(path)
    return path
