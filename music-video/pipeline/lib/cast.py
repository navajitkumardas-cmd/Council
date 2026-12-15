"""Stage 3 review — cast sheet: every fighter front / back / side + action poses,
lined up at the canonical heights, plus the drone and the Hush."""
from PIL import Image, ImageDraw, ImageFont

from .core import Cam, Frame, rgba
from .rig import HEIGHT, POSES, SIG, Light, drone, fighter, hush_figure, pose_at

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ACTION = dict(kai="punch_ground", noor="blade", vex="land", rin="cast", maya="arms_open")


def cast_sheet(path):
    Wd, Hd = 2400, 1500
    fr = Frame(Image.new("RGB", (Wd, Hd), (24, 28, 40)))
    d = fr.d
    for y in range(0, Hd, 4):  # subtle backdrop gradient
        d.line([(0, y), (Wd, y)], fill=rgba((24 + y // 60, 28 + y // 70, 40 + y // 40)))
    cam = Cam(Wd / 2, Hd / 2, 1.0)
    cam.p = lambda x, y, d_=1.0: (x, y)
    cam.l = lambda v, d_=1.0: v
    cam.box = lambda x0, y0, x1, y1, d_=1.0: [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]
    cam.pts = lambda seq, d_=1.0: [(x, y) for x, y in seq]
    light = Light((-0.6, -0.7), "#FFD2A0", "#2A3552")
    f = ImageFont.truetype(FONT, 28)
    fs = ImageFont.truetype(FONT, 18)
    order = ["kai", "noor", "vex", "rin", "maya"]
    scale = 2.3
    ground = 620
    # height chart lines
    for cm in (160, 170, 180, 190):
        y = ground - cm * scale
        d.line([(40, y), (Wd - 40, y)], fill=(255, 255, 255, 35), width=1)
        d.text((48, y - 22), f"{cm} cm", font=fs, fill=(200, 200, 210))
    x = 170
    for who in order:
        h = HEIGHT[who] * scale
        for facing in ("front", "right", "back"):
            a = dict(who=who, x=x, y=ground, h=h, facing=facing, pose=pose_at("stand", 0), power=0.4)
            neck = fighter(fr, cam, 0.3, a, light)
            if neck and facing != "front":
                from .rig import scarf
                scarf(fr, cam, 0.3, neck, h, wind=1 if facing == "back" else -1, light=light)
            x += 112
        d.text((x - 330, ground + 30), who.upper(), font=f, fill=SIG[who])
        d.text((x - 330, ground + 66), f"{HEIGHT[who]} cm · front / side / back", font=fs, fill=(200, 200, 210))
        x += 130
    # action poses row
    ground2 = 1330
    x = 260
    for who in order:
        h = HEIGHT[who] * 2.1
        a = dict(who=who, x=x, y=ground2, h=h, facing="front" if who != "kai" else "right", pose=pose_at(ACTION[who], 0), power=1.0)
        neck = fighter(fr, cam, 0.6, a, light)
        if neck:
            from .rig import scarf
            scarf(fr, cam, 0.6, neck, h, wind=-1, light=light)
        d.text((x - 80, ground2 + 30), f"{who.upper()} · {ACTION[who]}", font=fs, fill=SIG[who])
        x += 380
    drone(fr, cam, 0.0, 1650, 1200, 40)
    d.text((1580, 1270), "EMBER (drone)", font=fs, fill=SIG["rin"])
    for i in range(3):
        hush_figure(fr, cam, 0.2 * i, 1950 + i * 130, ground2, 380 - i * 30, i)
    d.text((1900, ground2 + 30), "THE HUSH", font=fs, fill=(232, 230, 240))
    d.text((40, 20), "LAST LIGHT — CAST SHEET (procedural rig v1)", font=f, fill=(255, 255, 255))
    fr.finish().save(path, quality=92)
