import math
import os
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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def draw_fiddlehead_scroll_desk():
    """48x32: A broad ribbed leaf curls back over a pale writing desk,
    exposing the flat top between two spiral ends above a single wide front drawer."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cr = PAL["cream"]
    fo = PAL["foliage"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Opaque soft contact shadows under legs and desk
    hline(img, 5, 42, 29, ink[1])
    hline(img, 8, 39, 28, ink[1])
    rect(img, 5, 29, 11, 30, ink[0])
    rect(img, 36, 29, 42, 30, ink[0])
    hline(img, 4, 12, 29, ink[1])
    hline(img, 35, 43, 29, ink[1])
    px(img, 6, 30, ink[0])
    px(img, 10, 30, ink[0])
    px(img, 37, 30, ink[0])
    px(img, 41, 30, ink[0])
    rect(img, 10, 27, 14, 28, ink[0])
    rect(img, 33, 27, 37, 28, ink[0])

    # 2. Recessed rear legs (3/4 depth)
    rect(img, 11, 24, 13, 27, cr[0])
    vline(img, 12, 24, 26, cr[2])
    rect(img, 34, 24, 36, 27, cr[0])
    vline(img, 35, 24, 26, cr[1])

    # 3. Front carved pale-wood legs and arched knee-hole brackets
    # Front-left leg
    rect(img, 6, 23, 10, 29, cr[0])
    vline(img, 7, 23, 28, cr[5])
    vline(img, 8, 23, 28, cr[4])
    vline(img, 9, 23, 26, cr[3])
    px(img, 10, 27, (0, 0, 0, 0))
    px(img, 10, 28, (0, 0, 0, 0))
    px(img, 10, 29, ink[0])
    px(img, 9, 27, cr[0])
    px(img, 9, 28, cr[0])

    # Front-right leg
    rect(img, 37, 23, 41, 29, cr[0])
    vline(img, 38, 23, 26, cr[4])
    vline(img, 39, 23, 28, cr[3])
    vline(img, 40, 23, 28, cr[2])
    px(img, 37, 27, (0, 0, 0, 0))
    px(img, 37, 28, (0, 0, 0, 0))
    px(img, 37, 29, ink[0])
    px(img, 38, 27, cr[0])
    px(img, 38, 28, cr[0])

    # Decorative carved arch spandrels beneath the apron
    hline(img, 10, 15, 24, cr[0])
    hline(img, 10, 13, 25, cr[0])
    hline(img, 10, 13, 24, cr[3])
    hline(img, 32, 37, 24, cr[0])
    hline(img, 34, 37, 25, cr[0])
    hline(img, 34, 37, 24, cr[2])

    # 4. Pale writing desk front chassis & tabletop front edge
    # Front thickness of tabletop (y=16)
    hline(img, 5, 42, 16, cr[0])
    hline(img, 6, 26, 16, cr[4])
    hline(img, 27, 41, 16, cr[3])

    # Main apron body (y=17..23)
    draw.rectangle([6, 17, 41, 23], fill=cr[4], outline=cr[0])
    hline(img, 7, 40, 17, cr[2])  # overhang shadow line
    rect(img, 7, 18, 9, 22, cr[5])
    vline(img, 9, 18, 22, cr[4])
    rect(img, 38, 18, 40, 22, cr[3])
    vline(img, 40, 18, 22, cr[2])
    # Smooth leg-to-chassis join
    hline(img, 7, 9, 23, cr[3])
    hline(img, 38, 40, 23, cr[2])

    # Single wide front drawer (x=10..37, y=18..22)
    hline(img, 10, 37, 18, cr[1])
    vline(img, 10, 18, 22, cr[1])
    hline(img, 10, 37, 22, cr[0])
    vline(img, 37, 18, 22, cr[0])
    rect(img, 11, 19, 36, 21, cr[4])
    hline(img, 11, 29, 19, cr[6])
    hline(img, 30, 36, 19, cr[5])
    hline(img, 11, 27, 20, cr[5])
    hline(img, 26, 36, 21, cr[3])

    # Ornate golden leaf drawer pull centered on wide drawer
    px(img, 21, 20, yl[2])
    px(img, 22, 20, yl[5])
    px(img, 23, 20, yl[5])
    px(img, 24, 20, yl[4])
    px(img, 25, 20, yl[3])
    px(img, 26, 20, yl[1])
    px(img, 23, 21, yl[2])
    px(img, 24, 21, yl[1])
    px(img, 22, 21, cr[2])
    px(img, 25, 21, cr[2])

    # 5. Exposed flat pale writing desk top plane (between the two spiral ends, y=8..15)
    rect(img, 11, 8, 36, 15, cr[5])
    hline(img, 11, 36, 8, cr[3])  # subtle shadow under overhanging leaf crest
    rect(img, 12, 9, 26, 12, cr[6])  # top-left bright flat plane illumination
    rect(img, 31, 9, 35, 14, cr[4])  # slight right-side falloff
    # Crisp front corner bevel highlight along y=15
    hline(img, 11, 28, 15, cr[6])
    hline(img, 29, 36, 15, cr[5])
    # Fine pale wood grain & inlaid writing border detail on flat top
    hline(img, 15, 32, 10, cr[4])
    hline(img, 15, 32, 13, cr[4])
    vline(img, 15, 10, 13, cr[4])
    vline(img, 32, 10, 13, cr[3])
    hline(img, 18, 22, 11, cr[5])
    hline(img, 25, 29, 12, cr[4])
    # Cast shadow from left spiral onto flat desktop (light from top-left)
    vline(img, 13, 9, 14, cr[3])
    px(img, 14, 13, cr[4])
    px(img, 14, 14, cr[4])

    # 6. Broad ribbed leaf curling back across the rear of the writing desk (y=1..7)
    crest_bounds = {
        1: (15, 32),
        2: (10, 37),
        3: (7, 40),
        4: (5, 42),
        5: (3, 44),
        6: (3, 44),
        7: (4, 43),
    }
    for y, (x1, x2) in crest_bounds.items():
        for x in range(x1, x2 + 1):
            # Base leaf curvature shading (curling back at y=1..2, full lit swell at y=3..5, base tuck at y=7)
            if y == 1:
                col = fo[0]
            elif y == 2:
                col = fo[5] if x < 28 else fo[4]
            elif y in (3, 4):
                col = fo[5] if x < 26 else (fo[4] if x < 36 else fo[3])
            elif y == 5:
                col = fo[4] if x < 28 else fo[3]
            elif y == 6:
                col = fo[3] if x < 30 else fo[2]
            else:
                col = fo[0]
            px(img, x, y, col)

    # Scalloped dark foliage[0] outer outline along top crest
    for y in range(1, 7):
        x1, x2 = crest_bounds[y]
        px(img, x1, y, fo[0])
        px(img, x2, y, fo[0])
        if y > 1:
            prev_x1, prev_x2 = crest_bounds[y - 1]
            for ox in range(x1, prev_x1):
                px(img, ox, y, fo[0])
            for ox in range(prev_x2 + 1, x2 + 1):
                px(img, ox, y, fo[0])
    # Gentle scalloped notches along top leaf margin
    px(img, 19, 1, (0, 0, 0, 0))
    px(img, 19, 2, fo[0])
    px(img, 28, 1, (0, 0, 0, 0))
    px(img, 28, 2, fo[0])

    # Prominent fanning leaf ribs across the broad curled leaf
    # Central midrib
    for y in range(2, 7):
        px(img, 23, y, fo[6])
        px(img, 24, y, fo[5])
        px(img, 22, y, fo[3])
        px(img, 25, y, fo[2])
    # Lateral ribs fanning left and right
    left_ribs = [(19, 0), (15, -1), (11, -1), (7, -1)]
    for rx, slope in left_ribs:
        for y in range(2, 7):
            cx = rx + ((y - 3) * (-slope) // 2)
            x1, x2 = crest_bounds[y]
            if x1 + 1 <= cx <= x2 - 1:
                px(img, cx, y, fo[6] if y <= 4 else fo[5])
                if cx + 1 < x2:
                    px(img, cx + 1, y, fo[3] if y <= 4 else fo[2])

    right_ribs = [(28, 0), (32, 1), (36, 1), (40, 1)]
    for rx, slope in right_ribs:
        for y in range(2, 7):
            cx = rx + ((y - 3) * (-slope) // 2)
            x1, x2 = crest_bounds[y]
            if x1 + 1 <= cx <= x2 - 1:
                px(img, cx, y, fo[5] if y <= 4 else fo[4])
                if cx + 1 < x2:
                    px(img, cx + 1, y, fo[2])

    # Re-enforce top crest outline pixels so ribs never break outline
    for y in range(1, 6):
        x1, x2 = crest_bounds[y]
        px(img, x1, y, fo[0])
        px(img, x2, y, fo[0])
        if y > 1:
            prev_x1, prev_x2 = crest_bounds[y - 1]
            for ox in range(x1, prev_x1):
                px(img, ox, y, fo[0])
            for ox in range(prev_x2 + 1, x2 + 1):
                px(img, ox, y, fo[0])
    hline(img, 15, 32, 1, fo[0])
    px(img, 19, 1, (0, 0, 0, 0))
    px(img, 19, 2, fo[0])
    px(img, 28, 1, (0, 0, 0, 0))
    px(img, 28, 2, fo[0])

    # 7. Two spiral fiddlehead scroll ends curling forward over left and right ends of desk
    # Left spiral map (x=1..12, y=6..15): unbroken 1.5-turn spiral ribbon + 3/4 outer barrel ribs
    left_spiral = [
        "..00000000..",  # y=6
        ".0566665540.",  # y=7
        "056500005430",  # y=8
        "065056654040",  # y=9
        "054065105030",  # y=10
        "065056504030",  # y=11
        "043054404020",  # y=12
        "054300033120",  # y=13
        ".0443333200.",  # y=14
        "..0000000...",  # y=15
    ]
    for dy, row in enumerate(left_spiral):
        y = 6 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 1 + dx, y, fo[int(ch)])

    # Right spiral map (x=35..46, y=6..15): mirrored spiral coil shaded with top-left lighting
    right_spiral = [
        "..00000000..",  # y=6
        ".0556655430.",  # y=7
        "045500004320",  # y=8
        "050565504320",  # y=9
        "040501540320",  # y=10
        "040505430430",  # y=11
        "030404330320",  # y=12
        "031440003220",  # y=13
        ".0033332220.",  # y=14
        "...0000000..",  # y=15
    ]
    for dy, row in enumerate(right_spiral):
        y = 6 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 35 + dx, y, fo[int(ch)])

    # Connect upper leaf barrel smoothly into top of both spirals (y=5..6)
    px(img, 3, 6, fo[5])
    px(img, 4, 6, fo[5])
    px(img, 2, 6, fo[0])
    px(img, 43, 6, fo[4])
    px(img, 44, 6, fo[3])
    px(img, 45, 6, fo[0])

    return img


def draw_moonflower_wardrobe():
    """32x48: A pale green wardrobe narrows to a closed flower bud at the top,
    with two broad petal panels meeting above splayed root feet."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    mi = PAL["midori"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on floor (y=43..46)
    hline(img, 3, 28, 45, ink[1])
    hline(img, 5, 26, 44, ink[1])
    hline(img, 2, 9, 45, ink[0])
    hline(img, 22, 29, 45, ink[0])
    hline(img, 3, 8, 46, ink[1])
    hline(img, 23, 28, 46, ink[1])
    hline(img, 10, 21, 43, ink[0])
    hline(img, 11, 20, 44, ink[1])

    # 2. Splayed wooden root feet (y=38..45)
    # Rear root spurs peeking out higher up for 3/4 depth
    rect(img, 2, 40, 5, 42, wd[0])
    px(img, 3, 41, wd[3])
    px(img, 4, 41, wd[2])
    rect(img, 26, 40, 29, 42, wd[0])
    px(img, 27, 41, wd[2])
    px(img, 28, 41, wd[1])

    # Central root collar & inner root tendrils (y=38..43)
    rect(img, 6, 38, 25, 40, wd[0])
    hline(img, 7, 15, 39, wd[4])
    hline(img, 16, 24, 39, wd[3])
    # Inner root toes forming organic root arches
    rect(img, 11, 40, 14, 43, wd[0])
    px(img, 12, 40, wd[4])
    px(img, 13, 40, wd[3])
    px(img, 12, 41, wd[4])
    px(img, 13, 41, wd[2])
    px(img, 12, 42, wd[3])

    rect(img, 17, 40, 20, 43, wd[0])
    px(img, 18, 40, wd[3])
    px(img, 19, 40, wd[2])
    px(img, 18, 41, wd[3])
    px(img, 19, 41, wd[2])
    px(img, 19, 42, wd[2])

    # Front-left splayed root foot sweeping outward (x=2..10, y=38..45)
    fl_rows = {
        38: (6, 10),
        39: (5, 10),
        40: (4, 9),
        41: (3, 9),
        42: (3, 8),
        43: (2, 7),
        44: (2, 6),
        45: (2, 5),
    }
    for y, (x1, x2) in fl_rows.items():
        hline(img, x1, x2, y, wd[0])
        for x in range(x1 + 1, x2):
            if x <= x1 + 2:
                px(img, x, y, wd[6] if y <= 42 else wd[5])
            else:
                px(img, x, y, wd[4] if y <= 41 else wd[3])

    # Front-right splayed root foot sweeping outward (x=21..29, y=38..45)
    fr_rows = {
        38: (21, 25),
        39: (21, 26),
        40: (22, 27),
        41: (22, 28),
        42: (23, 28),
        43: (24, 29),
        44: (25, 29),
        45: (26, 29),
    }
    for y, (x1, x2) in fr_rows.items():
        hline(img, x1, x2, y, wd[0])
        for x in range(x1 + 1, x2):
            if x <= x1 + 2:
                px(img, x, y, wd[4] if y <= 42 else wd[3])
            else:
                px(img, x, y, wd[2] if y <= 42 else wd[1])

    # 3. Pale green wardrobe body & 3/4 top plane narrowing to closed flower bud (y=1..38)
    body_bounds = {
        1: (15, 16),
        2: (14, 17),
        3: (13, 18),
        4: (13, 18),
        5: (12, 19),
        6: (12, 19),
        7: (11, 20),
        8: (11, 20),
        9: (10, 21),
        10: (8, 23),
        11: (6, 25),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
    }
    for y in range(16, 30):
        body_bounds[y] = (4, 27)
    for y in range(30, 34):
        body_bounds[y] = (5, 26)
    for y in range(34, 38):
        body_bounds[y] = (6, 25)
    body_bounds[38] = (7, 24)

    # Fill base silhouette and dark midori[0] outline
    for y, (x1, x2) in body_bounds.items():
        hline(img, x1, x2, y, mi[0])
        if 2 <= y <= 37:
            for x in range(x1 + 1, x2):
                px(img, x, y, mi[4])

    # Re-enforce continuous outer outline where width steps horizontally
    for y in range(2, 39):
        x1, x2 = body_bounds[y]
        px1, px2 = body_bounds[y - 1]
        for ox in range(min(x1, px1), max(x1, px1) + 1):
            if x1 <= ox <= x2:
                px(img, ox, y, mi[0])
        for ox in range(min(x2, px2), max(x2, px2) + 1):
            if x1 <= ox <= x2:
                px(img, ox, y, mi[0])

    # 4. Closed moonflower bud at top (y=1..12) with spiraled folded petal pleats
    bud_rows = {
        2: [7, 5],
        3: [7, 7, 5, 4],
        4: [6, 7, 6, 3],
        5: [6, 7, 7, 4, 5, 3],
        6: [6, 7, 6, 3, 5, 4],
        7: [5, 7, 7, 6, 3, 5, 4, 3],
        8: [5, 6, 7, 7, 5, 3, 5, 3],
        9: [4, 6, 7, 6, 5, 4, 3, 4, 3, 2],
    }
    for y, shades in bud_rows.items():
        x1, _ = body_bounds[y]
        for i, s in enumerate(shades):
            px(img, x1 + 1 + i, y, mi[s])

    # 5. 3/4 Top plane: sepal shoulder dome cradling the base of the closed bud (y=10..16)
    for y in range(10, 16):
        x1, x2 = body_bounds[y]
        for x in range(x1 + 1, x2):
            if x < 12:
                col = mi[7] if y in (11, 12, 13) and x < 10 else mi[6]
            elif x < 18:
                col = mi[5] if y >= 13 else mi[6]
            elif x < 23:
                col = mi[4]
            else:
                col = mi[3]
            px(img, x, y, col)

    # Elliptical calyx collar around the closed bud base (shows bud rising from center of 3/4 top plane)
    px(img, 11, 10, mi[3])
    px(img, 20, 10, mi[2])
    px(img, 11, 11, mi[3])
    px(img, 12, 12, mi[3])
    hline(img, 13, 18, 12, mi[2])
    px(img, 19, 12, mi[2])
    px(img, 20, 11, mi[2])
    # Pointed green calyx sepal tips hugging the lower bud
    px(img, 12, 9, mi[4])
    px(img, 15, 9, mi[3])
    px(img, 15, 10, mi[4])
    px(img, 16, 10, mi[4])
    px(img, 19, 9, mi[2])
    # Bright bud base highlights above the collar
    hline(img, 13, 14, 11, mi[7])
    hline(img, 17, 18, 11, mi[5])

    # Curved front overhang rim of the 3/4 top calyx canopy (y=14..16) + cast shadow onto doors
    overhang_y = {
        5: 14, 6: 15, 7: 15, 8: 16, 9: 16, 10: 16, 11: 16, 12: 16, 13: 15, 14: 15, 15: 15,
        16: 15, 17: 15, 18: 15, 19: 16, 20: 16, 21: 16, 22: 16, 23: 16, 24: 15, 25: 15, 26: 14,
    }
    for x, oy in overhang_y.items():
        # Highlight along front edge of top plane
        px(img, x, oy - 1, mi[7] if x <= 14 else (mi[6] if x <= 20 else mi[5]))
        # Overhang lip contour
        px(img, x, oy, mi[3] if x <= 15 else mi[2])
        # 1px shadow cast below top canopy onto front face
        px(img, x, oy + 1, mi[2] if x <= 15 else mi[1])

    # 6. Wardrobe front face & two broad petal panels meeting down center (y=17..37)
    # Outer cabinet side moldings
    for y in range(16, 37):
        x1, x2 = body_bounds[y]
        px(img, x1 + 1, y, mi[5] if y < 32 else mi[4])
        px(img, x2 - 1, y, mi[2])
        if x2 - x1 >= 21:
            px(img, x2 - 2, y, mi[3])

    # Left broad petal panel (x=6..15, y=17..37) and Right broad petal panel (x=16..25, y=17..37)
    for y in range(17, 37):
        x1, x2 = body_bounds[y]
        lp_left = max(6, x1 + 2)
        rp_right = min(24, x2 - 2)

        # Curved lower petal taper (y=33..36)
        if y == 34:
            lp_left += 1
            rp_right -= 1
        elif y == 35:
            lp_left += 2
            rp_right -= 2
        elif y == 36:
            lp_left += 3
            rp_right -= 3

        # Left petal outer contour groove
        px(img, lp_left - 1, y, mi[2])
        # Fill left broad petal panel
        for x in range(lp_left, 15):
            if y <= 17:
                col = mi[2]
            elif x <= lp_left + 1 and y < 33:
                col = mi[7]
            elif x == 10 and 19 <= y <= 32:
                col = mi[7]  # curved botanical petal mid-vein highlight
            elif y < 31:
                col = mi[6]
            else:
                col = mi[5]
            px(img, x, y, col)

        # Center meeting seam between the two broad petal panels
        px(img, 15, y, mi[1])
        px(img, 16, y, mi[6] if 18 <= y <= 34 else mi[4])

        # Fill right broad petal panel
        for x in range(17, rp_right + 1):
            if y <= 17:
                col = mi[1]
            elif x == 20 and 19 <= y <= 32:
                col = mi[6]  # subtle curved petal mid-vein on right panel
            elif x <= 19 and y < 31:
                col = mi[5]
            elif x < rp_right:
                col = mi[4]
            else:
                col = mi[3]
            px(img, x, y, col)
        # Right petal outer contour groove
        px(img, rp_right + 1, y, mi[1])

    # Scalloped bottom meeting curves of the two broad petal panels (y=36..37)
    hline(img, 9, 14, 37, mi[1])
    px(img, 15, 36, mi[0])
    px(img, 16, 36, mi[0])
    hline(img, 17, 22, 37, mi[1])
    hline(img, 7, 24, 38, mi[0])

    # Twin golden bud clasps meeting near center of petal panels (y=26..28)
    px(img, 13, 26, yl[5])
    px(img, 14, 26, yl[3])
    px(img, 13, 27, yl[4])
    px(img, 14, 27, yl[0])
    px(img, 14, 28, mi[2])

    px(img, 17, 26, yl[5])
    px(img, 18, 26, yl[3])
    px(img, 17, 27, yl[3])
    px(img, 18, 27, yl[0])
    px(img, 18, 28, mi[1])

    return img


