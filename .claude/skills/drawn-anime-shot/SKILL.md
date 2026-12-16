---
name: drawn-anime-shot
description: >-
  Make one shot of frame-by-frame, hand-drawn-looking 2D anime animation from code
  (no mouse or tablet), on a CPU-only machine, with Blender Grease Pencil. Use when a
  shot needs drawn lines that change per drawing (line boil, pressure-varying ink,
  smears, held drawings on twos/threes) instead of a 3D toon render or a single moved
  image. The drawing's construction comes from a 3D proxy (Line Art trace), traced key
  art, or parametric strokes; timing comes only from a timesheet.
---

# Drawn anime shot (Grease Pencil, code-only)

Built for LAST LIGHT from `reports/Claude hand drawn 2D animation.md`. Honest scope: Claude does not draw a consistent character freehand every frame (LLMs drift off-model). Each drawing's *construction* comes from a reliable source (a posed 3D proxy traced by Line Art, traced key art, or code-built strokes); Claude owns timing, line character, boil, smears, colour, compositing and review.

## Rules
1. **Timing lives only in the timesheet** (`timesheet.csv`, one row per drawing exposure). Never hand-edit timing in a script.
2. **Every drawing is a pure function of (shot, drawing_id, seed).** Re-running gives the same pixels.
3. **Boil reseeds per drawing, not per frame.** On twos the line wobble changes every 2 frames, exactly at drawing boundaries.
4. **Look before moving on.** Render a keys-only contact sheet and read it; then the whole shot; then stills around every musical hit.
5. **Anything paid or GPU-rented stops for the user's approval** (AI in-betweening, Nano Banana generations, rental GPUs).

## Phases (anime production chain)
| # | Phase | What to do | Output |
|---|---|---|---|
| 0 | Environment check | `scripts/env_check.sh`: bpy imports, ffmpeg present, a one-frame Grease Pencil render works. If `libEGL.so.1` is missing, ASK before `apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri libgles2`. | `env_report.txt` |
| 1 | E-konte / layout | Shot length in bars → frames (24 fps); camera, field size, background plate. | shot entry in the shot list |
| 2 | Settei | Ink colour, line radius, boil amplitude, palette, default hold (2). | `settei.json` |
| 3 | Genga + timesheet | Block the performance as key poses; write the timesheet (`scripts/timesheet.py make`). Mark smears (hold 1). | `timesheet.csv` |
| 4 | Sakkan (self-check) | Render keys only; contact sheet; compare to the model sheet; fix bad keys. | `qa/keys_sheet.png` |
| 5 | Douga | Pose every drawing (breakdowns/in-betweens) on the 3D proxy, or `grease_pencil.interpolate_sequence` between drawn keys. Trace with Line Art; per-drawing Noise seed for boil; Thickness/Opacity for pressure. Optional: bake strokes (`object.lineart_bake_strokes`) and save per-drawing JSON. | `drawings/dNNNN.png` |
| 5b | AI douga (optional) | GPU models (ToonComposer/ToonCrafter): **paid or quota, ask first**. | — |
| 6 | Shiage (colour) | Flat 2–3 tone colour under the ink (toon render with outlines OFF), or GP fills (`stroke.fill_id = 1`, required since Blender 5.1). | in the drawing PNGs |
| 7 | Satsuei (composite) | Expose drawings by the timesheet over the background; camera, light, glow, grain; encode. | `shot.mp4` |
| 8 | QA | `scripts/timesheet.py qa`: frame count = sum of holds; drawings change exactly at boundaries; no two adjacent drawings identical. | `qa/report.json` |

## Blender 5.x gotchas (verified on 5.3)
- Grease Pencil v3 API: data in `bpy.data.grease_pencils`, object type `'GREASEPENCIL'`; most pre-4.3 tutorials are wrong.
- Line Art is `GreasePencilLineartModifier` (`source_type`, `target_layer`, `target_material`, `radius`, `use_contour/use_crease/use_intersection`). It needs a scene camera.
- Noise boil: `GreasePencilNoiseModifier` with `seed` changed per drawing (or `step=2`); an old bug made stepped noise ignore `step` in final renders, so test a render, not the viewport.
- Fills: set `stroke.fill_id = 1`. **Strokes: a material from `create_gpencil_data()` has `show_stroke = False` in 5.3, so Line Art strokes exist but render invisible.** Set `show_stroke = True` (deprecated, still effective until 6.0). Check: count evaluated strokes AND look at a render.
- `grease_pencil.interpolate_sequence` works headless only inside `bpy.context.temp_override(...)` after switching to edit mode.
- Headless rendering needs EGL/Mesa (see phase 0). Cycles, EEVEE and Workbench all render Grease Pencil on CPU once installed.

## Files
- `scripts/timesheet.py` — make / expose / qa for timesheets.
- `scripts/gp_ink.py` — bpy helpers: ink material, Line Art object, per-drawing boil.
- `scripts/env_check.sh` — phase 0.
- Worked example: `music-video/story/tests/s06_drawn/` (rider on the superbike, 36 drawings on twos + 1 smear).
