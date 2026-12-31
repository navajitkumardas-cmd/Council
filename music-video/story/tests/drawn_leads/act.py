"""The user's own drawings of HIM and HER, brought to life: blinks, glances, a smile, breath, hair in the sea wind. 12 drawings a second.
python3 act.py [first last] -> out/f_###.png (0-35 HIM close, 36-71 HER close, 72-119 both). All face points are in sheet pixels."""
import sys, cv2, numpy as np
W, H = 1280, 720; S = 4
ld = lambda n: cv2.imread(f'out/{n}.png', -1).astype(np.float32) / 255
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1))
g2 = lambda X, Y, cx, cy, sx, sy: np.exp(-((X - cx) / sx) ** 2 - ((Y - cy) / sy) ** 2)
FACE = dict(
    him=dict(org=(925, 118), c=(1108, 335), r=(76, 95), eyes=[((1044, 308.7), (1064, 304.3), (1086.9, 314.0), (1068.7, 321.6), (1068.7, 310.4), 8.4), ((1132.8, 314.0), (1155, 302.8), (1176.5, 306.5), (1150.5, 319.8), (1151.9, 309.8), 8.4)], mouth=((1086, 381), (1146, 384)), skin=(134, 178, 222), neck=440, whorl=(1130, 175)),
    her=dict(org=(1000, 150), c=(1158, 325), r=(66, 85), eyes=[((1099.5, 304.2), (1117, 299.8), (1137.5, 312.0), (1122.5, 317.2), (1122.5, 309.2), 8.6), ((1177.3, 312.0), (1196.5, 299.8), (1215.3, 303.0), (1195, 317.2), (1192.8, 309.4), 8.8)], mouth=((1139, 368), (1178, 368)), skin=(158, 196, 233), neck=425, whorl=(1165, 185)))
def arc(p0, pm, p1):                    # parabola through three points, y as a function of x
    c = np.polyfit([p0[0], pm[0], p1[0]], [p0[1], pm[1], p1[1]], 2); return lambda x: np.polyval(c, x)
