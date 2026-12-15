"""2D textures used by the 3D assets: the half-sun sticker (4 wear levels),
the moth wing, and her jacket patch (= sticker level 0)."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "pipeline"))
from lib.core import fbm  # noqa: E402

GOLD = (242, 179, 60)
GOLD_D = (196, 118, 34)
CREAM = (246, 236, 214)
INK = (40, 24, 28)


def sticker(level=0, size=512, seed=1):
    """The half-sun sticker. level 0 = new, 1 = scuffed, 2 = cracked, 3 = edge only."""
    S = size
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # die-cut backing: rounded square
    d.rounded_rectangle([S * 0.06, S * 0.06, S * 0.94, S * 0.94], radius=S * 0.18, fill=CREAM + (255,), outline=INK + (255,), width=int(S * 0.018))
    cx, cy, r = S * 0.5, S * 0.64, S * 0.27
    # rays
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        r0, r1 = r * 1.18, r * (1.55 if i % 2 == 0 else 1.38)
        w = 0.07
        pts = [(cx + math.cos(a - w) * r0, cy - math.sin(a - w) * r0), (cx + math.cos(a) * r1, cy - math.sin(a) * r1),
               (cx + math.cos(a + w) * r0, cy - math.sin(a + w) * r0)]
        d.polygon(pts, fill=GOLD + (255,))
    # half sun with 3 horizon cuts (retro sunset)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=GOLD + (255,))
    for k, hh in enumerate((0.16, 0.36, 0.58)):
        y = cy - r * hh
        d.rectangle([cx - r, y - S * 0.008 * (k + 1), cx + r, y], fill=CREAM + (255,))
    # horizon line
    d.rectangle([S * 0.16, cy + S * 0.005, S * 0.84, cy + S * 0.03], fill=INK + (255,))
    # sea lines
    for k in range(3):
        y = cy + S * (0.07 + k * 0.05)
        w = S * (0.24 - k * 0.06)
        d.rectangle([cx - w, y, cx + w, y + S * 0.014], fill=GOLD_D + (255,))
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(S * 0.07))
        d.text((cx, S * 0.2), "LAST LIGHT", font=f, fill=INK + (255,), anchor="mm")
    except Exception:
        pass
    a = np.asarray(im).astype(np.float32)
    if level > 0:
        n = fbm(S, S, base=6, octaves=5, seed=seed)
        n2 = fbm(S, S, base=24, octaves=3, seed=seed + 9)
        yy, xx = np.mgrid[0:S, 0:S]
        # distance from the sun's curve edge: the edge survives the longest (it is the last light)
        dist = np.abs(np.hypot(xx - cx, yy - cy) - r) / S
        keep_edge = (dist < 0.02) & (yy < cy)
        thr = {1: 0.28, 2: 0.4, 3: 0.86}[level]
        wear = (n * 0.75 + n2 * 0.25) < thr
        if level == 3:
            wear = ~keep_edge | ((n2 < 0.35) & keep_edge)
        fade = 1.0 - {1: 0.12, 2: 0.28, 3: 0.35}[level]
        a[..., :3] = a[..., :3] * fade + np.array([150, 140, 135]) * (1 - fade) * (a[..., 3:4] > 0)
        a[..., 3] = np.where(wear, a[..., 3] * {1: 0.0, 2: 0.0, 3: 0.0}[level], a[..., 3])
        # scratches
        rng = np.random.default_rng(seed)
        sc = Image.new("L", (S, S), 0)
        sd = ImageDraw.Draw(sc)
        for _ in range({1: 6, 2: 14, 3: 4}[level]):
            x0, y0 = rng.uniform(0, S, 2)
            ang = rng.uniform(-0.6, 0.6)
            ln = rng.uniform(S * 0.2, S * 0.7)
            sd.line([(x0, y0), (x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln)], fill=255, width=int(rng.uniform(2, 6)))
        scn = np.asarray(sc) > 0
        a[..., 3] = np.where(scn, 0, a[..., 3])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def moth_wing(w=1024, h=1024, seed=4):
    """One wing pair half (fore + hind wing), dusty, heavy, with an eye spot.
    The hinge is at the left edge, middle."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    # forewing: long, angled up
    fore = [(0.02, 0.45), (0.25, 0.22), (0.55, 0.06), (0.86, 0.03), (0.98, 0.1), (0.92, 0.28), (0.7, 0.42), (0.35, 0.52), (0.04, 0.55)]
    hind = [(0.03, 0.55), (0.3, 0.56), (0.6, 0.62), (0.78, 0.76), (0.72, 0.92), (0.5, 0.98), (0.25, 0.9), (0.08, 0.72)]
    d.polygon([(x * w, y * h) for x, y in fore], fill=255)
    d.polygon([(x * w, y * h) for x, y in hind], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 128 else 0)
    # ragged edge
    n = fbm(w, h, base=40, octaves=3, seed=seed)
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
    alpha = ((m + (n - 0.5) * 0.5) > 0.5).astype(np.float32)
    # colour: dusty grey-brown with darker bands and veins
    tex = fbm(w, h, base=8, octaves=6, seed=seed + 1)
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    base = np.array([118, 104, 92], np.float32)
    dark = np.array([58, 48, 44], np.float32)
    light = np.array([176, 160, 140], np.float32)
    band = (np.sin((xx * 1.0 + yy * 0.6) * 22) * 0.5 + 0.5) ** 6
    col = base[None, None] * (0.75 + 0.5 * tex[..., None])
    col = col * (1 - band[..., None] * 0.45) + dark * band[..., None] * 0.45
    edge = np.clip(1 - m * 1.6, 0, 1) ** 0.6
    col = col * (1 - edge[..., None] * 0.5) + light * edge[..., None] * 0.25
    img = Image.fromarray(np.concatenate([col.clip(0, 255), alpha[..., None] * 255], -1).astype(np.uint8))
    dd = ImageDraw.Draw(img)
    # veins
    for t in (0.1, 0.22, 0.34, 0.46):
        dd.line([(0.03 * w, 0.5 * h), (0.5 * w, (0.42 - t * 0.6) * h), ((0.9 - t * 0.2) * w, (0.08 + t * 0.4) * h)], fill=(70, 58, 50, 200), width=4)
    for t in (0.2, 0.45, 0.7):
        dd.line([(0.03 * w, 0.56 * h), ((0.3 + t * 0.4) * w, (0.62 + t * 0.3) * h)], fill=(70, 58, 50, 200), width=4)
    # eye spots: one on each wing; faint gold centre (her light, in his fantasy)
    for (ex, ey, er) in ((0.62, 0.22, 0.075), (0.42, 0.78, 0.065)):
        x, y, r = ex * w, ey * h, er * w
        dd.ellipse([x - r, y - r, x + r, y + r], fill=(40, 32, 30, 255))
        dd.ellipse([x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7], fill=(150, 132, 110, 255))
        dd.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=(210, 160, 60, 255))
        dd.ellipse([x - r * 0.16, y - r * 0.16, x + r * 0.16, y + r * 0.16], fill=(30, 20, 18, 255))
    a = np.asarray(img).astype(np.uint8).copy()
    a[..., 3] = (alpha * 255).astype(np.uint8)
    return Image.fromarray(a)


def build(out):
    os.makedirs(out, exist_ok=True)
    for lv in range(4):
        sticker(lv).save(os.path.join(out, f"sticker_{lv}.png"))
    moth_wing().save(os.path.join(out, "moth_wing.png"))
    return out


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "build", "tex"))
