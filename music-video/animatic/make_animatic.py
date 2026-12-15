"""LAST LIGHT — free animatic (shots 1-19: intro, verse 1, pre-chorus, chorus 1).

Draws simple shape-based frames from the design doc (colour script, shot list,
camera moves, timings), synthesises a 120 BPM guide beat, and muxes an MP4.

Usage: python3 make_animatic.py <work_dir> <out_dir>
Needs: Pillow, numpy, ffmpeg.
"""
import math, os, random, subprocess, sys, wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1280, 720, 24
BPM = 120
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

COL = dict(kai="#FF6A1A", noor="#7B3FE4", vex="#19C3B1", rin="#22D3FF", maya="#FFC23D")
HEIGHT = dict(kai=180, noor=172, vex=185, rin=165, maya=168)
INK = (13, 15, 24)
GLOW = 0.6
HUSH = (14, 14, 20)
CRACK = (232, 230, 240)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def scale(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- camera
class Cam:
    def __init__(self, cx=640, cy=360, z=1.0, sx=0.0, sy=0.0):
        self.cx, self.cy, self.z, self.sx, self.sy = cx, cy, z, sx, sy

    def p(self, x, y):
        return ((x - self.cx) * self.z + W / 2 + self.sx, (y - self.cy) * self.z + H / 2 + self.sy)

    def pts(self, seq):
        return [self.p(x, y) for x, y in seq]

    def l(self, v):
        return v * self.z

    def box(self, x0, y0, x1, y1):
        a, b = self.p(x0, y0), self.p(x1, y1)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]


_grad = {}


def gradient(top, bot):
    key = (top, bot)
    if key not in _grad:
        a, b = np.array(rgb(top), float), np.array(rgb(bot), float)
        t = np.linspace(0, 1, H)[:, None]
        col = (a * (1 - t) + b * t).astype(np.uint8)
        _grad[key] = Image.fromarray(np.repeat(col[:, None, :], W, axis=1), "RGB")
    return _grad[key].copy()


class Frame:
    def __init__(self, top, bot):
        self.img = gradient(top, bot)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
        self.g = ImageDraw.Draw(self.glow)

    def gl(self, cam, x, y, r, color, k=1.0):
        """Soft glow blob in world coords."""
        cx, cy = cam.p(x, y)
        rr = cam.l(r) * 0.22  # radius in half-res glow buffer
        c = scale(rgb(color) if isinstance(color, str) else color, k * GLOW)
        self.g.ellipse([cx / 2 - rr, cy / 2 - rr, cx / 2 + rr, cy / 2 + rr], fill=c)

    def glpoly(self, cam, pts, color, k=1.0):
        c = scale(rgb(color) if isinstance(color, str) else color, k * GLOW)
        self.g.polygon([(x / 2, y / 2) for x, y in cam.pts(pts)], fill=c)

    def finish(self, blur=10):
        g = self.glow.filter(ImageFilter.GaussianBlur(blur)).resize((W, H), Image.BILINEAR)
        self.img = ImageChops.add(self.img, g)
        return self.img


# ---------------------------------------------------------------- set pieces
def skyline(f, cam, t, seed, base_y, n=60, fires=True, far=False):
    rnd = random.Random(seed)
    x = -400
    col = (22, 32, 54) if far else (12, 18, 32)
    while x < 1700:
        w = rnd.randint(30, 90)
        h = rnd.randint(40, 220) * (0.6 if far else 1)
        f.d.polygon(cam.pts([(x, base_y), (x, base_y - h), (x + w, base_y - h), (x + w, base_y)]), fill=col)
        for _ in range(rnd.randint(0, 5)):
            wx, wy = x + rnd.randint(4, max(5, w - 6)), base_y - rnd.randint(8, int(max(10, h - 8)))
            if rnd.random() < 0.5:
                f.d.rectangle(cam.box(wx, wy, wx + 3, wy + 4), fill=(255, 190, 110, 150))
        if fires and rnd.random() < 0.18:
            fl = 0.75 + 0.25 * math.sin(t * 7 + x)
            f.gl(cam, x + w / 2, base_y - h * 0.6, 120 * fl, COL["kai"], 0.9)
            f.d.ellipse(cam.box(x + w / 2 - 6, base_y - h * 0.6 - 10, x + w / 2 + 6, base_y - h * 0.6 + 4),
                        fill=(255, 160, 60, 200))
        x += w + rnd.randint(-5, 10)


def smoke(f, cam, t, seed, y, n=8, col=(40, 48, 66), a=90):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(-200, 1500) + t * rnd.uniform(5, 25)) % 1700 - 200
        r = rnd.uniform(120, 260)
        f.d.ellipse(cam.box(x - r, y - r * 0.45 + rnd.uniform(-60, 60), x + r, y + r * 0.45), fill=col + (a,))


def embers(f, cam, t, seed, n=40, color="#FF8A3D", area=(0, 0, 1280, 720), speed=40):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x = rnd.uniform(x0, x1) + math.sin(t * rnd.uniform(1, 3) + rnd.random() * 6) * 12
        y = y1 - ((rnd.uniform(0, y1 - y0) + t * speed * rnd.uniform(0.6, 1.4)) % (y1 - y0))
        r = rnd.uniform(1.2, 3)
        f.d.ellipse(cam.box(x - r, y - r, x + r, y + r), fill=rgb(color) + (220,))


