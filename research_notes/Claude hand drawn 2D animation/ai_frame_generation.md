# AI frame generation for hand-drawn-style 2D animation (open-source/free tools an agent can drive)

Scope: in-betweening, line-art colourisation, still drawing + motion guidance to an animated sequence, character consistency, and hosted/rented compute. Target machine: 4 CPU cores, 15 GB RAM, no GPU, Blender 5.3 Python. Research date: mid-December 2026. Research method: free WebSearch and WebFetch only (GitHub READMEs fetched directly; no fetch was blocked). Where a source is a third-party aggregator, it says so. "Inference" means my reasoning, not a sourced fact.

## Q1. Anime/cartoon interpolation and in-betweening (ToonCrafter, AnimeInterp, EISAI, 2023–2026 work): CPU? How many frames? Quality?

### Takeaway
Generative in-betweening that gives real "drawn" in-betweens (ToonCrafter 2024, AniDoc 2025, ToonComposer 2025/ICLR 2026) needs a large GPU (about 10–57 GB VRAM) and is not practical on the 4-core no-GPU machine. The only class that is realistic on CPU is the older flow-based interpolators (RIFE, AnimeInterp 2021), which make smooth "tween" frames but blur or ghost large drawn motions, so they suit 2x–4x timing smoothing, not real key-to-key in-betweening.

### Cited Findings
**ToonCrafter (CUHK + Tencent AI Lab, SIGGRAPH Asia 2024; older work now)**
- Interpolates between two cartoon key images using a video-diffusion prior (DynamiCrafter-based); output is up to 16 frames at 512x320 — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter)
- VRAM: model table lists about 24 GB and about 24 s per clip on an A100 at 50 DDIM steps; users report 24–27 GB; community work reduced this to about 10 GB; a community fp16 pruned checkpoint is about 12 GB on disk — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter)
- Supports sketch-guided interpolation (an extra sketch between start and end frames) and shows reference-based sketch colourisation, but gives no run instructions for those features; a community fork "ToonCrafter_with_SketchGuidance" exists — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter)
- Code licence Apache-2.0; weights licence not stated in README; README says "an open-source research exploration, instead of commercial products" — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter)
- How to call: `sh scripts/run.sh` (CLI) or `python gradio_app.py`; ComfyUI wrappers ComfyUI-DynamiCrafterWrapper and ComfyUI-ToonCrafter; Colab, Hugging Face Space and Replicate demos linked — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter)
- CPU support not mentioned — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter)

