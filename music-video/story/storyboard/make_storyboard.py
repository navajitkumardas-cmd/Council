"""LAST LIGHT — rough storyboard v3 (procedural thumbnails, Pillow only).

One panel per shot in ../shotlist_data.py, drawn from each shot's `sb` recipe,
plus contact sheets. Rough on purpose: flat shapes, colour only where the colour
law needs it (gold = her, ember = him, red-pink = counterfeit, grey = silence).
Story shots get the 2.39 letterbox; vignettes are full frame.

    python3 story/storyboard/make_storyboard.py
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import shotlist_data as D  # noqa: E402

W, H = 640, 360
BAR = int((H - W / 2.39) / 2)  # letterbox bar height
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

GOLD = (245, 182, 52)
EMBER = (240, 110, 32)
PINK = (255, 60, 120)
RED = (230, 40, 50)
CYAN = (60, 220, 255)
MAG = (230, 70, 220)
GREY = (150, 156, 168)
INK = (14, 13, 18)
WHITE = (240, 236, 228)

PALETTES = {
    "night": [(8, 10, 28), (30, 18, 60), (70, 30, 90)],
    "dusk": [(30, 30, 80), (120, 50, 120), (240, 110, 120)],
    "day": [(250, 214, 170), (240, 200, 180), (200, 210, 220)],
    "dawn": [(150, 170, 205), (235, 200, 190), (250, 190, 150)],
    "red": [(20, 4, 8), (70, 10, 22), (120, 20, 40)],
    "grey": [(70, 78, 92), (95, 102, 115), (120, 126, 136)],
    "hospital": [(215, 220, 224), (232, 234, 236), (200, 206, 212)],
    "teal": [(6, 40, 48), (10, 60, 70), (4, 30, 38)],
    "black": [(4, 4, 6), (4, 4, 6), (4, 4, 6)],
    "lot": [(6, 4, 4), (20, 10, 8), (30, 14, 10)],
    "gold": [(60, 40, 30), (170, 120, 60), (240, 190, 110)],
    "blue": [(20, 30, 70), (50, 70, 120), (90, 110, 160)],
    "garage": [(30, 24, 20), (55, 44, 34), (40, 32, 26)],
    "golden": [(120, 80, 110), (240, 150, 80), (255, 200, 120)],
}


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Panel:
    def __init__(self, seed):
        self.img = Image.new("RGB", (W, H), INK)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.glow = Image.new("RGB", (W, H), (0, 0, 0))
        self.g = ImageDraw.Draw(self.glow)
        self.r = random.Random(seed)
        self.pal = "night"

    # -------- helpers
    def X(self, x):
        return int(x * W)

    def Y(self, y):
        return int(y * H)

    def light(self, x, y, r, c, a=1.0):
        c = tuple(int(v * a) for v in c)
        self.g.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def finish(self):
        g = self.glow.filter(ImageFilter.GaussianBlur(10))
        from PIL import ImageChops
        self.img = ImageChops.add(self.img, g)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def dark(self):
        return self.pal not in ("day", "dawn", "hospital", "gold", "golden")

    def sil(self):
        return INK if self.pal not in ("hospital",) else (40, 40, 48)


def build_ns(p):
    X, Y, d, r = p.X, p.Y, p.d, p.r

    def bg(kind):
        p.pal = kind
        a, b, c = PALETTES[kind]
        for y in range(H):
            t = y / H
            col = lerp(a, b, t * 2) if t < .5 else lerp(b, c, (t - .5) * 2)
            d.line([(0, y), (W, y)], fill=col)

    def hz(y):
        d.line([(0, Y(y)), (W, Y(y))], fill=(0, 0, 0, 120), width=2)

    def hline(y, col, clean=0):
        d.line([(X(.08), Y(y)), (X(.92), Y(y))], fill=col, width=3)
        p.light(X(.5), Y(y), 60, col, .35)

    def stars(n=70):
        for _ in range(n):
            x, y = r.randint(0, W), r.randint(0, int(H * .55))
            d.point((x, y), fill=(230, 230, 255))

    def skyline(y, eq=0, dim=0, soft=0):
        x = -10
        base = Y(y)
        while x < W:
            w = r.randint(18, 42)
            h = r.randint(30, 120) * (.6 if dim else 1)
            col = (20, 16, 40) if p.dark() else (200, 170, 170)
            if soft:
                col = (225, 190, 175)
            if p.pal == "golden":
                col = (90, 50, 70)
            d.rectangle([x, base - h, x + w, base], fill=col)
            if eq:
                cap = EMBER if soft else (MAG if r.random() < .5 else CYAN)
                d.rectangle([x + 2, base - h - 4, x + w - 2, base - h], fill=cap)
                if not soft:
                    p.light(x + w // 2, int(base - h), 8, cap, .5)
            if p.dark() and not soft:
                for _ in range(int(w * h / 180)):
                    wx, wy = r.randint(x + 2, x + w - 3), r.randint(int(base - h + 4), base - 2)
                    d.point((wx, wy), fill=(255, 220, 160) if r.random() < .5 else CYAN)
            x += w + r.randint(0, 6)

    def sea(y, day=0, light=0):
        top = Y(y)
        col = (20, 30, 60) if not day else (150, 180, 200)
        if light:
            col = (60, 40, 110)
        if p.pal == "golden":
            col = (200, 120, 80)
        d.rectangle([0, top, W, H], fill=col)
        for i in range(40):
            yy = r.randint(top, H)
            xx = r.randint(0, W)
            c = (255, 200, 230, 90) if light else (255, 255, 255, 50)
            d.line([(xx, yy), (xx + r.randint(10, 40), yy)], fill=c)

    def road(vx, vy, w=1.0):
        vx, vy = X(vx), Y(vy)
        col = (25, 22, 32) if p.dark() else (110, 110, 125)
        d.polygon([(vx, vy), (int(-W * .1 * w), H), (int(W * (1 + .1 * w)), H)], fill=col)
        for i in range(8):
            t0, t1 = (i / 8) ** 2, ((i + .4) / 8) ** 2
            d.line([(vx, vy + (H - vy) * t0), (vx, vy + (H - vy) * t1)], fill=(240, 230, 200), width=max(1, int(4 * t1)))

    def wave(y, col, phase=0):
        pts = [(x, Y(y) + 6 * math.sin(x / 18 + phase)) for x in range(0, W, 4)]
        d.line(pts, fill=col, width=3)
        for x, yy in pts[::6]:
            p.light(x, int(yy), 6, col, .4)

    def palm(x, y, h):
        x0, y0 = X(x), Y(y)
        top = (x0 + 12, y0 - Y(h))
        d.line([(x0, y0), top], fill=p.sil(), width=6)
        for k in range(8):
            a = k / 8 * math.pi * 2
            d.line([top, (top[0] + 40 * math.cos(a), top[1] + 18 * math.sin(a) + 12)], fill=p.sil(), width=5)

    def streak(pts, col, wd=4):
        P = [(X(a), Y(b)) for a, b in pts]
        d.line(P, fill=col, width=wd, joint="curve")
        for (x, y) in P:
            p.light(x, y, 18, col, .6)
        for i in range(len(P) - 1):
            for t in (.25, .5, .75):
                x = P[i][0] + (P[i + 1][0] - P[i][0]) * t
                y = P[i][1] + (P[i + 1][1] - P[i][1]) * t
                p.light(int(x), int(y), 14, col, .5)

    def staff(y):
        for i in range(5):
            d.line([(0, Y(y) + i * 14), (W, Y(y) + i * 14)], fill=(200, 200, 255, 60))

    def dot(x, y, col, rad=7):
        d.ellipse([X(x) - rad, Y(y) - rad, X(x) + rad, Y(y) + rad], fill=col)
        p.light(X(x), Y(y), rad * 3, col, .8)

    def tag(t):
        f = ImageFont.truetype(FONTB, 13)
        tw = d.textlength(t, font=f)
        d.rectangle([W - tw - 18, BAR + 6, W - 6, BAR + 24], fill=(0, 0, 0, 160))
        d.text((W - tw - 12, BAR + 8), t, font=f, fill=WHITE)

    def cam(t):
        f = ImageFont.truetype(FONT, 12)
        d.text((10, H - BAR - 20), "cam: " + t, font=f, fill=(255, 90, 90))

    # -------- bikes and people
    def rider(x0, y0, s, kind, col=None):
        col = col or p.sil()
        if kind == "sport":
            d.polygon([(x0 - 5 * s, y0 - 52 * s), (x0 + 30 * s, y0 - 64 * s), (x0 + 38 * s, y0 - 56 * s), (x0 + 2 * s, y0 - 40 * s)], fill=col)
            d.ellipse([x0 + 28 * s, y0 - 76 * s, x0 + 46 * s, y0 - 58 * s], fill=col)
        else:
            d.polygon([(x0 - 6 * s, y0 - 46 * s), (x0 + 4 * s, y0 - 88 * s), (x0 + 16 * s, y0 - 86 * s), (x0 + 10 * s, y0 - 44 * s)], fill=col)
            d.ellipse([x0 + 1 * s, y0 - 106 * s, x0 + 19 * s, y0 - 86 * s], fill=col)
            d.line([(x0 + 12 * s, y0 - 80 * s), (x0 + 34 * s, y0 - 70 * s)], fill=col, width=max(2, int(5 * s)))

    def bike(kind, x, y, s, pillion=0, dutch=0):
        x0, y0 = X(x), Y(y)
        s = s * 1.1
        c = p.sil()
        wr = 16 * s
        fx, rx = x0 + 40 * s, x0 - 40 * s
        for wx in (fx, rx):
            d.ellipse([wx - wr, y0 - 2 * wr, wx + wr, y0], outline=c, width=max(2, int(4 * s)))
        if kind == "sport":
            d.polygon([(rx, y0 - wr), (x0 - 10 * s, y0 - 46 * s), (fx + 6 * s, y0 - 52 * s), (fx + 14 * s, y0 - 30 * s), (fx, y0 - wr)], fill=(150, 20, 30))
            dot_x = rx - 4 * s
            rider(x0 - 8 * s, y0 - 4 * s, s, "sport")
            d.ellipse([dot_x - 3, y0 - 40 * s - 3, dot_x + 3, y0 - 40 * s + 3], fill=EMBER)
            p.light(int(dot_x), int(y0 - 40 * s), 10, EMBER)
        elif kind == "bobber":
            # her naked superbike: gold trellis frame, muscular tank, round lamp, short upswept tail
            d.polygon([(rx, y0 - wr), (x0 - 34 * s, y0 - 46 * s), (x0 - 10 * s, y0 - 44 * s), (fx - 6 * s, y0 - 44 * s), (fx, y0 - wr)], fill=c)
            tr = [(x0 - 22 * s, y0 - 20 * s), (x0 - 12 * s, y0 - 40 * s), (x0 - 2 * s, y0 - 20 * s), (x0 + 8 * s, y0 - 40 * s), (x0 + 18 * s, y0 - 20 * s), (x0 + 28 * s, y0 - 40 * s)]
            d.line(tr, fill=GOLD, width=max(1, int(2 * s)))
            p.light(int(x0), int(y0 - 30 * s), int(20 * s), GOLD, .35)
            d.ellipse([x0 - 6 * s, y0 - 58 * s, x0 + 30 * s, y0 - 40 * s], fill=c)
            d.ellipse([fx + 2 * s, y0 - 60 * s, fx + 14 * s, y0 - 48 * s], fill=(230, 220, 190))
            rider(x0 - 10 * s, y0 - 6 * s, s * .95, "up", c)
            if pillion:
                rider(x0 - 32 * s, y0 - 6 * s, s * .9, "up", (60, 40, 40))
        else:  # cruiser
            d.polygon([(rx - 6 * s, y0 - wr), (x0 - 24 * s, y0 - 30 * s), (x0 + 24 * s, y0 - 34 * s), (fx + 6 * s, y0 - wr)], fill=c)
            d.ellipse([x0 - 2 * s, y0 - 46 * s, x0 + 30 * s, y0 - 30 * s], fill=(150, 20, 30))
            d.line([(fx, y0 - wr), (fx - 4 * s, y0 - 70 * s), (fx - 14 * s, y0 - 74 * s)], fill=c, width=max(2, int(4 * s)))
            rider(x0 - 14 * s, y0 - 4 * s, s, "up", c)
            ex = rx - 6 * s
            d.ellipse([ex - 3, y0 - 30 * s - 3, ex + 3, y0 - 30 * s + 3], fill=EMBER)

    def bike_rear(x, y, s, light=EMBER, who="him"):
        x0, y0 = X(x), Y(y)
        c = p.sil()
        d.rectangle([x0 - 6 * s, y0 - 40 * s, x0 + 6 * s, y0], fill=c)
        d.polygon([(x0 - 22 * s, y0 - 40 * s), (x0 + 22 * s, y0 - 40 * s), (x0 + 12 * s, y0 - 100 * s), (x0 - 12 * s, y0 - 100 * s)], fill=c)
        hc = GOLD if who == "her" else c
        d.ellipse([x0 - 14 * s, y0 - 128 * s, x0 + 14 * s, y0 - 98 * s], fill=c)
        if who == "her":
            p.light(x0, int(y0 - 112 * s), int(16 * s), GOLD, .5)
            for k in range(5):
                d.line([(x0 + 10 * s, y0 - 112 * s), (x0 + (30 + k * 6) * s, y0 - (118 - k * 6) * s)], fill=(60, 36, 25), width=2)
        d.ellipse([x0 - 5 * s, y0 - 50 * s, x0 + 5 * s, y0 - 40 * s], fill=light)
        p.light(x0, int(y0 - 45 * s), int(14 * s), light)

    def fig(x, y, s, pose="stand"):
        x0, y0 = X(x), Y(y)
        c = p.sil()
        S = 100 * s
        head = (x0, y0 - S * 1.0)
        if pose == "sit":
            d.polygon([(x0 - 14 * s, y0 - S * .45), (x0 + 14 * s, y0 - S * .45), (x0 + 10 * s, y0 - S * .88), (x0 - 10 * s, y0 - S * .88)], fill=c)
            d.line([(x0 - 10 * s, y0 - S * .45), (x0 - 40 * s, y0 - S * .4), (x0 - 40 * s, y0)], fill=c, width=int(8 * s) + 1)
            head = (x0 + 4 * s, y0 - S * .98)
        elif pose == "tumble":
            d.line([(x0 - 40 * s, y0 + 20 * s), (x0 + 40 * s, y0 - 20 * s)], fill=WHITE, width=int(18 * s))
            d.line([(x0 - 10 * s, y0), (x0 - 40 * s, y0 - 40 * s)], fill=WHITE, width=int(8 * s))
            d.line([(x0 + 10 * s, y0), (x0 + 30 * s, y0 + 40 * s)], fill=WHITE, width=int(8 * s))
            head = (x0 + 52 * s, y0 - 26 * s)
            d.ellipse([head[0] - 14 * s, head[1] - 14 * s, head[0] + 14 * s, head[1] + 14 * s], fill=WHITE)
            return
        elif pose == "float":
            d.polygon([(x0 - 14 * s, y0), (x0 + 14 * s, y0), (x0 + 10 * s, y0 - S * .6), (x0 - 10 * s, y0 - S * .6)], fill=(10, 20, 25))
            d.line([(x0 - 6 * s, y0), (x0 - 16 * s, y0 + S * .4)], fill=(10, 20, 25), width=int(8 * s))
            d.line([(x0 + 6 * s, y0), (x0 + 20 * s, y0 + S * .35)], fill=(10, 20, 25), width=int(8 * s))
            head = (x0, y0 - S * .72)
            c = (10, 20, 25)
        else:
            d.polygon([(x0 - 14 * s, y0 - S * .5), (x0 + 14 * s, y0 - S * .5), (x0 + 12 * s, y0 - S * .88), (x0 - 12 * s, y0 - S * .88)], fill=c)
            spread = {"stand": 6, "walk": 18, "run": 30}.get(pose, 6)
            d.line([(x0 - 6 * s, y0 - S * .5), (x0 - spread * s, y0)], fill=c, width=int(9 * s) + 1)
            d.line([(x0 + 6 * s, y0 - S * .5), (x0 + spread * s, y0)], fill=c, width=int(9 * s) + 1)
            arm = 26 if pose == "run" else 8
            d.line([(x0 - 12 * s, y0 - S * .86), (x0 - (12 + arm) * s, y0 - S * .55)], fill=c, width=int(7 * s) + 1)
            d.line([(x0 + 12 * s, y0 - S * .86), (x0 + (12 + arm) * s, y0 - S * .55)], fill=c, width=int(7 * s) + 1)
        d.ellipse([head[0] - 12 * s, head[1] - 12 * s, head[0] + 12 * s, head[1] + 12 * s], fill=c)

    def ghost(x, y):
        x0, y0 = X(x), Y(y)
        for k in range(0, 140, 12):
            d.line([(x0 - 50 + k, y0 - 2), (x0 - 44 + k, y0 - 2)], fill=(200, 200, 220, 150), width=2)
        d.rectangle([x0 - 50, y0 - 70, x0 + 90, y0], outline=(200, 200, 220, 70), width=1)

    def hug(x, y, s):
        x0, y0 = X(x), Y(y)
        c = INK
        d.polygon([(x0 - 40 * s, y0), (x0 - 4 * s, y0), (x0 - 2 * s, y0 - 150 * s), (x0 - 36 * s, y0 - 150 * s)], fill=c)
        d.ellipse([x0 - 32 * s, y0 - 190 * s, x0 - 2 * s, y0 - 150 * s], fill=c)
        d.polygon([(x0 + 2 * s, y0), (x0 + 34 * s, y0), (x0 + 30 * s, y0 - 140 * s), (x0 + 4 * s, y0 - 140 * s)], fill=(235, 220, 190))
        d.ellipse([x0 + 2 * s, y0 - 176 * s, x0 + 30 * s, y0 - 140 * s], fill=(60, 36, 25))
        d.line([(x0 + 20 * s, y0 - 130 * s), (x0 - 20 * s, y0 - 118 * s)], fill=(235, 220, 190), width=int(10 * s))
        d.line([(x0 - 30 * s, y0 - 120 * s), (x0 - 6 * s, y0 - 100 * s)], fill=(60, 60, 70), width=int(9 * s))
        p.light(x0, int(y0 - 120 * s), int(120 * s), GOLD, .6)

    # -------- set pieces
    def causeway(y, bent=None):
        yy = Y(y)
        d.rectangle([0, yy, W, yy + 8], fill=(30, 26, 44))
        for i in range(0, W, 90):
            d.line([(i, yy), (i, yy - 60)], fill=(40, 36, 60), width=3)
            d.ellipse([i - 3, yy - 64, i + 7, yy - 58], fill=(255, 220, 160))
            p.light(i + 2, yy - 60, 12, (255, 200, 140), .6)
        if bent:
            bx = X(bent)
            d.line([(bx, yy), (bx, yy - 50), (bx + 20, yy - 66)], fill=(60, 56, 80), width=4)
            d.ellipse([bx + 16, yy - 70, bx + 28, yy - 62], fill=(255, 220, 160))

    def canopy():
        d.rectangle([X(.12), Y(.28), X(.88), Y(.33)], fill=(230, 228, 236))
        for x in (.18, .82):
            d.rectangle([X(x) - 4, Y(.33), X(x) + 4, Y(.8)], fill=(200, 200, 210))
        p.light(X(.5), Y(.6), 150, (120, 140, 180), .5)
        d.rectangle([X(.48), Y(.64), X(.52), Y(.8)], fill=(170, 170, 180))

    def signs():
        for _ in range(14):
            x, y = r.randint(0, W), r.randint(30, int(H * .55))
            col = r.choice([CYAN, PINK, (120, 255, 200)])
            d.rectangle([x, y, x + r.randint(20, 50), y + 12], outline=col, width=2)
            p.light(x + 15, y + 6, 14, col, .5)

    def smear():
        img = p.img.filter(ImageFilter.BoxBlur(0))
        for k in range(1, 4):
            sh = img.transform(img.size, Image.AFFINE, (1, 0, -10 * k, 0, 1, 0))
            p.img.paste(Image.blend(p.img, sh, .25), (0, 0))

    def ribbon():
        pts = [(X(.15), H), (X(.35), Y(.7)), (X(.55), Y(.45)), (X(.7), Y(.28)), (X(.8), Y(.15))]
        d.line(pts, fill=GOLD, width=3, joint="curve")
        d.line([(x + 18, y) for x, y in pts], fill=(255, 140, 200), width=3, joint="curve")

    def tank(x, y, s, stage):
        x0, y0 = X(x), Y(y)
        R = 120 * s
        d.ellipse([x0 - R, y0 - R * .55, x0 + R, y0 + R * .55], fill=(160, 22, 34))
        d.arc([x0 - R * .8, y0 - R * .45, x0 + R * .8, y0 + R * .35], 200, 320, fill=(255, 140, 140), width=3)
        sr = 26 * s
        cx, cy = x0 + R * .1, y0 - R * .05
        if stage < 0:
            pass  # plain tank (no sticker any more: the token is the key charm)
        elif stage < 3:
            d.rounded_rectangle([cx - sr, cy - sr, cx + sr, cy + sr], radius=int(sr * .3), fill=(245, 232, 205))
            d.pieslice([cx - sr * .6, cy - sr * .5, cx + sr * .6, cy + sr * .7], 180, 360, fill=GOLD)
            d.line([(cx - sr * .8, cy + sr * .12), (cx + sr * .8, cy + sr * .12)], fill=INK, width=2)
            for _ in range(stage * 14):
                rx, ry = cx + r.uniform(-sr, sr), cy + r.uniform(-sr, sr)
                rr = r.uniform(1, 4 * s + 1)
                d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=(160, 22, 34))
        else:
            d.arc([cx - sr * .6, cy - sr * .5, cx + sr * .6, cy + sr * .7], 185, 355, fill=GOLD, width=max(2, int(4 * s)))
        if stage >= 0:
            p.light(int(cx), int(cy), int(sr * (1.4 if stage < 3 else .7)), GOLD, .4 if stage < 3 else .25)
        if stage >= 2 or stage == -2:
            d.line([(x0 - R * .7, y0 + R * .2), (x0 - R * .1, y0 + R * .3)], fill=(240, 230, 220), width=2)

    def hand(x, y):
        x0, y0 = X(x), Y(y)
        c = (120, 80, 64) if p.dark() else (190, 140, 110)
        d.ellipse([x0 - 18, y0 - 12, x0 + 18, y0 + 14], fill=c)
        for k in range(4):
            d.line([(x0 - 12 + k * 8, y0 - 6), (x0 - 14 + k * 8, y0 - 26)], fill=c, width=6)

    def box(x, y, w, h, col):
        d.rectangle([X(x), Y(y), X(x + w), Y(y + h)], fill=col)
        p.light(X(x + w / 2), Y(y + h / 2), int(W * w), col, .5)

    def mirror(x, y, rad, what):
        x0, y0, R = X(x), Y(y), int(rad * H)
        d.ellipse([x0 - R * 1.3, y0 - R, x0 + R * 1.3, y0 + R], fill=(30, 34, 46), outline=(180, 180, 190), width=4)
        if what == "her":
            d.line([(x0 - R, y0 + 10), (x0 + R, y0 - 4)], fill=GOLD, width=5)
            d.ellipse([x0 + 10, y0 - 30, x0 + 40, y0 - 4], fill=INK)
            d.chord([x0 + 12, y0 - 26, x0 + 38, y0 - 8], 0, 180, fill=GOLD)
            p.light(x0 + 25, y0 - 16, 30, GOLD)
        elif what == "eyes":
            d.rectangle([x0 - R, y0 - 14, x0 + R, y0 + 14], fill=(140, 96, 76))
            for ex in (-28, 28):
                d.ellipse([x0 + ex - 9, y0 - 6, x0 + ex + 9, y0 + 6], fill=WHITE)
                d.ellipse([x0 + ex - 4, y0 - 4, x0 + ex + 4, y0 + 4], fill=INK)
                d.arc([x0 + ex - 12, y0 - 2, x0 + ex + 12, y0 + 14], 200, 340, fill=INK, width=2)
            d.rectangle([x0 - R * 1.2, y0 - R, x0 + R * 1.2, y0 - 14], fill=INK)
            d.rectangle([x0 - R * 1.2, y0 + 14, x0 + R * 1.2, y0 + R], fill=INK)
        elif what == "face":
            d.ellipse([x0 - R * .45, y0 - R * .7, x0 + R * .45, y0 + R * .7], fill=(200, 150, 120))
            for k in range(6):
                d.arc([x0 - R * .6, y0 - R * .9 + k * 8, x0 + R * .6, y0 - R * .4 + k * 8], 190, 350, fill=WHITE, width=2)
            for ex in (-14, 14):
                d.ellipse([x0 + ex - 5, y0 - 4, x0 + ex + 5, y0 + 4], fill=INK)
            d.line([(x0 + R * .9, y0 + R * .6), (x0 + R * 1.4, y0 + R * 1.2)], fill=WHITE, width=3)
        elif what == "clean":
            d.line([(x0 - R, y0 + R * .4), (x0 + R, y0 - R * .5)], fill=(220, 220, 240, 160), width=14)
        d.ellipse([x0 - R * 1.3, y0 - R, x0 + R * 1.3, y0 + R], outline=(200, 200, 210), width=4)

    def visor(x, y, rad, what):
        x0, y0, R = X(x), Y(y), int(rad * H)
        d.ellipse([x0 - R * 1.5, y0 - R * 1.4, x0 + R * 1.5, y0 + R * 1.3], fill=(18, 16, 22))
        vb = [x0 - R * 1.25, y0 - R * .5, x0 + R * 1.25, y0 + R * .45]
        base = (60, 40, 10) if what == "gold" else (10, 14, 30)
        d.rounded_rectangle(vb, radius=R // 2, fill=base)
        if what == "gold":
            d.rounded_rectangle(vb, radius=R // 2, fill=(200, 150, 40))
            d.line([(vb[0] + 20, vb[1] + 14), (vb[2] - 40, vb[1] + 8)], fill=(255, 240, 200), width=4)
        elif what == "city":
            for k in range(14):
                bx = vb[0] + 12 + k * (vb[2] - vb[0] - 24) / 14
                h = r.randint(10, int(R * .7))
                col = CYAN if k % 2 else MAG
                d.rectangle([bx, vb[3] - 6 - h, bx + 10, vb[3] - 6], fill=col)
            p.light(x0, y0, R, MAG, .4)
        elif what == "her":
            d.line([(vb[0] + 10, y0), (vb[2] - 10, y0)], fill=GOLD, width=2)
            d.ellipse([x0 + 20, y0 - 30, x0 + 46, y0 - 4], fill=(40, 30, 30))
            d.chord([x0 + 22, y0 - 26, x0 + 44, y0 - 8], 90, 270, fill=GOLD)
        elif what == "flowers":
            for _ in range(30):
                fx_, fy = r.uniform(vb[0] + 10, vb[2] - 10), r.uniform(vb[1] + 6, vb[3] - 6)
                rr = r.uniform(4, 10)
                d.ellipse([fx_ - rr, fy - rr, fx_ + rr, fy + rr], fill=GOLD)
                d.ellipse([fx_ - 2, fy - 2, fx_ + 2, fy + 2], fill=(140, 70, 10))
            p.light(x0, y0, R, GOLD, .5)
        elif what == "noise":
            for _ in range(20):
                yy = r.uniform(vb[1], vb[3])
                d.rectangle([vb[0], yy, vb[2], yy + r.uniform(2, 8)], fill=r.choice([PINK, RED, GOLD, WHITE]))
        elif what == "small":
            fig(.58, .62, .25, "stand")
        d.rounded_rectangle(vb, radius=R // 2, outline=(90, 90, 100), width=3)

    def droplets(n):
        for _ in range(n):
            x, y, rr = r.randint(0, W), r.randint(BAR, H - BAR), r.uniform(3, 9)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(200, 230, 255), width=1, fill=(40, 60, 100))
            d.point((x, y), fill=(250, 210, 120))

    def taillights(n, col=RED):
        for _ in range(n):
            x, y = r.randint(40, W - 40), r.randint(int(H * .58), int(H * .8))
            for dx in (-6, 6):
                d.ellipse([x + dx - 3, y - 2, x + dx + 3, y + 2], fill=col)
            p.light(x, y, 14, col, .7)

    def weave():
        a = [(X(.48 + .06 * math.sin(t / 2)), Y(.95 - t * .055)) for t in range(10)]
        b = [(X(.52 + .06 * math.sin(t / 2 + 3)), Y(.95 - t * .055)) for t in range(10)]
        d.line(a, fill=EMBER, width=3, joint="curve")
        d.line(b, fill=GOLD, width=3, joint="curve")
        p.light(*a[-1], 12, EMBER)
        p.light(*b[-1], 12, GOLD)

    def petals(n):
        for _ in range(n):
            x, y = r.randint(X(.55), W), r.randint(BAR, H - BAR)
            d.ellipse([x, y, x + 8, y + 4], fill=GOLD)

    def phone(x, y):
        x0, y0 = X(x), Y(y)
        p.light(x0, y0, 60, GOLD, .9)
        d.rectangle([x0 - 50, y0 - 16, x0 + 50, y0 + 16], fill=(10, 10, 12))
        d.rectangle([x0 - 140, y0 + 16, x0 + 160, y0 + 22], fill=(40, 10, 14))

    def blinds():
        for k in range(14):
            y = Y(.15) + k * 12
            d.rectangle([X(.55), y, X(.85), y + 6], fill=(255, 80, 40))
            p.light(X(.7), y, 20, (200, 40, 20), .3)
        for k in range(12):
            y = Y(.5) + k * 10
            d.line([(0, y + k * 3), (W, y - 40 + k * 3)], fill=(255, 60, 40, 60), width=3)

    def fork():
        d.rectangle([0, 0, W, H], fill=(10, 18, 40))
        d.line([(X(.0), Y(.75)), (X(1), Y(.55))], fill=(60, 56, 80), width=10)
        d.line([(X(.45), Y(.66)), (X(.6), Y(.0))], fill=(60, 56, 80), width=10)
        for _ in range(50):
            x, y = r.randint(0, W), r.randint(0, H)
            d.point((x, y), fill=(40, 70, 120))

    def thumb():
        d.rounded_rectangle([X(.3), Y(.45), X(.7), Y(.65)], radius=10, fill=(30, 30, 36))
        d.ellipse([X(.45), Y(.4), X(.6), Y(.6)], fill=(20, 18, 22))
        d.polygon([(X(.52), Y(.5)), (X(.62), Y(.42)), (X(.66), Y(.48))], fill=RED)

    def glitch(n):
        for _ in range(n):
            y = r.randint(BAR, H - BAR - 10)
            h = r.randint(3, 14)
            off = r.randint(-30, 30)
            band = p.img.crop((0, y, W, y + h))
            p.img.paste(band, (off, y))
            d.rectangle([0, y, W, y + 2], fill=r.choice([PINK, RED, (255, 255, 255)]) + (160,))

    def flame(x, y, s):
        x0, y0 = X(x), Y(y)
        for k, (col, sc) in enumerate([((200, 40, 30), 1.0), ((240, 140, 40), .7), ((255, 220, 120), .4)]):
            R = 90 * s * sc
            d.polygon([(x0 - R * .7, y0 + R * .6), (x0, y0 - R * 1.6), (x0 + R * .7, y0 + R * .6)], fill=col)
            d.ellipse([x0 - R * .7, y0, x0 + R * .7, y0 + R * 1.1], fill=col)
        p.light(x0, y0, int(160 * s), (255, 160, 60), .9)

    def spot(y, s):
        """Round 14: the moth man's light, a pale beam from off frame left at head height."""
        y0 = Y(y)
        for k in range(6):
            w = int((30 + 26 * k) * s)
            p.light(int(X(.05 + .12 * k)), y0, w, (235, 235, 228), .55 - .07 * k)

    def mothman(x, y, s, burn=0):
        x0, y0 = X(x), Y(y)
        wc = (110, 200, 100) if not burn else (150, 90, 40)   # luna green; scorched brown
        for sgn in (-1, 1):
            d.polygon([(x0, y0 - 110 * s), (x0 + sgn * 120 * s, y0 - 170 * s), (x0 + sgn * 100 * s, y0 - 60 * s)], fill=wc)
            d.ellipse([x0 + sgn * 70 * s - 8 * s, y0 - 130 * s, x0 + sgn * 70 * s + 8 * s, y0 - 114 * s], fill=(30, 20, 10))
        if burn:
            p.light(x0, int(y0 - 120 * s), int(110 * s), (255, 250, 235))
        d.polygon([(x0 - 16 * s, y0 - 50 * s), (x0 + 16 * s, y0 - 50 * s), (x0 + 13 * s, y0 - 120 * s), (x0 - 13 * s, y0 - 120 * s)], outline=(236, 236, 230))
        d.line([(x0 - 8 * s, y0 - 50 * s), (x0 - 12 * s, y0)], fill=(236, 236, 230), width=max(1, int(3 * s)))
        d.line([(x0 + 8 * s, y0 - 50 * s), (x0 + 12 * s, y0)], fill=(236, 236, 230), width=max(1, int(3 * s)))
        d.line([(x0 - 12 * s, y0 - 116 * s), (x0 - 20 * s, y0 - 70 * s), (x0 - 14 * s, y0 - 60 * s)], fill=(236, 236, 230), width=max(1, int(3 * s)))
        d.line([(x0 + 12 * s, y0 - 116 * s), (x0 + 26 * s, y0 - 120 * s), (x0 + 36 * s, y0 - 110 * s)], fill=(236, 236, 230), width=max(1, int(3 * s)))
        hx, hy = x0, y0 - 136 * s
        d.ellipse([hx - 15 * s, hy - 17 * s, hx + 15 * s, hy + 17 * s], fill=(230, 222, 204))
        for k in range(4):
            d.line([(hx - 15 * s, hy - 10 * s + k * 7 * s), (hx + 15 * s, hy - 6 * s + k * 7 * s)], fill=(180, 170, 150), width=1)

    def ash(n):
        for _ in range(n):
            x, y = r.randint(0, W), r.randint(0, H)
            d.ellipse([x, y, x + 2, y + 2], fill=(160, 150, 140))

    def snakes():
        for k in range(3):
            pts = [(X(.35) + t * 12, Y(.45) + 14 * math.sin(t / 2 + k) + k * 12) for t in range(22)]
            d.line(pts, fill=(200, 200, 210, 200), width=6, joint="curve")
            d.ellipse([pts[-1][0] - 6, pts[-1][1] - 5, pts[-1][0] + 8, pts[-1][1] + 5], fill=(200, 200, 210))
        dot(.33, .48, PINK, 4)

    def overpass():
        d.rectangle([0, Y(.2), W, Y(.3)], fill=(30, 10, 14))
        for x in (.15, .55, .9):
            d.rectangle([X(x) - 10, Y(.3), X(x) + 10, Y(.85)], fill=(36, 12, 16))
        for x in (.3, .7):
            p.light(X(x), Y(.35), 50, (255, 140, 60), .6)

    def billboards():
        for k in range(4):
            x = 20 + k * 160
            y = r.randint(30, 80)
            d.rectangle([x, y, x + 120, y + 60], fill=(30, 20, 40), outline=GOLD, width=2)
            if k % 2:
                d.pieslice([x + 40, y + 18, x + 80, y + 58], 180, 360, fill=GOLD)
            else:
                d.chord([x + 30, y + 15, x + 90, y + 45], 0, 180, fill=GOLD)
            p.light(x + 60, y + 30, 40, GOLD, .6)

    def smoke(x, y, col):
        for k in range(6):
            p.light(X(x) + k * 8, Y(y) - k * 18, 30 - k * 2, col, .8)

    def gauge(x, y):
        x0, y0 = X(x), Y(y)
        d.ellipse([x0 - 70, y0 - 70, x0 + 70, y0 + 70], fill=(14, 12, 16), outline=(200, 200, 210), width=3)
        d.arc([x0 - 60, y0 - 60, x0 + 60, y0 + 60], 300, 30, fill=RED, width=8)
        d.line([(x0, y0), (x0 + 56, y0 - 24)], fill=(255, 255, 255), width=4)

    def arrow(x0, y0, x1, y1):
        d.line([(X(x0), Y(y0)), (X(x1), Y(y1))], fill=(255, 90, 90), width=3)
        d.ellipse([X(x1) - 5, Y(y1) - 5, X(x1) + 5, Y(y1) + 5], fill=(255, 90, 90))

    def shimmer(x, y):
        for k in range(12):
            yy = Y(y) - 60 + k * 8
            d.line([(X(x) - 30 + 6 * math.sin(k), yy), (X(x) + 30 + 6 * math.sin(k + 1), yy)], fill=(255, 220, 170, 120 - k * 8), width=3)
        p.light(X(x), Y(y) - 20, 50, GOLD, .5)

    def arm():
        d.line([(X(.0), Y(.9)), (X(.35), Y(.72))], fill=INK, width=24)
        d.ellipse([X(.33), Y(.68), X(.4), Y(.77)], fill=INK)

    def shoulder(x):
        d.ellipse([X(x) - 120, Y(.45), X(x) + 60, Y(1.3)], fill=(220, 200, 170))
        d.ellipse([X(x) - 70, Y(.05), X(x) + 30, Y(.55)], fill=(60, 36, 25))

    def throttle():
        d.rounded_rectangle([X(.1), Y(.48), X(.8), Y(.6)], radius=12, fill=(28, 28, 32))
        d.ellipse([X(.45), Y(.36), X(.75), Y(.72)], fill=(18, 16, 20))
        d.arc([X(.4), Y(.3), X(.8), Y(.78)], 290, 60, fill=RED, width=4)

    def jelly(n):
        for _ in range(n):
            x, y = r.randint(40, W - 60), r.randint(BAR, int(H * .7))
            col = r.choice([CYAN, PINK, GOLD])
            d.rounded_rectangle([x, y, x + 50, y + 16], radius=6, outline=col, width=2)
            for k in range(4):
                d.line([(x + 8 + k * 11, y + 16), (x + 6 + k * 11, y + 46)], fill=col + (110,), width=1)

    def shafts():
        for k in range(6):
            x = 60 + k * 100
            d.polygon([(x, 0), (x + 30, 0), (x - 40, H), (x - 80, H)], fill=(120, 220, 220, 25))

    def jacket():
        d.rectangle([0, 0, W, H], fill=(235, 222, 192))
        d.rectangle([X(.35), 0, X(.42), H], fill=(232, 105, 42))
        d.pieslice([X(.6), Y(.2), X(.75), Y(.45)], 180, 360, fill=GOLD)
        p.light(W // 2, H // 2, 200, GOLD, .3)

    def fingers():
        c = (26, 24, 30)
        for k in range(4):
            d.rounded_rectangle([X(.05), Y(.38) + k * 26, X(.3) - k * 10, Y(.38) + k * 26 + 20], radius=10, fill=c)

    def shards(n):
        for _ in range(n):
            x, y = r.randint(0, W), r.randint(BAR, H - BAR)
            sz = r.uniform(3, 12)
            col = r.choice([WHITE, PINK, CYAN, (200, 200, 255)])
            d.polygon([(x, y), (x + sz, y + sz * .3), (x + sz * .4, y + sz)], fill=col)

    def bed(x, y):
        d.rectangle([X(x) - 120, Y(y) - 20, X(x) + 120, Y(y) + 10], fill=(235, 238, 242), outline=(150, 160, 170))
        d.line([(X(x) - 120, Y(y) - 20), (X(x) - 120, Y(y) - 70)], fill=(150, 160, 170), width=4)

    def stubs(x, y):
        for dx in (0, 40):
            d.polygon([(X(x) + dx, Y(y)), (X(x) + dx + 30, Y(y) - 14), (X(x) + dx + 26, Y(y) + 4)], fill=(40, 30, 24))

    def window(x, y):
        d.rectangle([X(x) - 60, Y(y) - 70, X(x) + 60, Y(y) + 70], fill=(140, 150, 165), outline=(60, 66, 80), width=4)
        for _ in range(30):
            rx, ry = r.randint(X(x) - 56, X(x) + 56), r.randint(Y(y) - 66, Y(y) + 60)
            d.line([(rx, ry), (rx - 2, ry + 8)], fill=(200, 210, 225), width=1)

    def clock(x, y):
        d.ellipse([X(x) - 22, Y(y) - 22, X(x) + 22, Y(y) + 22], fill=(200, 200, 205), outline=(50, 50, 60), width=3)
        d.line([(X(x), Y(y)), (X(x), Y(y) - 15)], fill=INK, width=2)
        d.line([(X(x), Y(y)), (X(x) + 10, Y(y))], fill=INK, width=2)

    def bars(n):
        base = H - BAR - 8
        for k in range(n):
            x = 30 + k * 40 if n < 12 else 20 + k * (W - 40) / n
            h = 12 + (k * 13) % 50 if n < 12 else 30 + 40 * abs(math.sin(k * .7))
            d.rectangle([x, base - h, x + 12, base], fill=EMBER + (220,))
            p.light(int(x + 6), int(base - h / 2), 16, EMBER, .6)

    def tower(x, y):
        x0, y0 = X(x), Y(y)
        d.line([(x0 - 20, y0 + 50), (x0 - 10, y0), (x0 + 10, y0), (x0 + 20, y0 + 50)], fill=(200, 90, 80), width=3)
        d.rectangle([x0 - 22, y0 - 26, x0 + 22, y0], fill=(240, 120, 110))
        d.polygon([(x0 - 26, y0 - 26), (x0, y0 - 40), (x0 + 26, y0 - 26)], fill=(250, 230, 200))

    def shadowwings(x, y):
        c = (190, 160, 140)
        x0, y0 = X(x), Y(y)
        d.rectangle([0, 0, W, Y(.88)], fill=(245, 215, 185))
        for sgn in (-1, 1):
            d.polygon([(x0, y0), (x0 + sgn * 110, y0 - 80), (x0 + sgn * 90, y0 + 30)], fill=c)
        d.polygon([(x0 - 10, y0 + 80), (x0 + 10, y0 + 80), (x0 + 8, y0 - 20), (x0 - 8, y0 - 20)], fill=c)
        d.ellipse([x0 - 12, y0 - 46, x0 + 12, y0 - 20], fill=c)
        for _ in range(60):
            px, py = r.randint(x0 + 40, x0 + 200), r.randint(y0 - 90, y0 + 30)
            d.point((px, py), fill=c)

    def door(x, half=0):
        if half:
            d.rectangle([X(x) - 150, Y(.3), X(x) + 150, Y(.86)], fill=(30, 26, 24))
            d.rectangle([X(x) - 160, Y(.25), X(x) + 160, Y(.5)], fill=(170, 160, 150))
            for k in range(6):
                d.line([(X(x) - 160, Y(.25) + k * 15), (X(x) + 160, Y(.25) + k * 15)], fill=(130, 120, 112))
            d.rectangle([0, Y(.86), W, H], fill=(190, 175, 160))
        else:
            d.rectangle([X(x) - 60, Y(.2), X(x) + 60, Y(.84)], fill=(80, 70, 60))
            d.line([(X(x) - 60, Y(.84)), (X(x) + 60, Y(.84))], fill=(255, 220, 160), width=3)
            p.light(X(x), Y(.84), 50, (255, 200, 140), .6)

    def sheet(x, y, peek=0):
        x0, y0 = X(x), Y(y)
        d.polygon([(x0 - 100, y0), (x0 - 60, y0 - 70), (x0 + 40, y0 - 80), (x0 + 100, y0)], fill=(170, 165, 170))
        if peek:
            d.pieslice([x0 + 10, y0 - 82, x0 + 70, y0 - 40], 180, 360, fill=(160, 22, 34))
            d.rectangle([x0 + 32, y0 - 76, x0 + 46, y0 - 62], fill=(235, 220, 195))
            p.light(x0 + 40, y0 - 70, 16, GOLD, .7)

    def pipe():
        d.rounded_rectangle([X(.1), Y(.45), X(.85), Y(.6)], radius=20, fill=(170, 170, 180))
        d.ellipse([X(.8), Y(.43), X(.9), Y(.62)], fill=(30, 30, 34))

    def breath():
        for k in range(5):
            p.light(X(.9) + k * 10, Y(.5) - k * 4, 18 + k * 4, (200, 190, 180), .4)

    def wrench():
        d.line([(X(.15), Y(.75)), (X(.6), Y(.45))], fill=(190, 190, 200), width=14)
        d.ellipse([X(.57), Y(.38), X(.68), Y(.52)], outline=(190, 190, 200), width=8)
        d.ellipse([X(.63), Y(.43), X(.66), Y(.47)], fill=(120, 120, 130))

    def dawnlight():
        d.polygon([(X(.0), Y(.86)), (X(1), Y(.86)), (X(1), Y(.5)), (X(.6), Y(.86))], fill=(255, 210, 160, 50))
        p.light(X(.9), Y(.5), 140, (255, 190, 140), .6)

    def sheetfly():
        d.polygon([(X(.7), Y(.2)), (X(.95), Y(.3)), (X(.85), Y(.55)), (X(.65), Y(.4))], fill=(190, 185, 185, 200))

    def moth(x, y, s=1):
        x0, y0 = X(x), Y(y)
        for sgn in (-1, 1):
            d.polygon([(x0, y0), (x0 + sgn * 26 * s, y0 - 16 * s), (x0 + sgn * 20 * s, y0 + 12 * s)], fill=(110, 96, 80))
        d.line([(x0, y0 - 10 * s), (x0, y0 + 12 * s)], fill=(50, 40, 30), width=3)

    def sunedge(x, y):
        x0, y0 = X(x), Y(y)
        d.pieslice([x0 - 26, y0 - 22, x0 + 26, y0 + 30], 180, 360, fill=GOLD)
        p.light(x0, y0, 70, GOLD)
        d.rectangle([0, y0 + 4, W, y0 + 6], fill=(200, 180, 170))

    def face(x, y):
        x0, y0 = X(x), Y(y)
        d.ellipse([x0 - 70, y0 - 100, x0 + 70, y0 + 110], fill=(205, 150, 120))
        d.arc([x0 - 90, y0 - 130, x0 + 90, y0 + 40], 180, 360, fill=(60, 56, 54), width=26)
        for ex in (-28, 28):
            d.ellipse([x0 + ex - 10, y0 - 10, x0 + ex + 10, y0 + 4], fill=WHITE)
            d.ellipse([x0 + ex - 5, y0 - 8, x0 + ex + 5, y0 + 2], fill=(60, 36, 22))
        d.arc([x0 - 22, y0 + 40, x0 + 22, y0 + 62], 20, 160, fill=(120, 60, 50), width=3)
        for _ in range(120):
            sx, sy = r.randint(x0 - 50, x0 + 50), r.randint(y0 + 40, y0 + 100)
            d.point((sx, sy), fill=(110, 80, 70))
        p.light(x0 + 60, y0 - 40, 70, (255, 200, 150), .4)

    def speed(x, y):
        for k in range(6):
            d.line([(X(x) - 40 - k * 20, Y(y) - 30 + k * 6), (X(x) - 120 - k * 20, Y(y) - 30 + k * 6)], fill=(200, 220, 255, 120), width=2)

    # -------- v3.1 camera vocabulary (refs 10-21)
    def fisheye_front(kind, arm=0, who="him", face=0, pillion=0):
        # curved horizon
        d.arc([-W * .4, Y(.42), W * 1.4, Y(1.6)], 180, 360, fill=(0, 0, 0, 120), width=3)
        cx, cy = X(.5), Y(.5)
        c = INK if p.dark() else (40, 34, 36)
        # rider torso + arms to the bars
        d.polygon([(cx - 46, cy + 40), (cx + 46, cy + 40), (cx + 36, cy - 40), (cx - 36, cy - 40)], fill=c)
        hr = 34
        if who == "her":
            d.ellipse([cx - hr, cy - 40 - 2 * hr, cx + hr, cy - 40], fill=c)
            d.chord([cx - hr + 6, cy - 40 - 2 * hr + 18, cx + hr - 6, cy - 46], 180, 360, fill=GOLD)
            p.light(cx, cy - 40 - hr, 40, GOLD, .7)
        elif face:
            d.ellipse([cx - hr, cy - 40 - 2 * hr, cx + hr, cy - 40], fill=(60, 56, 54))
            d.ellipse([cx - hr + 8, cy - 40 - 2 * hr + 14, cx + hr - 8, cy - 44], fill=(205, 150, 120))
            for ex in (-10, 10):
                d.ellipse([cx + ex - 3, cy - 82, cx + ex + 3, cy - 77], fill=INK)
            d.arc([cx - 9, cy - 70, cx + 9, cy - 58], 20, 160, fill=(120, 60, 50), width=2)
        else:
            d.ellipse([cx - hr, cy - 40 - 2 * hr, cx + hr, cy - 40], fill=c)
            d.chord([cx - hr + 6, cy - 40 - 2 * hr + 18, cx + hr - 6, cy - 46], 180, 360, fill=(40, 80, 120))
            p.light(cx, cy - 40 - hr, 30, CYAN, .4)
        if pillion:  # her head on his shoulder, gold visor
            d.ellipse([cx + 22, cy - 92, cx + 78, cy - 36], fill=c)
            d.chord([cx + 28, cy - 80, cx + 72, cy - 44], 180, 360, fill=GOLD)
            p.light(cx + 50, cy - 62, 30, GOLD, .6)
        d.line([(cx - 36, cy - 20), (cx - 110, cy + 60)], fill=c, width=16)
        if arm:
            d.line([(cx + 36, cy - 20), (cx + 200, cy - 70)], fill=c, width=16)
            d.ellipse([cx + 192, cy - 84, cx + 222, cy - 56], fill=c)
        else:
            d.line([(cx + 36, cy - 20), (cx + 110, cy + 60)], fill=c, width=16)
        # huge tank in the foreground
        tank_col = {"sport": (150, 20, 30), "cruiser": (150, 20, 30), "bobber": (20, 18, 22)}[kind]
        d.ellipse([cx - 170, Y(.7), cx + 170, Y(1.2)], fill=tank_col)
        d.ellipse([cx - 22, Y(.74), cx + 22, Y(.8)], outline=(180, 180, 190), width=3)
        d.line([(cx - 150, cy + 64), (cx + 150, cy + 64)], fill=(30, 30, 36), width=8)

    def overshoulder(what):
        d.ellipse([X(.5), Y(.15), X(1.15), Y(1.05)], fill=(18, 16, 22))
        vb = [X(.55), Y(.32), X(.98), Y(.62)]
        d.rounded_rectangle(vb, radius=40, fill=(20, 60, 90))
        for k in range(10):
            bx = vb[0] + 14 + k * 24
            h = r.randint(10, 50)
            d.rectangle([bx, vb[3] - 10 - h, bx + 10, vb[3] - 10], fill=CYAN if k % 2 else MAG)
        p.light(X(.76), Y(.47), 80, MAG, .4)
        d.rectangle([X(.1), Y(.8), X(.35), Y(.9)], fill=(16, 16, 20))
        d.rectangle([X(.13), Y(.82), X(.32), Y(.88)], fill=(40, 120, 140))

    def povdash():
        d.polygon([(0, H), (X(.15), Y(.78)), (X(.85), Y(.78)), (W, H)], fill=(10, 10, 12))
        d.rectangle([X(.38), Y(.8), X(.6), Y(.93)], fill=(20, 40, 50), outline=(80, 90, 100))
        for k in range(6):
            d.rectangle([X(.4) + k * 18, Y(.86), X(.4) + k * 18 + 12, Y(.9)], fill=RED if k > 3 else CYAN)
        p.light(X(.49), Y(.86), 40, CYAN, .4)
        d.ellipse([X(.82), Y(.82), X(.98), Y(1.05)], fill=(120, 80, 64))

    def charm(x, y, state, s=1.0):
        """The key charm: a small half-sun over waves on a ring, hanging from a key."""
        x0, y0 = X(x), Y(y)
        d.rounded_rectangle([x0 - 10 * s, y0 - 90 * s, x0 + 10 * s, y0 - 40 * s], radius=int(4 * s), fill=(150, 150, 160))
        d.ellipse([x0 - 8 * s, y0 - 40 * s, x0 + 8 * s, y0 - 24 * s], outline=(190, 190, 200), width=max(1, int(2 * s)))
        R = 26 * s
        box = [x0 - R, y0 - R * 0.9, x0 + R, y0 + R * 1.1]
        if state < 3:
            d.pieslice(box, 180, 360, fill=GOLD)
            for k in range(3):
                d.line([(x0 - R + k * 6 * s, y0 + 6 * s + k * 7 * s), (x0 + R - k * 6 * s, y0 + 6 * s + k * 7 * s)], fill=GOLD, width=max(1, int(3 * s)))
            if state == 2:
                d.pieslice(box, 180, 260, fill=(40, 30, 26))
        else:
            d.pieslice(box, 200, 340, fill=(200, 160, 70))
        p.light(int(x0), int(y0 - R * 0.3), int(R * 1.3), GOLD, .5 if state < 3 else .25)

    def sunset(x, y):
        p.light(X(x), Y(y), 70, (255, 150, 60), .7)
        d.ellipse([X(x) - 34, Y(y) - 34, X(x) + 34, Y(y) + 34], fill=(255, 220, 150))

    def flare(x, y):
        p.light(X(x), Y(y), 90, (255, 240, 200))
        d.ellipse([X(x) - 26, Y(y) - 26, X(x) + 26, Y(y) + 26], fill=(255, 250, 230))
        d.line([(X(x) - 140, Y(y)), (X(x) + 140, Y(y))], fill=(255, 230, 190, 140), width=2)

    def eyes_ecu():
        d.rectangle([0, 0, W, H], fill=(14, 20, 40))
        d.rounded_rectangle([X(.12), Y(.34), X(.88), Y(.7)], radius=40, fill=(150, 100, 70))
        d.rectangle([X(.12), Y(.47), X(.88), Y(.55)], fill=(220, 160, 110))
        for ex in (.33, .67):
            d.ellipse([X(ex) - 34, Y(.5) - 12, X(ex) + 34, Y(.5) + 12], fill=WHITE)
            d.ellipse([X(ex) - 12, Y(.5) - 12, X(ex) + 12, Y(.5) + 12], fill=(70, 40, 24))
            d.arc([X(ex) - 40, Y(.5) - 4, X(ex) + 40, Y(.5) + 26], 200, 340, fill=(60, 30, 20), width=3)
            d.line([(X(ex) - 34, Y(.42)), (X(ex) + 30, Y(.4))], fill=(40, 26, 20), width=7)
        d.rounded_rectangle([X(.12), Y(.34), X(.88), Y(.7)], radius=40, outline=(10, 10, 16), width=10)

    def crowd():
        d.polygon([(X(.2), 0), (X(.6), 0), (X(.9), Y(.3)), (X(.4), Y(.35))], fill=(255, 120, 170, 70))
        for _ in range(18):
            x, y = r.randint(-20, W), r.randint(Y(.45), Y(.7))
            d.ellipse([x, y, x + 50, y + 60], fill=(10, 20, 50, 200))
            d.rectangle([x - 10, y + 50, x + 60, H], fill=(10, 20, 50, 200))
        d.ellipse([X(.46), Y(.36), X(.54), Y(.54)], fill=(10, 10, 20))
        d.rectangle([X(.44), Y(.52), X(.56), H], fill=(10, 10, 20))
        smear()

    def starflare(n):
        for _ in range(n):
            x, y = r.randint(40, W - 40), r.randint(BAR, Y(.5))
            d.line([(x - 30, y), (x + 30, y)], fill=WHITE, width=1)
            d.line([(x, y - 30), (x, y + 30)], fill=WHITE, width=1)
            p.light(x, y, 14, (200, 230, 255))

    ns = {k: v for k, v in locals().items() if callable(v)}
    ns.update(GOLD=GOLD, EMBER=EMBER, PINK=PINK, RED=RED, CYAN=CYAN, MAG=MAG, GREY=GREY, WHITE=WHITE)
    return ns


def draw_shot(s, idx):
    p = Panel(idx * 7 + 3)
    ns = build_ns(p)
    exec(s["sb"], {}, ns)
    p.finish()
    # film grain
    gr = Image.effect_noise((W, H), 18).convert("RGB")
    p.img = Image.blend(p.img, gr, .06)
    d = ImageDraw.Draw(p.img)
    if not s["v"]:
        d.rectangle([0, 0, W, BAR], fill=(0, 0, 0))
        d.rectangle([0, H - BAR, W, H], fill=(0, 0, 0))
    f = ImageFont.truetype(FONTB, 15)
    lab = s["id"] + (f" · {s['v']}" if s["v"] else "")
    d.rectangle([4, 4, 20 + d.textlength(lab, font=f), 28], fill=(0, 0, 0))
    d.rectangle([W - 86, 6, W - 4, 26], fill=(0, 0, 0))
    d.text((10, 8), lab, font=f, fill=GOLD if s["v"] else WHITE)
    fs = ImageFont.truetype(FONT, 12)
    d.text((W - 80, 10), f"{s['bars']:g} bar" + ("s" if s["bars"] != 1 else ""), font=fs, fill=(220, 220, 220))
    return p.img


def wrap(text, font, width, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    out = os.path.join(HERE, "panels")
    os.makedirs(out, exist_ok=True)
    panels = []
    for i, s in enumerate(D.S):
        img = draw_shot(s, i)
        img.save(os.path.join(out, f"{s['id']}.jpg"), quality=86)
        panels.append((s, img))

    # contact sheets: one overall, one per half
    TW, TH = 320, 180
    CAP = 64
    cols = 6
    acts = {k: t for k, t, *_ in D.ACTS}

    def sheet(subset, name, title):
        rows = math.ceil(len(subset) / cols)
        SW = cols * (TW + 12) + 12
        SH = 70 + rows * (TH + CAP + 12)
        sh = Image.new("RGB", (SW, SH), (18, 17, 22))
        dd = ImageDraw.Draw(sh)
        dd.text((14, 16), title, font=ImageFont.truetype(FONTB, 28), fill=GOLD)
        fcap = ImageFont.truetype(FONT, 11)
        fhd = ImageFont.truetype(FONTB, 11)
        for k, (s, img) in enumerate(subset):
            cx = 12 + (k % cols) * (TW + 12)
            cy = 70 + (k // cols) * (TH + CAP + 12)
            sh.paste(img.resize((TW, TH), Image.LANCZOS), (cx, cy))
            hd = f"{acts[s['act']]} · {s['cam']}"
            while dd.textlength(hd, font=fhd) > TW and len(hd) > 4:
                hd = hd[:-2].rstrip() + "…" if not hd.endswith("…") else hd[:-2] + "…"
            dd.text((cx, cy + TH + 3), hd, font=fhd, fill=(230, 200, 140) if s["v"] else (200, 200, 210))
            for j, ln in enumerate(wrap(s["action"], fcap, TW, dd)[:3]):
                dd.text((cx, cy + TH + 18 + j * 14), ln, font=fcap, fill=(170, 170, 180))
        sh.save(os.path.join(HERE, name), quality=88)

    tot = sum(s["bars"] for s in D.S)
    sheet(panels, "contact_sheet.jpg", f"LAST LIGHT · rough storyboard v3 · {len(panels)} shots · {tot:g} bars (gold label = vignette, full frame)")
    half = next(i for i, (s, _) in enumerate(panels) if s["act"] == "A7")
    sheet(panels[:half], "contact_sheet_part1.jpg", "LAST LIGHT · storyboard v3 · part 1 (acts 1–6)")
    sheet(panels[half:], "contact_sheet_part2.jpg", "LAST LIGHT · storyboard v3 · part 2 (acts 7–11)")
    print(f"{len(panels)} panels -> {out}; contact sheets written")


if __name__ == "__main__":
    main()
