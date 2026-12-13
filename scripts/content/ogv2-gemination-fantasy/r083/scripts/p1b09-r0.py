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
ALLOWED_RGB = {rgba[:3] for cols in P.values() for rgba in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if 0 <= y < img.height:
        for x in range(max(0, x1), min(img.width - 1, x2) + 1):
            img.putpixel((x, y), color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_split_carrot_marker():
    """32x32: Broad orange wooden carrot standing point-down in a square soil block,
    with three chunky green leaf carvings above its notched shoulders."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = P["soil"]
    org = P["orange"]
    fol = P["foliage"]
    pav = P["pavement"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow under the square soil block
    hline(img, 8, 25, 30, pav[1])
    hline(img, 7, 26, 29, pav[0])
    px(img, 27, 29, pav[1])
    for y in range(25, 29):
        px(img, 26, y, pav[0])
    for y in range(26, 29):
        px(img, 27, y, pav[1])
    hline(img, 9, 24, 29, ink[0])

    # 2. Square soil block in strict 3/4 view (top plane y=18..23, front face y=24..28)
    hline(img, 8, 23, 18, soil[0])
    px(img, 7, 19, soil[0])
    px(img, 24, 19, soil[0])
    for x in range(8, 24):
        c = soil[4] if x < 14 else (soil[3] if x < 20 else soil[2])
        px(img, x, 19, c)

    for y in range(20, 23):
        px(img, 6, y, soil[0])
        px(img, 25, y, soil[0])
        for x in range(7, 25):
            if x <= 8:
                c = soil[4] if y == 20 else soil[3]
            elif x >= 23:
                c = soil[1]
            else:
                c = soil[2]
            px(img, x, y, c)

    # Top plane soil clumps & pebble highlights
    for cx, cy, col in [
        (9, 20, soil[4]), (10, 20, soil[3]), (8, 21, soil[4]), (9, 22, soil[3]),
        (10, 22, soil[4]), (11, 22, soil[3]), (20, 20, soil[3]), (21, 20, soil[3]),
        (21, 22, soil[3]), (22, 21, soil[1]), (10, 21, soil[1]), (22, 22, soil[1]),
    ]:
        px(img, cx, cy, col)

    # Recessed dark soil pocket where the carrot tip plunges in
    hline(img, 12, 19, 20, soil[1])
    hline(img, 12, 19, 21, soil[0])
    hline(img, 13, 18, 22, soil[0])

    # Front lip ridge between soil top plane and front vertical wall (y=23)
    px(img, 6, 23, soil[0])
    px(img, 25, 23, soil[0])
    for x in range(7, 25):
        if x < 13:
            c = soil[4]
        elif x <= 18:
            # Pushed-up earth collar in front of carrot point
            c = soil[4] if x <= 15 else soil[3]
        elif x <= 22:
            c = soil[3]
        else:
            c = soil[2]
        px(img, x, 23, c)
    px(img, 9, 23, soil[5])
    px(img, 14, 23, soil[5])
    px(img, 16, 23, soil[2])

    # Soil block front vertical face (y=24..27) + bottom outline (y=28)
    for y in range(24, 28):
        px(img, 6, y, soil[0])
        px(img, 25, y, soil[0])
        for x in range(7, 25):
            if y == 24 and x < 19:
                c = soil[2]
            elif y == 25 and x < 15:
                c = soil[2]
            elif y == 26 and x < 11:
                c = soil[2]
            elif x >= 23 and y >= 25:
                c = soil[0]
            else:
                c = soil[1]
            px(img, x, y, c)

    for cx, cy, col in [
        (8, 24, soil[3]), (9, 25, soil[3]), (13, 24, soil[3]), (18, 25, soil[2]),
        (20, 24, soil[2]), (11, 26, soil[0]), (12, 27, soil[0]), (16, 26, soil[0]),
        (17, 26, soil[0]), (21, 26, soil[0]), (22, 27, soil[0]), (7, 27, soil[0]),
    ]:
        px(img, cx, cy, col)
    hline(img, 7, 24, 28, soil[0])

    # 3. Broad orange wooden carrot standing point-down with notched shoulders
    carrot_spans = {
        8: (9, 22),
        9: (8, 23),   # Upper shoulder crown
        10: (9, 22),  # Carved V-notch indenting both shoulders
        11: (7, 24),  # Broad lower shoulder flange (18px wide)
        12: (7, 24),
        13: (8, 23),
        14: (9, 22),
        15: (10, 21),
        16: (10, 21),
        17: (11, 20),
        18: (12, 19),
        19: (13, 18),
        20: (14, 17),
        21: (14, 17),
        22: (15, 16),
    }

    for y, (xl, xr) in carrot_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 8 or y == 22:
                px(img, x, y, org[0])
                continue
            # Shoulder flare top-outline pixels where y=11 steps out wider than y=10
            if y == 11 and (x == 8 or x == 23):
                px(img, x, y, org[0])
                continue

            span = max(1, (xr - 1) - (xl + 1))
            t = (x - (xl + 1)) / span

            if y == 9:
                # Visible 3/4 top bevel plane of the upper carrot shoulders
                c = org[5] if t < 0.35 else (org[4] if t < 0.72 else org[3])
            elif y == 10:
                # Recessed carved shoulder notch ring
                if t < 0.2 or t > 0.8:
                    c = org[1]
                elif t < 0.55:
                    c = org[3]
                else:
                    c = org[2]
            elif y == 11:
                # Top-lit shelf of the broad lower shoulder
                c = org[5] if t < 0.35 else (org[4] if t < 0.7 else org[3])
            else:
                # Cylindrical front wooden cone shaded from top-left
                if t < 0.20 and y <= 16:
                    c = org[5] if y <= 13 else org[4]
                elif t < 0.50:
                    c = org[4] if y <= 17 else org[3]
                elif t < 0.78:
                    c = org[3] if y <= 15 else org[2]
                else:
                    c = org[1]
            px(img, x, y, c)

    # Carved wooden split seam down upper-center + horizontal carrot wood-notches
    for y in range(9, 16):
        px(img, 15, y, org[0] if y <= 10 else org[1])
        if y >= 10:
            px(img, 16, y, org[5] if y <= 12 else org[4])

    # Horizontal carved carrot-root wood grooves
    hline(img, 9, 12, 14, org[2])
    hline(img, 10, 12, 15, org[4])
    hline(img, 17, 20, 16, org[1])
    hline(img, 17, 19, 17, org[3])
    hline(img, 13, 15, 18, org[2])
    hline(img, 14, 15, 19, org[4])

    # Anchor shadow under the three leaf carvings on the carrot's top plane
    hline(img, 10, 21, 9, org[1])
    px(img, 9, 9, org[5])
    px(img, 22, 9, org[3])

    # 4. Three chunky green leaf carvings above the notched shoulders
    # Left chunky carved leaf (x=6..12, y=3..8)
    hline(img, 7, 10, 3, fol[0])
    px(img, 6, 4, fol[0])
    hline(img, 7, 9, 4, fol[6])
    px(img, 10, 4, fol[5])
    px(img, 11, 4, fol[0])

    px(img, 6, 5, fol[0])
    hline(img, 7, 8, 5, fol[5])
    px(img, 9, 5, fol[2])
    hline(img, 10, 11, 5, fol[4])
    px(img, 12, 5, fol[0])

    px(img, 6, 6, fol[0])
    hline(img, 7, 8, 6, fol[4])
    px(img, 9, 6, fol[5])
    px(img, 10, 6, fol[2])
    px(img, 11, 6, fol[3])
    px(img, 12, 6, fol[1])

    px(img, 7, 7, fol[0])
    hline(img, 8, 9, 7, fol[3])
    hline(img, 10, 11, 7, fol[2])
    px(img, 12, 7, fol[1])
    hline(img, 8, 12, 8, fol[0])

    # Right chunky carved leaf (x=19..25, y=3..8)
    hline(img, 21, 24, 3, fol[0])
    px(img, 20, 4, fol[0])
    hline(img, 21, 23, 4, fol[5])
    px(img, 24, 4, fol[4])
    px(img, 25, 4, fol[0])

    px(img, 19, 5, fol[0])
    hline(img, 20, 21, 5, fol[4])
    px(img, 22, 5, fol[2])
    hline(img, 23, 24, 5, fol[3])
    px(img, 25, 5, fol[0])

    px(img, 19, 6, fol[1])
    px(img, 20, 6, fol[4])
    px(img, 21, 6, fol[2])
    hline(img, 22, 23, 6, fol[3])
    px(img, 24, 6, fol[2])
    px(img, 25, 6, fol[0])

    px(img, 19, 7, fol[1])
    hline(img, 20, 21, 7, fol[2])
    hline(img, 22, 23, 7, fol[1])
    px(img, 24, 7, fol[0])
    hline(img, 19, 23, 8, fol[0])

    # Center upright chunky carved leaf (x=12..19, y=1..9)
    hline(img, 14, 17, 1, fol[0])
    px(img, 13, 2, fol[0])
    hline(img, 14, 15, 2, fol[6])
    hline(img, 16, 17, 2, fol[5])
    px(img, 18, 2, fol[0])

    px(img, 12, 3, fol[0])
    hline(img, 13, 14, 3, fol[6])
    hline(img, 15, 16, 3, fol[5])
    hline(img, 17, 18, 3, fol[4])
    px(img, 19, 3, fol[0])

    for y in (4, 5):
        px(img, 12, y, fol[0])
        hline(img, 13, 14, y, fol[5])
        px(img, 15, y, fol[2])
        px(img, 16, y, fol[5] if y == 4 else fol[4])
        hline(img, 17, 18, y, fol[3])
        px(img, 19, y, fol[0])

    px(img, 12, 6, fol[0])
    hline(img, 13, 14, 6, fol[4])
    px(img, 15, 6, fol[2])
    px(img, 16, 6, fol[4])
    hline(img, 17, 18, 6, fol[2])
    px(img, 19, 6, fol[0])

    px(img, 13, 7, fol[0])
    px(img, 14, 7, fol[4])
    px(img, 15, 7, fol[1])
    px(img, 16, 7, fol[3])
    px(img, 17, 7, fol[2])
    px(img, 18, 7, fol[0])

    px(img, 13, 8, fol[0])
    hline(img, 14, 15, 8, fol[3])
    hline(img, 16, 17, 8, fol[2])
    px(img, 18, 8, fol[0])
    hline(img, 14, 17, 9, fol[0])

    return img


def draw_strawberry_flower_press():
    """32x16: Five-lobed white wooden flower press resting flat, yellow center knob
    rising above two thick plates with green leaves protruding between them."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wht = P["white"]
    yel = P["yellow"]
    fol = P["foliage"]
    pav = P["pavement"]

    # Front contour y_front(x) of the 5-lobed upper plate top surface (x=4..27):
    # Side-left lobe (x=5..9), notch (x=10..11), front-center lobe (x=12..19),
    # notch (x=20..21), side-right lobe (x=22..26).
    y_front = {
        4: 6,
        5: 7, 6: 7, 7: 7, 8: 7, 9: 7,
        10: 6, 11: 6,
        12: 7, 13: 8, 14: 8, 15: 8, 16: 8, 17: 8, 18: 8, 19: 7,
        20: 6, 21: 6,
        22: 7, 23: 7, 24: 7, 25: 7, 26: 7,
        27: 6,
    }

    # 1. Contact shadow beneath the lower plate
    for x, yf in y_front.items():
        ys = yf + 7
        if ys < 16:
            px(img, x, ys, pav[0] if 6 <= x <= 25 else pav[1])
    px(img, 28, 13, pav[1])
    px(img, 27, 14, pav[1])
    px(img, 12, 15, pav[1])
    px(img, 19, 15, pav[1])

    # 2. Lower thick white wooden plate + sandwiched dark leaf seam + upper plate front edge
    for x, yf in y_front.items():
        # Upper plate 2px thick front face
        px(img, x, yf + 1, wht[3] if x <= 15 else wht[2])
        px(img, x, yf + 2, wht[1] if x <= 9 else wht[0])

        # Sandwiched pressed-foliage gap between the two plates
        px(img, x, yf + 3, fol[2] if x <= 15 else fol[1])

        # Lower thick white wooden plate (2px front face + bottom outline)
        px(img, x, yf + 4, wht[4] if x <= 10 else (wht[3] if x <= 17 else wht[2]))
        px(img, x, yf + 5, wht[2] if x <= 14 else wht[1])
        px(img, x, yf + 6, wht[0])

    # Side vertical outlines for both plates at x=3 and x=28
    for y in (5, 6, 7):
        px(img, 3, y, wht[0])
        px(img, 28, y, wht[0])
    for y in (10, 11, 12):
        px(img, 3, y, wht[0])
        px(img, 28, y, wht[0])

    # 3. Five-lobed white wooden top plate surface (Lobes 1..5)
    # Back-left lobe (Lobe 1: x=7..12, y=2..4) & back-right lobe (Lobe 2: x=19..24, y=2..4)
    hline(img, 8, 11, 2, wht[0])
    hline(img, 20, 23, 2, wht[0])

    px(img, 7, 3, wht[0])
    hline(img, 8, 11, 3, wht[6])
    px(img, 12, 3, wht[0])

    px(img, 19, 3, wht[0])
    hline(img, 20, 22, 3, wht[5])
    px(img, 23, 3, wht[4])
    px(img, 24, 3, wht[0])

    hline(img, 4, 6, 4, wht[0])
    hline(img, 7, 10, 4, wht[6])
    hline(img, 11, 18, 4, wht[5])
    hline(img, 19, 22, 4, wht[5])
    hline(img, 23, 24, 4, wht[4])
    hline(img, 25, 27, 4, wht[0])

    # Mid-left lobe (Lobe 3), center core, mid-right lobe (Lobe 4), front lobe (Lobe 5)
    for x, yf in y_front.items():
        for y in range(5, yf + 1):
            if x <= 8 and y <= 6:
                c = wht[6]
            elif x <= 18:
                c = wht[5]
            elif x <= 23 and y == 5:
                c = wht[5]
            else:
                c = wht[4]
            px(img, x, y, c)

    # Subtle carved petal-crease / wood-grain accents on top plate
    for cx, cy, col in [
        (13, 7, wht[6]), (14, 7, wht[6]), (15, 7, wht[6]),
        (11, 5, wht[3]), (12, 6, wht[4]), (20, 5, wht[3]), (19, 6, wht[3]),
        (7, 6, wht[5]), (8, 7, wht[4]), (24, 6, wht[3]),
    ]:
        px(img, cx, cy, col)

    # 4. Green leaves protruding from between the two thick plates
    # Far-left protruding leaf (x=0..5, y=7..10)
    hline(img, 1, 3, 7, fol[0])
    px(img, 0, 8, fol[0])
    hline(img, 1, 2, 8, fol[6])
    hline(img, 3, 4, 8, fol[5])
    px(img, 0, 9, fol[0])
    px(img, 1, 9, fol[5])
    hline(img, 2, 3, 9, fol[4])
    px(img, 4, 9, fol[3])
    hline(img, 1, 3, 10, fol[0])

    # Front-left notch protruding leaf (x=8..12, y=8..12)
    hline(img, 10, 11, 8, fol[3])
    px(img, 9, 9, fol[0])
    px(img, 10, 9, fol[6])
    px(img, 11, 9, fol[5])
    px(img, 12, 9, fol[0])
    px(img, 8, 10, fol[0])
    px(img, 9, 10, fol[6])
    px(img, 10, 10, fol[5])
    px(img, 11, 10, fol[4])
    px(img, 12, 10, fol[0])
    px(img, 8, 11, fol[0])
    hline(img, 9, 10, 11, fol[3])
    px(img, 11, 11, fol[0])
    px(img, 9, 12, fol[0])

    # Center seam pressed leaf edge peek
    px(img, 15, 11, fol[5])
    px(img, 16, 11, fol[4])
    px(img, 17, 11, fol[3])

    # Front-right notch protruding leaf (x=19..23, y=8..12)
    hline(img, 20, 21, 8, fol[2])
    px(img, 19, 9, fol[0])
    px(img, 20, 9, fol[5])
    px(img, 21, 9, fol[4])
    px(img, 22, 9, fol[0])
    px(img, 19, 10, fol[0])
    px(img, 20, 10, fol[4])
    px(img, 21, 10, fol[5])
    px(img, 22, 10, fol[3])
    px(img, 23, 10, fol[0])
    px(img, 20, 11, fol[0])
    hline(img, 21, 22, 11, fol[3])
    px(img, 23, 11, fol[0])
    px(img, 22, 12, fol[0])

    # Far-right protruding leaf (x=27..31, y=7..10)
    hline(img, 28, 30, 7, fol[0])
    hline(img, 27, 28, 8, fol[4])
    hline(img, 29, 30, 8, fol[5])
    px(img, 31, 8, fol[0])
    px(img, 27, 9, fol[2])
    hline(img, 28, 29, 9, fol[3])
    px(img, 30, 9, fol[2])
    px(img, 31, 9, fol[0])
    hline(img, 28, 30, 10, fol[0])

    # 5. Rising yellow wooden center knob (x=13..18, y=1..5)
    hline(img, 14, 17, 1, yel[0])
    px(img, 13, 2, yel[0])
    hline(img, 14, 15, 2, yel[5])
    hline(img, 16, 17, 2, yel[4])
    px(img, 18, 2, yel[0])

    px(img, 13, 3, yel[0])
    px(img, 14, 3, yel[4])
    hline(img, 15, 16, 3, yel[3])
    px(img, 17, 3, yel[2])
    px(img, 18, 3, yel[0])

    px(img, 14, 4, yel[0])
    px(img, 15, 4, yel[3])
    px(img, 16, 4, yel[1])
    px(img, 17, 4, yel[0])
    px(img, 18, 4, wht[2])

    hline(img, 15, 16, 5, yel[0])
    hline(img, 17, 18, 5, wht[2])

    return img


def draw_stacked_citrus_planter():
    """32x32: Two orange ceramic bowls shaped like torn citrus peels nesting unevenly,
    with dark soil visible through the scalloped upper rim and a cream band along the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    org = P["orange"]
    crm = P["cream"]
    soil = P["soil"]
    pav = P["pavement"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow under the lower ceramic bowl
    hline(img, 10, 23, 30, pav[1])
    hline(img, 7, 24, 29, pav[0])
    hline(img, 25, 26, 29, pav[1])
    hline(img, 9, 23, 29, ink[0])
    hline(img, 8, 24, 28, ink[0])
    px(img, 25, 28, pav[0])

    # 2. Back-left & back-right flared torn-peel wings of the lower bowl (behind upper bowl)
    # Left high wing (x=3..6, y=12..16)
    hline(img, 4, 5, 12, org[0])
    px(img, 3, 13, org[0])
    px(img, 4, 13, crm[6])
    px(img, 5, 13, crm[4])
    px(img, 6, 13, org[0])
    px(img, 3, 14, org[0])
    px(img, 4, 14, org[4])
    px(img, 5, 14, crm[2])
    px(img, 6, 14, org[0])

    # Right flared wing interior hollow (x=25..28, y=14..17)
    hline(img, 26, 27, 14, org[0])
    px(img, 25, 15, org[0])
    px(img, 26, 15, crm[4])
    px(img, 27, 15, crm[3])
    px(img, 28, 15, org[0])
    px(img, 25, 16, org[0])
    px(img, 26, 16, crm[1])
    px(img, 27, 16, org[2])
    px(img, 28, 16, org[0])

    # 3. Upper bowl back scalloped torn-peel rim, inner pith lining & dark soil top plane
    # Tilted unevenly: higher on the back-right (y=2), dipping toward front-left
    y_back_top = {
        6: 6, 7: 5, 8: 4, 9: 4, 10: 5,
        11: 5, 12: 4, 13: 3, 14: 3, 15: 3, 16: 4,
        17: 4, 18: 3, 19: 2, 20: 2, 21: 2, 22: 3,
        23: 4, 24: 3, 25: 4, 26: 6,
    }

    for x, yt in y_back_top.items():
        px(img, x, yt, org[0])
        px(img, x, yt + 1, crm[4] if x < 16 else crm[5])
        px(img, x, yt + 2, crm[2] if x < 13 else (crm[3] if x < 19 else crm[4]))
        # Fill dark soil downward to y=12 (later trimmed cleanly by front scalloped wall)
        for y in range(yt + 3, 13):
            if x <= 8 or y == yt + 3 and x < 14:
                sc = soil[0]
            elif (x + y) % 5 == 0:
                sc = soil[2]
            else:
                sc = soil[1]
            px(img, x, y, sc)

    # Soil clod highlights catching top-left light inside the upper bowl
    for sx, sy, scol in [
        (13, 7, soil[3]), (14, 7, soil[2]), (16, 6, soil[3]), (19, 6, soil[3]),
        (20, 7, soil[2]), (18, 8, soil[3]), (15, 9, soil[2]), (11, 9, soil[2]),
        (12, 10, soil[1]), (18, 10, soil[1]), (22, 6, soil[2]),
    ]:
        px(img, sx, sy, scol)

    # 4. Upper bowl scalloped front rim & curved orange ceramic belly (nests into lower bowl)
    # Deep scallop dips at x=10..13 (y=11) and x=17..20 (y=11) expose the dark soil clearly!
    y_upper_rim = {
        6: 8,
        7: 8, 8: 8, 9: 9,
        10: 10, 11: 11, 12: 11, 13: 10,
        14: 9, 15: 9, 16: 9,
        17: 10, 18: 11, 19: 11, 20: 9,
        21: 8, 22: 8, 23: 7, 24: 7, 25: 7, 26: 7,
    }

    upper_x_bounds = {
        7: (6, 26), 8: (5, 26), 9: (5, 26), 10: (5, 26), 11: (5, 26),
        12: (5, 26), 13: (6, 26), 14: (6, 25), 15: (6, 25),
        16: (7, 25), 17: (7, 24), 18: (8, 24), 19: (9, 23),
    }

    # Crisp dark soil shadow line right above the front scalloped rim so soil & pith pop
    for x, yr in y_upper_rim.items():
        if 8 <= x <= 24 and yr >= 8:
            px(img, x, yr - 1, soil[0])

    for y in range(7, 20):
        xl, xr = upper_x_bounds[y]
        for x in range(xl, xr + 1):
            yr = y_upper_rim.get(x, 8)
            if y < yr:
                if x == xl or x == xr:
                    px(img, x, y, org[0])
                continue
            if x == xl or x == xr:
                px(img, x, y, crm[0] if y == yr else org[0])
                continue
            if y == yr:
                # Torn citrus-peel cream pith edge along the scalloped upper rim
                c = crm[6] if x <= 10 else (crm[5] if x <= 17 else (crm[4] if x <= 22 else crm[3]))
                px(img, x, y, c)
                continue

            span = max(1, (xr - 1) - (xl + 1))
            t = (x - (xl + 1)) / span
            if t < 0.22 and y <= 14:
                c = org[5] if (y <= 12 and t < 0.16) else org[4]
            elif t < 0.50:
                c = org[4] if y <= 14 else org[3]
            elif t < 0.76:
                c = org[3] if y <= 14 else org[2]
            else:
                c = org[2] if y <= 11 else org[1]
            px(img, x, y, c)

    # Ceramic citrus-peel pore dimples & specular gloss on upper bowl
    for cx, cy, col in [
        (8, 10, org[5]), (8, 11, org[5]), (9, 10, org[5]), (15, 10, org[5]),
        (12, 13, org[3]), (16, 13, org[2]), (21, 11, org[2]), (22, 13, org[1]),
    ]:
        px(img, cx, cy, col)

    # 5. Lower orange ceramic bowl (tilted opposite way: high left, dipped front-right)
    y_lower_rim = {
        3: 15, 4: 14, 5: 14, 6: 15, 7: 16,
        8: 17, 9: 17,
        10: 16, 11: 16, 12: 16,
        13: 17, 14: 18, 15: 18,
        16: 17, 17: 17, 18: 17,
        19: 18, 20: 18, 21: 18,
        22: 17, 23: 17, 24: 16, 25: 16, 26: 16, 27: 16, 28: 17,
    }

    lower_x_bounds = {
        14: (3, 6),
        15: (3, 7),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (4, 27),
        21: (5, 26),
        22: (5, 26),
        23: (6, 25),
        24: (6, 25),
        25: (7, 24),
        26: (8, 23),
        27: (9, 22),
        28: (11, 20),
    }

    # Curved 3px cream band row start y_band(x) wrapping across the front of the lower bowl
    def band_top_y(x):
        if x <= 7 or x >= 24:
            return 20
        if x <= 10 or x >= 21:
            return 21
        return 22

    # Dark nesting shadow crease on upper bowl just above the lower bowl's front rim
    for x in range(7, 25):
        px(img, x, y_lower_rim[x] - 1, org[0])

    for y in range(14, 29):
        xl, xr = lower_x_bounds[y]
        for x in range(xl, xr + 1):
            yr = y_lower_rim.get(x, 16)
            if y < yr:
                continue

            yb = band_top_y(x)
            in_band = (yb <= y <= yb + 2) and (y < 27)

            if y == 28:
                px(img, x, y, org[0])
                continue
            if x == xl or x == xr:
                if y == yr or in_band:
                    px(img, x, y, crm[0])
                else:
                    px(img, x, y, org[0])
                continue
            # Ensure bottom contour transitions cleanly without un-outlined corners
            next_xl, next_xr = lower_x_bounds[y + 1]
            if x < next_xl or x > next_xr:
                px(img, x, y, crm[0] if in_band else org[0])
                continue

            if y == yr:
                # Torn citrus-peel cream pith lip of lower bowl
                c = crm[6] if x <= 9 else (crm[5] if x <= 16 else (crm[4] if x <= 22 else crm[3]))
                px(img, x, y, c)
                continue

            span = max(1, (xr - 1) - (xl + 1))
            t = (x - (xl + 1)) / span

            if in_band:
                # Glazed cream band along the front
                if t < 0.24:
                    c = crm[6] if y < yb + 2 else crm[5]
                elif t < 0.52:
                    c = crm[5] if y == yb else crm[4]
                elif t < 0.78:
                    c = crm[4] if y == yb else crm[3]
                else:
                    c = crm[2] if y < yb + 2 else crm[1]
                px(img, x, y, c)
            else:
                # Glazed orange ceramic exterior of lower bowl
                if t < 0.22 and y <= 21:
                    c = org[5] if (t < 0.14 and y <= 19) else org[4]
                elif t < 0.50:
                    c = org[4] if y <= 21 else org[3]
                elif t < 0.76:
                    c = org[3] if y <= 20 else org[2]
                else:
                    c = org[1]
                if y == 27 and t >= 0.45:
                    c = org[1]
                px(img, x, y, c)

    # Glossy ceramic highlights & peel dimples on lower bowl
    for cx, cy, col in [
        (5, 16, org[5]), (5, 17, org[5]), (6, 17, org[5]), (11, 17, org[5]),
        (9, 19, org[3]), (15, 20, org[2]), (14, 25, org[2]), (19, 25, org[1]),
    ]:
        px(img, cx, cy, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(16)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-carrot-marker", (32, 32), draw_split_carrot_marker()),
        ("fa-strawberry-flower-press", (32, 16), draw_strawberry_flower_press()),
        ("fa-stacked-citrus-planter", (32, 32), draw_stacked_citrus_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()