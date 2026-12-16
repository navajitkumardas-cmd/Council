"""Composite the high-fidelity moth man (build_moth.py passes) into the V5 shot.

Per drawing: background -> horizontal spotlight from off frame left at his height (the
painting's light) -> two faint copies further back -> wings (+ their own green glow) ->
WHITE ink body -> cocoon head -> moth dust (on ones) + ash lit inside the beam -> film.
Drawings are on twos at 24 fps.
Usage: python3 comp_hifi.py DRAW_DIR OUT.mp4 [seconds]
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import animate as A  # noqa: E402  (spotlight(), film finish, W/H/FPS/BPM)

W, H, FPS, BPM = A.W, A.H, A.FPS, A.BPM
INK = np.array([244, 244, 238], np.float32)


def drawing(base, size=(W, H)):
    """Stack one drawing's passes -> RGBA (transparent background)."""
    wings = Image.open(base + "_wings.png").convert("RGBA").resize(size, Image.LANCZOS)
    ink = Image.open(base + "_ink.png").convert("RGBA").resize(size, Image.LANCZOS)
    head = Image.open(base + "_head.png").convert("RGBA").resize(size, Image.LANCZOS)
    ia = np.asarray(ink)[..., 3:4].astype(np.float32) / 255
    ia = np.clip(ia * 1.15, 0, 1)
    inkl = np.concatenate([np.broadcast_to(INK, ia.shape[:2] + (3,)), ia * 255], 2).astype(np.uint8)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.alpha_composite(wings)
    out.alpha_composite(Image.fromarray(inkl, "RGBA"))
    out.alpha_composite(head)
    return out, wings


def main():
    dd = sys.argv[1]
    mp4 = sys.argv[2]
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 5
    marks = json.load(open(os.path.join(dd, "marks.json")))
    nd = len(marks)
    n = min(int(secs * FPS), nd * 2)
    frames = os.path.join(HERE, "frames")
    os.makedirs(frames, exist_ok=True)
    ground = 1000
    rnd = random.Random(5)
    dust = [[rnd.uniform(1000, 1500), rnd.uniform(100, 700), rnd.uniform(-1.4, 0.2), rnd.uniform(0.3, 1.1), rnd.uniform(1.5, 3.5)] for _ in range(110)]
    ash = [[rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.4, 1.4), rnd.uniform(1, 2.6)] for _ in range(150)]
    cache = {}

    def get(k):
        k = max(0, min(nd - 1, k))
        if k not in cache:
            cache.clear() if len(cache) > 12 else None
            cache[k] = drawing(os.path.join(dd, f"d{k:04d}"))
        return cache[k]

    for f in range(n):
        t = f / FPS
        k = f // 2
        pulse = math.exp(-((t * BPM / 60) % 1.0) * 4)
        hx, hy = marks[f"d{k:04d}"]["head"]
        hx, hy = hx * W, hy * H
        frame = Image.new("RGBA", (W, H), (6, 5, 8, 255))
        d = ImageDraw.Draw(frame)
        d.rectangle([0, ground, W, H], fill=(13, 11, 12, 255))
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        gd = ImageDraw.Draw(glow)
        frame, beam = A.spotlight(frame, gd, int(hx + 160), int(hy + 70), t, pulse)
        # the others: further back, smaller, dimmer, a few drawings out of step, all reaching for the light
        for sc, kk, xy, al in ((0.42, k - 5, (1230, 470), 0.30), (0.30, k - 9, (1500, 560), 0.20)):
            img, _ = get(kk)
            sm = img.resize((int(W * sc), int(H * sc)), Image.LANCZOS)
            a = np.asarray(sm).copy()
            fade = np.clip(np.linspace(0, 1, a.shape[0]) / 0.22, 0, 1)[:, None]   # hide the render frame's top edge
            a[..., 3] = (a[..., 3] * al * fade).astype(np.uint8)
            frame.alpha_composite(Image.fromarray(a, "RGBA"), xy)
        img, wings = get(k)
        # the wings' own green light
        wa = np.asarray(wings).astype(np.float32)
        g = Image.fromarray((wa[..., :3] * (wa[..., 3:4] / 255) * 0.55).clip(0, 255).astype(np.uint8)).resize((W // 8, H // 8))
        g = g.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
        rgb = np.asarray(frame.convert("RGB")).astype(np.float32) + np.asarray(g).astype(np.float32) * (0.9 + 0.2 * pulse)
        frame = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
        frame.alpha_composite(img)
        # the beam falls over him too
        rgbf = np.asarray(frame.convert("RGB")).astype(np.float32) + (beam * 0.06)[..., None] * A.LIGHT
        frame = Image.fromarray(rgbf.clip(0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(frame)
        # moth dust shed from the wings (on ones) and ash lit inside the beam
        for p in dust:
            p[0] += p[2] * 2.0 - 0.6
            p[1] += p[3] * 1.3
            if p[1] > ground or p[0] < 700:
                p[0], p[1] = rnd.uniform(1000, 1500), rnd.uniform(100, 700)
            d.ellipse([p[0], p[1], p[0] + p[4], p[1] + p[4]], fill=(175, 255, 170, 190))
        for a in ash:
            a[1] += a[2] * 2.4
            a[0] += 0.6 * math.sin(t * 2 + a[1] * 0.01)
            if a[1] > H:
                a[1] = 0
            inb = beam[min(H - 1, max(0, int(a[1]))), min(W - 1, max(0, int(a[0])))] > 0.3
            d.ellipse([a[0], a[1], a[0] + a[3], a[1] + a[3]], fill=(245, 245, 240, 220) if inb else (120, 115, 110, 120))
        out = A.L.film(frame, grain=0.06, halation=0.45, vignette=0.45, seed=f)
        out.save(os.path.join(frames, f"f{f:04d}.jpg"), quality=92)
        if f == n // 2:
            out.save(os.path.join(HERE, "v5_hifi_still.jpg"), quality=92)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "f%04d.jpg"),
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", mp4], check=True)
    print(mp4)


if __name__ == "__main__":
    main()
