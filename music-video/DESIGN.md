# LAST LIGHT — Animated Music Video Design Doc

> **Status:** Draft v1 · for approval before any generation
> **Style reference:** painterly 2D/3D hybrid anthem video (see [reference/REFERENCE.md](reference/REFERENCE.md)). We borrow the *look, energy and pacing* only. All characters, world, story and shots are original.

**Assumptions (change any of these):**
- Song: not yet chosen. Timings below assume a **~3:00 anthem** (intro, 2 verses, 2 choruses, bridge, final chorus, outro). Retime the cut once the track is fixed.
- Format: **16:9 master (1920×1080, 24 fps)**, plus a 9:16 recompose of the best shots for Reels/TikTok.
- No lip-sync, no on-screen text except the title card.

**Visual idea in one sentence:** Five strangers with five elemental powers hold the last street of a burning city through one night, and when one of them gives everything, the dawn they fought for finally breaks.

---

## 1. Style Bible

### 1.1 Look rules (apply to every frame)
| Rule | Spec |
|---|---|
| **Render style** | Painterly cel-shaded 2D/3D hybrid. 3D-feeling camera and volumes, hand-painted textures, visible brush strokes in skies, smoke and backgrounds. |
| **Line** | Thin, dark, slightly broken ink line on characters; no line on backgrounds (painted shapes only). |
| **Shading** | Hard 2-tone cel shadows on characters + one soft painted rim light in the character's signature colour. |
| **Shapes** | Bold, graphic silhouettes. Readable at thumbnail size. Exaggerated poses at action peaks. |
| **FX language** | All powers are **painted, graphic FX** (flat shapes, ink-edged, a few glowing particles) — never photoreal fire, smoke or water. |
| **Camera** | Dynamic: low hero angles, fast whip-pans on the beat, speed-ramps (fast → slow-mo → fast) at impacts. |
| **Texture pass** | Light paper grain + subtle chromatic edge on highlights in finishing. |
| **Never** | Photorealism, 3D plastic look, logos, readable text in-world, any existing game/IP characters or outfits. |

### 1.2 Style prompt block (paste into every image/video prompt)
```
STYLE: painterly cel-shaded 2D/3D hybrid animation, hand-painted textures, visible brush
strokes, bold graphic silhouettes, thin broken ink linework on characters, hard two-tone
cel shadows, glowing rim light, stylised graphic energy effects, cinematic composition,
saturated high-contrast colour, film grain. Original characters. No text, no logos.
```

---

## 2. Cast

All five fighters share one **canonical height chart** (lock this before any shot):
`KAI 180 cm · NOOR 172 cm · VEX 185 cm · RIN 165 cm · MAYA 168 cm` (Ember the drone: football-sized)

| Fighter | Power | Silhouette hook | Outfit | Signature colour | Hex |
|---|---|---|---|---|---|
| **KAI** (leader) | Fire | Long torn scarf trailing behind; one gauntlet | Charcoal jacket, orange scarf, heavy right-hand gauntlet | Ember orange | `#FF6A1A` |
| **NOOR** | Shadow / blink | Hood with angular cut, short cape | Deep purple hooded coat, wrapped forearms | Violet | `#7B3FE4` |
| **VEX** | Wind | Tall, lean, wide-leg trousers, goggles on head | Teal flight vest, loose trousers, goggles | Teal | `#19C3B1` |
| **RIN** (youngest) | Tech | Oversized jacket, hovering drone **EMBER** | Cyan-trimmed tech jacket, wrist console | Electric cyan | `#22D3FF` |
| **MAYA** (heart of the team; the sacrifice) | Healing light | Long braid, flowing coat with gold seams | Cream coat, gold trim, bare hands that glow | Warm gold | `#FFC23D` |

**Enemy — THE HUSH:** a faceless tide of ink-black figures with no features, only thin white cracks of light where faces would be. They move as one mass, like smoke that learned to walk. Colour `#0E0E14` with crack light `#E8E6F0`. Never gory.

**Character rules (append to prompts when the character is in shot):**
- Each character appears **exactly once** per frame.
- Kai's gauntlet is **always on the right hand**. Maya's braid is **always over the left shoulder**. Rin's drone Ember is **always present when Rin is in shot**.
- Signature colour appears only on that character's rim light and FX.

---

## 3. Locations

| ID | Location | Time | Anchor description (fixed objects) |
|---|---|---|---|
| **L1** | The Last Street | Night → dawn | A narrow uphill street of stacked old buildings, a broken neon sign (no readable letters) on the left, a fallen water tower blocking the top of the street, the city burning in the distance below. |
| **L2** | Rooftops | Night | Flat roofs, water tanks, laundry lines, antenna forest; distant fires on the horizon. |
| **L3** | Underpass | Night | Concrete tunnel, flickering strip lights, puddles reflecting colour. |
| **L4** | The Hill Top | Dawn | Top of the Last Street behind the water tower; the whole city and the sea visible; the sun rises here. |

Rule: the **first approved frame of each location is its anchor**; every later shot in that location uses the anchor as reference image 1.

---

## 4. Colour Script

