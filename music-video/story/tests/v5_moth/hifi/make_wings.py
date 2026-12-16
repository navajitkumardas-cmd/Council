"""High-fidelity moth-man wings, painted procedurally (no source image), in the user's design:
luna-green panels that glow from inside, maroon veins and margin, a yellow inner rim,
one eyespot per wing, long trailing hindwing tails. Output: RGBA textures at 4K.
Usage: python3 make_wings.py OUT_DIR"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageFilter

R = 4096                      # texture size
U = R / 1000.0                # design units -> pixels


def spline(pts, n=60, closed=True):
    """Catmull-Rom through control points -> smooth outline."""
    P = [np.array(p, float) for p in pts]
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out)


def px(a):
    return (np.asarray(a) * U).astype(np.int32)


def paint_wing(outline, root, vein_ends, eye, eye_r, tail_from=None, seed=0, cell=None):
    rng = np.random.default_rng(seed)
    mask = np.zeros((R, R), np.uint8)
    cv2.fillPoly(mask, [px(outline)], 255, cv2.LINE_AA)
    # veins: curved strokes from the root to the margin, plus a cross vein closing the discal cell
    veins = np.zeros((R, R), np.uint8)
    for k, path in enumerate(vein_ends):          # each vein: a list of points (trunk -> branch -> margin)
        path = [np.array(q, float) for q in path]
        if k >= 0 and len(path) > 1 and not np.allclose(path[0], path[-1]):
            dv = path[-1] - path[-2]; path[-1] = path[-1] + dv / (np.linalg.norm(dv) + 1e-6) * 70   # run out to the margin
        curve = spline(path, n=40, closed=False)
        w = int(U * (8.5 if k < 2 else 6))
        cv2.polylines(veins, [px(curve)], False, 255, w, cv2.LINE_AA)
    if cell is not None:
        cv2.polylines(veins, [px(spline(cell, n=30))], True, 255, int(U * 6), cv2.LINE_AA)
    # margin band
    edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((int(U * 20), int(U * 20)), np.uint8))
    inner = cv2.erode(mask, np.ones((int(U * 16), int(U * 16)), np.uint8))
    rim = cv2.subtract(cv2.erode(mask, np.ones((int(U * 9), int(U * 9)), np.uint8)), cv2.erode(mask, np.ones((int(U * 30), int(U * 30)), np.uint8)))
    lines = cv2.bitwise_or(veins, cv2.subtract(mask, inner)) & mask
    # panels glow from inside: brightness from distance to the nearest vein/edge
    free = cv2.bitwise_and(inner, cv2.bitwise_not(veins))
    dist = cv2.distanceTransform((free > 0).astype(np.uint8), cv2.DIST_L2, 5)
    dn = np.clip(dist / (U * 38), 0, 1) ** 0.7
    deep = np.array([28, 96, 46], np.float32); mid_c = np.array([92, 196, 84], np.float32); hot = np.array([214, 246, 132], np.float32)
    col = deep + (mid_c - deep) * np.clip(dn * 2, 0, 1)[..., None]
    col = col + (hot - col) * np.clip(dn * 2 - 1, 0, 1)[..., None]
    # dusty painterly variation (scales), low frequency + fine
    noise = cv2.GaussianBlur(rng.normal(0, 1, (R // 16, R // 16)).astype(np.float32), (0, 0), 2)
    noise = cv2.resize(noise, (R, R), interpolation=cv2.INTER_CUBIC)
    fine = cv2.GaussianBlur(rng.normal(0, 1, (R, R)).astype(np.float32), (0, 0), 1.2)
    pol = rng.normal(0, 1, (720, 1024)).astype(np.float32)           # rows = angle, cols = radius
    pol = cv2.GaussianBlur(pol, (0, 0), sigmaX=22, sigmaY=1.4)          # long along the radius: brush strokes
    streak = cv2.warpPolar(pol, (R, R), (root[0] * U, root[1] * U), R * 1.3, cv2.WARP_INVERSE_MAP | cv2.WARP_POLAR_LINEAR)
    streak /= (streak.std() + 1e-6)
    col *= (1 + 0.05 * noise + 0.04 * fine + 0.07 * streak)[..., None]
    # yellow rim just inside the maroon margin (the painting's yellow edges)
    rimf = cv2.GaussianBlur(rim.astype(np.float32) / 255, (0, 0), U * 2)
    col += (np.array([235, 222, 90], np.float32) - col) * (0.95 * np.clip(rimf * 1.6, 0, 1))[..., None]
    # maroon veins and margin, with a soft dark halo so panels read as stained glass
    lf = cv2.GaussianBlur(lines.astype(np.float32) / 255, (0, 0), 1.5)
    halo = cv2.GaussianBlur(lines.astype(np.float32) / 255, (0, 0), U * 6)
    col *= (1 - 0.35 * halo)[..., None]
    maroon = np.array([88, 30, 34], np.float32) * (1 + 0.15 * noise)[..., None]
    col = col * (1 - lf[..., None]) + maroon * lf[..., None]
    # eyespot: maroon ring, yellow ring, violet centre, white crescent
    ex, ey = eye
    yy, xx = np.mgrid[0:R, 0:R].astype(np.float32)
    d = np.hypot(xx - ex * U, (yy - ey * U) * 1.25) / (eye_r * U)
    def ring(lo, hi, c, soft=0.06):
        m = np.clip((d - lo) / soft, 0, 1) * np.clip((hi - d) / soft, 0, 1)
        return m[..., None], np.array(c, np.float32)
    for lo, hi, c in [(0.0, 1.15, (70, 24, 30)), (0.0, 0.92, (240, 214, 70)), (0.0, 0.62, (120, 96, 170)), (0.0, 0.40, (64, 50, 120))]:
        m, c = ring(lo, hi, c)
        col = col * (1 - m) + c * m
    cres = np.clip((0.5 - np.hypot(xx - (ex - eye_r * 0.18) * U, (yy - (ey - eye_r * 0.12) * U) * 1.25) / (eye_r * U)) / 0.05, 0, 1)
    cres *= np.clip((np.hypot(xx - (ex - eye_r * 0.05) * U, (yy - ey * U) * 1.25) / (eye_r * U) - 0.36) / 0.04, 0, 1)
    col = col * (1 - cres[..., None]) + np.array([250, 250, 240], np.float32) * cres[..., None]
    # tail: hindwing streamers go yellow toward the tip, as painted
    if tail_from is not None:
        t = np.clip((yy / U - tail_from) / 260.0, 0, 1)
        col += (np.array([220, 205, 80], np.float32) - col) * (0.55 * t * (1 - lf))[..., None]
    a = cv2.GaussianBlur(mask, (0, 0), 1.0)
    rgba = np.dstack([np.clip(col, 0, 255).astype(np.uint8)[..., ::-1][..., ::-1], a])
    return rgba


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    # FOREWING (moon-moth, falcate): straight leading edge up to a hooked apex, long outer margin
    fore = spline([(60, 945), (150, 760), (300, 520), (480, 300), (660, 120), (790, 40), (845, 60),
                   (830, 150), (800, 330), (760, 520), (700, 690), (600, 820), (430, 905), (230, 955)])
    C = (330, 640)                      # where the trunks branch (the discal cell)
    fore_v = [[(70, 935), (300, 560), (560, 260), (800, 70)],                   # costa-side trunk
              [(70, 935), (210, 800), C],                                         # main trunk to the cell
              [C, (470, 470), (650, 230), (815, 120)], [C, (520, 470), (720, 300), (835, 230)],
              [C, (560, 530), (760, 420)], [C, (540, 600), (735, 590)],
              [C, (480, 680), (650, 760)], [(70, 935), (300, 840), (470, 885)]]
    fcell = [(C[0] - 70, C[1] + 40), (C[0] - 10, C[1] - 60), (C[0] + 60, C[1] - 20), (C[0] + 20, C[1] + 60)]
    fw = paint_wing(fore, (70, 935), fore_v, eye=(500, 560), eye_r=44, seed=1, cell=fcell)
    # HINDWING: broad lobe, then the long streamer tail
    hind = spline([(60, 60), (300, 40), (520, 110), (640, 250), (620, 400), (560, 520), (590, 680),
                   (680, 830), (760, 950), (700, 975), (590, 880), (470, 720), (380, 560), (230, 400), (100, 230)])
    H = (300, 260)
    hind_v = [[(70, 70), (300, 60), (560, 140)], [(70, 70), (180, 160), H],
              [H, (470, 230), (630, 300)], [H, (460, 330), (600, 450)],
              [H, (420, 420), (540, 600), (650, 800), (730, 945)], [H, (350, 450), (450, 640)],
              [(70, 70), (180, 280), (290, 450)]]
    hw = paint_wing(hind, (70, 70), hind_v, eye=(450, 330), eye_r=40, tail_from=520, seed=2)
    Image.fromarray(fw, "RGBA").save(os.path.join(out, "forewing.png"))
    Image.fromarray(hw, "RGBA").save(os.path.join(out, "hindwing.png"))
    prev = Image.new("RGBA", (2048, 1024), (10, 10, 12, 255))
    prev.alpha_composite(Image.fromarray(fw, "RGBA").resize((1024, 1024), Image.LANCZOS), (0, 0))
    prev.alpha_composite(Image.fromarray(hw, "RGBA").resize((1024, 1024), Image.LANCZOS), (1024, 0))
    prev.convert("RGB").save(os.path.join(out, "wings_preview.jpg"), quality=90)
    print("ok")


if __name__ == "__main__":
    main()
