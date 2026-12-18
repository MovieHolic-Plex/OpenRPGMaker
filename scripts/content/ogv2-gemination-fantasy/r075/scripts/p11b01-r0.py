import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
VALID_RGB = {(r, g, b) for cols in C.values() for (r, g, b, _) in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_peppermint_slice(img: Image.Image, x0: int, y0: int, flip: bool = False) -> None:
    # 4x4 round peppermint disc in 3/4 view with red/white pinwheel interior
    w = C["white"]
    r = C["red"]
    con = C["concrete"]

    # Top and bottom rounded edges (2px wide)
    px(img, x0 + 1, y0, r[0] if not flip else w[0])
    px(img, x0 + 2, y0, w[0] if not flip else r[0])
    px(img, x0 + 1, y0 + 3, con[0] if not flip else r[0])
    px(img, x0 + 2, y0 + 3, r[0] if not flip else con[0])

    # Left and right rounded edges (2px tall)
    px(img, x0, y0 + 1, w[0] if not flip else r[0])
    px(img, x0, y0 + 2, r[0] if not flip else w[0])
    px(img, x0 + 3, y0 + 1, r[0] if not flip else w[0])
    px(img, x0 + 3, y0 + 2, con[0] if not flip else r[0])

    # 2x2 pinwheel interior
    if not flip:
        px(img, x0 + 1, y0 + 1, r[4])
        px(img, x0 + 2, y0 + 1, w[6])
        px(img, x0 + 1, y0 + 2, w[5])
        px(img, x0 + 2, y0 + 2, r[3])
    else:
        px(img, x0 + 1, y0 + 1, w[6])
        px(img, x0 + 2, y0 + 1, r[4])
        px(img, x0 + 1, y0 + 2, r[3])
        px(img, x0 + 2, y0 + 2, w[5])


def make_peppermint_marble_slab() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = C["white"]
    con = C["concrete"]
    pav = C["pavement"]
    asp = C["asphalt"]
    red = C["red"]
    pnk = C["pink"]
    stl = C["steel"]
    wd = C["wood"]
    ced = C["cedar"]

    # 1. Ground contact shadows & recessed under-slab shadow
    hline(img, 3, 29, 14, asp[0])
    hline(img, 3, 8, 15, asp[0])
    hline(img, 23, 29, 15, asp[0])
    hline(img, 9, 22, 13, pav[0])

    # Left carved marble block foot (x=3..8, y=13..14)
    px(img, 3, 13, con[0])
    px(img, 4, 13, w[4])
    px(img, 5, 13, w[3])
    px(img, 6, 13, w[3])
    px(img, 7, 13, w[1])
    px(img, 8, 13, con[0])
    hline(img, 3, 8, 14, con[0])
    px(img, 4, 14, con[1])
    px(img, 5, 14, con[1])

    # Right carved marble block foot (x=23..28, y=13..14)
    px(img, 23, 13, con[0])
    px(img, 24, 13, w[3])
    px(img, 25, 13, w[2])
    px(img, 26, 13, w[1])
    px(img, 27, 13, con[2])
    px(img, 28, 13, con[0])
    hline(img, 23, 28, 14, con[0])

    # 2. White marble slab top plane (x=1..30, y=3..9)
    hline(img, 2, 29, 3, w[0])
    for y in range(4, 10):
        px(img, 1, y, w[0] if y <= 7 else con[1])
        px(img, 30, y, con[1] if y <= 6 else con[0])
        for x in range(2, 30):
            if x + y <= 14:
                px(img, x, y, w[6])
            elif x + y <= 26:
                px(img, x, y, w[5])
            else:
                px(img, x, y, w[4])

    # Top-front bevel highlight along y=9
    hline(img, 2, 18, 9, w[6])
    hline(img, 19, 26, 9, w[5])
    hline(img, 27, 29, 9, w[3])

    # Organic delicate marble veining across top surface
    for vx, vy, vc in [
        (3, 7, w[3]), (4, 8, pnk[4]), (5, 8, w[3]),
        (14, 4, w[3]), (15, 4, w[4]), (15, 5, w[3]), (16, 5, pnk[4]),
        (20, 4, w[3]), (21, 4, w[2]), (22, 5, w[3]), (23, 6, w[2]), (23, 7, w[3]),
    ]:
        px(img, vx, vy, vc)

    # 3. Thick marble slab front vertical face (x=1..30, y=10..12)
    draw.rectangle([1, 10, 1, 12], fill=con[0])
    draw.rectangle([30, 10, 30, 12], fill=con[0])
    hline(img, 2, 16, 10, w[3])
    hline(img, 17, 25, 10, w[2])
    hline(img, 26, 29, 10, w[1])

    hline(img, 2, 14, 11, w[2])
    hline(img, 15, 24, 11, w[1])
    hline(img, 25, 29, 11, con[2])

    hline(img, 2, 29, 12, con[0])

    # Veins continuing down front face
    px(img, 6, 10, w[1])
    px(img, 7, 11, w[0])
    px(img, 23, 10, w[1])
    px(img, 24, 11, con[1])

    # 4. Red-and-white striped peppermint candy log (x=2..13, y=2..7)
    # Cast shadow on marble
    hline(img, 3, 13, 8, w[2])

    # Rounded left end cap (x=2, y=3..6)
    px(img, 2, 3, red[0])
    px(img, 2, 4, red[3])
    px(img, 2, 5, red[2])
    px(img, 2, 6, red[0])

    # Diagonal barber-pole striped cylinder body (x=3..10, y=2..7)
    for x in range(3, 11):
        for y in range(2, 8):
            s = (x + y) % 4
            is_red = s in (0, 1)
            if y == 2:
                px(img, x, y, red[0] if is_red else w[0])
            elif y == 3:
                if is_red:
                    px(img, x, y, red[5] if s == 0 else red[4])
                else:
                    px(img, x, y, w[6])
            elif y == 4:
                px(img, x, y, red[3] if is_red else w[5])
            elif y == 5:
                px(img, x, y, red[2] if is_red else w[3])
            elif y == 6:
                px(img, x, y, red[1] if is_red else w[1])
            elif y == 7:
                px(img, x, y, red[0] if is_red else con[0])

    # Cut circular cross-section face on right end of log (x=11..13, y=2..7)
    px(img, 11, 2, red[0])
    px(img, 12, 2, w[0])
    px(img, 11, 7, w[0])
    px(img, 12, 7, red[0])
    px(img, 13, 3, w[0])
    px(img, 13, 4, red[0])
    px(img, 13, 5, w[0])
    px(img, 13, 6, con[0])

    # Swirl quadrants inside cut end (x=11..12, y=3..6)
    px(img, 11, 3, red[4])
    px(img, 12, 3, w[6])
    px(img, 11, 4, w[6])
    px(img, 12, 4, red[4])
    px(img, 11, 5, red[3])
    px(img, 12, 5, w[5])
    px(img, 11, 6, w[4])
    px(img, 12, 6, red[2])

    # 5. Three cut round peppermint candy slices (back-to-front)
    draw_peppermint_slice(img, 15, 3, flip=False)
    draw_peppermint_slice(img, 14, 6, flip=True)
    draw_peppermint_slice(img, 19, 6, flip=False)

    # 6. Small knife beside slices on right side of slab (x=24..29, y=1..9)
    # Wooden handle (back-right, x=26..29, y=1..4)
    px(img, 27, 1, wd[0])
    px(img, 28, 1, wd[0])
    px(img, 26, 2, wd[0])
    px(img, 27, 2, ced[5])
    px(img, 28, 2, wd[4])
    px(img, 29, 2, wd[0])
    px(img, 26, 3, wd[0])
    px(img, 27, 3, ced[4])
    px(img, 28, 3, wd[3])
    px(img, 29, 3, wd[0])
    px(img, 26, 4, wd[0])
    px(img, 27, 4, wd[3])
    px(img, 28, 4, wd[0])

    # Steel blade pointing forward-left (x=24..28, y=4..9)
    px(img, 25, 4, stl[1])
    px(img, 26, 4, stl[5])

    px(img, 25, 5, stl[0])
    px(img, 26, 5, stl[6])
    px(img, 27, 5, stl[4])
    px(img, 28, 5, stl[0])

    px(img, 24, 6, stl[0])
    px(img, 25, 6, stl[6])
    px(img, 26, 6, stl[4])
    px(img, 27, 6, stl[0])

    px(img, 24, 7, stl[0])
    px(img, 25, 7, stl[6])
    px(img, 26, 7, stl[3])
    px(img, 27, 7, stl[0])

    px(img, 24, 8, stl[0])
    px(img, 25, 8, stl[5])
    px(img, 26, 8, stl[0])

    px(img, 24, 9, stl[0])
    px(img, 25, 9, stl[1])

    return img


def make_blackberry_dye_skein() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ink = C["ink"]
    pnk = C["pink"]
    rt = C["rooftile"]
    wd = C["wood"]
    ced = C["cedar"]
    crm = C["cream"]
    nav = C["navy"]
    fol = C["foliage"]
    asp = C["asphalt"]
    pav = C["pavement"]

    # 1. Contact shadows on ground plane
    hline(img, 4, 12, 15, asp[0])
    px(img, 3, 14, pav[0])
    px(img, 13, 14, pav[0])
    hline(img, 20, 27, 14, asp[0])
    px(img, 28, 14, pav[0])

    # 2. Short wooden peg back mount (x=6..10, y=0..1)
    hline(img, 7, 9, 0, wd[0])
    px(img, 6, 1, wd[0])
    px(img, 7, 1, ced[5])
    px(img, 8, 1, ced[4])
    px(img, 9, 1, wd[5])
    px(img, 10, 1, wd[0])

    # 3. Twisted hank of deep purple yarn hanging over the wooden peg (x=2..14, y=1..14)
    # Top shoulders & arch draping over peg neck (y=1..2)
    px(img, 4, 1, ink[0])
    px(img, 5, 1, ink[0])
    px(img, 11, 1, ink[0])
    px(img, 12, 1, ink[0])

    yarn_y2 = [
        (3, ink[0]), (4, pnk[2]), (5, pnk[3]), (6, pnk[2]),
        (7, pnk[3]), (8, pnk[2]), (9, pnk[1]), (10, pnk[2]),
        (11, pnk[1]), (12, rt[1]), (13, ink[0]),
    ]
    for x, col in yarn_y2:
        px(img, x, 2, col)

    # Left & right yarn bundles flanking the protruding wooden peg knob (y=3..6)
    left_arm = [
        (3, 3, ink[0]), (4, 3, pnk[3]), (5, 3, pnk[2]),
        (3, 4, ink[0]), (4, 4, pnk[2]), (5, 4, pnk[1]),
        (3, 5, ink[0]), (4, 5, pnk[3]), (5, 5, pnk[2]),
        (4, 6, ink[0]), (5, 6, pnk[2]), (6, 6, pnk[3]),
    ]
    right_arm = [
        (11, 3, pnk[2]), (12, 3, pnk[1]), (13, 3, ink[0]),
        (11, 4, pnk[1]), (12, 4, rt[1]), (13, 4, ink[0]),
        (11, 5, pnk[2]), (12, 5, pnk[1]), (13, 5, ink[0]),
        (10, 6, pnk[1]), (11, 6, rt[1]), (12, 6, ink[0]),
    ]
    for x, y, col in left_arm + right_arm:
        px(img, x, y, col)

    # Protruding cylindrical wooden peg front knob (x=6..10, y=3..6) in 3/4 view
    px(img, 6, 3, wd[0])
    px(img, 7, 3, ced[5])
    px(img, 8, 3, ced[4])
    px(img, 9, 3, wd[5])
    px(img, 10, 3, wd[0])

    px(img, 6, 4, wd[0])
    px(img, 7, 4, ced[6])
    px(img, 8, 4, ced[5])
    px(img, 9, 4, ced[3])
    px(img, 10, 4, wd[0])

    px(img, 6, 5, wd[0])
    px(img, 7, 5, ced[4])
    px(img, 8, 5, wd[5])
    px(img, 9, 5, wd[3])
    px(img, 10, 5, wd[0])

    hline(img, 7, 9, 6, wd[0])

    # Figure-8 diagonal twist waist of yarn hank (y=7..9)
    twist_pixels = [
        (4, 7, ink[0]), (5, 7, pnk[2]), (6, 7, pnk[3]), (7, 7, pnk[2]),
        (8, 7, ink[0]), (9, 7, pnk[2]), (10, 7, pnk[1]), (11, 7, rt[1]), (12, 7, ink[0]),

        (4, 8, ink[0]), (5, 8, pnk[1]), (6, 8, pnk[2]), (7, 8, pnk[3]),
        (8, 8, pnk[2]), (9, 8, pnk[1]), (10, 8, ink[0]), (11, 8, pnk[1]), (12, 8, ink[0]),

        (3, 9, ink[0]), (4, 9, pnk[2]), (5, 9, pnk[1]), (6, 9, ink[0]),
        (7, 9, pnk[1]), (8, 9, pnk[3]), (9, 9, pnk[2]), (10, 9, pnk[1]),
        (11, 9, rt[1]), (12, 9, pnk[0]), (13, 9, ink[0]),
    ]
    for x, y, col in twist_pixels:
        px(img, x, y, col)

    # Plump lower twisted yarn loop with open center eyelet at (7..8, 11) (y=10..14)
    lower_loop = [
        (2, 10, ink[0]), (3, 10, pnk[3]), (4, 10, pnk[2]), (5, 10, pnk[1]), (6, 10, rt[0]),
        (7, 10, ink[0]), (8, 10, ink[0]),
        (9, 10, pnk[2]), (10, 10, pnk[3]), (11, 10, pnk[2]), (12, 10, pnk[1]), (13, 10, ink[0]),

        (2, 11, ink[0]), (3, 11, pnk[2]), (4, 11, pnk[3]), (5, 11, pnk[1]), (6, 11, ink[0]),
        # (7, 11) and (8, 11) remain transparent (alpha=0) loop opening
        (9, 11, ink[0]), (10, 11, pnk[2]), (11, 11, pnk[2]), (12, 11, rt[1]), (13, 11, pnk[0]), (14, 11, ink[0]),

        (2, 12, ink[0]), (3, 12, pnk[1]), (4, 12, pnk[2]), (5, 12, pnk[3]), (6, 12, pnk[1]),
        (7, 12, ink[0]), (8, 12, ink[0]),
        (9, 12, pnk[2]), (10, 12, pnk[3]), (11, 12, pnk[1]), (12, 12, rt[1]), (13, 12, pnk[0]), (14, 12, ink[0]),

        (3, 13, ink[0]), (4, 13, rt[1]), (5, 13, pnk[1]), (6, 13, pnk[2]), (7, 13, pnk[1]),
        (8, 13, rt[1]), (9, 13, pnk[2]), (10, 13, pnk[1]), (11, 13, rt[1]), (12, 13, pnk[0]), (13, 13, ink[0]),
    ]
    for x, y, col in lower_loop:
        px(img, x, y, col)
    hline(img, 4, 12, 14, ink[0])

    # 4. Small bowl of blackberries beside it (x=17..30, y=4..13)
    # Green berry leaf sprig at top-left of bowl (x=17..20, y=4..6)
    px(img, 18, 4, fol[0])
    px(img, 19, 4, fol[0])
    px(img, 17, 5, fol[0])
    px(img, 18, 5, fol[5])
    px(img, 19, 5, fol[4])
    px(img, 20, 5, fol[1])
    px(img, 18, 6, fol[3])
    px(img, 19, 6, fol[1])

    # Clustered plump blackberries mounded in the bowl (x=19..28, y=4..8)
    berries = [
        # Top-center berry
        (21, 4, ink[0]), (22, 4, ink[0]), (23, 4, ink[0]),
        (21, 5, nav[5]), (22, 5, ink[2]), (23, 5, rt[1]),
        (21, 6, nav[2]), (22, 6, rt[1]), (23, 6, ink[0]),
        # Top-right berry
        (25, 4, ink[0]), (26, 4, ink[0]),
        (24, 5, ink[0]), (25, 5, nav[5]), (26, 5, ink[2]), (27, 5, ink[0]),
        (24, 6, nav[2]), (25, 6, rt[1]), (26, 6, ink[1]), (27, 6, ink[0]),
        # Front-left berry
        (19, 6, ink[0]), (20, 6, nav[5]),
        (19, 7, nav[2]), (20, 7, rt[1]), (21, 7, ink[0]),
        (20, 8, ink[1]), (21, 8, rt[1]),
        # Front-center berry
        (22, 7, nav[5]), (23, 7, nav[2]), (24, 7, rt[1]), (25, 7, ink[0]),
        (22, 8, rt[1]), (23, 8, ink[2]), (24, 8, ink[1]),
        # Front-right berry
        (26, 7, nav[4]), (27, 7, ink[2]), (28, 7, ink[0]),
        (25, 8, ink[0]), (26, 8, rt[1]), (27, 8, ink[1]), (28, 8, ink[0]),
    ]
    for x, y, col in berries:
        px(img, x, y, col)

    # Cream stoneware bowl in 3/4 top-down view (x=17..30, y=7..13)
    bowl_pixels = [
        # Side rim ears wrapping around berry heap
        (17, 7, crm[0]), (18, 7, crm[5]), (29, 7, crm[3]), (30, 7, crm[0]),
        (17, 8, crm[0]), (18, 8, crm[6]), (19, 8, crm[5]), (29, 8, crm[2]), (30, 8, crm[0]),
        # Front elliptical rim lip (y=9)
        (17, 9, crm[0]), (18, 9, crm[6]), (19, 9, crm[6]), (20, 9, crm[6]), (21, 9, crm[6]),
        (22, 9, crm[6]), (23, 9, crm[5]), (24, 9, crm[5]), (25, 9, crm[5]), (26, 9, crm[4]),
        (27, 9, crm[3]), (28, 9, crm[3]), (29, 9, crm[2]), (30, 9, crm[0]),
        # Upper curved front wall (y=10)
        (18, 10, crm[0]), (19, 10, crm[5]), (20, 10, crm[5]), (21, 10, crm[5]),
        (22, 10, crm[4]), (23, 10, crm[4]), (24, 10, crm[4]), (25, 10, crm[3]),
        (26, 10, crm[3]), (27, 10, crm[2]), (28, 10, crm[1]), (29, 10, crm[0]),
        # Mid curved belly (y=11)
        (19, 11, crm[0]), (20, 11, crm[4]), (21, 11, crm[4]), (22, 11, crm[3]),
        (23, 11, crm[3]), (24, 11, crm[3]), (25, 11, crm[2]), (26, 11, crm[2]),
        (27, 11, crm[1]), (28, 11, crm[0]),
        # Lower taper & foot ring (y=12)
        (20, 12, crm[0]), (21, 12, crm[3]), (22, 12, crm[3]), (23, 12, crm[2]),
        (24, 12, crm[2]), (25, 12, crm[1]), (26, 12, crm[1]), (27, 12, crm[0]),
    ]
    for x, y, col in bowl_pixels:
        px(img, x, y, col)
    hline(img, 21, 26, 13, crm[0])

    return img


def main() -> None:
    random.seed(0)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-peppermint-marble-slab": (make_peppermint_marble_slab(), (32, 16)),
        "fa-blackberry-dye-skein": (make_blackberry_dye_skein(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()