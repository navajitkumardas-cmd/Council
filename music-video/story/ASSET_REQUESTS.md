# LAST LIGHT — Asset Requests v1 (for shot list v3)

> Generated from `shotlist_data.py`. This is what the two build sessions should make. **exists** = in `assets/` today (sheets v1/v1.1). **needed (variant)** = a small change to something that exists (relight, new state, recolour). **needed** = build it.

Owners: **CHAR** = characters session (`lib3d/hero.py`, `characters.py`: outfits, heads, poses). **ENV** = environments + non-living session (locations, bikes, props). **COMP** = compositing / FX / visualiser pass (no owner yet — see DIRECTOR_LOG round 4).

## Summary

| Owner | exists | needed (variant) | needed |
|---|---|---|---|
| CHAR | 11 | 5 | 33 |
| ENV | 28 | 9 | 28 |
| COMP | 1 | 0 | 20 |

## Build priority

1. **Test shots first** (lock the look): S06, S18, S27, S42, S69. Everything these use goes first.
2. Then by act order; the vignettes can trail the story shots.
3. Poses: one rig pass for all `needed` poses; walk, run and zombie shuffle need cycles, the rest are holds.

## Master list · Characters, outfits, poses — CHAR

| Asset | Type | Status | Used in | Spec |
|---|---|---|---|---|
| `HIM:him_home` | Outfit | **needed** | S55, S56, S57, S58, S59, S60, S61, S62 | Plain T-shirt and jeans, sling off, STUBBLE head variant (time cue). |
| `HIM:him_injured` | Outfit | **needed** | S50, S51, S52, S53, S54 | Plain T-shirt, arm sling, head bandage (real, clinical — not the moth wrap). |
| `MOTH:moth_crowd` | Outfit | **needed** | S27 | Low-detail instanced copies of the moth man for the background crowd. |
| `X:cafe_worker` | Outfit | **needed** | S56 | Cafecito window worker, silhouette only. |
| `X:club_crowd` | Outfit | **needed** | S26 | Low-detail crowd silhouettes (motion-blurred). One woman turns: one frame with a gold visor. |
| `X:kid_bicycle` | Outfit | **needed** | S56 | A kid on a bicycle (background, slow). |
| `X:racers` | Outfit | **needed** | S29, S36 | 2–3 faceless stranger racers, dark leathers, tinted visors. No logos. |
| `pose:clean_sweep` | Pose | **needed** | S51 | One-armed (sling): crush a pack, sweep an ashtray into a bin. |
| `pose:clip_charm` | Pose | **needed** | S18 | Her fingers clipping the small charm onto his key ring in the ignition, casually, not looking at him. |
| `pose:crash_tumble` | Pose | **needed** | S48 | Thrown body, frozen mid-air among shards. |
| `pose:fingertips_release` | Pose | **needed** | S44 | His fingertips only on her back as she lets go. |
| `pose:float_pair` | Pose | **needed** | S43 | V8: both floating underwater, then she drifts up. |
| `pose:hug_pair` | Pose | **needed** | S42, S44 | She steps in and hugs him; his arms rise late. |
| `pose:kneel_work` | Pose | **needed** | S59, S60, S61, S62 | Kneeling at the bike, hands working. |
| `pose:look_mirror` | Pose | **needed** | S21 | Head turned to the bike mirror, visor up a crack: eyes only. |
| `pose:pull_door_down` | Pose | **needed** | S52 | Pulling a roll door down with the good arm. |
| `pose:pull_sheet` | Pose | **needed** | S63 | Pulling the dust sheet off in one move. |
| `pose:reach_out` | Pose | **needed** | S38 | One arm reaching forward off the bars (V7). |
| `pose:rev_throttle` | Pose | **needed** | S41 | Straddle_stopped + right wrist twisting the throttle. |
| `pose:ride_arm_out` | Pose | **needed** | S02 | Riding sat up, one arm out to the side, palm open (ref 16). |
| `pose:ride_pillion` | Pose | **needed** | S14 | Her behind him on the naked bike, arms round his waist, chin resting on his shoulder (ref 11). |
| `pose:run_handhold` | Pose | **needed** | S16 | Pair: running hand in hand (run cycle), she pulls ahead. |
| `pose:sit_bed` | Pose | **needed** | S50 | Sitting on the hospital bed edge, shoulders down. |
| `pose:sit_bike_waiting` | Pose | **needed** | S15, S24 | Her sitting side-saddle on the parked naked bike, one foot down, helmet on her knee or on the tank (ref 21). |
| `pose:sit_still` | Pose | **needed** | S53, S54 | Sitting on a chair/bed edge, still, listening. |
| `pose:stop_look` | Pose | **needed** | S58 | Walk -> stop, head turned to the garage. |
| `pose:straddle_stopped` | Pose | **needed** | S18, S19, S39, S40, S45 | Sitting on a stopped bike, one foot down. |
| `pose:talk_helmet_in_hand` | Pose | **needed** | S39 | Her standing, helmet held at the hip, weight on one leg. |
| `pose:touch_charm` | Pose | **needed** | S64 | Fingertips lifting the half-gone charm on the key, then letting it go. |
| `pose:unwrap_bandage` | Pose | **needed** | S55 | V11: unwinding a head bandage at a mirror. |
| `pose:visor_flip` | Pose | **needed** | S22 | Hand snapping the visor up in panic. |
| `pose:walk` | Pose | **needed** | S56, S57 | Slow walk cycle, hands loose. |
| `pose:wings_burn_fall` | Pose | **needed** | S47 | Moth man falling backwards, wings burning. |
| `HER:her_race_helmet_off` | Outfit | needed (variant) | S39, S40, S42, S43, S44 | her_race with helmet off: first full face reveal, hair loose in wind. |
| `MOTH:moth_burning` | Outfit | needed (variant) | S47 | Moth man with wings on fire, then wing stubs. |
| `pose:ride_naked` | Pose | needed (variant) | S08, S10, S11, S12, S13, S14, S17, S34 … (+5) | Her on the naked bike: wide bars, slight forward lean, elbows soft, calm. (Was ride_bobber.) |
| `pose:ride_rebuild` | Pose | needed (variant) | S65, S66, S67, S68, S69, S70 | Upright on the rebuilt naked bike, flat bars, relaxed elbows (was ride_cruiser). |
| `pose:ride_sport_angry` | Pose | needed (variant) | S46 | ride_sport, lower, elbows out, head down. |
| `HER:her_race` | Outfit | exists | S08, S10, S11, S12, S13, S15, S17, S18 … (+7) | Cream/orange race jacket with half-sun patch, mirror-gold visor. |
| `HER:her_street` | Outfit | exists | S14, S16 | Black crop top, baggy jeans (day pillion, neon run). |
| `HIM:him_race` | Outfit | exists | S02, S03, S04, S05, S06, S07, S10, S12 … (+30) | Black-and-red race leather, full-face helmet. |
| `HIM:him_worn` | Outfit | exists | S63, S64, S65, S66, S67, S68, S69, S70 | Worn tan jacket, open-face helmet, face seen. |
| `MOTH:moth` | Outfit | exists | S27 | Bandaged head with gold eye-glints, dusty wings, torn jacket, barefoot. |
| `pose:arms_crossed` | Pose | exists | S40 |  |
| `pose:ride_sport` | Pose | exists | S03, S04, S05, S06, S07, S10, S12, S13 … (+9) |  |
| `pose:sit_floor` | Pose | exists | S31 |  |
| `pose:smoke` | Pose | exists | S29, S34 |  |
| `pose:stand` | Pose | exists | S15, S26, S56 |  |
| `pose:zombie` | Pose | exists | S27 | Moth-man shuffle (needs a walk cycle, a frame behind the beat). |

