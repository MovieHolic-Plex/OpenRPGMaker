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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(hx) for ramp in PALETTE.values() for hx in ramp}


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Disallowed RGB {(r, g, b)} at pixel index {idx}")


def draw_barrel_lid_snowseat():
    """
    32x32 3/4 top-down round wooden barrel-lid stool seen from the side at an angle:
    - Flat round planked oak seat (completely empty on top)
    - Three distinct splayed wooden legs with open space between them
    - Flat triangular wooden board backrest tilted slightly back-left
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W0 = col("wood", 0)
    W1 = col("wood", 1)
    W2 = col("wood", 2)
    W3 = col("wood", 3)
    W4 = col("wood", 4)
    W5 = col("wood", 5)
    W6 = col("wood", 6)

    C4 = col("cedar", 4)
    C5 = col("cedar", 5)
    C6 = col("cedar", 6)

    ST2 = col("steel", 2)
    ST3 = col("steel", 3)
    ST4 = col("steel", 4)

    SH_DARK = col("asphalt", 0)
    SH_MID = col("asphalt", 1)
    SH_SOFT = col("pavement", 0)

    # 1. Ground contact shadows (leaving y=21..26 transparent between legs)
    draw.rectangle([6, 27, 28, 27], fill=SH_SOFT)
    draw.rectangle([8, 28, 27, 28], fill=SH_SOFT)

    # Back-left foot contact shadow
    for x in range(6, 11):
        put(img, x, 27, SH_MID)
    for x in range(7, 10):
        put(img, x, 27, SH_DARK)
        put(img, x, 28, SH_MID)

    # Right foot contact shadow
    for x in range(24, 29):
        put(img, x, 27, SH_MID)
    for x in range(25, 28):
        put(img, x, 27, SH_DARK)
        put(img, x, 28, SH_MID)

    # Foreground center-left foot contact shadow
    for x in range(14, 20):
        put(img, x, 29, SH_MID)
    for x in range(15, 19):
        put(img, x, 29, SH_DARK)
        put(img, x, 30, SH_SOFT)

    # 2. Three splayed wooden stool legs
    # Leg 1: Back-left leg (splays down-left from x=8..11 to x=6..9)
    for y in range(19, 22):
        put(img, 8, y, W0)
        put(img, 9, y, W3 if y <= 20 else W4)
        put(img, 10, y, W1 if y <= 20 else W2)
        put(img, 11, y, W0)
    for y in range(22, 25):
        put(img, 7, y, W0)
        put(img, 8, y, W5)
        put(img, 9, y, W3)
        put(img, 10, y, W0)
    for y in range(25, 27):
        put(img, 6, y, W0)
        put(img, 7, y, W4)
        put(img, 8, y, W2)
        put(img, 9, y, W0)
    put(img, 7, 27, W0)
    put(img, 8, 27, W0)

    # Leg 3: Right leg (splays down-right from x=23..26 to x=25..28)
    for y in range(19, 22):
        put(img, 23, y, W0)
        put(img, 24, y, W3)
        put(img, 25, y, W1)
        put(img, 26, y, W0)
    for y in range(22, 25):
        put(img, 24, y, W0)
        put(img, 25, y, W4)
        put(img, 26, y, W2)
        put(img, 27, y, W0)
    for y in range(25, 27):
        put(img, 25, y, W0)
        put(img, 26, y, W3)
        put(img, 27, y, W2)
        put(img, 28, y, W0)
    put(img, 26, 27, W0)
    put(img, 27, 27, W0)

    # Leg 2: Foreground center-left leg (x=15..18, y=21..29)
    for y in range(21, 29):
        put(img, 15, y, W0)
        if y <= 22:
            put(img, 16, y, W3)
            put(img, 17, y, W2)
        elif y <= 25:
            put(img, 16, y, W6)
            put(img, 17, y, W4)
        else:
            put(img, 16, y, W5)
            put(img, 17, y, W3)
        put(img, 18, y, W0)
    put(img, 16, 29, W0)
    put(img, 17, 29, W0)

    # 3. Round planked barrel-lid seat (empty horizontal ellipse in 3/4 view)
    top_spans = {
        11: (14, 21),
        12: (11, 24),
        13: (9, 26),
        14: (8, 27),
        15: (8, 27),
        16: (8, 27),
        17: (9, 26),
        18: (11, 24),
        19: (14, 21),
    }

    y_top_col = {}
    y_bot_col = {}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x not in y_top_col or y < y_top_col[x]:
                y_top_col[x] = y
            if x not in y_bot_col or y > y_bot_col[x]:
                y_bot_col[x] = y

    # 3a. Vertical front thickness rim of the barrel-lid seat (3px thick)
    for x in range(8, 28):
        yb = y_bot_col[x]
        rim_h = 2 if x in (8, 27) else 3
        for dy in range(1, rim_h + 1):
            y = yb + dy
            if x in (8, 27) or dy == rim_h:
                put(img, x, y, W0)
            elif dy == 1:
                if x <= 13:
                    put(img, x, y, W5)
                elif x <= 20:
                    put(img, x, y, W4)
                else:
                    put(img, x, y, W3)
            else:
                if x <= 15:
                    put(img, x, y, W2)
                else:
                    put(img, x, y, W1)

    # Subtle steel barrel-hoop rivets along the lower seat rim
    for rx, rcol in ((11, ST4), (16, ST4), (21, ST3), (25, ST3)):
        put(img, rx, y_bot_col[rx] + 2, rcol)

    # 3b. Flat planked oak top plane of the round barrel-lid seat
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == y_top_col[x] or x in (8, 27):
                put(img, x, y, W0)
            elif y == y_bot_col[x]:
                # Front chamfer bevel separating top plane from front vertical rim
                if x <= 16:
                    put(img, x, y, C5)
                elif x <= 22:
                    put(img, x, y, W6)
                else:
                    put(img, x, y, W4)
            else:
                g = (x - 8) + (y - 11)
                if g <= 8:
                    shade = C4
                elif g <= 15:
                    shade = W6
                elif g <= 20:
                    shade = W5
                else:
                    shade = W4

                if y == y_top_col[x] + 1 and 10 <= x <= 21:
                    shade = C5

                s = x + 2 * y
                if s in (43, 49, 55):
                    shade = W3 if x <= 17 else W2
                elif s in (44, 50, 56):
                    shade = C5 if x <= 18 else W6

                put(img, x, y, shade)

    # Subtle oak plank grain accents (flat texture only; nothing standing on seat)
    for gx, gy, gcol in ((13, 14, W5), (18, 14, W5), (20, 16, W4), (15, 17, W5)):
        put(img, gx, gy, gcol)

    # 1px contact shadow cast by backrest onto back-left rim of seat
    for x in range(9, 16):
        for y in range(11, 17):
            if x + 2 * y == 39 and y_top_col.get(x, 99) < y < y_bot_col.get(x, -1):
                put(img, x, y, W3)

    # 4. Flat triangular wooden board backrest on back-left rim of seat
    # Top apex cap at y=2
    for x in (4, 5, 6, 7):
        if x >= 5:
            put(img, x, 2, W0)

    for y in range(3, 16):
        if y <= 6:
            x_left = 6
        elif y <= 11:
            x_left = 7
        else:
            x_left = 8

        if y <= 11:
            x_right = y + 5
        else:
            x_right = 38 - 2 * y

        # 2px left board edge thickness
        put(img, x_left - 2, y, W0)
        if y == 15:
            put(img, x_left - 1, y, W0)
            put(img, x_left, y, W0)
            continue
        else:
            put(img, x_left - 1, y, C5 if y <= 9 else C4)
            put(img, x_left, y, C6 if y <= 7 else C5)

        for x in range(x_left + 1, x_right + 1):
            if y <= 11 and x == x_right:
                put(img, x, y, W0)
            elif x + 2 * y >= 37:
                put(img, x, y, W1)
            else:
                if y <= 7:
                    bcol = W6
                elif y <= 11:
                    bcol = W5
                else:
                    bcol = W4

                s = x + 2 * y
                if s in (24, 31):
                    bcol = W3
                elif s in (25, 32):
                    bcol = C5
                put(img, x, y, bcol)

    # Small steel mounting brackets joining triangular backrest to barrel-lid seat
    put(img, 9, 14, ST2)
    put(img, 9, 15, ST4)
    put(img, 15, 11, ST2)
    put(img, 15, 12, ST4)

    return img


def draw_crookneck_gourd_vine():
    """
    32x16 3/4 top-down sprite:
    - Two smooth bright yellow crookneck squashes with plump rounded bellies and
      long thin curved necks lying horizontally on the ground (no scale dithering,
      no leaves on top of them)
    - Green vine joining their curved neck tips and trailing to two broad green
      leaves positioned cleanly to the right side
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    Y0 = col("yellow", 0)
    Y1 = col("yellow", 1)
    Y2 = col("yellow", 2)
    Y3 = col("yellow", 3)
    Y4 = col("yellow", 4)
    Y5 = col("yellow", 5)

    F0 = col("foliage", 0)
    F1 = col("foliage", 1)
    F2 = col("foliage", 2)
    F3 = col("foliage", 3)
    F4 = col("foliage", 4)
    F5 = col("foliage", 5)
    F6 = col("foliage", 6)

    SD0 = col("soil", 0)
    SD1 = col("soil", 1)

    # 1. Soft opaque contact shadows under bellies and leaves
    for sx in range(3, 7):
        put(img, sx, 8, SD0)
    put(img, 2, 7, SD1)
    put(img, 7, 7, SD0)

    for sx in range(8, 13):
        put(img, sx, 15, SD0)
    put(img, 7, 14, SD1)
    for sx in range(12, 15):
        put(img, sx, 14, SD0)
    for sx in range(14, 17):
        put(img, sx, 13, SD1)

    put(img, 28, 7, SD0)
    for sx in range(24, 29):
        put(img, sx, 15, SD0)
    put(img, 28, 14, SD1)
    put(img, 29, 14, SD1)

    # 2. Trailing green vine connecting both squash neck tips to the two side leaves
    vine_pixels = [
        # Stem cap & vine start from Squash 1 hook tip (x=14..15)
        (14, 3, F0), (14, 4, F4), (14, 5, F0),
        (15, 3, F0), (15, 4, F5), (15, 5, F1), (15, 6, F0),
        (16, 3, F0), (16, 4, F5), (16, 5, F2), (16, 6, F0),
        (17, 4, F0), (17, 5, F5), (17, 6, F0),
        (18, 4, F0), (18, 5, F4), (18, 6, F0),
        (19, 4, F0), (19, 5, F5), (19, 6, F2),
        # Junction at x=20..21 feeding Squash 2 tip (19,8), Leaf 1 (21,4), Leaf 2 (21,10)
        (20, 4, F0), (20, 5, F5), (20, 6, F4), (20, 7, F4), (20, 8, F3), (20, 9, F0), (20, 10, F0),
        (21, 6, F0), (21, 7, F0), (21, 8, F4), (21, 9, F5),
    ]
    for vx, vy, vc in vine_pixels:
        put(img, vx, vy, vc)

    # 3. Two broad green leaves to the right side (x=21..30)
    # Broad Leaf 1 (upper-right, y=1..7)
    leaf1_rows = {
        1: [(24, F0), (25, F0), (26, F0), (27, F0), (28, F0)],
        2: [(22, F0), (23, F0), (24, F5), (25, F6), (26, F6), (27, F5), (28, F4), (29, F0)],
        3: [(21, F0), (22, F5), (23, F6), (24, F5), (25, F5), (26, F6), (27, F5), (28, F4), (29, F3), (30, F0)],
        4: [(21, F5), (22, F5), (23, F6), (24, F6), (25, F5), (26, F4), (27, F5), (28, F3), (29, F2), (30, F0)],
        5: [(21, F0), (22, F3), (23, F4), (24, F4), (25, F3), (26, F3), (27, F2), (28, F1), (29, F0)],
        6: [(22, F0), (23, F0), (24, F2), (25, F2), (26, F1), (27, F1), (28, F0)],
        7: [(24, F0), (25, F0), (26, F0), (27, F0)],
    }
    for ly, cols in leaf1_rows.items():
        for lx, lc in cols:
            put(img, lx, ly, lc)

    # Broad Leaf 2 (lower-right, y=8..14)
    leaf2_rows = {
        8: [(23, F0), (24, F0), (25, F0), (26, F0), (27, F0)],
        9: [(22, F0), (23, F5), (24, F6), (25, F6), (26, F5), (27, F4), (28, F0)],
        10: [(21, F5), (22, F5), (23, F6), (24, F5), (25, F5), (26, F4), (27, F4), (28, F3), (29, F0)],
        11: [(21, F0), (22, F4), (23, F4), (24, F6), (25, F5), (26, F5), (27, F3), (28, F2), (29, F2), (30, F0)],
        12: [(22, F0), (23, F3), (24, F3), (25, F2), (26, F4), (27, F2), (28, F1), (29, F0)],
        13: [(23, F0), (24, F2), (25, F1), (26, F1), (27, F1), (28, F0)],
        14: [(24, F0), (25, F0), (26, F0), (27, F0)],
    }
    for ly, cols in leaf2_rows.items():
        for lx, lc in cols:
            put(img, lx, ly, lc)

    # 4. Squash 1 (upper-left, x=1..13, y=1..7): smooth bulbous belly + long thin arched crookneck
    squash1_cols = {
        1: [(3, Y0), (4, Y0), (5, Y0)],
        2: [(2, Y0), (3, Y4), (4, Y2), (5, Y3), (6, Y0)],
        3: [(1, Y0), (2, Y4), (3, Y5), (4, Y4), (5, Y3), (6, Y2), (7, Y0)],
        4: [(1, Y0), (2, Y5), (3, Y5), (4, Y4), (5, Y3), (6, Y1), (7, Y0)],
        5: [(1, Y0), (2, Y5), (3, Y4), (4, Y4), (5, Y3), (6, Y1), (7, Y0)],
        6: [(1, Y0), (2, Y4), (3, Y4), (4, Y3), (5, Y2), (6, Y1), (7, Y0)],
        7: [(2, Y0), (3, Y4), (4, Y4), (5, Y2), (6, Y0)],
        8: [(2, Y0), (3, Y4), (4, Y3), (5, Y2), (6, Y0)],
        9: [(2, Y0), (3, Y5), (4, Y3), (5, Y0)],
        10: [(1, Y0), (2, Y5), (3, Y4), (4, Y0)],
        11: [(1, Y0), (2, Y5), (3, Y3), (4, Y0)],
        12: [(1, Y0), (2, Y4), (3, Y3), (4, Y0)],
        13: [(2, Y0), (3, Y4), (4, Y2), (5, Y0)],
    }
    for sx, rows in squash1_cols.items():
        for sy, sc in rows:
            put(img, sx, sy, sc)

    # 5. Squash 2 (lower-center, x=6..19, y=6..14): smooth bulbous belly + long thin arched crookneck
    squash2_cols = {
        6: [(10, Y0), (11, Y0), (12, Y0)],
        7: [(9, Y0), (10, Y4), (11, Y2), (12, Y3), (13, Y0)],
        8: [(8, Y0), (9, Y4), (10, Y5), (11, Y4), (12, Y3), (13, Y2), (14, Y0)],
        9: [(8, Y0), (9, Y5), (10, Y5), (11, Y4), (12, Y3), (13, Y1), (14, Y0)],
        10: [(8, Y0), (9, Y5), (10, Y4), (11, Y4), (12, Y3), (13, Y1), (14, Y0)],
        11: [(8, Y0), (9, Y4), (10, Y4), (11, Y3), (12, Y2), (13, Y1), (14, Y0)],
        12: [(9, Y0), (10, Y4), (11, Y4), (12, Y2), (13, Y0)],
        13: [(9, Y0), (10, Y4), (11, Y3), (12, Y2), (13, Y0)],
        14: [(9, Y0), (10, Y5), (11, Y3), (12, Y0)],
        15: [(8, Y0), (9, Y5), (10, Y4), (11, Y0)],
        16: [(7, Y0), (8, Y5), (9, Y3), (10, Y0)],
        17: [(6, Y0), (7, Y5), (8, Y3), (9, Y0)],
        18: [(6, Y0), (7, Y4), (8, Y2), (9, Y0)],
        19: [(7, Y0), (8, Y3), (9, Y0)],
    }
    for sx, rows in squash2_cols.items():
        for sy, sc in rows:
            put(img, sx, sy, sc)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-barrel-lid-snowseat", (32, 32), draw_barrel_lid_snowseat()),
        ("fa-camp-crookneck-gourd-vine", (32, 16), draw_crookneck_gourd_vine()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()