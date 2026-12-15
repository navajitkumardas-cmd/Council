"""Painterly tools for the 2D plates (PIL + numpy).

strokes()   re-paints a layer with thousands of small oriented brush dabs whose
            colour is sampled from the layer itself. Edges stay crisp (dabs are
            clipped to the layer's alpha), fills turn into visible paint: the
            "painted background, clean shapes" look.
persp       small helpers for one-point perspective streets (facades, windows,
            ground grids) so buildings have real depth instead of flat cards.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def strokes(img, n=14000, size=(5, 16), seed=0, flow=0.0, flow_var=0.5, jitter=0.07, alpha=150, min_alpha=8, region=None):
    """Brush-dab repaint. flow: base stroke angle (radians, 0 = horizontal);
    flow_var: how much a noise field bends it. region: optional (x0, y0, x1, y1)."""
    a = np.asarray(img).astype(np.float32)
    H, W = a.shape[:2]
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = region or (0, 0, W, H)
    xs = rng.uniform(x0, x1, n).astype(int).clip(0, W - 1)
    ys = rng.uniform(y0, y1, n).astype(int).clip(0, H - 1)
    keep = a[ys, xs, 3] > min_alpha
    xs, ys = xs[keep], ys[keep]
    # smooth angle field
    fx = np.sin(xs / 210.0 + seed) + np.cos(ys / 160.0 - seed * 0.7)
    ang = flow + fx * flow_var + rng.normal(0, 0.12, len(xs))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    L = rng.uniform(size[0], size[1], len(xs))
    for x, y, t, ln in zip(xs, ys, ang, L):
        c = a[y, x, :3] * (1 + rng.normal(0, jitter))
        w = ln * 0.32
        ca, sa = math.cos(t), math.sin(t)
        pts = []
        for k in range(8):
            u = 2 * math.pi * k / 8
            px, py = math.cos(u) * ln * 0.5, math.sin(u) * w * 0.5
            pts.append((x + px * ca - py * sa, y + px * sa + py * ca))
        d.polygon(pts, fill=(int(min(255, max(0, c[0]))), int(min(255, max(0, c[1]))), int(min(255, max(0, c[2]))), alpha))
    ov_a = np.asarray(ov).astype(np.float32)
    k = ov_a[..., 3:4] / 255.0
    out = a.copy()
    out[..., :3] = a[..., :3] * (1 - k) + ov_a[..., :3] * k
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def vsmear(img, y0, length=60, strength=1.0):
    """Wet-street look: smear a reflection layer vertically below y0."""
    a = np.asarray(img).astype(np.float32)
    out = a.copy()
    acc = a.copy()
    for k in range(1, length, 3):
        sh = np.roll(a, k, axis=0)
        sh[:k] = 0
        acc += sh * (1 - k / length)
    acc /= (1 + sum(1 - k / length for k in range(1, length, 3)))
    out[y0:] = a[y0:] * (1 - strength) + acc[y0:] * strength
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def radial(size, c, r, col, a0=200, power=1.6):
    """Soft radial light (RGBA), e.g. a pool of lamplight on the ground."""
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W]
    rx, ry = (r, r) if not isinstance(r, tuple) else r
    dd = np.sqrt(((xx - c[0]) / rx) ** 2 + ((yy - c[1]) / ry) ** 2)
    al = (np.clip(1 - dd, 0, 1) ** power) * a0
    rgb = np.zeros((H, W, 3), np.float32) + np.array(col[:3], np.float32)
    return Image.fromarray(np.dstack([rgb, al]).astype(np.uint8), "RGBA")


class Street:
    """One-point perspective street. Ground is z=0, the camera looks down +depth.
    World units: metres. x across the street (0 = centre), y up, z depth."""

    def __init__(self, W=1920, H=1080, vp=(960, 520), cam_h=1.6, f=900.0):
        self.W, self.H, self.vp, self.h, self.f = W, H, vp, cam_h, f

    def p(self, x, y, z):
        z = max(z, 0.05)
        return (self.vp[0] + x * self.f / z, self.vp[1] + (self.h - y) * self.f / z)

    def quad(self, d, pts, fill):
        d.polygon([self.p(*q) for q in pts], fill=fill)

    def facade(self, d, x, z0, z1, h, fill, side_fill=None, win=None, rnd=None, floor_h=3.2, win_p=0.5, shop=None, setback=0.0):
        """Building face along the street (plane at constant x) from depth z0 to z1,
        height h. win: list of RGBA window colours. shop: RGBA for a lit ground floor."""
        self.quad(d, [(x, 0, z0), (x, h, z0), (x, h, z1), (x, 0, z1)], fill)
        if side_fill is not None:  # the near end wall facing the camera
            sx = x + (4.0 if x > 0 else -4.0)
            self.quad(d, [(x, 0, z0), (x, h, z0), (sx, h, z0), (sx, 0, z0)], side_fill)
        if shop:
            self.quad(d, [(x, 0.3, z0 + 0.3), (x, 3.0, z0 + 0.3), (x, 3.0, z1 - 0.3), (x, 0.3, z1 - 0.3)], shop)
        if win and rnd is not None:
            fl = int(h // floor_h)
            bays = max(1, int((z1 - z0) / 2.2))
            for i in range(1 if shop else 0, fl):
                for j in range(bays):
                    if rnd.random() > win_p:
                        continue
                    za = z0 + (j + 0.2) * (z1 - z0) / bays
                    zb = z0 + (j + 0.8) * (z1 - z0) / bays
                    ya, yb = i * floor_h + 0.9, i * floor_h + 2.4
                    c = win[int(rnd.integers(len(win)))]
                    self.quad(d, [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)], c)

    def blade(self, d, x, y0, y1, z, w, fill):
        """Vertical blade sign sticking out from a facade at x (faces the camera)."""
        s = 1 if x > 0 else -1
        self.quad(d, [(x, y0, z), (x, y1, z), (x - s * w, y1, z), (x - s * w, y0, z)], fill)