## Master list · Locations, bikes, props — ENV

| Asset | Type | Status | Used in | Spec |
|---|---|---|---|---|
| `bike:bicycle` | Bike | **needed** | S56 | Kid's bicycle. |
| `bike:her_naked` | Bike | **needed** | S08, S11, S12, S13, S14, S15, S17, S24 … (+6) | HER bike (user, round 7): an edgy naked superbike in the spirit of a classic Italian naked roadster, but original and unbranded: NO fairing, exposed trellis frame painted GOLD (the only gold on a bike), muscular sculpted black tank, round single headlamp, short tail, upswept exhaust, wide bars. Matte black. Replaces the old bobber (that model can be retired). Model from blueprint B2/B2d: 2110 long, 1480 wheelbase, 1080 tall, 810 seat, 800 wide, 17" wheels. |
| `bike:rebuild` | Bike | **needed** | S63, S64, S65, S66, S67, S68, S69, S70 | THE SAME BIKE, REBUILT (user, round 10): his superbike after the crash, stripped into an upright NAKED street bike on the SAME platform: same aluminium twin-spar frame, same inline-four engine, same old red tank with its race-replica panels and the crash scratch, same wheels. Changes: fairing gone (no armour), one round headlamp, flat wide handlebars on risers (upright, calm riding position), short solo seat, quieter exhaust. Must read instantly as B1's bike, reborn. Replaces the rebuilt bike (B3 retired). |
| `bike:rebuild_partial` | Bike | **needed** | S59, S60, S61, S62 | Rebuild stages on a stand: bare frame, the fairing stacked against the wall, parts on the floor. NEVER the whole bike. |
| `bike:traffic` | Bike | **needed** | S04, S30 | Generic background cars as light shapes and tail-lights. No brands. |
| `bathroom_mirror` | Location | **needed** | S55 | Small bathroom, one mirror, one bare bulb. V11. |
| `beach_road_golden` | Location | **needed** | S14 | Ocean road at GOLDEN HOUR (user, round 5): sun low and partly behind the skyline, long warm light, sea glittering, palms as dark shapes, warm 35mm film (moodboard 02). Pillion ride. |
| `beach_stop_bluehour` | Location | **needed** | S39, S40, S41, S42, S44, S45 | Beach road stop at blue hour: low sea wall, sand, the skyline far behind. Confrontation + hug. |
| `boulevard_night` | Location | **needed** | S04, S28, S30, S33, S46 | Wide neon boulevard with traffic, art-deco blocks. Billboard layer (abstract, no text) for the limerence variant. |
| `city_day_walk` | Location | **needed** | S56, S57 | Pastel art-deco sidewalk by day, cafecito window, lifeguard tower and sea at the end of the street, a plain wall for the shadow (V12). |
| `club_night` | Location | **needed** | S26 | Club interior: blue haze, pink beam, star-flare lights, a crowd as soft blurred shapes (ref 13). |
| `garage_exterior_day` | Location | **needed** | S58 | Garage from the street, roll door half up, the sheeted wreck visible inside. |
| `intersection_night` | Location | **needed** | S19, S20, S21 | Empty crossing at a red light, one traffic light, wet asphalt. |
| `race_strip_night` | Location | **needed** | S29 | Street-race strip under a freeway overpass by the port: sodium lights, chain fence, smoke. |
| `bike_key` | Prop | **needed** | S00, S18, S19, S33, S58, S64, S65 | His plain bike key, the same key in the superbike and in the rebuilt bike. |
| `bike_parts` | Prop | **needed** | S59, S62 | Bolts, frame tube, rag, stand: garage insert dressing. |
| `billboards` | Prop | **needed** | S30 | Abstract billboards: gold visor glint, half-sun shapes. NO text, NO logos. |
| `cig_pack_ashtray` | Prop | **needed** | S51 | Unbranded crushed pack + full ashtray + bin. |
| `garage_door` | Prop | **needed** | S52, S58 | Roll-up garage door (part of garage_exterior_day / garage). |
| `gauge_cluster` | Prop | **needed** | S03, S04, S33, S36 | Glowing digital dash seen over the bars in POV; tacho bar into the red. Graphic only, no numbers or text (refs 10, 14). |
| `headphones_her` | Prop | **needed** | S15 | Her headphones worn round the neck (ref 21). Unbranded. |
| `key_charm_0` | Prop | **needed** | S18, S19, S33 | THE KEY CHARM (user, round 10), state 1 PRISTINE: a small cheap enamel charm in the half-sun-over-waves shape (from K18), gold enamel, on a ring clipped to his bike key. Ordinary, like something from a gift shop. From S18 until the crash. |
| `key_charm_2` | Prop | **needed** | S58 | State 2 BURNED BUT SAVED: enamel blistered and blackened on one side by the crash fire, the shape still readable. |
| `key_charm_3` | Prop | **needed** | S00, S64, S65, S67, S68 | State 3 HALF GONE: the burnt half of the enamel has chipped away, the top half of the gold sun remains, faded. Never removed. |
| `moth_small` | Prop | **needed** | S68, S69 | One small real moth (V13), dusty grey-brown. |
| `traffic_light` | Prop | **needed** | S19 | Single traffic light (red). |
| `wall_clock` | Prop | **needed** | S54 | Plain wall clock (its tick draws the 2nd ember bar). |
| `wing_stubs_burnt` | Prop | **needed** | S50 | Two charred moth-wing stubs on the hospital floor. |
| `bike:racer_bikes` | Bike | needed (variant) | S29, S36 | 2 stranger race bikes (superbike recolours, no logos). |
| `asphalt_mirage` | Location | needed (variant) | S38 | ocean_road_night at dusk, hot-asphalt heat shimmer on the road ahead. V7. |
| `beach_pulloff_night` | Location | needed (variant) | S18 | ocean_road_night pull-off: sand edge, lifeguard tower silhouette, two bikes parked. Key-charm scene. |
| `causeway_dawn` | Location | needed (variant) | S66 | causeway_night relit for dawn (peach sky, pale water). Bent lamp post in the same place. |
| `causeway_fork_high` | Location | needed (variant) | S25 | causeway_night from high above, a fork where one road peels away inland. |
| `city_night_aerial` | Location | needed (variant) | S01, S05 | city_dusk at full night, high aerial over the sea, EQ-bar skyline, ocean road as a lit line. |
| `crash_site_night` | Location | needed (variant) | S48 | boulevard_night end: kerb, shattered neon sign. Background for the shard galaxy. |
| `garage_dawn` | Location | needed (variant) | S63, S64, S65 | garage interior with the door open to a dawn street; long light across the floor. |
| `room_grey_rain` | Location | needed (variant) | S51, S53, S54 | Same room, lights off, grey-blue, rain on the window, a wall clock. Lowest point + first rise beat. |
| `bike:superbike` | Bike | exists | S02, S04, S05, S06, S07, S12, S13, S15 … (+16) | Red full-fairing superbike. Livery: our own 90s race-replica style (ref 21), red/white/black, NO sponsor marks. Model from blueprint B1/B1d: 2080 long, 1430 wheelbase, 1130 tall, 830 seat, 720 wide, 17" wheels. |
| `bike:wreck` | Bike | exists | S48 | Wrecked superbike. |
| `bike:wreck_sheeted` | Bike | exists | S52, S58 | Wreck under the dust sheet (props.sheet_over_bike), slipped corner shows the tank. |
| `causeway_night` | Location | exists | S07, S08, S09, S11 | Causeway at night over black water. |
| `freeway_dawn` | Location | exists | S00, S67, S68, S69, S70 | Empty freeway to the horizon, first edge of the sun = the charm's curve. |
| `garage` | Location | exists | S52, S59, S60, S61, S62 | His garage interior, one bulb. |
| `hospital_room` | Location | exists | S50 | White hospital room. |
| `moth_lot` | Location | exists | S27, S47 | Dark empty lot; ONE pale spotlight raking in from off frame left at head height (round 14: the flame is gone). |
| `neon_street` | Location | exists | S16 | Neon pedestrian street (flagged weak in ASSETS.md — upgrade). |
| `ocean_road_night` | Location | exists | S02, S06, S12, S13, S34, S35, S36, S37 | Palm-lined ocean road, skyline, waveform lane lines. |
| `petrol_station_3am` | Location | exists | S15, S24 | Petrol station canopy at 3am. |
| `room_red_blinds` | Location | exists | S23, S31 | His room, red light through blinds. |
| `sky_road` | Location | exists | S17 | Their road climbing into the stars. |
| `underwater` | Location | exists | S43 | Dark teal water, neon signs as jellyfish. |
| `cigarette` | Prop | exists | S28, S29, S31, S34 |  |
| `dust_sheet` | Prop | exists | S52, S63 |  |
| `exhaust_quiet` | Prop | exists | S60, S65 |  |
| `helmet_full_him` | Prop | exists | S02, S03, S10, S14, S21, S22, S32, S40 |  |
| `helmet_gold_her` | Prop | exists | S08, S11, S14, S24, S35, S39 |  |
| `helmet_open_him` | Prop | exists | S65, S66, S67, S70 |  |
| `hospital_bed` | Prop | exists | S50 |  |
| `lamp_post` | Prop | exists | S07 |  |
| `lamp_post_bent` | Prop | exists | S07, S66 | Marks the glimpse spot (rhyme B). |
| `mirror_part` | Prop | exists | S08, S21, S59 |  |
| `palm` | Prop | exists | S02, S13 |  |
| `petrol_pump` | Prop | exists | S15, S24 |  |
| `phone` | Prop | exists | S23 | Face-down. Needs a gold under-glow when it buzzes. |
| `wrench` | Prop | exists | S60, S62 |  |

