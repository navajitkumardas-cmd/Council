"""Stage 3 — character rig.

Each fighter is a 2D skeleton (hips, spine, shoulders, elbows, knees) posed by a
small set of named poses that are interpolated over time. Every body part is
drawn with two-tone cel shading (shadow fill + lit inset shifted toward the key
light), a broken ink outline and a rim light in the character's signature colour.
"""
import math

from .core import clamp, lerp, mix, mul, rgb, rgba, rng

SIG = dict(kai="#FF6A1A", noor="#7B3FE4", vex="#19C3B1", rin="#22D3FF", maya="#FFC23D")
HEIGHT = dict(kai=180, noor=172, vex=185, rin=165, maya=168)

OUTFIT = dict(
    kai=dict(top="#3A3D4A", legs="#26283A", shoes="#14141C", skin="#C68A5E", hair="#1A1414", accent=SIG["kai"]),
    noor=dict(top="#3B2566", legs="#241A33", shoes="#120E1A", skin="#8D5A3B", hair="#120C14", accent=SIG["noor"]),
    vex=dict(top="#1F6B64", legs="#B49E78", shoes="#2A2420", skin="#E0B48F", hair="#A35A2A", accent=SIG["vex"]),
    rin=dict(top="#24345A", legs="#1A1F2E", shoes="#10131C", skin="#F0C9A3", hair="#2B2440", accent=SIG["rin"]),
    maya=dict(top="#E8DCC4", legs="#5A4A3A", shoes="#2A2018", skin="#6B4228", hair="#120C0C", accent=SIG["maya"]),
)

# Named poses. Angles in degrees: arm 0 = hanging down, 90 = straight out, 180 = straight up.
POSES = {
    "stand": dict(lean=0, crouch=0, ar=10, er=8, al=10, el=8, spread=0.25, step=0, air=0, head=0),
    "ready": dict(lean=4, crouch=0.15, ar=30, er=60, al=25, el=50, spread=0.45, step=0.2, air=0, head=0),
    "fist_up": dict(lean=0, crouch=0, ar=165, er=10, al=15, el=10, spread=0.3, step=0, air=0, head=-8),
    "punch_ground": dict(lean=35, crouch=0.75, ar=28, er=-10, al=60, el=40, spread=0.7, step=0.5, air=0, head=10),
    "kneel": dict(lean=12, crouch=0.8, ar=40, er=50, al=20, el=30, spread=0.5, step=0.6, air=0, head=12),
    "sit": dict(lean=-5, crouch=0.95, ar=25, er=50, al=25, el=50, spread=0.8, step=0.8, air=0, head=5),
    "cast": dict(lean=8, crouch=0.2, ar=95, er=0, al=30, el=40, spread=0.5, step=0.4, air=0, head=0),
    "cast_both": dict(lean=5, crouch=0.2, ar=100, er=0, al=100, el=0, spread=0.55, step=0.3, air=0, head=0),
    "arms_open": dict(lean=-6, crouch=0, ar=120, er=0, al=120, el=0, spread=0.4, step=0, air=0, head=-15),
    "fall": dict(lean=0, crouch=0, ar=150, er=20, al=150, el=20, spread=0.4, step=0.3, air=1, head=-10),
    "land": dict(lean=10, crouch=0.7, ar=80, er=20, al=80, el=20, spread=0.8, step=0.2, air=0, head=8),
    "run_a": dict(lean=18, crouch=0.15, ar=-40, er=70, al=50, el=70, spread=0.3, step=1.0, air=0.03, head=0),
    "run_b": dict(lean=18, crouch=0.15, ar=50, er=70, al=-40, el=70, spread=0.3, step=-1.0, air=0.03, head=0),
    "hurt": dict(lean=20, crouch=0.6, ar=20, er=30, al=50, el=60, spread=0.6, step=0.5, air=0, head=20),
    "touch": dict(lean=5, crouch=0, ar=70, er=20, al=10, el=10, spread=0.3, step=0, air=0, head=8),
    "blade": dict(lean=10, crouch=0.3, ar=60, er=-40, al=40, el=60, spread=0.6, step=0.5, air=0, head=0),
}


