"""The 2D world: painted location plates in layers (sky / far / mid / near / fg)
for parallax. Style: "painted 35mm" neon-noir. Brush texture, gradients, glow
and haze, with the city-as-visualiser motif (buildings = EQ bars, lit windows).
All in PIL + numpy.

Usage: python3 locations.py [name|all]  -> build/locations/<name>/*.png + preview
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter  # noqa: F401

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "pipeline"))
from lib.core import fbm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

W, H = 1920, 1080
OUT = os.path.join(os.path.dirname(__file__), "..", "build", "locations")


def hx(s, a=255):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


# ------------------------------------------------------------------ painting helpers
def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def gradient(stops, w=W, h=H, horizontal=False, noise=0.04, seed=0):
    """stops: [(t, '#hex'), ...] top->bottom."""
    t = np.linspace(0, 1, w if horizontal else h)
    cols = np.zeros((len(t), 3))
    ts = [s[0] for s in stops]
    cs = np.array([hx(s[1])[:3] for s in stops], np.float32)
    for c in range(3):
        cols[:, c] = np.interp(t, ts, cs[:, c])
    a = np.repeat(cols[None, :, :], h, 0) if horizontal else np.repeat(cols[:, None, :], w, 1)
    if noise:
        n = fbm(w, h, base=5, octaves=5, seed=seed)
        a = a * (1 + (n[..., None] - 0.5) * noise * 2)
    return Image.fromarray(np.dstack([a.clip(0, 255), np.full((h, w), 255)]).astype(np.uint8), "RGBA")


def brush(img, strength=0.07, seed=1, scale=1.0):
    """Painterly brush-stroke texture: streaky luminance variation."""
    w, h = img.size
    n1 = fbm(w, h, base=int(3 * scale) + 1, octaves=4, seed=seed)
    st = np.asarray(Image.fromarray((fbm(w // 8, h, base=40, octaves=2, seed=seed + 3) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) / 255
    k = 1 + ((n1 - 0.5) * 0.6 + (st - 0.5) * 0.8) * strength
    a = np.asarray(img).astype(np.float32)
    a[..., :3] *= k[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def glow(base, spots, blur=40, add=True):
    """spots: list of (x, y, r, '#hex', alpha). Additive soft glows."""
    g = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for x, y, r, c, a in spots:
        d.ellipse([x - r, y - r, x + r, y + r], fill=hx(c, a))
    g = g.filter(ImageFilter.GaussianBlur(blur))
    if add:
        rgb = ImageChops.add(base.convert("RGB"), _premul(g))
        out = Image.merge("RGBA", (*rgb.split(), base.split()[3]))
        return out
    return Image.alpha_composite(base, g)


def _premul(g):
    a = np.asarray(g).astype(np.float32)
    return Image.fromarray((a[..., :3] * a[..., 3:4] / 255).astype(np.uint8))


def stars(img, n=260, seed=0, ymax=0.6, col="#e8f0ff"):
    rnd = np.random.default_rng(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * ymax) ** 1.0
        r = rnd.choice([0.6, 0.8, 1.0, 1.6], p=[0.5, 0.3, 0.15, 0.05])
        a = int(rnd.uniform(70, 230))
        d.ellipse([x - r, y - r, x + r, y + r], fill=hx(col, a))
    return img


def skyline(base_y, n, hmin, hmax, wmin, wmax, col, seed, win=None, win_p=0.35, eq=False, spire=0.15, x0=-40, x1=W + 40):
    """Building silhouettes. win = list of window colours. eq=True -> EQ-bar tops
    (flat, rhythmic heights, like a spectrum analyser)."""
    L = layer()
    d = ImageDraw.Draw(L)
    rnd = np.random.default_rng(seed)
    x = x0
    i = 0
    while x < x1:
        w = rnd.uniform(wmin, wmax)
        if eq:
            hh = hmin + (hmax - hmin) * (0.5 + 0.5 * math.sin(i * 0.55 + seed)) * rnd.uniform(0.75, 1.0)
        else:
            hh = rnd.uniform(hmin, hmax) * (1.4 if rnd.random() < 0.12 else 1.0)
        top = base_y - hh
        d.rectangle([x, top, x + w, base_y + 2], fill=hx(col))
        if not eq and rnd.random() < spire:
            d.polygon([(x + w * 0.3, top), (x + w * 0.5, top - hh * 0.18), (x + w * 0.7, top)], fill=hx(col))
            d.line([(x + w * 0.5, top - hh * 0.18), (x + w * 0.5, top - hh * 0.28)], fill=hx(col), width=2)
        if win:
            cw, ch = max(3, w / 9), 4
            yy = top + 8
            while yy < base_y - 6:
                xx = x + 4
                while xx < x + w - cw - 2:
                    if rnd.random() < win_p:
                        c = win[int(rnd.integers(len(win)))]
                        d.rectangle([xx, yy, xx + cw * 0.6, yy + ch], fill=hx(c, int(rnd.uniform(120, 255))))
                    xx += cw
                yy += ch * 2.4
        x += w + rnd.uniform(0, wmin * 0.4)
        i += 1
    return L


def palm2d(d, x, y, h, col, lean=0.12, seed=0, fronds=9):
    rnd = np.random.default_rng(seed)
    pts = []
    for k in range(12):
        t = k / 11
        pts.append((x + math.sin(t * 1.4) * h * lean, y - t * h))
    for k in range(len(pts) - 1):
        wdt = int(10 * (1 - k / 14) * h / 400) + 2
        d.line([pts[k], pts[k + 1]], fill=col, width=wdt)
    tx, ty = pts[-1]
    for i in range(fronds):
        a = math.pi * (i / (fronds - 1)) * 1.25 - math.pi * 1.12 + rnd.uniform(-0.12, 0.12)
        ln = h * rnd.uniform(0.24, 0.34)
        cl = []
        for k in range(13):
            t = k / 12
            cl.append((tx + math.cos(a) * ln * t, ty + math.sin(a) * ln * t + (t ** 2) * ln * 0.6))
        left, right = [], []
        for k, (px, py) in enumerate(cl):
            t = k / 12
            if k < 12:
                dx, dy = cl[k + 1][0] - px, cl[k + 1][1] - py
            nl = math.hypot(dx, dy) + 1e-6
            nx, ny = -dy / nl, dx / nl
            wd = ln * 0.11 * math.sin(math.pi * min(1, t * 1.15)) + 1
            jag = 1.0 + (0.55 if k % 2 else -0.25)  # serrated leaflets
            droop = ln * 0.05 * t
            left.append((px + nx * wd * jag, py + ny * wd * jag + droop))
            right.append((px - nx * wd * jag, py - ny * wd * jag + droop))
        d.polygon(left + right[::-1], fill=col)
    d.ellipse([tx - h * 0.02, ty - h * 0.015, tx + h * 0.02, ty + h * 0.025], fill=col)


def water(img_above, y0, tint="#0b1830", seed=0, ripple=6):
    """Reflect everything above y0 into a water band below it."""
    src = img_above.crop((0, 0, W, y0)).transpose(Image.FLIP_TOP_BOTTOM)
    hh = H - y0
    src = src.resize((W, hh))
    a = np.asarray(src).astype(np.float32)
    # horizontal ripple displacement
    rows = np.arange(hh)
    off = (np.sin(rows * 0.35 + seed) * ripple * (rows / hh + 0.2)).astype(int)
    for r in range(hh):
        a[r] = np.roll(a[r], off[r], axis=0)
    a[..., :3] = a[..., :3] * 0.55 + np.array(hx(tint)[:3]) * 0.45
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    L = layer()
    L.paste(out, (0, y0))
    # horizontal glints
    d = ImageDraw.Draw(L)
    rnd = np.random.default_rng(seed)
    for _ in range(160):
        x, y = rnd.uniform(0, W), rnd.uniform(y0, H)
        ln = rnd.uniform(8, 60) * (y - y0) / hh + 4
        d.line([(x, y), (x + ln, y)], fill=(255, 255, 255, int(rnd.uniform(15, 60))), width=1)
    return L


def road(vp, near_w, col, y_bottom=H, line="#f4e6c8", dashes=14, edge="#000000"):
    L = layer()
    d = ImageDraw.Draw(L)
    vx, vy = vp
    d.polygon([(vx - 6, vy), (vx + 6, vy), (W / 2 + near_w / 2, y_bottom), (W / 2 - near_w / 2, y_bottom)], fill=hx(col))
    for k in range(dashes):
        t0, t1 = (k / dashes) ** 2.2, ((k + 0.45) / dashes) ** 2.2
        y0, y1 = vy + (y_bottom - vy) * t0, vy + (y_bottom - vy) * t1
        w0, w1 = 1 + 10 * t0, 1 + 10 * t1
        x0, x1 = vx + (W / 2 - vx) * t0, vx + (W / 2 - vx) * t1
        d.polygon([(x0 - w0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1 - w1, y1)], fill=hx(line, 220))
    for s in (-1, 1):
        d.line([(vx + s * 6, vy), (W / 2 + s * near_w / 2, y_bottom)], fill=hx(line, 160), width=3)
    return L


def neon_sign(d, x, y, w, h, col, seed=0):
    """Abstract neon sign (no real text): a frame + glyph bars."""
    rnd = np.random.default_rng(seed)
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, outline=hx(col), width=4)
    n = int(rnd.integers(2, 5))
    for k in range(n):
        gx = x + 12 + k * (w - 24) / n
        gw = (w - 24) / n - 10
        kind = int(rnd.integers(3))
        if kind == 0:
            d.rectangle([gx, y + h * 0.3, gx + gw, y + h * 0.7], outline=hx(col), width=3)
        elif kind == 1:
            d.line([(gx, y + h * 0.75), (gx + gw / 2, y + h * 0.25), (gx + gw, y + h * 0.75)], fill=hx(col), width=3)
        else:
            d.ellipse([gx, y + h * 0.25, gx + gw, y + h * 0.75], outline=hx(col), width=3)


def haze(img, col, amount=0.25, y0=0.4, y1=1.0, seed=0):
    n = fbm(W, H, base=3, octaves=4, seed=seed)
    yy = np.linspace(0, 1, H)[:, None]
    m = np.clip((yy - y0) / max(1e-3, y1 - y0), 0, 1) * (0.6 + 0.4 * n) * amount
    a = np.asarray(img).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 - m[..., None]) + np.array(hx(col)[:3]) * m[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def film(img, grain=0.06, halation=0.35, vignette=0.35, seed=0):
    """Painted-35mm finish: halation (red glow around brights), grain, vignette."""
    rgb = img.convert("RGB")
    a = np.asarray(rgb).astype(np.float32) / 255
    lum = a.max(-1)
    bright = np.clip((lum - 0.7) / 0.3, 0, 1)
    hal = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
    h = np.asarray(hal).astype(np.float32)[..., None] / 255
    a = a + h * np.array([1.0, 0.35, 0.18]) * halation
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - vignette * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) * 0.5
    a *= v[..., None]
    rng = np.random.default_rng(seed)
    a += (rng.normal(0, 1, (H, W, 1)) * grain * 0.5)
    return Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))


# ------------------------------------------------------------------ locations
def city_dusk():
    """The beach city at dusk: palms, gradient sky, high-rise skyline on the sand."""
    sky = gradient([(0, "#0d1b4a"), (0.35, "#3b2a78"), (0.6, "#a5407e"), (0.74, "#f0748a"), (0.8, "#ffb28a")], seed=1)
    sky = glow(sky, [(1000, 780, 320, "#ff9a7a", 140)], blur=120)
    sky = stars(sky, 140, seed=2, ymax=0.35)
    far = skyline(760, 0, 60, 200, 40, 110, "#2a1d4a", seed=3, win=["#ffd08a", "#ff7fbf", "#7fe8ff"], win_p=0.25, x0=500, x1=1500)
    mid = skyline(770, 0, 120, 380, 60, 140, "#1b1433", seed=4, win=["#ffd08a", "#ff6fae", "#8af0ff", "#fff1c8"], win_p=0.32, spire=0.25, x0=620, x1=1380)
    seaL = layer()
    sea = water(Image.alpha_composite(Image.alpha_composite(sky, far), mid), 772, tint="#1a1440", seed=5)
    seaL = Image.alpha_composite(seaL, sea)
    near = layer()
    d = ImageDraw.Draw(near)
    d.polygon([(0, 950), (700, 925), (1300, 935), (W, 920), (W, H), (0, H)], fill=hx("#2a1f3a"))  # beach dune
    for k in range(6):  # surf lines
        d.line([(0, 905 + k * 7), (W, 895 + k * 7)], fill=hx("#ffb2c8", 40 + 10 * k), width=2)
    fg = layer()
    d2 = ImageDraw.Draw(fg)
    palm2d(d2, 210, 1090, 760, hx("#0c0812"), lean=0.1, seed=1)
    palm2d(d2, 420, 1090, 560, hx("#0c0812"), lean=-0.06, seed=2)
    palm2d(d2, 1720, 1090, 680, hx("#0c0812"), lean=-0.12, seed=3)
    return dict(sky=sky, far=far, mid=mid, sea=seaL, near=near, fg=fg), dict(grain=0.05, halation=0.4)


def causeway_night():
    sky = gradient([(0, "#03040c"), (0.4, "#0b1030"), (0.62, "#262055"), (0.7, "#5a2a6e")], seed=11)
    sky = stars(sky, 300, seed=12, ymax=0.55)
    # spectrum bands in the sky (the song)
    bands = layer()
    d = ImageDraw.Draw(bands)
    for i in range(48):
        x = i * W / 48
        hgt = 40 + 160 * abs(math.sin(i * 0.37)) * (0.6 + 0.4 * math.sin(i * 1.3))
        d.rectangle([x + 4, 690 - hgt, x + W / 48 - 4, 690], fill=hx("#3a7bff", 40))
    far = skyline(700, 0, 90, 300, 30, 90, "#120e26", seed=13, win=["#ff5fa8", "#5ff4ff", "#ffd27a"], win_p=0.4, eq=True)
    far = glow(far, [(960, 690, 600, "#ff3f9a", 60)], blur=90)
    sea = water(Image.alpha_composite(Image.alpha_composite(sky, bands), far), 705, tint="#060a1e", seed=14, ripple=10)
    mid = layer()
    d = ImageDraw.Draw(mid)
    # bridge deck in perspective from right-near to left-far
    d.polygon([(0, 760), (W, 840), (W, 905), (0, 778)], fill=hx("#0b0b14"))
    d.line([(0, 758), (W, 836)], fill=hx("#5ff4ff", 200), width=3)  # rail light
    for k in range(18):
        t = k / 17
        x = t ** 1.6 * W
        y = 760 + (840 - 760) * (x / W)
        hh = 40 + 220 * (x / W) ** 1.4
        d.line([(x, y), (x, y - hh)], fill=hx("#14141f"), width=int(2 + 6 * x / W))
        d.ellipse([x - 4 - 8 * x / W, y - hh - 4, x + 4 + 8 * x / W, y - hh + 4], fill=hx("#ffd9a0"))
    mid = glow(mid, [(t ** 1.6 * W, 760 + 80 * t ** 1.6 - (40 + 220 * t ** 2.24), 10 + 30 * t, "#ffcf8a", 180) for t in np.linspace(0, 1, 18)], blur=16)
    near = layer()
    d = ImageDraw.Draw(near)
    d.polygon([(0, 1080), (0, 960), (W, 1010), (W, 1080)], fill=hx("#08080e"))
    return dict(sky=sky, bands=bands, far=far, sea=sea, mid=mid, near=near), dict(grain=0.07, halation=0.5)


def ocean_road_night():
    sky = gradient([(0, "#06081a"), (0.5, "#151a44"), (0.66, "#3d2a6a")], seed=21)
    sky = stars(sky, 160, seed=22, ymax=0.45)
    sea = layer()
    sd = ImageDraw.Draw(sea)
    sd.rectangle([0, 600, 760, H], fill=hx("#0a1230"))
    for k in range(40):
        y = 610 + k * 12
        sd.line([(0, y), (760 - k * 4, y + 6)], fill=hx("#5ff4ff", 25 + k), width=1)
    deco = layer()
    d = ImageDraw.Draw(deco)
    cols = ["#f3b5c8", "#9fe3dc", "#f6e3b4", "#c6b5f2"]
    x = 900
    rnd = np.random.default_rng(23)
    while x < W + 50:
        w = rnd.uniform(180, 300)
        hgt = rnd.uniform(220, 360)
        c = cols[int(rnd.integers(4))]
        shade = tuple(int(v * 0.42) for v in hx(c)[:3])
        d.rectangle([x, 640 - hgt, x + w, 660], fill=shade + (255,))
        d.rectangle([x, 640 - hgt, x + w, 640 - hgt + 18], fill=tuple(int(v * 0.6) for v in hx(c)[:3]) + (255,))
        for b in range(3):  # deco speed lines
            d.line([(x + 10, 640 - hgt + 34 + b * 10), (x + w - 10, 640 - hgt + 34 + b * 10)], fill=hx(c, 160), width=2)
        neon_sign(d, x + w * 0.2, 640 - hgt * 0.62, w * 0.6, 50, ["#ff4fa0", "#4ff6ff", "#ffcf4f"][int(rnd.integers(3))], seed=int(x))
        for wy in range(int(640 - hgt * 0.4), 640, 34):
            for wx in range(int(x + 16), int(x + w - 20), 38):
                d.rectangle([wx, wy, wx + 18, wy + 14], fill=hx("#ffd58a", int(rnd.uniform(60, 220))))
        x += w + rnd.uniform(10, 40)
    deco = glow(deco, [(1400, 420, 500, "#ff4fa0", 50)], blur=80)
    rd = road((780, 600), 2600, "#14121e")
    fg = layer()
    d = ImageDraw.Draw(fg)
    for i, (px, ph) in enumerate([(980, 520), (1230, 640), (1600, 820), (60, 900)]):
        palm2d(d, px, 680 + (ph - 520) * 0.9, ph, hx("#07060c"), lean=0.08 * (1 if i % 2 else -1), seed=30 + i)
    return dict(sky=sky, sea=sea, deco=deco, road=rd, fg=fg), dict(grain=0.06, halation=0.45)


def freeway_dawn():
    """The ending: empty freeway to the horizon; the first edge of the sun = sticker curve."""
    sky = gradient([(0, "#7f9cc6"), (0.4, "#c3c9dc"), (0.56, "#f4c9b0"), (0.6, "#ffd6a8")], seed=31)
    sun = layer()
    d = ImageDraw.Draw(sun)
    cx, cy, r = 980, 688, 120
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=hx("#f2b33c"))
    d.rectangle([0, 601, W, H], fill=(0, 0, 0, 0))  # only the top edge shows above the horizon line
    sun = glow(sun, [(cx, 600, 200, "#ffb84a", 120)], blur=70)
    hills = layer()
    d = ImageDraw.Draw(hills)
    d.polygon([(0, 610), (300, 585), (700, 600), (1250, 590), (1600, 575), (W, 600), (W, 640), (0, 640)], fill=hx("#8c8aa8"))
    ground = layer()
    d = ImageDraw.Draw(ground)
    d.rectangle([0, 600, W, H], fill=hx("#6b6f84"))
    d.polygon([(0, 640), (W, 640), (W, H), (0, H)], fill=hx("#5d6176"))
    rd = road((980, 600), 2400, "#3d4052", line="#fff2d6", dashes=18)
    # sun glint on the road
    rd = glow(rd, [(980, 640, 60, "#ffc04a", 120), (980, 700, 30, "#ffd37a", 90)], blur=20)
    rails = layer()
    d = ImageDraw.Draw(rails)
    for s in (-1, 1):
        d.line([(980 + s * 20, 602), (W / 2 + s * 1500, H)], fill=hx("#b9bccb"), width=6)
        for k in range(16):
            t = (k / 16) ** 2
            x = 980 + s * 20 + (W / 2 + s * 1500 - 980 - s * 20) * t
            y = 602 + (H - 602) * t
            d.line([(x, y), (x, y - 4 - 40 * t)], fill=hx("#9fa3b5"), width=int(1 + 5 * t))
    return dict(sky=sky, sun=sun, hills=hills, ground=ground, road=rd, rails=rails), dict(grain=0.04, halation=0.3, vignette=0.2)


def _mixc(a, b, t):
    a, b = hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def _glyphs(d, box, col, rnd, vertical=True):
    """Abstract neon glyphs (no letters): rings, chevrons, bars, stars."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    n = int(rnd.integers(2, 5))
    lw = max(1, int(min(w, h) * 0.08))
    for k in range(n):
        if vertical:
            cx, cy, r = (x0 + x1) / 2, y0 + (k + 0.5) * h / n, min(w, h / n) * 0.32
        else:
            cx, cy, r = x0 + (k + 0.5) * w / n, (y0 + y1) / 2, min(h, w / n) * 0.32
        kind = int(rnd.integers(4))
        if kind == 0:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=lw)
        elif kind == 1:
            d.line([(cx - r, cy + r * 0.5), (cx, cy - r * 0.6), (cx + r, cy + r * 0.5)], fill=col, width=lw)
        elif kind == 2:
            d.line([(cx - r, cy), (cx + r, cy)], fill=col, width=lw)
            d.line([(cx, cy - r), (cx, cy + r)], fill=col, width=lw)
        else:
            d.rectangle([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], outline=col, width=lw)


