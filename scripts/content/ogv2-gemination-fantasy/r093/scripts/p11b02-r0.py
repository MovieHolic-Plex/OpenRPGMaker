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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_sycamore_desk():
    random.seed(42)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    cha = RAMPS["cha"]
    wood = RAMPS["wood"]
    glass = RAMPS["glass"]
    navy = RAMPS["navy"]
    ink = RAMPS["ink"]
    white = RAMPS["white"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Soft opaque contact shadows beneath the three tripod feet
    hline(img, 11, 17, 29, pavement[0])
    hline(img, 12, 16, 28, asphalt[0])
    hline(img, 13, 15, 29, asphalt[0])

    hline(img, 30, 36, 29, pavement[0])
    hline(img, 31, 35, 28, asphalt[0])
    hline(img, 32, 34, 29, asphalt[0])

    hline(img, 20, 27, 30, pavement[0])
    hline(img, 21, 26, 29, pavement[0])
    hline(img, 22, 25, 30, asphalt[0])
    hline(img, 20, 27, 27, pavement[0])

    # 2. Central carved wooden pedestal leg and three curved feet
    # Left foot arching down-left (x=12..20, y=23..28)
    left_foot_rows = {
        23: [(18, wood[0]), (19, wood[0]), (20, wood[5])],
        24: [(16, wood[0]), (17, wood[5]), (18, wood[6]), (19, wood[5]), (20, wood[4])],
        25: [(14, wood[0]), (15, wood[5]), (16, wood[6]), (17, wood[4]), (18, wood[2]), (19, wood[0])],
        26: [(13, wood[0]), (14, wood[6]), (15, wood[5]), (16, wood[3]), (17, wood[0]), (18, wood[0])],
        27: [(12, wood[0]), (13, wood[5]), (14, wood[4]), (15, wood[2]), (16, wood[0])],
        28: [(12, wood[0]), (13, wood[0]), (14, wood[0]), (15, wood[0]), (16, wood[0])],
    }
    for y, row in left_foot_rows.items():
        for x, col in row:
            px(img, x, y, col)

    # Right foot arching down-right (x=27..35, y=23..28)
    right_foot_rows = {
        23: [(27, wood[3]), (28, wood[0]), (29, wood[0])],
        24: [(27, wood[3]), (28, wood[4]), (29, wood[4]), (30, wood[3]), (31, wood[0])],
        25: [(28, wood[0]), (29, wood[2]), (30, wood[4]), (31, wood[4]), (32, wood[3]), (33, wood[0])],
        26: [(29, wood[0]), (30, wood[0]), (31, wood[2]), (32, wood[4]), (33, wood[3]), (34, wood[0])],
        27: [(31, wood[0]), (32, wood[3]), (33, wood[4]), (34, wood[2]), (35, wood[0])],
        28: [(31, wood[0]), (32, wood[0]), (33, wood[0]), (34, wood[0]), (35, wood[0])],
    }
    for y, row in right_foot_rows.items():
        for x, col in row:
            px(img, x, y, col)

    # Central turned column (x=20..27, y=18..24)
    col_rows = {
        18: [(20, wood[0]), (21, wood[1]), (22, wood[1]), (23, wood[1]), (24, wood[1]), (25, wood[1]), (26, wood[1]), (27, wood[0])],
        19: [(20, wood[0]), (21, wood[2]), (22, wood[3]), (23, wood[2]), (24, wood[2]), (25, wood[1]), (26, wood[1]), (27, wood[0])],
        20: [(21, wood[0]), (22, wood[5]), (23, wood[4]), (24, wood[3]), (25, wood[2]), (26, wood[0])],
        21: [(20, wood[0]), (21, wood[6]), (22, wood[5]), (23, wood[5]), (24, wood[4]), (25, wood[3]), (26, wood[2]), (27, wood[0])],
        22: [(20, wood[0]), (21, wood[5]), (22, wood[5]), (23, wood[4]), (24, wood[3]), (25, wood[2]), (26, wood[1]), (27, wood[0])],
        23: [(20, wood[0]), (21, wood[5]), (22, wood[4]), (23, wood[4]), (24, wood[3]), (25, wood[2]), (26, wood[2]), (27, wood[0])],
    }
    for y, row in col_rows.items():
        for x, col in row:
            px(img, x, y, col)

    # Front-center foot projecting forward in 3/4 view (x=21..26, y=24..29)
    front_foot_rows = {
        24: [(21, wood[0]), (22, wood[5]), (23, wood[5]), (24, wood[4]), (25, wood[2]), (26, wood[0])],
        25: [(21, wood[0]), (22, wood[6]), (23, wood[5]), (24, wood[3]), (25, wood[2]), (26, wood[0])],
        26: [(21, wood[0]), (22, wood[6]), (23, wood[5]), (24, wood[3]), (25, wood[1]), (26, wood[0])],
        27: [(21, wood[0]), (22, wood[5]), (23, wood[4]), (24, wood[3]), (25, wood[2]), (26, wood[0])],
        28: [(21, wood[0]), (22, wood[4]), (23, wood[4]), (24, wood[2]), (25, wood[1]), (26, wood[0])],
        29: [(22, wood[0]), (23, wood[0]), (24, wood[0]), (25, wood[0])],
    }
    for y, row in front_foot_rows.items():
        for x, col in row:
            px(img, x, y, col)

    # 3. Flat honey-colored desktop shaped like a single winged sycamore seed (samara)
    # Interior top-plane vertical span (y_top, y_bot) per column x=5..43
    top_span = {
        5: (9, 11),
        6: (7, 12),
        7: (6, 13),
        8: (6, 14),
        9: (5, 14),
        10: (5, 14),
        11: (5, 14),
        12: (5, 14),
        13: (6, 14),
        14: (6, 14),
        15: (6, 13),
        16: (6, 13),
        17: (6, 13),
        18: (6, 14),
        19: (6, 14),
        20: (5, 14),
        21: (5, 15),
        22: (5, 15),
        23: (5, 15),
        24: (5, 15),
        25: (5, 15),
        26: (5, 15),
        27: (5, 15),
        28: (5, 14),
        29: (5, 14),
        30: (5, 14),
        31: (5, 14),
        32: (4, 13),
        33: (4, 13),
        34: (4, 13),
        35: (4, 12),
        36: (4, 12),
        37: (4, 11),
        38: (4, 11),
        39: (4, 10),
        40: (3, 9),
        41: (3, 8),
        42: (3, 7),
        43: (2, 5),
    }

    # Left & right outer cap outlines
    vline(img, 4, 9, 13, cha[0])
    vline(img, 44, 2, 7, cha[0])

    for x, (yt, yb) in top_span.items():
        # Top outline
        px(img, x, yt - 1, cha[0])
        # Fill flat honey-colored top plane
        for y in range(yt, yb + 1):
            if x <= 30:
                base = cha[6]
            elif x <= 38:
                base = cha[6] if y <= (yt + yb) // 2 else cha[5]
            else:
                base = cha[5]
            px(img, x, y, base)

        # Thickened leading dorsal rib along back edge of seed wing
        if 6 <= x <= 41:
            px(img, x, yt, cha[7])
        elif x >= 42:
            px(img, x, yt, cha[6])
        if 18 <= x <= 39 and (yb - yt) >= 6:
            px(img, x, yt + 1, cha[5] if x > 30 else cha[6])

        # Front top-edge highlight bevel
        if 6 <= x <= 26:
            px(img, x, yb, cha[7] if x <= 14 else cha[6])
        else:
            px(img, x, yb, cha[5])

        # 2px front vertical wooden rim/apron showing flat tabletop slab thickness
        if x <= 15:
            rim_hi, rim_lo = cha[5], cha[3]
        elif x <= 30:
            rim_hi, rim_lo = cha[4], cha[3]
        else:
            rim_hi, rim_lo = cha[3], cha[2]

        px(img, x, yb + 1, rim_hi)
        px(img, x, yb + 2, rim_lo)
        px(img, x, yb + 3, cha[0])

    # Connect steep outline steps smoothly
    px(img, 5, 7, cha[0])
    px(img, 5, 8, cha[0])
    px(img, 43, 6, cha[3])
    px(img, 43, 7, cha[2])
    px(img, 43, 8, cha[0])
    px(img, 42, 9, cha[2])
    px(img, 42, 10, cha[0])

    # Carved flush sycamore seed core swirl on the left bulbous end (x=7..12, y=7..12)
    seed_hi = [(8, 8), (9, 7), (10, 7), (7, 9), (7, 10)]
    seed_mid = [(9, 9), (10, 9), (8, 11), (9, 12), (10, 12), (11, 11)]
    seed_lo = [(10, 10), (11, 10), (11, 12)]
    for x, y in seed_hi:
        px(img, x, y, cha[7])
    for x, y in seed_mid:
        px(img, x, y, cha[5])
    for x, y in seed_lo:
        px(img, x, y, cha[4])

    # Delicate radiating samara wing veins across the honey-wood desktop
    veins = [
        [(18, 8), (20, 9), (22, 10), (24, 12), (25, 13)],
        [(23, 7), (25, 8), (28, 9), (30, 11), (31, 12)],
        [(28, 7), (31, 7), (34, 8), (36, 9), (37, 10)],
        [(34, 6), (37, 6), (39, 7), (40, 7)],
    ]
    for vein in veins:
        for idx, (vx, vy) in enumerate(vein):
            px(img, vx, vy, cha[4] if idx == 0 else cha[5])

    # 4. Inkwell and feather quill resting on top of the desk
    # Small contact shadow cast by inkwell onto desktop
    px(img, 18, 10, cha[4])
    px(img, 18, 11, cha[4])
    hline(img, 14, 17, 12, cha[4])

    # Glass/ink bottle (x=13..17, y=7..11)
    # Lip & open ink mouth
    px(img, 14, 7, glass[0])
    px(img, 15, 7, ink[0])
    px(img, 16, 7, glass[0])
    px(img, 14, 8, glass[0])
    px(img, 15, 8, navy[1])
    px(img, 16, 8, glass[0])
    # Squat inkwell body
    vline(img, 13, 9, 10, glass[0])
    vline(img, 17, 9, 10, glass[0])
    hline(img, 14, 16, 11, glass[0])
    px(img, 14, 9, glass[6])   # top-left glass specular gleam
    px(img, 15, 9, navy[3])
    px(img, 16, 9, navy[2])
    px(img, 14, 10, navy[3])
    px(img, 15, 10, navy[2])
    px(img, 16, 10, navy[1])

    # White feather quill dipping into the inkwell at (15, 7) and arcing up-right to (22, 1)
    quill_outline = [
        (15, 6), (16, 5), (16, 4), (17, 3), (18, 2), (19, 1), (20, 1), (21, 1),
        (22, 2), (22, 3), (21, 4), (20, 5), (19, 6), (18, 6), (17, 7),
    ]
    for qx, qy in quill_outline:
        px(img, qx, qy, white[0])

    # Quill bright upper vane, central shaft, and shaded lower vane
    quill_lit = [(17, 4), (18, 3), (19, 2), (20, 2)]
    quill_shaft = [(16, 7), (16, 6), (17, 5), (18, 4), (19, 3), (20, 3), (21, 2)]
    quill_shade = [(17, 6), (18, 5), (19, 5), (19, 4), (20, 4), (21, 3)]
    for qx, qy in quill_lit:
        px(img, qx, qy, white[5])
    for qx, qy in quill_shade:
        px(img, qx, qy, white[3])
    for qx, qy in quill_shaft:
        px(img, qx, qy, white[6])

    return img


def draw_slipper_pair(img, x_front, y_floor, facing_right=True):
    green = RAMPS["green"]
    straw = RAMPS["straw"]

    def stamp_slipper(x0, yf, is_back=False):
        g0 = green[0]
        if is_back:
            c_lining = green[1]
            c_dark = green[1]
            c_mid = green[2]
            c_lit = green[3]
            c_cuff = green[4]
            s_lo, s_hi = straw[1], straw[2]
        else:
            c_lining = green[1]
            c_dark = green[2]
            c_mid = green[3]
            c_lit = green[4]
            c_cuff = green[5]
            s_lo, s_hi = straw[2], straw[3]

        # 10x5 side-profile soft green elven slipper:
        # heel cup -> dipped open foot collar -> plump forefoot vamp -> upturned toe
        grid = {
            -4: {1: g0, 5: g0, 6: g0, 8: g0},
            -3: {0: g0, 1: c_lit, 2: g0, 3: g0, 4: g0, 5: c_cuff, 6: c_lit, 7: g0, 8: c_lit, 9: g0},
            -2: {0: g0, 1: c_mid, 2: c_lining, 3: c_lining, 4: c_cuff, 5: c_lit, 6: c_lit, 7: c_lit, 8: c_mid, 9: g0},
            -1: {0: g0, 1: c_dark, 2: c_mid, 3: c_mid, 4: c_mid, 5: c_mid, 6: c_mid, 7: c_dark, 8: g0},
            0: {1: straw[0], 2: s_hi, 3: s_hi, 4: s_lo, 5: s_lo, 6: straw[0]},
        }

        for dy, row in grid.items():
            for dx, col in row.items():
                rx = dx if facing_right else (9 - dx)
                px(img, x0 + rx, yf + dy, col)

    # Back slipper of the pair sits 1px higher (deeper in shelf) and offset horizontally
    offset_x = 3 if facing_right else -3
    stamp_slipper(x_front + offset_x, y_floor - 1, is_back=True)
    stamp_slipper(x_front, y_floor, is_back=False)


def draw_acorn_shoe_cubby():
    random.seed(77)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Ground contact shadow under cabinet feet and base
    hline(img, 4, 27, 46, pavement[0])
    hline(img, 5, 26, 45, pavement[0])
    hline(img, 9, 22, 44, pavement[0])
    rect_fill(img, 5, 45, 10, 46, asphalt[0])
    rect_fill(img, 21, 45, 26, 46, asphalt[0])

    # 2. Tall wooden cabinet body (x=5..26, y=15..45)
    # Left & right carved wooden feet (y=42..45)
    # Left foot
    vline(img, 5, 42, 45, cedar[0])
    hline(img, 5, 8, 45, cedar[0])
    px(img, 9, 44, cedar[0])
    px(img, 9, 43, cedar[0])
    vline(img, 6, 42, 44, cedar[5])
    vline(img, 7, 42, 44, cedar[4])
    vline(img, 8, 42, 44, cedar[3])

    # Right foot
    vline(img, 26, 42, 45, cedar[0])
    hline(img, 23, 26, 45, cedar[0])
    px(img, 22, 44, cedar[0])
    px(img, 22, 43, cedar[0])
    vline(img, 23, 42, 44, cedar[4])
    vline(img, 24, 42, 44, cedar[3])
    vline(img, 25, 42, 44, cedar[2])

    # Arched decorative bottom skirt/apron between feet (x=9..22, y=42..43)
    hline(img, 9, 22, 42, cedar[3])
    hline(img, 10, 21, 43, cedar[0])
    px(img, 15, 43, cedar[3])
    px(img, 16, 43, cedar[3])
    px(img, 15, 44, cedar[0])
    px(img, 16, 44, cedar[0])

    # Vertical cabinet side posts (x=5..7 on left, x=24..26 on right, y=15..41)
    for y in range(15, 42):
        px(img, 5, y, cedar[0])
        px(img, 6, y, cedar[6] if (18 <= y <= 24 or 28 <= y <= 35) else cedar[5])
        px(img, 7, y, cedar[3])

        px(img, 24, y, cedar[4])
        px(img, 25, y, cedar[3] if (20 <= y <= 26 or 31 <= y <= 37) else cedar[2])
        px(img, 26, y, cedar[0])

    # Three recessed open shelves (x=8..23)
    shelf_floors = [22, 31, 40]
    for idx, yf in enumerate(shelf_floors):
        y_top = yf - 6
        # Recessed wooden back panel & 3/4 inner right depth wall
        for y in range(y_top, yf):
            px(img, 8, y, cedar[0])  # cast shadow from left post
            for x in range(9, 22):
                # Vertical tongue-and-groove back planks
                if x in (12, 16, 20):
                    px(img, x, y, cedar[0])
                else:
                    px(img, x, y, cedar[1] if y > y_top else cedar[0])
            # Visible right inner cubby wall catching top-left light
            px(img, 22, y, cedar[2] if y > y_top else cedar[1])
            px(img, 23, y, cedar[1] if y > y_top else cedar[0])

        # Visible horizontal shelf floor top surface (y = yf)
        hline(img, 8, 21, yf, cedar[4])
        px(img, 8, yf, cedar[3])
        px(img, 22, yf, cedar[3])
        px(img, 23, yf, cedar[2])

        # Front horizontal plank thickness face (y = yf + 1)
        hline(img, 7, 17, yf + 1, cedar[5])
        hline(img, 18, 22, yf + 1, cedar[4])
        hline(img, 23, 24, yf + 1, cedar[3])
        px(img, 6, yf + 1, cedar[6])

        # Shelf underside shadow line on upper two dividers
        if idx < 2:
            hline(img, 8, 23, yf + 2, cedar[0])

    # 3. Three pairs of soft green slippers seen from the side (one pair per shelf)
    draw_slipper_pair(img, x_front=9, y_floor=22, facing_right=True)
    draw_slipper_pair(img, x_front=12, y_floor=31, facing_right=False)
    draw_slipper_pair(img, x_front=9, y_floor=40, facing_right=True)

    # 4. Overhanging acorn-cap shaped roof (x=3..28, y=1..15)
    # Cast shadow right beneath the overhanging acorn-cap brim
    hline(img, 6, 25, 16, cedar[0])
    hline(img, 7, 24, 15, cedar[0])

    # Acorn cup dome spans per row (y=4..15)
    cap_spans = {
        4: (11, 20),
        5: (8, 23),
        6: (6, 25),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (4, 27),
        15: (7, 24),
    }

    for y, (xl, xr) in cap_spans.items():
        for x in range(xl, xr + 1):
            is_border = (
                x == xl
                or x == xr
                or y == 4
                or y == 15
                or (y - 1 in cap_spans and (x < cap_spans[y - 1][0] or x > cap_spans[y - 1][1]))
                or (y + 1 in cap_spans and (x < cap_spans[y + 1][0] or x > cap_spans[y + 1][1]))
            )
            if is_border:
                px(img, x, y, wood[0])
                continue

            # Top-left spherical dome lighting
            dist = math.hypot((x - 10.0) * 0.85, (y - 7.0) * 1.15)
            if dist < 4.8:
                shade = 5
            elif dist < 8.8:
                shade = 4
            elif dist < 12.8:
                shade = 3
            else:
                shade = 2

            # Overlapping diamond acorn-cup scale texture
            row_grp = y // 2
            dy = y % 2
            dx = (x + (row_grp % 2) * 2) % 4
            if y <= 12:
                if dy == 0 and dx in (1, 2):
                    shade = min(6, shade + 1)
                elif dy == 1 and dx == 3:
                    shade = max(1, shade - 1)
            else:
                # Thick rolled overhanging brim texture at bottom of acorn cap
                if y == 13 and x % 3 != 0:
                    shade = min(5, shade + 1)
                elif y == 14:
                    shade = max(1, shade - 1)

            px(img, x, y, wood[shade])

    # Woody stem finial atop the acorn cap (x=14..18, y=1..4)
    stem_pixels = [
        (16, 1, wood[0]), (17, 1, wood[0]), (18, 1, wood[0]),
        (15, 2, wood[0]), (16, 2, wood[6]), (17, 2, wood[4]), (18, 2, wood[0]),
        (14, 3, wood[0]), (15, 3, wood[5]), (16, 3, wood[3]), (17, 3, wood[0]),
        (14, 4, wood[0]), (15, 4, wood[4]), (16, 4, wood[2]), (17, 4, wood[0]),
    ]
    for sx, sy, col in stem_pixels:
        px(img, sx, sy, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-corner-desk", (48, 32), draw_sycamore_desk()),
        ("fa-elven-acorn-shoe-cubby", (32, 48), draw_acorn_shoe_cubby()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()