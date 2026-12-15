"""S06 look test: a 2D anime rider cel composited into a moving side-view world.

The world is built here in parallax layers (far skyline with EQ caps pulsing on
the beat, sea with reflections, sea wall, palms, lamps, road), the rider cel is
cut out of its white background, wheels get a spin blur, then speed lines,
light glows, the film finish (reused read-only from assets/lib2d/locations.py)
and the 2.39 letterbox.

    python3 story/tests/s06/make_s06.py [rider.png] [--frames 72]
Output: story/tests/s06/s06_test.mp4 + s06_still.jpg
"""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "assets", "lib2d"))
import locations as L  # noqa: E402  (read-only reuse: gradient, stars, film, hx)

W, H = L.W, L.H
FPS = 24
BPM = 96
BAR_TOP = int((H - W / 2.39) / 2)
HORIZON, WALL, ROAD = 540, 700, 742
STRIP = W * 2
WHEELS = [(315, 582, 144), (1030, 592, 144)]  # R1: (cx, cy, r) rear, front (measured on a grid)
TAIL, HEAD = (185, 382), (1062, 318)  # R1 tail-light and headlamp
HEM = [(410, 285, 70, 9), (330, 300, 55, 7)]  # R1 jacket hem lifting behind the waist: (x, y, radius, amplitude px)


def hx(s, a=255):
    return L.hx(s, a)


# ------------------------------------------------------------------ rider cel
def cut_out(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int32)
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), 0)
    dist = np.abs(a - bg).sum(-1)
    m = Image.fromarray(((dist > 36) * 255).astype(np.uint8))
    # flood-fill the background from the borders so white highlights inside the figure survive
    ff = m.copy()
    w, h = ff.size
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)]:
        if ff.getpixel((x, y)) == 0:
            ImageDraw.floodfill(ff, (x, y), 128)
    alpha = np.where(np.asarray(ff) == 128, 0, 255).astype(np.uint8)
    # white background also shows through closed shapes (between wheel spokes): key it out inside the wheels
    yy, xx = np.mgrid[0:h, 0:w]
    for (cx, cy, r) in WHEELS:
        inside = (xx - cx) ** 2 + (yy - cy) ** 2 < (r * 0.8) ** 2
        alpha[inside & (dist < 60)] = 0
    alpha = Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getbbox()
    return rgba.crop(bb), bb[:2]


def spin_blur(cel, cx, cy, r, steps=15, spread=22):
    """Rotational motion blur on a wheel disc (cel pixel coords)."""
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r))
    patch = cel.crop(box)
    acc = np.zeros((patch.size[1], patch.size[0], 4), np.float32)
    for k in range(steps):
        ang = (k / (steps - 1) - 0.5) * spread
        acc += np.asarray(patch.rotate(ang, resample=Image.BICUBIC)).astype(np.float32)
    blurred = Image.fromarray((acc / steps).astype(np.uint8), "RGBA")
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).ellipse([r * 0.08, r * 0.08, r * 1.92, r * 1.92], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    out = cel.copy()
    out.paste(blurred, box[:2], mask)
    return out


def flutter(cel, t, centers, nx=24, ny=12):
    """Mesh-warp the cel: cloth near each centre ripples in the wind (centres: x, y, radius, amplitude)."""
    w, h = cel.size

    def disp(x, y):
        dx = dy = 0.0
        for (cx, cy, r, amp) in centers:
            k = math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))
            ph = t * 19 + (cx - x) * 0.05  # waves travel backwards along the hem
            dx += k * amp * 0.6 * math.cos(ph)
            dy += k * amp * math.sin(ph)
        return dx, dy

    mesh = []
    for j in range(ny):
        for i in range(nx):
            x0, x1 = w * i / nx, w * (i + 1) / nx
            y0, y1 = h * j / ny, h * (j + 1) / ny
            quad = []
            for (x, y) in [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]:
                dx, dy = disp(x, y)
                quad += [x - dx, y - dy]
            mesh.append(((int(x0), int(y0), int(x1), int(y1)), quad))
    return cel.transform(cel.size, Image.MESH, mesh, resample=Image.BICUBIC)


