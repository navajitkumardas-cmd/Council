# Agent skills, MCP servers and research on LLM-generated 2D animation (as of Dec 2026)

Method note: research done 2026-12-16 using WebSearch plus WebFetch. WebFetch could reach github.com and raw.githubusercontent.com, but **glama.ai, skills.sh, arxiv.org, kingy.ai and alphasignal.ai were blocked by the session network** (DNS failure). Claims about those pages rest on search-engine snippets and summaries, not full-page reads. Firecrawl was not used.

Rating scale used below for "closeness to frame-by-frame drawn character animation": 5 = draws a new drawing per frame with a hand-made look; 3 = procedural/puppet character with a hand-drawn rendering style; 1 = tweened motion graphics only.

## 1. Claude Code skills and agent skill collections for animation

### Takeaway
The most complete working example of Claude producing hand-drawn-looking character animation is **ClaudeAnimationBase** (MIT, about 3.7k stars, 2026): Claude Opus 5.5 writes p5.js + p5.brush code with brush strokes and "boiling" linework, renders it headlessly and checks contact sheets. Many other skills exist (Blender Grease Pencil, Remotion), but they are either thin API cheat-sheets or motion-graphics tools.

### Cited Findings
**ClaudeAnimationBase (JohnHeibel) - closeness 3, the strongest "hand-drawn feel" result found**
- README: "A starter kit for animating hand-painted-style cartoons with Claude": p5.js + p5.brush, the Clawd character, 31 acted emotions, and a guide for the model. Derived from the music video "I'm Upping My P(doom)". MIT licence; about 3.7k stars, 369 forks, 15 commits; footer dated 2026 — [GitHub README](https://github.com/JohnHeibel/ClaudeAnimationBase)
- Workflow: the model storyboards first, builds shot by shot, and renders contact sheets to check its own work. `render.mjs` renders headlessly through Chrome to contact sheets, frame strips, crops, stills and MP4. Setup needs Node.js, Chrome and ffmpeg — [GitHub README](https://github.com/JohnHeibel/ClaudeAnimationBase)
- Model: Claude Opus 5.5. The test videos were made at xhigh reasoning in Claude Code — [GitHub README](https://github.com/JohnHeibel/ClaudeAnimationBase). Conflict: one X post (reported by search summary) says the author ran it with GLM-5.3 Flash — [Trendshift / search summary](https://trendshift.io/repositories/257490); [AlphaSignal](https://alphasignal.ai/news/claudeanimationbase-turns-a-single-prompt-into-hand-painted-mp4-cartoons) (fetch blocked)
- Lessons the author reports: a higher reasoning level makes scenes more "extravagant" and detailed; asking for a storyboard before coding helps; give broad instructions plus specific requirements and use subagents. Without a dedicated GPU, watercolour fills render at seconds per frame — [GitHub README](https://github.com/JohnHeibel/ClaudeAnimationBase)
- The sibling ANIMATION_GUIDE.md (PDoomVideo) shows the technique. `jit(a)` gives hand-drawn jitter "reseeded 12×/s", so the linework boils, which in effect is boil on twos at 24 fps (inference). Shots must be pure functions of `t`, use `hash(i)` and never `Math.random()`, because frames render in parallel and out of order. Characters are procedural, parameterised functions (`clawd()`, `researcher()`) with squash `sq` and `sx`/`sy`, pose offsets and arm angles. Rules include "use squash and stretch, anticipation and overshoot (backOut, elasticOut)" and shots of 1.4–4 s "so the gag must read instantly". The review loop is contact sheets, then full-size stills, then the first and last frames plus frames every 0.1 s around hits. The guide does not cover smears, on-twos character timing or redrawing per frame — [ANIMATION_GUIDE.md](https://raw.githubusercontent.com/JohnHeibel/PDoomVideo/master/ANIMATION_GUIDE.md)
- A related community skill "p5-paint-animation" is listed on buildwithclaude.com — [buildwithclaude](https://buildwithclaude.com/skill/p5-paint-animation) (not opened)

**Blender Grease Pencil skills - closeness 2–4 depending on use; immature**
- `blender-grease-pencil` (terminalskills) is listed on skills.sh. Per the search summary, it is a Claude Code skill with code examples for objects, materials, modifiers and frame-by-frame animation, installed to `~/.claude/skills/` with no MCP needed — [skills.sh](https://skills.sh/terminalskills/skills/blender-grease-pencil); [openskillindex](https://openskillindex.com/skills/terminalskills-skills-blender-grease-pencil) (fetch blocked; licence and install count unverified)
- `scenario-blender-grease-pencil` (scenario-labs) targets Grease Pencil v3 on Blender 5.2 — [skills.sh](https://www.skills.sh/scenario-labs/skills/scenario-blender-grease-pencil) (snippet only)
- Other Blender skills (blender-mcp by vladmdgolam, "Blender 3D", blender-toolkit) are general 3D, not 2D — [claudeskills.info](https://claudeskills.info/skills/vladmdgolam/agent-skills/blender-mcp/); [skillselion guide](https://skillselion.com/guides/best-blender-skills-for-claude-code)
- This environment itself ships a `blender-stylized-npr` skill that covers Line Art and Grease Pencil for toon rendering (observed in the session skill list; this is a 3D-to-2D NPR approach, not drawn animation).

**Remotion skills (official) - closeness 1**
- Remotion publishes official Agent Skills (`npx skills add remotion-dev/skills` or the `remotion-dev/claude-code-plugin` marketplace), with skills such as remotion-best-practices, remotion-create, remotion-markup, remotion-studio and remotion-render — [Remotion docs](https://www.remotion.dev/docs/agents/skills); [Tella guide](https://www.tella.com/blog/how-to-use-remotion-agent-skills-with-claude-code)
- Typical outputs reported are logo reveals and motion graphics — [MindStudio](https://mindstudio.ai/blog/remotion-claude-code-animated-logo-reveals-motion-graphics)

### Inferences
- The skills that work best treat Claude as a programmer of a deterministic renderer, with procedural characters plus jitter and brush textures, and a visual self-check loop (contact sheets). They do not treat Claude as a draughtsman drawing each frame.
- Grease Pencil skills give the right substrate (real per-frame strokes, onion skin, on-twos keys in Blender), but no source showed a convincing Claude-made character result from them.

### Gaps
- I could not open skills.sh pages, so the Grease Pencil skills' licences, install counts and quality are unverified.
- I found no Live2D, OpenToonz or Toon Boom Claude skill.
- I found no Anthropic-published animation skill. Anthropic's example skills (e.g. canvas-design) are static art.

## 2. MCP servers that let Claude control animation software

### Takeaway
There are MCP servers for Blender (general, plus at least two with Grease Pencil tools), After Effects (several), Krita (painting only), ComfyUI (official and community), Pencil2D, OpenToonz (a PyPI package exists), Aseprite, Piskel, Spine2D and Lottie Creator. Most are community projects with few stars. Only the frame-based pixel and 2D tools (Aseprite, Piskel, Pencil2D, Blender 2D GP) expose real per-frame drawing.

### Cited Findings
- **Blender 2D MCP** (Glama listing): "AI-driven 2D drawing and animation for Blender 5.x", built on the GPv3 API, with a FastMCP server and a socket add-on inside Blender. It creates Grease Pencil drawings, keyframes, materials and renders. It ships a `blender-2d-animation` agent skill with recipes (loop animation, cut-out character rig, explainer video with audio) to copy into `.claude/skills`. Its README notes that handler logic touching real GP data must be verified inside Blender (i.e. partly unverified) — [Glama](https://glama.ai/mcp/servers/mbwemsb1u9) (search snippet only; repo URL, licence and stars unknown). Closeness: about 3 (cut-out rig), potentially 4.
- **sandraschi/blender-mcp** has a `blender_grease_pencil` tool (create, draw_stroke, convert, set_material); one source says it has 12 GP 2D-animation operations — [Glama tool page](https://glama.ai/mcp/servers/sandraschi/blender-mcp/tools/blender_grease_pencil)
- **ahujasid/blender-mcp** (the original, now being renamed `mcp-for-blender`): a bridge from Claude to Blender's Python API. Reviewers say it suits scene setup and keyframe placement, not iterative timeline or curve polishing, and one successor author says the original lacked animation control — [GitHub](https://github.com/ahujasid/blender-mcp); [MindStudio review](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance); [dev.to](https://dev.to/glglgl/from-blender-mcp-to-3d-agent-the-evolution-of-ai-powered-blender-modeling-1m7d). No official Grease Pencil support was found.
- **After Effects**: kumoproductions/mcp-aftereffects (MIT, TypeScript, about 44 stars, needs no panel); Dakkshin/after-effects-mcp (bridge panel, Windows-first, with mac issues reported); TheLlamainator fork; AE Motion (MIT, 77 tools for comps, layers, keyframes, expressions, masks and rendering); MotionUI (commercial) — [kumoproductions](https://github.com/kumoproductions/mcp-aftereffects); [mcpservers.org listings](https://mcpservers.org/servers/dha-aa/ae-motion). Closeness 1–2: keyframed layers and tweening.
- **Krita**: maryfellowes krita-mcp. A Krita plugin runs an HTTP server on port 5678, and its tools cover brush, colour, fill and shapes. No timeline or frame tools are documented — [PyPI](https://pypi.org/project/iflow-mcp_maryfellowes-krita-mcp/). A paid "PaintBridge" Krita bridge also exists — [itch.io](https://thunda10.itch.io/paintbridge)
- **ComfyUI**: an official hosted MCP (cloud.comfy.org/mcp), the official local `comfy-mcp`, and community `comfyui-mcp` (artokun), which is also a Claude Code plugin. Animation is via video-model workflows (e.g. wan-animate pose-driven character animation), not cel-specific workflows — [Comfy docs](https://docs.comfy.org/development/mcp); [comfyui-mcp README](https://raw.githubusercontent.com/artokun/comfyui-mcp/main/README.md)
- **Pencil2D**: `studio-pencil2d-mcp` (rasty49) creates and edits Pencil2D projects over stdio, with a CLI. Its tool list was not visible — [Glama](https://glama.ai/mcp/servers/ij2e3mcmbs). **OpenToonz**: an `opentoonz-mcp` PyPI package exists (contents not checked) — [Socket](https://socket.dev/pypi/package/opentoonz-mcp)
- **Pixel/frame tools**: rkdfx/aseprite-mcp (MIT, 13 stars) offers `add_frame`, pixels and shapes, with static example prompts only — [GitHub](https://github.com/rkdfx/aseprite-mcp). A different Aseprite MCP (diivi) reportedly shows a swordsman drawn and animated by Claude with frame previews and onion-skin renders — [Glama](https://glama.ai/mcp/servers/diivi/aseprite-mcp) (search summary only). Piskel MCP adds and duplicates frames — [piskel-mcp-server](https://yafeiaa.github.io/piskel-mcp-server/); ASCII Motion MCP has frame-by-frame with onion skinning — [Glama](https://glama.ai/mcp/servers/CameronFoxly/ascii-motion-mcp)
- **Rig/vector tools**: Spine2D animation MCP — [mcp.so](https://mcp.so/servers/spine2d-animation-mcp); Lottie Creator "now speaks MCP" — [LottieFiles blog](https://lottiefiles.com/blog/working-with-lottie-animations/your-ai-can-now-control-lottie-creator-heres-what-that-actually-means); pinepaper mcp-server — [GitHub](https://github.com/pinepaper/mcp-server); luquitared/mcp-animator — [GitHub](https://github.com/luquitared/mcp-animator) (not opened)

### Inferences
- MCP bridges into Grease Pencil, Pencil2D, OpenToonz or Krita are the only route where Claude's output lands as editable per-frame drawings an animator can clean up. They are all young, low-star community projects, though, and need a GUI application running.
- After Effects, Lottie and Spine MCPs make cut-out and tweened animation, which by nature gives a motion-graphics look.

### Gaps
- No Live2D or Toon Boom MCP was found.
- Licence, star counts and dates for the Blender 2D MCP, studio-pencil2d-mcp and opentoonz-mcp are unverified (Glama and Socket were blocked).

## 3. Research on LLM-driven animation (2024–2026)

### Takeaway
LLM research splits into two lines. Code-generation papers (Keyframer, LogoMotion, MoVer, MG-Gen, VAnim) produce CSS, JS or SVG motion graphics. Sketch-animation papers (Live Sketch, FlipSketch, AniClipart, MoSketch, GroupSketch) use diffusion or video priors, sometimes with LLM planning. Neither line yet produces frame-by-frame character acting with a deliberate hand-drawn style.

### Cited Findings
- **Keyframer** (Apple; Tseng, Cheng, Nichols; arXiv 2402.06071, Feb 2024, v2 Aug 2025): a static SVG plus a prompt goes to GPT-4, which generates CSS animation. Users refine by prompting again or by editing properties. Tested with 13 users; open-sourced as apple/ml-keyframer — [Apple ML Research](https://machinelearning.apple.com/research/keyframer); [arXiv](https://arxiv.org/abs/2402.06071v1). Closeness 1.
- **LogoMotion** (arXiv 2405.07065): an LLM does visually grounded program synthesis and repair to animate layered logos. It was judged more content-aware than an industry tool, with similar quality — [arXiv](https://arxiv.org/html/2405.07065v2). Closeness 1.
- **MoVer** (Ma & Agrawala, Stanford; arXiv 2502.13372; SIGGRAPH 2025 / TOG): a first-order-logic DSL verifies spatio-temporal properties, and failure reports are fed back to the LLM. 58.8% of prompts were correct with no iteration and 93.6% within 50 correction rounds (the v1 preprint reported different figures) — [arXiv](https://arxiv.org/html/2502.13372v1). Closeness 1, but the verifier-feedback loop pattern carries over.
- **MG-Gen** (arXiv 2504.02361): single image to motion graphics via layer decomposition plus LLM code — [arXiv](https://arxiv.org/html/2504.02361v3)
- **VAnim** (ICML 2026; arXiv 2605.01517): claims to be the first LLM framework for open-domain text-to-SVG animation. Naive frame-by-frame SVG generation by LLMs hits "context explosion" and "structural drift" (identity flicker or collapse). VAnim instead predicts sparse, ID-anchored attribute updates on a persistent SVG DOM, trained on SVGAnim-134k with rendering-aware GRPO RL on Qwen3-VL-8B-Thinking (backbone per a third-party review). Reported sequence-length reduction is >9× or 9.8× (the versions disagree) — [arXiv](https://arxiv.org/html/2605.01517); [project page](https://yukinonooo.github.io/VAnimProject); [ICML](https://icml.cc/virtual/2026/poster/64100). Closeness 2.
- **Live Sketch / "Breathing Life Into Sketches"** (Gal et al., CVPR 2024): an SDS loss from a text-to-video model optimises per-frame stroke parameters of a single-subject vector sketch, and the output is vector animation — [CVPR paper](https://openaccess.thecvf.com/content/CVPR2024/papers/Gal_Breathing_Life_Into_Sketches_Using_Text-to-Video_Priors_CVPR_2024_paper.pdf). Not an LLM. Closeness 3 (drawn strokes move, but they deform rather than redraw).
- **FlipSketch** (Bandyopadhyay & Song, CVPR 2025): raster sketch animation from a single drawing plus text, using T2V priors. It generates frames directly, so it is the most "flipbook-like" result, but a later paper notes it has appearance changes and limited temporal consistency — [CVPR 2025](https://openaccess.thecvf.com/content/CVPR2025/html/Bandyopadhyay_FlipSketch_Flipping_Static_Drawings_to_Text-Guided_Sketch_Animations_CVPR_2025_paper.html); [GitHub](https://github.com/hmrishavbandy/FlipSketch); critique in [arXiv 2509.25857](https://www.arxiv.org/pdf/2509.25857). Closeness 4 for look, low for control.
- **AniClipart** (arXiv 2404.12347; IJCV): animates clipart along keypoint Bézier trajectories with T2V priors; not an LLM — [arXiv](https://arxiv.org/html/2404.12347v1)
- **MoSketch** (arXiv 2503.19351): LLM-based scene decomposition and motion planning for multi-object sketch animation — [arXiv](https://arxiv.org/html/2503.19351v1). **GroupSketch** (MM '25, arXiv 2508.15535) — [arXiv](https://arxiv.org/html/2508.15535v1). There is also a Dec 2026 multi-object vector sketch paper with occlusion and choreography planning — [arXiv 2612.05301](https://arxiv.org/pdf/2612.05301) (not read)
- **SketchAgent** (arXiv 2411.17673): an MLLM draws stroke by stroke from text. A 2026 follow-up trains an agent to sketch part by part — [arXiv 2411.17673](https://pdf.arxiv.org/abs/2411.17673); [arXiv 2603.19500](https://arxiv.org/pdf/2603.19500). CoSketcher (Eurographics 2025 poster) uses an LLM with an XML stroke language and shows an animated-character example — [EG diglib](https://diglib.eg.org/bitstreams/4a952615-42ad-46e3-9cd0-550ed49354d9/download)

### Inferences
- VAnim's finding (frame-by-frame SVG from an LLM causes drift and context blow-up) explains why practical Claude pipelines use parametric characters plus noise rather than a fresh drawing each frame.
- A hybrid looks promising: an LLM plans and writes the code or rig, a T2V-prior method (Live Sketch or FlipSketch style) supplies stroke motion, and a verifier loop (MoVer style, or contact-sheet review) checks it. I found no paper that combines all three.

### Gaps
- arXiv was blocked for full-text reads, so details come from abstracts and snippets.
- I found no 2024–2026 paper evaluating LLM-driven character acting with principles like on twos, smears or line weight.

## 4. Real examples of Claude making animation, and lessons reported

### Takeaway
The documented successes are code-rendered: p5.brush cartoons (ClaudeAnimationBase), Remotion, CSS/SVG and GSAP. The reported lessons are to storyboard first, use deterministic per-frame functions, review rendered frames visually, and use higher reasoning effort. The reported failures are slow brush rendering, MCP bridges that are flaky to set up, and limited timeline finesse in Blender.

### Cited Findings
- ClaudeAnimationBase lessons (storyboard, subagents, reasoning effort, contact-sheet review, GPU cost) — [GitHub](https://github.com/JohnHeibel/ClaudeAnimationBase); [ANIMATION_GUIDE](https://raw.githubusercontent.com/JohnHeibel/PDoomVideo/master/ANIMATION_GUIDE.md)
- Kingy AI tested Claude Opus 5.5 and Sonnet 5.5 on eight animation jobs (from a title card to a waving mascot) with one-line and detailed prompts — [Kingy AI](https://kingy.ai/blog/how-to-animate-with-claude/) (fetch blocked; results not read)
- A LinkedIn post titled "Claude Sonnet 5.5 can (finally) generate motion graphics" — [LinkedIn](https://ae.linkedin.com/in/asadnhasan) (snippet only)
- Codrops (May 2026) rebuilt Claude's mascot animations with SVG and GSAP. The original frames were hand-drawn by people, and the article is a reverse-engineering exercise, not Claude-generated — [Codrops](https://tympanus.net/codrops/2026/05/05/reverse-engineering-claude-ais-mascot-animations-with-svg-and-gsap/)
- Other how-to coverage: [WhyTryAI](https://www.whytryai.com/p/how-to-make-animated-videos-claude-code); [beginnersinai](https://beginnersinai.org/?p=33852)
- Blender MCP: suited to scene setup and keyframe placement, less to scrubbing and curve tweaking — [MindStudio](https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance). After Effects MCP (Dakkshin): one user on macOS had trouble getting it to accept commands — [mcpservers.org](https://mcpservers.org/servers/Dakkshin/after-effects-mcp)
- A non-Claude account of trying to animate with generative AI — [Medium "Drawn Together"](https://medium.com/@specialrobotdog/drawn-together-attempting-to-animate-with-generative-ai-28777504c816) (not read)

### Inferences
- The consistent pattern of success is code, then render, then the model looks at frames, then it fixes them. Claude's vision is what closes the loop.

### Gaps
- I could not read the Kingy AI results (blocked), so I have no per-task success or failure data.
- I found no first-party Anthropic blog post on Claude making animation.

## 5. Which approaches give a true hand-drawn feel and which give tweened motion graphics

### Takeaway
A true hand-drawn feel comes from (a) per-frame noise on strokes, i.e. line boil, as in ClaudeAnimationBase's jitter reseeded 12 times a second, (b) brush-textured, varying-width strokes (p5.brush, Grease Pencil pressure), and (c) actual per-frame drawings (FlipSketch, Grease Pencil or Pencil2D frames). CSS/SVG, Remotion, Lottie and After Effects pipelines default to smooth tweening.

### Cited Findings
- Boiling linework via `jit()` reseeded 12×/s, plus squash, stretch, anticipation and overshoot — [ANIMATION_GUIDE](https://raw.githubusercontent.com/JohnHeibel/PDoomVideo/master/ANIMATION_GUIDE.md); "boiling linework" and "solid medium of brush strokes" as style rules — [ClaudeAnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase)
- Keyframer, LogoMotion and MoVer outputs are CSS/JS motion graphics — sources in section 3
- Live Sketch outputs vector stroke deformation; FlipSketch generates raster frames directly (more hand-drawn, but less consistent) — sources in section 3

### Inferences
- Ranking by hand-drawn feel versus controllability (inference):
  1. p5.brush procedural (ClaudeAnimationBase): high feel, high control. Lacks true redraws and smears unless coded.
  2. Grease Pencil via MCP or skill: potentially the highest, since frames are real strokes an artist can edit, but the tooling is immature.
  3. FlipSketch or Live Sketch: authentic look, weak control, not Claude-driven.
  4. After Effects, Lottie, Spine, Remotion or CSS: tweened.
- Smears, on-twos holds and line-weight variation are not documented in any skill found. They would need explicit rules: quantise `t` to 12 fps for on twos, add motion-direction smear shapes, and use pressure-mapped stroke width.

### Gaps
- No source measured or compared the "hand-drawn feel" of these approaches.
