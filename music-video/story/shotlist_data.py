"""LAST LIGHT — shot list v3 (single source of truth).

SHOTLIST.md, ASSET_REQUESTS.md and the storyboard are all generated from this file:
    python3 story/gen_docs.py              # -> SHOTLIST.md, ASSET_REQUESTS.md
    python3 story/storyboard/make_storyboard.py

Timing is in BARS (4/4). The song is not chosen yet, so we use a temp grid of
96 BPM = 2.5 s per bar. 78 bars = 3:15. Retime by changing BPM once the track exists.
"""

BPM = 96
SEC_PER_BAR = 4 * 60 / BPM  # 2.5

# --------------------------------------------------------------------------------------
# Acts: (key, title, bible beat #, visualiser state)
ACTS = [
    ("A1", "Vibing", 1, "Busy but in sync: loud, cyan/magenta, every light on the beat."),
    ("A2", "The glimpse", 2, "One-beat drop-out: silence and a single gold line."),
    ("A3", "Shared road", 3, "Two waveforms (his ember, her gold) slowly sync. Palette warms."),
    ("A4", "It's love", 4, "Breathing point: half the layers. Gold creeps into his solo world."),
    ("A5", "Running → limerence", 5, "Volume up, her wave muted, then full cacophony: red-pink peaks, glitch."),
    ("A6", "She pulls away", 6, "Two waves drift out of phase. Her gold cools in S37, not before."),
    ("A7", "Confrontation and the last hug", 7, "His rev drowns his voice. Hug: ~3 s true silence + warm gold, then slams back."),
    ("A8", "Anger and crash", 8, "Red-pink clipping into white (never gold, never ember), then hard silence."),
    ("A9", "Lowest point", 9, "Dead visualiser: grey, still, one flat line."),
    ("A10", "Slow rise", 10, "Rebuilt one ember bar at a time, from HIS sounds only."),
    ("A11", "Letting go and riding", 11, "Full and clean: one tempo, one clear line, no clipping."),
]

