# Craft of good-looking anime human characters: 3D techniques, image-based routes, and ranking

Research date: 2026-12-22. Reading key:
- **[page]** = page read directly. **[search]** = search-result summary only, page not opened. **[project]** = evidence already in this repo.
- Direct fetches were blocked for most hosts, so official pages were read through Firecrawl. The Motomura PDF (ggxrd.com) could not be loaded; the talk is cited through an AI-made summary of the video, so treat fine details as secondary.
- The approved design pictures are not in this checkout and were not viewed. The current 3D look was judged from `music-video/assets/sheets/sheet_characters.jpg` (v1 sheet) and `assets/lib3d/toon.py`. No render of the newer `hero.py` characters was viewed.
- Nothing was installed or run. Every "should look better" statement below is untested.

## 1. What do professionals do so 3D reads as hand-drawn anime, and what can be scripted in bpy?

### Takeaway
Guilty Gear Xrd worked because artists replaced computed 3D results by hand: normals, shadow areas, shade colours, lines and every pose. The mechanisms are scriptable; the drawing judgement inside them (face, hair shapes, folds) is not. That judgement already exists in the approved pictures, so any 3D route should take it from them.

### Cited Findings
**Guilty Gear Xrd (GDC 2015, still the standard reference)** — all from the [talk summary, page](https://videohighlight.com/v/yhGjCzxJV3E) unless marked; original at [GDC Vault](https://gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The)
- Guiding rule: "killing everything 3D". The look had to be handcrafted; calculation alone did not give satisfactory results.
- Cel shading is binary (lit or unlit), so small surface noise shows. Hand-edited face normals were essential for a clean anime face.
- **No self-shadowing.** It was considered and dropped as uncontrollable, especially with big hair and coats. Shadow areas were painted into vertex colours instead.
- Each character has its own light, separate from the stage light.
- Two colour textures: a base for lit areas and a tint for shaded areas. Shade colour is a chosen colour that signals material, not a darkened base.
- Outer lines: inverted hull, with separate normals for the hull and for shading. Vertex-colour channels control outlines and lighting thresholds.
- Inner lines: UVs laid out so line width is controlled and edges stay sharp close up.
- Animation: full animation looked more 3D, so each frame is its own key pose, with the mesh deformed per key and about 500 bones per character.
- Cost: about 2 months modelling plus 2 months animation **per character**, 3-4 modellers working in parallel, about 40,000 triangles.
- Arc System Works says its 3D fighters since Xrd use the inverted hull because thickness and colour can be set per vertex — [ASW Academy, search](https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng)

**Face shadows**
- Genshin-style face shading is a light map per face, not custom normals; Data Transfer normals give a similar but not identical result — [ArtStation blog, search](https://bjayers.artstation.com/blog/category/5)
- One artist who transferred normals from a proxy face said it still was not a pure anime look — [Polycount, search](https://polycount.com/discussion/comment/2666647)

**Blender 5.3 (released 10 Nov 2026)**
- Adds Material Lighting nodes (Light Evaluation, Light Accumulation, Light Info, Shadow Raycast) that let artists control each light inside a toon material. They are for **EEVEE** — [80.lv, 8 Dec 2026, page](https://80.lv/articles/how-to-build-an-anime-toon-shader-with-blender-5-3-s-lighting-nodes)

**Painted-texture films**
- Arcane: artists painted shadows and highlights onto the 3D assets — [80.lv, search](https://80.lv/articles/a-closer-look-at-texturing-in-arcane-part-2). More in `research_notes/Claude hand drawn 2D animation/hybrid_drawn_pipelines.md`, Q1.

**What our own files show [project]**
- `toon.py` uses a Cycles Toon BSDF with "hard, real cast shadows", a default shadow of base colour x one scene tint, and a rim light on every material. The first two are the opposite of what Xrd did.
- The v1 sheet shows problems that shading cannot fix: arms that do not join the shoulders, block feet, tube limbs with no folds, face skin visible on the back of the head, tiny low-contrast features, equal-weight cyan edges, and no tiger embroidery.

### Inferences
| Technique | Scriptable in bpy? | Needs artistry? |
|---|---|---|
| Remove self-shadows; shade from a fixed per-character light direction | Yes, fully | No |
| Separate lit and shade colours per material | Yes | Little: sample both from the approved pictures |
| Face normals from a smooth proxy | Yes | Some tuning per view |
| Face shadow threshold (SDF) map | Yes: blend a few masks | **Yes**: the masks must be drawn well |
| Outline weight by vertex group | Yes | Some |
| Hair as large clumps with a fixed highlight band | Yes: curves plus a painted mask | **Yes**: silhouette and clump design |
| Eyes as flat layered shapes | Yes, best as textures cut from the approved picture | **Yes** if drawn from scratch |
| Camera-dependent face fixes | Yes: shape keys driven by view angle | **Yes**: each corrected view must be designed |
| Poses held on 2s and 3s | Yes | **Yes**: pose quality |
| Jacket folds, cloth design, embroidery | Projection is scriptable | **Yes**: take it from the picture |

- An emission-only shader (dot of normal and light direction, compared with a painted threshold, then lit or shade colour) reproduces the Xrd logic in Cycles without EEVEE. It should also need few samples.
- Xrd took months of specialist work per character. Matching the design pictures by pure scripted modelling is not realistic.

### Gaps
- No primary source found on Studio Orange, Polygon Pictures or Science Saru character methods; CGWorld was not searched in depth.
- Hair-ring, eye-construction and camera-dependent deformation advice is common practice plus inference, not sourced here.
- Whether EEVEE 5.3 renders in a GPU-less container was not tested.

## 2. Projected paintings and 2.5D puppets: quality and limits

### Takeaway
Using the approved picture itself as the visible surface keeps its quality. A free 2026 tool, See-through, splits one anime picture into up to 23 filled-in layers. It suits held and lightly moving shots; it does not solve a full walk, a big turn or a hug.

### Cited Findings
- **See-through** (arXiv [2602.03749](https://arxiv.org/abs/2602.03749), Feb 2026): turns one anime illustration into inpainted semantic layers with drawing order, for 2.5D use.
- Apache-2.0; up to 23 layers, PSD output, default 1280 resolution. VRAM about 12-16 GB, about 10 GB with offload, about 8 GB quantised — [GitHub, page](https://github.com/shitagaki-lab/see-through)
- Free browser demo on [Hugging Face](https://huggingface.co/spaces/24yearsold/see-through-demo): "1-2 PSD extractions per day", about 2-3 minutes each — [GitHub, page](https://github.com/shitagaki-lab/see-through)
- It does no rigging, and the authors say it is not yet image-to-Live2D — [GitHub, page](https://github.com/shitagaki-lab/see-through)
- Independent test: 23 parts in 2 min 5 s; the restacked image was nearly identical to the original; eyes split into brow, lash, white and iris. Faults: a side ponytail merged into back hair, and shoes missing from the PSD — [lilting.ch, page](https://lilting.ch/en/articles/see-through-anime-layer-decomposition)
- Same reviewer: best for a single character, front to slightly angled, clean colour. Likely to struggle with hands or props over the face, strong perspective, or full scenes — [lilting.ch, page](https://lilting.ch/en/articles/see-through-anime-layer-decomposition)
- **Stretchy Studio**: free, open source, imports See-through PSDs, auto-rigs them, timeline animation — [GitHub, search](https://github.com/MangoLion/stretchystudio). Export formats not verified.
- Skeletal animation of a drawing keeps geometry but deforms flowing hair and skirts badly; video diffusion moves them well but distorts the drawing. The authors combine both and separate hair as its own layer — [arXiv 2509.06573, abstract](https://arxiv.org/abs/2509.06573)
- [project] `story/DIRECTOR_LOG.md` Round 11: one drawn rider placed in the 3D ocean road "holds together"; the weak point is that the rider is a single drawing. Round 13: tracing the 3D proxy is capped by the 3D model's quality.

### Inferences
| Shot | Works? | How |
|---|---|---|
| Rider in profile | **Best fit** | Profile picture as cards on the 3D bike; move torso lean, hair, jacket hem, lamp light |
| Face close-up, held look, blink | **Very good** | Layered eyes, brows, hair; a few degrees of head turn |
| Bust or 3/4 with small push-in | Good | Picture projected on simple relief; limit camera move to about 10-15 degrees (estimate) |
| Walk | Limited | Frame waist-up or from behind; otherwise several drawn poses or image-to-video |
| Hug | Poor as a puppet | Draw 3-5 joint key poses as one picture, hold each; or image-to-video |
| Large turn or orbit | No | Cut, or use new drawings |

- Projection from one front picture smears on the sides. Use one picture per camera angle, not one texture for all.
- The PSD layers can become image planes in Blender with an armature or lattice, all scriptable and CPU-friendly.

### Gaps
- No published test on black leather jackets, helmets or riders. This must be tested on the approved pictures.

## 3. Image-to-3D for anime characters

### Takeaway
Free image-to-3D can give a better body, hair and jacket **proxy** than our current mesh, but no independent evidence was found that anime faces hold up in close-up. Use it for distant shots, pose guides and shadows, not hero faces.

### Cited Findings
| Tool | Free tier | Free-output licence | Rigging | Cheapest paid |
|---|---|---|---|---|
| [Meshy](https://www.meshy.ai/pricing) [page] | 100 credits/month, up to 10 assets, 10 downloads (Meshy 6 Lite) | CC BY 4.0: commercial use **with credit** | Appears included on Free (excluded features show a dash; this one does not), with 20 library clips | Pro $20/mo, or $12/mo billed yearly at $144 (sale) |
| [Tripo](https://www.tripo3d.ai/pricing) [page] | 200 credits/month, about 13 models, 15 exports (H2.5 only) | **Non-commercial**, public models | Auto Rig costs 20 credits; free access unclear | Pro $20/mo |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) [page] | Open model plus [HF demo](https://huggingface.co/spaces/microsoft/TRELLIS.2) | MIT; nvdiffrast/nvdiffrec have separate terms | None stated | Needs at least 24 GB VRAM to self-run |
| [StdGEN](https://github.com/hyz317/StdGEN) [page] | [HF demo](https://huggingface.co/spaces/hyz317/StdGEN) | Code Apache-2.0, **checkpoints research-only** | None stated | - |

- StdGEN is anime-specific and outputs decomposed parts; half-body input gives weaker results and hair depends on mask quality — [GitHub, page](https://github.com/hyz317/StdGEN)
- **Hunyuan3D**: a 2026 timeline lists 2.1 (June 2025) as the last open-weights release; claims that 3.5 is open come from a non-Tencent site — [search](https://app.cinevva.com/guides/ai-3d-model-generation-timeline-2026). Its licence excludes the EU, UK and South Korea [search].
- Newer research: StdGEN++ (Sept 2026, [DOI](https://doi.org/10.1109/TPAMI.2026.3735703)), SeparateGen (Jan 2026, [DOI](https://doi.org/10.1109/TVCG.2026.3652452)), HairDeck, which makes stylised hair cards with spring bones from one image ([arXiv 2610.40599](https://arxiv.org/abs/2610.40599)), and AniGen, which generates mesh, skeleton and skinning together ([arXiv 2604.08746](https://arxiv.org/abs/2604.08746)). Code and licences not checked.
- **VRoid Studio** (free, parametric anime characters): Pixiv allows commercial use of its supplied meshes, textures and presets unless an item says otherwise — [guidelines, search](https://vroid.com/en/studio/guidelines)

### Inferences
- A VRoid head is probably a safer anime base than the current base mesh or an AI mesh, because it is built as an anime face with separate hair and eyes. It needs the user at a desktop app, and its default look is modern and generic, not 90s.
- AI meshes usually bake lighting into the texture and fuse hair, face and clothes. Expect to discard the texture and re-project the approved picture.

### Gaps
- No independent anime-face comparison found; most reviews are written by vendors.
- Rodin prices and CharacterGen's current status were not verified.

## 4. AI-image route: consistency, and image-to-video versus keyframes in a hybrid

### Takeaway
This is the only zero-cost route that starts at the quality the user already approved. Use generated pictures as the drawings, 3D for bikes and worlds, and image-to-video only for motion a puppet cannot do.

### Cited Findings
**Google Flow limits** — [Google Flow Help, page](https://support.google.com/flow/answer/16526234?hl=en)
- 50 credits per day without a subscription, no rollover.
- Veo 3.1 Lite: 10 credits per 4, 6 or 8 s clip at 720p.
- Omni Flash 1.2: 1 credit/s at 360p, 3 credits/s at 720p, up to 10 s.
- Free video may be unavailable about 2-5 PM UTC (7:30-10:30 PM IST); images still work then.
- The page gives no credit cost for images.
- Upscaling to 1080p is for paid plans only. Plus adds 200 credits/month, Pro adds 1,000; prices seen only in search were $4.99 and $19.99 a month [search, India prices not checked].

**Consistency**
- Google says Omni can reference and combine ingredients to keep control and consistency — [DeepMind, search](https://deepmind.google/models/gemini-omni/). Omni 1.1 also takes up to 3 s of reference video — [Google blog, search](https://blog.google/innovation-and-ai/technology/developers-tools/build-with-gemini-omni-1-1-flash/)
- Label each reference in the prompt (which image is the character, what it does) — [Higgsfield guide, search](https://higgsfield.ai/blog/how-to-use-gemini-omni-flash-multi-shot-video)
- It still drifts: small variations build up across shots — [MindStudio, search](https://www.mindstudio.ai/blog/how-to-use-google-flow-gemini-omni-video-editing); a user reports major identity drift in video-to-video — [Google AI forum, search](https://discuss.ai.google.dev/t/major-identity-drift-and-character-consistency-failure-in-video-to-video-generation/173742)
- Omni output carries an invisible SynthID mark and C2PA data — [Google, search](https://blog.google/intl/en-ie/products/gemini-omni/). Whether free downloads also carry a visible mark is unverified.

**Our own tests [project]**
- Kling free web (4.5 Preview, 848x480): the rider side profile was "the best shot", but the visible watermark ruled it out as final footage; the tiger was barely visible (`DIRECTOR_LOG.md` Round 16).
- Nano Banana repeatedly drew the tiger gold, changed jackets and changed bikes between pictures (`story/keyframes/README.md`).

### Inferences
**Recommended consistency kit per lead (stills only)**
1. One master picture. Always attach the master, never a copy of a copy.
2. Turnaround: front, 3/4, profile, back, same scale, plain background, flat light.
3. Head sheet: 6-8 expressions, plus eyes closed, half-closed and mouth shapes.
4. Separate detail sheet for the tiger, patch, collar and helmet.
5. For each shot, attach master + matching turnaround view + **a Blender render of the exact pose, camera and bike**. The render fixes layout; the master fixes the look.
6. Change one thing per request. Reject any picture with a wrong tiger, jacket or bike.
7. Add the tiger as a tracked decal in Blender if it keeps drifting.

**Image-to-video or keyframes?**
| | Image-to-video | Pictures as keyframes in the 3D hybrid |
|---|---|---|
| Best for | Hug, walk, hair and cloth, atmosphere | Riding, close-ups, held poses, beat-locked cuts |
| Consistency | Drifts, changes details | Locked: the same picture is reused |
| Bikes and world | Redrawn each time | Exact 3D |
| Resolution | 720p free | Any |

- Free capacity: 5 Veo Lite clips a day (40 s), or about 16 s a day of Omni at 720p. For 71 shots at 3 takes each, all-Veo would take about 43 days; using it for about 12 hard shots takes about 8 days.
- Generate video in front of a plain flat colour where possible, key it, drop to 2s or 3s, and composite it into the Blender world. Untested here.

### Gaps
- Google's official Nano Banana guidance (ai.google.dev) was blocked, so reference-image limits are unverified.
- Veo and Kling free-output commercial terms were not checked. Check before release.

## 5. Free GPU options in December 2026

### Takeaway
Hugging Face demos are enough for layer splitting and test meshes. Kaggle is the best free place to run models yourself. No free tier comfortably runs the largest video models.

### Cited Findings
| Service | Free allowance | Confidence |
|---|---|---|
| [HF ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu) | 2 min/day without login, **5 min/day** with a free account, 40 min/day PRO. 48 GB default. Free accounts older than 30 days can host 2 Spaces | [page] |
| Kaggle | About 30 GPU h/week, sessions up to 12 h | [search](https://gpuperhour.com/blog/free-cloud-gpus-and-credits); weekly figure is user-reported. One source says P100 was retired 15 Sept 2026 |
| [Google Colab](https://research.google.com/colaboratory/faq.html) | No published limits; GPU type varies, usually T4 | [search] |
| Lightning AI | Conflict: older guides say 15 credits/month; a report says it became a one-time grant (5 + 25 with a card) on 21 Sept 2026 | [search](https://www.usagepricing.com/blueprint/activity/lightning-ai-2026-09-21-gpu-rate-card-reprice) |

### Inferences
- On a 16 GB T4: See-through fits (8-16 GB); AniDoc colouring fits (about 14 GB, see earlier notes). TRELLIS.2 (24 GB) does not officially fit; ToonComposer (about 57 GB) does not.
- See-through's demo limit of 1-2 a day is enough: about 10 key pictures in 1-2 weeks, or one Kaggle session.

### Gaps
- No Kaggle page confirming the current quota or GPU types was opened. The user can see the live quota in account settings.

## 6. Ranking and ordered fixes

### Takeaway
Best route at about zero cost: **the approved pictures as the actual characters, inside our 3D bikes and worlds**. Keep the 3D bodies as hidden guides for pose, contact, shadows and distant figures.

### Cited Findings
- The evidence for this order is in sections 1-5: Xrd's labour cost (1), See-through's result and limits (2), licence and quality gaps in image-to-3D (3), Flow limits and drift (4).

### Inferences
**Ranking (judgement, not a measured test)**
| Rank | Route | Looks like the designs | Consistent | Cost | Main risk |
|---|---|---|---|---|---|
| 1 | **Hybrid:** approved pictures as layered puppets and held key drawings, 3D bikes and worlds | Highest | High if pictures are reused | 0 | Limited turning; layer clean-up |
| 2 | **Image-to-video** from those pictures, for selected shots | High | Medium | 0 within 50 credits/day | Drift, 720p, slots |
| 3 | **3D body with approved picture projected** and painted shade | Medium-high from one angle | High | 0 | Smears off-angle |
| 4 | **VRoid or image-to-3D base + Xrd-style shading** | Medium | High | 0 | Generic face; Tripo free is non-commercial |
| 5 | **Current base mesh + better toon shader** | Low-medium | High | 0 | Face and clothes stay weak |
| 6 | Code-drawn flat vectors | Rejected by user | High | 0 | - |

Use 1 for most shots, 2 for the hug, walk and big hair or cloth motion, and 3 or 4 for distant or fast shots.

**Fixes for the existing toon-shaded character, most valuable first**
1. **Stop using the 3D face in close-ups.** Put the approved face on it: flat layered eyes, brows and mouth cut from the picture, one set per view.
2. **Repair the silhouette before shading.** Join shoulders, replace block feet, correct head-to-body ratio, add collar, cuff and hem shapes. Test it as a solid black shape beside the design.
3. **Rebuild hair as 8-15 large pointed clumps** with a full scalp cap, a designed fringe, and one fixed highlight band.
4. **Turn off self-shadows on characters.** Shade from a fixed per-character light direction; paint the permanent shadows (under chin, fringe, jacket hem).
5. **Smooth the face normals** from a simple proxy, so the face shows at most one clean shadow shape.
6. **Choose lit and shade colours by hand**, sampled from the pictures. Remove the single scene-wide tint.
7. **Project the jacket art** (tiger, stripes, folds) from the picture. Black leather needs drawn highlight shapes or it reads as a hole.
8. **Fix lines:** dark ink, thicker on the outer silhouette, thin or absent inside the face. Keep the cyan rim only where the scene has a real light.
9. **Pose and hold:** strong key poses on 2s or 3s, no smooth interpolation, small per-pose shape fixes.
10. **Match the picture's finish:** slight line softness, grain and halation over the whole frame.

**Smallest useful test before committing:** one 4-second rider-profile shot and one face close-up, made with route 1, shown beside the approved picture. Go on only if the user prefers it.

### Gaps
- The ranking has not been tested on this film's pictures. Steps 2 and 3 were judged from the v1 sheet; the newer `hero.py` version may already fix part of them.