**ToonComposer (TencentARC, repo Aug 2025, ICLR 2026)**
- "Post-keyframing": one model does in-betweening and colourisation from one or more colour keyframes plus sketch keyframes at chosen frame indices; optional brush masks mark regions allowed to move freely — [ToonComposer README](https://github.com/TencentARC/ToonComposer)
- Built on Wan2.1 I2V 14B 480P plus TencentARC/ToonComposer weights; 480p (default) or 608p; frame count set in UI — [ToonComposer README](https://github.com/TencentARC/ToonComposer)
- VRAM: about 57 GB for a 61-frame 480p clip; smaller GPUs are pointed to the Hugging Face Space demo — [ToonComposer README](https://github.com/TencentARC/ToonComposer)
- How to call: `python app.py` (Gradio, port 7860) with `--resolution`, `--device`, model-dir flags — [ToonComposer README](https://github.com/TencentARC/ToonComposer)
- Licence: repository has a LICENSE file, type not named in fetched page; an index lists it as "other" — [ToonComposer README](https://github.com/TencentARC/ToonComposer); [awesome.ecosyste.ms listing](https://awesome.ecosyste.ms/projects/github.com%2FTencentARC%2FToonComposer)

**AniDoc (CVPR 2025)** — mainly colourisation (see Q2) but its sparse-sketch training also supports interpolation between keys — [AniDoc arXiv](https://arxiv.org/html/2412.14173v1)

**Line-only in-betweening (drawn line art, not colour)**
- AnimeInbet, "Deep Geometrized Cartoon Line Inbetweening" (ICCV 2023): code and data at github.com/lisiyao21/AnimeInbet — [AnimeInbet README](https://github.com/lisiyao21/AnimeInbet/blob/main/README.md); [ICCV paper](https://openaccess.thecvf.com/content/ICCV2023/papers/Siyao_Deep_Geometrized_Cartoon_Line_Inbetweening_ICCV_2023_paper.pdf)
- Thin-plate-spline line in-betweening (AAAI 2025), code at github.com/Tian-one/tps-inbetween (per awesome-2d-animation list, not verified directly) — [search summary of awesome-2d-animation list](https://awesome.ecosyste.ms/projects/github.com%2Fmarkmohr%2Fawesome-2d-animation)
- AniDepth (2025 SIGGRAPH talk, video-diffusion in-betweening): no code repository found — [SIGGRAPH history](https://history.siggraph.org/?p=227380)

**Flow-based interpolation (older, CPU-plausible)**
- AnimeInterp, "Deep Animation Video Interpolation in the Wild" (CVPR 2021): MIT licence; README lists PyTorch 0.4–1.1, so it is dated and needs porting — [AnimeInterp repo](https://www.GitHub.com/lisiyao21/AnimeInterp); [CVPR paper](https://openaccess.thecvf.com/content/CVPR2021/papers/Siyao_Deep_Animation_Video_Interpolation_in_the_Wild_CVPR_2021_paper.pdf)
- EISAI ("Improving the Perceptual Quality of 2D Animation Interpolation", 2022) builds on AnimeInterp — [arXiv 2111.12792](https://arxiv.org/pdf/2111.12792.pdf). Licence and repository not verified in this research.
- RIFE (ECCV 2022): MIT licence; "30+FPS for 2X 720p interpolation on a 2080Ti"; anime-tuned models v4.7–v4.10 (Nov 2023) via Practical-RIFE; multi-frame via `python3 inference_video.py --exp=2 --video=video.mp4` (exp=1 → 2x, exp=2 → 4x); CPU not discussed in README — [RIFE README](https://github.com/hzwer/ECCV2022-RIFE)

### Inferences
- RIFE/AnimeInterp are small CNN flow models; PyTorch runs them on CPU without code changes in principle, so on 4 cores a 512–720p frame plausibly takes on the order of seconds (inference, not benchmarked). Good for 2x/4x smoothing of a keyed sequence; poor for large-pose key-to-key in-betweening (known limitation of flow methods on hand-drawn art — inference from the reason ToonCrafter/AnimeInbet were created).
- ToonCrafter on CPU: a ~1.4B-parameter-class video diffusion UNet at 50 steps would likely take tens of minutes to hours per 16-frame clip on 4 cores, and 15 GB RAM is tight (inference). Not recommended.
- For "how many frames between two keys": ToonCrafter gives a fixed 16-frame clip including both keys (so ~14 in-betweens); ToonComposer's count is configurable (e.g. 61 frames); RIFE gives 2^exp−1 in-betweens per gap.

### Gaps
- No published CPU timing for any of these models was found.
- EISAI repo licence and exact output quality metrics not retrieved.
- ToonComposer licence type and Wan2.1 base terms in combination not verified.

## Q2. Line-art colourisation for animation (LVCD, AnimeColor, others) and sketch-to-animation

### Takeaway
Several open releases colour a line-art sequence from one colour reference: LVCD (SIGGRAPH Asia 2024, SVD-based), AniDoc (CVPR 2025, SVD-based, ~14 GB VRAM, Apache-2.0 code), AnimeColor (2025, CogVideoX-like DiT, Apache-2.0 code) and ToonComposer (Wan 14B, ~57 GB). All need a GPU; none is practical on the target CPU machine. Newer 2026 papers (Uni-Animator, InstanceAnimator) have no confirmed code.

### Cited Findings
- **LVCD**: reference-based line-art video colourisation; input line-art video + a colour reference frame; sketch-guided ControlNet on Stable Video Diffusion; sequential sampling extends beyond fixed length; inference through `inference/sample.ipynb`; weights `svd.safetensors` (Stability) + `lvcd.ckpt` (HF luckyhzt/lvcd_pretrained_models); no LICENSE file visible and VRAM not stated — [LVCD repo](https://github.com/luckyhzt/LVCD); [LVCD arXiv](https://arxiv.org/html/2409.12960v1)
- **AniDoc**: colours a sketch sequence from a character design image, robust to pose/scale differences; default 14 frames, author reports up to 72 frames by editing hard-coded values; ~14 GB VRAM inference; base SVD img2vid-xt + own UNet/ControlNet + CoTracker2; code Apache-2.0 (weights licence not stated); run by editing and running `scripts_infer/anidoc_inference.sh`; a Hugging Face Gradio demo exists (14-frame input) — [AniDoc repo](https://github.com/yihao-meng/AniDoc)
- **AnimeColor**: reference-based animation colourisation with diffusion transformers; code and checkpoints released (HF rainbowow/AnimeColor); Apache-2.0 per repo sidebar; repo contains a `cogvideox` folder (base model likely CogVideoX, not confirmed); run `python test_msketch.py` after editing parameters; includes `extract_sketch_from_vid.py` — [AnimeColor repo](https://github.com/IamCreateAI/AnimeColor); [AnimeColor arXiv](https://arxiv.org/html/2507.20158v1)
- **ToonComposer** colourises sketch keyframes from colour keyframes (see Q1) — [ToonComposer README](https://github.com/TencentARC/ToonComposer)
- **2026 research without confirmed code**: Uni-Animator (arXiv 2602.23191, DiT for image and video sketch colourisation); InstanceAnimator (arXiv 2603.25357, multi-instance sketch video colourisation, CC BY-NC-SA paper licence) — [Uni-Animator](https://arxiv.org/html/2602.23191v2); [InstanceAnimator](https://arxiv.org/html/2603.25357v1)
- Important licence caveat for SVD-based tools (LVCD, AniDoc): they need Stability's SVD weights, which carry Stability's own licence, separate from the Apache code (inference: the SVD licence terms were not fetched in this research — check the stabilityai model card).

### Inferences
- On the CPU-only machine, a practical colouring path is non-AI or classical: flat fill per region in Python (e.g. flood fill/region matching between frames), or Blender Grease Pencil fills. AI colourisation should be run on rented/free GPU (Q5). (Inference.)
- AniDoc is the most "agent-friendly" of these (shell script, 14 GB fits a 16–24 GB rented GPU, Apache code). (Inference from cited specs.)

### Gaps
- VRAM for LVCD and AnimeColor not found.
- Weights licences for AniDoc, LVCD, AnimeColor not stated on fetched pages.

## Q3. Open-weight image-to-video models usable for an anime look (Wan 2.x, HunyuanVideo, CogVideoX, AnimateDiff + ControlNet); any without a GPU?

### Takeaway
Wan 2.1/2.2 (Apache-2.0 code and weights) is the strongest permissively licensed family; the smallest useful sizes are Wan2.1 1.3B (~8 GB VRAM, text-to-video) and Wan2.2 TI2V-5B (~24 GB with offload). AnimateDiff (Apache-2.0, ~13 GB VRAM) with SparseCtrl scribble remains the classic SD1.5 route for line-art-guided motion. HunyuanVideo's licence excludes the EU, UK and South Korea. No source shows any of these running acceptably on CPU only; stable-diffusion.cpp can run Wan with CPU offload but sourced timings still use a CUDA GPU.

### Cited Findings
- **Wan 2.2**: code and models Apache-2.0; sizes T2V/I2V-A14B (MoE ~27B total / 14B active), S2V-14B, Animate-14B, TI2V-5B; TI2V-5B needs ≥24 GB (e.g. RTX 4090) with offload and makes 5 s of 720p in under 9 minutes on one consumer GPU; I2V-A14B single-GPU command needs ≥80 GB; flags `--offload_model True --convert_model_dtype --t5_cpu`; in ComfyUI and Diffusers since 28 Jul 2025; Wan2.2-Animate-14B in Diffusers since 13 Nov 2025 — [Wan2.2 README](https://github.com/Wan-Video/Wan2.2)
- Reference GPU timing: default Wan2.2 took 250.7 s for one 81-frame 720p video on 8x H100 — [DEV Community article](https://dev.to/muhammad_aliafridi_35ece/boosting-wan22-i2v-inference-on-8-h100s-25-faster-with-sequence-parallelism-magcache-4pfn)
- **Wan 2.1**: T2V-1.3B needs 8.19 GB VRAM and makes 5 s of 480p in about 4 min on an RTX 4090; first-last-frame (FLF2V) model is 14B at 720p only — [Wan2.1-T2V-1.3B card](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B); [Wan2.1-FLF2V-14B card](https://huggingface.co/Wan-AI/Wan2.1-FLF2V-14B-720P). A VACE-1.3B variant exists for controlled generation — [Wan2.1-VACE-1.3B](https://huggingface.co/wan-ai/wan2.1-vace-1.3b)
- **stable-diffusion.cpp** (pure C/C++): supports Wan 2.1, Wan 2.2 and LTX-2.3 (T2V, I2V, VACE, TI2V, FLF2V) with `--offload-to-cpu`; one user log ran text encoder and VAE on CPU with the DiT on CUDA, 33 frames at 512x768 in ~121 s; no Wan pure-CPU benchmark found — [sd.cpp README](https://github.com/leejet/stable-diffusion.cpp/blob/master/README.md); [sd.cpp issue #872](https://github.com/leejet/stable-diffusion.cpp/issues/872)
- Wan2GP is a community low-VRAM front end for Wan — [Wan2GP](https://github.com/hacksider/Wan2GP) (details not fetched)
- **HunyuanVideo**: Tencent Hunyuan Community Licence; original HunyuanVideo licence does not apply in the EU; later releases (incl. HunyuanVideo 1.5) exclude EU, UK and South Korea, including use of outputs there; commercial use allowed in-territory with a >100M MAU cap (aggregator) — [HunyuanVideo Notice](https://huggingface.co/tencent/HunyuanVideo/blob/main/Notice); [ComfyUI forum](https://forum.comfy.org/t/hunyuan-license/974); [creativeainews aggregator](https://www.creativeainews.com/articles/best-open-source-ai-video-models-2026/)
- **AnimateDiff**: Apache-2.0 repo; inference usually ~13 GB VRAM; SparseCtrl adds sparse RGB or scribble (sketch) keyframe conditioning — scribble is the nearest to line art; supported in ComfyUI-AnimateDiff and Diffusers — [AnimateDiff README](https://github.com/guoyww/AnimateDiff/blob/main/README.md); [SparseCtrl scribble](https://huggingface.co/guoyww/animatediff-sparsectrl-scribble); [Diffusers AnimateDiff docs](https://huggingface.co/docs/diffusers/api/pipelines/animatediff); [ComfyUI-AnimateDiff](https://github.com/Kosinkadink/ComfyUI-AnimateDiff/)
- **CPU still-image generation is feasible**: FastSD CPU (OpenVINO, LCM/SDXS) reports 0.82 s per 512x512 image (SDXS) and ~12–19 s per 768x768 image (2-step LCM) on a Core i7-12700 (12 cores) — [FastSD CPU README](https://github.com/rupeshs/fastsdcpu/blob/main/Readme.md)

### Inferences
- Target machine (4 cores, 15 GB RAM): still-image SD1.5-class generation with LCM/OpenVINO is feasible at roughly several seconds to a minute per 512px image (scaled from 12-core figures; inference). This allows a "per-frame img2img over a Blender/Grease Pencil render with line-art ControlNet" pipeline, slowly, though frame-to-frame flicker is likely without a video model (inference).
- Video diffusion (Wan 1.3B, AnimateDiff, CogVideoX) on 4 CPU cores: likely hours per short clip, and Wan's UMT5-XXL text encoder alone is large relative to 15 GB RAM (inference; no benchmark found). Treat as infeasible for iterative work.
- Best licence fit for commercial use: Wan 2.1/2.2 (Apache-2.0 code and weights). CogVideoX licence was not verified here.

### Gaps
- CogVideoX-5B licence not retrieved (search returned nothing on it).
- No CPU-only video diffusion timings found anywhere.
- Wan 2.5+/later 2026 open releases not checked.

## Q4. Character consistency techniques (design-sheet LoRA, reference-only, IP-Adapter) and costs

### Takeaway
Two cheap routes: (1) reference-conditioned models that take a character sheet at inference (AniDoc's reference image, ToonComposer colour keyframes, AnimeColor reference, IP-Adapter for SD/SDXL) — no training; (2) a character LoRA trained from a design sheet — better identity, needs a GPU and some training time. IP-Adapter base weights are Apache-tagged, but FaceID and Flux variants are non-commercial.

### Cited Findings
- AniDoc takes a character design image as `--ref_image` and keeps it consistent across a sketch sequence even with pose/scale changes — [AniDoc repo](https://github.com/yihao-meng/AniDoc)
- ToonComposer and AnimeColor propagate colour/identity from reference keyframes — [ToonComposer README](https://github.com/TencentARC/ToonComposer); [AnimeColor repo](https://github.com/IamCreateAI/AnimeColor)
- h94/IP-Adapter model card tagged apache-2.0 (incl. ip-adapter_sdxl.bin); IP-Adapter-FaceID checkpoints are research-only due to InsightFace dependency; XLabs Flux IP-Adapter weights fall under the FLUX.1 [dev] Non-Commercial Licence despite an Apache tag — [h94/IP-Adapter](https://huggingface.co/h94/IP-Adapter/tree/018e402774aeeddd60609b4ecdb7e298259dc729); [FaceID discussion](https://huggingface.co/h94/IP-Adapter-FaceID/discussions/77); [XLabs README](https://huggingface.co/XLabs-AI/flux-ip-adapter-v2/blob/main/README.md)

### Inferences
- LoRA training on the CPU-only machine is not practical; on a rented 24 GB GPU an SD1.5/SDXL character LoRA from ~15–30 images typically takes well under an hour, i.e. under ~$1 at the rental rates in Q5 (inference from common practice; no sourced timing found).
- IP-Adapter inference adds modest overhead to SD generation and could in principle run on CPU with the slow SD pipeline (inference).
- For an agent, the cheapest consistency lever is non-AI: build the character as a rig (Blender Grease Pencil or cut-out) and only use AI for in-betweens/colour (inference).

### Gaps
- No sourced LoRA training times/VRAM (kohya_ss) were found in this pass.
- No sourced cost for Wan/video LoRA training.

## Q5. Hosted options: free tiers vs paid GPU rental

### Takeaway
Free GPU exists but is limited: Kaggle (~30 GPU-hours/week, T4/P100-class), Google Colab free (T4 when available, no quota guarantee), Hugging Face ZeroGPU Spaces (a few minutes/day free). PAID: RunPod/Vast.ai RTX 4090 about $0.34–0.69/hr; A100 80 GB about $0.50–1.50/hr. 16 GB free GPUs fit AniDoc-class (~14 GB) jobs; ToonCrafter (~24 GB, ~10 GB optimised) borderline; ToonComposer (~57 GB) needs a paid A100/H100 80 GB or its HF Space.

### Cited Findings
- Kaggle: about 30 free GPU hours/week, 12-hour session cap, reset day disputed; Colab free: T4 reported, no published quota, 12-hour max sessions; HF ZeroGPU: figures conflict (free ~5 min/day vs PRO $9/month 25–40 min/day), aimed at demos/inference — [Modal free GPU tiers](https://modal.com/resources/best-free-cloud-gpu-tiers); [gpuperhour 2026](https://gpuperhour.com/blog/free-cloud-gpus-and-credits); [HF ZeroGPU help (mirror)](https://huggingface.co/datasets/TestOrganizationPleaseIgnore/help/blob/main/gpu_help.md) (secondary sources; verify on platform pages)
- PAID: RunPod RTX 4090 ~$0.34/hr community, ~$0.69/hr secure; Vast.ai 4090 ~$0.34–0.50/hr (floor ~$0.13); A100 80GB RunPod ~$1.19–1.39/hr, Vast.ai ~$0.50–0.80/hr, often $1.50+ at busy times — [Spheron comparison](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-runpod-vs-vastai-2026/); [RunPod pricing](https://www.runpod.io/pricing); [Vast.ai pricing guide](https://vast.ai/article/how-much-does-it-cost-to-rent-a-gpu-in-the-cloud-live-pricing-guide) (aggregator figures dated May–Nov 2026)
- Hosted demos: ToonCrafter HF Space/Replicate/Colab; ToonComposer HF Space; AniDoc HF Gradio demo — [ToonCrafter README](https://github.com/Doubiiu/ToonCrafter); [ToonComposer README](https://github.com/TencentARC/ToonComposer); [AniDoc repo](https://github.com/yihao-meng/AniDoc)

### Inferences
- An agent can drive Kaggle via the `kaggle` CLI (kernels push/output) and RunPod/Vast via their CLIs/APIs, running the repos' shell/Python entry points headlessly; HF Spaces can be called with `gradio_client` in Python (inference; tool behaviour not verified here). Using Spaces this way consumes the caller's ZeroGPU quota and depends on the Space staying up.
- Rough cost estimate: a ToonComposer 61-frame clip on an 80 GB GPU at ~$1.2–2/hr is likely cents per clip once loaded (inference; generation time not sourced).

### Gaps
- No official 2026 HF ZeroGPU quota page retrieved; Colab and Kaggle quotas are from secondary sources.
- Lambda/other providers and H100 prices not collected.

## Summary table (for the report writer; every row is drawn from cited findings above, "?" = not found)

| Tool | Task | Base | VRAM | CPU-only on target? | Code / weights licence | Agent entry point |
|---|---|---|---|---|---|---|
| RIFE / Practical-RIFE | 2x/4x interpolation | own CNN | small | Plausible (inference) | MIT / MIT | `inference_video.py --exp N` |
| AnimeInterp (2021) | anime interpolation | own CNN | small | Plausible but old PyTorch (inference) | MIT | Python script |
| AnimeInbet (2023) | line in-betweening | own | ? | ? | ? | Python |
| ToonCrafter (2024) | key-to-key, sketch-guided, 16 frames 512x320 | DynamiCrafter | ~24 GB (~10 GB optimised) | No (inference) | Apache-2.0 / not stated, research | `scripts/run.sh`, Gradio, ComfyUI |
| ToonComposer (2025/26) | in-between + colour from sketch keys | Wan2.1 I2V 14B | ~57 GB | No | LICENSE "other" / Wan Apache | `python app.py` (Gradio) |
| LVCD (2024) | line-art video colour | SVD | ? | No | none visible / ? | notebook |
| AniDoc (2025) | sketch sequence colour + ref, 14–72 frames | SVD | ~14 GB | No | Apache-2.0 / ? + SVD terms | shell script |
| AnimeColor (2025) | ref colour of sketch video | CogVideoX-like DiT | ? | No | Apache-2.0 / ? | `test_msketch.py` |
| Wan2.1 1.3B / Wan2.2 TI2V-5B | T2V / I2V | Wan | 8 GB / 24 GB | No (inference) | Apache-2.0 / Apache-2.0 | CLI, Diffusers, ComfyUI, sd.cpp |
| AnimateDiff + SparseCtrl | SD1.5 motion with sketch keys | SD1.5 | ~13 GB | No (inference) | Apache-2.0 / per checkpoint | Diffusers, ComfyUI |
| HunyuanVideo | T2V/I2V | own | ? | No | Tencent community, excludes EU/UK/KR | CLI, ComfyUI |
| FastSD CPU | still images (per-frame img2img) | SD1.5/SDXS LCM | none | Yes, slow (0.8–19 s/img on 12-core) | ? | CLI/Python |
