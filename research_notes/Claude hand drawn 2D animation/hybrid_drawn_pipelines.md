# Hybrid production pipelines for a hand-drawn 2D anime look (small team + AI coding agent)

Research date: 2026-12-16. Method: free WebSearch plus WebFetch only. **Network note:** WebFetch could reach github.com but was blocked (DNS not allowed in this session) for ebsynth.com, cgchannel.com, digitalproduction.com, docs.blender.org, ggxrd.com and fxguide.com. Facts from those sites come from search-result summaries, not full pages. Treat them as secondary and check them when access allows. No Firecrawl or paid tool was used.

## Q1. How do studios get a hand-drawn feel from 3D (Guilty Gear Xrd, Arcane, Spider-Verse, anime CG), and which concrete techniques apply?

### Takeaway
Every successful 3D-to-2D production uses the same small set of moves. Animators pose only key frames with no interpolation (stepped, held on twos or threes). Artists control shading by hand (edited vertex normals, painted shadow masks, flat 2-3 tone ramps) instead of trusting physical light. Lines get per-vertex or artist-drawn thickness. 2D effects and texture are drawn on top. All of these can be done in Blender with bpy and scripts. The hard part is art direction per shot, not rendering.

### Cited Findings
**Guilty Gear Xrd (Arc System Works, GDC 2015, an older source but still the standard reference)**
- The GDC 2015 talk "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D" by Junya C. Motomura set the goal of rebuilding a 2D fighter in full 3D "while maintaining all of its old-school 2D charms" — [GDC Vault](https://gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The); handout PDF at [ggxrd.com](https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) (blocked here, not read).
- The team used "limited animation", the Japanese practice of using fewer frames, to create the 2D illusion — [Game Developer](https://gamedeveloper.com/art/see-i-guilty-gear-xrd-i-s-striking-2d-3d-art-deconstructed-at-gdc-2015); [Arc System Works](https://www.arcsystemworks.com/?p=812).
- They did not use the usual keyframe-and-interpolate 3D method. They borrowed sprite and multi-cel methods and relied on key frames only. Characters have no normal maps, artists control the cel shading directly, and custom lighting keeps faces bright and anime-like. Each character has about 40,000 polygons and 400-600 bones so it can deform in exaggerated 2D ways — [Game Watch (JP)](https://game.watch.impress.co.jp/docs/news/20150307_691725.html) (from a search summary).
- Motomura says they store control data in vertex attributes (vertex normals, vertex colours, UVs) because "texture data is very resolution dependent" in close-ups. Interior lines use the "Motomura line" technique, which draws pixel-aligned lines in UV/texture space, on the nose, eyes, clothing and so on. A vertex-colour shadow bias is applied on the face — [Polycount, Motomura post](https://polycount.com/discussion/comment/2187337/).
- A 4Gamer article, as summarised on Polycount, lists these techniques: a hand-painted vertex-colour mask for edge (outline) thickness, a hand-tweaked vertex AO mask for self-shadowing, and proxy meshes used to smooth normals — [Polycount](https://polycount.com/discussion/comment/2187337/).
- Arc System Works' own lecture says all ASW 3D fighting games since Xrd use the inverted-hull outline: an inverted, slightly enlarged duplicate of the mesh drawn back-faces only. Its advantage is per-vertex control of line thickness and colour — [ASW Academy "Guilty Gear Toon Line Control Techniques"](https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng).
- Hull thickness in world space makes lines thicker close to the camera. A screen-space offset keeps line width constant. A Blender geometry-nodes version (offset along the normal, back-face-only solid material) is documented here — [19829984 tech-art blog](https://19829984.github.io/tech_art/2023/03/02/GeonodeOutline.html).

**Arcane (Fortiche)**
- Characters are 3D models and rigs. 2D animation adds texture and effects such as smoke, water, fire and dust — [RedShark News](https://redsharknews.com/why-netflixs-arcane-looks-so-good-how-fortiche-ramped-up-the-animation-pipeline).
- Artists painted shadows and highlights by hand onto the 3D assets instead of leaving shadows to the renderer — [80.lv texturing in Arcane](https://80.lv/articles/a-closer-look-at-texturing-in-arcane-part-2) (from a search summary).
- Hand-drawn effects are animated on twos (12 fps) against smoother 3D characters. Fights switch between ones and twos for impact. Backgrounds are 2D matte paintings projected onto simple 3D geometry to give parallax. Compositing is done in Nuke and After Effects — search summaries of [RedShark](https://redsharknews.com/why-netflixs-arcane-looks-so-good-how-fortiche-ramped-up-the-animation-pipeline), [80.lv backgrounds](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds), [VFX Voice S2](https://vfxvoice.com/riot-games-and-fortiche-get-revolutionary-with-arcane-season-2/). I found no primary studio source for the exact 12 fps figure.
- Season 2 added watercolour and charcoal styles — [Creative Bloq](https://www.creativebloq.com/art/2d-animation/how-the-creative-team-behind-netflixs-arcane-pushed-the-animation-even-further-for-the-second-season).

**Spider-Verse (Sony Pictures Imageworks)**
- Imageworks' ink-line tool has a manual mode, which attaches artist-drawn curves to the animated 3D geometry, and an ML mode. In the ML mode a regression model inside Houdini, trained on the artists' past corrections, predicts where line strokes go — [SIGGRAPH blog (Mitchells vs. the Machines)](https://blog.siggraph.org/?p=13404); [fxguide "Ink Lines and Machine Learning"](https://www.fxguide.com/?p=246246) (blocked, summary only).
- Stepped animation is "more often than not 12 frames per second, but it's a fluid scale", and animators move between ones and twos within a shot — [VFX Voice](https://vfxvoice.com/?p=5908138); [AWN](https://www.awn.com/animationworld/creating-stylized-universe-sonys-spider-man-spider-verse). Across the Spider-Verse went from 1s up to 6s and needed a dedicated variable-rate pipeline layer — [SIGGRAPH 2023 "Fitting Variable Rate Animation…"](https://history.siggraph.org/learning/fitting-variable-rate-animation-into-a-modern-feature-film-pipeline-by-oskarsson-and-chazot); linework talk: [SIGGRAPH 2023 "Linework in Across the Spider-Verse"](https://history.siggraph.org/learning/linework-in-spider-man-across-the-spider-verse-by-grochola-maccari-lee-and-boulet-gilly).
- The film had a dedicated inking team — [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/).

**Anime CG studios**
- Cel-look 3DCG anime usually combines contour-line rendering, toon shading and limited animation (a lower frame rate) — [Kobe Univ. seminar (Yamamori)](https://main.h.kobe-u.ac.jp/kobe_studio_seminar/articles/published/20161007_yamamori); survey of toon shading for anime: [OLM / IEICE 2024 (Anjyo)](https://olm.co.jp/rd/journal-of-ieice-202402/?lang=en).
- Sanzigen describes its finishing step as adding shades to the polygon model so it looks 2D — [Pixivision](https://www.pixivision.net/en/a/3122). Polygon Pictures (Knights of Sidonia, Ajin, Blame!) and Orange (Land of the Lustrous) are the usual examples — [TV Tropes, a low-quality source](https://tvtropes.org/pmwiki/pmwiki.php/Main/CelShaded).

### Inferences
- A technique checklist the agent can implement in Blender (inference, built from the sources above):
  1. **Stepped keys**: set all F-curve keyframes to CONSTANT interpolation, or bake and then delete frames so poses hold for 2 or 3 frames (ones for fast action, as Arcane and Spider-Verse do). The agent can script per-shot "on 2s/3s" timing from a timing table.
  2. **Pose-to-pose with per-pose cheats**: because nothing is interpolated, each held pose can be fixed for camera view (shape keys, bone scale), as Xrd's 400-600 bones allow.
  3. **Face shading**: transfer normals from a sphere or proxy mesh to the face (Data Transfer modifier, or a Normal Edit modifier aimed at an empty) to get clean anime face shadows. Add a painted vertex-colour or texture mask as shadow bias.
  4. **Toon ramp**: in EEVEE use Shader to RGB, then a Color Ramp with CONSTANT interpolation (2-3 bands).
  5. **Lines**: inverted hull (Solidify modifier with flipped normals and a back-face material, thickness taken from a vertex group) for outer contours, plus Grease Pencil Line Art for creases and intersections.
  6. **Hand-made extras**: hand-drawn or Grease Pencil smears and multiples on the 1-2 frames of fast arcs, 2D effects on twos, and a paper or brush texture overlay in compositing.
- The Spider-Verse ML line tool is not available to the public. A small team gets close with Line Art plus manual Grease Pencil fixes on held keys. Because poses are held, only about 1/2 to 1/3 of the frames need fixing.

### Gaps
- Motomura's handout PDF and the full GDC talk were not readable here (blocked or paywalled), so the exact vertex-colour channel layout for Xrd is unverified. Polycount notes that a widely quoted layout is from a UE3 project, not Xrd.
- I found no primary source on how Japanese CG studios edit face normals. The method above is common community practice (inference).

## Q2. EbSynth: versions, licence, CLI or library, CPU vs GPU, quality limits, key frames per shot, similar tools

### Takeaway
Use two EbSynths. The **original open-source EbSynth** (jamriska/ebsynth) is public-domain C++ with a CLI and a Linux CPU-only build, so it is scriptable by an agent. **EbSynth 2** (released September 2025) is a proprietary, mainly browser-based app with a free 720p tier and paid tiers. Use the open CLI, or the AGPL Python wrapper Ezsynth, for an automated CPU pipeline. Expect to add key frames wherever motion, occlusion or new content appears.

### Cited Findings
- The original EbSynth repo: the code is "released into the public domain". The README warns that PatchMatch is patented by Adobe (US 8,861,869) and users must avoid infringing it. It has build scripts for Linux (CPU+CUDA or CPU-only), macOS (CPU-only) and Windows, and is used as `ebsynth -style style.png -guide src.png tgt.png [-weight w] ... -output out.png` with options `-uniformity -patchsize -pyramidlevels -searchvoteiters -patchmatchiters -extrapass3x3 -backend [cpu|cuda]`. It supports multiple guide pairs (the StyLit example weights each guide 0.66). The method is non-neural patch-based synthesis that gives "crisp results" — [github.com/jamriska/ebsynth](https://github.com/jamriska/ebsynth) (fetched).
- This CLI stylises one frame per call. It has no built-in video propagation or key-frame blending, which the old EbSynth Beta app and wrappers provide — [jamriska/ebsynth](https://github.com/jamriska/ebsynth) (README shows only single-image use, plus my reading).
- **Ezsynth** is a Python library that reworks EbSynth for video. It is licensed AGPL-3.0 and has Linux CPU-only and CPU+CUDA build scripts. It offers edge guides (`edge_method` PST/Classic/PAGE), optical flow (RAFT by default, also Ef-RAFT and FlowDiffuser), weights `edg_wgt/pos_wgt/wrp_wgt`, several style images with forward and reverse blend passes, and masking. CuPy is optional. FlowDiffuser needs about 15 GB of VRAM. The README says it is "not intended to be used as an installable module". It has no releases. Tested setups listed are NVIDIA GPU machines only — [github.com/Trentonom0r3/Ezsynth](https://github.com/Trentonom0r3/Ezsynth) (fetched).
- Another wrapper, ebsynth_utility, is an older Stable Diffusion WebUI extension — [github.com/Lcosd/ebsynth_utility](https://github.com/Lcosd/ebsynth_utility).
- **EbSynth 2** was released around September 2025. It is browser-based (Chrome recommended) and has a real-time preview, a timeline and layers. It markets itself as "without generative AI", but an optional Generate Image feature uses SDXL, and output made with it falls under SDXL licence terms — [CG Channel](https://www.cgchannel.com/?p=170455), [Digital Production](https://digitalproduction.com/2025/09/24/ebsynth-v2-real-time-preview-timeline-layers/), [80.lv](https://80.lv/articles/photoshop-for-video-ebsynth-2-released), [CGWorld JP](https://cgworld.jp/flashnews/01-202509-EbSynth-V2.html) (all from search summaries).
- EbSynth 2 pricing (sources conflict): a permanent free tier with 720p MP4 export; Pro at about $20 a month (up to 4K, PNG sequences); a Studio tier described as offline with command-line automation, priced as "custom" or "$200/month/seat" depending on the source. GPU acceleration is reported for NVIDIA, AMD and Apple Silicon — third-party aggregators via search, e.g. [aisotools](https://aisotools.com/pricing/ebsynth), [SourceForge](https://sourceforge.net/app/ebsynth/web-app/). Low reliability. Verify on ebsynth.com, which was blocked here.
- Official guidance: "Start with a single keyframe. Create additional keyframes by fixing broken areas in already synthesized frames." Quality depends on optical flow from the guide video. Soft lighting helps, textured surfaces track better than flat or shiny ones, and a higher frame rate reduces blur in fast shots — [ebsynth.com](https://ebsynth.com/) / [FAQ](https://ebsynth.com/faq) (search summary).
- Known failure cases: heavy occlusion, complex or fast motion, motion blur and reflections all cause artifacts that need more key frames or manual fixes — [comum.rcaap.pt thesis](https://comum.rcaap.pt/bitstreams/ee27fa4f-2ae2-4d4b-81a2-bddeb53ab5dc/download); [Blockchain.News review](https://blockchain.news/ai/ebsynth) (search summaries). A user says EbSynth's key-frame blending "is really starting to show its age" — [HF discussion](https://huggingface.co/CiaraRowles/TemporalNet2/discussions/5).
- StyLit (illumination-guided example-based stylisation of 3D renders) is the research ancestor. Its multi-guide mode is reproduced in the EbSynth CLI example — [jamriska/ebsynth](https://github.com/jamriska/ebsynth).

### Inferences
- **The best guide for anime is a 3D render, not live action.** From Blender the agent can render clean guide passes: flat-colour object or material IDs, normals, a toon-shade pass, Line Art lines, UV or position. These have no lighting flicker and no motion blur, which removes most of the failure modes EbSynth lists. Feed them as several `-guide` pairs, StyLit-style.
- **Key frames per shot (inference, not sourced):** 1 key frame for a held or slow shot. A new key frame each time a large hidden area appears (a head turn, an arm crossing the body) or about every 10-30 frames in moving shots. Because stepped animation holds each pose for 2-3 frames, you only synthesise the unique drawings, which is 1/2 to 1/3 of the frames.
- **Blending two key frames** (the old EbSynth Beta behaviour): run forward from key A and backward from key B, then cross-fade or Poisson-blend in the overlap. Ezsynth does this. With the bare CLI the agent has to write it (ffmpeg or numpy blend).
- **Avoid flicker the anime way:** hold frames on 2s or 3s instead of fighting temporal noise. Some boil is acceptable and even reads as hand-drawn.
- **Licence:** the CLI is public domain, so it is fine to bundle. Ezsynth is AGPL, which is fine for internal tools but matters if you distribute it. Patent risk (PatchMatch) is noted by the author. I did not check whether the patent has expired (a 2014-era US patent would normally run until about 2032).

### Gaps
- I could not read ebsynth.com, so the current EbSynth 2 price, the Studio CLI and the exact licence terms are unverified and conflict across aggregators.
- I found no published CPU timing for EbSynth. Rough expectation (inference): patch-based synthesis at 720p is about seconds to tens of seconds per frame on 4 CPU cores. Benchmark it locally.
- Last-commit date of jamriska/ebsynth: not shown on the fetched page.

## Q3. Line extraction from renders or video and making lines feel hand-drawn (rotoscope and trace pipelines)

### Takeaway
For 3D sources, take lines straight from geometry: Blender Grease Pencil Line Art (exact contours, creases, intersections, material borders as editable strokes) or the inverted hull. Use image-space extractors (XDoG, Canny, Anime2Sketch, MangaLineExtraction) only for live action, 2D footage or EbSynth output. Make lines hand-drawn by varying thickness and pressure along the stroke, adding stepped noise (boil) that changes on twos or threes, and redrawing jitter per held drawing, not per frame.

### Cited Findings
- **Blender Line Art modifier (Grease Pencil)**: Line Thickness is an integer from 1 to 200 (default 25), with separate Opacity. Chaining has an Image Threshold that joins nearby segment ends, a Geometry Space chaining option, and fuzzy chaining that treats all line types as one. Crease priority is object Line Art crease override > mesh auto-smooth angle > Line Art default — [Blender API 4.3 GreasePencilLineartModifier](https://docs.blender.org/api/4.3/bpy.types.GreasePencilLineartModifier.html); [Blender manual](https://docs.blender.org/manual/en/3.5/grease_pencil/modifiers/generate/line_art.html) (search summaries; docs.blender.org blocked for fetch).
- In the 5.x API the type is still `bpy.types.GreasePencilLineartModifier` (source_type defaults to COLLECTION, target material, vertex groups, cache toggle, material mask bits) — [API 5.0](https://docs.blender.org/api/5.0/bpy.types.GreasePencilLineartModifier.html), [API 5.2](https://docs.blender.org/api/5.2/bpy.types.GreasePencilLineartModifier.html). Line Art was migrated to Grease Pencil v3 — [PR #117028](https://projects.blender.org/blender/blender/pulls/117028). The 5.1 release notes say changes to Grease Pencil fills "might" break some modifier setups — [5.1 GP release notes](https://developer.blender.org/docs/release_notes/5.1/grease_pencil/).
- **Line boil in Blender**: the Grease Pencil Noise modifier randomises position, strength, thickness and UV. Its randomize Steps mode applies a new random value every N frames (Step), and a Keyframes mode applies it only on key frames. Noise Offset shifts the noise spatially along the stroke, not in time — [Blender manual 4.2 Noise modifier](https://docs.blender.org/manual/sr/4.2/grease_pencil/modifiers/deform/noise.html). There is an old bug (2019) where Step was ignored in final render — [T67939](https://developer.blender.org/T67939). It was reportedly redesigned later, but check render against viewport.
- **Image-space extractors**: Anime2Sketch (MIT, last push August 2023) — [cedro3 fork](https://github.com/cedro3/anime2sketch), [awesome.ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fmukosame%2Fanime2sketch). MangaLineExtraction (PyTorch, "Deep Extraction of Manga Structural Lines"; HF port is MIT) — [kiligon mirror](https://github.com/kiligon/MangaLineExtraction_PyTorch), [HF](https://huggingface.co/p1atdev/MangaLineExtraction-hf/raw/6afbcc3d3c6abb49de3c4d69544aa3b4c0884f7c/README.md). LineDistiller — [hepesu/LineDistiller](https://github.com/hepesu/LineDistiller). AniLines (HF demo) — [HF space](https://huggingface.co/spaces/aidenpan/AniLines-Anime-Lineart-Extractor/blob/main/app.py).
- XDoG and Anime2Sketch each produce one line style and can miss details such as eyelash style or ink-filled areas — [SIGGRAPH Asia 2022 paper (Ashtari et al.) via gwern](https://Www.Gwern.net/doc/ai/nn/gan/2022-ashtari.pdf).

### Inferences
- **Recommended 3D-to-lines stack (Blender, CPU-friendly):**
  - Line Art on a collection. Enable contour, crease, intersection and material-border lines, with crease angle set per object. Use chaining with a small image threshold so long strokes stay whole.
  - Add Thickness and Opacity modifiers (or Time/Noise/Smooth) after it, so pressure tapers at stroke ends. Get varying width from a vertex group or a curve falloff along the stroke.
  - A stepped Noise modifier (Step = 2 or 3, matching the animation timing) gives boil that changes per drawing, not per frame.
  - Optionally bake Line Art to real strokes on key poses and let an artist correct them. This is the "genga correction" pass.
- **For live-action or 2D guides:** OpenCV Canny or XDoG (pure numpy, fast on CPU) for quick lines; MangaLineExtraction or Anime2Sketch (PyTorch CPU inference works but is slow, roughly seconds per frame at 1080p, unverified) for cleaner anime-style lines. Then run the per-drawing jitter in post: displace with a noise field reseeded every 2-3 frames.
- **Rotoscope pipeline:** guide video → hold frames at 12 or 8 fps (ffmpeg `fps=12` or select) → extract lines → vectorise if needed (e.g. potrace) → artist cleanup on key drawings → flat colour fill → composite. Holding frames first makes extraction cheaper and looks more anime.

### Gaps
- I found no reliable tutorial with anime-specific Line Art settings (all results were reference docs). The settings above are inference.
- I did not confirm whether the Noise modifier Step-in-render bug is fixed in Blender 5.x.
- Licences of MangaLineExtraction's original repo and of LineDistiller were not checked.

## Q4. Traditional anime pipeline vocabulary the agent should follow, and how each step maps to tools

### Takeaway
The standard anime chain is storyboard (e-konte) → layout → genga (key animation) + timesheet → sakkan checks → douga (in-betweens and cleanup) → shiage (colour) → satsuei (compositing). This maps cleanly onto a 3D-hybrid pipeline. The timesheet becomes a machine-readable timing table that the agent uses to drive stepped keys, holds, frame holds and render ranges.

### Cited Findings
- Layout designs how characters and backgrounds are arranged and move, based on the storyboard. Key animation draws the key points and records timing on a "timesheet". In-between animation draws the frames between the keys. Finishing colours each drawing, then compositing combines materials "according to the timing of the timesheet" — [ABEMA Times](https://times.abema.tv/en/articles/-/10229971?page=2).
- Layout also settles camera angle and pans. The anime layout system dates from Miyazaki's work on Heidi (1974) — [Sakugabooru blog "Layout Crisis"](https://blog.sakugabooru.com/2022/08/05/the-layout-crisis-the-collapse-of-animes-traditional-immersion-and-the-attemps-to-build-it-anew/); [Sakuga Wiki – Layout checks](https://sakuga.fandom.com/wiki/Layout_checks).
- Genga are the raw key frames and are rough in motion by nature. They go through supervision (sakkan), where drawings may be redrawn. Douga is final line cleanup plus in-betweens — [somon anime guide](https://somon.neocities.org/anime_guide/general_process); [glossary](https://wiki-6n2.pages.dev/glossary/anime); [Anime Corner – animation directors](https://animecorner.me/the-different-roles-of-animation-directors-in-anime).
- Krita ships a Japanese Animation Template (timesheet-style layout) — [Krita docs](https://docs.krita.org/Japanese_Animation_Template_for_Krita).
- Limited animation, on twos or threes (12 or 8 drawings a second at 24 fps), and switching to ones for impact are standard in Xrd, Arcane and Spider-Verse — see Q1 citations.

### Inferences
- **Mapping each step to tools (inference):**
  | Anime step | Hybrid equivalent | Tool / agent task |
  |---|---|---|
  | E-konte (storyboard) | Animatic | Grease Pencil 2D storyboard in Blender, or Krita. ffmpeg assembles the animatic with audio. |
  | Settei (model sheets) | Rigged 3D model + toon material + line setup | Blender. Agent scripts the material and modifier stack. |
  | Layout | Camera blocking and background projection | Blender camera, matte painting projected on proxy geometry (Arcane style). |
  | Genga + timesheet | Key poses on stepped curves + timing table (CSV/JSON: frame, drawing ID, hold length, ones/twos/threes) | Animator poses. Agent sets CONSTANT interpolation, generates holds from the table, flags smear frames. |
  | Sakkan correction | Per-pose fixes for camera view | Shape keys or bone scale per key; Grease Pencil overdraw on rendered key frames. |
  | Douga | Extra in-between poses only where needed; line cleanup | Animator adds breakdowns. Line Art bake plus smoothing; EbSynth propagates painted keys. |
  | Smears / multiples | Hand-drawn or modelled smear on 1-2 frames | Grease Pencil drawing, or mesh stretched along the motion arc; multiples as duplicated limbs. |
  | Shiage (colour) | Toon shader 2-3 bands + painted shadow masks | EEVEE Shader to RGB + constant ramp, vertex-colour masks. |
  | Haikei (backgrounds) | Painted BG or stylised render | Painted plates, or EbSynth on a BG render. |
  | Satsuei (compositing) | Comp: lines over colour, BG, glow, paper texture, camera shake, frame holds | Blender compositor or ffmpeg filtergraphs. |
- The agent should store timing as data (the "digital timesheet") and never hand-edit interpolation in each shot. That keeps on-twos and on-threes consistent and auditable.

### Gaps
- I found no authoritative English source for an exact timesheet (X-sheet) column layout. The Krita template is the nearest free reference.

## Q5. What is realistic on a CPU-only Linux machine (4 cores, 15 GB RAM, Blender 5.3 bpy, ffmpeg) vs what needs a GPU

### Takeaway
Most of the hybrid pipeline runs on CPU: Blender toon rendering, Line Art and Grease Pencil, the stepped-animation logic, ffmpeg compositing, the open EbSynth CLI (CPU backend), and OpenCV XDoG or Canny. The things that really need a GPU are neural optical flow at speed (RAFT and FlowDiffuser in Ezsynth), diffusion-based stylisation, and fast neural line extractors at 1080p for long shots. These can run on CPU only for short clips or overnight batches.

### Cited Findings
- The EbSynth repo provides a Linux CPU-only build and a `-backend cpu` flag — [jamriska/ebsynth](https://github.com/jamriska/ebsynth).
- Ezsynth has a Linux CPU-only build, but it was tested only on NVIDIA GPUs, CuPy acceleration is GPU-only, and FlowDiffuser needs about 15 GB of VRAM — [Ezsynth](https://github.com/Trentonom0r3/Ezsynth).
- The EbSynth 2 browser app recommends a dedicated GPU. 4K or long sequences need a capable GPU — aggregator search summaries ([itechguides](https://www.itechguides.com/products/ebsynth/), low reliability).

### Inferences (not benchmarked; verify locally)
- **Works on CPU:** EEVEE needs a GPU or OpenGL context. Headless with no GPU, use Cycles on CPU with a toon setup (Shader to RGB is EEVEE-only, so in Cycles use light-path or diffuse-based ramp tricks instead), or the Workbench engine for flat colour plus Grease Pencil lines. Grease Pencil Line Art is computed on CPU. Rendering only unique drawings (on 2s or 3s) halves or thirds render time. At 720p, short shots are practical.
- **Check first:** whether Blender 5.3 in background mode can run EEVEE without a GPU (it needs an OpenGL/Vulkan context; software rendering via Mesa llvmpipe may work but slowly). This decides between EEVEE toon and Cycles or Workbench.
- **EbSynth CLI on CPU:** practical for 720p and dozens to a few hundred unique frames per shot. Use classic (non-neural) optical flow, e.g. OpenCV DIS or Farneback, instead of RAFT. Or, with 3D guides, skip optical flow and use rendered guide passes, which is better anyway.
- **Neural line extractors (PyTorch CPU):** usable for key frames or short clips. Prefer XDoG or Canny for bulk work.
- **Needs a GPU or cloud:** diffusion or AI video stylisation, RAFT or FlowDiffuser at scale, real-time EbSynth 2 preview.
- **Memory:** 15 GB is enough for Blender scenes of a few character rigs. Line Art on very dense scenes is the main RAM and CPU risk. Use the Line Art cache and limit it to character collections.

### Gaps
- I found no published CPU benchmarks for EbSynth, Line Art or Anime2Sketch. All timing figures above are estimates.
- Blender 5.3 specifics (EEVEE headless on CPU, Grease Pencil modifier changes after 5.1) were not verifiable because docs.blender.org was blocked.