def neon_street():
    """v2: a one-point-perspective neon street in the beach city, after rain.
    Deep facades with lit windows and shopfronts, blade signs with abstract
    glyphs, cables, a hanging signal, steam, and a wet road that smears every
    light into long reflections."""
    from lib2d import paint as Pn
    S = Pn.Street(vp=(960, 470), cam_h=1.7, f=1050)
    rnd = np.random.default_rng(41)
    fog = "#3a1d4a"
    sky = gradient([(0, "#040b12"), (0.3, "#0b2230"), (0.44, "#3a1a46"), (0.5, "#7a2a5a")], seed=41)
    sky = glow(sky, [(960, 470, 260, "#ff4fa0", 90), (960, 470, 120, "#ffb36a", 80)], blur=90)
    far = skyline(476, 0, 30, 150, 14, 40, "#24123a", seed=44, win=["#ff9ad0", "#7ff0ff", "#ffd08a"], win_p=0.3, x0=780, x1=1140)
    far = glow(far, [(960, 450, 200, "#ff6fb0", 50)], blur=60)
    bld, lit, refl = layer(), layer(), layer()
    db, dl, dr = ImageDraw.Draw(bld), ImageDraw.Draw(lit), ImageDraw.Draw(refl)
    signs_glow, refl_glow = [], []
    wins = [hx("#ffd08a", 210), hx("#7ff0ff", 170), hx("#ff9ad0", 170), hx("#fff1c8", 220)]
    neon = ["#ff3c6a", "#3cf0d8", "#ffd45a", "#ff5fd0", "#7a7aff", "#ff9a3c"]
    segs = []
    for side in (-1, 1):
        segs.append((side, 1.2, 9.5, 60.0))  # the near corner building: dark, few lights
        z = 10.0
        while z < 240:
            ln = float(rnd.uniform(9, 22))
            segs.append((side, z, z + ln, float(rnd.uniform(12, 46)) * (1.0 if rnd.random() > 0.2 else 1.6)))
            z += ln + float(rnd.uniform(0, 1.5))
    for side, z0, z1, h in sorted(segs, key=lambda q: -q[1]):  # far to near
        x = side * 7.5
        t = min(1.0, z0 / 200)
        base = ["#14202a", "#1d1530", "#162a2c", "#231a2a"][int(rnd.integers(4))]
        near = z0 < 5
        S.facade(db, x, z0, z1, h, _mixc(base if not near else "#080b10", fog, t * 0.85), side_fill=_mixc("#0c1218", fog, t * 0.8),
                 win=[c[:3] + (int(c[3] * (1 - t * 0.5) * (0.5 if near else 1)),) for c in wins], rnd=rnd, win_p=0.38 if not near else 0.1,
                 shop=None if near else _mixc(["#ffcf8a", "#9ff6ff", "#ff9ac8"][int(rnd.integers(3))], fog, t * 0.5)[:3] + (200,))
        for zz in np.linspace(z0 + 0.3, z1 - 0.3, max(2, int((z1 - z0) / 1.6))):  # shopfront mullions
            db.line([S.p(x, 0.3, zz), S.p(x, 3.0, zz)], fill=_mixc("#05070a", fog, t * 0.7), width=max(1, int(40 / zz)))
        # cornice line
        S.quad(db, [(x, h - 0.6, z0), (x, h, z0), (x, h, z1), (x, h - 0.6, z1)], _mixc("#2c3a44", fog, t * 0.8))
        # awning over the shop
        aw = _mixc(["#c23a5a", "#2a8a8a", "#d08a2a"][int(rnd.integers(3))], fog, t * 0.6)
        S.quad(db, [(x, 3.3, z0 + 0.5), (x - side * 1.6, 2.8, z0 + 0.5), (x - side * 1.6, 2.8, z1 - 0.5), (x, 3.3, z1 - 0.5)], aw)
        # lights reflected in the road (same geometry, mirrored below the ground)
        for zz in np.linspace(z0 + 0.5, z1 - 0.5, 4):
            a0, b0 = S.p(x, -0.3, zz), S.p(x, -3.0, zz)
            dr.line([a0, b0], fill=hx("#ffcf8a", int(90 * (1 - t))), width=max(1, int(8 * (1 - t))))
        # blade signs
        if rnd.random() < 0.8 and 8 < z0 < 160:
            zz = z0 + float(rnd.uniform(1, max(1.5, z1 - z0 - 1)))
            y0 = float(rnd.uniform(4.5, 8))
            y1 = y0 + float(rnd.uniform(4, 9))
            c = neon[int(rnd.integers(len(neon)))]
            S.blade(dl, x, y0, y1, zz, 1.4, hx("#0a0a12", 255))
            pa, pb = S.p(x - side * 0.15, y1 - 0.2, zz), S.p(x - side * 1.25, y0 + 0.2, zz)
            box = [min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])]
            dl.rectangle(box, outline=hx(c), width=max(1, int((box[2] - box[0]) * 0.07)))
            _glyphs(dl, box, hx(c), rnd)
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            signs_glow.append((cx, cy, (box[3] - box[1]) * 0.6, c, int(110 * (1 - t * 0.6))))
            # mirrored in the wet road
            ra, rb = S.p(x - side * 0.7, -y0, zz), S.p(x - side * 0.7, -y1, zz)
            dr.line([ra, rb], fill=hx(c, int(150 * (1 - t * 0.5))), width=max(2, int(box[2] - box[0]) // 2))
        # wide sign band over the shop
        if rnd.random() < 0.5 and 8 < z0 < 120:
            c = neon[int(rnd.integers(len(neon)))]
            pa, pb = S.p(x, 4.4, z0 + 1.5), S.p(x, 3.5, min(z1, z0 + 7))
            box = [min(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[0], pb[0]), max(pa[1], pb[1])]
            if box[2] - box[0] > 48 and box[3] - box[1] > 14:
                neon_sign(dl, box[0], box[1], box[2] - box[0], box[3] - box[1], c, seed=int(z0))
                signs_glow.append(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) * 0.5, c, 70))
    lit = glow(lit, signs_glow, blur=26)
    # ground: road, sidewalks, curbs, lane marks, crosswalk, manholes
    ground = layer()
    dg = ImageDraw.Draw(ground)
    S.quad(dg, [(-7.5, 0, 0.6), (7.5, 0, 0.6), (7.5, 0, 400), (-7.5, 0, 400)], hx("#0b1116"))
    S.quad(dg, [(-5.0, 0, 0.6), (5.0, 0, 0.6), (5.0, 0, 400), (-5.0, 0, 400)], hx("#0d1a20"))
    for sx in (-5.0, 5.0):
        S.quad(dg, [(sx, 0, 0.6), (sx + 0.2 * np.sign(sx), 0, 0.6), (sx + 0.2 * np.sign(sx), 0, 400), (sx, 0, 400)], hx("#3a4650"))
    for k in range(40):
        za = 3 + k * 6
        S.quad(dg, [(-0.08, 0, za), (0.08, 0, za), (0.08, 0, za + 3), (-0.08, 0, za + 3)], hx("#e8d08a", 200))
    for k in range(9):
        xa = -4.4 + k * 1.0
        S.quad(dg, [(xa, 0, 2.2), (xa + 0.55, 0, 2.2), (xa + 0.55, 0, 4.0), (xa, 0, 4.0)], hx("#d8dde0", 170))
    for zz in (14, 42):
        c = S.p(1.5, 0, zz)
        rx = 0.5 * S.f / zz
        dg.ellipse([c[0] - rx, c[1] - rx * 0.12, c[0] + rx, c[1] + rx * 0.12], fill=hx("#1d2a30"))
    # wet road: reflections smeared downward, a few bright puddles
    sky_ref = sky.crop((0, 0, W, 470)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, H - 470))
    wet = layer()
    wet.paste(sky_ref, (0, 470))
    wet = Image.alpha_composite(wet, refl)
    lit_ref = lit.crop((0, 0, W, 470)).transpose(Image.FLIP_TOP_BOTTOM)
    wet.alpha_composite(lit_ref.resize((W, int((H - 470) * 1.0))), (0, 470))
    wet = Pn.vsmear(wet.filter(ImageFilter.GaussianBlur(3)), 470, length=90, strength=0.85)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([S.p(-7.5, 0, 0.6), S.p(7.5, 0, 0.6), S.p(7.5, 0, 400), S.p(-7.5, 0, 400)], fill=150)
    pud = Image.new("L", (W, H), 0)
    dp = ImageDraw.Draw(pud)
    for _ in range(14):
        zz, xx = float(rnd.uniform(3, 40)), float(rnd.uniform(-4.5, 4.5))
        c = S.p(xx, 0, zz)
        rx = float(rnd.uniform(0.6, 1.8)) * S.f / zz
        dp.ellipse([c[0] - rx, c[1] - rx * 0.1, c[0] + rx, c[1] + rx * 0.1], fill=105)
    m = ImageChops.add(m, pud.filter(ImageFilter.GaussianBlur(4)))
    wet.putalpha(ImageChops.multiply(wet.split()[3], m))
    # overhead: cables, string lights, a hanging signal
    over = layer()
    do = ImageDraw.Draw(over)
    bulbs = []
    for k, (zz, hh) in enumerate(((9, 9.5), (16, 11), (27, 12), (44, 12.5), (70, 13))):
        a0, b0 = S.p(-7.5, hh, zz), S.p(7.5, hh, zz)
        pts = [(a0[0] + (b0[0] - a0[0]) * t, a0[1] + (b0[1] - a0[1]) * t + math.sin(t * math.pi) * 900 / zz * 0.9) for t in np.linspace(0, 1, 24)]
        do.line(pts, fill=hx("#05070a"), width=max(1, int(30 / zz)))
        if k in (1, 2, 3):
            for pnt in pts[2:-2:2]:
                r = max(1.5, 30 / zz)
                do.ellipse([pnt[0] - r, pnt[1] - r + 2, pnt[0] + r, pnt[1] + r + 2], fill=hx("#ffe2a0"))
                bulbs.append((pnt[0], pnt[1] + 2, r * 3, "#ffc27a", 90))
    sig = S.p(0, 10.5, 22)
    sw = 0.45 * S.f / 22
    do.rectangle([sig[0] - sw / 2, sig[1], sig[0] + sw / 2, sig[1] + sw * 2.6], fill=hx("#0a0c10"))
    do.ellipse([sig[0] - sw * 0.3, sig[1] + sw * 0.2, sig[0] + sw * 0.3, sig[1] + sw * 0.8], fill=hx("#ff2a3a"))
    bulbs.append((sig[0], sig[1] + sw * 0.5, sw * 1.6, "#ff2a3a", 160))
    over = glow(over, bulbs, blur=14)
    # steam from a manhole, mid street
    steam = layer()
    ds = ImageDraw.Draw(steam)
    c = S.p(1.5, 0, 14)
    for k in range(26):
        t = k / 25
        r = 18 + 140 * t
        ds.ellipse([c[0] - r + 60 * t * math.sin(k), c[1] - 40 - 520 * t - r * 0.6, c[0] + r + 60 * t * math.sin(k), c[1] - 40 - 520 * t + r * 0.6],
                   fill=(220, 210, 235, int(60 * (1 - t))))
    steam = steam.filter(ImageFilter.GaussianBlur(22))
    # foreground silhouettes: signal pole + lamp (left), palm (right)
    fg = layer()
    df = ImageDraw.Draw(fg)
    df.rectangle([150, 120, 176, H], fill=hx("#030406"))
    df.rectangle([176, 160, 520, 178], fill=hx("#030406"))
    df.rectangle([470, 178, 520, 320], fill=hx("#06080c"))
    for k, cc in enumerate(("#3a0a0a", "#3a2a0a", "#0aff9a")):
        df.ellipse([480, 188 + k * 44, 510, 218 + k * 44], fill=hx(cc))
    palm2d(df, 1830, 1100, 980, hx("#030406"), lean=-0.08, seed=9, fronds=10)
    fg = glow(fg, [(495, 291, 40, "#2affb0", 150)], blur=18)
    haze_l = Pn.radial((W, H), (960, 470), (900, 420), hx("#ff6fb0"), a0=70)
    return dict(sky=sky, far=far, haze=haze_l, buildings=bld, signs=lit, ground=ground, wet=wet, steam=steam, overhead=over, fg=fg), \
        dict(grain=0.08, halation=0.6)