def eyes(im, F, blink, look):
    """Move the iris inside the white, then lower the painted lid with its lash line."""
    H_, W_ = im.shape[:2]; o = im.copy()
    for a, t, b, lo, ic, r in F['eyes']:
        x0, x1, y0, y1 = [int(v) for v in ((a[0] - 6 - F['org'][0]) * S, (b[0] + 6 - F['org'][0]) * S, (t[1] - 9 - F['org'][1]) * S, (lo[1] + 7 - F['org'][1]) * S)]
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); X = X / S + F['org'][0]; Y = Y / S + F['org'][1]; R = o[y0:y1, x0:x1, :3]; src = R.copy(); T, B = arc(a, t, b), arc(a, lo, b); tx, bx = T(X), B(X); inx = ss(X, a[0] - .3, a[0] + 1.5) * (1 - ss(X, b[0] - 1.5, b[0] + .3))
        if abs(look[0]) + abs(look[1]) > .05:
            hole = ss(Y - tx, 1.0, 2.2) * (1 - ss(Y - bx, -1.6, -.6)) * inx; white = np.array([.86, .90, .93], np.float32) * (1 - .30 * np.exp(-np.maximum(Y - tx - 1.5, 0) / 2.2))[..., None]
            near = 1 - ss(np.hypot(X - ic[0], Y - ic[1]), r + .4, r + 1.6); under = src * (1 - near[..., None]) + white * near[..., None]
            mp = cv2.remap(src, ((X - look[0] - F['org'][0]) * S - x0).astype(np.float32), ((Y - look[1] - F['org'][1]) * S - y0).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            iris = (1 - ss(np.hypot(X - ic[0] - look[0], Y - ic[1] - look[1]), r - .7, r + .5))[..., None]; n = under * (1 - iris) + mp * iris; R = src * (1 - hole[..., None]) + n * hole[..., None]
        if blink > .03:
            L = tx + (bx + .9 - tx) * blink; lid = ss(Y - tx, -2.6, -1.4) * (1 - ss(Y - L - 2.4 * ss(blink, .85, 1), -.5, .3)) * inx * ss(blink, .02, .2); sk = np.array(F['skin'], np.float32) / 255 * (1 - .10 * np.exp(-((Y - tx) / 1.6) ** 2))[..., None]; R = R * (1 - lid[..., None]) + sk * lid[..., None]
            u = (X - a[0]) / (b[0] - a[0]); th = 1.25 * np.clip(np.sin(np.clip(u, 0, 1) * np.pi), 0, 1) ** .5 + .15; line = (1 - ss(np.abs(Y - L), th * .6, th * 1.25)) * ss(X, a[0] - 1, a[0] + .5) * (1 - ss(X, b[0] - .5, b[0] + 1)) * ss(blink, .05, .3); R = R * (1 - line[..., None]) + np.array([.08, .08, .10], np.float32) * line[..., None]
        o[y0:y1, x0:x1, :3] = R
    return o
SH = dict(him=dict(poly=[(1108, 440), (1000, 462), (948, 482), (912, 502), (884, 545), (870, 620), (1346, 620), (1332, 545), (1304, 502), (1268, 482), (1216, 462)], col=(.16, .15, .15), band=[((985, 474), (893, 522)), ((1231, 474), (1323, 522))], line=1.7),
          her=dict(poly=[(1158, 420), (1060, 432), (1012, 452), (984, 474), (964, 510), (952, 600), (1364, 600), (1352, 510), (1334, 474), (1306, 452), (1258, 432)], col=(.70, .83, .90), band=[], line=1.5))
def shoulders(im, who):
    """The sheet drawings fade out below the collar: continue the jacket behind them, in the same ink."""
    F, D = FACE[who], SH[who]; pad = 90 * S; o = cv2.copyMakeBorder(im, 0, 60 * S, pad, pad, cv2.BORDER_CONSTANT); h, w = o.shape[:2]; q = lambda p: ((np.array(p, np.float32) - F['org']) * S + [pad, 0]); k = np.array([q(p) for p in D['poly']]); n = len(k)
    c = np.array([[(-t**3 + 2*t*t - t) / 2 * k[(i - 1) % n] + (3*t**3 - 5*t*t + 2) / 2 * k[i] + (-3*t**3 + 4*t*t + t) / 2 * k[(i + 1) % n] + (t**3 - t*t) / 2 * k[(i + 2) % n] for t in np.linspace(0, 1, 12, endpoint=False)] for i in range(n)]).reshape(-1, 2).astype(np.int32)
    b = np.zeros((h, w, 4), np.float32); cv2.fillPoly(b, [c], (*D['col'], 1.), cv2.LINE_AA)
    for a_, b_ in D['band']: cv2.line(b, tuple(int(v) for v in q(a_) + [0, 14 * S * .5]), tuple(int(v) for v in q(b_) + [0, 14 * S * .5]), (.20, .22, .72, 1.), int(11 * S), cv2.LINE_AA)
    cv2.polylines(b, [c], True, (.06, .06, .07, 1.), int(D['line'] * S), cv2.LINE_AA); Y = (np.arange(h) / S + F['org'][1])[:, None]; a = o[..., 3:].copy(); y0 = 470 if who == 'him' else 455; X = (np.arange(w)[None] - pad) / S + F['org'][0]; mid = np.abs(X - F['c'][0]); soft = 1 - ss(Y, y0 + 2, y0 + 16) * ss(mid, 122 if who == 'him' else 112, 142 if who == 'him' else 130); a *= soft[..., None]
    F['org'] = (F['org'][0] - 90, F['org'][1]); return np.dstack([o[..., :3] * a + b[..., :3] * (1 - a), a[..., 0] + b[..., 3] * (1 - a[..., 0])]).astype(np.float32)
CACHE = {}
def hairmask(im, F, who):
    if who in CACHE: return CACHE[who]
    c = im[..., :3]; X, Y = grid(im, F); lum = c.mean(2); m = ((lum < .40) & (im[..., 3] > .4)).astype(np.float32); m = np.maximum(m, (cv2.GaussianBlur(m, (0, 0), 8) > .5)); inner = 1 - ss(np.hypot((X - F['c'][0]) / F['r'][0], (Y - F['c'][1] - 6) / F['r'][1]), 1.02, 1.30)
    m *= (1 - inner * ss(Y, F['c'][1] - 62, F['c'][1] - 34)); m *= 1 - ss(Y, F['neck'] - (35 if who == 'him' else 6), F['neck'] + (0 if who == 'him' else 14)); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9))), (0, 0), 14); CACHE[who] = m; return m
