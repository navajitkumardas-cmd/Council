"""Generate SHOTLIST.md and ASSET_REQUESTS.md from shotlist_data.py.

    python3 story/gen_docs.py
"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shotlist_data as D  # noqa: E402

SPB = D.SEC_PER_BAR


def mmss(sec):
    return f"{int(sec // 60)}:{int(round(sec % 60)):02d}"


def bars_txt(b):
    return f"{b:g}"


def char_parts(ch):
    who, rest = ch.split(":")
    outfit, pose = rest.split("|")
    return who, outfit, pose


def mark(key):
    st = D.ASSETS[key][2]
    return {"exists": "exists", "variant": "needed (variant)", "needed": "**needed**"}[st]


def esc(t):
    return t.replace("|", "/")


# ------------------------------------------------------------------ timing
start = {}
t = 0.0
for s in D.S:
    start[s["id"]] = t
    t += s["bars"]
TOTAL_BARS = t


def shotlist():
    L = []
    L.append("# LAST LIGHT — Shot List v3.2 (story v3.2)\n")
    L.append("> Generated from `shotlist_data.py` by `gen_docs.py`. Edit the data file, not this page.\n")
    L.append(f"**{len(D.S)} shots · {TOTAL_BARS:g} bars · {mmss(TOTAL_BARS * SPB)} at the temp grid "
             f"({D.BPM} BPM, 4/4, {SPB:g} s per bar).** The song is not chosen yet, so all timing is in **relative bars**; "
             "the bar column is what the edit must keep, the seconds are only a guide. "
             "13 surreal vignettes (V1–V13) are marked **FULL FRAME**: the 2.39 letterbox opens for them and closes again after.\n")
    L.append("## Rules every shot follows\n")
    L.append("- **Face rule.** His full face is never seen until V11 (S55). Before that: visor down, or eyes only through a cracked visor (S21). "
             "Her face is hidden by the gold visor until she takes the helmet off in S39.")
    L.append("- **Colour law.** Gold = her and the key charm only. Ember orange = him only. Hot magenta-pink (~330°) = counterfeit (cigarette, racing, anger); never his signature red. Grey-blue = silence.")
    L.append("- **Her side.** She enters and leaves frame-right whenever she can; he holds frame-left. S69's sun rises dead centre, where both meet.")
    L.append("- **Key charm: three states only.** PRISTINE from S18 until the crash (nothing wears it before) → BURNED BUT SAVED by the crash (S58) → HALF GONE at the end (S64, S65, S67, S68). It is never destroyed and never taken off.")
    L.append("- **Tempo law.** The fall (A5–A8) cuts every 0.5–1 bar; the lowest point and the rise hold 1–2.5 bars, locked off.")
    L.append("- **Flash safety.** S04, S26, S29, S30, S32, S46, S48: no more than 3 full-screen flashes per second, no saturated red flashing. Hard release rule.")
    L.append("- **No brands, no readable text** in the world (billboards and signs are abstract shapes). The title card at the end is the only text.\n")

    for key, title, beat, vis in D.ACTS:
        shots = [s for s in D.S if s["act"] == key]
        b = sum(s["bars"] for s in shots)
        a0 = start[shots[0]["id"]]
        L.append(f"## {key[1:]} · {title}  — bars {a0:g}–{a0 + b:g} ({b:g} bars, ~{mmss(a0 * SPB)}–{mmss((a0 + b) * SPB)})\n")
        L.append(f"*Bible beat {beat}. Visualiser:* {vis}\n")
        sec, pace, camr, grade = D.ACT_INFO[key]
        L.append(f"- **Song section:** {sec}\n- **Pacing:** {pace}\n- **Camera:** {camr}\n- **Grade:** {grade}\n")
        L.append("| # | Bars | @bar | Camera (size · angle · move) | Action | Key light | Location | Characters (outfit · pose) | Bike | Props | V | Notes |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for s in shots:
            chars = "<br>".join(f"{w} · {o} · {p}" for w, o, p in map(char_parts, s["chars"])) or "—"
            bike = ", ".join(k.split(":")[1] for k in s["bike"]) or "—"
            props = ", ".join(s["props"]) or "—"
            v = f"**{s['v']}**" if s["v"] else ""
            L.append(f"| {s['id']} | {bars_txt(s['bars'])} | {start[s['id']]:g} | {esc(s['cam'])} | {esc(s['action'])} | {esc(s.get('key', ''))} | "
                     f"{s['loc']} | {chars} | {bike} | {props} | {v} | {esc(s['note'])} |")
        L.append("")

    L.append("## Film finish recipe (all shots)\n")
    L.append("From `reports/Weeknd top videos visual study.md`. Starting values for a scene-linear pipeline; check them on scopes against our own frames.\n")
    L.append("| Parameter | Setting |")
    L.append("|---|---|")
    for k, v in [
        ("Practicals", "Every lamp, headlight, sign and the charm's glint is painted as an HDR emissive (4–20 linear), so bloom and halation react."),
        ("Palette", "Near-black with cool low-chroma shadows (hue ~200°, chroma 3–5%). Owned accents: **gold** (her) and **ember amber** (him). Counterfeit = hot magenta-pink. One near-monochrome turn only (act 9)."),
        ("Black point", "~2–4% output with a soft toe; lift +0.01–0.03 (+0.05 for the milky lowest point)."),
        ("Highlights", "Shoulder from ~0.85, roll-off over 1–1.5 stops; never let gold clip to white."),
        ("Saturation", "Accent +15–25%; greens −20–30%; skin −10–20% under coloured light."),
        ("Halation", "Red channel above linear 1.0–3.0, blur 0.4–0.8% of frame width, tint (1.0, 0.25, 0.1), add 0.15–0.35 (per act), plus a wide 2–3% pass at 0.05–0.1."),
        ("Bloom", "Blender Glare (Fog Glow/Bloom), threshold 0.8–1.0, subtle; a 5% blur screened at 3–8% as a mist filter."),
        ("Anamorphic cues", "Streaks on headlights only (2 streaks, fade 0.9–0.95, cyan tint); oval bokeh; slight barrel distortion and chromatic aberration at the edges."),
        ("Tone map", "flim (AGPL-3.0) or a 2383 print emulation at 60–80% mix; confirm the LUT licence first."),
        ("Grain", "After the grade: luma-weighted, ~2–4% RMS, 1.0–1.5 px at 1080p, new grain every frame, even on held drawings."),
        ("Vignette", "−0.2 to −0.4 stop at the corners."),
        ("Frame rates", "Characters on twos; camera, light and effects on ones."),
    ]:
        L.append(f"| {k} | {v} |")
    L.append("\n## Lighting rules (all shots)\n")
    L.append("- **One motivated hard key per shot**, from an object in the story (the *Key light* column). When that object matters, dim everything else.")
    L.append("- **No fill** on the shadow side: the toon shadow band sits at 5–10% value. Cool ambient ~(0.02, 0.04, 0.06) linear; a pale cyan rim from passing sources.")
    L.append("- **Motion:** a tight-beam source travels with the rider; overhead lamps sweep across him to sell speed. Light streaks blur; ink lines stay sharp.")
    L.append("- **Strobes** stay under 3 flashes per second.\n")
    L.append("## Vignette index\n")
    L.append("| V | Shot | Bars | Name | Chain |")
    L.append("|---|---|---|---|---|")
    chain = {"V5": "moth born", "V9": "moth burns", "V10": "bandages become real", "V11": "bandages off",
             "V12": "no new wings", "V13": "moth let go"}
    for s in D.S:
        if s["v"]:
            name = s["action"].split(".")[0]
            L.append(f"| {s['v']} | {s['id']} | {bars_txt(s['bars'])} | {name} | {chain.get(s['v'], '')} |")
    vb = sum(s["bars"] for s in D.S if s["v"])
    L.append(f"\nVignettes total **{vb:g} bars (~{vb * SPB:.0f} s, {100 * vb / TOTAL_BARS:.0f}% of the film).**\n")

    L.append("## Rhymes (bible law 9) → shots\n")
    L.append("| Rhyme | Open | Close |")
    L.append("|---|---|---|")
    L.append("| A · same framing, faired superbike → same bike rebuilt naked | S06 | S67 |")
    L.append("| B · the glimpse spot (bent lamp post) → sun he doesn't chase | S07–S08 | S66, S69 |")
    L.append("| C · the rev drowns his words → the idle breathes | S41 | S65 |")
    L.append("| D · the key charm, pristine → half gone, same key | S18 | S64, S65, S68 |")
    L.append("| E · visor reflection: cacophony → (open face, no visor) | S32 | S70 |")
    L.append("| I · cold open: the half charm before we know what it is → the same charm, understood | S00 | S64, S68 |")
    L.append("| F · hug silence → silence of the rise | S42 | S54 |")
    L.append("| H · the sun: sunset together (partly behind the city) → sunrise alone (clean half-sun) | S14 | S69 |")
    L.append("| G · front stick-cam: one arm out, loud → both hands, calm, face seen | S02 | S70 |")
    L.append("\n## Must-not-imitate check (from the study)\n")
    L.append("Clear: no red suit, no likeness, no neon cross, panther, flipped car, thrown-lighter fire, stone woman, bats, masked crowd, Vegas joyride, confetti gun, XO branding or shot-for-shot copies.\n")
    L.append("**Flagged for the user (see DIRECTOR_LOG round 12):** the moth man's **bandaged face** (S27, S47), the **real head bandages** (S50) and the **unwrapping** (S55) sit close to the After Hours bandaged/swollen-face imagery that the study lists as identifying. His **red superbike** is fine as an object, but red must not become the film's signature accent.")
    L.append("\n## Cut first if time or budget runs out\n")
    L.append("S13, S20, S26, S36 (fold into S34), S53, S65. The must-gets are S06/S67, S18, S27, S42–S44, S55, S68–S69.\n")
    return "\n".join(L)


def asset_requests():
    uses = defaultdict(list)
    rows = []
    for s in D.S:
        items = {"loc": [s["loc"]], "chars": [], "bike": s["bike"], "props": s["props"], "fx": s["fx"]}
        for ch in s["chars"]:
            w, o, p = char_parts(ch)
            items["chars"].append((f"{w}:{o}", f"pose:{p}"))
        for k in [s["loc"]] + s["bike"] + s["props"] + s["fx"]:
            uses[k].append(s["id"])
        for a, b in items["chars"]:
            uses[a].append(s["id"])
            uses[b].append(s["id"])
        rows.append((s, items))

    L = []
    L.append("# LAST LIGHT — Asset Requests v1 (for shot list v3)\n")
    L.append("> Generated from `shotlist_data.py`. This is what the two build sessions should make. "
             "**exists** = in `assets/` today (sheets v1/v1.1). **needed (variant)** = a small change to something that exists "
             "(relight, new state, recolour). **needed** = build it.\n")
    L.append("Owners: **CHAR** = characters session (`lib3d/hero.py`, `characters.py`: outfits, heads, poses). "
             "**ENV** = environments + non-living session (locations, bikes, props). "
             "**COMP** = compositing / FX / visualiser pass (no owner yet — see DIRECTOR_LOG round 4).\n")

    # summary
    cnt = defaultdict(lambda: defaultdict(int))
    for k, (cat, own, st, _) in D.ASSETS.items():
        if uses.get(k):
            cnt[own][st] += 1
    L.append("## Summary\n")
    L.append("| Owner | exists | needed (variant) | needed |")
    L.append("|---|---|---|---|")
    for own in ("CHAR", "ENV", "COMP"):
        L.append(f"| {own} | {cnt[own]['exists']} | {cnt[own]['variant']} | {cnt[own]['needed']} |")
    L.append("")

    L.append("## Build priority\n")
    L.append("1. **Test shots first** (lock the look): S06, S18, S27, S42, S69. Everything these use goes first.")
    L.append("2. Then by act order; the vignettes can trail the story shots.")
    L.append("3. Poses: one rig pass for all `needed` poses; walk, run and zombie shuffle need cycles, the rest are holds.\n")

    for own, title in (("CHAR", "Characters, outfits, poses — CHAR"), ("ENV", "Locations, bikes, props — ENV"), ("COMP", "FX and visualiser — COMP")):
        L.append(f"## Master list · {title}\n")
        L.append("| Asset | Type | Status | Used in | Spec |")
        L.append("|---|---|---|---|---|")
        order = {"needed": 0, "variant": 1, "exists": 2}
        keys = [k for k, v in D.ASSETS.items() if v[1] == own and uses.get(k)]
        keys.sort(key=lambda k: (order[D.ASSETS[k][2]], D.ASSETS[k][0], k))
        for k in keys:
            cat, _, st, desc = D.ASSETS[k]
            u = sorted(set(uses[k]))
            ut = ", ".join(u) if len(u) <= 8 else ", ".join(u[:8]) + f" … (+{len(u) - 8})"
            L.append(f"| `{k}` | {cat} | {mark(k)} | {ut} | {esc(desc)} |")
        L.append("")

    L.append("## Per shot\n")
    L.append("| Shot | Location | Characters: outfit / pose | Bike state | Props | FX |")
    L.append("|---|---|---|---|---|---|")
    for s, it in rows:
        loc = f"{s['loc']} ({mark(s['loc'])})"
        ch = "<br>".join(f"{a.split(':')[0]}: {a.split(':')[1]} ({mark(a)}) / {b[5:]} ({mark(b)})" for a, b in it["chars"]) or "—"
        bk = "<br>".join(f"{k[5:]} ({mark(k)})" for k in it["bike"]) or "—"
        pr = "<br>".join(f"{k} ({mark(k)})" for k in it["props"]) or "—"
        fx = "<br>".join(f"{k[3:]} ({mark(k)})" for k in it["fx"]) or "—"
        v = f" **{s['v']}**" if s["v"] else ""
        L.append(f"| {s['id']}{v} | {loc} | {ch} | {bk} | {pr} | {fx} |")
    L.append("")
    unused = [k for k in D.ASSETS if not uses.get(k)]
    if unused:
        L.append("## Exists but not used by any shot\n")
        L.append(", ".join(f"`{k}`" for k in unused) + "\n")
    return "\n".join(L)


if __name__ == "__main__":
    open(os.path.join(HERE, "SHOTLIST.md"), "w").write(shotlist())
    open(os.path.join(HERE, "ASSET_REQUESTS.md"), "w").write(asset_requests())
    print(f"{len(D.S)} shots, {TOTAL_BARS:g} bars -> SHOTLIST.md, ASSET_REQUESTS.md")
