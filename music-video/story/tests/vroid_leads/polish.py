"""Second pass on the VRoid leads: hand-placed hair clumps, brows, lapels/collars cut in front view and laid on the jacket, boots, headphones.
World axes: the character faces -Y, +X is its left (viewer's right)."""
import math, bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, kdtree
from mathutils.bvhtree import BVHTree
R = math.radians
def world_bvh(o):
    m = o.matrix_world; return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
def obj(name, vs, fs, mat, uv=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    l = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = smooth
        for i in p.loop_indices: l.data[i].uv = uv[me.loops[i].vertex_index] if uv is not None else (.5, .5)
    return o
def hang(o, arm, bone=None, like=None):
    """Bind to one bone, or copy the nearest skin weights from `like`."""
    if bone: o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1, 'REPLACE')
    else:
        kd = kdtree.KDTree(len(like.data.vertices)); mw = like.matrix_world
        for i, v in enumerate(like.data.vertices): kd.insert(mw @ v.co, i)
        kd.balance(); nm = {g.index: g.name for g in like.vertex_groups}
        for v in o.data.vertices:
            acc = {}
            for _, i, d in kd.find_n(o.matrix_world @ v.co, 48):
                for g in like.data.vertices[i].groups:
                    if any(q in nm[g.group] for q in ('Arm', 'Neck', 'Head', 'Hood', 'Hair')): continue
                    acc[nm[g.group]] = acc.get(nm[g.group], 0) + g.weight / (d + .03)
            t = sum(acc.values()) or 1
            for n, w in acc.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index], w / t, 'REPLACE')
    o.parent = arm; o.modifiers.new('arm', 'ARMATURE').object = arm; return o
def clumps(name, items, mat, heads=(), gap=.004, plain=lambda i: False):
    """items: (root, direction, bend, length, width). Flattened tapering locks; UV.y runs root -> tip."""
    vs, fs, uv = [], [], []; N, K = 9, 6; C = Vector((0, .005, 1.62))
    for n_, (root, d, g, L, W) in enumerate(items):
        root, d, g = Vector(root), Vector(d).normalized(), Vector(g); base = len(vs)
        for j in range(N + 1):
            t = j / N; p = root + d * L * t + g * L * t * t
            o_ = p - C; far = max([0] + [(h - C).length for b in heads for h in [b.ray_cast(C, o_.normalized())[0]] if h])
            if far + gap + W * .3 * t > o_.length and p.z > 1.53: p = C + o_.normalized() * (far + gap + W * .3 * t)
            T = (d + g * 2 * t).normalized(); out = (p - C); out = (out - T * out.dot(T)).normalized(); S = T.cross(out).normalized()
            w = W * (min(1, .45 + 2.2 * t)) * (1 - t ** 2.3) + .0002
            for k in range(K):
                a = 2 * math.pi * k / K; vs.append(p + S * w * math.cos(a) + out * w * .34 * math.sin(a)); uv.append((.5, (1 - t) * (.55 if plain(n_) else 1)))
        for j in range(N):
            for k in range(K): a, b = base + j * K + k, base + j * K + (k + 1) % K; fs.append((a, b, b + K, a + K))
    return obj(name, vs, fs, mat, uv)
def him_hair(mat, heads):
    r = np.random.default_rng(11); it = []; C = np.array([0, .008, 1.628]); rad = np.array([.106, .112, .118])
    def pt(az, el): a, e = R(az), R(el); n = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); return C + n * rad, n       # az 0 = face
    for el, n, L, W, lift in ((80, 6, .080, .034, .62), (62, 9, .092, .036, .42), (43, 11, .090, .034, .27), (22, 11, .080, .031, .17), (2, 10, .062, .027, .08)):
        for i in range(n):
            az = -180 + 360 * (i + (.5 if el % 4 else 0)) / n + r.uniform(-7, 7); fr = abs(az)
            if (el < 50 and fr < 58) or (el < 30 and fr < 72): continue
            p, nn = pt(az, el + r.uniform(-4, 4)); down = np.array([nn[0] * .5, nn[1] * .5, -1]); down -= nn * down.dot(nn); down /= np.linalg.norm(down)
            wind = np.array([.22, .12, .05]); it.append((p - nn * .012, nn * lift + down * (1 - lift * .55) + wind * .6, (0, 0, -.40 + r.uniform(-.1, .14)), L * r.uniform(.85, 1.15), W * r.uniform(.85, 1.15)))
    # fringe: thrown forward from the crown, split over his left brow, tips just above the brows
    for x0, x1, L, W in ((-.074, -.098, .098, .018), (-.058, -.074, .094, .019), (-.040, -.052, .092, .020), (-.020, -.028, .088, .020), (-.002, -.006, .090, .018), (.014, .030, .074, .016), (.030, .054, .084, .019), (.050, .076, .092, .019), (.068, .097, .100, .018)):
        root = np.array([x0 * .75, -.066, 1.722 - abs(x0) * .25]); tip = np.array([x1, -.128 + abs(x1) * .42, 1.722 - L * .92]); d = tip - root; d[1] -= .045; it.append((root, d, (0, .32, -.22), np.linalg.norm(d) * .98, W))
    for x, y, dx, dz in ((.02, -.02, .55, .8), (-.01, .0, -.15, 1), (.045, .01, .9, .5), (-.04, -.01, -.6, .75)): it.append(((x, y, 1.735), (dx, -.1, dz), (.3, .1, -.75), .085, .017))       # loose tufts on top
    return clumps('spikes', it, mat, heads)