## Master list · FX and visualiser — COMP

| Asset | Type | Status | Used in | Spec |
|---|---|---|---|---|
| `fx:comet` | FX | **needed** | S05 | V1 light streak writing the melody across the skyline. |
| `fx:ember_bars` | FX | **needed** | S54, S55, S56, S59, S60, S61, S62, S65 | Small ember-orange bars born from his sounds (breath, clock, rain, heartbeat). |
| `fx:eq_city` | FX | **needed** | S01, S03, S04, S05, S06, S16 | Buildings as EQ bars driven by audio. |
| `fx:flat_line` | FX | **needed** | S49, S51, S53 | The dead visualiser: one flat line. |
| `fx:glass_shards` | FX | **needed** | S48 | Crash: glass and neon shards hanging like a galaxy. |
| `fx:glitch_clip` | FX | **needed** | S26, S29, S30, S32, S41, S46 | Red-pink clipping, glitch tearing, off-beat strobes (flash-safe). |
| `fx:gold_flowers` | FX | **needed** | S22 | V4 flowers blooming on the visor, scattering petals. |
| `fx:gold_line` | FX | **needed** | S08, S10 | Single gold line across frame on the drop-out. |
| `fx:heat_shimmer` | FX | **needed** | S38 | V7 mirage: her breaking into heat shimmer. |
| `fx:lens_fisheye` | FX | **needed** | S02, S12, S14, S70 | 360 stick-cam fish-eye lens: curved horizon, tank huge in the foreground (refs 15, 16). |
| `fx:lens_flare` | FX | **needed** | S14, S26 | Headlight / star flares and halation blooming into the lens (refs 11, 13). |
| `fx:letterbox` | FX | **needed** | S01 | 2.39 bars that open to full frame for vignettes. |
| `fx:moth_dust` | FX | **needed** | S27, S47 | Ash / moth dust falling. |
| `fx:shadow_wings` | FX | **needed** | S57 | V12 shadow wings crumbling to dust. |
| `fx:silence_gold` | FX | **needed** | S42 | Hug grade: everything drops out, warm gold wash. |
| `fx:smoke_snakes` | FX | **needed** | S28 | V6 smoke curling into snakes. |
| `fx:spray_frozen` | FX | **needed** | S09 | V2 frozen sea-spray droplets with tiny reflections, one gold. |
| `fx:sun_matchcut` | FX | **needed** | S68, S69 | Charm curve -> sun edge match cut (same curve, same screen position). |
| `fx:waveform_road` | FX | **needed** | S02, S12, S13, S20, S37 | Lane lines as a scrolling waveform (one wave, or two syncing). |
| `visor_insert` | Location | **needed** | S03, S10, S22, S32 | Inside / on his visor: a curved reflection plate used for every visor ECU. |
| `void_black` | Location | exists | S49 | Pure black frame. |