def petrol_station_3am():
    bg = gradient([(0, "#02040a"), (0.7, "#0a1020"), (1, "#0d1424")], seed=51)
    bg = stars(bg, 80, seed=52, ymax=0.3)
    canopy = layer()
    d = ImageDraw.Draw(canopy)
    d.polygon([(260, 250), (1660, 250), (1720, 330), (200, 330)], fill=hx("#d9dde6"))
    d.rectangle([200, 330, 1720, 352], fill=hx("#2a7fd4"))
    for x in range(380, 1600, 240):
        d.rectangle([x, 340, x + 120, 352], fill=hx("#f4fbff"))
    for x in (420, 1500):
        d.rectangle([x - 18, 352, x + 18, 900], fill=hx("#c9ced8"))
    light = layer()
    dl = ImageDraw.Draw(light)
    dl.polygon([(240, 352), (1680, 352), (1920, 980), (0, 980)], fill=(210, 245, 255, 46))
    light = light.filter(ImageFilter.GaussianBlur(30))
    ground = layer()
    d = ImageDraw.Draw(ground)
    d.rectangle([0, 820, W, H], fill=hx("#1b2230"))
    d.ellipse([240, 840, 1680, 1060], fill=hx("#3a4a5a"))
    for x in range(100, W, 300):  # bay lines
        d.line([(x, 900), (x - 120, H)], fill=hx("#e8e2c8", 120), width=4)
    return dict(bg=bg, light=light, canopy=canopy, ground=ground), dict(grain=0.08, halation=0.4)


