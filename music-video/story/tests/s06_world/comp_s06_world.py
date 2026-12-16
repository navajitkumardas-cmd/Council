"""S06 v3: the R1 rider cel (with the v2 performance: on twos, suspension,
cloth flutter, lamp-light sweeps, live camera) composited into the environment
session's real-scale 3D world (render_world.py s06 -> sky, far, far_bands, haze,
mid, road strips; 3840 px wide, tileable).

    python3 story/tests/s06_world/comp_s06_world.py /path/to/build/world/s06
Output: s06_world_test.mp4, s06_world_still.jpg
"""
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

W, H, FPS, BPM = M.W, M.H, M.FPS, M.BPM
L = M.L
SPEED = 60                 # road/mid px per frame
FAR = SPEED * 96 / 1200    # far strip moves 12.5x slower (render_world.py)
GROUND = 868               # where the tyres touch the near lane


def strip(img, off):
    sw = img.size[0]
    off = int(off) % sw
    a = img.crop((off, 0, min(sw, off + W), H))
    if a.size[0] < W:
        c = Image.new("RGBA", (W, H))
        c.paste(a, (0, 0))
        c.paste(img.crop((0, 0, W - a.size[0], H)), (a.size[0], 0))
        return c
    return a


def lamp_xs(road):
    """Lamp positions in the strip, found from the warm light pools on the road."""
    a = np.asarray(road.convert("RGB")).astype(np.float32)
    band = a[780:900]
    warm = (band[..., 0] - band[..., 2]).mean(0)
    warm = np.convolve(warm, np.ones(61) / 61, mode="same")
    xs = []
    thr = warm.mean() + 0.5 * warm.std()
    for x in range(30, len(warm) - 30):
        if warm[x] > thr and warm[x] == warm[x - 30:x + 31].max():
            if not xs or x - xs[-1] > 200:
                xs.append(x)
    return xs


