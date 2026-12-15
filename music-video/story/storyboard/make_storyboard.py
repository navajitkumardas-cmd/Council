"""LAST LIGHT — rough storyboard (pencil thumbnails).

Cheap on purpose: grey pencil on paper, colour ONLY for the light law
(gold = her / borrowed, orange = his own ember, blue = isolation).
Each panel is a short list of elements in PANELS. Edit, re-run, done.

Usage: python3 make_storyboard.py <out_dir>
"""
import math
import os
import random
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

PW, PH = 640, 360
PAPER = (238, 234, 224)
INK = (70, 70, 76)
SOFT = (150, 148, 145)
GOLD = (232, 170, 40)
EMBER = (235, 105, 30)
COLD = (90, 130, 190)
CAM = (200, 40, 40)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LIGHT = dict(gold=GOLD, ember=EMBER, cold=COLD)


def font(s, b=False):
    return ImageFont.truetype(FB if b else F, s)


class P:
    def __init__(self, seed):
        self.img = Image.new("RGB", (PW, PH), PAPER)
        self.d = ImageDraw.Draw(self.img, "RGBA")
        self.glow = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        self.g = ImageDraw.Draw(self.glow)
        self.r = random.Random(seed)

    def line(self, pts, c=INK, w=2):
        # pencil: draw twice with a tiny jitter
        for k in range(2):
            j = [(x + self.r.uniform(-0.8, 0.8), y + self.r.uniform(-0.8, 0.8)) for x, y in pts]
            self.d.line(j, fill=c + ((200,) if k == 0 else (120,)), width=w)

    def light(self, x, y, r, c, a=150):
        self.g.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))

    def done(self):
        g = self.glow.filter(ImageFilter.GaussianBlur(14))
        self.img.paste(g, (0, 0), g)
        return self.img


# ------------------------------------------------------------------ elements
def hz(p, y):
    p.line([(0, y), (PW, y)], SOFT, 1)