def room_red_blinds(morning=False):
    """His sleepless room: red light through blinds = prison bars.
    morning=True: the same room in the rise, blinds open, soft daylight."""
    if not morning:
        wall = gradient([(0, "#2a0605"), (0.6, "#4a0c08"), (1, "#1a0404")], seed=61)
    else:
        wall = gradient([(0, "#c8c2b8"), (0.6, "#e6dccb"), (1, "#a89e90")], seed=61)
    win = layer()
    d = ImageDraw.Draw(win)
    x0, y0, x1, y1 = 520, 160, 1180, 760
    if not morning:
        d.rectangle([x0, y0, x1, y1], fill=hx("#ff5a14"))
        for y in range(y0, y1, 22):
            d.rectangle([x0, y, x1, y + 12], fill=hx("#ff8a2a"))
            d.rectangle([x0, y + 12, x1, y + 22], fill=hx("#9a1a06"))
        d.rectangle([x0 + 320, y0, x0 + 340, y1], fill=hx("#3a0a06"))
        win = glow(win, [(850, 460, 420, "#ff4a10", 140)], blur=90)
    else:
        d.rectangle([x0, y0, x1, y1], fill=hx("#fff3d6"))
        for y in range(y0, y0 + 90, 14):  # blinds pulled up
            d.rectangle([x0, y, x1, y + 8], fill=hx("#d8cbb4"))
        d.rectangle([x0 + 320, y0, x0 + 340, y1], fill=hx("#8a8070"))
        win = glow(win, [(850, 460, 380, "#ffe9b8", 120)], blur=90)
    stripes = layer()
    d = ImageDraw.Draw(stripes)
    if not morning:
        for k in range(18):  # light stripes thrown across floor + wall
            y = 620 + k * 26
            d.polygon([(0, y), (W, y - 140), (W, y - 128), (0, y + 12)], fill=hx("#ff5a14", 110))
        stripes = stripes.filter(ImageFilter.GaussianBlur(3))
    else:
        d.polygon([(560, 1080), (1700, 1080), (1400, 760), (700, 760)], fill=hx("#fff0cc", 90))
        stripes = stripes.filter(ImageFilter.GaussianBlur(25))
    furn = layer()
    d = ImageDraw.Draw(furn)
    fc = "#120303" if not morning else "#5a5048"
    d.rectangle([0, 820, W, H], fill=hx(fc, 255))
    d.rectangle([1250, 700, 1900, 860], fill=hx(fc))  # bed
    d.rectangle([60, 300, 380, 860], fill=hx(fc))  # wardrobe
    return dict(wall=wall, window=win, furniture=furn, stripes=stripes), dict(grain=0.08, halation=0.5 if not morning else 0.2)


def garage():
    wall = gradient([(0, "#1a1714"), (0.7, "#2c2620"), (1, "#141210")], seed=71)
    peg = layer()
    d = ImageDraw.Draw(peg)
    d.rectangle([300, 200, 1100, 560], fill=hx("#3a3128"))
    for y in range(215, 560, 24):
        for x in range(315, 1100, 24):
            d.ellipse([x, y, x + 4, y + 4], fill=hx("#241e18"))
    tools = [(360, 240, 380, 420), (430, 240, 470, 380), (520, 240, 530, 480), (600, 250, 680, 300), (720, 240, 740, 450), (820, 240, 900, 330), (950, 240, 980, 500)]
    for t in tools:
        d.rectangle(t, fill=hx("#8a8f98"))
    bench = layer()
    d = ImageDraw.Draw(bench)
    d.rectangle([200, 620, 1300, 660], fill=hx("#5a4532"))
    d.rectangle([220, 660, 250, 980], fill=hx("#3a2c20"))
    d.rectangle([1250, 660, 1280, 980], fill=hx("#3a2c20"))
    floor = layer()
    d = ImageDraw.Draw(floor)
    d.rectangle([0, 900, W, H], fill=hx("#2a2622"))
    d.ellipse([500, 950, 1300, 1060], fill=hx("#1d1a17"))  # oil stain
    bulb = layer()
    bulb = glow(bulb, [(1480, 120, 40, "#ffe2a8", 255), (1480, 300, 600, "#ffcf80", 60)], blur=50, add=False)
    d = ImageDraw.Draw(bulb)
    d.line([(1480, 0), (1480, 100)], fill=hx("#111111"), width=3)
    d.ellipse([1462, 100, 1498, 140], fill=hx("#fff4d6"))
    return dict(wall=wall, pegboard=peg, bench=bench, floor=floor, bulb=bulb), dict(grain=0.08, halation=0.45)


