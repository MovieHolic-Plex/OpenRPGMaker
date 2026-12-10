import os
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vspan(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )


def draw_blistered_fire_log():
    """Draw 16x16 split charred fire log in strict 3/4 top-down view."""
    img = Image.new("RGBA", (16, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    conc = PAL["concrete"]
    cwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    brick = PAL["brick"]

    # 1. Ground contact shadow beneath the flat-resting log
    hspan(img, 2, 14, 15, pave[0])
    hspan(img, 3, 10, 15, ink[0])
    hspan(img, 11, 13, 15, brick[0])  # subtle warm ember bounce on ground shadow
    hspan(img, 1, 2, 14, pave[0])

    # 2. Forked left tip: upper/back prong (y=4..7, x=0..3)
    hspan(img, 1, 3, 4, kuro[0])
    px(img, 0, 5, kuro[0])
    px(img, 1, 5, kuro[3])
    px(img, 2, 5, kuro[4])
    px(img, 3, 5, kuro[3])
    px(img, 0, 6, kuro[0])
    px(img, 1, 6, kuro[2])
    px(img, 2, 6, kuro[3])
    px(img, 3, 6, kuro[2])
    hspan(img, 1, 2, 7, kuro[0])
    px(img, 3, 7, kuro[1])

    # 3. Forked left tip: lower/front prong (y=9..13, x=0..3), leaving (0..1,7..8) & (0..2,8) open
    hspan(img, 1, 3, 9, kuro[0])
    px(img, 0, 10, kuro[0])
    px(img, 1, 10, kuro[3])
    px(img, 2, 10, kuro[4])
    px(img, 3, 10, kuro[3])
    px(img, 0, 11, kuro[0])
    px(img, 1, 11, kuro[2])
    px(img, 2, 11, kuro[2])
    px(img, 3, 11, kuro[1])
    px(img, 0, 12, kuro[0])
    px(img, 1, 12, kuro[1])
    px(img, 2, 12, dwood[1])
    px(img, 3, 12, kuro[1])
    hspan(img, 1, 3, 13, kuro[0])

    # 4. Main charred log body (x=3..12, y=5..14): top plane (y=6..9) + front bark face (y=10..13)
    draw.rectangle([3, 6, 12, 9], fill=kuro[3])
    draw.rectangle([3, 10, 12, 13], fill=kuro[1])

    # Top blistered outline & flat bottom outline
    hspan(img, 4, 11, 5, kuro[0])
    hspan(img, 6, 7, 4, kuro[0])
    hspan(img, 6, 7, 5, kuro[3])  # raised bark blister bump on top silhouette
    hspan(img, 3, 10, 14, kuro[0])
    hspan(img, 11, 13, 14, dwood[0])

    # Blistered ash highlights & charcoal bark plates on top plane (top-left light)
    for x, y, col in [
        (4, 6, kuro[4]),
        (5, 6, kuro[2]),
        (6, 6, kuro[5]),
        (7, 6, kuro[4]),
        (8, 6, kuro[1]),
        (9, 6, kuro[4]),
        (10, 6, kuro[3]),
        (11, 6, kuro[2]),
        (3, 8, kuro[2]),
        (4, 9, kuro[3]),
        (5, 9, kuro[2]),
        (8, 9, kuro[2]),
    ]:
        px(img, x, y, col)

    # Shaded front face blistered bark texture + small ember blister glint
    for x, y, col in [
        (4, 10, kuro[2]),
        (5, 10, kuro[3]),
        (6, 10, kuro[2]),
        (7, 10, dwood[2]),
        (8, 10, kuro[2]),
        (9, 10, kuro[1]),
        (10, 10, kuro[2]),
        (4, 11, kuro[1]),
        (5, 11, kuro[2]),
        (6, 11, red[1]),
        (7, 11, red[3]),
        (8, 11, dwood[2]),
        (9, 11, dwood[1]),
        (10, 11, kuro[1]),
        (4, 12, dwood[1]),
        (6, 12, dwood[1]),
        (7, 12, red[0]),
        (9, 12, kuro[2]),
        (11, 12, dwood[1]),
        (5, 13, dwood[1]),
        (8, 13, dwood[1]),
        (10, 13, dwood[1]),
    ]:
        px(img, x, y, col)

    # 5. Near/right cut cross-section (x=12..15, y=5..14) resting on flat bottom
    hspan(img, 12, 13, 5, dwood[0])
    px(img, 14, 6, dwood[0])
    px(img, 15, 7, dwood[0])
    px(img, 15, 8, dwood[0])
    # (15, 9) intentionally left TRANSPARENT so the deep split breaks open the outer rim
    px(img, 15, 10, dwood[0])
    px(img, 15, 11, dwood[0])
    px(img, 15, 12, dwood[0])
    px(img, 14, 13, dwood[0])

    # Upper and lower charred wood cheeks of the split near end
    for x, y, col in [
        (12, 6, dwood[2]),
        (13, 6, wood[2]),
        (12, 7, dwood[3]),
        (13, 7, wood[3]),
        (14, 7, dwood[2]),
        (11, 11, dwood[1]),
        (12, 11, dwood[3]),
        (13, 11, wood[2]),
        (14, 11, dwood[2]),
        (12, 12, dwood[2]),
        (13, 12, dwood[3]),
        (14, 12, dwood[1]),
        (11, 13, dwood[1]),
        (12, 13, dwood[1]),
        (13, 13, dwood[2]),
    ]:
        px(img, x, y, col)

    # 6. Glowing orange ember cracks across the top plane joining the deep orange split on near end
    ember_pixels = [
        # Ember rim & hot core across top bark
        (4, 7, red[2]),
        (5, 7, orange[3]),
        (6, 7, orange[4]),
        (7, 7, red[3]),
        (8, 7, orange[2]),
        (9, 7, orange[4]),
        (10, 7, red[2]),
        (11, 7, orange[2]),
        (5, 8, red[2]),
        (6, 8, red[3]),
        (7, 8, yellow[4]),
        (8, 8, orange[4]),
        (9, 8, red[3]),
        (10, 8, yellow[4]),
        (11, 8, orange[4]),
        (6, 9, red[1]),
        (7, 9, red[2]),
        (9, 9, red[1]),
        (10, 9, red[3]),
        (11, 9, red[2]),
        # Deep glowing orange split across the near cut face (x=12..14, y=8..10)
        (12, 8, yellow[4]),
        (13, 8, orange[3]),
        (14, 8, red[3]),
        (12, 9, orange[4]),
        (13, 9, yellow[4]),
        (14, 9, orange[4]),
        (11, 10, red[1]),
        (12, 10, red[3]),
        (13, 10, orange[3]),
        (14, 10, red[2]),
    ]
    for x, y, col in ember_pixels:
        px(img, x, y, col)

    # 7. Thin curling wisp of smoke rising from the hot crack at the right end (y=0..4)
    for x, y, col in [
        (11, 4, conc[3]),
        (10, 3, conc[4]),
        (10, 2, cwhite[3]),
        (11, 1, cwhite[2]),
        (12, 0, conc[2]),
    ]:
        px(img, x, y, col)

    return img


def draw_wedge_pillow():
    """Draw 32x16 pale tan canvas wedge pillow lying on a camp bedroll in strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    cha = PAL["cha"]
    aka = PAL["aka"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the bedroll
    px(img, 3, 15, pave[0])
    hspan(img, 4, 28, 15, ink[0])
    px(img, 29, 15, pave[0])
    px(img, 2, 14, pave[0])

    # 2. Camp bedroll mat lying flat beneath the wedge pillow (x=1..30, y=6..14)
    # Bedroll top plane polygon in matching 3/4 cabinet projection
    draw.polygon([(2, 6), (27, 6), (30, 12), (3, 12)], fill=cha[2])

    # Top-left lighting across exposed bedroll mat
    for y in range(7, 13):
        x_left = 1 if y <= 9 else 2
        px(img, x_left + 1, y, cha[4])
        px(img, x_left + 2, y, cha[3])
    for y in range(7, 10):
        hspan(img, 24, 27, y, cha[3])

    # Woven rust-red camp blanket stripe across exposed right end of bedroll
    for y in range(7, 13):
        sx = 25 + (y - 7) // 2
        px(img, sx, y, aka[4])
        px(img, sx + 1, y, aka[3])

    # Contact shadow cast by pillow onto bedroll top
    for x, y in [(3, 8), (4, 9), (5, 10), (6, 11), (7, 12), (29, 10), (29, 11), (29, 12)]:
        px(img, x, y, cha[1])

    # Bedroll front vertical thickness (y=13) and dark ramp outlines
    hspan(img, 3, 29, 13, cha[1])
    hspan(img, 3, 5, 13, cha[2])
    px(img, 27, 13, aka[2])
    px(img, 28, 13, aka[1])

    hspan(img, 2, 27, 6, cha[0])
    for y in range(7, 10):
        px(img, 1, y, cha[0])
    for y in range(10, 14):
        px(img, 2, y, cha[0])
    for x, y in [(28, 7), (28, 8), (29, 9), (29, 10), (30, 11), (30, 12), (30, 13)]:
        px(img, x, y, cha[0])
    hspan(img, 3, 29, 14, cha[0])
    px(img, 27, 14, aka[0])
    px(img, 28, 14, aka[0])

    # 3. Wedge pillow in pale tan canvas cloth (cream[0..6])
    # Exact 3D -> 3/4 top-down cabinet projection:
    # - Tall square vertical left end: x=3..8, height 7-8 px
    # - Sloping rectangular top face: exact 4:1 slope from tall left ridge to wide flat right nose
    # - Front triangular side face: flat horizontal bottom at y=12, vertical corner at x=8, blunt nose at x=28

    # 3a. Sloping rectangular top face fill
    draw.polygon([(4, 1), (23, 5), (27, 9), (8, 5)], fill=cream[4])

    # Smooth top-left to bottom-right canvas lighting across sloping top face
    for x in range(4, 28):
        if x <= 23:
            y_top = 1 + (x - 4) // 4
        else:
            y_top = 5 + (x - 23)

        if x < 8:
            y_bot = x - 3
        else:
            y_bot = 5 + (x - 8) // 4 - 1

        for y in range(y_top, y_bot + 1):
            rel = y - y_top
            if x < 13:
                col = cream[6] if rel == 0 else cream[5]
            elif x < 20:
                col = cream[5] if rel <= 1 else cream[4]
            else:
                col = cream[4] if rel == 0 else cream[3]
            px(img, x, y, col)

    # Subtle stuffed cloth creases & stitched reinforcement seam across sloping top face
    for x, y, col in [
        (10, 3, cream[6]),
        (11, 3, cream[4]),
        (11, 4, cream[6]),
        (12, 4, cream[4]),
        (15, 4, cream[5]),
        (16, 5, cream[3]),
        # Stitched cross-panel seam parallel to pillow ends (pale tan canvas patch seam)
        (18, 4, cream[2]),
        (19, 4, cream[5]),
        (19, 5, cream[3]),
        (20, 5, cream[5]),
        (20, 6, cream[2]),
        (21, 6, cream[5]),
        (21, 7, cream[3]),
        (22, 7, cream[5]),
    ]:
        px(img, x, y, col)

    # 3b. Tall square left end face (x=4..7, 7px vertical height per column)
    for x in range(4, 8):
        y0 = x - 3
        y1 = x + 3
        for y in range(y0, y1 + 1):
            dy = y - y0
            if dy == 0:
                # Stitched piped top-left ridge
                col = cream[1] if x in (5, 7) else cream[6]
            elif dy <= 2:
                col = cream[5] if x in (5, 6) and dy == 2 else cream[4]
            elif dy <= 4:
                col = cream[4] if x == 5 and dy == 3 else cream[3]
            elif dy == 5:
                col = cream[2]
            else:
                col = cream[1] if x == 7 else cream[2]
            px(img, x, y, col)

    # 3c. Front triangular wedge face (x=9..27, between front-top seam and flat bottom y=12)
    for x in range(9, 28):
        y_seam = 5 + (x - 8) // 4
        for y in range(y_seam + 1, 12):
            if y == 11:
                # Bottom welt seam shading with periodic stitch ticks
                col = cream[2] if (x % 3 == 0) else cream[1]
            elif y == y_seam + 1 and x < 16:
                col = cream[3]
            else:
                col = cream[2]
            px(img, x, y, col)

    # Vertical stitched cross-seam continuing down the front triangular face at x=21
    px(img, 21, 9, cream[1])
    px(img, 22, 9, cream[3])
    px(img, 21, 10, cream[3])
    px(img, 21, 11, cream[1])

    # 3d. Piped & dashed stitched seams along front-top sloping ridge and tall vertical corner
    for x in range(8, 28):
        y_seam = 5 + (x - 8) // 4
        if x == 8:
            px(img, x, y_seam, cream[6])
        elif (x - 8) % 3 == 2:
            px(img, x, y_seam, cream[1])  # dark thread stitch tick
        else:
            px(img, x, y_seam, cream[6] if x < 18 else cream[5])  # raised piped cord

    for y in range(6, 12):
        px(img, 8, y, cream[1] if y in (7, 10) else cream[4])

    # 3e. Outer pillow outline in darkest shade of pale tan cloth ramp (cream[0])
    # Back-top 4:1 slope outline
    for x in range(4, 24):
        y_out = (x - 4) // 4
        px(img, x, y_out, cream[0])
    # Right flat nose receding top-right outline & blunt vertical front nose
    for x, y in [(24, 5), (25, 6), (26, 7), (27, 8), (28, 9), (28, 10), (28, 11)]:
        px(img, x, y, cream[0])
    # Tall square left vertical outline & receding left base outline
    vspan(img, 3, 1, 7, cream[0])
    for x, y in [(4, 8), (5, 9), (6, 10), (7, 11)]:
        px(img, x, y, cream[0])
    # Strictly flat horizontal bottom outline resting on the bedroll
    hspan(img, 8, 28, 12, cream[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-blistered-fire-log", (16, 16), draw_blistered_fire_log()),
        ("fa-camp-wedge-pillow", (32, 16), draw_wedge_pillow()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()