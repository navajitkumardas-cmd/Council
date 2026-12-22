# Free base characters for anime-style leads: sources, tools, licences (checked 22 December 2026)

How to read this: nothing was downloaded, installed or run. Pages were read directly, or through Firecrawl / search where this session's network could not reach them. "Not tested" means a page supports it but nobody has proved it on our machine. Quality statements are judgement, not measurement. This is not legal advice.

**Short answer.** Build both leads on VRoid / VRM.
- Cloud session alone: start from the CC0 VRoid samples on OpenGameArt (`base_male`, `base_female`, `hairsample_male`, `hairsample_female`).
- Better route, if the user will spend time on a Windows/Mac/iPad: shape each lead in VRoid Studio, export two VRMs, hand them to us.
- Motion: Quaternius (CC0) first, Mixamo (user's login) second. No cleared free hug clip was found: animate it by hand.

## Comparison: which base should the two leads use?

### Takeaway
VRoid is the only free source checked that combines an anime face, anime hair, a humanoid rig and Blender 5.3 tooling. MPFB2 is the best fully scriptable fallback, but gives a realistic human, not an anime one.

### Cited Findings

| Source | Anime face / hair | Rig, face shapes | GUI / GPU / account | Format | Licence for a public, paid film |
|---|---|---|---|---|---|
| VRoid Studio (user makes it) | Yes / yes | Humanoid VRM rig | GUI app; Windows, macOS, iPad only | .vroid, .vrm | Yes, stated in guidelines |
| VRoid CC0 samples (OpenGameArt) | Yes / yes, older alpha era | Humanoid VRM 0.x | None seen for download | .vrm in .zip | CC0 |
| VRoidPreset / AvatarSample A-Z | Yes / yes | Same | VRoid Hub or the app; Hub terms must be accepted | .vroid, .vrm | Yes, no credit; NOT CC0 |
| Open Source Avatars / 100Avatars | Mixed; look not checked | VRM | None seen | .vrm + JSON index | Mostly CC0; VIPE Heroes is CC-BY |
| MPFB2 | Realistic / supplied hair is hand-made | Choice of rigs incl. Rigify | Blender add-on, scriptable, no account | Blender mesh | Yes; assets CC0 or CC-BY |
| Blender Human Base Meshes | No / none | None listed | None | .blend | CC0 |
| Blender Studio Rain, Snow, Ellie | Western cartoon | Full film rigs | None seen | .blend | Yes with CC-BY credit |
| Ready Player Me | n/a | n/a | n/a | n/a | Closed 31 Jan 2026 |

Sources for the table are cited in the sections below.

### Inferences
- Rank: (1) user-made VRoid, (2) CC0 VRoid samples, (3) CC0 body + our own face/hair, (4) MPFB2 body + our own face/hair. Options 3 and 4 return us to the hard part, which is the face.
- VRoid's default look is modern avatar anime. A 90s look still needs work: smaller, sharper eyes; redrawn eye/brow textures; fewer, bigger hair clumps; two-tone shading; ink lines.

### Gaps
- No model was opened or rendered. Render a front, three-quarter and side head test of each candidate before committing.

## VRoid Studio and VRM models

### Takeaway
Free, commercial video use is explicitly allowed. The app does not run on Linux, but several official samples are CC0 and can be fetched without it.

### Cited Findings
**App**
- Version 2.18.0 is offered for Windows and macOS, plus iPad and Steam. Minimum Windows PC: Windows 8.1+, Core i5 6th gen, 8 GB RAM, Intel Iris 540 graphics, 10 GB disk. No Linux build is listed. — [VRoid Studio](https://vroid.com/en/studio)
- "Facial features, hairstyles, outfits, and every other preset item is customizable in shape, color, design"; hair is drawn stroke by stroke; outfits can be layered; textures can be painted; models export as VRM. — [VRoid Studio](https://vroid.com/en/studio)
- pixiv said in April 2026 that it plans advert banners and a reference-image panel. The app remains supported. — [VRoid news](https://vroid.com/en/news/1PDI63YsK9iLAvYaNQaCma)

**Licence of models made in the app**
- "Any individual or corporation may sell or use for commercial purposes any mesh, texture, or preset item provided by VRoid Studio ... provided that no special clauses are indicated in the license." — [Guidelines](https://vroid.com/en/studio/guidelines)
- "You can use images and videos of models created with VRoid Studio and generate profit from videos, books, printed materials..." — [Guidelines](https://vroid.com/en/studio/guidelines)
- "You can edit and use the model data exported from VRoid Studio using software other than VRoid Studio." — [Guidelines](https://vroid.com/en/studio/guidelines)
- "All content provided by pixiv, including the base models when creating a new avatar, is not CC0." Some preset items carry special clauses that must be followed. Building a character-creation app from the parts needs a separate licence. The video must not look endorsed by pixiv. — [Guidelines](https://vroid.com/en/studio/guidelines)

**VRoidPreset_A-Z (AvatarSample_A, B, C...)**
- "The license to these sample models is not CC0." But: "can be used by anyone in any kind of activity, be it for-profit or not" and "There is no need to credit the original creator." Taking pictures and videos and editing are listed as allowed. — [VRoid FAQ](https://vroid.pixiv.help/hc/en-us/articles/4402394424089)
- Prohibited: re-releasing as CC0; redistributing the files for a fee; implying pixiv endorsement; "Any other actions that pixiv inc. deems inappropriate." Terms may change. — [VRoid FAQ](https://vroid.pixiv.help/hc/en-us/articles/4402394424089)
- A, B and C are on VRoid Hub. Downloading VRMs there requires agreeing to the Hub terms. — [VRoid FAQ](https://vroid.pixiv.help/hc/en-us/articles/4402394424089)

**CC0 VRoid samples**
- pixiv lists as CC0: base models, HairSample_Male, HairSample_Female, and beta AvatarSample 1-4. "Copyright is waived, and there is no particular limit when using them." — [VRoid FAQ](https://vroid.pixiv.help/hc/en-us/articles/4402614652569-Do-VRoid-Studio-s-sample-models-come-with-conditions-of-use)
- OpenGameArt mirrors 11 zips (11-17 MB each) as CC0: base_male, base_female, hairsample_male/female, avatarsample_d, d_darkness, e, f, g, sakurada_fumiriya, sendagaya_shino. Files are VRM 0.x. The uploader warns that Sakurada Fumiriya may need fixing if read as plain glTF. — [OpenGameArt](https://opengameart.org/content/vroid-studio-cc0-models)
- Name trap: the OpenGameArt AvatarSamples D-G "are unrelated to the samples with the same names in the current version." — [OpenGameArt](https://opengameart.org/content/vroid-studio-cc0-models)

**Other CC0 VRMs**
- Open Source Avatars: 100Avatars R1-R3 (300 avatars), Grifters Squaddies, ToxSam, Halloween Rising (60), Xmas Chibis (80), NeonGlitch86 are CC0; VIPE Heroes Genesis is CC-BY. — [projects.json](https://raw.githubusercontent.com/ToxSam/open-source-avatars/main/data/projects.json)
- The registry says to check each collection's licence. — [GitHub](https://github.com/ToxSam/open-source-avatars)

### Inferences
- Cleanest choice for the cloud session: `base_male`, `base_female` and the two hair samples. They are CC0 on both pixiv's page and the mirror. For the other mirrored files (D-G, Sakurada, Sendagaya), pixiv's text list uses different names (beta 1-4), so match them to pixiv's page before relying on them.
- The two "base" models give a neutral face, so the leads would not look like a stock avatar.
- Keep a note of every preset item the user picks and whether it shows a special clause.

### Gaps
- VRoid Hub models by other users: conditions are set per model by the uploader and were not reviewed. Avoid unless each page is read.
- Whether AvatarSample A-C download on Hub needs login was not tested.
- Whether a leather or rider jacket preset exists is not confirmed. A user guide lists slacks-type pants and long boots ([note.com](https://note.com/yumiya_akito/n/n74632cf86714?hl=en)), and leather outfits are sold by third parties ([BOOTH tag](https://booth.pm/en/browse/VRoid?tags%5B%5D=leather+outfit)), each with its own terms.

## VRM Add-on for Blender

### Takeaway
It supports Blender 5.3, imports by Python command, and covers MToon toon shading. This removes the main technical worry; a headless run is still untested.

### Cited Findings
- Version 4.10.6, 18 December 2026, fixes a VRM 0.x import crash. Version 4.10.5 (11 November 2026) added "support blender 5.3". — [Releases](https://github.com/saturday06/VRM-Addon-for-Blender/releases)
- Manifest: minimum Blender 4.2.0, `blender_version_max = "5.4.0"`, licence MIT and GPL-3.0-or-later. — [Manifest](https://raw.githubusercontent.com/saturday06/VRM-Addon-for-Blender/main/src/io_scene_vrm/blender_manifest.toml)
- Script import: `bpy.ops.import_scene.vrm(filepath="...")`. MToon settings include shade colour, toon sharpness, rim light and outline width. One official sample enables the add-on when Blender runs as a Python module (`bpy.app.module`). — [Scripting API](https://vrm-addon-for-blender.info/en-us/scripting-api/)
- Features include VRM Animation. — [README](https://raw.githubusercontent.com/saturday06/VRM-Addon-for-Blender/main/README.md)

### Inferences
- The `bpy.app.module` sample strongly suggests use without a window is intended.
- Use 4.10.6, not 4.10.5: our CC0 candidates are VRM 0.x and 4.10.6 fixes a VRM 0.x crash.
- We already have our own toon and ink look, so MToon is optional. Keep the textures, replace the shader.

### Gaps
- Spring bones (hair/cloth sway) and face shapes on import were not confirmed from the pages read. Both are part of the VRM format and expected to work. Check in the first test: list shape keys, finger bones and spring-bone settings.

## MPFB2 / MakeHuman

### Takeaway
Current, scriptable and licence-clean, but it makes realistic people. No anime target or anime face pack was found.

### Cited Findings
- Version 2.0.18, 10 October 2026. "No subscription, no account"; "The addon is GPL and the asset packs are CC0 or CC-BY, so what you make is yours, commercial work included." — [Blender Extensions](https://extensions.blender.org/add-ons/mpfb/)
- Provides body and face sliders, clothes, hair, poses, expressions, and rigs including Rigify. Skins, hair and clothes are separate packs; start with "MakeHuman system assets". — [Blender Extensions](https://extensions.blender.org/add-ons/mpfb/)
- The author: "Being scriptable has always been a goal for MPFB", with a script_samples folder. — [Blender Extensions reviews](https://extensions.blender.org/add-ons/mpfb/)
- Needs Blender 4.2 or later. — [GitHub](https://github.com/makehumancommunity/mpfb2)
- Core assets: "released under CC0 1.0 Universal". Exports and renders are "your data, which is yours to handle as you see fit." — [LICENSE.md](https://raw.githubusercontent.com/makehumancommunity/mpfb2/master/LICENSE.md)

### Inferences
- Useful for background people, or as a source of clothing shapes. A pack marked CC-BY needs a credit.

### Gaps
- Explicit Blender 5.3 support, headless running and anime/toon targets were not confirmed.

## Blender Studio meshes and characters

### Takeaway
The CC0 meshes are bodies to sculpt on, not finished characters. The film characters are well rigged, but recognisable and not anime.

### Cited Findings
- Human Base Meshes v1.4.1, 49 MB, CC0, needs Blender 4.2 LTS or newer. — [Blender demo files](https://www.blender.org/download/demo-files/)
- Contents are "Base meshes to sculpt humanoid figures"; the list includes stylized female, male and head. — [Blender developer docs](https://developer.blender.org/docs/features/asset_system/asset_bundles/human_base_meshes/)
- Ellie: CC-BY; "currently requires Blender 3.3-3.6, and may break on lower or higher versions". — [Ellie](https://studio.blender.org/characters/ellie/v1/)
- Rain: CC-BY, credit "Rain Rig © Blender Foundation | cloud.blender.org" (v2 lists Blender 3.0). — [Rain v2](https://studio.blender.org/characters/rain/v2/)
- Snow: CC-BY, credit "Snow Rig © Blender Foundation | studio.blender.org"; newest entry found lists Blender 4.1, May 2025. — [Snow](https://studio.blender.org/characters/snow/)

### Inferences
- What the base meshes lack for anime: eye sockets and flat iris planes, brows and lashes, small nose and mouth shapes, hair, clothes, a rig, and face shapes. Artists normally build all of these on top. That missing list is most of the work and explains our weak result.
- Our CC0 bodies stay useful for body proportions, or as a surface to model the jacket from.

### Gaps
- The "Pro" character and other open-film characters were not checked. The Rain and Snow wording comes from search extracts, not a full page read.

## Other character sources

### Takeaway
None beats VRoid for this job. Ready Player Me is gone.

### Cited Findings
- Ready Player Me's creator and APIs went offline on 31 January 2026 after Netflix bought the company. — [Avatar SDK blog, a competitor](https://avatarsdk.com/blog/2026/01/15/switch-from-ready-player-me-to-avatar-sdk-fast-familiar-production-ready/); shutdown plan also in [Variety](https://variety.com/2025/digital/news/netflix-acquires-ready-player-me-games-avatar-creation-1236612915/)
- Quaternius describes its models as "free Low Poly 3D Models, using the CC0 License". — [Quaternius](https://quaternius.com/)
- CharMorph "uses base meshes and morphs from ManuelbastioniLAB/MB-Lab". Its Releases section is empty and no supported Blender version is stated. — [GitHub](https://github.com/Upliner/CharMorph)

### Inferences
- Quaternius is good for motion, too low-detail for close-up leads. CharMorph is not worth the risk given its unclear version and data licences.

### Gaps
- Sketchfab: no specific model was checked. Filter by CC0 or CC-BY, need an account to download (believed, not verified), and reject fan models of existing anime characters: the uploader cannot license that character.
- BOOTH free models: each shop sets its own terms; none were checked except pixiv's motion pack below. MB-Lab forks were not checked beyond CharMorph.

## Motion data

### Takeaway
Quaternius (CC0) and Mixamo (free Adobe ID) can cover walk, run and sit. Two famous research sets are non-commercial and should be avoided.

### Cited Findings
| Source | Useful content | Licence | Verdict |
|---|---|---|---|
| [Quaternius Universal Animation Library](https://quaternius.itch.io/universal-animation-library) | 120+ clips: walking in 8 directions, jog, sprint, sitting; v3.0, June 2026 | CC0 | Use first. Standard zip is pay-what-you-want; Pro $9.99+, Source (.blend) $14.99+ |
| [Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) | Large library | "You can use both characters and animations royalty free for personal, commercial, and non-profit projects"; "free for anyone with an Adobe ID" | Use; user must log in and download |
| [CMU mocap, FBX mirror](https://data.4tu.nl/datasets/0448aab2-3332-449f-a8e2-d208cb58c7df) | Large everyday set | Notice allows use in commercial products but not reselling the data. The mirror's own metadata says CC BY-NC 4.0 | Use only from the original CMU source, after reading its notice |
| [VRoid VRMA pack](https://booth.pm/en/items/5512385) | 7 clips: show body, greeting, peace sign, shoot, spin, model pose, squat | Commercial use allowed with credit: "Character animation credits to pixiv Inc.'s VRoid Project"; no political, religious, sexual or very violent use | Good import test; not our actions |
| [Bandai Namco](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) | BVH, daily activity, locomotion | CC BY-NC 4.0 | Avoid: non-commercial |
| [LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) | Mocap | CC BY-NC-ND 4.0 | Avoid: non-commercial and no changes, so retargeting is a problem |

- An Adobe community reply says that re-selling Mixamo assets and bulk download for machine learning are not allowed. — [Adobe community](https://community.adobe.com/questions-696/mixamo-character-and-animation-use-590037)

### Inferences
- VRM names every humanoid bone in a standard way, so one bone map per motion source should serve both leads.
- Do not commit raw Mixamo files to a public repository; keep them private and publish only the rendered film.
- The hug and the two-up motorbike pose are contact shots. Even with a clip, two different bodies would need hand fixing, so plan to pose them ourselves.

### Gaps
- No free, commercially cleared two-person hug clip was found (one search only).
- The CMU page itself could not be opened. The CMU wording comes from mirrors.
- Which clips are in the free Quaternius Standard zip versus Pro was not checked.
- Mixamo hug, sit or bike clips were not checked: the library is behind a login.

## Who does what

### Takeaway
One to two evenings of the user's time in VRoid Studio buys the biggest quality gain (time is a guess). Everything after the VRM file can be done here.

### Cited Findings
- The app needs Windows, macOS or iPad ([VRoid Studio](https://vroid.com/en/studio)); the import step is a Python call ([Scripting API](https://vrm-addon-for-blender.info/en-us/scripting-api/)).

### Inferences
**User, on their own computer**
1. Install VRoid Studio (free). Start one male and one female base.
2. Shape face, eyes, hair and body with sliders. Choose a short jacket, straight pants and long boots as the base for riding gear.
3. Keep both the `.vroid` file and an exported `.vrm` for each lead; send both.
4. Optional: with a free Adobe ID, download walk, run, sit and any hug clips from Mixamo as FBX.

**Cloud session, alone**
1. Get the CC0 VRoid samples and the VRM add-on (subject to network access).
2. Import headless; check fingers, face shapes and hair bones.
3. Recut the look for the 90s: eye textures, hair clumps, two-tone shading, ink lines.
4. Build the leather jacket: thicken and reshape the clothing mesh, add collar, zip, seams, shoulder panels, gloves; keep the existing skin weights.
5. Retarget Quaternius motion; hand-pose the hug and bike shots.

**First test before any more modelling:** import `base_male` and `base_female`, apply our toon look, render three head angles each. If the faces beat the current ones, continue.

### Gaps
- VRoid clothes are thin shells with painted detail in our understanding (not verified on a page). A convincing leather jacket in close-up will probably need real modelling.
- Hosts such as opengameart.org may be blocked for this session. vroid.pixiv.help and helpx.adobe.com were not reachable directly.
