"""Sculpted anime hair: scalp cap + layered locks that leave the whorl, hug the skull, then break free. World axes, face at -Y."""
import math, numpy as np, bpy
from mathutils import Vector
import polish as Q
R = math.radians; DATA = {}; RINGS = {}
class Head:
    def __init__(s, C, rad, whorl, bvh, tuck=0., side=0.):
        s.side = side
        s.tuck = tuck
        s._i(C, rad, whorl, bvh)
    def _i(s, C, rad, whorl, bvh): s.C, s.r, s.bvh = np.array(C, float), np.array(rad, float), bvh; w = np.array(whorl, float); s.w = w / np.linalg.norm(w); f = np.array([0, -1, 0.]); f -= s.w * f.dot(s.w); s.f = f / np.linalg.norm(f); s.l = np.cross(s.f, s.w) * -1
    def nrm(s, p): n = (p - s.C) / s.r ** 2; return n / np.linalg.norm(n)
    def path(s, az, zend, ds=.004, maxn=140):
        """Walk down a meridian from the whorl; past the widest point hair just hangs. az 0 = face, + = its left."""
        a = R(az); T = s.f * math.cos(a) + s.l * math.sin(a); p = s.C + s.w / np.linalg.norm(s.w / s.r); out = [p]
        for _ in range(maxn):
            n = s.nrm(p); d = T - n * T.dot(n); d -= 0
            ax = np.cross(s.w, T); d = np.cross(ax, n); d /= np.linalg.norm(d) + 1e-9; d = d if d.dot(T - s.w * .8) > 0 else -d
            if n[2] < .06: k_ = s.tuck * min(1, max(0, (n[1] + .15) * 2)) * min(1, max(0, (1.625 - p[2]) / .04)); k2 = s.side * min(1, max(0, (1.64 - p[2]) / .03)) * min(1, max(0, (p[2] - 1.49) / .03)); d = np.array([-n[0] * (k_ * .7 + k2), -n[1] * (k_ + k2 * .5), -1.]); d /= np.linalg.norm(d)
            q = p + d * ds
            if n[2] >= .06: v = (q - s.C); q = s.C + v / np.linalg.norm(v / s.r)
            p = q; out.append(p)
            if p[2] <= zend: break
        return np.array(out)
    def hug(s, p, gap):
        """Lay a point on the skin itself (the scalp cap must not stand off the nape)."""
        v = p - s.C; u = v / np.linalg.norm(v); h = s.bvh.ray_cast(Vector(s.C), Vector(u))[0]
        return s.C + u * ((np.array(h) - s.C).dot(u) + gap) if h else p
    def gap(s, p):
        """Clearance this point already has from the skin, kept between 1 and 7 mm."""
        for g in (.007, .005, .003):
            if np.linalg.norm(np.array(s.clear(p, g)) - p) < 1e-5: return g
        return .003
    def clear(s, p, gap):
        if p[2] < 1.50: return p
        v = p - s.C; L = np.linalg.norm(v); u = v / L; h = s.bvh.ray_cast(Vector(s.C), Vector(u))[0]; m = (np.array(h) - s.C).dot(u) + gap if h else 0; return s.C + u * max(L, m)
def lock(hd, az0, az1, s0, zend, W, base=.004, lift=.0, flick=(0, 0, 0), wave=0, ph=0, N=16, ease=1.5):
    """Centreline samples and widths of one lock. s0 = fraction of the path where the root sits."""
    P0 = [hd.path(az0 + (az1 - az0) * k / 6, zend) for k in range(7)]; pts = []
    for j in range(N + 1):
        t = j / N; q = t ** ease * 6; i = min(5, int(q)); f = q - i; u = s0 + (1 - s0) * t
        g = lambda P: P[min(len(P) - 1, int(u * (len(P) - 1)))] * (1 - (u * (len(P) - 1)) % 1) + P[min(len(P) - 1, int(u * (len(P) - 1)) + 1)] * ((u * (len(P) - 1)) % 1)
        p = g(P0[i]) * (1 - f) + g(P0[i + 1]) * f; n = hd.nrm(p); n2 = n.copy(); n2[2] = max(n2[2], 0) if p[2] < hd.C[2] else n2[2]
        bump = math.sin(math.pi * min(1, t * 1.25)) ; p = p + n2 * (base + lift * bump) + np.array(flick) * max(0, t - .45) ** 2 * 3.3
        if wave: s_ = np.cross(n, [0, 0, 1]); s_ /= np.linalg.norm(s_) + 1e-6; p = p + (s_ * math.sin(ph + t * 7.5) + n2 * .5 * math.cos(ph + t * 7.5)) * wave * t
        pts.append(hd.clear(p, base * .8 + .002))
    return pts, W