def pose_at(spec, u):
    """spec: pose name, or [[u, name], ...] keyframes -> blended pose dict."""
    if isinstance(spec, str):
        return dict(POSES[spec])
    if u <= spec[0][0]:
        return dict(POSES[spec[0][1]])
    for (u0, a), (u1, b) in zip(spec, spec[1:]):
        if u <= u1:
            t = (u - u0) / (u1 - u0) if u1 > u0 else 1
            t = t * t * (3 - 2 * t)
            pa, pb = POSES[a], POSES[b]
            return {k: lerp(pa[k], pb[k], t) for k in pa}
    return dict(POSES[spec[-1][1]])


class Light:
    def __init__(self, key_dir=(-0.6, -0.8), key="#FFB27A", ambient="#22304C", amount=1.0):
        n = math.hypot(*key_dir) or 1
        self.dir = (key_dir[0] / n, key_dir[1] / n)
        self.key = rgb(key)
        self.ambient = rgb(ambient)
        self.amount = amount


def part(fr, cam, pts, base, light, rim=None, rim_k=1.0, alpha=255, ink=True, width=2.0, seed=0, d=1.0):
    """Cel-shaded polygon: shadow fill, lit inset toward the key light, ink + rim line."""
    P = cam.pts(pts, d)
    shade = mix(mul(base, 0.52), light.ambient, 0.35)
    lit = mix(mul(base, 1.08), light.key, 0.22 * light.amount)
    fr.d.polygon(P, fill=rgba(shade, alpha))
    cx = sum(p[0] for p in P) / len(P)
    cy = sum(p[1] for p in P) / len(P)
    size = max(max(p[0] for p in P) - min(p[0] for p in P), max(p[1] for p in P) - min(p[1] for p in P))
    lx, ly = light.dir
    inset = [(cx + (x - cx) * 0.82 + lx * size * 0.1, cy + (y - cy) * 0.82 + ly * size * 0.1) for x, y in P]
    fr.d.polygon(inset, fill=rgba(lit, alpha))
    w = max(1, int(cam.l(width, d)))
    if ink:
        fr.d.line(P + [P[0]], fill=rgba("#06070D", int(alpha * 0.9)), width=w)
    if rim:
        rc = rgba(rim, alpha * clamp(rim_k))
        n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            ex, ey = b[0] - a[0], b[1] - a[1]
            nx, ny = ey, -ex  # outward normal for clockwise screen polygons (sign-tested below)
            ln = math.hypot(nx, ny) or 1
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if (mx - cx) * nx + (my - cy) * ny < 0:
                nx, ny = -nx, -ny
            if (nx * -lx + ny * -ly) / ln > 0.25:
                fr.d.line([a, b], fill=rc, width=w + 1)


def limb(fr, cam, a, b, wa, wb, base, light, rim, rim_k, alpha, ext=0.35):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    a2 = (a[0] - ux * wa * ext, a[1] - uy * wa * ext)
    b2 = (b[0] + ux * wb * ext, b[1] + uy * wb * ext)
    pts = [(a2[0] + nx * wa, a2[1] + ny * wa), (b2[0] + nx * wb, b2[1] + ny * wb),
           (b2[0] - nx * wb, b2[1] - ny * wb), (a2[0] - nx * wa, a2[1] - ny * wa)]
    part(fr, cam, pts, base, light, rim, rim_k, alpha)


