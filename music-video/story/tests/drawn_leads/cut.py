"""Lift the characters off the user's sheets (paper -> transparent), upscale the line art. python3 cut.py -> out/*.png"""
import cv2, numpy as np
K = '../../keyframes/'
BOX = dict(him_cu=('A1_him', (925, 118, 1300, 560), 4), her_cu=('A3_her', (1000, 150, 1325, 520), 4), him_side=('A1_him', (395, 25, 630, 740), 2), her_side=('A3_her', (330, 45, 510, 735), 2), him_front=('A1_him', (75, 25, 375, 740), 2), her_front=('A3_her', (80, 45, 310, 735), 2))
for n, (f, (x0, y0, x1, y1), s) in BOX.items():
    im = cv2.imread(K + f + '.webp')[y0:y1, x0:x1]; big = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    d = cv2.bilateralFilter(big, 9, 28, 5); sh = np.clip(d + (d.astype(np.float32) - cv2.GaussianBlur(d, (0, 0), 1.1 * s / 2)) * .9, 0, 255)      # clean compression noise, crisp ink
    lab = cv2.cvtColor(big, cv2.COLOR_BGR2LAB).astype(np.float32); H, W = lab.shape[:2]; edge = np.concatenate([lab[:6].reshape(-1, 3), lab[:H // 2, :6].reshape(-1, 3), lab[:H // 2, -6:].reshape(-1, 3)]); paper = np.median(edge, 0)
    dist = np.linalg.norm((lab - paper) * [1, 1.6, 1.6], axis=2); near = (dist < 17).astype(np.uint8)
    # only paper that is reachable from the frame, plus closed holes of real paper (between arm and body, between hair strands)
    pad = np.pad(near, 1, constant_values=1 if 'cu' not in n else 0); pad[0] = 1; pad[:, 0] = pad[:, -1] = 1; m = np.zeros((H + 4, W + 4), np.uint8); fl = pad.copy(); cv2.floodFill(fl, m, (0, 0), 2); out = fl[1:-1, 1:-1] == 2
    cnt, lb, st, _ = cv2.connectedComponentsWithStats(((dist < 15) & ~out).astype(np.uint8)); her = n.startswith('her'); eyes = dict(her_cu=(1090, 296, 1222, 322), him_cu=(1040, 300, 1180, 324)).get(n)
    for i in range(1, cnt):
        x, y, w, h, ar = st[i]; cx, cy = (x + w / 2) / s + x0, (y + h / 2) / s + y0
        if eyes and eyes[0] < cx < eyes[2] and eyes[1] < cy < eyes[3]: continue
        lim = H * (.74 if 'cu' in n else .20) if her else H
        if ar > (10 if her else 26) * s * s and y + h < lim and not (her and 'cu' in n and 1096 < cx < 1222 and cy < 388): out |= cv2.dilate((lb == i).astype(np.uint8), np.ones((3, 3)), iterations=s) .astype(bool) & (dist < 40)
        if her and 'cu' not in n and ar > 60 * s * s and y > H * .52: out |= lb == i
    a = (~out).astype(np.float32); cnt, lb, st, _ = cv2.connectedComponentsWithStats((a > 0).astype(np.uint8)); a[lb != 1 + st[1:, 4].argmax()] = 0
    if n == 'him_cu': q = (330 - y0) * s; a[q:] = cv2.morphologyEx(a[q:], cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))      # stubble that pokes past the jaw line
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), .8 * s / 2)
    # ink colour bleeds outward so no paper halo is left on the edge
    core = cv2.erode((a > .95).astype(np.uint8), np.ones((3, 3)), iterations=s // 2); inp = sh.astype(np.uint8); idx = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; ys, xs = np.where(core > 0); lut = np.zeros(idx.max() + 1, np.int64); lut[idx[ys, xs]] = ys * W + xs; full = inp.reshape(-1, 3)[lut[idx]]; w = ((core == 0) & (a < .999))[..., None]; rgb = np.where(w, full, inp)
    cv2.imwrite(f'out/{n}.png', np.dstack([rgb, (a * 255).astype(np.uint8)])); print(n, rgb.shape)