## Per shot

| Shot | Location | Characters: outfit / pose | Bike state | Props | FX |
|---|---|---|---|---|---|
| S00 | freeway_dawn (exists) | — | — | key_charm_3 (**needed**)<br>bike_key (**needed**) | — |
| S01 | city_night_aerial (needed (variant)) | — | — | — | eq_city (**needed**)<br>letterbox (**needed**) |
| S02 | ocean_road_night (exists) | HIM: him_race (exists) / ride_arm_out (**needed**) | superbike (exists) | helmet_full_him (exists)<br>palm (exists) | waveform_road (**needed**)<br>lens_fisheye (**needed**) |
| S03 | visor_insert (**needed**) | HIM: him_race (exists) / ride_sport (exists) | — | helmet_full_him (exists)<br>gauge_cluster (**needed**) | eq_city (**needed**) |
| S04 | boulevard_night (**needed**) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists)<br>traffic (**needed**) | gauge_cluster (**needed**) | eq_city (**needed**) |
| S05 **V1** | city_night_aerial (needed (variant)) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | — | comet (**needed**)<br>eq_city (**needed**) |
| S06 | ocean_road_night (exists) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | — | eq_city (**needed**) |
| S07 | causeway_night (exists) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | lamp_post_bent (exists)<br>lamp_post (exists) | — |
| S08 | causeway_night (exists) | HER: her_race (exists) / ride_naked (needed (variant)) | her_naked (**needed**) | mirror_part (exists)<br>helmet_gold_her (exists) | gold_line (**needed**) |
| S09 **V2** | causeway_night (exists) | — | — | — | spray_frozen (**needed**) |
| S10 | visor_insert (**needed**) | HIM: him_race (exists) / ride_sport (exists)<br>HER: her_race (exists) / ride_naked (needed (variant)) | — | helmet_full_him (exists) | gold_line (**needed**) |
| S11 | causeway_night (exists) | HER: her_race (exists) / ride_naked (needed (variant)) | her_naked (**needed**) | helmet_gold_her (exists) | — |
| S12 | ocean_road_night (exists) | HIM: him_race (exists) / ride_sport (exists)<br>HER: her_race (exists) / ride_naked (needed (variant)) | superbike (exists)<br>her_naked (**needed**) | — | waveform_road (**needed**)<br>lens_fisheye (**needed**) |
| S13 | ocean_road_night (exists) | HIM: him_race (exists) / ride_sport (exists)<br>HER: her_race (exists) / ride_naked (needed (variant)) | superbike (exists)<br>her_naked (**needed**) | palm (exists) | waveform_road (**needed**) |
| S14 | beach_road_golden (**needed**) | HIM: him_race (exists) / ride_naked (needed (variant))<br>HER: her_street (exists) / ride_pillion (**needed**) | her_naked (**needed**) | helmet_full_him (exists)<br>helmet_gold_her (exists) | lens_flare (**needed**)<br>lens_fisheye (**needed**) |
| S15 | petrol_station_3am (exists) | HIM: him_race (exists) / stand (exists)<br>HER: her_race (exists) / sit_bike_waiting (**needed**) | superbike (exists)<br>her_naked (**needed**) | petrol_pump (exists)<br>headphones_her (**needed**) | — |
| S16 | neon_street (exists) | HIM: him_race (exists) / run_handhold (**needed**)<br>HER: her_street (exists) / run_handhold (**needed**) | — | — | eq_city (**needed**) |
| S17 **V3** | sky_road (exists) | HIM: him_race (exists) / ride_sport (exists)<br>HER: her_race (exists) / ride_naked (needed (variant)) | superbike (exists)<br>her_naked (**needed**) | — | — |
| S18 | beach_pulloff_night (needed (variant)) | HER: her_race (exists) / clip_charm (**needed**)<br>HIM: him_race (exists) / straddle_stopped (**needed**) | superbike (exists) | key_charm_0 (**needed**)<br>bike_key (**needed**) | — |
| S19 | intersection_night (**needed**) | HIM: him_race (exists) / straddle_stopped (**needed**) | superbike (exists) | key_charm_0 (**needed**)<br>bike_key (**needed**)<br>traffic_light (**needed**) | — |
| S20 | intersection_night (**needed**) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | — | waveform_road (**needed**) |
| S21 | intersection_night (**needed**) | HIM: him_race (exists) / look_mirror (**needed**) | superbike (exists) | mirror_part (exists)<br>helmet_full_him (exists) | — |
| S22 **V4** | visor_insert (**needed**) | HIM: him_race (exists) / visor_flip (**needed**) | — | helmet_full_him (exists) | gold_flowers (**needed**) |
| S23 | room_red_blinds (exists) | — | — | phone (exists) | — |
| S24 | petrol_station_3am (exists) | HER: her_race (exists) / sit_bike_waiting (**needed**) | her_naked (**needed**) | petrol_pump (exists)<br>helmet_gold_her (exists) | — |
| S25 | causeway_fork_high (needed (variant)) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | — | — |
| S26 | club_night (**needed**) | HIM: him_race (exists) / stand (exists)<br>X: club_crowd (**needed**) / stand (exists) | — | — | glitch_clip (**needed**)<br>lens_flare (**needed**) |
| S27 **V5** | moth_lot (exists) | MOTH: moth (exists) / zombie (exists)<br>MOTH: moth_crowd (**needed**) / zombie (exists) | — | — | moth_dust (**needed**) |
| S28 **V6** | boulevard_night (**needed**) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | cigarette (exists) | smoke_snakes (**needed**) |
| S29 | race_strip_night (**needed**) | HIM: him_race (exists) / smoke (exists)<br>X: racers (**needed**) / ride_sport (exists) | superbike (exists)<br>racer_bikes (needed (variant)) | cigarette (exists) | glitch_clip (**needed**) |
| S30 | boulevard_night (**needed**) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists)<br>traffic (**needed**) | billboards (**needed**) | glitch_clip (**needed**) |
| S31 | room_red_blinds (exists) | HIM: him_race (exists) / sit_floor (exists) | — | cigarette (exists) | — |
| S32 | visor_insert (**needed**) | HIM: him_race (exists) / ride_sport (exists) | — | helmet_full_him (exists) | glitch_clip (**needed**) |
| S33 | boulevard_night (**needed**) | HIM: him_race (exists) / ride_sport (exists) | superbike (exists) | gauge_cluster (**needed**)<br>key_charm_0 (**needed**)<br>bike_key (**needed**) | — |
| S34 | ocean_road_night (exists) | HIM: him_race (exists) / smoke (exists)<br>HER: her_race (exists) / ride_naked (needed (variant)) | superbike (exists)<br>her_naked (**needed**) | cigarette (exists) | — |
| S35 | ocean_road_night (exists) | HER: her_race (exists) / ride_naked (needed (variant)) | — | helmet_gold_her (exists) | — |
| S36 | ocean_road_night (exists) | HIM: him_race (exists) / ride_sport (exists)<br>HER: her_race (exists) / ride_naked (needed (variant))<br>X: racers (**needed**) / ride_sport (exists) | superbike (exists)<br>her_naked (**needed**)<br>racer_bikes (needed (variant)) | gauge_cluster (**needed**) | — |
| S37 | ocean_road_night (exists) | HER: her_race (exists) / ride_naked (needed (variant)) | her_naked (**needed**) | — | waveform_road (**needed**) |
| S38 **V7** | asphalt_mirage (needed (variant)) | HIM: him_race (exists) / reach_out (**needed**)<br>HER: her_race (exists) / ride_naked (needed (variant)) | her_naked (**needed**) | — | heat_shimmer (**needed**) |
| S39 | beach_stop_bluehour (**needed**) | HER: her_race_helmet_off (needed (variant)) / talk_helmet_in_hand (**needed**)<br>HIM: him_race (exists) / straddle_stopped (**needed**) | superbike (exists)<br>her_naked (**needed**) | helmet_gold_her (exists) | — |
| S40 | beach_stop_bluehour (**needed**) | HER: her_race_helmet_off (needed (variant)) / arms_crossed (exists)<br>HIM: him_race (exists) / straddle_stopped (**needed**) | — | helmet_full_him (exists) | — |
| S41 | beach_stop_bluehour (**needed**) | HIM: him_race (exists) / rev_throttle (**needed**) | superbike (exists) | — | glitch_clip (**needed**) |
| S42 | beach_stop_bluehour (**needed**) | HER: her_race_helmet_off (needed (variant)) / hug_pair (**needed**)<br>HIM: him_race (exists) / hug_pair (**needed**) | — | — | silence_gold (**needed**) |
| S43 **V8** | underwater (exists) | HER: her_race_helmet_off (needed (variant)) / float_pair (**needed**)<br>HIM: him_race (exists) / float_pair (**needed**) | — | — | — |
| S44 | beach_stop_bluehour (**needed**) | HIM: him_race (exists) / fingertips_release (**needed**)<br>HER: her_race_helmet_off (needed (variant)) / hug_pair (**needed**) | — | — | — |
| S45 | beach_stop_bluehour (**needed**) | HER: her_race (exists) / ride_naked (needed (variant))<br>HIM: him_race (exists) / straddle_stopped (**needed**) | her_naked (**needed**)<br>superbike (exists) | — | — |
| S46 | boulevard_night (**needed**) | HIM: him_race (exists) / ride_sport_angry (needed (variant)) | superbike (exists) | — | glitch_clip (**needed**) |
| S47 **V9** | moth_lot (exists) | MOTH: moth_burning (needed (variant)) / wings_burn_fall (**needed**) | — | — | moth_dust (**needed**) |
| S48 | crash_site_night (needed (variant)) | HIM: him_race (exists) / crash_tumble (**needed**) | wreck (exists) | — | glass_shards (**needed**) |
| S49 | void_black (exists) | — | — | — | flat_line (**needed**) |
| S50 **V10** | hospital_room (exists) | HIM: him_injured (**needed**) / sit_bed (**needed**) | — | hospital_bed (exists)<br>wing_stubs_burnt (**needed**) | — |
| S51 | room_grey_rain (needed (variant)) | HIM: him_injured (**needed**) / clean_sweep (**needed**) | — | cig_pack_ashtray (**needed**) | flat_line (**needed**) |
| S52 | garage (exists) | HIM: him_injured (**needed**) / pull_door_down (**needed**) | wreck_sheeted (exists) | dust_sheet (exists)<br>garage_door (**needed**) | — |
| S53 | room_grey_rain (needed (variant)) | HIM: him_injured (**needed**) / sit_still (**needed**) | — | — | flat_line (**needed**) |
| S54 | room_grey_rain (needed (variant)) | HIM: him_injured (**needed**) / sit_still (**needed**) | — | wall_clock (**needed**) | ember_bars (**needed**) |
| S55 **V11** | bathroom_mirror (**needed**) | HIM: him_home (**needed**) / unwrap_bandage (**needed**) | — | — | ember_bars (**needed**) |
| S56 | city_day_walk (**needed**) | HIM: him_home (**needed**) / walk (**needed**)<br>X: kid_bicycle (**needed**) / stand (exists)<br>X: cafe_worker (**needed**) / stand (exists) | bicycle (**needed**) | — | ember_bars (**needed**) |
| S57 **V12** | city_day_walk (**needed**) | HIM: him_home (**needed**) / walk (**needed**) | — | — | shadow_wings (**needed**) |
| S58 | garage_exterior_day (**needed**) | HIM: him_home (**needed**) / stop_look (**needed**) | wreck_sheeted (exists) | garage_door (**needed**)<br>key_charm_2 (**needed**)<br>bike_key (**needed**) | — |
| S59 | garage (exists) | HIM: him_home (**needed**) / kneel_work (**needed**) | rebuild_partial (**needed**) | mirror_part (exists)<br>bike_parts (**needed**) | ember_bars (**needed**) |
| S60 | garage (exists) | HIM: him_home (**needed**) / kneel_work (**needed**) | rebuild_partial (**needed**) | exhaust_quiet (exists)<br>wrench (exists) | ember_bars (**needed**) |
| S61 | garage (exists) | HIM: him_home (**needed**) / kneel_work (**needed**) | rebuild_partial (**needed**) | — | ember_bars (**needed**) |
| S62 | garage (exists) | HIM: him_home (**needed**) / kneel_work (**needed**) | rebuild_partial (**needed**) | wrench (exists)<br>bike_parts (**needed**) | ember_bars (**needed**) |
| S63 | garage_dawn (needed (variant)) | HIM: him_worn (exists) / pull_sheet (**needed**) | rebuild (**needed**) | dust_sheet (exists) | — |
| S64 | garage_dawn (needed (variant)) | HIM: him_worn (exists) / touch_charm (**needed**) | rebuild (**needed**) | key_charm_3 (**needed**)<br>bike_key (**needed**) | — |
| S65 | garage_dawn (needed (variant)) | HIM: him_worn (exists) / ride_rebuild (needed (variant)) | rebuild (**needed**) | key_charm_3 (**needed**)<br>bike_key (**needed**)<br>exhaust_quiet (exists)<br>helmet_open_him (exists) | ember_bars (**needed**) |
| S66 | causeway_dawn (needed (variant)) | HIM: him_worn (exists) / ride_rebuild (needed (variant)) | rebuild (**needed**) | lamp_post_bent (exists)<br>helmet_open_him (exists) | — |
| S67 | freeway_dawn (exists) | HIM: him_worn (exists) / ride_rebuild (needed (variant)) | rebuild (**needed**) | helmet_open_him (exists)<br>key_charm_3 (**needed**) | — |
| S70 | freeway_dawn (exists) | HIM: him_worn (exists) / ride_rebuild (needed (variant)) | rebuild (**needed**) | helmet_open_him (exists) | lens_fisheye (**needed**) |
| S68 **V13** | freeway_dawn (exists) | HIM: him_worn (exists) / ride_rebuild (needed (variant)) | rebuild (**needed**) | key_charm_3 (**needed**)<br>moth_small (**needed**) | sun_matchcut (**needed**) |
| S69 | freeway_dawn (exists) | HIM: him_worn (exists) / ride_rebuild (needed (variant)) | rebuild (**needed**) | moth_small (**needed**) | sun_matchcut (**needed**) |

## Exists but not used by any shot

`city_dusk`, `room_morning`, `handlebar_switch`