def city(p, base, n=14, hmin=30, hmax=120, seed=1, lit=None):
    r = random.Random(seed)
    x = -10
    while x < PW:
        w = r.uniform(25, 60)
        h = r.uniform(hmin, hmax)
        p.line([(x, base), (x, base - h), (x + w, base - h), (x + w, base)], SOFT, 1)
        for k in range(int(h // 18)):  # hatch
            yy = base - h + 6 + k * 18
            p.d.line([(x + 3, yy), (x + w - 3, yy + 4)], fill=SOFT + (60,), width=1)
        if lit and r.random() < 0.5:
            for k in range(r.randint(1, 4)):
                wx, wy = x + r.uniform(4, w - 8), base - r.uniform(8, h - 8)
                p.d.rectangle([wx, wy, wx + 5, wy + 6], fill=LIGHT[lit] + (230,))
        x += w + 4


def street(p, vp, near=320):
    vx, vy = vp
    for s in (-1, 1):
        p.line([(PW / 2 + s * near, PH), (vx + s * 14, vy)], INK, 2)
        p.line([(PW / 2 + s * (near + 260), PH), (vx + s * 30, vy - 70)], SOFT, 1)


def roof(p, y, x0=0, x1=PW):
    p.line([(x0, y), (x1, y)], INK, 3)
    for k in range(5):
        p.d.line([(x0, y + 12 + k * 14), (x1, y + 16 + k * 14)], fill=SOFT + (70,), width=1)


def man(p, x, y, h, pose="stand", facing="front", light=None, scarf="grey", side=-1, hand_on_chest=False, sparks=False):
    hr = h * 0.08
    c = INK
    sit = pose in ("sit", "eat")
    hip = (x, y - h * (0.28 if sit else 0.5))
    if pose == "fall":
        hip = (x, y - h * 0.5)
    neck = (hip[0] + (h * 0.05 if pose in ("run", "reach") else 0), hip[1] - h * 0.32)
    head = (neck[0], neck[1] - hr * 1.3)
    if light:
        if light in ("gold",):  # borrowed: only on one side
            p.light(x + side * h * 0.18, y - h * 0.55, h * 0.32, GOLD, 120)
        elif light == "ember":
            p.light(neck[0], neck[1] + h * 0.1, h * 0.09, EMBER, 220)
        elif light == "cold":
            p.light(x, y - h * 0.5, h * 0.45, COLD, 70)
    p.d.ellipse([head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr], outline=c + (230,), width=2)
    if facing == "front":
        p.d.point([(head[0] - hr * 0.35, head[1]), (head[0] + hr * 0.35, head[1])], fill=c)
    p.line([neck, hip], c, 3)
    # scarf
    sc = EMBER if scarf == "warm" else (SOFT if scarf == "grey" else (190, 140, 110))
    p.line([(neck[0] - hr, neck[1] - 2), (neck[0] + hr, neck[1] - 2), (neck[0] + hr * 2.2, neck[1] + hr * 1.4)], sc, 4)
    sh = (neck[0], neck[1] + h * 0.04)
    if pose == "fall":
        arms = [(-0.3, -0.25), (0.3, -0.3)]
        legs = [(-0.2, 0.35), (0.25, 0.3)]
    elif pose == "reach":
        arms = [(0.38, -0.08), (-0.1, 0.2)]
        legs = [(-0.15, 0.5), (0.18, 0.5)]
    elif pose == "run":
        arms = [(0.2, 0.05), (-0.2, 0.15)]
        legs = [(-0.25, 0.45), (0.25, 0.4)]
    elif pose == "open":
        arms = [(-0.2, 0.18), (0.2, 0.18)]
        legs = [(-0.1, 0.5), (0.1, 0.5)]
    elif sit:
        arms = [(-0.12, 0.2), (0.12, 0.2)] if pose == "sit" else [(-0.05, 0.08), (0.05, 0.08)]
        legs = [(0.25, 0.02), (0.28, 0.0)]
    else:
        arms = [(-0.1, 0.27), (0.1, 0.27)]
        legs = [(-0.08, 0.5), (0.08, 0.5)]
    if hand_on_chest:
        arms[0] = (0.0, 0.06)
    for ax, ay in arms:
        p.line([sh, (sh[0] + ax * h, sh[1] + ay * h)], c, 2)
    for lx, ly in legs:
        if sit:
            p.line([hip, (hip[0] + lx * h, hip[1]), (hip[0] + lx * h, hip[1] + h * 0.28)], c, 2)
        else:
            p.line([hip, (hip[0] + lx * h, hip[1] + ly * h)], c, 2)
    if sparks:
        for k in range(3):
            a = k * 2.1
            sx, sy = sh[0] - 0.12 * h + math.cos(a) * h * 0.06, sh[1] + 0.12 * h + math.sin(a) * h * 0.06
            p.d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(240, 200, 120, 230))


def her(p, x, y, h, a=1.0, glow=True):
    hr = h * 0.08
    neck = (x, y - h * 0.82)
    head = (x, neck[1] - hr * 1.3)
    if glow:
        p.light(x, y - h * 0.5, h * 0.5 * a, GOLD, int(170 * a))
    c = GOLD
    al = int(255 * a)
    style = dict(fill=c + (al,), width=2)
    if a >= 0.3:
        p.d.ellipse([head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr], outline=c + (al,), width=2)
        p.d.line([(head[0] + hr * 0.6, head[1] - hr * 0.5), (head[0] + hr * 2.4, head[1] + hr * 1.2)], **style)  # hair in wind
        p.d.line([(head[0] + hr * 0.4, head[1]), (head[0] + hr * 2.2, head[1] + hr * 2.4)], **style)
        coat = [neck, (x - h * 0.17, y), (x + h * 0.2, y), neck]
        if a < 0.8:  # dissolving hem: dashed
            for i in range(len(coat) - 1):
                (x0, y0), (x1, y1) = coat[i], coat[i + 1]
                for k in range(8):
                    if k % 2 == 0:
                        p.d.line([(x0 + (x1 - x0) * k / 8, y0 + (y1 - y0) * k / 8), (x0 + (x1 - x0) * (k + 1) / 8, y0 + (y1 - y0) * (k + 1) / 8)], **style)
        else:
            p.d.line(coat, **style)
    else:  # outline only
        p.d.ellipse([head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr], outline=c + (al,), width=1)
        p.d.line([neck, (x, y)], fill=c + (al,), width=1)


def hush(p, x, y, h, a=1.0):
    pts = [(x - h * 0.08, y - h), (x + h * 0.08, y - h), (x + h * 0.22, y - h * 0.72), (x + h * 0.25, y), (x - h * 0.25, y), (x - h * 0.22, y - h * 0.72)]
    p.d.polygon(pts, fill=(40, 40, 48, int(200 * a)))
    p.d.line([(x, y - h * 0.95), (x + 3, y - h * 0.88), (x - 2, y - h * 0.8)], fill=(255, 255, 255, int(220 * a)), width=1)


def arrow(p, x0, y0, x1, y1, label=None):
    p.d.line([(x0, y0), (x1, y1)], fill=CAM + (220,), width=3)
    a = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        p.d.line([(x1, y1), (x1 - 14 * math.cos(a + s * 0.5), y1 - 14 * math.sin(a + s * 0.5))], fill=CAM + (220,), width=3)
    if label:
        p.d.text((x0 + 4, y0 - 18), label, font=font(13, True), fill=CAM)


def note(p, x, y, t, c=INK):
    p.d.text((x, y), t, font=font(13), fill=c + (230,))


def petal(p, x, y, s=7):
    p.light(x, y, 18, GOLD, 170)
    p.d.polygon([(x - s, y), (x, y - s * 0.6), (x + s, y), (x, y + s * 0.6)], fill=GOLD + (255,))


def lantern(p, x, y, cracked=False):
    p.light(x, y, 30, GOLD, 200)
    p.d.rectangle([x - 9, y - 14, x + 9, y + 12], outline=INK + (230,), width=2)
    if cracked:
        p.d.line([(x - 9, y + 8), (x - 2, y - 2), (x - 6, y - 10)], fill=INK, width=2)


def scribbles(p, x0, y0, x1, y1):
    r = random.Random(3)
    pts = [(x0, y0)]
    for k in range(18):
        t = (k + 1) / 18
        pts.append((x0 + (x1 - x0) * t + r.uniform(-22, 22), y0 + (y1 - y0) * t + r.uniform(-22, 22)))
    p.d.line(pts, fill=(240, 200, 120, 230), width=2)


def step(p, x, y, w=60):
    p.light(x, y, 30, GOLD, 120)
    p.d.rectangle([x - w / 2, y - 6, x + w / 2, y + 6], outline=GOLD + (255,), width=2)


def eye(p, light=GOLD):
    p.line([(120, 190), (260, 130), (420, 130), (540, 185), (420, 240), (250, 245), (120, 190)], INK, 3)
    p.d.ellipse([270, 125, 390, 245], outline=INK, width=3)
    p.light(330, 185, 40, light, 220)
    p.d.ellipse([310, 165, 350, 205], fill=INK + (255,))


def hand_cu(p, open_=True, x=320, y=230):
    if open_:
        p.line([(x - 150, y + 40), (x + 120, y + 30), (x + 150, y - 10)], INK, 3)
        for k in range(4):
            p.line([(x + 20 + k * 30, y + 10), (x + 30 + k * 32, y - 50 - k * 4)], INK, 3)
    else:
        p.d.ellipse([x - 70, y - 60, x + 70, y + 40], outline=INK, width=3)
        for k in range(3):
            p.d.line([(x - 50 + k * 40, y - 50), (x - 40 + k * 40, y + 20)], fill=INK, width=2)


def face_cu(p, light=None, side=-1, breath=False):
    if light == "gold":
        p.light(320 + side * 120, 180, 150, GOLD, 120)
    if light == "cold":
        p.light(320, 180, 220, COLD, 80)
    p.d.ellipse([220, 50, 420, 320], outline=INK, width=3)
    for s in (-1, 1):
        p.d.line([(320 + s * 50 - 20, 170), (320 + s * 50 + 20, 170)], fill=INK, width=3)
    p.d.line([(300, 250), (340, 250)], fill=INK, width=2)
    if breath:
        for k in range(3):
            p.d.ellipse([350 + k * 25, 245 - k * 8, 380 + k * 30, 270 - k * 8], outline=COLD + (150,), width=2)


# ------------------------------------------------------------------ panels
# (id, section, dur, framing, beat, list of (fn, args, kwargs))
def E(fn, *a, **k):
    return (fn, a, k)


PANELS = [
    ("1", "BEFORE", 5, "EWS · slow push in", "Grey unlit city; nothing lit.",
     [E(hz, 150), E(city, 260, seed=1), E(city, 330, hmin=50, hmax=150, seed=2), E(arrow, 250, 60, 320, 110, "push")]),
    ("2", "BEFORE", 5, "WS · static · RHYME A", "Alone on the ledge; a Hush in the window behind.",
     [E(city, 230, seed=3), E(roof, 260), E(man, 330, 260, 110, "sit", "back"), E(hush, 120, 150, 50, 0.5),
      E(note, 80, 160, "Hush in window")]),
    ("3", "BEFORE", 5, "MCU · static", "Flat face; flicks a loose spark, one hand.",
     [E(face_cu), E(note, 440, 300, "spark, one hand")]),
    ("4", "MESMERIZED", 5, "WS · slow push · RHYME D", "Across the gap, her gold light comes on.",
     [E(roof, 280, 0, 280), E(roof, 230, 380, 640), E(man, 180, 280, 90, "sit", "back"), E(her, 500, 230, 90),
      E(note, 300, 300, "drop between roofs"), E(arrow, 40, 40, 110, 80, "push")]),
    ("5", "MESMERIZED", 4, "ECU · eye", "Her gold reflected in his iris.", [E(eye)]),
    ("6", "MESMERIZED", 4, "MS · tilt up", "He stands; gold rim on her side only.",
     [E(man, 300, 340, 260, "stand", "front", "gold", side=1), E(note, 470, 150, "her →"), E(arrow, 580, 300, 580, 120, "tilt")]),
    ("7", "MESMERIZED", 5, "WS · static", "Windows turn gold where she walks.",
     [E(city, 300, hmin=60, hmax=200, seed=5, lit="gold"), E(her, 420, 330, 70), E(note, 30, 20, "rows light up, L→R")]),
    ("8", "MESMERIZED", 6, "MS · tracking", "He follows her light across roofs, one hand in pocket.",
     [E(roof, 300, 0, 260), E(roof, 280, 330, 640), E(man, 290, 250, 150, "run", "right", "gold", side=1), E(her, 600, 280, 80, 0.9),
      E(arrow, 60, 40, 220, 40, "track →")]),
    ("9", "MESMERIZED", 3, "CU · his POV", "Her hand trails a railing, leaving a glowing line.",
     [E(lambda p: (p.line([(40, 260), (600, 200)], INK, 4), p.light(380, 225, 60, GOLD, 180), p.d.line([(40, 262), (380, 228)], fill=GOLD + (255,), width=5)))]),
    ("10", "MESMERIZED", 3, "WS", "Two roofs, the drop between; she smiles, he freezes.",
     [E(roof, 260, 0, 270), E(roof, 260, 370, 640), E(man, 200, 260, 110, "stand", "right", "gold", side=1), E(her, 450, 260, 110),
      E(note, 280, 300, "drop"), E(note, 420, 120, "small smile")]),
    ("11", "REALIZING", 3, "ECU · RHYME B", "Her light falls on his chest; he lays his palm over it.",
     [E(lambda p: (p.light(260, 200, 90, GOLD, 200), p.line([(120, 60), (180, 330)], INK, 3), p.line([(520, 60), (470, 330)], INK, 3))),
      E(hand_cu, True, 300, 230), E(note, 20, 20, "← light from frame-left")]),
    ("12", "REALIZING", 3, "MCU", "Palms toward her lit; backs of hands grey. Unsure smile.",
     [E(man, 320, 380, 330, "open", "front", "gold", side=-1), E(note, 40, 40, "← her")]),
    ("13", "REALIZING", 4, "MS · RHYME E", "His reflection lit only on her side.",
     [E(lambda p: p.d.rectangle([340, 40, 600, 330], outline=INK + (220,), width=3)), E(man, 200, 340, 250, "stand", "right"),
      E(man, 470, 330, 230, "stand", "left", "gold", side=-1), E(note, 360, 45, "dark window")]),
    ("14", "LIMERENCE", 6, "EWS · crane up", "City blooms gold; loose shoulders, palms toward her.",
     [E(city, 320, hmin=60, hmax=200, seed=7, lit="gold"), E(her, 520, 200, 60), E(man, 250, 330, 90, "open", "back", "gold", side=1),
      E(arrow, 40, 330, 40, 220, "crane up")]),
    ("15", "LIMERENCE", 5, "MS · orbit", "He circles her light, juggling sparks one-handed.",
     [E(her, 380, 320, 210), E(man, 190, 330, 200, "stand", "right", "gold", side=1, sparks=True),
      E(lambda p: p.d.arc([60, 250, 580, 350], 0, 180, fill=CAM + (200,), width=3)), E(note, 480, 330, "orbit", CAM)]),
    ("16", "LIMERENCE", 6, "WS", "Gold steps appear on her glance; he sits and daydreams.",
     [E(roof, 320, 0, 250), E(roof, 120, 420, 640), E(step, 290, 280), E(step, 340, 240), E(step, 390, 200), E(step, 440, 160),
      E(man, 300, 274, 90, "sit", "right", "gold", side=1), E(her, 540, 120, 70)]),
    ("17", "LIMERENCE", 5, "CU", "Face fully gold, lit from one side only.", [E(face_cu, "gold", 1)]),
    ("18", "LIMERENCE", 8, "EWS · pull back", "Two lights: hers bright, his only a reflection.",
     [E(city, 300, hmin=40, hmax=160, seed=9), E(her, 440, 200, 40), E(lambda p: p.light(220, 250, 14, GOLD, 80)),
      E(arrow, 320, 40, 220, 20, "pull back")]),
    ("19", "WAITING", 6, "WS · locked off", "She looks down; a gold step forms at his feet; he doesn't move.",
     [E(street, (320, 120)), E(her, 320, 130, 50, 0.75), E(man, 320, 340, 150, "stand", "back", "gold", side=0),
      E(step, 320, 300, 90), E(note, 400, 290, "step fades after 2s")]),
    ("20", "WAITING", 6, "WS · time-lapse", "Lights cycle, clouds race; he juggles sparks; gold drains.",
     [E(street, (320, 120)), E(her, 320, 130, 50, 0.7), E(man, 320, 340, 150, "stand", "back", sparks=True),
      E(note, 20, 20, "lamps on/off · clouds race")]),
    ("21", "WAITING", 5, "MS", "She half-turns and pauses — still waiting.",
     [E(her, 330, 340, 280, 0.7), E(note, 40, 40, "half-turn, pause")]),
    ("22", "WAITING", 6, "MS · handheld", "Panic run uphill; verticals warp; arrives breathless.",
     [E(street, (320, 100)), E(man, 320, 330, 200, "run", "back"), E(her, 330, 120, 50, 0.7),
      E(lambda p: [p.line([(x, 0), (x + 30, PH)], SOFT, 1) for x in (60, 580)]), E(note, 20, 20, "handheld · warp")]),
    ("23", "THE MISTAKE", 6, "MS · speed-ramp", "Her lantern held in both hands; his one hand + sparks; tangled words; it cracks.",
     [E(man, 190, 340, 260, "reach", "right", sparks=True), E(her, 470, 340, 260, 0.7), E(lantern, 340, 200, True),
      E(scribbles, 230, 140, 330, 200), E(note, 200, 40, "tangled words"), E(note, 250, 300, "cracks start his side")]),
    ("23b", "THE MISTAKE", 3, "MS", "She steps back, shields her light; sad, not angry; leaves unhurried.",
     [E(her, 400, 340, 260, 0.45), E(lambda p: p.light(400, 200, 25, GOLD, 220)), E(arrow, 430, 300, 600, 300, "exits")]),
    ("24", "THE MISTAKE", 3, "ECU · RHYME C", "Clenched hand: sparks turn to grey ash.",
     [E(hand_cu, False), E(lambda p: [p.d.ellipse([300 + k * 18, 290 + (k % 2) * 10, 306 + k * 18, 296 + (k % 2) * 10], fill=SOFT) for k in range(5)])]),
    ("25a", "THE FALL", 2, "WS · speed-ramp", "The street cracks under him.",
     [E(street, (320, 100)), E(man, 320, 300, 140, "stand", "back"), E(lambda p: p.line([(200, 330), (300, 290), (280, 260), (380, 240)], INK, 4))]),
    ("25b", "THE FALL", 2, "MS", "Floors rush past.",
     [E(lambda p: [p.line([(0, y), (PW, y + 10)], SOFT, 3) for y in range(20, PH, 40)]), E(man, 320, 280, 160, "fall", "front"),
      E(arrow, 600, 40, 600, 300, "↓")]),
    ("25c", "THE FALL", 2, "WS", "He falls in silhouette into the dark.",
     [E(lambda p: p.d.rectangle([0, 0, PW, PH], fill=(40, 40, 48, 170))), E(man, 320, 260, 90, "fall", "back")]),
    ("26", "THE FALL", 4, "EWS · from below", "The Hush rise with his silhouette.",
     [E(lambda p: [hush(p, 40 + k * 60, 340 - (k % 3) * 20, 110 + (k % 4) * 15) for k in range(11)]), E(man, 320, 120, 60, "fall", "front")]),
    ("27", "ISOLATION", 8, "WS · locked off", "Underpass; he sits; the Hush sit around him, just there.",
     [E(lambda p: p.d.arc([60, 40, 580, 560], 180, 360, fill=INK + (220,), width=4)), E(man, 320, 320, 120, "sit", "front", "cold"),
      E(lambda p: [hush(p, x, 330, 90) for x in (120, 200, 460, 540)])]),
    ("28", "ISOLATION", 6, "CU · locked off", "Cold blue face, no rim light, breath vapour.", [E(face_cu, "cold", 0, True)]),
    ("29", "ISOLATION", 6, "WS", "Her outline passes and dissolves into one petal; he closes his coat over it.",
     [E(man, 200, 330, 150, "sit", "front", "cold"), E(her, 420, 330, 200, 0.2, False), E(petal, 230, 250),
      E(arrow, 470, 120, 300, 230, "petal drifts")]),
    ("30", "LIVING", 6, "MS · locked off · RHYME B", "His own hand on his chest: a coin-sized ember, gutters, relights.",
     [E(lambda p: p.d.rectangle([0, 0, PW, PH], fill=(40, 40, 50, 120))), E(man, 320, 360, 300, "stand", "front", "ember", hand_on_chest=True),
      E(note, 420, 120, "tiny · flickers out · relights")]),
    ("31", "LIVING", 6, "WS · track · RHYME E", "Walks through the Hush; puddle reflection lit by his ember; scarf warms at one end.",
     [E(lambda p: [hush(p, x, 280, 100) for x in (80, 160, 470, 560)]), E(man, 320, 280, 140, "stand", "front", "ember", scarf="part"),
      E(lambda p: (p.d.ellipse([240, 290, 400, 330], outline=SOFT, width=2), p.light(320, 310, 10, EMBER, 200))), E(arrow, 300, 30, 360, 30, "track")]),
    ("32", "LIVING", 8, "WS · static · RHYMES A, D", "Same roof as #2; eats bread with both hands; glances at her dark roof; ember dips.",
     [E(roof, 260, 0, 380), E(roof, 230, 440, 640), E(man, 300, 260, 110, "eat", "back", "ember", scarf="part"),
      E(note, 470, 200, "her roof: dark"), E(hush, 600, 300, 40, 0.6), E(hush, 20, 300, 40, 0.6)]),
    ("33", "PEACE → SMALL JOY", 10, "EWS · locked off · RHYME A", "Hill over the sea, cool dawn; alone; last 3s a small sway, faint smile.",
     [E(hz, 170), E(lambda p: p.d.rectangle([0, 170, PW, 230], fill=COLD + (40,))),
      E(lambda p: p.line([(0, 300), (200, 270), (420, 275), (PW, 300)], INK, 3)), E(man, 320, 275, 90, "sit", "back", "ember", scarf="part"),
      E(hush, 600, 280, 30, 0.5), E(note, 380, 220, "sway, hum (last 3s)")]),
    ("34", "LETTING GO", 6, "CU · RHYME C", "Petal in his open palm, both hands, beside his ember. He doesn't close his hand.",
     [E(hand_cu, True), E(petal, 360, 205), E(lambda p: p.light(240, 120, 20, EMBER, 220)), E(note, 30, 30, "open palm · both hands")]),
    ("35", "LETTING GO", 9, "EWS · hold", "Cool dawn, no sun; the petal flies out to sea; hand open on knee; title last 3s.",
     [E(hz, 170), E(lambda p: p.d.rectangle([0, 170, PW, 230], fill=COLD + (40,))),
      E(lambda p: p.line([(0, 300), (200, 270), (420, 275), (PW, 300)], INK, 3)), E(man, 300, 275, 90, "sit", "back", "ember", scarf="part"),
      E(petal, 480, 140, 5), E(arrow, 360, 200, 470, 145, "wind"), E(hush, 40, 285, 30, 0.5), E(hush, 590, 285, 30, 0.5),
      E(note, 230, 320, "LAST LIGHT — after the petal is gone")]),
]

SECTION_COL = {"BEFORE": (120, 120, 120), "MESMERIZED": GOLD, "REALIZING": GOLD, "LIMERENCE": GOLD, "WAITING": (180, 150, 90),
               "THE MISTAKE": (190, 80, 60), "THE FALL": (90, 90, 100), "ISOLATION": COLD, "LIVING": EMBER,
               "PEACE → SMALL JOY": EMBER, "LETTING GO": EMBER}


def render_panel(spec):
    pid, sec, dur, framing, beat, els = spec
    p = P(pid)
    for fn, a, k in els:
        fn(p, *a, **k)
    img = p.done()
    card = Image.new("RGB", (PW, PH + 74), (250, 248, 242))
    card.paste(img, (0, 0))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, PW - 1, PH - 1], outline=(40, 40, 40), width=2)
    d.rectangle([0, PH, 10, PH + 74], fill=SECTION_COL.get(sec, INK))
    d.text((18, PH + 6), f"#{pid}  ·  {framing}  ·  {dur}s", font=font(16, True), fill=(30, 30, 30))
    d.text((18, PH + 28), sec, font=font(13, True), fill=SECTION_COL.get(sec, INK))
    d.text((18, PH + 48), beat[:92], font=font(13), fill=(60, 60, 60))
    return card