def hospital_room():
    wall = gradient([(0, "#c9d1d8"), (0.7, "#dde3e8"), (1, "#aab3bc")], seed=81, noise=0.02)
    win = layer()
    d = ImageDraw.Draw(win)
    d.rectangle([1150, 180, 1650, 640], fill=hx("#9fb8d6"))
    d.line([(1400, 180), (1400, 640)], fill=hx("#e9eef2"), width=10)
    d.line([(1150, 410), (1650, 410)], fill=hx("#e9eef2"), width=10)
    win = glow(win, [(1400, 410, 360, "#cfe2ff", 120)], blur=80)
    floor = layer()
    d = ImageDraw.Draw(floor)
    d.rectangle([0, 860, W, H], fill=hx("#9aa4ae"))
    d.polygon([(1150, 860), (1650, 860), (1900, 1080), (900, 1080)], fill=hx("#c4d4e6", 160))
    curtain = layer()
    d = ImageDraw.Draw(curtain)
    for k in range(9):
        x = 40 + k * 34
        d.rectangle([x, 60, x + 30, 860], fill=hx("#b7c4cc" if k % 2 else "#a9b6bf"))
    return dict(wall=wall, window=win, floor=floor, curtain=curtain), dict(grain=0.05, halation=0.15, vignette=0.25)


def _flame(d, cx, base, h, w, col, rnd, tongues=7):
    """One flame layer: a teardrop body with licking tongues on top."""
    pts = []
    N = 90
    for k in range(N + 1):
        t = k / N  # 0..1 around: left base -> tip(s) -> right base
        a = math.pi * t
        r = math.sin(a)
        x = cx - w * math.cos(a) * (0.55 + 0.45 * (1 - r))
        lick = 0.0
        for j in range(tongues):
            u = (t * tongues - j)
            lick += math.exp(-((u - 0.5) * 3.2) ** 2) * rnd.uniform(0.35, 1.0) * (0.4 + 0.6 * r)
        y = base - h * (0.18 + 0.55 * r ** 1.6 + 0.45 * lick * r)
        pts.append((x + rnd.uniform(-w, w) * 0.03, y))
    pts += [(cx + w * 0.55, base), (cx + w * 0.3, base + w * 0.12), (cx - w * 0.3, base + w * 0.12), (cx - w * 0.55, base)]
    d.polygon(pts, fill=col)


def moth_lot():
    """v2 (V5/V9): the empty lot under the freeway at 3am. One sodium lamp with
    moths circling it, a torn chain-link fence, cracked asphalt and weeds, the
    distant city, and the giant flame pulsing with the beat, raining embers."""
    from lib2d import paint as Pn
    rnd = np.random.default_rng(91)
    R = __import__("random").Random(91)
    sky = gradient([(0, "#040208"), (0.45, "#120612"), (0.6, "#2a0c16"), (0.64, "#3a1418")], seed=91)
    sky = stars(sky, 120, seed=92, ymax=0.4, col="#ffd9c8")
    city = skyline(650, 0, 40, 170, 30, 90, "#14070c", seed=93, win=["#ffb06a", "#ff6a5a"], win_p=0.12)
    city = glow(city, [(600, 640, 500, "#ff5a2a", 40)], blur=80)
    # the freeway overpass crossing the sky (upper left), pillars down to the lot
    over = layer()
    do = ImageDraw.Draw(over)
    do.polygon([(0, 210), (1100, 330), (1100, 380), (0, 290)], fill=hx("#08040a"))
    do.polygon([(0, 290), (1100, 380), (1100, 392), (0, 304)], fill=hx("#1a0c10"))
    for x in (130, 520, 880):
        yt = 290 + x * 0.082
        do.polygon([(x - 34, yt), (x + 34, yt), (x + 26, 700), (x - 26, 700)], fill=hx("#0a0508"))
    for x in range(40, 1100, 170):
        y = 205 + x * 0.109
        do.line([(x, y), (x, y - 40)], fill=hx("#08040a"), width=4)
        do.ellipse([x - 6, y - 46, x + 6, y - 38], fill=hx("#ffb45a"))
    over = glow(over, [(x, 165 + x * 0.109, 26, "#ff9a3a", 140) for x in range(40, 1100, 170)], blur=16)
    # ground: cracked asphalt, faded bay lines, weeds, light pools
    ground = gradient([(0, "#0a0507"), (0.62, "#0c0608"), (0.66, "#160a0b"), (1, "#0d0708")], seed=94)
    ground = ground.crop((0, 0, W, H))
    gm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(gm).polygon([(0, 700), (W, 690), (W, H), (0, H)], fill=255)
    ground.putalpha(gm)
    dg = ImageDraw.Draw(ground)
    for x in range(-200, W + 200, 260):  # faded bay lines in perspective
        dg.line([(960 + (x - 960) * 0.35, 700), (x, H)], fill=hx("#5a4a3a", 70), width=4)
    for _ in range(40):  # cracks: random walks
        x, y = R.uniform(0, W), R.uniform(720, H)
        pts = [(x, y)]
        for _k in range(R.randint(4, 12)):
            x += R.uniform(-40, 40)
            y += R.uniform(-8, 12)
            pts.append((x, y))
        dg.line(pts, fill=hx("#030203", 200), width=R.choice([1, 2, 2, 3]))
    cx, base = 1240, 900
    ground = Image.alpha_composite(ground, Pn.radial((W, H), (cx, base), (900, 220), hx("#ff6a2a"), a0=150))
    ground = Image.alpha_composite(ground, Pn.radial((W, H), (cx, base + 10), (380, 90), hx("#ffd27a"), a0=170))
    ground = Image.alpha_composite(ground, Pn.radial((W, H), (380, 960), (300, 80), hx("#ff9a3a"), a0=110))
    ground.putalpha(ImageChops.multiply(ground.split()[3], gm))
    # the sodium lamp + its light cone + moths
    lamp = layer()
    dl = ImageDraw.Draw(lamp)
    cone = layer()
    ImageDraw.Draw(cone).polygon([(372, 260), (396, 260), (640, 960), (120, 960)], fill=(255, 170, 80, 46))
    cone = cone.filter(ImageFilter.GaussianBlur(26))
    lamp = Image.alpha_composite(lamp, cone)
    dl = ImageDraw.Draw(lamp)
    dl.rectangle([372, 250, 384, 980], fill=hx("#050304"))
    dl.polygon([(384, 238), (470, 246), (470, 262), (384, 262)], fill=hx("#050304"))
    dl.ellipse([432, 256, 466, 270], fill=hx("#ffd9a0"))
    moths = []
    for k in range(26):
        a = R.uniform(0, 2 * math.pi)
        rr = R.uniform(20, 120)
        x, y = 449 + math.cos(a) * rr, 290 + math.sin(a) * rr * 0.7
        s = R.uniform(3, 7)
        dl.polygon([(x, y), (x - s, y - s * 0.6), (x - s * 0.3, y + s * 0.2)], fill=hx("#f4e6d0", 220))
        dl.polygon([(x, y), (x + s, y - s * 0.6), (x + s * 0.3, y + s * 0.2)], fill=hx("#f4e6d0", 220))
        moths.append((x, y, s * 2, "#ffd9a0", 60))
    lamp = glow(lamp, [(449, 264, 70, "#ffb45a", 200), (449, 264, 22, "#fff0c8", 255)] + moths, blur=22)
    # chain-link fence across the lot (torn open where the flame is)
    fence = layer()
    df = ImageDraw.Draw(fence)
    ytop, ybot = 520, 760
    for x in range(-20, W + 20, 14):
        if 1080 < x < 1420:
            continue
        df.line([(x, ytop), (x + (ybot - ytop) * 0.6, ybot)], fill=hx("#6a5a5a", 70), width=1)
        df.line([(x, ybot), (x + (ybot - ytop) * 0.6, ytop)], fill=hx("#6a5a5a", 70), width=1)
    for x in range(0, W, 240):
        df.rectangle([x - 4, ytop - 10, x + 4, ybot + 20], fill=hx("#0c0809"))
    df.line([(0, ytop), (1080, ytop)], fill=hx("#1a1214"), width=5)
    df.line([(1420, ytop), (W, ytop)], fill=hx("#1a1214"), width=5)
    for k in range(6):  # curled torn wires
        x = 1080 + R.uniform(-10, 10)
        df.arc([x - 30, ytop + k * 38, x + 30, ytop + 40 + k * 38], 270, 90, fill=hx("#6a5a5a", 120), width=1)
    # the flame: outer red -> orange -> yellow -> white core, then glow
    flame = layer()
    dfl = ImageDraw.Draw(flame)
    for col, hh, ww, tg in (("#7a0a1e", 700, 330, 6), ("#c81a2a", 640, 290, 7), ("#ff4a1e", 560, 240, 7), ("#ff8a2a", 460, 190, 6),
                            ("#ffc24a", 340, 140, 5), ("#fff0b0", 220, 90, 4)):
        _flame(dfl, cx, base, hh, ww, hx(col, 235), R, tg)
    flame = flame.filter(ImageFilter.GaussianBlur(2.5))
    flame = Pn.strokes(flame, n=9000, size=(8, 28), seed=95, flow=-math.pi / 2, flow_var=0.35, jitter=0.05, alpha=170)
    flame = glow(flame, [(cx, base - 280, 520, "#ff5a2a", 120), (cx, base - 140, 260, "#ffd27a", 150)], blur=90)
    # embers + ash
    ash = layer()
    da = ImageDraw.Draw(ash)
    sparks = []
    for _ in range(260):
        x = cx + R.gauss(0, 220)
        y = base - R.uniform(100, 1000)
        r = R.uniform(1.2, 3.2)
        da.line([(x, y), (x + R.uniform(-6, 6), y + R.uniform(8, 22))], fill=hx("#ffb45a", R.randint(120, 255)), width=max(1, int(r)))
        if R.random() < 0.2:
            sparks.append((x, y, r * 4, "#ff8a3a", 90))
    for _ in range(420):
        x, y = R.uniform(0, W), R.uniform(0, H)
        r = R.uniform(0.8, 2.6)
        da.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(190, 172, 168, R.randint(40, 150)))
    ash = glow(ash, sparks, blur=8)
    # weeds and kerb silhouettes in the foreground
    fg = layer()
    dw = ImageDraw.Draw(fg)
    for _ in range(90):
        x = R.uniform(0, W)
        if 900 < x < 1600 and R.random() < 0.7:
            continue
        yb = R.uniform(1000, 1090)
        for _b in range(R.randint(3, 7)):
            hh = R.uniform(30, 110)
            lean = R.uniform(-30, 30)
            dw.polygon([(x - 3, yb), (x + 3, yb), (x + lean, yb - hh)], fill=hx("#050304"))
    dw.polygon([(0, 1040), (520, 1030), (560, H), (0, H)], fill=hx("#050304"))
    fg = glow(fg, [(cx, 1060, 500, "#ff5a2a", 25)], blur=60, add=True)
    return dict(sky=sky, city=city, overpass=over, ground=ground, fence=fence, lamp=lamp, flame=flame, ash=ash, fg=fg), dict(grain=0.09, halation=0.7)