# --------------------------------------------------------------------------------------
# Asset inventory. status: exists | variant (small change to an existing asset) | needed
# owner: CHAR = characters session (hero.py / characters.py)
#        ENV  = environments + non-living assets session (locations, bikes, props)
#        COMP = compositing / FX / visualiser pass (unassigned yet — see DIRECTOR_LOG)
ASSETS = {
    # ---------------- locations (ENV) ----------------
    "city_dusk": ("Location", "ENV", "exists", "Beach city at dusk, palms, skyline on the sand."),
    "city_night_aerial": ("Location", "ENV", "variant", "city_dusk at full night, high aerial over the sea, EQ-bar skyline, ocean road as a lit line."),
    "causeway_night": ("Location", "ENV", "exists", "Causeway at night over black water."),
    "causeway_fork_high": ("Location", "ENV", "variant", "causeway_night from high above, a fork where one road peels away inland."),
    "causeway_dawn": ("Location", "ENV", "variant", "causeway_night relit for dawn (peach sky, pale water). Bent lamp post in the same place."),
    "ocean_road_night": ("Location", "ENV", "exists", "Palm-lined ocean road, skyline, waveform lane lines."),
    "beach_pulloff_night": ("Location", "ENV", "variant", "ocean_road_night pull-off: sand edge, lifeguard tower silhouette, two bikes parked. Key-charm scene."),
    "beach_stop_bluehour": ("Location", "ENV", "needed", "Beach road stop at blue hour: low sea wall, sand, the skyline far behind. Confrontation + hug."),
    "beach_road_golden": ("Location", "ENV", "needed", "Ocean road at GOLDEN HOUR (user, round 5): sun low and partly behind the skyline, long warm light, sea glittering, palms as dark shapes, warm 35mm film (moodboard 02). Pillion ride."),
    "boulevard_night": ("Location", "ENV", "needed", "Wide neon boulevard with traffic, art-deco blocks. Billboard layer (abstract, no text) for the limerence variant."),
    "intersection_night": ("Location", "ENV", "needed", "Empty crossing at a red light, one traffic light, wet asphalt."),
    "race_strip_night": ("Location", "ENV", "needed", "Street-race strip under a freeway overpass by the port: sodium lights, chain fence, smoke."),
    "crash_site_night": ("Location", "ENV", "variant", "boulevard_night end: kerb, shattered neon sign. Background for the shard galaxy."),
    "neon_street": ("Location", "ENV", "exists", "Neon pedestrian street (flagged weak in ASSETS.md — upgrade)."),
    "petrol_station_3am": ("Location", "ENV", "exists", "Petrol station canopy at 3am."),
    "room_red_blinds": ("Location", "ENV", "exists", "His room, red light through blinds."),
    "room_grey_rain": ("Location", "ENV", "variant", "Same room, lights off, grey-blue, rain on the window, a wall clock. Lowest point + first rise beat."),
    "room_morning": ("Location", "ENV", "exists", "Same room, morning, blinds open."),
    "bathroom_mirror": ("Location", "ENV", "needed", "Small bathroom, one mirror, one bare bulb. V11."),
    "hospital_room": ("Location", "ENV", "exists", "White hospital room."),
    "city_day_walk": ("Location", "ENV", "needed", "Pastel art-deco sidewalk by day, cafecito window, lifeguard tower and sea at the end of the street, a plain wall for the shadow (V12)."),
    "garage": ("Location", "ENV", "exists", "His garage interior, one bulb."),
    "garage_exterior_day": ("Location", "ENV", "needed", "Garage from the street, roll door half up, the sheeted wreck visible inside."),
    "garage_dawn": ("Location", "ENV", "variant", "garage interior with the door open to a dawn street; long light across the floor."),
    "freeway_dawn": ("Location", "ENV", "exists", "Empty freeway to the horizon, first edge of the sun = the charm's curve."),
    "moth_lot": ("Location", "ENV", "exists", "Dark empty lot; ONE pale spotlight raking in from off frame left at head height (round 14: the flame is gone)."),
    "underwater": ("Location", "ENV", "exists", "Dark teal water, neon signs as jellyfish."),
    "sky_road": ("Location", "ENV", "exists", "Their road climbing into the stars."),
    "asphalt_mirage": ("Location", "ENV", "variant", "ocean_road_night at dusk, hot-asphalt heat shimmer on the road ahead. V7."),
    "visor_insert": ("Location", "COMP", "needed", "Inside / on his visor: a curved reflection plate used for every visor ECU."),
    "void_black": ("Location", "COMP", "exists", "Pure black frame."),

    # ---------------- characters / outfits (CHAR) ----------------
    "HIM:him_race": ("Outfit", "CHAR", "exists", "Black-and-red race leather, full-face helmet."),
    "HIM:him_injured": ("Outfit", "CHAR", "needed", "Plain T-shirt, arm sling, head bandage (real, clinical — not the moth wrap)."),
    "HIM:him_home": ("Outfit", "CHAR", "needed", "Plain T-shirt and jeans, sling off, STUBBLE head variant (time cue)."),
    "HIM:him_worn": ("Outfit", "CHAR", "exists", "Worn tan jacket, open-face helmet, face seen."),
    "HER:her_race": ("Outfit", "CHAR", "exists", "Cream/orange race jacket with half-sun patch, mirror-gold visor."),
    "HER:her_race_helmet_off": ("Outfit", "CHAR", "variant", "her_race with helmet off: first full face reveal, hair loose in wind."),
    "HER:her_street": ("Outfit", "CHAR", "exists", "Black crop top, baggy jeans (day pillion, neon run)."),
    "MOTH:moth": ("Outfit", "CHAR", "exists", "Bandaged head with gold eye-glints, dusty wings, torn jacket, barefoot."),
    "MOTH:moth_crowd": ("Outfit", "CHAR", "needed", "Low-detail instanced copies of the moth man for the background crowd."),
    "MOTH:moth_burning": ("Outfit", "CHAR", "variant", "Moth man with wings on fire, then wing stubs."),
    "X:racers": ("Outfit", "CHAR", "needed", "2–3 faceless stranger racers, dark leathers, tinted visors. No logos."),
    "X:kid_bicycle": ("Outfit", "CHAR", "needed", "A kid on a bicycle (background, slow)."),
    "X:cafe_worker": ("Outfit", "CHAR", "needed", "Cafecito window worker, silhouette only."),

    # ---------------- poses (CHAR) ----------------
    "pose:stand": ("Pose", "CHAR", "exists", ""),
    "pose:arms_crossed": ("Pose", "CHAR", "exists", ""),
    "pose:ride_sport": ("Pose", "CHAR", "exists", ""),
    "pose:ride_rebuild": ("Pose", "CHAR", "variant", "Upright on the rebuilt naked bike, flat bars, relaxed elbows (was ride_cruiser)."),
    "pose:ride_naked": ("Pose", "CHAR", "variant", "Her on the naked bike: wide bars, slight forward lean, elbows soft, calm. (Was ride_bobber.)"),
    "pose:zombie": ("Pose", "CHAR", "exists", "Moth-man shuffle (needs a walk cycle, a frame behind the beat)."),
    "pose:sit_floor": ("Pose", "CHAR", "exists", ""),
    "pose:smoke": ("Pose", "CHAR", "exists", ""),
    "pose:ride_sport_angry": ("Pose", "CHAR", "variant", "ride_sport, lower, elbows out, head down."),
    "pose:ride_pillion": ("Pose", "CHAR", "needed", "Her behind him on the naked bike, arms round his waist, chin resting on his shoulder (ref 11)."),
    "pose:straddle_stopped": ("Pose", "CHAR", "needed", "Sitting on a stopped bike, one foot down."),
    "pose:sit_bike_waiting": ("Pose", "CHAR", "needed", "Her sitting side-saddle on the parked naked bike, one foot down, helmet on her knee or on the tank (ref 21)."),
    "pose:clip_charm": ("Pose", "CHAR", "needed", "Her fingers clipping the small charm onto his key ring in the ignition, casually, not looking at him."),
    "pose:run_handhold": ("Pose", "CHAR", "needed", "Pair: running hand in hand (run cycle), she pulls ahead."),
    "pose:look_mirror": ("Pose", "CHAR", "needed", "Head turned to the bike mirror, visor up a crack: eyes only."),
    "pose:visor_flip": ("Pose", "CHAR", "needed", "Hand snapping the visor up in panic."),
    "pose:rev_throttle": ("Pose", "CHAR", "needed", "Straddle_stopped + right wrist twisting the throttle."),
    "pose:talk_helmet_in_hand": ("Pose", "CHAR", "needed", "Her standing, helmet held at the hip, weight on one leg."),
    "pose:hug_pair": ("Pose", "CHAR", "needed", "She steps in and hugs him; his arms rise late."),
    "pose:fingertips_release": ("Pose", "CHAR", "needed", "His fingertips only on her back as she lets go."),
    "pose:float_pair": ("Pose", "CHAR", "needed", "V8: both floating underwater, then she drifts up."),
    "pose:reach_out": ("Pose", "CHAR", "needed", "One arm reaching forward off the bars (V7)."),
    "pose:crash_tumble": ("Pose", "CHAR", "needed", "Thrown body, frozen mid-air among shards."),
    "pose:wings_burn_fall": ("Pose", "CHAR", "needed", "Moth man falling backwards, wings burning."),
    "pose:sit_bed": ("Pose", "CHAR", "needed", "Sitting on the hospital bed edge, shoulders down."),
    "pose:clean_sweep": ("Pose", "CHAR", "needed", "One-armed (sling): crush a pack, sweep an ashtray into a bin."),
    "pose:pull_door_down": ("Pose", "CHAR", "needed", "Pulling a roll door down with the good arm."),
    "pose:sit_still": ("Pose", "CHAR", "needed", "Sitting on a chair/bed edge, still, listening."),
    "pose:unwrap_bandage": ("Pose", "CHAR", "needed", "V11: unwinding a head bandage at a mirror."),
    "pose:walk": ("Pose", "CHAR", "needed", "Slow walk cycle, hands loose."),
    "pose:stop_look": ("Pose", "CHAR", "needed", "Walk -> stop, head turned to the garage."),
    "pose:kneel_work": ("Pose", "CHAR", "needed", "Kneeling at the bike, hands working."),
    "pose:pull_sheet": ("Pose", "CHAR", "needed", "Pulling the dust sheet off in one move."),
    "pose:touch_charm": ("Pose", "CHAR", "needed", "Fingertips lifting the half-gone charm on the key, then letting it go."),

    # ---------------- bikes / vehicles (ENV) ----------------
    "bike:superbike": ("Bike", "ENV", "exists", "Red full-fairing superbike. Livery: our own 90s race-replica style (ref 21), red/white/black, NO sponsor marks. Model from blueprint B1/B1d: 2080 long, 1430 wheelbase, 1130 tall, 830 seat, 720 wide, 17\" wheels."),
    "bike:wreck": ("Bike", "ENV", "exists", "Wrecked superbike."),
    "bike:wreck_sheeted": ("Bike", "ENV", "exists", "Wreck under the dust sheet (props.sheet_over_bike), slipped corner shows the tank."),
    "bike:her_naked": ("Bike", "ENV", "needed", "HER bike (user, round 7): an edgy naked superbike in the spirit of a classic Italian naked roadster, but original and unbranded: NO fairing, exposed trellis frame painted GOLD (the only gold on a bike), muscular sculpted black tank, round single headlamp, short tail, upswept exhaust, wide bars. Matte black. Replaces the old bobber (that model can be retired). Model from blueprint B2/B2d: 2110 long, 1480 wheelbase, 1080 tall, 810 seat, 800 wide, 17\" wheels."),
    "bike:rebuild": ("Bike", "ENV", "needed", "THE SAME BIKE, REBUILT (user, round 10): his superbike after the crash, stripped into an upright NAKED street bike on the SAME platform: same aluminium twin-spar frame, same inline-four engine, same old red tank with its race-replica panels and the crash scratch, same wheels. Changes: fairing gone (no armour), one round headlamp, flat wide handlebars on risers (upright, calm riding position), short solo seat, quieter exhaust. Must read instantly as B1's bike, reborn. Replaces the rebuilt bike (B3 retired)."),
    "bike:rebuild_partial": ("Bike", "ENV", "needed", "Rebuild stages on a stand: bare frame, the fairing stacked against the wall, parts on the floor. NEVER the whole bike."),
    "bike:racer_bikes": ("Bike", "ENV", "variant", "2 stranger race bikes (superbike recolours, no logos)."),
    "bike:traffic": ("Bike", "ENV", "needed", "Generic background cars as light shapes and tail-lights. No brands."),
    "bike:bicycle": ("Bike", "ENV", "needed", "Kid's bicycle."),

    # ---------------- props (ENV) ----------------
    "helmet_full_him": ("Prop", "ENV", "exists", ""),
    "helmet_gold_her": ("Prop", "ENV", "exists", ""),
    "helmet_open_him": ("Prop", "ENV", "exists", ""),
    "key_charm_0": ("Prop", "ENV", "needed", "THE KEY CHARM (user, round 10), state 1 PRISTINE: a small cheap enamel charm in the half-sun-over-waves shape (from K18), gold enamel, on a ring clipped to his bike key. Ordinary, like something from a gift shop. From S18 until the crash."),
    "key_charm_2": ("Prop", "ENV", "needed", "State 2 BURNED BUT SAVED: enamel blistered and blackened on one side by the crash fire, the shape still readable."),
    "key_charm_3": ("Prop", "ENV", "needed", "State 3 HALF GONE: the burnt half of the enamel has chipped away, the top half of the gold sun remains, faded. Never removed."),
    "bike_key": ("Prop", "ENV", "needed", "His plain bike key, the same key in the superbike and in the rebuilt bike."),
    "cigarette": ("Prop", "ENV", "exists", ""),
    "cig_pack_ashtray": ("Prop", "ENV", "needed", "Unbranded crushed pack + full ashtray + bin."),
    "phone": ("Prop", "ENV", "exists", "Face-down. Needs a gold under-glow when it buzzes."),
    "handlebar_switch": ("Prop", "ENV", "needed", "Left switch-gear / volume rocker close-up, unbranded."),
    "gauge_cluster": ("Prop", "ENV", "needed", "Glowing digital dash seen over the bars in POV; tacho bar into the red. Graphic only, no numbers or text (refs 10, 14)."),
    "wrench": ("Prop", "ENV", "exists", ""),
    "mirror_part": ("Prop", "ENV", "exists", ""),
    "exhaust_quiet": ("Prop", "ENV", "exists", ""),
    "bike_parts": ("Prop", "ENV", "needed", "Bolts, frame tube, rag, stand: garage insert dressing."),
    "petrol_pump": ("Prop", "ENV", "exists", ""),
    "lamp_post": ("Prop", "ENV", "exists", ""),
    "lamp_post_bent": ("Prop", "ENV", "exists", "Marks the glimpse spot (rhyme B)."),
    "palm": ("Prop", "ENV", "exists", ""),
    "hospital_bed": ("Prop", "ENV", "exists", ""),
    "dust_sheet": ("Prop", "ENV", "exists", ""),
    "wing_stubs_burnt": ("Prop", "ENV", "needed", "Two charred moth-wing stubs on the hospital floor."),
    "wall_clock": ("Prop", "ENV", "needed", "Plain wall clock (its tick draws the 2nd ember bar)."),
    "garage_door": ("Prop", "ENV", "needed", "Roll-up garage door (part of garage_exterior_day / garage)."),
    "billboards": ("Prop", "ENV", "needed", "Abstract billboards: gold visor glint, half-sun shapes. NO text, NO logos."),
    "traffic_light": ("Prop", "ENV", "needed", "Single traffic light (red)."),
    "moth_small": ("Prop", "ENV", "needed", "One small real moth (V13), dusty grey-brown."),

    # ---------------- FX / visualiser (COMP) ----------------
    "club_night": ("Location", "ENV", "needed", "Club interior: blue haze, pink beam, star-flare lights, a crowd as soft blurred shapes (ref 13)."),
    "X:club_crowd": ("Outfit", "CHAR", "needed", "Low-detail crowd silhouettes (motion-blurred). One woman turns: one frame with a gold visor."),
    "pose:ride_arm_out": ("Pose", "CHAR", "needed", "Riding sat up, one arm out to the side, palm open (ref 16)."),
    "headphones_her": ("Prop", "ENV", "needed", "Her headphones worn round the neck (ref 21). Unbranded."),
    "fx:lens_fisheye": ("FX", "COMP", "needed", "360 stick-cam fish-eye lens: curved horizon, tank huge in the foreground (refs 15, 16)."),
    "fx:lens_flare": ("FX", "COMP", "needed", "Headlight / star flares and halation blooming into the lens (refs 11, 13)."),
    "fx:eq_city": ("FX", "COMP", "needed", "Buildings as EQ bars driven by audio."),
    "fx:waveform_road": ("FX", "COMP", "needed", "Lane lines as a scrolling waveform (one wave, or two syncing)."),
    "fx:gold_line": ("FX", "COMP", "needed", "Single gold line across frame on the drop-out."),
    "fx:comet": ("FX", "COMP", "needed", "V1 light streak writing the melody across the skyline."),
    "fx:spray_frozen": ("FX", "COMP", "needed", "V2 frozen sea-spray droplets with tiny reflections, one gold."),
    "fx:gold_flowers": ("FX", "COMP", "needed", "V4 flowers blooming on the visor, scattering petals."),
    "fx:moth_dust": ("FX", "COMP", "needed", "Ash / moth dust falling."),
    "fx:smoke_snakes": ("FX", "COMP", "needed", "V6 smoke curling into snakes."),
    "fx:glitch_clip": ("FX", "COMP", "needed", "Red-pink clipping, glitch tearing, off-beat strobes (flash-safe)."),
    "fx:heat_shimmer": ("FX", "COMP", "needed", "V7 mirage: her breaking into heat shimmer."),
    "fx:silence_gold": ("FX", "COMP", "needed", "Hug grade: everything drops out, warm gold wash."),
    "fx:glass_shards": ("FX", "COMP", "needed", "Crash: glass and neon shards hanging like a galaxy."),
    "fx:flat_line": ("FX", "COMP", "needed", "The dead visualiser: one flat line."),
    "fx:ember_bars": ("FX", "COMP", "needed", "Small ember-orange bars born from his sounds (breath, clock, rain, heartbeat)."),
    "fx:shadow_wings": ("FX", "COMP", "needed", "V12 shadow wings crumbling to dust."),
    "fx:sun_matchcut": ("FX", "COMP", "needed", "Charm curve -> sun edge match cut (same curve, same screen position)."),
    "fx:letterbox": ("FX", "COMP", "needed", "2.39 bars that open to full frame for vignettes."),
}