def grid(im, F): Y, X = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32); return X / S + F['org'][0], Y / S + F['org'][1]
def close(im, who, t, blink, look, turn, smile, wind, scale, at):
    """One close-up drawing, placed on the picture: at = where the face centre goes."""
    F = FACE[who]; e = eyes(im, F, blink, look); X, Y = grid(im, F); cx, cy = F['c']; hm = hairmask(im, F, who)
    d = np.hypot(X - F['whorl'][0], (Y - F['whorl'][1])); tip = ss(d, 40, 170 if who == 'her' else 120); ph = X * .030 + Y * .024
    dx = hm * tip * wind * (3.4 * np.sin(t * 5.2 - ph * 2.0) + 1.7 * np.sin(t * 9.1 - ph * 3.7) + 2.2); dy = hm * tip * wind * (1.3 * np.sin(t * 6.3 - ph * 2.4 + 1) - .8)
    depth = np.exp(-(((X - cx) / (F['r'][0] * 1.05)) ** 4) - (((Y - cy) / (F['r'][1] * 1.1)) ** 4)); head = 1 - ss(Y, F['neck'] - 40, F['neck'] + 25)
    dx += turn[0] * (3.2 * depth + 1.6 * head); dy += turn[1] * (2.4 * depth + 1.2 * head)
    dy += ss(Y, F['neck'] - 30, F['neck'] + 50) * -1.3 * np.sin(t * 1.9) - head * .8 * np.sin(t * 1.9 - .5)
    for k, (mx, my) in zip((1, -1), F['mouth']): q = g2(X, Y, mx, my, 11, 8); dy -= smile * 1.9 * q; dx -= smile * 1.0 * k * q
    for a, tt, b, lo, ic, r in F['eyes']: dy -= smile * .55 * g2(X, Y, lo[0], lo[1] + 2, 15, 4)
    M = np.array([[scale / S, 0], [0, scale / S]], np.float32); u, v = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); sx = (u - at[0]) / scale + cx; sy = (v - at[1]) / scale + cy; px = (sx - F['org'][0]) * S; py = (sy - F['org'][1]) * S
    fd = [cv2.remap(f.astype(np.float32), px, py, cv2.INTER_LINEAR) for f in (dx, dy)]; p = e.copy(); p[..., :3] *= p[..., 3:]; o = cv2.remap(p, px - fd[0] * S, py - fd[1] * S, cv2.INTER_AREA if scale < 2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); return o
def body(im, who, t, scale, foot, lean=0, nod=0, wind=1, seed=0):
    """Full figure (side view): breath, weight shift, head, hair, jacket hem. foot = where the soles stand on the picture."""
    H_, W_ = im.shape[:2]; u, v = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); k = scale / 2; px = (u - foot[0]) / k + W_ / 2; py = (v - foot[1]) / k + H_ - 12; X, Y = px / W_, py / H_
    up = 1 - ss(Y, .10, .92); chest = ss(Y, .12, .26) * (1 - ss(Y, .36, .52)); hd = 1 - ss(Y, .13, .215); hx = .52 if who == 'him' else .62; back = ss(X, .55, .80) if who == 'her' else (1 - ss(X, .28, .55)); low = ss(Y, .055, .15)
    dx = lean * up ** 1.3 * 26 + chest * 1.6 * np.sin(t * 1.9 + seed) * (1 if who == 'him' else -1); dy = -(1 - ss(Y, .2, .55)) * 2.2 * np.sin(t * 1.9 + seed); dx -= nod * hd * (Y - .19) * H_ * .9; dy += nod * hd * (X - hx) * W_ * .9
    q = hd * wind * ((back * low if who == 'her' else .55 * (1 - ss(Y, .03, .075)) + .5 * back * low)); ph = X * 5 + Y * 22; dx += q * (6.5 * np.sin(t * 5.4 - ph) + 3 * np.sin(t * 9.3 - ph * 1.7) + 5) * (1 if who == 'her' else .55); dy += q * (2.6 * np.sin(t * 6.1 - ph + 1) - 2) * (1 if who == 'her' else .7)
    hem = g2(X, Y, .5, .50, .6, .045); dx += hem * wind * 1.8 * np.sin(t * 4.4 - X * 4 + seed); p = im.copy(); p[..., :3] *= p[..., 3:]; o = cv2.remap(p, (px - dx).astype(np.float32), (py - dy).astype(np.float32), cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT); return cv2.GaussianBlur(o, (0, 0), .45)
