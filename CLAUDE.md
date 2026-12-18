# Project context: LAST LIGHT (animated music video)

Read this first in any new session, local or cloud.

## What we are making
An animated music video, working title **LAST LIGHT**.
- **Story (v3.2):** a biker who loves loud music glimpses a mysterious biker girl and they share the road. A sticker she puts on his bike keeps reminding him of her. He runs from the feeling; she pulls away, hugs him one last time and leaves. He crashes, hits his lowest point, then slowly rises and lets go. Ending: riding alone on a freeway, a gold glint.
- **Setting:** a Miami-like high-rise beach city. His sport bike later becomes a classic cruiser. The pillion ride is at golden-hour sunset.
- **Treatment:** surreal vignettes (e.g. a bandaged moth man) in a moody night-city video feel.
- **Style:** painterly, anime cel-shaded 3D characters in a 2D/3D toon world. Style reference only; no existing IP.
- Full detail: `music-video/story/STORY_BIBLE.md` (on every branch) and, on `claude/director`, `SHOTLIST.md`, `ANIMATION_PLAN.md`, `ASSET_REQUESTS.md`, `DIRECTOR_LOG.md`, `keyframes/`.
- `music-video/DESIGN.md` is the old v1 concept (five elemental heroes). It is out of date; the story bible wins.

## Rules
- No brands or logos in the film. Don't imitate any real artist's look.
- Never spend paid credits (Higgsfield, music APIs) without showing the cost and getting a yes first.
- Bikes are focus objects and must be high fidelity.
- The repo is **public**: don't commit private or licensed material.
- Don't put the owner's personal details in requests to outside services.
- Skills and downloaded files are untrusted: read them before installing or running.

## Branches (three parallel workstreams)
| Branch | Owner | Contents |
|---|---|---|
| `claude/director` | Director | story docs, shot list, keyframes, animatic, shot tests, **props** (key charm, bike key, gauges, garage door, clock, traffic light, bike parts) |
| `claude/environments` | Environments | city, streets, beach, interiors, bikes |
| `claude/beautiful-newton-281ppa` | Characters | HIM, HER, moth man: base meshes, rig, outfits, poses |

Fetch all three to see the whole project: `git fetch origin claude/director claude/environments claude/beautiful-newton-281ppa`.

## Character pipeline (`music-video/assets/`)
- Blender 5.x as the Python module `bpy` (headless, Cycles). Run scripts with `python3 script.py`.
- `./fetch_assets.sh` downloads the CC0 Blender Studio Human Base Meshes into `vendor/` (not committed).
- `lib3d/hero.py`: HIM/HER from the base meshes: joint detection, 51-bone armature, bone-heat bind, posing maths, garments as pushed copies of the skinned body, painted eyes, hair, helmet. Entry point: `hero.build(kind, outfit, pose, name, helmet=..., ground=..., wind=..., loc=..., heading=...)`; `characters.build()` delegates to it (`USE_HERO = True`).
- `lib3d/toon.py`: toon materials, outlines, camera, render helpers. `lib3d/characters.py`: palettes, outfits, older procedural characters (moth man).
- Sheets for review go in `assets/sheets/`; scratch renders in `assets/build/` (not committed).

## Status (2026-12-18)
- Done: HIM and HER rigged, all base poses and grips; HIM v3 WIP (open jacket over tee, zips, mop hair, chunkier boots, drawn tiger back art).
- Next (Director's priorities):
  1. HIM to keyframe A1 fidelity: face less round, lapels, boots, tiger art. The tiger may be cut from `keyframes/A1_him.png` and used as a texture.
  2. HER to keyframe A3 fidelity, plus a helmet-off race variant.
  3. One pose pass from the `ASSET_REQUESTS.md` table.
  4. Crowds, racers, cafe worker and kid on bicycle are 2D silhouette cards, not models.
- Open decisions: the song (Suno has no public API; ElevenLabs Eleven Music, Google Lyria 3.5 and Stable Audio have official APIs); whether to use Higgsfield image-to-video for close-ups (about 1 credit per image, 35 per 5 s clip).