def street(f, cam, t, neon=1.0, vp=(640, 250), tower=True):
    vx, vy = vp
    f.d.polygon(cam.pts([(-300, 720), (1580, 720), (vx + 70, vy), (vx - 70, vy)]), fill=(20, 24, 36))
    for i in range(8):  # road lines
        a, b = i / 8, (i + 0.5) / 8
        def pt(s, side):
            return (lerp(640, vx, s) + side * lerp(10, 2, s), lerp(720, vy, s))
        f.d.polygon(cam.pts([pt(a, -1), pt(a, 1), pt(b, 1), pt(b, -1)]), fill=(60, 66, 84))
    rnd = random.Random(7)
    for side in (-1, 1):  # building blocks either side
        s = 0.0
        while s < 0.95:
            s2 = s + rnd.uniform(0.12, 0.22)
            xa, xb = lerp(640 + side * 980, vx + side * 70, s), lerp(640 + side * 980, vx + side * 70, min(s2, 1))
            ya, yb = lerp(720, vy, s), lerp(720, vy, min(s2, 1))
            ha, hb = lerp(620, 120, s), lerp(620, 120, min(s2, 1))
            col = (16 + int(10 * s), 20 + int(10 * s), 34 + int(12 * s))
            f.d.polygon(cam.pts([(xa, ya), (xb, yb), (xb, yb - hb), (xa, ya - ha)]), fill=col)
            for _ in range(3):
                q = rnd.random()
                wx, wy = lerp(xa, xb, q), lerp(ya - ha * 0.3, yb - hb * 0.3, q) - rnd.uniform(0, 0.5) * ha
                if rnd.random() < 0.4:
                    f.d.rectangle(cam.box(wx, wy, wx + 8 * (1 - s), wy + 10 * (1 - s)), fill=(255, 190, 120, 120))
            s = s2
    # broken neon sign, left side (fixed object in L1)
    flick = neon * (1.0 if (math.sin(t * 23) > -0.6 or neon < 1) else 0.25)
    if flick > 0.05:
        f.d.rectangle(cam.box(250, 300, 360, 340), outline=(255, 61, 127, int(230 * flick)), width=max(1, int(cam.l(4))))
        f.d.line(cam.pts([(265, 320), (300, 312), (330, 328)]), fill=(255, 61, 127, int(230 * flick)), width=max(1, int(cam.l(3))))
        f.gl(cam, 305, 320, 150, "#FF3D7F", 0.7 * flick)
    if tower:  # fallen water tower at the top of the street
        f.d.ellipse(cam.box(vx - 55, vy - 70, vx + 35, vy - 15), fill=(28, 30, 44))
        f.d.line(cam.pts([(vx - 50, vy - 20), (vx - 70, vy + 5)]), fill=(28, 30, 44), width=max(1, int(cam.l(5))))
        f.d.line(cam.pts([(vx + 20, vy - 20), (vx + 50, vy + 5)]), fill=(28, 30, 44), width=max(1, int(cam.l(5))))


def person(f, cam, x, y, h, who, facing="back", arm=0.0, crouch=0.0, rim=1.0, lit=None):
    """Original-character silhouette. y = feet, h = height in px."""
    c = rgb(COL[who])
    hh = h * (1 - 0.35 * crouch)
    head_r = h * 0.075
    sh_y = y - hh * 0.80
    hip_y = y - hh * 0.47
    sw = h * (0.13 if who != "vex" else 0.115)
    hw = h * 0.09
    body = INK if lit is None else lit
    ow = max(1, int(cam.l(2.2)))
    rc = scale(c, rim) + (255,)
    # legs
    leg_w = h * (0.05 if who != "vex" else 0.075)
    for s in (-1, 1):
        f.d.polygon(cam.pts([(x + s * hw * 0.2 - leg_w, hip_y), (x + s * hw * 0.2 + leg_w, hip_y),
                             (x + s * hw * 0.9 + leg_w * 0.6, y), (x + s * hw * 0.9 - leg_w * 0.6, y)]),
                    fill=body, outline=rc if s == 1 else None, width=ow)
    # cape / coat tails
    if who in ("noor", "maya"):
        tail = hip_y + h * (0.12 if who == "noor" else 0.22)
        f.d.polygon(cam.pts([(x - sw * 1.05, sh_y), (x + sw * 1.05, sh_y), (x + sw * 1.25, tail), (x - sw * 1.25, tail)]),
                    fill=body, outline=rc, width=ow)
    # torso
    f.d.polygon(cam.pts([(x - sw, sh_y), (x + sw, sh_y), (x + hw, hip_y), (x - hw, hip_y)]), fill=body, outline=rc, width=ow)
    if who == "maya":  # gold seams
        f.d.line(cam.pts([(x, sh_y), (x, hip_y + h * 0.2)]), fill=scale(c, rim) + (200,), width=ow)
    # arms
    for s in (-1, 1):
        ang = (arm if s == 1 else arm * 0.3)
        ex, ey = x + s * sw * 1.05, sh_y + h * 0.02
        hx = ex + s * h * 0.08 + math.sin(ang * math.pi / 2) * s * h * 0.12
        hy = ey + h * 0.28 * math.cos(ang * math.pi / 1.6)
        f.d.line(cam.pts([(ex, ey), (hx, hy)]), fill=body, width=max(2, int(cam.l(h * 0.05))))
        if who == "kai" and s == 1:  # gauntlet always right hand
            f.d.ellipse(cam.box(hx - h * 0.04, hy - h * 0.04, hx + h * 0.04, hy + h * 0.04), fill=c + (255,))
            f.gl(cam, hx, hy, h * 0.4, COL["kai"], 0.9 * rim)
        if who == "maya":
            f.gl(cam, hx, hy, h * 0.25, COL["maya"], 0.6 * rim)
    # head
    hy0 = sh_y - head_r * 2.3
    f.d.ellipse(cam.box(x - head_r, hy0, x + head_r, hy0 + head_r * 2.2), fill=body, outline=rc, width=ow)
    if who == "noor":  # angular hood
        f.d.polygon(cam.pts([(x - head_r * 1.4, hy0 + head_r * 2.3), (x, hy0 - head_r * 1.2), (x + head_r * 1.4, hy0 + head_r * 2.3)]),
                    fill=body, outline=rc, width=ow)
    if who == "vex":  # goggles on head
        f.d.line(cam.pts([(x - head_r, hy0 + head_r * 0.5), (x + head_r, hy0 + head_r * 0.5)]), fill=c + (255,), width=max(1, int(cam.l(4))))
    if who == "maya":  # braid over LEFT shoulder (screen-left when facing camera, screen-right from behind)
        s = 1 if facing == "back" else -1
        f.d.line(cam.pts([(x + s * head_r * 0.7, hy0 + head_r * 1.6), (x + s * sw * 0.9, sh_y + h * 0.18)]),
                 fill=scale(c, 0.8 * rim) + (255,), width=max(2, int(cam.l(h * 0.025))))
    if who == "kai":  # torn scarf trails
        return (x, sh_y)  # caller draws scarf (needs time)
    return None