def skeleton(x, y, h, facing, p):
    side = facing in ("left", "right")
    fdir = -1 if facing == "left" else 1
    cr = p["crouch"]
    hip = (x, y - h * 0.5 * (1 - 0.34 * cr) - p["air"] * h * 0.4)
    lean = math.radians(p["lean"]) * (fdir if side else 0.3)
    up = (math.sin(lean), -math.cos(lean))
    sh_c = (hip[0] + up[0] * h * 0.31, hip[1] + up[1] * h * 0.31)
    perp = (-up[1], up[0])
    sw = h * (0.055 if side else 0.125)
    hw = h * (0.05 if side else 0.085)
    neck = (sh_c[0] + up[0] * h * 0.035, sh_c[1] + up[1] * h * 0.035)
    head = (neck[0] + up[0] * h * 0.07, neck[1] + up[1] * h * 0.07)
    J = dict(hip=hip, sh_c=sh_c, neck=neck, head=head, up=up, perp=perp, sw=sw, hw=hw, fdir=fdir, side=side)
    # shoulders / hips (screen left = index 0)
    J["shL"] = (sh_c[0] - perp[0] * sw, sh_c[1] - perp[1] * sw)
    J["shR"] = (sh_c[0] + perp[0] * sw, sh_c[1] + perp[1] * sw)
    J["hpL"] = (hip[0] - hw, hip[1])
    J["hpR"] = (hip[0] + hw, hip[1])
    # which screen side is the character's right arm
    if side:
        right_screen, out_r, out_l = ("R" if fdir > 0 else "L"), fdir, fdir
    else:
        right_screen = "L" if facing == "front" else "R"
        out_r = -1 if right_screen == "L" else 1
        out_l = -out_r
    arms = {}
    for arm, (ang, elb, out) in dict(r=(p["ar"], p["er"], out_r), l=(p["al"], p["el"], out_l)).items():
        scr = right_screen if arm == "r" else ("R" if right_screen == "L" else "L")
        s0 = J["sh" + scr]
        a1 = math.radians(ang)
        e = (s0[0] + out * math.sin(a1) * h * 0.17, s0[1] + math.cos(a1) * h * 0.17)
        a2 = math.radians(ang + elb)
        hd = (e[0] + out * math.sin(a2) * h * 0.16, e[1] + math.cos(a2) * h * 0.16)
        arms[arm] = (s0, e, hd)
    J["arms"] = arms
    legs = {}
    for i, s in enumerate((-1, 1)):
        hp = J["hpL"] if s < 0 else J["hpR"]
        if side:
            fx = x + fdir * s * p["step"] * h * 0.16
            foot = (fx, y - p["air"] * h * 0.4)
            knee = ((hp[0] + foot[0]) / 2 + fdir * cr * h * 0.12, (hp[1] + foot[1]) / 2 - cr * h * 0.02)
        else:
            fx = x + s * (h * 0.06 + p["spread"] * h * 0.12)
            foot = (fx, y - p["air"] * h * 0.4)
            knee = ((hp[0] + foot[0]) / 2 + s * cr * h * 0.09, (hp[1] + foot[1]) / 2 - cr * h * 0.03)
        legs[s] = (hp, knee, foot)
    J["legs"] = legs
    return J


def scarf(fr, cam, t, neck, h, wind=1.0, alpha=255, light=None):
    c = SIG["kai"]
    tail_top, tail_bot = [], []
    for i in range(1, 8):
        k = i / 7
        sx = neck[0] + wind * i * h * 0.075
        sy = neck[1] + h * 0.01 * i + math.sin(t * 7 - i * 0.9) * h * 0.025 * k * 1.6
        w = h * 0.03 * (1 - 0.6 * k)
        tail_top.append((sx, sy - w))
        tail_bot.append((sx, sy + w))
    pts = [(neck[0] - h * 0.06, neck[1] - h * 0.01)] + tail_top + list(reversed(tail_bot)) + [(neck[0] + h * 0.06, neck[1] + h * 0.03)]
    part(fr, cam, pts, c, light, rim=mul(c, 1.3), alpha=alpha)
    fr.glpoly(cam, pts, c, 0.2 * alpha / 255)