def paint(b):                            # few flat tones in the sea, soft edges
    b = np.clip(b, 0, 1); p = cv2.bilateralFilter(b, 0, .07, 4); l = p.mean(2, keepdims=True); n = 13.; q = (np.floor(l * n) + np.clip((l * n % 1 - .5) * 3 + .5, 0, 1)) / n; s = p * (q / (l + 1e-4)); m = ss(np.arange(H) / H, .445, .46)[:, None, None]; return b * (1 - m) + (s * .75 + b * .25) * m
def light(o, rim, side, warm=0., amb=1., wx=.5, facing=0):
    """Night on a day drawing: cool multiply, a darker far side, moon edge, a passing warm light."""
    a = o[..., 3:]; c = o[..., :3] / np.maximum(a, 1e-3); u = (np.arange(W, dtype=np.float32) / W)[None, :, None]; L = c.mean(2, keepdims=True)
    n = (c * 1.06 - L * .06) * np.array([.96, .78, .74], np.float32) * .88 * amb; ks = np.clip(.5 + side * (u - wx) * 2.4, 0, 1); n = n * (.72 + .36 * ks); w = warm * np.clip(1.1 - np.abs(u - wx - facing) * 1.4, 0, 1); n = n * (1 - w * .8) + c * np.array([.66, .92, 1.14], np.float32) * w * .8 + c * np.array([.02, .08, .16], np.float32) * w
    A = a[..., 0]; M = np.float32([[1, 0, -rim[0]], [0, 1, rim[1]]]); e = np.clip(cv2.GaussianBlur(A, (0, 0), .7) - cv2.GaussianBlur(cv2.warpAffine(A, M, (W, H)), (0, 0), 1.2), 0, 1) * A; n = n + e[..., None] * np.array([.95, .86, .72], np.float32) * .75; return np.clip(n, 0, 1.2), a
def bg(i): return paint(cv2.imread(f'out/bg/{i % 48:03d}.png').astype(np.float32) / 255)
def crop(b, x, y, z, s):
    M = np.float32([[z, 0, W / 2 - x * z], [0, z, H / 2 - y * z]]); o = cv2.GaussianBlur(cv2.warpAffine(b, M, (W, H), borderMode=cv2.BORDER_REFLECT), (0, 0), s); hi = np.clip(cv2.warpAffine(b, M, (W, H), borderMode=cv2.BORDER_REFLECT) - .55, 0, 1); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(s) + 1,) * 2).astype(np.float32); k /= k.sum() * 1.1; return o * .9 + cv2.GaussianBlur(cv2.filter2D(hi, -1, k), (0, 0), 1.3)
def blinkat(t, *ts): return float(max([np.interp(t - q, [-.17, -.083, 0, .083, .167, .25], [0, .55, 1, 1, .45, 0]) for q in ts] + [0]))
def finish(o, f):
    o = o + cv2.GaussianBlur(np.clip(o - .74, 0, 1), (0, 0), 14) * .45; v, u = np.mgrid[0:H, 0:W].astype(np.float32); o = o * (1 - .30 * np.clip(np.hypot((u / W - .5) * 1.1, v / H - .5) - .35, 0, 1) ** 1.3 * 2)[..., None]; o = o + cv2.GaussianBlur(np.random.default_rng(f).standard_normal((H, W)).astype(np.float32), (0, 0), .7)[..., None] * .010; return (np.clip(o, 0, 1) * 255).astype(np.uint8)