def light_sweep(pose, rx0, lamp_off):
    """Warm street-lamp light washes across the rider as each lamp passes overhead; dark in between."""
    a = np.asarray(pose).astype(np.float32)
    w, h = pose.size
    xs = rx0 + np.arange(w)
    inten = np.zeros(w, np.float32)
    for x in range(400, STRIP, 520):
        lx = (x - lamp_off) % STRIP
        for xx in (lx, lx - STRIP):
            inten = np.maximum(inten, np.exp(-((xs - (xx + 60)) / 260.0) ** 2))
    vert = np.clip(1.15 - np.linspace(0, 1, h), 0.3, 1.0)  # light comes from above
    lit = inten[None, :] * vert[:, None]
    shade = 0.72 + 0.28 * lit  # between lamps the rider sinks into shadow
    a[..., :3] = a[..., :3] * shade[..., None] + lit[..., None] * np.array([115, 52, 16], np.float32)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------ world layers (tileable strips)
def far_city(seed=3):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (STRIP, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    blds = []
    x = 0
    while x < STRIP:
        w = rnd.randint(46, 120)
        h = rnd.randint(110, 330) if rnd.random() > 0.15 else rnd.randint(330, 420)
        col = rnd.choice(["#1b1838", "#221a44", "#2a1f4a", "#1a2240"])
        blds.append((x, w, h))
        d.rectangle([x, HORIZON - h, x + w - 4, HORIZON], fill=hx(col))
        for wy in range(HORIZON - h + 10, HORIZON - 6, 9):
            for wx in range(x + 5, x + w - 9, 8):
                if rnd.random() < 0.33:
                    c = rnd.choice(["#ffd58a", "#ffe9c2", "#7ff0ff", "#ffd58a"])
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=hx(c, rnd.randint(110, 240)))
        x += w + rnd.randint(0, 10)
    return img, blds