def build(name, hd, locks, mat):
    vs, fs, uv, wt = [], [], [], []; K = 8
    for pts, W in locks:
        n_ = len(pts) - 1; b = len(vs); jit = math.sin(len(vs) * 12.9898) * 5.5; P = [Vector(p) for p in pts]
        for j, p in enumerate(P):
            t = j / n_; T = (P[min(n_, j + 1)] - P[max(0, j - 1)]).normalized(); o = Vector(hd.nrm(np.array(p))); o = (o - T * o.dot(T)).normalized(); S = T.cross(o)
            w = W * min(1, .55 + 1.9 * t) * (max(0, 1 - t ** 2.6)) ** .9 + .00015; v = Vector(p) - Vector(hd.C); el = math.degrees(math.asin(max(-1, min(1, v.z / v.length))))
            for k in range(K): a = 2 * math.pi * k / K; c, s_ = math.cos(a), math.sin(a); vs.append(p + S * w * c + o * w * (.42 if s_ > 0 else .12) * s_); uv.append(((c + 1) / 2, (el + jit + 90) / 180)); wt.append(max(.05, min(1, (1 - t) * 3.2)))
        for j in range(n_):
            for k in range(K): x, y = b + j * K + k, b + j * K + (k + 1) % K; fs.append((x, y, y + K, x + K))
    o = Q.obj(name, vs, fs, mat, uv); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); g = o.vertex_groups.new(name='inkw'); [g.add([i], w, 'REPLACE') for i, w in enumerate(wt)]; return o
def cap(hd, line, mat):
    vs, fs, uv = [], [], []; A, S = 72, 22
    for i in range(A):
        P = hd.path(-180 + 360 * i / A, line(-180 + 360 * i / A))
        for j in range(S + 1): p = P[int(j / S * (len(P) - 1))]; p = hd.hug(p, .004); v = p - hd.C; vs.append(p); uv.append((.5, .30))
    for i in range(A):
        for j in range(S): a, b = i * (S + 1) + j, ((i + 1) % A) * (S + 1) + j; fs.append((a, b, b + 1, a + 1))
    o = Q.obj('cap', vs, fs, mat, uv); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def interp(a, tab): a = abs(a); return float(np.interp(a, [t[0] for t in tab], [t[1] for t in tab]))