def underwater():
    """V8: the hug, underwater, neon signs drifting like jellyfish."""
    bg = gradient([(0, "#1f6f78"), (0.5, "#0c3a48"), (1, "#03141c")], seed=101)
    rays = layer()
    d = ImageDraw.Draw(rays)
    for k in range(9):
        x = 200 + k * 200
        d.polygon([(x, 0), (x + 60, 0), (x + 260, H), (x + 120, H)], fill=(180, 255, 240, 22))
    rays = rays.filter(ImageFilter.GaussianBlur(20))
    jelly = layer()
    d = ImageDraw.Draw(jelly)
    rnd = np.random.default_rng(102)
    spots = []
    for i in range(9):
        x, y = rnd.uniform(100, W - 100), rnd.uniform(100, 800)
        w, h = rnd.uniform(80, 220), rnd.uniform(40, 90)
        c = ["#ff4fa0", "#ffd45a", "#5ff4ff"][i % 3]
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=20, outline=hx(c), width=4)
        for t in range(5):  # tentacles = dangling cables
            tx = x - w / 2 + 10 + t * (w - 20) / 4
            d.line([(tx, y + h / 2), (tx + rnd.uniform(-20, 20), y + h / 2 + rnd.uniform(60, 160))], fill=hx(c, 140), width=2)
        spots.append((x, y, w * 0.6, c, 80))
    jelly = glow(jelly, spots, blur=30)
    bubbles = layer()
    d = ImageDraw.Draw(bubbles)
    for _ in range(140):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 9)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 255, 250, 110), width=1)
    return dict(bg=bg, rays=rays, jelly=jelly, bubbles=bubbles), dict(grain=0.05, halation=0.4)


def sky_road():
    """V3: their road peels off into the stars over a sea of light."""
    sky = gradient([(0, "#02030c"), (0.6, "#120f3a"), (0.75, "#3a2470")], seed=111)
    sky = stars(sky, 700, seed=112, ymax=0.8)
    sea = layer()
    d = ImageDraw.Draw(sea)
    rnd = np.random.default_rng(113)
    for k in range(90):
        y = 760 + k * 3.6
        for _ in range(12):
            x = rnd.uniform(0, W)
            d.line([(x, y), (x + rnd.uniform(10, 80), y)], fill=hx(["#ffd45a", "#ff8fc8", "#8ff0ff"][k % 3], int(40 + k * 1.6)), width=2)
    ribbon = layer()
    d = ImageDraw.Draw(ribbon)
    pts_l, pts_r = [], []
    for k in range(60):
        t = k / 59
        x = 960 + math.sin(t * 2.6) * 380 * t
        y = H + 40 - t * 900
        w = 520 * (1 - t) ** 1.6 + 8
        pts_l.append((x - w, y))
        pts_r.append((x + w, y))
    d.polygon(pts_l + pts_r[::-1], fill=hx("#1b1640"))
    d.line(pts_l, fill=hx("#ffd45a", 220), width=3)
    d.line(pts_r, fill=hx("#ff8fc8", 220), width=3)
    ribbon = glow(ribbon, [(x, y, 20, "#ffd45a", 60) for x, y in pts_l[::6]], blur=14)
    return dict(sky=sky, sea=sea, ribbon=ribbon), dict(grain=0.05, halation=0.6)


def _tower(d, x, base, w, h, face, side, sw, rnd, band="#000000", lit=None, lit_p=0.2, crown=None):
    """Beach-city high-rise: lit face + shaded side, balcony bands, lit windows."""
    d.rectangle([x, base - h, x + w, base], fill=face)
    d.polygon([(x + w, base - h), (x + w + sw, base - h + sw * 0.25), (x + w + sw, base), (x + w, base)], fill=side)
    fl = max(4, int(h / 14))
    for k in range(fl):
        y = base - h + 10 + k * (h - 14) / fl
        d.rectangle([x + 3, y, x + w - 3, y + max(1, (h / fl) * 0.22)], fill=band)
        if lit and rnd.random() < 0.9:
            for j in range(max(2, int(w / 12))):
                if rnd.random() < lit_p:
                    xx = x + 4 + j * (w - 8) / max(2, int(w / 12))
                    d.rectangle([xx, y + (h / fl) * 0.3, xx + (w - 8) / max(2, int(w / 12)) * 0.7, y + (h / fl) * 0.75], fill=lit[int(rnd.integers(len(lit)))])
    if crown:
        d.polygon([(x + w * 0.2, base - h), (x + w * 0.5, base - h - h * 0.08), (x + w * 0.8, base - h)], fill=crown)


BEACH_MODES = {
    # sky stops, cloud lit/shadow, tower tint, sand, lit-window share, hut colour, silhouette colour, sun glow
    "dusk": ([(0, "#1b2a6a"), (0.25, "#4a3a8a"), (0.42, "#b04a8a"), (0.5, "#ff7a7a"), (0.53, "#ffb27a")], ("#ff9ab0", "#6a4a9a"),
             "#7a4a8a", "#c99a8a", 0.25, "#f6b5c8", "#2a1a3a", "#ffb27a"),
    "bluehour": ([(0, "#0a1440"), (0.3, "#1d2f7a"), (0.45, "#3d4fa0"), (0.5, "#8a7ac0"), (0.53, "#d8a0b8")], ("#a8b0e8", "#2a2f6a"),
                 "#2a3a7a", "#5a6488", 0.45, "#9aa0d0", "#0e1230", "#c8a0d8"),
    "night": ([(0, "#03040e"), (0.35, "#0a1030"), (0.48, "#1d1a4a"), (0.53, "#3a2460")], ("#3a3a7a", "#12143a"),
              "#14183a", "#2a2840", 0.5, "#3a3a6a", "#05060e", "#5a3a8a"),
}


