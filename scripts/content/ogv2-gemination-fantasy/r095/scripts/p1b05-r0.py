import math
import os
import pathlib
import random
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {(rgba[0], rgba[1], rgba[2]) for shades in PAL.values() for rgba in shades}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def frect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def draw_watchmans_cape_roll():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    aka = PAL["aka"]
    wood = PAL["wood"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Opaque contact shadow beneath the low seat roll
    hline(img, 3, 28, 14, asp[1])
    hline(img, 5, 26, 14, ink[0])
    px(img, 2, 13, asp[1])
    px(img, 29, 13, asp[1])

    # Main rolled russet cape cylinder (x = 9..29, y = 2..13)
    # Top plane (y = 2..6, ~40% of roll height) and front face (y = 7..13)
    for x in range(9, 29):
        cinched = (12 <= x <= 15) or (21 <= x <= 24)
        y_top = 3 if cinched else 2
        px(img, x, y_top, aka[0])
        px(img, x, 13, aka[0])

        if not cinched:
            right_fade = 1 if x >= 26 else 0
            px(img, x, 3, aka[5 - right_fade])
            px(img, x, 4, aka[5 - right_fade])
            px(img, x, 5, aka[6 - right_fade] if x <= 20 else aka[5 - right_fade])
            px(img, x, 6, aka[5 - right_fade])
            px(img, x, 7, aka[4])
            px(img, x, 8, aka[4 - right_fade])
            px(img, x, 9, aka[3])
            px(img, x, 10, aka[1] if x % 5 != 0 else aka[2])  # lengthwise rolled cloth edge seam
            px(img, x, 11, aka[2])
            px(img, x, 12, aka[1])

    # Puff highlights & rolled-cloth fold creases on seat sections
    hline(img, 10, 11, 3, aka[6])
    hline(img, 17, 19, 3, aka[6])
    hline(img, 18, 20, 4, aka[3])
    hline(img, 25, 26, 4, aka[3])
    hline(img, 17, 19, 6, aka[6])
    hline(img, 16, 20, 9, aka[4])  # lit lip right above tucked cape seam
    hline(img, 25, 26, 9, aka[4])

    # Gather creases & strap pinch shadows on cloth adjacent to straps
    for sx in (16, 25):
        vline(img, sx, 6, 11, aka[2])
        px(img, sx, 4, aka[4])
        px(img, sx + 1, 7, aka[3])
    px(img, 11, 7, aka[3])
    px(img, 20, 8, aka[3])

    # Coiled spiral cloth end on the right (x = 27..30, y = 3..12)
    vline(img, 27, 4, 11, aka[2])
    px(img, 29, 3, aka[0])
    px(img, 29, 12, aka[0])
    vline(img, 30, 5, 10, aka[0])
    spiral_end = [
        (28, 3, aka[0]), (28, 4, aka[4]), (29, 4, aka[0]),
        (28, 5, aka[5]), (29, 5, aka[1]),
        (28, 6, aka[1]), (29, 6, aka[4]),
        (28, 7, aka[4]), (29, 7, aka[1]),
        (28, 8, aka[1]), (29, 8, aka[3]),
        (28, 9, aka[3]), (29, 9, aka[1]),
        (28, 10, aka[2]), (29, 10, aka[2]),
        (28, 11, aka[1]), (29, 11, aka[0]),
    ]
    for sx, sy, col in spiral_end:
        px(img, sx, sy, col)

    # Two broad leather straps cinching the cape roll (x = 12..15 and x = 21..24)
    for bx in (12, 21):
        hline(img, bx, bx + 3, 3, wood[0])
        hline(img, bx, bx + 3, 13, wood[0])
        vline(img, bx, 4, 12, wood[0])
        vline(img, bx + 3, 4, 12, wood[0])
        # Top plane of broad leather strap
        vline(img, bx + 1, 4, 6, wood[5])
        vline(img, bx + 2, 4, 6, wood[4])
        px(img, bx + 1, 5, wood[6])
        # Front face of broad leather strap
        vline(img, bx + 1, 7, 11, wood[4])
        vline(img, bx + 2, 7, 11, wood[3])
        px(img, bx + 1, 12, wood[2])
        px(img, bx + 2, 12, wood[1])
        # Sturdy brass buckle on front face (y = 8..10)
        px(img, bx, 8, yel[1])
        px(img, bx + 1, 8, yel[5])
        px(img, bx + 2, 8, yel[4])
        px(img, bx + 3, 8, yel[0])
        px(img, bx, 9, yel[3])
        px(img, bx + 1, 9, wood[1])
        px(img, bx + 2, 9, yel[5])
        px(img, bx + 3, 9, yel[2])
        px(img, bx, 10, yel[0])
        px(img, bx + 1, 10, yel[3])
        px(img, bx + 2, 10, yel[2])
        px(img, bx + 3, 10, yel[0])

    # Empty hood folded over the left end with its dark opening facing forward (x = 1..10, y = 1..13)
    # Outer silhouette & draped overlap contour
    hline(img, 4, 8, 1, aka[0])
    px(img, 3, 2, aka[0])
    px(img, 2, 3, aka[0])
    px(img, 2, 4, aka[0])
    px(img, 9, 2, aka[0])
    px(img, 10, 3, aka[0])
    px(img, 10, 4, aka[0])
    vline(img, 1, 5, 11, aka[0])
    px(img, 2, 12, aka[0])
    hline(img, 3, 8, 13, aka[0])
    px(img, 9, 12, aka[0])
    vline(img, 10, 5, 10, aka[0])
    px(img, 9, 11, aka[0])

    # Folded hood top plane (y = 2..4) with soft diagonal empty-cloth fold
    hline(img, 4, 6, 2, aka[6])
    hline(img, 7, 8, 2, aka[5])
    hline(img, 3, 5, 3, aka[6])
    px(img, 6, 3, aka[4])
    hline(img, 7, 8, 3, aka[5])
    px(img, 9, 3, aka[4])
    hline(img, 3, 4, 4, aka[5])
    px(img, 5, 4, aka[3])
    hline(img, 6, 8, 4, aka[5])
    px(img, 9, 4, aka[4])

    # Thick arched cowl brim framing the front-facing hood opening (y = 5..12)
    px(img, 2, 5, aka[5])
    hline(img, 3, 6, 5, aka[6])
    hline(img, 7, 8, 5, aka[5])
    px(img, 9, 5, aka[4])

    # Left cowl cheek
    vline(img, 2, 6, 8, aka[5])
    vline(img, 2, 9, 10, aka[4])
    px(img, 2, 11, aka[3])
    vline(img, 3, 6, 7, aka[6])
    vline(img, 3, 8, 9, aka[4])
    vline(img, 3, 10, 11, aka[3])

    # Right cowl cheek draped over roll front
    vline(img, 8, 6, 8, aka[4])
    vline(img, 8, 9, 10, aka[3])
    px(img, 8, 11, yel[4])  # small guard throat clasp
    vline(img, 9, 6, 8, aka[3])
    vline(img, 9, 9, 10, aka[2])

    # Lower collar lip beneath opening
    hline(img, 4, 7, 11, aka[3])
    px(img, 4, 11, aka[4])
    px(img, 3, 12, aka[1])
    hline(img, 4, 7, 12, aka[2])
    px(img, 8, 12, aka[1])

    # Dark cavernous hood opening facing forward (x = 4..7, y = 6..10)
    px(img, 4, 6, aka[3])
    px(img, 5, 6, ink[0])
    px(img, 6, 6, ink[0])
    px(img, 7, 6, aka[2])
    hline(img, 4, 7, 7, ink[0])
    hline(img, 4, 6, 8, ink[0])
    px(img, 7, 8, aka[0])
    hline(img, 4, 5, 9, aka[0])
    hline(img, 6, 7, 9, aka[1])
    px(img, 4, 10, aka[2])
    hline(img, 5, 6, 10, aka[1])
    px(img, 7, 10, aka[2])

    return img


def draw_split_mine_bell_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pav = PAL["pavement"]
    cha = PAL["cha"]
    soil = PAL["soil"]
    mid = PAL["midori"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Contact shadow under stone chock
    hline(img, 5, 26, 30, asp[1])
    hline(img, 7, 24, 30, ink[0])
    px(img, 4, 29, asp[1])
    px(img, 27, 29, asp[1])

    # Stone chock cradle (x = 4..27, y = 20..29)
    # Left chock wedge top plane (y = 20..22)
    hline(img, 5, 9, 20, pav[0])
    px(img, 4, 21, pav[0])
    hline(img, 5, 8, 21, pav[6])
    px(img, 9, 21, pav[5])
    px(img, 10, 21, pav[0])
    px(img, 4, 22, pav[0])
    hline(img, 5, 8, 22, pav[5])
    px(img, 9, 22, pav[6])
    px(img, 10, 22, pav[0])

    # Right chock wedge top plane (y = 20..22)
    hline(img, 22, 26, 20, pav[0])
    px(img, 21, 21, pav[0])
    hline(img, 22, 25, 21, pav[5])
    px(img, 26, 21, pav[4])
    px(img, 27, 21, pav[0])
    px(img, 21, 22, pav[0])
    px(img, 22, 22, pav[5])
    hline(img, 23, 26, 22, pav[4])
    px(img, 27, 22, pav[0])

    # Stone chock front body & U-shaped notch base (y = 23..29)
    vline(img, 4, 23, 28, pav[0])
    vline(img, 27, 23, 28, pav[0])
    hline(img, 5, 26, 29, pav[0])
    frect(img, 5, 23, 10, 28, pav[3])
    frect(img, 21, 23, 26, 28, pav[2])
    frect(img, 11, 26, 20, 28, pav[2])

    # Stone chock bevel highlights, shading & masonry texture
    hline(img, 5, 8, 23, pav[6])
    px(img, 9, 23, pav[4])
    px(img, 22, 23, pav[5])
    hline(img, 23, 26, 23, pav[3])
    frect(img, 5, 24, 7, 26, pav[4])
    vline(img, 5, 24, 27, pav[5])
    hline(img, 5, 10, 28, pav[2])
    hline(img, 12, 19, 28, pav[1])
    hline(img, 21, 26, 28, pav[1])
    vline(img, 26, 24, 28, pav[1])
    hline(img, 12, 19, 26, pav[1])
    # Chiseled stone block joints
    px(img, 7, 26, pav[1])
    px(img, 8, 26, pav[1])
    px(img, 8, 27, pav[4])
    px(img, 24, 25, pav[1])
    px(img, 24, 26, pav[3])
    vline(img, 14, 27, 28, pav[1])
    px(img, 15, 27, pav[3])

    # Inverted flared bronze bell body resting mouth-up in the chock (y = 13..25)
    bell_bounds = {
        13: (5, 26),
        14: (5, 26),
        15: (6, 25),
        16: (7, 24),
        17: (8, 23),
        18: (8, 23),
        19: (9, 22),
        20: (9, 22),
        21: (9, 22),
        22: (10, 21),
        23: (10, 21),
        24: (11, 20),
        25: (12, 19),
    }
    for y, (xl, xr) in bell_bounds.items():
        px(img, xl, y, cha[0])
        px(img, xr, y, cha[0])
        span = xr - xl - 1
        for x in range(xl + 1, xr):
            t = (x - (xl + 1)) / max(1, span - 1)
            if t < 0.12:
                col = cha[4]
            elif t < 0.34:
                col = cha[6]
            elif t < 0.55:
                col = cha[5]
            elif t < 0.76:
                col = cha[4]
            elif t < 0.90:
                col = cha[3]
            else:
                col = cha[2]
            # Cast bronze decorative rings at y = 16 and y = 20
            if y in (16, 20):
                if t < 0.42:
                    col = cha[7] if t >= 0.14 else cha[5]
                elif t < 0.75:
                    col = cha[5]
                else:
                    col = cha[3]
            # Shadow under flared lip at y = 15 and deep chock seat at y = 24
            elif y == 15:
                col = cha[3] if t < 0.5 else cha[2]
            elif y == 24:
                col = cha[3] if t < 0.45 else cha[2]
            px(img, x, y, col)

    # Bottom outline of bell crown seated inside the stone chock notch
    hline(img, 12, 19, 25, cha[0])
    # Stone chock wedge cheeks gripping the lower bell sides in 3/4 view
    px(img, 10, 23, pav[0])
    px(img, 9, 23, pav[5])
    px(img, 11, 24, pav[0])
    px(img, 10, 24, pav[4])
    px(img, 11, 25, pav[0])
    px(img, 21, 23, pav[0])
    px(img, 22, 23, pav[4])
    px(img, 20, 24, pav[0])
    px(img, 21, 24, pav[3])
    px(img, 20, 25, pav[0])

    # Flared open mouth top plane (ellipse y = 9..14, x = 5..26) filled with mine soil
    hline(img, 10, 21, 9, cha[0])
    hline(img, 7, 9, 10, cha[0])
    hline(img, 10, 15, 10, cha[5])
    hline(img, 16, 21, 10, cha[4])
    hline(img, 22, 24, 10, cha[0])

    px(img, 6, 11, cha[0])
    px(img, 7, 11, cha[6])
    px(img, 8, 11, cha[5])
    px(img, 9, 11, soil[0])
    hline(img, 10, 21, 11, soil[1])
    px(img, 22, 11, soil[0])
    px(img, 23, 11, cha[4])
    px(img, 24, 11, cha[3])
    px(img, 25, 11, cha[0])

    px(img, 5, 12, cha[0])
    px(img, 6, 12, cha[7])
    px(img, 7, 12, cha[5])
    px(img, 8, 12, soil[0])
    hline(img, 9, 16, 12, soil[2])
    hline(img, 17, 22, 12, soil[1])
    px(img, 23, 12, soil[0])
    px(img, 24, 12, cha[4])
    px(img, 25, 12, cha[3])
    px(img, 26, 12, cha[0])

    px(img, 5, 13, cha[0])
    px(img, 6, 13, cha[7])
    px(img, 7, 13, cha[6])
    px(img, 8, 13, cha[5])
    hline(img, 9, 22, 13, soil[0])
    hline(img, 11, 18, 13, soil[1])
    px(img, 23, 13, cha[4])
    px(img, 24, 13, cha[4])
    px(img, 25, 13, cha[3])
    px(img, 26, 13, cha[0])

    # Front bronze rim of the upward-facing mouth (y = 14)
    px(img, 5, 14, cha[0])
    hline(img, 6, 8, 14, cha[6])
    hline(img, 9, 14, 14, cha[7])
    hline(img, 15, 19, 14, cha[6])
    hline(img, 20, 23, 14, cha[5])
    hline(img, 24, 25, 14, cha[3])
    px(img, 26, 14, cha[0])
    # Underside contour of flared front lip
    hline(img, 8, 14, 15, cha[5])
    hline(img, 18, 23, 15, cha[3])

    # Soil texture crumbs
    px(img, 13, 12, soil[3])
    px(img, 18, 11, soil[2])
    px(img, 19, 12, mid[2])

    # Prominent split running down the flared front from the front rim (y = 14..23)
    split_pixels = [
        (16, 14, ink[0]), (17, 14, ink[0]), (18, 14, cha[7]),
        (16, 15, ink[0]), (17, 15, ink[0]), (18, 15, cha[7]),
        (16, 16, ink[0]), (17, 16, cha[7]),
        (15, 17, cha[0]), (16, 17, ink[0]), (17, 17, cha[6]),
        (15, 18, ink[0]), (16, 18, cha[6]),
        (15, 19, ink[0]), (16, 19, cha[6]),
        (15, 20, cha[0]), (16, 20, ink[0]), (17, 20, cha[6]),
        (16, 21, ink[0]), (17, 21, cha[5]),
        (16, 22, cha[0]), (17, 22, cha[5]),
        (16, 23, cha[0]),
    ]
    for sx, sy, col in split_pixels:
        px(img, sx, sy, col)

    # Three pale cave fern fronds rising distinctly from the soil-filled rim
    fern_interior = {
        # Left arching frond (fiddlehead curl on far left)
        (11, 12): 4, (10, 11): 5, (9, 10): 5, (8, 9): 6, (7, 8): 6,
        (6, 7): 7, (5, 6): 7, (4, 5): 7, (3, 5): 6, (3, 6): 5,
        (9, 8): 6, (8, 7): 7, (7, 6): 7, (6, 5): 7, (5, 4): 7,
        (8, 11): 4, (7, 10): 5, (6, 9): 6, (5, 8): 6, (4, 7): 6,
        # Center tall frond
        (15, 11): 4, (15, 10): 5, (15, 9): 5, (15, 8): 6, (15, 7): 6,
        (15, 6): 7, (15, 5): 7, (16, 4): 7, (16, 3): 7, (16, 2): 7,
        (17, 2): 6, (17, 3): 5,
        (14, 9): 6, (13, 7): 7, (14, 7): 6, (13, 5): 7, (14, 5): 7, (15, 3): 7,
        (16, 9): 5, (16, 7): 6, (17, 7): 5, (16, 5): 6, (17, 5): 5,
        # Right arching frond (fiddlehead curl on far right)
        (20, 12): 4, (21, 11): 4, (22, 10): 5, (23, 9): 5, (24, 8): 6,
        (25, 7): 6, (26, 6): 6, (27, 5): 6, (28, 5): 5, (28, 6): 4,
        (22, 8): 6, (23, 7): 7, (24, 6): 7, (25, 5): 7, (26, 4): 6,
        (23, 11): 4, (24, 10): 5, (25, 9): 5, (26, 8): 5, (27, 7): 5,
    }

    # Outline all three fern fronds with midori[0], grounding bases in soil[0]
    for (fx, fy) in fern_interior:
        for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)):
            if (nx, ny) not in fern_interior:
                if ny == 13 and nx in (11, 20):
                    px(img, nx, ny, soil[0])
                elif ny == 12 and nx == 15:
                    px(img, nx, ny, soil[0])
                else:
                    px(img, nx, ny, mid[0])

    for (fx, fy), shade_idx in fern_interior.items():
        px(img, fx, fy, mid[shade_idx])

    return img


