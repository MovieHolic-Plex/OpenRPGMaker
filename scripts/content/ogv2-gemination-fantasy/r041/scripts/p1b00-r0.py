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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_kettlebottom_anvil():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground
    draw.rectangle([5, 27, 27, 27], fill=asphalt[0])
    draw.rectangle([4, 28, 28, 29], fill=ink[0])
    put(img, 4, 28, asphalt[0])
    put(img, 28, 28, asphalt[0])
    draw.rectangle([6, 30, 27, 30], fill=ink[0])
    put(img, 6, 30, asphalt[0])
    put(img, 27, 30, asphalt[0])

    # 2. Square oak block (3/4 top-down: top plane y=14..20, front face y=21..29)
    hspan(img, 14, 6, 25, wood[0])
    for y in range(15, 20):
        put(img, 5, y, wood[0])
        put(img, 26, y, wood[0])
        for x in range(6, 26):
            d = math.hypot((x - 15.5) * 0.75, (y - 17.0) * 1.55)
            ring = math.sin(d * 2.3) * 0.45
            light = (15.5 - x) * 0.08 + (17.5 - y) * 0.14 + ring
            if light > 0.65:
                col = cedar[5]
            elif light > 0.25:
                col = cedar[4]
            elif light > -0.15:
                col = wood[5]
            elif light > -0.55:
                col = wood[4]
            else:
                col = wood[3]
            # Cast shadow from dome and narrow waist onto right/front-right oak top
            if 18 <= x <= 24 and 15 <= y <= 18:
                col = wood[1] if (x <= 22 and y <= 17) else wood[2]
            elif 12 <= x <= 21 and y == 18:
                col = wood[2] if x >= 16 else wood[3]
            put(img, x, y, col)

    # Subtle radial checks on oak end-grain top
    put(img, 8, 17, wood[3])
    put(img, 9, 17, wood[2])
    put(img, 23, 19, wood[2])

    # Oak block front top bevel edge (y=20)
    put(img, 5, 20, wood[0])
    put(img, 26, 20, wood[0])
    bevel_row = [
        wood[5], cedar[5], cedar[5], cedar[5], cedar[5],
        wood[1],  # vertical oak split notch at x=11
        cedar[5], cedar[5], cedar[4], wood[5], wood[5],
        wood[4], wood[4], wood[4], wood[4], wood[3],
        wood[3], wood[3], wood[2], wood[2],
    ]
    for i, c in enumerate(bevel_row):
        put(img, 6 + i, 20, c)

    # Oak block front face (y=21..28) and bottom outline (y=29)
    col_base = [
        4, 5, 5, 4, 4,
        0,  # x=11 deep vertical seasoned oak crack
        5, 4, 3, 4, 3, 3,
        2,  # x=18 secondary check
        4, 3, 2, 2, 2, 1, 1,
    ]
    for y in range(21, 29):
        put(img, 5, y, wood[0])
        put(img, 26, y, wood[0])
        for i in range(20):
            x = 6 + i
            idx = col_base[i]
            if x == 11:
                if y <= 24:
                    c = wood[0]
                elif y <= 26:
                    c = wood[1]
                else:
                    c = wood[3]
            elif x == 12 and y <= 25:
                c = cedar[5] if y <= 23 else wood[5]
            elif x == 18:
                c = wood[1] if y >= 25 else wood[3]
            elif x == 19 and 25 <= y <= 27:
                c = wood[4]
            else:
                grain_shift = -1 if ((x * 3 + y) % 7 == 0 and idx > 1) else 0
                bottom_shade = -1 if (y == 28 and idx > 1) else 0
                c = wood[max(1, min(5, idx + grain_shift + bottom_shade))]
            put(img, x, y, c)

    # Small oak timber knot on left front face
    put(img, 8, 24, wood[2])
    put(img, 8, 25, wood[1])
    put(img, 7, 25, wood[5])
    hspan(img, 29, 6, 25, wood[0])

    # 3. Narrow forged iron waist rising from center of oak block (y=14..18, x=10..21)
    hspan(img, 18, 11, 20, steel[0])
    waist_y17 = [
        steel[0], steel[3], steel[4], steel[3], steel[2], steel[2],
        steel[2], steel[2], steel[1], steel[1], steel[1], steel[0],
    ]
    for i, c in enumerate(waist_y17):
        put(img, 10 + i, 17, c)

    waist_y16 = [
        steel[0], steel[3], steel[4], steel[2], steel[2],
        steel[2], steel[1], kuro[1], kuro[1], steel[0],
    ]
    waist_y15 = [
        steel[0], steel[2], steel[3], steel[2], steel[1],
        steel[1], kuro[1], kuro[1], kuro[1], steel[0],
    ]
    waist_y14 = [
        steel[0], steel[1], steel[1], kuro[1], kuro[0],
        kuro[0], kuro[0], kuro[0], kuro[0], steel[0],
    ]
    for i in range(10):
        put(img, 11 + i, 16, waist_y16[i])
        put(img, 11 + i, 15, waist_y15[i])
        put(img, 11 + i, 14, waist_y14[i])

    # 4. Polished iron dome overhanging waist (y=2..13, x=6..25)
    dome_spans = {
        2: (12, 19),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (7, 24),
        13: (9, 22),
    }
    dome_pixels = set()
    for y, (x0, x1) in dome_spans.items():
        for x in range(x0, x1 + 1):
            dome_pixels.add((x, y))

    for (x, y) in dome_pixels:
        is_edge = any(
            (nx, ny) not in dome_pixels
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, steel[0])
            continue

        if y <= 8:
            dist = math.hypot((x - 11.5) * 0.84, (y - 5.0) * 1.25)
            if dist < 2.2:
                c = steel[6]
            elif dist < 4.3:
                c = steel[5]
            elif dist < 6.8:
                c = steel[4]
            elif dist < 9.4:
                c = steel[3]
            else:
                c = steel[2]
        elif y == 9:
            if x <= 10:
                c = steel[3]
            elif x <= 18:
                c = steel[2]
            else:
                c = steel[1]
        elif y == 10:
            if x <= 9:
                c = steel[2]
            elif x <= 18:
                c = steel[1]
            else:
                c = kuro[1]
        else:
            c = steel[1] if x <= 9 else kuro[1]
        put(img, x, y, c)

    # Extra mirror polish gleam arc on top-left dome swell
    for gx, gy in ((10, 5), (11, 4), (12, 4), (13, 4), (11, 5), (12, 5)):
        put(img, gx, gy, steel[6])

    # Deep hammer dents across the dark front edge (y=9..11)
    dents = [
        # Dent 1 (left)
        (8, 9, steel[0]), (9, 9, kuro[0]), (8, 10, kuro[1]), (9, 10, steel[4]),
        # Dent 2 (mid-left)
        (11, 10, kuro[0]), (12, 10, steel[0]), (11, 11, steel[3]), (12, 11, steel[4]),
        # Dent 3 (deep central double gouge)
        (14, 9, steel[0]), (15, 9, kuro[0]), (16, 9, steel[0]),
        (14, 10, steel[3]), (15, 10, kuro[0]), (16, 10, steel[4]), (15, 11, steel[4]),
        # Dent 4 (mid-right)
        (18, 10, kuro[0]), (19, 10, steel[0]), (18, 11, steel[2]), (19, 11, steel[3]),
        # Dent 5 (right)
        (21, 9, kuro[0]), (22, 9, steel[0]), (21, 10, steel[2]), (22, 10, steel[3]),
    ]
    for dx, dy, dc in dents:
        put(img, dx, dy, dc)

    return img