def beach_dusk(mode="dusk"):
    """The beach at dusk: hi-rises lining the shore, the lifeguard hut, palms on
    the promenade, long surf lines, wet sand that mirrors the sky.
    mode 'bluehour' = beach_stop_bluehour (adds the low sea wall + road in front);
    mode 'night' = beach_pulloff_night (road pull-off, hut as a silhouette)."""
    SK, CL, TT, SAND, LITP, HUT, SIL, SUNC = BEACH_MODES[mode]
    rnd = np.random.default_rng(121)
    R = __import__("random").Random(121)
    hor = 560
    sky = gradient(SK, seed=121)
    if mode == "night":
        sky = stars(sky, 260, seed=122, ymax=0.45)
    clouds = layer()
    dc = ImageDraw.Draw(clouds)
    for k in range(9):  # long low cloud bands lit from below
        y = R.uniform(120, 430)
        x = R.uniform(-200, 1700)
        ln = R.uniform(300, 800)
        c = _mixc(CL[0], CL[1], (430 - y) / 330)
        for j in range(14):
            xx = x + j * ln / 14
            r = R.uniform(18, 42)
            dc.ellipse([xx - r * 2, y - r * 0.6, xx + r * 2, y + r * 0.45], fill=c[:3] + (200,))
    clouds = clouds.filter(ImageFilter.GaussianBlur(3))
    city = layer()
    d = ImageDraw.Draw(city)
    lit = [hx("#ffd08a"), hx("#fff1c8"), hx("#ff9ad0")]
    xs = 820
    k = 0
    while xs < W + 100:  # towers along the shore, growing toward camera (right)
        t = (xs - 820) / (W - 820)
        h = 120 + 520 * t ** 1.3 + R.uniform(-40, 60)
        w = 40 + 150 * t + R.uniform(-10, 20)
        base = hor + 10 + 160 * t
        face = _mixc(["#f3c9d6", "#f6e3c4", "#cfe6e2", "#e9d4f0"][k % 4], TT, (0.55 - 0.3 * t) if mode == "dusk" else 0.8 - 0.15 * t)
        side = _mixc(face, "#2a1d4a", 0.55)
        _tower(d, xs, base, w, h, face, side, 10 + 40 * t, rnd, band=_mixc(face, "#3a2a5a", 0.35), lit=lit, lit_p=LITP,
               crown=face if k % 3 == 0 else None)
        xs += w + R.uniform(4, 30)
        k += 1
    for x in range(0, 820, 26):  # far shore skyline across the bay
        h = R.uniform(8, 60)
        d.rectangle([x, hor - h, x + R.uniform(12, 24), hor + 2], fill=hx("#5a3a7a"))
    city = glow(city, [(1500, 300, 600, "#ff7aa0", 40)], blur=100)
    sea = layer()
    sea_src = Image.alpha_composite(Image.alpha_composite(sky, clouds), city)
    ref = sea_src.crop((0, 0, W, hor)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, 330))
    sea.paste(ref, (0, hor))
    a = np.asarray(sea).astype(np.float32)
    a[hor:hor + 330, :, :3] = a[hor:hor + 330, :, :3] * 0.55 + np.array(hx("#2a2a6a")[:3]) * 0.45
    sea = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(0, hor), (W, hor), (W, 700), (1300, 760), (700, 860), (0, 930)], fill=255)
    sea.putalpha(m)
    ds = ImageDraw.Draw(sea)
    for k in range(26):  # swell lines, denser toward the horizon
        t = (k / 25) ** 1.8
        y = hor + 6 + t * 330
        ds.line([(0, y + 60 * t), (W, y - 40 * t)], fill=hx("#ffd0e0", int(40 + 60 * t)), width=1 + int(2 * t))
    surf = layer()
    du = ImageDraw.Draw(surf)
    for k in range(4):  # foam where the waves break on the shore
        pts = [(x, 930 - k * 28 - (x / W) * (230 - k * 10) + 8 * math.sin(x / 60 + k)) for x in range(0, W + 40, 40)]
        du.line(pts, fill=hx("#fff4f0", 220 - k * 40), width=7 - k)
    sand = layer()
    dn = ImageDraw.Draw(sand)
    dn.polygon([(0, 930), (700, 860), (1300, 760), (W, 700), (W, H), (0, H)], fill=hx(SAND))
    wet = sky.crop((0, 0, W, 400)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, 260))
    wl = layer()
    wl.paste(wet, (0, 760))
    mm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mm).polygon([(0, 930), (700, 860), (1300, 760), (W, 700), (W, 820), (1300, 880), (700, 970), (0, 1030)], fill=170)
    wl.putalpha(mm.filter(ImageFilter.GaussianBlur(8)))
    sand = Image.alpha_composite(sand, wl)
    dn = ImageDraw.Draw(sand)
    for _ in range(300):  # footprints and shell glints
        x, y = R.uniform(0, W), R.uniform(900, H)
        dn.ellipse([x - 3, y - 1.5, x + 3, y + 1.5], fill=hx("#9a6a6a", 120))
    # lifeguard hut (pastel, on stilts) + promenade palms
    mid = layer()
    dm = ImageDraw.Draw(mid)
    hx0, hy = 250, 985
    for sx in (0, 120):
        dm.rectangle([hx0 + sx, hy - 90, hx0 + sx + 8, hy], fill=hx("#6a4a5a"))
    dm.rectangle([hx0 - 20, hy - 96, hx0 + 150, hy - 88], fill=hx("#7a5a6a"))
    dm.rectangle([hx0 - 5, hy - 170, hx0 + 135, hy - 96], fill=hx(HUT))
    dm.rectangle([hx0 + 30, hy - 150, hx0 + 105, hy - 118], fill=hx("#2a2a5a"))
    dm.polygon([(hx0 - 20, hy - 168), (hx0 + 150, hy - 168), (hx0 + 65, hy - 205)], fill=hx("#9fe3dc"))
    dm.polygon([(hx0 + 150, hy - 92), (hx0 + 260, hy), (hx0 + 240, hy), (hx0 + 140, hy - 92)], fill=hx("#7a5a6a"))
    dm.line([(hx0 + 140, hy - 205), (hx0 + 140, hy - 260)], fill=hx("#e6e2da"), width=3)
    dm.polygon([(hx0 + 140, hy - 260), (hx0 + 180, hy - 252), (hx0 + 140, hy - 242)], fill=hx("#e8782a"))
    for i, (px, ph) in enumerate([(1180, 380), (1320, 470), (1490, 560)]):
        palm2d(dm, px, 760 - (i * 40), ph, hx(SIL), lean=0.1 * (-1 if i % 2 else 1), seed=60 + i)
    fg = layer()
    df = ImageDraw.Draw(fg)
    palm2d(df, 1860, 1150, 1050, hx("#0e0816"), lean=-0.12, seed=70, fronds=11)
    for _ in range(60):  # dune grass
        x = R.uniform(1300, W)
        for _b in range(5):
            hh = R.uniform(30, 90)
            df.polygon([(x - 2, H), (x + 2, H), (x + R.uniform(-25, 25), H - hh)], fill=hx("#1a1024"))
    sun = glow(layer(), [(330, hor - 10, 260, SUNC, 110 if mode == "dusk" else 60)], blur=110, add=False)
    out = dict(sky=sky, sun=sun, clouds=clouds, city=city, sea=sea, surf=surf, sand=sand, mid=mid)
    if mode != "dusk":
        # the beach road in front: asphalt band, kerb and a low sea wall (bluehour) /
        # a sandy pull-off edge (night), lit by a couple of street lamps
        road = layer()
        dd = ImageDraw.Draw(road)
        dd.polygon([(0, 985), (W, 930), (W, H), (0, H)], fill=hx("#15172a" if mode == "night" else "#2a2e4a"))
        for x in range(-100, W, 220):
            y = 985 - (x / W) * 55 + 45
            dd.line([(x, y), (x + 110, y - 3)], fill=hx("#e8d8a0", 170), width=5)
        if mode == "bluehour":
            dd.polygon([(0, 950), (W, 895), (W, 935), (0, 990)], fill=hx("#8a8aa8"))
            dd.polygon([(0, 942), (W, 887), (W, 897), (0, 952)], fill=hx("#b8b8d0"))
            for x in range(0, W, 160):
                dd.line([(x, 950 - x / W * 55), (x, 990 - x / W * 55)], fill=hx("#6a6a88"), width=2)
        else:
            for _ in range(160):  # sand blown over the kerb
                x, y = R.uniform(0, W), R.uniform(930, 1000)
                dd.ellipse([x - 6, y - 1.5, x + 6, y + 1.5], fill=hx("#3a3650", 160))
        lamps = [(1500, 300), (420, 420)]
        for lx, ly in lamps:
            dd.line([(lx, ly), (lx, 960)], fill=hx("#06070e"), width=7)
            dd.line([(lx, ly), (lx - 60, ly + 6)], fill=hx("#06070e"), width=5)
            dd.ellipse([lx - 76, ly - 2, lx - 50, ly + 12], fill=hx("#ffe0a8"))
        road = glow(road, [(lx - 63, ly + 5, 90, "#ffb45a", 150) for lx, ly in lamps], blur=30)
        out["road"] = road
    out["fg"] = fg
    return out, dict(grain=0.05 if mode == "dusk" else 0.07, halation=0.4, vignette=0.3)


def _overhead_lamps(d, S, xs, zs, h, col):
    spots = []
    for x in xs:
        for z in zs:
            a, b = S.p(x, 0, z), S.p(x, h, z)
            w = max(1, int(140 / z))
            d.line([a, b], fill=hx("#06060a"), width=w)
            for sg in ([-np.sign(x)] if x else [-1, 1]):
                arm = S.p(x + sg * 2.2, h + 0.2, z)
                d.line([b, arm], fill=hx("#06060a"), width=max(1, w - 1))
                r = max(2, 260 / z)
                d.ellipse([arm[0] - r, arm[1] - r * 0.4, arm[0] + r, arm[1] + r * 0.4], fill=hx("#ffe0a8"))
                spots.append((arm[0], arm[1], r * 4, col, 150))
    return spots


def crash_site():
    """After the crash: the freeway at 3am, empty. Sodium lamps march to the
    vanishing point, the guardrail is torn open, skid marks curve to the gap,
    debris glitters, two road flares burn red. The bent lamp is the glimpse spot."""
    from lib2d import paint as Pn
    S = Pn.Street(vp=(900, 500), cam_h=1.5, f=1000)
    rnd = np.random.default_rng(131)
    R = __import__("random").Random(131)
    sky = gradient([(0, "#03040a"), (0.38, "#0c0d20"), (0.46, "#2a1a30"), (0.48, "#4a2430")], seed=131)
    sky = stars(sky, 90, seed=132, ymax=0.35)
    city = skyline(505, 0, 20, 120, 14, 50, "#140c1c", seed=133, win=["#ffb06a", "#ffd9a0"], win_p=0.18, x0=1150, x1=W)
    city = glow(city, [(1500, 480, 500, "#ff7a3a", 50)], blur=90)
    road = layer()
    d = ImageDraw.Draw(road)
    S.quad(d, [(-9, 0, 0.6), (9, 0, 0.6), (9, 0, 500), (-9, 0, 500)], hx("#14141c"))
    for x in (-3.0, 3.0):
        for k in range(50):
            za = 2 + k * 8
            S.quad(d, [(x - 0.08, 0, za), (x + 0.08, 0, za), (x + 0.08, 0, za + 3), (x - 0.08, 0, za + 3)], hx("#d9d2c0", 190))
    for x in (-8.6, 8.6):
        S.quad(d, [(x - 0.1, 0, 0.6), (x + 0.1, 0, 0.6), (x + 0.1, 0, 500), (x - 0.1, 0, 500)], hx("#e8c060", 200))
    pools = []
    for z in (8, 22, 40, 70, 120, 200):
        for x in (-8.0, 8.0):
            c = S.p(x * 0.75, 0, z)
            pools.append((c, (2600 / z, 700 / z)))
    for c, rr in pools:
        road = Image.alpha_composite(road, Pn.radial((W, H), c, (rr[0] * 1.3, rr[1] * 1.6), hx("#ff9a3a"), a0=130))
    d = ImageDraw.Draw(road)
    # skid marks: two curving dark streaks toward the torn rail on the right
    for off in (-0.25, 0.25):
        pts = [S.p(-1.5 + off + 9.5 * (t ** 2.2), 0, 5 + 28 * t) for t in np.linspace(0, 1, 30)]
        d.line(pts, fill=hx("#050507", 210), width=7)
    # gouge where the bike slid: pale scratches
    for k in range(5):
        pts = [S.p(2.0 + k * 0.15 + 6 * (t ** 1.6), 0, 12 + 16 * t) for t in np.linspace(0, 1, 14)]
        d.line(pts, fill=hx("#9a96a0", 150), width=2)
    rail = layer()
    dr = ImageDraw.Draw(rail)
    for side in (-1, 1):
        x = side * 9.2
        top, bot = [], []
        zs = list(np.linspace(0.8, 500, 240))
        for z in zs:
            gap = side > 0 and 26 < z < 34
            if gap:
                top.append(None)
                continue
            dent = 0.0
            if side > 0 and 20 < z < 40:
                dent = 0.8 * math.exp(-((z - 30) / 6) ** 2)
            top.append((S.p(x + dent * 2, 0.75 - dent * 0.3, z), S.p(x + dent * 2, 0.45 - dent * 0.3, z)))
        run = []
        for q in top + [None]:
            if q is None:
                if len(run) > 1:
                    poly = [a for a, b in run] + [b for a, b in run[::-1]]
                    dr.polygon(poly, fill=hx("#8a8e98"))
                    dr.line([a for a, b in run], fill=hx("#c9ccd4"), width=2)
                run = []
            else:
                run.append(q)
        for z in np.arange(1.0, 300, 4.0):
            if side > 0 and 26 < z < 34:
                continue
            a, b = S.p(x + 0.15 * side, 0, z), S.p(x + 0.15 * side, 0.7, z)
            dr.line([a, b], fill=hx("#4a4e58"), width=max(1, int(120 / z)))
    # torn rail end curling out into the dark
    a = S.p(9.2, 0.6, 26)
    dr.line([a, (a[0] + 60, a[1] - 40), (a[0] + 140, a[1] - 20)], fill=hx("#8a8e98"), width=10)
    lamps = layer()
    dl = ImageDraw.Draw(lamps)
    spots = _overhead_lamps(dl, S, (-9.8, 9.8), (12, 30, 60, 110, 190, 320), 9.0, "#ffb45a")
    # the bent lamp at the glimpse spot (right, near)
    b0 = S.p(10.5, 0, 9)
    dl.line([b0, (b0[0] + 30, b0[1] - 420), (b0[0] - 60, b0[1] - 560)], fill=hx("#06060a"), width=16)
    dl.ellipse([b0[0] - 110, b0[1] - 585, b0[0] - 30, b0[1] - 555], fill=hx("#ffe0a8"))
    spots.append((b0[0] - 70, b0[1] - 570, 120, "#ffb45a", 160))
    lamps = glow(lamps, spots, blur=26)
    debris = layer()
    db = ImageDraw.Draw(debris)
    glints = []
    for _ in range(140):
        z = R.uniform(8, 34)
        x = R.uniform(-1, 8.5)
        c = S.p(x, 0, z)
        r = R.uniform(0.04, 0.16) * S.f / z
        col = R.choice(["#c8202c", "#ece6da", "#16151a", "#bfd6e6"])
        db.polygon([(c[0] - r, c[1]), (c[0] + r * 0.3, c[1] - r * 0.3), (c[0] + r, c[1] + r * 0.2), (c[0], c[1] + r * 0.3)], fill=hx(col))
        if col == "#bfd6e6" and R.random() < 0.6:
            glints.append((c[0], c[1], r * 2.5, "#e8f4ff", 120))
    for x, z in ((-2.5, 7), (4.5, 16)):  # road flares
        c = S.p(x, 0, z)
        r = 0.12 * S.f / z
        db.line([(c[0] - r, c[1]), (c[0] + r, c[1] - r * 0.2)], fill=hx("#c81a2a"), width=max(2, int(r * 0.3)))
        db.ellipse([c[0] + r - 4, c[1] - r * 0.2 - 4, c[0] + r + 4, c[1] - r * 0.2 + 4], fill=hx("#fff0d0"))
        glints.append((c[0] + r, c[1] - r * 0.2, 0.9 * S.f / z, "#ff2a3a", 200))
        debris = Image.alpha_composite(debris, Pn.radial((W, H), c, (5.0 * S.f / z, 1.2 * S.f / z), hx("#ff2a3a"), a0=120))
        db = ImageDraw.Draw(debris)
    debris = glow(debris, glints, blur=12)
    smoke = layer()
    dsm = ImageDraw.Draw(smoke)
    c = S.p(-2.5, 0, 7)
    for k in range(18):
        t = k / 17
        r = 20 + 160 * t
        dsm.ellipse([c[0] - r + 200 * t, c[1] - 60 - 400 * t - r * 0.5, c[0] + r + 200 * t, c[1] - 60 - 400 * t + r * 0.5], fill=(160, 90, 110, int(50 * (1 - t))))
    smoke = smoke.filter(ImageFilter.GaussianBlur(24))
    haze_l = Pn.radial((W, H), (900, 500), (1100, 300), hx("#6a2a3a"), a0=70)
    return dict(sky=sky, city=city, haze=haze_l, road=road, rail=rail, debris=debris, lamps=lamps, smoke=smoke), dict(grain=0.08, halation=0.55)


