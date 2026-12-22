"""Repaint the CC0 VRoid textures as HIM (A1) and HER (A3). Layout facts are for HairSample_Male's hoodie UVs."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); KEY = os.path.join(H, '..', '..', 'keyframes')
def lum(a): return (a[..., :3].astype(np.float32) @ np.array([.3, .59, .11], np.float32)) / 255
def save(a, n):
    d = f'{H}/tex/{os.getpid()}'; os.makedirs(d, exist_ok=True); p = f'{d}/{n}.png'; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p); return p      # one folder per process: parallel renders must not overwrite each other
def ramp(L, stops):
    xs = [s[0] for s in stops]; return np.stack([np.interp(L, xs, [s[1][c] for s in stops]) for c in range(3)], -1)
def jacket(a, who):
    a = np.asarray(a.convert('RGBA').resize((2048, 2048))); L = cv2.bilateralFilter(lum(a), 9, .08, 9)
    n = (L - cv2.GaussianBlur(L, (0, 0), 60)); n = n / (n.std() + 1e-6)
    if who == 'him':   # leather: near-black, hard cool highlights riding the folds
        c = ramp(n, [(-1.6, (9, 9, 12)), (-.6, (20, 20, 25)), (.9, (29, 29, 33)), (1.0, (52, 53, 59)), (1.5, (58, 60, 66)), (1.62, (116, 120, 126))])
        trim, line = (178, 38, 34), (6, 6, 8)
    else:              # canvas: cream, one warm shade step
        c = ramp(n, [(-1.5, (176, 150, 116)), (-.75, (196, 172, 138)), (-.55, (226, 208, 176)), (.6, (240, 226, 198)), (1.5, (247, 236, 212))])
        trim, line = (206, 92, 40), (74, 52, 38)
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    def tint(poly, col, keep=.35):
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255); m = np.asarray(m, np.float32)[..., None] / 255
        s = np.clip(1 + .16 * n, .6, 1.25)[..., None]; b = np.asarray(im, np.float32); im.paste(Image.fromarray(np.clip(b * (1 - m) + np.array(col) * s * m, 0, 255).astype(np.uint8)))
    for x0, x1 in ((0, 621), (1431, 2048)):          # sleeves: stripe(s), cuffs
        cx = (x0 + x1) / 2
        if who == 'him':
            tint([(cx - 58, 160), (cx + 58, 160), (cx + 58, 800), (cx - 58, 800)], trim)
            for e in (-58, 58): d.line([(cx + e, 160), (cx + e, 800)], fill=line, width=7)
        else:
            for y in (430, 530): tint([(x0, y), (x1, y), (x1, y + 62), (x0, y + 62)], trim)
        if who == 'her': tint([(x0, 800), (x1, 800), (x1, 905), (x0, 905)], trim)
        d.line([(x0, 800), (x1, 800)], fill=line, width=7)
    # front panel: open jacket over a black tee
    cx, top, hem = 1026, 940, 1855
    if who == 'her':
        tint([(621, 1330), (cx - 60, 1430), (cx - 60, 1500), (621, 1400)], trim); tint([(1431, 1330), (cx + 60, 1430), (cx + 60, 1500), (1431, 1400)], trim)
        for x0, x1 in ((202, 621), (1431, 1845)): d.line([(x0, 1250), (x1, 1250)], fill=line, width=5)
    tint([(202, hem), (1845, hem), (1845, 1960), (202, 1960)], trim if who == 'her' else (26, 26, 31)); d.line([(202, hem), (1845, hem)], fill=line, width=8)
    w = (128, 100, 84) if who == 'him' else (140, 112, 92)
    op = [(cx - w[0], top), (cx + w[0], top), (cx + w[1], 1330), (cx + w[2], 1960), (cx - w[2], 1960), (cx - w[1], 1330)]
    tint(op, (30, 29, 33))
    for s in (-1, 1):
        zp = [(cx + s * w[0], top), (cx + s * w[1], 1330), (cx + s * w[2], 1960)]
        d.line(zp, fill=(150, 152, 158) if who == 'him' else (120, 96, 74), width=16); d.line(zp, fill=line, width=6)
        lap = [(cx + s * 130, top), (cx + s * 100, 1370), (cx + s * 262, 1225), (cx + s * 226, 1168), (cx + s * 300, 1120), (cx + s * 262, top)]
        if who == 'him':
            d.line([(cx + s * 230, 1560), (cx + s * 330, 1500)], fill=(160, 163, 170), width=12)
        else: d.line([(cx + s * 240, 1600), (cx + s * 330, 1700)], fill=trim, width=20)
    out = np.asarray(im).copy()
    if who == 'him':   # the user's own tiger (A1 back view)
        A = Image.open(KEY + '/A1_him.webp').convert('RGB').crop((724, 158, 862, 352)); W, Hh = 620, 740
        t = np.asarray(A.resize((W, Hh), Image.LANCZOS), np.float32); t = cv2.addWeighted(t, 1.5, cv2.GaussianBlur(t, (0, 0), 4), -.5, 0)
        sat = t.max(-1) - t.min(-1); m = np.clip((np.maximum(sat - 22, t.max(-1) - 95)) / 40, 0, 1); yy, xx = np.mgrid[0:Hh, 0:W]
        m *= np.clip(np.minimum.reduce([xx, W - xx, yy, Hh - yy]) / 30, 0, 1); m = m[..., None]; y0 = 1010
        for half in (0, 1):
            s = slice(0, W // 2) if half == 0 else slice(W // 2, W); x0 = 1845 - W // 2 if half == 0 else 202
            r = out[y0:y0 + Hh, x0:x0 + W // 2]; r[:] = r * (1 - m[:, s]) + np.clip(t[:, s], 0, 255) * m[:, s]
    return save(out, who + '_jacket')
def pants(a, who):
    a = np.asarray(a.convert('RGBA')).copy(); L = cv2.bilateralFilter(lum(a), 7, .05, 7); n = L - cv2.GaussianBlur(L, (0, 0), 40); n /= n.std() + 1e-6
    st = [(-1.4, (20, 23, 31)), (-.4, (34, 38, 49)), (.5, (44, 49, 62)), (1.2, (74, 81, 96))] if who == 'him' else [(-1.4, (70, 94, 124)), (-.4, (104, 134, 166)), (.5, (128, 160, 192)), (1.3, (168, 196, 220))]
    c = ramp(n, st); belt = 115;  c[:belt] = c[:belt] * (.35 if who == 'him' else 1); a[..., :3] = np.clip(c, 0, 255); return save(a, who + '_pants')
def face(a, who):
    a = np.asarray(a.convert('RGB')).astype(np.float32); g = a / np.array([249, 232, 214]); tone = np.array([226, 172, 132]) if who == 'him' else np.array([246, 212, 184])
    flat = np.clip(cv2.GaussianBlur(g, (0, 0), 3), 0, 1.05); o = tone * (g * .55 + .45 * np.clip(g / (flat + 1e-3), .3, 1.05)); im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    if who == 'him':
        r = np.random.default_rng(3)
        for _ in range(620):
            x = r.uniform(330, 694); y = r.uniform(705, 900); dx = abs(x - 512); jaw = y > 800 + (dx < 120) * 10 or dx > 120 + (900 - y) * .3
            if (abs(y - 775) < 16 and dx < 92) or not (jaw or (712 < y < 748 and dx < 78 and r.random() < .35)): continue
            d.line([(x, y), (x + r.uniform(-3, 3), y + r.uniform(5, 10))], fill=(92, 60, 46, 105), width=2)
        d.line([(512, 640), (500, 690), (516, 700)], fill=(128, 74, 54, 220), width=5, joint='curve')
    return save(np.asarray(im), who + '_face')
def recolor(a, n, col, gain=1., floor=0.):
    a = np.asarray(a.convert('RGBA')).copy(); L = np.clip(lum(a) * gain + floor, 0, 1.6)[..., None]; a[..., :3] = np.clip(np.array(col) * L, 0, 255); return save(a, n)
def brow(a, who):
    a = np.asarray(a.convert('RGBA')).copy(); al = a[..., 3]; k = np.ones((15, 9) if who == 'him' else (5, 5), np.uint8); al = cv2.dilate(np.where(al > 60, 255, al).astype(np.uint8), k)
    a[..., :3] = (36, 24, 20) if who == 'him' else (70, 46, 36); a[..., 3] = cv2.GaussianBlur(al, (0, 0), 1.2); return save(a, who + '_brow')
def flower(k):
    """Gold chrysanthemum stitched on her cream collar point (A3)."""
    im = Image.new('RGB', (512, 512), (238, 224, 196)); d = ImageDraw.Draw(im); X = lambda u: u if k > 0 else 512 - u
    for ang, L in ((200, 120), (250, 130), (310, 90)):
        a = np.radians(ang); d.line([(X(265), 330), (X(265 + L * np.cos(a)), 330 - L * np.sin(a))], fill=(104, 104, 56), width=9)
        for t in (.55, .85): q = (X(265 + L * t * np.cos(a)), 330 - L * t * np.sin(a)); d.ellipse([q[0] - 16, q[1] - 9, q[0] + 16, q[1] + 9], fill=(118, 116, 62))
    for n, r0, c in ((16, 78, (196, 136, 34)), (14, 58, (222, 166, 52)), (10, 36, (240, 192, 84))):
        for i in range(n): a = 2 * np.pi * i / n; q = (X(265) + r0 * .62 * np.cos(a), 300 + r0 * .62 * np.sin(a)); w = r0 * .3; d.ellipse([q[0] - w, q[1] - w, q[0] + w, q[1] + w], fill=c, outline=(120, 74, 20), width=3)
    d.ellipse([X(265) - 15, 285, X(265) + 15, 315], fill=(150, 92, 26)); return save(np.asarray(im), 'flower%d' % (k > 0))
