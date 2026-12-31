"""Drawn leads, richer: 24 pictures a second, overlapping motion, brows, micro eye moves, form shading that follows the light, loose
strands, petals, wet road, breathing camera. python3 act2.py FIRST LAST | - - 10,50 -> out/g_###.png  (0-95 HIM, 96-191 HER, 192-287 both)"""
import sys, os, cv2, numpy as np
import act as A
from act import ss, g2, W, H, S, FACE, ld, grid, hairmask, eyes
sp = lambda t, k=5., w=7.: 0. if t <= 0 else float(1 - np.exp(-k * t) * (np.cos(w * t) + k / w * np.sin(w * t)))      # moves, goes a little past, settles
keys = lambda t, *kv: float(sum(v * sp(t - at) for at, v in kv))                                                       # sum of settling moves
dart = lambda t, *kv: float(np.interp(t, *zip(*[(a, b) for at, v0, v1 in kv for a, b in ((at, v0), (at + .07, v1))])))  # eyes jump, they don't slide
def micro(t, s): i = int(t * 2.3 + s); r = np.random.default_rng(i * 7 + int(s * 100)); return r.uniform(-.35, .35), r.uniform(-.18, .18)
gust = lambda t, s: .55 + .30 * np.sin(t * 1.7 + s) + .25 * np.sin(t * 2.9 + s * 2.3) ** 2
BROW = dict(him=((1072, 297), (1153, 295), 25, 8.5), her=((1117, 290), (1190, 288), 23, 7))
NOSE = dict(him=(1103, 340), her=(1157, 330))
SK = {}
def skin(im, F, who):
    if who not in SK:
        c = im[..., :3]; X, Y = grid(im, F); b, g, r = [c[..., i] for i in range(3)]; m = ((r > g * 1.06) & (g > b * 1.04) & (r > .52)).astype(np.float32); m *= (1 - ss(Y, F['neck'] + 20, F['neck'] + 75)) * (np.abs(X - F['c'][0]) < (110 if who == 'him' else 92)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13))); SK[who] = cv2.GaussianBlur(m, (0, 0), 2.2)
    return SK[who]
