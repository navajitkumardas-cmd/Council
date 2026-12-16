"""Make the smear drawings listed in timesheet.csv (kind=smear, smear="dA>dB").

Anime "multiples" smear: the moving part (here the head and shoulders, top of the cel)
is drawn several times along the path from drawing A to drawing B, fading, with speed
streaks; the rest of the figure is drawing B. Shown for one frame (on ones).

    python3 make_smear.py
"""
import csv
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "drawings")


def smear(a, b, top=0.45, copies=3):
    w, h = b.size
    bb = b.getbbox()
    cut = int(bb[1] + (bb[3] - bb[1]) * top)
    # where does the head move between A and B? use the centroid of the top region
    def centroid(im):
        al = np.asarray(im.split()[3])[:cut].astype(np.float32)
        ys, xs = np.nonzero(al > 40)
        return np.array([xs.mean(), ys.mean()]) if len(xs) else np.zeros(2)
    ca, cb = centroid(a), centroid(b)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    top_b = b.crop((0, 0, w, cut))
    for k in range(copies):
        t = (k + 1) / (copies + 1)
        off = (ca - cb) * (1 - t)
        ghost = top_b.copy()
        al = ghost.split()[3].point(lambda v, f=0.25 + 0.5 * t: int(v * f))
        ghost.putalpha(al)
        out.alpha_composite(ghost, (int(off[0]), int(off[1])))
    out.alpha_composite(b)
    # speed streaks trailing behind the head, in ink colour
    d = ImageDraw.Draw(out)
    rng = np.random.default_rng(7)
    for _ in range(9):
        y = rng.uniform(bb[1], cut)
        x = rng.uniform(cb[0] - 60, cb[0] + 20)
        d.line([(x, y), (x - rng.uniform(60, 160), y + (ca[1] - cb[1]) * 0.3)], fill=(15, 10, 24, 140), width=2)
    return out


def main():
    for r in csv.DictReader(open(os.path.join(HERE, "timesheet.csv"))):
        if r["kind"] != "smear":
            continue
        a_id, b_id = r["smear"].split(">")
        a = Image.open(os.path.join(D, a_id + ".png")).convert("RGBA")
        b = Image.open(os.path.join(D, b_id + ".png")).convert("RGBA")
        smear(a, b).save(os.path.join(D, r["drawing_id"] + ".png"))
        print("smear", r["drawing_id"], "from", r["smear"])


if __name__ == "__main__":
    main()