def him(bvh, mat):
    hd = Head((0, .006, 1.632), (.102, .116, .121), (.10, .42, .9), bvh, .62); r = np.random.default_rng(4); L = []
    line = lambda a: interp(a, [(0, 1.692), (40, 1.686), (62, 1.655), (76, 1.600), (90, 1.615), (112, 1.585), (140, 1.545), (180, 1.535)])
    end = lambda a: interp(a, [(0, 1.655), (40, 1.655), (58, 1.625), (75, 1.592), (92, 1.605), (115, 1.565), (145, 1.528), (180, 1.518)])
    for i in range(24):             # under layer: tight to the skull, defines the hairline
        a = -180 + 15 * i + 7
        if abs(a) > 48: L.append(lock(hd, a - 6, a + 4, .42, end(a) + r.uniform(-.006, .008), .021, .004, .004, (0, .004, 0)))
    for i in range(17):             # middle layer: volume, tips kick back with the wind
        a = -180 + 360 * i / 17 + r.uniform(-4, 4)
        if abs(a) > 42: L.append(lock(hd, a - 10, a + 9 * np.sign(a), .20, end(a) + r.uniform(.018, .040), .028, .010, .018, (math.sin(R(a)) * .030, .010 - math.cos(R(a)) * .026, .006)))
    for a, da, z, W, fl in ((-150, 14, 1.622, .031, (-.020, .046, .010)), (-112, 16, 1.650, .031, (-.044, .030, .008)), (-80, 10, 1.655, .028, (-.048, .010, .004)), (160, -12, 1.628, .031, (.018, .050, .010)), (118, -14, 1.645, .031, (.048, .034, .010)), (82, -8, 1.652, .028, (.052, .014, .008)), (180, 8, 1.655, .032, (.004, .054, .018)),
                            (-128, 6, 1.678, .024, (-.044, .044, .022)), (138, -6, 1.680, .024, (.044, .050, .024)), (-95, 6, 1.690, .022, (-.054, .014, .018)), (100, -6, 1.690, .022, (.060, .020, .020)), (170, 6, 1.690, .024, (.0, .060, .030)), (-58, 10, 1.700, .024, (-.046, .0, .030)), (62, -10, 1.700, .024, (.052, .006, .032)), (-25, 14, 1.722, .021, (-.022, -.012, .040)), (150, -10, 1.712, .022, (.026, .048, .040)), (-140, 10, 1.712, .022, (-.030, .046, .038))):
        L.append(lock(hd, a - da, a, .06, z, W, .014, .024, fl))
    # fringe, thrown from the crown to his right: big locks first, thin strays last
    for a0, a1, z, W, li, fl in ((-10, -60, 1.606, .024, .018, (-.022, -.002, 0)), (-8, -44, 1.618, .024, .021, (-.016, -.008, 0)), (-3, -27, 1.624, .024, .023, (-.012, -.012, 0)), (3, -10, 1.622, .023, .024, (-.010, -.012, 0)), (9, 6, 1.632, .021, .024, (.004, -.012, 0)), (16, 21, 1.640, .019, .023, (.012, -.010, .002)), (20, 38, 1.624, .023, .021, (.018, -.008, 0)), (28, 58, 1.604, .024, .018, (.022, -.002, 0)),
                                 (-4, -35, 1.610, .010, .025, (-.014, -.010, 0)), (2, -18, 1.612, .010, .027, (-.012, -.012, 0)), (6, -2, 1.616, .008, .027, (-.006, -.012, 0)), (17, 30, 1.618, .009, .025, (.014, -.010, 0))): L.append(lock(hd, a0, a1, .10, z, W, .009, li, fl, ease=1.2))
    for a0, a1, z, W, fl in ((-60, -40, 1.728, .019, (-.030, -.004, .046)), (30, 52, 1.728, .019, (.050, .0, .036)), (-10, 14, 1.738, .013, (.030, -.006, .040)), (150, 140, 1.725, .018, (.030, .030, .045)), (-150, -160, 1.720, .018, (-.022, .036, .040))): L.append(lock(hd, a0, a1, .02, z, W, .010, .014, fl))       # crown tufts
    o = build('hair', hd, L, mat); DATA['him'] = (hd, L); return hd, o, cap(hd, line, mat)
def her(bvh, mat):
    hd = Head((0, .006, 1.632), (.095, .110, .118), (.05, -.02, 1), bvh, .22, .30); r = np.random.default_rng(8); L = []
    line = lambda a: interp(a, [(0, 1.704), (35, 1.696), (60, 1.668), (80, 1.625), (95, 1.610), (120, 1.560), (180, 1.530)])
    for lay, n, W, base, zz in ((0, 18, .027, .004, 1.448), (1, 16, .028, .010, 1.472), (2, 11, .024, .017, 1.505)):       # long layers to the collar
        for i in range(n):
            a = -180 + 360 * (i + .5 * lay) / n + r.uniform(-3, 3)
            if abs(a) < (50, 42, 66)[lay]: continue
            s = np.sign(a); back = abs(a) > 120; q_ = (.026, .038, .050)[lay] * r.uniform(.6, 1.2); fl = (math.sin(R(a)) * q_, -math.cos(R(a)) * q_ * (1 if back else .4), .006 + .006 * lay); L.append(lock(hd, a, a + s * r.uniform(2, 9), .04, zz + r.uniform(-.026, .020), W, base, .005 + .003 * lay, fl, .010, r.uniform(0, 6.3), 24))
    for s in (-1, 1):               # curtain fringe and face-framing locks from the part
        for a0, a1, z, W, li, fl in ((10, 60, 1.535, .023, .014, (.016, .002, .002)), (8, 50, 1.578, .023, .017, (.018, -.002, .002)), (6, 39, 1.604, .021, .020, (.016, -.006, .002)), (4, 27, 1.620, .018, .022, (.012, -.008, 0)), (2, 15, 1.640, .013, .023, (.008, -.008, 0)), (3, 21, 1.612, .007, .025, (.010, -.010, 0)), (5, 33, 1.590, .008, .024, (.014, -.008, 0)), (12, 68, 1.475, .020, .013, (.014, -.004, .004)), (11, 58, 1.500, .009, .020, (.004, -.008, 0))):
            z += .006 * (s > 0); L.append(lock(hd, 3 + s * a0, 3 + s * a1, .04, z, W, .010, li, (s * fl[0], fl[1], fl[2]), .004 if z < 1.58 else 0, s, 20, 1.0))
        L.append(lock(hd, s * 100, s * 112, .10, 1.440, .010, .020, .012, (s * .040, .020, .010), .008, 2 + s, 22))        # wind stray
    o = build('hair', hd, L, mat); DATA['her'] = (hd, L); return hd, o, cap(hd, line, mat)