# --------------------------------------------------------------------------------------
# Shots. chars: "WHO:outfit|pose". sb = storyboard sketch recipe (see storyboard/make_storyboard.py).
S = []


def shot(id, act, bars, cam, action, loc, chars=(), bike=(), props=(), fx=(), v=None, note="", sb=""):
    S.append(dict(id=id, act=act, bars=bars, cam=cam, action=action, loc=loc, chars=list(chars),
                  bike=list(bike), props=list(props), fx=list(fx), v=v, note=note, sb=sb))


# ===== A1 VIBING (8 bars) =====
shot("S01", "A1", 2, "EWS · high · slow push over the sea",
     "Night. The beach city from above. Buildings pump like EQ bars. One headlight streaks along the ocean road.",
     "city_night_aerial", fx=["fx:eq_city", "fx:letterbox"], note="Establishing. Letterbox on.",
     sb="bg('night'); sea(.66); skyline(.62,eq=1); streak([(.1,.8),(.5,.74),(.95,.7)],CYAN); cam('push in')")
shot("S02", "A1", 1, "MS · stick-cam front · 360 fish-eye, low over the tank (ref 16)",
     "Front stick-cam: the tank fills the bottom of frame, he sits up and lets go with one hand, arm out to the city. Wild, free, a little reckless. Lane lines scroll as a waveform behind him.",
     "ocean_road_night", ["HIM:him_race|ride_arm_out"], ["bike:superbike"], ["helmet_full_him", "palm"], ["fx:waveform_road", "fx:lens_fisheye"],
     note="RHYME G (open): one arm out, loud. S70 closes it.", sb="bg('night'); skyline(.5,eq=1,dim=1); fisheye_front('sport',arm=1); tag('RHYME G')")
shot("S03", "A1", 1, "CU · helmet-cam · over the shoulder, 3/4 rear (ref 14)",
     "Over his shoulder: his iridescent-dark visor fills frame-right and reflects the city in cyan and magenta; the road and the digital dash run ahead. What he sees, all noise and joy.",
     "visor_insert", ["HIM:him_race|ride_sport"], props=["helmet_full_him", "gauge_cluster"], fx=["fx:eq_city"],
     sb="bg('night'); road(.35,.45); overshoulder('city')")
shot("S04", "A1", 1, "POV · over his dash · whip into traffic (ref 10)",
     "POV over his bars and glowing dash: he dives between car tail-lights down the neon boulevard. Tail-lights strobe on the beat.",
     "boulevard_night", ["HIM:him_race|ride_sport"], ["bike:superbike", "bike:traffic"], ["gauge_cluster"], ["fx:eq_city"],
     note="Flash test.", sb="bg('night'); skyline(.5,eq=1); road(.5,.5); taillights(8); povdash(); cam('whip')")
shot("S05", "A1", 1.5, "EWS · floating drift · FULL FRAME",
     "V1 THE COMET. He and the bike stretch into one streak of light that writes the melody across the skyline like a pen on staff lines.",
     "city_night_aerial", ["HIM:him_race|ride_sport"], ["bike:superbike"], fx=["fx:comet", "fx:eq_city"], v="V1",
     sb="bg('night'); skyline(.7,eq=1,dim=1); staff(.3); streak([(.05,.6),(.3,.35),(.55,.5),(.8,.3),(.98,.42)],CYAN,6)")
shot("S06", "A1", 1.5, "MWS · side profile · locked to the bike",
     "RHYME A (open). Pure profile: hunched forward, loud, the skyline sliding behind. Ember tail-light.",
     "ocean_road_night", ["HIM:him_race|ride_sport"], ["bike:superbike"], fx=["fx:eq_city"],
     note="Lock this framing; S67 copies it exactly.", sb="bg('night'); skyline(.6,eq=1); hz(.8); bike('sport',.5,.8,1.2); dot(.3,.72,EMBER); tag('RHYME A')")

# ===== A2 THE GLIMPSE (6 bars) =====
shot("S07", "A2", 1, "WS · eye level · static, bike passes through",
     "The causeway at night. He blasts across. A bent lamp post stands at frame-right: the spot.",
     "causeway_night", ["HIM:him_race|ride_sport"], ["bike:superbike"], ["lamp_post_bent", "lamp_post"],
     sb="bg('night'); skyline(.5,dim=1); sea(.6); causeway(.68,bent=.82); bike('sport',.35,.66,.5); speed(.35,.64)")
