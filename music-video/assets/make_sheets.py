"""Lay out labelled presentation sheets from the rendered rows (PIL only)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "sheets")
os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG, GOLD, TXT, DIM = (22, 20, 28), (242, 179, 60), (232, 228, 236), (150, 146, 160)


def f(s, b=False):
    return ImageFont.truetype(FB if b else F, s)


def sheet(title, rows, out, width=2000, label_w=380, sub=None):
    """rows: [(image_path_or_img, heading, notes)]. Skips (keeps the committed
    sheet) when a source render is missing, e.g. characters not rebuilt here."""
    miss = [src for src, _, _ in rows if isinstance(src, str) and not os.path.exists(src)]
    if miss:
        print("skip", os.path.basename(out), "(missing", os.path.basename(miss[0]) + ")")
        return out
    ims = []
    for src, hd, nt in rows:
        im = Image.open(src).convert("RGBA") if isinstance(src, str) else src.convert("RGBA")
        sc = (width - label_w) / im.width
        ims.append((im.resize((int(im.width * sc), int(im.height * sc))), hd, nt))
    H = 110 + sum(i.height + 24 for i, _, _ in ims) + 30
    S = Image.new("RGB", (width, H), BG)
    d = ImageDraw.Draw(S)
    d.text((30, 24), title, font=f(40, True), fill=GOLD)
    if sub:
        d.text((30, 74), sub, font=f(20), fill=DIM)
    y = 110
    for im, hd, nt in ims:
        d.rectangle([20, y, width - 20, y + im.height], fill=(30, 28, 38))
        S.paste(im, (label_w, y), im)
        d.text((36, y + 16), hd, font=f(26, True), fill=TXT)
        yy = y + 56
        for line in nt.split("\n"):
            d.text((36, yy), line, font=f(18), fill=DIM)
            yy += 26
        y += im.height + 24
    S.save(out, quality=88)
    return out


def main():
    s = os.path.join(B, "sheets")
    sub_c = "front · 3/4 · side · back · signature pose   |   3D cel-shaded (Cycles toon), posable joint rigs, ink outlines"
    sheet("LAST LIGHT · CHARACTERS v1", [
        (f"{s}/char_him_race.png", "HIM · race", "Start of film.\nBlack race leather,\nred stripes + shoulder caps,\ngloves. Full-face helmet\n(black, red stripe).\nSignature: smoking."),
        (f"{s}/char_him_worn.png", "HIM · worn", "End of film.\nTan worn jacket, bare\nhands, open-face helmet\n(we see his face).\nSignature: helmet on."),
        (f"{s}/char_her_street.png", "HER · street", "Black crop top,\nbaggy light jeans, belt.\nMirror-GOLD visor hides\nher face.\nSignature: arms crossed."),
        (f"{s}/char_her_race.png", "HER · race jacket", "Cream + orange vintage\nrace leather, gloves.\nHalf-sun patch on sleeve\n(= the sticker)."),
        (f"{s}/char_moth_man.png", "THE MOTH MAN", "Limerence. Bandaged face,\ngold eye-glints, heavy\ndusty wings, torn jacket,\nbarefoot. Zombie walk,\na frame behind the beat."),
    ], os.path.join(OUT, "sheet_characters.jpg"), sub=sub_c)
    sheet("LAST LIGHT · BIKES v4 (from blueprints B1/B2/B3)", [
        (f"{s}/bike_superbike.png", "SUPERBIKE (his, B1)", "90s race replica: 2080 x\n1430 wb, seat 830. Twin\nround lamps, tall screen,\nred/white/black + tail\ntiger stripes, under-seat\ncans. No gold."),
        (f"{s}/bike_her_naked.png", "HER NAKED BIKE (B2)", "Matte black, GOLD trellis\nframe (only gold on any\nbike), L-twin, round lamp +\nflyscreen, wide flat bar.\nOwn tank cuts, pointed\ntail, stacked side cans."),
        (f"{s}/bike_rebuild.png", "THE REBUILD (B3)", "His own superbike stripped:\nsame frame, engine, wheels\nand red tank (scratch +\nworn sticker). One round\nlamp, flat bars on risers,\nsolo seat, one quiet can."),
        (f"{s}/bike_rebuild_partial.png", "REBUILD · PARTIAL", "S59-S62: bare frame +\nengine on a paddock stand,\nwheels and tank on the\nfloor. Never the whole\nbike."),
        (f"{s}/bike_wreck.png", "THE WRECK", "Superbike on its side:\nnose torn, belly cracked,\nfront turned over, bent\nclip-on, snapped mirror,\ngouges, shards, glass,\nfluid stain."),
        (f"{s}/bike_superbike_sticker.png", "STICKER ON (mid-film)", "Her half-sun sticker on\nhis tank (new). Same spot\nas on the cruiser later,\nwhere it is worn to\nthe edge."),
    ], os.path.join(OUT, "sheet_bikes.jpg"), sub="side · 3/4 front · 3/4 rear · with rider   |   v2: mechanical layer + paint as material regions (livery masks)")
    # faces + hands close-ups
    cu = os.path.join(B, "closeups")
    sheet("LAST LIGHT · FACES + HANDS v1.1", [
        (f"{cu}/portraits_final.png", "FACES", "Sculpted skull (sockets,\nbrow ridge, cheekbones),\nalmond eyes: white, iris,\npupil, catchlight, heavy\nupper lid. Fused nose +\nears: one clean profile.\nWarm skin shadows."),
        (f"{cu}/grips_final.png", "HAND SHAPES", "Palm + 3-joint fingers,\none fused surface.\nrelaxed · fist · grip ·\ntuck · reach · cig · point\nEach pose picks a grip\n(riders grip the bars)."),
    ], os.path.join(OUT, "sheet_faces_hands.jpg"), sub="close-up detail pass  |  shapes are code: every grip is 3 numbers per finger")
    # props + textures
    tex = Image.new("RGBA", (2400, 520), (0, 0, 0, 0))
    for i in range(4):
        im = Image.open(os.path.join(B, "tex", f"sticker_{i}.png")).resize((420, 420))
        tex.paste(im, (40 + i * 470, 50), im)
    wing = Image.open(os.path.join(B, "tex", "moth_wing.png")).resize((480, 480))
    tex.paste(wing, (1900, 20), wing)
    sheet("LAST LIGHT · PROPS + TEXTURES v2", [
        (f"{s}/props_small.png", "SMALL PROPS", "Helmets (his full, her gold\nvisor, his open-face),\ntank new / worn + gouge,\ncigarette, phone back +\nlock screen, spanner,\ncracked mirror, quiet can,\nloose sticker (backing\npeeling), small moth."),
        (f"{s}/props_big.png", "SET PROPS", "Petrol pump (displays,\nnozzle, hose, posts), lamp\nposts (bent = glimpse\nspot), ringed palm, bed\n+ IV stand, dust sheet\n(tank peeks out)."),
        (f"{s}/props_set2.png", "SET PROPS v2", "Bent guardrail, cone,\nroad flare, freeway sign\n(no text), lifeguard hut,\ntool chest, jerry can,\ndumpster, chain-link\nfence (torn)."),
        (tex, "THE STICKER + WING", "Half-sun sticker in 4 wear\nstages: new, scuffed,\ncracked, edge only (= the\nfinal sunrise curve).\nMoth wing texture."),
    ], os.path.join(OUT, "sheet_props.jpg"))
    # locations grid
    names = ["city_dusk", "beach_dusk", "beach_stop_bluehour", "beach_pulloff_night", "causeway_night", "ocean_road_night", "neon_street", "freeway_night", "crash_site",
             "petrol_station_3am", "moth_lot", "room_red_blinds", "room_morning", "garage", "hospital_room", "underwater", "sky_road", "freeway_dawn"]
    tw, th, cols = 640, 360, 3
    rows = (len(names) + cols - 1) // cols
    G = Image.new("RGB", (cols * tw + (cols + 1) * 20, 110 + rows * (th + 56)), BG)
    d = ImageDraw.Draw(G)
    d.text((24, 24), "LAST LIGHT · LOCATIONS v2 (2D painted plates, layered for parallax)", font=f(36, True), fill=GOLD)
    for i, n in enumerate(names):
        im = Image.open(os.path.join(B, "locations", n, "preview.jpg")).resize((tw, th))
        x, y = 20 + (i % cols) * (tw + 20), 100 + (i // cols) * (th + 56)
        G.paste(im, (x, y))
        nl = len([q for q in os.listdir(os.path.join(B, "locations", n)) if q.endswith(".png")])
        d.text((x, y + th + 8), f"{n}  ·  {nl} layers", font=f(20, True), fill=TXT)
    G.save(os.path.join(OUT, "sheet_locations.jpg"), quality=88)
    # test frames
    fr = ["frame_01_causeway_glimpse", "frame_02_her_at_dusk", "frame_03_moth_man", "frame_04_freeway_dawn", "frame_05_neon_street", "frame_06_crash_site"]
    T = Image.new("RGB", (1920 + 60, 110 + 3 * (540 + 20)), BG)
    d = ImageDraw.Draw(T)
    d.text((24, 24), "LAST LIGHT · LOOK TEST: 3D characters in the 2D world", font=f(36, True), fill=GOLD)
    for i, n in enumerate(fr):
        im = Image.open(os.path.join(B, "frames", n + ".jpg")).resize((960, 540))
        T.paste(im, (20 + (i % 2) * 980, 100 + (i // 2) * 560))
    T.save(os.path.join(OUT, "look_test_frames.jpg"), quality=90)
    for n in fr:
        Image.open(os.path.join(B, "frames", n + ".jpg")).save(os.path.join(OUT, n + ".jpg"), quality=90)


def compare(v1="c1407eb"):
    """Before/after boards: v1 (from git history) next to the current v2 renders."""
    import io
    import subprocess

    def old(path):
        b = subprocess.run(["git", "show", f"{v1}:music-video/assets/sheets/{path}"], cwd=HERE, capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(b)).convert("RGB")
    ob = old("sheet_bikes.jpg")
    nb = Image.open(os.path.join(OUT, "sheet_bikes.jpg")).convert("RGB")

    def row(im, i, n_rows_top=110, h=None):
        h = h or int(560 * (2000 - 380) / 2000)
        y = n_rows_top + i * (h + 24)
        return im.crop((380, y, 2000, y + h))
    rows = [(row(ob, i), row(nb, j), t) for i, j, t in ((0, 0, "SUPERBIKE"), (1, 1, "HERS: BOBBER -> NAKED"), (2, 2, "CRUISER -> REBUILD"), (3, 4, "WRECK"))]
    tw = 1620
    H = 110 + len(rows) * (rows[0][0].height + 30)
    S = Image.new("RGB", (2 * tw + 60, H), BG)
    d = ImageDraw.Draw(S)
    d.text((24, 24), "LAST LIGHT · BIKES  v1 (left)  →  v2 (right)", font=f(40, True), fill=GOLD)
    y = 100
    for a, b, t in rows:
        S.paste(a, (20, y))
        S.paste(b, (tw + 40, y))
        d.text((30, y + 8), t, font=f(24, True), fill=TXT)
        y += a.height + 30
    S.save(os.path.join(OUT, "compare_bikes_v1_v2.jpg"), quality=86)
    # locations: crop the v1 tiles from the old grid, v2 from the new previews
    ol = old("sheet_locations.jpg")
    old_names = ["city_dusk", "causeway_night", "ocean_road_night", "neon_street", "petrol_station_3am", "room_red_blinds",
                 "room_morning", "garage", "hospital_room", "moth_lot", "underwater", "sky_road", "freeway_dawn"]
    pick = ["neon_street", "moth_lot", "city_dusk", "freeway_dawn"]
    tw, th = 960, 540
    S = Image.new("RGB", (2 * tw + 60, 110 + len(pick) * (th + 30)), BG)
    d = ImageDraw.Draw(S)
    d.text((24, 24), "LAST LIGHT · LOCATIONS  v1 (left)  →  v2 (right)", font=f(40, True), fill=GOLD)
    for k, n in enumerate(pick):
        i = old_names.index(n)
        x, y = 20 + (i % 3) * (640 + 20), 100 + (i // 3) * (360 + 56)
        a = ol.crop((x, y, x + 640, y + 360)).resize((tw, th))
        b = Image.open(os.path.join(B, "locations", n, "preview.jpg")).resize((tw, th))
        yy = 100 + k * (th + 30)
        S.paste(a, (20, yy))
        S.paste(b, (tw + 40, yy))
        d.text((30, yy + 8), n, font=f(24, True), fill=TXT)
    S.save(os.path.join(OUT, "compare_locations_v1_v2.jpg"), quality=86)
    # props
    op = old("sheet_props.jpg")
    npr = Image.open(os.path.join(OUT, "sheet_props.jpg")).convert("RGB")
    S = Image.new("RGB", (op.width + npr.width + 60, max(op.height, npr.height) + 110), BG)
    d = ImageDraw.Draw(S)
    d.text((24, 24), "LAST LIGHT · PROPS  v1 (left)  →  v2 (right)", font=f(40, True), fill=GOLD)
    S.paste(op, (20, 100))
    S.paste(npr, (op.width + 40, 100))
    S.save(os.path.join(OUT, "compare_props_v1_v2.jpg"), quality=86)


if __name__ == "__main__":
    main()
    compare()
