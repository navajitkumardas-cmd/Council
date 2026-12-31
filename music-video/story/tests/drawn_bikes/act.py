"""The user's drawn bikes, moving. 24 pictures a second. python3 act.py FIRST LAST | - - 10,50 -> out/b_###.png
0-83 his bike wakes | 84-167 her bike wakes | 168-263 he rides | 264-335 both, lamp to lamp"""
import sys, os, cv2, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../drawn_leads'); sys.path.insert(0, D)
import act as A; HERE = os.getcwd(); os.chdir(D); import act2 as A2; os.chdir(HERE)
from act import ss, g2, W, H; from act2 import over, sp, keys, cam, twinkle, petals, edge, gust
import parts as Pt
ld = lambda n: cv2.imread(f'out/{n}.png', -1).astype(np.float32) / 255
I = {n: dict(body=ld(n + '_body'), w=[ld(n + '_w0'), ld(n + '_w1')]) for n in ('his', 'hers')}; RID = ld('rider'); V, U = np.mgrid[0:H, 0:W].astype(np.float32); K = Pt.K
pm = lambda i: np.dstack([i[..., :3] * i[..., 3:], i[..., 3]]).astype(np.float32)
for n in I: I[n]['body'] = pm(I[n]['body']); I[n]['w'] = [pm(w) for w in I[n]['w']]
RID = pm(RID)
def put(im, M, blur=.0): s = np.sqrt(abs(np.linalg.det(M[:, :2]))); p = cv2.GaussianBlur(im, (0, 0), max(.01, .42 / s)) if s < .8 else im; return np.clip(cv2.warpAffine(p, np.float32(M), (W, H), flags=cv2.INTER_CUBIC), 0, 1)
def frame(n, foot, sc, flip, pitch=0., lift=0.):
    """sheet pixel -> picture. foot = ground point under the middle of the bike, sc = picture pixels per sheet pixel."""
    B = Pt.BIKE[n]; (ax, ay, r), (bx, by, r2) = B['wheels']; mx = (ax + bx) / 2; gy = max(ay + r, by + r2) - 1; f = -1 if flip else 1; c, s = np.cos(pitch), np.sin(pitch); L = np.array([[f * c, -s], [f * s, c]]) * sc; t = np.array(foot) - L @ np.array([mx, gy]) - [0, lift]; return L, t
def pt(F, p): return F[0] @ np.array(p, float) + F[1]
def draw(n, foot, sc, flip, spin=None, shake=(0, 0), pitch=0., rider=None):
    """body rides on its springs (shake, pitch), wheels stay on the road. spin = (angle, smear) turns the wheels."""
    B = Pt.BIKE[n]; x0, y0 = B['box'][:2]; Fw = frame(n, foot, sc, flip); Fb = frame(n, (foot[0] + shake[0], foot[1]), sc, flip, pitch, shake[1]); o = np.zeros((H, W, 4), np.float32)
    for (cx, cy, r), w in zip(B['wheels'], I[n]['w']):
        S = w.shape[0]; c = pt(Fw, (cx, cy)); k = sc / K; f = -1 if flip else 1; acc = np.zeros((H, W, 4), np.float32); N = 1 if spin is None else 13
        for q in range(N):
            a = 0 if spin is None else (spin[0] + spin[1] * (q / (N - 1) - .5)) * (1 if flip else -1); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ np.diag([f, 1.]) * k; acc += put(w, np.hstack([R, (c - R @ [S / 2, S / 2])[:, None]]))
        back = np.clip(r * sc * .66 - np.hypot(U - c[0], V - c[1]), 0, 1) * .30; o = over4(o, np.dstack([np.zeros((H, W, 3), np.float32) + .02, np.ones((H, W), np.float32)]) * back[..., None]); o = over4(o, acc / N)
    L, t = Fb; b = put(I[n]['body'], np.hstack([L / K, (t + L @ [x0, y0])[:, None]])); o = over4(o, b)
    if rider: o = over4(o, rider(Fb, sc))
    return o, Fb
