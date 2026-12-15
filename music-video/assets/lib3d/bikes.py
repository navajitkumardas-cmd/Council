"""Procedural stylised motorcycles (no real brands):
  superbike  his red full-fairing bike (the fairing = his armour)
  bobber     her black bobber: low, bare, classic
  cruiser    the bike he rebuilds from the wreck: long, low, upright, built for distance;
             it carries the OLD red tank with the crash scratch + worn sticker
  wreck      the superbike after the crash (broken fairing, bent bars)
Bikes face -Y (front wheel at -Y). Returns (root, mounts) where mounts gives
seat / grip / peg positions for posing the rider.
"""
import math
import os
import random

from mathutils import Vector, Matrix

from . import toon as T
from .characters import C

D = math.radians
TEX = os.path.join(os.path.dirname(__file__), "..", "build", "tex")
_M = {}


def m(key, col, **kw):
    if key not in _M:
        _M[key] = T.toon(key, C(col) if isinstance(col, str) else col, **kw)
    return _M[key]


def reset_cache():
    _M.clear()


def wheel(name, y, r, tire_w, style="cast", disc=True, rim_col="1c1c20", spoke_col="2a2a30"):
    parts = []
    tire = m("tire", "151417", rim=0.6)
    rimm = m("rim_" + rim_col, rim_col, gloss=0.6)
    tr = T.prim("torus", name + "_tire", tire, loc=(0, y, r), rot=(0, D(90), 0), major_radius=r - tire_w * 0.9,
                minor_radius=tire_w, major_segments=48, minor_segments=16)
    tr.scale = (1, 1, 1)
    parts.append(tr)
    rr = r - tire_w * 1.75
    rimo = T.prim("torus", name + "_rim", rimm, loc=(0, y, r), rot=(0, D(90), 0), major_radius=rr, minor_radius=0.018,
                  major_segments=40, minor_segments=8)
    parts.append(rimo)
    hub = T.prim("cyl", name + "_hub", m("alu", "9a9aa2", gloss=0.8), loc=(0, y, r), rot=(0, D(90), 0), scale=(0.05, 0.05, tire_w * 1.4))
    parts.append(hub)
    if style == "cast":
        for i in range(5):
            a = 2 * math.pi * i / 5
            for off in (-0.13, 0.13):
                aa = a + off
                p0 = Vector((0, y, r))
                p1 = p0 + Vector((0, math.cos(aa) * rr, math.sin(aa) * rr))
                sp = T.tube(f"{name}_sp{i}{off}", [tuple(p0), tuple(p0.lerp(p1, 0.5) + Vector((0, 0, 0))), tuple(p1)],
                            [0.016, 0.012, 0.012], rimm)
                parts.append(T.to_mesh(sp))
    else:  # wire spokes
        for i in range(28):
            a = 2 * math.pi * i / 28
            side = 0.03 if i % 2 else -0.03
            p0 = Vector((side, y, r))
            p1 = Vector((0, y + math.cos(a + 0.2) * rr, r + math.sin(a + 0.2) * rr))
            parts.append(T.to_mesh(T.tube(f"{name}_ws{i}", [tuple(p0), tuple(p1)], [0.004, 0.004], m("chrome", "cfd2d8", gloss=1.0), res=2)))
    if disc:
        for sx in ((-0.07, 0.07) if disc == 2 else (0.07,)):
            dsk = T.prim("cyl", name + f"_disc{sx}", m("disc", "5c5f66", gloss=0.9), loc=(sx, y, r), rot=(0, D(90), 0),
                         scale=(r * 0.48, r * 0.48, 0.004), vertices=40)
            parts.append(dsk)
            cal = T.prim("cube", name + f"_cal{sx}", m("caliper", "b88a2a", gloss=0.5), loc=(sx * 1.25, y + r * 0.25, r + r * 0.3),
                         scale=(0.014, 0.04, 0.028), bevel=0.01, sub=1)
            parts.append(cal)
    return parts