def close(im, who, t, a):
    F = FACE[who]; X, Y = grid(im, F); cx, cy = F['c']; mx_, my_ = micro(t, 1 if who == 'him' else 2); e = eyes(im, F, a['blink'], (a['look'][0] + mx_, a['look'][1] + my_)); hm = hairmask(im, F, who)
    # ---- form light: a soft-edged shadow that travels over the face as the light passes
    nx = (X - cx) / (F['r'][0] * 1.12) + .42 * (g2(X, Y, NOSE[who][0] + 8, NOSE[who][1] + 8, 8, 30) - g2(X, Y, NOSE[who][0] - 8, NOSE[who][1] + 8, 8, 30)); ny = (Y - cy - 4) / (F['r'][1] * 1.2); nz = np.sqrt(np.clip(1.05 - nx * nx - ny * ny, .02, 1)); l = np.array(a['sun'], float); l /= np.linalg.norm(l); nl = nx * l[0] + ny * l[1] + nz * l[2]
    lit = ss(nl, .10, .27) * (1 - .55 * ss(Y, cy + F['r'][1] * .93, cy + F['r'][1] * 1.12)); sk = skin(im, F, who); body = .45 + .55 * ss(nx * l[0] * 1.2, -.9, .9); lit = lit * sk + body * (1 - sk); wm = a['warm']
    shade = np.array([.86, .57, .50], np.float32); key = np.array([1.00, .84, .80], np.float32) * (1 - wm) + np.array([.70, .91, 1.09], np.float32) * wm; c = e[..., :3]; L = c.mean(2, keepdims=True); c = np.clip(c * 1.08 - L * .08, 0, 1); c = c * (shade * (1 - lit[..., None]) + key * lit[..., None]) * a.get('amb', 1.)
    spec = hm * (1 - sk) * ss(L[..., 0], .20, .36); c = c + (spec * (.10 + .30 * wm) * (.7 + .3 * np.sin(t * 3 + X * .05)))[..., None] * key; blush = a.get('blush', 0)
    if blush: 
        for k in (-1, 1): c = c * (1 - (blush * .20 * sk * g2(X, Y, cx + k * F['r'][0] * .55, cy + 12, 17, 11))[..., None] * np.array([1., .8, .1], np.float32))
    # ---- movement
    d = np.hypot(X - F['whorl'][0], Y - F['whorl'][1]); tip = ss(d, 35, 175 if who == 'her' else 125); ph = X * .028 + Y * .022; G = gust(t, 1.) * a['wind']; w = a['dir']
    dx = hm * tip * G * w * (3.6 * np.sin(t * 4.7 - ph * 2.0) + 2.0 * np.sin(t * 7.9 - ph * 3.3 + 1) + 1.0 * np.sin(t * 12.7 - ph * 6.1) + 4.2); dy = hm * tip * G * (1.5 * np.sin(t * 5.6 - ph * 2.4 + 1) + .7 * np.sin(t * 10.3 - ph * 5) - 1.4)
    dx += hm * tip * -a['lag'][0] * 3.0; dy += hm * tip * -a['lag'][1] * 2.0                                          # hair arrives after the head
    depth = np.exp(-(((X - cx) / (F['r'][0] * 1.05)) ** 4) - (((Y - cy) / (F['r'][1] * 1.1)) ** 4)); head = 1 - ss(Y, F['neck'] - 42, F['neck'] + 26); tx, ty, roll = a['turn']
    dx += tx * (3.6 * depth + 2.2 * head); dy += ty * (3.0 * depth + 1.6 * head); nose = g2(X, Y, NOSE[who][0], NOSE[who][1] + 8, 15, 26); dx += tx * 1.3 * nose; dy += ty * .8 * nose
    ro = np.radians(roll) * head; dx += -(Y - F['neck']) * ro; dy += (X - cx) * ro
    br = np.sin(t * 1.75 + a.get('bp', 0)); sh = ss(Y, F['neck'] - 28, F['neck'] + 45); dy += -sh * (1.7 * br + a.get('sigh', 0) * 3.5) - head * (.8 * np.sin(t * 1.75 - .5 + a.get('bp', 0)) + a.get('sigh', 0) * 1.6); dx += sh * (X - cx) * .006 * br
    for k, (mx, my) in zip((1, -1), F['mouth']): q = g2(X, Y, mx, my, 12, 9); dy -= a['smile'] * 2.3 * q; dx -= a['smile'] * 1.5 * k * q; ck = g2(X, Y, mx - k * 9, my - 26, 17, 13); dy -= a['smile'] * 1.1 * ck
    for a_, tt, b_, lo, ic, r in F['eyes']: dy -= a['smile'] * .8 * g2(X, Y, lo[0], lo[1] + 2.5, 15, 4.5); dy -= a['wide'] * 1.0 * g2(X, Y, tt[0], tt[1] - .5, 15, 3.2)
    (b1, b2, sx, sy), (r1, r2, fr) = BROW[who], a['brow']
    for (bx, by), r, k in ((b1, r1, 1), (b2, r2, -1)): q = g2(X, Y, bx, by, sx, sy); dy -= r * 2.4 * q; dx += fr * k * 1.2 * q; dy += fr * 1.2 * g2(X, Y, bx + k * 16, by + 3, 12, 7)
    z, at = a['zoom'], a['at']; u, v = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); px = ((u - at[0]) / z + cx - F['org'][0]) * S; py = ((v - at[1]) / z + cy - F['org'][1]) * S; px, py = px.astype(np.float32), py.astype(np.float32)
    f1 = [cv2.remap(f.astype(np.float32), px, py, cv2.INTER_LINEAR) for f in (dx, dy)]; f2 = [cv2.remap(f.astype(np.float32), px - f1[0] * S, py - f1[1] * S, cv2.INTER_LINEAR) for f in (dx, dy)]      # second look: exact inverse, no smear
    p = np.dstack([c * e[..., 3:], e[..., 3]]).astype(np.float32); p = cv2.GaussianBlur(p, (0, 0), S / z * .30); o = cv2.remap(p, (px - f2[0] * S).astype(np.float32), (py - f2[1] * S).astype(np.float32), cv2.INTER_CUBIC); o = np.clip(o, 0, 1.2); o[..., 3] = np.clip(o[..., 3], 0, 1); return o, (tx * 2.2, ty * 1.6, roll)