def fighter(fr, cam, t, a, light):
    """Draw one fighter. a: dict(who, x, y, h, facing, pose, power, alpha, wind, rim, ghost)."""
    who = a["who"]
    o = OUTFIT[who]
    h = a["h"]
    alpha = int(255 * a.get("alpha", 1.0))
    p = a["pose"]
    facing = a.get("facing", "front")
    J = skeleton(a["x"], a["y"], h, facing, p)
    rim = SIG[who]
    rk = a.get("rim", 1.0)
    power = a.get("power", 0.0)
    if a.get("ghost"):
        light = Light(light.dir, SIG[who], SIG[who], 1.0)
    back = facing == "back"

    # cape / long coat behind the body
    if who in ("noor", "maya"):
        tail_len = h * (0.16 if who == "noor" else 0.3)
        sway = math.sin(t * 2.2) * h * 0.02
        pts = [J["shL"], J["shR"], (J["hpR"][0] + h * 0.07 + sway, J["hip"][1] + tail_len), (J["hpL"][0] - h * 0.07 + sway, J["hip"][1] + tail_len)]
        if back or who == "maya":
            part(fr, cam, pts, o["top"], light, rim, rk, alpha)
    # legs
    for s, (hp, kn, ft) in J["legs"].items():
        w = h * (0.05 if who != "vex" else 0.07)
        limb(fr, cam, hp, kn, w, w * 0.9, o["legs"], light, rim, rk, alpha)
        limb(fr, cam, kn, ft, w * 0.9, w * (0.75 if who != "vex" else 1.0), o["legs"], light, rim, rk, alpha)
        part(fr, cam, [(ft[0] - h * 0.04, ft[1] - h * 0.025), (ft[0] + h * 0.05, ft[1] - h * 0.025), (ft[0] + h * 0.055, ft[1] + h * 0.005), (ft[0] - h * 0.045, ft[1] + h * 0.005)],
             o["shoes"], light, None, 0, alpha)
    # torso
    widen = 1.25 if who == "rin" else 1.0
    sl, sr = J["shL"], J["shR"]
    c = J["sh_c"]
    sl = (c[0] + (sl[0] - c[0]) * widen, c[1] + (sl[1] - c[1]) * widen)
    sr = (c[0] + (sr[0] - c[0]) * widen, c[1] + (sr[1] - c[1]) * widen)
    hem = h * (0.06 if who in ("kai", "rin") else 0.03)
    torso = [sl, sr, (J["hpR"][0] + h * 0.01, J["hip"][1] + hem), (J["hpL"][0] - h * 0.01, J["hip"][1] + hem)]
    part(fr, cam, torso, o["top"], light, rim, rk, alpha)
    if who == "vex":  # vest over a light shirt
        part(fr, cam, [(lerp(sl[0], sr[0], 0.35), sl[1] + h * 0.01), (lerp(sl[0], sr[0], 0.65), sr[1] + h * 0.01),
                       (J["hip"][0] + h * 0.02, J["hip"][1]), (J["hip"][0] - h * 0.02, J["hip"][1])], "#D9D2C0", light, None, 0, alpha)
    if who == "maya":  # gold seams
        for xo in (-0.35, 0.35):
            fr.d.line(cam.pts([(lerp(c[0], sl[0] if xo < 0 else sr[0], abs(xo)), c[1]), (J["hip"][0] + xo * h * 0.12, J["hip"][1] + h * 0.28)]),
                      fill=rgba(SIG["maya"], alpha * (0.6 + 0.4 * power)), width=max(1, int(cam.l(h * 0.008))))
            fr.glline(cam, [(lerp(c[0], sl[0] if xo < 0 else sr[0], abs(xo)), c[1]), (J["hip"][0] + xo * h * 0.12, J["hip"][1] + h * 0.28)],
                      SIG["maya"], h * 0.03, power * alpha / 255)
    # arms + hands
    for arm, (s0, e, hd) in J["arms"].items():
        w = h * (0.042 if who != "rin" else 0.055)
        limb(fr, cam, s0, e, w, w * 0.9, o["top"], light, rim, rk, alpha)
        limb(fr, cam, e, hd, w * 0.9, w * 0.8, o["top"], light, rim, rk, alpha)
        if who == "noor":  # wrapped forearms
            for k in (0.3, 0.6):
                px, py = lerp(e[0], hd[0], k), lerp(e[1], hd[1], k)
                fr.d.ellipse(cam.box(px - w * 0.8, py - w * 0.3, px + w * 0.8, py + w * 0.3), fill=rgba(SIG["noor"], alpha * 0.8))
        hr = h * 0.032
        if who == "kai" and arm == "r":  # gauntlet, always the right hand
            hr = h * 0.05
            part(fr, cam, [(hd[0] - hr, hd[1] - hr), (hd[0] + hr, hd[1] - hr), (hd[0] + hr * 1.1, hd[1] + hr), (hd[0] - hr * 1.1, hd[1] + hr)],
                 "#5A4030", light, SIG["kai"], 1, alpha)
            for k in range(3):
                yy = hd[1] - hr * 0.5 + k * hr * 0.5
                fr.d.line(cam.pts([(hd[0] - hr * 0.9, yy), (hd[0] + hr * 0.9, yy)]), fill=rgba(mix("#FF9A50", "#FFE0A0", power), alpha), width=max(1, int(cam.l(h * 0.006))))
            fr.gl(cam, hd[0], hd[1], h * (0.05 + 0.16 * power), SIG["kai"], (0.4 + 0.6 * power) * alpha / 255)
        else:
            fr.d.ellipse(cam.box(hd[0] - hr, hd[1] - hr, hd[0] + hr, hd[1] + hr), fill=rgba(o["skin"], alpha), outline=rgba("#06070D", alpha), width=1)
        if who == "maya" and power > 0:
            fr.gl(cam, hd[0], hd[1], h * (0.04 + 0.12 * power), SIG["maya"], power * alpha / 255)
            fr.d.ellipse(cam.box(hd[0] - hr * 0.7, hd[1] - hr * 0.7, hd[0] + hr * 0.7, hd[1] + hr * 0.7), fill=rgba("#FFF2C8", alpha * power))
        if who == "rin" and arm == "l":  # wrist console
            fr.d.rounded_rectangle(cam.box(e[0] * 0.3 + hd[0] * 0.7 - w, e[1] * 0.3 + hd[1] * 0.7 - w * 0.6, e[0] * 0.3 + hd[0] * 0.7 + w, e[1] * 0.3 + hd[1] * 0.7 + w * 0.6),
                                   radius=2, fill=rgba(SIG["rin"], alpha))
            fr.gl(cam, e[0] * 0.3 + hd[0] * 0.7, e[1] * 0.3 + hd[1] * 0.7, h * 0.05, SIG["rin"], 0.8 * alpha / 255)
    # head
    hx, hy = J["head"]
    r = h * 0.068
    tilt = math.radians(p["head"])
    face = facing == "front"
    head_pts = [(hx + math.cos(k / 16 * math.tau) * r * 0.9, hy + math.sin(k / 16 * math.tau) * r * 1.08) for k in range(16)]
    part(fr, cam, head_pts, o["hair"] if back else o["skin"], light, rim, rk, alpha)
    hair = o["hair"]
    if who == "noor":  # angular hood
        part(fr, cam, [(hx - r * 1.35, hy + r * 1.2), (hx - r * 1.1, hy - r * 0.6), (hx + r * 0.1 * J["fdir"], hy - r * 1.9),
                       (hx + r * 1.1, hy - r * 0.6), (hx + r * 1.35, hy + r * 1.2)] if back else
             [(hx - r * 1.35, hy + r * 1.2), (hx - r * 1.15, hy - r * 0.6), (hx, hy - r * 1.9), (hx + r * 1.15, hy - r * 0.6), (hx + r * 1.35, hy + r * 1.2),
              (hx + r * 0.85, hy + r * 1.1), (hx + r * 0.85, hy - r * 0.4), (hx - r * 0.85, hy - r * 0.4), (hx - r * 0.85, hy + r * 1.1)],
             o["top"], light, rim, rk, alpha)
    elif not back:
        if who == "rin":  # bob cut
            part(fr, cam, [(hx - r * 1.05, hy + r * 0.6), (hx - r * 1.0, hy - r * 0.7), (hx, hy - r * 1.2), (hx + r * 1.0, hy - r * 0.7), (hx + r * 1.05, hy + r * 0.6),
                           (hx + r * 0.75, hy + r * 0.5), (hx + r * 0.7, hy - r * 0.35), (hx - r * 0.7, hy - r * 0.35), (hx - r * 0.75, hy + r * 0.5)], hair, light, rim, rk, alpha)
        else:
            spikes = 5 if who == "kai" else 3
            pts = [(hx - r * 0.95, hy - r * 0.1)]
            for k in range(spikes + 1):
                ang = math.pi + k / spikes * math.pi
                rr = r * (1.25 if k % 2 == 0 and who == "kai" else 1.12)
                pts.append((hx + math.cos(ang) * rr, hy + math.sin(ang) * rr * 1.05))
            pts.append((hx + r * 0.95, hy - r * 0.1))
            pts.append((hx, hy - r * 0.55))
            part(fr, cam, pts, hair, light, rim, rk, alpha)
        if J["side"]:  # profile: one eye toward the facing side
            ex, ey = hx + J["fdir"] * r * 0.5, hy + r * 0.12
            fr.d.ellipse(cam.box(ex - r * 0.08, ey - r * 0.08, ex + r * 0.08, ey + r * 0.08), fill=rgba("#140C08", alpha))
        if face and not J["side"]:  # eyes + brows
            ey = hy + r * 0.12 + math.sin(tilt) * r * 0.1
            for s in (-1, 1):
                ex = hx + s * r * 0.38
                fr.d.ellipse(cam.box(ex - r * 0.13, ey - r * 0.09, ex + r * 0.13, ey + r * 0.09), fill=rgba("#F4EEE4", alpha))
                fr.d.ellipse(cam.box(ex - r * 0.07, ey - r * 0.08, ex + r * 0.07, ey + r * 0.08), fill=rgba("#140C08", alpha))
                fr.d.line(cam.pts([(ex - r * 0.18, ey - r * 0.22), (ex + r * 0.18, ey - r * 0.26 - s * r * 0.02)]), fill=rgba(hair, alpha), width=max(1, int(cam.l(h * 0.007))))
    if who == "vex":  # goggles on the forehead
        fr.d.line(cam.pts([(hx - r * 0.95, hy - r * 0.45), (hx + r * 0.95, hy - r * 0.45)]), fill=rgba("#0A2A28", alpha), width=max(1, int(cam.l(h * 0.016))))
        if not back:
            for s in (-1, 1):
                gx = hx + s * r * 0.4
                fr.d.ellipse(cam.box(gx - r * 0.25, hy - r * 0.68, gx + r * 0.25, hy - r * 0.22), fill=rgba(SIG["vex"], alpha), outline=rgba("#06070D", alpha))
    if who == "maya":  # braid over the LEFT shoulder
        s = 1 if back else -1
        pts = []
        for k in range(7):
            pts.append((hx + s * (r * 0.7 + k * r * 0.12), hy + r * 0.6 + k * h * 0.035))
        for k, (bx, by) in enumerate(pts):
            rr = r * (0.3 - k * 0.025)
            fr.d.ellipse(cam.box(bx - rr, by - rr, bx + rr, by + rr), fill=rgba(hair, alpha), outline=rgba(mul(SIG["maya"], 0.7), alpha * rk), width=1)
    if who == "kai":
        return J["neck"]
    return None