if __name__ == '__main__':
    A, B = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 120); fr = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(A, B); I = {k: ld(k) for k in ('him_cu', 'her_cu', 'him_side', 'her_side')}; [I.__setitem__(w + '_cu', shoulders(I[w + '_cu'], w)) for w in ('him', 'her')]
    for f in fr:
        if f < 36:                       # HIM: looks off to the side, blinks, finds her, the smile
            t = f / 12; lk = float(np.interp(t, [0, .9, 1.05, 3], [-3.4, -3.4, .2, .2])); tr = float(1.7 * ss(t, .85, 1.7) - 1.0); z = 1.86 + .04 * t; o = close(I['him_cu'], 'him', t, blinkat(t, .92, 2.55), (lk, .2), (tr, .25 * np.sin(t)), float(ss(t, 1.55, 2.3)), 1.0, z, (560 - 5 * t, 412))
            c, a = light(o, (-4, 3), .9, warm=float(np.exp(-((t - 1.75) / .55) ** 2)) * .48, wx=.44); b = crop(bg(f), 760, 235, 2.0, 7) * .85
        elif f < 72:                     # HER: eyes down, lifts them to him, blink, the smallest smile
            t = (f - 36) / 12; ly = float(np.interp(t, [0, .75, .95, 3], [2.4, 2.4, -.1, -.1])); lid = float(np.interp(t, [0, .75, .95, 3], [.27, .27, 0, 0])); z = 1.98 + .04 * t; o = close(I['her_cu'], 'her', t + 3, max(lid, blinkat(t, .80, 2.2)), (.6, ly), (.7 - 1.3 * float(ss(t, .8, 1.8)), .9 - 1.1 * float(ss(t, .7, 1.4))), float(ss(t, 1.5, 2.5)) * .9, 1.25, z, (700 + 5 * t, 378))
            c, a = light(o, (4, 3), -.9, warm=float(np.exp(-((t - 1.2) / .6) ** 2)) * .45, wx=.55); b = crop(bg(f), 500, 235, 2.0, 7) * .85
        else:                            # both, face to face under the moon
            i = f - 72; t = i / 12; z = 1 + .012 * t; b = bg(i); M = np.float32([[z, 0, 640 * (1 - z)], [0, z, 330 * (1 - z)]]); b = cv2.warpAffine(b, M, (W, H), borderMode=cv2.BORDER_REPLICATE); zz = 1 + .020 * t; sc = .905 * zz; fy = 690 + 5 * t
            v, u = np.mgrid[0:H, 0:W].astype(np.float32); road = ss(v, 596, 612); b = b + (road * np.exp(-((u - 640) / 330) ** 2) * (.05 + .05 * ss(v, 600, 720)))[..., None] * np.array([1.5, 1.2, .95], np.float32) + (road * .018)[..., None]
            for wh, x, le, no, sd in (('him', 640 - 205 * zz, .25 + .55 * float(ss(t, .8, 2.6)), .02 + .03 * float(ss(t, 1.4, 2.6)), 0), ('her', 640 + 195 * zz, -.10 - .30 * float(ss(t, 1.6, 3.2)), .05 - .09 * float(ss(t, .6, 1.8)), 1.3)):
                o = body(I[wh + '_side'], wh, t + sd, sc, (x, fy), le, no, 1.0, sd); c, a = light(o, (-3, 2) if wh == 'him' else (3, 2), 1.0 if wh == 'him' else -1.0, amb=.92, wx=x / W)
                b = b * (1 - .75 * g2(u, v, x + 4, fy - 6, 92 * zz, 10))[..., None]; fl = np.zeros_like(o); hh = min(H - int(fy) + 6, 60); fl[int(fy) - 6:int(fy) - 6 + hh] = o[int(fy) - 6 - hh:int(fy) - 6][::-1]; fl = cv2.GaussianBlur(fl, (0, 0), 3); b = b * (1 - .30 * fl[..., 3:]) + fl[..., :3] * .10; b = b * (1 - a) + c * a
            cv2.imwrite(f'out/f_{f:03d}.png', finish(b, f)); continue
        cv2.imwrite(f'out/f_{f:03d}.png', finish(b * (1 - a) + c * a, f))
