"""Shared maths, colour, noise, camera and frame helpers."""
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H, FPS = 1280, 720, 24
BPM = 120
# Painted layers are bigger than the frame so the camera can pan and zoom.
LW, LH = 2400, 1400
OX, OY = 560, 340  # world (0, 0) sits at this pixel of a layer


# ------------------------------------------------------------------ colour
def rgb(c):
    if isinstance(c, tuple):
        return c[:3]
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def mul(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in rgb(c))


def rgba(c, a=255):
    return rgb(c) + (int(max(0, min(255, a))),)


# ------------------------------------------------------------------ easing / keys
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = clamp(t)
    return t ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(a, b, x):
    return ease((x - a) / (b - a)) if b != a else float(x >= b)


def keys(k, u, smooth=True):
    """Interpolate keyframes [[u, value], ...]; value is a number or a tuple."""
    if not isinstance(k, list) or not k or not isinstance(k[0], (list, tuple)):
        return k
    if u <= k[0][0]:
        return k[0][1]
    for (u0, v0), (u1, v1) in zip(k, k[1:]):
        if u <= u1:
            t = (u - u0) / (u1 - u0) if u1 > u0 else 1.0
            t = ease(t) if smooth else t
            if isinstance(v0, (list, tuple)):
                return tuple(lerp(a, b, t) for a, b in zip(v0, v1))
            if isinstance(v0, str):
                return v0 if t < 0.5 else v1
            return lerp(v0, v1, t)
    return k[-1][1]


# ------------------------------------------------------------------ noise
def value_noise(w, h, cols, rows, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((max(2, rows), max(2, cols))).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def fbm(w, h, base=4, octaves=5, seed=0, aspect=1.0):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = base * 2 ** o
        acc += amp * value_noise(w, h, int(c * aspect) + 1, c + 1, seed * 31 + o)
        tot += amp
        amp *= 0.5
    return acc / tot


def streaks(w, h, seed, along=60, across=6, horizontal=True):
    """Brush-stroke texture: noise stretched along one axis."""
    if horizontal:
        return value_noise(w, h, along, h // across, seed)
    return value_noise(w, h, w // across, along, seed)


# ------------------------------------------------------------------ camera
class Cam:
    """2D camera. d = layer depth (0 = infinitely far, 1 = action plane, >1 = foreground)."""

    def __init__(self, x=640.0, y=360.0, z=1.0, sx=0.0, sy=0.0):
        self.x, self.y, self.z, self.sx, self.sy = x, y, z, sx, sy

    def _c(self, d):
        return 640 + (self.x - 640) * d, 360 + (self.y - 360) * d, 1 + (self.z - 1) * d

    def p(self, x, y, d=1.0):
        cx, cy, z = self._c(d)
        return ((x - cx) * z + W / 2 + self.sx * d, (y - cy) * z + H / 2 + self.sy * d)

    def pts(self, seq, d=1.0):
        return [self.p(x, y, d) for x, y in seq]

    def l(self, v, d=1.0):
        return v * (1 + (self.z - 1) * d)

    def box(self, x0, y0, x1, y1, d=1.0):
        a, b = self.p(x0, y0, d), self.p(x1, y1, d)
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

    def layer(self, img, d):
        cx, cy, z = self._c(d)
        a = 1 / z
        c = -(W / 2 + self.sx * d) / z + cx + OX
        f = -(H / 2 + self.sy * d) / z + cy + OY
        return img.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BILINEAR)


# ------------------------------------------------------------------ frame
class Frame:
    def __init__(self, base=None, color=(0, 0, 0)):
        self.img = base if base is not None else Image.new("RGB", (W, H), color)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.size = self.img.size
        self.glow = Image.new("RGB", (self.size[0] // 2, self.size[1] // 2))
        self.g = ImageDraw.Draw(self.glow)
        self.flash = 0.0

    def paste(self, rgba_img):
        self.img.paste(rgba_img, (0, 0), rgba_img)

    def gl(self, cam, x, y, r, color, k=1.0, d=1.0):
        """Soft additive light at world (x, y) with radius r."""
        if k <= 0.01 or r <= 0:
            return
        cx, cy = cam.p(x, y, d)
        rr = cam.l(r, d) / 2
        c = mul(color, k * 0.6)
        self.g.ellipse([cx / 2 - rr, cy / 2 - rr, cx / 2 + rr, cy / 2 + rr], fill=c)

    def glpoly(self, cam, pts, color, k=1.0, d=1.0):
        if k <= 0.01:
            return
        self.g.polygon([(x / 2, y / 2) for x, y in cam.pts(pts, d)], fill=mul(color, k * 0.6))

    def glline(self, cam, pts, color, width, k=1.0, d=1.0):
        if k <= 0.01:
            return
        self.g.line([(x / 2, y / 2) for x, y in cam.pts(pts, d)], fill=mul(color, k * 0.6), width=max(1, int(cam.l(width, d) / 2)))

    def finish(self):
        g = self.glow.filter(ImageFilter.GaussianBlur(9)).resize(self.size, Image.BILINEAR)
        self.img = ImageChops.add(self.img, g)
        return self.img


def broken_line(draw, pts, color, width, rnd, gap=0.25):
    """Ink line with random gaps, for a hand-drawn feel."""
    for a, b in zip(pts, pts[1:]):
        if rnd.random() > gap:
            draw.line([a, b], fill=color, width=width)


def rng(*seed):
    """Deterministic RNG from any seed values (stable across processes and runs)."""
    import zlib
    return random.Random(zlib.crc32(repr(seed).encode()))
