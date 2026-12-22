# Agent skills and tools for making anime / stylised human characters (checked 22 Dec 2026)

Nothing was installed or run. Stars and last-push dates come from GitHub's search API on 22 Dec 2026. "Seen" means I looked at the image myself; "README" means the claim is the author's own. Lines marked **Inference** are mine.

## Is there a skill like lemo-opuscar but for human characters?

### Takeaway
Yes, one is close: **Mazat** (free, MIT, five days old). It ships ready-made anime bodies, hair and clothes with Claude-style skills, an MCP server and a Node command line, and exports a rigged VRM. It is a parts library plus editor, not "99 styles". No skill found makes good anime people purely from nothing with one prompt.

### Cited Findings

**Shortlist**

| # | Tool | Stars / last push / licence | What it outputs | Cost | CPU-only headless Linux? |
|---|---|---|---|---|---|
| 1 | [maravillalabs/mazat](https://github.com/maravillalabs/mazat) | 167 / 2026-12-21 / MIT | Rigged Anime, Chibi or PS2-style character, VRM 1.0 | Free | Build step: likely (Node script). Not tested on Linux |
| 2 | [YiShan8787/anime-3d-modeling](https://github.com/YiShan8787/anime-3d-modeling) | 0 / 2026-12-18 / MIT | Character sheet to rigged, animated GLB by Blender script | Free | Likely; author tested Blender 4.5.18 on Windows 11 only |
| 3 | [makehumancommunity/mpfb-mcp](https://github.com/makehumancommunity/mpfb-mcp) + [mpfb2](https://github.com/makehumancommunity/mpfb2) | 12 / 2026-11-24 / GPL-3.0; mpfb2 910 / 2026-12-20 | Realistic parametric human, Rigify rig, IK pose tools | Free | MPFB itself: probable. MCP bridge: unverified headless |
| 4 | [olatunde85/3d-gen (Ara)](https://github.com/olatunde85/3d-gen) | 63 / 2026-12-21 / MIT code, CC0 base assets | Realistic rigged human + 261 animations, GLB/FBX | Free | Likely (`npx ara3d export`, Node 20+) |
| 5 | [Somiona/OpenVibeModel](https://github.com/Somiona/OpenVibeModel) | 140 / 2026-12-19 / MIT (examples CC BY-NC-SA) | 19 Blender character-modelling skills | Free | Poor fit: built around an open Blender window |
| 6 | [hrabanazviking/Seidr-Smidja](https://github.com/hrabanazviking/Seidr-Smidja) | 30 / 2026-12-21 / Apache-2.0 | YAML spec + base VRM to edited VRM + preview renders | Free | Designed headless; quality unverified |

**1. Mazat (best match)**
- Agents get an MCP server (`tools/mcp.js`), a command line and three skills: create, edit, import — [README](https://github.com/maravillalabs/mazat).
- Install: Node 22.12+, `npm ci --omit=dev`, then `node tools/create.mjs recipe.json name`; output is an editable project plus VRM — [agent docs](https://mazat.maravilla.fun/docs/agents/). (The README says Node 24; docs and skill say 22.12+.)
- The skill picks Male/Female bodies, Slim/Athletic/Muscular etc. presets, hair, eye, brow and clothing by ID, then recolours fabric by hex. There is a separate `Outerwear` slot. Shading presets include Anime, Flat, three-tone "Hoyo", and black-and-white "Manga" — [create-avatar SKILL.md](https://github.com/maravillalabs/mazat/blob/main/.agents/skills/create-avatar/SKILL.md).
- The desktop editor is listed for Windows and macOS, and the browser editor for any browser — [README](https://github.com/maravillalabs/mazat).
- Quality (seen, [home page](https://mazat.maravilla.fun/)): "Open late" shows a dark-haired young man in a dark blazer in teal/orange neon; "First flurry" shows a brown-haired girl in coat and scarf in snow. Both read as real anime figures, with hard two-tone shadows, thin outlines and well-formed hands. The look is modern anime-game 3D, not 90s cel. Finished shots use added lighting and backgrounds.
- Blender route: a supplied script runs `blender --background --factory-startup --python blender_preview.py` and saves a .blend and PNG. Tested on Blender 4.3.2 with VRM add-on 3.4.2, EEVEE, Standard colour management — [import skill](https://github.com/maravillalabs/mazat/blob/main/.agents/skills/import-mazat/SKILL.md).
- All published checks were on Windows with an RTX 4090. Animation retargeting, other platforms and moving cameras "need their own checks" — [compatibility.md](https://github.com/maravillalabs/mazat/blob/main/docs/compatibility.md).
- Known limits: a swapped hair mesh has no independent spring motion ([skill](https://github.com/maravillalabs/mazat/blob/main/.agents/skills/create-avatar/SKILL.md)); the author warns of "weird clothing combinations that clip" ([Reddit](https://www.reddit.com/r/aigamedev/comments/1yo10s9/you_guys_asked_me_to_open_source_my_anime/)).
- Licence: exported characters may be used in personal and commercial films, no attribution — [licence page](https://mazat.maravilla.fun/docs/license/).
- User reaction: 421 points, mostly positive. One user said they spent about half their usage trying to make this themselves "and it kept coming out ass"; another said "The animation is cooked" (ambiguous) — [Reddit thread](https://www.reddit.com/r/aigamedev/comments/1yo10s9/you_guys_asked_me_to_open_source_my_anime/). These are first impressions, not long-term reviews.

**2. anime-3d-modeling (best code-built people)**
- Workflow: sheet first, measure it, grow the body, paint two tones, rig, write motion in code, then fix the three worst faults each round. Used on six creatures and about ten people. Needs Blender 4.5, Python with numpy/pillow/playwright — [README](https://github.com/YiShan8787/anime-3d-modeling).
- Stated limits: "not a one-click generator"; **faces need a base head you supply** (none bundled); loading tested in Three.js only — [README](https://github.com/YiShan8787/anime-3d-modeling).
- Quality (seen, README gallery): three full-body anime figures with convincing outfits and proportions, close to their 2D sheets. Faces are small in the pictures and stiffer than Mazat's. Their designs are existing anime characters (fan models), so they show skill, not reusable assets.
- Zero stars, no independent users found.

**3. MPFB MCP** — early beta, 56 tools: create a human, add clothes, make a Rigify rig, pose bones and hands (`grip`, `fist`), and measure mesh intersections between two characters or a character and a prop — [README](https://github.com/makehumancommunity/mpfb-mcp). README also says MPFB can be driven without this bridge.

**4. Ara 3D Gen** — built on the CC0 MakeHuman data; riding poses for fourteen vehicles fitted to the rider, and imports Mixamo, VRoid or Blender characters (FBX, GLB, VRM) so "every Ara animation plays on it" — [README](https://github.com/olatunde85/3d-gen). The demo includes a character on a motorcycle. Quality (seen): realistic, plain, early-game-engine look; not anime.

**5. OpenVibeModel** — `npx skills add Somiona/OpenVibeModel`; recommends Blender 5.1+ and working live in the open Blender window through two MCP servers, and tells agents not to fall silently back to background scripts. Its rules forbid importing finished third-party models — [README](https://github.com/Somiona/OpenVibeModel). Quality (seen): very good anime result, but the example is a furry cat-boy made with a different model (Astra 6.3) and many rounds of human correction. Useful to us mainly as review checklists.

**6. Seidr-Smidja** — headless Blender + VRM add-on, YAML spec, previews from several angles; base library "ships empty", with a script to download a seed VRM; author reports 489 *non-Blender* tests passing — [README](https://github.com/hrabanazviking/Seidr-Smidja). A badge still says "Vertical Slice Not Yet Forged". Treat as unproven.

**Looked at and not recommended**
- [azakhary/humanoit](https://github.com/azakhary/humanoit) (6,388 stars, 2026-12-21, MIT code): impressive editor with a `humanoit-anime` skill. But running it locally needs a "prepared private asset directory" ([README](https://github.com/azakhary/humanoit)), and it depends on Epic/MetaHuman data; its own docs say wide use would need a non-Epic base ([packages.md](https://github.com/azakhary/humanoit/blob/main/docs/packages.md)). Mesh exports keep the native head, **not** the illustrated anime head ([anime skill](https://github.com/azakhary/humanoit/blob/main/skills/humanoit-anime/SKILL.md)). Hype versus our need.
- [droppedoutofcontext/claude-3d-character-skill](https://github.com/droppedoutofcontext/claude-3d-character-skill) (13 stars, 2026-10-31, MIT): works for characters of "a few large forms"; for faces it switches to image-to-3D services.
- [AILateststudio/cartoon-from-design](https://github.com/AILateststudio/cartoon-from-design) (4 stars, 2026-10-23, code MIT): traces one design sheet into a 2D vector puppet, rendered with Remotion; CPU-friendly idea. The shipped example is dinosaurs, not people.
- [kmtalha/anime-studio-agent-skills](https://github.com/kmtalha/anime-studio-agent-skills), [santoshbaggam/character-design](https://github.com/santoshbaggam/character-design), [tinhthanh/character-skill-build](https://github.com/tinhthanh/character-skill-build): 1 star each; only listings read, no quality evidence.

**Paid or GPU routes**
- [nanocle/Charakuru](https://github.com/nanocle/Charakuru) (3,699 stars, 2026-12-06, source-available) + [Claude Code skill](https://github.com/kokushin/charakuru-claude-code) (39 stars, 2026-11-29, MIT): one full-body image to VRM with expressions and swaying parts. Skill needs Tripo credits, Codex CLI for images, Blender 5.2+. Sponsored by Tripo; business use has revenue conditions.
- [luccacerfz/character-factory-skills](https://github.com/luccacerfz/character-factory-skills) (59 stars) and [bakboem/ai-3d-character-pipeline](https://github.com/bakboem/ai-3d-character-pipeline) (178 stars): descriptions name Tripo. READMEs not read.

### Inferences
- **Mazat is the first thing to try.** It removes the hardest step (face, hair, hands), and one recipe file per person gives the same character in every shot.
- Likely free route: Mazat recipe → VRM → Blender 5.3 with the VRM add-on → our own cel/ukiyo-e shading and outlines → poses. MToon is only a starting material.
- Mazat's asset origin deserves care. Folder names such as `EllaPrototypeVRM1_v1` ([library](https://github.com/maravillalabs/mazat/tree/main/public/library)), its slot names and its 57 face shapes resemble VRoid-style exports. The public notices list code/icon licences, not where the models came from. The author states MIT and commercial use; I found no contradiction and no proof.

### Gaps
- Whether Mazat has a leather or biker jacket: catalogue images not seen. A recoloured outerwear piece may be needed, or a jacket modelled on top.
- Mazat on Linux, on Blender 5.3, and hugging/riding deformation: untested.
- Mazat has no GitHub issues yet, so no bug history.

## Which Blender MCP servers or skills are good at characters?

### Takeaway
General Blender skills help with rigging, shading and checking, but do not supply a good human. Reviews say characters are the weak spot. For our headless container a skill that runs scripts is a better fit than an MCP server that controls an open window.

### Cited Findings
- [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) (7,050 stars, 2026-12-16, MIT) targets Blender 5.3; its [rigging skill](https://github.com/el4cteo/blender-skills/blob/164b01d081a3a45920402b527c0dddb4b02a3b14/skills/blender-character-rigging/SKILL.md) runs by script. A `blender-character-rigging` skill is already available in this environment (**Inference:** probably this one).
- [arjun988/blender-skills](https://github.com/arjun988/blender-skills) (8,983 stars, 2026-12-10, MIT) has a [character-artist skill](https://www.skills.sh/arjun988/blender-skills/character-artist) for topology guidance. No human result images were found.
- [sandraschi/blender-mcp](https://github.com/sandraschi/blender-mcp) (79 stars, 2026-12-21, MIT) describes itself as headless with VRM support. Description only.
- A MindStudio review says: "Don't expect character models"; a rig with weights and IK is "not realistic with current MCP capabilities"; organic shapes and visual judgement fail — [MindStudio](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance). A company blog; the Rigify-based skills above partly contradict its rigging claim.

### Gaps
- No side-by-side test of Blender MCP servers on people was found.

## Code-first anime tools: VRM, generators, Live2D, layer splitting

### Takeaway
VRM tools are mature, free and CPU-friendly. Single-picture Live2D is strong for a face or half-body talking to camera, but wrong for riding and hugging. The best layer splitter needs a GPU, with a small free online quota.

### Cited Findings
**VRM**
- [VRM Add-on for Blender](https://github.com/saturday06/VRM-Addon-for-Blender) (1,784 stars, 2026-12-21, MIT) says it supports Blender **2.93 to 5.3**. Version 4.10.6 came out 18 Dec 2026 and it has a Python automation API — [Blender Extensions](https://extensions.blender.org/add-ons/vrm/).
- [pixiv/three-vrm](https://github.com/pixiv/three-vrm) (2,387 stars, 2026-12-22, MIT) shows VRM in Three.js. Mazat uses it as its reference, with an exact pixel match — [compatibility.md](https://github.com/maravillalabs/mazat/blob/main/docs/compatibility.md).
- VRoid Studio MCP servers exist: [brainrom](https://github.com/brainrom/vroid-studio-mcp) (41 stars), [froz3ncore](https://github.com/froz3ncore/VRoid-Character-MCP) (14), [nhodges](https://github.com/nhodges/mcp-vroid) (17, Wayland GUI automation). All drive the desktop app, so they need a screen.
- Free motion transfer: [BVH-Motion-Retargeter](https://github.com/BacteriaJun/BVH-Motion-Retargeter) (77 stars, MIT) targets VRM rigs in Blender. Description only.

**Layer splitting**
- [See-through](https://github.com/shitagaki-lab/see-through) (6,352 stars, 2026-11-14, Apache-2.0, SIGGRAPH 2026) splits one anime picture into up to 23 filled-in layers as a PSD. Local use needs about 12–16 GB of graphics memory, or 8 GB in reduced modes. A free Hugging Face demo allows about 1–2 pictures a day, and a ModelScope demo is free.

**Live2D skills**
- [pengx17/live2d-forge](https://github.com/pengx17/live2d-forge) (674 stars, 2026-12-21, MIT): one portrait to a WebGPU puppet; uses an image-generation step.
- [shino369/live2d-from-image](https://github.com/shino369/live2d-from-image) (253 stars, 2026-12-21, MIT): local See-through or Nano Banana for layers, then PSD2Live. Its README warns that a convincing side view takes iteration and a front view leaves unseen parts undetermined.
- [img2live2d-skill](https://github.com/youngstudent2/img2live2d-skill) and [Live2D-AutoRig](https://github.com/InariNGT-Ofiicial/Live2D-AutoRig): descriptions say they need Nano Banana 3.

### Inferences
- Live2D-style puppets could serve two or three held close-ups (blink, hair in wind), using See-through's free demo once per picture. They cannot turn, straddle a motorcycle or hug.

### Gaps
- No good CPU-only layer splitter found. PSD2Live on this Linux container not checked.

## Does it work when an LLM sculpts humans from code?

### Takeaway
From nothing: usually bad, especially faces. It improves a lot with (a) a ready-made base body or head, (b) a multi-view reference sheet, and (c) many rounds of render, measure and fix.

### Cited Findings
**Failures**
- "So so so bad… not even passably bad in a stylistic way", even with reference images and several rebuilds — [r/aigamedev, June 2026](https://www.reddit.com/r/aigamedev/comments/1ue9sci/tips_to_get_claude_to_make_a_3d_character/).
- Claude + Blender characters look like "a 1993 bowling alley animation" — [r/ClaudeAI, Nov 2026](https://www.reddit.com/r/ClaudeAI/comments/1xtwf12/work_flow_for_claude_blender_with_character/).

**Successes**
- **Closest proof for our film:** a 40-second toon-shaded Blender short written by Claude Code. The boy is a **MakeHuman base**, not sculpted, with CMU and Mixamo motion capture and Line Art outlines. No image or video generator. It took 25 versions and about 16,000 lines of Python. The boy holds each pose for 4 frames so he reads as hand-drawn — [r/ClaudeAI, Dec 2026](https://www.reddit.com/r/ClaudeAI/comments/1yf92lb/claude_code_made_this_40second_short_in_blender_i/). It ran on a Mac mini M5 Pro with EEVEE, about 10 seconds per drawing; our CPU will be slower.
- Laying six reference views into the viewport took one user (with Astra 6.3) from "sleep paralysis demon to furrybait" — [r/aigamedev](https://www.reddit.com/r/aigamedev/comments/1yo4mpr/gpt_63_astra_blender_tip_for_character_models_why/).

**What fails, from a real build log** ([OpenVibeModel lessons](https://github.com/Somiona/OpenVibeModel/blob/main/docs/lessons.md))
- A single front picture does not give depth; check 3/4, above and below early.
- Hair hides a bad skull. Check the bare head first.
- Eyes "wrong" was not eye spacing, but the white-of-eye ratio and how the upper lid covers the iris.
- Wrists split when bent, elbows go through sleeves, half-closed eyelids cut the eyeball. Check halfway frames, not just the final pose.
- Lock the parts that already look right before changing others.

### Gaps
- Reddit evidence is anecdotal. No formal benchmark for anime humans was searched in depth.

## What does lemo-opuscar do for people, and is there an add-on?

### Takeaway
It draws people as flat 2D shapes in code. The 80s-anime head is good for a bust in 3/4 view, but there is no reusable full-body human system. No people-focused fork or add-on was found.

### Cited Findings
- [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar): 31,766 stars, last push 2026-11-26. Code is MIT (so `head80.js` can be adapted commercially), demo films CC BY 4.0, and the guides are CC BY-NC 4.0 with an extra permission for people making films with them — [README licence section](https://github.com/lemomo-ai/lemo-opuscar#licence).
- Local clone, `styles/cel-anime-80s/demo/`: `head80.js` (308 lines) draws one head from three angles (front, 3/4, side) with preset expressions; `hands.js` is 35 lines; `rider.js` (162 lines) draws a rider and motorcycle. It is canvas drawing, not 3D — [style folder](https://github.com/lemomo-ai/lemo-opuscar/tree/main/styles/cel-anime-80s).
- Quality (seen, `stills/styleframe.jpg`): purple-haired rider with headset and neon streaks. Strong colour and hair; the face is clean but simple, and the shoulders and body are blocky.
- Its own guide lists the pitfalls: "hair like tentacles, a face like a paper mask", and "front views are the hardest drawing → hide them behind a visor, a windscreen or backlight" — [cel-anime-80s STYLE.md](https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/cel-anime-80s/STYLE.md).
- Another style says code-made faces and gestures "always look stiff, so this style never shows them" — [memphis-diorama STYLE.md](https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/memphis-diorama/STYLE.md).
- The ukiyo-e style keeps figures small, about 80–130 px, with faces in a few strokes — [ukiyoe STYLE.md](https://github.com/lemomo-ai/lemo-opuscar/blob/main/styles/ukiyoe/STYLE.md).
- Forks and derivatives by name search: [mv-director](https://github.com/Yari-tuber/mv-director) (144 stars; lyric and beat timing for music videos, can use lemo-opuscar styles), [claude-video](https://github.com/zhgarylu/claude-video) (88; real presenter video). None is about better drawn people.

### Inferences
- Best split: Mazat-type 3D characters for people; lemo-opuscar for colour rules, painted backgrounds, tape look and print texture; visor, helmet, backlight and small ukiyo-e figures to hide weak faces.

### Gaps
- Private or unlisted forks cannot be ruled out.
- skills.sh was seen only through search hits; X and YouTube were not searched in depth.
