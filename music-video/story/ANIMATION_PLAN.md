# LAST LIGHT — How we animate the characters (Director, round 10)

**The user's ask:** real 2D animation, where every frame is drawn and the motion is animated, not a still image moved around. The S06 tests (v1, v2) moved one drawing; that is not enough.

**Honest position:** I can't hand-draw hundreds of consistent frames, and free image tools give one still at a time, not a sequence. So we need a method that produces real motion and *looks* hand-drawn.

## Options
| # | Method | What it is | Real motion? | Looks hand-drawn? | Cost | Risk |
|---|---|---|---|---|---|---|
| **A** | **3D characters rendered as 2D anime** ("toon render") | Model HIM, HER and the moth man in 3D from sheets A1–A5, rig them, animate them (free motion-capture libraries + hand keys), render with flat cel shading + ink lines (Blender Line Art / Grease Pencil), **stepped on twos** (12 drawings a second) with hand-painted smear frames at fast moments | **Yes, every frame** | Yes, when done well (modern anime uses this for many shots) | **Free** (Blender) | Anime faces and hair in 3D take real modelling work. This is where the character session was stuck. Two skills in this setup cover it: `blender-character-rigging` and `blender-stylized-npr`. |
| **B** | **Drawn key poses + AI in-between** | Make 2–6 key drawings per shot (Nano Banana, sheets attached), let an AI video model fill in the motion | Yes | Very (it starts from real drawings) | **Paid** (image-to-video tools), or a GPU for open-source models. We have no GPU here. | Faces can drift between frames; per-shot cost. Needs your OK and a price first. |
| **C** | **3D render, then AI repaints every frame** | Render A, then restyle each frame with an image model | Yes | Very | Thousands of frames: too costly / too slow on free tiers | Flicker between frames |
| D | Held drawings + camera, light and cloth moves (S06 v2) | What the test does | No | Yes | Free | Only right for still moments |

## Recommendation
**A as the backbone, D for still moments, B for a few hero shots if you approve a budget.**
- **A for all riding, walking, running, the hug and the moth man's shuffle:** real motion, consistent faces, any camera angle, free.
- **D for shots that are held anyway:** eyes in the helmet (S21), the charm (S18, S64), the unwrapping (S55), the sunrise (S69). Your Nano Banana frames are already close to final for these.
- **B, optional, for 4–6 hero shots** (arm out S02, the hug S42, the moth man S27, the club S26). Price quote and your OK first.

## Next step (when you resume the character session)
One **3-second A-method test of S06**: HIM rigged in 3D from A1, on the 3D superbike from B1, a riding loop (lean, bob, head turn, jacket in the wind), rendered with flat cel shading + ink lines, **on twos**, composited over the S06 world with the same film finish. Compare it side by side with S06 v2 before committing.