# ------------------------------------------------------------------ the drone "Ember"
def drone(fr, cam, t, x, y, r, spin=1.0, alpha=1.0):
    bob = math.sin(t * 4.2) * r * 0.35
    y = y + bob
    fr.d.ellipse(cam.box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=rgba("#141A28", 255 * alpha), outline=rgba(SIG["rin"], 255 * alpha), width=max(1, int(cam.l(r * 0.12))))
    fr.d.ellipse(cam.box(x - r * 0.3, y - r * 0.25, x + r * 0.3, y + r * 0.25), fill=rgba("#BFF6FF", 255 * alpha))
    for k in (-1, 1):
        ax = x + k * r * 1.3
        fr.d.line(cam.pts([(x + k * r * 0.8, y - r * 0.3), (ax, y - r * 0.6)]), fill=rgba("#141A28", 255 * alpha), width=max(1, int(cam.l(r * 0.15))))
        ph = t * 40 * spin
        wv = abs(math.cos(ph)) * r * 0.9 + r * 0.1
        fr.d.ellipse(cam.box(ax - wv, y - r * 0.68, ax + wv, y - r * 0.52), fill=rgba(SIG["rin"], 140 * alpha))
    fr.gl(cam, x, y, r * 2.2, SIG["rin"], 0.7 * alpha)


