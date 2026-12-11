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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def mask_from_spans(spans_by_y):
    pts = set()
    for y, ranges in spans_by_y.items():
        for x1, x2 in ranges:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def is_boundary(x, y, mask_set):
    return (
        (x - 1, y) not in mask_set
        or (x + 1, y) not in mask_set
        or (x, y - 1) not in mask_set
        or (x, y + 1) not in mask_set
    )


def apply_outline(img, mask_set, outline_color, skip_set=None):
    for (x, y) in mask_set:
        if skip_set and (x, y) in skip_set:
            continue
        if is_boundary(x, y, mask_set):
            px(img, x, y, outline_color)


def draw_apple_core_cabinet():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    red = PAL["red"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Ground contact shadow
    hline(img, 5, 26, 44, asphalt[1])
    hline(img, 8, 23, 44, asphalt[0])
    hline(img, 4, 27, 45, asphalt[1])
    hline(img, 6, 25, 45, asphalt[0])
    hline(img, 10, 21, 45, ink[0])
    hline(img, 7, 24, 46, asphalt[1])
    hline(img, 11, 20, 46, asphalt[0])

    # 2. Pinched cream apple-core body
    core_spans = {
        15: [(5, 26)],
        16: [(5, 26)],
        17: [(5, 26)],
        18: [(5, 26)],
        19: [(6, 25)],
        20: [(6, 25)],
        21: [(6, 25)],
        22: [(7, 24)],
        23: [(7, 24)],
        24: [(7, 24)],
        25: [(7, 24)],
        26: [(7, 24)],
        27: [(7, 24)],
        28: [(7, 24)],
        29: [(7, 24)],
        30: [(7, 24)],
        31: [(6, 25)],
        32: [(6, 25)],
        33: [(6, 25)],
        34: [(5, 26)],
        35: [(5, 26)],
        36: [(5, 26)],
        37: [(5, 26)],
        38: [(6, 25)],
        39: [(8, 23)],
    }
    core_mask = mask_from_spans(core_spans)
    for y, ranges in core_spans.items():
        xL, xR = ranges[0]
        w = max(1, xR - xL)
        for x in range(xL, xR + 1):
            t = (x - xL) / float(w)
            if x == xL + 1:
                c = cream[6] if 19 <= y <= 35 else cream[5]
            elif t < 0.30:
                c = cream[5]
            elif t < 0.58:
                c = cream[4]
            elif t < 0.80:
                c = cream[3]
            elif x == xR - 1:
                c = cream[1]
            else:
                c = cream[2]
            px(img, x, y, c)

    # Subtle overhang shadow under top red peel cap
    hline(img, 6, 25, 17, cream[2])
    hline(img, 8, 23, 18, cream[2])

    apply_outline(img, core_mask, cream[0])

    # Carve two open 3/4 front shelves inside the cream core (x = 10..21)
    def carve_shelf(y_top):
        # Top shadow edge of shelf opening
        hline(img, 10, 21, y_top, cream[0])
        hline(img, 10, 12, y_top, cedar[0])
        # Recessed back wall (4 rows)
        for dy in range(1, 5):
            yy = y_top + dy
            px(img, 10, yy, cedar[0])
            px(img, 11, yy, cream[0])
            for xx in range(12, 20):
                if dy == 1:
                    px(img, xx, yy, cedar[1])
                else:
                    px(img, xx, yy, cream[1])
            # Core vertical seam & highlight
            px(img, 15, yy, cream[0])
            if dy >= 2:
                px(img, 16, yy, cream[2])
            # Inner right jamb visible in 3/4 view
            px(img, 20, yy, cream[2] if dy <= 2 else cream[3])
            px(img, 21, yy, cream[0])

        # Apple-seed motifs embossed in back wall of core
        px(img, 13, y_top + 2, wood[2])
        px(img, 13, y_top + 3, wood[0])
        px(img, 18, y_top + 2, wood[2])
        px(img, 18, y_top + 3, wood[0])

        # Horizontal 3/4 shelf floor (2 rows visible top plane)
        y_f1 = y_top + 5
        y_f2 = y_top + 6
        px(img, 10, y_f1, cream[1])
        px(img, 11, y_f1, cream[3])
        hline(img, 12, 19, y_f1, cream[4])
        px(img, 20, y_f1, cream[3])
        px(img, 21, y_f1, cream[0])

        px(img, 10, y_f2, cream[3])
        hline(img, 11, 18, y_f2, cream[5])
        hline(img, 12, 15, y_f2, cream[6])
        hline(img, 19, 20, y_f2, cream[4])
        px(img, 21, y_f2, cream[2])

    # Upper shelf: y = 20..26
    carve_shelf(20)

    # Middle shelf plank front edge: y = 27..28
    hline(img, 10, 15, 27, cream[4])
    hline(img, 16, 20, 27, cream[3])
    px(img, 21, 27, cream[2])
    hline(img, 10, 16, 28, cream[2])
    hline(img, 17, 21, 28, cream[1])

    # Lower shelf: y = 29..35
    carve_shelf(29)

    # Lower cabinet sill front face: y = 36..37
    hline(img, 10, 16, 36, cream[4])
    hline(img, 17, 21, 36, cream[3])
    hline(img, 10, 16, 37, cream[3])
    hline(img, 17, 21, 37, cream[2])

    # 3. Bottom red peel cap cupping the pinched core
    bottom_cap_spans = {
        35: [(4, 6), (25, 27)],
        36: [(4, 7), (24, 27)],
        37: [(3, 9), (22, 28)],
        38: [(3, 28)],
        39: [(3, 28)],
        40: [(3, 28)],
        41: [(4, 27)],
        42: [(5, 26)],
        43: [(6, 25)],
        44: [(8, 14), (17, 23)],
    }
    bottom_mask = mask_from_spans(bottom_cap_spans)
    for (x, y) in bottom_mask:
        dist = math.hypot((x - 9.0) / 1.15, (y - 38.5) * 1.1)
        if dist < 4.2:
            c = red[4]
        elif dist < 8.5:
            c = red[3]
        elif dist < 13.0 and y <= 42:
            c = red[2]
        else:
            c = red[1]
        px(img, x, y, c)

    # Specular shine & cut-peel rim highlight on bottom cap
    hline(img, 6, 8, 39, red[5])
    px(img, 7, 40, red[5])
    hline(img, 10, 15, 39, red[4])
    hline(img, 16, 20, 39, red[3])
    px(img, 5, 36, red[4])
    px(img, 6, 37, red[4])
    px(img, 8, 38, red[4])

    apply_outline(img, bottom_mask, red[0])

    # 4. Top red peel cap (broad 3/4 top dome + front peel overhang)
    top_cap_spans = {
        5: [(8, 13), (18, 23)],
        6: [(5, 26)],
        7: [(4, 27)],
        8: [(3, 28)],
        9: [(2, 29)],
        10: [(2, 29)],
        11: [(2, 29)],
        12: [(2, 29)],
        13: [(2, 29)],
        14: [(2, 29)],
        15: [(3, 28)],
        16: [(5, 26)],
        17: [(9, 22)],
    }
    top_mask = mask_from_spans(top_cap_spans)
    for (x, y) in top_mask:
        dist = math.hypot((x - 9.0) / 1.2, (y - 8.5) * 1.15)
        if dist < 3.6:
            c = red[5]
        elif dist < 8.2:
            c = red[4]
        elif dist < 13.2 and x < 25 and y < 16:
            c = red[3]
        elif dist < 16.5 and x < 27:
            c = red[2]
        else:
            c = red[1]
        px(img, x, y, c)

    # Concave apple stem hollow on top plane
    hline(img, 12, 19, 8, red[2])
    hline(img, 11, 14, 9, red[1])
    hline(img, 15, 19, 9, red[2])
    hline(img, 12, 15, 10, red[2])
    hline(img, 16, 19, 10, red[4])
    hline(img, 15, 18, 11, red[4])

    # Cut peel lower rim highlight
    hline(img, 6, 10, 15, red[4])
    hline(img, 10, 15, 16, red[4])
    hline(img, 16, 21, 16, red[3])

    apply_outline(img, top_mask, red[0])

    # 5. Stout brown stem on top with visible 3/4 cut top plane
    stem_spans = {
        1: [(15, 18)],
        2: [(14, 19)],
        3: [(14, 19)],
        4: [(14, 19)],
        5: [(13, 18)],
        6: [(13, 18)],
        7: [(13, 18)],
        8: [(13, 18)],
        9: [(14, 17)],
    }
    stem_mask = mask_from_spans(stem_spans)
    for (x, y) in stem_mask:
        if y == 2:
            c = wood[6] if x <= 16 else wood[5]
        elif y == 3:
            c = wood[5] if x == 15 else (wood[4] if x <= 17 else wood[3])
        elif y == 4:
            if x == 15:
                c = wood[5]
            elif x == 16:
                c = wood[4]
            elif x == 17:
                c = wood[2]
            else:
                c = wood[1]
        else:
            if x == 14:
                c = wood[5]
            elif x == 15:
                c = wood[4]
            elif x == 16:
                c = wood[3]
            else:
                c = wood[1]
        px(img, x, y, c)

    # Bark grain detail
    px(img, 15, 6, wood[3])
    px(img, 16, 7, wood[2])

    apply_outline(img, stem_mask, wood[0])

    return img


def draw_daisy_quill_rocker():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    blue = PAL["blue"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    coolwhite = PAL["coolwhite"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under hazelnut + soft hover shadows under rocker ends
    hline(img, 4, 13, 14, asphalt[2])
    hline(img, 6, 11, 14, asphalt[1])

    hline(img, 18, 27, 14, asphalt[1])
    hline(img, 20, 25, 14, asphalt[0])
    hline(img, 19, 26, 15, asphalt[1])
    hline(img, 21, 24, 15, ink[0])

    hline(img, 32, 43, 14, asphalt[2])
    hline(img, 34, 41, 14, asphalt[1])

    # 2. Round hazelnut fulcrum in center (x = 18..27, y = 6..14)
    nut_spans = {
        6: [(20, 25)],
        7: [(19, 26)],
        8: [(18, 27)],
        9: [(18, 27)],
        10: [(18, 27)],
        11: [(18, 27)],
        12: [(19, 26)],
        13: [(20, 25)],
        14: [(21, 24)],
    }
    nut_mask = mask_from_spans(nut_spans)
    for (x, y) in nut_mask:
        dist = math.hypot(x - 20.5, y - 8.5)
        if dist < 2.2:
            c = cedar[5]
        elif dist < 3.2 and y <= 9 and x <= 22:
            c = cedar[4]
        elif dist < 4.2:
            c = wood[5] if y <= 9 else wood[4]
        elif dist < 5.6:
            c = wood[3]
        elif dist < 6.8:
            c = wood[2]
        else:
            c = wood[1]
        px(img, x, y, c)

    # Hazelnut pale basal hilum gleam & shell striation
    px(img, 20, 8, cedar[6])
    px(img, 21, 8, cedar[5])
    px(img, 23, 8, wood[5])
    px(img, 21, 10, wood[3])
    px(img, 22, 11, wood[2])

    apply_outline(img, nut_mask, wood[0])

    # 3. Pale quill barrel emerging from seat across fulcrum
    barrel_spans = {
        3: [(17, 19)],
        4: [(14, 19)],
        5: [(14, 19)],
        6: [(14, 19)],
        7: [(14, 16)],
    }
    barrel_mask = mask_from_spans(barrel_spans)
    for (x, y) in barrel_mask:
        if y <= 4:
            px(img, x, y, coolwhite[5])
        elif y == 5:
            px(img, x, y, coolwhite[4])
        else:
            px(img, x, y, coolwhite[2])
    apply_outline(img, barrel_mask, coolwhite[0])

    # 4. Broad blue quill feather balancing across fulcrum out to right feather tip
    vane_bounds = {
        19: (3, 6),
        20: (2, 6),
        21: (2, 6),
        22: (2, 6),
        23: (1, 6),
        24: (1, 7),
        25: (1, 7),
        26: (1, 8),
        27: (1, 9),
        28: (1, 10),
        29: (1, 10),
        30: (1, 8),
        31: (1, 9),
        32: (1, 10),
        33: (1, 10),
        34: (2, 11),
        35: (4, 11),
        36: (3, 11),
        37: (2, 11),
        38: (2, 11),
        39: (2, 11),
        40: (2, 11),
        41: (3, 11),
        42: (3, 10),
        43: (4, 10),
        44: (4, 9),
        45: (5, 9),
        46: (6, 8),
    }
    vane_mask = {
        (x, y)
        for x, (yt, yb) in vane_bounds.items()
        for y in range(yt, yb + 1)
    }

    def spine_y(x):
        if x <= 24:
            return 4
        if x <= 32:
            return 5
        if x <= 40:
            return 6
        return 7

    for x, (yt, yb) in vane_bounds.items():
        sy = spine_y(x)
        for y in range(yt, yb + 1):
            if y < sy:
                if y == yt + 1 and (21 <= x <= 33 or 37 <= x <= 40):
                    c = blue[5]
                elif (x + y) % 3 == 0:
                    c = blue[3]
                else:
                    c = blue[4]
            elif y == sy:
                c = coolwhite[5] if x <= 30 else blue[5]
            else:
                if y == yb - 1:
                    c = blue[1]
                elif y == yb - 2 and x >= 34:
                    c = blue[2]
                elif y == sy + 1 and y < yb - 1:
                    c = blue[2]
                elif (x - y) % 3 == 0:
                    c = blue[4]
                else:
                    c = blue[3]
            px(img, x, y, c)

    skip_join = {(19, 4), (19, 5)}
    apply_outline(img, vane_mask, blue[0], skip_set=skip_join)
    px(img, 19, 4, coolwhite[5])
    px(img, 19, 5, coolwhite[3])

    # 5. Cupped yellow daisy-petal seat on the left end (x = 1..16, y = 1..12)
    seat_spans = {
        1: [(4, 7), (9, 12)],
        2: [(3, 14)],
        3: [(2, 15)],
        4: [(1, 15)],
        5: [(1, 16)],
        6: [(1, 16)],
        7: [(1, 16)],
        8: [(1, 15)],
        9: [(2, 15)],
        10: [(2, 14)],
        11: [(3, 8), (10, 14)],
        12: [(4, 7), (10, 13)],
    }
    seat_mask = mask_from_spans(seat_spans)

    # Base petal shading
    for (x, y) in seat_mask:
        if y <= 3:
            c = yellow[5] if x <= 7 else yellow[4]
        elif y <= 7:
            c = yellow[5] if x <= 3 else yellow[4]
        elif y == 8:
            c = yellow[5] if x <= 8 else yellow[4]
        elif y == 9:
            c = yellow[4] if x <= 8 else yellow[3]
        elif y == 10:
            c = yellow[3] if x <= 7 else yellow[2]
        else:
            c = yellow[2] if x <= 6 else yellow[1]
        px(img, x, y, c)

    # Concave cupped seat interior (top-left inner wall in warm shadow, opposite wall lit)
    hline(img, 4, 8, 4, yellow[1])
    hline(img, 5, 7, 4, orange[2])
    hline(img, 9, 12, 4, yellow[3])

    hline(img, 4, 7, 5, orange[2])
    px(img, 8, 5, yellow[2])
    hline(img, 9, 11, 5, yellow[3])
    hline(img, 12, 13, 5, yellow[4])

    hline(img, 4, 6, 6, yellow[1])
    hline(img, 7, 9, 6, orange[3])
    px(img, 10, 6, yellow[2])
    hline(img, 11, 13, 6, yellow[4])

    hline(img, 5, 6, 7, yellow[2])
    hline(img, 7, 9, 7, yellow[2])
    px(img, 8, 7, orange[3])
    hline(img, 10, 12, 7, yellow[4])

    # Petal division creases on back and front overlapping petals
    px(img, 8, 2, yellow[2])
    px(img, 8, 3, yellow[2])
    px(img, 9, 8, yellow[2])
    px(img, 9, 9, yellow[1])
    px(img, 9, 10, yellow[0])

    apply_outline(img, seat_mask, yellow[0])

    return img


def draw_peapod_bowling_return():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    foliage = PAL["foliage"]
    green = PAL["green"]
    red = PAL["red"]
    pink = PAL["pink"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Ground contact shadow
    hline(img, 4, 27, 14, asphalt[2])
    hline(img, 5, 11, 14, asphalt[1])
    hline(img, 20, 26, 14, asphalt[1])
    hline(img, 6, 10, 14, asphalt[0])
    hline(img, 21, 25, 14, asphalt[0])

    hline(img, 5, 10, 15, asphalt[1])
    hline(img, 6, 9, 15, ink[0])
    hline(img, 21, 26, 15, asphalt[1])
    hline(img, 22, 25, 15, ink[0])

    # 2. Split pea pod back rim, curled stem/tail ends, and dark open trough
    pod_back_spans = {
        1: [(6, 25), (28, 29)],
        2: [(2, 30)],
        3: [(1, 30)],
        4: [(1, 30)],
        5: [(2, 30)],
        6: [(3, 29)],
        7: [(3, 28)],
        8: [(4, 27)],
    }
    pod_back_mask = mask_from_spans(pod_back_spans)
    for (x, y) in pod_back_mask:
        if y == 2 and 5 <= x <= 25:
            c = foliage[6] if x <= 15 else foliage[5]
        elif x <= 4:
            c = foliage[5] if (x <= 3 and y <= 3) else foliage[4]
        elif x >= 26:
            if x <= 28 and y <= 3:
                c = foliage[5]
            elif x <= 28:
                c = foliage[4]
            else:
                c = foliage[2]
        else:
            # Open concave interior trough
            if y <= 4:
                c = foliage[1]
            elif y <= 6:
                c = green[1]
            else:
                c = green[2]
        px(img, x, y, c)

    apply_outline(img, pod_back_mask, foliage[0])

    # 3. Three round coral berries in a row inside the open pod (cx = 8, 15, 22, cy = 5)
    for cx in (8, 15, 22):
        cy = 5
        berry_mask = set()
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 11:
                    berry_mask.add((cx + dx, cy + dy))

        for (x, y) in berry_mask:
            dx = x - cx
            dy = y - cy
            if dx == -1 and dy == -1:
                c = pink[5]
            elif (dx, dy) in ((-1, -2), (0, -2), (-2, -1), (0, -1), (-1, 0)):
                c = red[5]
            elif dx <= 0 and dy <= 0:
                c = red[4]
            elif dx + dy <= 1:
                c = red[3]
            elif dx >= 1 and dy >= 1:
                c = red[1]
            else:
                c = red[2]
            px(img, x, y, c)

        apply_outline(img, berry_mask, red[0])

    # 4. Curled front lip & rounded lower belly of the pea pod holding the berries
    pod_front_spans = {
        6: [(3, 4), (27, 28)],
        7: [(3, 28)],
        8: [(3, 28)],
        9: [(4, 27)],
        10: [(4, 27)],
        11: [(5, 26)],
        12: [(7, 24)],
    }
    pod_front_mask = mask_from_spans(pod_front_spans)
    for (x, y) in pod_front_mask:
        if y == 8:
            # Bright top highlight of the curled-over front lip
            c = foliage[6] if x <= 18 else foliage[5]
        elif y == 9:
            # Under-curl tuck crease across front, scroll hooks at ends
            if x <= 5:
                c = foliage[5]
            elif x >= 26:
                c = foliage[4]
            else:
                c = foliage[1]
        elif y == 10:
            c = foliage[4] if x <= 18 else foliage[3]
        elif y == 11:
            if x <= 12:
                c = foliage[3]
            elif x <= 22:
                c = foliage[2]
            else:
                c = foliage[1]
        else:
            c = foliage[3]
        px(img, x, y, c)

    apply_outline(img, pod_front_mask, foliage[0])
    # Accentuate curled lip scroll hooks at both ends
    px(img, 4, 7, foliage[6])
    px(img, 27, 7, foliage[5])

    # 5. Two splayed brown twig feet propping up the pea pod
    left_foot_spans = {
        11: [(7, 9)],
        12: [(6, 10)],
        13: [(5, 10)],
        14: [(5, 7)],
    }
    left_foot_mask = mask_from_spans(left_foot_spans)
    for (x, y) in left_foot_mask:
        if x <= 7 and y <= 13:
            c = wood[5] if x == 6 else wood[4]
        elif x == 8:
            c = wood[3]
        else:
            c = wood[2]
        px(img, x, y, c)
    apply_outline(img, left_foot_mask, wood[0])
    px(img, 7, 12, wood[5])
    px(img, 6, 13, wood[4])

    right_foot_spans = {
        11: [(22, 24)],
        12: [(21, 25)],
        13: [(21, 26)],
        14: [(24, 26)],
    }
    right_foot_mask = mask_from_spans(right_foot_spans)
    for (x, y) in right_foot_mask:
        if x <= 23:
            c = wood[4] if y == 12 else wood[3]
        elif x == 24:
            c = wood[3] if y <= 12 else wood[2]
        else:
            c = wood[1]
        px(img, x, y, c)
    apply_outline(img, right_foot_mask, wood[0])
    px(img, 23, 12, wood[4])
    px(img, 25, 13, wood[3])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-fairy-apple-core-cabinet", (32, 48), draw_apple_core_cabinet()),
        ("fa-daisy-quill-rocker", (48, 16), draw_daisy_quill_rocker()),
        ("fa-peapod-bowling-return", (32, 16), draw_peapod_bowling_return()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()