"""S06 "3D drawn as 2D" test, stage 2: composite the rendered rider drawings
(cels/d0000.png ...) into the same S06 world as the 2D-cel test, so the two can be
compared like for like. Reuses the world, light sweep, spin blur and film finish
from ../s06/make_s06.py.

    python3 story/tests/s06_3d/comp_s06_3d.py
Output: s06_3d_test.mp4, s06_3d_still.jpg, s06_compare.mp4 (v2 on top, 3D below)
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
sys.path.insert(0, os.path.join(HERE, "..", "s06"))
import make_s06 as M  # noqa: E402

W, H, FPS, BPM, STRIP = M.W, M.H, M.FPS, M.BPM, M.STRIP
L, hx = M.L, M.hx


def main():
    cels = os.path.join(HERE, "cels")
    meta = json.load(open(os.path.join(cels, "wheels.json")))
    names = sorted(n for n in os.listdir(cels) if n.endswith(".png"))
    nd = len(names)
    nframes = nd * 2
    out_dir = os.path.join(HERE, "frames")
    os.makedirs(out_dir, exist_ok=True)
    # crop every drawing to the same box (union bbox) so the bike never jumps
    imgs = [Image.open(os.path.join(cels, n)).convert("RGBA") for n in names]
    bb = [im.getbbox() for im in imgs]
    box = (min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb))
    target_h = 600
    scale = target_h / (box[3] - box[1])
    axles = [(x - box[0], y - box[1], r) for (x, y, r) in meta["axles"].values()]
    drawn = []
    for im in imgs:
        c = im.crop(box)
        for (x, y, r) in axles:
            c = M.spin_blur(c, x, y, r * 0.98)
        drawn.append(c.resize((int(c.size[0] * scale), target_h), Image.LANCZOS))
    cw = drawn[0].size[0]
    rx0 = int(W * 0.47 - cw / 2)
    ry0 = (H - M.BAR_TOP - 22) - target_h

    sky = L.gradient([(0, "#05061a"), (0.35, "#141a46"), (0.5, "#3a2a6c"), (0.52, "#5a2f74")], seed=21)
    sky = L.stars(sky, 220, seed=22, ymax=0.4)
    city, blds = M.far_city()
    palms = M.palms_strip()
    rnd = random.Random(9)
    streaks = [(rnd.randint(0, W), rnd.randint(M.BAR_TOP + 20, H - M.BAR_TOP - 20), rnd.randint(120, 420), rnd.random()) for _ in range(26)]
    for f in range(nframes):
        t = f / FPS
        beat = (t * BPM / 60) % 1.0
        pulse = math.exp(-beat * 5)
        frame = sky.copy()
        c = M.wrap(city, f * 3)
        cd = ImageDraw.Draw(c)
        for i, (bx, bw, bh) in enumerate(blds):
            sx = (bx - f * 3) % STRIP
            for xx in (sx, sx - STRIP):
                if -bw < xx < W:
                    lvl = 0.35 + 0.65 * abs(math.sin(i * 1.7 + t * 2.1)) * (0.6 + 0.4 * pulse)
                    capc = "#ff4fd0" if i % 3 == 0 else "#4ff0ff"
                    cd.rectangle([xx, M.HORIZON - bh - 8 - int(26 * lvl), xx + bw - 4, M.HORIZON - bh - 2], fill=hx(capc, int(120 + 135 * lvl)))
        frame = Image.alpha_composite(frame, c)
        refl = c.crop((0, M.HORIZON - 420, W, M.HORIZON)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, M.WALL - M.HORIZON)).filter(ImageFilter.GaussianBlur(3))
        sea = Image.new("RGBA", (W, M.WALL - M.HORIZON), hx("#0a0f2a"))
        sea = Image.alpha_composite(sea, Image.blend(Image.new("RGBA", sea.size, (0, 0, 0, 0)), refl, 0.55))
        frame.paste(sea, (0, M.HORIZON), sea)
        d = ImageDraw.Draw(frame)
        d.rectangle([0, M.WALL, W, M.ROAD], fill=hx("#2a2636"))
        d.line([(0, M.WALL), (W, M.WALL)], fill=hx("#6c6488"), width=3)
        d.rectangle([0, M.ROAD, W, H], fill=hx("#15131d"))
        for k in range(0, W + 400, 300):
            x = (k - f * 70) % (W + 400) - 200
            d.rectangle([x, M.ROAD + 70, x + 150, M.ROAD + 78], fill=hx("#e9dfc4", 200))
        frame = Image.alpha_composite(frame, M.wrap(palms, f * 40))
        glow = M.lamp_glows((f * 40) % STRIP)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([rx0 + 40, H - M.BAR_TOP - 40, rx0 + cw - 30, H - M.BAR_TOP - 8], fill=(0, 0, 0, 150))
        frame = Image.alpha_composite(frame, sh.filter(ImageFilter.GaussianBlur(8)))
        pose = M.light_sweep(drawn[f // 2], rx0, (f * 40) % STRIP)  # a new drawing every 2 frames
        frame.alpha_composite(pose, (rx0, ry0))
        rgb = np.asarray(frame.convert("RGB")).astype(np.int32) + np.asarray(glow.filter(ImageFilter.GaussianBlur(6))).astype(np.int32)
        frame = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
        sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sld = ImageDraw.Draw(sl)
        for (x0, y0, ln, ph) in streaks:
            x = (x0 - f * (90 + ph * 80)) % (W + 600) - 300
            sld.line([(x, y0), (x + ln, y0)], fill=(200, 235, 255, int(40 + 70 * ph)), width=2)
        frame = Image.alpha_composite(frame, sl)
        fp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = W + 300 - ((f * 160 + 900) % (W + 900))
        ImageDraw.Draw(fp).rectangle([px, 0, px + 70, H], fill=(4, 3, 8, 245))
        frame = Image.alpha_composite(frame, fp.filter(ImageFilter.BoxBlur(14)))
        z = 1.0 + 0.07 * f / max(1, nframes - 1) + 0.008 * pulse
        sx_ = 5 * math.sin(t * 2.3) + 3 * math.sin(t * 5.9 + 1)
        sy_ = 4 * math.sin(t * 3.1 + 2) + 2 * math.sin(t * 7.3)
        cx_, cy_ = W * 0.5, H * 0.58
        frame = frame.rotate(0.35 * math.sin(t * 1.7), resample=Image.BICUBIC, center=(cx_, cy_))
        frame = frame.transform((W, H), Image.AFFINE, (1 / z, 0, cx_ - cx_ / z + sx_, 0, 1 / z, cy_ - cy_ / z + sy_), resample=Image.BICUBIC)
        out = L.film(frame, grain=0.06, halation=0.45, vignette=0.3, seed=f)
        od = ImageDraw.Draw(out)
        od.rectangle([0, 0, W, M.BAR_TOP], fill=(0, 0, 0))
        od.rectangle([0, H - M.BAR_TOP, W, H], fill=(0, 0, 0))
        out.save(os.path.join(out_dir, f"f{f:04d}.jpg"), quality=92)
        if f == 26:
            out.save(os.path.join(HERE, "s06_3d_still.jpg"), quality=90)
    mp4 = os.path.join(HERE, "s06_3d_test.mp4")
    enc = ["-c:v", "libx264", "-preset", "slow", "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out_dir, "f%04d.jpg")] + enc + [mp4], check=True)
    v2 = os.path.join(HERE, "..", "s06", "s06_test.mp4")
    if os.path.exists(v2):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v2, "-i", mp4, "-filter_complex",
                        "[0:v]scale=960:540[a];[1:v]scale=960:540[b];[a][b]vstack=inputs=2[v]", "-map", "[v]"] + enc +
                       [os.path.join(HERE, "s06_compare.mp4")], check=True)
    print(mp4)


if __name__ == "__main__":
    main()