# ------------------------------------------------------------------ the Hush
HUSH = "#0E0E14"
CRACK = "#E8E6F0"


def hush_figure(fr, cam, t, x, y, h, seed, alpha=1.0, crack=1.0, d=1.0):
    r = rng("hush", seed)
    ph = r.random() * 6
    sway = math.sin(t * 2 + ph) * h * 0.03
    pts = []
    outline = [(-0.08, -0.98), (0.08, -0.98), (0.12, -0.84), (0.22, -0.74), (0.25, -0.4), (0.2, -0.1), (0.3, 0.0), (0.0, 0.06), (-0.3, 0.0),
               (-0.2, -0.1), (-0.25, -0.4), (-0.22, -0.74), (-0.12, -0.84)]
    for i, (ux, uy) in enumerate(outline):
        j = math.sin(t * 3 + i * 1.7 + ph) * 0.02
        pts.append((x + (ux + j) * h + sway * (1 + uy), y + (uy + j * 0.5) * h))
    fr.d.polygon(cam.pts(pts, d), fill=rgba(HUSH, 255 * alpha))
    fr.d.line(cam.pts(pts + [pts[0]], d), fill=rgba("#2A2838", 160 * alpha), width=max(1, int(cam.l(1.5, d))))
    # wisps trailing at the feet
    for k in range(3):
        wx = x + (r.random() - 0.5) * h * 0.5 + math.sin(t * 1.5 + k) * h * 0.05
        wy = y + h * 0.02 - ((t * 20 + k * 13) % 30) * h * 0.004
        rr = h * (0.08 + 0.04 * k)
        fr.d.ellipse(cam.box(wx - rr, wy - rr * 0.5, wx + rr, wy + rr * 0.5, d), fill=rgba(HUSH, 110 * alpha))
    # cracks of light where a face should be
    cx = x + sway
    cy = y - h * 0.9
    crk = [(cx + (r.random() - 0.5) * h * 0.06, cy - h * 0.05)]
    for k in range(4):
        crk.append((crk[-1][0] + (r.random() - 0.5) * h * 0.06, crk[-1][1] + h * 0.035))
    fr.d.line(cam.pts(crk, d), fill=rgba(CRACK, 230 * alpha * crack), width=max(1, int(cam.l(h * 0.012, d))))
    fr.glline(cam, crk, CRACK, h * 0.05, 0.5 * alpha * crack, d)


