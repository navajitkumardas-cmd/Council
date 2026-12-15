"""Stage 4 — shot renderer. Turns one shot spec + a local time into a frame:
parallax location layers, live fires and neon, depth-sorted fighters / Hush /
drone, effects, foreground layers, plus the close-up "insert" scenes."""
import math

from PIL import Image, ImageFilter, ImageDraw

from . import assets
from .core import Cam, Frame, H, W, clamp, ease, keys, lerp, mix, mul, rgba, rng
from .fx import FX, neon
from .rig import HEIGHT, OUTFIT, SIG, Light, drone, fighter, hush_figure, hush_tide, part, pose_at, scarf


def timewarp(shot, u):
    tw = shot.get("timewarp")
    return keys(tw, u, smooth=False) if tw else u


def cam_at(shot, u, lt):
    x, y, z = keys(shot.get("cam", [[0, (640, 360, 1.0)]]), u)
    amp = keys(shot.get("shake", 0), u) if isinstance(shot.get("shake"), list) else shot.get("shake", 0)
    r = rng("shake", shot["id"], int(lt * 24))
    sx = r.uniform(-1, 1) * amp
    sy = r.uniform(-1, 1) * amp
    return Cam(x, y, z, sx, sy)


def light_of(shot):
    l = shot.get("light", {})
    return Light(l.get("dir", (-0.6, -0.8)), l.get("key", "#FFB27A"), l.get("ambient", "#22304C"), l.get("amount", 1.0))


def actor_state(a, u, lt):
    s = dict(a)
    for k in ("x", "y", "alpha", "power", "rim", "wind"):
        if k in a:
            s[k] = keys(a[k], u)
    s["h"] = HEIGHT[a["who"]] * keys(a.get("scale", 2.0), u)
    p = a.get("pose", "stand")
    if p == "run":
        ph = (math.sin(lt * a.get("cadence", 9)) + 1) / 2
        s["pose"] = pose_at([[0, "run_a"], [1, "run_b"]], ph)
    else:
        s["pose"] = pose_at(p, u)
    s["facing"] = keys(a.get("facing", "front"), u) if isinstance(a.get("facing"), list) else a.get("facing", "front")
    return s


def render_location(shot, u, lt, build_dir):
    loc = assets.load(shot["loc"], build_dir)
    cam = cam_at(shot, u, lt)
    fr = Frame(Image.new("RGB", (W, H)))
    light = light_of(shot)
    layers = loc["layers"]
    near = [l for l in layers if l[1] > 1.0]
    for name, dep, img in layers:
        if dep <= 1.0:
            fr.paste(cam.layer(img, dep))
            if name in ("far", "city", "row1", "row2", "mid") or (dep < 1.0 and name.startswith("row")):
                pass
    # live fire flicker on the painted city
    fk = shot.get("fires", 1.0)
    for i, (fx_, fy, fs, dep) in enumerate(loc["fires"]):
        fl = 0.7 + 0.3 * math.sin(lt * (5 + i % 4) + i)
        fr.gl(cam, fx_, fy, fs * 1.4, "#FF6A1A", 0.9 * fl * fk, dep)
        fr.gl(cam, fx_, fy, fs * 0.5, "#FFC07A", 0.7 * fl * fk, dep)
    if loc.get("street_glow"):
        fr.glline(cam, loc["street_glow"], "#FF8A3D", 40, 0.9, 0.7)
    if loc.get("neon"):
        on = keys(shot.get("neon", 1.0), u)
        neon(fr, cam, lt, loc["neon"]["box"], on, loc["neon"]["d"])
    # depth-sorted actors
    items = []
    for a in shot.get("actors", []):
        st = actor_state(a, u, lt)
        items.append((st["y"], "fighter", st))
    for hsp in shot.get("hush", []):
        if hsp["type"] == "tide":
            top = keys(hsp["top"], u)
            items.append((top, "tide", dict(hsp, top=top)))
        else:
            items.append((keys(hsp["y"], u), "hfig", hsp))
    if shot.get("drone"):
        dsp = shot["drone"]
        items.append((keys(dsp["y"], u) + 400, "drone", dsp))
    for _, kind, st in sorted(items, key=lambda i: i[0]):
        if kind == "fighter":
            neck = fighter(fr, cam, lt, st, light)
            if neck and st.get("scarf", True):
                scarf(fr, cam, lt, neck, st["h"], st.get("wind", 1.0), int(255 * st.get("alpha", 1.0)), light)
        elif kind == "tide":
            hush_tide(fr, cam, lt, st["top"], st.get("seed", 1), st.get("n", 30), fig_h=tuple(st.get("fig_h", (70, 150))),
                      alpha=keys(st.get("alpha", 1.0), u))
        elif kind == "hfig":
            hush_figure(fr, cam, lt, keys(st["x"], u), keys(st["y"], u), keys(st.get("h", 200), u), st.get("seed", 0),
                        keys(st.get("alpha", 1.0), u))
        elif kind == "drone":
            drone(fr, cam, lt, keys(st["x"], u), keys(st["y"], u), keys(st.get("r", 14), u), st.get("spin", 1.0))
    for f in shot.get("fx", []):
        FX[f["type"]](fr, cam, lt, f)
    for name, dep, img in near:
        fr.paste(cam.layer(img, dep))
    return fr