def _draw_rolled_map(img, x0, y_top, y_bottom):
    crm = PAL["cream"]
    teal = PAL["teal"]
    aka = PAL["aka"]

    # Broad 7px-wide rolled parchment map (x0 .. x0+6)
    # Elliptical coiled spiral top plane (y_top .. y_top+4)
    hline(img, x0 + 1, x0 + 5, y_top, crm[0])

    spiral_rows = [
        [0, 6, 6, 5, 4, 3, 0],
        [0, 6, 1, 1, 2, 4, 0],
        [0, 5, 2, 6, 5, 3, 0],
        [0, 3, 4, 3, 2, 1, 0],
    ]
    for dy, row in enumerate(spiral_rows, start=1):
        for dx, idx in enumerate(row):
            px(img, x0 + dx, y_top + dy, crm[idx])

    # Vertical map cylinder body peeking above open pannier top
    body_shades = [0, 5, 6, 5, 2, 3, 0]  # dx=4 is the outer parchment overlap edge
    for y in range(y_top + 5, y_bottom + 1):
        for dx, idx in enumerate(body_shades):
            px(img, x0 + dx, y, crm[idx])

    # Subtle map cartography lines & cord hint on peeking parchment cylinder
    if y_top + 6 <= y_bottom:
        px(img, x0 + 2, y_top + 6, teal[3])
        px(img, x0 + 3, y_top + 7, teal[2])
    if y_top + 8 <= y_bottom:
        px(img, x0 + 2, y_top + 8, aka[4])


