"""Join the night ocean (our shot.js drawn by the 3D Animator Lite engine) with HIM on the bike. comp.py [first last]"""
import sys, glob, numpy as np, cv2
F = [int(v) for v in sys.argv[1:3]] if len(sys.argv) > 2 else (0, 60); SPEED = 22
def rd(p): a = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; return a
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)
rng = np.random.default_rng(1); noise = blur(rng.random((256, 4096)).astype(np.float32), .7); noise = (noise - .5) * 4
for f in range(*F):
    t = f / 12; b = rd(f'out/still_{t:05.2f}.png')[..., :3]; r = rd(f'out/rt/r_{f:03d}.png'); H, W = b.shape[:2]; k = W / 960
    if r.shape[1] != W: r = cv2.resize(r, (W, H), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H; ppm = W / 3.3
    bl = np.zeros((H, W), np.uint8); cv2.ellipse(bl, (int(.949 * W), int(.170 * H)), (int(.024 * W), int(.036 * H)), 0, 0, 360, 255, -1); b = cv2.inpaint((np.clip(b, 0, 1) * 255).astype(np.uint8), bl, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255      # one odd leaf-shaped cloud
    # paint the sea and sky: few flat tones with soft-edged shapes
    p = cv2.bilateralFilter(b, 0, .07, 3.2 * k); lum = p.mean(2, keepdims=True); n = 13.; q = (np.floor(lum * n) + np.clip((lum * n % 1 - .5) * 3 + .5, 0, 1)) / n; sea = p * (q / (lum + 1e-4)); m = np.clip((v - .425) * 60, 0, 1)[..., None]; bg = b * (1 - m) + (sea * .75 + b * .25) * m
    # road: streaked asphalt that runs past, headlight pool
    road = np.clip((v - .885) * 200, 0, 1); row = np.clip(((v - .88) / .12 * 90).astype(int), 0, 255); col = ((u * 26 + SPEED * t * 5) * 1.0).astype(int) % 4096; tex = noise[row, col] ; tex = cv2.blur(tex, (int(70 * k), 1))
    base = np.array([.115, .075, .068], np.float32) * (1 + tex[..., None] * 1.1); keep = (b.mean(2) > .16) & (v < .895); bg = np.where((road * (~keep))[..., None] > .5, base, bg)
    pool = np.exp(-(((u - .93) / .17) ** 2 + ((v - .95) / .045) ** 2)); bg += (road * pool)[..., None] * np.array([.42, .56, .62]) * .8; tail = np.exp(-(((u - .14) / .12) ** 2 + ((v - .95) / .04) ** 2)); bg += (road * tail)[..., None] * np.array([.10, .06, .5]) * .7
    sh = np.exp(-(np.maximum(0, np.abs(u - .5) - .24) / .05) ** 2 - ((v - .955) / .022) ** 2); bg *= 1 - .8 * (sh * (v > .9))[..., None]
    # lamps: a warm band sweeps right to left over him and the rail
    warm = np.zeros((H, W), np.float32)
    for i in range(6): d = (8 + 30.25 * i - SPEED * t); x0 = .5 + d * ppm * .55 / W; warm += np.exp(-((u - x0 + (v - .3) * .10) / .23) ** 2)
    a = r[..., 3:]; c = r[..., :3] / np.maximum(a, 1e-3); L = c.mean(2, keepdims=True)
    night = (c * .80 + L * .20) * np.array([.86, .60, .56], np.float32) * .86; key = (c * np.array([.55, .86, 1.18], np.float32)) * 1.02
    top = np.clip(1.15 - v * .75, .25, 1); w = np.clip(warm * top, 0, 1)[..., None]; c = night * (1 - w) + key * w
    # moon rim on edges that face up and to the right
    A = a[..., 0]; s = 2.2 * k; M = np.float32([[1, 0, -s], [0, 1, s * .8]]); rim = np.clip(blur(A, .6) - blur(cv2.warpAffine(A, M, (W, H)), .8), 0, 1) * (A > .5); c += (rim * .85)[..., None] * np.array([1.0, .80, .66]) * (.35 + .65 * np.clip((u - .2) * 1.3, 0, 1))[..., None]
    c += (rim * warm * .8)[..., None] * np.array([.3, .65, 1.])
    dy = np.sin(t * 11) * .7 * k; T = np.float32([[1, 0, 0], [0, 1, dy]]); a = cv2.warpAffine(a, T, (W, H))[..., None]; c = cv2.warpAffine(c.astype(np.float32), T, (W, H)); bg = bg * (1 + warm[..., None] * np.array([.10, .28, .50]) * np.clip((v - .53) * 30, 0, 1)[..., None] * 1.6); o = bg * (1 - a) + np.clip(c, 0, 1.3) * a
    # lights: headlamp, tail lamp with a streak, lamp flare from above
    g = lambda x, y, sx, sy: np.exp(-(((u - x) / sx) ** 2 + ((v - y) / sy) ** 2))[..., None]; X, Y = .792, .507; o += g(X, Y, .014, .03) * np.array([.85, .95, 1.]) + g(X, Y, .06, .09) * np.array([.30, .36, .38]) + (np.exp(-((v - Y - (u - X) * .10) / (.012 + np.maximum(u - X, 0) * .28)) ** 2) * np.clip((u - X) * 40, 0, 1) * np.exp(-np.maximum(u - X, 0) * 7))[..., None] * np.array([.30, .36, .38]) * .7
    X, Y = .231, .452; o += g(X, Y, .008, .014) * np.array([.25, .25, 1.]) + g(X, Y, .035, .05) * np.array([.05, .04, .5]) + (np.exp(-((v - Y) / .010) ** 2) * np.clip((X - u) * 60, 0, 1) * np.exp(-np.maximum(X - u, 0) * 11))[..., None] * np.array([.10, .08, .85]) * .8
    for i in range(6): d = (8 + 30.25 * i - SPEED * t); x0 = .5 + d * ppm * .55 / W; o += (np.exp(-((u - x0) / .10) ** 2) * np.exp(-v / .28))[..., None] * np.array([.05, .22, .42]) * .8
    o += blur(np.clip(o - .72, 0, 1).astype(np.float32), 9 * k) * .55; o = np.clip(o, 0, 1); o = o + (o - .5) * .10 * (1 - np.abs(o - .5) * 2); o += (blur(np.random.default_rng(f).standard_normal((H, W)).astype(np.float32), .7) * .012)[..., None]
    cv2.imwrite(f'out/c_{f:03d}.png', (np.clip(o, 0, 1) * 255).astype(np.uint8))