shot("S08", "A2", 1, "CU · his mirror",
     "In his mirror: a lone rider on a black naked bike, mirror-gold visor. A gold streak. The music cuts out.",
     "causeway_night", ["HER:her_race|ride_naked"], ["bike:her_naked"], ["mirror_part", "helmet_gold_her"], ["fx:gold_line"],
     sb="bg('night'); mirror(.5,.5,.3,'her')")
shot("S09", "A2", 1.5, "MS · floating · FULL FRAME",
     "V2 FROZEN SPRAY. Sea spray hangs in mid-air in total silence. In every droplet a tiny her. One droplet is gold. Time snaps back.",
     "causeway_night", fx=["fx:spray_frozen"], v="V2",
     sb="bg('night'); droplets(60); dot(.62,.45,GOLD,10)")
shot("S10", "A2", 1, "ECU · his visor",
     "In his visor's reflection she turns her head toward him: she noticed. One gold line across the dead-quiet visualiser.",
     "visor_insert", ["HIM:him_race|ride_sport", "HER:her_race|ride_naked"], props=["helmet_full_him"], fx=["fx:gold_line"],
     sb="bg('black'); visor(.5,.52,.42,'her'); hline(.52,GOLD)")
shot("S11", "A2", 1.5, "MWS · low · behind her · slow follow",
     "Her, from behind, riding at her own pace. His tail-light shrinks ahead. She does not chase.",
     "causeway_night", ["HER:her_race|ride_naked"], ["bike:her_naked"], ["helmet_gold_her"],
     sb="bg('night'); sea(.6); causeway(.68); bike_rear(.5,.8,1.0,GOLD,'her'); dot(.52,.6,EMBER,3)")

# ===== A3 SHARED ROAD (8 bars) =====
shot("S12", "A3", 1, "MS · stick-cam front on HER · fish-eye (ref 15)",
     "Another night. Front stick-cam on her naked bike: mirror-gold visor, calm, both hands on the bars. He drifts into the edge of frame alongside. One small nod. Two waveforms on the road.",
     "ocean_road_night", ["HIM:him_race|ride_sport", "HER:her_race|ride_naked"], ["bike:superbike", "bike:her_naked"], fx=["fx:waveform_road", "fx:lens_fisheye"],
     sb="bg('night'); skyline(.5,eq=1,dim=1); wave(.9,EMBER); wave(.94,GOLD); fisheye_front('bobber',who='her'); dot(.9,.62,EMBER,5)")
shot("S13", "A3", 1, "WS · high · drone follow",
     "They play between the palms: he shoots ahead and loops back; she keeps her own pace and he learns to match it. His ember tail-light and her gold one weave round each other.",
     "ocean_road_night", ["HIM:him_race|ride_sport", "HER:her_race|ride_naked"], ["bike:superbike", "bike:her_naked"], ["palm"], ["fx:waveform_road"],
     sb="bg('night'); road(.5,.35); palm(.12,.8,.4); palm(.9,.8,.45); weave()")
shot("S14", "A3", 1, "MS · 360 camera mounted on HER dash, facing back at the riders · fish-eye (user, round 10)",
     "Golden hour, later in the act (their first rides are always on two bikes; his superbike has no pillion seat). He rides HER naked bike; she sits behind him with her chin on his shoulder, arms round his waist, visor down. The camera on the dash looks straight back at them: bars and tank huge at the bottom, the two of them filling the middle, the low sun half hidden behind the skyline over their shoulders, flaring into the lens. Trust.",
     "beach_road_golden", ["HIM:him_race|ride_naked", "HER:her_street|ride_pillion"], ["bike:her_naked"], ["helmet_full_him", "helmet_gold_her"], ["fx:lens_flare", "fx:lens_fisheye"],
     note="RHYME H (open): sunset together → sunrise alone (S69). Sun partly hidden by the city here. Her helmet ON (face hidden).",
     sb="bg('golden'); sunset(.3,.4); skyline(.5,dim=1); fisheye_front('bobber',pillion=1)")
shot("S15", "A3", 1, "WS · locked off",
     "3am petrol station. Both bikes under the canopy, side by side. She sits on her naked bike; he leans on his. Plant this exact frame.",
     "petrol_station_3am", ["HIM:him_race|stand", "HER:her_race|sit_bike_waiting"], ["bike:superbike", "bike:her_naked"], ["petrol_pump", "headphones_her"],
     note="S24 repeats this frame with his space empty.", sb="bg('night'); canopy(); bike('sport',.35,.8,.55); bike('bobber',.62,.8,.55); fig(.28,.8,.5,'stand')")
shot("S16", "A3", 1, "MS · tracking · smeared motion",
     "They leave the bikes and run hand in hand through a neon street, teal and red blur (moodboard 03).",
     "neon_street", ["HIM:him_race|run_handhold", "HER:her_street|run_handhold"], fx=["fx:eq_city"],
     sb="bg('teal'); signs(); fig(.42,.82,.7,'run'); fig(.6,.82,.65,'run'); smear()")
shot("S17", "A3", 1.5, "WS → EWS · slow rise · FULL FRAME",
     "V3 ROAD TO THE SKY. Their road peels off the causeway and climbs like a ribbon; two bikes ride on stars over a sea of light.",
     "sky_road", ["HIM:him_race|ride_sport", "HER:her_race|ride_naked"], ["bike:superbike", "bike:her_naked"], v="V3",
     sb="bg('night'); stars(); sea(.75,light=1); ribbon(); dot(.62,.38,EMBER,4); dot(.66,.36,GOLD,4)")
shot("S18", "A3", 1.5, "INSERT CU → MS · static",
     "A night stop, engine ticking. Almost as a joke she clips a small cheap half-sun charm onto his key ring, right there in the ignition, and flicks it so it swings. She walks back to her bike before he can say anything.",
     "beach_pulloff_night", ["HER:her_race|clip_charm", "HIM:him_race|straddle_stopped"], ["bike:superbike"],
     ["key_charm_0", "bike_key"], note="Her one small sign. Charm state 1: pristine.",
     sb="bg('night'); tank(.5,.78,1.2,-1); charm(.5,.42,0); hand(.6,.35); tag('pristine')")

# ===== A4 IT'S LOVE (5 bars) =====
shot("S19", "A4", 1, "CU · ignition · static",
     "Alone at a red light, engine idling. The charm swings on his key, catches the red light and glows gold anyway.",
     "intersection_night", ["HIM:him_race|straddle_stopped"], ["bike:superbike"], ["key_charm_0", "bike_key", "traffic_light"],
     note="Half the visualiser layers: breathing point.", sb="bg('night'); dot(.85,.25,RED,12); charm(.45,.5,0)")
shot("S20", "A4", 1, "POV MWS · side mirror + empty lane",
     "The lane beside him is empty. A gold shop sign slides past where she would be.",
     "intersection_night", ["HIM:him_race|ride_sport"], ["bike:superbike"], fx=["fx:waveform_road"],
     sb="bg('night'); road(.5,.5); wave(.85,EMBER); box(.75,.4,.1,.06,GOLD); tag('empty lane')")
shot("S21", "A4", 1, "ECU · eyes in the helmet aperture (ref 20)",
     "He catches himself smiling in the mirror: only his eyes, framed by the helmet opening, one warm stripe of light across them. The smile reaches his eyes, then drops.",
     "intersection_night", ["HIM:him_race|look_mirror"], ["bike:superbike"], ["mirror_part", "helmet_full_him"],
     note="Face rule: his full face is not seen until V11.", sb="bg('black'); eyes_ecu()")
shot("S22", "A4", 2, "ECU → CU · inside the visor · FULL FRAME",
     "V4 HELMET GARDEN. Gold flowers quietly bloom over his reflection and fill the visor. He snaps it up in panic; petals scatter in the wind.",
     "visor_insert", ["HIM:him_race|visor_flip"], props=["helmet_full_him"], fx=["fx:gold_flowers"], v="V4",
     sb="bg('black'); visor(.5,.52,.42,'flowers'); petals(25)")

# ===== A5 RUNNING -> LIMERENCE (10 bars) =====
shot("S23", "A5", .5, "ECU · static",
     "His phone face-down on the nightstand, buzzing; a gold glow leaks round its edge. He doesn't turn it.",
     "room_red_blinds", props=["phone"], sb="bg('red'); blinds(); phone(.5,.68)")