def draw_single_leaf_tray(img, ex, ey, tip_side):
    """Draws one shallow carved wooden leaf tray cupping a 9x6 cream envelope
    with a crisp 45-degree triangular flap facing the viewer."""
    wd = PAL["wood"]
    cr = PAL["cream"]

    # 1. Back and lateral concave wooden leaf blade around the envelope (dy=2..5)
    if tip_side == "right":
        # Left rounded leaf base (dx=-2..0) & right pointed leaf tip (dx=8..11)
        px(img, ex - 1, ey + 2, wd[0])
        px(img, ex + 9, ey + 2, wd[0])

        px(img, ex - 2, ey + 3, wd[0])
        px(img, ex - 1, ey + 3, wd[5])
        px(img, ex + 9, ey + 3, wd[5])
        px(img, ex + 10, ey + 3, wd[0])

        px(img, ex - 2, ey + 4, wd[0])
        px(img, ex - 1, ey + 4, wd[6])
        px(img, ex + 9, ey + 4, wd[4])
        px(img, ex + 10, ey + 4, wd[5])  # carved midrib running into leaf tip
        px(img, ex + 11, ey + 4, wd[0])  # sharp pointed leaf apex

        px(img, ex - 2, ey + 5, wd[0])
        px(img, ex - 1, ey + 5, wd[5])
        px(img, ex + 9, ey + 5, wd[3])
        px(img, ex + 10, ey + 5, wd[0])
    else:
        # Left pointed leaf tip (dx=-3..0) & right rounded stem end (dx=8..10)
        px(img, ex - 1, ey + 2, wd[0])
        px(img, ex + 9, ey + 2, wd[0])

        px(img, ex - 2, ey + 3, wd[0])
        px(img, ex - 1, ey + 3, wd[6])
        px(img, ex + 9, ey + 3, wd[4])
        px(img, ex + 10, ey + 3, wd[0])

        px(img, ex - 3, ey + 4, wd[0])  # sharp pointed leaf apex on left
        px(img, ex - 2, ey + 4, wd[6])  # bright top-left lit leaf midrib
        px(img, ex - 1, ey + 4, wd[5])
        px(img, ex + 9, ey + 4, wd[4])
        px(img, ex + 10, ey + 4, wd[0])

        px(img, ex - 2, ey + 5, wd[0])
        px(img, ex - 1, ey + 5, wd[5])
        px(img, ex + 9, ey + 5, wd[3])
        px(img, ex + 10, ey + 5, wd[0])

    # 2. Cream envelope (9x6 at ex..ex+8, ey..ey+5) with triangular flap facing viewer
    hline(img, ex, ex + 8, ey, cr[0])

    # Row dy=1
    px(img, ex, ey + 1, cr[0])
    px(img, ex + 1, ey + 1, cr[1])
    hline(img, ex + 2, ex + 5, ey + 1, cr[6])
    px(img, ex + 6, ey + 1, cr[5])
    px(img, ex + 7, ey + 1, cr[1])
    px(img, ex + 8, ey + 1, cr[0])

    # Row dy=2
    px(img, ex, ey + 2, cr[0])
    px(img, ex + 1, ey + 2, cr[5])
    px(img, ex + 2, ey + 2, cr[1])
    px(img, ex + 3, ey + 2, cr[6])
    px(img, ex + 4, ey + 2, cr[6])
    px(img, ex + 5, ey + 2, cr[5])
    px(img, ex + 6, ey + 2, cr[1])
    px(img, ex + 7, ey + 2, cr[4])
    px(img, ex + 8, ey + 2, cr[0])

    # Row dy=3
    px(img, ex, ey + 3, cr[0])
    px(img, ex + 1, ey + 3, cr[5])
    px(img, ex + 2, ey + 3, cr[4])
    px(img, ex + 3, ey + 3, cr[1])
    px(img, ex + 4, ey + 3, cr[5])
    px(img, ex + 5, ey + 3, cr[1])
    px(img, ex + 6, ey + 3, cr[4])
    px(img, ex + 7, ey + 3, cr[3])
    px(img, ex + 8, ey + 3, cr[0])

    # Row dy=4 (triangular flap tip vertex at dx=4)
    px(img, ex, ey + 4, cr[0])
    px(img, ex + 1, ey + 4, cr[5])
    px(img, ex + 2, ey + 4, cr[4])
    px(img, ex + 3, ey + 4, cr[4])
    px(img, ex + 4, ey + 4, cr[1])
    px(img, ex + 5, ey + 4, cr[4])
    px(img, ex + 6, ey + 4, cr[3])
    px(img, ex + 7, ey + 4, cr[3])
    px(img, ex + 8, ey + 4, cr[0])

    # Row dy=5 (lower cream paper nestled inside curved wooden leaf sides)
    px(img, ex, ey + 5, wd[2])
    hline(img, ex + 1, ex + 4, ey + 5, cr[4])
    hline(img, ex + 5, ex + 7, ey + 5, cr[3])
    px(img, ex + 8, ey + 5, wd[2])

    # 3. Shallow wooden leaf concave inner crease & curved front lip cupping envelope (dy=6..8)
    px(img, ex - 1, ey + 6, wd[0])
    px(img, ex, ey + 6, wd[6])
    hline(img, ex + 1, ex + 3, ey + 6, wd[2])
    hline(img, ex + 4, ex + 7, ey + 6, wd[1])
    px(img, ex + 8, ey + 6, wd[5])
    px(img, ex + 9, ey + 6, wd[0])

    px(img, ex, ey + 7, wd[0])
    hline(img, ex + 1, ex + 3, ey + 7, wd[6])
    px(img, ex + 4, ey + 7, wd[5])
    hline(img, ex + 5, ex + 7, ey + 7, wd[4])
    px(img, ex + 8, ey + 7, wd[0])

    hline(img, ex + 1, ex + 7, ey + 8, wd[0])