def hush_tide(fr, cam, t, top, seed=1, n=30, x0=-500, x1=1800, bottom=1100, fig_h=(70, 150), d=1.0, alpha=1.0):
    r = rng("tide", seed)
    figs = []
    for i in range(n):
        figs.append((r.uniform(x0, x1), r.uniform(-10, 60), r.uniform(*fig_h), seed * 1000 + i))
    for fx, dy, fh, s in sorted(figs, key=lambda f: f[1]):
        hush_figure(fr, cam, t, fx, top + dy, fh, s, alpha, d=d)
    pts = [(x0 - 200, bottom)]
    for i in range(61):
        xx = lerp(x0 - 200, x1 + 200, i / 60)
        pts.append((xx, top + 40 + math.sin(xx * 0.017 + t * 1.8) * 16 + math.sin(xx * 0.043 - t * 2.6) * 9))
    pts.append((x1 + 200, bottom))
    fr.d.polygon(cam.pts(pts, d), fill=rgba(HUSH, 255 * alpha))
    for i in range(22):
        gx = r.uniform(x0, x1)
        gy = top + r.uniform(70, 240)
        flick = 0.5 + 0.5 * math.sin(t * 5 + i)
        seg = [(gx, gy), (gx + 6, gy + 10), (gx + 1, gy + 20), (gx + 7, gy + 29)]
        fr.d.line(cam.pts(seg, d), fill=rgba(CRACK, 170 * flick * alpha), width=max(1, int(cam.l(2, d))))
        fr.glline(cam, seg, CRACK, 10, 0.35 * flick * alpha, d)
