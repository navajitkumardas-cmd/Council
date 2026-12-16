"""V5 THE MOTH MAN (a pale SPOTLIGHT on him, lit like the painting) — animated test from the user's painting (layers from separate.py).

Drawn-animation rules (skill drawn-anime-shot): the white-line body is REDRAWN for every
drawing from its skeleton with fresh boil; character on twos (12 drawings/s), fire and
dust on ones; the moth man shuffles stiffly toward the light a frame behind the beat;
wings beat as painted layers; faint copies of him follow. Full frame (vignette: no bars).

    python3 animate.py LAYERS_DIR [seconds]
Output: v5_moth_test.mp4, v5_moth_still.jpg
"""
import json
import math
import os
import random
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "assets", "lib2d"))
import locations as L  # noqa: E402  (film finish, read-only)

W, H, FPS, BPM = 1920, 1080, 24, 96
S = 1.6                      # painting scale
SHOULDER = (330, 385)        # arm pivot in painting px
ROOT = (470, 330)            # wing root in painting px
LINE = (236, 238, 232)


def load(d, n):
    return Image.open(os.path.join(d, n)).convert("RGBA")


def draw_body(skel, k, reach, scale=S, alpha=255, col=LINE):
    """Redraw the line body as a NEW drawing: every point boils with this drawing's seed."""
    w, h = skel["size"]
    img = np.zeros((int(h * scale), int(w * scale), 4), np.uint8)
    rng = np.random.default_rng(1000 + k)
    sx, sy = SHOULDER
    for pl in skel["polylines"]:
        p = np.array(pl, np.float32)
        xy = p[:, :2].copy()
        arm = xy[:, 0] < sx - 20  # points out on the arms reach further
        if arm.any():
            ang = math.radians(reach)
            dx, dy = xy[arm, 0] - sx, xy[arm, 1] - sy
            xy[arm, 0] = sx + dx * math.cos(ang) - dy * math.sin(ang)
            xy[arm, 1] = sy + dx * math.sin(ang) + dy * math.cos(ang)
        # boil: a smooth wobble along the line, different for each drawing
        t = np.linspace(0, 1, len(xy))
        ph = rng.uniform(0, 6.28, 2)
        amp = rng.uniform(0.6, 1.3)
        xy[:, 0] += amp * np.sin(t * 9 + ph[0])
        xy[:, 1] += amp * np.cos(t * 7 + ph[1])
        pts = (xy * scale).astype(np.int32)
        wdt = max(1, int(round(np.median(p[:, 2]) * 1.6 * scale * rng.uniform(0.85, 1.15))))
        cv2.polylines(img, [pts.reshape(-1, 1, 2)], False, (*col, alpha), wdt, cv2.LINE_AA)
    return Image.fromarray(img, "RGBA")


def flap(wings, phase, tremble, scale=S):
    """Wings beat about their root: a horizontal squash plus a little lift."""
    f = 0.62 + 0.38 * (0.5 + 0.5 * math.cos(phase))
    lift = 6 * math.sin(phase)
    wgt = wings.resize((int(wings.size[0] * scale), int(wings.size[1] * scale)), Image.LANCZOS)
    rx, ry = ROOT[0] * scale, ROOT[1] * scale
    m = np.float32([[f, 0, rx * (1 - f) + tremble[0]], [0, 1, lift + tremble[1]]])
    a = cv2.warpAffine(np.asarray(wgt), m, wgt.size, flags=cv2.INTER_LINEAR)
    return Image.fromarray(a, "RGBA"), f


def ripple(layer, t, x0, amp=4.0):
    """Trailing cloth behind the cocoon ripples (columns right of x0 move most)."""
    a = np.asarray(layer)
    h, w = a.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    k = np.clip((xs - x0) / 120.0, 0, 1)
    my = ys + amp * k * np.sin(xs * 0.05 - t * 9)
    return Image.fromarray(cv2.remap(a, xs, my, cv2.INTER_LINEAR), "RGBA")