def strands(who, t, a, off):
    """Loose hairs outside the drawing: swinging chains, thick at the root, ink edge and hair colour."""
    F = FACE[who]; z, at = a['zoom'], a['at']; w = a['dir']; lay = np.zeros((H * 2, W * 2, 4), np.float32); G = gust(t, 1.) * a['wind']
    R = dict(her=[(1062, 300, 78, 150, 2.6), (1050, 345, 92, 140, 2.2), (1056, 385, 84, 128, 2.8), (1068, 405, 62, 118, 2.0), (1078, 245, 60, 165, 1.6), (1100, 205, 46, 178, 1.3), (1254, 372, 46, 74, 2.0), (1246, 400, 50, 82, 2.4), (1256, 335, 40, 66, 1.4)],
             him=[(1030, 205, 40, 176, 2.2), (1012, 232, 34, 164, 2.0), (1060, 172, 38, 194, 1.8), (1100, 156, 32, 214, 1.6), (1204, 214, 26, 40, 1.8), (1190, 188, 24, 12, 1.4)])[who]
    ro = np.radians(off[2])
    for i, (x, y, ln, an, th) in enumerate(R):
        dx, dy = x - F['c'][0], y - F['neck']; x2 = F['c'][0] + dx * np.cos(ro) - dy * np.sin(ro) + off[0]; y2 = F['neck'] + dx * np.sin(ro) + dy * np.cos(ro) + off[1]; P = [np.array([x2, y2])]; n = 22; f = i * 1.9
        for k in range(n):
            s = k / n; th_ = np.radians(an) + s * (.55 * np.sin(t * 4.7 - s * 3.2 + f) + .30 * np.sin(t * 8.3 - s * 5.5 + f * 2)) * G + s * (.7 - G) * (-.9 if np.cos(np.radians(an)) < 0 else .9); P.append(P[-1] + np.array([np.cos(th_), np.sin(th_)]) * ln / n)
        Q = ((np.array(P) - F['c']) * z + at) * 2
        for col, ex in (((.05, .05, .06, 1), 1.6), ((*(np.array([.155, .185, .235]) if who == 'her' else np.array([.12, .135, .155])), 1), 0)):
            for k in range(n): cv2.line(lay, tuple(np.int32(Q[k] * 16)), tuple(np.int32(Q[k + 1] * 16)), tuple(float(v) for v in col), max(1, int(round((th * (1 - (k / n) ** 1.6) * z * 1.1 + ex)))), cv2.LINE_AA, 4)
    return cv2.resize(lay, (W, H), interpolation=cv2.INTER_AREA)
rp = np.random.default_rng(11); PET = [dict(z=float(z), x=rp.uniform(0, 1), y=rp.uniform(-.1, 1), v=rp.uniform(.75, 1.25), p=rp.uniform(0, 6.28), s=rp.uniform(.8, 1.3), w=rp.uniform(1.5, 3.2)) for z in np.r_[rp.uniform(.55, .78, 14), rp.uniform(.9, 1.3, 7), rp.uniform(2.2, 3.6, 4)]]
def petals(t, front, d, warm=0., n=1.):
    """Gold petals from her collar flowers, carried by the wind. Far ones pass behind, near ones out of focus in front."""
    out = np.zeros((H, W, 4), np.float32)
    for lo, hi, bl in (((.8, 2, .8), (2, 9, 9)) if front else ((0, .8, 1.0),)):
        lay = np.zeros((H, W, 4), np.float32)
        for q in PET:
            if not lo <= q['z'] < hi: continue
            x = ((q['x'] + d * t * .16 * q['v'] * q['z'] ** .7 + .02 * np.sin(t * 2.1 + q['p'])) % 1.2 - .1) * W; y = ((q['y'] + t * .055 * q['z'] ** .5 + .035 * np.sin(t * 1.7 * q['v'] + q['p'])) % 1.2 - .1) * H; r = 6.6 * q['s'] * q['z']; a = q['p'] + t * q['w']; fl = np.cos(t * q['w'] * 1.6 + q['p']); k = np.linspace(0, 2 * np.pi, 26); ex = r * np.cos(k) * (1 + .15 * np.cos(k)); ey = r * .52 * np.sin(k) * max(.12, abs(fl)); P = np.stack([x + ex * np.cos(a) - ey * np.sin(a), y + ex * np.sin(a) + ey * np.cos(a)], 1); g = .58 + .34 * abs(fl) + .25 * warm
            cv2.fillPoly(lay, [np.int32(P * 16)], (.20 * g, .66 * g, .98 * g, 1.), cv2.LINE_AA, 4)
        out = out * (1 - lay[..., 3:]) + lay; out = cv2.GaussianBlur(out, (0, 0), bl)
    return out * (n * (.9 if not front else .85))