def scarf(f, cam, t, x, y, h, wind=1.0):
    c = rgb(COL["kai"]) + (255,)
    pts = [(x - h * 0.06, y), (x + h * 0.06, y)]
    tail = []
    for i in range(1, 7):
        sx = x + i * h * 0.09 * wind
        sy = y + math.sin(t * 6 + i * 0.9) * h * 0.03 * i * 0.5 + i * h * 0.01
        tail.append((sx, sy - h * 0.02))
    poly = [pts[0]] + tail + [(p[0], p[1] + h * 0.035) for p in reversed(tail)] + [pts[1]]
    f.d.polygon(cam.pts(poly), fill=c)


def drone(f, cam, t, x, y, r=14, spin=1.0):
    bob = math.sin(t * 4) * r * 0.4
    f.d.ellipse(cam.box(x - r, y - r + bob, x + r, y + r + bob), fill=INK, outline=rgb(COL["rin"]) + (255,), width=max(1, int(cam.l(2))))
    a = t * 20 * spin
    for k in range(2):
        ang = a + k * math.pi
        f.d.line(cam.pts([(x, y + bob - r), (x + math.cos(ang) * r * 1.6, y + bob - r + math.sin(ang) * r * 0.3)]),
                 fill=rgb(COL["rin"]) + (255,), width=max(1, int(cam.l(2))))
    f.gl(cam, x, y + bob, r * 4, COL["rin"], 0.7)


def hush_figure(f, cam, x, y, h, t, seed, alpha=255):
    rnd = random.Random(seed)
    wob = math.sin(t * 3 + seed) * h * 0.02
    body = [(x - h * 0.13 + wob, y - h * 0.8), (x + h * 0.13 + wob, y - h * 0.8), (x + h * 0.2, y), (x - h * 0.2, y)]
    f.d.polygon(cam.pts(body), fill=HUSH + (alpha,))
    hr = h * 0.08
    f.d.ellipse(cam.box(x - hr + wob, y - h * 0.97, x + hr + wob, y - h * 0.8), fill=HUSH + (alpha,))
    cx = x + wob
    pts = [(cx + rnd.uniform(-0.5, 0.5) * hr, y - h * 0.95 + i * h * 0.04) for i in range(4)]
    f.d.line(cam.pts(pts), fill=CRACK + (int(alpha * 0.9),), width=max(1, int(cam.l(1.6))))


def hush_tide(f, cam, t, top_y, seed=3, n=40, x0=-200, x1=1480, base=760, scale_h=(60, 140)):
    pts = [(x0, base)]
    for i in range(41):
        xx = lerp(x0, x1, i / 40)
        pts.append((xx, top_y + math.sin(xx * 0.02 + t * 2) * 18 + math.sin(xx * 0.05 - t * 3) * 8))
    pts.append((x1, base))
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(x0, x1)
        y = top_y + rnd.uniform(10, 60)
        hush_figure(f, cam, x, y, rnd.uniform(*scale_h), t, seed * 100 + i)
    f.d.polygon(cam.pts(pts), fill=HUSH + (255,))
    for i in range(14):  # crack glints inside the mass
        x = rnd.uniform(x0, x1)
        y = top_y + rnd.uniform(30, 160)
        f.d.line(cam.pts([(x, y), (x + 6, y + 9), (x + 2, y + 18)]), fill=CRACK + (160,), width=1)