shot("S24", "A5", 1, "WS · locked off · same frame as S15",
     "3am petrol station: her naked bike alone, an empty space beside it. She waits, helmet on her knee, then puts it on.",
     "petrol_station_3am", ["HER:her_race|sit_bike_waiting"], ["bike:her_naked"], ["petrol_pump", "helmet_gold_her"],
     note="What his absence costs her.", sb="bg('night'); canopy(); bike('bobber',.62,.8,.55); ghost(.35,.8); tag('empty')")
shot("S25", "A5", .5, "EWS · top-down",
     "At the causeway fork he swings onto the other road, away from the ocean road.",
     "causeway_fork_high", ["HIM:him_race|ride_sport"], ["bike:superbike"],
     sb="bg('night'); fork(); dot(.42,.55,EMBER,4)")
shot("S26", "A5", .5, "MS · handheld · flash, smeared crowd (ref 13)",
     "A loud club, blue haze and star flares. In the blur a woman turns to look: for one frame she has a gold visor, then she is a stranger. He turns the music in his head up.",
     "club_night", ["HIM:him_race|stand", "X:club_crowd|stand"], fx=["fx:glitch_clip", "fx:lens_flare"],
     note="Flash test. She is everywhere (limerence).", sb="bg('blue'); crowd(); dot(.5,.45,GOLD,9); starflare(5)")
shot("S27", "A5", 2, "WS · straight on · centred · FULL FRAME",
     "V5 THE MOTH MAN (the user's own design). A body drawn only in white line, the head wrapped in a pale cocoon, huge luna-green wings closed upright over his back. One spotlight rakes in from off frame left at his height and lands on him; he reaches both arms straight back up the beam, shuffling a frame behind the beat. Behind him, more of him, smaller, reaching for the same light. Moth dust falls; ash glows only inside the beam.",
     "moth_lot", ["MOTH:moth|zombie", "MOTH:moth_crowd|zombie"], fx=["fx:moth_dust"], v="V5",
     note="Round 14: user's painting adopted (cocoon head replaces bandages; no gold eye glints). Test: tests/v5_moth/hifi.",
     sb="bg('lot'); spot(.45,1.0); mothman(.42,.86,.8); mothman(.68,.78,.4); mothman(.82,.76,.3); ash(40)")
shot("S28", "A5", 1, "MS · tracking · FULL FRAME",
     "V6 SMOKE SNAKES. Smoke from his cigarette curls into snakes that wrap his arms and the bars and pull him faster.",
     "boulevard_night", ["HIM:him_race|ride_sport"], ["bike:superbike"], ["cigarette"], ["fx:smoke_snakes"], v="V6",
     sb="bg('red'); bike('sport',.5,.8,1.0); snakes()")
shot("S29", "A5", 1, "WS · low · handheld",
     "Street-race start under the overpass. Faceless strangers rev. He lights a cigarette under his open visor.",
     "race_strip_night", ["HIM:him_race|smoke", "X:racers|ride_sport"], ["bike:superbike", "bike:racer_bikes"], ["cigarette"], ["fx:glitch_clip"],
     note="Flash test.", sb="bg('red'); overpass(); bike('sport',.3,.82,.6); bike('sport',.7,.82,.6); dot(.33,.55,PINK,4)")
shot("S30", "A5", 1, "WS · handheld · fast push",
     "The boulevard, but every billboard shows a gold visor glint or a half-sun; every tail-light is gold. She is everywhere.",
     "boulevard_night", ["HIM:him_race|ride_sport"], ["bike:superbike", "bike:traffic"], ["billboards"], ["fx:glitch_clip"],
     sb="bg('night'); billboards(); road(.5,.6); taillights(10,GOLD); glitch(3)")
shot("S31", "A5", 1, "MS · static · silhouette",
     "His sleepless room, red blind-bars across him. He sits on the floor smoking; the backlit smoke glows gold (moodboard 05).",
     "room_red_blinds", ["HIM:him_race|sit_floor"], props=["cigarette"],
     sb="bg('red'); blinds(); fig(.5,.82,.6,'sit'); smoke(.55,.55,GOLD)")
shot("S32", "A5", 1, "ECU · his visor",
     "Full cacophony in his visor: glitch tearing, red-pink peaks, gold leaking into every light.",
     "visor_insert", ["HIM:him_race|ride_sport"], props=["helmet_full_him"], fx=["fx:glitch_clip"],
     note="Flash test.", sb="bg('black'); visor(.5,.52,.42,'noise'); glitch(6)")
shot("S33", "A5", .5, "CU · handheld",
     "Full throttle. Tacho needle into the red. Below the dash the charm whips on its ring, still pristine.",
     "boulevard_night", ["HIM:him_race|ride_sport"], ["bike:superbike"], ["gauge_cluster", "key_charm_0", "bike_key"],
     note="Charm still pristine: nothing changes it until the crash.", sb="bg('red'); gauge(.4,.5); charm(.72,.62,0)")

# ===== A6 SHE PULLS AWAY (5 bars) =====
shot("S34", "A6", 1, "MS two-shot · tracking",
     "Back on their road. He pulls alongside her, changed: visor open, lit cigarette.",
     "ocean_road_night", ["HIM:him_race|smoke", "HER:her_race|ride_naked"], ["bike:superbike", "bike:her_naked"], ["cigarette"],
     sb="bg('night'); skyline(.5,dim=1); bike('sport',.32,.8,.7); bike('bobber',.68,.8,.7); dot(.36,.52,PINK,3)")
shot("S35", "A6", 1, "ECU · her gold visor",
     "The red-pink cigarette tip reflected in her mirror-gold visor.",
     "ocean_road_night", ["HER:her_race|ride_naked"], props=["helmet_gold_her"],
     sb="bg('night'); visor(.5,.52,.42,'gold'); dot(.42,.5,PINK,6)")
shot("S36", "A6", 1, "POV · over his dash · handheld (ref 10)",
     "A stranger racer roars past. POV over his dash: he swings out past her gold tail-light and chases the stranger's red one.",
     "ocean_road_night", ["HIM:him_race|ride_sport", "HER:her_race|ride_naked", "X:racers|ride_sport"], ["bike:superbike", "bike:her_naked", "bike:racer_bikes"], ["gauge_cluster"],
     sb="bg('night'); road(.5,.45); bike_rear(.62,.62,.35,RED); bike_rear(.38,.7,.4,GOLD,'her'); povdash()")
shot("S37", "A6", 1, "MS · her hand · then MWS",
     "Her hand eases off the throttle. She drops back and lets him go. Her gold cools in this shot, and only here.",
     "ocean_road_night", ["HER:her_race|ride_naked"], ["bike:her_naked"], fx=["fx:waveform_road"],
     sb="bg('night'); hand(.4,.5); wave(.82,EMBER); wave(.86,GOLD,phase=2); tag('gold cools')")
shot("S38", "A6", 1, "MWS · his POV · FULL FRAME",
     "V7 MIRAGE. She rides ahead on hot asphalt. As he reaches for her she breaks into heat shimmer; only light on the road is left.",
     "asphalt_mirage", ["HIM:him_race|reach_out", "HER:her_race|ride_naked"], ["bike:her_naked"], fx=["fx:heat_shimmer"], v="V7",
     sb="bg('dusk'); road(.5,.5); shimmer(.5,.6); arm()")

# ===== A7 CONFRONTATION + HUG (6 bars) =====
shot("S39", "A7", 1, "WS · static",
     "Blue hour, the beach road. Both bikes stopped. She takes her helmet off: her face, for the first time. His visor stays down.",
     "beach_stop_bluehour", ["HER:her_race_helmet_off|talk_helmet_in_hand", "HIM:him_race|straddle_stopped"], ["bike:superbike", "bike:her_naked"], ["helmet_gold_her"],
     sb="bg('blue'); sea(.6); bike('sport',.35,.8,.55); bike('bobber',.7,.8,.5); fig(.58,.8,.5,'stand')")
shot("S40", "A7", 1, "MCU over her shoulder · static",
     "She asks for something real (no lip-sync; we stay on his visor). Arms crossed, then they drop. His closed visor reflects her, small.",
     "beach_stop_bluehour", ["HER:her_race_helmet_off|arms_crossed", "HIM:him_race|straddle_stopped"], props=["helmet_full_him"],
     sb="bg('blue'); visor(.55,.5,.38,'small'); shoulder(.15)")
