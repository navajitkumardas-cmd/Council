# LAST LIGHT — Rough storyboard v3

One procedural thumbnail per shot of [../SHOTLIST.md](../SHOTLIST.md) (71 shots, 78 bars).
Rough on purpose: flat shapes, with colour only where the colour law needs it
(gold = her, ember = him, red-pink = counterfeit, grey = silence).
Story shots carry the 2.39 letterbox; vignettes (gold label) are full frame.

- [contact_sheet.jpg](contact_sheet.jpg): all 71 panels
- [contact_sheet_part1.jpg](contact_sheet_part1.jpg): acts 1–6
- [contact_sheet_part2.jpg](contact_sheet_part2.jpg): acts 7–11
- `panels/S01.jpg` … `panels/S71.jpg`: single panels (640×360)

Rebuild (Pillow only, free):
```
python3 story/gen_docs.py                    # SHOTLIST.md + ASSET_REQUESTS.md
python3 story/storyboard/make_storyboard.py  # panels + contact sheets
```
Each panel is drawn from the `sb` recipe of its shot in `story/shotlist_data.py`.