# ---------------------------------------------------------------- shots
def s1(lt, d):
    f = Frame("#0B1426", "#1C2A44")
    z = lerp(1.0, 1.18, ease(lt / d))
    cam = Cam(700, 420, z)
    skyline(f, cam, lt, 11, 300, far=True, fires=False)
    smoke(f, cam, lt, 2, 330, col=(30, 40, 60), a=110)
    skyline(f, cam, lt, 12, 470, fires=True)
    skyline(f, cam, lt, 13, 640, fires=True)
    # the one lit street (L1) climbing to the hill
    f.d.line(cam.pts([(560, 720), (680, 520), (760, 380)]), fill=(255, 150, 70, 220), width=max(2, int(cam.l(5))))
    f.glpoly(cam, [(540, 720), (580, 720), (770, 380), (750, 380)], "#FF6A1A", 0.6)
    smoke(f, cam, lt, 5, 600, col=(24, 32, 50), a=120)
    embers(f, cam, lt, 4, 50)
    return f, 0


def s2(lt, d):
    f = Frame("#0B1426", "#22304C")
    cam = Cam()
    skyline(f, cam, lt, 21, 260, far=True, fires=True)
    street(f, cam, lt)
    smoke(f, cam, lt, 3, 280, col=(36, 44, 64), a=80)
    embers(f, cam, lt, 5, 60)
    return f, 0


def s3(lt, d):
    f = Frame("#0B1426", "#22304C")
    cy = lerp(520, 360, ease(lt / d))
    cam = Cam(640, cy, 1.0)
    skyline(f, cam, lt, 21, 260, far=True)
    street(f, cam, lt)
    embers(f, cam, lt, 6, 40)
    cam2 = Cam(640, cy, 1.0)
    p = person(f, cam2, 640, 980, 720, "kai", rim=0.8)
    scarf(f, cam2, lt, p[0], p[1] + 10, 720, wind=1.1)
    return f, 0


def s4(lt, d):
    f = Frame("#0B1426", "#1A1420")
    cam = Cam()
    k = ease(lt / d)
    f.gl(cam, 640, 380, 700 * k + 100, COL["kai"], 0.2 + 0.5 * k)
    # big fist with gauntlet plates
    f.d.rounded_rectangle([430, 230, 850, 560], radius=60, fill=INK, outline=rgb(COL["kai"]) + (255,), width=4)
    for i in range(4):
        y = 270 + i * 70
        f.d.line([(450, y), (830, y)], fill=rgb(COL["kai"]) + (int(80 + 175 * k),), width=6)
        f.glpoly(cam, [(450, y - 4), (830, y - 4), (830, y + 4), (450, y + 4)], "#FF8A3D", k)
    embers(f, cam, lt, 8, 30, area=(380, 150, 900, 600), speed=80)
    return f, 0


def s5(lt, d):
    f = Frame("#0B1426", "#22304C")
    whip = max(0.0, 1 - lt / 0.35)
    cam = Cam(640 + whip * 500, 360)
    street(f, cam, lt)
    # doorway on the right, Noor steps out
    f.d.rectangle(cam.box(760, 300, 900, 640), fill=(5, 5, 10))
    nx = lerp(830, 700, ease((lt - 0.3) / 2.0))
    person(f, cam, nx, 640, 330, "noor", facing="front", rim=ease((lt - 0.3) / 1.5))
    for i in range(3):  # violet shadow wisps
        f.gl(cam, nx + 40 + i * 20, 520 - i * 40, 70, COL["noor"], 0.5 * ease(lt / 2))
    img = f
    return img, whip


def s6(lt, d):
    f = Frame("#101A30", "#1C2A44")
    cam = Cam(640, lerp(300, 380, ease(lt / d)), 1.0)
    skyline(f, cam, lt, 31, 420, fires=True)
    f.d.rectangle(cam.box(-200, 640, 1480, 900), fill=(26, 30, 44))  # rooftop
    f.d.rectangle(cam.box(980, 520, 1080, 640), fill=(30, 34, 50))  # water tank
    land = ease(lt / 1.6)
    y = lerp(-100, 640, land)
    person(f, cam, 640, y, 300, "vex", facing="front", crouch=0.4 if lt > 1.6 else 0.0, arm=0.8)
    sw = ease((lt - 1.4) / 1.5)
    for i in range(5):  # wind swirl
        r = 80 + i * 40 * sw + 40
        a0 = lt * 200 + i * 60
        f.d.arc(cam.box(640 - r, 640 - r * 0.35, 640 + r, 640 + r * 0.35), a0, a0 + 120,
                fill=rgb(COL["vex"]) + (int(220 * sw),), width=3)
    f.gl(cam, 640, 620, 400 * sw, COL["vex"], 0.5 * sw)
    return f, 0


def s7(lt, d):
    f = Frame("#0B1426", "#1E2A46")
    off = lt * 60  # orbit parallax
    cam_bg = Cam(640 + off, 360)
    skyline(f, cam_bg, lt, 41, 420, fires=True)
    cam = Cam(640 - off * 0.3, 360, 1.0)
    person(f, cam, 600, 900, 820, "rin", facing="front", arm=0.6)
    f.d.rounded_rectangle(cam.box(690, 560, 760, 600), radius=8, fill=rgb(COL["rin"]) + (200,))  # wrist console
    f.gl(cam, 725, 580, 120, COL["rin"], 0.8)
    spin = ease(lt / 2)
    drone(f, cam, lt, lerp(760, 860, spin), lerp(600, 300, spin), r=40, spin=0.3 + spin)
    return f, 0