shot("S41", "A7", .5, "CU · throttle hand",
     "RHYME C (open). He can't find words. He twists the throttle; the roar drowns his answer. The visualiser spikes over her silence.",
     "beach_stop_bluehour", ["HIM:him_race|rev_throttle"], ["bike:superbike"], fx=["fx:glitch_clip"],
     sb="bg('blue'); throttle(); glitch(3); tag('RHYME C')")
shot("S42", "A7", 1, "MS · profile · static",
     "She is quiet. Then she steps in and hugs him, one last time. Silence. Warm gold. His arms start to rise, late.",
     "beach_stop_bluehour", ["HER:her_race_helmet_off|hug_pair", "HIM:him_race|hug_pair"], fx=["fx:silence_gold"],
     note="True silence starts here (~3 s with the head of S43).", sb="bg('gold'); sea(.62); hug(.5,.82,.8)")
shot("S43", "A7", 1, "WS · floating · FULL FRAME",
     "V8 UNDERWATER. Sound goes deep and muffled. They float in dark teal, holding each other; neon signs drift like jellyfish. His arms close too late; she floats up toward the light.",
     "underwater", ["HER:her_race_helmet_off|float_pair", "HIM:him_race|float_pair"], v="V8",
     sb="bg('teal'); jelly(6); fig(.5,.6,.5,'float'); fig(.55,.35,.45,'float'); shafts()")
shot("S44", "A7", .5, "ECU · his fingertips on her back",
     "Real again: only his fingertips touch her back as she lets go. A few frames.",
     "beach_stop_bluehour", ["HIM:him_race|fingertips_release", "HER:her_race_helmet_off|hug_pair"],
     note="Not empty air: fingertips (Round 3 note 4).", sb="bg('gold'); jacket(); fingers()")
shot("S45", "A7", 1, "MWS · from behind her · night flash",
     "Noise slams back. She rides away, seen from behind, hair in the wind, a red blur passing (moodboard 09). He stays, visor down.",
     "beach_stop_bluehour", ["HER:her_race|ride_naked", "HIM:him_race|straddle_stopped"], ["bike:her_naked", "bike:superbike"],
     sb="bg('blue'); road(.5,.5); bike_rear(.5,.62,.45,GOLD,'her'); fig(.15,.85,.6,'stand'); streak([(.0,.7),(1,.66)],PINK,3)")

# ===== A8 ANGER + CRASH (3 bars) =====
shot("S46", "A8", .5, "MS · handheld · Dutch",
     "He rides angry. The visualiser clips everywhere: toxic red-pink burning out to white.",
     "boulevard_night", ["HIM:him_race|ride_sport_angry"], ["bike:superbike"], fx=["fx:glitch_clip"],
     note="Flash test. No saturated red flashing.", sb="bg('red'); bike('sport',.5,.78,1.0,dutch=1); glitch(8)")
shot("S47", "A8", 1, "MS → CU · straight on · FULL FRAME",
     "V9 THE WINGS BURN. The moth man reaches the light. It flares white-hot; his wings scorch brown from the edges in, crumble to dust, and he falls backwards…",
     "moth_lot", ["MOTH:moth_burning|wings_burn_fall"], fx=["fx:moth_dust"], v="V9",
     note="Match-cut on his fall into S48.", sb="bg('lot'); spot(.45,1.6); mothman(.5,.84,.8,burn=1)")
shot("S48", "A8", .5, "WS · frozen time",
     "…into the real crash: glass and neon shards hang in the air like a galaxy around his thrown body, then white.",
     "crash_site_night", ["HIM:him_race|crash_tumble"], ["bike:wreck"], fx=["fx:glass_shards"],
     sb="bg('black'); shards(80); fig(.5,.5,.5,'tumble')")
shot("S49", "A8", 1, "Black · one flat line",
     "Hard cut to silence. Black. One flat line.", "void_black", fx=["fx:flat_line"],
     sb="bg('black'); hline(.5,GREY)")

# ===== A9 LOWEST (7 bars) =====
shot("S50", "A9", 2, "MS · locked off · FULL FRAME",
     "V10 THE REAL BANDAGES. White hospital room. He sits on the bed edge, real bandages on his arm and head. On the floor, two burnt wing stubs.",
     "hospital_room", ["HIM:him_injured|sit_bed"], props=["hospital_bed", "wing_stubs_burnt"], v="V10",
     note="Head bandage covers his face partly: face rule still holds.", sb="bg('hospital'); bed(.5,.75); fig(.5,.72,.55,'sit'); stubs(.3,.9)")
shot("S51", "A9", 2, "WS · locked off",
     "His room, grey. Arm in a sling, he crushes the cigarette pack, sweeps the ashtray into the bin. He clears the room.",
     "room_grey_rain", ["HIM:him_injured|clean_sweep"], props=["cig_pack_ashtray"], fx=["fx:flat_line"],
     sb="bg('grey'); window(.7,.4); fig(.4,.82,.6,'stand'); box(.25,.84,.08,.05,GREY)")
shot("S52", "A9", 1.5, "WS · locked off · from inside the garage",
     "The wrecked sport bike under a sheet. He pulls the roll door down. The street light shrinks to a line.",
     "garage", ["HIM:him_injured|pull_door_down"], ["bike:wreck_sheeted"], ["dust_sheet", "garage_door"],
     sb="bg('garage'); sheet(.4,.8); door(.25); fig(.82,.82,.55,'stand')")
shot("S53", "A9", 1.5, "Black → flat line · hold",
     "He leaves biking. Silence. The flat line holds a beat longer than is comfortable.",
     "room_grey_rain", ["HIM:him_injured|sit_still"], fx=["fx:flat_line"], note="Built silence (see open question 1).",
     sb="bg('grey'); fig(.5,.82,.55,'sit'); hline(.3,GREY)")

# ===== A10 SLOW RISE (12 bars) =====
shot("S54", "A10", 1.5, "MS · locked off",
     "The grey room, silence. His breath draws one faint ember bar. The clock's tick draws a second. Rain on the window, a third. He notices.",
     "room_grey_rain", ["HIM:him_injured|sit_still"], props=["wall_clock"], fx=["fx:ember_bars"],
     sb="bg('grey'); window(.75,.38); clock(.25,.3); fig(.5,.82,.55,'sit'); bars(3)")
shot("S55", "A10", 1.5, "MCU · mirror · locked off · FULL FRAME",
     "V11 UNWRAPPING. At the mirror he unwinds the bandage from his face, layer after layer. Each layer that falls lights one ember bar. Underneath: his own tired, real face, seen for the first time in the film.",
     "bathroom_mirror", ["HIM:him_home|unwrap_bandage"], fx=["fx:ember_bars"], v="V11",
     note="FIRST full view of his face.", sb="bg('grey'); mirror(.5,.45,.3,'face'); bars(4)")
shot("S56", "A10", 2.5, "WS · locked off · he walks through frame",
     "Daylight, a new season. Sling off, stubble. He walks the road he used to race. At walking speed the city redraws one building at a time: a cafecito window, a lifeguard tower, a kid on a bicycle, a dog, the sky.",
     "city_day_walk", ["HIM:him_home|walk", "X:kid_bicycle|stand", "X:cafe_worker|stand"], ["bike:bicycle"], fx=["fx:ember_bars"],
     note="Buildings return as soft, slow bars.", sb="bg('day'); skyline(.55,eq=1,soft=1); tower(.85,.6); fig(.4,.85,.6,'walk'); bars(5)")
shot("S57", "A10", 1, "WS · locked off · FULL FRAME",
     "V12 NO NEW WINGS. His shadow on a sunlit wall grows moth wings; they crumble to dust. He keeps walking, on his own feet.",
     "city_day_walk", ["HIM:him_home|walk"], fx=["fx:shadow_wings"], v="V12",
     sb="bg('day'); shadowwings(.5,.6); fig(.3,.85,.55,'walk')")
shot("S58", "A10", 1, "MWS · static",
     "He passes his garage. The door is half up, the sheet has slipped: the wreck's ignition, his key still in it, the scorched charm hanging below. He stops. Then goes in.",
     "garage_exterior_day", ["HIM:him_home|stop_look"], ["bike:wreck_sheeted"], ["garage_door", "key_charm_2", "bike_key"],
     note="The turn. Charm state 2: burned but saved.", sb="bg('day'); door(.55,half=1); sheet(.6,.85,peek=1); fig(.2,.85,.6,'stand')")