LIGHT = np.array([238, 236, 230], np.float32)   # pale, near-white: the painting's own light


def spotlight(frame, glow, tx, ty, t, pulse):
    """The spotlight is ON him, along the x axis (user, round 14, from the painting): the
    lamp is off frame LEFT at his height, the beam runs horizontally across the frame
    and lands on him; he reaches straight back up the beam. Brightest at the lamp,
    widening and fading as it travels. Returns the lit frame and the beam mask (0..1)."""
    w, h = frame.size
    beam = Image.new("L", (w, h), 0)
    bd = ImageDraw.Draw(beam)
    sx = -200                                     # lamp, off frame left
    bd.polygon([(sx, ty - 70), (sx, ty + 70), (tx + 500, ty + 360), (tx + 500, ty - 300)], fill=255)
    beam = beam.filter(ImageFilter.GaussianBlur(60))
    a = np.asarray(beam).astype(np.float32) / 255
    xs = np.linspace(0, 1, w)[None, :]
    yy = np.arange(h)[:, None]
    fall = 0.34 - 0.18 * xs                       # brighter near the lamp, like the painting's band
    core = np.exp(-((yy - ty) / 70.0) ** 2) * (0.20 - 0.12 * xs)   # the hot centre line of the beam
    k = (a * fall + core) * (1 + 0.04 * math.sin(t * 2.3) + 0.06 * pulse)
    rgb = np.asarray(frame.convert("RGB")).astype(np.float32)
    rgb += k[..., None] * LIGHT
    out = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
    glow.ellipse([tx - 360, ty - 200, tx + 200, ty + 200], fill=(26, 26, 25))
    return out, a


