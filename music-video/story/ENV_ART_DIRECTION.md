# LAST LIGHT — Environment art direction v1 (for the environments session)

**Why this exists:** the user's note (round 7): the city looks drawn by code, not natural. Fix: build the 3D world from **free public assets with clear licences**, light it from **real sky maps (HDRIs)**, and match it to the approved **concept frames** (E1–E8 in `NANO_BANANA_PROMPTS.md`, saved to `keyframes/` once made).

This is a request from the Director. The environments session decides the technical details and keeps `assets/CREDITS.md` up to date.

## 1. Rules for public assets
1. **Licence: CC0 first.** CC-BY only if we write the credit in `assets/CREDITS.md` the same day. Never "personal use only", "editorial", "no AI" or unclear licences.
2. **Record every asset** in `CREDITS.md`: name, URL, licence, author, date downloaded. Don't commit the big files; add them to `fetch_assets.sh` with a pinned SHA-256, the way the human base meshes are done now.
3. **No brands.** Remove or repaint every logo, sign with text, car badge, shop name and number plate.
4. **Check before using.** The sources below are well-known CC0 libraries, but licences can change. Read each asset's licence page before you download it.

## 2. Where to look (well-known CC0 libraries)
| Need | Where | Notes |
|---|---|---|
| **HDRI sky maps** (night city, dusk, dawn, overcast) | Poly Haven (polyhaven.com), CC0 | Use them for **light direction and colour**. We do not show the photo sky: skies are painted (see §3). |
| **PBR textures** (asphalt, concrete, stucco, sand, metal, rubber) | Poly Haven, ambientCG (ambientcg.com), both CC0 | Albedo is enough for toon shading; use normal/roughness only to break up the light bands. |
| **Props and street furniture** (lamp posts, barriers, benches, fences, bins) | Poly Haven models, Kenney (kenney.nl), Quaternius (quaternius.com), all CC0 | Kenney and Quaternius are low-poly, which suits flat cel shading well. |
| **City blocks and buildings** | Kenney city kits (CC0) as massing; then our own art-deco facades | No free kit has the Miami art-deco look. Use kits for the shape and spacing of blocks, then add our own pastel facades, eyebrow ledges, rounded corners and neon bands. |
| **Palms and vegetation** | Poly Haven, Quaternius (CC0) | Keep palm silhouettes graphic; they are a key motif. |
| **Water** | Blender's own ocean modifier (built in) | No download needed. |

## 3. How it should look: natural 3D, painted finish
- **Geometry and layout are realistic.** Real scale (a lane is ~3.5 m wide, a lamp post ~9 m tall, palms 10–15 m), real spacing, real road furniture. This alone fixes most of the "not natural" feeling.
- **Light comes from the HDRI plus a few key lights**, then goes through the **toon shader**: 2–3 flat light bands, ink outlines on objects in the near and middle layers, no outlines in the far distance.
- **Skies, sea glitter and far haze are painted 2D layers** in the anime-background style (ukiyo-e cloud shapes, gouache texture). The 3D world sits in front of them.
- **The city as visualiser stays:** rooftop light bands and window grids pulse with the audio. It is a layer on top of believable buildings, not a replacement for them.
- **Match the concept frames:** each location's camera, sun or moon direction and colours come from its E frame.

## 4. Lighting setups per location (first pass)
| Location (shots) | Concept | HDRI type | Key light | Fill / practicals | Colour targets |
|---|---|---|---|---|---|
| Ocean road, side view, night (S02, S06) | E1 | Night city | Moon from behind the riders (rim) | Sodium lamp pools on the road; city glow cyan/magenta | Blue-black sky, orange pools, cyan rim |
| Causeway, night (S07–S11) | E2 | Night, clear | Lamp row (warm white) | City glow on the horizon | Black water, warm rhythm of lamps |
| Ocean road, golden hour (S14) | E3 | Sunset, low sun | Sun behind skyline, strong backlight | Warm bounce off the road | Gold-orange → violet |
| Petrol station 3 a.m. (S15, S24) | E4 | Night, rural | Canopy fluorescents (cool green-white, overhead) | Kiosk window (warm) | Green-white island in deep blue |
| Beach stop, blue hour (S39–S45) | E5 | Blue hour | Sky dome only (soft) | First city lights | Blue-violet, one warm band |
| Freeway, dawn (S66–S70) | E6 | Clear dawn | Sun at the vanishing point (very low, front) | Sky dome | Pale blue → peach, one gold edge |
| Garage (S52, S58–S65) | E7 | — (interior) | Low morning sun through the door | Bare bulb (warm) | Brown, warm beam, cool shadows |
| Moth lot (S27, S47) | E8 | — | The flame (only light) | none | Black, gold-crimson |

## 5. Bikes
Model all three bikes from the blueprint sheets **B1/B2/B3** and their detail sheets (`keyframes/` once made). Specs are also in `ASSET_REQUESTS.md`:
- **His:** 90s race-replica superbike, red/white/black, no sponsor marks.
- **Hers:** naked superbike with a **gold trellis frame**. It replaces the bobber.
- **The rebuild:** classic cruiser carrying his old red tank.

Real-world scale from the blueprint dimensions. Toon-shaded with ink outlines, so they match the 2D characters (the plan under test: 2D characters, 3D world and bikes).
