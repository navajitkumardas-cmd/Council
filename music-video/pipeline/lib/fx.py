"""Stage 4 — procedural effects. Every effect is a pure function of local time,
seeded, so any frame can be rendered on its own (and in parallel)."""
import math

from .core import clamp, ease, ease_out, lerp, mix, mul, rgba, rng
from .rig import SIG


def _t(lt, p):
    return (lt - p.get("start", 0.0)) / max(1e-6, p.get("dur", 1.0))


def embers(fr, cam, lt, p):
    r = rng("embers", p.get("seed", 0))
    x0, y0, x1, y1 = p.get("area", (-200, -100, 1480, 820))
    col = p.get("color", "#FF8A3D")
    d = p.get("d", 1.0)
    sp = p.get("speed", 40)
    for _ in range(p.get("n", 40)):
        bx, by = r.uniform(x0, x1), r.uniform(y0, y1)
        k = r.uniform(0.6, 1.4)
        y = y1 - ((y1 - by) + lt * sp * k) % (y1 - y0)
        x = bx + math.sin(lt * r.uniform(1, 3) + r.random() * 6) * 14 + lt * p.get("drift", 6) * k
        s = r.uniform(1.2, 3.2)
        fl = 0.6 + 0.4 * math.sin(lt * 9 * k + bx)
        fr.d.ellipse(cam.box(x - s, y - s, x + s, y + s, d), fill=rgba(mix(col, "#FFE0A0", r.random() * 0.5), 230 * fl))


def ash(fr, cam, lt, p):
    r = rng("ash", p.get("seed", 0))
    k = clamp(_t(lt, p) * 3)
    for _ in range(p.get("n", 90)):
        x = r.uniform(-200, 1480) + math.sin(lt * 1.3 + r.random() * 6) * 30
        y = (r.uniform(-200, 800) + lt * r.uniform(20, 60)) % 1000 - 150
        s = r.uniform(1.5, 4)
        fr.d.ellipse(cam.box(x - s, y - s * 0.6, x + s, y + s * 0.6), fill=rgba(p.get("color", "#D8D0C8"), 190 * k))


def smoke(fr, cam, lt, p):
    r = rng("smoke", p.get("seed", 0))
    d = p.get("d", 1.0)
    col = p.get("color", "#2A3552")
    for _ in range(p.get("n", 10)):
        rr = r.uniform(120, 300)
        x = (r.uniform(-400, 1700) + lt * r.uniform(6, 30) * p.get("dir", 1)) % 2200 - 400
        y = p.get("y", 600) + r.uniform(-80, 80) + math.sin(lt * 0.4 + r.random() * 6) * 20
        fr.d.ellipse(cam.box(x - rr, y - rr * 0.42, x + rr, y + rr * 0.42, d), fill=rgba(col, p.get("alpha", 80)))


def fire_wave(fr, cam, lt, p):
    k = _t(lt, p)
    if k <= 0:
        return
    k = clamp(k)
    e = ease_out(k)
    x, y = p["x"], p["y"]
    R = lerp(30, p.get("r", 900), e)
    gold = p.get("gold", False)
    c1 = SIG["kai"]
    c2 = SIG["maya"] if gold else "#FFC07A"
    fade = 1 - clamp((k - 0.6) / 0.4)
    r = rng("fire", int(lt * 12))
    # body: flattened half-ring heading toward camera / downhill
    rim = []
    for i in range(41):
        a = math.pi * i / 40
        wob = 1 + 0.14 * math.sin(i * 1.9 + lt * 11)
        rim.append((x + math.cos(a) * R * 1.45 * wob, y + math.sin(a) * R * 0.42 * wob))
    inner = [(x + (px - x) * 0.55, y + (py - y) * 0.55) for px, py in reversed(rim)]
    fr.d.polygon(cam.pts(rim + inner), fill=rgba(c1, 220 * fade))
    # flame tongues along the rim
    for i in range(0, 41, 2):
        px, py = rim[i]
        hgt = R * 0.18 * (0.6 + 0.8 * r.random())
        w = R * 0.05
        fr.d.polygon(cam.pts([(px - w, py), (px + w, py), (px + w * 0.3 + r.uniform(-w, w), py - hgt)]), fill=rgba(c2, 230 * fade))
    fr.glpoly(cam, rim + inner, c1, 1.1 * fade)
    fr.gl(cam, x, y, R * 0.9, c2, 0.8 * fade)
    if k < 0.15:
        fr.flash = max(fr.flash, 1 - k / 0.15)