def s8(lt, d):
    f = Frame("#0B1426", "#22304C")
    cam = Cam(640, 420, lerp(1.0, 1.2, ease(lt / d)))
    street(f, cam, lt, tower=False)
    person(f, cam, 520, 660, 300, "rin", facing="front", crouch=0.5, rim=0.6)
    drone(f, cam, lt, 440, 460, r=14, spin=0.4)
    person(f, cam, 700, 660, 300, "maya", facing="front", crouch=0.55, arm=0.7)
    k = ease((lt - 1.2) / 2.5)
    f.gl(cam, 600, 560, 140 * k + 10, COL["maya"], k)  # first tiny gold glow (motif start)
    f.d.ellipse(cam.box(592, 552, 608, 568), fill=rgb(COL["maya"]) + (int(255 * k),))
    return f, 0


def team_line(f, cam, lt, rim=1.0, y=600, scale_px=1.7):
    order = ["vex", "noor", "kai", "maya", "rin"]
    xs = [380, 510, 640, 770, 890]
    for who, x in zip(order, xs):
        h = HEIGHT[who] * scale_px
        p = person(f, cam, x, y, h, who, facing="back", rim=rim)
        if p:
            scarf(f, cam, lt, p[0], p[1] + 5, h)
        if who == "rin":
            drone(f, cam, lt, x + 50, y - h * 0.95, r=10)


def s9(lt, d):
    f = Frame("#0B1426", "#1C2A44")
    cam = Cam()
    skyline(f, cam, lt, 51, 470, far=True, fires=True)
    smoke(f, cam, lt, 9, 480, col=(26, 34, 54), a=120)
    f.d.polygon(cam.pts([(-200, 720), (1480, 720), (900, 470), (380, 470)]), fill=(20, 24, 36))
    team_line(f, cam, lt)
    embers(f, cam, lt, 10, 50)
    return f, 0


def s10(lt, d):
    f = Frame("#0B1426", "#1C2A44")
    cam = Cam(640, 360, lerp(1.0, 1.15, ease(lt / d)))
    street(f, cam, lt, vp=(640, 200))
    smoke(f, cam, lt, 12, 620, col=(30, 36, 52), a=150)
    top = lerp(760, 480, ease(lt / d))
    hush_tide(f, cam, lt, top, seed=4, n=30)
    return f, 0


def s11(lt, d):
    f = Frame("#2A0F2E", "#4B1D3F")
    d_ = f.d
    d_.rectangle([0, 230, W, 490], fill=(30, 18, 30))
    for ex in (420, 860):
        d_.ellipse([ex - 150, 300, ex + 150, 420], fill=(225, 210, 205))
        d_.ellipse([ex - 50, 310, ex + 50, 410], fill=(70, 34, 20))
        d_.ellipse([ex - 22, 338, ex + 22, 382], fill=(5, 5, 8))
        # reflection of the advancing Hush
        k = ease(lt / d)
        d_.rectangle([ex - 45, 395 - 50 * k, ex + 45, 410], fill=HUSH + (230,))
        d_.line([(ex - 10, 380), (ex - 4, 392), (ex - 8, 402)], fill=CRACK + (200,), width=1)
    d_.rectangle([0, 270, W, 305], fill=INK)  # brow shadow
    return f, 0


def s12(lt, d):
    f = Frame("#2A0F2E", "#4B1D3F")
    cam = Cam()
    f.d.polygon([(200, 720), (520, 430), (640, 420), (700, 480), (420, 720)], fill=INK, outline=rgb(COL["noor"]) + (255,), width=3)
    k = ease(lt / d)
    tip = (lerp(660, 1150, k), lerp(430, 120, k))
    f.d.polygon([(640, 430), (680, 450), tip], fill=rgb(COL["noor"]) + (230,))
    f.glpoly(cam, [(640, 430), (680, 450), tip], "#9B6BFF", 1.0)
    return f, 0


def s13(lt, d):
    f = Frame("#2A0F2E", "#4B1D3F")
    rnd = random.Random(int(lt * 24))
    cam = Cam(640, 360, 1.05, rnd.uniform(-10, 10), rnd.uniform(-8, 8))
    beat = (lt * BPM / 60) % 1
    neon = 1.0 if lt < 2.2 else 0.0
    street(f, cam, lt, neon=neon)
    if 2.2 <= lt < 2.8:  # neon sparks out
        for i in range(25):
            a = rnd.uniform(0, math.tau)
            r = (lt - 2.2) * 400 * rnd.uniform(0.4, 1)
            x, y = 305 + math.cos(a) * r, 320 + math.sin(a) * r + (lt - 2.2) * 200
            f.d.ellipse(cam.box(x - 3, y - 3, x + 3, y + 3), fill=(255, 200, 220, 255))
    hush_tide(f, cam, lt, lerp(620, 300, ease(lt / d)), seed=6, n=40)
    img = f
    return img, ("dutch", 8, 0.75 + 0.25 * (1 - beat))


