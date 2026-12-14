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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vspan(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def draw_hooded_duffel():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ink = PAL["ink"]
    yel = PAL["yellow"]
    grn = PAL["green"]
    wod = PAL["wood"]

    # Ground contact shadow (opaque dark ramp shades)
    put(img, 3, 13, ink[1])
    put(img, 29, 13, ink[1])
    hspan(img, 4, 10, 14, ink[0])
    put(img, 4, 14, ink[1])
    put(img, 10, 14, ink[1])
    put(img, 11, 14, ink[1])
    put(img, 20, 14, ink[1])
    hspan(img, 21, 28, 14, ink[0])
    put(img, 21, 14, ink[1])
    put(img, 28, 14, ink[1])
    hspan(img, 12, 19, 15, ink[0])
    put(img, 12, 15, ink[1])
    put(img, 19, 15, ink[1])

    # Ochre duffel cylinder with plump rounded bag ends and pinched middle
    col_bounds = {
        2: (6, 11),
        3: (5, 12),
        4: (4, 13),
        5: (4, 13),
        6: (4, 13),
        7: (4, 13),
        8: (4, 13),
        9: (4, 13),
        10: (5, 12),
        11: (5, 12),
        12: (6, 11),
        13: (6, 11),
        14: (6, 11),
        15: (6, 11),
        16: (6, 11),
        17: (6, 11),
        18: (6, 11),
        19: (6, 11),
        20: (5, 12),
        21: (5, 12),
        22: (5, 12),
        23: (4, 13),
        24: (4, 13),
        25: (4, 13),
        26: (4, 13),
        27: (4, 13),
        28: (5, 12),
        29: (6, 11),
    }

    for x, (yt, yb) in col_bounds.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (2, 29):
                put(img, x, y, yel[0])
            elif y == 5:
                col = yel[4] if (4 <= x <= 8 or 23 <= x <= 25) else yel[3]
                put(img, x, y, col)
            elif y == 6:
                if 5 <= x <= 7:
                    col = yel[4]
                elif x >= 28:
                    col = yel[2]
                else:
                    col = yel[3]
                put(img, x, y, col)
            elif y == 7:
                col = yel[2] if x >= 27 else yel[3]
                put(img, x, y, col)
            elif y in (8, 9):
                col = yel[1] if x >= 28 else yel[2]
                put(img, x, y, col)
            elif y == 10:
                col = yel[1] if (x <= 3 or 10 <= x <= 22 or x >= 27) else yel[2]
                put(img, x, y, col)
            else:
                put(img, x, y, yel[1])

    # 3/4 left circular duffel end-cap seam and shading
    put(img, 3, 6, yel[3])
    put(img, 4, 6, yel[4])
    put(img, 3, 7, yel[3])
    put(img, 4, 7, yel[3])
    put(img, 3, 8, yel[2])
    put(img, 4, 8, yel[2])
    put(img, 3, 9, yel[2])
    put(img, 4, 9, yel[1])
    put(img, 3, 10, yel[1])
    put(img, 4, 10, yel[1])
    put(img, 5, 6, yel[2])
    vspan(img, 5, 7, 10, yel[1])
    put(img, 5, 11, yel[0])

    # Left leather grab-handle & right leather end-tab
    vspan(img, 1, 7, 10, wod[0])
    put(img, 2, 7, wod[0])
    put(img, 2, 8, wod[4])
    put(img, 2, 9, wod[2])
    put(img, 2, 10, wod[0])
    put(img, 3, 8, wod[3])
    put(img, 3, 9, wod[1])

    put(img, 28, 8, wod[3])
    put(img, 28, 9, wod[1])
    put(img, 29, 7, wod[0])
    put(img, 29, 8, wod[4])
    put(img, 29, 9, wod[2])
    put(img, 29, 10, wod[0])
    put(img, 30, 8, wod[0])
    put(img, 30, 9, wod[0])

    # Lengthwise stitched duffel closure welt & compression folds near cloak
    for x, c in [(6, yel[1]), (7, yel[4]), (8, yel[1]), (9, yel[3]),
                 (23, yel[1]), (24, yel[3]), (25, yel[1]), (26, yel[3]), (27, yel[1])]:
        put(img, x, 8, c)
    for px_x, px_y, c in [
        (9, 6, yel[1]), (10, 7, yel[1]), (9, 7, yel[4]), (9, 10, yel[1]), (10, 9, yel[1]),
        (21, 7, yel[1]), (22, 6, yel[1]), (22, 7, yel[4]), (21, 9, yel[1]), (22, 10, yel[1]),
        (27, 7, yel[1]), (27, 10, yel[1]),
    ]:
        put(img, px_x, px_y, c)

    # Green cloak wrapped snugly around the middle (x=11..20, y=4..13)
    draw.rectangle([11, 5, 20, 12], fill=grn[2])
    vspan(img, 11, 5, 12, grn[0])
    vspan(img, 20, 5, 12, grn[0])
    hspan(img, 12, 19, 4, grn[0])
    hspan(img, 12, 19, 13, grn[0])

    # Top plane & folded fabric shading on cloak wrap
    hspan(img, 12, 19, 5, grn[3])
    hspan(img, 12, 19, 6, grn[3])
    for px_x, px_y, c in [
        (12, 5, grn[4]), (13, 5, grn[4]), (13, 6, grn[4]), (15, 5, grn[2]), (15, 6, grn[2]),
        (16, 5, grn[4]), (17, 5, grn[4]), (17, 6, grn[4]), (19, 6, grn[2]),
        (12, 7, grn[3]), (13, 7, grn[3]), (18, 7, grn[3]), (12, 8, grn[3]),
        (13, 9, grn[1]), (18, 9, grn[1]), (19, 8, grn[1]), (19, 9, grn[1]),
    ]:
        put(img, px_x, px_y, c)
    hspan(img, 12, 19, 10, grn[1])
    hspan(img, 12, 19, 11, grn[1])
    hspan(img, 12, 19, 12, grn[1])
    put(img, 12, 10, grn[2])
    put(img, 19, 10, grn[2])

    # Tied front knot & two draping cloak ends breaking bottom outline
    knot_pixels = [
        (14, 7, grn[1]), (15, 7, grn[4]), (16, 7, grn[4]), (17, 7, grn[1]),
        (14, 8, grn[3]), (15, 8, grn[4]), (16, 8, grn[3]), (17, 8, grn[2]),
        (14, 9, grn[1]), (15, 9, grn[2]), (16, 9, grn[2]), (17, 9, grn[1]),
        (14, 10, grn[0]), (15, 10, grn[1]), (16, 10, grn[1]), (17, 10, grn[0]),
        # Left tail
        (12, 11, grn[0]), (13, 11, grn[3]), (14, 11, grn[2]), (15, 11, grn[0]),
        (12, 12, grn[0]), (13, 12, grn[2]), (14, 12, grn[1]), (15, 12, grn[0]),
        (11, 13, grn[0]), (12, 13, grn[2]), (13, 13, grn[1]), (14, 13, grn[0]),
        (12, 14, grn[0]), (13, 14, grn[0]),
        # Right tail
        (16, 11, grn[0]), (17, 11, grn[2]), (18, 11, grn[3]), (19, 11, grn[0]),
        (16, 12, grn[0]), (17, 12, grn[1]), (18, 12, grn[2]), (19, 12, grn[0]),
        (17, 13, grn[0]), (18, 13, grn[2]), (19, 13, grn[1]), (20, 13, grn[0]),
        (18, 14, grn[0]), (19, 14, grn[0]),
    ]
    for px_x, px_y, c in knot_pixels:
        put(img, px_x, px_y, c)

    # Empty pointed hood breaking the top outline with open cowl & drooping pointed tip
    hspan(img, 13, 19, 0, grn[0])
    hood_pixels = [
        # Row 1
        (11, 1, grn[0]), (12, 1, grn[0]), (13, 1, grn[4]), (14, 1, grn[4]),
        (15, 1, grn[4]), (16, 1, grn[4]), (17, 1, grn[4]), (18, 1, grn[3]),
        (19, 1, grn[3]), (20, 1, grn[0]), (21, 1, grn[0]),
        # Row 2 (hollow empty hood mouth on left, tapering cone on right)
        (10, 2, grn[0]), (11, 2, grn[4]), (12, 2, grn[0]), (13, 2, grn[0]),
        (14, 2, grn[1]), (15, 2, grn[3]), (16, 2, grn[3]), (17, 2, grn[3]),
        (18, 2, grn[3]), (19, 2, grn[2]), (20, 2, grn[2]), (21, 2, grn[3]),
        (22, 2, grn[0]), (23, 2, grn[0]),
        # Row 3
        (10, 3, grn[0]), (11, 3, grn[3]), (12, 3, grn[0]), (13, 3, grn[0]),
        (14, 3, grn[1]), (15, 3, grn[2]), (16, 3, grn[2]), (17, 3, grn[2]),
        (18, 3, grn[1]), (19, 3, grn[0]), (20, 3, grn[0]), (21, 3, grn[0]),
        (22, 3, grn[0]),
        # Row 4 (cowl base folding into cloak wrap)
        (11, 4, grn[0]), (12, 4, grn[3]), (13, 4, grn[2]), (14, 4, grn[2]),
        (15, 4, grn[1]), (16, 4, grn[2]), (17, 4, grn[1]), (18, 4, grn[0]),
    ]
    for px_x, px_y, c in hood_pixels:
        put(img, px_x, px_y, c)

    return img


def draw_ladle_back_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ink = PAL["ink"]
    wod = PAL["wood"]
    stw = PAL["straw"]

    # Ground contact shadows under two front legs and central rear ladle-shaft foot
    hspan(img, 5, 8, 31, ink[0])
    put(img, 4, 31, ink[1])
    put(img, 9, 31, ink[1])
    put(img, 4, 30, ink[1])
    put(img, 9, 30, ink[1])

    hspan(img, 23, 26, 31, ink[0])
    put(img, 22, 31, ink[1])
    put(img, 27, 31, ink[1])
    put(img, 22, 30, ink[1])
    put(img, 27, 30, ink[1])

    hspan(img, 13, 18, 29, ink[0])
    put(img, 12, 29, ink[1])
    put(img, 19, 29, ink[1])
    put(img, 11, 28, ink[1])
    put(img, 12, 28, ink[1])
    put(img, 19, 28, ink[1])
    put(img, 20, 28, ink[1])

    # Thick upper & lower ladle shaft (x=13..18), extending behind seat down to rear foot
    for y in range(11, 28):
        put(img, 13, y, wod[0])
        put(img, 14, y, wod[5] if y < 24 else wod[4])
        put(img, 15, y, wod[4])
        put(img, 16, y, wod[3])
        put(img, 17, y, wod[2])
        put(img, 18, y, wod[0])

    # Cast shadow under ladle bowl overhang onto upper shaft neck
    hspan(img, 14, 17, 12, wod[1])
    put(img, 14, 13, wod[3])
    put(img, 17, 13, wod[1])

    # Under-seat shadow & flared ladle-handle end forming the rear foot (y=24..28)
    for x, c in [(13, wod[0]), (14, wod[2]), (15, wod[2]), (16, wod[1]), (17, wod[1]), (18, wod[0])]:
        put(img, x, 24, c)
    for x, c in [(12, wod[0]), (13, wod[5]), (14, wod[4]), (15, wod[1]), (16, wod[1]), (17, wod[3]), (18, wod[2]), (19, wod[0])]:
        put(img, x, 26, c)
    for x, c in [(12, wod[0]), (13, wod[4]), (14, wod[4]), (15, wod[3]), (16, wod[3]), (17, wod[2]), (18, wod[1]), (19, wod[0])]:
        put(img, x, 27, c)
    hspan(img, 13, 18, 28, wod[0])

    # Broad wooden ladle bowl (y=1..12, x=4..27) forming the backrest
    bowl_spans = {
        1: (10, 21),
        2: (7, 24),
        3: (6, 25),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (5, 26),
        10: (6, 25),
        11: (8, 23),
        12: (11, 20),
    }
    bowl_mask = set()
    for y, (xl, xr) in bowl_spans.items():
        for x in range(xl, xr + 1):
            bowl_mask.add((x, y))

    # Base wooden bowl rim shading (top-left lit)
    for (x, y) in bowl_mask:
        if y == 2 and 8 <= x <= 18:
            col = wod[6]
        elif y <= 3 and x <= 21:
            col = wod[5]
        elif x <= 7 and y <= 8:
            col = wod[5] if x <= 6 else wod[4]
        elif y == 10 and 9 <= x <= 17:
            col = wod[5]
        elif x >= 24 or y >= 11:
            col = wod[2] if x >= 16 else wod[3]
        else:
            col = wod[4]
        put(img, x, y, col)

    # Deep concave hollow scoop facing forward over the seat (inverted concave lighting)
    for y in range(3, 10):
        for x in range(7, 25):
            nx = (x - 15.5) / 9.2
            ny = (y - 6.3) / 3.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Top-left inner overhang is shadowed; bottom-right inner wall catches light
                light_val = nx * 0.65 + ny * 0.75
                if light_val < -0.35:
                    col = wod[1]
                elif light_val < -0.05:
                    col = wod[2]
                elif light_val < 0.30:
                    col = wod[3]
                elif light_val < 0.58:
                    col = wod[4]
                elif light_val < 0.78:
                    col = wod[5]
                else:
                    col = wod[6]
                # Crisp inner lip shadow along right edge of cavity
                if d2 > 0.76 and nx > 0.45:
                    col = wod[3]
                put(img, x, y, col)

    # Wood-grain curve accents inside the scooped ladle bowl
    for px_x, px_y, c in [
        (12, 6, wod[2]), (13, 7, wod[2]), (14, 7, wod[2]), (15, 7, wod[2]),
        (18, 8, wod[6]), (19, 8, wod[6]), (20, 8, wod[6]), (21, 7, wod[6]), (22, 6, wod[5]),
        (8, 3, wod[6]), (9, 3, wod[6]), (6, 4, wod[6]), (5, 5, wod[6]), (5, 6, wod[6]),
    ]:
        put(img, px_x, px_y, c)

    # Material outline around ladle bowl silhouette (keep bottom shaft join open inside wood)
    for (x, y) in bowl_mask:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx_p, ny_p = x + dx, y + dy
            if (nx_p, ny_p) not in bowl_mask and not (ny_p == 13 and 14 <= nx_p <= 17):
                put(img, x, y, wod[0])
                break

    # Square rush seat in strict 3/4 top-down perspective (y=15..23, x=5..26)
    seat_spans = {
        15: (7, 24),
        16: (7, 24),
        17: (6, 25),
        18: (6, 25),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
    }
    for y, (xl, xr) in seat_spans.items():
        for x in range(xl, xr + 1):
            if y == 15 or y == 23 or x == xl or x == xr:
                put(img, x, y, stw[0])
            elif y <= 20:
                # Top woven plane with X-envelope quadrants
                put(img, x, y, stw[4] if x < 17 else stw[3])
            elif y == 21:
                # Rolled front lip of woven rush
                col = stw[4] if (x < 18 and x % 2 == 0) else (stw[3] if x < 18 else stw[2])
                put(img, x, y, col)
            else:
                # Front vertical face of rush seat (y=22) showing material depth
                col = stw[2] if (x % 2 == 0 and x < 20) else stw[1]
                put(img, x, y, col)

    # Woven rush X-envelope diagonals and directional strand texture on seat top plane
    for y in range(16, 21):
        for x in range(7, 25):
            # Left & right triangles vs back & front triangles
            dl = (x - 7) - (y - 16) * 1.4
            dr = (24 - x) - (y - 16) * 1.4
            df_l = (x - 6) - (20 - y) * 1.5
            df_r = (25 - x) - (20 - y) * 1.5
            if abs(dl) < 0.7 or abs(dr) < 0.7 or abs(df_l) < 0.7 or abs(df_r) < 0.7:
                put(img, x, y, stw[1] if x >= 16 else stw[2])
            elif y <= 17 and dl > 0 and dr > 0:
                # Back quadrant (horizontal rush strands, subtle shadow near ladle shaft)
                if y == 16 and 13 <= x <= 18:
                    put(img, x, y, stw[2])
                else:
                    put(img, x, y, stw[5] if (y == 16 and x < 13) else (stw[4] if x % 2 == 0 else stw[3]))
            elif y >= 19 and df_l > 0 and df_r > 0:
                # Front quadrant (horizontal strands + bright front roll highlight)
                if y == 20 and 9 <= x <= 17:
                    put(img, x, y, stw[5])
                else:
                    put(img, x, y, stw[4] if (x + y) % 2 == 0 else stw[3])
            elif x < 15:
                # Left quadrant (top-left lit vertical strands)
                put(img, x, y, stw[5] if y % 2 == 0 else stw[4])
            elif x > 16:
                # Right quadrant (shaded vertical strands)
                put(img, x, y, stw[3] if y % 2 == 0 else stw[2])

    put(img, 14, 18, stw[1])
    put(img, 15, 18, stw[2])
    put(img, 16, 18, stw[1])
    put(img, 17, 18, stw[1])

    # Four wooden corner blocks & two sturdy front legs (y=20..30)
    # Back corner post caps
    put(img, 7, 15, wod[0])
    put(img, 8, 15, wod[0])
    put(img, 7, 16, wod[0])
    put(img, 8, 16, wod[5])
    put(img, 23, 15, wod[0])
    put(img, 24, 15, wod[0])
    put(img, 23, 16, wod[3])
    put(img, 24, 16, wod[0])

    # Front-left leg & corner post (x=5..8, y=20..30)
    draw.rectangle([5, 20, 8, 30], fill=wod[0])
    put(img, 6, 20, wod[6])
    put(img, 7, 20, wod[5])
    for y in range(21, 30):
        if y == 23:
            put(img, 6, y, wod[3])
            put(img, 7, y, wod[1])
        elif y in (25, 28):
            put(img, 6, y, wod[6])
            put(img, 7, y, wod[4])
        elif y == 26:
            put(img, 6, y, wod[4])
            put(img, 7, y, wod[2])
        else:
            put(img, 6, y, wod[5])
            put(img, 7, y, wod[3])

    # Front-right leg & corner post (x=23..26, y=20..30)
    draw.rectangle([23, 20, 26, 30], fill=wod[0])
    put(img, 24, 20, wod[5])
    put(img, 25, 20, wod[4])
    for y in range(21, 30):
        if y == 23:
            put(img, 24, y, wod[2])
            put(img, 25, y, wod[1])
        elif y in (25, 28):
            put(img, 24, y, wod[5])
            put(img, 25, y, wod[3])
        elif y == 26:
            put(img, 24, y, wod[3])
            put(img, 25, y, wod[1])
        else:
            put(img, 24, y, wod[4])
            put(img, 25, y, wod[2])

    return img


def draw_round_pea(img, cx, cy, fol, lit=True, big=False):
    w_core = 3 if big else 2
    # 1px inner border ring (no sharp corners -> rounded sphere)
    for dx in range(w_core):
        put(img, cx + dx, cy - 1, fol[1])
        put(img, cx + dx, cy + 2, fol[1])
    for dy in range(2):
        put(img, cx - 1, cy + dy, fol[1])
        put(img, cx + w_core, cy + dy, fol[1])

    # Glossy 3D spherical pea core lit from top-left
    if big:
        if lit:
            put(img, cx, cy, fol[6])
            put(img, cx + 1, cy, fol[6])
            put(img, cx + 2, cy, fol[5])
            put(img, cx, cy + 1, fol[5])
            put(img, cx + 1, cy + 1, fol[4])
            put(img, cx + 2, cy + 1, fol[3])
        else:
            put(img, cx, cy, fol[5])
            put(img, cx + 1, cy, fol[5])
            put(img, cx + 2, cy, fol[4])
            put(img, cx, cy + 1, fol[4])
            put(img, cx + 1, cy + 1, fol[3])
            put(img, cx + 2, cy + 1, fol[2])
    else:
        if lit:
            put(img, cx, cy, fol[6])
            put(img, cx + 1, cy, fol[5])
            put(img, cx, cy + 1, fol[5])
            put(img, cx + 1, cy + 1, fol[3])
        else:
            put(img, cx, cy, fol[5])
            put(img, cx + 1, cy, fol[4])
            put(img, cx, cy + 1, fol[4])
            put(img, cx + 1, cy + 1, fol[2])


def draw_split_pea_sack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ink = PAL["ink"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    # Ground contact shadow under slumped sack & spilled peas
    hspan(img, 3, 11, 13, ink[0])
    put(img, 2, 13, ink[1])
    hspan(img, 5, 13, 14, ink[0])
    put(img, 4, 14, ink[1])
    hspan(img, 10, 28, 15, ink[0])
    put(img, 9, 15, ink[1])
    put(img, 29, 15, ink[1])
    put(img, 29, 14, ink[0])
    put(img, 30, 14, ink[1])

    # Slumped yellow sack body lying sideways on the left-to-middle (x=1..18)
    sack_cols = {
        4: (2, 12),
        5: (1, 12),
        6: (1, 12),
        7: (1, 13),
        8: (1, 13),
        9: (1, 13),
        10: (2, 13),
        11: (2, 13),
        12: (2, 12),
        13: (2, 12),
        14: (2, 12),
        15: (2, 11),
        16: (2, 11),
    }
    for x, (yt, yb) in sack_cols.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                put(img, x, y, yel[0])
            elif y <= 3:
                put(img, x, y, yel[5] if 5 <= x <= 8 else yel[4])
            elif y <= 6:
                put(img, x, y, yel[4] if x <= 11 else yel[3])
            elif y <= 8:
                put(img, x, y, yel[3])
            elif y <= 10:
                put(img, x, y, yel[2])
            else:
                put(img, x, y, yel[1])

    # Pinched sack corners ("ears") breaking the left silhouette organically
    left_ears = [
        # Top-left ear
        (2, 2, yel[0]), (3, 2, yel[0]),
        (2, 3, yel[0]), (3, 3, yel[5]), (4, 3, yel[4]),
        (2, 4, yel[0]), (3, 4, yel[4]), (4, 4, yel[3]),
        (3, 5, yel[0]), (4, 5, yel[2]),
        # Gathered middle fold
        (2, 6, yel[0]), (3, 6, yel[3]), (4, 6, yel[4]),
        (2, 7, yel[0]), (3, 7, yel[2]), (4, 7, yel[3]),
        (2, 8, yel[0]), (3, 8, yel[1]),
        # Bottom-left ear
        (1, 9, yel[0]), (2, 9, yel[3]), (3, 9, yel[3]),
        (1, 10, yel[0]), (2, 10, yel[3]), (3, 10, yel[2]), (4, 10, yel[2]),
        (1, 11, yel[0]), (2, 11, yel[2]), (3, 11, yel[1]), (4, 11, yel[1]),
        (2, 12, yel[0]), (3, 12, yel[0]),
    ]
    for px_x, px_y, c in left_ears:
        put(img, px_x, px_y, c)

    # Slump diagonal folds & burlap weave highlights on sack body
    for px_x, px_y, c in [
        (7, 4, yel[5]), (8, 4, yel[5]), (9, 5, yel[5]),
        (7, 5, yel[3]), (8, 5, yel[2]), (9, 6, yel[2]), (10, 6, yel[2]), (11, 7, yel[2]),
        (5, 10, yel[1]), (6, 10, yel[1]), (7, 11, yel[1]), (6, 7, yel[2]), (8, 9, yel[1]),
    ]:
        put(img, px_x, px_y, c)

    # Dark hollow interior inside the open sack mouth
    draw.rectangle([12, 4, 25, 11], fill=yel[0])

    # Thick rolled burlap mouth framing the open front-right cavity (x=9..28, y=1..12)
    hspan(img, 15, 23, 1, yel[0])
    cuff_pixels = [
        # Top arch of rolled cuff
        (13, 2, yel[0]), (14, 2, yel[0]),
        (15, 2, yel[5]), (16, 2, yel[5]), (17, 2, yel[5]), (18, 2, yel[5]),
        (19, 2, yel[5]), (20, 2, yel[5]), (21, 2, yel[4]), (22, 2, yel[4]),
        (23, 2, yel[4]), (24, 2, yel[0]), (25, 2, yel[0]),
        (12, 3, yel[1]), (13, 3, yel[5]), (14, 3, yel[4]), (15, 3, yel[4]),
        (16, 3, yel[4]), (17, 3, yel[4]), (18, 3, yel[4]), (19, 3, yel[4]),
        (20, 3, yel[4]), (21, 3, yel[3]), (22, 3, yel[3]), (23, 3, yel[3]),
        (24, 3, yel[3]), (25, 3, yel[3]), (26, 3, yel[0]),
        (14, 4, yel[2]), (15, 4, yel[1]), (16, 4, yel[1]), (17, 4, yel[1]),
        (18, 4, yel[1]), (19, 4, yel[1]), (20, 4, yel[1]), (21, 4, yel[1]),
        (22, 4, yel[1]), (23, 4, yel[2]), (24, 4, yel[2]),
        # Left cheek of rolled cuff
        (11, 4, yel[1]), (12, 4, yel[5]), (13, 4, yel[4]),
        (10, 5, yel[1]), (11, 5, yel[5]), (12, 5, yel[4]), (13, 5, yel[1]),
        (9, 6, yel[1]), (10, 6, yel[4]), (11, 6, yel[4]), (12, 6, yel[2]),
        (9, 7, yel[1]), (10, 7, yel[4]), (11, 7, yel[3]), (12, 7, yel[1]),
        (9, 8, yel[1]), (10, 8, yel[3]), (11, 8, yel[3]), (12, 8, yel[1]),
        (9, 9, yel[1]), (10, 9, yel[3]), (11, 9, yel[2]), (12, 9, yel[0]),
        (9, 10, yel[1]), (10, 10, yel[2]), (11, 10, yel[2]), (12, 10, yel[1]),
        (10, 11, yel[0]), (11, 11, yel[2]), (12, 11, yel[1]),
        # Right cheek of rolled cuff
        (25, 4, yel[3]), (26, 4, yel[3]), (27, 4, yel[0]),
        (25, 5, yel[1]), (26, 5, yel[3]), (27, 5, yel[2]), (28, 5, yel[0]),
        (25, 6, yel[1]), (26, 6, yel[3]), (27, 6, yel[2]), (28, 6, yel[0]),
        (25, 7, yel[1]), (26, 7, yel[2]), (27, 7, yel[2]), (28, 7, yel[0]),
        (25, 8, yel[0]), (26, 8, yel[2]), (27, 8, yel[1]), (28, 8, yel[0]),
        (25, 9, yel[0]), (26, 9, yel[2]), (27, 9, yel[1]), (28, 9, yel[0]),
        (25, 10, yel[1]), (26, 10, yel[1]), (27, 10, yel[0]),
    ]
    for px_x, px_y, c in cuff_pixels:
        put(img, px_x, px_y, c)

    # Mound of large round green peas inside the rolled mouth & spilling across the front edge
    draw.rectangle([13, 6, 24, 12], fill=fol[2])

    # Back recessed row under rolled top arch
    for cx, cy in [(14, 5), (17, 5), (20, 5), (23, 6)]:
        draw_round_pea(img, cx, cy, fol, lit=False, big=False)

    # Mid mound bulging out of the rolled mouth
    draw_round_pea(img, 13, 7, fol, lit=True, big=False)
    draw_round_pea(img, 16, 7, fol, lit=True, big=True)
    draw_round_pea(img, 20, 7, fol, lit=True, big=False)
    draw_round_pea(img, 23, 8, fol, lit=True, big=False)

    # Lower cascading layer pouring over the front lip
    draw_round_pea(img, 12, 9, fol, lit=True, big=False)
    draw_round_pea(img, 15, 9, fol, lit=True, big=False)
    draw_round_pea(img, 18, 9, fol, lit=True, big=True)
    draw_round_pea(img, 22, 10, fol, lit=True, big=False)
    draw_round_pea(img, 25, 10, fol, lit=True, big=False)

    # Front-edge spill row & loose round peas breaking the front bottom outline
    draw_round_pea(img, 13, 11, fol, lit=True, big=False)
    draw_round_pea(img, 16, 12, fol, lit=True, big=False)
    draw_round_pea(img, 19, 11, fol, lit=True, big=True)
    draw_round_pea(img, 21, 12, fol, lit=True, big=False)
    draw_round_pea(img, 24, 12, fol, lit=True, big=False)
    draw_round_pea(img, 9, 12, fol, lit=True, big=False)
    draw_round_pea(img, 28, 12, fol, lit=True, big=False)

    # Upgrade exterior border of all foliage pea clusters to foliage[0] without touching glossy cores
    fol_set = set(fol)
    to_outline = []
    for y in range(img.height):
        for x in range(img.width):
            c = img.getpixel((x, y))
            if c in (fol[1], fol[2]):
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx_p, ny_p = x + dx, y + dy
                    if not (0 <= nx_p < img.width and 0 <= ny_p < img.height):
                        to_outline.append((x, y))
                        break
                    if img.getpixel((nx_p, ny_p)) not in fol_set:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        put(img, x, y, fol[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-hooded-duffel", (32, 16), draw_hooded_duffel()),
        ("fa-camp-ladle-back-chair", (32, 32), draw_ladle_back_chair()),
        ("fa-camp-split-pea-sack", (32, 16), draw_split_pea_sack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()