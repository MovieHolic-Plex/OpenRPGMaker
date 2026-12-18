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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_brocade_drum_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    red = PAL["red"]
    yel = PAL["yellow"]
    wood = PAL["wood"]

    # 1. Opaque contact shadow beneath the drum seat (shifted bottom-right)
    hline(img, 7, 25, 28, ink[0])
    hline(img, 8, 25, 29, ink[0])
    px(img, 26, 29, pav[0])
    px(img, 7, 29, pav[0])
    hline(img, 11, 22, 30, ink[0])
    hline(img, 9, 10, 30, pav[0])
    hline(img, 23, 24, 30, pav[0])

    # Helper for cylindrical red lacquer shading from top-left light
    def red_cylinder_color(x, x1, x2, is_lip=False):
        if x == x1 or x == x2:
            return red[0]
        span = max(1, x2 - x1)
        t = (x - x1) / span
        if t < 0.14:
            idx = 2
        elif t < 0.28:
            idx = 4
        elif t < 0.38:
            idx = 5 if is_lip else 4
        elif t < 0.60:
            idx = 3
        elif t < 0.80:
            idx = 2
        else:
            idx = 1
        if is_lip and idx < 5 and 0.15 <= t <= 0.55:
            idx = min(5, idx + 1)
        return red[idx]

    # 2. Recessed dark waist core between the two flared wooden halves
    for y in range(17, 22):
        for x in range(10, 22):
            if x in (10, 21):
                px(img, x, y, wood[0])
            elif x < 16:
                px(img, x, y, red[0])
            else:
                px(img, x, y, wood[0])

    # 3. Lower flared red wooden half (y = 20..29)
    lower_spans = {
        20: (9, 22),
        21: (8, 23),
        22: (7, 24),
        23: (6, 25),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }
    for y, (x1, x2) in lower_spans.items():
        for x in range(x1, x2 + 1):
            # 3/4 waist lip curve: dip 1px in front center at y=20
            if y == 20 and 12 <= x <= 19:
                continue
            if y == 20 and (x in (10, 11, 20, 21)):
                px(img, x, y, red[0])
                continue
            if y == 21 and 12 <= x <= 19:
                px(img, x, y, red[0])
                continue
            # Bottom outline
            if y == 29:
                px(img, x, y, red[0])
            elif y == 28 and (x <= 10 or x >= 21):
                px(img, x, y, red[0])
            elif y == 27 and (x <= 7 or x >= 24):
                px(img, x, y, red[0])
            else:
                is_foot_rim = (y == 26 and 7 <= x <= 24) or (y == 27 and 9 <= x <= 22)
                c = red_cylinder_color(x, x1, x2, is_lip=is_foot_rim)
                # Specular vertical highlight streak on flared curve
                if x in (9, 10) and 22 <= y <= 26:
                    c = red[5] if x == 9 else red[4]
                px(img, x, y, c)

    # 4. Upper flared red wooden half (y = 11..18)
    upper_spans = {
        11: (5, 26),
        12: (5, 26),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (8, 23),
        17: (9, 22),
        18: (11, 20),
    }
    for y, (x1, x2) in upper_spans.items():
        for x in range(x1, x2 + 1):
            if y == 18:
                px(img, x, y, red[0])
            elif y == 17 and (x <= 10 or x >= 21):
                px(img, x, y, red[0])
            else:
                c = red_cylinder_color(x, x1, x2, is_lip=(y == 13))
                if x in (9, 10) and 13 <= y <= 16:
                    c = red[5] if x == 9 else red[4]
                px(img, x, y, c)

    # 5. Thick gold cords drawing the two flared red halves together across the front
    def gold_shade(x, bright_bias=0):
        if x <= 11:
            idx = 4 + bright_bias
        elif x <= 16:
            idx = 3 + bright_bias
        elif x <= 20:
            idx = 2 + bright_bias
        else:
            idx = 1 + bright_bias
        return yel[max(0, min(5, idx))]

    # Four thick 2px hourglass tension cords across the front
    # Outer-left cord
    outer_l = [(7, 13), (7, 14), (8, 15), (8, 16), (9, 17), (9, 18), (9, 19), (9, 20), (8, 21), (8, 22), (7, 23), (7, 24), (7, 25)]
    for cx, cy in outer_l:
        px(img, cx, cy, gold_shade(cx, 1))
        px(img, cx + 1, cy, gold_shade(cx + 1, 0))
    px(img, 7, 12, yel[0])
    px(img, 8, 12, yel[1])
    px(img, 7, 26, yel[0])
    px(img, 8, 26, yel[0])

    # Center-left cord
    inner_l = [(12, 13), (12, 14), (12, 15), (13, 16), (13, 17), (14, 18), (14, 19), (14, 20), (13, 21), (13, 22), (12, 23), (12, 24), (12, 25), (12, 26)]
    for cx, cy in inner_l:
        px(img, cx, cy, yel[5] if cy in (14, 15, 22, 23) else gold_shade(cx, 1))
        px(img, cx + 1, cy, gold_shade(cx + 1, 0))
        px(img, cx - 1, cy, yel[0] if cy in (18, 19, 20) else img.getpixel((cx - 1, cy)))
    px(img, 12, 13, yel[1])
    px(img, 13, 13, yel[0])
    px(img, 12, 27, yel[0])
    px(img, 13, 27, yel[0])

    # Center-right cord
    inner_r = [(18, 13), (18, 14), (18, 15), (17, 16), (17, 17), (16, 18), (16, 19), (16, 20), (17, 21), (17, 22), (18, 23), (18, 24), (18, 25), (18, 26)]
    for cx, cy in inner_r:
        px(img, cx, cy, gold_shade(cx, 1))
        px(img, cx + 1, cy, gold_shade(cx + 1, -1))
    px(img, 18, 13, yel[0])
    px(img, 19, 13, yel[0])
    px(img, 18, 27, yel[0])
    px(img, 19, 27, yel[0])

    # Outer-right cord
    outer_r = [(23, 13), (23, 14), (22, 15), (22, 16), (21, 17), (21, 18), (21, 19), (21, 20), (22, 21), (22, 22), (23, 23), (23, 24), (23, 25)]
    for cx, cy in outer_r:
        px(img, cx, cy, gold_shade(cx, 1))
        px(img, cx + 1, cy, yel[1])
    px(img, 23, 12, yel[0])
    px(img, 24, 12, yel[0])
    px(img, 23, 26, yel[0])
    px(img, 24, 26, yel[0])

    # Horizontal waist cinch cord & central gold knot drawing the cords tight across the waist
    for x in range(9, 23):
        px(img, x, 18, yel[0] if x in (9, 22) else gold_shade(x, 1))
        px(img, x, 19, yel[0] if x in (9, 22) else gold_shade(x, 0))
        px(img, x, 20, yel[0])
    # Ornate central waist knot (x = 14..17, y = 18..20)
    px(img, 14, 18, yel[5])
    px(img, 15, 18, yel[5])
    px(img, 16, 18, yel[4])
    px(img, 17, 18, yel[3])
    px(img, 14, 19, yel[4])
    px(img, 15, 19, yel[3])
    px(img, 16, 19, yel[4])
    px(img, 17, 19, yel[2])
    px(img, 15, 20, yel[1])
    px(img, 16, 20, yel[1])

    # 6. Broad Indigo Brocade Cushion on Top (3/4 top-down plane: y = 1..12, x = 4..27)
    cushion_spans = {
        1: (10, 21),
        2: (7, 24),
        3: (5, 26),
        4: (4, 27),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (5, 26),
        10: (6, 25),
        11: (8, 23),
        12: (11, 20),
    }
    for y, (x1, x2) in cushion_spans.items():
        for x in range(x1, x2 + 1):
            # Outer outline of the indigo cushion
            is_edge = (
                y == 1
                or y == 12
                or x == x1
                or x == x2
                or (y == 2 and (x <= 9 or x >= 22))
                or (y == 3 and (x <= 6 or x >= 25))
                or (y == 10 and (x <= 7 or x >= 24))
                or (y == 11 and (x <= 10 or x >= 21))
            )
            if is_edge:
                px(img, x, y, navy[0])
                continue

            # Top plane of cushion (y = 2..8) vs plump front bolster side (y = 9..11)
            dx = (x - 12.0) / 11.0
            dy = (y - 4.2) / 4.2
            dist = math.sqrt(dx * dx + dy * dy)

            if y <= 7 or (y == 8 and 8 <= x <= 23):
                if dist < 0.36:
                    c = navy[5]
                elif dist < 0.68:
                    c = navy[4]
                elif dist < 1.02:
                    c = navy[3]
                else:
                    c = navy[2]
            else:
                # Plump front roll of cushion shaded underneath
                if x < 11:
                    c = navy[3] if y == 8 else navy[2]
                elif x < 18:
                    c = navy[2]
                else:
                    c = navy[1]
            px(img, x, y, c)

    # Gold brocade piping stitch along the cushion's lower seam
    for x in range(7, 25):
        if 11 <= x <= 20:
            py = 11
        elif 8 <= x <= 23:
            py = 10
        else:
            py = 9
        px(img, x, py, yel[4] if x < 14 else (yel[3] if x < 19 else yel[2]))

    # Woven brocade diamond/lotus motifs on the broad indigo top plane
    # Center brocade medallion (x = 14..17, y = 4..6)
    px(img, 15, 4, yel[4])
    px(img, 16, 4, yel[3])
    px(img, 14, 5, yel[4])
    px(img, 15, 5, blue[4])
    px(img, 16, 5, blue[3])
    px(img, 17, 5, yel[3])
    px(img, 15, 6, yel[3])
    px(img, 16, 6, yel[2])

    # Left & right flanking brocade blossoms on top plane
    px(img, 9, 5, yel[4])
    px(img, 10, 4, blue[5])
    px(img, 10, 5, yel[5])
    px(img, 10, 6, blue[4])
    px(img, 11, 5, yel[3])

    px(img, 20, 5, yel[3])
    px(img, 21, 4, blue[4])
    px(img, 21, 5, yel[3])
    px(img, 21, 6, blue[3])
    px(img, 22, 5, yel[2])

    return img


