"""V5 moth-man test, step 1: separate the user's painting (master.png) into layers.
Outputs (into OUT): wings.png, head.png (cocoon + trailing cloth), body_lines.png (white
line drawing), body_skel.json (line skeleton as polylines with widths), debug.jpg.

    python3 separate.py MASTER.png OUT_DIR
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from skimage.morphology import skeletonize

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
rgb = np.asarray(Image.open(src).convert("RGB"))
H, W = rgb.shape[:2]
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
h, s, v = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255   # h in degrees
yy, xx = np.mgrid[0:H, 0:W]

sig = (xx > 750) & (yy > 520)                       # artist signature: never animated
text = (yy < 230) & (s < 0.2)                       # blurred word at the top
green = (h > 55) & (h < 170) & (s > 0.22) & (v > 0.18)
vein = ((h < 40) | (h > 300)) & (s > 0.18) & (v > 0.12) & (v < 0.7) & (xx > 400)
tail = (h >= 12) & (h <= 75) & (s > 0.28) & (v > 0.22) & (xx > 560) & (yy > 380)
pale = (v > 0.3) & (s < 0.5) & (xx > 440) & (xx < 600) & (yy > 150) & (yy < 560) & ~text
pale_root = pale & cv2.dilate(green.astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)  # pale wing roots, only next to wing colour
wing = (green | vein | tail | pale_root) & ~sig & (xx > 420)
wing = cv2.morphologyEx(wing.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
n, lab, st, _ = cv2.connectedComponentsWithStats(wing)
keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 3000]
wing = np.isin(lab, keep)
cnts, _ = cv2.findContours(wing.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
wing_f = np.zeros_like(wing, np.uint8)
cv2.drawContours(wing_f, cnts, -1, 1, -1)            # fill holes inside the wings
wing = wing_f.astype(bool)

cream = (s < 0.32) & (v > 0.55) & (h > 25) & (h < 90) & ~text & ~sig
head = cream & (xx > 280) & (xx < 640) & (yy > 140)
head = cv2.morphologyEx(head.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(bool)
n, lab, st, _ = cv2.connectedComponentsWithStats(head.astype(np.uint8))
keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 400]
head = np.isin(lab, keep) & ~wing

# a line is THIN and brighter than its surroundings: white top-hat rejects the soft light band
vv = (v * 255).astype(np.uint8)
tophat = cv2.morphologyEx(vv, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
lines = (tophat > 38) & (s < 0.3) & ~head & ~wing & ~text & ~sig & (yy > 250) & (xx < 520)
lines = cv2.morphologyEx(lines.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
n, lab, st, _ = cv2.connectedComponentsWithStats(lines.astype(np.uint8))
keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 25]
lines = np.isin(lab, keep)


def save_layer(mask, name, feather=1.2):
    a = (mask * 255).astype(np.uint8)
    a = cv2.GaussianBlur(a, (0, 0), feather)
    Image.fromarray(np.dstack([rgb, a])).save(os.path.join(out, name))


save_layer(wing, "wings.png")
save_layer(head, "head.png")
save_layer(lines, "body_lines.png", 0.6)

# skeleton of the body lines -> polylines (for redrawing each drawing with fresh boil)
sk = skeletonize(lines)
dist = cv2.distanceTransform(lines.astype(np.uint8), cv2.DIST_L2, 3)
pts = set(zip(*np.nonzero(sk)))
nbr = lambda p: [(p[0] + dy, p[1] + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and (p[0] + dy, p[1] + dx) in pts]
polys, seen = [], set()
ends = [p for p in pts if len(nbr(p)) == 1] + list(pts)
for st0 in ends:
    if st0 in seen:
        continue
    path, cur = [st0], st0
    seen.add(cur)
    while True:
        nx = [q for q in nbr(cur) if q not in seen]
        if not nx:
            break
        cur = nx[0]
        seen.add(cur)
        path.append(cur)
    if len(path) >= 6:
        polys.append([[int(x), int(y), round(float(dist[y, x]), 2)] for (y, x) in path[::2]])
json.dump(dict(size=[W, H], polylines=polys), open(os.path.join(out, "body_skel.json"), "w"))

dbg = rgb.copy() // 3
dbg[wing] = [40, 200, 90]
dbg[head] = [250, 230, 160]
dbg[lines] = [255, 255, 255]
dbg[text] = dbg[text] // 2 + [60, 0, 0]
Image.fromarray(dbg).save(os.path.join(out, "debug.jpg"))
print("polylines", len(polys), "wing px", int(wing.sum()), "head px", int(head.sum()), "line px", int(lines.sum()))
