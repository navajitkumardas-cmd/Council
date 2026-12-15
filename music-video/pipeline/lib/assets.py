"""Stage 2 — procedural painted locations.

Each location is a stack of large RGBA layers at different depths (parallax),
painted once from noise, brush-stroke textures and seeded random buildings,
then cached as PNGs. Dynamic things (fire flicker, neon) are returned as lists
so the renderer can animate them.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .core import LH, LW, OX, OY, fbm, lerp, mix, mul, rgb, rgba, rng, streaks, broken_line

NIGHT = dict(
    name="night",
    sky=[(-340, "#04070F"), (120, "#0B1426"), (380, "#1C2A44"), (520, "#3A2A44"), (1060, "#3A2A44")],
    cloud="#2A3552", far="#1E2A44", mid="#141D33", near="#0E1426", fog="#2A3552",
    win="#FFBE78", fire="#FF6A1A", lit="#FF8A3D", road="#1A1F2E", side="#232A3C",
    stars=True, sun=None, haze=0.45,
)
DAWN = dict(
    name="dawn",
    sky=[(-340, "#1A2450"), (60, "#3B3F78"), (250, "#B2587A"), (380, "#FF8A5B"), (450, "#FFD08A"), (1060, "#FFD08A")],
    cloud="#F0A07C", far="#7A5070", mid="#53385A", near="#33243F", fog="#FFB38A",
    win="#FFE6B0", fire="#FF8A3D", lit="#FFC23D", road="#3E2E3E", side="#4E3A48",
    stars=False, sun=(1050, 400), haze=0.35,
)
SMOKE = dict(NIGHT, name="smoke", sky=[(-340, "#141A24"), (200, "#2B3240"), (500, "#4A5363"), (1060, "#4A5363")],
             cloud="#5A6373", fog="#4A5363", stars=False)


def new_layer():
    return Image.new("RGBA", (LW, LH), (0, 0, 0, 0))


def L(x, y):
    """World -> layer pixel."""
    return (x + OX, y + OY)


def Lp(pts):
    return [L(x, y) for x, y in pts]


def texture(img, seed, strength=0.28):
    """Painterly modulation: fbm blotches + brush streaks, multiplied into colour."""
    a = np.asarray(img).astype(np.float32)
    n = fbm(LW // 2, LH // 2, base=6, octaves=4, seed=seed)
    s = streaks(LW // 2, LH // 2, seed + 7, along=90, across=4)
    t = Image.fromarray(((0.6 * n + 0.4 * s) * 255).astype(np.uint8), "L").resize((LW, LH), Image.BICUBIC)
    t = np.asarray(t, np.float32) / 255.0
    a[..., :3] *= (1 - strength / 2 + strength * t)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def paint_sky(pal, seed, horizon=450):
    ys = np.arange(LH, dtype=np.float32) - OY
    sy = [s[0] for s in pal["sky"]]
    cols = np.array([rgb(s[1]) for s in pal["sky"]], np.float32)
    row = np.stack([np.interp(ys, sy, cols[:, c]) for c in range(3)], -1)
    img = np.repeat(row[:, None, :], LW, 1)
    n = np.asarray(Image.fromarray((fbm(LW // 4, LH // 4, 3, 5, seed, aspect=2.6) * 255).astype(np.uint8)).resize((LW, LH), Image.BICUBIC), np.float32) / 255
    fade = np.clip((horizon + 40 - ys) / 300, 0, 1)[:, None]
    m = np.clip((n - 0.48) / 0.3, 0, 1) * 0.6 * fade
    img = img * (1 - m[..., None]) + np.array(rgb(pal["cloud"]), np.float32) * m[..., None]
    s = np.asarray(Image.fromarray((streaks(LW // 2, LH // 2, seed + 3, 120, 3) * 255).astype(np.uint8)).resize((LW, LH), Image.BICUBIC), np.float32) / 255
    img *= (0.92 + 0.16 * s)[..., None]
    if pal["sun"]:
        sx, sy0 = pal["sun"]
        X, Y = np.meshgrid(np.arange(LW) - OX - sx, ys - sy0)
        dd = np.sqrt(X ** 2 + (Y * 1.4) ** 2)
        img += np.array([255, 190, 110], np.float32) * (np.exp(-dd / 260) * 0.75)[..., None]
        img += np.array([255, 240, 200], np.float32) * (np.exp(-dd / 45) * 1.0)[..., None]
    if pal["stars"]:
        r = np.random.default_rng(seed)
        for _ in range(900):
            x, y = r.integers(0, LW), r.integers(0, int(OY + horizon - 120))
            img[y, x] = np.minimum(255, img[y, x] + r.uniform(60, 200))
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return out


def building(d, rnd, x, base, w, h, col, pal, win_p=0.35, lit_side=1, details=True, ink=True):
    top = base - h
    d.rectangle([*L(x, top), *L(x + w, base)], fill=rgba(col))
    # roof details
    if details:
        r = rnd.random()
        if r < 0.25:  # water tank
            tx = x + rnd.uniform(0.2, 0.6) * w
            d.rectangle([*L(tx, top - 26), *L(tx + 18, top - 8)], fill=rgba(col))
            d.line([L(tx + 3, top - 8), L(tx + 3, top)], fill=rgba(col), width=2)
            d.line([L(tx + 15, top - 8), L(tx + 15, top)], fill=rgba(col), width=2)
        elif r < 0.5:  # antenna
            ax = x + rnd.uniform(0.2, 0.8) * w
            d.line([L(ax, top), L(ax, top - rnd.uniform(20, 60))], fill=rgba(col), width=2)
        elif r < 0.65:  # stepped top
            d.rectangle([*L(x + w * 0.2, top - h * 0.12), *L(x + w * 0.8, top)], fill=rgba(col))
    # windows
    cw, ch = rnd.choice([(6, 9), (8, 11), (5, 7)])
    gx, gy = cw + rnd.randint(5, 9), ch + rnd.randint(7, 12)
    yy = top + 10
    while yy < base - ch - 4:
        xx = x + 6
        while xx < x + w - cw - 4:
            if rnd.random() < win_p:
                a = rnd.randint(110, 230)
                d.rectangle([*L(xx, yy), *L(xx + cw, yy + ch)], fill=rgba(mix(pal["win"], pal["fire"], rnd.random() * 0.5), a))
            elif rnd.random() < 0.3:
                d.rectangle([*L(xx, yy), *L(xx + cw, yy + ch)], fill=rgba(mul(col, 1.35), 140))
            xx += gx
        yy += gy
    # rim light from fires / sunrise on one edge
    ex = x + w if lit_side > 0 else x
    d.line([L(ex, top), L(ex, base)], fill=rgba(pal["lit"], 110), width=2)
    if ink:
        broken_line(d, [L(x, base), L(x, top), L(x + w, top), L(x + w, base)], rgba("#05070C", 170), 2, rnd)


def skyline(d, rnd, pal, base, col, hmin, hmax, wmin=40, wmax=110, x0=-560, x1=1840, win_p=0.3,
            fire_p=0.0, fires=None, depth=1.0, lit_side=1, details=True):
    x = x0
    while x < x1:
        w = rnd.uniform(wmin, wmax)
        h = rnd.uniform(hmin, hmax)
        b = base + rnd.uniform(-4, 4)
        building(d, rnd, x, b, w, h, col, pal, win_p, lit_side, details)
        if fires is not None and rnd.random() < fire_p:
            fires.append([x + w * rnd.uniform(0.2, 0.8), b - h * rnd.uniform(0.5, 1.0), rnd.uniform(40, 110), depth])
        x += w + rnd.uniform(-6, 8)


def smoke_band(img, seed, y0, y1, col, alpha=0.6):
    a = np.asarray(img).astype(np.float32)
    n = fbm(LW // 4, LH // 4, 3, 5, seed, aspect=3.0)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((LW, LH), Image.BICUBIC), np.float32) / 255
    ys = (np.arange(LH) - OY)[:, None]
    band = np.clip(1 - np.abs(ys - (y0 + y1) / 2) / ((y1 - y0) / 2 + 1), 0, 1)
    m = np.clip((n - 0.35) / 0.4, 0, 1) * band * alpha
    c = np.array(rgb(col), np.float32)
    a[..., :3] = a[..., :3] * (1 - m[..., None]) + c * m[..., None]
    a[..., 3] = np.maximum(a[..., 3], m * 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def haze(img, col, k):
    """Aerial perspective: pull a whole layer toward the fog colour."""
    a = np.asarray(img).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 - k) + np.array(rgb(col), np.float32) * k
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# ------------------------------------------------------------------ street, looking uphill (L1)
def facade_side(d, rnd, pal, side, vp, near_x, near_h, far_h, s_max=0.94):
    vx, vy = vp
    s = 0.0
    while s < s_max:
        s2 = min(s_max, s + rnd.uniform(0.1, 0.2))
        xa, xb = lerp(near_x, vx + side * 70, s), lerp(near_x, vx + side * 70, s2)
        ya, yb = lerp(760, vy, s), lerp(760, vy, s2)
        ha, hb = lerp(near_h, far_h, s), lerp(near_h, far_h, s2)
        col = mix(pal["near"], pal["far"], s * 0.7)
        quad = [(xa, ya), (xb, yb), (xb, yb - hb), (xa, ya - ha)]
        d.polygon(Lp(quad), fill=rgba(col))
        # window grid in perspective
        rows = rnd.randint(4, 7)
        cols = rnd.randint(2, 4)
        for r in range(rows):
            for c in range(cols):
                u0, u1 = (c + 0.25) / cols, (c + 0.7) / cols
                v0, v1 = 0.15 + r * 0.8 / rows, 0.15 + (r + 0.55) * 0.8 / rows

                def P(u, v):
                    x = lerp(xa, xb, u)
                    yb_ = lerp(ya, yb, u)
                    hh = lerp(ha, hb, u)
                    return (x, yb_ - hh * (1 - v))
                q = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
                if rnd.random() < 0.35:
                    d.polygon(Lp(q), fill=rgba(mix(pal["win"], pal["fire"], rnd.random() * 0.6), rnd.randint(120, 230)))
                else:
                    d.polygon(Lp(q), fill=rgba(mul(col, 0.6), 220))
            if rnd.random() < 0.3:  # balcony rail
                y0 = 0.15 + (r + 0.62) * 0.8 / rows
                d.line(Lp([(xa, lerp(ya, ya - ha, 1 - y0)), (xb, lerp(yb, yb - hb, 1 - y0))]), fill=rgba(mul(col, 1.6), 200), width=2)
        d.line(Lp([(xa, ya - ha), (xb, yb - hb)]), fill=rgba(pal["lit"], 120), width=3)  # cornice lit
        broken_line(d, Lp([(xa, ya), (xa, ya - ha), (xb, yb - hb)]), rgba("#05070C", 200), 3, rnd)
        s = s2


def street_road(d, rnd, pal, vp, near_half=1100, far_half=70, horizon_s=1.0):
    vx, vy = vp
    road = [(vx - near_half, 760), (vx + near_half, 760), (vx + far_half, vy), (vx - far_half, vy)]
    d.polygon(Lp(road), fill=rgba(pal["road"]))
    # sidewalks
    for side in (-1, 1):
        sw = [(vx + side * near_half * 0.62, 760), (vx + side * near_half, 760), (vx + side * far_half, vy), (vx + side * far_half * 0.72, vy)]
        d.polygon(Lp(sw), fill=rgba(pal["side"]))
    # cobble rows
    for i in range(1, 40):
        s = (i / 40) ** 0.55
        y = lerp(760, vy, s)
        hw = lerp(near_half * 0.62, far_half * 0.72, s)
        d.line(Lp([(vx - hw, y), (vx + hw, y)]), fill=rgba(mul(pal["road"], 0.6), 160), width=max(1, int(3 * (1 - s))))
    # centre dashes
    for i in range(10):
        a, b = (i + 0.1) / 10, (i + 0.5) / 10
        a, b = a ** 0.7, b ** 0.7
        w0, w1 = lerp(10, 1.5, a), lerp(10, 1.5, b)
        d.polygon(Lp([(vx - w0, lerp(760, vy, a)), (vx + w0, lerp(760, vy, a)), (vx + w1, lerp(760, vy, b)), (vx - w1, lerp(760, vy, b))]),
                  fill=rgba(mix(pal["road"], "#C8B890", 0.35), 200))


def power_lines(d, pal, pts_pairs, sag=60):
    for (x0, y0), (x1, y1) in pts_pairs:
        seg = []
        for i in range(21):
            t = i / 20
            seg.append(L(lerp(x0, x1, t), lerp(y0, y1, t) + sag * 4 * t * (1 - t)))
        d.line(seg, fill=rgba("#06080E", 230), width=2)


def paint_street_up(pal, seed):
    rnd = rng("street_up", seed)
    vp = (640, 250)
    fires = []
    sky = paint_sky(pal, seed, horizon=300)
    far = new_layer()
    dfar = ImageDraw.Draw(far)
    skyline(dfar, rnd, pal, 320, pal["far"], 60, 260, 30, 80, win_p=0.2, fire_p=0.18, fires=fires, depth=0.45)
    far = haze(texture(far, seed + 1), pal["fog"], pal["haze"])
    far = smoke_band(far, seed + 2, 200, 360, pal["fog"], 0.7)
    st = new_layer()
    d = ImageDraw.Draw(st)
    street_road(d, rnd, pal, vp)
    facade_side(d, rnd, pal, -1, vp, -560, 900, 150)
    facade_side(d, rnd, pal, 1, vp, 1840, 900, 150)
    # fallen water tower at the top of the street
    vx, vy = vp
    d.ellipse([*L(vx - 70, vy - 85), *L(vx + 45, vy - 18)], fill=rgba(mul(pal["near"], 1.2)))
    for k in range(5):
        d.line([L(vx - 60 + k * 22, vy - 80), L(vx - 64 + k * 22, vy - 22)], fill=rgba(mul(pal["near"], 0.7)), width=2)
    d.line([L(vx - 55, vy - 25), L(vx - 85, vy + 8)], fill=rgba(mul(pal["near"], 1.2)), width=6)
    d.line([L(vx + 25, vy - 25), L(vx + 60, vy + 8)], fill=rgba(mul(pal["near"], 1.2)), width=6)
    d.line([L(vx - 70, vy - 85), L(vx + 45, vy - 85)], fill=rgba(pal["lit"], 140), width=2)
    # neon sign bracket (tube is drawn live so it can flicker)
    d.rectangle([*L(240, 292), *L(370, 348)], fill=rgba("#0A0C14", 255), outline=rgba("#2A2E3A"), width=3)
    d.line([L(370, 320), L(410, 320)], fill=rgba("#2A2E3A"), width=4)
    power_lines(d, pal, [((-560, 120), (640, 160)), ((640, 160), (1840, 110)), ((-560, 60), (1840, 90))], 70)
    st = texture(st, seed + 3, 0.32)
    fg = new_layer()
    df = ImageDraw.Draw(fg)
    # lamp post (right) and rubble (left)
    df.rectangle([*L(1210, -100), *L(1232, 760)], fill=rgba("#05060A"))
    df.line([L(1221, -60), L(1120, -40)], fill=rgba("#05060A"), width=10)
    df.polygon(Lp([(1100, -50), (1140, -50), (1132, -30), (1108, -30)]), fill=rgba("#05060A"))
    for i in range(14):
        x = rnd.uniform(-560, 260)
        y = rnd.uniform(690, 760)
        r = rnd.uniform(20, 70)
        df.polygon(Lp([(x - r, y + 40), (x - r * 0.4, y - r * 0.6), (x + r * 0.5, y - r * 0.3), (x + r, y + 40)]), fill=rgba("#06070C"))
    neon = dict(box=(250, 300, 360, 340), d=1.0, color="#FF3D7F")
    return dict(layers=[("sky", 0.1, sky), ("far", 0.45, far), ("street", 1.0, st), ("fg", 1.3, fg)], fires=fires, neon=neon, vp=vp)


# ------------------------------------------------------------------ street, looking downhill over the city (L1 reverse)
def paint_street_down(pal, seed):
    rnd = rng("street_down", seed)
    vp = (640, 545)
    fires = []
    sky = paint_sky(pal, seed + 10, horizon=430)
    city = new_layer()
    dc = ImageDraw.Draw(city)
    for k, (base, hmin, hmax, col) in enumerate([(455, 10, 40, pal["far"]), (480, 14, 60, pal["far"]), (510, 20, 90, pal["mid"]), (545, 30, 120, pal["mid"])]):
        skyline(dc, rnd, pal, base, mix(col, pal["fog"], 0.3 - k * 0.07), hmin, hmax, 18 + k * 6, 40 + k * 12,
                win_p=0.25, fire_p=0.12 + k * 0.03, fires=fires, depth=0.4, details=k > 1)
    city = smoke_band(texture(city, seed + 11), seed + 12, 400, 520, pal["fog"], 0.75)
    city = haze(city, pal["fog"], pal["haze"] * 0.8)
    st = new_layer()
    d = ImageDraw.Draw(st)
    street_road(d, rnd, pal, vp, near_half=1250, far_half=160)
    facade_side(d, rnd, pal, -1, (vp[0] - 120, vp[1]), -560, 800, 90, s_max=0.8)
    facade_side(d, rnd, pal, 1, (vp[0] + 120, vp[1]), 1840, 800, 90, s_max=0.8)
    d.rectangle([*L(930, 300), *L(1050, 350)], fill=rgba("#0A0C14"), outline=rgba("#2A2E3A"), width=3)
    power_lines(d, pal, [((-560, 80), (1840, 140)), ((-560, 20), (1840, 40))], 90)
    st = texture(st, seed + 13, 0.32)
    fg = new_layer()
    df = ImageDraw.Draw(fg)
    for i in range(18):
        x = rnd.choice([rnd.uniform(-560, 120), rnd.uniform(1160, 1840)])
        y = rnd.uniform(700, 780)
        r = rnd.uniform(25, 80)
        df.polygon(Lp([(x - r, y + 50), (x - r * 0.3, y - r * 0.7), (x + r * 0.6, y - r * 0.4), (x + r, y + 50)]), fill=rgba("#05060A"))
    neon = dict(box=(940, 308, 1040, 342), d=1.0, color="#FF3D7F")
    return dict(layers=[("sky", 0.08, sky), ("city", 0.4, city), ("street", 1.0, st), ("fg", 1.3, fg)], fires=fires, neon=neon, vp=vp)


# ------------------------------------------------------------------ rooftops (L2)
def paint_roof(pal, seed):
    rnd = rng("roof", seed)
    fires = []
    sky = paint_sky(pal, seed + 20, horizon=470)
    far = new_layer()
    skyline(ImageDraw.Draw(far), rnd, pal, 480, pal["far"], 40, 200, 30, 80, win_p=0.2, fire_p=0.2, fires=fires, depth=0.4)
    far = smoke_band(haze(texture(far, seed + 21), pal["fog"], pal["haze"]), seed + 22, 380, 500, pal["fog"], 0.6)
    mid = new_layer()
    skyline(ImageDraw.Draw(mid), rnd, pal, 600, pal["mid"], 80, 260, 60, 130, win_p=0.3, fire_p=0.15, fires=fires, depth=0.7)
    mid = haze(texture(mid, seed + 23), pal["fog"], pal["haze"] * 0.4)
    roof = new_layer()
    d = ImageDraw.Draw(roof)
    d.rectangle([*L(-560, 640), *L(1840, 1060)], fill=rgba(mul(pal["near"], 1.4)))
    for i in range(30):  # roof seams
        y = 640 + (i / 30) ** 1.6 * 420
        d.line([L(-560, y), L(1840, y)], fill=rgba(mul(pal["near"], 1.0), 180), width=1 + i // 10)
    d.line([L(-560, 640), L(1840, 640)], fill=rgba(pal["lit"], 120), width=3)
    # water tank
    d.rectangle([*L(960, 470), *L(1090, 590)], fill=rgba(mul(pal["near"], 1.7)))
    d.ellipse([*L(960, 450), *L(1090, 490)], fill=rgba(mul(pal["near"], 2.0)))
    for x in (975, 1025, 1075):
        d.line([L(x, 590), L(x, 645)], fill=rgba(mul(pal["near"], 1.5)), width=6)
    for k in range(6):
        d.line([L(962, 480 + k * 20), L(1088, 480 + k * 20)], fill=rgba(mul(pal["near"], 1.2)), width=2)
    # antenna forest + vents
    for i in range(9):
        x = rnd.uniform(-400, 800)
        hgt = rnd.uniform(60, 180)
        d.line([L(x, 640), L(x, 640 - hgt)], fill=rgba("#0A0C14"), width=3)
        d.line([L(x - 20, 640 - hgt * 0.8), L(x + 20, 640 - hgt * 0.8)], fill=rgba("#0A0C14"), width=2)
    for i in range(5):
        x = rnd.uniform(-500, 1700)
        d.rectangle([*L(x, 600), *L(x + 50, 642)], fill=rgba(mul(pal["near"], 1.9)))
    # laundry line
    p0, p1 = (60, 470), (560, 500)
    line = [(lerp(p0[0], p1[0], t / 20), lerp(p0[1], p1[1], t / 20) + 40 * 4 * (t / 20) * (1 - t / 20)) for t in range(21)]
    d.line(Lp(line), fill=rgba("#0A0C14"), width=2)
    for k in range(6):
        x, y = line[2 + k * 3]
        c = rnd.choice(["#6B4E5E", "#4E5E6B", "#7A6A50", "#5A4466"])
        d.rectangle([*L(x - 14, y), *L(x + 14, y + rnd.uniform(30, 55))], fill=rgba(mul(c, 0.8)))
    roof = texture(roof, seed + 24, 0.3)
    fg = new_layer()
    ImageDraw.Draw(fg).rectangle([*L(-560, 900), *L(1840, 1060)], fill=rgba("#06070C"))
    return dict(layers=[("sky", 0.08, sky), ("far", 0.4, far), ("mid", 0.7, mid), ("roof", 1.0, roof), ("fg", 1.3, fg)],
                fires=fires, neon=None, vp=(640, 470))


# ------------------------------------------------------------------ hill top at dawn (L4)
def paint_hill(pal, seed):
    rnd = rng("hill", seed)
    fires = []
    sky = paint_sky(pal, seed + 30, horizon=430)
    sea = new_layer()
    a = np.zeros((LH, LW, 4), np.float32)
    ys = np.arange(LH) - OY
    band = (ys >= 430) & (ys < 640)
    sea_col = np.array(rgb(mix("#3A4A7A", pal["fog"], 0.45)), np.float32)
    a[band, :, :3] = sea_col
    a[band, :, 3] = 255
    s = streaks(LW, LH, seed + 31, along=160, across=2)
    X = np.arange(LW) - OX
    sx = pal["sun"][0]
    col_glint = np.exp(-((X - sx) / 140) ** 2)[None, :]
    glint = (s > 0.62) * (0.35 + 0.65 * col_glint)
    a[..., :3] += (np.array([255, 220, 160], np.float32) * (glint * band[:, None])[..., None]) * 0.8
    sea = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    city = new_layer()
    dc = ImageDraw.Draw(city)
    skyline(dc, rnd, pal, 560, pal["far"], 15, 70, 18, 40, x0=-560, x1=700, win_p=0.15, fire_p=0.06, fires=fires, depth=0.45, lit_side=1)
    skyline(dc, rnd, pal, 600, pal["mid"], 25, 110, 24, 55, x0=-560, x1=520, win_p=0.15, fire_p=0.05, fires=fires, depth=0.45, lit_side=1)
    city = smoke_band(haze(texture(city, seed + 32), pal["fog"], 0.45), seed + 33, 470, 600, "#C9A0A0", 0.55)
    hill = new_layer()
    d = ImageDraw.Draw(hill)
    pts = [(-560, 1060), (-560, 660)]
    for i in range(41):
        x = lerp(-560, 1840, i / 40)
        pts.append((x, 600 + 40 * np.sin(i * 0.25) * 0.4 + (x - 640) ** 2 / 9000))
    pts.append((1840, 1060))
    d.polygon(Lp(pts), fill=rgba("#2A2030"))
    for i in range(500):  # grass strokes, warm on the sun side
        x = rnd.uniform(-560, 1840)
        y = rnd.uniform(610, 1060)
        y = max(y, 600 + (x - 640) ** 2 / 9000 + 6)
        c = mix("#3A2C3C", "#E0905A", max(0, (x - 300) / 1500) * rnd.uniform(0.3, 1))
        d.line([L(x, y), L(x + rnd.uniform(-6, 6), y - rnd.uniform(8, 22))], fill=rgba(c, 220), width=2)
    # fallen water tower silhouette on the left
    d.ellipse([*L(60, 520), *L(240, 610)], fill=rgba("#1A141E"))
    d.line([L(80, 600), L(40, 650)], fill=rgba("#1A141E"), width=8)
    d.line([L(220, 600), L(270, 650)], fill=rgba("#1A141E"), width=8)
    d.line([L(60, 540), L(240, 530)], fill=rgba(pal["lit"], 160), width=3)
    hill = texture(hill, seed + 34, 0.28)
    fg = new_layer()
    df = ImageDraw.Draw(fg)
    for i in range(160):
        x = rnd.uniform(-560, 1840)
        df.line([L(x, 1000), L(x + rnd.uniform(-20, 20), 1000 - rnd.uniform(40, 140))], fill=rgba("#120E16"), width=rnd.randint(3, 6))
    return dict(layers=[("sky", 0.05, sky), ("sea", 0.2, sea), ("city", 0.45, city), ("hill", 1.0, hill), ("fg", 1.3, fg)],
                fires=fires, neon=None, vp=(640, 430))


# ------------------------------------------------------------------ the city from above (establishing)
def paint_city(pal, seed):
    rnd = rng("city", seed)
    fires = []
    sky = paint_sky(pal, seed + 40, horizon=260)
    layers = [("sky", 0.1, sky)]
    rows = [(300, 0.3, 30, 120, pal["far"]), (420, 0.5, 50, 170, pal["far"]), (560, 0.7, 60, 230, pal["mid"]), (760, 0.95, 80, 320, pal["near"])]
    for k, (base, dep, hmin, hmax, col) in enumerate(rows):
        im = new_layer()
        dd = ImageDraw.Draw(im)
        skyline(dd, rnd, pal, base, col, hmin, hmax, 30 + k * 15, 80 + k * 25, win_p=0.3, fire_p=0.22, fires=fires, depth=dep)
        if k == 2:  # the one lit street climbing to the hill (L1)
            dd.line(Lp([(520, 760), (640, 560), (760, 380)]), fill=rgba("#FFB070", 230), width=6)
        im = texture(im, seed + 41 + k)
        im = haze(im, pal["fog"], pal["haze"] * (1 - k * 0.3))
        im = smoke_band(im, seed + 45 + k, base - 140, base - 20, pal["fog"], 0.5)
        layers.append((f"row{k}", dep, im))
    return dict(layers=layers, fires=fires, neon=None, vp=(760, 380), street_glow=[(520, 760), (640, 560), (760, 380)])


PAINTERS = {
    "city_night": (paint_city, NIGHT),
    "street_up_night": (paint_street_up, NIGHT),
    "street_up_smoke": (paint_street_up, SMOKE),
    "street_up_dawn": (paint_street_up, DAWN),
    "street_down_night": (paint_street_down, NIGHT),
    "street_down_dawn": (paint_street_down, DAWN),
    "roof_night": (paint_roof, NIGHT),
    "hill_dawn": (paint_hill, DAWN),
}

_cache = {}


def load(name, build_dir, rebuild=False):
    if name in _cache:
        return _cache[name]
    folder = os.path.join(build_dir, "assets", name)
    meta = os.path.join(folder, "meta.json")
    if not rebuild and os.path.exists(meta):
        m = json.load(open(meta))
        m["layers"] = [(n, dep, Image.open(os.path.join(folder, f"{n}.png")).convert("RGBA")) for n, dep in m["layer_list"]]
    else:
        fn, pal = PAINTERS[name]
        m = fn(pal, seed=sum(map(ord, name)))
        os.makedirs(folder, exist_ok=True)
        for n, dep, im in m["layers"]:
            im.save(os.path.join(folder, f"{n}.png"))
        out = {k: v for k, v in m.items() if k != "layers"}
        out["layer_list"] = [(n, dep) for n, dep, _ in m["layers"]]
        json.dump(out, open(meta, "w"))
    m["pal"] = PAINTERS[name][1]
    _cache[name] = m
    return m


def plate(name, build_dir):
    """Flattened 1280x720 view of a location at rest (for the review sheet)."""
    from .core import Cam
    m = load(name, build_dir)
    cam = Cam()
    base = Image.new("RGB", (1280, 720))
    for n, dep, im in m["layers"]:
        lay = cam.layer(im, dep)
        base.paste(lay, (0, 0), lay)
    return base