def _draw_pannier_back_and_cavity(img, x0):
    ibu = PAL["ibushi"]
    # x0..x0+12 (13px wide), open top plane y = 8..13
    hline(img, x0 + 1, x0 + 11, 8, ibu[0])
    px(img, x0, 9, ibu[0])
    hline(img, x0 + 1, x0 + 7, 9, ibu[6])
    hline(img, x0 + 8, x0 + 11, 9, ibu[5])
    px(img, x0 + 12, 9, ibu[0])

    for y in range(10, 13):
        px(img, x0, y, ibu[0])
        px(img, x0 + 1, y, ibu[6])
        hline(img, x0 + 2, x0 + 10, y, ibu[0] if y < 12 else ibu[1])
        px(img, x0 + 11, y, ibu[4])
        px(img, x0 + 12, y, ibu[0])


def _draw_pannier_front_slab(img, x0, right_unit=False):
    ibu = PAL["ibushi"]
    shift = 1 if right_unit else 0

    # Front rim of open top (y = 13..14) clipping bottom of rolled map cleanly
    px(img, x0, 13, ibu[0])
    hline(img, x0 + 1, x0 + 6, 13, ibu[7 - shift])
    hline(img, x0 + 7, x0 + 11, 13, ibu[5 - shift])
    px(img, x0 + 12, 13, ibu[0])
    # Small cast shadow on front stone rim right of the map cylinder
    px(img, x0 + 9, 13, ibu[3])
    px(img, x0 + 10, 13, ibu[2])

    px(img, x0, 14, ibu[0])
    hline(img, x0 + 1, x0 + 6, 14, ibu[4 - shift])
    hline(img, x0 + 7, x0 + 11, 14, ibu[3 - shift])
    px(img, x0 + 12, 14, ibu[0])

    # Slab-sided front face (y = 15..28)
    vline(img, x0, 15, 27, ibu[0])
    vline(img, x0 + 12, 15, 27, ibu[0])
    hline(img, x0 + 1, x0 + 11, 28, ibu[0])

    # Outer chiseled stone slab bevels
    vline(img, x0 + 1, 15, 26, ibu[6 - shift])
    hline(img, x0 + 2, x0 + 10, 15, ibu[5 - shift])
    vline(img, x0 + 11, 15, 26, ibu[2])
    hline(img, x0 + 1, x0 + 11, 27, ibu[2])

    # Flat dressed stone interior slab with top-left to bottom-right shading
    for y in range(16, 27):
        for dx in range(2, 11):
            diag = (dx - 2) + (y - 16)
            if diag < 6:
                col = ibu[5 - shift]
            elif diag < 13:
                col = ibu[4 - shift]
            else:
                col = ibu[3 - shift]
            px(img, x0 + dx, y, col)

    # Recessed slab relief groove & lower-right catch-light
    hline(img, x0 + 3, x0 + 9, 17, ibu[2])
    vline(img, x0 + 3, 17, 25, ibu[2])
    hline(img, x0 + 4, x0 + 9, 25, ibu[5 - shift])
    vline(img, x0 + 9, 18, 25, ibu[5 - shift])

    # Corner slab lugs & subtle stone chip detail
    for lx, ly in ((x0 + 2, 16), (x0 + 10, 16), (x0 + 2, 26), (x0 + 10, 26)):
        px(img, lx, ly, ibu[1])
    px(img, x0 + 5, 21, ibu[2])
    px(img, x0 + 6, 21, ibu[5 - shift])