def draw_flower_barge():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    yel = PAL["yellow"]
    straw = PAL["straw"]
    grn = PAL["green"]
    fol = PAL["foliage"]
    wht = PAL["white"]
    crm = PAL["cream"]

    # 1. Soft opaque contact shadow under the flat keel (y = 15)
    hline(img, 11, 37, 15, ink[0])
    hline(img, 9, 10, 15, pav[0])
    hline(img, 38, 39, 15, pav[0])

    # 2. Flat bronze keel at bottom (y = 13..14, x = 10..37)
    for x in range(10, 38):
        if x in (10, 37):
            px(img, x, 13, yel[0])
            px(img, x, 14, yel[0])
        else:
            if x < 18:
                top_c = yel[4]
                bot_c = yel[1]
            elif x < 26:
                top_c = yel[3]
                bot_c = yel[1]
            elif x < 33:
                top_c = yel[2]
                bot_c = yel[0]
            else:
                top_c = straw[1]
                bot_c = yel[0]
            px(img, x, 13, top_c)
            px(img, x, 14, bot_c)

    # 3. Shallow bronze vessel back rim & 3/4 open basin interior (y = 4..9)
    for x in range(8, 40):
        px(img, x, 4, yel[0])
        px(img, x, 5, yel[3] if x < 22 else (yel[2] if x < 32 else straw[1]))
        for y in range(6, 9):
            px(img, x, y, fol[0] if y == 6 else fol[1])

    # 4. Shallow bronze lower hull belly between green lip and flat keel (y = 10..12)
    hull_spans = {
        10: (6, 41),
        11: (8, 39),
        12: (11, 36),
    }
    for y, (x1, x2) in hull_spans.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or (y == 12 and (x <= 12 or x >= 35)):
                px(img, x, y, yel[0])
            else:
                t = (x - x1) / max(1, (x2 - x1))
                if t < 0.18:
                    c = yel[3]
                elif t < 0.36:
                    c = yel[5] if y == 11 else yel[4]
                elif t < 0.58:
                    c = yel[3]
                elif t < 0.78:
                    c = yel[2]
                else:
                    c = yel[1]
                # Subtle engraved bronze ornament dots along y=11
                if y == 11 and x in (15, 20, 27, 32):
                    c = straw[2] if x < 25 else yel[1]
                px(img, x, y, c)

    # 5. High curled bronze ends (left scroll x = 1..10, right scroll x = 37..46, y = 1..10)
    # Left curled prow (3D thickness + inward spiral scroll)
    left_scroll = [
        # (x, y, shade_index_in_yel)
        (3, 1, 0), (4, 1, 0), (5, 1, 0), (6, 1, 0),
        (2, 2, 0), (3, 2, 5), (4, 2, 5), (5, 2, 4), (6, 2, 3), (7, 2, 0),
        (1, 3, 0), (2, 3, 5), (3, 3, 4), (4, 3, 0), (6, 3, 4), (7, 3, 3), (8, 3, 0),
        (1, 4, 0), (2, 4, 5), (3, 4, 3), (4, 4, 0), (5, 4, 0), (6, 4, 4), (7, 4, 2), (8, 4, 0),
        (1, 5, 0), (2, 5, 4), (3, 5, 3), (4, 5, 2), (6, 5, 0), (7, 5, 0),
        (1, 6, 0), (2, 6, 4), (3, 6, 4), (4, 6, 3), (5, 6, 2), (6, 6, 0),
        (2, 7, 0), (3, 7, 4), (4, 7, 4), (5, 7, 3), (6, 7, 2), (7, 7, 1), (8, 7, 0),
        (3, 8, 0), (4, 8, 3), (5, 8, 4), (6, 8, 3), (7, 8, 2), (8, 8, 1),
        (4, 9, 0), (5, 9, 3), (6, 9, 4), (7, 9, 3), (8, 9, 2),
        (5, 10, 0), (6, 10, 2), (7, 10, 3),
    ]
    for sx, sy, sidx in left_scroll:
        px(img, sx, sy, yel[sidx])

    # Right curled stern (mirror geometry, shaded with top-left light)
    right_scroll = [
        (41, 1, 0), (42, 1, 0), (43, 1, 0), (44, 1, 0),
        (40, 2, 0), (41, 2, 4), (42, 2, 4), (43, 2, 3), (44, 2, 2), (45, 2, 0),
        (39, 3, 0), (40, 3, 4), (41, 3, 2), (43, 3, 0), (44, 3, 3), (45, 3, 2), (46, 3, 0),
        (39, 4, 0), (40, 4, 3), (41, 4, 2), (42, 4, 0), (43, 4, 0), (44, 4, 3), (45, 4, 1), (46, 4, 0),
        (40, 5, 0), (41, 5, 0), (43, 5, 3), (44, 5, 2), (45, 5, 1), (46, 5, 0),
        (41, 6, 0), (42, 6, 3), (43, 6, 3), (44, 6, 2), (45, 6, 1), (46, 6, 0),
        (39, 7, 0), (40, 7, 3), (41, 7, 3), (42, 7, 2), (43, 7, 2), (44, 7, 1), (45, 7, 0),
        (39, 8, 2), (40, 8, 3), (41, 8, 2), (42, 8, 2), (43, 8, 1), (44, 8, 0),
        (39, 9, 2), (40, 9, 2), (41, 9, 2), (42, 9, 1), (43, 9, 0),
        (40, 10, 2), (41, 10, 1), (42, 10, 0),
    ]
    for sx, sy, sidx in right_scroll:
        px(img, sx, sy, yel[sidx])

    # 6. Lush dark-green magnolia leaves tucked around the three blossoms in the basin
    leaf_pixels = [
        (9, 6, 2), (10, 5, 4), (10, 6, 3), (11, 6, 2), (10, 7, 2),
        (18, 4, 0), (19, 4, 4), (18, 5, 3), (19, 5, 5), (19, 6, 3), (18, 7, 2), (19, 7, 2),
        (28, 4, 4), (29, 4, 0), (28, 5, 4), (29, 5, 3), (28, 6, 3), (28, 7, 2), (29, 7, 2),
        (37, 5, 3), (38, 6, 2), (37, 6, 3), (37, 7, 1),
    ]
    for lx, ly, lidx in leaf_pixels:
        px(img, lx, ly, fol[lidx])

    # 7. Three white magnolia blossoms nested inside the vessel above the green front lip
    def draw_magnolia(cx, top_y):
        # Cupped multi-petal ivory-white magnolia blossom with golden-cream stamen core
        petals = [
            # Back tip
            (-1, 0, wht[0]), (0, 0, wht[0]), (1, 0, wht[0]),
            # Upper petal crown
            (-2, 1, wht[0]), (-1, 1, wht[6]), (0, 1, wht[6]), (1, 1, wht[5]), (2, 1, wht[0]),
            # Spreading side & upper tepals
            (-3, 2, wht[0]), (-2, 2, wht[6]), (-1, 2, wht[6]), (0, 2, wht[5]), (1, 2, wht[4]), (2, 2, wht[5]), (3, 2, wht[0]),
            # Blossom heart with warm golden stamen
            (-4, 3, wht[0]), (-3, 3, wht[6]), (-2, 3, wht[5]), (-1, 3, crm[5]), (0, 3, yel[4]), (1, 3, wht[3]), (2, 3, wht[4]), (3, 3, wht[3]), (4, 3, wht[0]),
            (-4, 4, wht[0]), (-3, 4, wht[6]), (-2, 4, wht[4]), (-1, 4, yel[4]), (0, 4, crm[3]), (1, 4, wht[5]), (2, 4, wht[3]), (3, 4, wht[2]), (4, 4, wht[0]),
            # Cupped front & side petals catching top-left light
            (-3, 5, wht[0]), (-2, 5, wht[5]), (-1, 5, wht[6]), (0, 5, wht[6]), (1, 5, wht[4]), (2, 5, wht[2]), (3, 5, wht[0]),
            (-2, 6, wht[0]), (-1, 6, wht[4]), (0, 6, wht[5]), (1, 6, wht[3]), (2, 6, wht[0]),
            (-1, 7, wht[0]), (0, 7, wht[3]), (1, 7, wht[0]),
        ]
        for dx, dy, col in petals:
            px(img, cx + dx, top_y + dy, col)

    # Left blossom (cx=14, y=1..8), taller middle blossom (cx=24, y=0..7), right blossom (cx=33, y=1..8)
    draw_magnolia(14, 1)
    draw_magnolia(24, 0)
    # Add 1px extra lower cup base to center blossom so it sits flush with the green front lip
    px(img, 23, 7, wht[3])
    px(img, 24, 7, wht[4])
    px(img, 25, 7, wht[2])
    px(img, 22, 7, wht[0])
    px(img, 26, 7, wht[0])
    draw_magnolia(33, 1)

    # 8. Sculpted Green Front Lip across the front gunwale (y = 8..10, x = 8..39)
    for x in range(8, 40):
        # Slight 3/4 boat curvature: ends sit at y=8..9, broad middle lip spans y=8..10
        if x in (8, 39):
            px(img, x, 8, grn[0])
            px(img, x, 9, grn[0])
        elif x <= 11 or x >= 36:
            top_g = grn[5] if x <= 11 else grn[3]
            bot_g = grn[2] if x <= 11 else grn[1]
            px(img, x, 8, top_g)
            px(img, x, 9, bot_g)
            px(img, x, 10, grn[0])
        else:
            # Main front green lip below the three blossoms
            if x < 19:
                hi_g = grn[5]
                mid_g = grn[3]
            elif x < 28:
                hi_g = grn[4]
                mid_g = grn[2]
            else:
                hi_g = grn[3]
                mid_g = grn[1]
            # Inner lip shadow/rim line at y=8 where blossoms don't overlap, bright rolled lip at y=9, bevel + dark edge at y=10
            if x in (12, 18, 19, 20, 28, 29, 35):
                px(img, x, 8, grn[2] if x < 25 else grn[1])
            px(img, x, 9, hi_g)
            px(img, x, 10, mid_g if y % 2 == 0 else mid_g)
    # Dark green underside outline separating the green front lip cleanly from the bronze hull
    for x in range(12, 36):
        px(img, x, 10, grn[2] if x < 20 else (grn[1] if x < 30 else grn[0]))
    px(img, 11, 10, grn[0])
    px(img, 36, 10, grn[0])

    return img