over = lambda b, o: b * (1 - o[..., 3:]) + o[..., :3]
TW = cv2.GaussianBlur(np.random.default_rng(5).random((18, 32, 16)).astype(np.float32), (0, 0), .6)
def bg(i):
    p = f'out/bg24/{i % 96:03d}.png'; p = p if os.path.exists(p) else f'out/bg/{(i % 96) // 2:03d}.png'; return A.paint(cv2.imread(p).astype(np.float32) / 255)
def twinkle(b, t):                      # city lights breathe, each on its own
    f = (t * 1.8) % 16; i = int(f); n = TW[..., i % 16] * (1 - f + i) + TW[..., (i + 1) % 16] * (f - i); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC); hi = ss(b.max(2), .25, .6) * ss((b.max(2) - b.min(2)) / (b.max(2) + .01), .30, .50); return b * (1 + (hi * (n - .5) * 1.5)[..., None])
def edge(o, rim, warm):                 # moon edge with a soft inner wrap
    al = o[..., 3]; M = np.float32([[1, 0, -rim[0]], [0, 1, rim[1]]]); s1 = np.clip(cv2.GaussianBlur(al, (0, 0), .7) - cv2.GaussianBlur(cv2.warpAffine(al, M, (W, H), borderMode=cv2.BORDER_REPLICATE), (0, 0), 1.1), 0, 1); M2 = np.float32([[1, 0, -rim[0] * 5], [0, 1, rim[1] * 4]]); s2 = np.clip(al - cv2.GaussianBlur(cv2.warpAffine(al, M2, (W, H), borderMode=cv2.BORDER_REPLICATE), (0, 0), 9), 0, 1); o = o.copy(); o[..., :3] += ((s1 * .72 + s2 * .13) * al)[..., None] * np.array([1., .88, .74], np.float32); return o