def sheet(cards, cols, title):
    cw, ch = cards[0].size
    rows = math.ceil(len(cards) / cols)
    out = Image.new("RGB", (cols * cw + (cols + 1) * 16, rows * ch + (rows + 1) * 16 + 50), (225, 222, 214))
    ImageDraw.Draw(out).text((16, 12), title, font=font(26, True), fill=(30, 30, 30))
    for i, c in enumerate(cards):
        out.paste(c, (16 + (i % cols) * (cw + 16), 66 + (i // cols) * (ch + 16)))
    return out


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(os.path.join(out, "panels"), exist_ok=True)
    cards = []
    for spec in PANELS:
        c = render_panel(spec)
        pid = spec[0]
        num = re.match(r"\d+", pid).group()
        c.save(os.path.join(out, "panels", f"{int(num):03d}{pid[len(num):]}.png"))
        cards.append((spec, c))
    acts = [("Act 1 — Before · Mesmerized · Realizing (0:00–0:55)", ["BEFORE", "MESMERIZED", "REALIZING"]),
            ("Act 2 — Limerence · Waiting (0:55–1:48)", ["LIMERENCE", "WAITING"]),
            ("Act 3 — The Mistake · The Fall · Isolation (1:48–2:30)", ["THE MISTAKE", "THE FALL", "ISOLATION"]),
            ("Act 4 — Living · Peace · Letting go (2:30–3:15)", ["LIVING", "PEACE → SMALL JOY", "LETTING GO"])]
    for i, (title, secs) in enumerate(acts, 1):
        cs = [c for s, c in cards if s[1] in secs]
        sheet(cs, 4, "LAST LIGHT · STORYBOARD v1 · " + title).save(os.path.join(out, f"act{i}.jpg"), quality=85)
    total = sum(s[2] for s, _ in cards)
    print(f"{len(cards)} panels, {total}s")