over4 = lambda b, o: b * (1 - o[..., 3:]) + o
def ride_him(t):
    def f(F, sc):
        # rider sheet -> flipped bike sheet: hub to hub distance decides the size; hands, seat and pegs then agree
        k = 454 / 717; a = np.array([[-k, 0], [0, k]]); rear = np.array([658., 362.]); T = rear - a @ np.array([320., 585.]) + [0, -7]; L = F[0] @ a; tt = F[0] @ T + F[1]; h, w = RID.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = x / 2 + 415, y / 2 + 20
        # wind: jacket tail and back flutter, collar, breath, helmet turns a touch
        tail = np.exp(-((X - 440) / 34) ** 2 - ((Y - 205) / 38) ** 2); back = ss(X, 640, 480) * np.exp(-((Y - 165) / 42) ** 2) if False else (1 - ss(X, 470, 640)) * np.exp(-((Y - 175) / 42) ** 2); hd = ss(X, 672, 700) * (1 - ss(Y, 165, 215)); G = .8 + .4 * np.sin(t * 5)
        dy = tail * G * (5.5 * np.sin(t * 23) + 3 * np.sin(t * 37 + 1)) + back * 1.7 * np.sin(t * 27 - X * .06) + (1 - ss(Y, 210, 330)) * 1.0 * np.sin(t * 13); dx = tail * G * 3.5 * np.sin(t * 19 + 2) - hd * 1.1 * np.sin(t * 1.7); dy += hd * (1.3 * np.sin(t * 2.3) + (X - 700) * .016 * np.sin(t * 1.7))
        p = cv2.remap(RID, (x - dx * 2).astype(np.float32), (y - dy * 2).astype(np.float32), cv2.INTER_LINEAR); M = L / 2; return put(p, np.hstack([M, (tt + L @ [415, 20])[:, None]]))
    return f
def tone(o, sweep=None, warm=0., amb=1., glow=()):
    """Night on the day drawing, a band of light that slides along the paint, and lamps that spill on it."""
    a = o[..., 3:]; c = o[..., :3] / np.maximum(a, 1e-3); L = c.mean(2, keepdims=True); c = np.clip(c * 1.10 - L * .10, 0, 1); top = ss(V, 640, 250)[..., None] if False else (1 - ss(V, 280, 650))[..., None]; n = c * np.array([.92, .60, .55], np.float32) * (.50 + .34 * top) * amb
    if sweep is not None: d = (U - sweep[0] + (V - 400) * .45) / sweep[1]; b = np.exp(-d * d); fine = np.exp(-((d - .15) / .16) ** 2); n = n + c * (b * sweep[2])[..., None] * (np.array([.80, .72, .66]) * (1 - warm) + np.array([.42, .78, 1.1]) * warm) + ((fine * .30 + b * .06) * sweep[2] * ss(L[..., 0], .10, .5))[..., None] * np.array([1., .95, .88])
    for x, y, r, col in glow: n = n + (c + .04) * np.exp(-((U - x) ** 2 + (V - y) ** 2) / r ** 2)[..., None] * np.array(col)
    return np.dstack([np.clip(n, 0, 1.15) * a, a[..., 0]]).astype(np.float32)
def lampglow(x, y, on, col, d, beam=True):
    """lamp core, bloom, star and a soft beam in the damp air. d = -1 looks left, 1 right"""
    r = np.hypot(U - x, V - y); g = np.exp(-(r / 7) ** 2) * 1.2 + np.exp(-(r / 24) ** 2) * .55 + np.exp(-(r / 95) ** 2) * .22 + np.exp(-((V - y) / 1.6) ** 2 - ((U - x) / 70) ** 2) * .5; q = (U - x) * d
    if beam: g = g + np.exp(-((V - y - q * .10) / (7 + np.maximum(q, 0) * .24)) ** 2) * np.clip(q / 12, 0, 1) * np.exp(-np.maximum(q, 0) / 260) * .34
    return (g * on)[..., None] * np.array(col, np.float32)
def ground(b, o, fy, t, on, lx, col, tx=None):
    """wet road: shadow, mirrored bike, pool of lamp light, red tail pool"""
    al = o[..., 3]; xs = np.where(al.max(0) > .5)[0]; mx, hw = xs.mean(), (xs[-1] - xs[0]) / 2; rd = ss(V, 597, 612); b = b * (1 - .85 * np.exp(-((V - fy - 1) / 7) ** 2) * ss(hw + 10 - np.abs(U - mx), 0, 40))[..., None]
    n = H - int(fy); fl = np.zeros_like(o); fl[int(fy):int(fy) + n] = o[int(fy) - n:int(fy)][::-1]; rip = 2.4 * np.sin(V * .5 + t * 3) + 1.5 * np.sin(V * .21 - t * 2.2); fl = cv2.GaussianBlur(cv2.remap(fl, (U + rip).astype(np.float32), V, cv2.INTER_LINEAR), (0, 0), sigmaX=1.6, sigmaY=3); b = b * (1 - .5 * fl[..., 3:]) + fl[..., :3] * .42; p = np.exp(-((U - lx) / 190) ** 2 - ((V - fy - 8) / 26) ** 2) * rd * on; b = b + p[..., None] * np.array(col) * .42
    if tx is not None: b = b + (np.exp(-((U - tx) / 90) ** 2 - ((V - fy - 8) / 24) ** 2) * rd * on)[..., None] * np.array([.06, .05, .50])
    return b