def draw_giants_copper_kettle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    orange = PAL["orange"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under belly and three stubby feet
    hspan(img, 27, 9, 26, asphalt[0])
    hspan(img, 28, 7, 27, ink[0])
    put(img, 7, 28, asphalt[0])
    put(img, 27, 28, asphalt[0])
    hspan(img, 29, 8, 27, ink[0])
    put(img, 8, 29, asphalt[0])
    put(img, 27, 29, asphalt[0])
    hspan(img, 30, 14, 21, ink[0])
    put(img, 14, 30, asphalt[0])
    put(img, 21, 30, asphalt[0])

    # 2. Tall black forged-iron hoop handle (y=2..14, x=8..27)
    hspan(img, 2, 13, 22, kuro[0])
    hspan(img, 3, 11, 12, kuro[0])
    hspan(img, 3, 13, 18, kuro[4])
    hspan(img, 3, 19, 22, kuro[3])
    hspan(img, 3, 23, 24, kuro[0])

    put(img, 10, 4, kuro[0])
    hspan(img, 4, 11, 12, kuro[4])
    hspan(img, 4, 13, 22, kuro[0])
    hspan(img, 4, 23, 24, kuro[2])
    put(img, 25, 4, kuro[0])

    put(img, 9, 5, kuro[0])
    put(img, 10, 5, kuro[4])
    put(img, 11, 5, kuro[2])
    put(img, 12, 5, kuro[0])
    put(img, 23, 5, kuro[0])
    put(img, 24, 5, kuro[2])
    put(img, 25, 5, kuro[1])
    put(img, 26, 5, kuro[0])

    put(img, 8, 6, kuro[0])
    put(img, 9, 6, kuro[4])
    put(img, 10, 6, kuro[2])
    put(img, 11, 6, kuro[0])
    put(img, 24, 6, kuro[0])
    put(img, 25, 6, kuro[2])
    put(img, 26, 6, kuro[1])
    put(img, 27, 6, kuro[0])

    for y in range(7, 13):
        put(img, 8, y, kuro[0])
        put(img, 9, y, kuro[4] if y <= 9 else kuro[3])
        put(img, 10, y, kuro[0])
        put(img, 25, y, kuro[0])
        put(img, 26, y, kuro[2] if y <= 9 else kuro[1])
        put(img, 27, y, kuro[0])

    # 3. Squat hammered copper belly & 3/4 top lid (x=7..28, y=11..27)
    belly_spans = {
        11: (12, 23),
        12: (10, 25),
        13: (9, 26),
        14: (8, 27),
        15: (8, 27),
        16: (7, 28),
        17: (7, 28),
        18: (7, 28),
        19: (7, 28),
        20: (7, 28),
        21: (7, 28),
        22: (7, 28),
        23: (8, 27),
        24: (8, 27),
        25: (9, 26),
        26: (11, 24),
        27: (14, 21),
    }
    belly_pixels = set()
    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            belly_pixels.add((x, y))

    for (x, y) in belly_pixels:
        is_edge = any(
            (nx, ny) not in belly_pixels
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, orange[0])
            continue

        # 3/4 Top plane: rolled rim, sunken copper lid, and central knob (y <= 16)
        er = math.hypot((x - 17.5) / 6.7, (y - 13.6) / 2.65)
        if y <= 16 and er <= 1.06:
            if er >= 0.81:
                # Rolled copper collar rim
                if x <= 17 and y in (12, 15, 16):
                    c = orange[5]
                elif x <= 21:
                    c = orange[4]
                else:
                    c = orange[3]
            elif er >= 0.66:
                # Recessed lid seam
                c = orange[0] if y <= 13 else orange[1]
            else:
                # Sunken copper lid top plane
                if x <= 15:
                    c = orange[5] if (x == 14 and y == 13) else orange[4]
                elif x <= 19:
                    c = orange[3]
                else:
                    c = orange[2]
            put(img, x, y, c)
            continue

        # Bright hammered copper belly volume + faceted hammer dimples
        d = math.hypot((x - 13.0) * 0.82, (y - 18.5) * 1.05)
        if d < 3.3:
            idx = 5
        elif d < 6.2:
            idx = 4
        elif d < 9.4:
            idx = 3
        elif d < 12.4:
            idx = 2
        else:
            idx = 1

        if y >= 16:
            row_cell = (y - 16) // 2
            cx = (x + (row_cell % 2) * 2) % 3
            cy = (y - 16) % 2
            if cx == 0 and cy == 0 and d > 2.2:
                idx = max(1, idx - 1)
            elif cx == 2 and cy == 1 and d < 11.2:
                idx = min(5, idx + 1)

        if y == 25 and 13 <= x <= 21:
            idx = max(idx, 2)

        put(img, x, y, orange[idx])

    # Central iron lid knob on top lid plane
    put(img, 17, 12, kuro[4])
    put(img, 18, 12, kuro[2])
    put(img, 17, 13, kuro[1])
    put(img, 18, 13, kuro[0])
    put(img, 19, 13, orange[1])

    # 4. Broad upturned copper spout on left (x=1..7, y=12..21) with 3/4 oval mouth
    spout_rows = {
        12: [(2, orange[0]), (3, orange[0]), (4, orange[0])],
        13: [(1, orange[0]), (2, orange[4]), (3, ink[0]), (4, ink[0]), (5, orange[0])],
        14: [(1, orange[0]), (2, orange[5]), (3, orange[5]), (4, orange[4]), (5, orange[0])],
        15: [(1, orange[0]), (2, orange[5]), (3, orange[4]), (4, orange[3]), (5, orange[0])],
        16: [(1, orange[0]), (2, orange[5]), (3, orange[4]), (4, orange[3]), (5, orange[2]), (6, orange[0])],
        17: [(2, orange[0]), (3, orange[5]), (4, orange[4]), (5, orange[3]), (6, orange[2]), (7, orange[1])],
        18: [(2, orange[0]), (3, orange[4]), (4, orange[4]), (5, orange[3]), (6, orange[2]), (7, orange[1])],
        19: [(3, orange[0]), (4, orange[3]), (5, orange[3]), (6, orange[2]), (7, orange[1])],
        20: [(4, orange[0]), (5, orange[2]), (6, orange[1]), (7, orange[1])],
        21: [(5, orange[0]), (6, orange[0]), (7, orange[0])],
    }
    for y, cols in spout_rows.items():
        for x, c in cols:
            put(img, x, y, c)

    # 5. Riveted black-iron handle lugs on shoulders
    for y in (13, 14):
        put(img, 8, y, kuro[0])
        put(img, 10, y, kuro[0])
        put(img, 25, y, kuro[0])
        put(img, 27, y, kuro[0])
    put(img, 9, 13, kuro[3])
    put(img, 9, 14, orange[5])
    hspan(img, 15, 8, 10, kuro[0])
    put(img, 26, 13, kuro[2])
    put(img, 26, 14, orange[4])
    hspan(img, 15, 25, 27, kuro[0])

    # 6. Three stubby dark-iron feet (left, center-front, right)
    # Left foot (x=8..11, y=25..28)
    hspan(img, 25, 9, 11, kuro[0])
    for y, c_left, c_right in ((26, kuro[4], kuro[2]), (27, kuro[3], kuro[1])):
        put(img, 8, y, kuro[0])
        put(img, 9, y, c_left)
        put(img, 10, y, c_right)
        put(img, 11, y, kuro[0])
    hspan(img, 28, 8, 11, kuro[0])

    # Center-front foot (x=16..19, y=26..29)
    hspan(img, 26, 16, 19, kuro[0])
    for y, c_left, c_right in ((27, kuro[4], kuro[2]), (28, kuro[3], kuro[1])):
        put(img, 16, y, kuro[0])
        put(img, 17, y, c_left)
        put(img, 18, y, c_right)
        put(img, 19, y, kuro[0])
    hspan(img, 29, 16, 19, kuro[0])

    # Right foot (x=24..27, y=25..28)
    hspan(img, 25, 24, 26, kuro[0])
    for y, c_left, c_right in ((26, kuro[3], kuro[1]), (27, kuro[2], kuro[1])):
        put(img, 24, y, kuro[0])
        put(img, 25, y, c_left)
        put(img, 26, y, c_right)
        put(img, 27, y, kuro[0])
    hspan(img, 28, 24, 27, kuro[0])

    return img


def draw_forged_sled_runners():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    kawara = PAL["kawara"]
    tile = PAL["tile"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadows around the two low timber blocks
    for bx0, bx1 in ((15, 21), (32, 38)):
        put(img, bx1 + 1, 1, asphalt[0])
        put(img, bx1 + 1, 7, asphalt[0])
        put(img, bx0 - 1, 14, asphalt[0])
        put(img, bx0 - 1, 15, ink[0])
        put(img, bx1 + 1, 14, ink[0])
        put(img, bx1 + 1, 15, ink[0])
        put(img, bx1 + 2, 15, asphalt[0])

    # 2. Two low timber blocks lying front-to-back under both runners
    blocks = [
        (15, 21, [wood[4], wood[3], wood[2], wood[3], wood[1]]),
        (32, 38, [wood[4], wood[2], wood[3], wood[2], wood[1]]),
    ]
    for bx0, bx1, front_grain in blocks:
        # Rear end peeking behind back runner (y=0..1)
        hspan(img, 0, bx0 + 1, bx1 - 1, wood[0])
        put(img, bx0, 1, wood[0])
        put(img, bx1, 1, wood[0])
        rear_top = [cedar[5], cedar[4], wood[5], wood[4], wood[3]]
        for i, c in enumerate(rear_top):
            put(img, bx0 + 1 + i, 1, c)

        # Mid top surface visible between the two runners (y=7)
        put(img, bx0, 7, wood[0])
        put(img, bx1, 7, wood[0])
        mid_top = [wood[2], wood[3], wood[3], wood[2], wood[1]]
        for i, c in enumerate(mid_top):
            put(img, bx0 + 1 + i, 7, c)

        # Front end protruding in front of front runner: top plane (y=13), front face (y=14), base (y=15)
        put(img, bx0, 13, wood[0])
        put(img, bx1, 13, wood[0])
        front_top = [cedar[5], cedar[5], cedar[4], wood[4], wood[3]]
        for i, c in enumerate(front_top):
            put(img, bx0 + 1 + i, 13, c)

        put(img, bx0, 14, wood[0])
        put(img, bx1, 14, wood[0])
        for i, c in enumerate(front_grain):
            put(img, bx0 + 1 + i, 14, c)

        hspan(img, 15, bx0, bx1, wood[0])

    # 3. Back broad blue-black iron runner (bed y=2..6, x=13..46; nose curls up to y=0 at x=7..12)
    hspan(img, 2, 13, 45, kawara[0])
    for x in range(13, 46):
        if x <= 16:
            c_top = tile[4] if x <= 14 else kawara[4]
            c_low = tile[3]
        elif x <= 32:
            c_top = tile[3] if (x % 3 != 0) else kawara[4]
            c_low = tile[2] if (x % 2 == 0) else kawara[2]
        else:
            c_top = kawara[3] if (x % 2 == 0) else tile[2]
            c_low = tile[1] if x >= 39 else kawara[2]
        put(img, x, 3, c_top)
        put(img, x, 4, c_low)
        put(img, x, 5, kawara[2] if x <= 20 else kawara[1])
    put(img, 46, 3, kawara[0])
    put(img, 46, 4, kawara[0])
    put(img, 46, 5, kawara[0])
    hspan(img, 6, 10, 45, kawara[0])

    # Stanchion mounting holes along broad top plane of back runner
    for xh in (18, 27, 35, 42):
        put(img, xh, 3, kawara[0])
        put(img, xh + 1, 3, tile[4])

    # High curled polished nose of back runner (peaks at y=0)
    back_nose = {
        0: [(9, kawara[0]), (10, kawara[0]), (11, kawara[0])],
        1: [(8, kawara[0]), (9, kawara[7]), (10, kawara[6]), (11, kawara[4]), (12, kawara[0])],
        2: [(7, kawara[0]), (8, kawara[7]), (9, tile[6]), (10, kawara[5]), (11, kawara[0])],
        3: [(7, kawara[0]), (8, kawara[7]), (9, kawara[6]), (10, tile[5]), (11, kawara[2]), (12, kawara[0])],
        4: [(7, kawara[0]), (8, kawara[6]), (9, kawara[6]), (10, tile[5]), (11, kawara[5]), (12, tile[4])],
        5: [(8, kawara[0]), (9, kawara[0]), (10, kawara[5]), (11, tile[4]), (12, kawara[2])],
    }
    for y, cols in back_nose.items():
        for x, c in cols:
            put(img, x, y, c)

    # 4. Front broad blue-black iron runner (bed y=8..12, x=8..44; nose curls to staggered height y=4 at x=1..7)
    hspan(img, 8, 8, 43, kawara[0])
    for x in range(8, 44):
        if x <= 12:
            c_top = tile[4] if x <= 10 else kawara[4]
            c_low = tile[3]
        elif x <= 30:
            c_top = tile[3] if (x % 3 != 1) else kawara[4]
            c_low = tile[2] if (x % 2 == 1) else kawara[2]
        else:
            c_top = kawara[3] if (x % 2 == 1) else tile[2]
            c_low = tile[1] if x >= 37 else kawara[2]
        put(img, x, 9, c_top)
        put(img, x, 10, c_low)
        put(img, x, 11, kawara[2] if x <= 17 else kawara[1])
    put(img, 44, 9, kawara[0])
    put(img, 44, 10, kawara[0])
    put(img, 44, 11, kawara[0])
    hspan(img, 12, 4, 43, kawara[0])

    # Stanchion mounting holes along broad top plane of front runner
    for xh in (17, 25, 34, 40):
        put(img, xh, 9, kawara[0])
        put(img, xh + 1, 9, tile[4])

    # Staggered lower curled polished nose of front runner (peaks at y=4)
    front_nose = {
        4: [(3, kawara[0]), (4, kawara[0]), (5, kawara[0])],
        5: [(2, kawara[0]), (3, kawara[7]), (4, kawara[6]), (5, kawara[4]), (6, kawara[0])],
        6: [(1, kawara[0]), (2, kawara[6]), (3, tile[5]), (4, kawara[4]), (5, kawara[0])],
        7: [(1, kawara[0]), (2, kawara[7]), (3, kawara[6]), (4, kawara[4]), (5, kawara[0])],
        8: [(1, kawara[0]), (2, kawara[7]), (3, tile[6]), (4, kawara[5]), (5, kawara[0])],
        9: [(1, kawara[0]), (2, kawara[7]), (3, tile[6]), (4, kawara[5]), (5, kawara[2]), (6, kawara[0]), (7, kawara[0])],
        10: [(1, kawara[0]), (2, kawara[7]), (3, kawara[6]), (4, tile[5]), (5, kawara[5]), (6, tile[4]), (7, tile[4])],
        11: [(2, kawara[0]), (3, kawara[0]), (4, kawara[6]), (5, tile[5]), (6, kawara[2]), (7, kawara[2])],
    }
    for y, cols in front_nose.items():
        for x, c in cols:
            put(img, x, y, c)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-kettlebottom-anvil", 32, 32, draw_kettlebottom_anvil()),
        ("fa-giants-copper-kettle", 32, 32, draw_giants_copper_kettle()),
        ("fa-forged-sled-runners", 48, 16, draw_forged_sled_runners()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()