def draw_prayer_sash_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    dw = PAL["darkwood"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    red = PAL["red"]

    # 1. Opaque contact shadow beneath the round foot (y = 43..46)
    for y in range(43, 47):
        for x in range(6, 28):
            dx = (x - 16.5) / 10.5
            dy = (y - 42.2) / 4.2
            d = dx * dx + dy * dy
            if d <= 0.88:
                px(img, x, y, ink[0])
            elif d <= 1.05:
                px(img, x, y, pav[0])

    # 2. Round dark-wood foot in 3/4 top-down view (ellipse top plane y=34..43 + 2px extruded rim y=43..45)
    cx_foot, cy_foot = 15.5, 38.5
    rx_foot, ry_foot = 10.5, 4.5

    # Front vertical thickness of the round foot
    for y in range(38, 46):
        for x in range(5, 27):
            dx = (x - cx_foot) / rx_foot
            # Check if within horizontal span and between shifted ellipses
            if abs(dx) <= 1.0:
                max_y_top = cy_foot + ry_foot * math.sqrt(max(0.0, 1.0 - dx * dx))
                max_y_bot = max_y_top + 2.0
                if max_y_top - 0.5 <= y <= max_y_bot + 0.4:
                    if y >= max_y_bot - 0.55 or abs(dx) > 0.92:
                        px(img, x, y, dw[0])
                    else:
                        if x < 11:
                            px(img, x, y, dw[3])
                        elif x < 18:
                            px(img, x, y, dw[2])
                        else:
                            px(img, x, y, dw[1])

    # Top plane of the round foot
    for y in range(34, 44):
        for x in range(5, 27):
            dx = (x - cx_foot) / rx_foot
            dy = (y - cy_foot) / ry_foot
            d = dx * dx + dy * dy
            if d <= 1.04:
                if d >= 0.82:
                    px(img, x, y, dw[0])
                else:
                    # Top-left lighting across the circular wooden top plane
                    light = -0.65 * dx - 0.55 * dy
                    if light > 0.42:
                        c = dw[5]
                    elif light > 0.12:
                        c = dw[4]
                    elif light > -0.22:
                        c = dw[3]
                    else:
                        c = dw[2]
                    # Subtle cast shadow from central shaft to right-bottom
                    if x >= 16 and 38 <= y <= 41:
                        c = dw[1] if y <= 40 and x <= 21 else dw[2]
                    px(img, x, y, c)

    # Turned inner collar ring where the stand rises from the round foot
    for y in range(36, 41):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.2
            dy = (y - 38.2) / 1.9
            d = dx * dx + dy * dy
            if 0.55 <= d <= 1.08:
                if y >= 39:
                    px(img, x, y, dw[0] if y == 40 else dw[2])
                else:
                    px(img, x, y, dw[4] if x < 16 else dw[2])

    # 3. Dark Forked Stand rising from the round foot
    # Central vertical post (x = 14..17, y = 18..38)
    for y in range(18, 39):
        px(img, 14, y, dw[0])
        px(img, 15, y, dw[5] if y < 24 else dw[4])
        px(img, 16, y, dw[3] if y < 23 else dw[2])
        px(img, 17, y, dw[0])
    # Rounded post base seating into collar
    px(img, 15, 38, dw[0])
    px(img, 16, 38, dw[0])

    # Carved fork junction / node collar at y = 17..20
    hline(img, 13, 18, 19, dw[0])
    px(img, 13, 18, dw[0])
    px(img, 14, 18, dw[5])
    px(img, 15, 18, dw[4])
    px(img, 16, 18, dw[3])
    px(img, 17, 18, dw[1])
    px(img, 18, 18, dw[0])

    # Wide Y-fork curved branches sweeping out from (13..18, 17) to upturned prongs at x=2..5 and x=26..29
    left_branch_rows = {
        17: (11, 15),
        16: (9, 14),
        15: (7, 12),
        14: (5, 10),
        13: (4, 8),
        12: (3, 7),
        11: (2, 6),
    }
    for y, (x1, x2) in left_branch_rows.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                px(img, x, y, dw[0])
            elif x == x1 + 1:
                px(img, x, y, dw[5] if y <= 14 else dw[4])
            elif x == x1 + 2:
                px(img, x, y, dw[3])
            else:
                px(img, x, y, dw[2])

    right_branch_rows = {
        17: (16, 20),
        16: (17, 22),
        15: (19, 24),
        14: (21, 26),
        13: (23, 27),
        12: (24, 28),
        11: (25, 29),
    }
    for y, (x1, x2) in right_branch_rows.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                px(img, x, y, dw[0])
            elif x == x1 + 1:
                px(img, x, y, dw[4] if y <= 13 else dw[3])
            elif x == x1 + 2:
                px(img, x, y, dw[2])
            else:
                px(img, x, y, dw[1])

    # Upturned left fork prong (x = 2..5, y = 2..10) with 3/4 top finial plane
    hline(img, 3, 4, 2, dw[0])
    px(img, 2, 3, dw[0])
    px(img, 3, 3, dw[5])
    px(img, 4, 3, dw[4])
    px(img, 5, 3, dw[0])
    for y in range(4, 11):
        px(img, 2, y, dw[0])
        px(img, 3, y, dw[5] if y <= 7 else dw[4])
        px(img, 4, y, dw[3] if y <= 7 else dw[2])
        px(img, 5, y, dw[0])

    # Upturned right fork prong (x = 26..29, y = 2..10) with 3/4 top finial plane
    hline(img, 27, 28, 2, dw[0])
    px(img, 26, 3, dw[0])
    px(img, 27, 3, dw[4])
    px(img, 28, 3, dw[3])
    px(img, 29, 3, dw[0])
    for y in range(4, 11):
        px(img, 26, y, dw[0])
        px(img, 27, y, dw[4] if y <= 6 else dw[3])
        px(img, 28, y, dw[2] if y <= 6 else dw[1])
        px(img, 29, y, dw[0])

    # Horizontal dark-wood cross-rail cradled across the fork (y = 6..9, x = 5..26)
    for x in range(5, 27):
        px(img, x, 6, dw[0])
        px(img, x, 7, dw[4] if x < 16 else dw[3])
        px(img, x, 8, dw[2] if x < 16 else dw[1])
        px(img, x, 9, dw[0])

    # 4. Two Broad Saffron Sashes with pointed ends falling to different heights across the front
    def draw_saffron_sash(x_left, x_right, straight_bottom_y, is_left_sash):
        width = x_right - x_left + 1  # 9 px broad
        cx_sash = (x_left + x_right) // 2

        # A. 3/4 Rounded top fold wrapping over the fork cross-rail (y = 5..8)
        hline(img, x_left + 1, x_right - 1, 5, org[0])
        for y in range(6, 9):
            for x in range(x_left, x_right + 1):
                if x in (x_left, x_right):
                    px(img, x, y, org[0])
                else:
                    rel = x - x_left
                    if y == 6:
                        c = org[5] if (rel <= 5 and is_left_sash) or rel <= 3 else org[4]
                    elif y == 7:
                        c = org[5] if rel <= 3 else (org[4] if rel <= 6 else org[3])
                    else:
                        # Front fold crest catching top-left light before dropping vertically
                        c = org[4] if rel <= 4 else org[3]
                    px(img, x, y, c)

        # B. Broad vertical front drape (y = 9..straight_bottom_y)
        for y in range(9, straight_bottom_y + 1):
            for x in range(x_left, x_right + 1):
                if x in (x_left, x_right):
                    px(img, x, y, org[0])
                    continue
                rel = x - x_left  # 1..7
                # Soft vertical silk pleat shading + top-to-bottom light falloff
                if rel in (1, 2):
                    c = org[5] if (y <= 13 and rel == 1 and is_left_sash) else org[4]
                    if y > straight_bottom_y - 4 and rel == 2:
                        c = org[3]
                elif rel == 3:
                    c = org[3] if y < 18 else org[2]
                elif rel in (4, 5):
                    c = org[4] if (y < 14 and rel == 4) else org[3]
                    if not is_left_sash and y > 18 and rel == 5:
                        c = org[2]
                else:
                    # Right inner edge of sash shaded darker
                    c = org[2] if y < 16 else org[1]

                # Woven gold brocade band near top fold (y = 11)
                if y == 11:
                    c = yel[4] if rel <= 3 else (yel[3] if rel <= 5 else yel[2])
                px(img, x, y, c)

        # C. Sacred woven lotus-diamond emblem centered on each saffron sash
        em_y = 20 if is_left_sash else 15
        px(img, cx_sash, em_y - 1, yel[4])
        px(img, cx_sash - 1, em_y, yel[4])
        px(img, cx_sash, em_y, red[2])
        px(img, cx_sash + 1, em_y, yel[3])
        px(img, cx_sash, em_y + 1, yel[3])

        # D. Pointed V-end tapering symmetrically (5 rows from width 9 down to 1px sharp tip)
        half = width // 2  # 4
        for step in range(1, half + 1):
            y = straight_bottom_y + step
            lx = x_left + step
            rx = x_right - step
            for x in range(lx, rx + 1):
                if x in (lx, rx):
                    px(img, x, y, org[0])
                else:
                    rel = x - x_left
                    c = org[4] if rel <= 2 else (org[3] if rel <= 5 else org[2])
                    # Parallel golden chevron border 2px inside the pointed tip
                    if x in (lx + 2, rx - 2):
                        c = yel[4] if x <= cx_sash else yel[3]
                    elif lx + 1 == rx - 1 and x == cx_sash:
                        c = yel[4]
                    px(img, x, y, c)

        # Gold chevron apex on the row just above the tip
        px(img, cx_sash, straight_bottom_y + half - 2, yel[4])
        px(img, cx_sash - 1, straight_bottom_y + half - 3, yel[4])
        px(img, cx_sash + 1, straight_bottom_y + half - 3, yel[3])
        # Crisp pointed dark-saffron tip pixel + tiny gold tassel bead
        tip_y = straight_bottom_y + half
        px(img, cx_sash, tip_y, org[0])
        px(img, cx_sash, tip_y + 1, yel[3] if is_left_sash else yel[2])
        px(img, cx_sash, tip_y + 2, org[0])

    # Left broad saffron sash (x = 6..14): longer, pointed end falls to y = 37 over back-left of round foot
    draw_saffron_sash(6, 14, 31, is_left_sash=True)
    # Subtle contact shadow from the long left sash point onto the round wooden foot
    px(img, 11, 36, dw[1])
    px(img, 11, 37, dw[1])

    # Right broad saffron sash (x = 17..25): shorter, pointed end falls to y = 28
    draw_saffron_sash(17, 25, 22, is_left_sash=False)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    _ = pathlib.Path(out_dir)

    sprites = [
        ("fa-temple-brocade-drum-seat", (32, 32), draw_brocade_drum_seat()),
        ("fa-temple-flower-barge", (48, 16), draw_flower_barge()),
        ("fa-temple-prayer-sash-rack", (32, 48), draw_prayer_sash_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()