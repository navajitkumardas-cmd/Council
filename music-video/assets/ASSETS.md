# LAST LIGHT — Asset Library (characters v1.1 · environments v2)

**Look:** 3D cel-shaded characters and bikes (Blender Cycles toon shader, ink outlines, rim light). They are rendered on transparent backgrounds and composited over 2D painted plates, layered for parallax.

## Presentation sheets (`sheets/`)
| File | Contents |
|---|---|
| `sheet_characters.jpg` | HIM (race / worn), HER (street / race jacket), THE MOTH MAN. Each is shown in 4 turnaround views plus a signature pose. |
| `sheet_bikes.jpg` | v2: superbike (his), bobber (hers), cruiser (rebuilt, old red tank + worn sticker), the wreck (on its side), and the superbike with her new sticker |
| `sheet_faces_hands.jpg` | Face and hand detail pass (v1.1): portraits and the 7 grip shapes |
| `sheet_props.jpg` | v2: helmets, tank new/worn, cigarette, phone (back / lock screen), spanner, cracked mirror, quiet exhaust, pump, lamp posts, palm, hospital bed + IV, dust sheet; new set props (bent guardrail, cone, road flare, freeway sign, lifeguard hut, tool chest, jerry can, dumpster, chain-link fence); sticker wear stages and moth wing |
| `sheet_locations.jpg` | v2: 18 painted locations (new: beach_dusk, beach_stop_bluehour, beach_pulloff_night, crash_site, freeway_night; rewritten: neon_street, moth_lot; all plates get the painterly stroke pass) |
| `look_test_frames.jpg` + `frame_0*.jpg` | 6 composited test frames that prove the 3D-in-2D look (new: 05 neon street, 06 crash site) |
| `compare_*_v1_v2.jpg` | Before/after boards for bikes, props and locations (v1 is read from git history) |

## Code
- `lib3d/toon.py`: toon shader, lighting presets, outlines, primitives, camera, render
- `lib3d/characters.py`: posable FK rigs, 9 poses, outfits, heads, hair, helmets, moth extras
- `lib3d/mech.py` (v2): mechanical-detail kit: rounded "pillow" bodywork from side profiles, lathe parts, wheels (cast / laced / tread), drilled discs, calipers, sprockets + chain, springs, bolts, ray-cast decals, and `livery()`: paint as material regions
- `lib3d/bikes.py`: bikes built from side profiles (silhouette first), v2 detail layer
- `lib3d/props.py`: non-living objects
- `lib2d/textures.py`: sticker (4 wear stages), moth wing
- `lib2d/paint.py` (v2): painterly brush-dab pass, wet-street smear, radial light pools, one-point perspective street helper
- `lib2d/locations.py`: 18 layered 2D plates (sky / far / mid / near / fg) and the film finish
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
python3 make_sheets.py          # sheets + before/after boards (needs git history)
```
Raw outputs go to `build/`, which git ignores. Only the curated sheets in `sheets/` are committed.

## Base meshes (next step)
Blender Studio's CC0 *Human Base Meshes* are fetched into `vendor/`. They will replace the tube bodies: restyle them into HIM and HER, dress them, then rig them with Rigify. The vendored skills in `/.claude/skills` help with the rigging and toon shading.

## Known v1 weaknesses (to address before animation)
- Faces and hands were rebuilt in v1.1. Faces have a sculpted skull, full eyes, a nose fused into the head, and lips. Hands have jointed fingers and 7 grip shapes. Bodies are still simple tubes.
- The jacket on HIM · worn is blobby. It needs a cleaner silhouette, with folds painted on rather than modelled.
- The moth wings are static planes. Animation will need a flap rig.

## Environments v2 notes (bikes, props, plates)
**Paint as material regions.** Each painted part uses one `mech.livery()` material. Its stripes, pinstripes, panel seams, fastener dots, chips and scratches are masks painted in PIL in the bike's side view (`build/tex/livery/*.png`). The shader projects them along X with Object coordinates and thresholds them, so every region is a crisp cel colour that follows the toon bands. To change a scheme, edit the `Mask` calls in `bikes.py`. No UVs are involved.

**Continuity built in.**
- The tank is one shape, `bikes.tank_prof()`, shared by the superbike, the cruiser and the prop. Its paint scheme comes from `paint_tank()`.
- The sticker sits at the same spot in every version: new on the superbike (`superbike(sticker_level=0)`, `BIKES["superbike_sticker"]`), worn to the edge on the cruiser. The cruiser tank adds the crash gouge and heavy chips.
- Her bobber's cream and orange tank matches her race jacket.

**Wreck.** `bikes.wreck()` is the superbike lying on its right side. The nose is torn, the belly half gone, the front turned over, one clip-on bent and one mirror hanging. It is surrounded by shards, glass crumbs and a fluid stain on the ground. Pair it with the `crash_site` plate and the `guardrail_bent` and `road_flare` props.

**Outlines.** Small parts carry `ow` (0.4 to 0.7) so their ink stays thin. Bolts, chain links, drill holes, spokes, lenses and decals carry `no_outline`.

**Plates.**
- `neon_street` and `moth_lot` are rewritten. `neon_street` is a one-point-perspective street with deep facades, blade signs with abstract glyphs (no text), cables, steam and a wet road that smears the lights. `moth_lot` has the overpass, a sodium lamp with moths, a torn chain-link fence, cracked asphalt, and a layered flame with embers.
- New plates: `beach_dusk`, `crash_site` and `freeway_night`.
- Every layer except fg, fx and light layers gets the `paint.strokes()` brush-dab pass. It is clipped to the layer's alpha, so silhouettes stay clean.

**Director requests covered (ASSET_REQUESTS v1, test shots first).**
- `beach_stop_bluehour` (S39–S45): the beach plate at blue hour, with the low sea wall and the road in front.
- `beach_pulloff_night` (S18): the night pull-off, with sand blown over the kerb and the lifeguard hut.
- `bike:superbike_sticker` (`BIKES["superbike_sticker"]`; wear stage via `superbike(sticker_level=n)`).
- `sticker_loose` (S18): the sticker with its backing paper peeling.
- `moth_small` (S68–69).
- `moth_lot` flame upgraded.
- `crash_site` (a freeway variant). The shot list puts S48 at the end of the boulevard, so a `crash_site_night` boulevard variant is still open.

Still open from that list: boulevard_night, intersection_night, race_strip_night, club_night, city_day_walk, garage_exterior_day, bathroom_mirror, beach_road_day, the relights (causeway_dawn, causeway_fork_high, city_night_aerial, garage_dawn, room_grey_rain, asphalt_mirage), cruiser_partial, racer_bikes, traffic, bicycle, gauge_cluster, billboards, traffic_light, wall_clock, cig_pack_ashtray, bike_parts, garage_door and wing_stubs_burnt.

**No third-party assets were added.** The CC0 hosts (Poly Haven, ambientCG, Kenney, Quaternius) are not reachable from this environment, so everything is procedural. Procedural geometry also fits the cel look better than scanned PBR assets.

**Known limits.**
- The livery projects from the side, so top surfaces show stretched stripes.
- Headlight lenses are flat decals.
- The guardrail dent is a sine crumple.
- Plates are single frames. Animated signs, flame and traffic need per-frame variants.