def draw_stone_scroll_pannier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ibu = PAL["ibushi"]
    wood = PAL["wood"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Contact shadows under left pannier (x = 1..13), right pannier (x = 18..30) & gap
    hline(img, 1, 13, 29, asp[1])
    hline(img, 2, 12, 29, ink[0])
    hline(img, 3, 11, 30, asp[1])

    hline(img, 18, 30, 29, asp[1])
    hline(img, 19, 29, 29, ink[0])
    hline(img, 20, 28, 30, asp[1])

    hline(img, 14, 17, 28, asp[1])
    px(img, 1, 28, asp[1])
    px(img, 13, 28, asp[1])
    px(img, 18, 28, asp[1])
    px(img, 30, 28, asp[1])

    # 1. Back rims and dark open cavities of both panniers
    _draw_pannier_back_and_cavity(img, 1)
    _draw_pannier_back_and_cavity(img, 18)

    # 2. Single broad rolled map peeking above each open top
    _draw_rolled_map(img, 4, 2, 12)
    _draw_rolled_map(img, 21, 3, 12)

    # 3. Front rims and slab-sided front faces of both gray panniers
    _draw_pannier_front_slab(img, 1, right_unit=False)
    _draw_pannier_front_slab(img, 18, right_unit=True)

    # 4. Thick leather saddle strap joining the two panniers (x = 10..21, y = 9..19)
    # Top plane of broad arched saddle bridge (y = 9..12)
    hline(img, 12, 19, 9, wood[0])
    px(img, 11, 10, wood[0])
    hline(img, 12, 16, 10, wood[6])
    hline(img, 17, 19, 10, wood[5])
    px(img, 20, 10, wood[0])

    px(img, 11, 11, wood[0])
    hline(img, 12, 17, 11, wood[5])
    hline(img, 18, 19, 11, wood[4])
    px(img, 20, 11, wood[0])

    px(img, 11, 12, wood[0])
    hline(img, 12, 15, 12, wood[6])
    hline(img, 16, 19, 12, wood[5])
    px(img, 20, 12, wood[0])

    # Center leather bridge front thickness across the gap (x = 14..17, y = 13..17)
    hline(img, 14, 17, 13, wood[4])
    hline(img, 14, 17, 14, wood[3])
    px(img, 14, 14, wood[5])
    px(img, 16, 14, wood[5])
    hline(img, 14, 17, 15, wood[2])
    hline(img, 14, 17, 16, wood[1])
    hline(img, 14, 17, 17, wood[0])

    # Left riveted leather anchor flap clamped onto left pannier (x = 10..13, y = 13..19)
    px(img, 10, 13, wood[0])
    vline(img, 10, 14, 18, wood[0])
    hline(img, 11, 12, 19, wood[0])
    vline(img, 13, 17, 18, wood[0])
    frect(img, 11, 13, 13, 16, wood[4])
    frect(img, 11, 17, 12, 18, wood[3])
    vline(img, 11, 13, 16, wood[5])
    # Steel rivets on left anchor flap
    px(img, 11, 15, stl[6])
    px(img, 12, 15, stl[2])
    px(img, 11, 17, stl[5])
    px(img, 12, 17, stl[2])
    hline(img, 11, 12, 20, ibu[1])  # drop shadow on stone slab

    # Right riveted leather anchor flap clamped onto right pannier (x = 18..21, y = 13..19)
    px(img, 21, 13, wood[0])
    vline(img, 21, 14, 18, wood[0])
    hline(img, 19, 20, 19, wood[0])
    vline(img, 18, 17, 18, wood[0])
    frect(img, 18, 13, 20, 16, wood[3])
    frect(img, 19, 17, 20, 18, wood[2])
    vline(img, 18, 13, 16, wood[4])
    # Steel rivets on right anchor flap
    px(img, 19, 15, stl[5])
    px(img, 20, 15, stl[2])
    px(img, 19, 17, stl[5])
    px(img, 20, 17, stl[2])
    hline(img, 19, 20, 20, ibu[1])  # drop shadow on stone slab

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-watchmans-cape-roll", (32, 16), draw_watchmans_cape_roll()),
        ("fa-split-mine-bell-planter", (32, 32), draw_split_mine_bell_planter()),
        ("fa-stone-scroll-pannier", (32, 32), draw_stone_scroll_pannier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()