def palms_strip(seed=5):
    img = Image.new("RGBA", (STRIP, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, x in enumerate(range(140, STRIP, 520)):
        L.palm2d(d, x, WALL + 18, 470 + (i % 3) * 40, hx("#07060d"), lean=0.06 * (1 if i % 2 else -1), seed=seed + i)
    for x in range(400, STRIP, 520):  # street lamps between palms
        d.line([(x, WALL + 20), (x, WALL - 330), (x + 40, WALL - 345)], fill=hx("#0b0a12"), width=7)
        d.ellipse([x + 30, WALL - 352, x + 62, WALL - 338], fill=hx("#ffc27a"))
    return img


def lamp_glows(off):
    g = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(g)
    for x in range(400, STRIP, 520):
        sx = (x - off) % STRIP
        for xx in (sx, sx - STRIP):
            if -200 < xx < W + 200:
                d.ellipse([xx + 6, WALL - 380, xx + 86, WALL - 310], fill=(255, 170, 80))
                d.ellipse([xx - 120, ROAD + 30, xx + 220, ROAD + 120], fill=(120, 60, 20))
    return g.filter(ImageFilter.GaussianBlur(26))


def wrap(strip, off):
    off = int(off) % STRIP
    a = strip.crop((off, 0, min(STRIP, off + W), H))
    if a.size[0] < W:
        b = strip.crop((0, 0, W - a.size[0], H))
        c = Image.new("RGBA", (W, H))
        c.paste(a, (0, 0))
        c.paste(b, (a.size[0], 0))
        return c
    return a


# ------------------------------------------------------------------ render
def main():
    argv = sys.argv[1:]
    nframes = 72
    if "--frames" in argv:
        i = argv.index("--frames")
        nframes = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    args = argv
    rider_path = args[0] if args else os.path.join(ROOT, "story", "keyframes", "R1_rider_side.webp")
    out_dir = os.path.join(HERE, "frames")
    os.makedirs(out_dir, exist_ok=True)

    cel, (ox, oy) = cut_out(rider_path)
    # wheel centres for R1 in source-image pixels (measured), shifted into the cropped cel
    for (cx, cy, r) in WHEELS:
        cel = spin_blur(cel, cx - ox, cy - oy, r)
    scale = 560 / cel.size[1]
    cel = cel.resize((int(cel.size[0] * scale), 560), Image.LANCZOS)
    rx0 = int(W * 0.47 - cel.size[0] / 2)
    ry0 = (H - BAR_TOP - 22) - cel.size[1]
    hem = [((h_[0] - ox) * scale, (h_[1] - oy) * scale, h_[2] * scale, h_[3]) for h_ in HEM]
    tail = (rx0 + int((TAIL[0] - ox) * scale), ry0 + int((TAIL[1] - oy) * scale))
    head = (rx0 + int((HEAD[0] - ox) * scale), ry0 + int((HEAD[1] - oy) * scale))

    sky = L.gradient([(0, "#05061a"), (0.35, "#141a46"), (0.5, "#3a2a6c"), (0.52, "#5a2f74")], seed=21)
    sky = L.stars(sky, 220, seed=22, ymax=0.4)
    city, blds = far_city()
    palms = palms_strip()
    rnd = random.Random(9)
    streaks = [(rnd.randint(0, W), rnd.randint(BAR_TOP + 20, H - BAR_TOP - 20), rnd.randint(120, 420), rnd.random()) for _ in range(26)]

    for f in range(nframes):
        t = f / FPS
        beat = (t * BPM / 60) % 1.0
        pulse = math.exp(-beat * 5)  # kick on every beat
        frame = sky.copy()
        # far city + EQ caps
        c = wrap(city, f * 3)
        cd = ImageDraw.Draw(c)
        for i, (bx, bw, bh) in enumerate(blds):
            sx = (bx - f * 3) % STRIP
            for xx in (sx, sx - STRIP):
                if -bw < xx < W:
                    lvl = 0.35 + 0.65 * abs(math.sin(i * 1.7 + t * 2.1)) * (0.6 + 0.4 * pulse)
                    capc = "#ff4fd0" if i % 3 == 0 else "#4ff0ff"
                    cd.rectangle([xx, HORIZON - bh - 8 - int(26 * lvl), xx + bw - 4, HORIZON - bh - 2], fill=hx(capc, int(120 + 135 * lvl)))
        frame = Image.alpha_composite(frame, c)
        # sea with reflection of the city
        refl = c.crop((0, HORIZON - 420, W, HORIZON)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, WALL - HORIZON))
        refl = refl.filter(ImageFilter.GaussianBlur(3))
        sea = Image.new("RGBA", (W, WALL - HORIZON), hx("#0a0f2a"))
        sea = Image.alpha_composite(sea, Image.blend(Image.new("RGBA", sea.size, (0, 0, 0, 0)), refl, 0.55))
        sd = ImageDraw.Draw(sea)
        for k in range(60):
            yy = (k * 37 + f * 2) % sea.size[1]
            xx = (k * 211 - f * 3) % W
            sd.line([(xx, yy), (xx + 30 + k % 40, yy)], fill=(255, 255, 255, 40))
        frame.paste(sea, (0, HORIZON), sea)
        # sea wall + road
        d = ImageDraw.Draw(frame)
        d.rectangle([0, WALL, W, ROAD], fill=hx("#2a2636"))
        d.line([(0, WALL), (W, WALL)], fill=hx("#6c6488"), width=3)
        d.rectangle([0, ROAD, W, H], fill=hx("#15131d"))
        for k in range(0, W + 400, 300):  # far lane dashes, fast
            x = (k - f * 70) % (W + 400) - 200
            d.rectangle([x, ROAD + 70, x + 150, ROAD + 78], fill=hx("#e9dfc4", 200))
        # palms + lamps
        frame = Image.alpha_composite(frame, wrap(palms, f * 40))
        glow = lamp_glows((f * 40) % STRIP)
        # rider: ground shadow, then the cel animated "on twos" (new drawing every 2 frames, like hand-drawn anime)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([rx0 + 40, H - BAR_TOP - 40, rx0 + cel.size[0] - 30, H - BAR_TOP - 8], fill=(0, 0, 0, 150))
        frame = Image.alpha_composite(frame, sh.filter(ImageFilter.GaussianBlur(8)))
        fk = f // 2
        tk = fk * 2 / FPS
        bump = 1.6 * math.exp(-((tk % 1.3) * 9))  # road seam every 1.3 s
        pitch = 0.5 * math.sin(tk * 5.1) + 0.35 * math.sin(tk * 11.3) - 0.6 * bump
        jy = int(round(2.5 * math.sin(tk * 7.7) + 4 * bump + random.Random(fk).uniform(-1, 1)))
        pose = flutter(cel, tk, hem)
        pose = pose.rotate(pitch, resample=Image.BICUBIC, center=(pose.size[0] * 0.5, pose.size[1] * 0.95))
        pose = light_sweep(pose, rx0, (f * 40) % STRIP)
        frame.alpha_composite(pose, (rx0, ry0 + jy))
        # light: tail-light ember, headlight beam, lamp glows
        gd = ImageDraw.Draw(glow)
        gd.ellipse([tail[0] - 26, tail[1] - 18 + jy, tail[0] + 26, tail[1] + 18 + jy], fill=(255, 110, 30))
        gd.polygon([(head[0], head[1] + jy), (W + 200, head[1] - 120), (W + 200, head[1] + 260)], fill=(34, 40, 48))
        glow = glow.filter(ImageFilter.GaussianBlur(6))
        rgb = np.asarray(frame.convert("RGB")).astype(np.int32) + np.asarray(glow).astype(np.int32)
        frame = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
        # speed lines
        sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sld = ImageDraw.Draw(sl)
        for (x0, y0, ln, ph) in streaks:
            x = (x0 - f * (90 + ph * 80)) % (W + 600) - 300
            sld.line([(x, y0), (x + ln, y0)], fill=(200, 235, 255, int(40 + 70 * ph)), width=2)
        frame = Image.alpha_composite(frame, sl)
        # foreground barrier post whipping past once per second (motion-blurred, dark)
        fp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = W + 300 - ((f * 160 + 900) % (W + 900))
        ImageDraw.Draw(fp).rectangle([px, 0, px + 70, H], fill=(4, 3, 8, 245))
        frame = Image.alpha_composite(frame, fp.filter(ImageFilter.BoxBlur(14)))
        # camera: slow push-in, handheld drift, a small kick on every beat
        z = 1.0 + 0.07 * f / max(1, nframes - 1) + 0.008 * pulse
        sx_ = 5 * math.sin(t * 2.3) + 3 * math.sin(t * 5.9 + 1)
        sy_ = 4 * math.sin(t * 3.1 + 2) + 2 * math.sin(t * 7.3)
        rot = 0.35 * math.sin(t * 1.7)
        cx_, cy_ = W * 0.5, H * 0.58
        frame = frame.rotate(rot, resample=Image.BICUBIC, center=(cx_, cy_))
        frame = frame.transform((W, H), Image.AFFINE, (1 / z, 0, cx_ - cx_ / z + sx_, 0, 1 / z, cy_ - cy_ / z + sy_), resample=Image.BICUBIC)
        # film finish + letterbox
        out = L.film(frame, grain=0.06, halation=0.45, vignette=0.3, seed=f)
        od = ImageDraw.Draw(out)
        od.rectangle([0, 0, W, BAR_TOP], fill=(0, 0, 0))
        od.rectangle([0, H - BAR_TOP, W, H], fill=(0, 0, 0))
        out.save(os.path.join(out_dir, f"f{f:04d}.jpg"), quality=92)
        if f == nframes // 2:
            out.save(os.path.join(HERE, "s06_still.jpg"), quality=90)
    mp4 = os.path.join(HERE, "s06_test.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out_dir, "f%04d.jpg"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "28", "-vf", "scale=1920:1080", mp4], check=True)
    print(mp4)


if __name__ == "__main__":
    main()
