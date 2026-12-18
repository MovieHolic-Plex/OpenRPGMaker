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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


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


def rect(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_heron_wing_font():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    w = P["white"]
    c = P["concrete"]
    bl = P["blue"]
    gl = P["glass"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Soft opaque ground contact shadow
    hline(img, 8, 24, 30, pv[0])
    hline(img, 6, 26, 29, pv[0])
    hline(img, 8, 24, 29, ink[0])

    # 2. Carved white marble pedestal foot (y=24..29)
    hline(img, 7, 15, 29, w[0])
    hline(img, 16, 24, 29, c[0])

    px(img, 7, 27, w[0])
    hline(img, 8, 14, 27, w[5])
    hline(img, 15, 20, 27, w[4])
    hline(img, 21, 23, 27, w[2])
    px(img, 24, 27, c[0])

    px(img, 7, 28, w[0])
    hline(img, 8, 13, 28, w[4])
    hline(img, 14, 19, 28, w[3])
    hline(img, 20, 23, 28, w[1])
    px(img, 24, 28, c[0])

    px(img, 8, 26, w[0])
    hline(img, 9, 14, 26, w[3])
    hline(img, 15, 19, 26, w[2])
    hline(img, 20, 22, 26, w[1])
    px(img, 23, 26, c[0])

    # Fluted marble pedestal neck
    px(img, 9, 25, w[0])
    px(img, 10, 25, w[4])
    px(img, 11, 25, w[2])
    hline(img, 12, 13, 25, w[4])
    px(img, 14, 25, w[1])
    hline(img, 15, 16, 25, w[3])
    px(img, 17, 25, w[1])
    hline(img, 18, 19, 25, w[2])
    hline(img, 20, 21, 25, w[1])
    px(img, 22, 25, c[0])

    px(img, 9, 24, w[0])
    hline(img, 10, 15, 24, w[1])
    hline(img, 16, 21, 24, w[0])
    px(img, 22, 24, c[0])

    # 3. Stepped feather tips rising at the back (x=2..29, y=2..10)
    y_top = {
        2: 8,
        3: 5, 4: 5,
        5: 3, 6: 3,
        7: 2, 8: 2, 9: 2,
        10: 4, 11: 4,
        12: 6, 13: 6,
        14: 7, 15: 7,
        16: 7, 17: 7,
        18: 6, 19: 6,
        20: 4, 21: 4,
        22: 2, 23: 2, 24: 2,
        25: 3, 26: 3,
        27: 5, 28: 5,
        29: 8,
    }

    for x in range(2, 30):
        yt = y_top[x]
        outline_col = w[0] if x < 24 else c[0]
        px(img, x, yt, outline_col)
        for y in range(yt + 1, 11):
            if x <= 14:
                if y == yt + 1:
                    col = w[6]
                elif y == yt + 2:
                    col = w[5]
                else:
                    col = w[4] if y <= 8 else w[3]
            elif x in (15, 16):
                col = w[3] if y == yt + 1 else w[2]
            else:
                if y == yt + 1:
                    col = w[5] if x <= 25 else w[4]
                elif y == yt + 2:
                    col = w[4] if x <= 25 else w[3]
                else:
                    col = w[3] if x <= 22 else w[2]
            px(img, x, y, col)

    # Crisp vertical step outlines on rising back feathers
    for x in range(2, 30):
        yt = y_top[x]
        prev_y = y_top.get(x - 1, 11)
        next_y = y_top.get(x + 1, 11)
        if yt < prev_y:
            vline(img, x, yt, prev_y - 1, w[0])
        if yt < next_y:
            vline(img, x, yt, next_y - 1, w[0] if x < 20 else c[0])

    # Carved feather shaft grooves on rising back wing tips
    for gx, gy1, gy2, gcol in [
        (5, 4, 9, w[2]),
        (7, 3, 8, w[3]),
        (10, 5, 8, w[2]),
        (12, 7, 8, w[2]),
        (15, 8, 9, w[1]),
        (16, 8, 9, w[0]),
        (19, 7, 8, w[1]),
        (21, 5, 8, w[1]),
        (24, 3, 8, w[2]),
        (26, 4, 9, w[1]),
    ]:
        vline(img, gx, gy1, gy2, gcol)

    # 4. Winged marble basin body (side cupping rims + sculpted front face, y=10..23)
    basin_bounds = {
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (5, 26),
        22: (7, 24),
        23: (9, 22),
    }

    for y, (xl, xr) in basin_bounds.items():
        for x in range(xl, xr + 1):
            if x == xl:
                col = w[0]
            elif x == xr:
                col = c[0]
            elif y <= 17:
                # 3/4 top wing rims cupping the shallow blue pool
                if x < 16:
                    col = w[6] if (x + y) % 4 != 0 else w[5]
                else:
                    col = w[4] if x < 26 else w[3]
            else:
                # Sculpted front wing plumage meeting in front
                if x < 15:
                    col = w[5] if y <= 19 else (w[4] if y <= 21 else w[3])
                elif x > 16:
                    col = w[3] if y <= 19 else (w[2] if y <= 21 else w[1])
                else:
                    col = w[2]
            px(img, x, y, col)

    # Bottom contour outline of the winged basin
    px(img, 2, 17, w[0])
    px(img, 29, 17, c[0])
    px(img, 3, 19, w[0])
    px(img, 28, 19, c[0])
    px(img, 4, 20, w[0])
    px(img, 27, 20, c[0])
    hline(img, 5, 6, 21, w[0])
    hline(img, 25, 26, 21, c[0])
    hline(img, 7, 8, 22, w[0])
    hline(img, 23, 24, 22, c[0])
    hline(img, 9, 14, 23, w[0])
    hline(img, 15, 22, 23, c[0])

    # Carved stepped feather divisions on the top wing rims
    for fx, fy, fcol in [
        (3, 11, w[3]), (4, 12, w[3]), (5, 12, w[2]),
        (3, 14, w[3]), (4, 15, w[3]), (5, 15, w[2]),
        (4, 17, w[3]), (5, 17, w[3]), (6, 17, w[2]),
        (28, 11, w[2]), (27, 12, w[2]), (26, 12, w[1]),
        (28, 14, w[2]), (27, 15, w[2]), (26, 15, w[1]),
        (27, 17, w[2]), (26, 17, w[2]), (25, 17, w[1]),
    ]:
        px(img, fx, fy, fcol)

    # Layered feather tiers sweeping across front wing faces toward the center notch
    hline(img, 4, 12, 19, w[2])
    hline(img, 6, 13, 21, w[1])
    hline(img, 8, 12, 18, w[6])
    hline(img, 7, 12, 20, w[5])

    hline(img, 19, 27, 19, w[1])
    hline(img, 18, 25, 21, w[0])
    hline(img, 19, 24, 18, w[4])
    hline(img, 19, 24, 20, w[3])

    # 5. Shallow blue pool cupped inside the marble wings (y=9..17)
    pool_bounds = {
        9: (9, 22),
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (9, 22),
        17: (12, 19),
    }

    hline(img, 9, 15, 8, w[1])
    hline(img, 16, 22, 8, w[0])

    for y, (pl, pr) in pool_bounds.items():
        px(img, pl - 1, y, w[2] if y <= 13 else w[5])
        px(img, pr + 1, y, w[5] if y <= 14 else w[4])
        for x in range(pl, pr + 1):
            if y == 9:
                col = bl[1] if x <= 14 else bl[2]
            elif y == 10:
                col = bl[1] if x <= 10 else (bl[2] if x <= 18 else bl[3])
            elif y in (11, 12):
                col = bl[2] if x <= pl + 1 else (bl[3] if x <= 16 else bl[4])
            elif y in (13, 14):
                col = bl[3] if x <= pl + 1 else (bl[4] if x <= 16 else bl[5])
            else:
                col = bl[3] if x == pl else (bl[4] if x <= 13 else bl[5])
            px(img, x, y, col)

    # Asymmetric diagonal water surface shimmer (avoids symmetric eye-like spots)
    hline(img, 10, 14, 11, gl[5])
    hline(img, 11, 13, 11, gl[6])
    hline(img, 15, 20, 13, gl[6])
    px(img, 17, 13, w[6])
    hline(img, 12, 17, 15, gl[6])

    # 6. Low pouring notch in front where the two wings meet (x=13..18, y=17..22)
    px(img, 13, 17, w[6])
    px(img, 13, 18, w[6])
    px(img, 13, 19, w[5])
    px(img, 18, 17, w[4])
    px(img, 18, 18, w[4])
    px(img, 18, 19, w[3])

    # Brimming blue water pouring into the low front notch
    hline(img, 14, 17, 17, bl[5])
    px(img, 15, 17, gl[6])
    px(img, 14, 18, bl[4])
    hline(img, 15, 16, 18, gl[6])
    px(img, 17, 18, bl[5])

    px(img, 14, 19, w[5])
    px(img, 15, 19, gl[6])
    px(img, 16, 19, bl[5])
    px(img, 17, 19, w[2])

    px(img, 14, 20, w[5])
    px(img, 15, 20, gl[5])
    px(img, 16, 20, bl[4])
    px(img, 17, 20, w[2])

    px(img, 14, 21, w[3])
    px(img, 15, 21, gl[6])
    px(img, 16, 21, w[2])
    px(img, 17, 21, w[1])

    px(img, 15, 22, w[1])
    px(img, 16, 22, w[0])

    return img


def draw_honeycomb_prayer_seat():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    yl = P["yellow"]
    sl = P["soil"]
    ink = P["ink"]

    # 1. Soft ground contact shadow under the two broad feet & arch
    hline(img, 4, 13, 30, sl[0])
    hline(img, 19, 28, 30, sl[0])
    hline(img, 4, 13, 29, ink[0])
    hline(img, 14, 18, 29, sl[0])
    hline(img, 19, 28, 29, ink[0])

    # 2. Thick hexagonal back in 3/4 view (3px extruded top thickness + front hexagon, y=2..16)
    hline(img, 11, 20, 2, yl[0])
    hline(img, 11, 20, 3, yl[4])
    hline(img, 11, 20, 4, yl[4])
    px(img, 11, 3, yl[3])
    px(img, 11, 4, yl[3])
    px(img, 20, 3, yl[2])
    px(img, 20, 4, yl[2])
    hline(img, 11, 20, 5, yl[5])

    # Upper-left angled top thickness facet (facing top-left light)
    for x in range(6, 11):
        yb = 13 - x
        yf = 16 - x
        px(img, x, yb, yl[0])
        for y in range(yb + 1, yf):
            px(img, x, y, yl[5] if x >= 8 else yl[4])
        px(img, x, yf, yl[5])

    # Upper-right angled top thickness facet (sloping away from light)
    for x in range(21, 26):
        yb = x - 18
        yf = x - 15
        px(img, x, yb, yl[0])
        for y in range(yb + 1, yf):
            px(img, x, y, yl[3] if x <= 22 else yl[2])
        px(img, x, yf, yl[4] if x <= 22 else yl[3])

    # Outer vertical vertices of hexagonal back
    vline(img, 5, 8, 12, yl[0])
    vline(img, 26, 8, 12, yl[0])
    px(img, 25, 11, yl[2])

    front_hex_bounds = {
        6: (11, 20),
        7: (10, 21),
        8: (9, 22),
        9: (8, 23),
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (7, 24),
        15: (8, 23),
        16: (9, 22),
    }

    for y, (xl, xr) in front_hex_bounds.items():
        for x in range(xl, xr + 1):
            if y >= 13 and (x == xl or x == xr):
                col = yl[0]
            else:
                s = x + y
                if s <= 23:
                    col = yl[4]
                elif s <= 33:
                    col = yl[3]
                else:
                    col = yl[2]
            px(img, x, y, col)

    # Subtle chiseled honey-stone block seams radiating from hexagon corners
    for jx, jy, jcol in [
        (11, 6, yl[2]), (12, 6, yl[4]),
        (20, 6, yl[2]), (19, 6, yl[3]),
        (7, 11, yl[2]), (8, 11, yl[4]),
        (24, 11, yl[1]), (23, 11, yl[2]),
        (11, 15, yl[2]), (20, 15, yl[1]),
    ]:
        px(img, jx, jy, jcol)

    # 3. One large hexagonal opening cut through the thick hexagonal back (x=10..21, y=7..14)
    hline(img, 13, 18, 7, yl[0])
    px(img, 12, 8, yl[0])
    px(img, 19, 8, yl[0])
    px(img, 11, 9, yl[0])
    px(img, 20, 9, yl[0])
    px(img, 10, 10, yl[0])
    px(img, 21, 10, yl[0])
    px(img, 10, 11, yl[0])
    px(img, 21, 11, yl[0])
    px(img, 11, 12, yl[0])
    px(img, 20, 12, yl[0])
    px(img, 12, 13, yl[0])
    px(img, 19, 13, yl[0])
    hline(img, 13, 18, 14, yl[0])
    hline(img, 13, 17, 15, yl[5])
    px(img, 18, 15, yl[4])

    # Inner 3D thickness sill & side wall inside the hexagonal cutout
    px(img, 11, 10, yl[0])
    px(img, 20, 10, yl[0])
    px(img, 11, 11, yl[4])
    px(img, 12, 11, yl[0])
    px(img, 19, 11, yl[0])
    px(img, 20, 11, yl[2])

    px(img, 12, 12, yl[4])
    hline(img, 13, 18, 12, yl[0])
    px(img, 19, 12, yl[2])

    hline(img, 13, 16, 13, yl[5])
    hline(img, 17, 18, 13, yl[4])

    # Transparent hole straight through the hexagonal opening
    for y, (hl, hr) in [(8, (13, 18)), (9, (12, 19)), (10, (12, 19)), (11, (13, 18))]:
        for x in range(hl, hr + 1):
            px(img, x, y, TRANSPARENT)

    # 4. Squat stone seat (3/4 top plane y=16..20, thick front face y=21..24, x=4..27)
    hline(img, 7, 8, 16, yl[0])
    hline(img, 9, 15, 16, yl[2])
    hline(img, 16, 22, 16, yl[1])
    hline(img, 23, 24, 16, yl[0])

    hline(img, 5, 6, 17, yl[0])
    hline(img, 7, 18, 17, yl[4])
    hline(img, 19, 24, 17, yl[3])
    hline(img, 25, 26, 17, yl[0])

    px(img, 4, 18, yl[0])
    hline(img, 5, 20, 18, yl[4])
    hline(img, 21, 26, 18, yl[3])
    px(img, 27, 18, yl[0])
    hline(img, 10, 21, 18, yl[3])

    px(img, 4, 19, yl[0])
    hline(img, 5, 8, 19, yl[5])
    px(img, 9, 19, yl[3])
    hline(img, 10, 21, 19, yl[4])
    px(img, 22, 19, yl[2])
    hline(img, 23, 26, 19, yl[3])
    px(img, 27, 19, yl[0])

    px(img, 4, 20, yl[0])
    px(img, 5, 20, yl[4])
    hline(img, 6, 19, 20, yl[5])
    hline(img, 20, 25, 20, yl[4])
    px(img, 26, 20, yl[2])
    px(img, 27, 20, yl[0])

    # Thick front face of the squat seat (y=21..24)
    for y in range(21, 24):
        px(img, 4, y, yl[0])
        px(img, 5, y, yl[4])
        px(img, 6, y, yl[2])
        hline(img, 7, 18, y, yl[3] if y <= 22 else yl[2])
        hline(img, 19, 24, y, yl[2] if y <= 22 else yl[1])
        px(img, 25, y, yl[1])
        px(img, 26, y, yl[1])
        px(img, 27, y, yl[0])
    px(img, 14, 22, yl[2])
    px(img, 15, 22, yl[4])
    hline(img, 5, 26, 24, yl[0])

    # 5. Two broad honey-stone feet (left x=4..12, right x=19..27, y=25..29)
    # Left broad foot
    px(img, 5, 25, yl[0])
    hline(img, 6, 11, 25, yl[1])
    px(img, 12, 25, yl[0])

    px(img, 5, 26, yl[0])
    hline(img, 6, 9, 26, yl[4])
    hline(img, 10, 11, 26, yl[3])
    px(img, 12, 26, yl[0])

    px(img, 4, 27, yl[0])
    hline(img, 5, 8, 27, yl[5])
    hline(img, 9, 11, 27, yl[3])
    px(img, 12, 27, yl[0])

    px(img, 4, 28, yl[0])
    hline(img, 5, 8, 28, yl[3])
    hline(img, 9, 11, 28, yl[2])
    px(img, 12, 28, yl[0])
    hline(img, 4, 12, 29, yl[0])

    # Recessed shadow arch between the two broad feet
    hline(img, 13, 18, 25, yl[0])

    # Right broad foot
    px(img, 19, 25, yl[0])
    hline(img, 20, 25, 25, yl[1])
    px(img, 26, 25, yl[0])

    px(img, 19, 26, yl[0])
    hline(img, 20, 23, 26, yl[3])
    hline(img, 24, 25, 26, yl[2])
    px(img, 26, 26, yl[0])

    px(img, 19, 27, yl[0])
    hline(img, 20, 23, 27, yl[4])
    hline(img, 24, 26, 27, yl[2])
    px(img, 27, 27, yl[0])

    px(img, 19, 28, yl[0])
    hline(img, 20, 22, 28, yl[2])
    hline(img, 23, 26, 28, yl[1])
    px(img, 27, 28, yl[0])
    hline(img, 19, 27, 29, yl[0])

    return img


def draw_single_ochre_gourd(img, x0, stem_top_y=2):
    og = P["orange"]
    yl = P["yellow"]
    wd = P["wood"]

    # Upright woody gourd stem handle (y=stem_top_y..6)
    hline(img, x0 + 3, x0 + 4, stem_top_y, wd[0])
    px(img, x0 + 2, stem_top_y + 1, wd[0])
    px(img, x0 + 3, stem_top_y + 1, wd[6])
    px(img, x0 + 4, stem_top_y + 1, wd[4])
    px(img, x0 + 5, stem_top_y + 1, wd[0])

    for sy in range(stem_top_y + 2, 6):
        px(img, x0 + 2, sy, wd[0])
        px(img, x0 + 3, sy, wd[5])
        px(img, x0 + 4, sy, wd[3] if sy == stem_top_y + 2 else wd[2])
        px(img, x0 + 5, sy, wd[0])

    # 3/4 top rounded ochre gourd shoulder surrounding stem base (y=6..7)
    px(img, x0 + 1, 6, og[0])
    px(img, x0 + 2, 6, og[5])
    px(img, x0 + 3, 6, wd[3])
    px(img, x0 + 4, 6, wd[1])
    px(img, x0 + 5, 6, og[4])
    px(img, x0 + 6, 6, og[0])

    px(img, x0 + 1, 7, og[0])
    px(img, x0 + 2, 7, yl[4])
    px(img, x0 + 3, 7, og[5])
    px(img, x0 + 4, 7, og[4])
    px(img, x0 + 5, 7, og[3])
    px(img, x0 + 6, 7, og[0])

    # Upper rattle chamber lobe (y=8..10)
    for y, row_cols in [
        (8, [og[0], yl[4], og[5], og[4], og[2], og[0]]),
        (9, [og[0], og[5], og[4], og[3], og[2], og[0]]),
        (10, [og[0], og[4], og[3], og[2], og[1], og[0]]),
    ]:
        for i, col in enumerate(row_cols):
            px(img, x0 + 1 + i, y, col)

    # Pinched calabash gourd waist (y=11)
    px(img, x0 + 2, 11, og[0])
    px(img, x0 + 3, 11, og[4])
    px(img, x0 + 4, 11, og[2])
    px(img, x0 + 5, 11, og[0])

    # Large bulbous ochre base (y=12..25, 8px wide, visible through front rack scoops)
    px(img, x0 + 1, 12, og[0])
    px(img, x0 + 2, 12, og[5])
    px(img, x0 + 3, 12, og[5])
    px(img, x0 + 4, 12, og[4])
    px(img, x0 + 5, 12, og[3])
    px(img, x0 + 6, 12, og[0])

    bulb_rows = {
        13: [og[0], og[4], yl[4], og[5], og[4], og[3], og[2], og[0]],
        14: [og[0], og[5], yl[4], og[5], og[4], og[3], og[2], og[0]],
        15: [og[0], og[5], yl[4], og[4], og[4], og[3], og[2], og[0]],
        16: [og[0], og[5], og[5], og[4], og[3], og[3], og[2], og[0]],
        17: [og[0], og[4], og[5], og[4], og[3], og[2], og[1], og[0]],
        18: [og[0], og[4], og[5], og[4], og[3], og[2], og[1], og[0]],
        19: [og[0], og[4], og[5], og[3], og[3], og[2], og[1], og[0]],
        20: [og[0], og[4], og[4], og[3], og[3], og[2], og[1], og[0]],
        21: [og[0], og[3], og[4], og[3], og[2], og[2], og[1], og[0]],
        22: [og[0], og[3], og[3], og[3], og[2], og[1], og[1], og[0]],
    }
    for y, rcols in bulb_rows.items():
        for dx, col in enumerate(rcols):
            px(img, x0 + dx, y, col)

    for dx, col in enumerate([og[0], og[3], og[3], og[2], og[1], og[0]]):
        px(img, x0 + 1 + dx, 23, col)
    for dx, col in enumerate([og[0], og[2], og[2], og[1], og[1], og[0]]):
        px(img, x0 + 1 + dx, 24, col)
    hline(img, x0 + 2, x0 + 5, 25, og[0])


def draw_moon_gourd_rattle_rack():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    rd = P["red"]
    og = P["orange"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Soft ground contact shadow under the low red rack
    hline(img, 2, 6, 30, pv[0])
    hline(img, 14, 18, 30, pv[0])
    hline(img, 26, 30, 30, pv[0])
    hline(img, 2, 29, 29, pv[0])
    hline(img, 2, 5, 29, ink[0])
    hline(img, 14, 17, 29, ink[0])
    hline(img, 26, 29, 29, ink[0])

    # 2. Back rail, 3/4 top deck, and dark inner cradle of the low red rack (y=13..25)
    hline(img, 2, 29, 13, rd[0])
    px(img, 1, 14, rd[0])
    hline(img, 2, 13, 14, rd[5])
    hline(img, 14, 22, 14, rd[4])
    hline(img, 23, 29, 14, rd[3])
    px(img, 30, 14, rd[0])

    px(img, 1, 15, rd[0])
    hline(img, 2, 19, 15, rd[4])
    hline(img, 20, 29, 15, rd[3])
    px(img, 30, 15, rd[0])

    # Dark interior trough behind the gourds
    rect(draw, 1, 16, 30, 25, rd[0])
    rect(draw, 3, 17, 28, 25, rd[1])

    # 3/4 top planes of side rails and inner dividers sloping forward (y=15..18)
    for y in range(15, 19):
        px(img, 1, y, rd[0])
        px(img, 2, y, rd[5] if y <= 16 else rd[4])
        px(img, 3, y, rd[4])

        px(img, 10, y, rd[0])
        px(img, 11, y, rd[4])
        px(img, 12, y, rd[0])

        px(img, 19, y, rd[0])
        px(img, 20, y, rd[4] if y <= 16 else rd[3])
        px(img, 21, y, rd[0])

        px(img, 28, y, rd[3])
        px(img, 29, y, rd[3] if y <= 17 else rd[2])
        px(img, 30, y, rd[0])

    # 3. Three large ochre gourd rattles standing stem-up in the rack
    draw_single_ochre_gourd(img, 3, stem_top_y=2)
    draw_single_ochre_gourd(img, 12, stem_top_y=2)
    draw_single_ochre_gourd(img, 21, stem_top_y=2)

    # 4. Front red rack face with three open U-scoops revealing the bulbous ochre bases
    # Far-left front post (x=1..3, y=18..26)
    px(img, 1, 18, rd[0])
    hline(img, 2, 3, 18, rd[5])
    for y in range(19, 27):
        px(img, 1, y, rd[0])
        px(img, 2, y, rd[4] if y <= 24 else rd[3])
        px(img, 3, y, rd[0] if y <= 24 else rd[3])

    # Divider post 1 (x=10..12, y=18..26)
    px(img, 10, 18, rd[0])
    px(img, 11, 18, rd[5])
    px(img, 12, 18, rd[0])
    for y in range(19, 27):
        px(img, 10, y, rd[0] if y <= 24 else rd[3])
        px(img, 11, y, rd[4] if y <= 22 else rd[3])
        px(img, 12, y, rd[0] if y <= 24 else rd[3])

    # Divider post 2 (x=19..21, y=18..26)
    px(img, 19, 18, rd[0])
    px(img, 20, 18, rd[4])
    px(img, 21, 18, rd[0])
    for y in range(19, 27):
        px(img, 19, y, rd[0] if y <= 24 else rd[3])
        px(img, 20, y, rd[3] if y <= 23 else rd[2])
        px(img, 21, y, rd[0] if y <= 24 else rd[3])

    # Far-right front post (x=28..30, y=18..26)
    hline(img, 28, 29, 18, rd[4])
    px(img, 30, 18, rd[0])
    for y in range(19, 27):
        px(img, 28, y, rd[0] if y <= 24 else rd[2])
        px(img, 29, y, rd[2] if y <= 24 else rd[1])
        px(img, 30, y, rd[0])

    # Curved U-shaped lower lips of the three open scoops (x=4..9, 13..18, 22..27, y=23..26)
    for sx in (4, 13, 22):
        px(img, sx, 23, rd[0])
        px(img, sx + 5, 23, rd[0])

        px(img, sx, 24, rd[3])
        px(img, sx + 1, 24, og[0])
        px(img, sx + 4, 24, og[0])
        px(img, sx + 5, 24, rd[2])

        px(img, sx, 25, rd[3])
        px(img, sx + 1, 25, rd[4])
        px(img, sx + 2, 25, og[0])
        px(img, sx + 3, 25, og[0])
        px(img, sx + 4, 25, rd[3])
        px(img, sx + 5, 25, rd[2])

        # Upward-facing lit bottom rim of each open scoop
        px(img, sx, 26, rd[3])
        px(img, sx + 1, 26, rd[4])
        px(img, sx + 2, 26, rd[5] if sx <= 13 else rd[4])
        px(img, sx + 3, 26, rd[4])
        px(img, sx + 4, 26, rd[3])
        px(img, sx + 5, 26, rd[2])

    # Low front base rail & three rack feet (y=27..29)
    px(img, 1, 27, rd[0])
    hline(img, 2, 14, 27, rd[3])
    hline(img, 15, 27, 27, rd[2])
    hline(img, 28, 29, 27, rd[1])
    px(img, 30, 27, rd[0])

    hline(img, 6, 13, 28, rd[0])
    hline(img, 18, 25, 28, rd[0])

    # Left foot
    px(img, 1, 28, rd[0])
    hline(img, 2, 4, 28, rd[3])
    px(img, 5, 28, rd[0])
    hline(img, 1, 5, 29, rd[0])

    # Center foot
    px(img, 14, 28, rd[0])
    hline(img, 15, 16, 28, rd[2])
    px(img, 17, 28, rd[0])
    hline(img, 14, 17, 29, rd[0])

    # Right foot
    px(img, 26, 28, rd[0])
    hline(img, 27, 29, 28, rd[1])
    px(img, 30, 28, rd[0])
    hline(img, 26, 30, 29, rd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-heron-wing-font": draw_heron_wing_font(),
        "fa-honeycomb-prayer-seat": draw_honeycomb_prayer_seat(),
        "fa-moon-gourd-rattle-rack": draw_moon_gourd_rattle_rack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()