# ------------------------------------------------------------------ inserts (close-ups)
def bokeh_bg(top, bottom, seed, cols):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix(top, bottom, y / H))
    r = rng("bokeh", seed)
    ov = Image.new("RGB", (W, H))
    od = ImageDraw.Draw(ov)
    for _ in range(26):
        x, y, s = r.uniform(0, W), r.uniform(0, H), r.uniform(30, 110)
        od.ellipse([x - s, y - s, x + s, y + s], fill=mul(r.choice(cols), r.uniform(0.25, 0.6)))
    ov = ov.filter(ImageFilter.GaussianBlur(18))
    from PIL import ImageChops
    return ImageChops.add(img, ov)


class FlatCam(Cam):
    pass


def ins_fist(shot, u, lt):
    fr = Frame(bokeh_bg("#0B1426", "#2A1A20", 4, ["#FF6A1A", "#FF3D7F", "#FFBE78"]))
    cam = Cam(640, 380, keys(shot.get("zoom", 1.0), u))
    light = Light((-0.5, -0.8), "#FFB27A", "#22304C")
    k = ease(u)
    # forearm + gauntlet
    part(fr, cam, [(-100, 820), (380, 560), (470, 700), (40, 900)], OUTFIT["kai"]["top"], light, SIG["kai"])
    part(fr, cam, [(400, 330), (860, 300), (900, 610), (430, 650)], "#5A4030", light, SIG["kai"], width=4)
    for i in range(4):  # knuckle plates
        y = 350 + i * 68
        part(fr, cam, [(820, y), (930, y + 8), (925, y + 60), (815, y + 55)], "#6A4A36", light, SIG["kai"], width=3)
        fr.d.line(cam.pts([(440, y + 20), (800, y + 10)]), fill=rgba(mix("#FF8A3D", "#FFF0C0", k), 120 + 135 * k), width=7)
        fr.glline(cam, [(440, y + 20), (800, y + 10)], "#FF8A3D", 30, 0.4 + 0.9 * k)
    fr.gl(cam, 660, 470, 260 + 260 * k, SIG["kai"], 0.3 + 0.8 * k)
    FX["embers"](fr, cam, lt, dict(n=50, area=(300, 150, 1000, 700), speed=90, seed=4))
    return fr