def her_hair(mat, heads):
    it = []; r = np.random.default_rng(5)
    for s in (-1, 1):       # curtain fringe from a centre part
        for i, (sx, ex, ez, W) in enumerate(((.004, .034, 1.634, .013), (.008, .052, 1.620, .015), (.012, .070, 1.600, .016), (.018, .084, 1.572, .016), (.026, .092, 1.535, .015))):
            root = np.array([s * sx + .003, -.062 + i * .006, 1.733 - i * .001]); tip = np.array([s * ex, -.118 + ex * .55, ez]); d = tip - root; d0 = d + np.array([s * -.012, -.040, .030]); it.append((root, d0, tuple((d - d0) / np.linalg.norm(d0) * 1.0), np.linalg.norm(d0), W))
        for i in range(9):  # loose ends flicking out at the shoulders
            a = R(62 + i * 15); p = np.array([s * math.sin(a) * .098, -math.cos(a) * .088 + .012, 1.545 - r.uniform(0, .02)]); it.append((p, (s * math.sin(a) * .25, -math.cos(a) * .18, -1), (s * math.sin(a) * r.uniform(.15, .5), -math.cos(a) * .2, .05), r.uniform(.07, .095), .015))
    return clumps('locks', it, mat, heads, .006, lambda i: it[i][0][2] < 1.6)
def drape(name, poly, bvh, mat, off, uvbox=None):
    from mathutils.geometry import delaunay_2d_cdt
    P = [Vector(p) for p in poly]; edge = []
    for a, b in zip(P, P[1:] + P[:1]): k = max(1, int((b - a).length / .009)); edge += [a.lerp(b, i / k) for i in range(k)]
    n0 = len(edge); lo = [min(p[i] for p in P) for i in (0, 1)]; hi = [max(p[i] for p in P) for i in (0, 1)]
    inner = [Vector((x, z)) for x in np.arange(lo[0], hi[0], .009) for z in np.arange(lo[1], hi[1], .009)]
    vv, _, ff, *_r = delaunay_2d_cdt(edge + inner, [(i, (i + 1) % n0) for i in range(n0)], [], 1, 1e-6)
    bm = bmesh.new(); bv_ = [bm.verts.new((v.x, 0, v.y)) for v in vv]; [bm.faces.new([bv_[i] for i in f]) for f in ff]
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bm.verts.ensure_lookup_table(); ys = []
    for v in bm.verts:
        h = [bvh.ray_cast(Vector((v.co.x + dx, -.6, v.co.z + dz)), Vector((0, 1, 0)))[0] for dx, dz in ((0, 0), (.01, 0), (-.01, 0), (0, .012), (0, -.012), (.02, -.02), (-.02, -.02))]; h = [q.y for q in h if q and q.y < .02]
        ys.append(min(h) if h else None)
    good = [y for y in ys if y is not None]; m = float(np.mean(good)) if good else -.09
    for v, y in zip(bm.verts, ys): v.co.y = (m if y is None else y) - off
    for _ in range(4): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_y=True, use_axis_x=False, use_axis_z=False)
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); l = me.uv_layers.new(); xs, zs = zip(*poly); b = (min(xs), min(zs), max(xs), max(zs))
    for p in me.polygons:
        p.use_smooth = True
        for i in p.loop_indices: c = me.vertices[me.loops[i].vertex_index].co; l.data[i].uv = ((c.x - b[0]) / (b[2] - b[0]), (c.z - b[1]) / (b[3] - b[1]))
    return o
def ring(path, rad, mat, name, K=10, close=False):
    vs, fs = [], []; n = len(path)
    for j, p in enumerate(path):
        p = Vector(p); T = (Vector(path[(j + 1) % n if close else min(j + 1, n - 1)]) - Vector(path[j - 1 if close or j else 0])).normalized(); A = T.cross(Vector((0, .3, 1))).normalized(); B = T.cross(A); r = rad[j] if hasattr(rad, '__len__') else rad
        for k in range(K): a = 2 * math.pi * k / K; vs.append(p + (A * math.cos(a) + B * math.sin(a)) * r)
    for j in range(n if close else n - 1):
        for k in range(K): a, b = j * K + k, j * K + (k + 1) % K; c = ((j + 1) % n) * K; fs.append((a, b, c + (k + 1) % K, c + k))
    if not close: fs += [tuple(range(K))[::-1], tuple(range((n - 1) * K, n * K))]
    o = obj(name, vs, fs, mat); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def loft(name, rows, mat, K=20):
    """rows: (cx, cy, z, rx, ry) bottom to top."""
    vs = [(cx + rx * math.cos(2 * math.pi * k / K), cy + ry * math.sin(2 * math.pi * k / K), z) for cx, cy, z, rx, ry in rows for k in range(K)]; fs = [(j * K + k, j * K + (k + 1) % K, (j + 1) * K + (k + 1) % K, (j + 1) * K + k) for j in range(len(rows) - 1) for k in range(K)]; return obj(name, vs, fs, mat)

def grow(poly, w):
    """Offset a polygon outwards: the ink edge behind a lapel."""
    P = [Vector(p) for p in poly]; A = sum(a.x * b.y - b.x * a.y for a, b in zip(P, P[1:] + P[:1])); s = 1 if A > 0 else -1; out = []
    for i, p in enumerate(P):
        a, b = (p - P[i - 1]).normalized(), (P[(i + 1) % len(P)] - p).normalized(); n = (Vector((a.y, -a.x)) + Vector((b.y, -b.x))) * s; n = n.normalized() * w * min(2.2, 1 / max(.35, n.length / 2)); out.append((p.x + n.x, p.y + n.y))
    return out