shot("S59", "A10", 1, "INSERT · ECU · static",
     "Mirror: he wipes it clean. He can look back now without staring.",
     "garage", ["HIM:him_home|kneel_work"], ["bike:rebuild_partial"], ["mirror_part", "bike_parts"], ["fx:ember_bars"],
     sb="bg('garage'); mirror(.5,.5,.28,'clean'); hand(.62,.48); bars(6)")
shot("S60", "A10", 1, "INSERT · ECU · static",
     "Exhaust: he fits a quieter one. He doesn't need to be loud.",
     "garage", ["HIM:him_home|kneel_work"], ["bike:rebuild_partial"], ["exhaust_quiet", "wrench"], ["fx:ember_bars"],
     sb="bg('garage'); pipe(); hand(.7,.55); bars(7)")
shot("S61", "A10", 1, "INSERT · CU · static",
     "Tank: he lifts the old red tank, scratch and all, back onto the same frame, now stripped of its fairing. Same bike, new body.",
     "garage", ["HIM:him_home|kneel_work"], ["bike:rebuild_partial"], [], ["fx:ember_bars"],
     note="Parts and hands only — never the whole bike.", sb="bg('garage'); tank(.5,.5,1.0,-2); hand(.3,.6); hand(.7,.6); bars(8)")
shot("S62", "A10", 1.5, "ECU → CU · slow push",
     "The last bolt. We hear his heartbeat; it becomes the kick drum. The whole ember spectrum comes back on HIS tempo. Bridge into the final chorus.",
     "garage", ["HIM:him_home|kneel_work"], ["bike:rebuild_partial"], ["wrench", "bike_parts"], ["fx:ember_bars"],
     sb="bg('garage'); wrench(); bars(14)")

# ===== A11 LET GO (8 bars) =====
shot("S63", "A11", 1.5, "WS · low · static",
     "Dawn light through the open door. He pulls the sheet off: his bike, rebuilt and whole for the first time. The same red tank and frame, the fairing gone, one round headlamp, flat bars. Same bike, no armour.",
     "garage_dawn", ["HIM:him_worn|pull_sheet"], ["bike:rebuild"], ["dust_sheet"],
     sb="bg('garage'); dawnlight(); bike('cruiser',.5,.82,1.0); sheetfly()")
shot("S64", "A11", 1, "ECU · the key · static",
     "RHYME D. His key, the same key. The charm is half gone: the burnt half has chipped away, the top half of the sun is still there, faded. He lifts it on one finger, looks, and lets it swing. He does not take it off.",
     "garage_dawn", ["HIM:him_worn|touch_charm"], ["bike:rebuild"], ["key_charm_3", "bike_key"],
     note="Charm state 3: half gone, still part of him.", sb="bg('garage'); charm(.5,.5,3,2.2); hand(.62,.36); tag('RHYME D')")
shot("S65", "A11", .5, "CU · ignition · static",
     "RHYME C (close). He turns the same key in the rebuilt bike. The half charm swings; the engine wakes, deep and calm, like breathing, and becomes the beat.",
     "garage_dawn", ["HIM:him_worn|ride_rebuild"], ["bike:rebuild"], ["key_charm_3", "bike_key", "exhaust_quiet", "helmet_open_him"], ["fx:ember_bars"],
     note="The thing she gave him starts his new life.", sb="bg('garage'); charm(.45,.5,3,1.4); breath(); tag('RHYME C')")
shot("S66", "A11", 1, "WS · eye level · static, he passes",
     "RHYME B. Dawn on the causeway. He rides past the bent lamp post, the spot where he first saw her. A glance at his mirror: clean, empty.",
     "causeway_dawn", ["HIM:him_worn|ride_rebuild"], ["bike:rebuild"], ["lamp_post_bent", "helmet_open_him"],
     sb="bg('dawn'); sea(.6,day=1); causeway(.68,bent=.82); bike('cruiser',.45,.66,.5); tag('RHYME B')")
shot("S67", "A11", 1, "MWS · side profile · same framing as S06",
     "RHYME A (close). The same bike, the same frame as S06: no fairing now, upright on flat bars, calm, clean, the half charm swinging under the bars.",
     "freeway_dawn", ["HIM:him_worn|ride_rebuild"], ["bike:rebuild"], ["helmet_open_him", "key_charm_3"],
     sb="bg('dawn'); hz(.8); bike('cruiser',.5,.8,1.2); dot(.3,.72,EMBER); tag('RHYME A')")
shot("S68", "A11", 1, "ECU · the charm · FULL FRAME",
     "V13 LET IT FLY. A small dusty moth lands on the half charm swinging from the key. Its surviving curve fills the frame…",
     "freeway_dawn", ["HIM:him_worn|ride_rebuild"], ["bike:rebuild"], ["key_charm_3", "moth_small"], ["fx:sun_matchcut"], v="V13",
     note="Match-cut: the charm's curve sits exactly where the sun will rise in S69.", sb="bg('dawn'); charm(.5,.62,3,3.2); moth(.5,.42)")
shot("S69", "A11", 1, "EWS · straight down the freeway · static",
     "…and becomes the first edge of the rising sun, same curve, same place. The moth lifts off and flies toward it. He sees it, and does not speed up.",
     "freeway_dawn", ["HIM:him_worn|ride_rebuild"], ["bike:rebuild"], ["moth_small"], ["fx:sun_matchcut"],
     note="The gold glint: never a vehicle, never her.", sb="bg('dawn'); sunedge(.5,.5); road(.5,.5); bike_rear(.5,.82,.5); moth(.55,.4,.4)")
shot("S70", "A11", .5, "MCU · stick-cam front · fish-eye, slow push (ref 16, closed)",
     "RHYME G (close). The same front stick-cam as S02, now on the rebuilt bike at dawn: open-face helmet, his calm face, both hands on the bars. A small smile.",
     "freeway_dawn", ["HIM:him_worn|ride_rebuild"], ["bike:rebuild"], ["helmet_open_him"], ["fx:lens_fisheye"],
     sb="bg('dawn'); fisheye_front('cruiser',face=1); tag('RHYME G')")
shot("S71", "A11", .5, "Full frame · one clean line",
     "One clean ember line on his tempo. Title.", "void_black", fx=["fx:flat_line"],
     note="Only on-screen text: the title card.", sb="bg('black'); hline(.5,EMBER,clean=1)")


# =====================================================================================
# Round 12 — pacing, camera and grade from the Weeknd video study
# (reports/Weeknd top videos visual study.md). Song not chosen yet: the section map is
# provisional and is retimed once the track exists.
# =====================================================================================
ACT_INFO = {
    # act: (song section, pacing rule, camera rule, grade)
    "A1": ("Cold open + intro", "Open on the aftermath: one held image 1 bar, no music. Then intro rides of 1–1.5 bars.",
           "Locked or very slow push for the cold open; smooth side tracking after.",
           "Night. Black point ~3% soft toe; shadows cool (hue ~200°, chroma 3–5%); accents cyan/magenta city + his ember tail-light; halation 0.25."),
    "A2": ("Verse 1", "2–4 bars per shot where possible; the drop-out (S08–S10) is the exception.",
           "Smooth tracking beside the rider; one long ride shot (S07, 2 bars).",
           "Night, deeper blacks (~2%); her gold is the ONLY warm saturated hue; halation 0.2."),
    "A3": ("Chorus 1 (joy)", "½–1 bar montage, ~1 s per ride shot; vignette V3 may hold 1.5.",
           "Parallax and slight shake; alternate low/high angles; first drop = hard size change ECU→wide (S11→S12).",
           "Warmest act: gold + peach; golden hour in S14 (lift +0.03, softer highlights, bloom 0.3)."),
    "A4": ("Pre-chorus", "1–2 bars; framing tightens shot by shot.",
           "Slow push-ins (S19–S21); the eyes-only ECU reflects the key.",
           "Half the layers; near-black with one gold point per frame; halation 0.15."),
    "A5": ("Chorus 2 (the same chorus, now obsession)", "½–1 bar; vignette S27 may hold 2.",
           "Least comfortable camera so far: handheld, low/high alternation, parallax; drop = ECU phone → WS petrol station on the downbeat.",
           "Counterfeit hue = HOT MAGENTA-PINK (~330°), never his signature red; blacks crushed to ~2%; halation 0.35; gold leaks into lights."),
    "A6": ("Verse 2", "One long side-ride (S34, 2 bars), then ½–1 bar cuts.",
           "Long smooth tracking, then handheld when he cuts across her.",
           "Night; her gold desaturates (−30%) in S37 and stays cooled."),
    "A7": ("Pre-chorus 2 → drop-out", "1-bar shots; the hug is a held drop-out (~3 s of silence).",
           "Locked off; profile and over-shoulder; no shake.",
           "Blue hour: lift +0.04, low contrast; the hug = warm gold wash; no hard key except his headlight."),
    "A8": ("Bridge → THE EVENT", "¼–½ bar flurry (S46–S47), then THE EVENT held 2 bars (S48), then black.",
           "Least stable camera in the film; one slowed 'hallucination' beat; matte flickers 2.39↔16:9; the event is wide, locked and still.",
           "Magenta-pink clipping into white (never gold, never ember); flash-safe: ≤3 full-screen flashes per second."),
    "A9": ("Breakdown (silence)", "Holds of 1–2 bars, locked off.",
           "Locked off, symmetric, no camera move at all.",
           "The film's ONE near-monochrome turn: grey-blue, saturation −70%, lifted milky blacks (+0.05)."),
    "A10": ("Build", "1–2 bars; inserts of 1 bar; each fix adds a bar of colour.",
            "Locked inserts; slow push on the last bolt.",
            "Colour returns bar by bar: ember amber only, from grey; blacks deepen back to ~3%."),
    "A11": ("Final chorus → Outro", "Final chorus 1-bar rides, then ONE outro hold of 4 bars to the last note (S69).",
            "Clean tracking; symmetric hero frame for the outro and title.",
            "Dawn: pale blue → peach; the only gold is the sun's edge; soft highlight roll-off; halation 0.2; grain stays."),
}