def ins_eyes(shot, u, lt):
    fr = Frame(Image.new("RGB", (W, H), (42, 16, 40)))
    cam = Cam()
    light = Light((-0.3, -0.9), "#FF9A6A", "#4B1D3F")
    skin = OUTFIT["kai"]["skin"]
    part(fr, cam, [(-50, 150), (1330, 150), (1330, 600), (-50, 600)], skin, light, None, ink=False)
    part(fr, cam, [(-50, 120), (1330, 120), (1330, 230), (-50, 250)], OUTFIT["kai"]["hair"], light, SIG["kai"])  # hair fringe
    k = ease(u)
    for ex in (400, 880):
        fr.d.polygon([(ex - 170, 380), (ex - 60, 318), (ex + 80, 320), (ex + 170, 372), (ex + 60, 430), (ex - 80, 432)], fill=rgba("#EDE4DA"))
        fr.d.ellipse([ex - 62, 318, ex + 62, 432], fill=rgba("#4A2614"))
        fr.d.ellipse([ex - 28, 345, ex + 28, 405], fill=rgba("#08060A"))
        fr.d.ellipse([ex + 10, 340, ex + 26, 356], fill=rgba("#FFFFFF", 230))
        # reflection of the Hush rising in the iris
        top = 432 - 70 * k
        fr.d.polygon([(ex - 55, 432), (ex - 50, top + 8), (ex - 20, top), (ex + 10, top + 10), (ex + 40, top + 2), (ex + 55, 432)], fill=rgba("#0E0E14", 235))
        fr.d.line([(ex - 10, top + 12), (ex - 4, top + 24), (ex - 9, top + 34)], fill=rgba("#E8E6F0", 230), width=2)
        fr.d.line([(ex - 190, 360), (ex - 60, 300), (ex + 90, 298), (ex + 190, 350)], fill=rgba("#120A08"), width=7)  # lid line
        fr.d.line([(ex - 170, 270), (ex + 150, 250 + (ex - 640) * 0.02)], fill=rgba(OUTFIT["kai"]["hair"]), width=22)  # brow
    fr.gl(cam, 640, 600, 300, SIG["kai"], 0.5)
    return fr


def ins_blade(shot, u, lt):
    fr = Frame(bokeh_bg("#1A0A1E", "#4B1D3F", 7, ["#7B3FE4", "#FF3D7F"]))
    cam = Cam()
    light = Light((0.4, -0.9), "#B89AFF", "#2A0F2E")
    part(fr, cam, [(80, 760), (470, 470), (560, 560), (220, 800)], OUTFIT["noor"]["top"], light, SIG["noor"], width=4)
    for i in range(3):
        t = 0.3 + i * 0.2
        p0 = (lerp(150, 515, t), lerp(780, 515, t))
        fr.d.line([(p0[0] - 40, p0[1] - 40), (p0[0] + 40, p0[1] + 40)], fill=rgba(SIG["noor"]), width=14)
    part(fr, cam, [(470, 440), (600, 410), (660, 470), (580, 560), (500, 540)], OUTFIT["noor"]["skin"], light, SIG["noor"], width=4)
    k = ease(u * 1.3)
    tip = (lerp(640, 1180, k), lerp(430, 90, k))
    blade = [(610, 420), (680, 470), tip]
    fr.d.polygon(blade, fill=rgba("#7B3FE4", 235))
    fr.d.line([(640, 440), tip], fill=rgba("#E6D8FF", 255), width=3)
    fr.glpoly(cam, blade, "#9B6BFF", 1.3)
    r = rng("shards", 1)
    for i in range(20):
        q = r.random() * k
        px, py = lerp(640, tip[0], q) + r.uniform(-50, 50), lerp(440, tip[1], q) + r.uniform(-50, 50)
        fr.d.polygon([(px, py - 6), (px + 4, py), (px, py + 6), (px - 4, py)], fill=rgba("#C9B0FF", 200))
    return fr