def draw_leaf_letter_trays():
    """32x32: Three shallow wooden leaves branch from a single upright stem,
    each cupping a cream envelope with its triangular flap facing the viewer."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the carved wooden base (y=28..30)
    hline(img, 9, 22, 30, ink[1])
    hline(img, 8, 23, 29, ink[1])
    hline(img, 10, 21, 29, ink[0])
    hline(img, 11, 20, 30, ink[0])

    # 2. Carved 3/4 round wooden base (x=9..22, y=25..29)
    hline(img, 11, 20, 25, wd[0])
    hline(img, 10, 21, 26, wd[0])
    hline(img, 11, 15, 26, wd[6])
    hline(img, 16, 20, 26, wd[5])

    px(img, 9, 27, wd[0])
    hline(img, 10, 15, 27, wd[5])
    hline(img, 16, 21, 27, wd[4])
    px(img, 22, 27, wd[0])

    px(img, 9, 28, wd[0])
    hline(img, 10, 15, 28, wd[3])
    hline(img, 16, 21, 28, wd[2])
    px(img, 22, 28, wd[0])

    hline(img, 10, 21, 29, wd[0])

    # 3. Single central upright wooden stem (x=14..17, y=9..26)
    for y in range(9, 27):
        px(img, 14, y, wd[0])
        px(img, 15, y, wd[5])
        px(img, 16, y, wd[3])
        px(img, 17, y, wd[0])
    # Stem root shadow on top plane of wooden base
    px(img, 14, 26, wd[2])
    px(img, 17, 26, wd[2])
    px(img, 18, 26, wd[3])
    px(img, 15, 27, wd[4])
    px(img, 16, 27, wd[3])

    # 4. Three shallow wooden leaves + cream envelopes branching from the upright stem
    # Top leaf tray (ex=11..19, ey=1..6; leaf y=3..9, pointed leaf tip right at x=22)
    draw_single_leaf_tray(img, 11, 1, "right")
    # Smoothly connect top leaf base into the upright stem at y=9..10
    px(img, 15, 9, wd[4])
    px(img, 16, 9, wd[2])
    px(img, 15, 10, wd[4])
    px(img, 16, 10, wd[2])

    # Middle-left leaf tray (ex=4..12, ey=11..16; leaf y=13..19, pointed leaf tip left at x=1)
    draw_single_leaf_tray(img, 4, 11, "left")
    # Organic wooden branch connecting upright stem (x=14..15) left into middle-left leaf (x=13)
    px(img, 13, 15, wd[0])
    px(img, 14, 15, wd[0])
    px(img, 13, 16, wd[5])
    px(img, 14, 16, wd[5])
    px(img, 13, 17, wd[3])
    px(img, 14, 17, wd[4])
    px(img, 13, 18, wd[0])
    px(img, 14, 18, wd[0])

    # Lower-right leaf tray (ex=19..27, ey=14..19; leaf y=16..22, pointed leaf tip right at x=30)
    draw_single_leaf_tray(img, 19, 14, "right")
    # Organic wooden branch connecting upright stem (x=16..17) right into lower-right leaf (x=18)
    px(img, 17, 18, wd[0])
    px(img, 18, 18, wd[0])
    px(img, 17, 19, wd[5])
    px(img, 18, 19, wd[5])
    px(img, 17, 20, wd[3])
    px(img, 18, 20, wd[4])
    px(img, 17, 21, wd[0])
    px(img, 18, 21, wd[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-fiddlehead-scroll-desk", (48, 32), draw_fiddlehead_scroll_desk()),
        ("fa-elven-moonflower-wardrobe", (32, 48), draw_moonflower_wardrobe()),
        ("fa-elven-leaf-letter-trays", (32, 32), draw_leaf_letter_trays()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()