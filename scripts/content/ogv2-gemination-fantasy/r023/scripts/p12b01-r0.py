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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_birch_bark_case():
    """
    32x48 px: Long rectangular birch-bark instrument case with a gentle waisted
    lute-case outline (broad squared-rounded bouts at both ends, zero neck or stopper),
    white birch bark with black horizontal lenticel stripes, leather corner caps,
    diagonal buckled leather carrying strap looping onto the ground, and gleaming
    brass clasps latching the 3D front/side seam.
    """
    random.seed(1042)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    white = PAL["white"]
    kinari = PAL["kinari"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Broad rectangular-ended, gently waisted lute-case top lid spans: y -> (xl, xr)
    # Top end is 15-21 px wide (flat-topped rectangular trunk corners, no neck/stopper).
    lid_spans = {
        2: (8, 21),
        3: (6, 23),
        4: (5, 24),
        5: (5, 24),
        6: (5, 24),
        7: (5, 24),
        8: (5, 24),
        9: (5, 24),
        10: (5, 24),
        11: (6, 23),
        12: (7, 22),
        13: (7, 22),
        14: (7, 22),
        15: (7, 22),
        16: (7, 22),
        17: (7, 22),
        18: (7, 22),
        19: (7, 22),
        20: (7, 22),
        21: (6, 23),
        22: (5, 24),
        23: (4, 25),
        24: (4, 25),
        25: (4, 25),
        26: (4, 25),
        27: (4, 25),
        28: (4, 25),
        29: (4, 25),
        30: (5, 24),
        31: (7, 22),
    }

    lid_set = set()
    for y, (xl, xr) in lid_spans.items():
        for x in range(xl, xr + 1):
            lid_set.add((x, y))

    # 3D vertical extrusion for strict 3/4 top-down box thickness (12 px front wall)
    wall_h = 12
    solid_set = set()
    for (x, y) in lid_set:
        for d in range(wall_h + 1):
            solid_set.add((x, y + d))

    # Ground contact shadow underneath bottom & right side (opaque dark ramp shades)
    for (x, y) in solid_set:
        if (x, y + 1) not in solid_set:
            put(img, x, y + 1, ink[0])
            put(img, x + 1, y + 1, ink[0])
            if 7 <= x <= 23:
                put(img, x + 1, y + 2, asphalt[0])
        if (x + 1, y) not in solid_set and y >= 24:
            put(img, x + 1, y + 1, asphalt[0])

    # Extra shadow under draped strap coil on the right ground
    for sx, sy in [
        (25, 43), (26, 43), (27, 43), (28, 43), (29, 43),
        (24, 44), (25, 44), (26, 44), (27, 44), (28, 44), (29, 44),
        (25, 45), (26, 45), (27, 45),
    ]:
        put(img, sx, sy, ink[0])

    # 1. Render vertical front and side walls (3/4 depth plane)
    for (x, y) in sorted(solid_set):
        if (x, y) in lid_set:
            continue
        d_min = min(d for d in range(1, wall_h + 1) if (x, y - d) in lid_set)
        is_left_edge = (x - 1, y) not in solid_set
        is_right_edge = (x + 1, y) not in solid_set
        is_bottom_edge = (x, y + 1) not in solid_set

        if is_bottom_edge or is_left_edge or is_right_edge:
            put(img, x, y, kuro[1])
            continue

        # Horizontal lid-to-base opening seam with leather trim & subtle plum velvet edge
        if d_min == 4:
            put(img, x, y, wood[0] if x >= 18 else wood[1])
        elif d_min == 5:
            put(img, x, y, pink[0] if (x % 3 != 0) else wood[1])
        else:
            # Shaded white birch bark on vertical wall (top-left lit -> right shaded)
            if x <= 9:
                col = white[3] if d_min <= 3 else white[2]
            elif x <= 17:
                col = white[2] if d_min <= 3 else white[1]
            else:
                col = white[1] if d_min <= 3 else white[0]
            put(img, x, y, col)

    # Dark leather lower-front corner guards on the vertical box face
    for y in range(34, 43):
        for x in range(4, 8):
            if (x, y) in solid_set and (x, y) not in lid_set:
                if (x - 1, y) not in solid_set or (x, y + 1) not in solid_set:
                    put(img, x, y, wood[0])
                elif y == 35:
                    put(img, x, y, wood[1])
                else:
                    put(img, x, y, wood[3] if x <= 5 else wood[2])
        for x in range(22, 26):
            if (x, y) in solid_set and (x, y) not in lid_set:
                if (x + 1, y) not in solid_set or (x, y + 1) not in solid_set:
                    put(img, x, y, wood[0])
                elif y == 35:
                    put(img, x, y, wood[0])
                else:
                    put(img, x, y, wood[1] if x >= 24 else wood[2])

    # Horizontal black birch-bark lenticel stripes on the vertical front wall
    front_stripes = [
        (33, 9, 12, kuro[1]),
        (33, 18, 21, kuro[0]),
        (37, 8, 12, kuro[1]),
        (38, 17, 21, kuro[0]),
        (40, 9, 14, kuro[0]),
        (41, 16, 20, kuro[1]),
        (17, 6, 7, kuro[1]),
    ]
    for sy, x0, x1, scol in front_stripes:
        for sx in range(x0, x1 + 1):
            if (sx, sy) in solid_set and (sx, sy) not in lid_set:
                put(img, sx, sy, scol)

    # 2. Render top lid plane (waisted birch-bark panel + leather edge binding)
    for (x, y) in sorted(lid_set):
        xl, xr = lid_spans[y]
        on_top_out = (x, y - 1) not in lid_set
        on_bot_out = (x, y + 1) not in lid_set
        on_left_out = (x == xl)
        on_right_out = (x == xr)

        # Outer perimeter binding outline
        if on_top_out or on_left_out:
            put(img, x, y, wood[1] if (x + y < 22) else wood[0])
            continue
        if on_right_out:
            put(img, x, y, wood[0])
            continue
        if on_bot_out:
            put(img, x, y, wood[1] if x < 16 else wood[0])
            continue

        # Inner 1px leather trim piping around lid border
        if x == xl + 1 or (x, y - 1) not in lid_set or (y == 3 and 8 <= x <= 21):
            put(img, x, y, wood[4] if x < 16 else wood[2])
            continue
        if x == xr - 1 or (x, y + 1) not in lid_set:
            put(img, x, y, wood[2] if x < 16 else wood[1])
            continue

        # Domed white birch bark shading (light from top-left)
        norm_x = (x - xl) / max(1, (xr - xl))
        norm_y = (y - 2) / 29.0
        light_val = norm_x * 0.68 + norm_y * 0.32
        if light_val < 0.26:
            col = white[6]
        elif light_val < 0.48:
            col = white[5]
        elif light_val < 0.68:
            col = white[4]
        elif light_val < 0.84:
            col = white[3]
        else:
            col = white[2]
        put(img, x, y, col)

    # Subtle inlaid lute-body contour groove inside the birch-bark lid
    for y in range(6, 28):
        if 6 <= y <= 11:
            lx, rx = 8, 21
        elif 12 <= y <= 20:
            lx, rx = 9, 20
        else:
            lx, rx = 7, 22
        if y in (6, 27):
            for ix in range(lx + 1, rx):
                put(img, ix, y, kinari[2] if y == 6 else white[3])
        else:
            put(img, lx, y, kinari[2])
            put(img, lx + 1, y, white[6] if y < 22 else white[5])
            put(img, rx, y, white[2])

    # 4 sturdy rectangular-trunk leather corner caps with brass rivets on the lid
    corner_patches = [
        # Top-left cap
        [(5, 4), (6, 4), (7, 4), (8, 4), (6, 3), (7, 3), (8, 3), (5, 5), (6, 5), (7, 5), (5, 6), (6, 6)],
        # Top-right cap
        [(21, 3), (22, 3), (23, 3), (21, 4), (22, 4), (23, 4), (24, 4), (22, 5), (23, 5), (24, 5), (23, 6), (24, 6)],
        # Front-left cap
        [(4, 27), (5, 27), (4, 28), (5, 28), (6, 28), (4, 29), (5, 29), (6, 29), (7, 29), (5, 30), (6, 30), (7, 30)],
        # Front-right cap
        [(24, 27), (25, 27), (23, 28), (24, 28), (25, 28), (22, 29), (23, 29), (24, 29), (25, 29), (22, 30), (23, 30), (24, 30)],
    ]
    for idx, patch in enumerate(corner_patches):
        for (cx, cy) in patch:
            if (cx, cy) in lid_set:
                xl, xr = lid_spans[cy]
                if cx in (xl, xr) or (cx, cy - 1) not in lid_set or (cx, cy + 1) not in lid_set:
                    put(img, cx, cy, wood[0])
                else:
                    put(img, cx, cy, wood[3] if idx in (0, 2) else wood[2])
    # Tiny brass corner rivets
    for rx, ry in [(7, 4), (22, 4), (6, 29), (23, 29)]:
        put(img, rx, ry, yellow[4])

    # Crisp horizontal black birch-bark lenticel stripes & papery tan bark curls on lid
    lid_stripes = [
        (5, 11, 16, kuro[1], cream[3]),
        (7, 8, 12, kuro[0], kinari[2]),
        (8, 16, 20, kuro[1], kinari[2]),
        (10, 10, 17, kuro[0], cream[2]),
        (11, 13, 16, kuro[2], None),
        (13, 9, 13, kuro[0], kinari[2]),
        (15, 14, 19, kuro[1], cream[2]),
        (17, 10, 14, kuro[0], None),
        (19, 15, 19, kuro[0], kinari[2]),
        (22, 8, 14, kuro[0], cream[2]),
        (23, 10, 12, kuro[1], None),
        (24, 16, 21, kuro[0], kinari[2]),
        (26, 7, 12, kuro[1], cream[3]),
        (27, 14, 20, kuro[0], kinari[2]),
        (29, 10, 16, kuro[1], None),
    ]
    for sy, x0, x1, scol, peel_col in lid_stripes:
        for sx in range(x0, x1 + 1):
            if (sx, sy) in lid_set:
                put(img, sx, sy, scol)
                if peel_col is not None and (sx, sy + 1) in lid_set and sx % 2 == 0:
                    put(img, sx, sy + 1, peel_col)

    # 3. Brass clasps: prominent front latch + left-waist side clasp
    # Side brass latch at waist overhang (x=5..7, y=14..17)
    for sy in range(14, 18):
        put(img, 5, sy, yellow[0])
        put(img, 6, sy, yellow[4] if sy <= 15 else yellow[2])
        put(img, 7, sy, yellow[0])

    # Main front brass clasp bridging lid & lower case body (x=12..17, y=32..38)
    for sy in range(32, 39):
        for sx in range(12, 18):
            if sy in (32, 38) or sx in (12, 17):
                put(img, sx, sy, yellow[0])
            elif sy == 33:
                put(img, sx, sy, yellow[5] if sx <= 14 else yellow[4])
            elif sy == 35:
                # Clasp hinge bar across seam
                put(img, sx, sy, yellow[1] if sx >= 15 else yellow[2])
            elif sy in (34, 36):
                put(img, sx, sy, yellow[4] if sx <= 14 else yellow[3])
            else:
                put(img, sx, sy, yellow[3] if sx <= 14 else yellow[2])
    # Center toggle keyhole pin on main brass clasp
    put(img, 14, 36, yellow[5])
    put(img, 15, 36, yellow[0])

    # 4. Diagonal brown leather shoulder strap with brass buckle & ground loop
    # Left brass D-ring anchor at (4..6, 12..14)
    put(img, 4, 13, yellow[0])
    put(img, 4, 14, yellow[0])
    put(img, 5, 12, yellow[3])
    put(img, 5, 13, yellow[5])
    put(img, 5, 14, yellow[2])

    # Diagonal strap across top lid from (6, 13) to (25, 24)
    for sx in range(6, 26):
        cy = 13 + int(round((sx - 6) * 11.0 / 19.0))
        put(img, sx, cy - 2, wood[0])
        put(img, sx, cy - 1, floorwood[4] if sx < 20 else floorwood[3])
        put(img, sx, cy, floorwood[3] if sx < 18 else floorwood[2])
        put(img, sx, cy + 1, wood[0])

    # Brass buckle on the diagonal strap around x=14..17, y=16..20
    buckle_coords = [
        (14, 16, yellow[5]), (15, 16, yellow[4]), (16, 16, yellow[3]), (17, 17, yellow[0]),
        (13, 17, yellow[0]), (14, 17, yellow[5]), (17, 18, yellow[3]),
        (13, 18, yellow[0]), (15, 18, yellow[5]), (17, 19, yellow[2]),
        (14, 19, yellow[3]), (15, 19, yellow[4]), (16, 19, yellow[2]),
        (14, 20, yellow[0]), (15, 20, yellow[0]), (16, 20, yellow[0]),
    ]
    for bx, by, bcol in buckle_coords:
        put(img, bx, by, bcol)

    # Right brass ring & draped leather strap dropping down right wall onto the ground
    put(img, 25, 24, yellow[4])
    put(img, 26, 24, yellow[2])
    put(img, 26, 25, yellow[0])

    strap_tail = [
        # Vertical drop down right edge
        (25, 25, wood[0]), (26, 25, floorwood[3]), (27, 25, wood[0]),
        (25, 26, wood[0]), (26, 26, floorwood[3]), (27, 26, floorwood[2]), (28, 26, wood[0]),
        (26, 27, wood[0]), (27, 27, floorwood[3]), (28, 27, wood[0]),
        (26, 28, wood[0]), (27, 28, floorwood[3]), (28, 28, floorwood[2]), (29, 28, wood[0]),
        (26, 29, wood[0]), (27, 29, floorwood[2]), (28, 29, floorwood[3]), (29, 29, wood[0]),
        (26, 30, wood[0]), (27, 30, floorwood[2]), (28, 30, floorwood[2]), (29, 30, wood[0]),
        (26, 31, wood[0]), (27, 31, floorwood[2]), (28, 31, floorwood[1]), (29, 31, wood[0]),
        (26, 32, wood[0]), (27, 32, floorwood[2]), (28, 32, floorwood[1]), (29, 32, wood[0]),
        (26, 33, wood[0]), (27, 33, floorwood[2]), (28, 33, floorwood[1]), (29, 33, wood[0]),
        (26, 34, wood[0]), (27, 34, floorwood[2]), (28, 34, floorwood[1]), (29, 34, wood[0]),
        (26, 35, wood[0]), (27, 35, floorwood[2]), (28, 35, wood[0]),
        (26, 36, wood[0]), (27, 36, floorwood[2]), (28, 36, wood[0]),
        (26, 37, wood[0]), (27, 37, floorwood[2]), (28, 37, wood[0]),
        (26, 38, wood[0]), (27, 38, floorwood[3]), (28, 38, wood[0]),
        # Resting loop on the ground at bottom-right
        (26, 39, wood[0]), (27, 39, floorwood[3]), (28, 39, floorwood[2]), (29, 39, wood[0]),
        (26, 40, wood[0]), (27, 40, floorwood[4]), (28, 40, floorwood[2]), (29, 40, wood[0]),
        (25, 41, wood[0]), (26, 41, floorwood[4]), (27, 41, floorwood[3]), (28, 41, floorwood[2]), (29, 41, wood[0]),
        (24, 42, wood[0]), (25, 42, floorwood[3]), (26, 42, floorwood[2]), (27, 42, wood[0]), (28, 42, wood[0]),
        (23, 42, yellow[3]), (23, 43, yellow[0]), (24, 43, wood[0]), (25, 43, wood[0]), (26, 43, wood[0]),
    ]
    for tx, ty, tcol in strap_tail:
        put(img, tx, ty, tcol)

    return img


def paint_chestnut(img, cx, cy, rx, ry, hilum_side, tip_pos):
    """
    Draws one plump, glossy warm-brown chestnut (never red) with a pale buff/tan
    basal hilum patch, pointed tip wisp, and crisp top-left specular gleam.
    """
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    nut_pixels = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slightly flattened base / plump chestnut dome warp
            if dy > 0:
                dy *= 1.12
            if dx * dx + dy * dy <= 1.0:
                nut_pixels.add((x, y))

    # Add pointed chestnut apex pulling toward tip_pos
    tx, ty = tip_pos
    nut_pixels.add((tx, ty))
    mx = int(round((cx + tx * 2) / 3.0))
    my = int(round((cy + ty * 2) / 3.0))
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            if abs(ox) + abs(oy) <= 1:
                nut_pixels.add((mx + ox, my + oy))

    for (x, y) in sorted(nut_pixels):
        is_edge = any(
            (x + nx, y + ny) not in nut_pixels
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if (x, y) == (tx, ty):
            put(img, x, y, cream[4])
            continue
        if is_edge:
            # Dark brown material outline (lighter dark brown on top-left, deepest on bottom-right)
            if x <= cx and y <= cy:
                put(img, x, y, wood[1])
            else:
                put(img, x, y, darkwood[0])
            continue

        # Check if pixel falls in the pale matte tan hilum (basal scar)
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        in_hilum = False
        if hilum_side == "bottom_left" and (dx * -0.65 + dy * 0.75) > 0.34:
            in_hilum = True
        elif hilum_side == "left" and (dx * -0.85 + dy * 0.45) > 0.36:
            in_hilum = True

        if in_hilum:
            if dy > 0.45 or dx > 0.0:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, cream[3] if (x + y) % 2 == 0 else cedar[5])
            continue

        # Rich mahogany / chestnut brown dome shading (top-left light)
        light = dx * 0.62 + dy * 0.68
        if light < -0.35:
            col = floorwood[4]
        elif light < 0.0:
            col = floorwood[3]
        elif light < 0.32:
            col = floorwood[2]
        elif light < 0.58:
            col = floorwood[1]
        else:
            col = wood[2]
        put(img, x, y, col)

    # Subtle meridian striation + bright glossy top-left specular arc
    hx = int(round(cx - rx * 0.35))
    hy = int(round(cy - ry * 0.38))
    put(img, hx, hy, cream[6])
    put(img, hx + 1, hy, cedar[6])
    put(img, hx, hy + 1, cedar[6])
    if rx >= 4.2:
        put(img, hx + 2, hy + 1, floorwood[4])


def draw_chestnut_husk():
    """
    32x32 px: Spiky green chestnut burr split open on the ground into four thick
    spiny lobes (cream inner lining), with three glossy warm-brown chestnuts
    spilling out unevenly toward the right / bottom-right side.
    """
    random.seed(2084)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    foliage = PAL["foliage"]
    moss = PAL["moss"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    darkwood = PAL["darkwood"]

    # 1. Ground contact shadow under split husk (left) and spilled chestnuts (right/bottom-right)
    draw.ellipse([4, 21, 21, 26], fill=foliage[0])
    draw.ellipse([20, 18, 29, 22], fill=ink[0])
    draw.ellipse([13, 25, 24, 29], fill=ink[0])

    # 2. Four thick split green outer husk lobes (positioned left/upper-left, opening right)
    husk_pixels = set()
    lobes = [
        # (cx, cy, rx, ry)
        (11.0, 9.5, 6.8, 5.5),   # Upper-left main dome (top plane of burr)
        (17.5, 9.0, 5.2, 4.2),   # Upper-right flared lobe
        (8.8, 17.5, 5.4, 5.6),   # Bottom-left thick front-facing lobe
        (16.2, 19.8, 5.5, 4.2),  # Lower-right flattened ground lobe
    ]
    for y in range(3, 26):
        for x in range(3, 25):
            for lcx, lcy, lrx, lry in lobes:
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    husk_pixels.add((x, y))
                    break

    # Shade green outer burr body (3/4 top-down: bright top-left dome, shaded lower/right wall)
    for (x, y) in sorted(husk_pixels):
        is_edge = any(
            (x + nx, y + ny) not in husk_pixels
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, foliage[0])
            continue

        # Top plane dome vs front/bottom lobe thickness
        val = (x - 4) * 0.45 + (y - 4) * 0.72
        if val < 5.5:
            col = foliage[5]
        elif val < 9.5:
            col = foliage[4]
        elif val < 13.5:
            col = foliage[3]
        elif val < 17.0:
            col = foliage[2]
        else:
            col = foliage[1]
        put(img, x, y, col)

    # 3. Velvety cream inner lining inside the split four-lobed cavity
    cavity_lobes = [
        (12.2, 12.2, 4.5, 3.6),  # Center hollow
        (17.0, 9.8, 3.6, 2.6),   # Upper-right inner petal
        (9.6, 17.0, 3.5, 3.8),   # Lower-left inner petal
        (16.0, 19.2, 4.0, 2.8),  # Lower-right open ground petal
    ]
    cavity_pixels = set()
    for y in range(6, 24):
        for x in range(6, 22):
            if (x, y) not in husk_pixels:
                continue
            for ccx, ccy, crx, cry in cavity_lobes:
                if ((x - ccx) / crx) ** 2 + ((y - ccy) / cry) ** 2 <= 1.0:
                    cavity_pixels.add((x, y))
                    break

    # Carve top-left overhanging green cap lip so the burr clearly arches over the hollow in 3/4 view
    for y in range(4, 11):
        for x in range(4, 15):
            if (x - 9.5) ** 2 / 26.0 + (y - 6.5) ** 2 / 12.0 <= 1.0:
                cavity_pixels.discard((x, y))

    for (x, y) in sorted(cavity_pixels):
        # Inner rim transition from green burr wall to cream lining
        near_top_cap = (x, y - 1) not in cavity_pixels and y <= 13
        near_rim = any(
            (x + nx, y + ny) not in cavity_pixels
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if near_top_cap:
            # Cast shadow directly beneath overhanging upper burr wall
            put(img, x, y, cream[0] if x < 14 else cream[1])
        elif near_rim:
            put(img, x, y, moss[3] if y > 20 else cream[2])
        else:
            # Concave shading: deeper tan inside center crease, bright cream on open petals
            dist_center = math.hypot(x - 13.0, y - 14.0)
            if dist_center < 2.4:
                put(img, x, y, cream[1])
            elif dist_center < 4.2:
                put(img, x, y, cream[3])
            elif y < 16 or x < 12:
                put(img, x, y, cream[5])
            else:
                put(img, x, y, cream[4])

    # Split seam creases between the four cream lobes
    for sx, sy in [(14, 11), (15, 10), (11, 15), (10, 16), (14, 17), (15, 18)]:
        if (sx, sy) in cavity_pixels:
            put(img, sx, sy, cream[1])

    # 4. Prominent prickly green spines radiating from outer burr silhouette & top dome
    perimeter_spines = [
        # (base_x, base_y, tip_x, tip_y, lit_color, shadow_color)
        (6, 5, 4, 3, foliage[6], foliage[0]),
        (9, 4, 8, 2, foliage[6], foliage[0]),
        (12, 4, 12, 2, foliage[6], foliage[1]),
        (15, 5, 16, 2, foliage[5], foliage[0]),
        (18, 5, 20, 3, foliage[5], foliage[0]),
        (21, 7, 24, 5, moss[4], foliage[0]),
        (22, 9, 25, 9, foliage[4], foliage[0]),
        (21, 11, 24, 12, foliage[3], foliage[0]),
        (5, 8, 2, 7, foliage[6], foliage[0]),
        (4, 11, 2, 11, foliage[5], foliage[0]),
        (4, 14, 2, 15, foliage[5], foliage[0]),
        (4, 17, 2, 18, foliage[4], foliage[0]),
        (5, 20, 3, 22, foliage[4], foliage[0]),
        (7, 22, 5, 24, foliage[3], foliage[0]),
        (10, 23, 9, 25, foliage[3], foliage[0]),
        (13, 22, 12, 24, foliage[2], foliage[0]),
    ]
    for bx, by, tx, ty, lcol, scol in perimeter_spines:
        mx = int(round((bx + tx) / 2.0))
        my = int(round((by + ty) / 2.0))
        put(img, mx, my, lcol)
        put(img, mx, my + 1, scol)
        put(img, tx, ty, lcol if ty <= 12 else moss[3])
        if ty > 12:
            put(img, tx, ty + 1, scol)

    # Interior surface prickles across the 3/4 top-left burr dome & left wall
    surface_barbs = [
        (7, 6, foliage[6]), (10, 6, foliage[6]), (13, 6, foliage[6]),
        (6, 9, foliage[6]), (9, 8, foliage[6]), (12, 8, foliage[5]),
        (17, 6, foliage[5]), (19, 7, moss[4]),
        (5, 12, foliage[5]), (7, 11, foliage[5]),
        (5, 15, foliage[4]), (6, 18, foliage[4]), (7, 20, foliage[3]),
    ]
    for sx, sy, bcol in surface_barbs:
        put(img, sx, sy, bcol)
        put(img, sx + 1, sy + 1, foliage[1])

    # 5. Three glossy warm-brown chestnuts spilling out unevenly to the right / bottom-right
    # Nut 1: Nestled partway inside the split cavity, emerging right
    paint_chestnut(
        img,
        cx=14.0,
        cy=14.0,
        rx=3.6,
        ry=3.3,
        hilum_side="left",
        tip_pos=(18, 13),
    )
    # Re-overlap 2px of upper-left green/cream burr lip over Nut 1's top-left corner so it sits INSIDE
    put(img, 11, 11, foliage[0])
    put(img, 12, 10, foliage[3])
    put(img, 12, 11, cream[0])
    put(img, 10, 12, cream[2])

    # Nut 2: Spilled completely out onto the ground on the far right side
    paint_chestnut(
        img,
        cx=24.2,
        cy=16.8,
        rx=4.2,
        ry=3.6,
        hilum_side="bottom_left",
        tip_pos=(29, 15),
    )

    # Nut 3: Spilled forward-right in the foreground on the ground
    paint_chestnut(
        img,
        cx=18.0,
        cy=23.6,
        rx=4.6,
        ry=3.7,
        hilum_side="bottom_left",
        tip_pos=(23, 25),
    )

    # Extra crisp dark separation pixel between overlapping Nut 1 / Nut 2 / Nut 3
    put(img, 20, 16, darkwood[0])
    put(img, 16, 19, darkwood[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-birch-bark-quiver-case", (32, 48), draw_birch_bark_case()),
        ("fa-elven-chestnut-husk", (32, 32), draw_chestnut_husk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()