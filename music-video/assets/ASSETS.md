# LAST LIGHT — Asset Library v1

**Look:** 3D cel-shaded characters and bikes (Blender Cycles toon shader, ink outlines, rim light). They are rendered on transparent backgrounds and composited over 2D painted plates, layered for parallax.

## Presentation sheets (`sheets/`)
| File | Contents |
|---|---|
| `sheet_characters.jpg` | HIM (race / worn), HER (street / race jacket), THE MOTH MAN. Each is shown in 4 turnaround views plus a signature pose. |
| `sheet_bikes.jpg` | Superbike (his), bobber (hers), cruiser (rebuilt, carries the old red tank and sticker), the wreck |
| `sheet_faces_hands.jpg` | Face and hand detail pass (v1.1): portraits and the 7 grip shapes |
| `sheet_props.jpg` | Helmets, tank with sticker, cigarette, phone, wrench, mirror, quiet exhaust, pump, lamp posts, palm, hospital bed, dust sheet. Also the 4 wear stages of the sticker and the moth-wing texture. |
| `sheet_locations.jpg` | 13 painted locations |
| `look_test_frames.jpg` + `frame_0*.jpg` | 4 composited test frames that prove the 3D-in-2D look |

## Code
- `lib3d/toon.py`: toon shader, lighting presets, outlines, primitives, camera, render
- `lib3d/characters.py`: posable FK rigs, 9 poses, outfits, heads, hair, helmets, moth extras
- `lib3d/bikes.py`: bikes built from side profiles (silhouette first)
- `lib3d/props.py`: non-living objects
- `lib2d/textures.py`: sticker (4 wear stages), moth wing
- `lib2d/locations.py`: 13 layered 2D plates (sky / far / mid / near / fg) and the film finish
- `build_sheets.py`, `compose_frames.py`, `make_sheets.py`: renders and layouts

## Rebuild
```
./fetch_assets.sh               # CC0 human base meshes -> vendor/ (see CREDITS.md)
pip install bpy==5.3.1          # headless Blender (Cycles only; EEVEE/Workbench don't run headless)
python3 lib2d/textures.py
python3 lib2d/locations.py all
python3 build_sheets.py all
python3 compose_frames.py
python3 closeups.py hero final   # face and hand close-ups
python3 make_sheets.py
```
Raw outputs go to `build/`, which git ignores. Only the curated sheets in `sheets/` are committed.

## Base meshes (next step)
Blender Studio's CC0 *Human Base Meshes* are fetched into `vendor/`. They will replace the tube bodies: restyle them into HIM and HER, dress them, then rig them with Rigify. The vendored skills in `/.claude/skills` help with the rigging and toon shading.

## Known v1 weaknesses (to address before animation)
- Faces and hands were rebuilt in v1.1. Faces have a sculpted skull, full eyes, a nose fused into the head, and lips. Hands have jointed fingers and 7 grip shapes. Bodies are still simple tubes.
- The jacket on HIM · worn is blobby. It needs a cleaner silhouette, with folds painted on rather than modelled.
- The neon_street and moth_lot (flame) plates are weaker than the others.
- The moth wings are static planes. Animation will need a flap rig.