def s14(lt, d):
    # speed-ramp: normal -> slow motion around the impact -> normal
    if lt < 1.0:
        tt = lt
    elif lt < 3.0:
        tt = 1.0 + (lt - 1.0) * 0.35
    else:
        tt = 1.7 + (lt - 3.0) * 1.3
    f = Frame("#1C1020", "#3A1A1A")
    cam = Cam(640, lerp(420, 330, ease(lt / d)), lerp(1.1, 0.95, ease(lt / d)))
    street(f, cam, lt, vp=(640, 220), tower=False)
    hush_tide(f, cam, lt, lerp(520, 600, ease((tt - 1.0) / 2)), seed=8, n=30)
    punch = ease(tt / 1.0)
    p = person(f, cam, 640, 520, 260, "kai", facing="back", crouch=0.5 * punch, arm=-0.6 * punch)
    scarf(f, cam, lt, p[0], p[1] + 5, 260, wind=1.4)
    if tt > 1.0:  # fire wave rolls downhill
        k = ease((tt - 1.0) / 1.6)
        r = lerp(40, 900, k)
        pts = []
        for i in range(31):
            a = math.pi * i / 30
            wob = 1 + 0.12 * math.sin(i * 1.7 + lt * 9)
            pts.append((640 + math.cos(a) * r * 1.4 * wob, 520 + math.sin(a) * r * 0.5 * wob))
        f.d.polygon(cam.pts(pts), fill=rgb(COL["kai"]) + (int(200 * (1 - k * 0.5)),))
        f.glpoly(cam, pts, "#FF8A3D", 1.0 - k * 0.4)
        f.gl(cam, 640, 520, 300 * (1 - k), "#FFE0A0", 1.0)
    embers(f, cam, lt, 14, 80, speed=120)
    return f, 0


def s15(lt, d):
    f = Frame("#1C1028", "#2E1A3E")
    cam_bg = Cam(640 + lt * 120, 360)
    street(f, cam_bg, lt, tower=False)
    cam = Cam()
    xs = [380, 640, 900]
    for i, x in enumerate(xs):
        hush_figure(f, cam, x, 640, 300, lt, 70 + i)
    pos = min(2, int(lt / 1.2))
    for j in range(pos + 1):  # violet afterimages left behind
        a = 255 if j == pos else 90
        x = xs[j] + 90
        if j == pos:
            person(f, cam, x, 640, 300, "noor", facing="front", arm=1.0)
        else:
            f.d.polygon(cam.pts([(x - 40, 360), (x + 40, 360), (x + 50, 640), (x - 50, 640)]), fill=rgb(COL["noor"]) + (a,))
        f.gl(cam, x, 500, 220, COL["noor"], 0.8 if j == pos else 0.35)
    return f, 0


def s16(lt, d):
    f = Frame("#0E1A26", "#123038")
    ang = lt * 0.3
    cam = Cam(640 + math.sin(ang) * 60, 380, 1.0)
    f.d.polygon(cam.pts([(-200, 720), (1480, 720), (1280, 420), (0, 420)]), fill=(20, 28, 36))
    k = ease(lt / 1.5)
    for i in range(14):  # teal tornado
        y = 640 - i * 30
        r = 40 + i * 14 * k
        a0 = lt * 500 + i * 35
        f.d.arc(cam.box(640 - r, y - r * 0.25, 640 + r, y + r * 0.25), a0, a0 + 200, fill=rgb(COL["vex"]) + (230,), width=4)
    f.gl(cam, 640, 450, 500 * k, COL["vex"], 0.6)
    for i in range(5):  # Hush lifted off their feet
        a = lt * 3 + i * 1.25
        rr = 150 + i * 25
        x = 640 + math.cos(a) * rr
        y = 600 - lift(lt, i) * 280
        hush_figure(f, cam, x, y, 110, lt, 80 + i)
    person(f, cam, 640, 660, 300, "vex", facing="front", arm=1.0)
    return f, 0


def lift(lt, i):
    return ease((lt - 0.6 - i * 0.2) / 1.5)


def s17(lt, d):
    f = Frame("#0B1426", "#16304A")
    cam = Cam(640, 400, 1.0)
    street(f, cam, lt, tower=False)
    for i in range(4):
        hush_figure(f, cam, 860 + i * 80, 620, 230, lt, 90 + i)
    k = ease((lt - 0.8) / 1.2)
    if lt > 0.8:  # cyan net
        x0, y0 = 760, 380
        span = 420 * k
        for i in range(7):
            yy = y0 + (i - 3) * 40 * k
            f.d.line(cam.pts([(x0, y0), (x0 + span, yy)]), fill=rgb(COL["rin"]) + (230,), width=2)
        for j in range(1, 5):
            xx = x0 + span * j / 4
            f.d.line(cam.pts([(xx, y0 - 120 * k * j / 4), (xx, y0 + 120 * k * j / 4)]), fill=rgb(COL["rin"]) + (200,), width=2)
        f.gl(cam, x0 + span * 0.6, y0, 300 * k, COL["rin"], 0.6)
    person(f, cam, 420, 900, 650, "rin", facing="front", arm=0.9)
    drone(f, cam, lt, 720, 380, r=34, spin=1.5)
    return f, 0