def wind_swirl(fr, cam, lt, p):
    k = clamp(_t(lt, p))
    if k <= 0:
        return
    x, y = p["x"], p["y"]
    for i in range(7):
        rr = lerp(40, p.get("r", 260), ease_out(k)) * (0.5 + i * 0.12)
        a0 = lt * 260 + i * 50
        fr.d.arc(cam.box(x - rr, y - rr * 0.3, x + rr, y + rr * 0.3), a0, a0 + 110,
                 fill=rgba(mix(SIG["vex"], "#E0FFFA", i / 7), 220 * (1 - k * 0.6)), width=max(2, int(cam.l(4))))
    fr.gl(cam, x, y, p.get("r", 260) * ease(k), SIG["vex"], 0.6 * (1 - k * 0.5))


def tornado(fr, cam, lt, p):
    k = clamp(_t(lt, p))
    if k <= 0:
        return
    x, y, hgt = p["x"], p["y"], p.get("h", 420)
    for i in range(18):
        yy = y - i * hgt / 18
        rr = (30 + i * 12) * ease(k * 1.5)
        a0 = lt * 520 + i * 37
        sway = math.sin(lt * 3 + i * 0.3) * i * 2
        fr.d.arc(cam.box(x + sway - rr, yy - rr * 0.22, x + sway + rr, yy + rr * 0.22), a0, a0 + 210,
                 fill=rgba(mix(SIG["vex"], "#E8FFFC", (i % 3) / 3), 235), width=max(2, int(cam.l(5))))
    fr.gl(cam, x, y - hgt / 2, hgt * 0.7, SIG["vex"], 0.7 * ease(k))
    r = rng("debris", 3)
    for j in range(24):  # debris
        a = lt * r.uniform(3, 6) + r.random() * 6
        rr = r.uniform(60, 220)
        yy = y - r.uniform(0, hgt)
        fr.d.rectangle(cam.box(x + math.cos(a) * rr - 3, yy - 2, x + math.cos(a) * rr + 3, yy + 2), fill=rgba("#C8D8D4", 200))


def net(fr, cam, lt, p):
    k = clamp(_t(lt, p))
    if k <= 0:
        return
    x0, y0, x1, y1 = p["x0"], p["y0"], p["x1"], p["y1"]
    e = ease_out(k)
    tx, ty = lerp(x0, x1, e), lerp(y0, y1, e)
    spread = p.get("spread", 160) * e
    rays = 7
    ends = []
    for i in range(rays):
        f = i / (rays - 1) - 0.5
        ends.append((tx, ty + f * spread * 2))
        fr.d.line(cam.pts([(x0, y0), ends[-1]]), fill=rgba(SIG["rin"], 220), width=max(1, int(cam.l(2))))
    for j in range(1, 5):
        q = j / 5
        seg = [(lerp(x0, ex, q), lerp(y0, ey, q)) for ex, ey in ends]
        fr.d.line(cam.pts(seg), fill=rgba("#BFF6FF", 200), width=max(1, int(cam.l(2))))
    fr.glline(cam, [(x0, y0), (tx, ty)], SIG["rin"], 60, 0.9)
    fr.gl(cam, tx, ty, spread * 1.2, SIG["rin"], 0.5)


def shield(fr, cam, lt, p):
    k = clamp(_t(lt, p))
    if k <= 0:
        return
    x, y, r = p["x"], p["y"], p.get("r", 170) * ease_out(k)
    hit = p.get("hit")
    pulse = 1.0 + (0.6 * max(0, 1 - abs(lt - hit) * 4) if hit is not None else 0)
    fr.d.arc(cam.box(x - r * 0.5, y - r, x + r * 0.5, y + r), -75, 75, fill=rgba(SIG["maya"], 240), width=max(2, int(cam.l(9))))
    for i in range(6):
        a = math.radians(-60 + i * 24)
        fr.d.line(cam.pts([(x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.75), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r)]),
                  fill=rgba("#FFF2C8", 200), width=max(1, int(cam.l(2))))
    fr.gl(cam, x + r * 0.3, y, r * 1.1, SIG["maya"], 0.8 * pulse)


def gold_glow(fr, cam, lt, p):
    k = clamp(_t(lt, p))
    if k <= 0:
        return
    x, y = p["x"], p["y"]
    rr = p.get("r", 30) * ease(k)
    fr.gl(cam, x, y, rr * 4, SIG["maya"], ease(k))
    fr.d.ellipse(cam.box(x - rr * 0.35, y - rr * 0.35, x + rr * 0.35, y + rr * 0.35), fill=rgba("#FFF2C8", 255 * ease(k)))