# Lighting rule: each shot has one motivated hard key from an object in the story (report).
KEY_LIGHT = {
    "S00": "low dawn sun catching the half charm", "S01": "the single headlight on the ocean road; city glow",
    "S02": "overhead sodium lamps sweeping past; cyan city rim", "S03": "the city's neon in his visor",
    "S04": "red tail-lights ahead; dash glow from below", "S05": "the comet streak itself",
    "S06": "his ember tail-light; lamps sweeping across", "S07": "the causeway lamp row",
    "S08": "her gold tail-light in the mirror (only key)", "S09": "the one gold droplet; all else dim",
    "S10": "the gold line across his visor", "S11": "her gold tail-light, pushed into ECU",
    "S12": "her dash glow; city in her gold visor", "S13": "their two tail-lights, ember and gold",
    "S14": "low sun behind the skyline (backlight)", "S15": "canopy fluorescent overhead",
    "S16": "neon signs smearing past", "S17": "the sea of light below them",
    "S18": "warm streetlight from the left on the charm", "S19": "the red traffic light on the charm",
    "S20": "a gold shop sign sliding past", "S21": "a warm stripe through the visor gap",
    "S22": "the gold flowers' own glow", "S23": "the phone's gold under-glow (only light)",
    "S24": "canopy fluorescent; she alone in its pool", "S25": "his headlight on the dark causeway",
    "S26": "club star flares; gold glow where her face is", "S27": "one pale spotlight from frame left at head height (only light)",
    "S28": "cigarette tip + magenta neon", "S29": "overpass sodium lamps + cigarette tip",
    "S30": "gold billboards", "S31": "magenta blind-bars from the window; smoke glows gold",
    "S32": "glitch light in the visor", "S33": "the tacho glow from below",
    "S34": "passing lamps; the cigarette tip", "S35": "the cigarette tip in her gold visor",
    "S36": "his headlight; the stranger's red tail-light ahead", "S37": "her own headlight, cooling",
    "S38": "low dusk sun in the heat shimmer", "S39": "his idling headlight on the sea wall",
    "S40": "his headlight bouncing up onto her", "S41": "engine/dash glow + glitch spike",
    "S42": "warm gold wash with no source (the silence)", "S43": "light from the surface above",
    "S44": "the gold wash fading", "S45": "her tail-light receding; one night flash",
    "S46": "passing lamps strobing (flash-safe)", "S47": "the spotlight flaring white, scorching the wings",
    "S48": "glints in the frozen shards", "S49": "none (black)",
    "S50": "cold overcast window", "S51": "grey window, rain", "S52": "street light shrinking under the door",
    "S53": "the flat line itself", "S54": "grey window; the ember bars", "S55": "the bare bulb above the mirror",
    "S56": "low new-season sun", "S57": "hard sun casting his shadow", "S58": "daylight into the garage; the scorched charm catches it",
    "S59": "the bare bulb in the mirror", "S60": "work lamp", "S61": "work lamp", "S62": "the ember bars + bulb",
    "S63": "dawn through the open door", "S64": "a dawn beam on the charm", "S65": "his own headlamp switching on",
    "S66": "low dawn sun", "S67": "dawn sun ahead", "S70": "dawn sun on his face", "S68": "the sun's first edge (on the charm)",
    "S69": "the sun's edge (the only gold)",
}

CAM_OVERRIDE = {
    "S01": "EWS · high · very slow push (intro begins on the downbeat)",
    "S07": "WS · eye level · smooth side tracking with him (verse long shot)",
    "S11": "MWS · low, behind her · slow push that ENDS on an ECU of her gold tail-light",
    "S12": "DROP — hard size change to the wide dash-cam on the downbeat · 360 fish-eye on HER dash",
    "S19": "CU · ignition · static, very slow push-in", "S20": "POV MWS · slow push-in", "S21": "ECU · eyes in the helmet aperture · slow push-in (ref 20)",
    "S23": "ECU · static (the last held frame before chorus 2)",
    "S24": "DROP — hard cut ECU → WS on the downbeat · locked off · same frame as S15",
    "S26": "MS · LOW angle · handheld flash, smeared crowd (ref 13)", "S28": "MS · LOW angle · tracking · FULL FRAME",
    "S29": "WS · HIGH angle · handheld", "S30": "WS · LOW angle · handheld · fast push", "S31": "MS · HIGH angle · static · silhouette",
    "S33": "ECU · LOW angle · handheld · the tacho glow reflected in the charm",
    "S34": "MS two-shot · long smooth side tracking (verse 2 long take)",
    "S46": "MS · handheld Dutch · one SLOWED hallucination beat (sound slowed too) · matte flickers 2.39↔16:9",
    "S48": "THE EVENT — WS · locked, wide, still · time frozen · he does not react",
    "S69": "EWS · locked · symmetric hero frame · OUTRO HOLD to the last note · title fades in over the last bar",
}

BARS_OVERRIDE = {"S01": 1, "S07": 2, "S10": .5, "S11": 1, "S34": 2, "S35": .5, "S37": .5,
                 "S48": 2, "S49": .5, "S51": 1.5, "S53": 1,
                 "S54": 1, "S55": 1, "S56": 1.5, "S62": 1, "S69": 4}

# cold open: aftermath first (The Hills never shows the crash, only what follows)
shot("S00", "A1", 1, "ECU · locked · silent (COLD OPEN: the aftermath first)",
     "Before any music: a half-gone gold charm swings on a key in dawn light. No context. Cut to black; the music starts.",
     "freeway_dawn", props=["key_charm_3", "bike_key"],
     note="Flash-forward to S64/S68. Plants the ending without explaining it.", sb="bg('dawn'); charm(.5,.55,3,2.4); tag('cold open')")
S.insert(0, S.pop())
S[:] = [s for s in S if s["id"] != "S71"]           # the outro hold on the sunrise carries the title and the clean line
_s70 = next(s for s in S if s["id"] == "S70")      # his face before the charm → sun match cut
S.remove(_s70)
S.insert(next(i for i, s in enumerate(S) if s["id"] == "S68"), _s70)
for s in S:
    s["bars"] = BARS_OVERRIDE.get(s["id"], s["bars"])
    s["cam"] = CAM_OVERRIDE.get(s["id"], s["cam"])
    s["key"] = KEY_LIGHT.get(s["id"], "")
_s69 = next(s for s in S if s["id"] == "S69")
_s69["action"] += " Hold on the empty freeway and the gold edge: the horizon is the one clean line. Title over the last bar."
_s69["note"] = "Outro hold (report: single hold of 4+ bars to the last note). Replaces the old S71 title card."