def s18(lt, d):
    f = Frame("#1A1420", "#2A2030")
    cam = Cam(640, 420, lerp(1.0, 1.25, ease(lt / d)))
    street(f, cam, lt, tower=False)
    person(f, cam, 760, 660, 310, "vex", facing="front", crouch=0.3, rim=0.6)
    hit = ease((lt - 1.0) / 0.6)
    hush_figure(f, cam, lerp(1050, 700, hit), 660, 330, lt, 99)
    person(f, cam, 560, 660, 300, "maya", facing="front", arm=1.0)
    k = ease((lt - 0.5) / 0.8)
    f.d.arc(cam.box(560, 380, 760, 700), -70, 70, fill=rgb(COL["maya"]) + (int(255 * k),), width=max(2, int(cam.l(10))))
    f.gl(cam, 700, 540, 380 * k, COL["maya"], 0.9 * k + 0.4 * (1 if 1.5 < lt < 1.8 else 0))
    return f, 0


def s19(lt, d):
    f = Frame("#0B1426", "#2A1F3A")
    cam = Cam(640, 380, lerp(1.35, 0.9, ease(lt / d)))
    skyline(f, cam, lt, 61, 300, far=True, fires=True)
    street(f, cam, lt, vp=(640, 260))
    hush_tide(f, cam, lt, lerp(560, 700, ease(lt / d)), seed=12, n=25)
    order = ["vex", "noor", "kai", "maya", "rin"]
    for i, who in enumerate(order):
        x = 460 + i * 90
        y = 470 + (i % 2) * 30
        f.gl(cam, x, y - 60, 300, COL[who], 0.9)
        p = person(f, cam, x, y, 120, who, facing="back")
        if p:
            scarf(f, cam, lt, p[0], p[1] + 3, 120)
    embers(f, cam, lt, 19, 70, speed=90)
    return f, 0


SHOTS = [
    # (no, section, dur, size, angle, move, description, fn)
    (1, "INTRO", 5, "EWS", "High", "Slow push in", "The burning city at night; one lit street (L1).", s1),
    (2, "INTRO", 4, "WS", "Eye-level", "Static", "L1 anchor: empty street, broken neon flickers.", s2),
    (3, "INTRO", 6, "MS", "Low", "Tilt up", "Kai's back, scarf lifting in hot wind.", s3),
    (4, "VERSE 1", 4, "CU", "Low", "Static", "Kai clenches gauntlet; orange glow seeps out.", s4),
    (5, "VERSE 1", 4, "MS", "Eye-level", "Whip-pan in", "Noor steps out of a shadowed doorway.", s5),
    (6, "VERSE 1", 4, "WS", "Low", "Track up", "Vex drops from a rooftop, lands in a wind swirl.", s6),
    (7, "VERSE 1", 4, "MCU", "Eye-level", "Orbit", "Rin taps her console; drone Ember spins up.", s7),
    (8, "VERSE 1", 5, "MS", "Eye-level", "Dolly in", "Maya heals Rin's arm: first tiny gold glow.", s8),
    (9, "VERSE 1", 5, "WS", "Low", "Static", "Team line-up, backs to camera, facing downhill.", s9),
    (10, "VERSE 1", 4, "EWS", "Eye-level", "Slow push", "The Hush rises from the smoke below.", s10),
    (11, "PRE-CHORUS", 2.5, "ECU", "Eye-level", "Static", "Kai's eyes reflect the advancing Hush.", s11),
    (12, "PRE-CHORUS", 2.5, "ECU", "Eye-level", "Static", "Noor's hand forms a shadow blade.", s12),
    (13, "PRE-CHORUS", 5, "MS", "Dutch", "Handheld", "The Hush crashes in; the neon sign sparks out.", s13),
    (14, "CHORUS 1", 5, "WS", "Low", "Crane up", "Kai punches the ground: fire wave rolls downhill.", s14),
    (15, "CHORUS 1", 4, "MS", "Eye-level", "Track", "Noor blinks between three Hush figures.", s15),
    (16, "CHORUS 1", 4, "WS", "High", "Orbit", "Vex's teal tornado lifts the Hush off their feet.", s16),
    (17, "CHORUS 1", 4, "MCU", "Low", "Static", "Rin's drone fires a cyan net.", s17),
    (18, "CHORUS 1", 4, "MS", "Eye-level", "Dolly in", "Maya's gold shield catches a blow meant for Vex.", s18),
    (19, "CHORUS 1", 9, "EWS", "High", "Pull back", "Five colours burn in one dark street.", s19),
]
MUST = {14}

TIMELINE = []
_t = 0.0
for s in SHOTS:
    TIMELINE.append((_t, s))
    _t += s[2]
TOTAL = _t

_fonts = {}


def font(sz, bold=False):
    k = (sz, bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, sz)
    return _fonts[k]


def overlay(img, t, start, shot):
    no, sec, dur, size, angle, move, desc, _ = shot
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, H - 74, W, H], fill=(0, 0, 0, 170))
    tag = f"SHOT {no:02d}  ·  {size}  ·  {angle}  ·  {move}  ·  {dur:g}s" + ("   ★ MUST-GET" if no in MUST else "")
    d.text((24, H - 66), tag, font=font(20, True), fill=(255, 255, 255))
    d.text((24, H - 38), desc, font=font(18), fill=(210, 214, 225))
    d.rectangle([0, 0, W, 36], fill=(0, 0, 0, 120))
    tc = f"{int(t // 60)}:{t % 60:05.2f}"
    d.text((20, 8), f"{sec}", font=font(16, True), fill=(255, 210, 120))
    d.text((W / 2 - 40, 8), tc, font=font(16), fill=(255, 255, 255))
    d.text((W - 300, 8), "LAST LIGHT — ANIMATIC v1", font=font(16), fill=(200, 200, 210))
    # progress bar
    d.rectangle([0, H - 4, W * (t / TOTAL), H], fill=(255, 194, 61, 255))
    return img