def cam(t, s, k=1.): return k * (3.2 * np.sin(t * .9 + s) + 1.3 * np.sin(t * 2.3 + s * 2)), k * (2.4 * np.sin(t * 1.1 + s * 3) + 1.0 * np.sin(t * 2.7 + s))
RN = cv2.GaussianBlur(np.random.default_rng(3).random((130, 330)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=1.6); RN = np.clip((RN - RN.mean()) / RN.std() * .5 + .5, 0, 1.4)
HAZE = cv2.GaussianBlur(np.random.default_rng(8).random((H // 4, W * 2)).astype(np.float32), (0, 0), sigmaX=46, sigmaY=7); HAZE = (HAZE - HAZE.min()) / np.ptp(HAZE)
def him(t):
    lx = dart(t, (0, -3.2, -3.2), (.42, -3.2, -2.2), (1.02, -2.2, .2), (3.05, .2, -.5), (3.45, -.5, .2)); a = lambda q: (keys(q, (.0, -1.15), (.98, 2.0), (2.05, -.35)), keys(q, (.98, -.35), (1.95, .55), (3.0, .5), (3.3, -.6)), keys(q, (0, -1.6), (1.0, 3.2), (2.1, 1.0)))
    n, p = a(t + .6 if t < .3 else t), a(t - .14); w = np.exp(-((t - 2.15) / .62) ** 2); cx, cy = cam(t, .3); z = 1.88 + .20 * ss(t, 0, 4.2)
    return dict(blink=A.blinkat(t, 1.0, 2.75, 2.98), look=(lx, .2 + .8 * (3.05 < t < 3.45)), turn=n, lag=(n[0] - p[0], n[1] - p[1]), brow=(keys(t, (1.12, .75), (2.0, -.35)), keys(t, (1.12, 1.15), (2.0, -.35)), .5 - keys(t, (1.12, .8))), wide=keys(t, (1.12, 1.), (1.9, -1.2)), smile=keys(t, (1.75, .85), (2.6, .35)), wind=.95, dir=-1, sun=(1.3 - 2.3 * ss(t, 1.5, 2.9), -.35, .85), warm=float(w) * .85, zoom=z, at=(600 + cx - 10 * t, 414 + cy), sigh=.4 * np.exp(-((t - 1.3) / .5) ** 2))
def her(t):
    lx = dart(t, (0, .6, .6), (.95, .6, .2), (2.2, .2, 3.0), (2.72, 3.0, .1)); ly = dart(t, (0, 2.6, 2.6), (.95, 2.6, -.2), (2.2, -.2, 1.0), (2.72, 1.0, -.1)); lid = float(np.interp(t, [0, .9, 1.05, 2.2, 2.3, 2.7, 2.8, 4], [.30, .30, 0, 0, .14, .14, 0, 0])); a = lambda q: (keys(q, (-.6, .9), (.9, -1.5), (2.15, 1.1), (2.7, -.9)), keys(q, (-.6, 1.25), (.85, -1.7), (2.2, .5), (2.75, -.35)), keys(q, (-.6, 2.4), (.9, -3.4), (2.7, 2.6)))
    n, p = a(t), a(t - .16); w = np.exp(-((t - 1.45) / .6) ** 2); cx, cy = cam(t, 2.1); z = 1.98 + .20 * ss(t, 0, 4.2)
    return dict(blink=max(lid, A.blinkat(t, .92, 2.68, 3.5)), look=(lx, ly), turn=n, lag=(n[0] - p[0], n[1] - p[1]), brow=(keys(t, (1.0, .9), (2.0, -.5), (2.75, .3)), keys(t, (1.0, .9), (2.0, -.5), (2.75, .3)), 0), wide=keys(t, (1.02, .9), (1.9, -.8)), smile=keys(t, (1.7, .30), (2.75, .75)), wind=1.15, dir=-1, sun=(-1.5 + 2.5 * ss(t, .8, 2.2), -.35, .85), warm=float(w) * .8, zoom=z, at=(690 + cx + 8 * t, 382 + cy), sigh=.9 * np.exp(-((t - .72) / .45) ** 2), blush=float(ss(t, 1.4, 3.2)), bp=1.)
def render(f, I):
    s = f // 96; t = (f % 96) / 24
    if s < 2:
        who = ('him', 'her')[s]; a = (him, her)[s](t); cx, cy = cam(t, (.3, 2.1)[s]); b = twinkle(bg(f % 96), t); b = A.crop(b, (770, 490)[s] - cx * .35 + (3, -3)[s] * t, 235 - cy * .3, 2.0 + .04 * t, 7) * .88; b = b * (1 + a['warm'] * np.array([.0, .05, .12], np.float32)); b = over(b, petals(t + s * 5, False, a['dir'], a['warm'])); o, off = close(I[who + '_cu'], who, t, a); st = strands(who, t, a, off); st[..., :3] *= .72 + .5 * a['warm']
        rim = ((-4, 3), (4, 3))[s]; b = over(b, edge(st, (rim[0] * .3, 1), 0)); b = over(b, edge(o, rim, a['warm'])); v, u = np.mgrid[0:H, 0:W].astype(np.float32); keep = ss(np.hypot((u - a['at'][0]) / (100 * a['zoom']), (v - a['at'][1]) / (120 * a['zoom'])), .85, 1.15)[..., None]; b = over(b, petals(t + s * 5, True, a['dir'], a['warm']) * keep)      # never across a face
    else:
        z = 1 + .035 * ss(t, 0, 4.4); cx, cy = cam(t, 4., .6); b = twinkle(bg(f % 96), t); hz = HAZE[:, int(200 - t * 26):][:, :W]; hz = cv2.resize(hz, (W, 150)); v, u = np.mgrid[0:H, 0:W].astype(np.float32); band = np.zeros((H, W), np.float32); band[235:385] = hz; band *= np.exp(-((v - 318) / 40) ** 2); b = b * (1 - .30 * band[..., None]) + band[..., None] * np.array([.42, .27, .20], np.float32) * .55
        M = np.float32([[z, 0, 640 * (1 - z) + cx * .4], [0, z, 330 * (1 - z) + cy * .4]]); b = cv2.warpAffine(b, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); zz = 1 + .062 * ss(t, 0, 4.4); sc = .905 * zz; fy = 690 + 16 * ss(t, 0, 4.4) + cy * .8; rd = ss(v, 596, 614)
        rip = 3.0 * np.sin(v * .55 + t * 3) + 2 * np.sin(v * .23 - t * 2); src = cv2.GaussianBlur(b[60:596][::-1], (0, 0), sigmaX=5, sigmaY=20); src = cv2.resize(src, (W, 536)); wet = np.zeros_like(b); wet[596:] = src[:124]; moon = np.exp(-((u + rip - 640 - cx) / (105 + (v - 596) * .4)) ** 2) * rd; b = b + wet * rd[..., None] * .55 + (moon * (.20 * RN[(v - 596).astype(int).clip(0) , ((u * .25 + t * 9) % 320).astype(int)] + .06))[..., None] * np.array([.95, .92, .84], np.float32)
        b = over(b, petals(t + 9, False, 1)); P = {}
        for wh, x, le, no, sd in (('him', 640 - 203 * zz, .20 + keys(t, (.7, .55), (2.2, .35)), keys(t, (.75, .035), (2.3, .035)), 0), ('her', 640 + 193 * zz, -.05 - keys(t, (1.5, .40)), .055 - keys(t, (1.1, .085), (2.6, -.030)), 1.3)):
            o = A.body(I[wh + '_side'], wh, t * 1.0 + sd, sc, (x + cx, fy), le, no, 1.15 * gust(t, sd) + .3, sd); al = o[..., 3:]; c = o[..., :3] / np.maximum(al, 1e-3); L = c.mean(2, keepdims=True); k = (u - x - cx) / (120 * zz) * (1 if wh == 'him' else -1); lit = ss(k, -.35, .55)[..., None]; hd = np.exp(-((v - 150) / 170) ** 2)[..., None]; c = np.clip(c * 1.07 - L * .07, 0, 1) * (np.array([.80, .55, .50], np.float32) * (1 - lit) + np.array([1.02, .88, .84], np.float32) * lit) * (.86 + .16 * hd); o = np.dstack([c * al, al[..., 0]]).astype(np.float32); P[wh] = edge(o, (-3, 2) if wh == 'him' else (3, 2), 0)
            b = b * (1 - .78 * g2(u, v, x + cx + 4, fy - 6, 92 * zz, 10))[..., None]; n = min(H - int(fy) + 6, 90); fl = np.zeros_like(o); fl[int(fy) - 6:int(fy) - 6 + n] = P[wh][int(fy) - 6 - n:int(fy) - 6][::-1]; fl = cv2.GaussianBlur(cv2.remap(fl, (u + rip * .8).astype(np.float32), v, cv2.INTER_LINEAR), (0, 0), 1.8); b = b * (1 - .55 * fl[..., 3:]) + fl[..., :3] * .34
        for wh in P: b = over(b, P[wh])
        b = over(b, petals(t + 9, True, 1))
    return A.finish(b, f)
if __name__ == '__main__':
    fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(int(sys.argv[1]), int(sys.argv[2])); I = {k: ld(k) for k in ('him_cu', 'her_cu', 'him_side', 'her_side')}; [I.__setitem__(w + '_cu', A.shoulders(I[w + '_cu'], w)) for w in ('him', 'her')]
    for f in fr: cv2.imwrite(f'out/g_{f:03d}.png', render(f, I))