def ins_face(shot, u, lt):
    who = shot["insert"]["who"]
    fr = Frame(bokeh_bg(shot["insert"].get("top", "#0B1426"), shot["insert"].get("bottom", "#22304C"), 9,
                        shot["insert"].get("bokeh", ["#FFC23D", "#FF6A1A"])))
    z = keys(shot.get("zoom", [[0, 1.0], [1, 1.08]]), u)
    cam = Cam(640, 360, z)
    l = shot.get("light", {})
    light = Light(l.get("dir", (0.6, -0.6)), l.get("key", "#FFC23D"), l.get("ambient", "#22304C"))
    h = 2400
    a = dict(who=who, x=640, y=330 + 0.915 * h, h=h, facing="front", pose=pose_at("stand", 0),
             power=keys(shot["insert"].get("power", 0.0), u), rim=1.0)
    fighter(fr, cam, lt, a, light)
    hx, hy, r = 640, 330, h * 0.068
    # mouth
    smile = shot["insert"].get("smile", 0.0)
    fr.d.arc(cam.box(hx - r * 0.22, hy + r * 0.45 - r * 0.1 * smile, hx + r * 0.22, hy + r * 0.62 + r * 0.1 * smile), 20, 160,
             fill=rgba("#3A1A12"), width=max(2, int(cam.l(4))))
    if shot["insert"].get("tears"):
        k = ease((u - 0.2) / 0.6)
        for s in (-1, 1):
            ex = hx + s * r * 0.38
            pts = [(ex + s * 4, hy + r * 0.25), (ex + s * 6, hy + r * 0.25 + r * 0.6 * k)]
            fr.d.line(cam.pts(pts), fill=rgba("#FFF0C0", 230), width=max(2, int(cam.l(4))))
            fr.glline(cam, pts, SIG["maya"], 16, 0.8 * k)
    glow = keys(shot["insert"].get("glow", 0.0), u)
    if glow:
        fr.gl(cam, 640 + 300, 420, 700, SIG["maya"], glow)
    return fr


def ins_petal(shot, u, lt):
    fr = Frame(bokeh_bg("#FFB38A", "#7A5070", 11, ["#FFD08A", "#FFC23D", "#FFFFFF"]))
    cam = Cam()
    light = Light((0.7, -0.6), "#FFD08A", "#53385A")
    skin = OUTFIT["kai"]["skin"]
    # open hand, palm up
    part(fr, cam, [(200, 800), (520, 540), (640, 640), (360, 820)], OUTFIT["kai"]["top"], light, SIG["kai"], width=4)
    part(fr, cam, [(500, 520), (840, 470), (900, 560), (560, 640)], skin, light, SIG["maya"], width=4)
    for i in range(4):
        x0 = 600 + i * 70
        part(fr, cam, [(x0, 500 - i * 6), (x0 + 50, 490 - i * 6), (x0 + 60, 420 - i * 10), (x0 + 20, 410 - i * 10)], skin, light, SIG["maya"], width=3)
    land = clamp(u / 0.5)
    px = 720 + math.sin(lt * 1.5) * 60 * (1 - land)
    py = lerp(-40, 470, ease(land))
    ang = lt * 2 * (1 - land)
    fr.d.polygon([(px - 14 * math.cos(ang), py - 6), (px, py - 12), (px + 14 * math.cos(ang), py - 2), (px, py + 6)], fill=rgba("#FFE29A"))
    fr.gl(cam, px, py, 90 + 60 * land, SIG["maya"], 1.0)
    fade = clamp((u - 0.55) / 0.2)
    if fade > 0:
        black = Image.new("RGB", (W, H))
        fr.img = Image.blend(fr.finish(), black, fade)
        fr.d = ImageDraw.Draw(fr.img, "RGBA")
        fr.glow = Image.new("RGB", (W // 2, H // 2))
        fr.g = ImageDraw.Draw(fr.glow)
        tk = clamp((u - 0.68) / 0.15)
        if tk > 0:
            from PIL import ImageFont
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 96)
            txt = "LAST LIGHT"
            tw = fr.d.textlength(txt, font=f)
            fr.d.text((W / 2 - tw / 2, H / 2 - 60), txt, font=f, fill=rgba("#FFE6B0", 255 * tk))
            fr.gl(cam, 640, 360, 420, SIG["maya"], 0.6 * tk)
    return fr


INSERTS = dict(fist=ins_fist, eyes=ins_eyes, blade=ins_blade, face=ins_face, petal=ins_petal)


def render(shot, lt, build_dir):
    u0 = clamp(lt / shot["dur"])
    u = timewarp(shot, u0)
    lt_w = u * shot["dur"]
    if shot.get("insert"):
        fr = INSERTS[shot["insert"]["type"]](shot, u, lt_w)
        for f in shot.get("fx", []):
            FX[f["type"]](fr, Cam(), lt_w, f)
    else:
        fr = render_location(shot, u, lt_w, build_dir)
    img = fr.finish()
    return img, fr.flash