def fork(name, axle, top, r, col):
    parts = []
    for sx in (-0.085, 0.085):
        a = Vector(axle) + Vector((sx, 0, 0))
        t = Vector(top) + Vector((sx, 0, 0))
        parts.append(T.to_mesh(T.tube(name + f"_fork{sx}", [tuple(a), tuple(a.lerp(t, 0.5)), tuple(t)], [r, r, r * 0.9], col, res=2)))
    return parts


def superbike(name="superbike", wrecked=False, color="c8202c"):
    rnd = random.Random(2)
    P = []
    R = 0.31
    yF, yR = -0.71, 0.71
    red = m("sb_red_" + color, color, gloss=0.9)
    black = m("sb_black", "16151a", gloss=0.3)
    white = m("sb_white", "ece6da", gloss=0.6)
    dark = m("sb_dark", "26252c")
    P += wheel(name + "_fw", yF, R, 0.055, disc=2, rim_col="16151a")
    P += wheel(name + "_rw", yR, R, 0.072, disc=1, rim_col="16151a")
    # fork (gold USD), raked 24 deg
    top = (0, yF + 0.36, 0.98)
    P += fork(name, (0, yF, R), top, 0.026, m("fork_gold", "c9962c", gloss=0.8))
    # engine block + frame (mostly hidden)
    P.append(T.prim("cube", name + "_engine", dark, loc=(0, -0.08, 0.5), scale=(0.17, 0.26, 0.2), bevel=0.05, sub=1))
    for sx in (-0.13, 0.13):
        P.append(T.to_mesh(T.tube(name + f"_frame{sx}", [(sx, -0.32, 0.95), (sx * 1.1, -0.05, 0.82), (sx, 0.22, 0.6)], [0.03, 0.03, 0.03], m("alu", "9a9aa2", gloss=0.8))))
    # swingarm
    for sx in (-0.11, 0.11):
        P.append(T.to_mesh(T.tube(name + f"_swing{sx}", [(sx, 0.2, 0.5), (sx, 0.46, 0.42), (sx * 0.9, yR, R)], [0.035, 0.03, 0.025], m("alu", "9a9aa2", gloss=0.8))))
    # tank: tall hump (side profile)
    P.append(T.extrude_profile(name + "_tank", [(-0.42, 0.92), (-0.3, 1.06), (-0.12, 1.1), (0.06, 1.04), (0.14, 0.9), (-0.3, 0.86)],
                               [0.2, 0.3, 0.33, 0.3, 0.26, 0.24], red, bevel=0.05, segs=4))
    # seat + upswept tail
    P.append(T.extrude_profile(name + "_seat", [(0.08, 0.88), (0.14, 0.93), (0.36, 0.94), (0.42, 0.9), (0.38, 0.86), (0.1, 0.84)], 0.24, black, bevel=0.03))
    P.append(T.extrude_profile(name + "_tail", [(0.12, 0.8), (0.4, 0.9), (0.86, 1.02), (0.9, 0.98), (0.6, 0.82), (0.3, 0.72), (0.14, 0.72)],
                               [0.28, 0.24, 0.07, 0.07, 0.16, 0.26, 0.28], red, bevel=0.025))
    P.append(T.prim("cube", name + "_taillight", m("taillight", "ff2a3a", emit=1.0, rim=0), loc=(0, 0.89, 1.0), scale=(0.035, 0.01, 0.012), bevel=0.005))
    P.append(T.extrude_profile(name + "_tailstripe", [(0.42, 0.92), (0.84, 1.03), (0.84, 1.01), (0.42, 0.9)], 0.255, white, bevel=0.0))
    if not wrecked:
        # nose + upper fairing (side profile: sharp nose pointing down-forward)
        P.append(T.extrude_profile(name + "_fairing", [(-0.86, 0.8), (-0.7, 0.98), (-0.46, 1.04), (-0.34, 0.9), (-0.2, 0.62), (-0.3, 0.5), (-0.62, 0.62)],
                                   [0.12, 0.3, 0.34, 0.36, 0.4, 0.42, 0.32], red, bevel=0.05, segs=4))
        # lower fairing / belly pan wrapping the engine
        P.append(T.extrude_profile(name + "_belly", [(-0.42, 0.58), (-0.1, 0.62), (0.12, 0.48), (0.1, 0.26), (-0.2, 0.2), (-0.44, 0.34)],
                                   [0.36, 0.38, 0.32, 0.26, 0.26, 0.32], red, bevel=0.04, segs=4))
        P.append(T.extrude_profile(name + "_bellyw", [(-0.38, 0.32), (0.08, 0.3), (0.06, 0.24), (-0.2, 0.2), (-0.4, 0.28)], 0.385, white, bevel=0.02))
        for sx in (-1, 1):
            for k in range(3):
                v = T.prim("cube", name + f"_vent{sx}{k}", black, loc=(sx * 0.2, -0.36 + k * 0.08, 0.66 - k * 0.04),
                           scale=(0.012, 0.03, 0.065), rot=(D(-30), 0, 0), bevel=0.004)
                P.append(v)
        # headlight slits + screen
        for sx in (-1, 1):
            hl = T.prim("cube", name + f"_hl{sx}", m("headlight", "f4f6ff", emit=1.0, rim=0), loc=(sx * 0.07, -0.79, 0.86),
                        scale=(0.045, 0.02, 0.008), rot=(D(40), D(sx * 14), 0), bevel=0.004)
            hl["no_outline"] = True
            P.append(hl)
        scr = T.extrude_profile(name + "_screen", [(-0.62, 1.0), (-0.46, 1.12), (-0.36, 1.1), (-0.46, 1.03)], 0.26, m("screen", "3a3f52", gloss=1.2), bevel=0.02)
        P.append(scr)
        # mirrors
        for sx in (-1, 1):
            P.append(T.to_mesh(T.tube(name + f"_mstalk{sx}", [(sx * 0.16, -0.56, 0.98), (sx * 0.25, -0.54, 1.03)], [0.008, 0.008], black)))
            P.append(T.prim("sphere", name + f"_mirror{sx}", black, loc=(sx * 0.27, -0.53, 1.04), scale=(0.06, 0.02, 0.03), sub=1))
        # clip-on bars
        for sx in (-1, 1):
            P.append(T.to_mesh(T.tube(name + f"_bar{sx}", [(sx * 0.09, -0.4, 0.99), (sx * 0.25, -0.37, 0.97)], [0.014, 0.014], black)))
        # exhaust stub
        P.append(T.extrude_profile(name + "_exhaust", [(0.08, 0.24), (0.42, 0.34), (0.46, 0.28), (0.1, 0.17)], 0.1, m("pipe", "3b3b42", gloss=0.6), bevel=0.03, x0=0.14))
    else:
        # wreck: shards of fairing lying around, bent bar, cracked screen
        for i in range(7):
            sh = T.prim("cube", name + f"_shard{i}", red if i % 3 else white, loc=(rnd.uniform(-0.6, 0.6), rnd.uniform(-1.0, 0.2), 0.03),
                        scale=(rnd.uniform(0.06, 0.16), rnd.uniform(0.05, 0.14), 0.01), rot=(0, 0, rnd.uniform(0, 3)), bevel=0.005)
            P.append(sh)
        P.append(T.prim("sphere", name + "_belly", dark, loc=(0, -0.12, 0.42), scale=(0.19, 0.4, 0.17), sub=1))
        P.append(T.to_mesh(T.tube(name + "_barbent", [(0.09, -0.36, 0.95), (0.2, -0.3, 0.86), (0.26, -0.22, 0.8)], [0.014] * 3, black)))
    # pegs
    for sx in (-1, 1):
        P.append(T.prim("cyl", name + f"_peg{sx}", m("alu", "9a9aa2", gloss=0.8), loc=(sx * 0.16, 0.2, 0.42), scale=(0.012, 0.012, 0.05), rot=(0, D(90), 0)))
    root = T.empty(name)
    for p in P:
        p.parent = root
    mounts = dict(seat=Vector((0, 0.24, 0.93)), grips=Vector((0.25, -0.37, 0.97)), pegs=Vector((0.16, 0.2, 0.42)), pose="ride_sport")
    return root, mounts


