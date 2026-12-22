"""Hair for the leads from artist-made CC0 VRoid locks (src/*.npz, see donor_extract.py), trimmed and shaped to the user's drawings.
Each lock is a centreline plus a cross-section per ring, so hair.Physics can move it. K = 8 points per ring."""
import math, numpy as np
import polish as Q, hair as Hr
H = Q.__file__.rsplit('/', 1)[0]; K = 8
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def load(name):
    d = np.load(f'{H}/src/{name}.npz'); e = np.cumsum([0, *d['n']]); return [d['p'][a:b].copy() for a, b in zip(e[:-1], e[1:])]
def ring8(r):
    """4 points (left, front, right, back) -> 8 on two parabolas."""
    l, f, t, b = [r[:, i] for i in range(4)]; q = lambda m, s: l * (.5 * (1 - s) * (1 - 2 * s)) * 1. + 0 if False else l * (1 - s) * (1 - 2 * s) + m * 4 * s * (1 - s) + t * s * (2 * s - 1)
    return np.stack([l, q(f, .22), f, q(f, .78), t, q(b, .78), b, q(b, .22)], 1)
def trim(r, k, start=.35):
    """Shorten a lock to a fraction of its length by re-sampling; the taper to the tip is kept."""
    n = len(r); c = r.mean(1, keepdims=True); o = r - c; t = np.linspace(0, 1, n); u = t * k; ix = u * (n - 1); a = np.clip(ix.astype(int), 0, n - 2); f = (ix - a)[:, None, None]
    c2 = c[a] * (1 - f) + c[a + 1] * f; o2 = o[a] * (1 - f) + o[a + 1] * f; tip = np.linalg.norm(o, axis=(1, 2)) + 1e-9; now = np.linalg.norm(o2, axis=(1, 2)) + 1e-9; m = np.minimum(1, tip / now); m = np.where(t < start, 1, m); return c2 + o2 * m[:, None, None]
def bend(r, d, p=2.):
    t = np.linspace(0, 1, len(r))[:, None, None]; return r + np.array(d, float) * t ** p
def wide(r, k): c = r.mean(1, keepdims=True); return c + (r - c) * k
def finish(who, L, hd, mat, C):
    V, F, U, W, cen = [], [], [], [], []; b = 0; rnd = np.random.default_rng(3)
    for r in L:
        r = r + C; c = r.mean(1)
        for j in range(len(r)):         # keep off the skin
            q = np.array(hd.clear(c[j], .004)); r[j] += q - c[j]
        c = r.mean(1); q = ring8(r); n = len(q); V.append(q.reshape(-1, 3)); cen.append((c, float(np.linalg.norm(r[:, 0] - r[:, 2], axis=1).max() / 2)))
        d = c - hd.C; el = np.degrees(np.arcsin(np.clip(d[:, 2] / np.linalg.norm(d, axis=1), -1, 1))) + rnd.uniform(-5, 5); col = rnd.integers(0, 4); t = np.linspace(0, 1, n)
        for j in range(n):
            for k in range(K): U.append(((col + .02 + .96 * (0, .22, .5, .78, 1, .78, .5, .22)[k]) / 4, (el[j] + 90) / 180)); W.append(max(.10, min(1, (1 - t[j]) * 3)))
        for j in range(n - 1):
            for k in range(K): x, y = b + j * K + k, b + j * K + (k + 1) % K; F.append((x, y, y + K, x + K))
        F += [tuple(range(b + K - 1, b - 1, -1)), tuple(range(b + (n - 1) * K, b + n * K))]; b += n * K
    V = np.concatenate(V); o = Q.obj('hair', V, F, mat, U); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); g = o.vertex_groups.new(name='inkw'); [g.add([i], w, 'REPLACE') for i, w in enumerate(W)]
    Hr.DATA[who] = (hd, cen); Hr.RINGS[who] = V.reshape(-1, K, 3); return o
