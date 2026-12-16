# Scriptable 2D animation tools an AI coding agent can drive (shell + files + Python, no mouse)

Method note: web search worked. `developer.blender.org` was blocked by the session's network (fetch failed with ENOTFOUND), so Blender facts come from search snippets **plus hands-on tests run on this machine** with the installed `bpy` 5.3.1 module (Linux, 4 CPU cores, no GPU). Tests marked "VERIFIED LOCALLY" were run during this research. Test scripts and outputs are in `/tmp/claude-0/s/900043319104/scratchpad/gp/` (scratch, may be cleared). Paid Firecrawl tools were not used.

## Blender Grease Pencil (v3 API, Blender 4.3+ / 5.x): strokes, frames, layers, modifiers, interpolation, headless render

### Takeaway
Blender Grease Pencil is the strongest fully scriptable option for "drawn-looking" frame-by-frame 2D. With `bpy` 5.3.1 on this machine, a plain Python script created a GP object, layers, frames held on twos, pressure-varying strokes, filled shapes, a Noise "line boil" modifier, a camera pan, ran the stroke-interpolation operator, and rendered a 24-frame PNG sequence on the CPU in about 3 s (Workbench), then ffmpeg made an MP4. One blocker: GP rendering needs an OpenGL/EGL context. On a headless box without `libEGL.so.1` the render process dies. Installing Mesa (`libegl1 libegl-mesa0 libgl1-mesa-dri libgles2`) fixed it with software (llvmpipe) rendering.