def seabg(t, z, x, y, dark=1.): i = int(t * 24) % 96; b = twinkle(A.paint(cv2.imread(f'{D}/out/bg24/{i:03d}.png').astype(np.float32) / 255), t); M = np.float32([[z, 0, W / 2 - x * z], [0, z, H / 2 - y * z]]); return cv2.warpAffine(b, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * dark
flick = lambda t, t0: 0. if t < t0 else float(np.interp(t - t0, [0, .04, .08, .12, .20, .30, .42], [0, .8, .1, .7, .35, .9, 1]))
def puff(b, x, y, t, d, col=(.30, .24, .22)):
    for q in range(16):
        a = (t * .9 + q / 16) % 1; r = 9 + 46 * a; X = x + d * (14 + 120 * a) + 8 * np.sin(q * 2.7 + t); Y = y - 26 * a * a + 7 * np.sin(q * 5.1); b = b + (np.exp(-((U - X) ** 2 + (V - Y) ** 2) / r ** 2) * .055 * (1 - a) * min(1, a * 6))[..., None] * np.array(col)
    return b
CFG = dict(his=dict(lamp=(199, 186), tail=(735, 163), pipe=(733, 240), col=(1.0, .93, .84), warm=0.), hers=dict(lamp=(224, 186), tail=(676, 176), pipe=(686, 218), col=(.55, .86, 1.05), warm=.75))
def wake(n, t, fl):
    C = CFG[n]; d = 1 if fl else -1; on = flick(t, .75); run = float(ss(t, 1.25, 1.45)); hit = np.exp(-max(0, t - 1.3) * 3.2) * run; cx, cy = cam(t, 1. if fl else 2.5); z = 1.10 + .05 * t; sc = 1.36 + .035 * t; fy = 668 + cy; b = seabg(t + (0 if fl else 1.2), z, 640 - d * (14 * t) - cx * .3, 352, .92); b = over(b, petals(t + (2 if fl else 6), False, -1)) if n == 'hers' else b
    sh = (run * (.55 + 1.6 * hit) * np.sin(t * 74), run * (.5 + 1.8 * hit) * np.sin(t * 91 + 1) + 3.5 * hit); o, F = draw(n, (640 + cx - d * 30, fy), sc, fl, None, sh, pitch=d * .006 * hit); L = pt(F, C['lamp']); T = pt(F, C['tail']); P = pt(F, C['pipe']); sw = 640 - d * 700 + d * 1500 * float(ss(t, 1.6, 3.3)) if t > 1.6 else -900.
    o = tone(o, (sw, 150, 1.), C['warm'], .62 + .38 * on, [(L[0] - d * 10, L[1] + 30, 150, np.array(C['col']) * .40 * on), (T[0], T[1] + 10, 90, (.02, .02, .45 * on))]); o = edge(o, (d * 3, 2), 0); b = puff(b, P[0], P[1], t, -d) if run else b; b = ground(b, o, fy - 1, t, on, L[0] + d * 190, C['col'], T[0] - d * 20); b = over(b, o); b = b + lampglow(L[0], L[1], on, C['col'], d) + lampglow(T[0], T[1], on * .55, (.10, .10, 1.0), -d, False)
    return over(b, petals(t + (2 if fl else 6), True, -1)) if n == 'hers' else b
def road(i): return cv2.imread(f'out/road/{i % 96:03d}.png').astype(np.float32) / 255
RD = cv2.GaussianBlur(np.random.default_rng(1).random((150, 5000)).astype(np.float32), (0, 0), sigmaX=16, sigmaY=.8); RD = np.clip((RD - RD.mean()) / RD.std(), -2, 2)
def ride(t, i):
    b = A.paint(road(i)); bl = np.zeros((H, W), np.uint8); cv2.ellipse(bl, (int(.949 * W), int(.170 * H)), (31, 27), 0, 0, 360, 255, -1); b = cv2.inpaint((np.clip(b, 0, 1) * 255).astype(np.uint8), bl, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255; b = twinkle(b, t); cx, cy = cam(t, 5., 1.3); bump = 1.1 * np.sin(t * 31) + .8 * np.sin(t * 47 + 1); dive = keys(t, (.9, 9.), (2.6, -5.)); fy = 676; x = 640 + 26 * np.sin(t * .8) + cx + 12 * float(ss(t, 1, 3))
    rd = ss(V, 634, 644); rows = np.clip(((V - 630) * 1.5).astype(int), 0, 149); tex = RD[rows, (U * (.55 + (V - 630) / 130) + t * 24 * 96).astype(int) % 5000]; b = b * (1 - rd[..., None]) + rd[..., None] * np.array([.115, .078, .070]) * (1 + .55 * tex[..., None])
    o, F = draw('his', (x, fy), 1.225, True, (t * 9., .62), (0, bump * .5 + 1.2 * np.sin(t * 6)), pitch=.0016 * (dive * .6 + bump), rider=ride_him(t)); L = pt(F, CFG['his']['lamp']); T = pt(F, CFG['his']['tail']); w = 0.; sw = -900.
    for q in range(6):                       # the street lamps of the road scene, same places as in shot.js
        xl = 640 + (8 + 30.25 * q - 22 * t) * 388 * .55
        if abs(xl - 640) < 1100: sw = xl; w = float(np.exp(-((xl - 640) / 520) ** 2)); break
    o = tone(o, (sw, 210, 1.15), 1., .96, [(T[0], T[1] + 14, 80, (.02, .02, .55)), (L[0] - 8, L[1] + 30, 90, (.30, .27, .24))]); o = edge(o, (3, 2), 0); b = b * (1 + (w * .35 * rd)[..., None] * np.array([.3, 1., 1.7])); b = ground(b, o, fy - 1, t, 1., L[0] + 180, CFG['his']['col'], T[0] - 30); b = over(b, o)
    str_ = np.exp(-((V - T[1]) / 5) ** 2) * np.clip((T[0] - U) / 14, 0, 1) * np.exp(-np.maximum(T[0] - U, 0) / 250); b = b + str_[..., None] * np.array([.10, .07, .95]) * .85 + lampglow(L[0], L[1], 1., (1., .93, .84), 1) + lampglow(T[0], T[1], .7, (.10, .08, 1.), -1, False)
    rg = np.random.default_rng(i); 
    for _ in range(7): yy, xx, ln = rg.uniform(40, 700), rg.uniform(-100, W), rg.uniform(90, 330); b = b + (np.exp(-((V - yy) / .9) ** 2) * ss(U, xx, xx + ln * .5) * (1 - ss(U, xx + ln * .5, xx + ln)) * .16)[..., None] * np.array([1., .9, .8])
    return b
def both(t):
    z = 1.02 + .02 * t; cx, cy = cam(t, 7., .7); b = seabg(t + .6, z, 640 - cx * .3, 356); b = over(b, petals(t + 12, False, -1)); fy = 676 + cy; s = .80 + .012 * t; O = []
    for n, x, fl, d in (('his', 640 - 325 - 6 * t, True, 1), ('hers', 640 + 325 + 6 * t, False, -1)):
        C = CFG[n]; o, F = draw(n, (x + cx, fy), s, fl, None, (.5 * np.sin(t * 74 + d), .5 * np.sin(t * 91 + d))); L = pt(F, C['lamp']); T = pt(F, C['tail']); P = pt(F, C['pipe']); pul = .85 + .15 * np.sin(t * 3 + d); b = puff(b, P[0], P[1], t, -d); o = tone(o, (x + 520 * float(np.sin(t * 1.1)), 110, .7), C['warm'], 1., [(L[0], L[1] + 20, 95, np.array(C['col']) * .5), (T[0], T[1], 60, (.02, .02, .45))]); o = edge(o, (d * 3, 2), 0); b = ground(b, o, fy - 1, t, pul, L[0] + d * 90, C['col'], T[0] - d * 14); O.append((o, L, T, C, d, pul))
    for o, *_ in O: b = over(b, o)
    for o, L, T, C, d, pul in O: b = b + lampglow(L[0], L[1], pul, C['col'], d) * .85 + lampglow(T[0], T[1], .45, (.10, .10, 1.), -d, False)
    return over(b, petals(t + 12, True, -1))
def render(f):
    if f < 84: b = wake('his', f / 24, True)
    elif f < 168: b = wake('hers', (f - 84) / 24, False)
    elif f < 264: b = ride((f - 168) / 24, f - 168)
    else: b = both((f - 264) / 24)
    return A.finish(b.astype(np.float32), f)
if __name__ == '__main__':
    for f in ([int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(int(sys.argv[1]), int(sys.argv[2]))): cv2.imwrite(f'out/b_{f:03d}.png', render(f))