def freeway_night():
    """Riding: the elevated freeway into the city at night. Lamps and sign
    gantries rush past, traffic is long light trails, towers ahead."""
    from lib2d import paint as Pn
    S = Pn.Street(vp=(960, 520), cam_h=1.3, f=1000)
    XO = 1.85  # the camera rides in the second lane
    _p = S.p
    S.p = lambda x, y, z: _p(x + XO, y, z)
    R = __import__("random").Random(141)
    sky = gradient([(0, "#05040e"), (0.35, "#140f34"), (0.46, "#3a1a5a"), (0.48, "#6a2a6a")], seed=141)
    sky = stars(sky, 160, seed=142, ymax=0.4)
    city = skyline(526, 0, 60, 330, 24, 80, "#1a1036", seed=143, win=["#ff9ad0", "#7ff0ff", "#ffd08a", "#fff1c8"], win_p=0.35, eq=True, x0=560, x1=1360)
    city = glow(city, [(960, 480, 420, "#ff5fa8", 70)], blur=90)
    road = layer()
    d = ImageDraw.Draw(road)
    S.quad(d, [(-11, 0, 0.6), (11, 0, 0.6), (11, 0, 500), (-11, 0, 500)], hx("#121222"))
    for x in (-3.7, 0.0, 3.7):
        for k in range(60):
            za = 2 + k * 7
            S.quad(d, [(x - 0.08, 0, za), (x + 0.08, 0, za), (x + 0.08, 0, za + 3), (x - 0.08, 0, za + 3)], hx("#d9d2c0", 180))
    for x in (-10.6, 10.6):
        S.quad(d, [(x - 0.4, 0, 0.6), (x + 0.4, 0, 0.6), (x + 0.4, 0, 500), (x - 0.4, 0, 500)], hx("#3a3a4e"))
        S.quad(d, [(x - 0.4, 0.9, 0.6), (x - 0.4, 0, 0.6), (x - 0.4, 0, 500), (x - 0.4, 0.9, 500)], hx("#2a2a3e"))
    trails = layer()
    dt = ImageDraw.Draw(trails)
    tg = []
    for lane, col in ((-5.5, "#ff3a4a"), (-1.8, "#ff3a4a"), (5.5, "#fff4dc"), (1.8, "#ff3a4a")):
        for k in range(3):
            z0 = R.uniform(6, 60)
            z1 = z0 + R.uniform(30, 120)
            for dx in (-0.6, 0.6):
                a, b = S.p(lane + dx, 0.6, z0), S.p(lane + dx, 0.6, z1)
                dt.line([a, b], fill=hx(col, 230), width=max(3, int(90 / z0)))
                tg.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(10, 320 / z0), col, 90))
    trails = glow(trails, tg, blur=18)
    lamps = layer()
    dl = ImageDraw.Draw(lamps)
    spots = _overhead_lamps(dl, S, (0.0,), (9, 24, 45, 80, 140, 240), 10.0, "#ffc27a")
    for z in (30, 110):  # sign gantries (no text: arrows + bars)
        a, b = S.p(-11, 7.5, z), S.p(11, 9.5, z)
        dl.rectangle([a[0], b[1], b[0], a[1]], outline=hx("#07070c"), width=max(2, int(60 / z)))
        for x0 in (-8.0, 1.0):
            p, q = S.p(x0, 9.2, z), S.p(x0 + 6, 7.6, z)
            dl.rectangle([p[0], p[1], q[0], q[1]], fill=hx("#1f6a4a"), outline=hx("#f2efe8"), width=max(1, int(30 / z)))
            cx = (p[0] + q[0]) / 2
            dl.line([(cx - (q[0] - p[0]) * 0.3, (p[1] + q[1]) / 2), (cx + (q[0] - p[0]) * 0.15, (p[1] + q[1]) / 2)], fill=hx("#f2efe8"), width=max(1, int(40 / z)))
            dl.polygon([(cx + (q[0] - p[0]) * 0.3, (p[1] + q[1]) / 2), (cx + (q[0] - p[0]) * 0.18, p[1] + (q[1] - p[1]) * 0.25),
                        (cx + (q[0] - p[0]) * 0.18, p[1] + (q[1] - p[1]) * 0.75)], fill=hx("#f2efe8"))
        for x in (-11, 11):
            dl.line([S.p(x, 0, z), S.p(x, 9.5, z)], fill=hx("#07070c"), width=max(2, int(80 / z)))
    lamps = glow(lamps, spots, blur=22)
    return dict(sky=sky, city=city, road=road, trails=trails, lamps=lamps), dict(grain=0.06, halation=0.55)


LOCATIONS = {
    "city_dusk": city_dusk, "causeway_night": causeway_night, "ocean_road_night": ocean_road_night,
    "freeway_dawn": freeway_dawn, "neon_street": neon_street, "petrol_station_3am": petrol_station_3am,
    "room_red_blinds": room_red_blinds, "room_morning": lambda: room_red_blinds(True), "garage": garage,
    "hospital_room": hospital_room, "moth_lot": moth_lot, "underwater": underwater, "sky_road": sky_road,
    "beach_dusk": beach_dusk, "crash_site": crash_site, "freeway_night": freeway_night,
    "beach_stop_bluehour": lambda: beach_dusk("bluehour"), "beach_pulloff_night": lambda: beach_dusk("night"),
}


NO_STROKES = {"fg", "ash", "bubbles", "steam", "haze", "fence", "overhead", "lamp", "rails", "light"}
STROKES = {}


def build(name):
    layers, fin = LOCATIONS[name]()
    out = os.path.join(OUT, name)
    os.makedirs(out, exist_ok=True)
    flat = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    from lib2d import paint as Pn
    for i, (k, L) in enumerate(layers.items()):
        L = brush(L, 0.06, seed=i + 7)
        if k not in NO_STROKES:  # v2: painterly dab pass, clipped to each layer's alpha
            L = Pn.strokes(L, n=STROKES.get(name, 16000), size=(5, 15), seed=i * 13 + 5, flow=0.0, flow_var=0.45, jitter=0.06, alpha=135)
        L.save(os.path.join(out, f"{i:02d}_{k}.png"))
        flat = Image.alpha_composite(flat, L)
    flat = haze(flat, "#2a1840", 0.12, 0.5, 1.0) if name not in ("freeway_dawn", "hospital_room", "room_morning", "beach_dusk", "beach_stop_bluehour") else flat
    film(flat, **fin).save(os.path.join(out, "preview.jpg"), quality=88)
    return out


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for n in (LOCATIONS if which == "all" else [which]):
        print(build(n))