def bobber(name="bobber"):
    P = []
    R = 0.32
    yF, yR = -0.72, 0.68
    blk = m("bb_black", "121116", gloss=1.0)
    chrome = m("chrome", "cfd2d8", gloss=1.0)
    leather = m("leather_brown", "5a3a26", gloss=0.2)
    P += wheel(name + "_fw", yF, R, 0.075, style="wire", disc=1, rim_col="121116")
    P += wheel(name + "_rw", yR, R, 0.085, style="wire", disc=1, rim_col="121116")
    top = (0, yF + 0.3, 1.0)
    P += fork(name, (0, yF, R), top, 0.022, blk)
    # frame
    for sx in (-0.07, 0.07):
        P.append(T.to_mesh(T.tube(name + f"_frame{sx}", [(sx, -0.42, 0.95), (sx, -0.1, 0.86), (sx, 0.22, 0.7), (sx, 0.45, 0.42), (sx, yR, R)], [0.018] * 5, blk)))
        P.append(T.to_mesh(T.tube(name + f"_down{sx}", [(sx, -0.42, 0.92), (sx, -0.38, 0.3), (sx, 0.05, 0.2), (sx, 0.4, 0.26), (sx, yR, R)], [0.018] * 5, blk)))
    # engine: parallel twin with fins (silver + black)
    eng = m("engine_dsilver", "7d8088", gloss=0.7)
    P.append(T.prim("cube", name + "_crank", blk, loc=(0, -0.08, 0.38), scale=(0.15, 0.22, 0.13), bevel=0.04, sub=1))
    for k in range(5):
        P.append(T.prim("cube", name + f"_fin{k}", eng, loc=(0, -0.14, 0.53 + k * 0.04), scale=(0.15 - k * 0.006, 0.13, 0.013), rot=(D(-14), 0, 0), bevel=0.006))
    # teardrop tank
    P.append(T.extrude_profile(name + "_tank", [(-0.46, 0.9), (-0.38, 1.06), (-0.16, 1.1), (0.04, 1.02), (0.02, 0.88), (-0.4, 0.84)],
                               [0.16, 0.24, 0.26, 0.2, 0.16, 0.16], blk, bevel=0.06, segs=4))
    # solo sprung seat
    P.append(T.prim("sphere", name + "_seat", leather, loc=(0, 0.16, 0.8), scale=(0.13, 0.17, 0.035), sub=1))
    for sx in (-0.06, 0.06):
        P.append(T.prim("cyl", name + f"_spring{sx}", chrome, loc=(sx, 0.26, 0.72), scale=(0.018, 0.018, 0.07), sub=0))
    # bobbed rear fender hugging the tyre
    fpts = [(yR + math.sin(t) * (R + 0.05), R + math.cos(t) * (R + 0.05)) for t in [x * 0.2 for x in range(-1, 9)]]
    fpts += [(yR + math.sin(t) * (R + 0.015), R + math.cos(t) * (R + 0.015)) for t in [x * 0.2 for x in range(8, -2, -1)]]
    P.append(T.extrude_profile(name + "_fender", fpts, 0.2, blk, bevel=0.01, segs=2))
    # round headlight + bars + exhaust
    P.append(T.prim("sphere", name + "_hlbody", chrome, loc=(0, yF + 0.22, 0.88), scale=(0.085, 0.07, 0.085), sub=1))
    hl = T.prim("cyl", name + "_hl", m("headlight", "f4f6ff", emit=1.0, rim=0), loc=(0, yF + 0.155, 0.88), rot=(D(90), 0, 0), scale=(0.07, 0.07, 0.008))
    hl["no_outline"] = True
    P.append(hl)
    for sx in (-1, 1):
        P.append(T.to_mesh(T.tube(name + f"_bar{sx}", [(0, -0.43, 1.02), (sx * 0.2, -0.45, 1.05), (sx * 0.34, -0.36, 1.05)], [0.012] * 3, blk)))
        P.append(T.prim("cyl", name + f"_grip{sx}", m("grip", "2b2622"), loc=(sx * 0.35, -0.36, 1.05), rot=(0, D(90), 0), scale=(0.018, 0.018, 0.05)))
    for k, z in enumerate((0.3, 0.25)):
        P.append(T.to_mesh(T.tube(name + f"_pipe{k}", [(0.12, -0.15, 0.5 - k * 0.04), (0.18, 0.1, z), (0.17, 0.7, z + 0.02)], [0.026] * 3, chrome)))
    P.append(T.prim("cube", name + "_taillight", m("taillight", "ff2a3a", emit=1.0, rim=0), loc=(0, yR + 0.3, 0.6), scale=(0.035, 0.01, 0.015)))
    for sx in (-1, 1):
        P.append(T.prim("cyl", name + f"_peg{sx}", chrome, loc=(sx * 0.18, -0.02, 0.33), scale=(0.012, 0.012, 0.05), rot=(0, D(90), 0)))
    root = T.empty(name)
    for p in P:
        p.parent = root
    mounts = dict(seat=Vector((0, 0.16, 0.82)), grips=Vector((0.35, -0.36, 1.05)), pegs=Vector((0.18, -0.02, 0.33)), pose="ride_bobber")
    return root, mounts