def sweep(pose, rx0, lamps, off, sw):
    a = np.asarray(pose).astype(np.float32)
    w, h = pose.size
    xs = rx0 + np.arange(w)
    inten = np.zeros(w, np.float32)
    for x in lamps:
        lx = (x - off) % sw
        for xx in (lx, lx - sw, lx + sw):
            inten = np.maximum(inten, np.exp(-((xs - xx) / 240.0) ** 2))
    vert = np.clip(1.15 - np.linspace(0, 1, h), 0.3, 1.0)
    lit = inten[None, :] * vert[:, None]
    a[..., :3] = a[..., :3] * (0.72 + 0.2 * lit)[..., None] + lit[..., None] * np.array([70, 32, 10], np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def main():
    wdir = sys.argv[1]
    nframes = int(sys.argv[2]) if len(sys.argv) > 2 else 72
    ld = lambda n: Image.open(os.path.join(wdir, n)).convert("RGBA")  # noqa: E731
    sky, far, bands, haze, mid, road = (ld(n) for n in ("sky.png", "far.png", "far_bands.png", "haze.png", "mid.png", "road.png"))
    lamps = lamp_xs(road)
    sw = road.size[0]
    # rider cel (R1) with wheel spin blur, scaled to the world's scale
    cel, (ox, oy) = M.cut_out(os.path.join(HERE, "..", "..", "keyframes", "R1_rider_side.webp"))
    for (cx, cy, r) in M.WHEELS:
        cel = M.spin_blur(cel, cx - ox, cy - oy, r)
    ch = 430
    scale = ch / cel.size[1]
    cel = cel.resize((int(cel.size[0] * scale), ch), Image.LANCZOS)
    drawings = None
    if len(sys.argv) > 3:  # a folder of rendered 3D drawings (render_rider.py): use them on twos instead of the R1 cel
        import json
        cdir = sys.argv[3]
        meta = json.load(open(os.path.join(cdir, "wheels.json")))
        ims = [Image.open(os.path.join(cdir, n)).convert("RGBA") for n in sorted(os.listdir(cdir)) if n.endswith(".png")]
        bbs = [im.getbbox() for im in ims]
        box = (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
        ds = ch / (box[3] - box[1])
        drawings = []
        for im in ims:
            c = im.crop(box)
            for (x, y, r) in meta["axles"].values():
                c = M.spin_blur(c, x - box[0], y - box[1], r * 0.98)
            drawings.append(c.resize((int(c.size[0] * ds), ch), Image.LANCZOS))
        cel = drawings[0]
    hem = [((h_[0] - ox) * scale, (h_[1] - oy) * scale, h_[2] * scale, h_[3]) for h_ in M.HEM]
    rx0 = int(W * 0.47 - cel.size[0] / 2)
    ry0 = GROUND - ch
    tail = (rx0 + int((M.TAIL[0] - ox) * scale), ry0 + int((M.TAIL[1] - oy) * scale))
    head = (rx0 + int((M.HEAD[0] - ox) * scale), ry0 + int((M.HEAD[1] - oy) * scale))
    rnd = random.Random(9)
    streaks = [(rnd.randint(0, W), rnd.randint(M.BAR_TOP + 20, H - M.BAR_TOP - 20), rnd.randint(120, 420), rnd.random()) for _ in range(22)]
    out_dir = os.path.join(HERE, "frames")
    os.makedirs(out_dir, exist_ok=True)
    for f in range(nframes):
        t = f / FPS
        pulse = math.exp(-((t * BPM / 60) % 1.0) * 5)
        frame = sky.copy()
        frame = Image.alpha_composite(frame, strip(far, f * FAR))
        b = strip(bands, f * FAR)
        ba = np.asarray(b).astype(np.float32)
        ba[..., 3] *= 0.35 + 0.65 * pulse  # rooftop bands pulse on the beat
        frame = Image.alpha_composite(frame, Image.fromarray(ba.astype(np.uint8), "RGBA"))
        frame = Image.alpha_composite(frame, haze)
        frame = Image.alpha_composite(frame, strip(mid, f * SPEED))
        frame = Image.alpha_composite(frame, strip(road, f * SPEED))
        # rider
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([rx0 + 30, GROUND - 14, rx0 + cel.size[0] - 20, GROUND + 12], fill=(0, 0, 0, 160))
        frame = Image.alpha_composite(frame, sh.filter(ImageFilter.GaussianBlur(7)))
        fk = f // 2
        tk = fk * 2 / FPS
        bump = 1.6 * math.exp(-((tk % 1.3) * 9))
        pitch = 0.5 * math.sin(tk * 5.1) + 0.35 * math.sin(tk * 11.3) - 0.6 * bump
        jy = int(round(2 * math.sin(tk * 7.7) + 3 * bump + random.Random(fk).uniform(-1, 1)))
        if drawings:
            # a folder with one image per frame (timesheet-exposed) is used frame by frame;
            # otherwise drawings are shown on twos
            idx = f if len(drawings) >= nframes else fk
            pose = drawings[min(idx, len(drawings) - 1)]
        else:
            pose = M.flutter(cel, tk, hem)
            pose = pose.rotate(pitch, resample=Image.BICUBIC, center=(pose.size[0] * 0.5, pose.size[1] * 0.95))
        pose = sweep(pose, rx0, lamps, (f * SPEED) % sw, sw)
        frame.alpha_composite(pose, (rx0, ry0 + jy))
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([tail[0] - 20, tail[1] - 14 + jy, tail[0] + 20, tail[1] + 14 + jy], fill=(255, 110, 30))
        gd.polygon([(head[0], head[1] + jy), (W + 200, head[1] - 90), (W + 200, head[1] + 200)], fill=(30, 36, 44))
        glow = glow.filter(ImageFilter.GaussianBlur(6))
        rgb = np.asarray(frame.convert("RGB")).astype(np.int32) + np.asarray(glow).astype(np.int32)
        frame = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
        sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sld = ImageDraw.Draw(sl)
        for (x0, y0, ln, ph) in streaks:
            x = (x0 - f * (90 + ph * 80)) % (W + 600) - 300
            sld.line([(x, y0), (x + ln, y0)], fill=(200, 235, 255, int(30 + 60 * ph)), width=2)
        frame = Image.alpha_composite(frame, sl)
        fp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = W + 300 - ((f * 160 + 900) % (W + 900))
        ImageDraw.Draw(fp).rectangle([px, 0, px + 70, H], fill=(4, 3, 8, 245))
        frame = Image.alpha_composite(frame, fp.filter(ImageFilter.BoxBlur(14)))
        z = 1.0 + 0.07 * f / max(1, nframes - 1) + 0.008 * pulse
        sx_ = 5 * math.sin(t * 2.3) + 3 * math.sin(t * 5.9 + 1)
        sy_ = 4 * math.sin(t * 3.1 + 2) + 2 * math.sin(t * 7.3)
        cx_, cy_ = W * 0.5, H * 0.6
        frame = frame.rotate(0.35 * math.sin(t * 1.7), resample=Image.BICUBIC, center=(cx_, cy_))
        frame = frame.transform((W, H), Image.AFFINE, (1 / z, 0, cx_ - cx_ / z + sx_, 0, 1 / z, cy_ - cy_ / z + sy_), resample=Image.BICUBIC)
        out = L.film(frame, grain=0.05, halation=0.4, vignette=0.3, seed=f)
        od = ImageDraw.Draw(out)
        od.rectangle([0, 0, W, M.BAR_TOP], fill=(0, 0, 0))
        od.rectangle([0, H - M.BAR_TOP, W, H], fill=(0, 0, 0))
        out.save(os.path.join(out_dir, f"f{f:04d}.jpg"), quality=92)
        if f == nframes // 2:
            out.save(os.path.join(HERE, f"s06_world_{os.environ.get('TAG', '3d')}_still.jpg" if drawings else "s06_world_still.jpg"), quality=90)
    tag = os.environ.get("TAG", "3d")
    mp4 = os.path.join(HERE, f"s06_world_{tag}_test.mp4" if drawings else "s06_world_test.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out_dir, "f%04d.jpg"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
    print(mp4, "lamps:", lamps)


if __name__ == "__main__":
    main()
