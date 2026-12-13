import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw


RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, color)


def draw_potion_bottle_stove():
    """32x48 px: Freestanding black iron stove shaped like a potion bottle,
    copper rim on top, square orange firebox low in front."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    aka = PAL["aka"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow + warm firelight spill on floor
    fill_ellipse(img, 15.5, 43.8, 12.8, 2.7, pavement[0])
    fill_ellipse(img, 15.5, 43.5, 10.6, 2.0, ink[0])
    for y in range(43, 46):
        for x in range(11, 21):
            if img.getpixel((x, y))[3] == 255:
                put(img, x, y, brick[0])
    fill_rect(img, 13, 43, 18, 44, orange[0])

    # 2. Rear cast-iron feet peeking in 3/4 depth
    fill_rect(img, 3, 39, 5, 42, kuro[0])
    vline(img, 4, 40, 41, kuro[2])
    fill_rect(img, 26, 39, 28, 42, kuro[0])
    vline(img, 27, 40, 41, kuro[1])

    # 3. Main potion-bottle iron body (3/4 domed shoulders + cylindrical front belly)
    row_bounds = {
        15: (10, 21),
        16: (8, 23),
        17: (7, 24),
        18: (6, 25),
        19: (5, 26),
        39: (5, 26),
        40: (6, 25),
        41: (8, 23),
        42: (11, 20),
    }
    for y in range(20, 39):
        row_bounds[y] = (4, 27)

    body_mask = set()
    for y, (x0, x1) in row_bounds.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))

    for (x, y) in sorted(body_mask):
        is_edge = any(
            (nx, ny) not in body_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, kuro[0])
            continue

        # Elliptical break between 3/4 top-facing bottle shoulder dome and vertical wall
        t = max(0.0, 1.0 - ((x - 15.5) / 11.5) ** 2)
        yb = int(round(20.5 + 4.8 * math.sqrt(t)))

        if y < yb:
            d = math.hypot(x - 9.8, (y - 18.8) * 1.35)
            if d < 2.2:
                col = kuro[6]
            elif d < 4.6:
                col = kuro[5]
            elif x <= 17:
                col = kuro[4]
            elif x <= 21:
                col = kuro[3]
            elif x <= 24:
                col = kuro[2]
            else:
                col = kuro[1]
            # Subtle cast shadow of neck toward right-rear shoulder
            if x >= 19 and y <= 20:
                col = kuro[1] if x >= 22 else kuro[2]
            put(img, x, y, col)
        elif y == yb:
            # Raised cast-iron shoulder seam molding
            if x <= 12:
                put(img, x, y, kuro[5])
            elif x <= 18:
                put(img, x, y, kuro[4])
            elif x <= 23:
                put(img, x, y, kuro[2])
            else:
                put(img, x, y, kuro[1])
        elif y == yb + 1:
            put(img, x, y, kuro[2] if x <= 14 else kuro[1])
        else:
            # Cylindrical vertical bottle belly
            if x == 5:
                col = kuro[2]
            elif x in (6, 7):
                col = kuro[3]
            elif x in (8, 9):
                col = kuro[5]
            elif x in (10, 11):
                col = kuro[4]
            elif 12 <= x <= 16:
                col = kuro[3]
            elif 17 <= x <= 21:
                col = kuro[2]
            elif x == 25:
                col = kuro[2]
            else:
                col = kuro[1]

            if y == 39:
                col = kuro[4] if x <= 12 else (kuro[3] if x <= 18 else kuro[2])
            elif y >= 40:
                col = kuro[2] if x <= 13 else kuro[1]
            put(img, x, y, col)

    # Specular glints and iron rivets on shoulder dome
    for gx, gy in ((8, 19), (9, 18), (10, 18)):
        put(img, gx, gy, kuro[7])
    for rx_pos, ry_pos, rcol in ((7, 22, kuro[6]), (12, 24, kuro[6]), (19, 24, kuro[4]), (24, 22, kuro[3])):
        put(img, rx_pos, ry_pos, rcol)

    # 4. Front cabriole cast-iron legs
    # Front-left leg
    fill_rect(img, 5, 39, 8, 43, kuro[0])
    fill_rect(img, 4, 44, 8, 45, kuro[0])
    vline(img, 6, 39, 43, kuro[5])
    vline(img, 7, 39, 44, kuro[3])
    put(img, 5, 44, kuro[4])
    put(img, 6, 44, kuro[4])

    # Front-right leg
    fill_rect(img, 23, 39, 26, 43, kuro[0])
    fill_rect(img, 23, 44, 27, 45, kuro[0])
    vline(img, 24, 39, 43, kuro[3])
    vline(img, 25, 39, 44, kuro[1])
    put(img, 26, 44, kuro[2])
    put(img, 24, 44, kuro[2])

    # 5. Narrow bottle neck (black iron) seated into center of 3/4 shoulder dome
    # Neck base collar seam
    hline(img, 12, 19, 17, kuro[1])
    put(img, 11, 16, kuro[0])
    put(img, 20, 16, kuro[0])
    for x in range(12, 20):
        put(img, x, 16, kuro[5] if x <= 15 else (kuro[3] if x <= 17 else kuro[2]))

    for y in range(8, 16):
        put(img, 11, y, kuro[0])
        put(img, 12, y, kuro[3])
        put(img, 13, y, kuro[6] if 10 <= y <= 13 else kuro[5])
        put(img, 14, y, kuro[4])
        put(img, 15, y, kuro[3])
        put(img, 16, y, kuro[3])
        put(img, 17, y, kuro[2])
        put(img, 18, y, kuro[2])
        put(img, 19, y, kuro[1])
        put(img, 20, y, kuro[0])

    # Subtle forged iron ring mid-neck + shadow directly beneath copper rim
    for x, col in ((12, kuro[4]), (13, kuro[6]), (14, kuro[5]), (15, kuro[4]), (16, kuro[3]), (17, kuro[2]), (18, kuro[2]), (19, kuro[1])):
        put(img, x, 12, col)
    hline(img, 12, 19, 9, kuro[1])
    hline(img, 16, 19, 10, kuro[1])

    # 6. Rolled copper rim on top of neck (3/4 elliptical collar + flue opening)
    copper_mask = set()
    top_mask = set()
    for y in range(2, 10):
        for x in range(9, 23):
            in_skirt = ((x - 15.5) / 6.5) ** 2 + ((y - 6.1) / 2.8) ** 2 <= 1.0 and y >= 4
            in_top = ((x - 15.5) / 6.5) ** 2 + ((y - 4.6) / 2.6) ** 2 <= 1.0
            if in_skirt or in_top:
                copper_mask.add((x, y))
            if in_top:
                top_mask.add((x, y))

    for (x, y) in sorted(copper_mask):
        is_edge = any(
            (nx, ny) not in copper_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, aka[0])
            continue

        if (x, y) in top_mask:
            # 3/4 top plane of rolled copper lip
            if x <= 14 and y <= 5:
                col = aka[6]
            elif x <= 17:
                col = aka[5]
            elif x <= 19:
                col = aka[4]
            else:
                col = aka[3]
            # Front roll ridge highlight
            if y == 6 and 11 <= x <= 16:
                col = aka[6]
            put(img, x, y, col)
        else:
            # Front cylindrical skirt of rolled copper collar
            if x == 10:
                col = aka[3]
            elif x in (11, 12):
                col = aka[6]
            elif x in (13, 14):
                col = aka[5]
            elif x in (15, 16, 17):
                col = aka[4]
            elif x in (18, 19):
                col = aka[3]
            else:
                col = aka[2] if x == 20 else aka[1]
            if y == 8:
                col = aka[2] if x >= 16 else aka[3]
            put(img, x, y, col)

    # Specular copper glints
    for gx, gy in ((11, 3), (12, 3), (11, 4), (12, 6)):
        if (gx, gy) in copper_mask:
            put(img, gx, gy, aka[7])

    # Inner dark flue opening inside copper rim
    hline(img, 13, 18, 3, aka[1])
    put(img, 12, 4, aka[1])
    hline(img, 13, 17, 4, kuro[0])
    put(img, 18, 4, aka[2])
    put(img, 19, 4, aka[3])
    put(img, 13, 5, kuro[0])
    put(img, 14, 5, ink[0])
    put(img, 15, 5, brick[1])
    put(img, 16, 5, orange[1])
    put(img, 17, 5, ink[0])
    put(img, 18, 5, kuro[0])

    # 7. Square orange firebox low in front
    fill_rect(img, 9, 27, 22, 39, kuro[0])
    # Top/side iron doorframe bevels
    for x in range(10, 22):
        put(img, x, 28, kuro[5] if x <= 15 else (kuro[4] if x <= 19 else kuro[3]))
    vline(img, 10, 28, 37, kuro[4])
    vline(img, 21, 28, 37, kuro[2])
    # Hinges on left & latch on right
    for hy in (30, 36):
        put(img, 8, hy, kuro[0])
        put(img, 9, hy, kuro[4])
    put(img, 22, 33, kuro[5])
    put(img, 23, 33, kuro[0])

    # Projecting hearth sill glowing warmly with firelight
    hline(img, 8, 23, 39, kuro[0])
    hline(img, 9, 12, 39, kuro[2])
    sill_cols = {
        9: kuro[4], 10: kuro[4], 11: aka[3], 12: orange[2], 13: orange[2],
        14: orange[3], 15: orange[3], 16: orange[3], 17: orange[3],
        18: orange[2], 19: orange[2], 20: aka[2], 21: kuro[2], 22: kuro[2],
    }
    for x, col in sill_cols.items():
        put(img, x, 38, col)

    # Square blazing orange fire opening (10x9 interior: x=11..20, y=29..37)
    fill_rect(img, 11, 29, 20, 37, orange[3])
    hline(img, 11, 20, 29, orange[2])
    put(img, 11, 29, orange[1])
    put(img, 12, 29, orange[1])
    put(img, 19, 29, orange[1])
    put(img, 20, 29, orange[1])
    vline(img, 11, 30, 36, orange[2])
    vline(img, 20, 30, 36, orange[2])

    # Bright orange & yellow flame tongues
    fill_rect(img, 12, 32, 19, 36, orange[4])
    for fx, fy in ((13, 31), (15, 30), (15, 31), (16, 31), (18, 31)):
        put(img, fx, fy, orange[4])
    for fx, fy in (
        (13, 33), (13, 34), (13, 35),
        (14, 34), (14, 35), (14, 36),
        (15, 32), (15, 33), (15, 36),
        (16, 32), (16, 33), (16, 36),
        (17, 34), (17, 35), (17, 36),
        (18, 34), (18, 35),
    ):
        put(img, fx, fy, orange[5])
    for fx, fy in ((14, 35), (15, 34), (15, 36), (16, 34), (16, 36), (17, 35)):
        put(img, fx, fy, yellow[4])
    put(img, 15, 35, yellow[5])
    put(img, 16, 35, yellow[5])

    # Glowing coal bed + small cast-iron grate teeth at bottom edge
    for x in range(11, 21):
        put(img, x, 37, red[3] if x in (11, 12, 20) else orange[3])
    for gx in (13, 16, 19):
        put(img, gx, 37, kuro[0])

    return img


def draw_dyers_swatch_wheel():
    """32x32 px: Five broad paddles wrapped in dyed cloth fan from a brass hub
    on a squat oak stand, with their stepped tips clear above the front crossfoot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    red = PAL["red"]
    orange = PAL["orange"]
    green = PAL["green"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under crossfoot
    hline(img, 3, 28, 30, pavement[0])
    hline(img, 4, 9, 31, pavement[0])
    hline(img, 22, 27, 31, pavement[0])
    hline(img, 5, 8, 30, ink[0])
    hline(img, 23, 26, 30, ink[0])
    hline(img, 11, 20, 29, ink[0])
    hline(img, 12, 19, 30, pavement[0])

    # 2. Squat oak stand (tucked rear stabilizer + central upright post + 3/4 front crossfoot)
    # Rear cross-brace heel (strictly x=11..20 so y=23..24 stays clear air under outer paddle tips)
    fill_rect(img, 11, 23, 20, 25, wood[0])
    hline(img, 12, 19, 24, wood[2])

    # Central squat oak upright post
    fill_rect(img, 13, 15, 18, 26, wood[0])
    for y in range(16, 26):
        put(img, 14, y, wood[2] if y <= 17 else cedar[4])
        put(img, 15, y, wood[2] if y <= 17 else wood[5])
        put(img, 16, y, wood[1] if y <= 17 else wood[4])
        put(img, 17, y, wood[1] if y <= 17 else wood[2])

    # Front crossfoot (y=25..30, x=3..28) with clear 3/4 lit top plane (y=26..27) and front face (y=28..29)
    hline(img, 4, 27, 25, wood[0])
    hline(img, 14, 17, 25, wood[2])  # mortise join into crossfoot top

    # 3/4 Top plane of front crossfoot
    for y in (26, 27):
        put(img, 3, y, wood[0])
        put(img, 28, y, wood[0])
    for x in range(4, 28):
        if x <= 12:
            put(img, x, 26, cedar[5])
            put(img, x, 27, cedar[4])
        elif x <= 18:
            put(img, x, 26, wood[4] if 14 <= x <= 17 else cedar[4])
            put(img, x, 27, wood[5])
        else:
            put(img, x, 26, wood[6])
            put(img, x, 27, wood[4])

    # Front vertical face & stepped end feet of front crossfoot
    put(img, 3, 28, wood[0])
    put(img, 28, 28, wood[0])
    for x in range(4, 28):
        col = wood[4] if x <= 11 else (wood[3] if x <= 19 else wood[2])
        put(img, x, 28, col)
    # Mortise dowel pegs
    put(img, 14, 28, cedar[5])
    put(img, 17, 28, cedar[4])

    # Left & right foot pads + arched underside bridge
    fill_rect(img, 3, 29, 9, 29, wood[3])
    put(img, 3, 29, wood[0])
    put(img, 9, 29, wood[0])
    hline(img, 4, 8, 30, wood[0])

    hline(img, 10, 21, 29, wood[0])

    fill_rect(img, 22, 29, 28, 29, wood[1])
    put(img, 22, 29, wood[0])
    put(img, 28, 29, wood[0])
    hline(img, 23, 27, 30, wood[0])

    # 3. Five broad paddles wrapped in dyed cloth with 2-tier stepped tips
    # --- Paddle 1: Top-Center (12 o'clock, Indigo Blue cloth, x=12..19, y=0..10) ---
    for y in (9, 10):
        put(img, 14, y, wood[0])
        put(img, 15, y, cedar[4])
        put(img, 16, y, wood[3])
        put(img, 17, y, wood[0])
    # Broad cloth wrap (x=12..19, y=3..8)
    vline(img, 12, 3, 8, blue[0])
    vline(img, 19, 3, 8, blue[0])
    put(img, 13, 8, blue[0])
    put(img, 18, 8, blue[0])
    hline(img, 14, 17, 8, blue[1])
    vline(img, 18, 3, 7, blue[1])  # 3D right thickness
    p1_rows = {
        3: [blue[5], blue[5], blue[4], blue[4], blue[3]],
        4: [blue[4], blue[4], blue[3], blue[3], blue[2]],
        5: [blue[2], blue[2], blue[2], blue[1], blue[1]],
        6: [blue[5], blue[4], blue[4], blue[3], blue[2]],
        7: [blue[3], blue[3], blue[2], blue[2], blue[1]],
    }
    for y, cols in p1_rows.items():
        for i, col in enumerate(cols):
            put(img, 13 + i, y, col)
    # Stepped tip (Step 1: x=13..18 at y=2; Step 2: x=14..17 at y=0..1)
    put(img, 13, 2, blue[0])
    put(img, 18, 2, blue[0])
    for i, col in enumerate([blue[5], blue[5], blue[4], blue[3]]):
        put(img, 14 + i, 2, col)
    hline(img, 14, 17, 0, wood[0])
    put(img, 14, 1, wood[0])
    put(img, 15, 1, cedar[5])
    put(img, 16, 1, cedar[4])
    put(img, 17, 1, wood[0])

    # --- Paddle 2: Upper-Left (~10 o'clock, Madder Red cloth, x=1..12, y=5..12) ---
    for x in (11, 12):
        put(img, x, 9, wood[0])
        put(img, x, 10, cedar[4])
        put(img, x, 11, wood[3])
        put(img, x, 12, wood[0])
    hline(img, 4, 10, 5, red[0])
    put(img, 11, 6, red[0])
    hline(img, 4, 10, 12, red[0])
    put(img, 11, 11, red[0])
    vline(img, 11, 7, 10, red[1])
    # 3/4 Lit top thickness plane of red cloth wrap
    for x in range(4, 11):
        put(img, x, 6, red[5] if x <= 7 else red[4])
    # Wrapped cloth folds on front face
    for x in range(4, 11):
        is_crease = x in (6, 9)
        for y in range(7, 12):
            if is_crease:
                col = red[2] if y <= 9 else red[1]
            elif y <= 8:
                col = red[4] if x <= 8 else red[3]
            elif y <= 10:
                col = red[3] if x <= 8 else red[2]
            else:
                col = red[1] if x >= 9 else red[2]
            put(img, x, y, col)
    # Stepped tip (Step 1: x=3, y=6..11; Step 2: x=1..2, y=7..10)
    put(img, 3, 6, red[0])
    put(img, 3, 7, red[5])
    put(img, 3, 8, red[4])
    put(img, 3, 9, red[3])
    put(img, 3, 10, red[2])
    put(img, 3, 11, red[0])
    hline(img, 1, 2, 7, wood[0])
    hline(img, 1, 2, 10, wood[0])
    vline(img, 1, 7, 10, wood[0])
    put(img, 2, 8, cedar[5])
    put(img, 2, 9, wood[4])

    # --- Paddle 3: Upper-Right (~2 o'clock, Saffron Orange cloth, x=19..30, y=5..12) ---
    for x in (19, 20):
        put(img, x, 9, wood[0])
        put(img, x, 10, wood[4])
        put(img, x, 11, wood[2])
        put(img, x, 12, wood[0])
    hline(img, 21, 27, 5, orange[0])
    put(img, 20, 6, orange[0])
    hline(img, 21, 27, 12, orange[0])
    put(img, 20, 11, orange[0])
    vline(img, 20, 7, 10, orange[2])
    # 3/4 Lit top thickness plane of orange cloth wrap
    for x in range(21, 28):
        put(img, x, 6, orange[5] if x <= 24 else orange[4])
    # Wrapped cloth folds on front face
    for x in range(21, 28):
        is_crease = x in (22, 25)
        for y in range(7, 12):
            if is_crease:
                col = orange[2] if y <= 9 else orange[1]
            elif y <= 8:
                col = orange[4] if x <= 24 else orange[3]
            elif y <= 10:
                col = orange[3] if x <= 24 else orange[2]
            else:
                col = orange[1]
            put(img, x, y, col)
    # Stepped tip (Step 1: x=28, y=6..11; Step 2: x=29..30, y=7..10)
    put(img, 28, 6, orange[0])
    put(img, 28, 7, orange[4])
    put(img, 28, 8, orange[3])
    put(img, 28, 9, orange[2])
    put(img, 28, 10, orange[1])
    put(img, 28, 11, orange[0])
    hline(img, 29, 30, 7, wood[0])
    hline(img, 29, 30, 10, wood[0])
    vline(img, 30, 7, 10, wood[0])
    put(img, 29, 8, cedar[4])
    put(img, 29, 9, wood[2])

    # --- Paddle 4: Lower-Left (~7:45 o'clock, Emerald Green cloth, x=2..12, y=14..22) ---
    # Lowest pixel is y=22, leaving y=23..24 completely clear above front crossfoot (y=25)
    p4_cols = {
        11: (14, 19),
        10: (14, 20),
        9: (14, 20),
        8: (15, 21),
        7: (15, 21),
        6: (15, 21),
        5: (16, 22),
    }
    for x, (y0, y1) in p4_cols.items():
        put(img, x, y0, green[0])
        put(img, x, y1, green[0])
        put(img, x, y0 + 1, green[5] if x <= 8 else green[4])  # 3/4 top thickness plane
        put(img, x, y1 - 1, green[1])
        for y in range(y0 + 2, y1 - 1):
            if (x + y) % 3 == 0:
                put(img, x, y, green[2])
            else:
                put(img, x, y, green[4] if y <= y0 + 2 else green[3])
    # Seal diagonal step transitions
    put(img, 11, 19, green[0])
    put(img, 8, 15, green[0])
    put(img, 5, 16, green[0])
    # Stepped tip (Step 1: x=4, y=17..21; Step 2: x=2..3, y=18..21)
    put(img, 4, 17, green[0])
    put(img, 4, 18, green[5])
    put(img, 4, 19, green[3])
    put(img, 4, 20, green[1])
    put(img, 4, 21, green[0])
    hline(img, 2, 3, 18, wood[0])
    hline(img, 2, 3, 21, wood[0])
    vline(img, 2, 18, 21, wood[0])
    put(img, 3, 19, cedar[5])
    put(img, 3, 20, wood[3])

    # --- Paddle 5: Lower-Right (~4:15 o'clock, Rose Pink cloth, x=19..29, y=14..22) ---
    # Lowest pixel is y=22, leaving y=23..24 completely clear above front crossfoot (y=25)
    p5_cols = {
        20: (14, 19),
        21: (14, 20),
        22: (14, 20),
        23: (15, 21),
        24: (15, 21),
        25: (15, 21),
        26: (16, 22),
    }
    for x, (y0, y1) in p5_cols.items():
        put(img, x, y0, pink[0])
        put(img, x, y1, pink[0])
        put(img, x, y0 + 1, pink[5] if x <= 23 else pink[4])  # 3/4 top thickness plane
        put(img, x, y1 - 1, pink[1])
        for y in range(y0 + 2, y1 - 1):
            if (31 - x + y) % 3 == 0:
                put(img, x, y, pink[2])
            else:
                put(img, x, y, pink[4] if y <= y0 + 2 else pink[3])
    put(img, 20, 19, pink[0])
    put(img, 23, 15, pink[0])
    put(img, 26, 16, pink[0])
    # Stepped tip (Step 1: x=27, y=17..21; Step 2: x=28..29, y=18..21)
    put(img, 27, 17, pink[0])
    put(img, 27, 18, pink[4])
    put(img, 27, 19, pink[3])
    put(img, 27, 20, pink[1])
    put(img, 27, 21, pink[0])
    hline(img, 28, 29, 18, wood[0])
    hline(img, 28, 29, 21, wood[0])
    vline(img, 29, 18, 21, wood[0])
    put(img, 28, 19, cedar[4])
    put(img, 28, 20, wood[2])

    # 4. Central 3/4 Cylindrical Brass Hub (x=12..19, y=9..16)
    hline(img, 14, 17, 9, yellow[0])
    put(img, 13, 10, yellow[0])
    put(img, 18, 10, yellow[0])
    # 3/4 Top plane of brass hub barrel
    for i, col in enumerate([yellow[5], yellow[5], yellow[4], yellow[3]]):
        put(img, 14 + i, 10, col)
    # Front circular brass face + central axle nut
    hub_rows = {
        11: (12, 19, [yellow[4], yellow[5], yellow[5], yellow[4], yellow[3], yellow[2]]),
        12: (12, 19, [yellow[4], yellow[4], yellow[2], yellow[1], yellow[3], yellow[2]]),
        13: (12, 19, [yellow[3], yellow[2], yellow[5], yellow[4], yellow[2], yellow[1]]),
        14: (12, 19, [yellow[3], yellow[2], yellow[3], yellow[1], yellow[2], yellow[1]]),
        15: (13, 18, [yellow[2], yellow[2], yellow[2], yellow[1]]),
    }
    for y, (x0, x1, inner_cols) in hub_rows.items():
        put(img, x0, y, yellow[0])
        put(img, x1, y, yellow[0])
        for i, col in enumerate(inner_cols):
            put(img, x0 + 1 + i, y, col)
    hline(img, 14, 17, 16, yellow[0])

    return img


def draw_alchemist_slate_bath():
    """32x32 px: A low oval slate bath holds one stoppered copper flask on its side,
    with blue water visible around its shoulder and a pouring notch in the near rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    kawara = PAL["kawara"]
    aka = PAL["aka"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    fill_ellipse(img, 15.5, 25.8, 14.3, 4.4, pavement[0])
    fill_ellipse(img, 15.5, 25.4, 12.9, 3.6, ink[0])

    # 2. Low oval slate bath body & top rim in 3/4 view
    bath_mask = set()
    top_mask = set()
    for y in range(32):
        for x in range(32):
            in_top = ((x - 15.5) / 14.5) ** 2 + ((y - 14.2) / 8.6) ** 2 <= 1.0
            in_bot = ((x - 15.5) / 13.8) ** 2 + ((y - 19.6) / 8.5) ** 2 <= 1.0
            in_mid = (
                14.2 <= y <= 19.6
                and abs(x - 15.5) <= 13.8 + 0.7 * (19.6 - y) / 5.4
            )
            if in_top:
                top_mask.add((x, y))
            if in_top or in_bot or in_mid:
                bath_mask.add((x, y))

    for (x, y) in sorted(bath_mask):
        is_edge = any(
            (nx, ny) not in bath_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, kawara[0])
            continue

        if (x, y) in top_mask:
            # Flat 3/4 oval slate top rim surface
            if x <= 14 and y <= 14:
                col = kawara[6]
            elif (x <= 14 and y > 14) or (14 < x <= 23 and y <= 12):
                col = kawara[5]
            elif x <= 24:
                col = kawara[4]
            else:
                col = kawara[3]
            put(img, x, y, col)
        else:
            # Front vertical carved slate wall
            if x <= 4:
                col = kawara[2]
            elif x <= 12:
                col = kawara[5] if y <= 23 else kawara[4]
            elif x <= 19:
                col = kawara[3]
            elif x <= 25:
                col = kawara[2]
            else:
                col = kawara[1]
            # Subtle bottom foot bevel
            if (x, y + 2) not in bath_mask:
                col = kawara[2] if x <= 14 else kawara[1]
            put(img, x, y, col)

    # Slate rim highlights & chiseled horizontal slate strata on front wall
    for gx, gy in ((6, 10), (7, 9), (8, 8)):
        if (gx, gy) in top_mask:
            put(img, gx, gy, kawara[7])
    hline(img, 7, 9, 25, kawara[5])
    hline(img, 8, 10, 26, kawara[2])
    hline(img, 12, 14, 26, kawara[2])
    hline(img, 22, 24, 25, kawara[1])

    # 3. Inner basin recess & vivid blue water pool
    in_mask = set()
    water_mask = set()
    for y in range(32):
        for x in range(32):
            if ((x - 15.5) / 12.1) ** 2 + ((y - 14.3) / 6.4) ** 2 <= 1.0:
                in_mask.add((x, y))
            if ((x - 15.5) / 12.1) ** 2 + ((y - 15.2) / 5.7) ** 2 <= 1.0:
                water_mask.add((x, y))

    for (x, y) in sorted(in_mask):
        is_in_edge = any(
            (nx, ny) not in in_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_in_edge and y <= 14:
            put(img, x, y, kawara[0])
            continue

        if (x, y) not in water_mask:
            # Exposed inner back slate wall above waterline
            if x <= 11:
                col = kawara[1]
            elif x <= 16:
                col = kawara[2]
            elif x <= 22:
                col = kawara[3]
            else:
                col = kawara[4]
            put(img, x, y, col)
        else:
            # Vivid blue water pool
            if is_in_edge and y >= 15:
                put(img, x, y, blue[2] if x >= 21 else blue[3])
                continue
            if y <= 10 or x <= 5:
                col = blue[1] if x <= 12 else blue[2]
            elif y <= 13:
                col = blue[3]
            elif y <= 17:
                col = blue[4]
            else:
                col = blue[4] if x >= 19 else blue[5]
            put(img, x, y, col)

    # Surface water ripples in open water behind & in front of the flask's shoulder
    for wx, wy in ((17, 10), (18, 10), (19, 10), (13, 18), (14, 18), (15, 19), (24, 16), (25, 16)):
        if (wx, wy) in water_mask:
            put(img, wx, wy, blue[5])
    put(img, 18, 10, glass[6])
    put(img, 14, 18, glass[6])

    # 4. Pouring notch cut through the near slate rim (x=16..20, y=20..25)
    # Water entering throat of pouring notch
    put(img, 17, 20, blue[4])
    put(img, 18, 20, blue[5])
    put(img, 19, 20, blue[4])

    put(img, 17, 21, blue[4])
    put(img, 18, 21, glass[6])
    put(img, 19, 21, blue[5])

    # Sunken wet slate spillway & recessed lower front lip
    put(img, 17, 22, glass[4])
    put(img, 18, 22, glass[5])
    put(img, 19, 22, kawara[5])

    put(img, 17, 23, kawara[5])
    put(img, 18, 23, kawara[6])
    put(img, 19, 23, kawara[5])

    # Crisp dark notch step shadow & damp streak under spout on front wall
    hline(img, 17, 19, 24, kawara[0])
    put(img, 17, 25, kawara[2])
    put(img, 18, 25, kawara[1])
    put(img, 19, 25, kawara[2])

    # Left (shadowed) & right (top-left lit) carved inner cheek walls of notch
    put(img, 16, 21, kawara[0])
    put(img, 16, 22, kawara[0])
    put(img, 16, 23, kawara[1])

    put(img, 20, 21, kawara[6])
    put(img, 20, 22, kawara[7])
    put(img, 20, 23, kawara[6])
    put(img, 21, 22, kawara[3])
    put(img, 21, 23, kawara[2])

    # 5. One stoppered copper flask resting on its side in the blue water
    # Bulb (x=6..14), tapered shoulder (x=14..17), narrow neck (x=18..20), flared lip (x=21..22)
    # Surrounded by blue water above/behind shoulder (y=9..11) and below/in front (y=16..20)
    flask_cols = {
        6: (10, 14),
        7: (9, 15),
        8: (8, 16),
        9: (8, 16),
        10: (8, 16),
        11: (8, 16),
        12: (8, 16),
        13: (9, 16),
        14: (9, 16),
        15: (10, 16),
        16: (11, 15),
        17: (11, 15),
        18: (12, 15),
        19: (12, 15),
        20: (12, 15),
        21: (11, 15),
        22: (11, 15),
    }

    # Underwater shadow & bright waterline meniscus hugging submerged belly & shoulder
    for x, (_, y1) in flask_cols.items():
        if x >= 7 and (x, y1 + 1) in water_mask:
            mcol = glass[6] if x % 2 == 0 else blue[5]
            put(img, x, y1 + 1, mcol)
        if x >= 8 and (x, y1 + 2) in water_mask:
            put(img, x, y1 + 2, blue[3])

    flask_mask = {
        (x, y)
        for x, (y0, y1) in flask_cols.items()
        for y in range(y0, y1 + 1)
    }

    for (x, y) in sorted(flask_mask):
        y0, y1 = flask_cols[x]
        is_edge = any(
            (nx, ny) not in flask_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            # Bottom submerged edge uses deep copper shadow aka[1], dry upper silhouette uses aka[0]
            if y == y1 and 7 <= x <= 21:
                put(img, x, y, aka[1])
            else:
                put(img, x, y, aka[0])
            continue

        if x <= 14:
            # 3D round copper bulb shading
            d = math.hypot(x - 9.6, y - 10.0)
            if d < 1.5:
                col = aka[7]
            elif d < 2.8:
                col = aka[6]
            elif d < 4.1:
                col = aka[5]
            elif y <= 13:
                col = aka[4]
            elif y == 14:
                col = aka[3]
            else:
                col = aka[2]
            put(img, x, y, col)
        elif x <= 20:
            # Tapered copper shoulder & narrow cylindrical neck
            dy = y - y0
            if dy == 1:
                col = aka[6] if x <= 16 else aka[5]
            elif dy == 2:
                col = aka[4] if x <= 17 else aka[3]
            else:
                col = aka[2]
            put(img, x, y, col)
        else:
            # Flared copper mouth ring (x=21..22)
            if y == 12:
                col = aka[6]
            elif y == 13:
                col = aka[5]
            else:
                col = aka[3]
            put(img, x, y, col)

    # Refine flared copper lip rim & throat where cork enters
    put(img, 21, 12, aka[7])
    put(img, 22, 12, aka[6])
    put(img, 21, 13, aka[5])
    put(img, 22, 13, aka[2])
    put(img, 21, 14, aka[3])
    put(img, 22, 14, aka[1])

    # Tapered cork stopper plugging the copper flask (x=23..25, y=12..15)
    hline(img, 23, 24, 12, wood[0])
    hline(img, 23, 24, 15, wood[0])
    put(img, 25, 13, wood[0])
    put(img, 25, 14, wood[0])
    put(img, 23, 13, cedar[6])
    put(img, 24, 13, cedar[5])
    put(img, 23, 14, cedar[4])
    put(img, 24, 14, cedar[2])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-potion-bottle-stove", (32, 48), draw_potion_bottle_stove()),
        ("fa-dyers-swatch-wheel", (32, 32), draw_dyers_swatch_wheel()),
        ("fa-alchemist-slate-bath", (32, 32), draw_alchemist_slate_bath()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()