### Cited Findings
- Blender 4.3 rewrote the Grease Pencil Python API. Add-ons written for the old GP Python API are expected to break — [Blender 4.3 GP migration notes](https://developer.blender.org/docs/release_notes/4.3/grease_pencil_migration/) (via search snippet; page fetch blocked).
- In GPv3 all data is stored as attributes. Each frame points to a drawing (`drawing = frame.drawing`), attributes are in `drawing.attributes`, and stroke offsets are in `drawing.curve_offsets` — [devtalk GPv3 feedback thread](https://devtalk.blender.org/t/blender-4-3-grease-pencil-v3-feedback/32115?page=3).
- The GPv3 Python API was tracked in an issue that planned a point collection with add/pop/update and warned of breaking changes; documentation for GreasePencilStroke/Points was incomplete at 4.3 — [GPv3 Python API #116043](https://projects.blender.org/blender/blender/issues/116043); [devtalk thread](https://devtalk.blender.org/t/blender-4-3-grease-pencil-v3-feedback/32115).
- Old 2.x/3.x examples (`GPencilStrokePoints.add`, `bpy.data.grease_pencils` with `GPENCIL` objects) are the legacy GPv2 API and should not be copied for 4.3+ — [2.74 API page](https://www.docs.blender.org/api/2.74/bpy.types.GPencilStrokePoints.html); [migration notes](https://developer.blender.org/docs/release_notes/4.3/grease_pencil_migration/).
- **Fill change in 5.1:** curves now need a `fill_id` to be filled, and the Geometry Nodes Set Material node no longer fills strokes — [Blender 5.1 GP release notes](https://developer.blender.org/docs/release_notes/5.1/grease_pencil/). `MaterialGPencilStyle.show_fill` and `show_stroke` are deprecated, with removal planned for 6.0 — [5.3 MaterialGPencilStyle API](https://docs.blender.org/api/5.3/bpy.types.MaterialGPencilStyle.html); [5.1 API](https://docs.blender.org/api/5.1/bpy.types.MaterialGPencilStyle.html).
- GP operators include `grease_pencil.interpolate` and `grease_pencil.interpolate_sequence` — [4.3 grease_pencil ops](https://docs.blender.org/api/4.3/bpy.ops.grease_pencil.html). VERIFIED LOCALLY in 5.3.1 (see below).

**VERIFIED LOCALLY with bpy 5.3.1** (introspection and test runs; no single URL, the source is this machine):
- The datablock collection is `bpy.data.grease_pencils` (there is no `grease_pencils_v3` in 5.3). The object type is `'GREASEPENCIL'`, and the data class is `GreasePencil`.
- Layer API: `gp.layers.new(name)`, `layer.frames.new(frame_number)`, `layer.get_frame_at(n)`, `layer.use_onion_skinning`, `opacity`, `tint_color`, `blend_mode`, `use_masks`, `parent`/`parent_bone` (parent a layer to an armature bone), `translation/rotation/scale`. Onion-skin settings live on the data: `onion_mode`, `onion_factor`, `onion_keyframe_type`, `use_onion_fade`, `use_onion_loop`. Onion skin is a viewport display aid. An agent cannot see the viewport, but it can render ghost frames itself (inference).
- Drawing API: `drawing.add_strokes([n_points, ...])`, `remove_strokes`, `resize_strokes`, `reorder_strokes`, `set_types`, `strokes`, `attributes`, `color_attributes`, `vertex_group_assign`.
- Stroke API: `points`, `add_points`, `remove_points`, `cyclic`, `material_index`, `fill_id`, `fill_color`, `fill_opacity`, `start_cap`/`end_cap`, `softness`, `aspect_ratio`, `curve_type`, `time_start`.
- Point API: `position`, `radius` (pressure/thickness per point), `opacity`, `vertex_color`, `rotation`, `delta_time`, `handle_left/right`.
- Modifier types available via `ob.modifiers.new(name, type)`: GREASE_PENCIL_ BUILD, TIME, NOISE, OFFSET, SMOOTH, SIMPLIFY, SUBDIV, THICKNESS, OPACITY, TINT, COLOR, ENVELOPE, OUTLINE, DASH, LENGTH, MULTIPLY, ARRAY, MIRROR, HOOK, LATTICE, ARMATURE, SHRINKWRAP, TEXTURE, VERTEX_WEIGHT_PROXIMITY/ANGLE, plus LINEART. Build, Time, Noise and Offset were all created without error. Noise has `factor`, `factor_strength`, `factor_thickness`, `seed`, `noise_scale`, `noise_offset`, `step` (`step=2` makes the boil change every 2 frames).
- Headless render: the render-engine enum offers `BLENDER_EEVEE`, and `BLENDER_WORKBENCH` and `CYCLES` also rendered GP. Without `libEGL.so.1`, rendering failed ("Couldn't open libEGL.so.1"). After `apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri libgles2`, it rendered through llvmpipe (EGL_BAD_MATCH warnings are harmless). Timings at 480x270: Workbench 24 frames in about 3.1 s; EEVEE about 1–2 s per frame after warm-up (the first-ever EEVEE render took about 41 s for shader compile at 640x360); Cycles about 5 s per frame.
- Fills: a cyclic stroke with a fill material rendered **outline only** until `stroke.fill_id = 1` was set. Then it filled (matches the 5.1 notes). The fill colour also looked washed out under the default view transform. Setting `scene.view_settings.view_transform='Standard'` is advisable for flat cel colour (inference; not tested).
- `bpy.ops.grease_pencil.interpolate_sequence(step=2)` worked in background mode: inside `context.temp_override(active_object=ob, object=ob, scene=sc)` and after `object.mode_set(mode='EDIT')`, it filled in frames 3,5,7,9,11 between keys 1 and 13, returned `{'FINISHED'}`, and rendered the in-betweens. A pure-Python alternative is to interpolate point arrays yourself, which needs matching point counts per stroke (inference).

Verified minimal pattern (condensed from the test script):
```python
import bpy, math, random
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.frame_end = 24; sc.render.engine = 'BLENDER_WORKBENCH'
gp = bpy.data.grease_pencils.new("Char"); ob = bpy.data.objects.new("Char", gp)
sc.collection.objects.link(ob)
m = bpy.data.materials.new("Fill"); bpy.data.materials.create_gpencil_data(m)
m.grease_pencil.color = (0,0,0,1); m.grease_pencil.show_fill = True   # deprecated but works in 5.3
m.grease_pencil.fill_color = (1,.55,.2,1); gp.materials.append(m)
ink = gp.layers.new("Ink"); rng = random.Random(1)
for f in range(1, 25, 2):                       # drawn on twos: a key every 2 frames, held
    d = ink.frames.new(f).drawing; d.add_strokes([32]); s = d.strokes[0]
    s.cyclic = True; s.material_index = 0; s.fill_id = 1   # fill_id required for fill in 5.1+
    for i, p in enumerate(s.points):
        a = i/32*2*math.pi; r = 0.3 + rng.uniform(-.015, .015)   # hand-made line boil
        p.position = (r*math.cos(a) + f*0.1, 0, r*math.sin(a))  # GP draws in the X-Z plane facing -Y
        p.radius = 0.008 + 0.006*math.sin(2*a)                   # pressure variation
nz = ob.modifiers.new("boil", 'GREASE_PENCIL_NOISE'); nz.factor = 0.3; nz.step = 2
# ortho camera at (0,-5,0) rotated (90deg,0,0); keyframe camera location for pans
sc.render.filepath = "//out/f_"; bpy.ops.render.render(animation=True)
# then: ffmpeg -framerate 24 -i out/f_%04d.png -pix_fmt yuv420p out.mp4
```

### Inferences
- Squash and stretch, smears (draw an elongated or multi-image smear drawing on one frame), timing on twos/threes (a key every N frames; GP holds the drawing until the next key), camera moves (keyframe an ortho camera), line boil (Noise modifier with `step`, or per-frame jitter), and write-on effects (Build modifier) can all be done from code. The limit is the *drawing quality* of the stroke geometry the agent writes, not the API.
- Fast iteration loop for an agent: render Workbench PNGs, tile them into a contact sheet with `ffmpeg -vf tile`, and inspect the image. This was done in testing, and it lets the agent "see" its onion skin and spacing.
- Line Art (LINEART modifier) can turn 3D blocking into drawn lines. This is a known hybrid route; details are not tested here.
- Old (pre-4.3) tutorial code and most Stack Exchange answers will be wrong for 5.x. The agent should introspect (`dir()`) instead of trusting snippets.

### Gaps
- Could not read developer.blender.org pages in full (network blocked); the official 4.3 Python API change list was not read directly.
- Build/Time/Offset modifier parameters were created but not visually validated. `GREASE_PENCIL_ARMATURE` rigging of GP was not tested.
- Whether `show_fill`'s replacement in 6.0 will be node-based is unknown.

## OpenToonz / Tahoma2D, Synfig Studio, Krita, Pencil2D, TVPaint, Toon Boom Harmony

### Takeaway
Of the traditional 2D packages, **Synfig** is the most agent-friendly. Its scene is plain XML (.sif), so an agent can write vector shapes, waypoints and bones as text, and a real CLI renderer (`synfig`) outputs PNG sequences or video. OpenToonz has the `tcomposer` CLI renderer and a JS-like ToonzScript, but authoring drawings by code is awkward. Krita has a Python API but weak, buggy headless support. Pencil2D can only *export* by CLI. TVPaint and Harmony are paid and Windows/macOS oriented, so they are a poor fit for this Linux box.

### Cited Findings
- **Synfig:** CLI syntax is `synfig [options] ([SIF FILE] [specific options])...`; `-t` sets the target type, `-o` the output file, `--fps` the frame rate, with `-w/-h` for size and `-c` for the canvas — [Synfig CLI syntax wiki](https://wiki.synfig.org/Synfig_CLI_syntax); [Ubuntu manpage synfig 1.5.1](https://manpages.ubuntu.com/manpages/lunar/man1/synfig.1.html). Example from a user: `synfig -c RightBodyPart anim1.sifz -o frame.png` — [Synfig forum](https://forums.synfig.org/t/problem-rendering-layers-in-the-command-line/1021). The file format is documented on the wiki — [Sif Format](https://wiki.synfig.org/Sif_Format). Synfig renders to numbered image sequences (PNG, BMP, PPM, EXR) — [Wikipedia: Synfig](https://en.wikipedia.org/wiki/Synfig). Inkscape ships a `synfig_output.py` extension that converts SVG to .sif — [Debian source](https://sources.debian.org/src/inkscape/1.4.2-3/share/extensions/synfig_output.py), which proves .sif is practical to generate programmatically. Documentation is thin, and `synfig --help` is the reference — [forum](https://forums.synfig.org/t/synfig-studio-appimage-1-3-how-can-i-render-via-cli/4321).
- **OpenToonz:** ships CLI tools `tcomposer`, `tcleanup`, `tconverter`, `tfarmcontroller`, `tfarmserver` — [Morevna: How to use OpenToonz CLI](https://morevnaproject.org/2016/11/27/use-opentoonz-cli). tcomposer renders a scene with output path, frame range and step. On Linux it needed an `LD_PRELOAD` workaround for missing Qt plugins when OpenToonz was not open — [opentoonz_en group](https://groups.google.com/g/opentoonz_en/c/Gp0Hu5cQB3k). ToonzScript is a JS-like language run from a Script Console in the GUI (scripts in `stuff/library/script`) — [OpenToonz ToonzScript docs](https://opentoonz.readthedocs.io/ja/latest/toonzscript.html); Tahoma2D has the same — [Tahoma2D toonzscript](https://github.com/tahoma2d/tahoma2d_docs/blob/master/source/toonzscript.rst). Farm services start from a shell with `-console` — [Using the Toonz Farm](https://opentoonz.readthedocs.io/en/latest/using_the_toonz_farm.html). Tahoma2D docs found describe GUI rendering and a render farm, but no CLI flags were found — [Tahoma2D rendering](https://tahoma2d.readthedocs.io/en/latest/rendering_the_animation.html).
- **Krita:** `kritarunner` runs Python scripts without the GUI "where possible" — [DeepWiki, AI-generated, secondary](https://deepwiki.com/KDE/krita/11.1-python-scripting-api). Users report it is poorly maintained, and `dockers()` is empty there — [krita-artists thread](https://krita-artists.org/t/scripting-help-programatically-editing-krita-files/8613). CLI `--export-sequence` can fail if output frames exist and can freeze with the GUI open; the workaround is a custom kritarunner script with `setBatchmode(True)` — [KDE bug 460631](https://bugs.kde.org/show_bug.cgi?id=460631). The scripting lessons cover importing image files as animation frames (`importAnimation`) and timeline control — [Krita scripting: animation](https://scripting.krita.org/lessons/animation). Command-line `krita --export-sequence --export-filename` exists — [docs.krita.org Linux command line](https://docs.krita.org/ca/_sources/reference_manual/linux_command_line.rst.txt).
- **Pencil2D:** `pencil2d [options] input -o out` exports a .pclx to images or video, with `--camera` and `--width`; video goes through FFmpeg — [pencil2d man page](https://www.mankier.com/1/pencil2d); [manpath](https://manpath.be/f39/1/pencil2d); [video export guide](https://www.pencil2d.org/doc/video-export-troubleshooting-guide).
- **Toon Boom Harmony (PAID):** ships command-line utilities in its bin folder (run with `-help`) and a `tbprocess` batch-processing queue for batch rendering — [Harmony 24 batch processing](https://docs.toonboom.com/help/harmony-24/premium/installation/batch/about-batch-processing.html); [Running a utility (H20)](https://docs.toonboom.com/help/harmony-20/essentials/utilities/run-utility.html); [Batch rendering (H14)](https://docs.toonboom.com/help/harmony-14/advanced/export/batch-rendering.html). An older page notes no batch vectorize/render on Linux for that version — [H14 Linux note](https://docs.toonboom.com/help/harmony-14/premium/installation/batch-processing/no-batch-vectorize-render-linux.html).
- **TVPaint (PAID):** no sources found in this session on George scripting or CLI rendering.

### Inferences
- Synfig fits "write a file, run a renderer, look at PNGs" best. It supports vector tweening between waypoints and skeleton/bone layers (from general knowledge of Synfig 1.4; not re-verified here). Its look is clean vector cut-out or tween, not rough hand-drawn, unless the agent adds per-frame jitter itself.
- Pencil2D's .pclx is a zip of XML plus bitmap/vector frames (general knowledge, unverified). An agent could write raster frames as PNGs from Python and use Pencil2D only as an exporter, but ffmpeg already does that, so Pencil2D adds little.
- Krita and OpenToonz are designed around a human with a tablet. Code-only use reduces them to frame import/export, and Python + Pillow/Cairo + ffmpeg covers that more reliably.
- Licences (general knowledge, not re-verified this session): Synfig GPL-3; OpenToonz BSD-3; Tahoma2D BSD-3; Krita GPL-3; Pencil2D GPL-2; Blender GPL; TVPaint and Harmony proprietary/paid.

### Gaps
- No verified `tcomposer` full flag list; no verified Tahoma2D CLI renderer.
- Synfig bones XML syntax not checked; Synfig not installed on this machine (install via apt `synfig` likely; untested).
- TVPaint George and Harmony scripting (Harmony uses a QtScript/JS API in its scripting docs per general knowledge) not confirmed by sources found here.

## Code-first vector and procedural "hand-drawn" animation (SVG/SMIL, Lottie, Rive, Manim, Motion Canvas, p5.js, Cairo, Rough.js, perfect-freehand)

### Takeaway
For a Python-only agent, the lightest high-control path is: generate per-frame stroke geometry in Python, turn it into pressure-varying filled outlines with **perfect-freehand (Python port)** or a hand-rolled Rough.js-style jitter, rasterise with Cairo/skia/Pillow, and encode with ffmpeg. JS tools (Rough.js, Motion Canvas/Revideo, p5.js, Lottie) need Node plus a headless browser. Motion Canvas itself needs a UI click to render; its fork Revideo renders headless.

### Cited Findings
- perfect-freehand has a Python port with `get_stroke(points, size=16, thinning=0.5, smoothing=0.5, streamline=0.5, simulate_pressure=True, taper_start..., ...)`. It returns an outline polygon to fill, and points can carry pressure — [perfect-freehand-python API](https://bigbluebutton.github.io/perfect-freehand-python/api.html); [docs](https://bigbluebutton.github.io/perfect-freehand-python). In the JS original, real pressure is the third value per point with `simulatePressure: false` — [perfect-freehand README](https://cdn.jsdelivr.net/gh/steveruizok/perfect-freehand@main/README.md).
- Rough.js options: `roughness` (0 = perfect, above 10 is not useful), `bowing` (curvature), and `seed` for reproducible drawings. Example: `rc.rectangle(15,15,80,80,{roughness:0.5, fill:'red'})` — [jsr @rough/roughjs docs](https://jsr.io/@rough/roughjs/doc); [npm roughjs](https://www.npmjs.com/package/roughjs). A Rust port `roughr` exists — [docs.rs roughr](https://docs.rs/crate/roughr/0.13.1).
- Motion Canvas renders to video through the `@motion-canvas/ffmpeg` exporter plugin — [motioncanvas.io rendering](https://motioncanvas.io/docs/rendering/video); [exporters repo](https://github.com/motion-canvas/exporters). Revideo (a fork) says Motion Canvas needs a UI button press to render, and that Revideo offers `renderVideo()` headless in Node plus parallel rendering — [Revideo README](https://raw.githubusercontent.com/midrender/revideo/main/README.md); [github.com/redotvideo/revideo](https://github.com/redotvideo/revideo).
- A general headless-browser-to-ffmpeg pattern (seek each frame, pipe to ffmpeg) exists for any HTML5 animation, including p5.js and SVG — [html5-animation-video-renderer](https://npmjs.com/package/html5-animation-video-renderer).

### Inferences
- Seeding the random generator by `(drawing_id, frame // 2)` gives proper line boil on twos: the line is stable across a held pair and re-jittered on the next drawing. The same trick works in GP (Noise `step=2`, verified) and in Rough.js (`seed`).
- Manim (MIT, Python, renders headless with Cairo or OpenGL through ffmpeg; general knowledge, not re-verified this session) is good for camera moves and morphing between shapes (`Transform` acts as automatic in-betweening). It looks like motion graphics unless strokes are roughened.
- SVG/SMIL and Lottie are delivery formats. Lottie JSON can be hand-written, and the agent can render it headless with tools like `rlottie`/`lottie-to-gif`/puppeteer (unverified). They suit tweened vector motion more than frame-by-frame drawing, though Lottie can swap shape groups per frame.
- Cairo (pycairo) or skia-python on CPU is fast enough for 1080p line-art frames on 4 cores (inference).

### Gaps
- Did not verify current Manim (ManimCE) version or licence in this session; did not test perfect-freehand install here.
- Rive: its comparison page claims MIT runtimes — [rive.app rive-vs-spine](https://rive.app/rive-vs-spine) (vendor claim). No headless Rive renderer workflow was found. The Rive *editor* is a GUI web app, so authoring rigs by code is impractical (inference).

## Cut-out and puppet rigs driven by code (Spine, DragonBones, Live2D-style mesh deformation)

### Takeaway
Puppet/cut-out tools give smooth character motion but not a hand-drawn look, and their editors are GUI-first. For a code-only agent the practical route is an in-house rig: Blender GP layers parented to armature bones (`layer.parent`/`parent_bone` exist, verified), the GREASE_PENCIL_ARMATURE/LATTICE/HOOK modifiers, or Synfig skeleton layers. Spine is commercially licensed.

### Cited Findings
- Spine runtimes are source-available, not FOSS. Distributing software that uses them requires a Spine licence at integration time, and web use needs a Spine Editor licence — [Spine Runtimes License](https://raw.github.com/EsotericSoftware/spine-runtimes/master/LICENSE); [spine-runtimes README](https://github.com/EsotericSoftware/spine-runtimes); [Spine forum 17246](https://en.esotericsoftware.com/forum/d/17246-license-for-runtimes).
- Rive claims MIT-licensed runtimes with no runtime fees — [rive.app](https://rive.app/rive-vs-spine) (vendor source).
- Blender 5.3 GP layers have `parent` and `parent_bone`, and GREASE_PENCIL_ARMATURE, LATTICE and HOOK modifiers are available — VERIFIED LOCALLY (introspection only).

### Inferences
- The Spine JSON skeleton format is documented and text-based, so an agent *could* write a skeleton plus animation JSON and render it with a runtime (for example spine-player in headless Chrome). Spine licensing still applies, and the art (attachments) must come from somewhere else.
- DragonBones (open source, MIT per general knowledge; the project has been largely inactive for years) and Live2D Cubism (proprietary SDK, free for small businesses per general knowledge) were not verified by sources found here. Both depend on GUI editors for mesh setup.
- Live2D-style mesh deformation can be imitated in Blender with a lattice or armature on GP strokes, which is scriptable.

### Gaps
- No sources found this session for DragonBones or Live2D Cubism licence terms.

## Summary comparison (licence, headless/CLI, quality ceiling, effort)

### Takeaway
Ranking for this machine (4 CPU cores, 15 GB RAM, no GPU, bpy 5.3 present): 1) **Blender Grease Pencil via bpy**: verified end to end headless (needs Mesa EGL libs), full drawn-animation feature set. 2) **Python + perfect-freehand/Cairo + ffmpeg**: simplest, total control, no dependency risk, but every feature (onion skin, in-betweens, camera) is hand-coded. 3) **Synfig**: XML + CLI, good for tweened or boned vector characters. 4) Manim, or Revideo/Motion Canvas/Rough.js (Node), for motion-graphics-style pieces. Avoid: Krita, OpenToonz, Pencil2D, TVPaint (paid), Harmony (paid), Spine (paid) as primary tools for a code-only agent.

### Cited Findings
| Tool | Licence | Headless/CLI | Code authoring of drawings | Source |
|---|---|---|---|---|
| Blender GP (bpy 5.3) | GPL (free) | Yes, verified; needs EGL (Mesa llvmpipe OK) | Full: strokes/points/radius/fill/frames/layers/modifiers/interpolate | local test; [5.1 notes](https://developer.blender.org/docs/release_notes/5.1/grease_pencil/) |
| Synfig | Free (GPL, general knowledge) | Yes (`synfig file.sif -t png -o out.png`) | Yes via .sif XML | [CLI wiki](https://wiki.synfig.org/Synfig_CLI_syntax) |
| OpenToonz/Tahoma2D | Free (BSD, general knowledge) | tcomposer (fragile on Linux) | ToonzScript limited, GUI console | [Morevna](https://morevnaproject.org/2016/11/27/use-opentoonz-cli) |
| Krita | Free (GPL) | kritarunner, buggy | Python API, GUI-oriented | [bug 460631](https://bugs.kde.org/show_bug.cgi?id=460631) |
| Pencil2D | Free (GPL) | Export only | No API | [man page](https://www.mankier.com/1/pencil2d) |
| Harmony | Paid | Batch utilities | Scripting (unverified) | [TB docs](https://docs.toonboom.com/help/harmony-24/premium/installation/batch/about-batch-processing.html) |
| TVPaint | Paid | Unknown | George (unverified) | none found |
| Revideo / Motion Canvas | MIT (general knowledge) | Revideo yes; MC needs UI | TS code | [Revideo](https://github.com/redotvideo/revideo) |
| perfect-freehand (py) | MIT (general knowledge) | Library | Pressure strokes | [API](https://bigbluebutton.github.io/perfect-freehand-python/api.html) |
| Spine | Paid | Runtimes only | JSON possible | [licence](https://raw.github.com/EsotericSoftware/spine-runtimes/master/LICENSE) |

### Inferences
- Quality ceiling for character animation is set by the drawings the agent can generate as coordinates, not by the tools. Blender GP and the pure-Python route both reach "professional pencil-test" look only if the agent has good pose and shape construction (for example from vectorised references or parametric character templates). This is the real effort cost.
- Realistic effort: Blender GP with a small helper library (stroke from points, hold-on-twos, boil seed, render + contact sheet) is about a day of setup for an agent. Synfig needs similar effort but has a less familiar XML schema. Pure Python is the fastest to start and the slowest to add features.

### Gaps
- No benchmark of EEVEE vs Workbench at 1080p for long shots; only small-resolution timings were measured.
- Licences marked "general knowledge" were not re-verified with a source in this session.