def cruiser(name="cruiser", sticker_level=3):
    """His rebuilt bike. Long, low, raked; the old red tank (scratched) + worn sticker."""
    P = []
    R = 0.33
    yF, yR = -0.95, 0.72
    body = m("cr_olive", "3d4038", gloss=0.4)
    blk = m("cr_black", "17161b", gloss=0.5)
    chrome = m("chrome", "cfd2d8", gloss=1.0)
    red = m("sb_red_c8202c", "c8202c", gloss=0.9)
    P += wheel(name + "_fw", yF, R, 0.07, style="wire", disc=1, rim_col="17161b")
    P += wheel(name + "_rw", yR, R, 0.09, style="cast", disc=1, rim_col="17161b")
    top = (0, yF + 0.5, 1.02)
    P += fork(name, (0, yF, R), top, 0.028, chrome)
    for sx in (-0.08, 0.08):
        P.append(T.to_mesh(T.tube(name + f"_frame{sx}", [(sx, -0.48, 0.98), (sx, -0.05, 0.86), (sx, 0.35, 0.6), (sx, yR, R)], [0.022] * 4, blk)))
        P.append(T.to_mesh(T.tube(name + f"_down{sx}", [(sx, -0.48, 0.94), (sx, -0.42, 0.28), (sx, 0.25, 0.22), (sx, yR, R)], [0.022] * 4, blk)))
    # V-twin engine
    eng = m("engine_silver", "a7a9b0", gloss=0.7)
    P.append(T.prim("cube", name + "_crank", blk, loc=(0, -0.08, 0.34), scale=(0.15, 0.22, 0.12), bevel=0.04, sub=1))
    for k, ang in enumerate((-28, 28)):
        c = T.prim("cyl", name + f"_cyl{k}", eng, loc=(0, -0.08 + (-0.1 if k == 0 else 0.1), 0.55), rot=(D(ang), 0, 0), scale=(0.075, 0.075, 0.13))
        P.append(c)
        for f in range(4):
            P.append(T.prim("cyl", name + f"_cfin{k}{f}", eng, loc=(0, -0.08 + (-0.1 if k == 0 else 0.1) + (-0.03 if k == 0 else 0.03) * f * 0.6, 0.5 + f * 0.04),
                            rot=(D(ang), 0, 0), scale=(0.095, 0.095, 0.008)))
    # the OLD superbike tank, kept: red with the crash scratch
    P.append(T.extrude_profile(name + "_tank", [(-0.55, 0.9), (-0.45, 1.04), (-0.27, 1.08), (-0.09, 1.02), (-0.03, 0.88), (-0.45, 0.84)],
                               [0.2, 0.3, 0.33, 0.3, 0.26, 0.24], red, bevel=0.05, segs=4))
    P.append(T.to_mesh(T.tube(name + "_scratch", [(0.15, -0.46, 1.01), (0.168, -0.33, 1.0), (0.155, -0.18, 0.95)], [0.004, 0.006, 0.003],
                              m("scratch", "e9e2d6", rim=0))))
    pth = os.path.join(TEX, f"sticker_{sticker_level}.png")
    if os.path.exists(pth):
        st = T.prim("plane", name + "_sticker", T.image_mat(f"sticker{sticker_level}", pth), loc=(0.168, -0.26, 0.985), scale=(0.045, 0.045, 1))
        st.rotation_euler = (D(90), 0, D(90))
        st.rotation_euler = (D(90) - D(12), 0, D(90))
        st["no_outline"] = True
        P.append(st)
    # low seat, big rear fender, footboards, pullback bars, long pipes
    P.append(T.prim("sphere", name + "_seat", m("leather_black", "201c1a", gloss=0.2), loc=(0, 0.1, 0.72), scale=(0.17, 0.24, 0.05), sub=1))
    P.append(T.extrude_profile(name + "_fender", [(0.3, 0.62), (0.55, 0.76), (0.85, 0.74), (1.1, 0.5), (1.12, 0.4), (1.0, 0.44), (0.8, 0.64), (0.55, 0.66), (0.32, 0.56)],
                               0.26, body, bevel=0.06, segs=4))
    P.append(T.extrude_profile(name + "_ffender", [(yF - 0.3, 0.42), (yF - 0.15, 0.6), (yF + 0.15, 0.62), (yF + 0.3, 0.46), (yF + 0.22, 0.44), (yF, 0.56), (yF - 0.22, 0.4)],
                               0.17, body, bevel=0.04, segs=3))
    for sx in (-1, 1):
        P.append(T.prim("cube", name + f"_board{sx}", blk, loc=(sx * 0.26, -0.42, 0.32), scale=(0.07, 0.15, 0.012), bevel=0.01))
        P.append(T.to_mesh(T.tube(name + f"_bar{sx}", [(0, -0.6, 1.08), (sx * 0.25, -0.58, 1.14), (sx * 0.36, -0.4, 1.1)], [0.014] * 3, chrome)))
        P.append(T.prim("cyl", name + f"_grip{sx}", m("grip", "2b2622"), loc=(sx * 0.37, -0.38, 1.1), rot=(D(20), D(90), 0), scale=(0.018, 0.018, 0.05)))
    for k in range(2):
        P.append(T.to_mesh(T.tube(name + f"_pipe{k}", [(0.12, -0.2 + k * 0.18, 0.55 - k * 0.1), (0.2, 0.15, 0.3 - k * 0.05), (0.2, 0.95, 0.33 - k * 0.06)],
                                  [0.03] * 3, chrome)))
    P.append(T.prim("sphere", name + "_hlbody", chrome, loc=(0, -0.72, 0.9), scale=(0.1, 0.08, 0.1), sub=1))
    hl = T.prim("cyl", name + "_hl", m("headlight", "f4f6ff", emit=1.0, rim=0), loc=(0, -0.795, 0.9), rot=(D(90), 0, 0), scale=(0.085, 0.085, 0.008))
    hl["no_outline"] = True
    P.append(hl)
    P.append(T.prim("cube", name + "_taillight", m("taillight", "ff2a3a", emit=1.0, rim=0), loc=(0, yR + 0.42, 0.62), scale=(0.04, 0.01, 0.015)))
    root = T.empty(name)
    for p in P:
        p.parent = root
    mounts = dict(seat=Vector((0, 0.08, 0.76)), grips=Vector((0.37, -0.38, 1.1)), pegs=Vector((0.26, -0.42, 0.33)), pose="ride_cruiser")
    return root, mounts


BIKES = {"superbike": superbike, "bobber": bobber, "cruiser": cruiser, "wreck": lambda: superbike("wreck", wrecked=True)}
