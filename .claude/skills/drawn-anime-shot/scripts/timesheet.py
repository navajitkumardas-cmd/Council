"""Timesheet tools for drawn-anime-shot.

timesheet.csv columns:
  shot,layer,drawing_id,start_frame,hold,kind,source,smear,boil_seed,notes

    python3 timesheet.py make  OUT.csv SHOT NDRAW [--hold 2] [--smear IDX ...]
    python3 timesheet.py expose TIMESHEET.csv DRAWINGS_DIR OUT_DIR   # one file per frame (symlinks)
    python3 timesheet.py qa     TIMESHEET.csv FRAMES_DIR [--report OUT.json]
"""
import csv
import json
import os
import sys

COLS = ["shot", "layer", "drawing_id", "start_frame", "hold", "kind", "source", "smear", "boil_seed", "notes"]


def read(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["start_frame"] = int(r["start_frame"])
        r["hold"] = int(r["hold"])
    return rows


def make(out, shot, ndraw, hold=2, smears=(), keys=()):
    """Drawings on `hold`s; a smear index inserts a 1-frame smear drawing after that drawing,
    taken from that drawing's second exposure, so total length is unchanged."""
    rows, frame = [], 1
    for i in range(ndraw):
        did = f"d{i:04d}"
        kind = "key" if i in keys else "inbetween"
        if i in smears and hold >= 2:
            rows.append(dict(shot=shot, layer="char", drawing_id=did, start_frame=frame, hold=hold - 1, kind=kind,
                             source="lineart_trace", smear="", boil_seed=1000 + i, notes=""))
            rows.append(dict(shot=shot, layer="char", drawing_id=f"s{i:04d}", start_frame=frame + hold - 1, hold=1,
                             kind="smear", source="multiples", smear=f"{did}>d{i + 1:04d}", boil_seed=5000 + i,
                             notes="smear on ones"))
        else:
            rows.append(dict(shot=shot, layer="char", drawing_id=did, start_frame=frame, hold=hold, kind=kind,
                             source="lineart_trace", smear="", boil_seed=1000 + i, notes=""))
        frame += hold
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    return rows


def frame_map(rows):
    """frame (1-based) -> drawing_id."""
    m = {}
    for r in rows:
        for k in range(r["hold"]):
            m[r["start_frame"] + k] = r["drawing_id"]
    return m


def expose(ts, ddir, out):
    rows = read(ts)
    os.makedirs(out, exist_ok=True)
    fm = frame_map(rows)
    for fr in sorted(fm):
        src = os.path.abspath(os.path.join(ddir, fm[fr] + ".png"))
        dst = os.path.join(out, f"f{fr - 1:04d}.png")
        if os.path.lexists(dst):
            os.remove(dst)
        os.symlink(src, dst)
    return len(fm)


def qa(ts, fdir, report=None):
    from PIL import Image, ImageChops
    rows = read(ts)
    errors = []
    total = sum(r["hold"] for r in rows)
    starts = sorted(r["start_frame"] for r in rows)
    if starts[0] != 1:
        errors.append("first drawing does not start at frame 1")
    frames = sorted(n for n in os.listdir(fdir) if n.endswith((".png", ".jpg")))
    if len(frames) != total:
        errors.append(f"frame count {len(frames)} != sum of holds {total}")
    fm = frame_map(rows)
    changes = 0
    for i in range(1, min(len(frames), total)):
        a = Image.open(os.path.join(fdir, frames[i - 1])).convert("RGB")
        b = Image.open(os.path.join(fdir, frames[i])).convert("RGB")
        diff = ImageChops.difference(a, b).getbbox() is not None
        boundary = fm.get(i) != fm.get(i + 1)
        if boundary and not diff:
            errors.append(f"frames {i}->{i + 1}: new drawing {fm.get(i + 1)} renders identical to {fm.get(i)}")
        if not boundary and diff:
            errors.append(f"frames {i}->{i + 1}: pixels change inside a hold of {fm.get(i)}")
        changes += boundary
    res = dict(drawings=len(rows), frames=total, boundaries=changes, errors=errors, passed=not errors)
    if report:
        json.dump(res, open(report, "w"), indent=2)
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "make":
        hold = int(a[a.index("--hold") + 1]) if "--hold" in a else 2
        sm = [int(x) for x in a[a.index("--smear") + 1:]] if "--smear" in a else []
        print(len(make(a[1], a[2], int(a[3]), hold, sm)), "rows")
    elif a[0] == "expose":
        print(expose(a[1], a[2], a[3]), "frames exposed")
    elif a[0] == "qa":
        rep = a[a.index("--report") + 1] if "--report" in a else None
        print(json.dumps(qa(a[1], a[2], rep), indent=2))