**Colour concept:** The night belongs to the Hush (cold ink-blue), each fighter carries one colour into it, and Maya's gold — spent in the bridge — becomes the sunrise.

| Beat (song section) | Emotion | Dominant | Accent | Contrast | Saturation | Swatches | Grade direction |
|---|---|---|---|---|---|---|---|
| **Intro** | Dread, stillness | Ink blue | Ember orange (distant fires) | Medium | Low | `#0B1426` `#1C2A44` `#3A4A66` `#FF6A1A` | Cool shadows toward blue-black, keep highlights neutral, desaturate mids. |
| **Verse 1** | Introduction, resolve | Night blue | Each hero's colour as they appear | Medium-high | Medium | `#14213D` `#FF6A1A` `#7B3FE4` `#19C3B1` `#22D3FF` | Pools of signature colour on dark base; each reveal shot takes on that hero's tint. |
| **Pre-chorus** | Tension rising | Deep red-violet | Crack-white (Hush) | High | Medium | `#2A0F2E` `#4B1D3F` `#E8E6F0` | Push magenta into shadows, crush blacks, flicker exposure on the beat. |
| **Chorus 1** | Unity, release | Full multi-colour | Ember orange | High | High | `#FF6A1A` `#7B3FE4` `#19C3B1` `#22D3FF` `#FFC23D` | Saturation up, warm highlights, lens flares, bloom on FX. |
| **Verse 2** | Losing ground | Grey-blue smoke | Faded signature colours | Medium | Low | `#2B3240` `#4A5363` `#8A93A6` | Lift blacks into smoke-grey, mute signature colours by ~30%. |
| **Bridge** | Sacrifice, slow motion | Near-black | **Maya gold only** | Very high | Low except gold | `#05060A` `#101318` `#FFC23D` `#FFE7A8` | Isolate gold; everything else close to monochrome; long soft halation on gold light. |
| **Final chorus** | Defiance, triumph | Dawn orange-pink | Gold sunlight | High | High | `#FF8A5B` `#FFB38A` `#FFC23D` `#7B3FE4` | Warm global temperature, gentle roll-off in highlights, golden backlight. |
| **Outro** | Grief + hope | Soft gold | Pale sky blue | Low | Medium | `#FFD98A` `#F6E7C8` `#A9C7E8` | Lift blacks slightly, soft contrast, warm highlights. |

**Motif:** **Maya's gold.** It first appears as a tiny glow healing Rin in Verse 1, grows through the choruses, burns alone in the bridge, then returns as the sunrise in the final chorus.

**Continuity warnings:** keep the L1 neon sign the same colour across every night shot; dawn light direction is always from **screen right** (the sea).

*Hex swatches are for boards and prompts; on-screen colour will shift. Check one graded still per section before committing.*

---

## 5. Shot List

Size: ECU · CU · MCU · MS · MWS · WS · EWS. Lens is approximate virtual-camera guidance.
Timings assume ~3:00; total = 34 shots.

### Intro (0:00–0:15)
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | Setup | EWS | High | Slow push in | 24mm | The burning city at night from above; smoke drifts; L1 visible as one lit street. | 5s | **Establishing.** Location anchor for the city. |
| 2 | Setup | WS | Eye-level | Static | 35mm | L1: empty street, broken neon flickers, embers drift. | 4s | **L1 anchor frame.** |
| 3 | Turn | MS | Low | Slow tilt up | 50mm | Kai's back; scarf lifts in hot wind; he looks down the street. | 6s | First character shot. |

### Verse 1 (0:15–0:45) — one hero reveal per bar
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 4 | Reveal | CU | Low | Static | 85mm | Kai clenches gauntlet; orange glow seeps through the plates. | 4s | |
| 5 | Reveal | MS | Eye-level | Whip-pan in | 35mm | Noor steps out of a shadow in a doorway, cape settling. | 4s | Whip on beat. |
| 6 | Reveal | WS | Low | Track up | 24mm | Vex drops from a rooftop (L2) and lands softly in a swirl of wind. | 4s | |
| 7 | Reveal | MCU | Eye-level | Orbit | 50mm | Rin taps wrist console; drone Ember spins up beside her. | 4s | |
| 8 | Reveal | MS | Eye-level | Slow dolly in | 50mm | Maya kneels, heals a scrape on Rin's arm — **first tiny gold glow**. | 5s | **Motif start.** |
| 9 | Payoff | WS | Low | Static | 24mm | All five stand across L1, backs to camera, facing downhill. | 5s | **Team line-up.** Height chart check. |
| 10 | Threat | EWS | Eye-level | Slow push | 35mm | Bottom of the street: the Hush rises from the smoke like a black tide. | 4s | First enemy reveal. |

### Pre-chorus (0:45–0:55)
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 11 | Tension | ECU | Eye-level | Static | 100mm | Kai's eyes; reflection of the advancing Hush. | 2.5s | Cut on beat. |
| 12 | Tension | ECU | Eye-level | Static | 100mm | Noor's hand forming a shadow blade. | 2.5s | |
| 13 | Tension | MS | Dutch | Handheld | 35mm | The Hush crashes into the street; neon sign sparks out. | 5s | Exposure flicker. |