def gold_dome(fr, cam, lt, p):
    k = _t(lt, p)
    if k <= 0:
        return
    k = clamp(k)
    x, y = p["x"], p["y"]
    R = lerp(20, p.get("r", 1400), ease_out(k))
    fade = 1 - clamp((k - 0.55) / 0.45)
    fr.d.pieslice(cam.box(x - R, y - R * 0.7, x + R, y + R * 0.7), 180, 360, fill=rgba("#FFD978", 120 * fade))
    fr.d.arc(cam.box(x - R, y - R * 0.7, x + R, y + R * 0.7), 180, 360, fill=rgba("#FFF4D0", 255 * fade), width=max(2, int(cam.l(10))))
    r = rng("dome", 1)
    for i in range(28):  # rays
        a = math.pi + math.pi * (i + 0.5) / 28
        l0 = R * 0.2
        l1 = R * (0.8 + 0.5 * r.random())
        fr.glline(cam, [(x + math.cos(a) * l0, y + math.sin(a) * l0 * 0.7), (x + math.cos(a) * l1, y + math.sin(a) * l1 * 0.7)], SIG["maya"], 14, fade)
    fr.gl(cam, x, y - R * 0.2, R * 1.2, SIG["maya"], 1.2 * fade)
    if k < 0.2:
        fr.flash = max(fr.flash, 1 - k / 0.2)


def sun_rays(fr, cam, lt, p):
    x, y = p["x"], p["y"]
    k = clamp(_t(lt, p))
    for i in range(16):
        a = math.radians(180 + i * 12 + math.sin(lt * 0.4 + i) * 2)
        ln = 900 + 200 * math.sin(i * 1.7)
        fr.glline(cam, [(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln)], "#FFC870", 26, 0.45 * k, p.get("d", 0.1))
    fr.gl(cam, x, y, 380 * (0.5 + 0.5 * k), "#FFD08A", 0.9 * k, p.get("d", 0.1))


def sparks(fr, cam, lt, p):
    k = _t(lt, p)
    if k <= 0 or k > 1:
        return
    r = rng("sparks", p.get("seed", 0))
    x, y = p["x"], p["y"]
    for _ in range(p.get("n", 30)):
        a = r.uniform(0, math.tau)
        v = r.uniform(120, 420)
        tt = k * p.get("dur", 1.0)
        px = x + math.cos(a) * v * tt
        py = y + math.sin(a) * v * tt + 300 * tt * tt
        fr.d.line(cam.pts([(px, py), (px - math.cos(a) * 8, py - math.sin(a) * 8)]), fill=rgba(p.get("color", "#FFD0E0"), 255 * (1 - k)), width=2)
    fr.gl(cam, x, y, 120 * (1 - k), p.get("color", "#FF3D7F"), 1 - k)


def speedlines(fr, cam, lt, p):
    k = _t(lt, p)
    if k <= 0 or k > 1:
        return
    r = rng("speed", int(lt * 24))
    cx, cy = p.get("x", 640), p.get("y", 360)
    for _ in range(40):
        a = r.uniform(0, math.tau)
        r0 = r.uniform(380, 520)
        r1 = r0 + r.uniform(120, 400)
        fr.d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                  fill=rgba("#FFFFFF", 140 * (1 - k)), width=2)


def petals(fr, cam, lt, p):
    r = rng("petals", 2)
    for i in range(p.get("n", 18)):
        x = r.uniform(-100, 1380) + math.sin(lt * 0.9 + i) * 60
        y = (r.uniform(-200, 800) + lt * r.uniform(25, 50)) % 1000 - 150
        s = r.uniform(4, 9)
        a = lt * 2 + i
        pts = [(x + math.cos(a) * s, y + math.sin(a) * s * 0.4), (x - math.cos(a) * s, y - math.sin(a) * s * 0.4)]
        fr.d.line(cam.pts(pts), fill=rgba("#FFE29A", 220), width=max(2, int(s * 0.6)))
        fr.gl(cam, x, y, 18, SIG["maya"], 0.5)


def flash(fr, cam, lt, p):
    k = _t(lt, p)
    if 0 <= k <= 1:
        fr.flash = max(fr.flash, (1 - k) * p.get("k", 1.0))


def neon(fr, cam, lt, box, on=1.0, d=1.0, color="#FF3D7F"):
    if on <= 0.02:
        return
    flick = on * (1.0 if math.sin(lt * 23) > -0.55 else 0.25)
    x0, y0, x1, y1 = box
    w = max(1, int(cam.l(4, d)))
    fr.d.rectangle(cam.box(x0, y0, x1, y1, d), outline=rgba(color, 235 * flick), width=w)
    zig = [(x0 + 12, y0 + 24), (x0 + 30, y0 + 10), (x0 + 50, y0 + 28), (x0 + 70, y0 + 12), (x1 - 14, y0 + 22)]
    fr.d.line(cam.pts(zig, d), fill=rgba(color, 235 * flick), width=w)
    fr.glline(cam, zig, color, 18, 0.9 * flick, d)
    fr.gl(cam, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.9, color, 0.5 * flick, d)


FX = dict(embers=embers, ash=ash, smoke=smoke, fire_wave=fire_wave, wind_swirl=wind_swirl, tornado=tornado, net=net,
          shield=shield, gold_glow=gold_glow, gold_dome=gold_dome, sun_rays=sun_rays, sparks=sparks, speedlines=speedlines,
          petals=petals, flash=flash)