def main():
    ld = sys.argv[1]
    secs = float(sys.argv[2]) if len(sys.argv) > 2 else 5
    n = int(secs * FPS)
    wings, head = load(ld, "wings.png"), load(ld, "head.png")
    skel = json.load(open(os.path.join(ld, "body_skel.json")))
    headS = head.resize((int(head.size[0] * S), int(head.size[1] * S)), Image.LANCZOS)
    hA = np.asarray(headS).astype(np.float32)
    hA[..., :3] *= 0.80                   # keep the cocoon's folds readable under the light and halation
    headS = Image.fromarray(hA.clip(0, 255).astype(np.uint8), "RGBA")
    out_dir = os.path.join(HERE, "frames")
    os.makedirs(out_dir, exist_ok=True)
    ground = 960
    rnd = random.Random(3)
    dust = [[rnd.uniform(900, 1700), rnd.uniform(150, 900), rnd.uniform(-1.5, -0.3), rnd.uniform(0.3, 1.2), rnd.uniform(1, 3)] for _ in range(90)]
    ash = [[rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.4, 1.4), rnd.uniform(1, 2.5)] for _ in range(140)]
    for f in range(n):
        t = f / FPS
        k = f // 2                        # the character's drawing number (on twos)
        tk = k * 2 / FPS
        beat = (t * BPM / 60) % 1.0
        pulse = math.exp(-beat * 4)
        # stiff shuffle: a step every 4 drawings, landing a frame AFTER the beat
        step = (k // 4)
        x_off = -14 * step - 6 * min(1, (k % 4) / 1.5)
        y_off = -5 * abs(math.sin(math.pi * (k % 4) / 4))
        reach = -3 + 5 * math.sin(tk * 2.2) + 2 * pulse
        ox, oy = int(600 + x_off), int(70 + y_off)
        frame = Image.new("RGBA", (W, H), (6, 4, 6, 255))
        d = ImageDraw.Draw(frame)
        d.rectangle([0, ground, W, H], fill=(16, 10, 10, 255))
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        gd = ImageDraw.Draw(glow)
        frame, beam = spotlight(frame, gd, ox + int(330 * S), oy + int(380 * S), t, pulse)
        d = ImageDraw.Draw(frame)
        # the copies behind him: fainter, smaller, a few drawings out of step
        for j, (sc, xo, yo, al) in enumerate([(0.45, 900, 520, 80), (0.32, 640, 640, 55)]):
            kk = k - 3 * (j + 1)
            body = draw_body(skel, kk, -3 + 5 * math.sin(kk * 2 / FPS * 2.2), sc * S, al, (200, 210, 230))
            wg, _ = flap(wings, kk * 0.9 + j, (0, 0), sc * S)
            wa = np.asarray(wg).copy()
            wa[..., 3] = (wa[..., 3] * al / 255 * 0.8).astype(np.uint8)
            px = int(xo - 14 * (kk // 4) * sc)
            frame.alpha_composite(Image.fromarray(wa, "RGBA"), (px, yo))
            frame.alpha_composite(body, (px, yo))
        # the moth man, standing in the light
        near = max(0.0, 1 - (ox - 500) / 500)
        tremble = (random.Random(k).uniform(-2, 2) * (1 + 3 * near), random.Random(k + 9).uniform(-2, 2) * (1 + 3 * near))
        wg, fopen = flap(wings, k * 0.85, tremble)
        frame.alpha_composite(wg, (ox, oy))
        gx, gy = int(ox + ROOT[0] * S), int(oy + ROOT[1] * S)
        gd.ellipse([gx - 60, gy - 260, gx + 360, gy + 360], fill=(40, 120, 60))   # the wings' own glow
        frame.alpha_composite(draw_body(skel, k, reach), (ox, oy))
        frame.alpha_composite(ripple(headS, tk, 380 * S), (ox, oy + int(2 * math.sin(tk * 3))))
        # the light catches the reaching hands (he reaches toward the lamp)
        hand = (int(ox + 150 * S), int(oy + 370 * S))
        gd.ellipse([hand[0] - 140, hand[1] - 100, hand[0] + 140, hand[1] + 100], fill=(30, 30, 29))
        # green moth dust shed from the wings (on ones), and falling ash
        for p in dust:
            p[0] += p[2] * 2.2
            p[1] += p[3] * 1.4
            if p[1] > ground or p[0] < 600:
                p[0], p[1] = gx + rnd.uniform(0, 380), gy + rnd.uniform(-200, 300)
            d.ellipse([p[0], p[1], p[0] + p[4], p[1] + p[4]], fill=(170, 255, 170, 200))
            gd.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=(30, 90, 40))
        for a in ash:
            a[1] += a[2] * 2.5
            a[0] += 0.6 * math.sin(t * 2 + a[1] * 0.01)
            if a[1] > H:
                a[1] = 0
            inb = beam[min(H - 1, max(0, int(a[1]))), min(W - 1, max(0, int(a[0])))] > 0.3
            d.ellipse([a[0], a[1], a[0] + a[3], a[1] + a[3]], fill=(245, 245, 240, 230) if inb else (150, 140, 130, 150))
        rgbf = np.asarray(frame.convert("RGB")).astype(np.float32) + (beam * 0.05)[..., None] * LIGHT
        frame = Image.fromarray(rgbf.clip(0, 255).astype(np.uint8)).convert("RGBA")
        glow = glow.filter(ImageFilter.GaussianBlur(60))
        rgb = np.asarray(frame.convert("RGB")).astype(np.int32) + (np.asarray(glow).astype(np.int32) * (0.85 + 0.25 * pulse)).astype(np.int32)
        img = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
        out = L.film(img.convert("RGBA"), grain=0.07, halation=0.5, vignette=0.45, seed=f)
        out.save(os.path.join(out_dir, f"f{f:04d}.jpg"), quality=92)
        if f == n // 2:
            out.save(os.path.join(HERE, "v5_moth_still.jpg"), quality=90)
    mp4 = os.path.join(HERE, "v5_moth_test.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out_dir, "f%04d.jpg"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
    print(mp4)


if __name__ == "__main__":
    main()
