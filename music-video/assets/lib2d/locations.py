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
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "pipeline"))
from lib.core import fbm  # noqa: E402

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


def neon_street():
    bg = gradient([(0, "#051014"), (0.5, "#0c2a2c"), (1, "#061012")], seed=41)
    signs = layer()
    d = ImageDraw.Draw(signs)
    rnd = np.random.default_rng(42)
    spots = []
    for i in range(26):
        side = -1 if i % 2 else 1
        t = rnd.uniform(0.05, 1)
        x = W / 2 + side * (120 + 780 * t) + rnd.uniform(-40, 40)
        y = 520 - 380 * t + rnd.uniform(-60, 60)
        w, h = 60 + 260 * t, 30 + 110 * t
        c = ["#ff3c48", "#ff9a3c", "#3cf0d8", "#ffd45a", "#ff5fb0"][int(rnd.integers(5))]
        d.rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=hx(c, 70))
        neon_sign(d, x - w / 2, y - h / 2, w, h, c, seed=i)
        spots.append((x, y, w * 0.6, c, 90))
    signs = glow(signs, spots, blur=40)
    walls = layer()
    d = ImageDraw.Draw(walls)
    d.polygon([(0, 0), (700, 380), (700, 700), (0, H)], fill=hx("#0a1416", 200))
    d.polygon([(W, 0), (1220, 380), (1220, 700), (W, H)], fill=hx("#0a1416", 200))
    ground = layer()
    d = ImageDraw.Draw(ground)
    d.polygon([(700, 700), (1220, 700), (W, H), (0, H)], fill=hx("#0d1a1c"))
    wet = water(Image.alpha_composite(bg, signs), 700, tint="#081415", seed=43, ripple=3)
    wet.putalpha(Image.fromarray((np.asarray(wet.split()[3]).astype(np.float32) * 0.65).astype(np.uint8)))
    return dict(bg=bg, signs=signs, walls=walls, ground=ground, wet=wet), dict(grain=0.09, halation=0.6)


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


def moth_lot():
    """V5/V9: the empty lot, a giant flame pulsing with the beat, ash falling."""
    bg = gradient([(0, "#050204"), (0.6, "#120406"), (1, "#060203")], seed=91)
    flame = layer()
    d = ImageDraw.Draw(flame)
    cx, base = 1240, 860
    rnd = np.random.default_rng(92)
    for k in range(70):
        t = k / 70
        r = 260 * (1 - t) + 30
        x = cx + rnd.uniform(-60, 60) * (1 - t) + math.sin(t * 9) * 40 * t
        y = base - t * 640
        c = ["#ffe39a", "#ffb43a", "#ff5a24", "#c81a3a"][min(3, int(t * 4 + rnd.uniform(0, 0.8)))]
        d.ellipse([x - r * 0.5, y - r * 0.7, x + r * 0.5, y + r * 0.4], fill=hx(c, 90))
    flame = flame.filter(ImageFilter.GaussianBlur(14))
    flame = glow(flame, [(cx, base - 250, 500, "#ff6a2a", 110), (cx, base - 120, 260, "#ffd27a", 160)], blur=80)
    ground = layer()
    d = ImageDraw.Draw(ground)
    d.polygon([(0, 840), (W, 820), (W, H), (0, H)], fill=hx("#0a0506"))
    d.ellipse([cx - 700, 800, cx + 700, 980], fill=hx("#3a1208", 160))
    ash = layer()
    d = ImageDraw.Draw(ash)
    for _ in range(500):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        r = rnd.uniform(0.8, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 180, 170, int(rnd.uniform(40, 160))))
    return dict(bg=bg, flame=flame, ground=ground, ash=ash), dict(grain=0.09, halation=0.7)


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


LOCATIONS = {
    "city_dusk": city_dusk, "causeway_night": causeway_night, "ocean_road_night": ocean_road_night,
    "freeway_dawn": freeway_dawn, "neon_street": neon_street, "petrol_station_3am": petrol_station_3am,
    "room_red_blinds": room_red_blinds, "room_morning": lambda: room_red_blinds(True), "garage": garage,
    "hospital_room": hospital_room, "moth_lot": moth_lot, "underwater": underwater, "sky_road": sky_road,
}


def build(name):
    layers, fin = LOCATIONS[name]()
    out = os.path.join(OUT, name)
    os.makedirs(out, exist_ok=True)
    flat = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for i, (k, L) in enumerate(layers.items()):
        L = brush(L, 0.06, seed=i + 7)
        L.save(os.path.join(out, f"{i:02d}_{k}.png"))
        flat = Image.alpha_composite(flat, L)
    flat = haze(flat, "#2a1840", 0.12, 0.5, 1.0) if name not in ("freeway_dawn", "hospital_room", "room_morning") else flat
    film(flat, **fin).save(os.path.join(out, "preview.jpg"), quality=88)
    return out


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for n in (LOCATIONS if which == "all" else [which]):
        print(build(n))