def render(i):
    work = sys.argv[1]
    t = i / FPS
    for start, shot in reversed(TIMELINE):
        if t >= start:
            break
    lt = t - start
    f, fx = shot[7](lt, shot[2])
    img = f.finish()
    if isinstance(fx, (int, float)) and fx > 0:  # whip-pan motion blur
        img = img.filter(ImageFilter.BoxBlur(int(2 + fx * 30)))
    elif isinstance(fx, tuple) and fx[0] == "dutch":
        img = img.rotate(fx[1], resample=Image.BICUBIC).resize((int(W * 1.15), int(H * 1.15)))
        ox, oy = (img.width - W) // 2, (img.height - H) // 2
        img = img.crop((ox, oy, ox + W, oy + H))
        img = Image.eval(img, lambda v, k=fx[2]: int(v * k))
    if lt < 0.12:  # tiny dip on every cut
        img = Image.blend(Image.new("RGB", (W, H)), img, 0.55 + lt * 3.75)
    img = overlay(img, t, start, shot)
    img.save(os.path.join(work, f"f{i:05d}.jpg"), quality=90)
    return i


# ---------------------------------------------------------------- guide beat
def beat_track(path):
    sr = 44100
    n = int(TOTAL * sr)
    out = np.zeros(n)
    tt = np.arange(n) / sr
    beat = 60 / BPM

    def add(at, sig):
        a = int(at * sr)
        b = min(n, a + len(sig))
        if a < n:
            out[a:b] += sig[: b - a]

    def kick(v=1.0):
        t = np.arange(int(0.35 * sr)) / sr
        f = 50 + 90 * np.exp(-t * 30)
        return v * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 9)

    def snare(v=0.5):
        t = np.arange(int(0.2 * sr)) / sr
        return v * (np.random.uniform(-1, 1, len(t)) * np.exp(-t * 22) + 0.3 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30))

    def hat(v=0.15):
        t = np.arange(int(0.05 * sr)) / sr
        return v * np.random.uniform(-1, 1, len(t)) * np.exp(-t * 80)

    np.random.seed(1)
    # drone pad across everything, swelling into the chorus
    pad_env = np.clip(tt / 6, 0, 1) * np.where(tt < 55, 0.12, 0.2)
    root = np.where(tt < 45, 55.0, np.where(tt < 55, 58.27, 55.0))
    phase = 2 * np.pi * np.cumsum(root) / sr
    out += pad_env * (np.sin(phase) + 0.5 * np.sin(2 * phase * 1.003) + 0.3 * np.sin(3 * phase * 0.998))
    nb = int(TOTAL / beat)
    for b in range(nb):
        t0 = b * beat
        if t0 < 15:  # intro: heartbeat every bar
            if b % 4 == 0:
                add(t0, kick(0.6)); add(t0 + 0.22, kick(0.35))
        elif t0 < 45:  # verse: four on the floor + offbeat hats
            add(t0, kick(0.8)); add(t0 + beat / 2, hat())
        elif t0 < 55:  # pre-chorus: snare build
            add(t0, kick(0.7))
            sub = 2 if t0 < 50 else 4
            for s in range(sub):
                add(t0 + s * beat / sub, snare(0.25 + 0.35 * (t0 - 45) / 10))
        else:  # chorus
            add(t0, kick(1.0))
            if b % 2 == 1:
                add(t0, snare(0.6))
            add(t0 + beat / 2, hat(0.2))
    # riser into chorus + crash on the downbeat
    m = (tt >= 50) & (tt < 55)
    out[m] += 0.25 * ((tt[m] - 50) / 5) ** 2 * np.random.uniform(-1, 1, m.sum())
    c = int(55 * sr)
    ct = np.arange(int(2.5 * sr)) / sr
    out[c:c + len(ct)] += 0.4 * np.random.uniform(-1, 1, len(ct)) * np.exp(-ct * 2)
    # fade out
    out *= np.clip((TOTAL - tt) / 2, 0, 1)
    out = out / max(1e-9, np.abs(out).max()) * 0.85
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def contact_sheet(work, out):
    cols, tw, th = 5, 320, 180
    rows = math.ceil(len(TIMELINE) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (10, 10, 14))
    for k, (start, shot) in enumerate(TIMELINE):
        i = int((start + shot[2] * 0.6) * FPS)
        im = Image.open(os.path.join(work, f"f{i:05d}.jpg")).resize((tw, th))
        sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    sheet.save(out, quality=90)


if __name__ == "__main__":
    work, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(work, exist_ok=True)
    os.makedirs(outdir, exist_ok=True)
    frames = int(TOTAL * FPS)
    with Pool(os.cpu_count()) as p:
        for k, _ in enumerate(p.imap_unordered(render, range(frames), chunksize=8)):
            if k % 240 == 0:
                print(f"{k}/{frames}", flush=True)
    wav = os.path.join(work, "beat.wav")
    beat_track(wav)
    mp4 = os.path.join(outdir, "last_light_animatic_v1.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(work, "f%05d.jpg"),
                    "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    contact_sheet(work, os.path.join(outdir, "contact_sheet.jpg"))
    print("done", mp4, f"{TOTAL:.1f}s")