### Chorus 1 (0:55–1:25) — first clash
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 14 | Release | WS | Low | Crane up | 24mm | Kai punches the ground; fire wave rolls downhill into the Hush. | 5s | **Must-get.** Speed-ramp at impact. |
| 15 | Action | MS | Eye-level | Track | 35mm | Noor blinks between three Hush figures, violet afterimages. | 4s | |
| 16 | Action | WS | High | Orbit | 24mm | Vex spins, a teal tornado lifting Hush figures off their feet. | 4s | |
| 17 | Action | MCU | Low | Static | 50mm | Rin's drone fires a cyan net; Rin grins. | 4s | |
| 18 | Action | MS | Eye-level | Dolly in | 50mm | Maya's gold shield catches a blow meant for Vex. | 4s | Motif grows. |
| 19 | Payoff | EWS | High | Slow pull back | 24mm | Five colours burning in one dark street; Hush pushed back. | 9s | Chorus hero shot. |

### Verse 2 (1:25–1:55) — losing ground
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 20 | Turn | WS | Eye-level | Static | 35mm | Smoke clears: the Hush is twice as many. | 5s | Muted grade. |
| 21 | Struggle | MS | Low | Handheld | 35mm | Kai's fire sputters; he drops to one knee. | 5s | |
| 22 | Struggle | MCU | Eye-level | Static | 50mm | Ember the drone sparks and falls; Rin catches it. | 5s | |
| 23 | Struggle | WS | High | Slow push | 24mm | The team backs up the street toward the water tower (L1). | 5s | Geography: they're running out of road. |
| 24 | Decision | CU | Eye-level | Static | 85mm | Maya looks at her glowing hands, then at the team. She understands. | 5s | **Must-get.** No dialogue; acting is in the eyes. |
| 25 | Decision | MS | Eye-level | Static | 50mm | Maya touches Kai's shoulder; gives a small smile; walks past him downhill. | 5s | |

### Bridge (1:55–2:20) — the sacrifice (slow motion)
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 26 | Sacrifice | WS | Low | Static, locked-off | 35mm | Maya alone in the street; the Hush surges toward her. | 5s | Gold-only grade. |
| 27 | Sacrifice | MCU | Eye-level | Slow orbit | 50mm | She opens her arms; gold light cracks out of her coat seams. | 6s | |
| 28 | Sacrifice | EWS | High | Static | 24mm | A dome of gold light explodes outward; the Hush dissolves into ash. | 6s | **Must-get.** Biggest VFX shot. |
| 29 | Grief | CU | Eye-level | Slow push | 85mm | Kai's face lit gold; tears; the light fades. | 8s | Silence-feel; hold. |

### Final chorus (2:20–2:50) — dawn counterattack
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 30 | Rise | MS | Low | Crane up | 24mm | Kai stands; his fire reignites — now with gold edges. | 6s | Motif returns. |
| 31 | Rise | WS | Low | Track | 24mm | Four fighters charge downhill into the last of the Hush; teal, violet, cyan, orange+gold. | 8s | Speed ramps. |
| 32 | Triumph | EWS | Eye-level | Slow pull back | 24mm | L4: the sun breaks over the sea; the last Hush figures crumble into light. | 16s | **Hero shot of the video.** |

### Outro (2:50–3:00)
| # | Beat | Size | Angle | Movement | Lens | Action / subject | Time | Notes |
|---|---|---|---|---|---|---|---|---|
| 33 | Resolution | WS | Eye-level | Static | 35mm | The four survivors sit on the hill top in silence, dawn light. | 6s | |
| 34 | Resolution | CU | Eye-level | Static | 85mm | A single gold petal of light drifts down onto Kai's open hand. Cut to black + title "LAST LIGHT". | 4s | Only text in the video. |

**Must-get shots:** #14 (fire wave), #24 (Maya's decision), #28 (gold dome).
**If time or credits run out, cut first:** #12, #16, #22, #33 — then merge #20+#21.

---

## 6. Production Plan (Higgsfield)

1. **Character sheets** — one sheet per fighter (front / side / back + expressions), one team sheet at the canonical heights, one Hush sheet. **Lock with you before any shot.**
2. **Location anchors** — one approved frame each for L1–L4.
3. **Keyframes** — one start frame per shot from: style block + character sheet(s) + location anchor.
4. **Image-to-video** — each keyframe animated as a 4–8 s clip with a motion prompt (camera move, timed actions, end state).
5. **Edit** — cut to the song's beats in the Editing Room; grade per the colour script; add grain.
6. **Delivery** — 16:9 master; 9:16 recompose of ~10 best shots.

**Test first (recommended):** shots **#9, #14, #28** (~15 s) to lock the look before generating the rest.

---

## 7. Open Decisions
- [ ] **Song:** upload your track, or generate an original anthem (genre, language, theme)?
- [ ] **Names & designs:** approve the five fighters, or change any power/colour.
- [ ] **Format:** 16:9 only, or 16:9 + 9:16?
- [ ] **Budget:** credit limit for the test, and for the full video.