def him(bvh, mat, C):
    hd = Hr.Head((0, .006, 1.632), (.102, .116, .121), (.10, .42, .9), bvh, .62); L = []
    src = load('fumiriya'); g = np.array([.618]); up = lambda i: (i * .618) % 1
    for i, r in enumerate(src):
        c = r.mean(1); tip, root = c[-1], c[0]
        if root[2] < .06 or i == 82 or (tip[1] < .012 and abs(tip[0]) > .05 and tip[2] < .052): continue      # hidden underside, forelock ball, long sideburns
        out = np.array([tip[0], tip[1], 0]) / (np.hypot(tip[0], tip[1]) + 1e-9)
        if root[2] < .13: L.append(trim(r, .82)); continue                     # nape
        if tip[1] < -.045:                                                     # fringe: brow length, thrown to his right
            r = bend(trim(r, (.86 if abs(tip[0]) < .07 else .88) - .12 * up(i)), (-.016 - .010 * up(i), -.008, .004)); L.append(r); continue
        r = trim(r, .80 + .14 * up(i)); lift = np.sin(np.linspace(0, 1, len(r)) * math.pi)[:, None, None] * (out * .006 + [0, 0, .010]); r = r + lift
        L.append(bend(r, out * (.014 + .030 * up(i)) + [0, 0, .004 + .026 * up(i * 3 + 1)], 3.2))     # loose volume, tips flick out
    # curved tufts that break the outline: artist locks cut short and swept up and over
    for i, k, d in ((16, .62, (.018, -.010, .060)), (13, .55, (-.030, -.012, .052)), (17, .60, (.052, -.012, .046)), (9, .62, (-.046, .000, .040)), (12, .62, (.050, .010, .040)), (21, .66, (-.010, .030, .056)), (19, .58, (.030, .040, .050)), (5, .50, (-.050, -.004, .034)), (10, .50, (.050, -.010, .036)), (4, .42, (-.030, -.022, .034))):
        L.append(wide(bend(trim(src[i], k) + [0, 0, .004], d, 2.4), .82))
    line = lambda a: Hr.interp(a, [(0, 1.700), (40, 1.694), (62, 1.665), (76, 1.606), (90, 1.622), (112, 1.590), (140, 1.545), (180, 1.535)])
    return hd, finish('him', L, hd, mat, C), Hr.cap(hd, line, mat)
def her(bvh, mat, C):
    hd = Hr.Head((0, .006, 1.632), (.095, .110, .118), (.05, -.02, 1), bvh, .22, .30); L = []; i = 0
    for r in load('avf'):               # airy fringe, opened at a part
        c = r.mean(1); tip = c[-1]
        if tip[1] < -.045 and tip[2] < .10 and tip[2] > .03: s = np.sign(tip[0] - .004); mid = 1 - ss(abs(tip[0]), .02, .09); L.append(bend(r, (s * .034 * mid, .004, .004 * mid), 1.3))
    for r in load('shino'):             # long side and back locks, cut to the collar, loose wave
        r = r + np.array([0, -.010, .003]) * (1 - ss(np.linspace(0, 1, len(r)), .0, .30))[:, None, None]; c = r.mean(1); tip = c[-1]; i += 1
        if tip[2] > .02 or len(r) < 20: continue
        want = -.070 - .035 * ((i * .618) % 1) - (.01 if tip[1] < 0 else 0); k = 1.
        for k in np.linspace(1, .4, 61):
            if c[int(k * (len(c) - 1))][2] >= want: break
        r = trim(r, k); n = len(r); t = np.linspace(0, 1, n); ph = i * 2.4; d = r.mean(1); out = d * [1, 1, 0]; out /= np.linalg.norm(out, axis=1)[:, None] + 1e-9; side = np.stack([-out[:, 1], out[:, 0], 0 * t], 1)
        A = ss(t, .35, 1); wv = np.sin(t * 9 + ph); r = r + (side * (.010 * A * wv)[:, None] + out * (.006 * A * np.cos(t * 8 + ph) + .022 * ss(t, .72, 1) * ((i * .37) % 1) - .012 * A)[:, None])[:, None]; L.append(r)
    line = lambda a: Hr.interp(a, [(0, 1.704), (35, 1.696), (60, 1.668), (80, 1.625), (95, 1.610), (120, 1.560), (180, 1.530)])
    return hd, finish('her', L, hd, mat, C), Hr.cap(hd, line, mat)
def texture(cols):
    """Four columns, one per lock type: brushed highlights of different size, one lock in four stays plain. v = elevation."""
    base, dark, shine = [np.array(c, float) for c in cols]; Hh, Ww = 1024, 512; el = 90 - 180 * (np.arange(Hh)[:, None] + .5) / Hh; u = np.arange(Ww)[None] / Ww * 4; m = np.zeros((Hh, Ww), bool)
    for c, S in ((0, ((.34, .11, 42, 10), (.60, .08, 38, 7))), (1, ((.55, .15, 44, 12), (.27, .05, 40, 6))), (2, ((.42, .07, 40, 8),))):
        for x, w, mid, h in S:
            k = np.clip(1 - np.abs(el - mid) / h, 0, 1); m |= np.abs(u - c - x - .006 * (el - mid)) < w * k ** .8
    g = np.clip((el - 15) / -50, 0, 1)[..., None]; q = np.broadcast_to(base * (1 - g) + dark * g, (Hh, Ww, 3)).copy(); f = np.abs((u % 1) - .5); q *= (1 - .10 * ((np.abs(f - .27) < .012) & (el < 60)))[..., None]; return np.where(m[..., None], shine, q)