def texture(cols):
    """u across the lock, v = elevation on the head. One zigzag shine band (angel ring)."""
    base, dark, shine = [np.array(c, float) for c in cols]; H, W = 1024, 128; el = 90 - 180 * (np.arange(H)[:, None] + .5) / H; u = np.arange(W)[None] / W; tri = 1 - np.abs(2 * u - 1)
    m = np.zeros((H, W), bool)
    for c0, wd, mid, h in ((.20, .05, 45, 5), (.30, .06, 46, 8), (.41, .035, 44, 5), (.52, .075, 46, 9.5), (.63, .04, 45, 6), (.72, .06, 46, 7.5), (.82, .04, 44, 4)):
        k = np.clip(1 - np.abs(el - mid) / h, 0, 1); m |= np.abs(u - c0 - .004 * (el - mid)) < wd * k ** .55 * .8
    m = m[..., None]; m2 = m & False
    g = np.clip((el + 10) / -45, 0, 1)[..., None]; c = base * (1 - g) + dark * g; c = np.broadcast_to(c, (H, W, 3)); return np.where(m | m2, shine, c)

class Physics:
    """Each lock is a chain of points: root held by the head, the rest swings (Verlet), keeps its length, springs back to its
    sculpted shape and slides off the skull. Runs in world space; writes the mesh back in the head's rest space."""
    def __init__(s, who, obj, arm, stiff=None, tip=None, drag=.93, seed=1):
        stiff = stiff or dict(him=.22, her=.10)[who]; tip = tip or dict(him=.045, her=.018)[who]
        s.hd, L = DATA[who]; s.o, s.arm, s.who = obj, arm, who; s.K = 8; s.n = [len(p) for p, _ in L]; s.W = [w for _, w in L]; s.rest = np.concatenate([np.array(p) for p, _ in L]); s.st = np.cumsum([0] + s.n); s.t = np.concatenate([np.linspace(0, 1, n) for n in s.n])
        free = np.clip((s.t - .30) / .70, 0, 1); s.k = np.where(free <= 0, 1, stiff * (1 - free) ** 1.6 + tip); s.k[free <= 0] = 1; s.free = free; s.drag = drag; s.seg = np.linalg.norm(np.diff(s.rest, axis=0), axis=1); s.brk = np.zeros(len(s.seg), bool); s.brk[s.st[1:-1] - 1] = True
        s.pb = arm.pose.bones['J_Bip_C_Head']; s.rb = np.array(arm.data.bones['J_Bip_C_Head'].matrix_local); s.x = s.v0 = None; r = np.random.default_rng(seed); s.ph = np.repeat(r.uniform(0, 6.28, len(L)), s.n); s.time = 0.; s.w0 = np.repeat(np.array(s.W), s.n)
        s.lim = np.minimum(1, np.linalg.norm((s.rest - s.hd.C) / (s.hd.r + .003 + s.w0[:, None] * .10), axis=1) - .004); s.nk = np.minimum(.060, np.hypot(s.rest[:, 0], s.rest[:, 1] - .012) - .001)
        top = np.repeat(np.array([np.array(p)[-1, 2] for p, _ in L]) > (1.70 if who == 'him' else 9), s.n) & (s.free > 0); s.k[top] = np.clip(s.k[top] * 4, 0, .5)      # crown tufts: short and springy, they must not flip
        s.gap = np.array([s.hd.gap(p) for p in s.rest])
        s.sm = dict(him=8, her=3)[who]
        s.dep = [np.array([a + j for a, n in zip(s.st[:-1], s.n) if n > j]) for j in range(1, max(s.n))]; s.end = np.zeros(len(s.rest), bool); s.end[s.st[1:] - 1] = True
    def smooth(s, d, it):
        """Bending: neighbours along a lock share their displacement, so a lock curves instead of crinkling."""
        for _ in range(it):
            up = np.roll(d, 1, 0); dn = np.roll(d, -1, 0); dn[s.end] = 2 * d[s.end] - up[s.end]; q = .25 * up + .5 * d + .25 * dn; q[s.free <= 0] = d[s.free <= 0]; d = q
        return d
    def length(s, x):
        for i in s.dep:
            i = i[s.free[i] > 0]
            if len(i): v = x[i] - x[i - 1]; x[i] = x[i - 1] + v * (s.seg[i - 1] / (np.linalg.norm(v, axis=1) + 1e-9))[:, None]
        return x
    def M(s): bpy.context.view_layer.update(); return np.array(s.arm.matrix_world) @ np.array(s.pb.matrix) @ np.linalg.inv(s.rb)
    def step(s, wind=(0, 0, 0), dt=1 / 24, sub=4, gust=.35):
        """wind in m/s: the air's speed past the head (world axes)."""
        M1 = s.M(); M0 = getattr(s, 'last', M1); s.last = M1; h = dt / sub; tf = lambda M, p: p @ M[:3, :3].T + M[:3, 3]
        if s.x is None: s.x = tf(M1, s.rest); s.p = s.x.copy()
        wind = np.array(wind, float)
        for q in range(sub):
            s.time += h; a = (q + 1) / sub; M = M0 * (1 - a) + M1 * a; T = tf(M, s.rest); vel = (s.x - s.p) * s.drag ** (h * 60)
            gu = 1 + gust * (np.sin(s.time * 5.1 + s.ph) * .6 + np.sin(s.time * 11.7 + s.ph * 2.3 + s.t * 4) * .4); side = np.stack([np.sin(s.time * 7.3 + s.ph * 1.7), np.cos(s.time * 6.1 + s.ph), np.sin(s.time * 8.9 + s.ph * .6)], 1) * np.linalg.norm(wind) * .16
            rel = wind * gu[:, None] + side - vel / h * .5; acc = rel * (2.6 * s.free ** 1.2)[:, None] + np.array([0, 0, -1.6]) * s.free[:, None]; nw = (s.x - (M[:3, :3] @ s.hd.C + M[:3, 3])); nw /= np.linalg.norm(nw, axis=1)[:, None] + 1e-9; into = np.minimum(0, (acc * nw).sum(1)); acc -= nw * (into * .95)[:, None]      # wind slides along the skull, it can't press hair into the face
            s.p, nx = s.x, s.x + vel + acc * h * h; nx += (T - nx) * (s.k * 1.0)[:, None]; fx = s.free <= 0; nx[fx] = T[fx]
            nx = s.length(T + s.smooth(nx - T, s.sm))
            Mi = np.linalg.inv(M); y = tf(Mi, nx); u = (y - s.hd.C) / (s.hd.r + .003 + s.w0[:, None] * .10); R_ = np.linalg.norm(u, axis=1); ins = (R_ < s.lim) & ~fx & (y[:, 2] > 1.50); y[ins] = s.hd.C + (y[ins] - s.hd.C) * (s.lim[ins] / R_[ins])[:, None]
            nk = (y[:, 2] <= 1.56) & ~fx; rr = np.hypot(y[:, 0], y[:, 1] - .012) + 1e-9; hit = nk & (rr < s.nk); y[hit, 0] *= s.nk[hit] / rr[hit]; y[hit, 1] = .012 + (y[hit, 1] - .012) * s.nk[hit] / rr[hit]; s.x = s.length(T + s.smooth(tf(M, y) - T, s.sm))
        y = tf(np.linalg.inv(M1), s.x); fr = np.where((s.free > 0) & (y[:, 2] > 1.54))[0]
        for i in fr: y[i] = s.hd.clear(y[i], s.gap[i])
        s.write(y)
    def frames(s, pts):
        T = np.empty_like(pts)
        for i in range(len(s.W)): a, b = s.st[i], s.st[i + 1]; T[a:b] = np.gradient(pts[a:b], axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; n = (pts - s.hd.C) / s.hd.r ** 2; n -= T * (n * T).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; return np.stack([T, n, np.cross(T, n)], 1)
    def write(s, pts):
        """Carry every ring of the artist's lock with its centreline."""
        if not hasattr(s, 'off'): s.off = np.einsum('pij,pkj->pki', s.frames(s.rest), RINGS[s.who] - s.rest[:, None])
        s.o.data.vertices.foreach_set('co', (pts[:, None] + np.einsum('pki,pij->pkj', s.off, s.frames(pts))).astype(np.float32).ravel()); s.o.data.update()
